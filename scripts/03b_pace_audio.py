"""Step 03b (V3 Unified): Batch Split + Forced Alignment + Pedagogical Audio Pacing Engine.

Reads master_produksi_v3.csv, prompts_config_v3.json (pacing_matrix A/B),
output/scripts_json/{episode_id}.json (blocks[]), and output/audio_raw/{batch_id}_{voice}.wav.
Runs stable-ts forced alignment (faster-whisper small cpu int8, cpu_threads=6) with fuzzy
SequenceMatcher fallback, splits multi-episode batches at low-RMS zero-crossings, applies
Fill-to-Target silences per transition rule, injects quiz_pause SFX (tick/chime), applies
atempo=0.96, mixes bgm_lofi.wav (-26 dB -> -23 dB swell, fade 0.6s) if present, normalizes
to -14.0 LUFS (TP=-1.5), and exports web_player/lessons/{episode_id}/audio_paced.mp3 &
timeline.json + output/logs/qc_flags.json.
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
import soundfile as sf

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.csv_manager import (
    get_batch_rows,
    get_ready_batches_for_post,
    load_config,
    update_row,
)
from src.manifest_sync import sync_manifest_with_timelines

ASSETS_AUDIO_DIR = PROJECT_ROOT / "assets_audio"
AUDIO_RAW_DIR = PROJECT_ROOT / "output" / "audio_raw"
SCRIPTS_JSON_DIR = PROJECT_ROOT / "output" / "scripts_json"
WEB_LESSONS_DIR = PROJECT_ROOT / "web_player" / "lessons"
QC_FLAGS_PATH = PROJECT_ROOT / "output" / "logs" / "qc_flags.json"

TARGET_SR = 44100
TARGET_CHANNELS = 2
MICRO_FADE_MS = 20.0
EPISODE_PADDING_SEC = 0.25

_WHISPER_MODEL_CACHE: Any = None
_FFMPEG_FILTER_CACHE: dict[str, bool] = {}

DEFAULT_PACING_MATRIX: dict[str, dict[str, Any]] = {
    "A": {
        "atempo": 0.90,
        "bgm_base_db": -26.0,
        "bgm_swell_db": -23.0,
        "bgm_fade_sec": 0.6,
        "quiz_pause_sec": 4.5,
        "pauses": {
            "default": 0.95,
            "sentence": 0.95,
            "hook_to_subconcept": 1.85,
            "subconcept_to_subconcept": 1.85,
            "subconcept_to_setup": 1.85,
            "subconcept_to_chapter_end": 1.45,
            "setup_to_step": 1.45,
            "step_to_step": 1.45,
            "step_to_chapter_end": 1.45,
            "wrong_to_right": 1.50,
            "right_to_wrong": 1.45,
            "chapter_end": 2.90,
            "quiz_premise_to_option": 1.15,
            "quiz_option_to_option": 1.15,
            "quiz_option": 1.15,
            "quiz_premise_to_cue": 1.15,
            "quiz_reveal_to_anchor": 1.35,
            "memory_anchor": 1.35,
        },
        "transition_rules": [
            {"from_role": "hook", "to_role": "subconcept", "pause_key": "hook_to_subconcept"},
            {"from_role": "subconcept", "to_role": "subconcept", "pause_key": "subconcept_to_subconcept"},
            {"from_role": "subconcept", "to_role": "setup", "pause_key": "subconcept_to_setup"},
            {"from_role": "subconcept", "to_role": "chapter_end", "pause_key": "subconcept_to_chapter_end"},
            {"from_role": "setup", "to_role": "step", "pause_key": "setup_to_step"},
            {"from_role": "step", "to_role": "step", "pause_key": "step_to_step"},
            {"from_role": "step", "to_role": "chapter_end", "pause_key": "step_to_chapter_end"},
            {"from_role": "wrong_example", "to_role": "right_example", "pause_key": "wrong_to_right"},
            {"from_role": "right_example", "to_role": "wrong_example", "pause_key": "right_to_wrong"},
            {"from_role": "chapter_end", "to_role": "*", "pause_key": "chapter_end"},
            {"from_role": "quiz_premise", "to_role": "quiz_option", "pause_key": "quiz_premise_to_option"},
            {"from_role": "quiz_premise", "to_role": "quiz_pause_cue", "pause_key": "quiz_premise_to_cue"},
            {"from_role": "quiz_option", "to_role": "quiz_option", "pause_key": "quiz_option_to_option"},
            {"from_role": "quiz_pause_cue", "to_role": "quiz_reveal", "inject": "quiz_pause"},
            {"from_role": "*", "to_role": "memory_anchor", "pause_key": "memory_anchor"},
        ],
    },
    "B": {
        "atempo": 0.90,
        "bgm_base_db": -26.0,
        "bgm_swell_db": -23.0,
        "bgm_fade_sec": 0.6,
        "quiz_pause_sec": 5.0,
        "pauses": {
            "default": 1.05,
            "sentence": 1.05,
            "hook_to_subconcept": 2.00,
            "subconcept_to_subconcept": 2.00,
            "subconcept_to_setup": 2.00,
            "subconcept_to_chapter_end": 1.60,
            "setup_to_step": 1.65,
            "step_to_step": 1.75,
            "step_to_chapter_end": 1.60,
            "wrong_to_right": 1.65,
            "right_to_wrong": 1.55,
            "chapter_end": 3.20,
            "quiz_premise_to_option": 1.25,
            "quiz_option_to_option": 1.25,
            "quiz_option": 1.25,
            "quiz_premise_to_cue": 1.25,
            "quiz_reveal_to_anchor": 1.50,
            "memory_anchor": 1.50,
        },
        "transition_rules": [
            {"from_role": "hook", "to_role": "subconcept", "pause_key": "hook_to_subconcept"},
            {"from_role": "subconcept", "to_role": "subconcept", "pause_key": "subconcept_to_subconcept"},
            {"from_role": "subconcept", "to_role": "setup", "pause_key": "subconcept_to_setup"},
            {"from_role": "subconcept", "to_role": "chapter_end", "pause_key": "subconcept_to_chapter_end"},
            {"from_role": "setup", "to_role": "step", "pause_key": "setup_to_step"},
            {"from_role": "step", "to_role": "step", "pause_key": "step_to_step"},
            {"from_role": "step", "to_role": "chapter_end", "pause_key": "step_to_chapter_end"},
            {"from_role": "wrong_example", "to_role": "right_example", "pause_key": "wrong_to_right"},
            {"from_role": "right_example", "to_role": "wrong_example", "pause_key": "right_to_wrong"},
            {"from_role": "chapter_end", "to_role": "*", "pause_key": "chapter_end"},
            {"from_role": "quiz_premise", "to_role": "quiz_option", "pause_key": "quiz_premise_to_option"},
            {"from_role": "quiz_premise", "to_role": "quiz_pause_cue", "pause_key": "quiz_premise_to_cue"},
            {"from_role": "quiz_option", "to_role": "quiz_option", "pause_key": "quiz_option_to_option"},
            {"from_role": "quiz_pause_cue", "to_role": "quiz_reveal", "inject": "quiz_pause"},
            {"from_role": "*", "to_role": "memory_anchor", "pause_key": "memory_anchor"},
        ],
    },
}


def _merge_profile_cfg(profile: str, pacing_matrix: dict[str, Any]) -> dict[str, Any]:
    prof = profile.strip().upper() if profile else "A"
    if prof not in ("A", "B"):
        prof = "A"
    base = DEFAULT_PACING_MATRIX[prof]
    override = pacing_matrix.get(prof, {}) if isinstance(pacing_matrix, dict) else {}
    merged_pauses = dict(base["pauses"])
    if isinstance(override.get("pauses"), dict):
        merged_pauses.update(override["pauses"])
    return {
        **base,
        **override,
        "pauses": merged_pauses,
        "transition_rules": override.get("transition_rules") or base["transition_rules"],
    }


def _ffmpeg_has_soxr(ffmpeg_bin: str) -> bool:
    key = "__soxr__"
    if key in _FFMPEG_FILTER_CACHE:
        return _FFMPEG_FILTER_CACHE[key]
    try:
        proc = subprocess.run(
            [ffmpeg_bin, "-hide_banner", "-h", "filter=aresample"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        found = "soxr" in (proc.stdout + "\n" + proc.stderr).lower()
    except Exception:
        found = False
    _FFMPEG_FILTER_CACHE[key] = found
    return found


def _measure_two_pass_loudnorm(
    ffmpeg_bin: str,
    input_args: list[str],
    prefix_filter: str,
    target_i: float = -14.0,
    target_tp: float = -1.5,
    target_lra: float = 11.0,
) -> str:
    """Measure audio loudness stats (pass 1) and return a linear=true loudnorm filter string."""
    fallback = f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}"
    if prefix_filter:
        sep = "" if prefix_filter.endswith("]") else ","
        measure_filter = f"{prefix_filter}{sep}{fallback}:print_format=json"
    else:
        measure_filter = f"{fallback}:print_format=json"
    is_complex = "[" in prefix_filter
    cmd = [
        ffmpeg_bin,
        "-y",
        *input_args,
        "-filter_complex" if is_complex else "-af",
        f"{measure_filter}[out]" if is_complex else measure_filter,
        *(["-map", "[out]"] if is_complex else []),
        "-f",
        "null",
        "-",
    ]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        return fallback
    m = re.search(r"\{\s*\"input_i\"\s*:.*?\}", proc.stderr, flags=re.DOTALL)
    if not m:
        return fallback
    try:
        stats = json.loads(m.group(0))
        vals = {
            k: float(stats[k])
            for k in ("input_i", "input_tp", "input_lra", "input_thresh", "target_offset")
        }
        if not all(np.isfinite(v) for v in vals.values()):
            return fallback
        return (
            f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:linear=true:"
            f"measured_I={vals['input_i']}:measured_TP={vals['input_tp']}:"
            f"measured_LRA={vals['input_lra']}:measured_thresh={vals['input_thresh']}:"
            f"offset={vals['target_offset']}"
        )
    except Exception:
        return fallback


def _require_ffmpeg() -> tuple[str, str]:
    ffmpeg_bin = shutil.which("ffmpeg")
    ffprobe_bin = shutil.which("ffprobe")
    if not ffmpeg_bin or not ffprobe_bin:
        raise RuntimeError("FFmpeg / FFprobe tidak ditemukan di PATH.")
    return ffmpeg_bin, ffprobe_bin


def _run_cmd(cmd: list[str]) -> str:
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"Perintah gagal ({proc.returncode}): {' '.join(cmd)}\n{proc.stderr[-1200:]}")
    return proc.stdout


def _probe_duration(ffprobe_bin: str, media_path: Path) -> float:
    out = _run_cmd(
        [
            ffprobe_bin,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(media_path),
        ]
    ).strip()
    return float(out)


def _atomic_write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_name(f"{path.name}.tmp")
    try:
        with tmp_path.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, path)
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise


def _norm_token(word: str) -> str:
    return re.sub(r"[^\w]", "", str(word or ""), flags=re.UNICODE).lower()


def _load_wav_stereo(path: Path) -> tuple[np.ndarray, int]:
    data, sr = sf.read(str(path), dtype="float32", always_2d=True)
    if data.shape[1] == 1:
        data = np.repeat(data, 2, axis=1)
    elif data.shape[1] > 2:
        data = data[:, :2]
    if sr != TARGET_SR:
        from scipy.signal import resample_poly

        gcd = int(np.gcd(sr, TARGET_SR))
        up = TARGET_SR // gcd
        down = sr // gcd
        cols = [resample_poly(data[:, ch], up, down).astype(np.float32) for ch in range(2)]
        data = np.stack(cols, axis=1)
        sr = TARGET_SR
    return data.astype(np.float32), sr


def _snap_zero_crossing(
    mono: np.ndarray,
    sr: int,
    target_sec: float,
    min_sec: float,
    max_sec: float,
) -> int:
    """Find a low-RMS zero-crossing sample index strictly within [min_sec, max_sec]."""
    n = len(mono)
    if n == 0:
        return 0
    lo = max(0, min(n - 1, int(round(min_sec * sr))))
    hi = max(lo + 1, min(n, int(round(max_sec * sr))))
    center = max(lo, min(hi - 1, int(round(target_sec * sr))))

    seg = mono[lo:hi]
    if len(seg) <= 4:
        return center

    rms_win = max(1, int(round(0.010 * sr)))
    if len(seg) > rms_win:
        sq = seg.astype(np.float64) ** 2
        kernel = np.ones(rms_win, dtype=np.float64) / rms_win
        energy = np.convolve(sq, kernel, mode="valid")
        min_idx = lo + int(np.argmin(energy)) + rms_win // 2
    else:
        min_idx = lo + int(np.argmin(np.abs(seg)))

    zc_rad = max(1, int(round(0.008 * sr)))
    z_lo = max(lo, min_idx - zc_rad)
    z_hi = min(hi - 1, min_idx + zc_rad)
    if z_hi > z_lo:
        sub = mono[z_lo : z_hi + 1]
        crossings = np.where((sub[:-1] * sub[1:]) <= 0.0)[0]
        if len(crossings) > 0:
            abs_c = z_lo + crossings
            return int(abs_c[np.argmin(np.abs(abs_c - min_idx))])
    return min_idx


def _apply_fade_out(arr: np.ndarray, fade_samples: int) -> np.ndarray:
    if fade_samples <= 1 or len(arr) == 0:
        return arr
    out = arr.copy()
    n = min(fade_samples, len(out))
    ramp = np.linspace(1.0, 0.0, n, dtype=np.float32)[:, None]
    out[-n:] *= ramp
    return out


def _apply_fade_in(arr: np.ndarray, fade_samples: int) -> np.ndarray:
    if fade_samples <= 1 or len(arr) == 0:
        return arr
    out = arr.copy()
    n = min(fade_samples, len(out))
    ramp = np.linspace(0.0, 1.0, n, dtype=np.float32)[:, None]
    out[:n] *= ramp
    return out


def _get_whisper_model() -> Any:
    global _WHISPER_MODEL_CACHE
    if _WHISPER_MODEL_CACHE is None:
        import stable_whisper

        _WHISPER_MODEL_CACHE = stable_whisper.load_faster_whisper(
            "small",
            device="cpu",
            compute_type="int8",
            cpu_threads=6,
        )
    return _WHISPER_MODEL_CACHE


def align_words_with_fallback(
    expected_words: list[str],
    recognized_words: list[dict[str, Any]],
    total_audio_sec: float,
) -> tuple[list[dict[str, Any]], float]:
    """Map recognized word timestamps onto expected script tokens via SequenceMatcher + monotonic interpolation.

    Returns (aligned_word_dicts, match_ratio).
    """
    n_exp = len(expected_words)
    if n_exp == 0:
        return [], 1.0

    exp_norm = [_norm_token(w) for w in expected_words]
    rec_norm = [_norm_token(w.get("word", "")) for w in recognized_words]

    assigned_start: list[float | None] = [None] * n_exp
    assigned_end: list[float | None] = [None] * n_exp

    matched_count = 0
    if rec_norm:
        matcher = difflib.SequenceMatcher(None, exp_norm, rec_norm, autojunk=False)
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == "equal":
                for k in range(i2 - i1):
                    rw = recognized_words[j1 + k]
                    assigned_start[i1 + k] = float(rw["start"])
                    assigned_end[i1 + k] = float(rw["end"])
                    matched_count += 1

    match_ratio = matched_count / float(n_exp)

    # Interpolate any unmatched spans strictly monotonically between nearest matched neighbors
    idx = 0
    while idx < n_exp:
        if assigned_start[idx] is not None:
            idx += 1
            continue
        span_start = idx
        while idx < n_exp and assigned_start[idx] is None:
            idx += 1
        span_end = idx  # exclusive
        prev_t = assigned_end[span_start - 1] if span_start > 0 and assigned_end[span_start - 1] is not None else 0.05
        next_t = (
            assigned_start[span_end]
            if span_end < n_exp and assigned_start[span_end] is not None
            else max(prev_t + 0.35, total_audio_sec - 0.05)
        )
        if next_t <= prev_t:
            next_t = prev_t + max(0.25, 0.28 * (span_end - span_start))
        step = (next_t - prev_t) / float(span_end - span_start)
        for k in range(span_start, span_end):
            w_s = prev_t + (k - span_start) * step
            w_e = max(w_s + 0.04, prev_t + (k - span_start + 0.92) * step)
            assigned_start[k] = w_s
            assigned_end[k] = w_e

    out: list[dict[str, Any]] = []
    prev_end = 0.0
    for k, raw_w in enumerate(expected_words):
        s = max(prev_end, float(assigned_start[k] or prev_end))
        e = max(s + 0.03, float(assigned_end[k] or (s + 0.12)))
        prev_end = e
        out.append({"word": raw_w, "start": round(s, 4), "end": round(e, 4)})
    return out, round(match_ratio, 4)


def _run_forced_alignment(
    wav_path: Path,
    episode_blocks_list: list[tuple[str, list[dict[str, Any]]]],
    total_audio_sec: float,
) -> tuple[dict[str, list[dict[str, Any]]], float]:
    """Align raw batch WAV against concatenated blocks[] of all episodes in the batch."""
    expected_tokens: list[str] = []
    token_owner: list[tuple[str, int]] = []  # (episode_id, block_idx)

    ep_texts: list[str] = []
    for eid, blocks in episode_blocks_list:
        paras: list[str] = []
        for b_idx, blk in enumerate(blocks):
            txt = str(blk.get("text", "")).strip()
            if not txt:
                continue
            paras.append(txt)
            for tok in txt.split():
                expected_tokens.append(tok)
                token_owner.append((eid, b_idx))
        ep_texts.append("\n\n".join(paras))

    full_text = "\n\n\n".join(ep_texts)
    model = _get_whisper_model()

    rec_words: list[dict[str, Any]] = []
    try:
        res = model.align(str(wav_path), full_text, language="id")
        for w in res.all_words():
            rec_words.append({"word": w.word.strip(), "start": float(w.start), "end": float(w.end)})
    except Exception:
        rec_words = []

    aligned_flat, ratio = align_words_with_fallback(expected_tokens, rec_words, total_audio_sec)
    if ratio < 0.65:
        try:
            t_res = model.transcribe(str(wav_path), language="id", word_timestamps=True)
            t_words = [{"word": w.word.strip(), "start": float(w.start), "end": float(w.end)} for w in t_res.all_words()]
            aligned_alt, ratio_alt = align_words_with_fallback(expected_tokens, t_words, total_audio_sec)
            if ratio_alt > ratio:
                aligned_flat, ratio = aligned_alt, ratio_alt
        except Exception:
            pass

    # Regroup tokens back into episode -> blocks[]
    grouped: dict[str, list[dict[str, Any]]] = {}
    cursor = 0
    for eid, blocks in episode_blocks_list:
        ep_blks: list[dict[str, Any]] = []
        for b_idx, blk in enumerate(blocks):
            txt = str(blk.get("text", "")).strip()
            toks = txt.split() if txt else []
            w_slice = aligned_flat[cursor : cursor + len(toks)]
            cursor += len(toks)
            b_start = float(w_slice[0]["start"]) if w_slice else (ep_blks[-1]["end"] if ep_blks else 0.0)
            b_end = float(w_slice[-1]["end"]) if w_slice else b_start
            ep_blks.append(
                {
                    "id": str(blk.get("id", f"blk_{b_idx}")),
                    "babak": int(blk.get("babak", 1)),
                    "role": str(blk.get("role", "subconcept")),
                    "text": txt,
                    "start": b_start,
                    "end": b_end,
                    "words": w_slice,
                }
            )
        grouped[eid] = ep_blks

    return grouped, ratio


def resolve_transition_pause(
    from_role: str,
    to_role: str,
    profile_cfg: dict[str, Any],
) -> tuple[float, bool]:
    """Lookup target post-tempo pause (seconds) and whether it is a quiz_pause injection."""
    pauses = profile_cfg.get("pauses", {})
    rules = profile_cfg.get("transition_rules", [])

    for rule in rules:
        fr = str(rule.get("from_role", ""))
        tr = str(rule.get("to_role", ""))
        fr_match = fr == from_role or fr == "*"
        tr_match = tr == to_role or tr == "*"
        if fr_match and tr_match:
            if rule.get("inject") == "quiz_pause":
                return float(profile_cfg.get("quiz_pause_sec", 4.5)), True
            pkey = str(rule.get("pause_key", "default"))
            return float(pauses.get(pkey, pauses.get("default", 0.55))), False

    return float(pauses.get("default", 0.55)), False


def _overlay_sfx_at(
    canvas: np.ndarray,
    sr: int,
    sfx_path: Path,
    at_sec: float,
    gain_db: float = -18.0,
) -> None:
    """Mix a short stereo SFX WAV directly into canvas at at_sec (non-destructive if missing)."""
    if not sfx_path.exists():
        return
    sfx_arr, _ = _load_wav_stereo(sfx_path)
    gain = 10.0 ** (gain_db / 20.0)
    sfx_arr = sfx_arr * gain
    start_idx = max(0, int(round(at_sec * sr)))
    end_idx = min(len(canvas), start_idx + len(sfx_arr))
    if end_idx > start_idx:
        canvas[start_idx:end_idx] += sfx_arr[: end_idx - start_idx]


def _pace_episode_audio(
    ep_audio: np.ndarray,
    sr: int,
    blocks: list[dict[str, Any]],
    profile_cfg: dict[str, Any],
) -> tuple[np.ndarray, list[dict[str, Any]], dict[str, float] | None, list[tuple[float, float]]]:
    """Apply Fill-to-Target silences on intra-block sentence & block boundaries in pre-tempo domain, plus quiz SFX."""
    tempo = float(profile_cfg.get("atempo", 0.90))
    pauses = profile_cfg.get("pauses", {})
    sentence_target_post = float(pauses.get("sentence", pauses.get("default", 0.95)))
    quiz_opt_target_post = float(pauses.get("quiz_option", pauses.get("quiz_premise_to_option", 1.15)))
    if not blocks:
        return ep_audio, blocks, None, []

    mono = np.mean(ep_audio, axis=1)
    fade_samples = int(round((MICRO_FADE_MS / 1000.0) * sr))

    ops: list[dict[str, Any]] = []
    for b_idx, blk in enumerate(blocks):
        words = blk.get("words") or []
        role = str(blk.get("role", ""))
        # 1) Intra-block sentence boundaries (Fill-to-Target >= 0.95s / 1.15s for Opsi A/B)
        for w_idx in range(len(words) - 1):
            w_prev = words[w_idx]
            w_next = words[w_idx + 1]
            prev_txt = str(w_prev.get("word", "")).strip()
            if not prev_txt or prev_txt[-1] not in ".?!":
                continue
            prev_end = float(w_prev["end"])
            next_start = float(w_next["start"])
            natural_gap = max(0.0, next_start - prev_end)

            next_txt_low = str(w_next.get("word", "")).strip().lower()
            if role in ("quiz_premise", "quiz_option") and next_txt_low.startswith("opsi"):
                target_post = quiz_opt_target_post
            else:
                target_post = sentence_target_post
            target_pre = target_post * tempo

            if natural_gap < target_pre - 0.005:
                needed_pre = target_pre - natural_gap
                insert_samples = int(round(needed_pre * sr))
                mid_sec = (prev_end + next_start) * 0.5
                cut_idx = _snap_zero_crossing(
                    mono,
                    sr,
                    mid_sec,
                    min_sec=min(mid_sec, prev_end + 0.02),
                    max_sec=max(mid_sec, next_start - 0.02),
                )
                ops.append(
                    {
                        "kind": "intra",
                        "boundary_idx": b_idx,
                        "word_idx": w_idx,
                        "left_idx": cut_idx,
                        "right_idx": cut_idx,
                        "insert_samples": insert_samples,
                        "delta_sec": insert_samples / float(sr),
                        "is_quiz": False,
                        "is_swell": False,
                        "target_post": target_post,
                    }
                )

        # 2) Inter-block boundaries
        if b_idx < len(blocks) - 1:
            b_prev = blocks[b_idx]
            b_next = blocks[b_idx + 1]
            prev_end = float(b_prev["end"])
            next_start = float(b_next["start"])
            natural_gap = max(0.0, next_start - prev_end)

            target_post, is_quiz = resolve_transition_pause(b_prev["role"], b_next["role"], profile_cfg)
            target_pre = target_post * tempo

            if is_quiz:
                tail_keep = min(0.14, max(0.03, natural_gap * 0.15))
                lead_keep = min(0.12, max(0.03, natural_gap * 0.15))
                left_target = prev_end + tail_keep
                right_target = next_start - lead_keep
                left_idx = _snap_zero_crossing(
                    mono, sr, left_target, min_sec=prev_end + 0.015, max_sec=min(next_start - 0.05, prev_end + 0.30)
                )
                right_idx = _snap_zero_crossing(
                    mono, sr, right_target, min_sec=max(prev_end + 0.05, next_start - 0.30), max_sec=max(prev_end + 0.06, next_start - 0.015)
                )
                if right_idx <= left_idx:
                    right_idx = left_idx
                kept_gap = max(0.0, (left_idx / sr - prev_end) + (next_start - right_idx / sr))
                silence_pre = max(0.0, target_pre - kept_gap)
                insert_samples = int(round(silence_pre * sr))
                actual_new_gap = kept_gap + (insert_samples / float(sr))
                ops.append(
                    {
                        "kind": "inter",
                        "boundary_idx": b_idx,
                        "word_idx": None,
                        "left_idx": left_idx,
                        "right_idx": right_idx,
                        "insert_samples": insert_samples,
                        "delta_sec": actual_new_gap - natural_gap,
                        "is_quiz": True,
                        "is_swell": True,
                        "target_post": target_post,
                    }
                )
            elif natural_gap < target_pre - 0.005:
                needed_pre = target_pre - natural_gap
                insert_samples = int(round(needed_pre * sr))
                mid_sec = (prev_end + next_start) * 0.5
                cut_idx = _snap_zero_crossing(
                    mono,
                    sr,
                    mid_sec,
                    min_sec=min(mid_sec, prev_end + 0.02),
                    max_sec=max(mid_sec, next_start - 0.02),
                )
                ops.append(
                    {
                        "kind": "inter",
                        "boundary_idx": b_idx,
                        "word_idx": None,
                        "left_idx": cut_idx,
                        "right_idx": cut_idx,
                        "insert_samples": insert_samples,
                        "delta_sec": insert_samples / float(sr),
                        "is_quiz": False,
                        "is_swell": b_prev["role"] == "chapter_end",
                        "target_post": target_post,
                    }
                )
            elif b_prev["role"] == "chapter_end":
                ops.append(
                    {
                        "kind": "inter",
                        "boundary_idx": b_idx,
                        "word_idx": None,
                        "left_idx": None,
                        "right_idx": None,
                        "insert_samples": 0,
                        "delta_sec": 0.0,
                        "is_quiz": False,
                        "is_swell": True,
                        "target_post": target_post,
                    }
                )

    splice_ops = sorted(
        [op for op in ops if op["left_idx"] is not None],
        key=lambda op: (int(op["boundary_idx"]), int(op["word_idx"]) if op["word_idx"] is not None else 10**9),
    )
    if splice_ops:
        chunks: list[np.ndarray] = []
        cursor = 0
        for op in splice_ops:
            left_idx = max(cursor, int(op["left_idx"]))
            right_idx = max(left_idx, int(op["right_idx"]))
            insert_samples = int(op["insert_samples"])

            seg = ep_audio[cursor:left_idx]
            if len(seg) > 0:
                if cursor > 0:
                    seg = _apply_fade_in(seg, fade_samples)
                seg = _apply_fade_out(seg, fade_samples)
                chunks.append(seg)
            if insert_samples > 0:
                chunks.append(np.zeros((insert_samples, ep_audio.shape[1]), dtype=np.float32))
            cursor = right_idx

        tail = ep_audio[cursor:]
        if len(tail) > 0:
            if cursor > 0:
                tail = _apply_fade_in(tail, fade_samples)
            chunks.append(tail)
        paced_audio = np.concatenate(chunks, axis=0)
    else:
        paced_audio = ep_audio.copy()

    # Update block & word timestamps sequentially (both intra-block & inter-block deltas)
    cum_delta = 0.0
    intra_by_bw = {(int(op["boundary_idx"]), int(op["word_idx"])): op for op in ops if op["kind"] == "intra"}
    inter_by_b = {int(op["boundary_idx"]): op for op in ops if op["kind"] == "inter"}
    quiz_pre: dict[str, float] | None = None
    swell_windows_pre: list[tuple[float, float]] = []

    for b_idx, blk in enumerate(blocks):
        for w_idx, w in enumerate(blk["words"]):
            w["start"] = float(w["start"]) + cum_delta
            w["end"] = float(w["end"]) + cum_delta
            if (b_idx, w_idx) in intra_by_bw:
                cum_delta += float(intra_by_bw[(b_idx, w_idx)]["delta_sec"])
        if blk["words"]:
            blk["start"] = blk["words"][0]["start"]
            blk["end"] = blk["words"][-1]["end"]
        else:
            blk["start"] = float(blk["start"]) + cum_delta
            blk["end"] = float(blk["end"]) + cum_delta

        if b_idx in inter_by_b:
            op = inter_by_b[b_idx]
            if op["is_quiz"]:
                q_start = blk["end"]
                q_end = blocks[b_idx + 1]["start"] + cum_delta + op["delta_sec"]
                quiz_pre = {
                    "start": q_start,
                    "end": q_end,
                    "answer_start": q_end,
                    "duration_sec": op["target_post"],
                }
                swell_windows_pre.append((q_start, q_end))
                # Overlay subtle countdown ticks & answer chime
                tick_wav = ASSETS_AUDIO_DIR / "sfx_tick.wav"
                chime_wav = ASSETS_AUDIO_DIR / "sfx_chime.wav"
                tick_step_pre = 1.0 * tempo
                t_tick = q_start + tick_step_pre
                while t_tick < q_end - 0.35 * tempo:
                    _overlay_sfx_at(paced_audio, sr, tick_wav, t_tick, gain_db=-20.0)
                    t_tick += tick_step_pre
                _overlay_sfx_at(paced_audio, sr, chime_wav, q_end, gain_db=-18.0)
            elif op["is_swell"]:
                sw_start = blk["end"]
                sw_end = blocks[b_idx + 1]["start"] + cum_delta + op["delta_sec"]
                swell_windows_pre.append((sw_start, sw_end))
            cum_delta += op["delta_sec"]

    return paced_audio, blocks, quiz_pre, swell_windows_pre


def _build_bgm_volume_expr(
    base_db: float,
    swell_db: float,
    fade_sec: float,
    swell_windows: list[tuple[float, float]],
) -> str:
    """Build FFmpeg volume expression for smooth BGM swell during chapter_end & quiz_pause."""
    if not swell_windows:
        return f"{base_db:.1f}dB"
    delta_db = swell_db - base_db
    terms: list[str] = []
    f = max(0.1, fade_sec)
    for w_s, w_e in swell_windows:
        if w_e <= w_s + 0.05:
            continue
        # Smooth ramp-up -> hold -> ramp-down using FFmpeg between/clip
        ramp_up = f"if(between(t,{w_s:.3f},{(w_s + f):.3f}),(t-{w_s:.3f})/{f:.3f},0)"
        hold = f"if(between(t,{(w_s + f):.3f},{max(w_s + f, w_e - f):.3f}),1,0)"
        ramp_dn = f"if(between(t,{max(w_s + f, w_e - f):.3f},{w_e:.3f}),({w_e:.3f}-t)/{f:.3f},0)"
        terms.append(f"max({ramp_up},max({hold},{ramp_dn}))")
    if not terms:
        return f"{base_db:.1f}dB"
    env_expr = terms[0]
    for extra in terms[1:]:
        env_expr = f"max({env_expr},{extra})"
    # Linear amplitude multiplier equivalent to base_db + delta_db * env
    return f"10^(({base_db:.2f}+({delta_db:.2f})*({env_expr}))/20)"


def _blocks_to_sentences(blocks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Split aligned blocks[] into sentence entries compatible with Web Player CC & Jump Strip."""
    sents: list[dict[str, Any]] = []
    idx = 0
    for blk in blocks:
        babak = int(blk["babak"])
        mod = "A" if babak == 1 else ("B" if babak in (2, 3) else "C")
        words = blk.get("words") or []
        cur: list[dict[str, Any]] = []
        for w in words:
            cur.append(w)
            stripped = str(w.get("word", "")).strip()
            if stripped and stripped[-1] in ".?!":
                sents.append(
                    {
                        "idx": idx,
                        "babak": babak,
                        "role": blk["role"],
                        "module": mod,
                        "text": " ".join(x["word"] for x in cur),
                        "start": cur[0]["start"],
                        "end": cur[-1]["end"],
                        "words": cur,
                    }
                )
                idx += 1
                cur = []
        if cur:
            sents.append(
                {
                    "idx": idx,
                    "babak": babak,
                    "role": blk["role"],
                    "module": mod,
                    "text": " ".join(x["word"] for x in cur),
                    "start": cur[0]["start"],
                    "end": cur[-1]["end"],
                    "words": cur,
                }
            )
            idx += 1
    return sents


