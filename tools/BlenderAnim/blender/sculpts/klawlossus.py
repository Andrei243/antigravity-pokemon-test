# Klawlossus (No. 2950 of our own, grown from Klawf) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/klawlossus.py -- <the export's Klawlossus.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2950-Klawlossus.jpg) and its three views: Klawf grown into a walking
# cliff: a barrel of a crimson body plated in grey steel, six legs in greaves that end in blades, crags on its back, a
# ledge of rock for a brow and rock for teeth, its eyes gone up on two long stalks, half shut under slanted lids; and what a
# player must see first, one claw that is a boulder nearly as big as its body, all shards and steel studs, where the other
# is a crab's small nipper. The great claw is on +X, the side the front camera sees (the drawing has it on the other).
# The sheet's front view is written in its own pixels through px(X, Z, y), its side view through sx(X).
# Joints: body (0, 0, 0.212), head (0, -0.053, 0.297), arm (0.159, -0.042, 0.233), leg (0.138, -0.064, 0.17), hind
# (0.138, 0.021, 0.17), hind.001 (0.138, 0.095, 0.17): the arms hang higher than their joints, so they follow them in part.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, sheet, lathe, srgb, unit, spline, spread, smoothstep, inside, outward, boxy, sibling, args

gl, ra, so = sibling("glacirune"), sibling("raitenko"), sibling("somnarna")
Bird, ramp = gl.Bird, gl.ramp
cutout, caster = sibling("totemsight").cutout, sibling("cerberhound").caster
tone = sibling("guillotyne").tone
te = sibling("terrakhan")
eased = sibling("mephitarch").eased

RED, REDL, REDD = "#872C3B", "#9E3C4C", "#502029"
STEEL, STEELD, BLADE = ("#545B63", "#8E969F", "#2E3339"), ("#3E444B", "#666E77", "#23272C"), ("#7F858D", "#CDD3D9", "#484D54")
ROCK, ROCKL, ROCKD = ("#776A61", "#9C8F84", "#4A3F3B"), ("#83766C", "#A99C90", "#544942"), ("#64584F", "#83766B", "#3F3531")
STALK, STALKD = "#8F6863", "#6A4745"
MAW, INK, WHITE = "#2A1216", "#1A1416", "#EADBB6"

S = 0.00143
px = lambda X, Z, y=0.0: np.array([(330 - X) * S, y, (622 - Z) * 0.0014])
BC, BR = np.array([0, 0.0, 0.392]), np.array([0.152, 0.142, 0.158])


def plate_of(b, name, shape, metal, bone, mirror=False):
    V, F = outward(shape); b.add(name, (V, F), None, bone, tint=tone(V, F, metal), fuse=False, mirror=mirror, surface="metal")


def armour(b, name, at, O, bone="body", lift=0.013, mirror=True, metal=STEEL, fine=0.03):
    """A plate cut to lie on the body: a dark edge standing out of the hide and a lit face a step above it."""
    O = np.array(O, float); c = O.mean(0)
    plate_of(b, name, cutout(at, O, lift, lift + 0.014, fine), STEELD, bone, mirror)
    plate_of(b, name + "face", cutout(at, c + (O - c) * 0.85, lift + 0.0065, 0.009, fine), metal, bone, mirror)


def spike(b, name, p, d, L, r, bone, mirror=False):
    plate_of(b, name, lathe(p, d, [(0, -0.012), (r * 1.12, -0.012), (r, 0.004), (r * 0.5, L * 0.55), (0, L)], seg=8), BLADE, bone, mirror)


def rock(b, name, c, r, tones, bone, seed, n=26, rough=0.16, turn=(0, 0, 0)):
    """A boulder of flat faces."""
    from mathutils import Euler
    rs = np.random.RandomState(seed); D = spread(n, seed) * rs.uniform(1 - rough, 1 + rough * 0.6, n)[:, None]; M = np.array(Euler([math.radians(t) for t in turn]).to_matrix())
    te.stony(b, name, hull(np.array(c) + (D * np.array(r)) @ M.T, merge=11.0), tones, bone)


