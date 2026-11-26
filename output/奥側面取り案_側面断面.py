# ACUITY47 奥側の底の角を17-7と同様に斜めに削った場合の側面断面（X=0）
import math, sys, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
plt.rcParams['font.family']='Hiragino Sans GB'; plt.rcParams['axes.unicode_minus']=False
th=math.radians(7); t=math.tan(th); c=math.cos(th); s_=math.sin(th)
YO,YC,RIM,FL,SPL=46.6,38.6,16.5,1.0,7.6
zb=lambda y:-1.0-(y+YO)*t
Z0=(-YO)*s_+zb(-YO)*c
W=lambda y,z:(y*c-z*s_, y*s_+z*c-Z0)
def poly(ax,pts,**k): ax.add_patch(Polygon([W(*p) for p in pts],closed=True,**k))
def line(ax,pts,**k):
    P=[W(*p) for p in pts]; ax.plot([p[0] for p in P],[p[1] for p in P],**k)
# USB (Fly flipped, 最終高さの見込み)
UC=-2.655                       # USB中心 z'
POCK=-5.3                       # Flyポケット底 z'
# 17-7の斜め面：USB中心から見た位置関係をそのまま移す（17-7: (Y46.6,Z-8.25)-(Y38.75,Z-19.46), USB中心Z-13.52）
k=(19.46-8.25)/(46.6-38.75)     # 傾き dz/dy
zt=-8.25-(-13.52)+UC            # 奥の外面での上端 z'
ch=lambda y: zt-(46.6-y)*k
# 斜め面と底面の交点
yb=(zt-k*46.6+1+YO*t)/(-k-t)*-1
yb=( -1-YO*t - zt + k*46.6)/(k+t)
zbb=zb(yb)
CT,CB='#8fb3d9','#e6b17a'
def draw(ax,chamfer,full):
    # bottom part (X=0 section) : outline with Fly pocket
    pts=[(-YO,zb(-YO))]
    if chamfer: pts+=[(yb,zbb),(46.6,zt)]
    else: pts+=[(46.6,zb(46.6))]
    pts+=[(46.6,SPL),(YC,SPL),(YC,FL),(29.07,FL),(29.07,POCK),(-0.0+29.07,POCK)]
    # pocket floor runs to 38.6 then up through wall? pocket ends at YC
    pts=[(-YO,zb(-YO))]+([(yb,zbb),(46.6,zt)] if chamfer else [(46.6,zb(46.6))])+[(46.6,SPL),(YC,SPL),(YC,FL)]
    # pocket: from 38.6 down to floor then back to 29.07
    pts=[(-YO,zb(-YO))]+([(yb,zbb),(46.6,zt)] if chamfer else [(46.6,zb(46.6))])+[(46.6,SPL),(YC,SPL),(YC,POCK),(29.07,POCK),(29.07,FL),(-YC,FL),(-YC,SPL),(-YO,SPL)]
    poly(ax,pts,fc=CB,ec='k',lw=1)
    # USB opening: window (38.6-39.6, ±1.78) and recess (39.6-outside, ±4.28)
    w=3.56/2; r=8.56/2
    yend=46.6
    poly(ax,[(YC,UC-w),(39.6,UC-w),(39.6,UC-r),(yend+3,UC-r),(yend+3,UC+r),(39.6,UC+r),(39.6,UC+w),(YC,UC+w)],fc='white',ec='k',lw=0.8)
    if chamfer:  # re-draw chamfer region outside as white
        poly(ax,[(yb,zbb),(46.6,zt),(50,zt),(50,zbb-3),(yb,zbb-3)],fc='white',ec='none')
        line(ax,[(yb,zbb),(46.6,zt)],color='k',lw=1)
        # recess outline clipped
    else:
        poly(ax,[(46.6,UC-r-0.2),(50,UC-r-0.2),(50,UC+r+0.2),(46.6,UC+r+0.2)],fc='white',ec='none')
        line(ax,[(46.6,zb(46.6)),(46.6,UC-r)],color='k',lw=1); line(ax,[(46.6,UC+r),(46.6,SPL)],color='k',lw=1)
    # top part walls
    for a,b in [(-YO,-YC),(YC,YO)]:
        poly(ax,[(a,SPL),(b,SPL),(b,RIM),(a,RIM)],fc=CT,ec='k',lw=1)
    poly(ax,[(-44.1,9.1),(44.1,9.1),(44.1,10.6),(-44.1,10.6)],fc='#bbb',ec='k',lw=0.6)
    poly(ax,[(-37.575,4.0),(37.575,4.0),(37.575,5.6),(-37.575,5.6)],fc='#3a7d44',ec='k',lw=0.6)
    # Fly
    poly(ax,[(29.57,-1.495),(37.87,-1.495),(37.87,0.095),(29.57,0.095)],fc='#6a4fb3',ec='k',lw=0.6)
    poly(ax,[(30.34,0.095),(34.87,0.095),(34.87,1.645),(30.34,1.645)],fc='#c9a0ff',ec='k',lw=0.6)
    poly(ax,[(30.79,-4.805),(38.1,-4.805),(38.1,-0.505),(30.79,-0.505)],fc='#999',ec='k',lw=0.6)
    # USB plug (典型) : shell into receptacle, overmold in recess
    poly(ax,[(38.1-6.5,UC-1.25),(41.0,UC-1.25),(41.0,UC+1.25),(38.1-6.5,UC+1.25)],fc='none',ec='#d62728',lw=0.8,ls='--')
    poly(ax,[(41.0,UC-3.25),(62,UC-3.25),(62,UC+3.25),(41.0,UC+3.25)],fc='none',ec='#d62728',lw=0.8,ls='--')
    # screw at Y=42.6 (別X位置) vertical in world
    X,_=W(42.6,zb(42.6))
    return X
