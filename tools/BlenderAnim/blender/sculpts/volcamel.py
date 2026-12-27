# Volcamel (No. 2323 of our own) sculpted again from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/volcamel.py -- <the export's Volcamel.glb> <out.glb>
# From its drawing and its three views: a great dark red camel with three volcanoes on its back, the middle one, its own,
# the tallest. The neck dips behind the head and hangs before the breast in a shaggy bib; the head is a camel's, a long nose
# over a split upper lip and a hanging lower one, heavy brows of stone over a small burning eye; stone has broken out on the
# shoulders, cheeks, knees and shins, and each foot stands on three broad nails.
# Laid out in the pixels of the side view (S: along, down, and metres aside); the head in the drawing's own (h: aside, ahead,
# up), turned a little to its right, so that both cameras see its long face.
# Joints: body (0, 0, 0.264), head (0, -0.194, 0.264), leg (0.115, -0.119, 0.132), hind (0.115, 0.14, 0.132).
# volcamelf.py builds the female through volcamel(..., humps=): her two lesser cones are the larger.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, spline, outward, tri, sibling, args

g = sibling("glacirune"); Bird, ramp = g.Bird, g.ramp
lick = sibling("kirinine").lick
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes

RED, LIT, SHADE, DEEP = "#7C2D27", "#974231", "#571E20", "#3B1319"
SKIN, MUZZLE, PALE, LIP = "#65473C", "#7B5C4E", "#947565", "#4A2F28"
ROCK, ROCKLT, ROCKDK, PIT = "#40362F", "#5C4E45", "#2D2521", "#1C1614"
LAVA, HOT, RUN = "#F25A0C", "#FFA428", "#FC7A12"
ASH, ASHDK, NAIL, INK = "#4E4C4A", "#343231", "#574A42", "#170D0C"

Q = 0.00125


def S(X, Y, x=0.0):
    return np.array([x, (X - 318) * Q, (515 - Y) * Q])


# ==== the head's own places ==============================================================================================================
YAW, HS = math.radians(-17), 0.00114
HC = S(6, 86)
FWD, SIDE = np.array([math.sin(YAW), -math.cos(YAW), 0]), np.array([math.cos(YAW), math.sin(YAW), 0])


def h(x, y, z):
    return HC + (SIDE * x + FWD * y + np.array([0, 0, z])) * HS


def hs(shape):
    V, F = shape; V = np.asarray(V, float)
    return HC + (np.outer(V[:, 0], SIDE) + np.outer(V[:, 1], FWD) + np.outer(V[:, 2], (0, 0, 1))) * HS, F


def inhead(P):
    q = (P - HC) / HS; return q @ SIDE, q @ FWD, q[:, 2]


def cast(tree, o, d):
    q = tree.ray_cast(Vector(o), Vector(unit(*d)))
    return (np.array(q[0]), np.array(q[1])) if q[0] is not None else (None, None)


# ==== the beast ============================================================================================================================
LEGS = (("fore", "R", "leg", (0.118, 0), 0.0), ("fore", "L", "leg", (0.118, 0), -30.0), ("hind", "R", "hind", (0.115, 0), 6.0), ("hind", "L", "hind", (0.115, 0), -22.0))


