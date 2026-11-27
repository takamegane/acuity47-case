# モデリング⑥ USBの窓の内側の端の薄い肉をなくす案の比較（ポケットB＝USBシェルの下のポケット）
#   現状：ポケットB X±5.8・Y 33〜38.6・角R1.5、窓の切り抜きは Y 38.59 から（0.01の切り欠き）
#   案1：窓の切り抜きを Y 38.6 から（切り欠きは消えるが、薄い肉は残る）
#   案2：ポケットB を X±6.2（角R1.5 の中心 X±4.7 が窓の端 X±4.67 より外）
#   案3：ポケットB は X±5.8 のまま、角を R1.13（JLCCNCの目安 (深さ6.3/10)+0.5 ちょうど。角の中心が窓の端 X±4.67 と一致）
#   調べる高さ：①窓の高さ z'=-2.65（ポケットA・B・窓） ②基板座の高さ（基板座の輪郭・中央の手前・ポケットB）
#   使い方：python 'output/⑥ポケットB_比較.py' <ROOT> <出力png>
import sys, math, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from build123d import *
plt.rcParams['font.family'] = 'Hiragino Sans GB'; plt.rcParams['axes.unicode_minus'] = False
ROOT, OUT = sys.argv[1:3]
src = import_step(f'{ROOT}/base/top_mount_case_v3.step')
fly = [c for c in src.children if 'Fly' in c.label][0]
board = max(fly.solids(), key=lambda s: s.bounding_box().size.X * s.bounding_box().size.Y if s.bounding_box().size.Z < 1.7 else 0)
bf = sorted([f for f in board.faces() if f.geom_type == GeomType.PLANE and f.normal_at().Z < -0.99], key=lambda f: -f.area)[0]
bf = bf.moved(Location((0, 0, -bf.center().Z)))
seat = offset(bf, 0.5, kind=Kind.ARC)
def rr(x0, x1, y0, y1, r):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2) * RectangleRounded(x1 - x0, y1 - y0, r) if r > 0.02 else Pos((x0 + x1) / 2, (y0 + y1) / 2) * Rectangle(x1 - x0, y1 - y0)
A = rr(-7.5, 7.5, 29.57, 37.2, 1.5)
notch = rr(-7.5, 7.5, 28.07, 31.0, 0)
WIN_HALF = 4.67
REC = Pos(0, 43.1) * Rectangle(14.34, 7.0)          # 外側の座繰り（z'=-2.65 では X±7.17）
VARS = [('現状', 5.8, 1.5, 38.59), ('案1：窓をY38.6から', 5.8, 1.5, 38.6), ('案2：ポケットB X±6.2（R1.5）', 6.2, 1.5, 38.6), ('案3：ポケットBの角 R1.13', 5.8, 1.13, 38.6)]
FRAME = Pos(0, 36) * Rectangle(30, 14)
def thin(material):
    try:
        opened = offset(offset(material, -0.1, kind=Kind.ARC), 0.1, kind=Kind.ARC)
        t = material - opened
        return [f for f in t.faces() if f.area > 1e-5]
    except Exception as ex:
        print('thin() failed', ex); return []
def draw(ax, shp, **kw):
    for f in (shp.faces() if hasattr(shp, 'faces') else [shp]):
        P = [f.outer_wire().position_at(t / 800) for t in range(801)]
        ax.fill([p.X for p in P], [p.Y for p in P], **kw)
        for w in f.inner_wires():
            Q = [w.position_at(t / 400) for t in range(401)]
            ax.fill([q.X for q in Q], [q.Y for q in Q], fc='white', ec=kw.get('ec', 'k'), lw=kw.get('lw', 0.6))
def outline(ax, shp, **kw):
    for f in shp.faces():
        P = [f.outer_wire().position_at(t / 800) for t in range(801)]
        ax.plot([p.X for p in P], [p.Y for p in P], **kw)
contact0 = None
fig, axs = plt.subplots(2, 4, figsize=(24, 12.5))
for c, (name, bx, br, wy) in enumerate(VARS):
    B = rr(-bx, bx, 33.0, 38.6, br)
    WIN = Pos(0, (wy + 39.6) / 2) * Rectangle(2 * WIN_HALF, 39.6 - wy)
    # ① 窓の高さ
    empty1 = A + B + WIN + REC
    mat1 = FRAME - empty1
    # ② 基板座の高さ
    empty2 = seat + notch + B
    mat2 = FRAME - empty2
    contact = (bf - A - B).area
    if contact0 is None: contact0 = contact
    # 窓の端の薄い肉の厚さ（X=4.67 で、ポケットBの角と Y 38.6 の間）
    cx = bx - br
    wedge = 0.0 if cx >= WIN_HALF - 1e-9 else 38.6 - ((38.6 - br) + math.sqrt(max(0.0, br**2 - (WIN_HALF - cx)**2)))
    print(f'{name}: wedge {wedge:.3f} contact {contact:.2f} ({contact - contact0:+.2f})')
    for r, (mat, zl) in enumerate(((mat1, "窓の高さ z'=-2.65"), (mat2, "基板座の高さ z'=-1.495から1.0"))):
        ax = axs[r, c]
        draw(ax, mat, fc='#f0c9a0', ec='k', lw=0.6)
        if r == 0 and wedge > 0:
            ax.annotate(f'薄い肉（厚さ0から{wedge:.3f}）', xy=(4.5, 38.585), xytext=(2.2, 39.7), arrowprops=dict(arrowstyle='->', color='red'), color='red', fontsize=10.5)
        if r == 0 and name == '現状':
            ax.annotate('0.01の切り欠き', xy=(4.62, 38.595), xytext=(2.2, 39.2), arrowprops=dict(arrowstyle='->', color='purple'), color='purple', fontsize=10.5)
        if r == 0 and name.startswith('案3'):
            ax.text(2.2, 39.6, '角の丸みの中心が窓の端と一致\n（形が接する境目でCADが不安定になりやすい）', color='dimgray', fontsize=9.5)
        outline(ax, bf, color='tab:green', lw=1.0)
        ax.axvline(WIN_HALF, color='tab:blue', ls=':', lw=0.7); ax.axvline(-WIN_HALF, color='tab:blue', ls=':', lw=0.7)
        ax.set_xlim(2.0, 10.0); ax.set_ylim(34.0, 40.2); ax.set_aspect('equal'); ax.grid(alpha=.25)
        sub = f'窓の端の薄い肉 {wedge:.3f}' if r == 0 else f'基板の下の座の面積 {contact:.1f}（{contact - contact0:+.2f}）'
        ax.set_title(f'{name}\n{zl}　{sub}', loc='left', fontsize=11)
fig.suptitle('USBの窓の内側の端（右側、上から見た断面）。橙＝ボトムケース、緑＝Flyの基板の外形、青の点線＝窓の端 X±4.67', fontsize=13)
fig.tight_layout(rect=(0, 0, 1, 0.95)); fig.savefig(OUT, dpi=85)
