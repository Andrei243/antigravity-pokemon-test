# Skuntank sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/skuntank.py -- <the export's Skuntank.glb> <out.glb>
# From its 3D picture, a side view whose pixels all of it is traced in: Stunky grown into a low, long bruiser under its own
# tail, which leaves the rump, rolls up and forward over the whole back, a little aslant so that both cameras see it from its side, and lies on the brow
# like the peak of a cap in one pale horn. A cream stripe runs along either flank where the two meet and round behind the
# haunch; blades of purple stand off the tail behind and over the shoulders. Under the peak a scowling eye in orange, two
# cream jowls about an orange nose, a fang; cream shanks on short bowed legs. The stumps and the blades are stunky.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, inside, smoothstep, unit, tri, spline, outward, args, sibling

st = sibling("stunky"); lx, lock, so, ex, cutout, crumbs, stump = st.lx, st.lock, st.so, st.ex, st.cutout, st.crumbs, st.stump
PURPLE, CREAM, ORANGE, WHITE, INK = "#653369", "#F0E0AC", "#F08A10", "#EEF0F2", "#17101A"

Q = 0.0024
FORE = {"R": (0.105, -0.155, 0), "L": (0.105, -0.06, 0)}
HIND = {"R": (0.112, 0.315, 0), "L": (0.112, 0.225, 0)}
H = np.array([0, -0.205, 0.305])


def S(X, Y, x=0.0):
    """A pixel of the picture at x aside of the middle."""
    y = ((X - 228) * Q - 0.375 * abs(x)) / 0.927 * 0.88; return np.array([x, y, (500 - Y) * Q - 0.05 * (y + 0.14)])


def pic(P):
    return (0.375 * np.abs(P[:, 0]) + P[:, 1] / 0.88 * 0.927) / Q + 228, 500 - (P[:, 2] + 0.05 * (P[:, 1] + 0.14)) / Q


STRIPE = [(170, 352), (178, 322), (210, 296), (260, 278), (310, 271), (337, 273), (307, 260), (330, 256), (364, 274), (396, 299), (381, 274), (412, 302), (431, 340), (434, 366), (446, 348), (438, 380), (420, 408), (400, 415), (402, 380), (398, 350), (380, 326), (350, 321),
          (363, 313), (320, 306), (346, 300), (312, 297), (262, 309), (222, 330), (192, 352)]
PEAK = [(-60, 470), (-60, 200), (140, 287), (190, 277), (172, 291), (177, 299), (160, 306), (201, 303), (178, 326), (168, 352), (150, 400)]


def add_body(b):
    b.add("chest", ell((0, -0.075, 0.3), (0.138, 0.15, 0.14)), PURPLE, "body")
    b.add("middle", ell((0, 0.09, 0.325), (0.15, 0.19, 0.16)), PURPLE, "body")
    b.add("rump", ell((0, 0.225, 0.315), (0.15, 0.15, 0.155)), PURPLE, "body")
    stump(b, "fore", "leg{s}", FORE, lambda s: np.array((0.095, -0.085, 0.22)), lambda s: ((0.092, -0.08, 0.255), (0.07, 0.085, 0.115)), [0.07, 0.056, 0.047], PURPLE, claws=0.05)
    stump(b, "hind", "hind{s}", HIND, lambda s: np.array((0.1, 0.24 + (0.03 if s == "R" else 0), 0.23)), lambda s: ((0.098, 0.225, 0.265), (0.078, 0.105, 0.13)), [0.08, 0.058, 0.047], PURPLE, claws=0.05)
    th = lambda P, y0: np.arctan2(P[:, 1] - y0, np.abs(P[:, 0]) - 0.1) / (2 * math.pi)
    for s in ("R", "L"):
        for tag, A, z in (("fore", FORE, 0.128), ("hind", HIND, 0.14)):
            y0 = A[s][1] + 0.03
            b.paint(lambda P, y0=y0, z=z: inside(P[:, 2] - z - 0.02 * tri(th(P, y0) * 5), 0.0035), CREAM, on=[tag + s, tag + "foot" + s, tag + "mass" + s])
    b.paint(lambda P: inside(P[:, 2] - 0.205 - 0.022 * tri(P[:, 1] / 0.085), 0.0035) * inside(np.abs(P[:, 0]) - 0.135, 0.004), CREAM, on=["chest", "middle", "rump"])
    b.paint(lambda P: lx.poly_mask(*pic(P), STRIPE, edge=1.6), CREAM, on=["chest", "middle", "rump", "hindmass"])


SLANT = 0.5


def aside(P):
    """How far to the side the tail lies there: not at all where it leaves the rump, the whole slant once it has risen over it."""
    y, z = P[..., 1], P[..., 2]; return SLANT * y * (1 - (1 - smoothstep(0.24, 0.47, z)) * smoothstep(0.08, 0.3, y))


def slant(P):
    """The tail rolls over the back aslant, from the right of the rump to the left of the brow: seen along the spine it is a lump,
    and so it shows its side, the whole arch with its stripe and its blades, to both of the game's cameras."""
    P = np.array(P, float); P[..., 0] += aside(P); return P


def upright(P):
    P = np.array(P, float); P[:, 0] -= aside(P); return P


