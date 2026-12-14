"""Step 02: Semi-Auto CLI helper (Clipboard + Downloads Folder Watcher) for manual Google AI Studio TTS."""

from __future__ import annotations

import argparse
import os
import queue
import shutil
import sys
import time
import wave
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pyperclip
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table
from watchdog.events import FileSystemEvent, FileSystemEventHandler
from watchdog.observers import Observer

from src.csv_manager import (
    get_ready_batches_for_tts,
    load_config,
    update_batch_rows,
)
from src.linter_v3 import BATCHES_TXT_DIR, compile_batch_txt, count_tts_words

try:
    import msvcrt
except ImportError:  # pragma: no cover - non-Windows fallback
    msvcrt = None  # type: ignore[assignment]

AUDIO_RAW_DIR = PROJECT_ROOT / "output" / "audio_raw"
MAX_SAFE_DURATION_SEC = 635.0
MIN_SAFE_WPM = 95.0
MAX_SAFE_WPM = 160.0
ESTIMATED_WPM = 130.0

console = Console()


class _WavDownloadHandler(FileSystemEventHandler):
    """Queue newly created or renamed .wav files in Downloads."""

    def __init__(self, event_queue: queue.Queue[Path]) -> None:
        super().__init__()
        self._queue = event_queue

    def _enqueue_if_wav(self, raw_path: str) -> None:
        path = Path(raw_path)
        if path.suffix.lower() == ".wav" and not path.name.endswith(".crdownload"):
            self._queue.put(path)

    def on_created(self, event: FileSystemEvent) -> None:
        if not event.is_directory:
            self._enqueue_if_wav(str(event.src_path))

    def on_moved(self, event: FileSystemEvent) -> None:
        if not event.is_directory and hasattr(event, "dest_path"):
            self._enqueue_if_wav(str(event.dest_path))

    def on_modified(self, event: FileSystemEvent) -> None:
        if not event.is_directory:
            self._enqueue_if_wav(str(event.src_path))


def _resolve_downloads_dir(cli_dir: str | None) -> Path:
    load_dotenv(PROJECT_ROOT / ".env")
    raw = cli_dir or os.getenv("DOWNLOADS_DIR", "").strip()
    path = Path(raw) if raw else (Path.home() / "Downloads")
    if not path.exists() or not path.is_dir():
        raise FileNotFoundError(f"DOWNLOADS_DIR tidak ditemukan: {path}")
    return path


def _wait_until_file_stable(path: Path, timeout_sec: float = 60.0) -> bool:
    """Wait until a downloaded .wav file finishes writing and is no longer locked."""
    deadline = time.monotonic() + timeout_sec
    last_size = -1
    stable_ticks = 0

    while time.monotonic() < deadline:
        if not path.exists():
            time.sleep(0.3)
            continue
        crdownload_sibling = Path(f"{path}.crdownload")
        if crdownload_sibling.exists():
            stable_ticks = 0
            time.sleep(0.4)
            continue
        try:
            size = path.stat().st_size
            # Verify file is readable (not locked by browser)
            with path.open("rb") as f:
                f.read(44)
        except OSError:
            stable_ticks = 0
            time.sleep(0.4)
            continue

        if size > 44 and size == last_size:
            stable_ticks += 1
            if stable_ticks >= 3:  # ~1.5s stable
                return True
        else:
            last_size = size
            stable_ticks = 0
        time.sleep(0.5)

    return False


def _get_wav_duration_sec(wav_path: Path) -> float:
    """Read WAV duration in seconds via soundfile (supports float/extensible WAV) with wave fallback."""
    try:
        import soundfile as sf

        info = sf.info(str(wav_path))
        if info.samplerate <= 0:
            raise ValueError(f"Sample rate WAV tidak valid ({info.samplerate}) pada {wav_path}")
        return float(info.duration)
    except ImportError:
        pass

    with wave.open(str(wav_path), "rb") as wf:
        frames = wf.getnframes()
        rate = wf.getframerate()
        if rate <= 0:
            raise ValueError(f"Sample rate WAV tidak valid ({rate}) pada {wav_path}")
        return frames / float(rate)