def add_body(b):
    A = lambda n, s, bone="body", c=RED, **kw: b.add(n, s, c, bone, **kw)
    A("chest", ell(S(200, 250), (0.144, 0.118, 0.134))); A("barrel", ell(S(312, 262), (0.156, 0.196, 0.146))); A("rump", ell(S(406, 268), (0.149, 0.1, 0.134)))
    A("back", tube([S(190, 200), S(290, 188), S(392, 214)], [0.062, 0.066, 0.045], seg=20))
    V, F = tube([S(168, 236), S(112, 236), S(66, 204), S(42, 158), S(28, 104)], [0.112, 0.1, 0.075, 0.0595, 0.053], seg=28, per=8); A("neck", (V * (0.93, 1, 1), F), "head")
    A("bib", tube([S(74, 214), S(80, 262), S(112, 304), S(150, 316)], [0.07, 0.092, 0.094, 0.08], seg=24))
    for nm, sd, bone, (x, _), step in LEGS:
        s = 1 if sd == "R" else -1; P = lambda X, Y, w=x: S(X + step, Y, w * s)
        if nm == "fore":
            A(f"up{nm}{sd}", tube([S(222, 232, 0.098 * s), P(214, 310, 0.112), P(207, 372, 0.118)], [0.08, 0.07, 0.057], seg=22), "body")
            A(f"low{nm}{sd}", tube([P(206, 380), P(207, 440), P(204, 486)], [0.047, 0.0415, 0.045], seg=20), bone + sd, SKIN, surface="skin"); f = P(196, 497)
        else:
            A(f"up{nm}{sd}", tube([S(412, 276, 0.086 * s), P(424, 330, 0.104), P(440, 378, 0.114)], [0.084, 0.067, 0.051], seg=22), "body")
            A(f"low{nm}{sd}", tube([P(448, 378), P(464, 406), P(460, 452), P(452, 488)], [0.047, 0.041, 0.037, 0.043], seg=20), bone + sd, SKIN, surface="skin"); f = P(442, 497)
        A(f"foot{nm}{sd}", ell((f[0], f[1] - 0.004, 0.029), (0.061, 0.063, 0.03)), bone + sd, SKIN, surface="skin")
        for i, (a, r) in enumerate(((-37, 0.0255), (0, 0.0275), (37, 0.0255))):                    # three toes, each on a broad nail
            q = math.radians(a + 9 * s); d = np.array([math.sin(q), -math.cos(q), 0]); o = np.array([f[0], f[1] - 0.006, 0]) + d * 0.05
            A(f"toe{nm}{sd}{i}", ell(o + (0, 0, 0.0285), (r, r * 1.12, 0.0265), rot=(0, 0, math.degrees(q)), sub=3), bone + sd, SKIN, surface="skin")
            V, F = tube([o + d * 0.004 + (0, 0, 0.031), o + d * 0.021 + (0, 0, 0.0265), o + d * 0.036 + (0, 0, 0.012)], [r * 0.93, r * 0.86, r * 0.42], seg=16, per=5); V[:, 2] = np.maximum(V[:, 2], 0.0006)
            b.add(f"nail{nm}{sd}{i}", outward((V, F)), None, bone + sd, tint=ramp((V - o) @ d + 0.4 * V[:, 2], [(0.012, ROCKLT), (0.03, NAIL), (0.044, ROCKDK)]), fuse=False, surface="shell")
    # the coat: lit along the back, dark under the belly and over the whole front of the bib
    ragged = lambda P: 0.02 * tri(P[:, 1] / 0.042) + 0.009 * tri(P[:, 1] / 0.017 + 0.3)                    # the shade's edge falls in points, as the coat does
    b.paint(lambda P: 0.8 * inside(P[:, 2] - 0.232 - ragged(P) - 0.05 * np.cos(9 * (P[:, 1] - 0.02)), 0.01), SHADE, on=["chest", "barrel", "rump", "bib", "up", "fur"])
    b.paint(lambda P: 0.7 * inside(P[:, 2] - 0.166 - ragged(P), 0.01), DEEP, on=["barrel", "chest"])
    def bib(P):
        f = smoothstep(-0.12, -0.2, P[:, 1] + 0.5 * np.maximum(np.abs(P[:, 0]) - 0.06, 0)); return f * smoothstep(0.42, 0.25, P[:, 2] + 0.03 * tri(P[:, 0] / 0.05))
    b.paint(lambda P: 0.85 * bib(P), DEEP, on=["bib", "neck", "chest", "fur"])
    b.paint(lambda P: 0.6 * inside(0.352 + ragged(P) - P[:, 2], 0.01) * smoothstep(-0.2, -0.05, P[:, 1]), LIT, on=["chest", "barrel", "rump", "back"])
    b.paint(lambda P: 0.7 * smoothstep(0.07, 0.0, P[:, 2]), LIP, on=["foot", "toe"])


