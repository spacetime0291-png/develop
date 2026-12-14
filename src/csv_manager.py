"""Atomic CSV manager for master_produksi_v3.csv with automatic backups."""

from __future__ import annotations

import csv
import json
import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CSV_PATH = PROJECT_ROOT / "master_produksi_v3.csv"
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "prompts_config_v3.json"
BACKUP_DIR = PROJECT_ROOT / "output" / "logs" / "csv_backups"
MAX_BACKUPS = 50

REQUIRED_COLUMNS_V3 = (
    "episode_id",
    "subbab_id",
    "part_number",
    "total_parts",
    "depth_tier",
    "prioritas",
    "batch_id",
    "subtes",
    "tipe_materi",
    "pacing_profile",
    "quiz_format",
    "voice",
    "style_key",
    "judul_episode",
    "cakupan_konsep",
    "word_min",
    "word_max",
    "teaching_mode",
    "companion_sheet",
    "status_script",
    "status_math_qc",
    "status_audio",
    "status_post",
    "status_scene",
    "status_qa",
)


def load_config(config_path: Path | str | None = None) -> dict[str, Any]:
    """Load prompts_config_v3.json as a dictionary."""
    path = Path(config_path) if config_path else DEFAULT_CONFIG_PATH
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def _read_csv_with_header(csv_path: Path) -> tuple[list[str], list[dict[str, str]]]:
    """Read CSV preserving column fieldnames and row order."""
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = list(reader.fieldnames or [])
        rows = [dict(row) for row in reader]
    return fieldnames, rows


def ensure_columns(
    columns_with_defaults: dict[str, str],
    csv_path: Path | str | None = None,
    create_backup: bool = True,
) -> bool:
    """Ensure given columns exist in CSV, adding missing ones atomically with defaults."""
    path = Path(csv_path) if csv_path else DEFAULT_CSV_PATH
    fieldnames, rows = _read_csv_with_header(path)
    missing = [col for col in columns_with_defaults if col not in fieldnames]
    if not missing:
        return False

    for col in missing:
        fieldnames.append(col)
        default_val = columns_with_defaults[col]
        for row in rows:
            row.setdefault(col, default_val)

    if create_backup:
        backup_csv(path)
    _atomic_write_csv(path, fieldnames, rows)
    return True


def load_rows(csv_path: Path | str | None = None) -> list[dict[str, str]]:
    """Load all rows from master_produksi_v3.csv."""
    path = Path(csv_path) if csv_path else DEFAULT_CSV_PATH
    _, rows = _read_csv_with_header(path)
    return rows


def get_row(episode_id: str, csv_path: Path | str | None = None) -> dict[str, str] | None:
    """Return a single row by episode_id, or None if not found."""
    target = episode_id.strip()
    for row in load_rows(csv_path):
        if row.get("episode_id", "").strip() == target:
            return row
    return None


def backup_csv(csv_path: Path | str | None = None, backup_dir: Path | str | None = None) -> Path:
    """Create a timestamped backup copy of master_produksi_v3.csv and prune old backups."""
    src = Path(csv_path) if csv_path else DEFAULT_CSV_PATH
    dst_dir = Path(backup_dir) if backup_dir else BACKUP_DIR
    dst_dir.mkdir(parents=True, exist_ok=True)

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    backup_path = dst_dir / f"{src.stem}_{stamp}{src.suffix}"
    shutil.copy2(src, backup_path)

    backups = sorted(dst_dir.glob(f"{src.stem}_*{src.suffix}"))
    if len(backups) > MAX_BACKUPS:
        for old in backups[: len(backups) - MAX_BACKUPS]:
            old.unlink(missing_ok=True)

    return backup_path


def _atomic_write_csv(csv_path: Path, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    """Write CSV atomically via a .tmp file and os.replace."""
    tmp_path = csv_path.with_name(f"{csv_path.name}.tmp")
    try:
        with tmp_path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, csv_path)
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise


def update_row(
    episode_id: str,
    csv_path: Path | str | None = None,
    create_backup: bool = True,
    **fields: Any,
) -> dict[str, str]:
    """Atomically update one row identified by episode_id and return the updated row."""
    if not fields:
        raise ValueError("No fields provided to update_row().")

    path = Path(csv_path) if csv_path else DEFAULT_CSV_PATH
    fieldnames, rows = _read_csv_with_header(path)

    unknown_fields = [k for k in fields if k not in fieldnames]
    if unknown_fields:
        raise KeyError(f"Unknown CSV column(s): {unknown_fields}")

    target_id = episode_id.strip()
    target_row: dict[str, str] | None = None
    for row in rows:
        if row.get("episode_id", "").strip() == target_id:
            for key, value in fields.items():
                row[key] = str(value)
            target_row = dict(row)
            break

    if target_row is None:
        raise KeyError(f"episode_id '{episode_id}' not found in {path}")

    if create_backup:
        backup_csv(path)
    _atomic_write_csv(path, fieldnames, rows)
    return target_row


