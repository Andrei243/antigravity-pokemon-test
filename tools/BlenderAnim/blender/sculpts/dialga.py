# Dialga sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dialga.py -- <the export's Dialga.glb> <out.glb>
#
# From the 3D picture: a beast of blue steel in mid stride. A deep trunk on four legs like pillars, each foot a sheaf of
# long steel blades from the shin to the ground under a cuff; a neck thick at its root, leaning forward and up to a head
# that is the front of a great crest: blue, swept up and back, a steel blade either side of it that begins as the cheek
# and ends past the crest's own end; two horns forward over the brow, a black eye with a red iris under a steel band, a
# steel lip with a point down each side of an open mouth. A faceted breastplate with a blue jewel and a long blade back
# from each shoulder, three studs down the nape, a fan of five blades on a saddle over the hips. Lines of cyan light
# run up the neck and the crest, over haunch and shoulder and down each leg to a lozenge, and along the thick tail.
#
# strip, follow, blade3, stud and Place are taken from here by the other great ones (palkia.py, giratina.py...).
# The export's joints: body (0, 0.04, 0.46), tail (0, 0.32, 0.44), head (0, -0.3, 0.93), legs (+-0.14, -0.15, 0.4),
# hinds (+-0.14, 0.22, 0.4).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from sculptkit import Kit, ell, tube, blade, sheet, hull, slab, ring_band, srgb, inside, unit, boxy, spline, polygon, eye_look, outward, sibling, args

BLUE, DEEP, CYAN, JEWEL = "#2F6FB2", "#265C96", "#48DCFE", "#3D93F5"
STEEL, STEEL2, STEEL3 = "#CBD9EA", "#AEBCD2", "#DCE8F4"
RED, INK, MOUTH, WHITE = "#E23A2C", "#0E1016", "#C2504E", "#F2F6FA"


# ---- helpers ------------------------------------------------------------------------------------------------------------
def skin_of(k, voxel, smooth):
    """The very surface the fused parts added so far will have once built, for lines and plates to be laid on."""
    P, F = k._fuse(voxel, smooth)
    return BVHTree.FromPolygons(P.tolist(), F)


