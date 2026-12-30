"""18~21대 대선 투표지분류기 K값: 집계 방법 민감도 · 연령 구성 · 선거 간 비교

사용법:  python scripts/analysis.py <corrected_data 폴더 경로>
출력:    output/*.json, output/*.csv, figures/*.png

모든 수치는 입력 CSV(공개 저장소 sechan9999/K18to21Election2, corrected_data)에서만 계산한다.
후보 표기는 원자료 표기를 그대로 쓴다. 이 스크립트는 현상을 집계할 뿐, 원인이나 후보·정당에 대한
평가를 담지 않는다.
"""
import json, sys, hashlib
from pathlib import Path
import numpy as np
import pandas as pd

DATA = Path(sys.argv[1] if len(sys.argv) > 1 else "corrected_data")
ROOT = Path(__file__).resolve().parent.parent
OUT, FIG = ROOT / "output", ROOT / "figures"
OUT.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)

checks = []  # (선거, 검사명, 통과여부, 세부)
def check(el, name, ok, detail=""):
    checks.append({"선거": el, "검사": name, "통과": bool(ok), "세부": detail})

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

# ------------------------------------------------------------------ 로드·표준화
# 표준 스키마: 시도, 구시군, cA, cB(분류표), uA, uB(미분류/재확인표), [over60]
# A = 각 선거 1위(당선) 후보, B = 2위 후보 (공식 결과 기준). 기준 후보를 바꾸면 K는 역수가 된다.
ELECTIONS = {}

n18 = pd.read_csv(DATA / "nec18_newstapa_district.csv")
n18 = n18[n18["구시군명"].notna()].copy()
ELECTIONS["18대(2012)"] = dict(
    A="박근혜", B="문재인", unit="구시군", u_label="미분류",
    df=pd.DataFrame({"시도": n18["시도명"], "구시군": n18["구시군명"],
                     "cA": n18["분류_박근혜"], "cB": n18["분류_문재인"],
                     "uA": n18["미분류_박근혜"], "uB": n18["미분류_문재인"],
                     "c_all": n18["분류_계"], "u_all": n18["미분류_계"],
                     "over60": n18["60대이상"] / 100}),
    file="nec18_newstapa_district.csv")

# 18대 내부 정합성
for c in ["박근혜", "문재인", "기타후보"]:
    lhs = n18[f"분류_{c}"] + n18[f"미분류_{c}"] + n18[f"수개표_{c}"]
    bad = (lhs != n18[f"계_{c}"]).sum()
    check("18대", f"분류+미분류+수개표=계 ({c}, 행별)", bad == 0, f"불일치 {bad}행 / {len(n18)}")
bad = (n18["분류_계"] + n18["미분류_계"] != n18["분류기개표_계"]).sum()
check("18대", "분류_계+미분류_계=분류기개표_계 (행별)", bad == 0, f"불일치 {bad}행")
bad = (n18["분류기개표_계"] + n18["수개표_계"] != n18["계_총투표수"]).sum()
check("18대", "분류기개표_계+수개표_계=계_총투표수 (행별)", bad == 0, f"불일치 {bad}행")
check("18대", "전국 합계 박근혜 = 15,773,128 (아카이브 공식결과 전국행)",
      n18["계_박근혜"].sum() == 15773128, f"{int(n18['계_박근혜'].sum()):,}")
check("18대", "전국 합계 문재인 = 14,692,632 (아카이브 공식결과 전국행)",
      n18["계_문재인"].sum() == 14692632, f"{int(n18['계_문재인'].sum()):,}")
p18 = pd.read_csv(DATA / "pe18res_corrected.csv")
m = p18.merge(n18, left_on=["P2", "M2"], right_on=["미분류_박근혜", "미분류_문재인"], how="left")
same = ((m["P1"] == m["분류_박근혜"]) & (m["M1"] == m["분류_문재인"])).sum()
check("18대", "pe18res(보정본)과 nec18(뉴스타파 원자료와 완전 일치)의 분류·미분류 값 일치 여부",
      False, f"4개 값 모두 같은 행 {int(same)} / pe18res {len(p18)}행 → pe18res는 사용하지 않고 nec18만 사용")

