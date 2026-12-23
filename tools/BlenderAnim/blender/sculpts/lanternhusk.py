# Lanternhusk sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/lanternhusk.py -- <the export's Lanternhusk.glb> <out.glb>
#
# Gourgeist grown (gourgeist.py), from our own drawing and its three views: the pumpkin is the whole of it now, a great ribbed
# head carved with a grin that is lit from inside, the first thing to be seen. The stalk has become a hat of bark with a
# wide split brim and a peak that curls over to +X; the arms of hair a cloak of moss and vines hung with leaves, open over
# the face; under the pumpkin a twist of roots it hovers on, and two gnarled arms of wood with vines wound round them, held
# low at the sides so that no hand stands before the grin.
# The face is traced from the drawing, which sees it as the game's front camera does, and cast onto the pumpkin from there.
# The skeleton: body (0, 0, 0.343), head (0, -0.025, 0.511), armR/armL (+-0.05, -0.012, 0.574). The head's joint lies high in
# the pumpkin, so pumpkin and hat follow it by half, in one piece, and the arms, whose joints are over them, by half too.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, slab, srgb, inside, smoothstep, unit, spline, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
cutout = sibling("totemsight").cutout
vines_of = sibling("tanglewood").ropes
bough = sibling("simisylvan").bough
grid = sibling("hexmagistra").grid
cast_on = sibling("pharaurum").cast_on
states = sibling("raitenko").states

PUMP, PUMPLT, PUMPDK, RIB, ROT = "#B8743A", "#D38A44", "#8C552C", "#6E4526", "#6A5A33"
CUT, CUTDK = "#7A3F1E", "#3A1C10"
YELLOW, AMBER, FIRE = "#FFDC6A", "#FFAE3C", "#F75C1C"
CLOAK, CLOAKLT, CLOAKDK, LINING, UNDER = "#5C6143", "#7A7E59", "#3A3E2B", "#2C2F22", "#4E4634"
VINE, VINELT, VINEDK = "#5C6240", "#7A7E52", "#434A30"
LEAFG, LEAFB = "#66743E", "#84683A"
WOOD = ("#453824", "#76684A", "#9A8A63")
ROOT = ("#3C3226", "#665844", "#867860")

C, R = np.array([0.0, -0.036, 0.418]), np.array([0.178, 0.165, 0.169])
CAM = unit(math.sin(math.radians(27)), -math.cos(math.radians(27)), 0.03)       # where the drawing sees the face from
VOXEL = 0.005


def ropes(b, name, lines, bone, colours, **kw):
    """Vines in one mesh (tanglewood.py), each thickness given at as many places of its line as one likes."""
    vines_of(b, name, [(P, np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(r)), r)) for P, r in lines], bone, colours, **kw)


def lobed(V):
    a = np.arctan2(V[:, 0], -V[:, 1]); w = np.abs(np.cos(5 * a)) ** 0.7 - 0.6; e = np.sqrt(np.clip(1 - V[:, 2] ** 2, 0, 1))
    V = V * (1 + 0.06 * w * e)[:, None]; r = np.hypot(V[:, 0], V[:, 1]); dip = 0.16 * np.exp(-(r / 0.3) ** 2)
    V[:, 2] -= np.sign(V[:, 2]) * dip; V[:, 2] *= 1 - 0.05 * (V[:, 2] < 0)
    return V


