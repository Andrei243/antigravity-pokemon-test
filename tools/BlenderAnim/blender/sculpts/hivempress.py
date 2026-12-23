# Hivempress (No. 2416 of our own, grown from Vespiquen) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/hivempress.py -- <the export's Hivempress.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2416-Hivempress.jpg) and its three views: Vespiquen crowned. The bell of
# comb has become a ball gown of three layers: a wide skirt to the floor, over it the second tier in scallops, over that two
# great overskirts parted before and behind, every one of comb that darkens to its hem and is edged with gold, with honey
# alight in some cells and running from them. A black bodice with plates of gold, a collar of golden fur, four jointed arms
# (one held out, one at its side, two folded at the waist), a wasp's long face with great dark eyes, a tall black crown
# with lit cells in it, and four wings that hang behind as a train.
# The comb's colours, the narrow black waist and the wings of Vespiquen are kept; its red gem is the amber one at the throat.
# It hovers where the export does. Joints: body (0, 0, 0.599), wing (0.06, 0.06, 0.957), arm (0.07, -0.02, 0.913), head (0, -0.01, 0.98).
# Bell (a skirt to lay comb on) and its comb are for other scripts too.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, sheet, hull, lathe, srgb, unit, on_ell, spline, outward, sibling, args

g_ = sibling("glacirune")
Bird, ramp, vane = g_.Bird, g_.ramp, g_.vane
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
lick, lay = sibling("kirinine").lick, sibling("pyreon").lay
ease_wings = sibling("ocellwing").ease_wings

GOLD, GOLD2, GOLD3 = "#DFA03A", "#B87826", "#F2C35C"
CELL, CELL2, CELL3 = "#C98A30", "#7E4E20", "#452814"
HONEY, HONEY2, HOT = "#FF9A1C", "#F27A12", "#FFD468"
BLACK, BLACK2, TAN, TAN2, TAN3 = "#2C262B", "#453C40", "#BC9052", "#8E6636", "#D9B377"
FUR, FUR2, FUR3 = "#F3BE3A", "#D9992A", "#FBD468"
WING, WING2, VEIN = "#F8E6A8", "#E2A640", "#B9812F"
EYE, LIT = "#241711", (1.0, 0.55, 0.1)
D = math.radians


# ==== the gown ====================================================================================================================
class Bell:
    """A skirt: its radius at each height, a little shallower than wide; place(a, z, lift) with a in radians round from the front toward +X."""

    def __init__(self, zs, rs, depth=0.88):
        q = spline([(z, r, 0) for z, r in zip(zs, rs)], per=10); o = np.argsort(q[:, 0]); self.z, self.r, self.depth = q[o, 0], q[o, 1], depth

    def R(self, z):
        return np.interp(z, self.z, self.r)

    def place(self, a, z, lift=0.0):
        r = self.R(z) + lift
        return np.stack([np.sin(a) * r, -np.cos(a) * r * self.depth, np.broadcast_to(z, np.shape(r)) + 0.0], -1)

    def normal(self, a, z):
        s = (self.R(z + 0.012) - self.R(z - 0.012)) / 0.024
        return unit(math.sin(a), -math.cos(a) / self.depth, -s)

    def rows(self, n, top, low):
        """Heights for rows of comb with n cells round: each as far under the last as its own cells are high, so every cell is a true hexagon."""
        out, z = [], top
        while z > low:
            p = 2 * math.pi * self.R(z) / n; out.append((z, p)); s = (self.R(z + 0.01) - self.R(z - 0.01)) / 0.02
            z -= 0.866 * p / math.sqrt(1 + s * s)
        return out


