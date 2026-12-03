# # =====================================================================
# # 09 단원. Matplotlib 기초 - 선 그래프와 그래프 완성   (PDF 17_01)
# # =====================================================================
# # 목표 : 누가 봐도 이해되는 '읽을 수 있는 그래프' 한 장 완성
# #        선 그래프 그리기 -> 제목·축·범례 붙이기 -> 파일로 저장
# # 왜 그래프? 사람 눈은 숫자 비교에 약하고 '모양 인식'에 강하다.
# #   (62·63·64·66·69·73·78 보다 '오른쪽 위로 오르는 선'이 즉시 읽힌다)
# # 실행 : pip install matplotlib pandas  ->  python 09_Matplotlib_선그래프와_그래프완성.py
# #   * 기본은 창 없이 outputs/09_선그래프/ 에 PNG 저장. 창으로 보려면 viz_data.py 의 SHOW = True
# # =====================================================================

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib.pyplot as plt  # matplotlib(큰 도구상자) 안의 pyplot(자주 쓰는 공구함)을 plt 로
import pandas as pd

import viz_data as vd

vd.setup()  # 한글 폰트: plt.rcParams['font.family']='Malgun Gothic' (+ unicode_minus=False)
OUT = vd.out_dir("09_선그래프")
df = vd.equipment_small()  # 17_열처리.csv : 측정시각·배치(로트A/B/C)·온도·OP값·CP값·상태 (44행)
# (PDF 예제 설비센서_샘플 대신 data 의 실제 열처리 데이터. 설비명->배치, 일자->측정시각)
print(df.head(3))

# =====================================================================
# 0. 그래프 기본 4단계 : 준비 -> 그리기 -> 꾸미기 -> 보여주기
# =====================================================================
#   준비  : import, 데이터를 변수에
#   그리기: plt.plot(...)  (이 시점엔 아직 화면에 안 나옴. 메모리에만 그려둠)
#   꾸미기: title / xlabel / ylabel / legend
#   보여주기: plt.show()  <- 맨 마지막에 딱 한 번. 중간에 쓰면 그 뒤 꾸밈이 반영 안 됨
#
# 한글이 네모로 깨지는 건 코드 오류가 아니라 '글꼴에 한글 모양이 없어서'.
#   윈도우·코랩 'Malgun Gothic' / 맥 'AppleGothic'.   unicode_minus=False 는 마이너스 깨짐 방지.

# ---- 실습1. 첫 선 그래프 ---------------------------------------------
요일 = [1, 2, 3, 4, 5]
온도 = [58, 60, 63, 61, 66]
plt.plot(요일, 온도)  # (1,58)(2,60)... 점을 같은 순서끼리 짝지어 순서대로 잇는다
vd.finish(f"{OUT}/01_첫_선그래프.png")  # = savefig + show

# x 를 생략하면? y 만 넣으면 x 는 0,1,2,3,4 자동 번호 (빠른 확인용)
plt.plot([62, 63, 65, 68, 72])
vd.finish(f"{OUT}/02_x생략.png")
# 주의: x 와 y 의 개수가 다르면 오류 (점은 짝이 맞아야 만들어짐)

# # =====================================================================
# # 1. 선 꾸미기 : color · linestyle · marker  (쉼표로 계속 이어 붙인다)
# # =====================================================================
# #   color     : 'red' 'blue' 'green' 'orange' 'black' 'gray'  (따옴표 필수) / '#FF5733' 16진수도 가능
# #   linestyle : '-' 실선(기본) / '--' 점선  (흑백 인쇄에서도 구분됨)
# #   marker    : 'o' 동그라미 / 's' 네모  (어디가 실제 측정값인지 보여줌)
# a = df[df["배치"] == "로트A"]
# plt.plot(a["측정시각"], a["온도"])  # 기본
# plt.plot(a["측정시각"], a["온도"], color="green")  # 색
# plt.plot(a["측정시각"], a["온도"], color="red", linestyle="--", marker="o")  # 점선 + 마커
# vd.finish(f"{OUT}/03_스타일.png")  # (세 선이 겹쳐 그려짐: show 전까지의 plot 은 한 그래프에 쌓인다)

# # =====================================================================
# # 2. 여러 선 겹치기 - 설비끼리 비교  (label 로 이름 적고, legend 로 보여주기)
# # =====================================================================
# #  label  = 이름 '적어두기'   legend = 그 이름들을 범례로 '보여주기'  -> 반드시 짝!
# #  (legend 줄을 빠뜨리면 label 이 있어도 범례가 안 나온다 - 가장 흔한 실수)
# #  주의: 단위가 비슷한 것끼리 묶기. 온도(60~80)와 가동시간(6~9)을 같이 그리면 작은 쪽이 바닥에 깔림.
# c = df[df["배치"] == "로트C"]
# plt.plot(a["측정시각"], a["온도"], label="로트A")
# plt.plot(c["측정시각"], c["온도"], label="로트C")
# plt.legend()
# vd.finish(f"{OUT}/04_두설비_비교.png")

# # 데이터 준비가 절반: ① 숫자인지(문자열 X) ② 결측 처리(isna/dropna) ③ 날짜는 sort_values 로 정렬
# #   안 그리거나 이상하면 점검 3가지:  show 누락? / x·y 길이? / 한글 폰트 설정?

