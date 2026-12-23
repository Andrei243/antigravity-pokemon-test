# Helianthra (No. 2192 of our own, grown from Sunflora) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/helianthra.py -- <the export's Helianthra.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2192-Helianthra.jpg): Sunflora become a small sun: its face a dome of
# warm light with two bright eyes and an open laugh, two rings of petals round it, gold before and fire red behind, and
# a crown of little flames round those; the flower hangs forward from a bent stem with a green star of a calyx; two
# great toothed leaves for arms with fire in their veins; a twisted green stem of a body with tongues of flame climbing
# it, standing on four spread roots that smoulder at the knee.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, torus, srgb, unit, frames, spline, on_ell, polygon, outward, sibling, args

g = sibling("glacirune")
Bird, vane, ramp = g.Bird, g.vane, g.ramp
kr = sibling("kirinine")
lick, surface_of = kr.lick, kr.surface_of
py = sibling("pyreon")
steady = sibling("tripluma").steady

GREEN, GREEN2, DEEP = "#4E8045", "#5F9450", "#37602F"
SUN0, SUN1, SUN2 = "#FFF0A0", "#FFDB66", "#F9B23C"
GOLD, GOLD2, EMBER = "#F8C548", "#F0A834", "#DF7A1E"
RED, RED2, FIRE = "#D2401C", "#B02C14", "#F2822A"
FLAME, HEART = "#F0641C", "#FFC94A"
ROOT, ROOT2, ROOT3 = "#9A5222", "#B5561C", "#6E3D1C"
RIM, IRIS, LIGHT = "#A63E16", "#F2923A", "#FFF8DA"
MAW, TONGUE = "#6E2418", "#F4806A"

C = np.array([0.0, -0.088, 0.533])                 # the middle of the flower
DR = np.array([0.118, 0.066, 0.118])               # the dome of its face
LIFT = 0.006                                       # how far the glass of light stands off the fused dome
VOXEL, SMOOTH = 0.0066, 4


def radial(a, lean=0.0):
    """a degrees round the flower from straight up toward +X, leaning lean forward."""
    q, l = math.radians(a), math.radians(lean)
    return np.array([math.sin(q) * math.cos(l), -math.sin(l), math.cos(q) * math.cos(l)])


def face_at(x, z):
    """The place of the dome x aside and z above its middle, and its normal there."""
    return on_ell(C, DR, (x, -DR[1] * math.sqrt(1 - (x / DR[0]) ** 2 - (z / DR[2]) ** 2), z))


