# Mimestro (No. 2122 of our own) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mimestro.py -- <the export's Mimestro.glb> <out.glb>
# From our drawing and its three views (ours_Mimestro_art, _v1 to _v3): a master of the ring, seven heads tall and slim
# as a reed. A tall flared hat over two wings of dark hair, a powdered face with heavy painted lids and a small smile, a
# tailcoat drawn in hard at the waist whose two tails sweep back and curl, striped trousers, curled shoes. Nothing joins
# its hands to its shoulders: two gloves, each in a deep round cuff, float before it and hold the pane of light. The
# pane is seen through, so it is built as what light leaves of a pane: its bright edge and the gleams across it.
# The figure is laid out straight ahead and turned a little toward the game's front camera (Stage), the head some more.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, lathe, slab, sheet, loop, polygon, srgb, inside, unit, on_ell, spline, outward, sibling, args

steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

PINK, PINK2, ROSE, WHITE, WHITE2, FACING = "#EE9ABF", "#D9779F", "#B4527F", "#F1E4EC", "#D9C3D0", "#E4D3DF"
VEST, VEST2, TROUSER, WINE, HAIR, HAIR2 = "#B48DB0", "#8F6A90", "#A32A6A", "#7C1149", "#A83C66", "#842B50"
LID, LID2, LIPS, INK = "#EC86B4", "#C4568A", "#CC5289", "#4A2038"
EDGE, GLEAM = "#84ECFF", "#A6E2EC"

YAW = 14.0                                                    # the figure's turn toward +X, in degrees
HEAD_AT, HEAD_YAW, HEAD_ROLL = np.array([0, -0.012, 0.905]), 9.0, -4.0
HC, HR = np.array([0, -0.016, 0.984]), np.array([0.0835, 0.081, 0.099])                      # the head


def rz(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def ry(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[c, 0, s], [0, 1.0, 0], [-s, 0, c]])


class Stage:
    """The kit seen by a figure that looks straight ahead: every place is turned by YAW, and what is laid on the head by
    the head's own turn first. A pair is made of two turned parts, since the kit mirrors about the model's own middle."""

    def __init__(self, k):
        self.k, self.B, self.H = k, rz(YAW), rz(HEAD_YAW) @ ry(HEAD_ROLL)

    def out(self, V, head=False):
        V = np.asarray(V, float)
        return ((V - HEAD_AT) @ self.H.T + HEAD_AT if head else V) @ self.B.T

    def back(self, P, head=False):
        P = np.asarray(P, float) @ self.B
        return (P - HEAD_AT) @ self.H + HEAD_AT if head else P

    def way(self, d, head=False):
        d = np.asarray(d, float)
        return (d @ self.H.T if head else d) @ self.B.T

    def add(self, name, shape, colour, bone, mirror=False, head=False, **kw):
        V, F = shape; V = np.asarray(V, float)
        if not mirror:
            self.k.add(name, (self.out(V, head), F), colour, bone, **kw); return
        for s, side in ((1, "R"), (-1, "L")):
            self.k.add(name + side, (self.out(V * (s, 1, 1), head), F if s > 0 else [f[::-1] for f in F]), colour, bone.format(s=side), **kw)

    def paint(self, mask, colour, on=None, head=False):
        self.k.paint(lambda P: mask(self.back(P, head)), colour, on=on)

    def decal(self, p, n, half, colour, up=(0, 0, 1.0), **kw):
        self.k.decal(self.out(p, True), self.way(n, True), half, colour, up=self.way(up, True), **kw)


def loft(rows, seg=44, per=6):
    """A body from its sections, each (height, middle x, middle y, half width, half depth), smooth from one to the next."""
    R = spline(rows, per=per); a = np.linspace(0, 2 * math.pi, seg, endpoint=False); m = len(R)
    V = np.concatenate([np.stack([r[1] + r[3] * np.sin(a), r[2] - r[4] * np.cos(a), np.full(seg, r[0])], 1) for r in R])
    F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(m - 1) for j in range(seg)]
    return outward((V, F + [list(range(seg))[::-1], [(m - 1) * seg + j for j in range(seg)]]))


