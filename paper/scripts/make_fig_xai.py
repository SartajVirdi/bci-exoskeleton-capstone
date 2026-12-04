# XAI summary figure from outputs/xai CSVs (validation recordings only).
import re, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
B="/mnt/user-data/uploads/xai/"
eeg=pd.read_csv(B+"eeg_cnn_multigrasp_MI/eeg_gradcam_channel_mean_per_class.csv",index_col=0)
emg=pd.read_csv(B+"emg_cnn_multigrasp_realMove/emg_gradcam_channel_mean_per_class.csv",index_col=0)
def region(c):
    if re.match(r"^(Fp|AF)",c): return "Prefrontal"
    if re.match(r"^FT|^TP|^T\d",c): return "Temporal"
    if re.match(r"^FC",c): return "Fronto-central"
    if re.match(r"^F\d|^Fz",c): return "Frontal"
    if re.match(r"^CP",c): return "Centro-parietal"
    if re.match(r"^C\d|^Cz",c): return "Central"
    if re.match(r"^(P\d|Pz)",c): return "Parietal"
    return "Occipital"
eeg["reg"]=[region(c) for c in eeg.index]
order=["Prefrontal","Frontal","Fronto-central","Central","Temporal","Centro-parietal","Parietal","Occipital"]
g=eeg.groupby("reg").mean().loc[order]*1e6
print(eeg.groupby("reg").size().loc[order].to_dict()); print(g.round(2))
tw={"hEOG_L":.753,"hEOG_R":.514,"vEOG_U":.795,"vEOG_D":.416,"hEOG":.598,"vEOG":.538}
mg={"hEOG_L":.611,"hEOG_R":.368,"vEOG_U":.262,"vEOG_D":.240,"hEOG":.519,"vEOG":.171}
plt.rcParams.update({"font.size":7.5,"font.family":"serif"})
fig,ax=plt.subplots(1,3,figsize=(7.2,2.5),gridspec_kw={"width_ratios":[1.15,0.9,1.0]})
cls=["Cylindrical","Spherical","Lumbrical","Rest"]; cc=["#4292c6","#fd8d3c","#41ab5d","#de2d26"]
a=ax[0]; w=0.2; y=np.arange(len(order))
for i,c in enumerate(cls): a.barh(y+(i-1.5)*w,g[c].values,w*0.95,color=cc[i],label=c)
a.set_yticks(y); a.set_yticklabels(order); a.invert_yaxis()
a.set_xlabel(r"time-mean Grad-CAM ($\times10^{-6}$)"); a.set_title("(a) EEG-CNN, multigrasp MI",fontsize=8)
a.legend(fontsize=6,frameon=False,loc="upper center",bbox_to_anchor=(0.45,-0.28),ncol=4,columnspacing=0.8,handlelength=1.0)
b=ax[1]; M=emg.values*1e3
im=b.imshow(M,aspect="auto",cmap="viridis")
b.set_xticks(range(4)); b.set_xticklabels(["Cyl.","Sph.","Lum.","Rest"],fontsize=7)
b.set_yticks(range(7)); b.set_yticklabels([r.replace("EMG_","E").replace("ref","Ref") for r in emg.index],fontsize=7)
b.set_title("(b) EMG-CNN, multigrasp RM",fontsize=8)
cb=fig.colorbar(im,ax=b,fraction=0.06,pad=0.03); cb.set_label(r"Grad-CAM ($\times10^{-3}$)",fontsize=7); cb.ax.tick_params(labelsize=6)
c=ax[2]; names=list(tw); x=np.arange(len(names)); w=0.38
c.bar(x-w/2,[tw[n] for n in names],w,color="#74c476",label="Twist MI")
c.bar(x+w/2,[mg[n] for n in names],w,color="#006d2c",label="Multigrasp MI")
c.set_xticks(x); c.set_xticklabels([n.replace("EOG","") for n in names],fontsize=7)
c.set_ylim(0,1.0); c.set_ylabel("sum of mean |SHAP|"); c.set_title("(c) EOG-feat, SHAP",fontsize=8)
c.legend(fontsize=6,frameon=False,loc="upper right")
fig.tight_layout(); fig.subplots_adjust(bottom=0.27) if False else None; fig.savefig("/home/claude/paper/xai_gradcam.pdf"); print("ok")
