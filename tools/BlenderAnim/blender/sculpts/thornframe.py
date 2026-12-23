# Thornframe (No. 2995 of our own, grown from Iron Thorns) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/thornframe.py -- <the export's Thornframe.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2995-Thornframe.jpg) and the side and back views of its three-view sheet,
# whose pixels its places are written in: the machine tyrant grown into a hunched colossus of black and brown stone bound in
# bronze. The plates down its back have become a cage of crystal rods, lit from their feet, joined by crossbars: that a player
# must see first. Its jaw is a bucket of plate with a furnace in it, its shoulders and one forearm bristle with shards.
# For others: `rod` (a crystal bar whose light runs up it, its end a chisel), `plated` (a plate with a dark edge cut to lie on a
# surface), `Side` (the sheet's side view as places, front at small X), `scree` (boulders set over a back).
# Joints: body (0, 0, 0.509), arm (0.16, -0.02, 0.657), tail (0, 0.12, 0.36), head (0, -0.04, 0.721), jaw (0, -0.07, 0.774),
# leg (0.11, 0, 0.339).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, lathe, loop, srgb, unit, spline, smoothstep, inside, axes, outward, sibling, args

ho = sibling("hoarsteed")
Limb, ramp, Bird, cutout, so, ex, tone, cut = ho.Limb, ho.ramp, ho.Bird, ho.cutout, ho.so, ho.ex, ho.tone, ho.cut
kl = sibling("klawlossus"); te = kl.te
side = sibling("voltcourser").side
brush = sibling("lelenui").brush
trace = sibling("colossurk").trace
ease = sibling("aurelias").ease

STONE = ("#5B4D3C", "#7C6A51", "#3B3227")               # its brown flesh of stone
CRAG = ("#35322C", "#4C4840", "#201E1B")                # the black crags of back, tail and shins
SHARD = ("#5E5547", "#7E7462", "#3C362E")
NAVY = ("#20232B", "#343945", "#13151A")
BRONZE = ("#725431", "#9F7843", "#433018")
STEEL = ("#504D47", "#726E65", "#32302B")
CLAWS = ("#4F4A44", "#77716A", "#2F2C28")
CORE, LIT, GLOW = "#2B2822", "#FFE23C", "#FFD21E"
ROD = [(0, "#FFF08A"), (0.24, "#FFD94A"), (0.5, "#EDA23C"), (0.76, "#C27C3A"), (1, "#9C6234")]
Q = 0.00192


class Side:
    """The sheet's side view as places: it looks toward small X."""
    q = Q

    def __call__(self, X, Y, x=0.0):
        return np.array([x * Q, (X - 690) * Q, (658 - Y) * Q])


class Head:
    """The same for the head, made larger about the nape."""
    q = Q * 1.2

    def __call__(self, X, Y, x=0.0):
        return S(600, 322) + np.array([x, X - 600, 322 - Y]) * self.q


S, H = Side(), Head()
TRUNK = Limb(S, [(706, 528, 44, 0, 44), (698, 490, 56, 0, 64), (684, 430, 76, 0, 80), (676, 370, 92, 0, 100), (672, 312, 86, 0, 104), (672, 275, 52, 0, 78)], n=2.4)
NECK = Limb(S, [(668, 306, 66, 0, 72), (630, 306, 56, 0, 58), (596, 318, 48, 0, 46)], ref=(0, 0, 1), n=2.4)
SKULL = Limb(H, [(600, 318, 36, 0, 38), (570, 317, 33, 0, 38), (544, 327, 25, 0, 35), (518, 334, 17, 0, 25), (502, 338, 10, 0, 15)], ref=(0, 0, 1), n=2.8)
TAIL = [(738, 492, 4, 41), (778, 526, 34, 37), (814, 550, 74, 33), (844, 542, 114, 29), (862, 502, 142, 25), (864, 454, 154, 21), (860, 426, 157, 16)]


def stone(b, name, pts, tones, bone, seed=0, merge=9.0, vary=0.08, mirror=False, **kw):
    cut(b, name, hull(np.array(pts), merge), tones, bone, seed=seed, vary=vary, mirror=mirror, **kw)


def plated(b, name, at, O, tones, bone, lift=0.012, inner=0.86, edge=None, fine=0.05, surface="shell", mirror=False):
    """A plate let down on a surface: a dark edge standing out of it and a lit face a step above."""
    O = np.array(O, float); c = O.mean(0)
    for nm, P, l, k, t in (("", O, lift, lift + 0.012, edge or tuple([tones[2]] * 3)), ("f", c + (O - c) * inner, lift + 0.006, 0.009, tones)):
        V, F = cutout(at, P, l, k, fine); b.add(name + nm, (V, F), None, bone, tint=tone(V, F, t), fuse=False, surface=surface, mirror=mirror)


def glowline(b, name, at, L, w, bone, lift=0.0035, n=10, straight=True):
    b.add(name, cutout(at, trace(L, w / 2) if straight else brush(L, w, n), lift, 0.006, 0.05), LIT, bone, fuse=False, glow=GLOW, surface="skin")


