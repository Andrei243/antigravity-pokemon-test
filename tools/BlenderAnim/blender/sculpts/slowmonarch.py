# Slowmonarch (No. 2199 of our own, grown from Slowking) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/slowmonarch.py -- <the export's Slowmonarch.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2199-Slowmonarch.jpg) and its three views: Slowking come to its throne:
# the same drowsy pink bulk, its eyes half shut over the cream bill, a banded cream belly now; the ruff a flounce of pink
# and white with a diamond on every fold, and under it the robe it has grown, plum and white like the inside of a shell
# and rolled in white fur, open before and parted behind for the tail; the Shellder a crown with three jewels on a gold
# band, its horns at the sides, and behind it a great coiled shell set with spikes; in its hand a staff of coral that
# holds a small shell between its branches.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, sheet, lathe, scroll, srgb, inside, unit, spline, outward, on_ell, args, sibling

sp = sibling("slowpoke")
pg = sibling("pugilord")
lay_eyes = sibling("pincerex").lay_eyes
steady = sibling("tripluma").steady
surface_of = sibling("kirinine").surface_of
gl = sibling("glacirune")

PINK, DEEP, CREAM, CREAM2, FOLD = "#F0A3A7", "#D9838D", "#EFE6C0", "#DCD0A2", "#A89A74"
SHELL, SHELL2, STRIPE = "#EACDCB", "#D9B4B8", "#D28BA5"
PLUM, PLUM2, LINING, WHITE, ROSE = "#CB5E8B", "#DE86A6", "#8A3A5C", "#FBEFF4", "#EBA3B6"
GOLD, RED, BLUE, AMBER = "#D9A63C", "#CC2B35", "#2E5CC8", "#F0B62E"
CORAL, CORAL2, CORAL3, CLAW, INK = "#DE4F55", "#EDA79C", "#B9545F", "#FAF7F2", "#2A1620"

HC, HR = np.array([0, -0.062, 0.712]), np.array([0.158, 0.142, 0.148])


# ---- the beast ------------------------------------------------------------------------------------------------------------
def add_body(k):
    def pear(V):
        V = V.copy(); s = 1 + 0.12 * np.clip(-V[:, 2], 0, 1) - 0.1 * np.clip(V[:, 2], 0, 1)
        V[:, 0] *= s; V[:, 1] *= s
        return V
    k.add("body", ell((0, -0.01, 0.3), (0.2, 0.178, 0.235), deform=pear), PINK, "body")
    k.add("shoulders", ell((0, -0.005, 0.485), (0.16, 0.135, 0.1)), PINK, "body")
    k.add("neck", ell((0, -0.03, 0.575), (0.125, 0.112, 0.085)), PINK, "body")
    k.paint(lambda P: inside(P[:, 2] - 0.395, 0.003) * inside(np.abs(P[:, 0]) - np.interp(P[:, 2], [0.08, 0.13, 0.2, 0.3, 0.4], [0.06, 0.11, 0.142, 0.158, 0.152]), 0.004) * (P[:, 1] < -0.04) * (P[:, 2] > 0.07), CREAM, on=["body"])
    k.paint(lambda P: 0.7 * inside(P[:, 2] - 0.205, 0.05) * inside(np.abs(P[:, 0]) - np.interp(P[:, 2], [0.08, 0.13, 0.2, 0.3, 0.4], [0.06, 0.11, 0.142, 0.158, 0.152]), 0.004) * (P[:, 1] < -0.04) * (P[:, 2] > 0.07), CREAM2, on=["body"])
    k.add("thigh", ell((0.142, -0.02, 0.162), (0.108, 0.122, 0.128)), PINK, "leg{s}", mirror=True)
    k.add("leg", tube([(0.14, -0.02, 0.15), (0.152, -0.04, 0.084)], [0.09, 0.078]), PINK, "leg{s}", mirror=True)
    k.add("foot", ell((0.158, -0.075, 0.037), (0.08, 0.1, 0.042)), PINK, "leg{s}", mirror=True)
    for i, (x, y) in enumerate(((0.108, -0.158), (0.16, -0.176), (0.212, -0.154))):
        k.add(f"claw{i}", outward(ell((x, y, 0.024), (0.0215, 0.034, 0.0235), rot=(14, 0, (x - 0.158) * 260), sub=3)), CLAW, "leg{s}", fuse=False, mirror=True, surface="shell")
    # its left hand rests on the belly, the other holds the staff out before it
    k.add("armA", tube([(0.15, -0.03, 0.478), (0.236, -0.1, 0.405), (0.212, -0.186, 0.345), (0.15, -0.226, 0.33)], [0.066, 0.063, 0.056, 0.046]), PINK, "armR")
    for i, (x, y, z) in enumerate(((0.108, -0.243, 0.362), (0.098, -0.25, 0.33), (0.112, -0.248, 0.298))):
        k.add(f"fingerA{i}", outward(ell((x, y, z), (0.03, 0.018, 0.0165), rot=(0, 18 * (i - 1), 12), sub=3)), CLAW, "armR", fuse=False, surface="shell")
    k.add("armB", tube([(-0.15, -0.03, 0.478), (-0.23, -0.088, 0.418), (-0.272, -0.168, 0.392), (-0.284, -0.205, 0.395)], [0.066, 0.062, 0.054, 0.05]), PINK, "armL")
    for i, z in enumerate((0.43, 0.397, 0.364)):
        k.add(f"fingerB{i}", outward(ell((STAFF[0] + 0.012 * (i - 1), STAFF[1] - 0.021, z), (0.027, 0.0165, 0.0165), rot=(0, 14, 0), sub=3)), CLAW, "armL", fuse=False, surface="shell")
    T = [(0.0, 0.12, 0.235), (0.05, 0.225, 0.17), (0.105, 0.31, 0.16), (0.142, 0.362, 0.222), (0.162, 0.39, 0.315)]
    k.add("tail", tube(T, [0.084, 0.08, 0.064, 0.042, 0.012]), PINK, "tail")
    for i, (p, r) in enumerate((((0.086, 0.318, 0.222), 0.021), ((0.098, 0.345, 0.268), 0.0165), ((0.158, 0.4, 0.232), 0.018))):
        k.add(f"tailbump{i}", ell(p, (r,) * 3), DEEP, "tail")
    k.paint(lambda P: inside(0.27 - P[:, 2] + 0.012 * np.sin(P[:, 0] * 130) * np.cos(P[:, 1] * 110), 0.006) * (P[:, 1] > 0.3), "#F6C6BE", on=["tail"])


