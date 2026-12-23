# Musadon (No. 2357 of our own, grown from Tropius) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/musadon.py -- <the export's Musadon.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2357-Musadon.jpg): Tropius grown into a dragon that is an orchard: a
# deep green body on four legs like trunks, brown bark from the knee down; a thick pale-bellied neck held up and a
# calm long head under a crest of young sprays; a bunch of golden fruit hanging at each side of the jaw where there
# was one; the four fronds of its back grown into two wings, a bare limb each with a canopy of torn banana leaves; a
# mantle of leaves lying over neck, shoulders, thighs and back, and a long tail that comes round to a fan of them.
# The joints: body (0, 0.044, 0.378), head (0, -0.297, 0.85), wings (+-0.094, 0.022, 0.525), tail (0, 0.33, 0.346), legs
# (+-0.136, -0.132, 0.231), hinds (+-0.136, 0.22, 0.231).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, lathe, srgb, inside, smoothstep, unit, spline, outward, axes, sibling, args

gl, ca = sibling("glacirune"), sibling("carillone")
Bird, vane, ramp, steady, stroke = gl.Bird, gl.vane, gl.ramp, gl.steady, ca.stroke
lay_eyes, cutout, caster = sibling("pincerex").lay_eyes, sibling("totemsight").cutout, sibling("cerberhound").caster

BODY, SKIN, BELLY, SEAM = "#3C6C50", "#5A8A62", "#93B186", "#5E8260"
LEAF, LEAF_DK, LEAF_LT, YOUNG, YOUNG_DK, RIB = "#4B8C3E", "#35692F", "#69AA4C", "#8CCB55", "#5E9C3C", "#A6D47C"
BARK, BARK_DK, CLAW = "#6C634A", "#494433", "#2D302C"
FRUIT, FRUIT_LT, FRUIT_DK, STEM = "#E8A838", "#F6C95A", "#B87426", "#6E9A44"
INK, EYE, EYE_DK = "#1C241C", "#D6DC5E", "#8E9A34"

LEGS = (("fore", "leg", -0.135, 0.0), ("hind", "hind", 0.225, 0.02))
NECK = [(0, -0.17, 0.44), (0, -0.215, 0.56), (0, -0.24, 0.68), (0, -0.252, 0.78), (0, -0.275, 0.86)]
NECKR = [0.165, 0.135, 0.105, 0.085, 0.074]


def petal(b, name, p, d, n, L, w, stops, bone, curl=0.1, thick=0.011, mirror=False, shape=(0.42, 0.95, 1.0, 0.7, 0.03), sway=0.0, m=6):
    """A leaf from p along d, its face looking along n: a ridge down its middle, one half in its own shade, colours
    running to its tip, which lifts by curl of its length."""
    p, d, n = np.array(p, float), unit(*d), np.array(n, float); n = unit(*(n - d * (n @ d))); s = np.cross(n, d)
    P = spline([p, p + d * L * 0.3 + n * L * 0.05 + s * L * sway * 0.6, p + d * L * 0.65 + n * L * (0.05 + curl * 0.35) + s * L * sway, p + d * L + n * L * curl], n=m)
    W = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(shape)), shape) * w / 2
    (V, F), t, u, f = vane(P, W, W, n, thick)
    b.add(name, (V, F), None, bone, tint=ramp(t, stops) * np.where(u < -0.5, 0.84, 1.0)[:, None], fuse=False, mirror=mirror, surface="leaf")


