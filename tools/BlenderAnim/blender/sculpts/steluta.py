# Steluta, the carollers' little star (Carpathia No. 10226), sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/steluta.py -- <the export's Steluta.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10226-Steluta.jpg) and its brief (CP-dex-4b-towns-more.md, "226.
# Steluta: a paper star"), Fairy: the star that children carry from door to door at Christmas. Two tiers of folded paper
# points, seven great ones before and seven behind that look out between them, crimson and silver, each creased down its
# middle so that one side of it is in the light and the other in shade. In its heart a ten-sided window with a bevelled
# silver frame, deep as a lantern, and in the candle glow behind it a face: two round brown eyes and a small mouth like
# a cat's. It rides a crooked hazel stick with a stub of a twig and a pale cut foot, bound at the neck with crimson and
# silver ribbon whose ends fly, and a paper tassel swings from each of its two lowest points. Its back has a folded boss.
# The sparks in the air are a drawn effect and are left out.
#
# The frame of the paper stars is here; stelar.py takes it through sibling("steluta"): point (a folded point from its two
# corners on the window to its tip, creased and shaded, edged in gold where asked), window, boss, stick, tassel, ribbon.
#
# Skeleton: body (0, 0, 0.721), ribbons (0, 0, 0.561). It hovers: the stick's foot at 0.117.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, tube, srgb, smoothstep, unit, spline, outward, sibling, args

fl = sibling("filuta")
cl = fl.cl
fr, u_, m, mix, flat, noise = cl.fr, cl.u_, cl.m, cl.mix, cl.flat, cl.noise
Place, TOWARD, RIGHT, UP = u_.Place, u_.TOWARD, u_.RIGHT, u_.UP

RED, REDLT, REDDK = "#A62A3C", "#C5455A", "#741828"
SILVER, SILVERLT, SILVERDK = "#C2C4C8", "#ECEDEC", "#8B8E96"
WOOD, WOODLT, WOODDK, CUT = "#86664C", "#A88664", "#553C2C", "#C9A67C"
FRAME, FRAMELT, FRAMEDK = "#E9DFC9", "#FFF8E4", "#BFA98A"
CANDLE, CANDLEMID, CANDLEEDGE, CANDLEDEEP = "#FFF3CC", "#FFE2A4", "#F9B264", "#E88E3E"
BROWN, INK = "#4A2418", "#2A140E"
TONES = {"red": (RED, REDLT, REDDK), "silver": (SILVER, SILVERLT, SILVERDK)}

AT = Place(530, 908, 0.00121, 0.127)
C = (546, 390)                                                                            # the window's middle on the picture


# ==== the paper stars ==============================================================================================================
def facets(k, name, T, colours, bone="body", share=None, surface="cloth", glow=None):
    """Flat faces, each a run of places with a colour for each (or one): their edges stay sharp, since no two share a point."""
    V, F, K = [], [], []
    for f, c in zip(T, colours):
        n = len(V); V += [np.asarray(p, float) for p in f]; F.append(list(range(n, n + len(f)))); K += [srgb(q) if isinstance(q, str) else q for q in (c if isinstance(c, (list, tuple)) else [c] * len(f))]
    m.tint(k, name, (np.array(V), F), np.array(K), bone, share=share, surface=surface, **({"glow": glow} if glow else {}))


def facing(f, out):
    """A face turned so that it looks along out."""
    a, b, c = (np.asarray(p, float) for p in f[:3]); return f if np.cross(b - a, c - a) @ np.asarray(out, float) > 0 else f[::-1]


def light(tone, s):
    """A paper's colour with s of its light side (1) or its dark side (-1)."""
    a, l, d = (srgb(c) for c in tone); return a + (l - a) * max(s, 0) + (d - a) * max(-s, 0)


