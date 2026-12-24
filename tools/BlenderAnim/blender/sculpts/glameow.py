# Glameow sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/glameow.py -- <the export's Glameow.glb> <out.glb>
# From its 3D picture, whose pixels the places are written from: a cat that sits, a slender pear of a body on two straight
# forelegs held together, a thread of a neck, and on it a broad flat head as wide as all the rest whose ears are its
# upper corners drawn out, white at their tips and pink within. Eyes half shut under pink lids, blue on yellow, a white
# muzzle, two long whiskers a side; small tufts at the throat, the elbows and the hips; and a tail like a spring that
# winds in two loops beside the head and ends in a white puff. It sits here too: the haunches go with the body.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, inside, smoothstep, unit, spline, outward, args, sibling

lx = sibling("luxio"); lock, so, ex, cutout = lx.lock, lx.so, lx.ex, lx.cutout
BLUE, WHITE, PINK, LID = "#86A7BB", "#D5DADF", "#F0A6C2", "#F2AEC8"
INK, IRIS, IRISDK, YELLOW = "#16161C", "#12A8F0", "#0A55B4", "#F8E04C"

Q = 0.00165
RT, AWAY = np.array([0.853, 0.522, 0]), np.array([-0.522, 0.853, 0])
px = lambda X, Y, d=0.0: RT * (X - 205) * Q + AWAY * d + np.array([0, 0, (500 - Y) * Q])            # a pixel, and how far behind the middle
H, HR = np.array([0, -0.07, 0.4]), np.array([0.112, 0.09, 0.084])


def add_body(b):
    b.add("rump", ell((0, 0.05, 0.098), (0.074, 0.088, 0.096)), BLUE, "body")
    b.add("chest", ell((0, -0.03, 0.165), (0.053, 0.054, 0.094), rot=(-12, 0, 0)), BLUE, "body")
    b.add("neck", tube([(0, -0.035, 0.225), (0, -0.045, 0.285), (0, -0.055, 0.34)], [0.034, 0.0235, 0.026]), BLUE, "head")
    b.each("fore", lambda s: tube([(0.03, -0.055, 0.16), (0.029, -0.075 - (0.006 if s == "R" else 0), 0.085), (0.026, -0.088 - (0.01 if s == "R" else 0), 0.022)], [0.029, 0.0225, 0.0205]), BLUE, "leg{s}")
    lx.paw(b, "forepaw", {"R": (0.028, -0.108, 0), "L": (0.028, -0.098, 0)}, (0.0245, 0.031, 0.0165), BLUE, "leg{s}")
    b.add("haunch", ell((0.05, 0.05, 0.078), (0.041, 0.07, 0.074)), BLUE, "body", mirror=True)
    lx.paw(b, "hindpaw", {"R": (0.066, -0.022, 0), "L": (0.066, -0.022, 0)}, (0.0225, 0.036, 0.0155), BLUE, "body")
    b.paint(lambda P: inside(P[:, 2] - 0.034, 0.0022), WHITE, on=["fore"])
    b.paint(lambda P: inside(P[:, 2] - 0.034, 0.0022) * inside(P[:, 1] + 0.02, 0.0022), WHITE, on=["hindpaw", "haunch"])
    T = lambda n, L, r, a, bone="body": lock(b, n, L, r, a, BLUE, bone, f=0.62, fuse=False, mirror=True, seg=12)
    R = [0.017, 0.0185, 0.013, 0.004]
    T("tufta", [(0.016, -0.055, 0.225), (0.036, -0.062, 0.255), (0.044, -0.064, 0.285), (0.042, -0.062, 0.3)], R, (0.3, -1, 0))
    T("tuftb", [(0.02, -0.04, 0.215), (0.05, -0.036, 0.235), (0.063, -0.034, 0.262), (0.062, -0.034, 0.28)], R, (0.3, -1, 0))
    T("elbow", [(0.036, -0.05, 0.115), (0.057, -0.036, 0.13), (0.071, -0.024, 0.152), (0.073, -0.02, 0.166)], R, (0.5, -1, 0))
    T("hipa", [(0.05, 0.09, 0.09), (0.075, 0.125, 0.098), (0.085, 0.15, 0.115), (0.084, 0.16, 0.128)], [0.021, 0.022, 0.015, 0.004], (1, -0.5, 0.3))
    T("hipb", [(0.05, 0.09, 0.055), (0.073, 0.125, 0.056), (0.084, 0.15, 0.065), (0.085, 0.162, 0.076)], [0.02, 0.02, 0.014, 0.004], (1, -0.5, 0.3))


