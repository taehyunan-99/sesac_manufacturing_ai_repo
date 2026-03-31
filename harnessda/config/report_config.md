# Report Configuration

## 보고서 설정

### 기본 정보
- **프로젝트명**: 고로 용선 품질 예측 및 공정 최적화
- **데이터 경로**: `data/01_공정최적화_생산성향상.xlsx`
- **분석 기간**: 2024-01-01 ~ 2024-01-30

### 포함할 섹션
- [ ] 데이터 개요 (shape, dtypes, 결측치)
- [ ] 변수 분포 (히스토그램, 박스플롯)
- [ ] 상관관계 분석 (히트맵)
- [ ] 가설 검정 결과
- [ ] 피처 엔지니어링 내역
- [ ] 모델 성능 비교표
- [ ] Feature Importance / SHAP
- [ ] 결론 및 공정 개선 제언

### 시각화 설정
- **스타일**: seaborn-v0_8-whitegrid
- **색상 팔레트**: Blues / RdYlGn
- **저장 경로**: `harnessda/figures/`
- **포맷**: PNG (dpi=150)

### 평가 지표
- MAE, RMSE, R² Score
