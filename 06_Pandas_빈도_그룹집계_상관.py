# =====================================================================
# 06 단원. 빈도 · 그룹 집계 · 그룹 통계 · 상관관계   (PDF 14_01, 14_02)
# =====================================================================
# 사용 데이터 : 유압 시스템 상태 감시
#   14_hydraulic    사이클표 120행 x 8열 (냉각기상태·운전부하·밸브상태·온도·진동·압력·냉각효율·result)
#   14_hydraulic_qc 품질검사표 200행 x 11열 (검사결과 합격188/불합격12 + 수치 10개)
#   14_hydraulic_std 교육용 기준표 4행 (냉각기상태별 점검주기·위험도)
# 주의) result 라벨의 생성 기준은 제공되지 않음. 상관 != 인과. 숫자에서 원인으로 바로 뛰지 말 것.
# =====================================================================

import os

import numpy as np
import pandas as pd


def dp(name):
    """실행 위치가 어디든 data 폴더를 찾아 주는 도우미"""
    here = os.path.dirname(os.path.abspath(__file__))
    for c in (
        os.path.join("data", name),
        os.path.join(here, "data", name),
        os.path.join(here, "..", "data", name),
    ):
        if os.path.exists(c):
            return c
    return os.path.join("data", name)


df = pd.read_csv(dp("14_hydraulic_26_261112_1.csv"))
qc = pd.read_csv(dp("14_hydraulic_qc_26_261112_2.csv"))
spec = pd.read_csv(dp("14_hydraulic_std_26_261112_3.csv"))
print(df.shape, qc.shape, spec.shape, "(기대 (120,8) (200,11) (4,5))")

# =====================================================================
# PART 1. 빈도 집계 - value_counts
# =====================================================================
# 수치형 = 평균/합계 가능한 측정값 / 범주형 = 종류를 나타내는 값 (정상·저하·고장)
# 숫자여도 '이름 대신 쓰는 값'이면 범주형.
print("=" * 60)
print("[1] 빈도")
print(df["냉각기상태"].value_counts())  # 큰 것부터 자동 정렬
print(df["밸브상태"].value_counts())  # 정상61 지연20 경미20 심각19
print(df["result"].value_counts())  # 정상67 고장53

# 개수 + 비율을 같이 봐야 감이 온다 (1공장 50건 vs 2공장 30건 -> 생산량 고려한 비율이 실체)
cnt = df["result"].value_counts()
ratio = df["result"].value_counts(normalize=True)  # 기본 분모 = 결측 아닌 값 수
print((ratio * 100).round(1).to_dict(), "(정상 55.8 / 고장 44.2 %)")
# 옵션: sort=False 정렬 끔 / dropna=False 결측도 한 종류로 / reindex(순서, fill_value=0) 원하는 순서

# ---- 실습2. 불균형 확인 ---------------------------------------------------
q = qc["검사결과"].value_counts()
print("[실습2] 합격/불합격:", q.to_dict(), "비율:", qc["검사결과"].value_counts(normalize=True).round(3).to_dict())
# 불량이 6%뿐이면 "무조건 합격"이라 찍어도 정확도 94% -> 모델 정확도에 속지 않으려면 빈도부터

# 수치형 -> 구간으로 묶어 세기:  pd.cut(...) 후 value_counts
#  bins=[0,40,50,200] 은 경계 4개 -> 구간 3개.  right=True 면 (0,40] (40,50] (50,200]
band = pd.cut(df["온도"], bins=[0, 40, 50, 200], labels=["낮음", "보통", "높음"], right=True)
print("\n[pd.cut]", band.value_counts(sort=False).to_dict(), "(41/40/39)")
print("구간 미지정(NaN):", band.isna().sum(), "/ 검산 합:", band.value_counts().sum())
# 경계: 40은 '낮음', 50은 '보통'. 0 은 기본적으로 첫 구간에서 제외 (include_lowest=True 로 포함)

# =====================================================================
# PART 2. 그룹 집계 - groupby (분할 -> 적용 -> 결합)
# =====================================================================
# "df를 가지고, 냉각기상태로 나눈 뒤, 온도 열을 골라, 평균을 내라"
print("=" * 60)
print("[2] groupby")
means = df.groupby("냉각기상태")["온도"].mean()
print(means.round(2).to_dict(), "(전체평균 45.34 에 가려진 차이!)")
print("최대:", df.groupby("냉각기상태")["온도"].max().to_dict())
print("평균 차이(고장-정상):", round(means["고장"] - means["정상"], 2), "(기대 18.78)")
# 반올림은 계산을 다 끝낸 '출력 직전'에만. 평균이 다르다 != 원인이다.

