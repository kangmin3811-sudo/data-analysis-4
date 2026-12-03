# =====================================================================
# viz_data.py - 시각화 단원(09~13번) 공용 도우미
# =====================================================================
# 수업 PDF 의 예제 CSV(설비센서_샘플.csv, equipment_sensor.csv, secom_샘플.csv)가
# data 폴더에 없어서, '구조가 같은' data 폴더의 실제 파일로 대신한다.
#   PDF 예제                     -> 이 repo 의 실제 파일 (data/)
#   설비센서_샘플 (A/B/C호기 시계열) -> 17_열처리.csv   (로트A/B/C 배치 x 시간, 44행)
#   equipment_sensor (라인+판정)   -> 18_열처리.csv   (주간/야간/특근 라인 + 정상/이상 판정, 297행)
#   secom_샘플 (센서 + 판정 -1/1)  -> 19_열처리_공정.csv (sensor_01~20 + 판정, 302행)
#   ai4i_샘플                     -> 19_ai4i_샘플.csv (PDF 와 동일)
# 그래서 PDF 의 숫자와는 다를 수 있다(읽는 법·코드는 동일).
# 공용 기능: 한글 폰트 설정(setup), 저장→표시(finish), 데이터 로더
# =====================================================================

import os

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))

SHOW = False  # True 로 바꾸면 그래프 창이 뜬다(창을 닫아야 다음으로 진행). False 면 파일로만 저장.
if not SHOW:
    matplotlib.use("Agg")  # 창 없이 그리기


def setup():
    """한글 폰트 설정 - 모든 그래프 코드 맨 위의 '준비 운동' (맥은 'AppleGothic')"""
    plt.rcParams["font.family"] = "Malgun Gothic"
    plt.rcParams["axes.unicode_minus"] = False  # 한글 폰트에서 마이너스(-) 깨짐 방지


def out_dir(name):
    d = os.path.join(HERE, "outputs", name)
    os.makedirs(d, exist_ok=True)
    return d


def finish(path):
    """그래프 마무리: savefig 를 show 보다 '먼저' (show 후엔 그림이 비워져 빈 파일이 저장됨)"""
    plt.savefig(path, dpi=100, bbox_inches="tight")
    if SHOW:
        plt.show()
    plt.close()


def dp(name):
    for c in (os.path.join("data", name), os.path.join(HERE, "data", name)):
        if os.path.exists(c):
            return c
    return None


def _read(name):
    return pd.read_csv(dp(name), encoding="utf-8-sig")  # BOM 이 있어도 안전


def equipment_small():
    """17_열처리.csv : 측정시각·배치(로트A/B/C)·온도·OP값·CP값·상태(정상/승온)"""
    return _read("17_열처리.csv")


def equipment_sensor():
    """18_열처리.csv : 라인(주간/야간/특근)·소입로온도·제어출력·건조출력·세정기·CP값·판정(정상/이상)"""
    return _read("18_열처리.csv")


def secom_sample():
    """19_열처리_공정.csv : 측정시각·sensor_01~20·판정(-1 통과 / 1 불량), 결측·중복 포함"""
    return _read("19_열처리_공정.csv")


def ai4i():
    return _read("19_ai4i_샘플.csv")
