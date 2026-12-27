# Mirastrich (No. 2956 of our own, grown from Espathra) sculpted again from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mirastrich.py -- <the export's Mirastrich.glb> <out.glb>
# From its drawing (references/pokemon/ours_Mirastrich_art.png) and its three views: a tall fairy ostrich. A long neck in an S,
# rose with a cream tongue down its front, a small calm head with a painted almond eye; a plum body in folded wings whose
# feathers run from plum through rose and cream to lavender, a train of the same that falls away behind, and two long scaled
# legs, bare from the cuffs down, one ahead of the other. Behind the head stands its own new feature, the ring of eye feathers.
# Places are the side view's pixels (L: across, X back, Y down). The ring is open for the width of the neck below, where the
# neck hides it from in front, so that from behind the neck is seen to climb into it; and its back is made as feathers are:
# the backs of the long quills with their shafts, two falls of short coverts and the plum nape. It stands turned to the two
# cameras, which look along one line; the head, drawn a third larger than the picture's, looks the other way.
# The drawing shows the bird from its side, so the whole of it but the head and the ring stands turned (TURN) at rest.
# Joints: body (0, 0.02, 0.54), head (0, -0.07, 0.67), leg (0.05, 0, 0.454); the neck goes over from body to head along its length.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, srgb, inside, tri, unit, smoothstep, spline, outward, sibling, args

g = sibling("glacirune"); Bird, ramp = g.Bird, g.ramp
so = sibling("somnarna"); states = sibling("raitenko").states; within = sibling("excavabbit").within; cutout = sibling("totemsight").cutout

PLUM, PLUMDK, PLUMLT = "#BC5B9C", "#934382", "#D27FB6"
ROSE, ROSEDK, BLUSH = "#EBA3B4", "#D07F98", "#F3BFC6"
CREAM, CREAMDK = "#EEDCAE", "#D9BF8E"
LAV, LAVDK, LAVLT, ORCHID = "#A99BE0", "#8372C4", "#C5BAEE", "#D08ACB"
PINK, SKY, BLUE = "#EE7FD4", "#66CFF4", "#5F5FD2"
BILL, BILLDK, CLAW, INK = "#D8A0A6", "#AE7680", "#5A4A60", "#2A1B38"
Q, X0, G0 = 0.0022, 160.0, 627.0


def L(X, Y, x=0.0):
    """A place of the side view: X back along the picture, Y down it, x to its left (+X), all in pixels."""
    X, Y, x = np.broadcast_arrays(np.asarray(X, float), np.asarray(Y, float), np.asarray(x, float))
    return np.stack([x * Q, (X - X0) * Q, (G0 - Y) * Q], -1)


TURN = math.radians(-22)
ROT = np.array([[math.cos(TURN), -math.sin(TURN), 0], [math.sin(TURN), math.cos(TURN), 0], [0, 0, 1.0]])


class Aside(Bird):
    """The kit in the bird's own measures, straight ahead; what it is handed stands turned in the model."""

    def out(self, V):
        return np.asarray(V, float) @ ROT.T

    def back(self, P):
        return np.asarray(P, float) @ ROT


def back(P):
    return P[:, 1] / Q + X0, G0 - P[:, 2] / Q, P[:, 0] / Q


# ==== feathers ==================================================================================================================
def feather(b, name, line, wide, face, colour, bone, thick=0.0075, camber=0.16, n=15, m=9, shape=None, under=0.72, mirror=False, twist=0.0, dense=None):
    """
    One feather along the smooth curve through line, wide at its broadest, its upper side toward face: a bowed blade with a
    ridge for its shaft. colour(t, s) gives its colours along it (0 root to 1 tip) and across (-1..1). shape: (t, share of the
    width)...; under: how dark its lower side is; dense: the stretch along it that takes three fifths of its rows (an eye).
    """
    t = np.linspace(0, 1, n)
    if dense:
        a, z = dense; t = np.interp(t, [0, 0.4 * a / (1 - z + a), 0.6 + 0.4 * a / (1 - z + a), 1], [0, a, z, 1])
    P = spline([np.array(p, float) for p in line], n=120); P = np.stack([np.interp(t, np.linspace(0, 1, 120), P[:, i]) for i in range(3)], 1); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); f = np.array(face, float)
    S = np.cross(T, f); S /= np.linalg.norm(S, axis=1, keepdims=True); N = np.cross(S, T); s = np.linspace(-1, 1, m)
    if twist:
        w = np.radians(twist) * np.ones(n); S, N = S * np.cos(w)[:, None] + N * np.sin(w)[:, None], N * np.cos(w)[:, None] - S * np.sin(w)[:, None]
    K = shape or ((0, 0.42), (0.2, 0.72), (0.5, 0.95), (0.7, 1.0), (0.86, 0.82), (0.95, 0.5), (1, 0.06)); h = np.interp(t, [k[0] for k in K], [k[1] for k in K]) * wide / 2
    TT, SS = np.meshgrid(t, s, indexing="ij"); up = camber * (1 - SS ** 2) * h[:, None] + 0.0022 * np.exp(-(SS / 0.12) ** 2) * (TT < 0.93)
    top = P[:, None] + S[:, None] * (SS * h[:, None])[..., None] + N[:, None] * up[..., None]; low = top - N[:, None] * (thick * (1 - 0.55 * SS ** 2))[..., None]
    V = np.vstack([top.reshape(-1, 3), low.reshape(-1, 3)]); o = n * m; i = lambda a, c: a * m + c; F = []
    for a in range(n - 1):
        for c in range(m - 1):
            F += [[i(a, c), i(a + 1, c), i(a + 1, c + 1), i(a, c + 1)], [o + i(a, c), o + i(a, c + 1), o + i(a + 1, c + 1), o + i(a + 1, c)]]
        F += [[i(a, 0), o + i(a, 0), o + i(a + 1, 0), i(a + 1, 0)], [i(a, m - 1), i(a + 1, m - 1), o + i(a + 1, m - 1), o + i(a, m - 1)]]
    for a in (0, n - 1):
        F += [[i(a, c), i(a, c + 1), o + i(a, c + 1), o + i(a, c)][:: 1 if a == 0 else -1] for c in range(m - 1)]
    C = colour(TT.ravel(), SS.ravel()); C = C * (1 - 0.13 * np.exp(-(SS.ravel() / 0.14) ** 2) * (TT.ravel() < 0.9))[:, None]
    b.add(name, outward((V, F)), None, bone, tint=np.vstack([C, C * under]), fuse=False, surface="fur", mirror=mirror)