# ==== the body ================================================================================================================
def add_core(b):
    b.add("trunk", TRUNK.shape(28), STONE[0], "body"); alone = b.skin(0.009); b.add("neck", NECK.shape(24), "#3F382E", "head"); b.add("skull", SKULL.shape(24), "#3E3A34", "head")
    b.paint(lambda P: inside(-(P[:, 1] - 0.02 - 0.12 * (P[:, 2] - 0.4)), 0.012), CORE, on=["trunk"])
    for s, q in ((1, "R"), (-1, "L")):
        b.add(f"thigh{q}", ell(S(694, 522, 58 * s), (0.088, 0.112, 0.105), rot=(0, 10 * s, 0)), STONE[0], f"leg{q}")
        b.add(f"shin{q}", tube([S(682, 552, 76 * s), S(706, 592, 84 * s), S(702, 630, 86 * s)], [0.07, 0.062, 0.056]), CORE, f"leg{q}")
        b.add(f"arm{q}", tube([S(700, 352, 112 * s), S(706, 410, 142 * s), S(690, 462, 150 * s), S(664, 516, 146 * s)], [0.062, 0.056, 0.052, 0.048]), CORE, f"arm{q}")
    P = [S(X, Y, x) for X, Y, x, _ in TAIL]; b.add("tail", tube(P, [r * Q for *_, r in TAIL], seg=18), STONE[0], "tail")
    L = spline(P, n=60)
    def above(V):
        d = ((V[:, None] - L[None]) ** 2).sum(2); i = d.argmin(1); T = np.gradient(L, axis=0)[i]; T /= np.linalg.norm(T, axis=1, keepdims=True); o = V - L[i]; up = np.array([0, -0.25, 1.0]); u = up - T * (T @ up)[:, None]; u /= np.linalg.norm(u, axis=1, keepdims=True); r = np.interp(i, np.linspace(0, 59, len(TAIL)), [q[3] * Q for q in TAIL])
        return inside(-((o * u).sum(1) / r) - 0.12, 0.08)
    b.paint(above, CRAG[0], on=["tail"])
    return alone


def add_trunk(b, tree):
    at = side(tree, (0, 1.0, 0), swap=True)
    for s in (1, -1):
        m = lambda O: [(x * s, z) for x, z in O]
        plated(b, f"pec{s}", at, m([(0.012, 0.545), (0.05, 0.6), (0.12, 0.605), (0.178, 0.565), (0.17, 0.5), (0.125, 0.452), (0.06, 0.452), (0.018, 0.482)]), STONE, "body", 0.02, 0.88)
        plated(b, f"rib{s}", at, m([(0.098, 0.442), (0.15, 0.458), (0.152, 0.4), (0.118, 0.36), (0.092, 0.39)]), STONE, "body", 0.012, 0.86)
        for i, (z0, z1, w) in enumerate(((0.442, 0.392, 0.086), (0.384, 0.334, 0.08), (0.326, 0.28, 0.07))):
            plated(b, f"ab{s}{i}", at, m([(0.006, z0), (w, z0 - 0.004), (w * 0.94, z1 + 0.004), (0.006, z1)]), STONE, "body", 0.013, 0.88)
        plated(b, f"belt{s}", at, m([(0.0, 0.25), (0.0, 0.2), (0.058, 0.26), (0.108, 0.332), (0.104, 0.36), (0.05, 0.288)]), BRONZE, "body", 0.024, 0.8, surface="metal")
        # the light that runs in its breast
        glowline(b, f"vein{s}", at, m([(0.004, 0.466), (0.03, 0.5), (0.0725, 0.522), (0.128, 0.532)]), 0.0135, "body", 0.0285)
        glowline(b, f"veina{s}", at, m([(0.012, 0.474), (0.05, 0.445), (0.1, 0.436), (0.142, 0.444)]), [0.013, 0.012, 0.009, 0.002], "body", 0.0185, 12, False)
        glowline(b, f"veinb{s}", at, m([(0.172, 0.6), (0.142, 0.626), (0.134, 0.655), (0.136, 0.69)]), [0.002, 0.009, 0.009, 0.002], "body", 0.01, 12, False)
    glowline(b, "veinc", at, [(0.0, 0.5), (0.0, 0.448), (0.005, 0.41), (-0.003, 0.385)], 0.013, "body", 0.0205)


def scree(b, tree, rows, bone, tones=CRAG, seed=0, far=0.4, mid=(0, 0, 0.5)):
    """Boulders set over a back: (place outside it, half width, half height, how far each stands out)."""
    for i, (p, w, h, t) in enumerate(rows):
        q = tree.find_nearest(Vector(p)); n = np.array(q[1]); n = unit(*(n + unit(*(np.array(p) - np.array(q[0]) + 1e-6)) * 0.6))
        te.boulder(b, f"scree{seed}{i}", np.array(q[0]), n, (0, 0.2, 1.0), w, h, t, tones if i % 3 else ("#3E3A33", "#59544A", "#26231F"), bone, seed=seed * 40 + i, k=6)


