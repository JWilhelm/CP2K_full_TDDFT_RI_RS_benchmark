# Figure of the exciton descriptors of unrestricted calculations: (a) indigo, closed shell, RKS and UKS; (b) phenalenyl radical; (c) run time
import re,glob,os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
plt.rcParams.update({"font.family":"Liberation Sans","mathtext.fontset":"custom","mathtext.it":"Liberation Sans:italic","mathtext.rm":"Liberation Sans","font.size":9})
here=os.path.dirname(os.path.abspath(__file__))
def read(d):
    t=open(f"{here}/{d}/run.out",errors="ignore").read()
    e={int(m[1]):(float(m[2]),float(m[3])) for m in re.finditer(r"TDDFPT\|\s+(\d+)\s+(\d+\.\d{5})\s+\S+\s+\S+\s+\S+\s+(\S+E\S+)\s*\n",t)}
    b=t[t.index("n      c_n "):]
    x={int(m[1]):float(m[2]) for m in re.finditer(r"^\s+(\d+)\s+\d\.\d{3}\s+\S+\s+\S+\s+\S+\s+(\d+\.\d{4})\s+\S+\s*$",b,re.M)}
    return [(e[n][0],x[n],e[n][1]) for n in sorted(x)]
rks,uks,rad=read("indigo_rks"),read("indigo_uks"),read("phenalenyl")
sing=[u for u in uks if min(abs(u[0]-r[0])+abs(u[1]-r[1]) for r in rks)<2e-3]; trip=[u for u in uks if u not in sing]
print("states",len(rks),len(uks),"same as RKS",len(sing),"largest difference of d_exc (A)",max(min(abs(u[1]-r[1])+10*abs(u[0]-r[0]) for u in uks) for r in rks), "f of others", max(t[2] for t in trip))
tm={v:max(float(x[-1]) for x in (re.findall(r"^ CP2K  .*?(\S+)\s*$",open(f).read(),re.M) for f in glob.glob(f"{here}/time_{v}/run_*.out")) if x) for v in "FT"}  # slowest run
print(tm)
fig,ax=plt.subplots(1,3,figsize=(7.2,2.75),gridspec_kw={"width_ratios":[1.25,1.0,0.8]})
a=ax[0]
a.plot([r[0] for r in rks],[r[1] for r in rks],"o",ms=8,mfc="none",mec="black",mew=1.3,label="without UKS, singlet states")
a.plot([r[0] for r in sing],[r[1] for r in sing],"x",ms=5,color="C3",mew=1.4,label="with UKS, singlet states")
a.plot([r[0] for r in trip],[r[1] for r in trip],"+",ms=6,color="C0",mew=1.4,label="with UKS, triplet states")
a.set_title("Indigo",fontsize=9); a.set_xlim(0,5); a.set_ylim(2,9); a.xaxis.set_major_locator(MultipleLocator(1))
b=ax[1]; b.plot([r[0] for r in rad],[r[1] for r in rad],"x",ms=5,color="C3",mew=1.4,label="with UKS")
b.set_title("Phenalenyl radical",fontsize=9); b.set_xlim(0,5); b.set_ylim(2,9); b.xaxis.set_major_locator(MultipleLocator(1))
for q,l in zip(ax,"abc"): q.text(0.03,0.96,f"({l})",transform=q.transAxes,fontweight="bold",ha="left",va="top")
for q in ax[:2]:
    q.set_xlabel("Excitation energy (eV)"); q.set_ylabel("Root-mean-square\nelectron-hole distance (Å)"); q.yaxis.set_major_locator(MultipleLocator(1))
    q.legend(loc="upper right",frameon=True,fancybox=False,edgecolor="black",facecolor="white",framealpha=1,fontsize=7.5)
c=ax[2]; c.bar([0,1],[tm["F"],tm["T"]],width=0.6,color=["0.6","C3"]); c.set_xticks([0,1]); c.set_xticklabels(["off","on"]); c.set_xlabel("EXCITON_DESCRIPTORS"); c.set_ylim(0,250)
c.set_ylabel("Run time (s)"); c.set_title("Phenalenyl radical",fontsize=9); c.yaxis.set_major_locator(MultipleLocator(50)); c.set_xlim(-0.6,1.6)
for q in ax: q.grid(True,color="0.85",linewidth=0.5); q.set_axisbelow(True)
fig.tight_layout(w_pad=1.0); fig.savefig(f"{here}/exciton_descriptors_uks.png",dpi=300)
