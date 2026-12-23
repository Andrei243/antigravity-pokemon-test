# Melcobor, the limestone snail (Carpathia No. 10044, Bug / Rock), sculpted from nothing on the skeleton and clips of the
# game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/melcobor.py -- <the export's Melcobor.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10044-Melcobor.jpg) and its brief (CP-dex-1b-plateau-more, "44.
# Melcobor: the limestone snail"): Melcut grown ancient. Its shell is a great coil of grey limestone, broken across into
# heavy joints, cracked, with ammonites set in it; under it a heavy grey-brown body on a wide wrinkled foot with a pale hem,
# a pale wrinkled throat between two folds of skin, and an old face: a lip that droops over the mouth, two feelers that hang
# from it, and small dark eyes on their stalks, their lids half down.
#
# The shell, the foot, the folds and the eyes on stalks are melcut.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, smoothstep, unit, spline, outward, sibling, args

s_ = sibling("melcut")
u_, m, mix, flat, noise = s_.u_, s_.m, s_.mix, s_.flat, s_.noise
TOWARD, RIGHT, UP, Place, brush, Whorls, near_face = s_.TOWARD, s_.RIGHT, s_.UP, s_.Place, s_.brush, s_.Whorls, s_.near_face

STONE, STONELT, STONEDK, SEAM, FOSSIL, FOSSILDK = "#A8A498", "#C6C2B5", "#878175", "#5E584E", "#9A9282", "#5A5145"
BODY, BODYLT, BODYDK, TAN, TANLT, TANDK, INK = "#92887A", "#AAA08E", "#6C6256", "#BFA680", "#D2BC98", "#8F7552", "#231812"
AT = Place(500, 905, 0.000843)
U = AT.U
ROUGH, HUE = noise(3, 0.42, 0.17), noise(7, 0.6, 0.25)


def jointed(joints, depth=0.18):
    """Heavy joints across a shell: how far in from the mouth each groove lies; the tube swells between them."""
    J = np.array(joints)
    def f(s, a):
        d = np.abs(np.asarray(s)[..., None] - J); i = d.min(-1); gap = np.interp(np.asarray(s), J, np.gradient(J)); return depth * (np.clip(i / gap * 2, 0, 1) ** 0.55 - 0.8) + 0.035 * ROUGH(np.asarray(s) * 2.2, np.asarray(a) * 0.35)
    return f, J


def fossil(k, W, tree, px, py, r, name, back=False, turn=60.0, hand=1, ribs=14):
    """An ammonite in the rock: a small flat coil, ribbed, laid on the shell as it curves and standing a little out of it."""
    d = TOWARD if back else -TOWARD; o = AT(px, py, 0) - d * 900 * U; h = tree.ray_cast(u_.Vector(o), u_.Vector(d))
    if h[0] is None:
        print("LOT: a fossil missed", name); return
    c, n = np.array(h[0]), unit(*np.array(h[1])); n = unit(*(n - d * 0.35)); w = Whorls((0, 0, 0), n, r * U, 2.45, turn, q=0.53, near=lambda s: 0.3 * 0.86 ** s * smoothstep(-0.03, 0.16, s), hand=hand, lap=0.94, relief=lambda s, a: 0.1 * np.cos(s * 2 * math.pi * ribs))
    big = r > 80; rows = np.linspace(0, 2.2, 176 if big else 110)
    def tone(S, A):
        a = np.abs((A + math.pi) % (2 * math.pi) - math.pi).ravel(); C = mix(flat(FOSSIL, S.size), "#C9C2B0", smoothstep(-0.1, 0.9, np.cos(S * 2 * math.pi * ribs)).ravel()); C = mix(C, FOSSILDK, smoothstep(0.0, -0.9, np.cos(S * 2 * math.pi * ribs)).ravel() * 0.8); return mix(C, FOSSILDK, smoothstep(1.9, 2.5, a) + smoothstep(0.55, 0.2, a)).reshape(*S.shape, 3)
    (V, F), C = w.shape(rows, tone, ring=16 if big else 12, throat=FOSSILDK); z = V @ n; Q = V - z[:, None] * n; P = []
    for q, e in zip(Q, z):
        g = tree.ray_cast(u_.Vector(c + q + n * 0.5 * W.R), u_.Vector(-n)); b = np.array(g[0]) if g[0] is not None and np.linalg.norm(np.array(g[0]) - c - q) < r * U * 1.1 else c + q; P.append(b + n * e)
    m.tint(k, name, outward((np.array(P), F)), C, "shell", surface="shell"); a = np.linspace(0, 2 * math.pi, 40, endpoint=False)


