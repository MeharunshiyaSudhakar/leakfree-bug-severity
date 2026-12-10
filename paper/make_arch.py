# Plain black-and-white architecture diagram (Word-shape style): white boxes, black outlines, serif text.
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
plt.rcParams.update({"font.family":"Liberation Serif","font.size":8.5})
W,H=150/25.4,168/25.4
fig=plt.figure(figsize=(W,H)); ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,100); ax.set_ylim(0,112); ax.axis("off")
def box(x,y,w,h,text,bold=False,lw=0.9,dashed=False):
    ax.add_patch(Rectangle((x,y),w,h,fc="white",ec="black",lw=lw,ls=(0,(4,2)) if dashed else "-"))
    ax.text(x+w/2,y+h/2,text,ha="center",va="center",fontsize=8.5,linespacing=1.3,weight="bold" if bold else "normal")
    return (x,y,w,h)
def arrow(p,q):
    ax.add_patch(FancyArrowPatch(p,q,arrowstyle="-|>",mutation_scale=9,color="black",lw=0.9,shrinkA=0,shrinkB=0))
def bot(b): x,y,w,h=b; return (x+w/2,y)
def top(b): x,y,w,h=b; return (x+w/2,y+h)
# row 1: data sources
d1=box(6,98,40,11,"MSR 2013 dataset\n210,116 Eclipse and Mozilla report titles\n(filed up to 2012)")
d2=box(54,98,40,11,"BugsRepo metadata + Bugzilla REST API\n71,607 Mozilla reports with descriptions\n(2021–2024)")
# row 2: preparation
p=box(18,82,64,10,"Pre-processing\nseverity mapped to low < medium < high;\ntext normalised; exact duplicates removed before any split")
arrow(bot(d1),(top(p)[0]-12,top(p)[1])); arrow(bot(d2),(top(p)[0]+12,top(p)[1]))
# row 3: splitting, with dashed side boxes for the extra splits
s=box(31,62,38,14,"Leak-free splitting\ntemporal split 70 / 10 / 20\nby filing time; leakage\nassertions (no shared text,\nno future report in training)")
arrow(bot(p),top(s))
r=box(1,63,25,12,"Robustness splits\n(linear models)\nrolling origin (4);\nleave-one-product-out (8)",dashed=True)
c=box(74,63,25,12,"RQ1 contrast\n(linear models)\nrandom split with and\nwithout duplicates (3 seeds)",dashed=True)
ax.plot([s[0],r[0]+r[2]],[69,69],color="black",lw=0.9,ls=(0,(4,2)))
ax.plot([s[0]+s[2],c[0]],[69,69],color="black",lw=0.9,ls=(0,(4,2)))
# row 4: models
m1=box(3,36,44,13,"Linear models\nTF-IDF + linear SVM;\nnominal or ordinal, \u00b1 class weights")
m2=box(53,36,44,13,"Transformer models\nDistilRoBERTa: joint_ord,\nnominal_sev, single_sev")
arrow((s[0]+8,s[1]),top(m1)); arrow((s[0]+s[2]-8,s[1]),top(m2))
ax.text(50,55.5,"training set",ha="center",va="center",fontsize=7.5,style="italic")
# row 5: calibration
k=box(18,19,64,9,"Threshold calibration\ncut-points tuned on the validation set")
arrow(bot(m1),(k[0]+12,k[1]+k[3])); arrow(bot(m2),(k[0]+k[2]-12,k[1]+k[3]))
# row 6: evaluation
e=box(6,2,88,11,"Evaluation on the test set (scored once)\nMacro-F1, QWK, MAE, per-class recall; paired bootstrap, Wilcoxon, Holm → RQ1–RQ4")
arrow(bot(k),top(e))
for ext in ("eps","tiff","png"):
    kw={"dpi":600,"pil_kwargs":{"compression":"tiff_lzw"}} if ext=="tiff" else ({"dpi":220} if ext=="png" else {})
    fig.savefig(f"figures/fig1_architecture.{ext}",format=ext,bbox_inches="tight",pad_inches=0.05,**kw)
