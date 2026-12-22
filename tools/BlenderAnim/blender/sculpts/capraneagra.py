# Capraneagra, the black chamois (Carpathia No. 10058), sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/capraneagra.py -- <the export's Capraneagra.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10058-Capraneagra.jpg) and its brief (CP-dex-2-mountains.md, 58):
# Caprita grown (caprita.py, whose face, horns, stones and fringe it keeps): a heavy black chamois in its winter coat,
# deep in the breast on thick bent legs planted wide; the white face with its black stripes, a tan brow that cuts each
# eye, a tan bib from the jaw to a point on the throat, a tan line under the flank; great slate horns ringed across that
# rise from the crown, sweep back in a wide curve and hook down; a bristling ridge from the nape to the rump; splits of
# grey stone on its shoulders, its elbows and its stifles, pebbles on its shins; cloven hooves of blue slate.
#
# capraneagratale.py lays a tale's costume on it by name: the parts "barrel", "muzzle" and "ridge..." and the colours
# HORN, STONE and STONE2 must stay (its chin is on the midline and its belly level for that costume's icicles).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, srgb, smoothstep, unit, sibling, args

g = sibling("caprita")
c, m = g.c, g.m
mix = c.mix

BLACK, DEEP, SHIN, FUR, WHITE, DARK = "#353338", "#242227", "#3C3735", "#2A282D", "#EEEDEA", "#29272B"
TAN, EARIN, NOSE, INK = "#9A683E", "#B98A60", "#222022", "#1A181A"
HORN, GROOVE, SLATE, STONE, STONE2 = "#5E6878", "#3E4652", "#4E5C68", "#8F897E", "#6E695F"
HT = 0.625

ROWS = ((-0.262, 0.5, 0.078, 0.115, 0.1), (-0.225, 0.5, 0.115, 0.15, 0.13), (-0.14, 0.5, 0.133, 0.158, 0.148), (-0.01, 0.5, 0.128, 0.146, 0.126), (0.1, 0.502, 0.12, 0.138, 0.12),
        (0.19, 0.502, 0.118, 0.137, 0.123), (0.255, 0.49, 0.096, 0.115, 0.105), (0.29, 0.48, 0.058, 0.074, 0.074))
BUCK = ((0.12, 0.17, 0.21, 0.13), (0.02, 0.26, 0.32, 0.215), (-0.12, 0.29, 0.37, 0.25), (-0.27, 0.275, 0.35, 0.225), (-0.41, 0.235, 0.305, 0.178), (-0.55, 0.2, 0.265, 0.14), (-0.68, 0.18, 0.232, 0.118), (-0.77, 0.152, 0.186, 0.102))
HEAD = m.Head((0.05, -0.335, 0.735), 19, 21, 0.315)
EYE, NRM, HALF = (0.25, -0.345, 0.06), (0.86, -0.48, 0.12), (0.0345, 0.0285)
LEGS = {"foreR": ((0.082, -0.155, 0.46), (0.093, -0.17, 0.222), (0.096, -0.155, 0.078), (0.098, -0.176, 0)), "foreL": ((-0.082, -0.165, 0.46), (-0.093, -0.235, 0.234), (-0.096, -0.255, 0.08), (-0.098, -0.28, 0)),
        "hindR": ((0.07, 0.2, 0.51), (0.09, 0.135, 0.375), (0.092, 0.262, 0.275), (0.096, 0.258, 0.082), (0.098, 0.236, 0)),
        "hindL": ((-0.07, 0.185, 0.51), (-0.09, 0.085, 0.375), (-0.092, 0.182, 0.268), (-0.096, 0.128, 0.082), (-0.098, 0.1, 0))}


def lining(u, v):
    return EARIN if abs(v) < 0.42 - 0.3 * u + 0.1 * abs(((u * 8) % 2) - 1) else TAN


