# =====================================================================
# 10 단원. Matplotlib - 막대 · 히스토그램 · 산점도 · subplot 리포트   (PDF 17_02)
# =====================================================================
# 질문에 따라 그래프가 달라진다 (데이터 생김새가 아니라 '무엇을 알고 싶은가'):
#   시간 변화 -> 선(plot)   /  항목 비교 -> 막대(bar)
#   값의 분포 -> 히스토그램(hist)  /  두 값의 관계 -> 산점도(scatter)
# =====================================================================

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import viz_data as vd

vd.setup()
OUT = vd.out_dir("10_막대_히스토그램_산점도")
df = vd.equipment_small()  # 17_열처리.csv : 측정시각·배치(로트A/B/C)·온도·OP값·CP값·상태(정상/승온)
# (PDF 대응: 설비명->배치, 진동->OP값, 소음->CP값, 상태 점검->승온)

# =====================================================================
# PART 1. 막대 그래프 - 서로 떨어진 '범주'를 비교
# =====================================================================
# plot 과 거의 같은 방식, 첫 자리에 항목 이름. 항목 수 = 값 수 (같아야 함)
plt.bar(["로트A", "로트B", "로트C"], [64, 70, 77])
vd.finish(f"{OUT}/01_bar_기본.png")

# color : 색 하나면 모두 같은 색 / 리스트면 막대마다 다른 색 (문제 항목만 빨강으로 강조)
# width : 기본 0.8. 작게 하면 가늘어짐
plt.bar(["로트A", "로트B", "로트C"], [64, 70, 77], color=["blue", "blue", "red"], width=0.5)
vd.finish(f"{OUT}/02_bar_색_너비.png")

# 가로 막대 barh : 항목 이름이 길거나 많을 때(순위표). 값이 가로로 늘어나므로 단위는 xlabel!
평균 = df.groupby("배치")["OP값"].mean()  # 실습1: 배치별 평균 OP값
print("배치별 평균 OP값:", 평균.round(1).to_dict())
print("배치별 평균 온도:", df.groupby("배치")["온도"].mean().round(1).to_dict(), "<- 0부터 시작하는 막대로 그리면 거의 같아 보인다")
plt.barh(평균.index, 평균.values, color=["red", "blue", "blue"])  # OP값이 가장 큰 로트A 강조
plt.title("배치별 평균 OP값")
plt.xlabel("OP값")
vd.finish(f"{OUT}/03_barh.png")

# 실습2. 집계한 값을 막대로: value_counts(개수) / groupby(평균)
상태 = df["상태"].value_counts()  # 정상 42 / 승온 2
plt.bar(상태.index, 상태.values)
plt.title("상태별 개수")
plt.ylabel("개수")
vd.finish(f"{OUT}/04_상태개수.png")

구역 = df.groupby("배치")["CP값"].mean()
plt.bar(구역.index, 구역.values)
plt.title("배치별 평균 CP값")
plt.ylabel("CP값")
vd.finish(f"{OUT}/05_배치CP값.png")

# 막대 그래프 주의 (잘못 그리면 사람을 속인다)
#  - 세로축은 반드시 0부터: 60부터 시작하면 3% 차이가 두 배로 보인다 (데이터 왜곡의 흔한 속임수)
#  - 항목은 값 크기순 정렬 / 범주 비교는 선이 아니라 막대 / 긴 이름은 plt.xticks(rotation=45)
#  - 막대 위 값 표시: plt.text(x, y, 글자)

# =====================================================================
# PART 2. 히스토그램 - 숫자가 어느 구간에 얼마나 몰려 있나
# =====================================================================
# 막대그래프 : 정해진 항목별 크기 (입력 2개: 항목, 값 / 명령 bar)
# 히스토그램 : 숫자 하나의 분포     (입력 1개: 숫자 목록 / 명령 hist, 세로축 = 개수)
rng = np.random.default_rng(3)
온도목록 = np.r_[rng.normal(65, 4, 60), [88]]  # 대부분 65 근처 + 동떨어진 88 하나

plt.hist(온도목록)
plt.xlabel("온도(℃)")
plt.ylabel("개수")
vd.finish(f"{OUT}/06_hist_기본.png")

# bins = 구간 수 (정답 없음). 적으면 큰 모양만, 많으면 세밀(빈 구간 생김).
#  출발점 = 데이터 개수의 √  (100개면 10개).  여러 bins 로 그려 '일관된 특징'만 신뢰.
for b in (5, 20):
    plt.hist(df["온도"], bins=b)
    plt.title(f"온도 분포 bins={b}")
    plt.xlabel("온도(℃)")
    plt.ylabel("개수")
    vd.finish(f"{OUT}/07_hist_bins{b}.png")