keys = ["냉각기상태", "운전부하"]  # 기준 2개 -> 더 잘게
print("\n[여러 기준]")
print(df.groupby(keys)["온도"].mean().round(2))
print(df.groupby(keys).size())  # 정상/저부하는 0건이라 결과에 아예 없음

# crosstab = 두 범주의 개수표 (없는 조합은 0 으로 칸이 생김)
print("\n[crosstab]")
print(pd.crosstab(df["냉각기상태"], df["운전부하"]))
print(pd.crosstab(df["밸브상태"], df["result"], normalize="index").round(3))  # 행별 비율
print(df.groupby(keys)["온도"].mean().unstack().round(2))  # 정상/저부하 NaN = 0도가 아니라 '행 없음'

# size vs count:  size = 그룹의 행 수 / count = 그 열의 '결측 아닌' 값 수
# 그룹 기준 열의 결측은 기본 제외 (필요하면 groupby(..., dropna=False))

# ---- 실습5. 빈도 + 그룹 이어보기 ---------------------------------------
tot = df["밸브상태"].value_counts()
fail = df[df["result"] == "고장"]["밸브상태"].value_counts()
rate = (fail / tot).sort_values(ascending=False)
print("\n[실습5] 밸브상태별 고장 라벨 비율")
print(rate.round(3).to_dict(), "(심각 14/19 = 0.737 최고)")

# =====================================================================
# PART 3. 그룹별 통계 - agg / transform / pivot_table
# =====================================================================
# 평균=수준, 표준편차=흩어짐, count=관측수(해석 범위). 셋을 같이 본다.
print("=" * 60)
print("[3] 그룹 통계")
print("온도 평균/표준편차:", round(df["온도"].mean(), 2), round(df["온도"].std(), 2))
print(df.groupby("냉각기상태")["온도"].std().round(2).to_dict(), "(고장은 퍼져 있고 정상은 뭉쳐 있음)")

# ★ 표준편차 ddof 함정: pandas std 기본 ddof=1(N-1), numpy np.std 기본 ddof=0(N)
smp = pd.Series([1, 2, 3])
print("ddof=1:", smp.std(ddof=1), "/ ddof=0:", round(smp.std(ddof=0), 4), "/ np.std:", round(np.std(smp), 4))
# 분산(var) = 표준편차의 제곱, 단위도 제곱(℃²). 같은 ddof 로 비교해야 성립.

# agg: 여러 통계를 한 표에
print("\n[agg 리스트]")
print(df.groupby("냉각기상태")["온도"].agg(["mean", "std", "max"]).round(2))
print("\n[agg 이름붙이기 (보고서용)] 결과이름=(원본열, 통계)")
summary = df.groupby("냉각기상태").agg(
    평균온도=("온도", "mean"),
    온도표준편차=("온도", "std"),
    평균진동=("진동", "mean"),
    유효온도수=("온도", "count"),
)
print(summary.round(2))
print("[딕셔너리 방식] 열마다 다른 통계")
print(df.groupby("냉각기상태").agg({"온도": ["mean", "std"], "진동": ["mean", "max"]}).round(3))

# ---- 실습1. 합격/불합격 비교표 ------------------------------------------
cmp_ = qc.groupby("검사결과").agg(평균온도=("온도", "mean"), 평균냉각효율=("냉각효율", "mean"), 측정수=("온도", "count"))
print("\n[실습1]\n", cmp_.round(2), "\n(불합격 55.84 / 19.65, 합격 35.91 / 46.88)")

# transform: 그룹 통계를 '원본 행 개수 그대로' 되돌려 붙임
#   groupby.mean() -> 3개(그룹 수)   /  groupby.transform("mean") -> 120개(원본 인덱스 정렬)
print("\n[transform]", df.groupby("냉각기상태")["온도"].mean().shape, "vs", df.groupby("냉각기상태")["온도"].transform("mean").shape)
marked = df.copy()
marked["그룹평균"] = marked.groupby("냉각기상태")["온도"].transform("mean")
marked["편차"] = marked["온도"] - marked["그룹평균"]  # 내 값 - 내 그룹 평균
print(marked[["냉각기상태", "온도", "그룹평균", "편차"]].head(3).round(2))
far = marked.loc[marked["편차"].abs().idxmax()]
print("편차 절댓값 최대:", far["냉각기상태"], round(far["편차"], 2), "(기대 -19.07)")

# pivot_table: 행기준/열기준/값/계산방법 + 전체(margins)
pt = pd.pivot_table(df, index="밸브상태", columns="운전부하", values="온도", aggfunc="mean", margins=True, margins_name="전체")
print("\n[pivot_table]\n", pt.round(2), "\n 모양:", pt.shape, "(5행 x 3열)")