def add_flower(b):
    b.add("face", ell(C, DR), SUN1, "head")
    V, F = ell(C, DR + LIFT, sub=5)
    r = np.hypot(V[:, 0] - C[0], V[:, 2] - C[2]) / (DR[0] + LIFT)
    b.add("sun", outward((V, F)), None, "head", tint=ramp(r, [(0, SUN0), (0.45, SUN0), (0.78, SUN1), (0.97, SUN2), (1, "#EE9A2E")]), fuse=False, glow=SUN1)
    b.add("sunrim", torus(C + (0, 0.004, 0), (0, 1, 0), DR[0] + LIFT, 0.0055, seg=64, rseg=8), "#DE8424", "head", fuse=False)
    t = np.array([0, 0.12, 0.3, 0.5, 0.68, 0.84, 0.94, 1.0])
    W = np.array([0.5, 0.72, 0.94, 1.0, 0.86, 0.52, 0.22, 0.01])
    for i in range(16):                                                # the gold ones before
        d, side = radial(22.5 * i, 14), np.cross(radial(22.5 * i), (0, 1.0, 0))
        o = C + (0, 0.012, 0) + radial(22.5 * i) * 0.1
        L = 0.146 * (1 + 0.05 * math.cos(i * 2.4))
        line = [o + d * L * q + np.array([0, 0.03, 0]) * q ** 2.5 for q in t]
        shp, a, c, s = vane(line, W * 0.0385, W * 0.0385, (0, -1, 0), 0.0185)
        T = ramp(a, [(0, "#FBD868"), (0.45, GOLD), (0.8, GOLD2), (1, EMBER)])
        T = T * (1 - 0.0 * a)[:, None]
        T[np.abs(c) > 0.5] = ramp(a[np.abs(c) > 0.5], [(0, GOLD2), (0.4, GOLD2), (0.8, EMBER), (1, RED)])
        b.add(f"petal{i}", shp, None, "head", tint=T, fuse=False, surface="leaf")
        for sg in (1, -1):                                             # and the two lines drawn up each
            Q = [line[2] + side * sg * 0.007 - (0, 0.0098, 0), line[3] + side * sg * 0.0125 - (0, 0.0088, 0), line[4] + side * sg * 0.0115 - (0, 0.0072, 0), line[5] + side * sg * 0.0065 - (0, 0.005, 0)]
            b.add(f"line{i}{sg}", outward(tube(Q, [0.0018, 0.0027, 0.0024, 0.0008], seg=5, per=2)), "#C9771F", "head", fuse=False, surface="leaf")
    for i in range(16):                                                # the red ones behind
        a = 22.5 * i + 11.25
        d = radial(a, 2); o = C + (0, 0.034, 0) + radial(a) * 0.09
        line = [o + d * 0.163 * q + np.array([0, 0.014, 0]) * q ** 2 for q in t]
        shp, q, c, s = vane(line, W * 0.04, W * 0.04, (0, -1, 0), 0.0185)
        T = ramp(q, [(0, FIRE), (0.5, FIRE), (0.78, RED), (1, RED2)])
        T[np.abs(c) > 0.5] = ramp(q[np.abs(c) > 0.5], [(0, RED), (0.6, RED), (1, RED2)])
        b.add(f"flare{i}", shp, None, "head", tint=T, fuse=False, surface="leaf")
    # the crown of small rays: flames and, between them, drops of light
    for i in range(16):
        if 6 <= i <= 10:                                               # none where the neck and the leaves are
            continue
        a = 22.5 * i
        d = radial(a); side = np.cross(d, (0, -1.0, 0)); o = C + (0, 0.045, 0) + d * (0.254 if i % 2 == 0 else 0.258)
        if i % 2 == 0:
            L = 0.066 if i else 0.078
            for f, (e, k, w) in enumerate(((0, 1.0, 0.0165), (1, 0.62, 0.0095), (-1, 0.62, 0.0095))):
                p = o + side * e * 0.0125
                P = [p - d * L * 0.08, p + d * L * k * 0.25 + side * e * 0.004, p + d * L * k * 0.6 + side * (e * 0.005 - 0.003), p + d * L * k + side * (e * 0.003 + 0.006)]
                b.add(f"ray{i}{f}", lick(P, [w * 0.7, w, w * 0.62, 0.001], (0, -1, 0), 0.62), FLAME, "head", fuse=False, glow=FLAME)
            for y in (-0.0085, 0.0085):
                p = o + (0, y, 0)
                b.add(f"rayheart{i}{y > 0}", lick([p, p + d * L * 0.2, p + d * L * 0.45, p + d * L * 0.68], [0.006, 0.0098, 0.0055, 0.0008], (0, -1, 0), 0.5), HEART, "head", fuse=False, glow=HEART)
        else:
            b.add(f"drop{i}", lick([o, o + d * 0.012, o + d * 0.026, o + d * 0.044], [0.0035, 0.0112, 0.009, 0.0008], (0, -1, 0), 0.65), HEART, "head", fuse=False, glow=HEART)
    # behind it: the calyx, a star of green, and the stem that bends over into it
    b.add("calyx", ell(C + (0, 0.052, 0), (0.05, 0.03, 0.05), sub=3), GREEN2, "head")
    b.add("backing", outward(ell(C + (0, 0.038, 0), (0.112, 0.039, 0.112), sub=3)), "#D9661F", "head", fuse=False, surface="leaf")
    for i in range(8):
        d = radial(45 * i, 4); o = C + (0, 0.084, 0)
        line = [o + d * 0.128 * q for q in (0.1, 0.3, 0.55, 0.8, 1)]
        w = np.array([0.7, 1, 0.85, 0.45, 0.02]) * 0.036
        shp, q, c, s = vane(line, w, w, (0, 1, 0), 0.02)
        b.add(f"sepal{i}", shp, None, "head", tint=ramp(q, [(0, GREEN), (1, GREEN2)]), fuse=False, surface="leaf")
    b.add("stem", tube([C + (0, 0.05, 0.0), C + (0, 0.1, 0.02), C + (0, 0.142, -0.02), C + (0, 0.15, -0.09), C + (0, 0.122, -0.165), (0, 0.022, 0.31)], [0.03, 0.03, 0.03, 0.031, 0.036, 0.05]), GREEN2, "head")


