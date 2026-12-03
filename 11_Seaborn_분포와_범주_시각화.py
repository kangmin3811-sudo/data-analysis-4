# =====================================================================
# 11 단원. Seaborn 기초 - 분포와 범주 시각화   (PDF 18_01)
# =====================================================================
# Matplotlib = 강력하지만 손이 많이 간다.  Seaborn = 적은 코드로 통계 그래프를 깔끔하게.
#   장점 3: ① 함수 하나로 완성 ② DataFrame 을 그대로 입력 ③ 분포·박스플롯·heatmap 기본 제공
#   Seaborn 은 Matplotlib 위에서 동작 -> 둘은 한 팀:
#     sns 로 본체 그리기 -> plt 로 제목·축 이름 -> plt.show   (오늘 모든 그래프의 공통 패턴)
# 실행 : pip install seaborn pandas matplotlib
# =====================================================================

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

import viz_data as vd

sns.set_theme(style="whitegrid")  # 테마는 그날 작업 맨 처음 '한 번만'. (발표용 큰 글자: context="talk")
vd.setup()  # ★ set_theme 뒤에 한글 폰트 설정 (set_theme 이 폰트를 덮어쓸 수 있음). 또는 import koreanize_matplotlib
OUT = vd.out_dir("11_Seaborn_분포_범주")

df = vd.equipment_sensor()  # 18_열처리.csv 297행 7열 (숫자5: 소입로온도·제어출력·건조출력·세정기·CP값 / 범주2: 라인·판정)
# (PDF 의 equipment_sensor 대응: 설비라인->라인, 양품/불량->정상/이상, 전류->제어출력 ...)
print(df.shape, "(297, 7)")
print(df.head(3))
print("결측:", df.isna().sum()[lambda s: s > 0].to_dict() or "없음")

# 컬럼 종류가 그래프를 결정한다:  숫자형 -> 분포 그래프 / 범주형 -> 개수·평균 막대(countplot·barplot)

# =====================================================================
# PART 1. 분포 - histplot
# =====================================================================
# 분포 = 값들이 어느 구간에 얼마나 모여 있나.  '정상 분포'를 알아야 이상 신호를 알아챈다.
#   (소입로온도가 보통 859~860 근처에 모인다는 걸 알면, 869 가 찍혔을 때 드문 값임을 판단)
# 히스토그램 원리: ① 범위를 같은 너비 구간으로 쪼갬 ② 구간별 개수 세기 ③ 개수만큼 막대 높이
# 히스토그램(숫자 하나의 분포, 막대가 붙어 있음) vs 막대그래프(떨어진 범주의 크기, 막대가 떨어져 있음)
sns.histplot(data=df, x="소입로온도")  # x 에는 반드시 '숫자형'. 컬럼명은 따옴표, df.columns 로 철자 확인
plt.title("소입로온도 분포")
plt.xlabel("소입로온도(℃)")
vd.finish(f"{OUT}/01_histplot_기본.png")  # sns 본체 -> plt 라벨 -> show(마침표)

# bins = 구간 수 (정답 없음). 300개 데이터는 보통 15~30이 무난. 직접 바꿔 가며 가장 잘 보이는 값을 찾는다.
# kde=True = 막대 위 부드러운 분포 곡선. 봉우리가 둘이면 서로 다른 두 집단이 섞였을 수 있다.
#   (곡선은 '추정'이라 실제 없는 구간까지 이어질 수 있음 -> 정확한 개수는 막대로)
for b in [10, 20, 40]:  # 실습2
    sns.histplot(data=df, x="제어출력", bins=b, kde=True)
    plt.title(f"제어출력 분포 bins={b}")
    vd.finish(f"{OUT}/02_bins{b}.png")

# hue = 그룹별로 색을 나눠 겹쳐 그리기 (정상/이상). hue 에는 '몇 가지로 딱 나뉘는' 범주만!
#   연속 숫자(소입로온도)를 hue 로 쓰면 색이 수백 가지가 된다.
#   이상 분포가 정상보다 오른쪽에 치우치면 그 센서가 고장 신호일 단서.
sns.histplot(data=df, x="소입로온도", hue="판정", kde=True)  # 실습3
plt.title("판정별 소입로온도 분포")
plt.xlabel("소입로온도(℃)")
vd.finish(f"{OUT}/03_hue_판정별.png")

# 분포 해석 3가지(매번 체크리스트):  중심(막대 가장 높은 곳) / 퍼짐(좁으면 안정) / 치우침(꼬리가 길면 극단값)
print("소입로온도 평균", round(df["소입로온도"].mean(), 1), "/ 중앙값", round(df["소입로온도"].median(), 1))

# 실습4. 여러 센서 분포를 반복문으로 한눈에
for col, unit in [("소입로온도", "℃"), ("건조출력", ""), ("제어출력", "%")]:
    sns.histplot(data=df, x=col, bins=20, kde=True)
    plt.title(f"{col} 분포")
    plt.xlabel(f"{col}({unit})" if unit else col)
    vd.finish(f"{OUT}/04_분포_{col}.png")

