# Froslass sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/froslass.py -- <the export's Froslass.glb> <out.glb>
#
# From the references: a snow woman, hollow and white. A great round head like a mask with a hood swept back to a point,
# blue hair beneath it, two crystals of ice on her brow, a purple mark in its middle, a purple hollow round each eye and a
# ragged purple edge under it, the eyes half yellow and half blue under a heavy lid; from the sides of the head, two thin
# arms that widen into sleeves with a field of blue and a snowflake's cell, one hanging, one lifted to her mouth; a
# slender body in a red sash with its bow behind, and a skirt that swells and ends in a point.
# She is turned 20 degrees toward -X, which gives the front camera the 3D picture's own view of her: outlines and marks
# are traced in its pixels. What is on the camera's plane is px(X, Y, away); the head's marks are cast from it.
# For others: cushion (one closed pad of flesh from an outline in pixels, its colours those of its own points, crisp
# along every field's edge), rig (loose pieces weighted by place).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from sculptkit import Kit, ell, tube, hull, on_ell, srgb, inside, smoothstep, unit, spline, outward, sibling, args

fi = sibling("finneon")
Swim, Bird, pad, ramp, eyes_of, so, cutout = fi.Swim, fi.Bird, fi.pad, fi.ramp, fi.eyes_of, fi.so, fi.cutout


# ==== a pad of one piece ==========================================================================================================
def within(P, poly):
    """Which places lie in a polygon."""
    P, Q = np.asarray(P, float), np.array(poly, float); I = np.zeros(len(P), bool)
    for a, c in zip(Q, np.roll(Q, -1, 0)):
        y = (a[1] > P[:, 1]) != (c[1] > P[:, 1]); I ^= y & (P[:, 0] < (c[0] - a[0]) * (P[:, 1] - a[1]) / (c[1] - a[1] if c[1] != a[1] else 1e-9) + a[0])
    return I


def far_from(P, L):
    """How far each place is from an open line."""
    a, d = np.array(L[:-1], float), np.diff(np.array(L, float), axis=0); q = np.empty(len(P))
    for i in range(0, len(P), 4000):
        p = P[i:i + 4000]; w = np.clip(((p[:, None] - a[None]) * d[None]).sum(2) / np.maximum((d * d).sum(1), 1e-9), 0, 1); q[i:i + 4000] = np.sqrt(((p[:, None] - a[None] - w[..., None] * d[None]) ** 2).sum(2)).min(1)
    return q


def clean(L):
    """A line with no place told twice running, nor its last the same as its first."""
    L = np.array(L, float); L = L[np.concatenate([[True], np.abs(np.diff(L, axis=0)).sum(1) > 1e-6])]
    return L[:-1] if len(L) > 3 and np.abs(L[0] - L[-1]).sum() < 1e-6 else L


def dense(L, step):
    """A closed line with no side longer than step, so that it follows whatever the pad is bent to."""
    R = []
    for a, c in zip(L, np.roll(L, -1, 0)):
        m = max(int(math.ceil(np.linalg.norm(c - a) / step)), 1); R += [a + (c - a) * i / m for i in range(m)]
    return np.array(R)


def beside(L, d, closed=False):
    """A line moved d to its side, corners and all."""
    L = np.array(L, float); E = np.vstack([L, L[:1]]) if closed else L; t = np.diff(E, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); n = np.stack([t[:, 1], -t[:, 0]], 1)
    p, q = (np.roll(n, 1, 0), n) if closed else (np.vstack([n[:1], n]), np.vstack([n, n[-1:]])); m = p + q; m /= np.linalg.norm(m, axis=1, keepdims=True) + 1e-9
    return L + m * (np.minimum(1 / np.maximum((m * q).sum(1), 0.4), 1.8) * d)[:, None]


def curve(P, per=5, closed=False):
    return [tuple(q[:2]) for q in spline([(x, y, 0) for x, y in P], per=per, closed=closed)]