def mix(C, D, k):
    return C * (1 - k[:, None]) + (srgb(D) if isinstance(D, str) else D) * k[:, None]


def fall(stops, edge=None, tip=None):
    """Colours that run down a feather by stops, with a border and a crescent before its tip in tones of their own."""
    def f(t, s):
        C = ramp(t - 0.06 * np.abs(s) ** 2, stops)
        if tip:
            q = t + 0.1 * s ** 2; C = mix(C, tip, smoothstep(0.74, 0.77, q) * smoothstep(0.9, 0.87, q))
        return mix(C, edge, 0.85 * smoothstep(0.76, 0.86, np.abs(s))) if edge else C
    return f


def eyed(stops, at, half, edge=None):
    """The same with an eye on it: at its place along, half its half length along and across."""
    base = fall(stops, edge)
    def f(t, s):
        C = base(t, s); r = np.hypot((t - at) / half[0], s / half[1])
        for q, c in ((1.0, CREAM), (0.78, PINK), (0.52, SKY), (0.27, BLUE)):
            C = mix(C, c, smoothstep(q + 0.05, q - 0.05, r))
        return C
    return f


BANDS = [(0.45, BLUE), (4.2, BLUE), (4.9, SKY), (8.0, SKY), (8.7, CREAM), (10.4, CREAM), (11.1, PINK), (13.4, PINK)]


def eyeleaf(b, name, put, outline, at, size, front, behind, bone, thick=1.6, n=19, steps=(0.0, 0.3, 0.62, 0.86, 0.9, 1.0), mirror=False):
    """
    A feather with an eye on it whose rings are the mesh's own, so that they are round and crisp at any size. put(r, q, lift)
    gives its places in pixels along it, across and above; outline: half of it, (how far along, how wide)...; at: where along
    it the eye stands, size: the eye's, 1 for a radius of 13 pixels. front and behind: its colours along it on either face.
    """
    half = spline([(r, w, 0) for r, w in outline], n=n)[:, :2]; rim = np.vstack([half, (half * (1, -1))[-2:0:-1]]); m = len(rim); eye = np.array([at, 0.0]); far = outline[-1][0]
    a = np.unwrap(np.arctan2(rim[:, 1] / 0.86, rim[:, 0] - at)); circ = np.stack([np.cos(a) * 1.12, np.sin(a) * 0.86], 1) * size; rows, C = [], []
    for k, c in BANDS:
        rows.append(eye + circ * k); C.append(np.tile(srgb(c), (m, 1)))
    inner = eye + circ * 14.0
    for f in steps:
        p = inner + (rim - inner) * f; rows.append(p); C.append(ramp(p[:, 0], front) * (np.where(p[:, 0] < 0.6 * far, 0.8, 0.86) if f > 0.88 else np.ones(m))[:, None])
    ridge = lambda p: 0.6 * np.exp(-(p[:, 1] / 2.2) ** 2) * (np.abs(p[:, 0] - at) > 15 * size)
    top = [put(p[:, 0], p[:, 1], ridge(p)) for p in rows]; low, B = [], []
    for f, d in [(1.0, 1.0)] + [(q, 1.0 + 1.1 * (1 - q) ** 0.6) for q in steps[-3:0:-1]] + [(0.12, 2.1)]:
        p = eye + (rim - eye) * f; low.append(put(p[:, 0], p[:, 1], -thick * d)); c = ramp(p[:, 0], behind) * (0.72 if f == 1.0 else 1.0); B.append(mix(c, BLUSH, 0.85 * np.exp(-(p[:, 1] / 1.9) ** 2) * (p[:, 0] < 0.9 * far)))
    o = np.array([at]), np.array([0.0]); V = np.vstack([np.vstack(top), np.vstack(low), put(*o, 0.0), put(*o, -thick * 2.1)]); K = np.vstack(C + B + [srgb(BLUE)[None], ramp(o[0], behind)]); T = len(rows) + len(low); F = []
    for j in range(T - 1):
        F += [[j * m + q, j * m + (q + 1) % m, (j + 1) * m + (q + 1) % m, (j + 1) * m + q] for q in range(m)]
    F += [[(q + 1) % m, q, T * m] for q in range(m)] + [[(T - 1) * m + q, (T - 1) * m + (q + 1) % m, T * m + 1] for q in range(m)]
    b.add(name, outward((V, F)), None, bone, tint=K, fuse=False, surface="fur", mirror=mirror)


