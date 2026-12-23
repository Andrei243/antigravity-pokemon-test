# Blazemonarch (No. 2668 of our own, grown from Pyroar; the male) sculpted from nothing on the skeleton and clips of the
# game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/blazemonarch.py -- <the export's Blazemonarch.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kalos/2668-Blazemonarch.jpg): Pyroar grown into a king of lions: a tawny
# coat all over, a long mane of dark red fire streaked with orange and gold that hangs over its breast and runs down its
# back to the rump, gold fur in bands round its forelegs, a tail that ends in a great flame; and what a player must see
# first, a crown of flame points standing up round its head, a gem of orange light at its front. Everything is measured
# in the model's own height, crown and all.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, loop, srgb, unit, spline, smoothstep, inside, outward, sibling, args

ex = sibling("excavabbit")
Bird, ramp, eyes_of, lick, so, tips = ex.Bird, ex.ramp, ex.eyes_of, ex.lick, ex.so, ex.tips
rt = sibling("raitenko")
Fur = sibling("dambarel").Fur
tongue = sibling("darumandala").tongue
torn_ear = sibling("hyaenarch").torn_ear

COAT, SHADE, CREAM, BELLY = "#C6904F", "#A5703C", "#EFD08C", "#D8AE70"
RED, DEEP, ORANGE, AMBER, GOLD = "#96272A", "#701D20", "#C0482A", "#E08A34", "#F0B63C"
CLAW, NOSE, INK, EARIN = "#4A3A32", "#4C322E", "#221412", "#7A5638"
LIT = (0.5, 0.2, 0.06)
X, FY, HY = 0.1, -0.216, 0.245
H, HR = np.array([0, -0.362, 0.668]), np.array([0.1, 0.105, 0.09])


def add_body(b):
    b.add("chest", ell((0, -0.16, 0.405), (0.135, 0.15, 0.15)), COAT, "body")
    b.add("barrel", ell((0, 0.04, 0.405), (0.117, 0.22, 0.122)), COAT, "body")
    b.add("rump", ell((0, 0.2, 0.425), (0.12, 0.13, 0.122)), COAT, "body")
    rt.beast_leg(b, "fore", "leg{s}", COAT, ((X - 0.006, FY + 0.012, 0.36), (0.077, 0.1, 0.14)), (-8, 0, 0), [(X, FY, 0.34), (X + 0.006, FY + 0.018, 0.21), (X + 0.008, FY - 0.004, 0.12), (X + 0.01, FY - 0.014, 0.06)], [0.071, 0.058, 0.052, 0.054])
    rt.beast_leg(b, "hind", "hind{s}", COAT, ((X - 0.006, HY - 0.012, 0.36), (0.079, 0.125, 0.145)), (16, 0, 0), [(X, HY - 0.03, 0.29), (X + 0.006, HY + 0.028, 0.2), (X + 0.008, HY + 0.046, 0.13), (X + 0.01, HY + 0.012, 0.055)], [0.08, 0.055, 0.046, 0.05])
    rt.beast_paw(b, "paw", "leg{s}", COAT, CLAW, (X + 0.012, FY - 0.045, 0), (0.069, 0.085, 0.043), claws=1.25)
    rt.beast_paw(b, "hpaw", "hind{s}", COAT, CLAW, (X + 0.012, HY - 0.018, 0), (0.062, 0.078, 0.04), claws=1.15)
    # the head: a broad long face, square at the muzzle
    b.add("skull", ell(H, HR), COAT, "head")
    b.add("cheekb", ell(H + (0.052, -0.02, -0.03), (0.055, 0.07, 0.055)), COAT, "head", mirror=True)
    b.add("bridge", tube([H + (0, -0.05, 0.022), H + (0, -0.105, -0.002), H + (0, -0.142, -0.022)], [0.052, 0.042, 0.035]), COAT, "head")
    b.add("lip", ell(H + (0.03, -0.112, -0.048), (0.038, 0.047, 0.032)), CREAM, "head", mirror=True)
    b.add("jaw", ell(H + (0, -0.078, -0.078), (0.046, 0.058, 0.03)), CREAM, "head")
    b.add("browb", tube([H + (0.082, -0.05, 0.034), H + (0.048, -0.086, 0.032), H + (0.016, -0.095, 0.014)], [0.02, 0.023, 0.018]), COAT, "head", mirror=True)
    b.add("throat", ell((0, -0.3, 0.57), (0.08, 0.08, 0.07)), RED, "head")
    b.paint(lambda P: 0.7 * smoothstep(0.335, 0.295, P[:, 2]) * inside(np.abs(P[:, 0]) - 0.07, 0.02) * (np.abs(P[:, 1] - 0.04) < 0.2), BELLY, on=["barrel", "chest", "rump"])
    b.paint(lambda P: 0.55 * smoothstep(0.2, 0.06, P[:, 2]), SHADE, on=["fore", "hind", "paw", "hpaw"])
    # the forelegs in gold fur from the ankle to under the elbow
    b.paint(lambda P: inside(np.abs(P[:, 2] - 0.158) - 0.06, 0.006) * (P[:, 1] < 0), GOLD, on=["fore"])
    q = lambda P: P - H
    b.paint(lambda P: inside(q(P)[:, 2] + 0.022 + 0.3 * (q(P)[:, 1] + 0.12), 0.006) * inside(0.026 - np.abs(P[:, 0]), 0.006) * (q(P)[:, 1] < -0.07) * (P[:, 2] > 0.55), CREAM, on=["bridge", "skull", "cheekb"])