def shard(b, name, p, d, L, w, tones, bone, seed, flat=0.6, up=(0, -1, 0.2)):
    """A splinter of rock: broad and uneven at its foot, a shoulder, a broken point."""
    rs = np.random.RandomState(seed); d = unit(*d); x = unit(*np.cross(d, up)); y = np.cross(d, x); P = []
    for f, g in ((-0.35, 0.85), (0.12, 1.0), (0.52, 0.74), (0.86, 0.3), (1.0, 0.08)):
        for i in range(5):
            a = 2 * math.pi * (i + 0.3) / 5; q = g * w * rs.uniform(0.86, 1.12); P.append(np.array(p) + d * L * (f + 0.05 * rs.uniform(-1, 1) * (g > 0.2)) + x * math.cos(a) * q + y * math.sin(a) * q * flat)
    te.stony(b, name, hull(P, merge=8.0), tones, bone)


# ---- the body ----------------------------------------------------------------------------------------------------------
LEGS = (("leg{s}", (0.085, -0.07, 0.275), (0.155, -0.125, 0.3), (0.212, -0.172, 0.262), (0.226, -0.188, 0.115), (0.216, -0.196, 0.0)),
        ("hind{s}", (0.105, 0.012, 0.275), (0.195, 0.016, 0.31), (0.27, 0.02, 0.27), (0.292, 0.022, 0.118), (0.284, 0.02, 0.0)),
        ("hind{s}.001", (0.085, 0.085, 0.275), (0.15, 0.125, 0.3), (0.198, 0.158, 0.262), (0.214, 0.174, 0.115), (0.206, 0.182, 0.0)))


def add_body(b):
    b.add("barrel", ell(BC, BR, deform=boxy(2.25)), RED, "body")
    b.add("paunch", ell((0, 0.004, 0.31), (0.128, 0.122, 0.085)), RED, "body")
    b.add("collar", ell((0, -0.085, 0.49), (0.088, 0.062, 0.045)), RED, "body")                     # the hood of the face
    b.add("lip", tube([px(370, 288, -0.128), px(352, 272, -0.15), px(330, 268, -0.156), px(308, 272, -0.15), px(290, 288, -0.128)], [0.015, 0.018, 0.02, 0.018, 0.015]), RED, "body")
    for i, (bone, h, m, kn, an, ft) in enumerate(LEGS):
        b.add(f"thigh{i}", tube([h, m, kn], [0.041, 0.034, 0.028]), RED, bone, mirror=True)
        b.add(f"shin{i}", tube([kn, (np.array(kn) + an) / 2 + (0, 0, 0.0), an, np.array(an) * 0.75 + np.array(ft) * 0.25], [0.029, 0.026, 0.021, 0.014]), RED, bone, mirror=True)