def cushion(at, outline, ground, fields=(), lines=(), thick=0.02, round_=16.0, step=8.0, edge=0.0, hole=None, seam=0.7):
    """
    A closed pad between two faces: at(u, v, lift) its middle surface, outline its rim in u, v; ground its colour and fields
    [(polygon, colour)] laid over it in turn, lines [(points, width, colour)] drawn on it, all as colours of its own points
    with two rows of them seam apart along every edge. A colour may be a function of the places. thick: half its thickness
    at round_ from the rim and further in; edge: half the rim's own; hole: an opening right through. Returns shape and tint.
    """
    O = clean(outline); loops = [O] + ([clean(hole)] if hole is not None else [])
    strokes = []
    for L, w, c in lines:                                                                           # a line is a slender field
        L = clean(L); m = len(L); k = w / 2 * np.interp(np.linspace(0, 1, m), [0, 0.15, 0.85, 1], [0.35, 1, 1, 0.35]); t = np.gradient(L, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); n = np.stack([t[:, 1], -t[:, 0]], 1) * k[:, None]
        strokes.append((np.vstack([L + n, (L - n)[::-1]]), c))
    F_ = [(clean(p), c) for p, c in list(fields) + strokes]; rows = [dense(beside(p, d, True), step) for p, _ in F_ for d in (-seam, seam)]
    rim = [np.vstack([q, q[:1]]) for q in loops]; lo, hi = O.min(0), O.max(0); X, Y = np.meshgrid(np.arange(lo[0], hi[0], step), np.arange(lo[1], hi[1], step)); X = X + (np.arange(X.shape[0]) % 2)[:, None] * step / 2; G = np.stack([X.ravel(), Y.ravel()], 1)
    solid = lambda P: within(P, O) & (~within(P, hole) if hole is not None else True)
    keep = solid(G) & np.all([far_from(G, r) > step * 0.55 for r in rim], 0)
    for p, _ in F_:
        keep &= far_from(G, np.vstack([p, p[:1]])) > step * 0.4
    G = G[keep]; V, E, at_ = [], [], 0
    for q in loops + rows:
        V += [Vector(p) for p in np.asarray(q, float).tolist()]; E += [(at_ + i, at_ + (i + 1) % len(q)) for i in range(len(q))]; at_ += len(q)
    P, _, T, *_ = delaunay_2d_cdt(V + [Vector(p) for p in G.tolist()], E, [], 0, 1e-4); P = np.array([tuple(p) for p in P]); T = np.array([t for t in T], int)
    a, c = P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]; T = T[solid(P[T].mean(1)) & (np.abs(a[:, 0] * c[:, 1] - a[:, 1] * c[:, 0]) > 1e-3)].tolist()
    use = sorted({i for t in T for i in t}); new = {i: j for j, i in enumerate(use)}; P = P[use]; T = [[new[i] for i in t] for t in T]; n = len(P)
    away = np.min([far_from(P, r) for r in rim], 0); g = np.clip(away / round_, 0, 1); h = edge + (thick - edge) * np.sqrt(g * (2 - g)); ends = {}
    for t in T:
        for i, j in zip(t, t[1:] + t[:1]):
            ends[(i, j)] = 1
    F = [list(t) for t in T] + [[i + n for i in t[::-1]] for t in T]
    B = [(i, j) for i, j in ends if (j, i) not in ends]
    if edge > 0:                                                                                    # a rim with its own flat side
        F += [[j, i, i + n, j + n] for i, j in B]; at2 = at(P[:, 0], P[:, 1], h), at(P[:, 0], P[:, 1], -h); Vv = np.vstack(at2); m = np.arange(2 * n)
    else:                                                                                           # one row of points on the rim, both faces' own
        on = {i for e in B for i in e}; m = np.arange(2 * n)
        for i in on:
            m[i + n] = i
        F = [[int(m[i]) for i in f] for f in F]; Vv = np.vstack([at(P[:, 0], P[:, 1], h), at(P[:, 0], P[:, 1], -h)])
    paint = lambda c: c(P) if callable(c) else np.tile(srgb(c), (n, 1)); C = paint(ground)
    for p, c in F_:
        w = within(P, p); C = np.where(w[:, None], paint(c), C)
    C = np.vstack([C, C]); used = np.unique(np.concatenate([np.array(f) for f in F])); inv = np.full(2 * n, -1); inv[used] = np.arange(len(used))
    return outward((Vv[used], [[int(inv[i]) for i in f] for f in F])), C[used]


