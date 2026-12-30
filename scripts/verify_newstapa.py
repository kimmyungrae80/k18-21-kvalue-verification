"""분석 파일 ↔ 뉴스타파 데이터 포털 원자료(선관위 정보공개 자료) 전수 대조

사용법:  python scripts/verify_newstapa.py <corrected_data 폴더> <뉴스타파 파일 폴더> [출력 폴더]
뉴스타파 파일(https://data.newstapa.org/datasets/18-19대-대선-투표지-분류기-운영결과)을 받아
  ns18.csv  = 18대_대선_투표지분류기_운영결과.csv
  ns19.xlsx = 19대_대선_투표지분류기_운영결과.xlsx
로 저장한 뒤 실행한다.
"""
import json, sys
from pathlib import Path
import pandas as pd

COLS19 = ["T계", "T유효", "T문", "T홍", "T안", "T유", "T심", "T기타", "T무효",
          "C계", "C문", "C홍", "C안", "C유", "C심", "C기타",
          "U계", "U유효", "U문", "U홍", "U안", "U유", "U심", "U기타", "U무효"]


def num(s):
    return pd.to_numeric(s.astype(str).str.replace(",", "").str.strip().replace({"-": "0", "": None, "nan": None}),
                         errors="coerce")


def run(data, ns, out):
    data, ns, out = Path(data), Path(ns), Path(out); out.mkdir(parents=True, exist_ok=True)
    S = {}

    # ---- 18대: 같은 이름의 숫자 컬럼을 구시군별로 모두 비교
    a = pd.read_csv(ns / "ns18.csv", encoding="utf-8-sig", dtype=str)
    a.columns = [c.strip() for c in a.columns]
    a = a[a["구시군명"].notna() & a["시도명"].notna()]
    f = pd.read_csv(data / "nec18_newstapa_district.csv")
    f = f[f["구시군명"].notna()]
    common = [c for c in f.columns if c in a.columns and c not in ("no", "시도명", "구시군명")]
    for c in common:
        a[c] = num(a[c])
    m = f.merge(a, on=["시도명", "구시군명"], how="outer", suffixes=("", "_ns"), indicator=True)
    both = m[m._merge == "both"]
    tol = {c: 0.011 if c in ("20대", "30대", "40대", "50대", "60대이상") else 0 for c in common}
    mism = {c: int(((both[c] - both[c + "_ns"]).abs() > tol[c]).sum()) for c in common}
    S["18대"] = {"뉴스타파 구시군 행": int(len(a)), "저장소 행": int(len(f)), "병합 성공": int(len(both)),
                "비교 컬럼 수": len(common), "불일치 셀이 있는 컬럼": {k: v for k, v in mism.items() if v},
                "모든 컬럼 일치": all(v == 0 for v in mism.values())}

    # ---- 19대: 투표구 단위 운영내역 → (1) 구시군 소계행 vs 저장소, (2) 투표구 합 vs 구시군 소계행
    b = pd.read_excel(ns / "ns19.xlsx", header=None, skiprows=4).iloc[:, :30]
    b.columns = ["시도", "구", "종류", "읍면동", "투표구"] + COLS19
    for c in COLS19:
        b[c] = num(b[c])
    is_sido = b["시도"].notna() & b["구"].isna() & b["종류"].isna()
    b["시도_ff"] = b["시도"].where(is_sido).ffill()
    is_gu = b["구"].notna() & b["종류"].isna()
    b["구_ff"] = b["구"].where(is_gu).ffill()
    b.loc[b["구_ff"] == "세종시", "시도_ff"] = "세종"   # 세종은 시도 소계행 없이 구시군 행만 있음
    sub = b[is_gu].copy()
    det = b[b["종류"].notna()].copy()
    agg = det.groupby(["시도_ff", "구_ff"], as_index=False)[COLS19].sum()
    chk = sub.merge(agg, on=["시도_ff", "구_ff"], suffixes=("", "_합"))
    internal = int(sum((chk[c] != chk[c + "_합"]).sum() for c in COLS19))
    bad = chk[[any(chk.loc[i, c] != chk.loc[i, c + "_합"] for c in COLS19) for i in chk.index]]
    rows = []
    for _, r in bad.iterrows():
        rows.append({"시도": r["시도_ff"], "구시군": r["구_ff"],
                     "차이(소계−투표구합)": {c: int(r[c] - r[c + "_합"]) for c in COLS19 if r[c] != r[c + "_합"]}})
    pd.DataFrame(rows).to_json(out / "verify_19_subtotal_vs_precinct.json", force_ascii=False, orient="records",
                               indent=1)
    f = pd.read_csv(data / "nec19_classifier_district.csv")
    m = f.merge(sub, left_on=["시도", "구"], right_on=["시도_ff", "구"], how="outer", suffixes=("", "_ns"),
                indicator=True)
    both = m[m._merge == "both"]
    mism = {c: int((both[c] != both[c + "_ns"]).sum()) for c in COLS19}
    S["19대"] = {"뉴스타파 개표단위 행": int(len(det)), "뉴스타파 구시군 소계 행": int(len(sub)),
                "투표구 합 ≠ 구시군 소계 셀 수": internal, "해당 구시군": rows,
                "저장소 행": int(len(f)), "병합 성공": int(len(both)),
                "병합 실패": m.loc[m._merge != "both", ["시도", "구", "시도_ff"]].astype(str).values.tolist()[:10],
                "불일치 셀이 있는 컬럼": {k: v for k, v in mism.items() if v},
                "모든 컬럼 일치": all(v == 0 for v in mism.values())}
    json.dump(S, open(out / "verify_newstapa_summary.json", "w"), ensure_ascii=False, indent=1)
    return S


if __name__ == "__main__":
    print(json.dumps(run(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "output"),
                     ensure_ascii=False, indent=1))