def add_body(b):
    b.add("neck", tube([(0, 0.02, 0.36), (0, 0.008, 0.3), (0, 0.0, 0.24)], [0.05, 0.056, 0.062]), GREEN, "body")
    b.add("belly", ell((0, 0.0, 0.192), (0.082, 0.076, 0.085)), GREEN, "body")
    b.add("hips", ell((0, 0.05, 0.17), (0.075, 0.062, 0.055)), GREEN, "body")
    b.add("shoulder", ell((0.05, 0.0, 0.288), (0.034, 0.032, 0.03)), GREEN, "arm{s}", mirror=True)
    b.add("armroot", tube([(0.055, -0.002, 0.29), (0.09, -0.014, 0.277), (0.122, -0.026, 0.272)], [0.026, 0.02, 0.013]), GREEN, "arm{s}", mirror=True)
    # the folds of the stem, wound about it
    for i in range(4):
        L = []
        for t in np.linspace(0, 1, 7):
            a = math.radians(90 * i + 45 + 95 * t); z = 0.345 - 0.17 * t; r = np.interp(z, [0.17, 0.24, 0.345], [0.079, 0.06, 0.05])
            L.append((r * 0.87 * math.sin(a), 0.004 - r * 0.87 * math.cos(a), z))
        b.add(f"fold{i}", tube(L, [0.012, 0.018, 0.02, 0.021, 0.021, 0.019, 0.013], seg=10), GREEN2 if i % 2 else GREEN, "body")
    # its four roots, spread wide: a green thigh, a knee and a foot of wood
    for nm, P, r in (("fore", [(0.05, -0.02, 0.17), (0.1, -0.058, 0.138), (0.132, -0.084, 0.085), (0.155, -0.106, 0.035)], [0.05, 0.046, 0.04, 0.036]),
                     ("hind", [(0.045, 0.06, 0.165), (0.092, 0.1, 0.13), (0.12, 0.127, 0.08), (0.138, 0.148, 0.033)], [0.048, 0.043, 0.036, 0.032])):
        b.add(nm, tube(P, r), GREEN, "leg{s}", mirror=True)
    b.paint(lambda P: np.clip((0.118 + 0.014 * np.sin(np.arctan2(P[:, 1], P[:, 0]) * 9) - P[:, 2]) / 0.02 + 0.5, 0, 1), ROOT, on=["fore", "hind"])


