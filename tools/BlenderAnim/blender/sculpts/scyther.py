# Scyther (No. 123) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/scyther.py -- <the export's Scyther.glb> <out.glb>
# From its two pictures: a mantis that fences. A head like a shield with three points and a narrow snout, white eyes cut hard
# to the nose; two great round shoulders over a waist of cream; an egg of an abdomen carried between tulip-shaped thighs with
# a spike each; cream rods into flared shins, set wide on three white claws; four long cream wings, the upper pair edged in
# green; and for hands two sickles more than half its height, white with a green back, one held out and up, one let down.
# Places are read off the 3D picture: at(X, Y) is its pixel, a depth given by hand.
# scyther(src, out, belly=1.0): the abdomen's length (the female's is longer, scytherf.py). Scizor takes helpers from here.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, blade, boxy, inside, smoothstep, unit, spline, outward, srgb, args, sibling

G = sibling("gabite")
g, ramp, claw, share, over, eyes5, fin, ringed, Place, follow = G.g, G.ramp, G.claw, G.share, G.over, G.eyes5, G.fin, G.ringed, G.Place, G.follow

GREEN, GREENLT, GREENDK, LINE = "#62B94A", "#86DC66", "#3F8A33", "#23511F"
CREAM, CREAMDK = "#EFDE9A", "#C9A868"
WHITE, WHITEDK, INK = "#DDE0DF", "#AEB4B8", "#16201A"
CLAWS = [(0, "#C3C8CC"), (0.3, "#E6E8EA"), (1, "#F1F2F2")]
Q = 0.0021


def at(X, Y, y=0.0):
    return np.array([(X - 245) * Q, y, (487 - Y) * Q])


HC, YAW, PITCH = np.array([0.0, -0.085, 0.63]), -16, -10
#            hip, the thigh's middle, knee (the rod's end), the shin's top, the foot
LEGS = {1: [(0.066, 0.02, 0.36), (0.108, -0.012, 0.352), (0.162, -0.03, 0.255), (0.172, -0.032, 0.235), (0.215, -0.02, 0.062)],
        -1: [(-0.066, 0.01, 0.36), (-0.112, -0.05, 0.36), (-0.178, -0.095, 0.262), (-0.19, -0.1, 0.24), (-0.242, -0.115, 0.062)]}


def add_body(b, belly):
    A = lambda n, s, c=GREEN, bone="body", **kw: b.add(n, s, c, bone, **kw)
    A("thorax", ell((0, 0.004, 0.512), (0.074, 0.068, 0.078), rot=(-10, 0, 0)))
    A("neck", tube([(0, -0.02, 0.56), (0, -0.05, 0.6)], [0.042, 0.04]), bone="head")
    A("waist", tube([(0, 0.012, 0.46), (0, 0.016, 0.42)], [0.036, 0.034]), CREAM)
    A("bulb", ell((0.078, -0.012, 0.512), (0.058, 0.062, 0.062)), mirror=True)
    a = math.radians(20); ax = np.array([0, math.sin(a), -math.cos(a)]); top = np.array([0, 0.002, 0.432]); L = 0.112 * belly; c = top + ax * L
    def egg(V):
        V = V.copy(); w = 1 - 0.17 * V[:, 2] - 0.12 * np.clip(-V[:, 2] - 0.4, 0, 1); V[:, 0] *= w; V[:, 1] *= w; return V
    A("abdomen", ell(c, (0.076 * (1 + 0.3 * (belly - 1)), 0.074 * (1 + 0.3 * (belly - 1)), L), rot=(20, 0, 0), deform=egg))
    b.paint(lambda P: 0.55 * smoothstep(0.02, 0.08, P[:, 1] + 0.25 * (P[:, 2] - 0.4)), GREENDK, on=["thorax", "abdomen", "bulb"]); b.paint(lambda P: 0.45 * inside(P[:, 2] - c[2] + 0.02, 0.06), GREENDK, on=["abdomen"])
    # the cream of the breast, between the shoulders under the chin
    b.paint(lambda P: inside(np.abs(P[:, 0]) - np.interp(P[:, 2], [0.49, 0.535, 0.6], [0.0, 0.03, 0.036]), 0.006) * (P[:, 1] < -0.025 - 0.9 * np.clip(P[:, 2] - 0.53, 0, 1)), CREAM, on=["thorax", "neck", "bulb"])
    return c, ax, L


