# ACUITY47 モデリング⑬ ウェイトの真鍮版の2D図面（JLCCNC提出用。形は step13 のウェイトと同じで、材質だけ H59 に変えた図面）
#   使い方：python output/ACUITY47_step13_図面_真鍮.py <ROOT> [PNGフォルダ]  → output/ACUITY47_step13_weight_brass_H59_drawing.pdf（A3横、1ページ）
#   本人決定 2026-11-30：ウェイトは SUS304 と真鍮の両方を見積もり、両方または片方を注文。真鍮は JLCCNC の材料ページで選べる H59。
#   重さは密度 8.5 g/cm³ として計算（一般的な値。推測）。SUS304 版の図面は ACUITY47_step13_drawings.pdf の3ページ目
#   図面の文字は英語（JLCCNCの担当者が読むため）。寸法の値はこのスクリプトの中で ACUITY47_step12.py と同じ式から計算する
import sys, math
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from build123d import *
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
PREVIEW = sys.argv[2] if len(sys.argv) > 2 else None   # 確認用のPNGを書き出すフォルダ（任意）
_page = [0]
def save(fig):
    pdf.savefig(fig)
    if PREVIEW:
        _page[0] += 1; fig.savefig(f'{PREVIEW}/sheet{_page[0]}.png', dpi=110)
    plt.close(fig)
OUT = f'{ROOT}/output'
S7, C7, T7 = math.sin(math.radians(7)), math.cos(math.radians(7)), math.tan(math.radians(7))
def zb(y): return -1.0 - T7 * (y + 46.6)
def wall_y(yb, z): return yb + ((z - zb(yb)) / C7) * S7
# ---- step12 と同じ値 ----
PW, PH, PR, GAP, GAP_Y, OV, SHIFT = 175.0, 31.3, 1.6, 0.2, 0.5, 12.0, 7.4
O = SHIFT * C7
Y0, Y1 = wall_y(O - PH / 2 * C7, 1.0), wall_y(O + PH / 2 * C7, -1.495)
YC = (Y0 + Y1) / 2
WS = [(sx, YC + dy) for sx in (-93.5, 93.5) for dy in (-9.5, 9.5)]
U_FRONT = 46.6 / C7                                  # 底面の手前の縁から y=0 の点まで（底面に沿って）
U_WIN = (O + 46.6) / C7                              # 底面の手前の縁から窓の中心まで
U_FEET = [(y + 46.6) / C7 for y in (-36.5, 36.5)]
# ウェイトの上の面（z'1.0）での外形の手前・奥の縁（窓の壁から 0.2 内側、y方向では 0.2/C7）
WY_F = wall_y(O - PH / 2 * C7, 1.0) + GAP / C7
WY_B = wall_y(O + PH / 2 * C7, 1.0) - GAP / C7
WYC = (WY_F + WY_B) / 2

parts = {k: import_step(f'{OUT}/ACUITY47_step13_{k}.step') for k in ('bottom', 'top', 'weight')}

def proj(shape, origin, up, look):
    v, h = shape.project_to_viewport(origin, up, look)
    return v, h
def draw(ax, v, h, lw=0.6):
    for es, st, c, w in ((h, (0, (3, 2)), '#9a9a9a', 0.35), (v, '-', '#111111', lw)):
        for e in es:
            pts = np.array([[p.X, p.Y] for p in (e.position_at(t / 24) for t in range(25))])
            ax.plot(pts[:, 0], pts[:, 1], color=c, lw=w, ls=st)
def section(ax, shape, plane, hcoord, hatch='////'):
    s = shape & plane
    if s is None: return
    for f in s.faces():
        for w in [f.outer_wire()] + list(f.inner_wires()):
            pts = []
            for e in w.edges():
                try:
                    ps = [e.position_at(t / 16) for t in range(17)]
                except Exception:          # とても短い辺は両端の点だけ使う
                    ps = [v.center() for v in e.vertices()]
                pts += [[getattr(p, hcoord), p.Z] for p in ps]
            pts = np.array(pts)
            ax.fill(pts[:, 0], pts[:, 1], facecolor='none', edgecolor='#111111', lw=0.6, hatch=hatch)
