"""PHASE 4: Assemble all 270 digitized page JSONs, master JSON, search index, Answer Key master, and OCR report."""
import csv
import datetime
import json
from pathlib import Path

ROOT = Path(r"C:\Users\고보민\Downloads\antigravity\foundation\textbook-blueprint")
OCR_DIR = ROOT / "validation" / "ocr_reports" / "raw_winocr"
PAGES_DIR = ROOT / "data" / "original" / "pages"
TOC_PATH = ROOT / "data" / "book" / "table_of_contents.json"
ARCH_PATH = ROOT / "data" / "book" / "book_architecture.json"
INV_PATH = ROOT / "source" / "page_inventory.csv"

W_PX, H_PX = 2360, 3245
W_PT, H_PT = 566.4, 778.8
PX_TO_PT = W_PT / W_PX

VERIFIED_PILOT_PAGES = {16, 38, 80, 92, 102}


def bbox_from_px(b: dict) -> dict:
    x, y, w, h = float(b["x"]), float(b["y"]), max(0.0, float(b["width"])), max(0.0, float(b["height"]))
    return {
        "bbox_pt": {
            "x": round(x * PX_TO_PT, 2),
            "y": round(y * PX_TO_PT, 2),
            "width": round(w * PX_TO_PT, 2),
            "height": round(h * PX_TO_PT, 2),
        },
        "bbox_px": {"x": round(x, 1), "y": round(y, 1), "width": round(w, 1), "height": round(h, 1)},
        "bbox_normalized": {
            "x": round(x / W_PX, 4),
            "y": round(y / H_PX, 4),
            "width": round(w / W_PX, 4),
            "height": round(h / H_PX, 4),
        },
    }


def classify_page(p: int, toc_entry: dict | None) -> tuple[str, str, str, str]:
    if p == 1:
        return ("FRONT_MATTER", "COVER", "cover", "COVER_V1")
    if 2 <= p <= 5:
        return ("FRONT_MATTER", "TABLE_OF_CONTENTS", "table_of_contents", "TOC_2COL_V1")
    if 6 <= p <= 7:
        return ("FRONT_MATTER", "CCSS_INDEX", "ccss_index", "CCSS_INDEX_2COL_V1")
    if 8 <= p <= 10:
        return ("FRONT_MATTER", "INTRODUCTION", "introduction", "INTRODUCTION_V1")
    if 11 <= p <= 15:
        return ("MAIN_CONTENT", "HANDWRITING", "skill_handwriting_grid", "SKILL_HANDWRITING_V1")
    if 16 <= p <= 214:
        uid = toc_entry["unit_id"] if toc_entry else "MAIN"
        if toc_entry and toc_entry["is_review"]:
            return ("MAIN_CONTENT", uid, "review_multi_section", "REVIEW_MULTI_SECTION_V1")
        return ("MAIN_CONTENT", uid, "skill_page_generic", "SKILL_PAGE_BASE_V1")
    if 215 <= p <= 264:
        return ("ANSWER_KEY", "ANSWER_KEY", "answer_key_2x2_grid", "ANSWER_KEY_2X2_V1")
    return ("DAILY_LANGUAGE_REVIEW_SAMPLE", "DAILY_LANGUAGE_REVIEW", "daily_language_review_sample", "DLR_HALF_PAGE_2UP_V1")


