# =====================================================================
# 07 단원. 결측치 - 확인 -> 판단 -> 처리 -> 검증·기록   (PDF 15_01, 15_02)
# =====================================================================
# 사용 데이터 : 사출성형
#   15_사출성형_공정  250행 x 22열 (측정시각·불량여부·사출기 + 수치 공정변수 19개)
#   15_사출성형_로그  16행  x 7열  (NaN + 위장결측(센티넬) 연습용)
# 핵심 원칙
#   1) 결측(NaN)은 0과 다르다.  2) 원본 df 는 덮어쓰지 말고 copy 에서 작업.
#   3) 정답(불량여부)·식별값(사출기)은 추측으로 채우지 않는다.
#   4) NaN 0개가 '정확한 데이터'의 증거는 아니다 -> 대체 위치·방법을 기록한다.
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


PROC = dp("15_사출성형_공정_28_261113_1.csv")
LOG = dp("15_사출성형_로그_28_261113_2.csv")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs", "07_결측치")
os.makedirs(OUT, exist_ok=True)

df = pd.read_csv(PROC)  # 원본. 절대 덮어쓰지 않는다
print(df.shape, "(기대 (250, 22))")

# =====================================================================
# PART 1. 결측 확인
# =====================================================================
# --- 1-1. NaN / None / NA / NaT 는 표현만 다르고 isna() 로 모두 잡힌다 -------
print("=" * 60)
print("[1-1] 결측을 찾는 법")
s = pd.Series([10, None, 20])
print("mean :", s.mean(), "(관측된 2개로 계산 = skipna 기본 True)")
print("mean(skipna=False):", s.mean(skipna=False))
print("s + 1 :", (s + 1).tolist())  # NaN 은 계산을 전파
print("count/len:", s.count(), len(s), "<- 평균 옆엔 '유효 개수'도 같이 확인")
print("s == nan :", (s == float("nan")).tolist(), "<- 등호로는 못 찾는다(전부 False)")
print("isna     :", s.isna().tolist(), " notna:", s.notna().tolist())

# True 를 더하면 개수, 평균내면 비율 (분모가 무엇인지 항상 말할 것)
m = pd.Series([10, None, 20, None]).isna()
print("개수:", m.sum(), "/ 비율:", m.mean(), "/ %:", m.mean() * 100)

# --- 1-2. 위장 결측(센티넬): 0, -999, 999 처럼 숫자로 남은 '없음' -------------
print("=" * 60)
print("[1-2] 로그: NaN 과 센티넬")
log_raw = pd.read_csv(LOG)  # BOM 이 있어도 pandas 가 알아서 처리
print(log_raw.shape, "NaN 합계:", int(log_raw.isna().sum().sum()), "(기대 16x7 / 5)")
print("압력 0:", (log_raw["사출압력"] == 0).sum(), "/ 속도 -999:", (log_raw["스크루속도"] == -999).sum(),
      "/ 온도 999:", (log_raw["배럴온도"] == 999).sum(), "(2 / 2 / 1)")

# na_values 는 '열마다' 다르게!  전역으로 0 을 지정하면 불량여부의 정상 라벨(0)까지 사라진다
NA_RULES = {"배럴온도": [999], "사출압력": [0], "스크루속도": [-999]}
log_clean = pd.read_csv(LOG, na_values=NA_RULES)
print("규칙 적용 후 NaN:", int(log_clean.isna().sum().sum()), "(기대 10)")
print(log_clean.isna().sum().to_dict())
print("정답열 보존:", log_clean["불량여부"].equals(log_raw["불량여부"]), "(True)")
# 단계별: 5 -> (온도999+속도-999) 8 -> (압력0 추가) 10

# 공백 문자열은 눈에 안 보이는 값
t = pd.Series(["1호기", "   ", "", None], dtype="string")
print("공백 정리 전 NaN:", t.isna().sum(), "-> 후:", t.str.strip().replace("", pd.NA).isna().sum(), "(1 -> 3)")
# NaN 때문에 정수열이 float 로 바뀌는 것도 주의 (nullable 정수 Int64 로 막을 수 있음)
print("dtype:", pd.Series([1, None, 3]).dtype, "vs", pd.Series([1, None, 3], dtype="Int64").dtype)

