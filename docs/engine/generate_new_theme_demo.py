"""PHASE 6: Generate New-Theme Mode A Edition-Matched Demo Unit ('Ocean & Space Explorers — Grade 1')."""
import json
from pathlib import Path

ROOT = Path(r"C:\Users\고보민\Downloads\antigravity\foundation\textbook-blueprint")
ORIG_PAGES = ROOT / "data" / "original" / "pages"
DEMO_DIR = ROOT / "data" / "generated_demo"
DEMO_PAGES = DEMO_DIR / "pages"


def txt(s: str) -> dict:
    return {
        "raw_ocr_text": s,
        "verified_text": s,
        "normalized_text": " ".join(s.split()),
        "verification_status": "verified",
        "verification_method": "ai_generated_edition_matched",
    }


def main() -> None:
    DEMO_PAGES.mkdir(parents=True, exist_ok=True)
    new_answers = []

    # --- 1. PAGE 16 (Nouns 1 — Ocean & Space Theme) ---
    p16 = json.loads((ORIG_PAGES / "pdf_016.json").read_text(encoding="utf-8"))
    for c in p16["components"]:
        cid = c["component_id"]
        if cid == "COMP_016_CONCEPT":
            c["data"]["example_pairs_2x2"] = [
                {"label": "person:", "sentence": "The diver swims fast.", "bold_word": "diver"},
                {"label": "animal:", "sentence": "The whale dives.", "bold_word": "whale"},
                {"label": "place:", "sentence": "The reef is bright.", "bold_word": "reef"},
                {"label": "thing:", "sentence": "The helmet is white.", "bold_word": "helmet"},
            ]
        elif cid == "COMP_016_Q1":
            c["data"]["options"] = ["swim", "diver"]
            c["data"]["illustration_ref"] = None
            c["data"]["illustration_placeholder_label"] = "[New Art: Scuba diver swimming]"
        elif cid == "COMP_016_Q2":
            c["data"]["options"] = ["moon", "cold"]
            c["data"]["illustration_ref"] = None
            c["data"]["illustration_placeholder_label"] = "[New Art: Cratered moon]"
        elif cid == "COMP_016_Q3":
            c["data"]["options"] = ["float", "whale"]
            c["data"]["illustration_ref"] = None
            c["data"]["illustration_placeholder_label"] = "[New Art: Blue whale]"
        elif cid == "COMP_016_Q4":
            c["data"]["options"] = ["rocket", "blast"]
            c["data"]["illustration_ref"] = None
            c["data"]["illustration_placeholder_label"] = "[New Art: Space rocket]"
        elif cid == "COMP_016_FOOTER":
            c["data"]["copyright_text"] = "Language Fundamentals • Edition-Matched Demo • Ocean & Space"
    p16["asset_refs"] = []
    (DEMO_PAGES / "pdf_016.json").write_text(json.dumps(p16, indent=2, ensure_ascii=False), encoding="utf-8")
    new_answers.extend([
        {"answer_id": "ANSWER_PAGE_016_Q01", "question_id": "PAGE_016_Q01", "answer_type": "multiple_choice", "correct_answer": "diver", "accepted_variants": [], "source_page_id": "LF_G1_PDF_016", "answer_key_page_id": "LF_G1_PDF_215"},
        {"answer_id": "ANSWER_PAGE_016_Q02", "question_id": "PAGE_016_Q02", "answer_type": "multiple_choice", "correct_answer": "moon", "accepted_variants": [], "source_page_id": "LF_G1_PDF_016", "answer_key_page_id": "LF_G1_PDF_215"},
        {"answer_id": "ANSWER_PAGE_016_Q03", "question_id": "PAGE_016_Q03", "answer_type": "multiple_choice", "correct_answer": "whale", "accepted_variants": [], "source_page_id": "LF_G1_PDF_016", "answer_key_page_id": "LF_G1_PDF_215"},
        {"answer_id": "ANSWER_PAGE_016_Q04", "question_id": "PAGE_016_Q04", "answer_type": "multiple_choice", "correct_answer": "rocket", "accepted_variants": [], "source_page_id": "LF_G1_PDF_016", "answer_key_page_id": "LF_G1_PDF_215"},
    ])

    # --- 2. PAGE 38 (Nouns Review 4 — Ocean & Space Theme) ---
    p38 = json.loads((ORIG_PAGES / "pdf_038.json").read_text(encoding="utf-8"))
    for c in p38["components"]:
        cid = c["component_id"]
        if cid == "COMP_038_Q2":
            c["data"]["choices"] = [
                {"label": "A", "text": "star, ocean, ship, cloud"},
                {"label": "B", "text": "planet, diver, crab, boat"},
                {"label": "C", "text": "Monday, Capt. Vega, Mars, Pacific"},
            ]
        elif cid == "COMP_038_Q3":
            c["data"]["text"] = "Astronaut Leo launched on Friday."
        elif cid == "COMP_038_Q4":
            c["data"]["text"] = "The Space Museum opens in July."
        elif cid == "COMP_038_Q5":
            c["data"]["text"] = "We sailed on the Blue Wave near Hawaii."
        elif cid == "COMP_038_Q6":
            c["data"]["prompt"] = "Our club visits mars."
            c["data"]["underlined_span"] = "mars"
        elif cid == "COMP_038_Q7":
            c["data"]["prompt"] = "I swam with my friend maya."
            c["data"]["underlined_span"] = "maya"
        elif cid == "COMP_038_FOOTER":
            c["data"]["copyright_text"] = "Language Fundamentals • Edition-Matched Demo • Ocean & Space"
    (DEMO_PAGES / "pdf_038.json").write_text(json.dumps(p38, indent=2, ensure_ascii=False), encoding="utf-8")
    new_answers.extend([
        {"answer_id": "ANSWER_PAGE_038_Q01", "question_id": "PAGE_038_Q01", "answer_type": "multiple_choice", "correct_answer": "B", "accepted_variants": [], "source_page_id": "LF_G1_PDF_038", "answer_key_page_id": "LF_G1_PDF_215"},
        {"answer_id": "ANSWER_PAGE_038_Q02", "question_id": "PAGE_038_Q02", "answer_type": "multiple_choice", "correct_answer": "C", "accepted_variants": [], "source_page_id": "LF_G1_PDF_038", "answer_key_page_id": "LF_G1_PDF_215"},
        {"answer_id": "ANSWER_PAGE_038_Q03", "question_id": "PAGE_038_Q03", "answer_type": "circle_words", "correct_answer": "Leo, Friday", "accepted_variants": [], "source_page_id": "LF_G1_PDF_038", "answer_key_page_id": "LF_G1_PDF_215"},
        {"answer_id": "ANSWER_PAGE_038_Q04", "question_id": "PAGE_038_Q04", "answer_type": "circle_words", "correct_answer": "Space Museum, July", "accepted_variants": [], "source_page_id": "LF_G1_PDF_038", "answer_key_page_id": "LF_G1_PDF_215"},
        {"answer_id": "ANSWER_PAGE_038_Q05", "question_id": "PAGE_038_Q05", "answer_type": "circle_words", "correct_answer": "Blue Wave, Hawaii", "accepted_variants": [], "source_page_id": "LF_G1_PDF_038", "answer_key_page_id": "LF_G1_PDF_215"},
        {"answer_id": "ANSWER_PAGE_038_Q06", "question_id": "PAGE_038_Q06", "answer_type": "short_text", "correct_answer": "Mars", "accepted_variants": [], "source_page_id": "LF_G1_PDF_038", "answer_key_page_id": "LF_G1_PDF_215"},
        {"answer_id": "ANSWER_PAGE_038_Q07", "question_id": "PAGE_038_Q07", "answer_type": "short_text", "correct_answer": "Maya", "accepted_variants": [], "source_page_id": "LF_G1_PDF_038", "answer_key_page_id": "LF_G1_PDF_215"},
    ])

    # --- 3. PAGE 80 (Verbs 6 — Ocean & Space Theme) ---
    p80 = json.loads((ORIG_PAGES / "pdf_080.json").read_text(encoding="utf-8"))
    q80 = [
        ("I floated in the space cabin.", "floated", "I", "in the space cabin.", "float"),
        ("I steered the yellow submarine.", "steered", "I", "the yellow submarine.", None),
        ("We landed on the dusty moon.", "landed", "We", "on the dusty moon.", None),
        ("I spotted a bright green turtle.", "spotted", "I", "a bright green turtle.", None),
        ("We cheered for our crew.", "cheered", "We", "for our crew.", None),
    ]
    a80_vals = ["float", "steer", "land", "spot", "cheer"]
    for c in p80["components"]:
        cid = c["component_id"]
        if cid == "COMP_080_CONCEPT":
            c["data"]["examples"] = [
                {"sentence": "We sail across the bay.", "bold_word": "sail"},
                {"sentence": "The rover rolls over rocks.", "bold_word": "rolls"},
            ]
        elif cid.startswith("COMP_080_Q"):
            idx = int(cid[-1]) - 1
            ps, uw, pre, suf, mod = q80[idx]
            c["data"].update({"prompt_sentence": ps, "underlined_word": uw, "rewrite_prefix": pre, "rewrite_suffix": suf, "modeled_answer": mod})
        elif cid == "COMP_080_ILLUS":
            c["data"]["asset_id"] = "PLACEHOLDER_SUB"
            c["data"]["caption_or_description"] = "[New Art: Yellow submarine exploring coral]"
        elif cid == "COMP_080_FOOTER":
            c["data"]["copyright_text"] = "Language Fundamentals • Edition-Matched Demo • Ocean & Space"
    p80["asset_refs"] = []
    (DEMO_PAGES / "pdf_080.json").write_text(json.dumps(p80, indent=2, ensure_ascii=False), encoding="utf-8")
    for idx, ans in enumerate(a80_vals, 1):
        new_answers.append({"answer_id": f"ANSWER_PAGE_080_Q{idx:02d}", "question_id": f"PAGE_080_Q{idx:02d}", "answer_type": "short_text", "correct_answer": ans, "accepted_variants": [], "source_page_id": "LF_G1_PDF_080", "answer_key_page_id": "LF_G1_PDF_215"})

    # --- 4. PAGE 92 (Verbs 17 — Ocean & Space Theme) ---
    p92 = json.loads((ORIG_PAGES / "pdf_092.json").read_text(encoding="utf-8"))
    q92 = [
        ("A dolphin", "leap", "over the blue wave.", "leaps"),
        ("The rover", "search", "for water on Mars.", "searches"),
        ("A sea otter", "crack", "a clam shell.", "cracks"),
        ("The pilot", "watch", "the glowing stars.", "watches"),
        ("A warm wave", "wash", "by.", "washes"),
        ("The comet", "flash", "past.", "flashes"),
    ]
    for c in p92["components"]:
        cid = c["component_id"]
        if cid == "COMP_092_CONCEPT":
            c["data"]["example_table"]["columns"] = [
                {"header": "Add s", "rows": [
                    {"sentence": "The diver swims down.", "bold_word": "swims"},
                    {"sentence": "A rocket climbs up.", "bold_word": "climbs"},
                    {"sentence": "The star glows.", "bold_word": "glows"},
                ]},
                {"header": "Add es", "rows": [
                    {"sentence": "The wave splashes us.", "bold_word": "splashes"},
                    {"sentence": "He watches the moon.", "bold_word": "watches"},
                    {"sentence": "The ship launches fast.", "bold_word": "launches"},
                ]},
            ]
        elif cid.startswith("COMP_092_Q"):
            idx = int(cid[-1]) - 1
            pre, base, suf, _ = q92[idx]
            c["data"].update({"prefix": pre, "base_word": base, "suffix": suf})
        elif cid == "COMP_092_ILLUS":
            c["data"]["asset_id"] = "PLACEHOLDER_DOLPHIN"
            c["data"]["caption_or_description"] = "[New Art: Dolphin leaping under starry sky]"
        elif cid == "COMP_092_FOOTER":
            c["data"]["copyright_text"] = "Language Fundamentals • Edition-Matched Demo • Ocean & Space"
    p92["asset_refs"] = []
    (DEMO_PAGES / "pdf_092.json").write_text(json.dumps(p92, indent=2, ensure_ascii=False), encoding="utf-8")
    for idx, (_, _, _, ans) in enumerate(q92, 1):
        new_answers.append({"answer_id": f"ANSWER_PAGE_092_Q{idx:02d}", "question_id": f"PAGE_092_Q{idx:02d}", "answer_type": "short_text", "correct_answer": ans, "accepted_variants": [], "source_page_id": "LF_G1_PDF_092", "answer_key_page_id": "LF_G1_PDF_215"})

    # --- 5. PAGE 102 (Sentences 1 — Ocean & Space Theme) ---
    p102 = json.loads((ORIG_PAGES / "pdf_102.json").read_text(encoding="utf-8"))
    q102_p1 = [
        ("The ocean is deep.", "circle"),
        ("Under the waves.", "none"),
        ("Our rocket flies high.", "circle"),
        ("Shiny moon rocks.", "none"),
        ("The dolphins jump.", "circle"),
        ("In the dark sky.", "none"),
    ]
    for c in p102["components"]:
        cid = c["component_id"]
        if cid == "COMP_102_CONCEPT":
            c["data"]["example_table"]["columns"] = [
                {"header": "This is a sentence.", "rows": [
                    {"sentence": "The ship has sails.", "bold_word": None},
                    {"sentence": "We see stars at night.", "bold_word": None},
                ]},
                {"header": "This is not a sentence.", "rows": [
                    {"sentence": "The big ship.", "bold_word": None},
                    {"sentence": "At night.", "bold_word": None},
                ]},
            ]
        elif cid in ("COMP_102_Q1", "COMP_102_Q2", "COMP_102_Q3", "COMP_102_Q4", "COMP_102_Q5", "COMP_102_Q6"):
            idx = int(cid[-1]) - 1
            c["data"]["text"] = q102_p1[idx][0]
        elif cid == "COMP_102_ILLUS":
            c["data"]["asset_id"] = "PLACEHOLDER_SPACE"
            c["data"]["caption_or_description"] = "[New Art: Planet, rocket, ocean wave, submarine]"
        elif cid == "COMP_102_INST2":
            c["data"]["text"] = txt("Write a word from the box to make a sentence.")
        elif cid == "COMP_102_WB":
            c["data"]["words"] = ["moon", "whale", "rocket", "coral"]
        elif cid == "COMP_102_Q7":
            c["data"]["prefix"] = "The huge blue"
            c["data"]["suffix"] = "swims."
        elif cid == "COMP_102_Q8":
            c["data"]["prefix"] = "Our shiny"
            c["data"]["suffix"] = "lands."
        elif cid == "COMP_102_FOOTER":
            c["data"]["copyright_text"] = "Language Fundamentals • Edition-Matched Demo • Ocean & Space"
    p102["asset_refs"] = []
    (DEMO_PAGES / "pdf_102.json").write_text(json.dumps(p102, indent=2, ensure_ascii=False), encoding="utf-8")
    for idx, (_, ans) in enumerate(q102_p1, 1):
        new_answers.append({"answer_id": f"ANSWER_PAGE_102_Q{idx:02d}", "question_id": f"PAGE_102_Q{idx:02d}", "answer_type": "boolean_circle", "correct_answer": ans, "accepted_variants": [], "source_page_id": "LF_G1_PDF_102", "answer_key_page_id": "LF_G1_PDF_216"})
    new_answers.extend([
        {"answer_id": "ANSWER_PAGE_102_Q07", "question_id": "PAGE_102_Q07", "answer_type": "short_text", "correct_answer": "whale", "accepted_variants": [], "source_page_id": "LF_G1_PDF_102", "answer_key_page_id": "LF_G1_PDF_216"},
        {"answer_id": "ANSWER_PAGE_102_Q08", "question_id": "PAGE_102_Q08", "answer_type": "short_text", "correct_answer": "rocket", "accepted_variants": [], "source_page_id": "LF_G1_PDF_102", "answer_key_page_id": "LF_G1_PDF_216"},
    ])

    (DEMO_DIR / "answers.json").write_text(
        json.dumps({"data_version": "2.0.0", "theme": "Ocean & Space Explorers — Grade 1", "answers": new_answers}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(json.dumps({"demo_pages_generated": 5, "answers_generated": len(new_answers)}, indent=2))


if __name__ == "__main__":
    main()
