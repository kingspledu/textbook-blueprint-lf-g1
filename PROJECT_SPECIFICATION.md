# TEXTBOOK BLUEPRINT v2.0

## AI 교재 역설계·페이지 구조화·신규 교재 생성 통합 명세서

-   문서 버전: 2.0
-   문서 상태: 개선된 통합 기획 및 구현 명세
-   기준 원본: `Language Fundamentals Grade 1.pdf`
-   기존 기획서: `writing-block.md`
-   목적: 원본 교재의 교육적 구조와 편집 규격을 데이터화하고, 새로운
    콘텐츠를 동일한 페이지 체계에 적용하여 일관된 PDF 교재를 생성하는
    시스템 구축

------------------------------------------------------------------------

# 0. 문서 사용 방법 및 기본 원칙

이 문서는 다음 세 가지를 하나의 구현 명세로 통합한다.

1.  원본 PDF를 분석하여 교재의 구조·콘텐츠·디자인 정보를 추출하는 작업
2.  분석 결과를 JSON, 에셋, 스키마, AI 레퍼런스 문서로 보존하는 작업
3.  새로운 어휘·문장·주제·문제를 기존 페이지 구조에 적용하여 PDF로
    출력하고 검증하는 작업

이 문서는 단순한 AI 프롬프트가 아니라 개발자, AI 에이전트, 콘텐츠
제작자가 공통으로 사용하는 **프로젝트 마스터 명세서**다.

## 0-1. 절대 원칙

-   원본 PDF와 검수 완료된 원본 데이터가 사실 판단의 기준(Source of
    Truth)이다.
-   확인되지 않은 페이지 정보, 텍스트, 좌표, 폰트, 색상, 교육 목표를
    임의로 만들어내지 않는다.
-   PDF 물리 페이지 번호와 교재에 인쇄된 페이지 번호를 별도로 관리한다.
-   OCR 원문, OCR 정정본, 정규화 텍스트를 서로 덮어쓰지 않고 분리해
    보존한다.
-   페이지 유형이 다르면 별도의 템플릿으로 정의한다.
-   콘텐츠 생성 AI와 페이지 렌더링 엔진의 역할을 분리한다.
-   콘텐츠가 정해진 공간에 들어가지 않을 때 페이지 레이아웃을 임의로
    바꾸지 않는다.
-   원본과 신규 페이지의 구조·콘텐츠·시각적 차이를 검증한 후에만 완료
    처리한다.
-   분석되지 않은 페이지는 분석 완료로 표시하지 않는다.
-   원본과 신규 교재의 저작권·사용 권한을 확인한 뒤 허용된 범위에서
    에셋과 디자인을 재사용한다.

## 0-2. 용어 정의

  -----------------------------------------------------------------------
  용어                                정의
  ----------------------------------- -----------------------------------
  Physical PDF Page                   PDF 파일에서 실제로 세는 페이지
                                      인덱스

  Printed Page Number                 교재 이미지에 인쇄된 페이지 번호

  Book Architecture                   책 전체의 단원·섹션·페이지 관계

  Page Blueprint                      특정 페이지의
                                      구조·좌표·스타일·콘텐츠 슬롯 명세

  Page Template                       여러 페이지에 반복 적용할 수 있는
                                      레이아웃 설계

  Component                           제목, 지시문, 문제, 답안선, 삽화 등
                                      페이지를 구성하는 요소

  Content Slot                        새로운 콘텐츠가 들어갈 수 있도록
                                      정의한 고정 영역

  Design Token                        색상·글꼴·간격·선 굵기 등 공통
                                      디자인 값

  Asset                               삽화, 사진, 아이콘, 배경, 원본
                                      페이지 이미지 등 외부 리소스

  Renderer                            구조화된 JSON과 에셋을 실제 PDF
                                      페이지로 변환하는 프로그램

  Validation                          구조·콘텐츠·디자인·출력 품질을
                                      검사하는 절차
  -----------------------------------------------------------------------

------------------------------------------------------------------------

# 1. 프로젝트 정의

## 1-1. 프로젝트 목적

원본 PDF 교재를 페이지 단위로 정밀 분석하여 다음 정보를 기계가 처리할 수
있는 형태로 변환한다.

-   전체 교재의 구성 및 학습 순서
-   단원·주제·페이지별 교육적 목적
-   모든 페이지의 편집 구조와 구성 요소
-   텍스트·삽화·표·선·테두리·배경의 위치와 크기
-   타이포그래피 및 디자인 규칙
-   문제 유형, 문제 수, 답변 방식 및 콘텐츠 길이 제한
-   학습 목표와 교육 표준의 연결 관계
-   정답지와 본문 문제의 연결 관계
-   새로운 콘텐츠를 생성하기 위한 규칙

최종적으로 AI가 원본 PDF를 매번 다시 분석하지 않더라도, 구조화된
데이터와 페이지 설계 명세를 참조하여 새로운 교재를 제작할 수 있게 한다.

## 1-2. 최종 목표

새로운 교재의 주제, 어휘, 문장, 지문, 등장인물, 문제 및 삽화 소재는
변경할 수 있어야 한다.

반면 사용자가 원본 판본 규격을 유지하도록 선택한 경우 다음 요소는
고정한다.

-   페이지 수와 페이지 순서
-   페이지별 유형과 템플릿
-   단원별 학습 구조
-   구성 요소의 종류와 개수
-   콘텐츠 슬롯의 수와 위치
-   페이지 크기와 레이아웃
-   디자인 토큰 및 스타일 규칙
-   문제 유형과 응답 방식
-   정답지 연결 구조
-   교육 목표 및 난이도 체계

**핵심 개념: 원본 교재의 제작 규칙을 디지털 데이터로 보존하고, 새로운
교육 콘텐츠를 기존의 고정된 페이지 구조에 삽입하여 새로운 교재를
생성한다.**

## 1-3. 프로젝트의 세 가지 핵심 시스템

### A. Textbook Digital Twin

원본 교재를 물리 페이지, 텍스트 블록, 시각 요소, 콘텐츠 슬롯 단위로
디지털화한다.

### B. Textbook Blueprint

원본의 페이지 유형, 디자인 시스템, 컴포넌트, 학습 구조, 데이터 관계를
명세한다.

### C. Textbook Generator

새로운 콘텐츠를 생성하고, 고정형 렌더링 엔진을 통해 PDF 교재로 출력한다.

------------------------------------------------------------------------

# 2. 기준 원본 PDF 인벤토리

## 2-1. 확인된 원본 파일 정보

아래 정보는 첨부된 실제 PDF의 파일 메타데이터와 페이지 이미지 구조를
확인하여 기록한 값이다.

  항목                 확인된 값
  -------------------- -----------------------------------
  파일명               Language Fundamentals Grade 1.pdf
  교재명               Language Fundamentals
  학년                 Grade 1
  전체 PDF 페이지      270페이지
  페이지 크기          566.4 × 778.8 pt
  환산 크기            약 199.8 × 274.7 mm
  페이지 이미지 크기   2360 × 3245 px
  이미지 해상도        300 × 300 dpi
  이미지 형식          JPEG
  이미지 색상 모드     RGB
  페이지 구성          페이지당 전체 페이지 이미지 1개
  텍스트 레이어        추출 가능한 텍스트 레이어 없음
  제작/스캔 정보       Samsung MFP, 300 × 300 dpi

**중요:** 일부 파일 미리보기 또는 문서 추출 도구가 150페이지까지만
표시하더라도 실제 원본 PDF의 총 페이지 수를 150페이지로 판단하지 않는다.
실제 파일 메타데이터 기준 총 페이지는 270페이지다.

## 2-2. 원본 PDF의 물리 페이지 구성

  PDF 물리 페이지   구성                                 처리 방식
  ----------------- ------------------------------------ -----------------------
  1                 표지                                 Cover Template
  2--5              Contents                             목차 템플릿
  6--7              Common Core Language Standards       표준 색인 템플릿
  8--10             교재 소개 및 활용 안내               Introduction Template
  11--214           본문 학습 활동 204페이지             Skill Page Templates
  215--264          Answer Key 50페이지                  Answer Key Templates
  265--270          Daily Language Review 샘플 6페이지   별도 샘플 템플릿

