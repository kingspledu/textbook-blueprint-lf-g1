# AI MASTER REFERENCE — Language Fundamentals Grade 1 (LF_G1)

이 문서는 **원본 PDF 없이도** AI 에이전트가 `Language Fundamentals Grade 1`의 편집 규격·교육 구조·컴포넌트·디자인 토큰·렌더링 엔진을 이해하고 새로운 콘텐츠로 동일한 규격의 교재를 생성할 수 있도록 정리한 마스터 레퍼런스입니다.

---

## 1. 시스템 규격 요약 (Mode A: Edition-Matched)
- **Book ID**: `LF_G1` (`Language Fundamentals`, `Grade 1`)
- **총 페이지**: 270페이지 (`Front Matter` 1–10, `Main Content` 11–214 [204p, 중 Review 29p], `Answer Key` 215–264 [50p, 2×2 축소 4장/면], `Daily Language Review Sample` 265–270 [6p])
- **페이지 크기**: `566.4 × 778.8 pt` (`199.81 × 274.74 mm`, 300 dpi 기준 `2360 × 3245 px`, `1 px = 0.24 pt`)
- **좌표계**: 좌측 상단 원점(`top_left`). 모든 컴포넌트는 `bbox_pt`, `bbox_px`, `bbox_normalized` 3종 좌표를 보존.
- **색상 체계**: 표지(p.1)만 RGB 컬러, 본문·Answer Key·부록(p.2–270)은 그레이스케일.

## 2. 핵심 참조 파일 경로
- **Book & TOC**: `data/book/book_metadata.json`, `data/book/book_architecture.json`, `data/book/table_of_contents.json`
- **Units & Learning**: `data/units/unit_*.json` (12개 단원), `data/learning/standards.json` (20개 CCLS), `data/learning/review_map.json` (29개 Review)
- **Templates & Components**: `data/architecture/page_templates.json`, `data/architecture/page_type_registry.json`, `data/components/components.json`
- **Design System**: `data/design/design_tokens.json` (`LF_G1_DESIGN_V1`)
- **Content Rules**: `data/content/content_generation_rules.json`, `vocabulary_rules.json`, `sentence_rules.json`, `exercise_patterns.json`
- **JSON Schemas**: `data/schemas/{book,page,component,content_slot,answer,asset}.schema.json`
- **Executable Engines**:
  - 구조·스키마 검증: `engine/json_loader/validate_schemas.py`
  - 콘텐츠 슬롯·폭 검증: `engine/content_validator/validate_content.py`
  - 고정 좌표 PDF 렌더러: `engine/renderer/pdf_renderer.py`
  - Answer Key 2×2 빌더: `engine/answer_key_builder/build_answer_key.py`
  - AI Reference API 서버: `website/server.mjs` (`http://127.0.0.1:4173`)

## 3. 페이지 JSON 작성 필수 규칙
1. **ID 규칙**:
   - `page_id`: `LF_G1_PDF_NNN` (예: `LF_G1_PDF_080`)
   - `question_id`: `PAGE_NNN_QMM` (예: `PAGE_080_Q01`)
   - `answer_id`: `ANSWER_PAGE_NNN_QMM` (반드시 `question_id`와 1:1 연결)
2. **홀수/짝수 푸터 대칭 (`parity`)**:
   - 짝수 페이지(`even`): 좌측 회색 푸터 바(`[페이지번호] [CCLS 원형 배지] [학습 주제]`) + 우측 저작권
   - 홀수 페이지(`odd`): 좌측 저작권 + 우측 회색 푸터 바(`[학습 주제] [CCLS 원형 배지] [페이지번호]`)
3. **고정 레이아웃 원칙**:
   - AI는 `page_templates.json`에 승인된 `template_id`와 `components.json`에 등록된 `component_type`만 사용한다.
   - 텍스트가 슬롯 너비를 초과하면 레이아웃이나 폰트 크기를 바꾸지 않고 **문장·어휘를 축약**한다.
4. **지원 템플릿 목록**:
   - `SKILL_PICTURE_CHOICE_2X2_V1` (2×2 그림 객관식 카드)
   - `SKILL_SENTENCE_REWRITE_V1` (밑줄 단어 변형 다시 쓰기, 1번 모범 예시)
   - `SKILL_FILL_BLANK_BASEWORD_V1` (빈칸 아래 기본형 힌트 단어 채우기 + 2열 개념표)
   - `SKILL_MIXED_CIRCLE_WORDBANK_V1` (문장 동그라미 + Word Bank 빈칸 채우기)
   - `REVIEW_MULTI_SECTION_V1` (개념 박스 없음, A/B/C 객관식 + 동그라미 + 3선 필기 영역)
   - `ANSWER_KEY_2X2_V1` (축소 4면 그리드 정답지)
   - `DLR_HALF_PAGE_2UP_V1` (Daily Language Review 상·하 2단)

## 4. 작업별 분리 프롬프트 (`ai-reference/`)
- `SOURCE_ANALYSIS_PROMPT.md`: 원본 PDF 인벤토리·OCR·검수
- `PAGE_BLUEPRINT_PROMPT.md`: 좌표·컴포넌트·템플릿 설계
- `CONTENT_GENERATION_PROMPT.md`: 신규 주제 어휘·문장·문제·정답 JSON 생성
- `RENDERING_PROMPT.md`: 고정 좌표 PDF 출력 및 Postflight 검증
- `VALIDATION_PROMPT.md`: 구조·콘텐츠·디자인·시각 비교 검증


## 5. PHASE 9 독립 재현 테스트 보완 명세
- **`answers.json` 번들 래퍼 구조**: `validate_content.py`는 최상위 객체 `{"data_version": "2.0.0", "answers": [AnswerRecord, ...]}` 형식을 사용한다.
- **중첩 텍스트 객체 형식**: `concept_box.data.rules[].text` 및 `instruction_prompt.data.text`는 3단계 OCR 호환 객체 `{"raw_ocr_text": "...", "verified_text": "...", "normalized_text": "..."}`를 사용한다.
- **Answer Key 페이지 매핑 공식**: 본문 페이지 `p` (`16 <= p <= 214`)의 정답지 물리 페이지는 `215 + (p - 16) // 4` (`LF_G1_PDF_NNN`)이다(Handwriting p.11–15 제외).
- **문항 수직 간격 가이드 (`SKILL_SENTENCE_REWRITE_V1`)**: `exercise_list` (`y=242`, `height=440`) 내 5문항은 기본 `stride ≈ 82–88 pt`, 항목 높이 `62–76 pt`를 사용하며, 우측 삽화(`x=348..526, y=338..472`) 구간에서는 문장 폭을 `340 pt` 이내로 제한한다.
