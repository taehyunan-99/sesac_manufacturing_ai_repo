# DalyKit 분석 진행 현황

> 마지막 업데이트: 2026-04-25

## 현재 활성 kit

- kit: k1
- 원본 데이터: 용선품질_Si-S_예측.csv
- 현재 피처셋: 기본 피처 (도메인 정의)

## 피처 목록

| # | 피처명 | 타입 | 출처 |
|---|--------|------|------|
| 1 | 노정압력_상부(kPa) | numeric | raw |
| 2 | 노정압력_하부(kPa) | numeric | raw |
| 3 | 풍구온도(℃) | numeric | raw |
| 4 | 풍량(Nm3/min) | numeric | raw |
| 5 | 장입코크스비(kg/t-pig) | numeric | raw |
| 6 | 장입광석비(t/t-pig) | numeric | raw |
| 7 | 고로내부온도_중단(℃) | numeric | raw |
| 8 | 고로번호 | category | raw |

## Kit 이력

- k1 (2026-03-31): 초기 분석 — EDA → Clean → Stat → Feature → Model 단계 완료

## 통합 인사이트

- 풍구온도 ↑ → Si ↑ (강한 양의 상관, r=0.52)
- 슬래그염기도 ↑ → S ↓ (강한 음의 상관, r=-0.73)
- 시계열 구조: 15분 간격, Heat 단위로 묶임
