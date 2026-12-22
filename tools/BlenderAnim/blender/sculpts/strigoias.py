# Strigoias, a restless spirit (Carpathia No. 10174), sculpted from nothing on the skeleton and clips of the game's own export
# of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/strigoias.py -- <the export's Strigoias.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10174-Strigoias.jpg) and its brief (CP-dex-4, "174. Strigoias: a
# restless spirit"): a sheet with nobody in it but a dark face. The coarse linen is drawn up over the head for a hood, its edge a
# soft roll round the opening, one side crossed over the other at the throat; two round lit eyes glower out of the dark over a
# crooked, jagged grin. A rope is tied round it, knotted in front, a sprig of garlic flowers stuck through the knot; below
# the rope the sheet opens in long folds to a torn hem, longer on one side, its grey inside showing through the rents. It floats.
#
# The sheet is laid out with ursivia.py's Drape on the picture's own places; the lit eyes are bradonor.py's, the flowers
# cerbel.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, cord, srgb, smoothstep, unit, spread, outward, sibling, args

u = sibling("ursivia"); b = sibling("bradonor"); Bunch = sibling("cerbel").Bunch; v = sibling("vantulet")
m, mix, ramp = v.m, v.mix, v.ramp; NEAR, RIGHT, UP = v.NEAR, v.RIGHT, np.array((0, 0, 1.0))

LINEN, LINENLT, LINENSH, FOLD, SOIL, LINING = "#CBC3AF", "#E2DCCB", "#A79D8B", "#837866", "#A89A84", "#6F6660"
SKIN, SKINLT, INK = "#4C4C47", "#777B66", "#121110"
EYE, EYEGLOW, HEART = "#EEF38A", "#B9CC3C", "#FBFDD6"
ROPE, ROPELT, STEM, STEMDK = "#A8966C", "#C6B78E", "#5E8A3C", "#44692E"

at = u.Place(500, 862, 0.000834, 0.072)
BODY = u.Drape(at, [(138, 486, 488, -6, 1, 1), (142, 462, 512, -6, 24, 28), (152, 432, 543, -6, 54, 62), (172, 402, 572, -4, 84, 92), (210, 366, 604, 0, 118, 128), (270, 332, 634, 0, 146, 156), (340, 316, 656, 0, 160, 172), (410, 306, 694, 0, 166, 186), (450, 311, 702, 0, 162, 184), (482, 326, 684, 0, 148, 164), (512, 338, 674, 0, 138, 150)])
SKIRT = u.Drape(at, [(500, 336, 676, 0, 140, 152), (530, 330, 690, 0, 146, 160), (600, 314, 712, 0, 160, 178), (680, 318, 736, 0, 170, 196), (760, 330, 772, 0, 178, 214), (820, 338, 812, 0, 182, 230), (870, 344, 838, 0, 184, 240)])


def held(P):
    """The hood goes with the head, the rest with the body."""
    g = smoothstep(500, 400, at.back(P)[1]); return {"head": g, "body": 1 - g}


def linen(light=0.0, dirt=(700, 860)):
    """The sheet's colours: pale where it rolls out, grey in its creases, soiled toward the hem."""
    def tone(T, Y, s):
        C = np.tile(srgb(LINEN), (len(T), 1)); C = mix(C, LINENLT, smoothstep(0.12, 0.0, s) * (0.45 + 0.4 * np.cos(np.radians(T - 30))) * 0.8); C = mix(C, LINENSH, smoothstep(0.15, 0.5, s) * 0.85); C = mix(C, FOLD, smoothstep(0.6, 0.98, s) * 0.85)
        return mix(C, SOIL, smoothstep(dirt[0], dirt[1], Y + 14 * np.sin(np.radians(T * 7))) * 0.6)
    return tone