def point(k, at, name, c, tip, half, r0, tone, front, back, t=0.0, tipt=0.0, edge=None, gold=None, rows=4):
    """A folded point. tip: its place on the picture (px, py); half: half its breadth at the foot, r0 out from the middle c;
    front and back: how far its crease stands before and behind the plane t; tipt the depth of its tip. Its left side is in
    the light and its right in shade, the more the nearer the foot. edge: how broad a border of gold runs along both its
    sides (in pixels), with gold = (tone, how far down the point its cap comes)."""
    d = np.array(tip, float) - c; L = np.hypot(*d); d /= L; o = np.array([-d[1], d[0]]); o = o if o[0] < 0 or (abs(o[0]) < 1e-6 and o[1] < 0) else -o            # o: across it, to the picture's left
    P = lambda s, a, z: at(*(np.array(c) + d * (r0 + (L - r0) * s) + o * a), z); mid = P(0.35, 0, t); T, K = [], []
    lit = lambda side: 0.55 * (o[0] * side * -0.55 + o[1] * side * -0.85) + 0.25 * side
    S = np.linspace(0, 1, rows + 1); wide = lambda s: half * (1 - s); crest = lambda s: t + (tipt - t) * s + front * (1 - s); low = lambda s: t + (tipt - t) * s; keel = lambda s: t + (tipt - t) * s - back * (1 - s)
    for a, b in zip(S, S[1:]):
        for side in (1, -1):
            f0, f1 = 0.55 * (1 - a), 0.55 * (1 - b); col = lambda s: light(tone, lit(side) * (1.15 - 0.5 * s) - 0.35 * (1 - s) ** 3)
            e = [min(edge / max(wide(s), 1e-6), 1.0) if edge else 0.0 for s in (a, b)]; cap = gold and (a + b) / 2 > gold[1]
            X = lambda s, q: P(s, side * wide(s) * q, crest(s) + (low(s) - crest(s)) * q)                                      # q: 0 on the crease, 1 at the edge
            rowsq = [(0.0, 0.0, 1 - e[0], 1 - e[1], False), (1 - e[0], 1 - e[1], 1.0, 1.0, True)] if edge else [(0.0, 0.0, 1.0, 1.0, False)]
            for q0, q1, r0_, r1_, isgold in rowsq:
                if r0_ - q0 < 1e-6 and r1_ - q1 < 1e-6:
                    continue
                g = isgold or cap; w = tone if not g else gold[0]; cc = (lambda s: light(w, lit(side) * 1.2)) if g else col; f = [X(a, q0), X(a, r0_), X(b, r1_), X(b, q1)]; f = f if b < 1 else [f[0], f[1], f[2]]; h = facing(f, TOWARD); q = [cc(a), cc(a), cc(b), cc(b)][:len(f)]; T.append(h); K.append(q if h is f else q[::-1])
            f = [P(a, 0, keel(a)), P(a, side * wide(a), low(a)), P(b, side * wide(b), low(b)), P(b, 0, keel(b))]; f = f if b < 1 else f[:3]; h = facing(f, -TOWARD); w = gold[0] if cap else tone; q = [light(w, -lit(side) * 0.8 - 0.3 * (1 - s) ** 3) for s in (a, a, b, b)][:len(f)]; T.append(h); K.append(q if h is f else q[::-1])
    if edge:                                                                                                                   # a gold line down each side of its back too
        for a, b in zip(S, S[1:]):
            for side in (1, -1):
                q = [max(1 - edge / max(wide(s), 1e-6), 0.0) for s in (a, b)]; Y = lambda s, r: P(s, side * wide(s) * r, keel(s) + (low(s) - keel(s)) * r - 1.6); f = [Y(a, q[0]), Y(a, 1.0), Y(b, 1.0), Y(b, q[1])]; f = f if b < 1 else f[:3]; T.append(facing(f, -TOWARD)); K.append(light(gold[0], -lit(side)))
    facets(k, name, T, K); return P


def polygon(c, r, n=10, turn=0.0, squash=1.0):
    a = np.radians(turn) + np.arange(n) * 2 * math.pi / n; return [(c[0] + math.cos(t) * r * squash, c[1] + math.sin(t) * r) for t in a]


def bow(q):
    """How far the glowing face swells at q of its breadth."""
    return 13 * np.clip(1 - np.asarray(q) ** 2, 0, 1)


