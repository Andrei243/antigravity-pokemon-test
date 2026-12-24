# Cacturne sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cacturne.py -- <the export's Cacturne.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (hypno.py's View): a scarecrow in the
# moonlight. One soft pale body like a gingerbread man, arms hung out from narrow shoulders and heavy at their ends, legs
# like bolsters; dark thorns set along the arms and down both flanks, four dark diamonds down the front; a round head all but
# lost under a great four-cornered hat drawn up to a star, one corner pulled down over half the face, so that one gold
# eye looks out of its black socket over a row of black stitches.
# His female (cacturnef.py) has one great diamond where he has two: cacturne(src, out, diamonds).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, args, sibling

hy = sibling("hypno"); lx, so, ball, limb, blob, cutout, Z = hy.lx, hy.so, hy.ball, hy.limb, hy.blob, hy.cutout, hy.Z
cloth = sibling("gardevoir").cloth
GREEN, GREENDK, GREENLT, HAT, HATDK, HATLT, GOLD, INK = "#B4D674", "#8DB653", "#CBE690", "#457F2B", "#2E5C1C", "#5A9A3A", "#EDBF26", "#12140E"
q = 0.0018
V = hy.View(q, 242, 494)
HC = V(252, 180, 0.0)


def add_body(b):
    b.add("trunk", hy.turned(V, [(206, 0), (210, 18), (226, 21), (244, 26), (270, 36), (300, 47), (335, 58), (365, 62), (388, 52), (398, 26), (402, 0)], lambda y: 250 - 10 * smoothstep(230, 340, y), deep=0.72), GREEN, "body")
    limb(b, V, "legR", "legR", [(268, 350, 0.0, 44), (286, 392, 0.02, 47), (297, 432, 0.03, 49), (300, 456, 0.03, 48)], GREEN, seg=26); limb(b, V, "legL", "legL", [(212, 350, -0.01, 42), (194, 392, -0.03, 43), (186, 430, -0.04, 44), (184, 447, -0.04, 43)], GREEN, seg=26)
    limb(b, V, "armR", "armR", [(262, 262, 0.0, 18), (305, 264, 0.01, 19.5), (345, 268, 0.02, 23), (385, 284, 0.03, 29), (420, 299, 0.035, 34), (430, 303, 0.035, 33)], GREEN); limb(b, V, "armL", "armL", [(232, 262, 0.0, 18), (190, 262, -0.01, 18.5), (155, 266, -0.01, 22), (118, 284, 0.0, 27), (88, 302, 0.01, 33), (82, 305, 0.01, 32)], GREEN)
    b.paint(lambda P: 0.7 * smoothstep(V(0, 440)[2], V(0, 498)[2], P[:, 2]), GREENDK, on=["leg"]); b.paint(lambda P: 0.7 * smoothstep(0.35, -0.9, ((P[:, 2] - np.interp(np.abs(V.pic(P)[0] - 250), [0, 60, 100, 140, 180], [V(0, y)[2] for y in (262, 264, 270, 288, 304)])) / (30 * q))), GREENDK, on=["arm"])
    b.paint(lambda P: 0.7 * np.exp(-(((np.stack(V.pic(P), 1) - (238, 310)) / (26, 46)) ** 2).sum(1)) * (P @ V.N > 0), GREENLT, on=["trunk"])


def on_skin(tree, o, d, far=0.4):
    h = tree.ray_cast(Vector(o + d * far), Vector(-d)); return (np.array(h[0]), np.array(h[1])) if h[0] is not None else (None, None)


def thorn(b, name, bone, p, n, up, w, h, tall):
    """A pyramid with four points and hollow sides, a tone a face."""
    n = unit(*n); u = np.array(up, float); u = unit(*(u - n * (n @ u))); x = np.cross(u, n); p = p - n * 0.006
    R = [p + (x * math.cos(a) * w * r + u * math.sin(a) * h * r) for a, r in ((math.pi / 4 * i, 1.0 if i % 2 == 0 else 0.52) for i in range(8))]; T = p + n * tall; B = p - n * 0.01; W, F, C = [], [], []; L = unit(-0.3, -0.5, 0.8)
    for i in range(8):
        for tri_, col in (((R[i], R[(i + 1) % 8], T), None), ((R[(i + 1) % 8], R[i], B), 1)):
            m = unit(*np.cross(tri_[1] - tri_[0], tri_[2] - tri_[0])); t = np.clip(0.45 + 0.6 * (m @ L), 0, 1); F.append([len(W), len(W) + 1, len(W) + 2]); W += list(tri_); C += [srgb(HATDK) * (1 - t) + srgb(HATLT) * t] * 3
    b.add(name, outward((np.array(W), F)), None, bone, tint=np.array(C), fuse=False, surface="shell")


