# Pyrevant (No. 2146 of our own, grown from Moltres) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pyrevant.py -- <the export's Pyrevant.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2146-Pyrevant.jpg): Moltres burnt down to ash and risen out of it: a
# slender charcoal bird with a long bowed neck, its throat still a coal and lines of fire split open on its neck, breast
# and thighs; a shock of flame feathers for a crest, black-red at their points, inside a broken ring of embers; wings
# white hot at the arm that cool through gold and orange to a blood red; and for a tail three long streamers of fire,
# white at the root, that swing out and curl under at their ends.
# The frame, the wing, the feather, the leg, the beak and the eye are Glacirune's (glacirune.py), of the same set.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, polygon, on_ell, spline, outward, sibling, args

g = sibling("glacirune")
ramp, vane, lock = g.ramp, g.vane, g.lock

ASH, ASH2, COAL, COAL2 = "#66656A", "#77767A", "#4A494D", "#38373B"
FIRE, EMBER, GOLD, CREAM, BLOOD = "#FF8A22", "#E9501C", "#FFC04A", "#FFF3D6", "#5E1719"
BEAK, LEG, CLAW, INK = "#8D8786", "#838185", "#3F3E43", "#1C1412"

H, HR = np.array([0, -0.092, 1.075]), np.array([0.077, 0.094, 0.076])
NAPE, BIG = H + (0, 0.03, -0.042), 1.2                        # the head is grown from the top of the neck

# a feather of flame: drawn out to a long point
TONGUE = ((0, 0.55, 0.55), (0.15, 0.82, 0.82), (0.36, 1, 1), (0.6, 0.93, 0.95), (0.76, 0.7, 0.78), (0.88, 0.42, 0.5), (0.96, 0.18, 0.2), (1, 0.02, 0.02))


def add_body(b):
    b.add("breast", ell((0, -0.035, 0.74), (0.1, 0.106, 0.135), rot=(-12, 0, 0)), ASH, "body")
    b.add("trunk", ell((0, 0.03, 0.635), (0.094, 0.104, 0.15), rot=(-26, 0, 0)), ASH, "body")
    b.add("rump", ell((0, 0.095, 0.555), (0.074, 0.08, 0.08)), COAL, "tail")
    b.add("neck", tube([(0, -0.02, 0.79), (0, 0.012, 0.87), (0, 0.014, 0.95), (0, -0.026, 1.02), H + (0, 0.02, 0.0)], [0.086, 0.06, 0.05, 0.051, 0.06]), ASH, "head")
    b.add("head", ell(H, HR), COAL, "head")
    b.add("cheek", ell(H + (0.034, -0.03, -0.028), (0.043, 0.056, 0.043)), COAL, "head", mirror=True)
    b.paint(lambda P: 0.8 * smoothstep(-0.01, 0.07, P[:, 1]) * (P[:, 2] > 0.55), COAL, on=["neck", "breast", "trunk"])
    # the coal in its throat, dying out down the neck
    def coal(P):
        w = 0.034 + 0.012 * np.sin(P[:, 2] * 90)
        return inside(np.abs(P[:, 0]) - w, 0.006) * (P[:, 1] < 0.02) * smoothstep(0.86, 0.96, P[:, 2]) * inside(P[:, 2] - 1.052, 0.006) * inside(P[:, 1] - 0.5 * (P[:, 2] - 1.0) - 0.0, 0.03)
    b.paint(coal, "#F98A22", on=["neck"])
    b.paint(lambda P: coal(NAPE + (P - NAPE) / BIG), "#F98A22", on=["head", "cheek"])


def split(b, tree, name, pts, r, bone, mirror=True):
    """A line of fire split open in the ash: places are (degrees round from the front, height, the axis's y there)."""
    L = [g.cast(tree, a, z, y) for a, z, y in pts]
    L = [p + n * 0.0015 for p, n in L if p is not None]
    P = spline(L, per=3); q = np.linspace(0, 1, len(P))
    b.add(name, outward(tube(P, r * np.clip(np.minimum(q / 0.12, (1 - q) / 0.3), 0.15, 1), seg=6, per=1)), FIRE, bone, fuse=False, mirror=mirror, glow=FIRE)


