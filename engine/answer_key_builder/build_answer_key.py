"""PHASE 7: Answer Key 2x2 Builder & New-Theme Edition-Matched PDF Exporter."""
import json
import sys
from pathlib import Path
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfgen import canvas
import fitz

ROOT = Path(r"C:\Users\고보민\Downloads\antigravity\foundation\textbook-blueprint")
sys.path.insert(0, str(ROOT / "engine" / "renderer"))
from pdf_renderer import TextbookRenderer, W_PT, H_PT, y_rl  # noqa: E402


class AnswerOverlayRenderer(TextbookRenderer):
    """Extends TextbookRenderer to overlay answers directly onto student pages for Answer Key 2x2 thumbnails."""

    def render_page_with_answers(self, page_data: dict, answer_map: dict, out_pdf_path: Path) -> dict:
        overflow_log: list[dict] = []
        c = canvas.Canvas(str(out_pdf_path), pagesize=(W_PT, H_PT))
        comps = page_data["components"]
        ordered = [x for x in comps if x["component_type"] != "skill_header"]
        headers = [x for x in comps if x["component_type"] == "skill_header"]
        for comp in ordered + headers:
            ctype = comp["component_type"]
            method = getattr(self, f"_draw_{ctype}", None)
            if method:
                method(c, comp, overflow_log)
            # Draw placeholder box for new-theme illustration slots
            if ctype == "picture_choice_card" and not comp["data"].get("illustration_ref"):
                b = comp["bbox_pt"]
                c.saveState()
                c.setStrokeColor(HexColor("#CCCCCC"))
                c.setDash(2, 2)
                c.rect(b["x"] + 38, y_rl(b["y"] + 26, b["height"] - 72), b["width"] - 76, b["height"] - 72, stroke=1, fill=0)
                c.setFillColor(HexColor("#888888"))
                c.setFont("Sans", 9.0)
                c.drawCentredString(b["x"] + b["width"] / 2, H_PT - (b["y"] + b["height"] / 2 - 4), comp["data"].get("illustration_placeholder_label", "[New Illustration]"))
                c.restoreState()
            elif ctype == "illustration_box" and comp["data"].get("asset_id") not in self.assets:
                b = comp["bbox_pt"]
                c.saveState()
                c.setStrokeColor(HexColor("#CCCCCC"))
                c.setDash(2, 2)
                c.rect(b["x"], y_rl(b["y"], b["height"]), b["width"], b["height"], stroke=1, fill=0)
                c.setFillColor(HexColor("#888888"))
                c.setFont("Sans", 9.0)
                c.drawCentredString(b["x"] + b["width"] / 2, H_PT - (b["y"] + b["height"] / 2), comp["data"].get("caption_or_description", "[New Illustration]"))
                c.restoreState()

            # Overlay answers if answer_map provided
            if answer_map:
                self._overlay_answer(c, comp, answer_map)

        c.showPage()
        c.save()
        return {"page_id": page_data["page_id"], "overflow_count": len(overflow_log), "status": "passed" if not overflow_log else "failed"}

    def _overlay_answer(self, c: canvas.Canvas, comp: dict, answer_map: dict) -> None:
        d = comp.get("data", {})
        qid = d.get("question_id")
        if not qid or qid not in answer_map:
            return
        ans = answer_map[qid]["correct_answer"]
        b = comp["bbox_pt"]
        ctype = comp["component_type"]

        c.saveState()
        if ctype == "picture_choice_card":
            opt_y = b["y"] + b["height"] - 22.0
            opt_xs = [b["x"] + 54.0, b["x"] + 158.0]
            for i, opt in enumerate(d["options"][:2]):
                if opt == ans:
                    c.setFillColor(HexColor("#2B2B2B"))
                    c.circle(opt_xs[i], H_PT - (opt_y - 4.0), 6.2, stroke=0, fill=1)
        elif ctype == "mc_bubble_abc_item":
            cy = b["y"] + 38.0
            for ch in d["choices"]:
                if ch["label"] == ans:
                    c.setFillColor(HexColor("#2B2B2B"))
                    c.circle(b["x"] + 30.0, H_PT - (cy - 4.0), 6.0, stroke=0, fill=1)
                cy += 20.0
        elif ctype == "sentence_rewrite_item" and not d.get("modeled_answer"):
            ry = b["y"] + 50.0
            cur_x = b["x"] + 22.0 + pdfmetrics.stringWidth(d["rewrite_prefix"] + " ", "Serif", 13.5)
            c.setFillColor(HexColor("#2B2B2B"))
            c.setFont("Manuscript", 16.5)
            c.drawCentredString(cur_x + 69.0, H_PT - (ry - 3.0), str(ans))
        elif ctype == "fill_blank_baseword_item":
            y_base = b["y"] + 16.0
            cur_x = b["x"] + 22.0 + pdfmetrics.stringWidth(d["prefix"] + " ", "Serif", 13.5)
            bw = float(d.get("blank_width_pt", 140.0))
            c.setFillColor(HexColor("#2B2B2B"))
            c.setFont("Manuscript", 15.0)
            c.drawCentredString(cur_x + bw / 2.0, H_PT - (y_base - 2.0), str(ans))
        elif ctype == "primary_writing_line_item":
            c.setFillColor(HexColor("#2B2B2B"))
            c.setFont("Manuscript", 17.0)
            c.drawString(362.0, H_PT - (b["y"] + 33.0), str(ans))
        elif ctype == "circle_sentence_item":
            if ans == "circle":
                c.setStrokeColor(HexColor("#2B2B2B"))
                c.setLineWidth(1.4)
                c.roundRect(b["x"] + 16, y_rl(b["y"] + 1, 22), min(b["width"] - 10, 185), 22, 10, stroke=1, fill=0)
            elif ans != "none":
                # Highlight target proper nouns in Review 4
                c.setFillColor(HexColor("#414042"))
                c.setFont("Sans-Bold", 9.0)
                c.drawRightString(520.0, H_PT - (b["y"] + 15.0), f"[Circle: {ans}]")
        c.restoreState()


