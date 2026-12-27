# Primavian (No. 2567 of our own, grown from Archeops) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/primavian.py -- <the export's Primavian.glb> <out.glb>
# From its drawing and its three views: the first bird, a tall raptor that stands on two strong scaled legs with a sickle
# claw raised on each foot, its neck long and upright, red down the nape, yellow at the sides, taupe before; a long tan
# snout with a toothed grin under a brow of stones, and behind them a burst of red quills; the wings held half folded at
# its sides, short, yellow over red over blue, two clawed fingers at each wrist; plates of stone on the breast, the back,
# the shoulders and the knees; and a long tail that sweeps round to +X and opens in a great fan of the same three colours.
# To be shared: `feathers` (a row of feathers as one sheet, seen from both its sides), `scute` (a smooth pointed stone).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, unit, spline, smoothstep, inside, outward, sibling, args

mh = sibling("majesthound")
ex, lx, so, ramp, lick, eyes_of = mh.ex, mh.lx, mh.so, mh.ramp, mh.lick, mh.eyes_of
ease = sibling("aurelias").ease

RED, REDDK, YELLOW, YELLOWDK, BLUE, BLUEDK = "#C5322E", "#8F2226", "#E9B530", "#C08A22", "#2B62A6", "#1E4478"
TAUPE, TAUPEDK, TAN, TANDK, STONE, STONELT, STONEDK = "#94795F", "#735C48", "#B5946D", "#8D6F50", "#7C6552", "#988069", "#574535"
LEG, LEGDK, LEGLT, CLAW, INK, TOOTH, MOUTH = "#644838", "#472F25", "#7A5C48", "#2B201E", "#2A1C14", "#F1E8D4", "#7E2B2C"
UP = np.array([0, 0, 1.0])


def feathers(b, name, at, row, thick, bone, colour, dark, light, valley=0.8, nu=9, nv=12, ridge=0.0035, mirror=False, part=0.35, **kw):
    """
    A row of broad feathers as one closed sheet with two like faces: at(u, w) is where it lies, u along the row (0 to 1) and w
    from the roots (0) to the tips (1); row holds each feather's (width, length). Between two the edge is drawn up to valley.
    thick: half its thickness at the roots, half way and at the tips; every feather stands ridge higher along its shaft.
    """
    W = np.array([q[0] for q in row], float); E = np.concatenate([[0], np.cumsum(W)]) / W.sum(); U, S, I, L = [], [], [], []
    for i, (_, l) in enumerate(row):
        s = np.linspace(-1, 1, nu)[:None if i == len(row) - 1 else -1]; U.append(E[i] + (E[i + 1] - E[i]) * (s + 1) / 2); S.append(s); I.append(np.full(len(s), i)); L.append(valley + (l - valley) * (1 - np.abs(s) ** 1.7) ** 0.9)
    U, S, I, L = map(np.concatenate, (U, S, I, L)); m = len(U); v = np.linspace(0, 1, nv) ** 0.85; P = at(np.repeat(U[:, None], nv, 1), v[None] * L[:, None])
    i = np.arange(m); N = np.cross(P[np.clip(i + 1, 0, m - 1)] - P[np.clip(i - 1, 0, m - 1)], np.gradient(P, axis=1)); r = np.linalg.norm(N, axis=2, keepdims=True); N = N / np.maximum(r, 1e-9)
    for j in range(3, -1, -1):
        N[:, j] = np.where(r[:, j] < 2e-6, N[:, j + 1], N[:, j])
    h = np.interp(v, [0, 0.5, 1], thick)[None] + ridge * (1 - S[:, None] ** 2) * smoothstep(0.1, 0.5, v)[None] * np.interp(v, [0.8, 1], [1, 0.4])[None]
    V = np.vstack([(P + N * h[..., None]).reshape(-1, 3), (P - N * h[..., None]).reshape(-1, 3)]); o = m * nv; g = lambda i, j: i * nv + j; F = []
    for i in range(m - 1):
        for j in range(nv - 1):
            F += [[g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1)], [o + g(i, j), o + g(i, j + 1), o + g(i + 1, j + 1), o + g(i + 1, j)]]
        F += [[g(i, 0), o + g(i, 0), o + g(i + 1, 0), g(i + 1, 0)], [g(i, nv - 1), g(i + 1, nv - 1), o + g(i + 1, nv - 1), o + g(i, nv - 1)]]
    for j in range(nv - 1):
        F += [[g(0, j), g(0, j + 1), o + g(0, j + 1), o + g(0, j)], [g(m - 1, j), o + g(m - 1, j), o + g(m - 1, j + 1), g(m - 1, j + 1)]]
    w, s = np.tile(v, m), np.repeat(S, nv); C = ramp(w, [(0, dark), (0.3, colour), (0.75, colour), (1, light)]); k = smoothstep(0.72, 1.0, np.abs(s)) * smoothstep(part, part + 0.25, w) + 0.35 * smoothstep(0.0, 0.15, -s) * smoothstep(part, part + 0.25, w)
    C = C * (1 - 0.8 * np.clip(k, 0, 1)[:, None]) + srgb(dark) * 0.8 * np.clip(k, 0, 1)[:, None]
    b.add(name, outward((V, F)), None, bone, tint=np.vstack([C, C]), fuse=False, mirror=mirror, surface="fur", **kw)