# =====================================================================
# PART 4. 상관관계 - corr
# =====================================================================
# 부호 = 방향(+ 함께 커짐 / - 반대), 절댓값 = 직선에 가까운 정도. 0에 가까워도 '관계 없음'이 아님(곡선 가능).
print("=" * 60)
print("[4] 상관")
print("온도-진동   :", round(df["온도"].corr(df["진동"]), 3), "(0.931)")
print("온도-압력   :", round(df["온도"].corr(df["압력"]), 3), "(0.284)")
print("온도-냉각효율:", round(df["온도"].corr(df["냉각효율"]), 3), "(-0.951)")
# corr 에는 열 이름 글자가 아니라 'Series'를 넘긴다.  결측은 짝마다 제외.
num = df[["온도", "진동", "압력", "냉각효율"]]
print(num.corr().round(3))  # 상관행렬: 대각선 위쪽 절반만 보면 됨

# 수업용 강도 기준: |r|>=0.9 매우강함 / 0.7 강함 / 0.4 중간 / 0.2 약함 / 미만 매우약함 (통계적 유의성 아님)
# ★ 상관은 인과가 아니다. 집단을 나누면 크기가 달라진다 (혼합 효과):
print("\n전체 상관:", round(qc["온도"].corr(qc["냉각효율"]), 3))
for k, g in qc.groupby("검사결과"):
    print(" ", k, round(g["온도"].corr(g["냉각효율"]), 3), "(n =", len(g), ")")

# ---- 실습4. 모든 쌍 중 강한 짝 찾기 (자기 자신/대칭 중복 제외) -------------
cols = qc.select_dtypes(include="number").columns.tolist()
cm = qc[cols].corr()
rows = []
for i in range(len(cols)):
    for j in range(i + 1, len(cols)):  # j 를 i 보다 뒤로 -> 한 쌍 한 번만 (10개 -> 45쌍)
        rows.append({"지표1": cols[i], "지표2": cols[j], "상관계수": cm.loc[cols[i], cols[j]]})
pairs = pd.DataFrame(rows)
pairs["절댓값"] = pairs["상관계수"].abs()
print("\n[실습4] 쌍:", len(pairs), "/ |r|>=0.4:", (pairs["절댓값"] >= 0.4).sum(), "/ |r|>=0.95:", (pairs["절댓값"] >= 0.95).sum(), "(45/42/14)")
print(pairs[pairs["절댓값"] >= 0.95].sort_values("절댓값", ascending=False).head(5).round(3).to_string(index=False))

# =====================================================================
# PART 5. 종합 - 설비 상태 진단 리포트 (실습5)
# =====================================================================
print("=" * 60)
print("[5] 진단 리포트")
print("기준표 키 중복:", spec["냉각기상태"].duplicated().sum(), "(0이어야 행이 안 불어남)")
m = df.merge(spec, on="냉각기상태", how="left")
print("합친 표:", m.shape, "(120,12) / 붙은 열 결측:", int(m[["상태설명", "권장점검주기", "담당팀", "위험도"]].isna().sum().sum()))
m["온도구간"] = pd.cut(m["온도"], bins=[0, 40, 50, 200], labels=["낮음", "보통", "높음"])
diag = m.groupby("냉각기상태").agg(
    측정수=("온도", "count"),
    평균온도=("온도", "mean"),
    온도표준편차=("온도", "std"),
    평균냉각효율=("냉각효율", "mean"),
    위험도=("위험도", "first"),
    점검주기=("권장점검주기", "first"),
)
diag = diag.sort_values(["위험도", "평균온도"], ascending=[False, False])
print(diag.round(2))  # 맨 위 = 고장 (위험도3, 54.67도)
print(pd.crosstab(m["냉각기상태"], m["온도구간"]))

print("""
[발견·해석·행동 템플릿 - 각 항목 두 줄 이내]
 발견 : 고장 라벨 40건의 평균 온도 54.67℃ (정상 35.89℃). 원인 판단은 넣지 않는다.
 해석 : 온도-냉각효율 r=-0.951 (강한 음의 선형). 단, 인과·대표성·라벨 정의의 한계가 있다.
 행동 : 35.6℃인데 '고장'인 행의 원자료와 라벨 확인, 운전조건 추가 수집.""")

# =====================================================================
# 치트시트
# =====================================================================
#   s.value_counts(normalize=True)          개수/비율
#   pd.cut(s, bins=[...], labels=[...])      수치 -> 구간
#   df.groupby("기준")["열"].mean()          분할-적용-결합
#   .agg(["mean","std"]) / .agg(이름=("열","통계"))
#   .transform("mean")                       그룹 통계를 원본 행에 되돌림
#   pd.crosstab(a, b)  /  pd.pivot_table(df, index, columns, values, aggfunc, margins)
#   s1.corr(s2)  /  df[cols].corr()
