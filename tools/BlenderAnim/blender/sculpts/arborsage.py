# Arborsage (No. 2765 of our own, grown from Oranguru) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/arborsage.py -- <the export's Arborsage.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2765-Arborsage.jpg) and its three views, turned about so that its near
# side is the one the game's front camera sees: Oranguru risen to its feet, an elder of the forest: its purple cape grown
# into what a player must see first, robes of fur that fall in tiers from the shoulders to the ground with leaves caught
# in their hems and sleeves that hang to its ankles; a white mane, a beard to its feet that curls at its end; a dark
# lined face under white brows, a spray of leaves at its hairline; and a fan of leaves in each hand.
# Joints: body (0, 0, 0.358), arm (0.143, -0.022, 0.459), head (0, -0.044, 0.515), leg (0.077, 0, 0.224).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, unit, spline, smoothstep, inside, outward, boxy, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
lick, cutout, caster = sibling("kirinine").lick, sibling("totemsight").cutout, sibling("cerberhound").caster
so, ex, tj, tress = sibling("somnarna"), sibling("excavabbit"), sibling("throjutsu"), sibling("majesthound").tress
petal, tier = sibling("musadon").petal, sibling("huggrizzle").tier

FUR, FURL, FURD = "#543C62", "#6B5179", "#382845"
WHITE, WHITEL, WHITED = "#D3D3DC", "#E1E1E9", "#ABA5BA"
SKIN, SKINL, SKIND, INK, NAIL = "#4D4F67", "#5F627C", "#343549", "#15141F", "#3A3B50"
LEAFD, LEAF, LEAFL = "#3E5C33", "#5A8046", "#7DA35C"
WOOD, WOODL = "#6E4F38", "#8C6A4C"
ROBE, HAIR, LEAVES = (FURD, FUR, FURL), (WHITED, WHITE, WHITEL), [(0, LEAFD), (0.5, LEAF), (1, LEAFL)]


# ==== the robe ===================================================================================================================
RZ = [0.0, 0.08, 0.2, 0.34, 0.46, 0.54, 0.6, 0.64, 0.68]
RX = [0.262, 0.232, 0.202, 0.186, 0.182, 0.17, 0.14, 0.1, 0.05]
RF = [0.15, 0.142, 0.136, 0.13, 0.126, 0.118, 0.102, 0.08, 0.04]
RB = [0.222, 0.2, 0.18, 0.166, 0.158, 0.15, 0.126, 0.094, 0.05]


def robe_at(u, z):
    """Places on the robe: u from 0 (straight ahead) by +X and the back round to 1, z its height."""
    a, z = np.broadcast_arrays(np.asarray(u, float), np.asarray(z, float)); q = 2 * math.pi * a; ry = np.where(np.cos(q) > 0, np.interp(z, RZ, RF), np.interp(z, RZ, RB))
    r = ((np.abs(np.sin(q)) / np.interp(z, RZ, RX)) ** 2.15 + (np.abs(np.cos(q)) / ry) ** 2.15) ** (-1 / 2.15)
    return np.stack([r * np.sin(q), 0.006 - r * np.cos(q), z], -1)


def around(u, table):
    a = np.abs(np.where(u > 0.5, 1 - u, u)) * 360; return np.interp(a, *table)


