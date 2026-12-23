# Stejarel, an oak sapling (Carpathia No. 10097), sculpted from nothing on the skeleton and clips of the game's own export of
# it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/stejarel.py -- <the export's Stejarel.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10097-Stejarel.jpg) and its brief (CP-dex-2b, "97. Stejarel: an oak
# sapling"): a young oak that means to be a great one. A straight trunk, its bark in long ridges that run down into bent
# roots, which are its feet; high on it the bark has split off a smooth pale face with angry brows; over the face, down to
# them, the knobbly cup of an acorn for a cap; out of the cap a few stout boughs and a spread crown of big lobed leaves. Two
# branching arms with a few young leaves, and from one of them hangs an acorn.
#
# oak (a lobed leaf with its ribs and a light edge) is for whoever needs one.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, smoothstep, unit, spline, outward, sibling, args

c_ = sibling("clopotel")
v_, u_, m, mix, flat, noise = c_.v_, c_.u_, c_.m, c_.mix, c_.flat, c_.noise
TOWARD, RIGHT, UP, Place, around = c_.TOWARD, c_.RIGHT, c_.UP, c_.Place, c_.around

BARK, BARKLT, BARKDK, GROOVE = "#C29448", "#DDB662", "#96683A", "#6A4526"
FACE, FACELT, FACEDK, INK = "#E6BD62", "#F3D384", "#C89646", "#2C1B10"
CUP, CUPLT, CUPDK = "#7D5E3E", "#9C7A52", "#4C3521"
LEAF, LEAFLT, LEAFDK, LEAFDP, VEIN = "#5BA22A", "#93D152", "#3F7A22", "#2B5519", "#2F611B"
NUT, NUTLT = "#D99C3C", "#F6CE77"
AT = Place(507, 935, 0.000995)


def oak(k, at, name, a, b, wide, tone=0.0, bone="crown", face=TOWARD, droop=0.12, share=None, lobes=3, thick=5.0, bow=0.0):
    """An oak leaf from a to b (places of the picture), wide across in pixels, looking along face: round lobes that lean to its
    tip, dark ribs into each, a light edge. tone: -1 a leaf in the shade, 1 one in the sun."""
    A0, B0 = np.array(at(*a)), np.array(at(*b)); d = B0 - A0; L = np.linalg.norm(d); d /= L; f = np.asarray(face, float); f = unit(*(f - d * (f @ d))); s = np.cross(d, f); n, q = lobes * 13 + 4, 11; t = np.linspace(0, 1, n); g = np.linspace(-1, 1, q)
    wave = 1 - np.abs(np.sin(math.pi * (t * (lobes + 0.62) - 0.12))) ** 0.62; env = np.interp(t, [0, 0.06, 0.14, 0.34, 0.6, 0.8, 0.92, 0.98, 1], [0.07, 0.14, 0.5, 0.9, 1.06, 0.92, 0.7, 0.42, 0.06]); hw = env * (1 - 0.6 * wave * smoothstep(0.08, 0.16, t) * smoothstep(0.99, 0.95, t)) * wide * 0.48 * at.U
    T, G = np.meshgrid(t, g, indexing="ij"); H = hw[:, None] * G; P = A0 + d * (L * T + 0.2 * np.abs(H) * smoothstep(1.0, 0.85, T))[..., None] + s * (H + bow * L * np.sin(math.pi * T))[..., None] + f * (0.3 * np.abs(H) - droop * L * T ** 2 + 0.05 * L * np.sin(math.pi * T))[..., None]
    N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
    if (N @ f).sum() < 0:
        P, N, T, G, H = P[:, ::-1], -N[:, ::-1], T[:, ::-1], G[:, ::-1], H[:, ::-1]
    N[-1] *= 0.1; x, y = T.ravel(), G.ravel(); base = mix(flat(LEAF, len(x)), LEAFLT if tone > 0 else LEAFDK, np.full(len(x), abs(tone) * 0.75)); C = mix(base, LEAFDK, smoothstep(0.02, 0.3, y) * 0.45)
    vein = np.abs((((x - np.abs(y) * 0.1) * (lobes + 0.62) + 0.88) % 1) - 0.5) * smoothstep(0.02, 0.1, x); C = mix(C, VEIN, smoothstep(0.13, 0.07, vein) * (np.abs(y) < 0.72) * 0.75); C = mix(C, VEIN, smoothstep(0.15, 0.08, np.abs(y)) * smoothstep(1.0, 0.85, x) * 0.95); C = mix(C, LEAFLT, (smoothstep(0.86, 0.96, np.abs(y)) + smoothstep(0.95, 0.99, x)) * 0.75)
    c = u_.Cloth(P, N, C.reshape(P.shape), at.U); c.sink = 1.4; c.lay(k, name, bone, share, thick=thick, lining=LEAFDP if tone < 0.3 else LEAFDK, step=(2, 3), surface="leaf")