def _format_mm_ss(seconds: float) -> str:
    mins = int(seconds // 60)
    secs = int(round(seconds % 60))
    if secs == 60:
        mins += 1
        secs = 0
    return f"{mins:02d}:{secs:02d}"


def _render_batch_panel(
    batch: dict[str, Any],
    total_words: int,
    tts_cfg: dict[str, Any],
    session_idx: int,
    max_sessions: int,
    downloads_dir: Path,
) -> None:
    est_sec = (total_words / ESTIMATED_WPM) * 60.0
    voice = batch["voice"]
    style_key = batch["style_key"]
    style_text = tts_cfg.get("style_instructions", {}).get(style_key, "")

    table = Table.grid(padding=(0, 2))
    table.add_column(style="bold cyan", justify="right")
    table.add_column(style="white")

    ep_list = ", ".join(r["episode_id"] for r in batch["rows"])
    table.add_row("Batch ID:", f"[bold yellow]{batch['batch_id']}[/bold yellow] ({batch.get('prioritas', '-')} | {batch['subtes']})")
    table.add_row("Kuota Sesi:", f"{session_idx} / {max_sessions} batch")
    table.add_row("Episode:", ep_list)
    table.add_row("Total Kata:", f"{total_words} kata (estimasi aman ~{_format_mm_ss(est_sec)} @ 130 WPM)")
    table.add_row("", "")
    table.add_row("URL Studio:", f"[underline]{tts_cfg.get('url', 'https://aistudio.google.com/generate-speech')}[/underline]")
    table.add_row("Model LOCKED:", f"[bold green]{tts_cfg.get('model_production', 'gemini-3.8-flash-tts')}[/bold green]")
    table.add_row("Voice LOCKED:", f"[bold magenta]{voice}[/bold magenta]")
    table.add_row("Temp LOCKED:", f"[bold]{tts_cfg.get('temperature', 0.85)}[/bold]")
    table.add_row("Style Key:", f"[bold]{style_key}[/bold] -> {style_text[:72]}...")
    table.add_row("Watch Folder:", str(downloads_dir))

    console.print(
        Panel(
            table,
            title="[bold white on blue] SKOLACE TTS LAUNCHER (MANUAL AI STUDIO) [/bold white on blue]",
            subtitle="[green]Naskah batch sudah otomatis disalin ke Clipboard![/green]",
            border_style="bright_blue",
        )
    )
    console.print(
        "[bold cyan]Pintasan:[/bold cyan] "
        "[yellow][s][/yellow] Copy Style Instructions  |  "
        "[yellow][c][/yellow] Re-copy Naskah Batch  |  "
        "[yellow][k][/yellow] Skip Batch  |  "
        "[yellow][q][/yellow] Keluar\n"
        "[dim]Menunggu file .wav baru di Downloads...[/dim]"
    )


def _poll_keypress() -> str | None:
    if msvcrt is not None and msvcrt.kbhit():
        ch = msvcrt.getwch()
        return ch.lower()
    return None


def _watch_for_wav(
    downloads_dir: Path,
    batch_txt: str,
    style_text: str,
    style_key: str,
) -> tuple[str, Path | None]:
    """Wait for a new .wav download or user shortcut command."""
    baseline = {p.resolve(): p.stat().st_mtime for p in downloads_dir.glob("*.wav") if p.is_file()}
    start_ts = time.time()

    ev_queue: queue.Queue[Path] = queue.Queue()
    observer = Observer()
    observer.schedule(_WavDownloadHandler(ev_queue), str(downloads_dir), recursive=False)
    observer.start()

    try:
        while True:
            key = _poll_keypress()
            if key == "s":
                pyperclip.copy(style_text)
                console.print(f"[bold green]✓ Style Instructions ({style_key}) disalin ke clipboard![/bold green]")
            elif key == "c":
                pyperclip.copy(batch_txt)
                console.print("[bold green]✓ Naskah batch TXT disalin ulang ke clipboard![/bold green]")
            elif key == "k":
                return "skip", None
            elif key == "q":
                return "quit", None

            candidate: Path | None = None
            while not ev_queue.empty():
                p = ev_queue.get_nowait()
                if p.exists() and p.suffix.lower() == ".wav":
                    resolved = p.resolve()
                    mtime = p.stat().st_mtime
                    if resolved not in baseline or mtime > max(baseline[resolved], start_ts - 0.5):
                        candidate = p
                        break

            # Fallback scan in case filesystem event was missed
            if candidate is None:
                for p in downloads_dir.glob("*.wav"):
                    if not p.is_file():
                        continue
                    resolved = p.resolve()
                    mtime = p.stat().st_mtime
                    if resolved not in baseline and mtime >= start_ts - 1.0:
                        candidate = p
                        break

            if candidate is not None:
                console.print(f"[cyan]Terdeteksi file baru: {candidate.name} (menunggu stabil...)[/cyan]")
                if _wait_until_file_stable(candidate):
                    return "downloaded", candidate
                console.print("[yellow]File belum stabil atau hilang, lanjut memantau...[/yellow]")

            time.sleep(0.35)
    finally:
        observer.stop()
        observer.join(timeout=3.0)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Semi-Auto CLI Helper untuk download audio TTS Google AI Studio secara manual."
    )
    parser.add_argument("--prioritas", type=str, default=None, help="Filter prioritas (INTI atau PENGAYAAN)")
    parser.add_argument("--batch", type=str, default=None, help="Filter satu batch_id (mis. P01-V, B01-V)")
    parser.add_argument(
        "--max-batches",
        type=int,
        default=None,
        help="Maksimum batch per sesi (default dari prompts_config_v3.json = 8)",
    )
    parser.add_argument(
        "--downloads-dir",
        type=str,
        default=None,
        help="Override folder Downloads yang dipantau",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        config = load_config()
        tts_cfg = config.get("tts_locked_settings", {})
        max_batches = args.max_batches or int(tts_cfg.get("safe_daily_target_batches", 8))
        downloads_dir = _resolve_downloads_dir(args.downloads_dir)

        ready_batches = get_ready_batches_for_tts(prioritas=args.prioritas, batch_id=args.batch)
        if not ready_batches:
            console.print(
                "[yellow]Tidak ada batch siap TTS (pastikan status_script == SCRIPT_OK, status_math_qc == MATH_OK/NA, dan status_audio == TODO/AUDIO_CHECK).[/yellow]"
            )
            return 0

        AUDIO_RAW_DIR.mkdir(parents=True, exist_ok=True)
        processed_count = 0

        for batch in ready_batches:
            if processed_count >= max_batches:
                console.print(
                    Panel(
                        f"Batas aman sesi harian ({max_batches} batch) tercapai.\n"
                        f"Reset kuota AI Studio pada {tts_cfg.get('reset_time_wib', '15:00')} WIB.",
                        title="[bold yellow]KUOTA SESI TERCAPAI[/bold yellow]",
                        border_style="yellow",
                    )
                )
                break

            batch_id = batch["batch_id"]
            voice = batch["voice"]
            style_key = batch["style_key"]
            style_text = tts_cfg.get("style_instructions", {}).get(style_key, "")

            txt_path = BATCHES_TXT_DIR / f"{batch_id}.txt"
            if not txt_path.exists():
                compiled = compile_batch_txt(batch_id)
                if compiled is None:
                    console.print(f"[red]Lewati {batch_id}: file {txt_path} belum tersedia.[/red]")
                    continue

            batch_txt = txt_path.read_text(encoding="utf-8")
            total_words = count_tts_words(batch_txt)
            pyperclip.copy(batch_txt)

            _render_batch_panel(
                batch=batch,
                total_words=total_words,
                tts_cfg=tts_cfg,
                session_idx=processed_count + 1,
                max_sessions=max_batches,
                downloads_dir=downloads_dir,
            )

            action, wav_src = _watch_for_wav(
                downloads_dir=downloads_dir,
                batch_txt=batch_txt,
                style_text=style_text,
                style_key=style_key,
            )

            if action == "quit":
                console.print("[yellow]Sesi TTS dihentikan oleh pengguna.[/yellow]")
                break
            if action == "skip" or wav_src is None:
                console.print(f"[yellow]Batch {batch_id} dilewati.[/yellow]\n")
                continue

            dest_wav = AUDIO_RAW_DIR / f"{batch_id}_{voice}.wav"
            shutil.move(str(wav_src), str(dest_wav))

            duration_sec = _get_wav_duration_sec(dest_wav)
            wpm = total_words / (duration_sec / 60.0) if duration_sec > 0 else 0.0

            is_too_long = duration_sec > MAX_SAFE_DURATION_SEC
            is_bad_wpm = wpm < MIN_SAFE_WPM or wpm > MAX_SAFE_WPM

            if is_too_long or is_bad_wpm:
                reasons = []
                if is_too_long:
                    reasons.append(f"Durasi {duration_sec:.1f}s > {MAX_SAFE_DURATION_SEC:.0f}s (rawan terpotong 10m55s)")
                if is_bad_wpm:
                    reasons.append(f"Kecepatan bicara {wpm:.1f} WPM di luar rentang [{MIN_SAFE_WPM:.0f}, {MAX_SAFE_WPM:.0f}]")

                console.print(
                    Panel(
                        "\n".join(reasons) + f"\nFile tersimpan di: {dest_wav}",
                        title="[bold white on red] PERINGATAN QC AUDIO RAW [/bold white on red]",
                        border_style="red",
                    )
                )
                choice = Prompt.ask(
                    "Pilih status CSV untuk batch ini",
                    choices=["AUDIO_CHECK", "RAW_DONE"],
                    default="AUDIO_CHECK",
                )
                new_status = choice
            else:
                console.print(
                    Panel(
                        f"File: {dest_wav.name}\n"
                        f"Durasi: {_format_mm_ss(duration_sec)} ({duration_sec:.1f}s) | Pace: {wpm:.1f} WPM\n"
                        f"Status CSV -> RAW_DONE",
                        title="[bold green]QC AUDIO RAW LOLOS[/bold green]",
                        border_style="green",
                    )
                )
                new_status = "RAW_DONE"

            update_batch_rows(batch_id, status_audio=new_status)
            processed_count += 1
            console.print()

    except KeyboardInterrupt:
        console.print("\n[yellow]Dihentikan dengan Ctrl+C. CSV tetap aman.[/yellow]")
        return 130

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
