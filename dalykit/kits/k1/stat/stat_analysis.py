"""통계 분석 스크립트 — 고로 용선 품질 데이터 (Si/S 예측)"""
import os
import json
import platform
import pandas as pd
import numpy as np
from scipy import stats
import scikit_posthocs as sp
import matplotlib
import matplotlib.pyplot as plt
import seaborn as sns

# ── 경로 설정 (스크립트 위치: dalykit/kits/k1/stat/) ──
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(SCRIPT_DIR, '..', 'clean', 'cleaned', '용선품질_Si-S_예측_cleaned.csv')
FIGURES_DIR = os.path.join(SCRIPT_DIR, 'figures')
CODE_DIR = SCRIPT_DIR
os.makedirs(FIGURES_DIR, exist_ok=True)

# ── 폰트 설정 (macOS/Windows 분기) ──
if platform.system() == 'Darwin':
    plt.rcParams['font.family'] = 'AppleGothic'
else:
    plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

# ── 데이터 로드 ──
df = pd.read_csv(DATA_PATH)
df['측정일시'] = pd.to_datetime(df['측정일시'])
df['고로번호'] = df['고로번호'].astype('category')
df['교대(shift)'] = df['교대(shift)'].astype('category')
df['풍구온도_구간'] = df['풍구온도_구간'].astype('category')
print(f"데이터 로드: {df.shape[0]:,}행 × {df.shape[1]}열")

# %% ── 유틸: 그림 저장 ──
def save_fig(filename: str) -> str:
    """figures/ 폴더에 저장하고 상대 경로 반환"""
    path = os.path.join(FIGURES_DIR, filename)
    plt.savefig(path, dpi=150, bbox_inches='tight')
    plt.close()
    return path

# %% ── 유틸: 연속형-연속형 상관 분석 ──
def analyze_correlation(df, x_var, y_var, h_num):
    _df = df[[x_var, y_var]].dropna()
    n = len(_df)

    # 정규성 검정: n > 5000 → Jarque-Bera, 아니면 Shapiro-Wilk
    if n > 5000:
        stat_n1, p_n1 = stats.jarque_bera(_df[x_var])
        stat_n2, p_n2 = stats.jarque_bera(_df[y_var])
        norm_test = 'Jarque-Bera'
    else:
        stat_n1, p_n1 = stats.shapiro(_df[x_var])
        stat_n2, p_n2 = stats.shapiro(_df[y_var])
        norm_test = 'Shapiro-Wilk'
    is_normal = (p_n1 > 0.05) and (p_n2 > 0.05)

    # 본 검정 자동 분기
    if is_normal:
        r, p = stats.pearsonr(_df[x_var], _df[y_var])
        test_name = 'Pearson'
    else:
        r, p = stats.spearmanr(_df[x_var], _df[y_var])
        test_name = 'Spearman'

    # 시각화: 산점도
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.scatter(_df[x_var], _df[y_var], alpha=0.3, s=10, color='steelblue')
    m, b = np.polyfit(_df[x_var], _df[y_var], 1)
    x_line = np.linspace(_df[x_var].min(), _df[x_var].max(), 100)
    ax.plot(x_line, m * x_line + b, color='red', linewidth=1.5, label=f'추세선 (r={r:.3f})')
    ax.set_xlabel(x_var)
    ax.set_ylabel(y_var)
    ax.set_title(f'[H{h_num}] {x_var} vs {y_var}\n{test_name} r={r:.3f}, p={p:.4f}', fontweight='bold')
    ax.legend()
    figure_path = save_fig(f'stat_h{h_num}_scatter.png')

    return {
        'title': f'{x_var}와 {y_var}의 상관분석',
        'question': f'{x_var}와 {y_var} 사이에 유의한 상관관계가 있는가?',
        'x_var': x_var, 'y_var': y_var,
        'h0': f'{x_var}와 {y_var} 사이에 유의한 상관이 없다',
        'h1': f'{x_var}와 {y_var} 사이에 유의한 상관이 있다',
        'assumptions': {
            'normality_x': {'test': norm_test, 'statistic': float(stat_n1), 'p_value': float(p_n1), 'pass': bool(p_n1 > 0.05)},
            'normality_y': {'test': norm_test, 'statistic': float(stat_n2), 'p_value': float(p_n2), 'pass': bool(p_n2 > 0.05)},
        },
        'test_name': test_name,
        'statistic': float(r), 'p_value': float(p),
        'conclusion': 'H0 기각' if p < 0.05 else 'H0 기각할 수 없음',
        'interpretation': f'유의한 상관이 {"있다" if p < 0.05 else "있다고 볼 수 없다"} (α=0.05)',
        'effect_size': {'name': 'r²', 'value': float(r ** 2)},
        'posthoc': None,
        'group_stats': {'n': n, 'r': float(r)},
        'figure_path': figure_path,
    }

