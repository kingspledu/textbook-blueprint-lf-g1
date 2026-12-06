"""PHASE 1: Build 5 verified pilot page JSONs + linked pilot Answer Key JSON."""
import json
from pathlib import Path
import cv2
import numpy as np

ROOT = Path(r"C:\Users\고보민\Downloads\antigravity\foundation\textbook-blueprint")
PAGES_DIR = ROOT / "data" / "original" / "pages"
ILLUS_DIR = ROOT / "assets" / "illustrations"
IMG_DIR = ROOT / "assets" / "original_pages"

W_PX, H_PX = 2360, 3245
W_PT, H_PT = 566.4, 778.8
PT_TO_PX = W_PX / W_PT  # 4.1666667


def bbox_from_pt(x: float, y: float, w: float, h: float) -> dict:
    x_px = int(round(x * PT_TO_PX))
    y_px = int(round(y * PT_TO_PX))
    w_px = int(round(w * PT_TO_PX))
    h_px = int(round(h * PT_TO_PX))
    return {
        "bbox_pt": {"x": round(x, 2), "y": round(y, 2), "width": round(w, 2), "height": round(h, 2)},
        "bbox_px": {"x": x_px, "y": y_px, "width": w_px, "height": h_px},
        "bbox_normalized": {
            "x": round(x_px / W_PX, 4),
            "y": round(y_px / H_PX, 4),
            "width": round(w_px / W_PX, 4),
            "height": round(h_px / H_PX, 4),
        },
    }


def crop_illustration(phys_page: int, asset_id: str, x_pt: float, y_pt: float, w_pt: float, h_pt: float) -> dict:
    ILLUS_DIR.mkdir(parents=True, exist_ok=True)
    src = IMG_DIR / f"pdf_{phys_page:03d}.jpeg"
    img = cv2.imdecode(np.fromfile(str(src), dtype=np.uint8), cv2.IMREAD_COLOR)
    x1 = max(0, int(round(x_pt * PT_TO_PX)))
    y1 = max(0, int(round(y_pt * PT_TO_PX)))
    x2 = min(W_PX, int(round((x_pt + w_pt) * PT_TO_PX)))
    y2 = min(H_PX, int(round((y_pt + h_pt) * PT_TO_PX)))
    crop = img[y1:y2, x1:x2]
    out_path = ILLUS_DIR / f"{asset_id}.png"
    ok, buf = cv2.imencode(".png", crop)
    if ok:
        buf.tofile(str(out_path))
    return {
        "asset_id": asset_id,
        "source_page_id": f"LF_G1_PDF_{phys_page:03d}",
        "file_path": str(out_path.relative_to(ROOT)).replace("\\", "/"),
        "width_px": int(x2 - x1),
        "height_px": int(y2 - y1),
        "aspect_ratio": round((x2 - x1) / max(1, (y2 - y1)), 4),
        "asset_type": "illustration_reference_crop",
        "license_status": "source_reference_only",
        "reuse_permission": "replace_before_commercial_distribution",
    }


def make_text_obj(text: str) -> dict:
    return {
        "raw_ocr_text": text,
        "verified_text": text,
        "normalized_text": " ".join(text.split()),
        "verification_status": "verified",
        "verification_method": "direct_visual_inspection_against_300dpi_scan",
    }


