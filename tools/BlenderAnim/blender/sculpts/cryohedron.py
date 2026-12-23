# Cryohedron (No. 2615 of our own, grown from Cryogonal) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cryohedron.py -- <the export's Cryohedron.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2615-Cryohedron.jpg) and its three-view sheet: Cryogonal's one plate
# of ice grown into the new thing, a lattice of three snowflakes at angles: the great flake that stands across it, teal at
# its heart and lilac at its arrowed ends; a second, darker and smaller, turned half a step and swung through the first;
# and before them a star of six unlike points which carries a carved mask of a face with lit eyes and a gem on its brow;
# behind, a rosette of blades. Chains of lilac ice hang from arm to arm. It hovers, all on its one bone.
# Every crystal is a loose hull with a tone to each face; one ball of dark ice at its heart is all that is fused.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, hull, loop, srgb, unit, spline, earclip, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
so, rt = sibling("somnarna"), sibling("raitenko")

TEAL = ("#174A60", "#2C7490", "#4F9FBD", "#93DBEC")                          # deep, shade, tone, light
DARK = ("#0D2C3C", "#164255", "#235E75", "#3F86A0")
LILAC = ("#4F4C9C", "#7775C6", "#9C9FE6", "#CDD0FB")
MASK = ("#226480", "#4393B0", "#74C3DA", "#B4EDF7")
SOCKET, INK, LIT, HEART, GEM = "#3B1A5E", "#1B2446", "#FF4FE6", "#FFE6FF", ("#8C4FC0", "#B878E4", "#D79BF4", "#F6D2FF")
CHAIN = ("#5A53A8", "#8480D2", "#A295E4", "#C6C2FA")
LIGHT = np.array([0.25, -0.62, 0.74])

C = np.array([0.0, 0.0, 0.5])
S = 0.00083                                                                 # a pixel of the drawing


def tones(V, F, pal, seed=0, face=None, by=None, pal2=LILAC, rough=0.12):
    """A tone to each face: by how it stands to the light (seen from its own side, so that the back is lit too), and by
    how far out it lies, from one ice into the other (by: a place's share of the second)."""
    rs = np.random.RandomState(seed); K = np.zeros((len(V), 3))
    for f in F:
        n = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); n = n / max(np.linalg.norm(n), 1e-12); m = V[f].mean(0)
        L = LIGHT.copy(); L[1] = -abs(L[1]) if n[1] <= 0 else abs(L[1])
        t = np.clip(0.5 + 0.5 * (n @ unit(*L)) + rs.uniform(-rough, rough), 0, 1); st = [0.12, 0.42, 0.74, 0.98]
        c = ramp([t], list(zip(st, pal)))[0]
        if by is not None:
            w = float(np.clip(by(m) + rs.uniform(-0.16, 0.16), 0, 1)); c = c * (1 - w) + ramp([t], list(zip(st, pal2)))[0] * w
        K[f] = c
    return K


def ice(b, name, pts, pal=TEAL, seed=0, by=None, pal2=LILAC):
    V, F = hull(np.array(pts), merge=2); b.add(name, (V, F), None, "body", tint=tones(V, F, pal, seed, by=by, pal2=pal2), fuse=False, surface="shell")


# ==== the snowflakes =======================================================================================================
def beam(b, name, M, p, q, w0, w1, h, pal, seed, by, head=0.0, long=0.0):
    """A bar of ice in a flake's plane from p to q (places in it), ridged down both faces; head: the half width of the arrow
    it ends in, long its length. M: the flake's frame (origin, x, y, out)."""
    o, X, Y, N = M; p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q - p); d = (q - p) / L; s = np.array([-d[1], d[0]])
    P = lambda a, u, z: o + X * (p + d * a + s * u)[0] + Y * (p + d * a + s * u)[1] + N * z
    e = h * 0.42; m = L - long if head else L
    pts = [P(a, u * w, z) for a, w in ((0, w0), (m + (0.2 * long if head else 0), w1)) for u, z in ((-1, e), (1, e), (-1, -e), (1, -e), (0, h), (0, -h))]
    if not head:
        pts += [P(L + w1 * 0.9, 0, 0)]
    ice(b, name, pts, pal, seed, by)
    if head:
        k = 0.36 * long
        ice(b, name + "t", [P(m, 0, h), P(m, 0, -h), P(m, w1 * 0.9, e), P(m, -w1 * 0.9, e), P(m, w1 * 0.9, -e), P(m, -w1 * 0.9, -e), P(m + k, head, 0.3 * e), P(m + k, -head, 0.3 * e), P(m + k, head, -0.3 * e), P(m + k, -head, -0.3 * e),
                            P(m + k, 0, h * 1.12), P(m + k, 0, -h * 1.12), P(m + long, 0, 0)], pal, seed + 7, by)


