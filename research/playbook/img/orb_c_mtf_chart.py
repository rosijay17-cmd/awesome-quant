import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
PDH,ORH,ORL=7431.50,7413.75,7366.50; ORM=(ORH+ORL)/2; EMA_D=7309.15
# Daily sessions (from NT hourly; Dec 22 = NT daily bar). Dec 23 still live.
D=[("Mon 15",7070.75,7126.0,6957.5,6963.75),("Tue 16",6968.0,7058.5,6922.0,7040.5),
   ("Wed 17",7041.0,7276.75,7029.0,7247.75),("Thu 18",7251.25,7384.0,7218.5,7373.0),
   ("Mon 21",7380.0,7434.5,7354.5,7416.25),("Tue 22",7415.75,7431.5,7344.25,7383.5),
   ("Wed 23\n(live)",7391.0,7413.75,7353.75,7401.5)]
H="""7380.0 7386.25 7371.25 7381.25|7380.75 7385.75 7373.25 7373.5|7373.5 7376.5 7354.5 7361.5|7361.5 7379.75 7361.0 7376.0|7375.5 7381.5 7373.25 7379.0|7379.0 7400.5 7376.75 7394.75|7394.75 7395.25 7373.0 7389.75|7389.5 7395.0 7388.5 7394.0|7394.0 7399.25 7393.0 7394.5|7394.5 7400.25 7390.75 7396.75|7396.75 7405.25 7396.25 7401.25|7401.5 7408.25 7398.25 7402.5|7402.75 7415.5 7400.25 7414.25|7414.25 7414.75 7403.25 7408.0|7408.25 7417.5 7405.5 7407.75|7408.0 7434.5 7391.5 7395.0|7395.0 7431.25 7386.5 7422.25|7422.5 7428.25 7388.75 7392.5|7392.5 7412.25 7383.0 7407.75|7408.0 7410.75 7400.5 7405.0|7405.0 7407.5 7399.75 7406.25|7406.25 7421.5 7404.0 7414.5|7414.75 7421.25 7412.25 7416.25|7415.75 7431.5 7414.25 7426.0|7425.75 7425.75 7410.75 7413.75|7413.5 7425.25 7407.0 7423.0|7422.75 7425.0 7417.0 7422.25|7422.25 7425.25 7418.5 7419.0|7419.25 7419.5 7407.0 7412.25|7412.0 7413.25 7402.5 7410.25|7410.0 7411.5 7405.25 7405.25|7405.5 7405.5 7394.5 7398.25|7398.5 7405.0 7393.0 7396.5|7396.5 7402.0 7387.25 7391.75|7392.0 7393.5 7382.0 7393.0|7393.0 7396.0 7386.25 7388.25|7388.5 7391.0 7377.0 7378.0|7378.25 7382.5 7366.0 7378.5|7378.25 7390.25 7364.25 7370.5|7370.5 7386.75 7357.0 7368.75|7369.0 7376.0 7355.5 7365.5|7365.5 7367.0 7344.25 7357.25|7357.25 7386.75 7357.25 7382.5|7382.5 7383.75 7370.5 7371.75|7371.75 7389.75 7368.0 7384.75|7384.75 7391.75 7383.5 7390.75|7391.0 7398.75 7388.75 7390.75|7390.75 7397.0 7387.0 7389.0|7389.25 7390.75 7371.25 7373.75|7374.0 7377.0 7353.75 7363.5|7363.5 7368.0 7358.75 7366.5|7366.5 7374.5 7365.25 7370.25|7370.5 7374.5 7363.75 7366.25|7366.25 7370.5 7361.75 7369.75|7369.0 7395.75 7368.75 7392.75|7392.75 7394.75 7377.5 7390.25|7390.5 7397.75 7386.25 7389.5|7389.5 7397.0 7388.75 7394.25|7394.0 7397.75 7390.5 7393.25|7393.25 7401.0 7391.0 7397.0|7397.0 7405.75 7380.25 7384.5|7384.5 7413.75 7366.5 7410.0|7409.75 7413.75 7379.25 7385.75|7385.75 7398.75 7384.5 7396.75"""
H=[tuple(map(float,r.split())) for r in H.split("|")]
# 1H bars: Dec21 00Z .. Dec23 17Z close (23+23+18). ET open label = closeUTC-6h
def ema(v,n=20):
    k=2/(n+1); o=[v[0]]
    for x in v[1:]: o.append(o[-1]+k*(x-o[-1]))
    return o
