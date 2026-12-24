# Sceptile sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/sceptile.py -- <the export's Sceptile.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (hypno.py's View): a forest lizard standing
# at its ease and looking down its nose at you. A long column of a neck out of narrow shoulders, a pear of a trunk with a red
# sash, great haunches on thin shanks, long clawed toes; two long leaves off each forearm; three pairs of seeds down its
# back; behind it a tail like the branch of a fir. The head is a wedge whose crown runs back in two points, the lower jaw
# red, the eye gold with an upright slit under a straight heavy lid.
# WRITTEN TO BE GROWN FROM: Head (a head's own axes, however it is turned) serves the lot's other three.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, args, sibling

hy = sibling("hypno"); lx, lock, so, ball, limb, blob, cutout, Z = hy.lx, hy.lock, hy.so, hy.ball, hy.limb, hy.blob, hy.cutout, hy.Z


class Head:
    """A turned head's own axes: H(s, f, z) is s to its left (toward +X), f forward, z up from its middle, in metres. yaw: how far
    it looks from the camera toward the picture's left, pitch how far down, in degrees; size grows all of it."""

    def __init__(H, V, c, yaw, pitch=0.0, size=1.0):
        a, p = math.radians(yaw), math.radians(pitch); f = V.N * math.cos(a) - V.E * math.sin(a)
        H.c, H.S, H.F, H.U, H.k = np.array(c, float), V.E * math.cos(a) + V.N * math.sin(a), f * math.cos(p) - Z * math.sin(p), Z * math.cos(p) + f * math.sin(p), size

    def __call__(H, s, f, z):
        return H.c + (H.S * s + H.F * f + H.U * z) * H.k

    def line(H, L):
        return [H(*p[:3]) for p in L]

    def way(H, s, f, z):
        return unit(*(H.S * s + H.F * f + H.U * z))

    def back(H, P):
        q = (P - H.c) / H.k; return q @ H.S, q @ H.F, q @ H.U

    def ball(H, s, f, z, r, tilt=0.0):
        """Half sizes across, forward and up; tilt: degrees its nose goes down."""
        a = math.radians(tilt); return ball(H(s, f, z), np.array(r) * H.k, H.S, H.U * math.cos(a) + H.F * math.sin(a))

    def tube(H, L, seg=20, per=7):
        return tube(H.line(L), np.array([p[3] for p in L]) * H.k, seg=seg, per=per)


def plume(b, V, name, bone, L, colour, face=None, f=0.35, **kw):
    """A leaf, a lick or a spike along (X, Y, depth, half its width in pixels), flat toward the viewer."""
    A, r = np.array(L, float), None; r = np.maximum(spline([(i, p, 0) for i, p in enumerate(A[:, 3])], n=9)[:, 1], 0.5); L = spline(A[:, :3], n=9)
    lock(b, name, V.line(L), r * V.q, V.N if face is None else face, colour, bone, f=f, **kw)


GREEN, GREENDK, GREENLT, LEAF, RED, SEED, FERN, FERNLT, GOLD, INK = "#5FB848", "#48963A", "#7BCB60", "#56A643", "#DA4352", "#EBC034", "#33591F", "#4B7C2C", "#EFC62E", "#16180F"
V = hy.View(0.0022, 203, 492)
H = Head(V, V(192, 107, 0.075), 58, 0, 1.06)