def cells(b, name, places, bone, lit=False, mirror=False):
    """Comb as one piece: (middle, normal, corner radius, colour) each, a flat hexagon standing point up, or a lit bead of honey."""
    V, F, C = [], [], []
    for c, n, r, col in places:
        x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x); o = len(V); col = srgb(col) if isinstance(col, str) else col
        rings = [(1.0, -0.006, 0.8), (0.97, 0.004, 0.86), (0.8, 0.0045, 1.0)] if not lit else [(1.0, -0.006, 0.8), (0.98, 0.006, 0.9), (0.7, 0.015, 1.0)]
        for g, h, k in rings:
            for i in range(6):
                q = D(30 + 60 * i); V.append(c + x * r * g * math.cos(q) + y * r * g * math.sin(q) + n * h); C.append(srgb(HONEY2) if lit and g > 0.9 else srgb(HONEY) if lit else col * k)
        V += [c + n * (0.018 if lit else 0.0045) + (y * r * 0.2 if lit else 0)]; C.append(srgb(HOT) if lit else col)
        for j in range(2):
            F += [[o + j * 6 + i, o + j * 6 + (i + 1) % 6, o + j * 6 + 6 + (i + 1) % 6, o + j * 6 + 6 + i] for i in range(6)]
        F += [[o + 12 + i, o + 12 + (i + 1) % 6, o + 18] for i in range(6)] + [[o + i for i in range(5, -1, -1)]]
    b.add(name, (np.array(V), F), None, bone, tint=np.array(C), fuse=False, mirror=mirror, surface="shell", **(dict(glow=LIT) if lit else {}))


def tier(b, name, bell, a0, a1, top, hem, lift, n, honey, drips, mirror=False, nu=60, nv=9, rim=0.0105, thick=0.014, step=0.0, deep=(CELL, CELL2, CELL3)):
    """One layer of the gown between two angles, its upper edge at top and its hem hem(a): the ground, the comb, the honey and a rolled gold edge."""
    k = b.k; A = np.linspace(a0, a1, nu); Z1 = np.array([hem(a) for a in A])
    def at(u, v):
        a = a0 + (a1 - a0) * u; z = top + (np.interp(a, A, Z1) - top) * v; return bell.place(a, z, lift)
    V, F = outward(sheet(at, nu, nv, thick)); low = min(Z1)
    t = np.clip((top - V[:, 2]) / (top - low), 0, 1)
    b.add(name, (V, F), None, "body", tint=ramp(t, [(0, GOLD), (0.55, GOLD), (1, GOLD2)]), fuse=False, mirror=mirror, surface="shell")
    k.add(name + "rim", outward(tube(bell.place(A, Z1, lift), np.full(nu, rim), seg=7, per=1)), GOLD3, "body", fuse=False, mirror=mirror, surface="shell")
    plain, lit = [], []; w = 2 * math.pi / n; face = lift + thick / 2
    for i, (z, p) in enumerate(bell.rows(n, top - 0.012, low)):
        r = p / math.sqrt(3)
        for j in range(n):
            a = (j + 0.5 * (i % 2) + step) * w; a = a - 2 * math.pi if a > math.pi + 1e-6 else a
            q = a if a0 <= a <= a1 else a + 2 * math.pi if a0 <= a + 2 * math.pi <= a1 else None
            if q is None or z - r * 0.86 < np.interp(q, A, Z1) - rim * 0.6 or (a0 > -3 and (q - a0 < w * 0.42 or a1 - q < w * 0.42)):
                continue
            c, nr = bell.place(np.array(a), np.array(z), face), bell.normal(a, z)
            if (i, round(j + 0.5 * (i % 2), 1)) in honey:
                lit.append((c, nr, r * 0.9, HONEY))
            else:
                plain.append((c, nr, r * 0.87, ramp([(top - z) / (top - low)], [(0, deep[0]), (0.5, deep[1]), (1, deep[2])])[0]))
    cells(b, name + "comb", plain, "body", mirror=mirror)
    if lit:
        cells(b, name + "honey", lit, "body", lit=True, mirror=mirror)
    rows = bell.rows(n, top - 0.012, low)
    for m, (i, j, L) in enumerate(drips):                                           # honey running down from a lit cell
        z, p = rows[i]; a = (j + step) * w; Q = [bell.place(np.array(a), np.array(z - q), face + 0.006) for q in (0.01, 0.03, L * 0.75, L)]
        k.add(f"{name}drip{m}", outward(tube(Q, [0.012, 0.0085, 0.0075, 0.0125], seg=8, per=3)), HONEY, "body", fuse=False, mirror=mirror, glow=LIT, surface="shell")