n19 = pd.read_csv(DATA / "nec19_classifier_district.csv")
p19 = pd.read_csv(DATA / "pe19res_corrected.csv")
for c in ["문", "홍", "안", "유", "심", "기타"]:
    bad = (n19[f"C{c}"] + n19[f"U{c}"] != n19[f"T{c}"]).sum()
    check("19대", f"C+U=T ({c}, 행별)", bad == 0, f"불일치 {bad}행 / {len(n19)}")
bad = (n19["C계"] + n19["U계"] != n19["T계"]).sum()
check("19대", "C계+U계=T계 (행별)", bad == 0, f"불일치 {bad}행")
bad = (n19["T유효"] + n19["T무효"] != n19["T계"]).sum()
check("19대", "T유효+T무효=T계 (행별)", bad == 0, f"불일치 {bad}행")
check("19대", "범위 주의: T문 합계는 분류기 개표분만 (공식 13,423,800과 다름이 정상)",
      True, f"T문 합계 {int(n19['T문'].sum()):,}")
a19 = n19.merge(p19[["구", "M1", "over60"]], left_on=["구", "C문"], right_on=["구", "M1"], how="left")
check("19대", "pe19res 연령 컬럼: 원출처(뉴스타파·선관위 자료)에 없음", False, "검증 불가 → 19대 연령 분석 제외 (규칙 3.5)")
ELECTIONS["19대(2017)"] = dict(
    A="문재인", B="홍준표", unit="구시군", u_label="미분류",
    df=pd.DataFrame({"시도": a19["시도"], "구시군": a19["구"], "cA": a19["C문"], "cB": a19["C홍"],
                     "uA": a19["U문"], "uB": a19["U홍"], "c_all": a19["C계"], "u_all": a19["U계"],
                     "over60": np.nan}),  # pe19res 연령 컬럼은 원출처 미확인 → 규칙 3.5에 따라 분석 제외
    file="nec19_classifier_district.csv (+pe19res_corrected.csv 연령)")

# 19대 민감도: 봉화군 소계행 오류 정정(뉴스타파 투표구 합 = 공식 결과와 일치, verify_newstapa_summary.json)
vn = json.load(open(OUT / "verify_newstapa_summary.json"))
bong = vn["19대"]["해당 구시군"][0]["차이(소계−투표구합)"]
a19c = a19.copy()
ib = a19c.index[a19c["구"] == "봉화군"]
for col, dv in bong.items():
    a19c.loc[ib, col] = a19c.loc[ib, col] - dv          # 정정값 = 소계 − (소계−투표구합) = 투표구합
check("19대", "봉화군 정정 후 T계 (투표구 합)", int(a19c.loc[ib, "T계"].iloc[0]) == 22808,
      f"{int(a19.loc[ib, 'T계'].iloc[0]):,} → {int(a19c.loc[ib, 'T계'].iloc[0]):,}")
DF19C = pd.DataFrame({"cA": a19c["C문"], "cB": a19c["C홍"], "uA": a19c["U문"], "uB": a19c["U홍"],
                      "c_all": a19c["C계"], "u_all": a19c["U계"], "over60": np.nan})

p20 = pd.read_csv(DATA / "pe20res_corrected.csv")
p18_ = pd.read_csv(DATA / "pe18res_corrected.csv"); p19_ = pd.read_csv(DATA / "pe19res_corrected.csv")
same60 = float((p20["over60"].round(6).values == p18_["over60"].round(6).values).mean())
same50 = float((p20["under50"].round(6).values == p19_["under50"].round(6).values).mean())
check("20대", "연령 컬럼이 2022년 값인가 (pe20.over60=pe18.over60, pe20.under50=pe19.under50 비율)",
      False, f"over60 {same60:.1%} 동일, under50 {same50:.1%} 동일 → 이전 선거 값 복사로 판단, 20대 연령 분석 제외")
# 20대 주 분석: 공식 결과와 후보 2인 득표가 정확히 일치하는 구시군만 사용 (verify_official.py 결과)
d20 = pd.read_csv(OUT / "verify_20_district_diffs.csv")
bad_keys = set(zip(d20["시도"], d20["구시군(파일 표기)"])) | {("충청북도", "청원군")}
exact20 = ~pd.Series([k in bad_keys for k in zip(p20["시도"], p20["district"])], index=p20.index)
check("20대", "공식 결과와 후보 2인 득표가 일치하는 구시군 (주 분석 대상)", exact20.sum() == 129,
      f"{int(exact20.sum())} / {len(p20)}")