def add_head(b):
    H = lambda n, s, c=SKIN, **kw: b.add(n, hs(s), c, "head", **{"surface": "skin", **kw})
    b.add("skull", hs(ell((0, -26, 20), (47, 50, 45))), RED, "head"); b.add("hair", hs(ell((0, -14, 38), (38, 46, 30))), RED, "head")
    H("face", ell((0, 4, 8), (43, 42, 37)))
    H("bridge", tube([(0, 0, 25), (0, 46, 19), (0, 78, 6)], [32, 27, 20], seg=22)); H("nose", ell((0, 82, 0), (25, 17, 15)))
    for s in (1, -1):
        H(f"cheek{s}", ell((21 * s, 14, -12), (23, 40, 27))); H(f"lobe{s}", ell((15 * s, 70, -32), (22, 34, 21), rot=(-9, 0, 9 * s))); H(f"ridge{s}", ell((29 * s, 8, 25), (15, 25, 9), rot=(-14, 0, -14 * s)))
    H("jaw", tube([(0, -8, -24), (0, 30, -42), (0, 58, -54)], [36, 27, 21], seg=20)); H("chin", ell((0, 68, -64), (27, 32, 14), rot=(-8, 0, 0)))
    def bare(P):                                                              # the bare hide ends in a ragged line behind the eye
        x, y, z = inhead(P); f = np.interp(z, [-64, -52, -30, -18, 8, 32, 46], [36, 28, 6, -14, -34, -26, -4]) + 4.5 * tri(z / 17)
        return inside(f - y, 2.0) * inside(z - 45 - 3 * tri(x / 16), 2.0)
    b.paint(lambda P: 1 - bare(P), RED, on=["skull", "hair", "face", "bridge", "cheek", "jaw", "neck", "ridge"])
    b.paint(bare, SKIN, on=["skull", "hair", "face", "bridge", "cheek", "jaw", "neck", "ridge"])
    def lit(P):
        x, y, z = inhead(P); return 0.8 * bare(P) * np.maximum(smoothstep(10, 34, y) * smoothstep(-2, 22, z), 0.8 * smoothstep(34, 54, y) * inside(-52 - z, 3) * smoothstep(-46, -26, z))
    b.paint(lit, MUZZLE, on=["bridge", "nose", "lobe", "face", "cheek"])
    b.paint(lambda P: 0.7 * smoothstep(12, 28, inhead(P)[2]) * smoothstep(26, 50, inhead(P)[1]), PALE, on=["bridge", "nose"])
    b.paint(lambda P: bare(P) * smoothstep(-64, -78, inhead(P)[2]), LIP, on=["chin", "jaw"])
    def socket(P):                                                            # a dark hollow round the eye, a fold under it
        x, y, z = inhead(P); return 0.85 * inside(np.hypot((y + 1) / 24, (z - 9) / 15) - 1, 0.25) * (np.abs(x) > 24)
    b.paint(socket, LIP, on=["face", "bridge", "cheek", "skull"])


def add_face(b, tree):
    ink = dict(fuse=False, surface="skin")
    def on(x, y, z, d, lift=0.0):                                              # a place on the built head, seen along d (aside, ahead, up)
        D = SIDE * d[0] + FWD * d[1] + np.array([0, 0, d[2]]); D = unit(*D); p, n = cast(tree, h(x, y, z) + D * 0.2, -D); return p + n * lift
    for s in (1, -1):                                                          # the mouth, long and level, its corner turned down; the cleft of the lip; the nostrils
        M = [on(0, 60, -50, (0, 1, 0)), on(16 * s, 60, -54, (0.4 * s, 1, 0)), on(32 * s, 54, -55, (1.0 * s, 0.5, 0)), on(34 * s, 38, -51, (s, 0.2, 0)), on(36 * s, 24, -46, (s, 0.1, 0)), on(36 * s, 14, -48, (s, 0.1, 0))]
        b.add(f"mouth{s}", outward(tube(M, np.array([3.2, 3.6, 3.6, 3.2, 2.6, 0.8]) * HS, seg=8, per=6)), INK, "head", **ink)
        N = [on(10.5 * s, 78, -9, (0.4 * s, 1, 0.0)), on(15 * s, 78, -5, (0.6 * s, 1, 0.0)), on(18 * s, 76, 1, (0.8 * s, 0.9, 0.0))]
        b.add(f"nostril{s}", outward(tube(N, np.array([2.6, 5.4, 2.4]) * HS, seg=10, per=6)), INK, "head", **ink)
        E = [on(33 * s, 24, 2, (s, 0.5, 0)), on(38 * s, 10, -7, (s, 0.3, 0)), on(40 * s, -6, -7, (s, 0.15, 0)), on(40 * s, -18, 2, (s, 0.1, 0))]
        b.add(f"bag{s}", outward(tube(E, np.array([0.8, 2.3, 2.3, 0.8]) * HS, seg=8, per=5)), LIP, "head", **ink)
    b.add("cleft", outward(tube([on(0, 60, z, (0, 1, 0.1)) for z in (-14, -26, -38, -50)], np.array([1.0, 2.6, 3.0, 2.6]) * HS, seg=8, per=5)), INK, "head", **ink)
    # stones: a heavy brow over each eye, three on each cheek
    def flank(s):
        def f(X, Y):
            D = unit(*(SIDE * s + FWD * 0.34 + np.array([0, 0, 0.12]))); o = h(0, 130 - X, 262 - Y); return cast(tree, o + D * 0.25, -D)
        return f
    for s in (1, -1):
        rock(b, f"brow{s}", flank(s), [(100, 254), (104, 236), (118, 226), (142, 225), (159, 234), (156, 246), (132, 247), (112, 259)], 0.02, "head", tones=(SKIN, "#86695B"), top=0.7)
        for i, O in enumerate(([(133, 288), (141, 278), (157, 278), (169, 297), (163, 305), (144, 306)], [(119, 304), (127, 295), (139, 298), (149, 316), (145, 322), (125, 321)], [(101, 311), (107, 304), (115, 309), (120, 320), (113, 324), (105, 318)])):
            rock(b, f"cheekstone{s}{i}", flank(s), O, (0.016, 0.0145, 0.011)[i], "head")
        # the ears, out and back, hollow to the front
        A, T = np.array([37 * s, -32, 28.0]), np.array([92 * s, -62, 52.0]); d = unit(*(T - A)); f = np.array([0.35 * s, 1, 0.1]); f = unit(*(f - d * (f @ d))); L = np.linalg.norm(T - A)
        P = [A - d * 6, A + d * L * 0.3, A + d * L * 0.62, T]
        b.add(f"ear{s}", outward(hs(lick(P, [10, 19.5, 15.5, 1.5], f, 0.5))), SKIN, "head", fuse=False, surface="skin")
        b.add(f"earin{s}", outward(hs(lick([p + f * o for p, o in zip([A + d * 4, A + d * L * 0.32, A + d * L * 0.6, A + d * L * 0.86], (4, 5.5, 4.8, 1.5))], [4, 10, 8, 1], f, 0.45))), LIP, "head", fuse=False, surface="skin")


