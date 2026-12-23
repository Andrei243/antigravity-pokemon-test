# Calderon (No. 2219 of our own, grown from Magcargo) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/calderon.py -- <the export's Calderon.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2219-Calderon.jpg) and its three views: Magcargo's round shell grown
# into a small volcano: a cone of dark stone in buttresses, lava standing in the crater at its top and running down the
# cracks between them, on three strata that drape from the neck down round the back. The slug under it is a long
# puddle of bright orange lava with dark crust cooling on it, its head as wide as its neck, with two horns of stone lit
# at their tips, brows of stone over glowing eyes, a wide sullen mouth and a jowl hanging at each side.
# The skeleton: body (0, 0, 0.11), head (0, -0.035, 0.264), shell (0, 0.142, 0.264).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, lathe, sheet, srgb, inside, smoothstep, unit, spline, on_ell, outward, sibling, args

sl = sibling("slugma")                                      # the line's puddle of lava
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

LAVA, BRIGHT, DEEP, SHADE = "#E8592A", "#FB7A30", "#C2401F", "#A8341A"
CRUST, ROCK, ROCK2, ROCK3 = "#4A3630", "#4B4744", "#3A3533", "#5C5753"
SLAB, SLAB2, BROW = "#5E4E46", "#4C3E38", "#836A5F"
GLOW, HOT, TIP = "#FF8420", "#FFB43C", "#FF9A34"
INK, IRIS, PALE = "#2E100A", "#FF9A2A", "#FFF0B4"

H, HR = np.array([0.0, -0.185, 0.43]), np.array([0.108, 0.105, 0.1])          # the head
CC, FOOT_Z, RIM_Z = np.array([0.0, 0.15, 0.0]), 0.275, 0.605                 # the cone's axis, foot and rim


def jag(th, seed):
    return 0.5 * np.sin(3 * th + seed) + 0.3 * np.sin(5 * th + 2.1 * seed) + 0.2 * np.sin(8 * th + 0.7 * seed)