def add_crown(k, at):
    """The crown: a dark heart, and big leaves spread over it on every side."""
    P, F = m.melt(k, [ell(at(x, y, t), np.array((rx, rx * 0.85, ry)) * at.U, sub=3) for x, y, t, rx, ry in ((512, 300, -4, 108, 74), (440, 318, 0, 60, 48), (600, 310, -6, 74, 56), (520, 236, -8, 66, 56), (512, 352, 0, 70, 34))], 0.009, 3); m.tint(k, "heart", (P, F), flat("#32611C", len(P)), "crown", surface="leaf")
    A = [# (root, tip, breadth, tone, how much it looks up, to the right)
         ((420, 290, 30), (288, 148, 34), 122, 0.25, 0.3, -0.3), ((470, 262, 16), (424, 92, 16), 100, -0.35, 0.3, -0.1), ((498, 262, 34), (572, 72, 38), 128, 0.35, 0.3, 0.05), ((604, 282, 26), (730, 130, 32), 122, 0.3, 0.3, 0.3), ((592, 250, -10), (600, 140, -14), 92, -0.7, 0.2, 0.1),
         ((486, 350, 92), (418, 172, 84), 124, 0.45, 0.25, -0.12), ((508, 356, 92), (640, 250, 90), 112, 0.4, 0.4, 0.2), ((392, 322, 24), (218, 296, 24), 98, 0.0, 0.45, -0.4), ((434, 392, 70), (318, 312, 78), 100, 0.4, 0.4, -0.35), ((424, 384, 34), (260, 418, 40), 92, 0.05, 0.5, -0.4),
         ((648, 296, 6), (822, 240, 4), 96, -0.3, 0.45, 0.4), ((632, 372, 46), (776, 304, 50), 102, 0.3, 0.45, 0.35), ((640, 380, 22), (806, 428, 26), 94, 0.05, 0.5, 0.45), ((624, 388, 44), (708, 470, 52), 82, -0.35, 0.4, 0.3), ((588, 366, 82), (692, 302, 80), 84, -0.15, 0.4, 0.25), ((452, 344, 60), (352, 268, 58), 92, -0.6, 0.35, -0.2), ((560, 330, 60), (520, 170, 62), 104, -0.3, 0.3, 0.0), ((470, 320, 50), (392, 196, 54), 100, -0.3, 0.3, -0.2)]
    for i, (a, b, w, tone, up, rt) in enumerate(A):
        oak(k, at, f"leaf{i}", a, b, w, tone, face=TOWARD + UP * up + RIGHT * rt, bow=0.05 * (-1) ** i)
    B = [((590, 300, -40), (716, 160, -50), 122, 0.2, 0.3, 0.3), ((520, 270, -44), (478, 84, -48), 124, 0.3, 0.3, 0.0), ((420, 300, -40), (300, 180, -48), 118, 0.2, 0.3, -0.3), ((520, 356, -92), (610, 186, -86), 124, 0.45, 0.25, 0.1), ((500, 360, -92), (382, 246, -88), 112, 0.35, 0.4, -0.2), ((600, 380, -66), (742, 322, -72), 104, 0.35, 0.45, 0.35),
         ((430, 384, -62), (292, 350, -70), 100, 0.35, 0.45, -0.35), ((590, 388, -60), (704, 440, -72), 92, 0.0, 0.5, 0.3), ((440, 392, -56), (330, 446, -66), 90, -0.1, 0.5, -0.3), ((512, 384, -92), (520, 268, -100), 100, 0.1, 0.4, 0.0)]
    for i, (a, b, w, tone, up, rt) in enumerate(B):
        oak(k, at, f"back{i}", a, b, w, tone, face=-TOWARD + UP * up + RIGHT * rt, bow=0.05 * (-1) ** i)


