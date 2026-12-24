# Lumineon sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/lumineon.py -- <the export's Lumineon.glb> <out.glb>
#
# Grown from finneon.py (its frame, its colours, its eye). From the references: a deep round fish like a coin on its edge,
# midnight blue, with a pale face that comes to a small snout and one pale ring round its middle; a tall pink eye under a
# heavy pale lid; two great wings that open from its back like a butterfly's, each a broad sail with a ragged pale border
# and a long pale lobe curling out at its tip, a lesser lobe under each; a paddle of a tail with a pink spot on either
# face; two-lobed pale fins under its belly and a pale paddle hanging from each side (the female's is the longer).
# The wings are traced in the 3D picture's own pixels, each one mesh whose pale border is a colour of its own points; the whole is yawed as Finneon is, so that both of the game's
# cameras see a wing broad.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from sculptkit import Kit, inside, smoothstep, srgb, unit, spline, outward, sibling, args

fi = sibling("finneon")
Swim, Vane, loft, pad, ramp, smile, round_px, eyes_of, so = fi.Swim, fi.Vane, fi.loft, fi.pad, fi.ramp, fi.smile, fi.round_px, fi.eyes_of, fi.so
eased = sibling("mephitarch").eased
NAVY, NAVY2, SKY, SKY2, SKY3, PINK, PINK2, INK = fi.NAVY, fi.NAVY2, fi.SKY, fi.SKY2, fi.SKY3, fi.PINK, fi.PINK2, fi.INK

C, S = np.array([0, 0, 0.256]), 0.00113
ROWS = [(-0.152, -0.0225, 0.007, 0.008), (-0.145, -0.022, 0.0185, 0.019), (-0.126, -0.0165, 0.044, 0.036), (-0.095, -0.0075, 0.076, 0.053), (-0.05, 0.0, 0.101, 0.0645), (0.0, 0.0, 0.1095, 0.067), (0.05, 0.0, 0.1, 0.061), (0.092, 0.001, 0.075, 0.047), (0.121, 0.003, 0.045, 0.03), (0.139, 0.005, 0.017, 0.014)]

open_ = lambda P, per=5: [tuple(q[:2]) for q in spline([(x, y, 0) for x, y in P], per=per)]
# one wing in the picture's pixels: its outline (sail, tip lobe and the lesser lobe under it), and where its pale border begins
LEAD = [(228, 318), (214, 290), (202, 254), (199, 222), (206, 196), (220, 168), (244, 138), (272, 116), (302, 98), (330, 86), (358, 77)]
TIP = [(358, 77), (386, 73), (414, 77), (437, 90), (449, 107), (447, 121), (434, 128), (417, 122), (396, 109), (376, 101), (361, 108)]
TRAIL = [(361, 108), (350, 130), (346, 158), (350, 185), (357, 213), (358, 236), (350, 256), (330, 269), (309, 276)]
LOBE = [(309, 276), (318, 296), (323, 320), (321, 343), (311, 366), (290, 380), (262, 383), (240, 374), (228, 348), (228, 318)]
JAG = [(249, 331), (243, 319), (243, 306), (252, 295), (267, 300), (267, 309), (271, 307), (267, 287), (274, 284), (271, 270), (279, 268), (269, 242), (280, 235), (292, 243), (317, 253), (321, 241), (319, 221), (306, 216), (303, 195), (313, 191), (317, 180), (314, 169), (307, 166), (307, 157), (313, 146), (314, 136), (325, 122), (321, 117), (325, 100), (331, 96), (330, 86)]
UNDER = [(249, 331), (262, 339), (276, 341), (291, 330), (296, 308), (298, 290), (309, 276)]                         # the foot of the sail's border, over the lesser lobe
LOBE_JAG = [(228, 361), (238, 360), (250, 350), (259, 360), (269, 367), (275, 358), (286, 357), (290, 367), (297, 365), (293, 354), (305, 351), (307, 340), (300, 340), (302, 318), (301, 299), (309, 276)]


def within(P, poly):
    """Which places lie in a polygon."""
    P, Q = np.asarray(P, float), np.array(poly, float); I = np.zeros(len(P), bool)
    for a, c in zip(Q, np.roll(Q, -1, 0)):
        y = (a[1] > P[:, 1]) != (c[1] > P[:, 1]); I ^= y & (P[:, 0] < (c[0] - a[0]) * (P[:, 1] - a[1]) / (c[1] - a[1] if c[1] != a[1] else 1e-9) + a[0])
    return I