def along(line, face, camber=0.0):
    """The places of a feather that lies along a curve: put(r, q, l), r along it, q across, l toward the side face looks at (pixels)."""
    P = spline([np.array(p, float) for p in line], n=90); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S = np.cross(T, np.array(face, float)); S /= np.linalg.norm(S, axis=1, keepdims=True); N = np.cross(S, T); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]) / Q
    at = lambda A, r: np.stack([np.interp(r, s, A[:, i]) for i in range(3)], -1)
    return (lambda r, q, l: at(P, r) + at(S, r) * (q * Q)[..., None] + at(N, r) * ((l - camber * q ** 2) * np.ones_like(r) * Q)[..., None]), s[-1]


# ==== the body, the neck, the legs ==============================================================================================
NECK = [(92, 322, 40, 37), (74, 292, 34, 30), (60, 262, 27, 24), (56, 232, 22, 20), (62, 204, 19, 17.5), (72, 178, 17, 16), (79, 156, 16.5, 16), (82, 138, 16.5, 16)]


def rod(rows, seg=26, per=7):
    """A limb through (X, Y, half its depth, half its width)."""
    P = spline([(X, Y, d) for X, Y, d, _ in rows], per=per); w = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(rows)), [r[3] for r in rows]); c = L(P[:, 0], P[:, 1]); T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); a = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    R = np.array([c[i] + np.outer(np.cos(a), np.array([0, T[i][2], -T[i][1]])) * P[i, 2] * Q + np.outer(np.sin(a), (1.0, 0, 0)) * w[i] * Q for i in range(len(c))]); n = len(c); V = np.vstack([R.reshape(-1, 3), c[:1], c[-1:]])
    F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(n - 1) for j in range(seg)] + [[(j + 1) % seg, j, n * seg] for j in range(seg)] + [[(n - 1) * seg + j, (n - 1) * seg + (j + 1) % seg, n * seg + 1] for j in range(seg)]
    return outward((V, F))


#        the near leg (+X) under the body, the far one a step ahead: hip, knee, cuff, hock, ankle, with their half widths
LEG = {"R": dict(x=33, P=[(166, 378, 31), (171, 420, 24), (175, 452, 16), (175, 474, 12.5), (170, 520, 10.5), (163, 562, 10.5), (157, 596, 13)], toe=(150, 612), turn=4),
       "L": dict(x=-31, P=[(158, 378, 31), (153, 420, 24), (149, 452, 16), (146, 474, 12.5), (134, 520, 10.5), (120, 562, 10.5), (110, 594, 13)], toe=(102, 612), turn=-4)}