def add_body(b):
    b.add("trunk", hy.turned(V, [(200, 0), (206, 22), (222, 34), (250, 38), (290, 42), (328, 49), (358, 51), (383, 43), (397, 24), (401, 0)], lambda y: 206 - 2 * smoothstep(220, 360, y), deep=0.84), GREEN, "body")
    b.add("neck", tube([V(206, 226, 0.0), V(208, 186, 0.0), V(209, 150, 0.01), V(206, 124, 0.03)], np.array([25, 20.5, 22, 25]) * V.q, seg=22), GREEN, "head")
    # the far leg and the near one: a great haunch, a thin shank, a long foot
    limb(b, V, "legL", "legL", [(176, 344, -0.02, 34), (149, 368, -0.03, 31), (147, 395, -0.05, 21), (160, 418, -0.085, 12.5), (157, 440, -0.1, 11.5), (138, 463, -0.1, 14)], GREEN)
    limb(b, V, "legR", "legR", [(248, 342, 0.01, 38), (277, 372, 0.035, 40), (304, 407, 0.045, 27), (322, 436, 0.045, 14), (326, 462, 0.045, 12.5), (326, 482, 0.065, 16)], GREEN)
    for i, (p, q, r) in enumerate((((128, 463), (94, 479), 0), ((133, 470), (108, 486), 0.02), ((140, 472), (124, 489), 0.04))):
        limb(b, V, f"toeL{i}", "legL", [(*p, -0.09 + r, 8.5), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 - 2, -0.075 + r, 7.5), (*q, -0.055 + r, 1.5)], GREEN, seg=14)
    for i, (x, X) in enumerate(((317, 309), (327, 328), (337, 346))):
        limb(b, V, f"toeR{i}", "legR", [(x, 484, 0.085, 9), ((x + X) / 2, 489, 0.125, 8), (X, 501, 0.165, 1.5)], GREEN, seg=14)
    # seeds down the back
    for i, (dx, Y, d, r) in enumerate(((31, 203, -0.05, 14.5), (40, 262, -0.064, 14.5), (52, 314, -0.068, 14.5))):
        for s in (1, -1):
            b.add(f"seed{i}{s}", ell(V(206 + s * dx, Y, d), (r * V.q,) * 3), SEED, "body", fuse=False, surface="shell")
    b.paint(lambda P: lx.poly_mask(*V.pic(P), [(150, 326), (178, 334), (205, 336), (232, 334), (262, 328), (262, 348), (232, 355), (205, 358), (178, 356), (150, 349)], edge=1.2) * inside(-(P @ V.N) - 0.0, 0.004), RED, on=["trunk"])
    for A, B in zip(CRACK, CRACK[1:]):
        n = unit(B[1] - A[1], A[0] - B[0], 0)[:2] * 1.5; O = [(A[0] + n[0], A[1] + n[1]), (B[0] + n[0], B[1] + n[1]), (B[0] - n[0], B[1] - n[1]), (A[0] - n[0], A[1] - n[1])]
        b.paint(lambda P, O=O: 0.85 * lx.poly_mask(*V.pic(P), O, edge=1.2) * ((P @ V.N) > 0), GREENDK, on=["trunk", "arm"])
    b.paint(lambda P: 0.7 * smoothstep(V(0, 352)[2], V(0, 398)[2], P[:, 2]), GREENDK, on=["trunk"])
    b.paint(lambda P: 0.7 * np.exp(-(((np.stack(V.pic(P), 1) - (270, 358)) / (24, 32)) ** 2).sum(1)) * (P @ V.N > 0.05), GREENLT, on=["legR"])
    b.paint(lambda P: 0.6 * np.exp(-(((np.stack(V.pic(P), 1) - (196, 292)) / (20, 40)) ** 2).sum(1)) * (P @ V.N > 0), GREENLT, on=["trunk"])


CRACK = [(168, 256), (182, 258), (190, 277), (206, 260), (250, 260)]


