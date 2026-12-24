# Falinks sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/falinks.py -- <the export's Falinks.glb> <out.glb>
# From its 3D picture: six round soldiers in yellow helmets, marching. The brass comes first, half as big again as the rest, with
# a tall red horn, a lobed crest behind it and a yellow spike between the eyes; at each side a shield, a white target on it
# and a red boss. The five troopers follow him in a bend that goes back and closes, so that from the front every one is seen:
# big ones, where the export had a row of beads. Each is one function (soldier) in his own axes, on his own bone.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, tube, srgb, unit, spline, outward, args, sibling

hy = sibling("hypno"); lx, so, ball, Z, cutout = hy.lx, hy.so, hy.ball, hy.Z, hy.cutout
YELLOW, YELLOWDK, YELLOWLT, RED, REDDK, BLACK, WHITE, CYAN, INK = "#F7C52A", "#D79D18", "#FBDD55", "#E2201C", "#B21414", "#26221F", "#F2EFEA", "#3CB8E8", "#15120F"
E, N = hy.View.E, hy.View.N
R0 = 0.104
# (bone, right and near in the brass's radii as the front camera sees it, how big, how far he looks to the picture's left)
FILE = [("body", -1.26, 0.70, 1.0, 27), ("trooper1", 0.0, 0.16, 0.70, 36), ("trooper2", 0.99, -0.20, 0.69, 38), ("trooper3", 1.62, -1.10, 0.68, 30), ("trooper4", 1.42, -2.20, 0.67, 4), ("trooper5", 0.52, -2.84, 0.66, -26)]
MID = np.array((-0.02, 0.085, 0.0))
FACE = [(0, 1), (7, 10), (12, 22), (20, 28), (31, 29), (42, 24), (50, 14), (53, 0), (52, -14), (46, -27), (35, -37), (23, -40), (11, -37), (4, -31), (0, -26)]


def round_(L):
    return [tuple(p) for p in spline([(*p, 0) for p in L], n=36)[:, :2]]


class Soldier:
    """His own axes, in his own radii: at(s, f, z), s to the picture's right of him, f before him, z up from the middle of his ball."""

    def __init__(m, bone, e, n, size, yaw):
        a = math.radians(yaw); m.bone, m.r = bone, R0 * size; m.f = N * math.cos(a) - E * math.sin(a); m.s = E * math.cos(a) + N * math.sin(a); m.c = (E * e + N * n) * R0 - MID + Z * 1.2 * m.r

    def at(m, s, f, z):
        return m.c + (m.s * s + m.f * f + Z * z) * m.r

    def on(m, u, v, l=0.0):
        """The place on his ball u degrees round from his face to the picture's right and v degrees up, l metres off it."""
        u, v, l = np.broadcast_arrays(np.radians(np.ravel(u).astype(float)), np.radians(np.ravel(v).astype(float)), np.asarray(l, float)); d = np.cos(v)[:, None] * (np.cos(u)[:, None] * m.f + np.sin(u)[:, None] * m.s) + np.sin(v)[:, None] * Z
        return m.c + (d * m.r) * (1, 1, 0.97) + d * l[:, None]