def add_sheet(k):
    # the hood: from one edge of the opening round behind to the other; the edges meet over the brow and cross at the throat
    a = [(138, -27), (222, -27), (232, -10), (252, 5), (290, 16), (335, 20), (375, 17), (410, 4), (436, -13), (460, -32), (512, -52)]; e = [(138, 333), (222, 333), (232, 316), (252, 301), (290, 285), (340, 280), (385, 284), (415, 298), (440, 316), (462, 334), (512, 352)]
    A, E = u.fn(a), u.fn(e); amp = [(138, 0), (240, 0), (330, 7), (430, 15), (512, 11)]
    L = [[(138, 24), (240, 34), (340, 46), (420, 62), (512, 84)], [(138, 70), (300, 84), (400, 96), (512, 126)], [(138, 128), (300, 136), (420, 150), (512, 158)], [(138, 176), (300, 186), (430, 190), (512, 206)], [(138, 226), (330, 236), (512, 240)], [(138, 262), (340, 268), (512, 284)], [(138, 300), (440, 330), (512, 330)]]
    hang = u.pleats(L, amp, ref=30, low=0.9)
    cross = u.swags([[(-60, 380), (20, 392), (60, 330), (110, 280), (360, 280)], [(-60, 430), (0, 440), (40, 416), (80, 372), (120, 330), (360, 330)], [(-60, 466), (-20, 474), (20, 462), (60, 438), (110, 410), (360, 400)], [(-60, 500), (0, 506), (60, 492), (110, 470), (360, 470)]], 15, ref=52)
    def relief(T, Y):
        o, s = hang(T, Y); c, d = cross(T, Y); q = smoothstep(120, 70, T) * smoothstep(330, 400, Y); r = np.minimum(np.abs(T - A(Y)), np.abs(E(Y) - T)); open_ = smoothstep(226, 246, Y) * smoothstep(468, 440, Y)
        roll = np.sqrt(np.clip(1 - ((r - 5) / 6) ** 2, 0, 1)) * open_; o = o * (1 - q) + c * q; return o + 9 * roll + 5 * smoothstep(440, 470, Y) * smoothstep(40, 0, T - A(Y)), np.maximum(s * (1 - q) + d * q, 0.55 * smoothstep(3, 0, np.abs(r - 13)) * open_) * (1 - 0.8 * roll)
    BODY.cloth((a, e), 138, 512, relief=relief, tone=linen(), nu=150, nv=64).lay(k, "hood", share=held, thick=8, lining=FOLD, step=(3, 3))
    # below the rope: long folds, and a hem torn into points
    rs = np.random.RandomState(174); n = 13; f = (np.arange(n) * 360 / n + rs.uniform(-8, 8, n)); f = np.r_[f, f[0] + 360]
    folds = u.pleats([[(500, x), (700, x + 3), (870, x + 6)] for x in np.r_[f - 360, f[1:]]], [(500, 4), (560, 10), (700, 17), (870, 24)], ref=22, low=0.8)
    def torn(seed, base, deep, step):
        q = np.random.RandomState(seed); T, Y, x, up = [], [], 0.0, 0
        while x < 360 - step * 0.5: T.append(x); Y.append(base(x) + (q.uniform(0.0, 1.0) ** 0.7 * deep * 1.15 if up else -q.uniform(0.0, 1.0) ** 0.8 * deep * 1.2)); x += step * q.uniform(0.3, 1.9); up ^= 1
        T, Y = np.array(T), np.array(Y); return lambda t: np.interp(np.asarray(t, float) % 360, np.r_[T, 360 + T[0]], np.r_[Y, Y[0]])
    base = lambda x: 762 + 26 * math.cos(math.radians(x - 85)) - 34 * math.exp(-(((x + 5 + 180) % 360 - 180) / 14) ** 2) - 22 * math.exp(-((x - 316) / 9) ** 2)
    SKIRT.cloth((0, 360), 500, torn(5, base, 44, 9.0), relief=folds, tone=linen(), nu=226, nv=30, closed=True).lay(k, "skirt", "body", thick=5, lining=LINING, step=(2, 5))
    inner = torn(9, lambda x: 798 + 34 * math.cos(math.radians(x - 85)), 46, 10.5)
    SKIRT.cloth((0, 360), 600, inner, relief=lambda T, Y: (folds(T, Y)[0] * 0.8 - 16, folds(T, Y)[1]), tone=lambda T, Y, s: mix(np.tile(srgb("#7D736B"), (len(T), 1)), "#5A524E", smoothstep(0.1, 0.8, s)), nu=150, nv=14, closed=True).lay(k, "inside", "body", thick=4, lining="#5A524E", step=(2, 4))


def add_face(k):
    k.add("face", ell(at(446, 344, 26), (0.0935, 0.0925, 0.1), sub=5), SKIN, "head", surface="skin")
    def skin(P, C):
        x, y, t = at.back(P); C = np.tile(srgb(SKIN), (len(P), 1)); g = np.minimum(np.hypot(x - 369, (y - 344)), np.hypot(x - 463, (y - 340))); C = mix(C, SKINLT, smoothstep(62, 24, g) * 0.9)
        return mix(C, "#2C2A2A", smoothstep(82, 118, np.hypot(x - 430, (y - 345))) * 0.9)
    m.build(k, skin, voxel=0.0066, smooth=1, name="face"); P, F, _ = k.surfaces["face"]; T = BVHTree.FromPolygons(P.tolist(), F)
    def on(x, y, up): h = T.ray_cast(Vector(at(x, y, 400)), Vector(-NEAR)); return np.array(h[0]) + NEAR * up
    S = [tube([on(x, y, 0.0012) for x, y in ((362, 384), (370, 392), (382, 390), (389, 401), (400, 398), (408, 402), (420, 399), (430, 403), (437, 389), (446, 398), (454, 386), (464, 392), (474, 376), (486, 370), (494, 361))], [0.0016] + [0.0034] * 13 + [0.0016], seg=6, per=1)]
    S += [tube([on(x, y, 0.0022) for x, y in L], r, seg=7, per=4) for L, r in (([(396, 330), (380, 322), (362, 314), (344, 306)], [0.0036, 0.0062, 0.0056, 0.002]), ([(420, 334), (440, 324), (466, 311), (490, 300)], [0.0036, 0.0066, 0.006, 0.002]), ([(400, 308), (396, 322), (399, 332)], [0.0012, 0.0028, 0.0012]), ([(410, 306), (414, 322), (412, 333)], [0.0012, 0.0028, 0.0012]))]
    V, G = m.join([outward(s) for s in S]); m.tint(k, "grin", (V, G), np.tile(srgb(INK), (len(V), 1)), "head", surface="skin")