def skin(P, C):
    """Black over all, warmer on the shins; the tan under the flank and the bib of the throat, ragged at their edges."""
    x, y, z = P.T; ax = np.abs(x)
    C = np.tile(srgb(BLACK), (len(P), 1))
    C = mix(C, DEEP, smoothstep(0.42, 0.36, z) * (ax < 0.09) * 0.8); C = mix(C, SHIN, smoothstep(0.28, 0.18, z))
    rag = 0.012 * np.abs(((y * 16) % 1) * 2 - 1)
    C = mix(C, TAN, smoothstep(0.006, -0.006, np.abs(z - 0.388 + 0.05 * (y - 0.05)) - 0.021 + rag) * (y > -0.1) * (y < 0.16) * (ax > 0.05))
    a = c.about(P, [(-0.24, 0.55), (-0.29, 0.64), (-0.33, 0.72)])
    C = mix(C, TAN, smoothstep(5, -5, a + 9 * np.abs(((z * 26) % 1) * 2 - 1) - np.interp(z, [0.535, 0.57, 0.66, 0.72], [0, 26, 64, 84])) * (y < -0.18) * (z > 0.53) * smoothstep(0.735, 0.715, z))
    return g.mask(HEAD, P, C, BLACK, WHITE, DARK, TAN, back=0.0, blaze=0.1, wide=0.066)


def stern_eye():
    """A brown eye under a brow that comes down toward the nose."""
    D, I, G, L, K = (srgb(q) for q in ("#141014", "#6A4830", "#94683E", "#9A683E", "#141014"))
    def look(u, v):
        q = np.tile(D, (len(u), 1)); e = np.hypot((u + 0.08) / 0.9, (v + 0.2) / 0.86); W = (e < 1.3) & (np.hypot(u, v) < 0.9); q[W] = srgb("#DCD6CC")
        q[np.hypot((u + 0.12) / 0.68, (v + 0.2) / 0.8) < 0.98] = I; q[(np.hypot((u + 0.12) / 0.6, (v + 0.2) / 0.72) < 0.95) & (v < -0.42)] = G
        q[np.hypot((u + 0.12) / 0.36, (v + 0.14) / 0.42) < 1] = D; q[np.hypot((u + 0.34) / 0.19, (v - 0.06) / 0.19) < 1] = (0.95, 0.95, 0.95)
        t = 0.36 + 0.34 * u; q[v > t] = K; q[v > t + 0.26] = L
        return q
    return look