def add_robe(b):
    b.add("core", (lambda S: (S[0] * (1, 0.82, 1), S[1]))(tube([(0, 0.02, 0.2), (0, 0.02, 0.32), (0, 0.014, 0.46), (0, 0.0, 0.56)], [0.16, 0.15, 0.14, 0.11], seg=24)), FUR, "body")
    kw = dict(closed=True, jitter=0.4, sway=0.5)
    hem0 = lambda u: around(u, ([0, 25, 45, 80, 180], [0.062, 0.045, 0.02, 0.008, 0.008]))
    tier(b, "skirt", robe_at, 21, lambda u: 0.32 + 0 * u, hem0, "body", ROBE, deep=0.17, bump=0.014, thick=0.026, rise=0.0, per=7, nv=10, seed=2, mix=0.3, **kw)
    tier(b, "row1", robe_at, 17, lambda u: 0.44 + 0 * u, lambda u: around(u, ([0, 60, 180], [0.23, 0.19, 0.16])), "body", ROBE, deep=0.24, bump=0.012, thick=0.024, rise=0.012, per=8, nv=8, seed=5, mix=0.3, **kw)
    tier(b, "row2", robe_at, 15, lambda u: 0.575 + 0 * u, lambda u: around(u, ([0, 60, 180], [0.37, 0.34, 0.31])), "body", ROBE, deep=0.26, bump=0.012, thick=0.024, rise=0.014, per=8, nv=8, seed=8, mix=0.35, **kw)
    # leaves caught in the hem
    rs = np.random.RandomState(4); n = 26
    for i in range(n):
        u = (i + rs.uniform(-0.3, 0.3)) / n; a = min(u, 1 - u) * 360
        if a < 34:
            continue
        z = hem0(np.array([u]))[0] + rs.uniform(0.045, 0.085); p = robe_at(u, z); o = unit(*(robe_at(u, 0.05) * (1, 1, 0) - np.array([0, 0.006, 0]))); t = np.cross((0, 0, 1.0), o)
        l = rs.uniform(0.062, 0.082); d = unit(*(o * rs.uniform(0.5, 0.75) + t * rs.uniform(-0.45, 0.45) + np.array([0, 0, -1.0]))); l = min(l, (p[2] - 0.006) / -d[2])
        petal(b, f"hemleaf{i}", p + o * 0.008, d, o + np.array([0, 0, 0.7]), l, 0.034, LEAVES, "body", curl=0.1, thick=0.01)
    for i, (u, z) in enumerate(((0.12, 0.17), (0.09, 0.115), (0.9, 0.16), (0.87, 0.1), (0.62, 0.13), (0.4, 0.15))):
        p = robe_at(u, z); o = unit(p[0], p[1], 0.1); petal(b, f"robeleaf{i}", p + o * 0.012, np.array([0.1 * (-1) ** i, 0, -1.0]) + o * 0.25, o, 0.062, 0.027, LEAVES, "body", curl=0.1, thick=0.01)


def add_feet(b):
    b.add("ankle", tube([(0.076, -0.03, 0.17), (0.078, -0.07, 0.09), (0.08, -0.085, 0.05)], [0.06, 0.046, 0.04]), SKIN, "leg{s}", mirror=True)
    tj.foot(b, (0.08, -0.118, 0.0), 0.041, 17, SKIN, NAIL, toes=4)


# ==== the head ====================================================================================================================
H, HR = np.array([0, -0.062, 0.664]), np.array([0.076, 0.08, 0.088])


def add_head(b):
    P = lambda x, y, z: H + np.array([x, y, z])
    b.add("skull", ell(H + (0, 0.012, 0.008), HR), WHITE, "head")
    b.add("mask", ell(P(0, -0.024, 0.004), (0.064, 0.066, 0.066), deform=boxy(2.3)), SKIN, "head")
    b.add("muzzle", ell(P(0, -0.058, -0.046), (0.047, 0.047, 0.034), deform=boxy(2.2)), SKIN, "head")
    b.add("ridge", tube([P(-0.05, -0.07, 0.03), P(0, -0.09, 0.024), P(0.05, -0.07, 0.03)], [0.012, 0.0145, 0.012]), SKIN, "head")
    b.add("nose", tube([P(0, -0.086, 0.012), P(0, -0.098, -0.008), P(0, -0.103, -0.018)], [0.011, 0.0135, 0.015]), SKINL, "head")
    b.add("nostril", ell(P(0.0155, -0.096, -0.021), (0.0135, 0.013, 0.0105), sub=3), SKINL, "head", mirror=True)
    b.add("lip", tube([P(-0.03, -0.09, -0.06), P(0, -0.103, -0.057), P(0.03, -0.09, -0.06)], [0.009, 0.0125, 0.009]), SKINL, "head")
    for s in (1, -1):
        n = unit(0.85 * s, -0.5, 0.05); x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x); c = P(0.08 * s, 0.0, -0.004); a = np.linspace(0, 2 * math.pi, 20, endpoint=False)
        R = np.array([[c + x * math.cos(q) * 0.02 * k + y * math.sin(q) * 0.03 * k + n * h for q in a] for k, h in ((0.1, -0.02), (0.8, -0.016), (1.0, 0.0), (0.95, 0.009), (0.7, 0.009), (0.5, 0.001), (0.02, 0.0))]); V, F = ex.solid(R)
        b.add(f"ear{s}", (V, F), None, "head", tint=ramp(np.append(np.repeat([0, 0, 0.3, 0.5, 0.5, 1, 1], 20), [0, 1]), [(0, SKIN), (0.5, SKINL), (1, SKIND)]), fuse=False, surface="skin")


