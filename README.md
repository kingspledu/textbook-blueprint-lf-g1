# Language Fundamentals Grade 1 — Textbook Blueprint System

기준 명세서: `PROJECT_SPECIFICATION.md` (`TEXTBOOK_BLUEPRINT_v2.0.md`)  
제작 모드: **Mode A (`Edition-Matched`)**  
대상 범위: **전체 270페이지** (`Language Fundamentals Grade 1.pdf`)

## 구현 현황

- **PHASE 0 (완료)**: 270페이지 PDF 무결성·메타데이터 전수 검증 (`source_manifest.json`, `page_inventory.csv`, `extraction_report.json`, `book_metadata.json`)
- **PHASE 1 (완료)**: 대표 16페이지 추출·시각 검수, p.92(`Verbs 17`) 확인, `design_tokens.json`, `page_type_registry.json`, `page_templates.json`, `components.json`, 대표 5페이지 검증 JSON 및 삽화 에셋 구축
- **PHASE 2 (완료)**: 6종 JSON Schema (`book`, `page`, `component`, `content_slot`, `answer`, `asset`) 및 `engine/json_loader/validate_schemas.py` 구축 (오류 0건 통과)
- **PHASE 3 (완료)**: 고정 좌표 벡터 PDF 렌더러 시제품 (`engine/renderer/pdf_renderer.py`), 대표 5페이지 병합 PDF (`output/final_pdf/LF_G1_pilot_5pages.pdf`), 원본 대비 오버레이 시각 비교 검증 (`engine/renderer/visual_compare.py`)

## 실행 명령어

```powershell
# PHASE 0: PDF 무결성 및 270p 인벤토리 생성
python engine/json_loader/phase0_inventory.py

# PHASE 1: 페이지 이미지 추출 (특정 페이지 또는 all)
python engine/ocr_pipeline/extract_pages.py --pages 1,2,3,6,8,9,11,16,17,38,80,92,102,142,215,265
python engine/json_loader/build_pilot_pages.py

# PHASE 2: JSON Schema 및 참조 무결성 검증
python engine/json_loader/validate_schemas.py

# PHASE 3: 고정 좌표 PDF 렌더링 및 시각 비교
python engine/renderer/pdf_renderer.py
python engine/renderer/visual_compare.py
```
