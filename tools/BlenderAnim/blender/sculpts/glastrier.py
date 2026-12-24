# Glastrier (No. 896) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/glastrier.py -- <the export's Glastrier.glb> <out.glb>
# From its two pictures: a heavy horse shod and bridled in ice. A white coat with nothing on it, a faceted mask with a lance of a horn and
# a mane of splinters, one forefoot raised in a cuff of shards, the other three standing in broken crowns of it, and a tail
# like a chain of icicles. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
COAT, COATDK, ICE, ICELT, ICEDK, LILAC, NOSE, WHITE, INK = "#ECECF4", "#BCBAD6", "#B6D4F0", "#D2E8FA", "#7CA2D0", "#A8A6D4", "#4C4A66", "#FAFCFE", "#17131A"
B = L_.Short(270, 548, 0.00186, 0.84); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def stone(b, n, P, bone, base, light, dark, merge=3, surface="shell"):
    """A block with flat faces from its corners, each face shaded by the way it looks."""
    V, F = hull(P, merge=merge); V = np.array(V); K = np.zeros((len(V), 3)); L = unit(*(N * 0.55 - E * 0.25 + UP * 0.6))
    for f in F:
        q = V[list(f)]; m = np.cross(q[1] - q[0], q[2] - q[0]); a = float(np.clip((m / max(1e-12, np.linalg.norm(m))) @ L, -1, 1)); K[list(f)] = srgb(base) * (1 - abs(a)) + srgb(light if a > 0 else dark) * abs(a)
    b.add(n, (V, F), None, bone, tint=K, fuse=False, surface=surface)


def sharp(P, f=0.12):
    """A line's corners kept: each is two points close by."""
    P = [np.array(p, float) for p in P]; O = [P[0]]
    for a, p, c in zip(P, P[1:], P[2:]): O += [p + (a - p) * f, p + (c - p) * f]
    return O + [P[-1]]


def ringed(c, rs, zs, n=10, q=0.2, sq=1.0):
    return [np.array(c) + (E * math.cos(a) + N * math.sin(a) * sq) * r * Q - UP * z * Q for r, z in zip(rs, zs) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1] + q]


