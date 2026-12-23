# Fluieras, the dancing flute (Carpathia No. 10221), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/fluieras.py -- <the export's Fluieras.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10221-Fluieras.jpg) and its brief (CP-dex-4b-towns-more, "221. Fluieras: a dancing
# flute"): a shepherd's flute cut from a crooked branch of elder, which has got up to dance to its own tune. The stick is pale
# barked wood with its grain in it, bent like a reed, open and split at the foot, with its row of finger holes and two bands of
# burnt zigzags as the shepherds make them. Near the top is its face: two dark eyes under brows of elder leaves and a round
# mouth pushed out to blow. It wears a shepherd's green felt hat, pushed back, with a leaf for a feather; its arms and legs are
# living twigs, bark at the root and green at the ends, with leaves for fingertips and small cloven hooves of pale horn.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, smoothstep, spline, outward, sibling, args

c_ = sibling("clopotel")
fr, u_, v_, m, mix, flat, noise = c_.fr, c_.u_, c_.v_, c_.m, c_.mix, c_.flat, c_.noise
TOWARD, RIGHT, UP, Place = c_.TOWARD, c_.RIGHT, c_.UP, c_.Place

WOOD, WOODLT, WOODDK, GRAIN, BURNT, HOLE, HOLELT = "#EADCBE", "#F8EFDA", "#C9B08C", "#A88D68", "#7A4E2C", "#2E1B12", "#8A6444"
BARK, BARKLT, BARKDK, SPRIG, HORN, HORNDK = "#96795A", "#B69B77", "#6B513A", "#88964F", "#EFE2C4", "#B79F7C"
FELT, FELTLT, FELTDK, BANDS, LEAF, LEAFLT, LEAFDK, INK = "#4C6B48", "#6B875C", "#33493A", "#26352B", "#86A84C", "#A9C468", "#56763A", "#2A1A12"
AT = Place(540, 935, 0.00147); U = AT.U
W1, W2 = noise(5, 0.13, 0.05), noise(9, 0.2, 0.08)
way_ = lambda v: np.asarray(v, float) / np.linalg.norm(v)


# ==== the stick: every place on it is an angle round it (90 faces the front camera, 0 the picture's right) and a height =============
PATH = spline([(557, 194, -4, 50), (549, 240, -2, 59), (538, 296, 0, 68), (524, 344, 2, 69), (508, 396, 2, 62), (497, 456, 2, 60), (493, 520, 2, 59), (497, 590, 3, 60), (508, 660, 7, 61), (524, 720, 18, 62), (544, 770, 42, 62), (568, 816, 74, 63)], per=8)


def girdle(y):
    """The middle, the breadth and the two ways across the stick at heights y of the picture."""
    y = np.asarray(y, float).ravel(); f = lambda v: np.stack([np.interp(v, PATH[:, 1], PATH[:, i]) for i in (0, 2, 3)], 1); a = f(y); C = np.stack([AT(q[0], v, q[1]) for q, v in zip(a, y)]); h = 9.0; A, B = f(y - h), f(y + h); lo, hi = np.clip(y - h, PATH[0, 1], PATH[-1, 1]), np.clip(y + h, PATH[0, 1], PATH[-1, 1])
    T = np.stack([AT(q[0], v, q[1]) for q, v in zip(B, hi)]) - np.stack([AT(q[0], v, q[1]) for q, v in zip(A, lo)]); T /= np.linalg.norm(T, axis=1, keepdims=True); E1 = RIGHT - T * (T @ RIGHT)[:, None]; E1 /= np.linalg.norm(E1, axis=1, keepdims=True); E2 = np.cross(E1, T); E2 *= np.sign((E2 @ TOWARD))[:, None]; return C, a[:, 2], E1, E2, T


def on(th, y, lift=0.0):
    """Places on the wood at angles th (degrees) and heights y."""
    th, y = np.broadcast_arrays(np.asarray(th, float), np.asarray(y, float)); s = th.shape; C, r, E1, E2, T = girdle(y); a = np.radians(th.ravel()); d = E1 * np.cos(a)[:, None] + E2 * np.sin(a)[:, None]
    g = 1 + 0.045 * W1(np.cos(a) * 0.5 + y.ravel() * 0.006, np.sin(a) * 0.5) + 0.007 * W2(np.cos(a) * 1.4, np.sin(a) * 1.4 + y.ravel() * 0.002)
    return (C + d * (r * g * U)[:, None] + d * lift).reshape(s + (3,))