def add_legs(b):
    for i, (bone, h, m, kn, an, ft) in enumerate(LEGS):
        h, m, kn, an, ft = [np.array(q, float) for q in (h, m, kn, an, ft)]; o = unit(kn[0], kn[1], 0); side = np.cross((0, 0, 1.0), o)
        # the thigh's plate, a trough over its top
        t = unit(*(kn - m)); up = unit(*(np.array([0, 0, 1.0]) - t * t[2])); w = np.cross(t, up)
        def top(u, v):
            a = np.radians(-78 + 156 * v); c = m + (kn - m)[None, None] * (0.02 + 0.93 * u)[..., None]; r = 0.0415 - 0.004 * u
            return c + (up * np.cos(a)[..., None] + w * np.sin(a)[..., None]) * r[..., None]
        plate_of(b, f"cuisse{i}", sheet(top, 5, 9, 0.013), STEEL, bone, True)
        # the knee: a blade that stands up out of it
        k = kn + o * 0.017; P = [k + side * s * q + o * e + np.array([0, 0, z]) for z, q, e in ((-0.036, 0.021, 0.004), (0.0, 0.033, 0.004), (0.03, 0.026, 0.0), (0.105, 0.0025, 0.006)) for s in (1, -1)] + [k + o * 0.024 + (0, 0, -0.012), k + o * 0.02 + (0, 0, 0.03), k - o * 0.016 + (0, 0, 0.02), k - o * 0.012 + (0, 0, -0.03), k + (0, 0, -0.056) + o * 0.016]
        plate_of(b, f"knee{i}", hull(P, merge=4.0), STEEL, bone, True)
        # the greave: lapped plates down the outer side, each drawn to a point below
        d = unit(*(an - kn)); f = unit(*(o - d * (o @ d))); x = np.cross(d, f); L = np.linalg.norm(an - kn)
        for j, (t0, t1) in enumerate(((0.16, 0.42), (0.36, 0.62), (0.56, 0.84))):
            def lame(u, v):
                e = 1 - np.abs(2 * u - 1); a = np.radians(-88 + 176 * u); r = 0.035 - 0.0085 * (t0 + t1) / 2 + 0.0075 * v + 0.004 * e; q = t0 - 0.1 + (t1 - t0) * v + 0.24 * e      # each a chevron
                return kn + d * (q * L)[..., None] + (f * np.cos(a)[..., None] + x * np.sin(a)[..., None]) * r[..., None]
            plate_of(b, f"greave{i}{j}", sheet(lame, 13, 4, 0.0115), STEEL if j != 1 else ("#4B5259", "#828A92", "#2A2E34"), bone, True)
        # the foot: a long blade that curves in under it
        P = []
        for t_, q, e in ((-0.16, 0.017, 0.016), (0.1, 0.0235, 0.021), (0.42, 0.018, 0.016), (0.8, 0.0075, 0.007), (1.0, 0.001, 0.001)):
            c = an + (ft - an) * t_ + o * 0.014 * math.sin(math.pi * min(max(t_, 0), 1)); P += [c + side * q, c - side * q, c + o * e, c - o * e * 0.8]
        P = [np.array([p[0], p[1], max(p[2], 0.0005)]) for p in P]; plate_of(b, f"blade{i}", hull(P, merge=3.0), BLADE, bone, True)