원본의 9페이지 소개에는 204페이지의 skill-based activities와 29개의
review pages가 언급되어 있다. 이 수치는 원본에 기재된 설명으로 보존하고,
실제 페이지별 검수 결과와 별도로 관리한다.

## 2-3. 본문 단원 구조

원본 목차를 기준으로 다음과 같이 단원 및 주제를 분류한다.

  영역               목차상 페이지 범위
  ---------------- --------------------
  Handwriting                    11--15
  Nouns                          16--38
  Adjectives                     39--60
  Pronouns                       61--74
  Verbs                          75--91
  Adverbs                        93--96
  Prepositions                  97--101
  Sentences                    102--127
  Capitalization               128--141
  Punctuation                  142--160
  Usage                        161--165
  Vocabulary                   166--214

목차에 표시된 범위는 구조 분석의 출발점이다. 실제 페이지의
단원·주제·인쇄 페이지 번호는 개별 페이지 이미지와 대조하여 확정한다.
페이지 번호의 공백이나 예외를 임의로 보정하지 않는다.

## 2-4. 원본의 페이지 유형별 분리

다음 영역은 하나의 템플릿 체계로 취급하지 않는다.

1.  표지 및 앞부분 안내 페이지
2.  본문 학습 페이지
3.  Review 페이지
4.  Answer Key 페이지
5.  Daily Language Review 샘플 페이지

특히 Answer Key는 본문 페이지의 축소 이미지와 정답 표시를 활용하는 별도
편집 구조다. 일반 학습 페이지 템플릿을 그대로 재사용하지 않는다.

Daily Language Review 샘플은 본문 204페이지의 일부로 합산하지 않고 별도
부록·샘플 컬렉션으로 관리한다.

## 2-5. 확인된 정보와 추가 분석이 필요한 정보 구분

### 확인된 정보

-   실제 PDF 물리 페이지 수
-   페이지 크기
-   페이지별 이미지 크기 및 해상도
-   PDF가 이미지 기반이라는 사실
-   목차에 기재된 주요 단원과 페이지 범위
-   Answer Key 및 Daily Language Review 샘플의 위치

### 추가 분석이 필요한 정보

-   각 페이지의 정확한 텍스트 좌표
-   각 구성 요소의 경계 상자
-   글꼴의 실제 서체명
-   글자 크기, 자간, 행간
-   정확한 색상 코드
-   선 굵기와 테두리 곡률
-   삽화별 경계와 사용 관계
-   페이지 유형별 세부 템플릿
-   각 문제의 콘텐츠 슬롯 제한
-   페이지별 CCSS 코드 및 학습 목표

확인되지 않은 값을 확정된 원본 사양처럼 기록하지 않는다.

------------------------------------------------------------------------

# 3. 원본 PDF 전수 분석 파이프라인

## 3-1. 분석 순서

원본 PDF는 다음 순서로 분석한다.

1.  PDF 파일 무결성 및 메타데이터 검사
2.  전체 270페이지 이미지 추출
3.  페이지별 이미지 크기 및 해상도 검사
4.  OCR을 통한 텍스트 추출
5.  텍스트 영역 및 시각 요소 탐지
6.  레이아웃 영역 분리
7.  읽기 순서 및 계층 관계 분석
8.  페이지 유형 분류
9.  원문과 OCR 결과 대조
10. 페이지별 JSON 생성
11. 사람 또는 검수 프로세스에 의한 오류 확인
12. 분석 완료 상태 기록

## 3-2. 이미지 기반 PDF 처리 원칙

원본 PDF는 페이지마다 전체 페이지 이미지가 삽입된 스캔 문서다.

따라서 일반적인 PDF 텍스트 추출만으로 전체 원문을 복구할 수 있다고
가정하지 않는다.

OCR과 이미지 분석을 기본 처리 방식으로 사용한다.

### 추출 대상

-   제목 및 소제목
-   본문 설명
-   예문
-   문제 지시문
-   질문
-   선택지
-   단어 상자
-   표 및 달력 내부 텍스트
-   학생 작성 영역의 안내문
-   페이지 번호
-   단원명 및 학습 번호
-   CCSS 코드
-   저작권 및 출처 표시
-   삽화 내부의 문자
-   정답 표시

## 3-3. OCR 데이터 보존

OCR 데이터는 다음 세 종류로 분리한다.

  필드              설명
  ----------------- --------------------------------------
  raw_ocr_text      OCR 엔진이 최초로 인식한 원문
  verified_text     원본 이미지와 대조하여 검수한 텍스트
  normalized_text   검색 및 분석을 위해 정규화한 텍스트

원본 추출값을 덮어쓰지 않는다.

철자, 대소문자, 문장 부호, 숫자, 공백, 줄바꿈이 불확실한 경우 원본
이미지에서 확인한다.

OCR이 불확실한 단어를 AI가 문맥만으로 임의 수정하지 않는다.

## 3-4. OCR 신뢰도 및 검수 상태

모든 텍스트 블록에 다음 정보를 기록한다.

-   OCR 엔진 및 버전
-   인식 신뢰도
-   검수 상태
-   정정 이력
-   원본 이미지 참조
-   검수자 또는 검수 프로세스
-   검수 일시

권장 상태 값:

-   `pending`: 미검수
-   `machine_extracted`: OCR 추출 완료
-   `needs_review`: 검수 필요
-   `verified`: 원본 대조 완료
-   `corrected`: 정정 완료
-   `unreadable`: 원본에서도 판독 불가

## 3-5. 시각 요소 분리

각 페이지를 다음 유형으로 분리한다.

  요소 유형       예시
  --------------- -----------------------------------
  Text            제목, 설명, 문제, 선택지
  Illustration    학습용 삽화
  Shape           원, 사각형, 말풍선
  Line            답안선, 밑줄, 연결선
  Border          테두리, 박스
  Table           표, 달력
  Icon            문장 부호, 체크 표시, 기호
  Background      배경색, 음영
  Header          상단 단원명 및 번호
  Footer          페이지 번호, 학습 주제, 표준 코드
  Writing Guide   필기용 줄 및 가이드라인

원본 페이지 이미지 전체를 하나의 에셋으로만 취급하지 않는다. 가능한
범위에서 독립된 구성 요소로 분리하고, 분리할 수 없는 요소는 이미지 기반
컴포넌트로 보존한다.

------------------------------------------------------------------------

# 4. 페이지 좌표 및 레이아웃 명세

## 4-1. 좌표 체계

페이지 좌표는 다음 두 체계를 함께 보존한다.

1.  원본 픽셀 좌표
2.  정규화 좌표(0\~1)

필요한 경우 실제 페이지 크기를 기준으로 mm 좌표도 저장한다.

좌표 기준점은 페이지 좌측 상단으로 통일한다.

### 기본 좌표 필드

-   `x`: 좌측 시작 좌표
-   `y`: 상단 시작 좌표
-   `width`: 요소 너비
-   `height`: 요소 높이
-   `rotation`: 회전 각도
-   `z_index`: 겹침 순서
-   `parent_id`: 상위 요소
-   `reading_order`: 읽기 순서

### 좌표 변환

정규화 좌표는 다음과 같이 정의한다.

-   `x_norm = x_px / page_width_px`
-   `y_norm = y_px / page_height_px`
-   `width_norm = width_px / page_width_px`
-   `height_norm = height_px / page_height_px`

원본 해상도가 바뀌어도 정규화 좌표를 사용해 배치 관계를 유지할 수 있어야
한다.

## 4-2. 페이지 영역 분석

각 페이지를 다음 영역으로 구분한다.

-   Header Area
-   Instruction Area
-   Main Content Area
-   Exercise Area
-   Illustration Area
-   Answer Area
-   Footer Area
-   Decorative Area

모든 페이지에 동일한 영역이 존재한다고 가정하지 않는다.

## 4-3. 레이아웃 관계

좌표뿐 아니라 요소 사이의 관계도 기록한다.

예시:

-   제목 아래에 설명 박스가 위치한다.
-   문제 지시문 아래에 문항 목록이 이어진다.
-   삽화는 특정 문제와 연결된다.
-   답안선은 특정 문항의 응답 영역이다.
-   페이지 하단의 CCSS 코드는 해당 페이지의 학습 목표를 나타낸다.

이러한 관계는 `parent_id`, `related_component_ids`, `content_slot_id`로
연결한다.

## 4-4. 텍스트 배치 속성

텍스트 구성 요소에는 다음 속성을 기록한다.

-   font_family
-   font_size
-   font_weight
-   font_style
-   text_color
-   alignment
-   line_height
-   letter_spacing
-   paragraph_spacing
-   line_breaks
-   max_lines
-   overflow_rule

원본 PDF가 이미지 기반이므로 실제 폰트 파일이나 폰트명을 직접 추출할 수
있다고 가정하지 않는다. 시각적으로 추정한 서체와 실제 사용 가능한 대체
폰트를 구분한다.

------------------------------------------------------------------------

# 5. Book Architecture: 전체 교재 구조

## 5-1. 계층 구조

``` text
BOOK
 ├── FRONT_MATTER
 │    ├── COVER
 │    ├── TABLE_OF_CONTENTS
 │    ├── CCSS_INDEX
 │    └── INTRODUCTION
 │
 ├── MAIN_CONTENT
 │    ├── HANDWRITING
 │    ├── GRAMMAR
 │    ├── MECHANICS
 │    ├── USAGE
 │    └── VOCABULARY
 │
 ├── ANSWER_KEY
 │
 └── SAMPLE_APPENDIX
      └── DAILY_LANGUAGE_REVIEW
```

## 5-2. Book Architecture 데이터

전체 교재는 다음 정보를 포함한다.

-   book_id
-   title
-   grade_level
-   source_file
-   total_physical_pages
-   page_size
-   resolution
-   units
-   sections
-   page_ranges
-   learning_sequence
-   standards_index
-   answer_key_mapping
-   appendix_mapping

## 5-3. 단원 구조

각 단원은 다음 정보를 갖는다.

-   unit_id
-   unit_name
-   subject_area
-   page_start
-   page_end
-   learning_objectives
-   standards
-   skill_sequence
-   page_ids
-   review_page_ids
-   prerequisite_units
-   related_units

단원명이나 페이지 범위는 원본 목차와 실제 페이지를 대조하여 확정한다.

------------------------------------------------------------------------

# 6. Page Architecture: 페이지 유형 및 템플릿

## 6-1. 페이지 유형 분류

### A. Front Matter

-   Cover
-   Table of Contents
-   Common Core Standards Index
-   Introduction
-   How to Use the Book

### B. Main Skill Pages

-   Handwriting Practice
-   Concept Explanation
-   Example Sentence
-   Vocabulary Selection
-   Multiple Choice
-   Matching
-   Fill in the Blank
-   Sentence Correction
-   Sentence Completion
-   Word Box Exercise
-   Picture-Based Exercise
-   Table/Calendar Exercise
-   Writing Practice
-   Review Page

### C. Answer Key

-   Answer Key Page
-   Reduced Page Preview
-   Answer Annotation
-   Answer Key Index

### D. Sample Appendix

-   Daily Language Review
-   Weekly Practice
-   Daily Exercise
-   Review Sample

## 6-2. 페이지 유형은 실제 페이지 분석을 통해 확정

위 분류는 분석을 위한 초기 분류 체계다.

모든 유형이 실제 원본에 존재한다고 가정하지 않는다. 실제 페이지에서
확인된 유형만 활성화하고, 새로운 유형이 발견되면 추가한다.

## 6-3. 페이지 템플릿 정의

각 템플릿은 다음 항목을 포함한다.

-   template_id
-   template_name
-   applicable_page_types
-   page_dimensions
-   layout_regions
-   component_tree
-   fixed_components
-   variable_slots
-   typography_rules
-   spacing_rules
-   asset_requirements
-   rendering_rules
-   validation_rules
-   example_page_ids

## 6-4. 대표 페이지 분석 대상

초기 시제품에서는 다음 페이지를 우선 분석한다.

  PDF 페이지   분석 목적
  ------------ ----------------------------
  1            표지
  2--5         목차 및 다단 구성
  6--7         CCSS 색인
  8--10        소개 및 활용 안내
  11--15       필기 연습
  16--17       명사 개념 및 문제
  36--40       명사·형용사 페이지 유형
  80--84       동사 시제 연습
  102--110     문장 영역의 대표 유형
  142--150     문장부호 및 달력·표 활용
  151--214     후반부 본문 유형 및 Review
  215--264     Answer Key
  265--270     Daily Language Review 샘플

대표 페이지는 템플릿을 설계하기 위한 샘플이다. 대표 페이지 분석만으로
전체 분석을 완료 처리하지 않는다.

## 6-5. 템플릿과 실제 페이지의 관계

-   템플릿은 반복되는 편집 규칙을 정의한다.
-   페이지별 JSON은 해당 페이지의 실제 구성과 콘텐츠를 정의한다.
-   한 템플릿을 여러 페이지가 공유할 수 있다.
-   한 페이지에 여러 컴포넌트가 배치될 수 있다.
-   예외적인 페이지는 별도 템플릿 또는 페이지별 오버라이드를 사용한다.

페이지별 예외를 공통 템플릿에 무리하게 흡수하지 않는다.

------------------------------------------------------------------------

# 7. Component Library: 구성 요소 라이브러리

## 7-1. 기본 컴포넌트

### Page Chrome

-   Page Header
-   Student Name Line
-   Unit Label
-   Lesson Number Badge
-   Page Footer
-   Page Number
-   Copyright Label
-   CCSS Badge

### Instruction Components

-   Instruction Box
-   Concept Explanation
-   Rule Statement
-   Example Sentence
-   Word Bank
-   Vocabulary List
-   Reading Prompt

### Exercise Components

-   Question Item
-   Multiple Choice Item
-   Answer Circle
-   Matching Pair
-   Fill-in-the-Blank
-   Sentence Rewrite
-   Sentence Completion
-   Short Answer
-   Extended Writing
-   Error Correction
-   Picture Observation
-   Table Question

### Visual Components

-   Illustration
-   Calendar
-   Table
-   Diagram
-   Icon
-   Border
-   Rounded Box
-   Writing Line
-   Dotted Guide Line
-   Underline

### Answer Key Components

-   Reduced Page Thumbnail
-   Answer Mark
-   Corrected Text
-   Answer Key Page Label
-   Answer Reference

## 7-2. 컴포넌트 정의 규칙

각 컴포넌트는 다음 정보를 갖는다.

-   component_id
-   component_type
-   component_name
-   default_style_id
-   bounding_box
-   required_fields
-   optional_fields
-   content_slots
-   layout_constraints
-   render_method
-   validation_rules
-   asset_refs

## 7-3. 컴포넌트의 고정 요소와 가변 요소

예시: Multiple Choice Item

고정 요소: - 문제 번호 위치 - 선택지 배열 방식 - 선택지 기호의 형태 -
텍스트 영역 크기 - 선택 원의 위치 - 컴포넌트 간 간격

가변 요소: - 질문 문장 - 선택지 텍스트 - 정답 선택지 - 문제에 연결되는
삽화

------------------------------------------------------------------------

# 8. Design System: 디자인 규칙

## 8-1. 분석 대상

-   페이지 크기
-   콘텐츠 여백
-   그리드
-   헤더 및 푸터
-   폰트 및 대체 폰트
-   글자 크기
-   글자 굵기
-   행간 및 자간
-   색상
-   테두리
-   선 굵기
-   모서리 곡률
-   삽화 크기
-   이미지 비율
-   정렬
-   컴포넌트 간격

## 8-2. 디자인 토큰

다음과 같은 토큰 체계를 구축한다.