def add_head(b):
    b.look((0, -0.05, 0.32), yaw=-4, size=1.05)
    def flat(V):
        V = V.copy(); V[:, 2] *= np.where(V[:, 2] > 0, 0.86, 1.0); V[:, 0] *= 1 - 0.14 * np.clip(-V[:, 2], 0, 1); return V
    b.add("head", ell(H, HR, deform=flat), BLUE, "head")
    lock(b, "ear", [H + (0.062, 0.0, 0.035), H + (0.092, 0.006, 0.085), H + (0.112, 0.01, 0.13), H + (0.118, 0.012, 0.166)], [0.058, 0.042, 0.027, 0.014], (0, 1, 0), BLUE, "head", f=0.55, mirror=True)
    b.add("muzzle", ell(H + (0, -0.06, -0.035), (0.055, 0.042, 0.042)), WHITE, "head")
    b.paint(lambda P: inside(H[2] + 0.128 - 0.25 * (np.abs(P[:, 0]) - 0.11) - P[:, 2], 0.0022), WHITE, on=["ear"])
    b.paint(lambda P: inside(np.hypot(P[:, 0] / 0.058, (P[:, 2] - H[2] + 0.034) / 0.05) - 1, 0.03) * inside(P[:, 1] - H[1] + 0.035, 0.008), WHITE, on=["head", "muzzle"])
    b.paint(lambda P: inside(1 - np.hypot(P[:, 0] / 0.058, (P[:, 2] - H[2] + 0.034) / 0.05), 0.03), BLUE, on=["muzzle"])
    b.ahead()


def add_tail(b):
    """The spring, traced in the picture: it crosses itself twice, each turn a little nearer or farther than the last."""
    T = [(250, 425, 0.075), (275, 385, 0.1), (312, 350, 0.115), (355, 325, 0.11), (376, 292, 0.09), (355, 263, 0.075), (308, 266, 0.085), (268, 292, 0.11), (256, 322, 0.135), (288, 333, 0.15), (335, 300, 0.145), (365, 250, 0.12), (356, 215, 0.095),
         (312, 208, 0.095), (270, 224, 0.115), (262, 252, 0.145), (300, 252, 0.16), (335, 222, 0.15), (358, 188, 0.135)]
    # the puff: lobes that lie outward from one root, fused in a mesh of their own
    c = px(352, 182, 0.13)
    d = unit(*(px(408, 128, 0.13) - c)); s = unit(*np.cross(d, AWAY)); b.k.build(voxel=0.0052, smooth=5, band=0.003, wband=0.03)
    b.add("puff", ell(c + d * 0.048, (0.046, 0.046, 0.044)), WHITE, "tail"); b.add("puff2", ell(c + d * 0.012, (0.03, 0.03, 0.03)), WHITE, "tail")
    b.add("tail", tube([px(*q) for q in T], [0.0158] + [0.0138] * 18, seg=14, per=5), BLUE, "tail")
    rs = np.random.RandomState(431)
    for i in range(15):
        a = 2.4 * i; t = i / 14; o = s * math.cos(a) + AWAY * math.sin(a); w = 0.022 + 0.05 * t; q = c + d * (0.012 + 0.075 * t) + o * 0.044 * (1 - 0.65 * t); e = unit(*(d * (0.45 + 1.1 * t) + o * (1.1 - 0.8 * t)))
        b.add(f"puff{i + 3}", tube([q - e * 0.01, q + e * 0.012, q + e * (0.022 + 0.008 * rs.rand())], [0.02, 0.0185, 0.0105], seg=12), WHITE, "tail")
    # its bone's joint is far over its root: the foot of it stays with the body, or it leaves the rump as it swings
    b.k.weigh = sibling("ponyta").shared(lambda P: 1 - smoothstep(0.12, 0.29, P[:, 2]), "tail", "body", 1.0)
    b.k.build(voxel=0.0052, smooth=3, band=0.003, name="tail")


