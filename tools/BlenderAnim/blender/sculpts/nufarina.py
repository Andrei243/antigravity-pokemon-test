# Nufarina, the lady of the water lily (Carpathia No. 10157), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/nufarina.py -- <the export's Nufarina.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10157-Nufarina.jpg) and its brief (CP-dex-4, "157. Nufarina"): a slim
# green lady grown out of an open water lily on its pads. A lily bud, half opened, sits on her brow for a hat, held in green
# sepals; under it a small pale face with closed eyes. Leaves at her shoulders, a bodice of two leaves crossed, a skirt of
# leaves at a waist no thicker than a stem, and under it the stem itself, twisted, going down into the flower. One hand at
# her chin, the other held out, with leaves of their own, a tendril curled beside her; a blue dragonfly rests on a petal.
#
# In the spirits' frame of valvoara.py. The pads stand on the root and never move; the flower and the stem's foot sway a
# little with the gown's bone, the rest goes with her body.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, smoothstep, unit, spline, outward, sibling, args

v_ = sibling("valvoara")
u_, m, ramp, mix, flat = v_.u_, v_.m, v_.ramp, v_.mix, v_.flat
TOWARD, RIGHT, UP = v_.TOWARD, v_.RIGHT, v_.UP
Bunch = sibling("cerbel").Bunch

SKIN, BLUSH, INK, LIP = "#F6E6DF", "#F2B0A6", "#3E3A2C", "#B8645C"
STEM, STEMLT, STEMDK = "#8DB067", "#A9C684", "#668A48"
LEAF, LEAFLT, LEAFDK = "#8FA548", "#A8BB5E", "#5E7430"
WHITE, ROSE, PINK, LILAC = "#F5ECEB", "#F0BCBB", "#E9999F", "#D9C2CC"
PAD, PADLT, PADDK = "#5F9148", "#7DAA5C", "#3F6E34"
AT = v_.Place(503, 905, 0.00115, 0.0)
MID = (517, 0)                                                                                                   # where the flower stands across the picture
ringway = lambda a: RIGHT * math.sin(a) + TOWARD * math.cos(a)
sway = lambda q: (lambda P: {"gown": np.full(len(P), q), "root": np.full(len(P), 1 - q)})


def veined(a, b, light, mid, dark, n=15, k=0.35):
    C = mix(flat(light, len(a)), mid, smoothstep(-0.15, 0.35, b) * 0.6); return mix(C, dark, np.maximum(np.maximum(smoothstep(0.11, 0.02, np.abs(b)) * 0.9, smoothstep(0.86, 0.97, np.abs(b)) * 0.8), smoothstep(0.3, 0.08, np.abs(np.sin((a - np.abs(b) * 0.25) * n))) * k))


# ---- the flower and its pads -------------------------------------------------------------------------------------------------------
def add_pads(k, at):
    U = at.U; o = np.array(at(*MID, 0)); o = np.array([o[0], o[1], 0.0])
    for i, (a, r, R, z, cut) in enumerate(((92, 220, 178, 9, 25), (-90, 222, 178, 9, 325), (6, 96, 140, 7, 12), (-52, 138, 122, 2, 318), (56, 140, 120, 3, 50), (180, 104, 140, 7, 184), (130, 140, 122, 2, 140), (-130, 140, 122, 3, 226))):
        c = o + ringway(math.radians(a)) * r * U + UP * z * U; n = 54; th = np.linspace(0, 2 * math.pi, n, endpoint=False); q = np.array([0.0, 0.35, 0.72, 0.93, 1.0]); T, Q = np.meshgrid(th, q, indexing="ij")
        w = np.exp(-((np.degrees(T) - cut + 180) % 360 - 180) ** 2 / 60.0); X = Q * (1 + 0.018 * np.sin(5 * T + i)) * (1 - 0.6 * w * Q); h = 5 + 9 * smoothstep(0.86, 1.0, Q) + 3 * np.sin(3 * T + i) * Q
        P = c + (np.sin(T) * X * R * U)[..., None] * RIGHT + (np.cos(T) * X * R * U)[..., None] * TOWARD + (h * U)[..., None] * UP
        d, x = (P - o) @ TOWARD / U, (P - o) @ RIGHT / U; edge = 238 * np.sqrt(np.clip(1 - (x / 412) ** 2, 0, 1))       # the raft is a low mound that falls to the front and to the back: lying flat, the game's outline blackens it
        P = P + UP * (np.maximum(0.25 * (edge - np.abs(d)), 0) * U)[..., None]
        C = mix(flat(PAD, n * 5), PADLT, smoothstep(0.8, 1.0, np.cos(9 * T.ravel())) * smoothstep(0.98, 0.5, Q.ravel()) * 0.75); C = mix(C, PADDK, smoothstep(0.88, 1, Q.ravel()) * 0.7)
        low = P[:, -1] - UP * 11 * U; V = np.vstack([P.reshape(-1, 3), low, (P[:, 0].mean(0) - UP * 10 * U)[None]]); K = np.vstack([C, flat(PADDK, n + 1)]); j = np.arange(n); jj = (j + 1) % n; F = []
        for b in range(1, 4):
            F += np.stack([j * 5 + b, jj * 5 + b, jj * 5 + b + 1, j * 5 + b + 1], 1).tolist()
        F += [[0, y * 5 + 1, x * 5 + 1] for x, y in zip(j, jj)] + np.stack([j * 5 + 4, jj * 5 + 4, n * 5 + jj, n * 5 + j], 1).tolist() + [[n * 6, n * 5 + x, n * 5 + y] for x, y in zip(j, jj)]
        F = [f if f[0] else [0] + f[1:] for f in F]; V[np.arange(n) * 5] = V[0]; m.tint(k, f"pad{i}", outward((V, F)), K, "root", surface="leaf")


