# K값은 무엇을 재는가 — 18~21대 대선 투표지분류기 미분류 패턴, 원본 대조 검증

**18–21대 대선 데이터 분석 컴피티션 응모작** · 주제: 투표지분류기 운영과 K값 분석 (선거 간 비교 포함) · 대상 선거: 18·19·20·21대
작성: 김명래 (개인 참가) · 기준일: 2026-12-31 (KST)

> 🎬 발표 영상(2분 41초, 한국어 내레이션): [바로 재생](https://cdn.jsdelivr.net/gh/kimmyungrae80/k18-21-kvalue-verification@b8f9bae/video/presentation.mp4) · 파일 [`video/presentation.mp4`](video/presentation.mp4) · 대본: [`video/narration_script.txt`](video/narration_script.txt) (음성: ElevenLabs 합성)
>
> 이 저장소는 공식 발표 수치만 다룹니다. 후보·정당·정책에 대한 추천이나 평가는 담지 않습니다.
> 후보·정당 이름은 선관위 원자료 표기를 그대로 씁니다. 모든 해석은 "무엇이 관찰되는가"에 그치고, 원인을 단정하지 않습니다.

---

## 1. 한눈에 보기

| | 18대(2012) | 19대(2017) | 20대(2022)¹ | 21대(2025)² |
|---|---|---|---|---|
| A(1위) / B(2위) | 박근혜 / 문재인 | 문재인 / 홍준표 | 윤석열 / 이재명 | 이재명 / 김문수 |
| 분석 단위 | 구시군 251 | 구시군 250 | 구시군 129 | 구시군 252 (투표구 18,084 합산) |
| 미분류율 A | 3.68% | 3.22% | 5.83% | 2.13% |
| 미분류율 B | 2.67% | 5.07% | 4.84% | 2.61% |
| K 전국 합산 | 1.394 | 0.623 | 1.219 | 0.813 |
| K 구시군 중앙값 [사분위] | 1.467 [1.356–1.594] | 0.617 [0.570–0.682] | 1.351 [1.168–1.453] | 0.749 [0.683–0.874] |
| K Mantel–Haenszel [95% 부트스트랩] | 1.435 [1.400–1.468] | 0.605 [0.596–0.614] | 1.291 [1.256–1.330] | 0.777 [0.762–0.793] |
| K>1인 구시군 비율 | 99.2% | 0.8% | 89.9% | 7.9% |

K = (미분류표 A ÷ 미분류표 B) ÷ (분류표 A ÷ 분류표 B). 대회 안내의 정의(당선자 ÷ 경쟁자)와 같고, A는 당선자입니다. 기준 후보를 바꾸면 K는 역수가 됩니다.
¹ 20대는 저장소 파일이 공식 결과와 일치하는 129개 구시군만 사용 (§4.3). 전체 행 사용 시 MH K 1.263.
² 21대의 '미분류'는 개표상황표의 **재확인대상 투표지수**(분류기가 후보별로 분류하지 못한 표, 원본 8장으로 확인 §4.4).

![집계 방법별 K](figures/fig1_K_by_method.png)
![후보별 미분류율](figures/fig2_unclassified_rate.png)

### 관찰 1 — K의 방향은 당락과 연동되지 않는다
네 선거 모두에서 미분류율이 더 높았던 쪽은 같은 정당 계열(새누리당·자유한국당·국민의힘) 후보였습니다. 그 후보가 1위였던 18·20대에는 "1위 기준 K"가 1보다 크고, 2위였던 19·21대에는 1보다 작습니다.
19대와 21대의 다른 후보까지 보면 미분류율은 후보마다 다르게 분포합니다.
- 19대: 홍준표 5.07%, 안철수 3.94%, 문재인 3.22%, 유승민 2.96%, 심상정 2.39%
- 21대: 김문수 2.61%, 이재명 2.13%, 이준석 2.07%, 권영국 1.97%
- 득표가 매우 적은 후보군은 미분류율이 크게 높았습니다(18대 기타 후보 합 11.4%, 19대 기타 7.9%, 21대 송진호 6.8%). 다만 21대 권영국(1.97%)처럼 득표가 적어도 낮은 경우가 있어, 득표 규모만으로 정리되지는 않습니다.

(`output/candidate_rates.json`)

### 관찰 2 — "K값 1.5"인가 1.39인가: 집계 방법이 숫자를 바꾼다
같은 18대 파일에서 전국 합산 K는 1.394, 구시군 K 중앙값은 1.467, 층화 공통 오즈비(Mantel–Haenszel)는 1.435, 역분산 가중 기하평균은 1.429입니다.
전국 합산이 구시군 단위 추정보다 작은 것은 집계 효과로 보입니다. 구시군마다 미분류율과 두 후보의 득표 구성이 다른데, 이를 한데 합치면 그 차이가 섞입니다. 그래서 K를 인용할 때는 **집계 방법을 함께 밝혀야** 합니다(`figures/fig1_K_by_method.png`).

### 관찰 3 — 고령 투표자 비중과 미분류율 (18대)
60대 이상 투표자 비중이 큰 구일수록 **두 후보 모두** 미분류율이 높았습니다(스피어만 ρ: 전체 0.76, 박근혜 0.73, 문재인 0.67).
5분위별로 보면 전체 미분류율은 3.0%(최하위 분위)에서 6.7%(최상위 분위)로 올라갑니다. 반면 K는 1.35 → 1.46 → 1.40 → 1.37 → 1.17로 비교적 좁은 범위에 머물고, log K와 고령 비중의 상관은 ρ=0.03입니다.
즉 **구 단위 연령 구성은 미분류율의 수준과 강하게 연관되지만, 비율로 본 두 후보 간 차이(K)의 구시군 간 변동은 거의 설명하지 못합니다.** 뉴스타파는 두 후보 미분류율의 차이(%p)가 지지 성향과 연령 구성으로 상당 부분 설명된다고 보고한 바 있는데, 그것은 비율(K)이 아니라 차이(%p)를 대상으로 한 분석입니다. 이것은 구시군 단위의 생태학적 상관이라 개인 수준의 결론으로 옮길 수 없습니다(`figures/fig3_age_quintile.png`).

![18대 연령 5분위](figures/fig3_age_quintile.png)

### 관찰 4 — 21대: 투표 구분·판독 방식별
- 투표 구분별 합산 K: 관내사전 0.733, 선거일 0.783, 관외사전 0.880, 재외 1.009(n=25)
- 전체 재확인율: 관외사전 3.48%로 가장 높음
- 21대 파일의 '판독방식' 표기별 재확인율: '자동' 17,522곳 2.24%, '수동' 527곳 3.36%. '수동' 행은 무작위로 정해진 것이 아니므로 차이의 원인은 판단하지 않습니다.

(`figures/fig4_21_by_type.png`)

---

## 2. 데이터와 버전

| 자료 | 출처 | 버전/식별 |
|---|---|---|
| 분석 파일 6종 | github.com/sechan9999/K18to21Election2 `corrected_data/` | 저장소 커밋 `f69eca3` (corrected_data 마지막 변경 `54657e9`), SHA-256은 `output/results.json` → `meta` |
| 공식 투표구별 개표결과 | 18·19·20·21대 아카이브 `results/results.csv` (선관위 결과) | 18대 17,871행 · 19대 22,214행 · 20대 22,752행 · 21대 22,685행 |
| 18·19대 분류기 운영결과 원자료 | 뉴스타파 데이터 포털 (출처: 중앙선관위) | 18대 CSV 108,717 B · 19대 XLSX 4,691,400 B (2019-08-27 수정본) |
| 21대 개표상황표 원본 이미지 | k21-tally-archive | 표본 8장 URL은 `output/scan_check_21.csv` |

사용한 파일: `nec18_newstapa_district.csv`, `nec19_classifier_district.csv`, `pe20res_corrected.csv`, `k21_precinct_classified_recheck.csv`.
**사용하지 않은 파일**: `pe18res_corrected.csv`(뉴스타파 원자료와 91개 행이 다름, §4.1), `pe19res_corrected.csv`의 연령 컬럼(원출처 미확인, §5).

---

## 3. 방법

- **K 추정량 4종**
  - 전국 합산: Σ를 먼저 한 뒤 비율을 계산
  - 구시군 K 분포: 중앙값과 사분위
  - Mantel–Haenszel 공통 오즈비: 구시군을 층으로 사용
  - 역분산 가중 기하평균
- **불확실성**: MH K에 구시군 단위 부트스트랩(2,000회, 시드 20261230)을 적용했습니다. 표집 변동만 반영하며 원인 추론과는 무관합니다.
- **미분류율** = 미분류 ÷ (분류 + 미분류). 수개표분은 분모에서 제외했습니다.
- **연령**: 18대 파일의 '60대이상'(투표자 중 60대 이상 점유율, 뉴스타파 원자료와 일치)을 사용했습니다. 스피어만 상관과 5분위 집계로 봤습니다.
- **21대**: 원자료가 '제외:*'로 표시한 763행은 제외했습니다(거소·선상 252, 잘못투입 252, 재외 226, 관외사전 15, 선거일 14, 관내사전 4).

---

## 4. 검증 방법 (모든 수치의 원본 추적)

검증은 네 겹입니다. 실행 기록은 `output/`에 있습니다.

### 4.1 내부 정합성 (`output/internal_checks.csv`, 28개 검사)
- 18대: 후보별 분류+미분류+수개표=계, 분류계+미분류계=분류기개표계, 분류기개표계+수개표계=총투표수 → 251행 전부 성립
- 19대: 후보 6개 항목 C+U=T, C계+U계=T계, T유효+T무효=T계 → 250행 전부 성립
- 21대: 후보 5명 분류+재확인=최종 → 대상 18,084행 전부 성립
- 18대 보정본 `pe18res`는 4개 값이 `nec18`과 모두 같은 행이 158/249에 그칩니다. 그래서 `nec18`(아래 4.2에서 원자료와 완전 일치)만 사용했습니다.

### 4.2 선관위 정보공개 원자료(뉴스타파)와 전수 대조 — `scripts/verify_newstapa.py`
- **18대**: 251개 구시군 × 32개 공통 컬럼 **전부 일치**
- **19대**: 개표단위 17,847행을 구시군 소계 250행과 비교했고, 저장소 파일의 25개 컬럼이 250곳 **전부 일치**합니다.
- **발견한 원자료 오류 — 19대 경북 봉화군**: 원자료의 구시군 소계 행이 같은 파일 투표구 행의 합보다 2,159표 적습니다(T계 20,649 대 22,808). 투표구 합에 공식 거소·선상투표 139를 더하면 공식 투표수 22,947과 정확히 같습니다. 후보별로도 같습니다.
  - 문재인: 4,190 + 19 = 4,209 (공식 4,209)
  - 홍준표: 12,472 + 64 = 12,536 (공식 12,536)

  따라서 소계 행의 오류로 판단했고, 저장소 파일도 이 소계를 그대로 담고 있습니다. 정정해도 K는 0.6226 → 0.6225로 결론에 영향이 없습니다(`output/verify_newstapa_summary.json`).

### 4.3 공식 투표구별 개표결과와 구시군 단위 전수 대조 — `scripts/verify_official.py`
- **18대**: 251곳 전부 후보 득표, 총투표수, 선거인수, 무효가 일치합니다. 전국 합계는 박근혜 15,773,128, 문재인 14,692,632입니다.
- **19대**: 250곳 모두 파일값이 공식 득표 이하이며, 분류기 개표분만 담은 파일 범위와 맞습니다. 분류기 개표 비중은 전국 99.2%, 구시군 중앙값 99.56%입니다.
- **21대**: 252곳 × 후보 5명 **전부 일치**합니다. 공식 전국 합계와 파일 합계의 차이(이재명 1,814 / 김문수 4,351 / 이준석 454 / 권영국 30 / 송진호 5)는 파일에 없는 **경북 울릉군**의 득표와 한 표도 다르지 않습니다.
- **20대 — 불일치 다수**:
  - 후보 2인 득표가 공식 결과와 모두 일치하는 구시군은 129/248곳입니다. 119곳은 불일치하며, 차이 절댓값 합은 윤석열 185,194, 이재명 171,822입니다(`output/verify_20_district_diffs.csv`).
  - 차이가 1천 표 미만인 셀 148개 중 105개가 ±1~9, ±10~90, ±100~900 꼴입니다. 한 자리 전사 오류와 비슷한 형태입니다.
  - 청주시흥덕구(+61,744/+56,333), 포항시남구(−52,380/−20,006) 같은 큰 차이는 행정구역 변경(2012년 표기 사용: 청원군, 여주군, 충남 세종시)이나 행 누락으로 보입니다. 다만 원본으로 확인하지는 않았습니다.
  - 그래서 20대 K는 **일치하는 129곳만으로 계산**했고, 전체 사용 결과는 민감도로만 제시했습니다.
  - **컬럼 의미 확인** (`scripts/verify_20_semantics.py`, `output/verify_20_semantics.json`): k20 아카이브의 쪽별 개표상황표 판독값(`results/digitization.csv`)을 구시군별로 합산해 비교했습니다. 판독 성공 쪽이 95% 이상이고 이름이 겹치지 않는 7개 구시군에서 판독합 ÷ 파일값의 중앙값은 Y1·L1·Y2·L2 모두 1.000입니다(진도군은 4개 값 모두 정확히 일치). 따라서 Y1·L1은 분류표, Y2·L2는 재확인대상(미분류)으로 판단했습니다. 판독값은 기계 판독이라 의미 확인용이며, 정확한 대조 기준으로 쓰지 않았습니다.
- 대조 스크립트 3종은 작업 환경의 셸에서 아카이브 접근이 막혀 있어, 저장소에 있는 것과 같은 파일을 브라우저 안의 Pyodide 0.26.4 / pandas 2.2.0으로 실행했습니다(SHA-256 앞 16자리: `verify_official.py` `0eaf78dc8d26baf9`, `verify_newstapa.py` `906045a6e992866c`, `verify_20_semantics.py` `cd58d69768f64932`). 인터넷이 되는 환경에서는 §6의 명령으로 그대로 재현됩니다.

### 4.4 원본 개표상황표 이미지 표본 대조 (21대) — `output/scan_check_21.csv`
- 표본: 21대 파일의 '판독방식'이 '자동'인 투표구 17,522곳에서 시드 20261230으로 무작위 8곳(`scripts/sample_scans.py`로 재현)
- 각 장에서 분류 이재명·김문수, 재확인대상 이재명·김문수 4개 값, 총 32개를 원본 이미지와 대조했고 **32/32 일치**했습니다.
- 1장(시흥시 능곡동제3투)은 재확인대상 김문수 칸에 12→13 수기 정정과 서명이 있습니다. 파일은 정정값 13입니다.
- 표본 범위는 8장입니다. 21대 전체의 무오류를 주장하지 않습니다.

---

## 5. 검증할 수 없어 제외한 것

- **19대 연령 컬럼**(`pe19res_corrected.csv`): 뉴스타파·선관위 원자료에 해당 컬럼이 없어 출처를 확인할 수 없습니다 → 19대 연령 분석 제외
- **20대 연령 컬럼**: `over60`은 18대 보정본 값과 99.6%, `under50`은 19대 값과 100% 같아, 2022년 자료가 아닌 복사값으로 판단했습니다 → 20대 연령 분석 제외
- **20대 불일치 119곳의 원인**: 구시군 단위 자료만 있어 투표구·원본 단위로 확인하지 못했습니다 → 원인 주장 없음
- **18대 원본 스캔 대조**: 이번 응모작에서는 하지 않았습니다. 18대 수치는 선관위 정보공개 원자료(뉴스타파)와 공식 결과 전수 대조로 검증했습니다.
- **원인**: 미분류는 무작위 표본이 아닙니다. 이 분석은 미분류율 차이의 원인(기표 방식, 투표지 상태, 분류기 판독 기준 등)을 판정하지 않습니다.

---

## 6. 재현 방법

```bash
git clone https://github.com/sechan9999/K18to21Election2 data_src && git -C data_src checkout f69eca3
pip install pandas numpy matplotlib openpyxl
python scripts/verify_official.py data_src/corrected_data output        # 인터넷 필요 (아카이브 CSV)
# 뉴스타파 파일 2개를 ns/ns18.csv, ns/ns19.xlsx 로 저장 후
python scripts/verify_newstapa.py data_src/corrected_data ns output
python scripts/verify_20_semantics.py data_src/corrected_data                 # 인터넷 필요 (k20 digitization.csv)
python scripts/analysis.py data_src/corrected_data                       # output/results.json 등
python scripts/figures.py                                               # figures/*.png
python scripts/sample_scans.py data_src/corrected_data/k21_precinct_classified_recheck.csv
```

| 파일 | 내용 |
|---|---|
| `output/results.json` | 선거별 K 추정량, 미분류율, 연령 5분위, 21대 구분별 결과, 민감도, 입력 SHA-256 |
| `output/district_K.csv` | 구시군별 분류·미분류·K (네 선거) |
| `output/k21_precinct_K.csv` | 21대 투표구별 K와 원본 PDF쪽 |
| `output/candidate_rates.json` | 모든 후보 미분류율 |
| `output/internal_checks.csv` | 내부 정합성 검사 28개 |
| `output/verify_*.json/csv` | 공식 결과·원자료 대조, 20대 컬럼 의미 확인 결과 |
| `output/scan_check_21.csv` | 원본 이미지 대조 기록(이미지 URL 포함) |
| `video/presentation.mp4` | 발표 영상 (슬라이드: `scripts/make_slides.py`) |

## 7. AI 도구 사용 고지
분석 코드 작성과 집계, 원본 이미지 판독 보조에 AI 도구(Anthropic Claude)를 사용했습니다. 모든 수치의 출처는 AI 출력이 아니라 위 원본(선관위 공식 결과, 선관위 정보공개 원자료, 개표상황표 이미지)이며, 각 대조는 스크립트와 기록 파일로 다시 확인할 수 있습니다.

---

### English summary
Using the shared competition files (commit `f69eca3`), I computed the ballot-sorter K value for the 18th–21st presidential elections with four aggregation methods and checked every input file against (a) the NEC precinct-level official results (all four archives), (b) the NEC disclosure files published by Newstapa (18th, 19th), and (c) a random sample of eight 21st-election tally-sheet images (32/32 values match). For 2022 the column meaning (classified vs. re-check) was confirmed against the archive's page-level tally-sheet readings.

Findings:
- In all four elections, the candidate with the higher unclassified rate belonged to the same party lineage (Saenuri / Liberty Korea / People Power). The winner-based K is therefore above 1 in 2012 and 2022 and below 1 in 2017 and 2025: its direction does not track who won.
- K depends on the aggregation method. For 2012: pooled 1.394, district median 1.467, Mantel–Haenszel 1.435.
- In 2012, districts with older voters had much higher unclassified rates for both leading candidates (ρ = 0.76), while K stayed within 1.17–1.46.

Data issues documented:
- A subtotal error in the 2017 Bonghwa-gun source row; the precinct rows reconcile exactly with the official count.
- 119 districts in the 2022 file disagree with official results; 2022 is analysed on the 129 matching districts only.
- The 2022 age columns are copied from earlier elections and are excluded.
- The 2025 file omits Ulleung-gun, which exactly explains its gap to the national totals.

Non-partisan: only officially published figures are used; no evaluation of candidates, parties or policies.