H_ema=ema([b[3] for b in H])
F="""7382.75 7387.5 7366.5 7382.0|7382.25 7387.25 7377.5 7386.0|7386.0 7413.75 7385.0 7411.0|7411.0 7412.5 7401.5 7408.5|7408.5 7410.25 7399.25 7402.0|7401.75 7411.0 7399.75 7410.0|7409.75 7413.75 7402.75 7404.0|7404.0 7404.25 7397.5 7402.25|7402.25 7405.5 7398.5 7400.75|7400.5 7401.5 7380.5 7383.75|7383.75 7386.75 7379.25 7383.0|7383.0 7390.75 7382.25 7388.0|7387.75 7394.75 7387.5 7391.0|7391.0 7393.75 7385.25 7385.75|7385.75 7395.0 7383.75 7393.75|7393.5 7397.25 7391.0 7392.0|7392.0 7396.0 7389.75 7391.0|7391.0 7391.0 7385.0 7385.75|7385.75 7390.0 7384.5 7388.75|7388.75 7393.5 7387.5 7389.25|7389.5 7391.75 7385.75 7389.0|7389.0 7392.25 7386.0 7391.25|7391.0 7394.75 7390.25 7391.25|7391.25 7394.75 7390.5 7394.5|7394.25 7397.25 7392.5 7396.25|7396.25 7398.0 7394.5 7396.0|7395.75 7398.5 7395.5 7396.5|7396.75 7398.75 7393.75 7395.75|7395.75 7396.75 7390.5 7394.0|7394.25 7397.0 7394.0 7396.75|7396.75 7403.0 7395.75 7401.5"""
F=[tuple(map(float,r.split())) for r in F.split("|")]
G,R="#2e9e5b","#d9534f"
def candles(ax,bars,w=0.6):
    for i,(o,h,l,c) in enumerate(bars):
        col=G if c>=o else R
        ax.vlines(i,l,h,color=col,lw=1)
        ax.add_patch(Rectangle((i-w/2,min(o,c)),w,max(abs(c-o),0.25),color=col))
def level(ax,y,txt,col,ls="-",x1=None):
    ax.axhline(y,color=col,ls=ls,lw=1.4)
    ax.text(1.005,y,f"{txt} {y:.2f}",transform=ax.get_yaxis_transform(),color=col,va="center",fontsize=8.5,fontweight="bold")