def add_legs(b):
    for s, (H, T, K, S, F) in LEGS.items():
        t = "R" if s > 0 else "L"; H, T, K, S, F = [np.array(p) for p in (H, T, K, S, F)]; A = lambda n, sh, c=GREEN, **kw: b.add(n + t, sh, c, "leg" + t, **kw)
        A("hip", tube([H, T], [0.038, 0.034]), CREAM)
        A("tulip", ell(T + (0.004 * s, 0.004, 0.002), (0.05, 0.054, 0.058))); A("petal", tube([T + (0.02 * s, 0.006, 0.0), T + (0.034 * s, 0.014, 0.06), T + (0.042 * s, 0.022, 0.112)], [0.042, 0.0235, 0.003], seg=16)); A("petalb", tube([T + (-0.018 * s, -0.02, 0.0), T + (-0.022 * s, -0.024, 0.045), T + (-0.022 * s, -0.026, 0.072)], [0.034, 0.018, 0.003], seg=14))
        A("rod", outward(tube([T, K, S + (S - K) * 0.6], [0.0175, 0.0165, 0.0165], seg=14)), CREAM, fuse=False, surface="skin")
        d = unit(*(F - S)); f = unit(0.5 * s, -0.86, 0)
        A("shin", tube([S, S + (F - S) * 0.35, S + (F - S) * 0.7, F + (0, 0, 0.004)], [0.0305, 0.036, 0.05, 0.057], seg=22)); A("toe", ell(F + f * 0.022 - (0, 0, 0.012), (0.06, 0.06, 0.044)))
        for i, w in enumerate((-44, 0, 44)):
            q = math.radians(w); e = np.array([f[0] * math.cos(q) - f[1] * math.sin(q), f[0] * math.sin(q) + f[1] * math.cos(q), 0]); p = F + f * 0.022 + e * 0.052 - (0, 0, 0.018)
            sh, c = claw([p - e * 0.018, p + e * 0.018 + (0, 0, 0.004), p + e * 0.048 - (0, 0, 0.008), p + e * 0.076 - (0, 0, 0.034)], 0.0205, CLAWS); b.add(f"claw{t}{i}", sh, None, "leg" + t, tint=c, fuse=False, surface="shell")
    b.paint(lambda P: 0.5 * inside(P[:, 2] - 0.05, 0.035), GREENDK, on=["toe", "shin"]); b.paint(lambda P: 0.4 * np.exp(-((P[:, 2] - 0.13) / 0.06) ** 2) * (P[:, 1] < -0.04), GREENLT, on=["shin"])


def add_head(b):
    h = Place(b, HC, g=1.1, yaw=YAW, pitch=PITCH); loc = lambda P: (P - h.c) @ h.M / h.g
    h.add("skull", ell((0, 0.0, 0.006), (0.058, 0.064, 0.052)), GREEN)
    h.add("snout", tube([(0, -0.03, -0.012), (0, -0.074, -0.036), (0, -0.102, -0.056)], [0.05, 0.034, 0.0195], seg=20), GREEN)
    h.add("jaw", ell((0, -0.055, -0.05), (0.031, 0.045, 0.018), rot=(24, 0, 0)), GREEN)
    h.add("cheek", tube([(0.032, -0.01, -0.012), (0.058, 0.006, -0.03), (0.07, 0.022, -0.056)], [0.036, 0.022, 0.004]), GREEN, both=True)
    h.add("horn", blade([(0.0, -0.03, 0.03), (0.048, -0.022, 0.044), (0.092, 0.002, 0.054), (0.138, 0.036, 0.07)], [0.034, 0.033, 0.021, 0.003], (0.1, -0.55, 0.83), 0.62), GREEN, both=True)
    h.add("crest", blade([(0, -0.03, 0.028), (0, -0.004, 0.066), (0, 0.022, 0.102), (0, 0.044, 0.142)], [0.036, 0.032, 0.0185, 0.003], (1, 0, 0), 0.8), GREEN)
    h.add("brow", tube([(0.008, -0.076, -0.004), (0.034, -0.062, 0.02), (0.064, -0.036, 0.036)], [0.0085, 0.013, 0.011]), GREEN, both=True)
    b.paint(lambda P: 0.55 * smoothstep(0.03, 0.09, loc(P)[:, 2]), GREENLT, on=["skull", "horn", "crest", "brow"]); b.paint(lambda P: 0.5 * inside(loc(P)[:, 2] + 0.05, 0.02), GREENDK, on=["jaw", "snout", "cheek"])
    for s in (1, -1):
        h.add(f"nostril{s}", ell((0.0095 * s, -0.1165, -0.046), (0.0026, 0.0024, 0.0048), rot=(0, 24 * s, 0), sub=2), LINE, fuse=False)
    return h


