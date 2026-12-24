# Grovyle (No. 253) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/grovyle.py -- <the export's Grovyle.glb> <out.glb>
# From its two pictures: a gecko in the middle of a leap through the trees. A lean green body thrown forward behind a flat narrow
# head, red from the jaw down the throat to the belly; one arm flung up and one out before it, three long leaves at each
# wrist; a leaf longer than its body streaming from its crown, two more behind the hips, and legs folded for the landing.
# Laid out in the 3D picture's own pixels on the plane the front camera sees (lugia.py's Board).
# The forms that borrow from Grovyle read grovyle_first.py, not this. For others: leaf (one on the picture's plane, with its rib).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, inside, smoothstep, unit, srgb, spline, outward, args, sibling

lu = sibling("lugia"); nk = sibling("nidoking"); ramp = nk.ramp
GREEN, GREENLT, GREENDK, RED, REDDK, LEAF, LEAFLT, LEAFDK, INK = "#63B84C", "#86D668", "#3F8A34", "#E2464E", "#B02E3A", "#41762A", "#578F38", "#2C551E", "#15181A"
B = lu.Board(250, 455, 0.0021, 0.01); Q = B.q
L = lambda pts, d=0.0: [B.at(p[0], p[1], (p[2] if len(p) > 2 else 0.0) + d) for p in pts]


def polyline(L_, n=40):
    return np.array(spline([(*p, 0) for p in L_], n=n))[:, :2]


def leaf(b, name, P, wide, bone, d=0.0, sweep=0.0, ribs=((0.0, 2.6),)):
    """A long leaf along the pixels P, wide pixels at its broadest: pointed at both ends, darker at the root, a dark rib in it;
    d its depth, sweep how much further from the viewer its tip lies."""
    S = polyline(P); T = np.gradient(S, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1); t = np.linspace(0, 1, 40); w = wide / 2 * np.interp(t, [0, 0.08, 0.25, 0.5, 0.78, 0.93, 1], [0.25, 0.5, 0.85, 1, 0.68, 0.28, 0.02])[:, None]
    O = np.vstack([S + N * w, (S - N * w)[::-1]]); o, a = S[0], S[-1] - S[0]; long = float(a @ a)
    def at(u, v, l):
        u, v, l = (np.ravel(q) for q in np.broadcast_arrays(u, v, l)); f = np.clip(((u - o[0]) * a[0] + (v - o[1]) * a[1]) / long, 0, 1); return np.outer((u - B.X0) * Q, B.E) + np.outer((B.ground - v) * Q + B.z0, (0, 0, 1.0)) + np.outer(d - sweep * f + l, B.N)
    tone = lambda P_: ramp(np.clip(((P_ - o) @ a) / long, 0, 1), [(0, LEAFDK), (0.3, LEAF), (1, LEAFLT)]); lines = [([tuple(q) for q in (S + N * w * k)[4:37:4]], r, LEAFDK) for k, r in ribs]
    (V, F), C = nk.fr.cushion(at, O[::2], tone, lines=lines, thick=0.0085, edge=0.002, round_=9.0, step=7.0); b.add(name, outward((V, F)), None, bone, tint=C, fuse=False, surface="leaf")


def limb(b, name, P, r, bone, seg=18):
    b.add(name, tube(L(P), [x * Q for x in r], seg=seg, per=7), GREEN, bone)


