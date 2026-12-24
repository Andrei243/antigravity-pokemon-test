# Hitmonlee sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/hitmonlee.py -- <the export's Hitmonlee.glb> <out.glb>
# From its 3D picture, read in a mirror so that it looks the game's way, and laid out in its pixels on the plane the front camera
# sees (hypno.py's View): the kick itself. One smooth pod that is head and trunk in one, no neck and no mouth, two hard black
# eyes low on its brow; it stands on one leg and the other is flung out level, sole to the foe, both legs springs of cream
# rings on great feet with three claws and a gold pad on the heel; the arms sprung too, one crooked across the breast with
# its fingers hooked, the other out behind for balance.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, lathe, outward, args, sibling

hy = sibling("hypno"); lx, so, ball, limb, blob, Z = hy.lx, hy.so, hy.ball, hy.limb, hy.blob, hy.Z
SKIN, SKINDK, SKINLT, RING, RINGDK, CLAW, PAD, INK = "#A8745C", "#875942", "#BE8A70", "#D8CC84", "#B3A55C", "#D9DEE2", "#EFC02A", "#17120F"
V = hy.View(0.00225, 172, 489, flip=True)


def spring(b, name, L, n, bone):
    """n drums along (X, Y, depth, half width in pixels), each swelling to its lower rim over the next one's shoulder."""
    P = spline(V.line(L), n=161); c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); c /= c[-1]; R = np.interp(c, np.linspace(0, 1, len(L)), [p[3] * V.q for p in L])
    at = lambda t: np.array([np.interp(t, c, P[:, i]) for i in range(3)])
    for i in range(n):
        p, q = at(i / n), at((i + 1) / n); d = q - p; h = np.linalg.norm(d); r = float(np.interp((i + 0.5) / n, c, R))
        PRO = [(0, -0.12 * h), (r * 0.72, -0.12 * h), (r * 0.86, 0.02 * h), (r * 0.95, 0.35 * h), (r * 1.02, 0.78 * h), (r * 1.0, 0.95 * h), (r * 0.86, 1.02 * h), (0, 1.02 * h)]
        W, F = outward(lathe(p, d, PRO, seg=30)); t = ((W - p) @ d) / (h * h); s = (0.75 * smoothstep(0.3, -0.05, t) + 0.5 * smoothstep(0.93, 1.02, t))[:, None]
        b.add(f"{name}{i}", (W, F), None, bone, tint=srgb(RING) * (1 - s) + srgb(RINGDK) * s, fuse=False, surface="shell")


def claw(b, name, L, r, bone):
    b.add(name, outward(tube(V.line(L), np.array(r) * V.q, seg=14, per=5)), CLAW, bone, fuse=False, surface="shell")


def digit(b, name, L, r, bone):
    b.add(name, tube(V.line(L), np.array(r) * V.q, seg=14, per=5), SKIN, bone)


ROWS = [(118, 0), (121, 18), (128, 34), (142, 50), (160, 62), (182, 70), (205, 72), (230, 69), (255, 61), (280, 50), (305, 38), (328, 28), (345, 22), (354, 19), (358, 0)]


def add_pod(b):
    """The head and trunk, one turned shape from its profile."""
    b.add("pod", hy.turned(V, ROWS, lambda y: 170 + 4 * smoothstep(230, 320, y)), SKIN, "body")
    b.paint(lambda P: 0.75 * smoothstep(0.55, 0.34, P[:, 2]), SKINDK, on=["pod"])
    b.paint(lambda P: 0.75 * np.exp(-(((np.stack(V.pic(P), 1) - (176, 158)) / (42, 30)) ** 2).sum(1)) * (P @ V.N > 0), SKINLT, on=["pod"])


