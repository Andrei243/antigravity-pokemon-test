# Noctowl sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/noctowl.py -- <the export's Noctowl.glb> <out.glb>
# Held to the games' own 3D picture in its pixels (grotle.py's Photo): a great round head set on an egg of a body, and over
# the face one pale board of a brow, bent in a V down to the beak and standing up at each side in a broad horn of three
# points, with a spike in its middle; under it two huge ringed eyes, black, white and red, each in a pale disc, half hidden by
# the scowl; two rows of dark triangles on a rosy breast, dark wings folded on the flanks with one long feather drawn on
# them, a dark fan of a tail swept to +X, and broad cream feet with rosy claws.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, outward, sibling, args

sv = sibling("staravia"); pr, g, Bird, ramp, so = sv.pr, sv.g, sv.Bird, sv.ramp, sv.so
cutout = sibling("totemsight").cutout
BROWN, BROWNDK, ROSE = "#A9755A", "#875842", "#BE8468"
DARK, DARKDK, DARKLT, INK = "#4E2E22", "#341D15", "#63402F", "#2A1F20"
CREAM, CREAMDK, CREAMLT = "#E6C892", "#BE9F6C", "#F2DBA8"
PINK, PINKDK = "#EBBBAA", "#C98F80"

Q, GROUND = 0.00215, 470
MH = g.Photo(6, 3, Q, 222, GROUND)                                   # the head looks almost straight out of the picture
H, HR = np.array([0, -0.02, 0.663]), np.array([0.2, 0.187, 0.168])
BODY = [(0.09, 0.02, 0.05, 0.05), (0.112, 0.02, 0.125, 0.125), (0.17, 0.018, 0.163, 0.163), (0.26, 0.012, 0.184, 0.184), (0.36, 0.004, 0.186, 0.182), (0.45, -0.004, 0.172, 0.167), (0.53, -0.012, 0.15, 0.145), (0.6, -0.016, 0.1, 0.1), (0.63, -0.016, 0.03, 0.03)]
WINGA = [(-0.17, 0.36), (-0.165, 0.44), (-0.125, 0.505), (-0.05, 0.53), (0.03, 0.495), (0.1, 0.41), (0.155, 0.3), (0.175, 0.19), (0.165, 0.115)]
WINGB = [(-0.17, 0.36), (-0.155, 0.28), (-0.1, 0.19), (-0.02, 0.115), (0.05, 0.078), (0.11, 0.07), (0.165, 0.115)]
QUILL = [(0.0, 0.345), (0.07, 0.385), (0.14, 0.31), (0.165, 0.2), (0.15, 0.12), (0.08, 0.082)]


def side(u, v, l):
    u, v = np.asarray(u, float), np.asarray(v, float)
    return np.stack([0.178 - 1.0 * np.maximum(u - 0.02, 0) ** 1.8 - 1.0 * np.maximum(-u - 0.02, 0) ** 1.7 - 0.9 * np.maximum(v - 0.36, 0) ** 1.8 - 0.55 * np.maximum(0.3 - v, 0) ** 1.8 + np.asarray(l), u, v], -1)


def add_body(b):
    b.add("body", pr.barrel(BODY), BROWN, "body")
    b.add("head", ell(H, HR), BROWN, "head")
    b.add("thigh", ell((0.068, -0.01, 0.13), (0.055, 0.06, 0.045)), BROWNDK, "leg{s}", mirror=True)
    b.paint(lambda P: 0.75 * smoothstep(0.03, -0.12, P[:, 1]) * smoothstep(0.2, 0.42, P[:, 2]) * (P[:, 2] < 0.52), ROSE)
    b.paint(lambda P: 0.55 * smoothstep(0.24, 0.12, P[:, 2]), BROWNDK)
    b.paint(lambda P: 0.55 * inside(np.abs(P[:, 2] - 0.505 + 0.1 * P[:, 1]) - 0.008, 0.012), BROWNDK)
    b.paint(lambda P: 0.6 * smoothstep(0.0, 0.14, P[:, 1]), BROWNDK, on=["body", "head"])
    # two rows of dark points on the breast, one in the middle and one each side
    for z, h, T in ((0.388, 0.118, (0, 35, 70)), (0.236, 0.088, (0, 36, 70))):
        for a in T:
            w = 14 if a < 60 else 9; O = [((a - w) * 0.0031, z), ((a + w) * 0.0031, z + 0.004), ((a + (2 if a else 0)) * 0.0031, z - h)]
            b.paint(lambda P, O=O: inside(g.signed(np.stack([np.degrees(np.arctan2(np.abs(P[:, 0]), 0.01 - P[:, 1])) * 0.0031 * (np.sign(P[:, 0]) if O[0][0] < 0 else 1), P[:, 2]], 1), O), 0.004) * (P[:, 1] < 0.02), INK)
    # the pale disc round each eye
    def disc(P):
        x, z = np.abs(P[:, 0]), P[:, 2]; return inside(np.hypot((x - 0.079) / 0.08, (z - 0.642) / 0.08) - 1, 0.05) * (P[:, 1] < -0.06)
    b.paint(disc, CREAMDK); b.paint(lambda P: disc(P) * smoothstep(0.57, 0.6, P[:, 2]) * 0.8, CREAM)


