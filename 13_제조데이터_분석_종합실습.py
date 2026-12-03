# =====================================================================
# 13 단원. 제조 데이터 분석 종합 실습   (PDF 19_01)
# =====================================================================
# 새 문법이 아니라 '따로 배운 도구를 한 줄로 엮는 날'.
#   Python · Pandas · 결측/이상치 · 그래프  ->  정제 데이터셋 + 분석 리포트
# 7단계 워크플로우 (앞 단계를 건너뛰면 뒤 단계가 망가진다. 데이터 분석의 80%는 청소):
#   ① 불러오기 read_csv  ② 구조 파악 shape·info  ③ 결측 처리 fillna·drop
#   ④ 이상치·중복 IQR·duplicated  ⑤ 통계·상관 describe·corr  ⑥ 시각화 histplot·heatmap  ⑦ 리포트
# 데이터 2종 : SECOM(반도체 센서, 컬럼 많고 결측 많음) -> AI4I(밀링머신, 컬럼 적고 결측 없음)
#   * PDF 의 secom_샘플.csv 는 없어서, 구조가 같은 data/19_열처리_공정.csv (302행 22열, 판정 -1/1,
#     결측·중복 포함)를 쓴다. AI4I 는 data/19_ai4i_샘플.csv 로 PDF 와 동일.
# =====================================================================

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

import viz_data as vd

sns.set_theme(style="whitegrid")
vd.setup()
OUT = vd.out_dir("13_종합실습")

# =====================================================================
# PART 1. 첫 5분 점검표 - 어떤 데이터를 받아도 기계적으로
# =====================================================================
#   크기 df.shape / 자료형 df.info() / 결측 df.isna().sum() / 중복 df.duplicated().sum()
#   이상치는 df.describe() 로 최솟값·최댓값 훑기 (142도처럼 말이 안 되면 의심)
# SECOM: 각 행 = 제품 하나, 각 열 = 센서 하나(익명 번호), 판정 -1 통과 / +1 불량 (불균형! 불량은 아주 일부)
#   불량 그룹은 표본이 적어 평균이 우연에 크게 흔들린다 -> 통계 해석 때 주의
print("=" * 60)
print("[1] SECOM 첫 점검")
df = vd.secom_sample()  # 실습1
print(df.shape, "(302, 22)")
df.info()
print(df["판정"].value_counts().to_dict(), "(통과 -1 / 불량 1)")

# 실습2. describe 로 결측 있는 열 감지 (count 가 전체보다 작으면 결측) + 결측률 정렬
print(df.describe().loc["count"].head(8).to_dict())
ratio = (df.isna().sum() / len(df) * 100).round(1)
print("결측률 상위:\n", ratio.sort_values(ascending=False).head(5))

# =====================================================================
# PART 2. 전처리 - 결측 -> 이상치 -> 중복
# =====================================================================
# 결측: 제거 vs 대체 의 기준은 '결측 비율'.  30% 는 절대 법칙이 아니라 '처음 배울 때 기준점'.
#   30% 초과 -> 컬럼 제거 검토(정보가 너무 부족) / 이하 -> 중앙값 대체(평균은 이상치에 끌려 중앙값이 안정)
print("=" * 60)
print("[2] 결측 처리")
drop_cols = ratio[ratio > 30].index.tolist()
print("제거 대상:", drop_cols)
df_clean = df.drop(columns=drop_cols)
df_clean = df_clean.fillna(df_clean.median(numeric_only=True))
print("결측:", int(df_clean.isna().sum().sum()), "/ 컬럼:", df.shape[1], "->", df_clean.shape[1], "(22 -> 19)")

# 이상치: 발견 즉시 삭제 X.  측정 오류(센서 접촉불량 스파이크 -> 제거·보정) vs 진짜 신호(고장 전 진동 급증 -> 보존·주목)
#   예지보전에서는 이상치가 곧 고장 신호인 경우가 많다 -> 더 신중하게.
def iqr_bounds(x):
    q1, q3 = x.quantile(0.25), x.quantile(0.75)
    return q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)


