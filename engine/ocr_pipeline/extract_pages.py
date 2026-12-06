"""Extract original page images from source/original.pdf (lossless raw JPEG extraction)."""
import argparse
import json
from pathlib import Path
import fitz

ROOT = Path(r"C:\Users\고보민\Downloads\antigravity\foundation\textbook-blueprint")
PDF_PATH = ROOT / "source" / "original.pdf"
OUT_DIR = ROOT / "assets" / "original_pages"


def extract_pages(page_numbers: list[int]) -> list[dict]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(PDF_PATH)
    results = []
    for p in page_numbers:
        if p < 1 or p > len(doc):
            raise ValueError(f"Page {p} out of range 1..{len(doc)}")
        page = doc[p - 1]
        imgs = page.get_images(full=True)
        xref = imgs[0][0]
        base_img = doc.extract_image(xref)
        ext = base_img["ext"]
        out_path = OUT_DIR / f"pdf_{p:03d}.{ext}"
        out_path.write_bytes(base_img["image"])
        results.append({
            "physical_pdf_page": p,
            "page_id": f"LF_G1_PDF_{p:03d}",
            "file_path": str(out_path.relative_to(ROOT)).replace("\\", "/"),
            "width_px": base_img["width"],
            "height_px": base_img["height"],
            "ext": ext,
        })
    doc.close()
    return results


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pages", type=str, help="Comma-separated page numbers or 'all'", required=True)
    args = parser.parse_args()
    if args.pages.strip().lower() == "all":
        doc = fitz.open(PDF_PATH)
        pages = list(range(1, len(doc) + 1))
        doc.close()
    else:
        pages = [int(x.strip()) for x in args.pages.split(",") if x.strip()]
    res = extract_pages(pages)
    print(json.dumps({"extracted_count": len(res), "pages": [r["physical_pdf_page"] for r in res]}, indent=2))


if __name__ == "__main__":
    main()