def glastrier(src, out, own=None):
    """own(k, b, T, J): what a form lays on the steed before the body is built (Calyrex on its back)."""
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=COAT: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    def limb(t, L, R, bone, col): A("limb" + t, T(L, R, 28), bone, col)
    def tuft(n, x, y, u, v, d, r, bone, col, e=0.0): J(n, T([(x, y, d), ((x + u) / 2 + 2, (y + v) / 2, d + 0.010 + e / 2), (u, v, d + e)], [r, r * 0.72, 0.9], 13), bone, col, "fur")
    P3 = lambda G: [np.array(at(*p)) for p in G]; ice = lambda n, G, bone="head", mg=2: stone(b, n, P3(G), bone, ICE, ICELT, ICEDK, mg)
    def shard(n, x, y, u, v, d, w, bone, e=0.0, q=0.0): a = np.array(at(x, y, d)); z = np.array(at(u, v, d + e)); t = unit(*(z - a)); s = unit(*np.cross(t, N * 0.8 + E * 0.6)); f = np.cross(s, t); m = a * 0.55 + z * 0.45; stone(b, n, [a + (s * math.cos(h) + f * math.sin(h)) * w * Q * 0.8 for h in np.linspace(0, 2 * math.pi, 6)[:-1] + q] + [m + (s * math.cos(h) + f * math.sin(h)) * w * Q for h in np.linspace(0, 2 * math.pi, 6)[:-1] + q] + [z], bone, ICE, ICELT, ICEDK, 2)
    A("body", T([(232, 312, 0.0), (290, 306, 0.0), (350, 302, 0.0), (376, 312, 0.0)], [62, 61, 62, 56], 44)); A("neck", T([(232, 296, 0.0), (206, 240, 0.0), (190, 196, 0.0)], [60, 44, 34], 38), "head"); A("skull", T([(192, 180, 0.0), (152, 208, 0.0), (126, 228, 0.0)], [36, 26, 18], 30), "head", ICE)
    # the mask
    for s in (1, -1): A(f"cheek{s}", hull(P3([(168, 148, 0.02 * s), (214, 164, 0.052 * s), (212, 196, 0.055 * s), (172, 214, 0.058 * s), (140, 236, 0.040 * s), (118, 230, 0.026 * s), (142, 178, 0.040 * s), (176, 176, 0.082 * s), (188, 196, 0.076 * s), (150, 212, 0.062 * s), (206, 178, 0.0), (124, 238, 0.0), (134, 178, 0.0)]), merge=2), "head", ICE)
    ice("bridge", [(158, 150, 0.022), (158, 150, -0.022), (176, 140, 0.02), (176, 140, -0.02), (118, 206, 0.020), (118, 206, -0.020), (110, 226, 0.018), (110, 226, -0.018), (124, 240, 0.024), (124, 240, -0.024), (142, 196, 0.036), (142, 196, -0.036), (130, 180, 0.0)]); [J(f"nostril{s}", ell(at(122, 224, 0.031 * s), (6 * Q, 5 * Q, 7 * Q), sub=3), "head", NOSE, "skin") for s in (1, -1)]
    shard("horn", 168, 156, 196, 14, 0.0, 22, "head", 0.0, 0.3); shard("earN", 196, 160, 180, 114, 0.050, 18, "head", 0.018); shard("earF", 142, 160, 120, 118, -0.045, 17, "head", -0.018); J("earNi", hull(P3([(186, 152, 0.082), (176, 146, 0.074), (180, 124, 0.080), (192, 158, 0.07), (184, 146, 0.090)]), merge=1), "head", NOSE, "shell"); J("earFi", hull(P3([(146, 156, -0.012), (134, 154, -0.012), (124, 128, -0.034), (138, 150, 0.0)]), merge=1), "head", NOSE, "shell")
    for i, (x, y, u, v, d, w, e) in enumerate(((206, 156, 278, 108, 0.012, 22, 0.02), (212, 170, 268, 124, -0.02, 18, -0.03), (214, 178, 264, 170, 0.022, 17, 0.03), (218, 190, 252, 186, 0.0, 15, 0.0), (218, 200, 250, 204, 0.02, 14, 0.02), (200, 150, 232, 106, -0.03, 15, -0.03), (222, 208, 244, 224, -0.01, 12, 0.0))): shard(f"mane{i}", x, y, u, v, d, w, "head", e, i)
    # legs and their crowns
    limb("L", [(236, 336, 0.07), (238, 390, 0.082), (232, 440, 0.088), (228, 500, 0.09)], [56, 32, 22, 24], "legL", COAT); limb("R", [(200, 340, -0.06), (160, 366, -0.07), (126, 380, -0.075)], [48, 32, 20], "legR", COAT); limb("hL", [(372, 326, 0.065), (384, 390, 0.08), (394, 440, 0.082), (390, 490, 0.082)], [58, 40, 25, 24], "hindL", COAT); limb("hR", [(340, 340, -0.07), (326, 400, -0.085), (330, 440, -0.09), (322, 476, -0.09)], [52, 34, 23, 22], "hindR", COAT)
    for t, x, y0, y1, w, d, bn, m in (("L", 218, 446, 546, 40, 0.09, "legL", 420), ("hL", 390, 444, 512, 38, 0.082, "hindL", 400), ("hR", 322, 434, 492, 36, -0.09, "hindR", 400)):
        ice(f"block{t}", [(x + math.cos(a) * w * f, y, d + math.sin(a) * w * f * Q) for y, f in ((y1, 0.94), (y1 - 14, 1.0), (y0 + 20, 0.72)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], bn)
        for i in range(7): a = i * 2 * math.pi / 7 + 0.35; shard(f"crown{t}{i}", x + math.cos(a) * w * 0.70, y1 - 14, x + math.cos(a) * w * 0.86, y0 - (26 if i % 2 else 2) - (18 if i == 1 else 0), d + math.sin(a) * w * 0.72 * Q, 15, bn, math.sin(a) * 0.016, i)
    ice("cuffL", [(x, y, 0.088 + z) for x, y, z in ((210, 400, 0.03), (258, 404, 0.03), (214, 398, -0.04), (256, 404, -0.04), (226, 386, 0.052), (206, 450, 0.042), (250, 450, 0.042), (210, 452, -0.045), (248, 452, -0.045), (230, 440, 0.058))], "legL"); shard("cuffLs", 236, 410, 232, 368, 0.135, 13, "legL", -0.005)
    ice("kneeR", [(110, 366, -0.075), (124, 354, -0.045), (124, 354, -0.11), (156, 356, -0.05), (156, 356, -0.10), (150, 402, -0.04), (150, 402, -0.115), (120, 398, -0.04), (120, 398, -0.115)], "legR"); ice("shinR", [(118, 390, -0.05), (118, 390, -0.10), (152, 384, -0.045), (152, 384, -0.105), (192, 436, -0.045), (192, 436, -0.105), (150, 456, -0.045), (150, 456, -0.105), (156, 424, -0.028)], "legR"); [shard(f"hoofR{i}", x, y, u, v, z, w, "legR", e, i) for i, (x, y, u, v, z, w, e) in enumerate(((180, 446, 112, 432, -0.05, 17, 0.02), (184, 452, 116, 462, -0.075, 19, 0.01), (180, 460, 128, 494, -0.06, 17, 0.02), (170, 440, 122, 414, -0.09, 15, -0.01), (186, 456, 134, 486, -0.10, 16, -0.02)))]
    ice("fetR", [(156, 432, -0.045), (156, 432, -0.105), (196, 432, -0.05), (196, 432, -0.10), (206, 456, -0.075), (190, 474, -0.05), (190, 474, -0.10), (160, 474, -0.05), (160, 474, -0.10)], "legR")
    # the chain of a tail
    J("tailr", T([(388, 268, 0.0), (404, 252, 0.0), (430, 256, 0.0)], [15, 9, 8], 20), "tail", ICE, "shell")
    for i, (x, y, u, v, w) in enumerate(((416, 250, 456, 274, 13), (432, 268, 402, 292, 13), (440, 274, 450, 318, 16), (434, 300, 420, 330, 14), (444, 306, 456, 336, 11), (430, 322, 432, 366, 13))): shard(f"link{i}", x + 4, y, u + 8, v, 0.014 * (-1) ** i, w * 1.35, "tail", 0.0, i)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(lambda P: 0.55 * smoothstep(338, 372, X(P)[:, 1]), COATDK, on=["body"]); b.paint(lambda P: 0.4 * smoothstep(0.0, -0.10, dep(P)), COATDK, on=["limbR", "limbhR"])
    if own: own(k, b, T, J)
    b.build(voxel=0.0072, smooth=5, band=0.0032, wband=0.036)
    EYE = [(-0.95, -0.35), (-0.3, 0.35), (0.6, 0.6), (0.95, 0.2), (0.4, -0.45), (-0.4, -0.6)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot((u + 0.1) / 0.4, v / 0.7) < 1] = srgb("#6C86C8"); return c
    L_.eyes(b, k, B, [(at(172, 182, 0.0), N * 0.93 - E * 0.3 + UP * 0.12), (at(172, 182, 0.0), -N * 0.93 - E * 0.3 + UP * 0.12)], (0.034, 0.025), EYE, look, ICE, rimwide=1.0, cut=(0.2, 0.25), shut=0.9, lw=0.2); k.export(out)


if __name__ == "__main__":
    glastrier(*args())
