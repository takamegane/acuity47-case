# モデリング④の改善案の比較図（今の形 ／ 改善案A・B・内側の角R6）
# 座標はプレート基準（z'）。基板中心が原点、+Yが奥
import sys, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mp
plt.rcParams['font.family']='Hiragino Sans GB'; plt.rcParams['axes.unicode_minus']=False
FL=1.0; SEAT=-1.495; POCK=-5.3; SOCK=2.145
def rr(ax,x0,y0,w,h,r=0,**k):
    ax.add_patch(mp.FancyBboxPatch((x0+r,y0+r),w-2*r,h-2*r,boxstyle=f'round,pad={r}',**k) if r else mp.Rectangle((x0,y0),w,h,**k))
def topview(ax,prop):
    # 床（背景）
    ax.add_patch(mp.Rectangle((-30,-12),80,52,fc='#f3e3cf',ec='none'))
    # ケーブル溝（L字の一部）
    chc='#f5b7a8' if not prop else '#e88b77'
    rr(ax,-7.5,-5.923,60,13.6,0,fc=chc,ec='tab:red',lw=1)
    rr(ax,-7.5,-5.923,15,35,0,fc=chc,ec='tab:red',lw=1)
    R=6.0 if prop else 3.0
    ax.add_patch(mp.Rectangle((7.5,7.677),R,R,fc=chc,ec='none'))
    ax.add_patch(mp.Circle((7.5+R,7.677+R),R,fc='#f3e3cf',ec='none'))
    ax.add_patch(mp.Arc((7.5+R,7.677+R),2*R,2*R,theta1=180,theta2=270,ec='tab:red',lw=1.2))
    ax.annotate(f'内側の角 R{R:.0f}',xy=(7.5+R*0.3,7.677+R*0.3),xytext=(22,17),fontsize=9,color='tab:red',arrowprops=dict(arrowstyle='->',color='tab:red'))
    # 基板座・ポケット
    rr(ax,-12.5,28.07,25,10.53,1.5,fc='#c9b6e6',ec='tab:purple',lw=1)
    rr(ax,-7.5,29.57,15,9.03,1.5,fc='#9ec3e6',ec='tab:blue',lw=1)
    if prop:   # 手前の当て面（左右）
        for x0,x1 in ((-12.5,-6.0),(6.0,12.5)):
            ax.add_patch(mp.Rectangle((x0,28.07),x1-x0,29.372-28.07,fc='#f3e3cf',ec='k',hatch='///',lw=0.8))
        ax.annotate('当て面（基板の縁まで0.2）',xy=(9.3,28.7),xytext=(16,24),fontsize=9,arrowprops=dict(arrowstyle='->'))
    # 壁
    ax.plot([-30,50],[38.6,38.6],'k',lw=1.5); ax.text(-28,39.2,'奥の内壁 Y=38.6',fontsize=8)
    # Fly基板・コネクタ・ネジ
    ax.add_patch(mp.Rectangle((-11.786,29.572),23.572,8.3,fc='none',ec='#4b2a99',lw=1.4,ls='--'))
    ax.add_patch(mp.Rectangle((-3.3,30.34),6.6,4.53,fc='#c9a0ff',ec='k',lw=0.8))
    for x in (-9.5,9.5): ax.plot(x,33.722,'k+',ms=9)
    # 電線（目安）
    ax.plot([0,0,2,30],[30.3,24,9,3],color='#333',lw=2.2,alpha=0.6)
    ax.text(22,1.0,'ケーブル（目安）',fontsize=8.5)
    gap='0.2（当て面）' if prop else '1.5'
    ax.text(-27,30.5,f'基板の手前の隙間：{gap}',fontsize=9)
    ax.set_xlim(-30,50); ax.set_ylim(-12,42); ax.set_aspect('equal')