def add_face(b, tree):
    P = [H + np.array(p) for p in ((0, -0.186, -0.012), (0.026, -0.172, -0.004), (0.03, -0.158, -0.018), (0.014, -0.172, -0.034), (0, -0.178, -0.042), (0, -0.14, 0.012), (0.024, -0.14, 0.002))]
    b.add("nose", hull([p * (s, 1, 1) for p in P for s in (1, -1)], merge=1), NOSE, "head", fuse=False, surface="skin")
    f = so.Face(tree, H + (0, -0.15, -0.055), (0, -1, 0.0))
    b.add("philtrum", so.cutout(f.at, so.stroke([(0, 0.02), (0.0, -0.012)], 0.0085), 0.0028, 0.008, 0.012), INK, "head", fuse=False, surface="skin")
    for s in (1, -1):
        Q = spline([np.array(tree.find_nearest(Vector(H + np.array(p) * (s, 1, 1)))[0]) for p in ((0.0, -0.17, -0.069), (0.022, -0.165, -0.074), (0.046, -0.14, -0.082), (0.062, -0.1, -0.084), (0.066, -0.075, -0.074))], n=14)
        b.add(f"mouth{s}", outward(tube(Q, np.interp(np.linspace(0, 1, 14), [0, 0.5, 0.85, 1], [0.0046, 0.0052, 0.0066, 0.002]), seg=6, per=1)), INK, "head", fuse=False, surface="skin")
        g = so.Face(tree, H + (0.036, -0.09, 0.052), (0.3, -0.85, 0.5), s)
        b.add(f"spot{s}", so.cutout(g.at, so.oval(0.0125, 0.02), 0.0022, 0.008, 0.012), CREAM, "head", fuse=False)
        V, C = torn_ear(np.array([0.137 * s, -0.375, 0.74]), (0.4 * s, -0.9, 0.1), (0.5 * s, 0, 1), 0.05, (), seg=28)
        b.add(f"ear{s}", V, None, "head", tint=srgb(COAT) * (1 - C)[:, None] + srgb(EARIN) * C[:, None], fuse=False)
        for i, (dx, l) in enumerate(((-0.014, 0.036), (0.004, 0.044))):
            p = np.array([(0.122 + dx) * s, -0.402, 0.716]); b.add(f"earfur{s}{i}", lick([p, p + (0.006 * s, -0.006, l * 0.5), p + (0.012 * s, -0.004, l)], [0.01, 0.0095, 0.001], (0, 1, 0), 0.6), CREAM, "head", fuse=False)
    b.add("chintuft", lick([H + (0, -0.1, -0.085), H + (0, -0.112, -0.118), H + (0, -0.105, -0.15)], [0.034, 0.03, 0.002], (0, 1, 0), 0.7), CREAM, "head", fuse=False)
    for s in (1, -1):
        b.add(f"chinside{s}", lick([H + (0.024 * s, -0.095, -0.08), H + (0.03 * s, -0.098, -0.108), H + (0.027 * s, -0.09, -0.136)], [0.022, 0.02, 0.002], (0, 1, 0), 0.7), CREAM, "head", fuse=False)