def torn(b, name, p, d, n, L, w, bone, tone=1.0, droop=0.14, cuts=5, mirror=True, phase=0.0, sway=0.0, colours=(LEAF_DK, LEAF, LEAF_LT)):
    """A banana leaf: broad, its edges split into tongues that point to its tip, a rib down its middle; it falls by droop
    of its length. Its two halves are cut out of step and have a shade each."""
    p, d, n = np.array(p, float), unit(*d), np.array(n, float); n = unit(*(n - d * (n @ d))); s = np.cross(n, d); g = np.array([0, 0, -1.0])
    P0 = spline([p, p + d * L * 0.33 + g * L * droop * 0.08 + s * L * sway, p + d * L * 0.68 + g * L * droop * 0.42 + s * L * sway * 0.6, p + d * L + g * L * droop], n=60)
    T = [0.0, 0.05]
    A, B = [(0.3 + 0.62 * (i + 0.5) / cuts) + phase * 0.03 for i in range(cuts)], [(0.3 + 0.62 * i / cuts) + phase * 0.03 for i in range(cuts)]
    T = np.array(sorted([0.0, 0.06, 0.13] + [x for q in A + B for x in (q - 0.0015, q + 0.0015)] + list(np.linspace(0.2, 1.0, 7))))
    env = lambda t: np.interp(t, [0, 0.06, 0.16, 0.34, 0.6, 0.82, 0.94, 1.0], [0.1, 0.2, 0.62, 0.95, 1.0, 0.74, 0.42, 0.03])
    def half(C):
        q = np.zeros(len(T))
        for i, t in enumerate(T):
            last = max([c for c in C if c < t], default=None); nxt = min([c for c in C if c >= t], default=1.0)
            k = 1.0 if last is None or last > 0.9 else 0.6 + 0.4 * np.clip((t - last) / max(nxt - last, 0.03), 0, 1) ** 0.8
            q[i] = env(t) * k
        return q * w / 2
    P = np.stack([np.interp(T, np.linspace(0, 1, 60), P0[:, c]) for c in range(3)], 1)
    (V, F), t, u, f = vane(P, half(A), half(B), n, 0.013)
    C = ramp(t, [(0, colours[0]), (0.4, colours[1]), (1, colours[2])]) * tone * np.where(u < -0.5, 0.72, 1.0)[:, None]
    b.add(name, (V, F), None, bone, tint=C, fuse=False, mirror=mirror, surface="leaf")
    b.add(name + "rib", outward(tube(P0[:52:5], np.linspace(0.0105, 0.0075, 11), seg=5, per=1)), srgb(RIB) * tone, bone, fuse=False, mirror=mirror, surface="leaf")


def add_body(b):
    b.add("trunk", ell((0, 0.05, 0.36), (0.195, 0.28, 0.195)), BODY, "body")
    b.add("chest", ell((0, -0.13, 0.39), (0.185, 0.17, 0.2)), BODY, "body")
    b.add("rump", ell((0, 0.21, 0.355), (0.18, 0.16, 0.18)), BODY, "body")
    b.add("necklow", tube(NECK[:4], NECKR[:4]), BODY, "body")
    b.add("neckhigh", tube(NECK[3:], NECKR[3:]), BODY, "head")
    for name, bone, y, out_ in LEGS:
        x = 0.142 + out_ * 0.5
        b.add(name + "mass", ell((x - 0.002, y, 0.315), (0.098, 0.118, 0.15)), BODY, bone + "{s}", mirror=True)
        b.add(name + "leg", tube([(x + 0.012, y + (0.02 if name == "hind" else 0.01), 0.25), (x + 0.02, y + (0.035 if name == "hind" else 0.012), 0.16), (x + 0.022, y + 0.002, 0.08), (x + 0.022, y - 0.008, 0.052)], [0.088, 0.077, 0.074, 0.08]), BODY, bone + "{s}", mirror=True)
        b.add(name + "foot", ell((x + 0.022, y - 0.036, 0.036), (0.084, 0.092, 0.038)), BODY, bone + "{s}", mirror=True)
        for i, a in enumerate((-38, -13, 13, 38)):
            q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); c = np.array([x + 0.022, y - 0.036, 0.03]) + d * np.array([0.078, 0.086, 0])
            b.add(f"{name}toe{i}", ell(c - d * 0.008 + (0, 0, 0.0), (0.021, 0.024, 0.024)), BODY, bone + "{s}", mirror=True)
            b.add(f"{name}claw{i}", outward(tube([c + d * 0.004 + (0, 0, 0.006), c + d * 0.026 + (0, 0, 0.0), c + d * 0.044 + (0, 0, -0.018)], [0.0145, 0.0115, 0.003], seg=8, per=3)), CLAW, bone + "{s}", fuse=False, mirror=True, surface="shell")
    b.paint(lambda P: 1 - smoothstep(0.145, 0.195, P[:, 2] + 0.012 * np.sin(np.arctan2(P[:, 0], P[:, 1] % 0.36 - 0.18) * 9)), BARK, on=["fore", "hind"])
    # the pale front of the neck, broadening down the breast and running back under the belly
    def front(P):
        c = np.interp(P[:, 2], [q[2] for q in NECK], [q[1] for q in NECK]); w = np.interp(P[:, 2], [0.28, 0.42, 0.56, 0.7, 0.82], [0.1, 0.118, 0.096, 0.072, 0.058])
        return inside(np.abs(P[:, 0]) - w, 0.004) * inside(P[:, 1] - c - 0.01, 0.01) * inside(0.2 - P[:, 2], 0.02)
    b.paint(front, BELLY, on=["neck", "chest"])
    b.paint(lambda P: inside(np.abs(P[:, 0]) - 0.115, 0.006) * inside(P[:, 2] - 0.235, 0.006), BELLY, on=["trunk", "chest", "rump"])


