# =====================================================================
# 12 단원. Seaborn - 관계 분석(산점도·상관·heatmap)과 시각화 리포트   (PDF 18_02)
# =====================================================================
# 단변량(한 센서씩) -> 이변량(두 센서가 '함께' 어떻게 움직이나)으로 시야 확장.
#   평소 함께 움직이던 값이 따로 놀기 시작하는 순간 = 이상 신호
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
OUT = vd.out_dir("12_Seaborn_관계_리포트")
df = vd.equipment_sensor()  # 18_열처리.csv (라인·소입로온도·제어출력·건조출력·세정기·CP값·판정)

# =====================================================================
# PART 1. 산점도 - scatterplot
# =====================================================================
# 측정값 하나 = 점 하나. 소입로온도 80, 건조출력 3.0 -> (80, 3.0) 위치. 점들의 '전체 모양'에서 관계를 읽는다.
#   ↗ 양의 관계 / ● 둥글게 흩어짐 = 관계 없음 / ↘ 음의 관계   + 빽빽할수록 강한 관계
# histplot 은 x 하나였지만 scatterplot 은 x, y '둘 다 숫자형'.  원인=x, 결과=y 가 관행.
# 라인 같은 범주를 x 에 넣으면 세로줄 몇 개만 생겨 못 읽는다 -> 범주는 hue 자리에!
sns.scatterplot(data=df, x="소입로온도", y="제어출력", alpha=0.5)  # 실습1 (alpha: 겹치면 반투명 -> 밀도)
plt.title("소입로온도와 제어출력의 관계")
plt.xlabel("소입로온도(℃)")
plt.ylabel("제어출력(%)")
vd.finish(f"{OUT}/01_scatter_소입로온도제어출력.png")

# hue 로 정상/이상 색 구분 -> 이상이 몰리는 영역 = '위험 구간' (고장 예측의 첫 단서)
sns.scatterplot(data=df, x="소입로온도", y="제어출력", hue="판정")  # 실습2
plt.title("판정별 소입로온도-제어출력 관계")
vd.finish(f"{OUT}/02_scatter_hue.png")

# =====================================================================
# PART 2. 상관계수 - 관계를 -1 ~ +1 숫자 하나로
# =====================================================================
#   부호 = 방향(+ 같이 오름 / - 반대로)   크기 = 강도(1에 가까울수록 강함)
#   수업 기준:  |r|>=0.7 강함 / 0.4~0.7 중간 / 0.2~0.4 약함
#   ★ 상관 != 인과.  상관이 높다고 한 변수가 다른 변수의 원인은 아니다 (숨은 제3요인).
corr = df.corr(numeric_only=True)  # 글자형(라인·판정) 자동 제외. 5개 변수 -> 10쌍을 한 번에
print(corr.round(2))
#  상관행렬 2규칙: 대각선은 항상 1(자기 자신), 위아래 대칭(소입로온도-제어출력 = 제어출력-소입로온도) -> 절반만 보면 됨

# heatmap = 상관행렬을 색으로 칠한 그래프 (사람은 숫자 비교에 약하고 색 인지에 강하다)
#   ★ 원본 df 가 아니라 '상관행렬(corr)'을 통째로 넣는다 (입문자가 가장 헷갈리는 곳)
#   annot=True + fmt=".2f" : 칸에 숫자(소수 둘째 자리)    -> 거의 항상 한 세트
#   cmap="coolwarm" + center=0 : 빨강=양, 파랑=음, 흰색=관계 없음 (center 가 빠지면 약한 음도 진하게 보여 오해)
plt.figure(figsize=(8, 6))  # 변수가 많으면 칸이 작아지니 figsize 키우기
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0)
plt.title("센서 상관관계")
vd.finish(f"{OUT}/03_heatmap.png")

for a, b in [("소입로온도", "제어출력"), ("소입로온도", "건조출력"), ("소입로온도", "세정기")]:  # 실습3
    print(f"{a}-{b}: {df[a].corr(df[b]):.2f}")
# 이 데이터: 소입로온도-제어출력만 강한 음의 관계(r≈-0.74), 나머지 쌍은 0 에 가까운 흰색 칸 = 뚜렷한 관계 없음
#   (음의 관계 = 소입로 온도가 낮을수록 제어출력(가열 쪽 출력)이 높은 경향. 원인 판단은 현장 확인 필요)

# 그래프 선택 치트시트 (두 기준: 무엇을 볼까 + 어떤 데이터인가)
#   분포 모양(숫자1) histplot / 요약·이상치(숫자1) boxplot / 범주별 개수 countplot
#   범주별 평균 barplot / 두 변수 관계(숫자2) scatterplot / 여러 변수 관계 heatmap

