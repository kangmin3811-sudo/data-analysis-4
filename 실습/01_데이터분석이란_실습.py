# =====================================================================
#  01단원 실습 - 데이터 분석이란 (파이썬 기초만 사용)
#
#  푸는 법: [문제]를 읽고 '여기에 작성' 아래에 코드를 쓴 뒤 실행합니다.
#  [예상 결과]와 비교합니다.
#  정답은 파일 맨 아래에 있습니다. 먼저 스스로 풀어 본 뒤 확인하세요.
# =====================================================================
import os


def dp(name):
    """실행 위치와 상관없이 data 폴더의 파일을 찾아 줍니다"""
    here = os.path.dirname(os.path.abspath(__file__))
    for c in (os.path.join("data", name), os.path.join(here, "data", name),
              os.path.join(here, "..", "data", name)):
        if os.path.exists(c):
            return c
    return os.path.join("data", name)


import csv

with open(dp("17_열처리.csv"), encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    header = reader.fieldnames 
    rows = list(reader) # 한 줄이 {"열이름": "값"} 딕셔너리

# =====================================================================
# 실습 1 - 파일 크기 세기
# =====================================================================
# [예시로 이해하기] 택배를 받으면 상자 개수부터 세는 것과 같습니다.
# [문제]
#     데이터 줄 수와 열 이름을 출력하세요.
# [예상 결과]
#     줄 수: 44
#     열: ['측정시각', '배치', '온도', 'OP값', 'CP값', '상태']

print("\n[실습 1]")
# 여기에 작성
print(len(rows))
print(header)

# =====================================================================
# 실습 2 - 평균 · 최대 · 최소
# =====================================================================
# [예시로 이해하기] 우리 반 키의 평균, 가장 큰 키, 가장 작은 키를 구하는 일입니다.
# [문제]
#     온도 열을 숫자로 바꿔 평균(소수 둘째 자리), 최대, 최소를 출력하세요.
# [예상 결과]
#     859.53 865.6 852.1

print("\n[실습 2]")
# 여기에 작성
total=0
temps=[]
for i in rows:
    temps.append(float(i["온도"]))
avg=round(sum(temps)/len(rows),2)
print(avg,max(temps),min(temps),avg)

# =====================================================================
# 실습 3 - 배치별 비교
# =====================================================================
# [예시로 이해하기] 1반과 2반의 평균 점수를 따로 내는 것과 같습니다.
# [문제]
#     배치별 줄 수와 평균 온도를 출력하세요.
# [예상 결과]
#     로트A 15 858.42
#     로트B 15 859.81
#     로트C 14 860.42

print("\n[실습 3]")
# 여기에 작성
lot_a=0
lot_a_sum=0
lot_b=0
lot_b_sum=0
lot_c=0
lot_c_sum=0
for i in rows:
    if i["배치"]=="로트A":
        lot_a+=1
        lot_a_sum+=float(i["온도"])
        i["온도"]
    elif i["배치"]=="로트B":
        lot_b+=1
        lot_b_sum+=float(i["온도"])
    elif i["배치"]=="로트C":
        lot_c+=1 
        lot_c_sum+=float(i["온도"])

print("로트A",lot_a,round(lot_a_sum/lot_a,2))
print("로트B",lot_b,round(lot_b_sum/lot_b,2))
print("로트C",lot_c,round(lot_c_sum/lot_c,2))


# =====================================================================
# 실습 4 - 조건에 맞는 줄 찾기
# =====================================================================
# [예시로 이해하기] 출석부에서 지각한 사람만 형광펜을 칠하는 일입니다.
# [문제]
#     상태가 '정상'이 아닌 줄의 측정시각, 배치, 상태를 출력하세요.
# [예상 결과]
#     10:10 로트A 승온
#     11:00 로트A 승온

print("\n[실습 4]")
# 여기에 작성
for i in rows:
    if i["상태"]!="정상":
        print(i["측정시각"],i["배치"],i["상태"])


# =====================================================================
# 실습 5 - 함수로 묶기
# =====================================================================
# [예시로 이해하기] 계산기 버튼을 하나 만들어 두고 여러 번 누르는 것입니다.
# [문제]
#     열 이름을 받아 (평균, 범위)를 돌려주는 함수 summary를 만들고 온도, OP값, CP값에 적용하세요. 소수 셋째 자리까지.
# [예상 결과]
#     온도 (859.532, 13.5)
#     OP값 (75.93, 92.3)
#     CP값 (0.454, 0.163)

print("\n[실습 5]")
# 여기에 작성
def summary(name):
    with open(dp("17_열처리.csv"),encoding="utf-8=sig") as f:
        reader=csv.DictReader(f)
        header=reader.fieldnames
        rows=list(reader)
    x=[]
    for i in rows:
        x.append(float(i[name]))
    print(name,f"{round(sum(x)/len(x),3),round(max(x)-min(x),3)}")
summary("온도")
summary("OP값")
summary("CP값")
# =====================================================================
# 정답 (줄 앞의 '# '을 지우면 실행됩니다)
# =====================================================================
# --- 실습 1 정답 ---
# print("줄 수:", len(rows))
# print("열:", list(rows[0].keys()))
#
# --- 실습 2 정답 ---
# t = [float(r["온도"]) for r in rows]
# print(round(sum(t) / len(t), 2), max(t), min(t))
#
# --- 실습 3 정답 ---
# g = {}
# for r in rows:
#     g.setdefault(r["배치"], []).append(float(r["온도"]))
# for k, v in g.items():
#     print(k, len(v), round(sum(v) / len(v), 2))
#
# --- 실습 4 정답 ---
# for r in rows:
#     if r["상태"] != "정상":
#         print(r["측정시각"], r["배치"], r["상태"])
#
# --- 실습 5 정답 ---
# def summary(col):
#     v = [float(r[col]) for r in rows]
#     return round(sum(v) / len(v), 3), round(max(v) - min(v), 3)
#
# for c in ["온도", "OP값", "CP값"]:
#     print(c, summary(c))
