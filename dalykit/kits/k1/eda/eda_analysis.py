import os
import json
import platform
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# 폰트 설정
if platform.system() == 'Darwin':
    plt.rcParams['font.family'] = 'AppleGothic'
else:
    plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

# 경로 설정 (스크립트 위치: dalykit/kits/k1/eda/)
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(SCRIPT_DIR, '..', '..', '..', 'data', 'raw', '용선품질_Si-S_예측.csv')
FIGURES_DIR = os.path.join(SCRIPT_DIR, 'figures')
CODE_DIR = SCRIPT_DIR
os.makedirs(FIGURES_DIR, exist_ok=True)

# 데이터 로드
df = pd.read_csv(DATA_PATH)
df['측정일시'] = pd.to_datetime(df['측정일시'], format='%Y-%m-%d %H:%M')

results = {}

# %% 1. 기본 정보
results['shape'] = list(df.shape)
results['columns'] = list(df.columns)
results['dtypes'] = df.dtypes.astype(str).to_dict()
results['date_range'] = {
    'start': str(df['측정일시'].min()),
    'end': str(df['측정일시'].max())
}
results['heat_count'] = int(df['Heat_No'].nunique())
results['furnace_count'] = int(df['고로번호'].nunique())
results['furnace_ids'] = sorted(df['고로번호'].unique().tolist())

# %% 2. 결측값 분석
missing = df.isnull().sum()
results['missing'] = {
    col: {'count': int(missing[col]), 'pct': round(missing[col] / len(df) * 100, 2)}
    for col in df.columns if missing[col] > 0
}
results['duplicates'] = int(df.duplicated().sum())

# %% 3. 기술통계 (수치형)
num_cols = df.select_dtypes(include=np.number).columns.tolist()
desc = df[num_cols].describe().round(4)
results['describe'] = desc.to_dict()

# %% 4. 이상치 분석 (IQR)
outlier_info = {}
for col in num_cols:
    Q1 = df[col].quantile(0.25)
    Q3 = df[col].quantile(0.75)
    IQR = Q3 - Q1
    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR
    n_outlier = int(((df[col] < lower) | (df[col] > upper)).sum())
    outlier_info[col] = {
        'lower_bound': round(lower, 4),
        'upper_bound': round(upper, 4),
        'n_outliers': n_outlier,
        'pct': round(n_outlier / len(df) * 100, 2)
    }
results['outliers'] = outlier_info

# %% 5. 고로별 통계
furnace_stats = {}
for col in ['Si 실측(%)', 'S 실측(%)']:
    furnace_stats[col] = df.groupby('고로번호')[col].agg(['mean', 'std', 'min', 'max']).round(4).to_dict()
results['furnace_stats'] = furnace_stats

# %% 6. 상관관계 분석
TARGET_COLS = ['Si 실측(%)', 'S 실측(%)']
feature_cols = [c for c in num_cols if c not in TARGET_COLS + ['용선온도(℃)', '출선량(t/h)', '슬래그염기도(CaO-SiO2)']]

# 전체 수치형 상관관계
corr_all = df[num_cols].corr().round(4)
results['correlation_all'] = corr_all.to_dict()

# 피처 → 타깃 상관관계
corr_target = {}
for target in TARGET_COLS:
    corr_target[target] = df[feature_cols + [target]].corr()[target].drop(target).round(4).to_dict()
results['correlation_target'] = corr_target

# %% 7. 시계열 패턴 (월별 Si, S 통계)
df['날짜'] = df['측정일시'].dt.date
daily = df.groupby('날짜')[TARGET_COLS].mean().round(4)
results['daily_mean'] = {
    'Si': {str(k): v for k, v in daily['Si 실측(%)'].to_dict().items()},
    'S': {str(k): v for k, v in daily['S 실측(%)'].to_dict().items()}
}

# %% 8. 시각화 저장

def save_fig(filename):
    """figures/ 폴더에 저장하고 경로 반환"""
    path = os.path.join(FIGURES_DIR, filename)
    plt.savefig(path, dpi=150, bbox_inches='tight')
    plt.close()
    return path

