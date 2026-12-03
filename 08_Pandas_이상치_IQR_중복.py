# =====================================================================
# 08 단원. 이상치(IQR)와 중복 데이터   (PDF 16_01, 16_02)
# =====================================================================
# 사용 데이터 : 다이캐스팅 202행 (샷·실린더압력·주조압력·사이클타임·비스킷두께·형체력·상태)
#               + 용접 데이터(캡스톤: 같은 방법을 다른 현장에)
# 처리 흐름 = 탐색(자동: IQR) -> 판단(사람·도메인: 노이즈? 신호?) -> 처리(결과에 따라)
#   ★ 원칙: 노이즈는 정리, 신호는 보존. "발견 즉시 삭제"가 아니라 "발견 후 판단".
#   물리적으로 불가능(-5도)하면 노이즈 / 가능한데 평소와 다르면(진동 12) 신호일 수 있음.
# =====================================================================

import os

import matplotlib

matplotlib.use("Agg")  # 창 없이 파일로만 저장
import matplotlib.pyplot as plt
import pandas as pd

plt.rcParams["font.family"] = "Malgun Gothic"  # 한글 깨짐 방지 (Windows)
plt.rcParams["axes.unicode_minus"] = False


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


OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs", "08_이상치_중복")
os.makedirs(OUT, exist_ok=True)

# =====================================================================
# PART 0. 개념 정리
# =====================================================================
# - 결측치 : 값이 '비어' 있음(NaN) -> isna() 로 찾음
# - 이상치 : 값은 '있는데' 동떨어짐(예: 250) -> isna() 로 못 찾음, 정상범위(경계)를 정해야 찾음
# - 둘은 처리에서 만난다: 이상치를 NaN 으로 바꾼 뒤 중앙값 등으로 채우는 방법
# - 평균은 이상치에 끌려가고(약함), 중앙값·IQR 은 안 흔들린다(강함).
#   중심: 평균(약) / 중앙값(강)     퍼짐: 범위·표준편차(약) / IQR(강)
#   평균 - 중앙값 격차가 크다 = 이상치 신호

# 장난감 예제 (수업 예시를 흉내 낸 내 재구성. PDF 와 숫자가 똑같지는 않음)
toy = pd.DataFrame({"temperature": [72, 74, 75, 76, 77, 78, 80, 81, 82, 83, 79, 76, 77, -5, 250, 300, 260, 270]})
t = toy["temperature"]
print("=" * 60)
print("[0] 장난감 온도 데이터 (18개)")
print("평균", round(t.mean(), 1), "/ 중앙값", t.median(), "/ 표준편차", round(t.std(), 1), "/ 범위", t.max() - t.min())
print("-> 평균이 중앙값보다 훨씬 큼 = 이상치에 끌려 올라감")

# 사분위수: 정렬한 데이터를 4등분하는 세 경계 Q1(25%) Q2(50%=중앙값) Q3(75%)
#   quantile 인자는 '0~1 소수' (25 를 넣으면 오류!)
q1, q2, q3 = t.quantile(0.25), t.quantile(0.5), t.quantile(0.75)
print("Q1, Q2, Q3 =", q1, q2, q3)
print(t.quantile([0.25, 0.5, 0.75]).to_dict())  # 한 번에
print(t.describe().round(2).to_dict())  # 분포 요약 (데이터 받자마자 가장 먼저)

# =====================================================================
# PART 1. IQR 규칙 - 이상치 경계
# =====================================================================
#   IQR   = Q3 - Q1                (가운데 50%가 차지하는 폭)
#   하한  = Q1 - 1.5 * IQR         이보다 작으면 이상치
#   상한  = Q3 + 1.5 * IQR         이보다 크면 이상치
# 1.5배는 경험적 균형점: 1배는 너무 예민(정상도 솎음) / 3배는 너무 둔함(극단만 잡음).
# 변수 5개(Q1,Q3,IQR,lower,upper)만 채우면 어떤 컬럼에도 적용 가능.
print("=" * 60)
print("[1] IQR 경계 (장난감)")
IQR = q3 - q1
lower, upper = q1 - 1.5 * IQR, q3 + 1.5 * IQR
print("IQR", IQR, "/ 하한", lower, "/ 상한", upper)

# 마스크로 이상치 행 고르기: 괄호 필수, | & 기호 사용 (or/and 단어 금지)
mask = (t < lower) | (t > upper)
print("이상치 개수:", mask.sum(), "/ 비율(%):", round(mask.mean() * 100, 1))
print("이상치 값:", t[mask].tolist())  # 골라낸 것을 출력해 검산 (엉뚱하면 경계/컬럼 지정 오류)
# 비율 감각: 1% 안팎 = 안전, 20~30% = 처리방법 재검토, 너무 높음 = 경계 자체를 의심
# IQR 의 한계: ① 한 컬럼씩만 봄(결합 이상 못 잡음) ② 치우친 분포에 약함 ③ 노이즈/신호는 사람이 판단

