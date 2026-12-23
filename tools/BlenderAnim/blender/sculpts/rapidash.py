# Rapidash sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/rapidash.py -- <the export's Rapidash.glb> <out.glb>
# From its 3D picture: Ponyta grown into a horse of the gallop. A deep chest under a long arched neck, a longer, finer head
# with a strong horn standing on the brow between tall ears, a narrow red eye under a dark lid and the lips a little apart;
# and three great streams of fire that lie on the wind behind it: the mane in three torn banners off the crown and the
# nape, the tail in one that rises and falls away to a point, and a long tongue off every fetlock. The picture lifts a
# foreleg; here all four stand, in a stride. The fire, the legs and the coat are ponyta.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, smoothstep, unit, spline, outward, args, sibling

pn = sibling("ponyta"); lx, lock, so, ex, cutout, Flame = pn.lx, pn.lock, pn.so, pn.ex, pn.cutout, pn.Flame
COAT, INK, PINK = pn.COAT, pn.INK, "#EC5A70"
HORN, HORNDK = "#F1E9BC", "#D8CB86"

FORE = {"R": (0.086, -0.27), "L": (0.086, -0.15)}
HIND = {"R": (0.09, 0.3), "L": (0.09, 0.18)}
H = np.array([0, -0.345, 0.865])


def add_body(b):
    b.add("barrel", ell((0, 0.04, 0.475), (0.108, 0.235, 0.115)), COAT, "body")
    b.add("chest", ell((0, -0.165, 0.495), (0.107, 0.115, 0.15)), COAT, "body")
    b.add("croup", ell((0, 0.21, 0.49), (0.112, 0.125, 0.122)), COAT, "body")
    b.add("neck", tube([(0, -0.165, 0.53), (0, -0.215, 0.65), (0, -0.26, 0.76), (0, -0.3, 0.85)], [0.118, 0.09, 0.07, 0.063]), COAT, "head")
    pn.legs(b, -0.18, 0.225, 0.405, 0.055, FORE, HIND, thick=0.98)


def add_head(b):
    b.look((0, -0.255, 0.76), yaw=-27, pitch=6)
    b.add("skull", ell(H, (0.069, 0.092, 0.075)), COAT, "head")
    b.add("jaw", ell(H + (0, 0.0, -0.04), (0.056, 0.082, 0.056)), COAT, "head")
    b.add("muzzle", tube([H + (0, -0.05, -0.008), H + (0, -0.135, -0.04), H + (0, -0.195, -0.058)], [0.062, 0.046, 0.042]), COAT, "head")
    b.add("chin", tube([H + (0, -0.06, -0.06), H + (0, -0.165, -0.098)], [0.04, 0.026]), COAT, "head")
    A = [H + (0.032, 0.03, 0.05), H + (0.05, 0.036, 0.1), H + (0.058, 0.04, 0.15), H + (0.056, 0.046, 0.205)]
    lock(b, "ear", A, [0.026, 0.037, 0.028, 0.003], (0.45, -0.9, 0.0), COAT, "head", f=0.45, fuse=False, mirror=True, seg=14)
    B = [p + unit(0.45, -0.9, 0) * 0.0125 for p in A]
    lock(b, "earin", [B[0] * 0.4 + B[1] * 0.6, B[1] * 0.4 + B[2] * 0.6, B[2] * 0.25 + B[3] * 0.75], [0.018, 0.022, 0.003], (0.45, -0.9, 0), PINK, "head", f=0.45, fuse=False, mirror=True, seg=12, surface="skin")
    C = spline([H + (0, -0.052, 0.045), H + (0, -0.085, 0.13), H + (0, -0.105, 0.215)], n=9); V, F = tube(C, np.interp(np.linspace(0, 1, 9), [0, 0.12, 1], [0.024, 0.0235, 0.0016]), seg=18, per=2)
    b.add("horn", outward((V, F)), HORN, "head", fuse=False, surface="shell")
    b.ahead()


def add_face(b, tree):
    for s in (1, -1):
        n = so.Face(tree, H + (0.026, -0.225, -0.042), (0.75, -0.8, 0.25), s)
        b.add(f"nostril{s}", cutout(n.at, so.oval(0.0065, 0.011), 0.003, 0.008, 0.01), pn.NOSTRIL, "head", fuse=False, surface="skin")
        m = so.Face(tree, H + (0.036, -0.185, -0.086), (0.9, -0.55, -0.1), s)
        b.add(f"lips{s}", cutout(m.at, so.stroke([(-0.045, -0.004), (-0.015, -0.006), (0.018, 0.0), (0.042, 0.012)], 0.0165), 0.003, 0.008, 0.012), "#D8707A", "head", fuse=False, surface="skin")
        b.add(f"mouth{s}", cutout(m.at, so.stroke([(-0.045, 0.003), (-0.015, 0.002), (0.018, 0.008), (0.044, 0.018)], 0.006), 0.0045, 0.008, 0.012), "#6A4030", "head", fuse=False, surface="skin")


def add_eyes(b, tree):
    top = lambda O: so.clip(O, 0.42, 0.4)
    O = top([(-1.1, -0.35), (-0.7, 0.4), (-0.1, 0.86), (0.5, 1.0), (1.1, 0.9), (0.85, -0.05), (0.4, -0.62), (-0.1, -0.8), (-0.65, -0.72)])
    layers = [(None, "#F4EEE8", None), (top(so.oval(0.56, 0.78, (-0.05, 0.02))), "#DE2C46", None), (top(so.oval(0.22, 0.36, (-0.05, 0.02))), "#5A0E1C", None), (so.oval(0.14, 0.18, (-0.28, 0.12)), "#FFFFFF", None)]
    ex.eyes_of(b, tree, H + (0.064, -0.055, 0.012), unit(0.84, -0.52, 0.1), (0.035, 0.032), O, layers, INK, brow=(0.05, 0.6), rim=1.06, line=0.32, fine=0.014, lashes=([(-1.2, -0.1), (-0.4, 0.3), (0.4, 0.62), (1.3, 0.98)], 0.0105))