def update_batch_rows(
    batch_id: str,
    csv_path: Path | str | None = None,
    create_backup: bool = True,
    **fields: Any,
) -> list[dict[str, str]]:
    """Atomically update all rows belonging to a batch_id."""
    if not fields:
        raise ValueError("No fields provided to update_batch_rows().")

    path = Path(csv_path) if csv_path else DEFAULT_CSV_PATH
    fieldnames, rows = _read_csv_with_header(path)

    unknown_fields = [k for k in fields if k not in fieldnames]
    if unknown_fields:
        raise KeyError(f"Unknown CSV column(s): {unknown_fields}")

    updated: list[dict[str, str]] = []
    for row in rows:
        if row.get("batch_id", "").strip() == batch_id.strip():
            for key, value in fields.items():
                row[key] = str(value)
            updated.append(dict(row))

    if not updated:
        raise KeyError(f"batch_id '{batch_id}' not found in {path}")

    if create_backup:
        backup_csv(path)
    _atomic_write_csv(path, fieldnames, rows)
    return updated


def get_batch_rows(batch_id: str, csv_path: Path | str | None = None) -> list[dict[str, str]]:
    """Return all rows belonging to a specific batch_id in CSV order."""
    target = batch_id.strip()
    return [r for r in load_rows(csv_path) if r.get("batch_id", "").strip() == target]


def get_active_batches(csv_path: Path | str | None = None) -> list[str]:
    """Return ordered list of unique batch IDs in master_produksi_v3.csv."""
    seen: set[str] = set()
    active: list[str] = []
    for row in load_rows(csv_path):
        bid = row.get("batch_id", "").strip()
        if bid and bid not in seen:
            seen.add(bid)
            active.append(bid)
    return active


def _group_by_batch(rows: list[dict[str, str]]) -> dict[str, list[dict[str, str]]]:
    """Group rows by batch_id preserving original CSV order."""
    batches: dict[str, list[dict[str, str]]] = {}
    for row in rows:
        batches.setdefault(row["batch_id"].strip(), []).append(row)
    return batches


def _normalize_prioritas(prioritas: str | None) -> str | None:
    if not prioritas:
        return None
    p = prioritas.strip().upper()
    if p in ("INTI", "[INTI]"):
        return "[INTI]"
    if p in ("PENGAYAAN", "[PENGAYAAN]"):
        return "[PENGAYAAN]"
    return prioritas.strip()


def filter_rows(
    batch_id: str | None = None,
    prioritas: str | None = None,
    tipe_materi: str | None = None,
    depth_tier: str | None = None,
    subtes: str | None = None,
    teaching_mode: str | None = None,
    companion_sheet: str | None = None,
    status_filters: dict[str, tuple[str, ...]] | None = None,
    limit: int | None = None,
    csv_path: Path | str | None = None,
) -> list[dict[str, str]]:
    """Flexible filter across V3 columns and any status_* columns."""
    rows = load_rows(csv_path)
    prio_norm = _normalize_prioritas(prioritas)
    tipe_norm = tipe_materi.strip().upper() if tipe_materi else None
    tier_norm = depth_tier.strip().upper() if depth_tier else None
    subtes_norm = subtes.strip().upper() if subtes else None
    mode_norm = teaching_mode.strip().upper() if teaching_mode else None
    comp_norm = companion_sheet.strip().upper() if companion_sheet else None

    result: list[dict[str, str]] = []
    for row in rows:
        if batch_id and row.get("batch_id", "").strip() != batch_id.strip():
            continue
        if prio_norm and row.get("prioritas", "").strip() != prio_norm:
            continue
        if tipe_norm and row.get("tipe_materi", "").strip().upper() != tipe_norm:
            continue
        if tier_norm and row.get("depth_tier", "").strip().upper() != tier_norm:
            continue
        if subtes_norm and row.get("subtes", "").strip().upper() != subtes_norm:
            continue
        if mode_norm and row.get("teaching_mode", "").strip().upper() != mode_norm:
            continue
        if comp_norm and row.get("companion_sheet", "").strip().upper() != comp_norm:
            continue
        if status_filters:
            matched = True
            for col, allowed in status_filters.items():
                if row.get(col, "").strip() not in allowed:
                    matched = False
                    break
            if not matched:
                continue
        result.append(row)
        if limit is not None and len(result) >= limit:
            break
    return result


