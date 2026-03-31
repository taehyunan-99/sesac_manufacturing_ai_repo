# 슬라이드 설계서 — 고로 용선 품질 예측 프로젝트

> 이 파일은 `presentation.html` 생성·수정 시 유일한 기준 문서입니다.
> Claude에게 슬라이드 수정을 요청할 때 이 파일을 먼저 참고하세요.

---

## 참고 보고서 목록

| 파일 | 역할 |
|------|------|
| `guide.md` | 과제 요구사항 — 필수 포함 항목, 평가 기준 |
| `project_report.md` | 프로젝트 개요, 문제 정의 (원문 텍스트) |
| `project.ipynb` | 실제 분석 코드 및 결과값 |

---

## 이미지 목록 (`img/` 폴더)

| 파일명 | 사용 슬라이드 | 내용 |
|--------|--------------|------|
| `실제vs예측.png` | S11 성능 평가 | 실제값 vs 예측값 산점도 |
| `피처중요도.png` | S12 SHAP Si | 피처 중요도 바 차트 |
| `XAI_si_summary.png` | S12 SHAP Si | SHAP Summary Plot (Si 모델) |
| `XAI_s_summary.png` | S13 SHAP S | SHAP Summary Plot (S 모델) |
| `XAI_si_force.png` | (선택) | SHAP Force Plot (Si) |
| `XAI_s_force.png` | (선택) | SHAP Force Plot (S) |

---

## 디자인 시스템

### 색상 변수 (CSS `:root`)
```css
--bg:          #0f0f1a   /* 배경 (가장 어두움) */
--bg2:         #1a1a2e   /* 슬라이드 기본 배경 */
--bg3:         #16213e   /* 카드·표 배경 */
--amber:       #f59e0b   /* 포인트 색 (제목, 강조) */
--amber-light: #fcd34d   /* amber 밝은 버전 */
--blue:        #38bdf8   /* 보조 포인트 */
--blue-dim:    #0ea5e9   /* 왼쪽 사이드바 그라디언트 끝 */
--text:        #f1f5f9   /* 기본 텍스트 */
--text-dim:    #94a3b8   /* 보조 텍스트 */
--border:      #334155   /* 테두리 */
--success:     #34d399   /* 성공/채택 */
--danger:      #f87171   /* 오류/기각/경고 */
--warn:        #fb923c   /* 주의 */
```

### 슬라이드 기본 구조
```html
<div class="slide" id="sN">
  <div class="slide-inner">
    <div class="slide-title">제목</div>
    <div class="slide-subtitle">부제 — 설명</div>
    <div class="slide-body">
      <!-- 내용 -->
    </div>
  </div>
</div>
```
- 슬라이드 비율: 16:9 (`aspect-ratio: 16/9`, max-width 1280px)
- 왼쪽 컬러 사이드바: `::before` pseudo (amber→blue 그라디언트, 6px)
- 내부 패딩: `36px 64px 36px 70px`

### 컴포넌트 패턴

**그리드 레이아웃**
```html
<div class="grid-2">  <!-- 2열 -->
<div class="grid-3">  <!-- 3열 -->
<div class="grid-4">  <!-- 4열 -->
```

**카드**
```html
<div class="card">
  <div class="card-title">라벨</div>
  <div class="card-value amber">값</div>  <!-- amber/blue/green/red -->
</div>
```

**콜아웃 (callout)**
```html
<div class="callout">기본 (amber)</div>
<div class="callout blue">파란 강조</div>
<div class="callout red">빨간 경고</div>
<div class="callout green">초록 성공</div>
```

**배지 (badge)**
```html
<span class="badge badge-amber">텍스트</span>
<span class="badge badge-blue">텍스트</span>
<span class="badge badge-green">✅ 채택</span>
<span class="badge badge-red">❌ 기각</span>
```

**플로우 다이어그램**
```html
<div class="flow">
  <div class="flow-box amber">박스 A</div>
  <div class="flow-arrow">→</div>
  <div class="flow-box blue">박스 B</div>
</div>
```