def add_body(b):
    A = lambda n, P, r, bone="body", **kw: limb(b, n, P, r, bone, **kw)
    A("trunk", [(196, 188, 0.025), (222, 224, 0.01), (252, 262, 0.0), (284, 296, 0.0), (292, 306, 0.0)], [21, 30, 41, 43, 38], seg=30); A("neck", [(166, 140, 0.05), (180, 162, 0.04), (198, 190, 0.025)], [23, 19, 21], bone="head", seg=24); b.add("hip", ell(B.at(306, 282, 0.0), (40 * Q, 40 * Q, 42 * Q)), GREEN, "body")
    A("upperL", [(208, 236, 0.02), (184, 252, 0.05), (162, 266, 0.075)], [12, 9, 8.5], "armL"); A("spurL", [(158, 264, 0.075), (176, 271, 0.07), (190, 274, 0.066)], [9.5, 7, 2.5], "armL"); A("foreL", [(162, 266, 0.075), (128, 256, 0.095), (96, 244, 0.11), (74, 234, 0.12)], [9, 8.5, 8, 9], "armL")
    A("fingL0", [(74, 232, 0.12), (58, 236, 0.13), (51, 248, 0.135), (59, 261, 0.135)], [8.5, 6.5, 5.6, 3], "armL", seg=12); A("fingL1", [(72, 236, 0.135), (66, 247, 0.15), (74, 256, 0.155)], [7, 5.6, 3], "armL", seg=12)
    A("upperR", [(232, 210, -0.02), (262, 194, -0.03), (292, 178, -0.03)], [13, 9, 8.5], "armR"); A("spurR", [(291, 174, -0.03), (303, 188, -0.034), (311, 201, -0.038)], [10, 7, 2.5], "armR"); A("foreR", [(292, 178, -0.03), (283, 142, -0.015), (276, 106, 0.0), (270, 80, 0.01)], [9.5, 8.5, 8, 10], "armR")
    A("fingR0", [(268, 77, 0.01), (250, 76, 0.02), (243, 90, 0.025), (253, 107, 0.025)], [8.5, 6.8, 5.8, 3], "armR", seg=12); A("fingR1", [(270, 80, 0.025), (268, 94, 0.04), (274, 105, 0.045)], [7, 5.8, 3], "armR", seg=12)
    # the near leg folded under it, its long foot across; the far one hanging
    b.add("thighR", ell(B.at(318, 280, 0.045), (37 * Q, 43 * Q, 36 * Q)), GREEN, "legR"); A("shinR", [(324, 268, 0.09), (326, 296, 0.115), (318, 306, 0.12)], [22, 14, 11], "legR"); A("footR", [(284, 300, 0.13), (306, 304, 0.13), (336, 328, 0.105), (366, 354, 0.08)], [9, 11, 10.5, 7.5], "legR"); A("toeR", [(312, 304, 0.13), (304, 286, 0.14), (298, 272, 0.142)], [9.5, 8.5, 8.8], "legR", seg=14)
    A("thighL", [(262, 306, -0.02), (262, 338, -0.01), (272, 362, 0.0)], [30, 28, 20], "legL", seg=24); A("shinL", [(268, 364, 0.0), (292, 372, 0.01), (308, 372, 0.015)], [18, 10.5, 9.5], "legL"); A("footL", [(314, 344, 0.02), (308, 370, 0.018), (308, 402, 0.02), (311, 432, 0.025), (321, 437, 0.03)], [8, 9.5, 8.5, 8, 5.5], "legL", seg=14); A("toeL", [(309, 378, 0.02), (324, 406, 0.03), (340, 427, 0.035), (352, 428, 0.04)], [9, 8.5, 8, 5.5], "legL", seg=14)


def add_head(b):
    A = lambda n, P, r, **kw: limb(b, n, P, r, "head", **kw)
    A("skull", [(180, 124, 0.05), (158, 119, 0.055), (134, 121, 0.065), (112, 122, 0.075), (98, 123, 0.08)], [26, 27, 21, 13.5, 11], seg=28); A("jaw", [(172, 138, 0.05), (150, 144, 0.058), (126, 136, 0.068), (108, 130, 0.076)], [24, 21, 14, 8], seg=24); A("nose", [(100, 121, 0.08), (93, 125, 0.083)], [10.5, 9.5])
    for s in (1, -1):
        A(f"brow{s}", [(128, 111, 0.068 + 0.03 * s), (146, 103, 0.06 + 0.046 * s), (168, 103, 0.052 + 0.044 * s)], [4, 7, 5], seg=12)