def scute(b, name, p, n, up, w, h, t, bone, point=0.7, mirror=False, tones=(STONE, STONELT, STONEDK), sub=3):
    """A smooth stone lying at p, its face along n, w and h its half sizes, drawn to a point toward up, t how far it stands out."""
    n = unit(*n); u = np.array(up, float); u = unit(*(u - n * (u @ n))); x = np.cross(u, n); V, F = ell((0, 0, 0), (1, 1, 1), sub=sub); y = V[:, 1]
    Q = np.array(p, float) + np.outer(V[:, 0] * w * (1 - point * smoothstep(-0.35, 1.0, y) ** 1.2), x) + np.outer(y * h + 0.22 * h * point * smoothstep(0.3, 1, y), u) + np.outer(V[:, 2] * t * (1 - 0.35 * point * smoothstep(0, 1, y)), n)
    k = np.clip(0.5 + 0.5 * V[:, 2] + 0.25 * y, 0, 1); C = ramp(k, [(0, tones[2]), (0.55, tones[0]), (1, tones[1])]); b.add(name, outward((Q, F)), None, bone, tint=C, fuse=False, mirror=mirror, surface="shell")


# ---- Primavian --------------------------------------------------------------------------------------------------------------
Q = 0.0022
P2 = lambda X, Y, x=0.0: np.array([x, (345 - X) * Q, (503 - Y) * Q])         # a place of the side view, in pixels
NECK = [(0, 0.03, 0.52), (0, -0.055, 0.6), (0, -0.125, 0.69), (0, -0.15, 0.775), (0, -0.142, 0.855)]
TAIL = [(0, 0.06, 0.485), (0.0, 0.16, 0.415), (0.03, 0.265, 0.325), (0.1, 0.36, 0.258), (0.17, 0.425, 0.25), (0.235, 0.475, 0.29)]
ARM = [(0.07, -0.035, 0.655), (0.13, 0.01, 0.603), (0.19, 0.045, 0.593), (0.246, 0.068, 0.632), (0.282, 0.068, 0.69)]
LEGX = 0.1
FOOT = {"R": (LEGX + 0.012, 0.02, 0), "L": (LEGX + 0.012, -0.075, 0)}


def along(line, n=200):
    L = spline(np.array(line, float), n=n)
    return lambda t: np.stack([np.interp(t, np.linspace(0, 1, n), L[:, i]) for i in range(3)], -1)