def capraneagra(src, out_path):
    k = Kit(src, coat="fur"); H = HEAD
    k.add("barrel", c.loft([((0, y, z), w, lo, hi) for y, z, w, lo, hi in ROWS], (0, 0, 1), sq=2.2, seg=28), BLACK, "body")
    k.add("breast", ell((0, -0.2, 0.455), (0.108, 0.105, 0.125)), BLACK, "body")
    k.add("withers", ell((0, -0.13, 0.612), (0.062, 0.12, 0.05)), BLACK, "body")
    k.add("neck", c.loft([((0, -0.12, 0.5), 0.108, 0.115, 0.1), ((0.004, -0.19, 0.57), 0.108, 0.128, 0.115), ((0.022, -0.26, 0.65), 0.087, 0.1, 0.09)], (0, 1, 0.6)), BLACK, "body")
    k.add("nape", c.loft([((0.022, -0.26, 0.65), 0.087, 0.1, 0.09), ((0.044, -0.32, 0.725), 0.074, 0.074, 0.072)], (0, 1, 0.6)), BLACK, "head")
    for s, b in ((1, "R"), (-1, "L")):
        k.add(f"blade{b}", ell((s * 0.086, -0.165, 0.475), (0.063, 0.09, 0.135), rot=(-14, s * 4, 0)), BLACK, f"leg{b}")
        k.add(f"haunch{b}", ell((s * 0.072, 0.192, 0.475), (0.066, 0.106, 0.125), rot=(12, s * 4, 0)), BLACK, f"hind{b}")
    for n, j in LEGS.items():
        bone = ("leg" if n[0] == "f" else "hind") + n[-1]
        c.leg(k, n, j, c.FORE if n[0] == "f" else c.HIND, HT, BLACK, bone, fat=1.12, fine=1.42, low=0.045)
        c.foot(k, "hoof" + n, j[-1], 0.044, 0.056, SLATE, bone)
        k.add("claw" + n, ell(np.array(j[-2]) + (0, 0.032, -0.026), (0.02, 0.012, 0.018), sub=2), SLATE, bone, fuse=False, surface="shell")
    g.chamois_head(k, H, BUCK, BLACK, NOSE, WHITE, out=0.0)
    tree = m.tree_of(k._fuse(0.0088, 4))
    c.mouth(k, H, tree, INK, line=((-0.8, -0.06), (-0.765, -0.105), (-0.67, -0.128), (-0.57, -0.126), (-0.5, -0.14)), r=0.0118)
    for s, b in ((1, "R"), (-1, "L")):
        o = H.at(0.235 * s, 0.02, 0.1); to = c.abreast(H) * s * 0.108 + (0, 0, 0.068)
        k.add(f"earfoot{b}", ell(o - to * 0.03, (0.023, 0.023, 0.024)), BLACK, "head")
        c.ear(k, b, o, to, 0.07, H.way(0.3 * s, -1, 0.1) + (0.3, 0, 0), ((BLACK, DEEP), lining), f"ear{b}", prof=((0, 0.4), (0.12, 0.7), (0.32, 0.97), (0.5, 1.0), (0.7, 0.8), (0.88, 0.44), (1.0, 0.08)))
        # the horns: up from the crown, back in a wide curve, the tips hooked down and in
        o = H.at(0.12 * s, -0.09, 0.21); X, Y = unit(0.93, 0.36, 0) * s, unit(-0.12, 1, 0)
        P = [o + X * a + Y * q + (0, 0, z) for a, q, z in ((0, 0, -0.02), (0.008, 0.004, 0.05), (0.028, 0.03, 0.115), (0.062, 0.084, 0.162), (0.1, 0.15, 0.17), (0.13, 0.208, 0.138), (0.142, 0.236, 0.085), (0.138, 0.24, 0.04))]
        g.horn(k, f"horn{b}", P, [0.0345, 0.0335, 0.031, 0.0275, 0.0235, 0.018, 0.0115, 0.002], HORN, GROOVE, "head", rings=10, upto=0.72, deep=0.1)
    # the bristling ridge: three locks abreast, longest over the withers
    R = [(-0.3, 0.79, 0.07), (-0.268, 0.755, 0.08), (-0.235, 0.715, 0.09), (-0.195, 0.675, 0.105), (-0.15, 0.652, 0.115), (-0.105, 0.638, 0.118), (-0.06, 0.628, 0.11), (-0.015, 0.619, 0.1), (0.03, 0.614, 0.094), (0.075, 0.613, 0.09), (0.12, 0.615, 0.086),
         (0.165, 0.614, 0.08), (0.205, 0.604, 0.074), (0.24, 0.585, 0.066)]
    L = []
    R = [tuple(float(np.interp(t, np.arange(len(R)), [q[j] for q in R])) for j in range(3)) for t in np.linspace(0, len(R) - 1, 19)]
    rs = np.random.RandomState(4)
    for i, (y, z, long) in enumerate(R):
        x0 = float(np.interp(y, [-0.3, -0.2, -0.12], [0.035, 0.01, 0])); down = float(np.interp(y, [-0.3, -0.2, -0.1, 0.12, 0.24], [-0.05, 0.28, 0.52, 0.42, 0.0]))
        for s in (0, 0.75, -0.75):
            L.append(((x0 + s * 0.026, y + 0.012 * abs(s), z - 0.008 - 0.006 * abs(s)), (s * 0.24, 1, down - 0.12 * abs(s) + rs.uniform(-0.1, 0.12)), long * (1.0 - 0.2 * abs(s) + 0.42 * rs.rand() * (0.4 + 0.6 * (i % 2))), 0.0235, 0.26 - 0.1 * abs(s)))
    g.fringe(k, "ridge", L, FUR, "body", flat=0.5)
    for p in k.parts:                                                   # the locks of the nape go with the head
        if p["name"] in [f"ridge{i}" for i in range(12)]: p["bone"] = "head"
    # the winter coat hangs in locks from the throat's sides, the breast and the brisket
    F = []
    for a, z, long in ((38, 0.585, 0.09), (-38, 0.585, 0.09), (14, 0.53, 0.095), (-14, 0.53, 0.095), (58, 0.55, 0.09), (-58, 0.55, 0.09), (0, 0.49, 0.09), (30, 0.48, 0.09), (-30, 0.48, 0.09)):
        d = unit(math.sin(math.radians(a)), -math.cos(math.radians(a)), 0); p, _ = g.met(tree, (0, -0.2, z), d); q, _ = g.met(tree, (0, -0.2, z - long * 0.7), d)
        F.append((p - d * 0.008, q + d * 0.004 - p, long, 0.021, 0.0))
    F += [((s * 0.034, y, 0.352), (s * 0.12, 0.3, -1), 0.062, 0.02, 0.0) for y in (-0.21, -0.17, -0.13) for s in (0, 1, -1)]
    g.fringe(k, "coatlock", F, BLACK, "body", flat=0.42)
    k.add("dock", c.tress([(0, 0.262, 0.55), (0.008, 0.312, 0.552), (0.022, 0.338, 0.508), (0.028, 0.342, 0.45)], [0.026, 0.034, 0.03, 0.008], None, 1.0, seg=12)[0], BLACK, "tail", fuse=False)
    g.fringe(k, "tail", [((0.018 + s * 0.018, 0.328 - 0.006 * abs(s), 0.52 - 0.022 * j), (0.1 + s * 0.22, 0.3 - 0.1 * abs(s), -0.9), 0.115 - 0.018 * abs(s) - 0.02 * j, 0.0185, 0.16) for j in (0, 1) for s in ((0, 1, -1) if j else (0.5, -0.5))], FUR, "tail", flat=0.6)
    # the stone: a great split on each shoulder with others broken off round it, one over each elbow and each stifle
    for s, b in ((1, "R"), (-1, "L")):
        for i, (y, z, lean, w, h, deep, col) in enumerate(((-0.165, 0.51, -0.42, 0.135, 0.235, 0.05, STONE), (-0.078, 0.505, -0.6, 0.062, 0.125, 0.034, STONE2), (-0.24, 0.445, -0.25, 0.055, 0.1, 0.03, STONE2),
                                                           (-0.1, 0.405, 0.9, 0.05, 0.075, 0.026, STONE), (-0.182, 0.372, 0.4, 0.05, 0.085, 0.026, STONE), (-0.225, 0.61, 0.2, 0.036, 0.07, 0.022, STONE2))):
            p, n = g.met(tree, (0, y, z), (s, -0.22, 0.1)); n = unit(*(n + (s * 0.6, -0.2, 0)))
            k.add(f"stone{b}{i}", g.stone(p + n * 0.004, n, (0, -lean, 1), w, h, deep, 31 + i), col, f"leg{b}", fuse=False, surface="shell")
        for j, f0, bone, S_ in ((LEGS["fore" + b][1], "f", f"leg{b}", (((0.35, -1, 0.05), (0, 0, 0.052), 0.074, 0.125, 0.036, STONE), ((0.95, -0.4, 0), (0, 0, 0.022), 0.052, 0.082, 0.03, STONE2), ((0.3, -1, 0), (0, 0, -0.018), 0.066, 0.075, 0.036, STONE2))),
                                (LEGS["hind" + b][1], "h", f"hind{b}", (((1, -0.55, 0.1), (0, -0.01, 0.028), 0.075, 0.115, 0.036, STONE), ((1, 0.15, 0), (0, 0.03, -0.005), 0.05, 0.09, 0.03, STONE2), ((0.9, -0.7, 0), (0, 0.0, -0.042), 0.066, 0.08, 0.034, STONE2)))):
            for i, (d, o, w, h, deep, col) in enumerate(S_):
                d = (d[0] * s, d[1], d[2]); p, n = g.met(tree, np.array(j) + o, d); n = unit(*(n + unit(*d) * 1.2))
                k.add(f"plate{f0}{b}{i}", g.stone(p + n * 0.002, n, (0.12 * s * (i - 1), 0.1, 1), w, h, deep, 50 + i), col, bone, fuse=False, surface="shell")
    for i, (n, L) in enumerate(g.shins(LEGS, HT, 9, 0.4, 0.0165, 8).items()):
        g.pebbles(k, tree, f"peb{n}", L, (STONE, STONE2), ("leg" if n[0] == "f" else "hind") + n[-1], 40 + i)
    m.build(k, skin=skin, voxel=0.0078, smooth=4, band=0.01, wband=0.048)
    c.eyes(k, H, EYE, NRM, HALF, stern_eye(), "#9A683E", INK, lash=0.0056, lift=0.0055,
           lashes={"Open": (((-1.12, -0.12), (-0.5, 0.26), (0.2, 0.52), (0.85, 0.76), (1.25, 0.78)),), "Fierce": (((-1.12, -0.5), (-0.4, -0.05), (0.3, 0.36), (0.95, 0.72), (1.3, 0.84)),), "Shut": (), "Smile": (), "Squeeze": ()})
    k.export(out_path)


if __name__ == "__main__":
    capraneagra(*args())