def flake(b, tag, M, R, turn, pal, w, h, by, big=True, long=None):
    """Six arms, each with an arrow at its end, a long pair of side branches and, on the great one, a short pair within."""
    for i in range(6):
        a = math.radians(turn + 60 * i); d = np.array([math.cos(a), math.sin(a)]); s = np.array([-d[1], d[0]]); r = R * (long[i] if long else 1.0); g = (i * 13) % 60
        beam(b, f"{tag}arm{i}", M, d * 0.04, d * r, w, w * 0.86, h, pal, g, by, head=w * 1.95, long=r * 0.27)
        for k, (at, ln, an, hd) in enumerate(((0.5, 0.41, 50, 1.72), (0.3, 0.25, 52, 1.35)) if big else ((0.5, 0.33, 48, 1.4),)):
            for q in (1, -1):
                t = math.radians(an) * q; e = d * math.cos(t) + s * math.sin(t); n = r * ln * (1 + 0.08 * math.sin(i * 2.3 + q + k))
                beam(b, f"{tag}twig{i}{k}{q}", M, d * r * at, d * r * at + e * n, w * 0.72, w * 0.64, h * 0.82, pal, g + 3 + k + (q > 0) * 5, by, head=w * 0.72 * hd, long=n * 0.42)


def frame(o, yaw, lean=0.0, back=False):
    """A plane across the body: its origin, its x and y and the way it looks out (yaw toward +X, lean up)."""
    q, e = math.radians(yaw), math.radians(lean); N = np.array([math.sin(q) * math.cos(e), -math.cos(q) * math.cos(e), math.sin(e)])
    if back:
        N = N * (1, -1, 1)
    X = unit(*np.cross((0, 0, 1.0), N)); return np.array(o, float), X, np.cross(N, X), N


def add_lattice(b):
    far = lambda lo, hi: (lambda m: (np.linalg.norm(m - C) - lo) / (hi - lo))
    flake(b, "great", frame(C, 0), 0.36, 90, TEAL, 0.0285, 0.033, far(0.2, 0.36))
    flake(b, "second", frame(C + (0, -0.012, 0), 50, 12), 0.215, 60, DARK, 0.0215, 0.025, lambda m: (np.linalg.norm(m - C) - 0.17) / 0.17, big=False)
    # the heart, a cluster of crystals packed between the flakes and the star
    crystal = sibling("borealeon").crystal; rs = np.random.RandomState(6)
    for i in range(10):
        a = 2 * math.pi * (i + 0.3 * rs.rand()) / 10; f = (i % 3) * 0.028; d = np.array([math.cos(a), -0.42 + 0.3 * (i % 2), math.sin(a)]); p = C + np.array([math.cos(a) * 0.05, -0.05 - f, math.sin(a) * 0.05])
        T = (LILAC, TEAL, DARK)[(i * 2) % 3] if i % 4 else LILAC
        crystal(b, f"heart{i}", p, d, (0.3, -0.8, 0.5), 0.1 + 0.025 * rs.rand(), 0.046 + 0.012 * rs.rand(), "body", seed=i, thick=0.85, peak=0.62, tones=T[::-1], root=0.8, sink=0.1)
    for i in range(7):
        a = 2 * math.pi * (i + 0.5) / 7; d = np.array([math.cos(a), 0.5, math.sin(a)]); p = C + np.array([math.cos(a) * 0.06, 0.055, math.sin(a) * 0.06])
        crystal(b, f"rear{i}", p, d, (0.1, 0.8, 0.5), 0.09 + 0.02 * rs.rand(), 0.05, "body", seed=30 + i, thick=0.85, peak=0.6, tones=(DARK, TEAL)[i % 2][::-1], root=0.8, sink=0.1)