def add_back(b, tree):
    R = []
    for j, (X, Y, xs, w) in enumerate(((640, 244, (0, 46, -46), 0.05), (672, 238, (0, 52, -52, 92, -92), 0.052), (716, 256, (0, 50, -50, 98, -98), 0.054), (756, 292, (0, 50, -50, 100, -100), 0.055), (778, 338, (0, 52, -52, 100, -100), 0.055), (780, 386, (0, 48, -48, 92, -92), 0.052), (768, 430, (0, 44, -44, 80, -80), 0.048), (756, 470, (0, 38, -38), 0.042))):
        for x in xs:
            R.append((S(X - abs(x) * 0.18, Y + abs(x) * 0.22, x), w * (1 - 0.1 * (abs(x) > 80)), w * 0.92, 0.032 + 0.008 * (x == 0)))
    scree(b, tree, R, "body", seed=1)
    R = [(S(X, Y, x), 0.044, 0.04, 0.026) for X, Y, x in ((606, 256, 0), (604, 270, 40), (604, 270, -40), (628, 284, 66), (628, 284, -66), (606, 312, 58), (606, 312, -58), (634, 322, 76), (634, 322, -76))]
    scree(b, tree, R, "head", seed=2)


# ==== the cage ================================================================================================================
def rod(b, name, p, q, w, bone="body", lo=0.0, hi=1.0, tip=1.6, turn=0.4, flat=0.78):
    """A crystal bar from p to q, w half its width: four long faces, chamfered edges, its end cut to a chisel; its light runs
    from lo to hi of the colours along it."""
    p, q = np.array(p, float), np.array(q, float); d = unit(*(q - p)); L = np.linalg.norm(q - p); x, y = axes(d); c, s = math.cos(turn), math.sin(turn); x, y = x * c + y * s, y * c - x * s; R = []
    for t, g in ((0.0, 1.0), (L - w * tip, 1.0)):
        R += [p + d * t + (x * a + y * e * flat) * w * g for a, e in ((1, 0.62), (0.7, 0.96), (-0.7, 0.96), (-1, 0.62), (-1, -0.62), (-0.7, -0.96), (0.7, -0.96), (1, -0.62))]
    if tip:
        R += [q + x * w * 0.55 + y * w * 0.12, q - d * w * 0.35 - x * w * 0.5 + y * w * 0.12, q + x * w * 0.5 - y * w * 0.12, q - d * w * 0.35 - x * w * 0.5 - y * w * 0.12]
    V, F = hull(np.array(R), 4.0); W, G, C = [], [], []                    # its long faces cut across, so that the light can run along them
    for f in F:
        P = V[f]; n = unit(*np.cross(P[1] - P[0], P[2] - P[0])); k = 6 if abs(n @ d) < 0.2 and len(f) == 4 else 1; sh = 0.84 + 0.22 * max(n @ unit(0.3, -0.5, 0.8), -0.4) + 0.08 * (len(P) == 4)
        if k > 1:
            i = max(range(4), key=lambda i: abs((P[(i + 1) % 4] - P[i]) @ d)); A, B, E, D = P[i], P[(i + 1) % 4], P[(i + 2) % 4], P[(i + 3) % 4]
            for j in range(k):
                a, z = j / k, (j + 1) / k; o = len(W); W += [A + (B - A) * a, A + (B - A) * z, D + (E - D) * z, D + (E - D) * a]; G.append([o, o + 1, o + 2, o + 3]); C += [sh] * 4
        else:
            o = len(W); W += list(P); G.append(list(range(o, o + len(f)))); C += [sh * 1.12] * len(f)
    W = np.array(W); t = np.clip((W - p) @ d / L, 0, 1); b.add(name, (W, G), None, bone, tint=np.clip(ramp(lo + (hi - lo) * t, ROD) * np.array(C)[:, None], 0, 1), fuse=False, glow=GLOW, surface="shell")
    return lambda t: p + (q - p) * t