def tinted(at, nu, nv, thick, over, under, toward):
    """A thick sheet with colours of its own on each face, given from u and v; over is the face that looks toward."""
    V, F = sheet(at, nu, nv, thick); n = nu * nv
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij")
    first = ((V[:n] - V[n:]) @ np.array(toward, float)).mean() > 0
    A, B = over(u.ravel(), v.ravel()), under(u.ravel(), v.ravel())
    return outward((V, F)), np.concatenate([A, B] if first else [B, A])


def two(mask, a, b):
    return np.where(np.asarray(mask)[:, None], srgb(a)[None], srgb(b)[None])


# ---- the trunk and the coat on it ----------------------------------------------------------------------------------------------
TRUNK = [(0.575, 0, 0.006, 0.086, 0.066), (0.615, 0, 0.008, 0.098, 0.074), (0.655, 0, 0.006, 0.09, 0.068), (0.7, 0, 0.002, 0.074, 0.058), (0.745, 0, 0.0, 0.088, 0.06), (0.79, 0, -0.002, 0.108, 0.068),
         (0.83, 0, -0.002, 0.118, 0.069), (0.862, 0, 0.0, 0.106, 0.061), (0.884, 0, 0.0, 0.068, 0.05), (0.9, 0, 0.0, 0.044, 0.042)]
_T = spline(TRUNK, per=8)


def skin(a, z, lift=0.0):
    """The coat's surface a degrees round from the front toward +X, at a height, lifted off it."""
    a = np.radians(np.asarray(a, float)); z = np.asarray(z, float)
    c, rx, ry_ = (np.interp(z, _T[:, 0], _T[:, i]) for i in (2, 3, 4))
    return np.stack([(rx + lift) * np.sin(a), c - (ry_ + lift) * np.cos(a), z + 0 * a], -1)


def turn_of(P):
    c, rx, ry_ = (np.interp(P[:, 2], _T[:, 0], _T[:, i]) for i in (2, 3, 4))
    return np.degrees(np.arctan2(P[:, 0] / rx, -(P[:, 1] - c) / ry_))


OPEN = lambda z: np.interp(z, [0.585, 0.625, 0.665, 0.7, 0.75, 0.8, 0.86], [118, 84, 50, 27, 27, 25, 17])        # where the coat's front edge stands
LAPEL = lambda z: np.interp(z, [0.7, 0.735, 0.775, 0.81, 0.85, 0.87], [0, 11, 22, 30, 30, 18])                      # how broad its white facing is
SPINE = lambda z: np.interp(z, [0.58, 0.64, 0.7, 0.76, 0.81, 0.85], [52, 38, 30, 46, 66, 70])                       # half the white panel of its back