def far_from(P, L):
    """How far each place is from an open line."""
    a, d = np.array(L[:-1], float), np.diff(np.array(L, float), axis=0); w = np.clip(((P[:, None] - a[None]) * d[None]).sum(2) / np.maximum((d * d).sum(1), 1e-9), 0, 1)
    return np.sqrt(((P[:, None] - a[None] - w[..., None] * d[None]) ** 2).sum(2)).min(1)


def beside(L, d):
    """A line moved d to its side, corners and all."""
    L = np.array(L, float); t = np.diff(L, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); n = np.stack([t[:, 1], -t[:, 0]], 1); m = np.vstack([n[:1], n[:-1] + n[1:], n[-1:]])
    m /= np.linalg.norm(m, axis=1, keepdims=True); k = np.minimum(1 / np.maximum((m * np.vstack([n[:1], n])).sum(1), 0.4), 1.8); return L + m * (k * d)[:, None]


def wings(b):
    """Each wing is one closed cushion of flesh: its places are its outline's, a net's, and two rows either side of the
    ragged line where the pale begins, so that the border is a colour of its own points on both faces."""
    q = math.radians(25); f = Vane(b, "wing", "fin{s}", (0.052, 0.058, C[2] + 0.027), (235, 285), (math.sin(q), math.cos(q), 0), (0.62, 0, 1), S * 0.95, cup=0.5)
    O = np.array(open_(LEAD) + open_(TIP)[1:] + open_(TRAIL)[1:] + open_(LOBE)[1:-1]); seams = [JAG, UNDER, LOBE_JAG]
    pale = [JAG + [(340, 40), (480, 30), (480, 140), (380, 150), (380, 285), (309, 276)] + UNDER[::-1][1:-1], LOBE_JAG + [(340, 276), (340, 400), (200, 400), (200, 361)]]
    rows = [beside(L, d) for L in seams for d in (-0.75, 0.75)]; X, Y = np.meshgrid(np.arange(196, 456, 7.5), np.arange(66, 390, 7.5)); X = X + (np.arange(X.shape[0]) % 2)[:, None] * 3.75; G = np.stack([X.ravel(), Y.ravel()], 1)
    rim = np.vstack([O, O[:1]]); G = G[within(G, O) & (far_from(G, rim) > 4.5) & np.all([far_from(G, L) > 3.2 for L in seams], 0)]
    V, E = [Vector(p) for p in np.vstack([O] + rows + [G]).tolist()], [(i, (i + 1) % len(O)) for i in range(len(O))]; at = len(O)
    for L in rows:
        E += [(at + i, at + i + 1) for i in range(len(L) - 1)]; at += len(L)
    P, _, T, *_ = delaunay_2d_cdt(V, E, [], 0, 1e-4); P = np.array([tuple(p) for p in P]); T = [t for t in T if within([P[list(t)].mean(0)], O)[0] and abs(np.cross(np.append(P[t[1]] - P[t[0]], 0), np.append(P[t[2]] - P[t[0]], 0))[2]) > 1e-3]
    use = sorted({i for t in T for i in t}); new = {i: j for j, i in enumerate(use)}; P = P[use]; T = [[new[i] for i in t] for t in T]; n = len(P)
    away = far_from(P, rim); h = 0.0026 + 0.0042 * np.sqrt(np.clip(away / 20, 0, 1) * (2 - np.clip(away / 20, 0, 1)))                    # a rounded edge and an even middle
    ends = {}
    for t in T:
        for i, j in zip(t, t[1:] + t[:1]):
            ends[(i, j)] = ends.get((i, j), 0) + 1
    F = [list(t) for t in T] + [[i + n for i in t[::-1]] for t in T] + [[j, i, i + n, j + n] for i, j in ends if (j, i) not in ends]
    m = within(P, pale[0]) | within(P, pale[1]); near = np.minimum(far_from(P, JAG), far_from(P, LOBE_JAG)); k = smoothstep(0, 70, near)[:, None]; C_ = np.where(m[:, None], srgb(SKY) * (1 - k) + srgb(SKY2) * k, srgb(NAVY) * (1 - k) + srgb(NAVY2) * k)
    f._add("one", outward((np.vstack([f.at(P[:, 0], P[:, 1], h), f.at(P[:, 0], P[:, 1], -h)]), F)), np.vstack([C_, C_]))


def tail(b):
    q = math.radians(66); f = Vane(b, "tail", "tailFin", (0.0, 0.118, C[2] + 0.002), (243, 330), (math.sin(q), math.cos(q), 0), (0, 0, 1), S * 1.12, mirror=False)
    f.shape([(228, 322), (290, 308), (318, 296), (333, 283), (350, 264), (370, 252), (388, 250), (399, 260), (399, 276), (386, 292), (366, 306), (342, 317), (316, 325), (285, 330), (228, 334)], 0.015, (NAVY, NAVY2), edge=20, bulge=0.0055)
    f.shape(round_px((366, 268), 20, 10.5, turn=36), 0.0295, (PINK, PINK2), smooth=False)


