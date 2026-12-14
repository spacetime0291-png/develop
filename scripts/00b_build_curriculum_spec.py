"""Step 00b: Curriculum Spec Lock (curriculum_specs/) generator, anti-fatigue prompt exporter, strict validator, & Markdown renderer."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import random
import re
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.csv_manager import load_config, load_rows
from src.prompt_builder_v3 import get_expected_quiz_spec

SPECS_DIR = PROJECT_ROOT / "curriculum_specs"
PROMPTS_DIR = SPECS_DIR / "prompts"
PILOT_BATCH_IDS = frozenset({"P01-V", "P02-V", "P03-S", "P04-SLBE", "P05-S"})
SUBTES_ORDER = ("PU", "PPU", "PBM", "PK", "LBI", "LBE", "PM")
MAX_EPISODES_PER_PROMPT = 4

REQUIRED_EPISODE_SPEC_KEYS = (
    "episode_id",
    "subbab_id",
    "bab_code",
    "part_number",
    "total_parts",
    "judul_episode",
    "tipe_materi",
    "depth_tier",
    "teaching_mode",
    "companion_sheet",
    "spec_status",
    "learning_goal",
    "babak_1_intuition",
    "core_concepts_must_cover",
    "concept_coverage_map",
    "babak_2_worked_example",
    "babak_3_contrast_lab",
    "babak_4_quiz_plan",
    "visual_components_plan",
    "companion_reference_table",
)

FORBIDDEN_PLACEHOLDER_PATTERNS = (
    "draf:",
    "analogi intuitif sehari-hari",
    "peserta sering melewatkan syarat batas",
    "terjebak makna permukaan",
    "isi ringkas",
    "placeholder",
    "todo",
)


def _atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_name(f"{path.name}.tmp")
    try:
        with tmp_path.open("w", encoding="utf-8", newline="\n") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, path)
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise


def _atomic_write_json(path: Path, data: Any) -> None:
    _atomic_write_text(path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def derive_bab_code(subbab_id: str) -> str:
    """Extract 2-segment bab_code from subbab_id (e.g. pk-01-05 -> pk-01)."""
    parts = subbab_id.strip().split("-")
    if len(parts) >= 2:
        return f"{parts[0]}-{parts[1]}"
    return subbab_id.strip()


def _split_all_concepts(cakupan_konsep: str) -> list[str]:
    """Extract 100% of cakupan_konsep items (2-6 points, never truncating syllabus points)."""
    items = [p.strip() for p in re.split(r"[;|]+", cakupan_konsep) if p.strip()]
    if len(items) == 1:
        items.append(f"Penerapan soal UTBK pada {items[0]}")
    return items[:6]


def build_skeleton_entry(row: dict[str, str], cfg: dict[str, Any]) -> dict[str, Any]:
    """Create clean empty-template DRAFT Curriculum Spec entry for one episode row (no fake prose placeholders)."""
    episode_id = row["episode_id"].strip()
    subbab_id = row["subbab_id"].strip()
    bab_code = derive_bab_code(subbab_id)
    part_number = int(row.get("part_number", 1) or 1)
    total_parts = int(row.get("total_parts", 1) or 1)
    judul_episode = row["judul_episode"].strip()
    tipe_materi = row["tipe_materi"].strip()
    depth_tier = row.get("depth_tier", "STANDAR").strip().upper()
    teaching_mode = row.get("teaching_mode", "POLA_A_DEEP_DIVE").strip().upper()
    companion_sheet = row.get("companion_sheet", "NONE").strip().upper()
    cakupan = row["cakupan_konsep"].strip()

    quiz_spec = get_expected_quiz_spec(row, cfg)
    concepts = _split_all_concepts(cakupan)

    std_opts_cfg = cfg.get("standard_quiz_options", {}).get(quiz_spec["quiz_format"], {}).get("screen_options", {})
    default_exact_opts = (
        [f"{k}. {std_opts_cfg[k]}" for k in quiz_spec["options"] if k in std_opts_cfg]
        if quiz_spec["quiz_format"] in ("PQ_4OPT", "DS_5OPT") and std_opts_cfg
        else []
    )

    if companion_sheet == "TABLE_KATA_BAKU":
        companion_table_skeleton: dict[str, Any] | None = {
            "title": "",
            "columns": ["Tidak Baku", "Baku", "Pola / Alasan"],
            "rows": [],
        }
    elif companion_sheet != "NONE":
        companion_table_skeleton = {"title": "", "columns": [], "rows": []}
    else:
        companion_table_skeleton = None

    return {
        "episode_id": episode_id,
        "subbab_id": subbab_id,
        "bab_code": bab_code,
        "part_number": part_number,
        "total_parts": total_parts,
        "judul_episode": judul_episode,
        "tipe_materi": tipe_materi,
        "depth_tier": depth_tier,
        "teaching_mode": teaching_mode,
        "companion_sheet": companion_sheet,
        "diagnostic_tool_name": "" if teaching_mode == "POLA_D_DIAGNOSTIC_TOOL" else None,
        "spec_status": "DRAFT",
        "learning_goal": "",
        "babak_1_intuition": {
            "first_principle_why": "",
            "analogy": "",
            "mental_model": "",
            "bridge_from_prev": "" if part_number >= 2 else "",
        },
        "core_concepts_must_cover": concepts,
        "concept_coverage_map": {c: "" for c in concepts},
        "babak_2_worked_example": {
            "case_type": "",
            "exact_problem": "",
            "key_steps": [],
            "verified_final_answer": "",
            "clean_numbers_or_excerpt": "",
        },
        "babak_3_contrast_lab": {
            "wrong_case": "",
            "why_tricky": "",
            "right_case": "",
            "quick_check_rule": "",
            "all_caps_keywords": [],
        },
        "babak_4_quiz_plan": {
            "quiz_format": quiz_spec["quiz_format"],
            "tested_concept": "",
            "exact_question": "",
            "exact_options": default_exact_opts,
            "correct_key": quiz_spec["target_correct"],
            "verified_solution_reason": "",
            "distractor_flaws": {},
            "memory_anchor_exact": "",
        },
        "visual_components_plan": [],
        "companion_reference_table": companion_table_skeleton,
    }


def _scan_forbidden_placeholders(obj: Any, path: str, eid: str, errors: list[str]) -> None:
    if isinstance(obj, str):
        low = obj.strip().lower()
        for pat in FORBIDDEN_PLACEHOLDER_PATTERNS:
            if pat in low:
                errors.append(f"[{eid}] Placeholder/klise terlarang '{pat}' terdeteksi pada '{path}'.")
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            _scan_forbidden_placeholders(item, f"{path}[{idx}]", eid, errors)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            _scan_forbidden_placeholders(v, f"{path}.{k}", eid, errors)


def validate_episode_spec(
    spec: dict[str, Any],
    cfg: dict[str, Any],
    expected_row: dict[str, str] | None = None,
    strict_content: bool = True,
) -> list[str]:
    """Validate one episode spec strictly against top-bimbel RPP Mikro schema, 15 visuals, & anti-placeholder rules."""
    errors: list[str] = []
    eid = str(spec.get("episode_id", "")).strip() or "<unknown>"

    for key in REQUIRED_EPISODE_SPEC_KEYS:
        if key not in spec:
            errors.append(f"[{eid}] Field wajib '{key}' tidak ditemukan.")

    status = str(spec.get("spec_status", "")).strip().upper()
    if status not in ("DRAFT", "APPROVED"):
        errors.append(f"[{eid}] 'spec_status' bernilai '{spec.get('spec_status')}', wajib 'DRAFT' atau 'APPROVED'.")

    valid_modes = set(cfg.get("teaching_modes", {}).keys()) or {
        "POLA_A_DEEP_DIVE",
        "POLA_B_RULE_MATRIX",
        "POLA_C_LIVE_TRACE",
        "POLA_D_DIAGNOSTIC_TOOL",
    }
    tmode = str(spec.get("teaching_mode", "")).strip().upper()
    if tmode not in valid_modes:
        errors.append(f"[{eid}] 'teaching_mode' bernilai '{tmode}', wajib salah satu dari {sorted(valid_modes)}.")
    elif expected_row is not None and expected_row.get("teaching_mode"):
        exp_tm = expected_row["teaching_mode"].strip().upper()
        if tmode != exp_tm:
            errors.append(f"[{eid}] 'teaching_mode' = '{tmode}', seharusnya '{exp_tm}' sesuai CSV.")

    valid_comp_sheets = set(cfg.get("companion_sheet_catalog", {}).keys()) or {"NONE"}
    csheet = str(spec.get("companion_sheet", "NONE")).strip().upper()
    if csheet not in valid_comp_sheets:
        errors.append(f"[{eid}] 'companion_sheet' bernilai '{csheet}', tidak valid.")
    elif expected_row is not None and expected_row.get("companion_sheet"):
        exp_cs = expected_row["companion_sheet"].strip().upper()
        if csheet != exp_cs:
            errors.append(f"[{eid}] 'companion_sheet' = '{csheet}', seharusnya '{exp_cs}' sesuai CSV.")

    if tmode == "POLA_D_DIAGNOSTIC_TOOL" and strict_content:
        dtool = spec.get("diagnostic_tool_name")
        if not isinstance(dtool, str) or not dtool.strip():
            errors.append(f"[{eid}] 'diagnostic_tool_name' WAJIB diisi unik untuk POLA_D_DIAGNOSTIC_TOOL.")

    crt = spec.get("companion_reference_table")
    if csheet == "NONE":
        if crt is not None:
            errors.append(f"[{eid}] 'companion_reference_table' wajib null bila companion_sheet == 'NONE'.")
    else:
        if not isinstance(crt, dict):
            errors.append(f"[{eid}] 'companion_reference_table' wajib object {{title, columns, rows}} untuk '{csheet}'.")
        elif strict_content:
            if not isinstance(crt.get("title"), str) or not crt["title"].strip():
                errors.append(f"[{eid}] 'companion_reference_table.title' wajib string non-kosong.")
            cols = crt.get("columns")
            trows = crt.get("rows")
            if not isinstance(cols, list) or len(cols) < 2 or not all(isinstance(c, str) and c.strip() for c in cols):
                errors.append(f"[{eid}] 'companion_reference_table.columns' wajib array minimal 2 header kolom.")

            limits_cfg = cfg.get("companion_table_limits", {})
            if csheet == "TABLE_KATA_BAKU":
                kb_cfg = limits_cfg.get("TABLE_KATA_BAKU", {})
                min_r = int(kb_cfg.get("min_rows", 60))
                max_r = int(kb_cfg.get("max_rows", 100))
                req_cols = kb_cfg.get("required_columns", ["Tidak Baku", "Baku", "Pola / Alasan"])
                if cols != req_cols:
                    errors.append(
                        f"[{eid}] 'companion_reference_table.columns' untuk TABLE_KATA_BAKU wajib persis {req_cols}."
                    )
            else:
                def_cfg = limits_cfg.get("default", {})
                min_r = int(def_cfg.get("min_rows", 6))
                max_r = int(def_cfg.get("max_rows", 20))

            if not isinstance(trows, list) or not (min_r <= len(trows) <= max_r):
                errors.append(
                    f"[{eid}] 'companion_reference_table.rows' untuk '{csheet}' wajib berisi {min_r}–{max_r} baris padat (ditemukan: {len(trows) if isinstance(trows, list) else 0})."
                )
            elif isinstance(cols, list) and len(cols) >= 2:
                for ri, r_item in enumerate(trows):
                    if not isinstance(r_item, list) or len(r_item) != len(cols):
                        errors.append(f"[{eid}] companion_reference_table.rows[{ri}] wajib punya tepat {len(cols)} sel.")

    if strict_content:
        _scan_forbidden_placeholders(spec, "spec", eid, errors)

    if strict_content and (not isinstance(spec.get("learning_goal"), str) or not spec["learning_goal"].strip()):
        errors.append(f"[{eid}] 'learning_goal' wajib string non-kosong.")

    part_number = int(spec.get("part_number", expected_row.get("part_number", 1) if expected_row else 1) or 1)
    b1 = spec.get("babak_1_intuition")
    if not isinstance(b1, dict):
        errors.append(f"[{eid}] 'babak_1_intuition' wajib berupa object.")
    elif strict_content:
        for k in ("first_principle_why", "analogy", "mental_model"):
            if not isinstance(b1.get(k), str) or not b1[k].strip():
                errors.append(f"[{eid}] 'babak_1_intuition.{k}' wajib string non-kosong.")
        if part_number >= 2:
            if not isinstance(b1.get("bridge_from_prev"), str) or not b1["bridge_from_prev"].strip():
                errors.append(f"[{eid}] 'babak_1_intuition.bridge_from_prev' WAJIB terisi untuk part_number >= 2.")

    concepts = spec.get("core_concepts_must_cover")
    if not isinstance(concepts, list) or not (2 <= len(concepts) <= 6) or not all(isinstance(c, str) and c.strip() for c in concepts):
        errors.append(f"[{eid}] 'core_concepts_must_cover' wajib array berisi 2–6 poin non-kosong.")
    elif expected_row is not None and strict_content:
        expected_pts = [p.strip() for p in re.split(r"[;|]+", expected_row["cakupan_konsep"]) if p.strip()]
        if len(concepts) < len(expected_pts):
            errors.append(
                f"[{eid}] 'core_concepts_must_cover' hanya berisi {len(concepts)} poin, kurang dari cakupan_konsep CSV ({len(expected_pts)} poin — dilarang memotong!)."
            )

    cov_map = spec.get("concept_coverage_map")
    if not isinstance(cov_map, (dict, list)) or not cov_map:
        errors.append(f"[{eid}] 'concept_coverage_map' wajib object atau array pemetaan konsep ke babak.")
    elif strict_content:
        if isinstance(cov_map, dict):
            if any(not isinstance(v, str) or not v.strip() for v in cov_map.values()):
                errors.append(f"[{eid}] Semua nilai pada 'concept_coverage_map' wajib terisi non-kosong.")

    b2 = spec.get("babak_2_worked_example")
    if not isinstance(b2, dict):
        errors.append(f"[{eid}] 'babak_2_worked_example' wajib berupa object.")
    elif strict_content:
        for k in ("case_type", "exact_problem", "verified_final_answer", "clean_numbers_or_excerpt"):
            if not isinstance(b2.get(k), str) or not b2[k].strip():
                errors.append(f"[{eid}] 'babak_2_worked_example.{k}' wajib string non-kosong.")
        steps = b2.get("key_steps")
        if not isinstance(steps, list) or len(steps) < 2 or not all(isinstance(s, str) and s.strip() for s in steps):
            errors.append(f"[{eid}] 'babak_2_worked_example.key_steps' wajib array minimal 2 langkah.")

    b3 = spec.get("babak_3_contrast_lab")
    if not isinstance(b3, dict):
        errors.append(f"[{eid}] 'babak_3_contrast_lab' wajib berupa object.")
    elif strict_content:
        for k in ("wrong_case", "why_tricky", "right_case", "quick_check_rule"):
            if not isinstance(b3.get(k), str) or not b3[k].strip():
                errors.append(f"[{eid}] 'babak_3_contrast_lab.{k}' wajib string non-kosong.")
        kws = b3.get("all_caps_keywords")
        if not isinstance(kws, list) or not (1 <= len(kws) <= 2) or not all(isinstance(w, str) and w.strip() and w.strip().isupper() for w in kws):
            errors.append(f"[{eid}] 'babak_3_contrast_lab.all_caps_keywords' wajib array 1–2 kata HURUF KAPITAL.")

    b4 = spec.get("babak_4_quiz_plan")
    if not isinstance(b4, dict):
        errors.append(f"[{eid}] 'babak_4_quiz_plan' wajib berupa object.")
    else:
        allowed_qfmt = set(cfg.get("quiz_formats", ["VERBAL_2OPT", "PQ_4OPT", "DS_5OPT"]))
        qfmt = str(b4.get("quiz_format", "")).strip()
        if qfmt not in allowed_qfmt:
            errors.append(f"[{eid}] 'babak_4_quiz_plan.quiz_format' tidak valid: {qfmt}.")
        if expected_row is not None and expected_row.get("quiz_format"):
            exp_fmt = expected_row["quiz_format"].strip()
            if qfmt != exp_fmt:
                errors.append(f"[{eid}] 'babak_4_quiz_plan.quiz_format' = '{qfmt}', seharusnya '{exp_fmt}' sesuai CSV.")

        if strict_content:
            for k in ("tested_concept", "exact_question", "correct_key", "verified_solution_reason", "memory_anchor_exact"):
                if not isinstance(b4.get(k), str) or not b4[k].strip():
                    errors.append(f"[{eid}] 'babak_4_quiz_plan.{k}' wajib string non-kosong.")

            if qfmt == "VERBAL_2OPT":
                expected_opt_cnt = 2
                valid_keys: tuple[str, ...] = ("A", "B")
            elif qfmt == "PQ_4OPT":
                expected_opt_cnt = 4
                valid_keys = ("A", "B", "C", "D")
            elif qfmt == "DS_5OPT":
                expected_opt_cnt = 5
                valid_keys = ("A", "B", "C", "D", "E")
            else:
                expected_opt_cnt = 2
                valid_keys = ("A", "B")
            ex_opts = b4.get("exact_options")
            if not isinstance(ex_opts, list) or len(ex_opts) != expected_opt_cnt or not all(isinstance(o, str) and o.strip() for o in ex_opts):
                errors.append(
                    f"[{eid}] 'babak_4_quiz_plan.exact_options' wajib array berisi tepat {expected_opt_cnt} string untuk {qfmt}."
                )
            ck = str(b4.get("correct_key", "")).strip().upper()
            if ck not in valid_keys:
                errors.append(f"[{eid}] 'babak_4_quiz_plan.correct_key' wajib salah satu dari {valid_keys}.")
            flaws = b4.get("distractor_flaws")
            if not isinstance(flaws, (dict, list)) or not flaws:
                errors.append(f"[{eid}] 'babak_4_quiz_plan.distractor_flaws' wajib menjelaskan cacat opsi pengecoh.")

    vis_catalog = cfg.get("visual_catalog", {})
    valid_comps = set(vis_catalog.get("content_components", []))
    variants_map = vis_catalog.get("variants", {})
    geom_presets = set(vis_catalog.get("geometry_presets", []))

    vplan = spec.get("visual_components_plan")
    if strict_content and (not isinstance(vplan, list) or not vplan):
        errors.append(f"[{eid}] 'visual_components_plan' wajib array non-kosong.")
    elif isinstance(vplan, list):
        for vi, item in enumerate(vplan):
            if isinstance(item, str):
                comp, _, var = item.partition(":")
                comp = comp.strip()
                var = var.strip() or None
            elif isinstance(item, dict):
                comp = str(item.get("component", "")).strip()
                var_raw = item.get("variant")
                var = str(var_raw).strip() if var_raw is not None and str(var_raw).strip() else None
            else:
                errors.append(f"[{eid}] visual_components_plan[{vi}] wajib string atau object.")
                continue

            if comp not in valid_comps:
                errors.append(
                    f"[{eid}] visual_components_plan[{vi}] komponen '{comp}' tidak ada di 15 enum valid."
                )
                continue

            if comp in variants_map and var is not None and var not in variants_map[comp]:
                errors.append(
                    f"[{eid}] visual_components_plan[{vi}] variant '{var}' tidak valid untuk '{comp}' ({variants_map[comp]})."
                )
            if comp == "geometry_canvas" and var is not None and var not in geom_presets:
                errors.append(
                    f"[{eid}] visual_components_plan[{vi}] preset geometry_canvas '{var}' tidak valid ({sorted(geom_presets)})."
                )

    return errors


def render_subtes_markdown(
    subtes: str,
    spec_data: dict[str, Any],
    csv_rows: list[dict[str, str]],
) -> str:
    """Render clean human-readable Markdown checklist and tables per Bab for one subtes."""
    ep_specs: dict[str, dict[str, Any]] = spec_data.get("episodes", {})
    subtes_rows = [r for r in csv_rows if r["subtes"].strip().upper() == subtes]

    by_bab: dict[str, list[dict[str, str]]] = {}
    for r in subtes_rows:
        bc = derive_bab_code(r["subbab_id"])
        by_bab.setdefault(bc, []).append(r)

    total_ep = len(subtes_rows)
    approved_cnt = sum(
        1 for r in subtes_rows
        if str(ep_specs.get(r["episode_id"], {}).get("spec_status", "DRAFT")).upper() == "APPROVED"
    )

    lines: list[str] = [
        f"# Curriculum Spec Lock — {subtes}",
        "",
        f"- **Diperbarui:** {spec_data.get('updated_at', '-')}",
        f"- **Total Bab:** {len(by_bab)} | **Total Episode:** {total_ep} | **APPROVED:** {approved_cnt}/{total_ep}",
        "",
        "## Ringkasan Peta Bab",
        "",
        "| Bab | Jumlah Episode | Status Checklist | Daftar Episode |",
        "|---|---:|---|---|",
    ]

    for bc in sorted(by_bab):
        b_rows = by_bab[bc]
        b_app = sum(
            1 for r in b_rows
            if str(ep_specs.get(r["episode_id"], {}).get("spec_status", "DRAFT")).upper() == "APPROVED"
        )
        ep_tags = ", ".join(f"`{r['episode_id']}`" for r in b_rows)
        lines.append(f"| `{bc}` | {len(b_rows)} | {b_app}/{len(b_rows)} APPROVED | {ep_tags} |")

    lines.append("")

    for bc in sorted(by_bab):
        b_rows = by_bab[bc]
        lines.extend(["---", "", f"## Bab `{bc}` ({len(b_rows)} Episode)", ""])
        lines.append("| Status | Episode ID | Part | Tipe | Pola | Depth | Companion | Quiz | Batch | Judul Episode |")
        lines.append("|---|---|---:|---|---|---|---|---|---|---|")
        for r in b_rows:
            eid = r["episode_id"]
            sp = ep_specs.get(eid, {})
            st = str(sp.get("spec_status", "DRAFT")).upper()
            chk = "[x] APPROVED" if st == "APPROVED" else "[ ] DRAFT"
            pilot_tag = " **(PILOT)**" if r["batch_id"] in PILOT_BATCH_IDS else ""
            qfmt = r.get("quiz_format", sp.get("babak_4_quiz_plan", {}).get("quiz_format", ""))
            tmode = sp.get("teaching_mode", r.get("teaching_mode", "POLA_A_DEEP_DIVE"))
            csheet = sp.get("companion_sheet", r.get("companion_sheet", "NONE"))
            lines.append(
                f"| {chk} | `{eid}` | {r['part_number']}/{r['total_parts']} | `{r['tipe_materi']}` | "
                f"`{tmode}` | `{r['depth_tier']}` | `{csheet}` | `{qfmt}` | `{r['batch_id']}`{pilot_tag} | {r['judul_episode']} |"
            )
        lines.append("")

        for r in b_rows:
            eid = r["episode_id"]
            sp = ep_specs.get(eid)
            if not sp:
                continue
            st = str(sp.get("spec_status", "DRAFT")).upper()
            mark = "x" if st == "APPROVED" else " "
            b1 = sp.get("babak_1_intuition", {})
            b2 = sp.get("babak_2_worked_example", {})
            b3 = sp.get("babak_3_contrast_lab", {})
            b4 = sp.get("babak_4_quiz_plan", {})
            vis = sp.get("visual_components_plan", [])

            vis_strs = []
            for v in vis:
                if isinstance(v, dict):
                    comp = v.get("component", "")
                    var = v.get("variant")
                    vis_strs.append(f"`{comp}`" + (f" (`{var}`)" if var else ""))
                else:
                    vis_strs.append(f"`{v}`")

            tmode = sp.get("teaching_mode", r.get("teaching_mode", "POLA_A_DEEP_DIVE"))
            csheet = sp.get("companion_sheet", r.get("companion_sheet", "NONE"))
            dtool = sp.get("diagnostic_tool_name")
            crt = sp.get("companion_reference_table")
            tool_note = f" | Tool: **{dtool}**" if dtool else ""
            crt_note = (
                f"- **Companion Table (`{csheet}`):** {crt.get('title') or '_<belum diisi>_'} "
                f"({len(crt.get('rows', []))} baris)"
                if csheet != "NONE" and isinstance(crt, dict)
                else f"- **Companion Table:** `{csheet}`"
            )

            lines.extend([
                f"### [{mark}] `{eid}` — {sp.get('judul_episode', r['judul_episode'])}",
                f"- **Metadata:** `{sp.get('tipe_materi')}` | `{tmode}` | `{sp.get('depth_tier')}` | `{b4.get('quiz_format', '')}` | Part `{sp.get('part_number')}/{sp.get('total_parts')}` | Status: **{st}**{tool_note}",
                f"- **Learning Goal:** {sp.get('learning_goal', '') or '_<belum diisi>_'}",
                "- **Core Concepts Must Cover:**",
            ])
            for c in sp.get("core_concepts_must_cover", []):
                cov_target = ""
                if isinstance(sp.get("concept_coverage_map"), dict):
                    cov_target = sp["concept_coverage_map"].get(c, "")
                lines.append(f"  - {c}" + (f" → _{cov_target}_" if cov_target else ""))

            lines.extend([
                f"- **Babak 1 (Intuisi):** First Principle: {b1.get('first_principle_why', '') or '_<belum diisi>_'} | Analogi: {b1.get('analogy', '') or '_<belum diisi>_'} | Model Mental: {b1.get('mental_model', '') or '_<belum diisi>_'}"
                + (f" | **Bridge:** {b1.get('bridge_from_prev')}" if b1.get("bridge_from_prev") else ""),
                f"- **Babak 2 (Worked Example — {b2.get('case_type', '') or '-'}):** {b2.get('exact_problem', '') or '_<belum diisi>_'}",
                f"  - Jawaban Terverifikasi: {b2.get('verified_final_answer', '') or '_<belum diisi>_'} | Angka/Kutipan: {b2.get('clean_numbers_or_excerpt', '') or '-'}",
                "  - Langkah Kunci: " + (" -> ".join(b2.get("key_steps", [])) if b2.get("key_steps") else "_<belum diisi>_"),
                f"- **Babak 3 (Lab Kontras):** Salah: {b3.get('wrong_case', '') or '_<belum diisi>_'} | Jebakan: {b3.get('why_tricky', '') or '-'} | Benar: {b3.get('right_case', '') or '_<belum diisi>_'} | Quick Check: {b3.get('quick_check_rule', '') or '-'} | KAPITAL: `{', '.join(b3.get('all_caps_keywords', [])) or '-'}`",
                f"- **Babak 4 (Kuis `{b4.get('quiz_format', '')}`):** Soal: {b4.get('exact_question', '') or '_<belum diisi>_'} | Kunci: `{b4.get('correct_key', '')}` | Anchor: {b4.get('memory_anchor_exact', '') or '_<belum diisi>_'}",
                crt_note,
                f"- **Visual Plan:** {', '.join(vis_strs) if vis_strs else '_<dipilih AI sesuai materi>_'}",
                "",
            ])

    return "\n".join(lines).rstrip() + "\n"


def _cell_clean(text: Any, max_len: int = 64) -> str:
    s = re.sub(r"\s+", " ", str(text or "")).strip().replace("|", "\\|")
    if not s:
        return "-"
    if len(s) > max_len:
        return s[: max_len - 1].rstrip() + "…"
    return s


def render_subtes_summary_markdown(
    subtes: str,
    spec_data: dict[str, Any],
    csv_rows: list[dict[str, str]],
) -> str:
    """Render 1-screen audit table ({SUBTES}_ringkas.md) for fast 3-minute human review."""
    ep_specs: dict[str, dict[str, Any]] = spec_data.get("episodes", {})
    subtes_rows = [r for r in csv_rows if r["subtes"].strip().upper() == subtes]
    total_ep = len(subtes_rows)
    approved_cnt = sum(
        1 for r in subtes_rows
        if str(ep_specs.get(r["episode_id"], {}).get("spec_status", "DRAFT")).upper() == "APPROVED"
    )
    companion_cnt = sum(
        1 for r in subtes_rows
        if (ep_specs.get(r["episode_id"], {}).get("companion_sheet") or r.get("companion_sheet", "NONE")) != "NONE"
    )

    lines: list[str] = [
        f"# Ringkasan Audit 3 Menit — {subtes}",
        "",
        f"- **Diperbarui:** {spec_data.get('updated_at', '-')} | **Episode:** {total_ep} | **APPROVED:** {approved_cnt}/{total_ep} | **Companion Tables:** {companion_cnt}/{total_ep}",
        "",
        "| Episode ID | Pola | Depth | Tes/Rumus Inti | Salah ❌ -> Benar ✅ | Kunci Kuis | Companion Table | Status |",
        "|---|---|---|---|---|---|---|---|",
    ]

    for r in subtes_rows:
        eid = r["episode_id"].strip()
        sp = ep_specs.get(eid, {})
        st = str(sp.get("spec_status", "DRAFT")).upper()
        tmode = sp.get("teaching_mode") or r.get("teaching_mode", "POLA_A_DEEP_DIVE")
        depth = sp.get("depth_tier") or r.get("depth_tier", "STANDAR")
        csheet = sp.get("companion_sheet") or r.get("companion_sheet", "NONE")

        b1 = sp.get("babak_1_intuition", {})
        b3 = sp.get("babak_3_contrast_lab", {})
        b4 = sp.get("babak_4_quiz_plan", {})

        core_rule = (
            sp.get("diagnostic_tool_name")
            or b3.get("quick_check_rule")
            or b1.get("mental_model")
            or (r.get("cakupan_konsep", "").split(";")[0].strip())
        )
        wrong_c = str(b3.get("wrong_case", "")).strip()
        right_c = str(b3.get("right_case", "")).strip()
        if wrong_c or right_c:
            contrast_cell = f"{_cell_clean(wrong_c, 34)} -> {_cell_clean(right_c, 34)}"
        else:
            contrast_cell = "_<belum diisi>_"

        qfmt = b4.get("quiz_format") or r.get("quiz_format", "VERBAL_2OPT")
        ck = b4.get("correct_key") or "-"
        quiz_cell = f"`{qfmt}:{ck}`"

        crt = sp.get("companion_reference_table")
        if csheet == "NONE":
            comp_cell = "`NONE`"
        elif isinstance(crt, dict) and crt.get("rows"):
            comp_cell = f"`{csheet}` ({len(crt['rows'])} baris)"
        else:
            comp_cell = f"`{csheet}` (kosong)"

        pilot_mark = " *(PILOT)*" if r.get("batch_id", "") in PILOT_BATCH_IDS else ""
        status_cell = "✅ APPROVED" if st == "APPROVED" else "⏳ DRAFT"

        lines.append(
            f"| `{eid}`{pilot_mark} | `{tmode}` | `{depth}` | {_cell_clean(core_rule, 52)} | "
            f"{contrast_cell} | {quiz_cell} | {comp_cell} | {status_cell} |"
        )

    return "\n".join(lines).rstrip() + "\n"


def cmd_init_skeleton(force: bool = False) -> int:
    """Group episodes by subtes -> bab_code, write {SUBTES}.json + {SUBTES}.md + {SUBTES}_ringkas.md, & print map."""
    cfg = load_config()
    rows = load_rows()
    SPECS_DIR.mkdir(parents=True, exist_ok=True)
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    by_subtes: dict[str, list[dict[str, str]]] = {}
    for r in rows:
        st = r["subtes"].strip().upper()
        by_subtes.setdefault(st, []).append(r)

    ordered_subtes = [s for s in SUBTES_ORDER if s in by_subtes] + [s for s in sorted(by_subtes) if s not in SUBTES_ORDER]

    print("=== PETA KURIKULUM (7 SUBTES -> BAB -> EPISODE) ===")
    total_babs = 0
    total_episodes = 0

    for subtes in ordered_subtes:
        s_rows = by_subtes[subtes]
        json_path = SPECS_DIR / f"{subtes}.json"
        md_path = SPECS_DIR / f"{subtes}.md"
        ringkas_path = SPECS_DIR / f"{subtes}_ringkas.md"

        existing_eps: dict[str, dict[str, Any]] = {}
        if json_path.exists() and not force:
            try:
                existing_data = json.loads(json_path.read_text(encoding="utf-8"))
                existing_eps = dict(existing_data.get("episodes", {}))
            except Exception:
                existing_eps = {}

        episodes_out: dict[str, dict[str, Any]] = {}
        bab_counts: dict[str, int] = {}

        for r in s_rows:
            eid = r["episode_id"].strip()
            bc = derive_bab_code(r["subbab_id"])
            bab_counts[bc] = bab_counts.get(bc, 0) + 1
            if eid in existing_eps and not force:
                existing_entry = existing_eps[eid]
                # Preserve only APPROVED entries; upgrade stale DRAFT entries to clean new schema
                if str(existing_entry.get("spec_status", "")).upper() == "APPROVED":
                    episodes_out[eid] = existing_entry
                else:
                    episodes_out[eid] = build_skeleton_entry(r, cfg)
            else:
                episodes_out[eid] = build_skeleton_entry(r, cfg)

        payload = {
            "subtes": subtes,
            "updated_at": now_str,
            "episodes": episodes_out,
        }
        _atomic_write_json(json_path, payload)
        _atomic_write_text(md_path, render_subtes_markdown(subtes, payload, rows))
        _atomic_write_text(ringkas_path, render_subtes_summary_markdown(subtes, payload, rows))

        total_babs += len(bab_counts)
        total_episodes += len(s_rows)
        bab_summary = ", ".join(f"{bc}:{cnt}" for bc, cnt in sorted(bab_counts.items()))
        print(f"- {subtes:<4} | {len(bab_counts):2d} bab | {len(s_rows):2d} episode | [{bab_summary}]")

    print(f"TOTAL  | {total_babs:2d} bab | {total_episodes:2d} episode -> tersimpan di {SPECS_DIR}")
    return 0


def _build_bab_chunk_prompt_text(
    subtes: str,
    bab_code: str,
    all_bab_rows: list[dict[str, str]],
    chunk_rows: list[dict[str, str]],
    part_idx: int,
    total_chunks: int,
    cfg: dict[str, Any],
) -> str:
    vis_catalog = cfg.get("visual_catalog", {})
    content_comps = vis_catalog.get("content_components", [])
    variants = vis_catalog.get("variants", {})
    geom_presets = vis_catalog.get("geometry_presets", [])
    blueprints = cfg.get("type_blueprints", {})
    teaching_modes_cfg = cfg.get("teaching_modes", {})
    comp_catalog = cfg.get("companion_sheet_catalog", {})
    std_quiz_opts = cfg.get("standard_quiz_options", {})

    used_types = sorted({r["tipe_materi"].strip() for r in chunk_rows})
    type_rules_lines = []
    for tm in used_types:
        bp = blueprints.get(tm, {})
        type_rules_lines.append(
            f"- {tm} ({bp.get('label', '')}): Profil {bp.get('pacing_profile')} | "
            f"Preferred Visuals: {', '.join(bp.get('preferred_visuals', []))} | Babak 2: {bp.get('babak_2', '')}"
        )

    used_modes = sorted({r.get("teaching_mode", "POLA_A_DEEP_DIVE").strip() for r in chunk_rows})
    mode_rules_lines = []
    for tm_key in used_modes:
        tm_info = teaching_modes_cfg.get(tm_key, {})
        mode_rules_lines.append(
            f"- {tm_key} ({tm_info.get('label', '')}): {tm_info.get('pedagogical_focus', '')} | Audio Rule: {tm_info.get('audio_rule', '')}"
        )

    used_sheets = sorted({r.get("companion_sheet", "NONE").strip() for r in chunk_rows if r.get("companion_sheet", "NONE").strip() != "NONE"})
    sheet_lines = []
    for sh in used_sheets:
        if sh == "TABLE_KATA_BAKU":
            sheet_lines.append(
                f"- {sh}: {comp_catalog.get(sh, '')} (PENGECUALIAN WAJIB: isi `companion_reference_table` sebanyak **60–100 baris padat** "
                "dengan kolom tepat `[\"Tidak Baku\", \"Baku\", \"Pola / Alasan\"]` dan dikelompokkan per pola: vokal i/e, f/v/p, serapan Arab, serapan Inggris/Belanda, gugus konsonan, ejaan gabungan)"
            )
        else:
            sheet_lines.append(
                f"- {sh}: {comp_catalog.get(sh, '')} (WAJIB isi `companion_reference_table` **6–20 baris padat**)"
            )
    if not sheet_lines:
        sheet_lines = ["- NONE (seluruh episode target di chunk ini ber-companion_sheet='NONE', set `companion_reference_table: null`)"]

    chunk_ids = {r["episode_id"].strip() for r in chunk_rows}
    sibling_lines = []
    for r in all_bab_rows:
        marker = "[TARGET CHUNK INI]" if r["episode_id"].strip() in chunk_ids else "[EPISODE LAIN DI BAB SAMA - JANGAN DUPLIKASI]"
        sibling_lines.append(f"- {r['episode_id']} ({r['judul_episode']}) {marker}")

    ep_blocks = []
    for r in chunk_rows:
        pilot_note = f" [PILOT BATCH: {r['batch_id']}]" if r["batch_id"] in PILOT_BATCH_IDS else ""
        qspec = get_expected_quiz_spec(r, cfg)
        all_concepts = _split_all_concepts(r["cakupan_konsep"])
        tmode = r.get("teaching_mode", "POLA_A_DEEP_DIVE").strip()
        csheet = r.get("companion_sheet", "NONE").strip()
        ep_blocks.append(
            f"- episode_id: {r['episode_id']} (subbab_id: {r['subbab_id']}, part {r['part_number']}/{r['total_parts']}, "
            f"tipe: {r['tipe_materi']}, pola: {tmode}, companion: {csheet}, depth: {r['depth_tier']} [{r['word_min']}..{r['word_max']} kata]){pilot_note}\n"
            f"  judul_episode          : {r['judul_episode']}\n"
            f"  cakupan_konsep_wajib   : {json.dumps(all_concepts, ensure_ascii=False)}\n"
            f"  quiz_format_wajib      : {qspec['quiz_format']} (kunci jawaban wajib: {qspec['target_correct']})"
        )

    # ONE compact empty schema template (zero pre-filled prose / zero hardcoded visual anchoring!)
    compact_schema_template = {
        "subtes": subtes,
        "bab_code": bab_code,
        "episodes": [
            {
                "episode_id": "<episode_id>",
                "subbab_id": "<subbab_id>",
                "bab_code": bab_code,
                "part_number": 1,
                "total_parts": 1,
                "judul_episode": "<judul_episode>",
                "tipe_materi": "<T01..T10>",
                "depth_tier": "<RINGKAS|STANDAR|MENDALAM>",
                "teaching_mode": "<POLA_A_DEEP_DIVE|POLA_B_RULE_MATRIX|POLA_C_LIVE_TRACE|POLA_D_DIAGNOSTIC_TOOL sesuai CSV>",
                "companion_sheet": "<NONE atau TABLE_* sesuai CSV>",
                "diagnostic_tool_name": "<WAJIB nama alat bedah khas jika POLA_D_DIAGNOSTIC_TOOL; null jika bukan POLA_D>",
                "spec_status": "DRAFT",
                "learning_goal": "<1 kalimat kemampuan konkret siswa>",
                "babak_1_intuition": {
                    "first_principle_why": "<akar alasan logis mengapa aturan ini bekerja, bukan hafalan>",
                    "analogy": "<analogi konkret relevan dengan materi>",
                    "mental_model": "<model mental inti>",
                    "bridge_from_prev": "<WAJIB diisi jika part_number >= 2; kosongkan '' jika part 1>"
                },
                "core_concepts_must_cover": ["<salin 100% seluruh poin cakupan_konsep tanpa memotong>"],
                "concept_coverage_map": {"<poin_1>": "Babak 1 & Babak 2"},
                "babak_2_worked_example": {
                    "case_type": "<jenis kasus UTBK>",
                    "exact_problem": "<soal konkret final lengkap dengan angka ramah otak / kutipan asli>",
                    "key_steps": ["<langkah 1 + hasil antara>", "<langkah 2 + verifikasi akhir>"],
                    "verified_final_answer": "<jawaban akhir terverifikasi>",
                    "clean_numbers_or_excerpt": "<ringkasan angka bersih atau kutipan 1-2 kalimat>"
                },
                "babak_3_contrast_lab": {
                    "wrong_case": "<contoh kalimat/hitungan salah konkret, bukan deskripsi abstrak>",
                    "why_tricky": "<psikologi jebakan UTBK spesifik pada topik ini>",
                    "right_case": "<contoh kalimat/hitungan benar konkret>",
                    "quick_check_rule": "<1 aturan cek cepat 3 detik>",
                    "all_caps_keywords": ["<1-2 kata KAPITAL spesifik materi>"]
                },
                "babak_4_quiz_plan": {
                    "quiz_format": "<VERBAL_2OPT|PQ_4OPT|DS_5OPT sesuai CSV>",
                    "tested_concept": "<konsep spesifik yang diuji>",
                    "exact_question": "<soal kuis final siap pakai>",
                    "exact_options": ["<Opsi A>", "<Opsi B (tambah C, D untuk PQ_4OPT; tambah C, D, E untuk DS_5OPT)>"],
                    "correct_key": "<A|B|C|D|E sesuai kunci wajib>",
                    "verified_solution_reason": "<alasan singkat kenapa opsi benar tepat>",
                    "distractor_flaws": {"<opsi_salah>": "<alasan singkat kenapa pengecoh salah>"},
                    "memory_anchor_exact": "<1 kalimat pegangan pendek>"
                },
                "visual_components_plan": [
                    {"babak": 1, "component": "<pilih mandiri dari 15 enum>", "variant": "<variant/preset atau null>", "note": "<alasan relevansi visual>"}
                ],
                "companion_reference_table": {
                    "title": "<Judul Tabel Referensi Web (atau set seluruh objek ke null jika companion_sheet == 'NONE')>",
                    "columns": ["<Kolom 1>", "<Kolom 2>", "<Kolom 3>"],
                    "rows": [["<sel 1>", "<sel 2>", "<sel 3> (6–20 baris padat standar, atau 60–100 baris khusus TABLE_KATA_BAKU)"]]
                }
            }
        ],
    }

    chunk_label = f"Bagian {part_idx}/{total_chunks}" if total_chunks > 1 else "Lengkap"

    return f"""Kamu adalah Lead Curriculum Architect UTBK-SNBT Generasi 2.5 Dual-Layer (Video Daging + Companion Cheat Sheet Tables, Standar Bimbel Top).
