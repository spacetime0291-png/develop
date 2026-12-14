"""Step 01: Generate Dual-Track JSON scripts via Playwright CDP (:9222) and compile batch TXT files.

Dilengkapi arsitektur otomasi matang (selaras dengan pipeline CDP produksi):
1. Deteksi Limit Kuota & Auto-Cooldown Recovery (default 5 jam + --reset-jam / --sleep-awal / --wait-start / --no-wait)
   serta Post-Response Model/Limit Guard (membuang respons jika UI jatuh ke model ringan).
2. 5 Lapis Anti-Bot Detection & Human-Like Pacing:
   - Clean New Chat baru untuk SETIAP prompt (termasuk auto-repair retry, default --new-chat-every 1)
   - Humanized Mouse Movement & Click (random offset 30%-70%)
   - Natural OS Clipboard Paste (Ctrl+V via Win32 ctypes + fallback) + Reading Scroll
   - Jitter delay acak antar prompt (1-3 menit / 60-180s) & Human Rest Break berkala (10-15 menit tiap 3-6 prompt)
   - Circuit Breaker otomatis untuk redirect accounts.google.com / CAPTCHA
3. Auto Switch Model ke Neon Medium (default "Neon Medium") dengan verifikasi Thinking Level
   sebelum dan sesudah generasi respons.
"""

from __future__ import annotations

import argparse
import ctypes
from ctypes import wintypes
import datetime
from datetime import timedelta
import json
import logging
import os
import random
import re
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - optional during bare dry-run
    def load_dotenv(*_args: Any, **_kwargs: Any) -> bool:
        return False

try:
    from rich import box
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
except ImportError:  # pragma: no cover - minimal fallback if rich absent
    box = None  # type: ignore[assignment]
    Console = None  # type: ignore[assignment,misc]
    Panel = None  # type: ignore[assignment,misc]
    Table = None  # type: ignore[assignment,misc]

from src.csv_manager import (
    count_script_statuses,
    get_active_batches,
    get_pending_scripts,
    load_config,
    load_rows,
    update_row,
)
from src.linter_v3 import (
    SCRIPTS_JSON_DIR,
    build_repair_prompt,
    compile_batch_txt,
    count_tts_words,
    extract_json_from_response,
    lint_script_data,
)
from src.prompt_builder_v3 import build_prompt, get_expected_quiz_spec, load_episode_spec

console = Console(width=110) if Console is not None else None

# ==============================================================================
# DOM SELECTORS UNTUK WEB CHAT GEMINI (Kompatibel dengan Gemini Web UI terbaru)
# ==============================================================================
SELECTORS: dict[str, str] = {
    "chat_input": (
        'div[data-test-id="prompt-input"][contenteditable="true"], '
        '[data-test-id="prompt-input"][contenteditable="true"], '
        'div[contenteditable="true"].ql-editor, '
        'div[contenteditable="true"][role="textbox"], '
        'div[contenteditable="true"][aria-label*="prompt" i], '
        'div.ProseMirror[contenteditable="true"], '
        'textarea#prompt-textarea, '
        'textarea[placeholder]'
    ),
    "send_button": (
        'button[data-test-id="send-button"], '
        'button[aria-label*="Send message" i], '
        'button[aria-label*="Send" i], '
        'button[aria-label*="Kirim" i], '
        'button[data-testid="send-button"], '
        '.send-button-container button'
    ),
    "stop_indicator": (
        'button[data-test-id="stop-button"], '
        'button[aria-label*="Stop" i], '
        'button[aria-label*="Cancel" i], '
        'button[aria-label*="Hentikan" i], '
        'button:has-text("Stop generating"), '
        'button[data-testid="stop-button"], '
        'mat-icon[data-mat-icon-name="stop"], '
        '[data-mat-icon-name="stop"], '
        'mat-icon[fonticon="stop"], '
        '.stop-icon'
    ),
    "thinking_indicator": (
        '[data-test-id="thinking-indicator"], '
        '[data-test-id*="thinking" i], '
        '.thinking-indicator, '
        'model-thoughts .loading-indicator, '
        'model-thoughts mat-progress-spinner, '
        '.thought-process-loading, '
        '[role="progressbar"], '
        'mat-progress-spinner'
    ),
    "response_container": (
        '[data-test-id="model-response"], '
        'section[aria-label="Gemini"], '
        'model-response, '
        '[data-message-author-role="assistant"]'
    ),
    "response_answer_content": (
        'message-content .markdown, '
        'model-response-content .markdown, '
        '.markdown-main-panel, '
        'message-content, '
        'model-response-content, '
        '.markdown, '
        '[data-test-id="model-response"]'
    ),
    "response_toolbar": (
        '[data-test-id="chat-response-action-bar"], '
        '[role="toolbar"][aria-label*="Response" i], '
        'button[data-test-id="response-copy-button"], '
        'button[data-test-id="response-thumbs-up-button"], '
        'message-actions, '
        'button[aria-label*="Good response" i], '
        'button[aria-label*="Respons bagus" i], '
        'button[aria-label*="Bad response" i], '
        'button[aria-label*="Copy response" i], '
        'button[aria-label*="Salin respons" i], '
        '.response-footer'
    ),
    "new_chat_button": (
        '[data-test-id="new-chat-button"]:visible, '
        '[aria-label*="New chat" i]:visible, '
        '[aria-label*="Chat baru" i]:visible, '
        '[aria-label*="Percakapan baru" i]:visible, '
        '[data-test-id="side-nav-sparkle-button"]:visible, '
        'a[data-testid="create-new-chat-button"]:visible, '
        'button[data-testid="new-chat-button"]:visible, '
        'a[href="/app"]:visible'
    ),
    "mode_switcher_button": (
        'button[data-test-id="bard-mode-menu-button"], '
        '[data-test-id="bard-mode-menu-button"], '
        'button[aria-label*="Selected model" i], '
        'button[aria-keyshortcuts="Control+Shift+M"], '
        '[data-test-id="bard-mode-menu-button"] button, '
        'bard-mode-switcher button, '
        '#app-root chat-app bard-mode-switcher button, '
        'button[aria-label*="mode picker" i], '
        'input-area-v2 bard-mode-switcher button'
    ),
}

LOGS_DIR = PROJECT_ROOT / "output" / "logs"
LOG_FILE = LOGS_DIR / "01_gen_script.log"
DEFAULT_GEMINI_URL = "https://gemini.google.com/app"
DEFAULT_TARGET_MODEL = "Neon Medium"

MAX_REPAIR_RETRIES = 2
NEW_CHAT_EVERY_N = 1
GEN_START_TIMEOUT_SEC = 35.0
RESPONSE_TIMEOUT_SEC = 360.0
STREAM_STALL_TIMEOUT_SEC = 240.0
STABLE_TEXT_WINDOW_SEC = 2.5
POLL_INTERVAL_SEC = 0.5
OFFLINE_POLL_INTERVAL_SEC = 30.0
DEFAULT_OFFLINE_WAIT_MINUTES = 60.0
DEFAULT_MAX_CONSECUTIVE_RUNTIME_ERRORS = 3

NETWORK_ERROR_KEYWORDS = [
    "err_internet_disconnected",
    "err_name_not_resolved",
    "err_network_changed",
    "err_connection_reset",
    "err_connection_timed_out",
    "err_address_unreachable",
    "you're offline",
    "you are offline",
    "no internet",
    "tidak ada koneksi",
    "periksa koneksi",
    "check your internet",
    "network error",
    "failed to fetch",
    "couldn't reach",
    "unable to connect",
]

ERROR_LIMIT_KEYWORDS = [
    "you've reached your limit",
    "you have reached your limit",
    "anda telah mencapai batas",
    "kuota habis",
    "limit tercapai",
    "rate limit",
    "too many requests",
    "terlalu banyak permintaan",
    "please try again later",
    "try again later",
    "coba lagi nanti",
    "resource exhausted",
    "model is overloaded",
    "model sedang sibuk",
    "unusual traffic",
    "switched to fast",
    "switched to flash",
    "switched to a lighter model",
    "dialihkan ke model",
    "beralih ke model",
    "thinking is disabled",
    "thinking disabled",
    "usage limit",
    "pro limit",
]

SAFETY_REFUSAL_PHRASES = [
    "saya adalah model bahasa",
    "saya hanya model bahasa",
    "sebagai model bahasa",
    "ai berbasis teks",
    "hanya menghasilkan teks",
    "tidak dirancang untuk itu",
    "tidak diprogram untuk",
    "di luar kemampuan saya",
    "tidak dapat membantu dengan",
    "maaf, saya tidak dapat",
    "maaf, saya tidak bisa",
    "i'm a language model",
    "i am a language model",
    "as a language model",
    "text-based ai",
    "not designed to",
    "can't help with that",
    "cannot assist with",
]


class QuotaLimitException(Exception):
    """Raised when Gemini quota/rate limit, disabled model option, or light-model fallback is detected."""


class CircuitBreakerException(Exception):
    """Raised on login redirect (accounts.google.com), CAPTCHA challenge, or repeated safety refusals."""


class SafetyRefusalException(Exception):
    """Raised when the model responds with a safety/friction refusal instead of script JSON."""

    def __init__(self, message: str, raw_snippet: str = "") -> None:
        super().__init__(message)
        self.raw_snippet = raw_snippet


class NetworkOfflineException(Exception):
    """Raised when browser/network offline state or internet disconnection is detected."""


def _log_print(msg: str, rich_msg: str | None = None, level: int = logging.INFO) -> None:
    logging.log(level, msg)
    if console is not None:
        console.print(rich_msg if rich_msg is not None else msg)
    else:
        print(msg)


def _print_panel(body: str, title: str, border_style: str = "cyan") -> None:
    if console is not None and Panel is not None:
        console.print(Panel(body, title=title, border_style=border_style, box=box.ROUNDED if box else None))
    else:
        print(f"\n=== {title} ===\n{body}\n")


def setup_logging() -> None:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    root_logger = logging.getLogger()
    if not root_logger.handlers:
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s [%(levelname)s] %(message)s",
            handlers=[logging.FileHandler(LOG_FILE, encoding="utf-8")],
        )


def format_duration(seconds: float) -> str:
    """Format duration in seconds into human-readable Indonesian text."""
    secs = int(max(0, seconds))
    h = secs // 3600
    m = (secs % 3600) // 60
    s = secs % 60
    if h > 0:
        return f"{h} jam {m} menit {s} detik"
    if m > 0:
        return f"{m} menit {s} detik"
    return f"{s} detik"


def parse_reset_time_to_hours(reset_time_str: str) -> float:
    """Compute hours from now until target HH:MM reset time (today or tomorrow)."""
    clean_str = reset_time_str.strip()
    match = re.match(r"^(\d{1,2})[:.](\d{2})$", clean_str)
    if not match:
        raise ValueError(
            f"Format jam reset tidak valid '{reset_time_str}'. Gunakan format HH:MM 24 jam (contoh: 15:00)."
        )
    target_hour = int(match.group(1))
    target_min = int(match.group(2))
    if not (0 <= target_hour <= 23 and 0 <= target_min <= 59):
        raise ValueError(f"Nilai jam atau menit tidak valid dalam '{reset_time_str}'.")

    now = datetime.datetime.now()
    target_dt = now.replace(hour=target_hour, minute=target_min, second=0, microsecond=0)
    if target_dt <= now:
        target_dt += timedelta(days=1)

    return (target_dt - now).total_seconds() / 3600.0


def detect_limit_in_text(text: str) -> str | None:
    """Return matching limit/rate-limit keyword if text indicates quota exhaustion."""
    if not text:
        return None
    low = text.lower()
    for kw in ERROR_LIMIT_KEYWORDS:
        if kw in low:
            return kw
    return None


def detect_network_error_in_text(text: str) -> str | None:
    """Return matching network/offline keyword if text indicates internet disconnection."""
    if not text:
        return None
    low = text.lower()
    for kw in NETWORK_ERROR_KEYWORDS:
        if kw in low:
            return kw
    return None


def _is_network_exception(exc: Exception) -> bool:
    """Return True if an exception message reflects a network/connection failure."""
    low = str(exc).lower()
    markers = (
        "net::err_",
        "err_internet_disconnected",
        "err_name_not_resolved",
        "err_network_changed",
        "err_connection_",
        "err_address_unreachable",
        "econnrefused",
        "enotfound",
        "connection aborted",
        "connection reset",
        "network error",
    )
    return any(m in low for m in markers)


def _probe_connectivity(page: Any, target_url: str | None = None) -> bool:
    """Check navigator.onLine and perform a short no-cors fetch from the browser page."""
    try:
        url = (page.url or "").lower()
        if url.startswith("chrome-error://"):
            return False
        if not page.evaluate("() => navigator.onLine"):
            return False
    except Exception:
        return False

    probe_url = target_url or DEFAULT_GEMINI_URL
    try:
        cur_url = page.url or ""
        if cur_url.startswith(("http://", "https://")):
            probe_url = cur_url
    except Exception:
        pass

    try:
        ok = page.evaluate(
            """async (url) => {
                const ctrl = new AbortController();
                const timer = setTimeout(() => ctrl.abort(), 4000);
                try {
                    await fetch(url, { mode: 'no-cors', cache: 'no-store', signal: ctrl.signal });
                    return true;
                } catch (_) {
                    return false;
                } finally {
                    clearTimeout(timer);
                }
            }""",
            probe_url,
        )
        return bool(ok)
    except Exception:
        return False


def is_safety_refusal(response_text: str) -> bool:
    """Detect safety/soft-friction refusal phrases when no JSON delimiters are present."""
    if not response_text or "<<<JSON_START>>>" in response_text:
        return False
    low = response_text.lower()
    return any(phrase in low for phrase in SAFETY_REFUSAL_PHRASES)


def _atomic_write_json(path: Path, data: Any) -> None:
    """Write JSON atomically using .tmp + os.replace."""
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


# ==============================================================================
# NATIVE WINDOWS CLIPBOARD & 5-LAYER ANTI-BOT HELPERS
# ==============================================================================
def set_windows_clipboard_text(text: str) -> bool:
    """Copy text to Windows Clipboard using Win32 ctypes API (with pyperclip fallback)."""
    if sys.platform == "win32":
        try:
            GMEM_MOVEABLE = 0x0002
            CF_UNICODETEXT = 13
            user32 = ctypes.windll.user32
            kernel32 = ctypes.windll.kernel32

            kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
            kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
            kernel32.GlobalLock.restype = ctypes.c_void_p
            kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
            kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
            user32.SetClipboardData.restype = wintypes.HANDLE
            user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]

            opened = False
            for _ in range(5):
                if user32.OpenClipboard(None):
                    opened = True
                    break
                time.sleep(0.05)

            if opened:
                try:
                    user32.EmptyClipboard()
                    data = text.encode("utf-16-le") + b"\x00\x00"
                    h_mem = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(data))
                    if h_mem:
                        ptr = kernel32.GlobalLock(h_mem)
                        ctypes.memmove(ptr, data, len(data))
                        kernel32.GlobalUnlock(h_mem)
                        user32.SetClipboardData(CF_UNICODETEXT, h_mem)
                        return True
                finally:
                    user32.CloseClipboard()
        except Exception:
            pass

    try:
        import pyperclip

        pyperclip.copy(text)
        return True
    except Exception:
        return False


