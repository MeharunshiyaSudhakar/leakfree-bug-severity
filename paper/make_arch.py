# Fig. 1: LeakFree-Sev architecture. Plain black-and-white, solid boxes only (Word-shape style).
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
plt.rcParams.update({"font.family": "Liberation Serif"})
W = 6.3
fig = plt.figure(figsize=(W, 7.4)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(0, 124); ax.axis("off")
LW = 1.0
def frame(x, y, w, h): ax.add_patch(Rectangle((x, y), w, h, fc="white", ec="black", lw=LW))
def box(x, y, w, h, head, body, hs=9, bs=8):
    frame(x, y, w, h); cx = x + w/2
    ax.text(cx, y + h - 2.2, head, ha="center", va="top", fontsize=hs, weight="bold")
    ax.text(cx, y + h - 6.2, body, ha="center", va="top", fontsize=bs, linespacing=1.25)
def title(y, t): ax.text(50, y, t, ha="center", va="top", fontsize=9, weight="bold")
def arrow(p, q): ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=10, color="black", lw=LW, shrinkA=0, shrinkB=0))
frame(2, 103, 96, 20); title(121.2, "1. Data collection")
box(5, 105, 43, 12.5, "MSR 2013", "210,116 Eclipse and Mozilla report titles\nfiled up to 2012", hs=8.5)
box(52, 105, 43, 12.5, "BugsRepo + Bugzilla REST API", "71,607 Mozilla reports with descriptions\nfiled 2021–2024", hs=8.5)
box(2, 84, 96, 14, "2. Pre-processing and deduplication", "Severity mapped to an ordinal scale: low < medium < high\nText lower-cased and normalised; exact duplicates removed before any split")
arrow((50, 103), (50, 98))
frame(2, 53, 96, 26); title(77.2, "3. Leak-free splitting")
ax.text(50, 73.0, "Leakage assertions: no text shared across splits; no later report in training", ha="center", va="top", fontsize=8)
box(4, 55, 29.5, 13.5, "Temporal split", "70 / 10 / 20 by filing time\nUsed by: all models", hs=8.5)
box(35.25, 55, 29.5, 13.5, "Robustness splits", "Rolling origin (4 windows)\nLeave-one-product-out (8)\nUsed by: linear models", hs=8.5)
box(66.5, 55, 29.5, 13.5, "Random-split contrast", "With and without duplicates\n3 seeds (RQ1)\nUsed by: linear models", hs=8.5)
arrow((50, 84), (50, 79))
frame(2, 27, 96, 21); title(46.2, "4. Model training (training set only)")
box(5, 29, 43, 13, "Linear models", "TF-IDF word 1–2-grams + linear SVM\nNominal or ordinal; with or without class weights", hs=8.5)
box(52, 29, 43, 13, "Transformer models", "Fine-tuned DistilRoBERTa\njoint_ord, nominal_sev, single_sev (3 seeds)", hs=8.5)
arrow((50, 53), (50, 48))
box(2, 15, 96, 8.5, "5. Threshold calibration", "Class offsets (nominal) or two cut-points (ordinal) tuned for Macro-F1 on the validation set")
arrow((50, 27), (50, 23.5))
box(2, 0.5, 96, 10.5, "6. Evaluation on the test set (scored once)", "Macro-F1, QWK, MAE, per-class recall; paired bootstrap, Wilcoxon and Holm correction  →  RQ1–RQ4")
arrow((50, 15), (50, 11))
fig.savefig("figures/fig1_architecture.png", dpi=600, bbox_inches="tight", pad_inches=0.05)
fig.savefig("figures/fig1_architecture.eps", format="eps", bbox_inches="tight", pad_inches=0.05)
fig.savefig("figures/fig1_architecture.tiff", dpi=600, bbox_inches="tight", pad_inches=0.05, pil_kwargs={"compression": "tiff_lzw"})