def add_face(b, tree):
    at = caster(tree, lambda u, v: (np.array([u * 1.3, -0.5, v]), unit(-u * 0.9, 1, 0))); z = H[2]; kw = dict(fuse=False, surface="skin")
    b.add("mouth", cutout(at, so.stroke([(-0.036, z - 0.057), (-0.02, z - 0.0475), (0, z - 0.045), (0.02, z - 0.0475), (0.036, z - 0.057)], 0.006), 0.003, 0.008, 0.008), INK, "head", **kw)
    for s in (1, -1):
        b.add(f"hole{s}", cutout(at, so.oval(0.006, 0.0042, (0.0112 * s, z - 0.022), n=12), 0.0028, 0.007, 0.007), INK, "head", **kw)
        b.add(f"fold{s}", cutout(at, so.stroke([(s * 0.022, z - 0.014), (s * 0.034, z - 0.026), (s * 0.04, z - 0.042)], 0.0042), 0.0026, 0.007, 0.008), SKIND, "head", **kw)
        b.add(f"bag{s}", cutout(at, so.stroke([(s * 0.012, z - 0.0085), (s * 0.028, z - 0.0165), (s * 0.05, z - 0.01)], 0.004), 0.0026, 0.007, 0.008), SKINL, "head", **kw)
        # the white brows: three locks each, thick, that droop past the eye's outer corner
        for i, (P, w) in enumerate((([(0.008, -0.094, 0.034), (0.03, -0.097, 0.047), (0.054, -0.083, 0.045), (0.078, -0.064, 0.026)], 0.0135), ([(0.024, -0.09, 0.044), (0.046, -0.09, 0.056), (0.066, -0.074, 0.05), (0.084, -0.056, 0.036)], 0.0115), ([(0.01, -0.09, 0.04), (0.022, -0.094, 0.052), (0.04, -0.09, 0.062), (0.056, -0.078, 0.062)], 0.01))):
            b.add(f"brow{s}{i}", lick([H + np.array(p) * (s, 1, 1) for p in P], [w * 0.7, w, w * 0.8, 0.0012], (0, -1, 0.3), 0.75), WHITEL if i != 1 else WHITE, "head", fuse=False, surface="hair")


HZ = [0.36, 0.44, 0.5, 0.56, 0.62, 0.68, 0.72, 0.75, 0.768]
HX = [0.16, 0.156, 0.146, 0.13, 0.114, 0.103, 0.087, 0.06, 0.02]
HB = [0.176, 0.172, 0.166, 0.15, 0.124, 0.104, 0.084, 0.054, 0.015]


def mane_at(u, z):
    """Places on the mane that hangs over the shoulders and back: u from +X's cheek round behind to -X's."""
    u, z = np.broadcast_arrays(np.asarray(u, float), np.asarray(z, float)); q = np.radians(62 + 236 * u); f = np.interp(z, [0.36, 0.56, 0.68], [0.1, 0.07, 0.06]); ry = np.where(np.cos(q) > 0, f, np.interp(z, HZ, HB)); rx = np.interp(z, HZ, HX)
    r = ((np.abs(np.sin(q)) / rx) ** 2.1 + (np.abs(np.cos(q)) / ry) ** 2.1) ** (-1 / 2.1); return np.stack([r * np.sin(q), -0.012 - r * np.cos(q), z], -1)


