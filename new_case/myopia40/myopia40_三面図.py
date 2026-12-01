# myopia40 の三面図（第三角法：上に平面図、中に正面図・右側面図、下に背面図（USB 側）。右上に Y0 の断面）（2026-12-01）
#   使い方：python new_case/myopia40/myopia40_三面図.py <リポジトリのルート> <出力png>
#   ケースの線は new_case/myopia40/myopia40_case.step を各方向から投影したもの（実線＝見える線、細い破線＝隠れ線）
#   寸法の値は myopia40.py の値（本人計測・本人決定 2026-12-01 の削り。角度は 5° 単位＝本人決定 2026-12-01）
import sys, math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from build123d import *
for f in ('Hiragino Sans', 'Hiragino Kaku Gothic ProN'):
    if any(f in x.name for x in font_manager.fontManager.ttflist): plt.rcParams['font.family'] = f; break
ROOT, OUT = sys.argv[1], sys.argv[2]
case = import_step(f'{ROOT}/new_case/myopia40/myopia40_case.step')
W, D = 240.6, 90.2; _bb = case.bounding_box(); HB = round(_bb.max.Z, 2); HF = round(HB - D * math.tan(math.radians(7)), 2)   # 高さはケースから
ZF, ZB = 8.0, 13.0; AF, AB, AS = 75.0, 75.0, 60.0
t = lambda a: math.tan(math.radians(a))
DF, DB, DS = ZF / t(AF), ZB / t(AB), (ZF + ZB) / 2 / t(AS)
OW, OD = 229.6, 77.2
k = DS / ((ZF + ZB) / 2)
def zb(y): return ZF + (ZB - ZF) * (y + D / 2) / D

def proj(origin, up, look):
    v, h = case.project_to_viewport(origin, up, look)
    return v, h
def draw(ax, edges, tf, **kw):
    for e in edges:
        pts = [e.position_at(t / 20) for t in range(21)] if e.geom_type != GeomType.LINE else [e.start_point(), e.end_point()]
        xs, ys = zip(*[tf(p.X, p.Y) for p in pts])
        ax.plot(xs, ys, **kw)
VIS = dict(color='k', lw=1.0); HID = dict(color='0.55', lw=0.5, ls=(0, (4, 3)))

def dim(ax, p1, p2, off, txt, horiz=True, fs=8):
    # p1・p2 の間の寸法線。horiz=True なら水平寸法（off は Y 方向のずれ）、False なら垂直寸法（off は X 方向のずれ）
    (x1, y1), (x2, y2) = p1, p2
    if horiz:
        y = off
        ax.plot([x1, x1], [y1, y], color='tab:blue', lw=0.4); ax.plot([x2, x2], [y2, y], color='tab:blue', lw=0.4)
        ax.annotate('', (x1, y), (x2, y), arrowprops=dict(arrowstyle='<->', color='tab:blue', lw=0.6, shrinkA=0, shrinkB=0))
        ax.text((x1 + x2) / 2, y, txt, ha='center', va='bottom', fontsize=fs, color='tab:blue', backgroundcolor='white')
    else:
        x = off
        ax.plot([x1, x], [y1, y1], color='tab:blue', lw=0.4); ax.plot([x2, x], [y2, y2], color='tab:blue', lw=0.4)
        ax.annotate('', (x, y1), (x, y2), arrowprops=dict(arrowstyle='<->', color='tab:blue', lw=0.6, shrinkA=0, shrinkB=0))
        ax.text(x, (y1 + y2) / 2, txt, ha='center', va='center', fontsize=fs, color='tab:blue', rotation=90, backgroundcolor='white')

fig = plt.figure(figsize=(19, 16))
gs = fig.add_gridspec(3, 2, width_ratios=[W + 40, D + 80], height_ratios=[D + 50, 60, 60])
axT, axF, axR, axS = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1]), fig.add_subplot(gs[0, 1])
axB, axN = fig.add_subplot(gs[2, 0]), fig.add_subplot(gs[2, 1])