sensors = [c for c in df_clean.columns if c.startswith("sensor_")]
cnt = {c: int(((df_clean[c] < iqr_bounds(df_clean[c])[0]) | (df_clean[c] > iqr_bounds(df_clean[c])[1])).sum()) for c in sensors}
SC = max(cnt, key=cnt.get)  # 이상치가 가장 많은 센서를 대표 예시로 (PDF 는 sensor_03 이었지만 데이터가 달라 자동 선택)
print("센서별 IQR 이상치 개수 상위:", dict(sorted(cnt.items(), key=lambda kv: -kv[1])[:4]), "-> 대표:", SC)
v = df_clean[SC]
Q1, Q3 = v.quantile(0.25), v.quantile(0.75)
IQR = Q3 - Q1
low, high = Q1 - 1.5 * IQR, Q3 + 1.5 * IQR
n_out = int(((v < low) | (v > high)).sum())  # 괄호 필수, | 기호 (08단원)
print(f"[이상치] {SC} 정상범위 {low:.1f} ~ {high:.1f} / 이상치 {n_out}개")

df_final = df_clean.drop_duplicates().reset_index(drop=True)  # 중복 제거 + 인덱스 정리
print("[중복]", len(df_clean), "->", len(df_final), "(302 -> 300)")
df_final.to_csv(os.path.join(OUT, "secom_정제완료.csv"), index=False, encoding="utf-8-sig")  # 결과물 1: 정제 데이터셋

# =====================================================================
# PART 3. 통계 · 시각화 · 리포트
# =====================================================================
# 통계 = 어려운 수학이 아니라 '데이터 성격을 읽는 도구'.  평균≈중앙값이면 고른 분포, 크게 다르면 치우침.
print("=" * 60)
print("[3] 통계")
s5 = df_final["sensor_05"]
print("sensor_05 평균", round(s5.mean(), 2), "/ 중앙값", round(s5.median(), 2), "/ 표준편차", round(s5.std(), 2))
print(df_final.groupby("판정")["sensor_01"].agg(["mean", "std"]).round(2))  # 판정별 그룹 비교(불량은 표본 적음 주의)

# 상관: 판정과 가장 관련 큰 센서 (★ 상관 != 인과: 아이스크림 판매와 익사 사고, 숨은 요인은 '여름')
num_cols = df_final.select_dtypes(include=np.number).columns
corr = df_final[num_cols].corr()
rank = corr["판정"].abs().sort_values(ascending=False).head(5)
print("판정과 상관 큰 순:\n", rank.round(3))

# 목적별 차트:  분포 histplot / 이상치 범위 boxplot / 두 값 관계 scatterplot / 여러 상관 heatmap
sns.histplot(df_final[SC])
plt.title(f"{SC} 분포")
vd.finish(f"{OUT}/01_hist.png")
sns.boxplot(x=df_final[SC])  # x 에 넣으면 가로 박스플롯
plt.title(f"{SC} 이상치")
vd.finish(f"{OUT}/02_box.png")
plt.figure(figsize=(10, 8))
sns.heatmap(corr, cmap="coolwarm", center=0)  # 변수가 많아 annot 은 생략
plt.title("센서 상관 heatmap")
vd.finish(f"{OUT}/03_heatmap.png")

# 분석 리포트 4단 구조: 개요 -> 전처리 -> 발견 -> 결론.   좋은 결론 = 데이터 사실 + 다음 행동
#   (막연하게 쓰지 말고 sensor_09 처럼 구체적 이름·숫자로. 사실만 나열하면 '보고서', 행동까지 가면 '제안')
top = rank.index[1]  # 0번은 판정 자기 자신
report = f"""
열처리 공정(SECOM 구조) 분석 리포트
1. 개요      : 반도체 공정 센서 데이터 {df.shape[0]}행 x {df.shape[1]}열, 판정 불량 약 {(df['판정']==1).mean()*100:.1f}% (불균형)
2. 전처리    : 결측 30% 초과 컬럼 {drop_cols} 제거 -> 나머지 중앙값 대체 -> 중복 {len(df_clean)-len(df_final)}행 제거
3. 발견      : {top} 가 판정과 상관 |r|={rank.iloc[1]:.2f} 로 가장 큼. {SC} 이상치 {n_out}개.
4. 결론      : {top} 를 우선 점검 대상으로 지정. 이상치·불량이 함께 나타나는 센서는 일일 모니터링.
              (상관은 인과가 아니므로 원인은 도메인 확인 후 판단)
"""
print(report)
with open(os.path.join(OUT, "secom_리포트.txt"), "w", encoding="utf-8") as f:  # 결과물 2: 분석 리포트
    f.write(report)