def add_mane(b):
    """The core of the mane, fused in a mesh of its own, and its locks, that lie down and back, dark at the root and
    burning toward the point, gold strands among them."""
    b.add("mcore", ell((0, -0.225, 0.615), (0.192, 0.12, 0.175)), RED, "head")
    b.add("mneck", ell((0, -0.14, 0.555), (0.168, 0.16, 0.15)), RED, "body")
    b.add("mbib", ell((0, -0.28, 0.45), (0.138, 0.095, 0.15)), RED, "body")
    b.add("mcape", ell((0, 0.085, 0.525), (0.12, 0.262, 0.05), rot=(-5, 0, 0)), RED, "body")
    tree = b.skin(0.0105, 5); F = Fur(b, tree); n = 0
    red = [(0, "#8A2428"), (0.35, RED), (0.65, "#A02E2A"), (1, "#C8522E")]; hot = [(0, RED), (0.35, ORANGE), (0.75, AMBER), (1, ORANGE)]; gold = [(0, ORANGE), (0.3, GOLD), (0.8, GOLD), (1, AMBER)]
    def put(p, way, L, w, st, bone, flick=0.02, bend=0.0, **kw):
        F.tuft("lock", p, way, L * 1.3, w * 1.25, st, bone, flick=flick, bend=bend, **{**dict(stem=0.9, thick=0.25, sink=0.02, n=10), **kw})
    # over the crown of the head and the nape, combed back
    for r, (y, c, L) in enumerate(((-0.13, 4, 0.24), (-0.23, 5, 0.23))):
        for i in range(c):
            u = (i + 0.5) / c * 2 - 1; a = u * 1.15
            put((math.sin(a) * 0.3, y, 0.62 + math.cos(a) * 0.3), (u * 0.5, 1, -0.25 - 0.3 * abs(u)), L * (1 + 0.14 * math.sin(n * 2.1)), 0.076, hot if (i + 2 * r) % 3 == 1 else red, "head" if y < -0.15 else "body", flick=0.045, bend=0.4 * (-1) ** n); n += 1
    # the cape down the back, from the rump forward, each row over the one behind
    for r, (y, c, L, w) in enumerate(((0.22, 3, 0.18, 0.074), (0.1, 4, 0.27, 0.08), (-0.04, 5, 0.29, 0.08))):
        for i in range(c):
            u = (i + 0.5) / c * 2 - 1; a = u * 1.5
            put((math.sin(a) * 0.17, y, 0.5 + math.cos(a) * 0.12), (u * 0.42, 1, -0.32 * abs(u)), L * (1 + 0.16 * math.sin(n * 2.3)), w, hot if n % 3 == 2 else red, "body", flick=0.018 + 0.012 * abs(u), bend=0.4 * (-1) ** n); n += 1
    # the sides of the neck, falling back and down
    for r, (y, c, L) in enumerate(((-0.12, 4, 0.25), (-0.23, 5, 0.23))):
        for i in range(c):
            for s in (1, -1):
                z = np.interp(i, [0, c - 1], [0.735 - 0.03 * r, 0.47 - 0.03 * r]) + 0.012 * math.sin(n); a = np.interp(i, [0, c - 1], [0.0, 1.0])
                put((s * (0.07 + 0.2 * a), y, z), (s * 0.12, 1 - 0.35 * a, -0.5 - 0.7 * a), L * (1 + 0.15 * math.sin(n * 1.9)), 0.07, hot if (i + r) % 3 == 1 else red, "head" if z > 0.6 and y < -0.15 else "body", flick=0.05, bend=0.5 * s); n += 1
    # the breast: rows that hang to a point between the forelegs
    for r, (z, c, wide, L) in enumerate(((0.4, 3, 0.45, 0.16), (0.475, 4, 0.95, 0.2), (0.555, 5, 1.2, 0.21))):
        for i in range(c):
            u = (i + 0.5) / c * 2 - 1; a = u * wide * 1.15
            put((math.sin(a) * 0.25, -0.26 - math.cos(a) * 0.25, z + 0.02 * abs(u)), (u * 0.22, -0.02, -1), L * (1 + 0.13 * math.sin(n * 2.7)), 0.06, hot if (r == 2 and abs(u) < 0.4) else red, "body", flick=0.045, bend=0.35 * (-1) ** n); n += 1
    # gold strands down the breast in a V, along the flanks of the neck and the cape
    for s in (1, -1):
        for i, (p, way, L, w) in enumerate((((0.03, -0.45, 0.545), (-0.12, 0, -1), 0.17, 0.034), ((0.055, -0.43, 0.47), (-0.35, 0, -1), 0.13, 0.03), ((0.1, -0.4, 0.43), (-0.1, 0.1, -1), 0.11, 0.024), ((0.15, -0.28, 0.62), (0.05, 0.4, -1), 0.17, 0.03), ((0.18, -0.2, 0.55), (0.05, 0.7, -0.9), 0.16, 0.028),
                                               ((0.14, -0.16, 0.66), (0.05, 1, -0.75), 0.17, 0.03), ((0.09, -0.08, 0.66), (0.1, 1, -0.4), 0.18, 0.03), ((0.14, 0.0, 0.52), (0.2, 1, -0.2), 0.2, 0.028), ((0.06, 0.03, 0.58), (0.12, 1, -0.05), 0.2, 0.026), ((0.12, 0.1, 0.52), (0.25, 1, -0.12), 0.17, 0.022))):
            put((s * p[0], p[1], p[2]), (s * way[0], *way[1:]), L * 1.35, w * 0.9, gold, "body" if p[2] < 0.6 or p[1] > -0.17 else "head", flick=0.012, thick=0.55, sink=-0.012, bend=0.5 * s * (-1) ** i)
        # the pale ruff that hangs from the cheeks beside the jaw, and the orange locks over the temples
        for i, (x, y, z, L, w, dx) in enumerate(((0.088, -0.375, 0.65, 0.12, 0.062, 0.1), (0.112, -0.345, 0.67, 0.155, 0.07, 0.25))):
            p = np.array([x * s, y, z]); b.add(f"ruff{s}{i}", lick([p + (0, 0.01, 0.035), p + (0.006 * s, -0.006, 0), p + (dx * 0.05 * s, -0.012, -L * 0.45), p + (dx * 0.1 * s, -0.004, -L * 0.78), p + (dx * 0.07 * s, 0.0, -L)], [w * 0.4, w * 0.62, w * 0.56, w * 0.3, 0.0015], (0.35 * s, -1, 0), 0.5), CREAM, "head", fuse=False)
        for i, (P, R, st) in enumerate((([(0.1, -0.37, 0.725), (0.14, -0.355, 0.7), (0.172, -0.33, 0.66), (0.225, -0.31, 0.665)], [0.016, 0.028, 0.024, 0.002], hot), ([(0.11, -0.36, 0.71), (0.15, -0.335, 0.655), (0.168, -0.315, 0.58), (0.2, -0.3, 0.53)], [0.016, 0.032, 0.029, 0.002], gold), ([(0.12, -0.32, 0.72), (0.17, -0.3, 0.66), (0.195, -0.28, 0.58), (0.24, -0.26, 0.545)], [0.02, 0.042, 0.036, 0.002], red), ([(0.13, -0.28, 0.72), (0.18, -0.26, 0.725), (0.21, -0.24, 0.7), (0.26, -0.22, 0.71)], [0.02, 0.04, 0.032, 0.002], red))):
            tongue(b, f"temple{s}{i}", [np.array(p) * (s, 1, 1) for p in P], R, st, "head", f=0.55, face=(0.5 * s, -0.85, 0.2), glow=None)
    for i, (x, y, L, dx, dz, w, st) in enumerate(((0.0, 0.27, 0.15, 0.1, 0.12, 0.045, red), (0.06, 0.24, 0.17, 0.35, -0.02, 0.04, hot), (-0.06, 0.24, 0.17, -0.35, -0.02, 0.04, red), (0.1, 0.17, 0.18, 0.4, -0.12, 0.038, red), (-0.1, 0.17, 0.18, -0.4, -0.12, 0.038, red))):      # and its last points, lifting over the rump
        p = np.array([x, y, 0.555 - 1.5 * x * x]); d = unit(dx, 1, dz); tongue(b, f"last{i}", [p - d * 0.05, p + d * L * 0.3, p + d * L * 0.7 - (0, 0, 0.008), p + d * L + (0, 0, 0.016)], [w * 0.7, w, w * 0.66, 0.0015], st, "body", f=0.5, face=(dx * 0.3, 0, 1), glow=None)
    b.build(voxel=0.0105, smooth=5, band=0.02, wband=0.09, name="mane")


