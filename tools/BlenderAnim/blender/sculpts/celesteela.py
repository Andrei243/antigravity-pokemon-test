# Celesteela sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/celesteela.py -- <the export's Celesteela.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a lady of the moon who is also
# the launching pad. A hooded cloak, grey-green without and deep teal within, stands open on a gown of leaves laid over one another,
# each layer paler than the last, parted before a white wicker core; a neck like a bamboo cane and a head no bigger than a
# lantern; and beside her, joined to nothing, the two great bamboo rockets that are her arms, each ending in a ring of engines.
#
# gown(...) serves pheromosa.py too: a leaf of a skirt, part of a turn round an upright axis, with an inside and an outside; turned(...) is
# a thing off a lathe on any axis.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
from sculptkit import outward
SAGE, SAGEDK, SAGELT, DEEP, DEEPDK, TEAL, TEALLT, GREEN, MINT, LIME, LIMEDK, WHITE, LINE, PIPE, PIPELT, GOLD, GOLDLT = "#86A396", "#5C776C", "#AECABC", "#0F4A4A", "#062C30", "#38BCA8", "#7CE6D4", "#6CCB92", "#A4E4BC", "#CDE88C", "#94A850", "#F2F6F0", "#A8D8BC", "#1C4030", "#34604A", "#D8B444", "#F6E48C"
q = 0.00233


def gown(V, n, bone, x, prof, a0, a1, outer, inner, thick=2.4, deep=0.92, seg=48, look=None, d=0.0, drop=None):
    """prof: (y, radius) down the skirt; a0 to a1 degrees round from the viewer, to the picture's right."""
    A = np.radians(np.linspace(a0, a1, seg)); W, C, m = [], [], len(prof)
    for s, c in ((1, outer), (-1, inner)):
        for y, r in prof:
            f_ = (y - prof[0][0]) / (prof[-1][0] - prof[0][0])
            for a in A:
                o = V.at(x, y + (drop(math.degrees(a)) * f_ if drop else 0.0), d); rr = max(r + s * thick * 0.5, 0.4) * V.q; W.append(o + rr * (deep * math.cos(a) * V.N + math.sin(a) * V.m * V.E)); C.append(look(math.degrees(a), y, s) if look else srgb(c))
    F = [(i * seg + j, i * seg + j + 1, (i + 1) * seg + j + 1, (i + 1) * seg + j) for i in range(m - 1) for j in range(seg - 1)]; h = m * seg; F += [tuple(h + v for v in f[::-1]) for f in F]
    F += [(j + 1, j, h + j, h + j + 1) for j in range(seg - 1)] + [((m - 1) * seg + j, (m - 1) * seg + j + 1, h + (m - 1) * seg + j + 1, h + (m - 1) * seg + j) for j in range(seg - 1)] + [(i * seg, (i + 1) * seg, h + (i + 1) * seg, h + i * seg) for i in range(m - 1)] + [((i + 1) * seg + seg - 1, i * seg + seg - 1, h + i * seg + seg - 1, h + (i + 1) * seg + seg - 1) for i in range(m - 1)]
    V.b.add(n, outward((np.array(W), [list(f) for f in F])), None, bone, tint=np.array(C), fuse=False, surface="leaf")


def turned(V, n, bone, p, u, prof, colour, seg=18, surface="shell"):
    """prof: (way along u, radius) in pixels, from p; the first and the last close it."""
    p, u = np.array(p, float), np.array(u, float); u /= np.linalg.norm(u); o = V.at(*p); w = V.at(*(p + u * 3)) - V.at(*(p - u * 3)); w /= np.linalg.norm(w); e = np.cross(w, V.N * 0.9 + V.E * 0.4); e /= np.linalg.norm(e); g = np.cross(w, e); W = []
    for h, r in prof:
        W += [V.at(*(p + u * h)) + V.q * r * (e * math.cos(t) + g * math.sin(t)) for t in np.linspace(0, 2 * math.pi, seg, endpoint=False)]
    m = len(prof); V.b.add(n, outward((np.array(W), [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(m - 1) for j in range(seg)] + [[j for j in range(seg)][::-1], [(m - 1) * seg + j for j in range(seg)]])), colour, bone, fuse=False, surface=surface)


def fine_(prof, n=16):
    y = np.linspace(prof[0][0], prof[-1][0], n); return [(float(t), float(np.interp(t, [p[0] for p in prof], [p[1] for p in prof]))) for t in y]