UNDER = Bell([0.66, 0.6, 0.5, 0.4, 0.3, 0.225, 0.18, 0.155], [0.13, 0.215, 0.285, 0.314, 0.338, 0.365, 0.392, 0.414])
OVER = Bell([0.845, 0.825, 0.79, 0.74, 0.68, 0.6, 0.5, 0.41], [0.055, 0.1, 0.158, 0.208, 0.248, 0.288, 0.324, 0.344])


def add_gown(b):
    wave = lambda P: (lambda q: lambda a: float(np.interp(a, q[:, 0], q[:, 1])))(spline([(D(x), z, 0) for x, z in P], per=8))
    # the floor-length skirt, its hem in ten shallow lobes
    tier(b, "skirt", UNDER, -math.pi, math.pi, 0.587, lambda a: 0.17 + 0.017 * abs(math.sin(5 * a)) ** 1.4, 0.0, 26,
         {(2, 1), (3, 0.5), (3, 1.5), (4, 1), (2, 24), (3, 23.5), (4, 24), (3, 4.5), (4, 4), (2, 6), (3, 6.5), (4, 9), (3, 9.5), (3, 20.5), (4, 20), (3, 12.5), (4, 13), (3, 16.5), (4, 16)},
         [(4, 1, 0.085), (4, 4, 0.08), (4, 24, 0.075), (4, 9, 0.08), (4, 13, 0.075)], nu=121)
    # the second tier: a pointed panel before and behind, two scallops at each side
    hem2 = wave([(0, 0.425), (12, 0.44), (26, 0.478), (36, 0.508), (48, 0.478), (66, 0.462), (84, 0.472), (98, 0.5), (112, 0.474), (130, 0.462), (146, 0.476), (156, 0.5), (168, 0.462), (180, 0.445)])
    tier(b, "second", OVER, -math.pi, math.pi, 0.796, lambda a: hem2(abs(a)), 0.0, 22, {(5, 0.5), (6, 1), (6, 0), (4, 0), (7, 3.5), (7, 18.5), (7, 11.5)}, [(4, 0, 0.075)], nu=121)
    # the overskirts, parted before and behind
    hem1 = wave([(5, 0.79), (12, 0.725), (22, 0.655), (36, 0.602), (55, 0.572), (80, 0.562), (110, 0.566), (135, 0.59), (152, 0.65), (165, 0.725), (174, 0.79)])
    tier(b, "over", OVER, D(5), D(174), 0.815, hem1, 0.021, 22, {(3, 2.5), (4, 2), (5, 3.5), (6, 4), (6, 3), (5, 6.5), (6, 7), (4, 8)}, [(4, 2, 0.055)], mirror=True, nu=64)
    k = b.k
    k.add("floor", lathe((0, 0, 0.168), (0, 0, 1), [(0, 0.05), (0.36, 0.03), (0.375, 0.0), (0, 0.0)], seg=36), CELL3, "body", fuse=False, surface="shell")
    for p in k.parts[-1:]:
        p["V"][:, 1] *= 0.88


# ==== the figure ==================================================================================================================
H, HR = np.array([0, -0.04, 1.108]), np.array([0.066, 0.074, 0.074])


