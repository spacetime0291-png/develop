"""Sinkronisasi dua arah file teks ringan antara pabrik video lokal (d:\\audio final) dan repo teks (d:\\develop\\video\\).

HANYA menyinkronkan file teks ringan:
  - RANCANGAN_VIDEO_V4.md
  - master_produksi_v4.csv (serta legacy master_produksi_v3.csv jika ada)
  - remotion_contract/ (schema.ts & showcase_v41.scene.json)
  - video/scripts/*.v4.json (serta legacy output/scripts_json/)
  - video/scenes/*.scene.json (serta legacy output/web_deploy/lessons/*/scene.json)
  - curriculum_specs/ (teks: .json, .md, .txt, .yaml, .yml, .csv)

MEMBLOKIR TEGAS seluruh file biner media (.mp3, .wav, .mp4, .mov, .webp, .png, dll.).
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

def _detect_roots() -> tuple[Path, Path]:
    here = Path(__file__).resolve()
    if here.parent.name.lower() == "video":
        return Path(r"d:\audio final"), here.parent
    return here.parent.parent, Path(r"d:\develop\video")


AUDIO_FINAL_ROOT, DEVELOP_VIDEO_ROOT = _detect_roots()

ALLOWED_TEXT_EXTS = frozenset({".json", ".md", ".txt", ".csv", ".yaml", ".yml", ".ts"})
BLOCKED_BINARY_EXTS = frozenset(
    {
        ".mp3",
        ".wav",
        ".m4a",
        ".aac",
        ".ogg",
        ".flac",
        ".mp4",
        ".mov",
        ".mkv",
        ".webm",
        ".avi",
        ".webp",
        ".png",
        ".jpg",
        ".jpeg",
        ".gif",
        ".ico",
        ".woff",
        ".woff2",
        ".ttf",
        ".pdf",
        ".zip",
        ".exe",
        ".pyc",
    }
)


def _is_allowed_text(path: Path) -> bool:
    ext = path.suffix.lower()
    if ext in BLOCKED_BINARY_EXTS:
        return False
    return ext in ALLOWED_TEXT_EXTS


def _copy_if_different(src: Path, dst: Path, dry_run: bool, stats: dict[str, int]) -> None:
    if not _is_allowed_text(src):
        stats["blocked"] += 1
        return
    if dst.exists() and src.read_bytes() == dst.read_bytes():
        stats["unchanged"] += 1
        return
    stats["copied"] += 1
    action = "[DRY-RUN] COPY" if dry_run else "COPY"
    print(f"{action}: {src} -> {dst}")
    if not dry_run:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)


def _sync_v4_artifacts(src_root: Path, dst_root: Path, dry_run: bool, stats: dict[str, int]) -> None:
    """Sync v4.1 shared text artifacts between src_root and dst_root."""
    # Single root files
    for fname in ("RANCANGAN_VIDEO_V4.md", "PROMPT_VIDEO.md", "PETA_SAMPEL_VIDEO_IDENTIK.md", "master_produksi_v4.csv"):
        f_src = src_root / fname
        if f_src.is_file():
            _copy_if_different(f_src, dst_root / fname, dry_run, stats)

    # video/scripts/*.v4.json
    scripts_v4_src = src_root / "scripts"
    scripts_v4_dst = dst_root / "scripts"
    if scripts_v4_src.is_dir():
        for p in sorted(scripts_v4_src.glob("*.v4.json")):
            if p.is_file():
                _copy_if_different(p, scripts_v4_dst / p.name, dry_run, stats)

    # video/scenes/*.scene.json
    scenes_v4_src = src_root / "scenes"
    scenes_v4_dst = dst_root / "scenes"
    if scenes_v4_src.is_dir():
        for p in sorted(scenes_v4_src.glob("*.scene.json")):
            if p.is_file():
                _copy_if_different(p, scenes_v4_dst / p.name, dry_run, stats)


def push_to_develop(dry_run: bool) -> dict[str, int]:
    stats = {"copied": 0, "unchanged": 0, "blocked": 0}

    # 1. v4.1 doc + csv + scripts/*.v4.json + scenes/*.scene.json
    _sync_v4_artifacts(AUDIO_FINAL_ROOT / "video", DEVELOP_VIDEO_ROOT, dry_run, stats)
    # Also check root-level master_produksi_v4.csv / RANCANGAN_VIDEO_V4.md / PROMPT_VIDEO.md / PETA_SAMPEL_VIDEO_IDENTIK.md if stored at root
    for fname in ("RANCANGAN_VIDEO_V4.md", "PROMPT_VIDEO.md", "PETA_SAMPEL_VIDEO_IDENTIK.md", "master_produksi_v4.csv"):
        root_file = AUDIO_FINAL_ROOT / fname
        if root_file.is_file():
            _copy_if_different(root_file, DEVELOP_VIDEO_ROOT / fname, dry_run, stats)

    # 2. remotion_contract/ (schema.ts & showcase_v41.scene.json)
    contract_pairs = [
        (AUDIO_FINAL_ROOT / "remotion_web" / "src" / "schema.ts", DEVELOP_VIDEO_ROOT / "remotion_contract" / "schema.ts"),
        (
            AUDIO_FINAL_ROOT / "remotion_web" / "src" / "mocks" / "showcase_v41.scene.json",
            DEVELOP_VIDEO_ROOT / "remotion_contract" / "showcase_v41.scene.json",
        ),
    ]
    for src, dst in contract_pairs:
        if src.is_file():
            _copy_if_different(src, dst, dry_run, stats)

    # 3. Legacy master_produksi_v3.csv
    csv_src = AUDIO_FINAL_ROOT / "master_produksi_v3.csv"
    if csv_src.is_file():
        _copy_if_different(csv_src, DEVELOP_VIDEO_ROOT / "master_produksi_v3.csv", dry_run, stats)

    # 4. curriculum_specs/
    specs_src = AUDIO_FINAL_ROOT / "curriculum_specs"
    specs_dst = DEVELOP_VIDEO_ROOT / "curriculum_specs"
    if specs_src.is_dir():
        for p in sorted(specs_src.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(specs_src)
            _copy_if_different(p, specs_dst / rel, dry_run, stats)

    # 5. Legacy output/scripts_json/ -> video/scripts/
    scripts_src = AUDIO_FINAL_ROOT / "output" / "scripts_json"
    scripts_dst = DEVELOP_VIDEO_ROOT / "scripts"
    if scripts_src.is_dir():
        for p in sorted(scripts_src.rglob("*")):
            if not p.is_file() or p.name.startswith("."):
                continue
            rel = p.relative_to(scripts_src)
            _copy_if_different(p, scripts_dst / rel, dry_run, stats)

    # 6. Legacy scene.json per episode -> video/scenes/<ep>.scene.json
    lessons_src = AUDIO_FINAL_ROOT / "output" / "web_deploy" / "lessons"
    scenes_dst = DEVELOP_VIDEO_ROOT / "scenes"
    if lessons_src.is_dir():
        for p in sorted(lessons_src.glob("*/scene.json")):
            if p.is_file():
                ep_id = p.parent.name
                _copy_if_different(p, scenes_dst / f"{ep_id}.scene.json", dry_run, stats)

    return stats


def pull_from_develop(dry_run: bool) -> dict[str, int]:
    stats = {"copied": 0, "unchanged": 0, "blocked": 0}

    # 1. v4.1 doc + csv + scripts/*.v4.json + scenes/*.scene.json -> d:\audio final\video\
    _sync_v4_artifacts(DEVELOP_VIDEO_ROOT, AUDIO_FINAL_ROOT / "video", dry_run, stats)

    # 2. remotion_contract/ -> d:\audio final\video\remotion_contract\
    contract_src = DEVELOP_VIDEO_ROOT / "remotion_contract"
    contract_dst = AUDIO_FINAL_ROOT / "video" / "remotion_contract"
    if contract_src.is_dir():
        for p in sorted(contract_src.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(contract_src)
            _copy_if_different(p, contract_dst / rel, dry_run, stats)

    # 3. Legacy master_produksi_v3.csv
    csv_src = DEVELOP_VIDEO_ROOT / "master_produksi_v3.csv"
    if csv_src.is_file():
        _copy_if_different(csv_src, AUDIO_FINAL_ROOT / "master_produksi_v3.csv", dry_run, stats)

    # 4. curriculum_specs/
    specs_src = DEVELOP_VIDEO_ROOT / "curriculum_specs"
    specs_dst = AUDIO_FINAL_ROOT / "curriculum_specs"
    if specs_src.is_dir():
        for p in sorted(specs_src.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(specs_src)
            _copy_if_different(p, specs_dst / rel, dry_run, stats)

    # 5. Legacy video/scripts/ (non-.v4.json) -> output/scripts_json/
    scripts_src = DEVELOP_VIDEO_ROOT / "scripts"
    scripts_dst = AUDIO_FINAL_ROOT / "output" / "scripts_json"
    if scripts_src.is_dir():
        for p in sorted(scripts_src.rglob("*")):
            if not p.is_file() or p.name.startswith(".") or p.name.endswith(".v4.json"):
                continue
            rel = p.relative_to(scripts_src)
            _copy_if_different(p, scripts_dst / rel, dry_run, stats)

    # 6. Legacy video/scenes/<ep>.scene.json -> output/web_deploy/lessons/<ep>/scene.json (if legacy dir exists)
    scenes_src = DEVELOP_VIDEO_ROOT / "scenes"
    lessons_dst = AUDIO_FINAL_ROOT / "output" / "web_deploy" / "lessons"
    if scenes_src.is_dir() and lessons_dst.is_dir():
        for p in sorted(scenes_src.glob("*.scene.json")):
            if p.is_file():
                ep_id = p.name[: -len(".scene.json")]
                _copy_if_different(p, lessons_dst / ep_id / "scene.json", dry_run, stats)

    return stats


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Sinkronisasi file teks ringan antara d:\\audio final <-> d:\\develop\\video\\"
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--push-to-develop", action="store_true", help="Salin dari d:\\audio final ke d:\\develop\\video\\")
    mode.add_argument("--pull-from-develop", action="store_true", help="Salin dari d:\\develop\\video\\ ke d:\\audio final")
    parser.add_argument("--dry-run", action="store_true", help="Simulasi tanpa menyalin file")
    args = parser.parse_args()

    if args.push_to_develop:
        stats = push_to_develop(args.dry_run)
        direction = "PUSH -> d:\\develop\\video\\"
    else:
        stats = pull_from_develop(args.dry_run)
        direction = "PULL <- d:\\develop\\video\\"

    prefix = "[DRY-RUN] " if args.dry_run else ""
    print(
        f"{prefix}[SYNC SELESAI] {direction} | copied={stats['copied']}, unchanged={stats['unchanged']}, blocked={stats['blocked']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