TIPS = {}


def add_lily(k, at):
    U = at.U; o = np.array(at(*MID, 0)); o = np.array([o[0], o[1], 0.0])
    #        count, first, reach, height of the tip, half breadth, height of the foot, rosiness, how it curls in at the tip
    ROWS = ((9, 0, 318, 122, 54, 66, 0.0, 0.1), (9, 20, 284, 204, 52, 76, 0.12, 0.16), (8, 2, 214, 256, 50, 84, 0.45, 0.2), (7, 24, 142, 272, 42, 92, 0.8, 0.22))
    for j, (n, a0, r, h, w, foot, rosy, turn) in enumerate(ROWS):
        rs = np.random.RandomState(j + 3)
        for i in range(n):
            a = math.radians(a0 + 360 * i / n + rs.uniform(-4, 4)); d = ringway(a); g = rs.uniform(0.95, 1.05); q = 1.0
            if j >= 2 and math.cos(a) > 0.5:                                                                     # those before her lie lower, so that the stem is seen
                q = 0.62
            H = h * q * g; R = r * g * (1.08 if q < 1 else 1.0); P = [o + d * x * R * U + UP * (foot + (H - foot) * y) * U for x, y in ((0.1, 0.0), (0.36, 0.1), (0.66, 0.4), (0.9, 0.78), (1.0 - turn * 0.2, 1.0))]
            def tone(a_, b_, rosy=rosy):
                C = mix(flat(WHITE, len(a_)), PINK, smoothstep(0.75, 0.1, a_) * (0.25 + 0.75 * rosy)); C = mix(C, ROSE, rosy * smoothstep(1.0, 0.6, a_) * 0.5 + 0.18 * smoothstep(0.35, 0.05, np.abs(np.sin(b_ * 7))) * smoothstep(0.95, 0.6, a_)); return mix(C, ROSE, smoothstep(0.8, 1.0, np.abs(b_)) * 0.25 + smoothstep(0.1, 0.02, np.abs(b_)) * 0.3)
            v_.petal(k, at, f"petal{j}_{i}", None, UP * 0.8 - d * 0.6, w * g, tone, "gown", share=sway(0.45), points=P, prof=((0, 0.4), (0.3, 0.82), (0.58, 1.0), (0.8, 0.82), (0.93, 0.4), (1, 0.05)), cup=0.3, na=13, nb=9, thick=9, lining="#EFD3D8", step=(3, 2), surface="skin", under=0.75); TIPS[j, i] = P[-1]
    for i in range(9):                                                                                            # its green sepals under the petals
        a = math.radians(20 + 40 * i); d = ringway(a); P = [o + d * x * U + UP * z * U for x, z in ((60, 62), (150, 58), (230, 60), (286, 72))]
        v_.petal(k, at, f"under{i}", None, UP * 0.9 - d * 0.3, 34, lambda a_, b_: veined(a_, b_, LEAFLT, LEAF, LEAFDK), "gown", share=sway(0.3), points=P, cup=0.15, na=10, nb=7, thick=5, lining=LEAFDK, step=(3, 4))