def add_body(b):
    b.add("belly", ell((0, 0.045, 0.5), (0.098, 0.125, 0.1), rot=(-24, 0, 0)), YELLOW, "body")
    b.add("breast", ell((0, -0.055, 0.595), (0.1, 0.1, 0.105), rot=(-30, 0, 0)), YELLOW, "body")
    b.add("neck", tube(NECK[1:], [0.088, 0.071, 0.054, 0.054], seg=24), YELLOW, "head")
    b.add("tail", tube(TAIL, [0.092, 0.075, 0.057, 0.042, 0.032, 0.026], seg=22), RED, "tail")
    b.add("arm", tube(ARM, [0.052, 0.045, 0.04, 0.035, 0.03], seg=18), YELLOW, "wing{s}", mirror=True)
    # the legs, one foot a step before the other
    f = lambda s, d: np.array(FOOT[s]) + d
    b.each("thigh", lambda s: tube([(0.06, 0.055, 0.5), (0.082, 0.02 + 0.2 * FOOT[s][1], 0.42), (LEGX, -0.045 + 0.45 * FOOT[s][1], 0.335)], [0.082, 0.077, 0.052], seg=22), YELLOW, "leg{s}")
    b.each("shank", lambda s: tube([(LEGX, -0.045 + 0.45 * FOOT[s][1], 0.33), (LEGX + 0.004, 0.012 + 0.75 * FOOT[s][1], 0.25), f(s, (0, 0.085, 0.158))], [0.05, 0.043, 0.031], seg=18), LEG, "leg{s}")
    b.each("tars", lambda s: tube([f(s, (0, 0.085, 0.16)), f(s, (0, 0.05, 0.095)), f(s, (0, 0.012, 0.036))], [0.032, 0.028, 0.034], seg=16), LEG, "leg{s}")
    for i, (a, l) in enumerate(((-26, 0.098), (6, 0.115), (170, 0.052))):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0])
        b.each(f"toe{i}", lambda s: tube([f(s, (0, 0, 0.036)), f(s, d * l * 0.55 + (0, 0, 0.034)), f(s, d * l + (0, 0, 0.022))], [0.031, 0.0245, 0.0215], seg=12), LEG, "leg{s}")
        b.each(f"talon{i}", lambda s: lick([f(s, d * l * 0.95 + (0, 0, 0.03)), f(s, d * (l + 0.028) + (0, 0, 0.032)), f(s, d * (l + 0.05) + (0, 0, 0.018)), f(s, d * (l + 0.056) + (0, 0, 0.002))], [0.017, 0.0165, 0.0105, 0.001], (0, 0, 1), 0.95), CLAW, "leg{s}", fuse=False, surface="shell")
    e = np.array([-0.026, -0.03, 0])                                         # the sickle, on the inner toe, held off the ground
    b.each("inner", lambda s: tube([f(s, (-0.012, 0.01, 0.05)), f(s, e + (0, -0.006, 0.078)), f(s, e + (-0.004, -0.032, 0.09))], [0.028, 0.0235, 0.021], seg=12), LEG, "leg{s}")
    b.each("sickle", lambda s: lick([f(s, e + (-0.004, -0.028, 0.092)), f(s, e + (-0.005, -0.055, 0.112)), f(s, e + (-0.006, -0.083, 0.104)), f(s, e + (-0.006, -0.093, 0.076)), f(s, e + (-0.006, -0.087, 0.056))], [0.02, 0.0195, 0.0155, 0.009, 0.001], (1, 0, 0), 0.8), CLAW, "leg{s}", fuse=False, surface="shell")