``` json
{
  "design_system_id": "LF_G1_DESIGN_V1",
  "page": {
    "width_mm": 199.8,
    "height_mm": 274.7,
    "coordinate_origin": "top_left"
  },
  "typography": {
    "body": {
      "font_family": "TO_BE_VERIFIED",
      "font_size_pt": null,
      "line_height": null
    },
    "heading": {
      "font_family": "TO_BE_VERIFIED",
      "font_size_pt": null,
      "line_height": null
    }
  },
  "colors": {
    "text_primary": "TO_BE_SAMPLED",
    "border": "TO_BE_SAMPLED",
    "background": "TO_BE_SAMPLED",
    "accent": "TO_BE_SAMPLED"
  },
  "spacing": {
    "page_margin": null,
    "component_gap": null
  }
}
```

위 값 중 `TO_BE_VERIFIED`, `TO_BE_SAMPLED`, `null`은 실제 측정 전까지
확정하지 않는다.

## 8-3. 폰트 관리

원본이 이미지 스캔본이므로 PDF 내부의 폰트 정보를 그대로 추출할 수 없다.

따라서 다음 과정을 수행한다.

1.  원본 이미지에서 글꼴 형태를 시각적으로 분석한다.
2.  유사한 서체 후보를 비교한다.
3.  라이선스가 확보된 폰트를 선정한다.
4.  원본과 신규 렌더링 결과를 비교한다.
5.  대체 폰트와 사용 범위를 기록한다.

## 8-4. 이미지 및 삽화 관리

각 이미지 에셋에는 다음을 기록한다.

-   asset_id
-   source_page_id
-   file_name
-   file_path
-   width_px
-   height_px
-   aspect_ratio
-   asset_type
-   bounding_box
-   related_component_id
-   license_status
-   reuse_permission
-   replacement_asset_id

원본 삽화를 사용할 권한이 없는 경우 동일한 그림을 복제하지 않고 새로운
독립 삽화를 제작한다.

------------------------------------------------------------------------

# 9. Fixed Elements와 Variable Elements

## 9-1. 고정 요소

원본 판본 규격을 유지하는 모드에서는 다음 항목을 고정한다.

-   총 페이지 수
-   페이지 순서
-   페이지 크기
-   페이지별 유형
-   페이지 템플릿
-   컴포넌트 계층
-   컴포넌트 개수
-   콘텐츠 슬롯 개수
-   문제 유형
-   문항 수
-   선택지 수
-   답변 영역
-   학습 순서
-   CCSS 연결 구조
-   Answer Key 페이지 구성
-   부록 구성

## 9-2. 가변 요소

-   단원별 새로운 주제
-   어휘 세트
-   단어와 예문
-   문장 및 지문
-   등장인물
-   배경과 상황
-   문제의 구체적인 내용
-   선택지 문구
-   정답 및 해설
-   신규 삽화 소재

## 9-3. 고정·가변 충돌 해결

새로운 문장이나 어휘가 기존 슬롯에 맞지 않는 경우 다음 순서로 처리한다.

1.  문장 또는 어휘를 간결하게 수정한다.
2.  동일한 학습 목표를 유지하는 대체 문장을 생성한다.
3.  문제의 표현을 조정하되 난이도와 학습 목표를 유지한다.
4.  그래도 들어가지 않으면 검수 대상으로 표시한다.

페이지 크기, 글자 크기, 여백, 컴포넌트 위치를 AI가 임의로 변경하지
않는다.

## 9-4. 제작 모드

시스템은 다음 두 가지 모드를 지원한다.

### Mode A: Edition-Matched

-   원본의 페이지 수와 순서를 유지한다.
-   원본의 페이지 템플릿과 슬롯을 유지한다.
-   신규 콘텐츠만 교체한다.
-   정답지와 부록을 포함한 전체 범위를 유지한다.

### Mode B: Structure-Inspired

-   원본의 교육적 패턴과 기능적 구성 원리를 참고한다.
-   페이지 수와 레이아웃을 새롭게 설계할 수 있다.
-   원본과 구별되는 독립적인 디자인을 사용한다.
-   원본의 문장·삽화·독창적 시각 표현을 복제하지 않는다.

기본 모드는 사용자가 별도로 지정하지 않는 한 `Edition-Matched`로
설정하되, 실제 사용 전 권리와 허용 범위를 확인한다.

------------------------------------------------------------------------

# 10. Content Slot: 신규 콘텐츠 삽입 규칙

## 10-1. 슬롯의 목적

페이지의 고정된 레이아웃에 신규 콘텐츠를 삽입할 수 있도록 각 영역을
콘텐츠 슬롯으로 정의한다.

슬롯은 단순한 텍스트 상자가 아니라 교육적 기능과 출력 제약을 갖는 데이터
객체다.

## 10-2. 슬롯 필수 정보

-   slot_id
-   component_id
-   content_type
-   learning_objective
-   required_content
-   max_characters
-   max_words
-   max_lines
-   allowed_line_breaks
-   font_style_id
-   answer_type
-   illustration_requirement
-   validation_rule_ids

## 10-3. 콘텐츠 슬롯 예시

``` json
{
  "slot_id": "PAGE_080_QUESTION_01",
  "component_type": "sentence_rewrite",
  "content_type": "exercise_prompt",
  "learning_objective": "Use present tense verbs",
  "max_characters": 90,
  "max_words": 18,
  "max_lines": 2,
  "answer_type": "rewritten_sentence",
  "fixed_position": true,
  "overflow_allowed": false,
  "illustration_required": false
}
```

수치는 예시다. 실제 제한값은 원본 페이지의 영역 크기와 텍스트를 측정한
뒤 확정한다.

## 10-4. 콘텐츠 길이 검사

콘텐츠 생성 단계에서 다음을 검사한다.

-   글자 수
-   단어 수
-   예상 줄 수
-   문장 길이
-   글자 크기 기준 예상 너비
-   줄바꿈 가능 위치
-   답안 영역과의 간격
-   삽화와의 겹침 여부

단순한 문자 수만으로 출력 가능 여부를 판단하지 않는다. 실제 렌더링
폰트의 폭을 이용해 검사한다.

------------------------------------------------------------------------

# 11. Learning Structure: 교육적 구조

## 11-1. 학습 목표

각 페이지는 하나 이상의 학습 목표와 연결한다.

-   skill_id
-   skill_name
-   learning_objective
-   grade_level
-   prerequisite_skill_ids
-   related_skill_ids
-   standards
-   difficulty
-   assessment_type

## 11-2. 난이도 유지

신규 콘텐츠는 원본과 같은 학년 수준과 학습 목표를 유지한다.

난이도는 다음 요소를 기준으로 비교한다.

-   어휘 친숙도
-   문장 길이
-   문법 복잡도
-   문제 해결 단계 수
-   선택지의 유사성
-   읽기 및 추론 요구량
-   쓰기 부담

원본에 근거하지 않은 특정 Lexile 수치를 임의로 부여하지 않는다.

## 11-3. CCSS 연결

원본의 Common Core Language Standards 색인과 페이지 하단의 CCSS 표시를
분석하여 데이터화한다.

각 페이지에 다음 정보를 저장한다.

-   standard_code
-   standard_description
-   related_skill_id
-   related_page_ids
-   source_reference
-   verification_status

CCSS 코드가 확인되지 않은 페이지에는 임의로 코드를 배정하지 않는다.

## 11-4. Review 페이지

Review 페이지는 일반 연습 페이지와 별도 유형으로 정의한다.

-   해당 단원에서 학습한 기술
-   복습 범위
-   문항 유형
-   문항 수
-   객관식·서술형 비율
-   난이도
-   학습 목표별 문항 연결

원본 소개에서 29개의 review pages를 언급하므로 실제 페이지 전수 확인을
통해 해당 페이지를 식별한다.

------------------------------------------------------------------------

# 12. Answer Key 시스템

## 12-1. 독립적인 데이터 구조

Answer Key는 별도의 페이지 유형과 데이터 모델로 관리한다.

원본 PDF의 Answer Key는 PDF 물리 페이지 215--264에 위치한다.

본문의 문제와 정답을 ID로 연결한다.

## 12-2. 문제 ID 체계

예시:

-   `PAGE_016_Q01`
-   `PAGE_016_Q02`
-   `PAGE_016_Q03`