def add_body(b):
    k = b.k
    k.add("waist", tube([(0, 0.0, 0.8), (0, 0.0, 0.862), (0, -0.002, 0.925)], [0.07, 0.054, 0.066], seg=24), BLACK, "body")
    k.add("bust", ell((0, -0.006, 0.95), (0.092, 0.07, 0.062)), BLACK, "body")
    k.add("neck", tube([(0, 0.0, 0.98), (0, -0.015, 1.06)], [0.045, 0.04]), BLACK2, "head")
    # the wasp's face: a long wedge between two great eyes
    def wedge(V):
        V = V.copy(); t = np.clip(-V[:, 2], 0, 1); V[:, 0] *= 1 - 0.38 * t; V[:, 1] -= 0.18 * t; return V
    k.add("skull", ell(H, HR, deform=wedge), TAN, "head")
    k.add("muzzle", ell((0, -0.1, 1.06), (0.035, 0.036, 0.042), rot=(-14, 0, 0)), TAN3, "head")
    k.add("eyeball", ell((0.05, -0.074, 1.112), (0.034, 0.038, 0.044)), TAN, "head", mirror=True)
    # the collar, a thick roll of fur that meets low on the breast
    P = [(0.0, -0.093, 0.972), (0.06, -0.09, 0.99), (0.118, -0.04, 1.02), (0.128, 0.035, 1.045), (0.075, 0.095, 1.058), (0.0, 0.112, 1.062)]
    k.add("collar", tube(P, [0.036, 0.05, 0.057, 0.06, 0.06, 0.06], seg=18), FUR, "body", mirror=True)
    k.paint(lambda Q: 0.55 * np.clip((1.0 - Q[:, 2]) / 0.05, 0, 1), FUR2, on=["collar"])


def add_collar(b):
    k = b.k; P = [(0.0, -0.093, 0.972), (0.06, -0.09, 0.99), (0.118, -0.04, 1.02), (0.128, 0.035, 1.045), (0.075, 0.095, 1.058), (0.0, 0.112, 1.062)]
    L = spline(P, n=40); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); R = np.interp(np.arange(40), np.linspace(0, 39, 6), [0.036, 0.05, 0.057, 0.06, 0.06, 0.06]); m = 0
    for i, t in enumerate(np.linspace(0.03, 0.97, 11)):
        j = int(t * 39); out = unit(L[j][0], L[j][1] + 0.0, 0.0); up = np.array([0, 0, 1.0])
        for q in ((-52, 8, 62) if i % 2 else (-24, 34)):
            n = out * math.cos(D(q)) + up * math.sin(D(q)); n = unit(*(n - T[j] * (n @ T[j])))
            d = (out * 0.55 - up * 1.0 if q < 20 else out * 0.9 + up * (0.2 if q < 50 else 0.7)) + T[j] * (0.35 if i < 6 else -0.2)
            lay(k, f"fur{m}", L[j] + n * (R[j] - 0.004), n, d, 0.052, 0.0165, (FUR, FUR3, FUR)[m % 3], "body", flick=0.24, f=0.6, mirror=True); m += 1


def add_dress(b, tree):
    """The bodice's gold: plates down the front, a trimmed neckline, bands behind, the amber at the throat."""
    k = b.k
    def on(x, z, back=False, lift=0.0):
        s = 1 if back else -1; h = tree.ray_cast(Vector((x, 0.6 * s, z)), Vector((0, -s, 0)))
        return np.array(h[0]) + np.array([0, lift * s, 0]) if h[0] is not None else np.array([x, 0.05 * s, z])
    for i, (z, w) in enumerate(((0.918, 0.038), (0.89, 0.035), (0.862, 0.032), (0.836, 0.031))):
        top, low = [], []
        for g in (-1, -0.5, 0, 0.5, 1):
            top.append(on(g * w, z + 0.02 - 0.012 * abs(g) * -1, lift=0.004)); low.append(on(g * w * 0.92, z - 0.017 + 0.02 * abs(g), lift=0.016))
        k.add(f"plate{i}", hull(top + low + [p + (0, 0.02, 0) for p in top + low], merge=4), HONEY if i % 2 else "#F0A02C", "body", fuse=False, surface="shell")
    for s in (1, -1):
        for i, P in enumerate((((0.004, 0.932), (0.03, 0.952), (0.062, 0.962), (0.084, 0.958)), ((0.05, 0.93), (0.058, 0.9), (0.047, 0.868), (0.05, 0.832)), ((0.04, 0.945), (0.052, 0.932), (0.046, 0.915)))):
            Q = [on(x * s, z, lift=0.001) for x, z in P]; k.add(f"trim{i}{s}", tube(Q, [0.0055] * (len(Q) - 1) + [0.0035], seg=6, per=4), GOLD3, "body", fuse=False, surface="metal")
        for i, z in enumerate((0.945, 0.905, 0.868)):
            Q = [on(x * s, z + 0.35 * x, True, 0.001) for x in (0.0, 0.02, 0.042)]; k.add(f"backband{i}{s}", tube(Q, [0.007, 0.0065, 0.004], seg=6, per=3), GOLD, "body", fuse=False, surface="metal")
    c = np.array([0, -0.135, 0.968]); ring = lambda r, y: [c + np.array([math.sin(D(60 * i)) * r * 0.82, y, math.cos(D(60 * i)) * r * 1.2]) for i in range(6)]
    k.add("frame", hull(ring(0.03, 0.014) + ring(0.028, -0.004) + ring(0.024, -0.008)), GOLD, "body", fuse=False, surface="metal")
    k.add("amber", hull(ring(0.021, 0.0) + ring(0.019, -0.012) + ring(0.01, -0.018)), HONEY, "body", fuse=False, glow=LIT, surface="shell")


