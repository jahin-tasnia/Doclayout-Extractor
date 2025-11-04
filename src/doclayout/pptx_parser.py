from __future__ import annotations
from pathlib import Path
from typing import List
from docling.document_converter import DocumentConverter
from .models import DocumentLayout, TextSpan, Table, TableCell, Figure
from .utils import bbox_from_provenance
import pandas as pd


def parse_pptx(pptx_path: str | Path) -> DocumentLayout:
    pptx_path = Path(pptx_path)
    converter = DocumentConverter()
    conv_res = converter.convert(str(pptx_path))
    doc = conv_res.document

    text_spans: List[TextSpan] = []
    tables: List[Table] = []
    figures: List[Figure] = []

    # Text items
    for item in getattr(doc, "texts", []):
        text = getattr(item, "text", "")
        if not text.strip():
            continue
        prov_list = getattr(item, "prov", [])
        prov = prov_list[0] if prov_list else None
        bbox = bbox_from_provenance(prov)
        page_no = bbox.page if bbox is not None else 1
        text_spans.append(TextSpan(page=page_no, text=text, bbox=bbox))

    # Tables
    for table in getattr(doc, "tables", []):
        prov_list = getattr(table, "prov", [])
        prov = prov_list[0] if prov_list else None
        bbox = bbox_from_provenance(prov)
        page_no = bbox.page if bbox is not None else 1

        df: pd.DataFrame = table.export_to_dataframe()
        n_rows, n_cols = df.shape

        cells: List[TableCell] = []
        for r_idx in range(n_rows):
            for c_idx in range(n_cols):
                val = df.iat[r_idx, c_idx]
                txt = "" if val is None else str(val)
                cells.append(TableCell(row=r_idx, col=c_idx, text=txt))

        tables.append(
            Table(
                page=page_no,
                bbox=bbox,
                n_rows=n_rows,
                n_cols=n_cols,
                cells=cells,
            )
        )

    # Figures (shapes, images on slides)
    for pic in getattr(doc, "pictures", []):
        prov_list = getattr(pic, "prov", [])
        prov = prov_list[0] if prov_list else None
        bbox = bbox_from_provenance(prov)
        page_no = bbox.page if bbox is not None else 1

        caption = None
        for attr_name in ("caption", "alt_text", "title", "text"):
            val = getattr(pic, attr_name, None)
            if val:
                caption = str(val)
                break

        kind = "figure"
        if caption:
            lower = caption.lower()
            if any(
                kw in lower
                for kw in [
                    "chart",
                    "graph",
                    "plot",
                    "bar chart",
                    "line chart",
                    "pie chart",
                ]
            ):
                kind = "chart"

        figures.append(
            Figure(
                page=page_no,
                bbox=bbox,
                caption=caption,
                kind=kind,
            )
        )

    return DocumentLayout(
        path=str(pptx_path),
        text_spans=text_spans,
        tables=tables,
        figures=figures,
    )