def add_pumpkin(b):
    b.add("pumpkin", ell(C, R, deform=lobed, sub=5), PUMP, "body")
    f = lambda P: (P - C) / R
    rib = lambda P: np.abs(np.cos(5 * np.arctan2(f(P)[:, 0], -f(P)[:, 1]))) * np.clip(np.hypot(f(P)[:, 0], f(P)[:, 1]), 0.3, 1)
    b.paint(lambda P: inside(rib(P) - 0.3, 0.2) * 0.75, PUMPDK)
    b.paint(lambda P: inside(rib(P) - 0.1, 0.07), RIB)
    # the light that comes through round the holes of the face
    q = lambda P, u, v, w, h: np.hypot(((P - C) @ RIGHT - u) / w, ((P - C) @ UP - v) / h) + 9 * ((P - C) @ CAM < 0)
    b.paint(lambda P: inside(np.minimum(q(P, *at(270, 490), 0.14, 0.085), np.minimum(q(P, *at(400, 270), 0.06, 0.05), q(P, *at(140, 280), 0.045, 0.045))) - 0.86, 0.2) * 0.85, PUMPLT)
    # rot: olive patches running down from the crown and up from the foot
    a = lambda P: np.arctan2(f(P)[:, 0], -f(P)[:, 1])
    b.paint(lambda P: inside(0.72 + 0.1 * np.sin(7 * a(P)) + 0.07 * np.sin(17 * a(P) + 1) - f(P)[:, 2], 0.03), ROT)
    b.paint(lambda P: inside(f(P)[:, 2] + 0.68 + 0.09 * np.sin(6 * a(P) + 2) + 0.08 * np.sin(15 * a(P)), 0.03), ROT)


# ==== the face ====================================================================================================================
UP = unit(*(np.array([0, 0, 1.0]) - CAM * CAM[2]))
RIGHT = np.cross(UP, CAM)
PX = 2 * R[0] / 715


def at(x, y):
    """A place of the drawing's face (its pixels, twice enlarged) as metres right of and over the pumpkin's middle."""
    return (x - 378) * PX, (400 - y) * PX


EYES = {1: [(290, 330), (330, 312), (362, 268), (402, 224), (450, 198), (487, 188), (493, 232), (480, 292), (442, 333), (395, 348), (340, 340)],
        -1: [(98, 200), (126, 214), (152, 250), (182, 300), (192, 328), (165, 340), (130, 334), (104, 302), (95, 252)]}
LIGHTS = {1: [(322, 326), (350, 298), (386, 254), (426, 220), (466, 205), (472, 236), (458, 288), (426, 316), (380, 326)],
          -1: [(116, 232), (138, 262), (162, 300), (180, 324), (156, 328), (130, 318), (114, 285)]}
NOSE = [(232, 322), (257, 372), (273, 424), (252, 438), (226, 412), (203, 430), (184, 422), (203, 368)]
NOSELIGHT = [(236, 352), (264, 416), (244, 414), (226, 398), (206, 412), (212, 384)]
GRIN = [(58, 336), (80, 395), (115, 432), (120, 470), (158, 516), (174, 510), (177, 484), (200, 480), (250, 487), (300, 477), (330, 470), (345, 540), (386, 508), (412, 440), (470, 412), (520, 375), (548, 335), (558, 296),
        (578, 294), (576, 360), (560, 440), (524, 502), (470, 574), (440, 540), (410, 534), (404, 582), (387, 612), (330, 633), (260, 630), (198, 609), (173, 564), (152, 550), (135, 594), (98, 548), (72, 470), (56, 390)]
GRINLIGHT = [(82, 420), (110, 442), (116, 476), (154, 526), (184, 516), (187, 494), (250, 497), (322, 482), (340, 552), (396, 516), (421, 449), (476, 422), (528, 384), (560, 326), (562, 362), (546, 432), (512, 484), (468, 550),
             (440, 522), (398, 520), (390, 568), (376, 594), (322, 612), (262, 610), (210, 592), (184, 548), (148, 530), (134, 566), (108, 524), (90, 476)]
CRACKS = [[(238, 170), (241, 235), (236, 300)], [(148, 172), (152, 205), (146, 240)], [(406, 158), (408, 185), (402, 205)], [(296, 225), (270, 262), (276, 305)], [(434, 344), (438, 362), (434, 378)], [(520, 280), (560, 252), (606, 268)],
          [(72, 300), (62, 312), (54, 330)], [(325, 628), (330, 652), (326, 668)], [(118, 372), (121, 400), (118, 428)], [(516, 212), (522, 240), (516, 262)], [(600, 340), (604, 385), (598, 430)], [(655, 425), (660, 445), (652, 462)]]


