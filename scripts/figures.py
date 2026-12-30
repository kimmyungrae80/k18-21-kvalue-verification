"""output/results.json → figures/*.png  (색은 정당 색을 쓰지 않고 중립 색 2개만 사용)"""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parent.parent
for f in font_manager.findSystemFonts():
    if "NotoSansCJK-Regular" in f or "NanumGothic" in f:
        font_manager.fontManager.addfont(f)
plt.rcParams["font.family"] = ["Noto Sans CJK JP", "NanumGothic", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False
R = json.load(open(ROOT / "output" / "results.json"))["results"]
FIG = ROOT / "figures"; FIG.mkdir(exist_ok=True)
C1, C2, INK, MUTED = "#3B6EA8", "#C9822B", "#222222", "#888888"
EL = list(R)

# 1) 집계 방법별 K
fig, ax = plt.subplots(figsize=(8, 4.2))
methods = [("전국 합산 K", "o", "전국 합산"), ("구시군 K 중앙값", "s", "구시군 K 중앙값"),
           ("Mantel-Haenszel K", "D", "Mantel–Haenszel"), ("역분산가중 기하평균 K", "^", "역분산 가중")]
for j, (k, mk, lab) in enumerate(methods):
    ax.scatter([i + (j - 1.5) * 0.12 for i in range(len(EL))], [R[e][k] for e in EL], marker=mk, s=46,
               color=[C1, C2, INK, MUTED][j], label=lab, zorder=3)
for i, e in enumerate(EL):
    lo, hi = R[e]["구시군 K 사분위"]
    ax.plot([i + 0.27, i + 0.27], [lo, hi], color=C2, lw=1.2, alpha=.6)
ax.axhline(1, color=MUTED, lw=1, ls="--")
ax.set_xticks(range(len(EL)), [f"{e}\nA={R[e]['A(1위)']}, B={R[e]['B(2위)']}" for e in EL], fontsize=9)
ax.set_ylabel("K = (미분류 A/B) ÷ (분류 A/B)")
ax.set_title("같은 자료라도 집계 방법에 따라 K가 달라진다 (A=1위, B=2위 후보 기준)", fontsize=11)
ax.legend(fontsize=8, frameon=False, ncol=4, loc="upper center", bbox_to_anchor=(.5, -.2))
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(FIG / "fig1_K_by_method.png", dpi=200); plt.close(fig)

# 2) 후보별 미분류율 (21대는 재확인대상)
fig, ax = plt.subplots(figsize=(8, 4))
x = range(len(EL))
a = [R[e]["미분류율 A(%)"] for e in EL]; b = [R[e]["미분류율 B(%)"] for e in EL]
ax.bar([i - .18 for i in x], a, .36, color=C1, label="A: 1위 후보")
ax.bar([i + .18 for i in x], b, .36, color=C2, label="B: 2위 후보")
for i, e in enumerate(EL):
    ax.text(i - .18, a[i] + .08, f"{R[e]['A(1위)']}\n{a[i]:.2f}%", ha="center", fontsize=8)
    ax.text(i + .18, b[i] + .08, f"{R[e]['B(2위)']}\n{b[i]:.2f}%", ha="center", fontsize=8)
ax.set_xticks(list(x), EL); ax.set_ylabel("미분류율 (%)  = 미분류 ÷ (분류+미분류)")
ax.set_ylim(0, max(a + b) * 1.35)
ax.set_title("후보별 미분류율 (21대는 '재확인대상 투표지수' 기준)", fontsize=11)
ax.legend(frameon=False, fontsize=9); ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(FIG / "fig2_unclassified_rate.png", dpi=200); plt.close(fig)

# 3) 60대 이상 비율 5분위 × 미분류율, K
fig, axes = plt.subplots(1, 1, figsize=(6.5, 4.2)); axes = [axes]
for ax, e in zip(axes, [x for x in EL if "60대이상 5분위별" in R[x]]):
    q = R[e]["60대이상 5분위별"]
    xs = [r["over60_mean"] * 100 for r in q]
    ax.plot(xs, [r["rA%"] for r in q], "o-", color=C1, label=f"A {R[e]['A(1위)']}")
    ax.plot(xs, [r["rB%"] for r in q], "s-", color=C2, label=f"B {R[e]['B(2위)']}")
    ax.set_xlabel("구시군 60대 이상 비율 (5분위 평균, %)"); ax.set_ylabel("미분류율 (%)")
    ax2 = ax.twinx(); ax2.plot(xs, [r["K"] for r in q], "D--", color=MUTED, label="K (오른쪽 축)")
    ax2.set_ylabel("K", color=MUTED); ax2.set_ylim(0, 2)
    ax.set_title(f"{e}: ρ(60대+, 전체 미분류율)={R[e]['스피어만 ρ(60대이상 비율, 전체 미분류율)']}", fontsize=10)
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, fontsize=8, frameon=False, loc="upper left")
    ax.spines[["top"]].set_visible(False)
fig.suptitle("18대: 60대 이상 투표자 비중이 큰 구일수록 두 후보 모두 미분류율이 높다\nK는 1.17~1.46 범위 (구시군 단위 생태학적 상관)", fontsize=10)
fig.tight_layout(); fig.savefig(FIG / "fig3_age_quintile.png", dpi=200); plt.close(fig)

# 4) 21대 투표 구분·판독방식
g = R["21대(2025)"]["투표 구분별"]
fig, ax = plt.subplots(figsize=(7, 3.6))
lab = [f"{r['구분']}\n(n={r['투표구 수']:,})" for r in g]
ax.bar([i - .18 for i in range(len(g))], [r["재확인율 이재명(%)"] for r in g], .36, color=C1, label="이재명")
ax.bar([i + .18 for i in range(len(g))], [r["재확인율 김문수(%)"] for r in g], .36, color=C2, label="김문수")
for i, r in enumerate(g):
    ax.text(i, max(r["재확인율 이재명(%)"], r["재확인율 김문수(%)"]) + .12, f"K={r['합산 K']}", ha="center", fontsize=8)
ax.set_xticks(range(len(g)), lab, fontsize=9); ax.set_ylabel("재확인대상 비율 (%)")
ax.set_title("21대: 투표 구분별 재확인대상 비율 (투표구 합산)", fontsize=11)
ax.legend(frameon=False, fontsize=9); ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(FIG / "fig4_21_by_type.png", dpi=200); plt.close(fig)
print(sorted(p.name for p in FIG.glob("*.png")))
