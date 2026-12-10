"""Build a complete, copyright-safe, zero-backend universal meta-site bundle in docs/ for GitHub Pages.
Includes ALL reproduction resources: JSON APIs, 6 JSON Schemas, 15 executable engine scripts,
AI Master Reference + 5 split prompts, full work log/QA/specification docs, generated PDFs, previews,
and a machine-readable manifest-all-resources.json for AI agents.
"""
import datetime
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


def copy_file(src_rel: str, dst_rel_in_docs: str) -> bool:
    src = ROOT / src_rel
    if not src.exists():
        return False
    dst = DOCS / dst_rel_in_docs
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    return True


def main() -> None:
    if DOCS.exists():
        shutil.rmtree(DOCS)
    for sub in ["api/pages-demo", "schemas", "engine", "toolkit", "docs-md", "ai-reference", "downloads", "previews"]:
        (DOCS / sub).mkdir(parents=True, exist_ok=True)
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")

    # 1. Core Blueprint, Architecture, Inventory & Answer Key Master APIs
    book_meta = read_json("data/book/book_metadata.json")
    book_arch = read_json("data/book/book_architecture.json")
    toc = read_json("data/book/table_of_contents.json")
    manifest = read_json("source/source_manifest.json")
    write_json("api/book.json", {"metadata": book_meta, "architecture": book_arch, "manifest": manifest, "toc": toc})

    units = [json.loads(f.read_text(encoding="utf-8")) for f in sorted((ROOT / "data" / "units").glob("unit_*.json"))]
    write_json("api/units.json", {"total": len(units), "units": units})

    write_json("api/templates.json", read_json("data/architecture/page_templates.json"))
    write_json("api/page-type-registry.json", read_json("data/architecture/page_type_registry.json"))
    write_json("api/page-template-map-204.json", read_json("data/architecture/page_template_map_204.json"))
    write_json("api/illustration-slot-inventory.json", read_json("data/architecture/illustration_slot_inventory.json"))
    write_json("api/workbook-style-bible.json", read_json("engine/asset_manager/workbook_style_bible.json"))
    write_json("api/components.json", read_json("data/components/components.json"))
    write_json("api/design.json", read_json("data/design/design_tokens.json"))
    write_json("api/answer-key-master.json", read_json("data/answers/answer_key_master.json"))
    write_json("api/skill-map.json", read_json("data/learning/skill_map.json"))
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
        "extraction_report": read_json("source/extraction_report.json"),
        "rights_register": read_json("source/rights_and_asset_register.json"),
    })
    copy_file("source/page_inventory.csv", "api/page-inventory-270.csv")

    # 2. All 6 JSON Schemas
    schema_files = []
    for sf in sorted((ROOT / "data" / "schemas").glob("*.schema.json")):
        shutil.copy2(sf, DOCS / "schemas" / sf.name)
        schema_files.append(f"schemas/{sf.name}")

    # 3. Unified Export Reference Package (single-file download for AI agents)
    schemas_bundle = {
        sf.name: json.loads(sf.read_text(encoding="utf-8"))
        for sf in sorted((ROOT / "data" / "schemas").glob("*.schema.json"))
    }
    write_json("api/export-reference-package.json", {
        "package_version": "2.2.0",
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "book_metadata": book_meta,
        "book_architecture": book_arch,
        "design_tokens": read_json("data/design/design_tokens.json"),
        "page_templates": read_json("data/architecture/page_templates.json"),
        "page_type_registry": read_json("data/architecture/page_type_registry.json"),
        "page_template_map_204": read_json("data/architecture/page_template_map_204.json"),
        "illustration_slot_inventory": read_json("data/architecture/illustration_slot_inventory.json"),
        "workbook_style_bible": read_json("engine/asset_manager/workbook_style_bible.json"),
        "components": read_json("data/components/components.json"),
        "content_rules": read_json("data/content/content_generation_rules.json"),
        "answer_key_master": read_json("data/answers/answer_key_master.json"),
        "schemas": schemas_bundle,
    })

    # 4. All Executable Engine & Toolkit Scripts (for 100% standalone reproduction)
    engine_scripts = [
        ("engine/renderer/pdf_renderer.py", "engine/pdf_renderer.py", "Core fixed-coordinate ReportLab PDF renderer (6 base templates + overflow detector)"),
        ("engine/renderer/extended_templates.py", "engine/extended_templates.py", "All 7 extended template renderers (Cover, TOC, CCSS, Intro, Handwriting, Extra Patterns, DLR 2-Up)"),
        ("engine/answer_key_builder/build_answer_key.py", "engine/build_answer_key.py", "Answer overlay renderer & 2x2 reduced-grid Answer Key PDF builder"),
        ("engine/json_loader/validate_schemas.py", "engine/validate_schemas.py", "JSON Schema & cross-reference integrity validator"),
        ("engine/content_validator/validate_content.py", "engine/validate_content.py", "Content slot, character/word/line & actual font-width overflow validator"),
        ("engine/content_validator/generate_new_theme_demo.py", "engine/generate_new_theme_demo.py", "Mode A Edition-Matched new-theme demo generator (Ocean & Space Explorers)"),
        ("engine/json_loader/run_full_qa.py", "engine/run_full_qa.py", "Full 270p schema, PDF Postflight & API smoke test QA suite"),
        ("engine/json_loader/phase0_inventory.py", "engine/phase0_inventory.py", "PHASE 0 PDF integrity audit & 270-page inventory builder"),
        ("engine/json_loader/build_book_architecture.py", "engine/build_book_architecture.py", "Verified TOC, 12 units, 20 CCLS standards, 29 reviews & 50 AK mapping builder"),
        ("engine/layout_analyzer/classify_all_204.py", "engine/classify_all_204.py", "204-page template classifier & 191-slot (48 2x2 sheets) illustration inventory builder"),
        ("engine/layout_analyzer/measure_pilot.py", "engine/measure_pilot.py", "OpenCV pixel geometry & grayscale design token sampler"),
        ("engine/renderer/visual_compare.py", "engine/visual_compare.py", "300 dpi Overlay / Side-by-Side visual alignment validator"),
        ("engine/ocr_pipeline/extract_pages.py", "engine/extract_pages.py", "Lossless raw JPEG page extractor from source PDF"),
        ("engine/ocr_pipeline/assemble_270_digital_twin.py", "engine/assemble_270_digital_twin.py", "270-page Digital Twin & full-text search index assembler"),
        ("engine/asset_manager/aside_flow_6tab.mjs", "toolkit/aside_flow_6tab.mjs", "Aside 6-tab round-robin + DOM index-0 + 10-min circuit breaker runner"),
        ("engine/asset_manager/split_and_clean_2x2.py", "toolkit/split_and_clean_2x2.py", "Pillow right-14% watermark trim + 2x2 split + pure white grayscale cleanup"),
        ("engine/asset_manager/workbook_style_bible.json", "toolkit/workbook_style_bible.json", "Original Grade 1 workbook grayscale line-art style bible + optional character bible"),
        ("website/server.mjs", "engine/local_reference_server.mjs", "Zero-dependency local Node.js AI Reference & REST API server"),
    ]
    bundled_engines = []
    for src_rel, dst_rel, desc in engine_scripts:
        if copy_file(src_rel, dst_rel):
            bundled_engines.append({"path": dst_rel, "source_repo_path": src_rel, "description": desc})

    # 5. Original Generated Demo & Independent Test JSONs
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

    # 6. Original Generated PDFs & Rendered Previews
    bundled_pdfs = []
    for fname, label in [
        ("LF_G1_all_13_templates_showcase.pdf", "All 13 Page Templates Showcase (13p)"),
        ("LF_G1_new_theme_edition_matched.pdf", "Ocean & Space Explorers Demo + 2x2 Answer Key (7p)"),
        ("LF_G1_independent_repro_test.pdf", "PHASE 9 Blind AI Independent Reproduction Test (p.81 Odd)"),
    ]:
        if copy_file(f"output/final_pdf/{fname}", f"downloads/{fname}"):
            bundled_pdfs.append({"path": f"downloads/{fname}", "label": label})

    with fitz.open(ROOT / "output/final_pdf/LF_G1_all_13_templates_showcase.pdf") as doc:
        doc[0].get_pixmap(dpi=130, alpha=False).save(str(DOCS / "previews" / "showcase_cover.png"))
        doc[1].get_pixmap(dpi=130, alpha=False).save(str(DOCS / "previews" / "showcase_toc.png"))
        doc[2].get_pixmap(dpi=130, alpha=False).save(str(DOCS / "previews" / "showcase_ccss.png"))
        doc[4].get_pixmap(dpi=130, alpha=False).save(str(DOCS / "previews" / "showcase_handwriting.png"))
        doc[5].get_pixmap(dpi=130, alpha=False).save(str(DOCS / "previews" / "showcase_extra_patterns.png"))
        doc[6].get_pixmap(dpi=130, alpha=False).save(str(DOCS / "previews" / "showcase_dlr.png"))
    with fitz.open(ROOT / "output/final_pdf/LF_G1_new_theme_edition_matched.pdf") as doc:
        doc[0].get_pixmap(dpi=130, alpha=False).save(str(DOCS / "previews" / "new_theme_p16.png"))
        doc[1].get_pixmap(dpi=130, alpha=False).save(str(DOCS / "previews" / "new_theme_p38.png"))
        doc[3].get_pixmap(dpi=130, alpha=False).save(str(DOCS / "previews" / "new_theme_p92.png"))
        doc[5].get_pixmap(dpi=130, alpha=False).save(str(DOCS / "previews" / "new_theme_ak_215.png"))
    with fitz.open(ROOT / "output/final_pdf/LF_G1_independent_repro_test.pdf") as doc:
        doc[0].get_pixmap(dpi=130, alpha=False).save(str(DOCS / "previews" / "phase9_p81.png"))

    # 7. Full Documentation, Master Reference, 5 Split Prompts & QA Report
    copy_file("AI_MASTER_REFERENCE.md", "AI_MASTER_REFERENCE.md")
    copy_file("PROJECT_SPECIFICATION.md", "docs-md/PROJECT_SPECIFICATION.md")
    copy_file("validation/FINAL_QA_REPORT.md", "docs-md/FINAL_QA_REPORT.md")
    copy_file("README.md", "docs-md/README.md")
    prompt_files = []
    for md in sorted((ROOT / "ai-reference").glob("*.md")):
        shutil.copy2(md, DOCS / "ai-reference" / md.name)
        prompt_files.append(f"ai-reference/{md.name}")

    # 8. Machine-Readable Complete Resource Manifest (1-URL discovery for any AI agent)
    all_files = sorted(
        str(p.relative_to(DOCS)).replace("\\", "/")
        for p in DOCS.rglob("*")
        if p.is_file() and p.name != ".nojekyll"
    )
    write_json("api/manifest-all-resources.json", {
        "manifest_version": "2.2.0",
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "repository": "https://github.com/kingspledu/textbook-blueprint-lf-g1",
        "site_url": "https://kingspledu.github.io/textbook-blueprint-lf-g1/",
        "copyright_policy": "Original Evan-Moor PDF, raw 270 scans, raw OCR dumps, and original cropped artwork are excluded. All structural blueprints, schemas, design tokens, 13-template renderers, 2x2 line-art pipeline scripts, QA reports, and newly authored demo PDFs are publicly included.",
        "counts": {
            "total_public_files": len(all_files),
            "json_schemas": len(schema_files),
            "engine_and_toolkit_scripts": len(bundled_engines),
            "ai_prompts": len(prompt_files),
            "generated_pdfs": len(bundled_pdfs),
        },
        "schemas": schema_files,
        "engines": bundled_engines,
        "prompts": ["AI_MASTER_REFERENCE.md"] + prompt_files,
        "docs": [
            "docs-md/PROJECT_SPECIFICATION.md",
            "docs-md/FINAL_QA_REPORT.md",
            "docs-md/README.md",
        ],
        "pdfs": bundled_pdfs,
        "all_files": all_files,
    })

    print(json.dumps({
        "docs_built": True,
        "version": "2.2.0",
        "total_public_files": len(all_files),
        "schemas": len(schema_files),
        "engines": len(bundled_engines),
        "prompts": len(prompt_files),
        "pdfs": len(bundled_pdfs),
    }, indent=2))


if __name__ == "__main__":
    main()