# ==== stone ================================================================================================================================
def rock(b, name, place, O, t, bone, tones=(ROCKDK, ROCKLT), top=0.72, sunk=0.6):
    """A split of stone broken out of the hide: its outline laid on the skin by place(u, v) (a place and its normal, or
    None), a worn flat face standing t over it. Each face has one tone, by how it looks at the sky."""
    H = [place(*q) for q in O]; H = [q for q in H if q[0] is not None]; mid = np.median([q[0] for q in H], axis=0) if H else 0
    H = [q for q in H if np.linalg.norm(q[0] - mid) < 0.075]                      # a corner that missed the hide and fell on something behind it
    if len(H) < 4:
        return
    P = np.array([q[0] for q in H]); n = unit(*np.array([q[1] for q in H]).mean(0)); c = P.mean(0); L = P - np.outer((P - c) @ n, n) * 0.5
    V = np.vstack([L - n * t * sunk, L + n * t * 0.35, c + (L - c) * 0.86 + n * t * 0.72, c + (L - c) * top + n * t])
    V, F = hull(V, merge=9); K = np.zeros((len(V), 3)); light = unit(0.25, -0.35, 0.9); a, z = srgb(tones[0]), srgb(tones[1])
    for f in F:
        m = unit(*np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])); k = np.clip(0.42 + 0.5 * (m @ light) + 0.18 * (m @ n > 0.9), 0, 1); K[f] = a * (1 - k) + z * k
    b.add(name, (V, F), None, bone, tint=K, fuse=False, surface="shell")


SHOULDER = ([(157, 228), (163, 205), (188, 188), (208, 187), (211, 205), (201, 222), (180, 236)], [(163, 272), (169, 246), (192, 226), (212, 224), (216, 241), (207, 262), (183, 277)], [(142, 268), (145, 242), (161, 236), (167, 244), (162, 272), (151, 283)],
            [(147, 306), (151, 286), (166, 277), (172, 292), (166, 311), (154, 314)], [(188, 290), (194, 268), (212, 257), (221, 263), (218, 279), (202, 291)], [(214, 246), (217, 234), (229, 231), (233, 243), (223, 254)], [(204, 306), (210, 290), (219, 287), (225, 302), (220, 314), (210, 315)],
            [(168, 184), (180, 164), (197, 156), (202, 162), (191, 177), (175, 187)])
KNEE = [(383, 372), (381, 350), (391, 338), (404, 350), (416, 368), (418, 384), (404, 390)], [(404, 390), (412, 372), (424, 366), (431, 380), (428, 400), (412, 402)]