def add_flames(b, tree):
    k = b.k
    def on(a, z, y0=0.0):
        d = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0])
        h = tree.ray_cast(Vector(np.array([0, y0, z]) + d * 0.4), Vector(-d))
        return np.array(h[0]), np.array(h[1])
    # tongues that climb the belly from under it, a dark one behind each bright one
    n = 0
    for a, z, a1, z1, w, c in ((-8, 0.115, -58, 0.268, 0.047, RED), (14, 0.115, 62, 0.285, 0.05, RED), (0, 0.112, -36, 0.225, 0.042, FLAME), (4, 0.112, 34, 0.245, 0.044, FLAME), (24, 0.17, 50, 0.262, 0.03, FIRE), (-22, 0.17, -50, 0.25, 0.03, FIRE), (0, 0.108, 4, 0.172, 0.03, FIRE)):
        P, N = [], []
        for t in (0, 0.25, 0.5, 0.75, 1.0):
            p, q = on(a + (a1 - a) * t ** 0.9 + 7 * math.sin(t * 6), z + (z1 - z) * t)
            P.append(p + q * (0.001 + 0.0034 * n * min(1, t * 4))); N.append(q)
        b.add(f"tongue{n}", lick(P, [w * 0.62, w * 0.82, w * 0.62, w * 0.34, 0.001], np.mean(N, 0), 0.26), c, "body", fuse=False, surface="leaf")
        n += 1
    # the collar under the flower: petals of the same fire, hanging
    for i in range(11):
        a = 360 * i / 11 + 180 / 11; front = 0.5 + 0.5 * math.cos(math.radians(a))
        L = 0.058 + 0.05 * front * (1 if i % 2 else 0.75)
        p, q = on(a, 0.342, 0.012); r = q * (1, 1, 0); r /= np.linalg.norm(r)
        P = [p + (0, 0, 0.014) - r * 0.006, p + r * 0.008 - (0, 0, L * 0.25), p + r * 0.01 - (0, 0, L * 0.6), p + r * (0.006 if front > 0.6 else 0.02) - (0, 0, L)]
        b.add(f"collar{i}", lick(P, [0.017, 0.0215, 0.0155, 0.001], r, 0.42), (FLAME, RED, FIRE)[i % 3], "body", fuse=False, surface="leaf")
    # the twined runners down its back
    for sg in (1, -1):
        P = []
        for t in np.linspace(0, 1, 9):
            p, q = on(180 + sg * 36 * math.cos(t * 2 * math.pi) * (1 - 0.2 * t), 0.318 - 0.125 * t)
            P.append(p + q * (0.008 + 0.005 * sg * math.sin(t * 2 * math.pi)))
        b.add(f"vine{sg}", outward(tube(P, [0.006] + [0.0098] * 7 + [0.005], seg=8, per=3)), "#7DB368", "body", fuse=False, surface="leaf")


def add_roots(b):
    """The wood of the feet: strands that run down each leg and end apart as toes, and little flames at the knee."""
    for nm, hip, foot, r in (("fore", np.array([0.112, -0.066, 0.13]), np.array([0.158, -0.112, 0.022]), 0.04), ("hind", np.array([0.1, 0.106, 0.122]), np.array([0.14, 0.152, 0.022]), 0.036)):
        out_ = unit(*(foot - hip) * (1, 1, 0)); side = np.array([-out_[1], out_[0], 0])
        for i, (s, z0, L, w, c) in enumerate(((-0.95, 0.0, 0.035, 0.0155, ROOT3), (-0.5, 0.018, 0.062, 0.019, ROOT2), (0.0, 0.028, 0.075, 0.0205, ROOT), (0.5, 0.012, 0.06, 0.019, ROOT2), (0.95, 0.004, 0.036, 0.0155, ROOT3), (1.9, -0.012, 0.0, 0.0175, ROOT), (-1.9, -0.012, 0.0, 0.0175, ROOT))):
            bk = -0.6 if abs(s) > 1 else 0.55 - 0.3 * abs(s); s2 = np.sign(s) * min(abs(s), 1.0)
            top = hip + side * s2 * r * 0.9 + out_ * r * bk + (0, 0, z0)
            mid = (hip + foot) / 2 + side * s2 * r * (0.92 + 0.15 * (i % 2)) + out_ * r * (bk + 0.12)
            low = foot + side * s2 * r * 0.95 + out_ * r * (bk + 0.05) + (0, 0, 0.002)
            end = low * (1, 1, 0) + out_ * L + side * s2 * 0.02 + (0, 0, 0.0085)
            b.add(f"{nm}root{i}", lick([top, mid, low, (low + end) / 2 + (0, 0, 0.0), end], [0.005, w, w * 0.98, w * 0.8, 0.005], out_ + (0, 0, 0.4), 0.8), c, "leg{s}", fuse=False, mirror=True, surface="skin")
        fc = foot + out_ * 0.012
        b.add(nm + "sole", outward(ell(fc * (1, 1, 0) + (0, 0, 0.017), (0.036, 0.036, 0.0175), sub=2)), ROOT3, "leg{s}", fuse=False, mirror=True, surface="skin")
        knee = hip + out_ * r * 0.9 + (0, 0, -0.012)
        py.blaze(b, nm + "fire0", knee + side * 0.012 * (1 if nm == "fore" else -1), 0.052, "leg{s}", mirror=True)
        py.blaze(b, nm + "fire1", (hip + foot) / 2 + np.array([1, 0, 0]) * r * 1.05 + (0, 0, 0.012), 0.044, "leg{s}", mirror=True)
    # and two broken stumps that stand out behind
    for s, d, L, c in ((0.03, (0.5, 0.9, 0.42), 0.085, ROOT2), (-0.028, (-0.45, 0.9, 0.3), 0.07, ROOT), (0.0, (0.05, 1, 0.75), 0.06, ROOT3)):
        d = unit(*d); p = np.array([s, 0.092, 0.17])
        b.add(f"stump{s}", lick([p - d * 0.02, p + d * L * 0.35, p + d * L * 0.7 + (0, 0, 0.006), p + d * L + (0, 0, 0.022)], [0.021, 0.02, 0.0135, 0.0015], (0, 0, 1), 0.8), c, "body", fuse=False, surface="skin")


