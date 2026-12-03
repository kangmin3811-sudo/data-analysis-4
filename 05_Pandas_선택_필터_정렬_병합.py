# =====================================================================
# 05 단원. 데이터 선택 · 필터링 · 정렬 · 합치기   (PDF 13_01, 13_02, 13_03)
# =====================================================================
# 사용 데이터 : 주조(다이캐스팅) 로그. 한 번의 주입 = 1샷
#   샷 · 설비ID(DIE-A-01 = 다이캐스팅-라인A-1호기) · 실린더압력 · 주조압력
#   사이클타임 · 비스킷두께 · 형체력 · 품질등급(양품/주의/불량)
# =====================================================================

import os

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


SMALL = dp("13_diecasting_small_24_261110_3.csv")  # 30행 연습용
SHOT = dp("13_diecasting_shot_24_261110_2.csv")  # 200행 로그
MASTER = dp("13_diecasting_master_24_261110_1.csv")  # 설비 대장 5행

small = pd.read_csv(SMALL)
df = pd.read_csv(SHOT)
master = pd.read_csv(MASTER)

# =====================================================================
# PART 1. 열 고르기 - 대괄호 한 겹 vs 두 겹
# =====================================================================
# NumPy : arr[:, 3]            Pandas : df["형체력"]   (번호 대신 이름!)
print("=" * 60)
print("[1] 열 선택")
one = small["형체력"]  # 한 겹  -> Series (한 줄짜리)
two = small[["형체력", "실린더압력"]]  # 두 겹  -> DataFrame (바깥[]=고르기, 안쪽[]=리스트)
one_df = small[["형체력"]]  # 열 하나여도 두 겹이면 표(DataFrame)
print(type(one).__name__, type(two).__name__, type(one_df).__name__, two.shape)
# 실수 주의: 따옴표 빠짐(변수로 착각해 NameError) / 여러 열인데 대괄호 한 겹(오류)

# =====================================================================
# PART 2. loc vs iloc  ★ 이 단원의 심장
# =====================================================================
#   loc  : 라벨(이름표=인덱스값)로 선택.  슬라이스 끝 '포함'
#   iloc : 위치(0부터 순서)로 선택.      슬라이스 끝 '미포함' (파이썬 기본 규칙)
#   기억법: iloc 의 i = integer
print("=" * 60)
print("[2] loc / iloc")
print("loc[0:2]  행 수 :", len(small.loc[0:2]), "(0,1,2 -> 3줄)")
print("iloc[0:2] 행 수 :", len(small.iloc[0:2]), "(0,1 -> 2줄)")

# 정렬하면 이름표는 행을 따라 움직이고, 위치는 자리에 남아서 둘이 갈라진다
srt = small.sort_values("형체력", ascending=False)
print("정렬 후 인덱스 앞4개:", srt.index[:4].tolist())
print("loc[0]의 샷 =", srt.loc[0, "샷"], "/ iloc[0]의 샷 =", srt.iloc[0]["샷"], "<- 서로 다른 행")
re = srt.reset_index(drop=True)  # 번호표 0부터 재부여. drop=True 안 쓰면 옛 번호가 'index' 열로 남음
print("reset_index 후 :", re.loc[0, "샷"], re.iloc[0]["샷"], "<- 다시 같아짐")

# 행+열 동시 선택:  df.loc[행, 열]  /  df.iloc[행번호, 열번호]   (행 먼저!)
a = small.loc[0:4, ["실린더압력", "형체력"]]  # loc 은 끝 포함 -> 0:4 = 5줄
b = small.iloc[0:5, [2, 6]]  # iloc 은 끝 미포함 -> 0:5 = 5줄 / 열 2,6번
print("loc/iloc 같은 영역:", a.shape, b.shape, a.values.tolist() == b.values.tolist())
print("전체 행:", small.loc[:, ["실린더압력", "형체력"]].shape)  # 행 자리 ':' = 모든 행
print("열 순서(iloc용):", list(small.columns))  # 번호가 헷갈리면 columns 먼저 찍기

