# Apricharge (No. 6101 of our own, grown from Electrode-Hisui) sculpted from nothing on the skeleton and clips of the
# game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/apricharge.py -- <the export's Apricharge.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/6101-Apricharge.jpg): the wooden ball ripened into a living Apricorn:
# red above and white below, its band a thick rope of twisted wood that breaks off at each gap, its shell split into
# segments with lightning in the dark between them, slanted lit eyes and a jagged lit grin, a gnarled stalk rooted on its
# crown with two broad drooping leaves, and stubs of root for feet.
# Helpers other scripts may take: segmented (a ball split by gaps, in one piece), root (a ridged length of wood on any
# line, its outer side told at every point), leafy (a broad ribbed leaf hanging along a curve).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args

gr = sibling("glacirune"); Bird, ramp = gr.Bird, gr.ramp
cutout = sibling("totemsight").cutout
ex = sibling("excavabbit"); solid, eyes_of = ex.solid, ex.eyes_of
brush = sibling("pyropaladin").brush

RED, REDDK, CREAM, CREAMDK = "#C24E2E", "#8E3820", "#D6D0C0", "#A89F8C"
WOOD = ("#1B150F", "#42352A", "#64523F")
LEAF = ("#2F5A1E", "#549232", "#9BCB66")
GAP, GAPLT, SPARK, GOLD, INK = "#2A1C0A", "#6E511D", "#FFE66A", "#E6B63C", "#24150C"

# --- the ball, and the drawing's own pixels on it: the ball's middle at (520, 632), its radius 315, the face turned 30.7
#     degrees from the drawing's viewer; the model is the drawing's mirror image, since the game looks from +X -------------
C, R = np.array([0, 0, 0.283]), 0.262
GAPS = ((66.0, -90, 90, 0.0275), (-86.0, -90, 90, 0.0245), (-9.0, -90, -6, 0.0235))      # azimuth, from and to, half width


def px(X, Y):
    """A place of the drawing as (degrees toward +X from the face, degrees up)."""
    x, z = (X - 520) / 315, (632 - Y) / 315
    return -(math.degrees(math.atan2(x, math.sqrt(max(1 - x * x - z * z, 0.0)))) - 30.7), math.degrees(math.asin(z))


def way(a, e):
    a, e = np.radians(a), np.radians(e)
    return np.stack([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)], -1)


def cut_at(a, e):
    """How deep in a gap a place is (0 on the shell, 1 on its floor) and how far its edge is off."""
    deep, far = np.zeros_like(a), np.full_like(a, 9.0)
    for a0, lo, hi, w in GAPS:
        mid = a0 + 3.2 * np.sin(e * 0.075 + a0) + 1.3 * np.sin(e * 0.21 + 2 * a0)
        d = np.abs((a - mid + 180) % 360 - 180) * math.pi / 180 * np.cos(np.radians(e)) * R
        h = w * np.clip((hi - e) / 14, 0, 1) * (0.72 + 0.28 * np.cos(np.radians(e)))
        deep = np.maximum(deep, (1 - smoothstep(h - 0.004, h + 0.004, d)) * (e < hi + 1)); far = np.minimum(far, d - h + 9.0 * (e > hi) + 0.05 * np.clip((e - hi + 14) / 14, 0, 1))
    return deep, far


def skin_at(a, e, l=0.0, floor=True):
    """The ball's surface: floor False passes over the gaps."""
    a, e = np.asarray(a, float), np.asarray(e, float); deep, far = cut_at(a, e)
    r = R * (1 - 0.05 * np.exp(-(np.maximum(far, 0) / 0.022) ** 1.5) * (1 if floor else 0.3)) - (0.026 * deep if floor else 0)
    return C + way(a, e) * (r + l)[..., None]


def segmented(nu=360, nv=170):
    """The ball in one closed piece, its gaps sunk into it."""
    e = np.linspace(-89.3, 89.3, nv); a = np.linspace(0, 360, nu, endpoint=False)
    E, A = np.meshgrid(e, a, indexing="ij")
    return solid(skin_at(A, E))


