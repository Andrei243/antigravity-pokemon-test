# Coltarina, the edelweiss lady (Carpathia No. 10079), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/coltarina.py -- <the export's Coltarina.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10079-Coltarina.jpg) and its brief (CP-dex-1, "79. Coltarina"): a tall
# slender lady of the high crags whose head is an edelweiss: a round face of yellow felt in a star of thick white petals,
# and behind it an arch of small flowers of the same kind. Her gown is long downy leaves, grey-green: close at the shoulders
# and the waist, then falling in toothed blades that part before her and sweep away to one side; her sleeves end in the
# same leaves. White leaflets lie on her breast, and frost. She stands on a crag of pale limestone, which bears no bone but
# the root.
#
# In the spirits' frame of valvoara.py.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, srgb, smoothstep, unit, spline, outward, sibling, args

v_ = sibling("valvoara")
u_, m, ramp, mix, flat = v_.u_, v_.m, v_.ramp, v_.mix, v_.flat
TOWARD, RIGHT, UP = v_.TOWARD, v_.RIGHT, v_.UP
Bunch = sibling("cerbel").Bunch

FELT, FELTLT, FELTDK, INK, LIP = "#F2D860", "#F9EA95", "#D9B23C", "#2E241E", "#7A4A20"
WHITE, CREAM, SHADE = "#EAE9DF", "#D3D3C6", "#AFB2A6"
DOWN, DOWNLT, DOWNDK = "#8FA798", "#B3C5B5", "#5F7A6C"
ROCK, ROCKLT, ROCKDK, FROST = "#B4AFA2", "#C8C3B6", "#8F8A7F", "#DDF0FA"
AT = v_.Place(480, 940, 0.00144, 0.0)


def felt(dark=0.0):
    def f(a, b):
        C = mix(flat(DOWN, len(a)), DOWNLT, smoothstep(0.5, 1.0, np.sin(np.abs(b) * 9 + a * 5)) * 0.55); C = mix(C, DOWNDK, np.maximum(smoothstep(0.12, 0.02, np.abs(b)) * 0.75, smoothstep(0.78, 1.0, np.abs(b)) * 0.45)); C = mix(C, DOWNDK, smoothstep(0.3, 0.0, a) * 0.3 + dark); return mix(C, DOWNLT, smoothstep(0.75, 1.0, a) * 0.3)
    return f


def toothed(n, deep):
    """The edge of a downy leaf: soft teeth that point along it."""
    return lambda A, B: np.where(np.abs(B) > 0.95, 1 + deep * (0.5 - ((A * n + (B > 0) * 0.4) % 1.0)) * smoothstep(0.1, 0.35, A), 1.0)


def blade(k, at, name, pts, w, bone="body", share=None, face=None, dark=0.0, na=19, cup=-0.22, points=None, teeth=6):
    v_.petal(k, at, name, pts, TOWARD + UP * 0.25 if face is None else face, w, felt(dark), bone, share=share, points=points, prof=((0, 0.45), (0.25, 0.8), (0.55, 1.0), (0.78, 0.82), (0.93, 0.42), (1, 0.05)), cup=cup, edge=toothed(teeth, 0.24), na=na, nb=9, thick=9, lining=DOWNDK, step=(2, 4), surface="fur", under=0.45)


# ---- the flower that is her head ------------------------------------------------------------------------------------------------------
BALL = tuple((0.46 * math.sin(a), 0.46 * math.cos(a) + 0.001, 0.455 * math.cos(a) + 0.001, 0.4 * math.cos(a) + 0.001) for a in np.radians(np.linspace(80, -80, 13)))
PETALS = (((24, 164), 41, 0), ((182, 58), 40, 0), ((132, -120), 41, 0), ((-111, -120), 38, 0), ((-150, 64), 40, 0), ((116, 118), 27, 1), ((164, -46), 31, 1), ((-134, -44), 28, 1), ((-74, 124), 27, 1), ((-13, -150), 32, 1), ((54, 82), 15, -1), ((-44, 82), 14, -1), ((106, -18), 15, -1), ((-90, -20), 15, -1), ((-4, -98), 15, -1))


