# Necrozma (No. 800) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/necrozma.py -- <the export's Necrozma.glb> <out.glb>
# From its two pictures: a thing of black prisms that has lost its light. A tall crystal of a head and body in one, spiked
# all round and narrowing to a point, with a sliver of every colour for an eye; arms like wires that carry forearms far
# too large, each a prism with a pale blade standing out of it and three jointed claws; two thin legs with hooks for
# feet. All cut plates, each face its own tone, on latias.py's foreshortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); C, D, g = L_.C, L_.D, L_.g
BLACK, BLACKLT, DEEP, PALE, PALEDK, INK = "#30323B", "#5E6373", "#17181E", "#F1EFE2", "#BFBDB4", "#0F1014"
B = L_.Short(290, 545, 0.0015, 0.76); Q = B.q; at = B.at; SUN = unit(-0.25, -0.55, 0.8)


def cut(k, name, P, bone, merge=7.0, tones=(DEEP, BLACK, BLACKLT), pale=None):
    """A cut crystal: the hull of places (X, Y, depth), each face toned by its light; pale(v): how far a point has gone to
    the pale of the blades. (Pale lines along the edges were tried: in the game they broke into specks.)"""
    V, F = hull([at(*p) for p in P], merge=merge); c = np.zeros((len(V), 3))
    for f in F:
        n = unit(*np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])); c[f] = D.ramp([n @ SUN], [(-0.7, tones[0]), (0.1, tones[1]), (0.95, tones[2])])[0]
    if pale is not None:
        m = np.clip(np.array([pale(v) for v in V]), 0, 1)[:, None]; c = c + (srgb(PALE) * (0.8 + 0.2 * (c.sum(1, keepdims=True) > 0.12)) - c) * m
    k.bird.add(name, (V, F), None, bone, tint=np.clip(c, 0, 1), fuse=False, surface="metal")


def spine(k, name, p, q, r, d, bone, e=None, **kw):
    """A spike from a small triangle about p to the point q."""
    v = np.array([q[0] - p[0], q[1] - p[1]], float); v /= np.linalg.norm(v); n = np.array([-v[1], v[0]]) * r; e = d if e is None else e
    cut(k, name, [(p[0] + n[0], p[1] + n[1], d), (p[0] - n[0], p[1] - n[1], d), (p[0], p[1], d + r * Q * 1.1), (p[0], p[1], d - r * Q * 1.1), (*q, e)], bone, **kw)


def bar(k, name, L, R, bone, colour=BLACK):
    """A wire of an arm: square rods from joint to joint."""
    for i, ((p, q), (r, s)) in enumerate(zip(zip(L, L[1:]), zip(R, R[1:]))):
        p, q = np.array(at(*p)), np.array(at(*q)); d = unit(*(q - p)); u = unit(*np.cross(d, B.N)); w = np.cross(d, u); V, F = hull([p + (u * a + w * b_) * r * Q for a in (-1, 1) for b_ in (-1, 1)] + [q + (u * a + w * b_) * s * Q for a in (-1, 1) for b_ in (-1, 1)], merge=4); k.add(f"{name}{i}", (V, F), colour if i % 2 == 0 else "#454854", bone, fuse=False, surface="metal")


def claw(k, name, L, R, d, bone):
    """A claw of two or three jointed prisms, the last a point."""
    n = len(L)
    for i in range(n - 1):
        p, q = L[i], L[i + 1]; v = np.array([q[0] - p[0], q[1] - p[1]], float); v /= np.linalg.norm(v); w = np.array([-v[1], v[0]]); r, s = R[i], R[i + 1]; dp, dq = d + 0.004 * i, d + 0.004 * (i + 1)
        P = [(p[0] + w[0] * r, p[1] + w[1] * r, dp), (p[0] - w[0] * r, p[1] - w[1] * r, dp), (p[0], p[1], dp + r * Q * 1.05), (p[0], p[1], dp - r * Q * 1.05)]
        P += [(q[0], q[1], dq)] if i == n - 2 else [(q[0] + w[0] * s, q[1] + w[1] * s, dq), (q[0] - w[0] * s, q[1] - w[1] * s, dq), (q[0], q[1], dq + s * Q * 1.05), (q[0], q[1], dq - s * Q * 1.05)]
        cut(k, f"{name}{i}", P, bone, tones=(DEEP, BLACK, BLACKLT) if i % 2 == 0 else (DEEP, "#3C3F4A", "#636876"))