TAIL = [(0, 0.29, 0.36), (0.006, 0.4, 0.31), (0.045, 0.505, 0.215), (0.13, 0.575, 0.125), (0.235, 0.555, 0.082), (0.295, 0.475, 0.078)]
TAILR = [0.13, 0.098, 0.074, 0.058, 0.044, 0.03]


def add_tail(b):
    b.add("tail", tube(TAIL, TAILR), BODY, "tail")
    e = np.array(TAIL[-1])
    for i, (a, L, lift) in enumerate(((-66, 0.13, 0.42), (-40, 0.17, 0.3), (-16, 0.2, 0.2), (8, 0.21, 0.13), (32, 0.19, 0.22), (58, 0.15, 0.36), (84, 0.1, 0.5))):
        q = math.radians(a - 62); d = np.array([math.cos(q), math.sin(q), lift + 0.22])
        petal(b, f"tailleaf{i}", e + (0, 0.012, 0.004 + 0.004 * (i % 2)), d, (0.42, -0.62, 0.66), L, 0.088, [(0, LEAF_DK), (0.45, LEAF), (1, LEAF_LT)], "tail", curl=-0.12, shape=(0.3, 0.9, 1.0, 0.66, 0.03))


def add_head(b):
    b.add("skull", ell((0, -0.318, 0.885), (0.081, 0.092, 0.068)), SKIN, "head")
    b.add("snout", tube([(0, -0.35, 0.875), (0, -0.425, 0.86), (0, -0.492, 0.852)], [0.063, 0.053, 0.042]), SKIN, "head")
    b.add("jaw", tube([(0, -0.31, 0.843), (0, -0.4, 0.832), (0, -0.472, 0.831)], [0.056, 0.046, 0.033]), BELLY, "head")
    b.add("cheek", ell((0.045, -0.315, 0.86), (0.042, 0.05, 0.04)), SKIN, "head", mirror=True)
    b.add("brow", tube([(0.034, -0.408, 0.908), (0.056, -0.366, 0.934), (0.075, -0.315, 0.94), (0.086, -0.268, 0.95)], [0.012, 0.0175, 0.0175, 0.008]), SKIN, "head", mirror=True)
    b.add("nose", ell((0.02, -0.505, 0.877), (0.015, 0.018, 0.012)), SKIN, "head", mirror=True)
    for i, (p, d, L) in enumerate((((0.08, -0.262, 0.862), (0.75, 0.62, -0.12), 0.045), ((0.076, -0.268, 0.836), (0.6, 0.6, -0.5), 0.036), ((0.074, -0.262, 0.905), (0.62, 0.75, 0.2), 0.05))):
        d = unit(*d); p = np.array(p)
        b.add(f"cheekspur{i}", outward(tube([p - d * 0.012, p + d * L * 0.5, p + d * L], [0.0135, 0.0095, 0.002], seg=7, per=3)), SKIN, "head", fuse=False, mirror=True, surface="scales")


