# =====================================================================
# 04 단원. Pandas 입문 - 표를 불러와서 "첫 탐색"까지   (PDF 12_01, 12_02)
# =====================================================================
# 이 단원 흐름:  불러오기(read_csv) -> 미리보기(head/tail) -> 구조(shape/info) -> 통계(describe)
# 새 데이터를 만나면 늘 이 4단계. 베테랑도 똑같이 한다.
#
# 사용 데이터 : 지하철 공기압축기(MetroPT-3)  200행 x 7열
#   측정시각 · 압축압력 · 배출압력 · 저장압력 · 오일온도 · 모터전류 · 가동상태
#   (가동/정지가 번갈아 나옴 -> 모터전류가 0 근처 / 4 근처 두 덩어리)
# 실행 : pip install pandas numpy  ->  python 04_Pandas_입문과_데이터탐색.py
# =====================================================================

import os

import numpy as np
import pandas as pd  # np 와 같은 '별명' 약속. pd 로 쓰는 게 전세계 관례


def dp(name):
    """실행 위치가 어디든 data 폴더를 찾아 주는 도우미 (01~03 단원과 같은 함수)"""
    here = os.path.dirname(os.path.abspath(__file__))
    for c in (
        os.path.join("data", name),
        os.path.join(here, "data", name),
        os.path.join(here, "..", "data", name),
    ):
        if os.path.exists(c):
            return c
    return os.path.join("data", name)


COMP = dp("12_metro_compressor.csv")  # 쉼표(,) 구분 / 오일온도에 빈칸 1개
SEMI = dp("12_metro_compressor_semicolon.csv")  # 세미콜론(;) 구분
DIGI = dp("12_metro_digita.csv")  # 디지털 신호(0/1) 120행 4열 (파일명 오타 그대로)
SMALL = dp("12_metro_small.csv")  # 30행짜리 연습용


# =====================================================================
# 0. Pandas 의 두 그릇 - Series 와 DataFrame
# =====================================================================
# Series    = 표의 "한 열" (값 + 인덱스 번호표)
# DataFrame = Series 여러 개가 옆으로 모인 "표 전체"  (엑셀 시트 한 장)
# 관례상 DataFrame 변수는 df 라고 쓴다. 파일이 여러 개면 df_comp, df_dig 처럼 구분.
#
# 용어 3개:  행(row)=가로 한 줄=한 시점의 기록 / 열(column)=세로 한 칸=측정항목 /
#           인덱스(index)=맨 왼쪽 행 번호표 (0부터)
print("=" * 60)
print("[0] Series 와 DataFrame")
s = pd.Series([51.3, 56.8, 55.7], name="오일온도")
print(s)  # 왼쪽 0,1,2 = 인덱스, 오른쪽 = 값
print("type:", type(s).__name__)


# =====================================================================
# 1. 불러오기 - read_csv  (08 파트 csv 모듈, 11 파트 genfromtxt 와 비교)
# =====================================================================
# csv 모듈  : 한 줄씩 리스트 / 헤더 직접 제거 / float 변환 직접
# NumPy     : 숫자 열만 / 열 이름 없음
# Pandas    : 한 줄이면 끝. 열 이름 + 글자 열 + 빈칸(NaN) 처리까지 자동
print("=" * 60)
print("[1] read_csv 기본")
df = pd.read_csv(COMP)
print(df.head(3))

# 같은 열(오일온도)을 세 가지 방법으로 읽기  -> 결과는 같은 200개
import csv

oil_csv = []
with open(COMP, encoding="utf-8") as f:
    reader = csv.reader(f)
    next(reader)  # 헤더를 직접 걷어냄
    for row in reader:
        oil_csv.append(float(row[4]) if row[4] else None)  # 빈칸은 None
oil_np = np.genfromtxt(COMP, delimiter=",", skip_header=1, usecols=4)  # 빈칸은 nan
oil_pd = pd.read_csv(COMP)["오일온도"]  # 열 번호 대신 '이름'
print("세 방법의 길이:", len(oil_csv), len(oil_np), len(oil_pd))
# 정리) 표로 분석할 일이면 pandas. 한 줄 읽고 버리는 거대 로그면 csv 모듈.