def rig(b, rules, **kw):
    """The bird's build, after which the loose pieces whose names begin so take their weights from a rule: {name: function of
    their places in the model giving {bone: weights}}."""
    k = b.k; loose = [p for p in k.parts if not p["fuse"] and not p["carve"]]; fused = any(p["fuse"] for p in k.parts); ob = b.build(**kw); at = len(k.surfaces[kw.get("name") or k.name][0]) if fused else 0
    for p in loose:
        m = len(p["V"]); rule = next((r for n, r in rules.items() if p["name"].startswith(n)), None)
        if rule:
            ix = list(range(at, at + m))
            for g in ob.vertex_groups:
                g.remove(ix)
            for bone, w in rule(np.asarray(p["V"])).items():
                w = np.broadcast_to(w, (m,))
                for i in np.nonzero(w > 0.005)[0].tolist():
                    ob.vertex_groups[bone].add([at + i], float(w[i]), "REPLACE")
        at += m
    return ob


# ==== her ===========================================================================================================================
WHITE, WHITE2, WHITE3, BLUE, BLUE2, HAIR, HAIR2, PURPLE, PURPLE2, RED, RED2, CREASE = "#D3DAEB", "#E2E8F4", "#A9B0CC", "#86C8EE", "#A6DCF8", "#5C97BC", "#6FB0D6", "#7A3BAE", "#5F2C92", "#E84708", "#BE3404", "#6E7A8C"
ICE, YELLOW, IRIS, INK = "#8CCDF2", "#F4D638", "#7FC4EC", "#1A1026"
E, N, UP = np.array([0.8526, 0.5225, 0.0]), np.array([-0.5225, 0.8526, 0.0]), np.array([0, 0, 1.0]); S = 0.00177; YAW = 20.0
q_ = math.radians(31.5 + YAW); e_, n_ = np.array([math.cos(q_), math.sin(q_), 0]), np.array([-math.sin(q_), math.cos(q_), 0])       # the same camera seen from her own frame


def px(X, Y, away=0.0):
    return E * (X - 250) * S + N * away + UP * (0.093 + (503 - Y) * S)


def plane(away):
    """The camera's plane, how far away a function of the pixels."""
    def at(u, v, l):
        u, v = np.ravel(u).astype(float), np.ravel(v).astype(float); d = away(u, v) if callable(away) else np.full(len(u), away)
        return E * ((u - 250) * S)[:, None] + N * (d - np.ravel(l))[:, None] + UP * (0.093 + (503 - v) * S)[:, None]
    return at


H, HR = np.array([0, 0, 0.691]), np.array([0.142, 0.15, 0.138])


def seen(P, s=1):
    """Places of her own frame as the picture's pixels (s = -1: from the mirrored camera), and which of them face it."""
    P = np.asarray(P, float) * (s, 1, 1); return np.stack([P @ e_ / S + 250, 503 - (P[:, 2] - 0.093) / S], 1), (P - H) @ n_ < 0.0


def field(poly, sides=(1, -1), soft=1.3):
    """A paint's mask from an outline in the picture's pixels, on both sides of her face."""
    L = np.array(list(poly) + [poly[0]], float)
    def mask(P):
        m = np.zeros(len(P))
        for s in sides:
            q, f = seen(P, s); near = f & (np.abs(q[:, 0] - L[:, 0].mean()) < 90) & (np.abs(q[:, 1] - L[:, 1].mean()) < 90); i = np.nonzero(near)[0]
            d = far_from(q[i], L) * np.where(within(q[i], poly), -1, 1); m[i] = np.maximum(m[i], inside(d, soft))
        return m
    return mask