def add_armour(b, tree):
    front = caster(tree, lambda u, v: (np.array([u, -0.5, v]), np.array([0, 1.0, 0]))); g = lambda P: [tuple(px(X, Z)[[0, 2]] * (-1, 1)) for X, Z in P]       # drawn on the viewer's right, laid on both
    armour(b, "groin", front, [tuple(px(X, Z)[[0, 2]]) for X, Z in ((262, 408), (290, 414), (330, 424), (370, 414), (398, 408), (386, 430), (362, 446), (330, 452), (298, 446), (274, 430))], mirror=False, lift=0.008)
    armour(b, "flank", front, g([(334, 398), (362, 396), (398, 366), (416, 350), (412, 384), (388, 410), (352, 424), (334, 418)]), lift=0.012, metal=("#434950", "#6F7780", "#262A2F"))
    armour(b, "breast", front, g([(332, 402), (330, 372), (346, 350), (376, 344), (402, 320), (416, 328), (416, 352), (394, 378), (362, 396)]), lift=0.021)
    # the carapace: broad hoops from side to side over the back, each lapped on the next
    c, r = BC + (0, 0.004, 0.0), BR * (1.09, 1.1, 1.12)
    def hoop(b0, b1, a0, a1, l0, l1, seed):
        rs = np.random.RandomState(seed); jag = rs.uniform(-1, 1, 14)
        def at(u, v):
            a = np.radians(a0 + (a1 - a0) * u); q = b0 + (b1 - b0) * v; q = q + 4.0 * np.interp(u * 13, np.arange(14), jag) * smoothstep(0.5, 1.0, v); q = np.radians(q); l = (l0 + (l1 - l0) * v)[..., None]
            n = np.stack([np.sin(a) * np.cos(q), np.sin(q), np.cos(a) * np.cos(q)], -1); return c + n * (r + l)
        return at
    for i, (q0, q1, a, l0, l1) in enumerate(((-6, -36, 60, 0.004, 0.014), (30, -8, 80, 0.006, 0.018), (56, 26, 88, 0.006, 0.02), (88, 51, 88, 0.006, 0.021))):
        at = hoop(q0, q1, -a, a, l0, l1, i + 4); plate_of(b, f"hoop{i}", sheet(at, 27, 6, 0.016), STEEL, "body")
    armour(b, "back", caster(tree, lambda u, v: (np.array([u, 0.6, v]), np.array([0, -1.0, 0]))), [(-0.07, 0.452), (0.0, 0.468), (0.07, 0.452), (0.118, 0.425), (0.128, 0.375), (0.09, 0.325), (0.0, 0.29), (-0.09, 0.325), (-0.128, 0.375), (-0.118, 0.425)], mirror=False, lift=0.016)
    for i, (p, n) in enumerate((((0.0, 0.15, 0.505), (0, 1, 0.9)), ((0.1, 0.135, 0.485), (0.6, 0.9, 0.8)), ((-0.1, 0.135, 0.485), (-0.6, 0.9, 0.8)))):
        spike(b, f"backspike{i}", p, n, 0.05, 0.017, "body")
    # the plates over the breast's two corners
    diag = caster(tree, lambda u, v: (np.array([0.1, -0.1, 0.46]) + np.array([0.76, 0.64, 0]) * u + np.array([-0.26, 0.31, 0.91]) * v + np.array([0.58, -0.7, 0.4]) * 0.3, -unit(0.58, -0.7, 0.4)))
    armour(b, "corner", diag, [(-0.052, 0.058), (0.02, 0.066), (0.068, 0.04), (0.066, -0.028), (0.03, -0.052), (-0.03, -0.04), (-0.06, 0.004)], lift=0.02)
    # the pauldrons: two lapped domes to a side, the greater over the great claw
    for s, k in ((1, 1.16), (-1, 0.9)):
        o = np.array([0.155 * s, 0.004, 0.432])
        for j, (rr, e0, e1, l) in enumerate(((0.088, -20, 28, 0.0), (0.1, 8, 84, 0.0))):
            def dome(u, v):
                a = np.radians(-88 + 176 * u); e = np.radians(e0 + (e1 - e0) * v - 7 * (1 - v) * np.abs(np.sin(3 * a))); q = rr * k
                return o + np.stack([np.cos(e) * np.cos(a) * s * 0.98, np.cos(e) * np.sin(a) * 1.12, np.sin(e) * 0.86], -1) * q
            plate_of(b, f"pauldron{'R' if s > 0 else 'L'}{j}", sheet(dome, 17, 7, 0.016), STEEL if j else STEELD, "body")
        for i, (a, e, L) in enumerate(((-52, 30, 0.056), (-2, 40, 0.068), (46, 32, 0.056), (-28, 14, 0.03))):
            a, e = math.radians(a), math.radians(e); n = np.array([math.cos(e) * math.cos(a) * s, math.cos(e) * math.sin(a), math.sin(e)]); p = o + n * (0.98, 1.12, 0.86) * 0.104 * k; spike(b, f"pspike{'R' if s > 0 else 'L'}{i}", p, unit(*(n + np.array([0, 0, 0.25]))), L * k, 0.0165 * k, "body")


def add_crags(b):
    for i, (p, d, L, w, t) in enumerate((((0.052, 0.052, 0.575), (0.12, 0.1, 1), 0.115, 0.05, ROCK), ((0.098, 0.03, 0.555), (0.5, 0.1, 1), 0.07, 0.034, ROCKD), ((0.012, 0.085, 0.565), (-0.1, 0.5, 1), 0.072, 0.036, ROCKL), ((-0.05, 0.05, 0.575), (-0.3, 0.2, 1), 0.066, 0.034, ROCK), ((-0.092, 0.03, 0.55), (-0.7, 0.1, 1), 0.05, 0.027, ROCKD), ((0.07, 0.105, 0.53), (0.5, 0.9, 0.8), 0.07, 0.036, ROCK), ((-0.045, 0.11, 0.535), (-0.4, 0.9, 0.7), 0.06, 0.032, ROCKL))):
        shard(b, f"crag{i}", p, d, L, w, t, "body", 20 + i, flat=0.85)
    # the brow, a ledge of rock behind the stalks
    te.crag(b, "ledge", [(0.185, -0.066, 0.612), (0.125, -0.108, 0.572), (0.055, -0.136, 0.552), (-0.012, -0.146, 0.546), (-0.075, -0.13, 0.555), (-0.128, -0.095, 0.566), (-0.17, -0.06, 0.58)], [0.004, 0.026, 0.036, 0.043, 0.038, 0.026, 0.004], ROCK, "head", seg=5, seed=8, flat=0.72, rough=0.2)
    for i, (p, d, L, w) in enumerate((((0.09, -0.115, 0.585), (0.5, 0.1, 1), 0.035, 0.022), ((-0.03, -0.135, 0.575), (-0.2, 0.1, 1), 0.03, 0.024), ((-0.105, -0.105, 0.58), (-0.8, 0.1, 1), 0.035, 0.018))):
        shard(b, f"ledgetop{i}", p, d, L, w, ROCKL, "head", 60 + i, flat=0.8)