def wood(at, pale=0.0):
    W = noise(3, 0.06, 0.03)
    def f(P):
        g = W(P[:, 0] + P[:, 1] * 0.7, P[:, 2] * 0.8); C = mix(flat(BARK, len(P)), BARKLT, smoothstep(0.0, 0.7, g) * 0.6 + pale); return mix(C, BARKDK, smoothstep(-0.2, -0.8, g) * 0.6)
    return f


def add_arms(k, at):
    U = at.U; T = lambda L, r: tube(at.line(L), np.array(r) * U, seg=12, per=5); sh = lambda b, x0, x1: (lambda P: (lambda q: {b: q, "body": 1 - q})(smoothstep(x0, x1, at.back(P)[0])))
    aL, aR = sh("armL", 432, 400), sh("armR", 580, 610)
    u_.skin_piece(k, "armwoodL", [T([(452, 634, 20), (418, 652, 34), (382, 664, 50), (342, 642, 62), (304, 604, 68), (262, 606, 70), (222, 604, 72)], (27, 25, 21, 17, 14, 11, 8)), T([(290, 604, 68), (262, 586, 72), (244, 562, 74)], (11, 9, 7.5)), T([(324, 622, 64), (316, 588, 62), (302, 558, 60)], (12, 10, 7.5)), T([(344, 642, 60), (304, 646, 72), (258, 640, 78)], (13, 10, 7.5))], wood(at), "armL", 0.0046, share=aL, surface="leaf")
    u_.skin_piece(k, "armwoodR", [T([(566, 618, 20), (604, 640, 34), (644, 690, 52), (668, 740, 62), (684, 768, 66)], (28, 26, 22, 19, 16)), T([(672, 746, 62), (654, 768, 72), (646, 786, 78)], (14, 11, 8)), T([(682, 764, 66), (696, 790, 72), (697, 818, 74)], (13, 10, 7.5)), T([(684, 764, 66), (712, 772, 68), (727, 800, 70)], (12, 9, 7.5)), T([(680, 756, 62), (704, 754, 58), (728, 748, 56)], (10, 8, 7)), T([(610, 646, 36), (644, 620, 42), (676, 584, 46), (700, 584, 48), (728, 568, 50)], (17, 14, 11, 9, 7.5)), T([(676, 588, 46), (682, 562, 46), (690, 540, 46)], (10, 8, 7))], wood(at), "armR", 0.0046, share=aR, surface="leaf")
    young = lambda a, b: mix(mix(flat(LEAF, len(a)), LEAFLT, smoothstep(-0.05, 0.1, b) * 0.6), VEIN, smoothstep(0.2, 0.08, np.abs(b)) * 0.9)
    for i, (P, w, b, s) in enumerate((([(246, 572, 74), (232, 548, 78), (240, 524, 80)], 15, "armL", aL), ([(252, 580, 74), (226, 578, 78), (206, 566, 80)], 12, "armL", aL), ([(304, 584, 62), (322, 570, 66), (336, 546, 66)], 14, "armL", aL), ([(262, 638, 78), (246, 652, 82), (232, 668, 84)], 13, "armL", aL),
                                      ([(684, 562, 46), (696, 536, 50), (718, 510, 52)], 18, "armR", aR), ([(680, 564, 48), (668, 550, 50), (668, 526, 50)], 12, "armR", aR), ([(694, 586, 50), (706, 600, 56), (724, 614, 58)], 13, "armR", aR), ([(702, 752, 60), (722, 742, 62), (746, 742, 62)], 13, "armR", aR), ([(724, 778, 68), (748, 768, 70), (770, 772, 70)], 13, "armR", aR))):
        v_.petal(k, at, f"young{i}", P, TOWARD + UP * 0.3, w, young, b, share=s, prof=((0, 0.2), (0.25, 0.8), (0.5, 1.0), (0.8, 0.66), (1, 0.06)), cup=0.3, na=12, nb=9, thick=5, lining=LEAFDK, step=(3, 4))
    hold = lambda P: {"armL": np.full(len(P), 0.95), "body": np.full(len(P), 0.05)}; o = np.array(at(298, 690, 76)); r = 32 * U                                # the acorn it carries
    u_.cord_of(k, "stalk", np.array(at.line([(300, 644, 72), (296, 656, 76), (298, 672, 76)])), 5.5 * U, CUPDK, "armL", share=hold, surface="leaf", ends=1)
    V, F = m.loft([(o - UP * y * U, w * U, w * U, w * U) for y, w in ((-12, 25), (6, 28), (24, 23), (37, 12), (45, 4))], TOWARD, side=RIGHT, seg=20); m.tint(k, "nut", (V, F), mix(mix(flat(NUT, len(V)), NUTLT, smoothstep(17 * U, 6 * U, np.linalg.norm(V - (o + (-RIGHT * 10 + TOWARD * 24 + UP * -6) * U), axis=1))), BARKDK, smoothstep(-30 * U, -46 * U, (V - o) @ UP) * 0.7), "armL", share=hold, surface="metal")
    B = [ell(o + UP * 8 * U, (r, r, r * 0.6), sub=3)] + [ell(o + UP * (4 + 13 * j) * U + (RIGHT * math.sin(a) + TOWARD * math.cos(a)) * r * (0.92 - 0.3 * j), (8 * U,) * 3, sub=2) for j, n in enumerate((11, 8)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False) + 0.3 * j]; P, F = m.melt(k, B, 0.0042, 2); m.tint(k, "nutcup", (P, F), mix(flat(CUP, len(P)), CUPDK, smoothstep(r * 1.06, r * 0.9, np.hypot((P - o) @ RIGHT, (P - o) @ TOWARD)) * smoothstep(20 * U, 0, (P - o) @ UP) * 0.6), "armL", share=hold, surface="leaf")