def get_pending_scripts(
    batch_id: str | None = None,
    prioritas: str | None = None,
    tipe_materi: str | None = None,
    depth_tier: str | None = None,
    limit: int | None = None,
    csv_path: Path | str | None = None,
    include_failed: bool = False,
) -> list[dict[str, str]]:
    """Return rows with status_script == 'TODO' (or also 'SCRIPT_FAIL' when include_failed=True)."""
    allowed_statuses = ("TODO", "SCRIPT_FAIL") if include_failed else ("TODO",)
    return filter_rows(
        batch_id=batch_id,
        prioritas=prioritas,
        tipe_materi=tipe_materi,
        depth_tier=depth_tier,
        status_filters={"status_script": allowed_statuses},
        limit=limit,
        csv_path=csv_path,
    )


def count_statuses(
    status_col: str = "status_script",
    batch_id: str | None = None,
    prioritas: str | None = None,
    tipe_materi: str | None = None,
    csv_path: Path | str | None = None,
) -> dict[str, int]:
    """Return counts of values for a status_* column optionally filtered by batch_id/prioritas/tipe_materi."""
    rows = filter_rows(
        batch_id=batch_id,
        prioritas=prioritas,
        tipe_materi=tipe_materi,
        csv_path=csv_path,
    )
    counts: dict[str, int] = {}
    for row in rows:
        status = row.get(status_col, "").strip() or "UNKNOWN"
        counts[status] = counts.get(status, 0) + 1
    return counts


def count_script_statuses(
    batch_id: str | None = None,
    prioritas: str | None = None,
    tipe_materi: str | None = None,
    csv_path: Path | str | None = None,
) -> dict[str, int]:
    """Return counts of status_script values."""
    return count_statuses(
        status_col="status_script",
        batch_id=batch_id,
        prioritas=prioritas,
        tipe_materi=tipe_materi,
        csv_path=csv_path,
    )


def _summarize_batch(batch_id: str, batch_rows: list[dict[str, str]]) -> dict[str, Any]:
    """Build summary metadata dictionary for a V3 batch."""
    first = batch_rows[0]
    word_min_total = sum(int(r.get("word_min", "0") or 0) for r in batch_rows)
    word_max_total = sum(int(r.get("word_max", "0") or 0) for r in batch_rows)
    return {
        "batch_id": batch_id,
        "prioritas": first.get("prioritas", ""),
        "subtes": first.get("subtes", ""),
        "voice": first.get("voice", ""),
        "style_key": first.get("style_key", ""),
        "word_min_total": word_min_total,
        "word_max_total": word_max_total,
        "max_words_total": word_max_total,
        "rows": batch_rows,
    }


def get_ready_batches_for_tts(
    batch_id: str | None = None,
    prioritas: str | None = None,
    require_math_qc: bool = True,
    csv_path: Path | str | None = None,
) -> list[dict[str, Any]]:
    """Return batches whose scripts (and optionally Math QC) are ready and audio is pending."""
    rows = load_rows(csv_path)
    batches = _group_by_batch(rows)
    prio_norm = _normalize_prioritas(prioritas)

    ready: list[dict[str, Any]] = []
    for bid, b_rows in batches.items():
        if batch_id and bid != batch_id.strip():
            continue
        if prio_norm and b_rows[0].get("prioritas", "").strip() != prio_norm:
            continue

        scripts_ok = all(r.get("status_script", "").strip() in ("SCRIPT_OK", "DONE") for r in b_rows)
        math_ok = True
        if require_math_qc:
            math_ok = all(r.get("status_math_qc", "").strip() in ("MATH_OK", "NA", "DONE") for r in b_rows)
        needs_tts = any(r.get("status_audio", "").strip() in ("TODO", "AUDIO_CHECK") for r in b_rows)
        if scripts_ok and math_ok and needs_tts:
            ready.append(_summarize_batch(bid, b_rows))

    return ready


def get_ready_batches_for_post(
    batch_id: str | None = None,
    prioritas: str | None = None,
    csv_path: Path | str | None = None,
) -> list[dict[str, Any]]:
    """Return batches ready for offline audio pacing/post-production."""
    rows = load_rows(csv_path)
    batches = _group_by_batch(rows)
    prio_norm = _normalize_prioritas(prioritas)

    ready: list[dict[str, Any]] = []
    for bid, b_rows in batches.items():
        if batch_id and bid != batch_id.strip():
            continue
        if prio_norm and b_rows[0].get("prioritas", "").strip() != prio_norm:
            continue

        audio_ready = all(r.get("status_audio", "").strip() == "RAW_DONE" for r in b_rows)
        post_pending = any(r.get("status_post", "").strip() != "DONE" for r in b_rows)
        if audio_ready and post_pending:
            ready.append(_summarize_batch(bid, b_rows))

    return ready