**이미지 박스**
```html
<div class="img-box">
  <img src="img/파일명.png" alt="설명">
</div>
```

**불릿 리스트**
```html
<div class="bullet-list">
  <div class="bullet-item">
    <div class="bullet-dot"></div>  <!-- 또는 .bullet-dot.blue -->
    <div>내용</div>
  </div>
</div>
```

**텍스트 강조**
- `<em>텍스트</em>` → amber-light 색, 볼드 (font-style 없음)
- `<strong>텍스트</strong>` → 흰색 볼드

---

## 슬라이드 목록 (18장)

### S01 — 표지
- **제목:** 고로 공정 데이터 기반 용선 품질 예측
- **부제:** Si(규소) / S(황) 함량 예측 모델 개발 및 품질 향상을 위한 필요 데이터 제안
- **메타:** 날짜 2026.03.31 / 모델 LightGBM Regressor / 데이터 고로 공정 센서 데이터 (30일)
- **태그:** 제조 AI 실습 프로젝트
- **특수 스타일:** `#s1` — linear-gradient 배경, `::after` 우상단 원형 글로우

### S02 — 목차
- **8개 섹션 (2×4 그리드):**
  1. 문제 정의 — 왜 Si/S 예측인가, 산업적 가치
  2. 데이터 분석 (EDA) — 데이터 구조, 분포, 상관관계
  3. 가설 검증 — 10개 가설 통계 검정 결과
  4. 피처 엔지니어링 — 파생변수 생성, 누수 제거
  5. 데이터 누수 & 모델링 — 누수 변수 제거, 모델 비교, 성능 평가
  6. 모델 해석 (XAI) — SHAP 분석, 핵심 변수 도출
  7. 한계 & 필요 데이터 — 성능 한계 원인, 추가 센서 제안
  8. 미래 시나리오 & 결론 — 데이터 확보 후 적용 방향

### S03 — 문제 정의
- **부제:** 왜 Si/S 예측인가 — 산업적 가치
- **레이아웃:** grid-2
- **왼쪽:** 빨간 callout "현재의 문제" + 불릿 3개
  - Si/S 실시간 측정 불가 → 출선 후 분석 확인, 사후 대응만 가능
  - 다수 변수 복합 상호작용 → 단일 변수로 제어 불가
  - Si: 열적 상태 / S: 불순물 규격
- **오른쪽:** 초록 callout "해결 목표" + grid-2 카드 4개
  - 기대효과①: 품질 이상 사전 감지 → 불량 감소
  - 기대효과②: 공정 변수 최적화 → 생산성 향상
  - 기대효과③: 데이터 기반 의사결정 → 경험 의존 탈피
  - 기대효과④: 핵심 영향 변수 도출 → 제어 우선순위 확보

### S04 — 데이터 개요
- **부제:** 고로 공정 센서 데이터 — 구조 및 품질 진단
- **상단:** grid-4 카드 (측정기간 30일 / 데이터크기 2,880행×15열 / 측정주기 15분 / 고로수 4기)
- **하단 grid-2:**
  - 왼쪽: 변수 유형 표 (타깃/제어가능/상태지표/누수주의/식별자)
  - 오른쪽: 초록 callout "데이터 품질" + amber callout "타깃 분포"

**변수 표 내용:**
| 변수 유형 | 변수명 | 비고 |
|-----------|--------|------|
| 타깃 (badge-amber) | Si 실측, S 실측 | 예측 대상 |
| 제어 가능 (badge-blue) | 풍구온도, 풍량, 장입코크스비, 장입광석비 | 직접 제어 |
| 상태 지표 | 노정압력_상부/하부, 고로내부온도_중단 | 결과값 |
| 누수 주의 (badge-red) | 용선온도, 슬래그염기도, 출선량 | 동시 측정 출력 |
| 식별자 | 고로번호, 측정일시, Heat_No | 메타데이터 |