# ---- 실습4. 200행에서 필요한 구간만 -------------------------------------
print("[실습4]", df.shape, "/", df.loc[0:9, ["설비ID", "비스킷두께", "품질등급"]].shape, "(기대 (200,8)/(10,3))")
print(df.iloc[-5:])  # 맨 뒤 5줄을 번호로

# =====================================================================
# PART 3. 조건 필터링 (Boolean Series)
# =====================================================================
# 조건식은 '행마다 True/False 목록'만 만든다. 행을 줄이는 건 대괄호  df[조건].
print("=" * 60)
print("[3] 조건 필터링")
cond = df["비스킷두께"] >= 16
print("True 개수:", cond.sum(), "/ 전체:", len(cond), "(True=1 이라 sum 이 개수)")
print("추출 행 수:", len(df[cond]))

# ★ NaN 함정: 빈칸은 >=16 도 <16 도 False.  그러나 ~(>=16) 은 True!
lt = df["비스킷두께"] < 16
print("16이상", cond.sum(), "+ 16미만", lt.sum(), "+ 결측", df["비스킷두께"].isna().sum(), "= 200")

# 여러 조건: & (그리고) | (또는) ~ (부정).  and/or 금지, 각 조건은 반드시 괄호!
both = df[(df["비스킷두께"] >= 16) & (df["사이클타임"] >= 25)]
either = df[(df["비스킷두께"] >= 16) | (df["사이클타임"] >= 25)]
print("& :", len(both), "/ | :", len(either), "(& 가 항상 더 적다)")
print("불량 아닌 행:", len(df[~(df["품질등급"] == "불량")]))

# 표 전용 도구 3가지
print("isin    :", df["품질등급"].isin(["주의", "불량"]).sum(), "(여러 값 중 하나)")
print("between :", df["비스킷두께"].between(10, 16).sum(), "(양쪽 경계 포함!)")
print("contains:", df["설비ID"].str.contains("A").sum(), "(A라인 전체) vs ==:",
      (df["설비ID"] == "DIE-A-01").sum(), "(1호기만)")

# 문자열 쪼개기: 'DIE-A-01' -> ['DIE','A','01']
line = df["설비ID"].str.split("-").str[1]  # 라인
unit = df["설비ID"].str.split("-").str[2]  # 호기
print("라인 A/B/C:", (line == "A").sum(), (line == "B").sum(), (line == "C").sum())

# =====================================================================
# PART 4. 정렬 - sort_values
# =====================================================================
# 행이 통째로 따라 움직인다. 원본은 안 바뀐다(결과를 변수에 담아야 함).
print("=" * 60)
print("[4] 정렬")
top5 = df.sort_values("비스킷두께", ascending=False).head(5)
print("두께 상위 샷:", top5["샷"].tolist(), "(기대 198,192,43,171,197)")
print("nlargest 도 동일:", df.nlargest(5, "비스킷두께")["샷"].tolist())
multi = df.sort_values(["품질등급", "사이클타임"], ascending=[True, False])  # 가나다순!=위험도순 주의
print("다중정렬 첫 샷:", multi.iloc[0]["샷"], "(기대 200)")

# =====================================================================
# PART 5. 복사본(copy)과 새 열 만들기
# =====================================================================
# 걸러낸 결과를 고칠 거면 .copy() 먼저  (아니면 SettingWithCopyWarning)
bad = df[df["품질등급"] == "불량"].copy()
bad["위험등급"] = "높음"  # 없는 이름에 대입 = 새 열
print("=" * 60)
print("[5] 새 열:", bad.shape, "(기대 (20, 9))")

jd = df.copy()
jd["라인"] = jd["설비ID"].str.split("-").str[1]
jd.loc[jd["비스킷두께"] >= 16, "두께판정"] = "두꺼움"  # 조건 맞는 행만 채워짐, 나머지 NaN
jd["여유형체력"] = jd["형체력"] - 250  # 열끼리/숫자와 계산
print("두께판정 채워진 수:", jd["두께판정"].notna().sum(), "(기대 74)")