def add_body(b):
    b.add("trunk", ell(L(150, 328), (66 * Q, 95 * Q, 72 * Q), rot=(17, 0, 0), sub=5), PLUM, "body")
    b.add("pad", ell(L(140, 316, 44), (32 * Q, 72 * Q, 52 * Q), rot=(14, 0, 0)), PLUM, "body", mirror=True)
    b.add("breast", ell(L(104, 338), (52 * Q, 48 * Q, 56 * Q)), PLUM, "body"); b.add("rump", ell(L(205, 312), (44 * Q, 56 * Q, 44 * Q), rot=(8, 0, 0)), PLUM, "body")
    b.add("neck", rod(NECK), ROSE, "body")
    for t, D in LEG.items():
        P = [L(X, Y, D["x"] * (1 + 0.06 * i)) for i, (X, Y, _) in enumerate(D["P"])]; r = [q[2] * Q for q in D["P"]]
        b.add("thigh" + t, tube(P[:4], r[:4], seg=22), ROSE, "leg" + t); b.add("shank" + t, tube(P[3:], r[3:], seg=20), CREAM, "leg" + t)
        # three long toes before and the heel's pad behind
        X, Y = D["toe"]; o = L(X, Y, D["x"] * 1.4)
        for i, (a, long) in enumerate(((-30, 46), (0, 56), (30, 46))):
            w = math.radians(a + D["turn"]); d = np.array([math.sin(w), -math.cos(w), 0]); A = o + d * 6 * Q; E = o + d * long * Q
            b.add(f"toe{t}{i}", tube([A + (0, 0, 4 * Q), (A + E) / 2 + (0, 0, 1.0 * Q), E - (0, 0, 5.5 * Q)], [11.5 * Q, 9 * Q, 8 * Q], seg=16), CREAM, "leg" + t)
            V, F = tube([E + (0, 0, -4.5 * Q), E + d * 11 * Q - (0, 0, 4.5 * Q), E + d * 23 * Q - (0, 0, 10.5 * Q)], [6.6 * Q, 5.2 * Q, 0.6 * Q], seg=12); b.add(f"claw{t}{i}", outward((V, F)), CLAW, "leg" + t, fuse=False, surface="shell")
        b.add("pad" + t, ell(o + (0, 8 * Q, -1 * Q), (12 * Q, 14 * Q, 11 * Q)), CREAM, "leg" + t)
        kn = P[2]; ax = unit(*(P[3] - P[1]))                                    # the cuff at the knee: a round of soft lavender leaves over a cream one
        for j, (dz, n, long, wide, c) in enumerate(((3, 8, 36, 30, (LAV, LAVLT)), (-12, 8, 30, 30, (CREAM, "#F3E6C2")))):
            for i in range(n):
                a = 2 * math.pi * (i + 0.5 * j) / n; e = np.array([math.sin(a), -math.cos(a), 0]); p = kn + ax * dz * Q + e * 12 * Q
                feather(b, f"cuff{t}{j}{i}", [p, p + ax * long * 0.5 * Q + e * 5 * Q, p + ax * long * Q + e * 10 * Q], wide * Q, e, fall([(0, c[0]), (1, c[1])]), "leg" + t, n=6, m=5, thick=0.007)


def paint_body(b):
    def split(P):                                                                 # where the neck's rose ends over the plum, in long locks
        X, Y, x = back(P); a = np.degrees(np.arctan2(np.abs(x), -(X - 104))); return X - np.interp(Y, [240, 262, 284, 304, 322, 338, 352], [112, 106, 98, 88, 76, 64, 40]) + 9 * tri(a / 36.0)
    b.paint(lambda P: inside(split(P) * Q, 0.004), ROSE, on=["trunk", "breast", "neck", "pad"]); b.paint(lambda P: 1 - inside(split(P) * Q, 0.004), PLUM, on=["neck"])
    def tongue(P):                                                                # cream down the front of the neck, to a point on the breast
        X, Y, x = back(P); c = np.interp(Y, [150, 178, 204, 232, 262, 292, 322], [79, 72, 62, 56, 60, 74, 92]); a = np.degrees(np.arctan2(np.abs(x), -(X - c)))
        w = np.interp(Y, [150, 175, 230, 275, 320, 352], [60, 44, 40, 56, 34, 0]) + 5 * tri(Y / 40.0); return inside((a - w) * 0.0006, 0.0035) * (Y > 140) * (Y < 346)
    b.paint(tongue, CREAM, on=["neck", "breast", "trunk"])
    b.paint(lambda P: 0.55 * smoothstep(-0.02, 0.1, P[:, 1] + 0.36) * smoothstep(300, 260, back(P)[1]) * smoothstep(60, 78, back(P)[0] - np.interp(back(P)[1], [178, 232, 262, 292], [0, -10, -4, 6])), ROSEDK, on=["neck"])
    b.paint(lambda P: 0.55 * smoothstep(372, 408, back(P)[1]), PLUMDK, on=["trunk", "breast", "rump"])
    for t, D in LEG.items():
        b.paint(lambda P: 0.85 * smoothstep(418, 446, back(P)[1]), CREAM, on=["thigh" + t])
        def bars(P, D=D):                                                         # broad scutes down the front of the shank
            X, Y, x = back(P); c = np.interp(Y, [q[1] for q in D["P"]], [q[0] for q in D["P"]]); f = smoothstep(-1.0, -5.0, X - c); return 0.75 * f * (Y > 486) * (Y < 606) * smoothstep(0.1, 0.24, np.abs((Y / 15.0) % 1 - 0.5) * 2 - 0.02)
        b.paint(bars, ROSE, on=["shank" + t]); b.paint(lambda P: 0.55 * smoothstep(620, 606, back(P)[1]) * smoothstep(596, 606, back(P)[1]), ROSE, on=["toe" + t])


# ==== the wings, folded; the train ==============================================================================================
def side(X, Y, lift=0.0):
    """The flank under a folded wing: how far out it stands at a place of the side view."""
    X, Y = np.asarray(X, float), np.asarray(Y, float); a = 66 * np.sqrt(np.clip(1 - ((X - 150) / 98.0) ** 2 - ((Y - 328) / 76.0) ** 2, 0, 1)); c = 44 + 32 * np.sqrt(np.clip(1 - ((X - 140) / 73.0) ** 2 - ((Y - 316) / 54.0) ** 2, 0, 1))
    return np.maximum(np.maximum(a, np.where(c > 44.01, c, 0)), 40) + lift


LONG = ((0, 0.5), (0.25, 0.85), (0.5, 1.0), (0.72, 0.86), (0.88, 0.5), (1, 0.05))