def view_axes(fig, rect, title, xl, yl):
    ax = fig.add_axes(rect); ax.set_aspect('equal'); ax.set_xlim(*xl); ax.set_ylim(*yl)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_visible(False)
    ax.set_title(title, fontsize=8, loc='left')
    return ax
def tag(ax, x, y, label, dx=6, dy=6, color='#c00000'):
    ax.annotate(label, xy=(x, y), xytext=(x + dx, y + dy), fontsize=6.5, color=color, fontweight='bold',
                ha='center', va='center', bbox=dict(boxstyle='circle,pad=0.15', fc='white', ec=color, lw=0.6),
                arrowprops=dict(arrowstyle='-', color=color, lw=0.5))
def table(fig, x, y, w, rows, colw, title, fs=6.2, rh=0.0165):
    fig.text(x, y + 0.006, title, fontsize=7.5, fontweight='bold', va='bottom')
    xs = np.cumsum([0] + colw) / sum(colw) * w + x
    for i, r in enumerate(rows):
        yy = y - i * rh
        for j, c in enumerate(r):
            fig.text(xs[j] + 0.002, yy - rh / 2, c, fontsize=fs, va='center', fontweight='bold' if i == 0 else 'normal')
        fig.add_artist(plt.Line2D([x, x + w], [yy - rh, yy - rh], lw=0.3, color='#555', transform=fig.transFigure))
    fig.add_artist(plt.Line2D([x, x + w], [y, y], lw=0.6, color='#111', transform=fig.transFigure))
    return y - len(rows) * rh
def frame(fig, part, sheet, material, mass=None):
    fig.add_artist(plt.Rectangle((0.01, 0.01), 0.98, 0.98, fill=False, lw=1.0, transform=fig.transFigure))
    tb = [('PROJECT', 'ACUITY47 keyboard case'), ('PART', part), ('MATERIAL', material), ('FINISH', 'As machined (no anodizing / no coating)'),
          ('QTY', '1'), ('UNITS', 'mm'), ('SCALE', 'not to scale - use STEP'), ('SHEET', sheet), ('DATE', '2026-11-30')]
    if mass: tb.insert(4, ('MASS', mass))
    x0, y0 = 0.765, 0.205
    for i, (k, v) in enumerate(tb):
        fig.text(x0, y0 - i * 0.0175, k, fontsize=6.5, fontweight='bold'); fig.text(x0 + 0.06, y0 - i * 0.0175, v, fontsize=6.5)
    fig.add_artist(plt.Rectangle((x0 - 0.005, y0 - len(tb) * 0.0175 + 0.004), 0.225, len(tb) * 0.0175 + 0.012, fill=False, lw=0.6, transform=fig.transFigure))
COMMON = ['1. The 3D STEP file (same name) is the master for all geometry. This drawing only adds threads, tolerances, material and notes.',
          '2. General tolerances: ISO 2768-m, unless a tolerance is given in the tables.',
          '3. Threads: cut ONLY the threads listed here. In the STEP the threaded holes are modelled as tap drill holes (flat bottom).',
          '   "Thread depth" = full thread length from the given face. Drill-point cone below the drill depth is acceptable.',
          '4. Edges: chamfers modelled in the STEP (C0.2; bottom case window edge C0.8) are required. All other edges: standard deburr only (break sharp edges ~0.2 max).',
          '5. Hole axes are perpendicular to the split face (datum A) unless noted "normal to bottom face".',
          '6. Datum A = split face (flat, parallel to the plate). Datum B / C = outer side faces (X and Y symmetric about the part centre).']

