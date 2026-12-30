"""분석 파일 ↔ 선관위 공식 투표구별 개표결과(아카이브 results.csv) 구시군 단위 전수 대조

사용법(인터넷 연결 필요):
    python scripts/verify_official.py <corrected_data 폴더> [출력 폴더]
공식 결과는 아래 4개 아카이브의 results/results.csv에서 직접 내려받는다.
출력: verify_official_summary.json, verify_20_district_diffs.csv
"""
import io, json, sys, urllib.request
from pathlib import Path
import pandas as pd

ARCH = {
    "18": "https://storage.googleapis.com/k18-archive/results/results.csv",
    "19": "https://storage.googleapis.com/k19-archive/results/results.csv",
    "20": "https://storage.googleapis.com/k20-tally-archive/results/results.csv",
    "21": "https://storage.googleapis.com/k21-tally-archive/results/results.csv",
}
SIDO = {"서울": "서울특별시", "부산": "부산광역시", "대구": "대구광역시", "인천": "인천광역시", "광주": "광주광역시",
        "대전": "대전광역시", "울산": "울산광역시", "세종": "세종특별자치시", "경기": "경기도", "강원": "강원도",
        "충북": "충청북도", "충남": "충청남도", "전북": "전라북도", "전남": "전라남도", "경북": "경상북도",
        "경남": "경상남도", "제주": "제주특별자치도"}


def load_official(key, text=None):
    if text is None:
        text = urllib.request.urlopen(ARCH[key]).read().decode("utf-8-sig")
    o = pd.read_csv(io.StringIO(text), dtype=str)
    nat = o[o["시도"] == "전국"]
    dist = o[(o["읍면동"] == "합계") & (o["시도"] != "전국")].copy()
    for c in dist.columns[4:]:
        dist[c] = pd.to_numeric(dist[c])
    return nat, dist