def add_trunk(b):
    b.add("trunk", loft(TRUNK), PINK, "body")
    b.add("hips", ell((0, 0.006, 0.585), (0.08, 0.062, 0.05)), TROUSER, "body")
    on = ["trunk", "hips"]; e = 3.2
    m = lambda f: (lambda P: f(np.abs(turn_of(P)), P[:, 2]))
    b.paint(m(lambda a, z: inside(180 - SPINE(z) - a, e)), WHITE, on=on)
    b.paint(m(lambda a, z: inside(a - OPEN(z) - LAPEL(z), e) * (z > 0.7)), FACING, on=on)
    b.paint(m(lambda a, z: inside(a - OPEN(z), e)), VEST, on=on)
    b.paint(m(lambda a, z: inside(z - 0.648, 0.005) * inside(a - OPEN(np.maximum(z, 0.6)), e)), TROUSER, on=on)
    def vest(u, v):
        q = u * 2 - 1; hem = np.interp(np.abs(q), [0, 0.06, 0.36, 0.68, 1], [0.652, 0.642, 0.607, 0.63, 0.65]); z = 0.835 + (hem - 0.835) * v
        return skin(q * np.minimum(OPEN(z) + 1, 58), z, 0.0045)
    shape, col = tinted(vest, 41, 22, 0.009, lambda u, v: two((v > 0.955) | (np.abs(u - 0.5) < 0.014), VEST2, VEST), lambda u, v: np.tile(srgb(VEST2), (len(u), 1)), (0, -1, 0))
    b.add("vest", shape, col, "body", fuse=False)
    z = np.linspace(0.868, 0.65, 18)
    b.add("seam", outward(tube(skin(180 - SPINE(z), z, 0.0), [0.0048] * 18, seg=8, per=2)), PINK2, "body", fuse=False, mirror=True)
    b.add("shoulder", ell((0.104, 0.0, 0.845), (0.04, 0.042, 0.036)), PINK, "body", mirror=True)
    b.add("neck", tube([(0, 0.002, 0.88), (0, -0.004, 0.93)], [0.036, 0.034]), WHITE2, "head")
    # the coat's front edge and the facing's, drawn as one line each, standing a little proud
    z = np.linspace(0.866, 0.6, 24)
    b.add("edge", outward(tube(skin(OPEN(z), z, 0.002), [0.006] * 24, seg=8, per=2)), ROSE, "body", fuse=False, mirror=True)
    z = np.linspace(0.866, 0.708, 14)
    b.add("facing", outward(tube(skin(OPEN(z) + LAPEL(z), z, 0.0005), np.interp(z, [0.708, 0.73, 0.85, 0.866], [0.003, 0.0045, 0.0045, 0.003]), seg=8, per=2)), PINK2, "body", fuse=False, mirror=True)
    for name, a, z in (("button", 39, 0.7), ("backbutton", 150, 0.695)):
        p, n = skin(a, z), unit(math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)
        b.add(name, lathe(p - n * 0.003, n, [(0, 0), (0.0125, 0), (0.0125, 0.006), (0.008, 0.0105), (0, 0.011)], seg=18), ROSE, "body", fuse=False, mirror=True, surface="plastic")
    # a white jabot, pleated, that falls from a knot
    def fall(u, v):
        x = (u - 0.5) * 2; w = 0.013 + 0.022 * v ** 0.8
        return np.stack([x * w, -0.076 - 0.012 * np.sin(np.pi * v) + 0.005 * np.cos(u * 6 * np.pi) * v + 0.008 * x * x, 0.862 - 0.066 * v + 0.007 * np.cos(u * 6 * np.pi) * v ** 2 + 0.012 * x * x * v], -1)
    b.add("jabot", outward(sheet(fall, 25, 9, 0.011)), WHITE, "body", fuse=False)
    b.add("knot", outward(ell((0, -0.075, 0.866), (0.019, 0.017, 0.013), sub=3)), WHITE2, "body", fuse=False)


def add_collar(b):
    """A tall standing collar, open under the chin, its lining dark."""
    def at(u, v, d=0.0):
        a = np.radians(34 + 292 * u); side = np.abs(u - 0.5) * 2
        r = 0.052 + d + (0.024 + 0.014 * side ** 3) * v ** 1.3
        return np.stack([r * 1.08 * np.sin(a), 0.004 - r * np.cos(a), 0.872 + (0.066 + 0.016 * side ** 3) * v], -1)
    (V, F), C = tinted(at, 43, 8, 0.013, lambda u, v: two(v > 0.86, PINK2, PINK), lambda u, v: two(v > 0.93, PINK2, WINE), (0, 0, 0))
    n = len(V) // 2; r = np.hypot(V[:, 0], V[:, 1]); out = r[:n].mean() > r[n:].mean()
    A = two(np.tile(np.linspace(0, 1, 8), 43) > 0.86, PINK2, PINK); W = two(np.tile(np.linspace(0, 1, 8), 43) > 0.93, PINK2, WINE)
    b.add("collar", (V, F), np.concatenate([A, W] if out else [W, A]), "body", fuse=False)