fig=plt.figure(figsize=(14,15))
gs=fig.add_gridspec(3,1,height_ratios=[1.1,1,1])
ax0=fig.add_subplot(gs[0]); ax1=fig.add_subplot(gs[1]); ax2=fig.add_subplot(gs[2])
draw(ax0,True,True)
ax0.set_xlim(-60,62); ax0.set_ylim(-3,34); ax0.set_aspect('equal'); ax0.axhline(0,color='k',lw=0.6)
ax0.set_title('全体（X=0の断面、机に置いた状態）：奥側の底の角を17-7と同じ角度・同じ位置関係で斜めに削った場合',loc='left',fontsize=11)
for ax,ch_,ttl in [(ax1,True,'拡大：斜めに削った場合'),(ax2,False,'拡大（比較）：削らない場合（奥の壁は垂直のまま）')]:
    X=draw(ax,ch_,False)
    ax.set_xlim(22,62); ax.set_ylim(-3,32); ax.set_aspect('equal'); ax.axhline(0,color='k',lw=0.6)
    ax.set_title(ttl,loc='left',fontsize=11)
    # screw position Y=42.6 (他のX位置)
    if ch_:
        xb,zb_=W(yb,zbb); xt,zt_=W(46.6,zt)
        ax.annotate(f'斜め面：机から{zt_:.1f}mmの高さまで\n底面側は外端から{46.6-yb:.1f}mm手前まで',xy=((xb+xt)/2,(zb_+zt_)/2),xytext=(46,9.5),fontsize=9,arrowprops=dict(arrowstyle='->'))
        ax.plot([X,X],[0,22],color='#d62728',lw=1.5,ls=':')
        ax.text(X+0.4,0.4,'奥のネジ(Y=42.6)\n→ 斜め面と干渉。\n位置の変更が必要',color='#d62728',fontsize=8.5)
        xf,_=W(yb-5.25,zb(yb-5.25)); ax.plot([xf-5,xf+5],[-0.6,-0.6],color='k',lw=4)
        ax.text(xf,-1.4,'奥のゴム足は斜め面より手前へ',ha='center',fontsize=8.5)
    else:
        ax.plot([X,X],[0,22],color='k',lw=2)
        ax.text(X+0.4,0.4,'奥のネジ(Y=42.6)\n今の位置のまま',fontsize=8.5)
    xu,zu=W(39.6,UC+4.28); ax.annotate('座繰り 14.34×8.56\n(17-7と同じ)',xy=(xu+1.5,zu-1),xytext=(50,16),fontsize=8.5,arrowprops=dict(arrowstyle='->'))
    xw,zw=W(38.6,UC); ax.annotate('窓 9.34×3.56・壁1.0',xy=(xw+0.5,zw),xytext=(xw-14,zw-4.5),fontsize=8.5,arrowprops=dict(arrowstyle='->'))
    xs,zs=W(42.6,SPL); ax.text(50.5,zs+1.2,'分割面',color='r',fontsize=8.5)
    line(ax,[(36,SPL),(50,SPL)],color='r',lw=0.8,ls='--')
    xfly,zfly=W(33,0.5); ax.text(xfly-2,zfly+2.8,'Fly(裏返し)',fontsize=8.5,color='#4b2a99')
fig.suptitle('ACUITY47 奥側の角を斜めに削る案（イメージ）\n'
  '赤破線＝USB-Cプラグの一般的な形（寸法は目安）。Flyの高さ・床厚(案A)・ポケット深さは暫定。外壁はプレートに垂直（v2と同じ）で描画',fontsize=11)
fig.tight_layout(); fig.savefig(sys.argv[1],dpi=130)
print('chamfer bottom y',round(yb,2),'z',round(zbb,2),' top z',round(zt,2))
