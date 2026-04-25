import os
import json
import platform
import pandas as pd
import numpy as np

# 경로 설정 (스크립트 위치: dalykit/kits/k1/clean/)
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(SCRIPT_DIR, '..', '..', '..', 'data', 'raw', '용선품질_Si-S_예측.csv')
CLEANED_DIR = os.path.join(SCRIPT_DIR, 'cleaned')
CODE_DIR = SCRIPT_DIR
os.makedirs(CLEANED_DIR, exist_ok=True)

# 데이터 로드
df = pd.read_csv(DATA_PATH)
df_clean = df.copy()  # 원본 보존

results = {
    'before': {
        'shape': list(df.shape),
        'missing': int(df.isnull().sum().sum()),
        'duplicates': int(df.duplicated().sum()),
        'memory_mb': round(df.memory_usage(deep=True).sum() / 1024 / 1024, 3)
    },
    'steps': [],
    'outlier_treatment': {},
    'feature_engineering': []
}

# %% 1. 타입 변환 — 측정일시 datetime 파싱
# 시계열 피처 생성을 위해 먼저 datetime으로 변환
df_clean['측정일시'] = pd.to_datetime(df_clean['측정일시'], format='%Y-%m-%d %H:%M')
results['steps'].append({
    'step': '측정일시 타입 변환',
    'before': 'object',
    'after': 'datetime64[ns]',
    'reason': '시계열 분석 및 시간 피처 생성을 위해 datetime으로 변환'
})

# %% 2. 고로번호 범주형 변환
# 고로번호는 1~4의 정수이지만 연속형 수치가 아닌 범주형 식별자
df_clean['고로번호'] = df_clean['고로번호'].astype('category')
results['steps'].append({
    'step': '고로번호 타입 변환',
    'before': 'int64',
    'after': 'category',
    'reason': '고로번호는 수치 크기가 아닌 설비 식별자 — 범주형이 적합'
})

# %% 3. 중복 확인 (EDA에서 0건 확인됨 → 재검증)
dup_count = df_clean.duplicated().sum()
results['steps'].append({
    'step': '중복 검사',
    'count': int(dup_count),
    'action': '처리 없음 (0건)',
    'reason': 'EDA에서 중복 0건 확인 — 재검증에서도 동일'
})

# %% 4. 결측값 확인 (EDA에서 0건 확인됨 → 재검증)
missing_total = df_clean.isnull().sum().sum()
results['steps'].append({
    'step': '결측값 검사',
    'count': int(missing_total),
    'action': '처리 없음 (0건)',
    'reason': 'EDA에서 결측값 0건 확인 — 재검증에서도 동일'
})

# %% 5. 이상치 처리 전략 — 탐지만, 제거 안 함
# IQR 기준으로 이상치를 탐지하여 기록 (도메인 판단은 사용자에게 위임)
def detect_outliers_iqr(series):
    Q1, Q3 = series.quantile(0.25), series.quantile(0.75)
    IQR = Q3 - Q1
    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR
    mask = (series < lower) | (series > upper)
    return {
        'lower_bound': round(lower, 4),
        'upper_bound': round(upper, 4),
        'n_outliers': int(mask.sum()),
        'pct': round(mask.sum() / len(series) * 100, 2),
        'min_val': round(series.min(), 4),
        'max_val': round(series.max(), 4)
    }

num_cols = df_clean.select_dtypes(include=np.number).columns.tolist()
outlier_info = {}
for col in num_cols:
    info = detect_outliers_iqr(df_clean[col])
    if info['n_outliers'] > 0:
        outlier_info[col] = info

results['outlier_treatment'] = {
    'policy': '이상치 탐지만 수행, 제거 안 함',
    'reason': '비율이 1% 이하로 낮고, 도메인 전문가 판단 없이 자동 제거 시 실제 공정 이상 신호를 손실할 위험이 있음',
    'detected': outlier_info
}

# 출선량 이상치 특이사항 기록 (EDA에서 하한값 70.9 t/h 의심)
results['outlier_treatment']['special_note'] = (
    '출선량(t/h) 최솟값 70.9: 출선 시작/종료 구간의 과도기 측정값 가능성. '
    '해당 시간대 데이터 제거보다는 Heat 시작/종료 구간 태깅(flag 컬럼) 후 모델링 시 가중치 조정 권장.'
)

# %% 6. 파생변수 생성 — 피처 엔지니어링

# 6-1. 노정압력 차이 (다중공선성 해소)
# 상부/하부 r=0.97 → 둘 다 입력하면 다중공선성 문제 발생
# 압력차 = 하부 - 상부 (노내 압력 저항의 대리 지표)
df_clean['노정압력차(kPa)'] = df_clean['노정압력_하부(kPa)'] - df_clean['노정압력_상부(kPa)']
results['feature_engineering'].append({
    'feature': '노정압력차(kPa)',
    'formula': '노정압력_하부(kPa) - 노정압력_상부(kPa)',
    'reason': '상부/하부 다중공선성(r=0.97) 해소. 압력차는 노내 통기 저항을 반영하는 물리적 의미 있는 지표.'
})

