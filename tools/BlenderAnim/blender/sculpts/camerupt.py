# Camerupt (No. 323) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/camerupt.py -- <the export's Camerupt.glb> <out.glb>
# From its two pictures: a hill that chews. A barrel of orange fleece on four short pillars with two craters bedded in
# boulders on its back, three blue rings to a side, and hung low before it a pale long face, half asleep. The female's
# craters are the taller. In the picture's pixels (560) on latias.py's shortened Board, turned toward the viewer.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
FUR, FURLT, FURDK, STONE, STONELT, STONEDK, FACE, FACEDK, BLUE, HOOF, WHITE, INK = "#E87436", "#F8A266", "#A84A1C", "#B2AAA0", "#D2CAC0", "#7E766E", "#DCD4C8", "#A89E90", "#5AAEDC", "#5A585E", "#FAFAF8", "#17131A"
B = L_.Short(280, 548, 0.00178, 0.82); Q = B.q; at = lambda x, y, d: B.at(x, y, d - 0.61 * B.k * (x - B.X0) * B.q); E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def camerupt(src, out, female=False):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=FUR: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("trunk", T([(232, 372, 0.0), (300, 366, 0.0), (370, 368, 0.0), (430, 376, 0.0)], [100, 112, 110, 88], 48)); A("neck", T([(220, 384, 0.0), (168, 392, 0.0)], [84, 66], 36)); A("skull", ell(at(146, 372, 0.0), (68 * Q, 64 * Q, 62 * Q), sub=5), "head"); A("face", T([(144, 392, 0.01), (136, 430, 0.03), (128, 454, 0.045)], [66, 66, 54], 40), "head", FACE)
    for s, p, q in ((1, (184, 336, 0.045), (264, 372, 0.075)), (-1, (104, 330, -0.035), (40, 346, -0.07))):
        m = [(p[i] + q[i]) / 2 for i in range(3)]; m[1] -= 16; P = [at(*p), at(*m), at(*q)]; sibling("hydreigon").B = B; J(f"ear{s}", sibling("hydreigon").squash(tube(P, [16 * Q, 23 * Q, 1 * Q], seg=22, per=9), P, 0.55), "head", FUR, "fur")
    for i, (x, y, d) in enumerate(((154, 236, 0.02), (118, 264, 0.02), (194, 282, 0.02), (140, 262, -0.05))):
        J(f"tuft{i}", T([(150, 326, d * 0.5), ((150 + x) / 2 + (x - 150) * 0.12, (326 + y) / 2, d), (x, y, d)], [15, 17, 0.8], 18), "head", FUR, "fur")
    for n, x, y, d, bn, r in (("R", 285, 548, 0.10, "legR", 44), ("L", 172, 520, -0.075, "legL", 40), ("hR", 440, 532, 0.095, "hindR", 42), ("hL", 372, 518, -0.10, "hindL", 38)):
        A("leg" + n, T([(x + 4, y - 128, d * 0.8), (x, y - 60, d), (x, y - 50, d)], [r + 14, r, r], 30), bn); c = at(x, y, d); b.add("hoof" + n, lathe(c, UP, [(0, 0), (r * 1.02 * Q, 0), (r * 1.08 * Q, 6 * Q), (r * 1.0 * Q, 26 * Q), (0, 26 * Q)], seg=40), HOOF, bn, fuse=False, surface="shell"); b.add("cleft" + n, hull([np.array(c) + E * a * Q + N * (r * 1.02 + e) * Q + UP * z * Q for a, z in ((-5, 1), (5, 1), (0, 20)) for e in (0, 7)], merge=1), INK, bn, fuse=False, surface="skin")
        for i in range(12):
            a = i * math.pi / 6; v = E * math.cos(a) + N * math.sin(a); p = np.array(at(x, y - 36, d)); J(f"shag{n}{i}", tube([p + v * (r - 12) * Q + UP * 18 * Q, p + v * (r + 2) * Q, p + v * (r + 7) * Q - UP * (15 + 5 * (i % 2)) * Q], [15 * Q, 12 * Q, 0.8 * Q], seg=12, per=6), bn, FUR, "fur")
    J("tail", T([(490, 392, 0.0), (514, 424, 0.0), (524, 462, 0.0)], [20, 14, 0.8], 18), "body", FUR, "fur")
    # the craters, the boulders, the fleece standing round them
    h = 1.22 if female else 1.0
    for i, (x, w, top, d) in enumerate(((290, 54, 184, 0.0), (392, 49, 194, 0.0))):
        c = np.array(at(x, 268, d)); H = (268 - top) * Q * h; rr = lambda r, z, q: [c + (E * math.cos(a) + N * math.sin(a)) * r * Q + UP * z for a in np.linspace(0, 2 * math.pi, 9)[:-1] + q]; J(f"cone{i}", hull(rr(w * 1.06, 0, 0.2) + rr(w * 0.72, H, 0.2), merge=3), "body", STONE, "shell"); J(f"mouth{i}", hull(rr(w * 0.56, H - 0.004, 0.2) + rr(w * 0.56, H + 0.0016, 0.2), merge=3), "body", "#3A3234", "shell")
    rs = np.random.RandomState(4)
    for i in range(22):
        a = i * 2 * math.pi / 22; x = 340 + 118 * math.cos(a) * (1 + 0.05 * rs.rand()); d = 0.105 * math.sin(a); y = 262 + 9 * abs(math.cos(a)) + rs.rand() * 8 + 6 * abs(math.sin(a)); r = (24 + 9 * rs.rand()) * Q; c = np.array(at(x, y, d)); P = rs.randn(11, 3); P = P / np.linalg.norm(P, axis=1)[:, None]; J(f"rock{i}", hull([c + p * r * [1.15, 1.15, 0.95] for p in P], merge=8), "body", STONELT if i % 3 else STONE, "shell")
    for i in range(26):
        a = i * 2 * math.pi / 26 + 0.1; x = 342 + 138 * math.cos(a); d = 0.128 * math.sin(a); p = np.array(at(x, 288 + 10 * abs(math.cos(a)), d)); v = unit(*(E * math.cos(a) + N * math.sin(a))); J(f"fleece{i}", tube([p - v * 14 * Q - UP * 20 * Q, p + UP * 4 * Q, p + v * 8 * Q + UP * (30 + 8 * (i % 2)) * Q], [20 * Q, 16 * Q, 0.8 * Q], seg=12, per=6), "body", FUR, "fur")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N + 0.61 * B.k * (B.back(P)[0][:, 0] - B.X0) * Q; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (dep(P) > front))
    zz = lambda P: 418 - 26 * np.abs((((X(P)[:, 0] - 144 + dep(P) / Q * 0.3) / 40) % 1) * 2 - 1); HD = ["skull", "face"]; b.paint(lambda P: smoothstep(1.4, -1.4, X(P)[:, 1] - zz(P)), FUR, on=HD); b.paint(lambda P: smoothstep(-1.4, 1.4, X(P)[:, 1] - zz(P)) * (X(P)[:, 0] < 214), FACE, on=HD); b.paint(lambda P: 0.45 * smoothstep(456, 510, X(P)[:, 1]), FACEDK, on=["face"]); b.paint(lambda P: 0.45 * smoothstep(420, 484, X(P)[:, 1]), FURDK, on=["trunk", "leg"]); b.paint(lambda P: 0.4 * smoothstep(0.0, -0.16, dep(P)), FURDK, on=["trunk", "leg", "skull"])
    for s in (1, -1):
        for x, y, rx, ry in ((330, 388, 25, 45), (404, 382, 21, 44), (462, 378, 16, 42)):
            b.paint(lambda P, s=s, x=x, y=y, rx=rx, ry=ry: smoothstep(6.6, 5.0, np.abs(np.hypot((X(P)[:, 0] - x) / rx, (X(P)[:, 1] - y) / ry) - 1) * (rx + ry) * 0.5) * (dep(P) * s > 0.02), BLUE, on=["trunk", "leg"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    Z.seams(k, tree, [[(82, 470), (92, 476), (94, 482)], [(136, 482), (128, 486), (120, 492)]], 0.0, "head", 0.0058)
    b.build(voxel=0.0068, smooth=4, band=0.0035, wband=0.036)
    EYE = [(-0.95, -0.1), (-0.4, 0.35), (0.5, 0.7), (1.0, 0.8), (1.0, -0.1), (0.55, -0.85), (-0.1, -1.0), (-0.7, -0.7)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); q = np.hypot((u + 0.05) / 0.36, (v - 0.12) / 0.34); c[q < 1] = srgb(INK); c[q < 0.45] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(186, 404, 0.0), N * 0.82 + E * 0.57), (at(88, 400, 0.0), N * 0.72 - E * 0.69)], (0.037, 0.049), EYE, look, FUR, rimwide=1.07, cut=(0.2, 0.5), shut=0.85, lw=0.18); k.export(out)


if __name__ == "__main__":
    camerupt(*args())