def add_cap(k, at):
    """The cup of an acorn, knobbled, drawn down to its brows and lower behind."""
    U = at.U; low = lambda a: 462 + 46 * (1 - np.cos(np.radians(np.asarray(a, float) + 14))) / 2; B = []; rs = np.random.RandomState(3)
    V, F = m.loft([(at(513, y, -2), w * U, w * 0.95 * U, w * 0.95 * U) for y, w in ((414, 58), (432, 84), (452, 97), (470, 98))], TOWARD, side=RIGHT, seg=26); px, py, t = at.back(V); V = V - UP * (smoothstep(430, 470, py) * (low(np.degrees(np.arctan2(px - 513, t))) - 462) * U)[:, None]; V[:, 2] = np.maximum(V[:, 2], at(0, low(np.degrees(np.arctan2(px - 513, t))) + 5)[:, 2]); B.append((V, F))
    for j, (n, q, w, r) in enumerate(((13, 1.0, 97, 20), (12, 0.55, 93, 24), (10, 0.12, 74, 23), (5, -0.1, 40, 20))):
        for i in range(n):
            a = 360 * (i + 0.5 * (j % 2)) / n + rs.uniform(-9, 9); y = 418 + (low(a) - 418) * q; y += rs.uniform(-6, 6) * (j > 0); g = r * rs.uniform(0.78, 1.18); B.append(ell(at(513 + w * math.sin(math.radians(a)), y, -2 + w * 0.95 * math.cos(math.radians(a))), np.array((g, g, g * 0.85)) * U, sub=2))
    P, F = m.melt(k, B, 0.006, 3); w = sibling("mumapadura"); h, N = w.relief(P, F); C = mix(flat(CUP, len(P)), CUPLT, smoothstep(0.0004, 0.0022, h) * 0.6 * smoothstep(-0.2, 0.6, N[:, 2])); C = mix(C, CUPDK, np.maximum(smoothstep(-0.0002, -0.0016, h) * 0.85, smoothstep(0.0, -0.7, N[:, 2]) * 0.7)); m.tint(k, "cap", (P, F), C, "body", surface="leaf")


