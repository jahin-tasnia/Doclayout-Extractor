from __future__ import annotations
from pathlib import Path
from typing import List
import pandas as pd
from docling_core.types.doc.page import TextCellUnit
from docling_parse.pdf_parser import DoclingPdfParser, PdfDocument
from docling.document_converter import DocumentConverter
from .models import DocumentLayout, TextSpan, Table, TableCell, Figure
from .utils import parse_docling_parse_rect, bbox_from_provenance


def _extract_text_spans_pdf(pdf_path: Path) -> List[TextSpan]:
    parser = DoclingPdfParser()
    pdf_doc: PdfDocument = parser.load(path_or_stream=str(pdf_path))

    spans: List[TextSpan] = []

    for page_no, pred_page in pdf_doc.iterate_pages():
        for word in pred_page.iterate_cells(unit_type=TextCellUnit.WORD):
            bbox = parse_docling_parse_rect(word.rect, page_no=page_no)
            text = getattr(word, "text", "")
            if not text.strip():
                continue
            spans.append(TextSpan(page=page_no, text=text, bbox=bbox))

    return spans


def _extract_tables_and_figures_pdf(pdf_path: Path) -> tuple[List[Table], List[Figure]]:
    converter = DocumentConverter()
    conv_res = converter.convert(str(pdf_path))
    doc = conv_res.document

    tables: List[Table] = []
    figures: List[Figure] = []

    # Tables
    for table in getattr(doc, "tables", []):
        prov_list = getattr(table, "prov", [])
        prov = prov_list[0] if prov_list else None
        bbox = bbox_from_provenance(prov)
        page_no = bbox.page if bbox is not None else 1

        # table.export_to_dataframe() -> pandas DataFrame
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

    # Figures (including charts as a subtype)
    for pic in getattr(doc, "pictures", []):
        prov_list = getattr(pic, "prov", [])
        prov = prov_list[0] if prov_list else None
        bbox = bbox_from_provenance(prov)
        page_no = bbox.page if bbox is not None else 1

        # Try to get a caption / label if present
        caption = None
        for attr_name in ("caption", "alt_text", "title", "text"):
            val = getattr(pic, attr_name, None)
            if val:
                caption = str(val)
                break

        # Heuristic: classify chart vs generic figure based on caption keywords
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

    return tables, figures


def parse_pdf(pdf_path: str | Path) -> DocumentLayout:
    """
    Parse a digital (non-scanned) PDF:
      - Text spans with word-level coordinates (docling-parse)
      - Tables & figures with bounding boxes (Docling)
    """
    pdf_path = Path(pdf_path)
    text_spans = _extract_text_spans_pdf(pdf_path)
    tables, figures = _extract_tables_and_figures_pdf(pdf_path)

    return DocumentLayout(
        path=str(pdf_path),
        text_spans=text_spans,
        tables=tables,
        figures=figures,
    )