def add_stones(b, tree):
    for s, sd in ((1, "R"), (-1, "L")):
        side = lambda X, Y, s=s: cast(tree, S(X, Y, 0.6 * s), (-s, 0, 0))
        for i, O in enumerate(SHOULDER):
            O = np.array(O, float); O = O.mean(0) + (O - O.mean(0)) * (1.16 if i < 5 else 1.1); rock(b, f"shoulder{sd}{i}", side, O.tolist(), 0.021 if i < 5 else 0.014, "body")
    for nm, sd, bone, (x, _), step in LEGS:
        s = 1 if sd == "R" else -1; cx = (206 if nm == "fore" else 461) + step
        def shin(a, Y, s=s, cx=cx, x=x):                                      # a: degrees round the shin from the front outward
            q = math.radians(a); d = np.array([math.sin(q) * s, -math.cos(q), 0]); return cast(tree, S(cx, Y, x * s) + d * 0.16, -d)
        if nm == "hind":
            side = lambda X, Y, s=s, step=step: cast(tree, S(X + step, Y, 0.6 * s), (-s, 0, 0))
            for i, O in enumerate(KNEE):
                rock(b, f"knee{sd}{i}", side, O, 0.018, "body")
        top = 0 if nm == "fore" else 8
        for i, O in enumerate(([(-34, 398), (-18, 372), (6, 358), (32, 372), (48, 398), (22, 418), (4, 428), (-14, 416)], [(52, 412), (66, 392), (92, 394), (98, 414), (78, 430), (58, 426)], [(-40, 426), (-16, 424), (4, 434), (2, 454), (-24, 456), (-42, 446)],
                               [(8, 434), (28, 424), (56, 430), (62, 452), (36, 462), (8, 456)], [(-28, 462), (0, 460), (30, 466), (32, 482), (-2, 486), (-30, 482)], [(66, 438), (92, 432), (108, 452), (98, 472), (70, 470)])):
            rock(b, f"shin{nm}{sd}{i}", shin, [(a, Y + top) for a, Y in O], (0.0185, 0.0145, 0.0135, 0.0145, 0.012, 0.0125)[i], bone + sd)
    for i, (X, Y, a, r) in enumerate(((256, 158, 1, 15), (346, 166, 1, 12), (262, 160, -1, 13), (392, 176, -1, 12))):                       # strays at the cones' feet
        rock(b, f"stray{i}", lambda u, v, s=a: cast(tree, S(u, v, 0.6 * s), (-s, 0, 0)), [(X + r * p, Y + r * q) for p, q in ((-1, 0.3), (-0.6, -0.7), (0.3, -0.8), (1, -0.1), (0.7, 0.8), (-0.3, 0.9))], 0.013, "body")