def add_arms(b):
    k = b.k
    def limb(tag, bone, P, R, m=1):
        """Shoulder to wrist: two tapering lengths of chitin with a dark joint between them, a spur at the elbow."""
        S, E, W = (np.array(p, float) for p in P); r = R
        k.add(tag + "up", tube([S, (S + E) / 2, E], [r * 1.02, r * 1.12, r * 0.85], seg=12, per=4), TAN, bone, fuse=False, surface="shell")
        k.add(tag + "joint", ell(E, (r * 1.02,) * 3, sub=2), BLACK2, bone, fuse=False, surface="shell")
        d = unit(*(W - E)); k.add(tag + "low", tube([E + d * r * 0.5, E + (W - E) * 0.32, W], [r * 0.95, r * 1.25, r * 0.72], seg=12, per=4), TAN, bone, fuse=False, surface="shell")
        o = unit(*(E - S)) - d * 0.6; k.add(tag + "spur", lick([E + d * r * 1.6, E + d * r * 0.4 + o * r * 1.3, E - d * r * 0.8 + o * r * 2.2], [r * 0.75, r * 0.6, 0.0015], np.cross(d, o), 0.6), TAN3, bone, fuse=False, surface="shell")
        k.add(tag + "cuff", ell(W, (r * 0.82,) * 3, sub=2), BLACK2, bone, fuse=False, surface="shell")
    def hand(tag, bone, W, d, up, spread, L=0.062):
        W, d = np.array(W, float), unit(*d); up = np.array(up, float); up = unit(*(up - d * (up @ d))); x = np.cross(d, up); c = W + d * 0.024
        k.add(tag + "palm", tube([W + d * 0.004, c, W + d * 0.036], [0.0125, 0.0175, 0.0145], seg=10, per=3), TAN, bone, fuse=False, surface="shell")
        for i, g in enumerate((-1, 0, 1)):
            e = unit(*(d + x * g * spread)); o = c + x * g * 0.0105 + d * 0.008
            k.add(f"{tag}finger{i}", lick([o, o + e * L * 0.45 + up * 0.007, o + e * L * 0.8 + up * 0.002, o + e * L - up * 0.007], [0.0088, 0.0085, 0.0068, 0.001], up, 0.95), TAN if g else TAN3, bone, fuse=False, surface="shell")
        o = c - x * 0.012; k.add(f"{tag}thumb", lick([o, o - x * 0.02 + d * 0.012 + up * 0.012, o - x * 0.022 + d * 0.034 + up * 0.016], [0.0085, 0.0078, 0.001], up, 0.95), TAN, bone, fuse=False, surface="shell")
    # one arm held out, palm up; one hanging at its side clear of the gown
    limb("held", "armL", [(-0.098, -0.005, 0.952), (-0.196, -0.055, 0.872), (-0.272, -0.13, 0.932)], 0.0195); hand("held", "armL", (-0.272, -0.13, 0.932), (-0.75, -0.5, 0.42), (0.35, 0.1, 1), 0.42)
    limb("hung", "armR", [(0.098, -0.005, 0.952), (0.196, -0.035, 0.862), (0.268, -0.1, 0.758)], 0.0195); hand("hung", "armR", (0.268, -0.1, 0.758), (0.3, -0.12, -1), (0.75, -0.6, 0.2), 0.3)
    # two folded before the waist, the one hand on the other
    limb("fold1", "body", [(0.07, -0.02, 0.905), (0.148, -0.085, 0.842), (0.05, -0.19, 0.822)], 0.0175); hand("fold1", "body", (0.05, -0.19, 0.822), (-0.85, -0.28, -0.42), (-0.2, -0.9, 0.35), 0.22, 0.054)
    limb("fold0", "body", [(-0.07, -0.02, 0.905), (-0.148, -0.085, 0.838), (-0.05, -0.18, 0.806)], 0.0175); hand("fold0", "body", (-0.05, -0.18, 0.806), (0.8, -0.25, -0.6), (0.2, -0.9, 0.3), 0.22, 0.05)
    for s, bone in ((1, "armR"), (-1, "armL")):
        k.add(f"cap{s}", ell((0.098 * s, -0.004, 0.955), (0.036, 0.042, 0.036), rot=(0, 24 * s, 0), sub=3), BLACK, bone, fuse=False, surface="shell")
        q = [np.array([0.098 * s, -0.004, 0.955]) + np.array([s * (0.012 + 0.022 * math.cos(t) * 0.5), 0.043 * math.sin(t), -0.022 + 0.006 * math.cos(2 * t)]) * (1.02, 1.02, 1) + np.array([s * 0.016, 0, 0]) for t in np.linspace(-1.9, 1.9, 9)]
        k.add(f"captrim{s}", tube(q, np.full(9, 0.005), seg=6, per=2), GOLD3, bone, fuse=False, surface="metal")