def add_arms(b):
    limb(b, V, "armL", "armL", [(184, 236, 0.0, 17), (164, 247, 0.01, 13.5), (146, 263, 0.025, 11), (118, 290, 0.05, 10.5), (100, 312, 0.065, 11.5), (90, 324, 0.075, 12)], GREEN)
    for i, L in enumerate(([(90, 326), (79, 334), (74, 346), (82, 356)], [(93, 330), (89, 342), (94, 349)], [(97, 326), (99, 336), (98, 347)])):
        limb(b, V, f"clawL{i}", "armL", [(x, y, 0.085 + 0.012 * i, r) for (x, y), r in zip(L, (8, 6.5, 5, 1) if len(L) == 4 else (7, 5, 1))], GREEN, seg=12)
    limb(b, V, "armR", "armR", [(232, 238, 0.0, 19), (258, 250, 0.015, 15.5), (286, 266, 0.04, 13), (298, 277, 0.075, 12.5), (274, 277, 0.125, 11.5), (250, 274, 0.155, 12)], GREEN)
    for i, L in enumerate(([(246, 268), (232, 268), (223, 279), (222, 292)], [(246, 276), (234, 280), (230, 291), (226, 299)], [(252, 280), (243, 288), (240, 299)])):
        limb(b, V, f"clawR{i}", "armR", [(x, y, 0.17 + 0.008 * i, r) for (x, y), r in zip(L, (8, 6.5, 5, 1) if len(L) == 4 else (7, 5.5, 1))], GREEN, seg=12)
    K = dict(fuse=False, seg=16, surface="leaf", f=0.3)
    plume(b, V, "bladeL0", "armL", [(122, 288, 0.03, 5), (104, 262, 0.025, 14), (86, 237, 0.025, 11), (70, 215, 0.03, 0.8)], LEAF, **K); plume(b, V, "bladeL1", "armL", [(112, 298, 0.03, 4), (96, 291, 0.035, 9), (78, 287, 0.04, 7.5), (57, 286, 0.045, 0.8)], LEAF, **K)
    plume(b, V, "bladeR0", "armR", [(272, 272, 0.09, 4), (301, 253, 0.07, 12), (327, 232, 0.06, 10), (356, 207, 0.055, 0.8)], LEAF, **K); plume(b, V, "bladeR1", "armR", [(278, 286, 0.12, 4), (296, 306, 0.12, 11), (311, 326, 0.12, 9.5), (327, 350, 0.125, 0.8)], LEAF, **K)


UP = [(283, 316), (308, 299), (332, 316), (360, 301), (384, 311), (405, 316), (430, 319), (456, 326)]
DOWN = [(229, 452), (254, 455), (281, 458), (311, 460), (346, 463), (376, 462), (403, 460), (430, 456), (453, 451)]


def add_tail(b):
    """The fir branch: a stem and two rows of leaflets that run into one another toward it."""
    sp = lambda t: (232 + 190 * t, 378 + 6 * t, -0.085 - 0.13 * t); T = [(*sp(t), r) for t, r in ((0, 26), (0.15, 17), (0.5, 10), (0.85, 6), (1.1, 1))]
    limb(b, V, "stem", "tail", T, FERNLT)
    for nm, tips, t0, t1 in (("up", UP, 0.05, 0.93), ("down", DOWN, 0.0, 0.95)):
        for i, (X, Y) in enumerate(tips):
            t = t0 + (t1 - t0) * i / (len(tips) - 1); a, c, d = sp(t); dep = d - 0.012 - 0.02 * (i % 2); m = 0.45
            plume(b, V, f"{nm}{i}", "tail", [(a, c, dep, 14), (a + (X - a) * m + 3, c + (Y - c) * m, dep - 0.01, 15.5), (a + (X - a) * 0.76 + 2, c + (Y - c) * 0.76, dep - 0.012, 9.5), (X, Y, dep - 0.006, 0.8)], FERN, f=0.36, seg=14)
    plume(b, V, "tip", "tail", [(400, 384, -0.2, 13), (424, 384, -0.215, 9), (448, 383, -0.22, 0.8)], FERN, f=0.4)
    def vein(P):
        X, Y = V.pic(P); return 0.75 * inside(np.abs(Y - 378 - 6 * (X - 232) / 190) - 3.2, 1.5) * (X > 262)
    b.paint(vein, FERNLT); b.paint(lambda P: 0.55 * smoothstep(300, 440, V.pic(P)[0]), FERNLT)
    b.k.weigh = sibling("ponyta").shared(lambda P: 1 - smoothstep(240, 330, V.pic(P)[0]), "tail", "body", 0.85)
    sibling("ponyta").crumbs(b.k.build(voxel=0.0068, smooth=1, name="tail", surface="leaf", wband=0.05))