def add_brow(b):
    """The brow: one bent board clear of the skull, its two horns leaning back and out."""
    R = [(221, 184), (240, 178), (268, 169), (333, 150), (339, 118), (345, 88), (347, 54), (334, 66), (323, 28), (304, 58), (294, 39), (286, 78), (281, 108), (277, 131), (237, 146), (232, 124), (227, 104)]
    O = [((X - 221) * Q, (GROUND - Y) * Q + 0.01) for X, Y in R]; O[-1] = (0.0, O[-1][1])
    def at(u, v, l):
        u, v = np.asarray(u, float), np.asarray(v, float); y = -0.236 + 1.75 * u ** 2 + 0.3 * np.maximum(v - 0.73, 0) + 0.12 * np.maximum(0.66 - v, 0); n = np.stack([3.0 * u, -np.ones_like(u), 0.25 * np.ones_like(u)], -1); n /= np.linalg.norm(n, axis=1, keepdims=True)
        return np.stack([u, y, v], -1) + n * np.broadcast_to(np.asarray(l, float), u.shape)[:, None]
    V, F = cutout(at, O + [(-x, z) for x, z in O[-2:0:-1]], 0.016, 0.034, 0.05)
    b.add("brow", (V, F), None, "head", tint=ramp(V[:, 2] - 0.35 * np.abs(V[:, 0]), [(0.52, CREAMDK), (0.6, CREAM), (0.7, CREAMLT), (0.85, CREAM)]), fuse=False, surface="shell")
    b.add("beak", outward(tube([(0, -0.19, 0.628), (0, -0.222, 0.606), (0, -0.232, 0.57), (0, -0.219, 0.538)], [0.026, 0.0305, 0.025, 0.006], seg=18)), PINK, "head", fuse=False, surface="shell")
    b.add("lowbeak", outward(tube([(0, -0.18, 0.575), (0, -0.206, 0.553), (0, -0.212, 0.535)], [0.024, 0.021, 0.009], seg=14)), PINKDK, "head", fuse=False, surface="shell")


def noctowl(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); add_brow(b)
    sv.wing_pad(b, side, WINGA, WINGB, [(0, DARKDK), (0.5, DARK), (1, DARKLT)], [(QUILL, [(0, INK), (1, INK)]), ([(0.075 + (u - 0.075) * 0.86, 0.24 + (v - 0.24) * 0.93) for u, v in QUILL], [(0.08, DARKDK), (0.36, DARK)])], h=0.05)
    sv.feet(b, (0.082, -0.045), (0.07, -0.005, 0.13), 0.0235, 0.118, 8, spreads=(-40, 0, 42), colour=CREAM, dark=CREAMDK, claw=PINK)
    st = [(0, DARKDK), (0.5, DARK), (1, DARKDK)]
    sv.add_tail(b, (0.02, 0.1, 0.19), (0.45, 0.8, -0.3), [(0.35, 0.29, 0.05, st, 0.0), (0.05, 0.31, 0.054, st, 0.01), (-0.28, 0.3, 0.052, st, 0.02)])
    b.build(voxel=0.0078, smooth=4, band=0.005, wband=0.03)
    sv.ease_wings(k, 0.45)
    P, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F); p, n = MH.hit(tree, 259, 178)
    cut = lambda O: so.clip(O, 0.56, 0.3); c = (0.0, 0.2)
    sv.lay_eyes(b, tree, p, unit(*(n + (0, -0.25, 0))), (0.066, 0.062), cut(so.oval(1, 1, c, n=48)), [(None, "#17110F", None), (cut(so.oval(0.74, 0.76, c, n=36)), "#EEF0F2", None), (cut(so.oval(0.47, 0.5, c, n=30)), "#DE2A36", None), (cut(so.oval(0.2, 0.23, c, n=18)), "#17110F", None), (so.oval(0.09, 0.1, (-0.16, 0.24), n=10), "#FFFFFF", None)],
                "#17110F", brow=(0.12, 0.45), line=0.24, fine=0.028, rim=1.01, base=0.006)
    k.export(out)


if __name__ == "__main__":
    noctowl(*args())
