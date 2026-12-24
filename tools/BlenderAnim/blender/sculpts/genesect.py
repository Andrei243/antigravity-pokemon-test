# Genesect (No. 649) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/genesect.py -- <the export's Genesect.glb> <out.glb>
# From its two pictures: an old hunter rebuilt in steel. A wide saucer of a head with a pale lip and two red lamps for
# eyes, thrust forward under the cannon on its back; a banded chest hung between two pale shoulder drums; thin arms that
# swell to blades with pale claws; a cone of an abdomen with a pale plate, two pointed skirts and long flared shins.
# Built of hard plates on a thin fused core, laid out in the picture's pixels on lugia.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, lathe, torus, smoothstep, unit, outward, srgb, args, sibling

Z = sibling("zekrom"); L_, U, C, D, g, painted = Z.L_, Z.U, Z.C, Z.D, Z.g, Z.painted
PURPLE, LIGHT, DEEP, PALE, PALEDK, DARK, RED, REDLT, DRIVE, INK = "#9A6CB6", "#BE94D2", "#66437F", "#EBDDEA", "#B9A5C0", "#33303C", "#E2485A", "#F59A9C", "#EFA62C", "#1B1822"
B = U.Board(278, 545, 0.00135, 0.0); Q = B.q; at = B.at


def plate(k, name, P, bone, tones=(DEEP, PURPLE, LIGHT), merge=9.0):
    """A hard plate: the hull of places (X, Y, depth), each face toned by the light that falls on it."""
    V, F = hull([at(*p) for p in P], merge=merge); c = np.zeros((len(V), 3)); l = unit(-0.2, -0.5, 0.85)
    for f in F:
        n = unit(*np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])); c[f] = D.ramp([n @ l], [(-0.6, tones[0]), (0.25, tones[1]), (0.95, tones[2])])[0]
    k.bird.add(name, (V, F), None, bone, tint=np.clip(c, 0, 1), fuse=False, surface="metal")


def ring(P, w, d=0.0):
    """The places of a cross section thrown out in depth: each (X, Y) at d + w and d - w."""
    return [(x, y, d + s * w) for x, y in P for s in (1, -1)]


def limb(k, name, p, q, r0, r1, bone, colour=PURPLE):
    k.add(name, outward(tube([p, (np.array(p) + np.array(q)) / 2, q], [r0 * Q, (r0 + r1) / 2 * Q, r1 * Q], seg=16, per=4)), colour, bone, fuse=False, surface="metal")