def of(P):
    d = P - C; n = np.linalg.norm(d, axis=1)
    return np.degrees(np.arctan2(d[:, 0], -d[:, 1])), np.degrees(np.arcsin(np.clip(d[:, 2] / n, -1, 1)))


def band_line(a):
    """The wooden band's middle, degrees up: low under the grin, rising to each gap's side."""
    a = (np.asarray(a, float) + 180) % 360 - 180
    return np.interp(a, [-180, -130, -96, -80, -50, -15, 5, 35, 56, 76, 100, 140, 180], [-1, -4, 3, 7, 4, -7, -10.5, -8, 6, 6, -4, 1, -1])


def root(b, name, P, wide, thick, face, bone="body", tones=WOOD, ridges=5, twist=1.0, n=40, m=26, seed=0.0, deep=0.17, mirror=False, surface="shell"):
    """A ridged length of wood along P: wide and thick half its size at each point (nought at an end makes a point), face its
    outer side, one direction or one a point; dark in the furrows that wind along it."""
    L = spline(P, n=n); t = np.linspace(0, 1, n); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = np.asarray(face, float)
    N = np.tile(unit(*N), (n, 1)) if N.ndim == 1 else np.stack([np.interp(t, np.linspace(0, 1, len(N)), N[:, i]) for i in range(3)], 1)
    N = N - T * (N * T).sum(1, keepdims=True); N /= np.linalg.norm(N, axis=1, keepdims=True); A = np.cross(T, N)
    f = lambda q: np.maximum(np.interp(t, np.linspace(0, 1, len(q)), q), 0.0012); w, h = f(wide), f(thick)
    a = np.linspace(0, 2 * math.pi, m, endpoint=False)
    p = ridges * a[None] + twist * 2 * math.pi * t[:, None] + 0.9 * np.sin(2 * a[None] + 7 * t[:, None] + seed) + 0.5 * np.sin(17 * t[:, None] + seed)
    r = np.abs(np.cos(p / 2)) ** 0.7; g = (1 - deep + deep * r) * (1 + 0.05 * np.sin(9 * t[:, None] + 2 * a[None] + seed))
    V, F = solid(L[:, None] + A[:, None] * (np.cos(a)[None] * w[:, None] * g)[..., None] + N[:, None] * (np.sin(a)[None] * h[:, None] * g)[..., None])
    C_ = ramp(np.clip(r.ravel() * 1.05 - 0.08, 0, 1), [(0, tones[0]), (0.42, tones[1]), (0.8, tones[1]), (1, tones[2])]); C_ = np.vstack([C_, C_[:1], C_[-1:]])
    b.add(name, (V, F), None, bone, tint=C_, fuse=False, mirror=mirror, surface=surface)