def add_head(k, H, at):
    f = H.way(0, -1, 0); r_, u = H.way(1, 0, 0), H.way(0, 0, 1); q = at.U
    white = lambda a, b: mix(mix(flat(WHITE, len(a)), SHADE, smoothstep(0.45, 0.0, a) * 0.55), CREAM, np.maximum(smoothstep(0.13, 0.03, np.abs(b)) * smoothstep(0.85, 0.5, a), smoothstep(0.8, 1.0, np.abs(b)) * 0.6))
    for i, ((x, y), w, back) in enumerate(PETALS):
        L = math.hypot(x, y); d = r_ * (x / L) + u * (y / L); o = H.o - f * (6 + 16 * back) * q; P = [o + d * L * t * q + f * z * q for t, z in ((0.2, 0), (0.5, 9), (0.78, 8), (1.0, -8 - 6 * (back == 0)))]
        v_.petal(k, at, f"petal{i}", None, f, w, white, "head", points=P, prof=((0, 0.5), (0.25, 0.8), (0.48, 1.0), (0.7, 0.8), (0.88, 0.36), (1, 0.04)), cup=0.24, na=14, nb=9, thick=11, lining=CREAM, step=(3, 4), surface="cloth", under=0.5)
    V, F = ell((0, 0, 0), (1, 1, 1), sub=3); m.tint(k, "calyx", outward((H.o - f * 34 * q + (r_ * V[:, :1] + u * V[:, 2:]) * 58 * q - f * V[:, 1:2] * 30 * q, F)), flat(DOWN, len(V)), "head", surface="fur")          # green behind, where the stalk comes in
    for i in range(7):
        a = 2 * math.pi * i / 7 + 0.2; d = r_ * math.cos(a) + u * math.sin(a); o = H.o - f * 34 * q; blade(k, at, f"sepal{i}", None, 22, bone="head", points=[o + d * x * q - f * z * q for x, z in ((14, 28), (52, 22), (88, 4), (116, -2))], face=-f, na=11, teeth=3)
    B = Bunch(); rs = np.random.RandomState(2)                                                                  # the felt stands out in tufts all round her face
    for i in range(46):
        a = 2 * math.pi * i / 46; d = r_ * math.cos(a) + u * math.sin(a); g = rs.uniform(6, 9); B.add(ell(H.o + d * 60 * q + f * rs.uniform(4, 16) * q, (g * q,) * 3, sub=1), (FELT, FELTLT, FELTDK)[i % 3])
    B.put(k, "tufts", "head", surface="fur")
    # the arch of small flowers behind her
    S = [(376, 306, -26), (354, 272, -36), (343, 222, -42), (355, 178, -44), (383, 139, -44), (434, 111, -44), (495, 93, -44), (557, 111, -44), (606, 138, -44), (636, 178, -44), (649, 220, -42), (638, 272, -36), (616, 308, -26)]
    P = spline(at.line(S), per=6); u_.cord_of(k, "arch", P, np.full(4, 6.0) * q, DOWN, "head", surface="leaf", seg=8, ends=0.7); W, G = Bunch(), Bunch(); n = unit(*(f + UP * 0.1))
    for i, c in enumerate(S[1:-1]):
        c = np.array(at(*c)) + n * 5 * q; r = (27 if i in (0, 1, 9, 10) else 31) * q; r2 = unit(*np.cross(n, UP)); u2 = np.cross(r2, n)
        for j in range(7):                                                                                      # a star of felted points
            a = 2 * math.pi * j / 7 + i; d = r2 * math.cos(a) + u2 * math.sin(a); W.leaf(c + d * r * 0.12, d + n * 0.12, r * (0.9 if j % 2 else 1.02), r * 0.72, WHITE, CREAM, face=n, n=6, thick=0.005, fat=0.75, fold=0.12)
        V, F = ell((0, 0, 0), (r * 0.36,) * 3, sub=2); G.add((V + c + n * 5 * q, F), mix(flat(FELT, len(V)), FELTDK, smoothstep(0, -1, V @ n / (r * 0.36)) * 0.6))
    W.put(k, "archflowers", "head", surface="cloth"); G.put(k, "archhearts", "head", surface="fur"); L = Bunch()
    for i in range(0, len(P) - 6, 5):
        t = unit(*(P[i + 3] - P[i])); L.leaf(P[i], t * 0.6 + np.cross(t, n) * (0.8 if i % 2 else -0.8), 22 * q, 10 * q, DOWNLT, DOWN, face=n, n=5)
    L.put(k, "archleaves", "head")


