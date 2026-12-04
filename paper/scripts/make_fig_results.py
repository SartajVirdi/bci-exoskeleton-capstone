# Grouped bars of test balanced accuracy with 95% recording-bootstrap CIs.
# 6-electrode EMG pipeline (outputs/emg_noref/compare_noref.md); EEG/EOG unchanged.
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

br = ["EEG-CNN","EEG-feat","EMG-CNN","EMG-feat","EOG-feat","4-branch","5-branch"]
col = ["#9ecae1","#4292c6","#fdae6b","#e6550d","#74c476","#9e9ac8","#54278f"]
# (value, lo, hi) per branch
RM = {
 "Twist (chance .333)":      [(.386,.352,.433),(.496,.469,.524),(.479,.415,.545),(.512,.447,.566),(.443,.377,.513),(.582,.478,.683),(.619,.540,.707)],
 "Multigrasp (chance .250)": [(.389,.341,.447),(.442,.403,.479),(.739,.673,.792),(.672,.592,.739),(.588,.497,.683),(.784,.711,.844),(.805,.726,.871)],
 "Reaching (chance .143)":   [(.143,.143,.143),(.201,.183,.218),(.528,.474,.579),(.415,.368,.466),(.225,.189,.263),(.556,.496,.616),(.564,.509,.617)],
}
MI = {
 "Twist (chance .333)":      [(.435,.384,.485),(.441,.403,.481),(.334,.323,.342),(.334,.330,.338),(.486,.438,.535),(.484,.428,.541),(.496,.439,.551)],
 "Multigrasp (chance .250)": [(.321,.274,.384),(.336,.309,.369),(.259,.245,.276),(.251,.249,.254),(.519,.413,.628),(.360,.324,.406),(.516,.412,.627)],
 "Reaching (chance .167)":   [(.196,.173,.223),(.184,.169,.204),(.174,.159,.189),(.188,.175,.205),(.206,.176,.236),(.205,.178,.237),(.213,.171,.254)],
}
chance = {"RM":[1/3,1/4,1/7], "MI":[1/3,1/4,1/6]}

plt.rcParams.update({"font.size":8,"font.family":"serif"})
fig, axs = plt.subplots(1,2,figsize=(7.2,2.7),sharey=True)
for ax,(name,D) in zip(axs,[("RM",RM),("MI",MI)]):
    w=0.11
    for g,(k,v) in enumerate(D.items()):
        for i,(m,lo,hi) in enumerate(v):
            x=g+(i-3)*w
            ax.bar(x,m,w*0.92,color=col[i],label=br[i] if g==0 else None,edgecolor="none")
            ax.errorbar(x,m,yerr=[[m-lo],[hi-m]],color="k",lw=0.6,capsize=1.2)
        c=chance[name][g]
        ax.hlines(c,g-0.45,g+0.45,colors="r",linestyles="--",lw=0.9,label="chance" if g==0 else None)
    ax.set_xticks(range(3)); ax.set_xticklabels([k.split(" (")[0] for k in D])
    ax.set_title("Real movement (RM)" if name=="RM" else "Motor imagery (MI)")
    ax.set_ylim(0,0.9); ax.grid(axis="y",lw=0.3,alpha=0.5)
axs[0].set_ylabel("Balanced accuracy")
h,l=axs[0].get_legend_handles_labels()
fig.legend(h,l,loc="lower center",ncol=8,frameon=False,fontsize=7,bbox_to_anchor=(0.5,-0.02))
fig.tight_layout(rect=(0,0.08,1,1))
fig.savefig("/home/claude/paper/fig_results.pdf")
print("ok")