def leafy(b, name, P, wide, up, bone="body", tones=LEAF, cup=0.3, thick=0.009, n=26, m=15, wave=0.05, veins=6):
    """A broad pointed leaf along the curve P: wide half its width at each point, up the way its upper face looks at each end
    of it; its sides fall by cup of its width, its rib and side veins stand paler."""
    L = spline(P, n=n); t = np.linspace(0, 1, n); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    U = np.asarray(up, float); U = np.stack([np.interp(t, np.linspace(0, 1, len(U)), U[:, i]) for i in range(3)], 1)
    N = U - T * (U * T).sum(1, keepdims=True); N /= np.linalg.norm(N, axis=1, keepdims=True); S = np.cross(N, T)
    w = np.maximum(np.interp(t, np.linspace(0, 1, len(wide)), wide), 0.0015); u = np.linspace(-1, 1, m)
    drop = -cup * np.abs(u)[None] ** 1.6 * w[:, None] + wave * w[:, None] * np.sin(t[:, None] * 11 + 2.6 * np.sign(u)[None]) * np.abs(u)[None] ** 2
    M = L[:, None] + S[:, None] * (u[None] * w[:, None])[..., None] + N[:, None] * drop[..., None]
    h = thick * (0.35 + 0.65 * (1 - np.abs(u) ** 3)); top, low = M + N[:, None] * (h / 2)[None, :, None], M - N[:, None] * (h / 2)[None, :, None]
    V, F = solid(np.concatenate([top, low[:, ::-1]], 1))
    g = np.abs(u)[None] * np.ones((n, 1)); q = t[:, None] - 0.17 * g; vein = np.exp(-((((q * veins) % 1.0) - 0.5) / 0.13) ** 2) * (g < 0.9) * (g > 0.05) * 0.9
    rib = np.exp(-(g / 0.09) ** 2); base = ramp(np.clip(0.52 - 0.34 * g ** 3 + 0.12 * (u[None] > 0), 0, 1).ravel(), [(0, tones[0]), (0.5, tones[1]), (1, tones[2])]).reshape(n, m, 3)
    lt = np.clip(np.maximum(rib, vein * 0.8), 0, 1)[..., None] * 0.8; top_ = base * (1 - lt) + srgb(tones[2]) * lt; low_ = base * 0.62
    K = np.concatenate([top_, low_[:, ::-1]], 1).reshape(-1, 3); K = np.vstack([K, K[:1], K[-1:]])
    b.add(name, (V, F), None, bone, tint=np.clip(K, 0, 1), fuse=False, surface="leaf")


def add_ball(b):
    b.add("ball", segmented(), RED, "body")
    # the brow over each eye and the cheek at each end of the grin, risen a little out of the shell
    for s in (1, -1):
        L = [skin_at(np.array(s * a), np.array(e), -0.012) for a, e in (px(520, 428), px(560, 420), px(604, 440), px(634, 470))]
        b.add(f"brow{s}", tube(L, [0.012, 0.0205, 0.023, 0.016]), RED, "body")
        L = [skin_at(np.array(s * a), np.array(e), -0.015) for a, e in (px(478, 470), px(484, 500), px(510, 540))]
        b.add(f"cheek{s}", tube(L, [0.013, 0.02, 0.014]), RED, "body")

    def white(P):
        a, e = of(P); return inside(e - band_line(a), 0.6)
    b.paint(white, CREAM)
    # the shell's own creases and the shade under it
    b.paint(lambda P: 0.55 * smoothstep(-34, -66, of(P)[1]), CREAMDK)
    for a0, e0, e1, c in ((27, -24, -52, CREAMDK), (100, -20, -48, CREAMDK), (150, -18, -42, CREAMDK), (-60, -16, -44, CREAMDK), (-140, -20, -52, CREAMDK), (-175, 16, 44, REDDK), (118, 14, 40, REDDK), (45, 6, 22, REDDK), (-50, 12, 34, REDDK), (-125, 10, 36, REDDK)):
        at = lambda u, v, l: skin_at(np.asarray(u) * 100, np.asarray(v) * 100, np.asarray(l), False)
        b.add(f"line{a0}", cutout(at, brush([(a0 / 100, e0 / 100), (a0 / 100 + 0.018, (e0 * 0.6 + e1 * 0.4) / 100), (a0 / 100 + 0.055, e1 / 100)], 0.0085, (0.2, 1, 0.6, 0.1), n=9), 0.0022, 0.008, 0.05), c, "body", fuse=False)
    b.paint(lambda P: 0.4 * np.exp(-(np.maximum(cut_at(*of(P))[1], 0) / 0.012) ** 2) * (of(P)[1] > band_line(of(P)[0])), REDDK)
    gap = lambda P: smoothstep(-0.0035, 0.0015, -cut_at(*of(P))[1])
    b.paint(gap, GAP)
    b.paint(lambda P: 0.9 * smoothstep(0.008, 0.017, -cut_at(*of(P))[1]), GAPLT)


