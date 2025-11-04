from pathlib import Path
from doclayout import extract_layout


def run_demo():
    # Point to the PDF in the examples folder
    input_path = Path("examples") / "sample.pdf"

    layout = extract_layout(input_path)

    print("Text spans:", len(layout.text_spans))
    print("Tables:", len(layout.tables))
    print("Figures:", len(layout.figures))

    # Save full JSON
    out_path = Path("examples") / "layout.json"
    out_path.write_text(layout.to_json(indent=2), encoding="utf-8")
    print(f"Saved JSON to {out_path}")


if __name__ == "__main__":
    run_demo()