THROAT = [(101, 134), (108, 128), (140, 130), (182, 132), (178, 152), (198, 186), (232, 218), (277, 250), (262, 280), (244, 292), (231, 293), (212, 252), (186, 204), (168, 178), (150, 172), (118, 160), (98, 142)]
BELLY = [(239, 309), (262, 302), (281, 282), (292, 292), (317, 324), (302, 345), (274, 350), (250, 334)]
EYE = [(-1.0, -0.15), (-0.55, 0.3), (0.1, 0.55), (0.8, 0.9), (1.0, 0.75), (0.8, -0.35), (0.2, -0.9), (-0.5, -0.8)]


def look(u, v):
    c = np.tile(srgb("#F4D22E"), (len(u), 1)); c[np.hypot((u + 0.2) / 0.2, (v + 0.12) / 0.75) < 1] = srgb(INK); c[np.hypot((u + 0.17) / 0.07, (v + 0.02) / 0.34) < 1] = 1.0
    return c


def grovyle(src, out):
    k = Kit(src, coat="skin"); b = nk.Titan(k); b.hide = GREEN; add_body(b); add_head(b)
    b.paint(lambda P: 0.45 * smoothstep(0.35, 0.12, P[:, 2]), GREENDK); b.paint(lambda P: 0.45 * smoothstep(0.45, 0.75, P[:, 2]), GREENLT)
    def field(O):
        def f(P):
            X, d = B.back(P); return inside(lu.apart(X, O) * Q, 0.003) * inside(-0.012 + 0.0 * d - (d - np.interp(X[:, 0], [100, 170, 250], [0.03, 0.025, -0.01])), 0.006)
        return f
    for O in (THROAT, BELLY):
        f = field(O); on = ["trunk", "neck", "jaw", "skull", "hip"]; b.paint(f, RED, on=on); b.paint(lambda P, f=f: 0.45 * f(P) * smoothstep(0.42, 0.24, P[:, 2]), REDDK, on=on)
    leaf(b, "crown", [(168, 101), (212, 104), (268, 140), (322, 196), (380, 266), (430, 314), (478, 350)], 46, "head", d=0.01, sweep=0.09, ribs=((0.0, 2.6), (0.4, 1.6)))
    for i, (o, e, w) in enumerate((((106, 246), (37, 331), 25), ((108, 250), (75, 352), 26), ((118, 252), (120, 353), 24))):
        leaf(b, f"wristL{i}", [o, ((o[0] + e[0]) / 2 + (4 if i == 2 else -5 if i == 0 else 0), (o[1] + e[1]) / 2), e], w, "armL", d=0.085 - 0.012 * i, sweep=-0.02)
    for i, (o, e, w) in enumerate((((284, 118), (378, 62), 27), ((282, 116), (396, 102), 26), ((284, 118), (396, 149), 25))):
        leaf(b, f"wristR{i}", [o, ((o[0] + e[0]) / 2, (o[1] + e[1]) / 2 + (-7 if i == 0 else 3 if i == 1 else 4)), e], w, "armR", d=-0.02 - 0.012 * i, sweep=0.02)
    leaf(b, "hip0", [(322, 294), (380, 326), (461, 383)], 50, "tail", d=-0.05, sweep=0.03); leaf(b, "hip1", [(302, 322), (346, 370), (396, 450)], 46, "tail", d=-0.03, sweep=0.03)
    for s in (1, -1):
        b.add(f"nostril{s}", ell(B.at(95, 121, 0.083 + 0.016 * s), (0.0045, 0.0045, 0.0045), sub=2), INK, "head", fuse=False)
    b.build(voxel=0.0068, smooth=4, band=0.004, wband=0.025)
    V, F, _ = k.surfaces[k.name]; T = BVHTree.FromPolygons(V.tolist(), F); E = []
    for s in (1, -1):
        n = unit(*(B.N * s * 0.9 - B.E * 0.35 + np.array([0, 0, 0.22]))); p = nk.hit(T, B.at(147, 114, 0.062 + 0.03 * s) + n * 0.4, -n)[0]; E.append((p, n))
    nk.eyes5(b, k.name, E, (0.036, 0.0165), EYE, look, "#74C75A", INK, rim=INK, rimwide=1.17, cut=(0.2, 0.4), shut=0.85, lw=0.26)
    k.export(out)


if __name__ == "__main__":
    grovyle(*args())