def sickle(b, t, bone, O, I, cols, thick=0.022, y=0.0, X=None, n=40, sharp=2):
    """A curved blade between its back O and its keen edge I, both lines of places: cols the colours across it, each
    (from, to, colour), crisp where they meet; the corner of I at index sharp stays a corner."""
    O = spline(O, n=n); J = np.array(I, float); a, c = spline(J[:sharp + 1], n=61), spline(J[sharp:], n=61); la, lc = [np.linalg.norm(np.diff(q, axis=0), axis=1).sum() for q in (a, c)]; m = max(int(round(n * la / (la + lc))), 3)
    I = np.concatenate([a[np.linspace(0, 60, m).astype(int)], c[np.linspace(0, 60, n - m + 1).astype(int)][1:]]); W = [(f, k) for (f, e, k) in cols for f in (f + 1e-4, (f + e) / 2, e - 1e-4)]
    m_ = np.cross(np.gradient(O, axis=0), I - O).sum(0); N = unit(*m_); w = np.array([q[0] for q in W]); u = np.linspace(0, 1, n)
    h = thick / 2 * np.interp(w, [0, 0.1, 0.35, 1], [0.35, 0.95, 1.0, 0.06])[None] * np.interp(u, [0, 0.75, 1], [1, 0.85, 0.12])[:, None]; P = O[:, None] + (I - O)[:, None] * w[None, :, None]
    R = np.concatenate([P + N * h[..., None], (P - N * h[..., None])[:, ::-1]], 1); k = R.shape[1]; C = np.array([srgb(q[1]) for q in W]); C = np.tile(np.concatenate([C, C[::-1]]), (n, 1))
    F = [[i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j] for i in range(n - 1) for j in range(k)] + [list(range(k))[::-1], [(n - 1) * k + j for j in range(k)]]
    b.add("sickle" + t, outward((R.reshape(-1, 3), F)), None, bone, tint=C, fuse=False, surface="shell")


COLS = [(0, 0.09, GREENLT), (0.09, 0.24, GREEN), (0.24, 0.56, WHITE), (0.56, 0.6, "#6E7478"), (0.6, 0.9, "#CDD1D1"), (0.9, 1.0, WHITEDK)]
OUTER = [(300, 281), (316, 268), (338, 274), (356, 296), (392, 304), (424, 320), (444, 350), (448, 385), (436, 416), (410, 445), (371, 474)]
INNER = [(296, 297), (310, 322), (322, 352), (348, 346), (374, 360), (388, 385), (391, 412), (384, 444), (371, 474)]


def add_arms(b):
    # the right one let down before it, as the picture's; the left one the same blade turned over and up, held out
    turn = math.radians(-103); J = np.array([300.0, 288.0]); E, W = np.array([-0.165, -0.035, 0.49]), np.array([-0.205, -0.075, 0.545])
    def up(p):
        d = (np.array(p, float) - J) * Q * 0.95 * (-1, -1); a = turn; d = np.array([d[0] * math.cos(a) - d[1] * math.sin(a), d[0] * math.sin(a) + d[1] * math.cos(a)]); return W + np.array([d[0] * 0.95, -0.02 + 0.12 * d[0], d[1]])
    down = lambda p: at(*p) * (1, 0, 1) + (0.006, -0.085 + 0.35 * (p[0] - 300) * Q * 0.6, 0.02)
    sickle(b, "R", "armR", [down(p) for p in OUTER], [down(p) for p in INNER], COLS); sickle(b, "L", "armL", [up(p) for p in OUTER], [up(p) for p in INNER], COLS)
    r = down((303, 288)); e = np.array([0.128, -0.05, 0.462])
    for s, t, S, E_, W_ in ((1, "R", (0.09, -0.02, 0.5), e, r), (-1, "L", (-0.09, -0.02, 0.51), E, W)):
        S, E_, W_ = np.array(S), np.array(E_), np.array(W_); b.add("arm" + t, tube([S, E_, W_], [0.034, 0.0265, 0.025], seg=16), GREEN, "arm" + t); b.add("cuff" + t, ell(W_, (0.037, 0.034, 0.036)), GREEN, "arm" + t)
    b.paint(lambda P: 0.4 * inside(P[:, 2] - 0.46, 0.03), GREENDK)