# =====================================================================
# PART 2. 이상치 처리 3가지 + 비교  (장난감으로 원리 확인)
# =====================================================================
#  제거       : 행 삭제. 명백한 노이즈 + 낮은 비율일 때만. 같은 행의 멀쩡한 값도 사라짐.
#  경계 보정  : clip(lower, upper). 행은 살리지만 '얼마나 컸는지' 정보를 잃음.
#  결측 변환  : mask() 로 NaN -> 중앙값으로 채움. 가장 부드러움(변수 mask 와 함수 .mask() 혼동 주의)
removed = t[~mask]
clipped = t.clip(lower=lower, upper=upper)
masked = t.mask(mask)
filled = masked.fillna(masked.median())
print("=" * 60)
print("[2] 처리 전후 평균 (중앙값 {})".format(t.median()))
print(pd.DataFrame({"평균": [t.mean(), removed.mean(), clipped.mean(), filled.mean()]},
                   index=["처리 전", "제거", "보정", "결측→중앙값"]).round(2))
# 평균이 중앙값 근처로 모이면 성공 신호. 단, 그 이상치가 '신호'였다면 정보를 잃은 것! 전후 비교는 마지막 안전망.

# =====================================================================
# PART 3. 실제 데이터 실습 - 다이캐스팅 202행
# =====================================================================
df = pd.read_csv(dp("16_diecasting_30_261117_1.csv"))
print("=" * 60)
print("[3] 다이캐스팅", df.shape, "(기대 (202, 7))")
df.info()

# 실습2. 최소/최대/범위 (범위는 양끝 두 값만 봐서 이상치 하나에 휘둘림)
c = df["실린더압력"]
print("[실습2] 실린더압력 최소", c.min(), "최대", c.max(), "범위", c.max() - c.min(), "(108/265/157)")

# 실습3. 정렬로 눈으로 후보 찾기
print("[실습3] 사이클타임 상위 5 (정상은 20~35초)")
print(df.sort_values("사이클타임", ascending=False)[["샷", "사이클타임", "상태"]].head(5).to_string(index=False))

# 실습4. 평균 vs 중앙값
ct = df["사이클타임"]
print("[실습4] 평균", round(ct.mean(), 2), "/ 중앙값", round(ct.median(), 2), "/ 상태=0(정상)만 평균", round(df[df["상태"] == 0]["사이클타임"].mean(), 2), "(64.75/22.6/27.67)")

# 실습5. 사분위수 (Q2 == 중앙값)
print("[실습5] 실린더압력 Q1/Q2/Q3:", c.quantile(0.25), c.quantile(0.5), c.quantile(0.75), "/ Q2==median:", c.quantile(0.5) == c.median(), "(215.75/218/265)")

# 실습6. describe 로 '평균-중앙값 격차'가 큰 컬럼 찾기
num = df.drop(columns=["샷", "상태"])
d = num.describe().T
d["격차"] = (d["mean"] - d["50%"]).abs()
print("[실습6] 평균-중앙값 격차 큰 순")
print(d[["mean", "50%", "격차"]].sort_values("격차", ascending=False).round(2))

# 실습7. 가운데 절반 폭(Q3-Q1) 비교 -> 좁으면 안정, 넓으면 의심
w = num[["실린더압력", "사이클타임", "비스킷두께"]].quantile([0.25, 0.75])
print("[실습7] 가운데 절반 폭:", (w.loc[0.75] - w.loc[0.25]).round(2).to_dict(), "(49.25 / 15.12 / 6)")

# --- 실습1/2(16_02). 사이클타임 IQR 경계와 이상치 --------------------------------
print("=" * 60)
print("[3-2] 사이클타임 IQR")
Q1, Q3 = ct.quantile(0.25), ct.quantile(0.75)
IQR = Q3 - Q1
lower, upper = Q1 - 1.5 * IQR, Q3 + 1.5 * IQR
print("Q1", round(Q1, 2), "Q3", round(Q3, 2), "IQR", round(IQR, 2), "(20.8 / 35.92 / 15.12)")
print("하한", round(lower, 2), "상한", round(upper, 2), "(-1.89 / 58.61)")
mask = (ct < lower) | (ct > upper)
print(df[mask][["샷", "사이클타임", "상태"]].to_string(index=False))
print("이상치", mask.sum(), "건 /", round(mask.mean() * 100, 1), "% (6 / 3.0)")

# 박스플롯: 상자 = Q1~Q3(=IQR), 상자 속 선 = 중앙값, 수염 밖 점 = 이상치 -> 마스크 결과와 같아야 함
ct.plot(kind="box")
plt.savefig(os.path.join(OUT, "cycle_box.png"))
plt.close()
print("박스플롯 저장 -> outputs/08_이상치_중복/cycle_box.png")

