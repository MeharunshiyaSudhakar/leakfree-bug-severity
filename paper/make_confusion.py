# Fig. 5: confusion matrices on the MSR 2013 temporal test set for nUr and oUc (row-normalised, with counts).
# Reads ../results/temporal_predictions.npz (saved by the original run); writes figures/fig5_confusion.{png,eps,tiff}.
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = Path(__file__).parent
plt.rcParams.update({"font.family": ["Arial", "Liberation Sans", "DejaVu Sans"], "font.size": 8, "axes.linewidth": 0.6,
                     "pdf.fonttype": 42, "ps.fonttype": 42})
z = np.load(HERE.parent / "results" / "temporal_predictions.npz"); y = z["y_true"]
def cmat(key):
    cm = np.zeros((3, 3), int); np.add.at(cm, (y, z[key]), 1); return cm
panels = [("a", "Uncalibrated (nUr)", cmat("nominal-unbal-raw")), ("b", "Calibrated (oUc)", cmat("ordinal-unbal-cal"))]
labels = ["low", "medium", "high"]
fig, axs = plt.subplots(1, 2, figsize=(119 / 25.4 - 0.09, 2.35), sharey=True)
for ax, (L, t, cm) in zip(axs, panels):
    pct = 100 * cm / cm.sum(1, keepdims=True)
    im = ax.imshow(pct, cmap="Blues", vmin=0, vmax=100)
    for i in range(3):
        for j in range(3):
            ax.text(j, i, f"{pct[i, j]:.1f}%\n({cm[i, j]:,})".replace(",", " "), ha="center", va="center",
                    fontsize=8, color="white" if pct[i, j] > 60 else "black", linespacing=1.1)
    ax.set_xticks(range(3), labels); ax.set_yticks(range(3), labels); ax.set_xlabel("Predicted severity")
    ax.tick_params(length=0)
    for s in ax.spines.values(): s.set_visible(False)
    ax.text(-0.02, 1.04, f"{L}  {t}", transform=ax.transAxes, fontsize=8, fontweight="bold", va="bottom")
axs[0].set_ylabel("True severity")
cb = fig.colorbar(im, ax=axs, fraction=0.035, pad=0.025)
cb.set_label("Share of true class (%)"); cb.outline.set_visible(False); cb.set_ticks([0, 50, 100])
fig.subplots_adjust(left=0.13, right=0.86, top=0.88, bottom=0.2, wspace=0.08)
out = HERE / "figures"
fig.savefig(out / "fig5_confusion.png", dpi=600, bbox_inches="tight")
fig.savefig(out / "fig5_confusion.eps", format="eps", bbox_inches="tight")
fig.savefig(out / "fig5_confusion.tiff", dpi=600, bbox_inches="tight", pil_kwargs={"compression": "tiff_lzw"})
