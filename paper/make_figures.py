# Figs 2-4 for the EMSE manuscript: 119 mm wide (EMSE column), Arial/Liberation Sans lettering of 8 pt,
# panel letters a/b, no notes inside the figures (they are in the captions), hatching and markers so
# the figures stay readable in black and white. Run from this folder; writes into figures/.
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np
from pathlib import Path
OUT = Path(__file__).parent / "figures"
plt.rcParams.update({"font.family": ["Arial", "Liberation Sans", "DejaVu Sans"], "font.size": 8,
                     "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
                     "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
                     "pdf.fonttype": 42, "ps.fonttype": 42})
W = 119 / 25.4
BLUE, ORANGE, GREEN, PURPLE = "#2166ac", "#e08214", "#1b7837", "#762a83"

def save(fig, name):
    fig.savefig(OUT / f"{name}.eps", format="eps")
    fig.savefig(OUT / f"{name}.tiff", dpi=600, pil_kwargs={"compression": "tiff_lzw"})
    fig.savefig(OUT / f"{name}.png", dpi=600)
    plt.close(fig)

def fmt(v):
    return "0.00" if abs(v) < 0.005 else f"{v:+.2f}".replace("-", "−")

def label(ax, letter, name):
    ax.text(0.0, 1.03, f"{letter}  {name}", transform=ax.transAxes, fontsize=8, fontweight="bold", va="bottom")

# Fig. 2 random vs temporal split (Table 4)
models = ["nUr", "nUc", "oUc", "nbc"]
data = [("BugsRepo", [0.665, 0.690, 0.695, 0.691], [0.591, 0.622, 0.627, 0.624]),
        ("MSR 2013", [0.470, 0.530, 0.541, 0.535], [0.513, 0.537, 0.544, 0.539])]
fig, axs = plt.subplots(1, 2, figsize=(W, 2.5), sharey=True)
x = np.arange(4); w = 0.38
for ax, L, (t, r, tm) in zip(axs, "ab", data):
    ax.bar(x - w/2, r, w, color="white", edgecolor=ORANGE, hatch="////", lw=0.8, label="Random split (deduplicated)")
    ax.bar(x + w/2, tm, w, color=BLUE, edgecolor=BLUE, lw=0.8, label="Temporal split")
    for xi, a, b in zip(x, r, tm):
        ax.text(xi, max(a, b) + 0.015, fmt(a - b), ha="center", va="bottom", fontsize=8)
    ax.set_xticks(x, models); ax.set_ylim(0, 0.8); ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8]); label(ax, L, t)
axs[0].set_ylabel("Macro-F1 (test)")
h, l = axs[0].get_legend_handles_labels()
fig.legend(h, l, loc="lower center", ncol=2, bbox_to_anchor=(0.5, -0.02), fontsize=8, handlelength=1.4)
fig.subplots_adjust(left=0.12, right=0.99, top=0.88, bottom=0.24, wspace=0.08)
save(fig, "fig2_split_inflation")

# Fig. 3 calibration on the Macro-F1 / QWK plane
cal = [("MSR 2013", {"nominal, unweighted": ((.513, .463), (.537, .423)), "nominal, balanced": ((.532, .437), (.539, .440)),
                     "ordinal, unweighted": ((.513, .467), (.544, .454)), "ordinal, balanced": ((.474, .343), (.539, .444))}),
       ("BugsRepo", {"nominal, unweighted": ((.591, .667), (.622, .640)), "nominal, balanced": ((.619, .667), (.624, .652)),
                     "ordinal, unweighted": ((.584, .677), (.627, .661)), "ordinal, balanced": ((.625, .649), (.620, .669))})]
fig, axs = plt.subplots(1, 2, figsize=(W, 2.9))
for ax, L, (t, d) in zip(axs, "ab", cal):
    for c, m, (k, (a, b)) in zip([BLUE, ORANGE, GREEN, PURPLE], "os^D", d.items()):
        ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>", color=c, lw=1.0, mutation_scale=8, shrinkA=3, shrinkB=3))
        ax.plot(*a, m, ms=5, mfc="white", mec=c, mew=1.0); ax.plot(*b, m, ms=5, color=c, mec=c, label=k)
    ax.set_xlabel("Macro-F1"); ax.margins(0.15); label(ax, L, t)
axs[0].set_ylabel("QWK")
h, l = axs[1].get_legend_handles_labels()
fig.legend(h, l, loc="lower center", ncol=2, bbox_to_anchor=(0.5, -0.01), fontsize=8, handlelength=1.0, columnspacing=1.2)
fig.subplots_adjust(left=0.13, right=0.97, top=0.9, bottom=0.36, wspace=0.34)
save(fig, "fig3_calibration")

# Fig. 4 transformers vs linear models
tr = [("MSR 2013", {"joint_ord": [.5396, .5319, .5495], "nominal_sev": [.5453, .5361, .5322], "single_sev": [.5287, .5165, .5270], "oUc": .5438, "nUr": .5125}),
      ("BugsRepo", {"joint_ord": [.6225, .6211, .6242], "nominal_sev": [.6280, .6274, .6275], "single_sev": [.6361, .6380, .6317], "oUc": .6272, "nUr": .5912})]
names = ["joint_ord", "nominal_sev", "single_sev"]
fig, axs = plt.subplots(1, 2, figsize=(W, 2.3), sharey=True)
for ax, L, (t, d) in zip(axs, "ab", tr):
    for i, n in enumerate(names):
        v = d[n]; ax.plot(v, [i]*3, "o", ms=4.5, color=BLUE, mec="white", mew=0.5, zorder=3)
        ax.plot([np.mean(v)]*2, [i-0.25, i+0.25], color="black", lw=1.2, zorder=4)
    ax.vlines(d["oUc"], -0.6, 2.45, color=ORANGE, lw=1.4)
    ax.vlines(d["nUr"], -0.6, 2.45, color="#555555", lw=1.2, linestyles=(0, (4, 2)))
    ax.text(d["oUc"], 2.55, "oUc", ha="center", va="bottom", fontsize=8)
    ax.text(d["nUr"], 2.55, "nUr", ha="center", va="bottom", fontsize=8)
    ax.set_ylim(-0.6, 3.1); ax.set_yticks(range(3), names); ax.set_xlabel("Macro-F1 (test)")
    lo, hi = min(d["nUr"], min(min(d[n]) for n in names)), max(d["oUc"], max(max(d[n]) for n in names))
    ax.set_xlim(lo - 0.01, hi + 0.01); ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(4)); label(ax, L, t)
fig.subplots_adjust(left=0.2, right=0.97, top=0.88, bottom=0.2, wspace=0.16)
save(fig, "fig4_transformers")