# ==== the volcanoes ========================================================================================================================
def cone(b, name, X, top, foot, rt, rb, seed, runs, long=1.0, x=0.0, tilt=0.016):
    """A cone of ribbed stone let down into the back: its rim is broken and lies lowest toward the front camera, lava stands
    in it and runs down between the ribs. X, top, foot in the side view's pixels; runs: (degrees from the front toward +X,
    how far down, width)."""
    rs = np.random.RandomState(seed); n, m = 108, 22; c = S(X, foot, x); H = (foot - top) * Q; ribs = 9; A0 = np.linspace(0, 2 * math.pi, ribs, endpoint=False) + rs.uniform(-0.17, 0.17, ribs); B0 = rs.uniform(0.65, 1.1, ribs)
    def rib(a, v):                                                            # 1 on a buttress, 0 in the gully beside it
        q = a + 0.13 * np.sin(3.1 * v + seed) + 0.05 * np.sin(11 * v + 2 * a); d = (q[..., None] - A0 + math.pi) % (2 * math.pi) - math.pi; return (B0 * np.maximum(1 - np.abs(d / 0.4), 0)).max(-1)
    def rim(a):
        return -tilt * (0.5 + 0.5 * np.cos(a - 0.55)) + 0.0045 * np.sin(3 * a + seed) + 0.003 * np.sin(7 * a + 2 * seed)
    def surf(a, v, off=0.0):
        a, v = np.broadcast_arrays(np.asarray(a, float), np.asarray(v, float)); w = rib(a, v); r = rt + (rb - rt) * v ** 1.3
        r = r * (1 + (0.07 + 0.22 * v + 0.22 * v ** 6) * (w - 0.45)) + off; z = H + rim(a) * (1 - v) - H * v
        return c + np.stack([np.sin(a) * r, -np.cos(a) * r * long, z], -1), w
    a = np.linspace(0, 2 * math.pi, n, endpoint=False); V, K = [], []
    for v in np.linspace(0, 1, m):
        P, w = surf(a, np.full(n, v)); V.append(P); t = np.clip(0.05 + w, 0, 1); K.append(ramp(t, [(0.12, PIT), (0.4, ROCKDK), (0.66, ROCK), (0.95, ROCKLT)]) * (1.0 - 0.1 * v))
    for f, dz, col in ((0.86, 0.002, ROCKLT), (0.76, -0.008, ROCK), (0.72, -0.03, PIT)):
        P = c + np.stack([np.sin(a) * rt * f, -np.cos(a) * rt * f * long, H + rim(a) * (1 if dz > -0.02 else 0.5) + dz], -1); V.insert(0, P); K.insert(0, np.tile(srgb(col), (n, 1)))
    k = len(V); V = np.concatenate(V + [[c + (0, 0, H - 0.04)], [c]]); F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(k - 1) for j in range(n)]
    F += [[k * n, (j + 1) % n, j] for j in range(n)] + [[k * n + 1, (k - 1) * n + j, (k - 1) * n + (j + 1) % n] for j in range(n)]
    b.add(name, outward((V, F)), None, "body", tint=np.concatenate(K + [[srgb(PIT)], [srgb(PIT)]]), fuse=False, surface="shell")
    # the pool, bright in the middle, tipped toward the camera with the rim
    V, F = ell((0, 0, 0), (rt * 0.82, rt * 0.82 * long, 0.012), sub=3); V[:, 2] += -tilt * 0.62 * (0.5 + 0.5 * (V[:, 0] * math.sin(0.55) - V[:, 1] * math.cos(0.55)) / rt) - 0.0085
    b.add(name + "pool", (V + c + (0, 0, H), F), None, "body", tint=ramp(np.hypot(V[:, 0], V[:, 1] / long) / rt, [(0.1, HOT), (0.5, RUN), (0.8, LAVA)]), fuse=False, surface="glow")
    for i, (deg, L, w) in enumerate(runs):
        a0 = math.radians(deg); a0 = a0 + min(((np.linspace(-0.4, 0.4, 41))), key=lambda e: float(rib(np.array(a0 + e), np.array(0.25))) + 0.4 * abs(e))        # in the nearest gully
        t = np.linspace(0, 1, 20); way = a0 - 0.16 * np.sin(3.1 * L * t + seed) + 0.16 * math.sin(seed) + 0.05 * np.sin(9 * t + i); W = w * np.interp(t, [0, 0.12, 0.45, 0.8, 1], [1.15, 0.85, 0.66, 0.46, 0.06])
        def strip(tag, way, v, W, lift=0.0034):
            R = []
            for q, vv, ww in zip(way, v, W):
                r = float(rt + (rb - rt) * vv ** 1.3); e = ww / r / 2; row = [surf(q + e * u, vv, o)[0] for u, o in ((-1, -0.002), (-0.6, lift), (0, lift * 1.35), (0.6, lift), (1, -0.002), (0, -0.006))]; R.append(row)
            R = np.array(R)
            if tag == "":                                                       # it wells up over the rim out of the pool
                up = c + np.array([math.sin(way[0]) * rt * 0.6, -math.cos(way[0]) * rt * 0.6 * long, H + float(rim(np.array(way[0]))) - 0.004]); lead = np.array([R[0] + (up - R[0].mean(0)), R[0] * 0.5 + (R[0] + (up - R[0].mean(0))) * 0.5 + (0, 0, 0.0065)]); R = np.vstack([lead, R + 0])
            m_ = R.shape[1]; k_ = len(R); V = np.vstack([R.reshape(-1, 3), R[0].mean(0)[None], R[-1].mean(0)[None]]); F = [[p * m_ + j, p * m_ + (j + 1) % m_, (p + 1) * m_ + (j + 1) % m_, (p + 1) * m_ + j] for p in range(k_ - 1) for j in range(m_)]
            F += [[k_ * m_, (j + 1) % m_, j] for j in range(m_)] + [[k_ * m_ + 1, (k_ - 1) * m_ + j, (k_ - 1) * m_ + (j + 1) % m_] for j in range(m_)]
            q = np.concatenate([np.repeat(np.linspace(0, 1, k_), m_), [0, 1]]); b.add(f"{name}run{i}{tag}", outward((V, F)), None, "body", tint=ramp(q, [(0, HOT), (0.2, RUN), (0.6, LAVA), (1, "#DC3E0A")]), fuse=False, surface="glow")
        strip("", way, L * t, W)
        if L > 0.4:                                                             # and forks
            u = np.linspace(0, 1, 9); s = 1 if i % 2 else -1; strip("fork", np.interp(0.42 + 0.3 * u, t, way) + 0.3 * s * u / (0.5 + L), L * (0.4 + 0.5 * u), w * np.interp(u, [0, 0.5, 1], [0.7, 0.45, 0.06]))


