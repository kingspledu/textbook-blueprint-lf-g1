"""PHASE 8: Full 270-Page + Generated PDF + API Smoke Test QA Suite."""
import datetime
import json
import subprocess
import time
import urllib.request
from pathlib import Path
import fitz
import jsonschema

ROOT = Path(r"C:\Users\고보민\Downloads\antigravity\foundation\textbook-blueprint")


def postflight_pdf(pdf_path: Path, expected_pages: int | None = None) -> dict:
    if not pdf_path.exists():
        return {"file": str(pdf_path.name), "exists": False, "status": "failed"}
    doc = fitz.open(pdf_path)
    n = len(doc)
    sizes = {(round(p.rect.width, 1), round(p.rect.height, 1)) for p in doc}
    doc.close()
    ok_size = sizes == {(566.4, 778.8)}
    ok_count = (expected_pages is None) or (n == expected_pages)
    return {
        "file": str(pdf_path.relative_to(ROOT)).replace("\\", "/"),
        "exists": True,
        "page_count": n,
        "expected_pages": expected_pages,
        "distinct_sizes_pt": [list(s) for s in sorted(sizes)],
        "size_match_edition": ok_size,
        "status": "passed" if (ok_size and ok_count) else "failed",
    }


def smoke_test_api() -> dict:
    proc = subprocess.Popen(
        ["node", str(ROOT / "website" / "server.mjs")],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    endpoints = [
        "/api/book",
        "/api/pages",
        "/api/pages/016",
        "/api/units",
        "/api/units/nouns",
        "/api/templates",
        "/api/components",
        "/api/design",
        "/api/standards",
        "/api/search?q=noun",
        "/api/assets",
        "/api/answers",
        "/api/export/reference-package",
    ]
    results = {}
    try:
        time.sleep(1.0)
        for ep in endpoints:
            with urllib.request.urlopen(f"http://127.0.0.1:4173{ep}", timeout=5) as resp:
                body = json.loads(resp.read().decode("utf-8"))
                results[ep] = {"http_status": resp.status, "keys": list(body.keys())[:5]}
        status = "passed"
    except Exception as e:
        results["error"] = str(e)
        status = "failed"
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=3)
        except Exception:
            proc.kill()
    return {"status": status, "endpoints_tested": len(endpoints), "details": results}


def main() -> None:
    page_schema = json.loads((ROOT / "data" / "schemas" / "page.schema.json").read_text(encoding="utf-8"))
    pages_dir = ROOT / "data" / "original" / "pages"
    page_files = sorted(pages_dir.glob("pdf_*.json"))
    schema_errors = []
    for pf in page_files:
        try:
            jsonschema.validate(json.loads(pf.read_text(encoding="utf-8")), page_schema)
        except jsonschema.ValidationError as e:
            schema_errors.append({"file": pf.name, "error": e.message})

    pdfs = [
        postflight_pdf(ROOT / "output" / "final_pdf" / "LF_G1_pilot_5pages.pdf", expected_pages=5),
        postflight_pdf(ROOT / "output" / "final_pdf" / "LF_G1_new_theme_edition_matched.pdf", expected_pages=7),
        postflight_pdf(ROOT / "output" / "final_pdf" / "LF_G1_independent_repro_test.pdf", expected_pages=1),
    ]
    api_res = smoke_test_api()

    full_report = {
        "phase": "PHASE_8_FULL_QA",
        "validated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "total_digitized_pages": len(page_files),
        "schema_validation_errors": len(schema_errors),
        "schema_errors_sample": schema_errors[:10],
        "pdf_postflight": pdfs,
        "api_smoke_test": api_res,
        "overall_status": (
            "passed"
            if len(page_files) == 270
            and len(schema_errors) == 0
            and all(p["status"] == "passed" for p in pdfs)
            and api_res["status"] == "passed"
            else "needs_review"
        ),
    }
    out = ROOT / "validation" / "structural_reports" / "full_270_report.json"
    out.write_text(json.dumps(full_report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(full_report, indent=2))


if __name__ == "__main__":
    main()
