# Flyの基板外形（ドッグボーン形）と基板座の当て面の案の比較（上から見た図）
import sys, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from build123d import import_step, GeomType, Face, offset, Kind, Rectangle, Pos, Plane, Vector
plt.rcParams['font.family']='Hiragino Sans GB'; plt.rcParams['axes.unicode_minus']=False
ROOT=sys.argv[1]
a=import_step(f'{ROOT}/output/ACUITY47_step4_assembly.step'); D={c.label:c for c in a.children}
fly=[v for k,v in D.items() if 'Fly' in k and 'Screw' not in k][0]
board=max(fly.solids(),key=lambda s:s.bounding_box().size.X*s.bounding_box().size.Y if s.bounding_box().size.Z<1.7 else 0)
bf=sorted([f for f in board.faces() if f.geom_type==GeomType.PLANE and f.normal_at().Z<-0.99],key=lambda f:-f.area)[0]
bface=Face(bf.outer_wire())
def outline(ax,shape,**k):
    for e in shape.edges():
        P=[e.position_at(t/40) for t in range(41)]; ax.plot([p.X for p in P],[p.Y for p in P],**k)
cen=Pos(0,(28.07+38.6)/2)*Rectangle(15,38.6-28.07)
rect=Pos(0,(28.07+38.6)/2)*Rectangle(25,38.6-28.07)
off=offset(bface,0.2,kind=Kind.ARC)
o1=(off+cen)
back=Pos(0,(33.722+38.6)/2)*Rectangle(25,38.6-33.722)
o2=(off+cen+back)
fig,axs=plt.subplots(1,3,figsize=(18,6.2))
for ax,(title,seat) in zip(axs,[('今の基板座（長方形 X±12.5）\n耳の前は約0.76-1.9空いている',rect),('案(i) 耳の外形に沿って全周0.2\n前後左右すべて壁で受ける',o1),('案(ii) 耳の前半分だけ0.2、後ろ半分は今の逃げ\n挿す力（前向き）だけ壁で受ける',o2)]):
    outline(ax,seat,color='tab:purple',lw=1.5)
    outline(ax,bface,color='#4b2a99',lw=1.2,ls='--')
    ax.add_patch(matplotlib.patches.Rectangle((-7.5,24),15,4.07,fc='#f5b7a8',ec='tab:red',lw=0.8)); ax.text(0,25.3,'溝',ha='center',fontsize=8,color='tab:red')
    for x in (-9.5,9.5): ax.plot(x,33.722,'k+',ms=9)
    ax.plot([-16,16],[38.6,38.6],'k',lw=1.4)
    ax.set_xlim(-16,16); ax.set_ylim(24,40); ax.set_aspect('equal'); ax.grid(alpha=.25)
    ax.set_title(title,loc='left',fontsize=10)
axs[0].text(-15.5,39.0,'奥の内壁',fontsize=8)
axs[0].annotate('Flyの基板（破線）は耳つきの形',xy=(-11.2,33.0),xytext=(-15.5,26.2),fontsize=8.5,arrowprops=dict(arrowstyle='->'))
fig.suptitle('Flyの基板の外形と、手前の当て面の案（上から見た図、寸法mm。紫の実線＝基板座の輪郭、破線＝Flyの基板）',fontsize=11)
fig.tight_layout(); fig.savefig(sys.argv[2],dpi=130)
