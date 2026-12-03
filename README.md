<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:1a0000,50:b30000,100:ff1e1e&height=220&section=header&text=DATA%20ANALYSIS%204&fontSize=60&fontColor=ffffff&fontAlignY=38&desc=Manufacturing%20Data%20%C2%B7%20Python%20%C2%B7%20NumPy&descAlignY=60&descSize=18&animation=fadeIn" width="100%"/>

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=700&size=22&duration=2800&pause=800&color=FF1E1E&center=true&vCenter=true&width=600&lines=%EC%A0%9C%EC%A1%B0+%ED%98%84%EC%9E%A5+%EB%8D%B0%EC%9D%B4%ED%84%B0%EB%A5%BC+%EC%BD%94%EB%93%9C%EB%A1%9C+%EC%9D%BD%EB%8A%94%EB%8B%A4;Sensor+%E2%86%92+Clean+%E2%86%92+Detect+%E2%86%92+Insight;Red+is+the+new+data." alt="typing"/>

<br/>

![Python](https://img.shields.io/badge/Python-1a0000?style=for-the-badge&logo=python&logoColor=ff1e1e)
![NumPy](https://img.shields.io/badge/NumPy-b30000?style=for-the-badge&logo=numpy&logoColor=white)
![CSV](https://img.shields.io/badge/CSV_Data-ff1e1e?style=for-the-badge&logo=databricks&logoColor=white)
![Status](https://img.shields.io/badge/Status-Grinding_Daily-1a0000?style=for-the-badge&logo=github&logoColor=ff1e1e)

</div>

---

## `> WHOAMI`

> **프레스·다이캐스팅·열처리·사출성형까지.**
> 실제 공정에서 나오는 센서·검사 데이터를 파이썬으로 뜯어보고, 이상을 잡아내는 데이터 분석 학습 저장소.

<br/>

## `> CURRICULUM`

| # | 단원 | 키워드 |
|:-:|:--|:--|
| 🟥 `01` | [데이터 분석이란](./01_데이터분석이란.py) | `csv` `os` · 왜 배우는가부터 |
| 🟥 `02` | [Numpy 배열과 묶음계산](./02_Numpy_배열과_묶음계산.py) | `ndarray` · 벡터 연산 |
| 🟥 `03` | [Numpy 센서데이터와 이상탐지](./03_Numpy_센서데이터와_이상탐지.py) | 센서 시계열 · 이상 탐지 |
| 🟥 `04` | [Pandas 입문과 데이터 탐색](./04_Pandas_입문과_데이터탐색.py) | `read_csv` `head` `info` `describe` |
| 🟥 `05` | [선택 · 필터 · 정렬 · 병합](./05_Pandas_선택_필터_정렬_병합.py) | `loc` `iloc` `merge` `concat` |
| 🟥 `06` | [빈도 · 그룹집계 · 상관](./06_Pandas_빈도_그룹집계_상관.py) | `groupby` `agg` `pivot_table` `corr` |
| 🟥 `07` | [결측치 확인 · 제거 · 대체](./07_Pandas_결측치_확인_제거_대체.py) | `isna` `dropna` `fillna` |
| 🟥 `08` | [이상치 IQR · 중복](./08_Pandas_이상치_IQR_중복.py) | `quantile` `clip` `drop_duplicates` |
| 🟥 `09` | [Matplotlib 선 그래프와 그래프 완성](./09_Matplotlib_선그래프와_그래프완성.py) | `plot` `title` `legend` `savefig` |
| 🟥 `10` | [막대 · 히스토그램 · 산점도 · subplot](./10_Matplotlib_막대_히스토그램_산점도_리포트.py) | `bar` `hist` `scatter` `subplot` |
| 🟥 `11` | [Seaborn 분포와 범주 시각화](./11_Seaborn_분포와_범주_시각화.py) | `histplot` `boxplot` `countplot` |
| 🟥 `12` | [Seaborn 관계 분석과 리포트](./12_Seaborn_관계분석과_시각화리포트.py) | `scatterplot` `heatmap` `subplots` |
| 🟥 `13` | [제조 데이터 분석 종합 실습](./13_제조데이터_분석_종합실습.py) | SECOM · AI4I 7단계 워크플로우 |
| ⬛ `+` | [파이썬 완전정복 심화편](./파이썬_완전정복_심화편) | 객체지향 프로그래밍 |
| ⬛ `+` | [실습](./실습) | 일자별 실습 제출 |

<br/>

## `> DATASETS`

<div align="center">

| 🔴 공정 | 데이터 |
|:--:|:--|
| **Press** | `08_press_13` · `filtered_press` |
| **ICT Inspection** | `09_ict_inspection` (clean / dirty) |
| **MCT Tool** | `10_mct_tool` |
| **Die-casting** | `11` · `13` · `16` 시리즈 |
| **Hydraulic** | `11_hydraulic_cooler` · `14_hydraulic` (QC / STD) |
| **Metro Compressor** | `12_metro_*` |
| **Injection Molding** | `15_사출성형` (공정 / 로그) |
| **Welding · Heat Treatment** | `16_welding` · `17` · `18` · `19_열처리` |
| **Predictive Maintenance** | `19_ai4i` · `20_cmapss_fd001` |
| **Steel** | `철강산업_전처리_실습용_dirty` |

</div>

<br/>

## `> STRUCTURE`

```bash
data-analysis-4/
├── 📂 data/                  # 공정별 원본·전처리 CSV
├── 📂 outputs/               # 분석 결과물
├── 📂 실습/                   # 날짜별 실습 코드
├── 📂 파이썬_완전정복_심화편/    # 파이썬 심화
└── 🐍 0X_*.py                # 단원별 학습 코드
```

<br/>

## `> RUN`

```bash
pip install numpy pandas matplotlib seaborn
python 03_Numpy_센서데이터와_이상탐지.py
```

> 09~13번은 기본적으로 그래프를 `outputs/`에 PNG로 저장한다. 창으로 보려면 `viz_data.py`의 `SHOW = True`.
> 각 스크립트는 실행 위치와 상관없이 `data/` 폴더를 알아서 찾아간다.

<br/>

<div align="center">

![GitHub last commit](https://img.shields.io/github/last-commit/kangmin3811-sudo/data-analysis-4?style=flat-square&color=b30000&labelColor=1a0000)
![GitHub repo size](https://img.shields.io/github/repo-size/kangmin3811-sudo/data-analysis-4?style=flat-square&color=ff1e1e&labelColor=1a0000)

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:ff1e1e,50:b30000,100:1a0000&height=120&section=footer" width="100%"/>

</div>