def add_arms(b):
    """Two toothed leaves held up and out, each with a tree of fire in it."""
    line = spline([(0.1, -0.02, 0.272), (0.155, -0.04, 0.27), (0.225, -0.058, 0.302), (0.292, -0.062, 0.362), (0.345, -0.055, 0.428), (0.378, -0.045, 0.492)], n=61)
    face = unit(-0.12, -1, 0.3)
    base = lambda t: 0.069 * np.interp(t, [0, 0.12, 0.28, 0.45, 0.62, 0.8, 0.92, 1], [0.12, 0.42, 0.86, 1.0, 0.92, 0.6, 0.3, 0.01])
    def edge(shift):
        T, W = [0.0], [0.13]
        for i in range(6):
            q = 0.2 + 0.135 * i + shift
            T += [q, q + 0.016]; W += [1.1, 0.76]
        return np.array(T + [1.0]), np.array(W + [1.0])
    t = np.unique(np.concatenate([edge(0)[0], edge(0.045)[0], np.linspace(0, 1, 13)])); t = t[t <= 1]
    lw, rw = (base(t) * np.interp(t, *edge(e)) for e in (0.0, 0.045))
    P = np.stack([np.interp(t * 60, np.arange(61), line[:, j]) for j in range(3)], 1)
    shp, a, c, s = vane(P, lw, rw, face, 0.024)
    C_ = ramp(a, [(0, GREEN), (0.6, GREEN), (1, "#42723A")])
    warm = (np.abs(c) < 0.5) & (s > 0)
    C_[warm] = ramp(a[warm], [(0, "#C06A20"), (0.6, "#9A7426"), (0.9, GREEN2), (1, GREEN2)])
    C_[(np.abs(c) < 0.5) & (s < 0)] = srgb("#74A862")
    b.add("leaf", shp, None, "arm{s}", tint=C_, fuse=False, mirror=True, surface="leaf")
    T, A, B = frames(P, face=face)
    if B[5] @ np.array(face) < 0:
        B = -B
    def at(q, across):
        """A place on the leaf's face: q along it, across from its rib to one edge (-1) or the other (1)."""
        i = q * 60; f = lambda M: np.array([np.interp(q, t, M[:, j]) for j in range(3)])
        w = np.interp(q, t, lw if across < 0 else rw)
        k = min(1.0, float(np.interp(q, t, lw + rw)) / float((lw + rw).max()) * 2)
        return f(P) + f(A) * across * w + f(B) * ((0.012 * (1 - abs(across)) + 0.0048 * abs(across)) * k + 0.0022)
    rib = [at(q, 0) for q in np.linspace(0.02, 0.86, 9)]
    b.add("rib", outward(tube(rib, [0.004, 0.0066, 0.0068, 0.0064, 0.006, 0.0054, 0.0046, 0.0034, 0.001], seg=7, per=3)), "#FFA62E", "arm{s}", fuse=False, mirror=True, glow="#FFA62E")
    for i, (q, sg, L) in enumerate(((0.24, 1, 0.62), (0.3, -1, 0.68), (0.42, 1, 0.68), (0.5, -1, 0.66), (0.6, 1, 0.6), (0.68, -1, 0.55))):
        V = [at(q, 0), at(q + 0.05, sg * L * 0.36), at(q + 0.085, sg * L * 0.7), at(q + 0.13, sg * L)]
        b.add(f"vein{i}", outward(tube(V, [0.0052, 0.0048, 0.0038, 0.0008], seg=6, per=3)), "#F98A22", "arm{s}", fuse=False, mirror=True, glow="#F98A22")


