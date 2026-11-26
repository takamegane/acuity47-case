import math, sys, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
plt.rcParams['font.family']='Hiragino Sans GB'; plt.rcParams['axes.unicode_minus']=False
th=math.radians(7); t=math.tan(th); c=math.cos(th); s_=math.sin(th)
YO,YC=46.6,38.6; RIM=16.5; FL=1.0
zb=lambda y:-1.0-(y+YO)*t
Z0=(-YO)*s_+zb(-YO)*c
def W(y,z): return (y*c-z*s_, y*s_+z*c-Z0)   # plate frame -> world (desk = 0)
def poly(ax,pts,**k): ax.add_patch(Polygon([W(*p) for p in pts],closed=True,**k))
def world_to_plate(X,Zw):
    Zw+=Z0; return (X*c+Zw*s_, -X*s_+Zw*c)
CT,CB='#8fb3d9','#e6b17a'
opts=[('案1：PCBの下面で分割（z\'=4.0）',4.0,''),
      ('案2：床の上面で分割（z\'=1.0）',1.0,''),
      ('案3：プレートとPCBの間で分割（z\'≈7.6）… Xenonの実測と同じ考え方',7.6,'')]
fig,axs=plt.subplots(3,1,figsize=(13,13))
for ax,(title,s,_) in zip(axs,opts):
    # bottom part
    poly(ax,[(-YO,zb(-YO)),(YO,zb(YO)),(YO,s),(YC,s),(YC,FL),(-YC,FL),(-YC,s),(-YO,s)],fc=CB,ec='k',lw=1)
    # top part (walls)
    for a,b in [(-YO,-YC),(YC,YO)]:
        poly(ax,[(a,s),(b,s),(b,RIM),(a,RIM)],fc=CT,ec='k',lw=1)
    # tab pockets + plate (section at tab position)
    for a,b in [(-44.1,-YC),(YC,44.1)]:
        poly(ax,[(a,9.1),(b,9.1),(b,10.6),(a,10.6)],fc='#bbb',ec='k',lw=0.6)
    poly(ax,[(-YC,9.1),(YC,9.1),(YC,10.6),(-YC,10.6)],fc='#bbb',ec='k',lw=0.8)
    poly(ax,[(-37.575,4.0),(37.575,4.0),(37.575,5.6),(-37.575,5.6)],fc='#3a7d44',ec='k',lw=0.8)
    # keycap envelope (rough)
    poly(ax,[(-37.6,15.985),(37.6,15.985),(37.6,23.5),(-37.6,23.5)],fc='none',ec='#999',lw=0.8,ls='--')
    X,Zw=W(0,22.5); ax.text(X,Zw-2.2,'キーキャップ（概形）',ha='center',fontsize=8,color='#777')
    X,Zw=W(0,10.6); ax.text(X,Zw+0.3,'プレート（タブ位置の断面）',ha='center',fontsize=8)
    X,Zw=W(0,5.6); ax.text(X,Zw+0.2,'PCB',ha='center',fontsize=8,color='#1d4d26')
    # split line extended
    x1,z1=W(-YO-6,s); x2,z2=W(YO+6,s); ax.plot([x1,x2],[z1,z2],'r--',lw=1)
    # seam heights at front/back outer
    for y,ha,dx in [(-YO,'right',-1.0),(YO,'left',1.0)]:
        X,Zw=W(y,s); ax.plot([X,X],[0,Zw],color='r',lw=0.8); ax.plot(X,Zw,'ro',ms=3)
        ax.text(X+dx,Zw/2,f'継ぎ目\n{Zw:.1f}',color='r',ha=ha,va='center',fontsize=9)
    # screws (vertical to desk) at y=±42.6
    for yp in (-42.6,42.6):
        X,_=W(yp,zb(yp))
        # find vertical distance to split plane z'=s
        lo,hi=0,40
        for _i in range(60):
            m=(lo+hi)/2; zz=world_to_plate(X,m)[1]
            lo,hi=(m,hi) if zz<s else (lo,m)
        L=lo
        ax.plot([X,X],[0,L+4],color='k',lw=2.2)
        ax.plot([X-1.9,X+1.9,X],[0,0,1.2],color='k',lw=1)
        ax.text(X+(1.3 if yp<0 else -1.3),L-1.5,f'下側の厚み {L:.1f}\n→ M2×{math.ceil((L+4)/2)*2 if L+4<12 else round(L+4)}前後',
                fontsize=8,ha='left' if yp<0 else 'right')
    # overall heights
    for y in (-YO,YO):
        X,Zw=W(y,RIM); ax.text(X,Zw+0.6,f'{Zw:.1f}',ha='center',fontsize=8)
    ax.axhline(0,color='k',lw=0.6); 
    ax.set_xlim(-62,62); ax.set_ylim(-3,40); ax.set_aspect('equal')
    ax.set_title(title,loc='left',fontsize=11)
    ax.text(-61,-2.5,'← 手前',fontsize=9); ax.text(61,-2.5,'奥 →',fontsize=9,ha='right')
axs[0].plot([],[],color=CT,lw=8,label='上側の枠（トップ）'); axs[0].plot([],[],color=CB,lw=8,label='下側（ボトム）')
axs[0].plot([],[],'r--',label='分割面'); axs[0].plot([],[],'k',lw=2,label='皿ネジ（下から、上側に4mmねじ込み）')
axs[0].legend(loc='upper left',fontsize=8,ncol=2)
fig.suptitle('ACUITY47 ケース：上下の分割高さの比較（側面断面・机に置いた状態、寸法mm）\n'
             '床厚は暫定の案A（手前外端で2.0）。Flyポケット・面取り・ゴム足は省略。ネジ長さは目安\n断面はプレートのタブ位置（X=±38.1等）。ネジ（X=±25, ±107）は別のX位置だが同じ図に重ねて表示',fontsize=11)
fig.tight_layout(); fig.savefig(sys.argv[1],dpi=140)