def add_teeth(b, tree):
    """Rock for teeth: two great blocks above, a row below that bites up outside them."""
    front = caster(tree, lambda u, v: (np.array([u, -0.5, v]), np.array([0, 1.0, 0]))); c = np.array([330, 306.0]); big = lambda P, k=1.2: [c + (np.array(q, float) - c) * k for q in P]
    b.add("maw", cutout(front, [tuple(px(X, Z)[[0, 2]]) for X, Z in big([(292, 292), (310, 276), (330, 280), (350, 276), (368, 292), (366, 322), (348, 336), (330, 332), (312, 336), (294, 322)])], 0.003, 0.008, 0.03), MAW, "body", fuse=False, surface="skin")
    T = (("upper", [(332.5, 277), (347, 272), (358, 281), (359, 296), (351, 304), (345, 318), (338, 316), (333, 303)], 0.034, ROCKL), ("under", [(331, 311), (341, 317), (347, 310), (351, 322), (346, 335), (331, 331)], 0.03, ROCK), ("fang", [(348, 334), (349, 313), (357, 296), (366, 312), (366, 330), (358, 338)], 0.044, ROCK), ("tusk", [(364, 330), (366, 308), (377, 286), (382, 300), (379, 320), (370, 332)], 0.034, ROCKD))
    for n, P, out_, t in T:
        P = big(P); P = [q + (0, -5 if n == "upper" else 5 if n == "under" else 2) for q in P]; m = np.mean(P, 0); q = []
        for X, Z in P:
            x, _, z = px(X, Z); y = front(np.array([x]), np.array([z]), np.array([0.0]))[0][1]; X2, Z2 = m + (np.array([X, Z]) - m) * 0.74; x2, _, z2 = px(X2, Z2); q += [(x, y + 0.014, z), (x, y - out_ * 0.6, z), (x2, y - out_, z2)]
        V, F = hull(q, merge=6.0); b.add(n, (V, F), None, "body", tint=tone(V, F, t), fuse=False, mirror=True, surface="shell")
    for s in (1, -1):
        b.add(f"nostril{s}", cutout(front, [(s * 0.008, 0.508), (s * 0.019, 0.514), (s * 0.022, 0.505), (s * 0.013, 0.5)], 0.003, 0.006, 0.01), REDD, "body", fuse=False, surface="skin")


# ---- the stalks ----------------------------------------------------------------------------------------------------------
EYE_AT = np.array([0.072, -0.146, 0.658])


def add_stalks(b):
    b.add("stalk", tube([(0.045, -0.128, 0.49), (0.047, -0.142, 0.54), (0.058, -0.143, 0.6), (0.069, -0.14, 0.65)], [0.024, 0.0175, 0.0165, 0.02]), STALK, "head", mirror=True)
    b.add("bulb", ell(EYE_AT, (0.0375, 0.036, 0.046)), STALK, "head", mirror=True)
    b.add("socket", ell((0.045, -0.126, 0.498), (0.031, 0.027, 0.017)), RED, "head", mirror=True)