def add_epaulettes(b):
    E = np.array([0.127, 0.0, 0.872])
    b.add("pad", outward(ell(E, (0.052, 0.05, 0.02), rot=(0, 11, 0), sub=3)), PINK, "body", fuse=False, mirror=True)
    R = [E + (0.05 * math.cos(t), 0.049 * math.sin(t), -0.004 - 0.0095 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 22, endpoint=False)]
    b.add("rope", loop(R, 0.0095, seg=8, per=2), PINK2, "body", fuse=False, mirror=True)
    # the fringe: one pleated fall round the outer side
    def fall(u, v):
        t = np.radians(-118 + 236 * u); r = 1 + 0.16 * v + 0.05 * v * np.cos(u * 18 * np.pi)
        return np.stack([E[0] + 0.05 * r * np.cos(t), E[1] + 0.049 * r * np.sin(t), E[2] - 0.008 - 0.0095 * np.cos(t) - (0.047 + 0.004 * np.cos(u * 18 * np.pi)) * v], -1)
    shape, col = tinted(fall, 73, 5, 0.009, lambda u, v: two(np.cos(u * 18 * np.pi) > -0.35, PINK, PINK2), lambda u, v: np.tile(srgb(ROSE), (len(u), 1)), (1, 0, 0))
    b.add("fringe", shape, col, "body", fuse=False, mirror=True)


def add_tails(b):
    """The coat's skirt: from the waist round the hips and back, parted behind, each tail drawn to a curl."""
    C = spline([(0.03, 0.046, 0.69), (0.052, 0.088, 0.6), (0.086, 0.142, 0.485), (0.124, 0.19, 0.385), (0.175, 0.228, 0.305), (0.238, 0.248, 0.262), (0.3, 0.246, 0.274), (0.338, 0.236, 0.326), (0.328, 0.23, 0.37)], n=45)
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = np.array([unit(*(m - t * (m @ t))) for m, t in zip(np.linspace((0.42, 0.9, 0.2), (0.05, 1.0, 0.35), 45), T)])
    S = np.cross(N, T); S *= np.sign(S[20] @ (1.0, 0.1, 0.4))
    W = np.interp(np.linspace(0, 1, 45), [0, 0.1, 0.25, 0.4, 0.55, 0.7, 0.83, 0.93, 1], [0.044, 0.07, 0.098, 0.103, 0.088, 0.06, 0.036, 0.02, 0.004])
    pick = lambda A, i: np.stack([np.interp(i, np.arange(45), A[:, c]) for c in range(3)], -1)
    def at(u, v):
        i, q = v * 44, u * 2 - 1; w = np.interp(i, np.arange(45), W)
        round_ = np.clip(q, 0, 1) ** 2 * np.clip(1 - v * 2.0, 0, 1) * 0.085                      # at the hip it comes round to the side
        return pick(C, i) + pick(S, i) * (q * w)[..., None] - pick(N, i) * (round_ + 0.22 * w * q * q)[..., None]
    over = lambda u, v: two(u > 0.955, PINK2, PINK) * (u > 0.47)[:, None] + two((u < 0.045) & (v > 0.42), PINK2, WHITE) * (u <= 0.47)[:, None]
    thin = np.interp(np.linspace(0, 1, 45), [0, 0.75, 1], [0.015, 0.014, 0.004])[None, :, None] * np.ones((23, 1, 1))
    shape, col = tinted(at, 23, 45, thin, over, lambda u, v: two(np.abs(u - 0.5) > 0.455, PINK2, ROSE), (0.3, 0.9, 0.3)); shape = (shape[0] + np.array([0, 0.004, 0]), shape[1])
    for s, side in ((1, "R"), (-1, "L")):                                                    # the far tail hangs a little lower than the near one
        V = shape[0] * (s, 1, 1)
        b.add("tail" + side, (V, shape[1] if s > 0 else [f[::-1] for f in shape[1]]), col, "body", fuse=False)


# ---- the legs -------------------------------------------------------------------------------------------------------------------
LEGS = {"R": [(0.042, 0.004, 0.6), (0.06, -0.026, 0.46), (0.07, -0.046, 0.335), (0.076, -0.034, 0.2), (0.08, -0.028, 0.092)],
        "L": [(-0.042, 0.006, 0.6), (-0.052, 0.006, 0.46), (-0.057, 0.006, 0.335), (-0.062, 0.02, 0.2), (-0.066, 0.026, 0.092)]}
TOES = {"R": 34.0, "L": -44.0}