# --- 1-3. 열별/행별 결측 요약 ------------------------------------------------
print("=" * 60)
print("[1-3] 공정 데이터 결측 요약")
df.info()
cnt = df.isna().sum()  # axis=0 기본: 열마다
ratio = cnt / len(df) * 100
summ = pd.DataFrame({"결측수": cnt, "결측률(%)": ratio.round(1)})
summ = summ[summ["결측수"] > 0].sort_values("결측수", ascending=False)
print(summ)
print("총 결측:", int(cnt.sum()), "/ 결측 열:", (cnt > 0).sum(), "(475 / 12)")
# 분모가 다르면 다른 질문:  감압시간 열 109/250=43.6% / 표 전체 475/5500=8.64% / 입력칸 475/4750=10% / 행 174/250=69.6%
row_miss = df.isna().sum(axis=1)  # axis=1: 한 행 안에서
print("결측 없는 행:", (row_miss == 0).sum(), "/ 있는 행:", (row_miss > 0).sum(), "/ 5개 이상:", (row_miss >= 5).sum(), "(76/174/27)")

# 동시 결측: 같은 행에서 같이 비는가?
a, b = df["최대사출속도"].isna(), df["감압시간"].isna()
print("동시:", (a & b).sum(), "한쪽만:", (a ^ b).sum(), "둘다 관측:", (~a & ~b).sum(), "(109/0/141)")
# 원인은 아직 '가설' (센서점검/전송누락/병합...). 특정 설비·시간대에 몰리는지 보고 현장 기록과 대조.

# 결측률별 후보(수업 예시 기준, 표준 아님): 0% 센티넬점검 / <5% 대체검토 / 5~40% 원인·중요도 / >=40% 제거포함 검토
TARGET, ID_COLS = "불량여부", ["측정시각", "사출기"]
feature_cols = [c for c in df.columns if c not in ID_COLS + [TARGET]]  # 입력 수치 19개
print("입력 열 수:", len(feature_cols), "(19)")
os.makedirs(OUT, exist_ok=True)
summ.to_csv(os.path.join(OUT, "결측요약.csv"), encoding="utf-8-sig")

# =====================================================================
# PART 2. 제거 (dropna) - 값을 만들진 않지만 표본이 달라진다
# =====================================================================
print("=" * 60)
print("[2] dropna")
print("행 제거  :", df.dropna().shape, "(76,22)")  # axis=0 기본
print("열 제거  :", df.dropna(axis=1).shape, "(250,10)")
print("how=any  :", df.dropna(how="any").shape, " how=all:", df.dropna(how="all").shape, "(250,22) <- 시간/ID가 있어 안 걸림")
print("thresh=20:", df.dropna(thresh=20).shape, "(유효값 최소 20개 = 결측 2개까지 허용 -> 162)")
print("subset   :", df.dropna(subset=[TARGET]).shape, "(정답 열만 검사 -> 250)")
# thresh 는 '결측 개수'가 아니라 '유효값 최소 개수'. how 와 thresh 는 동시에 쓰지 않는다.

# 입력열 중 결측률 40% 이상 열 제거 (정답·식별값은 계산에서 아예 제외)
miss_rate = df[feature_cols].isna().mean()
drop_cols = miss_rate[miss_rate >= 0.4].index.tolist()
print("제거 후보 열:", drop_cols, "->", df.drop(columns=drop_cols).shape, "(250,20)")

# ★ 삭제의 숨은 비용: 행수만 보지 말고 불량 비율(구성)이 변하는지 본다
def prof(name, d):
    return {"방식": name, "행수": len(d), "손실률%": round((1 - len(d) / len(df)) * 100, 1),
            "불량수": int(d[TARGET].sum()), "불량비율%": round(d[TARGET].mean() * 100, 1)}
print(pd.DataFrame([prof("원본", df), prof("기본 행제거", df.dropna()), prof("thresh20", df.dropna(thresh=20))]).to_string(index=False))
# 19.2% -> 25.0% : '결측만 없앴다'로 끝내지 말 것. 편향 확정은 못 해도 구성 변화는 보고해야 한다.