# # =====================================================================
# # 3. 그래프 완성 - 제목 · 축 이름(단위!) · 눈금 · 범례 · 크기 · 격자
# # =====================================================================
# #  제목/축이 없는 그래프 = 미완성 (며칠 뒤엔 그린 본인도 모름)
# #  좋은 제목 = 설비명 + 값 + 기준   예) '로트C 시간별 온도 변화'  (나쁜 예: '온도')
# #  축 이름엔 단위까지:  온도(℃)  진동(mm/s)  가동시간(시간)
# plt.plot([1, 2, 3, 4, 5], [75, 76, 78, 80, 83])
# plt.title("로트C 시간별 온도 변화")
# plt.xlabel("측정시각")
# plt.ylabel("온도(℃)")
# vd.finish(f"{OUT}/05_제목_축.png")

# # xticks(위치, 글자) : 데이터는 그대로 두고 눈금 '표시'만 바꾼다 (두 리스트 길이 같아야 함)
# plt.plot([1, 2, 3, 4, 5], [62, 63, 65, 68, 72])
# plt.xticks([1, 2, 3, 4, 5], ["월", "화", "수", "목", "금"])  # 긴 글자는 rotation=45
# vd.finish(f"{OUT}/06_xticks.png")

# # legend(loc=...) : 'upper left' 'upper right' 'lower left' 'lower right' / 기본 'best'(자동)
# #   상승 그래프는 보통 왼쪽 위가 비어 있어 그곳에 두면 안 겹침.
# # figsize : plt.figure(figsize=(가로, 세로)) 는 반드시 plot 보다 '먼저'!
# #   plot 뒤에 쓰면 적용 안 됨. 시간으로 길게 이어지는 데이터는 가로를 길게 (10, 4)
# # grid    : plt.grid(True, alpha=0.3)  보조선이니 흐리게. 점검 기준선(75도)을 눈으로 따라가기 좋다.
# plt.figure(figsize=(10, 4))
# plt.plot(a["측정시각"], a["온도"], label="로트A", color="blue", marker="o")
# plt.plot(c["측정시각"], c["온도"], label="로트C", color="red", marker="s")
# plt.title("로트A vs 로트C 온도 변화")
# plt.xlabel("측정시각")
# plt.ylabel("온도(℃)")
# plt.legend(loc="upper left")
# plt.grid(True, alpha=0.3)
# vd.finish(f"{OUT}/07_완성형.png")  # <- 실습4 : 제목·축·범례를 모두 갖춘 그래프

# # =====================================================================
# # 4. 코드 작성 순서 (이것만 지키면 결과가 어긋나지 않는다)
# # =====================================================================
# #   figure(크기) -> plot(그리기) -> 꾸미기(title/xlabel/ylabel/legend: 서로 순서 무관)
# #   -> savefig(저장) -> show(맨 마지막)
# #   ★ show 다음에 savefig 하면 빈 그림이 저장된다.  (이 repo 의 vd.finish 는 이 순서를 지킴)
# #   읽을 수 있는 그래프 체크리스트: 제목 / 축 이름·단위 / 범례(선이 여럿일 때) / 크기(빽빽하지 않은가)

# # ---- 실습5. 반복문으로 세 설비 비교 + 저장 -------------------------------
# plt.figure(figsize=(10, 4))
# for name, color in [("로트A", "blue"), ("로트B", "green"), ("로트C", "red")]:
#     sub = df[df["배치"] == name]
#     plt.plot(sub["측정시각"], sub["온도"], label=name, color=color, marker="o")
# plt.title("배치별 온도 비교")
# plt.xlabel("측정시각")
# plt.ylabel("온도(℃)")
# plt.legend()
# vd.finish(f"{OUT}/08_세설비_반복문.png")

# # ---- 실습6. 한 배치의 여러 센서 종합 -------------------------------------
# # 단위가 다른 CP값(약 0.45)은 눈에 보이게 배수를 곱해서 같이 그린다 (범례에 '1000배' 명시!)
# plt.figure(figsize=(10, 4))
# plt.plot(c["측정시각"], c["온도"], label="온도", marker="o")
# plt.plot(c["측정시각"], c["CP값"] * 1000, label="CP값(1000배)", marker="s")
# plt.plot(c["측정시각"], c["OP값"], label="OP값", marker="^")
# plt.title("로트C 센서 종합")
# plt.xlabel("측정시각")
# plt.ylabel("측정값")
# plt.legend()
# vd.finish(f"{OUT}/09_센서종합.png")

# print("저장 완료 ->", OUT, "(", len(os.listdir(OUT)), "개 PNG )")

# # =====================================================================
# # 치트시트
# # =====================================================================
# #   import matplotlib.pyplot as plt
# #   plt.rcParams['font.family']='Malgun Gothic'; plt.rcParams['axes.unicode_minus']=False
# #   plt.figure(figsize=(10,4))                     (맨 먼저)
# #   plt.plot(x, y, color=, linestyle='--', marker='o', label='이름')
# #   plt.title() / xlabel() / ylabel() / xticks(위치, 글자, rotation=) / legend(loc=) / grid(True, alpha=0.3)
# #   plt.savefig('a.png', dpi=150)  ->  plt.show()  (savefig 가 show 보다 먼저)