### S05 — EDA 핵심 발견
- **부제:** 분포·상관관계 분석 — 주요 인사이트
- **레이아웃:** grid-2
- **왼쪽:** callout 3개 (amber/blue/red)
  - 핵심 상관관계: 풍구온도↔Si r=+0.52 / 슬래그염기도↔S r=-0.73 (누수)
  - 고로별 차이 없음: 4개 고로 Si/S 평균 동일 수준
  - 데이터 누수 경고: 슬래그염기도·용선온도·출선량 동시 측정
- **오른쪽:** CSS 인라인 바 차트 (상관계수 시각화, 외부 이미지 불필요)
  ```
  풍구온도 ↔ Si    [████████░░] +0.52
  장입코크스비 ↔ Si [█████░░░░░] +0.31
  용선온도_lag ↔ Si [██████░░░░] +0.38
  슬래그염기도 ↔ S  [████████░░] -0.73 ⚠️누수
  출선량 ↔ S       [███░░░░░░░] -0.21 ⚠️누수
  노정압력차 ↔ Si  [████░░░░░░] -0.25
  ```

> **주의:** `../harnessda/figures/heatmap_corr.png` 경로는 존재하지 않으므로 사용 금지. CSS 바 차트로 대체.

### S06 — 가설 검증 결과
- **부제:** 10개 통계 가설 검정 — TimeSeriesSplit 기반
- **레이아웃:** 핵심 3개 카드(상단) + 요약 표(하단)
- **핵심 가설 3개 카드:**
  - H1 ✅ 채택: 풍구온도↑→Si↑ (Pearson r²=0.270)
  - H2 ⚠️ 누수: 슬래그염기도↑→S↓ (r²=0.529, 누수 변수)
  - H10 ✅ 채택: 풍구온도 구간별 Si 차이 (η²=0.171)
- **나머지 요약 표:** H3~H9 일괄 기각 (p>0.05, η²<0.003)
  - H3~H4: 고로번호별 Si/S 차이 없음
  - H5: 풍구온도↔S 무상관
  - H6~H9: 교대·요일별 Si/S 차이 없음
- **하단 callout:** 유의미한 예측 변수는 풍구온도(Si)만 확인. 교대·요일 변수는 제외.

### S07 — 피처 엔지니어링
- **부제:** 파생변수 생성 및 피처 선택 근거
- **레이아웃:** grid-2
- **왼쪽:** 생성된 파생변수 표
  | 파생변수 | 생성 방법 | 이유 |
  |----------|-----------|------|
  | 노정압력차 | 상부-하부 | 다중공선성 해소 (r=0.97) |
  | 용선온도_lag1 | 15분 전 값 | Si 선행 지표 (열적 관성) |
  | 용선온도_lag24 | 6시간 전 값 | 장기 열 수준 추세 |
  | 슬래그염기도_lag1 | 15분 전 값 | S 모델 선행 탈황 지표 |
  | 슬래그염기도_lag24 | 6시간 전 값 | S 모델 장기 염기도 추세 |
- **오른쪽:** 제외 피처 표 + callout (최종 피처 수: Si 9개 / S 9개)
  | 제외 변수 | 사유 |
  |-----------|------|
  | 용선온도, 슬래그염기도, 출선량 | 데이터 누수 — 타깃과 동시 출력 |
  | 노정압력_상부/하부 | 다중공선성 r=0.97 → 압력차로 대체 |
  | 교대(shift), 요일 | 통계 비유의 (p>0.05) |
  | 풍구온도_구간 | 수치 원본으로 충분 |