def get_windows_clipboard_text() -> str:
    """Read text from Windows Clipboard using Win32 ctypes API (with pyperclip fallback)."""
    if sys.platform == "win32":
        try:
            CF_UNICODETEXT = 13
            user32 = ctypes.windll.user32
            kernel32 = ctypes.windll.kernel32

            user32.GetClipboardData.restype = wintypes.HANDLE
            user32.GetClipboardData.argtypes = [wintypes.UINT]
            kernel32.GlobalLock.restype = ctypes.c_void_p
            kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
            kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]

            if user32.IsClipboardFormatAvailable(CF_UNICODETEXT):
                opened = False
                for _ in range(5):
                    if user32.OpenClipboard(None):
                        opened = True
                        break
                    time.sleep(0.05)

                if opened:
                    try:
                        h_data = user32.GetClipboardData(CF_UNICODETEXT)
                        if h_data:
                            ptr = kernel32.GlobalLock(h_data)
                            if ptr:
                                try:
                                    return ctypes.wstring_at(ptr)
                                finally:
                                    kernel32.GlobalUnlock(h_data)
                    finally:
                        user32.CloseClipboard()
        except Exception:
            pass

    try:
        import pyperclip

        return str(pyperclip.paste() or "")
    except Exception:
        return ""


def _get_input_text_len(input_box: Any) -> int:
    """Read current text length for both contenteditable elements and <textarea>."""
    try:
        length = input_box.evaluate(
            "el => ((el.value !== undefined ? el.value : el.innerText) || '').trim().length"
        )
        return int(length or 0)
    except Exception:
        try:
            return len(input_box.inner_text().strip())
        except Exception:
            return 0


class AntiRPMPacing:
    """Layer 4: Sliding-window Requests-Per-Minute limiter to prevent rapid-fire burst detection."""

    def __init__(self, max_rpm: int = 3) -> None:
        self.max_rpm = max(1, int(max_rpm))
        self.request_timestamps: list[float] = []

    def before_request(self) -> None:
        """Ensure requests in the last 60s stay within max_rpm."""
        now = time.time()
        self.request_timestamps = [t for t in self.request_timestamps if now - t < 60.0]

        if len(self.request_timestamps) >= self.max_rpm:
            oldest = self.request_timestamps[0]
            wait_sec = max(1.5, 60.0 - (now - oldest) + random.uniform(2.0, 5.0))
            _log_print(
                f"Anti-RPM Pacing: batas {self.max_rpm} req/menit tercapai, menunggu {wait_sec:.1f}s...",
                f"  [dim cyan][Anti-RPM Pacing][/dim cyan] Batas {self.max_rpm} req/menit, jeda {wait_sec:.1f}s...",
            )
            time.sleep(wait_sec)
            now = time.time()
            self.request_timestamps = [t for t in self.request_timestamps if now - t < 60.0]

        self.request_timestamps.append(time.time())


def human_click(page: Any, locator: Any) -> None:
    """Layer 2: Humanized Mouse Movement & Click (curved 2-step path into 30%-70% bounding box)."""
    try:
        locator.scroll_into_view_if_needed(timeout=4000)
    except Exception:
        pass

    box_rect = locator.bounding_box()
    if not box_rect:
        locator.click(force=True)
        return

    target_x = box_rect["x"] + box_rect["width"] * random.uniform(0.30, 0.70)
    target_y = box_rect["y"] + box_rect["height"] * random.uniform(0.30, 0.70)

    # Subtle curved approach before landing on target
    mid_x = target_x + random.uniform(-35.0, 35.0)
    mid_y = target_y + random.uniform(-25.0, 25.0)
    page.mouse.move(mid_x, mid_y, steps=random.randint(6, 12))
    time.sleep(random.uniform(0.05, 0.14))
    page.mouse.move(target_x, target_y, steps=random.randint(10, 20))
    time.sleep(random.uniform(0.15, 0.45))
    page.mouse.down()
    time.sleep(random.uniform(0.05, 0.12))
    page.mouse.up()


def human_reading_scroll(page: Any) -> None:
    """Layer 3: Emulate natural human reading scroll after response completes."""
    try:
        for _ in range(random.randint(1, 2)):
            page.mouse.wheel(0, random.randint(180, 420))
            time.sleep(random.uniform(0.7, 1.5))
    except Exception:
        pass