def add_crown(b):
    """The crown: a front rank of orange points with gold hearts rising from the brow round to behind the ears, the middle one
    the tallest, and a rank of dark red ones behind them."""
    c = np.array([0, -0.335, 0.72])
    front = [(0, 0.265, 0.046, -0.03), (36, 0.215, 0.04, 0.34), (68, 0.225, 0.036, 0.62), (128, 0.2, 0.042, 0.8)]
    for i, (a, L, w, lean) in enumerate(front):
        for s in ((1, -1) if a else (1,)):
            q = math.radians(a) * s; o = np.array([math.sin(q), -math.cos(q), 0]); p = c + o * (0.088, 0.096, 0) + (0, 0, 0.022 - 0.012 * (a == 0)); u = unit(*(o * lean + np.array([0, 0.06, 1]))); x = np.cross(u, o)
            P = [p - u * 0.03, p + u * L * 0.25 + o * 0.012, p + u * L * 0.55 + x * 0.012 * s * (a > 0), p + u * L * 0.8 - x * 0.006 * s * (a > 0), p + u * L + o * 0.02 * (a > 0)]
            f = o + np.array([0, 0, 0.15])
            tongue(b, f"point{i}{s}", P, [w * 0.8, w, w * 0.62, w * 0.34, 0.0015], [(0, AMBER), (0.25, "#D8662C"), (0.6, ORANGE), (1, "#9C2A22")], "head", f=0.55, face=f, glow=LIT)
            G = [q_ + o * w * 0.24 for q_ in P[:4]]; tongue(b, f"heart{i}{s}", [G[0], G[1], G[2], G[2] + u * L * 0.16], [w * 0.66, w * 0.5, w * 0.24, 0.0012], [(0, GOLD), (0.6, "#F4B23C"), (1, AMBER)], "head", f=0.62, face=f, glow=LIT)
    for i, (x, y, L, lx, ly) in enumerate(((0.028, 0.02, 0.2, 0.06, 0.12), (-0.03, 0.03, 0.215, -0.12, 0.14), (0.068, 0.035, 0.185, 0.3, 0.2), (-0.068, 0.035, 0.18, -0.3, 0.2), (0.0, 0.075, 0.18, 0.05, 0.4), (0.05, 0.085, 0.165, 0.32, 0.55), (-0.05, 0.085, 0.165, -0.32, 0.55))):
        p = c + (x, y, 0.02); u = unit(lx, ly, 1); w = 0.036
        tongue(b, f"back{i}", [p - u * 0.03, p + u * L * 0.3, p + u * L * 0.62 + (0.01, 0, 0), p + u * L + (0.01 * (-1) ** i, 0.014, 0)], [w, w * 1.05, w * 0.6, 0.0015], [(0, DEEP), (0.4, RED), (0.8, "#B23626"), (1, ORANGE)], "head", f=0.7, face=(0.3, -0.9, 0.2), glow=LIT)
    # the gem of light at its front
    p = c + (0, -0.122, 0.012); r = lambda x, z, y=0: p + np.array([x, y, z])
    b.add("gem", hull([r(0, 0.075, -0.004), r(0.0235, 0.006), r(-0.0235, 0.006), r(0, -0.056, -0.004), r(0, 0.006, -0.026), r(0, 0, 0.03)], merge=0), "#C93A1C", "head", fuse=False, glow=LIT, surface="shell")
    r2 = lambda x, z, y=0: p + np.array([x * 1.5, y + 0.007, z * 1.32]); b.add("gemset", hull([r2(0, 0.075, -0.004), r2(0.0235, 0.006), r2(-0.0235, 0.006), r2(0, -0.056, -0.004), r2(0, 0.006, -0.012), r2(0, 0, 0.03)], merge=0), GOLD, "head", fuse=False, glow=LIT, surface="shell")