# The pale face: its edge on the picture, the bark's torn lower rim
EDGE = [(431, 486), (430, 540), (434, 572), (446, 596), (462, 610), (474, 618), (487, 632), (500, 617), (516, 616), (532, 606), (548, 592), (560, 570), (566, 540), (568, 486)]


def within(px, py):
    """How far inside the face a place of the picture lies, in pixels."""
    E = np.array(EDGE, float); lo, hi = np.interp(py, E[:7, 1], E[:7, 0]), np.interp(py, E[:5:-1, 1], E[:5:-1, 0]); return np.where((py > 470) & (py < 632), np.minimum(px - lo, hi - px), -9.0)


def look(u, v):
    C = mix(flat("#3A2418", len(u)), "#7E5230", smoothstep(-0.15, -0.95, v)); C[np.hypot(u, v) > 0.9] = srgb(INK); C[np.hypot((u + 0.3) / 0.3, (v - 0.18) / 0.3) < 1] = (1, 1, 1); return C


def stejarel(src, out):
    k = Kit(src, coat="leaf"); at = AT; U = at.U; rs = np.random.RandomState(5)
    W = around([(430, 76), (560, 79), (680, 84), (760, 94), (800, 108), (830, 128)]); X = lambda y: 508 + 2 * (y > 700)
    k.add("trunk", m.loft([(at(X(y), y, 0), W(y) * U * 0.97, W(y) * 0.86 * U, W(y) * 0.86 * U) for y in (436, 500, 580, 660, 720, 762, 786)], TOWARD, side=RIGHT, seg=32), BARK, "body", surface="leaf")
    n = 21
    for i in range(n):                                                                                                         # the ridges of its bark, open before the face
        a = 2 * math.pi * (i + rs.uniform(-0.18, 0.18)) / n; c = math.cos(a); deg = math.degrees(math.atan2(math.sin(a), c)); y0 = 646 - 0.6 * abs(deg) if abs(deg + 5) < 58 else 450; Y = np.linspace(y0, 796, 7); wob = 0.035 * np.sin(Y * 0.021 + i * 1.9)
        k.add(f"ridge{i}", tube([at(X(y) + W(y) * 0.99 * math.sin(a + q), y, W(y) * 0.88 * math.cos(a + q)) for y, q in zip(Y, wob)], np.array([5, 9.5, 10.5, 10, 11, 11, 12]) * U, seg=8, per=4), BARK, "body", surface="leaf")
    R = [("L", [(462, 772, 20), (398, 812, 20), (374, 858, 24), (350, 884, 26), (326, 889, 28)], (38, 30, 23, 18, 13)), ("L", [(472, 780, 54), (442, 822, 88), (450, 872, 104), (434, 906, 112), (412, 912, 120)], (39, 34, 26, 21, 15)), ("R", [(544, 784, 52), (580, 826, 84), (580, 876, 94), (594, 908, 100), (612, 912, 110)], (40, 35, 27, 22, 16)),
         ("R", [(560, 772, 6), (626, 812, 4), (652, 858, 2), (678, 884, 0), (702, 889, 0)], (38, 30, 23, 18, 13)), ("R", [(552, 780, -52), (598, 836, -80), (610, 876, -90), (642, 890, -98)], (36, 28, 20, 10)), ("L", [(466, 780, -52), (424, 836, -82), (420, 876, -94), (386, 892, -104)], (36, 28, 20, 10)), ("L", [(505, 790, -66), (500, 846, -98), (506, 880, -116), (490, 892, -134)], (34, 27, 19, 10))]
    for i, (s, L, r) in enumerate(R):
        k.add(f"root{i}", tube(at.line(L), np.array(r) * U, seg=14, per=6), BARK, "leg" + s, surface="leaf"); P = np.array(at.line(L)); g = np.array(r) * U; e = unit(*np.cross(P[-1] - P[0], UP))
        for j, (x, y) in enumerate(((0.62, 0.7), (-0.62, 0.7), (0.0, 0.93))):                                                    # the same ridges run on over them
            k.add(f"root{i}ridge{j}", tube(P[:-1] + e * (g[:-1] * x)[:, None] + (UP * 0.8 + unit(*((P[-1] - P[0]) * (1, 1, 0))) * 0.6) * (g[:-1] * y)[:, None], (np.array((9, 9, 8, 7, 6)) * U)[:len(r) - 1], seg=7, per=5), BARK, "leg" + s, surface="leaf")
    for i, (L, r) in enumerate((([(494, 440, 10), (486, 390, 18), (478, 330, 30)], (30, 23, 19)), ([(556, 440, 6), (572, 396, 12), (590, 340, 20)], (31, 25, 20)), ([(454, 444, 0), (438, 410, 6), (420, 372, 14)], (24, 19, 15)), ([(590, 448, 0), (622, 412, 4), (656, 376, 8)], (24, 19, 15)), ([(500, 440, -30), (480, 380, -46), (450, 340, -50)], (28, 22, 18)), ([(550, 440, -30), (570, 390, -50), (596, 350, -56)], (28, 22, 18)))):
        V, F = outward(tube(at.line(L), np.array(r) * U, seg=12, per=5)); m.tint(k, f"bough{i}", (V, F), wood(at, 0.2)(V), "crown", share=lambda P: (lambda q: {"crown": q, "body": 1 - q})(smoothstep(440, 400, at.back(P)[1])), surface="leaf")
    tree = m.tree_of(k._fuse(0.0058, 2)); w = sibling("mumapadura")
    c_.brush(k, tree, at, "edge", [(x, y) for x, y in EDGE], (4.0,), GROOVE, "body", lift=0.0012, per=3); c_.brush(k, tree, at, "mouth", [(472, 583), (486, 579), (501, 581), (506, 576)], (2, 4.2, 4.2, 2.2), INK, "body")
    for i, L in enumerate(([(431, 507), (446, 510), (461, 517), (479, 530)], [(552, 503), (536, 507), (519, 515), (502, 529)])):
        c_.brush(k, tree, at, f"brow{i}", L, (4, 7.5, 8, 4.5), INK, "body", lift=0.0052)
    add_cap(k, at); add_arms(k, at); add_crown(k, at)
    def skin(P, C):
        px, py, t = at.back(P); h, N = w.relief(P, k.surfaces[k.name][1]); C = mix(flat(BARK, len(P)), BARKLT, smoothstep(0.0003, 0.0022, h) * 0.95); C = mix(C, BARKDK, smoothstep(0.35, 0.85, N @ RIGHT) * 0.55); C = mix(C, GROOVE, smoothstep(-0.0004, -0.0022, h) * 0.9); q = within(px, py) * (t > 0)
        F = mix(mix(flat(FACE, len(P)), FACELT, smoothstep(40, 5, np.hypot(px - 480, py - 500)) * 0.8), FACEDK, np.maximum(smoothstep(520, 566, px), smoothstep(560, 625, py)) * 0.6); e = smoothstep(-1.5, 3, q)[:, None]; return C * (1 - e) + F * e
    u_.build(k, skin, voxel=0.0058, smooth=2, band=0.008, wband=0.03)
    c_.round_eyes(k, tree, at, ((455, 543), (521, 542)), (21, 27), look, "#E9C36E", INK, "body", line=0.17)
    k.export(out)


if __name__ == "__main__":
    stejarel(*args())