def add_shell(k):
    J = [-0.06, 0.055, 0.17, 0.285, 0.40, 0.515, 0.63, 0.745, 0.86, 0.96, 1.05, 1.14, 1.23, 1.32, 1.41, 1.5, 1.6, 1.7, 1.8, 1.92, 2.05, 2.2, 2.4, 2.6]; swell, J = jointed(J)
    W = Whorls(AT(606, 474, -60), near_face(30), 462 * U, 2.45, 208, q=0.5, near=lambda s: 0.43 * 0.99 ** s, squash=0.87, skew=0.1, relief=swell, square=2.5)
    rows = np.unique(np.concatenate([np.linspace(0, 2.4, 170), *[[j - 0.007, j - 0.003, j, j + 0.003, j + 0.007] for j in J if 0.01 < j < 2.39]]))
    def tone(S, A):
        t = S.ravel(); a = np.abs((A + math.pi) % (2 * math.pi) - math.pi).ravel(); d = np.abs(t[:, None] - J).min(1); b = HUE(t * 2.4, np.cos(a) * 0.5); C = mix(flat(STONE, t.size), STONELT, smoothstep(0.0, 0.8, b) * 0.7); C = mix(C, STONEDK, smoothstep(0.1, 0.9, -b) * 0.6)
        C = mix(C, STONELT, smoothstep(0.035, 0.015, d) * smoothstep(0.008, 0.013, d) * 0.6); C = mix(C, SEAM, smoothstep(0.0085, 0.004, d) * 0.9); return mix(C, SEAM, smoothstep(1.75, 2.4, a) * 0.85).reshape(*S.shape, 3)
    S, C = W.shape(rows, tone, ring=44, lip=STONEDK, throat="#3B332B"); m.tint(k, "shell", S, C, "shell", surface="shell"); W.heart(k, STONELT, "shell"); tree = m.tree_of(S)
    for i, (x, y, r, b, t) in enumerate(((432, 318, 98, 0, 20), (806, 268, 60, 0, 70), (618, 622, 54, 0, 100), (826, 608, 50, 0, 150), (775, 340, 88, 1, 10), (690, 610, 58, 1, 80), (560, 190, 56, 1, 200))):
        fossil(k, W, tree, x, y, r, f"fossil{i}", back=bool(b), turn=t)
    for i, (L, b) in enumerate((([(560, 180), (592, 214), (588, 246), (622, 270)], 0), ([(372, 262), (398, 250), (420, 262)], 0), ([(520, 500), (546, 520), (540, 552), (560, 580)], 0), ([(720, 170), (742, 200), (736, 236)], 0), ([(560, 420), (590, 450), (584, 486)], 1), ([(780, 330), (760, 360), (774, 396)], 1))):
        brush(k, tree, AT, f"crack{i}", L, [0.8, 3.6, 3.2, 0.8], SEAM, "shell", surface="shell", lift=0.0012, back=bool(b))
    return W


def old_eye(u, v):
    """Small and dark, the lid half down over it."""
    C = s_.dot_eye(pupil=(0.44, 0.5), off=(0, -0.12), white="#E4D8BE", iris="#7A4A2C", glint=0.15, ink="#120C0A")(u, v); C[v > 0.34 + 0.1 * u] = srgb(BODYDK); C[np.abs(v - 0.34 - 0.1 * u) < 0.09] = srgb(INK); return C