Susun **RPP Mikro (Curriculum Spec Lock)** untuk **{len(chunk_rows)} episode** pada Bab `{bab_code}` ({subtes} — {chunk_label}).

=== PETA KONTEKS BAB {bab_code} (ANTI-DUPLIKASI ANTAR-EPISODE) ===
{chr(10).join(sibling_lines)}

=== DAFTAR EPISODE TARGET YANG WAJIB DIKERJAKAN ({len(chunk_rows)} EPISODE) ===
{chr(10).join(ep_blocks)}

=== ATURAN TIPE MATERI YANG TERLIBAT ===
{chr(10).join(type_rules_lines)}

=== ATURAN POLA MENGAJAR (TEACHING MODES) ===
{chr(10).join(mode_rules_lines)}

=== DUAL-LAYER COMPANION TABLES ===
{chr(10).join(sheet_lines)}

=== OPSI BAKU KUIS KUANTITATIF (PQ_4OPT & DS_5OPT) ===
{json.dumps(std_quiz_opts, ensure_ascii=False, indent=2)}

=== KATALOG 15 KOMPONEN VISUAL VALID (EXACT ENUM — PILIH MANDIRI SESUAI SIFAT MATERI!) ===
- 15 Komponen Konten: {", ".join(content_comps)}
- Variant Wajib/Opsional: {json.dumps(variants, ensure_ascii=False)}
- Preset Wajib `geometry_canvas`: {", ".join(geom_presets)}
PERINGATAN VISUAL: Pilihlah komponen visual secara mandiri yang BENAR-BENAR relevan dengan sifat materi episode (misal: JANGAN menempelkan `cartesian_plot` atau `venn_logic` pada materi yang tidak menggunakan grafik Kartesius atau himpunan!).