# ---- she herself -------------------------------------------------------------------------------------------------------------------
def leaf_ring(k, at, name, LL, face_out=0.75, bone="body", share=None, n=13):
    """Leaves that spring from her all round: (degrees, [(out, py)...] along it, half breadth, 0 or 1 for its tone, sideways bow)."""
    for i, (th, L, w, c, s) in enumerate(LL):
        a = math.radians(th); d = ringway(a); e = ringway(a + math.pi / 2); O = lambda py: np.array(at(np.interp(py, [330, 430, 560], [500, 494, 496]), py, 0)); q = np.linspace(0, 1, len(L))
        P = [O(y) + d * r * at.U + e * s * t * t * at.U for (r, y), t in zip(L, q)]
        v_.petal(k, at, f"{name}{i}", None, d * face_out + UP * 0.7, w, lambda a_, b_, c=c: veined(a_, b_, LEAFLT if c else LEAF, LEAF, LEAFDK), bone, share=share, points=P, prof=((0, 0.34), (0.25, 0.8), (0.5, 1.0), (0.75, 0.72), (0.92, 0.25), (1, 0.03)), cup=-0.2, na=n, nb=9, thick=5, lining=LEAFDK, step=(3, 4))


def add_trunk(k, at):
    v_.body(k, at, "trunk", ((517, 296, -6, 9, 9, 9), (514, 318, -4, 9.5, 10, 10), (509, 334, -2, 22, 14, 14), (505, 346, 0, 32, 19, 18), (501, 368, 2, 30, 24, 20), (497, 396, 2, 24, 20, 18), (495, 424, 1, 18, 15, 15), (493, 446, 0, 25, 21, 21), (491, 480, 0, 30, 27, 27), (489, 510, 0, 27, 25, 25)), STEM, surface="skin", per=7)
    # the stem below her skirt, twisted, its foot in the flower
    U = at.U; P = spline(at.line([(490, 470, 0), (485, 520, 4), (492, 580, 10), (508, 640, 8), (522, 700, 2), (522, 760, 0), (518, 846, 0)]), n=40); s = np.linspace(0, 1, 40); W = np.interp(s, [0, 0.17, 0.38, 0.6, 0.78, 1], [30, 28, 25, 27, 38, 60]) * U; n = 32; th = np.linspace(0, 2 * math.pi, n, endpoint=False)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); X = np.cross(T, TOWARD); X /= np.linalg.norm(X, axis=1, keepdims=True); Y = np.cross(X, T); ph = 2 * th[None] + 5.6 * s[:, None]; r = 1 + 0.15 * (np.abs(np.cos(ph / 1.0)) ** 0.8 - 0.6)
    V = P[:, None] + (X[:, None] * np.cos(th)[None, :, None] + Y[:, None] * np.sin(th)[None, :, None]) * (r * W[:, None])[..., None]; F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(39) for j in range(n)]
    C = mix(mix(flat(STEM, 40 * n), STEMLT, smoothstep(0.75, 1, np.abs(np.cos(ph.ravel())))), STEMDK, smoothstep(0.35, 0.05, np.abs(np.cos(ph.ravel()))) * 0.8); py = at.back(V.reshape(-1, 3))[1]
    w = smoothstep(500, 720, py); V = np.vstack([V.reshape(-1, 3), P[:1], P[-1:]]); F += [[40 * n, (j + 1) % n, j] for j in range(n)] + [[40 * n + 1, 39 * n + j, 39 * n + (j + 1) % n] for j in range(n)]; w = np.concatenate([w, [0, 1]])
    m.tint(k, "stem", outward((V, F)), np.vstack([C, flat(STEMDK, 2)]), "body", share=lambda P: (lambda q: {"body": 1 - q, "gown": 0.45 * q, "root": 0.55 * q})(smoothstep(500, 720, at.back(P)[1])), surface="skin")