def add_bands(b):
    """Two bands of gold fur round each foreleg, and flames of it flicking up behind and outside."""
    for i, (z0, z1, a0, a1, th, up) in enumerate(((0.108, 0.112, 200, -190, 0.02, 0.02), (0.15, 0.215, 150, -200, 0.021, 0.075), (0.2, 0.235, -20, -240, 0.019, 0.07))):
        A = np.radians(np.linspace(a0, a1, 15)); t = np.linspace(0, 1, 15); r = 0.054 + 0.006 * i
        P = [(X + 0.007 + math.cos(a) * (r + 0.05 * max(q - 0.86, 0) / 0.14 * (i > 0)), FY + 0.013 - 0.018 * (i == 0) + math.sin(a) * r * 1.03, z0 + (z1 - z0) * q + up * max(q - 0.72, 0) / 0.28) for a, q in zip(A, t)]
        b.add(f"band{i}", outward(tube(P, th * np.interp(t, [0, 0.1, 0.35, 0.75, 1], [0.1, 0.6, 1, 0.85, 0.06]), seg=9, per=2)), (GOLD, "#F4C24C", GOLD)[i], "leg{s}", fuse=False, mirror=True)
    for i, (a, z, L, w, c) in enumerate(((10, 0.2, 0.085, 0.024, GOLD), (55, 0.205, 0.1, 0.027, "#F4C24C"), (100, 0.2, 0.08, 0.024, GOLD), (-35, 0.195, 0.06, 0.02, "#F4C24C"))):
        q = math.radians(a); o = np.array([math.cos(q), math.sin(q), 0]); p = np.array([X + 0.007, FY + 0.012, z]) + o * 0.056
        b.add(f"flick{i}", lick([p - (0, 0, 0.02), p + o * 0.012 + (0, 0, L * 0.35), p + o * 0.016 + (0, 0, L * 0.7), p + o * 0.042 + (0, 0, L)], [w * 0.7, w, w * 0.6, 0.0015], o, 0.6), c, "leg{s}", fuse=False, mirror=True)


