# Roserade (No. 407) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/roserade.py -- <the export's Roserade.glb> <out.glb>
# From its two pictures: a masked dandy that is a rose. A white bloom of hair, wider than its face, that swells over the
# brow into a point thrown forward to its right, two more off the crown and two loose petals behind to its left; a green
# mask over half-shut eyes, yellow lids over white and red, a pale chin with half a smile, and a green leaf of a collar
# swept up behind each cheek; a yellow ring at the throat, a green vest that comes to a point on pale hips, short pale
# legs to yellow toes; the right hand up beside the face with three red roses in a cup of leaf, the left low with three
# blue ones, a sign in a ring on each; and a cape of leaf that sweeps out behind to its left and ends in teeth.
# roserade(src, out, cape=1.0): the female's cape is longer (roseradef.py).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, blade, torus, tri, inside, smoothstep, unit, srgb, spline, axes, outward, args, sibling

gd = sibling("gardevoir"); g = gd.g; ramp = gd.ramp; cloth = gd.cloth; eyes5 = gd.eyes5; ease = sibling("aurelias").ease
GREEN, GREENLT, GREENDK = "#349638", "#4BAE4A", "#22702E"
PALE, PALEDK, CHIN = "#A4CF88", "#7FAE6A", "#93BD8E"
WHITE, WHITEDK, YELLOW, YELLOWDK, INK = "#CDD5DC", "#A3B0BD", "#E3BE3E", "#B8922C", "#17221A"
REDS, BLUES = ("#DA4458", "#B02E45", "#7C1E33"), ("#2F7FD0", "#1F62AE", "#123F78")

HC = np.array([0, -0.012, 0.628])


def add_body(b):
    A = lambda n, s, c=PALE, bone="body", **kw: b.add(n, s, c, bone, **kw)
    A("hips", ell((0, 0.004, 0.315), (0.088, 0.078, 0.086)))
    A("vest", tube([(0, 0.004, 0.33), (0, 0.0, 0.4), (0, 0.0, 0.46), (0, 0.0, 0.5)], [0.078, 0.066, 0.052, 0.034], seg=24), GREEN)
    A("throat", tube([(0, 0, 0.48), (0, -0.006, 0.56)], [0.03, 0.032]), GREEN, "head")
    A("ring", torus((0, -0.002, 0.506), (0.05, 0.0, 1), 0.037, 0.0165, seg=40, rseg=12), YELLOW, fuse=False, surface="shell")
    b.paint(lambda P: inside(P[:, 2] - (0.372 - 0.1 * np.clip(1 - np.abs(P[:, 0]) / 0.058, 0, 1) * np.clip(-P[:, 1] / 0.03, 0, 1)), 0.005) * (P[:, 2] > 0.2), PALE, on=["hips", "vest"])
    b.paint(lambda P: 1 - inside(P[:, 2] - (0.372 - 0.1 * np.clip(1 - np.abs(P[:, 0]) / 0.058, 0, 1) * np.clip(-P[:, 1] / 0.03, 0, 1)), 0.005), GREEN, on=["hips", "vest"])
    for s, tag, y in ((1, "R", -0.012), (-1, "L", 0.012)):
        L = [(0.046 * s, y, 0.3), (0.05 * s, y - 0.016, 0.21), (0.041 * s, y - 0.006, 0.125), (0.034 * s, y - 0.02, 0.06)]
        A("leg" + tag, tube(L, [0.05, 0.0445, 0.031, 0.021]), bone="leg" + tag)
        for i, q in enumerate((-0.0105, 0.0105)):
            p = np.array([0.034 * s + q, y - 0.021, 0.064]); V, F = outward(tube([p + (0, 0, 0.012), p + (q * 0.3, -0.006, -0.018), p + (q * 0.4, -0.016, -0.046), p + (0, -0.022, -0.063)], [0.012, 0.0145, 0.011, 0.002], seg=12, per=4))
            b.add(f"toe{tag}{i}", (V, F), None, "leg" + tag, tint=ramp(np.clip(V[:, 2] / 0.07, 0, 1), [(0, YELLOW), (0.6, YELLOW), (1, YELLOWDK)]), fuse=False, surface="shell")