class Window(fr.Face):
    """The lit window: a many-sided frame standing out from the points, its bevel falling in to a softly swelling glow, on
    which the face is painted in the picture's own pixels."""

    def __init__(self, k, at, c, R, r, z, deep, frame, glow, n=10, turn=0.0, wide=10):
        self.c, self.r, self.z = c, r, z; self.place = at; self.deep = deep
        super().__init__(k, lambda x, y: at(x, y, z - deep + bow(np.hypot(np.asarray(x) - c[0], np.asarray(y) - c[1]) / r)), at(c[0], c[1], z - 300), step=1.0, lift=0.0014)
        A, B, D, E = polygon(c, R, n, turn), polygon(c, R - wide, n, turn), polygon(c, r, n, turn), polygon(c, R * 1.02, n, turn); T, K = [], []
        for i in range(n):
            j = (i + 1) % n; mx, my = (A[i][0] + A[j][0]) / 2 - c[0], (A[i][1] + A[j][1]) / 2 - c[1]; s = (-0.5 * mx - 0.85 * my) / R; out = RIGHT * mx - UP * my
            T.append(facing([at(*E[i], z - 62), at(*E[j], z - 62), at(*A[j], z), at(*A[i], z)], out)); K.append(light(frame, s * 0.8 - 0.3))
            T.append(facing([at(*A[i], z), at(*A[j], z), at(*B[j], z + 1.5), at(*B[i], z + 1.5)], TOWARD)); K.append(light(frame, 0.55 + 0.45 * s))
            T.append(facing([at(*B[i], z + 1.5), at(*B[j], z + 1.5), at(*D[j], z - deep), at(*D[i], z - deep)], -out * 0.6 + TOWARD)); q = light((glow[1], glow[0], glow[3]), -s * 0.9); K.append(q)
        facets(k, "frame", T, K, surface="cloth")
        ring = np.linspace(0, 1, 11)[1:]; a = np.radians(turn) + np.linspace(0, 2 * math.pi, 60, endpoint=False); h = math.pi / n; edge = math.cos(h) / np.cos((a - math.radians(turn)) % (2 * h) - h) * r * 1.005
        Q = np.vstack([[c]] + [np.stack([c[0] + np.cos(a) * edge * q, c[1] + np.sin(a) * edge * q], 1) for q in ring]); V = self.at(Q[:, 0], Q[:, 1]); e = np.concatenate([[0], np.repeat(ring, 60)]); self.tones = glow
        F = [[0, 1 + i, 1 + (i + 1) % 60] for i in range(60)] + [[1 + q * 60 + i, 1 + (q + 1) * 60 + i, 1 + (q + 1) * 60 + (i + 1) % 60, 1 + q * 60 + (i + 1) % 60] for q in range(9) for i in range(60)]
        if np.cross(V[F[0][1]] - V[0], V[F[0][2]] - V[0]) @ TOWARD < 0:
            F = [f[::-1] for f in F]
        m.tint(k, "glow", (V, F), self.lit(Q), "body", surface="cloth", glow=glow[1])

    def lit(self, Q):
        q = np.hypot(Q[:, 0] - self.c[0], (Q[:, 1] - self.c[1])) / self.r; C = mix(flat(self.tones[0], len(Q)), self.tones[1], smoothstep(0.3, 0.68, q)); return mix(mix(C, self.tones[2], smoothstep(0.62, 0.92, q)), self.tones[3], smoothstep(0.9, 1.0, q) * 0.7)


def boss(k, at, c, r, z, high, tones, n=10, turn=0.0, back=True):
    """A low folded cone in n turns of paper, for the star's back."""
    A = polygon(c, r, n, turn); g = -1 if back else 1; top = at(c[0], c[1], z + g * high); T, K = [], []
    for i in range(n):
        j = (i + 1) % n; mid = ((A[i][0] + A[j][0]) / 2, (A[i][1] + A[j][1]) / 2); q = ((mid[0] - c[0]) * (0.45 if back else -0.45) - (mid[1] - c[1]) * 0.85) / r; T.append(facing([at(*A[i], z), at(*A[j], z), top], TOWARD * g)); K.append(light(tones[i % len(tones)], q))
    facets(k, "boss", T, K)