def add_wings(b):
    def lay(name, P, wide, colour, lift, **kw):
        P = np.array(P, float); Z = spline([(x, y, 0) for x, y in P], n=9); w = side(Z[:, 0], Z[:, 1]); w = np.convolve(np.concatenate([w[:1], w, w[-1:]]), [0.25, 0.5, 0.25], "valid"); line = [L(x, y, q + l) for (x, y, _), q, l in zip(Z, w, np.linspace(lift[0], lift[1], 9))]
        mid = P.mean(0); feather(b, name, line, wide * Q, (1.0, 0.9 * (mid[0] - 150) / 95.0, 0.55 * (326 - mid[1]) / 72.0), colour, "body", mirror=True, **kw)
    # under it, cream and lavender, hanging on the flank
    for i, (a, m, e) in enumerate((((98, 330), (102, 362), (122, 394)), ((112, 334), (120, 372), (148, 404)), ((128, 338), (142, 376), (176, 404)), ((146, 340), (166, 374), (206, 396)))):
        lay(f"flank{i}", (a, m, e), 34, fall([(0, CREAM), (0.6, CREAM), (0.8, LAV), (1, LAV)], LAVLT if i % 2 else None), (1 + i, 3 + i), n=12, m=7, shape=LONG)
    # the long quills that sweep back and up at their ends, each with a pale eye
    for i, (a, m, e) in enumerate((((136, 338), (196, 372), (250, 350)), ((138, 330), (206, 364), (266, 332)), ((140, 320), (206, 350), (276, 314)), ((140, 310), (202, 334), (278, 294)))):
        lay(f"quill{i}", (a, m, e), 32, eyed([(0, CREAM), (0.5, CREAM), (0.68, LAV), (1, LAVLT)], 0.86, (0.075, 0.6), LAVLT), (3 + 2 * i, 12 + 3 * i), n=19, m=9, dense=(0.74, 0.96))
    # rose secondaries, then plum coverts with a lavender crescent each
    for i, (a, m, e) in enumerate((((106, 334), (142, 366), (186, 372)), ((112, 326), (154, 358), (208, 358)), ((118, 314), (164, 344), (222, 340)), ((124, 302), (168, 326), (226, 320)))):
        lay(f"rose{i}", (a, m, e), 36, fall([(0, ROSEDK), (0.5, ROSE), (1, BLUSH)]), (5 + 2 * i, 11 + 2 * i), n=11, m=7)
    for i, (a, m, e) in enumerate((((96, 338), (110, 358), (138, 370)), ((94, 322), (116, 348), (158, 359)), ((96, 306), (126, 332), (178, 342)), ((102, 292), (138, 314), (190, 322)), ((114, 280), (150, 296), (194, 302)))):
        lay(f"covert{i}", (a, m, e), 40, fall([(0, PLUM), (0.6, PLUM), (1, PLUMLT)], None, LAVLT), (6 + 2 * i, 13 + 2 * i), n=13, m=7)
    for i, (dx, dy, long) in enumerate(((16, -44, 1.0), (30, -32, 0.9), (2, -40, 0.85))):                        # a sprig of small eye feathers on the shoulder
        p = L(100, 284, side(100, 284, 6 + i)); e = p + np.array([0.012, dx * Q, -dy * Q]) * long * 1.15
        for s in (1, -1):
            put, far = along([p * (s, 1, 1), ((p + e) / 2 + (0.004, 0, 0)) * (s, 1, 1), e * (s, 1, 1)], (1.0 * s, -0.4, 0.3), 0.012); eyeleaf(b, f"sprig{i}{s}", put, [(0, 3), (0.3 * far, 6.5), (0.55 * far, 10.5), (0.75 * far, 10.5), (0.9 * far, 6.5), (far, 0)], 0.66 * far, 0.58, [(0, LAV), (far, LAVLT)], [(0, LAVDK), (far, LAV)], "body", n=11, thick=1.5)