# ---- 실습5. 점검표 --------------------------------------------------------
rep = df[(df["품질등급"] != "양품") & (df["비스킷두께"] >= 16)].sort_values("비스킷두께", ascending=False)
print("[실습5]", len(rep), "줄 (기대 25)")
print(rep[["샷", "비스킷두께", "품질등급"]].head(5).to_string(index=False))

# =====================================================================
# PART 6. 표 합치기 - merge(옆으로) vs concat(아래로)
# =====================================================================
# 키 열(두 표에 공통인 칸) = 설비ID.  SQL 의 JOIN.
print("=" * 60)
print("[6] merge")
print("공통 칸:", set(df.columns) & set(master.columns))
m_inner = df.merge(master, on="설비ID")  # 기본 inner: 양쪽에 다 있는 키만 -> 조용히 행이 사라짐!
m_left = df.merge(master, on="설비ID", how="left")  # 왼쪽 전부 유지 (분석 기본값)
m_outer = df.merge(master, on="설비ID", how="outer")  # 양쪽 전부
print("inner/left/outer:", m_inner.shape, m_left.shape, m_outer.shape, "(기대 185/200/201)")
print("열 수 = 8 + 5 - 1(키는 한 번만) = 12")
print("짝 못 찾은 줄:", m_left["라인"].isna().sum(), "->", m_left[m_left["라인"].isna()]["설비ID"].unique())
print("로그에 없는 설비(outer 로만 보임):", m_outer[m_outer["샷"].isna()]["설비ID"].tolist())

# 합친 뒤 행이 '늘면' 오른쪽 표에 키 중복이 있다는 뜻
dup = master.iloc[[0, 0, 1, 2, 3, 4]]
print("키 중복 시:", df.merge(dup, on="설비ID").shape, "(185 -> 248) / len vs nunique:", len(dup), dup["설비ID"].nunique())
# 합치기 전후 3줄 점검: 원본 행수 / 키 중복 여부 / 합친 뒤 행수

print("\n[concat] 위아래 쌓기")
p1 = df.iloc[:100].reset_index(drop=True)
p2 = df.iloc[100:].reset_index(drop=True)
st = pd.concat([p1, p2])  # 번호가 겹침 (0이 2줄)
rn = pd.concat([p1, p2], ignore_index=True)  # 번호 재부여
print(st.shape, "0번 개수:", len(st.loc[[0]]), "/ 재번호 마지막:", rn.index[-1], "(기대 199)")
# 칸이 다르면 오류가 아니라 '조용히 빈칸' -> concat 뒤엔 칸 수와 NaN 을 본다
short = p2[["샷", "설비ID", "실린더압력", "주조압력", "사이클타임", "비스킷두께", "품질등급"]]
mc = pd.concat([p1, short], ignore_index=True)
print("형체력 NaN:", mc["형체력"].isna().sum(), "(원래 6 + 100 = 106)")
# 판단기준: 칸을 더하려면 merge / 줄을 더하려면 concat.  merge 뒤엔 행수, concat 뒤엔 칸수.

# ---- 실습4(13_03). 라인 정보 붙인 점검표 ---------------------------------
chk = m_left[m_left["라인"].notna()]
chk = chk[chk["품질등급"] != "양품"].sort_values("비스킷두께", ascending=False)
print("\n[종합] 라인 붙은 줄 185 중 양품 아닌 줄:", len(chk), "(기대 34)")
print(chk[["샷", "설비ID", "라인", "비스킷두께", "품질등급"]].head(5).to_string(index=False))

# =====================================================================
# 치트시트
# =====================================================================
#   df["열"] / df[["열1","열2"]]          열 선택 (Series / DataFrame)
#   df.loc[행라벨, 열이름]  (끝 포함)    df.iloc[행번호, 열번호]  (끝 미포함)
#   df[(A) & (B)]  |  ~  isin  between  str.contains  str.split
#   df.sort_values(["a","b"], ascending=[True,False])  /  nlargest(n, "열")
#   df.merge(other, on="키", how="left")  /  pd.concat([a,b], ignore_index=True)
