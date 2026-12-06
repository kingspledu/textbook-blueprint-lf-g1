"""Build a copyright-safe, zero-backend static site bundle in docs/ for GitHub Pages."""
import json
import shutil
from pathlib import Path
import fitz

ROOT = Path(r"C:\Users\고보민\Downloads\antigravity\foundation\textbook-blueprint")
DOCS = ROOT / "docs"


def read_json(rel: str, fallback=None):
    p = ROOT / rel
    if not p.exists():
        return fallback
    return json.loads(p.read_text(encoding="utf-8"))


def write_json(rel_in_docs: str, obj) -> None:
    out = DOCS / rel_in_docs
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")


def main() -> None:
    if DOCS.exists():
        shutil.rmtree(DOCS)
    (DOCS / "api" / "pages-demo").mkdir(parents=True, exist_ok=True)
    (DOCS / "downloads").mkdir(parents=True, exist_ok=True)
    (DOCS / "previews").mkdir(parents=True, exist_ok=True)
    (DOCS / "ai-reference").mkdir(parents=True, exist_ok=True)
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")

    # 1. Static JSON API endpoints (metadata, architecture, schemas, design, validation — no copyrighted source text)
    book_meta = read_json("data/book/book_metadata.json")
    book_arch = read_json("data/book/book_architecture.json")
    toc = read_json("data/book/table_of_contents.json")
    manifest = read_json("source/source_manifest.json")
    write_json("api/book.json", {
        "metadata": book_meta,
        "architecture": book_arch,
        "manifest": manifest,
        "toc": toc,
    })

    # Units
    units = [json.loads(f.read_text(encoding="utf-8")) for f in sorted((ROOT / "data" / "units").glob("unit_*.json"))]
    write_json("api/units.json", {"total": len(units), "units": units})

    # Templates, Components, Design, Standards, Content Rules
    write_json("api/templates.json", read_json("data/architecture/page_templates.json"))
    write_json("api/components.json", read_json("data/components/components.json"))
    write_json("api/design.json", read_json("data/design/design_tokens.json"))
    write_json("api/standards.json", {
        "learning_structure": read_json("data/learning/learning_structure.json"),
        "standards": read_json("data/learning/standards.json"),
        "review_map": read_json("data/learning/review_map.json"),
    })
    write_json("api/content-rules.json", {
        "content_generation_rules": read_json("data/content/content_generation_rules.json"),
        "vocabulary_rules": read_json("data/content/vocabulary_rules.json"),
        "sentence_rules": read_json("data/content/sentence_rules.json"),
        "exercise_patterns": read_json("data/content/exercise_patterns.json"),
    })
    write_json("api/validation.json", {
        "structural_pilot": read_json("validation/structural_reports/pilot_schema_report.json"),
        "structural_full": read_json("validation/structural_reports/full_270_report.json"),
        "ocr_report": read_json("validation/ocr_reports/ocr_270_report.json"),
        "content_report": read_json("validation/structural_reports/new_theme_content_report.json"),
        "phase9_report": read_json("validation/structural_reports/phase9_independent_content_report.json"),
    })
    write_json("api/export-reference-package.json", {
        "package_version": "2.0.0",
        "book_metadata": book_meta,
        "book_architecture": book_arch,
        "design_tokens": read_json("data/design/design_tokens.json"),
        "page_templates": read_json("data/architecture/page_templates.json"),
        "components": read_json("data/components/components.json"),
        "content_rules": read_json("data/content/content_generation_rules.json"),
    })

    # Copy 100% original generated demo JSONs & PDFs
    demo_pages = []
    for pf in sorted((ROOT / "data" / "generated_demo" / "pages").glob("*.json")):
        shutil.copy2(pf, DOCS / "api" / "pages-demo" / pf.name)
        demo_pages.append(pf.name)
    indep_p81 = ROOT / "data" / "independent_test" / "pages" / "pdf_081.json"
    if indep_p81.exists():
        shutil.copy2(indep_p81, DOCS / "api" / "pages-demo" / "pdf_081_independent.json")
        demo_pages.append("pdf_081_independent.json")
    write_json("api/demo-index.json", {
        "demo_pages": demo_pages,
        "ocean_space_answers": read_json("data/generated_demo/answers.json"),
        "independent_test_answers": read_json("data/independent_test/answers.json"),
    })

    # Copy original generated PDFs & render clean PNG previews
    pdf_new = ROOT / "output" / "final_pdf" / "LF_G1_new_theme_edition_matched.pdf"
    pdf_ind = ROOT / "output" / "final_pdf" / "LF_G1_independent_repro_test.pdf"
    shutil.copy2(pdf_new, DOCS / "downloads" / pdf_new.name)
    shutil.copy2(pdf_ind, DOCS / "downloads" / pdf_ind.name)

    with fitz.open(pdf_new) as doc:
        doc[0].get_pixmap(dpi=130, alpha=False).save(str(DOCS / "previews" / "new_theme_p16.png"))
        doc[1].get_pixmap(dpi=130, alpha=False).save(str(DOCS / "previews" / "new_theme_p38.png"))
        doc[3].get_pixmap(dpi=130, alpha=False).save(str(DOCS / "previews" / "new_theme_p92.png"))
        doc[5].get_pixmap(dpi=130, alpha=False).save(str(DOCS / "previews" / "new_theme_ak_215.png"))
    with fitz.open(pdf_ind) as doc:
        doc[0].get_pixmap(dpi=130, alpha=False).save(str(DOCS / "previews" / "phase9_p81.png"))

    # Copy AI Master Reference & 5 prompts
    shutil.copy2(ROOT / "AI_MASTER_REFERENCE.md", DOCS / "AI_MASTER_REFERENCE.md")
    for md in (ROOT / "ai-reference").glob("*.md"):
        shutil.copy2(md, DOCS / "ai-reference" / md.name)

    print(json.dumps({"docs_built": True, "demo_pages": demo_pages}, indent=2))


if __name__ == "__main__":
    main()