def face(b, tree):
    P = []
    for a in np.linspace(-1, 1, 41):                                            # the mouth: along the muzzle and up into the cheek
        y = -0.53 + 0.222 * abs(a) ** 1.5; s = np.sign(a) if a else 1.0
        if abs(a) < 0.3:
            t = a / 0.3 * math.radians(80); d = np.array([math.sin(t), -math.cos(t), 0]); o = np.array([0, -0.468, 0.846])
        else:
            d = np.array([s, 0, 0]); o = np.array([0, -0.468 + (abs(a) - 0.3) / 0.7 * 0.158, 0.846 - 0.007 * math.sin((abs(a) - 0.3) / 0.7 * 4.6) + 0.018 * max(abs(a) - 0.8, 0) / 0.2])
        h = tree.ray_cast(Vector(o + d * 0.2), Vector(-d))[0]; P.append(np.array(h))
    b.add("mouth", outward(tube(P, [0.002] + [0.0044] * 39 + [0.002], seg=6, per=1)), "#26402E", "head", fuse=False)
    for s in (1, -1):
        n = unit(s * 0.7, -0.6, 0.35); h = tree.ray_cast(Vector(np.array([s * 0.022, -0.512, 0.876]) + n * 0.1), Vector(-n))[0]
        b.add(f"nostril{s}", ell(np.array(h), (0.006, 0.0085, 0.005), sub=2), INK, "head", fuse=False)
    # the breast's broad plates
    at = caster(tree, lambda u, v: (np.array([u, -0.9, v]), np.array([0, 1.0, 0])))
    for i, z in enumerate((0.79, 0.742, 0.692, 0.64, 0.585, 0.528, 0.47, 0.41, 0.35)):
        w = np.interp(z, [0.28, 0.42, 0.56, 0.7, 0.82], [0.1, 0.118, 0.096, 0.072, 0.058]) * 0.93
        b.add(f"plate{i}", cutout(at, stroke([(-w, z + 0.02), (-w * 0.5, z + 0.004), (0, z - 0.004), (w * 0.5, z + 0.004), (w, z + 0.02)], [0.004, 0.0075, 0.0085, 0.0075, 0.004], n=14), 0.002, sunk=0.006, fine=0.02), SEAM, "head" if z > 0.76 else "body", fuse=False)
    # cracks in the bark
    for name, bone, y, o in LEGS:
        x = 0.164 + o * 0.5
        for s, side in ((1, "R"), (-1, "L")):
            for j, a in enumerate((25, 62, 105, 150)):
                t = math.radians(a); d = np.array([s * math.sin(t), -math.cos(t), 0]); c = np.array([s * x, y, 0]); q = np.cross((0, 0, 1.0), d)
                f = caster(tree, lambda u, v, c=c, d=d, q=q: (c + d * 0.15 + q * u + np.array([0, 0, v]), -d))
                b.add(f"{name}crack{side}{j}", cutout(f, stroke([(0.004, 0.158 - 0.012 * (j % 2)), (-0.005, 0.125), (0.004, 0.095), (-0.003, 0.07)], [0.002, 0.008, 0.007, 0.002], n=9), 0.0018, sunk=0.006, fine=0.03), BARK_DK, bone + side, fuse=False)


