# Zaganul, the bearded vulture (Carpathia No. 10105), sculpted from nothing on the skeleton and clips of the game's own export of
# it (sculptkit.py), on the birds' frame (acvilet.py: Wing, plume, hood, beak) and Cocosel's Picture (cocosel.py):
#   blender --background --factory-startup --python sculpts/zaganul.py -- <the export's Zaganul.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10105-Zaganul.jpg) and its brief (CP-dex-4, "105. Zaganul: the bearded
# vulture"): a great mountain vulture stood on a long bone it holds in its talons: a small pale head with a black mask drawn
# back through a red-ringed eye, a deep hooked bill and the stiff black beard under it; a shaggy cream mane that falls to a
# point on its breast; breast, belly and breeches rust, in lying feathers, with grey stone breaking through at the thigh; a
# collar and shoulders of cracked dark rock, stones down its back; long wings raised at the wrist and falling to the ground,
# dark within, their coverts and first feathers grey and hard as slate; a long dark tail.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, tri, unit, polygon, outward, args, sibling

C = sibling("cocosel")
av, m, Fur, look, plume, mix = C.av, C.m, C.Fur, C.look, C.plume, C.mix
Picture, ROUND, LEAF, FINGER, UP = C.Picture, C.ROUND, C.LEAF, C.FINGER, C.UP
SHAG = ((0, 0.4), (0.14, 0.74), (0.4, 1), (0.64, 0.84), (0.84, 0.46), (0.95, 0.18), (1, 0.02))
SLATE = ((0, 0.6), (0.1, 0.86), (0.4, 1), (0.74, 0.98), (0.86, 0.78), (0.95, 0.4), (1, 0.03))        # broad to the last, then cut to a point

CREAM, CREAMLT, CREAMDK, TAN = "#DFD0B0", "#EBE0C8", "#C2AB86", "#AC8B68"
RUST, RUSTLT, RUSTDK = "#AC5531", "#C1663D", "#87402A"
WINGC, WINGLT, WINGDK, GREY, GREYLT, GREYDK = "#35353A", "#4A4A50", "#232327", "#5A5D58", "#74776F", "#40423F"
ROCKC, ROCKDK, ROCKLT = "#4A4B47", "#33342F", "#7D7264"
BILL, BILLLT, BILLDK, BLACK, INK = "#5D544C", "#8A8075", "#34302D", "#1D1C1E", "#121113"
SHIN, SHINDK, PLATE, CLAWC, BONE, BONELT, BONEDK = "#7F4A3C", "#5C3630", "#75695C", "#2C2A29", "#B7A78B", "#D3C6AC", "#8B7C64"
RED = "#B32A2C"
U, X0, GROUND, YAW = 0.00083, 528, 925, 14


def rock(k, name, c, r, seed, colour, bone, way=None):
    """A broken stone: a dozen or so points about c, drawn out along way, in flat faces."""
    rs = np.random.RandomState(seed); P = rs.normal(0, 1, (13, 3)); P /= np.linalg.norm(P, axis=1, keepdims=True); P *= rs.uniform(0.78, 1.12, (13, 1))
    if way is not None:
        w = unit(*way); P = P + np.outer(P @ w, w) * 0.55
    k.add(name, hull(np.array(c) + P * np.array(r)), colour, bone, fuse=False)


def trunk(p):
    p.ball("chest", 1024 - 478, 442, (118, 92, 108), RUST, "body", rot=(-14, 0, 0))
    p.ball("belly", 1024 - 530, 556, (108, 98, 108), RUST, "body", rot=(-18, 0, 0))
    p.ball("rump", 1024 - 610, 640, (56, 62, 56), RUST, "tail")
    N = ((400, 212, 56), (418, 280, 64), (440, 350, 84), (452, 404, 92)); N = [(1024 - a, b, r) for a, b, r in N]
    p.d.add("neck", tube([p.at(a, b) for a, b, _ in N], [r * p.u for _, _, r in N]), CREAM, "head")
    p.d.add("neckroot", tube([p.at(a, b) for a, b, _ in N[-2:]], [86 * p.u, 95 * p.u]), CREAM, "body")
    for s, b in ((1, "R"), (-1, "L")):
        L = [p.at(1024 - 545, 560) + np.array([58 * s, 0, 0]) * p.u, p.at(1024 - 520, 640) + np.array([70 * s, 0, 0]) * p.u, foot(p, s)[0] + UP * 116 * p.u]
        p.d.add(f"thigh{b}", tube(L, [66 * p.u, 58 * p.u, 27 * p.u]), RUST, f"leg{b}")