def lumineon(src, out, paddle=1.0):
    """paddle: how long the pale fin at each side is, against the male's."""
    k = Kit(src, coat="scales"); b = Swim(k, C, yaw=22)
    b.add("fish", (lambda s: (s[0] + (0, 0, C[2]), s[1]))(loft(ROWS, seg=32)), NAVY, "body")
    z = lambda P: P[:, 2] - C[2]
    b.paint(lambda P: 0.7 * inside(np.hypot((P[:, 1] + 0.045) / 0.055, (z(P) - 0.045) / 0.045) - 0.55, 0.45), NAVY2)
    face = lambda P: P[:, 1] + 0.079 + 4.2 * z(P) ** 2
    b.paint(lambda P: inside(face(P), 0.0028), SKY); b.paint(lambda P: 0.75 * inside(face(P), 0.0028) * smoothstep(-0.03, 0.02, z(P)), SKY2); b.paint(lambda P: 0.5 * inside(face(P), 0.0028) * smoothstep(-0.02, -0.07, z(P)), SKY3)
    ring = lambda P: inside(np.abs(P[:, 1] + 0.004 + 1.3 * z(P) ** 2) - 0.0098, 0.0028)
    b.paint(ring, SKY); b.paint(lambda P: 0.75 * ring(P) * smoothstep(-0.04, 0.04, z(P)), SKY2)
    tree = b.skin(0.0048, 4)
    smile(b, "mouth", tree, [(-0.0205, 0.2185), (-0.012, 0.2145), (0.0, 0.2128), (0.012, 0.2145), (0.0215, 0.219)], 0.0046, INK)
    wings(b); tail(b)
    # the belly's fins, two round lobes a side, and the paddle that hangs from each flank
    for i, (e, r) in enumerate((((0.031, -0.043, 0.094), 0.0215), ((0.036, 0.024, 0.092), 0.0215))):
        shape, u = pad((0.018, -0.012 + 0.006 * i, 0.158), e, r, 0.009, (0.9, -0.42, 0.0), most=0.66)
        b.add(f"low{i}", shape, None, "fin2{s}", tint=ramp(u, [(0, SKY3), (0.6, SKY), (1, SKY2)]), fuse=False, mirror=True, surface="skin")
    a = np.array([0.05, 0.062, 0.198]); shape, u = pad(a, a + np.array([0.036, 0.052, -0.072]) * paddle, 0.0165 * (1 + 0.12 * (paddle - 1)), 0.0085, (0.8, -0.5, 0.1), most=0.68)
    b.add("paddle", shape, None, "fin2{s}", tint=ramp(u, [(0, SKY), (0.7, SKY2), (1, SKY2)]), fuse=False, mirror=True, surface="skin")
    def weigh(P, W, bi):
        y = b.back(P)[:, 1]; W[:] = 0; h, t = smoothstep(-0.015, -0.06, y), 0.6 * smoothstep(0.08, 0.14, y)
        W[:, bi["head"]], W[:, bi["tail"]], W[:, bi["body"]] = h, t, 1 - h - t
        return W
    k.weigh = weigh; ob = b.build(voxel=0.0048, smooth=4, band=0.004)
    for bone, share in (("tailFin", 0.4), ("finR", 0.2), ("finL", 0.2)):                                # the paddle and the wings swing by a share: it would cross before a wing, they would leave the cell
        eased(ob, bone, "body", share)
    O = so.oval(1, 1); lid = [(math.cos(t), math.sin(t)) for t in np.linspace(0.06, math.pi - 0.06, 18)]
    eyes_of(b, tree, (0.0555, -0.069, 0.2515), (0.93, -0.36, 0.0), (0.0225, 0.0365), O, [(None, lambda u, v: ramp((v + 1) / 2, [(0, "#FF86CC"), (0.4, PINK), (1, "#E8459A")]), None), (so.oval(0.47, 0.72, (0.02, 0.0)), INK, None), (so.oval(0.25, 0.22, (-0.27, -0.08)), "#FFFFFF", None), ([(-1, 0.02), (1, 0.02)] + lid, INK, None), ([(-1, 0.13), (1, 0.13)] + lid[1:-1], SKY2, None)],
            INK, brow=(0.3, 0.4), line=0.27, fine=0.014, rim=1.09, shut=PINK2, base=0.004)
    k.export(out)


if __name__ == "__main__":
    lumineon(*args())