def paint_body(b):
    T = ["belly", "breast", "neck"]
    back = lambda P: P[:, 1] - np.interp(P[:, 2], [0.36, 0.44, 0.52, 0.6, 0.66, 0.72, 0.78, 0.86, 0.95], [0.02, 0.055, 0.03, -0.01, -0.075, -0.13, -0.142, -0.135, -0.12])
    fore = lambda P: P[:, 1] - np.interp(P[:, 2], [0.38, 0.46, 0.54, 0.6, 0.66, 0.72, 0.79, 0.88], [-0.02, -0.055, -0.105, -0.13, -0.165, -0.185, -0.182, -0.165])
    b.paint(lambda P: smoothstep(-0.005, 0.005, back(P)), RED, on=T + ["thigh", "tail"]); b.paint(lambda P: smoothstep(0.005, -0.005, fore(P)), TAUPE, on=T)
    b.paint(lambda P: 0.6 * smoothstep(0.47, 0.42, P[:, 2]) * smoothstep(0.0, -0.015, back(P)), TAUPEDK, on=["belly"])
    # the tail: taupe under, then yellow, then red, blue along its back
    L = spline(np.array(TAIL), n=160)
    def rise(P):
        i = ((P[:, None] - L[None]) ** 2).sum(2).argmin(1); D = P - L[i]; T_ = np.gradient(L, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); n = UP - T_ * T_[:, 2:]; n /= np.linalg.norm(n, axis=1, keepdims=True); return (D * n[i]).sum(1) / np.interp(i / 159, [0, 0.2, 0.4, 0.6, 0.8, 1], [0.092, 0.075, 0.057, 0.042, 0.032, 0.026])
    b.paint(lambda P: smoothstep(0.56, 0.62, rise(P) - 4.2 * np.clip(0.27 - P[:, 1], 0, 1)), BLUE, on=["tail"]); b.paint(lambda P: smoothstep(0.12, 0.05, rise(P) + 9 * np.clip(0.25 - P[:, 1], 0, 1)), YELLOW, on=["tail"]); b.paint(lambda P: smoothstep(-0.38, -0.46, rise(P) + 4 * np.clip(0.2 - P[:, 1], 0, 1)), TAUPEDK, on=["tail"])
    b.paint(lambda P: 0.55 * smoothstep(0.2, 0.05, P[:, 2]), LEGDK, on=["shank", "tars", "toe", "inner"]); b.paint(lambda P: smoothstep(0.365, 0.35, P[:, 2]), LEG, on=["thigh", "shank"])
    # a few broad spots of stone down the side of the neck and over the shoulder
    for i, (X, Y, r) in enumerate(((404, 143, 8.5), (412, 163, 9), (418, 181, 8), (408, 197, 8.5), (399, 214, 9))):
        _, y, z = P2(X, Y); b.paint(lambda P, y=y, z=z, r=r: inside(np.hypot((P[:, 1] - y) / 0.75, P[:, 2] - z) - r * Q * 0.75, 0.005) * (np.abs(P[:, 0]) > 0.02), STONE, on=T)


def add_wings(b):
    A = along(ARM); LONG = [0.2, 0.26, 0.35, 0.395]
    def curtain(reach, over=0.0):
        def at(u, w):
            t = 0.1 + 0.9 * u; D = np.stack([np.interp(t, [0, 0.5, 1], [0.1, 0.12, 0.02]), np.interp(t, [0, 0.4, 0.75, 1], [0.16, 0.2, 0.14, 0.06]), np.interp(t, [0, 0.5, 1], [-0.95, -0.92, -1.0])], -1); D /= np.linalg.norm(D, axis=-1, keepdims=True)
            l = np.interp(u, [0, 0.3, 0.7, 1], reach) * w; P = A(t) + D * l[..., None]; k = 0.035 * np.sin(np.clip(l / np.interp(u, [0, 0.3, 0.7, 1], LONG), 0, 1) * math.pi); P[..., 0] += 0.52 * k; P[..., 1] -= 0.85 * k; return P + np.array([0.86, 0.5, 0]) * (over * (2 * u - 1) ** 3 * smoothstep(0.0, 0.3, w))[..., None]
        return at
    n = lambda k, q: [(1 + 0.12 * math.sin(2.3 * i), 1 + q * math.sin(1.9 * i + 0.6)) for i in range(k)]
    feathers(b, "blue", curtain(LONG), n(9, 0.05), (0.008, 0.008, 0.0035), "wing{s}", BLUE, BLUEDK, "#3F7ABF", valley=0.8, nv=14, mirror=True, part=0.6)
    feathers(b, "scarlet", curtain([0.125, 0.165, 0.22, 0.245], 0.011), n(8, 0.05), (0.02, 0.0175, 0.0105), "wing{s}", RED, REDDK, "#D84A3E", valley=0.82, mirror=True, part=0.55)
    feathers(b, "gold", curtain([0.075, 0.095, 0.12, 0.14], 0.024), n(7, 0.06), (0.034, 0.028, 0.018), "wing{s}", YELLOW, YELLOWDK, "#F2C94E", valley=0.8, nv=10, mirror=True, part=0.45)
    w = np.array(ARM[-1])
    for i, (d, l) in enumerate((((-0.15, -0.7, 0.7), 0.064), ((-0.05, -0.95, -0.02), 0.062))):      # the two fingers at the wrist
        d = unit(*d); b.add(f"finger{i}", tube([w, w + d * l * 0.6, w + d * l], [0.03, 0.023, 0.0205], seg=12), YELLOW, "wing{s}", mirror=True)
        e = w + d * l * 0.95; b.add(f"wclaw{i}", lick([e, e + d * 0.026, e + d * 0.042 - UP * 0.012, e + d * 0.044 - UP * 0.032], [0.0185, 0.017, 0.011, 0.001], (1, 0, 0), 0.9), CLAW, "wing{s}", fuse=False, mirror=True, surface="shell")