# %% ── 유틸: 범주형(3+그룹)-연속형 분석 ──
def analyze_multi_group(df, x_var, y_var, h_num):
    _df = df[[x_var, y_var]].dropna()
    _df[x_var] = _df[x_var].astype(str)  # 범주형 → str 정렬 보장
    groups = {name: g[y_var].dropna().values for name, g in _df.groupby(x_var)}
    group_list = list(groups.values())
    all_data = _df[y_var].dropna()
    n = len(all_data)

    # 정규성 검정
    if n > 5000:
        stat_n, p_n = stats.jarque_bera(all_data)
        norm_test = 'Jarque-Bera'
    else:
        stat_n, p_n = stats.shapiro(all_data)
        norm_test = 'Shapiro-Wilk'
    is_normal = p_n > 0.05

    # 등분산 검정
    stat_lev, p_lev = stats.levene(*group_list)
    is_equal_var = p_lev > 0.05

    # 본 검정 자동 분기
    if is_normal and is_equal_var:
        stat, p = stats.f_oneway(*group_list)
        test_name = 'One-way ANOVA'
    elif is_normal:
        res = stats.alexandergovern(*group_list)
        stat, p = float(res.statistic), float(res.pvalue)
        test_name = "Welch's ANOVA (Alexander-Govern)"
    else:
        stat, p = stats.kruskal(*group_list)
        test_name = 'Kruskal-Wallis'

    # 효과 크기 η²
    grand_mean = all_data.mean()
    ss_between = sum(len(g) * (g.mean() - grand_mean) ** 2 for g in group_list)
    ss_total = sum((all_data - grand_mean) ** 2)
    eta_sq = float(ss_between / ss_total) if ss_total > 0 else 0

    # 사후 분석 자동 연결 (유의할 때만)
    posthoc_result = None
    if p < 0.05:
        if is_normal and is_equal_var:
            post = sp.posthoc_tukey(_df, val_col=y_var, group_col=x_var)
            posthoc_name = 'Tukey HSD'
        elif is_normal:
            post = sp.posthoc_tamhane(_df, val_col=y_var, group_col=x_var)
            posthoc_name = 'Tamhane'
        else:
            post = sp.posthoc_nemenyi(_df, val_col=y_var, group_col=x_var)
            posthoc_name = 'Nemenyi'
        posthoc_result = {'method': posthoc_name, 'matrix': post.to_dict()}

    # 시각화: 박스플롯
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.boxplot(x=x_var, y=y_var, data=_df, ax=ax, palette='Set2')
    sig_label = f'p={p:.4f} ({"유의" if p < 0.05 else "비유의"}, η²={eta_sq:.4f})'
    ax.set_title(f'[H{h_num}] {x_var}에 따른 {y_var} 분포\n{test_name} {sig_label}', fontweight='bold')
    figure_path = save_fig(f'stat_h{h_num}_boxplot.png')

    return {
        'title': f'{x_var}에 따른 {y_var} 차이 검정',
        'question': f'{x_var} 그룹 간 {y_var}에 유의한 차이가 있는가?',
        'x_var': x_var, 'y_var': y_var,
        'h0': f'{x_var} 그룹 간 {y_var}의 평균 차이가 없다',
        'h1': f'{x_var} 그룹 간 {y_var}의 평균 차이가 있다 (최소 한 쌍)',
        'assumptions': {
            'normality': {'test': norm_test, 'statistic': float(stat_n), 'p_value': float(p_n), 'pass': bool(is_normal)},
            'equal_variance': {'test': 'Levene', 'statistic': float(stat_lev), 'p_value': float(p_lev), 'pass': bool(is_equal_var)},
        },
        'test_name': test_name,
        'statistic': float(stat), 'p_value': float(p),
        'conclusion': 'H0 기각' if p < 0.05 else 'H0 기각할 수 없음',
        'interpretation': f'그룹 간 유의한 차이가 {"있다" if p < 0.05 else "있다고 볼 수 없다"} (α=0.05)',
        'effect_size': {'name': 'η²', 'value': eta_sq},
        'posthoc': posthoc_result,
        'group_stats': {str(k): {'n': int(len(v)), 'mean': float(v.mean()), 'std': float(v.std())} for k, v in groups.items()},
        'figure_path': figure_path,
    }