def add_marks(b, tree):
    split(b, tree, "vee", [(66, 0.835, 0), (52, 0.8, 0), (40, 0.785, 0), (30, 0.745, 0), (19, 0.74, 0), (9, 0.695, 0), (0.5, 0.672, 0)], 0.0076, "body")
    split(b, tree, "vee2", [(42, 0.86, 0), (30, 0.815, 0), (21, 0.808, 0), (11, 0.765, 0), (0.5, 0.742, 0)], 0.0068, "body")
    split(b, tree, "nerve", [(62, 1.02, -0.02), (70, 0.985, 0), (60, 0.965, 0), (74, 0.935, 0.01), (60, 0.91, 0.01), (70, 0.88, 0)], 0.0064, "head")
    split(b, tree, "thighline", [(34, 0.585, 0.05), (45, 0.54, 0.05), (39, 0.52, 0.05), (54, 0.47, 0.05)], 0.0068, "leg{s}")
    split(b, tree, "thighline2", [(80, 0.56, 0.05), (93, 0.52, 0.05), (85, 0.5, 0.05), (103, 0.455, 0.05)], 0.0062, "leg{s}")


def add_coat(b, tree):
    dark = lambda a, z, r, i: (COAL, COAL2, "#55545A")[(i + 2 * r) % 3]
    g.coat(b, tree, "back", [(0.62, 0.05, 125, 235, 5, 0.14, 0.07), (0.7, 0.03, 115, 245, 6, 0.14, 0.07), (0.78, 0.0, 115, 245, 6, 0.13, 0.064)], dark, "body", flick=0.17)
    g.coat(b, tree, "nape", [(0.85, 0.01, 110, 250, 6, 0.11, 0.052), (0.91, 0.01, 115, 245, 5, 0.1, 0.046), (0.965, 0.01, 115, 245, 5, 0.095, 0.044)], dark, "head", flick=0.22)
    g.coat(b, tree, "collar", [(0.83, 0.0, 74, 112, 3, 0.1, 0.05), (0.83, 0.0, -74, -112, 3, 0.1, 0.05)], dark, "body", flick=0.15)
    for i, (x, y, z, d, L, w) in enumerate(((0.05, 0.06, -0.01, (0.5, 1, -0.15), 0.1, 0.044), (0.0, 0.085, -0.015, (0, 1, -0.25), 0.11, 0.046), (0.035, 0.065, -0.05, (0.35, 1, -0.65), 0.1, 0.042))):
        for s in ((1, -1) if x else (1,)):
            b.add(f"shock{i}{s}", lock(H + (x * s, y, z), (d[0] * s, d[1], d[2]), L, w, 0.024, up=(0, 0.2, 1), flick=0.14), (COAL, COAL2)[i % 2], "head", fuse=False)
    for i, (y, z, d, L) in enumerate(((-0.012, 0.012, (0.6, 1, 0.25), 0.078), (-0.02, -0.018, (0.6, 1, -0.1), 0.084), (-0.03, -0.046, (0.5, 1, -0.45), 0.075))):
        b.add(f"cheekpt{i}", lock(H + (0.066 - 0.008 * i, y, z), d, L, 0.032, 0.02, up=(1, 0, 0.3), flick=0.12), (ASH, COAL)[i % 2], "head", fuse=False, mirror=True)


def plume(b, name, bone, line, half, stops, face=(0.5, -0.82, 0.25), thick=0.02, glow=None, dark=0.18, n=17, shape=((0, 0.55), (0.3, 1), (0.6, 0.86), (0.85, 0.42), (1, 0.02)), mirror=False, heart=None, cool=0.0):
    """A tongue of flame along a curve, its colours run along it, one edge a shade darker; heart: its ridge's own colours;
    cool: how much further along the colours its edges are."""
    L = spline(line, n=n); t = np.linspace(0, 1, n); w = half * np.interp(t, *zip(*shape))
    shp, f, u, s = vane(L, w, w, face, thick)
    C = ramp(f, stops) * (1 - dark * (u > 0.5))[:, None]
    if cool:
        C[u != 0] = ramp(np.clip(f + cool, 0, 1), stops)[u != 0]
    if heart:
        C[u == 0] = ramp(f, heart)[u == 0]
    b.add(name, shp, None, bone, tint=C, fuse=False, glow=glow, mirror=mirror)


