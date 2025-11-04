from __future__ import annotations
from pathlib import Path
from .models import DocumentLayout
from .pdf_parser import parse_pdf
from .docx_parser import parse_docx
from .pptx_parser import parse_pptx


def extract_layout(path: str | Path) -> DocumentLayout:
    """
    High-level function:
      - Detects extension
      - Calls appropriate parser
      - Returns DocumentLayout
    """
    path = Path(path)
    suffix = path.suffix.lower()

    if suffix == ".pdf":
        return parse_pdf(path)
    elif suffix in (".docx", ".doc"):
        return parse_docx(path)
    elif suffix in (".pptx", ".ppt"):
        return parse_pptx(path)
    else:
        raise ValueError(f"Unsupported file type: {suffix}")