def strip(tree, centres, dirs, half, thick=0.012, lift=0.004, far=0.3, per=5, across=5):
    """
    A line of light laid on a fused surface: from each place inside the body (centres, a smooth line through them) the
    surface is asked for along dirs (one a place), and the line is half wide there; half's corners stay corners. A
    loose piece raised thick / 2 + lift, crisp at any size.
    """
    m = len(centres); n = (m - 1) * per + 1; t = np.linspace(0, m - 1, n)
    C = spline(centres, per=per)
    D = np.stack([np.interp(t, np.arange(m), np.array(dirs, float)[:, i]) for i in range(3)], 1); D /= np.linalg.norm(D, axis=1, keepdims=True)
    H = np.maximum(np.interp(t, np.arange(m), half), 0.0012)
    S0 = np.array([tree.ray_cast(Vector(c + d * far), Vector(-d))[0] or Vector(c) for c, d in zip(C, D)])
    soft = lambda A, times: A if times == 0 else soft(np.concatenate([A[:1], (A[:-2] + 2 * A[1:-1] + A[2:]) / 4, A[-1:]]), times - 1)
    T = np.gradient(soft(S0, 3 * per), axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S0 = soft(S0, per)
    G = np.zeros((n, across, 3))
    for i in range(n):
        s = np.cross(T[i], D[i]); s /= np.linalg.norm(s)
        for j, w in enumerate(np.linspace(-1, 1, across)):
            o = C[i] + s * H[i] * w
            q = tree.ray_cast(Vector(o + D[i] * far), Vector(-D[i]))
            G[i, j] = np.array(q[0]) if q[0] is not None else S0[i] + s * H[i] * w
    # the dents of a crease under it are bridged: each point stands at least where its neighbours along the line do
    h = ((G - C[:, None]) * D[:, None]).sum(2); G += (np.maximum(soft(h, per), h) - h + lift)[..., None] * D[:, None]
    return outward(sheet(lambda u, v: G, n, across, thick))


def follow(k, build, names):
    """Runs build (which calls k.build) and then hangs the loose pieces whose names begin with one of names on the bones of
    the skin beneath them, point by point, where the kit gives a loose piece one bone: a line that crosses a joint bends
    with it."""
    loose = [(p["name"], len(p["V"])) for p in k.parts if not p["fuse"] and not p["carve"]]
    ob = build()
    P, _, W = k.surfaces[k.name]
    kd = KDTree(len(P))
    for i, v in enumerate(P.tolist()):
        kd.insert(v, i)
    kd.balance()
    at = len(P)
    for name, n in loose:
        if name.startswith(names):
            for i in range(at, at + n):
                w = W[kd.find(ob.data.vertices[i].co)[1]]; top = np.argsort(-w)[:4]; s = w[top].sum()
                for g in ob.vertex_groups:
                    g.remove([i])
                for b in top:
                    if w[b] / s > 0.01:
                        ob.vertex_groups[int(b)].add([i], float(w[b] / s), "REPLACE")
        at += n
    return ob


def blade3(base, d, side, L, w, t, wide=0.6, root=0.55, end=0.0, back=1.0):
    """A solid blade with a ridge down both faces: from base along d, w across side at its widest (wide of its length
    along), root of that at its foot, t thick at the ridge; end: how blunt its point is."""
    b, d = np.array(base, float), unit(*d); s = np.array(side, float); s = unit(*(s - d * (s @ d))); n = np.cross(s, d)
    P = []
    for q, a, c in ((0.0, root, root), (wide, 1.0, 1.0), (1.0, end, end * 0.6)):
        for g in (-1, 1):
            P += [b + d * L * q + s * g * a * w / 2, b + d * L * q + n * (g if g > 0 else -back) * c * t / 2]
    return hull(P, merge=1)


def stud(base, d, L, r, sides=6):
    """A stud: a thick faceted foot and a faceted point out of it."""
    d = unit(*d); a = unit(*np.cross(d, (0.13, 0.2, 1.0))); b = np.cross(d, a); base = np.array(base, float)
    ring = lambda q, R: [base + d * L * q + (a * math.cos(x) + b * math.sin(x)) * R for x in np.linspace(0, 2 * math.pi, sides, endpoint=False)]
    return hull(ring(0, r) + ring(0.42, r * 0.94)), hull(ring(0.3, r * 0.72) + ring(0.68, r * 0.8) + [base + d * L])


class Place:
    """A part of the body drawn in measures of its own and set in the model: x across (toward the model's right), y back,
    z up about nought, made g times as large, turned by yaw toward +X and pitch up (degrees) and set at c."""

    def __init__(self, k, c, g=1.0, yaw=0.0, pitch=0.0, roll=0.0, bone="head"):
        a, b, e = math.radians(yaw), math.radians(-pitch), math.radians(roll)
        Rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        Rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
        Ry = np.array([[math.cos(e), 0, math.sin(e)], [0, 1, 0], [-math.sin(e), 0, math.cos(e)]])
        self.k, self.c, self.g, self.M, self.bone = k, np.array(c, float), g, Rz @ Rx @ Ry, bone

    def at(self, p):
        return np.array(p, float) * self.g @ self.M.T + self.c

    def way(self, d):
        return unit(*(self.M @ np.array(d, float)))

    def add(self, name, shape, colour, both=False, bone=None, **kw):
        """both: also turned over for the other side."""
        for s in ((1, -1) if both else (1,)):
            V, F = shape
            if s < 0:
                V, F = np.asarray(V, float) * (-1, 1, 1), [list(f)[::-1] for f in F]
            self.k.add(name + ("" if not both else "R" if s > 0 else "L"), (self.at(V), F), colour, bone or self.bone, **kw)


# ---- the body: its trunk, legs and tail ------------------------------------------------------------------------------------
# each leg on its own: joint, the bend, the shin's foot, and which way the toes look (degrees from straight ahead, + to
# the model's outer side); it strides, so the two of a pair stand apart
LEGS = {("leg", 1): ((0.135, -0.15, 0.44), (0.185, -0.115, 0.30), (0.195, -0.165, 0.09), 26),
        ("leg", -1): ((0.135, -0.16, 0.44), (0.18, -0.225, 0.30), (0.195, -0.325, 0.09), 14),
        ("hind", 1): ((0.13, 0.23, 0.44), (0.185, 0.24, 0.30), (0.2, 0.335, 0.09), 30),
        ("hind", -1): ((0.13, 0.22, 0.44), (0.18, 0.145, 0.30), (0.19, 0.165, 0.09), 18)}
NECK = [(0, -0.17, 0.53), (0, -0.245, 0.655), (-0.004, -0.297, 0.79), (-0.012, -0.315, 0.915)]
NECK_R = [0.135, 0.108, 0.088, 0.082]
TAIL = [(0.0, 0.27, 0.475), (0.012, 0.42, 0.425), (0.065, 0.58, 0.38), (0.16, 0.72, 0.38), (0.265, 0.81, 0.445), (0.335, 0.86, 0.535)]
TAIL_R = [0.125, 0.094, 0.084, 0.07, 0.046, 0.004]


def leg_at(key, t):
    """A leg's middle at t (0 its joint, 1 its bend, 2 its foot), on the model's own side."""
    n, s = key; J = np.array(LEGS[key][:3]) * (s, 1, 1)
    return np.array([np.interp(t, (0, 1, 2), J[:, i]) for i in range(3)])


def add_body(k):
    k.add("trunk", ell((0, 0.05, 0.475), (0.14, 0.3, 0.13)), BLUE, "body")
    k.add("chest", ell((0, -0.165, 0.505), (0.158, 0.15, 0.165)), BLUE, "body")
    k.add("withers", ell((0, -0.1, 0.575), (0.115, 0.15, 0.085)), BLUE, "body")
    k.add("rump", ell((0, 0.235, 0.49), (0.155, 0.15, 0.145)), BLUE, "body")
    for (n, s), (a, b, c, toe) in LEGS.items():
        a, b, c = (np.array(q) * (s, 1, 1) for q in (a, b, c))
        bone = n + ("R" if s > 0 else "L"); tag = bone
        k.add(f"{tag}mass", ell(a * 0.62 + b * 0.38 + (0, 0, 0.012), (0.1, 0.122 if n == "leg" else 0.14, 0.15), rot=(math.degrees(math.atan2(b[1] - a[1], a[2] - b[2])) * 0.8, 0, 0)), BLUE, bone)
        V, F = tube([a * 0.4 + b * 0.6, b, b * 0.5 + c * 0.5, c, c * (1, 1, 0) + (0, 0, 0.012)], [0.09, 0.083, 0.073, 0.074, 0.08])
        k.add(tag, (np.stack([V[:, 0], V[:, 1], np.maximum(V[:, 2], 0.004)], 1), F), BLUE, bone)              # a flat sole
    k.add("tail", tube(TAIL, TAIL_R, seg=20), BLUE, "tail")
    k.add("neck", tube(NECK[:3], NECK_R[:3], seg=22), BLUE, "body")
    k.add("throat", tube(NECK[1:], NECK_R[1:], seg=22), BLUE, "head")


def add_feet(k):
    """Three long blades down each shin to the ground, spread toward the toes, and the cuff over their roots."""
    for (n, s), (a, b, c, toe) in LEGS.items():
        bone = n + ("R" if s > 0 else "L"); c = np.array(c) * (s, 1, 1); b = np.array(b) * (s, 1, 1)
        ax = unit(*(b - c)); mid = c + ax * 0.1
        k.add(f"cuff{bone}", ring_band(mid, ax, 0.0835, 0.052, thick=0.02, nu=49), STEEL2, bone, fuse=False, surface="shell")
        for i, off in enumerate((-118, -59, 0, 59, 118)):
            q = math.radians(toe * s + off); o = np.array([math.sin(q), -math.cos(q), 0.0]); w = np.array([math.cos(q), math.sin(q), 0.0])
            g = c * (1, 1, 0)
            top = mid + ax * (0.05 if i == 2 else 0.035 if i in (1, 3) else 0.015) + o * 0.07
            wide = g + o * 0.083 + (0, 0, 0.075)
            tip = g + o * (0.146 if i == 2 else 0.134 if i in (1, 3) else 0.118)
            P = [top, tip, wide + w * 0.036, wide - w * 0.036, wide + o * 0.034, wide - o * 0.035, g + o * 0.06 + (0, 0, 0.004),
                 (top + wide) / 2 + w * 0.024 + o * 0.002, (top + wide) / 2 - w * 0.024 + o * 0.002, (top + wide) / 2 + o * 0.022]
            k.add(f"toe{bone}{i}", hull(P, merge=1), STEEL, bone, fuse=False, surface="shell")


def add_plate(k):
    """The breastplate: lit facets over a ridge that runs from the jewel to a point behind each shoulder, shaded ones under
    it down to a keel between the forelegs."""
    G, T0, K, K2 = (np.array(p, float) for p in ((0, -0.368, 0.505), (0, -0.372, 0.625), (0, -0.345, 0.4), (0, -0.245, 0.31)))
    for s in (1, -1):
        m = np.array([s, 1, 1.0]); q = lambda *p: np.array(p) * m
        T1, Q, S, R, L, L2 = q(0.112, -0.325, 0.662), q(0.165, -0.3, 0.515), q(0.205, -0.17, 0.655), q(0.262, -0.075, 0.545), q(0.135, -0.265, 0.385), q(0.215, -0.19, 0.44)
        side = "R" if s > 0 else "L"
        inn = lambda P, d=0.05: [p + (np.array([0, -0.1, 0.5]) - p) * d / np.linalg.norm(np.array([0, -0.1, 0.5]) - p) for p in P]
        for i, (P, c) in enumerate((([G, T0, T1, Q], STEEL3), ([Q, T1, S, R], STEEL), ([G, Q, L, K], STEEL2), ([Q, R, L2, L], STEEL2), ([K, L, K2], STEEL2))):
            k.add(f"plate{side}{i}", hull(P + inn(P), merge=1), c, "body", fuse=False, surface="shell")
        # the long blade thrown back and out from the shoulder
        k.add(f"spine{side}", blade3(q(0.165, -0.235, 0.6), (0.52 * s, 0.56, 0.66), (0.3 * s, -0.8, 0.5), 0.36, 0.095, 0.05, wide=0.28, root=0.95, end=0.12), STEEL3, "body", fuse=False, surface="shell")
    j = np.array([0, -0.378, 0.507])
    k.add("jewel", hull([j + p for p in ((0.052, 0, 0.02), (0.052, 0, -0.02), (-0.052, 0, 0.02), (-0.052, 0, -0.02), (0, 0, 0.068), (0, 0, -0.07), (0.026, -0.03, 0), (-0.026, -0.03, 0), (0, -0.03, 0.034), (0, -0.03, -0.034), (0, 0.03, 0))]), JEWEL, "body", fuse=False, surface="glow")


def add_fan(k):
    """The fan: five long blades out of a saddle over the hips, its plane turned toward +X so both cameras see its face,
    and the short webs between them."""
    a = math.radians(30); b = np.array([math.sin(a), math.cos(a), 0]); up = np.array([0, 0, 1.0]); n = np.cross(b, up); o = np.array([0.0, 0.13, 0.585])
    k.add("saddle", hull([o + b * p + n * q + up * r for p, q, r in ((-0.13, 0, 0.012), (-0.06, 0.05, 0.02), (-0.06, -0.05, 0.02), (0.1, 0.055, 0.0), (0.1, -0.055, 0.0), (0.14, 0, -0.03), (0.06, 0.02, 0.055), (0.06, -0.02, 0.055), (-0.05, 0, 0.045), (0.05, 0, -0.05))], merge=1), STEEL2, "body", fuse=False, surface="shell")
    for i, (e, L, f) in enumerate(((14, 0.4, 0.075), (38, 0.45, 0.05), (62, 0.44, 0.02), (85, 0.36, -0.015), (106, 0.24, -0.05))):
        e = math.radians(e); d = b * math.cos(e) + up * math.sin(e); s = -b * math.sin(e) + up * math.cos(e)
        k.add(f"fan{i}", blade3(o + b * f + up * 0.02, d, s, L, 0.1 - 0.006 * i, 0.04, wide=0.52, root=0.45, end=0.26), STEEL if i % 2 else STEEL3, "body", fuse=False, surface="shell")
    for i, (e, L) in enumerate(((26, 0.25), (50, 0.27), (74, 0.24), (96, 0.18))):
        e = math.radians(e); d = b * math.cos(e) + up * math.sin(e); s = -b * math.sin(e) + up * math.cos(e)
        k.add(f"web{i}", blade3(o + up * 0.02 + b * (0.05 - 0.03 * i), d, s, L * 1.1, 0.11, 0.022, wide=0.72, root=0.4, end=0.4), STEEL2, "body", fuse=False, surface="shell")


def add_studs(k):
    N = spline(NECK, n=41); T = np.gradient(N, axis=0)
    for i, (j, L, bone) in enumerate(((31, 0.15, "head"), (20, 0.155, "head"), (9, 0.12, "body"))):
        t = unit(*T[j]); back = unit(*(np.array([0.12, 1, 0.12]) - t * (np.array([0.12, 1, 0.12]) @ t))); r = np.interp(j / 40, np.linspace(0, 1, 4), NECK_R)
        for q, shape in enumerate(stud(N[j] + back * r * 0.72, back + (0, 0, 0.1), L, 0.041 - 0.004 * i)):
            k.add(f"stud{i}{q}", shape, STEEL2 if q == 0 else STEEL, bone, fuse=False, surface="shell")


# ---- the head: the front of a crest -------------------------------------------------------------------------------------
HEAD = dict(c=(-0.013, -0.32, 0.945), g=1.32, yaw=-26.0, pitch=-3.0)
CREST = [(0, -0.03, 0.05), (0, 0.075, 0.115), (0, 0.18, 0.176), (0, 0.27, 0.226)]
CREST_R = [0.082, 0.08, 0.062, 0.006]
SKULL = (np.array([0, -0.055, 0.045]), np.array([0.06, 0.088, 0.066]))


def px(x, y):
    """A place on the picture's near cheek (its own pixels) as back and up in the head's measures."""
    u = (155 - y) * 0.00232
    return (410 - x) * 0.00265, u if u < 0.1 else 0.1 + (u - 0.1) * 0.8


def add_head(k):
    h = Place(k, **HEAD)
    h.add("crest", blade(CREST, CREST_R, (1, 0, 0), 0.78), BLUE)
    h.add("skull", ell(*SKULL), BLUE)
    h.add("cheeks", ell((0, -0.02, 0.0), (0.066, 0.07, 0.06)), BLUE)
    h.add("snout", ell((0, -0.105, 0.004), (0.043, 0.06, 0.036), deform=boxy(3)), BLUE)
    h.add("gum", ell((0, -0.092, -0.034), (0.036, 0.052, 0.022)), MOUTH, fuse=False, surface="skin")
    sh = dict(fuse=False, surface="shell")
    # the cheek's plate and the long blade that grows from it past the crest's end, one flat piece a side
    fr = [px(*p) for p in ((294, 20), (306, 12), (398, 78), (398, 106), (410, 113), (427, 110), (422, 133), (443, 158), (434, 176), (423, 170), (401, 152), (399, 129), (384, 121), (372, 92), (338, 52))]
    h.add("guard", slab(fr, (0.072, 0, 0), (0.13, 1, 0), (-0.05, 0, 1), 0.024), STEEL3, both=True, **sh)
    h.add("ridge", hull([(0.082, *px(410, 122)), (0.082, *px(396, 96)), (0.1, *px(396, 108)), (0.092, *px(352, 62)), (0.092, *px(366, 58)), (0.082, *px(418, 140))]), STEEL, both=True, **sh)
    h.add("fang", hull([(0.07, *px(424, 168)), (0.07, *px(438, 170)), (0.086, *px(430, 170)), (0.056, *px(430, 170)), (0.078, *px(424, 202))]), STEEL3, both=True, **sh)
    # the horns over the brow
    h.add("horn", blade3((0.052, -0.035, 0.088), (0.42, -0.8, 0.5), (0, 0.5, 1), 0.15, 0.062, 0.046, wide=0.2, root=0.95), WHITE, both=True, **sh)
    # the band over the eye, down to the lip; the lip and its two points; the lower jaw with two teeth
    h.add("band", hull([(0.074, -0.02, 0.078), (0.074, -0.024, 0.05), (0.05, -0.02, 0.07), (0.048, -0.14, 0.036), (0.048, -0.142, 0.012), (0.02, -0.14, 0.03), (0.0, -0.178, 0.03), (0.0, -0.178, 0.006), (0, -0.14, 0.03)], merge=1), STEEL3, both=True, **sh)
    h.add("nose", hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((0.02, -0.182, 0.034), (0.03, -0.172, -0.034), (0.034, -0.16, 0.03), (0.02, -0.184, -0.012), (0.03, -0.12, 0.0))]), STEEL3, **sh)
    h.add("lip", hull([(0, -0.18, 0.006), (0, -0.182, -0.03), (0.05, -0.145, -0.008), (0.052, -0.14, -0.034), (0.05, -0.108, -0.022), (0, -0.12, -0.02), (0, -0.12, -0.03)], merge=1), STEEL, both=True, **sh)
    h.add("tusk", hull([(0.054, -0.146, -0.022), (0.05, -0.104, -0.022), (0.03, -0.13, -0.022), (0.058, -0.128, -0.03), (0.056, -0.108, -0.105)]), STEEL3, both=True, **sh)
    h.add("jaw", hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((0.05, -0.02, -0.05), (0.04, -0.12, -0.062), (0.034, -0.115, -0.08), (0.04, -0.02, -0.082), (0.018, -0.135, -0.066))]), STEEL2, **sh)
    h.add("tooth", hull([(0.024, -0.122, -0.066), (0.036, -0.108, -0.066), (0.022, -0.106, -0.066), (0.027, -0.114, -0.036)]), WHITE, both=True, **sh)
    return h