def mantle(b, tree):
    """The leaves that lie over it, each row over the next: the shoulders, the thighs, the ridge of the back and tail and
    the mane down the neck. Every root is found on the skin, every leaf lies back along it."""
    n_ = [0]
    def lay(o, d, along, L, w, bone, lift=0.1, tone=0, curl=0.06, mirror=True):
        h = tree.ray_cast(Vector(o), Vector(unit(*d)))
        if h[0] is None or (abs(o[0]) > 0.4 and h[0][0] < 0.09) or np.dot(np.array(h[1]), d) > 0:     # past the breast's edge, or from within
            return
        p, nr = np.array(h[0]), np.array(h[1]); a = np.array(along, float); a = unit(*(a - nr * (a @ nr)))
        st = ([(0, LEAF_DK), (0.5, LEAF), (1, LEAF_LT)], [(0, LEAF_DK), (0.6, LEAF_DK), (1, LEAF)], [(0, LEAF), (0.5, LEAF_LT), (1, YOUNG)])[tone]
        n_[0] += 1; petal(b, f"mantle{n_[0]}", p - a * L * 0.08 - nr * 0.004, a + nr * lift, nr, L, w, st, bone, curl=curl, mirror=mirror)
    # shoulders and thighs: rows from the lowest up, so that the upper ones lie over them
    for y0, bone, rows in ((-0.135, "leg{s}", ((0.29, 5, 0.052, 0.115, 0.066, 1), (0.36, 5, 0.054, 0.135, 0.076, 0), (0.43, 4, 0.062, 0.165, 0.094, 0), (0.49, 3, 0.07, 0.19, 0.115, 2))),
                           (0.225, "hind{s}", ((0.29, 5, 0.052, 0.115, 0.066, 1), (0.355, 5, 0.054, 0.135, 0.076, 0), (0.42, 4, 0.062, 0.16, 0.09, 0), (0.48, 3, 0.07, 0.17, 0.1, 0)))):
        for z, k, gap, L, w, tone in rows:
            for i in range(k):
                y = y0 + (i - (k - 1) / 2) * gap
                lay((0.5, y, z), (-1, 0, -0.18), (0.25, 0.16 + (y - y0) * 1.6, -1), L * (1 + 0.08 * math.sin(i * 2.3 + z * 40)), w, bone if z < 0.42 else "body", tone=tone if (i + k) % 3 else min(tone, 1), lift=0.12)
    # flank, between them
    for i, (y, z, L) in enumerate(((0.045, 0.4, 0.13), (0.1, 0.42, 0.13), (0.02, 0.45, 0.14), (0.075, 0.47, 0.15))):
        lay((0.5, y, z), (-1, 0, -0.1), (0.1, 0.8, -0.8), L, 0.08, "body", tone=1 if i < 2 else 0)
    # the ridge: pairs down the back on to the tail
    for i, y in enumerate(np.linspace(-0.06, 0.3, 7)):
        lay((0.05, y, 1.0), (0, 0, -1), (0.42, 1, 0), 0.13, 0.082, "body", tone=(i % 2) * 2, lift=0.16)
        lay((0.115, y + 0.02, 1.0), (0, 0, -1), (0.7, 1, 0), 0.13, 0.08, "body", tone=i % 2, lift=0.14)
    C = spline(TAIL, n=60); T = np.gradient(C, axis=0)
    for i, j in enumerate(range(8, 54, 5)):
        t = unit(*T[j]); up = unit(*(np.array([0, 0, 1.0]) - t * t[2])); s = np.cross(t, up)
        for g in (-1, 0, 1):
            d = unit(*(up + s * g * 0.75)); lay(C[j] + d * 0.3, -d, t + s * g * 0.35, 0.1 - 0.004 * i, 0.062 - 0.0025 * i, "tail", tone=(i + g) % 2, lift=0.18, mirror=False)
    # the mane down the back and sides of the neck, from its foot up
    N = spline(NECK, n=40)
    for i, j in enumerate(range(3, 40, 4)):
        c = N[j]; bone = "head" if c[2] > 0.72 else "body"; big = 1.12 - 0.035 * i
        for a in (180, 146, 112) if i % 2 else (163, 129, 100 if i < 4 else 118):
            t = math.radians(a); d = np.array([math.sin(t), -math.cos(t), 0.0]); lay(c + d * 0.4, -d, (d[0] * 0.3, d[1] * 0.3 + 0.12, -1), 0.125 * big, 0.074 * big, bone, tone=(0, 1, 0, 2)[(i + a) % 4], lift=0.17, mirror=a != 180)


