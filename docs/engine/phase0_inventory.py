"""PHASE 0: Original PDF Integrity Audit & 270-Page Inventory Builder."""
import csv
import datetime
import hashlib
import json
import os
from pathlib import Path
import fitz  # PyMuPDF

ROOT = Path(r"C:\Users\고보민\Downloads\antigravity\foundation\textbook-blueprint")
PDF_PATH = ROOT / "source" / "original.pdf"
ORIGINAL_FILE_NAME = "Language Fundamentals Grade 1.pdf"

PT_TO_MM = 25.4 / 72.0

# Provisional TOC unit ranges from TEXTBOOK_BLUEPRINT_v2.0.md Section 2-2 & 2-3
SECTION_RANGES = [
    ("FRONT_MATTER", 1, 10),
    ("MAIN_CONTENT", 11, 214),
    ("ANSWER_KEY", 215, 264),
    ("DAILY_LANGUAGE_REVIEW_SAMPLE", 265, 270),
]

PROVISIONAL_UNITS = [
    ("HANDWRITING", "Handwriting", 11, 15),
    ("NOUNS", "Nouns", 16, 38),
    ("ADJECTIVES", "Adjectives", 39, 60),
    ("PRONOUNS", "Pronouns", 61, 74),
    ("VERBS", "Verbs", 75, 91),
    ("UNASSIGNED_GAP", "To Be Verified (p.92)", 92, 92),
    ("ADVERBS", "Adverbs", 93, 96),
    ("PREPOSITIONS", "Prepositions", 97, 101),
    ("SENTENCES", "Sentences", 102, 127),
    ("CAPITALIZATION", "Capitalization", 128, 141),
    ("PUNCTUATION", "Punctuation", 142, 160),
    ("USAGE", "Usage", 161, 165),
    ("VOCABULARY", "Vocabulary", 166, 214),
]


def classify_section(page_num: int) -> str:
    for sec_id, start, end in SECTION_RANGES:
        if start <= page_num <= end:
            return sec_id
    return "UNKNOWN"