def add_folds(k, tree):
    """The seams between the belly's bands."""
    for i, (z, w) in enumerate(((0.395, 53), (0.335, 53), (0.272, 50), (0.21, 45), (0.152, 33))):
        L = []
        for a in np.linspace(-w, w, 23):
            d = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0]); q = np.array([0, -0.01, z - (0.014 if i else 0.0) * math.cos(math.radians(a * 1.5))])
            h = tree.ray_cast(Vector(q + d * 0.5), Vector(-d)); L.append(np.array(h[0]))
        k.add(f"seam{i}", outward(tube(L, [0.0018] + [0.0042] * 21 + [0.0018], seg=6, per=1)), FOLD, "body", fuse=False)


def add_head(k):
    k.add("head", ell(HC, HR), PINK, "head")
    b = HC + (0, -0.128, -0.04)
    def bill(V):
        V = V.copy(); V[:, 2] += 0.16 * V[:, 0] ** 2 * -1 + 0.06
        return V
    k.add("bill", ell(b, (0.148, 0.095, 0.05), rot=(-6, 0, 0), deform=bill), CREAM, "head")
    k.add("jaw", ell(HC + (0, -0.105, -0.088), (0.112, 0.082, 0.047)), CREAM, "head")
    for s in (1, -1):
        r = HC + np.array([0.088 * s, -0.168, -0.071])
        k.add(f"fang{'RL'[s < 0]}", outward(tube([r, r + (0, -0.004, -0.014), r + (0, -0.002, -0.03)], [0.0115, 0.0085, 0.0015], seg=9, per=2)), CLAW, "head", fuse=False, surface="shell")
        k.decal(HC + (0.026 * s, -0.19, 0.004), unit(0.1 * s, -0.7, 1), (0.0105, 0.0052), "#7D6F4C", up=(0.6 * s, 0, 1), eps=0.003, rings=5, segs=24)