def add_cage(b):
    E = {}
    for k, (X, Y, x, X1, Y1, x1, w) in dict(A=(664, 268, 36, 744, 103, 58, 15.5), B=(748, 296, 48, 834, 148, 98, 14.5), C=(772, 344, 60, 858, 240, 134, 13), D=(782, 384, 60, 852, 316, 134, 11), a=(686, 286, 72, 736, 196, 112, 11), c=(738, 316, 84, 792, 236, 142, 10.5),
                                            F=(672, 268, -30, 760, 128, -66, 15), G=(752, 298, -50, 842, 178, -112, 14), I=(774, 346, -62, 850, 262, -138, 12), J=(782, 386, -58, 842, 336, -128, 10), e=(690, 286, -74, 740, 200, -118, 11), g=(738, 318, -84, 788, 244, -140, 10)).items():
        E[k] = rod(b, f"rod{k}", S(X, Y, x), S(X1, Y1, x1), w * Q, turn=0.35 if x > 0 else -0.35)
    for i, (p, q, s, t) in enumerate((("A", "B", 0.74, 0.62), ("B", "C", 0.56, 0.7), ("C", "D", 0.62, 0.72), ("F", "G", 0.76, 0.6), ("G", "I", 0.56, 0.7), ("I", "J", 0.62, 0.72), ("A", "F", 0.88, 0.84), ("B", "G", 0.82, 0.84), ("a", "A", 0.7, 0.42), ("c", "B", 0.66, 0.4))):
        rod(b, f"bar{i}", E[p](s), E[q](t), (7.2 if i < 8 else 6) * Q, lo=0.62, hi=0.72, tip=0, turn=0.2, flat=0.9)
    # three sparks that leap between the rods
    rs = np.random.RandomState(4)
    for i, (p, q, s, t) in enumerate((("A", "B", 0.5, 0.34), ("B", "C", 0.88, 0.94), ("F", "A", 0.6, 0.98))):
        u, v = E[p](s), E[q](t); n = 7; P = [u + (v - u) * k / (n - 1) + (rs.uniform(-1, 1, 3) * 0.018 if 0 < k < n - 1 else 0) for k in range(n)]
        b.add(f"spark{i}", outward(tube(P, [0.0034] * n, seg=5, per=1)), "#FFF3A0", "body", fuse=False, glow=GLOW)


# ==== the head ================================================================================================================
EYE_AT, EYE_N = (31.5, 531, 329), unit(0.62, -0.78, 0.06)


def add_head(b, tree):
    h = lambda L, s=1: [H(X, Y, w * s) for X, Y, w in L]
    # the bronze crown plate: a broad plate over the brow, a wing down over each eye, horns at its back corners
    stone(b, "crown", [H(X, Y, w * s) for X, Y, w in ((508, 306, 16), (522, 294, 22), (556, 277, 22), (582, 276, 16), (584, 288, 24), (552, 296, 28), (512, 314, 20)) for s in (1, -1)], BRONZE, "head", 3, surface="metal")
    for s in (1, -1):
        stone(b, f"brow{s}", h([(505, 318, 22), (512, 306, 20), (540, 290, 26), (574, 280, 30), (586, 286, 42), (580, 300, 46), (550, 309, 42), (518, 319, 33), (506, 320, 27), (540, 300, 16)], s), BRONZE, "head", 4, surface="metal")
        stone(b, f"horn{s}", h([(566, 284, 28), (566, 292, 44), (582, 292, 42), (584, 282, 28), (606, 262, 40)], s), BRONZE, "head", 5, surface="metal"); stone(b, f"hornb{s}", h([(548, 286, 16), (556, 290, 28), (570, 288, 26), (578, 264, 24)], s), BRONZE, "head", 6, surface="metal")
        # the stone of cheek and snout
        stone(b, f"cheek{s}", h([(552, 342, 37), (564, 332, 42), (586, 318, 46), (598, 330, 46), (592, 350, 44), (560, 356, 42), (548, 351, 37), (572, 340, 30)], s), STEEL, "head", 7)
        stone(b, f"snout{s}", h([(490, 324, 3), (490, 326, 18), (510, 319, 20), (512, 332, 27), (512, 350, 30), (494, 354, 26), (486, 346, 20), (485, 338, 3), (512, 316, 3), (500, 354, 3)], s), ("#4A463E", "#66614F", "#2E2B26"), "head", 8)
        b.add(f"nostril{s}", hull(h([(484, 334, 8), (485, 328, 14), (489, 331, 22), (485, 338, 18), (496, 334, 12)], s)), "#14120F", "head", fuse=False, surface="skin")
    stone(b, "ridge", [H(X, Y, w * s) for X, Y, w in ((484, 340, 5), (486, 324, 7), (512, 313, 9), (530, 308, 8), (490, 352, 6), (516, 330, 9)) for s in (1, -1)], ("#524D44", "#6E6857", "#2E2B26"), "head", 17)
    J = "jaw"
    # the furnace: a bed of light between the jaws
    V, F = hull([H(X, Y, w * s) for X, Y, w in ((497, 358, 31), (590, 336, 33), (592, 372, 33), (504, 384, 30)) for s in (1, -1)]); b.add("furnace", (V, F), None, J, tint=ramp((V[:, 1] - H(497, 0)[1]) / 0.2, [(0, "#FFF08A"), (0.5, "#FFD638"), (1, "#F5A623")]), fuse=False, glow=GLOW, surface="skin")
    # the bucket: a wall to each side, one across the front, a floor under both
    for s in (1, -1):
        stone(b, f"wall{s}", h([(588, 352, 41), (606, 350, 46), (604, 380, 44), (560, 398, 44), (508, 416, 40), (500, 370, 40), (540, 366, 44), (560, 372, 46), (588, 352, 34), (604, 380, 34), (508, 416, 32), (500, 370, 34)], s), ("#564833", "#7A684A", "#362C1D"), J, 9, surface="metal")
        stone(b, f"hinge{s}", h([(570, 342, 45), (576, 326, 44), (598, 322, 44), (612, 334, 44), (612, 356, 45), (596, 368, 48), (572, 362, 50), (578, 340, 54), (598, 338, 52), (600, 356, 53), (580, 360, 55), (590, 344, 34)], s), STEEL, J, 10, surface="metal")
        c = H(592, 346, 50 * s); V, F = lathe(c, (s, 0, 0), [(0, -0.01), (0.021, -0.01), (0.021, 0.014), (0.016, 0.018), (0.0115, 0.018), (0.0115, 0.013), (0, 0.013)], seg=12); b.add(f"hub{s}", (V, F), None, J, tint=tone(V, F, STEEL), fuse=False, surface="metal")
        V, F = lathe(c, (s, 0, 0), [(0, 0.012), (0.0105, 0.012), (0.0105, 0.0155), (0, 0.0155)], seg=10); b.add(f"pin{s}", (V, F), BRONZE[0], J, fuse=False, surface="metal")
        # its teeth: plates that stand up out of the wall
        stone(b, f"tusk{s}", h([(500, 402, 45), (516, 398, 47), (520, 366, 50), (510, 342, 48), (500, 342, 46), (494, 366, 45), (500, 402, 36), (518, 366, 38), (506, 341, 38), (506, 372, 53)], s), STEEL, J, 11, surface="metal"); stone(b, f"toothb{s}", h([(534, 384, 50), (548, 380, 51), (554, 360, 53), (546, 344, 51), (538, 345, 50), (532, 362, 50), (540, 384, 42), (542, 343, 42), (543, 364, 56)], s), STEEL, J, 12, surface="metal")
        stone(b, f"front{s}", h([(482, 378, 26), (484, 352, 30), (490, 346, 36), (496, 354, 44), (494, 384, 43), (488, 400, 36), (496, 350, 26), (496, 396, 26)], s), STEEL, J, 13, surface="metal")
        b.add(f"lamp{s}", hull(h([(560, 392, 47), (567, 390, 47), (569, 374, 51), (562, 375, 51), (560, 392, 40), (569, 374, 40)], s)), LIT, J, fuse=False, glow=GLOW, surface="skin")
    stone(b, "lip", [H(X, Y, w * s) for X, Y, w in ((484, 370, 34), (490, 364, 38), (506, 414, 38), (494, 412, 33), (506, 366, 36), (512, 416, 36)) for s in (1, -1)], ("#564833", "#7A684A", "#362C1D"), J, 14, surface="metal")
    stone(b, "floor", [H(X, Y, w * s) for X, Y, w in ((500, 416, 36), (600, 380, 40), (600, 366, 38), (506, 396, 34)) for s in (1, -1)], ("#4F4430", "#66583D", "#332B1D"), J, 15, surface="metal")
    stone(b, "chisel", [H(X, Y, w * s) for X, Y, w in ((481, 362, 9), (480, 376, 11), (484, 396, 7), (490, 358, 9), (494, 398, 7)) for s in (1, -1)], STEEL, J, 16, surface="metal")
    b.add("lampf", hull([H(X, Y, w) for X, Y in ((487.5, 402), (489.5, 408)) for w in (-10, 11)] + [H(496, 405, w) for w in (-10, 11)]), LIT, J, fuse=False, glow=GLOW, surface="skin")