def add_legs(b):
    for side, s in (("R", 1), ("L", -1)):
        P = np.array(LEGS[side]); bone = "leg" + side
        b.add("leg" + side, tube(P, [0.05, 0.047, 0.0375, 0.0365, 0.0315], seg=18), TROUSER, bone)
        L = spline(P, per=8)[::-1]
        b.paint(lambda Q, L=L, s=s: inside(0.004 - s * (Q[:, 0] - np.interp(Q[:, 2], L[:, 2], L[:, 0])), 0.0055) * (Q[:, 2] < 0.64) * (s * Q[:, 0] > 0), WHITE, on=["leg" + side, "hips"])
        A = P[-1].copy(); A[2] = 0; q = math.radians(TOES[side]); f, up = np.array([math.sin(q), -math.cos(q), 0]), np.array([0, 0, 1.0])
        b.add("spat" + side, tube([A + up * 0.098, A + f * 0.012 + up * 0.066, A + f * 0.052 + up * 0.044], [0.033, 0.035, 0.03], seg=16), WHITE, bone)
        b.add("shoe" + side, outward(tube([A - f * 0.034 + up * 0.03, A + f * 0.022 + up * 0.0335, A + f * 0.082 + up * 0.0335, A + f * 0.136 + up * 0.044, A + f * 0.168 + up * 0.081, A + f * 0.158 + up * 0.119, A + f * 0.128 + up * 0.122, A + f * 0.122 + up * 0.102],
                                              [0.0285, 0.0345, 0.0355, 0.0275, 0.0205, 0.0165, 0.0135, 0.0095], seg=16, per=5)), TROUSER, bone, fuse=False, surface="leather")
        b.add("heel" + side, lathe(A - f * 0.03, up, [(0, 0), (0.0265, 0), (0.0285, 0.026), (0.027, 0.046), (0, 0.046)], seg=20), WINE, bone, fuse=False, surface="leather")
        b.add("cuff" + side, loop([A + up * 0.104 + np.array([math.cos(t), math.sin(t), 0]) * 0.0335 for t in np.linspace(0, 2 * math.pi, 20, endpoint=False)], 0.0075, seg=8, per=1), WINE, bone, fuse=False)


# ---- the head -------------------------------------------------------------------------------------------------------------------
def add_head(b):
    H = dict(head=True)
    def chin(V):
        V = V.copy(); t = np.clip(-V[:, 2], 0, 1)
        V[:, 0] *= 1 - 0.42 * t ** 1.6; V[:, 1] *= 1 - 0.16 * t ** 1.5
        return V
    b.add("face", ell(HC, HR, deform=chin), WHITE, "head", surface="skin", **H)
    b.add("hair", ell(HC + (0, 0.032, 0.012), (0.088, 0.07, 0.08)), HAIR, "head", **H)
    line = lambda P: P[:, 1] - (HC[1] - 0.004 + 0.032 * np.clip((HC[2] + 0.01 - P[:, 2]) / 0.06, 0, 1))
    b.paint(lambda P: inside(line(P), 0.004) * (P[:, 2] > 0.88), WHITE, on=["hair", "face"], **H)
    # a wing of hair at each side: a broad one that sweeps out and up, two shorter points under it
    ax = (0.1, -1, 0.12)
    for i, (pts, r, c) in enumerate((([(0.05, 0.02, 1.008), (0.106, 0.018, 0.998), (0.15, 0.02, 1.012), (0.184, 0.022, 1.062)], [0.046, 0.049, 0.036, 0.008], HAIR),
                                     ([(0.052, 0.024, 0.985), (0.1, 0.024, 0.964), (0.136, 0.025, 0.962), (0.164, 0.026, 0.985)], [0.04, 0.039, 0.027, 0.008], HAIR),
                                     ([(0.045, 0.045, 0.995), (0.098, 0.052, 0.98), (0.14, 0.055, 0.99), (0.168, 0.056, 1.026)], [0.046, 0.045, 0.032, 0.008], HAIR))):
        b.add(f"wing{i}", outward(blade(pts, r, ax, 0.66)), c, "head", mirror=True, **H)
    b.add("nose", outward(ell(HC + (0, -0.083, -0.018), (0.0165, 0.0165, 0.015), sub=3)), LID, "head", fuse=False, surface="skin", **H)