# ==== the star and its face ================================================================================================
FM = frame(C + (0.022, -0.148, -0.004), 15, 0)                               # it looks a little to +X
Q = 0.000375                                                                # a pixel of the enlarged face


def add_star(b):
    o, X, Y, N = FM
    P = lambda a, r, z: o + (X * math.cos(math.radians(a)) + Y * math.sin(math.radians(a))) * r + N * z
    ARMS = ((94, 0.212), (36, 0.182), (-34, 0.186), (-95, 0.24), (-152, 0.196), (149, 0.252))
    for i, (a, r) in enumerate(ARMS):
        g = 30
        ice(b, f"star{i}", [P(a, r, -0.034), P(a - g, 0.108, -0.012), P(a + g, 0.108, -0.012), P(a - g, 0.1, -0.06), P(a + g, 0.1, -0.06), P(a, 0.075, 0.02), P(a, 0.02, 0.02), P(a, 0.02, -0.07), P(a, r * 0.62, 0.002), P(a, r * 0.6, -0.066)],
            TEAL, 100 + i, by=lambda m, i=i: (0.55, 0.1, 0.45, 0.05, 0.0, 0.25)[i] * float(np.clip((np.linalg.norm(m - o) - 0.07) / 0.1, 0, 1)))
        # a paler ridge laid along each point
        ice(b, f"rib{i}", [P(a, r * 0.93, -0.026), P(a - 9, 0.1, 0.006), P(a + 9, 0.1, 0.006), P(a, 0.1, 0.024), P(a, 0.1, -0.02)], MASK, 120 + i)
    # the back: a rosette of blades in three rows
    B = frame(C + (0, 0.115, 0), 0, 0, back=True); o2, X2, Y2, N2 = B
    R = lambda a, r, z: o2 + (X2 * math.cos(math.radians(a)) + Y2 * math.sin(math.radians(a))) * r + N2 * z
    for row, (n, r, w, z, h, pal, off) in enumerate(((6, 0.165, 24, 0.0, 0.028, TEAL, 0), (6, 0.135, 22, 0.018, 0.028, TEAL, 30), (12, 0.085, 13, 0.038, 0.02, MASK, 15))):
        for i in range(n):
            a = 90 + off + 360 * i / n
            ice(b, f"blade{row}{i}", [R(a, r, z - 0.008), R(a - w, r * 0.5, z), R(a + w, r * 0.5, z), R(a, r * 0.5, z + h), R(a, 0.004, z + h * 1.25), R(a, r * 0.5, z - 0.04), R(a, 0.0, z - 0.04)], pal, 140 + 20 * row + i, by=(lambda m: 0.35) if row == 0 and i % 2 else None)


def place(u, v, h=0.0):
    """The mask's surface: u aside and v up in the enlarged drawing's pixels, h out; it folds back from the nose to the
    cheeks and from the brow to the chin."""
    o, X, Y, N = FM; x, y = np.asarray(u, float) * Q, np.asarray(v, float) * Q
    z = 0.052 - 0.3 * np.abs(x) - 0.9 * np.clip(-y - 0.055, 0, 1) ** 1.3 - 0.18 * np.clip(y - 0.03, 0, 1)
    return o + x[..., None] * X + y[..., None] * Y + (z + np.asarray(h, float))[..., None] * N