def add_train(b):
    """Four falls of long feathers from the rump, each lower and paler; the last carries eyes. They part to either side and end above the ground."""
    def one(name, x0, a, m, e, x1, wide, colour, tilt=0.0, n=15, m_=9, dense=None):
        line = [L(*a, x0), L(*m, x0 + (x1 - x0) * 0.45), L(*e, x1)]; feather(b, name, line, wide * Q, (x1 / 60.0, 0.55 - abs(x1) / 220.0, 0.8 - abs(x1) / 200.0), colour, "body", n=n, m=m_, twist=tilt, dense=dense)
    P_ = [(0, PLUM), (0.45, PLUM), (0.75, "#D680B0"), (1, BLUSH)]
    for i, x in enumerate((-15, 0, 15)):                                          # the back's own plum cape
        one(f"cape{i}", x * 1.1, (150 + abs(x) * 0.6, 266 + abs(x) * 0.3), (246 - abs(x) * 0.3, 270 + abs(x) * 0.3), (298 - abs(x) * 0.8, 384), x * 2.0, 62, fall([(0, PLUM), (0.55, PLUM), (1, "#D987B6")]))
    for i, (x, X, Y) in enumerate(((-34, 318, 468), (-13, 348, 472), (13, 352, 460), (34, 324, 454))):
        one(f"fall{i}", x * 0.7, (204, 272), (266, 340), (X, Y), x * 1.5, 50, fall(P_, None, LAVLT if i % 2 else None))
    for i, (x, X, Y) in enumerate(((-46, 282, 502), (-20, 338, 524), (20, 342, 514), (46, 290, 490))):
        one(f"cream{i}", x * 0.5, (190, 318), (236, 398), (X, Y), x * 1.45, 42, fall([(0, ROSE), (0.35, ROSE), (0.6, CREAM), (1, "#F6E9C6")]))
    for i, (x, X, Y) in enumerate(((-50, 314, 574), (-18, 386, 584), (18, 394, 572), (50, 326, 560))):
        put, far = along([L(184, 330, x * 0.42), L(236, 448, x * 0.9), L(X, Y, x * 1.5)], (x / 40.0, 0.55 - abs(x) / 150.0, 0.8 - abs(x) / 130.0), 0.008); w = 25.0
        eyeleaf(b, f"eye{i}", put, [(0, 0.4 * w), (0.2 * far, 0.66 * w), (0.5 * far, 0.9 * w), (0.75 * far, w), (0.88 * far, 0.8 * w), (0.96 * far, 0.44 * w), (far, 0)], 0.845 * far, 1.12, [(0, LAVDK), (0.45 * far, LAV), (0.75 * far, "#C09BDD"), (far, ORCHID)], [(0, LAVDK), (0.6 * far, LAVDK), (far, "#A876C4")], "body", thick=3.0, n=17, steps=(0.0, 0.12, 0.25, 0.38, 0.52, 0.66, 0.8, 0.88, 0.94, 1.0))
    for i, x in enumerate((-30, 0, 30)):                                          # and under them, seen between the legs, a plain curtain
        one(f"under{i}", x * 0.6, (180, 352), (206, 440), (238 - abs(x) * 0.4, 548), x * 1.3, 56, fall([(0, LAVDK), (0.45, LAV), (1, ORCHID)]))


# ==== the head: written straight ahead, then turned ================================================================================
BIG, HC = 1.32, L(82, 146)                                                        # a third over the drawing's size about the top of the neck
YAW = math.radians(-16) - TURN


def hd(X, Y, x=0.0):
    """A place on the head in the side view's pixels, grown and turned."""
    P = (L(X, Y, x) - HC) * BIG; c, s = math.cos(YAW), math.sin(YAW); return np.stack([P[..., 0] * c - P[..., 1] * s, P[..., 0] * s + P[..., 1] * c, P[..., 2]], -1) + HC


def way(X, Y, x):
    c, s = math.cos(YAW), math.sin(YAW); d = np.array([x, X, -Y], float); return unit(d[0] * c - d[1] * s, d[0] * s + d[1] * c, d[2])


def add_head(b):
    turn = lambda V: np.array([hd(X, Y, x) for X, Y, x in zip(*back(V))])
    H = lambda n, s, c, **kw: b.add(n, (turn(s[0]), s[1]), c, "head", **kw)
    H("skull", ell(L(70, 124), (22 * Q, 27 * Q, 23.5 * Q)), ROSE); H("cheek", ell(L(66, 135), (19 * Q, 23 * Q, 15 * Q)), CREAM); H("nape", ell(L(82, 134), (18 * Q, 18 * Q, 22 * Q)), ROSE)
    V, F = tube([L(54, 131), L(40, 135), L(26, 141), L(13, 150)], [12.5 * Q, 9.4 * Q, 6.4 * Q, 1.6 * Q], seg=22, per=7); H("bill", outward((V * (0.8, 1, 1), F)), BILL, fuse=False, surface="shell")
    V, F = tube([L(56, 140), L(42, 143), L(28, 147), L(19, 150)], [8 * Q, 6 * Q, 4 * Q, 1.2 * Q], seg=18, per=6); H("jaw", outward((V * (0.86, 1, 1), F)), BILLDK, fuse=False, surface="shell")
    for i, a in enumerate((-52, -27, 0, 27, 52)):                                 # the crest: five small eye feathers in a fan
        w = math.radians(a); long = (28, 36, 42, 36, 28)[i]; p = np.array([math.sin(w) * 9, 74.0, 106.0]); d = np.array([math.sin(w), 0.12, -math.cos(w)]); put, far = along([hd(q[1], q[2], q[0]) for q in (p, p + d * long * 0.5, p + d * long)], way(-1.0, -0.15, 0.55), 0.012); f = far / 50.0
        eyeleaf(b, f"crest{i}", put, [(0, 3), (0.3 * far, 6.5), (0.55 * far, 10.5), (0.75 * far, 10.5), (0.9 * far, 6.5), (far, 0)], 0.66 * far, 0.58, [(0, ORCHID), (0.4 * far, LAV), (far, LAV)], [(0, PLUM), (0.5 * far, ORCHID), (far, LAV)], "head", n=11, thick=1.5)
    for s in (1, -1):                                                             # plum tufts round the cheek, laid back
        for i, (Y, dy, long) in enumerate(((110, -24, 27), (121, -9, 25), (133, 4, 24), (145, 17, 23), (153, 29, 19))):
            p = np.array([84.0 - 0.02 * (Y - 130) ** 2 * 0.3, Y, 17.0 * s]); e = p + np.array([long * 0.8, dy * 0.8, 12.0 * s]); line = [hd(*p), hd(*((p + e) / 2 + (0, 0, 3 * s))), hd(*e)]
            feather(b, f"tuft{s}{i}", line, 14 * Q * BIG, way(-0.5, -0.1, 1.0 * s), fall([(0, PLUMLT), (0.5, PLUMLT), (1, ORCHID)]), "head", n=8, m=5, thick=0.006, shape=((0, 0.6), (0.3, 1.0), (0.6, 0.72), (0.85, 0.3), (1, 0.04)))