=== ATURAN MUTLAK RPP MIKRO STANDAR BIMBEL TOP ===
1. `core_concepts_must_cover` WAJIB memuat **100% seluruh poin `cakupan_konsep_wajib`** tanpa memotong satu pun, dan seluruh poin wajib dipetakan di `concept_coverage_map`.
2. `teaching_mode` & `companion_sheet` WAJIB persis mengikuti nilai CSV tiap episode. Jika `POLA_B_RULE_MATRIX` (mis. `ppu-02-01*`, `pbm-01-03`), video WAJIB berfokus pada tes uji cepat & bedah kalimat multi-cacat, DILARANG merancang pembacaan daftar hafalan mentah di audio; seluruh daftar referensi ditaruh di `companion_reference_table` (6–20 baris padat standar, atau khusus `TABLE_KATA_BAKU` `pbm-01-03` WAJIB **60–100 baris** dengan kolom `["Tidak Baku", "Baku", "Pola / Alasan"]` dikelompokkan per pola). Jika `POLA_D_DIAGNOSTIC_TOOL`, `diagnostic_tool_name` WAJIB terisi nama alat bedah yang unik.
3. `babak_1_intuition.first_principle_why` WAJIB menjelaskan akar alasan logis mengapa kaidah/konsep bekerja (bukan sekadar hafalan). Jika `part_number >= 2`, `bridge_from_prev` WAJIB diisi kalimat jembatan mandiri.
4. `babak_2_worked_example` WAJIB berisi `exact_problem` siap pakai (angka ramah otak / kutipan nyata), `key_steps` min. 2 langkah dengan hasil antara, dan `verified_final_answer` yang dihitung tuntas.
5. `babak_3_contrast_lab` WAJIB berisi `wrong_case` & `right_case` KONKRET (contoh nyata salah vs benar), `why_tricky` psikologi jebakan UTBK spesifik, `quick_check_rule` (aturan cek cepat 3 detik), dan `all_caps_keywords` (1–2 kata KAPITAL spesifik materi).
6. `babak_4_quiz_plan` WAJIB berisi soal final siap pakai: `exact_question`, `exact_options` (2 opsi untuk `VERBAL_2OPT`, 4 opsi baku untuk `PQ_4OPT`, 5 opsi baku untuk `DS_5OPT` sesuai `standard_quiz_options`), `correct_key` sesuai kunci wajib, `verified_solution_reason`, `distractor_flaws`, dan `memory_anchor_exact`.
7. DILARANG menulis teks placeholder/isian kosong atau klise AI (`isi ringkas`, `placeholder`, `terjebak makna permukaan`, `Pernahkah kamu bertanya-tanya`, `peserta didik`).
8. Set `spec_status` ke `"DRAFT"`.