def add_tail(b):
    L = [(355, 392), (402, 378), (428, 340), (412, 298), (350, 268), (275, 268), (205, 290), (140, 317), (80, 335), (18, 333)]
    V, F = tube([S(*q) for q in L], np.array([22, 32, 40, 47, 48, 44, 39, 33, 21, 2]) * Q, seg=22, per=7); V[:, 0] *= 0.74; b.add("sweep", (slant(V), F), PURPLE, "tail")
    n = unit(1, -SLANT, 0)
    # the blades stand off its upper edge and lie the way it flows, long and drawn to fine points, a little to either side in turn
    B = [((424, 352), (466, 300), (482, 226), 21, -0.02), ((408, 312), (446, 236), (450, 142), 25, 0.02), ((388, 284), (408, 206), (384, 112), 25, -0.015), ((352, 268), (328, 194), (262, 132), 25, 0.02), ((312, 268), (254, 206), (170, 172), 24, -0.015), ((262, 276), (196, 240), (112, 234), 21, 0.02), ((215, 292), (161, 270), (94, 280), 17, -0.02)]
    for i, (p, m, q, w, x) in enumerate(B):
        P = slant([S(*p) + (x * 0.4, 0, 0), S(*m) + (x, 0, 0), S(m[0] * 0.45 + q[0] * 0.55, m[1] * 0.45 + q[1] * 0.55) + (x, 0, 0), S(*q) + (x, 0, 0)])
        lock(b, f"blade{i}", P, np.array([w * 1.1, w, w * 0.62, 1.4]) * Q, n, PURPLE, "tail", f=0.5)
    b.paint(lambda P: lx.poly_mask(*pic(upright(P)), STRIPE, edge=1.6), CREAM)
    b.paint(lambda P: lx.poly_mask(*pic(upright(P) * (0, 1, 1)), PEAK, edge=1.8), CREAM)
    b.k.weigh = sibling("ponyta").shared(lambda P: 1 - smoothstep(-0.12, 0.16, P[:, 1]), "tail", "body", 0.78)
    crumbs(b.k.build(voxel=0.008, smooth=3, name="tail", wband=0.06))


def add_head(b):
    b.look((0, -0.12, 0.31), yaw=-25, size=1.06)
    b.add("head", ell(H, (0.112, 0.115, 0.1)), PURPLE, "head")
    b.add("jowl", ell(H + (0.044, -0.105, -0.034), (0.056, 0.057, 0.058)), CREAM, "head", mirror=True)
    b.add("bridge", ell(H + (0, -0.1, 0.012), (0.036, 0.045, 0.05)), CREAM, "head")
    b.add("jaw", ell(H + (0, -0.075, -0.085), (0.068, 0.062, 0.03)), PURPLE, "head")
    lock(b, "ear", [H + (0.078, 0.02, 0.05), H + (0.1, 0.03, 0.1), H + (0.11, 0.036, 0.145)], [0.042, 0.027, 0.004], (0.35, 1, 0), PURPLE, "head", f=0.55, mirror=True)
    lock(b, "earin", [H + (0.09, 0.0, 0.055), H + (0.103, 0.006, 0.088), H + (0.107, 0.014, 0.12)], [0.019, 0.016, 0.002], (0.35, 1, 0), ORANGE, "head", f=0.5, fuse=False, mirror=True, seg=10, surface="skin")
    for i, (z, L) in enumerate(((0.012, 0.075), (-0.012, 0.085), (-0.038, 0.07))):
        p = H + (0.1, 0.0, z); d = unit(0.45, 1, -0.1 + 0.02 * i); lock(b, f"streak{i}", [p - d * 0.02, p + d * L * 0.5 + (0.006, 0, 0), p + d * L], [0.014, 0.0125, 0.002], (1, 0, 0), PURPLE, "head", f=0.6, fuse=False, mirror=True, seg=10)
    b.add("fang", lx.lick([H + (0.066, -0.1, -0.07), H + (0.07, -0.106, -0.052), H + (0.072, -0.108, -0.034)], [0.0095, 0.008, 0.001], (0, 1, 0), 0.8), WHITE, "head", fuse=False, mirror=True, surface="shell")
    b.ahead()


EYE = (H + (0.066, -0.088, 0.03), unit(0.66, -0.74, 0.12), (0.034, 0.03))


def add_face(b, tree):
    p, n, (w, h) = EYE
    for s in (1, -1):
        f = so.Face(tree, p, n, s); O = [(-1.3, -0.9), (-0.5, 0.3), (0.4, 1.0), (1.3, 1.5), (1.6, 0.5), (1.3, -0.7), (0.5, -1.35), (-0.5, -1.45), (-1.15, -1.3)]
        b.add(f"rim{s}", cutout(f.at, [(u * w, v * h) for u, v in spline([(*q, 0) for q in O], per=3, closed=True)[:, :2]], 0.004, 0.008, 0.014), ORANGE, "head", fuse=False, surface="skin")
    b.add("nose", tube([H + (0, -0.142, 0.038), H + (0, -0.168, 0.0), H + (0, -0.158, -0.04)], [0.013, 0.021, 0.006], seg=14), ORANGE, "head", fuse=False, surface="shell")


def add_eyes(b, tree):
    p, n, half = EYE
    ex.eyes_of(b, tree, p, n, half, [(-1.05, -0.72), (-0.4, 0.1), (0.35, 0.66), (1.0, 1.0), (1.1, 0.2), (0.85, -0.5), (0.35, -0.92), (-0.35, -1.0), (-0.85, -0.92)], [(None, WHITE, None), (so.oval(0.24, 0.4, (-0.22, -0.2)), INK, None)], INK, brow=(-0.08, 0.8), rim=1.07, line=0.28, fine=0.015, base=0.006)


def skuntank(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k)
    add_body(b); add_head(b)
    b.again(); tree = b.skin(0.0085); add_face(b, tree); b.ahead()
    b.build(voxel=0.0085, smooth=5, band=0.005, wband=0.055)
    add_tail(b)
    b.again(); add_eyes(b, tree); b.ahead()
    k.export(out)


if __name__ == "__main__":
    skuntank(*args())