# ---- the claws -----------------------------------------------------------------------------------------------------------
def add_great_claw(b):
    B = "armR"
    rock(b, "palm", (0.318, -0.058, 0.305), (0.085, 0.092, 0.155), ROCKD, B, 11, n=24, rough=0.16, turn=(-24, 18, 0))
    rock(b, "wrist", (0.27, -0.03, 0.405), (0.075, 0.08, 0.062), ROCKD, B, 12, n=24)
    # blocks of rock lapped over its face, the great plate in their midst
    for i, (p, n, up, w, h, t, tn, sd) in enumerate((((0.335, -0.118, 0.33), (0.3, -1, 0.35), (0.25, 0.3, 1), 0.054, 0.066, 0.042, ROCKL, 1), ((0.378, -0.088, 0.268), (0.85, -0.8, 0.1), (0.3, 0.2, 1), 0.042, 0.062, 0.036, ROCK, 2), ((0.272, -0.112, 0.372), (-0.2, -0.9, 0.7), (0.4, 0.4, 1), 0.045, 0.04, 0.036, ROCK, 3), ((0.33, -0.15, 0.215), (0.4, -1, -0.1), (0.5, 0.2, 1), 0.058, 0.04, 0.034, ROCKL, 4), ((0.382, -0.03, 0.325), (1, 0.1, 0.4), (0, 0.2, 1), 0.05, 0.062, 0.036, ROCK, 5))):
        te.boulder(b, f"block{i}", p, n, up, w, h, t, tn, B, seed=sd, k=6)
    rock(b, "knuckle", (0.265, -0.152, 0.212), (0.092, 0.062, 0.05), ROCK, B, 14, n=24, rough=0.1, turn=(-28, 24, 0))
    # the shards that stand off its outer edge, the longest above
    for i, (p, d, L, w, t) in enumerate((((0.352, -0.01, 0.4), (0.42, 0.15, 1), 0.125, 0.062, ROCK), ((0.396, -0.02, 0.335), (0.8, 0.1, 1), 0.1, 0.052, ROCKD), ((0.4, -0.05, 0.24), (1, 0, 0.5), 0.07, 0.04, ROCK), ((0.375, -0.09, 0.185), (1, -0.1, 0.0), 0.06, 0.028, ROCKD), ((0.292, 0.0, 0.43), (0.05, 0.2, 1), 0.065, 0.04, ROCKL), ((0.33, 0.04, 0.38), (0.3, 0.9, 0.7), 0.09, 0.045, ROCKD), ((0.36, 0.035, 0.29), (0.7, 1, 0.1), 0.085, 0.045, ROCK), ((0.33, 0.02, 0.21), (0.5, 0.9, -0.4), 0.07, 0.04, ROCKD), ((0.235, -0.09, 0.37), (-0.35, -0.6, 1), 0.075, 0.028, ROCK))):
        shard(b, f"shard{i}", p, d, L, w, t, B, 40 + i, flat=0.75)
    # the fingers: the upper one hooks down, the lower one runs out long and turns up; both toothed on their inner edge
    for n, P, R, seed in (("upper", [(0.225, -0.13, 0.285), (0.2, -0.19, 0.285), (0.165, -0.238, 0.252), (0.135, -0.262, 0.198), (0.122, -0.262, 0.135)], [0.05, 0.057, 0.05, 0.034, 0.004], 3), ("lower", [(0.285, -0.16, 0.2), (0.262, -0.21, 0.16), (0.215, -0.252, 0.112), (0.15, -0.282, 0.076), (0.072, -0.296, 0.088)], [0.058, 0.063, 0.056, 0.038, 0.004], 4)):
        te.crag(b, n, P, R, ROCKL if n == "lower" else ROCK, B, seg=8, seed=seed, flat=0.72, rough=0.07)
    for i, (p, d, L, w) in enumerate((((0.19, -0.205, 0.235), (0.2, -0.3, -1), 0.045, 0.022), ((0.158, -0.236, 0.205), (0.35, -0.3, -1), 0.04, 0.019), ((0.225, -0.232, 0.165), (-0.75, -0.3, 0.9), 0.045, 0.023), ((0.182, -0.262, 0.128), (-0.6, -0.3, 1), 0.042, 0.021), ((0.138, -0.282, 0.105), (-0.4, -0.2, 1), 0.034, 0.017))):
        shard(b, f"tooth{i}", p, d, L, w, ROCKL, B, 70 + i, flat=0.8)
    for i, (p, d, L) in enumerate((((0.352, -0.158, 0.36), (0.35, -1, 0.35), 0.052), ((0.328, -0.158, 0.3), (0.2, -1, 0.15), 0.05), ((0.402, -0.115, 0.29), (0.9, -0.8, 0.15), 0.05), ((0.25, -0.142, 0.378), (-0.25, -0.7, 1), 0.06), ((0.352, -0.182, 0.222), (0.5, -1, 0.0), 0.046))):
        spike(b, f"stud{i}", p, d, L, 0.0165, B)


