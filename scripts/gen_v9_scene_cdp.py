"""Generic V9 Choreography Generator via Chrome CDP (:9222).

Generates standalone per-episode V9 choreography modules
(`web_player/js/custom_lessons/{episode_id}.js`) built on `writing_kit.js`
and CSS tokens (`var(--v-*)`), deterministically locks word timestamps against
`timeline.json`, validates syntax/hex/structure with auto-repair (max 2 retries),
and registers `custom_script` in `web_player/lessons/manifest.json`.

Usage:
  python scripts/gen_v9_scene_cdp.py --episode <id> --dry-run
  python scripts/gen_v9_scene_cdp.py --episode <id> --run-cdp
  python scripts/gen_v9_scene_cdp.py --validate-only <id>
"""

from __future__ import annotations

import argparse
import csv
import ctypes
from ctypes import wintypes
import difflib
import json
import os
import random
import re
import subprocess
import sys
import tempfile
import time
import unicodedata
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_JSON_DIR = PROJECT_ROOT / "output" / "scripts_json"
WEB_PLAYER_DIR = PROJECT_ROOT / "web_player"
LESSONS_DIR = WEB_PLAYER_DIR / "lessons"
CUSTOM_LESSONS_DIR = WEB_PLAYER_DIR / "js" / "custom_lessons"
MANIFEST_PATH = LESSONS_DIR / "manifest.json"
MASTER_CSV_PATH = PROJECT_ROOT / "master_produksi_v3.csv"
LOGS_DIR = PROJECT_ROOT / "output" / "logs"

REFERENCE_CUSTOM_JS = CUSTOM_LESSONS_DIR / "ppu-02-01-p1.js"
WRITING_KIT_JS = WEB_PLAYER_DIR / "js" / "writing_kit.js"
TOKENS_CSS = WEB_PLAYER_DIR / "css" / "tokens.css"

JS_START_DELIM = "<<<JS_START>>>"
JS_END_DELIM = "<<<JS_END>>>"
HEX_COLOR_RE = re.compile(r"#[0-9a-fA-F]{3,8}\b")

DEFAULT_CDP_URL = "http://127.0.0.1:9222"
DEFAULT_GEMINI_URL = "https://gemini.google.com/app"
DEFAULT_TARGET_MODEL = "Neon Medium"

MAX_REPAIR_RETRIES = 2
GEN_START_TIMEOUT_SEC = 40.0
RESPONSE_TIMEOUT_SEC = 420.0
STREAM_STALL_TIMEOUT_SEC = 180.0
STABLE_TEXT_WINDOW_SEC = 2.5
POLL_INTERVAL_SEC = 0.5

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
}

# Generic Indonesian spoken letter / numeral equivalences for deterministic word snapping
SPOKEN_EQUIV: dict[str, list[str]] = {
    "a": ["a"],
    "b": ["be"],
    "c": ["ce"],
    "d": ["de"],
    "e": ["e"],
    "f": ["ef"],
    "g": ["ge"],
    "h": ["ha"],
    "i": ["i", "satu"],
    "ii": ["dua"],
    "iii": ["tiga"],
    "iv": ["empat"],
    "j": ["je"],
    "k": ["ka"],
    "l": ["el"],
    "m": ["em"],
    "n": ["en"],
    "o": ["o"],
    "p": ["pe"],
    "q": ["ki"],
    "r": ["er"],
    "s": ["es"],
    "t": ["te"],
    "u": ["u"],
    "v": ["vee", "ve", "lima"],
    "w": ["we"],
    "x": ["eks"],
    "y": ["ye"],
    "z": ["zet"],
    "1": ["satu"],
    "2": ["dua"],
    "3": ["tiga"],
    "4": ["empat"],
    "5": ["lima"],
    "6": ["enam"],
    "7": ["tujuh"],
    "8": ["delapan"],
    "9": ["sembilan"],
    "10": ["sepuluh"],
}


def norm_token(text: str) -> str:
    """Match writing_kit.js normalizeToken() behavior exactly."""
    return re.sub(r"[^a-z0-9]+", "", unicodedata.normalize("NFKD", str(text or "").lower()))


def tokenize_phrase(phrase: str) -> list[str]:
    """Match writing_kit.js tokenizePhrase() behavior exactly."""
    return [t for t in (norm_token(part) for part in str(phrase or "").strip().split()) if t]


def _extract_reference_patterns() -> str:
    """Extract quiz-overlay runtime wiring pattern from ppu-02-01-p1.js (without legacy V10 stage classes)."""
    if not REFERENCE_CUSTOM_JS.exists():
        return "// Reference file not found."
    lines = REFERENCE_CUSTOM_JS.read_text(encoding="utf-8").splitlines()

    def slice_lines(start_1: int, end_1: int) -> str:
        return "\n".join(lines[max(0, start_1 - 1) : min(len(lines), end_1)])

    parts = [
        "// [1] SyncClock wrapper helpers:",
        slice_lines(34, 54),
        "\n// [2] Native #quiz-overlay DOM wiring, interactive options & countdown:",
        slice_lines(1993, 2117),
        "\n// [3] Runtime hooks (onTick, onQuizSelect, onReset, autoFit):",
        slice_lines(2219, 2314),
    ]
    return "\n".join(parts)


def _format_timeline_compact(timeline: dict[str, Any]) -> str:
    """Format timeline blocks and exact word tokens compactly for the LLM prompt."""
    blocks = timeline.get("blocks") or []
    lines: list[str] = []
    for blk in blocks:
        bid = blk.get("id", "")
        babak = blk.get("babak", "")
        role = blk.get("role", "")
        start = blk.get("start", 0)
        end = blk.get("end", 0)
        text = blk.get("text", "")
        words = blk.get("words") or []
        word_str = " ".join(f"{w.get('word', '')}@{w.get('start', 0):.2f}" for w in words)
        lines.append(
            f"[{bid}] (babak={babak}, role={role}, {start:.2f}s..{end:.2f}s)\n"
            f"  Text: {text}\n"
            f"  Words: {word_str}"
        )
    return "\n".join(lines)


def _extract_quiz_summary(script_data: dict[str, Any]) -> dict[str, Any]:
    """Extract quiz details generically from scripts_json."""
    vc = script_data.get("visual_cues") or {}
    b4 = vc.get("babak_4_quiz") or {}
    quiz = script_data.get("quiz") or b4
    return {
        "format": quiz.get("format") or script_data.get("quiz_format") or "VERBAL_2OPT",
        "question": quiz.get("question") or quiz.get("question_text") or "",
        "options": quiz.get("options") or {},
        "correct": script_data.get("quiz_correct") or quiz.get("correct") or b4.get("correct") or "A",
        "anchor_text": quiz.get("anchor_text") or b4.get("anchor_text") or "",
    }


def _extract_tokens_list() -> list[str]:
    """Read CSS custom properties from web_player/css/tokens.css."""
    if not TOKENS_CSS.exists():
        return ["--v-bg", "--v-surface", "--v-surface-alt", "--v-border", "--v-ink", "--v-muted",
                "--v-accent", "--v-accent-glow", "--v-accent-soft", "--v-correct", "--v-correct-bg",
                "--v-danger", "--v-danger-bg", "--v-mark-bg", "--v-mark-ink", "--v-neon-glow", "--v-card-shadow"]
    txt = TOKENS_CSS.read_text(encoding="utf-8")
    seen: list[str] = []
    for tok in re.findall(r"--v-[a-z0-9-]+", txt):
        if tok not in seen:
            seen.append(tok)
    return seen


