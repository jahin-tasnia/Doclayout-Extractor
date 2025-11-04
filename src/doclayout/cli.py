from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .pipeline import extract_layout


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Extract text+coordinates, tables, and figures using Docling."
    )
    parser.add_argument("input", help="Path to PDF/DOCX/PPTX file")
    parser.add_argument(
        "-o",
        "--output",
        help="Path to output JSON (defaults to stdout)",
        default=None,
    )

    args = parser.parse_args(argv)
    input_path = Path(args.input)

    layout = extract_layout(input_path)
    json_str = layout.to_json(indent=2)

    if args.output:
        out_path = Path(args.output)
        out_path.write_text(json_str, encoding="utf-8")
    else:
        sys.stdout.write(json_str + "\n")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