def _log_bgm_status() -> bool:
    bgm_path = ASSETS_AUDIO_DIR / "bgm_lofi.wav"
    if bgm_path.exists():
        print(f"[BGM] FOUND: {bgm_path.relative_to(PROJECT_ROOT)} (mixing -26/-23 dB aktif)")
        return True
    print("[BGM] MISSING: bgm_mixed=False — siapkan assets_audio/bgm_lofi.wav untuk BGM -26/-23 dB")
    return False


def process_batch_v3(
    batch_id: str,
    cfg: dict[str, Any],
    qc_flags: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Split, align, pace, mix, normalize, and export all episodes in a homogeneous batch."""
    _log_bgm_status()
    ffmpeg_bin, ffprobe_bin = _require_ffmpeg()
    batch_rows = get_batch_rows(batch_id)
    if not batch_rows:
        raise KeyError(f"Batch '{batch_id}' tidak ditemukan di master_produksi_v3.csv.")

    voice = batch_rows[0]["voice"].strip()
    raw_wav = AUDIO_RAW_DIR / f"{batch_id}_{voice}.wav"
    if not raw_wav.exists():
        raise FileNotFoundError(f"Audio RAW batch tidak ditemukan: {raw_wav}")

    episode_blocks_list: list[tuple[str, list[dict[str, Any]]]] = []
    script_by_ep: dict[str, dict[str, Any]] = {}
    for r in batch_rows:
        eid = r["episode_id"].strip()
        sp_path = SCRIPTS_JSON_DIR / f"{eid}.json"
        if not sp_path.exists():
            raise FileNotFoundError(f"Script JSON V3 tidak ditemukan: {sp_path}")
        sdata = json.loads(sp_path.read_text(encoding="utf-8"))
        script_by_ep[eid] = sdata
        episode_blocks_list.append((eid, list(sdata.get("blocks", []))))

    raw_audio, sr = _load_wav_stereo(raw_wav)
    raw_dur = len(raw_audio) / float(sr)
    mono_raw = np.mean(raw_audio, axis=1)

    aligned_by_ep, align_ratio = _run_forced_alignment(raw_wav, episode_blocks_list, raw_dur)
    if align_ratio < 0.78:
        qc_flags.append(
            {"batch_id": batch_id, "level": "WARNING", "flag": "low_alignment_confidence", "ratio": align_ratio}
        )

    # Determine clean split boundaries between episodes
    ep_segments: list[tuple[dict[str, str], np.ndarray, list[dict[str, Any]]]] = []
    n_eps = len(batch_rows)
    prev_cut_idx = 0

    for ep_i, row in enumerate(batch_rows):
        eid = row["episode_id"].strip()
        blks = aligned_by_ep[eid]
        ep_start_sec = prev_cut_idx / float(sr)

        if ep_i < n_eps - 1:
            next_eid = batch_rows[ep_i + 1]["episode_id"].strip()
            next_blks = aligned_by_ep[next_eid]
            cur_last_end = float(blks[-1]["end"])
            next_first_start = float(next_blks[0]["start"])
            mid_sec = (cur_last_end + next_first_start) * 0.5
            cut_idx = _snap_zero_crossing(
                mono_raw,
                sr,
                mid_sec,
                min_sec=min(mid_sec, cur_last_end + 0.02),
                max_sec=max(mid_sec, next_first_start - 0.02),
            )
        else:
            cut_idx = len(raw_audio)

        seg_audio = raw_audio[prev_cut_idx:cut_idx].copy()
        fade_samples = int(round((MICRO_FADE_MS / 1000.0) * sr))
        if ep_i > 0:
            seg_audio = _apply_fade_in(seg_audio, fade_samples)
        if ep_i < n_eps - 1:
            seg_audio = _apply_fade_out(seg_audio, fade_samples)

        # Shift block/word timestamps relative to this episode slice
        shifted_blks: list[dict[str, Any]] = []
        for blk in blks:
            nb = dict(blk)
            nb["start"] = max(0.0, float(blk["start"]) - ep_start_sec)
            nb["end"] = max(nb["start"], float(blk["end"]) - ep_start_sec)
            nb["words"] = [
                {
                    "word": w["word"],
                    "start": max(0.0, float(w["start"]) - ep_start_sec),
                    "end": max(0.0, float(w["end"]) - ep_start_sec),
                }
                for w in blk["words"]
            ]
            shifted_blks.append(nb)

        ep_segments.append((row, seg_audio, shifted_blks))
        prev_cut_idx = cut_idx

    bgm_path = ASSETS_AUDIO_DIR / "bgm_lofi.wav"
    if not bgm_path.exists():
        qc_flags.append({"batch_id": batch_id, "level": "INFO", "flag": "bgm_lofi_missing_clean_vocal"})

    exported_timelines: list[dict[str, Any]] = []
    pacing_matrix = cfg.get("pacing_matrix", {})
    has_soxr = _ffmpeg_has_soxr(ffmpeg_bin)
    tempo_method_label = "atempo+soxr" if has_soxr else "atempo+aresample48k"

    for row, ep_audio, ep_blks in ep_segments:
        eid = row["episode_id"].strip()
        profile = row.get("pacing_profile", "A").strip().upper()
        profile_cfg = _merge_profile_cfg(profile, pacing_matrix)
        tempo = float(profile_cfg.get("atempo", 0.90))
        base_db = float(profile_cfg.get("bgm_base_db", -26.0))
        swell_db = float(profile_cfg.get("bgm_swell_db", -23.0))
        fade_sec = float(profile_cfg.get("bgm_fade_sec", 0.6))

        paced_audio, paced_blks, quiz_pre, swell_windows_pre = _pace_episode_audio(
            ep_audio, sr, ep_blks, profile_cfg
        )
        total_pre = len(paced_audio) / float(sr)

        out_dir = WEB_LESSONS_DIR / eid
        out_dir.mkdir(parents=True, exist_ok=True)
        out_mp3 = out_dir / "audio_paced.mp3"
        out_timeline = out_dir / "timeline.json"

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_dir = Path(tmpdir)
            pre_wav = tmp_dir / f"{eid}_pre.wav"
            sf.write(str(pre_wav), paced_audio, sr, subtype="FLOAT")

            tempo_wav = tmp_dir / f"{eid}_tempo.wav"
            if abs(tempo - 1.0) > 1e-4:
                tempo_af = (
                    f"aresample=48000:resampler=soxr,atempo={tempo:.4f}"
                    if has_soxr
                    else f"aresample=48000,atempo={tempo:.4f}"
                )
                _run_cmd(
                    [
                        ffmpeg_bin,
                        "-y",
                        "-i",
                        str(pre_wav),
                        "-af",
                        tempo_af,
                        "-ar",
                        str(TARGET_SR),
                        "-ac",
                        str(TARGET_CHANNELS),
                        "-c:a",
                        "pcm_f32le",
                        str(tempo_wav),
                    ]
                )
            else:
                shutil.copy2(pre_wav, tempo_wav)

            tempo_dur = _probe_duration(ffprobe_bin, tempo_wav)
            time_scale = tempo_dur / total_pre if total_pre > 0 else (1.0 / tempo)

            swell_post = [(round(s * time_scale, 3), round(e * time_scale, 3)) for s, e in swell_windows_pre]
            tmp_mp3 = out_mp3.with_name(f"{out_mp3.stem}_tmp.mp3")

            if bgm_path.exists():
                vol_expr = _build_bgm_volume_expr(base_db, swell_db, fade_sec, swell_post)
                prefix_fc = (
                    f"[1:a]aresample={TARGET_SR},aformat=channel_layouts=stereo,volume='{vol_expr}':eval=frame[bgm];"
                    f"[0:a][bgm]amix=inputs=2:duration=first:normalize=0[mix];"
                    f"[mix]highpass=f=80[hp]"
                )
                ln_filter = _measure_two_pass_loudnorm(
                    ffmpeg_bin,
                    ["-i", str(tempo_wav), "-stream_loop", "-1", "-i", str(bgm_path)],
                    prefix_fc + ";[hp]",
                )
                filter_complex = f"{prefix_fc};[hp]{ln_filter}[out]"
                _run_cmd(
                    [
                        ffmpeg_bin,
                        "-y",
                        "-i",
                        str(tempo_wav),
                        "-stream_loop",
                        "-1",
                        "-i",
                        str(bgm_path),
                        "-filter_complex",
                        filter_complex,
                        "-map",
                        "[out]",
                        "-ar",
                        str(TARGET_SR),
                        "-ac",
                        str(TARGET_CHANNELS),
                        "-c:a",
                        "libmp3lame",
                        "-b:a",
                        "160k",
                        str(tmp_mp3),
                    ]
                )
            else:
                ln_filter = _measure_two_pass_loudnorm(
                    ffmpeg_bin,
                    ["-i", str(tempo_wav)],
                    "highpass=f=80",
                )
                _run_cmd(
                    [
                        ffmpeg_bin,
                        "-y",
                        "-i",
                        str(tempo_wav),
                        "-af",
                        f"highpass=f=80,{ln_filter}",
                        "-ar",
                        str(TARGET_SR),
                        "-ac",
                        str(TARGET_CHANNELS),
                        "-c:a",
                        "libmp3lame",
                        "-b:a",
                        "160k",
                        str(tmp_mp3),
                    ]
                )
            os.replace(tmp_mp3, out_mp3)

        final_mp3_dur = _probe_duration(ffprobe_bin, out_mp3)

        def _s(t: float) -> float:
            return round(t * time_scale, 3)

        final_blocks: list[dict[str, Any]] = []
        for blk in paced_blks:
            words_scaled = [
                {"word": w["word"], "start": _s(w["start"]), "end": _s(w["end"])}
                for w in blk["words"]
            ]
            b_start = words_scaled[0]["start"] if words_scaled else _s(blk["start"])
            b_end = words_scaled[-1]["end"] if words_scaled else _s(blk["end"])
            final_blocks.append(
                {
                    "id": blk["id"],
                    "babak": blk["babak"],
                    "role": blk["role"],
                    "text": blk["text"],
                    "start": b_start,
                    "end": b_end,
                    "words": words_scaled,
                }
            )

        chapter_labels = {
            1: "Intuisi & Kerangka",
            2: "Worked Example",
            3: "Lab Kontras",
            4: "Kuis & Jangkar",
        }
        chapters_out: list[dict[str, Any]] = []
        for ch_num in (1, 2, 3, 4):
            ch_blks = [b for b in final_blocks if b["babak"] == ch_num]
            if ch_blks:
                chapters_out.append(
                    {
                        "babak": ch_num,
                        "label": chapter_labels[ch_num],
                        "start": ch_blks[0]["start"],
                        "end": ch_blks[-1]["end"],
                    }
                )

        # Backwards-compatible modules map for UI pills
        ch_by_num = {c["babak"]: c for c in chapters_out}
        modules_out = {
            "A": {"start": 0.0, "end": ch_by_num.get(1, {}).get("end", 0.0)},
            "B": {
                "start": ch_by_num.get(2, {}).get("start", ch_by_num.get(1, {}).get("end", 0.0)),
                "end": ch_by_num.get(3, ch_by_num.get(2, {})).get("end", 0.0),
            },
            "C": {
                "start": ch_by_num.get(4, {}).get("start", 0.0),
                "end": round(final_mp3_dur, 3),
            },
        }

        quiz_out = (
            {
                "start": _s(quiz_pre["start"]),
                "end": _s(quiz_pre["end"]),
                "answer_start": _s(quiz_pre["answer_start"]),
                "duration_sec": round(_s(quiz_pre["end"]) - _s(quiz_pre["start"]), 3),
            }
            if quiz_pre is not None
            else None
        )

        sdata = script_by_ep[eid]
        timeline = {
            "episode_id": eid,
            "subbab_id": row["subbab_id"].strip(),
            "subtes": row["subtes"].strip().upper(),
            "judul_episode": row["judul_episode"].strip(),
            "voice": voice,
            "pacing_profile": profile,
            "tempo": tempo,
            "tempo_filter": tempo_method_label,
            "duration_sec": round(final_mp3_dur, 3),
            "bgm_mixed": bgm_path.exists(),
            "align_match_ratio": align_ratio,
            "chapters": chapters_out,
            "modules": modules_out,
            "quiz_pause": quiz_out,
            "blocks": final_blocks,
            "sentences": _blocks_to_sentences(final_blocks),
            "visual_cues": sdata.get("visual_cues", {}),
        }
        _atomic_write_json(out_timeline, timeline)
        update_row(eid, status_post="DONE")
        exported_timelines.append(timeline)
        print(
            f"[OK] {eid} (Prof {profile}, tempo={tempo} via {tempo_method_label}) | dur={final_mp3_dur:.2f}s | "
            f"bgm={bgm_path.exists()} | align={align_ratio:.2%} -> {out_mp3.relative_to(PROJECT_ROOT)}"
        )

    return exported_timelines


def run_dry_run_self_test() -> int:
    """Test pacing_matrix lookups & fuzzy token alignment without touching audio files or CSV."""
    cfg = load_config()
    p_a = _merge_profile_cfg("A", cfg.get("pacing_matrix", {}))
    p_b = _merge_profile_cfg("B", cfg.get("pacing_matrix", {}))
    assert float(p_a["atempo"]) == 0.90
    assert float(p_b["atempo"]) == 0.90
    assert resolve_transition_pause("chapter_end", "setup", p_a) == (2.90, False)
    assert resolve_transition_pause("chapter_end", "setup", p_b) == (3.20, False)
    assert resolve_transition_pause("step", "step", p_a) == (1.45, False)
    assert resolve_transition_pause("step", "step", p_b) == (1.75, False)
    assert resolve_transition_pause("wrong_example", "right_example", p_a) == (1.50, False)
    assert resolve_transition_pause("subconcept", "subconcept", p_a) == (1.85, False)
    assert resolve_transition_pause("quiz_pause_cue", "quiz_reveal", p_a) == (4.5, True)
    assert resolve_transition_pause("quiz_pause_cue", "quiz_reveal", p_b) == (5.0, True)
    assert resolve_transition_pause("quiz_reveal", "memory_anchor", p_a) == (1.35, False)

    aligned, ratio = align_words_with_fallback(
        ["Halo", "teman", "belajar", "UTBK."],
        [
            {"word": "Halo", "start": 0.1, "end": 0.4},
            {"word": "teman", "start": 0.45, "end": 0.8},
            {"word": "UTBK", "start": 1.2, "end": 1.7},
        ],
        total_audio_sec=2.0,
    )
    assert len(aligned) == 4 and aligned[2]["start"] >= 0.8 and aligned[2]["end"] <= 1.25
    print(f"[DRY-RUN OK] pacing_matrix & alignment fallback verified (match_ratio={ratio:.2f}).")
    return 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Step 03b V3: Unified Split, Alignment, & Pedagogical Audio Pacing.")
    parser.add_argument("--batch", type=str, default=None, help="Target batch_id (pisah koma, mis. P01-V,P05-S)")
    parser.add_argument("--dry-run", action="store_true", help="Uji pacing_matrix & alignment fallback tanpa file WAV")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    _log_bgm_status()
    if args.dry_run:
        return run_dry_run_self_test()

    cfg = load_config()
    qc_flags: list[dict[str, Any]] = []

    if args.batch:
        batch_ids = [b.strip() for b in args.batch.split(",") if b.strip()]
    else:
        ready = get_ready_batches_for_post()
        batch_ids = [b["batch_id"] for b in ready]

    if not batch_ids:
        print("[INFO] Tidak ada batch pending untuk Step 03b (butuh status_audio == RAW_DONE & status_post != DONE).")
        return 0

    for bid in batch_ids:
        process_batch_v3(bid, cfg, qc_flags)

    _atomic_write_json(
        QC_FLAGS_PATH,
        {
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "flags": qc_flags,
        },
    )
    print(f"[QC LOG] {len(qc_flags)} catatan disimpan ke {QC_FLAGS_PATH.relative_to(PROJECT_ROOT)}")
    manifest_path, manifest_summary = sync_manifest_with_timelines(WEB_LESSONS_DIR)
    print(
        f"[MANIFEST] Synced {manifest_summary['lesson_count']} lessons -> "
        f"{manifest_path.relative_to(PROJECT_ROOT)} (bgm_lofi={manifest_summary['bgm_lofi_present']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
