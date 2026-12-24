# Steelix (No. 208) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/steelix.py -- <the export's Steelix.glb> <out.glb>
# From its two pictures: a serpent of steel that rears up in one great curve. A head as long as half of it: a lower jaw like the
# hull of a ship, its ridge run up from the prow to the hinge, a low brow over a long red eye, a crest, square teeth; behind it
# links of cut rock, each apart from the next, the second and the fifth with two long blunt spikes; a point of a tail.
# Laid out in the 3D picture's own pixels on the plane the front camera sees (lugia.py's Board), the head come round to it.
# steelix(src, out, points=2): the points on the jaw's ridge under the eye; the female has one (steelixf.py).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, inside, smoothstep, unit, srgb, spline, outward, args, sibling

lu = sibling("lugia"); nk = sibling("nidoking"); ramp = nk.ramp
STEEL, STEELLT, STEELDK, SEAM, TOOTH, INK, GUM = "#96A6C0", "#B4C2D8", "#66748E", "#4B566C", "#E6E8EA", "#15161B", "#2A2E3A"
B = lu.Board(276, 462, 0.00212, 0.012); Q = B.q; TURN = 0.62
HEAD = "seg6"           # the attack clips add up every joint's turn, which threw so great a head right over: it hangs half way up
AX = unit(*(-B.E + TURN * B.N)); SIDE = unit(*np.cross(AX, (0, 0, 1.0))); SIDE = SIDE * np.sign(SIDE @ B.N); FORE = float(AX @ -B.E); O = B.at(300, 0, 0.02) * (1, 1, 0)


def hd(X, Y, w=0.0):
    """A place on the head by the pixels its middle plane has in the picture, and w to its side."""
    return O + AX * ((300 - X) * Q / FORE * 0.79) + SIDE * w + np.array([0, 0, (B.ground - Y) * Q + B.z0])


def cut(V, F, light=(0.15, -0.35, 0.92)):
    """A colour a flat face, by how it looks to the light from above."""
    C = np.zeros((len(V), 3)); l = unit(*light)
    for f in F:
        n = unit(*np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])); C[f] = ramp([n @ l], [(-0.75, STEELDK), (0.1, STEEL), (0.95, STEELLT)])[0]
    return C


def link(b, i, c, along, r, long, bone, sides=8, seed=0):
    """A boulder of steel cut into flat faces round the way the body runs."""
    c, a = np.array(c), unit(*along); x = unit(*np.cross(a, B.N + 0.1)); y = np.cross(a, x); R = np.random.RandomState(seed); P = []
    for t, k, tw in ((-1, 0.58, 0.0), (-0.55, 0.95, 0.5), (0.45, 1.0, 0.0), (1, 0.62, 0.5)):
        for j in range(sides):
            w = 2 * math.pi * (j + tw) / sides + R.uniform(-0.12, 0.12); q = r * k * (1 + R.uniform(-0.06, 0.06)); P.append(c + a * long * t + (x * math.cos(w) + y * math.sin(w)) * q)
    V, F = hull(P, merge=9); b.add(f"link{i}", (V, F), None, bone, tint=cut(V, F), fuse=False, surface="metal")


def spike(b, name, p, e, r0, r1, bone, sides=6):
    """A long blunt spike of steel out of a link."""
    p, e = np.array(p), np.array(e); d = unit(*(e - p)); x = unit(*np.cross(d, B.N + np.array([0, 0, 0.2]))); y = np.cross(d, x); w = np.linspace(0, 2 * math.pi, sides, endpoint=False) + 0.3
    V, F = hull([q + (x * math.cos(t) + y * math.sin(t)) * r for q, r in ((p, r0), (p + (e - p) * 0.35, r0 * 0.72), (e, r1)) for t in w], merge=5); b.add(name, (V, F), None, bone, tint=cut(V, F), fuse=False, surface="metal")


