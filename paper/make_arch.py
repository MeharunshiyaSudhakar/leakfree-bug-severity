import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
plt.rcParams.update({"font.family":"DejaVu Sans"})
W,H=174/25.4,104/25.4
fig=plt.figure(figsize=(W,H)); ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,100); ax.set_ylim(0,60); ax.axis("off")
cols=[("1  Data sources","#e7f1fb","#257de0","two public datasets"),("2  Preparation","#e5f4e4","#2e8b57","done before any split"),
      ("3  Leak-free splitting","#f9eeda","#c98a00","no future data in training"),("4  Models","#efedff","#6a5acd","tuned on validation only"),
      ("5  Evaluation","#f9ece7","#d2691e","test set scored once")]
xs=[1,21,41,61,81]; cw=18
boxes={
0:["MSR 2013\n214,908 Eclipse and\nMozilla report titles\n(filed up to 2012)",
   "BugsRepo metadata\n+ Bugzilla REST API\ndescriptions\n71,781 Mozilla reports\n(2021–2024)"],
1:["Severity mapped to\n3 ordered levels:\nlow < medium < high",
   "Text normalised;\nexact duplicates\nremoved before\nany split"],
2:["Temporal split\n70 / 10 / 20\nby filing time",
   "Leakage assertions:\nno shared text,\nno future report\nin training",
   "Rolling origin (4)\nLeave-one-product-\nout (8 products)",
   "Random split, 3 seeds\n(contrast for RQ1)"],
3:["TF-IDF + linear SVM\nnominal or ordinal,\n± class weights",
   "Threshold calibration\n(cut-points tuned on\nvalidation; RQ2, RQ3)",
   "DistilRoBERTa\njoint_ord, nominal_sev,\nsingle_sev (RQ4)"],
4:["Metrics: Macro-F1,\nQWK, MAE,\nper-class recall",
   "Paired bootstrap,\nWilcoxon (folds),\nHolm correction",
   "Answers to\nRQ1–RQ4"]}
top=52
for i,(title,fill,edge,sub) in enumerate(cols):
    x=xs[i]
    ax.add_patch(FancyBboxPatch((x,1),cw,top-1,boxstyle="round,pad=0,rounding_size=1.2",fc="#fafafa",ec="#d0d0d0",lw=0.6))
    ax.text(x+cw/2,top+4.6,title,ha="center",va="center",fontsize=7.4,weight="bold",color=edge)
    ax.text(x+cw/2,top+1.9,sub,ha="center",va="center",fontsize=5.9,color="#555",style="italic")
    items=boxes[i]; n=len(items); gap=1.6
    h=(top-3-gap*(n-1))/n
    centers=[]
    for j,t in enumerate(items):
        y=top-1.5-(j+1)*h-j*gap
        last=(i==4 and j==n-1)
        ax.add_patch(FancyBboxPatch((x+1,y),cw-2,h,boxstyle="round,pad=0,rounding_size=0.8",
                     fc=edge if last else fill,ec=edge,lw=0.9))
        ax.text(x+cw/2,y+h/2,t,ha="center",va="center",fontsize=6.1,color="white" if last else "#1f1f1f",
                weight="bold" if last else "normal",linespacing=1.25)
        centers.append(y+h/2)
    if i==4:
        for a,b in zip(centers[:-1],centers[1:]):
            ax.add_patch(FancyArrowPatch((x+cw/2,a-h/2),(x+cw/2,b+h/2),arrowstyle="-|>",mutation_scale=7,color="#888",lw=0.8))
for i in range(4):
    ax.add_patch(FancyArrowPatch((xs[i]+cw+0.2,27),(xs[i+1]-0.2,27),arrowstyle="-|>",mutation_scale=11,color="#555",lw=1.3))
for ext in ("eps","tiff","png"):
    kw={"dpi":600,"pil_kwargs":{"compression":"tiff_lzw"}} if ext=="tiff" else ({"dpi":220} if ext=="png" else {})
    fig.savefig(f"figures/fig1_architecture.{ext}",format=ext,bbox_inches="tight",**kw)