def _detect_episode_family(
    episode_id: str,
    script_data: dict[str, Any],
    timeline: dict[str, Any],
) -> dict[str, Any]:
    """Detect episode family (math T03-T06 vs language T07-T08) from master CSV or JSON."""
    subtes = str(script_data.get("subtes") or timeline.get("subtes") or "").strip()
    tipe = str(
        script_data.get("tipe_materi")
        or script_data.get("tipe_visual")
        or script_data.get("tipe")
        or ""
    ).strip()

    if MASTER_CSV_PATH.exists():
        try:
            with MASTER_CSV_PATH.open("r", encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    rid = str(row.get("episode_id") or row.get("subbab_id") or "").strip()
                    if rid == episode_id:
                        subtes = str(row.get("subtes") or subtes).strip()
                        tipe = str(
                            row.get("tipe_materi")
                            or row.get("tipe_visual")
                            or row.get("tipe")
                            or row.get("kode_tipe")
                            or tipe
                        ).strip()
                        break
        except Exception:
            pass

    sub_up = subtes.upper()
    tipe_up = tipe.upper()
    ep_low = episode_id.lower()
    is_math = bool(
        re.search(r"\bT0[3-6]\b", tipe_up)
        or sub_up in ("PK", "PM", "PENGETAHUAN KUANTITATIF", "PENALARAN MATEMATIKA")
        or ep_low.startswith(("pk-", "pm-"))
    )
    return {
        "family": "math" if is_math else "language",
        "is_math": is_math,
        "subtes": subtes,
        "tipe": tipe,
    }


def build_v9_prompt(episode_id: str) -> str:
    """Assemble full data-driven V9 choreography prompt for Gemini CDP."""
    script_path = SCRIPTS_JSON_DIR / f"{episode_id}.json"
    timeline_path = LESSONS_DIR / episode_id / "timeline.json"
    if not script_path.exists():
        raise FileNotFoundError(f"Script JSON tidak ditemukan: {script_path}")
    if not timeline_path.exists():
        raise FileNotFoundError(f"Timeline JSON tidak ditemukan: {timeline_path}")

    script_data = json.loads(script_path.read_text(encoding="utf-8"))
    timeline = json.loads(timeline_path.read_text(encoding="utf-8"))

    tokens = _extract_tokens_list()
    ref_patterns = _extract_reference_patterns()
    timeline_compact = _format_timeline_compact(timeline)
    quiz_summary = _extract_quiz_summary(script_data)
    ep_meta = _detect_episode_family(episode_id, script_data, timeline)

    is_math = bool(ep_meta["is_math"])
    if is_math:
        archetype_and_flow_rules = f"""4. **JALUR KHUSUS MATH WHITEBOARD V2 (`T03–T06`) — PAPAN TULIS BERSIH & ALIR KIRI→KANAN MUTLAK:**
   - **DILARANG KERAS** memakai arketipe Bahasa (`radialMap`, `workbenchEditorial`, `pipeline3`, `contrastStack`, `contrastDuel`), `comparePQ` di kolom sempit, `focalCenter` berkartu untuk Math Anchor, `actors_living_canvas`, `SkolAceV10Engine`, maupun ikon kartun.
   - **DILARANG KERAS** menulis tag HTML mentah (`<strong>`, `<b>`, `<em>`), `$`, `\frac`, `\text{{` ke `.textContent` polos. Semua teks & rumus WAJIB melalui `LK.renderRichMath`, `LK.mathLines`, `LK.mathQuizBoard`, `LK.mathAnchorBoard`, atau `LK.formulaTint`.
   - **WAJIB** menyusun seluruh adegan Hitungan (Babak 1–3) memakai builder deklaratif **`LK.renderMathBoardDeck(masterTl, virtualStage, sync, [...boards])`** (atau primitif `LK.mathBoard` + `LK.mathLines` bila butuh kontrol khusus), lalu Babak 4 memakai `LK.mathQuizBoard` + `LK.mathAnchorBoard` + `LK.buildEndCard`:
     * Setiap sub-papan di `LK.renderMathBoardDeck` berisi `{{ id, title, badge?, start, end, anchorItems?, mode: 'single' | 'split', leftHeading?, rightHeading?, problemLabel?, problemTex?, answerLabel?, left: [...rows], right?: [...rows], rightRevealAt? }}`.
     * Setiap row `{{ kind, label?, latex, note?, start, end, penMark?, highlightTokens?, focus? }}` otomatis dirender lewat `LK.renderRichMath` (0% format bocor), ditulis progresif per token KaTeX kiri→kanan tanpa ikon pensil, menjaga plafon `y <= 560px` & indentasi rata `=` untuk `kind: 'cont'`, serta otomatis memunculkan kolom kanan setelah kolom kiri selesai (`rightRevealAt`).
     * **WAJIB MEMUAT SELURUH `screen_steps`:** Jika `blocks[]` pada input JSON memiliki field `screen_steps`, **SELURUH** item `screen_steps` tersebut WAJIB dimasukkan ke `left`/`right` rows pada `LK.renderMathBoardDeck` tanpa ada yang di-skip!
     * **WAJIB** pakai `kind` terstruktur: `known` (`DIKETAHUI`) -> `formula` -> `result1` (`HASIL 1`) -> `work` (`Jawab:` langkah) -> `cont` (baris lanjutan `= ...` sejajar) -> `final` (`HASIL AKHIR`). DILARANG memberi `dimEarlyLines(..., opacity <= 0.4)` pada baris `known` / `result1`!
     * `LK.dualLinkPulse(masterTl, at(...), srcEl, tgtEl)` untuk **sorot serentak murni** (pendaran highlight bersamaan tanpa garis melintang) saat substitusi nilai dari `DIKETAHUI`/`HASIL 1` ke zona `PENGERJAAN`.
     * `anchorItems` pada sub-papan lanjutan (Papan 2B/2C) otomatis merender `LK.mathAnchorBar` 1 baris (`height ~38px`) berisi nilai kunci dari papan sebelumnya.
     * `LK.mathQuizBoard(stage, {{ badge: 'KUIS', problemTex, answerLabel: 'Jawab:', lines }})` — Soal di KIRI ATAS + ruang `Jawab:` di bawahnya diisi via `LK.writeMathLine` saat pembahasan; `#quiz-overlay` otomatis tampil di KANAN.
     * `LK.mathAnchorBoard(stage, {{ title, badge?, items: [{{ label, tex, tone? }}] }})` untuk Jangkar Memori (`b4_anchor`, BUKAN `focalCenter` berkartu!), diikuti End-Card **SkolAce (`skolace.my.id`)** (`LK.buildEndCard`).
   - **HUKUM ANTI-SKIP LANGKAH (*ZERO-JUMP ALGEBRA* — WAJIB KERAS):**
     a. **Rumus Simbolik → Substitusi Angka → Hasil:** DILARANG langsung menuliskan hasil angka dari suatu rumus! Wajib tampilkan rumus simboliknya dulu, diikuti substitusi angka koefisiennya, lalu hasil akhirnya (pola: `[Simbol] = [Rumus] = [Substitusi Angka] = [Hasil]`).
     b. **1 Baris = 1 Operasi Aljabar Jelas:** Saat menjabarkan penjumlahan, perkalian binomial/polinomial, pemfaktoran, substitusi invers, atau penyederhanaan persamaan, WAJIB pecah berurutan per baris (baris 1: bentuk awal; baris 2: hasil penjabaran/distributif suku per suku; baris 3: pengelompokan/pemfaktoran; baris 4: substitusi nilai angka yang sudah diketahui; baris 5: hasil hitung akhir). DILARANG menggabungkan 3–4 transformasi dalam 1 baris atau melompati langkah substitusi!
     c. **Rata `=` & Tanpa Wrap Canggung:** Setiap baris rumus harus singkat agar muat 1 baris rapi tanpa patah di tengah tanda `=` atau `+`. Gunakan `kind: "cont"` (`= ...`) untuk baris lanjutan dari persamaan yang sama.
   - **HUKUM MULTI-PAPAN BERJANGKAR (ANTI-OVERFLOW `y <= 560px`):**
     a. **Maksimal 5 baris rumus (atau 6 baris pendek tanpa pecahan) per kolom papan.**
     b. Jika 1 contoh soal memiliki total `> 6` langkah jabaran ATAU menyajikan `> 1` metode (misalnya Cara 1 lalu Cara 2 / Verifikasi), **WAJIB dipecah menjadi 2–3 sub-papan berurutan** (`stage` / board terpisah yang berganti mulus mengikuti timestamp `timeline.json`, mis. Papan A → Papan B → Papan C) — DILARANG menjejal seluruh soal + 2 cara ke dalam 1 layar!
     c. Setiap papan lanjutan (Papan B, Papan C) **WAJIB memasang `LK.mathAnchorBar`** di bagian atas berisi nilai kunci yang masih dipakai dari papan sebelumnya agar siswa tidak lupa konteks.
   - Semua ukuran komponen, KaTeX, & SVG dikunci dalam `px` virtual `1280×720` (lantai font `>= 22px`, rumus `>= 24px`, plafon bawah mutlak `y <= 560px` di atas subtitle), `0` scrollbar (`overflow: visible`), dan `prevStage.end <= nextStage.start - 0.25`.
5. **ATURAN TANPA HIASAN KARTUN & BATAS TEKS:**
   - DILARANG membuat SVG kartun/ilustrasi dekoratif; SVG hanya boleh `LK.penMark(...)` atau `LK.coordPlot(...)` bila materi membahas grafik/koordinat.
   - Judul stage `<= 44` karakter, catatan samping baris `<= 36` karakter.
6. **WRITE-AS-SPOKEN 100% SINKRON AUDIO (`createSyncClock`):**
   - Setiap `phrase` di `at(phrase, occ, lead, blockId)` / `span(phrase, occ, blockId)` WAJIB cocok PERSIS kata per kata dengan `Words:` pada `blockId` tersebut (`exactHits` = 100%, `misses` = 0).
7. **KUIS INTERAKTIF (`LK.mathQuizBoard` + `#quiz-overlay`) & END-CARD SKOLACE:**
   - Pada Babak 4 (`b4_premise`, `b4_cue`, `b4_reveal`), gunakan `LK.createStage(virtualStage, masterTl, {{ id: "st-quiz", archetype: "math-quiz-board", start: bPrem.start, end: bAnc.start - 0.35 }})` + `LK.mathQuizBoard(quizStage, {{ badge: "KUIS", problemTex: "...", answerLabel: "Jawab:", lines: [...] }})`.
   - **ATURAN PRA-REVEAL & BATAS KUIS BABAK 4 (WAJIB KERAS):**
     * Sembunyikan `quizBoard.answerLabelEl` (`"Jawab:"`) (`gsap.set(quizBoard.answerLabelEl, {{ autoAlpha: 0 }}); masterTl.set(quizBoard.answerLabelEl, {{ autoAlpha: 0 }}, 0);`) dan **seluruh baris pembahasan kuis** (`quizBoard.lines`) hingga `quizRevealAt` (`Math.max(b4Rev.start, qp.answer_start ?? qp.end)`), lalu munculkan `answerLabelEl` (`masterTl.to(..., {{ autoAlpha: 1, duration: 0.2 }}, quizRevealAt)`) dan tulis tiap baris pembahasan via `LK.writeMathLine` mulai `quizRevealAt` (0/5 bocor sebelum jawaban).
     * Batasi lebar & jumlah baris pada `.ly-math-quiz-left` (maksimal `<= 5` baris rumus singkat `<= 38` karakter dengan catatan singkat; `LK.mathLines` otomatis menambah `.is-note-below` bila `rawExpr.length > 38`) agar catatan tidak menabrak rumus dan seluruh pembahasan tetap berada di atas batas bawah `y <= 560px`.
   - Hubungkan `#quiz-overlay` (opsi & pembahasan pakai `$...$`), `timeline.quiz_pause`, `ctx.selectQuizOption(...)`, `ctx.skipQuiz()`, serta `{{ onTick, onQuizSelect, onReset, autoFit }}`.
   - Kunci jawaban (`correctOpt`: `{quiz_summary.get("correct")}`).
   - Pada `b4_anchor`, gunakan `LK.mathAnchorBoard(...)` + `LK.writeMathLine(masterTl, ancBoard.rows[i], ...)` (bukan `focalCenter` berkartu), lalu tutup dengan `LK.buildEndCard(endStage, {{ brand: "SkolAce", domain: "skolace.my.id", subtitle: "Belajar UTBK Terarah & Interaktif", replayLabel: "↻ Ulangi Materi" }})` dan hubungkan `replayBtn` ke `ctx.replay()`."""

        lk_api_section = """**A. Layout Kit (`LK = window.SkolAceLayoutKit`) — Primitif Math Whiteboard V2 (`T03–T06`):**
- `LK.renderMathBoardDeck(masterTl, virtualStage, sync, [{ id, title, badge?, start, end, anchorItems?, mode = "single" | "split", leftHeading?, rightHeading?, problemLabel?, problemTex?, answerLabel?, left: [{ kind, label?, latex, note?, noteBelow?, start, end, penMark?, highlightTokens?, focus? }], right?: [...], rightRevealAt? }])` -> builder deklaratif utama untuk Babak 1–3 (otomatis `renderRichMath`, token KaTeX kiri→kanan tanpa pensil, plafon `y <= 560px`, indentasi `cont`, dan reveal kolom kanan).
- `LK.createStage(rootEl, masterTl, { id, archetype, start, end })` -> `stageEl` (`archetype`: `"math-board" | "math-quiz-board" | "math-anchor-board" | "end-card"`).
- `LK.mathBoard(container, { title, badge?, badgeTone?, mode?: "single" | "split", leftHeading?, rightHeading?, anchorItems? })` -> `{ root, leftEl, rightEl, anchorBar }`.
- `LK.mathLines(container, { problemLabel?, problemTex?, answerLabel?, overflowColumnEl?, lines: [{ kind?, label?, tex|latex|html, note?, noteBelow?, tone? }] })` -> `{ wrap, problemEl, answerLabelEl, linesWrap, lines: [{ root, exprEl, noteEl, kind, idx }], dimEarlyLines }` (catatan: bila `noteBelow: true` atau panjang ekspresi `> 38` karakter, otomatis mendapat kelas `.is-note-below` agar catatan turun ke bawah rumus tanpa tabrakan).
- `LK.writeMathLine(tl, lineRef, { start, duration?, end?, sfx? })` -> menulis baris rumus (dan catatan) per token KaTeX secara progresif.
- `LK.focusMathLine(tl, lineRef, { start, end })` -> menyorot `lineRef` sementara lalu memulihkan opacity sesuai `kind`.
- `LK.penMark(tl, time, lineRef, opts)` -> coretan vektor pada `lineRef` / `lineRef.exprEl` (`opts`: `{ type?: "circle" | "underline" | "box" | "strike", tone?: "accent" | "danger" | "correct" }`).
- `LK.highlightToken(tl, domEl, { start, end, style?, tone?, sfx? })` -> sorot elemen/token (`style`: `"marker" | "tint" | "pulse"`, `tone`: `"accent" | "danger" | "correct"`; juga mendukung bentuk positional `(tl, domEl, at, dur, tone)`).
- `LK.dualLinkPulse(tl, time, sourceEl, targetEl, { duration? })` -> sorot serentak murni (`is-hl-dual`) pada dua baris/elemen saat substitusi.
- `LK.mathAnchorBar(stageEl, items)` / `LK.formulaTint(el, tone)`.
- `LK.mathQuizBoard(stageEl, { badge?, badgeTone?, problemTex, answerLabel = "Jawab:", lines })` -> `{ root, leftEl, rightEl, badgeEl, problemEl, answerLabelEl, linesWrap, lines, dimEarlyLines }` (kiri soal + `Jawab:` di `.ly-math-quiz-left`, kanan `#quiz-overlay`).
- `LK.mathAnchorBoard(stageEl, { title, badge?, badgeTone?, items: [{ label, tex, tone? }] })` -> `{ root, headEl, titleWrite, badgeEl, listEl, rows: [{ root, labelEl, exprEl, idx }] }` (3 baris jangkar rumus datar; tulis tiap baris dengan `LK.writeMathLine(masterTl, ancBoard.rows[i], ...)`).
- `LK.buildEndCard(stageEl, { brand?, domain?, subtitle?, replayLabel? })` -> End-Card SkolAce penutup.
- `LK.renderRichMath(el, rawText, { display? })`, `LK.fitAll(stageEl)`."""

        lk_example_snippet = """```javascript
LK.renderMathBoardDeck(masterTl, virtualStage, sync, [
  {
    id: "st-contoh",
    title: "Contoh Soal",
    mode: "single",
    start: b2Setup.start - 0.15,
    end: b2End.end - 0.25,
    problemLabel: "Contoh:",
    problemTex: "$x^2 - 5x + 6 = 0$",
    left: [
      { kind: "known", label: "DIKETAHUI", latex: "a = 1,\\; b = -5,\\; c = 6", start: at("diketahui", 1, -0.1, "b2_setup"), end: at("diketahui", 1, 1.1, "b2_setup") },
      { kind: "work", latex: "(x - 2)(x - 3) = 0", note: "Faktorkan", start: at("faktor", 1, -0.1, "b2_step1"), end: at("faktor", 1, 1.2, "b2_step1"), highlightTokens: [{ start: at("faktor", 1, 0.1, "b2_step1"), end: at("faktor", 1, 1.2, "b2_step1"), style: "marker" }] },
      { kind: "final", latex: "x = 2 \\text{ atau } x = 3", tone: "correct", start: at("akar", 1, -0.1, "b2_step2"), end: at("akar", 1, 1.1, "b2_step2"), penMark: { type: "underline", tone: "correct", at: at("akar", 1, 0.4, "b2_step2") } }
    ]
  }
]);
```"""

        final_checklist = """- Seluruh blok Babak 1–3 memakai `LK.renderMathBoardDeck` (memuat seluruh `screen_steps` tanpa skip, dan memecah >5 baris rumus ke sub-papan berjangkar `anchorItems`), lalu Babak 4 memakai `LK.mathQuizBoard`, `LK.mathAnchorBoard`, dan `LK.buildEndCard`.
- `0` format bocor (`<strong>`/`$`/`\frac` di teks polos), `0` `focalCenter` berkartu untuk anchor, `0` scrollbar, `0` hardcoded hex, `0` stage ghosting, `0` misses di `syncClock`."""
    else:
        archetype_and_flow_rules = f"""4. **DILARANG KOORDINAT MANUAL & DILARANG POLA "MATERI KIRI + HIASAN KANAN":**
   - DILARANG menulis koordinat `left/top/width/height` manual untuk teks atau memakai pola lama "teks kiri + hiasan SVG kanan" untuk materi bahasa (`T07`/`T08`).
   - DILARANG menggunakan `actors_living_canvas`, `SkolAceV10Engine`, atau kelas `.sp-v10-*` lama.
   - WAJIB membangun SETIAP babak memakai `const stage = LK.createStage(virtualStage, masterTl, {{ id, archetype, start, end }});` ditambah TEPAT satu dari 7 builder `LK` (`focalCenter`, `radialMap`, `pipeline3`, `workbenchEditorial`, `contrastStack`, `contrastDuel`, `quizArena`), lalu panggil `LK.fitAll(stage);` setelah isi dirakit.
   - **RITME VISUAL DINAMIS (ANTI-MONOTON & ANTI-GHOSTING)**:
     * WAJIB memakai minimal **5 arketipe `LK` berbeda** dalam 1 episode.
     * **DILARANG** memakai arketipe yang sama pada 2 segmen bersebelahan (contoh ritme ideal: `focalCenter` → `radialMap` → `workbenchEditorial` → `pipeline3` / `contrastDuel` → `contrastStack` → `quizArena` → `focalCenter`).
     * Jaga waktu transisi antar-stage: `prevStage.end <= nextStage.start - 0.25` sehingga **0% stage ghosting** dan selalu maksimal 1 `.ly-stage` terlihat per frame!
5. **ATURAN TARGET PENULISAN DAUN `*Write` & SOROTAN AUDIO-SYNCED 1:1:**
   - WAJIB menargetkan HANYA referensi daun `*Write` yang dikembalikan builder `LK` (mis. `refs.titleWrite`, `refs.heroWrite`, `refs.branches[i].titleWrite`, `refs.branches[i].ruleWrite`, `refs.stations[i].bodyWrite`, `refs.wrongWrite`, `refs.rightWrite`, `refs.anchors[i].textWrite`, dll.) untuk `WK.writeText(...)` / `WK.writeWordSequence(...)`.
   - **TIMING TULIS MENDAHULUI UCAPAN & PROGRESSIVE REVEAL (`LK.revealItem`)**:
     * Animasi tulis kalimat/item dimulai sedikit mendahului atau tepat saat awal blok kalimat (`-0.15s` hingga `0s`, mis. `block.start - 0.15`), bukan tertinggal di belakang suara, lalu kata kuncinya disorot tepat di milidetik `atWord()`.
     * **WAJIB `LK.revealItem` (ANTI-BOCOR)**: Semua blok/kartu yang belum dibahas (cabang + garis konektor `radialMap`, kartu bedah `workbenchEditorial`, sisi kanan `contrastDuel`/`contrastStack`, baris jangkar & tombol ulangi `focalCenter`) WAJIB disembunyikan di awal stage memakai `LK.revealItem(masterTl, el, atTime)` dan baru dimunculkan tepat saat audio masuk ke bagian tersebut!
     * **LARANGAN STABILO PRA-TAMPIL**: Token kalimat awal (`<span class="ly-tok">`) wajib 100% polos (tanpa kelas stabilo statis) sampai audio menyebut kata target dan `LK.highlightToken` / `LK.swapWord` aktif.
   - **WAJIB AUDIO-SYNCED HIGHLIGHT 1:1 (MINIMAL 30+ AKSI)**: Setiap kata contoh, cabang aturan, huruf pembeda, kata dalam kalimat, dan bagian SVG yang diucapkan di `timeline.json` WAJIB dipicu dengan `LK.highlightToken(...)` / `LK.swapWord(...)` / `LK.spotlightSvgPart(...)` memakai `atWord()`/`wordSpan()` tepat waktu (celah tanpa aksi visual saat audio bicara `<= 2.5s`, minimal **30+ aksi** highlight/swap/spotlight per episode).
   - **WAJIB `WK.write*` DI KALIMAT INTI & JANGKAR**: Setiap kalimat inti (`workbenchEditorial`, `contrastStack`) dan seluruh baris jangkar (`anchors[i].textWrite`) wajib memakai animasi tulis `WK.writeText(...)` / `WK.writeWordSequence(...)`.
   - **LARANG KERAS** menembak sorotan (`WK.vocalHighlight` atau `LK.highlightToken`) ke kontainer kalimat utuh (`sentenceEl`, `wrongWrite`, `rightWrite`, `heroWrite`, `deckEl`, dll.). Sorotan kata WAJIB menargetkan token kata spesifik (`<span class="ly-tok">`) via `LK.renderTokens`/`LK.buildSentence` + `LK.highlightToken`/`LK.swapWord`, dan padukan dengan `LK.focusItem(masterTl, t, activeEl, siblingEls)` + `LK.resetFocus(masterTl, tEnd, allEls)`.
   - JANGAN pernah menyatukan nomor/badge/ikon ke dalam elemen `*Write` (builder `LK` sudah memisahkannya ke `numEl`/`badgeEl`).
   - JANGAN menumpuk waktu `WK.writeText` / `WK.writeWordSequence` secara paralel (beri selisih waktu yang cukup sehingga selalu `<= 1` kursor pena aktif per frame).
6. **STANDAR SVG DUOTONE BERAKTING (WAJIB 8–12 SVG INLINE UNIK):**
   - Buat inline SVG tajam (`svgEl("svg", {{ viewBox: "...", preserveAspectRatio: "xMidYMid meet" }})` dengan token `var(--v-*)`) dan masukkan ke slot terintegrasi `LK`:
     * `.ly-svg-slot` (`refs.svgSlot`) pada `focalCenter` (beri kelas `.ly-ambient-float` pada SVG hero untuk gerak melayang halus).
     * Konektor pada `radialMap`: WAJIB pakai konektor matematis bawaan `LK.radialMap` (`refs.connectorLines` dengan `WK.drawSvgStroke`); **DILARANG** membuat `<svg>` konektor manual kedua.
     * Mini ilustrasi stasiun & panah mekanisme pada `pipeline3` (`refs.stations[i].svgSlot` & `refs.connectors` dengan `.ly-dash-flow`).
     * Kaca pembesar / pena koreksi SVG pada `refs.overlayEl` di `workbenchEditorial` yang digerakkan tepat ke atas kata target memakai `masterTl.add(LK.pointAt(stage, pointerEl, targetTokenEl, {{ offsetY: -18, duration: 0.45 }}), tCue)`.
     * Ikon/emblem status pada `contrastStack` (`wrongIconSlot`, `rightIconSlot`) dan `contrastDuel` (`left.svgSlot`, `right.svgSlot`, `dividerSvgSlot`).
     * Ilustrasi tematik konteks soal pada `quizArena` (`refs.svgSlot`).
   - **WAJIB DUOTONE, TEKS SVG `>= 16px`, & `<g data-part="...">` AKTIF**: Setiap SVG kustom utama wajib memakai *duotone fill* (`color-mix(in srgb, var(--v-accent) 18%, transparent)` + `var(--v-surface)` + stroke `var(--v-accent)` / `var(--v-ink)`), **DILARANG** memakai teks SVG `< 16px` (`font-size` wajib `>= 16`), serta memiliki **minimal 3–5 `<g data-part="...">`** yang dipicu sinkron audio dengan `LK.spotlightSvgPart(masterTl, svgRoot, partName, atTime, dur)` dan/atau `WK.drawSvgStroke(masterTl, el, atTime, dur)`.
7. **BATAS KARAKTER PER SLOT (*TEXT BUDGET* KETAT & ANTI-PEMOTONGAN):**
   - Judul stage (`.ly-title`): `<= 44` karakter.
   - Judul cabang / stasiun / catatan: `<= 32` karakter.
   - Isi cabang / catatan bedah / aturan: `<= 68` karakter.
   - Kalimat utuh pada `workbenchEditorial` / `contrastStack`: `<= 145` karakter.
   - **LARANG KERAS** memotong kalimat panjang (`...`) ke dalam `ly-pipeline-3`: kalimat utuh `> 8` kata WAJIB ditampilkan utuh memakai `ly-contrast-stack` atau `ly-workbench-editorial`.
   - Jaga kalimat ringkas dan padat agar 0 clipping (`scrollHeight <= clientHeight`) dan gunakan skala tipografi besar kanvas `1280x720` (`layouts_1280.css`: panggung luas `top: 2.8%; height: 79.8%` tanpa badge narator atas, floor teks baca materi wajib `>= 22px` hingga `44px`, hanya eyebrow/micro-badge uppercase yang boleh `16-17px`).
8. **WRITE-AS-SPOKEN 100% SINKRON AUDIO (`writing_kit.js` + `createSyncClock`):**
   - Gunakan `WK.writeText(...)` dan `WK.writeWordSequence(...)` minimal **28+ kali** di seluruh episode.
   - **ATURAN SINKRONISASI KATA KRITIS**:
     * Setiap argumen `phrase` yang dikirim ke `at(phrase, occ, lead, blockId)`, `span(phrase, occ, blockId)`, atau `sentenceSpans(phrase, occ, blockId)` WAJIB merupakan kata/frasa berurutan PERSIS seperti tertulis di daftar `Words:` pada `blockId` tersebut di Bagian 4 (abaikan tanda baca, cocokkan bentuk `norm_token`).
     * HATI-HATI dengan pelafalan huruf/angka di transkrip audio (misalnya di audio tertulis `lima`, `ef`, `vee`, `pe`, `zet`, `je`, `es`, `ka`, dll. — selalu salin kata persis dari `Words:` pada blok yang sesuai!).
     * Target `exactHits` = 100%, `misses` = 0, `fuzzyFallbacks` = 0!
   - Distribusikan animasi merata dari `start` hingga `end` tiap blok agar tidak ada jeda > 2.2 detik tanpa aktivitas visual.
9. **KUIS INTERAKTIF (`quizArena` + `#quiz-overlay`) & JANGKAR MEMORI (`focalCenter`) & COMPANION TABLE:**
   - Pada babak 4 (`b4_premise`, `b4_cue`, `b4_reveal`), gunakan `LK.createStage(virtualStage, masterTl, {{ id: "st-quiz", archetype: "quiz-arena", start: bPrem.start, end: bAnc.start - 0.35 }})` + `LK.quizArena(quizStage, {{ checks: [...] }})` untuk panel kiri (`width: 32%`) dan hubungkan dengan `#quiz-overlay` native (`left: 480px..1232px`, `0px` overlap), `timeline.quiz_pause`, `ctx.selectQuizOption(...)`, `ctx.skipQuiz()`, serta kembalikan hooks `{{ onTick, onQuizSelect, onReset, autoFit }}` (untuk episode Bahasa/PBM seperti golden reference `pbm-01-03.js`, hapus kelas `ly-has-stages` pada `#player-shell` di akhir `build()` agar `#quiz-overlay` memakai gaya bawaan `player.css` tanpa terpotong).
   - Pastikan kunci jawaban (`correctOpt`) dan teks opsi serta pembahasan (`quizAnsSub`) persis mengikuti data kuis episode ini (`{quiz_summary.get("correct")}`).
   - Pada `b4_anchor`, gunakan `LK.createStage(..., {{ archetype: "focal-center", start: bAnc.start - 0.1, end: null }})` + `LK.focalCenter(ancStage, {{ ..., anchors: [...], replayLabel: "↻ Ulangi Materi" }})` dengan `LK.revealItem` per baris jangkar, lalu tutup dengan stage **End-Card SkolAce** menggunakan `LK.buildEndCard(endStage, {{ brand: "SkolAce", domain: "skolace.my.id", subtitle: "Belajar UTBK Terarah & Interaktif", replayLabel: "↻ Ulangi Materi" }})` di penghujung audio (~1.5–2.5 detik terakhir), hubungkan `replayBtn.addEventListener("click", () => ctx.replay())`, dan aktifkan pointerEvents saat stage aktif.
   - Jangan menghapus `#companion-tbody` bila sudah diisi `engine.js`."""

        lk_api_section = """**A. Layout Kit (`LK = window.SkolAceLayoutKit`):**
- `LK.createStage(rootEl, masterTl, { id, archetype, start, end })` -> `stageEl` (atau `null` jika root hilang; `start`/`end` menerima angka detik atau `{ start, dur }`; transisi antar stage otomatis mutually exclusive & anti-blank)
  * `archetype`: `"focal-center" | "radial-map" | "pipeline-3" | "workbench-editorial" | "contrast-stack" | "contrast-duel" | "quiz-arena"`
- `LK.focalCenter(stageEl, { eyebrow?, eyebrowTone?, title, svgContent?, heroText?, chips?: [{ label, text?, prefix?, tone? }], showChipsRow?, subtext?, anchors?: [{ num?, text, tone? }], replayLabel? })`
  -> `refs: { wrap, eyebrowWrite, titleWrite, svgSlot, heroWrite, chipsRow, chips: [{ root, prefixEl, labelWrite }], subWrite, anchorList, anchors: [{ root, numEl, textWrite }], replayBtn }`
- `LK.radialMap(stageEl, { title, badge?, badgeTone?, autoConnectors?, svgContent?, hubTitle, hubSub, branches: [{ num?, title, rule, example, tone? }] })`
  -> `refs: { headEl, titleWrite, badgeEl, connectorSlot, connectorLines, hubEl, hubTitleWrite, hubSubWrite, branches: [{ root, numEl, titleWrite, ruleWrite, exampleWrite }] }`
- `LK.pipeline3(stageEl, { title, badge?, badgeTone?, stations: [{ num?, badge?, title, body, example?, tone?, svgContent? }], connectors?, note? })`
  -> `refs: { headEl, titleWrite, badgeEl, stations: [{ root, numEl, badgeEl, svgSlot, titleWrite, bodyWrite, exampleWrite }], connectors: [c1, c2], noteEl, noteWrite }`
- `LK.workbenchEditorial(stageEl, { title, badge?, badgeTone?, tokens?: [{ key, text, className?, noSpace?, noSpaceBefore?, isPunct? }], sentenceText?, tokenizeSentence?, cols?: 2|3, notes: [{ num?, title, body, diffOld?, diffNew?, tone? }] })`
  -> `refs: { headEl, titleWrite, badgeEl, deckEl, sentenceEl, overlayEl, tokens (map key -> span.ly-tok DOM el), tokenList, notesEl, notes: [{ root, numEl, titleWrite, bodyWrite, diffRow, diffOldWrite, diffNewWrite }] }`
- `LK.contrastStack(stageEl, { title, badge?, badgeTone?, wrongLabel?, rightLabel?, wrongSentence, rightSentence, wrongNote?, rightNote? })`
  -> `refs: { headEl, titleWrite, badgeEl, wrongRow, wrongRail, wrongIconSlot, wrongWrite, wrongNoteWrite, rightRow, rightRail, rightIconSlot, rightWrite, rightNoteWrite }`
- `LK.contrastDuel(stageEl, { title, badge?, badgeTone?, left: { badge?, title, hero, body, tone?, svgContent? }, right: { badge?, title, hero, body, tone?, svgContent? }, dividerSymbol?, note? })`
  -> `refs: { headEl, titleWrite, badgeEl, left: { root, badgeEl, svgSlot, titleWrite, heroWrite, bodyWrite }, right: { root, badgeEl, svgSlot, titleWrite, heroWrite, bodyWrite }, dividerEl, dividerSymbolEl, dividerSvgSlot, noteEl, noteWrite }`
- `LK.quizArena(stageEl, { svgContent?, question?, checks: [{ num?, title, sub, tone? }] })`
  -> `refs: { panelEl, svgSlot, questionWrite, checksWrap, checks: [{ root, numEl, titleWrite, subWrite }] }`
- `LK.buildEndCard(stageEl, { brand?, domain?, subtitle?, replayLabel? })` -> membangun End-Card SkolAce penutup dengan emblem SVG vektor, wordmark, pil domain, tagline, dan tombol replay (`{ root, emblemSlot, crestSvg, brandEl, domainEl, subEl, replayBtn }`).
- `LK.revealItem(masterTl, el, at, { y = 14, dur = 0.28 })` -> menyembunyikan blok di `t=0` (`autoAlpha: 0`) dan memunculkannya di `at` (scrub-safe; kompatibel dengan `focusItem` agar sibling masa depan tidak ikut redup).
- `LK.renderTokens(containerEl, tokensOrText, opts?)` / `LK.buildSentence(containerEl, text, opts?)` -> memecah kalimat menjadi `<span class="ly-tok">` tanpa spasi sebelum tanda baca penutup & tanpa spasi ganda, mengembalikan `{ tokens, tokenList }`.
- `LK.highlightToken(masterTl, tokenEl, at, dur = 0.8, tone = "accent")` -> sorot kata spesifik (`"accent" | "danger" | "correct"`) berbasis GSAP timeline (`at` menerima detik atau `{ start, dur }`).
- `LK.swapWord(masterTl, tokenEl, rightText, at)` -> koreksi **inline seukuran kalimat (`font-size: 1em`, tanpa pil melayang)**: tandai salah (`--v-danger`) + coret di `at`, lalu `+0.35s` berubah mulus ke `rightText` (`--v-correct`).
- `LK.spotlightSvgPart(masterTl, svgRoot, partName, at, dur = null)` -> sorot `<g data-part="${partName}">` dan redupkan part lain ke `0.3` lalu pulihkan setelah `dur`.
- `LK.pointAt(stageEl, pointerEl, targetEl, { offsetY?: -18, duration?: 0.45, ease?, autoAlpha?, tl?, at? })` -> mengembalikan GSAP tween (atau `null`; pakai `const tw = LK.pointAt(...); if (tw) masterTl.add(tw, t);`).
- `LK.focusItem(masterTl, time, activeEl, siblingEls, { dimOpacity?: 0.28, scale?: 1.015, duration?: 0.25 })` -> **PENTING**: untuk `chips`/`branches`/`stations`/`notes`/`checks`/`anchors`, oper `item.root` (mis. `const roots = hook.chips.map(c => c.root)`), walau `LK` tetap menjaga agar objek `{ root }` tidak melempar `TypeError`.
- `LK.resetFocus(masterTl, time, allEls, { duration?: 0.25 })`
- `LK.fitAll(stageEl)`"""

        lk_example_snippet = """```javascript
const st1 = LK.createStage(virtualStage, masterTl, { id: "st-hook", archetype: "focal-center", start: 0, end: b1End.end - 0.25 });
const hook = LK.focalCenter(st1, { eyebrow: "KONSEP UTAMA", title: "Judul Babak", heroText: "Kalimat fokus utama", chips: [{ label: "Poin A" }, { label: "Poin B" }] });
hook.svgSlot.appendChild(myHookSvg);
LK.fitAll(st1);
WK.writeText(masterTl, hook.titleWrite, Math.max(0, b1Hook.start - 0.12), { duration: 0.65 });
WK.drawSvgStroke(masterTl, myHookPath, b1Hook.start + 0.1, 0.5);
LK.spotlightSvgPart(masterTl, myHookSvg, "inti", at("frasa kunci", 1, -0.05, "b1_hook"), 1.2);
WK.writeText(masterTl, hook.heroWrite, Math.max(0, b1Hook.start + 0.25), { duration: 0.85 });
LK.highlightToken(masterTl, myTokEl, at("kata contoh", 1, 0, "b1_hook"), 0.9, "accent");
```"""

        final_checklist = """- Seluruh blok dari `b1_hook` sampai `b4_anchor` dikoreografikan penuh memakai `LK.createStage` + minimal 5 arketipe `LK` berbeda (tanpa 2 arketipe identik berurutan), `LK.fitAll`, `LK.pointAt`, `LK.focusItem`, dan 8–12 inline SVG `var(--v-*)`.
- `0` hardcoded hex (`#...`), `0` `actors_living_canvas`, `0` stage ghosting, `0` misses di `syncClock`."""

    comp_table = script_data.get("companion_reference_table")
    comp_meta: dict[str, Any] | None = None
    if isinstance(comp_table, dict) and comp_table.get("rows"):
        comp_meta = {
            "title": comp_table.get("title", ""),
            "columns": comp_table.get("columns", []),
            "total_rows": len(comp_table.get("rows", [])),
            "sample_rows": comp_table.get("rows", [])[:4],
        }

    script_payload = {
        "episode_id": episode_id,
        "subtes": script_data.get("subtes") or timeline.get("subtes", ""),
        "judul_episode": script_data.get("judul_episode") or timeline.get("judul_episode", ""),
        "teaching_mode": script_data.get("teaching_mode", ""),
        "quiz": quiz_summary,
        "visual_cues": script_data.get("visual_cues") or {},
        "blocks": [
            {
                "id": b.get("id"),
                "babak": b.get("babak"),
                "role": b.get("role"),
                "text": b.get("text"),
                "screen_steps": b.get("screen_steps"),
                "visual_hint": b.get("visual_hint"),
                "stage_payload": b.get("stage_payload"),
            }
            for b in (script_data.get("blocks") or [])
        ],
        "companion_reference_table_meta": comp_meta,
    }

    timeline_meta = {
        "episode_id": episode_id,
        "duration_sec": timeline.get("duration_sec"),
        "tempo": timeline.get("tempo"),
        "chapters": timeline.get("chapters"),
        "modules": timeline.get("modules"),
        "quiz_pause": timeline.get("quiz_pause"),
    }

    prompt = f"""Kamu adalah Senior Creative Technologist & Motion Graphics Engineer untuk SkolAce Web Player.
Tugasmu: tulis SATU file modul JavaScript V9/LK mandiri yang lengkap, tajam, interaktif, dan sinkron 100% dengan audio untuk episode `{episode_id}` (`web_player/js/custom_lessons/{episode_id}.js`).

========================================================================
1. ATURAN ARSITEKTUR & TATA LETAK `LK` + `WK` WAJIB (TIDAK BOLEH DILANGGAR)
========================================================================
1. Bungkus seluruh kode JavaScript final di antara delimiter PERSIS berikut:
   {JS_START_DELIM}
   (function () {{
     "use strict";
     ...
   }})();
   {JS_END_DELIM}
   JANGAN menaruh markdown fence (```js atau ```) di dalam delimiter tersebut.
2. Daftarkan modul ke:
   `window.SkolAceCustomLessons["{episode_id}"] = {{ build }};`
   Di awal `build(masterTl, timeline, ctx, sceneData)`:
   `const WK = window.SkolAceWritingKit;`
   `const LK = window.SkolAceLayoutKit;`
   `const virtualStage = document.getElementById("virtual-stage") || ctx.activeZone;`
   PENTING: DILARANG mengosongkan `virtualStage.innerHTML = ""` (karena `#quiz-overlay` dan `#lesson-svg` berada di dalam `#virtual-stage`)! Bersihkan hanya `svg.innerHTML = ""` dan `.ly-stage` lama via `virtualStage.querySelectorAll(".ly-stage").forEach(n => n.remove())`.
3. **0 HARDCODED HEX (`#[0-9a-fA-F]{{3,8}}`)**:
   - DILARANG keras menulis kode warna hex di mana pun dalam file JS ini (termasuk di SVG `fill`/`stroke`, string CSS, maupun komentar).
   - WAJIB 100% memakai token CSS tema SkolAce: `{", ".join(tokens)}` serta `color-mix(in srgb, var(--v-...) XX%, ...)`.
   - Warna harus kontras dan tajam di ke-4 tema (`light`, `prism`, `velvet`, `dark`).
{archetype_and_flow_rules}

========================================================================
2. API LENGKAP `window.SkolAceLayoutKit` (`LK`) & `window.SkolAceWritingKit` (`WK`)
========================================================================
{lk_api_section}

**B. Writing Kit (`WK = window.SkolAceWritingKit`):**
- `WK.svgEl(tag, attrs, text)`, `WK.htmlEl(tag, attrs, children)`
- `WK.writeText(tl, el, atTime, {{ duration?, text?, highlightWords? }})`
- `WK.writeWordSequence(tl, containerEl, items, {{ leadSec? }})` — `items`: `[{{ text, start, end, className?, vocalMark?, id? }}]`
- `WK.drawSvgStroke(tl, svgPathOrShapeEl, atTime, duration = 0.55, ease = "power2.out")`
- `WK.vocalHighlight(tl, el, start, end, {{ tone?: "correct" | "danger", fadeAfter?: boolean }})`
- `WK.svgPartSpotlight(tl, targetEl, siblingEls, start, end = null, {{ dimOpacity?, scale?, glow?, tone?, keep? }})`
- `clock.atWord(phrase, occ = 1, leadSec = -0.18, {{ blockId }})`, `clock.wordSpan(...)`, `clock.phraseWordSpans(...)`, `clock.blockSpan(blockId)`

**C. Pola Singkat `LK` + `WK`:**
{lk_example_snippet}

========================================================================
3. REFERENSI WIRING `#quiz-overlay` & RUNTIME HOOKS (`ppu-02-01-p1.js`)
========================================================================
```javascript
{ref_patterns}
```

========================================================================
4. DATA EPISODE & TIMELINE PERSIS (`{episode_id}`)
========================================================================
[TIMELINE META]
{json.dumps(timeline_meta, ensure_ascii=False, indent=2)}

[SCRIPT JSON PAYLOAD]
{json.dumps(script_payload, ensure_ascii=False, indent=2)}

[TIMELINE BLOCKS & WORD TIMESTAMPS (SUMBER KEBENARAN `atWord` / `wordSpan`)]
{timeline_compact}

========================================================================
5. TULIS SEKARANG KODE JS FINAL UNTUK `{episode_id}`
========================================================================
Pastikan:
{final_checklist}
- Keluarkan HANYA kode di antara `{JS_START_DELIM}` dan `{JS_END_DELIM}`.
"""
    return prompt


def extract_js_from_response(raw_text: str) -> str:
    """Extract JS module between delimiters, stripping accidental markdown fences."""
    text = str(raw_text or "").strip()
    if JS_START_DELIM in text and JS_END_DELIM in text:
        start_idx = text.index(JS_START_DELIM) + len(JS_START_DELIM)
        end_idx = text.index(JS_END_DELIM, start_idx)
        extracted = text[start_idx:end_idx].strip()
    elif JS_START_DELIM in text:
        start_idx = text.index(JS_START_DELIM) + len(JS_START_DELIM)
        extracted = text[start_idx:].strip()
    else:
        m = re.search(r"```(?:javascript|js)?\s*\n(.*?)```", text, re.DOTALL | re.IGNORECASE)
        extracted = m.group(1).strip() if m else text

    extracted = re.sub(r"^```(?:javascript|js)?\s*\n", "", extracted, flags=re.IGNORECASE)
    extracted = re.sub(r"\n```\s*$", "", extracted)
    return extracted.strip() + "\n"


def _split_top_level_args(arg_str: str) -> list[str]:
    """Split comma-separated JS arguments respecting quotes, parens, brackets, braces."""
    args: list[str] = []
    cur: list[str] = []
    depth_paren = 0
    depth_brack = 0
    depth_brace = 0
    in_quote: str | None = None
    escape = False

    for ch in arg_str:
        if escape:
            cur.append(ch)
            escape = False
            continue
        if in_quote is not None:
            cur.append(ch)
            if ch == "\\":
                escape = True
            elif ch == in_quote:
                in_quote = None
            continue
        if ch in ('"', "'", "`"):
            in_quote = ch
            cur.append(ch)
        elif ch == "(":
            depth_paren += 1
            cur.append(ch)
        elif ch == ")":
            depth_paren -= 1
            cur.append(ch)
        elif ch == "[":
            depth_brack += 1
            cur.append(ch)
        elif ch == "]":
            depth_brack -= 1
            cur.append(ch)
        elif ch == "{":
            depth_brace += 1
            cur.append(ch)
        elif ch == "}":
            depth_brace -= 1
            cur.append(ch)
        elif ch == "," and depth_paren == 0 and depth_brack == 0 and depth_brace == 0:
            args.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
    if cur or args:
        args.append("".join(cur).strip())
    return args


def _search_in_pool(pool: list[dict[str, Any]], tokens: list[str], occurrence: int) -> list[dict[str, Any]] | None:
    """Exact contiguous token match in word pool (mirrors writing_kit.js searchInPool)."""
    if not tokens or len(pool) < len(tokens):
        return None
    matches: list[list[dict[str, Any]]] = []
    tlen = len(tokens)
    for i in range(len(pool) - tlen + 1):
        if all(pool[i + j]["norm"] == tokens[j] for j in range(tlen)):
            matches.append(pool[i : i + tlen])
    if len(matches) >= occurrence and occurrence >= 1:
        return matches[occurrence - 1]
    return None


def _expand_spoken_tokens(tokens: list[str]) -> list[str]:
    """Expand single-letter/roman/digit tokens using generic Indonesian spoken equivalences."""
    out: list[str] = []
    for t in tokens:
        if t in SPOKEN_EQUIV:
            out.append(SPOKEN_EQUIV[t][0])
        else:
            out.append(t)
    return out


def _best_snap_slice(
    pool: list[dict[str, Any]],
    tokens: list[str],
    occurrence: int,
) -> tuple[list[dict[str, Any]], int, float] | None:
    """Find best matching contiguous slice in pool for snapping an imperfect phrase."""
    if not pool or not tokens:
        return None

    # 1. Try generic spoken equivalence exact match
    expanded = _expand_spoken_tokens(tokens)
    if expanded != tokens:
        m = _search_in_pool(pool, expanded, occurrence)
        if m:
            return m, occurrence, 0.99
        m1 = _search_in_pool(pool, expanded, 1)
        if m1:
            return m1, 1, 0.95

    # 2. Try normalized concatenation match (handles hyphenated vs split words)
    joined_target = "".join(expanded)
    n_toks = len(expanded)
    best_score = 0.0
    best_slice: list[dict[str, Any]] | None = None
    min_w = max(1, n_toks - 1)
    max_w = min(len(pool), n_toks + 2)

    for wlen in range(min_w, max_w + 1):
        for i in range(len(pool) - wlen + 1):
            window = pool[i : i + wlen]
            wnorms = [w["norm"] for w in window]
            joined_win = "".join(wnorms)
            if joined_win == joined_target:
                return window, 1, 0.98
            score = difflib.SequenceMatcher(None, " ".join(expanded), " ".join(wnorms)).ratio()
            # Bonus if all target tokens of len>=4 appear in window
            long_toks = [t for t in expanded if len(t) >= 4]
            if long_toks and all(any(t in wn or wn in t for wn in wnorms) for t in long_toks):
                score = max(score, 0.78)
            if score > best_score:
                best_score = score
                best_slice = window

    if best_slice is not None and best_score >= 0.68:
        # Compute exact occurrence index of this slice's normalized tokens in pool
        slice_norms = [w["norm"] for w in best_slice]
        occ_idx = 1
        seen = 0
        for i in range(len(pool) - len(slice_norms) + 1):
            if [pool[i + j]["norm"] for j in range(len(slice_norms))] == slice_norms:
                seen += 1
                if pool[i] is best_slice[0]:
                    occ_idx = seen
                    break
        return best_slice, occ_idx, best_score
    return None


def _parse_clock_calls(js_code: str) -> list[dict[str, Any]]:
    """Locate all at / span / sentenceSpans / clock.atWord / clock.wordSpan / clock.phraseWordSpans calls."""
    pattern = re.compile(
        r"(?<![A-Za-z0-9_$])(?:clock\.)?(atWord|wordSpan|phraseWordSpans|at|span|sentenceSpans)\s*\("
    )
    calls: list[dict[str, Any]] = []
    pos = 0
    n = len(js_code)
    while pos < n:
        m = pattern.search(js_code, pos)
        if not m:
            break
        fn_name = m.group(1)
        open_idx = m.end() - 1
        depth = 0
        in_quote: str | None = None
        escape = False
        i = open_idx
        close_idx = -1
        while i < n:
            ch = js_code[i]
            if escape:
                escape = False
            elif in_quote is not None:
                if ch == "\\":
                    escape = True
                elif ch == in_quote:
                    in_quote = None
            else:
                if ch in ('"', "'", "`"):
                    in_quote = ch
                elif ch == "(":
                    depth += 1
                elif ch == ")":
                    depth -= 1
                    if depth == 0:
                        close_idx = i
                        break
            i += 1
        if close_idx == -1:
            pos = m.end()
            continue

        inner = js_code[open_idx + 1 : close_idx]
        args = _split_top_level_args(inner)
        if args and len(args[0]) >= 2 and args[0][0] in ('"', "'") and args[0][-1] == args[0][0]:
            phrase = args[0][1:-1]
            # Skip template/dynamic or non-literal entries and skip helper definitions
            if "\\" not in phrase and "${" not in phrase:
                occ = 1
                occ_literal = True
                if len(args) >= 2 and re.fullmatch(r"\d+", args[1]):
                    occ = int(args[1])
                elif len(args) >= 2 and args[1]:
                    occ_literal = False

                block_id: str | None = None
                # Inspect remaining args for blockId string or { blockId: "..." }
                for a in args[2:]:
                    bm = re.fullmatch(r"""['"]([A-Za-z0-9_-]+)['"]""", a)
                    if bm:
                        block_id = bm.group(1)
                        break
                    om = re.search(r"""blockId\s*:\s*['"]([A-Za-z0-9_-]+)['"]""", a)
                    if om:
                        block_id = om.group(1)
                        break

                # Compute exact span of first arg string inside js_code
                arg0_start = js_code.find(args[0], open_idx + 1, close_idx)
                calls.append(
                    {
                        "fn": fn_name,
                        "phrase": phrase,
                        "quote": args[0][0],
                        "occ": occ,
                        "occ_literal": occ_literal,
                        "block_id": block_id,
                        "arg0_start": arg0_start,
                        "arg0_end": arg0_start + len(args[0]) if arg0_start != -1 else -1,
                        "full_start": m.start(),
                        "full_end": close_idx + 1,
                        "args": args,
                    }
                )
        pos = close_idx + 1
    return calls


def audit_and_snap_sync_calls(
    js_code: str,
    timeline: dict[str, Any],
    *,
    snap: bool = True,
) -> tuple[str, dict[str, Any]]:
    """Verify (and optionally deterministically snap) all sync calls against timeline.json."""
    blocks = timeline.get("blocks") or []
    all_words: list[dict[str, Any]] = []
    block_words: dict[str, list[dict[str, Any]]] = {}
    for blk in blocks:
        bid = str(blk.get("id") or "")
        wlist: list[dict[str, Any]] = []
        for w in blk.get("words") or []:
            entry = {
                "word": str(w.get("word") or ""),
                "norm": norm_token(w.get("word") or ""),
                "start": float(w.get("start") or 0.0),
                "end": float(w.get("end") or 0.0),
                "blockId": bid,
            }
            wlist.append(entry)
            all_words.append(entry)
        block_words[bid] = wlist

    calls = _parse_clock_calls(js_code)
    exact_hits = 0
    snapped_count = 0
    misses: list[dict[str, Any]] = []
    snapped_details: list[dict[str, Any]] = []
    replacements: list[tuple[int, int, str]] = []

    for c in calls:
        phrase = c["phrase"]
        occ = c["occ"]
        bid = c["block_id"]
        pool = block_words.get(bid, all_words) if bid else all_words
        tokens = tokenize_phrase(phrase)
        if not tokens:
            misses.append({"fn": c["fn"], "phrase": phrase, "blockId": bid, "reason": "empty_tokens"})
            continue

        matched = _search_in_pool(pool, tokens, occ)
        if matched is not None:
            exact_hits += 1
            continue

        # Try snapping if enabled and arg0 is clean literal
        if snap and c["occ_literal"] and c["arg0_start"] != -1:
            snapped = _best_snap_slice(pool, tokens, occ)
            if snapped is not None:
                win, new_occ, score = snapped
                # Strip trailing/leading punctuation cleanly while preserving exact word tokens
                clean_words = [re.sub(r"^[^\w]+|[^\w]+$", "", w["word"]) or w["word"] for w in win]
                new_phrase = " ".join(clean_words)
                new_tokens = tokenize_phrase(new_phrase)
                if _search_in_pool(pool, new_tokens, new_occ) is not None and '"' not in new_phrase and "'" not in new_phrase:
                    if new_occ == occ:
                        replacements.append((c["arg0_start"], c["arg0_end"], f'{c["quote"]}{new_phrase}{c["quote"]}'))
                    else:
                        # Update both phrase and occ argument
                        new_args = list(c["args"])
                        new_args[0] = f'{c["quote"]}{new_phrase}{c["quote"]}'
                        if len(new_args) >= 2:
                            new_args[1] = str(new_occ)
                        call_prefix = js_code[c["full_start"] : js_code.find("(", c["full_start"]) + 1]
                        replacements.append((c["full_start"], c["full_end"], f"{call_prefix}{', '.join(new_args)})"))
                    snapped_count += 1
                    exact_hits += 1
                    snapped_details.append(
                        {"old": phrase, "new": new_phrase, "blockId": bid, "occ": new_occ, "score": round(score, 3)}
                    )
                    continue

        misses.append({"fn": c["fn"], "phrase": phrase, "occ": occ, "blockId": bid, "reason": "not_found"})

    if replacements:
        # Apply from end to start so offsets stay valid
        updated = js_code
        for start_i, end_i, rep_txt in sorted(replacements, key=lambda x: x[0], reverse=True):
            updated = updated[:start_i] + rep_txt + updated[end_i:]
    else:
        updated = js_code

    stats = {
        "total_calls": len(calls),
        "exact_hits": exact_hits,
        "snapped_count": snapped_count,
        "misses_count": len(misses),
        "misses": misses,
        "snapped_details": snapped_details,
    }
    return updated, stats


def validate_generated_js(
    js_code: str,
    episode_id: str,
    timeline: dict[str, Any],
) -> tuple[bool, list[str], dict[str, Any]]:
    """Run static syntax, zero-hex, registration, SVG/write counts, and sync audit gates."""
    errors: list[str] = []

    # 1. node --check syntax gate
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf:
            tf.write(js_code)
            tmp_path = Path(tf.name)
        proc = subprocess.run(
            ["node", "--check", str(tmp_path)],
            capture_output=True,
            text=True,
            timeout=20,
        )
        if proc.returncode != 0:
            err_msg = (proc.stderr or proc.stdout or "Unknown syntax error").strip()
            errors.append(f"node --check gagal (exit {proc.returncode}): {err_msg[:400]}")
    except FileNotFoundError:
        errors.append("Executable 'node' tidak ditemukan di PATH untuk menjalankan node --check.")
    except Exception as exc:
        errors.append(f"Gagal menjalankan node --check: {exc}")
    finally:
        if tmp_path is not None:
            tmp_path.unlink(missing_ok=True)

    # 2. Zero hardcoded hex gate
    hex_hits = HEX_COLOR_RE.findall(js_code)
    if hex_hits:
        errors.append(
            f"Ditemukan {len(hex_hits)} hardcoded hex color ({', '.join(hex_hits[:6])}). "
            "WAJIB ganti 100% dengan token CSS var(--v-*)."
        )

    # 3. Registration gate
    reg_pat = re.compile(
        rf"window\.SkolAceCustomLessons\s*\[\s*['\"]{re.escape(episode_id)}['\"]\s*\]"
    )
    if not reg_pat.search(js_code):
        errors.append(
            f"Registrasi window.SkolAceCustomLessons[\"{episode_id}\"] tidak ditemukan."
        )

    # 3b. LayoutKit (LK) gate: zero actors_living_canvas, mandatory SkolAceLayoutKit + createStage + >=5 distinct archetypes + 0 consecutive identical
    if re.search(r"\bactors_living_canvas\b", js_code):
        errors.append("Ditemukan penggunaan terlarang 'actors_living_canvas'.")

    if re.search(r"\bvirtualStage\.innerHTML\s*=", js_code):
        errors.append("DILARANG mengosongkan virtualStage.innerHTML (akan menghapus #quiz-overlay).")

    if "SkolAceLayoutKit" not in js_code:
        errors.append("Wajib menggunakan window.SkolAceLayoutKit (LK).")

    if not re.search(r"\bbuildEndCard\s*\(", js_code):
        errors.append("Wajib menggunakan LK.buildEndCard(...) untuk tampilan End-Card SkolAce di penutup.")

    # Detect episode family (math T03-T06 vs language)
    script_data: dict[str, Any] = {}
    script_path = SCRIPTS_JSON_DIR / f"{episode_id}.json"
    if script_path.exists():
        try:
            script_data = json.loads(script_path.read_text(encoding="utf-8"))
        except Exception:
            script_data = {}
    ep_meta = _detect_episode_family(episode_id, script_data, timeline)
    is_math = bool(ep_meta["is_math"])

    create_stage_cnt = len(re.findall(r"\bcreateStage\s*\(", js_code))
    deck_boards_cnt = 0
    if re.search(r"\brenderMathBoardDeck\s*\(", js_code):
        deck_boards_cnt = len(re.findall(r"\b(?:id|title)\s*:", js_code))
        # Count at least 1 board per renderMathBoardDeck call, or board objects with leftLines/rightLines
        line_group_cnt = len(re.findall(r"\bleftLines\s*:", js_code))
        deck_boards_cnt = max(1, line_group_cnt)
    effective_stage_cnt = create_stage_cnt + deck_boards_cnt
    if effective_stage_cnt < 4:
        errors.append(f"Pemanggilan LK.createStage terlalu sedikit ({effective_stage_cnt} < 4).")

    svg_count = len(re.findall(r"""svgEl\(\s*['"]svg['"]|<svg\b|\bcoordPlot\s*\(""", js_code))
    write_text_cnt = len(re.findall(r"\bwriteText\s*\(", js_code))
    write_seq_cnt = len(re.findall(r"\bwriteWordSequence\s*\(", js_code))
    total_write_cnt = write_text_cnt + write_seq_cnt
    hl_action_cnt = len(
        re.findall(r"\b(?:highlightToken|swapWord|spotlightSvgPart|penMark)\s*\(", js_code)
    )
    data_part_cnt = len(
        re.findall(
            r"""<g\b[^>]*\bdata-part\s*=|['"]data-part['"]\s*:|\bdata-part\s*:""",
            js_code,
        )
    )

    if is_math:
        lk_seq = re.findall(
            r"\b(?:LK|SkolAceLayoutKit)\.(mathBoard|mathLines|mathQuizBoard|mathAnchorBoard|focalCenter|buildEndCard)\s*\(",
            js_code,
        )
        distinct_archetypes = set(lk_seq)

        forbidden_lang = re.findall(
            r"\b(?:LK|SkolAceLayoutKit)\.(radialMap|workbenchEditorial|pipeline3|contrastStack|contrastDuel)\s*\(",
            js_code,
        )
        if forbidden_lang:
            errors.append(
                f"Jalur Math Whiteboard (T03-T06) DILARANG memakai arketipe Bahasa: {', '.join(sorted(set(forbidden_lang)))}."
            )
        has_deck = bool(re.search(r"\b(?:LK|SkolAceLayoutKit)\.renderMathBoardDeck\s*\(", js_code))
        if not has_deck and not re.search(r"\b(?:LK|SkolAceLayoutKit)\.mathBoard\s*\(", js_code):
            errors.append("Jalur Math Whiteboard (T03-T06) wajib menggunakan LK.renderMathBoardDeck(...) atau LK.mathBoard(...).")
        if not has_deck and not re.search(r"\b(?:LK|SkolAceLayoutKit)\.mathLines\s*\(", js_code):
            errors.append("Jalur Math Whiteboard (T03-T06) wajib menggunakan LK.renderMathBoardDeck(...) atau LK.mathLines(...).")
        if not re.search(r"\b(?:LK|SkolAceLayoutKit)\.mathQuizBoard\s*\(", js_code):
            errors.append("Jalur Math Whiteboard (T03-T06) wajib menggunakan LK.mathQuizBoard(...).")
        if not re.search(r"\b(?:LK|SkolAceLayoutKit)\.mathAnchorBoard\s*\(", js_code):
            errors.append(
                "Jalur Math Whiteboard (T03-T06) wajib menggunakan LK.mathAnchorBoard(...) untuk Jangkar Memori (BUKAN focalCenter berkartu)."
            )

        write_math_cnt = len(re.findall(r"\b(?:LK|SkolAceLayoutKit)\.writeMathLine\s*\(", js_code))
        if not has_deck and write_math_cnt < 4:
            errors.append(
                f"Jalur Math Whiteboard (T03-T06) wajib memakai LK.writeMathLine(...) untuk menulis baris rumus per token (ditemukan {write_math_cnt} < 4)."
            )

        focus_hl_cnt = len(
            re.findall(r"\b(?:LK|SkolAceLayoutKit)\.(?:focusMathLine|highlightToken)\s*\(", js_code)
        ) + len(re.findall(r"\b(?:highlightTokens|focus)\s*:", js_code))
        if focus_hl_cnt < 2:
            errors.append(
                f"Jalur Math Whiteboard (T03-T06) wajib memakai LK.focusMathLine / LK.highlightToken pada poin yang dirujuk ulang audio (ditemukan {focus_hl_cnt} < 2)."
            )

        # Reject split mathBoard without rightRevealAt
        for mb_m in re.finditer(r"\b(?:LK|SkolAceLayoutKit)\.mathBoard\s*\([^;]{0,400}\)", js_code, re.DOTALL):
            snippet = mb_m.group(0)
            is_single = re.search(r"""mode\s*:\s*['"]single['"]|split\s*:\s*false""", snippet)
            if not is_single and not re.search(r"\brightRevealAt\s*:", snippet):
                errors.append(
                    "LK.mathBoard mode 'split' wajib menyertakan `rightRevealAt` agar kolom kanan muncul setelah kolom kiri selesai (alir kiri->kanan)."
                )
                break

        # Reject raw <strong>/<b> assigned via textContent
        if re.search(r"\.textContent\s*=\s*[^;\n]*(?:<strong|<b\b|\\frac|\\text\{|\$)", js_code):
            errors.append(
                "DILARANG menulis tag <strong>/<b> atau sintaks LaTeX/$/\\frac ke `.textContent`; gunakan LK.renderRichMath(...)."
            )

        # Validate highlightToken target is not null or SVG <text>
        for ht_m in re.finditer(
            r"\b(?:LK|SkolAceLayoutKit)\.highlightToken\s*\(\s*[^,]+,\s*([^,\n]+)",
            js_code,
        ):
            tgt_expr = ht_m.group(1).strip()
            if tgt_expr == "null" or re.search(r"querySelector\s*\(\s*['\"]text['\"]", tgt_expr):
                errors.append(
                    f"LK.highlightToken tidak boleh menargetkan `null` atau SVG `<text>`: {tgt_expr}"
                )
    else:
        if not re.search(r"\brevealItem\s*\(", js_code):
            errors.append("Wajib menggunakan LK.revealItem(...) untuk progressive reveal blok/kartu yang belum dibahas.")
        if create_stage_cnt < 5:
            errors.append(f"Pemanggilan LK.createStage terlalu sedikit ({create_stage_cnt} < 5).")

        lk_seq = re.findall(
            r"\b(?:LK|SkolAceLayoutKit)\.(focalCenter|radialMap|pipeline3|workbenchEditorial|contrastStack|contrastDuel|quizArena)\s*\(",
            js_code,
        )
        distinct_archetypes = set(lk_seq)
        if len(distinct_archetypes) < 5:
            errors.append(
                f"Arketipe LK berbeda hanya {len(distinct_archetypes)} ({', '.join(sorted(distinct_archetypes)) or 'none'}; minimal 5)."
            )
        consecutive_dups = [
            f"{a}->{b}@{idx}"
            for idx, (a, b) in enumerate(zip(lk_seq, lk_seq[1:]))
            if a == b
        ]
        if consecutive_dups:
            errors.append(
                f"Dilarang memakai arketipe LK identik berurutan: {', '.join(consecutive_dups[:5])}."
            )

        # 4. Inline SVG count >= 6 (coordPlot generates a deterministic inline SVG)
        if svg_count < 6:
            errors.append(f"Jumlah inline SVG kustom hanya {svg_count} (minimal 6, ideal 8-12).")

        # 5. writeText / writeWordSequence count >= 25
        if total_write_cnt < 25:
            errors.append(
                f"Total pemanggilan writeText/writeWordSequence hanya {total_write_cnt} (minimal 25)."
            )

        # 5b. Choreography action density, container highlight guard, and SVG <g data-part="..."> gate
        if hl_action_cnt < 20:
            errors.append(
                f"Aksi highlightToken/swapWord/spotlightSvgPart terlalu sedikit ({hl_action_cnt} < 20, target 30+)."
            )

        vh_targets = re.findall(r"\bvocalHighlight\s*\(\s*[^,]+,\s*([^,\n]+)", js_code)
        bad_vh_targets = [
            t.strip()
            for t in vh_targets
            if re.search(
                r"\b(?:sentence\w*|wrongWrite|rightWrite|heroWrite|subWrite|noteWrite|bodyWrite|deckEl|stage\w*|wrongRow|rightRow)\b",
                t,
                re.IGNORECASE,
            )
            and not re.search(r"\btoken|\btok\b", t, re.IGNORECASE)
        ]
        if bad_vh_targets:
            errors.append(
                f"DILARANG menembak vocalHighlight ke kontainer kalimat besar ({', '.join(bad_vh_targets[:4])}); gunakan LK.highlightToken/swapWord pada token kata."
            )

        if data_part_cnt < 3:
            errors.append(
                f"SVG kustom kurang terstruktur: hanya ditemukan {data_part_cnt} '<g data-part=...>' (minimal 3, ideal 3-5 per SVG utama)."
            )

    # 6. Sync audit (misses == 0)
    _, sync_stats = audit_and_snap_sync_calls(js_code, timeline, snap=False)
    min_sync_calls = 6 if is_math else 15
    if sync_stats["total_calls"] < min_sync_calls:
        errors.append(
            f"Pemanggilan at/span/atWord/wordSpan terlalu sedikit ({sync_stats['total_calls']} < {min_sync_calls})."
        )
    if sync_stats["misses_count"] > 0:
        sample_misses = "; ".join(
            f"{m['fn']}('{m['phrase']}', block={m['blockId']})" for m in sync_stats["misses"][:8]
        )
        errors.append(
            f"Terdapat {sync_stats['misses_count']} sync phrase yang tidak cocok dengan timeline.json: {sample_misses}"
        )

    metrics = {
        "hex_count": len(hex_hits),
        "svg_count": svg_count,
        "data_part_count": data_part_cnt,
        "hl_action_count": hl_action_cnt,
        "write_text_count": write_text_cnt,
        "write_word_sequence_count": write_seq_cnt,
        "total_write_calls": total_write_cnt,
        "create_stage_count": create_stage_cnt,
        "lk_archetype_sequence": lk_seq,
        "lk_distinct_archetypes": sorted(distinct_archetypes),
        "sync": sync_stats,
    }
    return len(errors) == 0, errors, metrics


def build_repair_prompt(episode_id: str, errors: list[str], timeline: dict[str, Any]) -> str:
    """Build targeted repair instruction for CDP retry."""
    bullet_errors = "\n".join(f"- {e}" for e in errors)
    script_data: dict[str, Any] = {}
    script_path = SCRIPTS_JSON_DIR / f"{episode_id}.json"
    if script_path.exists():
        try:
            script_data = json.loads(script_path.read_text(encoding="utf-8"))
        except Exception:
            script_data = {}
    is_math = bool(_detect_episode_family(episode_id, script_data, timeline)["is_math"])

    if is_math:
        return (
            f"Output JS sebelumnya untuk `{episode_id}` belum lolos validasi Math Whiteboard dengan error berikut:\n"
            f"{bullet_errors}\n\n"
            "INSTRUKSI PERBAIKAN WAJIB (T03-T06):\n"
            "1. Perbaiki SEMUA error di atas pada modul JS lengkap.\n"
            "2. Pastikan `0` hardcoded hex (`#[0-9a-fA-F]{3,8}`), gunakan hanya `var(--v-*)` / `color-mix(in srgb, ...)`.\n"
            "3. WAJIB pakai `LK.mathBoard` (sertakan `rightRevealAt` bila split), `LK.mathLines` (`kind` terstruktur), `LK.writeMathLine` untuk tiap baris rumus, `LK.focusMathLine`/`LK.highlightToken`, `LK.penMark`, `LK.mathQuizBoard` (dengan `problemTex`), `LK.mathAnchorBoard` (BUKAN `focalCenter`), dan `LK.buildEndCard`; DILARANG memakai `radialMap`, `workbenchEditorial`, `pipeline3`, `contrastStack`, `contrastDuel`, atau `actors_living_canvas`.\n"
            "4. Pastikan setiap frasa `at(...)` / `span(...)` / `clock.atWord(...)` cocok PERSIS kata per kata dengan `Words:` di timeline (`misses == 0`).\n"
            f"5. Keluarkan ulang KODE JS LENGKAP yang sudah diperbaiki di antara `{JS_START_DELIM}` dan `{JS_END_DELIM}` tanpa markdown fence di dalamnya."
        )

    return (
        f"Output JS sebelumnya untuk `{episode_id}` belum lolos validasi otomatis dengan error berikut:\n"
        f"{bullet_errors}\n\n"
        "INSTRUKSI PERBAIKAN WAJIB:\n"
        "1. Perbaiki SEMUA error di atas pada modul JS lengkap.\n"
        "2. Pastikan `0` hardcoded hex (`#[0-9a-fA-F]{3,8}`), gunakan hanya `var(--v-*)` / `color-mix(in srgb, ...)`.\n"
        "3. WAJIB pakai `window.SkolAceLayoutKit` (`LK.createStage` + minimal 5 builder berbeda dari `focalCenter`, `radialMap`, `pipeline3`, `workbenchEditorial`, `contrastStack`, `contrastDuel`, `quizArena`), tanpa 2 arketipe identik berurutan, wajib `LK.revealItem(...)` untuk progressive reveal, wajib `LK.buildEndCard(...)` di penutup, dan `0` `actors_living_canvas`.\n"
        "4. Pastikan setiap frasa `at(...)` / `span(...)` / `sentenceSpans(...)` / `clock.atWord(...)` cocok PERSIS kata per kata dengan `Words:` di timeline.\n"
        "5. Pastikan ada minimal 8 inline SVG duotone (`svgEl('svg', ...)` dengan `<g data-part=\"...\">` minimal 3-5 per SVG utama), minimal 25 pemanggilan `writeText` / `writeWordSequence`, minimal 20+ aksi `LK.highlightToken`/`LK.swapWord`/`LK.spotlightSvgPart`, ZERO `vocalHighlight` pada kontainer kalimat besar, dan syntax JS 100% valid.\n"
        f"6. Keluarkan ulang KODE JS LENGKAP yang sudah diperbaiki di antara `{JS_START_DELIM}` dan `{JS_END_DELIM}` tanpa markdown fence di dalamnya."
    )


def update_manifest_custom_script(episode_id: str, rel_script_path: str) -> None:
    """Update manifest.json entry for episode_id with custom_script atomically."""
    if not MANIFEST_PATH.exists():
        raise FileNotFoundError(f"manifest.json tidak ditemukan: {MANIFEST_PATH}")
    data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    lessons = data.get("lessons")
    if not isinstance(lessons, list):
        raise ValueError("Format manifest.json tidak valid: 'lessons' bukan list.")

    found = False
    for item in lessons:
        if item.get("episode_id") == episode_id or item.get("subbab_id") == episode_id:
            item["custom_script"] = rel_script_path
            found = True
            break
    if not found:
        raise ValueError(f"Episode '{episode_id}' tidak ditemukan di {MANIFEST_PATH}.")

    tmp_path = MANIFEST_PATH.with_name(f"{MANIFEST_PATH.name}.tmp")
    tmp_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp_path, MANIFEST_PATH)