def shield(b, m, t, side):
    """A round plate with a notch in its edge, a white target and a red cone."""
    o = unit(*(m.s * side * 0.94 + m.f * 0.34 - Z * 0.04)); x = unit(*np.cross(Z, o)); y = np.cross(o, x); j = 1 if x @ m.f > 0 else -1; fine = 0.13 if side and m.bone == "body" else 0.24; C = m.at(side * 0.90, 0.24, -0.10); k = m.r
    def dish(u, v, l):
        u, v, l = np.broadcast_arrays(np.ravel(u).astype(float), np.ravel(v).astype(float), np.asarray(l, float)); return C + (x * u[:, None] + y * v[:, None]) * k + o * ((0.15 - 0.30 * (u * u + v * v)) * k + l)[:, None]
    ring = lambda r, n=34: [(r * 0.94 * math.cos(a), r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    O_ = [(0.72 * 0.94 * math.cos(a), 0.72 * math.sin(a)) for a in np.linspace(math.radians(148), math.radians(148 - 346), 40)] + [(-0.45, 0.31)]; O_ = O_ if j < 0 else [(-u, v) for u, v in O_[::-1]]
    b.add(t + "plate", outward(cutout(dish, O_, 0.05 * k, 0.05 * k, fine)), YELLOW, m.bone, fuse=False, surface="shell"); b.add(t + "target", outward(cutout(dish, ring(0.50), 0.075 * k, 0.02 * k, fine)), WHITE, m.bone, fuse=False, surface="shell")
    b.add(t + "boss", outward(tube([dish(0, 0, v * k)[0] for v in (0.0, 0.10, 0.25, 0.41)], np.array([0.27, 0.27, 0.155, 0.012]) * k, seg=20, per=4)), RED, m.bone, fuse=False, surface="shell")


def eye(b, m, t, u):
    """A soldier's eye that never shuts: a cyan ring round a white oval."""
    for i, (a, h, c, l) in enumerate(((9.5, 16.0, CYAN, 0.050), (6.2, 12.0, "#FFFFFF", 0.072))):
        b.add(f"{t}{i}", outward(cutout(m.on, [(u + a * math.cos(q) + 1.5 * math.sin(q), 1 + h * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 20, endpoint=False)], l * m.r, 0.01 * m.r, 9.0)), c, m.bone, fuse=False, surface="skin")


def soldier(b, m, brass, step):
    t = m.bone; k = m.r; P = lambda L: [m.at(*p[:3]) for p in L]; W = lambda L: np.array([p[3] for p in L]) * k
    T = lambda n, L, c, f=1.0, ax=None, seg=16: b.add(t + n, flat(outward(tube(P(L), W(L), seg=seg, per=6)), m, f, ax), c, t, fuse=False, surface="shell")
    V_, F = ball(m.c, np.array((1, 1, 0.97)) * k, m.s, Z, sub=4); g = (V_ - m.c)[:, 2:] / k; w = np.clip((-0.25 - g) / 0.6, 0, 1) * 0.7; hi = np.clip((g - 0.45) / 0.5, 0, 1) * 0.45; C = srgb(YELLOW) * (1 - w - hi) + srgb(YELLOWDK) * w + srgb(YELLOWLT) * hi; b.add(t + "ball", (V_, F), *((YELLOW, t) if brass else (None, t)), **({} if brass else {"tint": C, "fuse": False}), surface="shell")
    b.add(t + "face", outward(cutout(m.on, round_(FACE) + [(-u, v) for u, v in round_(FACE)[-2:0:-1]], 0.022 * k, 0.01 * k, 6.0 if brass else 11.0)), BLACK, t, fuse=False, surface="skin")
    for s in (1, -1):
        shield(b, m, t + "RL"[s < 0], s)
        d = step * s; T("leg" + "RL"[s < 0], [(s * 0.40, 0.12 + 0.05 * d, -0.70, 0.24), (s * 0.43, 0.22 + 0.16 * d, -0.88, 0.265), (s * 0.44, 0.36 + 0.26 * d, -0.93, 0.25)], BLACK)
        b.add(t + "toe" + "RL"[s < 0], outward(ball(m.at(s * 0.445, 0.45 + 0.26 * d, -0.925), np.array((0.215, 0.185, 0.215)) * k, m.s, Z, sub=3)), WHITE, t, fuse=False, surface="shell")
        if not brass:
            eye(b, m, t + "eye" + "RL"[s < 0], s * 19)
    if brass:
        T("horn", [(0, 0.34, 0.62, 0.52), (0, 0.38, 0.98, 0.48), (0, 0.54, 1.36, 0.35), (0, 0.72, 1.74, 0.18), (0, 0.84, 2.06, 0.02)], RED, 0.6, m.s, 22); T("spike", [(0, 0.93, -0.02, 0.012), (0, 1.02, 0.18, 0.13), (0, 1.00, 0.44, 0.24), (0, 0.98, 0.72, 0.17), (0, 0.985, 1.04, 0.012)], YELLOW, 0.62, m.f, 18)
        b.add(t + "lobe", outward(ball(m.at(0, -0.10, 0.88), np.array((0.27, 0.56, 0.58)) * k, m.s, Z, sub=3)), RED, t, fuse=False, surface="shell"); b.add(t + "lobeb", outward(ball(m.at(0, -0.52, 0.66), np.array((0.22, 0.42, 0.44)) * k, m.s, Z, sub=3)), REDDK, t, fuse=False, surface="shell")
    else:
        T("horn", [(0, 0.42, 0.70, 0.28), (0, 0.47, 0.96, 0.27), (0, 0.50, 1.22, 0.16), (0, 0.52, 1.50, 0.015)], RED, 0.86, m.s, 18); b.add(t + "lobe", outward(ball(m.at(0, -0.04, 0.90), np.array((0.22, 0.36, 0.40)) * k, m.s, Z, sub=3)), RED, t, fuse=False, surface="shell")
        b.add(t + "lobeb", outward(ball(m.at(0, -0.44, 0.72), np.array((0.18, 0.32, 0.34)) * k, m.s, Z, sub=2)), REDDK, t, fuse=False, surface="shell")


def flat(M, m, f, ax):
    """The same piece pressed toward its own middle plane across ax."""
    if ax is None:
        return M
    W, F = M; W = np.array(W, float); return W - np.outer((W - W.mean(0)) @ ax, ax) * (1 - f), F


def falinks(src, out):
    k = Kit(src, coat="shell"); b = lx.Beast(k); S = [Soldier(*p) for p in FILE]
    for i, m in enumerate(S):
        soldier(b, m, i == 0, (1, -1)[i % 2])
    m = S[0]; L = [p for p in k.parts if p["name"] in ("bodyball", "bodyface")]; W, F = [], []
    for p in L:
        F += [[i + len(W) for i in f] for f in p["F"]]; W += [tuple(v) for v in p["V"]]
    face = BVHTree.FromPolygons(W, F); z = lambda P: (P - m.c)[:, 2] / m.r; b.paint(lambda P: np.clip((-0.25 - z(P)) / 0.6, 0, 1) * 0.7, YELLOWDK, on=["bodyball"]); b.paint(lambda P: np.clip((z(P) - 0.45) / 0.5, 0, 1) * 0.45, YELLOWLT, on=["bodyball"])
    b.build(voxel=0.0065, smooth=1)
    P = [(m.on(u, 1, 0.022 * m.r)[0], unit(*(m.on(u, 1, 1.0)[0] - m.on(u, 1, 0.0)[0]))) for u in (20, -20)]
    hy.gaze(b, face, P, (0.165 * m.r, 0.275 * m.r), so.oval(1, 1, n=16), [(None, CYAN, None), (so.oval(0.66, 0.76), "#FDFDFB", None)], INK, brow=(0.2, 0.3), rim=1.05, line=0.24, fine=0.0085, base=0.0012, shut="#7FD4F2", head="body")
    k.export(out)


if __name__ == "__main__":
    falinks(*args())