def add_wings(b):
    """A bare limb up from the shoulder to its elbow and a finger on from it, the leaves of the canopy springing from both."""
    R, E = np.array([0.1, 0.03, 0.5]), np.array([0.185, 0.08, 0.8])
    M = np.array([0.215, 0.03, 0.665])
    b.add("limb", outward(tube([R, M - (0.02, 0, 0.03), M + (0.004, 0.006, 0.03), E], [0.047, 0.035, 0.028, 0.026], seg=12, per=5)), SKIN, "wing{s}", fuse=False, mirror=True)
    b.add("elbow", ell(E + (0, 0, 0.004), (0.029, 0.029, 0.031), sub=2), SKIN, "wing{s}", fuse=False, mirror=True)
    F = E + unit(0.92, 0.36, 0.06) * 0.14
    b.add("finger", outward(tube([E, (E + F) / 2 + (0, 0, 0.014), F], [0.024, 0.018, 0.009], seg=10, per=4)), SKIN, "wing{s}", fuse=False, mirror=True)
    b.add("thumb", outward(tube([E + (0, 0, 0.018), E + (-0.012, -0.018, 0.045), E + (-0.012, -0.02, 0.066)], [0.014, 0.009, 0.002], seg=8, per=3)), CLAW, "wing{s}", fuse=False, mirror=True, surface="shell")
    n = np.array([0.24, -0.93, 0.28]); w0 = math.radians(-15)
    fore = lambda d: (d[0] * math.cos(w0) - d[1] * math.sin(w0), d[0] * math.sin(w0) + d[1] * math.cos(w0), d[2])      # the canopy's plane, turned toward the front camera
    # the inner leaves first, darker, behind the rest
    for i, (p, d, L, w, tone) in enumerate((((0.15, 0.07, 0.6), (0.5, 0.86, -0.12), 0.3, 0.15, 0.78), ((0.17, 0.07, 0.65), (0.72, 0.7, -0.42), 0.32, 0.16, 0.8), ((0.17, 0.08, 0.7), (0.3, 0.9, 0.22), 0.3, 0.15, 0.82), ((0.19, 0.09, 0.75), (0.62, 0.75, -0.1), 0.36, 0.17, 0.84))):
        torn(b, f"inner{i}", p, fore(d), n + (0, 0.0, 0.1), L, w, "wing{s}", tone=tone * 0.8, cuts=3, phase=i % 3 - 1)
    W = (((0.0, 0.8, 0.84), 0.25, 0.1, 0.0, 0.04, 0.72), ((0.2, 0.74, 0.7), 0.31, 0.118, 0.05, 0.05, 1.04), ((0.42, 0.68, 0.52), 0.35, 0.122, 0.2, 0.08, 0.76), ((0.6, 0.62, 0.28), 0.355, 0.125, 0.4, 0.12, 1.08),
         ((0.66, 0.54, -0.04), 0.365, 0.128, 0.7, 0.16, 0.8), ((0.62, 0.44, -0.5), 0.425, 0.135, 0.8, 0.16, 1.14), ((0.4, 0.42, -0.84), 0.42, 0.125, 0.62, 0.06, 0.74), ((0.2, 0.46, -0.96), 0.37, 0.115, 0.25, 0.03, 0.98))
    for i, (d, L, w, at, droop, tone) in enumerate(W):
        p = E + (F - E) * at + np.array([0, 0.004 * (i % 3), 0.0])
        torn(b, f"canopy{i}", p, fore(d), n + (0.03 * math.sin(i * 2), 0, 0.12 * math.cos(i * 1.7)), L, w, "wing{s}", tone=tone, droop=droop, cuts=4 if L > 0.33 else 3, phase=(i % 3) - 1, sway=0.03)


def crest(b):
    """Young sprays: a stem each with pairs of small bright leaves, springing from the crown and swept back."""
    S = [((0.0, -0.325, 0.945), (0.0, 0.55, 0.9), 0.135, 0), ((0.044, -0.31, 0.945), (0.5, 0.62, 0.72), 0.165, 1), ((0.0, -0.275, 0.95), (0.0, 0.95, 0.6), 0.2, 0),
         ((0.056, -0.27, 0.935), (0.62, 0.86, 0.36), 0.195, 1), ((0.03, -0.25, 0.935), (0.24, 1.0, 0.24), 0.2, 1), ((0.066, -0.255, 0.9), (0.7, 0.85, -0.08), 0.17, 1)]
    for i, (p, d, L, pair) in enumerate(S):
        p, d = np.array(p, float), unit(*d); up = unit(*(np.array([0, 0, 1.0]) - d * d[2])); s = np.cross(d, up)
        if abs(d[2]) > 0.9:
            s = np.array([1.0, 0, 0]); up = np.cross(s, d)
        Q = spline([p - d * 0.02, p + d * L * 0.5 + up * L * 0.05, p + d * L - up * L * 0.06], n=12)
        b.add(f"spray{i}", outward(tube(Q, np.linspace(0.0065, 0.003, 12), seg=6, per=1)), YOUNG_DK, "head", fuse=False, mirror=bool(pair), surface="leaf")
        face_ = up * 0.75 + np.array([0.35, -0.7, 0.2])
        for j, k in enumerate((4, 6, 9)):
            for g in (-1, 1):
                petal(b, f"sprig{i}{j}{g}", Q[k], d * 0.85 + s * g * 0.75 + up * 0.12, face_, 0.064 - 0.006 * j, 0.0265, [(0, YOUNG_DK), (0.5, YOUNG), (1, YOUNG)], "head", mirror=bool(pair), m=5, thick=0.009, curl=0.04)
        petal(b, f"sprigtip{i}", Q[-2], d, face_, 0.056, 0.03, [(0, YOUNG_DK), (0.5, YOUNG), (1, YOUNG)], "head", mirror=bool(pair), m=5, thick=0.009, curl=0.04)
    # the darker leaves they spring from, over the back of the skull
    for i, (p, d, L) in enumerate((((0.0, -0.28, 0.945), (0, 1, 0.12), 0.13), ((0.045, -0.275, 0.93), (0.45, 1, 0.0), 0.13), ((0.066, -0.262, 0.895), (0.62, 0.9, -0.3), 0.125), ((0.03, -0.25, 0.92), (0.25, 1, -0.25), 0.14), ((0.066, -0.25, 0.86), (0.5, 0.8, -0.65), 0.12))):
        petal(b, f"hood{i}", p, d, (d[0], 0.1, 1.0), L, 0.07, [(0, LEAF_DK), (0.6, LEAF), (1, LEAF_LT)], "head", mirror=i > 0, curl=-0.1)