# ---- the bone, and the feet that hold it ---------------------------------------------------------------------------------------
def axis(p):
    """The bone's middle line, in the bird's own places: its near end toward +X, its far one ahead."""
    a, b = p.at(1024 - 236, 0, -248), p.at(1024 - 700, 0, 262); a[2], b[2] = 62 * p.u, 44 * p.u
    return a, b


def foot(p, s):
    """Where a foot stands on the bone: the place on its middle line, the way along it and the way ahead."""
    a, b = axis(p); e = unit(*(b - a)); t = (66 * s * p.u - a[0]) / (b[0] - a[0]); f = np.cross(UP, e); f = unit(*f); f = f if f[1] < 0 else -f
    return a + (b - a) * t, e, f


def bone(p):
    a, b = axis(p); e = unit(*(b - a)); u = p.u; w = np.cross(UP, e); at = lambda t, x=0, z=0: a + (b - a) * t + (w * x + UP * z) * u
    d = p.d; add = lambda n, s, c=BONE: d.add(n, s, c, "body", fuse=False)
    def tint(n, shape):
        V = np.asarray(shape[0], float); q = (V - a) @ e / np.linalg.norm(b - a); h = (V[:, 2] / u - 40) / 40; g = np.sin(((V - a) @ w) / u * 0.35 + 5 * np.sin(q * 9)) * np.sin(q * 40 + h * 4)
        D = mix(np.tile(srgb(BONE), (len(V), 1)), BONELT, 0.7 * smoothstep(0, 0.9, h)); D = mix(D, BONEDK, 0.6 * smoothstep(0.1, -0.9, h) + 0.4 * smoothstep(0.55, 0.95, g)); d.add(n, shape, None, "body", tint=D)
    tint("shaft", outward(tube([at(0.03), at(0.1, 0, 1), at(0.3, 0, 2), at(0.6, 0, 0), at(0.86, 0, -2), at(0.95, 0, -4)], [30 * u, 27 * u, 24 * u, 25 * u, 31 * u, 37 * u], seg=18, per=6)))
    tint("knobA", ell(at(0.0, 21, 6), np.array([32, 34, 31]) * u, rot=(0, 0, 12), sub=3)); tint("knobB", ell(at(0.0, -20, -2), np.array([33, 32, 30]) * u, sub=3))
    rs = np.random.RandomState(5)                                                                          # the broken end: splinters round a dark hollow
    for i in range(9):
        q = math.tau * i / 9; r0 = 31; c = at(0.91, math.cos(q) * r0, math.sin(q) * r0 - 4); L = (0.05 + 0.055 * rs.uniform()) * (1.3 if i % 3 == 0 else 0.8); tip = at(0.95 + L, math.cos(q) * (r0 + 5), max(math.sin(q) * (r0 + 5) - 4, -36))
        s = np.cross(e, w * math.cos(q) + UP * math.sin(q)) * 13 * u; n = (w * math.cos(q) + UP * math.sin(q)) * 7 * u
        d.add(f"splinter{i}", hull([c + s + n, c - s + n, c + s - n, c - s - n, (c + tip) / 2 + s * 0.9 + n, (c + tip) / 2 - s * 0.7 + n, (c + tip) / 2 + s * 0.9 - n, tip]), (BONE, BONELT, BONEDK)[i % 3], "body", fuse=False)
    d.add("marrow", ell(at(0.955, 0, -4), np.array([10, 27, 27]) * u, rot=(0, 0, math.degrees(math.atan2(e[1], e[0]))), sub=3), "#4A4034", "body", fuse=False)