HOLLOW = curve([(203, 186), (205, 169), (212, 157), (223, 149), (237, 147), (244, 156), (247, 172), (246, 186), (241, 199), (232, 209), (220, 214), (211, 210), (205, 200)], closed=True)
EDGE = [(207, 239), (224, 219), (244, 228), (264, 200), (271, 228), (262, 240), (240, 248), (212, 247)]


def add_head(b):
    b.add("skull", ell(H, HR), WHITE, "head"); b.add("hood", tube([(0, 0.03, 0.722), (0, 0.095, 0.728), (0, 0.15, 0.742), (0, 0.192, 0.766)], [0.12, 0.092, 0.055, 0.013], seg=24), WHITE, "head")
    b.add("hoods", ell((0, 0.075, 0.7), (0.128, 0.09, 0.07)), WHITE, "head"); b.add("hair", ell((0, 0.066, 0.652), (0.118, 0.092, 0.086)), WHITE, "head")
    b.paint(lambda P: 0.8 * smoothstep(0.71, 0.8, P[:, 2]), WHITE2, on=["skull", "hood"]); b.paint(lambda P: 0.5 * smoothstep(0.66, 0.58, P[:, 2]) * (P[:, 2] > 0.5), WHITE3, on=["skull"])
    under = lambda P: inside(P[:, 2] - 0.632 - 0.5 * (P[:, 1] - 0.045), 0.0028) * inside(0.03 - P[:, 1], 0.004) * (P[:, 2] > 0.545)
    b.paint(under, HAIR, on=["skull", "hood", "hair"]); b.paint(lambda P: 0.7 * under(P) * smoothstep(0.62, 0.57, P[:, 2]), HAIR2, on=["skull", "hood", "hair"])
    b.paint(field(HOLLOW), PURPLE, on=["skull"]); b.paint(lambda P: inside(np.abs(P[:, 0]) / 0.0265 + np.abs(P[:, 2] - 0.716) / 0.051 - 1, 0.07) * (P[:, 1] < -0.05), PURPLE, on=["skull"]); b.paint(field(EDGE), PURPLE2, on=["skull"])
    for s in (1, -1):                                                                              # the crystals: six-sided, a point on each
        d = unit(0.36 * s, -0.24, 1); x = unit(*np.cross(d, (0, 1, 0))); y = np.cross(d, x); o = np.array([0.084 * s, -0.071, 0.774])
        r = lambda a, w: x * math.cos(math.radians(a)) * w + y * math.sin(math.radians(a)) * w
        b.add(f"ice{s}", hull([o + r(60 * i + 12, 0.0375) for i in range(6)] + [o + d * (0.052 + 0.006 * (i % 2)) + r(60 * i + 12, 0.0475) for i in range(6)] + [o + d * 0.106 + x * 0.004]), ICE, "head", fuse=False, surface="shell")


BODY = [(252, 228, 9), (252, 249, 10.5), (249, 268, 19), (246, 296, 25), (244, 322, 28.5), (244, 346, 31.5), (246, 370, 37), (251, 400, 46), (256, 430, 51), (258, 458, 45), (256, 482, 27), (253, 503, 3)]


def add_body(b, w):
    w.add("body", tube([px(x, y) for x, y, _ in BODY], [r * S for *_, r in BODY], seg=26, per=8), WHITE, "body"); Y = lambda P: 503 - (P[:, 2] - 0.093) / S
    w.paint(lambda P: inside(np.abs(Y(P) - 246) - 7, 1.4) * inside(np.hypot(P[:, 0], P[:, 1]) - 0.04, 0.005), HAIR2, on=["body"])
    w.paint(lambda P: inside(np.abs(Y(P) - 345.5) - 24, 1.3), RED, on=["body"]); w.paint(lambda P: 0.6 * inside(np.abs(Y(P) - 345.5) - 24, 1.3) * smoothstep(-0.01, 0.05, P @ E), RED2, on=["body"])
    w.paint(lambda P: 0.75 * smoothstep(445, 495, Y(P)), WHITE3, on=["body"]); w.paint(lambda P: 0.6 * smoothstep(290, 255, Y(P)) * (Y(P) > 254), WHITE2, on=["body"])