def glow(x, y, big=1.0):
    """The colour of the light at a place of the face: yellow low in the grin, fire at its corners."""
    d = np.hypot(x - 280, (y - 560) * 1.35) / (300 * big)
    return ramp(d, [(0, YELLOW), (0.3, YELLOW), (0.55, AMBER), (0.95, FIRE), (2, FIRE)])


def cut(b, tree, name, O, colour, lift, fine=0.0095, **kw):
    S = cast_on(tree, CAM, o=C); q = [at(*p) for p in O]
    V, F = cutout(S, q, lift, 0.008, fine); d = V - C
    if callable(colour):
        b.add(name, (V, F), None, "body", tint=colour(d @ RIGHT / PX + 378, 400 - d @ UP / PX), fuse=False, **kw)
    else:
        b.add(name, (V, F), colour, "body", fuse=False, **kw)


def add_face(b, tree):
    wall = lambda x, y: ramp(np.clip((y - 200) / 420, 0, 1), [(0, CUTDK), (0.5, CUT), (1, "#9A5426")])
    cut(b, tree, "grin", GRIN, wall, 0.0032); cut(b, tree, "nose", NOSE, wall, 0.0032)
    for s in (1, -1):
        cut(b, tree, f"socket{s}", EYES[s], wall, 0.0032)
    cut(b, tree, "grinlight", GRINLIGHT, glow, 0.0062, glow=AMBER)
    cut(b, tree, "noselight", NOSELIGHT, lambda x, y: ramp(np.clip((y - 350) / 70, 0, 1), [(0, FIRE), (1, AMBER)]), 0.0062, glow=AMBER)
    for i, Q in enumerate(CRACKS):
        L = spline([(*p, 0.0) for p in Q], n=7)[:, :2]; T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1); w = 4.4 * np.sin(np.linspace(0.15, 2.9, 7))[:, None]
        cut(b, tree, f"crack{i}", np.vstack([L + N * w, (L - N * w)[::-1]]), RIB, 0.0028, 0.02)


def lay(b, tree, state):
    """The eyes: the light in their holes, whole, narrowed, or drawn to a line."""
    fire = lambda s: (lambda x, y: ramp(np.clip((y - 215) / 105, 0, 1) if s > 0 else np.clip((x - 112) / 50, 0, 1), [(0, FIRE), (0.35, "#FF8A2C"), (0.75, "#FFC852"), (1, YELLOW)]))
    for s in (1, -1):
        O = LIGHTS[s]
        if state == "Fierce":
            f = (lambda x: 322 - (x - 322) * 0.62) if s > 0 else (lambda x: 322 + (x - 180) * 1.0)
            O = [(x, max(y, f(x))) for x, y in O]
        elif state != "Open":
            c, w, h = ((404, 280), 76, 44) if s > 0 else ((144, 292), 38, 34)
            tilt = -0.42 if s > 0 else 0.55
            if state == "Squeeze":
                L = [[(-1, 0.05), (0, -0.5), (0.95, -1.0)], [(-1, 0.05), (0, 0.35), (0.95, 0.6)]]
                L = [[(u if s > 0 else -u, v) for u, v in q] for q in L]
            else:
                k = 0.55 if state == "Shut" else -0.75
                L = [[(-1, -k * 0.5), (-0.5, k * 0.4), (0, k * 0.7), (0.5, k * 0.4), (1, -k * 0.5)]]
            for j, q in enumerate(L):
                P = spline([(c[0] + u * w, c[1] + v * h + tilt * u * w * (0.75 if state != "Squeeze" else 0.35), 0.0) for u, v in q], n=13)[:, :2]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
                N = np.stack([-T[:, 1], T[:, 0]], 1); g = (11 if s > 0 else 8.5) * np.sin(np.linspace(0.25, math.pi - 0.25, 13))[:, None] ** 0.6
                cut(b, tree, f"line{s}{j}", np.vstack([P + N * g, (P - N * g)[::-1]]), lambda x, y: np.tile(srgb("#FFB040"), (len(x), 1)), 0.0062, glow=AMBER)
            continue
        cut(b, tree, f"light{s}", O, fire(s), 0.0062, glow=AMBER)