# =====================================================================
# PART 3. 시각화 리포트 (EDA)
# =====================================================================
# EDA(탐색적 분석) = 그래프로 분포·이상치·관계를 탐색.  좋은 리포트 = 그래프 수가 아니라 '메시지'의 명확함.
# 구성 순서(큰 그림 -> 세부):  ① 전체 파악(countplot) -> ② 한 변수씩 분포(histplot·boxplot)
#                             -> ③ 범주별 비교(boxplot hue·barplot) -> ④ 변수 관계(scatter·heatmap)
# 모든 그래프: 제목 + 가로/세로축 이름 + 단위.  '소입로온도 분포'보다 '소입로온도 분포 - 정상 범위 확인'처럼 목적까지.
# 보는 사람 생각하기: 설비 담당자 -> boxplot·산점도(이상치/위험구간) / 경영진 -> barplot·countplot(라인별 이상)

# subplots : fig, axes = plt.subplots(행, 열) -> 각 그래프에 ax=axes[i] 로 '자리 지정'
fig, axes = plt.subplots(1, 3, figsize=(15, 4))  # 실습4: 개수 · 분포 · 박스플롯
sns.countplot(data=df, x="라인", hue="라인", palette="Set2", legend=False, ax=axes[0])
axes[0].set_title("라인별 개수")  # 칸 제목은 ax.set_title (전체 제목은 plt.suptitle)
sns.histplot(data=df, x="소입로온도", bins=20, kde=True, ax=axes[1])
axes[1].set_title("소입로온도 분포")
sns.boxplot(data=df, y="건조출력", ax=axes[2])
axes[2].set_title("건조출력 박스플롯")
plt.tight_layout()  # 안 하면 그래프끼리 붙어 제목이 겹친다. 습관처럼 마지막에
vd.finish(f"{OUT}/04_리포트_3칸.png")

fig, axes = plt.subplots(1, 2, figsize=(14, 5))  # 실습5: 관계 두 가지
sns.scatterplot(data=df, x="소입로온도", y="제어출력", hue="판정", ax=axes[0])
axes[0].set_title("판정별 소입로온도-제어출력")
sns.heatmap(df.corr(numeric_only=True), annot=True, fmt=".2f", cmap="coolwarm", center=0, ax=axes[1])
axes[1].set_title("센서 상관 heatmap")
plt.tight_layout()
vd.finish(f"{OUT}/05_리포트_관계.png")

fig, axes = plt.subplots(2, 2, figsize=(14, 10))  # 실습6: 2x2 통합 리포트 (axes[행][열])
sns.histplot(data=df, x="소입로온도", bins=20, kde=True, ax=axes[0][0])
sns.boxplot(data=df, x="라인", y="건조출력", ax=axes[0][1])
sns.scatterplot(data=df, x="소입로온도", y="제어출력", hue="판정", ax=axes[1][0])
sns.heatmap(df.corr(numeric_only=True), annot=True, fmt=".2f", cmap="coolwarm", center=0, ax=axes[1][1])
plt.tight_layout()
vd.finish(f"{OUT}/06_시각화_리포트.png")  # savefig 는 show 보다 먼저. dpi=선명도, bbox_inches="tight"=여백 제거
# 저장 형식: png(리포트·글자 또렷) / jpg(용량 작음) / pdf(인쇄·벡터)

# =====================================================================
# 발견을 문장으로: 사실 -> 의미 -> 행동 (그래프만 있는 리포트는 반쪽)
# =====================================================================
q1, q3 = df["건조출력"].quantile([0.25, 0.75])
n_out = int((df["건조출력"] > q3 + 1.5 * (q3 - q1)).sum())
r = df["소입로온도"].corr(df["제어출력"])
print(f"""
[리포트 문장 예시]
 사실 : 건조출력에서 이상치 {n_out}개 발견. 소입로온도-제어출력 상관 r={r:.2f}.
 의미 : 일부 측정에서 건조출력이 정상 범위를 벗어남. 소입로온도와 제어출력은 {"함께 높아지는" if r > 0 else "반대로 움직이는"} 경향(r={r:.2f}).
 행동 : 건조출력 이상치 시점의 공정 기록을 우선 확인.
[단정하지 않기 - 그래프가 실제 보여준 것만]
 X "소입로온도가 제어출력의 원인이다"        -> O "소입로온도와 제어출력은 반대로 움직이는 경향(r 이 음수일 때)"
 X "이 설비는 고장이다"            -> O "이 시점의 건조출력이 정상 범위 밖"
 X "고온은 반드시 이상을 만든다"   -> O "고온 영역에 이상이 몰림"
""")
print("저장 완료 ->", OUT)

# =====================================================================
# 치트시트
# =====================================================================
#   sns.scatterplot(data=df, x=, y=, hue="범주", alpha=0.5)
#   corr = df.corr(numeric_only=True)
#   sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0)   ← corr 를 넣는다!
#   fig, axes = plt.subplots(행, 열, figsize=(..)) ; sns.xxx(..., ax=axes[i]) ; plt.tight_layout()
#   plt.savefig("리포트.png", dpi=150, bbox_inches="tight") -> plt.show()