# ---- gown, sleeves, crag -----------------------------------------------------------------------------------------------------------------
def add_gown(k, at):
    D = v_.Drape(at, [(500, 428, 528, 0, 40, 38), (560, 410, 560, 0, 62, 60), (640, 392, 600, 2, 88, 88), (720, 380, 640, 4, 104, 110), (800, 372, 690, 6, 112, 124)])
    D.cloth((8, 318), 496, u_.around([(8, 610), (40, 700), (90, 740), (140, 730), (180, 720), (230, 710), (290, 690), (318, 640)]), relief=lambda T, Y: (7 * smoothstep(520, 640, Y) * np.sin(np.radians(T * 13)), smoothstep(0, -1, np.sin(np.radians(T * 13))) * smoothstep(520, 600, Y)), tone=lambda T, Y, s: mix(flat("#7C9486", len(T)), DOWNDK, s * 0.7), nu=110, nv=16).lay(k, "slip", thick=6, lining="#50685C", step=(3, 5), surface="fur")
    def fall(name, th, Y, w, dark=0.0, **kw):
        """A long leaf down her gown: angles and heights along it."""
        P = [D.put(t, min(y, 800), o) + (0 if y <= 800 else 1) * UP * (800 - y) * at.U for t, y, o in zip(th, Y, np.interp(np.linspace(0, 1, len(Y)), [0, 0.3, 0.8, 1], [3, 9, 14, 20]) + kw.pop("out", 0))]; A = np.radians(np.interp(np.linspace(0, 1, kw.get("na", 19)), np.linspace(0, 1, len(th)), th)); f = np.sin(A)[:, None] * RIGHT + np.cos(A)[:, None] * TOWARD + UP * 0.25
        blade(k, at, name, None, w, points=P, face=f, dark=dark, **kw)
    # those behind first, then those before her
    for i, (th, Y, w) in enumerate((([90, 96, 98, 96], [510, 600, 700, 800], 42), ([120, 124, 122, 116], [510, 600, 700, 795], 44), ([150, 154, 152, 146], [510, 600, 700, 800], 46), ([182, 184, 180, 174], [510, 600, 700, 790], 46), ([214, 214, 210, 206], [510, 600, 700, 796], 46), ([246, 244, 242, 240], [510, 600, 690, 770], 42), ([276, 272, 270, 270], [510, 590, 680, 760], 38))):
        fall(f"back{i}", th, Y, w, dark=0.08)
    for i, (th, Y, w, o) in enumerate((([-58, -64, -66, -64], [512, 590, 690, 790], 34, 0), ([-30, -44, -54, -56], [510, 580, 640, 720], 28, 6), ([72, 70, 72, 78], [512, 600, 700, 790], 42, 0), ([48, 48, 52, 60], [510, 600, 700, 792], 44, 6), ([-24, -14, 4, 24], [508, 600, 700, 812], 40, 8), ([14, 16, 24, 34], [508, 560, 620, 676], 30, 16), ([40, 48, 54, 60], [512, 550, 600, 646], 26, 16), ([-50, -60, -70, -76], [510, 545, 590, 640], 24, 12))):
        fall(f"front{i}", th, Y, w, out=o)
    # and the train that sweeps away to the side
    for i, (L, w) in enumerate((([(540, 560, 20), (590, 660, 34), (640, 730, 30), (705, 758, 20), (768, 740, 12)], 34), ([(530, 600, 40), (570, 700, 62), (620, 762, 60), (680, 790, 48), (728, 782, 36)], 38), ([(548, 560, -30), (600, 640, -40), (650, 700, -40), (704, 716, -34)], 30), ([(540, 580, -60), (600, 690, -86), (660, 750, -90), (730, 772, -80)], 36), ([(550, 590, 0), (596, 640, 6), (650, 684, 6)], 26))):
        blade(k, at, f"train{i}", L, w, na=21, face=TOWARD * (1 if i != 3 else -1) + UP * 0.9, teeth=7)