def tones(a, c, y0, y1):
    return lambda P: ramp((P[:, 1] - y0) / (y1 - y0), [(0, a), (1, c)])


NEAR = curve([(268, 186), (270, 220), (272, 262), (271, 305), (262, 342), (246, 377), (224, 415), (232, 438), (252, 448)]) + curve([(252, 448), (296, 462), (330, 469), (344, 461), (350, 444), (346, 414), (331, 375), (318, 335), (306, 288), (296, 250), (289, 215), (287, 186), (278, 180)])[1:]
NEAR_BLUE = [(293, 372), (324, 367.5), (360, 380), (370, 480), (300, 480), (283, 457), (270, 425), (276, 415), (294, 413), (298, 393), (289, 381)]
FAR = curve([(186, 226), (187, 248), (177, 268), (166, 296), (160, 322), (165, 346), (172, 350)]) + curve([(172, 350), (184, 353), (200, 377), (208, 370), (214, 345), (216, 312), (215, 284), (222, 264), (214, 248), (201, 238), (201, 226)])[1:]
FAR_BLUE = [(188, 287), (196, 295), (207, 308), (222, 313), (222, 390), (172, 390), (173, 349), (170, 322), (174, 311), (182, 318), (188, 312)]


def add_arms(b, w, tree):
    lit = tones(BLUE2, BLUE, 370, 460); snow = tones(WHITE2, WHITE, 200, 440)
    s, c = cushion(plane(lambda u, v: -0.132 + 0.0017 * np.clip(216 - v, 0, 40)), NEAR, snow, [(NEAR_BLUE, lit), ([(262, 384), (277, 382), (286, 392), (282, 404), (267, 407), (258.5, 397)], lit)],
                   [(curve([(306, 393), (320, 394.5), (333, 397)]), 3.0, CREASE), (curve([(296, 424), (320, 431.5), (344, 437)]), 3.0, CREASE)], thick=0.024, round_=17, step=9); w.add("near", s, None, "armR", tint=c, fuse=False)
    lit = tones(BLUE2, BLUE, 290, 370); snow = tones(WHITE2, WHITE, 240, 340)
    s, c = cushion(plane(lambda u, v: -0.075 + 0.0008 * np.clip(262 - v, 0, 40)), FAR, snow, [(FAR_BLUE, lit), ([(178, 277), (183, 285), (183, 299), (177.5, 306), (172, 299), (173, 285)], lit)],
                   [(curve([(192, 318), (195, 336), (194, 360)]), 2.6, CREASE), (curve([(180, 328), (182, 338), (182.5, 348)]), 2.6, CREASE)], thick=0.022, round_=15, step=8); w.add("far", s, None, "armL", tint=c, fuse=False)
    w.add("farup", outward(tube([px(193, 236, -0.05), px(192, 215, -0.02), px(190, 195, 0.02)], [0.0125, 0.0135, 0.014], seg=12)), WHITE, "armL", fuse=False)
    for i, (a, c, d) in enumerate((((236, 414), (208, 433), -0.146), ((240, 424), (219, 446), -0.149), ((250, 434), (231, 458), -0.146))):
        s, u = pad(px(*a, d), px(*c, d), 0.0115, 0.0105, -N, most=0.45, sub=14, seg=12); w.add(f"nearf{i}", s, None, "armR", tint=ramp(u, [(0, WHITE), (1, WHITE2)]), fuse=False)
    for i, (a, c, d) in enumerate((((200, 252), (225, 241), -0.09), ((204, 262), (229, 251), -0.096), ((207, 274), (232, 263), -0.094))):
        s, u = pad(px(*a, d), px(*c, d), 0.0105, 0.0095, -N, most=0.45, sub=14, seg=12); w.add(f"farf{i}", s, None, "armL", tint=ramp(u, [(0, WHITE), (1, WHITE2)]), fuse=False)
    # the bow of the sash, behind her
    bow = curve([(262, 322), (300, 294), (322, 281), (345, 274), (355, 279), (358, 292), (351, 315), (338, 337), (322, 359), (296, 366), (262, 366)], closed=True)
    s, c = cushion(plane(lambda u, v: 0.03 + 0.0004 * (u - 262)), bow, lambda P: ramp((P[:, 0] - 262 + 0.9 * (P[:, 1] - 320)) / 110, [(0, RED), (0.5, RED), (1, RED2)]), thick=0.021, round_=22, step=7); w.add("bow", s, None, "body", tint=c, fuse=False)
    # two folds in the skirt, before and behind
    for i, (L, s) in enumerate((([(257, 446), (266, 465), (276, 480)], 1), ([(236, 440), (244, 466), (252, 488)], -1), ([(270, 420), (276, 446), (274, 474)], -1))):
        def at(u, v, l, s=s):
            R = []
            for x, y, h in zip(np.ravel(u), np.ravel(v), np.ravel(l)):
                o = px(x, y, -0.4 * s); q = tree.ray_cast(Vector(b.back(o)), Vector(b.R.T @ (N * s))); R.append(b.out(np.array(q[0]) + np.array(q[1]) * h) if q[0] is not None else px(x, y))
            return np.array(R)
        w.add(f"fold{i}", cutout(at, so.stroke(L, 3.4), 0.002, 0.005, 9), CREASE, "tail", fuse=False)