def add_crown(b):
    k = b.k; z0, c = 1.148, np.array([0, -0.012, 0])
    peaks = [(0, 0.219, 20), (45, 0.196, 14), (-45, 0.196, 14), (92.5, 0.19, 15), (-92.5, 0.19, 15), (137.5, 0.168, 14), (-137.5, 0.168, 14), (180, 0.18, 15)]
    def top(a):
        d = np.degrees(a); h = np.full_like(d, 0.098)
        for p, g, w in peaks:
            q = np.abs((d - p + 180) % 360 - 180) / w; h = np.maximum(h, 0.098 + (g - 0.098) * np.clip(1 - q, 0, 1) ** 1.25)
        for p, g, w in ((-15, 0.158, 5.5), (15, 0.158, 5.5)):                                      # the barbs at the front point's shoulders
            q = np.abs((d - p + 180) % 360 - 180) / w; h = np.maximum(h, 0.098 + (g - 0.098) * np.clip(1 - q, 0, 1))
        return h
    rad = lambda h: 0.062 + 0.5 * h + 0.1 * np.maximum(h - 0.1, 0)
    def at(u, v):
        a = (u - 0.5) * 2 * math.pi; h = top(a) * v; r = rad(h); f = 1 - 0.14 * np.maximum(np.cos(a), 0)
        return c + np.stack([np.sin(a) * r, -np.cos(a) * r * f + 0.12 * h * 0.35, z0 + h], -1)
    V, F = outward(sheet(lambda u, v: at(np.clip(u, 0, 1), v), 145, 7, 0.016)); m = len(V) // 2; mid = (V[:m] + V[m:]) / 2
    thin = np.tile((1 - 0.85 * np.linspace(0, 1, 7) ** 3), 145)[:, None]; V = np.vstack([mid + (V[:m] - mid) * thin, mid + (V[m:] - mid) * thin])      # drawn to points
    b.add("crown", (V, F), None, "head", tint=ramp((V[:, 2] - z0) / 0.2, [(0, BLACK), (0.6, BLACK2), (1, BLACK)]), fuse=False, surface="shell")
    k.add("crownfill", ell((0, -0.008, 1.165), (0.074, 0.072, 0.05), sub=3), BLACK, "head", fuse=False, surface="shell")
    lit, dark = [], []; n = 11; w = 2 * math.pi / n
    for i, h in enumerate((0.03, 0.0665, 0.107)):
        for j in range(n):
            a = ((j + 0.5 * (i % 2)) * w + math.pi) % (2 * math.pi) - math.pi
            if i == 2 and h + 0.02 > top(np.array([a]))[0] - 0.012:
                continue
            q = lambda da, dh: c + np.array([math.sin(a + da) * rad(h + dh), -math.cos(a + da) * rad(h + dh) * (1 - 0.14 * max(math.cos(a + da), 0)) + 0.042 * (h + dh), z0 + h + dh])
            nr = unit(*np.cross(q(0.05, 0) - q(-0.05, 0), q(0, 0.01) - q(0, -0.01)))
            back = abs(a) > 2.0
            (dark if (back and (i + j) % 3) or (i == 0 and j in (3, 9)) else lit).append((q(0, 0) + nr * 0.0075, nr, 0.0205 + 0.0015 * i, CELL2))
    q = lambda dh: c + np.array([0, -rad(0.152 + dh) * 0.86 + 0.042 * (0.152 + dh), z0 + 0.152 + dh]); lit.append((q(0) + (0, -0.0075, 0), unit(0, -1, -0.25), 0.017, HONEY))
    cells(b, "crownhoney", lit, "head", lit=True); cells(b, "crowncells", dark, "head")