def add_mouth(k, tree):
    L = []
    for a in np.linspace(-58, 58, 25):
        d = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0]); q = np.array([0, HC[1] - 0.05, HC[2] - 0.073 - 0.012 * math.cos(math.radians(a * 1.9)) + 0.018 * max(abs(a) - 40, 0) / 18])
        h = tree.ray_cast(Vector(q + d * 0.5), Vector(-d)); L.append(np.array(h[0]))
    k.add("mouth", outward(tube(L, [0.0022] + [0.0054] * 23 + [0.0022], seg=6, per=1)), "#6E5F40", "head", fuse=False)


# ---- the crown and the shell ------------------------------------------------------------------------------------------------
def cone(k, name, p, d, L, r, colour, bone="head", glow=None):
    """A spike of shell: flat-sided, its root sunk."""
    p, d = np.array(p, float), unit(*d); a = np.cross(d, (0.3, 0.2, 1)); a /= np.linalg.norm(a); b = np.cross(d, a)
    ring = lambda s, w: [p + d * L * s + (a * math.cos(t) + b * math.sin(t)) * w for t in np.linspace(0, 2 * math.pi, 9)[:-1]]
    V = ring(-0.25, r * 1.05) + ring(0.12, r * 0.86) + ring(0.5, r * 0.42) + [p + d * L]
    F = [[i * 8 + j, i * 8 + (j + 1) % 8, i * 8 + 8 + (j + 1) % 8, i * 8 + 8 + j] for i in range(2) for j in range(8)] + [[16 + j, 16 + (j + 1) % 8, 24] for j in range(8)] + [list(range(8))[::-1]]
    k.add(name, outward((np.array(V), F)), colour, bone, fuse=False, surface="shell")


def add_crown(k):
    # the band: a ring that hugs the skull, rolled at its foot, its top drawn up in points
    q = lambda a, z, r=1.0: np.array([math.sin(math.radians(a)) * r * np.interp(z, [0.77, 0.8, 0.86, 0.92], [0.166, 0.176, 0.158, 0.13]), HC[1] + 0.004 - math.cos(math.radians(a)) * r * np.interp(z, [0.77, 0.8, 0.86, 0.92], [0.15, 0.162, 0.146, 0.118]), z])
    prof = [(0.0, 0.766), (0.15, 0.766), (0.168, 0.772), (0.178, 0.79), (0.176, 0.812), (0.162, 0.845), (0.147, 0.88), (0.115, 0.912), (0.06, 0.93), (0.0, 0.935)]
    V, F = lathe((0, 0, 0), (0, 0, 1), prof, seg=48); V = V * (1, 0.92, 1) + (0, HC[1] + 0.004, 0)
    V[:, 2] += np.interp(V[:, 1], [-0.23, 0.1], [0.006, -0.03])                          # it sits a little back
    k.add("band", outward((V, F)), SHELL, "head", fuse=False, surface="shell")
    for i, (a, z0, L, r, out_) in enumerate(((0, 0.893, 0.185, 0.047, 0.12), (38, 0.888, 0.13, 0.043, 0.3), (-38, 0.888, 0.13, 0.043, 0.3), (74, 0.875, 0.11, 0.042, 0.35), (-74, 0.875, 0.11, 0.042, 0.35))):
        d = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0]); p = q(a, z0, 0.8)
        u = unit(*(d * out_ + (0, 0, 1)))
        k.add(f"point{i}", outward(tube([p - u * 0.02, p + u * L * 0.18, p + u * L * 0.42, p + u * L * 0.72 - d * 0.004, p + u * L - d * 0.012], [r * 1.2, r * 0.86, r * 0.42, r * 0.2, 0.002], seg=12, per=3)), SHELL, "head", fuse=False, surface="shell")
    for s, n in ((1, "R"), (-1, "L")):
        H = [(0.13 * s, -0.055, 0.79), (0.198 * s, -0.082, 0.796), (0.244 * s, -0.102, 0.842), (0.256 * s, -0.112, 0.905), (0.25 * s, -0.118, 0.958)]
        k.add(f"horn{n}", outward(tube(H, [0.05, 0.047, 0.036, 0.02, 0.002], seg=16, per=5)), SHELL, "head", fuse=False, surface="shell")
    # the gold and the three jewels
    L = [q(a, 0.832 + 0.005 * math.cos(math.radians(a * 5)), 1.05) for a in np.linspace(-56, 56, 19)]
    k.add("gold", outward(tube(L, [0.0066] * 19, seg=8, per=2)), GOLD, "head", fuse=False, surface="metal")
    for i, (a, c, w, h) in enumerate(((0, BLUE, 0.0215, 0.032), (34, AMBER, 0.017, 0.0225), (-34, RED, 0.017, 0.0225))):
        d = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0]); p = q(a, 0.838, 1.05)
        k.add(f"bezel{i}", outward(ell(p, (w * 1.32, 0.011, h * 1.27), rot=(-16, 0, a), sub=3)), GOLD, "head", fuse=False, surface="metal")
        k.add(f"jewel{i}", outward(ell(p + d * 0.007, (w, 0.0135, h), rot=(-16, 0, a), sub=3)), c, "head", fuse=False, surface="metal")
        k.add(f"glint{i}", outward(ell(p + d * 0.0195 + (-0.006 * math.cos(math.radians(a)), 0, h * 0.42), (w * 0.26, 0.004, h * 0.2), rot=(-16, 0, a), sub=2)), "#FFFFFF", "head", fuse=False)