def run(data, out, texts=None):
    data, out = Path(data), Path(out); out.mkdir(parents=True, exist_ok=True)
    texts = texts or {}
    S = {}

    # ---- 18대: 계_후보·총투표수·선거인수·무효 를 구시군별 공식 결과와 비교
    nat, o = load_official("18", texts.get("18"))
    f = pd.read_csv(data / "nec18_newstapa_district.csv").dropna(subset=["구시군명"])
    f["시도"] = f["시도명"].map(SIDO)
    f["구시군"] = f["구시군명"].replace({"세종시": "세종특별자치시"})
    m = f.merge(o, on=["시도", "구시군"], how="left", indicator=True, suffixes=("", "_공식"))
    cols = [("계_박근혜", "새누리당 박근혜"), ("계_문재인", "민주통합당 문재인"), ("계_총투표수", "투표수"),
            ("선거인수", "선거인수_공식"), ("계_무효", "무효")]
    diff = {a: int((m[a] != m[b]).sum()) for a, b in cols}
    S["18대"] = {"파일 행": len(f), "공식 구시군": len(o), "병합 성공": int((m._merge == "both").sum()),
                "항목별 불일치 구시군 수": diff,
                "전국 공식(박근혜, 문재인)": [int(nat["새누리당 박근혜"].iloc[0]), int(nat["민주통합당 문재인"].iloc[0])]}

    # ---- 19대: 분류기 개표분(T) ≤ 공식 득표, 분류기 개표 비중
    nat, o = load_official("19", texts.get("19"))
    f = pd.read_csv(data / "nec19_classifier_district.csv")
    f["시도_"] = f["시도"].map(SIDO)
    f["구시군"] = f["구"].replace({"세종시": "세종특별자치시"})
    m = f.merge(o, left_on=["시도_", "구시군"], right_on=["시도", "구시군"], how="left", indicator=True)
    ok = m._merge == "both"
    over = m[ok & ((m["T문"] > m["더불어민주당 문재인"]) | (m["T홍"] > m["자유한국당 홍준표"]) | (m["T계"] > m["투표수"]))]
    share = (m.loc[ok, "T계"] / m.loc[ok, "투표수"])
    S["19대"] = {"파일 행": len(f), "병합 성공": int(ok.sum()),
                "파일값이 공식보다 큰 구시군": int(len(over)),
                "분류기 개표 비중(T계/공식 투표수) 최소·중앙값·전국": [round(float(share.min()), 4), round(float(share.median()), 4),
                                                       round(float(m.loc[ok, "T계"].sum() / m.loc[ok, "투표수"].sum()), 4)],
                "전국 공식(문재인, 홍준표)": [int(nat["더불어민주당 문재인"].iloc[0]), int(nat["자유한국당 홍준표"].iloc[0])]}

    # ---- 20대: (Y1+Y2), (L1+L2), vote_all 을 공식 득표·투표수와 비교 (파일은 2012년 행정구역 이름을 일부 사용)
    nat, o = load_official("20", texts.get("20"))
    o["시도"] = o["시도"].replace({"강원특별자치도": "강원도", "전북특별자치도": "전라북도"})
    f = pd.read_csv(data / "pe20res_corrected.csv")
    f["시도_"] = f["시도"].replace({"강원특별자치도": "강원도", "전북특별자치도": "전라북도"})
    alias = {("울산광역시", "울산남구"): ("울산광역시", "남구"), ("울산광역시", "울산동구"): ("울산광역시", "동구"),
             ("울산광역시", "울산북구"): ("울산광역시", "북구"), ("울산광역시", "울산울주군"): ("울산광역시", "울주군"),
             ("울산광역시", "울산중구"): ("울산광역시", "중구"), ("부산광역시", "진구"): ("부산광역시", "부산진구"),
             ("인천광역시", "남구"): ("인천광역시", "미추홀구"), ("경기도", "여주군"): ("경기도", "여주시"),
             ("충청남도", "세종시"): ("세종특별자치시", "세종특별자치시")}
    keys = [alias.get((a, b), (a, b)) for a, b in zip(f["시도_"], f["district"])]
    f["시도_k"], f["구_k"] = [k[0] for k in keys], [k[1] for k in keys]
    m = f.merge(o, left_on=["시도_k", "구_k"], right_on=["시도", "구시군"], how="left", indicator=True)
    ok = m._merge == "both"
    m["윤석열_차"] = m["Y1"] + m["Y2"] - m["윤석열"]
    m["이재명_차"] = m["L1"] + m["L2"] - m["이재명"]
    m["투표수_차"] = m["vote_all"] - m["투표수"]
    mm = m[ok]
    d = mm[(mm["윤석열_차"] != 0) | (mm["이재명_차"] != 0) | (mm["투표수_차"] != 0)]
    d[["시도_x", "district", "윤석열_차", "이재명_차", "투표수_차", "점검표시", "보정"]] \
        .rename(columns={"시도_x": "시도", "district": "구시군(파일 표기)"}) \
        .to_csv(out / "verify_20_district_diffs.csv", index=False, encoding="utf-8-sig")
    exact = mm[(mm["윤석열_차"] == 0) & (mm["이재명_차"] == 0)]
    exact[["시도_x", "district"]].rename(columns={"시도_x": "시도"}) \
        .to_csv(out / "verify_20_exact_districts.csv", index=False, encoding="utf-8-sig")
    S["20대"] = {"파일 행": len(f), "병합 성공": int(ok.sum()), "병합 실패(파일 표기)": m.loc[~ok, "district"].tolist(),
                "후보 2인 득표 모두 일치": int(len(exact)), "투표수 일치": int((mm["투표수_차"] == 0).sum()),
                "불일치 구시군": int(len(d)),
                "|차이| 합계(윤석열, 이재명)": [int(mm["윤석열_차"].abs().sum()), int(mm["이재명_차"].abs().sum())],
                "|차이| 최대 5곳": mm.assign(a=mm["윤석열_차"].abs() + mm["이재명_차"].abs())
                    .nlargest(5, "a")[["district", "윤석열_차", "이재명_차"]].values.tolist()}

    # ---- 21대: 투표구 '최종' 득표를 구시군 합산해 공식 결과와 비교
    nat, o = load_official("21", texts.get("21"))
    f = pd.read_csv(data / "k21_precinct_classified_recheck.csv")
    cands = {"이재명": "더불어민주당 이재명", "김문수": "국민의힘 김문수", "이준석": "개혁신당 이준석",
             "권영국": "민주노동당 권영국", "송진호": "무소속 송진호"}
    g = f.groupby(["시도명", "구시군명"], as_index=False)[[f"최종_{c}" for c in cands]].sum()
    m = g.merge(o, left_on=["시도명", "구시군명"], right_on=["시도", "구시군"], how="outer", indicator=True)
    both = m[m._merge == "both"]
    bad = sum(int((both[f"최종_{c}"] != both[v]).sum()) for c, v in cands.items())
    only_off = m[m._merge == "right_only"][["시도", "구시군"] + list(cands.values())]
    gap = {c: int(nat[v].iloc[0]) - int(f[f"최종_{c}"].sum()) for c, v in cands.items()}
    S["21대"] = {"파일 구시군": len(g), "공식 구시군": len(o), "병합 성공": int(len(both)),
                "후보별 불일치 셀 수": bad,
                "공식에만 있는 구시군": only_off.astype(str).values.tolist(),
                "공식 전국 − 파일 합계(후보별)": gap,
                "그 차이 = 공식에만 있는 구시군 득표 합": {c: gap[c] == int(only_off[v].sum()) for c, v in cands.items()}}

    json.dump(S, open(out / "verify_official_summary.json", "w"), ensure_ascii=False, indent=1)
    return S


if __name__ == "__main__":
    print(json.dumps(run(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "output"), ensure_ascii=False, indent=1))