DF20ALL = pd.DataFrame({"cA": p20["Y1"], "cB": p20["L1"], "uA": p20["Y2"], "uB": p20["L2"],
                        "c_all": p20["vote_all"] - p20["U_all"], "u_all": p20["U_all"], "over60": np.nan})
ELECTIONS["20대(2022)"] = dict(
    A="윤석열", B="이재명", unit="구시군(공식 결과와 일치하는 129곳)", u_label="미분류",
    df=pd.DataFrame({"시도": p20["시도"], "구시군": p20["district"], "cA": p20["Y1"], "cB": p20["L1"],
                     "uA": p20["Y2"], "uB": p20["L2"], "c_all": p20["vote_all"] - p20["U_all"],
                     "u_all": p20["U_all"], "over60": np.nan})[exact20],
    file="pe20res_corrected.csv (공식 결과 일치 129개 구시군)")

k21 = pd.read_csv(DATA / "k21_precinct_classified_recheck.csv")
cands21 = ["이재명", "김문수", "이준석", "권영국", "송진호"]
use = ~k21["구분"].astype(str).str.startswith("제외")
k = k21[use].copy()
for c in cands21:
    bad = (k[f"분류_{c}"] + k[f"재확인_{c}"] != k[f"최종_{c}"]).sum()
    check("21대", f"분류+재확인=최종 ({c}, 분석 대상 투표구 행별)", bad == 0, f"불일치 {bad}행 / {len(k)}")
check("21대", "분석 대상/제외 행", True, f"대상 {len(k):,}행, 제외 {(~use).sum():,}행 (구분='제외:*')")
k["c_all"] = k[[f"분류_{c}" for c in cands21]].sum(axis=1)
k["u_all"] = k[[f"재확인_{c}" for c in cands21]].sum(axis=1)
d21 = k.groupby(["시도명", "구시군명"], as_index=False)[
    ["분류_이재명", "분류_김문수", "재확인_이재명", "재확인_김문수", "c_all", "u_all"]].sum()
ELECTIONS["21대(2025)"] = dict(
    A="이재명", B="김문수", unit="구시군(투표구 합산)", u_label="재확인",
    df=pd.DataFrame({"시도": d21["시도명"], "구시군": d21["구시군명"], "cA": d21["분류_이재명"],
                     "cB": d21["분류_김문수"], "uA": d21["재확인_이재명"], "uB": d21["재확인_김문수"],
                     "c_all": d21["c_all"], "u_all": d21["u_all"], "over60": np.nan}),
    file="k21_precinct_classified_recheck.csv (투표구 → 구시군 합산)")

# ------------------------------------------------------------------ K 추정량
def estimators(df):
    d = df[(df[["cA", "cB", "uA", "uB"]] > 0).all(axis=1)].copy()
    cA, cB, uA, uB = (d[x].astype(float) for x in ["cA", "cB", "uA", "uB"])
    n = cA + cB + uA + uB
    d["K"] = (uA / uB) / (cA / cB)
    pooled = (uA.sum() / uB.sum()) / (cA.sum() / cB.sum())
    mh = (uA * cB / n).sum() / (uB * cA / n).sum()          # Mantel-Haenszel 공통 오즈비
    w = 1 / (1 / cA + 1 / cB + 1 / uA + 1 / uB)              # 역분산 가중 log K
    iv = float(np.exp((w * np.log(d["K"])).sum() / w.sum()))
    rA, rB = uA.sum() / (cA.sum() + uA.sum()), uB.sum() / (cB.sum() + uB.sum())
    rng = np.random.default_rng(20261230); boots = []
    idx = np.arange(len(d))
    for _ in range(2000):                                     # 구시군 단위 부트스트랩
        s = rng.choice(idx, len(idx))
        boots.append((uA.values[s] * cB.values[s] / n.values[s]).sum() /
                     (uB.values[s] * cA.values[s] / n.values[s]).sum())
    return d, {
        "단위 수": int(len(d)),
        "전국 합산 K": round(pooled, 4),
        "구시군 K 중앙값": round(float(d["K"].median()), 4),
        "구시군 K 사분위": [round(float(d["K"].quantile(.25)), 4), round(float(d["K"].quantile(.75)), 4)],
        "K>1 단위 비율": round(float((d["K"] > 1).mean()), 4),
        "Mantel-Haenszel K": round(float(mh), 4),
        "MH K 95% 부트스트랩": [round(float(np.quantile(boots, .025)), 4), round(float(np.quantile(boots, .975)), 4)],
        "역분산가중 기하평균 K": round(iv, 4),
        "미분류율 A(%)": round(100 * rA, 4), "미분류율 B(%)": round(100 * rB, 4),
        "미분류율 비 A/B": round(rA / rB, 4),
    }

