# Frescuta, the little painted saint (Carpathia No. 10186), sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/frescuta.py -- <the export's Frescuta.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10186-Frescuta.jpg) and its brief (CP-dex-4, "186. Frescuta"): the
# child of the painted wall's spirit, a small saint that has come off the wall by itself and is as flat as it was painted,
# a slab of plaster a hand thick with its colours on the front. More than half of it is the great gold disc behind its
# head, worked in roundels with a red flower in each (rays on its back). A round blue hood, edged in gold, about a wide calm
# face with the painter's marks on it; a pointed cape with a star on the breast; a blue robe wrapped over from its left
# with a broad red and gold hem; short sleeves, small hands, small bare feet. Its edges are chipped to the white of the wall.
#
# Every part is a plate: an outline on the picture, a front that swells a little, an edge and a back (Plate). What is
# painted lies on the plate by its own measures, which are the picture's pixels (frescanta's Face).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, srgb, smoothstep, unit, spline, outward, eye_look, sibling, args

fr, c_ = sibling("frescanta"), sibling("clopotel")
u_, m, mix, flat, ramp, Face, noise = fr.u_, fr.m, fr.mix, fr.flat, fr.ramp, fr.Face, fr.noise

BLUE, BLUELT, BLUEDK, BLUEIN = "#2F5FA6", "#4A7ABF", "#22407A", "#1C3058"
RED, REDLT, GOLD, GOLDLT, GOLDDK, GILT, FIELD = "#AE4F2C", "#C96A3E", "#D0A04E", "#F0CF84", "#8E612B", "#E0B45E", "#C9973F"
SKIN, SKINSH, MARK, INK, LIP, BROW = "#EAD8BC", "#CDB596", "#BD6440", "#38292B", "#B0604A", "#7E6A58"
WALL, WALLDK = "#D8CBB4", "#A89A82"
TURN = math.radians(9)                                                                                  # turned that much from the front camera toward its own front
N = unit(math.sin(math.radians(31.5) - TURN), -math.cos(math.radians(31.5) - TURN), 0.0); R_ = np.array((-N[1], N[0], 0.0)); UP = np.array((0, 0, 1.0))
U, MID, FLOOR = 0.00094, 338, 892
NOD, ARM, LEG = 0.5, 0.6, 0.45


def at(px, py, t=0.0):
    px, py, t = np.broadcast_arrays(*(np.asarray(q, float) for q in (px, py, t))); return (R_ * ((px - MID)[..., None]) + N * t[..., None] + UP * ((FLOOR - py)[..., None])) * U


def of(b, q):
    return lambda P: {b: np.full(len(P), q), "body": np.full(len(P), 1 - q)}


