# 外壁の向きの比較（X=0付近の側面断面、机に置いた状態）
# 左：外壁がプレートに垂直（今の形）／右：外壁が机に垂直（縁の外端の位置を保つ）
import math, sys, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
plt.rcParams['font.family']='Hiragino Sans GB'; plt.rcParams['axes.unicode_minus']=False
th=math.radians(7); t=math.tan(th); c=math.cos(th); s_=math.sin(th)
YO,YC,RIM,FL,SPL=46.6,38.6,16.6,1.0,6.6
zb=lambda y:-1.0-(y+YO)*t
Z0=(-YO)*s_+zb(-YO)*c
W=lambda y,z:(y*c-z*s_, y*s_+z*c-Z0)                 # プレート座標 -> 机座標
def Pinv(X,Zw):                                       # 机座標 -> プレート座標
    Zw=Zw+Z0; return (X*c+Zw*s_, -X*s_+Zw*c)
CT,CB='#8fb3d9','#e6b17a'
def poly(ax,pts,world=False,**k):
    ax.add_patch(Polygon(pts if world else [W(*p) for p in pts],closed=True,**k))
def inner(ax):
    poly(ax,[(-44.1,9.1),(44.1,9.1),(44.1,10.6),(-44.1,10.6)],fc='#bbb',ec='k',lw=0.5)
    poly(ax,[(-37.575,4.0),(37.575,4.0),(37.575,5.6),(-37.575,5.6)],fc='#3a7d44',ec='k',lw=0.5)
    poly(ax,[(-37.6,15.985),(37.6,15.985),(37.6,23.6),(-37.6,23.6)],fc='none',ec='#999',lw=0.7,ls='--')
def split_line_x(Xw):   # 机座標で縦線X=Xw上の分割面の高さ
    lo,hi=0,40
    for _ in range(60):
        m=(lo+hi)/2; z=Pinv(Xw,m)[1]
        lo,hi=(m,hi) if z<SPL else (lo,m)
    return lo
def rim_world(y): return W(y,RIM)
fig,axs=plt.subplots(1,2,figsize=(17,7.8))
# --- 左：プレートに垂直
ax=axs[0]
poly(ax,[(-YO,zb(-YO)),(YO,zb(YO)),(YO,SPL),(YC,SPL),(YC,FL),(-YC,FL),(-YC,SPL),(-YO,SPL)],fc=CB,ec='k',lw=1)
for a,b in [(-YO,-YC),(YC,YO)]: poly(ax,[(a,SPL),(b,SPL),(b,RIM),(a,RIM)],fc=CT,ec='k',lw=1)
inner(ax)
ax.set_title('案1：外壁がプレートに垂直（今の形・おすすめ）',loc='left',fontsize=12)
for y in (-YO,YO):
    X,Z=rim_world(y); ax.text(X,Z+0.6,f'{Z:.1f}',ha='center',fontsize=9)
xb0=W(-YO,zb(-YO))[0]; xb1=W(YO,zb(YO))[0]
ax.annotate('',xy=(xb0,-2.2),xytext=(xb1,-2.2),arrowprops=dict(arrowstyle='<->'))
ax.text((xb0+xb1)/2,-3.6,f'机に接する奥行き {xb1-xb0:.1f}',ha='center',fontsize=9)
ax.text(-58,-6,'・前後の壁は7°前に傾く\n・縁の幅は前後8／左右4で一定\n・上側の枠は単純な形（3軸加工）\n・奥の壁の厚さ8（USB座繰り・奥のネジが収まる）',fontsize=9,va='top')
# --- 右：机に垂直（縁の外端の位置を保つ）
ax=axs[1]
Xf,Zf=rim_world(-YO); Xb,Zb=rim_world(YO)
# 下側：机の上で X=Xf..Xb、分割面まで
zf=split_line_x(Xf); zbk=split_line_x(Xb)
inner_pts=[W(YC,SPL),W(YC,FL),W(-YC,FL),W(-YC,SPL)]
poly(ax,[(Xf,0),(Xb,0),(Xb,zbk)]+inner_pts+[(Xf,zf)],world=True,fc=CB,ec='k',lw=1)
poly(ax,[(Xf,zf),W(-YC,SPL),W(-YC,RIM),(Xf,Zf)],world=True,fc=CT,ec='k',lw=1)
poly(ax,[W(YC,SPL),(Xb,zbk),(Xb,Zb),W(YC,RIM)],world=True,fc=CT,ec='k',lw=1)
inner(ax)
ax.set_title('案2：外壁が机に垂直（縁の外端の位置を案1と同じにした場合）',loc='left',fontsize=12)
ax.text(Xf,Zf+0.6,f'{Zf:.1f}',ha='center',fontsize=9); ax.text(Xb,Zb+0.6,f'{Zb:.1f}',ha='center',fontsize=9)
ax.annotate('',xy=(Xf,-2.2),xytext=(Xb,-2.2),arrowprops=dict(arrowstyle='<->'))
ax.text((Xf+Xb)/2,-3.6,f'机に接する奥行き {Xb-Xf:.1f}',ha='center',fontsize=9)
# 壁の厚さ（下端付近）
xi_b=W(YC,zb(YC))[0]; xi_f=W(-YC,FL)[0]
# 奥の壁：USB座繰り(z'=-2.66)の高さで外面がどこにあるか、奥のネジ(Y=42.6)の底面位置
yr=(Xb + 2.655*s_)/c
xs_=W(42.6,zb(42.6))[0]
ax.text(-58,-6,'・前後の壁はまっすぐ立つ\n'
        '・奥の壁は下ほど薄くなる\n'
        f'  → USBの座繰りは長さ7→約{yr-39.6:.1f}に短くなる\n'
        f'  → 奥のネジ(Y=42.6)は外面まで約{Xb-xs_:.1f}しかなく、皿穴(半径約2)が外面に出る\n'
        '・手前の壁は下ほど厚くなる\n・上側の枠の外面が7°の斜め面（加工が複雑）',fontsize=9,va='top')
for ax in axs:
    ax.axhline(0,color='k',lw=0.6); ax.set_xlim(-60,60); ax.set_ylim(-26,33); ax.set_aspect('equal')
    ax.text(-59,-4.6,'← 手前',fontsize=9); ax.text(59,-4.6,'奥 →',fontsize=9,ha='right')
fig.suptitle('ACUITY47 外壁の向きの比較（側面断面、机に置いた状態、寸法mm）。床厚は案A、分割 z\'=6.6、縁 z\'=16.6。Flyポケット・USB開口・ネジ等は省略',fontsize=11)
fig.tight_layout(); fig.savefig(sys.argv[1],dpi=130)