# ==== the limbs ===============================================================================================================
def claw(b, name, p, d, L, r, bone, hook=(0, 0, -1)):
    """A hooked claw with a ridge down it, its root a facet broader than the toe it leaves."""
    p, d, k = np.array(p, float), unit(*d), np.array(hook, float); P = [p - d * L * 0.15, p + d * L * 0.35 + k * L * 0.04, p + d * L * 0.72 + k * L * 0.2, p + d * L * 0.92 + k * L * 0.5]
    te.crag(b, name, P, [r * 0.9, r, r * 0.62, r * 0.05], CLAWS, bone, seg=6, flat=0.9, rough=0.02, seed=len(name))


def add_arms(b):
    for s, q in ((1, "R"), (-1, "L")):
        A = f"arm{q}"; o = 0 if s > 0 else 30; sh = lambda nm, X, Y, x, X1, Y1, x1, w, sd, tones=SHARD, flat=0.6: kl.shard(b, nm + q, S(X, Y, x * s), unit(*(S(X1, Y1, x1 * s) - S(X, Y, x * s))), float(np.linalg.norm(S(X1, Y1, x1 * s) - S(X, Y, x * s))), w, tones, A, sd + o, flat=flat, up=(-0.9 * s, 0.3, 0.2))
        # the shoulder: a black boulder in a bronze collar, splinters standing out of it
        c = S(700, 328, 126 * s); kl.rock(b, "shoulder" + q, c, (0.112, 0.118, 0.112), NAVY, A, 3 + o, n=30, rough=0.07)
        for i, (X, Y, x, X1, Y1, x1, w) in enumerate(((686, 306, 140, 676, 246, 160, 0.052), (718, 302, 142, 726, 252, 166, 0.044), (668, 334, 156, 656, 296, 194, 0.044), (704, 334, 170, 704, 304, 212, 0.042), (736, 330, 150, 758, 296, 178, 0.038), (686, 358, 166, 680, 338, 200, 0.032))):
            sh(f"spl{i}", X, Y, x, X1, Y1, x1, w, 5 + i)
        n = unit(1.0 * s, -0.42, 0.42); x, y = axes(n); cc = S(698, 334, 130 * s); r = 0.122; P = [cc + (x * math.cos(t) + y * math.sin(t)) * r - n * 0.012 for t in np.linspace(0, 2 * math.pi, 10, endpoint=False)]
        V, F = loop(P, 0.0175, seg=6, per=1); b.add("collar" + q, (V, F), None, A, tint=tone(V, F, BRONZE), fuse=False, surface="metal")
        # the upper arm and the elbow's hub
        stone(b, "upper" + q, [S(X, Y, w * s) for X, Y, w in ((670, 374, 112), (732, 374, 112), (668, 376, 160), (730, 376, 164), (674, 424, 120), (728, 420, 122), (672, 424, 168), (726, 420, 172), (664, 396, 142), (738, 396, 144), (700, 398, 180))], STONE, A, 8 + o, 12)
        V, F = lathe(S(712, 426, 166 * s), (s, 0.1, 0), [(0, -0.02), (0.033, -0.02), (0.033, 0.012), (0.026, 0.02), (0.016, 0.02), (0.016, 0.014), (0, 0.014)], seg=14); b.add("elbow" + q, (V, F), None, A, tint=tone(V, F, BRONZE), fuse=False, surface="metal")
        # the forearm: black between a bronze cuff and a bronze band
        stone(b, "fore" + q, [S(X, Y, w * s) for X, Y, w in ((668, 424, 122), (722, 432, 122), (664, 426, 174), (720, 434, 178), (640, 508, 120), (694, 516, 122), (638, 508, 172), (692, 516, 176), (646, 466, 116), (650, 464, 184), (712, 474, 184), (712, 474, 116))], NAVY, A, 9 + o, 12)
        for nm, a, e, w0, w1 in (("cuff", 0.1, 0.44, 46, 47), ("band", 0.8, 0.98, 42, 40)):
            m0, m1 = S(694, 430, 148 * s), S(666, 512, 147 * s); d = m1 - m0; f = unit(*d); u = unit(0, -1, 0) - f * (f @ unit(0, -1, 0)); u = unit(*u); v = np.cross(f, u); T = []
            for t, w in ((a, w0), (e, w1)):
                T += [m0 + d * t + (u * math.cos(g) + v * math.sin(g)) * w * Q * 1.03 for g in np.linspace(0, 2 * math.pi, 8, endpoint=False) + 0.39]
            stone(b, nm + q, T, BRONZE, A, 10 + o, 5, surface="metal")
        # the great splinters that sweep up and back from the wrist: many on the near arm, few on the other
        L = ((676, 520, 180, 752, 372, 216, 0.062), (656, 508, 184, 706, 420, 220, 0.052), (690, 512, 176, 776, 432, 206, 0.055), (694, 528, 170, 756, 482, 200, 0.036), (668, 490, 190, 736, 396, 236, 0.034)) if s > 0 else ((682, 510, 178, 738, 430, 206, 0.038), (664, 500, 184, 702, 440, 214, 0.032), (690, 522, 170, 746, 476, 196, 0.03))
        for i, (X, Y, x, X1, Y1, x1, w) in enumerate(L):
            sh(f"great{i}", X, Y, x, X1, Y1, x1, w, 15 + i, flat=0.42)
        if s > 0:
            P = [S(664, 516, 206), S(676, 498, 212), S(684, 486, 213), S(698, 474, 214)]; b.add("slash", outward(tube(P, [0.002, 0.0075, 0.007, 0.0015], seg=6, per=3)), LIT, A, fuse=False, glow=GLOW)
        # the hand: a slab of stone, four fingers of two joints, a hooked claw to each, bronze let into the knuckles
        stone(b, "hand" + q, [S(X, Y, w * s) for X, Y, w in ((634, 514, 124), (690, 518, 126), (632, 516, 172), (688, 520, 176), (624, 552, 116), (690, 556, 118), (622, 552, 178), (688, 556, 182), (656, 534, 192), (656, 536, 108), (612, 538, 150))], SHARD, A, 11 + o, 12)
        for i, (X, x, dx, dy) in enumerate(((630, 124, -0.2, -0.3), (640, 154, 0.05, -0.22), (658, 176, 0.25, -0.05), (680, 178, 0.35, 0.12))):
            p = S(X, 556, x * s); d = unit(dx * s, dy, -1); stone(b, f"finger{q}{i}", [p + np.array(v) * 0.027 for v in ((1, 1, 0.8), (-1, 1, 0.8), (1, -1, 0.8), (-1, -1, 0.8))] + [p + d * 0.052 + np.array(v) * 0.021 for v in ((1, 1, 0), (-1, 1, 0), (1, -1, 0), (-1, -1, 0))], STONE, A, 12 + i + o, 12)
            claw(b, f"claw{q}{i}", p + d * 0.048, d, 0.088, 0.0215, A, hook=(-0.2 * s, -0.5 if i < 3 else -0.2, -0.2))
            k = p + np.array([0.02 * s, -0.024, 0.006]) if i < 2 else p + np.array([0.03 * s, -0.012, 0.008]); e = unit(0.5 * s, -0.85, 0.1) if i < 2 else unit(s, -0.3, 0.1); u, v = unit(*np.cross((0, 0, 1), e)), np.array([0, 0, 1.0])
            stone(b, f"inlay{q}{i}", [k + v * 0.026, k - v * 0.026, k + u * 0.017, k - u * 0.017, k + e * 0.012, k - e * 0.01], BRONZE, A, 13 + i, 3, surface="metal")
        t = S(628, 532, 116 * s); claw(b, f"thumb{q}", t, unit(-0.35 * s, -0.6, -0.8), 0.08, 0.021, A, hook=(0.1 * s, 0.0, -0.6))