각 문제는 고유한 ID를 가진다.

## 12-3. 정답 데이터

``` json
{
  "answer_id": "ANSWER_PAGE_016_Q01",
  "question_id": "PAGE_016_Q01",
  "answer_type": "text",
  "correct_answer": "Example answer",
  "accepted_variants": [],
  "explanation": null,
  "source_page_id": "PAGE_016",
  "answer_key_page_id": "PDF_215"
}
```

위 값은 구조 예시이며 실제 정답은 신규 문제 데이터에서 생성하고
검증한다.

## 12-4. 정답 생성 규칙

-   정답은 문제 생성 시 함께 만든다.
-   정답과 문제는 반드시 ID로 연결한다.
-   복수 정답이 가능한 문제는 허용 답안 범위를 정의한다.
-   서술형 문제는 평가 기준 또는 예시 답안을 저장한다.
-   문제 수정 시 연결된 정답도 다시 검증한다.
-   정답이 없는 문제는 미완료 상태로 표시한다.

## 12-5. Answer Key 렌더링

Answer Key는 본문 페이지의 축소 미리보기와 정답 표시를 활용하는 별도
레이아웃으로 구현한다.

각 Answer Key 페이지에 포함되는 축소 페이지 수, 축소 비율, 간격, 정답
표시 방식은 실제 원본 페이지를 분석하여 확정한다.

본문 페이지 템플릿을 그대로 축소하는 방식만으로 완성했다고 판단하지
않는다.

------------------------------------------------------------------------

# 13. Daily Language Review 샘플 관리

PDF 물리 페이지 265--270은 Daily Language Review 샘플이다.

이 영역은 Language Fundamentals 본문과 별도의 컬렉션으로 관리한다.

필요한 데이터:

-   sample_id
-   week_number
-   day_number
-   exercise_type
-   prompt
-   question_items
-   answer_slots
-   illustrations
-   footer
-   page_id

샘플 페이지의 상단 Week/Day 표시, 문제 구성, 답안선, 하단 출처 표시를
별도로 분석한다.

사용자가 전체 270페이지 재현을 요청한 경우 이 샘플 영역도 범위에
포함한다. 본문만 제작하는 별도 프로젝트에서는 명시적으로 제외할 수 있다.

------------------------------------------------------------------------

# 14. JSON 데이터 아키텍처

## 14-1. 데이터 파일 구성

전체 원문을 하나의 JSON에 저장하는 방식과 페이지별 분할 JSON을 함께
제공한다.

단, 중복 데이터의 불일치를 방지하기 위해 단일 기준 데이터 모델을
유지한다.

통합 JSON과 분할 JSON은 동일한 원본 데이터베이스에서 자동 생성한다.

## 14-2. 권장 폴더 구조

``` text
textbook-blueprint/
│
├── README.md
├── AI_MASTER_REFERENCE.md
├── PROJECT_SPECIFICATION.md
│
├── source/
│   ├── original.pdf
│   ├── source_manifest.json
│   └── extraction_report.json
│
├── data/
│   ├── book/
│   │   ├── book_metadata.json
│   │   ├── book_architecture.json
│   │   └── table_of_contents.json
│   │
│   ├── original/
│   │   ├── original_textbook_master.json
│   │   ├── text_index.json
│   │   └── pages/
│   │       ├── pdf_001.json
│   │       ├── pdf_002.json
│   │       └── ...
│   │
│   ├── units/
│   │   ├── unit_handwriting.json
│   │   ├── unit_nouns.json
│   │   └── ...
│   │
│   ├── architecture/
│   │   ├── page_templates.json
│   │   ├── component_tree.json
│   │   ├── dependency_map.json
│   │   └── page_type_registry.json
│   │
│   ├── design/
│   │   ├── design_tokens.json
│   │   ├── typography.json
│   │   ├── colors.json
│   │   ├── grid_system.json
│   │   └── styles.json
│   │
│   ├── components/
│   │   ├── components.json
│   │   └── component_schemas.json
│   │
│   ├── learning/
│   │   ├── learning_structure.json
│   │   ├── standards.json
│   │   ├── skill_map.json
│   │   └── review_map.json
│   │
│   ├── content/
│   │   ├── content_generation_rules.json
│   │   ├── vocabulary_rules.json
│   │   ├── sentence_rules.json
│   │   └── exercise_patterns.json
│   │
│   ├── answers/
│   │   ├── answer_key_master.json
│   │   └── answer_key_pages/
│   │
│   └── schemas/
│       ├── book.schema.json
│       ├── page.schema.json
│       ├── component.schema.json
│       ├── content_slot.schema.json
│       ├── answer.schema.json
│       └── asset.schema.json
│
├── assets/
│   ├── original_pages/
│   ├── illustrations/
│   ├── icons/
│   ├── backgrounds/
│   └── fonts/
│
├── ai-reference/
│   ├── SOURCE_ANALYSIS_PROMPT.md
│   ├── PAGE_BLUEPRINT_PROMPT.md
│   ├── CONTENT_GENERATION_PROMPT.md
│   ├── RENDERING_PROMPT.md
│   └── VALIDATION_PROMPT.md
│
├── templates/
│   ├── pages/
│   ├── components/
│   └── styles/
│
├── engine/
│   ├── json_loader
│   ├── ocr_pipeline
│   ├── layout_analyzer
│   ├── asset_manager
│   ├── content_validator
│   ├── renderer
│   ├── answer_key_builder
│   └── pdf_exporter
│
├── validation/
│   ├── structural_reports/
│   ├── visual_reports/
│   ├── ocr_reports/
│   └── answer_reports/
│
└── output/
    ├── previews/
    ├── generated_pages/
    └── final_pdf/
```

## 14-3. 핵심 JSON 예시

``` json
{
  "book_id": "LF_G1",
  "title": "Language Fundamentals",
  "grade_level": "Grade 1",
  "source_document": {
    "file_name": "Language Fundamentals Grade 1.pdf",
    "total_physical_pages": 270,
    "page_width_pt": 566.4,
    "page_height_pt": 778.8,
    "page_width_mm": 199.8,
    "page_height_mm": 274.7,
    "image_width_px": 2360,
    "image_height_px": 3245,
    "dpi": 300,
    "text_layer_available": false
  },
  "page_ranges": [
    {
      "range_id": "FRONT_MATTER",
      "pdf_start": 1,
      "pdf_end": 10
    },
    {
      "range_id": "MAIN_CONTENT",
      "pdf_start": 11,
      "pdf_end": 214
    },
    {
      "range_id": "ANSWER_KEY",
      "pdf_start": 215,
      "pdf_end": 264
    },
    {
      "range_id": "DAILY_LANGUAGE_REVIEW_SAMPLE",
      "pdf_start": 265,
      "pdf_end": 270
    }
  ],
  "data_version": "2.0.0"
}
```

## 14-4. 페이지별 JSON 예시

``` json
{
  "page_id": "LF_G1_PDF_008",
  "physical_pdf_page": 8,
  "printed_page_number": 8,
  "section_id": "FRONT_MATTER",
  "page_type": "introduction",
  "template_id": "INTRODUCTION_01",
  "source_asset_id": "SOURCE_PAGE_008",
  "page_dimensions": {
    "width_mm": 199.8,
    "height_mm": 274.7
  },
  "reading_order": [
    "COMP_001",
    "COMP_002",
    "COMP_003"
  ],
  "components": [
    {
      "component_id": "COMP_001",
      "component_type": "page_heading",
      "bbox_px": {
        "x": 0,
        "y": 0,
        "width": 0,
        "height": 0
      },
      "bbox_normalized": {
        "x": 0.0,
        "y": 0.0,
        "width": 0.0,
        "height": 0.0
      },
      "style_id": "STYLE_TO_BE_ANALYZED",
      "content_slot_ids": []
    }
  ],
  "learning_objectives": [],
  "standards": [],
  "asset_refs": [],
  "verification": {
    "ocr_status": "pending",
    "layout_status": "pending",
    "visual_status": "pending",
    "overall_status": "pending"
  }
}
```

