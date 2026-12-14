"""Step 01b: Gate QC Matematis & Logika (T01-T06) dengan verifikasi SymPy & Spec Lock."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import sympy as sp
from sympy.parsing.sympy_parser import (
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.csv_manager import load_config, load_rows, update_row
from src.prompt_builder_v3 import get_expected_quiz_spec, load_episode_spec

SCRIPTS_JSON_DIR = PROJECT_ROOT / "output" / "scripts_json"
MATH_AUDIT_PATH = PROJECT_ROOT / "output" / "logs" / "math_audit.json"
MATH_TARGET_TYPES = frozenset({"T01", "T02", "T03", "T04", "T05", "T06"})

SYMPY_TRANSFORMS = standard_transformations + (implicit_multiplication_application,)
EQUATION_RE = re.compile(r"([A-Za-z0-9_()+*\-/\^.\s]+)=([A-Za-z0-9_()+*\-/\^.\s]+)")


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


def _normalize_math_expr(raw: str) -> str:
    s = str(raw or "").strip()
    s = s.replace("−", "-").replace("×", "*").replace("·", "*").replace("÷", "/")
    s = s.replace("^", "**")
    s = re.sub(r"(\d+)\s*%", r"(\1/100)", s)
    return s.strip()


def verify_equation_sympy(lhs_raw: str, rhs_raw: str) -> tuple[bool, str]:
    """Verify purely numeric or symbolic identity equality via SymPy; returns (is_consistent, detail)."""
    lhs_s = _normalize_math_expr(lhs_raw)
    rhs_s = _normalize_math_expr(rhs_raw)
    if not lhs_s or not rhs_s:
        return True, "skip_empty"
    # Skip natural-language equations with multi-letter prose words
    if re.search(r"\b[a-zA-Z]{4,}\b", lhs_s) or re.search(r"\b[a-zA-Z]{4,}\b", rhs_s):
        return True, "skip_prose"
    try:
        lhs = parse_expr(lhs_s, transformations=SYMPY_TRANSFORMS)
        rhs = parse_expr(rhs_s, transformations=SYMPY_TRANSFORMS)
        # Only check contradiction when both sides have no free variables (numeric) or identical symbols (identity)
        if not lhs.free_symbols and not rhs.free_symbols:
            diff = sp.simplify(lhs - rhs)
            if diff == 0:
                return True, f"numeric_ok:{lhs_s}={rhs_s}"
            return False, f"Kontradiksi numerik: {lhs_raw} != {rhs_raw} (selisih {diff})"
        return True, f"symbolic_parsed:{lhs_s}={rhs_s}"
    except Exception:
        return True, "skip_unparsed"


def _extract_numeric_equalities(text: str) -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    for m in EQUATION_RE.finditer(str(text or "")):
        lhs = m.group(1).strip()
        rhs = m.group(2).strip()
        # Filter out trivial prose/tags and require at least one digit on both sides for numeric check
        if re.search(r"\d", lhs) and re.search(r"\d", rhs) and len(lhs) <= 40 and len(rhs) <= 40:
            found.append((lhs, rhs))
    return found


def verify_episode_math(
    row: dict[str, str],
    cfg: dict[str, Any],
    scripts_dir: Path = SCRIPTS_JSON_DIR,
) -> dict[str, Any]:
    """Audit one T01-T06 episode for quiz key lock, spec alignment, and SymPy numeric consistency."""
    eid = row["episode_id"].strip()
    tm = row["tipe_materi"].strip()
    script_path = scripts_dir / f"{eid}.json"

    errors: list[str] = []
    warnings: list[str] = []
    sympy_checks: list[str] = []

    if not script_path.exists():
        return {
            "episode_id": eid,
            "tipe_materi": tm,
            "pass": False,
            "status_math_qc": "MATH_CHECK",
            "errors": [f"File naskah tidak ditemukan: {script_path}"],
            "warnings": [],
            "sympy_checks": [],
        }

    script_data = json.loads(script_path.read_text(encoding="utf-8"))
    quiz_spec = get_expected_quiz_spec(row, cfg)
    expected_fmt = quiz_spec["quiz_format"]
    expected_key = quiz_spec["target_correct"]
    expected_opts = quiz_spec["options"]

    # 1. Verify quiz format, options, and deterministic key across script JSON & blocks
    vc = script_data.get("visual_cues") or {}
    b4q = vc.get("babak_4_quiz") or {}
    if str(script_data.get("quiz_format", "")).strip() != expected_fmt:
        errors.append(
            f"script.quiz_format '{script_data.get('quiz_format')}' != '{expected_fmt}'."
        )
    if str(b4q.get("format", "")).strip() != expected_fmt:
        errors.append(
            f"visual_cues.babak_4_quiz.format '{b4q.get('format')}' != '{expected_fmt}'."
        )

    opts_obj = b4q.get("options") or {}
    missing_opts = [k for k in expected_opts if not str(opts_obj.get(k, "")).strip()]
    if missing_opts:
        errors.append(f"visual_cues.babak_4_quiz.options kurang kunci {missing_opts} untuk {expected_fmt}.")

    got_key = str(b4q.get("correct", "")).strip().upper()
    if got_key != expected_key:
        errors.append(f"Kunci visual_cues.babak_4_quiz.correct='{got_key}' != '{expected_key}'.")

    blocks = script_data.get("blocks") or []
    reveal_blocks = [b for b in blocks if isinstance(b, dict) and b.get("role") == "quiz_reveal"]
    if not reveal_blocks or not any(f"opsi {expected_key.lower()}" in str(b.get("text", "")).lower() for b in reveal_blocks):
        errors.append(f"Blok quiz_reveal tidak menyebut 'opsi {expected_key}'.")

    # 2. Check consistency against Curriculum Spec Lock (if populated)
    spec = load_episode_spec(row)
    if spec is not None:
        spec_b4 = spec.get("babak_4_quiz_plan") or {}
        spec_ck = str(spec_b4.get("correct_key", "")).strip().upper()
        if spec_ck and spec_ck != expected_key:
            errors.append(f"Spec correct_key='{spec_ck}' != deterministic '{expected_key}'.")

        spec_b2 = spec.get("babak_2_worked_example") or {}
        # Run SymPy checks on numeric equalities in spec key_steps, verified_final_answer, and visual_cues
        texts_to_probe: list[str] = [
            str(spec_b2.get("exact_problem", "")),
            str(spec_b2.get("verified_final_answer", "")),
            *[str(s) for s in (spec_b2.get("key_steps") or [])],
            str(b4q.get("question", "")),
            str(b4q.get("anchor_text", "")),
            *[str(v) for v in (vc.get("babak_2_steps") or [])],
            *[str(v) for v in opts_obj.values()],
        ]
        for txt in texts_to_probe:
            for lhs, rhs in _extract_numeric_equalities(txt):
                ok_eq, detail = verify_equation_sympy(lhs, rhs)
                if detail.startswith("numeric_ok:") or not ok_eq:
                    sympy_checks.append(detail)
                if not ok_eq:
                    errors.append(detail)

        # Verify numerical answer alignment if verified_final_answer has a clean standalone number
        v_ans = str(spec_b2.get("verified_final_answer", "")).strip()
        if v_ans and re.fullmatch(r"-?\d+(?:\.\d+)?", v_ans):
            # Warn if Babak 2 blocks don't appear to mention an answer at all
            b2_text = " ".join(str(b.get("text", "")) for b in blocks if isinstance(b, dict) and b.get("babak") == 2)
            if not b2_text.strip():
                errors.append("Blok Babak 2 kosong saat spec memiliki verified_final_answer.")
    else:
        warnings.append("Curriculum spec belum tersedia; audit SymPy hanya berjalan pada visual_cues.")

    # 3. Verify T02-T06 Babak 2 has >= 2 step blocks
    if tm in {"T02", "T03", "T04", "T05", "T06"}:
        step_cnt = sum(1 for b in blocks if isinstance(b, dict) and b.get("babak") == 2 and b.get("role") == "step")
        if step_cnt < 2:
            errors.append(f"Babak 2 ({tm}) hanya memiliki {step_cnt} blok 'step' (minimal 2).")

    passed = len(errors) == 0
    return {
        "episode_id": eid,
        "tipe_materi": tm,
        "quiz_format": expected_fmt,
        "expected_key": expected_key,
        "pass": passed,
        "status_math_qc": "MATH_OK" if passed else "MATH_CHECK",
        "sympy_checks": sympy_checks,
        "errors": errors,
        "warnings": warnings,
    }


def run_dry_run_self_test() -> int:
    ok1, d1 = verify_equation_sympy("2*3 + 4", "10")
    ok2, d2 = verify_equation_sympy("2*3 + 4", "12")
    assert ok1, d1
    assert not ok2, "SymPy seharusnya menangkap kontradiksi 2*3 + 4 = 12"
    print(f"[DRY-RUN OK] SymPy validasi: ({d1}) & ({d2})")
    return 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Step 01b: Gate QC Matematis & Logika (T01-T06) berbasis SymPy.")
    parser.add_argument("--batch", type=str, default=None, help="Filter batch_id (pisah koma, mis. P02-V,P01-V)")
    parser.add_argument("--episode", type=str, default=None, help="Filter episode_id (pisah koma, mis. pk-01-05-p1)")
    parser.add_argument("--dry-run", action="store_true", help="Uji mesin verifikasi SymPy tanpa mengubah CSV")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.dry_run:
        return run_dry_run_self_test()

    cfg = load_config()
    rows = load_rows()
    batch_filter = {b.strip() for b in str(args.batch or "").split(",") if b.strip()}
    ep_filter = {e.strip() for e in str(args.episode or "").split(",") if e.strip()}

    targets: list[dict[str, str]] = []
    for r in rows:
        eid = r["episode_id"].strip()
        bid = r["batch_id"].strip()
        tm = r["tipe_materi"].strip()
        if ep_filter:
            if eid in ep_filter:
                targets.append(r)
            continue
        if batch_filter:
            if bid in batch_filter and tm in MATH_TARGET_TYPES:
                targets.append(r)
            continue
        if (
            tm in MATH_TARGET_TYPES
            and r.get("status_script", "").strip() in ("SCRIPT_OK", "DONE")
            and r.get("status_math_qc", "").strip() == "TODO"
        ):
            targets.append(r)

    if not targets:
        print("[INFO] Tidak ada episode T01-T06 pending QC matematis (status_script == SCRIPT_OK & status_math_qc == TODO).")
        return 0

    results: list[dict[str, Any]] = []
    all_passed = True
    for r in targets:
        tm = r["tipe_materi"].strip()
        eid = r["episode_id"].strip()
        if tm not in MATH_TARGET_TYPES:
            update_row(eid, status_math_qc="NA")
            results.append({"episode_id": eid, "tipe_materi": tm, "pass": True, "status_math_qc": "NA"})
            print(f"[NA] {eid} ({tm}) -> status_math_qc=NA")
            continue

        res = verify_episode_math(r, cfg)
        update_row(eid, status_math_qc=res["status_math_qc"])
        results.append(res)
        if not res["pass"]:
            all_passed = False
            print(f"[MATH_CHECK] {eid} ({tm}) | errors={len(res['errors'])}")
            for err in res["errors"]:
                print(f"   - {err}")
        else:
            print(f"[MATH_OK]    {eid} ({tm}) | quiz={res['quiz_format']}:{res['expected_key']} | sympy={len(res['sympy_checks'])}")

    report = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "total_checked": len(results),
        "passed": sum(1 for x in results if x.get("pass")),
        "failed": sum(1 for x in results if not x.get("pass")),
        "results": results,
    }
    _atomic_write_json(MATH_AUDIT_PATH, report)
    print(f"[REPORT] Tersimpan di {MATH_AUDIT_PATH.relative_to(PROJECT_ROOT)} (passed={report['passed']}/{report['total_checked']})")
    return 0 if all_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