def face_at(x, z, lift=0.0):
    """The face's surface at x and z from its middle, and its outward direction there."""
    d = (x / HR[0], -math.sqrt(max(1 - (x / HR[0]) ** 2 - (z / HR[2]) ** 2, 0.05)), z / HR[2])
    return on_ell(HC, HR, np.array(d) * HR, lift=lift)


def add_paint(b):
    """The paint on the face: a heavy lid over each eye, a drop under it, a blush, the lips and the ends of the smile."""
    for s in (1, -1):
        fl = lambda P: polygon([(s * u, v) for u, v in P][::s])
        p, n = face_at(0.038 * s, 0.031)
        b.decal(p, n, (0.0385, 0.034), LID, eps=0.003, rings=8, segs=56, outline=fl([(-0.86, -0.75), (-0.9, -0.05), (-0.45, 0.72), (0.2, 0.98), (0.8, 0.7), (1.05, 0.1), (0.98, -0.5), (0.3, -0.95), (-0.4, -0.95)]))
        p, n = face_at(0.042 * s, -0.0225)
        b.decal(p, n, (0.0085, 0.0125), LID2, eps=0.0038, rings=5, segs=36, outline=fl([(-0.95, 0.85), (0.95, 0.85), (0.3, -0.3), (0.0, -1.0), (-0.3, -0.3)]))
        p, n = face_at(0.06 * s, -0.02)
        b.decal(p, unit(0.62 * s, -1, 0), (0.0155, 0.02), LID, eps=0.0032, rings=6, segs=44, outline=fl([(-0.4, 0.8), (0.4, 0.95), (0.95, 0.3), (0.6, -0.5), (0.0, -1.0), (-0.7, -0.45), (-0.9, 0.2)]))
    p, n = face_at(0, -0.055)
    b.decal(p, unit(0, -1, -0.1), (0.0335, 0.0145), LIPS, eps=0.004, rings=8, segs=84, outline=polygon([(-1, 1.0), (-0.8, 0.86), (-0.45, 0.6), (-0.18, 0.58), (0, 0.42), (0.18, 0.58), (0.45, 0.6), (0.8, 0.86), (1, 1.0), (0.78, 0.1), (0.42, -0.6), (0, -0.85), (-0.42, -0.6), (-0.78, 0.1)]))


def add_hat(b):
    """A tall hat, waisted and flared, its broad panels of pink and white leaning round it; a dark band; a brim curled up
    at its sides."""
    H = dict(head=True, fuse=False); O, d = HC + (0, 0.006, 0.066), unit(0.0, 0.07, 1); HT = 0.258
    a = np.array([1.0, 0, 0]); c = np.cross(d, a)
    rad = lambda t: 0.079 + 0.034 * np.clip(t - 0.16, 0, 1) ** 1.5 / 0.84 ** 1.5
    T = np.concatenate([np.linspace(0.02, 0.97, 24), [0.992, 1.0, 1.004, 1.004]]); R = np.concatenate([rad(np.linspace(0.02, 0.97, 24)), [rad(1.0) - 0.002, rad(1.0) - 0.009, rad(1.0) - 0.03, 0.002]])
    m, n = len(T), 13; V, F, C = [], [], []
    for i in range(6):                                                                         # pink ones broad above, white ones broad below
        swell = lambda t: 11 * np.sin(np.pi * 0.5 * np.clip(t, 0, 1))
        lo, hi = (60 * i - (swell(T) if i % 2 == 0 else -swell(T)) - 26 * T + 22), (60 * (i + 1) + (swell(T) if i % 2 == 0 else -swell(T)) - 26 * T + 22)
        o = len(V)
        for j in range(n):
            q = np.radians(lo + (hi - lo) * j / (n - 1))
            V.extend(O + d * (T * HT)[:, None] + R[:, None] * (np.sin(q)[:, None] * a - np.cos(q)[:, None] * c))
        F += [[o + j * m + r, o + (j + 1) * m + r, o + (j + 1) * m + r + 1, o + j * m + r + 1] for j in range(n - 1) for r in range(m - 1)]
        C.append(two(np.tile((T > 0.99) | (i % 2 == 0), n), PINK, WHITE))
    V = np.array(V)
    b.add("hat", (V, F if sum(np.dot(V[f[0]] - O - d * HT * 0.5, np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])) for f in F) > 0 else [f[::-1] for f in F]), np.concatenate(C), "head", surface="cloth", **H)
    b.add("band", lathe(O, d, [(0, 0.022), (0.086, 0.022), (0.088, 0.03), (0.0855, 0.071), (0.083, 0.077), (0, 0.077)], seg=48), WINE, "head", surface="cloth", **H)
    def brim(u, v):
        t = 2 * math.pi * u; r = 0.074 + 0.064 * v
        return O + np.stack([r * 1.08 * np.sin(t), -r * np.cos(t), 0.02 + 0.043 * np.abs(np.sin(t)) ** 2.4 * v ** 1.7 - 0.011 * np.cos(t) ** 2 * v], -1)
    shape, col = tinted(brim, 61, 8, 0.012, lambda u, v: two(v > 0.8, PINK, WHITE), lambda u, v: np.tile(srgb(PINK), (len(u), 1)), (0, 0, 1))
    b.add("brim", shape, col, "head", surface="cloth", **H)
    t = np.linspace(0, 1, 48, endpoint=False)
    b.add("brimrim", loop(brim(t, np.ones(48)), 0.0088, seg=8, per=1), PINK, "head", surface="cloth", **H)