def carved(b, name, O, h, deep=0.03, bevel=0.82, rise=0.007, pal=MASK, seed=0, both=False, by=None):
    """A plate of the mask, of any outline: sides, a bevel all round and a flat face, each its own tone."""
    for s in ((1, -1) if both else (1,)):
        p = np.array([(u * s, v) for u, v in O], float)
        if (p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum() < 0:
            p = p[::-1]
        n = len(p); e = np.roll(p, -1, 0) - p; e /= np.linalg.norm(e, axis=1, keepdims=True); nr = np.stack([-e[:, 1], e[:, 0]], 1)     # inward
        k = nr + np.roll(nr, 1, 0); k /= np.maximum((k * nr).sum(1, keepdims=True), 0.55); q = p + k * (1 - bevel) * 60
        A, B_, D = place(p[:, 0], p[:, 1], np.full(n, h)), place(q[:, 0], q[:, 1], np.full(n, h + rise)), place(p[:, 0], p[:, 1], np.full(n, h - deep))
        V, F = [], []
        def add(*c):
            F.append(list(range(len(V), len(V) + len(c)))); V.extend(c)
        for i in range(n):
            j = (i + 1) % n; add(A[i], A[j], B_[j], B_[i]); add(D[i], D[j], A[j], A[i])
        for t in earclip(q):
            add(*[B_[i] for i in t])
        for t in earclip(p):
            add(*[D[i] for i in t[::-1]])
        V = np.array(V); V, F = outward((V, F)); b.add(f"{name}{s}", (V, F), None, "body", tint=tones(V, F, pal, seed + (s < 0), by=by, rough=0.05), fuse=False, surface="shell")


EYE = [(50, -84), (70, -22), (112, 24), (166, 52), (212, 62), (204, 8), (176, -40), (128, -64)]


def add_face(b):
    half = [(0, 150), (85, 165), (150, 200), (200, 318), (224, 235), (206, 172), (268, 176), (258, 55), (268, 16), (230, -34), (180, -118), (152, -205), (0, -330)]
    carved(b, "mask", half + [(-u, v) for u, v in half[-2:0:-1]], 0.0, deep=0.05, bevel=0.86, pal=TEAL, seed=3)
    carved(b, "brow", [(18, 32), (46, 88), (112, 134), (214, 168), (250, 150), (246, 84), (216, 76), (160, 68), (106, 38), (62, -14), (40, -86), (22, -60)], 0.0085, seed=5, both=True, bevel=0.88)
    carved(b, "horn", [(118, 158), (176, 190), (204, 312), (214, 240), (196, 176), (238, 172), (170, 148)], 0.013, seed=8, both=True, bevel=0.93)
    carved(b, "cheek", [(56, -100), (126, -80), (182, -54), (216, -4), (222, 44), (256, 40), (226, -38), (170, -112), (126, -182), (96, -166)], 0.0075, seed=11, both=True, bevel=0.88)
    carved(b, "nose", [(0, 70), (20, -20), (36, -100), (56, -146), (-56, -146), (-36, -100), (-20, -20)], 0.0135, seed=14, bevel=0.84, rise=0.009)
    carved(b, "chin", [(-92, -226), (-50, -184), (50, -184), (92, -226), (74, -262), (0, -330), (-74, -262)], 0.0075, seed=17, bevel=0.84)
    carved(b, "mouth", [(-104, -190), (-52, -146), (52, -146), (104, -190), (98, -222), (46, -180), (-46, -180), (-98, -222)], 0.0035, rise=0.0005, bevel=0.98, pal=(INK, INK, INK, "#2B3C66"), seed=20)
    carved(b, "crest", [(0, 345), (84, 190), (24, 44), (-24, 44), (-84, 190)], 0.0135, seed=23, bevel=0.78, rise=0.01)
    carved(b, "gem", [(0, 214), (46, 146), (0, 84), (-46, 146)], 0.0235, seed=26, bevel=0.58, rise=0.009, pal=GEM)
    carved(b, "rim", [(u + (u - 130) * 0.13, v + (v + 8) * 0.2) for u, v in EYE], 0.0105, both=True, bevel=0.99, rise=0.0005, pal=LILAC, seed=29)
    carved(b, "socket", EYE, 0.0125, both=True, bevel=0.99, rise=0.0005, pal=(SOCKET, SOCKET, SOCKET, "#54287E"), seed=30)


class Spot:
    """A place on the mask for an eye's exact pieces: u outward and v up in metres."""

    def __init__(self, s, u0=140, v0=2):
        self.p = place(np.array(u0 * s), np.array(v0)); o, X, Y, N = FM; self.x, self.y = X * s, Y
        self.at = lambda u, v, l: place((u0 + np.ravel(u) / Q) * s, v0 + np.ravel(v) / Q, 0.0135 + np.ravel(l))


def eyes(b, state):
    m = 1 / Q; SO = [((u - 140) / m, (v - 2) / m) for u, v in EYE]; r = 38 * Q; c = (-3 * Q, -10 * Q)
    inside = lambda k, R: [(c[0] + R * math.cos(t), c[1] + R * math.sin(t) * 0.98) for t in np.linspace(0, 2 * math.pi, k, endpoint=False)]
    for s in (1, -1):
        so.eye(b, Spot(s), f"eye{s}", state, [(so.clip(inside(26, r * 1.28), 0.0165, 0.55), "#8E2BB4", "#8E2BB4", 0.001), (so.clip(inside(26, r), 0.0155, 0.55), LIT, LIT, 0.003), (inside(20, r * 0.55), HEART, HEART, 0.005)],
               (78 * Q, 50 * Q), LIT, brow=(0.12, 0.42), bone="body", line=0.36, fine=0.02, width=0.78, surface="shell")


# ==== the chains ===========================================================================================================
def chain(b, tag, pts, link=0.038, r=0.0055):
    L = spline(pts, per=14); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); n = max(int(round(s[-1] / (link * 0.69))), 2)
    P = np.stack([np.interp(np.linspace(0, s[-1], n), s, L[:, j]) for j in range(3)], 1); T = np.gradient(P, axis=0)
    for i in range(n):
        t = unit(*T[i]); v = np.cross(t, (0.45, -0.88, 0.12)); v = unit(*v); w = np.cross(t, v); g = 0.35 if i % 2 else 1.75; x = v * math.cos(g) + w * math.sin(g)
        O = [(math.cos(q) * link * 0.245 * 1.0, math.sin(q)) for q in np.linspace(0, 2 * math.pi, 10, endpoint=False)]
        ring = [P[i] + t * (np.sign(c_) * link * 0.2 + c_ * 0.55) + x * s_ * link * 0.29 for c_, s_ in O]
        V, F = loop(ring, r, seg=6, per=1); V, F = np.array(V), F
        q = np.clip(0.5 + ((V - P[i]) @ unit(0.2, -0.5, 0.85)) / (link * 0.7), 0, 1); u = i / (n - 1); warm = 0.5 + 0.5 * math.sin(u * 9 + len(tag))
        K = ramp(q, list(zip((0, 0.35, 0.7, 1), CHAIN))); K = K * (1 - 0.3 * warm) + ramp(q, [(0, "#8A4FB8"), (0.5, "#C07FE8"), (1, "#F2C4FF")]) * 0.3 * warm
        b.add(f"link{tag}{i}", (V, F), None, "body", tint=K, fuse=False, surface="metal")


