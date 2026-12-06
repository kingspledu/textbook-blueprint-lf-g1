"""PHASE 3: Fixed-Coordinate Deterministic PDF Renderer Prototype (ReportLab + Embedded TTF)."""
import json
import re
from pathlib import Path
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
import fitz

ROOT = Path(r"C:\Users\고보민\Downloads\antigravity\foundation\textbook-blueprint")
TOKENS_PATH = ROOT / "data" / "design" / "design_tokens.json"
RIGHTS_PATH = ROOT / "source" / "rights_and_asset_register.json"
OUT_PAGES_DIR = ROOT / "output" / "generated_pages"
OUT_FINAL_DIR = ROOT / "output" / "final_pdf"

W_PT = 566.4
H_PT = 778.8


def register_fonts() -> None:
    font_map = {
        "Sans": "C:/Windows/Fonts/calibri.ttf",
        "Sans-Bold": "C:/Windows/Fonts/calibrib.ttf",
        "Serif": "C:/Windows/Fonts/georgia.ttf",
        "Serif-Bold": "C:/Windows/Fonts/georgiab.ttf",
        "Serif-Italic": "C:/Windows/Fonts/georgiai.ttf",
        "Badge-Bold": "C:/Windows/Fonts/arialbd.ttf",
        "Manuscript": "C:/Windows/Fonts/segoepr.ttf",
    }
    for name, path in font_map.items():
        if name not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(name, path))


def y_rl(y_top: float, height: float = 0.0) -> float:
    """Convert top-left PDF coordinate to ReportLab bottom-left coordinate."""
    return H_PT - y_top - height


def draw_rich_text(
    c: canvas.Canvas,
    x: float,
    baseline_y_top: float,
    text: str,
    base_font: str,
    bold_font: str,
    size: float,
    bold_words: list[str] | None = None,
    underline_span: str | None = None,
    max_width: float | None = None,
    overflow_log: list | None = None,
    ctx_id: str = "",
) -> float:
    """Draw single-line text supporting bold word highlights and underlined spans, with overflow detection."""
    y = H_PT - baseline_y_top
    bold_set = set(bold_words or [])
    cur_x = x

    # Handle underlined_span by splitting around it first
    segments = [(text, False)]
    if underline_span and underline_span in text:
        idx = text.index(underline_span)
        segments = []
        if idx > 0:
            segments.append((text[:idx], False))
        segments.append((underline_span, True))
        if idx + len(underline_span) < len(text):
            segments.append((text[idx + len(underline_span) :], False))

    for seg_text, is_underlined in segments:
        seg_start_x = cur_x
        tokens = re.findall(r"\S+|\s+", seg_text)
        for tok in tokens:
            clean_tok = re.sub(r"[^A-Za-z0-9'-]", "", tok)
            use_font = bold_font if (clean_tok and clean_tok in bold_set) else base_font
            c.setFont(use_font, size)
            c.drawString(cur_x, y, tok)
            cur_x += pdfmetrics.stringWidth(tok, use_font, size)
        if is_underlined:
            c.saveState()
            c.setLineWidth(0.8)
            c.line(seg_start_x, y - 2.0, cur_x, y - 2.0)
            c.restoreState()

    total_w = cur_x - x
    if max_width is not None and total_w > max_width + 1.0 and overflow_log is not None:
        overflow_log.append({
            "component_id": ctx_id,
            "text": text[:60],
            "measured_width_pt": round(total_w, 2),
            "max_width_pt": round(max_width, 2),
        })
    return total_w