def add_head(b, tree):
    k = b.k
    for s in (1, -1):
        # antennae: up from the brow, bent at the elbow, a hooked end hanging before the crown's sides
        P = [(0.022 * s, -0.094, 1.158), (0.046 * s, -0.135, 1.2), (0.075 * s, -0.165, 1.252)]
        k.add(f"feeler{s}", tube(P, [0.0095, 0.0085, 0.0085], seg=8, per=4), TAN, "head", fuse=False, surface="shell")
        k.add(f"feelerjoint{s}", ell(P[2], (0.0115,) * 3, sub=2), TAN2, "head", fuse=False, surface="shell")
        k.add(f"feelerend{s}", tube([P[2], (0.108 * s, -0.178, 1.244), (0.132 * s, -0.182, 1.212)], [0.0085, 0.0085, 0.01], seg=8, per=4), TAN, "head", fuse=False, surface="shell")
        k.add(f"feelerhook{s}", lick([(0.13 * s, -0.182, 1.217), (0.139 * s, -0.184, 1.194), (0.134 * s, -0.19, 1.168)], [0.0115, 0.0105, 0.001], (0, 1, 0), 0.9), TAN2, "head", fuse=False, surface="shell")
        # mandibles
        k.add(f"jaw{s}", lick([(0.027 * s, -0.112, 1.05), (0.042 * s, -0.135, 1.028), (0.034 * s, -0.148, 1.006), (0.008 * s, -0.15, 0.998)], [0.0135, 0.0135, 0.0105, 0.001], (0, 0.6, 0.8), 0.9), TAN3, "head", fuse=False, surface="shell")
        # the plates of its face, dark lines
        for i, P in enumerate((((0.0, 1.128), (0.012, 1.108), (0.022, 1.086)), ((0.022, 1.086), (0.034, 1.068)))):
            Q = []
            for x, z in P:
                h = tree.ray_cast(Vector((x * s, -0.6, z)), Vector((0, 1, 0))); Q.append(np.array(h[0]) + (0, -0.0004, 0))
            k.add(f"seam{i}{s}", tube(Q, np.linspace(0.0028, 0.0022, len(Q)), seg=5, per=3), TAN2, "head", fuse=False)