def add_tail(b):
    P = [(0, 0.29, 0.475), (0.012, 0.345, 0.39), (0.045, 0.41, 0.285), (0.1, 0.475, 0.262), (0.145, 0.505, 0.33), (0.145, 0.495, 0.42)]
    b.add("tail", outward(tube(P, [0.04, 0.03, 0.025, 0.0235, 0.0225, 0.0225], seg=14, per=7)), COAT, "tail", fuse=False)
    e = np.array(P[-1]); f = (0.52, -0.85, 0.1)
    red = [(0, ORANGE), (0.3, "#A8322A"), (0.75, "#B8402A"), (1, "#C85A2C")]
    for i, (Q, R, st, fl) in enumerate((([(0, 0, -0.045), (0.006, 0.0, 0.07), (-0.012, -0.006, 0.19), (0.028, 0, 0.29), (0.014, 0.0, 0.375)], [0.024, 0.078, 0.064, 0.032, 0.0015], red, 0.8),
                                        ([(0.01, 0, -0.035), (0.06, 0.012, 0.04), (0.066, 0.01, 0.14), (0.088, 0.016, 0.225)], [0.018, 0.042, 0.03, 0.0015], red, 0.8), ([(-0.01, 0, -0.035), (-0.056, -0.012, 0.03), (-0.082, -0.016, 0.12), (-0.07, -0.014, 0.21)], [0.018, 0.044, 0.032, 0.0015], red, 0.8),
                                        ([(0.0, 0.01, -0.03), (0.012, 0.055, 0.05), (0.0, 0.062, 0.14), (0.02, 0.07, 0.235)], [0.018, 0.04, 0.03, 0.0015], red, 0.8), ([(-0.01, -0.01, -0.03), (-0.035, 0.0, -0.05), (-0.075, 0.0, -0.035)], [0.014, 0.017, 0.0015], red, 0.8), ([(0.01, 0.0, -0.03), (0.045, 0.01, -0.045), (0.085, 0.02, -0.02)], [0.014, 0.017, 0.0015], red, 0.8))):
        tongue(b, f"flame{i}", [e + np.array(q) for q in Q], R, st, "tail", f=fl, face=f, glow=LIT)
    for g in (1, -1):                                                            # its gold heart, on both faces
        o = unit(*f) * 0.05 * g
        tongue(b, f"flameheart{g}", [e + np.array(q) + o * w for q, w in (((0, 0, -0.03), 0.3), ((0.006, 0, 0.055), 1), ((-0.006, 0, 0.13), 1), ((0.014, 0, 0.225), 0.62))], [0.018, 0.047, 0.034, 0.0015], [(0, GOLD), (0.6, "#F4BE40"), (1, AMBER)], "tail", f=0.6, face=f, glow=LIT)


