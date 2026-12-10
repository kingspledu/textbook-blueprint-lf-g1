"""PHASE 6: Content Slot, Font-Width Overflow, and Question-Answer Linkage Validator."""
import argparse
import datetime
import json
from pathlib import Path
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(r"C:\Users\고보민\Downloads\antigravity\foundation\textbook-blueprint")
RULES_PATH = ROOT / "data" / "content" / "content_generation_rules.json"


def ensure_fonts() -> None:
    fmap = {
        "Sans": "C:/Windows/Fonts/calibri.ttf",
        "Sans-Bold": "C:/Windows/Fonts/calibrib.ttf",
        "Serif": "C:/Windows/Fonts/georgia.ttf",
        "Serif-Bold": "C:/Windows/Fonts/georgiab.ttf",
    }
    for k, v in fmap.items():
        if k not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(k, v))


def validate_content_bundle(pages_dir: Path, answers_path: Path, report_out: Path) -> dict:
    ensure_fonts()
    rules = json.loads(RULES_PATH.read_text(encoding="utf-8"))
    limits = rules["slot_limits"]
    ans_doc = json.loads(answers_path.read_text(encoding="utf-8"))
    ans_map = {a["question_id"]: a for a in ans_doc.get("answers", [])}

    issues = []
    pages_checked = 0
    questions_checked = 0

    for pf in sorted(pages_dir.glob("*.json")):
        p = json.loads(pf.read_text(encoding="utf-8"))
        pages_checked += 1
        pid = p["page_id"]

        for comp in p.get("components", []):
            cid = comp["component_id"]
            ctype = comp["component_type"]
            d = comp.get("data", {})
            max_w = comp["bbox_pt"]["width"]

            if ctype == "instruction_prompt":
                txt = d["text"]["verified_text"]
                for ln in txt.split("\n"):
                    w_pt = pdfmetrics.stringWidth(ln, "Sans", 13.0)
                    if w_pt > max_w:
                        issues.append({"page_id": pid, "component_id": cid, "type": "width_overflow", "measured_pt": round(w_pt, 1), "max_pt": max_w})
                    if len(ln) > limits["instruction_prompt"]["max_characters"]:
                        issues.append({"page_id": pid, "component_id": cid, "type": "char_limit", "len": len(ln)})

            elif ctype == "concept_box":
                for rule in d.get("rules", []):
                    ln = rule["text"]["verified_text"]
                    w_pt = pdfmetrics.stringWidth(ln, "Sans", 14.5)
                    if w_pt > max_w - 85.0:
                        issues.append({"page_id": pid, "component_id": cid, "type": "rule_overflow", "measured_pt": round(w_pt, 1), "max_pt": round(max_w - 85.0, 1)})

            qid = d.get("question_id")
            if qid:
                questions_checked += 1
                if qid not in ans_map:
                    issues.append({"page_id": pid, "component_id": cid, "type": "missing_answer", "question_id": qid})
                else:
                    ans_val = ans_map[qid].get("correct_answer")
                    if not ans_val:
                        issues.append({"page_id": pid, "component_id": cid, "type": "empty_answer", "question_id": qid})

                # Check sentence text width
                for field in ("prompt_sentence", "text", "prompt"):
                    if field in d and isinstance(d[field], str):
                        w_pt = pdfmetrics.stringWidth(d[field], "Serif", 13.5)
                        if w_pt > max_w - 18.0:
                            issues.append({"page_id": pid, "component_id": cid, "type": "sentence_overflow", "measured_pt": round(w_pt, 1), "max_pt": round(max_w - 18.0, 1)})

    report = {
        "phase": "PHASE_6_CONTENT_VALIDATION",
        "validated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "pages_checked": pages_checked,
        "questions_checked": questions_checked,
        "issue_count": len(issues),
        "status": "passed" if len(issues) == 0 else "failed",
        "issues": issues,
    }
    report_out.parent.mkdir(parents=True, exist_ok=True)
    report_out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pages-dir", required=True)
    parser.add_argument("--answers", required=True)
    parser.add_argument("--report", required=True)
    args = parser.parse_args()
    res = validate_content_bundle(Path(args.pages_dir), Path(args.answers), Path(args.report))
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