def necrozma(src, out):
    k = Kit(src, coat="metal"); b = k.bird = g.Bird(k)
    # the great crystal: the head's helm, the back of it, the breast that narrows to a point
    cut(k, "back", [(272, 214, 0.0), (300, 184, -0.03), (344, 180, -0.05), (374, 226, -0.05), (372, 290, -0.035), (346, 330, -0.02), (300, 260, 0.05), (346, 250, 0.055), (330, 320, 0.05), (290, 214, -0.06), (356, 262, -0.085), (310, 330, -0.05)], "body")
    HELM = [(252, 314, 0.075), (262, 262, 0.05), (286, 226, 0.03), (320, 222, 0.02), (330, 282, 0.06), (312, 306, 0.09), (276, 306, 0.112), (290, 262, 0.09), (268, 300, 0.01), (300, 296, -0.03)]; cut(k, "helm", HELM, "head", tones=(DEEP, "#3C3F4A", "#666B7A"))
    cut(k, "jaw", [(262, 316, 0.07), (300, 306, 0.09), (326, 300, 0.05), (318, 356, 0.05), (290, 362, 0.074), (272, 344, 0.07), (290, 330, -0.01)], "head"); cut(k, "breast", [(270, 330, 0.03), (346, 300, 0.02), (354, 330, -0.01), (330, 380, 0.03), (296, 412, 0.03), (276, 372, 0.05), (306, 350, 0.08), (300, 340, -0.05), (300, 392, -0.02)], "body")
    for i, (p, q, r, d, e) in enumerate((((290, 206), (272, 146), 19, 0.0, -0.01), ((330, 196), (320, 158), 17, -0.02, -0.03), ((276, 236), (244, 190), 14, 0.03, 0.03), ((262, 250), (234, 208), 12, 0.05, 0.055), ((260, 290), (238, 266), 10, 0.06, 0.07), ((262, 300), (242, 300), 8, 0.05, 0.055), ((348, 226), (352, 178), 15, -0.05, -0.07), ((362, 236), (384, 200), 12, 0.0, 0.0), ((342, 292), (384, 248), 14, 0.055, 0.06), ((330, 316), (368, 280), 12, 0.07, 0.085), ((366, 270), (396, 236), 12, -0.05, -0.065), ((314, 250), (322, 210), 11, 0.05, 0.05), ((344, 330), (372, 322), 10, 0.03, 0.035), ((276, 356), (258, 350), 8, 0.06, 0.07))):
        spine(k, f"spike{i}", p, q, r, d, "head" if i in (2, 3, 4, 5, 11) else "body", e)
    # the near arm: a wire to the great forearm, its pale blade, three claws
    bar(k, "wireR", [(344, 292, 0.03), (398, 288, 0.055), (458, 300, 0.075)], [9, 7.5, 9], "armR")
    cut(k, "foreR", [(446, 292, 0.07), (470, 294, 0.075), (404, 374, 0.07), (412, 408, 0.075), (484, 424, 0.08), (508, 372, 0.07), (450, 372, 0.125), (470, 412, 0.115), (450, 350, 0.02), (470, 402, 0.03)], "armR", tones=(DEEP, "#3A3D48", "#5C6070")); hi = 292
    cut(k, "bladeR", [(512, 224, 0.075), (546, 232, 0.075), (454, 372, 0.095), (488, 424, 0.105), (516, 372, 0.09), (486, 392, 0.142), (528, 232, 0.095), (490, 372, 0.05), (530, 230, 0.06)], "armR", pale=lambda v: smoothstep(hi, hi + 60, B.back(v[None])[0][0, 1]))
    for i, (L, R) in enumerate((([(424, 402), (418, 446), (412, 534)], [17, 14, 0]), ([(456, 414), (482, 456), (468, 548)], [18, 16, 0]), ([(492, 410), (538, 470), (516, 542)], [17, 14, 0]))):
        claw(k, f"clawR{i}", L, R, (0.075, 0.11, 0.075)[i], "armR")
    # the far arm: the hooked elbow, the same again smaller
    bar(k, "wireL", [(268, 298, 0.0), (238, 266, -0.02), (208, 244, -0.03), (250, 276, 0.0)][:3], [9, 8, 9], "armL"); spine(k, "hook", (212, 246), (172, 254), 10, -0.03, "armL"); bar(k, "wireL2", [(252, 278, -0.008), (200, 304, -0.02), (142, 332, -0.03)], [8, 7, 9], "armL")
    cut(k, "foreL", [(132, 322, -0.03), (160, 334, -0.03), (64, 388, -0.03), (74, 446, -0.03), (138, 436, -0.03), (110, 392, 0.02), (104, 430, 0.015), (100, 390, -0.07)], "armL"); cut(k, "palmL", [(88, 410, 0.012), (136, 432, 0.004), (90, 454, 0.006), (106, 432, 0.024), (100, 430, -0.03)], "armL", tones=(PALEDK, PALE, "#FFFFFF"))
    cut(k, "bladeL", [(88, 284, -0.055), (110, 294, -0.055), (80, 392, -0.05), (116, 392, -0.05), (98, 392, -0.02), (98, 350, -0.075), (99, 288, -0.045)], "armL", pale=lambda v: smoothstep(326, 372, B.back(v[None])[0][0, 1]))
    for i, (L, R) in enumerate((([(74, 432), (24, 462), (28, 522)], [14, 11, 0]), ([(86, 444), (56, 486), (82, 530)], [14, 11, 0]), ([(110, 438), (98, 486), (114, 526)], [13, 10, 0]))):
        claw(k, f"clawL{i}", L, R, (-0.045, -0.008, -0.055)[i], "armL")
    # the legs: thin prisms and hooks
    for n, A_, d in (("legR", [[(312, 392), (330, 440), (356, 484)], [(352, 476), (374, 504), (388, 545)], [(362, 494), (384, 504), (378, 486)], [(360, 496), (346, 512), (352, 530)]], 0.02), ("legL", [[(288, 394), (270, 436), (256, 484)], [(256, 474), (250, 510), (240, 543)], [(252, 494), (222, 502), (214, 480)], [(250, 506), (262, 520), (270, 534)]], -0.015)):
        for i, L in enumerate(A_):
            claw(k, f"{n}{i}", L, [(12, 13, 0), (12, 9, 0), (8, 7, 0), (7, 6, 0)][i], d + 0.012 * i, n)
        k.add("ankle" + n, hull([at(L_[0] + x, L_[1] + y, d + 0.01 + z) for L_ in (A_[0][2],) for x, y, z in ((-11, 0, 0), (11, 0, 0), (0, -13, 0), (0, 13, 0), (0, 0, 0.017), (0, 0, -0.017))], merge=4), BLACKLT, n, fuse=False, surface="metal")
    # the eye: a sliver of every colour, on a thin plate of the fused core under the helm's brow
    d = unit(*(B.N * 0.95 - unit(*B.E) * 0.3)); d2 = unit(*(-B.N * 0.35 - unit(*B.E) * 0.93)); V, F = hull([at(*p) for p in HELM] + [at(262, 316, 0.07), at(300, 330, 0.086), at(290, 330, -0.01)], merge=5); shell = BVHTree.FromPolygons([tuple(v) for v in V], F); where = []
    for i, (p, v) in enumerate((((283, 316, 0.06), d), ((262, 312, 0.045), d2))):
        h, m, _, _ = shell.ray_cast(Vector(np.array(at(*p)) + v * 0.3), Vector(-v)); h, m = np.array(h), v; x_ = unit(*np.cross((0, 0, 1.0), m)); y_ = np.cross(m, x_); S = ell((0, 0, 0), (0.031, 0.0185, 0.0105), sub=5); b.add(f"pan{i}", (h + S[0][:, :1] * x_ + S[0][:, 1:2] * y_ + S[0][:, 2:3] * m, S[1]), DEEP, "head"); where.append((h + m * 0.0105, m))
    ob = b.build(voxel=0.0055, smooth=4, band=0.004, wband=0.03); EYE = [(-1.0, -0.55), (-0.3, 0.1), (0.4, 0.55), (1.0, 0.85), (0.9, 0.0), (0.4, -0.7), (-0.4, -0.85)]; HUES = [srgb(h) for h in ("#E8483C", "#F0A030", "#F4E45A", "#58C468", "#46B8E0", "#4A62D4", "#A850C8", "#F2F2F6")]
    def look(u, v):
        i = np.floor((u + 1.0) * 2.6 + 0.9 * v).astype(int); j = np.floor((v + 1.0) * 1.9 - 0.8 * u).astype(int); q = (i * 3 + j * 5) % 8; c = np.array(HUES)[q]; c = np.where((np.maximum(np.abs((((u + 1.0) * 2.6 + 0.9 * v) % 1) - 0.5), np.abs((((v + 1.0) * 1.9 - 0.8 * u) % 1) - 0.5)) > 0.44)[:, None], srgb(INK), c); return c
    D.eyes5(b, k.name, where, (0.0265, 0.0145), EYE, look, DEEP, "#B8C0F0", rim=INK, rimwide=1.12, cut=(0.12, 0.5), shut=1.0, lw=0.22); k.export(out)


if __name__ == "__main__":
    necrozma(*args())