# =====================================================================
# PART 2. 박스플롯 - 분포 요약 + 이상치 표시를 동시에
# =====================================================================
# 히스토그램은 분포는 보여줘도 '정상 범위'를 딱 잘라 말하기 애매 -> 박스플롯이 보완.
# 읽는 법 4부분:
#   상자      = Q1~Q3 (가운데 50%, 길면 넓게 퍼짐)    중앙값선 = 상자 안 가로선
#   수염      = 정상값의 끝 (Q1-1.5·IQR ~ Q3+1.5·IQR)   이상치점 = 수염 밖 점 (08단원 IQR 규칙과 동일!)
# 중앙값이 대표값으로 더 믿을 만한 이유(예시): 2.0 2.1 2.2 2.3 8.0 -> 평균 3.3 / 중앙값 2.2
v = pd.Series([2.0, 2.1, 2.2, 2.3, 8.0])
print("평균", v.mean(), "/ 중앙값", v.median())

# 단일 센서: y 에 숫자 컬럼 (사분위수를 직접 계산할 필요 없음. 결측은 자동 제외)
sns.boxplot(data=df, y="제어출력")  # 실습5
plt.title("제어출력 박스플롯")
plt.ylabel("제어출력(%)")
vd.finish(f"{OUT}/05_boxplot_단일.png")

# 이상치 개수를 숫자로 검산 (박스플롯의 점과 같아야 한다)
q1, q3 = df["건조출력"].quantile([0.25, 0.75])
iqr = q3 - q1
upper = q3 + 1.5 * iqr
print("건조출력 Q1", round(q1, 2), "Q3", round(q3, 2), "상한", round(upper, 2), "-> 이상치", int((df["건조출력"] > upper).sum()), "개")

# 범주별 박스플롯: x 에 범주, y 에 숫자 -> 그룹별 상자를 나란히 (우선순위 정하기: 이상치가 많은 라인부터 점검)
sns.boxplot(data=df, x="라인", y="건조출력")
plt.title("라인별 건조출력 분포")
vd.finish(f"{OUT}/06_boxplot_라인별.png")

# hue 까지: 라인 x 판정 이중 비교. 라인과 무관하게 '반복되는' 패턴만 믿을 만한 신호 (한두 군데는 우연).
sns.boxplot(data=df, x="라인", y="소입로온도", hue="판정")  # 실습6
plt.title("라인별·판정별 소입로온도 비교")
vd.finish(f"{OUT}/07_boxplot_라인_판정.png")

# =====================================================================
# PART 3. 범주형 - countplot(개수) vs barplot(평균)
# =====================================================================
# 질문이 '몇 개인가' -> countplot (x 만)     /  '평균이 얼마인가' -> barplot (x 와 y)
# 생김새는 같은 막대라 결과만으론 구분 불가 -> 코드 쓸 때 의도를 분명히
#   (라인별 건조출력을 보려는데 countplot 을 쓰면 건조출력 값은 무시되고 개수만 센다)
sns.countplot(data=df, x="라인")  # 주간 100 / 야간 99 / 특근 98 자동 집계
plt.title("라인별 데이터 개수")
vd.finish(f"{OUT}/08_countplot.png")
print(df["라인"].value_counts().to_dict(), "/ 판정:", df["판정"].value_counts().to_dict(), "<- 불균형이 바로 보임")

# 색 바꾸기 (seaborn 최신 규칙): palette 단독 사용은 경고(0.14에서 제거 예정).
#   색만 바꾸려면  hue=x 와 같은 컬럼 + legend=False  (가로축이 이미 알려주니 범례는 끔)
#   기준으로 색을 나누려면 hue=다른 컬럼(판정) + 범례 유지
sns.countplot(data=df, x="라인", hue="라인", palette="Set2", legend=False)  # 실습7
plt.title("라인별 데이터 개수(색 지정)")
vd.finish(f"{OUT}/09_countplot_색.png")

sns.barplot(data=df, x="라인", y="제어출력", hue="라인", palette="pastel", legend=False)
plt.title("라인별 평균 제어출력")  # 막대 높이 = 평균, 검은 선 = 신뢰구간(오차)
vd.finish(f"{OUT}/10_barplot_평균.png")

# 실습8. 라인별 정상/이상 개수 + 표
sns.countplot(data=df, x="라인", hue="판정")
plt.title("라인별 정상·이상 개수")
vd.finish(f"{OUT}/11_countplot_hue.png")
표 = df.groupby(["라인", "판정"], observed=True).size().unstack(fill_value=0)
표["이상률(%)"] = (표["이상"] / (표["이상"] + 표["정상"]) * 100).round(1)  # 개수만 말고 비율도
print(표)

print("저장 완료 ->", OUT)

# =====================================================================
# 치트시트
# =====================================================================
#   sns.set_theme(style="whitegrid") ; plt.rcParams['font.family']='Malgun Gothic'
#   sns.histplot(data=df, x="열", bins=20, kde=True, hue="범주")     숫자 하나의 분포
#   sns.boxplot(data=df, y="열")  /  (x="범주", y="열", hue="범주2")   요약 + 이상치
#   sns.countplot(data=df, x="범주")                                 범주별 개수
#   sns.barplot(data=df, x="범주", y="숫자")                         범주별 평균
#   마무리: plt.title / plt.xlabel / plt.ylabel -> plt.savefig -> plt.show