def add_head(b):
    A = lambda n, s, c=GREEN, **kw: b.add(n, s, c, "head", **kw)
    A("skull", H.ball(0, -0.012, 0.0, (0.07, 0.088, 0.054))); A("snout", H.tube([(0, 0.03, -0.002, 0.053), (0, 0.082, -0.01, 0.036), (0, 0.118, -0.019, 0.02), (0, 0.13, -0.022, 0.012)]))
    A("brow", H.tube([(0.052, 0.045, 0.022, 0.016), (0.062, 0.0, 0.034, 0.02), (0.066, -0.045, 0.04, 0.02)], seg=14)); A("browl", H.tube([(-0.052, 0.045, 0.022, 0.016), (-0.062, 0.0, 0.034, 0.02), (-0.066, -0.045, 0.04, 0.02)], seg=14))
    A("jaw", H.tube([(0, -0.03, -0.055, 0.042), (0, 0.025, -0.058, 0.043), (0, 0.072, -0.044, 0.028), (0, 0.108, -0.034, 0.013)]), RED)
    for t, s in (("R", 1), ("L", -1)):      # the crown's two points, each a tall plate leaning out
        lock(b, "crest" + t, H.line([(0.03 * s, 0.05, 0.02), (0.05 * s, -0.02, 0.028), (0.07 * s, -0.09, 0.042), (0.096 * s, -0.182, 0.092)]), np.array([0.024, 0.054, 0.058, 0.0025]) * H.k, H.way(s, 0.25, -0.35), GREEN, "head", f=0.42)
    A("nape", H.tube([(0, -0.04, -0.015, 0.056), (0, -0.06, -0.04, 0.052)]))
    def red(P):
        s, f, z = H.back(P); return inside(z + 0.022 - 0.09 * np.maximum(-f, 0) * 0 + 0.05 * (f - 0.05) * (f > 0.05), 0.0026) * inside(-0.038 - f - 0.55 * (z + 0.03), 0.0028) * (z > -0.115)
    b.paint(red, RED, on=["jaw", "skull", "snout", "nape"])
    b.paint(lambda P: 0.6 * smoothstep(0.02, 0.06, H.back(P)[2]) * smoothstep(0.02, -0.06, H.back(P)[1]) * (H.back(P)[0] > 0), GREENLT, on=["crest"])


LID = [(-1.06, 0.66), (-0.4, 0.74), (0.4, 0.8), (1.08, 0.82), (0.82, -0.1), (0.35, -0.72), (-0.25, -0.8), (-0.75, -0.2)]


def places():
    return [(H(0.069 * s, 0.022, 0.004), H.way(s, 0.42, 0.05)) for s in (1, -1)]


def add_face(b, tree):
    for i, s in enumerate((1, -1)):
        p, n = places()[i]; m = np.array([s, 1, 1]); f = so.Face(tree, p * m, n * m, s)
        b.add(f"rim{s}", cutout(f.at, [(u * 0.046, v * 0.0265 - 0.004) for u, v in LID], 0.0032, 0.008, 0.012), RED, "head", fuse=False, surface="skin")
        q = so.Face(tree, H(0.02 * s, 0.118, -0.004) * m, H.way(s, 0.6, 0.45) * m, s); b.add(f"nostril{s}", cutout(q.at, so.oval(0.0055, 0.0028), 0.003, 0.008, 0.006), GREENDK, "head", fuse=False, surface="skin")


def sceptile(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k)
    add_head(b); tree = b.skin(0.0068); add_face(b, tree); add_body(b); add_arms(b)
    b.build(voxel=0.0068, smooth=4, band=0.005, wband=0.04)
    add_tail(b)
    hy.gaze(b, tree, places(), (0.04, 0.0205), LID, [(None, GOLD, None), (so.oval(0.105, 0.72, (-0.12, 0.1)), INK, None), (so.oval(0.07, 0.17, (-0.2, 0.42)), "#FFFFFF", None)], INK, brow=(0.3, 0.4), rim=1.07, line=0.34, fine=0.011, base=0.0085)
    k.export(out)


if __name__ == "__main__":
    sceptile(*args())