def add_thorns(b, tree):
    """Along the tops of the arms, down the outer sides from the armpit to the foot, a pair at the throat, and as many behind."""
    up = lambda s: unit(*(Z * 0.8 + V.N * 0.5 + V.E * 0.12 * s))
    for t, s, L in (("R", 1, [(298, 247, 10), (335, 246, 11.5), (379, 256, 14), (418, 268, 17)]), ("L", -1, [(187, 247, 10), (153, 246, 11.5), (116, 260, 14), (80, 276, 17)])):
        for i, (X, Y, w) in enumerate(L):
            d = up(s); p, n = on_skin(tree, V(X, Y + 14, 0.01), d)
            if p is not None:
                thorn(b, f"top{t}{i}", "under", p, d, V.E, w * q * 1.4, w * q * 1.25, w * q * 1.05)
    for t, s, L in (("R", 1, [(292, 316, 9), (300, 350, 12), (316, 390, 14.5), (326, 438, 18)]), ("L", -1, [(200, 316, 9), (178, 348, 12), (164, 388, 14), (158, 434, 17)])):
        for i, (X, Y, w) in enumerate(L):
            d = unit(*(V.E * s * 0.93 + V.N * (0.3 if s > 0 else 0.12))); p, n = on_skin(tree, V(X - s * 24, Y, -0.01), d, 0.085)
            if p is not None:
                thorn(b, f"side{t}{i}", "under", p, d, Z, w * q * 1.1, w * q * 1.45, w * q * 0.95)
    for t, s in (("R", 1), ("L", -1)):
        d = unit(*(V.E * s * 0.9 + V.N * 0.42)); p, n = on_skin(tree, V(247, 232, 0.0), d); thorn(b, "neck" + t, "under", p, d, Z, 8.5 * q, 10 * q, 7 * q)


HIS = [(238, 236, 9.5, 10.5), (233, 272, 13, 12.5), (226, 312, 16.5, 18), (223, 364, 17.5, 19.5)]
HERS = [(238, 236, 8, 9.5), (234, 294, 29, 33), (224, 364, 16.5, 19)]


def add_diamonds(b, tree, D):
    for i, (X, Y, w, h) in enumerate(D):
        d = unit(*(V.N * 0.97 - V.E * 0.22)); f = so.Face(tree, V(X, Y, 0.1), d); O = [(0, h), (w, 0), (0, -h), (-w, 0)]
        b.add(f"diamond{i}", cutout(f.at, [(u * q, v * q) for u, v in O], 0.004, 0.008, 0.012), HAT, "under", fuse=False, surface="skin")          # it bends with the skin it lies on


LOOK = 27.0                                        # how far the face is turned from the camera toward the picture's left


def on_face(a, z):
    """The place and the way of the head's skin a degrees round from the face's middle toward +X, z from the head's middle."""
    a = math.radians(a - LOOK); d = V.N * math.cos(a) + V.E * math.sin(a); r = math.sqrt(max(0.02, 1 - (z / (40 * q)) ** 2)); return HC + d * 51 * q * r + Z * z, unit(*(d * r / 51 + Z * z / (40 * q) / 40))


def add_head(b):
    b.add("head", ell(HC, (51 * q, 51 * q, 40 * q)), GREEN, "head"); b.paint(lambda P: 0.6 * smoothstep(HC[2] - 0.02, HC[2] - 0.07, P[:, 2]), GREENDK, on=["head"])


def add_mouth(b, tree):
    for i, (a, Y, r) in enumerate(((-54, 206, 2.6), (-36, 208, 3.3), (-19, 209, 3.9), (-2, 208, 4.5), (16, 206, 5.0), (38, 203, 6.2))):
        z = (180 - Y) * q; p, n = on_face(a, z); f = so.Face(tree, p, n); b.add(f"stitch{i}", cutout(f.at, so.oval(r * q * 1.12, r * q * (0.8 if i < 5 else 0.9)), 0.004, 0.008, 0.008), INK, "head", fuse=False, surface="skin")