# ==============================================================================
# WINDOWS CLIPBOARD & CHROME CDP (:9222) HELPERS (Pattern from 01_gen_script.py)
# ==============================================================================
def _set_clipboard(text: str) -> bool:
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
                    raw = text.encode("utf-16-le") + b"\x00\x00"
                    h_mem = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(raw))
                    if h_mem:
                        ptr = kernel32.GlobalLock(h_mem)
                        ctypes.memmove(ptr, raw, len(raw))
                        kernel32.GlobalUnlock(h_mem)
                        user32.SetClipboardData(CF_UNICODETEXT, h_mem)
                        return True
                finally:
                    user32.CloseClipboard()
        except Exception:
            pass
    return False


def _get_clipboard() -> str:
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
                for _ in range(5):
                    if user32.OpenClipboard(None):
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
                        break
                    time.sleep(0.05)
        except Exception:
            pass
    return ""


def _human_click(page: Any, locator: Any) -> None:
    try:
        locator.scroll_into_view_if_needed(timeout=4000)
    except Exception:
        pass
    box_rect = locator.bounding_box()
    if not box_rect:
        locator.click(force=True)
        return
    tx = box_rect["x"] + box_rect["width"] * random.uniform(0.35, 0.65)
    ty = box_rect["y"] + box_rect["height"] * random.uniform(0.35, 0.65)
    page.mouse.move(tx + random.uniform(-25, 25), ty + random.uniform(-18, 18), steps=8)
    time.sleep(0.06)
    page.mouse.move(tx, ty, steps=10)
    time.sleep(random.uniform(0.12, 0.28))
    page.mouse.down()
    time.sleep(0.06)
    page.mouse.up()