SC, WIDE = np.array([0, 0.098, 0.888]), 1.42


def add_shell(k):
    """A coiled shell carried behind the crown: one great whorl in bands of cream and rose, a smaller coil on either cheek."""
    def whorl(name, turns, a0, rho, w, x0, bands, wide, side=1, per=5):
        n = len(bands); cut = np.concatenate([[0], np.cumsum(bands)]) / sum(bands)
        for i in range(n):
            t = np.linspace(cut[i], cut[i + 1], per + 1)
            a = np.radians(a0 + 360 * turns * t)
            R, W = np.interp(t, *rho), np.interp(t, *w)
            P = np.stack([np.interp(t, *x0) * side / wide, np.cos(a) * R, np.sin(a) * R], 1)
            V, F = tube(P, W, seg=20, per=1)
            V = V * (wide, 1, 1) + SC
            k.add(f"{name}{i}", outward((V, F)), (SHELL, STRIPE)[i % 2], "head", fuse=False, surface="shell")
    whorl("whorl", 1.0, -150, ([0, 1], [0.082, 0.05]), ([0, 0.7, 1], [0.106, 0.092, 0.07]), ([0, 1], [0, 0]), [1.3, 0.55] * 7, WIDE)
    # the coil on either cheek: a low dome with its spiral drawn on it, a stud at its heart
    c = SC + (0.118, 0.0, -0.004)
    k.add("coil", outward(ell(c, (0.05, 0.094, 0.094), sub=3)), SHELL, "head", fuse=False, mirror=True, surface="shell")
    a = np.radians(np.linspace(0, 360 * 2.15, 46)); r = np.linspace(0.018, 0.088, 46)
    P = np.stack([c[0] + 0.05 * np.sqrt(1 - (r / 0.094) ** 2) + 0.001, c[1] + r * np.sin(a), c[2] + r * np.cos(a)], 1)
    k.add("coilline", outward(tube(P, np.interp(r, [0.018, 0.088], [0.0065, 0.0095]), seg=8, per=1)), STRIPE, "head", fuse=False, mirror=True, surface="shell")
    for i, (x, a, L) in enumerate(((0.02, 96, 0.1), (0.11, 62, 0.088), (-0.1, 70, 0.088), (0.0, 38, 0.092), (0.13, 18, 0.084), (-0.13, 22, 0.084), (0.0, -8, 0.088), (0.105, -36, 0.08), (-0.105, -34, 0.08), (0.12, 112, 0.08), (-0.115, 118, 0.08))):
        b = math.radians(a); e = math.sqrt(max(1 - (x / 0.155) ** 2, 0.1)); r = 0.082 + 0.104 * e - 0.02 * max(a, 0) / 100
        d = np.array([x / 0.155 * 0.9, math.cos(b) * e, math.sin(b) * e])
        cone(k, f"thorn{i}", SC + (x, math.cos(b) * r * 0.97, math.sin(b) * r * 0.97), d, L * 0.86, 0.03, SHELL2)


# ---- the ruff and the robe ----------------------------------------------------------------------------------------------------
N = 14