def add_crest(b):
    """Feathers of flame thrown up and back off the crown, coal at their roots, black-red at their points."""
    S = [(0, "#FF9A2A"), (0.22, "#F77A20"), (0.45, "#D4421C"), (0.7, "#8C2419"), (1, "#34100F")]
    K = [(0, "#FFC65A"), (0.4, "#FF9A35"), (0.7, "#D9541E"), (1, "#4A1512")]
    for i, (o, d, L, w, c) in enumerate((((-0.006, -0.05, 0.06), (-0.12, 0.15, 1), 0.155, 0.02, 0.2), ((0.02, -0.035, 0.066), (0.22, 0.5, 1), 0.215, 0.026, 0.3), ((-0.022, -0.02, 0.066), (-0.42, 0.55, 1), 0.185, 0.025, -0.3), ((0.0, 0.0, 0.068), (0.05, 0.85, 1), 0.23, 0.028, 0.2),
                                         ((0.038, 0.005, 0.056), (0.55, 0.85, 0.8), 0.215, 0.027, 0.3), ((-0.038, 0.008, 0.054), (-0.6, 0.85, 0.7), 0.185, 0.025, -0.3), ((0.03, 0.03, 0.046), (0.6, 1, 0.42), 0.205, 0.026, 0.25), ((-0.024, 0.035, 0.044), (-0.35, 1, 0.45), 0.185, 0.026, -0.25),
                                         ((0.045, 0.045, 0.016), (0.62, 1, 0.1), 0.16, 0.024, 0.2), ((-0.045, 0.045, 0.012), (-0.6, 1, 0.05), 0.14, 0.023, -0.2), ((0.05, -0.045, 0.045), (0.6, 0.45, 0.8), 0.105, 0.017, 0.25), ((-0.05, -0.045, 0.045), (-0.6, 0.45, 0.8), 0.105, 0.017, -0.25))):
        d = unit(*d); o = H + np.array(o); up = np.array([0, 0, 1.0]); up = unit(*(up - d * (up @ d)))
        P = [o - d * L * 0.12, o + d * L * 0.25 - up * L * 0.03, o + d * L * 0.55 + up * L * 0.0, o + d * L * 0.82 + up * L * 0.1, o + d * L + up * L * 0.24]
        plume(b, f"crest{i}", "head", P, w, S, face=(0.42, -0.72, 0.5), thick=0.024, glow=(0.45, 0.1, 0.02), heart=K, n=11)


def add_halo(b):
    """The ring of embers round the crest: two crescents of flame and sparks on one circle, tipped toward the front."""
    c = H + (0.012, 0.055, 0.17); R = 0.172
    x, y = unit(1, 0.08, 0.05), unit(0, 1, 0.2); y = unit(*(y - x * (x @ y)))
    at = lambda a, r=R: c + (x * math.sin(math.radians(a)) - y * math.cos(math.radians(a))) * r
    S = [(0, "#F4661C"), (0.3, "#FFA02E"), (0.55, "#FFE08A"), (0.8, "#FFA02E"), (1, "#F4661C")]
    for i, (a0, a1) in enumerate(((14, 152), (-14, -148))):
        plume(b, f"halo{i}", "head", [at(a) for a in np.linspace(a0, a1, 9)], 0.0165, S, face=(0.3, -0.75, 0.6), thick=0.016, glow="#FFB040", dark=0.0, shape=((0, 0.02), (0.2, 0.45), (0.55, 1), (0.8, 0.8), (1, 0.02)))
        for j, (f, L) in enumerate(((0.3, 0.04), (0.5, 0.05), (0.7, 0.042))):
            a = a0 + (a1 - a0) * f; p = at(a)
            along = unit(*(at(a + 12 * np.sign(a1)) - p))
            up = along * 0.9 + np.array([0, 0, 0.8])
            plume(b, f"halolick{i}{j}", "head", [p, p + up * L * 0.4, p + up * L * 0.7 + along * L * 0.12, p + up * L + along * L * 0.35], 0.0115, [(0, "#FFC860"), (0.6, "#FF9A2E"), (1, "#EE5A1C")], face=(0.3, -0.75, 0.6), thick=0.013, glow="#FFB040", dark=0.0, n=7)
    for i, (a, r, h) in enumerate(((172, 1.0, 0.0), (-172, 1.04, 0.012), (0, 1.02, 0.0), (72, 1.24, 0.03), (-66, 1.22, 0.035), (38, 1.2, -0.03), (-108, 1.22, -0.02))):
        p = at(a, R * r) + (0, 0, h); q = 0.0088 if i % 2 else 0.011
        b.add(f"spark{i}", hull([p + (0, 0, q * 1.5), p - (0, 0, q * 1.3), p + (q, 0, 0), p - (q, 0, 0), p + (0, q, 0), p - (0, q, 0)], merge=0), GOLD, "head", fuse=False, glow=GOLD)