def add_cape(b, long=1.0):
    C = np.array([(0.0, 0.038, 0.505), (0.04, 0.115, 0.44), (0.13, 0.205, 0.375), (0.25, 0.285, 0.325)]); C = C[0] + (C - C[0]) * np.array([long, long, 1 + (long - 1) * 1.4]); Q = spline(C, n=40); q = np.linspace(0, 1, 40)
    def at(u, v):
        w = 2 * u - 1; e = v * (0.9 + 0.1 * (1 - np.abs(tri(u * 1.5 + 0.25)))) + 0.12 * v ** 6 * (np.abs(tri(u * 1.5 + 0.25)) * -1 + 0.5)
        P = np.stack([np.interp(np.clip(e, 0, 1), q, Q[:, i]) for i in range(3)], -1); hw = np.interp(v, [0, 0.25, 0.7, 1], [0.045, 0.085, 0.115, 0.135]) * (1 + 0.25 * (long - 1))
        k = smoothstep(0.0, 0.6, v)[..., None]; side = np.array([1.0, 0.0, 0.05]) * (1 - k) + np.array([0.26, 0.34, 0.8]) * k; side = side / np.linalg.norm(side, axis=-1, keepdims=True)
        P = P + side * (w * hw)[..., None]; P = P + np.array([0.3, 0.5, 0.0]) * (0.25 * hw * (1 - w * w) * v)[..., None]
        return P
    rib = lambda u, v: np.exp(-((np.abs(2 * u - 1) - 0.42) / 0.05) ** 2) * (v > 0.12)
    cloth(b, "cape", at, 37, 26, 0.0115, lambda u, v: ramp(np.clip(v + 0.0 * u, 0, 1), [(0, GREENDK), (0.35, "#2B8433"), (1, GREEN)]) * (1 - 0.34 * rib(u, v))[:, None], lambda u, v: np.tile(srgb(GREENDK), (len(u), 1)), "cape", centre=(0.03, 0.0), surface="leaf")


def rose(b, name, c, r, face, tones, bone, turn):
    """A bud as a smooth ball, on the side it shows a ring with a sign of three petals folded in it."""
    c = np.array(c, float); V, F = ell(c, (r, r, r), sub=4); n = unit(*face); a = np.cross((0, 0, 1.0), n); a = unit(*a); u = np.cross(n, a); t = (V[:, 2] - c[2]) / r
    b.add(name, (V, F), None, bone, tint=ramp(np.clip(0.55 + 0.5 * t, 0, 1), [(0, tones[1]), (0.5, tones[0]), (1, tones[0])]), fuse=False, surface="leaf")
    at = lambda x, y: c + (a * x + u * y + n * math.sqrt(max(1 - x * x - y * y, 0))) * r * 1.004
    R = 0.62; w = 0.0034; L = [[at(R * math.cos(q), R * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 37)]]
    for i in range(3):
        g0 = turn + i * 2 * math.pi / 3; p0, p1 = np.array([math.cos(g0), math.sin(g0)]) * R, np.array([math.cos(g0 + 2.2), math.sin(g0 + 2.2)]) * R; m = (p0 + p1) / 2 * 0.35
        L.append([at(*((1 - q) ** 2 * p0 + 2 * q * (1 - q) * m + q * q * p1)) for q in np.linspace(0, 1, 12)])
    for i, P in enumerate(L):
        b.add(f"{name}sign{i}", outward(tube(P, [w] * len(P), seg=6, per=1)), tones[2], bone, fuse=False)


def cup(b, name, p, d, L, r0, r1, bone, n=7):
    """The leaf that holds them: a pale cone with a torn rim."""
    p, d = np.array(p, float), unit(*d); x, y = axes(d)[:2]
    def at(u, v):
        a = 2 * math.pi * u; h = v * (0.8 + 0.42 * (1 - np.abs(tri(u * n / 2)))); r = r0 + (r1 - r0) * h ** 1.5
        return p + x * (np.cos(a) * r)[..., None] + y * (np.sin(a) * r)[..., None] + d * (h * L)[..., None]
    from sculptkit import sheet
    V, F = sheet(at, 8 * n + 1, 12, 0.008); t = np.clip((V - p) @ d / L, 0, 1); b.add(name, outward((V, F)), None, bone, tint=ramp(t, [(0, PALE), (0.6, PALE), (1, "#B9DD9E")]), fuse=False, surface="leaf")