def ruff_at(a, v):
    """The ruff's flounce: a in turns of a fold from the front, v from the neck to the hem."""
    a, v = np.broadcast_arrays(np.asarray(a, float), np.asarray(v, float))
    th = a * 2 * np.pi / N; f = np.abs(np.cos(np.pi * a)) ** 0.8                          # 1 in a fold's middle
    r = 0.118 + (0.142 + 0.022 * f) * v ** 0.86
    z = 0.632 - (0.092 + 0.03 * f - 0.018 * (1 - np.cos(th))) * v ** 1.5 + 0.012 * np.sin(np.pi * v)
    return np.stack([r * np.sin(th), -0.012 - 0.92 * r * np.cos(th), z], -1)


def add_ruff(k):
    for i in range(N):
        c = (WHITE, PLUM2)[i % 2]
        k.add(f"ruff{i}", outward(sheet(lambda u, v, i=i: ruff_at(i - 0.5 + 0.004 + 0.992 * u, v), 9, 8, 0.02)), c, "body", fuse=False, surface="cloth")
        m = lambda u, v, i=i: ruff_at(i + u, v)
        p = m(0, 0.6); n = np.cross(m(0.05, 0.6) - m(-0.05, 0.6), m(0, 0.66) - m(0, 0.54)); n = unit(*(n * (1 if n[2] > 0 or n @ (p * (1, 1, 0)) > 0 else -1)))
        O = [m(0, 0.36), m(0.2, 0.62), m(0, 0.88), m(-0.2, 0.62)]
        k.add(f"diamond{i}", hull([o + n * 0.0145 for o in O] + [o + n * 0.002 for o in O]), (PLUM2, WHITE)[i % 2], "body", fuse=False, surface="cloth")


ZT = [0.02, 0.15, 0.3, 0.42, 0.5, 0.55, 0.61]
RX, RY = [0.375, 0.325, 0.294, 0.282, 0.246, 0.2, 0.12], [0.315, 0.272, 0.236, 0.208, 0.18, 0.152, 0.11]
EDGE = [88, 86, 84, 80, 60, 38, 20]


def robe(a, z):
    """The robe's surface: a in degrees from the front toward +X, at a height; its foot trails out to its right."""
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float)); t = np.radians(a)
    fine = np.linspace(ZT[0], ZT[-1], 121); ker = np.hanning(21); ker /= ker.sum()
    rx, ry = (np.convolve(np.pad(np.interp(fine, ZT, r), 10, mode="reflect", reflect_type="odd"), ker, "valid") for r in (RX, RY))
    low = np.clip((0.5 - z) / 0.48, 0, 1)
    f = 1 + 0.028 * low * np.cos(8 * t + 0.6)
    return np.stack([np.interp(z, fine, rx) * f * np.sin(t) + 0.055 * low ** 1.5, 0.0 - np.interp(z, fine, ry) * f * np.cos(t), z], -1)


PART = 161.0


def hem(a):
    """How low the robe hangs: to the ground, but parted behind over the tail."""
    d = np.abs((np.asarray(a, float) - PART))
    return 0.036 + 0.256 * np.sqrt(np.clip(1 - (d / 27) ** 2.4, 0, 1))