def _input_len(input_box: Any) -> int:
    try:
        return int(input_box.evaluate("el => ((el.value !== undefined ? el.value : el.innerText) || '').trim().length") or 0)
    except Exception:
        return 0


def _human_paste_prompt(page: Any, input_box: Any, prompt_text: str) -> None:
    _human_click(page, input_box)
    time.sleep(random.uniform(0.4, 0.8))
    if _input_len(input_box) > 0:
        page.keyboard.press("Control+a")
        time.sleep(0.1)
        page.keyboard.press("Backspace")
        time.sleep(0.2)

    min_len = min(30, max(1, len(prompt_text.strip()) // 2))
    if _set_clipboard(prompt_text):
        page.keyboard.press("Control+v")
        time.sleep(random.uniform(0.8, 1.3))
        if _input_len(input_box) >= min_len:
            print(f"  [Input Prompt] Paste via OS Clipboard ({len(prompt_text):,} chars).")
            time.sleep(0.8)
            return

    try:
        page.evaluate("(text) => navigator.clipboard.writeText(text)", prompt_text)
        time.sleep(0.2)
        page.keyboard.press("Control+v")
        time.sleep(0.9)
        if _input_len(input_box) >= min_len:
            print(f"  [Input Prompt] Paste via Browser Clipboard ({len(prompt_text):,} chars).")
            return
    except Exception:
        pass

    page.keyboard.insert_text(prompt_text)
    time.sleep(1.0)


def _pick_chat_page(browser: Any, chat_url: str | None) -> Any:
    contexts = browser.contexts
    if not contexts:
        raise RuntimeError("Tidak ada browser context aktif di CDP :9222.")
    ctx = contexts[0]
    pages = [p for p in ctx.pages if not p.url.startswith("devtools://")]
    target = chat_url or DEFAULT_GEMINI_URL
    for p in pages:
        if (chat_url and chat_url.rstrip("/") in p.url) or (not chat_url and "gemini.google.com" in p.url):
            p.bring_to_front()
            return p
    page = pages[0] if pages else ctx.new_page()
    page.goto(target, wait_until="domcontentloaded", timeout=30000)
    page.bring_to_front()
    return page


def _open_new_chat(page: Any, chat_url: str | None = None) -> None:
    target = chat_url or DEFAULT_GEMINI_URL
    resp_cnt = page.locator(SELECTORS["response_container"]).count()
    clean_url = page.url.rstrip("/") in ("https://gemini.google.com/app", "https://gemini.google.com")
    if clean_url and resp_cnt == 0:
        return
    clicked = False
    try:
        btn = page.locator(SELECTORS["new_chat_button"]).first
        if btn.is_visible(timeout=2500):
            _human_click(page, btn)
            time.sleep(1.5)
            clicked = True
    except Exception:
        clicked = False
    if not clicked or page.locator(SELECTORS["response_container"]).count() > 0:
        page.goto(target, wait_until="domcontentloaded", timeout=30000)
        time.sleep(1.5)
    page.locator(SELECTORS["chat_input"]).first.wait_for(state="visible", timeout=15000)


def _is_stop_visible(page: Any) -> bool:
    try:
        loc = page.locator(SELECTORS["stop_indicator"])
        for i in range(loc.count()):
            if loc.nth(i).is_visible():
                return True
    except Exception:
        pass
    return False


def _is_final_toolbar_visible(bubble: Any) -> bool:
    for scope in (bubble, bubble.locator("xpath=..")):
        try:
            loc = scope.locator(SELECTORS["response_toolbar"])
            for i in range(loc.count()):
                el = loc.nth(i)
                if not el.is_visible():
                    continue
                in_cb = el.evaluate(
                    "n => Boolean(n.closest('code-block, pre') || (n.getAttribute('aria-label') || '').toLowerCase().includes('copy code'))"
                )
                if not in_cb:
                    return True
        except Exception:
            pass
    return False


def _extract_answer_text(bubble: Any) -> str:
    for sel in (
        "message-content .markdown",
        "model-response-content .markdown",
        ".markdown-main-panel",
        "message-content",
        "model-response-content",
        ".markdown",
    ):
        try:
            loc = bubble.locator(sel)
            cnt = loc.count()
            valid: list[str] = []
            for i in range(cnt):
                el = loc.nth(i)
                in_th = el.evaluate(
                    "n => Boolean(n.closest('model-thoughts, .thought-container, [data-test-id*=\"thought\"]'))"
                )
                if in_th:
                    continue
                txt = el.evaluate(
                    """n => {
                        const c = n.cloneNode(true);
                        c.querySelectorAll('button, mat-icon, .code-block-decoration').forEach(x => x.remove());
                        return (c.innerText || '').trim();
                    }"""
                )
                if txt:
                    valid.append(str(txt).strip())
            if valid:
                for vt in valid:
                    if JS_START_DELIM in vt and JS_END_DELIM in vt:
                        return vt
                return max(valid, key=len)
        except Exception:
            pass

    for cb_sel in ("code-block pre, pre", "code-block"):
        try:
            loc = bubble.locator(cb_sel)
            for i in range(loc.count() - 1, -1, -1):
                el = loc.nth(i)
                in_th = el.evaluate("n => Boolean(n.closest('model-thoughts, .thought-container, [data-test-id*=\"thought\"]'))")
                if not in_th:
                    txt = (el.inner_text() or "").strip()
                    if JS_START_DELIM in txt or "window.SkolAceCustomLessons" in txt:
                        return txt
        except Exception:
            pass

    # Priority 3: Base UI / generic [data-test-id="model-response"] container fallback
    try:
        has_thoughts = bubble.locator("model-thoughts").count() > 0
        if not has_thoughts:
            cleaned = bubble.evaluate(
                """n => {
                    const c = n.cloneNode(true);
                    c.querySelectorAll('[data-test-id="chat-response-action-bar"], [role="toolbar"], model-thoughts, button, mat-icon').forEach(x => x.remove());
                    return (c.innerText || '').trim();
                }"""
            )
            if cleaned:
                return str(cleaned).strip()
            return (bubble.inner_text() or "").strip()
    except Exception:
        pass
    return ""


def _is_thinking_active(bubble: Any) -> bool:
    try:
        loc = bubble.locator(SELECTORS["thinking_indicator"])
        for i in range(loc.count()):
            if loc.nth(i).is_visible():
                return True
    except Exception:
        pass
    try:
        if bubble.locator("model-thoughts").count() > 0 and not _extract_answer_text(bubble):
            return True
    except Exception:
        pass
    try:
        if not _is_final_toolbar_visible(bubble):
            raw_low = (bubble.inner_text() or "").strip().lower()
            if raw_low and len(raw_low) <= 120 and any(
                kw in raw_low for kw in ("thinking", "show thinking", "menalar", "berpikir", "reasoning")
            ):
                return True
    except Exception:
        pass
    return False


def _copy_response_via_toolbar(page: Any, bubble: Any) -> str:
    copy_sel = (
        'button[data-test-id="response-copy-button"], '
        'button[aria-label*="Copy response" i], '
        'button[aria-label*="Salin respons" i], '
        'copy-button button, '
        'button[data-test-id*="copy" i]'
    )
    copy_btn = None
    for scope in (bubble, bubble.locator("xpath=..")):
        try:
            loc = scope.locator(copy_sel)
            for i in range(loc.count()):
                el = loc.nth(i)
                if not el.is_visible():
                    continue
                in_cb = el.evaluate(
                    "n => Boolean(n.closest('code-block, pre') || (n.getAttribute('aria-label') || '').toLowerCase().includes('copy code'))"
                )
                if not in_cb:
                    copy_btn = el
                    break
            if copy_btn is not None:
                break
        except Exception:
            pass
    if copy_btn is None:
        return ""
    sentinel = f"__V9_CLIP_{time.monotonic_ns()}__"
    if not _set_clipboard(sentinel):
        return ""
    try:
        _human_click(page, copy_btn)
    except Exception:
        try:
            copy_btn.click(timeout=2000)
        except Exception:
            return ""
    deadline = time.monotonic() + 2.0
    while time.monotonic() < deadline:
        copied = _get_clipboard()
        if copied and copied != sentinel:
            return copied.strip()
        time.sleep(0.1)
    return ""


def wait_for_response(page: Any, prev_count: int, label: str = "") -> str:
    """Wait reliably through Gemini Thinking + Streaming until final toolbar & stability."""
    resp_loc = page.locator(SELECTORS["response_container"])
    start_wait = time.monotonic()
    saw_activity = False
    while time.monotonic() - start_wait < GEN_START_TIMEOUT_SEC:
        if resp_loc.count() > prev_count:
            bubble = resp_loc.last
            raw_inner = ""
            try:
                raw_inner = (bubble.inner_text() or "").strip()
            except Exception:
                pass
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
    if not saw_activity:
        raise TimeoutError(f"[{label}] Respons baru tidak muncul dalam {GEN_START_TIMEOUT_SEC:.0f}s.")

    bubble = resp_loc.last
    print(f"  [CDP] {label}: turn respons aktif, menunggu Thinking & Streaming...")
    stream_start = time.monotonic()
    last_growth = stream_start
    last_log = stream_start
    last_len = -1
    stable_since: float | None = None
    latest_text = ""

    while time.monotonic() - stream_start < RESPONSE_TIMEOUT_SEC:
        stop_vis = _is_stop_visible(page)
        think_act = _is_thinking_active(bubble)
        tb_vis = _is_final_toolbar_visible(bubble)
        latest_text = _extract_answer_text(bubble)
        curr_len = len(latest_text)
        now = time.monotonic()
        if curr_len != last_len:
            last_len = curr_len
            last_growth = now
            stable_since = None

        if now - last_log >= 10.0:
            last_log = now
            elapsed = int(now - stream_start)
            print(f"  [CDP] {label}: {curr_len:,} chars (thinking={think_act}, stop={stop_vis}, toolbar={tb_vis}, {elapsed}s)")

        if stop_vis or think_act or not tb_vis:
            stable_since = None
            in_think = think_act or (stop_vis and curr_len < 120)
            if not in_think and now - last_growth > STREAM_STALL_TIMEOUT_SEC and curr_len >= 120:
                raise TimeoutError(f"[{label}] Streaming macet > {STREAM_STALL_TIMEOUT_SEC:.0f}s.")
        else:
            if curr_len > 0:
                if stable_since is None:
                    stable_since = now
                elif now - stable_since >= STABLE_TEXT_WINDOW_SEC:
                    print(f"  [CDP] {label}: selesai ({curr_len:,} chars).")
                    break
        time.sleep(POLL_INTERVAL_SEC)
    else:
        raise TimeoutError(f"[{label}] Timeout ({RESPONSE_TIMEOUT_SEC:.0f}s) menunggu respons.")

    dom_text = _extract_answer_text(bubble) or latest_text
    copied = _copy_response_via_toolbar(page, bubble)
    if copied and (JS_START_DELIM in copied or JS_START_DELIM not in dom_text):
        return copied
    return dom_text


def _send_prompt_and_wait(page: Any, prompt_text: str, label: str) -> str:
    resp_loc = page.locator(SELECTORS["response_container"])
    prev_count = resp_loc.count()
    input_box = page.locator(SELECTORS["chat_input"]).first
    input_box.wait_for(state="visible", timeout=15000)
    _human_paste_prompt(page, input_box, prompt_text)

    send_btn = page.locator(SELECTORS["send_button"]).first
    sent = False
    try:
        if send_btn.is_visible(timeout=2000) and send_btn.is_enabled():
            _human_click(page, send_btn)
            sent = True
    except Exception:
        sent = False
    if not sent:
        input_box.press("Enter")
    time.sleep(0.5)
    return wait_for_response(page, prev_count=prev_count, label=label)


def run_playwright_smoke_test(
    episode_id: str,
    *,
    port: int = 8080,
    sample_times: tuple[float, ...] = (10.0, 90.0, 180.0, 270.0, 340.0),
) -> tuple[bool, list[str], dict[str, Any]]:
    """Verify runtime rendering of ?lesson=<episode_id> in Playwright:
    0 uncaught pageerror, 0 console.error, and stage transitions with visible
    elements across at least 5 timestamps.
    """
    errors: list[str] = []
    stats: dict[str, Any] = {"stages_seen": [], "samples": []}

    try:
        from playwright.sync_api import sync_playwright
    except Exception as exc:
        return False, [f"Playwright tidak tersedia: {exc}"], stats

    import functools
    import http.server
    import socket
    import threading

    def _is_port_open(p: int) -> bool:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.6)
            return s.connect_ex(("127.0.0.1", p)) == 0

    srv = None
    srv_thread = None
    target_port = port
    if not _is_port_open(target_port):
        handler = functools.partial(
            http.server.SimpleHTTPRequestHandler,
            directory=str(WEB_PLAYER_DIR),
        )
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        target_port = srv.server_address[1]
        srv_thread = threading.Thread(target=srv.serve_forever, daemon=True)
        srv_thread.start()

    url = f"http://localhost:{target_port}/?lesson={episode_id}"
    page_errors: list[str] = []
    console_errors: list[str] = []

    try:
        with sync_playwright() as pw:
            browser = None
            for launch_kw in ({}, {"channel": "chrome"}, {"channel": "msedge"}):
                try:
                    browser = pw.chromium.launch(**launch_kw)
                    break
                except Exception:
                    continue
            if browser is None:
                return False, ["Gagal meluncurkan browser Playwright (chromium/chrome/msedge)."], stats

            page = browser.new_page(viewport={"width": 1280, "height": 860})
            page.on("pageerror", lambda err: page_errors.append(str(err)))
            page.on(
                "console",
                lambda msg: console_errors.append(msg.text) if msg.type == "error" else None,
            )

            page.goto(url, timeout=15000, wait_until="domcontentloaded")
            page.wait_for_timeout(1400)

            track_info = page.evaluate(
                """() => {
                    const readout = document.getElementById("time-readout")?.textContent || "";
                    const parts = readout.split("/").map(s => s.trim());
                    let totalSec = 0;
                    if (parts.length === 2 && parts[1].includes(":")) {
                        const [m, s] = parts[1].split(":").map(Number);
                        if (Number.isFinite(m) && Number.isFinite(s)) totalSec = m * 60 + s;
                    }
                    const track = document.getElementById("timeline-track");
                    const rect = track ? track.getBoundingClientRect() : null;
                    return { totalSec, rect };
                }"""
            )
            total_sec = float(track_info.get("totalSec") or 0)
            rect = track_info.get("rect")
            if total_sec <= 0 or not rect or rect.get("width", 0) <= 0:
                errors.append(f"Timeline player tidak siap (totalSec={total_sec}, rect={rect}).")
            else:
                stages_seen: set[str] = set()
                for t_req in sample_times:
                    t_clamped = min(float(t_req), max(1.0, total_sec - 1.0))
                    frac = max(0.005, min(0.995, t_clamped / total_sec))
                    page.mouse.click(
                        rect["x"] + rect["width"] * frac,
                        rect["y"] + rect["height"] / 2.0,
                    )
                    page.wait_for_timeout(350)
                    snap = page.evaluate(
                        """() => {
                            const visStages = Array.from(document.querySelectorAll(".ly-stage")).filter(el => {
                                const st = getComputedStyle(el);
                                const r = el.getBoundingClientRect();
                                return parseFloat(st.opacity) > 0.05 && st.visibility !== "hidden" && r.height > 10;
                            }).map(el => el.getAttribute("data-stage-id") || el.className);
                            const activeChildren = Array.from(document.querySelectorAll("#active-zone > *, #lesson-svg > *")).filter(el => {
                                const st = getComputedStyle(el);
                                return parseFloat(st.opacity) > 0.05 && st.visibility !== "hidden";
                            }).length;
                            const vs = document.getElementById("virtual-stage");
                            const vsR = vs ? vs.getBoundingClientRect() : null;
                            const scale = vs && vs.offsetWidth && vsR && vsR.width ? vsR.width / vs.offsetWidth : 1;
                            let maxMathBottom = 0;
                            const overflowEls = [];
                            if (vsR) {
                                document.querySelectorAll(".ly-stage.ly-math-board").forEach(board => {
                                    const bst = getComputedStyle(board);
                                    if (parseFloat(bst.opacity) <= 0.05 || bst.visibility === "hidden") return;
                                    board.querySelectorAll(".ly-math-line, .ly-math-row, .ly-math-zone, .ly-math-anchor-bar, .ly-math-problem, .ly-math-formula-tint").forEach(el => {
                                        const st = getComputedStyle(el);
                                        const r = el.getBoundingClientRect();
                                        if (parseFloat(st.opacity) > 0.05 && st.visibility !== "hidden" && r.height > 2) {
                                            const vb = (r.bottom - vsR.top) / scale;
                                            if (vb > maxMathBottom) maxMathBottom = vb;
                                            if (vb > 568) {
                                                overflowEls.push({ cls: el.className, bottom: Math.round(vb * 10) / 10 });
                                            }
                                        }
                                    });
                                });
                            }
                            const penNibCount = document.querySelectorAll(".ly-pen-nib").length;
                            const dualLinkPathCount = document.querySelectorAll("svg.ly-pen-mark-layer path").length;
                            const leakHits = [];
                            document.querySelectorAll(".ly-stage, .quiz-overlay").forEach(el => {
                                const st = getComputedStyle(el);
                                if (parseFloat(st.opacity) <= 0.05 || st.visibility === "hidden") return;
                                const txt = el.innerText || "";
                                const m = txt.match(/(?:<strong|\\$|\\\\frac|\\\\text\\{|\\\\;)/);
                                if (m) leakHits.push(m[0]);
                            });
                            return {
                                readout: document.getElementById("time-readout")?.textContent || "",
                                visStages,
                                activeChildren,
                                maxMathBottom: Math.round(maxMathBottom * 10) / 10,
                                overflowEls,
                                penNibCount,
                                dualLinkPathCount,
                                leakHits
                            };
                        }"""
                    )
                    stats["samples"].append({"t": t_req, **snap})
                    for sid in snap["visStages"]:
                        stages_seen.add(sid)
                    if not snap["visStages"] and snap["activeChildren"] == 0:
                        errors.append(
                            f"Tidak ada stage/elemen terlihat pada t={t_req}s (readout={snap['readout']})."
                        )
                    if episode_id.lower().startswith(("pk-", "pm-")):
                        if snap.get("overflowEls"):
                            errors.append(
                                f"Ceiling Check FAIL pada t={t_req}s: elemen melewati y=568px ({snap['overflowEls'][0]})."
                            )
                        if snap.get("penNibCount", 0) > 0:
                            errors.append(
                                f"Zero-Gimmick FAIL pada t={t_req}s: ditemukan {snap['penNibCount']} .ly-pen-nib."
                            )
                        if snap.get("dualLinkPathCount", 0) > 0:
                            errors.append(
                                f"Zero-Gimmick FAIL pada t={t_req}s: ditemukan {snap['dualLinkPathCount']} garis dualLink SVG."
                            )
                        if snap.get("leakHits"):
                            errors.append(
                                f"Zero-Leak FAIL pada t={t_req}s: format bocor di innerText ({snap['leakHits'][0]})."
                            )
                stats["stages_seen"] = sorted(stages_seen)
                if len(stages_seen) < 2 and any(s["visStages"] for s in stats["samples"]):
                    errors.append(
                        f"Stage stuck/tidak berpindah lintas waktu (hanya terlihat: {sorted(stages_seen)})."
                    )

            browser.close()
    except Exception as exc:
        errors.append(f"Exception smoke test Playwright: {exc}")
    finally:
        if srv is not None:
            srv.shutdown()
            srv.server_close()

    if page_errors:
        errors.append(f"Uncaught pageerror ({len(page_errors)}): {page_errors[0]}")
    if console_errors:
        errors.append(f"Console error ({len(console_errors)}): {console_errors[0]}")

    stats["page_errors"] = len(page_errors)
    stats["console_errors"] = len(console_errors)
    return len(errors) == 0, errors, stats


def run_cdp_generation(args: argparse.Namespace) -> int:
    """Connect to Chrome CDP :9222, generate V9 JS, snap timestamps, validate & auto-repair."""
    from playwright.sync_api import sync_playwright

    episode_id = args.episode.strip()
    timeline_path = LESSONS_DIR / episode_id / "timeline.json"
    timeline = json.loads(timeline_path.read_text(encoding="utf-8"))
    prompt = build_v9_prompt(episode_id)

    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    prompt_log = LOGS_DIR / f"v9_scene_prompt_{episode_id}.txt"
    prompt_log.write_text(prompt, encoding="utf-8")

    cdp_url = args.cdp_url or os.getenv("CDP_URL", DEFAULT_CDP_URL)
    chat_url = args.chat_url or os.getenv("LLM_CHAT_URL") or None

    print(f"[CDP] Menghubungkan ke {cdp_url} untuk episode '{episode_id}'...")
    with sync_playwright() as pw:
        browser = pw.chromium.connect_over_cdp(cdp_url)
        page = _pick_chat_page(browser, chat_url)
        _open_new_chat(page, chat_url=chat_url)

        if not args.no_model_switch:
            try:
                from scripts import _01_model_helper  # noqa: F401
            except Exception:
                pass
            # Optional light model switch using scripts/01_gen_script.py helper if available
            try:
                import importlib.util

                spec = importlib.util.spec_from_file_location("gen01", PROJECT_ROOT / "scripts" / "01_gen_script.py")
                if spec and spec.loader:
                    mod = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(mod)
                    mod.ensure_model_active(page, target_model=args.model)
            except Exception as exc:
                print(f"  [Model Switch Warning] Melanjutkan dengan model aktif di tab ({exc})")

        final_js = ""
        last_errors: list[str] = []
        last_metrics: dict[str, Any] = {}

        for attempt in range(MAX_REPAIR_RETRIES + 1):
            active_prompt = prompt if attempt == 0 else build_repair_prompt(episode_id, last_errors, timeline)
            label = episode_id if attempt == 0 else f"{episode_id}#repair{attempt}"
            raw_resp = _send_prompt_and_wait(page, active_prompt, label=label)

            raw_log = LOGS_DIR / f"v9_scene_raw_{episode_id}_attempt{attempt}.txt"
            raw_log.write_text(raw_resp, encoding="utf-8")

            extracted_js = extract_js_from_response(raw_resp)
            snapped_js, snap_stats = audit_and_snap_sync_calls(extracted_js, timeline, snap=True)
            print(
                f"  [Sync Snap] attempt={attempt}: calls={snap_stats['total_calls']} "
                f"exact={snap_stats['exact_hits']} snapped={snap_stats['snapped_count']} "
                f"misses={snap_stats['misses_count']}"
            )
            ok, errs, metrics = validate_generated_js(snapped_js, episode_id, timeline)
            final_js = snapped_js
            last_errors = errs
            last_metrics = metrics
            if ok:
                break
            print(f"  [Validation Fail attempt={attempt}] " + " | ".join(errs))

        if last_errors:
            print("[ERROR] Validasi akhir masih gagal setelah auto-repair:")
            for e in last_errors:
                print(f"  - {e}")
            fail_path = LOGS_DIR / f"v9_scene_failed_{episode_id}.js"
            fail_path.write_text(final_js, encoding="utf-8")
            print(f"  Draft disimpan untuk inspeksi: {fail_path}")
            return 1

    CUSTOM_LESSONS_DIR.mkdir(parents=True, exist_ok=True)
    out_js = CUSTOM_LESSONS_DIR / f"{episode_id}.js"
    out_js.write_bytes(final_js.replace("\r", "").encode("utf-8"))
    rel_script = f"js/custom_lessons/{episode_id}.js"
    update_manifest_custom_script(episode_id, rel_script)

    sync_m = last_metrics.get("sync") or {}
    print(
        f"[OK] Tersimpan: {out_js} | manifest updated ({rel_script})\n"
        f"     exactHits={sync_m.get('exact_hits')}/{sync_m.get('total_calls')} "
        f"misses={sync_m.get('misses_count')} | LK={len(last_metrics.get('lk_distinct_archetypes', []))} "
        f"({'>'.join(last_metrics.get('lk_archetype_sequence', []))}) | "
        f"SVGs={last_metrics.get('svg_count')} (parts={last_metrics.get('data_part_count')}) | "
        f"hlActions={last_metrics.get('hl_action_count')} | "
        f"writeCalls={last_metrics.get('total_write_calls')} | hex={last_metrics.get('hex_count')}"
    )

    smoke_ok, smoke_errs, smoke_stats = run_playwright_smoke_test(episode_id)
    print(
        f"[SMOKE {'PASS' if smoke_ok else 'FAIL'}] {episode_id} | "
        f"pageerror={smoke_stats.get('page_errors', '?')} | "
        f"console.error={smoke_stats.get('console_errors', '?')} | "
        f"stages={','.join(smoke_stats.get('stages_seen', []))}"
    )
    if not smoke_ok:
        for se in smoke_errs:
            print(f"  - {se}")
        return 1
    return 0


def run_dry_run(args: argparse.Namespace) -> int:
    episode_id = args.episode.strip()
    prompt = build_v9_prompt(episode_id)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    out_prompt = LOGS_DIR / f"v9_scene_prompt_{episode_id}.txt"
    out_prompt.write_text(prompt, encoding="utf-8")
    print(f"[DRY-RUN OK] Prompt ({len(prompt):,} chars) disimpan ke: {out_prompt}")
    return 0


def run_validate_only(
    episode_id: str, *, apply_snap: bool = False, run_smoke: bool = False
) -> int:
    js_path = CUSTOM_LESSONS_DIR / f"{episode_id}.js"
    timeline_path = LESSONS_DIR / episode_id / "timeline.json"
    if not js_path.exists():
        print(f"[FAIL] File tidak ditemukan: {js_path}")
        return 1
    if not timeline_path.exists():
        print(f"[FAIL] Timeline tidak ditemukan: {timeline_path}")
        return 1

    timeline = json.loads(timeline_path.read_text(encoding="utf-8"))
    js_code = js_path.read_text(encoding="utf-8")
    if apply_snap:
        js_code, snap_stats = audit_and_snap_sync_calls(js_code, timeline, snap=True)
        if snap_stats["snapped_count"] > 0:
            js_path.write_text(js_code, encoding="utf-8")
            print(f"[SNAP] Memperbarui {snap_stats['snapped_count']} panggilan kata di {js_path}")

    ok, errs, metrics = validate_generated_js(js_code, episode_id, timeline)
    sync_m = metrics["sync"]
    print(
        f"[VALIDATE {'PASS' if ok else 'FAIL'}] {episode_id} | "
        f"exactHits={sync_m['exact_hits']}/{sync_m['total_calls']} misses={sync_m['misses_count']} | "
        f"LK={len(metrics['lk_distinct_archetypes'])} seq={'>'.join(metrics['lk_archetype_sequence'])} | "
        f"SVGs={metrics['svg_count']} (parts={metrics['data_part_count']}) | "
        f"hlActions={metrics['hl_action_count']} | writeText={metrics['write_text_count']} | "
        f"writeWordSeq={metrics['write_word_sequence_count']} | hex={metrics['hex_count']}"
    )
    for e in errs:
        print(f"  - {e}")
    if ok and run_smoke:
        smoke_ok, smoke_errs, smoke_stats = run_playwright_smoke_test(episode_id)
        print(
            f"[SMOKE {'PASS' if smoke_ok else 'FAIL'}] {episode_id} | "
            f"pageerror={smoke_stats.get('page_errors', '?')} | "
            f"console.error={smoke_stats.get('console_errors', '?')} | "
            f"stages={','.join(smoke_stats.get('stages_seen', []))}"
        )
        for se in smoke_errs:
            print(f"  - {se}")
        return 0 if smoke_ok else 1
    return 0 if ok else 1


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(line_buffering=True)
        except Exception:
            pass
    parser = argparse.ArgumentParser(
        description="Generic V9 Choreography Generator via Chrome CDP (:9222)"
    )
    parser.add_argument("--episode", type=str, default=None, help="Episode ID target (mis. ep-01)")
    parser.add_argument("--run-cdp", action="store_true", help="Jalankan generasi live via Chrome CDP :9222")
    parser.add_argument("--dry-run", action="store_true", help="Simpan prompt ke output/logs/ tanpa membuka Chrome")
    parser.add_argument(
        "--validate-only",
        nargs="?",
        const="__USE_EPISODE__",
        default=None,
        help="Validasi statis & audit atWord/wordSpan pada file .js yang sudah ada (opsional: berikan episode_id)",
    )
    parser.add_argument("--snap", action="store_true", help="Otomatis snap phrase di --validate-only bila perlu")
    parser.add_argument("--smoke", action="store_true", help="Jalankan juga smoke test Playwright pada --validate-only")
    parser.add_argument("--cdp-url", type=str, default=None, help=f"URL Chrome CDP (default {DEFAULT_CDP_URL})")
    parser.add_argument("--chat-url", type=str, default=None, help="URL tab chat Gemini")
    parser.add_argument("--model", type=str, default=DEFAULT_TARGET_MODEL, help="Target model Gemini UI")
    parser.add_argument("--no-model-switch", action="store_true", help="Jangan ubah model yang sudah aktif di tab")

    args = parser.parse_args()

    if args.validate_only is not None:
        ep = args.episode if args.validate_only == "__USE_EPISODE__" else args.validate_only
        if not ep:
            parser.error("--validate-only membutuhkan episode_id atau --episode <id>")
        return run_validate_only(ep.strip(), apply_snap=args.snap, run_smoke=args.smoke)

    if not args.episode:
        parser.error("--episode <id> wajib diisi untuk --dry-run atau --run-cdp")

    if args.dry_run:
        return run_dry_run(args)
    if args.run_cdp:
        return run_cdp_generation(args)

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