def add_links(b):
    # pixel, depth, radius and half length in pixels, the bone it hangs on
    K = [((322, 172, 0.0), 47, 38, "seg5"), ((368, 212, -0.055), 57, 45, "seg5"), ((424, 268, -0.085), 45, 38, "seg4"), ((452, 322, -0.05), 43, 34, "seg3"), ((447, 376, 0.02), 33, 21, "seg2"), ((426, 414, 0.075), 31, 22, "seg1"), ((388, 432, 0.12), 27, 21, "body")]
    P = [B.at(*c) for c, *_ in K]; ends = [hd(290, 150)] + P + [B.at(340, 440, 0.16)]
    for i, (c, r, l, bone) in enumerate(K):
        link(b, i, P[i], ends[i + 2] - ends[i], r * Q, l * Q, bone, seed=i + 3)
    T = [B.at(366, 428, 0.13), B.at(346, 434, 0.15), B.at(278, 460, 0.2)]; a = unit(*(T[2] - T[0])); x = unit(*np.cross(a, B.N)); y = np.cross(a, x); w = np.linspace(0, 2 * math.pi, 6, endpoint=False)
    V, F = hull([T[0] + (x * math.cos(t) + y * math.sin(t)) * 11 * Q for t in w] + [T[1] + (x * math.cos(t) + y * math.sin(t)) * 21 * Q for t in w] + [T[2] + (0, 0, 0.004)], merge=4); b.add("point", (V, F), None, "tail", tint=cut(V, F), fuse=False, surface="metal")
    for n, i, p, e, r0, r1 in (("a", 1, (392, 192, -0.07), (482, 118, -0.13), 27, 8), ("b", 1, (330, 236, 0.02), (262, 290, 0.13), 24, 7), ("c", 3, (470, 298, -0.07), (486, 240, -0.14), 19, 6), ("d", 3, (430, 336, 0.03), (394, 412, 0.17), 21, 7), ("e", 5, (414, 424, 0.12), (366, 458, 0.23), 13, 4), ("f", 5, (444, 402, 0.02), (484, 358, -0.08), 14, 4)):
        spike(b, "spike" + n, B.at(*p), B.at(*e), r0 * Q, r1 * Q, K[i][3])


def add_head(b, points):
    A = lambda n, s, c=STEEL, bone=HEAD: b.add(n, s, c, bone); S = lambda X, Y, w: [hd(X, Y, w), hd(X, Y, -w)]
    # the jaw, a hull: the ridge from the prow to the hinge, the keel under it
    A("hull", hull(S(10, 216, 0.004) + S(36, 196, 0.062) + S(80, 185, 0.12) + S(160, 169, 0.168) + S(244, 151, 0.182) + S(318, 135, 0.155) + S(44, 230, 0.036) + S(90, 240, 0.082) + S(170, 240, 0.112) + S(230, 222, 0.112) + S(284, 212, 0.09) + S(330, 176, 0.09), merge=2))
    # the skull, let down into it, the crest and the brows
    A("skull", hull(S(46, 176, 0.034) + S(46, 158, 0.036) + S(58, 134, 0.05) + S(92, 108, 0.076) + S(140, 88, 0.092) + S(204, 80, 0.092) + S(290, 113, 0.1) + S(318, 116, 0.11) + S(320, 142, 0.13) + S(200, 164, 0.138) + S(110, 184, 0.085), merge=2))
    A("crest", hull(S(186, 84, 0.07) + S(204, 62, 0.036) + S(244, 52, 0.034) + S(262, 82, 0.05) + S(292, 114, 0.075) + S(220, 110, 0.095), merge=2))
    for s, t in ((1, "R"), (-1, "L")):
        W = lambda X, Y, w: hd(X, Y, w * s); A("brow" + t, hull([W(66, 142, 0.05), W(74, 128, 0.066), W(100, 112, 0.092), W(146, 98, 0.114), W(180, 110, 0.124), W(150, 88, 0.092), W(96, 104, 0.07), W(176, 96, 0.1), W(146, 104, 0.105)], merge=2))
        for i, (X, Y, r) in enumerate(((101, 138, 27), (150, 125, 25))[:points]):
            A(f"tooth{t}{i}", hull([W(X - r, 183 - 0.12 * (X - 80) , 0.114 + 0.0005 * (X - 80)), W(X + r, 181 - 0.12 * (X - 80), 0.136 + 0.0005 * (X - 80)), W(X, Y, 0.108 + 0.0005 * (X - 80)), W(X - r * 0.8, 186 - 0.12 * (X - 80), 0.05), W(X + r * 0.8, 184 - 0.12 * (X - 80), 0.06), W(X + 3, Y + 8, 0.06)], merge=2))
        for i, (X, Y, w) in enumerate(((132, 246, 0.05), (188, 236, 0.06))):
            A(f"lug{t}{i}", hull([W(X + a * 20, Y + c * 8, w + e * 0.034) for a in (-1, 1) for c in (-1, 1) for e in (-1, 1)] + [W(X - 26, Y - 12, w)], merge=2))
    A("hinge", hull(S(286, 120, 0.12) + S(322, 118, 0.118) + S(325, 144, 0.15) + S(290, 152, 0.168) + S(282, 208, 0.1) + S(306, 172, 0.13), merge=2))