def add_robe(k):
    top = 0.608
    def G(off):
        def at(u, v):
            z0 = np.interp(v, [0, 1], [top, 0.03])
            e = np.interp(z0, ZT, EDGE)
            w = 0.5 + 0.5 * np.sign(u - 0.5) * np.abs(2 * u - 1)
            a = e + (360 - 2 * e) * w
            z = top + (hem(a) - top) * v
            P = robe(a, z)
            return P + pg.outer(robe, a, z) * off
        return at
    # stations gathered where the hem climbs, so the parting is round
    k.add("robe", outward(sheet(lambda u, v: G(0.0)(u, v), 97, 25, 0.012)), PLUM, "body", fuse=False, surface="cloth")
    k.add("lining", outward(sheet(lambda u, v: G(-0.0105)(0.004 + 0.992 * u, v * 0.985), 65, 15, 0.01)), LINING, "body", fuse=False, surface="cloth")
    # the white fur rolled round it: down one edge, along the hem, over the parting and up the other
    zs = np.linspace(top - 0.012, 0.045, 13)
    E = [robe(np.interp(z, ZT, EDGE), z) for z in zs]
    a = np.concatenate([np.linspace(94, PART - 31, 7), PART + 27 * np.sin(np.linspace(-1, 1, 15) * math.pi / 2), np.linspace(PART + 31, 266, 9)])
    M = [robe(q, max(float(hem(q)), 0.03)) for q in a]
    E2 = [robe(360 - np.interp(z, ZT, EDGE), z) for z in zs[::-1]]
    P = np.array(E + M + E2); P[:, 2] = np.maximum(P[:, 2], 0.025)
    k.add("fur", outward(tube(P, [0.014] + [0.0235] * (len(P) - 2) + [0.014], seg=10, per=2)), WHITE, "body", fuse=False, surface="fur")
    # its pattern, like the inside of a shell: white scallops from the neck, each with a plum window, and a web of veins below
    n = 7
    for i in range(n):
        c = 75 + (285 - 75) * i / (n - 1); w = 17.6
        k.add(f"scallop{i}", pg.plate(robe, [(c - w, 0.575), (c - w, 0.45), (c - w * 0.72, 0.4), (c - w * 0.3, 0.372), (c + w * 0.3, 0.372), (c + w * 0.72, 0.4), (c + w, 0.45), (c + w, 0.575)], 0.0098, bevel=0.95, per=3, sink=0.004), WHITE, "body", fuse=False, surface="cloth")
        k.add(f"window{i}", pg.plate(robe, [(c - w * 0.62, 0.56), (c - w * 0.72, 0.47), (c - w * 0.42, 0.415), (c, 0.4), (c + w * 0.42, 0.415), (c + w * 0.72, 0.47), (c + w * 0.62, 0.56)], 0.0145, bevel=0.94, per=3, sink=0.0), PLUM, "body", fuse=False, surface="cloth")
        if i < n - 1:
            m = c + 17.5
            k.add(f"drop{i}", pg.plate(robe, [(m, 0.418), (m + 6.5, 0.372), (m, 0.308), (m - 6.5, 0.372)], 0.0088, bevel=0.9, per=3, sink=0.004), ROSE, "body", fuse=False, surface="cloth")
    def vein(name, pts, r):
        L = spline([(*p, 0) for p in pts], n=9)[:, :2]; w = r * np.interp(np.linspace(0, 1, 9), [0, 0.5, 1], [0.35, 1, 1.25])
        Q = robe(L[:, 0], L[:, 1]); Nn = pg.outer(robe, L[:, 0], L[:, 1]); T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S = np.cross(Nn, T)
        k.add(name, outward(sheet(lambda u, v: np.stack([Q - S * w[:, None], Q + Nn * 0.003, Q + S * w[:, None]], 1) + Nn[:, None] * 0.0055, 9, 3, 0.008)), WHITE, "body", fuse=False, surface="cloth")
    for i, (c, h) in enumerate(((106, 0.18), (208, 0.18), (238, 0.165))):
        vein(f"veinA{i}", [(c, h + 0.105), (c + 1.5, h + 0.045), (c, h - 0.03)], 0.0088)
        vein(f"veinB{i}", [(c, h - 0.02), (c - 7, h - 0.07), (c - 10, 0.05)], 0.0088)
        vein(f"veinC{i}", [(c, h - 0.02), (c + 8, h - 0.055), (c + 11, 0.05)], 0.0088)
        vein(f"veinD{i}", [(c + 5, h - 0.045), (c + 13, h - 0.055), (c + 21, h - 0.02)], 0.007)


# ---- the staff ----------------------------------------------------------------------------------------------------------------
STAFF = np.array([-0.3, -0.248])


