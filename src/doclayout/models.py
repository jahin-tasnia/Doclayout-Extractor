from __future__ import annotations
from dataclasses import dataclass, asdict, field
from typing import List, Optional, Any
import json


@dataclass
class BBox:
    """
    Simple bounding box using Docling's l/t/r/b convention.

    page:      1-based page index (if known)
    l, t, r, b: coordinates in PDF units (float) with the same origin as Docling
    coord_origin: e.g. 'BOTTOMLEFT' or 'TOPLEFT'
    """

    page: int
    l: float
    t: float
    r: float
    b: float
    coord_origin: str = "BOTTOMLEFT"


@dataclass
class TextSpan:
    page: int
    text: str
    bbox: Optional[BBox]


@dataclass
class TableCell:
    row: int
    col: int
    text: str


@dataclass
class Table:
    page: int
    bbox: Optional[BBox]
    n_rows: int
    n_cols: int
    cells: List[TableCell] = field(default_factory=list)


@dataclass
class Figure:
    page: int
    bbox: Optional[BBox]
    caption: Optional[str] = None
    kind: str = "figure"  # e.g. "figure" or "chart" kaj kre


@dataclass
class DocumentLayout:
    """
    Unified layout result for any document.

    - text_spans: word-level text + coordinates (PDF via docling-parse, DOCX/PPTX if prov+bbox available)
    - tables: detected tables with bounding boxes + cell contents
    - figures: pictures/charts with bounding boxes
    """

    path: str
    text_spans: List[TextSpan] = field(default_factory=list)
    tables: List[Table] = field(default_factory=list)
    figures: List[Figure] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)