def add_hair(b):
    kw = dict(surface="hair", jitter=0.42, sway=0.7, mix=0.4); side = lambda u, lo, hi: lo + (hi - lo) * np.sin(np.pi * u) ** 0.8
    tier(b, "manelow", mane_at, 11, lambda u: 0.66 + 0 * u, lambda u: side(u, 0.47, 0.36), "head", HAIR, deep=0.3, bump=0.013, thick=0.024, rise=0.012, per=8, nv=10, seed=3, **kw)
    tier(b, "manemid", mane_at, 9, lambda u: 0.735 - 0.05 * np.abs(2 * u - 1) ** 5, lambda u: side(u, 0.545, 0.475), "head", HAIR, deep=0.32, bump=0.013, thick=0.02, rise=0.02, per=8, nv=9, seed=6, **kw)
    tier(b, "manetop", mane_at, 7, lambda u: 0.762 + 0 * u, lambda u: side(u, 0.64, 0.6), "head", HAIR, deep=0.32, bump=0.013, thick=0.022, rise=0.024, per=9, nv=8, seed=9, **kw)
    # over the crown, swept back from the brow, a few points flying
    for i, (x, l, up, w) in enumerate(((0.0, 0.15, 0.06, 0.036), (0.034, 0.15, 0.05, 0.034), (-0.034, 0.15, 0.05, 0.034), (0.062, 0.13, 0.02, 0.03), (-0.062, 0.13, 0.02, 0.03), (0.018, 0.19, 0.045, 0.036), (-0.02, 0.19, 0.045, 0.036))):
        p = H + np.array([x, -0.062 + 0.35 * abs(x), 0.066 - 0.35 * abs(x)]); s = np.sign(x) if x else 0
        b.add(f"crown{i}", lick([p, p + (x * 0.15, 0.018, 0.034 - abs(x) * 0.1), p + (x * 0.4, l * 0.5, 0.036), p + (x * 0.8, l * 0.85, 0.0 + up * 0.2), p + (x * 1.4 + 0.01 * s, l * 1.12, up * 0.3)], [w * 0.7, w, w * 1.05, w * 0.65, 0.0015], (x * 4, 0, 1), 0.62), WHITEL if i % 2 == 0 else WHITE, "head", fuse=False, surface="hair")
    for s in (1, -1):                              # and down before the ears
        for i, (P, w) in enumerate((([(0.06, -0.018, 0.066), (0.086, -0.012, 0.046), (0.101, -0.01, 0.0), (0.108, -0.03, -0.07), (0.1, -0.052, -0.13)], 0.026), ([(0.03, -0.03, 0.084), (0.08, 0.004, 0.074), (0.112, 0.014, 0.01), (0.118, 0.006, -0.06), (0.122, -0.016, -0.12)], 0.03))):
            b.add(f"temple{s}{i}", lick([H + np.array(p) * (s, 1, 1) for p in P], [w * 0.6, w, w, w * 0.7, 0.0015], (s, -0.35, 0.2), 0.6), WHITE if i else WHITEL, "head", fuse=False, surface="hair")
    for i, (a, z, l, dz) in enumerate(((95, 0.665, 0.1, 0.012), (118, 0.6, 0.1, 0.008), (240, 0.655, 0.095, 0.014), (140, 0.545, 0.09, 0.0), (262, 0.6, 0.08, 0.006))):
        q = math.radians(a); o = np.array([math.sin(q), -math.cos(q), 0]); p = mane_at((a - 62) / 236, z) + o * 0.012
        b.add(f"flick{i}", lick([p + (0, 0, 0.05) - o * 0.02, p + (0, 0, 0.012) + o * 0.006, p + o * 0.028 + (0, 0, -0.02), p + o * l * 0.62 + (0, 0, -0.03 + dz)], [0.022, 0.026, 0.017, 0.0012], o + np.array([0, 0, 0.6]), 0.55), WHITE, "head", fuse=False, surface="hair")
    # the beard: one great fall that curls to its far side at the end, two locks a side over it, and the moustache
    B = [(0, "#C6C2CE"), (0.18, WHITE), (1, WHITEL)]; F = (0.12, -1, 0.1)
    tress(b, "beardmain", [(0, -0.135, 0.61), (0.002, -0.178, 0.53), (0.004, -0.19, 0.42), (0.0, -0.196, 0.31), (-0.012, -0.208, 0.21), (-0.052, -0.222, 0.14), (-0.112, -0.224, 0.128)], [0.05, 0.078, 0.088, 0.078, 0.06, 0.036, 0.001], [0.03, 0.036, 0.034, 0.03, 0.026, 0.018, 0.001], "head", stops=B, ridges=7, face=F, n=34, m=36, deep=0.2)
    for s in (1, -1):
        m = np.array([s, 1, 1.0])
        tress(b, f"beardside{s}", [np.array(p) * m for p in ((0.066, -0.086, 0.655), (0.088, -0.128, 0.58), (0.094, -0.158, 0.49), (0.082 + 0.012 * (s < 0), -0.17, 0.39), (0.088 + 0.02 * (s < 0), -0.176, 0.3))], [0.02, 0.036, 0.04, 0.028, 0.001], [0.014, 0.024, 0.026, 0.02, 0.001], "head", stops=B, ridges=3, face=(0.35 * s, -1, 0.1), n=20, m=20, seed=s + 1.0)
        tress(b, f"beardin{s}", [np.array(p) * m for p in ((0.04, -0.142, 0.625), (0.05, -0.184, 0.55), (0.054, -0.206, 0.44), (0.04, -0.212, 0.33), (0.016, -0.224, 0.225 if s > 0 else 0.26))], [0.018, 0.032, 0.036, 0.026, 0.001], [0.012, 0.018, 0.018, 0.014, 0.001], "head", stops=[(0, WHITEL), (1, WHITEL)], ridges=3, face=F, n=20, m=20, seed=2.0 * s)
        b.add(f"moustache{s}", lick([H + np.array(p) * m for p in ((0.03, -0.092, -0.036), (0.05, -0.088, -0.052), (0.062, -0.088, -0.09), (0.066, -0.098, -0.14))], [0.009, 0.0145, 0.0125, 0.0012], (s * 0.4, -1, 0), 0.7), WHITEL, "head", fuse=False, surface="hair")
    # the spray of leaves at the hairline
    for i, (x, dz, L, w) in enumerate(((0.0, 1.0, 0.07, 0.03), (0.42, 0.9, 0.058, 0.026), (-0.42, 0.9, 0.058, 0.026), (0.95, 0.6, 0.046, 0.022), (-0.95, 0.6, 0.046, 0.022))):
        petal(b, f"spray{i}", H + np.array([x * 0.012, -0.079 + 0.003 * (i % 3), 0.054]), (x, -0.12, dz), (0.1, -1, 0.2), L, w, LEAVES, "head", curl=0.02, thick=0.011)