def sway(P):
    """The upper stick leans with the head's bone, and all of its face and its hat go alike."""
    w = 0.5 * smoothstep(470, 372, AT.back(P)[1]); return {"head": w, "body": 1 - w}


def add_stick(k):
    n, q = 96, 84; y = np.linspace(196, 815, n); th = np.linspace(0, 360, q, endpoint=False); Y, TH = np.meshgrid(y, th, indexing="ij"); a = np.radians(TH)
    bite = sum(d * smoothstep(w, w * 0.25, np.abs((TH - c + 180) % 360 - 180)) for c, w, d in ((58, 9, 30), (118, 8, 38), (205, 12, 20), (300, 10, 24))) + 3 * W2(np.cos(a) * 1.8, np.sin(a) * 1.8); Y2 = Y - bite * smoothstep(730, 815, Y); R = on(TH, Y2)
    g = W1(np.cos(a) * 2.6, np.sin(a) * 2.6 + Y * 0.0014); C = mix(flat(WOOD, n * q), WOODLT, (smoothstep(0.0, 0.7, g) * 0.6).ravel()); C = mix(C, WOODDK, (smoothstep(0.25, 0.8, -g) * 0.4).ravel()); C = mix(C, WOODDK, (smoothstep(770, 815, Y) * 0.55 + smoothstep(240, 205, Y) * 0.5).ravel())
    fr.pipe(k, "stick", R, C.reshape(n, q, 3), "body", share=sway, within="#7A5A40", deep=0.24, thick=13 * U, surface="leaf", steps=7, inner=0.8); return m.tree_of((R.reshape(-1, 3), [[i * q + j, i * q + (j + 1) % q, (i + 1) * q + (j + 1) % q, (i + 1) * q + j] for i in range(n - 1) for j in range(q)]))


