# =====================================================================
#  03단원 실습 - 센서 데이터와 이상 탐지
#
#  푸는 법: [문제]를 읽고 '여기에 작성' 아래에 코드를 쓴 뒤 실행합니다.
#  [예상 결과]와 비교합니다.
#  정답은 파일 맨 아래에 있습니다. 먼저 스스로 풀어 본 뒤 확인하세요.
# =====================================================================
import os


def dp(name):
    """실행 위치와 상관없이 data 폴더의 파일을 찾아 줍니다"""
    here = os.path.dirname(os.path.abspath(__file__))
    for c in (
        os.path.join("data", name),
        os.path.join(here, "data", name),
        os.path.join(here, "..", "data", name),
    ):
        if os.path.exists(c):
            return c
    return os.path.join("data", name)


import numpy as np

cool = np.genfromtxt(
    dp("11_hydraulic_cooler_20_261105_2.csv"),
    delimiter=",",
    skip_header=1,
    encoding="utf-8-sig",
)
# 열: 0 cycle, 1 oil_temperature, 2 vibration, 3 cooling_efficiency, 4 cooling_power, 5 status
die = np.loadtxt(
    dp("11_diecasting_series_20_261105_1.csv"),
    delimiter=",",
    skiprows=1,
    encoding="utf-8-sig",
)
# 열: 0 시점, 1 사이클타임, 2 실린더압력, 3 주조압력, 4 형체력

# =====================================================================
# 실습 1 - 빈 칸 세기
# =====================================================================
# [예시로 이해하기] 설문지에서 답을 안 한 칸을 세는 일입니다.
# [문제]
#     cool의 전체 빈 칸 수와 열별 빈 칸 수를 출력하세요.
# [예상 결과]
#     6
#     [0 0 6 0 0 0]

print("\n[실습 1]")
# 여기에 작성
cool = np.genfromtxt(
    dp("11_hydraulic_cooler_20_261105_2.csv"),
    encoding="utf-8-sig",
    delimiter=",",
    skip_header=1,
)
print(np.isnan(cool).sum())
print(sum(np.isnan(cool)))

# =====================================================================
# 실습 2 - nan 피해서 평균
# =====================================================================
# [예시로 이해하기] 결석생을 빼고 반 평균을 내는 것입니다.
# [문제]
#     진동 열의 mean과 nanmean을 비교하고, 몇 개로 나눈 평균인지 출력하세요.
# [예상 결과]
#     nan 0.566 44

print("\n[실습 2]")
# 여기에 작성
vib = cool[:, 2]
print(vib.mean(), round(np.nanmean(vib), 3), len(vib[~(np.isnan(vib))]))

# =====================================================================
# 실습 3 - Z-score
# =====================================================================
# [예시로 이해하기] 반 평균에서 유난히 먼 점수를 찾는 자입니다.
# [문제]
#     사이클타임의 Z-score를 구해 절댓값이 3보다 큰 시점과 값을 출력하세요.
# [예상 결과]
#     [50.] [6170.]

print("\n[실습 3]")
# 여기에 작성
die = np.genfromtxt(
    dp("11_diecasting_series_20_261105_1.csv"),
    encoding="utf-8-sig",
    delimiter=",",
    skip_header=1,
)
cyc = die[:, 1]
z = abs((cyc - cyc.mean()) / cyc.std())
high_z = die[z > 3][0]
print(high_z[0], high_z[1])


# =====================================================================
# 실습 4 - 이동평균
# =====================================================================
# [예시로 이해하기] 하루 체중 대신 3일 평균으로 흐름을 보는 것입니다.
# [문제]
#     오일온도의 3개 이동평균을 구해 개수와 앞 5개를 출력하세요.
# [예상 결과]
#     48
#     [35.37 35.4  35.37 35.33 35.33]

print("\n[실습 4]")
# 여기에 작성


# =====================================================================
# 실습 5 - 차분
# =====================================================================
# [예시로 이해하기] 어제보다 체중이 얼마나 변했는지 보는 것입니다.
# [문제]
#     실린더압력의 차분에서 변화(절댓값)가 가장 큰 위치의 시점과 변화량을 출력하세요.
# [예상 결과]
#     43.0 -157.0

print("\n[실습 5]")
# 여기에 작성
time = die[:, 0]
cyl = die[:, 2]
diff = np.diff(cyl)
print(
    time[diff.argmax()] + 1,
    diff[abs(diff).argmax()])
  # 가장 큰 걸 가져와라

# =====================================================================
# 정답 (줄 앞의 '# '을 지우면 실행됩니다)
# =====================================================================
# --- 실습 1 정답 ---
# print(np.isnan(cool).sum())
# print(np.isnan(cool).sum(axis=0))
#
# --- 실습 2 정답 ---
# v = cool[:, 2]
# print(v.mean(), round(np.nanmean(v), 4), (~np.isnan(v)).sum())
#
# --- 실습 3 정답 ---
# x = die[:, 1]
# z = (x - x.mean()) / x.std()
# m = np.abs(z) > 3
# print(die[m, 0], x[m])
#
# --- 실습 4 정답 ---
# ma = np.convolve(cool[:, 1], np.ones(3) / 3, mode="valid")
# print(len(ma))
# print(ma[:5].round(2))
#
# --- 실습 5 정답 ---
# d = np.diff(die[:, 2])
# i = np.argmax(np.abs(d))
# print(die[i + 1, 0], d[i])