# ==== the arms, a mesh of their own ===================================================================================================
ARM = {1: dict(S=(0.148, 0.0, 0.54), E=(0.226, -0.03, 0.405), W=(0.186, -0.168, 0.37), G=(0.164, -0.212, 0.366), up=(-0.1, -0.06, 1.0), look=(0.42, -0.9, 0.08), size=0.13, hem=(0.135, 0.2)),
       -1: dict(S=(0.148, 0.0, 0.54), E=(0.236, -0.045, 0.425), W=(0.25, -0.17, 0.475), G=(0.256, -0.214, 0.49), up=(0.12, 0.02, 1.0), look=(-0.5, -0.85, 0.08), size=0.125, hem=(0.13, 0.185))}


def fist(b, tag, bone, G, axis, out, r, col, nail):
    """A fist closed round a stick through G along axis, its knuckles toward out; r how thick a finger is."""
    G, y, o = np.array(G, float), unit(*axis), np.array(out, float); o = unit(*(o - y * (o @ y))); x = np.cross(y, o)
    b.add(f"palm{tag}", ell(G - o * r * 1.0, (r * 1.9, r * 1.7, r * 2.6)), col, bone)
    for i, h in enumerate((1.55, 0.5, -0.52, -1.48)):
        c = G + y * r * h * 1.03; P = [c + (o * math.cos(q) + x * math.sin(q)) * r * k for q, k in ((1.9, 2.0), (1.25, 2.2), (0.45, 2.25), (-0.4, 2.1), (-1.2, 1.7))]
        b.add(f"finger{tag}{i}", outward(tube(P, [r * 1.0, r * 1.16, r * 1.16, r * 1.05, r * 0.85], seg=10, per=3)), col, bone, fuse=False, surface="skin")
    P = [G - o * r * 1.6 - x * r * 1.2 + y * r * 1.4, G - x * r * 2.4 + y * r * 1.8, G + o * r * 1.3 - x * r * 2.0 + y * r * 1.3]
    b.add(f"thumb{tag}", outward(tube(P, [r, r * 1.05, r * 0.85], seg=10, per=3)), col, bone, fuse=False, surface="skin")


