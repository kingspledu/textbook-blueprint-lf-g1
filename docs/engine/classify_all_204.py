"""Classify all 204 main content pages (p.11-214) into the 13 registered templates and build 2x2 illustration sheet inventory."""
import json
import re
from pathlib import Path
import cv2
import numpy as np

ROOT = Path(r"C:\Users\고보민\Downloads\antigravity\foundation\textbook-blueprint")
TOC_PATH = ROOT / "data" / "book" / "table_of_contents.json"
OCR_DIR = ROOT / "validation" / "ocr_reports" / "raw_winocr"
IMG_DIR = ROOT / "assets" / "original_pages"

# Exact verified assignments from Phase 1
VERIFIED_OVERRIDES = {
    16: ("SKILL_PICTURE_CHOICE_2X2_V1", 4, 4),
    38: ("REVIEW_MULTI_SECTION_V1", 7, 0),
    80: ("SKILL_SENTENCE_REWRITE_V1", 5, 1),
    92: ("SKILL_FILL_BLANK_BASEWORD_V1", 6, 1),
    102: ("SKILL_MIXED_CIRCLE_WORDBANK_V1", 8, 1),
}


def detect_illustration_presence(img_path: Path) -> tuple[bool, int]:
    """Lightweight OpenCV check for non-text illustration regions in main exercise area (y: 650..2950)."""
    img = cv2.imdecode(np.fromfile(str(img_path), dtype=np.uint8), cv2.IMREAD_GRAYSCALE)
    if img is None:
        return (False, 0)
    # Grayscale shading blobs (typical of Evan-Moor workbook illustrations: gray 140..230)
    roi = img[700:2950, 120:2220]
    shade = ((roi > 135) & (roi < 232)).astype(np.uint8) * 255
    kernel = np.ones((25, 25), np.uint8)
    closed = cv2.morphologyEx(shade, cv2.MORPH_CLOSE, kernel)
    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    big_blobs = [cv2.boundingRect(c) for c in contours if cv2.contourArea(c) > 28000]
    # Filter out full-width horizontal bars
    illus_blobs = [b for b in big_blobs if b[2] < 1700 and b[3] > 140]
    if not illus_blobs:
        return (False, 0)
    return (True, min(4, len(illus_blobs)))


def classify_template(p: int, entry: dict, ocr_text: str, has_illus: bool, illus_count: int) -> tuple[str, int, int]:
    if p in VERIFIED_OVERRIDES:
        return VERIFIED_OVERRIDES[p]
    if 11 <= p <= 15:
        return ("SKILL_HANDWRITING_V1", 26 if p < 15 else 10, 1)
    if entry["is_review"]:
        nums = [int(m) for m in re.findall(r"\b([1-9]|1[0-2])\.", ocr_text)]
        qcnt = max(nums) if nums else 6
        return ("REVIEW_MULTI_SECTION_V1", min(12, max(4, qcnt)), 1 if has_illus else 0)

    low = ocr_text.lower()
    nums = [int(m) for m in re.findall(r"\b([1-9]|1[0-2])\.", ocr_text)]
    qcnt = min(12, max(nums)) if nums else 5

    if "draw a line" in low or "match" in low or "calendar" in low or "sort" in low or "table" in low:
        return ("SKILL_EXTRA_PATTERNS_V1", qcnt, illus_count if has_illus else 0)
    if "look at the picture" in low and ("fill in the circle" in low or "circle" in low) and illus_count >= 2:
        return ("SKILL_PICTURE_CHOICE_2X2_V1", min(6, max(4, qcnt)), min(4, max(2, illus_count)))
    if "rewrite" in low or "write the sentence" in low or "correct" in low:
        return ("SKILL_SENTENCE_REWRITE_V1", qcnt, 1 if has_illus else 0)
    if "word" in low and ("box" in low or "circle" in low):
        return ("SKILL_MIXED_CIRCLE_WORDBANK_V1", qcnt, 1 if has_illus else 0)
    return ("SKILL_FILL_BLANK_BASEWORD_V1", qcnt, 1 if has_illus else 0)


def main() -> None:
    toc = json.loads(TOC_PATH.read_text(encoding="utf-8"))["entries"]
    page_map = []
    template_counts = {}
    illus_slots = []

    for entry in toc:
        p = entry["physical_pdf_page"]
        p_str = f"{p:03d}"
        ocr_file = OCR_DIR / f"ocr_{p_str}.json"
        ocr_text = ""
        if ocr_file.exists():
            ocr_text = json.loads(ocr_file.read_text(encoding="utf-8-sig")).get("full_text", "")
        has_illus, raw_icnt = detect_illustration_presence(IMG_DIR / f"pdf_{p_str}.jpeg")
        tmpl_id, qcnt, slot_cnt = classify_template(p, entry, ocr_text, has_illus, raw_icnt)

        template_counts[tmpl_id] = template_counts.get(tmpl_id, 0) + 1
        page_map.append({
            "page_id": entry["page_id"],
            "physical_pdf_page": p,
            "unit_id": entry["unit_id"],
            "unit_name": entry["unit_name"],
            "badge_label": entry["badge_label"],
            "skill_title": entry["skill_title"],
            "ccls_code": entry["ccls_code"],
            "is_review": entry["is_review"],
            "assigned_template_id": tmpl_id,
            "estimated_question_count": qcnt,
            "has_concept_box": not entry["is_review"],
            "illustration_slot_count": slot_cnt,
        })
        for si in range(1, slot_cnt + 1):
            illus_slots.append({
                "slot_id": f"ILLUS_{p_str}_{si:02d}",
                "page_id": entry["page_id"],
                "physical_pdf_page": p,
                "unit_id": entry["unit_id"],
                "skill_title": entry["skill_title"],
                "template_id": tmpl_id,
                "style_mode": "workbook_grayscale_lineart",
            })

    # Group illustration slots into 2x2 sheets (4 per sheet, right 14% white watermark margin)
    sheets = []
    for idx in range(0, len(illus_slots), 4):
        chunk = illus_slots[idx : idx + 4]
        sheets.append({
            "sheet_id": f"SHEET_{idx // 4 + 1:03d}",
            "canvas": "16:9 (1376x768) — Left 86% 2x2 Grid + Right 14% #FFFFFF Watermark Margin",
            "panel_count": len(chunk),
            "panels": [s["slot_id"] for s in chunk],
            "pages": sorted({s["physical_pdf_page"] for s in chunk}),
        })

    (ROOT / "data" / "architecture" / "page_template_map_204.json").write_text(
        json.dumps({
            "book_id": "LF_G1",
            "data_version": "2.0.0",
            "total_main_pages": len(page_map),
            "template_distribution": template_counts,
            "pages": page_map,
        }, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (ROOT / "data" / "architecture" / "illustration_slot_inventory.json").write_text(
        json.dumps({
            "book_id": "LF_G1",
            "data_version": "2.0.0",
            "style_lock": "Original Grade 1 Educational Workbook Black-and-White / Grayscale Line-Art (Cover p.1 RGB Only)",
            "total_illustration_slots": len(illus_slots),
            "total_2x2_sheets": len(sheets),
            "sheets": sheets,
            "slots": illus_slots,
        }, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(json.dumps({
        "total_main_pages_mapped": len(page_map),
        "template_distribution": template_counts,
        "total_illustration_slots": len(illus_slots),
        "total_2x2_sheets": len(sheets),
    }, indent=2))


if __name__ == "__main__":
    main()