### S08 — 데이터 누수 (Data Leakage)
- **부제:** 출선 시점 동시 측정 변수 — 모델 제외 근거
- **레이아웃:** grid-2
- **왼쪽:** callout (amber) 공정 구조 설명 + callout (blue) lag 피처 대체 설명
- **오른쪽:** 누수 변수 3종 표 + callout (red) 경고
  | 변수 | 타깃 상관 | 제외 근거 |
  |------|-----------|-----------|
  | 슬래그염기도 | S와 r=-0.73 | 출선 시 슬래그·용선 동시 채취 |
  | 용선온도 | Si와 상관 있음 | 용선 채취 시 온도계로 동시 측정 |
  | 출선량 | 간접 연관 | 출선 완료 후 집계 |
- **빨간 callout:** 누수 포함 시 Train R²=0.93 → 제거 후 Si Test R²=0.145

### S09 — 머신러닝 모델 비교
- **부제:** 4가지 모델 특성 비교 — 시계열 회귀 관점
- **내용:** 모델 비교 표 (id: `model-compare-table`)
  | 모델 | 장점 | 단점 | 시계열 적합성 | 과적합 위험 | 채택 |
  |------|------|------|--------------|------------|------|
  | Linear Regression | 해석 용이, 빠름 | 비선형 패턴 포착 불가 | 낮음 (red) | 낮음 | — |
  | Decision Tree | 직관적 규칙 추출 | 과적합 취약 | 낮음 (red) | 높음 | — |
  | Random Forest | 앙상블 안정성 | 속도 느림, 메모리 | 보통 (amber) | 중간 | — |
  | **LightGBM** | 고속·정규화·시계열 적합 | 해석 복잡 (→ SHAP 보완) | 높음 (green) | 낮음 | ✅ 채택 (green) |
- **하단 callout:** LightGBM 채택 근거 — TimeSeriesSplit + 정규화 + SHAP 보완

### S10 — 최적 모델 선정 — LightGBM
- **부제:** 과적합 방지 하이퍼파라미터 설정
- **레이아웃:** grid-2
- **왼쪽:** 파라미터 표 + 빨간 callout (초기 과적합: Train R²=0.93 → Test R²=0.04)
  | 파라미터 | 값 | 역할 |
  |----------|----|------|
  | n_estimators | 300 | 트리 개수 |
  | learning_rate | 0.05 | 학습률 — 완만한 수렴 |
  | max_depth | 4 | 트리 깊이 제한 |
  | num_leaves | 15 | 리프 노드 수 |
  | min_child_samples | 30/5 | 리프 최소 샘플 (15분/Heat) |
  | reg_alpha / reg_lambda | 0.1/0.1 | L1/L2 정규화 |
- **오른쪽:** TimeSeriesSplit 교차검증 흐름도 (flow 컴포넌트 세로 방향)
  - amber 박스: 시간 순서 보존 TimeSeriesSplit (5-fold)
  - Fold 1~3 박스
  - blue 박스: 미래 데이터로만 검증, 데이터 누수 없음

### S11 — 성능 평가
- **부제:** 15분 간격 모델 — MAE / RMSE / R²
- **레이아웃:** grid-2
- **왼쪽:** 성능 지표 표 + 카드 2개 + 빨간 callout
  | 지표 | Si Train | Si Test | S Train | S Test |
  |------|----------|---------|---------|--------|
  | MAE | 0.0262 | 0.0329 | 0.0034 | 0.0036 |
  | RMSE | 0.0330 | 0.0411 | 0.0042 | 0.0045 |
  | R² | 0.5176 | **0.1454** (amber) | 0.0547 | **-0.0106** (red) |
  - 카드: Si Test R²=0.145 (amber) / S Test R²=-0.011 (red)
  - 빨간 callout: ROC/Confusion Matrix는 분류 전용 → 실제값 vs 예측값으로 대체
- **오른쪽:** `img/실제vs예측.png`