def add_light(b):
    """The lightning in the gaps: one jagged line down each and a few short forks."""
    n = 0
    for (a0, lo, hi, w), e0, e1, k in zip(GAPS, (52, 50, -20), (-66, -62, -68), (15, 14, 7)):
        rs = np.random.RandomState(int(a0) + 300); L = []
        for i in range(k):
            e = e0 + (e1 - e0) * i / (k - 1); mid = a0 + 3.2 * math.sin(e * 0.075 + a0) + 1.3 * math.sin(e * 0.21 + 2 * a0)
            L.append((mid, e, (0.5 * (1 if i % 2 else -1) * rs.uniform(0.3, 1.0)) * w))
        at = lambda u, v, l: skin_at(u / (np.cos(np.radians(v * 100)) * R) * 180 / math.pi, v * 100, l)
        flat = lambda a, e, o: ((a * math.pi / 180) * math.cos(math.radians(e)) * R + o, e / 100)
        # drawn in metres across and hundredths of a degree up, so its width is even
        Q = [np.array([o, math.radians(e) * R]) for a, e, o in L]
        def on(u, v, l, a0=a0):
            e = np.degrees(np.asarray(v) / R); mid = a0 + 3.2 * np.sin(e * 0.075 + a0) + 1.3 * np.sin(e * 0.21 + 2 * a0)
            return skin_at(mid + np.asarray(u) / (np.cos(np.radians(e)) * R) * 180 / math.pi, e, np.asarray(l))
        b.add(f"flash{n}", cutout(on, brush(Q, 0.0034, (0.3, 1, 0.8, 1, 0.3)), 0.0065, 0.006, 0.02), SPARK, "body", fuse=False, glow=SPARK); n += 1
        for i in range(2, k - 1, 3):
            o, v = Q[i]; s = -1 if o > 0 else 1
            b.add(f"flash{n}", cutout(on, brush([(o, v), (o + s * w * 0.7, v - 0.012), (o + s * w * 0.55, v - 0.02), (o + s * w * 1.25, v - 0.031)], 0.0026, (1, 0.8, 0.7, 0.1)), 0.0095, 0.006, 0.02), SPARK, "body", fuse=False, glow=SPARK); n += 1


MOUTH = [(497, 490), (520, 512), (545, 525), (557, 527), (573, 546), (590, 534), (600, 534), (622, 560), (638, 540), (680, 537), (712, 526), (720, 524), (735, 538), (743, 512), (755, 498), (770, 477),
         (768, 510), (752, 548), (736, 566), (722, 555), (715, 558), (700, 580), (660, 588), (615, 588), (600, 567), (588, 567), (580, 577), (555, 560), (528, 533)]


