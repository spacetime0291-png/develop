"""Shared SSOT manifest syncer: derives web_player/lessons/manifest.json from timeline.json & scene.json."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LESSONS_DIR = PROJECT_ROOT / "web_player" / "lessons"
DEFAULT_BGM_PATH = PROJECT_ROOT / "assets_audio" / "bgm_lofi.wav"
AUDIO_PREVIEW_FILES = ("audio_paced.mp3", "audio_preview.mp3", "audio.mp3", "preview.mp3")


def _read_json_if_valid(path: Path) -> dict[str, Any] | None:
    if not path.exists() or not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except Exception as exc:
        print(f"[MANIFEST WARN] Gagal membaca {path}: {exc}")
        return None


def _atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".manifest_", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
        os.replace(tmp_name, path)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


def sync_manifest_with_timelines(lessons_dir: Path | None = None) -> tuple[Path, dict[str, Any]]:
    """Scan lesson directories and write SSOT manifest.json (timeline.json duration_sec prioritized)."""
    target_dir = Path(lessons_dir) if lessons_dir is not None else DEFAULT_LESSONS_DIR
    bgm_lofi_present = DEFAULT_BGM_PATH.exists()

    lessons: list[dict[str, Any]] = []
    if target_dir.exists():
        for child in sorted(target_dir.iterdir()):
            if not child.is_dir():
                continue
            scene_file = child / "scene.json"
            timeline_file = child / "timeline.json"
            has_scene = scene_file.exists()
            has_timeline = timeline_file.exists()
            has_audio = any((child / fname).exists() for fname in AUDIO_PREVIEW_FILES)
            if not (has_scene or (has_timeline and has_audio)):
                continue

            tl_data = _read_json_if_valid(timeline_file) or {}
            sc_data = _read_json_if_valid(scene_file) or {}
            if not tl_data and not sc_data:
                continue

            tl_dur = tl_data.get("duration_sec")
            sc_dur = sc_data.get("duration_sec")
            raw_dur = tl_dur if isinstance(tl_dur, (int, float)) and float(tl_dur) > 0 else (sc_dur or 0)
            duration_sec = round(float(raw_dur), 3) if raw_dur else 0.0

            is_v10 = str(sc_data.get("schema_version") or "") == "10.0"
            if is_v10:
                schema_version = "10.0"
                scene_count = len(sc_data.get("stages") or [])
            elif sc_data:
                schema_version = str(
                    sc_data.get("schema_version")
                    or sc_data.get("choreography_version")
                    or ("10.0" if isinstance(sc_data.get("stages"), list) else "3.0")
                )
                scene_count = (
                    len(sc_data.get("stages") or [])
                    if isinstance(sc_data.get("stages"), list) and "scenes" not in sc_data
                    else len(sc_data.get("scenes") or [])
                )
            else:
                schema_version = "timeline_only"
                scene_count = 0

            bgm_mixed = bool(tl_data.get("bgm_mixed", False))
            preview_only = bool(sc_data.get("preview_only", False)) if sc_data else not has_audio

            lessons.append(
                {
                    "episode_id": child.name,
                    "subbab_id": child.name,
                    "subtes": str(sc_data.get("subtes") or tl_data.get("subtes") or ""),
                    "judul": str(sc_data.get("judul") or tl_data.get("judul_episode") or child.name),
                    "voice": str(sc_data.get("voice") or tl_data.get("voice") or "Varo"),
                    "companion_sheet": str(sc_data.get("companion_sheet") or "NONE"),
                    "duration_sec": duration_sec,
                    "preview_only": preview_only,
                    "scene_count": scene_count,
                    "schema_version": schema_version,
                    "bgm_mixed": bgm_mixed,
                }
            )

    manifest_path = target_dir / "manifest.json"
    _atomic_write_json(
        manifest_path,
        {
            "lessons": lessons,
            "bgm_lofi_present": bgm_lofi_present,
        },
    )
    summary: dict[str, Any] = {
        "manifest_path": str(manifest_path),
        "lesson_count": len(lessons),
        "episodes": [item["episode_id"] for item in lessons],
        "durations": {item["episode_id"]: item["duration_sec"] for item in lessons},
        "bgm_lofi_path": str(DEFAULT_BGM_PATH),
        "bgm_lofi_present": bgm_lofi_present,
        "bgm_mixed_count": sum(1 for item in lessons if item["bgm_mixed"]),
    }
    return manifest_path, summary