# ==== the cloak ===================================================================================================================
ZV, ZZ, ZR = [0, 0.1, 0.22, 0.4, 0.62, 0.82, 1.0], [0.592, 0.572, 0.53, 0.435, 0.31, 0.21, 0.125], [0.1, 0.145, 0.18, 0.202, 0.21, 0.226, 0.242]


def cloak_at(a, v, lift=0.0, fold=1.0):
    """A place on the cloak: a degrees round from the front toward +X, v from under the hat (0) to its hem (1)."""
    a, v = np.broadcast_arrays(np.asarray(a, float), np.asarray(v, float)); A = np.radians(a)
    r = np.interp(v, ZV, ZR) + fold * (0.004 + 0.013 * v) * np.sin(A * 11 + 1.5 * np.sin(4 * v)) + 0.006 * np.sin(A * 23 + 2)  * v + lift
    r = r + 0.13 * np.clip(v, 0, 1.3) ** 2.4 * np.exp(-((a - 128) / 34.0) ** 2) + 0.03 * v ** 2 * np.exp(-((a + 118) / 34.0) ** 2)      # its train blows back to +X
    return np.stack([r * np.sin(A), -r * np.cos(A) * 0.95 + 0.006, np.interp(v, ZV, ZZ) - 0.05 * np.clip(v - 1, 0, 1)], -1)


def add_cloak(b):
    for name, lo, hi, n, lift, seed, longest, deep, tones, thick in (("cloak", -96, 78, 100, 0.0, 4, 0.98, 0.3, (CLOAKDK, CLOAK, CLOAKLT), 0.013), ("undercloak", -104, 90, 78, -0.017, 9, 1.08, 0.24, ("#332E22", UNDER, "#665A42"), 0.012)):
        rs = np.random.RandomState(seed); U = np.linspace(0, 1, n); A = hi + (360 + lo - hi) * U; nv = 13
        m = 13; x = U * m; i = np.minimum(x.astype(int), m - 1); g = x - i; tip = rs.uniform(0.82, 1.0, m); val = np.concatenate([[0.86], rs.uniform(0.0, 0.75, m - 1), [0.86]])
        hem = longest * (np.where(g < 0.5, tip[i] - deep * (1 - val[i]) * (1 - 2 * g) ** 1.3, tip[i] - deep * (1 - val[i + 1]) * (2 * g - 1) ** 1.3) + 0.012 * np.sin(U * 190))
        V = np.linspace(0, 1, nv)[None] * hem[:, None]; G = cloak_at(A[:, None], V, lift)
        w = np.sin(np.radians(A)[:, None] * 11 + 1.5 * np.sin(4 * V)); t = 0.5 + 0.42 * w - 0.16 * V + 0.07 * np.sin(A[:, None] * 0.9)
        C_ = ramp(np.clip(t, 0, 1).ravel(), [(0, tones[0]), (0.42, tones[1]), (0.62, tones[1]), (1, tones[2])]).reshape(n, nv, 3)
        grid(b, name, G, C_, LINING, "body", thick=thick)
    # vines wandering over it and hanging past its hem
    rs = np.random.RandomState(12); lines = []
    for i, (a, v0, v1, w) in enumerate(((80, 0.02, 1.12, 5), (88, 0.1, 0.92, -14), (104, 0.03, 1.02, 16), (126, 0.05, 1.05, -18), (150, 0.02, 1.0, 22), (176, 0.04, 0.98, -24), (204, 0.03, 1.03, 20), (232, 0.05, 1.0, -16), (252, 0.02, 1.12, 9), (262, 0.12, 1.0, -8), (140, 0.3, 0.98, 34), (215, 0.25, 0.9, -36))):
        t = np.linspace(0, 1, 9); f = rs.uniform(0, 6)
        P = cloak_at(a + w * np.sin(t * 2.6) + 4 * np.sin(6 * t + f), v0 + (v1 - v0) * t, 0.012, 0.8); lines.append((P, [0.0075, 0.0078, 0.007, 0.0062, 0.0034]))
    ropes(b, "vines", lines, "body", (VINELT, VINE, VINELT, VINEDK), seg=7, per=3)