def add_arms(b):
    for tag, P, C, tones in (("L", [(-0.022, 0.004, 0.478), (-0.12, -0.03, 0.41), (-0.172, -0.062, 0.375), (-0.2, -0.082, 0.42), (-0.218, -0.09, 0.462)], [(-0.298, -0.018, 0.566), (-0.228, 0.022, 0.632), (-0.202, -0.03, 0.556)], REDS), ("R", [(0.022, 0.004, 0.478), (0.088, -0.016, 0.42), (0.128, -0.042, 0.35), (0.158, -0.07, 0.3)], [(0.142, -0.158, 0.222), (0.272, -0.09, 0.268), (0.232, -0.135, 0.142)], BLUES)):
        b.add("arm" + tag, outward(tube(P, np.interp(np.linspace(0, 1, len(P)), [0, 0.5, 1], [0.0165, 0.0155, 0.019]), seg=14, per=6)), PALE, "arm" + tag, fuse=False, surface="skin")
        m = np.mean(C, 0); e = np.array(P[-1]); d = unit(0.0, 0.1, 1) if tag == "L" else unit(*(m - e)); cup(b, "cup" + tag, e - d * 0.012, d, 0.1 if tag == "L" else 0.07, 0.016, 0.078 if tag == "L" else 0.045, "arm" + tag)
        for i, c in enumerate(C):
            face = unit(*(unit(0.52, -0.85, 0.12) * 0.8 + unit(*(np.array(c) - m)) * 0.45)); rose(b, f"rose{tag}{i}", c, 0.07 if tag == "L" else 0.077, face, tones, "arm" + tag, 0.6 + 1.1 * i)


def add_head(b):
    A = lambda n, s, c=GREEN, **kw: b.add(n, s, c, "head", **kw)
    V, F = ell((0, 0, 0), (0.152, 0.135, 0.12)); t = np.clip(-V[:, 2] / 0.12, 0, 1); V[:, 0] *= 1 - 0.42 * t ** 1.8; V[:, 1] = V[:, 1] * (1 - 0.3 * t ** 2) - 0.012 * t
    A("skull", (V + HC, F))
    b.paint(lambda P: inside(P[:, 2] - (0.586 + 0.6 * np.clip(np.abs(P[:, 0]) - 0.03, 0, 1) - 0.12 * np.clip(0.03 - np.abs(P[:, 0]), 0, 1)), 0.003) * (P[:, 1] < 0.0) * (P[:, 2] > 0.525) * inside(np.abs(P[:, 0]) - 0.118, 0.004), CHIN, on=["skull"])
    for s, tag in ((1, "R"), (-1, "L")):
        # the leaf behind the cheek, from under the chin up and back to a point
        P = [(0.03 * s, -0.05, 0.535), (0.092 * s, -0.045, 0.562), (0.158 * s, 0.0, 0.612), (0.212 * s, 0.045, 0.66), (0.272 * s, 0.09, 0.69)]
        P = P if s > 0 else [P[0], P[1], (-0.148, 0.004, 0.612), (-0.176, 0.05, 0.655), (-0.196, 0.098, 0.69)]          # clear of the roses
        V, F = blade(P, [0.018, 0.042, 0.05, 0.034, 0.002], (0.45 * s, -0.75, 0.45), 0.3); q = np.clip((np.abs(V[:, 0]) - 0.03) / 0.24, 0, 1)
        A("leaf" + tag, outward((V, F)), None, tint=ramp(q, [(0, GREENDK), (0.4, GREEN), (1, GREENLT)]), fuse=False, surface="leaf")



def add_mouth(b):
    tree = b.skin(0.008, 3); L = []
    for x, z in ((-0.024, -0.081), (-0.008, -0.0845), (0.01, -0.0825), (0.026, -0.0735)):
        h = tree.ray_cast(Vector(HC + (x, -0.4, z)), Vector((0, 1, 0))); L.append(np.array(h[0]) - (0, 0.001, 0))
    b.add("mouth", outward(tube(L, [0.0008, 0.003, 0.003, 0.0008], seg=6, per=4)), INK, "head", fuse=False)