### S12 — 모델 해석 — Si 예측 (SHAP XAI)
- **부제:** 가장 중요한 변수와 현장 제어 가능성
- **레이아웃:** grid-2
- **왼쪽:** `img/XAI_si_summary.png` + 하단 `img/피처중요도.png` (2장 세로 배치 또는 탭)
- **오른쪽:** callout (amber) 핵심 발견 + 변수별 표 + callout (blue) 현장 적용
  - 핵심: 풍구온도가 Si 예측의 핵심 변수, SHAP 음수 기여 압도
  - 통계 H1 (r=+0.52) 결과와 일치
  | 변수 | SHAP 방향 | 현장 제어 |
  |------|-----------|----------|
  | 풍구온도 | 높을수록 Si↓ | ✅ 직접 제어 (green) |
  | 용선온도_lag1 | 높을수록 Si↑ | — 선행 지표 (amber) |
  | 장입코크스비 | 높을수록 Si↑ | ✅ 직접 제어 (green) |
  | 고로내부온도_중단 | 혼합 | ❌ 결과값 (red) |

### S13 — 모델 해석 — S 예측 (SHAP XAI)
- **부제:** 유효 신호 부재 — 왜 S 예측이 실패했는가
- **레이아웃:** grid-2
- **왼쪽:** `img/XAI_s_summary.png`
- **오른쪽:** callout (red) S 예측 실패 원인 + 표 + callout (amber) 결론
  - 슬래그염기도 (r=-0.73) 핵심이나 누수로 제외, 남은 변수로 R²≈0
  | 변수 | 상태 | 비고 |
  |------|------|------|
  | 슬래그염기도 | 제외됨 (red) | 타깃과 동시 출력 |
  | 슬래그염기도_lag | 사용 (amber) | lag만으로 설명력 부족 |
  | 원료별 유황 분석치 | 데이터 없음 (red) | S 예측의 직접 선행 변수 |

### S14 — 성능 한계 원인 분석
- **부제:** 왜 R²가 낮은가 — 4가지 근본 원인
- **레이아웃:** grid-2 카드 4개
  - 원인① (danger): 핵심 변수 누수 제거 — 슬래그염기도·용선온도 동시 측정 제외
  - 원인② (warn): 고로 내부 블랙박스 — Si/S는 수백 가지 화학반응의 최종 출력
  - 원인③ (blue): 시간 해상도 불일치 — Si/S는 Heat 단위 결정값, 15분 반복 측정
  - 원인④ (text-dim): 단기 데이터 — 30일로 계절성·연간 변동 미반영

### S15 — 기업 제안 — 필요 추가 데이터
- **부제:** 예측 모델 구현을 위해 수집이 필요한 센서 데이터
- **레이아웃:** grid-2
- **왼쪽 (amber 제목):** Si 예측력 향상 — 열 수준 파악
  | 필요 데이터 | 근거 |
  |------------|------|
  | 노체 온전도 (다중 지점) | Heat Pattern 파악 — 현재 중단부 1개만 |
  | 송풍 습도 (Blast Humidity) | 노내 냉각 효과 → Si 생성 억제 |
  | 미분탄 취입량 (PCI) | 코크스 외 핵심 열원 |
  | 가스 이용률 (CO/CO₂) | 환원 반응 활성도 직접 지표 |
- **오른쪽 (blue 제목):** S 예측력 향상 — 탈황 반응 상태 파악
  | 필요 데이터 | 근거 |
  |------------|------|
  | 원료별 유황 분석치 | 투입 황 총량 = S 출력의 직접 선행 변수 |
  | 슬래그 점도·유동성 | 끈적할수록 탈황 이동 방해 → S 증가 |
  | 장입물 하강 속도 | 빠를수록 탈황 반응 시간 부족 |
  | 출선 간격 | Heat 간 시간 → 탈황 반응 완결 시간 |

### S16 — 미래 적용 시나리오
- **부제:** 추가 데이터 확보 후 구축 가능한 시스템
- **상단:** 가로 흐름도 (flow 컴포넌트)
  - amber 박스: 추가 센서 데이터 (노체온전도·PCI·가스이용률·원료유황)
  - → 피처 엔지니어링 (Heat 단위 집계, 이전 Heat lag 설계)
  - → LightGBM (Si 모델, S 모델 분리)
  - → 출력 (다음 출선 예상 Si/S)
  - → amber 박스: 조업자 알림 (이상 예측 시 변수 조정 안내)
