# ACUITY47 側面断面（分割 z'=6.6、縁 z'=16.6、ワッシャー案a、Fly裏返し、床厚は暫定の案A）
import math, sys, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
plt.rcParams['font.family']='Hiragino Sans GB'; plt.rcParams['axes.unicode_minus']=False
th=math.radians(7); t=math.tan(th); c=math.cos(th); s_=math.sin(th)
YO,YC,RIM,FL,SPL=46.6,38.6,16.6,1.0,6.6
PB,PT,WS=9.1,10.6,11.1          # プレート下面・上面・ワッシャー上面(=ポケット天井)
zb=lambda y:-1.0-(y+YO)*t
Z0=(-YO)*s_+zb(-YO)*c
W=lambda y,z:(y*c-z*s_, y*s_+z*c-Z0)
def P(ax,pts,**k): ax.add_patch(Polygon([W(*p) for p in pts],closed=True,**k))
def L(ax,pts,**k):
    q=[W(*p) for p in pts]; ax.plot([p[0] for p in q],[p[1] for p in q],**k)
CT,CB,PL='#8fb3d9','#e6b17a','#bbbbbb'
def plate_pcb(ax,tab):
    ye=44.1 if tab else 37.6
    P(ax,[(-ye,PB),(ye,PB),(ye,PT),(-ye,PT)],fc=PL,ec='k',lw=0.6)
    P(ax,[(-37.575,4.0),(37.575,4.0),(37.575,5.6),(-37.575,5.6)],fc='#3a7d44',ec='k',lw=0.6)
    P(ax,[(-37.6,15.985),(37.6,15.985),(37.6,23.6),(-37.6,23.6)],fc='none',ec='#999',lw=0.7,ls='--')
def walls(ax,pocket):
    for sg in (-1,1):
        a,b=sg*YO,sg*YC
        if pocket:   # タブのポケット（分割面から天井11.1まで、Y 38.6〜44.6）
            yp=sg*44.6
            P(ax,[(a,SPL),(yp,SPL),(yp,WS),(b,WS),(b,RIM),(a,RIM)],fc=CT,ec='k',lw=1)
        else:
            P(ax,[(a,SPL),(b,SPL),(b,RIM),(a,RIM)],fc=CT,ec='k',lw=1)
def bottom(ax,fly):
    if fly:
        pts=[(-YO,zb(-YO)),(YO,zb(YO)),(YO,SPL),(YC,SPL),(YC,-5.3),(29.07,-5.3),(29.07,FL),(-YC,FL),(-YC,SPL),(-YO,SPL)]
    else:
        pts=[(-YO,zb(-YO)),(YO,zb(YO)),(YO,SPL),(YC,SPL),(YC,FL),(-YC,FL),(-YC,SPL),(-YO,SPL)]
    P(ax,pts,fc=CB,ec='k',lw=1)
def tab_screw(ax,y):
    sg=1 if y>0 else -1
    P(ax,[(y-1.9,PB-2.0),(y+1.9,PB-2.0),(y+1.9,PB),(y-1.9,PB)],fc='#555',ec='k',lw=0.5)   # 頭 φ3.8×2.0
    P(ax,[(y-1.0,PB),(y+1.0,PB),(y+1.0,PB+6),(y-1.0,PB+6)],fc='#555',ec='k',lw=0.5)       # M2×6
    P(ax,[(y-2.5,PT),(y+2.5,PT),(y+2.5,WS),(y-2.5,WS)],fc='#f2d7ff',ec='k',lw=0.5)        # ワッシャー
def case_screw(ax,y,eng=4.0):
    X,_=W(y,zb(y))
    # 分割面までの垂直距離
    lo,hi=0,40
    for _ in range(60):
        m=(lo+hi)/2; zz=-X*s_+(m+Z0)*c
        lo,hi=(m,hi) if zz<SPL else (lo,m)
    ax.plot([X,X],[0,lo+eng],color='k',lw=2.2); ax.plot([X-1.9,X+1.9,X],[0,0,1.2],color='k',lw=1)
    return lo
def fly_usb(ax):
    UC=-2.655
    P(ax,[(29.57,-1.495),(37.87,-1.495),(37.87,0.095),(29.57,0.095)],fc='#6a4fb3',ec='k',lw=0.6)
    P(ax,[(30.34,0.095),(34.87,0.095),(34.87,1.645),(30.34,1.645)],fc='#c9a0ff',ec='k',lw=0.6)
    P(ax,[(30.79,-4.805),(38.1,-4.805),(38.1,-0.505),(30.79,-0.505)],fc='#999',ec='k',lw=0.6)
    P(ax,[(YC,UC-1.78),(39.6,UC-1.78),(39.6,UC-4.28),(YO+0.01,UC-4.28),(YO+0.01,UC+4.28),(39.6,UC+4.28),(39.6,UC+1.78),(YC,UC+1.78)],fc='white',ec='k',lw=0.8)
    P(ax,[(41.0,UC-3.25),(58,UC-3.25),(58,UC+3.25),(41.0,UC+3.25)],fc='none',ec='#d62728',lw=0.8,ls='--')