LENS = [(-1.05, 0.02), (-0.4, 0.28), (0.3, 0.6), (0.95, 0.9), (1.02, 0.3), (0.9, -0.25), (0.6, -0.68), (0.08, -0.98), (-0.45, -1.02), (-0.75, -0.62)]
FRONT = [(-1.2, 0.2), (-0.3, 0.4), (-0.28, -0.05), (-0.08, -0.55), (0.12, -1.1), (-1.2, -1.2)]


def froslass(src, out):
    k = Kit(src, coat="cloth"); w = Bird(k); b = Swim(k, (0, 0, 0), yaw=YAW)
    add_head(b); add_body(b, w); tree = b.skin(0.0062, 5); add_arms(b, w, tree)
    def weigh(P, W, bi):
        z = P[:, 2]; h = smoothstep(0.535, 0.565, z); t = smoothstep(0.38, 0.26, z); W[:] = 0; W[:, bi["head"]], W[:, bi["tail"]], W[:, bi["body"]] = h, t, 1 - h - t
        return W
    k.weigh = weigh
    # the arms hang from the head, their joints lie lower: what is near the head goes with it
    arm = lambda bone: lambda V: (lambda a: {bone: a, "head": 1 - a})(0.75 * smoothstep(0.67, 0.5, V[:, 2]))
    rig(w, {"near": arm("armR"), "far": arm("armL")}, voxel=0.0062, smooth=5, band=0.004)
    a = math.radians(33); d = np.array([math.sin(a), -math.cos(a), -0.12]); p, n = on_ell(H, HR, d)
    dark = "#241038"
    eyes_of(b, tree, p, n, (0.036, 0.036), LENS, [(None, IRIS, None), (FRONT, YELLOW, None), ([(-0.34, 0.4), (-0.2, 0.4), (-0.18, -0.05), (0.02, -0.55), (0.22, -1.0), (0.1, -1.1), (-0.08, -0.6), (-0.29, -0.08)], INK, None), (so.oval(0.2, 0.5, (0.42, -0.02)), INK, None)], dark, brow=(0.12, 0.62), line=0.22, fine=0.012, rim=1.08, base=0.0,
            lashes=([(-1.35, 0.0), (-0.45, 0.33), (0.4, 0.72), (1.1, 1.06)], 0.0068))
    k.export(out)


if __name__ == "__main__":
    froslass(*args())