def add_slug(k):
    sl.puddle(k, "puddle", (0, 0.04, 0.032), 0.235, 0.33, 0.047, "body", colour=LAVA, n=6, amp=0.1)
    k.add("mound", ell((0, 0.09, 0.1), (0.2, 0.27, 0.105)), LAVA, "body")
    k.add("tail", tube([(0.02, 0.3, 0.06), (0.05, 0.38, 0.035), (0.085, 0.445, 0.02)], [0.07, 0.042, 0.017]), LAVA, "body")
    for i, (x, y, r) in enumerate(((0.19, -0.13, 0.045), (-0.19, -0.12, 0.045), (0.215, 0.12, 0.045), (-0.21, 0.16, 0.045), (0.13, 0.32, 0.045), (-0.1, 0.34, 0.05))):
        k.add(f"lump{i}", ell((x * 0.96, y * 0.97, 0.022), (r * 1.7, r * 1.7, r * 0.55)), LAVA, "body")
    # the column, as wide as the head, its breast full
    k.add("breast", ell((0, -0.185, 0.175), (0.128, 0.115, 0.155)), LAVA, "body")
    k.add("neck", tube([(0, -0.1, 0.18), (0, -0.135, 0.3), (0, -0.16, 0.4)], [0.135, 0.112, 0.1], seg=20), LAVA, "head")
    k.add("head", ell(H, HR), LAVA, "head")
    k.add("cheek", ell(H + (0.062, -0.035, -0.045), (0.056, 0.062, 0.05)), LAVA, "head", mirror=True)
    k.add("snout", ell(H + (0, -0.08, -0.022), (0.056, 0.048, 0.038)), LAVA, "head")
    # the jowls: thick drips at the corners of the mouth
    k.add("jowl", tube([H + (0.088, -0.035, -0.055), H + (0.1, -0.05, -0.1), H + (0.1, -0.058, -0.158)], [0.042, 0.038, 0.031]), LAVA, "head", mirror=True)
    # the great lip bowed down at its ends, the lower lip and chin under it
    lip = [H + np.array(p) for p in ((-0.084, -0.082, -0.096), (-0.055, -0.111, -0.07), (0, -0.129, -0.058), (0.055, -0.111, -0.07), (0.084, -0.082, -0.096))]
    k.add("lip", tube(lip, [0.017, 0.0215, 0.0235, 0.0215, 0.017], seg=14), LAVA, "head")
    k.add("chin", ell(H + (0, -0.075, -0.102), (0.066, 0.042, 0.032)), DEEP, "head")
    k.add("mouth", tube([p + np.array([0, -0.0035, -0.021]) for p in lip], [0.0045, 0.0085, 0.0095, 0.0085, 0.0045], seg=10), INK, "head", fuse=False)

    # its colours: the breast and the lip's light bright, the foot of the puddle deep
    k.paint(lambda P: 0.95 * inside(np.hypot(P[:, 0] / 0.085, (P[:, 2] - 0.18) / 0.125) - 1, 0.22) * inside(P[:, 1] + 0.17, 0.02), BRIGHT, on=["breast", "neck"])
    k.paint(lambda P: 0.9 * inside(P[:, 2] - 0.022 - 0.008 * np.sin(11 * np.arctan2(P[:, 0], P[:, 1] - 0.05)), 0.008), DEEP, on=["puddle", "lump", "tail"])
    k.paint(lambda P: 0.8 * inside(np.abs(np.sin(7 * P[:, 0] + 9 * P[:, 1] + 1.2) + 0.7 * np.sin(17 * P[:, 1] - 11 * P[:, 0])) - 0.25, 0.12) * inside(P[:, 2] - 0.13, 0.02) * inside(0.03 - P[:, 2], 0.01), BRIGHT, on=["puddle", "mound", "tail"])
    k.paint(lambda P: 0.75 * inside(np.linalg.norm((P - H - (0, -0.03, 0.085)) / (0.075, 0.06, 0.03), axis=1) - 1, 0.25), BRIGHT, on=["head"])
    for s in (1, -1):                                       # the light on a jowl
        k.paint(lambda P, s=s: 0.8 * inside(np.linalg.norm((P - H - (0.1 * s, -0.085, -0.1)) / (0.02, 0.04, 0.05), axis=1) - 1, 0.3), BRIGHT, on=["jowl"])

    # the crust that cools on it: a ragged skirt under the strata, islands on the flanks and the puddle, spots on the nape
    def skirt(P):
        th = np.arctan2(P[:, 0], P[:, 1] - 0.13)
        low = 0.112 + 0.04 * jag(th, 1.0) + 0.012 * np.sin(11 * th)
        near = inside(-0.115 + 0.018 * np.sin(32 * P[:, 2]) - P[:, 1], 0.0065)
        return inside(low - P[:, 2], 0.0065) * near
    k.paint(skirt, CRUST, on=["mound", "neck", "breast", "puddle", "tail"])
    isle = [((0.19, -0.13, 0.085), 0.05, 0.6), ((-0.19, -0.1, 0.085), 0.05, 0.6), ((0.12, -0.08, 0.25), 0.03, 1.7), ((-0.12, -0.08, 0.25), 0.03, 1.7), ((0.125, -0.13, 0.17), 0.022, 2.0), ((-0.125, -0.13, 0.17), 0.022, 2.0),
            ((0.22, 0.07, 0.055), 0.045, 0.6), ((-0.22, 0.12, 0.055), 0.045, 0.6), ((0.06, 0.38, 0.06), 0.035, 0.7), ((0.1, -0.13, 0.36), 0.016, 1.5), ((-0.1, -0.13, 0.36), 0.016, 1.5), ((0.105, -0.15, 0.41), 0.0125, 1.4),
            ((-0.105, -0.15, 0.41), 0.0125, 1.4), ((0.1, -0.115, 0.455), 0.02, 1.3), ((-0.1, -0.115, 0.455), 0.02, 1.3), ((0.012, -0.215, 0.528), 0.0145, 0.8), ((0.04, -0.205, 0.522), 0.011, 0.8), ((-0.022, -0.185, 0.532), 0.0115, 0.8)]
    def islands(P):
        m = np.zeros(len(P))
        for i, (c, r, tall) in enumerate(isle):
            q = P - np.array(c); a = np.arctan2(q[:, 2] / tall, q[:, 1] + q[:, 0])
            m = np.maximum(m, inside(np.sqrt(q[:, 0] ** 2 + q[:, 1] ** 2 + (q[:, 2] / tall) ** 2) - r * (1 + 0.22 * np.sin(3 * a + i) + 0.12 * np.sin(5 * a + 2 * i)), 0.003))
        return m
    k.paint(islands, CRUST, on=["mound", "neck", "breast", "puddle", "lump", "tail", "head"])