# ---- 실습1. 불러와서 크기와 앞부분 확인 -------------------------------
print("\n[실습1] shape =", df.shape, " (기대: (200, 7))")
# 오일온도 열 한 자리가 비어 있음 -> head() 에서 NaN 으로 보인다.


# =====================================================================
# 2. read_csv 옵션 4총사:  sep · encoding · usecols · nrows
# =====================================================================
#  delimiter -> sep 로 이름만 바뀜 / encoding 그대로 / usecols 그대로
#  단, usecols 에 '열 번호' 대신 '열 이름'을 넣는다 (몇 번째인지 안 세도 됨)
print("=" * 60)
print("[2] read_csv 옵션")

pick = pd.read_csv(COMP, usecols=["측정시각", "오일온도", "모터전류"])
print("usecols :", pick.shape, "(기대 (200, 3))")
top20 = pd.read_csv(COMP, nrows=20)  # 앞 20행만
print("nrows   :", top20.shape, "(기대 (20, 7))")

# 구분자가 안 맞으면?  값이 한 칸에 뭉침 -> shape 의 열이 1 이면 거의 100% 구분자 문제
bad = pd.read_csv(SEMI)
good = pd.read_csv(SEMI, sep=";", encoding="utf-8")
print("sep 없이:", bad.shape, "/ sep=';':", good.shape, "(기대 (200,1) -> (200,7))")

# ---- 실습4. 옵션을 한 번에 --------------------------------------------
combo = pd.read_csv(
    SEMI,
    sep=";",
    encoding="utf-8",
    usecols=["측정시각", "오일온도", "모터전류"],
    nrows=50,
)
print("[실습4] 옵션 종합:", combo.shape, "(기대 (50, 3))")

# 엑셀도 거의 똑같다 (시트 이름만 추가):  pd.read_excel("파일.xlsx", sheet_name="2월")
# 결과 저장:  index=False(번호 저장 안 함), utf-8-sig(엑셀에서 한글 안 깨짐)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs", "04_Pandas_입문")
os.makedirs(OUT, exist_ok=True)
pick.to_csv(os.path.join(OUT, "out_selected.csv"), index=False, encoding="utf-8-sig")
print("저장 완료 ->", "outputs/04_Pandas_입문/out_selected.csv")


# =====================================================================
# 3. 미리보기 - head() / tail()
# =====================================================================
# 읽자마자 가장 먼저 치는 명령. 열 이름이 맞는지, 값이 칸에 맞는지, NaN 이 있는지 본다.
print("=" * 60)
print("[3] head / tail")
print(df.head())  # 기본 앞 5줄 ( .py 에서는 print 필요. Jupyter 는 변수명만 써도 출력)
print(df.tail(3))  # 뒤 3줄. 마지막 인덱스 199 -> 전체 200줄 짐작
# 앞만 보면 뒤가 깨졌는지 모른다 -> head 와 tail 은 '짝'
# NaN != 0 :  0 은 "측정했더니 0", NaN 은 "측정 자체가 없음"
print("앞 5줄 중 NaN 위치(오일온도):", df.head()["오일온도"].isna().tolist())


# =====================================================================
# 4. 구조 파악 - shape · columns · index · dtypes · info
# =====================================================================
# shape/columns/index/dtypes 는 '속성'이라 괄호 없음.   head()/info()/describe() 는 괄호 필요.
print("=" * 60)
print("[4] 구조")
print("shape  :", df.shape)  # (행, 열)  - 행 먼저! pandas 전체 공통
print("columns:", df.columns.tolist())  # 철자 1글자/공백만 달라도 열을 못 찾음
print("index  :", df.index)  # RangeIndex(0~199) - read_csv 가 붙여 준 번호
print(df.dtypes)  # int64 정수 / float64 소수 / object(str) 글자  -> 90% 해결