- **하단 표:**
  | 항목 | 현재 | 추가 데이터 확보 후 |
  |------|------|-------------------|
  | Si 예측 R² | 0.15 (warn) | 0.6 이상 기대 |
  | S 예측 R² | ≈0 (danger) | 예측 가능성 확보 |
  | 활용 방식 | 탐색적 분석 한정 | 실시간 조업 보조 도구 |
  | 데이터 요건 | 30일 | 최소 1년 이상 |

### S17 — 결론
- **부제:** 본 프로젝트의 핵심 메시지
- **레이아웃:** 세로 중앙 정렬, 3개 callout (max-width 860px)
  - amber callout (1.05rem): 데이터 분석 결론 — 풍구온도↔Si 방향성 관계 확인 (r=+0.52, SHAP 일치)
  - red callout (1.1rem, 두꺼운 테두리): 핵심 결론 — 현재 변수만으로 정밀 예측 불가, 고로 내부 상태 데이터 추가 필요
  - blue callout (1.05rem): 다음 단계 — 노체 온전도·PCI·원료 유황 수집 → Si R²≥0.6, S 예측 가능

### S18 — Q&A
- **레이아웃:** 중앙 정렬
- **내용:** "Questions & Answers" 태그 + "Q & A" 대형 텍스트 + 구분선 + "궁금하신 점을 질문해 주세요."
- **특수 스타일:** slide-inner justify-content/align-items center

---

## ID 규칙

| 슬라이드 | 올바른 ID |
|---------|----------|
| S01 표지 | `s1` |
| S02 목차 | `s2` |
| S03 문제정의 | `s3` |
| S04 데이터개요 | `s4` |
| S05 EDA | `s5` |
| S06 가설검증 | `s6` |
| S07 피처엔지니어링 | `s7` |
| S08 데이터누수 | `s8` |
| S09 모델비교 | `s9` |
| S10 모델설정 | `s10` |
| S11 성능평가 | `s11` |
| S12 SHAP Si | `s12` |
| S13 SHAP S | `s13` |
| S14 한계분석 | `s14` |
| S15 필요데이터 | `s15` |
| S16 미래시나리오 | `s16` |
| S17 결론 | `s17` |
| S18 Q&A | `s18` |

> **버그 기록:** 원본 HTML에서 S09(모델비교)의 id가 `s8`, S10의 id가 `s9`, S11의 id가 `s10`으로 잘못 작성되어 있었음. 수정 필수.

---

## 파일 분리 구조

```
code/
├── presentation.html   슬라이드 HTML만 (~450줄)
├── style.css           모든 CSS (~410줄)
├── app.js              네비게이션·PDF·키보드 JS (~80줄)
├── slides.md           이 파일 — 슬라이드 설계서
├── project_report.md   프로젝트 보고서 원문
├── guide.md            과제 요구사항
├── project.ipynb       분석 코드
└── img/
    ├── 실제vs예측.png
    ├── 피처중요도.png
    ├── XAI_si_summary.png
    ├── XAI_s_summary.png
    ├── XAI_si_force.png
    └── XAI_s_force.png
```

---

## HTML 뼈대 (presentation.html)

```html
<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>고로 용선 품질 예측 — Si/S 예측 모델링</title>
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300;400;500;700;900&display=swap" rel="stylesheet">
  <script src="https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js"></script>
  <link rel="stylesheet" href="style.css">
</head>
<body>
<div id="deck">
  <!-- 슬라이드 S01~S18 -->
</div>
<div id="nav">
  <button class="nav-btn" id="btn-prev">← 이전</button>
  <span id="page-info">1 / 18</span>
  <button class="nav-btn" id="btn-next">다음 →</button>
  <button class="nav-btn" id="btn-pdf">PDF 저장</button>
</div>
<script src="app.js"></script>
</body>
</html>
```