def add_wings(b):
    w = g.Wing(b, (0.092, 0.005, 0.8))
    w.arm(COAL, radii=(0.056, 0.047, 0.038, 0.034, 0.032, 0.022))
    def two(front, back, cut=0.2):
        def f_(f, u, s):
            C = np.where((s > 0)[:, None], ramp(f, front), ramp(f, back))
            return C * (1 - (cut + 0.12 * (s < 0)) * (u > 0.5) + 0.16 * (s < 0) * (u == 0))[:, None]
        return f_
    long = two([(0, CREAM), (0.3, "#FFE2A0"), (0.42, "#FFB63E"), (0.54, "#F4701F"), (0.7, "#BE3019"), (0.86, "#7E1C19"), (1, "#4A1216")], [(0, "#7A3A2C"), (0.3, "#C9431D"), (0.55, "#D9481E"), (0.75, "#A4261A"), (1, "#4A1216")])
    streak = [(0, CREAM), (0.36, "#FFEDB8"), (0.5, "#FFC24C"), (0.66, "#F77A22"), (0.84, "#C2341A"), (1, "#5A1517")]
    def quill(f, u, s):                                         # fire runs down each shaft further than down its edges
        C = long(f, u, s); m = (u == 0) & (s > 0); C[m] = ramp(f, streak)[m]
        return C
    w.quills(quill, TONGUE, long=0.6, width=0.078, far=38)
    ash = [(0, COAL), (0.45, "#6A4640"), (0.75, "#C2451F"), (1, "#EE7A28")]
    w.coverts((0.2, 0.34), 0.074, two([(0, "#FBEBCB"), (0.5, "#FFF0CC"), (0.72, "#FFCB5A"), (0.88, "#FA8C28"), (1, "#E3531C")], ash, 0.1), 11, 0.0125, shape=TONGUE, faces=(1,), glow="#FFE0A0")
    w.coverts((0.2, 0.34), 0.074, two(ash, ash), 11, 0.0125, shape=TONGUE, faces=(-1,))
    w.coverts((0.11, 0.19), 0.07, two([(0, "#F6E4C2"), (0.6, "#FFF4DA"), (1, "#FFE9B4")], ash, 0.08), 10, 0.0215, shape=TONGUE, faces=(1,), glow="#FFE0A0")
    w.coverts((0.11, 0.2), 0.07, two([(0, COAL2), (0.6, COAL), (1, "#63575A")], [(0, COAL2), (0.6, COAL), (1, "#63575A")]), 10, 0.0215, faces=(-1,), thick=0.02)
    # flame standing off the wrist and running down the hand's edge, two black points among it
    e, z, n = w.EX, w.EZ, w.n
    S = [(0, "#FFC24C"), (0.3, "#FB8E28"), (0.65, "#DF4A1C"), (1, "#7A1D18")]
    for i, (o, d, L, wd) in enumerate((((0.262, 0.2), e * 0.5 + z, 0.12, 0.024), ((0.278, 0.195), e * 0.95 + z * 0.75, 0.15, 0.026), ((0.288, 0.18), e * 1.0 + z * 0.3, 0.15, 0.026), ((0.292, 0.155), e * 1.0 - z * 0.08, 0.14, 0.025), ((0.298, 0.115), e * 1.0 - z * 0.4, 0.13, 0.024), ((0.308, 0.06), e * 0.9 - z * 0.7, 0.13, 0.023))):
        d = unit(*d); p = w.at(*o); up = unit(*(z - d * (z @ d)))
        plume(b, f"wrist{i}", "wing{s}", [p - d * 0.02, p + d * L * 0.35 - up * L * 0.03, p + d * L * 0.7 + up * L * 0.03, p + d * L + up * L * 0.16], wd, S, face=n, glow="#FFA040", n=9, mirror=True)
    for i, (o, d, L) in enumerate((((0.242, 0.195), -e * 0.1 + z, 0.085), ((0.215, 0.165), -e * 0.55 + z, 0.075))):
        b.add(f"wristpt{i}", lock(w.at(*o), d, L, 0.046, 0.026, up=n, flick=-0.1), COAL2, "wing{s}", fuse=False, mirror=True)
    for i, t in enumerate((0.25, 0.45, 0.64, 0.82)):
        for sg in (1, -1):
            q = w.at(*w.on(t)) + np.array([0, 0, 0.026]) + n * 0.034 * sg
            b.add(f"armtuft{i}{sg}", lock(q, e * -0.25 - z + n * 0.2 * sg, 0.085, 0.054, 0.022, up=n * sg), (COAL, "#5A595E")[i % 2], "wing{s}", fuse=False, mirror=True)