# 6-2. 시간 피처 생성
# 15분 간격 시계열 → 시간대(hour), 요일(dayofweek), 조업 교대(shift) 패턴 포착
df_clean['시간(hour)'] = df_clean['측정일시'].dt.hour
df_clean['요일'] = df_clean['측정일시'].dt.dayofweek  # 0=월요일, 6=일요일

# 조업 교대 구분: 주간(08-16), 야간(16-00), 심야(00-08)
def assign_shift(hour):
    if 8 <= hour < 16:
        return '주간'
    elif 16 <= hour < 24:
        return '야간'
    else:
        return '심야'

df_clean['교대(shift)'] = df_clean['시간(hour)'].apply(assign_shift).astype('category')
results['feature_engineering'].append({
    'feature': '시간(hour), 요일, 교대(shift)',
    'reason': '15분 간격 시계열에서 조업 시간대별 패턴 포착. 교대 근무 체계에 따라 조업 조건이 달라질 수 있음.'
})

# 6-3. 풍구온도 구간화 (비선형 관계 포착용)
# 풍구온도-Si 관계가 선형이 아닐 수 있으므로 구간 피처 추가
temp_labels = ['저온(1040-1110)', '중온(1110-1180)', '고온(1180-1251)']
df_clean['풍구온도_구간'] = pd.cut(
    df_clean['풍구온도(℃)'],
    bins=[1039, 1110, 1180, 1252],
    labels=temp_labels
).astype('category')
results['feature_engineering'].append({
    'feature': '풍구온도_구간',
    'formula': 'pd.cut(풍구온도, bins=[1039, 1110, 1180, 1252])',
    'reason': '풍구온도-Si 상관(r=+0.52)이 선형이 아닐 수 있음. 구간 피처로 비선형 관계를 트리 모델이 포착하기 쉽게 변환.'
})

# %% 7. 데이터 누수 컬럼 표시 (제거는 모델링 단계에서)
# 아래 컬럼은 타깃과 동시에 측정되는 출력 변수 → 모델 피처로 사용 금지
# 데이터 자체는 보존하고, 메타데이터로 기록
leakage_cols = ['용선온도(℃)', '슬래그염기도(CaO-SiO2)', '출선량(t/h)']
results['leakage_columns'] = {
    'columns': leakage_cols,
    'note': '동시 측정 출력 변수 — 데이터는 보존하되 모델 피처에서 반드시 제외 (데이터 누수 방지)',
    'action': '데이터에서 제거하지 않음. 모델링 단계에서 feature_cols 정의 시 제외할 것.'
}

# %% 8. 전처리 후 요약
results['after'] = {
    'shape': list(df_clean.shape),
    'missing': int(df_clean.isnull().sum().sum()),
    'new_features': ['노정압력차(kPa)', '시간(hour)', '요일', '교대(shift)', '풍구온도_구간'],
    'dtypes_changed': ['측정일시 → datetime64', '고로번호 → category', '교대(shift) → category', '풍구온도_구간 → category'],
    'memory_mb': round(df_clean.memory_usage(deep=True).sum() / 1024 / 1024, 3)
}

results['column_list'] = list(df_clean.columns)
results['dtypes'] = df_clean.dtypes.astype(str).to_dict()

# 피처 그룹 정의 (모델링에서 참조할 수 있도록 기록)
results['feature_groups'] = {
    'targets': ['Si 실측(%)', 'S 실측(%)'],
    'leakage': leakage_cols,
    'time_index': ['측정일시', 'Heat_No'],
    'categorical': ['고로번호', '교대(shift)', '풍구온도_구간'],
    'numerical_original': [
        '노정압력_상부(kPa)', '노정압력_하부(kPa)',
        '풍구온도(℃)', '풍량(Nm3/min)',
        '장입코크스비(kg/t-pig)', '장입광석비(t/t-pig)',
        '고로내부온도_중단(℃)'
    ],
    'numerical_derived': ['노정압력차(kPa)', '시간(hour)', '요일'],
    'recommended_features': [
        '풍구온도(℃)', '풍량(Nm3/min)',
        '장입코크스비(kg/t-pig)', '장입광석비(t/t-pig)',
        '고로내부온도_중단(℃)', '노정압력차(kPa)',
        '고로번호', '시간(hour)', '교대(shift)', '풍구온도_구간'
    ],
    'note': '노정압력_상부/하부는 다중공선성(r=0.97)으로 제외, 노정압력차로 대체'
}

# %% 저장
output_filename = '용선품질_Si-S_예측_cleaned.csv'
output_path = os.path.join(CLEANED_DIR, output_filename)
df_clean.to_csv(output_path, index=False, encoding='utf-8-sig')
results['output_path'] = output_path

with open(os.path.join(CODE_DIR, 'clean_results.json'), 'w', encoding='utf-8') as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print(f"전처리 완료: {df.shape} → {df_clean.shape}")
print(f"신규 피처: {results['after']['new_features']}")
print(f"데이터 저장: {output_path}")
print(f"결과 저장: {CODE_DIR}/clean_results.json")