def add_mouth(b, tree):
    """Square teeth round the snout, dark between them, and the prow's two small fangs."""
    R = [(98, 0.0935), (84, 0.081), (70, 0.068), (57, 0.054), (47, 0.034), (43, 0.0)]; L = [hd(X, 0, w) for X, w in R] + [hd(X, 0, -w) for X, w in R[-2::-1]]; P = np.array(L)[:, :2]; P = np.array(spline([(*p, 0) for p in P], n=81))[:, :2]; mid = np.array(hd(110, 0))[:2]
    z = lambda t: (B.ground - np.interp(abs(t - 0.5) * 2, [0, 0.35, 1], [173, 175, 170])) * Q + B.z0
    def bar(t0, t1, lo, hi, out_, thick):
        V = []
        for t in (t0, (t0 + t1) / 2, t1):
            p = np.array([np.interp(t * 80, np.arange(81), P[:, i]) for i in (0, 1)]); n = p - mid; n /= np.linalg.norm(n); V += [np.array([*(p + n * (out_ + e)), z(t) + h]) for e in (0, -thick) for h in (lo, hi)]
        return hull(V, merge=4)
    for i in range(12):
        b.add(f"gum{i}", bar(i / 12, (i + 1) / 12, -0.024, 0.026, -0.004, 0.03), GUM, HEAD, fuse=False)
    for i in range(10):
        b.add(f"square{i}", bar((i + 0.08) / 10, (i + 0.92) / 10, -0.02, 0.0205, 0.0025, 0.02), TOOTH, HEAD, fuse=False, surface="shell")


EYE = [(-1.0, -0.78), (-0.3, 0.12), (0.2, 0.6), (0.8, 1.0), (1.0, 0.86), (0.66, -0.2), (0.0, -0.42), (-0.5, -0.6)]


def look(u, v):
    c = np.tile(srgb(INK), (len(u), 1)); c[u < 0.24 + 0.25 * v] = srgb("#EEF0F2"); c[u < -0.34 + 0.1 * v] = srgb("#D2242E"); return c


def steelix(src, out, points=2):
    k = Kit(src, coat="metal"); b = nk.Titan(k); b.hide = STEEL; add_links(b); add_head(b, points)
    ridge = lambda P: 0.0; b.paint(lambda P: 0.75 * smoothstep(0.0, 0.05, np.interp((P - O) @ AX, [-0.1, 0.0, 0.3, 0.62], [0.74, 0.705, 0.635, 0.55]) - P[:, 2]), STEELDK); b.paint(lambda P: 0.55 * smoothstep(0.72, 0.86, P[:, 2]), STEELLT)
    tree = nk.head_tree(b); add_mouth(b, tree)
    b.build(voxel=0.0078, smooth=2, band=0.005, wband=0.02)
    V, F, _ = k.surfaces[k.name]; T = BVHTree.FromPolygons(V.tolist(), F); E = []
    for s in (1, -1):
        n = unit(*(SIDE * s * 0.86 + AX * 0.42 + np.array([0, 0, 0.3]))); p = nk.hit(T, hd(112, 126, 0.08 * s) + n * 0.5, -n)[0]; E.append((p, n))
    nk.eyes5(b, k.name, E, (0.093, 0.041), EYE, look, STEEL, INK, rim=INK, rimwide=1.08, cut=(0.3, 0.5), shut=0.75, lw=0.2)
    k.export(out)


if __name__ == "__main__":
    steelix(*args())
