"""20대 pe20res 컬럼 의미 확인: Y1·L1 = 분류표, Y2·L2 = 재확인대상(미분류)인가?

k20 아카이브의 쪽별 개표상황표 판독값(results/digitization.csv, 판독 상태 ok/ok_reread)을 구시군별로 합산해
pe20res의 Y1/L1/Y2/L2와 비율을 비교한다. 판독값은 기계 판독이라 정확 일치가 아니라 '의미 확인'용이다.
사용법: python scripts/verify_20_semantics.py <corrected_data 폴더> [digitization.csv 경로 또는 URL] [출력 폴더]
"""
import io, json, sys, urllib.request
from pathlib import Path
import pandas as pd

URL = "https://storage.googleapis.com/k20-tally-archive/results/digitization.csv"


def run(data, dig=None, out="output", text=None):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    if text is None:
        src = dig or URL
        text = (urllib.request.urlopen(src).read().decode("utf-8-sig") if str(src).startswith("http")
                else Path(src).read_text(encoding="utf-8-sig"))
    d = pd.read_csv(io.StringIO(text), dtype=str)
    for c in ["g_cl_윤석열", "g_cl_이재명", "g_rc_윤석열", "g_rc_이재명"]:
        d[c] = pd.to_numeric(d[c], errors="coerce").fillna(0)
    d["good"] = d["status"].isin(["ok", "ok_reread"])
    g = d.groupby("district").agg(n=("page", "size"), good=("good", "mean"), regions=("region", "nunique"),
                                  cly=("g_cl_윤석열", "sum"), cll=("g_cl_이재명", "sum"),
                                  rcy=("g_rc_윤석열", "sum"), rcl=("g_rc_이재명", "sum")).reset_index()
    f = pd.read_csv(Path(data) / "pe20res_corrected.csv")
    f = f[~f["district"].duplicated(keep=False)]               # 같은 이름의 구가 여러 시도에 있으면 제외
    m = f.merge(g[g["regions"] == 1], on="district")
    hi = m[m["good"] >= 0.95].copy()
    for a, b in [("Y1", "cly"), ("L1", "cll"), ("Y2", "rcy"), ("L2", "rcl")]:
        hi[f"비율_{a}"] = hi[b] / hi[a]
    S = {"판독 상태 ok·ok_reread 비율 95% 이상 구시군 수": int(len(hi)),
         "판독합 / 파일값 비율 중앙값": {a: round(float(hi[f"비율_{a}"].median()), 3) for a in ["Y1", "L1", "Y2", "L2"]},
         "비교 표": hi[["district", "good", "Y1", "cly", "L1", "cll", "Y2", "rcy", "L2", "rcl"]].round(3).values.tolist()}
    json.dump(S, open(out / "verify_20_semantics.json", "w"), ensure_ascii=False, indent=1)
    return S


if __name__ == "__main__":
    a = sys.argv
    print(json.dumps(run(a[1], a[2] if len(a) > 2 else None, a[3] if len(a) > 3 else "output"), ensure_ascii=False, indent=1))