# %% ── 분석 실행 ──
results = []

# H1: 풍구온도 → Si 상관 (EDA r=+0.52, 핵심 가설)
print("H1: 풍구온도 vs Si 상관분석...")
results.append(analyze_correlation(df, '풍구온도(℃)', 'Si 실측(%)', h_num=1))

# H2: 슬래그염기도 → S 상관 (EDA r=-0.73, 누수 변수이나 상관 확인)
print("H2: 슬래그염기도 vs S 상관분석 (누수 변수 — 참고용)...")
results.append(analyze_correlation(df, '슬래그염기도(CaO-SiO2)', 'S 실측(%)', h_num=2))

# H3: 고로번호 → Si ANOVA (4그룹)
print("H3: 고로번호별 Si 차이 검정...")
results.append(analyze_multi_group(df, '고로번호', 'Si 실측(%)', h_num=3))

# H4: 고로번호 → S ANOVA (4그룹)
print("H4: 고로번호별 S 차이 검정...")
results.append(analyze_multi_group(df, '고로번호', 'S 실측(%)', h_num=4))

# H5: 풍구온도 → S 상관 (EDA r≈-0.03, 기각 예상)
print("H5: 풍구온도 vs S 상관분석 (기각 예상)...")
results.append(analyze_correlation(df, '풍구온도(℃)', 'S 실측(%)', h_num=5))

# H6: 교대(shift) → Si 차이 (피처 유효성 검증)
print("H6: 교대별 Si 차이 검정...")
results.append(analyze_multi_group(df, '교대(shift)', 'Si 실측(%)', h_num=6))

# H7: 교대(shift) → S 차이 (피처 유효성 검증)
print("H7: 교대별 S 차이 검정...")
results.append(analyze_multi_group(df, '교대(shift)', 'S 실측(%)', h_num=7))

# H8: 요일 → Si 차이 (피처 유효성 검증)
print("H8: 요일별 Si 차이 검정...")
results.append(analyze_multi_group(df, '요일', 'Si 실측(%)', h_num=8))

# H9: 요일 → S 차이 (피처 유효성 검증)
print("H9: 요일별 S 차이 검정...")
results.append(analyze_multi_group(df, '요일', 'S 실측(%)', h_num=9))

# H10: 풍구온도_구간 → Si 차이 (비선형성 검증)
print("H10: 풍구온도_구간별 Si 차이 검정...")
results.append(analyze_multi_group(df, '풍구온도_구간', 'Si 실측(%)', h_num=10))

# %% ── 결과 저장 ──
output = {
    'data_info': {
        'path': DATA_PATH,
        'rows': int(df.shape[0]),
        'cols': int(df.shape[1]),
    },
    'alpha': 0.05,
    'results': results,
    'summary': [
        {
            'h_num': i + 1,
            'title': r['title'],
            'test': r['test_name'],
            'statistic': r['statistic'],
            'p_value': r['p_value'],
            'conclusion': r['conclusion'],
            'effect_size': r['effect_size'],
        }
        for i, r in enumerate(results)
    ],
}

output_path = os.path.join(CODE_DIR, 'stat_results.json')
with open(output_path, 'w', encoding='utf-8') as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"\n분석 완료: {len(results)}개 검정")
print(f"결과 저장: {output_path}")
for s in output['summary']:
    conclusion_mark = '✅' if 'H0 기각' == s['conclusion'] else '❌'
    print(f"  {conclusion_mark} H{s['h_num']} {s['title']}: {s['test']} p={s['p_value']:.4f} → {s['conclusion']}")