def leaf_shape():
    """A lobed leaf (five points) pointing along +v, a unit long."""
    return [(0, -0.12), (0.17, 0.0), (0.34, 0.1), (0.56, 0.4), (0.3, 0.38), (0.24, 0.5), (0.27, 0.7), (0.12, 0.76), (0, 1.05), (-0.12, 0.76), (-0.27, 0.7), (-0.24, 0.5), (-0.3, 0.38), (-0.56, 0.4), (-0.34, 0.1), (-0.17, 0.0)]


def add_leaves(b):
    rs = np.random.RandomState(8); V, F, C_, o = [], [], [], 0; n = 0
    beds = [(86, 0.1), (92, 0.36), (88, 0.62), (112, 0.16), (118, 0.55), (128, 0.86), (146, 0.36), (160, 0.7), (178, 0.12), (192, 0.44), (206, 0.8), (226, 0.24), (238, 0.58), (262, 0.14), (258, 0.42), (150, 0.06)]
    for i in range(52):
        a, v = beds[i % 16]; a += rs.uniform(-8, 8) * (1 if i > 15 else 0.3); v = max(v + rs.uniform(-0.09, 0.09), 0.04); p = cloak_at(a, v, 0.01); d = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0.0]); s = np.array([-d[1], d[0], 0])
        z = rs.uniform(0.046, 0.066); turn = rs.uniform(-0.8, 0.8); down = unit(*(np.array([0, 0, -1.0]) + s * turn + d * rs.uniform(0.35, 0.75))); e = unit(*np.cross(down, d))
        V_, F_ = slab(np.array(leaf_shape()) * z, p, e, down, 0.0075); V.append(V_); F += [[q + o for q in f] for f in F_]; o += len(V_); c = srgb(LEAFB if i % 5 in (1, 3) else LEAFG) * rs.uniform(0.82, 1.15); C_.append(np.tile(np.clip(c, 0, 1), (len(V_), 1)))
    b.add("leaves", (np.vstack(V), F), None, "body", tint=np.vstack(C_), fuse=False, surface="leaf")


# ==== the hat =====================================================================================================================
def brim_at(t, v):
    """The brim: t round it (0 at +X, a quarter behind), v from the cone (0) to its split edge (1)."""
    A = 2 * np.pi * t; cx, sy = np.cos(A), np.sin(A)
    tips = 0.075 * np.abs(cx) ** 7 + 0.02 * np.abs(cx) ** 2
    split = 0.017 * np.sin(A * 5 + 1 + 0.8 * np.sin(A * 3)) + 0.02 * (np.abs(((A * 7 + 1.1 * np.sin(A * 2)) / (2 * np.pi)) % 1.0 - 0.5) * 2) ** 3 - 0.01
    r = 0.06 + (0.104 + tips + split) * v
    z = 0.627 - 0.044 * v ** 1.15 + (0.03 * np.abs(cx) ** 5 * np.where(cx < 0, 1.5, 0.55) - 0.013 * np.sin(A * 3 + 0.5) - 0.008 * np.sin(A * 7 + 2)) * v ** 1.8 - 0.018 * cx * v + 0.02 * np.clip(-sy, 0, 1) * v
    return np.stack([r * cx * 1.02, r * sy * 0.98 - 0.004, z], -1)