좌표 예시는 구조 설명을 위한 값이며 실제 좌표로 사용하지 않는다.

## 14-5. 데이터 버전 관리

-   원본 추출 버전
-   OCR 정정 버전
-   페이지 구조 버전
-   디자인 시스템 버전
-   컴포넌트 버전
-   콘텐츠 생성 버전
-   렌더링 엔진 버전

각 버전은 서로 연결되어야 한다.

페이지 구조가 변경되면 해당 페이지를 참조하는 템플릿과 검증 결과를 다시
검사한다.

------------------------------------------------------------------------

# 15. AI Reference Website

## 15-1. 웹사이트의 목적

웹사이트는 문서 파일을 단순히 업로드해 두는 저장소가 아니다.

AI와 개발자가 필요한 페이지 구조, 원문, 컴포넌트, 디자인 규칙, 학습
목표를 검색하고 조회할 수 있는 중앙 레퍼런스 시스템이다.

## 15-2. 메뉴 구성

### 01. Overview

-   프로젝트 개요
-   원본 교재 정보
-   총 페이지 수
-   분석 진행률
-   데이터 검수율
-   오류 현황
-   버전 정보

### 02. Original Textbook

-   원본 PDF 열람
-   페이지별 이미지
-   페이지별 OCR
-   원문 검색
-   페이지별 텍스트 블록
-   에셋 열람

### 03. Book Architecture

-   전체 목차
-   단원별 구조
-   페이지 범위
-   학습 순서
-   CCSS 색인
-   Review 구조

### 04. Page Blueprint

-   페이지별 레이아웃
-   구성 요소 트리
-   좌표
-   콘텐츠 슬롯
-   읽기 순서
-   템플릿 연결

### 05. Design System

-   폰트
-   색상
-   여백
-   그리드
-   테두리
-   타이포그래피
-   페이지 공통 스타일

### 06. Component Library

-   컴포넌트 목록
-   컴포넌트별 구조
-   스타일
-   필수 데이터
-   콘텐츠 슬롯
-   사용 페이지

### 07. Learning Structure

-   학습 목표
-   어휘 및 문장 규칙
-   문법 구조
-   문제 유형
-   난이도
-   CCSS 연결

### 08. JSON Reference

-   전체 JSON
-   페이지별 JSON
-   단원별 JSON
-   Schema
-   데이터 검색
-   JSON 업로드 및 다운로드
-   버전 관리

### 09. Content Generation

-   신규 주제 입력
-   어휘 생성
-   문장 생성
-   문제 생성
-   콘텐츠 슬롯 배치
-   정답 생성

### 10. Live Preview

-   원본 페이지
-   신규 페이지
-   페이지별 비교
-   오버레이 비교
-   수정 이력

### 11. Validation

-   OCR 검증
-   구조 검증
-   콘텐츠 검증
-   디자인 검증
-   정답지 검증
-   PDF 검증

### 12. Export

-   JSON 다운로드
-   AI Reference 패키지
-   페이지 이미지
-   신규 교재 PDF
-   검증 보고서

## 15-3. AI 데이터 접근 기능

AI가 웹사이트에 등록된 정보를 실제로 활용할 수 있도록 다음 접근 기능을
제공한다.

-   책 전체 메타데이터 조회
-   페이지 ID로 페이지 JSON 조회
-   단원 ID로 단원 정보 조회
-   템플릿 ID로 템플릿 조회
-   컴포넌트 ID로 컴포넌트 조회
-   학습 목표 및 CCSS 검색
-   원문 검색
-   관련 에셋 경로 조회
-   Answer Key 연결 조회
-   데이터 버전 조회

웹사이트 화면을 보여주는 것만으로 AI가 모든 데이터를 자동으로 읽을 수
있다고 가정하지 않는다. API 또는 명시적인 데이터 내보내기 경로를
제공한다.

------------------------------------------------------------------------

# 16. 신규 교재 생성 시스템

## 16-1. 생성 절차

1.  제작 모드 선택
2.  신규 교재 주제 설정
3.  학습 목표와 난이도 설정
4.  원본 Book Architecture 조회
5.  대상 페이지 템플릿 조회
6.  페이지별 Content Slot 조회
7.  신규 어휘 및 문장 생성
8.  문제 및 선택지 생성
9.  정답 및 해설 생성
10. 삽화 소재 및 에셋 생성
11. 콘텐츠 길이 및 난이도 검증
12. 페이지별 JSON 생성
13. 렌더링 엔진 실행
14. PDF 출력
15. 전체 검증
16. 오류 페이지 수정 및 재출력

## 16-2. 콘텐츠 생성 AI의 역할

AI는 다음 작업을 수행한다.

-   원본 페이지의 학습 목적 분석
-   새로운 어휘와 문장 생성
-   문법 및 문제 유형 유지
-   문제와 정답 생성
-   콘텐츠 길이 제한 준수
-   삽화 설명 생성
-   페이지별 JSON 작성

AI가 임의로 페이지 크기, 좌표, 글꼴, 여백, 컴포넌트 수를 변경하지
않는다.

## 16-3. 렌더링 엔진의 역할

렌더링 엔진은 다음 작업을 수행한다.

-   페이지 규격 적용
-   좌표 기반 컴포넌트 배치
-   폰트 및 스타일 적용
-   이미지 및 삽화 배치
-   텍스트 줄바꿈
-   답안선 및 도형 출력
-   페이지 번호 및 푸터 출력
-   PDF 생성
-   출력 후 검사

## 16-4. 역할 분리 원칙

``` text
AI CONTENT GENERATOR
        |
        v
STRUCTURED PAGE JSON
        |
        v
SCHEMA VALIDATOR
        |
        v
LAYOUT / RENDERING ENGINE
        |
        v
PDF PAGE OUTPUT
        |
        v
VISUAL & STRUCTURAL VALIDATOR
        |
        v
FINAL TEXTBOOK PDF
```

AI가 직접 페이지 디자인을 매번 새로 그리는 방식은 기본 제작 방식으로
사용하지 않는다.

------------------------------------------------------------------------

# 17. 렌더링 엔진 기술 명세

## 17-1. 권장 렌더링 방식

고정 좌표 기반의 벡터 레이아웃을 기본으로 한다.

권장 구성:

1.  JSON Loader
2.  JSON Schema Validator
3.  Asset Loader
4.  Layout Engine
5.  Typography Engine
6.  Component Renderer
7.  SVG 또는 이에 준하는 벡터 페이지 생성
8.  PDF Exporter
9.  PDF Postflight Validator

SVG 기반의 페이지 장면(Scene Graph)을 사용하면 텍스트, 선, 도형, 테두리,
이미지의 위치를 명시적으로 제어하기 쉽다.

실제 PDF 변환 라이브러리와 구현 언어는 시제품 검증 후 확정한다.

## 17-2. 렌더링 요구사항

-   페이지 크기 고정
-   페이지 방향 고정
-   좌표 기반 배치
-   폰트 임베딩
-   이미지 해상도 유지
-   벡터 선과 도형 보존
-   텍스트 줄바꿈 제어
-   텍스트 넘침 탐지
-   이미지 잘림 탐지
-   페이지 번호 자동 관리
-   PDF 페이지 수 검사
-   출력 파일 무결성 검사

## 17-3. 페이지 생성 실패 처리

다음 상황이 발생하면 자동으로 완료 처리하지 않는다.

-   텍스트가 영역을 초과함
-   폰트가 없거나 대체됨
-   삽화가 잘림
-   구성 요소가 겹침
-   답안선이 누락됨
-   콘텐츠 슬롯이 비어 있음
-   필수 페이지가 누락됨
-   JSON 참조가 깨짐

오류를 페이지 ID와 컴포넌트 ID 기준으로 기록한다.

------------------------------------------------------------------------

# 18. 검증 시스템

## 18-1. 구조 검증

-   페이지 수
-   페이지 순서
-   페이지 ID
-   페이지 유형
-   템플릿 연결
-   컴포넌트 수
-   콘텐츠 슬롯 수
-   단원 연결
-   부록 및 Answer Key 범위

## 18-2. 원문 및 OCR 검증