# ---- the forearms, the gloves and the pane -----------------------------------------------------------------------------------------
TL, TR, BR, BL = (np.array(p) for p in ((-0.3, -0.3, 0.862), (0.148, -0.27, 0.842), (0.15, -0.252, 0.6), (-0.296, -0.286, 0.588)))


def add_pane(b):
    """What light leaves of a pane: its edge, and two gleams that cross it."""
    for i, (p, q) in enumerate(((TL, TR), (TR, BR), (BR, BL), (BL, TL))):
        b.add(f"paneedge{i}", outward(tube([p, (p + q) / 2, q], [0.0094] * 3, seg=10, per=2)), EDGE, "body", fuse=False, glow=EDGE)
    at = lambda u, v: (TL * (1 - u) + TR * u) * (1 - v) + (BL * (1 - u) + BR * u) * v
    for i, (u, w) in enumerate(((0.34, 0.062), (0.43, 0.02))):
        P = [at(u - w / 2, 0.01), at(u + w / 2, 0.01), at(u + w / 2 - 0.2, 0.99), at(u - w / 2 - 0.2, 0.99)]
        ex = unit(*(P[1] - P[0])); ez = P[0] - P[3]; ez = unit(*(ez - ex * (ez @ ex)))
        b.add(f"gleam{i}", slab([((p - P[0]) @ ex, (p - P[0]) @ ez) for p in P], P[0], ex, ez, 0.0075), GLEAM, "body", fuse=False, glow=GLEAM)


def add_hand(b, side, palm, d, n, back, fingers, thumb):
    """A gloved hand afloat in its cuff: palm its middle, d the way its fingers go, n the way its palm looks, back the way
    its cuff goes from the wrist. fingers: each (degrees it is fanned, its length, how far it curls toward the palm)."""
    bone = "arm" + side; P, d, e = np.array(palm, float), unit(*d), unit(*back); n = np.array(n, float); n = unit(*(n - d * (n @ d))); x = np.cross(d, n)
    V, F = ell((0, 0, 0), (0.0385, 0.0225, 0.043)); b.add("palm" + side, outward((V @ np.stack([x, n, d]) + P, F)), WHITE, bone, surface="cloth")
    b.add("wrist" + side, tube([P, P + e * 0.082], [0.028, 0.0265]), WHITE, bone, surface="cloth")
    for i, (a, L, curl) in enumerate(fingers):
        q = math.radians(a); f = d * math.cos(q) + x * math.sin(q); o = P + d * 0.026 + x * (0.0215 * (i - 1.5) * -1)
        m = o + unit(*(f + n * curl * 0.35)) * L * 0.5; t = m + unit(*(f + n * curl)) * L * 0.5
        b.add(f"finger{side}{i}", tube([o, m, t], [0.0155, 0.0142, 0.0118], seg=12), WHITE, bone, surface="cloth")
    b.add("thumb" + side, tube([P + np.array(q) @ np.stack([x, n, d]) for q in thumb], [0.0165, 0.0155, 0.0125], seg=12), WHITE, bone, surface="cloth")
    # the cuff: a deep cup, dark within round the wrist, a soft lip, and behind a clean dished bottom in a round rim
    rows = [(0, 0.05, WINE), (0.056, 0.046, WINE), (0.069, 0.008, ROSE), (0.0705, 0.006, PINK2), (0.077, 0.0, PINK2), (0.0835, 0.005, PINK2), (0.0855, 0.017, PINK2), (0.0853, 0.0185, PINK), (0.0865, 0.05, PINK), (0.084, 0.086, PINK), (0.0775, 0.107, PINK),
            (0.068, 0.1155, PINK), (0.0585, 0.1145, PINK), (0.0575, 0.1135, PINK2), (0.05, 0.106, PINK2), (0.03, 0.1015, PINK2), (0, 0.1005, PINK2)]
    b.add("cuff" + side, lathe(P + e * 0.034, e, [(r, t) for r, t, _ in rows], seg=44), np.vstack([np.tile(srgb(c), (1 if r < 1e-9 else 44, 1)) for r, _, c in rows]), bone, fuse=False, surface="cloth")