def fruit(b):
    """A bunch at each side of the jaw: fingers of fruit in five rings round a stalk, the lowest a point."""
    c = np.array([0.112, -0.315, 0.808])
    b.add("stalk", outward(tube([(0.066, -0.29, 0.862), (0.1, -0.302, 0.852), (0.112, -0.315, 0.815), c + (0, 0, -0.03)], [0.011, 0.012, 0.012, 0.016], seg=8, per=4)), STEM, "head", fuse=False, mirror=True, surface="leaf")
    for i in range(4):
        a = math.pi / 2 * i + 0.5; petal(b, f"calyx{i}", c + (0, 0, 0.006), (math.cos(a), math.sin(a), 0.1), (0, 0, 1), 0.05, 0.028, [(0, STEM), (1, YOUNG)], "head", mirror=True, m=5, curl=-0.2)
    for r, (z, R, k, L) in enumerate(((-0.026, 0.035, 7, 0.031), (-0.062, 0.039, 7, 0.031), (-0.097, 0.035, 7, 0.03), (-0.13, 0.026, 6, 0.028), (-0.158, 0.013, 4, 0.025))):
        for i in range(k):
            a = 2 * math.pi * (i + 0.5 * (r % 2)) / k; o = np.array([math.cos(a), math.sin(a), 0]); p = c + o * R + (0, 0, z)
            d = unit(o[0] * 0.28, o[1] * 0.28, -1); x, y = axes(d)
            W, F = lathe(p, d, [(0, -L), (0.0105, -L * 0.8), (0.0165, -L * 0.3), (0.0168, L * 0.25), (0.0115, L * 0.75), (0, L)], seg=8); t = np.clip(((W - p) @ d / L + 1) / 2, 0, 1)
            b.add(f"fruit{r}{i}", (W, F), None, "head", tint=ramp(t, [(0, FRUIT_DK), (0.25, FRUIT), (0.72, FRUIT_LT), (0.93, FRUIT), (1, FRUIT_DK)]), fuse=False, mirror=True, surface="shell")


ALMOND = [(-1.0, -0.42), (-0.7, 0.12), (-0.25, 0.5), (0.25, 0.72), (0.7, 0.72), (1.0, 0.5), (0.95, 0.0), (0.66, -0.5), (0.2, -0.8), (-0.35, -0.84), (-0.75, -0.7)]


def look(u, v):
    c = np.tile(srgb(EYE), (len(u), 1)); c[v > 0.3] = srgb(EYE_DK)
    c[((u + 0.02) / 0.25) ** 2 + ((v + 0.05) / 0.7) ** 2 < 1] = srgb(INK)
    c[((u - 0.27) / 0.16) ** 2 + ((v - 0.2) / 0.2) ** 2 < 1] = srgb("#FFFFF0")
    return c


def musadon(src, out):
    b = Bird(Kit(src, coat="scales"))
    add_body(b); add_tail(b); add_head(b)
    tree = b.skin(0.0097, 4)
    face(b, tree); mantle(b, tree); add_wings(b); crest(b); fruit(b)
    b.build(voxel=0.0097, smooth=4, band=0.008, wband=0.05)
    E = []
    for s in (1, -1):
        n = unit(s * 0.73, -0.65, 0.18); q = np.array([s * 0.05, -0.378, 0.897])
        P, F, _ = b.k.surfaces[b.k.name]
        from mathutils.bvhtree import BVHTree
        h = BVHTree.FromPolygons(P.tolist(), F).ray_cast(Vector(q + n * 0.1), Vector(-n))[0]
        E.append((steady(b.k, np.array(h), n, reach=0.003), n))
    b.k.eye_states(lambda st: lay_eyes(b.k, st, E, (0.033, 0.0265), ALMOND, look, SKIN, INK, rimwide=1.22, line=0.22))
    b.k.export(out)


if __name__ == "__main__":
    musadon(*args())