# 히스토그램 읽는 3단계:  중심(봉우리=정상 범위) -> 퍼짐(안정성) -> 이상(봉우리에서 멀리 떨어진 작은 막대)
print("[실습4] 온도 평균", round(df["온도"].mean(), 1), "/ 표준편차", round(df["온도"].std(), 1))
print("        855℃ 미만(낮게 벗어난) 행 수:", len(df[df["온도"] < 855]))  # 조건 필터링으로 정상 범위 밖 확인

# =====================================================================
# PART 3. 산점도 - 두 값의 관계 (점만 찍고 잇지 않는다)
# =====================================================================
# 한 행 = 점 하나. 순서는 중요하지 않고, 점들이 만드는 '전체 모양'을 본다.
#   오른쪽 위로 -> 양의 관계 / 오른쪽 아래로 -> 음의 관계 / 둥글게 흩어짐 -> 관계 없음
#   ★ 상관 != 인과 (아이스크림 판매와 익사 사고는 둘 다 '여름' 때문)
# 옵션: color(점 색) / s(크기) / alpha(투명도 0~1: 겹친 곳이 진하게 -> 밀도가 드러남)
plt.scatter(df["온도"], df["OP값"])
plt.xlabel("온도(℃)")
plt.ylabel("OP값")
vd.finish(f"{OUT}/08_scatter_기본.png")

# 실습5. 상태별 색 + 기준선.  map 으로 글자를 색 이름으로 바꿔 color 에 넣는다
색 = df["상태"].map({"정상": "blue", "승온": "red"})
plt.scatter(df["온도"], df["OP값"], color=색, alpha=0.6)
plt.axhline(y=90, color="red", linestyle="--")  # 가로 기준선(임계값 예시 90). 세로선은 axvline
plt.title("온도와 OP값의 관계")
plt.xlabel("온도(℃)")
plt.ylabel("OP값")
vd.finish(f"{OUT}/09_scatter_상태색_기준선.png")
print("[실습5] 온도-OP값 상관:", round(df["온도"].corr(df["OP값"]), 3), "(부호=방향: 음이면 온도가 낮을수록 OP값이 높은 경향)")

# 실습6. 내가 고른 두 센서: 온도-CP값
plt.scatter(df["온도"], df["CP값"], alpha=0.6)
plt.title("온도와 CP값의 관계")
plt.xlabel("온도(℃)")
plt.ylabel("CP값")
vd.finish(f"{OUT}/10_scatter_온도CP값.png")

# =====================================================================
# PART 4. subplot - 한 화면에 여러 그래프 = 시각화 리포트
# =====================================================================
# subplot(행, 열, 칸번호)  칸 번호는 읽는 순서(왼->오, 위->아래), 1부터.
#   칸마다 plt.title / 전체 제목 plt.suptitle / 겹침 정리 plt.tight_layout() (show 직전, 습관처럼)
# 리포트 흐름(큰 그림 -> 세부):  전체현황(막대) -> 분포(히스토그램) -> 관계(산점도) -> 결론 문장
plt.figure(figsize=(12, 8))
plt.subplot(2, 2, 1)
plt.hist(df["온도"], bins=8)
plt.title("온도 분포")
plt.subplot(2, 2, 2)
plt.bar(상태.index, 상태.values)
plt.title("상태별 개수")
plt.subplot(2, 2, 3)
plt.scatter(df["온도"], df["OP값"], alpha=0.6)
plt.title("온도-OP값 관계")
plt.subplot(2, 2, 4)
plt.bar(평균.index, 평균.values, color=["red", "blue", "blue"])
plt.title("배치별 평균 OP값")
plt.suptitle("열처리 시각화 리포트")
plt.tight_layout()
vd.finish(f"{OUT}/11_리포트_2x2.png")  # 실습8: 2x2 리포트 저장

# 전처리 -> 시각화 검증 파이프라인: 불러오기(read_csv) -> 구조확인(info) -> 전처리(결측·이상치)
#   -> 시각화로 '처리 전후 분포'를 눈으로 검증 -> 리포트.  전처리는 한 번에 끝이 아니라 확인·조정의 반복.
secom = vd.secom_sample()  # 실습7: 19_열처리_공정.csv (PDF 의 SECOM 샘플과 같은 구조)
print("[실습7] SECOM 구조 데이터", secom.shape, "결측", int(secom.isna().sum().sum()))
secom2 = secom.fillna(secom.mean(numeric_only=True))  # 평균으로 채우기
print("        처리 후 결측:", int(secom2.isna().sum().sum()))

print("저장 완료 ->", OUT)

# =====================================================================
# 치트시트
# =====================================================================
#   plt.bar(항목, 값, color=[...], width=0.5) / plt.barh(...)
#   plt.hist(숫자목록, bins=10)
#   plt.scatter(x, y, color=, s=, alpha=0.5) ; plt.axhline(y=, color=, linestyle='--') / axvline
#   plt.subplot(행, 열, 번호) ; plt.suptitle() ; plt.tight_layout()
#   그래프 선택: 시간변화=plot / 항목비교=bar / 분포=hist / 관계=scatter