def add_leaves(k, at):
    leaf_ring(k, at, "skirt", [(-88, [(10, 432), (58, 452), (98, 490), (126, 528)], 30, 1, -6), (-52, [(10, 432), (52, 456), (80, 500), (94, 540)], 30, 0, 4), (-18, [(10, 434), (44, 462), (62, 510), (70, 548)], 33, 1, 0), (20, [(10, 434), (46, 462), (72, 508), (92, 546)], 34, 0, 10), (56, [(10, 432), (56, 454), (96, 500), (124, 545)], 34, 1, 8), (92, [(10, 432), (62, 450), (108, 492), (150, 530)], 34, 0, 6), (128, [(10, 432), (54, 454), (92, 500), (112, 542)], 32, 1, 0), (164, [(10, 434), (48, 458), (78, 506), (92, 546)], 33, 0, 0), (200, [(10, 434), (48, 458), (76, 506), (94, 544)], 33, 1, 0), (236, [(10, 432), (54, 454), (92, 498), (114, 536)], 31, 0, 0)])
    leaf_ring(k, at, "slip", [(th, [(10, 440), (34, 470), (46, 512), (54, 552 + 8 * (i % 2))], 27, i % 2, 0) for i, th in enumerate(range(0, 360, 45))], n=10)
    leaf_ring(k, at, "shoulder", [(-96, [(10, 330), (32, 332), (50, 344), (60, 362)], 20, 1, 0), (-62, [(12, 336), (30, 343), (42, 356), (48, 372)], 13, 0, 0), (62, [(12, 336), (34, 345), (52, 360), (66, 380)], 14, 0, 0), (88, [(14, 328), (46, 330), (78, 344), (104, 364)], 24, 1, 0), (134, [(12, 334), (36, 342), (54, 356), (66, 374)], 15, 0, 0), (180, [(8, 334), (28, 342), (38, 358), (44, 378)], 16, 1, 0), (228, [(12, 334), (34, 342), (52, 356), (62, 374)], 15, 0, 0)], n=10)


def add_arms(k, at):
    U = at.U; skin = lambda P: mix(flat(STEM, len(P)), STEMLT, smoothstep(0, 1, np.sin(P[:, 2] * 40)) * 0.5); w = 60
    v_.arm(k, at, "armskinL", [(484, 348, 4), (462, 376, 14), (440, 402, 30), (428, 404, 40), (424, 382, 50), (428, 356, 58), (438, 336, 62)], (10, 9.5, 9, 9, 8.5, 8, 7), skin, "armL", share=v_.part("armL", 0.45), fw=UP * 0.75 + RIGHT * 0.62, side=RIGHT * 0.2 - UP * 0.3 + TOWARD * 0.9, size=w, curls=((4, 22, 16), (10, 26, 18), (16, 30, 20), (22, 34, 22)), thumb=(0.5, 0.4), splay=0.1, fat=0.95)
    v_.arm(k, at, "armskinR", [(526, 348, 2), (548, 374, 10), (578, 412, 20), (614, 438, 28), (650, 455, 34)], (10, 9.5, 9, 8.5, 7), skin, "armR", fw=RIGHT * 0.95 - UP * 0.16 + TOWARD * 0.1, side=UP * 0.45 + TOWARD * 0.85, size=72, curls=((-6, 8, 6), (0, 10, 8), (6, 14, 8), (14, 18, 10)), thumb=(0.55, 0.3), splay=0.22, fat=0.82)
    for b, LL in (("armL", [((426, 392, 44), (384, 344, 46), 15, 1)]), ("armR", [((588, 420, 22), (664, 420, 30), 13, 1), ((584, 418, 22), (607, 462, 34), 12, 0), ((634, 448, 32), (668, 482, 40), 8, 0)])):
        for i, (p, q, h, c) in enumerate(LL):
            p, q = np.array(p, float), np.array(q, float); v_.petal(k, at, f"{b}leaf{i}", [p, p * 0.62 + q * 0.38 + (0, 4, 0), q], TOWARD + UP * 0.3, h, lambda a_, b_, c=c: veined(a_, b_, LEAFLT if c else LEAF, LEAF, LEAFDK), b, share=v_.part(b, 0.45 if b == "armL" else 1.0), under=0.7, prof=((0, 0.1), (0.25, 0.6), (0.55, 1.0), (0.8, 0.6), (1, 0.04)), cup=0.2, na=10, nb=7, thick=4, lining=LEAFDK, step=(3, 4))
    c = [(540, 470, -30), (590, 484, -42), (640, 502, -44), (694, 500, -42), (730, 474, -40), (738, 440, -38), (720, 418, -36), (700, 424, -36), (697, 442, -36), (710, 447, -36), (715, 437, -36)]
    u_.cord_of(k, "tendril", spline(at.line(c), per=6), np.interp(np.linspace(0, 1, 11), [0, 0.4, 1], [6.2, 5.2, 3.6]) * U, STEM, "body", surface="skin", seg=8, ends=0.8)
    B = Bunch(); B.leaf(at(700, 496, -42), UP * 0.9 + RIGHT * 0.3, 26 * U, 11 * U, LEAFLT, LEAF, n=5); B.put(k, "tendrilleaf", "body")