def celesteela(src, out):
    k = Kit(src, coat="shell"); b = lx.Beast(k); V = sibling("frogadier").pressed(160, 340, 0.88)(b, q, 256, 497, slope=0.0); c = 256
    V.flesh("core", "body", [(c, 312, 0, 30), (c, 350, 0, 38), (c, 400, 0, 42), (c, 444, 0, 42)], WHITE, seg=30)
    mix = lambda A, B, t: srgb(A) * (1 - t) + srgb(B) * t
    cloak = fine_([(184, 9), (200, 17), (230, 34), (270, 56), (310, 74), (345, 87), (374, 92)], 20)
    gown(V, "cloak", "body", c, cloak, 58, 306, SAGE, DEEP, 3.4, seg=60, look=lambda a, y, s: srgb(TEAL) if a < 63 or a > 301 or y > 369 else (mix(SAGE, SAGEDK, smoothstep(230, 372, y) * 0.5) if s > 0 else mix(DEEP, DEEPDK, 0.4)))
    gown(V, "lapel", "body", c, fine_([(196, 18), (240, 42), (300, 74), (360, 97)], 14), 282, 316, SAGELT, DEEP, 3.0, seg=16, look=lambda a, y, s: srgb(TEAL) if a > 313 or a < 285 or y > 354 else (srgb(TEALLT) if abs(a - 299) < 1.4 else srgb(SAGE)) if s > 0 else srgb(DEEP))
    ribs = lambda a, y, s: (srgb(LINE) if abs((a / 15.0) % 1 - 0.5) < 0.10 or y > 393 else mix(SAGELT, SAGE, smoothstep(290, 396, y))) if s > 0 else srgb(SAGEDK)
    gown(V, "leaf0", "body", c, fine_([(284, 30), (306, 48), (340, 68), (372, 79), (398, 84)], 16), 36, 366, SAGE, SAGEDK, 2.6, seg=110, look=ribs, drop=lambda a: 24 * math.exp(-((a - 350) / 34) ** 2) + 12 * math.exp(-((a - 40) / 26) ** 2) - 8)
    for i, (n, P, a0, c0, c1) in enumerate((("leaf1", [(330, 58), (372, 74), (426, 82)], 33, GREEN, "#4AA470"), ("leaf2", [(360, 66), (410, 78), (454, 85)], 30, MINT, "#74B890"), ("leaf3", [(390, 70), (440, 80), (480, 88)], 26, LIME, LIMEDK))):
        gown(V, n, "body", c, fine_(P, 9), a0, 371 + i * 2, c0, c1, 2.4, seg=56, drop=lambda a: 20 * math.exp(-((a - 362) / 40) ** 2) + 14 * math.exp(-((a - 28) / 24) ** 2) - 5, look=lambda a, y, s, c0=c0, c1=c1, y1=P[-1][0]: (mix(c1, c0, smoothstep(y1 - 60, y1 - 8, y)) if s > 0 else srgb(c1)))
    turned(V, "hem", "body", (c, 280, 0), (0, 1, 0), [(5, 24), (0, 27), (0, 32), (5, 33), (9, 30)], TEAL, 28); turned(V, "well", "body", (c, 284.5, 0), (0, 1, 0), [(0, 26), (3, 26)], DEEPDK, 28, "skin"); turned(V, "belt", "body", (c, 440, 0), (0, 1, 0), [(0, 40), (0, 45), (8, 46), (8, 38)], TEAL, 28)
    V.roll("cane", "head", [(c, 292, 2, 8), (c, 280, 2, 5), (c, 260, 2, 3.6), (c, 256, 2, 5.4), (c, 252, 2, 3.6), (c, 230, 2, 3.2), (c, 226, 2, 5), (c, 222, 2, 3.2), (c, 200, 3, 3.4), (c, 192, 4, 6), (c, 184, 4, 7)], WHITE, seg=14, per=4, surface="shell"); V.flesh("headb", "head", [(c, 190, 0, 9), (c, 182, 0, 10.5), (c, 168, 0, 11), (c, 157, 0, 10)], SAGE, seg=22); V.roll("spire", "head", [(c, 158, 0, 7), (c, 152, 0, 6.4), (c, 138, 0, 5.4), (c, 112, 0, 3.4), (c, 84, 0, 0.8)], WHITE, seg=14, surface="shell"); V.roll("spiret", "head", [(c, 106, 0, 3.4), (c, 94, 0, 2.2), (c, 82, 0, 0.8)], "#8CDCA8", seg=12, surface="shell")
    for i, (x, y, d) in enumerate(((226, 160, 6), (286, 160, 6), (222, 194, 10), (292, 196, 10))):
        s = 1 if x > c else -1; V.leaf(f"pin{i}", "head", [(c + s * 9, 172 if i < 2 else 182, 4, 1.4), ((c + s * 9 + x) / 2, (172 + y) / 2 if i < 2 else (182 + y) / 2, 5, 2.4 if i < 2 else 1.4), (x, y, d, 0.8)], WHITE, 0.8, seg=8, surface="shell")
    def engine(n, bone, p, u, L, r):
        """A pipe from p along u with a bright ring and a gold mouth."""
        turned(V, n, bone, p, u, [(0, r * 0.9), (0, r * 1.15), (L * 0.3, r * 1.15), (L * 0.36, r), (L, r)], PIPE, 14); turned(V, n + "r", bone, p, u, [(L - 1, r * 0.8), (L - 1, r * 1.18), (L + 4, r * 1.18), (L + 4, r * 0.86), (L + 2, r * 0.84)], TEAL, 14); turned(V, n + "g", bone, p, u, [(L, r * 0.84), (L + 2.4, r * 0.84)], GOLD, 14, "glow")
    for i, (x, d) in enumerate(((228, 18), (256, 30), (284, 18), (236, -20), (276, -20), (256, -4))):
        engine(f"pipe{i}", "body", (x, 446, d), (0, 1, 0), 40 + (4 if i % 2 else 0), 9)
    def rocket(t, bone, L, bands, u):
        s = -1 if t == "L" else 1; V.roll("tube" + t, bone, L, SAGE, seg=30, per=8, surface="shell"); A = np.array(L, float); u = np.array(u, float); u /= np.linalg.norm(u); side = np.array((-u[1], u[0], 0.0))
        for i, (f, r) in enumerate(bands):
            p = A[0, :3] + (A[-1, :3] - A[0, :3]) * f; turned(V, f"band{t}{i}", bone, p, u, [(-3.4, r * 0.96), (-3.0, r * 1.10), (3.0, r * 1.10), (3.4, r * 0.96)], WHITE if i < len(bands) - 1 else TEAL, 28)
        e = A[-1, :3]; r = A[-1, 3]; V.roll("skirt" + t, bone, [(*(e - u * 4), r), (*(e + u * 14), r * 1.18), (*(e + u * 34), r * 1.52), (*(e + u * 40), r * 1.42)], SAGE, seg=30, surface="shell"); V.lump("base" + t, bone, *(e + u * 40), (r * 1.42, r * 1.30, r * 1.36), PIPE, 0, sub=4, surface="shell"); V.lump("sun" + t, bone, *(e + u * (40 + r * 0.98)), (r * 0.52, r * 0.50, r * 0.52), GOLD, 0, sub=3, surface="glow")
        for i in range(7):
            a = 2 * math.pi * i / 7 + 0.3; w = side * math.cos(a) + np.array((0, 0, 1.0)) * math.sin(a); engine(f"jet{t}{i}", bone, e + u * 40 + w * r * 1.04, u + w * 0.30, 42, 8.4)
        for i in range(5):
            a = 2 * math.pi * i / 5; w = side * math.cos(a) + np.array((0, 0, 1.0)) * math.sin(a); p = e + u * 20 + w * r * 1.1; V.leaf(f"fin{t}{i}", bone, [(*(e - u * 6 + w * r * 0.9), 5), (*(p + w * 8), 13), (*(e + u * 30 + w * r * 1.98), 7), (*(e + u * 38 + w * r * 2.2), 1)], TEAL, 0.22, seg=8, surface="shell")
    rocket("L", "armL", [(216, 108, 4, 2), (212, 122, 4, 9), (203, 146, 4, 19), (190, 176, 4, 25), (176, 208, 4, 25.5), (146, 270, 4, 27), (118, 326, 4, 29)], ((0.46, 25.5), (0.70, 27), (0.83, 28), (0.98, 29.5)), (-54, 116, 0)); rocket("R", "armR", [(300, 150, 4, 23), (314, 178, 4, 24.5), (340, 230, 4, 25.5), (372, 292, 4, 27), (398, 346, 4, 29)], ((0.44, 25.5), (0.68, 27), (0.82, 28), (0.98, 29.5)), (56, 116, 0))
    V.lump("mouthR", "armR", 298, 147, 6, (15, 35, 24), TEAL, -24, sub=4, surface="shell"); V.lump("glowR", "armR", 296, 145, 14, (10.5, 27, 19), GOLD, -24, sub=4, surface="glow"); V.lump("glowR1", "armR", 296, 146, 22, (6, 15, 13), GOLDLT, -24, sub=3, surface="glow"); V.leaf("twig", "armL", [(130, 264, 14, 2.4), (133, 238, 12, 1.8), (135, 212, 10, 0.8)], SAGELT, 0.8, seg=8, surface="shell")
    head = b.skin(0.0100, 4); core = head; W_ = []
    for y in range(350, 440, 22):
        W_ += [(line((c - 34, y), (c, y + 4), (c + 34, y), w=1.5), LINE)]
    for x in range(-40, 41, 16):
        W_ += [(line((c + x - 8, 346), (c + x + 8, 392), (c + x - 8, 438), w=1.5), LINE)]
    V.marks("wicker", "body", core, W_, d=120, lift=1.6, fine=9)
    b.build(voxel=0.0110, smooth=3, band=0.004, wband=0.03)
    hy.gaze(b, head, eyes_at(V, head, ((c + 4.6, 170, 0.35), (c - 4.6, 170, -0.35))), (4.0 * q, 4.6 * q), so.oval(1.0, 1.0), [(None, TEALLT, "#2A8C80"), (so.oval(0.5, 0.5, (0, 0)), "#E8FFFA", "#7CD8C8")], DEEP, brow=(0.05, 0.6), rim=1.16, line=0.5, fine=0.0052, base=0.0018)
    k.export(out)


if __name__ == "__main__":
    celesteela(*args())
