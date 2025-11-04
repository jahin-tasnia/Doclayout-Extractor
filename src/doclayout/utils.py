from __future__ import annotations
import re
from typing import Optional, Any
from .models import BBox

_FLOAT = r"[-+]?\d*\.\d+|\d+"

_RECT_PATTERN = re.compile(
    rf"r_x0=(?P<x0>{_FLOAT}).*?"
    rf"r_y0=(?P<y0>{_FLOAT}).*?"
    rf"r_x1=(?P<x1>{_FLOAT}).*?"
    rf"r_y1=(?P<y1>{_FLOAT}).*?"
    rf"r_x2=(?P<x2>{_FLOAT}).*?"
    rf"r_y2=(?P<y2>{_FLOAT}).*?"
    rf"r_x3=(?P<x3>{_FLOAT}).*?"
    rf"r_y3=(?P<y3>{_FLOAT}).*?"
    r"coord_origin=.*?(BOTTOMLEFT|TOPLEFT)",
    re.DOTALL,
)


def parse_docling_parse_rect(rect: Any, page_no: int) -> Optional[BBox]:
    """
    Parse the string representation of docling-parse's word.rect.

    Example format (from docs):
    r_x0=302.497 r_y0=324.897 r_x1=320.43 ... coord_origin=<CoordOrigin.BOTTOMLEFT: 'BOTTOMLEFT'>
    We'll compute the enclosing bbox from the four points.

    Returns a BBox or None if parsing fails.
    """
    s = str(rect)
    m = _RECT_PATTERN.search(s)
    if not m:
        return None

    x_vals = [
        float(m.group("x0")),
        float(m.group("x1")),
        float(m.group("x2")),
        float(m.group("x3")),
    ]
    y_vals = [
        float(m.group("y0")),
        float(m.group("y1")),
        float(m.group("y2")),
        float(m.group("y3")),
    ]

    l = min(x_vals)
    r = max(x_vals)
    b = min(y_vals)
    t = max(y_vals)

    # coord_origin is at the end of the pattern
    coord_origin = "BOTTOMLEFT" if "BOTTOMLEFT" in s else "TOPLEFT"
    return BBox(page=page_no, l=l, t=t, r=r, b=b, coord_origin=coord_origin)


def bbox_from_provenance(prov: Any) -> Optional[BBox]:
    """
    Convert Docling provenance (prov) with a BoundingBox into our BBox.
    We expect prov.bbox to have attributes l, t, r, b, coord_origin, as per docling_core.
    """
    if prov is None:
        return None

    bbox = getattr(prov, "bbox", None)
    if bbox is None:
        return None

    page_no = getattr(prov, "page_no", 1) or 1

    l = getattr(bbox, "l", None)
    t = getattr(bbox, "t", None)
    r = getattr(bbox, "r", None)
    b = getattr(bbox, "b", None)
    coord_origin = str(getattr(bbox, "coord_origin", "BOTTOMLEFT"))

    if None in (l, t, r, b):
        return None

    return BBox(
        page=page_no,
        l=float(l),
        t=float(t),
        r=float(r),
        b=float(b),
        coord_origin=coord_origin,
    )