def strip(k, name, L, half, colour, lift=0.0017, per=3, closed=False, surface="leaf", raw=False):
    """A burnt or scratched line along places (angle, height) of the stick."""
    Q = np.asarray(L, float) if raw else spline([(a, b, 0) for a, b in L], per=per)[:, :2]; P = on(Q[:, 0], Q[:, 1]); d = np.gradient(P, axis=0) if not closed else np.roll(P, -1, 0) - np.roll(P, 1, 0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); C, _, E1, E2, _ = girdle(Q[:, 1]); N = P - C; N /= np.linalg.norm(N, axis=1, keepdims=True); S = np.cross(N, d); h = np.interp(np.linspace(0, 1, len(Q)), np.linspace(0, 1, len(np.atleast_1d(half))), np.atleast_1d(half)) * U
    G = P[:, None] + S[:, None] * (h[:, None] * np.linspace(-1, 1, 3)[None])[..., None] + N[:, None] * lift; n = len(Q); V = G.reshape(-1, 3); F = [[i * 3 + j, ((i + 1) % n) * 3 + j, ((i + 1) % n) * 3 + j + 1, i * 3 + j + 1] for i in range(n if closed else n - 1) for j in range(2)]
    f = F[len(F) // 2]; F = F if np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) @ N[(len(F) // 2) // 2] > 0 else [g[::-1] for g in F]; m.tint(k, name, (V, F), flat(colour, len(V)), "body", share=sway, surface=surface)


def disc(k, name, c, r, colour, lift=0.0018, shape=None, rings=4, n=30):
    """A patch on the stick round a place (angle, height), r its half sizes in pixels, or cut to shape (pixels from its middle)."""
    q = np.asarray(shape, float) if shape is not None else c_.oval((0, 0), r, n); rad = float(girdle([c[1]])[1][0]); f = np.linspace(0, 1, rings + 1)[1:]; L = np.vstack([[[0, 0]]] + [q * t for t in f]); V = on(c[0] - np.degrees(L[:, 0] / rad), c[1] + L[:, 1], lift); n = len(q); F = [[0, 1 + j, 1 + (j + 1) % n] for j in range(n)] + [[1 + i * n + j, 1 + (i + 1) * n + j, 1 + (i + 1) * n + (j + 1) % n, 1 + i * n + (j + 1) % n] for i in range(rings - 1) for j in range(n)]
    o = girdle([c[1]])[0][0]; F = F if np.cross(V[F[0][1]] - V[0], V[F[0][2]] - V[0]) @ (V[0] - o) > 0 else [g[::-1] for g in F]; m.tint(k, name, (V, F), colour if not isinstance(colour, str) else flat(colour, len(V)), "body", share=sway, surface="leaf")


def add_marks(k):
    for b, (y, n, amp) in enumerate(((446, 6, 14), (744, 6, 13))):                                       # the two burnt bands
        for r, d in enumerate((-13, 13)):
            Z = [(360 * i / (2 * n) + 360 * j / (2 * n * 5), y + d + amp * (1 if i % 2 else -1) * (1 - 2 * j / 5)) for i in range(2 * n) for j in range(5)]; strip(k, f"zig{b}{r}", Z, 5.4, BURNT, closed=True, raw=True)
        for i in range(n):
            for r, (dy, s, o) in enumerate(((-33, 1, 0.5), (33, -1, 0.0))):
                disc(k, f"tooth{b}{i}{r}", (360 * (i + o) / n + 360 / (2 * n) * 0, y + dy), None, BURNT, shape=[(-15, -7 * s), (0, -7 * s), (15, -7 * s), (7, 1 * s), (0, 8 * s), (-7, 1 * s)], rings=2)
    for i, (th, y, r) in enumerate(((66, 508, 13), (68, 553, 14), (66, 596, 11.5), (64, 638, 13.5), (62, 681, 13.5), (266, 560, 14))):       # five for the fingers, one for the thumb
        disc(k, f"burn{i}", (th, y), (r * 1.32, r * 1.5), WOODDK, lift=0.0010); disc(k, f"hole{i}", (th, y), (r, r * 1.2), HOLE, lift=0.0019); disc(k, f"wall{i}", (th - 5, y + 2), None, HOLELT, lift=0.0026, shape=[(r * 0.55 * math.cos(t) + 1, r * 1.0 * math.sin(t)) for t in np.linspace(-1.1, 1.1, 8)] + [(r * 0.2 * math.cos(t) + 1, r * 0.8 * math.sin(t)) for t in np.linspace(1.1, -1.1, 6)], rings=2)
    for i, (th, y0, y1, w) in enumerate(((112, 500, 590, 2.4), (128, 470, 560, 2.2), (96, 610, 690, 2.4), (40, 560, 680, 2.6), (150, 600, 700, 2.6), (20, 370, 410, 2.4), (100, 382, 414, 2.0), (215, 480, 620, 2.8), (240, 610, 700, 2.6), (290, 480, 540, 2.4), (300, 590, 690, 2.8), (330, 490, 600, 2.6), (200, 300, 400, 2.6), (262, 270, 390, 2.8), (315, 290, 400, 2.6), (182, 490, 560, 2.4))):      # its grain
        strip(k, f"grain{i}", [(th, y0), (th + 3, y0 * 0.6 + y1 * 0.4), (th - 1, y0 * 0.25 + y1 * 0.75), (th + 2, y1)], [0.4, w, w, 0.4], GRAIN, lift=0.0011)


# ==== leaves, twigs ================================================================================================================
def leaf(k, name, pts, w, bone, face=TOWARD, share=None, cup=0.25, tone=LEAF):
    def col(A, B):
        C = mix(flat(tone, A.size), LEAFLT, smoothstep(0.2, 0.9, B) * 0.55); C = mix(C, LEAFDK, smoothstep(0.16, 0.04, np.abs(B)) * 0.9); return mix(C, LEAFDK, smoothstep(0.25, 0.0, A) * 0.5)
    v_.petal(k, AT, name, pts, face, w, col, bone, share=share, cup=cup, thick=5.0, lining=LEAFDK, na=11, nb=7, under=0.6)


def twigs(k, name, S, bone, green, seed=0.0):
    """Twigs melted into one: bark, and green where green(px, py) says, streaked along."""
    P, F = m.melt(k, [tube(AT.line(L), np.array(r) * U, seg=14, per=6) if not isinstance(L, tuple) else ell(AT(*L), np.array(r) * U, sub=2) for L, r in S], 0.0056, 2); px, py, t = AT.back(P); n = W1(px * 0.03 + seed, py * 0.008 + t * 0.02); C = mix(flat(BARK, len(P)), BARKLT, smoothstep(0.0, 0.6, n) * 0.8); C = mix(C, BARKDK, smoothstep(0.15, 0.7, -n) * 0.75); C = mix(C, SPRIG, green(px, py)); m.tint(k, name, (P, F), C, bone, surface="leaf"); return P


def add_arms(k):
    twigs(k, "armL", [([(478, 512, 34), (446, 530, 38), (412, 566, 42), (384, 594, 46), (380, 632, 50), (366, 664, 54)], [16, 16, 14, 13.5, 13, 14]), ([(368, 660, 54), (344, 664, 58), (326, 660, 62)], [11, 8.5, 6.5]), ([(364, 664, 54), (350, 690, 58), (342, 710, 60)], [10, 8.5, 6.5]), ([(368, 664, 54), (366, 694, 60), (366, 716, 62)], [10, 8.5, 6.5]), ([(372, 656, 52), (390, 676, 50), (392, 694, 50)], [10, 8, 6]), ([(394, 584, 44), (370, 580, 48), (354, 576, 50)], [9, 8, 9.5]), ([(396, 580, 44), (408, 598, 48), (406, 616, 50)], [8, 6.5, 5]), ([(424, 552, 42), (414, 538, 46), (404, 532, 48)], [8, 6.5, 5])], "armL", lambda x, y: smoothstep(628, 668, y) * 0.95)
    for i, (L, w) in enumerate((([(330, 660, 62), (306, 652, 66), (276, 650, 66)], 17), ([(344, 706, 60), (330, 728, 64), (322, 752, 64)], 15), ([(366, 712, 62), (366, 736, 66), (372, 766, 66)], 17), ([(406, 612, 50), (398, 630, 54), (402, 652, 54)], 13), ([(408, 534, 48), (388, 526, 52), (366, 530, 52)], 13))):
        leaf(k, f"leafL{i}", L, w, "armL", face=TOWARD + UP * 0.15)
    twigs(k, "armR", [([(530, 526, 4), (572, 544, 10), (606, 560, 18), (632, 548, 26), (650, 514, 32), (668, 484, 36)], [16, 16, 14.5, 14, 13, 14]), ([(668, 484, 36), (654, 464, 40), (648, 444, 42)], [10.5, 8, 6.5]), ([(670, 480, 36), (680, 450, 40), (684, 424, 42)], [10.5, 8, 6.5]), ([(672, 482, 36), (696, 462, 40), (716, 448, 42)], [10.5, 8, 6.5]), ([(670, 486, 36), (694, 488, 42), (712, 484, 44)], [10, 8, 6.5]), ([(640, 536, 28), (632, 518, 32), (632, 504, 34)], [8, 6.5, 5]), ([(600, 556, 16), (606, 572, 22), (608, 580, 24)], [8, 6.5, 5])], "armR", lambda x, y: smoothstep(520, 486, y) * 0.95)
    for i, (L, w) in enumerate((([(684, 430, 42), (676, 406, 46), (668, 376, 46)], 16), ([(684, 432, 42), (698, 412, 46), (706, 386, 44)], 14), ([(712, 450, 42), (734, 442, 46), (758, 448, 46)], 15), ([(708, 484, 44), (730, 478, 48), (756, 488, 48)], 16), ([(632, 508, 34), (624, 490, 38), (630, 468, 38)], 12), ([(606, 574, 24), (618, 590, 28), (616, 610, 28)], 12))):
        leaf(k, f"leafR{i}", L, w, "armR", face=TOWARD + UP * 0.15)


def add_legs(k):
    for bone, L, r, h, s in (("legL", [(494, 700, 26), (466, 734, 42), (444, 776, 50), (446, 806, 46), (472, 836, 34), (474, 866, 30), (458, 896, 36)], [20, 20, 17, 16, 14, 13, 14], (452, 0, 40), -0.35), ("legR", [(556, 744, -14), (586, 786, -16), (608, 826, -6), (612, 854, 0), (592, 878, -4), (590, 892, 0), (600, 902, 6)], [18, 18, 16, 15, 14, 13, 14], (606, 0, 10), 0.3)):
        knot = (L[2][0] - 4, L[2][1] + 4, L[2][2] + 4); twigs(k, bone, [(L, r), (knot, 18)], bone, lambda x, y: smoothstep(868, 900, y) * 0.8, seed=len(bone) + s)
        o = AT(h[0], 935, h[2]); f = way_(TOWARD + RIGHT * s); q = np.cross(f, UP); S = []
        for w in (-1, 1):                                                                                 # a cloven hoof
            b = o + q * w * 12 * U; V, F = tube([b - f * 4 * U + UP * 40 * U, b + f * 4 * U + UP * 22 * U, b + f * 12 * U + UP * 4 * U], np.array([9, 13, 15]) * U, seg=16, per=5); V[:, 2] = np.maximum(V[:, 2], 0.0); m.tint(k, f"hoof{bone}{w}", (V, F), mix(flat(HORN, len(V)), HORNDK, smoothstep(12, 0, V[:, 2] / U) * 0.7 + smoothstep(6, 1, np.abs((V - o) @ q) / U) * 0.8), bone, surface="shell")


# ==== the hat ======================================================================================================================
def add_hat(k):
    up = way_(UP + RIGHT * 0.38 - TOWARD * 0.10); e1 = way_(RIGHT - up * (up @ RIGHT)); e2 = np.cross(up, e1); e2 = e2 if e2 @ TOWARD > 0 else -e2; o = AT(562, 212, -6); q = 72; a = np.linspace(0, 2 * math.pi, q, endpoint=False)
    L = spline([(52, -3, 0), (84, -7, 0), (108, -8, 0), (113, -3, 0), (108, 1, 0), (86, 3, 0), (71, 8, 0), (68, 20, 0), (66, 32, 0), (64, 52, 0), (58, 74, 0), (46, 88, 0), (30, 92, 0), (14, 88, 0), (0, 85, 0)], per=4)[:, :2]; R, A = np.meshgrid(L[:, 0], a, indexing="xy"); H = np.tile(L[:, 1], (q, 1)); c, s = np.cos(A), np.sin(A)
    out = smoothstep(68, 112, R); H = H + out * (R - 68) * (0.20 * s * -1 + 0.16 * np.cos(2 * A) - 0.06) ; top = smoothstep(36, 88, H) * (R < 70); R2 = R * (1 - top * 0.20 * np.exp(-((np.abs(s) * 1.0 - 0.72) / 0.3) ** 2) * (np.abs(c) < 0.98)); H = H - top * 15 * np.exp(-((R * c) / 17) ** 2) * smoothstep(62, 20, R)
    P = o + (e1 * (R2 * c)[..., None] + e2 * (R2 * s * 0.92)[..., None] + up * H[..., None]) * U; g = W1(P[..., 0] * 5, P[..., 2] * 5 + P[..., 1] * 3); C = mix(flat(FELT, g.size), FELTLT, (smoothstep(0.0, 0.7, g) * 0.5 + 0.4 * smoothstep(60, 84, H) * (R > 24)).ravel()); C = mix(C, FELTDK, (smoothstep(0.1, 0.7, -g) * 0.5).ravel()); h0 = np.tile(L[:, 1], (q, 1)); r0 = np.tile(L[:, 0], (q, 1)); C = mix(C, FELTDK, ((np.arange(len(L)) < 9)[None] * np.ones((q, 1)) * 0.9).ravel()); C = mix(C, BANDS, (smoothstep(8, 11, h0) * smoothstep(31, 28, h0) * (r0 < 72)).ravel())
    fr.grid(k, "hat", P, C, "body", share=sway, surface="cloth", out=o + up * 30 * U, closed=True)
    leaf(k, "plume", [(612, 206, 44), (644, 184, 52), (672, 164, 50), (704, 154, 44)], 21, "body", share=sway); leaf(k, "plume2", [(614, 208, 42), (630, 178, 48), (640, 148, 46)], 13, "body", share=sway, tone=LEAFDK)


# ==== its face =====================================================================================================================
def eye(u, v):
    C = np.tile(srgb("#2E1B13"), (len(u), 1)); C[((u - 0.05) / 0.6) ** 2 + ((v + 0.52) / 0.34) ** 2 < 1] = srgb("#7B4A2C"); C[((u + 0.28) / 0.36) ** 2 + ((v - 0.40) / 0.34) ** 2 < 1] = (1, 1, 1); C[((u - 0.36) / 0.16) ** 2 + ((v + 0.3) / 0.15) ** 2 < 1] = srgb("#F2E6D0"); return C


EYES = ((499, 291), (571, 299))


def add_face(k, tree):
    way = way_(TOWARD - RIGHT * 0.34 - UP * 0.02); e1 = way_(np.cross(UP, way)); e2 = np.cross(way, e1); p = u_.cast(tree, AT(517, 348, 0) + way * 300 * U, -way); a = np.linspace(0, 2 * math.pi, 28, endpoint=False)
    R = np.array([[p + way * d * U + (e1 * math.cos(t) + e2 * math.sin(t)) * r * U for t in a] for d, r in ((-8, 34), (2, 30), (10, 23), (20, 20.5), (28, 22.5), (33, 25), (36, 24.5))]); C = np.tile(srgb(WOOD), (len(R), 28, 1)); C[2:4] = srgb("#DCC8A4"); C[4:] = srgb(WOODLT); C[-1] = srgb("#D9BE98")
    fr.pipe(k, "mouth", R, C, "body", share=sway, within=HOLE, deep=0.7, thick=9 * U, surface="leaf", steps=4)
    for i, (L, w) in enumerate((([(470, 326), (462, 344), (468, 366)], [1, 4, 1]), ([(536, 330), (548, 340), (552, 356)], [1, 3.6, 1]), ([(516, 386), (530, 390), (544, 383)], [1, 3.6, 1]), ([(590, 342), (582, 366), (562, 378)], [1, 3.6, 1]))):    # the creases of its blowing
        c_.brush(k, tree, AT, f"crease{i}", L, w, GRAIN, "body", share=sway, lift=0.0016)
    def deep(x, y):                                                                                       # how far forward the wood stands at a place of the picture
        w, r = np.interp(y, PATH[:, 1], PATH[:, 0]), np.interp(y, PATH[:, 1], PATH[:, 3]); h = u_.cast(tree, AT(np.clip(x, w - r * 0.86, w + r * 0.86), y, 0) + TOWARD * 300 * U, -TOWARD); return float(np.ravel(AT.back(h)[2])[0])
    for i, (x, y, s) in enumerate(((500, 262, -1), (576, 268, 1))):                                    # brows of leaves
        F = lambda a, b, d, x=x, y=y, s=s: (x + s * a, y + b, deep(x + s * a, y + b) + d)
        for j, (L, w) in enumerate((([(-22, -6, 7), (-6, -10, 11), (14, -5, 9)], 12), ([(0, -6, 10), (22, 0, 15), (42, 14, 12)], 13), ([(8, -6, 9), (24, -20, 13), (32, -40, 11)], 11))):
            leaf(k, f"brow{i}{j}", [F(*q) for q in L], w, "body", share=sway, cup=0.15, tone=LEAF if j != 2 else "#749441")


def fluieras(src, out):
    k = Kit(src, coat="leaf"); tree = add_stick(k); add_marks(k); add_arms(k); add_legs(k); add_hat(k); add_face(k, tree); u_.build(k, None); c_.round_eyes(k, tree, AT, EYES, (19, 25), eye, WOOD, INK, "body", line=0.17, share=sway, rim=WOODLT, wide=1.25); k.export(out)


if __name__ == "__main__":
    fluieras(*args())