# the tail hangs in the plane both cameras see broad: (out to the right and back, up)
STREAMERS = [([(0.0, 0.57), (0.13, 0.52), (0.28, 0.5), (0.43, 0.46), (0.545, 0.38), (0.565, 0.27), (0.5, 0.195), (0.42, 0.19)], 0.043, 0.02),
             ([(0.0, 0.55), (0.07, 0.44), (0.18, 0.375), (0.31, 0.335), (0.385, 0.265), (0.345, 0.195), (0.22, 0.182), (0.115, 0.2), (0.06, 0.255)], 0.042, 0.0),
             ([(-0.02, 0.545), (0.015, 0.42), (0.045, 0.32), (0.0, 0.235), (-0.11, 0.186), (-0.225, 0.195), (-0.29, 0.25), (-0.36, 0.245)], 0.04, -0.03)]


def add_tail(b):
    place = lambda r, z, o: np.array([0, 0.135, 0]) + g.RIGHT * r + np.array([0, 0.09, 0]) * (1 - math.exp(-abs(r) / 0.12)) - g.TOWARD * o + np.array([0, 0, z])
    S = [(0, "#FFFBEC"), (0.26, "#FFF0C6"), (0.42, "#FFC95E"), (0.58, "#FB8E28"), (0.74, "#DE481C"), (0.88, "#8E2018"), (1, "#4E1216")]
    K = [(0, "#FFFFFA"), (0.35, "#FFF6D8"), (0.52, "#FFDC86"), (0.68, "#FFA63A"), (0.82, "#E85A1E"), (1, "#6A1816")]
    shape = ((0, 0.42), (0.1, 0.7), (0.2, 0.98), (0.26, 0.78), (0.4, 1.05), (0.47, 0.8), (0.6, 1.0), (0.67, 0.7), (0.79, 0.74), (0.86, 0.45), (1, 0.02))
    for i, (P, wd, o) in enumerate(STREAMERS):
        L = spline([place(r, z, o) for r, z in P], n=41)
        plume(b, f"streamer{i}", "tail", L, wd, S, face=(0.5, -0.84, 0.2), thick=0.024, glow="#FFC870", n=41, shape=shape, heart=K, dark=0.12, cool=0.2)
        # flames that leave it at its bends
        T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        for j, (at, side, ln, wj) in enumerate(((6, 1, 0.2, 0.021), (10, -1, 0.2, 0.021), (15, 1, 0.19, 0.02), (20, -1, 0.15, 0.019), (25, 1, 0.13, 0.018), (31, -1, 0.09, 0.015))):
            t = T[at]; m = unit(*np.cross(t, (0.5, -0.84, 0.2))) * side
            if (L[at] + t * ln * 0.95 + m * ln * 0.42)[2] < 0.165:                           # none reaches below the feet
                m = -m
            if (L[at] + t * ln * 0.95 + m * ln * 0.42)[2] < 0.165:
                continue
            f = at / 40
            stops = [(q, on_screen(ramp(min(f + e, 1), S)[0])) for q, e in ((0, 0.02), (0.5, 0.2), (1, 0.42))]      # it cools from where it leaves
            p = L[at] + m * wd * 0.35 + g.TOWARD * 0.004 * side
            plume(b, f"lick{i}{j}", "tail", [p - t * 0.02, p + t * ln * 0.3 + m * ln * 0.1, p + t * ln * 0.65 + m * ln * 0.2, p + t * ln * 0.95 + m * ln * 0.42], wj, stops, face=(0.5, -0.84, 0.2), thick=0.015, glow="#FFC870", n=9)
    # white plumes at the root of it, and the ash-coloured feathers that cover them
    for i, (d, L) in enumerate((((0.55, 0.75, -0.5), 0.2), ((0.2, 0.7, -1), 0.21), ((-0.3, 0.6, -1), 0.18), ((0.85, 0.75, -0.25), 0.2))):
        d = unit(*d); o = np.array([0.03 * np.sign(d[0]), 0.13, 0.555])
        plume(b, f"rootplume{i}", "tail", [o, o + d * L * 0.4, o + d * L * 0.75 - np.array([0, 0, 0.01]), o + d * L - np.array([0, 0, 0.03])], 0.03, [(0, "#FFFBEC"), (0.6, "#FFF0C6"), (1, "#FFC95E")], face=(0.35, 0.8, 0.45), glow="#FFC870", n=9)
    for i, (x, d, L) in enumerate(((0.0, (0.05, 0.8, -0.72), 0.17), (0.035, (0.45, 0.85, -0.55), 0.2), (-0.035, (-0.3, 0.75, -0.75), 0.16), (0.05, (0.85, 0.8, -0.3), 0.19), (-0.052, (-0.6, 0.6, -0.7), 0.13))):
        b.add(f"cover{i}", lock((x, 0.115, 0.6 - 0.01 * i), d, L, 0.058, 0.024, up=(0, 0.4, 1), flick=0.06), (COAL2, COAL)[i % 2], "tail", fuse=False)


