import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8,"axes.spines.top":False,"axes.spines.right":False,
 "axes.edgecolor":"#888","axes.labelcolor":"#222","xtick.color":"#444","ytick.color":"#444","axes.grid":True,
 "grid.color":"#e3e3e3","grid.linewidth":0.6,"axes.axisbelow":True,"legend.frameon":False})
BLUE,ORANGE,AQUA,YEL="#257de0","#f47230","#00b894","#f2a600"
W=174/25.4
def save(fig,name):
    fig.savefig(f"figures/{name}.eps",format="eps",bbox_inches="tight")
    fig.savefig(f"figures/{name}.tiff",dpi=600,bbox_inches="tight",pil_kwargs={"compression":"tiff_lzw"})
    fig.savefig(f"figures/{name}.png",dpi=200,bbox_inches="tight")
# Fig 1 split inflation
models=["nUr","nUc","oUc","nbc"]
data={"BugsRepo (complete, 2021-2024)":([0.665,0.690,0.695,0.691],[0.591,0.622,0.627,0.624]),
      "MSR 2013 (Eclipse + Mozilla titles)":([0.470,0.530,0.541,0.535],[0.513,0.537,0.542,0.539])}
fig,axs=plt.subplots(1,2,figsize=(W,2.6),sharey=True)
x=np.arange(4);w=0.36
for ax,(t,(r,tm)) in zip(axs,data.items()):
    b1=ax.bar(x-w/2-0.01,r,w,color=ORANGE,label="Random split (deduplicated)")
    b2=ax.bar(x+w/2+0.01,tm,w,color=BLUE,label="Temporal split")
    for xi,a,b in zip(x,r,tm):
        ax.text(xi,max(a,b)+0.012,f"{a-b:+.3f}",ha="center",fontsize=7,color="#222")
    ax.set_xticks(x,models);ax.set_title(t,fontsize=8.5,loc="left");ax.set_ylim(0.4,0.74)
axs[0].set_ylabel("Macro-F1 (test)")
h,l=axs[0].get_legend_handles_labels();fig.legend(h,l,loc="upper center",ncol=2,fontsize=7.5,bbox_to_anchor=(0.5,1.08))
fig.text(0.5,-0.04,"Numbers above bars: random minus temporal Macro-F1. Random = mean of 3 seeds.",ha="center",fontsize=7,color="#555")
save(fig,"fig1_split_inflation")
# Fig 2 calibration arrows on F1-QWK plane
cal={"MSR 2013":{"nominal, unweighted":((.513,.463),(.537,.423)),"nominal, balanced":((.532,.437),(.539,.440)),
                 "ordinal, unweighted":((.513,.467),(.544,.454)),"ordinal, balanced":((.474,.343),(.539,.444))},
     "BugsRepo":{"nominal, unweighted":((.591,.667),(.622,.640)),"nominal, balanced":((.619,.667),(.624,.652)),
                 "ordinal, unweighted":((.584,.677),(.627,.661)),"ordinal, balanced":((.625,.649),(.620,.669))}}
cols=[BLUE,ORANGE,AQUA,YEL]
fig,axs=plt.subplots(1,2,figsize=(W,2.9))
for ax,(t,d) in zip(axs,cal.items()):
    for c,(k,(a,b)) in zip(cols,d.items()):
        ax.annotate("",xy=b,xytext=a,arrowprops=dict(arrowstyle="-|>",color=c,lw=1.6,mutation_scale=9))
        ax.plot(*a,"o",ms=5,mfc="white",mec=c,mew=1.5); ax.plot(*b,"o",ms=5,color=c,label=k,mec="white",mew=0.8)
    ax.set_title(t,fontsize=8.5,loc="left");ax.set_xlabel("Macro-F1");ax.margins(0.12)
axs[0].set_ylabel("QWK")
axs[1].legend(loc="lower left",fontsize=7,title="Linear SVM",title_fontsize=7)
fig.text(0.5,-0.05,"Arrows go from raw decisions (open circle) to validation-calibrated thresholds (filled circle).",ha="center",fontsize=7,color="#555")
fig.tight_layout();save(fig,"fig2_calibration")
# Fig 3 transformers vs linear
tr={"MSR 2013":{"joint_ord":[.5396,.5319,.5495],"nominal_sev":[.5453,.5361,.5322],"single_sev":[.5287,.5165,.5270],"oUc":.5438,"nUr":.5125},
    "BugsRepo":{"joint_ord":[.6225,.6211,.6242],"nominal_sev":[.6280,.6274,.6275],"single_sev":[.6361,.6380,.6317],"oUc":.6272,"nUr":.5912}}
fig,axs=plt.subplots(1,2,figsize=(W,2.5))
for ax,(t,d) in zip(axs,tr.items()):
    names=["joint_ord","nominal_sev","single_sev"]
    for i,n in enumerate(names):
        v=d[n]; ax.plot(v,[i]*3,"o",ms=6,color=BLUE,mec="white",mew=0.8,alpha=0.95)
        ax.plot([np.mean(v)]*2,[i-0.22,i+0.22],color="#222",lw=1.4)
    ax.axvline(d["oUc"],color=ORANGE,lw=1.8);ax.axvline(d["nUr"],color="#888",lw=1.4,ls="--")
    ax.text(d["oUc"],2.55,"calibrated\nlinear (oUc)",color="#222",fontsize=6.8,ha="center",va="bottom",bbox=dict(fc="white",ec="none",pad=1))
    ax.text(d["nUr"],2.55,"uncalibrated\nlinear (nUr)",color="#555",fontsize=6.8,ha="center",va="bottom",bbox=dict(fc="white",ec="none",pad=1))
    ax.set_yticks(range(3),names);ax.set_ylim(-0.6,3.3);ax.set_title(t,fontsize=8.5,loc="left",pad=14)
    ax.set_xlabel("Macro-F1 (test)");ax.grid(axis="y",visible=False)
fig.text(0.5,-0.05,"Dots: DistilRoBERTa seeds 0-2; black tick: mean of seeds.",ha="center",fontsize=7,color="#555")
fig.tight_layout();save(fig,"fig3_transformers")