def add_cones(b, humps=1.0):
    f = humps
    cone(b, "mid", 284, -4, 190, 0.052, 0.15, 5, ((8, 0.42, 0.02), (62, 0.5, 0.019), (128, 0.36, 0.015), (188, 0.46, 0.017), (250, 0.42, 0.016), (318, 0.34, 0.015)))
    cone(b, "front", 182, 170 - 100 * f, 178, 0.036 * (0.45 + 0.55 * f), 0.088 * (0.55 + 0.45 * f), 8, ((40, 0.44, 0.015), (150, 0.4, 0.013), (270, 0.42, 0.014)), tilt=0.012)
    cone(b, "rear", 398, 186 - 112 * f, 198, 0.039 * (0.45 + 0.55 * f), 0.098 * (0.55 + 0.45 * f), 11, ((70, 0.42, 0.016), (165, 0.44, 0.016), (225, 0.36, 0.014)), tilt=0.014 if f == 1 else 0.018)


# ==== the coat's long locks ================================================================================================================
def add_fur(b, tree):
    """Locks fused with the hide they grow out of, so that only their points stand off it: a ragged edge, no scales."""
    rs = np.random.RandomState(2323); n = 0
    def tuft(p, nr, d, L, r, colour, bone, out=0.3, flick=0.16):
        nonlocal n
        d = np.array(d, float); d = unit(*(d - nr * (d @ nr) * (1 - out))); P = [p - nr * r * 0.7 - d * L * 0.2, p + d * L * 0.25 - nr * r * 0.1, p + d * L * 0.66 + nr * r * 0.2, p + d * L * 1.15 + nr * L * flick]
        b.add(f"fur{n}", lick(P, [r * 0.8, r * 1.05, r * 0.72, r * 0.12], nr, 0.62), colour, bone); n += 1
    def round_(o, a, rise=0.0):
        d = np.array([math.sin(a), -math.cos(a), rise]); return cast(tree, np.array(o) + d * 0.35, -d)
    # the bib's hem: long locks round its under edge, two layers; a few under the chin
    for r, (Y, X, L, w, step, c) in enumerate(((362, 128, 0.055, 0.0185, 22, DEEP), (322, 112, 0.055, 0.019, 25, SHADE), (272, 98, 0.055, 0.019, 28, SHADE), (222, 78, 0.05, 0.0175, 33, SHADE))):
        for j, a in enumerate(np.radians(np.arange(-100, 101, step) + (step / 2 if r % 2 else 0))):
            p, nr = round_(S(X, Y), a)
            if p is not None:
                tuft(p, nr, (0.15 * math.sin(a), 0.1, -1), L * rs.uniform(0.85, 1.3), w, c if abs(a) < 1.2 else RED, "body" if r < 2 else "head", flick=0.28)
    # a ragged skirt over the top of each stone leg
    for nm, sd, bone, (x, _), step in LEGS:
        s = 1 if sd == "R" else -1
        for j, a in enumerate(np.radians(np.arange(0, 360, 32.7))):
            p, nr = cast(tree, S((207 if nm == "fore" else 443) + step, 366, x * s) + np.array([math.sin(a), -math.cos(a), 0]) * 0.2, (-math.sin(a), math.cos(a), 0))
            if p is not None and np.hypot(p[0] - x * s, p[1] - S((207 if nm == "fore" else 443) + step, 0)[1]) < 0.085:
                tuft(p, nr, (0.12 * math.sin(a), -0.1 * math.cos(a), -1), 0.052 * rs.uniform(0.85, 1.3), 0.0165, (RED, SHADE, RED)[j % 3], "body", flick=0.12)
    # the belly's fringe, the edge of the rump, the nape and the shock over the brow
    for X in np.arange(262, 380, 17):
        for s in (1, -1):
            p, nr = cast(tree, S(X, 500, 0.05 * s), (0.2 * s, 0, 1))
            if p is not None:
                tuft(p, nr, (0.2 * s, 0.5, -1), 0.036 * rs.uniform(0.8, 1.2), 0.0155, SHADE, "body", out=0.9, flick=0)
    for X, Y, L in ((470, 200, 0.045), (485, 232, 0.05), (482, 268, 0.045)):
        for x in (0.045, 0.085):
            for s in (1, -1):
                p, nr = cast(tree, S(X + 200, Y, x * s), (0, -1, 0)); tuft(p, nr, (0.1 * s, 0.4, -1), L, 0.015, RED, "body", flick=0.24)
    for Y, x, L in ((92, 0.012, 0.055), (116, -0.018, 0.055), (120, 0.03, 0.05), (142, 0.004, 0.055), (146, 0.04, 0.05), (166, -0.024, 0.055), (172, 0.022, 0.05)):
        p, nr = cast(tree, S(130, Y, x), (0, -1, 0.0))
        if p is not None:
            tuft(p, nr, (0, 0.55, -1), L, 0.0165, RED, "head", flick=0.3)
    for x, y, z, L, up in ((0, 24, 58, 44, 0.42), (17, 16, 58, 42, 0.36), (-17, 16, 58, 42, 0.36), (31, 2, 52, 40, 0.24), (-31, 2, 52, 40, 0.24), (9, -4, 68, 44, 0.24), (-10, -8, 68, 42, 0.24), (24, -24, 62, 42, 0.04), (-24, -24, 62, 42, 0.04), (0, -34, 66, 46, -0.04), (14, -56, 50, 44, -0.4), (-14, -56, 50, 44, -0.4)):
        d = unit(x * 0.006, -1, up); P = np.array([(x, y, z)]) + np.array([-d * L * 0.35, d * L * 0.2, d * L * 0.62, d * L + np.array([0, 0, 6])]); b.add(f"fur{n}", outward(hs(lick(P, [9, 13.5, 10, 0.6], (0, 0.3, 1), 0.62))), (LIT, RED)[n % 2], "head", fuse=False); n += 1