def add_staff(k):
    at = lambda x, y, z: np.array([STAFF[0] + x, STAFF[1] + y, z])
    def limb(name, pts, r, c):
        k.add(name, outward(tube([at(*p) for p in pts], r, seg=9, per=4)), c, "armL", fuse=False, surface="shell")
    limb("staff0", [(0.02, 0, 0.022), (0.012, 0, 0.11), (0.014, 0, 0.2), (0.002, 0, 0.262)], [0.019, 0.0215, 0.02, 0.02], CORAL3)
    limb("staff1", [(0.004, 0, 0.25), (-0.002, 0, 0.4), (0.0, 0, 0.5), (-0.006, 0, 0.585)], [0.02, 0.0185, 0.0205, 0.024], CORAL2)
    limb("staff2", [(-0.006, 0, 0.56), (-0.008, 0, 0.63), (-0.012, 0, 0.665)], [0.0245, 0.029, 0.028], CORAL)
    for i, (P, r, c) in enumerate((([(-0.0, 0, 0.145), (0.03, -0.004, 0.17), (0.036, -0.004, 0.2)], 0.013, CORAL3), ([(-0.0, 0, 0.51), (-0.04, 0, 0.535), (-0.05, 0, 0.575)], 0.0145, CORAL2), ([(0.0, 0, 0.55), (0.036, 0, 0.572), (0.044, 0, 0.61)], 0.0145, CORAL2))):
        limb(f"stub{i}", P, [r * 1.1, r, r * 0.85], c)
    # the branches: two horns of coral that open round the shell they hold
    for s, n in ((1, "a"), (-1, "b")):
        M = [(-0.012, 0, 0.645), (-0.012 + 0.05 * s, 0, 0.688), (-0.012 + 0.09 * s, 0, 0.752), (-0.012 + 0.098 * s, 0, 0.83), (-0.012 + 0.076 * s, 0, 0.905)]
        limb(f"branch{n}", M, [0.026, 0.0235, 0.0205, 0.0175, 0.0145], CORAL)
        for j, (P, r) in enumerate((([(0.052, 0.69), (0.098, 0.688), (0.13, 0.712)], 0.016), ([(0.092, 0.765), (0.13, 0.785), (0.142, 0.828)], 0.0155), ([(0.098, 0.825), (0.126, 0.868), (0.124, 0.905)], 0.0145))):
            limb(f"twig{n}{j}", [(-0.012 + x * s, -0.002, z) for x, z in P], [r * 1.1, r, r * 0.85], CORAL if j else CORAL2)
    # the shell between them: a small turret coiled on itself, that keeps a light
    c = at(-0.012, -0.002, 0.792)
    k.add("orb", outward(ell(c, (0.052, 0.04, 0.05), sub=3)), "#F6BFCF", "armL", fuse=False, surface="shell", glow="#F6BFCF")
    k.add("orbtip", outward(tube([c + (0.006, 0, 0.034), c + (0.012, 0, 0.062), c + (0.002, 0, 0.098)], [0.027, 0.017, 0.002], seg=10, per=3)), "#F6BFCF", "armL", fuse=False, surface="shell", glow="#F6BFCF")
    for g, n in ((1, "f"), (-1, "k")):
        k.add(f"orbline{n}", outward(scroll(c + (0, -0.0395 * g, 0), (0, -g, 0), (0, 0, 1), 0.004, 0.036, 1.7, (0.0055, 0.0065))), "#CF7E9E", "armL", fuse=False, surface="shell")


# ---- the eyes: half shut, whatever it sees ----------------------------------------------------------------------------------------
def look(u, v):
    c = np.tile(srgb("#FFFFFF"), (len(u), 1))
    c[np.hypot((u + 0.1) / 0.2, (v + 0.12) / 0.34) < 1] = srgb(INK)
    e = v - 0.12 + 0.2 * u                                                # the lid droops outward
    c[e > 0] = srgb(DEEP)
    c[np.abs(e) < 0.09] = srgb(INK)
    return c


def slowmonarch(src, out):
    k = Kit(src, coat="scales")
    add_body(k)
    add_head(k)
    add_crown(k); add_shell(k); add_ruff(k); add_robe(k); add_staff(k)
    voxel, smooth = 0.0094, 3
    parts = k.parts                                                            # the seams are cast on the trunk and head alone
    k.parts = [p for p in parts if not p["name"].startswith(("arm", "thigh", "leg", "foot"))]
    tree = surface_of(k, voxel, smooth); k.parts = parts
    add_folds(k, tree); add_mouth(k, tree)
    gl.Bird(k).build(voxel=voxel, smooth=smooth, band=0.005, wband=0.03)
    d = unit(0.47, -0.82, 0.24); p, _ = on_ell(HC, HR, d)
    E = [(steady(k, p * (s, 1, 1), d * (s, 1, 1), reach=0.0025), d * (s, 1, 1)) for s in (1, -1)]
    ring = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 33)[:-1]]
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.042, 0.041), ring, look, PINK, INK, rimwide=1.13, shut=1.1, line=0.15, rings=24, segs=72))
    k.export(out)


if __name__ == "__main__":
    slowmonarch(*args())