def fan(b, tag, bone, G, up, look, size):
    """A fan of long leaves in two rows on a stick that parts into twigs."""
    G, y, n = np.array(G, float), unit(*up), np.array(look, float); n = unit(*(n - y * (n @ y))); x = np.cross(y, n); T = G + y * 0.056
    b.add(f"stick{tag}", outward(tube([G - y * 0.074, G, T], [0.0125, 0.0115, 0.013], seg=9, per=3)), WOOD, bone, fuse=False, surface="skin")
    b.add(f"butt{tag}", outward(tube([G - y * 0.078, G - y * 0.07], [0.0135, 0.0135], seg=9, per=2)), WOODL, bone, fuse=False, surface="skin")
    for r, (m, spread_, L, lift, w) in enumerate(((11, 98, size, -0.004, 0.036), (8, 76, size * 0.82, 0.009, 0.034))):
        for i in range(m):
            a = math.radians(-spread_ + 2 * spread_ * (i + 0.5) / m); d = y * math.cos(a) + x * math.sin(a); l = L * (1 - 0.12 * abs(math.sin(a)))
            petal(b, f"fanleaf{tag}{r}_{i}", T + d * 0.018 + n * (lift + 0.0035 * (i % 2)), d, n, l, w, [(0, LEAFD), (0.3, LEAF if (i + r) % 2 else "#64904E"), (0.85, LEAFL if r else LEAF), (1, LEAFL)], bone, curl=0.04 * (r + 1), thick=0.01, shape=(0.3, 0.72, 1.0, 0.86, 0.04), m=7)
    for i, a in enumerate((-62, -32, 0, 32, 62)):
        d = y * math.cos(math.radians(a)) + x * math.sin(math.radians(a)); b.add(f"twig{tag}{i}", outward(tube([T - y * 0.02 + n * 0.006, T + d * 0.016 + n * 0.014, T + d * 0.052 + n * 0.017], [0.0085, 0.0075, 0.003], seg=7, per=3)), WOOD if i % 2 else WOODL, bone, fuse=False, surface="skin")


def add_arms(b):
    for s, J in ARM.items():
        m = np.array([s, 1, 1.0]); side = "R" if s > 0 else "L"; bone = "arm" + side; S, E, W, G = (np.array(J[q]) * m for q in "SEWG"); up, look = np.array(J["up"]) * m, np.array(J["look"]) * m
        b.add("delt" + side, ell(S + np.array([0.004, 0.006, -0.006]) * m, (0.068, 0.078, 0.07)), FUR, bone)
        b.add("sleeve" + side, tube([S, (S + E) / 2 + np.array([0.012, 0.006, 0]) * m, E, (E + W) / 2 + (0, 0, 0.006), W - unit(*(W - E)) * 0.012], [0.066, 0.072, 0.07, 0.062, 0.05], seg=20), FUR, bone)
        b.add("wrist" + side, tube([W - unit(*(G - E)) * 0.03, W, G - look * 0.022], [0.03, 0.028, 0.026]), SKIN, bone)
        fist(b, side, bone, G, up, look, 0.0145, SKIN, NAIL); fan(b, side, bone, G, up, look, J["size"])
        # the hanging sleeve: a bell of fur, long at the elbow, its mouth along the forearm
        f = W - E; f = np.array([f[0], f[1], 0]); L = np.linalg.norm(f); f /= L; g = np.array([-f[1], f[0], 0]); C = (E + W) / 2 - f * 0.012; top = min(E[2], W[2]) + 0.03; low = J["hem"]
        def bell(u, t):
            u, t = np.broadcast_arrays(np.asarray(u, float), np.asarray(t, float)); q = 2 * math.pi * u; c, h = np.cos(q), np.sin(q); a = L / 2 + 0.05 + 0.014 * t; w = 0.052 + 0.012 * t
            z0 = np.interp(c, [-1, 1], [E[2] + 0.03, W[2] + 0.004]); z1 = np.interp(c, [-1, -0.2, 1], [low[0], low[0] + 0.01, low[1]])
            return C + f * (a * np.sign(c) * np.abs(c) ** 0.85)[..., None] + g * (w * h)[..., None] * s + np.stack([0 * u, 0 * u, z0 + (z1 - z0) * t - C[2]], -1) - f * (0.03 * t)[..., None]
        tier(b, "bell" + side, bell, 13, lambda u: 0 * u, lambda u: 1 + 0 * u, bone, ROBE, deep=0.24, bump=0.011, thick=0.02, rise=0.004, per=7, nv=9, seed=4 + s, closed=True, jitter=0.4, sway=0.5, mix=0.3, tilt=0)
        # the cape's upper tier over the shoulder, and the ragged cuff
        o = unit(1 * s, 0.05, 0)
        def cap(u, t):
            u, t = np.broadcast_arrays(np.asarray(u, float), np.asarray(t, float)); q = np.radians(-112 + 224 * u); e = np.radians(78 - 92 * t); d = np.stack([np.cos(e) * np.cos(q) * s, np.cos(e) * np.sin(q), np.sin(e)], -1)
            return S + np.array([0.0, 0.006, -0.01]) + d * np.array([0.088, 0.094, 0.09]) - np.stack([0 * t, 0 * t, 0.045 * t ** 2], -1)
        tier(b, "shoulder" + side, cap, 8, lambda u: 0 * u, lambda u: 1 + 0 * u, bone, ROBE, deep=0.3, bump=0.012, thick=0.022, rise=0.01, per=8, nv=8, seed=12 + s, jitter=0.4, sway=0.5, mix=0.4, tilt=0)
        for i, t in enumerate((0.05, 0.2, 0.36, 0.52, 0.68, 0.84)):
            P = bell(np.array([t]), np.array([0.68]))[0]; o2 = unit(*((P - C) * (1, 1, 0))); petal(b, f"sleeveleaf{side}{i}", P + o2 * 0.004, o2 * 0.22 + f * (0.2 - 0.4 * (i % 2)) + np.array([0, 0, -1.0]), o2, 0.066, 0.028, LEAVES, bone, curl=0.08, thick=0.01)