def classify_provisional_unit(page_num: int) -> tuple[str, str]:
    if page_num == 1:
        return ("COVER", "Cover")
    if 2 <= page_num <= 5:
        return ("TABLE_OF_CONTENTS", "Contents")
    if 6 <= page_num <= 7:
        return ("CCSS_INDEX", "Common Core Language Standards")
    if 8 <= page_num <= 10:
        return ("INTRODUCTION", "Introduction & How to Use")
    if 215 <= page_num <= 264:
        return ("ANSWER_KEY", "Answer Key")
    if 265 <= page_num <= 270:
        return ("DAILY_LANGUAGE_REVIEW", "Daily Language Review Sample")
    for uid, uname, start, end in PROVISIONAL_UNITS:
        if start <= page_num <= end:
            return (uid, uname)
    return ("UNKNOWN", "Unknown")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
    file_size = PDF_PATH.stat().st_size
    file_sha256 = sha256_file(PDF_PATH)

    doc = fitz.open(PDF_PATH)
    total_pages = len(doc)
    pdf_meta = doc.metadata or {}

    inventory_rows = []
    anomalies = []
    page_sizes_pt = set()
    image_sizes_px = set()
    image_exts = set()
    text_layer_pages = 0

    for idx in range(total_pages):
        phys_page = idx + 1
        page = doc[idx]
        rect = page.rect
        w_pt = round(rect.width, 2)
        h_pt = round(rect.height, 2)
        w_mm = round(rect.width * PT_TO_MM, 2)
        h_mm = round(rect.height * PT_TO_MM, 2)
        page_sizes_pt.add((w_pt, h_pt))

        text_len = len(page.get_text("text").strip())
        has_text_layer = text_len > 0
        if has_text_layer:
            text_layer_pages += 1

        imgs = page.get_images(full=True)
        img_count = len(imgs)
        img_w = img_h = 0
        img_ext = ""
        img_cs = ""
        dpi_x = dpi_y = None
        if img_count >= 1:
            xref = imgs[0][0]
            base_img = doc.extract_image(xref)
            img_w = base_img.get("width", 0)
            img_h = base_img.get("height", 0)
            img_ext = base_img.get("ext", "")
            img_cs = str(base_img.get("colorspace", ""))
            image_sizes_px.add((img_w, img_h))
            image_exts.add(img_ext)
            if w_pt > 0 and h_pt > 0:
                dpi_x = round(img_w / (w_pt / 72.0), 1)
                dpi_y = round(img_h / (h_pt / 72.0), 1)

        if img_count != 1:
            anomalies.append({
                "physical_pdf_page": phys_page,
                "type": "unexpected_image_count",
                "detail": f"image_count={img_count}",
            })
        if (w_pt, h_pt) != (566.4, 778.8):
            anomalies.append({
                "physical_pdf_page": phys_page,
                "type": "non_standard_page_size",
                "detail": f"{w_pt}x{h_pt} pt",
            })

        section_id = classify_section(phys_page)
        unit_id, unit_name = classify_provisional_unit(phys_page)

        inventory_rows.append({
            "page_id": f"LF_G1_PDF_{phys_page:03d}",
            "physical_pdf_page": phys_page,
            "printed_page_number": "",  # To be verified visually/OCR
            "section_id": section_id,
            "provisional_unit_id": unit_id,
            "provisional_unit_name": unit_name,
            "page_width_pt": w_pt,
            "page_height_pt": h_pt,
            "page_width_mm": w_mm,
            "page_height_mm": h_mm,
            "image_count": img_count,
            "image_width_px": img_w,
            "image_height_px": img_h,
            "image_ext": img_ext,
            "estimated_dpi_x": dpi_x,
            "estimated_dpi_y": dpi_y,
            "has_text_layer": has_text_layer,
            "ocr_status": "pending",
            "layout_status": "pending",
            "visual_status": "pending",
            "overall_status": "not_started",
        })

    doc.close()

    # 1. source/page_inventory.csv
    inv_csv_path = ROOT / "source" / "page_inventory.csv"
    with inv_csv_path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(inventory_rows[0].keys()))
        writer.writeheader()
        writer.writerows(inventory_rows)

    # 2. source/source_manifest.json
    manifest = {
        "book_id": "LF_G1",
        "title": "Language Fundamentals",
        "grade_level": "Grade 1",
        "production_mode": "Mode A: Edition-Matched",
        "target_scope": "ALL_270_PAGES",
        "source_file": {
            "original_file_name": ORIGINAL_FILE_NAME,
            "workspace_relative_path": "source/original.pdf",
            "size_bytes": file_size,
            "sha256": file_sha256,
            "pdf_metadata": pdf_meta,
        },
        "verified_properties": {
            "total_physical_pages": total_pages,
            "distinct_page_sizes_pt": [list(s) for s in sorted(page_sizes_pt)],
            "distinct_image_sizes_px": [list(s) for s in sorted(image_sizes_px)],
            "distinct_image_formats": sorted(image_exts),
            "pages_with_text_layer": text_layer_pages,
            "text_layer_available": text_layer_pages > 0,
            "anomaly_count": len(anomalies),
        },
        "audited_at": now_iso,
        "data_version": "2.0.0",
    }
    (ROOT / "source" / "source_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # 3. source/extraction_report.json
    extraction_report = {
        "phase": "PHASE_0_AUDIT",
        "audited_at": now_iso,
        "total_pages_checked": total_pages,
        "integrity_status": "passed" if total_pages == 270 else "needs_review",
        "text_layer_pages": text_layer_pages,
        "anomalies": anomalies,
        "notes": [
            "Page 92 falls between TOC ranges Verbs (75-91) and Adverbs (93-96); flagged as UNASSIGNED_GAP for direct visual inspection in Phase 1/4.",
            "All printed_page_number fields remain blank until verified against actual page images.",
        ],
    }
    (ROOT / "source" / "extraction_report.json").write_text(
        json.dumps(extraction_report, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # 4. source/rights_and_asset_register.json
    rights_register = {
        "book_id": "LF_G1",
        "copyright_holder_observed": "Evan-Moor Corp. (per TEXTBOOK_BLUEPRINT_v2.0.md Section 19)",
        "selected_mode": "Mode A: Edition-Matched",
        "policy": {
            "source_text_reuse": "reference_analysis_only_replace_in_generated_book",
            "source_illustration_reuse": "verify_before_distribution_replace_with_original_assets",
            "fonts": "substitute_with_licensed_or_open_source_fonts_and_log",
        },
        "assets": [],
        "updated_at": now_iso,
    }
    (ROOT / "source" / "rights_and_asset_register.json").write_text(
        json.dumps(rights_register, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # 5. data/book/book_metadata.json (Section 14-3 compliant)
    first = inventory_rows[0]
    book_metadata = {
        "book_id": "LF_G1",
        "title": "Language Fundamentals",
        "grade_level": "Grade 1",
        "production_mode": "Edition-Matched",
        "source_document": {
            "file_name": ORIGINAL_FILE_NAME,
            "sha256": file_sha256,
            "total_physical_pages": total_pages,
            "page_width_pt": first["page_width_pt"],
            "page_height_pt": first["page_height_pt"],
            "page_width_mm": first["page_width_mm"],
            "page_height_mm": first["page_height_mm"],
            "image_width_px": first["image_width_px"],
            "image_height_px": first["image_height_px"],
            "dpi": 300,
            "text_layer_available": text_layer_pages > 0,
        },
        "page_ranges": [
            {"range_id": sec_id, "pdf_start": s, "pdf_end": e}
            for sec_id, s, e in SECTION_RANGES
        ],
        "data_version": "2.0.0",
    }
    (ROOT / "data" / "book" / "book_metadata.json").write_text(
        json.dumps(book_metadata, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print(json.dumps({
        "total_pages": total_pages,
        "distinct_page_sizes_pt": [list(s) for s in sorted(page_sizes_pt)],
        "distinct_image_sizes_px": [list(s) for s in sorted(image_sizes_px)],
        "distinct_image_formats": sorted(image_exts),
        "text_layer_pages": text_layer_pages,
        "anomaly_count": len(anomalies),
        "sample_anomalies": anomalies[:5],
    }, indent=2))


if __name__ == "__main__":
    main()