def add_lines(k, tree, h):
    g = dict(fuse=False, surface="glow"); lift = dict(lift=0.004, thick=0.012)
    # legs: down the outside, broken wide into a lozenge over the cuff
    for key in LEGS:
        n, s = key; bone = n + ("R" if s > 0 else "L"); o = (s, -0.85 if n == "leg" else -0.3, 0.0)
        if n == "leg":
            T, H = (0.02, 0.4, 0.72, 0.98, 1.28), (0.004, 0.018, 0.017, 0.042, 0.003)
            D = [(s, -0.5, 0.2), o, o, o, o]
        else:
            T, H = (0.0, 0.4, 0.72, 0.98, 1.28), (0.02, 0.019, 0.017, 0.042, 0.003)
            D = [(s, 0.0, 0.3), o, o, o, o]
        k.add(f"line{bone}", strip(tree, [leg_at(key, t) for t in T], D, H, **lift), CYAN, bone, **g)
        if n == "hind":
            # over the haunch: up to the saddle, and a branch forward along the flank
            J = leg_at(key, 0.0)
            k.add(f"line{bone}up", strip(tree, [J, J + (-0.05 * s, -0.035, 0.03), J * (0.3, 1, 1) + (0, -0.06, 0.05)], [(s, 0, 0.3), (0.8 * s, 0, 0.75), (0.45 * s, 0, 1)], (0.02, 0.022, 0.03), **lift), CYAN, "body", **g)
            k.add(f"line{bone}on", strip(tree, [J + (0, 0, 0.005), J + (0, -0.07, 0.03), J + (0, -0.14, 0.015), J + (0, -0.19, -0.03)], [(s, 0, 0.3), (s, 0, 0.42), (s, 0, 0.2), (s, 0, 0)], (0.02, 0.018, 0.014, 0.003), **lift), CYAN, "body", **g)
    # the tail: along each side to a point of light at its end
    for s in (1, -1):
        L = spline(TAIL, n=41); T = np.gradient(L, axis=0); pick = (3, 12, 21, 27, 31, 36, 40)
        D = [np.cross(T[j], (0, 0, 1.0)) * s for j in pick]
        k.add(f"linetail{s}", strip(tree, [L[j] for j in pick], [unit(*d) for d in D], (0.012, 0.015, 0.016, 0.018, 0.034, 0.03, 0.003), **lift), CYAN, "tail", **g)
        # the neck: from a point low on its side up to the cheek
        N = spline(NECK, n=31)
        k.add(f"lineneck{s}", strip(tree, [N[j] for j in (7, 11, 14, 20, 26, 30)], [(s, 0.1, 0)] * 6, (0.003, 0.028, 0.016, 0.017, 0.022, 0.03), **lift), CYAN, "head", **g)
        k.add(f"linejaw{s}", strip(tree, [N[27], N[27] + h.way((0, -1, 0)) * 0.035, N[27] + h.way((0, -1, 0)) * 0.066], [h.way((s, 0, 0))] * 3, (0.022, 0.016, 0.003), **lift), CYAN, "head", **g)
        # the crest: along each side, broad toward its end
        C = spline(CREST, n=31)
        k.add(f"linecrest{s}", strip(tree, [h.at(C[j] - (0, 0, 0.02 if j < 26 else 0.005)) for j in (2, 8, 14, 18, 22, 26, 29)], [h.way((s, 0.25, -0.3))] * 7, (0.022, 0.016, 0.017, 0.02, 0.036, 0.03, 0.004), **lift), CYAN, "head", **g)
    # and one up the middle of brow and crest
    k.add("linebrow", strip(tree, [h.at(p) for p in ((0, -0.1, 0.03), (0, -0.07, 0.045), (0, -0.03, 0.06), (0, 0.05, 0.11), (0, 0.13, 0.165), (0, 0.2, 0.215), (0, 0.255, 0.25))], [h.way(d) for d in ((0, -0.8, 0.8), (0, -0.4, 1), (0, -0.4, 1), (0, -0.7, 1), (0, -0.7, 1), (0, -0.7, 1), (0, -0.7, 1))], (0.004, 0.012, 0.013, 0.014, 0.016, 0.016, 0.003), **lift), CYAN, "head", **g)


