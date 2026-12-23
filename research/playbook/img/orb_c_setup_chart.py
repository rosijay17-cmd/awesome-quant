import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np

H,L=7413.75,7366.50; M=(H+L)/2; PDH=7431.50
E=7435.00; R=E-M; BE=E+R; T=E+2*R
np.random.seed(4)
# synthetic 5m path: OR chop (6 bars), drift up, breakout, run to target
closes=[7382,7400,7372,7410,7390,7396,  # OR 9:30-9:55
        7402,7409,7404,7418,7426,7435,   # 10:00-10:25 ; breakout above PDH at 10:25
        7442,7455,7468,7482,7476,7490,7503,7498,7512,7526]
opens=[7382.75]+closes[:-1]
fig,ax=plt.subplots(figsize=(12,7),dpi=150)
for i,(o,c) in enumerate(zip(opens,closes)):
    hi=max(o,c)+np.random.uniform(1,5); lo=min(o,c)-np.random.uniform(1,5)
    col="#2e9e5b" if c>=o else "#d9534f"
    ax.plot([i,i],[lo,hi],color=col,lw=1)
    ax.add_patch(Rectangle((i-0.3,min(o,c)),0.6,max(abs(c-o),0.5),color=col))
n=len(closes)
ax.add_patch(Rectangle((-0.5,L),6,H-L,facecolor="#4a90d9",alpha=0.12,edgecolor="#4a90d9"))
ax.text(2.5,L-8,"OPENING RANGE BOX\n9:30–9:55 (first 6 bars)",ha="center",fontsize=9,color="#2a6aa9",weight="bold")
def line(y,c,lab,ls="-"):
    ax.hlines(y,-0.8,n-0.3,color=c,ls=ls,lw=1.4)
    ax.text(n-0.2,y,f" {lab}  {y:.2f}",va="center",fontsize=9,color=c,weight="bold")
line(H,"#2a6aa9","OR high")
line(L,"#2a6aa9","OR low")
line(M,"#d9534f","STOP = OR middle (50%)","--")
line(PDH,"#8e44ad","Yesterday's high (PDH)",":")
line(E,"#000000","ENTRY (close above OR high AND PDH)")
line(BE,"#e67e22","1R → move stop to entry (breakeven)","--")
line(T,"#2e9e5b","TARGET = 2R")
ax.annotate("Entry bar:\nclosed above\nOR high + PDH\n(steady move, ER ≥ 0.30)",xy=(11,E),xytext=(6.3,E+35),
            arrowprops=dict(arrowstyle="->"),fontsize=9)
ax.annotate("",xy=(n-1.5,BE),xytext=(n-1.5,E),arrowprops=dict(arrowstyle="<->",color="#e67e22"))
ax.text(n-4.6,(E+BE)/2-4,f"1R = {R:.1f} pts\n= ${R*5:.0f} on 1 MES",fontsize=9,color="#e67e22",weight="bold")
ax.annotate("",xy=(n-1.5,E),xytext=(n-1.5,M),arrowprops=dict(arrowstyle="<->",color="#d9534f"))
ax.text(n-4.6,(E+M)/2+7,f"Risk = {R:.1f} pts\n= ${R*5:.0f} on 1 MES",fontsize=9,color="#d9534f",weight="bold")
ax.axvspan(5.5,n-0.5,color="#f5f5f5",zorder=0)
ax.text(13.5,L-8,"Entry window: 10:00–11:55 bars   ·   Time exit: 15:45 bar if neither stop nor target hit",fontsize=8,ha="center",color="#555")
ax.set_xlim(-0.8,n+7.5); ax.set_ylim(L-20,T+15)
ax.set_xticks([0,6,12,18]); ax.set_xticklabels(["9:30","10:00","10:30","11:00"])
ax.set_title("ORB C — long example (built on today's real OR and PDH; the breakout part is made up)\n"
             "Longs only when yesterday closed above the 20-day EMA (shorts are the mirror image)",fontsize=11)
ax.set_ylabel("MES price")
for s in ["top","right"]: ax.spines[s].set_visible(False)
plt.tight_layout(); plt.savefig("orb_c_setup.png")