def mouth(k):
    """A laugh: flat along its top, round below, with a tongue."""
    p, n = face_at(0, -0.048)
    M = [(-1.0, 0.72), (-0.5, 0.6), (0.0, 0.58), (0.5, 0.64), (1.0, 0.8), (0.86, 0.1), (0.56, -0.58), (0.05, -0.94), (-0.46, -0.72), (-0.82, -0.08)]
    k.decal(p, n, (0.041, 0.032), MAW, eps=LIFT + 0.0035, outline=polygon(M), rings=10, segs=96)
    q = p + np.array([0.003, 0, -0.0125])
    k.decal(q, n, (0.0225, 0.0135), TONGUE, eps=LIFT + 0.0062, outline=lambda t: min(1.0, 0.95 / max(-math.sin(t), 1e-6)), rings=6, segs=48)


def eye(u, v):
    r = np.hypot(u, v)
    c = np.tile(srgb(RIM), (len(u), 1))
    c[r < 0.8] = srgb(IRIS)
    c[np.hypot(u / 0.5, (v + 0.04) / 0.56) < 1] = srgb(LIGHT)
    return c


def lay_eyes(k):
    p, n = face_at(0.051, 0.018)
    P = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.002), n * (s, 1, 1)) for s in (1, -1)]
    x = unit(*np.cross((0, 0, 1.0), n)); up = np.cross(n, x)
    h = (0.0255, 0.034)
    def stroke(name, pts):
        """A shut eye is its line alone, laid on the light: a lid would show as a spot on it."""
        for s in (1, -1):
            L = []
            for u, v in pts:
                q = p + x * u * h[0] + up * v * h[1]
                L.append(on_ell(C, DR, q - C, lift=LIFT + 0.0022)[0] * (s, 1, 1))
            k.add(f"{name}{s}", outward(tube(L, [0.0022] + [0.0052] * (len(L) - 2) + [0.0022], seg=8, per=4)), RIM, "head", fuse=False)
    def lay(state):
        if state in ("Open", "Fierce"):
            for s, (q, m) in zip((1, -1), P):
                cut = (lambda t: min(1.0, 0.86 / max(-math.sin(t), 1e-6)))
                if state == "Fierce":                                    # the brow's slant toward the nose cuts it
                    cut = lambda t, s=s: min(1.0, 0.86 / max(-math.sin(t), 1e-6), 0.3 / max(math.sin(t) - 0.55 * s * math.cos(t), 1e-6))
                k.decal(q, m, h, eye, eps=LIFT + 0.004, outline=cut, rings=24, segs=96)
            if state == "Fierce":
                stroke("brow", [(-1.0, -0.22), (-0.35, 0.14), (0.35, 0.52), (1.0, 0.82)])
        elif state == "Shut":
            stroke("shut", [(-0.95, 0.12), (-0.5, -0.24), (0.0, -0.36), (0.5, -0.24), (0.95, 0.12)])
        elif state == "Smile":
            stroke("smile", [(-0.95, -0.35), (-0.5, 0.2), (0.0, 0.4), (0.5, 0.2), (0.95, -0.35)])
        else:
            stroke("upper", [(0.9, 0.5), (0.0, 0.26), (-0.85, 0.0)])
            stroke("lower", [(0.9, -0.5), (0.0, -0.26), (-0.85, 0.0)])
    k.eye_states(lay)


def helianthra(src, out):
    kit = Kit(src, coat="leaf")
    b = Bird(kit)
    add_flower(b)
    add_body(b)
    tree = surface_of(kit, VOXEL, SMOOTH)
    add_flames(b, tree)
    add_roots(b)
    add_arms(b)
    mouth(kit)
    b.build(voxel=VOXEL, smooth=SMOOTH, band=0.006, wband=0.03)
    lay_eyes(kit)
    kit.export(out)


if __name__ == "__main__":
    helianthra(*args())