class Plate:
    """A slab: its outline (px, py; star-shaped about c), front and back depths, how far its front swells. tone(Q, rho)
    gives the front's colours for places and how far out they are (1 at the edge); back the same for its back."""

    def __init__(self, k, name, O, t1, t0, swell, tone, edge, back, bone="body", share=None, c=None, smooth=False, n=120, rings=14, chips=7, seed=1, lift=0.0012, bite=9):
        O = np.asarray(O, float); O = spline([(a, b, 0) for a, b in O], per=8, closed=True)[:, :2] if smooth else O
        c = self.c = O.mean(0) if c is None else np.asarray(c, float); q = np.vstack([O, O[:1]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); t = np.sort(np.concatenate([np.linspace(0, s[-1], n, endpoint=False), [] if smooth else s[1:-1]])); O = np.stack([np.interp(t, s, q[:, j]) for j in (0, 1)], 1)
        rs = np.random.RandomState(seed); d = O - c; g = np.zeros(len(O))
        for i in rs.choice(len(O), chips, replace=False):                                                    # bites out of its edge
            w = rs.uniform(5, 12); e = np.linalg.norm(O - O[i], axis=1); g = np.maximum(g, bite * rs.uniform(0.6, 1.0) * np.clip(1.25 - e / w, 0, 1))
        r = np.linalg.norm(d, axis=1); self.lost = g / bite; self.O = O; place = lambda q: c + d * q * (1 - g / r * max(0.0, (q - 0.8) / 0.2))[:, None]          # a bite is taken at the edge alone
        a = np.arctan2(O[:, 1] - c[1], O[:, 0] - c[0]); o = np.argsort(a); self.a, self.r = a[o], np.linalg.norm(O - c, axis=1)[o]
        self.t1, self.swell = t1, swell; L = len(O); e = np.linspace(1, 0, rings + 1)[:-1] ** 1.0; Q = np.vstack([place(q) for q in e] + [c[None]]); rho = np.concatenate([np.full(L, q) for q in e] + [[0]]); V = self.at(Q[:, 0], Q[:, 1], rho); wear = noise(seed + 40, 60, 22)(Q[:, 0], Q[:, 1])
        C = np.asarray(tone(Q, rho), float); gone = np.concatenate([np.tile(self.lost, rings), [0]]); C = mix(C, WALL, smoothstep(0.1, 0.25, gone * smoothstep(0.86, 0.94, rho)) + smoothstep(0.5, 0.56, wear * smoothstep(0.74, 0.92, rho)) * 0.9)
        B = Q; G = at(B[:, 0], B[:, 1], t0 - 0.35 * swell * (1 - rho ** 2.4)); Z = np.asarray(back(B, rho), float); Z = mix(Z, WALL, np.maximum(smoothstep(0.1, 0.25, gone * smoothstep(0.86, 0.94, rho)), smoothstep(0.4, 0.45, noise(seed + 60, 60, 20)(B[:, 0], B[:, 1]) * smoothstep(0.35, 0.75, rho)) * 0.95))
        O = place(1.0); r = np.linalg.norm(O - c, axis=1); M = at(*(c + (O - c) * (1 + 2.5 / r)[:, None]).T, (t1 * 0.8 + t0 * 0.2)), at(*(c + (O - c) * (1 + 2.0 / r)[:, None]).T, (t1 * 0.2 + t0 * 0.8)); K = mix(flat(edge, L), WALL, smoothstep(0.02, 0.15, self.lost)); X = [V, *M, G]; n0 = len(V); F = []
        ring = lambda p, q: [[p + j, p + (j + 1) % L, q + (j + 1) % L, q + j] for j in range(L)]
        for i in range(rings - 1): F += ring(i * L, (i + 1) * L) + ring(n0 + 2 * L + i * L, n0 + 2 * L + (i + 1) * L)
        F += [[(rings - 1) * L + j, (rings - 1) * L + (j + 1) % L, rings * L] for j in range(L)] + [[n0 + 2 * L + (rings - 1) * L + j, n0 + 2 * L + (rings - 1) * L + (j + 1) % L, n0 + 2 * L + rings * L] for j in range(L)]
        front = [f for i, f in enumerate(F)]; Vv = np.vstack(X); self.n_ = n0
        out = []
        for f in front: p = Vv[f]; nn = np.cross(p[1] - p[0], p[2] - p[0]) @ N; want = 1 if f[0] < n0 else -1; out.append(f if nn * want >= 0 else f[::-1])
        for p, q in ((0, n0), (n0, n0 + L), (n0 + L, n0 + 2 * L)):
            for f in ring(p, q): x = Vv[f]; w = x.mean(0) - at(*c, 0); w -= N * (w @ N); out.append(f if np.cross(x[1] - x[0], x[2] - x[0]) @ w >= 0 else f[::-1])
        m.tint(k, name, (Vv, out), np.vstack([C, K, K, Z]), bone, share=share, surface="shell"); self.S = Face(k, self.at, at(*c, -600), bone, share, step=1.0, lift=lift, tag=name)

    def rho(self, a, b):
        a, b = np.asarray(a, float), np.asarray(b, float); d = np.hypot(a - self.c[0], b - self.c[1]); w = np.arctan2(b - self.c[1], a - self.c[0]); return np.clip(d / np.interp(w, self.a, self.r, period=2 * math.pi), 0, 1)

    def at(self, a, b, rho=None):
        q = self.rho(a, b) if rho is None else rho; return at(a, b, self.t1 + self.swell * (1 - q ** 2.6) ** 0.62)


def blue(seed):
    hue = noise(seed, 90, 45); return lambda Q, r: mix(mix(flat(BLUE, len(Q)), BLUELT, smoothstep(0.1, 0.8, hue(Q[:, 0], Q[:, 1])) * 0.45), BLUEDK, smoothstep(0.2, 0.9, -hue(Q[:, 0], Q[:, 1])) * 0.5)


def hemmed(seed, a=0.8, b=0.9):
    f = blue(seed); return lambda Q, r: np.where((r > b)[:, None], srgb(GOLD), np.where((r > a)[:, None], srgb(RED), f(Q, r)))


def circle(c, r, n=40, squash=1.0): return [(c[0] + r * math.cos(t), c[1] + r * squash * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def petals(S, name, c, h, colour, way=-90, spread=36, side=0.72, lift=None):
    """The painter's flower: a leaf and two smaller ones that lean out from its foot."""
    for i, (g, q) in enumerate(((0, 1.0), (-spread, side), (spread, side))):
        t = math.radians(way + g); d, e = np.array((math.cos(t), math.sin(t))), np.array((-math.sin(t), math.cos(t))); o = np.array(c, float) + d * h * 0.1; L = [o + d * h * q * a + e * h * q * b for a, b in ((0, 0), (0.3, 0.15), (0.6, 0.17), (1, 0), (0.6, -0.17), (0.3, -0.15))]; S.patch(f"{name}{i}", L, colour, lift, centre=o + d * h * q * 0.5, rings=2, smooth=True)


DISC, RAD = (327, 298), 224


def add_disc(k, share):
    def spot(Q):
        d = Q - DISC; return np.hypot(*d.T) / RAD, np.degrees(np.arctan2(d[:, 1], d[:, 0]))

    def front(Q, rho):
        r, g = spot(Q); C = mix(flat(FIELD, len(Q)), GOLDLT, 0.35 + 0.35 * np.cos(np.radians(g + 120))); f = (g + 90 + 22.5) % 45 - 22.5; x, y = r * np.cos(np.radians(f)) - 0.655, r * np.sin(np.radians(f)); e = np.hypot(x, y * 1.02)
        C = mix(C, GOLDLT, smoothstep(0.225, 0.205, e) * 0.8); C = mix(C, GOLDDK, smoothstep(0.022, 0.012, np.abs(e - 0.232)))
        C = np.where((r > 0.885)[:, None], srgb(GILT), C); return mix(C, GOLDDK, smoothstep(0.02, 0.012, np.abs(r - 0.892)))

    def back(Q, rho):
        r, g = spot(Q); f = np.abs((g + 90 + 11.25) % 22.5 - 11.25); C = np.where((f < 7.2 * (1 - 0.55 * r) + 0.6)[:, None] & (r > 0.24)[:, None], srgb(GOLDLT), srgb(FIELD)); C = np.where((r > 0.86)[:, None], srgb(GILT), C); C = mix(C, GOLDDK, smoothstep(0.024, 0.014, np.abs(r - 0.862))); return mix(np.where((r < 0.22)[:, None], srgb(RED), C), GOLDDK, smoothstep(0.024, 0.014, np.abs(r - 0.225)))
    D = Plate(k, "disc", circle(DISC, RAD, 72), -44, -84, 9, front, GOLDDK, back, "body", share, c=DISC, n=176, rings=34, chips=9, seed=4, bite=13); S = D.S
    for i in range(8):
        g = -90 + 45 * i
        if i in (4,): continue                                                                              # behind the neck
        t = math.radians(g); o = (DISC[0] + math.cos(t) * RAD * 0.55, DISC[1] + math.sin(t) * RAD * 0.55); petals(S, f"flower{i}", o, RAD * 0.27, RED if i % 2 == 0 else REDLT, g)
        t = math.radians(g + 22.5); o = np.array((DISC[0] + math.cos(t) * RAD * 0.8, DISC[1] + math.sin(t) * RAD * 0.8)); d, e = np.array((math.cos(t), math.sin(t))), np.array((-math.sin(t), math.cos(t))); S.patch(f"gem{i}", [o + e * 19, o + d * 12, o - e * 19, o - d * 12], RED, centre=o, rings=2)
    for i, L in enumerate(([(118, 250), (146, 262), (160, 254), (182, 288)], [(486, 150), (468, 178), (474, 204), (452, 226)])):
        S.line(f"crack{i}", L, 1.6 * U, GOLDDK, per=1, surface="shell", raw=True)


HOOD = [(352, 184), (420, 200), (472, 250), (497, 330), (486, 405), (448, 462), (432, 500), (300, 505), (262, 470), (222, 420), (206, 345), (222, 262), (276, 204)]
FACE = (372, 352); FR = (99, 116)
EYES, HALF = ((336, 356), (420, 354)), (31, 25)
ALMOND = [(-1.0, -0.12), (-0.6, 0.42), (0.0, 0.64), (0.55, 0.54), (1.05, 0.06), (0.6, -0.56), (0.0, -0.8), (-0.6, -0.62)]


def add_head(k, share):
    H = Plate(k, "hood", HOOD, -8, -44, 38, blue(7), BLUEDK, lambda Q, r: np.where((r > 0.9)[:, None], srgb(GOLD), blue(9)(Q, r)), "body", share, c=(352, 345), smooth=True, n=120, rings=16, chips=4, seed=12, bite=9); S = H.S
    O = circle(FACE, 1.0, 72); O = [(FACE[0] + (a - FACE[0]) * FR[0], FACE[1] + (b - FACE[1]) * FR[1]) for a, b in O]
    S.patch("scallop", [(FACE[0] + (a - FACE[0]) * (1.2 + 0.045 * math.cos(i * math.pi * 2 * 14 / 72)), FACE[1] + (b - FACE[1]) * (1.18 + 0.04 * math.cos(i * math.pi * 2 * 14 / 72))) for i, (a, b) in enumerate(O)], GOLD, 0.0012, centre=FACE, rings=8)
    def skin(Q):
        x, y = (Q[:, 0] - FACE[0]) / FR[0], (Q[:, 1] - FACE[1]) / FR[1]; C = mix(flat(SKIN, len(Q)), SKINSH, smoothstep(0.78, 1.0, np.hypot(x, y)) * 0.8); C = mix(C, SKINSH, smoothstep(0.1, 0.0, np.abs(x + 0.28 * 0 - 0.1) - 0.0) * smoothstep(-0.1, 0.1, y) * smoothstep(0.4, 0.3, y) * 0.0); return C
    S.patch("face", O, skin, 0.0026, centre=FACE, rings=16); S.line("rim", [(FACE[0] + (a - FACE[0]) * 1.045, FACE[1] + (b - FACE[1]) * 1.04) for a, b in O], 8.5 * U, GILT, lift=0.0022, per=1, closed=True, raw=True)
    for g, c in enumerate(((374, 203), (246, 352), (491, 350))): S.star(f"point{g}", c, 21 if g == 0 else 17, GILT, points=4, thin=0.42)
    P = lambda n, L, c, up=0.0036, at_=None, **kw: S.patch(n, L, c, up, centre=at_, smooth=True, rings=3, **kw)
    petals(S, "brow", (377, 292), 38, MARK, -90, 38, 0.78, 0.0034)
    for s in (-1, 1):                                                                                     # the painter's marks on its cheeks and round its temples
        x = lambda a, s=s: 378 + a * s
        S.band(f"cheek{s}", [(x(88 if s < 0 else 62), 398), (x(66 if s < 0 else 46), 408), (x(52 if s < 0 else 40), 424)], [1.5, 6, 1.5], MARK, 0.0034); S.band(f"cheek_{s}", [(x(84 if s < 0 else 66), 418), (x(66 if s < 0 else 54), 426), (x(54 if s < 0 else 46), 442)], [1.5, 5, 1.5], MARK, 0.0034)
    petals(S, "chin", (377, 464), 19, MARK, -90, 50, 0.9, 0.0034)
    for i, (ex, ey) in enumerate(EYES):
        s = -1 if i == 0 else 1; S.band(f"eyebrow{i}", [(ex - 30 * s, ey - 32), (ex - 6 * s, ey - 41), (ex + 20 * s, ey - 37), (ex + 36 * s, ey - 24)], [2, 4.6, 4, 1], BROW, 0.0034)
    S.band("nose", [(386, 338), (385, 370), (391, 388), (396, 394), (384, 400), (374, 396)], [1, 2.4, 3, 3.4, 3.2, 1.5], SKINSH if False else "#A98767", 0.0034)
    P("lipup", [(350, 415), (367, 413), (377, 416), (387, 412), (405, 413), (378, 425)], LIP, at_=(378, 418)); P("liplow", [(358, 422), (378, 426), (398, 420), (388, 433), (377, 435), (366, 432)], "#C57A62", at_=(378, 429)); S.line("mouth", [(346, 414), (362, 421), (378, 424), (394, 420), (409, 412)], 1.9 * U, INK, lift=0.0042, surface="cloth")
    return H


def look(u, v):
    """An eye as the painters drew them: white, a large dark iris that looks a little aside, under a heavy lid's line."""
    C = flat("#F6EFDF", len(u)); e = np.hypot((u + 0.02) * HALF[0], (v - 0.12) * HALF[1]); C = np.where((e < 18.5)[:, None], srgb(INK), C); C = np.where((e < 12.5)[:, None], srgb("#53607A"), C); C = np.where((e < 7)[:, None], srgb(INK), C); return mix(C, "#4A3A3A", smoothstep(0.3, 0.42, v) * 0.75)


def lay_eyes(k, H):
    A = spline([(a, b, 0) for a, b in ALMOND], per=8, closed=True)[:, :2]
    def lay(state):
        f = eye_look(state, look, srgb(SKINSH), srgb(INK), line=0.2)
        for i, (x, y) in enumerate(EYES):
            s = -1 if i == 0 else 1; O = [(x + a * s * HALF[0], y - b * HALF[1]) for a, b in A]; shut = state in ("Shut", "Squeeze", "Smile")
            if not shut: H.S.patch(f"line{i}", [(x + a * s * HALF[0] * 1.13, y - (b * 1.12 + (0.22 if b > 0 else 0.0)) * HALF[1]) for a, b in A], INK, 0.0036, centre=(x, y), rings=5)
            H.S.patch(f"eye{i}", O, lambda Q, x=x, y=y, s=s: f((Q[:, 0] - x) * s / HALF[0], -(Q[:, 1] - y) / HALF[1]), 0.0046, centre=(x, y), rings=26)
    c_.eye_states(k, lay)


def hem(S, name, L, w=20):
    """A broad hem: red between two bands of gold, with a light line that waves along it."""
    L = spline([(a, b, 0) for a, b in L], per=8)[:, :2]; S.band(name + "gold", L, w, GOLD, 0.0014, per=1, raw=True); S.band(name + "red", L, w * 0.6, RED, 0.0024, per=1, raw=True); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); t = np.linspace(8, s[-1] - 8, max(12, int(s[-1] / 3.5))); q = np.stack([np.interp(t, s, L[:, j]) for j in (0, 1)], 1); d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); q = q + np.stack([-d[:, 1], d[:, 0]], 1) * (np.sin(t * 2 * math.pi / 30) * w * 0.26)[:, None]
    S.line(name + "wave", q, 2.4 * U, GOLDLT, lift=0.0028, raw=True, surface="cloth")


def add_robe(k):
    sk = lambda Q, r: mix(flat(SKIN, len(Q)), SKINSH, smoothstep(0.7, 1.0, r) * 0.6); ba = lambda c: (lambda Q, r: flat(c, len(Q))); legs = of("legL", LEG), of("legR", LEG)
    for i, (O, sh, c) in enumerate((([(258, 770), (322, 770), (318, 815), (308, 855), (296, 886), (276, 892), (260, 878), (256, 840)], legs[0], (287, 832)), ([(396, 770), (446, 770), (440, 815), (434, 860), (424, 886), (406, 890), (396, 868), (393, 830)], legs[1], (419, 832)))):
        P = Plate(k, f"foot{i}", O, -15, -36, 9, sk, BLUEDK, ba(SKINSH), "body", sh, c=c, smooth=True, n=44, rings=7, chips=1, seed=20 + i, bite=5); petals(P.S, "mark", (c[0] - 4, 872), 30, MARK, -88, 34, 0.72)
    P = Plate(k, "under", [(306, 700), (480, 700), (470, 800), (440, 818), (390, 828), (340, 820), (300, 800)], -6, -32, 8, blue(31), BLUEDK, hemmed(32), c=(388, 765), n=64, rings=8, chips=2, seed=31); hem(P.S, "hem", [(312, 797), (350, 808), (392, 812), (434, 806), (466, 792)], 15)
    P = Plate(k, "right", [(400, 520), (474, 535), (496, 640), (510, 720), (524, 802), (478, 792), (430, 762), (392, 724), (380, 640)], 2, -36, 9, blue(33), BLUEDK, blue(34), c=(446, 680), n=84, rings=9, chips=3, seed=33); hem(P.S, "hem", [(414, 715), (446, 748), (480, 768), (512, 779)], 19)
    P = Plate(k, "left", [(246, 530), (462, 530), (468, 585), (446, 650), (398, 722), (328, 786), (250, 816), (166, 826), (196, 720), (222, 620)], 12, -36, 12, blue(35), BLUEDK, hemmed(36, 0.84, 0.92), c=(308, 670), n=120, rings=13, chips=5, seed=35, bite=10); S = P.S
    hem(S, "hem", [(449, 566), (440, 610), (418, 652), (380, 700), (318, 752), (250, 784), (188, 796)], 24)
    S.line("scallop", [(q[0], q[1] - 5 * abs(math.sin(i * math.pi / 5))) for i, q in enumerate(spline([(404, 612, 0), (386, 654, 0), (346, 700, 0), (294, 734, 0), (228, 752, 0)], n=41)[:, :2])], 2.3 * U, GOLD, raw=True, surface="cloth")
    S.line("crack", [(300, 640), (282, 668), (290, 690), (252, 716), (240, 742)], 1.7 * U, BLUEIN, raw=True, surface="shell")
    for i, (O, h, b, c, H, hc) in enumerate((([(236, 520), (278, 552), (266, 640), (236, 682), (188, 652), (142, 606), (184, 548)], [(158, 604), (192, 632), (232, 661)], "armL", (218, 602), [(170, 622), (204, 650), (190, 680), (180, 684), (174, 700), (152, 714), (130, 712), (124, 694), (136, 664)], (160, 676)),
                                          ([(462, 530), (496, 534), (524, 566), (542, 602), (510, 638), (478, 664), (464, 600)], [(530, 605), (503, 628), (482, 645)], "armR", (496, 596), [(500, 628), (530, 612), (548, 640), (560, 668), (552, 688), (534, 686), (524, 672), (512, 672), (502, 656)], (530, 654)))):
        sh = of(b, ARM); P = Plate(k, f"hand{i}", H, 2, -24, 9, sk, BLUEDK, ba(SKINSH), "body", sh, c=hc, smooth=True, n=48, rings=6, chips=1, seed=50 + i, bite=4); P.S.band("mark", [(hc[0] + (6 if i == 0 else -8), hc[1] - 14), (hc[0] - (10 if i == 0 else -10), hc[1] + 16)], [1.5, 5.5, 1.5], MARK)
        P = Plate(k, f"sleeve{i}", O, 16, -30, 9, blue(37 + i), BLUEDK, hemmed(39 + i, 0.8, 0.9), "body", sh, c=c, n=70, rings=8, chips=2, seed=41 + i); hem(P.S, "hem", h, 17)
    # the cape: a red border between gold ones that comes to a point on the breast, a star, a curl to each side
    O = [(300, 476), (440, 474), (478, 500), (496, 524), (474, 552), (436, 562), (424, 596), (388, 636), (350, 604), (334, 574), (290, 570), (246, 550), (222, 520), (262, 492)]; c = (376, 530); P = Plate(k, "cape", O, 34, -40, 9, lambda Q, r: ramp(r, [(0, BLUE), (0.72, BLUE), (0.725, GOLD), (0.79, GOLD), (0.795, RED), (0.9, RED), (0.905, GOLD), (1, GOLD)]), GOLDDK, hemmed(44, 0.72, 0.86), c=c, n=130, rings=40, chips=4, seed=44, bite=8); S = P.S
    S.star("star", (384, 552), 33, GILT, points=4, thin=0.4, long_=1.15); S.star("star_", (384, 552), 22, GILT, points=4, thin=0.4, turn=math.pi / 4)
    S.scroll("curl0", (300, 524), 3, 14, 1.1, 0, 2.6 * U, GOLD, hand=1, tail=((326, 528), (344, 520))); S.scroll("curl1", (452, 518), 3, 12, 1.1, 180, 2.6 * U, GOLD, hand=-1, tail=((430, 524), (418, 518)))
    m.tint(k, "neckring", tube_ring(), flat(GILT, len(tube_ring()[0])), "body", surface="metal")


def tube_ring():
    from sculptkit import tube
    return outward(tube([at(284, 484, 20), at(312, 498, 44), at(364, 506, 52), at(412, 502, 46), at(444, 486, 22)], np.array([7, 9, 9, 9, 7]) * U, seg=10, per=6))


def frescuta(src, out):
    k = Kit(src, coat="cloth"); sh = of("head", NOD)
    add_disc(k, sh); H = add_head(k, sh); add_robe(k)
    u_.build(k, None, voxel=0.02, smooth=1)
    lay_eyes(k, H); k.export(out)


if __name__ == "__main__":
    frescuta(*args())