def add_legs(b):
    for s, q in ((1, "R"), (-1, "L")):
        G = f"leg{q}"; o = 0 if s > 0 else 30; at = lambda L: [S(X, Y, w * s) for X, Y, w in L]
        stone(b, "hip" + q, at([(662, 486, 74), (716, 484, 80), (650, 520, 70), (726, 522, 108), (656, 552, 78), (712, 556, 104), (650, 494, 104), (718, 494, 116), (646, 524, 116), (720, 536, 122), (672, 512, 130), (668, 548, 116)]), STONE, G, 21 + o, 12)
        kl.rock(b, "ham" + q, S(722, 516, 74 * s), (0.092, 0.075, 0.098), STONE, G, 29 + o, n=26, rough=0.07)
        stone(b, "greave" + q, at([(646, 486, 52), (642, 518, 46), (650, 552, 54), (636, 500, 74), (632, 534, 74), (648, 490, 104), (638, 524, 110), (646, 552, 104), (664, 500, 74), (664, 540, 74)]), BRONZE, G, 22 + o, 9, surface="metal")
        stone(b, "side" + q, at([(684, 498, 118), (712, 512, 118), (704, 548, 116), (676, 552, 116), (692, 522, 140), (690, 540, 136)]), BRONZE, G, 23 + o, 9, surface="metal")
        stone(b, "knee" + q, at([(644, 548, 62), (642, 550, 108), (640, 588, 66), (640, 588, 104), (626, 556, 74), (624, 558, 98), (628, 582, 86), (664, 552, 62), (664, 552, 110), (664, 588, 64), (664, 588, 108)]), NAVY, G, 24 + o, 9)
        kl.rock(b, "shinrock" + q, S(702, 584, 90 * s), (0.092, 0.092, 0.078), CRAG, G, 25 + o, n=26, rough=0.08)
        T = [S(698 + 46 * math.cos(t) * k, Y, (90 + 44 * math.sin(t) * k) * s) for Y, k in ((612, 1.0), (636, 1.1)) for t in np.linspace(0, 2 * math.pi, 9, endpoint=False)]; stone(b, "anklet" + q, T, BRONZE, G, 26 + o, 5, surface="metal")
        for i, t in enumerate((2.6, 1.4, 4.0)):
            p = S(698 + 50 * math.cos(t), 625, (90 + 48 * math.sin(t)) * s); b.add(f"bolt{q}{i}", ell(p, (0.0085, 0.0085, 0.0085), sub=1), BRONZE[1], G, fuse=False, surface="metal")
        stone(b, "foot" + q, at([(742, 632, 66), (742, 632, 114), (748, 657.5, 62), (748, 657.5, 118), (660, 630, 58), (658, 630, 122), (640, 657.5, 48), (638, 657.5, 132), (632, 646, 66), (630, 646, 116)]), SHARD, G, 27 + o, 9)
        for i, (x, dx) in enumerate(((58, -0.18), (90, 0.05), (122, 0.28))):
            p = S(636, 645, x * s); d = unit(dx * s, -1, -0.06); u = unit(*np.cross(d, (0, 0, 1))); stone(b, f"toe{q}{i}", [p + d * k + u * a * w + np.array([0, 0, z]) for k, w, z in ((-0.03, 0.03, 0.026), (0.034, 0.024, 0.014), (-0.03, 0.032, -0.0235), (0.038, 0.027, -0.0235)) for a in (1, -1)], STONE, G, 28 + i + o, 9)
            claw(b, f"talon{q}{i}", p + d * 0.032 + (0, 0, -0.001), d, 0.078, 0.0195, G, hook=(0, 0, -0.42))