WISE = [(-1.0, -0.12), (-0.55, 0.2), (0.05, 0.3), (0.62, 0.2), (1.04, -0.1), (0.7, -0.56), (0.05, -0.8), (-0.62, -0.62)]


def arborsage(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_robe(b); add_feet(b); add_head(b); tree = b.skin(0.0082)
    add_face(b, tree); add_hair(b)
    parts = list(k.parts)
    big = b.grow((0, -0.02, 0.56), 1.1, keep=("beard",)); tree = b.skin(0.0085)
    ob = b.build(voxel=0.0085, smooth=4, band=0.005, wband=0.04)
    hang = lambda Q: (lambda w: {"head": w, "body": 1 - w})(smoothstep(0.42, 0.61, Q[:, 2]))
    sibling("nimbolga").reweigh(b, ob, parts, ("beard",), hang)
    sibling("nimbolga").reweigh(b, ob, parts, ("manelow", "manemid"), lambda Q: (lambda w: {"head": w, "body": 1 - w})(smoothstep(0.4, 0.62, Q[:, 2])))
    ex.eyes_of(b, tree, big(H + (0.031, -0.09, 0.01)), (0.32, -0.94, 0.0), (0.0264, 0.0226), WISE,
               [(None, "#E9DFC4", None), (so.oval(0.46, 0.66, (-0.05, 0.02), n=16), "#D9A233", None), (so.oval(0.24, 0.4, (-0.05, 0.02), n=12), "#1A1420", None), (so.oval(0.12, 0.15, (0.08, 0.2), n=10), "#FFFFFF", None)], INK,
               brow=(0.02, 0.4), line=0.3, fine=0.008, rim=1.2, shut="#0F0E18", lashes=([(-1.2, 0.0), (-0.55, 0.32), (0.05, 0.42), (0.62, 0.32), (1.25, -0.12)], 0.0085))
    add_arms(b)
    parts = list(k.parts); ob = b.build(voxel=0.0095, smooth=4, band=0.005, wband=0.03, name="arms")
    # the hanging sleeve goes with the arm at its top and lags behind it at its hem, as cloth does
    sibling("nimbolga").reweigh(b, ob, parts, ("bell", "sleeveleaf"), lambda Q: (lambda w: {"arm{s}": w, "body": 1 - w})(0.45 + 0.55 * smoothstep(0.15, 0.4, Q[:, 2])))
    k.export(out)


if __name__ == "__main__":
    arborsage(*args())