# Si 분포
fig, ax = plt.subplots(figsize=(8, 5))
sns.histplot(df['Si 실측(%)'], kde=True, ax=ax, color='steelblue')
ax.axvline(df['Si 실측(%)'].mean(), color='red', linestyle='--', label=f"평균: {df['Si 실측(%)'].mean():.3f}")
ax.set_title('Si 실측(%) 분포', fontweight='bold')
ax.legend()
save_fig('dist_Si.png')

# S 분포
fig, ax = plt.subplots(figsize=(8, 5))
sns.histplot(df['S 실측(%)'], kde=True, ax=ax, color='coral')
ax.axvline(df['S 실측(%)'].mean(), color='red', linestyle='--', label=f"평균: {df['S 실측(%)'].mean():.4f}")
ax.set_title('S 실측(%) 분포', fontweight='bold')
ax.legend()
save_fig('dist_S.png')

# 상관관계 히트맵 (좌하단 삼각형만 표시)
fig, ax = plt.subplots(figsize=(13, 10))
mask = np.triu(np.ones_like(corr_all, dtype=bool))
sns.heatmap(corr_all, mask=mask, annot=True, fmt='.2f', cmap='RdYlBu_r', center=0,
            linewidths=0.5, ax=ax, annot_kws={'size': 9})
ax.set_title('전체 변수 상관관계 히트맵', fontweight='bold', fontsize=13)
plt.tight_layout()
save_fig('heatmap_corr.png')

# 고로별 Si 박스플롯
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
for ax, col, color in zip(axes, ['Si 실측(%)', 'S 실측(%)'], ['steelblue', 'coral']):
    sns.boxplot(data=df, x='고로번호', y=col, hue='고로번호', ax=ax, palette='Blues', legend=False)
    ax.set_title(f'고로별 {col} 분포', fontweight='bold')
plt.tight_layout()
save_fig('boxplot_furnace_Si_S.png')

# 풍구온도 vs Si 산점도
fig, ax = plt.subplots(figsize=(8, 5))
scatter = ax.scatter(df['풍구온도(℃)'], df['Si 실측(%)'],
                     c=df['고로번호'], cmap='tab10', alpha=0.4, s=10)
ax.set_xlabel('풍구온도(℃)')
ax.set_ylabel('Si 실측(%)')
ax.set_title('풍구온도 vs Si 실측 (고로별 색상)', fontweight='bold')
plt.colorbar(scatter, ax=ax, label='고로번호')
save_fig('scatter_풍구온도_Si.png')

# Si, S 일별 추이
fig, axes = plt.subplots(2, 1, figsize=(14, 7), sharex=True)
daily_df = df.groupby('날짜')[TARGET_COLS].mean()
axes[0].plot(daily_df.index, daily_df['Si 실측(%)'], color='steelblue', marker='o', ms=3)
axes[0].set_ylabel('Si 실측(%)')
axes[0].set_title('일별 Si/S 평균 추이', fontweight='bold')
axes[0].grid(alpha=0.3)
axes[1].plot(daily_df.index, daily_df['S 실측(%)'], color='coral', marker='o', ms=3)
axes[1].set_ylabel('S 실측(%)')
axes[1].set_xlabel('날짜')
axes[1].grid(alpha=0.3)
plt.xticks(rotation=45)
plt.tight_layout()
save_fig('timeseries_Si_S.png')

# %% 결과 저장
# date 타입을 문자열로 변환
def convert(obj):
    if hasattr(obj, 'isoformat'):
        return obj.isoformat()
    raise TypeError

with open(os.path.join(CODE_DIR, 'eda_results.json'), 'w', encoding='utf-8') as f:
    json.dump(results, f, ensure_ascii=False, indent=2, default=convert)

print(f"EDA 완료: {df.shape[0]}행 × {df.shape[1]}열")
print(f"결과 저장: {CODE_DIR}/eda_results.json")
print(f"시각화 저장: {FIGURES_DIR}/")