# 처리 3가지 비교 (사이클타임)
normal = df[~mask]
print("[제거]", len(df), "->", len(normal), "행, 평균", round(normal["사이클타임"].mean(), 2), "(202->196 / 27.28)")
cl = ct.clip(lower=lower, upper=upper)
print("[보정] 최소", round(cl.min(), 2), "최대", round(cl.max(), 2), "평균", round(cl.mean(), 2), "(20.6 / 58.61 / 28.28)")

# 실린더압력으로 세 방식 비교 (실습6)
p = df["실린더압력"]
pq1, pq3 = p.quantile(0.25), p.quantile(0.75)
L, U = pq1 - 1.5 * (pq3 - pq1), pq3 + 1.5 * (pq3 - pq1)
m = (p < L) | (p > U)
pm = p.mask(m)
fill = pm.fillna(pm.median())
print("[실린더압력] 전", round(p.mean(), 2), "-> 제거", round(p[~m].mean(), 2), "/ 보정", round(p.clip(L, U).mean(), 2), "/ 채움", round(fill.mean(), 2))
print("            (234.31 -> 238.39 / 235.31 / 238.05)")

# =====================================================================
# PART 4. 중복 데이터
# =====================================================================
# 이상치가 '값 하나'의 문제라면 중복은 '행 하나가 통째로 반복'되는 문제.
# 같은 내용이 두 번 세어져 평균/빈도가 부풀고 학습이 편향된다 (한 사람이 두 표 던진 셈).
# 원인: 수집(통신 재전송·재시작) / 병합(겹치는 기간) / 가공 실수(같은 파일 두 번 붙임)
#   -> 지우는 데서 끝내지 말고 '왜 생겼는지' 본다. 합치기 전후 행수 비교!
# 완전중복 = 모든 컬럼 동일 / 부분중복 = 핵심 컬럼만 동일 (기준 컬럼은 사람이 정한다)
print("=" * 60)
print("[4] 중복")
print("완전 중복 개수:", df.duplicated().sum(), "(2)")  # 처음은 False, 두 번째부터 True
print(df[df.duplicated()])  # 중복 행 직접 확인
print("keep=False  :", df.duplicated(keep=False).sum(), "(겹친 행 모두 표시 = 4)")
# keep: "first"(기본, 먼저 온 것 살림) / "last"(나중 것 살림, 시간순 갱신 데이터) / False(전부 표시)

uniq = df.drop_duplicates()
print("제거:", len(df), "->", len(uniq), "/ 남은 중복:", uniq.duplicated().sum(), "(202->200 / 0)")
print("subset=['샷'], keep='last':", len(df.drop_duplicates(subset=["샷"], keep="last")), "(200)")
# subset 은 적게 넣을수록 많이 묶임(엄격도 반비례). 기준이 틀리면 멀쩡한 행을 잃는다.

clean = df.drop_duplicates().reset_index(drop=True)  # 행을 뺀 뒤엔 번호 재정렬 (drop=True 필수!)
print("인덱스:", clean.index.min(), "~", clean.index.max(), "/ 행", len(clean), "(0~199 / 200)")
# 정제 한 바퀴 = 이상치 정리 + 중복 정리 + 인덱스 정리

# =====================================================================
# PART 5. 캡스톤 - 용접 데이터에 같은 흐름 적용
# =====================================================================
print("=" * 60)
print("[5] 용접 정제")
wf = pd.read_csv(dp("16_welding.csv"))
col = "통전전류"
wq1, wq3 = wf[col].quantile(0.25), wf[col].quantile(0.75)
lo, hi = wq1 - 1.5 * (wq3 - wq1), wq3 + 1.5 * (wq3 - wq1)
wm = (wf[col] < lo) | (wf[col] > hi)
print("이상치", int(wm.sum()), "건 /", round(wm.mean() * 100, 1), "% (24 / 14.8)")  # 14.8% = 꽤 높음 -> 신호일 수 있으니 판단 필요
wf[col] = wf[col].clip(lower=lo, upper=hi)
wf = wf.drop_duplicates().reset_index(drop=True)
wf.to_csv(os.path.join(OUT, "cleaned_welding.csv"), index=False, encoding="utf-8-sig")
print("정제 후 행:", len(wf), "(158) -> outputs/08_이상치_중복/cleaned_welding.csv 저장")

# =====================================================================
# 치트시트
# =====================================================================
#   s.quantile([0.25, 0.5, 0.75])       사분위수 (인자는 0~1 소수)
#   IQR = Q3 - Q1 ;  lower = Q1 - 1.5*IQR ;  upper = Q3 + 1.5*IQR
#   mask = (s < lower) | (s > upper)    이상치 마스크 (괄호!)
#   df[~mask]                           제거(새 변수에 담아 원본 보존)
#   s.clip(lower, upper)                경계 보정
#   s.mask(mask).fillna(s.mask(mask).median())   결측 변환 후 중앙값 채움
#   df.duplicated() / .sum() / keep=    중복 확인
#   df.drop_duplicates(subset=[..], keep="last").reset_index(drop=True)