# ---- the eyes: a black almond under the band, its iris red -----------------------------------------------------------------
ALMOND = [(-1.0, -0.62), (-0.5, -0.12), (0.1, 0.34), (0.75, 0.82), (1.0, 0.9), (0.98, 0.2), (0.72, -0.45), (0.2, -0.88), (-0.4, -0.98), (-0.85, -0.88)]


def eye(u, v):
    c = np.tile(srgb(INK), (len(u), 1)); q = np.hypot((u + 0.06) / 0.5, (v + 0.3) / 0.56)
    c[q < 1] = srgb(RED); c[q < 0.36] = srgb(INK)
    c[np.hypot((u - 0.12) / 0.13, (v + 0.08) / 0.14) < 1] = (1, 1, 1)
    return c


def dialga(src, out):
    k = Kit(src, coat="scales")
    add_body(k)
    h = add_head(k)
    vs = dict(voxel=0.0085, smooth=4)
    tree = skin_of(k, **vs)
    add_lines(k, tree, h)
    add_feet(k)
    add_plate(k)
    add_fan(k)
    add_studs(k)
    follow(k, lambda: k.build(band=0.005, wband=0.05, **vs), ("line",))
    steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
    E, S = [], []
    for s in (1, -1):
        n = h.way((0.86 * s, -0.5, 0.05)); p = h.at((0.056 * s, -0.084, 0.031))
        E.append((steady(k, p, n, reach=0.0024), n))
        S.append((steady(k, p - h.way((0, 0, 1)) * 0.013, n, reach=0.0024), n))              # the shut lids' line stands clear of the band
    k.eye_states(lambda st: lay_eyes(k, st, E if st in ("Open", "Fierce") else S, (0.046, 0.033), ALMOND, eye, BLUE, INK if st in ("Open", "Fierce") else CYAN, rimwide=1.12, shut=1.0, line=0.17, rings=26, segs=80))
    k.export(out)


if __name__ == "__main__":
    dialga(*args())