def on_screen(c):
    """A linear colour as it is written ("#F6C427")."""
    c = np.clip(np.asarray(c, float), 0, 1)
    return "#%02X%02X%02X" % tuple(int(round(255 * v)) for v in np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055))


def look(u, v):
    """A coal of an eye: gold at its heart, a dark slit, a glint."""
    r = np.hypot((u + 0.05) / 0.92, (v + 0.1) / 0.85)
    C = ramp(np.clip(r, 0, 1), [(0, "#FFE078"), (0.5, "#FFB02E"), (0.82, "#E8701E"), (1, "#C24A18")])
    C[np.hypot((u + 0.05) / 0.17, (v + 0.08) / 0.5) < 1] = srgb("#2A100A")
    C[np.hypot((u + 0.26) / 0.13, (v - 0.14) / 0.17) < 1] = (1, 1, 1)
    return C


def pyrevant(src, out):
    k = Kit(src, coat="fur")
    b = g.Bird(k, 0.66, (0, -0.02, -0.003))
    add_body(b)
    g.legs(b, (ASH, COAL, "#55545A"), LEG, CLAW, hip=(0.06, 0.05, 0.53), knee=(0.07, 0.106, 0.365), foot=(0.084, 0.03, 0.232), r=0.0225, toes=0.084, thigh=0.068)
    tree = b.skin(0.0085)
    add_marks(b, tree)
    add_coat(b, tree)
    add_wings(b)
    add_crest(b)
    add_halo(b)
    g.beak(b, H, lambda t: ramp(t, [(0, "#A09A98"), (0.5, BEAK), (0.8, "#6E696B"), (1, "#454247")]), "#6A6567")
    g.brow(b, H, HR, COAL2, tip=0.015)
    add_tail(b)
    # the line of fire round each eye, there whatever the eye does
    grown = b.grow(NAPE, BIG, keep=("neck", "nape", "nerve"))
    de = unit(0.62, -0.77, 0.1); p = b.out(on_ell(grown(H), HR * BIG, de)[0])
    WIDE = [(-1.0, -0.86), (-0.55, -0.12), (0.0, 0.3), (0.5, 0.55), (1.12, 0.98), (0.86, 0.1), (0.5, -0.6), (-0.05, -0.98), (-0.6, -1.06)]
    k.decal(p, de, (0.066 * b.s, 0.052 * b.s), "#F5872A", eps=0.002, outline=polygon(WIDE), rings=8, segs=72, mirror=True, mirror_outline=True)
    b.build(band=0.006, wband=0.035)
    g.eyes(b, grown(H), HR * BIG, look, COAL, INK, line="#F5872A", half=(0.0455, 0.0345), shut=1.45)
    k.export(out)


if __name__ == "__main__":
    pyrevant(*args())