# =====================================================================
# PART 3. 대체 (fillna) - 복원이 아니라 '추정'
# =====================================================================
# 입력 측정값 = 근거 있을 때 대체 / 식별값 = 임의 배정 금지 / 정답 = 추측으로 채우지 않기
print("=" * 60)
print("[3] 대체")
ex = pd.Series([1, 2, 3, 4, 100, None])
print("평균 대체  :", ex.fillna(ex.mean()).tolist(), " (평균 22.0 - 극단값에 끌림)")
print("중앙값 대체:", ex.fillna(ex.median()).tolist(), " (중앙값 3.0)")
# 주의: 평균≈중앙값이라고 분포가 고른 건 아님 (0,0,100,100 -> 둘 다 50)

# 최빈값: 동률이면 mode() 가 여러 개
g = pd.Series(["L", "L", None, "M", "H", "L"], dtype="string")
print("최빈값:", g.mode().tolist(), "->", g.fillna(g.mode().iloc[0]).tolist(), "/ 동률:", pd.Series(["A", "B", None]).mode().tolist())

# ffill / bfill : '정렬된 같은 대상의 시계열' 전제. limit 은 칸 수(시간 아님)
sd = pd.Series([None, 73.0, None, None, 75.0])
print("ffill:", sd.ffill().tolist(), "/ limit=1:", sd.ffill(limit=1).tolist(), "/ bfill:", sd.bfill().tolist())
# 설비가 섞인 표에 통째로 ffill 하면 다른 설비의 값이 들어간다 -> 설비별로. bfill 은 '미래값' 사용이니 예측용엔 금지.

# 상수 '미상'은 식별정보를 복원하지 않는다
who = pd.Series(["1호기", None, "2호기"], dtype="string")
print("미상 표시:", who.fillna("미상").tolist(), "/ 여전히 확인 대상:", int(who.isna().sum()), "건")

# --- 실습5. 평균 vs 중앙값 대체 -------------------------------------------
col = "최대사출압"
mask = df[col].isna()
fm = df[col].fillna(df[col].mean())
fd = df[col].fillna(df[col].median())
print("\n[실습5]", col, "결측", mask.sum(), "/ 평균", round(df[col].mean(), 2), "/ 중앙값", round(df[col].median(), 2), "(60 / 1241.67 / 1238.40)")
print("대체 후 NaN:", fm.isna().sum(), fd.isna().sum(), "/ 관측값 보존:", fm[~mask].equals(df.loc[~mask, col]))

# --- 실습6. 로그: 설비별 짧은 온도 누락 처리 ------------------------------
print("=" * 60)
print("[3-2] 로그 - 설비·시간순 ffill (식별값 확인된 행만, 1칸, 2분 이내)")
lg = pd.read_csv(LOG, na_values=NA_RULES, parse_dates=["측정시각"])
unknown = lg[lg["사출기"].isna()]  # 사출기 미확인 -> 별도 보관
ok = lg[lg["사출기"].notna()].sort_values(["사출기", "측정시각"]).copy()
prev_t = ok.groupby("사출기")["측정시각"].shift(1)  # 같은 설비의 직전 시각
prev_v = ok.groupby("사출기")["배럴온도"].ffill(limit=1)  # 같은 설비의 앞값(연속 1칸)
near = (ok["측정시각"] - prev_t) <= pd.Timedelta(minutes=2)
fill_pos = ok["배럴온도"].isna() & prev_v.notna() & near
ok["온도_대체표시"] = fill_pos  # 어디를 채웠는지 반드시 기록
ok.loc[fill_pos, "배럴온도"] = prev_v[fill_pos]
print("미확인 행:", len(unknown), "/ 확인된 행:", len(ok), "/ 온도 대체:", int(fill_pos.sum()), "/ 온도 NaN 남음:", ok["배럴온도"].isna().sum(), "(1 / 15 / 3 / 0)")

# --- 실습7. 그룹(사출기)별 평균 대체: transform -----------------------------
print("=" * 60)
print("[3-3] 사출기별 평균으로 스크루속도 대체")
col = "스크루속도"
gstat = df.groupby("사출기")[col].agg(["count", "mean"])
print(gstat.round(2))
gm = df.groupby("사출기")[col].transform("mean")  # 250개, 각 행의 사출기 평균
cond = df[col].isna() & df.groupby("사출기")[col].transform("count").ge(3)  # 유효 3개 이상 그룹만
w = df.copy()
w.loc[cond, col] = gm[cond]
print("결측:", df[col].isna().sum(), "->", w[col].isna().sum(), "/ 첫 행(1호기) 대체값:", round(w.loc[0, col], 2), "(1->0 / 38.86)")
print("다른 열 결측 그대로:", int(w.isna().sum().sum()), "(474)")
# 그룹 대체가 항상 더 정확한 건 아님. 이 CSV에선 사출기별 평균 차이가 작아 '문법 확인' 수준.