def add_hat(b):
    A = V(248, 86, 0.0); K = [(V(352, 167, -0.01), V.E), (V(186, 199, 0.165), unit(*(V.N * 0.9 - V.E * 0.45))), (V(138, 168, -0.03), -V.E), (V(300, 168, -0.19), unit(*(V.E * 0.4 - V.N * 0.9)))]       # its four corners, right, front, left, behind
    n = 27; rim = []
    for i in range(4):
        (p, d), (r, e) = K[i], K[(i + 1) % 4]; s = unit(*(r - p)); mid = (p + r) / 2; sag = (mid - A * (1, 1, 0) - Z * mid[2]) * (0.34 if i in (0, 3) else 0.12) + Z * (0.054 if i == 0 else 0.014)          # the near side arches up, clear of the eye
        for j in range(n):
            t = j / n; w = p + (r - p) * t + sag * 4 * t * (1 - t)
            # a star's point at each corner: a tip, a notch, a second tip
            near = min(t, 1 - t); c, o = (p, d) if t < 0.5 else (r, e); notch = 0.02 * math.exp(-((near - 0.075) / 0.022) ** 2) - 0.012 * math.exp(-((near - 0.125) / 0.02) ** 2); rim.append(np.concatenate([w, -o * notch * 1.5]))
    rim = np.array(rim + [rim[0]]); torn = rim[:, 3:]; rim = rim[:, :3]; m = len(rim); U = np.linspace(0, 1, m)
    def at(u, v):
        R = np.stack([np.interp(u, U, rim[:, i]) for i in range(3)], -1); c = A + (R - A) * 0.0; h = 0.055 + 0.945 * v ** 1.0; z = 1 - (1 - v) ** 2.1; P = A + (R - A) * h[..., None]; P[..., 2] = A[2] + (R[..., 2] - A[2]) * z; return P + np.stack([np.interp(u, U, torn[:, i]) for i in range(3)], -1) * (smoothstep(0.86, 1.0, v))[..., None]
    def tone(u, v):
        t = u * 4; side = np.floor(np.clip(t, 0, 3.999)); f = t - side; base = np.array([0.5, 0.18, 0.62, 0.35])[side.astype(int)]; k = np.clip(base + 0.25 * (1 - v) + 0.12 * np.cos(f * math.pi), 0, 1)[:, None]; return srgb(HATDK) * (1 - k) + srgb(HATLT) * k
    cloth(b, "hat", at, m, 18, 0.0125, tone, lambda u, v: np.tile(srgb(HATDK) * 0.8, (len(u), 1)), "head", centre=(A[0], A[1]), surface="leaf")
    b.add("star", lx.star(V(248, 79, 0.0), V.N, Z, 23.5 * q, 9.5 * q, 0.016, points=5, turn=math.pi / 2, puff=0.4), HAT, "head", fuse=False, surface="leaf")


SOCKET = [(-1.25, -0.42), (-0.7, 0.35), (0.0, 0.85), (0.7, 0.85), (1.0, 0.2), (0.8, -0.55), (0.2, -0.95), (-0.5, -0.85)]


def cacturne(src, out, diamonds=HIS):
    k = Kit(src, coat="skin"); b = lx.Beast(k)
    add_head(b); face = b.skin(0.0074); add_mouth(b, face); add_body(b); tree = b.skin(0.0074); add_thorns(b, tree); add_diamonds(b, tree, diamonds); add_hat(b)
    b.build(voxel=0.0074, smooth=5, band=0.006, wband=0.055)
    E = [on_face(36, -0.001), on_face(-44, 0.006)]
    hy.gaze(b, face, E, (0.0275, 0.0245), SOCKET, [(None, INK, None), (so.oval(0.42, 0.5, (-0.02, 0.06)), GOLD, None), (so.oval(0.17, 0.22, (-0.05, 0.08)), INK, None), (so.oval(0.07, 0.09, (-0.12, 0.2)), "#FFFFFF", None)], INK, brow=(0.3, 0.35), rim=1.03, line=0.3, fine=0.012, base=0.004)
    k.export(out)


if __name__ == "__main__":
    cacturne(*args())