def build_2x2_answer_key_page(thumb_items: list[tuple[int, Path]], ak_page_num: int, out_pdf: Path, is_first_ak: bool = True) -> None:
    """Compose up to 4 answered student page PDFs into the exact 2x2 ANSWER_KEY_2X2_V1 grid."""
    c = canvas.Canvas(str(out_pdf), pagesize=(W_PT, H_PT))
    if is_first_ak:
        c.setFillColor(HexColor("#2B2B2B"))
        c.setFont("Sans-Bold", 20.0)
        c.drawCentredString(W_PT / 2.0, H_PT - 34.0, "Answer Key")

    cells = [
        (14.0, 74.0, 244.0, 316.0),
        (294.0, 74.0, 244.0, 316.0),
        (14.0, 418.0, 244.0, 316.0),
        (294.0, 418.0, 244.0, 316.0),
    ]
    tmp_dir = ROOT / "output" / "previews" / "ak_thumbs"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    for idx, (pnum, pdf_path) in enumerate(thumb_items[:4]):
        cx, cy, cw, ch = cells[idx]
        c.setFillColor(HexColor("#2B2B2B"))
        c.setFont("Serif-Bold", 11.5)
        c.drawString(cx, H_PT - (cy - 8.0), f"Page {pnum}")

        # Rasterize answered student page at crisp 200 dpi and place inside cell
        doc = fitz.open(pdf_path)
        pix = doc[0].get_pixmap(dpi=180, alpha=False)
        doc.close()
        thumb_png = tmp_dir / f"ak_thumb_{pnum:03d}.png"
        pix.save(str(thumb_png))

        c.drawImage(str(thumb_png), cx, y_rl(cy, ch), width=cw, height=ch, preserveAspectRatio=True, anchor="c")
        c.setStrokeColor(HexColor("#666666"))
        c.setLineWidth(0.7)
        c.rect(cx, y_rl(cy, ch), cw, ch, stroke=1, fill=0)

    # Footer
    c.setFillColor(HexColor("#2B2B2B"))
    c.setFont("Sans", 9.0)
    c.drawString(14.0, H_PT - 760.0, "Language Fundamentals • Edition-Matched Demo • Ocean & Space")
    c.setFont("Sans-Bold", 12.0)
    c.drawRightString(542.0, H_PT - 760.0, str(ak_page_num))
    c.showPage()
    c.save()


def main() -> None:
    demo_dir = ROOT / "data" / "generated_demo"
    pages_dir = demo_dir / "pages"
    ans_doc = json.loads((demo_dir / "answers.json").read_text(encoding="utf-8"))
    ans_map = {a["question_id"]: a for a in ans_doc["answers"]}

    out_student_dir = ROOT / "output" / "generated_pages" / "new_theme_student"
    out_answered_dir = ROOT / "output" / "generated_pages" / "new_theme_answered"
    out_student_dir.mkdir(parents=True, exist_ok=True)
    out_answered_dir.mkdir(parents=True, exist_ok=True)

    renderer = AnswerOverlayRenderer()
    merged = fitz.open()
    answered_thumbs = []

    for pf in sorted(pages_dir.glob("pdf_*.json")):
        pdata = json.loads(pf.read_text(encoding="utf-8"))
        pnum = pdata["physical_pdf_page"]
        stu_pdf = out_student_dir / f"pdf_{pnum:03d}.pdf"
        ans_pdf = out_answered_dir / f"pdf_{pnum:03d}_answered.pdf"

        renderer.render_page_with_answers(pdata, {}, stu_pdf)
        renderer.render_page_with_answers(pdata, ans_map, ans_pdf)
        answered_thumbs.append((pnum, ans_pdf))
        with fitz.open(stu_pdf) as sub:
            merged.insert_pdf(sub)

    # Build 2x2 Answer Key pages (4 thumbs per page)
    ak_count = 0
    for i in range(0, len(answered_thumbs), 4):
        chunk = answered_thumbs[i : i + 4]
        ak_num = 215 + ak_count
        ak_pdf = out_answered_dir / f"answer_key_{ak_num:03d}.pdf"
        build_2x2_answer_key_page(chunk, ak_num, ak_pdf, is_first_ak=(ak_count == 0))
        with fitz.open(ak_pdf) as sub:
            merged.insert_pdf(sub)
        ak_count += 1

    final_pdf = ROOT / "output" / "final_pdf" / "LF_G1_new_theme_edition_matched.pdf"
    merged.save(str(final_pdf))
    total_out = len(merged)
    merged.close()

    print(json.dumps({
        "student_pages": len(answered_thumbs),
        "answer_key_pages": ak_count,
        "total_pdf_pages": total_out,
        "final_pdf": str(final_pdf.relative_to(ROOT)).replace("\\", "/"),
    }, indent=2))


if __name__ == "__main__":
    main()