def add_sleeves(k, at):
    U = at.U
    for b, L, W, EN, h, fw in (("armL", [(446, 418, 0), (426, 452, 8), (404, 498, 18), (384, 540, 28)], (25, 27, 28, 26), (([(400, 500, 26), (356, 552, 40), (306, 588, 48), (260, 622, 50)], 32), ([(394, 512, 34), (358, 580, 52), (330, 640, 60), (318, 696, 60)], 30), ([(404, 520, 26), (380, 570, 36), (366, 610, 38), (350, 654, 38)], 22), ([(392, 500, 4), (350, 560, 4), (316, 610, 6), (288, 650, 8)], 28)), [(396, 516, 26), (374, 556, 40), (354, 590, 54)], -RIGHT * 0.45 - UP * 0.85 + TOWARD * 0.35),
                               ("armR", [(520, 418, 0), (546, 452, 8), (572, 498, 16), (596, 540, 24)], (25, 27, 28, 26), (([(582, 496, 24), (630, 536, 36), (692, 566, 42), (762, 614, 42)], 33), ([(588, 510, 32), (640, 570, 50), (696, 630, 56), (748, 700, 54)], 33), ([(580, 520, 26), (606, 566, 38), (640, 606, 42), (664, 654, 42)], 22), ([(572, 510, 20), (590, 556, 28), (604, 586, 30), (612, 612, 30)], 17), ([(586, 500, 2), (640, 560, 0), (690, 600, 0), (726, 660, 2)], 28)), [(580, 512, 24), (604, 552, 40), (626, 584, 54)], RIGHT * 0.5 - UP * 0.82 + TOWARD * 0.35)):
        tone = lambda t, g, a: mix(mix(flat(DOWN, len(t)), DOWNLT, smoothstep(0.4, 1, np.sin(a * 3 + 4 * t)) * 0.4), DOWNDK, smoothstep(0.2, 0.9, g) * 0.6)
        v_.stream(k, at, f"sleeve{b}", L, W, [q * 0.92 for q in W], tone, b, flutes=7, amp=0.12, twist=0.4, n=18, seg=26, surface="fur", full=0.6)
        for i, (P, w) in enumerate(EN):
            blade(k, at, f"cuff{b}{i}", P, w, bone=b, na=15, teeth=5, cup=-0.25)
        v_.arm(k, at, f"armskin{b}", h, (12, 11, 9), "#A9BBAA", b, fw=fw, side=TOWARD * 0.8 + UP * 0.2, size=74, curls=((-4, 12, 10), (0, 10, 8), (4, 14, 10), (10, 18, 12)), thumb=(0.5, 0.4), splay=0.12, fat=0.95)


def add_breast(k, tree, at):
    B, R = Bunch(), Bunch(); U = at.U
    for i, (px, py, dx, dy, L) in enumerate(((452, 478, -22, 44, 44), (482, 478, 22, 42, 46), (452, 508, -20, 34, 36), (482, 508, 18, 32, 36), (418, 440, -18, 8, 30), (555, 432, 16, 22, 30), (556, 428, 34, 14, 36), (510, 540, -4, 28, 30), (524, 548, 18, 20, 30))):
        for bk in (False, True)[:1 if i > 3 else 2]:
            p = u_.cast(tree, at(px, py, -300 if bk else 300), TOWARD if bk else -TOWARD)
            if p is not None:
                d = RIGHT * dx + UP * (dy if i < 7 else -dy); B.leaf(p + (-TOWARD if bk else TOWARD) * 3 * U, d, L * U, 15 * U, WHITE, CREAM, face=(-TOWARD if bk else TOWARD) + UP * 0.1, n=6, curl=0.1)
    B.put(k, "leaflets", "body", surface="cloth")
    for i, (px, py, r) in enumerate(((432, 420, 7), (498, 416, 7), (514, 407, 6), (540, 414, 6), (418, 462, 7), (398, 466, 7), (420, 520, 7), (508, 516, 7), (572, 468, 9), (600, 476, 9), (470, 452, 5), (490, 556, 6))):
        p = u_.cast(tree, at(px, py, 300), -TOWARD)
        if p is not None:
            b = "armL" if px < 425 and py > 440 and py < 500 else "armR" if px > 550 else "body"; V, F = ell((0, 0, 0), (r * U, r * U, 2.6 * U), sub=2); X = np.stack([RIGHT, UP, TOWARD], 1); k.add(f"frost{i}", outward((V @ X.T + p + TOWARD * 1.5 * U, F)), FROST, b, fuse=False, surface="shell")