def add_fan(b):
    e, n = np.array([0.853, 0.522, 0]), np.array([0.522, -0.853, 0]); c = np.array([0.195, 0.445, 0.262])
    def spread(R, a0, a1, off=0.0):
        def at(u, w):
            a = np.radians(a0 + (a1 - a0) * u); r = 0.03 + R * (0.8 + 0.2 * np.sin(math.pi * np.clip(u * 0.9 + 0.12, 0, 1))) * w; d = np.cos(a)[..., None] * e + np.sin(a)[..., None] * UP; return c + d * r[..., None] + n * (0.05 * (r / 0.33) ** 2)[..., None]
        return at
    q = lambda k, s: [(1 + 0.1 * math.sin(2.1 * i), 1 + s * math.sin(2.6 * i + 0.4)) for i in range(k)]
    feathers(b, "fanblue", spread(0.335, -34, 128), q(11, 0.06), (0.007, 0.0075, 0.0035), "tail", BLUE, BLUEDK, "#3F7ABF", valley=0.66, nu=9, nv=14, part=0.5)
    feathers(b, "fanred", spread(0.225, -44, 122), q(9, 0.08), (0.017, 0.015, 0.009), "tail", RED, REDDK, "#D84A3E", valley=0.62, nv=12, part=0.45)
    feathers(b, "fangold", spread(0.125, -48, 118), q(7, 0.08), (0.028, 0.023, 0.0145), "tail", YELLOW, YELLOWDK, "#F2C94E", valley=0.66, nv=9, part=0.4)


# the snout off the side view (its pixels): how far, top, bottom, half its width
UPPER = [(420, 94, 128, 13), (431, 88, 127.5, 20.5), (446, 88, 127, 22.5), (459, 92.5, 128, 22), (473, 102, 130, 18.5), (487, 109.5, 131.5, 15.5), (498, 113, 132, 13), (506, 118, 131.5, 8.5)]
LOWER = [(436, 127, 141, 15), (448, 129, 146, 18), (462, 131, 147, 17), (476, 133, 147, 14.5), (489, 134, 147, 13), (499, 134.5, 146, 11), (505, 136, 143.5, 6)]


def loft(S, turn=0.0, about=(438, 130), m=26, flat=0.8):
    a = np.linspace(0, 2 * math.pi, m, endpoint=False); c, s = np.cos(a), np.sin(a); R = []; t = math.radians(turn); o = P2(*about)
    for X, y0, y1, w in S:
        _, y, zt = P2(X, y0); zb = P2(X, y1)[2]; V = np.stack([np.sign(c) * np.abs(c) ** flat * w * Q, np.full(m, y), (zt + zb) / 2 + (zt - zb) / 2 * np.sign(s) * np.abs(s) ** flat], 1) - o
        R.append(np.stack([V[:, 0], V[:, 1] * math.cos(t) - V[:, 2] * math.sin(t), V[:, 1] * math.sin(t) + V[:, 2] * math.cos(t)], 1) + o)
    return ex.solid(np.array(R))


GAPE = 5.0


def add_head(b):
    b.add("skull", loft(UPPER), TAN, "head")
    b.add("cheek", ell(P2(446, 127, 0.026), (0.026, 0.045, 0.03)), YELLOW, "head", mirror=True)
    b.add("ridge", ell(P2(466, 96, 0.03), (0.018, 0.042, 0.0125), rot=(20, 0, 0)), TAN, "head", mirror=True)
    y = lambda P: 345 - P[:, 1] / Q; z = lambda P: 503 - P[:, 2] / Q
    b.paint(lambda P: smoothstep(462, 456, y(P) - 0.55 * (118 - z(P)) * (z(P) > 104)) * smoothstep(107, 111, z(P) + 0.16 * (y(P) - 440)), YELLOW, on=["skull", "cheek"])
    b.paint(lambda P: smoothstep(441, 435, y(P) + 0.75 * (z(P) - 108)), RED, on=["skull", "cheek"])
    b.paint(lambda P: 0.7 * inside(np.hypot((y(P) - 455.5) / 12.5, (z(P) - 107) / 9.5) - 1, 0.18), TANDK, on=["skull", "ridge"])