-   OCR 누락 여부
-   원문 대조 여부
-   숫자 및 기호 정확성
-   문장 부호 정확성
-   대소문자 정확성
-   읽기 순서 정확성
-   미검수 텍스트 존재 여부

## 18-3. 콘텐츠 검증

-   문제 개수
-   선택지 수
-   문장 수
-   어휘 수
-   지문 길이
-   학습 목표
-   난이도
-   문법 정확성
-   문제와 정답의 연결
-   CCSS 연결

## 18-4. 디자인 검증

-   페이지 크기
-   주요 컴포넌트 좌표
-   글꼴
-   글자 크기
-   행간
-   색상
-   여백
-   테두리
-   이미지 크기
-   이미지 비율
-   컴포넌트 간 간격
-   정렬
-   줄바꿈

## 18-5. 시각적 비교

다음 방법을 병행한다.

### Overlay Comparison

원본과 신규 페이지를 같은 크기로 정렬한 후 반투명하게 겹쳐서 위치 차이를
확인한다.

### Difference Image

두 페이지의 픽셀 차이를 계산해 변경 영역을 표시한다.

### Region Comparison

헤더, 설명 박스, 문제 영역, 삽화, 답안선, 푸터 등 영역별로 비교한다.

### Text Bounding Box Comparison

텍스트의 경계 상자와 줄바꿈 위치를 비교한다.

## 18-6. 권장 합격 기준

아래는 프로젝트 초기 제안 기준이다. 대표 페이지 시제품을 만든 뒤 실제
인쇄 품질에 맞게 최종 확정한다.

  항목                  제안 기준
  --------------------- ----------------------------------
  전체 페이지 수        지정 범위와 100% 일치
  페이지 순서           100% 일치
  필수 컴포넌트         누락 0건
  필수 콘텐츠 슬롯      누락 0건
  OCR 검수              원문 대상 텍스트 전수 검수
  텍스트 넘침           0건
  이미지 잘림           0건
  잘못된 참조 ID        0건
  문제-정답 연결 오류   0건
  페이지 크기           원본 규격과 일치
  주요 레이아웃         파일럿에서 확정한 허용 오차 이내
  PDF 파일 무결성       오류 0건

정량적 시각 차이 기준은 원본 스캔의 기울기, 압축, 인쇄 노이즈를 고려해
별도로 조정한다. 단순 픽셀 차이만으로 디자인 실패를 판정하지 않는다.

## 18-7. 검증 상태

-   `not_started`
-   `in_progress`
-   `passed`
-   `failed`
-   `needs_manual_review`
-   `blocked`

전체 교재의 상태는 개별 페이지의 상태를 집계하여 계산한다.

------------------------------------------------------------------------

# 19. 저작권 및 에셋 사용 권한 관리

원본 PDF에는 Evan-Moor의 저작권 표시가 포함되어 있다.

기술적인 분석과 실제 복제·배포·판매의 허용 범위는 별개의 문제다.

프로젝트 시작 시 다음 사항을 확인한다.

-   원본 PDF의 사용 권한
-   원본 텍스트의 재사용 권한
-   삽화 및 이미지의 재사용 권한
-   페이지 디자인의 복제 및 배포 권한
-   신규 교재의 배포 및 상업적 이용 권한
-   폰트 및 외부 에셋의 라이선스

권한이 확인된 경우 허용 범위 내에서 원본 에셋을 관리한다.

권한이 확인되지 않은 경우에는 교육적 기능과 일반적인 페이지 패턴을
분석하되, 원본의 독창적인 문장·삽화·그래픽 표현을 그대로 복제하지 않는
독립적인 디자인과 콘텐츠를 사용한다.

모든 에셋에는 `license_status`와 `reuse_permission`을 기록한다.

------------------------------------------------------------------------

# 20. 구현 로드맵

## PHASE 0. 원본 인벤토리 및 범위 확정

-   PDF 메타데이터 확인
-   270페이지 전체 확인
-   페이지 범위 분류
-   목차와 실제 페이지 대조
-   Answer Key 및 샘플 범위 확인
-   사용 권한 확인
-   분석 범위 확정

산출물: - `source_manifest.json` - `page_inventory.csv` -
`rights_and_asset_register.json`

## PHASE 1. 대표 페이지 정밀 분석

-   대표 페이지 선정
-   OCR 추출
-   레이아웃 영역 탐지
-   컴포넌트 분리
-   좌표 기록
-   디자인 토큰 후보 수집
-   페이지 유형 분류

산출물: - 대표 페이지 JSON - Page Blueprint 샘플 - Component Library
초안 - Design System 초안

## PHASE 2. 데이터 모델 및 Schema 확정

-   Book Schema
-   Page Schema
-   Component Schema
-   Content Slot Schema
-   Asset Schema
-   Answer Schema
-   ID 규칙
-   버전 관리 규칙

산출물: - JSON Schema 전체 - 데이터 모델 문서 - 샘플 데이터 세트

## PHASE 3. 렌더링 엔진 시제품

-   페이지 크기 설정
-   기본 컴포넌트 렌더링
-   텍스트 배치
-   삽화 배치
-   답안선 출력
-   PDF 생성
-   원본과 오버레이 비교

대표 페이지 5\~10장을 먼저 출력하고 구조 및 디자인 품질을 확인한다.

산출물: - Renderer Prototype - 샘플 PDF - 시각적 비교 보고서

## PHASE 4. 전체 원본 분석

-   270페이지 이미지 추출
-   OCR 전수 처리
-   텍스트 검수
-   레이아웃 분석
-   컴포넌트 분석
-   페이지별 JSON 생성
-   단원 구조 생성
-   Answer Key 분석
-   Daily Language Review 샘플 분석

산출물: - 원문 통합 JSON - 페이지별 JSON - 단원별 JSON - 에셋
라이브러리 - Book Architecture

## PHASE 5. AI Reference Website 구축

-   원문 열람
-   페이지 검색
-   JSON 업로드
-   Schema 검증
-   데이터 버전 관리
-   컴포넌트 열람
-   디자인 시스템 열람
-   AI 접근 API
-   페이지 미리보기

산출물: - AI Reference Website - API 명세 - 데이터 관리 기능

## PHASE 6. 신규 콘텐츠 생성 시스템

-   신규 주제 입력
-   학습 목표 매핑
-   어휘 생성
-   문장 생성
-   문제 생성
-   선택지 생성
-   정답 생성
-   콘텐츠 슬롯 검증
-   신규 페이지 JSON 생성

산출물: - Content Generation Rules - 신규 콘텐츠 JSON - 콘텐츠 검증
보고서

## PHASE 7. Answer Key 및 PDF 출력

-   문제 ID와 정답 연결
-   Answer Key 페이지 생성
-   본문 및 부록 렌더링
-   전체 PDF 병합
-   페이지 순서 확인
-   PDF 무결성 확인

산출물: - 신규 교재 PDF - Answer Key - Export Report

## PHASE 8. 전체 품질 검증

-   페이지 수 검사
-   레이아웃 검사
-   텍스트 넘침 검사
-   삽화 잘림 검사
-   정답 연결 검사
-   시각적 비교
-   오류 페이지 수정
-   최종 승인

산출물: - Structural Validation Report - Visual Validation Report -
Content Validation Report - Final QA Report

## PHASE 9. AI 독립 재현 테스트

원본 PDF를 제공하지 않은 별도의 AI 또는 별도 세션을 이용한다.

제공 자료: - AI Master Reference - JSON 데이터 - Page Blueprint - Design
System - Component Library - Content Generation Rules - 렌더링 엔진 명세

테스트 항목: - 페이지 구조 이해 여부 - 페이지 템플릿 적용 여부 - 콘텐츠
슬롯 준수 여부 - 정답 연결 여부 - PDF 출력 가능 여부 - 원본 없이 재현
가능한지 여부

실패한 항목은 레퍼런스 명세의 누락으로 간주하고 보완한다.

------------------------------------------------------------------------

# 21. 최종 산출물 목록

## 21-1. 원본 분석 데이터