fig,axs=plt.subplots(3,1,figsize=(13,15),gridspec_kw=dict(height_ratios=[1,1.1,1.1],hspace=0.42))
# DAILY
ax=axs[0]; candles(ax,[d[1:] for d in D],0.5)
ax.set_xticks(range(len(D))); ax.set_xticklabels([d[0] for d in D],fontsize=9)
level(ax,PDH,"PDH",'#8e44ad',':'); level(ax,EMA_D,"20-day EMA",'#e67e22','--')
ax.axhspan(PDH,7480,color=G,alpha=0.08); ax.text(0.1,PDH+12,"long entry zone = above PDH (and above OR high on the 5-min)",color=G,fontsize=9)
ax.annotate("Tue: tagged 7431.50,\nclosed weak (red)",(5,7431.5),(3.6,7455),fontsize=8.5,arrowprops=dict(arrowstyle="->"))
ax.annotate("Today: inside day so far\n(below Tue high, above Tue low)",(6,7391),(4.6,7150),fontsize=8.5,arrowprops=dict(arrowstyle="->"))
ax.set_title("DAILY — the side.  Yesterday closed 7383.50, above the 20-day EMA → LONGS ONLY  [YES]",loc="left",fontsize=11,fontweight="bold")
ax.set_ylim(6900,7490); ax.set_xlim(-0.6,7.6)
# 1H
ax=axs[1]; candles(ax,[b for b in H])
ax.plot(range(len(H)),H_ema,color='#e67e22',lw=1.5,label="1H 20 EMA")
lab=[];pos=[]
for i in range(len(H)):
    utc=i%23 if i<46 else i-46; day=["Mon 21","Tue 22","Wed 23"][min(i//23,2)]
    et=(utc-6)%24
    if et in (20,3,9,13): pos.append(i); lab.append(f"{day[:3]} {et}:00".replace("Mon 20:00","Sun 20:00").replace("Tue 20:00","Mon 20:00").replace("Wed 20:00","Tue 20:00"))
ax.set_xticks(pos); ax.set_xticklabels(lab,fontsize=8,rotation=0)
level(ax,PDH,"PDH",'#8e44ad',':'); level(ax,ORH,"OR high",'#2c6fad'); level(ax,ORL,"OR low",'#2c6fad'); level(ax,ORM,"OR mid (stop)",R,'--')
ax.axhspan(PDH,7445,color=G,alpha=0.08)
ax.axvspan(len(H)-3.5,len(H)-2.5,color='#2c6fad',alpha=0.10); ax.text(len(H)-3.4,7345,"9:30 open\nhour",fontsize=8,color='#2c6fad')
ax.annotate("lower highs since\nTue 7431.50",(23,7431.5),(30,7440),fontsize=8.5,arrowprops=dict(arrowstyle="->"))
ax.legend(loc="lower left",fontsize=8)
last=H[-1][3]; e=H_ema[-1]
ax.set_title(f"1-HOUR — the road.  Close {last:.2f} vs 20 EMA {e:.2f}: flat (just above), chopping 7354–7414 under PDH  [CAUTION]",loc="left",fontsize=11,fontweight="bold")
ax.set_ylim(7340,7448); ax.set_xlim(-1,len(H)+0.5)
# 5-MIN
ax=axs[2]; candles(ax,F)
ax.add_patch(Rectangle((-0.5,ORL),6,ORH-ORL,color='#2c6fad',alpha=0.10))
ax.axvspan(5.5,29.5,color='0.5',alpha=0.06)
level(ax,PDH,"PDH (door 2)",'#8e44ad',':'); level(ax,ORH,"OR high (door 1)",'#2c6fad'); level(ax,ORL,"OR low",'#2c6fad'); level(ax,ORM,"OR mid (stop)",R,'--')
ax.axhspan(PDH,7440,color=G,alpha=0.08); ax.text(8,7434,"ENTRY needs a 5-min CLOSE up here (above both doors)",color=G,fontsize=9,fontweight="bold")
ax.annotate("9:40 bar wicked to 7413.75,\nclosed 7411 — no close above",(2,7413.75),(3,7424),fontsize=8.5,arrowprops=dict(arrowstyle="->"))
ax.annotate("10:00 bar wicked again, closed 7404",(6,7413.75),(9.5,7418),fontsize=8.5,arrowprops=dict(arrowstyle="->"))
ax.set_xticks(range(0,len(F),6)); ax.set_xticklabels([f"{9+(30+5*i)//60}:{(30+5*i)%60:02d}" for i in range(0,len(F),6)],fontsize=9)
ax.text(17.5,7360,"entry window 10:00–11:55",fontsize=8.5,color='0.35',ha="center")
ax.set_title("5-MIN — the trigger.  Best close 7411 (9:40 bar, inside the box); in the 10:00–11:55 window 7404 → NO ENTRY  [NO]",loc="left",fontsize=11,fontweight="bold")
ax.set_ylim(7355,7442); ax.set_xlim(-1,len(F)+0.5)
fig.suptitle("ORB C — top-down on Wed Dec 23 (real NinjaTrader data)\nDaily = which side · 1H = is the road clear · 5-min = the actual entry",fontsize=13,fontweight="bold",y=0.995)
fig.text(0.5,0.01,"Alignment today: Daily [YES] long  ·  1H [CAUTION] flat, below PDH, lower highs  ·  5-min [NO] no close above OR high/PDH   →  1 of 3 = stand aside (and the rules said no trade anyway)",ha="center",fontsize=10.5,fontweight="bold",bbox=dict(fc="#fff8e1",ec="#e6a700"))
for a in axs: a.spines[['top','right']].set_visible(False); a.set_ylabel("MES")
plt.savefig("/tmp/claude-0/s/369941300819/scratchpad/charts/orb_c_mtf.png",dpi=110,bbox_inches="tight")
print(round(last,2),round(e,2), len(H))