# =====================================================================
# PART 4. 새 데이터에 같은 흐름 - AI4I (밀링머신)
# =====================================================================
# 뼈대(7단계)는 같고 '살'만 달라진다:
#   SECOM = 컬럼 많음·결측 많음·그룹 기준 '판정' / AI4I = 컬럼 적음·결측 거의 없음·그룹 기준 '제품타입 L/M/H'
#   AI4I 장점: 컬럼 이름이 분명(공구마모·토크)해서 발견을 현실 언어로 바로 해석.
#   고장여부는 0/1 이라 '평균 = 고장 비율'.
print("=" * 60)
print("[4] AI4I")
ai = vd.ai4i()  # 실습8
print(ai.shape, "결측", int(ai.isna().sum().sum()), "(800, 8)/ 0")
print("제품타입:", ai["제품타입"].value_counts().to_dict())
print("타입별 고장률:\n", ai.groupby("제품타입")["고장여부"].mean().round(3))

nc = ai.select_dtypes(include=np.number).columns.drop("UID")  # UID 는 식별번호라 분석 제외(수치형 ID 주의)
print("고장여부와 상관 큰 순:\n", ai[nc].corr()["고장여부"].abs().sort_values(ascending=False).round(3).head(3))

# 전처리는 가볍게: IQR(토크) + 중복 + 타입(object 인 제품타입은 평균 계산에서 자동 제외)
t = ai["토크_Nm"]
tq1, tq3 = t.quantile([0.25, 0.75])
tl, th = tq1 - 1.5 * (tq3 - tq1), tq3 + 1.5 * (tq3 - tq1)
print("토크 이상치:", int(((t < tl) | (t > th)).sum()), "개 (지우기 전에 고장과 관련 있는지 따져볼 것) / 중복:", int(ai.duplicated().sum()))

fig, axes = plt.subplots(1, 3, figsize=(16, 4.5))
sns.barplot(data=ai, x="제품타입", y="고장여부", hue="제품타입", palette="pastel", legend=False, ax=axes[0])
axes[0].set_title("제품타입별 고장률")
sns.boxplot(data=ai, x="고장여부", y="공구마모_min", ax=axes[1])
axes[1].set_title("고장 여부별 공구마모")
sns.heatmap(ai[nc].corr(), annot=True, fmt=".2f", cmap="coolwarm", center=0, ax=axes[2])
axes[2].set_title("측정값 상관")
plt.tight_layout()
vd.finish(f"{OUT}/04_AI4I_리포트.png")

wear = ai.groupby("고장여부")["공구마모_min"].mean().round(1).to_dict()
print(f"""
AI4I 분석 리포트
 발견 : 공구마모와 고장여부의 상관이 가장 큼. 고장 여부별 평균 공구마모 {wear}.
 결론 : 공구마모가 일정 수준을 넘으면 교체하도록 점검 주기 설정 (상관은 인과 아님 -> 현장 검증).
""")

# 오늘의 정리: 두 데이터 모두 '같은 7단계, 같은 4단 리포트'. 전처리 비중과 그룹 기준만 달랐다.
print("저장 완료 ->", OUT)

# =====================================================================
# 치트시트 (첫 5분 점검표)
# =====================================================================
#   df.shape / df.info() / df.isna().sum() / df.duplicated().sum() / df.describe()
#   결측률 = df.isna().sum()/len(df)*100 ; 30% 초과 drop(columns=) ; 나머지 fillna(df.median(numeric_only=True))
#   IQR: Q1,Q3 -> low/high -> (v<low)|(v>high) ; df.drop_duplicates().reset_index(drop=True)
#   corr['타깃'].abs().sort_values(ascending=False) ; sns.heatmap(corr, cmap='coolwarm', center=0)