def hgt(ax):
    for y in (-YO,YO):
        X,Zw=W(y,RIM); ax.text(X,Zw+0.5,f'{Zw:.1f}',ha='center',fontsize=8)
        X,Zw=W(y,SPL); ax.plot(X,Zw,'ro',ms=3); ax.text(X+(-0.8 if y<0 else 0.8),Zw-1.8,f'継ぎ目 {Zw:.1f}',color='r',fontsize=8,ha='right' if y<0 else 'left')
    L(ax,[(-YO-5,SPL),(YO+5,SPL)],color='r',lw=0.8,ls='--')
    ax.axhline(0,color='k',lw=0.6)
fig,axs=plt.subplots(3,1,figsize=(14,17))
# (1) タブ位置 X=+39.3（タブのネジ穴）
ax=axs[0]; bottom(ax,False); walls(ax,True); plate_pcb(ax,True); tab_screw(ax,-41.1); tab_screw(ax,41.1); hgt(ax)
ax.set_title("① タブのネジ位置の断面（X=+39.3）：タブを留めるネジ（図は頭が一番高い六角穴付きM2×6、頭φ3.8×2.0）",loc='left',fontsize=11)
# (2) ケース締結ネジ X=+25
ax=axs[1]; bottom(ax,False); walls(ax,False); plate_pcb(ax,False); hgt(ax)
lf=case_screw(ax,-42.6); lb=case_screw(ax,42.6)
for y,l in ((-42.6,lf),(42.6,lb)):
    X,_=W(y,zb(y)); ax.text(X+(1.2 if y<0 else -1.2),l+1.0,f'下側の厚み {l:.1f}',fontsize=8.5,ha='left' if y<0 else 'right')
ax.set_title("② ケース締結ネジの位置の断面（X=+25）：底から皿ネジ、上側の枠に4mmねじ込み",loc='left',fontsize=11)
# (3) X=0 Fly/USB
ax=axs[2]; bottom(ax,True); walls(ax,False); plate_pcb(ax,False); fly_usb(ax); hgt(ax)
ax.set_title("③ 中央の断面（X=0）：Fly（裏返し）とUSB開口（17-7の寸法、奥の角は削らない）",loc='left',fontsize=11)
for ax in axs:
    ax.set_xlim(-58,62); ax.set_ylim(-3,34); ax.set_aspect('equal')
    X,Zw=W(0,23.6); ax.text(X,Zw-2.5,'キーキャップ（概形）',ha='center',fontsize=8,color='#777')
    ax.text(-57,-2.5,'← 手前',fontsize=9); ax.text(61,-2.5,'奥 →',fontsize=9,ha='right')
# 拡大図（タブ部）
ins=axs[0].inset_axes([0.30,0.50,0.34,0.49])
bottom(ins,False); walls(ins,True); plate_pcb(ins,True); tab_screw(ins,41.1); L(ins,[(36,SPL),(48,SPL)],color='r',lw=0.8,ls='--')
xa,za=W(41.1,PB); ins.set_xlim(xa-7.5,xa+8.5); ins.set_ylim(za-5.5,za+6.5); ins.set_aspect('equal'); ins.set_xticks([]); ins.set_yticks([])
for (yy,zz,txt,dx,dy) in [(44.6,8.0,'タブのポケット\n(天井 z\'=11.1)',2.2,-0.6),(41.1,7.6,'ネジ頭\n(枠の中に収まる)',-6.8,-3.2),(41.1,10.85,'ナイロンワッシャー0.5',-6.8,2.4),(46,6.6,'分割面 z\'=6.6',-1.5,-2.2)]:
    X,Zw=W(yy,zz); ins.annotate(txt,xy=(X,Zw),xytext=(X+dx,Zw+dy),fontsize=7.5,arrowprops=dict(arrowstyle='->',lw=0.6))
ins.set_title('拡大：奥側のタブ',fontsize=8)
fig.suptitle("ACUITY47 側面断面（机に置いた状態、寸法mm）：分割 z'=6.6、縁 z'=16.6、ワッシャーはタブ上面のみ\n"
             "床厚は暫定の案A。タブのポケットの前後の逃げ（Y 44.6まで）は仮。外壁はプレートに垂直（v2と同じ）で描画",fontsize=11)
fig.tight_layout(); fig.savefig(sys.argv[1],dpi=130)
print('front screw',round(lf,2),'back',round(lb,2))