def add_face(b, tree):
    j = ("head", "jaw", 0.3); V, F = loft(LOWER, GAPE); k = smoothstep(0.35, 1.0, (V[:, 1] - V[:, 1].min()) / 0.16); C = srgb("#D9A93E") * (1 - k[:, None]) + srgb(YELLOW) * k[:, None]; b.add("jaw", (V, F), None, j, tint=C, fuse=False, surface="skin")
    b.add("maw", loft([(X, a - 3, d - 5, w * 0.93) for X, a, d, w in LOWER], GAPE * 0.6), MOUTH, "head", fuse=False, surface="skin")
    for s in (1, -1):
        for i in range(6):
            t = i / 5; X = 468 + 35 * t; w = np.interp(X, [q[0] for q in UPPER], [q[3] for q in UPPER]) * 0.93; p = P2(X, np.interp(X, [459, 473, 487, 506], [127, 129, 130.5, 130.5]), w * Q * s)
            b.add(f"fang{s}{i}", outward(tube([p + (0, 0, 0.004), p - (0, 0, 0.003), p - (0, 0.001, 0.0115)], [0.0066, 0.005, 0.0006], seg=8, per=3)), TOOTH, "head", fuse=False, surface="shell")
        h = np.array(tree.find_nearest(Vector(P2(499, 118, 0.03 * s)))[0]); b.add(f"nare{s}", ell(h, (0.0045, 0.0085, 0.0055), sub=2), INK, "head", fuse=False, surface="skin")


def add_crown(b):
    H = lambda X, Y, x: P2(X, Y, x * Q)
    # the stones over the brow: from the snout back they rise to two horns
    for i, (X, Y, x, X2, Y2, x2, w) in enumerate(((474, 98, 10, 471, 84, 11, 6.5), (462, 92, 11, 459, 74, 13, 8), (450, 88, 12, 450, 50, 17, 10.5), (436, 90, 16, 416, 60, 24, 11), (430, 97, 20, 402, 84, 34, 9.5), (428, 107, 21, 400, 103, 34, 7.5))):
        p, q = H(X, Y, x), H(X2, Y2, x2); d = q - p; l = np.linalg.norm(d); scute(b, f"horn{i}", (p + q) / 2, np.cross(d, (0.25, 0, 1.0)) if i > 3 else (0.9, -0.42, 0.1), d, w * Q, l * 0.56, w * Q * 0.72, "head", 0.85, mirror=True)
    o = H(434, 104, 0)
    F = [((419, 26, 5), 0.012), ((376, 12, 14), 0.0145), ((350, 24, 34), 0.0145), ((337, 46, 12), 0.0145), ((330, 58, 46), 0.0145), ((320, 80, 24), 0.0155), ((334, 98, 50), 0.0145), ((326, 118, 10), 0.0145), ((342, 134, 38), 0.0135), ((347, 152, 16), 0.013), ((366, 166, 26), 0.012)]
    for i, ((X, Y, x), r) in enumerate(F):                                   # the quills, fanned from one place behind the crown
        for s in (1, -1):
            q = H(X, Y, x * s); d = q - o; m = o + d * 0.5 + UP * 0.016 * np.sign(110 - Y); a = o + d * 0.1 + (0.012 * s, 0, 0); lx.lock(b, f"quill{i}{s}", [a, o + d * 0.3 + UP * 0.008 * np.sign(110 - Y), m, q], [r * 0.7, r, r * 0.95, 0.001], (0.86, -0.4, 0.2), RED if (i + (s > 0)) % 3 else "#A92A29", "head", f=0.62, fuse=False, seg=8, surface="fur")