results, perunit = {}, []
for el, cfg in ELECTIONS.items():
    d, est = estimators(cfg["df"])
    est.update({"A(1위)": cfg["A"], "B(2위)": cfg["B"], "단위": cfg["unit"], "분모 표": cfg["u_label"],
                "입력 파일": cfg["file"],
                "전체 미분류율(%)": round(100 * cfg["df"]["u_all"].sum() / (cfg["df"]["u_all"].sum() + cfg["df"]["c_all"].sum()), 3)})
    # 연령 구성과의 관계 (생태학적 상관: 구시군 단위, 개인 수준 해석 불가)
    if d["over60"].notna().sum() > 30:
        dd = d.dropna(subset=["over60"]).copy()
        dd["rA"] = dd["uA"] / (dd["uA"] + dd["cA"]); dd["rB"] = dd["uB"] / (dd["uB"] + dd["cB"])
        dd["r_all"] = dd["u_all"] / (dd["u_all"] + dd["c_all"])
        sp = lambda a, b: round(float(dd[a].rank().corr(dd[b].rank())), 3)
        est["스피어만 ρ(60대이상 비율, 전체 미분류율)"] = sp("over60", "r_all")
        est["스피어만 ρ(60대이상 비율, A 미분류율)"] = sp("over60", "rA")
        est["스피어만 ρ(60대이상 비율, B 미분류율)"] = sp("over60", "rB")
        dd["logK"] = np.log(dd["K"])
        est["스피어만 ρ(60대이상 비율, log K)"] = sp("over60", "logK")
        dd["q"] = pd.qcut(dd["over60"], 5, labels=["Q1(낮음)", "Q2", "Q3", "Q4", "Q5(높음)"])
        g = dd.groupby("q", observed=True).agg(cA=("cA", "sum"), cB=("cB", "sum"), uA=("uA", "sum"),
                                               uB=("uB", "sum"), c_all=("c_all", "sum"), u_all=("u_all", "sum"),
                                               over60_mean=("over60", "mean"), n=("K", "size"))
        g["rA%"] = 100 * g.uA / (g.uA + g.cA); g["rB%"] = 100 * g.uB / (g.uB + g.cB)
        g["r_all%"] = 100 * g.u_all / (g.u_all + g.c_all); g["K"] = (g.uA / g.uB) / (g.cA / g.cB)
        est["60대이상 5분위별"] = g[["n", "over60_mean", "r_all%", "rA%", "rB%", "K"]].round(4).reset_index().to_dict("records")
    if el.startswith("19"):
        _, e2 = estimators(DF19C)
        est["민감도: 봉화군 정정 시"] = {k: e2[k] for k in ["전국 합산 K", "Mantel-Haenszel K", "미분류율 A(%)", "미분류율 B(%)"]}
    if el.startswith("20"):
        _, e2 = estimators(DF20ALL)
        est["민감도: 공식 불일치 구시군 포함 전체 행"] = {k: e2[k] for k in ["단위 수", "전국 합산 K", "Mantel-Haenszel K",
                                                         "미분류율 A(%)", "미분류율 B(%)"]}
    results[el] = est
    d = d.assign(선거=el); perunit.append(d)

# 21대 투표구 단위: 투표 구분·판독방식별
k["K"] = (k["재확인_이재명"] / k["재확인_김문수"]) / (k["분류_이재명"] / k["분류_김문수"])
def grp(col):
    rows = []
    for key, g in k.groupby(col):
        cA, cB, uA, uB = (g[x].sum() for x in ["분류_이재명", "분류_김문수", "재확인_이재명", "재확인_김문수"])
        rows.append({col: key, "투표구 수": len(g), "재확인율 이재명(%)": round(100 * uA / (uA + cA), 3),
                     "재확인율 김문수(%)": round(100 * uB / (uB + cB), 3),
                     "전체 재확인율(%)": round(100 * g.u_all.sum() / (g.u_all.sum() + g.c_all.sum()), 3),
                     "합산 K": round((uA / uB) / (cA / cB), 4)})
    return rows