def add_hat(b):
    nu, nv = 97, 9; t, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij"); G = brim_at(t, v)
    g = 0.5 + 0.24 * np.sin(t * 2 * np.pi * 11 + 3 * np.sin(t * 9) + 2 * v) + 0.22 * np.sin(t * 2 * np.pi * 27 + 4 * np.sin(t * 7) + 1) - 0.12 * (v < 0.2) + 0.16 * (v > 0.93)
    grid(b, "brim", G, ramp(np.clip(g, 0, 1).ravel(), [(0, WOOD[0]), (0.3, WOOD[1]), (0.65, WOOD[1]), (1, WOOD[2])]).reshape(nu, nv, 3), "#4A3826", "head", thick=0.017)
    # which way up the sheet came is asked by its distance from the axis, and the brim is near level: its colours are set again by height
    p = b.k.parts[-1]; m = nu * nv; top = p["V"][:m, 2].mean() > p["V"][m:, 2].mean(); up, low = ramp(np.clip(g, 0, 1).ravel(), [(0, WOOD[0]), (0.3, WOOD[1]), (0.65, WOOD[1]), (1, WOOD[2])]), np.tile(srgb("#4A3826"), (m, 1))
    p["tint"] = np.vstack([up, low] if top else [low, up])
    # the peak: a stalk of bark that leans, bends over to +X and ends in a curl
    q = lambda x, y, d=0.0: ((x - 545) * 0.00082, 0.004 + d, 0.817 - (y - 40) * 0.00082)
    P = [q(545, 285), q(532, 215), q(546, 135), q(592, 74), q(660, 58), q(712, 98), q(720, 160), q(690, 200), q(652, 192), q(646, 160), q(668, 150)]
    bough(b, "peak", P, [0.084, 0.058, 0.05, 0.044, 0.037, 0.031, 0.025, 0.0195, 0.015, 0.011, 0.007], "head", ribs=5, twist=0.55, deep=0.1, n=58, seg=22, tones=WOOD)
    bough(b, "splinter", [q(548, 120, 0.02), q(560, 78, 0.03), q(586, 36, 0.034)], [0.02, 0.013, 0.003], "head", ribs=2, twist=0.3, n=9, seg=8, tones=WOOD)
    bough(b, "splinter2", [q(700, 100, 0.0), q(722, 92, 0.0), q(738, 98, 0.0)], [0.013, 0.008, 0.003], "head", ribs=2, twist=0.3, n=6, seg=7, tones=WOOD)
    # vines round its foot, and sprigs out of them
    rs = np.random.RandomState(2); lines = []
    for i in range(3):
        A = np.linspace(0, 2 * math.pi, 13); lines.append(([((0.078 - 0.004 * i) * math.cos(a), 0.002 + (0.076 - 0.004 * i) * math.sin(a), 0.631 + 0.008 * i + 0.006 * math.sin(2 * a + 2 * i)) for a in A], [0.0062] * 13))
    for i, (a, up, long) in enumerate(((-0.35, 0.5, 0.085), (0.15, 0.9, 0.06), (2.75, 1.4, 0.075), (3.3, 0.7, 0.07), (1.5, 0.8, 0.07), (-1.0, 1.2, 0.04))):
        d = np.array([math.cos(a), math.sin(a), 0]); o = d * 0.074 + (0, 0.002, 0.638); e = unit(*(d + (0, 0, up)))
        lines.append(([o, o + e * long * 0.5 + (0, 0, 0.004), o + e * long * 0.85 + (0, 0, 0.016), o + e * long + d * 0.012], [0.0056, 0.005, 0.004, 0.002]))
    ropes(b, "hatvines", lines, "head", (VINE, VINELT, VINEDK), seg=6, per=3)