FACE = ((0.42, 0.2, 0.18, 0.22), (0.34, 0.34, 0.32, 0.37), (0.16, 0.445, 0.43, 0.46), (-0.04, 0.465, 0.455, 0.43), (-0.2, 0.43, 0.445, 0.33), (-0.34, 0.33, 0.41, 0.18), (-0.44, 0.21, 0.37, 0.04), (-0.5, 0.1, 0.32, -0.08))


def add_bud(k, H, at):
    v_.cap(k, H, lambda P: flat(LEAF, len(P)), line=((0, 0.2), (0.2, 0.17), (0.34, 0.04), (0.42, -0.2), (0.5, -0.5)), size=(0.5, 0.57, 0.5), surface="leaf")
    U = at.U; axis = lambda y: np.array(at(np.interp(y, [90, 180, 260], [533, 520, 505]), y, np.interp(y, [90, 260], [-14, -2]))); R = u_.fn([(92, 3), (106, 20), (130, 42), (160, 60), (195, 68), (230, 66), (262, 60), (292, 50)])
    V = [axis(y) for y in np.linspace(92, 230, 14)]; m.tint(k, "budcore", m.loft([(p, R(np.array(y)) * 0.86 * U, R(np.array(y)) * 0.86 * U, R(np.array(y)) * 0.86 * U) for p, y in zip(V, np.linspace(92, 230, 14))], TOWARD, per=2, seg=20, side=RIGHT), flat(PINK, len(m.loft([(p, R(np.array(y)) * 0.86 * U, R(np.array(y)) * 0.86 * U, R(np.array(y)) * 0.86 * U) for p, y in zip(V, np.linspace(92, 230, 14))], TOWARD, per=2, seg=20, side=RIGHT)[0])), "head", surface="skin")
    def scale(name, th, y0, y1, w, out, tip, tone, prof, lining, thick=6, cup=-0.42):
        d = ringway(math.radians(th)); q = np.linspace(0, 1, 7); P = [axis(y0 + (y1 - y0) * t) + d * (float(R(np.array(y0 + (y1 - y0) * t))) + out * min(1, t * 2.5) - 6 * (1 - t) ** 3 * (y0 > 280) + tip * t ** 4) * U for t in q]
        v_.petal(k, at, name, None, d, w, tone, "head", points=P, prof=prof, cup=cup, na=12, nb=9, thick=thick, lining=lining, step=(3, 4), surface="leaf" if lining == LEAFDK else "skin")
    pink = lambda s: (lambda a, b: mix(mix(mix(flat(WHITE, len(a)), PINK, smoothstep(0.95, 0.35, a) * 0.8 * s), ROSE, smoothstep(0.1, 0.02, np.abs(b)) * 0.5), "#D98F9A", smoothstep(0.86, 1, np.abs(b)) * 0.45)); leafy = ((0, 0.75), (0.3, 1.0), (0.6, 0.86), (0.85, 0.42), (1, 0.03))
    for i in range(5):
        scale(f"inner{i}", 20 + 72 * i, 190, 92 + 6 * (i % 2), 38, 1, 3, pink(0.7), leafy, ROSE)
    for i in range(6):
        scale(f"middle{i}", -4 + 60 * i, 222, 122 + 8 * (i % 2), 40, 4, 5, pink(0.9), leafy, ROSE)
    for i in range(7):
        scale(f"outer{i}", 27 + 360 / 7 * i, 240, 146 + 8 * (i % 2), 40, 7, 9, pink(1.0), leafy, ROSE)
    pointed = ((0, 0.12), (0.18, 0.62), (0.42, 1.0), (0.66, 0.84), (0.86, 0.4), (1, 0.03)); f = lambda c: (lambda a, b: veined(a, b, LEAFLT if c else LEAF, LEAF, LEAFDK, n=9, k=0.2))
    for i, (th, y0, y1, w, tip) in enumerate(((-26, 262, 160, 33, 6), (22, 256, 182, 33, 14), (-72, 288, 166, 30, 10), (66, 294, 190, 34, 16), (108, 300, 180, 36, 14), (150, 300, 176, 38, 12), (192, 300, 170, 38, 12), (238, 298, 172, 36, 12))):
        scale(f"sepal{i}", th, y0, y1, w, 11 + 1.5 * (i % 2), tip, f(i % 2), pointed, LEAFDK, thick=6)