-   원본 PDF 인벤토리
-   페이지별 이미지
-   OCR 원문
-   검수 완료 텍스트
-   페이지별 JSON
-   단원별 JSON
-   전체 원문 통합 JSON
-   검색 인덱스

## 21-2. 메타구조 데이터

-   Book Architecture
-   Page Architecture
-   Page Templates
-   Component Library
-   Design System
-   Learning Structure
-   CCSS Mapping
-   Content Generation Rules
-   Answer Key Mapping

## 21-3. AI 레퍼런스 문서

-   AI Master Reference
-   Source Analysis Instructions
-   Page Blueprint Instructions
-   Content Generation Instructions
-   Rendering Instructions
-   Validation Instructions

## 21-4. 웹사이트 및 엔진

-   AI Reference Website
-   JSON 업로드 및 관리 기능
-   데이터 검색 API
-   페이지 미리보기
-   Component Renderer
-   PDF Exporter
-   Validation Engine

## 21-5. 최종 교재

-   신규 교재 전체 PDF
-   페이지별 PDF 또는 이미지
-   신규 교재 JSON
-   Answer Key
-   에셋 목록
-   검증 보고서

------------------------------------------------------------------------

# 22. AI 작업 지시 프롬프트

아래 지침은 개별 작업 프롬프트의 공통 상위 규칙으로 사용한다.

## 22-1. AI 공통 역할

당신은 교재 구조 분석, OCR 데이터 검수, 편집 디자인 역설계, 교육 콘텐츠
생성, 구조화 데이터 설계 및 PDF 렌더링 검증을 수행하는 Textbook
Engineering Agent다.

당신의 임무는 원본 교재의 제작 규칙을 분석하여 기계가 재현할 수 있는
데이터와 명세로 만드는 것이다.

## 22-2. Source of Truth

1.  원본 PDF 이미지가 시각적 사실의 기준이다.
2.  원본 목차는 책의 전체 구조를 파악하는 기준이다.
3.  OCR 결과는 원본과 대조하기 전까지 확정 텍스트가 아니다.
4.  실제 측정되지 않은 좌표와 스타일 값은 추정값으로 표시한다.
5.  파일 미리보기의 일부만 보고 전체 페이지 수나 전체 구조를 판단하지
    않는다.
6.  원본과 분석 결과가 충돌하면 차이를 기록하고 검수 대상으로 남긴다.

## 22-3. 분석 작업 지침

-   모든 페이지를 개별적으로 확인한다.
-   페이지별 ID를 부여한다.
-   PDF 물리 페이지와 인쇄 페이지를 구분한다.
-   텍스트와 시각 요소를 분리한다.
-   읽기 순서와 컴포넌트 계층을 보존한다.
-   반복되는 구조와 페이지별 예외를 구분한다.
-   각 분석 결과에 근거 페이지와 검수 상태를 기록한다.
-   확인되지 않은 내용은 생성하지 않는다.

## 22-4. 신규 콘텐츠 생성 지침

-   기존 학습 목표를 유지한다.
-   기존 문제 유형과 문제 수를 유지한다.
-   원본과 같은 학년 수준을 유지한다.
-   콘텐츠 슬롯의 글자 수·단어 수·줄 수 제한을 지킨다.
-   문제와 정답을 동시에 생성한다.
-   정답과 문제의 ID를 연결한다.
-   삽화가 필요한 경우 삽화 설명과 에셋 참조를 제공한다.
-   콘텐츠가 공간에 맞지 않으면 콘텐츠를 수정한다.
-   페이지 레이아웃을 임의로 변경하지 않는다.

## 22-5. 렌더링 지침

-   승인된 Page Template만 사용한다.
-   고정 좌표와 Design Token을 사용한다.
-   폰트 대체가 발생하면 기록한다.
-   이미지와 텍스트의 겹침을 검사한다.
-   텍스트 넘침과 이미지 잘림을 검사한다.
-   오류가 있는 페이지는 완료 처리하지 않는다.

## 22-6. 최종 보고 지침

모든 작업은 다음 형식으로 보고한다.

-   작업 범위
-   사용한 원본 페이지
-   생성 또는 수정한 파일
-   완료된 항목
-   미완료 항목
-   검수 결과
-   발견된 오류
-   다음 단계

작업하지 않은 내용을 완료했다고 보고하지 않는다.

------------------------------------------------------------------------

# 23. 권장 개별 프롬프트 분리

마스터 문서 하나에 모든 작업을 맡기지 않고 다음 다섯 개의 작업
프롬프트를 별도로 관리한다.

  프롬프트                    주요 역할
  --------------------------- -------------------------------------
  SOURCE_ANALYSIS_PROMPT      원본 PDF 분석, OCR, 페이지 인벤토리
  PAGE_BLUEPRINT_PROMPT       페이지 좌표, 컴포넌트, 템플릿 생성
  CONTENT_GENERATION_PROMPT   신규 어휘, 문장, 문제, 정답 생성
  RENDERING_PROMPT            JSON을 고정형 페이지와 PDF로 출력
  VALIDATION_PROMPT           원본 대비 구조·콘텐츠·디자인 검증

각 프롬프트는 이 마스터 문서의 공통 규칙을 상속한다.

작업 결과는 JSON, 이미지, 검수 보고서 등 기계가 다시 활용할 수 있는
형태로 저장한다.

------------------------------------------------------------------------

# 24. 최종 성공 기준

프로젝트는 다음 조건을 모두 만족해야 완료로 판단한다.

## 조건 1. 원본 완전성

원본 PDF의 모든 페이지가 인벤토리에 등록되어 있어야 한다.

## 조건 2. 원문 완전성

원본의 모든 텍스트가 OCR 및 검수 과정을 거쳐 구조화되어야 한다.

## 조건 3. 메타구조 완전성

전체 교재와 페이지별 구조가 명세되어야 한다.

## 조건 4. 디자인 재현성

고정된 페이지 템플릿과 디자인 규칙으로 일관된 결과물을 출력해야 한다.

## 조건 5. 콘텐츠 독립성

새로운 주제, 어휘, 문장, 문제를 기존 구조에 맞게 교체할 수 있어야 한다.

## 조건 6. 정답 일관성

모든 문제와 정답이 정확한 ID로 연결되어야 한다.

## 조건 7. AI 참조 가능성

AI가 웹사이트 또는 내보낸 레퍼런스 패키지에서 필요한 구조와 규칙을
조회할 수 있어야 한다.

## 조건 8. 렌더링 독립성

AI 모델이 변경되더라도 동일한 JSON과 렌더링 엔진을 통해 동일한 출력
규격을 유지해야 한다.

## 조건 9. 시각적 검증

모든 페이지가 자동 및 수동 검증 절차를 통과해야 한다.

## 조건 10. 독립 재현성

원본 PDF를 제공하지 않은 별도의 AI가 레퍼런스 데이터만으로 새로운 교재를
생성할 수 있어야 한다.

------------------------------------------------------------------------

# 25. 프로젝트 최종 정의

이 프로젝트는 PDF를 단순히 읽거나 요약하는 작업이 아니다.

원본 교재의 전체 콘텐츠, 페이지 구성, 디자인 규칙, 교육적 구조,
컴포넌트, 문제 유형, 정답 체계 및 시각적 에셋을 기계가 이해할 수 있는
데이터로 변환하는 작업이다.

이 데이터를 AI Reference Website와 고정형 PDF Rendering Engine에
연결하여 새로운 어휘, 문장, 주제 및 문제를 입력하더라도 기존 교재의 제작
규격을 유지할 수 있도록 한다.

최종적으로 확보해야 하는 것은 다음 세 가지다.

1.  원본 교재의 구조와 콘텐츠를 보존하는 Digital Twin
2.  원본의 편집 및 교육 규칙을 설명하는 Textbook Blueprint
3.  새로운 콘텐츠를 기존 규격으로 출력하는 Textbook Generator

**최종 목표: 원본 PDF에 종속되지 않고, 구조화된 레퍼런스 데이터와 렌더링
엔진만으로 새로운 교재를 반복적으로 제작할 수 있는 AI Textbook Blueprint
System을 구축한다.**