A = lambda u, z: np.array([0.56 * u, -0.27 + 0.83 * u, z])
B = lambda u, z: np.array([0.6 * u, 0.3 + 0.8 * u, z])
FACE = (0.8, -0.59, 0.05)


def add_fire(b):
    f = Flame(b, "flame.mane", (1, 0, 0), flat=0.72)
    N = [(0, -0.29, 0.93), (0, -0.215, 0.89), (0, -0.165, 0.78), (0, -0.115, 0.67), (0, -0.06, 0.6), (0, 0.06, 0.585)]
    f.lick(N, [0.04, 0.052, 0.05, 0.048, 0.036, 0.008], "head", (0.0, 0.12))
    for t, L, x in ((0.72, 0.1, 0.02), (0.84, 0.1, -0.02), (0.95, 0.09, 0.015)):
        p = spline(N, n=101)[int(t * 100)]; d = unit(x * 6, 1, 0.7)
        f.lick([p, p + d * L * 0.45, p + d * L * 0.75 + (0, 0, L * 0.12), p + d * L * 0.85 + (0, 0, L * 0.45)], [0.034, 0.03, 0.017, 0.003], "body", (0.1, 0.95))
    f.build(0.008, weigh=lambda P, W, bi: pn.neck_share(P, W, bi, 0.58, 0.76))
    # three banners off the crown, the middle and the foot of the nape
    f = Flame(b, "flame.crown", FACE, flat=0.36)
    f.torn([A(-0.01, 0.9), A(0.07, 0.96), A(0.16, 0.985), A(0.25, 0.975), A(0.345, 1.01)], [0.05, 0.08, 0.078, 0.05, 0.004], None, "head",
           ((0.18, 1, 0.12, 0.036, 58), (0.4, 1, 0.12, 0.036, 48), (0.62, 1, 0.11, 0.03, 36), (0.3, -1, 0.12, 0.036, 50), (0.55, -1, 0.11, 0.032, 38), (0.78, -1, 0.08, 0.022, 28)), (0.02, 0.95))
    f.build(0.0085, weigh=pn.shared(lambda P: smoothstep(-0.2, 0.0, P[:, 1]), "head", "mane", 0.25))
    f = Flame(b, "flame.stream", FACE, flat=0.36)
    f.torn([A(0.06, 0.77), A(0.15, 0.82), A(0.26, 0.83), A(0.37, 0.8), A(0.47, 0.81), A(0.55, 0.85)], [0.06, 0.082, 0.076, 0.052, 0.03, 0.004], None, "head",
           ((0.22, 1, 0.11, 0.034, 52), (0.42, 1, 0.12, 0.034, 42), (0.6, 1, 0.1, 0.028, 34), (0.2, -1, 0.12, 0.036, 52), (0.42, -1, 0.13, 0.036, 44), (0.64, -1, 0.11, 0.028, 34)), (0.02, 1.0))
    f.build(0.0085, weigh=pn.shared(lambda P: np.ones(len(P)), "head", "body", 0.45))
    # the tail: up from the croup and over, falling away to a point
    f = Flame(b, "flame.tail", FACE, flat=0.4)
    f.torn([B(-0.04, 0.545), B(0.06, 0.63), B(0.17, 0.675), B(0.28, 0.645), B(0.37, 0.555), B(0.425, 0.43)], [0.05, 0.08, 0.104, 0.088, 0.054, 0.004], None, "tail",
           ((0.2, 1, 0.12, 0.038, 56), (0.4, 1, 0.13, 0.04, 48), (0.6, 1, 0.12, 0.036, 40), (0.8, 1, 0.1, 0.026, 32), (0.24, -1, 0.13, 0.042, 54), (0.44, -1, 0.15, 0.044, 46), (0.64, -1, 0.13, 0.036, 34)), (0.0, 1.0))
    f.build(0.0085)
    # a long tongue off every fetlock
    for s, m in (("R", 1), ("L", -1)):
        f = Flame(b, "flame.leg" + s, FACE, flat=0.42)
        for t, bone in ((FORE, "leg"), (HIND, "hind")):
            x, y = t[s]; p = np.array([x * m, y + 0.018, 0.115]); d = np.array([0.5 if m > 0 else 0.3, 0.85, 0.0]); L = 0.23 if bone == "hind" else 0.19
            f.torn([p + (0, 0.004, 0.0), p + d * L * 0.3 + (0, 0, 0.02), p + d * L * 0.6 + (0, 0, 0.03), p + d * L + (0, 0, 0.075)], [0.02, 0.042, 0.032, 0.004], None, bone + s,
                   ((0.3, 1, 0.07, 0.022, 48), (0.6, 1, 0.065, 0.018, 38), (0.25, -1, 0.07, 0.022, 48), (0.55, -1, 0.065, 0.018, 36)), (0.0, 1.0))
        f.build(0.0075)


def rapidash(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k)
    add_body(b); add_head(b)
    b.again(); tree = b.skin(0.0078); add_face(b, tree); b.ahead()
    b.build(voxel=0.0078, smooth=5)
    b.again(); add_eyes(b, tree); b.ahead()
    add_fire(b)
    k.export(out)


if __name__ == "__main__":
    rapidash(*args())