def add_dragonfly(k, at):
    U = at.U; B = Bunch(); c = np.array(TIPS[1, 2]) + UP * 13 * U; share = sway(0.45); B.stalk([c + (RIGHT * x + UP * y) * U for x, y in ((-6, 4), (12, 2), (30, -5), (48, -12))], [5 * U, 5 * U, 3 * U, 2.6 * U], "#4F7FB4", seg=7, per=3); B.add(ell(c + (RIGHT * -16 + UP * 6) * U, (6.5 * U,) * 3, sub=2), "#3E6796")
    for s in (1, -1):
        B.add(ell(c + (RIGHT * -20 + UP * 8 + TOWARD * 4.5 * s) * U, (3.4 * U,) * 3, sub=1), "#23364E")
        for dx, L in ((0.12, 58), (0.62, 52)):
            B.leaf(c + UP * 5 * U, UP * 0.9 + RIGHT * dx + TOWARD * 0.42 * s, L * U, 17 * U, "#CFEAF4", "#A9D3E6", face=RIGHT * -0.4 + TOWARD * s, n=5, fold=0.02, curl=0.0, thick=0.002)
    B.stalk([c - UP * 14 * U + RIGHT * 2 * U, c + UP * 3 * U], 1.8 * U, "#3E6796", seg=5, per=1); B.put(k, "dragonfly", "gown", share=share, surface="shell")


EYE, EYEN, EYEH = (0.215, -0.44, -0.04), (0.38, -1, 0.0), (0.125, 0.1)


def nufarina(src, out):
    k = Kit(src, coat="skin"); at = AT; H = m.Head(at(497, 254, 8), 8, -14, 110 * at.U); v_.visage(k, H, SKIN, rows=FACE, nose=0.45); add_trunk(k, at)
    tree = m.tree_of(k._fuse(0.0055, 3)); v_.smile(k, H, tree, "mouth", [(-0.075, -0.28), (-0.02, -0.3), (0.03, -0.3), (0.08, -0.275)], 0.0165, LIP)
    for i, L in enumerate(([(528, 346), (514, 372), (497, 404), (480, 428)], [(478, 350), (484, 372), (497, 404)], [(503, 338), (499, 356), (490, 384), (484, 412)])):
        v_.drawn(k, tree, at, f"bodice{i}", L, 1.9, LEAFDK, surface="leaf")
    add_pads(k, at); add_lily(k, at); add_leaves(k, at); add_arms(k, at); add_bud(k, H, at); add_dragonfly(k, at)
    def skin(P, C):
        q = (P - H.o) @ H.M / H.s; px, py, _ = at.back(P); f = (np.linalg.norm(q, axis=1) < 0.7) & (py < 312) & (q[:, 2] > -0.52) & (q[:, 1] < 0.12); C = flat(STEM, len(P)); C = mix(C, STEMLT, smoothstep(345, 325, py) * 0.7); b = smoothstep(338, 352, py + np.abs(px - 503) * -0.75 + 8) * smoothstep(452, 436, py)
        C = mix(C, LEAF, b); C = mix(C, LEAFDK, b * smoothstep(0.2, 1, np.sin(px * 0.16 + py * 0.05)) * 0.25); C = mix(C, SKIN, f * smoothstep(-0.5, -0.46, q[:, 2]))
        for s in (1, -1):
            C = mix(C, BLUSH, f * smoothstep(1.0, 0.25, np.linalg.norm((q - (0.29 * s, -0.36, -0.2)) / (0.12, 0.4, 0.075), axis=1)) * 0.9)
        return C
    u_.build(k, skin, voxel=0.0055, smooth=3, band=0.006, wband=0.024)
    v_.shut_eyes(k, H, EYE, EYEN, EYEH, INK, "#F6E27A", brow=[(-0.8, 1.7), (0.1, 1.95), (0.9, 1.6)], browink="#8E8A5C", line=0.02)
    k.export(out)


if __name__ == "__main__":
    nufarina(*args())