def genesect(src, out, drive=("#B87414", DRIVE, "#FFC860")):
    k = Kit(src, coat="metal"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=PURPLE: b.add(n, s, c, bone); PALES = (PALEDK, PALE, "#FBF4F8")
    # the core, a dark spine from the neck to the hip
    A("spine", tube([at(238, 200, 0.0), at(222, 252, 0.0), at(224, 300, 0.0), at(246, 350, 0.0)], [34 * Q, 38 * Q, 21 * Q, 24 * Q], seg=26, per=8), c=DEEP); A("neck", tube([at(222, 70, 0.0), at(238, 120, 0.0), at(248, 190, 0.0)], [24 * Q, 27 * Q, 34 * Q], seg=22, per=8), c=DEEP)
    # the chest in bands, a pale drum at each shoulder
    for i, (x, y, r, c) in enumerate(((236, 214, 47, PURPLE), (224, 236, 48, LIGHT), (212, 258, 41, PURPLE))):
        a = unit(*(np.array(at(206, 280, 0.0)) - np.array(at(240, 200, 0.0)))); k.add(f"band{i}", outward(tube([np.array(at(x, y, 0.012)) - a * 15 * Q, np.array(at(x, y, 0.012)) - a * 9 * Q, np.array(at(x, y, 0.012)) + a * 9 * Q, np.array(at(x, y, 0.012)) + a * 15 * Q], [r * 0.86 * Q, r * Q, r * Q, r * 0.82 * Q], seg=34, per=3)), c, "body", fuse=False, surface="metal")
    n = unit(*(B.N * 0.7 + B.E * 0.7)); 
    for t, p, m in (("R", at(262, 206, 0.075), n), ("L", at(196, 222, -0.05), -n)):
        p = np.array(p); k.add("drum" + t, lathe(p, m, [(r_ * Q, h_ * Q) for r_, h_ in ((0, -22), (28, -22), (33, -16), (33, 8), (27, 13), (17, 13), (15, 9), (0, 9))]), PALE, "body", fuse=False, surface="metal"); k.add("hub" + t, ell(p + m * 9 * Q, (10 * Q,) * 3, sub=3), DEEP, "body", fuse=False, surface="metal")
    # the head: a saucer in facets, its top plate, the pale lip with its teeth
    TOP = [(10, 188), (52, 146), (92, 96), (140, 86), (206, 112), (236, 148), (238, 172)]
    plate(k, "crown", ring([(14, 190), (232, 172)], 0.045, 0.07) + ring([(66, 144), (150, 128)], 0.055, 0.075) + ring([(96, 104), (136, 98)], 0.018, 0.075) + ring([(212, 134)], 0.06, 0.062) + ring([(110, 200), (180, 196)], 0.092, 0.07) + ring([(40, 204)], 0.055, 0.075), "head")
    plate(k, "chin", ring([(18, 198), (40, 214), (118, 222), (186, 206), (222, 184)], 0.05, 0.07) + ring([(112, 206), (178, 198)], 0.09, 0.07), "head", (DEEP, "#7C5298", PURPLE))
    plate(k, "ridge", ring([(66, 138), (100, 92), (132, 84), (190, 108), (150, 132)], 0.016, 0.075) + ring([(82, 144), (150, 136)], 0.045, 0.075), "head", (PURPLE, LIGHT, "#D2AEE2"))
    for i in range(8):
        t = i / 7; p = np.array(at(26 + 92 * t, 200 + 9 * math.sin(t * 2.2), 0.13 + 0.034 * t)); k.add(f"tooth{i}", ell(p, (5.6 * Q, 5.0 * Q, 5.6 * Q), sub=3), PALE, "head", fuse=False, surface="shell")
    k.add("lamp", ell(at(14, 192, 0.085), (9 * Q, 9 * Q, 8 * Q), sub=3), REDLT, "head", fuse=False, glow=RED)
    # the cannon on its back: a pale muzzle with a three-cornered bore, the body, its wing over the shoulder, the drive
    a, e = np.array(at(150, 44, 0.045)), np.array(at(28, 30, 0.105)); d_ = unit(*(e - a)); u = unit(*np.cross((0, 0, 1.0), d_)); w = np.cross(d_, u)
    k.add("barrel", lathe(a, d_, [(0, -0.02), (36 * Q, -0.02), (39 * Q, 0.0), (32 * Q, np.linalg.norm(e - a) * 0.6), (25 * Q, np.linalg.norm(e - a) - 0.006), (22 * Q, np.linalg.norm(e - a)), (0, np.linalg.norm(e - a))]), PALE, "body", fuse=False, surface="metal")
    V, F = hull([e + d_ * s + (u * math.cos(t) + w * math.sin(t)) * 16.5 * Q for s in (-0.01, 0.003) for t in (math.pi / 2, math.pi / 2 + 2.1, math.pi / 2 - 2.1)], merge=4); k.add("bore", (V, F), INK, "body", fuse=False, surface="metal")
    plate(k, "mount", ring([(142, 6), (142, 78), (228, 26), (232, 96), (268, 54), (250, 108)], 0.042, 0.03), "body"); plate(k, "wingR", ring([(190, 40), (222, 34)], 0.02, 0.06) + ring([(250, 62), (300, 66), (302, 98), (262, 112), (228, 96)], 0.02, 0.095), "body", (DEEP, PURPLE, LIGHT)); plate(k, "wingL", ring([(190, 58), (224, 120), (268, 116), (250, 70)], 0.016, -0.055), "body", (DARK, DEEP, PURPLE))
    plate(k, "drive", ring([(188, 14), (194, 36), (246, 24), (244, 46)], 0.026, 0.035), "body", drive); k.add("stub", outward(tube([at(196, 22, 0.0), at(196, 2, 0.0)], [11 * Q, 12 * Q], seg=18)), DARK, "body", fuse=False, surface="metal")
    # the arms: a thin link, then a blade that swells and ends in a pale claw
    limb(k, "linkR", at(276, 206, 0.1), at(318, 178, 0.125), 7, 9, "armR"); plate(k, "elbowR", ring([(300, 186), (318, 164), (350, 158), (336, 192)], 0.013, 0.125), "armR"); plate(k, "foreR", ring([(330, 158), (346, 116), (336, 196), (300, 262), (282, 256)], 0.012, 0.125) + ring([(318, 200), (304, 236)], 0.027, 0.13), "armR"); plate(k, "clawR", ring([(276, 240), (306, 246), (288, 268)], 0.021, 0.13) + ring([(256, 288)], 0.002, 0.135), "armR", PALES)
    limb(k, "linkL", at(186, 240, -0.045), at(144, 252, -0.03), 8, 9, "armL"); plate(k, "elbowL", ring([(156, 246), (142, 238), (120, 262), (136, 274)], 0.014, -0.02), "armL"); plate(k, "foreL", ring([(142, 262), (112, 262), (52, 312), (62, 334), (98, 322)], 0.012, 0.0) + ring([(100, 282), (74, 312)], 0.026, 0.0), "armL"); plate(k, "clawL", ring([(48, 304), (74, 328), (56, 338)], 0.019, 0.01) + ring([(28, 368)], 0.002, 0.02), "armL", PALES)
    # the abdomen: a waist, a cone with its pale plate, the skirts
    plate(k, "waist", ring([(196, 282), (232, 268), (250, 300), (204, 316)], 0.036, 0.005), "body"); plate(k, "cone", ring([(202, 304), (258, 300), (276, 372), (222, 352)], 0.048, 0.0) + ring([(270, 438)], 0.006, -0.01), "body", (DEEP, PURPLE, LIGHT)); plate(k, "plate", [(196, 336, 0.055), (232, 352, 0.07), (268, 338, 0.06), (270, 372, 0.052), (238, 392, 0.05), (206, 368, 0.05), (200, 350, 0.0), (262, 360, 0.0), (238, 384, 0.0)], "body", PALES)
    # the legs: a thigh under a pointed skirt, a joint, a long shin that flares over a pale toe
    limb(k, "thighR", at(262, 332, 0.04), at(326, 402, 0.075), 18, 14, "legR", DEEP); plate(k, "skirtR", ring([(268, 268), (306, 300), (350, 410), (322, 398), (296, 420), (276, 340)], 0.017, 0.075) + ring([(290, 322)], 0.032, 0.075), "legR")
    plate(k, "shinR", ring([(306, 396), (346, 402), (398, 500), (386, 508), (340, 496), (316, 440)], 0.022, 0.09) + ring([(340, 440)], 0.04, 0.095), "legR"); plate(k, "toeR", ring([(332, 496), (380, 500), (362, 484)], 0.026, 0.1) + ring([(394, 540)], 0.006, 0.12) + ring([(372, 530)], 0.018, 0.11), "legR", PALES)
    limb(k, "thighL", at(216, 326, -0.03), at(160, 372, -0.05), 17, 13, "legL", DEEP); plate(k, "skirtL", ring([(208, 296), (174, 316), (118, 398), (146, 386), (160, 414), (206, 336)], 0.016, -0.045) + ring([(176, 348)], 0.03, -0.045), "legL")
    plate(k, "shinL", ring([(140, 392), (172, 396), (170, 484), (110, 492), (106, 484), (138, 430)], 0.02, -0.055) + ring([(152, 440)], 0.036, -0.052), "legL"); plate(k, "toeL", ring([(108, 484), (160, 480), (130, 472)], 0.022, -0.05) + ring([(74, 512), (118, 512)], 0.009, -0.04), "legL", PALES)
    # the red lamps of the eyes, on thin plates of the core lying on the saucer
    V, F = hull([at(*p) for p in ring([(14, 190), (232, 172)], 0.045, 0.07) + ring([(66, 144), (150, 128)], 0.055, 0.075) + ring([(96, 104), (136, 98)], 0.018, 0.075) + ring([(212, 134)], 0.06, 0.062) + ring([(110, 200), (180, 196)], 0.092, 0.07) + ring([(40, 204)], 0.055, 0.075)], merge=9); shell = BVHTree.FromPolygons([tuple(v) for v in V], F); where = []
    for i, s in enumerate((1, -1)):
        d = unit(*(B.N * s - B.E * 0.12 + np.array([0, 0, 0.25]))); p, m, _, _ = shell.ray_cast(Vector(np.array(at(162, 170, 0.07)) + d * 0.4), Vector(-d)); p, m = np.array(p), unit(*m); x_ = unit(*np.cross((0, 0, 1.0), m)); y_ = np.cross(m, x_); S = ell((0, 0, 0), (0.06, 0.038, 0.0105), sub=5); A(f"pan{i}", (p + S[0][:, :1] * x_ + S[0][:, 1:2] * y_ + S[0][:, 2:3] * m, S[1]), "head", DEEP); where.append((p + m * 0.0105, m))
    ob = b.build(voxel=0.0062, smooth=4, band=0.004, wband=0.035)
    EYE = [(-1.0, -0.75), (-0.45, 0.15), (0.2, 0.7), (1.0, 1.0), (0.9, 0.1), (0.5, -0.6), (-0.3, -0.95)]
    def look(u, v):
        c = np.tile(srgb(RED), (len(u), 1)); r = np.hypot((u + 0.1) / 0.7, (v - 0.1) / 0.8); c = c + (srgb(REDLT) - c) * np.clip(1 - r, 0, 1)[:, None]
        for x in (-0.16, 0.24):
            q = np.hypot((u - x) / 0.15, (v + 0.05) / 0.3); c[(q < 1) & (q > 0.56)] = srgb("#9E2436")
        return c
    D.eyes5(b, k.name, where, (0.05, 0.031), EYE, look, DEEP, REDLT, rim=INK, rimwide=1.14, cut=(0.12, 0.5), shut=1.0, lw=0.2); k.export(out)


if __name__ == "__main__":
    genesect(*args())