# ==== the ring of eye feathers ==================================================================================================
FACES = math.radians(20) - TURN
FC, FN = hd(98, 128) + np.array([0, 0.008, 0.012]), unit(math.sin(FACES), -math.cos(FACES), 0.0)          # its middle and the way it faces
FX = unit(*np.cross((0, 0, 1.0), FN)); FX = FX * (1 if FX[0] > 0 else -1)
R_, COUNT, OPENING = 112.0, 17, 34.0                                              # its reach in pixels, how many feathers, the degrees left open below


def ringed(r, u, l):
    """A place on the ring: r out along the way u (degrees from the top toward +X), l before it; the whole is cupped a little forward."""
    r, u, l = np.broadcast_arrays(np.asarray(r, float), np.asarray(u, float), np.asarray(l, float)); w = np.radians(u); return FC + ((np.sin(w) * r)[..., None] * FX + (np.cos(w) * r)[..., None] * np.array([0, 0, 1.0]) + (l + 0.07 * r + 0.0009 * r ** 2)[..., None] * FN) * Q


def add_ring(b):
    step = (360 - OPENING) / (COUNT - 1); wide = math.radians(step) * 86 * 0.56
    O = [(8, 2.5), (30, 6.0), (52, 10.2), (68, 14.0), (80, wide), (90, wide * 0.98), (99, wide * 0.78), (106, wide * 0.48), (R_, 0.0)]          # half of a feather's outline: how far out, how wide
    for i in range(COUNT):
        u = OPENING / 2 - 180 + step * i
        def put(r, q, l, u=u):
            return ringed(np.hypot(r, q), u + np.degrees(np.arctan2(q, r)), q * 0.10 + 1.6 * (1 - np.clip(np.abs(q) / wide, 0, 1) ** 2) + l)
        eyeleaf(b, f"ring{i}", put, O, 84.0, 1.0, [(10, "#F5E6B2"), (44, "#F3E0B8"), (62, "#EFC9C6"), (76, ORCHID), (84, LAV), (112, LAV)], [(10, ROSEDK), (50, "#D58BB4"), (78, "#C68CC6"), (92, LAV), (112, LAV)], "head")
    # its back: two falls of short coverts about the plum nape
    for j, (n, r0, r1, w, lift, S) in enumerate(((12, 12, 70, 34, -6, [(0, PLUM), (0.45, "#C76AA2"), (0.8, ROSE), (1, BLUSH)]), (9, 4, 44, 32, -11, [(0, PLUMDK), (0.6, PLUM), (1, PLUMLT)]))):
        st = (360 - OPENING - 14 * j) / (n - 1)
        for i in range(n):
            u = OPENING / 2 + 7 * j - 180 + st * i; e = r1 * (1 - 0.2 * (i % 2)); line = [ringed(r, u, lift - 1.6 * (i % 2) + 2.5 * k) for r, k in ((r0, 0), ((r0 + e) / 2, 0.2), (e, 1.0))]; feather(b, f"ringback{j}{i}", line, w * Q, -FN, fall(S), "head", n=9, m=7, thick=0.007)
    b.add("knot", ell(FC - FN * 9 * Q + (0, 0, -3 * Q), (18 * Q, 11 * Q, 21 * Q)), PLUM, "head", fuse=False, surface="fur")
    for i, (u, long) in enumerate(((-26, 66), (26, 66), (-13, 86), (13, 86), (0, 74))):              # and the nape's mane, falling through the gap along the neck
        line = [ringed(r, 180 + u * (1 - 0.55 * r / 100.0), lift) for r, lift in ((-19, -15), (0, -24 - 1.5 * (i % 2)), (long * 0.5, -18 - 1.5 * (i % 2)), (long, -9))]; feather(b, f"mane{i}", line, 27 * Q, -FN, fall([(0, PLUM), (0.3, PLUMLT), (0.65, PLUMLT), (1, ROSE)]), "head", n=12, m=7, thick=0.008)


