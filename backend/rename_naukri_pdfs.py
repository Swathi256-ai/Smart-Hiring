"""
Utility script to remove the leading 'Naukri_' (or 'Naukri ' ) prefix from
downloaded PDF filenames and store them in a target folder.

By default it reads from the `app` folder and writes to `output_pdfs` next to
this script. You can point it to any directory containing the downloaded PDFs
and any output directory:

    python rename_naukri_pdfs.py                           # ./app -> ./output_pdfs
    python rename_naukri_pdfs.py --dir app                 # explicit input dir
    python rename_naukri_pdfs.py --dir .\\app --out output_pdfs
"""

from __future__ import annotations

import argparse
from pathlib import Path

PREFIXES = ("Naukri_", "Naukri ")


def rename_pdfs(source_dir: Path, output_dir: Path) -> None:
    if not source_dir.is_dir():
        raise FileNotFoundError(f"Source directory not found: {source_dir}")

    output_dir.mkdir(parents=True, exist_ok=True)

    for path in source_dir.iterdir():
        if path.is_file() and path.suffix.lower() == ".pdf":
            original_name = path.name
            stripped = _strip_prefix(original_name)

            target = output_dir / stripped
            if target.exists():
                print(f"Skip (target exists): {path.name} -> {target.name}")
            else:
                print(f"Moving: {path.name} -> {target}")
                path.rename(target)


def _strip_prefix(filename: str) -> str:
    for prefix in PREFIXES:
        if filename.startswith(prefix):
            return filename[len(prefix) :]
    return filename


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Remove leading 'Naukri_' prefix and move PDFs to output dir."
    )
    parser.add_argument(
        "--dir",
        default="app",
        type=Path,
        help="Directory to scan for PDFs (default: ./app).",
    )
    parser.add_argument(
        "--out",
        default="output_pdfs",
        type=Path,
        help="Directory to store renamed PDFs (default: ./output_pdfs).",
    )
    args = parser.parse_args()
    rename_pdfs(args.dir, args.out)


if __name__ == "__main__":
    main()