def section_x(ax,prop):
    # X=9 でのY方向断面（当て面の位置）：手前→奥
    ax.add_patch(mp.Rectangle((20,-8),22,FL+8,fc='#f3e3cf',ec='none'))
    fy=28.07 if not prop else 29.372
    ax.add_patch(mp.Polygon([(20,-8),(20,FL),(fy,FL),(fy,SEAT),(38.6,SEAT),(38.6,6.6),(42,6.6),(42,-8)],closed=True,fc='#e6b17a',ec='k',lw=1))
    ax.add_patch(mp.Rectangle((29.572,SEAT),8.3,1.59,fc='#6a4fb3',ec='k'))
    ax.add_patch(mp.Rectangle((20,4.0),17.6,1.6,fc='#3a7d44',ec='k'))
    ax.add_patch(mp.Rectangle((29.37,SOCK),35.27-29.37,4.0-SOCK,fc='none',ec='tab:green',ls='--'))
    ax.plot([9.5*0+33.722-1.0,33.722+1.0],[0,0],alpha=0)
    ax.add_patch(mp.Rectangle((33.722-1.75,0.095),3.5,1.1,fc='#555'))
    ax.annotate('',xy=(fy,-0.6),xytext=(29.572,-0.6),arrowprops=dict(arrowstyle='<->',color='r'))
    ax.text((fy+29.572)/2,-1.2,f'{29.572-fy:.1f}',color='r',ha='center',va='top',fontsize=9)
    ax.text(21,2.6,'PCB',fontsize=8,color='#1d4d26'); ax.text(30,-0.9,'Fly基板',fontsize=8,color='w')
    ax.text(29.5,3.3,'ソケット',fontsize=7.5,color='tab:green')
    ax.set_xlim(20,42); ax.set_ylim(-8,7); ax.set_aspect('equal'); ax.set_xlabel('Y（手前→奥）',fontsize=8)
def section_ch(ax,depth):
    # 溝の断面（X=40で切ったY方向の断面、横の帯）
    bot=FL-depth
    ax.add_patch(mp.Polygon([(-10,-6),(-10,FL),(-5.923,FL),(-5.923,bot),(7.677,bot),(7.677,FL),(11,FL),(11,-6)],closed=True,fc='#e6b17a',ec='k'))
    ax.add_patch(mp.Rectangle((-10,4.0),21,1.6,fc='#3a7d44',ec='k'))
    ax.add_patch(mp.Rectangle((-8.73,SOCK),5.9,4.0-SOCK,fc='none',ec='tab:green',ls='--')); ax.text(-8.6,2.6,'ソケット',fontsize=7.5,color='tab:green')
    # 電線4本＋重なり4本（外径1.0）
    for i in range(4):
        ax.add_patch(mp.Circle((-1.8+i*1.2,bot+0.5),0.5,fc='#444'))
        ax.add_patch(mp.Circle((-1.2+i*1.2,bot+1.5),0.5,fc='#888'))
    top=bot+2.0
    ax.annotate('',xy=(4.8,SOCK),xytext=(4.8,top),arrowprops=dict(arrowstyle='<->',color='r'))
    ax.text(5.1,(SOCK+top)/2,f'{SOCK-top:.2f}',color='r',fontsize=9,va='center')
    ax.plot([-10,11],[FL,FL],'k:',lw=0.8); ax.text(8,FL+0.15,'床の上面',fontsize=7.5)
    ax.text(-9.6,bot-0.9,f'溝の深さ {depth}（底 z\'={bot:.3f}）',fontsize=8.5)
    ax.set_xlim(-10,11); ax.set_ylim(-4,6); ax.set_aspect('equal'); ax.set_xlabel('Y（溝の幅方向）',fontsize=8)
fig=plt.figure(figsize=(16,15))
gs=fig.add_gridspec(3,2,height_ratios=[1.55,0.75,0.8])
a1=fig.add_subplot(gs[0,0]); a2=fig.add_subplot(gs[0,1])
topview(a1,False); topview(a2,True)
a1.set_title('今の形（17-7と同じ）：上から見た図',loc='left',fontsize=11); a2.set_title('改善案：A 当て面＋内側の角R6（上から見た図）',loc='left',fontsize=11)
b1=fig.add_subplot(gs[1,0]); b2=fig.add_subplot(gs[1,1])
section_x(b1,False); section_x(b2,True)
b1.set_title('X=9の断面：基板の手前の隙間 1.5（USBの抜き挿しの力はネジ2本だけで受ける）',loc='left',fontsize=10)
b2.set_title('A：当て面で手前の隙間 0.2（挿す力をケースの壁で受ける）',loc='left',fontsize=10)
c1=fig.add_subplot(gs[2,0]); c2=fig.add_subplot(gs[2,1])
section_ch(c1,1.5); section_ch(c2,2.495)
c1.set_title('溝の断面：深さ1.5（電線が2段に重なると床より上に出る）',loc='left',fontsize=10)
c2.set_title('B：深さ2.5（底を基板座と同じ z\'=-1.495 に。重なっても床より下）',loc='left',fontsize=10)
fig.suptitle('ACUITY47 モデリング④ 改善案の比較（寸法mm、z\'はプレート基準の高さ）。電線は外径1.0と仮定（JSTケーブルと同じ線材、データなし）',fontsize=11)
fig.tight_layout(); fig.savefig(sys.argv[1],dpi=120)