# ==== the eyes ==================================================================================================================
class Spot:
    """A place on the turned head for one eye: at(u, v, lift) lands u outward and v up of it."""

    def __init__(self, tree, p, n, s):
        self.n = n; self.p = p; x = unit(*np.cross((0, 0, 1.0), n)); self.y = np.cross(n, x); self.x = x * s; self.at = so.caster(tree, lambda u, v: (self.p + self.x * u + self.y * v + self.n * 0.2, -self.n))


ALMOND = [(-1.12, -0.42), (-0.72, 0.2), (-0.2, 0.62), (0.32, 0.68), (0.78, 0.5), (1.36, 0.74), (0.96, 0.0), (0.58, -0.56), (0.08, -0.74), (-0.5, -0.64)]


def add_eyes(b, tree):
    a, h = 0.0385, 0.03; S = [Spot(tree, hd(56, 121.5, 19 * s), way(-0.62, -0.02, 1.0 * s), s) for s in (1, -1)]
    smooth = lambda O, q=1.0, d=(0, 0): [((u * q + d[0]) * a, (v * q + d[1]) * h) for u, v in spline([(*p, 0) for p in O], per=4, closed=True)[:, :2]]
    white = [(-0.72, -0.36), (-0.4, 0.14), (0.0, 0.36), (0.38, 0.36), (0.72, 0.12), (0.52, -0.36), (0.1, -0.54), (-0.42, -0.5)]
    iris = lambda u, v: ramp(np.clip(0.5 + v / (1.3 * h), 0, 1), [(0, "#8FD4F6"), (0.45, "#B79AF2"), (1, "#8A4FCB")])
    for f in S:
        f.plain = f.at; f.high = lambda u, v, l, at=f.at: at(u, v, np.asarray(l) + 0.0042)         # the closed eye's lines lie over the painted shadow
    def lay(state):
        for f, t in zip(S, "RL"):
            f.at = f.plain if state in ("Open", "Fierce") else f.high
            own = smooth(white); s = 1 if t == "R" else -1
            Y = [(smooth(ALMOND, 1.0), INK, None, 0.0052), (own, "#F2ECFA", None, 0.0066), (within(so.oval(0.0185, 0.0185, (-0.001, -0.002)), own), iris, None, 0.0078), (within(so.oval(0.0082, 0.0105, (-0.001, -0.001)), own), "#3B2166", None, 0.009), (so.oval(0.0052, 0.0058, (-0.007 * s, 0.006)), "#FFFFFF", None, 0.0104)]
            so.eye(b, f, "eye" + t, state, Y, (a, h), INK, brow=(0.18, 0.4), line=0.34, fine=0.012, width=0.95)
    states(b, lay)
    return S


def add_marks(b, tree):
    """What is painted round the eyes, laid before the body is built: a sky-blue shadow, the third eye on the brow, a drop on the cheek."""
    a, h = 0.0385, 0.03
    for s in (1, -1):
        f = Spot(tree, hd(56, 121.5, 19 * s), way(-0.62, -0.02, 1.0 * s), s); O = [(u * a * 1.3 + 0.002, v * h * 1.42 + 0.0005) for u, v in spline([(*p, 0) for p in ALMOND], per=4, closed=True)[:, :2]]
        b.add(f"shadow{s}", cutout(f.at, O, 0.0034, 0.006, 0.014), "#86BFEA", "head", fuse=False, surface="skin")
    n = way(-0.86, -0.5, 0.0); f = Spot(tree, hd(48, 108, 0), n, 1)
    for i, (w, hh, c) in enumerate(((0.0135, 0.0235, "#8E86E0"), (0.0088, 0.0155, PINK), (0.0046, 0.0075, SKY))):
        b.add(f"brow{i}", cutout(f.at, so.oval(w, hh, n=20, p=1.7), 0.0036 + 0.0016 * i, 0.006, 0.012), c, "head", fuse=False, surface="skin")


def mirastrich(src, out):
    k = Kit(src, coat="fur"); b = Aside(k)
    add_body(b); add_head(b); tree = b.skin(0.0095); add_marks(b, tree); add_wings(b); add_train(b); add_ring(b); paint_body(b)
    b.paint(lambda P: inside((P[:, 2] - hd(66, 124)[2] - 0.14 * (P[:, 1] - hd(66, 124)[1])), 0.006) * (P[:, 1] < hd(86, 130)[1]), CREAM, on=["skull", "cheek"])
    def weigh(P, W, bi):
        P = b.back(P)                                                             # the neck goes over from the body to the head along its length
        X, Y, x = back(P); t = smoothstep(318, 190, Y) * (X < 130); legs = W[:, bi["legL"]] + W[:, bi["legR"]]; own = W[:, bi["head"]] + W[:, bi["body"]]; W[:, bi["head"]] = own * t; W[:, bi["body"]] = own * (1 - t); return W
    k.weigh = weigh
    b.build(voxel=0.0102, smooth=4, band=0.008, wband=0.05)
    V, F, _ = k.surfaces[k.name]; add_eyes(b, BVHTree.FromPolygons(b.back(V).tolist(), F))
    k.export(out)


if __name__ == "__main__":
    mirastrich(*args())