# ==== the fringe, the roots, the arms ==============================================================================================
def add_fringe(b, tree):
    """Tendrils of moss from under the brim over the crown of the pumpkin, short over the brow and longer at its sides."""
    from mathutils import Vector
    rs = np.random.RandomState(6); lines = []; f = CAM
    for i in range(34):
        a = -118 + 236 * (i + 0.5) / 34; d = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0]); near = math.exp(-((a - 8) / 62.0) ** 2); long = (0.2 - 0.168 * near) * rs.uniform(0.75, 1.15); P = []
        for j in range(6):
            t = j / 5; el = math.radians(74) - long * t / 0.15; q = C + np.array([d[0] * math.cos(el), d[1] * math.cos(el), math.sin(el)]) * 0.3 + np.array([-d[1], d[0], 0]) * 0.009 * math.sin(4 * t + i * 2.1)
            h = tree.ray_cast(Vector(q), Vector(unit(*(C - q)))); P.append(np.array(h[0]) + np.array(h[1]) * (0.0062 + 0.008 * t * (i % 3 == 0)))
        lines.append((P, [0.0088, 0.0082, 0.007, 0.0054, 0.0026]))
    ropes(b, "fringe", lines, "body", (VINE, VINEDK, VINELT, CLOAK), seg=6, per=3)


def add_roots(b):
    rs = np.random.RandomState(7); L = []
    P = [(0, 0.0, 0.31), (0.004, 0.004, 0.25), (0.012, 0.01, 0.19), (0.02, 0.014, 0.15)]
    bough(b, "stem", P, [0.075, 0.07, 0.066, 0.048], "body", ribs=7, twist=0.8, deep=0.13, n=20, seg=24, tones=ROOT)
    for i in range(12):
        a = 2 * math.pi * (i + rs.uniform(-0.2, 0.2)) / 12; d = np.array([math.cos(a), math.sin(a), 0]); long = (0.11 + 0.1 * max(0, d @ unit(0.85, 0.5, 0))) * rs.uniform(0.85, 1.15); o = np.array([0.016, 0.012, 0]); c = np.array([-d[1], d[0], 0]) * 0.022 * (1 if i % 2 else -1); z = 0.105 + 0.016 * (i % 3)
        L.append(([o + d * 0.035 + (0, 0, 0.23), o + d * 0.055 + (0, 0, 0.165), o + d * (0.055 + long * 0.45) + c + (0, 0, z), o + d * (0.055 + long * 0.8) - c * 0.4 + (0, 0, z + 0.004), o + d * (0.055 + long) + c + (0, 0, z + 0.03 * (i % 2))], [0.021, 0.02, 0.015, 0.0095, 0.0032]))
    ropes(b, "roots", L, "body", (ROOT[1], ROOT[2], "#54493A"), seg=8, per=4)
    ropes(b, "threads", [([(x, y, 0.3), (x * 1.05 + 0.006, y * 1.05, 0.22), (x * 1.05 - 0.004, y * 1.08, z)], [0.0062, 0.0056, 0.0024]) for x, y, z in ((-0.1, -0.07, 0.15), (-0.07, -0.1, 0.17), (0.055, -0.1, 0.12), (0.09, -0.08, 0.15), (-0.125, -0.03, 0.12), (0.02, -0.11, 0.17))], "body", (VINE, VINEDK), seg=6, per=4)


ARM = {1: [(0.145, -0.03, 0.36), (0.196, -0.055, 0.34), (0.226, -0.1, 0.306), (0.226, -0.15, 0.266)],
       -1: [(-0.145, -0.035, 0.366), (-0.198, -0.06, 0.35), (-0.242, -0.1, 0.318), (-0.256, -0.145, 0.278)]}