def add_legs(b):
    # the one it stands on: springs that bow back over a broad foot
    spring(b, "stand", [(169, 350, 0.0, 21), (167, 385, 0.0, 21.5), (170, 418, 0.01, 21), (187, 452, 0.02, 20)], 8, "legR")
    limb(b, V, "ankle", "legR", [(186, 448, 0.02, 16), (192, 464, 0.03, 19), (190, 478, 0.05, 20)], SKIN); blob(b, V, "standfoot", "legR", 188, 480, 0.075, (30, 14, 0.085), SKIN)
    for i, (x, X) in enumerate(((168, 158), (184, 179), (203, 201))):
        blob(b, V, f"standtoe{i}", "legR", x, 484, 0.125, (11, 11, 0.04), SKIN); claw(b, f"standclaw{i}", [(x - 1, 484, 0.145), ((x + X) / 2 - 1, 487, 0.178), (X - 2, 501, 0.212)], [9.5, 9, 0.8], "legR")
    blob(b, V, "standpad", "legR", 215, 474, 0.035, (5, 11, 0.026), PAD, tilt=20, fuse=False, surface="skin")
    # the kick
    limb(b, V, "hip", "legL", [(215, 258, 0.0, 34), (242, 267, 0.0, 26), (268, 262, 0.005, 17.5)], SKIN)
    spring(b, "kick", [(264, 263, 0.005, 17), (302, 250, 0.02, 18), (341, 232, 0.04, 19), (380, 211, 0.06, 20)], 9, "legL")
    at = lambda X, Y: (X - 31, Y - 22)                       # flung a little higher and nearer than drawn, or it leaves the board
    limb(b, V, "kickfoot", "legL", [(*at(X, Y), d, r) for X, Y, d, r in ((406, 236, 0.06, 17), (419, 231, 0.062, 22), (432, 206, 0.065, 26), (441, 186, 0.066, 24))], SKIN)
    for i, (p, q) in enumerate((((430, 176), (447, 146)), ((446, 184), (464, 156)), ((459, 197), (477, 172)))):
        p, q = at(*p), at(*q)
        blob(b, V, f"kicktoe{i}", "legL", *p, 0.07, (11, 11, 0.045), SKIN); m = ((p[0] + q[0]) / 2 + 3, (p[1] + q[1]) / 2); claw(b, f"kickclaw{i}", [(*p, 0.072), (*m, 0.078), (*q, 0.075)], [10, 9, 0.8], "legL")
    blob(b, V, "kickpad", "legL", *at(431, 249), 0.075, (12, 6.5, 0.04), PAD, tilt=-6, fuse=False, surface="skin")


def add_arms(b):
    # the near one: the elbow flung back, the forearm across the breast, its fingers hooked
    limb(b, V, "armR", "armR", [(166, 208, 0.085, 21), (136, 206, 0.125, 19), (103, 221, 0.15, 13), (74, 236, 0.175, 17), (80, 237, 0.205, 13)], SKIN)
    spring(b, "wristR", [(77, 237, 0.205, 11.5), (110, 237, 0.245, 11.5)], 5, "armR")
    blob(b, V, "palmR", "armR", 124, 235, 0.262, (18, 15, 0.034), SKIN)
    digit(b, "fingerR0", [(126, 226, 0.268), (148, 212, 0.285), (164, 212, 0.29), (174, 224, 0.292), (182, 238, 0.29)], [9, 7.5, 7, 6.5, 5.5], "armR")
    digit(b, "fingerR1", [(132, 236, 0.28), (150, 232, 0.302), (163, 240, 0.308), (176, 257, 0.3)], [8.5, 7.5, 7, 6], "armR")
    digit(b, "fingerR2", [(126, 243, 0.275), (142, 240, 0.298), (152, 250, 0.302), (144, 259, 0.298)], [8.5, 7.5, 7, 6], "armR")
    # the far one, thrown out behind
    limb(b, V, "armL", "armL", [(222, 196, -0.06, 20), (248, 200, -0.085, 15), (266, 218, -0.09, 12), (279, 226, -0.09, 12)], SKIN)
    spring(b, "wristL", [(278, 226, -0.09, 9.5), (324, 250, -0.08, 9.5)], 5, "armL")
    blob(b, V, "palmL", "armL", 333, 256, -0.078, (13, 11, 0.026), SKIN)
    for i, L in enumerate(([(326, 259), (325, 270), (322, 281)], [(334, 262), (341, 276), (339, 291)], [(342, 256), (357, 262), (367, 275)])):
        digit(b, f"fingerL{i}", [(*p, -0.075) for p in L], [6.5, 5.5, 4.5], "armL")


ALMOND = [(-1.15, -0.42), (-0.7, 0.5), (0.0, 0.86), (0.95, 1.08), (1.0, 0.3), (0.72, -0.55), (0.1, -0.95), (-0.55, -0.85)]


def places(tree):
    """Two places on the pod's skin at Y 203, the near eye 20 degrees off the camera and the far one round the side."""
    from mathutils import Vector
    R = []
    for a in (20.0, 82.0):
        d = V.N * math.cos(math.radians(a)) - V.E * math.sin(math.radians(a)); o = V(170, 203, 0.0) * (1, 1, 0) + Z * V(170, 203, 0.12)[2]; h = tree.ray_cast(Vector(o + d * 0.5), Vector(-d)); R.append((np.array(h[0]), unit(*(d + Z * 0.05))))
    return R


def hitmonlee(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k)
    add_pod(b); tree = b.skin(0.0085); E = places(tree); add_legs(b); add_arms(b)
    b.build(voxel=0.0085, smooth=4, band=0.006, wband=0.045)
    hy.gaze(b, tree, E, (0.047, 0.031), ALMOND, [(None, INK, None), (so.oval(0.23, 0.66, (-0.38, -0.05)), "#F2F4F4", None), (so.oval(0.1, 0.24, (-0.4, 0.2)), INK, None)], INK, brow=(0.2, 0.32), rim=1.04, line=0.34, fine=0.014, head="body")
    k.export(out)


if __name__ == "__main__":
    hitmonlee(*args())