def stratum(rx, ry, zc, tilt, high, deep, seed, cy=0.0):
    """One bed of the rock under the cone: a closed band round it, higher at the neck, its outer edge blunt and uneven."""
    n, prof = 72, [(-1.0, -0.42), (-0.35, -0.5), (0.0, -0.18), (0.0, 0.2), (-0.35, 0.5), (-1.0, 0.42)]
    V, m = [], len(prof)
    for i in range(n):
        th = 2 * math.pi * i / n
        c, s = math.cos(th), math.sin(th)                    # c toward the front (-Y)
        w = 1 + 0.05 * jag(np.array(th), seed) + 0.02 * math.sin(11 * th + seed)
        lift = tilt * (0.5 + 0.5 * c) ** 1.25 + 0.012 * math.sin(4 * th + seed)
        for a, b in prof:
            V.append((s * (rx * w + a * deep), CC[1] + cy - c * (ry * w + a * deep), zc + lift + b * high * (1 + 0.15 * math.sin(5 * th + 2 * seed))))
    F = [[i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j] for i in range(n) for j in range(m)]
    return outward((np.array(V), F))


def add_volcano(k):
    for i, (rx, ry, z, tilt, h, c) in enumerate(((0.214, 0.232, 0.142, 0.1, 0.09, SLAB2), (0.226, 0.24, 0.204, 0.115, 0.088, SLAB), (0.21, 0.222, 0.262, 0.115, 0.085, SLAB2))):
        k.add(f"bed{i}", stratum(rx, ry, z, tilt, h, 0.17, 1.3 + 2.2 * i), c, "shell", fuse=False, surface="shell")
    # the heart of it, alight, seen in the cracks between the buttresses
    from sculptkit import lathe
    k.add("heart", lathe(CC, (0, 0, 1), [(0, 0.2), (0.19, 0.24), (0.165, 0.32), (0.125, 0.43), (0.107, 0.54), (0.098, 0.566), (0.055, 0.58), (0, 0.584)], seg=36), GLOW, "shell", fuse=False, glow=GLOW)
    k.add("pool", ell(CC + (0.004, -0.012, 0.578), (0.05, 0.045, 0.017), sub=3), HOT, "shell", fuse=False, glow=HOT)
    rs = np.random.RandomState(11)
    n = 13
    cut = np.cumsum(np.array([1.0, 0.8, 1.15, 0.9, 1.1, 0.75, 1.1, 0.95, 1.2, 0.8, 1.05, 0.9, 1.0])); cut = 2 * math.pi * cut / cut[-1] + 0.3
    for i in range(n):
        a0, a1 = cut[i - 1] - (2 * math.pi if i == 0 else 0), cut[i]
        mid = (a0 + a1) / 2; notch = math.cos(mid - 0.6)     # the rim is lower where the front camera looks in, and behind
        top = RIM_Z + 0.008 - 0.05 * max(notch, 0) - 0.03 * max(-notch, 0) ** 2 + 0.018 * rs.rand()
        foot = FOOT_Z + 0.06 * (0.5 + 0.5 * math.cos(mid)) + 0.04 * rs.rand() - 0.03
        def at(a, r, z):
            return CC + np.array([math.sin(a) * r, -math.cos(a) * r * 1.05, z])
        pts = []
        gap = 0.035 + 0.03 * rs.rand()
        for z, r, g in ((top, 0.121, gap * 1.3), (top - 0.07, 0.139, gap * 1.1), (top - 0.16, 0.172, gap * 0.4), (foot, 0.238, -0.03)):
            wob = 1 + 0.05 * (rs.rand() - 0.5)
            m1 = mid + (a1 - a0) * 0.22 * (rs.rand() - 0.5)
            pts += [at(a0 + g, r * 0.965 * wob, z + 0.008 * rs.rand()), at(m1, r * 1.05 * wob, z + 0.012 * rs.rand()), at(a1 - g, r * 0.965 * wob, z)]
            inn = max(r - 0.05, 0.078)
            pts += [at(a0 + g, inn, z), at(a1 - g, inn, z)]
        k.add(f"stone{i}", hull(np.array(pts), merge=6), (ROCK, ROCK2, ROCK, ROCK3)[i % 4] if i % 5 else ROCK2, "shell", fuse=False, surface="shell")
        if i % 3 != 1:                                      # a crag standing out of its face
            z = 0.4 + 0.1 * rs.rand(); r = 0.2 - 0.3 * (z - 0.4); o = unit(math.sin(mid), -math.cos(mid), 0); t = np.array([-o[1], o[0], 0]); q = at(mid - 0.05, r, z)
            w, h = 0.03 + 0.014 * rs.rand(), 0.05 + 0.03 * rs.rand()
            k.add(f"crag{i}", hull(np.array([q + o * 0.004 - t * w * 0.7 - (0, 0, h), q + o * 0.0 + t * w - (0, 0, h * 0.8), q + o * 0.012 + t * w * 0.3 - (0, 0, h * 0.2), q - o * 0.022 + t * w * 0.7 + (0, 0, h * 0.6), q - o * 0.026 - t * w * 0.4 + (0, 0, h), q - o * 0.05 - (0, 0, h), q - o * 0.06 + (0, 0, h * 0.5)])),
                  (ROCK3, ROCK2)[i % 2], "shell", fuse=False, surface="shell")
        # a slab fallen against its foot, so the foot of the cone is not one line
        if i % 2 == 0:
            q = at(mid + 0.12, 0.222, foot + 0.03)
            o = unit(math.sin(mid), -math.cos(mid), 0); t = np.array([-o[1], o[0], 0])
            hgt, wd = 0.075 + 0.05 * rs.rand(), 0.05 + 0.02 * rs.rand()
            k.add(f"scree{i}", hull(np.array([q + t * wd - (0, 0, 0.04), q - t * wd - (0, 0, 0.05), q + o * 0.024 - (0, 0, 0.045), q + t * wd * 0.6 + (0, 0, hgt * 0.5) - o * 0.02, q - t * wd * 0.5 + (0, 0, hgt) - o * 0.05, q + o * 0.004 + (0, 0, hgt * 0.3), q - o * 0.08, q - o * 0.08 - (0, 0, 0.04)])),
                  (ROCK3, ROCK)[i % 4 // 2], "shell", fuse=False, surface="shell")


def add_veins(k):
    """Lava that has run from the rim down the cone and forked on its way, laid on the stones themselves."""
    V, F = [], []
    for p in k.parts:
        if p["name"].startswith(("stone", "scree", "crag")):
            F += [[i + len(V) for i in f] for f in p["F"]]; V += p["V"].tolist()
    tree = BVHTree.FromPolygons(V, F)
    def run(name, a0, z0, steps, r0, r1):
        L = []
        for da, dz in steps:
            a = a0 + da; R = []
            for b in (a - 0.07, a, a + 0.07):                 # over a crack it bridges from stone to stone
                d = np.array([math.sin(b), -math.cos(b), 0])
                q = tree.ray_cast(Vector(CC + d * 0.5 + (0, 0, z0 - dz)), Vector(-d))
                R.append(0 if q[0] is None else 0.5 - q[3])
            L.append(CC + np.array([math.sin(a), -math.cos(a), 0]) * (max(R[1], max(R) - 0.012) + 0.001) + (0, 0, z0 - dz))
        L = np.array(L)
        k.add(name, outward(tube(L, np.linspace(r0, r1, len(L)), seg=8, per=2)), GLOW, "shell", fuse=False, glow=GLOW)
    for i, (a, L, w) in enumerate(((0.75, 0.2, 0.012), (-0.35, 0.13, 0.009), (1.75, 0.17, 0.0105), (2.75, 0.2, 0.012), (3.75, 0.13, 0.009), (4.6, 0.19, 0.0105))):
        s = 1 if i % 2 else -1
        t = np.linspace(0, 1, 9)
        way = 0.05 * s * np.sin(7 * t) + 0.06 * s * t
        run(f"vein{i}", a, 0.572, list(zip(way, L * t)), w, 0.0035)
        run(f"fork{i}", a, 0.572, [(way[4] - s * 0.17 * u, L * (0.5 + 0.42 * u)) for u in np.linspace(0, 1, 5)], w * 0.62, 0.003)


def add_smoke(k):
    """One short curl of smoke leaning back off the crater, puffs on alternate sides fused into it."""
    P = spline([CC + p for p in ((0.0, 0.055, 0.585), (-0.03, 0.075, 0.625), (0.0, 0.115, 0.65), (-0.02, 0.165, 0.668), (0.01, 0.21, 0.688))], n=9)
    k.add("smoke", tube(P, np.linspace(0.03, 0.01, 9), seg=12), "#83726C", "shell")
    for i, (j, dx, dz, r) in enumerate(((1, 0.022, 0.0, 0.03), (3, -0.02, 0.008, 0.029), (5, 0.018, 0.0, 0.023), (6, -0.014, 0.004, 0.018))):
        k.add(f"puff{i}", ell(P[j] + (dx, 0, dz), (r, r, r * 0.85), sub=3), ("#83726C", "#94847E")[i % 2], "shell")
    k.build(voxel=0.006, smooth=3, name="smoke")


def horn(k, s):
    P = [H + np.array(p) * (s, 1, 1) for p in ((0.055, 0.02, 0.07), (0.082, 0.025, 0.12), (0.104, 0.022, 0.17), (0.124, 0.012, 0.232))]
    R = (0.038, 0.034, 0.025, 0.0045)
    def ring(p, r, turn, m=7):
        return [p + np.array([math.cos(a), math.sin(a) * 0.8, 0.25 * math.sin(2 * a)]) * r for a in np.linspace(0, 2 * math.pi, m, endpoint=False) + turn]
    k.add(f"horn{s}a", hull(np.array(ring(P[0], R[0] * 1.1, 0.2) + ring(P[1] - (0, 0, 0.012), R[1], 0.7) + ring(P[1] + (0.004 * s, 0, 0.02), R[1] * 0.7, 0.1)), merge=8), ROCK3, "head", fuse=False, surface="shell")
    k.add(f"horn{s}b", hull(np.array(ring(P[0] + (0.01 * s, 0, 0.02), R[1] * 1.02, 0.5) + ring((P[1] + P[2]) / 2 + (0, 0, 0.0), R[2] * 1.16, 0.9) + ring(P[2] - (0, 0, 0.003), R[2] * 0.85, 0.2)), merge=8), ROCK, "head", fuse=False, surface="shell")
    k.add(f"horntip{s}", hull(np.array(ring(P[1] + (0, 0, 0.02), R[2] * 0.9, 0.5) + ring(P[2] + (0, 0, 0.012), R[2] * 0.8, 1.0) + ring(P[3], R[3], 0.0)), merge=8), TIP, "head", fuse=False, glow=TIP)
    # a splinter of stone that runs up into the light
    k.add(f"splint{s}", hull(np.array(ring(P[1] + (0.012 * s, 0.002, 0.01), 0.021, 0.0) + [P[2] + (0.016 * s, 0.004, 0.02)]), merge=5), ROCK3, "head", fuse=False, surface="shell")


def add_face(k):
    for s in (1, -1):
        horn(k, s)
        m = np.array([s, 1, 1.0])
        # the brow: one heavy stone, low at the nose
        q = [(0.017, -0.117, 0.024), (0.02, -0.112, 0.052), (0.05, -0.1, 0.076), (0.092, -0.07, 0.077), (0.114, -0.034, 0.058), (0.1, -0.058, 0.034), (0.055, -0.1, 0.027),
             (0.022, -0.128, 0.036), (0.055, -0.118, 0.052), (0.092, -0.084, 0.055), (0.05, -0.06, 0.06), (0.09, -0.03, 0.055), (0.03, -0.07, 0.04)]
        k.add(f"brow{s}", hull(np.array([H + np.array(p) * m for p in q]), merge=7), BROW, "head", fuse=False, surface="shell")
        k.add(f"nostril{s}", ell(H + np.array([0.017, -0.1265, -0.018]) * m, (0.0065, 0.004, 0.0042), sub=2), SHADE, "head", fuse=False)


EYE = [(-1.0, -0.2), (-0.62, 0.3), (0.0, 0.72), (0.6, 0.95), (1.0, 0.6), (0.95, -0.1), (0.55, -0.72), (0.0, -0.92), (-0.6, -0.75)]


def eye(u, v):
    c = np.tile(srgb(IRIS), (len(u), 1))
    c[(u + 0.05) ** 2 + (v + 0.05) ** 2 < 0.42 ** 2] = srgb("#FFD060")
    c[(u + 0.05) ** 2 + (v + 0.05) ** 2 < 0.24 ** 2] = srgb(PALE)
    return c


def add_eyes(k):
    n = unit(0.42, -0.9, 0.04)
    p = np.array([0.055, H[1] - 0.09, H[2] + 0.004])
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0026), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.032, 0.027), EYE, eye, LAVA, INK, rimwide=1.36, rings=24, segs=72))


def calderon(src, out):
    k = Kit(src, coat="scales")
    add_slug(k)
    add_volcano(k)
    add_veins(k)
    add_face(k)
    k.build(voxel=0.0068, smooth=3, wband=0.05)
    add_eyes(k)
    add_smoke(k)
    k.export(out)


if __name__ == "__main__":
    calderon(*args())