def talons(p):
    u = p.u; R = 26
    for s, b in ((1, "R"), (-1, "L")):
        c, e, f = foot(p, s); c = c + UP * 1 * u; leg = f"leg{b}"; top = c + UP * (R + 22) * u; hip = c + UP * 128 * u - f * 6 * u
        p.d.add(f"shank{b}", outward(tube([hip, (hip + top) / 2, top], [22 * u, 21 * u, 25 * u], seg=14, per=5)), SHIN, leg, fuse=False, surface="scales")
        p.d.add(f"ankle{b}", ell(top - UP * 6 * u, np.array([31, 30, 21]) * u, sub=3), SHIN, leg, fuse=False, surface="scales")
        for j in range(5):                                                                                 # plates down the shank
            q = hip + (top - hip) * (0.2 + 0.19 * j); p.d.add(f"plate{b}{j}", outward(tube([q + (e * math.sin(a) + f * math.cos(a)) * (22.5 + 1.2 * math.cos(a)) * u for a in np.radians((-78, -40, 0, 40, 78))], [3 * u, 6 * u, 7 * u, 6 * u, 3 * u], seg=8, per=3)), PLATE, leg, fuse=False, surface="scales")
        ring = lambda a, r, o: c + e * o * u + (f * math.cos(math.radians(a)) + UP * math.sin(math.radians(a))) * r * u
        for i, (o0, o1, a1, r) in enumerate(((-16, -44, -8, 12.5), (0, 2, -14, 13.5), (16, 46, -8, 12.5), (4, 6, 196, 12))):
            A = np.linspace(82, a1, 6) if i < 3 else np.linspace(100, a1, 6); O = o0 + (o1 - o0) * np.linspace(0, 1, 6) ** 0.8; rr = R + r * 0.8
            P = [ring(q, rr + (13 if j == 0 else 5 if j in (1, 3) else 1), x) for j, (q, x) in enumerate(zip(A, O))]
            p.d.add(f"toe{b}{i}", outward(tube(P, [r * 1.1 * u, r * u, r * 1.12 * u, r * 0.96 * u, r * 1.08 * u, r * 0.8 * u], seg=12, per=4)), SHIN, leg, fuse=False, surface="scales")
            for j in (1, 2, 3, 4):
                q0, q1 = P[j], P[min(j + 1, 5)]; n = unit(*(q0 - c - e * ((q0 - c) @ e))); p.d.add(f"scute{b}{i}{j}", ell(q0 * 0.75 + q1 * 0.25 + n * r * 0.72 * u, np.array([r * 0.8, r * 0.62, r * 0.42]) * u, rot=(math.degrees(math.atan2(n[1], n[2])) * -1, 0, math.degrees(math.atan2(e[1], e[0]))), sub=2), PLATE, leg, fuse=False, surface="scales")
            g = -1 if i < 3 else 1; Q = [ring(a1, rr - 1, O[-1]), ring(a1 + g * 24, rr + 7, O[-1]), ring(a1 + g * 46, rr + 5, O[-1]), ring(a1 + g * 64, rr - 4, O[-1])]
            for q in Q:
                q[2] = max(q[2], 3 * u)
            p.d.add(f"claw{b}{i}", outward(tube(Q, [r * 0.86 * u, r * 0.66 * u, r * 0.4 * u, 1.4 * u], seg=10, per=4)), CLAWC, leg, fuse=False, surface="shell")