def add_face(b, tree):
    F = lambda p, n, s=1, **kw: so.Face(tree, H + p, n, s, **kw)
    f = F((0, -0.1, -0.022), (0, -1, 0.1)); add = lambda n, O, c, l=0.003, fine=0.008: b.add(n, cutout(f.at, O, l, 0.006, fine), c, "head", fuse=False, surface="skin")
    add("nose", so.oval(0.0055, 0.0042), INK, 0.004)
    add("mouth", so.stroke([(-0.026, -0.018), (-0.014, -0.0235), (0.0, -0.0175), (0.014, -0.0235), (0.026, -0.018)], 0.0042), INK)
    for s in (1, -1):
        e = F((0.098, -0.03, 0.09), (0.12, -1, 0.05), s, up=(0.32, 0, 1))
        b.add(f"inner{s}", cutout(e.at, [(-0.03, -0.052), (0.0, -0.058), (0.0225, -0.03), (0.0185, 0.01), (0.007, 0.05), (-0.006, 0.02), (-0.022, -0.02)], 0.003, 0.006, 0.012), PINK, "head", fuse=False, surface="fur")
        for i, (a, z, L) in enumerate(((0.1, -0.012, 0.105), (-0.07, -0.026, 0.1))):
            r = H + (0.078 * s, -0.052, z); d = unit(s * 1.0, -0.12, a)
            b.add(f"whisker{s}{i}", outward(tube([r, r + d * L * 0.5 + (0, 0, 0.004), r + d * L - (0, 0, 0.003)], [0.0032, 0.0034, 0.0016], seg=6, per=4)), INK, "head", fuse=False, surface="skin")


def add_eyes(b, tree):
    a = lambda O: so.clip(O, 0.12, 0.34); half = (0.037, 0.03); n = unit(0.42, -0.9, 0.12); p = H + (0.054, -0.09, 0.006)
    for s, d in ((1, "R"), (-1, "L")):                                                  # the pink lid is there whatever the eye does
        f = so.Face(tree, p, n, s)
        b.add("lid" + d, cutout(f.at, [(u * half[0], v * half[1]) for u, v in so.oval(1.04, 1.06, n=40)], 0.0035, 0.007, 0.012), LID, "head", fuse=False, surface="skin")
    layers = [(a(so.oval(0.97, 0.97, n=60)), YELLOW, None), (a(so.oval(0.56, 0.78, (-0.22, -0.14))), IRIS, None), (a(so.oval(0.26, 0.44, (-0.22, -0.14))), IRISDK, None)]
    return p, n, half, layers


def glameow(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k)
    add_body(b); add_head(b)
    b.again(); tree = b.skin(0.0052); add_face(b, tree); p, n, half, layers = add_eyes(b, tree); b.ahead()
    add_tail(b)
    b.again(); ex.eyes_of(b, tree, p, n, half, so.clip(so.oval(0.97, 0.97, n=60), 0.12, 0.34), layers, INK, brow=(-0.1, 0.5), rim=1.03, line=0.26, fine=0.011, base=0.006, lashes=([(-0.98, -0.22), (0, 0.13), (0.95, 0.45)], 0.0046)); b.ahead()
    k.export(out)


if __name__ == "__main__":
    glameow(*args())