# 자료형이 왜 중요한가
#  - 숫자 열에 '-' 같은 글자가 섞이면 통째로 글자(object)로 읽혀 평균 계산 불가
#  - '001' 같은 코드가 숫자로 읽히면 1 이 되어 앞자리 0 이 영구 소실 (되돌릴 수 없음)
#    -> 설비번호/우편번호/제품코드는 읽을 때부터 dtype={"열": str} 로 막는다
d1 = pd.read_csv(DIGI, encoding="utf-8-sig")
print("\n디지털 신호 파일:", d1.shape, d1.dtypes.tolist())
d2 = pd.read_csv(DIGI, encoding="utf-8-sig", dtype={"압축기": str})
print("dtype 지정 전/후:", d1["압축기"].dtype, "->", d2["압축기"].dtype)

# info() = shape + columns + dtypes + 결측까지 한 번에
print("\n[info]")
df.info()
# 읽는 법: 'RangeIndex: 200 entries' = 전체 행 수.  각 열의 Non-Null Count 가 200 보다
#          작으면 그 차이가 결측 개수  (오일온도 199 -> 결측 1건)
print("결측 개수 = 200 - 199 =", df["오일온도"].isna().sum())


# =====================================================================
# 5. 통계 미리보기 - describe()
# =====================================================================
# 숫자 열 전부의 count/mean/std/min/25%/50%/75%/max 를 한 번에.
print("=" * 60)
print("[5] describe")
print(df.describe().round(2))

# 평균과 중앙값(50%)이 크게 어긋나면 -> 이상 신호 또는 '두 상태가 섞여 있다'는 신호
print("\n모터전류  평균:", round(df["모터전류"].mean(), 2), " 중앙값:", round(df["모터전류"].median(), 2))
# 평균 2.06 vs 중앙값 0.04 ?  -> 가동(4.25)과 정지(0.04)가 섞여서 '존재하지 않는 값'이 평균이 됨
state = df["가동상태"].values  # 필요한 열만 NumPy 배열로 꺼내 파고드는 것이 실무 순서
cur = df["모터전류"].values
print("가동일 때 평균:", round(float(np.mean(cur[state == "가동"])), 2), "(기대 4.25)")
print("정지일 때 평균:", round(float(np.mean(cur[state == "정지"])), 2), "(기대 0.04)")
# 교훈) 도메인 지식이 없으면 '0 근처가 절반'을 오류로 보고 멀쩡한 데이터를 버린다.

# ---- 연속형 vs 디지털 비교 (실습5) --------------------------------------
print("\n[실습5] 성격이 다른 두 파일 비교")
print("압축기 :", df.shape, "결측", int(df.isna().sum().sum()))
print("디지털 :", d1.shape, "결측", int(d1.isna().sum().sum()))
vals, cnts = np.unique(d1["저압스위치"], return_counts=True)
print("저압스위치 값/개수:", vals, cnts, "-> 120줄 내내 0 = 상태변화 판단 정보 없음")
# 결측이 없다고 좋은 데이터는 아님!


# =====================================================================
# 6. 첫 탐색 리포트 (실습6)  head -> shape -> info -> describe -> 해석
# =====================================================================
print("=" * 60)
print("[6] 탐색 리포트 - 12_metro_small.csv")
sm = pd.read_csv(SMALL)
print("① 크기      :", sm.shape, "(기대 (30, 7))")
print("② 결측 열   :", sm.isna().sum()[lambda x: x > 0].to_dict(), "(오일온도 1건)")
print("③ 모터전류  : 평균", round(sm["모터전류"].mean(), 2), "/ 중앙값", round(sm["모터전류"].median(), 2))
print("④ 해석      : 평균과 중앙값 차이가 큼 -> 가동/정지 두 상태가 섞여 있음. 다음엔 가동상태별로 나눠 본다.")

# =====================================================================
# 정리 - 오늘의 치트시트
# =====================================================================
#   pd.read_csv(path, sep=, encoding=, usecols=[...], nrows=, dtype={...})
#   df.head(n) / df.tail(n)          앞/뒤 n줄
#   df.shape / df.columns / df.index / df.dtypes   (속성: 괄호 X)
#   df.info()                        구조 + 결측 한눈에
#   df.describe()                    숫자 열 통계 요약
#   df.to_csv(path, index=False, encoding="utf-8-sig")