results["21대(2025)"]["투표 구분별"] = grp("구분")
results["21대(2025)"]["판독방식별"] = grp("판독방식")
fin = k[np.isfinite(k["K"]) & (k["K"] > 0)]
results["21대(2025)"]["투표구 K (유한값)"] = {"투표구 수": int(len(fin)), "중앙값": round(float(fin.K.median()), 4),
                                         "K>1 비율": round(float((fin.K > 1).mean()), 4)}

# 21대 최종 득표 합계 vs 공식 전국 합계 (아카이브 results.csv 전국행)
official21 = {"이재명": 17287513, "김문수": 14395639, "이준석": 2917523, "권영국": 344150, "송진호": 35791}
cov = {c: {"파일 최종(전체 행)": int(k21[f"최종_{c}"].sum()), "공식": v,
           "차이": int(v - k21[f"최종_{c}"].sum())} for c, v in official21.items()}
results["21대(2025)"]["공식 득표 대비 파일 범위"] = cov

meta = {"입력 데이터": "github.com/sechan9999/K18to21Election2 corrected_data",
        "파일 SHA-256": {p.name: sha(p) for p in sorted(DATA.glob("*.csv"))},
        "기준": "A=공식 결과 1위 후보, B=2위 후보. K=(uA/uB)/(cA/cB). 21대의 u는 '재확인'(최종-분류)."}
json.dump({"meta": meta, "results": results}, open(OUT / "results.json", "w"), ensure_ascii=False, indent=1)
pd.DataFrame(checks).to_csv(OUT / "internal_checks.csv", index=False, encoding="utf-8-sig")
pd.concat(perunit)[["선거", "시도", "구시군", "cA", "cB", "uA", "uB", "c_all", "u_all", "over60", "K"]] \
    .to_csv(OUT / "district_K.csv", index=False, encoding="utf-8-sig")
k[["시도명", "구시군명", "읍면동명", "투표구명", "구분", "판독방식", "PDF쪽", "분류_이재명", "분류_김문수",
   "재확인_이재명", "재확인_김문수", "K"]].to_csv(OUT / "k21_precinct_K.csv", index=False, encoding="utf-8-sig")
print(json.dumps(results, ensure_ascii=False, indent=1)[:12000])
print(pd.DataFrame(checks).to_string())

# ------------------------------------------------------------------ 모든 후보의 미분류율 (원자료 표기 정당명 병기)
allc = {
    "18대(2012)": [("새누리당 박근혜", n18["분류_박근혜"], n18["미분류_박근혜"]),
                  ("민주통합당 문재인", n18["분류_문재인"], n18["미분류_문재인"]),
                  ("기타 후보 합", n18["분류_기타후보"], n18["미분류_기타후보"])],
    "19대(2017)": [(p, n19[f"C{c}"], n19[f"U{c}"]) for p, c in
                  [("더불어민주당 문재인", "문"), ("자유한국당 홍준표", "홍"), ("국민의당 안철수", "안"),
                   ("바른정당 유승민", "유"), ("정의당 심상정", "심"), ("기타 후보 합", "기타")]],
    "20대(2022)": [("국민의힘 윤석열", p20["Y1"][exact20], p20["Y2"][exact20]),
                  ("더불어민주당 이재명", p20["L1"][exact20], p20["L2"][exact20])],
    "21대(2025)": [(p, k[f"분류_{c}"], k[f"재확인_{c}"]) for p, c in
                  [("더불어민주당 이재명", "이재명"), ("국민의힘 김문수", "김문수"), ("개혁신당 이준석", "이준석"),
                   ("민주노동당 권영국", "권영국"), ("무소속 송진호", "송진호")]],
}
rates = {el: [{"후보": p, "분류": int(c.sum()), "미분류(21대: 재확인)": int(u.sum()),
               "미분류율(%)": round(100 * u.sum() / (u.sum() + c.sum()), 3)} for p, c, u in v] for el, v in allc.items()}
json.dump(rates, open(OUT / "candidate_rates.json", "w"), ensure_ascii=False, indent=1)
for el, v in rates.items():
    print(el, [(r["후보"], r["미분류율(%)"]) for r in v])