def add_arms(b):
    for s, bone in ((1, "armR"), (-1, "armL")):
        P = [np.array(p) for p in ARM[s]]; W = P[-1]; d = unit(*(W - P[-2])); fwd = unit(-0.1 * s, -1, 0.1); across = unit(*np.cross(fwd, d)) * s
        bough(b, f"arm{s}", P + [W + d * 0.022], [0.03, 0.029, 0.025, 0.026, 0.018], bone, ribs=4, twist=0.9, deep=0.13, n=20, seg=14, tones=WOOD)
        lines = [([P[0] + (0, -0.03, 0.02), P[0] * 0.4 + P[1] * 0.6 + (0, -0.02, 0.028), P[1] * 0.4 + P[2] * 0.6 + (0.018 * s, -0.012, 0.022), P[2] + (0.0, -0.01, -0.03), P[2] * 0.4 + W * 0.6 + (-0.024 * s, 0, 0.0)], [0.0088] * 5),
                 ([P[0] + (0, 0.0, -0.032), P[1] + (0, -0.028, -0.012), P[1] * 0.3 + P[2] * 0.7 + (-0.012 * s, -0.022, 0.016), P[2] * 0.6 + W * 0.4 + (0.024 * s, 0.0, 0.012), W + (0.012 * s, 0.01, -0.03)], [0.0078] * 5),
                 ([P[2] + (0.02 * s, 0, 0.0), P[2] + (0.044 * s, 0.004, 0.018), P[2] + (0.066 * s, 0.0, 0.006)], [0.0062, 0.005, 0.0022])]
        ropes(b, f"armvines{s}", lines, bone, (VINE, VINELT, VINEDK), seg=7, per=4)
        for j, f in enumerate((-1.35, -0.35, 0.6, 1.5)):
            o = unit(*(d + across * f * 0.42 + (0, -0.12, -0.42))); long = (0.105, 0.128, 0.122, 0.092)[j]; a = across * f * 0.0165
            bough(b, f"finger{s}{j}", [W + a * 0.7, W + a + o * long * 0.42 + fwd * 0.012, W + a * 1.3 + o * long * 0.72 - (0, 0, 0.014), W + a + o * long * 0.78 - (0, 0, 0.052) - fwd * 0.012], [0.0145, 0.0128, 0.0108, 0.003], bone, ribs=2, twist=0.4, deep=0.12, n=11, seg=8, tones=WOOD)


def ease(ob, share):
    """The arms follow their bones by half at the hand and not at all where they leave the pumpkin, whose joint is far above."""
    g = {q.index: q.name for q in ob.vertex_groups}; body = ob.vertex_groups["body"]
    for v in ob.data.vertices:
        for q in list(v.groups):
            n = g[q.group]
            if n.startswith("arm") and q.weight > 0:
                s = share * float(smoothstep(0.0, 0.13, np.linalg.norm(np.array(v.co) - ARM[1 if n[-1] == "R" else -1][0])))
                w = q.weight; ob.vertex_groups[n].add([v.index], w * s, "REPLACE"); body.add([v.index], w * (1 - s), "ADD")


def follow_head(ob):
    """The pumpkin and all that lies on it follow the head by half; the cloak passes from that to the body as it falls."""
    names = {q.index: q.name for q in ob.vertex_groups}; body, head = ob.vertex_groups["body"], ob.vertex_groups["head"]
    for v in ob.data.vertices:
        if any(names[q.group].startswith("arm") and q.weight > 0 for q in v.groups):
            continue
        p = np.array(v.co); on = np.linalg.norm((p - C) / R) < 1.12 or p[2] > 0.58; t = 0.5 if on else 0.5 * float(smoothstep(0.3, 0.56, p[2]))
        if p[2] < 0.29:
            t *= float(smoothstep(0.24, 0.3, p[2]))
        head.add([v.index], t, "REPLACE"); body.add([v.index], 1 - t, "REPLACE")


def lanternhusk(src, out):
    k = Kit(src, coat="leaf"); b = Bird(k)
    add_pumpkin(b); tree = b.skin(VOXEL, 3)
    add_face(b, tree); add_fringe(b, tree); add_cloak(b); add_leaves(b); add_hat(b); add_roots(b); add_arms(b)
    ob = b.build(voxel=VOXEL, smooth=3, band=0.006)
    ease(ob, 0.55); follow_head(ob)
    states(b, lambda s: lay(b, tree, s))
    import bpy
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith("eyes."):
            follow_head(o)
    k.export(out)


if __name__ == "__main__":
    lanternhusk(*args())