# 平面図（上から）：X 右、Y 上が奥
v, h = proj((0, 0, 1000), (0, 1, 0), (0, 0, 0))
draw(axT, h, lambda x, y: (x, y), **HID); draw(axT, v, lambda x, y: (x, y), **VIS)
dim(axT, (-W / 2, D / 2), (W / 2, D / 2), D / 2 + 14, f'{W}')
dim(axT, (-OW / 2, OD / 2), (OW / 2, OD / 2), D / 2 + 6, f'開口 {OW}')
dim(axT, (W / 2, -D / 2), (W / 2, D / 2), W / 2 + 16, f'{D}', horiz=False)
dim(axT, (OW / 2, -OD / 2), (OW / 2, OD / 2), W / 2 + 7, f'開口 {OD}', horiz=False)
axT.text(-W / 2 + 2, -D / 2 - 9, f'縁の幅：左右 {(W - OW) / 2:.1f}（キーの並びから 6.0）・手前と奥 {(D - OD) / 2:.1f}（同 7.0）　開口の角 R1.5', fontsize=8)
axT.text(-W / 2 + 2, -D / 2 - 16, '破線：隠れ線（底の縁＝削りの下の縁、空洞の床、ポスト）', fontsize=8, color='0.4')
axT.set_title('平面図（上から）', fontsize=11)

# 正面図（手前から）：X 右、Z 上
v, h = proj((0, -1000, 15), (0, 0, 1), (0, 0, 15))
draw(axF, h, lambda x, y: (x, y + 15), **HID); draw(axF, v, lambda x, y: (x, y + 15), **VIS)
dim(axF, (-W / 2, HB), (-W / 2, 0), -W / 2 - 14, f'奥 {HB}', horiz=False)
dim(axF, (-W / 2, HF), (-W / 2, 0), -W / 2 - 6, f'{HF}', horiz=False)
dim(axF, (W / 2, ZF), (W / 2, 0), W / 2 + 6, f'{ZF:.0f}', horiz=False)
dim(axF, (W / 2 - k * zb(-D / 2 + DF), 0), (W / 2, 0), -9, f'{k * zb(-D / 2 + DF):.2f}', fs=7)
axF.text(W / 2 - 14, ZF / 2, f'{AS:.0f}°', fontsize=8, color='tab:red')
axF.text(0, -16, f'手前の削り：線は机から {ZF:.0f}、{AF:.0f}°（深さ {DF:.2f}）。右下の値は左右の削りの手前の端の深さ', ha='center', fontsize=8)
axF.set_title('正面図（手前から）', fontsize=11)

# 右側面図（右から）：横軸＝Y（右が奥）、Z 上
v, h = proj((1000, 0, 15), (0, 0, 1), (0, 0, 15))
pts = [p for e in v for p in (e.start_point(), e.end_point())]
sgn = 1 if max(pts, key=lambda p: p.Y).X > 0 else -1          # 奥（高い方）を右に
tfR = lambda x, y: (sgn * x, y + 15)
draw(axR, h, tfR, **HID); draw(axR, v, tfR, **VIS)
dim(axR, (-D / 2, HF), (D / 2, HF), HB + 8, f'{D}')
dim(axR, (D / 2, HB), (D / 2, 0), D / 2 + 14, f'{HB}', horiz=False)
dim(axR, (D / 2, ZB), (D / 2, 0), D / 2 + 6, f'{ZB:.0f}', horiz=False)
dim(axR, (-D / 2, HF), (-D / 2, 0), -D / 2 - 14, f'{HF}', horiz=False)
dim(axR, (-D / 2, ZF), (-D / 2, 0), -D / 2 - 6, f'{ZF:.0f}', horiz=False)
dim(axR, (-D / 2, 0), (-D / 2 + DF, 0), -7, f'{DF:.2f}', fs=7)
dim(axR, (D / 2 - DB, 0), (D / 2, 0), -7, f'{DB:.2f}', fs=7)
axR.text(-D / 2 + 2.5, 2.5, f'{AF:.0f}°', fontsize=8, color='tab:red'); axR.text(D / 2 - 13, 2.5, f'{AB:.0f}°', fontsize=8, color='tab:red')
axR.text(-8, (HF + HB) / 2 + 3.5, '上面 7°', ha='center', fontsize=8)
axR.text(0, -16, f'奥の削り：線 {ZB:.0f}・{AB:.0f}°（深さ {DB:.2f}）\n横の削りの線：手前 {ZF:.0f} → 奥 {ZB:.0f}（まっすぐ）', ha='center', fontsize=8)
axR.set_title('右側面図（右から）', fontsize=11)

# 断面（Y0、右の端）：横の削りの形
sec = case.intersect(Plane.XZ * Rectangle(400, 200))
for e in sec.edges():
    pts = [e.position_at(t / 10) for t in range(11)]
    axS.plot([p.X for p in pts], [p.Z for p in pts], color='k', lw=1.0)