def add_rope(k):
    y = u.around([(0, 527), (90, 497), (180, 500), (270, 520)], 360); th = np.linspace(-38, 322, 40, endpoint=False); W = [BODY.put(t, float(y(t)), 15) for t in np.r_[th, th[0] + 360]]; S, C = [], []
    def lay(strands):
        for i, s in enumerate(strands): s = outward(s); S.append(s); C.append(np.tile(srgb((ROPE, ROPELT)[i % 2]), (len(s[0]), 1)))
    lay(cord(W, 0.0085, strands=2, turns=34, seg=6, per=1)); kn = BODY.put(BODY.angle(408, 538), 530, 20)
    for a, r in ((0.3, 0.0165), (1.5, 0.0155), (2.5, 0.0145)):
        o = RIGHT * math.cos(a) + UP * math.sin(a); q = np.cross(o, NEAR); lay([tube([kn + o * r * 0.95 * math.cos(t) + (NEAR * 0.8 + q * 0.35) * r * math.sin(t) for t in np.linspace(0, 2 * math.pi, 9)], [0.0075] * 9, seg=7, per=2)])
    fall = [kn - UP * 0.006, at(398, 566, 178), at(394, 606, 186), at(406, 640, 190), at(414, 662, 192)]; lay(cord(fall, 0.0075, strands=2, turns=8, seg=6, per=3))
    for dx in (-9, -3, 3, 9): lay([tube([at(414, 660, 192), at(414 + dx * 0.7, 674, 193), at(413 + dx * 1.3, 690, 192)], [0.004, 0.0036, 0.001], seg=5, per=2)])
    p = BODY.put(82, 492, 16)
    for dx, dy in ((26, -12), (34, 4), (24, 15)): lay([tube([p, p + RIGHT * dx * 0.5 * at.U - UP * dy * 0.3 * at.U, p + RIGHT * dx * at.U - UP * dy * at.U], [0.005, 0.0042, 0.001], seg=5, per=2)])
    m.tint(k, "rope", m.join(S), np.vstack(C), "body", surface="cloth")


def add_garlic(k):
    """A sprig of garlic in flower through the knot: three round heads of small stars on bent stalks, a few blades."""
    B = Bunch(); c = (408, 536, 200)
    for x, y, t, r, sd in ((254, 446, 215, 38, 1), (292, 502, 222, 27, 2), (332, 448, 206, 25, 3)):
        h = at(x, y, t); q = at(*c); mid = (h + q) / 2 + NEAR * 0.012 - UP * 0.004; tail = at(446 + 9 * sd, 618 - 14 * sd, 204); B.stalk([tail, at(428 + 4 * sd, 575, 206), q + NEAR * 0.003 * sd, mid, h], 0.0042, STEM, seg=6, per=3)
        rs = np.random.RandomState(sd); D = [d for d in spread(17 if r > 30 else 12, sd * 0.7) if d @ unit(*(h - q)) > -0.45]
        for i, d in enumerate(D):
            p = h + d * r * at.U * rs.uniform(0.85, 1.05); B.stalk([h, p], 0.0016, STEM, seg=4, per=1); n = unit(*(d + NEAR * 0.55)); B.flower(p, n, 0.0122, None, ("#EFE4DE", "#E9CFCB", "#F1E8E2")[i % 3], ("#D9A7A8", "#CF8F98", "#DDB2AE")[i % 3], "#C9B45C", cup=0.2, wide=0.8, turn=i)
    for q, d, L in (((372, 500, 205), (-0.1, 0.9), 62), ((352, 512, 212), (-0.75, -0.22), 60), ((392, 508, 210), (-0.35, 0.75), 44)): B.leaf(at(*q), RIGHT * d[0] + UP * d[1], L * at.U, 0.0135, STEM, STEMDK, face=NEAR, curl=0.1)
    B.put(k, "garlic", "body")


def strigoias(src, out):
    k = Kit(src, coat="cloth")
    add_face(k); add_sheet(k); add_rope(k); add_garlic(k); m.build(k, voxel=0.006)
    dot = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)]; dot = [(x, min(y_, 0.62 + 0.42 * x)) for x, y_ in dot]
    b.lights(k, [(1, at(463, 340, 130), unit(*(NEAR + RIGHT * 0.12))), (-1, at(369, 345, 130), unit(*(NEAR - RIGHT * 0.5)))], (0.0205, 0.0215), dot, EYE, EYEGLOW, SKIN, "#C6D06A", cut=(0.25, 0.55), deep=0.006, core=HEART, surface="face")
    k.export(out)


if __name__ == "__main__":
    strigoias(*args())