pdf = PdfPages(f'{OUT}/ACUITY47_step13_weight_brass_H59_drawing.pdf')
# ======================= Sheet 3: Weight =======================
w = parts['weight']
COMMON[0] = '1. The 3D STEP file ACUITY47_step13_weight.step is the master for all geometry. This drawing only adds tolerances, material and notes.'
n = np.array([0, S7, C7]); U = np.array([0, C7, -S7])   # 底面の法線と、底面に沿った向き（step12の図面の1ページ目と同じ）
mass = f'approx. {w.volume / 1000 * 8.5:.0f} g'
fig = plt.figure(figsize=(16.54, 11.69))
frame(fig, 'Weight, brass version (Weight_Brass)', '1 / 1', 'Brass H59', mass)
ax = view_axes(fig, (0.03, 0.58, 0.47, 0.36), "VIEW 1: from above (looking down along -Z', top face is flat and parallel to datum A)", (-105, 105), (-15, 32))
draw(ax, *proj(w, (0, 0, 500), (0, 1, 0), (0, 0, 0)))
for (x, y) in WS: tag(ax, x, y, 'H', 0, 8 if y > 5 else -8)
tag(ax, 40, 0.8, 'G', 0, 0); tag(ax, 93.5, YC, 'E', 9, 0); tag(ax, -93.5, YC, 'E', -9, 0)
ax = view_axes(fig, (0.52, 0.58, 0.47, 0.36), 'VIEW 2: from below, looking normal to the bottom face. Mirrored: +X is to the LEFT', (-105, 105), (-25, 25))
cw = np.array([0, O, zb(O)])
draw(ax, *proj(w, tuple(cw - 500 * n), tuple(U), tuple(cw)))
tag(ax, 0, 0, 'B', 0, 0)
ax = view_axes(fig, (0.03, 0.37, 0.30, 0.18), "SECTION X=93.5 (through H and ear E)", (-12, 28), (-12, 3))
section(ax, w, Box(0.002, 300, 100).moved(Location((93.5, 0, 0))), 'Y')
ax = view_axes(fig, (0.36, 0.37, 0.30, 0.18), "SECTION X=-60 (body)", (-12, 28), (-12, 3))
section(ax, w, Box(0.002, 300, 100).moved(Location((-60, 0, 0))), 'Y')
rows = [['ID', 'QTY', 'FEATURE', 'FROM FACE', 'POSITION / SIZE', 'TOL / NOTE'],
        ['H', '4', 'Ø3.4 thru + countersink Ø6.7 x 90 deg', 'top face', f'X ±93.5 ; Y {WS[0][1] - WYC:+.3f} and {WS[1][1] - WYC:+.3f} from top-face centre', 'position ±0.05 (mates case W)'],
        ['B', '1', 'Body outline 174.6 x 30.9, R1.4, walls NORMAL TO BOTTOM FACE', 'measured in a plane parallel to bottom face', 'symmetric in X', '174.6 0/-0.1 ; 30.9 0/-0.1'],
        ['E', '2', "Ears, thickness 2.495 (top face to ear underside), R1.4 outer corners", "ear underside perp. to Z'", f'X span 199.0 ; Y {Y0 + GAP_Y - WYC:+.3f}..{Y1 - GAP_Y - WYC:+.3f} from top-face centre', 'span 199.0 0/-0.1 ; 2.495 ±0.05'],
        ['G', '1', 'Cable groove (L shape), depth 2.495 from top face, R1.5 / R3.0', 'top face', 'per STEP', ''],
        ['C', '-', 'C0.2 chamfer on the bottom-face outer edge (all round)', 'bottom face', 'per STEP', 'visible from outside']]
table(fig, 0.03, 0.335, 0.72, rows, [3, 3, 34, 22, 34, 24], 'HOLE / FEATURE TABLE (Weight)', fs=5.8)
for i, tt in enumerate(COMMON[:2] + ['3. No threads in this part.', '4. Edges: chamfers modelled in the STEP (C0.2) are required. All other edges: standard deburr only (break sharp edges ~0.2 max).'] + [
        "5. Top face (Z'=1.0 in the assembly) is flat and parallel to datum A of the case; ear undersides are parallel to the top face.",
        '6. Top-face centre = middle of the body outline on the top face (X 0). Body walls are normal to the bottom face (7 deg to the top-face normal).',
        '7. Bottom face is visible from outside: keep it clean (machined finish OK, no clamp marks).',
        '8. Bottom face is parallel to the case bottom face and sits 1.0 inside it when assembled (recess, per STEP).',
        '9. Same geometry as the stainless SUS304 version. Only the material differs.']):
    fig.text(0.03, 0.215 - i * 0.0155, tt, fontsize=6.3)
save(fig)
pdf.close()
print('U_FRONT', round(U_FRONT, 3), 'U_WIN', round(U_WIN, 3), 'U_FEET', [round(u, 3) for u in U_FEET], 'Y0/Y1', round(Y0, 3), round(Y1, 3), 'WYC', round(WYC, 3), 'mass', mass)