def add_small_claw(b):
    B = "armL"; W = np.array([-0.222, -0.112, 0.352])
    b.add("nip", outward(ell(W, (0.034, 0.03, 0.028), rot=(0, 24, 20), sub=3)), "#776A61", B, fuse=False, surface="shell")
    for n, P, R in (("nipa", [W + (-0.012, -0.012, 0.012), W + (-0.042, -0.03, 0.036), W + (-0.072, -0.045, 0.034), W + (-0.088, -0.05, 0.012)], [0.02, 0.0175, 0.012, 0.002]), ("nipb", [W + (-0.018, -0.012, -0.006), W + (-0.044, -0.03, -0.004), W + (-0.066, -0.042, 0.004)], [0.016, 0.012, 0.002])):
        te.crag(b, n, P, R, ROCKL, B, seg=7, seed=2, flat=0.8, rough=0.04)


HALF = (0.0235, 0.0285)
EYE = [(-0.98, 0.1), (-0.5, 0.42), (0.05, 0.7), (0.62, 0.92), (0.92, 0.45), (0.94, -0.25), (0.6, -0.82), (0.0, -1.02), (-0.6, -0.82), (-0.94, -0.35)]


def klawlossus(src, out):
    k = Kit(src, coat="shell"); b = Bird(k)
    add_body(b); trunk = b.skin(0.0075)
    b.add("shoulder", tube([(0.12, 0.0, 0.42), (0.19, -0.008, 0.425), (0.262, -0.026, 0.405)], [0.07, 0.066, 0.056]), RED, "armR")
    b.add("armsmall", tube([(-0.12, 0.0, 0.415), (-0.175, -0.012, 0.4), (-0.205, -0.045, 0.358), (-0.214, -0.095, 0.35)], [0.055, 0.042, 0.031, 0.024]), RED, "armL")
    add_stalks(b)
    b.paint(lambda P: 0.75 * smoothstep(0.34, 0.27, P[:, 2]), REDD, on=["barrel", "paunch"]); b.paint(lambda P: 0.5 * smoothstep(0.43, 0.5, P[:, 2]), REDL, on=["barrel", "collar", "lip"])
    b.paint(lambda P: 0.8 * smoothstep(0.52, 0.485, P[:, 2]) * inside(np.abs(np.abs(P[:, 0]) - 0.045) - 0.03, 0.008), REDD, on=["socket"])
    add_legs(b); add_armour(b, trunk); add_crags(b); add_teeth(b, trunk); add_great_claw(b); add_small_claw(b)
    ob = b.build(voxel=0.0068, smooth=4, band=0.006, wband=0.035)
    eased(ob, "armR", "body", 0.24); eased(ob, "armL", "body", 0.45); eased(ob, "head", "body", 0.6)
    P, F, _ = k.surfaces[k.name]; skin = BVHTree.FromPolygons(P.tolist(), F); a, h = HALF; E = [(so.Face(skin, EYE_AT + (0.004, -0.034, 0.002), (0.22, -1, 0.04), s), "RL"[s < 0]) for s in (1, -1)]
    def lay(state):
        for f, s in E:
            big = lambda O, q: [(u * a * q, v * h * q) for u, v in O]; c = (-a * 0.05, -h * 0.08)
            pupil = so.clip(so.oval(a * 0.3, h * 0.46, c, n=18), h * 0.52, 0.42)
            so.eye(b, f, "eye" + s, state, [(big(EYE, 1.17), INK, None, 0.003), (big(EYE, 1.0), WHITE, None, 0.0045), (pupil, INK, None, 0.006), (so.oval(a * 0.1, h * 0.14, (c[0] - a * 0.1 * (1 if s == "R" else -1), h * 0.12), n=9), "#FFFFFF", None, 0.0075)], (a, h), INK, brow=(0.14, 0.62), line=0.24, fine=0.008)
    ra.states(b, lay)
    import bpy
    for o in bpy.data.objects:                                                 # the eyes keep to their stalks
        if o.type == "MESH" and o.name.startswith("eyes."):
            eased(o, "head", "body", 0.6)
    k.export(out)


if __name__ == "__main__":
    klawlossus(*args())