axS.fill_between([], [])
dim(axS, (W / 2 - DS, 0), (W / 2, 0), -5, f'{DS:.2f}', fs=8)
axS.text(W / 2 - DS + 1.2, 1.0, f'{AS:.0f}°', fontsize=9, color='tab:red')
dim(axS, (W / 2, zb(0)), (W / 2, 0), W / 2 + 5, f'{zb(0):.1f}', horiz=False)
axS.text(W / 2 - 34, -14, f'横の削り：1枚の平らな面・{AS:.0f}°\n深さ：中央 {DS:.2f}／底の前の端 {k * zb(-D / 2 + DF):.2f}・奥の端 {k * zb(D / 2 - DB):.2f}\n一番薄い所 2.25（手前寄り、床と壁の角）', fontsize=8)
axS.set_xlim(W / 2 - 36, W / 2 + 12); axS.set_ylim(-18, HB + 4)
axS.set_title('断面 Y0（前後の中央）の右の端', fontsize=11)

# 背面図（奥から、USB 側）：横軸＝X（奥から見るので右が −X）、Z 上
v, h = proj((0, 1000, 15), (0, 0, 1), (0, 0, 15))
pts = [p for e in v for p in (e.start_point(), e.end_point())]
draw(axB, h, lambda x, y: (x, y + 15), **HID); draw(axB, v, lambda x, y: (x, y + 15), **VIS)
dim(axB, (-W / 2, HB), (-W / 2, 0), -W / 2 - 14, f'{HB}', horiz=False)
dim(axB, (-W / 2, ZB), (-W / 2, 0), -W / 2 - 6, f'{ZB:.0f}', horiz=False)
dim(axB, (W / 2 - k * zb(D / 2 - DB), 0), (W / 2, 0), -9, f'{k * zb(D / 2 - DB):.2f}', fs=7)
UW, UH, UZ = 14.34, 8.56, 7.98   # USB の外の座繰り（Fly 案A：上面と平行・1.6 下げ、USB の中心 机から 7.98（コネクタの前の端で）。差し込む向きは奥へ 7° 上がる）
dim(axB, (-UW / 2, UZ + UH / 2), (UW / 2, UZ + UH / 2), HB + 5, f'USB の座繰り {UW}×{UH} R3.95（窓 9.34×3.56 R1.45）', fs=7)
dim(axB, (UW / 2, UZ), (UW / 2, 0), UW / 2 + 8, f'{UZ}', horiz=False, fs=7)
axB.text(0, -16, f'奥の削り：線は机から {ZB:.0f}、{AB:.0f}°（深さ {DB:.2f}）。右下の値は左右の削りの奥の端の深さ。USB は上面と平行（Fly 案A、奥へ 7° 上がる）。座繰りは奥の削りの面の中（上の端 12.87）', ha='center', fontsize=8)
axB.set_title('背面図（奥から、USB 側）', fontsize=11)
axB.set_xlim(-W / 2 - 20, W / 2 + 12); axB.set_ylim(-20, HB + 12)
axN.axis('off')
axN.text(0, 0.9, '削りの角度（水平から、5° 単位＝本人決定 2026-12-01）', fontsize=10, transform=axN.transAxes)
axN.text(0, 0.05, '\n'.join([
    f'          線の高さ（机から）  角度   底の縁の深さ',
    f'手前        {ZF:.0f}               {AF:.0f}°    {DF:.2f}',
    f'奥          {ZB:.0f}              {AB:.0f}°    {DB:.2f}',
    f'左右        {ZF:.0f} → {ZB:.0f}          {AS:.0f}°    {k * zb(-D / 2 + DF):.2f}〜{DS:.2f}〜{k * zb(D / 2 - DB):.2f}',
    '',
    '計測からの角度：手前 76.0°・奥 52.4°・左右 56.3°（奥は Fly・USB のため 75°、左右は厚さのため 60°）',
    '（本人計測：線 8・13、深さ 2・10・7）']), fontsize=9, transform=axN.transAxes, family='monospace' if False else None)

for ax, (xl, yl) in ((axT, ((-W / 2 - 8, W / 2 + 22), (-D / 2 - 20, D / 2 + 22))), (axF, ((-W / 2 - 20, W / 2 + 12), (-20, HB + 6))),
                     (axR, ((-D / 2 - 20, D / 2 + 20), (-20, HB + 14)))):
    ax.set_xlim(*xl); ax.set_ylim(*yl)
for ax in (axT, axF, axR, axS, axB):
    ax.set_aspect('equal'); ax.axis('off')
fig.suptitle('myopia40 三面図（第三角法、単位 mm、外形はピン角）　削り：本人計測・角度 5° 単位（本人決定 2026-12-01）', fontsize=13)
fig.tight_layout(); fig.savefig(OUT, dpi=130)
print('saved')