def add_wings(b):
    for s in (1, -1):
        t = "R" if s > 0 else "L"
        for n, o, d, L, w, bend in (("up", (0.034, 0.05, 0.545), (0.76, 0.5, 0.52), 0.42, 0.088, 0.05), ("low", (0.034, 0.055, 0.52), (0.82, 0.54, 0.2), 0.32, 0.096, 0.03)):
            o, d = over(o, s), over(unit(*d), s); dn = np.array([0, 0, -1.0]); dn = unit(*(dn - d * (dn @ d))); q = np.linspace(0, 1, 9); lead = o + d * (q * L)[:, None] - dn * (bend * np.sin(q * math.pi))[:, None]; f = np.interp(q, [0, 0.15, 0.45, 0.72, 0.9, 1], [0.1, 0.42, 0.95, 0.9, 0.46, 0.0]); trail = o + d * (q * L)[:, None] + dn * (w * f - bend * np.sin(q * math.pi) * 0.5 + 0.004)[:, None]
            (V, F), u, x = fin(lead.tolist(), trail.tolist(), 0.0105, per=3); b.add(f"wing{n}{t}", (V, F), None, "wing" + t, tint=ramp(x, [(0, "#D8C078"), (0.3, "#E9D590"), (1, "#F1E3AE")]), fuse=False, surface="skin")
            if n == "up":
                b.add("edge" + t, outward(tube(lead, np.interp(q, [0, 0.2, 1], [0.0125, 0.0115, 0.0025]), seg=9, per=3)), GREEN, "wing" + t, fuse=False, surface="shell")


EYE = [(-1.0, -0.72), (-0.45, -0.16), (0.1, 0.3), (0.62, 0.78), (0.95, 1.0), (1.0, 0.4), (0.78, -0.24), (0.3, -0.72), (-0.4, -0.95)]


def look(u, v):
    c = np.tile(srgb("#EFF1EE"), (len(u), 1)); m = inside(np.hypot((u + 0.24) / 0.34, (v + 0.3) / 0.62) - 1, 0.12)[:, None]; c = c * (1 - m) + srgb("#141A14") * m
    m = inside(np.hypot((u + 0.3) / 0.1, (v + 0.1) / 0.16) - 1, 0.2)[:, None]; return c * (1 - m) + m


def scyther(src, out, belly=1.0):
    k = Kit(src, coat="shell"); b = g.Bird(k)
    c, ax, L = add_body(b, belly); add_legs(b); h = add_head(b); tree = sibling("abyssaurus").only(b, ("abdomen",), 0.0072)
    for i, q in enumerate((-0.08, 0.38 if belly > 1 else 0.4)):                                           # the abdomen's two seams, each dipping to the front
        ringed(b, tree, f"seam{i}", c + ax * L * q, ax + np.array([0, 0.28, 0.0]), -178, 178, 0.0034, "body", colour=LINE, ref=(0, 1, 0), n=33, far=0.2)
    add_wings(b)
    follow(k, lambda: b.build(voxel=0.0072, smooth=4, band=0.005, wband=0.026), ("seam",))
    P = [h.at((0.0375 * s, -0.076, 0.0005)) for s in (1, -1)]; N = [h.way((0.62 * s, -1, 0.2)) for s in (1, -1)]
    eyes5(b, k.name, list(zip(P, N)), (0.034, 0.0265), EYE, look, GREEN, INK, rim=INK, rimwide=1.16, cut=(0.14, 0.6), shut=0.9, lw=0.2)
    add_arms(b); ob = b.build(voxel=0.0072, smooth=4, band=0.005, wband=0.026, name="arms"); share(ob, "armR", "body", 0.6); share(ob, "armL", "body", 0.6)
    k.export(out)


if __name__ == "__main__":
    scyther(*args())