def add_wings(b):
    # four wings hung behind as a train, the longer pair beneath
    k = b.k
    for name, P, W in (("lowwing", [(0.032, 0.088, 0.965), (0.13, 0.19, 0.78), (0.28, 0.3, 0.56), (0.41, 0.37, 0.375), (0.455, 0.385, 0.29)], [0.018, 0.05, 0.078, 0.074, 0.03]),
                       ("upwing", [(0.045, 0.082, 0.975), (0.15, 0.15, 0.84), (0.268, 0.215, 0.69), (0.352, 0.255, 0.565), (0.378, 0.262, 0.515)], [0.02, 0.055, 0.082, 0.072, 0.028])):
        L = spline(P, n=22); w = spline([(q, 0, 0) for q in W], n=22)[:, 0]; w[-1] = 0.006; face = unit(0.45, 1.0, 0.3)
        (V, F), t, u, f = vane(L, w * 0.85, w * 1.15, face, 0.011)
        b.add(name, (V, F), None, "wing{s}", tint=ramp(t, [(0, WING2), (0.35, "#EDBE62"), (0.75, WING), (1, "#FBF0C8")]), fuse=False, mirror=True, surface="leaf")
        T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); X = np.cross(face, T); X /= np.linalg.norm(X, axis=1, keepdims=True); N = np.cross(T, X)
        # the veins stand through it, to show on both faces
        def vein(tag, js, gs, r):
            Q = np.array([L[j] + X[j] * g * w[j] for j, g in zip(js, gs)]); d = np.array([1.0]); Z = spline(Q, per=3); m = len(Z); G = np.interp(np.linspace(0, 1, m), [0, 0.8, 1], [1, 0.8, 0.4]) * r
            i = np.interp(np.linspace(0, len(js) - 1, m), np.arange(len(js)), js).astype(int); (V2, F2), *_ = vane(Z, G, G, N[i].mean(0), 0.0165)
            k.add(f"{name}{tag}", (V2, F2), VEIN, "wing{s}", fuse=False, mirror=True, surface="leaf")
        vein("edge", (0, 5, 10, 15, 20), (-0.7, -0.8, -0.82, -0.84, -0.8), 0.0052); vein("edge2", (0, 5, 10, 15, 20), (0.7, 1.05, 1.1, 1.1, 1.0), 0.0045)
        vein("mid", (0, 5, 10, 15, 19), (0, 0.05, 0.0, -0.1, -0.2), 0.0042)
        vein("a", (6, 9, 13), (0.04, 0.45, 1.05), 0.0035); vein("b", (10, 13, 17), (0, 0.4, 1.0), 0.0035); vein("c", (8, 11, 14), (0.02, -0.35, -0.8), 0.0035)


def add_eyes(b):
    k = b.k; places = []; p, n = on_ell((0.05, -0.074, 1.112), (0.034, 0.038, 0.044), (0.62, -0.9, 0.12))
    for s in (1, -1):
        q = p * (s, 1, 1); m = unit(n[0] * s * 0.9, n[1], n[2] * 0.4); places.append((steady(k, q, m, reach=0.003), m))
    dark, amber, white = srgb(EYE), srgb("#7A4A22"), np.array([1.0, 1.0, 1.0])
    def look(u, v):
        c = np.tile(dark, (len(u), 1))
        c[(u / 0.72) ** 2 + ((v + 0.52) / 0.36) ** 2 < 1] = amber
        c[((u + 0.22) / 0.3) ** 2 + ((v - 0.3) / 0.24) ** 2 < 1] = white
        return c
    almond = [(math.cos(t) * (1.0 if math.cos(t) > 0 else 0.92), math.sin(t) + 0.12 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
    def one(state):
        shape = [(u, min(v, (0.12 if state == "Fierce" else 0.72) + (0.55 if state == "Fierce" else 0.4) * u)) for u, v in almond]
        shown = state in ("Open", "Fierce")
        lay_eyes(k, "Open" if shown else state, places, (0.0325, 0.0395), shape, look, TAN, "#1A100C", rimwide=1.1, line=0.2)
    k.eye_states(one)


def hivempress(src, out):
    k = Kit(src, coat="shell"); b = Bird(k)
    add_body(b); tree = b.skin(0.0066, smooth=4)
    add_collar(b); add_dress(b, tree); add_gown(b); add_arms(b); add_crown(b); add_head(b, tree); add_wings(b)
    b.build(voxel=0.0066, smooth=4, band=0.005, wband=0.04)
    ease_wings(k, 0.3)
    add_eyes(b)
    k.export(out)


if __name__ == "__main__":
    hivempress(*args())