def human_paste_prompt(page: Any, input_box: Any, prompt_text: str) -> None:
    """Layer 3: Paste prompt naturally via OS Clipboard (Ctrl+V) — never raw DOM fill()."""
    human_click(page, input_box)
    time.sleep(random.uniform(0.45, 0.95))

    if _get_input_text_len(input_box) > 0:
        page.keyboard.press("Control+a")
        time.sleep(random.uniform(0.08, 0.18))
        page.keyboard.press("Backspace")
        time.sleep(random.uniform(0.15, 0.30))

    min_expected_len = min(30, max(1, len(prompt_text.strip()) // 2))

    # 1. Primary: OS Clipboard Ctrl+V (Win32 ctypes / pyperclip)
    if set_windows_clipboard_text(prompt_text):
        page.keyboard.press("Control+v")
        time.sleep(random.uniform(0.8, 1.5))
        if _get_input_text_len(input_box) >= min_expected_len:
            _log_print(
                f"Prompt di-paste via OS Clipboard Ctrl+V ({len(prompt_text):,} chars).",
                f"  [dim green][Input Prompt ✓][/dim green] Paste via OS Clipboard (Ctrl+V) [{len(prompt_text):,} karakter].",
            )
            time.sleep(random.uniform(1.0, 2.0))
            return

    # 2. Fallback: Browser Clipboard API + Ctrl+V
    try:
        page.evaluate("(text) => navigator.clipboard.writeText(text)", prompt_text)
        time.sleep(random.uniform(0.15, 0.30))
        page.keyboard.press("Control+v")
        time.sleep(random.uniform(0.8, 1.4))
        if _get_input_text_len(input_box) >= min_expected_len:
            _log_print(
                f"Prompt di-paste via Browser Clipboard Ctrl+V ({len(prompt_text):,} chars).",
                f"  [dim green][Input Prompt ✓][/dim green] Paste via Browser Clipboard (Ctrl+V) [{len(prompt_text):,} karakter].",
            )
            time.sleep(random.uniform(1.0, 1.8))
            return
    except Exception:
        pass

    # 3. Last-resort fallback: keyboard.insert_text (no raw fill DOM injection)
    _log_print(
        "Clipboard paste tidak terdeteksi, fallback ke page.keyboard.insert_text.",
        "  [dim yellow][Input Warning][/dim yellow] Clipboard paste tidak terdeteksi, fallback insert_text...",
        logging.WARNING,
    )
    page.keyboard.insert_text(prompt_text)
    time.sleep(random.uniform(1.1, 2.0))


def _sleep_prompt_jitter(delay_min: float, delay_max: float, reason: str = "Jeda antar prompt") -> None:
    """Layer 4: Wait a randomized human-like delay (default 1-3 minutes) between consecutive prompts."""
    low, high = sorted((max(0.0, float(delay_min)), max(0.0, float(delay_max))))
    delay_sec = random.uniform(low, high)
    if delay_sec <= 0.0:
        return

    now_dt = datetime.datetime.now()
    resume_dt = now_dt + timedelta(seconds=delay_sec)
    dur_str = format_duration(delay_sec)
    _log_print(
        f"{reason}: {dur_str} ({now_dt.strftime('%H:%M:%S')} -> {resume_dt.strftime('%H:%M:%S')})",
        f"  [dim cyan][⏳ {reason}][/dim cyan] {dur_str} "
        f"([cyan]{now_dt.strftime('%H:%M:%S')}[/cyan] -> [green]{resume_dt.strftime('%H:%M:%S')}[/green])...",
    )

    end_time = time.time() + delay_sec
    while time.time() < end_time:
        rem = end_time - time.time()
        if rem <= 0:
            break
        time.sleep(min(5.0, rem))


def take_human_rest_break(
    items_done: int,
    break_duration_seconds: float,
    next_episode_id: str = "",
) -> None:
    """Layer 4: Periodic human rest break (10-15 minutes every 3-6 prompts)."""
    now_dt = datetime.datetime.now()
    target_dt = now_dt + timedelta(seconds=break_duration_seconds)
    dur_str = format_duration(break_duration_seconds)

    info_text = (
        f"[bold yellow]JEDA ISTIRAHAT ALAMI (HUMAN REST BREAK)[/bold yellow]\n\n"
        f"  • Prompt Terkirim   : [bold green]{items_done} prompt berturut-turut[/bold green]\n"
        f"  • Durasi Istirahat  : [bold cyan]{dur_str}[/bold cyan]\n"
        f"  • Waktu Mulai       : [cyan]{now_dt.strftime('%H:%M:%S')}[/cyan]\n"
        f"  • Otomatis Lanjut   : [bold green]{target_dt.strftime('%H:%M:%S')}[/bold green]\n"
        + (f"  • Episode Berikut   : [bold white]{next_episode_id}[/bold white]\n\n" if next_episode_id else "\n")
        + "[dim]Pola jeda alami untuk menjaga reputasi akun & menghindari deteksi bot.[/dim]"
    )
    _print_panel(info_text, "[bold yellow]HUMAN REST BREAK (ANTI-BOT)[/bold yellow]", "yellow")
    logging.info(f"Human rest break {dur_str} dimulai; lanjut jam {target_dt.strftime('%H:%M:%S')}.")

    end_time = time.time() + break_duration_seconds
    last_logged_min = -1
    while time.time() < end_time:
        rem_secs = int(end_time - time.time())
        if rem_secs <= 0:
            break
        rem_mins = rem_secs // 60
        if rem_mins > 0 and rem_mins % 5 == 0 and rem_mins != last_logged_min:
            _log_print(
                f"Sedang istirahat, sisa: {format_duration(rem_secs)}",
                f"  [dim][Sedang Istirahat] Sisa waktu: {format_duration(rem_secs)} (Target: {target_dt.strftime('%H:%M:%S')})[/dim]",
            )
            last_logged_min = rem_mins
        time.sleep(min(10, rem_secs))

    _log_print(
        f"Human rest break selesai ({dur_str}).",
        f"\n[bold green][Istirahat Selesai ✓][/bold green] {dur_str} selesai! Melanjutkan antrean...\n",
    )


# ==============================================================================
# HEALTH CHECK (CIRCUIT BREAKER + LIMIT DETECTION)
# ==============================================================================
def check_page_health(page: Any, additional_text: str = "") -> None:
    """Layer 5: Detect offline/network drop, login redirect, CAPTCHA, and UI quota/rate-limit banners."""
    try:
        url = page.url.lower()
        if url.startswith("chrome-error://"):
            raise NetworkOfflineException(
                f"Browser berada di halaman error jaringan ({page.url}). Koneksi WiFi/internet terputus."
            )
        if "accounts.google.com" in url:
            raise CircuitBreakerException(
                "Terdeteksi redirect ke accounts.google.com! Sesi login berakhir atau membutuhkan verifikasi ulang."
            )
    except (CircuitBreakerException, NetworkOfflineException):
        raise
    except Exception:
        pass

    try:
        if not page.evaluate("() => navigator.onLine"):
            raise NetworkOfflineException(
                "Browser melaporkan status offline (navigator.onLine = false)."
            )
    except NetworkOfflineException:
        raise
    except Exception:
        pass

    try:
        captchas = page.locator(
            "iframe[src*='recaptcha'], iframe[src*='captcha'], div.g-recaptcha, "
            "iframe[src*='challenges.cloudflare.com'], .challenge-form, #captcha, [id*='recaptcha']"
        )
        cnt = captchas.count()
        for i in range(cnt):
            if captchas.nth(i).is_visible():
                raise CircuitBreakerException(
                    "Terdeteksi tantangan CAPTCHA / anti-bot challenge di layar browser! Selesaikan manual di Chrome."
                )
    except CircuitBreakerException:
        raise
    except Exception:
        pass

    if additional_text and len(additional_text) < 500 and "<<<JSON_START>>>" not in additional_text:
        net_kw = detect_network_error_in_text(additional_text)
        if net_kw:
            raise NetworkOfflineException(
                f"Indikator error jaringan terdeteksi pada respons: '{net_kw}'"
            )
        matched_kw = detect_limit_in_text(additional_text)
        if matched_kw:
            raise QuotaLimitException(
                f"Indikator limit/rate-limit terdeteksi pada respons: '{matched_kw}'"
            )

    try:
        err_loc = page.locator(
            "mat-snack-bar-container, [role='alert'], .toast, "
            "span.ai-credits-input-plate-indicator-title, "
            "span.inline-upgrade-banner-sr-text, "
            "[class*='credits-indicator'], "
            ".error-message, .error-container, .response-error, "
            "[data-test-id='error-message']"
        )
        cnt = err_loc.count()
        for i in range(cnt):
            el = err_loc.nth(i)
            if el.is_visible():
                txt = el.inner_text().strip()
                net_kw = detect_network_error_in_text(txt)
                if net_kw:
                    raise NetworkOfflineException(
                        f"Indikator offline/jaringan aktif di UI ({net_kw}): '{txt[:160]}'"
                    )
                matched_kw = detect_limit_in_text(txt)
                if matched_kw:
                    raise QuotaLimitException(
                        f"Indikator limit/rate-limit aktif di UI ({matched_kw}): '{txt[:160]}'"
                    )
    except (QuotaLimitException, NetworkOfflineException):
        raise
    except Exception:
        pass

    try:
        body_text = page.locator("body").inner_text().lower()
        for net_sig in (
            "err_internet_disconnected",
            "err_name_not_resolved",
            "no internet",
            "tidak ada koneksi",
            "you're offline",
            "you are offline",
        ):
            if net_sig in body_text:
                raise NetworkOfflineException(
                    f"Indikator koneksi terputus terdeteksi di halaman: '{net_sig}'"
                )
        for body_sig in (
            "you've reached your limit",
            "you have reached your limit",
            "terlalu banyak permintaan",
            "unusual traffic",
        ):
            if body_sig in body_text:
                raise QuotaLimitException(
                    f"Indikator limit/rate-limit terdeteksi di halaman: '{body_sig}'"
                )
    except (QuotaLimitException, NetworkOfflineException):
        raise
    except Exception:
        pass


# ==============================================================================
# AUTO MODEL SWITCHER (NEON MEDIUM / HYDROGEN HIGH) & MODEL GUARD
# ==============================================================================
def dismiss_overlays(page: Any) -> None:
    """Close CDK overlay backdrops or open popover menus."""
    try:
        for _ in range(2):
            page.keyboard.press("Escape")
            time.sleep(0.15)
        backdrops = page.locator(".cdk-overlay-backdrop, mat-backdrop, .modal-backdrop")
        for i in range(backdrops.count()):
            el = backdrops.nth(i)
            if el.is_visible():
                el.click(force=True, timeout=1500)
                time.sleep(0.2)
    except Exception:
        pass


def read_active_model_text(page: Any) -> str:
    """Read active model switcher text + aria-label from Gemini UI (Base UI & Angular)."""
    candidate_selectors = [
        "button[data-test-id='bard-mode-menu-button']",
        "[data-test-id='bard-mode-menu-button']",
        "button[aria-label*='Selected model' i]",
        "button[aria-keyshortcuts='Control+Shift+M']",
        "[data-test-id='bard-mode-menu-button'] button",
        "bard-mode-switcher button",
        "#app-root chat-app bard-mode-switcher button",
        "button[aria-label*='mode picker' i]",
        "input-area-v2 bard-mode-switcher button",
        "bard-mode-switcher",
    ]
    for sel in candidate_selectors:
        try:
            loc = page.locator(sel)
            cnt = loc.count()
            for idx in range(cnt):
                el = loc.nth(idx)
                if el.is_visible():
                    aria = el.get_attribute("aria-label") or ""
                    txt = el.inner_text().strip()
                    combined = f"{aria} {txt}".strip()
                    if combined:
                        return combined
        except Exception:
            continue
    return ""


def is_model_matching(active_text: str, target_model: str) -> bool:
    """Check strictly that both base model (Neon/Hydrogen) and thinking level (Medium/High) match."""
    act = (active_text or "").lower()
    tgt = (target_model or "").lower()
    if not act or not tgt:
        return False

    if "neon" in tgt:
        base_ok = ("neon" in act) or ("deeper" in act) or ("fast reasoning" in act)
    elif "hydrogen" in tgt:
        base_ok = ("hydrogen" in act) or ("everyday" in act)
    else:
        base_ok = tgt in act

    if not base_ok:
        return False

    if "medium" in tgt or "sedang" in tgt:
        return "medium" in act
    if "high" in tgt or "tinggi" in tgt:
        return "high" in act
    if "low" in tgt or "rendah" in tgt:
        return ("low" in act) or ("medium" not in act and "high" not in act)
    return True


def _click_menu_item(page: Any, item_loc: Any) -> None:
    content = item_loc.locator("gem-menu-item-content").first
    try:
        target_loc = content if content.count() > 0 and content.is_visible() else item_loc
    except Exception:
        target_loc = item_loc
    try:
        human_click(page, target_loc)
    except Exception:
        target_loc.click(force=True, timeout=2500)


def _find_visible_locator(page: Any, selectors: list[str]) -> Any | None:
    for sel in selectors:
        try:
            loc = page.locator(sel)
            cnt = loc.count()
            for i in range(cnt):
                el = loc.nth(i)
                if el.is_visible():
                    return el
        except Exception:
            continue
    return None


def ensure_model_active(page: Any, target_model: str = DEFAULT_TARGET_MODEL) -> bool:
    """Automatically verify and switch Gemini Web UI model to target_model (default: Neon Medium).

    Supports both modern Base UI ([data-test-id='bard-mode-menu-button'] + [role='menu'])
    and legacy Angular (bard-mode-switcher + gem-menu-item).
    Raises QuotaLimitException if the model option or thinking level is missing, disabled,
    or fails verification after switching (preventing silent fallback to a lighter model).
    """
    dismiss_overlays(page)

    btn = _find_visible_locator(
        page,
        [
            "button[data-test-id='bard-mode-menu-button']",
            "[data-test-id='bard-mode-menu-button']",
            "button[aria-label*='Selected model' i]",
            "button[aria-keyshortcuts='Control+Shift+M']",
            "[data-test-id='bard-mode-menu-button'] button",
            "bard-mode-switcher button",
            "#app-root chat-app bard-mode-switcher button",
            "button[aria-label*='mode picker' i]",
            "input-area-v2 bard-mode-switcher button",
            "bard-mode-switcher",
        ],
    )
    if btn is None:
        _log_print(
            "[Model Check] Tombol model switcher tidak ditemukan di halaman.",
            "  [yellow][Model Check] Tombol model switcher tidak ditemukan di halaman.[/yellow]",
            logging.WARNING,
        )
        return False

    active_text = read_active_model_text(page)
    display_text = active_text.replace("\n", " ") if active_text else "Tidak terdeteksi"

    if active_text and is_model_matching(active_text, target_model):
        _log_print(
            f"Model aktif sesuai: {display_text} ({target_model})",
            f"  [green][Model Check ✓][/green] Model aktif sesuai: '{display_text}' ([bold]{target_model}[/bold])",
        )
        return True

    _log_print(
        f"Model saat ini '{display_text}', switching ke '{target_model}'...",
        f"  [yellow][Model Switch][/yellow] Saat ini: '{display_text}'. Mengganti ke '[bold]{target_model}[/bold]'...",
    )
    target_clean = target_model.strip().lower()

    try:
        human_click(page, btn)
    except Exception:
        btn.click(force=True, timeout=3000)
    time.sleep(random.uniform(0.6, 0.9))

    # 1. Pilih model dasar (Neon vs Hydrogen) — mendukung Base UI [role='menuitemradio'] & Angular gem-menu-item
    if "neon" in target_clean:
        base_selectors = [
            "[role='menu'] [role='menuitemradio']:has-text('Neon')",
            "[role='menu'] [role='menuitemradio']:has-text('Deeper analysis')",
            "gem-menu-item:has-text('Neon')",
            "gem-menu-item:has-text('Deeper analysis')",
            "gem-menu-item:has-text('Fast reasoning')",
        ]
        base_label = "Neon"
    elif "hydrogen" in target_clean:
        base_selectors = [
            "[role='menu'] [role='menuitemradio']:has-text('Hydrogen')",
            "[role='menu'] [role='menuitemradio']:has-text('Everyday help')",
            "gem-menu-item:has-text('Hydrogen')",
            "gem-menu-item:has-text('Everyday help')",
        ]
        base_label = "Hydrogen"
    else:
        base_selectors = [
            f"[role='menu'] [role='menuitemradio']:has-text('{target_model}')",
            f"gem-menu-item:has-text('{target_model}')",
        ]
        base_label = target_model

    base_item = _find_visible_locator(page, base_selectors)
    if base_item is not None:
        item_cls = (base_item.get_attribute("class") or "").lower()
        item_checked = (base_item.get_attribute("aria-checked") or "").lower()
        item_dis = (base_item.get_attribute("aria-disabled") or "").lower()
        item_txt = (base_item.inner_text() or "").strip().lower()
        if item_dis == "true" or "disabled" in item_cls or item_txt.startswith("lock\n") or item_txt.startswith("lock "):
            dismiss_overlays(page)
            raise QuotaLimitException(f"Opsi model '{base_label}' terkunci/disabled (Limit Kuota Terdeteksi)!")

        if "selected" not in item_cls and item_checked != "true":
            _log_print(f"Memilih model dasar {base_label}...", f"    -> Memilih model dasar [cyan]{base_label}[/cyan]...")
            _click_menu_item(page, base_item)
            time.sleep(random.uniform(0.55, 0.85))
            still_has_menu = _find_visible_locator(
                page,
                [
                    "[role='menu'] [role='menuitem']:has-text('Thinking level')",
                    "gem-menu-item[value='thinking_level']",
                    "gem-menu-item.expandable",
                ],
            )
            if still_has_menu is None:
                try:
                    human_click(page, btn)
                except Exception:
                    btn.click(force=True, timeout=3000)
                time.sleep(random.uniform(0.55, 0.85))

    # 2. Atur Thinking Level (Medium / High / Low)
    desired_level: str | None = None
    fallback_idx = 2
    if "medium" in target_clean or "sedang" in target_clean:
        desired_level = "Medium"
        fallback_idx = 2
    elif "high" in target_clean or "tinggi" in target_clean:
        desired_level = "High"
        fallback_idx = 3
    elif "low" in target_clean or "rendah" in target_clean:
        desired_level = "Low"
        fallback_idx = 1

    if desired_level is not None:
        base_thinking_btn = _find_visible_locator(
            page,
            [
                "[role='menu'] [role='menuitem']:has-text('Thinking level')",
                "[role='menu'] [role='menuitem'][aria-haspopup='menu']",
            ],
        )
        if base_thinking_btn is not None:
            # Base UI submenu path
            try:
                human_click(page, base_thinking_btn)
            except Exception:
                base_thinking_btn.click(force=True, timeout=2500)
            time.sleep(random.uniform(0.55, 0.85))

            level_item = _find_visible_locator(
                page,
                [
                    f"[role='menu'] [role='menuitemradio']:has-text('{desired_level}')",
                    f"[role='menu'] [role='menuitem']:has-text('{desired_level}')",
                ],
            )
            if level_item is None:
                radios = page.locator("[role='menu'] [role='menuitemradio']")
                if radios.count() >= fallback_idx and radios.nth(fallback_idx - 1).is_visible():
                    level_item = radios.nth(fallback_idx - 1)
            if level_item is None:
                dismiss_overlays(page)
                raise QuotaLimitException(
                    f"Opsi Thinking level '{desired_level}' tidak muncul di UI Base UI (Limit Kuota Terdeteksi)!"
                )
        else:
            # Legacy Angular gem-menu-item path
            expandable = page.locator("gem-menu-item[value='thinking_level'], gem-menu-item.expandable").first
            if not expandable.is_visible(timeout=3000):
                dismiss_overlays(page)
                raise QuotaLimitException(
                    f"Menu Thinking level tidak muncul saat memilih '{target_model}' (Limit Kuota Terdeteksi)!"
                )

            exp_cls = (expandable.get_attribute("class") or "").lower()
            exp_expanded = (expandable.get_attribute("aria-expanded") or "").lower()
            if "expanded" not in exp_cls and exp_expanded != "true":
                _click_menu_item(page, expandable)
                time.sleep(random.uniform(0.55, 0.85))

            expand_content = expandable.locator(".expand-content").first
            scope = expand_content if expand_content.is_visible(timeout=1500) else expandable
            level_item = scope.locator("gem-menu-item").filter(has_text=desired_level).first
            if not level_item.is_visible(timeout=1200):
                level_item = scope.locator(f"gem-menu-item:nth-child({fallback_idx})").first

            if not level_item.is_visible(timeout=3000):
                dismiss_overlays(page)
                raise QuotaLimitException(
                    f"Opsi Thinking level '{desired_level}' tidak muncul di UI (Limit Kuota Terdeteksi)!"
                )

        aria_dis = (level_item.get_attribute("aria-disabled") or "").lower()
        lvl_cls = (level_item.get_attribute("class") or "").lower()
        if aria_dis == "true" or "disabled" in lvl_cls:
            dismiss_overlays(page)
            raise QuotaLimitException(
                f"Opsi Thinking level '{desired_level}' berstatus disabled (Limit Kuota Terdeteksi)!"
            )

        lvl_checked = (level_item.get_attribute("aria-checked") or "").lower()
        if "selected" not in lvl_cls and lvl_checked != "true":
            _log_print(
                f"Mengklik Thinking level {desired_level}...",
                f"    -> Mengklik Thinking level [cyan]{desired_level}[/cyan]...",
            )
            _click_menu_item(page, level_item)
            time.sleep(random.uniform(0.7, 1.0))

    dismiss_overlays(page)
    time.sleep(0.5)

    after_text = read_active_model_text(page)
    display_after = after_text.replace("\n", " ") if after_text else "Tidak terdeteksi"
    if is_model_matching(after_text, target_model):
        _log_print(
            f"Berhasil beralih ke '{target_model}' ({display_after})",
            f"  [bold green][Model Check ✓][/bold green] Aktif: '{display_after}'",
        )
        return True

    raise QuotaLimitException(
        f"Gagal mengaktifkan model target '{target_model}' (status saat ini: '{display_after}'). "
        f"Kemungkinan kuota '{target_model}' habis atau UI terkunci."
    )


# ==============================================================================
# NAVIGATION, NEW CHAT, & COOLDOWN RECOVERY
# ==============================================================================
def _pick_chat_page(browser: Any, chat_url: str | None) -> Any:
    """Select an existing Gemini/LLM tab or open chat_url in the default browser context."""
    contexts = browser.contexts
    if not contexts:
        raise RuntimeError(
            "Tidak ada browser context aktif di CDP. Pastikan Chrome dibuka dengan --remote-debugging-port=9222."
        )
    context = contexts[0]
    pages = [p for p in context.pages if not p.url.startswith("devtools://")]

    target_url = chat_url or DEFAULT_GEMINI_URL
    if chat_url:
        for page in pages:
            if chat_url.rstrip("/") in page.url:
                page.bring_to_front()
                return page
    else:
        for page in pages:
            if "gemini.google.com" in page.url:
                page.bring_to_front()
                return page

    page = pages[0] if pages else context.new_page()
    page.goto(target_url, wait_until="domcontentloaded", timeout=30000)
    page.bring_to_front()
    return page


def _open_new_chat(page: Any, chat_url: str | None = None) -> None:
    """Reset session to a clean New Chat (0 responses) using human_click + URL fallback."""
    dismiss_overlays(page)
    target_url = chat_url or DEFAULT_GEMINI_URL

    url_clean = page.url.rstrip("/") in ("https://gemini.google.com/app", "https://gemini.google.com")
    if chat_url:
        url_clean = page.url.rstrip("/") == chat_url.rstrip("/")
    resp_count = page.locator(SELECTORS["response_container"]).count()
    if url_clean and resp_count == 0:
        return

    clicked = False
    try:
        btn = page.locator(SELECTORS["new_chat_button"]).first
        if btn.is_visible(timeout=2500):
            human_click(page, btn)
            time.sleep(random.uniform(1.2, 1.8))
            clicked = True
    except Exception:
        clicked = False

    if not clicked or page.locator(SELECTORS["response_container"]).count() > 0:
        page.goto(target_url, wait_until="domcontentloaded", timeout=30000)
        time.sleep(random.uniform(1.2, 1.8))
        dismiss_overlays(page)

    page.locator(SELECTORS["chat_input"]).first.wait_for(state="visible", timeout=15000)


def _abort_and_open_new_chat(page: Any, chat_url: str | None = None) -> None:
    """Stop any stuck generation and open a clean New Chat."""
    try:
        stop_btn = page.locator(SELECTORS["stop_indicator"]).first
        if stop_btn.is_visible(timeout=1000):
            stop_btn.click(force=True, timeout=2000)
            time.sleep(0.8)
    except Exception:
        pass
    _open_new_chat(page, chat_url=chat_url)


def wait_for_limit_cooldown(
    page: Any,
    session_start_time: float,
    cooldown_hours: float,
    target_model: str,
    chat_url: str | None = None,
    no_model_switch: bool = False,
    cooldown_label: str = "AUTO-COOLDOWN LIMIT RECOVERY",
) -> float:
    """Wait until quota resets (cooldown_hours from session_start_time), reload, and re-activate target_model."""
    cooldown_total_seconds = cooldown_hours * 3600.0
    now = time.time()
    elapsed = now - session_start_time
    remaining = max(0.0, cooldown_total_seconds - elapsed) + 60.0
    if remaining <= 60.0:
        remaining = 300.0  # minimal buffer 5 menit bila sudah melewati siklus

    now_dt = datetime.datetime.now()
    target_dt = now_dt + timedelta(seconds=remaining)
    start_dt = datetime.datetime.fromtimestamp(session_start_time)

    info_text = (
        f"[bold red]LIMIT KUOTA / RATE LIMIT TERDETEKSI![/bold red]\n"
        f"[yellow]Target Model:[/yellow] [bold cyan]{target_model}[/bold cyan]\n\n"
        f"[bold white]Jadwal Auto-Resume (Siklus {cooldown_hours:g} Jam):[/bold white]\n"
        f"  • Sesi Dimulai      : [cyan]{start_dt.strftime('%Y-%m-%d %H:%M:%S')}[/cyan]\n"
        f"  • Waktu Sekarang    : [cyan]{now_dt.strftime('%Y-%m-%d %H:%M:%S')}[/cyan]\n"
        f"  • Durasi Berjalan   : [yellow]{format_duration(elapsed)}[/yellow]\n"
        f"  • Waktu Tunggu Sisa : [bold magenta]{format_duration(remaining)}[/bold magenta]\n"
        f"  • Otomatis Lanjut   : [bold green]{target_dt.strftime('%Y-%m-%d %H:%M:%S')}[/bold green]\n\n"
        f"[dim]Gunakan flag --no-wait jika ingin script berhenti seketika saat limit.[/dim]"
    )
    _print_panel(info_text, f"[bold red]{cooldown_label} ({cooldown_hours:g} JAM)[/bold red]", "red")
    logging.warning(f"{cooldown_label}: menunggu {format_duration(remaining)} hingga {target_dt.strftime('%Y-%m-%d %H:%M:%S')}.")

    end_time = time.time() + remaining
    last_logged_min = -1
    while time.time() < end_time:
        rem_secs = int(end_time - time.time())
        if rem_secs <= 0:
            break
        rem_mins = rem_secs // 60
        if rem_mins % 15 == 0 and rem_mins != last_logged_min:
            _log_print(
                f"Auto-cooldown sisa: {format_duration(rem_secs)}",
                f"  [dim][Auto-Cooldown] Menunggu reset kuota... Sisa: {format_duration(rem_secs)} (Target: {target_dt.strftime('%H:%M:%S')})[/dim]",
            )
            last_logged_min = rem_mins
        time.sleep(min(10, rem_secs))

    _log_print(
        "Cooldown selesai. Memulihkan sesi browser...",
        f"\n[bold green][Auto-Cooldown ✓][/bold green] Waktu tunggu {cooldown_hours:g} jam selesai! Memulihkan sesi...\n",
    )

    recovery_url = chat_url or DEFAULT_GEMINI_URL
    while True:
        try:
            dismiss_overlays(page)
            page.goto(recovery_url, wait_until="domcontentloaded", timeout=30000)
            time.sleep(3.0)
            check_page_health(page)
            _open_new_chat(page, chat_url=chat_url)
            if not no_model_switch:
                ensure_model_active(page, target_model=target_model)
            _log_print(
                f"Pemulihan sesi berhasil ({target_model}).",
                f"[bold green][Auto-Cooldown ✓][/bold green] Model '{target_model}' aktif kembali! Melanjutkan antrean...",
            )
            return time.time()
        except CircuitBreakerException:
            raise
        except Exception as exc:
            _log_print(
                f"Recovery gagal ({exc}), retry 2 menit...",
                f"  [yellow][Recovery Warning][/yellow] Re-aktivasi model gagal ({exc}), menunggu 2 menit...",
                logging.WARNING,
            )
            time.sleep(120.0)


def wait_for_network_recovery(
    page: Any,
    subbab_id: str,
    reason: str,
    offline_wait_minutes: float,
    target_model: str,
    chat_url: str | None = None,
    no_model_switch: bool = False,
) -> bool:
    """Pause safely without marking SCRIPT_FAIL until internet returns or timeout expires."""
    if offline_wait_minutes <= 0:
        _log_print(
            f"Koneksi terputus pada {subbab_id} ({reason}); offline-wait=0 -> berhenti aman (CSV tetap TODO).",
            f"[bold red][OFFLINE][/bold red] {reason}. Berhenti aman (CSV tetap TODO).",
            logging.ERROR,
        )
        return False

    max_wait_sec = offline_wait_minutes * 60.0
    start_ts = time.monotonic()
    deadline = start_ts + max_wait_sec
    recovery_url = chat_url or DEFAULT_GEMINI_URL

    _print_panel(
        f"[bold red]KONEKSI INTERNET / WIFI TERPUTUS![/bold red]\n"
        f"  • Sub-bab Aktif   : [bold yellow]{subbab_id}[/bold yellow] (status tetap [bold green]TODO[/bold green], TIDAK ditandai fail)\n"
        f"  • Penyebab        : {reason}\n"
        f"  • Batas Tunggu    : [cyan]{offline_wait_minutes:g} menit[/cyan] (cek ulang tiap {int(OFFLINE_POLL_INTERVAL_SEC)} detik)\n\n"
        f"[dim]Jika WiFi pulih sebelum batas waktu, script otomatis reload & mengulang {subbab_id}.[/dim]",
        "[bold red]NETWORK GUARD — MENUNGGU KONEKSI PULIH[/bold red]",
        "red",
    )
    logging.warning(
        f"Network offline pada {subbab_id} ({reason}); menunggu pemulihan maks {offline_wait_minutes:g} menit."
    )

    last_log_min = -1
    while time.monotonic() < deadline:
        time.sleep(min(OFFLINE_POLL_INTERVAL_SEC, max(1.0, deadline - time.monotonic())))
        if _probe_connectivity(page, recovery_url):
            _log_print(
                f"Koneksi pulih! Memuat ulang {recovery_url} untuk melanjutkan {subbab_id}...",
                f"\n[bold green][ONLINE ✓][/bold green] Koneksi pulih! Memuat ulang halaman & melanjutkan [bold]{subbab_id}[/bold]...\n",
            )
            try:
                dismiss_overlays(page)
                page.goto(recovery_url, wait_until="domcontentloaded", timeout=30000)
                time.sleep(2.5)
                check_page_health(page)
                _open_new_chat(page, chat_url=chat_url)
                if not no_model_switch:
                    ensure_model_active(page, target_model=target_model)
                return True
            except CircuitBreakerException:
                raise
            except Exception as rec_exc:
                _log_print(
                    f"Reload pasca-offline belum siap ({rec_exc}), lanjut cek ulang...",
                    f"  [yellow][Network Recovery][/yellow] Halaman belum siap ({rec_exc}), menunggu...",
                    logging.WARNING,
                )
                continue

        elapsed_min = int((time.monotonic() - start_ts) // 60)
        if elapsed_min > 0 and elapsed_min % 5 == 0 and elapsed_min != last_log_min:
            rem_sec = max(0.0, deadline - time.monotonic())
            _log_print(
                f"Masih offline ({elapsed_min}m berlalu, sisa tunggu {format_duration(rem_sec)})",
                f"  [dim][Offline][/dim] Masih menunggu WiFi/internet... ({elapsed_min}m berlalu, sisa {format_duration(rem_sec)})",
            )
            last_log_min = elapsed_min

    _log_print(
        f"Batas tunggu offline ({offline_wait_minutes:g} menit) habis pada {subbab_id}. Berhenti aman.",
        f"[bold red][OFFLINE TIMEOUT][/bold red] Koneksi belum pulih dalam {offline_wait_minutes:g} menit. Berhenti aman (CSV tetap TODO).",
        logging.ERROR,
    )
    return False


# ==============================================================================
# PROMPT SUBMISSION, STREAMING WAIT, & POST-RESPONSE GUARDS
# ==============================================================================
def _read_element_text_preserving_tags(el: Any) -> str:
    """Read visible text while preserving <short pause> tags stripped by HTML markdown rendering."""
    try:
        txt = el.evaluate(
            """node => {
                if (!node.querySelector || !node.querySelector('short, code-block')) {
                    return (node.innerText || '').trim();
                }
                const parts = [];
                const walk = (cur) => {
                    if (cur.nodeType === Node.TEXT_NODE) {
                        parts.push(cur.nodeValue || '');
                        return;
                    }
                    if (cur.nodeType !== Node.ELEMENT_NODE) return;
                    const tag = cur.tagName.toLowerCase();
                    if (tag === 'button' || tag === 'mat-icon' || cur.classList?.contains('code-block-decoration')) {
                        return;
                    }
                    if (tag === 'short') {
                        parts.push('<short pause>');
                        for (const ch of cur.childNodes) walk(ch);
                        return;
                    }
                    if (tag === 'br') {
                        parts.push('\\n');
                        return;
                    }
                    const isBlock = /^(p|div|li|pre|blockquote|h[1-6])$/.test(tag);
                    if (isBlock && parts.length && !parts[parts.length - 1].endsWith('\\n')) {
                        parts.push('\\n');
                    }
                    for (const ch of cur.childNodes) walk(ch);
                    if (isBlock && parts.length && !parts[parts.length - 1].endsWith('\\n')) {
                        parts.push('\\n');
                    }
                };
                walk(node);
                return parts.join('').trim();
            }"""
        )
        return str(txt or "").strip()
    except Exception:
        try:
            return el.inner_text().strip()
        except Exception:
            return ""


def _copy_response_via_toolbar(page: Any, response_bubble: Any) -> str:
    """Click the response toolbar Copy button to capture raw Markdown (preserving <short pause> tags)."""
    copy_sel = (
        'button[data-test-id="response-copy-button"], '
        'button[aria-label*="Copy response" i], '
        'button[aria-label*="Salin respons" i], '
        'copy-button button, '
        'button[data-test-id*="copy" i], '
        'button[aria-label*="Copy" i], '
        'button[aria-label*="Salin" i]'
    )
    copy_btn: Any = None
    for scope in (response_bubble, response_bubble.locator("xpath=..")):
        try:
            loc = scope.locator(copy_sel)
            cnt = loc.count()
            for idx in range(cnt):
                el = loc.nth(idx)
                if not el.is_visible():
                    continue
                try:
                    in_code_block = el.evaluate(
                        "node => Boolean(node.closest('code-block, pre') || (node.getAttribute('aria-label') || '').toLowerCase().includes('copy code'))"
                    )
                except Exception:
                    in_code_block = False
                if not in_code_block:
                    copy_btn = el
                    break
            if copy_btn is not None:
                break
        except Exception:
            pass

    if copy_btn is None:
        return ""

    sentinel = f"__AGY_CLIP_SENTINEL_{time.monotonic_ns()}__"
    if not set_windows_clipboard_text(sentinel):
        return ""

    try:
        human_click(page, copy_btn)
    except Exception:
        try:
            copy_btn.click(timeout=2000)
        except Exception:
            return ""

    deadline = time.monotonic() + 1.5
    while time.monotonic() < deadline:
        copied = get_windows_clipboard_text()
        if copied and copied != sentinel:
            return copied.strip()
        time.sleep(0.1)

    return ""


def _extract_answer_text(response_bubble: Any) -> str:
    """Extract main answer text from .markdown / message-content, excluding collapsed thinking headers."""
    # Priority 1: Explicit main answer containers (outside model-thoughts)
    for sub_sel in (
        "message-content .markdown",
        "model-response-content .markdown",
        ".markdown-main-panel",
        "message-content",
        "model-response-content",
        ".markdown",
    ):
        try:
            loc = response_bubble.locator(sub_sel)
            cnt = loc.count()
            if cnt > 0:
                valid_texts: list[str] = []
                for idx in range(cnt):
                    el = loc.nth(idx)
                    try:
                        in_thoughts = el.evaluate(
                            "node => Boolean(node.closest('model-thoughts, .thought-container, [data-test-id*=\"thought\"]'))"
                        )
                    except Exception:
                        in_thoughts = False
                    if in_thoughts:
                        continue
                    txt = _read_element_text_preserving_tags(el)
                    if txt:
                        valid_texts.append(txt)
                if valid_texts:
                    for vt in valid_texts:
                        if "<<<JSON_START>>>" in vt and "<<<JSON_END>>>" in vt:
                            return vt
                    return max(valid_texts, key=len)
        except Exception:
            pass

    # Priority 2: code-block pre outside model-thoughts (only if delimiters are inside code block)
    for cb_sel in ("code-block pre, pre", "code-block"):
        try:
            loc = response_bubble.locator(cb_sel)
            cnt = loc.count()
            for idx in range(cnt - 1, -1, -1):
                el = loc.nth(idx)
                try:
                    in_thoughts = el.evaluate(
                        "node => Boolean(node.closest('model-thoughts, .thought-container, [data-test-id*=\"thought\"]'))"
                    )
                except Exception:
                    in_thoughts = False
                if in_thoughts:
                    continue
                txt = _read_element_text_preserving_tags(el)
                if "<<<JSON_START>>>" in txt:
                    return txt
        except Exception:
            pass

    # Priority 3: Base UI / generic assistant container fallback (strip toolbar & thought controls)
    try:
        has_thoughts = response_bubble.locator("model-thoughts").count() > 0
        if not has_thoughts:
            cleaned = response_bubble.evaluate(
                """node => {
                    const clone = node.cloneNode(true);
                    clone.querySelectorAll('[data-test-id="chat-response-action-bar"], [role="toolbar"], model-thoughts, button, mat-icon').forEach(el => el.remove());
                    return (clone.innerText || '').trim();
                }"""
            )
            if cleaned:
                return str(cleaned).strip()
            return _read_element_text_preserving_tags(response_bubble)
    except Exception:
        pass

    return ""


def _is_stop_visible(page: Any) -> bool:
    """Return True if any Stop generating button/icon is currently visible."""
    try:
        stop_loc = page.locator(SELECTORS["stop_indicator"])
        cnt = stop_loc.count()
        for idx in range(cnt):
            if stop_loc.nth(idx).is_visible():
                return True
    except Exception:
        pass
    return False


def _is_thinking_active(response_bubble: Any) -> bool:
    """Return True if Gemini is still in the thinking/reasoning phase (before main answer/toolbar)."""
    try:
        think_loc = response_bubble.locator(SELECTORS["thinking_indicator"])
        for idx in range(think_loc.count()):
            if think_loc.nth(idx).is_visible():
                return True
    except Exception:
        pass

    # If model-thoughts exists in the turn and main answer content is still empty, Gemini is still thinking
    try:
        if response_bubble.locator("model-thoughts").count() > 0:
            if not _extract_answer_text(response_bubble):
                return True
    except Exception:
        pass

    # Base UI thinking state: short placeholder text ("Thinking", "Show thinking", etc.) while toolbar is absent
    try:
        if not _is_final_toolbar_visible(response_bubble):
            raw_low = (response_bubble.inner_text() or "").strip().lower()
            if raw_low and len(raw_low) <= 120 and any(
                kw in raw_low for kw in ("thinking", "show thinking", "menalar", "berpikir", "reasoning", "analys")
            ):
                return True
    except Exception:
        pass

    return False


def _is_final_toolbar_visible(response_bubble: Any) -> bool:
    """Return True when the final response action toolbar (Copy / Good response / message-actions) is visible."""
    for scope in (response_bubble, response_bubble.locator("xpath=..")):
        try:
            tb_loc = scope.locator(SELECTORS["response_toolbar"])
            cnt = tb_loc.count()
            for idx in range(cnt):
                el = tb_loc.nth(idx)
                if not el.is_visible():
                    continue
                # Ignore 'Copy code' buttons nested inside <code-block> or <pre> during streaming
                try:
                    in_code_block = el.evaluate(
                        "node => Boolean(node.closest('code-block, pre') || (node.getAttribute('aria-label') || '').toLowerCase().includes('copy code'))"
                    )
                except Exception:
                    in_code_block = False
                if not in_code_block:
                    return True
        except Exception:
            pass
    return False


def wait_for_response(
    page: Any,
    prev_count: int,
    label: str = "",
) -> str:
    """Wait reliably through Gemini Thinking + Streaming until final toolbar & 2.5s text stability."""
    resp_locator = page.locator(SELECTORS["response_container"])

    # Phase 1: Wait up to 20s for new turn (count > prev_count) AND Stop/Thinking/Answer activity
    start_wait = time.monotonic()
    saw_new_turn = False
    saw_activity = False
    while time.monotonic() - start_wait < GEN_START_TIMEOUT_SEC:
        check_page_health(page)
        cur_count = resp_locator.count()
        if cur_count > prev_count:
            saw_new_turn = True
            bubble = resp_locator.last
            try:
                raw_inner = (bubble.inner_text() or "").strip()
            except Exception:
                raw_inner = ""
            if (
                _is_stop_visible(page)
                or _is_thinking_active(bubble)
                or _is_final_toolbar_visible(bubble)
                or len(_extract_answer_text(bubble)) > 0
                or len(raw_inner) > 0
            ):
                saw_activity = True
                break
        time.sleep(0.35)

    if not saw_new_turn or not saw_activity:
        check_page_health(page)
        raise TimeoutError(
            f"[{label}] Respons baru atau indikator generasi/thinking tidak muncul dalam {GEN_START_TIMEOUT_SEC:.0f}s "
            f"(prev_count={prev_count}, cur_count={resp_locator.count()})."
        )

    response_bubble = resp_locator.last
    _log_print(
        f"[{label}] Turn respons baru terdeteksi; menunggu Thinking & Streaming selesai...",
        f"  [dim cyan][Streaming][/dim cyan] Turn respons baru aktif; memantau fase Thinking & Streaming...",
    )

    # Phase 2 & 3: Wait up to 240s until Stop disappears, Thinking finishes, Final Toolbar appears, AND text is stable 2.5s
    stream_start = time.monotonic()
    last_growth_at = stream_start
    last_log_at = stream_start
    last_len = -1
    stable_since: float | None = None
    latest_text = ""

    while time.monotonic() - stream_start < RESPONSE_TIMEOUT_SEC:
        stop_visible = _is_stop_visible(page)
        thinking_active = _is_thinking_active(response_bubble)
        toolbar_visible = _is_final_toolbar_visible(response_bubble)
        latest_text = _extract_answer_text(response_bubble)
        curr_len = len(latest_text)

        if curr_len < 500:
            check_page_health(page, latest_text)

        now = time.monotonic()
        if curr_len != last_len:
            last_len = curr_len
            last_growth_at = now
            stable_since = None

        if now - last_log_at >= 10.0:
            last_log_at = now
            elapsed = int(now - stream_start)
            if thinking_active or (stop_visible and curr_len < 120):
                _log_print(
                    f"[{label}] Thinking... ({elapsed}s/{int(RESPONSE_TIMEOUT_SEC)}s)",
                    f"  [dim][Thinking...][/dim] Gemini masih berpikir ({elapsed}s / {int(RESPONSE_TIMEOUT_SEC)}s)...",
                )
            else:
                _log_print(
                    f"[{label}] Streaming {curr_len:,} chars (toolbar={toolbar_visible}, {elapsed}s)",
                    f"  [dim][Streaming...][/dim] {curr_len:,} karakter (stop={stop_visible}, toolbar={toolbar_visible}, {elapsed}s)...",
                )

        # NEVER abort as mid-stream stall while Gemini is still in Thinking placeholder phase (<120 chars & stop active)
        if stop_visible or thinking_active or not toolbar_visible:
            stable_since = None
            in_thinking_phase = thinking_active or (stop_visible and curr_len < 120)
            if not in_thinking_phase and now - last_growth_at > STREAM_STALL_TIMEOUT_SEC and curr_len >= 120:
                raise TimeoutError(
                    f"[{label}] Streaming macet > {STREAM_STALL_TIMEOUT_SEC:.0f}s pada {curr_len:,} karakter."
                )
            if not stop_visible and not toolbar_visible and now - last_growth_at > 60.0 and curr_len > 0:
                raise TimeoutError(
                    f"[{label}] Generasi berhenti tanpa toolbar aksi > 60s pada {curr_len:,} karakter."
                )
        else:
            if curr_len > 0:
                if stable_since is None:
                    stable_since = now
                elif (now - stable_since) >= STABLE_TEXT_WINDOW_SEC:
                    _log_print(
                        f"[{label}] Selesai ({curr_len:,} chars, toolbar aktif, stabil {STABLE_TEXT_WINDOW_SEC:.1f}s).",
                        f"  [green][Output Selesai ✓][/green] {curr_len:,} karakter (toolbar aktif, stabil {STABLE_TEXT_WINDOW_SEC:.1f}s).",
                    )
                    break

        time.sleep(POLL_INTERVAL_SEC)
    else:
        raise TimeoutError(
            f"[{label}] Timeout ({RESPONSE_TIMEOUT_SEC:.0f}s) menunggu Thinking/Streaming & toolbar akhir respons selesai."
        )

    human_reading_scroll(page)
    dom_text = _extract_answer_text(response_bubble) or latest_text
    copied_text = _copy_response_via_toolbar(page, response_bubble)
    if copied_text and (
        "<<<JSON_START>>>" in copied_text
        or "<<<SPEC_JSON_START>>>" in copied_text
        or ("<<<JSON_START>>>" not in dom_text and "<<<SPEC_JSON_START>>>" not in dom_text)
    ):
        return copied_text
    return dom_text


def _build_standalone_repair_prompt(
    original_prompt: str,
    parsed_prev: dict[str, Any] | None,
    last_raw: str,
    errors: list[str],
) -> str:
    """Build a self-contained repair prompt so auto-repair works in a brand-new chat."""
    repair_instructions = build_repair_prompt(errors)
    if parsed_prev is not None:
        prev_json_str = json.dumps(parsed_prev, ensure_ascii=False, indent=2)
        return (
            f"{original_prompt}\n\n"
            "=== DRAF JSON SEBELUMNYA YANG PERLU DIPERBAIKI ===\n"
            f"{prev_json_str}\n\n"
            "=== INSTRUKSI PERBAIKAN WAJIB ===\n"
            f"{repair_instructions}"
        )

    snippet = last_raw.strip()[:1200]
    return (
        f"{original_prompt}\n\n"
        "=== PERINGATAN PERCOBAAN SEBELUMNYA ===\n"
        f"{repair_instructions}"
        + (f"\n\nCuplikan output gagal sebelumnya (jangan ulangi kesalahan formatnya):\n{snippet}" if snippet else "")
    )


def _send_prompt_and_wait(
    page: Any,
    prompt_text: str,
    label: str = "",
    target_model: str = DEFAULT_TARGET_MODEL,
    no_model_switch: bool = False,
    rpm_pacer: AntiRPMPacing | None = None,
) -> str:
    """Paste prompt naturally, verify Model Guard, enforce Anti-RPM, wait for stable streaming, and verify post-response guards."""
    check_page_health(page)
    if rpm_pacer is not None:
        rpm_pacer.before_request()

    # Pre-send Model Guard
    if not no_model_switch:
        current_model = read_active_model_text(page)
        if not is_model_matching(current_model, target_model):
            _log_print(
                f"Model Guard: '{current_model}' != '{target_model}', switching ulang...",
                f"  [yellow][Model Guard][/yellow] UI menunjukkan '{current_model}', menyetel ulang ke '{target_model}'...",
            )
            ensure_model_active(page, target_model=target_model)
            after_model = read_active_model_text(page)
            if not is_model_matching(after_model, target_model):
                raise QuotaLimitException(
                    f"Model Guard gagal sebelum kirim: UI='{after_model}', target='{target_model}'."
                )

    resp_locator = page.locator(SELECTORS["response_container"])
    prev_count = resp_locator.count()

    input_box = page.locator(SELECTORS["chat_input"]).first
    input_box.wait_for(state="visible", timeout=15000)
    human_paste_prompt(page, input_box, prompt_text)

    # Click Send button via humanized mouse, fallback to Enter
    send_btn = page.locator(SELECTORS["send_button"]).first
    sent = False
    try:
        if send_btn.is_visible(timeout=2000) and send_btn.is_enabled():
            human_click(page, send_btn)
            sent = True
    except Exception:
        sent = False
    if not sent:
        input_box.press("Enter")

    time.sleep(random.uniform(0.35, 0.7))
    check_page_health(page)

    final_text = wait_for_response(page, prev_count=prev_count, label=label)

    # Phase 4: Post-Response Guards (Anti-Fallback Model Ringan & Anti-Refusal)
    check_page_health(page, final_text)

    if not no_model_switch:
        model_after = read_active_model_text(page)
        if model_after and not is_model_matching(model_after, target_model):
            raise QuotaLimitException(
                f"Model UI bergeser ke '{model_after}' setelah generasi (bukan '{target_model}'). "
                "Respons dibuang agar tidak menyimpan output model ringan."
            )

    if is_safety_refusal(final_text):
        raise SafetyRefusalException(
            f"Penolakan/soft-friction model terdeteksi: {final_text[:140]}",
            raw_snippet=final_text,
        )

    return final_text


# ==============================================================================
# DRY-RUN SELF TEST (V3 SEMANTIC BLOCKS + VISUAL CUES)
# ==============================================================================
def _build_synthetic_valid_payload(
    row: dict[str, str],
    config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Generate a deterministic, linter-compliant V3 Semantic Blocks JSON for --dry-run verification."""
    cfg = config if config is not None else load_config()
    episode_id = row["episode_id"].strip()
    subbab_id = row["subbab_id"].strip()
    part_number = int(row.get("part_number", 1) or 1)
    total_parts = int(row.get("total_parts", 1) or 1)
    tipe_materi = row["tipe_materi"].strip()
    pacing_profile = row["pacing_profile"].strip()
    word_min = int(row["word_min"])
    word_max = int(row["word_max"])
    target_words = (word_min + word_max) // 2

    judul_clean = (
        row["judul_episode"]
        .replace("&", "dan")
        .replace("/", " atau ")
        .replace("Bag. 1:", "Bagian Pertama")
        .replace("Bag. 2:", "Bagian Kedua")
        .replace("Bag. 3:", "Bagian Ketiga")
        .replace("(", "")
        .replace(")", "")
    )
    judul_clean = re.sub(r"\d+", "", judul_clean).strip()
    bp = cfg.get("type_blueprints", {}).get(tipe_materi, {})
    pref_visuals = bp.get("preferred_visuals", ["story_flow"])
    comp_1 = pref_visuals[0]
    comp_2 = pref_visuals[min(1, len(pref_visuals) - 1)]
    comp_3 = pref_visuals[-1]

    quiz_spec = get_expected_quiz_spec(row, cfg)
    quiz_format = quiz_spec["quiz_format"]
    correct = quiz_spec["target_correct"]

    bridge_prefix = (
        f"Melanjutkan pendalaman terstruktur pada bagian lanjutan topik {judul_clean}, kita fokus pada inti strategi berikutnya. "
        if part_number == 2
        else ""
    )

    if tipe_materi == "T10":
        hook_txt = (
            f"{bridge_prefix}Dalam soal literasi bahasa Inggris pada topik {judul_clean}, kunci utamanya adalah menangkap gagasan inti tanpa terjebak detail permukaan. "
            "Kita membaca arah argumen penulis dengan tenang sebelum menyentuh pilihan jawaban."
        )
        concept_txt = (
            "Perhatikan kata penanda transisi serta istilah kunci seperti \"primary objective\" dan \"empirical evidence\" yang sering mengikat kesimpulan paragraf."
        )
        setup_txt = (
            "Mari kita bedah sebuah kutipan singkat berbunyi, \"Although electric buses cost more upfront, cities recover expenses through lower fuel use.\" "
            "Kalimat ini membandingkan biaya awal dengan penghematan jangka panjang."
        )
        step_txt = (
            "Langkah pertama, kenali kata hubung pertentangan di awal kalimat lalu ikat klausa utama di bagian kedua sebagai sikap resmi penulis. "
            "Dengan cara ini kita tidak tertipu oleh kata biaya mahal di klausa pembuka."
        )
        wrong_txt = (
            "Kesalahan paling umum adalah mengira penulis PASTI menolak kebijakan hanya karena menyebut biaya awal tinggi tanpa membaca klausa utama."
        )
        right_txt = (
            "Cara yang BENAR adalah menimbang keseluruhan klausa sehingga simpulan tetap selaras dengan bukti hemat bahan bakar di akhir kalimat."
        )
        q_premise = (
            "Perhatikan kutipan berikut, \"Remote work reduces office rent, yet managers still debate team cohesion.\" "
            "Manakah simpulan yang paling tepat sesuai pernyataan tersebut?"
        )
        q_options = (
            "Opsi A menyatakan kerja jarak jauh menurunkan sewa kantor sekaligus menyisakan diskusi soal kekompakan tim, "
            "sedangkan Opsi B menyatakan seluruh manajer sepakat menolak kerja jarak jauh."
        )
        visual_opts = {
            "A": "Menurunkan sewa kantor, namun kekompakan tim masih diperdebatkan",
            "B": "Seluruh manajer sepakat menolak kerja jarak jauh",
        }
    elif pacing_profile == "B":
        hook_txt = (
            f"{bridge_prefix}Bayangkan situasi nyata pada topik {judul_clean} ketika kita ingin menentukan nilai tepat tanpa terjebak hitungan panjang yang melelahkan. "
            "Kunci utamanya adalah mengenali struktur pola dan batas syarat sejak langkah awal."
        )
        concept_txt = (
            "Lihat kerangka di layar agar hubungan antarbesaran langsung terbaca sebelum menyentuh angka, sekaligus mengecek syarat domain maupun satuan."
        )
        setup_txt = (
            "Mari kita bedah satu contoh inti yang ramah otak: misalkan dua kali nilai eks ditambah empat sama dengan dua belas, dengan syarat eks bilangan bulat positif."
        )
        step_txt = (
            "Langkah pertama, pindahkan empat ke ruas kanan sehingga dua kali eks sama dengan delapan, lalu bagi dua agar diperoleh eks bernilai empat. "
            "Verifikasi kembali ke syarat awal dan hasilnya cocok secara tepat."
        )
        wrong_txt = (
            "Kesalahan paling fatal adalah menganggap semua solusi aljabar PASTI memenuhi soal tanpa memeriksa syarat penyebut atau tanda negatif."
        )
        right_txt = (
            "Pendekatan yang BENAR wajib menguji balik syarat batas serta kesesuaian satuan sebelum mengunci pilihan akhir."
        )
        if quiz_format == "PQ_4OPT":
            q_premise = "Diketahui nilai pe adalah tiga kali dua, sedangkan nilai ki adalah dua pangkat dua ditambah satu."
            q_options = (
                "Opsi A, pe lebih besar dari ki; Opsi B, ki lebih besar dari pe; "
                "Opsi C, pe sama dengan ki; Opsi D, informasi tidak cukup."
            )
            visual_opts = {"A": "P > Q", "B": "Q > P", "C": "P = Q", "D": "Tidak cukup"}
        elif quiz_format == "DS_5OPT":
            q_premise = "Berapakah nilai bilangan bulat eks? Pernyataan satu, eks lebih besar dari empat. Pernyataan dua, eks kurang dari enam."
            q_options = (
                "Opsi A: pernyataan satu saja cukup. Opsi B: pernyataan dua saja cukup. "
                "Opsi C: keduanya bersama-sama cukup. "
                "Opsi D: pernyataan satu saja cukup atau pernyataan dua saja cukup. "
                "Opsi E: keduanya tidak cukup."
            )
            visual_opts = {
                "A": "Pernyataan (1) SAJA cukup, (2) saja tidak cukup",
                "B": "Pernyataan (2) SAJA cukup, (1) saja tidak cukup",
                "C": "DUA pernyataan BERSAMA-SAMA cukup, satu saja tidak cukup",
                "D": "Pernyataan (1) SAJA cukup ATAU pernyataan (2) SAJA cukup",
                "E": "Pernyataan (1) dan (2) TIDAK CUKUP",
            }
        else:
            q_premise = "Jika keliling sebuah persegi adalah dua puluh sentimeter, manakah pernyataan yang tepat tentang luasnya?"
            q_options = "Opsi A menyatakan luasnya dua puluh lima sentimeter persegi, sedangkan Opsi B menyatakan luasnya dua puluh sentimeter persegi."
            visual_opts = {"A": "Luas = 25 cm²", "B": "Luas = 20 cm²"}
    else:
        hook_txt = (
            f"{bridge_prefix}Dalam topik {judul_clean}, banyak peserta terjebak karena membaca terlalu cepat tanpa memetakan hubungan antarkalimat secara jernih. "
            "Mari kita bangun kerangka berpikir yang tenang dan terstruktur."
        )
        concept_txt = (
            "Fokus pada kata kunci penentu, struktur sebab akibat, atau kaidah baku yang menjadi tulang punggung pemecahan soal di bagian ini."
        )
        setup_txt = (
            "Perhatikan contoh kasus berikut: seorang analis menyimpulkan hasil keseluruhan hanya dari sebagian kecil pengamatan awal tanpa memeriksa kondisi pembanding."
        )
        step_txt = (
            "Langkah pertama, pisahkan fakta tersurat dari asumsi tambahan, lalu uji apakah jembatan logika atau kaidah penulisannya benar-benar sah dan konsisten."
        )
        wrong_txt = (
            "Jebakan klasik muncul ketika kita menganggap pernyataan dengan kata SEMUA atau PASTI otomatis benar meski bukti awalnya terbatas."
        )
        right_txt = (
            "Sebaliknya, analisis yang BENAR hanya menerima simpulan yang terbukti langsung oleh premis atau kaidah resmi."
        )
        q_premise = "Jika sebagian peserta membawa catatan resmi dan seluruh pemilik catatan duduk di baris depan, manakah simpulan yang sah?"
        q_options = "Opsi A menyatakan sebagian peserta duduk di baris depan, sedangkan Opsi B menyatakan seluruh peserta duduk di baris depan."
        visual_opts = {"A": "Sebagian peserta duduk di baris depan", "B": "Seluruh peserta duduk di baris depan"}

    blocks: list[dict[str, Any]] = [
        {"id": "b1_hook", "babak": 1, "role": "hook", "text": hook_txt, "visual_hint": {"component": comp_1, "caption": "Intuisi"}},
        {"id": "b1_concept", "babak": 1, "role": "subconcept", "text": concept_txt},
        {"id": "b1_end", "babak": 1, "role": "chapter_end", "text": "Dengan kerangka ini, mari kita bedah contoh penerapannya secara runtut."},
        {"id": "b2_setup", "babak": 2, "role": "setup", "text": setup_txt, "visual_hint": {"component": comp_2, "caption": "Worked Example"}},
        {"id": "b2_step1", "babak": 2, "role": "step", "text": step_txt},
        {"id": "b2_step2", "babak": 2, "role": "step", "text": "Langkah berikutnya, lakukan verifikasi ulang terhadap syarat batas agar hasil akhir konsisten dan bebas kekeliruan."},
        {"id": "b2_end", "babak": 2, "role": "chapter_end", "text": "Alur penyelesaian tersebut menjaga akurasi kita tetap stabil dari awal sampai akhir."},
        {"id": "b3_wrong", "babak": 3, "role": "wrong_example", "text": wrong_txt, "visual_hint": {"component": comp_3, "caption": "Lab Kontras"}},
        {"id": "b3_right", "babak": 3, "role": "right_example", "text": right_txt},
        {"id": "b3_end", "babak": 3, "role": "chapter_end", "text": "Pembeda kontras ini wajib menjadi pemeriksaan otomatis sebelum memilih jawaban."},
        {"id": "b4_premise", "babak": 4, "role": "quiz_premise", "text": q_premise},
        {"id": "b4_options", "babak": 4, "role": "quiz_option", "text": q_options},
        {"id": "b4_cue", "babak": 4, "role": "quiz_pause_cue", "text": "Jeda sejenak, lalu tentukan jawabanmu di layar sekarang."},
        {
            "id": "b4_reveal",
            "babak": 4,
            "role": "quiz_reveal",
            "text": f"Jawabannya adalah opsi {correct} karena memenuhi prinsip dasar serta syarat batas pada kasus tersebut.",
        },
        {
            "id": "b4_anchor",
            "babak": 4,
            "role": "memory_anchor",
            "text": "Kunci utama yang perlu diingat adalah selalu menguji kesesuaian syarat inti sebelum mengambil simpulan akhir.",
        },
    ]

    fillers = [
        "Kebiasaan membaca petunjuk soal dengan tenang membantu mata mengenali sinyal penting sejak detik pertama tanpa terburu-buru.",
        "Jangan langsung terpikat oleh opsi yang terdengar meyakinkan jika tidak ditopang oleh alasan logis maupun bukti eksplisit.",
        "Uji setiap langkah secara singkat agar proses eliminasi opsi berjalan rapi, hemat waktu, dan minim kesalahan ceroboh.",
        "Latihan terstruktur pada contoh sederhana membuat pola soal yang kompleks jauh lebih mudah dipecah menjadi bagian kecil.",
        "Periksa kembali kesesuaian antara pertanyaan utama dan arah simpulan sebelum mengunci pilihan jawabanmu di layar.",
        "Konsistensi mengecek syarat batas menjaga akurasi jawaban tetap tinggi meskipun variasi konteks soal terus berubah.",
        "Fokus pada kata kunci penentu di tiap kalimat supaya alur berpikir tidak melebar ke asumsi yang tidak relevan.",
        "Strategi jeda sejenak sebelum memutuskan pilihan memberi ruang bagi otak memastikan tidak ada jebakan terlewat.",
        "Pola soal ujian pada dasarnya berulang sehingga ketelitian membaca syarat awal selalu memberikan keunggulan nyata.",
        "Memisahkan informasi inti dari detail pelengkap mempercepat pemahaman kita terhadap persoalan yang tampak rumit.",
    ]

    f_idx = 0
    while sum(count_tts_words(b["text"]) for b in blocks) < target_words:
        blocks[1]["text"] = f"{blocks[1]['text']} {fillers[f_idx % len(fillers)]}"
        f_idx += 1

    return {
        "episode_id": episode_id,
        "subbab_id": subbab_id,
        "part_number": part_number,
        "total_parts": total_parts,
        "depth_tier": row.get("depth_tier", "STANDAR").strip(),
        "tipe_materi": tipe_materi,
        "pacing_profile": pacing_profile,
        "quiz_format": quiz_format,
        "teaching_mode": row.get("teaching_mode", "POLA_A_DEEP_DIVE").strip(),
        "companion_sheet": row.get("companion_sheet", "NONE").strip(),
        "blocks": blocks,
        "visual_cues": {
            "babak_1_title": f"Kerangka {judul_clean}"[:50],
            "babak_1_component": comp_1,
            "babak_1_points": ["Peta konsep inti", "Syarat batas utama"],
            "babak_2_title": f"Contoh Inti {judul_clean}"[:50],
            "babak_2_component": comp_2,
            "babak_2_steps": ["Identifikasi data", "Uji langkah solusi"],
            "babak_3_title": "Lab Kontras Salah vs Benar",
            "babak_3_component": comp_3,
            "babak_3_wrong": "Menarik simpulan tergesa tanpa cek syarat",
            "babak_3_right": "Memastikan seluruh syarat & bukti terpenuhi",
            "babak_4_quiz": {
                "format": quiz_format,
                "question": f"Kuis cepat {judul_clean}"[:100],
                "options": visual_opts,
                "correct": correct,
                "anchor_text": "Selalu uji syarat inti sebelum menyimpulkan.",
            },
        },
    }


def run_dry_run(args: argparse.Namespace) -> int:
    """Verify CSV V3 counts, prompt_builder_v3, linter_v3 across T01-T10 & 4 pilot samples, and CDP guards."""
    config = load_config()
    all_rows = load_rows()
    active_batches = get_active_batches()
    print(f"[CSV V3 CHECK] Total episode: {len(all_rows)} | Total batch: {len(active_batches)}")

    target_rows = get_pending_scripts(
        batch_id=args.batch,
        prioritas=args.prioritas,
        tipe_materi=args.tipe,
        limit=args.limit,
    )
    if args.batch or args.prioritas or args.tipe or args.limit is not None:
        print(f"[FILTER] Ditemukan {len(target_rows)} episode TODO sesuai filter.")
        for row in target_rows[:3]:
            prompt = build_prompt(row, config=config, require_approved_spec=args.require_approved_spec)
            print(f"\n--- PREVIEW PROMPT: {row['episode_id']} ({row['tipe_materi']}) ---")
            print(prompt[:900] + "\n... [dipotong untuk ringkasan dry-run] ...")

    # Test explicit cross-type samples (or default 4 pilot samples) + all 10 tipe_materi (T01-T10)
    by_ep = {r["episode_id"].strip(): r for r in all_rows}
    sample_ids = [s.strip() for s in args.samples.split(",") if s.strip()] if args.samples else [
        "pu-01-04-p1",
        "pk-01-05-p1",
        "pk-01-05-p2",
        "ppu-02-01-p1",
        "pbm-01-03",
        "lbe-02-03",
    ]

    print("\n=== SELF-TEST 4 SAMPEL LINTAS TIPE (PROMPT BUILDER V3 + LINTER V3) ===")
    all_passed = True
    for sid in sample_ids:
        row = by_ep[sid]
        prompt = build_prompt(row, config=config, require_approved_spec=args.require_approved_spec)
        assert "<<<JSON_START>>>" in prompt and "<<<JSON_END>>>" in prompt, "Delimiter hilang di prompt"
        assert row["episode_id"] in prompt and row["judul_episode"] in prompt, "Metadata hilang di prompt"
        if load_episode_spec(row) is not None:
            assert "=== KERANGKA MATERI TERKUNCI" in prompt, "Blok Curriculum Spec tidak tersuntik ke prompt"
            assert "DILARANG MENGUBAH SOAL/ANGKA/KUNCI!" in prompt, "Peringatan kunci spec hilang di prompt"
        if int(row["part_number"]) >= 2:
            assert "part_number >= 2" in prompt, "Aturan jembatan konteks Part >= 2 tidak muncul"
        if row.get("teaching_mode"):
            assert row["teaching_mode"] in prompt, "teaching_mode tidak tersuntik ke prompt"
        if row.get("companion_sheet", "NONE") != "NONE":
            assert row["companion_sheet"] in prompt, "companion_sheet tidak tersuntik ke prompt"

        sample_json = _build_synthetic_valid_payload(row, config=config)
        raw_llm = f"Berikut hasilnya:\n<<<JSON_START>>>\n{json.dumps(sample_json, ensure_ascii=False)}\n<<<JSON_END>>>"
        parsed, parse_err = extract_json_from_response(raw_llm)
        assert parse_err is None and parsed is not None, f"Gagal parse sample {sid}: {parse_err}"

        is_valid, errors, warnings = lint_script_data(parsed, row, config=config)
        wc = sum(count_tts_words(b["text"]) for b in parsed["blocks"])
        status_label = "PASS" if is_valid else "FAIL"
        print(
            f"- {sid:<14} | {row['tipe_materi']} (Prof {row['pacing_profile']}) | words={wc} [{row['word_min']}..{row['word_max']}] "
            f"| quiz={parsed['quiz_format']}:{parsed['visual_cues']['babak_4_quiz']['correct']} | valid={status_label}"
        )
        if not is_valid:
            all_passed = False
            for err in errors:
                print(f"    ERR: {err}")

    required_types = [f"T{i:02d}" for i in range(1, 11)]
    by_type: dict[str, dict[str, str]] = {}
    for row in all_rows:
        tm = row["tipe_materi"].strip()
        if tm in required_types and tm not in by_type:
            by_type[tm] = row

    print("\n=== SELF-TEST SEMUA 10 TIPE MATERI (T01-T10) ===")
    for tm in required_types:
        row = by_type[tm]
        sample_json = _build_synthetic_valid_payload(row, config=config)
        is_valid, errors, _ = lint_script_data(sample_json, row, config=config)
        wc = sum(count_tts_words(b["text"]) for b in sample_json["blocks"])
        print(f"- {tm} | ep={row['episode_id']:<14} | Prof {row['pacing_profile']} | words={wc} | valid={'PASS' if is_valid else 'FAIL'}")
        if not is_valid:
            all_passed = False
            for err in errors:
                print(f"    ERR: {err}")

    # Negative test: ensure forbidden patterns, missing Babak 3 ALL-CAPS, wrong key, & T10 quotes trigger
    bad_row = by_type["T03"]
    bad_payload = {
        "episode_id": bad_row["episode_id"],
        "subbab_id": bad_row["subbab_id"],
        "tipe_materi": bad_row["tipe_materi"],
        "pacing_profile": bad_row["pacing_profile"],
        "blocks": [
            {"id": "b1", "babak": 1, "role": "hook", "text": "Pernahkah kamu bertanya-tanya soal diskon 50% di SkolAce pada sub-bab sebelumnya."},
            {"id": "b2", "babak": 2, "role": "step", "text": "Hitung f(x) cepat untuk peserta didik."},
            {"id": "b3", "babak": 3, "role": "wrong_example", "text": "Contoh salah tanpa huruf kapital penekanan."},
            {"id": "b4", "babak": 4, "role": "quiz_pause_cue", "text": "Tebak dalam tiga detik."},
        ],
        "visual_cues": {
            "babak_1_title": "Judul",
            "babak_1_component": "invalid_comp",
            "babak_2_title": "Judul 2",
            "babak_2_component": "katex_stepper",
            "babak_3_title": "Judul 3",
            "babak_3_component": "sentence_compare",
            "babak_4_quiz": {
                "format": "WRONG",
                "question": "Q?",
                "options": {"A": "A"},
                "correct": "Z",
                "anchor_text": "Anchor",
            },
        },
    }
    bad_valid, bad_errors, _ = lint_script_data(bad_payload, bad_row, config=config)
    assert not bad_valid and len(bad_errors) >= 8, f"Linter V3 kurang sensitif: {bad_errors}"
    assert any("raw_math_abbrev" in e for e in bad_errors), "Regex raw_math_abbrev gagal menangkap f(x)"
    assert any("ai_cliche_phrases" in e for e in bad_errors), "Regex ai_cliche_phrases gagal menangkap klise AI"
    assert any("dalam tiga detik" in e for e in bad_errors), "Linter gagal melarang 'dalam tiga detik' di quiz_pause_cue"
    repair = build_repair_prompt(bad_errors)
    assert "<<<JSON_START>>>" in repair and "<<<JSON_END>>>" in repair
    standalone_repair = _build_standalone_repair_prompt(
        build_prompt(bad_row, config=config, require_approved_spec=False), bad_payload, "", bad_errors
    )
    assert bad_row["episode_id"] in standalone_repair and "DRAF JSON SEBELUMNYA" in standalone_repair

    # Verify spec approval gate blocks DRAFT specs when require_approved_spec=True
    draft_row = by_ep[sample_ids[0]]
    draft_spec = load_episode_spec(draft_row)
    if draft_spec is not None and str(draft_spec.get("spec_status", "DRAFT")).upper() != "APPROVED":
        blocked = False
        try:
            build_prompt(draft_row, config=config, require_approved_spec=True)
        except ValueError:
            blocked = True
        assert blocked, "Production guard gagal memblokir spec DRAFT saat require_approved_spec=True"
        print(f"- SPEC GUARD    | DRAFT spec '{draft_row['episode_id']}' terblokir saat --require-approved-spec | PASS")

    print(f"- NEGATIVE TEST | caught={len(bad_errors)} errors (incl. f(x), Babak 3 ALL-CAPS, schema) | PASS")

    # Mature CDP guard self-tests
    assert is_model_matching("Neon\nMedium", "Neon Medium")
    assert is_model_matching("Deeper analysis Medium", "Neon Medium")
    assert not is_model_matching("Hydrogen High", "Neon Medium")
    assert not is_model_matching("Neon Low", "Neon Medium")
    assert detect_limit_in_text("You've reached your limit for Neon") is not None
    assert detect_limit_in_text("Switched to a lighter model") is not None
    assert detect_network_error_in_text("ERR_INTERNET_DISCONNECTED") is not None
    assert _is_network_exception(RuntimeError("Page.goto: net::ERR_NAME_NOT_RESOLVED"))
    assert is_safety_refusal("Maaf, saya tidak dapat membantu dengan permintaan ini.")
    assert not is_safety_refusal("<<<JSON_START>>>{}<<<JSON_END>>>")
    assert 0.0 < parse_reset_time_to_hours("15:00") <= 24.0
    test_pacer = AntiRPMPacing(max_rpm=args.max_rpm)
    test_pacer.before_request()
    assert len(test_pacer.request_timestamps) == 1
    print(
        f"- GUARD CHECK   | target_model={args.model} | new_chat_every={args.new_chat_every} "
        f"| max_rpm={args.max_rpm} | delay={args.delay_min:g}-{args.delay_max:g}s | break={args.break_min}-{args.break_max} items | PASS"
    )

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        s_dir = tmp_path / "scripts_json"
        b_dir = tmp_path / "batches_txt"
        s_dir.mkdir()
        p01_rows = [r for r in all_rows if r["batch_id"] == "P01-V"]
        # Create a temp CSV copy with SCRIPT_OK for P01-V so compile_batch_txt runs end-to-end
        tmp_csv = tmp_path / "master_test.csv"
        import csv as _csv
        with tmp_csv.open("w", encoding="utf-8", newline="") as cf:
            writer = _csv.DictWriter(cf, fieldnames=list(all_rows[0].keys()))
            writer.writeheader()
            for r in p01_rows:
                rc = dict(r)
                rc["status_script"] = "SCRIPT_OK"
                writer.writerow(rc)
                _atomic_write_json(s_dir / f"{r['episode_id']}.json", _build_synthetic_valid_payload(r, config=config))
        compiled = compile_batch_txt("P01-V", csv_path=tmp_csv, scripts_dir=s_dir, batches_dir=b_dir)
        assert compiled is not None and compiled.exists(), "compile_batch_txt gagal"
        compiled_wc = count_tts_words(compiled.read_text(encoding="utf-8"))
        print(f"- COMPILE TEST  | P01-V batch txt compiled ({compiled_wc} words, {compiled.stat().st_size} bytes) | PASS")

    return 0 if all_passed else 1


# ==============================================================================
# LIVE CDP RUNNER
# ==============================================================================
def process_live_cdp(args: argparse.Namespace) -> int:
    """Connect to Chrome via CDP :9222 and generate V3 scripts with limit, anti-bot, & Neon Medium guards."""
    from playwright.sync_api import sync_playwright

    setup_logging()
    load_dotenv(PROJECT_ROOT / ".env")
    cdp_url = args.cdp_url or os.getenv("CDP_URL", "http://localhost:9222")
    chat_url = args.chat_url or os.getenv("LLM_CHAT_URL") or None
    target_model = args.model

    config = load_config()
    initial_pending = get_pending_scripts(
        batch_id=args.batch,
        prioritas=args.prioritas,
        tipe_materi=args.tipe,
        limit=args.limit,
        include_failed=args.retry_failed,
    )
    if not initial_pending:
        status_counts = count_script_statuses(batch_id=args.batch, prioritas=args.prioritas, tipe_materi=args.tipe)
        fail_count = status_counts.get("SCRIPT_FAIL", 0)
        if fail_count > 0 and not args.retry_failed:
            _log_print(
                f"Tidak ada episode TODO (terdapat {fail_count} episode SCRIPT_FAIL). Jalankan dengan --retry-failed untuk mengulang.",
                f"[yellow]Tidak ada episode TODO sesuai filter, namun ada [bold red]{fail_count}[/bold red] episode SCRIPT_FAIL. "
                f"Tambahkan [bold cyan]--retry-failed[/bold cyan] untuk memproses ulang.[/yellow]",
            )
        else:
            _log_print(
                "Tidak ada episode TODO.",
                "[yellow]Tidak ada episode dengan status_script == 'TODO' sesuai filter.[/yellow]",
            )
        return 0

    target_ids = [r["episode_id"].strip() for r in initial_pending]
    if args.require_approved_spec:
        unapproved: list[str] = []
        for r in initial_pending:
            sp = load_episode_spec(r)
            st = str(sp.get("spec_status", "MISSING")).upper() if sp else "MISSING"
            if st != "APPROVED":
                unapproved.append(f"{r['episode_id']} ({r['subtes']}: {st})")
        if unapproved:
            preview = "\n  • ".join(unapproved[:10])
            more = f"\n  ... dan {len(unapproved) - 10} episode lainnya." if len(unapproved) > 10 else ""
            _print_panel(
                f"[bold red]CURRICULUM SPEC BELUM APPROVED (--require-approved-spec aktif)[/bold red]\n"
                f"Ditemukan [bold]{len(unapproved)}[/bold] episode yang kerangkanya belum berstatus APPROVED:\n"
                f"  • {preview}{more}\n\n"
                "[bold yellow]TINDAKAN:[/bold yellow]\n"
                "1. Review kerangka di `curriculum_specs/<SUBTES>.md` lalu jalankan `00b_build_curriculum_spec.py --approve ...`\n"
                "2. Atau tambahkan flag `--allow-draft-spec` khusus untuk uji coba.",
                "[bold red]SPEC LOCK GATE — DIHENTIKAN AMAN[/bold red]",
                "red",
            )
            return 1

    session_start_time = time.time()

    initial_cooldown_hours: float | None = None
    if args.reset_jam:
        initial_cooldown_hours = parse_reset_time_to_hours(args.reset_jam)
        _log_print(
            f"Jam reset target '{args.reset_jam}' -> sleep awal {initial_cooldown_hours:.2f} jam",
            f"[cyan][Konfigurasi Reset][/cyan] Jam reset '{args.reset_jam}' -> sleep awal: {format_duration(initial_cooldown_hours * 3600)}",
        )
    elif args.sleep_awal is not None:
        initial_cooldown_hours = float(args.sleep_awal)
        _log_print(
            f"Sleep awal kustom: {initial_cooldown_hours:g} jam",
            f"[cyan][Konfigurasi Reset][/cyan] Sleep awal kustom: {format_duration(initial_cooldown_hours * 3600)}",
        )

    active_cooldown_hours = initial_cooldown_hours if initial_cooldown_hours is not None else args.cooldown_hours

    _log_print(
        f"Menghubungkan ke Chrome CDP: {cdp_url} | Target: {len(target_ids)} episode | Model: {target_model}",
        f"[bold green][CDP][/bold green] Menghubungkan ke [cyan]{cdp_url}[/cyan] | Target: [bold]{len(target_ids)}[/bold] episode | Model: [bold magenta]{target_model}[/bold magenta]",
    )

    with sync_playwright() as pw:
        browser = pw.chromium.connect_over_cdp(cdp_url)
        page = _pick_chat_page(browser, chat_url)

        if args.wait_start:
            wait_hours = initial_cooldown_hours if initial_cooldown_hours is not None else args.cooldown_hours
            session_start_time = wait_for_limit_cooldown(
                page=page,
                session_start_time=session_start_time,
                cooldown_hours=wait_hours,
                target_model=target_model,
                chat_url=chat_url,
                no_model_switch=args.no_model_switch,
                cooldown_label=f"SLEEP AWAL SEBELUM START ({wait_hours:g} JAM)",
            )
            active_cooldown_hours = args.cooldown_hours

        b_min, b_max = sorted((args.break_min, args.break_max))
        prompts_since_break = 0
        next_break_target = random.randint(b_min, b_max)
        prompts_in_chat = 0
        consecutive_refusals = 0
        consecutive_runtime_errors = 0
        rpm_pacer = AntiRPMPacing(max_rpm=args.max_rpm)
        completed_ids: set[str] = set()
        failed_ids: set[str] = set()

        while True:
            current_pending = [
                r
                for r in get_pending_scripts(
                    batch_id=args.batch,
                    prioritas=args.prioritas,
                    tipe_materi=args.tipe,
                    include_failed=args.retry_failed,
                )
                if r["episode_id"].strip() in target_ids
                and r["episode_id"].strip() not in completed_ids
                and r["episode_id"].strip() not in failed_ids
            ]

            if not current_pending:
                _print_panel(
                    f"[bold green]SELESAI![/bold green]\n"
                    f"  • Berhasil (SCRIPT_OK) : [bold green]{len(completed_ids)}[/bold green]\n"
                    f"  • Gagal (SCRIPT_FAIL)  : [bold red]{len(failed_ids)}[/bold red]",
                    "[bold green]PROSES STEP 01 SELESAI[/bold green]",
                    "green",
                )
                break

            limit_hit = False

            for idx_p, row in enumerate(current_pending):
                episode_id = row["episode_id"].strip()
                batch_id = row["batch_id"].strip()
                done_total = len(completed_ids) + len(failed_ids)
                progress_label = f"[{done_total + 1}/{len(target_ids)}]"

                _log_print(
                    f"{progress_label} Generating {episode_id} ({row['tipe_materi']}) - {row['judul_episode']}",
                    f"\n[bold white]{progress_label}[/bold white] Generating [bold yellow]{episode_id}[/bold yellow] "
                    f"({row['tipe_materi']}) - {row['judul_episode']}",
                )

                prompt = build_prompt(row, config=config, require_approved_spec=args.require_approved_spec)
                success = False
                last_raw = ""
                last_parsed: dict[str, Any] | None = None
                last_errors: list[str] = []
                last_warnings: list[str] = []

                try:
                    for attempt in range(MAX_REPAIR_RETRIES + 1):
                        if attempt > 0:
                            _log_print(
                                f"{episode_id}: Auto-repair retry {attempt}/{MAX_REPAIR_RETRIES}",
                                f"  [yellow]-> Auto-repair retry {attempt}/{MAX_REPAIR_RETRIES}...[/yellow]",
                            )
                            _sleep_prompt_jitter(
                                args.delay_min,
                                args.delay_max,
                                reason=f"Jeda antar prompt (auto-repair {episode_id} #{attempt})",
                            )

                        check_page_health(page)

                        # Layer 1: Clean New Chat tiap N episode (default: 3 episode per chat)
                        opened_new_chat = False
                        if prompts_in_chat == 0 or prompts_in_chat >= args.new_chat_every:
                            _log_print(
                                f"Membuka New Chat bersih (new_chat_every={args.new_chat_every})...",
                                "  [cyan][NEW CHAT][/cyan] Membuka obrolan baru yang bersih...",
                            )
                            _open_new_chat(page, chat_url=chat_url)
                            prompts_in_chat = 0
                            opened_new_chat = True

                        if not args.no_model_switch:
                            ensure_model_active(page, target_model=target_model)

                        if attempt == 0:
                            active_prompt = prompt
                            prompt_label = episode_id
                        elif opened_new_chat:
                            active_prompt = _build_standalone_repair_prompt(
                                prompt, last_parsed, last_raw, last_errors
                            )
                            prompt_label = f"{episode_id}#repair{attempt}"
                        else:
                            active_prompt = build_repair_prompt(last_errors)
                            prompt_label = f"{episode_id}#repair{attempt}"

                        raw_response = _send_prompt_and_wait(
                            page,
                            active_prompt,
                            label=prompt_label,
                            target_model=target_model,
                            no_model_switch=args.no_model_switch,
                            rpm_pacer=rpm_pacer,
                        )
                        prompts_in_chat += 1
                        prompts_since_break += 1

                        last_raw = raw_response
                        parsed, parse_err = extract_json_from_response(raw_response)
                        if parse_err or parsed is None:
                            last_parsed = None
                            last_errors = [parse_err or "Gagal mengekstrak JSON."]
                            last_warnings = []
                            _log_print(
                                f"{episode_id}: Parse error: {last_errors[0]}",
                                f"  [yellow][!][/yellow] Parse error: {last_errors[0]}",
                                logging.WARNING,
                            )
                            continue

                        last_parsed = parsed
                        is_valid, errors, warnings = lint_script_data(parsed, row, config=config)
                        last_errors = errors
                        last_warnings = warnings

                        if is_valid:
                            out_json = SCRIPTS_JSON_DIR / f"{episode_id}.json"
                            _atomic_write_json(out_json, parsed)
                            update_row(episode_id, status_script="SCRIPT_OK")
                            wc = sum(count_tts_words(b["text"]) for b in parsed["blocks"])
                            _log_print(
                                f"{episode_id}: SCRIPT_OK ({wc} kata, {len(warnings)} warning)",
                                f"  [bold green][OK][/bold green] Disimpan ke [cyan]{out_json.name}[/cyan] ({wc} kata, {len(warnings)} warning)",
                            )
                            for w in warnings:
                                _log_print(f"  WARN {episode_id}: {w}", f"    [dim yellow][WARN][/dim yellow] {w}")

                            batch_txt = compile_batch_txt(batch_id)
                            if batch_txt is not None:
                                _log_print(
                                    f"Batch {batch_id} compiled -> {batch_txt}",
                                    f"  [bold green][BATCH READY][/bold green] Seluruh {batch_id} lengkap -> [cyan]{batch_txt}[/cyan]",
                                )
                            success = True
                            consecutive_refusals = 0
                            consecutive_runtime_errors = 0
                            completed_ids.add(episode_id)
                            break

                        consecutive_runtime_errors = 0
                        _log_print(
                            f"{episode_id}: Linter gagal ({len(errors)} error)",
                            f"  [yellow][!][/yellow] Linter gagal ({len(errors)} error):",
                            logging.WARNING,
                        )
                        for err in errors:
                            _log_print(f"    ERR: {err}", f"      - {err}", logging.WARNING)

                except QuotaLimitException as qe:
                    _log_print(f"LIMIT TERDETEKSI pada {episode_id}: {qe}", f"\n[bold red][LIMIT KUOTA TERDETEKSI][/bold red] {qe}", logging.WARNING)
                    if args.no_wait:
                        _log_print("Flag --no-wait aktif; berhenti aman.", "[yellow][--no-wait aktif] Menghentikan script dengan aman (CSV tetap TODO).[/yellow]")
                        sys.stdout.write("\a")
                        sys.stdout.flush()
                        return 2

                    used_cooldown = active_cooldown_hours
                    session_start_time = wait_for_limit_cooldown(
                        page=page,
                        session_start_time=session_start_time,
                        cooldown_hours=used_cooldown,
                        target_model=target_model,
                        chat_url=chat_url,
                        no_model_switch=args.no_model_switch,
                        cooldown_label=f"AUTO-COOLDOWN LIMIT RECOVERY ({used_cooldown:g} JAM)",
                    )
                    if used_cooldown != args.cooldown_hours:
                        active_cooldown_hours = args.cooldown_hours
                    prompts_in_chat = 0
                    limit_hit = True
                    break

                except CircuitBreakerException as cbe:
                    sys.stdout.write("\a")
                    sys.stdout.flush()
                    _print_panel(
                        f"[bold red]CIRCUIT BREAKER AKTIF:[/bold red] {cbe}\n\n"
                        "[bold yellow]TINDAKAN DIPERLUKAN:[/bold yellow]\n"
                        "1. Buka browser Chrome (port 9222) dan selesaikan login / verifikasi CAPTCHA secara manual.\n"
                        "2. Progres yang sudah SCRIPT_OK aman tersimpan di master_produksi_v3.csv.\n"
                        "3. Jalankan kembali perintah ini untuk melanjutkan via auto-resume.",
                        "[bold red]CIRCUIT BREAKER — DIHENTIKAN AMAN[/bold red]",
                        "red",
                    )
                    logging.error(f"Circuit Breaker: {cbe}")
                    return 3

                except NetworkOfflineException as noe:
                    offline_wait = 0.0 if args.no_wait else args.offline_wait_minutes
                    recovered = wait_for_network_recovery(
                        page=page,
                        subbab_id=episode_id,
                        reason=str(noe),
                        offline_wait_minutes=offline_wait,
                        target_model=target_model,
                        chat_url=chat_url,
                        no_model_switch=args.no_model_switch,
                    )
                    if not recovered:
                        sys.stdout.write("\a")
                        sys.stdout.flush()
                        return 5
                    prompts_in_chat = 0
                    consecutive_runtime_errors = 0
                    limit_hit = True
                    break

                except SafetyRefusalException as srf:
                    consecutive_refusals += 1
                    last_errors = [str(srf)]
                    last_raw = srf.raw_snippet
                    _log_print(
                        f"SafetyRefusal #{consecutive_refusals} pada {episode_id}: {srf}",
                        f"  [bold red][REFUSAL #{consecutive_refusals}][/bold red] {srf}",
                        logging.WARNING,
                    )
                    _abort_and_open_new_chat(page, chat_url=chat_url)
                    prompts_in_chat = 0
                    if consecutive_refusals >= 2:
                        sys.stdout.write("\a")
                        sys.stdout.flush()
                        _print_panel(
                            f"Penolakan model beruntun ({consecutive_refusals}x) pada {episode_id}.\n"
                            "Istirahatkan sesi 30-60 menit atau cek browser sebelum melanjutkan.",
                            "[bold red]REFUSAL CIRCUIT BREAKER[/bold red]",
                            "red",
                        )
                        return 4

                except Exception as exc:
                    if _is_network_exception(exc) or not _probe_connectivity(page, chat_url):
                        offline_wait = 0.0 if args.no_wait else args.offline_wait_minutes
                        recovered = wait_for_network_recovery(
                            page=page,
                            subbab_id=episode_id,
                            reason=f"Koneksi internet tidak terjangkau ({exc})",
                            offline_wait_minutes=offline_wait,
                            target_model=target_model,
                            chat_url=chat_url,
                            no_model_switch=args.no_model_switch,
                        )
                        if not recovered:
                            sys.stdout.write("\a")
                            sys.stdout.flush()
                            return 5
                        prompts_in_chat = 0
                        consecutive_runtime_errors = 0
                        limit_hit = True
                        break

                    consecutive_runtime_errors += 1
                    last_errors = [f"Exception runtime: {exc}"]
                    _log_print(
                        f"Error pada {episode_id} (runtime #{consecutive_runtime_errors}/{args.max_consecutive_errors}): {exc}",
                        f"  [bold red][ERROR #{consecutive_runtime_errors}/{args.max_consecutive_errors}][/bold red] {exc}",
                        logging.ERROR,
                    )
                    try:
                        _abort_and_open_new_chat(page, chat_url=chat_url)
                        prompts_in_chat = 0
                    except Exception:
                        pass

                    if consecutive_runtime_errors >= args.max_consecutive_errors:
                        sys.stdout.write("\a")
                        sys.stdout.flush()
                        _print_panel(
                            f"[bold red]RUNTIME CIRCUIT BREAKER AKTIF![/bold red]\n"
                            f"Terjadi [bold]{consecutive_runtime_errors}[/bold] error runtime/timeout beruntun "
                            f"(terakhir pada [bold yellow]{episode_id}[/bold yellow]):\n"
                            f"  {exc}\n\n"
                            "[bold yellow]TINDAKAN AMAN:[/bold yellow]\n"
                            f"  • Episode [bold]{episode_id}[/bold] dan sisa antrean dibiarkan tetap TODO (tidak dibakar ke SCRIPT_FAIL).\n"
                            "  • Periksa koneksi internet, tab Gemini Chrome (:9222), dan log 01_gen_script.log lalu jalankan ulang.",
                            "[bold red]RUNTIME CIRCUIT BREAKER — DIHENTIKAN AMAN[/bold red]",
                            "red",
                        )
                        logging.error(
                            f"Runtime Circuit Breaker setelah {consecutive_runtime_errors} error beruntun pada {episode_id}."
                        )
                        return 5

                if not success:
                    fail_log = LOGS_DIR / f"{episode_id}_script_fail.json"
                    _atomic_write_json(
                        fail_log,
                        {
                            "episode_id": episode_id,
                            "batch_id": batch_id,
                            "errors": last_errors,
                            "warnings": last_warnings,
                            "last_raw_response": last_raw,
                        },
                    )
                    update_row(episode_id, status_script="SCRIPT_FAIL")
                    failed_ids.add(episode_id)
                    _log_print(
                        f"{episode_id}: ditandai SCRIPT_FAIL -> {fail_log}",
                        f"  [bold red][FAIL][/bold red] Ditandai SCRIPT_FAIL. Log: {fail_log}",
                        logging.ERROR,
                    )

                has_more = idx_p + 1 < len(current_pending)
                if has_more:
                    if not args.no_break and prompts_since_break >= next_break_target:
                        next_id = current_pending[idx_p + 1]["episode_id"].strip()
                        bd_min, bd_max = sorted((args.break_duration_min, args.break_duration_max))
                        break_dur = random.uniform(bd_min * 60.0, bd_max * 60.0)
                        take_human_rest_break(
                            items_done=prompts_since_break,
                            break_duration_seconds=break_dur,
                            next_episode_id=next_id,
                        )
                        prompts_since_break = 0
                        next_break_target = random.randint(b_min, b_max)
                        prompts_in_chat = 0
                    else:
                        next_id = current_pending[idx_p + 1]["episode_id"].strip()
                        _sleep_prompt_jitter(
                            args.delay_min,
                            args.delay_max,
                            reason=f"Jeda antar prompt sebelum {next_id}",
                        )

            if not limit_hit:
                continue

    return 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate V3 Semantic Blocks JSON scripts via Playwright CDP (:9222) dengan deteksi limit, anti-bot, & auto-switch Neon Medium."
    )
    parser.add_argument("--batch", type=str, default=None, help="Filter satu batch_id (mis. P01-V, B01-V)")
    parser.add_argument("--prioritas", type=str, default=None, help="Filter prioritas (INTI atau PENGAYAAN)")
    parser.add_argument("--tipe", type=str, default=None, help="Filter tipe_materi (mis. T01..T10)")
    parser.add_argument("--limit", type=int, default=None, help="Maksimum jumlah episode diproses")
    parser.add_argument("--samples", type=str, default=None, help="Daftar episode_id dipisah koma untuk --dry-run")
    parser.add_argument("--cdp-url", type=str, default=None, help="Override CDP URL (default http://localhost:9222)")
    parser.add_argument("--chat-url", type=str, default=None, help="Override URL tab web chat LLM")
    parser.add_argument(
        "--model",
        type=str,
        default=DEFAULT_TARGET_MODEL,
        help="Target model Gemini Web UI (default: 'Neon Medium')",
    )
    parser.add_argument(
        "--no-model-switch",
        action="store_true",
        help="Nonaktifkan auto-switch model & Model Guard",
    )
    parser.add_argument(
        "--new-chat-every",
        type=int,
        default=NEW_CHAT_EVERY_N,
        help="Buka New Chat bersih tiap N episode (default: 3)",
    )
    parser.add_argument("--max-rpm", type=int, default=3, help="Batas maksimal request per menit (Anti-RPM Pacing, default: 3)")
    parser.add_argument("--delay-min", type=float, default=60.0, help="Delay jitter minimal antar prompt (detik, default: 60.0 = 1 menit)")
    parser.add_argument("--delay-max", type=float, default=180.0, help="Delay jitter maksimal antar prompt (detik, default: 180.0 = 3 menit)")
    parser.add_argument("--break-min", type=int, default=3, help="Minimal prompt terkirim sebelum Human Rest Break (default: 3)")
    parser.add_argument("--break-max", type=int, default=6, help="Maksimal prompt terkirim sebelum Human Rest Break (default: 6)")
    parser.add_argument("--break-duration-min", type=float, default=10.0, help="Durasi minimal Human Rest Break (menit, default: 10.0)")
    parser.add_argument("--break-duration-max", type=float, default=15.0, help="Durasi maksimal Human Rest Break (menit, default: 15.0)")
    parser.add_argument("--no-break", action="store_true", help="Nonaktifkan jeda Human Rest Break berkala")
    parser.add_argument("--cooldown-hours", type=float, default=5.0, help="Durasi auto-cooldown limit (jam, default: 5.0)")
    parser.add_argument("--sleep-awal", type=float, default=None, help="Sleep awal kustom sebelum siklus reguler (jam)")
    parser.add_argument("--reset-jam", type=str, default=None, help="Target jam reset limit format HH:MM (mis. 15:00)")
    parser.add_argument("--wait-start", action="store_true", help="Jalankan sleep awal langsung sebelum memproses sub-bab pertama")
    parser.add_argument("--no-wait", action="store_true", help="Hentikan script langsung saat limit/offline tanpa menunggu")
    parser.add_argument(
        "--retry-failed",
        action="store_true",
        help="Ikut memproses ulang sub-bab berstatus SCRIPT_FAIL (selain TODO)",
    )
    parser.add_argument(
        "--offline-wait-minutes",
        type=float,
        default=DEFAULT_OFFLINE_WAIT_MINUTES,
        help="Batas tunggu otomatis (menit) saat WiFi/internet putus sebelum berhenti aman (default: 60.0; 0 = berhenti langsung)",
    )
    parser.add_argument(
        "--max-consecutive-errors",
        type=int,
        default=DEFAULT_MAX_CONSECUTIVE_RUNTIME_ERRORS,
        help="Batas error runtime/timeout beruntun sebelum Circuit Breaker menghentikan script (default: 3)",
    )
    parser.add_argument(
        "--require-approved-spec",
        dest="require_approved_spec",
        action="store_true",
        default=True,
        help="Wajibkan curriculum_specs/{SUBTES}.json berstatus APPROVED sebelum generate (default: aktif)",
    )
    parser.add_argument(
        "--allow-draft-spec",
        dest="require_approved_spec",
        action="store_false",
        help="Izinkan generate memakai kerangka berstatus DRAFT/belum tersedia (untuk uji coba)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Uji prompt_builder + linter + guard helpers tanpa membuka browser Chrome",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        if args.dry_run:
            return run_dry_run(args)
        return process_live_cdp(args)
    except KeyboardInterrupt:
        print("\nDihentikan oleh pengguna (Ctrl+C). State CSV aman.")
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