# --- 실습8. 제거 vs 대체 비교 (같은 출발점) --------------------------------
print("=" * 60)
print("[3-4] 같은 출발점에서 제거 vs 중앙값 대체")
base = df.drop(columns=["최대사출속도", "감압시간"])
feats = [c for c in feature_cols if c in base.columns]
removed = base.dropna()
filled = base.copy()
filled[feats] = filled[feats].fillna(filled[feats].median())
print("제거:", len(removed), "행, 불량", round(removed[TARGET].mean() * 100, 1), "% /",
      "대체:", len(filled), "행, 불량", round(filled[TARGET].mean() * 100, 1), "%", "(110/21.8 vs 250/19.2)")
print("대체한 입력 칸:", int(base[feats].isna().sum().sum()), "(257)")
# 결과는 변수에 담는 원칙: example.fillna(0) 만 쓰면 아무 일도 안 일어난다. inplace 와 섞지 말고 재할당.

# 모델 평가와 연결할 땐: 학습/평가를 먼저 분리 -> 대체값(중앙값 등)은 '학습 데이터에서만' 계산 -> 같은 값을 평가에도 적용
ordered = df.sort_values("측정시각")
cut = int(len(ordered) * 0.8)
train, test = ordered.iloc[:cut].copy(), ordered.iloc[cut:].copy()
tv = train[feature_cols].median()
print("train/test:", len(train[feature_cols].fillna(tv)), len(test[feature_cols].fillna(tv)), "(200/50)")

# =====================================================================
# PART 4. 종합 처리 + 검증 + 저장 (실습9)
# =====================================================================
print("=" * 60)
print("[4] 종합 처리")
work = df.copy()
print("정답 결측:", work[TARGET].isna().sum(), "/ 식별·시간 결측:", int(work[ID_COLS].isna().sum().sum()))
mr = work[feature_cols].isna().mean()
drop2 = mr[mr >= 0.4].index.tolist()
work = work.drop(columns=drop2)
keep_feats = [c for c in feature_cols if c not in drop2]
na_mask = work[keep_feats].isna()  # 대체 위치 보관
medians = work[keep_feats].median()
work[keep_feats] = work[keep_feats].fillna(medians)

print("행:", len(work), "/ 제거 열:", len(drop2), "/ 남은 열:", work.shape[1], "(250 / 2 / 20)")
print("대체 칸:", int(na_mask.sum().sum()), "/ 불량 보존:", int(work[TARGET].sum()), "(257 / 48)")
removed_na = int(df[drop2].isna().sum().sum())
print("검산:", int(df.isna().sum().sum()), "=", removed_na, "+", int(na_mask.sum().sum()), "->", removed_na + int(na_mask.sum().sum()) == int(df.isna().sum().sum()))
print("관측값 보존:", work.loc[~na_mask.any(axis=1), keep_feats].equals(df.loc[~na_mask.any(axis=1), keep_feats]))

work.to_csv(os.path.join(OUT, "사출성형_처리예시.csv"), index=False, encoding="utf-8-sig")
na_mask.to_csv(os.path.join(OUT, "대체위치.csv"), index=False, encoding="utf-8-sig")
pd.DataFrame({"열": medians.index, "대체값(중앙값)": medians.values, "대체수": na_mask.sum().values}).to_csv(
    os.path.join(OUT, "처리기록.csv"), index=False, encoding="utf-8-sig")
print("저장 -> outputs/07_결측치/ (처리예시 / 대체위치 / 처리기록)")

# =====================================================================
# 치트시트
# =====================================================================
#   df.isna().sum()  /  .mean()*100  /  isna().sum(axis=1)       열별·행별 결측
#   pd.read_csv(f, na_values={"열": [값]})                         위장결측 변환(열별!)
#   df.dropna(axis=, how=, thresh=, subset=)                     제거
#   s.fillna(값) / s.median() / s.mode() / s.ffill(limit=)        대체
#   df.groupby("g")["c"].transform("mean")                       그룹 평균 대체
#   처리 순서: 확인 -> 판단(역할: 입력/식별/정답) -> 처리(copy 에서) -> 검증·기록