BARK = noise(5, 0.5, 0.16)


def stick(k, at, L, R, stub, name="stick", bone="body"):
    """A crooked hazel stick through places (px, py, t), R its radii; stub (px, py) pairs of a cut twig; its foot cut pale."""
    P = [at(*p) for p in L]; V, F = tube(P, np.array(R) * at.U, seg=18, per=6); px, py, t = at.back(V); a = np.arctan2(t, px - np.interp(py, [p[1] for p in L], [p[0] for p in L])); w = BARK(np.cos(a) * 1.4 + py * 0.0012, np.sin(a) * 1.4 + py * 0.003)
    K = mix(flat(WOOD, len(V)), WOODLT, smoothstep(0.0, 0.5, w)); K = mix(K, WOODDK, smoothstep(0.05, 0.5, -w)); K = mix(K, CUT, py > L[-1][1] + R[-1] * 0.12); m.tint(k, name, outward((V, F)), K, bone, surface="leaf")
    V, F = tube([at(*p) for p in stub[0]], np.array(stub[1]) * at.U, seg=12, per=4); q = np.linalg.norm(V - at(*stub[0][-1]), axis=1) / at.U; m.tint(k, name + "stub", outward((V, F)), mix(flat(WOOD, len(V)), CUT, smoothstep(stub[1][-1] * 1.08, stub[1][-1] * 0.98, q)), bone, surface="leaf")