ALMOND = [(-1.12, -0.62), (-0.6, -0.02), (0.0, 0.4), (0.55, 0.62), (1.15, 0.7), (0.85, 0.0), (0.45, -0.6), (-0.1, -0.86), (-0.7, -0.84)]


def blazemonarch(src, out):
    k = Kit(src, coat="fur"); b = Bird(k, 0.776)
    add_body(b); tree = b.skin(0.0095)
    add_face(b, tree); add_crown(b); add_bands(b); add_tail(b)
    b.build(voxel=0.0095, smooth=4, band=0.007, wband=0.05)
    eyes_of(b, tree, H + (0.055, -0.092, 0.006), (0.46, -0.88, 0.05), (0.0315, 0.0255), ALMOND,
            [(None, "#FBE9C2", None), (so.oval(0.56, 0.8, (-0.05, -0.12), n=18), lambda u, v: ramp(v, [(-0.9, "#F09A3C"), (0.1, "#D8662A"), (0.6, "#8C3318")]), None), (so.oval(0.24, 0.42, (-0.05, -0.1), n=14), INK, None), (so.oval(0.14, 0.18, (0.14, 0.12), n=10), "#FFFFFF", None)], INK, brow=(0.15, 0.55), line=0.32, rim=1.26)
    add_mane(b)
    k.export(out)


if __name__ == "__main__":
    blazemonarch(*args())