def add_stones(b, tree):
    def lay(name, o, d, up, w, h, t, bone, point=0.7, mirror=False, tilt=0.0):
        p, n = tree.ray_cast(Vector(o), Vector(unit(*d)))[:2]
        if p is not None:
            n = np.array(n); n = n if n @ np.array(d) < 0 else -n; scute(b, name, np.array(p) + n * t * 0.25, n - np.array(up, float) * tilt, up, w, h, t, bone, point, mirror)
    for i, (x, z, w, h) in enumerate(((0.0, 0.49, 0.03, 0.05), (0.036, 0.515, 0.027, 0.046), (0.0, 0.55, 0.033, 0.05), (0.052, 0.565, 0.028, 0.046), (0.022, 0.6, 0.027, 0.044), (0.062, 0.62, 0.024, 0.042))):
        lay(f"plate{i}", (x, -0.6, z), (-0.2 * x, 1, 0), (0.75 * (x > 0) , 0, 1), w, h, 0.0155, "body", 0.75, mirror=x > 0, tilt=0.22)
    for i, (t, w, h) in enumerate(((0.62, 0.032, 0.05), (0.42, 0.041, 0.062), (0.2, 0.043, 0.06), (0.0, 0.038, 0.052))):      # down the spine, their points up and back
        o = along(NECK[:4])(np.array(t)); lay(f"spine{i}", o + (0, 0.4, 0.28), (0, -0.82, -0.57), (0, 0.8, 0.75), w, h, 0.022, "body", 0.8, tilt=0.75)
        if i < 3:
            lay(f"spineb{i}", o + (0.3, 0.32, 0.2), (-0.62, -0.66, -0.42), (0.45, 0.6, 0.7), w * 0.68, h * 0.72, 0.016, "body", 0.75, mirror=True, tilt=0.5)
    lay("shoulder0", (0.12, -0.1, 0.9), (0, 0.05, -1), (0.8, 0.5, 0.25), 0.026, 0.038, 0.014, "body", 0.7, mirror=True, tilt=0.15)
    for i, (dx, z, w, h) in enumerate(((0.0, 0.325, 0.026, 0.042), (0.03, 0.352, 0.023, 0.038), (-0.028, 0.352, 0.023, 0.038), (0.002, 0.38, 0.025, 0.036))):
        for sd, s in (("R", 1), ("L", -1)):
            lay(f"knee{i}{sd}", ((LEGX + dx) * s, -0.6, z), (0, 1, 0), (0.3 * np.sign(dx) * s, 0, 1), w, h, 0.0145, "leg" + sd, 0.6, tilt=0.12)


def primavian(src, out):
    k = Kit(src, coat="fur"); b = mh.Hound(k, 1.0)
    add_body(b); paint_body(b); add_wings(b); add_fan(b)
    b.look((0, -0.146, 0.835), yaw=-24, size=1.22); add_head(b); tree = b.skin(0.0085); add_face(b, tree); add_crown(b); b.ahead()
    add_stones(b, b.skin(0.01))
    def weigh(P, W, bi):
        h = W[:, bi["head"]] * (1 - smoothstep(0.64, 0.8, P[:, 2])); W[:, bi["head"]] -= h; W[:, bi["body"]] += h; return W
    k.weigh = weigh; ob = b.build(voxel=0.0085, smooth=4, band=0.006, wband=0.04); ease(ob, {"wing": 0.5})
    b.again()
    eyes_of(b, tree, P2(455.5, 107, 0.05), unit(0.9, -0.42, 0.08), (0.0236, 0.0188), [(-1.1, -0.25), (-0.6, 0.45), (0.0, 0.78), (0.6, 0.72), (1.1, 0.3), (0.75, -0.45), (0.1, -0.85), (-0.6, -0.72)],
            [(None, lambda u, v: ramp(v, [(-0.7, "#F7DC7E"), (0.7, "#E0A42E")]), None), (so.oval(0.17, 0.78, (0.0, 0.0), n=14), "#1C130D", None), (so.oval(0.17, 0.2, (0.26, 0.3), n=10), "#FFFFFF", None)], INK, brow=(0.2, 0.5), line=0.36, rim=1.28, base=0.002)
    b.ahead(); k.export(out)


if __name__ == "__main__":
    primavian(*args())