def ribbon(k, at, name, L, half, tone, bone, share=None, thick=9, twist=0.0, edge=None, lean=None, tail=14, per=6):
    """A flat ribbon along places (px, py, t) of the picture, half its half breadth (one, or some along it), swinging a little
    about its own length by twist; its end is cut to a swallow's tail. tone: (its own colour, light, dark)."""
    P = np.asarray(L, float); Q = spline(P, per=per); n = len(Q); s = np.linspace(0, 1, n); T = np.gradient(Q, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    O = np.cross(T, (0, 0, 1.0)); O /= np.maximum(np.linalg.norm(O, axis=1, keepdims=True), 1e-9); Z = np.cross(T, O); a = np.radians(twist) * np.sin(s * 5.5 + 0.6); O = O * np.cos(a)[:, None] + Z * np.sin(a)[:, None]
    h = np.interp(s, np.linspace(0, 1, len(np.atleast_1d(half))), np.atleast_1d(half)); b = np.array([-1, -0.62, 0, 0.62, 1.0]); G = Q[:, None] + O[:, None] * (h[:, None] * b[None])[..., None]; G[-1] += T[-1] * np.array([1, 0.35, -1, 0.35, 1])[:, None] * tail * 0.5
    X = at(G[..., 0], G[..., 1], G[..., 2]); N = np.cross(np.gradient(X, axis=0), np.gradient(X, axis=1)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); N *= np.where(N @ TOWARD < 0, -1, 1)[..., None] if twist < 60 else 1; e = thick / 2 * at.U * np.where(np.abs(b) > 0.99, 0.5, 1)[None, :, None]
    r = np.concatenate([X + N * e, (X - N * e)[:, ::-1]], 1); q = r.shape[1]; V = r.reshape(-1, 3); ix = np.arange(n * q).reshape(n, q); F = [[int(ix[i, j]), int(ix[i, (j + 1) % q]), int(ix[i + 1, (j + 1) % q]), int(ix[i + 1, j])] for i in range(n - 1) for j in range(q)]
    for i in (0, n - 1):
        F += [[int(ix[i, j]), int(ix[i, j + 1]), int(ix[i, q - 2 - j]), int(ix[i, q - 1 - j])][::1 if i else -1] for j in range(4)]
    w = np.sin(s * 9 + 1 + len(name)); K = np.array([light(tone, 0.75 * x if x > 0 else 0.7 * x) for x in w]); K = np.repeat(K, q, 0)
    if edge:
        K = mix(K, edge, np.tile(np.isin(np.arange(q), (0, 4, 5, 9)), n))
    m.tint(k, name, outward((V, F)), K, bone, share=share, surface="cloth"); return Q


def tassel(k, at, name, p, long, tones, knot, bone, share=None, r=13, spread=1.0, lean=0.0, strips=3):
    """A paper tassel hung at p (px, py, t): a knot and strips that fan out from it, their ends cut square."""
    c = at(*p); V, F = outward(cl.ell(c, np.array([r, r, r]) * at.U, sub=2)); q = ((V - c) / (r * at.U)) @ unit(*(UP * 0.8 - RIGHT * 0.4 + TOWARD * 0.4)); m.tint(k, name + "knot", (V, F), np.array([light(knot, x) for x in q]), bone, share=share, surface="cloth"); a = np.linspace(-1, 1, strips)
    for i, g in enumerate(a):
        w = r * 0.86; e = (p[0] + (g * 0.62 * spread + lean) * long, p[1] + r * 0.7 + long * (1 - 0.16 * g * g), p[2] + 5 * (1 if i % 2 else -1)); T, K = [], []; tone = tones[i % len(tones)]; A = np.array(p, float) + (g * r * 0.45, r * 0.6, 3 * (1 if i % 2 else -1)); d = np.array(e) - A; o = np.array([-d[1], d[0], 0]) / np.hypot(d[0], d[1])
        for z, side in ((4.5, 1), (-4.5, -1)):
            f = [at(*(A + o * w * 0.45 + (0, 0, z))), at(*(A - o * w * 0.45 + (0, 0, z))), at(*(np.array(e) - o * w * 1.25 + (0, 0, z))), at(*(np.array(e) + o * w * 1.25 + (0, 0, z)))]; h = facing(f, TOWARD * side); T.append(h); q = [light(tone, -0.7)] * 2 + [light(tone, 0.35 - 0.3 * g)] * 2; K.append(q if h is f else q[::-1])
        for x, y in ((0, 3), (1, 2), (2, 3)):
            B = [A + o * w * 0.45, A - o * w * 0.45, np.array(e) - o * w * 1.25, np.array(e) + o * w * 1.25]; f = [at(*(B[x] + (0, 0, 4.5))), at(*(B[y] + (0, 0, 4.5))), at(*(B[y] - (0, 0, 4.5))), at(*(B[x] - (0, 0, 4.5)))]; T.append(facing(f, (f[0] + f[1]) / 2 - at(*((A + np.array(e)) / 2)))); K.append(light(tone, -0.3))
        facets(k, f"{name}s{i}", T, K, bone, share=share)


def binding(k, at, x, y, r, tones, bone="body", lean=5):
    """Ribbon wound round the stick at the neck: a turn to each tone, a little askew."""
    for i, tone in enumerate(tones):
        a = np.linspace(0, 2 * math.pi, 22, endpoint=False); h = 9.5; yy = y + i * 15; V, K, F = [], [], []
        for dy, g in ((-h, 0.9), (-h * 0.5, 1.08), (h * 0.5, 1.08), (h, 0.9)):
            V.append(at(x + np.cos(a) * r * g, yy + dy + np.cos(a) * lean * (1 if i % 2 else -1), np.sin(a) * r * g)); K.append(np.array([light(tone, -0.4 * math.cos(t) - 0.35 * abs(dy / h) + 0.2) for t in a]))
        F = [[j * 22 + q, j * 22 + (q + 1) % 22, (j + 1) * 22 + (q + 1) % 22, (j + 1) * 22 + q] for j in range(3) for q in range(22)] + [list(range(22))[::-1], [66 + q for q in range(22)]]; m.tint(k, f"bound{i}", outward((np.vstack(V), F)), np.vstack(K), bone, surface="cloth")


def round_eye(u, v):
    """A round brown eye, darker above, with a great light on the picture's upper left and a warm one below."""
    K = mix(np.tile(srgb(BROWN), (len(u), 1)), INK, smoothstep(-0.5, 0.35, v)); K[((u) / 0.4) ** 2 + ((v + 0.62) / 0.24) ** 2 < 1] = srgb("#8A4A2C"); K[((u + 0.24) / 0.36) ** 2 + ((v - 0.36) / 0.32) ** 2 < 1] = (1, 1, 1); return K


# ==== Steluta ======================================================================================================================
FRONT = (((517, 106), "red"), ((686, 224), "silver"), ((762, 372), "red"), ((684, 560), "red"), ((410, 610), "red"), ((260, 394), "red"), ((356, 244), "silver"))
REAR = (((626, 156), "silver"), ((729, 266), "red"), ((731, 481), "silver"), ((612, 604), "silver"), ((460, 620), "silver"), ((310, 510), "silver"), ((288, 270), "red"), ((391, 162), "silver"))
GLOWS = (CANDLE, CANDLEMID, CANDLEEDGE, CANDLEDEEP)


def star(k, at, c=C, front=FRONT, rear=REAR, edge=None, gold=None, half=(74, 62), r0=(97, 74)):
    """The two tiers, laid from the back forward so that no two points stand in one plane."""
    for i, (tip, tone) in enumerate(rear):
        point(k, at, f"rear{i}", c, tip, half[1], r0[1], TONES[tone], 26, 26, t=-34 - 3 * (i % 2), tipt=-34, edge=edge, gold=gold)
    for i, (tip, tone) in enumerate(front):
        point(k, at, f"front{i}", c, tip, half[0], r0[0], TONES[tone], 31, 22, t=4 + 5 * (i % 3), tipt=-6, edge=edge, gold=gold)


def steluta(src, out):
    k = Kit(src, coat="cloth"); at = AT; star(k, at)
    w = Window(k, at, C, 113, 92, 64, 17, (FRAME, FRAMELT, FRAMEDK), GLOWS, turn=-6)
    boss(k, at, C, 92, -48, 40, (TONES["red"],), n=14, turn=-6)
    stick(k, at, ((543, 480, -14), (533, 560, -8), (527, 680, -4), (533, 780, -6), (522, 893, -2)), (21, 21, 20.5, 22, 23), (((536, 772, 0), (552, 752, 8), (560, 730, 12)), (15, 13, 11.5)))
    binding(k, at, 534, 524, 25, (TONES["silver"], TONES["red"], TONES["silver"]))
    hang = lambda P: (lambda w_: {"ribbons": w_, "body": 1 - w_})(smoothstep(548, 640, at.back(P)[1]) * 0.9)
    for i, (L, tone) in enumerate((([(520, 552, 14), (500, 590, 26), (478, 632, 24), (456, 676, 16)], "silver"), ([(526, 556, 20), (506, 606, 36), (484, 652, 34), (492, 706, 26)], "red"), ([(546, 552, 18), (566, 596, 32), (586, 640, 34), (578, 712, 26)], "silver"), ([(550, 548, 10), (572, 578, 22), (590, 612, 20), (604, 652, 10)], "red"))):
        ribbon(k, at, f"tail{i}", L, (9, 13, 13), TONES[tone], "ribbons", share=hang, twist=25)
    tassel(k, at, "tasselL", (407, 620, -4), 66, (TONES["silver"], TONES["red"], TONES["silver"]), TONES["silver"], "body", lean=-0.16); tassel(k, at, "tasselR", (616, 612, -30), 62, (TONES["red"], TONES["silver"], TONES["red"]), TONES["red"], "body", lean=0.2)
    w.band("mouth", [(530, 418), (537, 427), (546, 427), (552, 419), (558, 427), (567, 427), (574, 418)], [2.0, 3.6, 3.6, 3.6, 3.6, 3.6, 2.0], INK, lift=w.lift + 0.0006)
    for g in (-1, 1):
        w.patch(f"cheek{g}", cl.oval((551 + g * 57, 421), (15, 9), 20), "#F7A878", centre=(551 + g * 57, 421), rings=1); k.parts[-1]["glow"] = "#F7A878"
    u_.build(k, None)
    fl.eyes(w, ((517, 390), (585, 388)), (18, 24), round_eye, INK, w=5.2, lift=0.0008)
    k.export(out)


if __name__ == "__main__":
    steluta(*args())