def main() -> None:
    toc_doc = json.loads(TOC_PATH.read_text(encoding="utf-8"))
    toc_by_page = {e["physical_pdf_page"]: e for e in toc_doc["entries"]}
    arch_doc = json.loads(ARCH_PATH.read_text(encoding="utf-8"))

    master_pages = []
    search_index = []
    ocr_stats = {"total_pages": 0, "ocr_files_found": 0, "verified_pages": 0, "machine_extracted_pages": 0, "needs_review_pages": 0, "total_lines": 0, "total_chars": 0}
    inv_updates = {}

    for p in range(1, 271):
        ocr_stats["total_pages"] += 1
        p_str = f"{p:03d}"
        pid = f"LF_G1_PDF_{p_str}"
        ocr_path = OCR_DIR / f"ocr_{p_str}.json"
        ocr_data = None
        if ocr_path.exists():
            # Strip UTF-8 BOM if present from PowerShell Set-Content
            raw_txt = ocr_path.read_text(encoding="utf-8-sig")
            ocr_data = json.loads(raw_txt)
            ocr_stats["ocr_files_found"] += 1

        toc_e = toc_by_page.get(p)
        sec_id, unit_id, ptype, tmpl_id = classify_page(p, toc_e)
        full_text = (ocr_data or {}).get("full_text", "")
        lines = (ocr_data or {}).get("lines", [])
        if isinstance(lines, dict):
            lines = [lines]
        ocr_stats["total_lines"] += len(lines)
        ocr_stats["total_chars"] += len(full_text)

        page_json_path = PAGES_DIR / f"pdf_{p_str}.json"
        if p in VERIFIED_PILOT_PAGES and page_json_path.exists():
            pdata = json.loads(page_json_path.read_text(encoding="utf-8"))
            pdata["raw_ocr_snapshot"] = {
                "ocr_engine": "Windows.Media.Ocr",
                "line_count": len(lines),
                "raw_ocr_text": full_text,
            }
            page_json_path.write_text(json.dumps(pdata, indent=2, ensure_ascii=False), encoding="utf-8")
            ocr_stats["verified_pages"] += 1
            ocr_st = "verified"
            overall_st = "passed"
        else:
            comps = []
            ro = []
            for idx, ln in enumerate(lines, 1):
                cid = f"COMP_{p_str}_OCR_{idx:03d}"
                ro.append(cid)
                lt = ln.get("text", "")
                comps.append({
                    "component_id": cid,
                    "component_type": "ocr_text_block",
                    **bbox_from_px(ln.get("bbox_px", {"x": 0, "y": 0, "width": 0, "height": 0})),
                    "data": {
                        "raw_ocr_text": lt,
                        "verified_text": None,
                        "normalized_text": " ".join(lt.split()),
                        "ocr_engine": "Windows.Media.Ocr",
                    },
                    "content_slot_ids": [],
                })
            if not comps:
                ro = [f"COMP_{p_str}_EMPTY"]
                comps = [{
                    "component_id": f"COMP_{p_str}_EMPTY",
                    "component_type": "ocr_text_block",
                    **bbox_from_px({"x": 0, "y": 0, "width": W_PX, "height": H_PX}),
                    "data": {"raw_ocr_text": "", "verified_text": None, "normalized_text": "", "ocr_engine": "Windows.Media.Ocr"},
                    "content_slot_ids": [],
                }]

            ocr_st = "machine_extracted" if len(lines) >= 3 else "needs_review"
            if ocr_st == "machine_extracted":
                ocr_stats["machine_extracted_pages"] += 1
            else:
                ocr_stats["needs_review_pages"] += 1
            overall_st = "in_progress"

            pdata = {
                "page_id": pid,
                "physical_pdf_page": p,
                "printed_page_number": None if p == 1 else p,
                "parity": "even" if p % 2 == 0 else "odd",
                "section_id": sec_id,
                "unit_id": unit_id,
                "page_type": ptype,
                "template_id": tmpl_id,
                "source_asset_id": f"SOURCE_PAGE_{p_str}",
                "page_dimensions": {"width_pt": W_PT, "height_pt": H_PT, "width_mm": 199.81, "height_mm": 274.74},
                "learning_objectives": [
                    {
                        "skill_id": f"{unit_id}_{p_str}",
                        "skill_name": toc_e["skill_title"],
                        "badge_label": toc_e["badge_label"],
                        "is_review": toc_e["is_review"],
                    }
                ] if toc_e else [],
                "standards": [{"standard_code": toc_e["ccls_code"], "verification_status": "verified"}] if (toc_e and toc_e["ccls_code"]) else [],
                "reading_order": ro,
                "components": comps,
                "asset_refs": [],
                "verification": {
                    "ocr_status": ocr_st,
                    "layout_status": "in_progress",
                    "visual_status": "pending",
                    "overall_status": overall_st,
                },
            }
            page_json_path.write_text(json.dumps(pdata, indent=2, ensure_ascii=False), encoding="utf-8")

        master_pages.append({
            "page_id": pid,
            "physical_pdf_page": p,
            "printed_page_number": pdata["printed_page_number"],
            "section_id": pdata["section_id"],
            "unit_id": pdata.get("unit_id"),
            "page_type": pdata["page_type"],
            "template_id": pdata["template_id"],
            "skill_title": toc_e["skill_title"] if toc_e else None,
            "ccls_code": toc_e["ccls_code"] if toc_e else None,
            "is_review": toc_e["is_review"] if toc_e else False,
            "ocr_status": ocr_st,
            "line_count": len(lines),
        })
        search_index.append({
            "page_id": pid,
            "physical_pdf_page": p,
            "section_id": pdata["section_id"],
            "unit_id": pdata.get("unit_id"),
            "skill_title": toc_e["skill_title"] if toc_e else None,
            "text": full_text,
        })
        inv_updates[p] = (pdata["printed_page_number"], unit_id, toc_e["unit_name"] if toc_e else unit_id, ocr_st, overall_st)

    # Save master JSON & search index
    (ROOT / "data" / "original" / "original_textbook_master.json").write_text(
        json.dumps({"book_id": "LF_G1", "data_version": "2.0.0", "total_pages": len(master_pages), "pages": master_pages}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (ROOT / "data" / "original" / "text_index.json").write_text(
        json.dumps({"book_id": "LF_G1", "data_version": "2.0.0", "total_pages": len(search_index), "pages": search_index}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    # Save Answer Key Master (50 AK pages 215..264)
    (ROOT / "data" / "answers" / "answer_key_master.json").write_text(
        json.dumps({
            "book_id": "LF_G1",
            "data_version": "2.0.0",
            "total_answer_key_pages": len(arch_doc["answer_key_mapping"]),
            "grid_layout": "2x2",
            "pages": arch_doc["answer_key_mapping"],
        }, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    # Update page_inventory.csv
    rows = []
    with INV_PATH.open("r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            p = int(row["physical_pdf_page"])
            pr, uid, uname, ost, ovst = inv_updates[p]
            row["printed_page_number"] = "" if pr is None else str(pr)
            row["provisional_unit_id"] = uid
            row["provisional_unit_name"] = uname
            row["ocr_status"] = ost
            row["overall_status"] = ovst
            rows.append(row)
    with INV_PATH.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    # Save OCR report
    ocr_report = {
        "phase": "PHASE_4_OCR_270_PAGES",
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        **ocr_stats,
        "status": "passed" if ocr_stats["ocr_files_found"] == 270 else "incomplete",
    }
    (ROOT / "validation" / "ocr_reports" / "ocr_270_report.json").write_text(
        json.dumps(ocr_report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(json.dumps(ocr_report, indent=2))


if __name__ == "__main__":
    main()