=== FORMAT OUTPUT WAJIB ===
Keluarkan HANYA blok JSON valid (` ```json ... ``` `) untuk **{len(chunk_rows)} episode target di atas** yang diapit persis oleh `<<<SPEC_JSON_START>>>` dan `<<<SPEC_JSON_END>>>`, tanpa teks lain di luar delimiter.

<<<SPEC_JSON_START>>>
```json
{json.dumps(compact_schema_template, ensure_ascii=False, indent=2)}
```
<<<SPEC_JSON_END>>>
"""


def cmd_export_prompts(subtes_filter: str | None, pilot_only: bool) -> int:
    """Export anti-fatigue prompt files (max 4 episodes per file) into curriculum_specs/prompts/."""
    cfg = load_config()
    rows = load_rows()
    PROMPTS_DIR.mkdir(parents=True, exist_ok=True)

    # Remove old prompt files matching selected scope so stale un-chunked prompts never remain
    if pilot_only:
        for old_p in PROMPTS_DIR.glob("*_prompt.txt"):
            old_p.unlink(missing_ok=True)

    target_babs: set[tuple[str, str]] = set()
    if pilot_only:
        for r in rows:
            if r["batch_id"].strip() in PILOT_BATCH_IDS:
                target_babs.add((r["subtes"].strip().upper(), derive_bab_code(r["subbab_id"])))
    elif subtes_filter:
        st_up = subtes_filter.strip().upper()
        for r in rows:
            if r["subtes"].strip().upper() == st_up:
                target_babs.add((st_up, derive_bab_code(r["subbab_id"])))
        if not target_babs:
            raise KeyError(f"Subtes '{subtes_filter}' tidak ditemukan di CSV.")
    else:
        for r in rows:
            target_babs.add((r["subtes"].strip().upper(), derive_bab_code(r["subbab_id"])))

    grouped: dict[tuple[str, str], list[dict[str, str]]] = {}
    for r in rows:
        key = (r["subtes"].strip().upper(), derive_bab_code(r["subbab_id"]))
        if key in target_babs:
            grouped.setdefault(key, []).append(r)

    exported: list[Path] = []
    for (st, bc) in sorted(grouped):
        bab_rows = grouped[(st, bc)]
        chunks = [
            bab_rows[i : i + MAX_EPISODES_PER_PROMPT]
            for i in range(0, len(bab_rows), MAX_EPISODES_PER_PROMPT)
        ]
        total_chunks = len(chunks)
        for idx, chunk in enumerate(chunks, start=1):
            prompt_text = _build_bab_chunk_prompt_text(
                subtes=st,
                bab_code=bc,
                all_bab_rows=bab_rows,
                chunk_rows=chunk,
                part_idx=idx,
                total_chunks=total_chunks,
                cfg=cfg,
            )
            fname = f"{st}_{bc}_part{idx}_prompt.txt" if total_chunks > 1 else f"{st}_{bc}_prompt.txt"
            out_path = PROMPTS_DIR / fname
            _atomic_write_text(out_path, prompt_text)
            exported.append(out_path)
            print(f"[EXPORTED] {out_path.relative_to(PROJECT_ROOT)} ({len(chunk)} episode)")

    print(f"Total prompt diekspor: {len(exported)} file (maks {MAX_EPISODES_PER_PROMPT} episode/file).")
    return 0


def _extract_spec_json(raw_text: str) -> dict[str, Any]:
    start_marker = "<<<SPEC_JSON_START>>>"
    end_marker = "<<<SPEC_JSON_END>>>"
    s_idx = raw_text.find(start_marker)
    if s_idx != -1:
        e_idx = raw_text.find(end_marker, s_idx + len(start_marker))
        if e_idx == -1:
            raise ValueError(f"Delimiter penutup '{end_marker}' tidak ditemukan.")
        payload = raw_text[s_idx + len(start_marker) : e_idx].strip()
    else:
        payload = raw_text.strip()

    if payload.startswith("```"):
        payload = re.sub(r"^```(?:json)?\s*", "", payload, flags=re.IGNORECASE)
        payload = re.sub(r"\s*```$", "", payload).strip()

    parsed = json.loads(payload)
    if not isinstance(parsed, dict):
        raise ValueError("Root JSON spec harus berupa object.")
    return parsed


def cmd_import_and_render(subtes: str, input_path: str | None) -> int:
    """Validate strictly (anti-placeholder & full fields) and merge JSON spec, then render {SUBTES}.md."""
    cfg = load_config()
    rows = load_rows()
    st_up = subtes.strip().upper()
    subtes_rows = {r["episode_id"].strip(): r for r in rows if r["subtes"].strip().upper() == st_up}
    if not subtes_rows:
        raise KeyError(f"Subtes '{st_up}' tidak ditemukan di master_produksi_v3.csv.")

    json_path = SPECS_DIR / f"{st_up}.json"
    if json_path.exists():
        spec_data = json.loads(json_path.read_text(encoding="utf-8"))
    else:
        spec_data = {"subtes": st_up, "updated_at": "", "episodes": {}}

    episodes_map: dict[str, dict[str, Any]] = dict(spec_data.get("episodes", {}))

    if input_path:
        in_p = Path(input_path)
        parsed = _extract_spec_json(in_p.read_text(encoding="utf-8"))
        incoming_raw = parsed.get("episodes")
        if isinstance(incoming_raw, list):
            incoming_list = incoming_raw
        elif isinstance(incoming_raw, dict):
            incoming_list = list(incoming_raw.values())
        else:
            raise ValueError("JSON input wajib memiliki field 'episodes' (array atau object).")

        for item in incoming_list:
            if not isinstance(item, dict) or not item.get("episode_id"):
                raise ValueError("Setiap entri pada 'episodes' wajib berupa object dengan 'episode_id'.")
            eid = str(item["episode_id"]).strip()
            if eid not in subtes_rows:
                raise KeyError(f"episode_id '{eid}' bukan milik subtes '{st_up}'.")
            episodes_map[eid] = item

    all_errors: list[str] = []
    for eid, row in subtes_rows.items():
        if eid not in episodes_map:
            all_errors.append(f"[{eid}] Belum ada di {st_up}.json.")
            continue
        all_errors.extend(validate_episode_spec(episodes_map[eid], cfg, expected_row=row, strict_content=True))

    if all_errors:
        print(f"[VALIDATION FAILED] Ditemukan {len(all_errors)} error pada {st_up}:")
        for err in all_errors[:25]:
            print(f"  - {err}")
        if len(all_errors) > 25:
            print(f"  ... dan {len(all_errors) - 25} error lainnya.")
        return 1

    spec_data = {
        "subtes": st_up,
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "episodes": {eid: episodes_map[eid] for eid in subtes_rows},
    }
    _atomic_write_json(json_path, spec_data)
    md_path = SPECS_DIR / f"{st_up}.md"
    ringkas_path = SPECS_DIR / f"{st_up}_ringkas.md"
    _atomic_write_text(md_path, render_subtes_markdown(st_up, spec_data, rows))
    _atomic_write_text(ringkas_path, render_subtes_summary_markdown(st_up, spec_data, rows))
    print(
        f"[OK] {st_up}.json tervalidasi ({len(subtes_rows)} episode) & dirender ke "
        f"{md_path.relative_to(PROJECT_ROOT)} + {ringkas_path.relative_to(PROJECT_ROOT)}."
    )
    return 0


def cmd_render_summary(subtes_filter: str | None) -> int:
    """Render {SUBTES}_ringkas.md 3-minute audit summary table without modifying JSON."""
    rows = load_rows()
    available = sorted({r["subtes"].strip().upper() for r in rows})
    targets = [subtes_filter.strip().upper()] if subtes_filter else [s for s in SUBTES_ORDER if s in available]

    for st_up in targets:
        if st_up not in available:
            raise KeyError(f"Subtes '{st_up}' tidak ditemukan di master_produksi_v3.csv.")
        json_path = SPECS_DIR / f"{st_up}.json"
        if not json_path.exists():
            raise FileNotFoundError(f"{json_path} belum ada. Jalankan --init-skeleton terlebih dahulu.")
        spec_data = json.loads(json_path.read_text(encoding="utf-8"))
        ringkas_path = SPECS_DIR / f"{st_up}_ringkas.md"
        _atomic_write_text(ringkas_path, render_subtes_summary_markdown(st_up, spec_data, rows))
        print(f"[SUMMARY] Rendered {ringkas_path.relative_to(PROJECT_ROOT)}")
    return 0


def cmd_approve(subtes: str | None, episode_id: str | None, bab_code: str | None) -> int:
    """Strictly validate and mark spec_status='APPROVED' for a subtes, bab, or single episode, then re-render MD."""
    cfg = load_config()
    rows = load_rows()

    targets_by_subtes: dict[str, list[str]] = {}
    if episode_id:
        eid = episode_id.strip()
        match = [r for r in rows if r["episode_id"].strip() == eid]
        if not match:
            raise KeyError(f"episode_id '{eid}' tidak ditemukan di CSV.")
        targets_by_subtes[match[0]["subtes"].strip().upper()] = [eid]
    elif subtes:
        st_up = subtes.strip().upper()
        matched = [
            r["episode_id"].strip()
            for r in rows
            if r["subtes"].strip().upper() == st_up
            and (not bab_code or derive_bab_code(r["subbab_id"]) == bab_code.strip().lower())
        ]
        if not matched:
            raise KeyError(f"Tidak ada episode cocok untuk subtes='{st_up}', bab='{bab_code}'.")
        targets_by_subtes[st_up] = matched
    else:
        raise ValueError("Gunakan --subtes <SUBTES> atau --episode <EPISODE_ID> bersama --approve.")

    row_by_ep = {r["episode_id"].strip(): r for r in rows}
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for st_up, eids in targets_by_subtes.items():
        json_path = SPECS_DIR / f"{st_up}.json"
        if not json_path.exists():
            raise FileNotFoundError(f"File {json_path} belum ada. Jalankan --init-skeleton terlebih dahulu.")
        spec_data = json.loads(json_path.read_text(encoding="utf-8"))
        episodes_map = spec_data.get("episodes", {})

        for eid in eids:
            if eid not in episodes_map:
                raise KeyError(f"Episode '{eid}' belum ada di {json_path.name}.")
            errs = validate_episode_spec(episodes_map[eid], cfg, expected_row=row_by_ep[eid], strict_content=True)
            if errs:
                raise ValueError(f"Gagal approve '{eid}' karena error validasi:\n" + "\n".join(errs))
            episodes_map[eid]["spec_status"] = "APPROVED"

        spec_data["updated_at"] = now_str
        _atomic_write_json(json_path, spec_data)
        md_path = SPECS_DIR / f"{st_up}.md"
        ringkas_path = SPECS_DIR / f"{st_up}_ringkas.md"
        _atomic_write_text(md_path, render_subtes_markdown(st_up, spec_data, rows))
        _atomic_write_text(ringkas_path, render_subtes_summary_markdown(st_up, spec_data, rows))
        print(f"[APPROVED] {len(eids)} episode pada {st_up}.json -> dirender ulang ke {md_path.name} & {ringkas_path.name}.")

    return 0


def _load_cdp_helpers():
    """Dynamically load CDP automation & anti-bot helpers from scripts/01_gen_script.py."""
    mod_path = PROJECT_ROOT / "scripts" / "01_gen_script.py"
    spec = importlib.util.spec_from_file_location("gen_script_cdp_mod", mod_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Tidak dapat memuat {mod_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _build_spec_repair_prompt(
    base_prompt: str,
    errors: list[str],
    last_raw: str,
    target_eids: list[str],
) -> str:
    err_lines = "\n".join(f"{i}. {e}" for i, e in enumerate(errors[:20], start=1))
    snippet = (last_raw or "").strip()
    if len(snippet) > 4500:
        snippet = snippet[:4500] + "\n... [terpotong]"
    return (
        "JSON RPP Mikro (Curriculum Spec) sebelumnya GAGAL validasi ketat. Perbaiki SEMUA kesalahan berikut:\n"
        f"{err_lines}\n\n"
        f"Target episode_id wajib lengkap: {', '.join(target_eids)}\n"
        "Aturan wajib yang sering terlewat:\n"
        "- Jika companion_sheet == 'TABLE_KATA_BAKU' (pbm-01-03), `companion_reference_table.columns` WAJIB persis "
        "[\"Tidak Baku\", \"Baku\", \"Pola / Alasan\"] dan `rows` WAJIB berisi 60–100 baris padat.\n"
        "- Untuk companion_sheet lain != 'NONE', `rows` WAJIB 6–20 baris padat. Jika companion_sheet == 'NONE', set `null`.\n"
        "- Jika teaching_mode == 'POLA_D_DIAGNOSTIC_TOOL', `diagnostic_tool_name` WAJIB string non-kosong.\n"
        "- Untuk DS_5OPT: `exact_options` wajib 5 string (A..E) dan `correct_key` wajib salah satu A..E.\n"
        "- Keluarkan HANYA blok JSON valid (` ```json ... ``` `) diapit persis `<<<SPEC_JSON_START>>>` dan `<<<SPEC_JSON_END>>>`.\n\n"
        f"Draf sebelumnya (untuk diperbaiki):\n{snippet}\n\n"
        f"Referensi tugas asli:\n{base_prompt}"
    )


def cmd_run_cdp(args: argparse.Namespace) -> int:
    """Auto-fill Curriculum Spec Lock via Playwright CDP (:9222) reusing 01_gen_script.py guards."""
    from dotenv import load_dotenv
    from playwright.sync_api import sync_playwright

    cfg = load_config()
    rows = load_rows()
    SPECS_DIR.mkdir(parents=True, exist_ok=True)
    load_dotenv(PROJECT_ROOT / ".env")

    batch_filter = {b.strip() for b in str(args.batch or "").split(",") if b.strip()}
    ep_filter = {e.strip() for e in str(args.episode or "").split(",") if e.strip()}
    st_filter = args.subtes.strip().upper() if args.subtes else None
    bab_filter = args.bab.strip().lower() if args.bab else None

    target_rows: list[dict[str, str]] = []
    for r in rows:
        eid = r["episode_id"].strip()
        bid = r["batch_id"].strip()
        st = r["subtes"].strip().upper()
        bc = derive_bab_code(r["subbab_id"])
        if ep_filter and eid not in ep_filter:
            continue
        if batch_filter and bid not in batch_filter:
            continue
        if args.pilot_only and bid not in PILOT_BATCH_IDS:
            continue
        if st_filter and st != st_filter:
            continue
        if bab_filter and bc != bab_filter:
            continue
        if not (ep_filter or batch_filter or args.pilot_only or st_filter or bab_filter):
            # Default safe scope: pilot batches
            if bid not in PILOT_BATCH_IDS:
                continue
        target_rows.append(r)

    if not target_rows:
        print("[INFO] Tidak ada episode target yang cocok dengan filter --run-cdp.")
        return 0

    # Load existing specs per involved subtes
    subtes_specs: dict[str, dict[str, Any]] = {}
    for st in sorted({r["subtes"].strip().upper() for r in target_rows}):
        jp = SPECS_DIR / f"{st}.json"
        if jp.exists():
            subtes_specs[st] = json.loads(jp.read_text(encoding="utf-8"))
        else:
            subtes_specs[st] = {"subtes": st, "updated_at": "", "episodes": {}}

    # Filter out episodes already strictly valid/approved unless --force-cdp
    pending_rows: list[dict[str, str]] = []
    for r in target_rows:
        st = r["subtes"].strip().upper()
        eid = r["episode_id"].strip()
        existing = subtes_specs[st].get("episodes", {}).get(eid)
        if not args.force_cdp and isinstance(existing, dict):
            is_app = str(existing.get("spec_status", "")).upper() == "APPROVED"
            errs = validate_episode_spec(existing, cfg, expected_row=r, strict_content=True)
            if is_app or not errs:
                print(f"[SKIP] {eid} sudah terisi valid (status={existing.get('spec_status', 'DRAFT')}).")
                continue
        pending_rows.append(r)

    if not pending_rows:
        print("[OK] Seluruh episode target sudah memiliki Curriculum Spec valid.")
        return 0

    # Group pending target rows by (subtes, bab_code) and chunk <= MAX_EPISODES_PER_PROMPT
    all_by_bab: dict[tuple[str, str], list[dict[str, str]]] = {}
    for r in rows:
        all_by_bab.setdefault((r["subtes"].strip().upper(), derive_bab_code(r["subbab_id"])), []).append(r)

    grouped_pending: dict[tuple[str, str], list[dict[str, str]]] = {}
    for r in pending_rows:
        grouped_pending.setdefault((r["subtes"].strip().upper(), derive_bab_code(r["subbab_id"])), []).append(r)

    chunks_to_run: list[tuple[str, str, list[dict[str, str]], list[dict[str, str]]]] = []
    for (st, bc), p_rows in sorted(grouped_pending.items()):
        bab_all = all_by_bab[(st, bc)]
        for i in range(0, len(p_rows), MAX_EPISODES_PER_PROMPT):
            chunks_to_run.append((st, bc, bab_all, p_rows[i : i + MAX_EPISODES_PER_PROMPT]))

    cdp = _load_cdp_helpers()
    cdp.setup_logging()
    cdp_url = args.cdp_url or os.getenv("CDP_URL", "http://localhost:9222")
    chat_url = args.chat_url or os.getenv("LLM_CHAT_URL") or None
    target_model = args.model or cdp.DEFAULT_TARGET_MODEL
    rpm_pacer = cdp.AntiRPMPacing(max_rpm=args.max_rpm)
    session_start_time = time.monotonic()

    b_min, b_max = sorted((max(1, args.break_min), max(1, args.break_max)))
    next_break_target = random.randint(b_min, b_max)
    prompts_since_break = 0
    prompts_in_chat = 0
    consecutive_runtime_errors = 0

    print(
        f"[CDP SPEC] Menghubungkan ke {cdp_url} | Target chunk: {len(chunks_to_run)} "
        f"| Model: {target_model} | new_chat_every={args.new_chat_every} | max_rpm={args.max_rpm}"
    )

    with sync_playwright() as pw:
        browser = pw.chromium.connect_over_cdp(cdp_url)
        page = cdp._pick_chat_page(browser, chat_url)
        cdp.check_page_health(page)
        if not args.no_model_switch:
            cdp.ensure_model_active(page, target_model=target_model)

        for c_idx, (st, bc, bab_all, chunk) in enumerate(chunks_to_run):
            target_eids = [r["episode_id"].strip() for r in chunk]
            row_map = {r["episode_id"].strip(): r for r in chunk}
            base_prompt = _build_bab_chunk_prompt_text(
                subtes=st,
                bab_code=bc,
                all_bab_rows=bab_all,
                chunk_rows=chunk,
                part_idx=1,
                total_chunks=1,
                cfg=cfg,
            )

            print(f"\n[{c_idx + 1}/{len(chunks_to_run)}] Mengisi Spec {st} / {bc}: {target_eids}")
            success = False
            last_raw = ""
            last_errors: list[str] = []

            for attempt in range(3):
                label = f"{bc}#try{attempt}" if attempt > 0 else bc
                try:
                    if attempt > 0:
                        cdp._sleep_prompt_jitter(args.delay_min, args.delay_max, reason=f"Auto-repair spec {bc} #{attempt}")
                    cdp.check_page_health(page)
                    if attempt > 0 or prompts_in_chat == 0 or prompts_in_chat >= max(1, args.new_chat_every):
                        cdp._open_new_chat(page, chat_url=chat_url)
                        prompts_in_chat = 0
                    if not args.no_model_switch:
                        cdp.ensure_model_active(page, target_model=target_model)

                    active_prompt = (
                        base_prompt
                        if attempt == 0
                        else _build_spec_repair_prompt(base_prompt, last_errors, last_raw, target_eids)
                    )
                    last_raw = cdp._send_prompt_and_wait(
                        page,
                        active_prompt,
                        label=label,
                        target_model=target_model,
                        no_model_switch=args.no_model_switch,
                        rpm_pacer=rpm_pacer,
                    )
                    prompts_in_chat += 1
                    prompts_since_break += 1
                    consecutive_runtime_errors = 0

                    parsed = _extract_spec_json(last_raw)
                    inc_raw = parsed.get("episodes")
                    if isinstance(inc_raw, list):
                        inc_list = inc_raw
                    elif isinstance(inc_raw, dict):
                        inc_list = list(inc_raw.values())
                    else:
                        raise ValueError("Field 'episodes' hilang dari JSON spec.")

                    inc_map = {
                        str(it.get("episode_id", "")).strip(): it
                        for it in inc_list
                        if isinstance(it, dict) and it.get("episode_id")
                    }

                    chunk_errors: list[str] = []
                    for eid in target_eids:
                        if eid not in inc_map:
                            chunk_errors.append(f"[{eid}] Tidak ditemukan dalam output JSON.")
                            continue
                        chunk_errors.extend(
                            validate_episode_spec(inc_map[eid], cfg, expected_row=row_map[eid], strict_content=True)
                        )

                    if chunk_errors:
                        last_errors = chunk_errors
                        print(f"  [!] Validasi spec gagal ({len(chunk_errors)} error): {chunk_errors[:3]}")
                        continue

                    # Validated cleanly -> save atomically & render MD + _ringkas.md
                    spec_data = subtes_specs[st]
                    eps_dict = dict(spec_data.get("episodes", {}))
                    for eid in target_eids:
                        entry = dict(inc_map[eid])
                        entry["spec_status"] = "APPROVED" if args.auto_approve else "DRAFT"
                        eps_dict[eid] = entry

                    ordered_eps = {
                        r["episode_id"].strip(): eps_dict[r["episode_id"].strip()]
                        for r in rows
                        if r["subtes"].strip().upper() == st and r["episode_id"].strip() in eps_dict
                    }
                    # Preserve any extra already-present keys cleanly
                    for k, v in eps_dict.items():
                        if k not in ordered_eps:
                            ordered_eps[k] = v

                    spec_data = {
                        "subtes": st,
                        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "episodes": ordered_eps,
                    }
                    subtes_specs[st] = spec_data
                    _atomic_write_json(SPECS_DIR / f"{st}.json", spec_data)
                    _atomic_write_text(SPECS_DIR / f"{st}.md", render_subtes_markdown(st, spec_data, rows))
                    _atomic_write_text(SPECS_DIR / f"{st}_ringkas.md", render_subtes_summary_markdown(st, spec_data, rows))
                    print(
                        f"  [OK] {st} {target_eids} tersimpan (status={'APPROVED' if args.auto_approve else 'DRAFT'}) "
                        f"-> {st}.json, {st}.md, {st}_ringkas.md"
                    )
                    success = True
                    break

                except cdp.SafetyRefusalException as sre:
                    print(f"[SAFETY REFUSAL] {sre}")
                    last_errors = [f"Safety refusal: {sre}"]
                    try:
                        cdp._abort_and_open_new_chat(page, chat_url=chat_url)
                        prompts_in_chat = 0
                    except Exception:
                        pass
                except cdp.QuotaLimitException as qe:
                    print(f"[LIMIT KUOTA] {qe}")
                    if args.no_wait:
                        return 2
                    session_start_time = cdp.wait_for_limit_cooldown(
                        page=page,
                        session_start_time=session_start_time,
                        cooldown_hours=args.cooldown_hours,
                        target_model=target_model,
                        chat_url=chat_url,
                        no_model_switch=args.no_model_switch,
                    )
                    prompts_in_chat = 0
                    last_errors = [f"Quota limit: {qe}"]
                except cdp.CircuitBreakerException as cbe:
                    print(f"[CIRCUIT BREAKER] {cbe}")
                    return 3
                except cdp.NetworkOfflineException as noe:
                    offline_wait = 0.0 if args.no_wait else args.offline_wait_minutes
                    if not cdp.wait_for_network_recovery(
                        page=page,
                        subbab_id=bc,
                        reason=str(noe),
                        offline_wait_minutes=offline_wait,
                        target_model=target_model,
                        chat_url=chat_url,
                        no_model_switch=args.no_model_switch,
                    ):
                        return 5
                    prompts_in_chat = 0
                    last_errors = [f"Network offline: {noe}"]
                except Exception as exc:
                    consecutive_runtime_errors += 1
                    last_errors = [str(exc)]
                    print(f"  [ERR #{consecutive_runtime_errors}/{args.max_consecutive_errors}] Attempt {attempt}: {exc}")
                    if consecutive_runtime_errors >= max(1, args.max_consecutive_errors):
                        print(f"[CIRCUIT BREAKER] {consecutive_runtime_errors} error beruntun.")
                        return 4
                    try:
                        cdp._abort_and_open_new_chat(page, chat_url=chat_url)
                        prompts_in_chat = 0
                    except Exception:
                        pass

            if not success:
                fail_path = PROJECT_ROOT / "output" / "logs" / f"spec_fail_{bc}.json"
                _atomic_write_json(fail_path, {"subtes": st, "bab": bc, "target_eids": target_eids, "errors": last_errors, "last_raw": last_raw})
                print(f"[FAIL] Gagal mengisi spec {bc}. Log: {fail_path}")
                return 1

            if c_idx < len(chunks_to_run) - 1:
                if not args.no_break and prompts_since_break >= next_break_target:
                    next_st, next_bc, _, _ = chunks_to_run[c_idx + 1]
                    bd_min, bd_max = sorted((args.break_duration_min, args.break_duration_max))
                    break_dur = random.uniform(bd_min * 60.0, bd_max * 60.0)
                    cdp.take_human_rest_break(
                        items_done=prompts_since_break,
                        break_duration_seconds=break_dur,
                        next_episode_id=f"{next_st}/{next_bc}",
                    )
                    prompts_since_break = 0
                    next_break_target = random.randint(b_min, b_max)
                    prompts_in_chat = 0
                else:
                    cdp._sleep_prompt_jitter(args.delay_min, args.delay_max, reason=f"Jeda antar chunk spec ({c_idx + 1}/{len(chunks_to_run)})")

    return 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Curriculum Spec Lock (curriculum_specs/) CLI untuk RPP Mikro UTBK Generasi 2.5."
    )
    parser.add_argument("--init-skeleton", action="store_true", help="Bangun kerangka awal {SUBTES}.json, {SUBTES}.md, & {SUBTES}_ringkas.md.")
    parser.add_argument("--force", action="store_true", help="Timpa seluruh entri saat --init-skeleton.")
    parser.add_argument("--export-prompts", action="store_true", help="Ekspor prompt per Bab (maks 4 episode/file) ke curriculum_specs/prompts/.")
    parser.add_argument("--pilot-only", action="store_true", help="Filter ekspor/CDP khusus Bab yang memuat 5 batch Pilot Test.")
    parser.add_argument("--import-and-render", action="store_true", help="Validasi ketat & gabungkan JSON spec lalu render ulang {SUBTES}.md & {SUBTES}_ringkas.md.")
    parser.add_argument("--render-summary", action="store_true", help="Render tabel audit 1 layar curriculum_specs/{SUBTES}_ringkas.md.")
    parser.add_argument("--input", type=str, default=None, help="File JSON atau respons <<<SPEC_JSON_START>>>...<<<SPEC_JSON_END>>> untuk --import-and-render.")
    parser.add_argument("--approve", action="store_true", help="Set spec_status='APPROVED' setelah validasi ketat.")
    parser.add_argument("--run-cdp", action="store_true", help="Auto-fill RPP Mikro via Playwright CDP (:9222) memakai guard 01_gen_script.py.")
    parser.add_argument("--auto-approve", action="store_true", help="Set spec_status='APPROVED' otomatis setelah validasi ketat --run-cdp (default: DRAFT).")
    parser.add_argument("--force-cdp", action="store_true", help="Regenerasi meski entri sudah valid/APPROVED pada --run-cdp.")
    parser.add_argument("--batch", type=str, default=None, help="Filter batch_id saat --run-cdp (pisah koma, mis. P05-S,P02-V).")
    parser.add_argument("--subtes", type=str, default=None, help="Target subtes (PU, PPU, PBM, PK, LBI, LBE, PM).")
    parser.add_argument("--bab", type=str, default=None, help="Opsional filter bab_code (mis. pu-01).")
    parser.add_argument("--episode", type=str, default=None, help="Target episode_id (pisah koma untuk --run-cdp, atau tunggal untuk --approve).")
    parser.add_argument("--cdp-url", type=str, default=None, help="Override CDP URL (default http://localhost:9222).")
    parser.add_argument("--chat-url", type=str, default=None, help="Override URL tab chat LLM.")
    parser.add_argument("--model", type=str, default="Neon Medium", help="Target model Gemini Web UI.")
    parser.add_argument("--no-model-switch", action="store_true", help="Nonaktifkan auto-switch model saat --run-cdp.")
    parser.add_argument("--new-chat-every", type=int, default=1, help="Buka New Chat bersih tiap N chunk spec (default: 1).")
    parser.add_argument("--delay-min", type=float, default=60.0, help="Delay jitter minimal antar chunk CDP (detik, default: 60.0).")
    parser.add_argument("--delay-max", type=float, default=180.0, help="Delay jitter maksimal antar chunk CDP (detik, default: 180.0).")
    parser.add_argument("--max-rpm", type=int, default=3, help="Batas maksimal request per menit (default: 3).")
    parser.add_argument("--break-min", type=int, default=3, help="Minimal chunk terkirim sebelum Human Rest Break (default: 3).")
    parser.add_argument("--break-max", type=int, default=6, help="Maksimal chunk terkirim sebelum Human Rest Break (default: 6).")
    parser.add_argument("--break-duration-min", type=float, default=10.0, help="Durasi minimal Human Rest Break (menit, default: 10.0).")
    parser.add_argument("--break-duration-max", type=float, default=15.0, help="Durasi maksimal Human Rest Break (menit, default: 15.0).")
    parser.add_argument("--no-break", action="store_true", help="Nonaktifkan jeda Human Rest Break berkala.")
    parser.add_argument("--cooldown-hours", type=float, default=5.0, help="Durasi auto-cooldown limit (jam, default: 5.0).")
    parser.add_argument("--offline-wait-minutes", type=float, default=60.0, help="Batas tunggu internet putus (menit, default: 60.0).")
    parser.add_argument("--max-consecutive-errors", type=int, default=3, help="Batas error runtime beruntun sebelum Circuit Breaker (default: 3).")
    parser.add_argument("--no-wait", action="store_true", help="Berhenti langsung saat limit/offline tanpa menunggu.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.init_skeleton:
        return cmd_init_skeleton(force=args.force)
    if args.export_prompts:
        return cmd_export_prompts(subtes_filter=args.subtes, pilot_only=args.pilot_only)
    if args.import_and_render:
        if not args.subtes:
            raise ValueError("--import-and-render wajib menyertakan --subtes <SUBTES>.")
        return cmd_import_and_render(subtes=args.subtes, input_path=args.input)
    if args.render_summary:
        return cmd_render_summary(subtes_filter=args.subtes)
    if args.run_cdp:
        return cmd_run_cdp(args)
    if args.approve:
        return cmd_approve(subtes=args.subtes, episode_id=args.episode, bab_code=args.bab)

    print("Pilih salah satu mode: --init-skeleton, --export-prompts, --import-and-render, --render-summary, --run-cdp, atau --approve.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