class TextbookRenderer:
    def __init__(self) -> None:
        register_fonts()
        self.tokens = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))
        self.colors = self.tokens["colors"]
        rights = json.loads(RIGHTS_PATH.read_text(encoding="utf-8"))
        self.assets = {a["asset_id"]: a for a in rights.get("assets", [])}

    def render_page(self, page_data: dict, out_pdf_path: Path) -> dict:
        overflow_log: list[dict] = []
        c = canvas.Canvas(str(out_pdf_path), pagesize=(W_PT, H_PT))
        c.setTitle(f"{page_data['page_id']} - {page_data['template_id']}")

        # Render concept_box before skill_header so header badge overlaps concept box top-right!
        comps = page_data["components"]
        ordered = [x for x in comps if x["component_type"] != "skill_header"]
        headers = [x for x in comps if x["component_type"] == "skill_header"]
        for comp in ordered + headers:
            ctype = comp["component_type"]
            method = getattr(self, f"_draw_{ctype}", None)
            if method:
                method(c, comp, overflow_log)

        c.showPage()
        c.save()
        return {
            "page_id": page_data["page_id"],
            "output_pdf": str(out_pdf_path.relative_to(ROOT)).replace("\\", "/"),
            "overflow_count": len(overflow_log),
            "overflows": overflow_log,
            "status": "passed" if len(overflow_log) == 0 else "failed",
        }

    def _draw_skill_header(self, c: canvas.Canvas, comp: dict, overflow_log: list) -> None:
        d = comp["data"]
        if d.get("show_name_line", True):
            c.setFillColor(HexColor(self.colors["text_primary_clean"]))
            c.setFont("Sans", 10.0)
            c.drawString(16.0, H_PT - 46.0, "Name")
            c.setStrokeColor(HexColor(self.colors["rule_line_stroke"]))
            c.setLineWidth(0.75)
            c.line(45.0, H_PT - 47.0, 276.0, H_PT - 47.0)

        # Unit Tab (top-right rounded bottom)
        tab_x, tab_y, tab_w, tab_h = 425.0, 0.0, 110.0, 62.0
        c.saveState()
        c.setFillColor(HexColor(self.colors["unit_tab_fill"]))
        c.roundRect(tab_x, y_rl(tab_y - 10, tab_h + 10), tab_w, tab_h + 10, 14.0, stroke=0, fill=1)
        c.setFillColor(HexColor(self.colors["text_primary_clean"]))
        c.setFont("Sans-Bold", 14.5)
        c.drawCentredString(tab_x + tab_w / 2.0, H_PT - 35.0, d["unit_name"])
        c.restoreState()

        # Lesson / Review Pill Badge with subtle drop shadow
        bx, by, bw, bh = 438.0, 46.0, 84.0, 32.0
        c.saveState()
        c.setFillColor(HexColor("#D6D8DC"))
        c.roundRect(bx + 2.0, y_rl(by + 2.5, bh), bw, bh, 14.0, stroke=0, fill=1)
        c.setFillColor(HexColor(self.colors["lesson_badge_fill"]))
        c.setStrokeColor(HexColor(self.colors["lesson_badge_stroke"]))
        c.setLineWidth(2.0)
        c.roundRect(bx, y_rl(by, bh), bw, bh, 14.0, stroke=1, fill=1)
        badge_text = str(d["badge_text"])
        font_sz = 14.0 if len(badge_text) > 3 else 18.0
        c.setFillColor(HexColor(self.colors["text_primary_clean"]))
        c.setFont("Serif-Bold", font_sz)
        c.drawCentredString(bx + bw / 2.0, H_PT - (by + bh * 0.68), badge_text)
        c.restoreState()

    def _draw_concept_box(self, c: canvas.Canvas, comp: dict, overflow_log: list) -> None:
        b = comp["bbox_pt"]
        d = comp["data"]
        c.saveState()
        c.setFillColor(HexColor("#FFFFFF"))
        c.setStrokeColor(HexColor(self.colors["concept_box_stroke"]))
        c.setLineWidth(2.4)
        c.roundRect(b["x"], y_rl(b["y"], b["height"]), b["width"], b["height"], 16.0, stroke=1, fill=1)
        c.restoreState()

        c.setFillColor(HexColor(self.colors["text_primary_clean"]))
        cur_y = b["y"] + 28.0
        for rule in d.get("rules", []):
            txt = rule["text"]["verified_text"]
            draw_rich_text(
                c, b["x"] + 24.0, cur_y, txt, "Sans", "Sans-Bold", 14.5,
                bold_words=rule.get("bold_words", []),
                max_width=b["width"] - 90.0, overflow_log=overflow_log, ctx_id=comp["component_id"],
            )
            cur_y += 24.0

        # Case 1: 2x2 labeled example pairs (e.g. Page 16)
        if "example_pairs_2x2" in d:
            pairs = d["example_pairs_2x2"]
            col_x = [b["x"] + 54.0, b["x"] + 292.0]
            row_y = [cur_y + 4.0, cur_y + 24.0]
            for i, pair in enumerate(pairs):
                cx = col_x[i % 2]
                ry = row_y[i // 2]
                c.setFont("Sans-Bold", 12.0)
                c.drawString(cx, H_PT - ry, pair["label"])
                lw = pdfmetrics.stringWidth(pair["label"] + " ", "Sans-Bold", 12.0)
                draw_rich_text(
                    c, cx + lw, ry, pair["sentence"], "Serif", "Serif-Bold", 11.5,
                    bold_words=[pair["bold_word"]] if pair.get("bold_word") else [],
                )

        # Case 2: Simple stacked example sentences (e.g. Page 80)
        if "examples" in d:
            ex_y = cur_y + 4.0
            for ex in d["examples"]:
                draw_rich_text(
                    c, b["x"] + 54.0, ex_y, ex["sentence"], "Serif", "Serif-Bold", 12.0,
                    bold_words=[ex["bold_word"]] if ex.get("bold_word") else [],
                )
                ex_y += 20.0

        # Case 3: 2-column example table (e.g. Page 92, Page 102)
        if "example_table" in d:
            cols = d["example_table"]["columns"]
            col_w = 195.0
            start_xs = [b["x"] + 62.0, b["x"] + 274.0]
            hdr_y = cur_y + 6.0
            for ci, col in enumerate(cols[:2]):
                cx = start_xs[ci]
                c.setFont("Sans-Bold", 12.0)
                c.drawCentredString(cx + col_w / 2.0, H_PT - hdr_y, col["header"])
                c.setStrokeColor(HexColor(self.colors["rule_line_stroke"]))
                c.setLineWidth(0.75)
                c.line(cx, H_PT - (hdr_y + 4.0), cx + col_w, H_PT - (hdr_y + 4.0))
                ry = hdr_y + 20.0
                for row in col["rows"]:
                    draw_rich_text(
                        c, cx + 6.0, ry, row["sentence"], "Serif", "Serif-Bold", 11.5,
                        bold_words=[row["bold_word"]] if row.get("bold_word") else [],
                    )
                    ry += 18.5

    def _draw_instruction_prompt(self, c: canvas.Canvas, comp: dict, overflow_log: list) -> None:
        b = comp["bbox_pt"]
        d = comp["data"]
        c.setFillColor(HexColor(self.colors["text_primary_clean"]))
        lines = d["text"]["verified_text"].split("\n")
        cur_y = b["y"] + 14.0
        for ln in lines:
            draw_rich_text(
                c, b["x"], cur_y, ln, "Sans", "Sans-Bold", 13.0,
                bold_words=d.get("bold_spans", []),
                max_width=b["width"], overflow_log=overflow_log, ctx_id=comp["component_id"],
            )
            cur_y += 18.0

    def _draw_picture_choice_card(self, c: canvas.Canvas, comp: dict, overflow_log: list) -> None:
        b = comp["bbox_pt"]
        d = comp["data"]
        c.saveState()
        c.setStrokeColor(HexColor(self.colors["card_border_stroke"]))
        c.setLineWidth(1.0)
        c.roundRect(b["x"], y_rl(b["y"], b["height"]), b["width"], b["height"], 12.0, stroke=1, fill=0)
        c.setFillColor(HexColor(self.colors["text_primary_clean"]))
        c.setFont("Serif", 13.0)
        c.drawString(b["x"] + 16.0, H_PT - (b["y"] + 26.0), f"{d['item_number']}.")

        # Illustration inside card
        aref = d.get("illustration_ref")
        if aref and aref in self.assets:
            img_path = ROOT / self.assets[aref]["file_path"]
            if img_path.exists():
                c.drawImage(
                    str(img_path),
                    b["x"] + 34.0,
                    y_rl(b["y"] + 12.0, b["height"] - 54.0),
                    width=b["width"] - 68.0,
                    height=b["height"] - 54.0,
                    preserveAspectRatio=True,
                    anchor="c",
                )

        # 2 horizontal bubble options
        opt_y = b["y"] + b["height"] - 22.0
        opt_xs = [b["x"] + 54.0, b["x"] + 158.0]
        for i, opt in enumerate(d["options"][:2]):
            ox = opt_xs[i]
            c.setStrokeColor(HexColor(self.colors["answer_circle_stroke"]))
            c.setLineWidth(1.0)
            c.circle(ox, H_PT - (opt_y - 4.0), 6.5, stroke=1, fill=0)
            c.setFont("Sans", 13.5)
            c.drawString(ox + 14.0, H_PT - opt_y, opt)
        c.restoreState()

    def _draw_sentence_rewrite_item(self, c: canvas.Canvas, comp: dict, overflow_log: list) -> None:
        b = comp["bbox_pt"]
        d = comp["data"]
        c.setFillColor(HexColor(self.colors["text_primary_clean"]))
        c.setFont("Serif", 13.5)
        c.drawString(b["x"], H_PT - (b["y"] + 16.0), f"{d['item_number']}.")
        draw_rich_text(
            c, b["x"] + 22.0, b["y"] + 16.0, d["prompt_sentence"], "Serif", "Serif-Bold", 13.5,
            underline_span=d.get("underlined_word"),
            max_width=b["width"] - 22.0, overflow_log=overflow_log, ctx_id=comp["component_id"],
        )

        # Rewrite line below
        ry = b["y"] + 50.0
        cur_x = b["x"] + 22.0
        c.setFont("Serif", 13.5)
        c.drawString(cur_x, H_PT - ry, d["rewrite_prefix"])
        cur_x += pdfmetrics.stringWidth(d["rewrite_prefix"] + " ", "Serif", 13.5)
        blank_w = 138.0
        c.setStrokeColor(HexColor(self.colors["rule_line_stroke"]))
        c.setLineWidth(0.75)
        c.line(cur_x, H_PT - (ry + 2.0), cur_x + blank_w, H_PT - (ry + 2.0))
        if d.get("modeled_answer"):
            c.saveState()
            c.setFillColor(HexColor("#6D6E71"))
            c.setFont("Manuscript", 17.0)
            c.drawCentredString(cur_x + blank_w / 2.0, H_PT - (ry - 3.0), d["modeled_answer"])
            c.restoreState()
        cur_x += blank_w + 5.0
        c.setFillColor(HexColor(self.colors["text_primary_clean"]))
        c.setFont("Serif", 13.5)
        c.drawString(cur_x, H_PT - ry, d["rewrite_suffix"])

    def _draw_fill_blank_baseword_item(self, c: canvas.Canvas, comp: dict, overflow_log: list) -> None:
        b = comp["bbox_pt"]
        d = comp["data"]
        c.setFillColor(HexColor(self.colors["text_primary_clean"]))
        y_base = b["y"] + 16.0
        c.setFont("Serif", 13.5)
        c.drawString(b["x"], H_PT - y_base, f"{d['item_number']}.")
        cur_x = b["x"] + 22.0
        c.drawString(cur_x, H_PT - y_base, d["prefix"])
        cur_x += pdfmetrics.stringWidth(d["prefix"] + " ", "Serif", 13.5)

        bw = float(d.get("blank_width_pt", 140.0))
        c.setStrokeColor(HexColor(self.colors["rule_line_stroke"]))
        c.setLineWidth(0.75)
        c.line(cur_x, H_PT - (y_base + 2.0), cur_x + bw, H_PT - (y_base + 2.0))

        if d.get("base_word"):
            c.setFont("Serif-Bold", 11.5)
            c.drawCentredString(cur_x + bw / 2.0, H_PT - (y_base + 18.0), d["base_word"])

        cur_x += bw + (2.0 if d["suffix"].startswith(".") else 5.0)
        c.setFont("Serif", 13.5)
        c.drawString(cur_x, H_PT - y_base, d["suffix"])

    def _draw_circle_sentence_item(self, c: canvas.Canvas, comp: dict, overflow_log: list) -> None:
        b = comp["bbox_pt"]
        d = comp["data"]
        c.setFillColor(HexColor(self.colors["text_primary_clean"]))
        y_base = b["y"] + 16.0
        c.setFont("Serif", 13.5)
        c.drawString(b["x"], H_PT - y_base, f"{d['item_number']}.")
        draw_rich_text(
            c, b["x"] + 22.0, y_base, d["text"], "Serif", "Serif-Bold", 13.5,
            max_width=b["width"] - 22.0, overflow_log=overflow_log, ctx_id=comp["component_id"],
        )

    def _draw_word_bank_box(self, c: canvas.Canvas, comp: dict, overflow_log: list) -> None:
        b = comp["bbox_pt"]
        words = comp["data"]["words"]
        c.saveState()
        c.setStrokeColor(HexColor(self.colors["card_border_stroke"]))
        c.setLineWidth(1.0)
        c.roundRect(b["x"], y_rl(b["y"], b["height"]), b["width"], b["height"], 10.0, stroke=1, fill=0)
        c.setFillColor(HexColor(self.colors["text_primary_clean"]))
        c.setFont("Sans", 14.5)
        step = b["width"] / len(words)
        for i, w in enumerate(words):
            c.drawCentredString(b["x"] + step * (i + 0.5), H_PT - (b["y"] + b["height"] * 0.65), w)
        c.restoreState()

    def _draw_mc_bubble_abc_item(self, c: canvas.Canvas, comp: dict, overflow_log: list) -> None:
        b = comp["bbox_pt"]
        d = comp["data"]
        c.setFillColor(HexColor(self.colors["text_primary_clean"]))
        y_base = b["y"] + 16.0
        c.setFont("Serif", 13.5)
        c.drawString(b["x"], H_PT - y_base, f"{d['item_number']}.")
        c.drawString(b["x"] + 22.0, H_PT - y_base, d["prompt"])

        cy = y_base + 22.0
        for ch in d["choices"]:
            bx = b["x"] + 30.0
            c.saveState()
            c.setStrokeColor(HexColor(self.colors["answer_circle_stroke"]))
            c.setLineWidth(0.9)
            c.circle(bx, H_PT - (cy - 4.0), 6.2, stroke=1, fill=0)
            c.setFont("Sans-Bold", 8.5)
            c.drawCentredString(bx, H_PT - (cy - 1.0), ch["label"])
            c.restoreState()
            c.setFont("Serif", 13.0)
            c.drawString(bx + 14.0, H_PT - cy, ch["text"])
            cy += 20.0

    def _draw_primary_writing_line_item(self, c: canvas.Canvas, comp: dict, overflow_log: list) -> None:
        b = comp["bbox_pt"]
        d = comp["data"]
        c.setFillColor(HexColor(self.colors["text_primary_clean"]))
        y_base = b["y"] + 32.0
        c.setFont("Serif", 13.5)
        c.drawString(b["x"], H_PT - y_base, f"{d['item_number']}.")
        draw_rich_text(
            c, b["x"] + 22.0, y_base, d["prompt"], "Serif", "Serif-Bold", 13.5,
            underline_span=d.get("underlined_span"),
        )
        # 3-line primary writing guide on the right
        gx1, gx2 = 352.0, 544.0
        top_y = b["y"] + 4.0
        mid_y = b["y"] + 20.0
        bot_y = b["y"] + 36.0
        c.saveState()
        c.setStrokeColor(HexColor(self.colors["rule_line_stroke"]))
        c.setLineWidth(0.75)
        c.line(gx1, H_PT - top_y, gx2, H_PT - top_y)
        c.line(gx1, H_PT - bot_y, gx2, H_PT - bot_y)
        c.setDash(3.0, 2.5)
        c.setStrokeColor(HexColor(self.colors["dotted_guide_stroke"]))
        c.line(gx1, H_PT - mid_y, gx2, H_PT - mid_y)
        c.restoreState()

    def _draw_illustration_box(self, c: canvas.Canvas, comp: dict, overflow_log: list) -> None:
        b = comp["bbox_pt"]
        aref = comp["data"]["asset_id"]
        if aref in self.assets:
            img_path = ROOT / self.assets[aref]["file_path"]
            if img_path.exists():
                c.drawImage(
                    str(img_path),
                    b["x"],
                    y_rl(b["y"], b["height"]),
                    width=b["width"],
                    height=b["height"],
                    preserveAspectRatio=True,
                    anchor="c",
                )

    def _draw_skill_footer(self, c: canvas.Canvas, comp: dict, overflow_log: list) -> None:
        d = comp["data"]
        parity = d.get("parity", "even")
        ccls = d.get("ccls_code")
        bar_h = 22.0
        bar_y = 742.0

        c.saveState()
        if parity == "even":
            # Left gray pill bar
            c.setFillColor(HexColor(self.colors["footer_bar_fill"]))
            c.roundRect(-8.0, y_rl(bar_y, bar_h), 296.0, bar_h, 8.0, stroke=0, fill=1)
            c.setFillColor(HexColor(self.colors["text_primary_clean"]))
            c.setFont("Sans-Bold", 11.0)
            c.drawString(12.0, H_PT - (bar_y + 15.0), str(d["printed_page_number"]))
            skill_x = 42.0
            if ccls:
                cx, cy_top, r = 64.0, bar_y + 11.0, 15.5
                c.setFillColor(HexColor(self.colors["ccls_badge_fill"]))
                c.circle(cx, H_PT - cy_top, r, stroke=0, fill=1)
                c.setFillColor(HexColor(self.colors["ccls_badge_text"]))
                c.setFont("Badge-Bold", 7.2)
                parts = ccls.split()
                c.drawCentredString(cx, H_PT - (cy_top - 1.5), parts[0])
                if len(parts) > 1:
                    c.drawCentredString(cx, H_PT - (cy_top + 7.5), parts[1])
                skill_x = 88.0
            c.setFillColor(HexColor(self.colors["text_primary_clean"]))
            c.setFont("Sans", 9.5)
            c.drawString(skill_x, H_PT - (bar_y + 14.5), d["skill_title"])
            c.setFont("Sans", 8.5)
            c.drawRightString(542.0, H_PT - (bar_y + 14.5), d["copyright_text"])
        else:
            # Odd page mirrored
            c.setFillColor(HexColor(self.colors["text_primary_clean"]))
            c.setFont("Sans", 8.5)
            c.drawString(18.0, H_PT - (bar_y + 14.5), d["copyright_text"])
            c.setFillColor(HexColor(self.colors["footer_bar_fill"]))
            c.roundRect(270.0, y_rl(bar_y, bar_h), 304.4, bar_h, 8.0, stroke=0, fill=1)
            c.setFillColor(HexColor(self.colors["text_primary_clean"]))
            c.setFont("Sans", 9.5)
            c.drawString(286.0, H_PT - (bar_y + 14.5), d["skill_title"])
            if ccls:
                cx, cy_top, r = 496.0, bar_y + 11.0, 15.5
                c.setFillColor(HexColor(self.colors["ccls_badge_fill"]))
                c.circle(cx, H_PT - cy_top, r, stroke=0, fill=1)
                c.setFillColor(HexColor(self.colors["ccls_badge_text"]))
                c.setFont("Badge-Bold", 7.2)
                parts = ccls.split()
                c.drawCentredString(cx, H_PT - (cy_top - 1.5), parts[0])
                if len(parts) > 1:
                    c.drawCentredString(cx, H_PT - (cy_top + 7.5), parts[1])
            c.setFillColor(HexColor(self.colors["text_primary_clean"]))
            c.setFont("Sans-Bold", 11.0)
            c.drawRightString(548.0, H_PT - (bar_y + 15.0), str(d["printed_page_number"]))
        c.restoreState()


def main() -> None:
    OUT_PAGES_DIR.mkdir(parents=True, exist_ok=True)
    OUT_FINAL_DIR.mkdir(parents=True, exist_ok=True)
    renderer = TextbookRenderer()

    page_files = sorted((ROOT / "data" / "original" / "pages").glob("pdf_*.json"))
    results = []
    merged = fitz.open()

    for pf in page_files:
        pdata = json.loads(pf.read_text(encoding="utf-8"))
        out_pdf = OUT_PAGES_DIR / f"pdf_{pdata['physical_pdf_page']:03d}.pdf"
        res = renderer.render_page(pdata, out_pdf)
        results.append(res)
        with fitz.open(out_pdf) as sub:
            merged.insert_pdf(sub)

    merged_path = OUT_FINAL_DIR / "LF_G1_pilot_5pages.pdf"
    merged.save(str(merged_path))
    merged.close()

    print(json.dumps({
        "rendered_pages": len(results),
        "merged_pdf": str(merged_path.relative_to(ROOT)).replace("\\", "/"),
        "results": results,
    }, indent=2))


if __name__ == "__main__":
    main()