def add_crag(k, at):
    def crag(name, pts, colour, seed):
        rs = np.random.RandomState(seed); V = []
        for x, y, t, w, d in pts:
            for i in range(7):
                a = 2 * math.pi * (i + rs.uniform(-0.25, 0.25)) / 7; g = rs.uniform(0.74, 1.12); V.append(at(x + w * g * math.sin(a), y + rs.uniform(-24, 24) * (y < 930), t + d * g * math.cos(a)))
        V = np.array(V); V[:, 2] = np.maximum(V[:, 2], 0.0); k.add(name, hull(V, merge=9.0), colour, "root", fuse=False, surface="skin")
    crag("crag0", ((478, 612, -4, 44, 36), (478, 700, 0, 88, 70), (500, 790, 0, 122, 96), (520, 938, 0, 146, 122)), ROCK, 1); crag("crag1", ((610, 756, -4, 48, 44), (636, 820, -2, 92, 82), (644, 938, 0, 118, 104)), ROCKLT, 2)
    crag("crag2", ((436, 716, 28, 30, 34), (424, 790, 44, 52, 50), (416, 870, 52, 60, 58), (428, 938, 50, 50, 56)), ROCKLT, 3); crag("crag7", ((402, 850, 74, 24, 22), (404, 900, 80, 42, 34), (410, 938, 80, 38, 34)), ROCK, 11); crag("crag3", ((500, 744, 62, 26, 26), (520, 800, 84, 56, 42), (548, 880, 96, 62, 46), (540, 938, 92, 54, 44)), ROCK, 4); crag("crag4", ((560, 740, -66, 60, 40), (560, 838, -78, 96, 58), (560, 938, -80, 116, 66)), ROCKDK, 5); crag("crag5", ((440, 760, -56, 46, 40), (430, 940, -66, 66, 60)), ROCK, 6)
    crag("stone0", ((644, 892, 116, 26, 22), (648, 938, 118, 42, 34)), ROCKLT, 7); crag("stone1", ((540, 918, 150, 18, 14), (541, 940, 150, 28, 22)), ROCK, 8); crag("stone2", ((470, 900, -140, 30, 24), (470, 940, -142, 44, 32)), ROCKLT, 9)


EYE, EYEN, EYEH = (0.235, -0.4, -0.02), (0.45, -1, 0.0), (0.118, 0.125)
SOFT = v_.soft([(-0.98, 0.0), (-0.66, 0.66), (0.0, 0.94), (0.62, 0.78), (1.22, 0.5), (0.98, -0.1), (0.6, -0.76), (0.0, -0.98), (-0.68, -0.68)])


def coltarina(src, out):
    k = Kit(src, coat="fur"); at = AT; H = m.Head(at(473, 292, 26), 2, -20, 136 * at.U); v_.visage(k, H, FELT, rows=BALL, nose=0, surface="fur")
    v_.body(k, at, "trunk", ((474, 330, -4, 20, 18, 20), (477, 380, -6, 22, 20, 22), (480, 398, -4, 42, 28, 28), (483, 416, 0, 58, 38, 36), (482, 446, 0, 51, 42, 36), (479, 482, 0, 43, 36, 34), (477, 512, 0, 45, 38, 38), (480, 550, 0, 62, 52, 52), (484, 590, 0, 74, 64, 64)), DOWN, surface="fur", per=7)
    tree = m.tree_of(k._fuse(0.0068, 3)); v_.smile(k, H, tree, "mouth", [(-0.09, -0.185), (-0.03, -0.215), (0.035, -0.215), (0.095, -0.18)], 0.0155, LIP)
    add_head(k, H, at); add_gown(k, at); add_sleeves(k, at); add_breast(k, m.tree_of(m.join([(q["V"], q["F"]) for q in k.parts if q["name"] in ("sleevearmL", "sleevearmR", "trunk")])), at); add_crag(k, at)
    def skin(P, C):
        q = (P - H.o) @ H.M / H.s; f = (np.linalg.norm(q, axis=1) < 0.52) * 1.0; px, py, _ = at.back(P); C = mix(flat(DOWN, len(P)), DOWNLT, smoothstep(0.3, 1.0, np.sin(px * 0.13 + 1.5 * np.sin(py * 0.05))) * 0.5); C = mix(C, DOWNDK, smoothstep(0.5, 1.0, np.sin(px * 0.13 + 2.6 + 1.5 * np.sin(py * 0.05))) * 0.4)
        F = mix(flat(FELT, len(P)), FELTLT, smoothstep(-0.05, 0.4, q[:, 2] + 0.08 * np.sin(q[:, 0] * 40) * np.sin(q[:, 2] * 37))); F = mix(F, FELTDK, smoothstep(-0.18, -0.44, q[:, 2]) * 0.6); return np.where(f[:, None] > 0, F, C)
    u_.build(k, skin, voxel=0.0066, smooth=3, band=0.008, wband=0.03)
    look = v_.gaze([(0, "#5A4438"), (0.5, "#33261F"), (1, "#1E1613")], white="#33261F", lash=INK, pupil=None, size=(1.1, 1.1), glint=0.24, outline=SOFT, lid=0.12)
    H.eyes(k, EYE, EYEN, np.array(EYEH) * H.s, look, srgb(FELT), srgb(INK), line=0.16, lift=0.0036, rings=20, segs=60, outline=SOFT)
    k.export(out)


if __name__ == "__main__":
    coltarina(*args())