# ---- the eyes: calm, half under their painted lids --------------------------------------------------------------------------------------
ALMOND = [(-1.0, -0.14), (-0.62, 0.24), (-0.1, 0.43), (0.45, 0.47), (0.92, 0.36), (1.1, 0.12), (0.72, -0.42), (0.2, -0.76), (-0.35, -0.76), (-0.8, -0.46)]


def eye(u, v):
    c = np.tile(srgb("#F8F3F7"), (len(u), 1))
    c[np.hypot((u + 0.1) / 0.5, (v - 0.04) / 0.8) < 1] = srgb("#7B4C78")
    c[np.hypot((u + 0.1) / 0.29, (v - 0.04) / 0.48) < 1] = srgb(INK)
    c[np.hypot((u - 0.12) / 0.17, (v - 0.26) / 0.22) < 1] = (1, 1, 1)
    c[v > 0.3 - 0.12 * (u - 0.3) ** 2] = srgb(INK)                                          # the lashes along the lid
    return c


def mimestro(src, out):
    k = Kit(src, coat="cloth")
    b = Stage(k)
    add_trunk(b); add_collar(b); add_epaulettes(b); add_tails(b)
    add_legs(b)
    add_head(b); add_hat(b); add_paint(b); add_pane(b)
    k.build(voxel=0.0078, smooth=4, band=0.0045, wband=0.028)
    E = []
    for s in (1, -1):
        p, n = face_at(0.0385 * s, 0.009); n = unit(0.36 * s, -1, 0.04); up = b.way((0, 0, 1.0), True)
        E.append((steady(k, b.out(p, True), b.way(n, True), up, reach=0.0024), b.way(n, True)))
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0295, 0.0275), ALMOND, eye, LID, INK, up=tuple(b.way((0, 0, 1.0), True)), rimwide=1.13, shut=1.04, line=0.15, rings=26, segs=80, lift=0.002))
    add_hand(b, "L", (-0.313, -0.288, 0.892), (-0.42, -0.42, -0.8), (0.5, 0.45, -0.5), (0.6, 0.74, 0.3), [(-20, 0.083, 0.15), (-5, 0.092, 0.2), (9, 0.088, 0.3), (24, 0.074, 0.4)], [(0.03, 0.006, 0.0), (0.05, 0.022, 0.026), (0.048, 0.036, 0.056)])
    add_hand(b, "R", (0.166, -0.256, 0.576), (-0.6, -0.66, -0.3), (-0.2, 0.1, 1), (0.6, 0.72, 0.36), [(24, 0.074, 0.3), (9, 0.086, 0.22), (-5, 0.09, 0.15), (-20, 0.082, 0.1)], [(0.03, 0.01, -0.004), (0.036, 0.036, 0.012), (0.026, 0.06, 0.02)])
    k.build(voxel=0.006, smooth=3, band=0.004, wband=0.02, name="gloves")
    k.export(out)


if __name__ == "__main__":
    mimestro(*args())