def add_face(b):
    """The grin: an ink rim, a lit hollow whose light is strongest in its middle, one line of lightning."""
    at = lambda u, v, l: skin_at(np.asarray(u) * 100, np.asarray(v) * 100, np.asarray(l), False)
    M = [px(*p) for p in MOUTH]; c = np.mean(M, 0); O = [(a / 100, e / 100) for a, e in M]
    big = []
    for i in range(len(O)):                                      # the rim stands the same way off all round
        p, q, r = np.array(O[i - 1]), np.array(O[i]), np.array(O[(i + 1) % len(O)]); d = unit(*(r - p), 0)[:2]; big.append(tuple(q + np.array([-d[1], d[0]]) * 0.017))
    if abs(poly_area(big)) < abs(poly_area(O)):
        big = [tuple(2 * np.array(q) - np.array(p)) for p, q in zip(big, O)]
    b.add("mouthrim", cutout(at, big, 0.003, 0.008, 0.06), INK, "body", fuse=False)
    V, F = cutout(at, O, 0.0055, 0.006, 0.05); a, e = of(V)
    b.add("mouth", (V, F), None, "body", tint=ramp(np.hypot((a - c[0]) / 34, (e - c[1] + 3) / 26), [(0, "#FFE9A0"), (0.45, "#EDC860"), (0.8, "#B88A2C"), (1.1, "#6E511D")]), fuse=False, glow=GOLD)
    z = [(533, 533), (552, 536), (563, 555), (575, 560), (600, 552), (612, 570), (638, 578), (655, 558), (668, 556), (680, 572), (696, 552), (708, 543), (720, 548), (736, 546), (744, 524), (757, 520)]
    b.add("mouthflash", cutout(at, brush([(q[0] / 100, q[1] / 100) for q in (px(*p) for p in z)], 0.013, (0.4, 1, 0.8, 1, 0.3)), 0.0082, 0.006, 0.08), "#FFFBD8", "body", fuse=False, glow="#FFF6B0")
    # the crease that is each brow, from the eye's outer corner down to the nose and up again, and the end of the grin
    for s in (1, -1):
        m = lambda P: [(s * q[0] / 100, q[1] / 100) for q in (px(*p) for p in P)]
        b.add(f"crease{s}", cutout(at, brush(m([(508, 447), (538, 440), (575, 453), (612, 477), (632, 488), (646, 468), (641, 446)]), 0.012, (0.2, 0.9, 1, 1, 0.9, 0.2), n=22), 0.0075, 0.014, 0.05), INK, "body", fuse=False)
        b.add(f"corner{s}", cutout(at, brush(m([(505, 484), (494, 482), (487, 494)]), 0.009, (0.3, 1, 0.3), n=9), 0.005, 0.012, 0.05), INK, "body", fuse=False)


def poly_area(O):
    O = np.array(O); return 0.5 * (O[:, 0] * np.roll(O[:, 1], -1) - np.roll(O[:, 0], -1) * O[:, 1]).sum()