def add_tail(b):
    P = [S(X, Y, x) for X, Y, x, _ in TAIL]; L = spline(P, n=61); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); r = np.interp(np.arange(61), np.linspace(0, 60, len(TAIL)), [q[3] * Q for q in TAIL])
    def at(i, a, k=1.0):
        up = np.array([0, -0.25, 1.0]); u = unit(*(up - T[i] * (T[i] @ up))); v = np.cross(T[i], u); a = math.radians(a); o = u * math.cos(a) + v * math.sin(a); return L[i] + o * r[i] * k, o
    for j, i in enumerate(range(5, 52, 7)):                                  # plates of black stone lapped down its back
        for a in (-52, 0, 52):
            p, o = at(i, a, 0.94); te.boulder(b, f"tailp{j}{a}", p, o, T[i], r[i] * 0.5, 0.036, r[i] * (0.42 if a else 0.5), CRAG, "tail", seed=j * 3 + a + 60, k=6)
        p, o = at(i + 2, 0, 1.2); kl.shard(b, f"tails{j}", p, unit(*(o + T[i] * 0.5)), 0.052, 0.019, SHARD, "tail", j, flat=0.8)
        for a in (96, -96):
            p, o = at(i + 1, a, 0.98); kl.shard(b, f"tailb{j}{a}", p, unit(*(o + T[i] * 0.6)), 0.044, 0.017, SHARD, "tail", j + 9, flat=0.8)
    for j, i in enumerate((8, 18, 28, 38)):                                   # the light in the joints of its underside
        A = [at(i, a, 1.012)[0] for a in np.linspace(104, 256, 13)]; b.add(f"seam{j}", outward(tube(A, 0.0068 * np.interp(np.linspace(0, 1, 13), [0, 0.12, 0.5, 0.88, 1], [1.5, 1, 0.75, 1, 1.5]), seg=6, per=1)), LIT, "tail", fuse=False, glow=GLOW)
    for j, (i, a, R) in enumerate(((57, 170, 0.0135), (52, 168, 0.0125), (47, 166, 0.0095), (56, 60, 0.0125), (51, 62, 0.0115), (46, 64, 0.009))):   # and its lamps
        p, o = at(i, a, 0.97); V, F = lathe(p, o, [(0, -0.006), (R, -0.006), (R * 0.9, 0.006), (0, 0.009)], seg=12); b.add(f"taillamp{j}", (V, F), LIT, "tail", fuse=False, glow=GLOW)
    for j, (i, a, l) in enumerate(((56, 20, 0.07), (56, 110, 0.085), (56, -60, 0.085), (50, 120, 0.075), (50, -100, 0.08), (58, -150, 0.075), (60, 40, 0.06), (44, 118, 0.06), (44, -110, 0.06))):
        p, o = at(i, a, 0.8); kl.shard(b, f"crown{j}", p, unit(*(o + T[min(i, 60)] * 0.55)), l, 0.023, SHARD, "tail", j + 30, flat=0.75)


