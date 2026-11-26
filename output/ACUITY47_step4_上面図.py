# モデリング④の下側パーツを上から見た図（床より下の加工と、J2・Fly・背面行ソケットの位置）
import sys, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mp
from build123d import import_step, GeomType
plt.rcParams['font.family']='Hiragino Sans GB'; plt.rcParams['axes.unicode_minus']=False
ROOT=sys.argv[1]
bot=import_step(f'{ROOT}/output/ACUITY47_step4_bottom.step')
fig,ax=plt.subplots(figsize=(15,7.5))
cols={1.0:('k','床の上面 z\'=1.0'),-0.5:('tab:red','ケーブル溝の底 z\'=-0.5'),-1.495:('tab:purple','基板座 z\'=-1.495'),-5.305:('tab:blue','USBポケットの底 z\'=-5.3')}
seen=set()
for f in bot.faces():
    if f.geom_type!=GeomType.PLANE or f.normal_at().Z<0.999: continue
    z=round(f.center().Z,3)
    if z not in cols: continue
    c,l=cols[z]
    for e in f.edges():
        P=[e.position_at(t/30) for t in range(31)]
        ax.plot([p.X for p in P],[p.Y for p in P],color=c,lw=1.1,label=None if l in seen else l); seen.add(l)
# 参考の位置
ax.add_patch(mp.Rectangle((68.87,-0.92),73.4-68.87,5.68+0.92,fc='orange',alpha=0.5,ec='k')); ax.text(71.1,7.0,'J2（PCB裏、ケーブルは-X側へ出る）',ha='center',fontsize=9)
ax.add_patch(mp.Rectangle((-11.786,29.572),23.572,37.87-29.572,fc='#6a4fb3',alpha=0.25,ec='#4b2a99')); ax.text(-14,40.3,'Fly（裏返し）',fontsize=9,color='#4b2a99')
ax.add_patch(mp.Rectangle((-3.3,30.34),6.6,34.87-30.34,fc='#c9a0ff',alpha=0.6,ec='k')); ax.annotate('Flyのコネクタ（差込口は手前向き）',xy=(0,30.3),xytext=(16,21.5),fontsize=9,arrowprops=dict(arrowstyle='->'))
for x0,x1 in ((1.57,16.07),(-17.48,-2.98)):
    ax.add_patch(mp.Rectangle((x0,29.37),x1-x0,35.27-29.37,fc='none',ec='tab:green',ls='--',lw=1))
ax.text(17,36.0,'背面行ソケット（PCB裏、下面 z\'=2.14）',color='tab:green',fontsize=8.5)
for x in (-9.5,9.5): ax.plot(x,33.722,'k+',ms=10)
ax.text(-9.5,26.6,'Fly固定M2',fontsize=8,ha='center')
ax.plot([67.4,0,0],[2.38,24,28.5],'r:',lw=1); ax.text(30,16.5,'溝の中心線（幅12、深さ1.5、仮）',color='tab:red',fontsize=9,rotation=-17)
ax.add_patch(mp.Rectangle((-118.8,-46.6),237.6,93.2,fill=False,ec='gray',lw=0.6))
ax.set_xlim(-30,85); ax.set_ylim(-12,48); ax.set_aspect('equal'); ax.grid(alpha=.25); ax.legend(loc='lower left',fontsize=8)
ax.set_title('ACUITY47 モデリング④ 下側パーツを上から見た図（床より下の加工。寸法mm、座標は基板中心が原点、+Yが奥）',fontsize=11)
fig.tight_layout(); fig.savefig(sys.argv[2],dpi=130)