def add_wood(b):
    # the band, one length from gap to gap, its ends curled up and in
    for i, (a0, a1) in enumerate(((-80.5, 58.5), (74.5, 266.5))):
        a = np.linspace(a0, a1, 15); e = band_line(a); e[0] += 5; e[-1] += 5
        N = way(a, e); w = np.array([0.027, 0.035, 0.04] + [0.0385 + 0.004 * math.sin(2.1 * j + i) for j in range(9)] + [0.04, 0.035, 0.027])
        P = C + N * (R + np.array([-0.012, 0.0, 0.007] + [0.01] * 9 + [0.007, 0.0, -0.012]))[:, None]
        root(b, f"band{i}", P, w, w * 0.62, N, ridges=5, twist=2.3 - i * 0.5, n=90, m=34, seed=i * 2.0, deep=0.2)
    # the stalk, its roots over the crown, its one stub of a twig
    top = C + (0, 0, R); D = unit(0.853, 0.522, 0)
    at = lambda h, z, y=0.0: top + D * h + np.array([0.522, -0.853, 0]) * y + np.array([0, 0, z])
    root(b, "stalk", [at(0.0, -0.014), at(-0.006, 0.025), at(-0.02, 0.066), at(-0.008, 0.1), at(0.02, 0.134), at(0.038, 0.168), at(0.036, 0.199)],
         [0.056, 0.044, 0.031, 0.028, 0.025, 0.017, 0.002], [0.056, 0.044, 0.031, 0.028, 0.025, 0.017, 0.002], (0.52, -0.85, 0.1), ridges=5, twist=0.8, n=46, seed=1.0, deep=0.2)
    root(b, "stub", [at(-0.016, 0.062), at(-0.034, 0.078), at(-0.042, 0.092)], [0.017, 0.015, 0.0115], [0.017, 0.015, 0.0115], (0.52, -0.85, 0.1), ridges=3, twist=0.2, n=10, m=16)
    for i, (a, e1, w) in enumerate(((8, 44, 0.021), (64, 52, 0.023), (126, 46, 0.02), (196, 49, 0.021), (258, 45, 0.02), (312, 51, 0.021))):
        E = np.linspace(86, e1, 6); A = a + np.array([0, 0, 2, 7, 4, 10]) * (1 if i % 2 else -1); N = way(A, E)
        P = C + N * (R + np.array([0.036, 0.022, 0.009, 0.006, 0.005, 0.002]))[:, None]
        root(b, f"claw{i}", P, [w * 1.3, w * 1.25, w, w * 0.82, w * 0.6, 0.004], [w, w * 0.9, w * 0.72, w * 0.62, w * 0.46, 0.003], N, ridges=3, twist=0.5, n=22, m=18, seed=i * 1.3)
    # two leaves, broad to both of the game's cameras
    o = at(0.012, 0.118); q = np.array([0, 0, 1.0]); f = np.array([0.522, -0.853, 0])
    for i, (s, pts) in enumerate(((1, ((0, 0), (0.05, 0.047), (0.105, 0.064), (0.152, 0.03), (0.158, -0.052))), (-1, ((0, 0), (0.046, 0.05), (0.1, 0.06), (0.146, 0.022), (0.15, -0.058))))):
        P = [o + D * s * (h - 0.01) + q * z + f * (0.005 + 0.02 * j / 4) * (1 if i else -0.6) for j, (h, z) in enumerate(pts)]
        leafy(b, f"leaf{i}", P, [0.006, 0.03, 0.05, 0.053, 0.043, 0.022, 0.0], [q + f * 1.3, q + f * 0.9 + D * s * 0.2, q * 0.7 + f * 0.8 + D * s * 0.6, f * 0.8 + D * s])
    # stubs of root for feet, three toes each
    for i, a in enumerate((50, -50, 133, -133)):
        d = way(np.array(a), np.array(0.0)); side = np.array([-d[1], d[0], 0]); base = C + way(np.array(a), np.array(-60.0)) * (R - 0.02)
        k = base + d * 0.026 + (0, 0, -0.012); k[2] = 0.034
        root(b, f"leg{i}", [base, (base + k) / 2 + d * 0.006, k], [0.036, 0.034, 0.03], [0.036, 0.034, 0.028], d, "root" if False else "body", ridges=4, twist=0.3, n=12, m=20, seed=i)
        for j, (y, L) in enumerate(((-0.9, 0.05), (0.05, 0.064), (0.95, 0.05))):
            g = unit(*(d + side * y)); P = [k + g * 0.004 + (0, 0, 0.002), k + g * L * 0.5 + (0, 0, -0.006), k + g * L + (0, 0, -0.019)]
            root(b, f"toe{i}{j}", P, [0.02, 0.0175, 0.0105], [0.019, 0.0165, 0.0095], (0, 0, 1), ridges=3, twist=0.3, n=12, m=16, seed=i + j)


EYE = [(538, 444), (556, 446), (582, 461), (613, 480), (601, 490), (579, 495.5), (558, 491), (545, 477), (538, 460)]


def apricharge(src, out):
    k = Kit(src, coat="shell"); b = Bird(k)
    add_ball(b); add_light(b); add_face(b); add_wood(b)
    b.build(voxel=0.0063, smooth=2, band=0.004)
    # the eyes: slanted almonds of light
    P, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F)
    E = np.array([px(*p) for p in EYE]); c = (E.min(0) + E.max(0)) / 2; p = skin_at(np.array(c[0]), np.array(c[1])); n = way(np.array(c[0]), np.array(c[1]))
    half = (0.0385, 0.0265); g = np.radians(E - c) * R * np.array([math.cos(math.radians(c[1])), 1]) * 1.12
    O = [(u / half[0], v / half[1]) for u, v in g]
    glowing = lambda u, v: ramp(np.hypot(u / 1.0, (v + 0.15) / 0.8), [(0, "#FFFFE0"), (0.5, "#FFF9A8"), (0.75, "#FFE352"), (1.1, "#F0B830")])
    eyes_of(b, tree, p, n, half, O, [(None, glowing, "#FFE352")], INK, brow=(0.18, 0.55), line=0.34, fine=0.012, head="body", rim=1.2, shut=INK)
    k.export(out)


if __name__ == "__main__":
    apricharge(*args())