def add_hair(b):
    """The bloom, one mass with its points; and the two loose petals behind."""
    A = lambda n, s, **kw: b.add(n, s, WHITE, "head", surface="leaf", **kw)
    A("bloom", ell((-0.012, 0.012, 0.77), (0.172, 0.158, 0.105), rot=(0, 9, 0)))
    A("brow", ell((-0.03, -0.04, 0.775), (0.162, 0.13, 0.1), rot=(0, 12, 0)))
    A("nape", ell((0.0, 0.055, 0.7), (0.135, 0.095, 0.09)))
    A("point0", tube([(-0.09, -0.05, 0.79), (-0.165, -0.065, 0.842), (-0.22, -0.07, 0.872), (-0.272, -0.07, 0.878)], [0.09, 0.064, 0.034, 0.007], seg=18))
    A("point1", tube([(-0.075, -0.01, 0.82), (-0.125, -0.014, 0.89), (-0.158, -0.014, 0.957)], [0.07, 0.038, 0.004], seg=16))
    A("point2", tube([(-0.015, 0.0, 0.82), (-0.05, -0.002, 0.89), (-0.082, -0.002, 0.95)], [0.07, 0.04, 0.004], seg=16))
    A("back", ell((0.06, 0.05, 0.8), (0.11, 0.1, 0.08), rot=(0, 14, 0)))
    b.paint(lambda P: 0.8 * inside(P[:, 2] - 0.69, 0.05), WHITEDK)
    b.paint(lambda P: 0.5 * inside(np.abs(P[:, 0] - 0.1 - 0.7 * (P[:, 2] - 0.76) - 0.15 * (P[:, 1] + 0.05)) - 0.002, 0.012) * inside(P[:, 1] - 0.09, 0.03) * (P[:, 2] > 0.7), WHITEDK)
    def petal(name, P, W, face, th):
        L = spline(P, n=15); from_ = sibling("bossquawk").swell; V, C = from_(L, [face] * 15, np.interp(np.linspace(0, 1, 15), np.linspace(0, 1, len(W)), W), th * np.interp(np.linspace(0, 1, 15), [0, 0.8, 1], [1, 0.8, 0.3]), [(0, WHITEDK), (0.35, WHITE), (1, WHITE)], comb=0.08)
        b.add(name, V, None, "head", tint=C, fuse=False, surface="leaf")
    petal("petal0", [(0.085, 0.07, 0.72), (0.165, 0.115, 0.775), (0.235, 0.14, 0.822), (0.296, 0.155, 0.84)], [0.055, 0.082, 0.076, 0.05, 0.012], (0.35, -0.8, 0.45), 0.034)
    petal("petal1", [(0.07, 0.08, 0.8), (0.12, 0.1, 0.855), (0.155, 0.11, 0.9), (0.16, 0.115, 0.925)], [0.075, 0.08, 0.06, 0.012], (0.3, -0.85, 0.4), 0.032)


EYE = [tuple(p[:2]) for p in spline(np.array([(-1.0, -0.62, 0), (-0.72, 0.0, 0), (-0.2, 0.55, 0), (0.4, 0.88, 0), (0.95, 0.95, 0), (1.02, 0.35, 0), (0.8, -0.3, 0), (0.3, -0.78, 0), (-0.4, -0.95, 0)], float), per=4, closed=True)]


def look(u, v):
    c = np.tile(srgb("#ECEEEE"), (len(u), 1)); d = np.hypot((u - 0.42) / 0.46, (v + 0.08) / 0.62)
    c[d < 1] = srgb("#7A1828"); c[d < 0.86] = srgb("#DE3F56"); c[np.hypot((u - 0.52) / 0.15, (v + 0.06) / 0.3) < 1] = srgb("#160E12"); c[np.hypot((u - 0.24) / 0.14, (v - 0.02) / 0.17) < 1] = 1.0
    lid = 0.02 + 0.52 * u - 0.22 * (u - 0.1) ** 2; c[v > lid] = srgb(INK); c[v > lid + 0.14] = srgb(YELLOW)
    return c


def roserade(src, out, cape=1.0):
    k = Kit(src, coat="leaf"); b = g.Bird(k)
    add_body(b); add_cape(b, cape); add_arms(b); add_head(b); add_mouth(b)
    ob = b.build(voxel=0.008, smooth=3, band=0.004, wband=0.025); ease(ob, {"arm": 0.42})      # its shoulders lie under their bones
    p, n = HC + (0.068, -0.11, 0.018), unit(0.55, -1, 0.0)
    eyes5(b, k.name, [(p * (s, 1, 1), n * (s, 1, 1)) for s in (1, -1)], (0.047, 0.041), EYE, look, GREEN, INK, rim=INK, rimwide=1.09, cut=(0.14, 0.55), shut=0.85, lw=0.15)
    add_hair(b); b.build(voxel=0.0088, smooth=12, band=0.006, wband=0.03, name="hair")
    k.export(out)


if __name__ == "__main__":
    roserade(*args())