def px(x, y, d):
    return np.array([(x - 515) * S, d, C[2] + (460 - y) * S])


def add_chains(b):
    chain(b, "a", [px(318, 300, -0.128), px(330, 480, -0.15), px(372, 690, -0.14), px(450, 870, -0.115), px(545, 938, -0.09), px(645, 850, -0.055), px(702, 690, -0.03)])
    chain(b, "bb", [px(218, 625, -0.035), px(240, 740, -0.05), px(312, 795, -0.055), px(378, 742, -0.04), px(408, 672, -0.03)])
    chain(b, "ccc", [px(292, 640, 0.035), px(290, 740, 0.045), px(294, 868, 0.05)])
    chain(b, "dd", [px(818, 620, -0.035), px(806, 735, -0.045), px(735, 832, -0.05), px(662, 782, -0.045), px(626, 700, -0.03)])
    chain(b, "e", [px(690, 330, 0.12), px(705, 560, 0.135), px(650, 800, 0.12), px(540, 905, 0.1), px(425, 830, 0.07), px(350, 680, 0.035)])


def cryohedron(src, out):
    k = Kit(src, coat="shell"); b = Bird(k)
    b.add("core", ell(C, (0.085, 0.09, 0.085), sub=3), DARK[0], "body")
    add_lattice(b); add_star(b); add_face(b); add_chains(b)
    b.build(voxel=0.012, smooth=2)
    rt.states(b, lambda state: eyes(b, state))
    k.export(out)


if __name__ == "__main__":
    cryohedron(*args())