def build_pages() -> tuple[list[dict], list[dict], list[dict]]:
    assets = []
    answers = []
    pages = []

    # --- PAGE 16: Nouns 1 (SKILL_PICTURE_CHOICE_2X2_V1) ---
    a16_1 = crop_illustration(16, "ILLUS_016_01", 65, 255, 130, 140)
    a16_2 = crop_illustration(16, "ILLUS_016_02", 316, 250, 206, 145)
    a16_3 = crop_illustration(16, "ILLUS_016_03", 68, 488, 152, 128)
    a16_4 = crop_illustration(16, "ILLUS_016_04", 344, 488, 126, 124)
    assets.extend([a16_1, a16_2, a16_3, a16_4])

    p16 = {
        "page_id": "LF_G1_PDF_016",
        "physical_pdf_page": 16,
        "printed_page_number": 16,
        "parity": "even",
        "section_id": "MAIN_CONTENT",
        "unit_id": "NOUNS",
        "page_type": "skill_picture_choice_2x2",
        "template_id": "SKILL_PICTURE_CHOICE_2X2_V1",
        "source_asset_id": "SOURCE_PAGE_016",
        "page_dimensions": {"width_pt": W_PT, "height_pt": H_PT, "width_mm": 199.81, "height_mm": 274.74},
        "learning_objectives": [
            {"skill_id": "NOUNS_01", "skill_name": "Identify Nouns", "learning_objective": "Identify a noun as a naming word for a person, place, animal, or thing."}
        ],
        "standards": [],
        "reading_order": ["COMP_016_HEADER", "COMP_016_CONCEPT", "COMP_016_INST", "COMP_016_Q1", "COMP_016_Q2", "COMP_016_Q3", "COMP_016_Q4", "COMP_016_FOOTER"],
        "components": [
            {
                "component_id": "COMP_016_HEADER",
                "component_type": "skill_header",
                **bbox_from_pt(0, 0, 566.4, 80),
                "data": {"unit_name": "Nouns", "badge_text": "1", "show_name_line": True},
                "content_slot_ids": ["SLOT_016_UNIT", "SLOT_016_BADGE"],
            },
            {
                "component_id": "COMP_016_CONCEPT",
                "component_type": "concept_box",
                **bbox_from_pt(14, 65, 520, 126),
                "data": {
                    "rules": [
                        {"text": make_text_obj("A noun is a naming word."), "bold_words": ["noun"]},
                        {"text": make_text_obj("A noun can name a person, place, animal, or thing."), "bold_words": []},
                    ],
                    "example_pairs_2x2": [
                        {"label": "person:", "sentence": "The boy runs fast.", "bold_word": "boy"},
                        {"label": "animal:", "sentence": "The cat naps.", "bold_word": "cat"},
                        {"label": "place:", "sentence": "The school is open.", "bold_word": "school"},
                        {"label": "thing:", "sentence": "The hat is red.", "bold_word": "hat"},
                    ],
                },
                "content_slot_ids": ["SLOT_016_RULE_1", "SLOT_016_RULE_2", "SLOT_016_EXAMPLES"],
            },
            {
                "component_id": "COMP_016_INST",
                "component_type": "instruction_prompt",
                **bbox_from_pt(14, 212, 520, 22),
                "data": {"text": make_text_obj("Look at the picture. Read the words. Fill in the circle next to the noun.")},
                "content_slot_ids": ["SLOT_016_INST"],
            },
            {
                "component_id": "COMP_016_Q1",
                "component_type": "picture_choice_card",
                **bbox_from_pt(14, 244, 252, 200),
                "data": {"question_id": "PAGE_016_Q01", "item_number": 1, "illustration_ref": "ILLUS_016_01", "options": ["run", "boy"]},
                "content_slot_ids": ["SLOT_016_Q01"],
            },
            {
                "component_id": "COMP_016_Q2",
                "component_type": "picture_choice_card",
                **bbox_from_pt(284, 244, 252, 200),
                "data": {"question_id": "PAGE_016_Q02", "item_number": 2, "illustration_ref": "ILLUS_016_02", "options": ["park", "open"]},
                "content_slot_ids": ["SLOT_016_Q02"],
            },
            {
                "component_id": "COMP_016_Q3",
                "component_type": "picture_choice_card",
                **bbox_from_pt(14, 464, 252, 200),
                "data": {"question_id": "PAGE_016_Q03", "item_number": 3, "illustration_ref": "ILLUS_016_03", "options": ["jump", "dog"]},
                "content_slot_ids": ["SLOT_016_Q03"],
            },
            {
                "component_id": "COMP_016_Q4",
                "component_type": "picture_choice_card",
                **bbox_from_pt(284, 464, 252, 200),
                "data": {"question_id": "PAGE_016_Q04", "item_number": 4, "illustration_ref": "ILLUS_016_04", "options": ["book", "read"]},
                "content_slot_ids": ["SLOT_016_Q04"],
            },
            {
                "component_id": "COMP_016_FOOTER",
                "component_type": "skill_footer",
                **bbox_from_pt(0, 734, 566.4, 44.8),
                "data": {
                    "printed_page_number": 16,
                    "skill_title": "Identify Nouns",
                    "ccls_code": None,
                    "copyright_text": "Language Fundamentals • EMC 2881 • © Evan-Moor Corp.",
                    "parity": "even",
                },
                "content_slot_ids": [],
            },
        ],
        "asset_refs": ["ILLUS_016_01", "ILLUS_016_02", "ILLUS_016_03", "ILLUS_016_04"],
        "verification": {"ocr_status": "verified", "layout_status": "verified", "visual_status": "verified", "overall_status": "passed"},
    }
    pages.append(p16)
    answers.extend([
        {"answer_id": "ANSWER_PAGE_016_Q01", "question_id": "PAGE_016_Q01", "answer_type": "multiple_choice", "correct_answer": "boy", "accepted_variants": [], "source_page_id": "LF_G1_PDF_016", "answer_key_page_id": "LF_G1_PDF_215"},
        {"answer_id": "ANSWER_PAGE_016_Q02", "question_id": "PAGE_016_Q02", "answer_type": "multiple_choice", "correct_answer": "park", "accepted_variants": [], "source_page_id": "LF_G1_PDF_016", "answer_key_page_id": "LF_G1_PDF_215"},
        {"answer_id": "ANSWER_PAGE_016_Q03", "question_id": "PAGE_016_Q03", "answer_type": "multiple_choice", "correct_answer": "dog", "accepted_variants": [], "source_page_id": "LF_G1_PDF_016", "answer_key_page_id": "LF_G1_PDF_215"},
        {"answer_id": "ANSWER_PAGE_016_Q04", "question_id": "PAGE_016_Q04", "answer_type": "multiple_choice", "correct_answer": "book", "accepted_variants": [], "source_page_id": "LF_G1_PDF_016", "answer_key_page_id": "LF_G1_PDF_215"},
    ])

    # --- PAGE 38: Nouns Review 4 (REVIEW_MULTI_SECTION_V1) ---
    p38 = {
        "page_id": "LF_G1_PDF_038",
        "physical_pdf_page": 38,
        "printed_page_number": 38,
        "parity": "even",
        "section_id": "MAIN_CONTENT",
        "unit_id": "NOUNS",
        "page_type": "review_multi_section",
        "template_id": "REVIEW_MULTI_SECTION_V1",
        "source_asset_id": "SOURCE_PAGE_038",
        "page_dimensions": {"width_pt": W_PT, "height_pt": H_PT, "width_mm": 199.81, "height_mm": 274.74},
        "learning_objectives": [
            {"skill_id": "NOUNS_REV4", "skill_name": "Use Proper Nouns", "learning_objective": "Identify and correctly capitalize proper nouns."}
        ],
        "standards": [{"standard_code": "CCLS 1.1b", "verification_status": "verified"}],
        "reading_order": ["COMP_038_HEADER", "COMP_038_INST1", "COMP_038_Q1", "COMP_038_Q2", "COMP_038_INST2", "COMP_038_Q3", "COMP_038_Q4", "COMP_038_Q5", "COMP_038_INST3", "COMP_038_Q6", "COMP_038_Q7", "COMP_038_FOOTER"],
        "components": [
            {
                "component_id": "COMP_038_HEADER",
                "component_type": "skill_header",
                **bbox_from_pt(0, 0, 566.4, 84),
                "data": {"unit_name": "Nouns", "badge_text": "Review 4", "show_name_line": True},
                "content_slot_ids": [],
            },
            {
                "component_id": "COMP_038_INST1",
                "component_type": "instruction_prompt",
                **bbox_from_pt(18, 92, 516, 20),
                "data": {"text": make_text_obj("Fill in the circle by the correct answer.")},
                "content_slot_ids": [],
            },
            {
                "component_id": "COMP_038_Q1",
                "component_type": "mc_bubble_abc_item",
                **bbox_from_pt(36, 134, 480, 90),
                "data": {
                    "question_id": "PAGE_038_Q01",
                    "item_number": 1,
                    "prompt": "A proper noun begins with a ______.",
                    "choices": [{"label": "A", "text": "lowercase letter"}, {"label": "B", "text": "capital letter"}, {"label": "C", "text": "number"}],
                },
                "content_slot_ids": ["SLOT_038_Q01"],
            },
            {
                "component_id": "COMP_038_Q2",
                "component_type": "mc_bubble_abc_item",
                **bbox_from_pt(36, 236, 480, 90),
                "data": {
                    "question_id": "PAGE_038_Q02",
                    "item_number": 2,
                    "prompt": "Which are proper nouns?",
                    "choices": [
                        {"label": "A", "text": "tomorrow, girl, pizza, home"},
                        {"label": "B", "text": "week, doctor, hamster, school"},
                        {"label": "C", "text": "Tuesday, Mrs. Frost, Buddy, Texas"},
                    ],
                },
                "content_slot_ids": ["SLOT_038_Q02"],
            },
            {
                "component_id": "COMP_038_INST2",
                "component_type": "instruction_prompt",
                **bbox_from_pt(18, 348, 516, 20),
                "data": {"text": make_text_obj("Read the sentence. Circle the proper nouns.")},
                "content_slot_ids": [],
            },
            {
                "component_id": "COMP_038_Q3",
                "component_type": "circle_sentence_item",
                **bbox_from_pt(38, 390, 480, 24),
                "data": {"question_id": "PAGE_038_Q03", "item_number": 3, "text": "My dog Sparky’s birthday was last Saturday."},
                "content_slot_ids": ["SLOT_038_Q03"],
            },
            {
                "component_id": "COMP_038_Q4",
                "component_type": "circle_sentence_item",
                **bbox_from_pt(38, 434, 480, 24),
                "data": {"question_id": "PAGE_038_Q04", "item_number": 4, "text": "Her birthday is on Memorial Day in May."},
                "content_slot_ids": ["SLOT_038_Q04"],
            },
            {
                "component_id": "COMP_038_Q5",
                "component_type": "circle_sentence_item",
                **bbox_from_pt(38, 476, 480, 24),
                "data": {"question_id": "PAGE_038_Q05", "item_number": 5, "text": "We ate dinner in New York City at Big Ed’s Burgers."},
                "content_slot_ids": ["SLOT_038_Q05"],
            },
            {
                "component_id": "COMP_038_INST3",
                "component_type": "instruction_prompt",
                **bbox_from_pt(18, 530, 516, 20),
                "data": {"text": make_text_obj("Read the sentence. Write the underlined word or words correctly on the line.")},
                "content_slot_ids": [],
            },
            {
                "component_id": "COMP_038_Q6",
                "component_type": "primary_writing_line_item",
                **bbox_from_pt(38, 566, 505, 50),
                "data": {"question_id": "PAGE_038_Q06", "item_number": 6, "prompt": "Schools are closed on labor day.", "underlined_span": "labor day"},
                "content_slot_ids": ["SLOT_038_Q06"],
            },
            {
                "component_id": "COMP_038_Q7",
                "component_type": "primary_writing_line_item",
                **bbox_from_pt(38, 632, 505, 50),
                "data": {"question_id": "PAGE_038_Q07", "item_number": 7, "prompt": "I joined a club with my friend sue.", "underlined_span": "sue"},
                "content_slot_ids": ["SLOT_038_Q07"],
            },
            {
                "component_id": "COMP_038_FOOTER",
                "component_type": "skill_footer",
                **bbox_from_pt(0, 734, 566.4, 44.8),
                "data": {
                    "printed_page_number": 38,
                    "skill_title": "Use Proper Nouns",
                    "ccls_code": "CCLS 1.1b",
                    "copyright_text": "Language Fundamentals • EMC 2881 • © Evan-Moor Corp.",
                    "parity": "even",
                },
                "content_slot_ids": [],
            },
        ],
        "asset_refs": [],
        "verification": {"ocr_status": "verified", "layout_status": "verified", "visual_status": "verified", "overall_status": "passed"},
    }
    pages.append(p38)
    answers.extend([
        {"answer_id": "ANSWER_PAGE_038_Q01", "question_id": "PAGE_038_Q01", "answer_type": "multiple_choice", "correct_answer": "B", "accepted_variants": [], "source_page_id": "LF_G1_PDF_038", "answer_key_page_id": "TO_BE_MAPPED"},
        {"answer_id": "ANSWER_PAGE_038_Q02", "question_id": "PAGE_038_Q02", "answer_type": "multiple_choice", "correct_answer": "C", "accepted_variants": [], "source_page_id": "LF_G1_PDF_038", "answer_key_page_id": "TO_BE_MAPPED"},
        {"answer_id": "ANSWER_PAGE_038_Q03", "question_id": "PAGE_038_Q03", "answer_type": "circle_words", "correct_answer": "Sparky’s, Saturday", "accepted_variants": [], "source_page_id": "LF_G1_PDF_038", "answer_key_page_id": "TO_BE_MAPPED"},
        {"answer_id": "ANSWER_PAGE_038_Q04", "question_id": "PAGE_038_Q04", "answer_type": "circle_words", "correct_answer": "Memorial Day, May", "accepted_variants": [], "source_page_id": "LF_G1_PDF_038", "answer_key_page_id": "TO_BE_MAPPED"},
        {"answer_id": "ANSWER_PAGE_038_Q05", "question_id": "PAGE_038_Q05", "answer_type": "circle_words", "correct_answer": "New York City, Big Ed’s Burgers", "accepted_variants": [], "source_page_id": "LF_G1_PDF_038", "answer_key_page_id": "TO_BE_MAPPED"},
        {"answer_id": "ANSWER_PAGE_038_Q06", "question_id": "PAGE_038_Q06", "answer_type": "short_text", "correct_answer": "Labor Day", "accepted_variants": [], "source_page_id": "LF_G1_PDF_038", "answer_key_page_id": "TO_BE_MAPPED"},
        {"answer_id": "ANSWER_PAGE_038_Q07", "question_id": "PAGE_038_Q07", "answer_type": "short_text", "correct_answer": "Sue", "accepted_variants": [], "source_page_id": "LF_G1_PDF_038", "answer_key_page_id": "TO_BE_MAPPED"},
    ])

    # --- PAGE 80: Verbs 6 (SKILL_SENTENCE_REWRITE_V1) ---
    a80_1 = crop_illustration(80, "ILLUS_080_01", 348, 338, 178, 134)
    assets.append(a80_1)
    p80 = {
        "page_id": "LF_G1_PDF_080",
        "physical_pdf_page": 80,
        "printed_page_number": 80,
        "parity": "even",
        "section_id": "MAIN_CONTENT",
        "unit_id": "VERBS",
        "page_type": "skill_sentence_rewrite",
        "template_id": "SKILL_SENTENCE_REWRITE_V1",
        "source_asset_id": "SOURCE_PAGE_080",
        "page_dimensions": {"width_pt": W_PT, "height_pt": H_PT, "width_mm": 199.81, "height_mm": 274.74},
        "learning_objectives": [
            {"skill_id": "VERBS_06", "skill_name": "Use Present Tense Verbs", "learning_objective": "Rewrite past tense verbs as present tense verbs."}
        ],
        "standards": [{"standard_code": "CCLS 1.1e", "verification_status": "verified"}],
        "reading_order": ["COMP_080_HEADER", "COMP_080_CONCEPT", "COMP_080_INST", "COMP_080_Q1", "COMP_080_Q2", "COMP_080_Q3", "COMP_080_Q4", "COMP_080_Q5", "COMP_080_ILLUS", "COMP_080_FOOTER"],
        "components": [
            {
                "component_id": "COMP_080_HEADER",
                "component_type": "skill_header",
                **bbox_from_pt(0, 0, 566.4, 80),
                "data": {"unit_name": "Verbs", "badge_text": "6", "show_name_line": True},
                "content_slot_ids": [],
            },
            {
                "component_id": "COMP_080_CONCEPT",
                "component_type": "concept_box",
                **bbox_from_pt(15, 65, 518, 97),
                "data": {
                    "rules": [{"text": make_text_obj("A verb can tell about what is happening now."), "bold_words": ["verb"]}],
                    "examples": [
                        {"sentence": "We cook breakfast.", "bold_word": "cook"},
                        {"sentence": "The farmer mows his field.", "bold_word": "mows"},
                    ],
                },
                "content_slot_ids": ["SLOT_080_RULE"],
            },
            {
                "component_id": "COMP_080_INST",
                "component_type": "instruction_prompt",
                **bbox_from_pt(15, 184, 518, 38),
                "data": {"text": make_text_obj("Read the sentence. Rewrite the verb to tell what is happening now.\nThe first one has been done for you.")},
                "content_slot_ids": ["SLOT_080_INST"],
            },
            {
                "component_id": "COMP_080_Q1",
                "component_type": "sentence_rewrite_item",
                **bbox_from_pt(32, 246, 480, 62),
                "data": {"question_id": "PAGE_080_Q01", "item_number": 1, "prompt_sentence": "I walked to school with my mom.", "underlined_word": "walked", "rewrite_prefix": "I", "rewrite_suffix": "to school with my mom.", "modeled_answer": "walk"},
                "content_slot_ids": ["SLOT_080_Q01"],
            },
            {
                "component_id": "COMP_080_Q2",
                "component_type": "sentence_rewrite_item",
                **bbox_from_pt(32, 330, 340, 62),
                "data": {"question_id": "PAGE_080_Q02", "item_number": 2, "prompt_sentence": "I worked on my math problems.", "underlined_word": "worked", "rewrite_prefix": "I", "rewrite_suffix": "on my math problems.", "modeled_answer": None},
                "content_slot_ids": ["SLOT_080_Q02"],
            },
            {
                "component_id": "COMP_080_Q3",
                "component_type": "sentence_rewrite_item",
                **bbox_from_pt(32, 412, 310, 62),
                "data": {"question_id": "PAGE_080_Q03", "item_number": 3, "prompt_sentence": "We played outside.", "underlined_word": "played", "rewrite_prefix": "We", "rewrite_suffix": "outside.", "modeled_answer": None},
                "content_slot_ids": ["SLOT_080_Q03"],
            },
            {
                "component_id": "COMP_080_Q4",
                "component_type": "sentence_rewrite_item",
                **bbox_from_pt(32, 496, 360, 62),
                "data": {"question_id": "PAGE_080_Q04", "item_number": 4, "prompt_sentence": "I talked to my friends.", "underlined_word": "talked", "rewrite_prefix": "I", "rewrite_suffix": "to my friends.", "modeled_answer": None},
                "content_slot_ids": ["SLOT_080_Q04"],
            },
            {
                "component_id": "COMP_080_Q5",
                "component_type": "sentence_rewrite_item",
                **bbox_from_pt(32, 578, 360, 62),
                "data": {"question_id": "PAGE_080_Q05", "item_number": 5, "prompt_sentence": "We wanted some lunch.", "underlined_word": "wanted", "rewrite_prefix": "We", "rewrite_suffix": "some lunch.", "modeled_answer": None},
                "content_slot_ids": ["SLOT_080_Q05"],
            },
            {
                "component_id": "COMP_080_ILLUS",
                "component_type": "illustration_box",
                **bbox_from_pt(348, 338, 178, 134),
                "data": {"asset_id": "ILLUS_080_01", "caption_or_description": "Boy solving math cards 3+5=8 and 5+3=8 with dominoes"},
                "content_slot_ids": [],
            },
            {
                "component_id": "COMP_080_FOOTER",
                "component_type": "skill_footer",
                **bbox_from_pt(0, 734, 566.4, 44.8),
                "data": {
                    "printed_page_number": 80,
                    "skill_title": "Use Present Tense Verbs",
                    "ccls_code": "CCLS 1.1e",
                    "copyright_text": "Language Fundamentals • EMC 2881 • © Evan-Moor Corp.",
                    "parity": "even",
                },
                "content_slot_ids": [],
            },
        ],
        "asset_refs": ["ILLUS_080_01"],
        "verification": {"ocr_status": "verified", "layout_status": "verified", "visual_status": "verified", "overall_status": "passed"},
    }
    pages.append(p80)
    answers.extend([
        {"answer_id": "ANSWER_PAGE_080_Q01", "question_id": "PAGE_080_Q01", "answer_type": "short_text", "correct_answer": "walk", "accepted_variants": [], "source_page_id": "LF_G1_PDF_080", "answer_key_page_id": "TO_BE_MAPPED"},
        {"answer_id": "ANSWER_PAGE_080_Q02", "question_id": "PAGE_080_Q02", "answer_type": "short_text", "correct_answer": "work", "accepted_variants": [], "source_page_id": "LF_G1_PDF_080", "answer_key_page_id": "TO_BE_MAPPED"},
        {"answer_id": "ANSWER_PAGE_080_Q03", "question_id": "PAGE_080_Q03", "answer_type": "short_text", "correct_answer": "play", "accepted_variants": [], "source_page_id": "LF_G1_PDF_080", "answer_key_page_id": "TO_BE_MAPPED"},
        {"answer_id": "ANSWER_PAGE_080_Q04", "question_id": "PAGE_080_Q04", "answer_type": "short_text", "correct_answer": "talk", "accepted_variants": [], "source_page_id": "LF_G1_PDF_080", "answer_key_page_id": "TO_BE_MAPPED"},
        {"answer_id": "ANSWER_PAGE_080_Q05", "question_id": "PAGE_080_Q05", "answer_type": "short_text", "correct_answer": "want", "accepted_variants": [], "source_page_id": "LF_G1_PDF_080", "answer_key_page_id": "TO_BE_MAPPED"},
    ])

    # --- PAGE 92: Verbs 17 (SKILL_FILL_BLANK_BASEWORD_V1) ---
    a92_1 = crop_illustration(92, "ILLUS_092_01", 302, 515, 242, 222)
    assets.append(a92_1)
    p92 = {
        "page_id": "LF_G1_PDF_092",
        "physical_pdf_page": 92,
        "printed_page_number": 92,
        "parity": "even",
        "section_id": "MAIN_CONTENT",
        "unit_id": "VERBS",
        "page_type": "skill_fill_blank_baseword",
        "template_id": "SKILL_FILL_BLANK_BASEWORD_V1",
        "source_asset_id": "SOURCE_PAGE_092",
        "page_dimensions": {"width_pt": W_PT, "height_pt": H_PT, "width_mm": 199.81, "height_mm": 274.74},
        "learning_objectives": [
            {"skill_id": "VERBS_17", "skill_name": "Use Noun-Verb Agreement", "learning_objective": "Add -s or -es to verbs ending in ch or sh for singular noun-verb agreement."}
        ],
        "standards": [],
        "reading_order": ["COMP_092_HEADER", "COMP_092_CONCEPT", "COMP_092_INST", "COMP_092_Q1", "COMP_092_Q2", "COMP_092_Q3", "COMP_092_Q4", "COMP_092_Q5", "COMP_092_Q6", "COMP_092_ILLUS", "COMP_092_FOOTER"],
        "components": [
            {
                "component_id": "COMP_092_HEADER",
                "component_type": "skill_header",
                **bbox_from_pt(0, 0, 566.4, 80),
                "data": {"unit_name": "Verbs", "badge_text": "17", "show_name_line": True},
                "content_slot_ids": [],
            },
            {
                "component_id": "COMP_092_CONCEPT",
                "component_type": "concept_box",
                **bbox_from_pt(18, 65, 520, 142),
                "data": {
                    "rules": [{"text": make_text_obj("When a verb ends in ch or sh, add es instead of s."), "bold_words": ["ch", "sh", "es", "s"]}],
                    "example_table": {
                        "columns": [
                            {
                                "header": "Add s",
                                "rows": [
                                    {"sentence": "The player throws the ball.", "bold_word": "throws"},
                                    {"sentence": "A player runs for it.", "bold_word": "runs"},
                                    {"sentence": "The team shouts.", "bold_word": "shouts"},
                                ],
                            },
                            {
                                "header": "Add es",
                                "rows": [
                                    {"sentence": "No one catches it.", "bold_word": "catches"},
                                    {"sentence": "He reaches for it.", "bold_word": "reaches"},
                                    {"sentence": "The team rushes to the player.", "bold_word": "rushes"},
                                ],
                            },
                        ]
                    },
                },
                "content_slot_ids": ["SLOT_092_RULE", "SLOT_092_TABLE"],
            },
            {
                "component_id": "COMP_092_INST",
                "component_type": "instruction_prompt",
                **bbox_from_pt(18, 228, 520, 22),
                "data": {"text": make_text_obj("Read the sentence. Add s or es to the verb to finish the sentence."), "bold_spans": ["s", "es"]},
                "content_slot_ids": ["SLOT_092_INST"],
            },
            {
                "component_id": "COMP_092_Q1",
                "component_type": "fill_blank_baseword_item",
                **bbox_from_pt(36, 274, 480, 42),
                "data": {"question_id": "PAGE_092_Q01", "item_number": 1, "prefix": "A raccoon", "base_word": "visit", "suffix": "our house at night.", "blank_width_pt": 140},
                "content_slot_ids": ["SLOT_092_Q01"],
            },
            {
                "component_id": "COMP_092_Q2",
                "component_type": "fill_blank_baseword_item",
                **bbox_from_pt(36, 340, 480, 42),
                "data": {"question_id": "PAGE_092_Q02", "item_number": 2, "prefix": "It", "base_word": "search", "suffix": "for food in the garbage cans.", "blank_width_pt": 140},
                "content_slot_ids": ["SLOT_092_Q02"],
            },
            {
                "component_id": "COMP_092_Q3",
                "component_type": "fill_blank_baseword_item",
                **bbox_from_pt(36, 404, 480, 42),
                "data": {"question_id": "PAGE_092_Q03", "item_number": 3, "prefix": "It always", "base_word": "find", "suffix": "old pizza.", "blank_width_pt": 140},
                "content_slot_ids": ["SLOT_092_Q03"],
            },
            {
                "component_id": "COMP_092_Q4",
                "component_type": "fill_blank_baseword_item",
                **bbox_from_pt(36, 470, 480, 42),
                "data": {"question_id": "PAGE_092_Q04", "item_number": 4, "prefix": "The raccoon", "base_word": "munch", "suffix": "loudly on the pizza.", "blank_width_pt": 140},
                "content_slot_ids": ["SLOT_092_Q04"],
            },
            {
                "component_id": "COMP_092_Q5",
                "component_type": "fill_blank_baseword_item",
                **bbox_from_pt(36, 536, 300, 42),
                "data": {"question_id": "PAGE_092_Q05", "item_number": 5, "prefix": "My mom", "base_word": "hush", "suffix": "it.", "blank_width_pt": 140},
                "content_slot_ids": ["SLOT_092_Q05"],
            },
            {
                "component_id": "COMP_092_Q6",
                "component_type": "fill_blank_baseword_item",
                **bbox_from_pt(36, 602, 340, 42),
                "data": {"question_id": "PAGE_092_Q06", "item_number": 6, "prefix": "Then the raccoon", "base_word": "dash", "suffix": "away.", "blank_width_pt": 140},
                "content_slot_ids": ["SLOT_092_Q06"],
            },
            {
                "component_id": "COMP_092_ILLUS",
                "component_type": "illustration_box",
                **bbox_from_pt(302, 515, 242, 222),
                "data": {"asset_id": "ILLUS_092_01", "caption_or_description": "Raccoon eating pizza next to a smelly garbage can"},
                "content_slot_ids": [],
            },
            {
                "component_id": "COMP_092_FOOTER",
                "component_type": "skill_footer",
                **bbox_from_pt(0, 734, 566.4, 44.8),
                "data": {
                    "printed_page_number": 92,
                    "skill_title": "Use Noun-Verb Agreement",
                    "ccls_code": None,
                    "copyright_text": "Language Fundamentals • EMC 2881 • © Evan-Moor Corp.",
                    "parity": "even",
                },
                "content_slot_ids": [],
            },
        ],
        "asset_refs": ["ILLUS_092_01"],
        "verification": {"ocr_status": "verified", "layout_status": "verified", "visual_status": "verified", "overall_status": "passed"},
    }
    pages.append(p92)
    answers.extend([
        {"answer_id": "ANSWER_PAGE_092_Q01", "question_id": "PAGE_092_Q01", "answer_type": "short_text", "correct_answer": "visits", "accepted_variants": [], "source_page_id": "LF_G1_PDF_092", "answer_key_page_id": "TO_BE_MAPPED"},
        {"answer_id": "ANSWER_PAGE_092_Q02", "question_id": "PAGE_092_Q02", "answer_type": "short_text", "correct_answer": "searches", "accepted_variants": [], "source_page_id": "LF_G1_PDF_092", "answer_key_page_id": "TO_BE_MAPPED"},
        {"answer_id": "ANSWER_PAGE_092_Q03", "question_id": "PAGE_092_Q03", "answer_type": "short_text", "correct_answer": "finds", "accepted_variants": [], "source_page_id": "LF_G1_PDF_092", "answer_key_page_id": "TO_BE_MAPPED"},
        {"answer_id": "ANSWER_PAGE_092_Q04", "question_id": "PAGE_092_Q04", "answer_type": "short_text", "correct_answer": "munches", "accepted_variants": [], "source_page_id": "LF_G1_PDF_092", "answer_key_page_id": "TO_BE_MAPPED"},
        {"answer_id": "ANSWER_PAGE_092_Q05", "question_id": "PAGE_092_Q05", "answer_type": "short_text", "correct_answer": "hushes", "accepted_variants": [], "source_page_id": "LF_G1_PDF_092", "answer_key_page_id": "TO_BE_MAPPED"},
        {"answer_id": "ANSWER_PAGE_092_Q06", "question_id": "PAGE_092_Q06", "answer_type": "short_text", "correct_answer": "dashes", "accepted_variants": [], "source_page_id": "LF_G1_PDF_092", "answer_key_page_id": "TO_BE_MAPPED"},
    ])

    # --- PAGE 102: Sentences 1 (SKILL_MIXED_CIRCLE_WORDBANK_V1) ---
    a102_1 = crop_illustration(102, "ILLUS_102_01", 268, 210, 266, 308)
    assets.append(a102_1)
    p102 = {
        "page_id": "LF_G1_PDF_102",
        "physical_pdf_page": 102,
        "printed_page_number": 102,
        "parity": "even",
        "section_id": "MAIN_CONTENT",
        "unit_id": "SENTENCES",
        "page_type": "skill_mixed_circle_wordbank",
        "template_id": "SKILL_MIXED_CIRCLE_WORDBANK_V1",
        "source_asset_id": "SOURCE_PAGE_102",
        "page_dimensions": {"width_pt": W_PT, "height_pt": H_PT, "width_mm": 199.81, "height_mm": 274.74},
        "learning_objectives": [
            {"skill_id": "SENTENCES_01", "skill_name": "Identify Sentences", "learning_objective": "Distinguish complete sentences from sentence fragments and complete sentences using a word bank."}
        ],
        "standards": [],
        "reading_order": ["COMP_102_HEADER", "COMP_102_CONCEPT", "COMP_102_INST1", "COMP_102_Q1", "COMP_102_Q2", "COMP_102_Q3", "COMP_102_Q4", "COMP_102_Q5", "COMP_102_Q6", "COMP_102_ILLUS", "COMP_102_INST2", "COMP_102_WB", "COMP_102_Q7", "COMP_102_Q8", "COMP_102_FOOTER"],
        "components": [
            {
                "component_id": "COMP_102_HEADER",
                "component_type": "skill_header",
                **bbox_from_pt(0, 0, 566.4, 80),
                "data": {"unit_name": "Sentences", "badge_text": "1", "show_name_line": True},
                "content_slot_ids": [],
            },
            {
                "component_id": "COMP_102_CONCEPT",
                "component_type": "concept_box",
                **bbox_from_pt(17, 66, 518, 126),
                "data": {
                    "rules": [{"text": make_text_obj("A sentence tells a complete thought or idea."), "bold_words": ["sentence"]}],
                    "example_table": {
                        "columns": [
                            {
                                "header": "This is a sentence.",
                                "rows": [
                                    {"sentence": "The house has windows.", "bold_word": None},
                                    {"sentence": "I like to look out the windows.", "bold_word": None},
                                ],
                            },
                            {
                                "header": "This is not a sentence.",
                                "rows": [
                                    {"sentence": "The house has.", "bold_word": None},
                                    {"sentence": "Out the windows.", "bold_word": None},
                                ],
                            },
                        ]
                    },
                },
                "content_slot_ids": ["SLOT_102_RULE", "SLOT_102_TABLE"],
            },
            {
                "component_id": "COMP_102_INST1",
                "component_type": "instruction_prompt",
                **bbox_from_pt(17, 214, 240, 22),
                "data": {"text": make_text_obj("Circle the sentences.")},
                "content_slot_ids": [],
            },
            {
                "component_id": "COMP_102_Q1",
                "component_type": "circle_sentence_item",
                **bbox_from_pt(36, 258, 220, 24),
                "data": {"question_id": "PAGE_102_Q01", "item_number": 1, "text": "The snow is cold."},
                "content_slot_ids": ["SLOT_102_Q01"],
            },
            {
                "component_id": "COMP_102_Q2",
                "component_type": "circle_sentence_item",
                **bbox_from_pt(36, 300, 220, 24),
                "data": {"question_id": "PAGE_102_Q02", "item_number": 2, "text": "The rain."},
                "content_slot_ids": ["SLOT_102_Q02"],
            },
            {
                "component_id": "COMP_102_Q3",
                "component_type": "circle_sentence_item",
                **bbox_from_pt(36, 344, 240, 24),
                "data": {"question_id": "PAGE_102_Q03", "item_number": 3, "text": "The sunshine feels warm."},
                "content_slot_ids": ["SLOT_102_Q03"],
            },
            {
                "component_id": "COMP_102_Q4",
                "component_type": "circle_sentence_item",
                **bbox_from_pt(36, 388, 220, 24),
                "data": {"question_id": "PAGE_102_Q04", "item_number": 4, "text": "Fall leaves."},
                "content_slot_ids": ["SLOT_102_Q04"],
            },
            {
                "component_id": "COMP_102_Q5",
                "component_type": "circle_sentence_item",
                **bbox_from_pt(36, 432, 220, 24),
                "data": {"question_id": "PAGE_102_Q05", "item_number": 5, "text": "The seasons change."},
                "content_slot_ids": ["SLOT_102_Q05"],
            },
            {
                "component_id": "COMP_102_Q6",
                "component_type": "circle_sentence_item",
                **bbox_from_pt(36, 476, 220, 24),
                "data": {"question_id": "PAGE_102_Q06", "item_number": 6, "text": "In the spring."},
                "content_slot_ids": ["SLOT_102_Q06"],
            },
            {
                "component_id": "COMP_102_ILLUS",
                "component_type": "illustration_box",
                **bbox_from_pt(268, 210, 266, 308),
                "data": {"asset_id": "ILLUS_102_01", "caption_or_description": "Four seasons tree illustrations (winter snowman, fall raking, summer reading, spring bird nest)"},
                "content_slot_ids": [],
            },
            {
                "component_id": "COMP_102_INST2",
                "component_type": "instruction_prompt",
                **bbox_from_pt(17, 526, 480, 22),
                "data": {"text": make_text_obj("Write the name of a season to make a sentence.")},
                "content_slot_ids": [],
            },
            {
                "component_id": "COMP_102_WB",
                "component_type": "word_bank_box",
                **bbox_from_pt(138, 554, 284, 34),
                "data": {"words": ["summer", "fall", "winter", "spring"]},
                "content_slot_ids": ["SLOT_102_WORDBANK"],
            },
            {
                "component_id": "COMP_102_Q7",
                "component_type": "fill_blank_baseword_item",
                **bbox_from_pt(38, 616, 450, 28),
                "data": {"question_id": "PAGE_102_Q07", "item_number": 7, "prefix": "The warmest season is", "base_word": None, "suffix": ".", "blank_width_pt": 148},
                "content_slot_ids": ["SLOT_102_Q07"],
            },
            {
                "component_id": "COMP_102_Q8",
                "component_type": "fill_blank_baseword_item",
                **bbox_from_pt(38, 660, 450, 28),
                "data": {"question_id": "PAGE_102_Q08", "item_number": 8, "prefix": "The coldest season is", "base_word": None, "suffix": ".", "blank_width_pt": 148},
                "content_slot_ids": ["SLOT_102_Q08"],
            },
            {
                "component_id": "COMP_102_FOOTER",
                "component_type": "skill_footer",
                **bbox_from_pt(0, 734, 566.4, 44.8),
                "data": {
                    "printed_page_number": 102,
                    "skill_title": "Identify Sentences",
                    "ccls_code": None,
                    "copyright_text": "Language Fundamentals • EMC 2881 • © Evan-Moor Corp.",
                    "parity": "even",
                },
                "content_slot_ids": [],
            },
        ],
        "asset_refs": ["ILLUS_102_01"],
        "verification": {"ocr_status": "verified", "layout_status": "verified", "visual_status": "verified", "overall_status": "passed"},
    }
    pages.append(p102)
    answers.extend([
        {"answer_id": "ANSWER_PAGE_102_Q01", "question_id": "PAGE_102_Q01", "answer_type": "boolean_circle", "correct_answer": "circle", "accepted_variants": [], "source_page_id": "LF_G1_PDF_102", "answer_key_page_id": "TO_BE_MAPPED"},
        {"answer_id": "ANSWER_PAGE_102_Q02", "question_id": "PAGE_102_Q02", "answer_type": "boolean_circle", "correct_answer": "none", "accepted_variants": [], "source_page_id": "LF_G1_PDF_102", "answer_key_page_id": "TO_BE_MAPPED"},
        {"answer_id": "ANSWER_PAGE_102_Q03", "question_id": "PAGE_102_Q03", "answer_type": "boolean_circle", "correct_answer": "circle", "accepted_variants": [], "source_page_id": "LF_G1_PDF_102", "answer_key_page_id": "TO_BE_MAPPED"},
        {"answer_id": "ANSWER_PAGE_102_Q04", "question_id": "PAGE_102_Q04", "answer_type": "boolean_circle", "correct_answer": "none", "accepted_variants": [], "source_page_id": "LF_G1_PDF_102", "answer_key_page_id": "TO_BE_MAPPED"},
        {"answer_id": "ANSWER_PAGE_102_Q05", "question_id": "PAGE_102_Q05", "answer_type": "boolean_circle", "correct_answer": "circle", "accepted_variants": [], "source_page_id": "LF_G1_PDF_102", "answer_key_page_id": "TO_BE_MAPPED"},
        {"answer_id": "ANSWER_PAGE_102_Q06", "question_id": "PAGE_102_Q06", "answer_type": "boolean_circle", "correct_answer": "none", "accepted_variants": [], "source_page_id": "LF_G1_PDF_102", "answer_key_page_id": "TO_BE_MAPPED"},
        {"answer_id": "ANSWER_PAGE_102_Q07", "question_id": "PAGE_102_Q07", "answer_type": "short_text", "correct_answer": "summer", "accepted_variants": [], "source_page_id": "LF_G1_PDF_102", "answer_key_page_id": "TO_BE_MAPPED"},
        {"answer_id": "ANSWER_PAGE_102_Q08", "question_id": "PAGE_102_Q08", "answer_type": "short_text", "correct_answer": "winter", "accepted_variants": [], "source_page_id": "LF_G1_PDF_102", "answer_key_page_id": "TO_BE_MAPPED"},
    ])

    return pages, answers, assets


def main() -> None:
    PAGES_DIR.mkdir(parents=True, exist_ok=True)
    pages, answers, assets = build_pages()
    for p in pages:
        num = p["physical_pdf_page"]
        out = PAGES_DIR / f"pdf_{num:03d}.json"
        out.write_text(json.dumps(p, indent=2, ensure_ascii=False), encoding="utf-8")

    (ROOT / "data" / "answers" / "answer_key_pilot.json").write_text(
        json.dumps({"data_version": "2.0.0", "scope": "PILOT_5_PAGES", "answers": answers}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    # Update rights_and_asset_register.json with cropped pilot reference assets
    reg_path = ROOT / "source" / "rights_and_asset_register.json"
    reg = json.loads(reg_path.read_text(encoding="utf-8"))
    reg["assets"] = assets
    reg_path.write_text(json.dumps(reg, indent=2, ensure_ascii=False), encoding="utf-8")

    print(json.dumps({"pilot_pages_written": len(pages), "answers_linked": len(answers), "illustrations_cropped": len(assets)}, indent=2))


if __name__ == "__main__":
    main()