# ---- the head and its mane -----------------------------------------------------------------------------------------------------
def head(p):
    k = p.k; H = m.Head(p.d.out(p.at(1024 - 372, 204)), 8, 26, p.u * 1.12)
    k.add("skull", H.put(ell((0, 2, 0), (47, 62, 47))), CREAM, "head")
    k.add("muzzle", H.put(ell((0, -46, -9), (29, 32, 28))), CREAM, "head")
    for s in (1, -1):
        k.add(f"cheek{s}", H.put(ell((22 * s, -18, -22), (32, 40, 30))), CREAM, "head")

    av.beak(H, k, "beaklow", [(0, -54, -21), (0, -78, -26), (0, -96, -32)], [16, 11, 2.5], [(0, BILLDK), (1, BILL)], wide=0.86)
    av.beak(H, k, "beak", [(0, -50, 0), (0, -76, 3), (0, -100, -4), (0, -115, -25), (0, -116, -50), (0, -110, -64)], [24, 23, 19.5, 14.5, 8, 1.4], [(0, BILLDK), (0.2, BILL), (0.45, BILLLT), (0.75, BILL), (1, BILLDK)], wide=0.8)
    for s in (1, -1):
        k.add(f"nostril{s}", H.put(ell((16.5 * s, -72, 9), (3, 7, 4), rot=(20, 0, 0), sub=2)), BLACK, "head", fuse=False)
    # the beard: stiff black bristles under the bill, thrown a little forward
    rs = np.random.RandomState(3); B = [look([(0, BLACK), (1, c)], shade=0.25) for c in (BLACK, "#34343A")]
    for i in range(22):
        x = (i % 6 - 2.5) * 7.4 + rs.uniform(-2, 2); y = -50 - 9 * (i // 6) + rs.uniform(-3, 3); L = 62 + rs.uniform(-12, 12) - 7 * (i // 6)
        P = [H.at(x, y, -28), H.at(x * 1.25, y - 9, -28 - L * 0.45), H.at(x * 1.35 + rs.uniform(-4, 4), y - 7 + rs.uniform(-6, 6), -28 - L)]
        plume(p.w, f"beard{i}", "head", P, 5.6 * H.s, B[i % 2], H.way(x * 0.05, -1, 0), SHAG, 5 * H.s)
    return H


MASK = [(-1.12, -0.5), (-1.1, 0.1), (-0.72, 0.42), (-0.4, 0.62), (-0.12, 1.12), (0.1, 1.06), (0.12, 0.66), (0.42, 0.44), (0.78, 0.3), (1.26, 0.34), (1.05, 0.02), (0.6, -0.22), (0.14, -0.48), (-0.3, -0.56), (-0.76, -0.86)]


CUT = [(-1.04, -0.24), (-0.6, 0.2), (0.0, 0.5), (0.6, 0.66), (1.0, 0.46), (1.04, 0.0), (0.84, -0.6), (0.36, -0.95), (-0.2, -0.98), (-0.72, -0.76)]        # an eye under a brow


def mane(p, F, H):
    kw = dict(flick=0.2, wild=0.55, sway=0.26, ridge=0.14, sharp=1.25, per=5, m=7, thick=4.5 * p.u); h = p.u
    # locks that stand from its crown and blow back
    S = [look([(0, CREAMDK), (0.4, a), (1, b)], shade=0.12) for a, b in ((CREAM, CREAMLT), ("#DDCDAE", CREAM))]
    rs = np.random.RandomState(17); T = (((384, 154), (362, 104)), ((394, 150), (392, 96)), ((406, 148), (422, 88)), ((416, 150), (450, 100)), ((426, 154), (476, 108)), ((436, 162), (492, 130)), ((444, 172), (506, 152)), ((450, 186), (500, 178)), ((456, 202), (508, 202)), ((460, 220), (502, 228)), ((462, 238), (504, 256)))
    for i, (r, t) in enumerate(T):
        for j, x in enumerate((-20, 0, 20) if i % 2 else (-10, 11)):
            a, b = np.array([1024 - r[0], r[1]], float), np.array([1024 - t[0], t[1]], float); e = (b - a) * (1 if x in (0, 11) else rs.uniform(0.7, 0.95)); n = np.array([-e[1], e[0]]) * rs.uniform(0.05, 0.16)
            plume(p.d, f"lock{i}_{j}", "head", [p.at(*(a - e * 0.35 + e * 1.35 * q + n * 4 * q * (1 - q)), (x + rs.uniform(-4, 4)) * (0.8 + 0.9 * q)) for q in np.linspace(0, 1, 5)], rs.uniform(8.5, 11.5) * p.u, S[(i + j) % 2], (1, -0.1, 0.4), SHAG, 7 * p.u, tilt=8 * (-1) ** i)
    rows = ((58, -174, 174, 14, 74, CREAMDK), (34, -160, 160, 16, 74, CREAM), (8, -124, 124, 13, 62, CREAM), (-16, -84, 84, 8, 50, CREAM), (-38, -46, 46, 5, 40, CREAMLT))
    for r, (y, a0, a1, n, L, c) in enumerate(rows):
        av.hood(F, H, f"cap{r}", ((y, a0, a1, n, L * h, 24 * h, 0.36, 0.5 - 0.12 * r, c),), (47, 62, 47), **kw)
    for r, (px, py, n, c) in enumerate(((436, 296, 8, CREAMDK), (424, 262, 8, CREAM), (412, 232, 7, CREAMDK))):
        p.fall(F, f"nape{r}", p.ring(1024 - px, py, py, 74, 76, 112, 248, 15), (0, 0.5, -1), n, 70, 26, c, "head", **kw)
    # and falls round the neck, the last hanging to a point over the breast
    for r, (px, f0, b0, rx, n, L, c, b) in enumerate(((452, 414, 372, 98, 17, (70, 80, 104, 80, 70), "#C4AB82", "body"), (448, 380, 340, 92, 16, (72, 84, 112, 84, 72), CREAMDK, "body"), (440, 344, 312, 84, 15, 84, CREAM, "head"), (432, 310, 282, 74, 14, 80, "#DCCBAA", "head"), (424, 278, 254, 66, 13, 74, CREAM, "head"))):
        g = 128 if r < 2 else 179.9
        p.fall(F, f"mane{r}", p.ring(1024 - px, f0, b0, rx, rx, -g, g, 33), (0, 0.05, -1), int(n * (0.75 if r < 2 else 1)), L if np.isscalar(L) else [L[0]] + list(L) + [L[-1]], 30, c, b, **{**kw, "flick": 0.14})


# ---- its rust, and the stone in it ---------------------------------------------------------------------------------------------
def rust(p, F):
    kw = dict(flick=0.1, wild=0.45, sway=0.16, ridge=0.09, sharp=1.1, per=4, m=6, thick=4 * p.u)
    for r, (px, f0, b0, rx, ry, n, L, c) in enumerate(((556, 636, 640, 92, 90, 14, 60, RUSTDK), (546, 596, 600, 106, 98, 15, 60, RUST), (532, 556, 560, 110, 98, 15, 58, RUSTDK), (516, 516, 522, 112, 94, 14, 58, RUST), (500, 478, 486, 116, 92, 14, 56, RUSTLT), (486, 446, 452, 118, 92, 13, 52, RUST))):
        p.fall(F, f"rust{r}", p.ring(1024 - px, f0, b0, rx, ry, -122 + 2 * r, 122 - 2 * r, 27), (0, 0.14, -1), n, L, 22, c, "body", **kw)
    # its back, dark as the wings and over the rust, down to the root of the tail
    for r, (px, py, R_, n, L, c, b) in enumerate(((604, 652, 66, 6, 62, WINGC, "tail"), (590, 606, 88, 7, 66, WINGDK, "body"), (576, 558, 98, 8, 66, WINGC, "body"), (560, 510, 104, 8, 66, GREYDK, "body"), (544, 462, 108, 8, 64, WINGC, "body"), (524, 416, 104, 8, 60, GREYDK, "body"), (508, 374, 96, 7, 58, WINGC, "body"))):
        p.fall(F, f"back{r}", p.ring(1024 - px + 22, py + 10, py, R_ + 8, R_ + 14, 96, 264, 21), (0, 0.4, -1), n, L, 26, c, b, **{**kw, "flick": 0.14})
    for s, b in ((1, "R"), (-1, "L")):                                                                      # the breeches, darker and longer below
        c, e, f = foot(p, s); hip, knee = p.at(1024 - 545, 560) + np.array([58 * s, 0, 0]) * p.u, p.at(1024 - 520, 640) + np.array([70 * s, 0, 0]) * p.u; low = c + UP * 116 * p.u
        for r, (t, R_, n, L, col) in enumerate(((1.78, 32, 9, 46, WINGC), (1.5, 44, 10, 52, RUSTDK), (1.16, 58, 11, 56, RUST), (0.8, 64, 11, 56, RUSTDK), (0.46, 66, 10, 54, RUST))):
            o = hip + (knee - hip) * t if t <= 1 else knee + (low - knee) * (t - 1)
            line = [p.d.out(o + np.array([math.sin(q) * R_, -math.cos(q) * R_, 0]) * p.u) for q in np.radians(np.linspace(-175, 175, 21))]
            p.fall(F, f"breech{b}{r}", line, (0.05 * s, 0.12, -1), n, L, 20, col, f"leg{b}", **kw)
    G = [look([(0, ROCKDK), (0.5, a), (1, b)], shade=0.25) for a, b in ((GREY, GREYLT), (GREYDK, GREY), (ROCKLT, "#8F8474"))]
    for i, (px, py, L, w, c) in enumerate(((588, 566, 52, 19, 0), (560, 578, 44, 16, 1), (612, 592, 56, 19, 1), (582, 606, 50, 18, 2), (604, 632, 58, 18, 0), (576, 644, 46, 15, 1), (622, 640, 60, 17, 1), (598, 672, 54, 15, 0), (546, 604, 26, 9, 2), (560, 640, 30, 10, 1))):     # hard grey feathers of stone at the near thigh, and its fellow
        for s, b in ((1, "R"), (-1, "L")):
            q = p.at(1024 - px, py, 128); q = q * (s, 1, 1); p.lock(F, f"chip{b}{i}", q, (0.05 * s, 0.25, -1), L, w, G[c], f"leg{b}", SLATE, flick=0.02, lift=0.3, thick=13, own=True)


def stones(p, F):
    """The collar of cracked rock at the root of its neck, the stones heaped on its shoulders and down its back."""
    k = p.k; u = p.u
    def put(n, px, py, x, r, seed, c, b="body", way=None, out=0.45):
        q, nr = F.near(p.d.out(p.at(1024 - px, py, x))); rock(k, n, q + nr * r[0] * out * u, np.array(r) * u, seed, c, b, p.d.out(np.array(way, float)))      # set in the skin, so that none hangs clear of it
    G = [look([(0, ROCKDK), (0.45, a), (1, b)], shade=0.3) for a, b in ((ROCKC, GREY), (GREYDK, ROCKC), (GREY, GREYLT))]
    for s in (1, -1):                                                                                       # the collar: slabs that run down from the shoulders to a point on the breast
        for i, (a, y0, z, L, w, t) in enumerate(((9, 0, 498, 62, 24, 0.12), (24, 0, 476, 66, 27, 0.32), (42, 0, 450, 66, 28, 0.45), (62, 0, 424, 62, 29, 0.55), (84, 0, 398, 58, 29, 0.6))):
            q = math.radians(a) * s; o = p.at(1024 - 470, z) + np.array([math.sin(q) * 122, -math.cos(q) * 104, 0]) * u; w_ = np.array([-t * s, -0.12, -1.0]); n = np.array([math.sin(q), -math.cos(q), 0.12])
            plume(p.d, f"collar{s}{i}", "body", [o - unit(*w_) * L * 0.4 * u, o + unit(*w_) * L * 0.25 * u + n * 7 * u, o + unit(*w_) * L * u + n * 3 * u], w * u, G[(i + (s > 0)) % 3], n, SLATE, 20 * u, 4)
        for i, (px, py, x, r, sd, c, wy) in enumerate(((484, 372, 88, (34, 30, 26), 11, ROCKC, (0.4, 0.4, 0.3)), (520, 336, 82, (36, 30, 26), 12, ROCKDK, (0.3, 1, 0.3)), (532, 380, 112, (32, 34, 22), 13, "#565751", (1, 0.5, 0.2)), (508, 300, 56, (26, 24, 28), 14, ROCKLT, (0.2, 0.3, 1)), (552, 316, 72, (30, 26, 24), 15, ROCKC, (0.5, 0.8, 0.8)), (562, 352, 100, (28, 26, 22), 16, ROCKDK, (0.8, 0.6, 0.2)))):
            put(f"stone{s}{i}", px, py, x * s, r, sd + (s < 0) * 20, c, way=(wy[0] * s, *wy[1:]), out=0.7)
    for i, (px, py, x, r, sd, c, wy) in enumerate(((540, 292, 6, (28, 26, 32), 41, ROCKLT, (0, 0.6, 1)), (576, 322, -26, (24, 24, 26), 42, ROCKC, (-0.3, 0.8, 0.8)), (588, 350, 24, (26, 24, 26), 43, ROCKLT, (0.3, 0.9, 0.6)), (604, 402, 0, (30, 26, 28), 44, ROCKC, (0, 1, 0.5)), (618, 456, 18, (24, 22, 24), 45, ROCKLT, (0.3, 1, 0.4)), (624, 500, -14, (24, 22, 24), 46, ROCKC, (-0.2, 1, 0.3)), (640, 552, 8, (22, 22, 24), 47, ROCKLT, (0, 1, 0.3)))):
        put(f"spine{i}", px, py, x, r, sd, c, way=wy)
    for i, (px, py, x, r, sd, c) in enumerate(((640, 606, 10, (24, 24, 22), 51, ROCKC), (656, 648, -8, (22, 24, 19), 52, ROCKLT), (678, 686, 6, (20, 22, 17), 53, ROCKC))):
        put(f"tailstone{i}", px, py, x, r, sd, c, "tail", (0, 1, 0.4))


# ---- wings and tail ------------------------------------------------------------------------------------------------------------
def wings(p):
    w = av.Wing(p.d, p.at(1024 - 520, 376) + np.array([78, 0, 0]) * p.u, p.u, sweep=10, lift=-2, cup=0.55, lean=0.12)
    Q = [look([(0, WINGDK), (0.5, a), (1, b)], heart=[(0, WINGDK), (1, WINGLT)], shade=0.25) for a, b in ((WINGC, WINGLT), ("#2C2C31", "#3D3D44"))]
    G = [look([(0, GREYDK), (0.4, a), (1, b)], heart=[(0, GREYDK), (0.8, GREYLT), (1, GREYLT)], shade=0.28) for a, b in ((GREY, GREYLT), ("#4C4F4B", "#666961"))]
    K = [look([(0, WINGDK), (0.5, a), (1, b)], shade=0.2) for a, b in ((WINGC, WINGLT), ("#2B2B30", WINGC))]
    w.row("quill", 11, [(14, -20, -98, 180, 46), (70, 24, -95, 260, 48), (132, 84, -92, 360, 50), (196, 140, -89, 470, 50), (236, 172, -86, 550, 50)], Q, FINGER, step=0.0011, bow=0.045, thick=0.012)
    w.row("first", 5, [(250, 184, -87, 606, 50), (272, 186, -83, 660, 50), (290, 178, -78, 664, 48), (306, 160, -73, 612, 46)], (G[0], G[1], G[0], G[1], G[0]), FINGER, step=0.0018, bow=0.06, thick=0.014)
    w.row("inner", 11, [(20, 4, -98, 110, 46), (94, 58, -94, 160, 48), (170, 130, -91, 214, 50), (232, 176, -86, 260, 50), (276, 176, -78, 270, 48)], K, ROUND, off=0.013, faces=(1,), thick=0.011)
    w.row("innertop", 9, [(16, 22, -98, 60, 44), (90, 84, -90, 84, 46), (164, 156, -86, 110, 48), (228, 192, -78, 134, 48), (264, 186, -68, 140, 44)], K[::-1], ROUND, off=0.02, faces=(1,), thick=0.011)
    w.row("slate", 10, [(20, 0, -98, 150, 54), (94, 54, -94, 210, 56), (170, 126, -91, 290, 58), (232, 174, -87, 372, 58), (276, 176, -80, 400, 54)], G, SLATE, off=0.0135, faces=(-1,), thick=0.015)
    w.row("slatemid", 9, [(18, 18, -98, 84, 54), (92, 78, -92, 122, 58), (166, 150, -88, 166, 60), (228, 192, -82, 214, 60), (270, 186, -74, 232, 54)], G[::-1], SLATE, off=0.0225, faces=(-1,), thick=0.015)
    w.row("slatetop", 7, [(16, 36, -96, 50, 50), (90, 100, -86, 66, 54), (164, 172, -80, 88, 56), (222, 206, -70, 112, 54), (258, 196, -60, 116, 46)], G, SLATE, off=0.031, faces=(-1,), thick=0.014)
    for i, (o, z, a, L, b) in enumerate(((300, 174, -70, 240, 46), (302, 184, -66, 150, 42))):                       # the slate seen at its leading edge from in front too
        w.feather(f"edge{i}", (o - 14, z), a, L, b, G[i], SLATE, off=0.024 + 0.008 * i, thick=0.014)
    w.arm("arm", [(-40, -30), (30, 30), (92, 78), (156, 146), (208, 192), (252, 208), (292, 182)], [54, 42, 34, 31, 29, 25, 8], GREYDK)


def tail(p):
    Q = [look([(0, WINGDK), (0.5, a), (1, b)], heart=[(0, WINGDK), (1, WINGLT)], shade=0.25) for a, b in ((WINGC, WINGLT), ("#2C2C31", "#3D3D44"))]
    for i, (t, x0, x1, w) in enumerate((((778, 872), 0, 0, 27), ((760, 880), 20, 44, 27), ((764, 878), -20, -44, 27), ((734, 876), 36, 84, 26), ((740, 874), -36, -84, 26), ((700, 862), 48, 118, 25), ((708, 862), -48, -118, 25))):
        a, b = np.array([1024 - 628, 628.0]), np.array([1024 - t[0], t[1]], float)
        plume(p.d, f"tail{i}", "tail", [p.at(*(a + (b - a) * q + np.array([6, 14]) * 4 * q * (1 - q)), x0 + (x1 - x0) * q) - np.array([0, 0, 0.002 * (i % 3)]) for q in np.linspace(0, 1, 6)], w * p.u, Q[i % 2], (0, 0.5, 0.8), FINGER, 13 * p.u, 5)
    for i, (t, x0, x1) in enumerate((((716, 772), 0, 0), ((700, 776), 24, 48), ((704, 776), -24, -48))):
        a, b = np.array([1024 - 612, 610.0]), np.array([1024 - t[0], t[1]], float)
        plume(p.d, f"tailtop{i}", "tail", [p.at(*(a + (b - a) * q), x0 + (x1 - x0) * q) + np.array([0, 0.012, 0.014]) for q in np.linspace(0, 1, 5)], 30 * p.u, Q[1 - i % 2], (0, 0.5, 0.8), ROUND, 13 * p.u, 5)


def skin(p, H):
    def f(P, D):
        x, px, py = p.seen(P); q = (P - H.o) @ H.M / H.s; hd = np.linalg.norm(q * (1, 0.86, 1), axis=1) < 62
        D = mix(D, TAN, hd * 0.55 * smoothstep(-6, -34, q[:, 2])); D = mix(D, CREAMLT, hd * 0.7 * smoothstep(14, 34, q[:, 2]))
        D = mix(D, BLACK, hd * smoothstep(-46, -56, q[:, 1]) * smoothstep(20, 10, q[:, 2]))                              # the bare black skin at the bill's root
        D = mix(D, WINGC, (~hd) * (py > 345) * smoothstep(14, 40, (1024 - 540) - px))
        return mix(D, RUSTDK, (~hd) * (py > 480) * smoothstep(600, 700, py) * 0.6)
    return f


def zaganul(src, out_path):
    k = Kit(src, coat="fur"); p = Picture(k, U, X0, GROUND, YAW)
    trunk(p); H = head(p)
    F = Fur(k, 0.0062, 4, seed=105)
    rust(p, F); mane(p, F, H); stones(p, F); wings(p); tail(p); bone(p); talons(p)
    m.build(k, skin(p, H), voxel=0.0062, smooth=4, band=0.008, wband=0.03)
    E = av.eye_places(k, H, (38, -34, 9), (0.8, -0.58, 0.08)); h = H.s
    def eye(u, v):
        D = np.tile(srgb("#EFE6CC"), (len(u), 1)); r = np.hypot(u, v + 0.08); D[r > 0.6] = srgb(RED); D[r > 0.92] = srgb("#7A1C20")
        D[np.hypot(u + 0.06, v + 0.1) < 0.27] = srgb(INK); D[np.hypot(u + 0.2, v - 0.06) < 0.1] = 1.0
        return D
    def lay(s):
        for g, (c, n) in zip((1, -1), E):
            k.decal(c, n, (43 * h, 31 * h), BLACK, eps=0.0024, rings=10, segs=72, outline=polygon([(a * g, b) for a, b in (MASK if g > 0 else MASK[::-1])]))
        av.lay_eyes(k, s, E, (17 * h, 16 * h), CUT, eye, "#3A3836", INK if s in ("Open", "Fierce") else CREAMLT, rimwide=1.14, shut=1.1, line=0.18, rings=24, segs=72)
    k.eye_states(lay)
    k.export(out_path)


if __name__ == "__main__":
    zaganul(*args())