def thornframe(src, out):
    k = Kit(src, coat="shell"); b = Bird(k)
    alone = add_core(b); tree = b.skin(0.009)
    add_trunk(b, alone); add_back(b, tree); add_cage(b); add_head(b, tree); add_arms(b); add_legs(b); add_tail(b)
    b.build(voxel=0.0105, smooth=4, band=0.006, wband=0.05)
    from mathutils.bvhtree import BVHTree
    P, F, _ = k.surfaces[k.name]; skin = BVHTree.FromPolygons(P.tolist(), F)
    look = lambda u, v: ramp(np.hypot(u * 0.8 - 0.1, v), [(0, "#FFFFE0"), (0.45, "#FFF27A"), (0.85, "#FFD92E"), (1, "#EDB51C")])
    x, X, Y = EYE_AT; almond = [(-1.0, -0.4), (-0.4, 0.3), (0.2, 0.66), (0.8, 0.9), (1.0, 0.5), (0.8, -0.3), (0.2, -0.72), (-0.5, -0.76)]
    ex.eyes_of(b, skin, H(X, Y, x), EYE_N, (0.036, 0.0245), almond, [(None, look, (1.0, 0.85, 0.2))], "#16130F", brow=(0.2, 0.5), line=0.3, rim=1.28, shut="#D9A92A", base=0.002)
    # the jaw's bone stands far behind its hinge and the arms are heavy: each goes with its neighbour by a share
    for o in k.arm.children:
        if o.type != "MESH":
            continue
        ease(o, {"arm": 0.5, "tail": 0.75})
        g, h = o.vertex_groups["jaw"], o.vertex_groups["head"]
        for v in o.data.vertices:
            for q in list(v.groups):
                if q.group == g.index:
                    t = 0.26 * smoothstep(H(600, 0)[1], H(490, 0)[1], np.array([v.co.y]))[0]; w = q.weight; g.add([v.index], w * t, "REPLACE"); h.add([v.index], w * (1 - t), "REPLACE")
    k.export(out)


if __name__ == "__main__":
    thornframe(*args())
