"""PHASE 2: JSON Schema & Cross-Reference Structural Validator."""
import datetime
import json
from pathlib import Path
import jsonschema

ROOT = Path(r"C:\Users\고보민\Downloads\antigravity\foundation\textbook-blueprint")
SCHEMAS_DIR = ROOT / "data" / "schemas"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    book_schema = load_json(SCHEMAS_DIR / "book.schema.json")
    page_schema = load_json(SCHEMAS_DIR / "page.schema.json")
    comp_schema = load_json(SCHEMAS_DIR / "component.schema.json")
    ans_schema = load_json(SCHEMAS_DIR / "answer.schema.json")
    asset_schema = load_json(SCHEMAS_DIR / "asset.schema.json")

    errors = []

    # 1. Validate book_metadata.json
    book_meta = load_json(ROOT / "data" / "book" / "book_metadata.json")
    try:
        jsonschema.validate(book_meta, book_schema)
    except jsonschema.ValidationError as e:
        errors.append({"file": "data/book/book_metadata.json", "error": e.message})

    # 2. Validate component library
    comp_lib = load_json(ROOT / "data" / "components" / "components.json")
    registered_comp_types = set()
    for c in comp_lib["components"]:
        try:
            jsonschema.validate(c, comp_schema)
            registered_comp_types.add(c["component_type"])
        except jsonschema.ValidationError as e:
            errors.append({"file": "data/components/components.json", "component": c.get("component_type"), "error": e.message})

    # 3. Load templates
    templates_doc = load_json(ROOT / "data" / "architecture" / "page_templates.json")
    registered_templates = {t["template_id"] for t in templates_doc["templates"]}

    # 4. Validate assets
    rights_doc = load_json(ROOT / "source" / "rights_and_asset_register.json")
    registered_assets = set()
    for a in rights_doc.get("assets", []):
        try:
            jsonschema.validate(a, asset_schema)
            registered_assets.add(a["asset_id"])
            if not (ROOT / a["file_path"]).exists():
                errors.append({"file": a["file_path"], "error": f"Asset file missing on disk for {a['asset_id']}"})
        except jsonschema.ValidationError as e:
            errors.append({"file": "source/rights_and_asset_register.json", "asset": a.get("asset_id"), "error": e.message})

    # 5. Validate answers
    ans_doc = load_json(ROOT / "data" / "answers" / "answer_key_pilot.json")
    answer_by_qid = {}
    for ans in ans_doc.get("answers", []):
        try:
            jsonschema.validate(ans, ans_schema)
            answer_by_qid[ans["question_id"]] = ans["answer_id"]
        except jsonschema.ValidationError as e:
            errors.append({"file": "data/answers/answer_key_pilot.json", "answer": ans.get("answer_id"), "error": e.message})

    # 6. Validate pages & cross-references
    page_files = sorted((ROOT / "data" / "original" / "pages").glob("pdf_*.json"))
    page_question_ids = set()
    for pf in page_files:
        p = load_json(pf)
        try:
            jsonschema.validate(p, page_schema)
        except jsonschema.ValidationError as e:
            errors.append({"file": pf.name, "error": e.message})
            continue

        if p["template_id"] not in registered_templates:
            errors.append({"file": pf.name, "error": f"Unknown template_id: {p['template_id']}"})

        comp_ids = {c["component_id"] for c in p["components"]}
        for ro_id in p["reading_order"]:
            if ro_id not in comp_ids:
                errors.append({"file": pf.name, "error": f"reading_order references missing component_id: {ro_id}"})

        for aref in p.get("asset_refs", []):
            if aref not in registered_assets:
                errors.append({"file": pf.name, "error": f"Unregistered asset_ref: {aref}"})

        for c in p["components"]:
            if c["component_type"] not in registered_comp_types:
                errors.append({"file": pf.name, "error": f"Unregistered component_type: {c['component_type']}"})
            qid = c.get("data", {}).get("question_id")
            if qid:
                page_question_ids.add(qid)
                if qid not in answer_by_qid:
                    errors.append({"file": pf.name, "error": f"Question {qid} has no linked answer"})

    orphan_answers = set(answer_by_qid.keys()) - page_question_ids
    for oq in sorted(orphan_answers):
        errors.append({"file": "data/answers/answer_key_pilot.json", "error": f"Orphan answer for unknown question_id: {oq}"})

    report = {
        "phase": "PHASE_2_STRUCTURAL_VALIDATION",
        "validated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "pages_validated": len(page_files),
        "components_registered": len(registered_comp_types),
        "templates_registered": len(registered_templates),
        "assets_validated": len(registered_assets),
        "questions_linked": len(page_question_ids),
        "answers_validated": len(answer_by_qid),
        "error_count": len(errors),
        "status": "passed" if len(errors) == 0 else "failed",
        "errors": errors,
    }
    out_path = ROOT / "validation" / "structural_reports" / "pilot_schema_report.json"
    out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