def add_tail(b):
    P = [S(462, 206, 0.0), S(492, 238, 0.02), S(502, 282, 0.034), S(512, 322, 0.046), S(528, 346, 0.056)]
    V, F = tube(P, [0.036, 0.0295, 0.0235, 0.0205, 0.0175], seg=14); b.add("tail", outward((V, F)), None, "body", tint=ramp(V[:, 2], [(0.2, SHADE), (0.3, "#8A3730")]), fuse=False)
    c = np.array(P[-1]); d = unit(0.34, 0.45, -0.75)
    for i, (o, L) in enumerate((((0, 0, 0), 0.105), ((0.4, 0.1, 0.3), 0.09), ((-0.3, 0.3, 0.1), 0.095), ((0.1, 0.5, 0.45), 0.08), ((-0.1, -0.4, -0.1), 0.085), ((0.35, -0.3, -0.2), 0.08))):
        w = unit(*(d + np.array(o) * 0.75)); L *= 1.2; b.add(f"brush{i}", lick([c - d * 0.03, c + w * L * 0.28, c + w * L * 0.62, c + w * L + (0.004, 0.006, 0.014)], [0.0165, 0.0275, 0.021, 0.0015], (0.6, 0.4, 0.4), 0.8), (ASH, ASHDK)[i % 2], "body", fuse=False)


# ==== the eye: small, burning, its upper lid heavy ============================================================================================
EYE = [(-1.0, -0.42), (-0.62, 0.02), (0.0, 0.3), (0.62, 0.42), (1.0, 0.3), (0.86, -0.42), (0.2, -0.86), (-0.56, -0.8)]


def look(u, v):
    r = np.clip(np.hypot(u, v + 0.05), 0, 1)[:, None]; C = srgb("#FFD65A") * (1 - r) + srgb("#FF8A12") * r
    C[np.hypot((u + 0.02) / 0.24, (v + 0.22) / 0.34) < 1] = srgb("#8A300A"); return C


def volcamel(src, out, humps=1.0):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); add_head(b); tree = b.skin(0.007)
    add_face(b, tree); add_stones(b, tree); add_cones(b, humps); add_fur(b, tree); add_tail(b)
    def weigh(P, W, bi):                                                       # the neck bends from its root up; the bib hangs on the breast
        hd, bd = bi["head"], bi["body"]; s = smoothstep(0.24, 0.4, P[:, 2]); W[:, bd] += W[:, hd] * (1 - s); W[:, hd] *= s; return W
    k.weigh = weigh
    ob = b.build(voxel=0.0078, smooth=4, band=0.006, wband=0.035)
    n = unit(0.94, 0.34, 0.02); V = []
    for s in (1, -1):
        m = SIDE * n[0] * s + FWD * n[1] + np.array([0, 0, n[2]]); V.append((steady(k, h(37 * s, 4, 7), m, reach=0.0022), m))
    k.eye_states(lambda state: lay_eyes(k, state, V, (0.0185, 0.014), EYE, look, LIP if state != "Fierce" else INK, INK if state in ("Open", "Fierce") else LAVA, rimwide=1.42, shut=1.35, line=0.15, rings=26, segs=84))
    k.export(out)


if __name__ == "__main__":
    volcamel(*args())