def melcobor(src, out):
    k = Kit(src, coat="skin")
    k.add("foot", s_.foot(AT, [(262, 330), (330, 215), (440, 100), (580, -20), (740, -150), (925, -300)], [168, 200, 206, 200, 172, 104, 14], [150, 270, 290, 240, 160, 76, 16], hem=34, wave=0.07, waves=6, lift=20, flare=1.35), BODY, "body")
    face = unit(*(TOWARD * 0.86 - RIGHT * 0.5)); side = np.cross(UP, face)
    rows = [((330, 800, 200), 122, 140, 190), ((306, 730, 222), 118, 122, 160), ((284, 640, 240), 108, 108, 132), ((266, 555, 246), 98, 98, 112), ((256, 492, 246), 92, 86, 96)]
    k.add("neck", s_.grounded(m.loft([(AT(*p), w * U, f * U, b * U) for p, w, f, b in rows], -face, side=side, seg=30), 8 * U), BODY, "head")
    k.add("head", ell(AT(250, 486, 250), (102 * U, 104 * U, 86 * U)), BODY, "head"); k.add("brow", ell(AT(232, 500, 305), (86 * U, 58 * U, 52 * U)), BODY, "head")
    # the lip that hangs over the mouth, in three soft lobes, and the feelers at its corners
    for i, (x, y, t, r) in enumerate(((178, 528, 322, 26), (212, 540, 352, 30), (256, 536, 362, 30), (298, 522, 340, 27))):
        k.add(f"lip{i}", ell(AT(x, y, t), (r * U * 1.2, r * U, r * U * 0.95)), BODY, "head")
    FEEL = [(170, 520, 306), (148, 548, 318), (129, 578, 322)], [(286, 528, 360), (292, 566, 376), (290, 600, 378)]
    for n, L in zip("LR", FEEL):
        k.add("feeler" + n, tube(AT.line(L), np.array([22, 14, 17]) * U), BODY, "head")
    s_.stalk(k, AT, "stalkL", [(206, 440, 262), (182, 398, 268), (164, 362, 270), (152, 338, 272)], [38, 21, 16, 18], BODY, "earL"); s_.stalk(k, AT, "stalkR", [(296, 438, 244), (296, 392, 246), (292, 350, 246), (290, 330, 246)], [38, 21, 16, 18], BODY, "earR")
    balls = [(AT(148, 326, 273), 37 * U, TOWARD * 0.95 - RIGHT * 0.25, "earL", -1), (AT(290, 312, 247), 38 * U, TOWARD * 0.97 - RIGHT * 0.2, "earR", 1)]
    for c, r, d, b, s in balls:
        k.add("ball" + b, ell(c, (r, r, r)), BODYDK, b)
    # two folds of skin down the throat, from the corners of the lip to the hem, and the wrinkles of a heavy body
    tree = s_.skin_tree(k, 0.008)
    RIMS = ([(312, 556), (330, 640), (352, 720), (392, 800), (436, 862)], [(164, 566), (166, 650), (170, 740), (176, 820)])
    s_.folds(k, tree, AT, RIMS, 19, TAN, "body", sink=0.3)
    for i, (L, r) in enumerate((([(430, 640), (478, 720), (548, 790), (640, 812)], 15), ([(400, 560), (420, 640), (440, 720), (500, 800)], 14), ([(600, 770), (680, 800), (770, 790)], 12))):
        s_.folds(k, tree, AT, [L], r, BODY, "body")
    W = add_shell(k); axis = AT(300, 700, 225)

    def skin(P, C):
        px, py, t = AT.back(P); C = flat(BODY, len(P)); b = HUE(px * U * 1.4 + t * U, py * U * 1.4); C = mix(C, BODYLT, smoothstep(0.1, 0.8, b) * 0.55 + smoothstep(470, 400, py) * 0.5); C = mix(C, BODYDK, smoothstep(0.1, 0.9, -b) * 0.6)
        mid = np.interp(py, [480, 555, 640, 730, 905], [256, 266, 284, 306, 360]); tm = np.interp(py, [480, 640, 905], [246, 240, 190]); x, f = px - mid, t - tm; ang = np.degrees(np.arctan2(x * 0.86 + f * 0.5, f * 0.86 - x * 0.5))      # round the neck from the way it faces
        hang = np.min([np.linalg.norm(P[:, None] - spline(AT.line(L), per=6)[None], axis=2).min(1) for L in FEEL], 0) / U
        throat = smoothstep(26, 34, hang) * smoothstep(190, 170, np.hypot(x, f) - np.maximum(py - 700, 0)) * smoothstep(74, 66, np.abs(ang + 4)) * smoothstep(545, 556, py) * smoothstep(-20, 10, f * 0.86 - x * 0.5); C = mix(C, TAN, throat); C = mix(C, TANLT, throat * smoothstep(700, 600, py) * 0.5)
        hem = smoothstep(34, 28, AT.floor - py); C = mix(C, TAN, hem); C = mix(C, TANDK, smoothstep(10, 2, AT.floor - py) * 0.7)
        d = np.linalg.norm(P - W.c, axis=1) / U; return mix(C, BODYDK, smoothstep(480, 380, d) * 0.6 * (1 - throat) * smoothstep(400, 460, px))
    m.build(k, skin, voxel=0.0068, smooth=3, band=0.008, wband=0.05)
    tree = m.tree_of(k.surfaces[k.name][:2])
    for i, L in enumerate(([(186, 634), (222, 648), (262, 644), (302, 628)], [(184, 700), (226, 716), (276, 712), (318, 696)], [(186, 768), (236, 786), (292, 782), (338, 762)], [(196, 832), (252, 850), (316, 846), (372, 826)])):
        brush(k, tree, AT, f"wrinkle{i}", L, [0.8, 4.2, 4.2, 0.8], TANDK, "head" if i < 2 else "body", surface="skin", lift=0.0012)
    for i, L in enumerate(([(452, 634), (500, 712), (566, 772), (650, 792)], [(418, 560), (438, 640), (460, 716), (516, 786)], [(616, 760), (690, 784), (770, 772)])):
        brush(k, tree, AT, f"crease{i}", L, [0.8, 4.6, 4.6, 0.8], BODYDK, "body", surface="skin", lift=0.0012)
    for i, L in enumerate(([(322, 566), (344, 650), (366, 728), (406, 806), (452, 868)], [(156, 570), (156, 650), (160, 740), (164, 820)])):
        brush(k, tree, AT, f"rim{i}", L, [0.8, 5, 5, 0.8], BODYDK, "head", surface="skin", lift=0.0012)
    brush(k, tree, AT, "mouth", [(180, 588), (208, 572), (246, 572), (284, 592)], [3, 8, 8, 3], INK, "head", surface="skin", lift=0.0014); m.build(k, None, name="marks")
    s_.globes(k, balls, old_eye, BODYDK, INK)
    k.export(out)


if __name__ == "__main__":
    melcobor(*args())
