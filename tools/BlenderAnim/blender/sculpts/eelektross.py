# Eelektross sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/eelektross.py -- <the export's Eelektross.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (hypno.py's View; unfezant.py's pane and
# laid), its right half drawn in a little so that it may stand larger: a lamprey that swims through the air. The body is one
# long S, arched over the head and curled up behind, cream along its inside; the head ends in a red sucker of a mouth with
# fangs, a yellow flash through the eye; from the crown a second tail streams back with a torn cream fin under it; two
# long arms end in great paws, each with a red and yellow sucker in the palm and three white claws.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, loop, outward, args, sibling

uf = sibling("unfezant"); hy, lx, lock, so, ball, limb, Z, plume, Head, pane, laid, Flank = uf.hy, uf.lx, uf.lock, uf.so, uf.ball, uf.limb, uf.Z, uf.plume, uf.Head, uf.pane, uf.laid, uf.Flank
TEAL, TEALDK, TEALLT, CREAM, CREAMDK, RED, REDDK, YELLOW, WHITE, INK, RIB = "#185B79", "#10465F", "#2A7C9C", "#F1EBA8", "#D3CB82", "#DE545C", "#8E2A34", "#F8E63C", "#F7F8F8", "#141417", "#8C8557"
q = 0.0021
C = lambda X: np.where(np.asarray(X, float) < 230, X, 230 + (np.asarray(X, float) - 230) * 0.86)          # the right half drawn in


TURN = 0.56          # the whole of it is swung so, its right side toward you: the game's board measures it along its own axes


class Bent(hy.View):
    def __call__(V, X, Y, d=0.0):
        x = float(C(X)); return super().__call__(x, Y, d + TURN * (x - V.x0) * V.q)

    def pic(V, P):
        X, Y = super().pic(P); return np.where(X < 230, X, 230 + (X - 230) / 0.86), Y


V = Bent(q, 238, 398)
DOWN = -unit(*(V.N + 0.17 * Z))
H = Head(V, V(146, 236, 0.1), 52)
LINE = [(147, 249, 0.115, 37), (143, 232, 0.11, 41), (154, 208, 0.095, 38), (186, 188, 0.065, 32), (225, 191, 0.03, 30), (257, 214, 0.0, 31), (268, 254, -0.02, 30), (264, 294, -0.03, 31), (286, 330, -0.04, 30), (328, 343, -0.06, 27), (372, 333, -0.085, 21), (410, 310, -0.105, 15), (436, 280, -0.12, 9), (459, 238, -0.135, 1)]


def flat(X, Y, d):
    X, Y, d = np.broadcast_arrays(C(X), np.asarray(Y, float), np.asarray(d, float)); d = d + TURN * (X - V.x0) * q; return ((X - V.x0) * q)[..., None] * V.E + d[..., None] * V.N + ((V.g - Y) * q + 0.17 * d)[..., None] * Z


def add_body(b):
    limb(b, V, "head", "head", LINE[:4], TEAL, seg=30); limb(b, V, "arch", "body", LINE[3:9], TEAL, seg=26); limb(b, V, "curl", "tail", LINE[8:], TEAL, seg=24)
    W, BELLY = lx.poly_mask, [(196, 219), (218, 212), (238, 216), (257, 230), (271, 262), (264, 298), (268, 328), (286, 350), (320, 360), (372, 352), (372, 385), (270, 385), (226, 340), (222, 300), (226, 262), (220, 240), (206, 228)]
    b.paint(lambda P: W(*V.pic(P), BELLY, edge=3.4), CREAM, on=["arch", "curl"]); b.paint(lambda P: 0.6 * W(*V.pic(P), BELLY, edge=1.6) * smoothstep(300, 360, V.pic(P)[1]), CREAMDK, on=["arch", "curl"])
    b.paint(lambda P: 0.6 * smoothstep(-0.02, -0.07, (P @ V.N) - TURN * (P @ V.E) - np.interp(V.pic(P)[0], [140, 260, 460], [0.1, 0.0, -0.13])), TEALDK, on=["head", "arch", "curl"])


def add_arms(b):
    limb(b, V, "armR", "armR", [(252, 208, 0.03, 16), (296, 220, 0.075, 14), (338, 240, 0.115, 16), (370, 262, 0.135, 25), (388, 288, 0.145, 33)], TEAL, seg=24); b.add("handR", ball(V(397, 318, 0.15), (0.0665, 0.07, 0.094), unit(*(V.E + Z * 0.22)), unit(*(Z - V.E * 0.22))), TEAL, "armR")
    limb(b, V, "armL", "armL", [(236, 224, -0.04, 13), (206, 248, -0.045, 12), (188, 276, -0.03, 16), (164, 299, -0.01, 21), (136, 307, 0.01, 22), (112, 311, 0.02, 24)], TEAL, seg=24); b.add("handL", ball(PALM[0] - PALM[1] * 0.034, (0.083, 0.072, 0.044), unit(*np.cross(PALM[1], unit(*(Z + V.E * 0.36)))), unit(*(Z + V.E * 0.36))), TEAL, "armL")


PALM = (V(74, 320, 0.075), unit(*(V.N * 0.84 - V.E * 0.52 - Z * 0.05)))


def claw(b, name, bone, c, d, r, long):
    c, d = np.array(c, float), unit(*d); b.add(name, outward(tube([c - d * r * 0.6, c + d * long * 0.45, c + d * long], [r, r * 0.86, r * 0.16], seg=16, per=6)), WHITE, bone, fuse=False, surface="shell")


def sucker(b, name, bone, c, n, up, R, r, colour, floor, middle, fill=0.15):
    """A sucker: a thick rim and a hollow with its own floor and middle; R its half sizes across and up."""
    n = unit(*n); x = unit(*np.cross(up, n)); y = np.cross(n, x); c = np.array(c, float); T = np.linspace(0, 2 * math.pi, 28, endpoint=False)
    b.add(name + "rim", outward(loop([c + x * math.cos(t) * R[0] + y * math.sin(t) * R[1] for t in T], r, seg=14, per=2)), colour, bone, fuse=False, surface="shell")
    disc = lambda k, h, hi: ball(c + n * h, (R[0] * k, hi, R[1] * k), x, y)
    b.add(name + "floor", outward(disc(1.0, r * fill, r * 0.75)), floor, bone, fuse=False, surface="shell")
    if middle:
        b.add(name + "eye", outward(disc(0.62, r * 0.75, r * 0.4)), middle, bone, fuse=False, surface="shell")


def add_suckers(b):
    m, n = V(150, 281, 0.125), unit(*(-Z * 0.8 + V.N * 0.52 + V.E * 0.12)); up = unit(*(Z * 0.6 + V.N))
    sucker(b, "mouth", "head", m, n, up, (0.0835, 0.077), 0.0195, RED, REDDK, None, 0.6); x = unit(*np.cross(up, n)); y = np.cross(n, x)
    for i, (a, s) in enumerate(((112, 1.0), (28, 1.0), (205, 0.85), (-62, 0.8))):       # the four fangs, near ones first
        t = math.radians(a); u = x * math.cos(t) * 0.0835 + y * math.sin(t) * 0.077; claw(b, f"fang{i}", "head", m + u + n * 0.008, n + unit(*u) * 0.12, 0.0165 * s, 0.062 * s)
    for i in range(12):
        t = 2 * math.pi * i / 12; u = x * math.cos(t) * 0.052 + y * math.sin(t) * 0.047; claw(b, f"tooth{i}", "head", m + u - n * 0.002, n - unit(*u) * 0.5, 0.0055, 0.016)
    sucker(b, "palm", "armL", PALM[0] + PALM[1] * 0.02, PALM[1], Z + V.E * 0.3, (0.058, 0.051), 0.0155, RED, RED, YELLOW)
    c = V(397, 326, 0.15); g = unit(*(-V.N * 0.3 + V.E * 0.65 - Z * 0.55)); sucker(b, "palmR", "armR", c + g * 0.079, g, Z + V.E, (0.046, 0.044), 0.0135, RED, RED, YELLOW)
    for i, (p, d) in enumerate((((55, 295, 0.09), (-0.45, 0.75, 0.35)), ((44, 324, 0.09), (-0.8, -0.45, 0.35)), ((82, 344, 0.1), (0.12, -0.9, 0.4)))):
        claw(b, f"clawL{i}", "armL", V(*p), V.way(*d), 0.0165, 0.038)
    for i, (p, d) in enumerate((((363, 330, 0.17), (-0.75, -0.45, 0.35)), ((402, 358, 0.175), (0.15, -0.95, 0.3)), ((428, 332, 0.12), (0.85, -0.4, -0.1)))):
        claw(b, f"clawR{i}", "armR", V(*p), V.way(*d), 0.0185, 0.044)


def add_fins(b):
    d = lambda X: np.interp(X, [120, 200, 300, 480], [0.12, 0.055, -0.01, -0.1]); S = [(124, 210, 10), (142, 180, 12), (172, 159, 13), (212, 149, 12.5), (260, 148, 12), (312, 155, 11), (366, 163, 9.5), (414, 162, 7), (438, 154, 11.5), (462, 144, 10), (479, 137, 1)]
    A = np.array(S, float); b.add("streamer", outward(tube([V(X, Y, float(d(X))) for X, Y, _ in S], A[:, 2] * q, seg=20, per=10)), TEAL, "head", fuse=False)
    cream = lambda X, Y: np.tile(srgb(CREAM), (len(X), 1))
    fin = lambda n, bone, A, B, at, m=13: pane(b, n, bone, at, A, B, 0.0055, 0.0055, cream, n=34, m=m)
    at = lambda X, Y, l: flat(X, Y, d(X) + l)
    t = fin("fin", "head", [(208, 158), (260, 153), (330, 162), (400, 168), (438, 160)], [(208, 158), (238, 175), (272, 186), (300, 200), (314, 194), (340, 207), (372, 213), (391, 208), (390, 198), (410, 184), (438, 160)], at)
    for side, o in (("a", V.N), ("b", -V.N)):
        laid(b, "vein" + side, "head", t, at, o, [(stroke((286, 162), (294, 172), (306, 183)), RIB), (stroke((353, 171), (364, 181), (380, 192)), RIB)], lift=0.0014)
    e = lambda o: lambda X, Y, l: flat(X, Y, -0.065 + o + l)
    t = fin("low", "tail", [(312, 356), (330, 338), (352, 332), (371, 344)], [(312, 356), (318, 374), (346, 375), (364, 363), (371, 344)], e(0.055), 9); laid(b, "rib", "tail", t, e(0.055), V.N, [(stroke((345, 346), (340, 360), (328, 373)), RIB), (stroke((363, 349), (357, 361), (345, 372)), RIB)], lift=0.0014)
    fin("lowb", "tail", [(312, 356), (330, 338), (352, 332), (371, 344)], [(312, 356), (318, 374), (346, 375), (364, 363), (371, 344)], e(-0.055), 9)
    fin("back", "tail", [(306, 330), (322, 302), (346, 279), (362, 270)], [(306, 330), (342, 330), (362, 312), (362, 270)], e(0.0), 9)
    fin("end", "tail", [(398, 312), (394, 280), (398, 254), (406, 252), (430, 235), (434, 247), (459, 240)], [(398, 312), (422, 300), (440, 276), (459, 240)], e(-0.045), 9)


def stroke(*P):
    L = spline([(*p, 0) for p in P], n=9)[:, :2]; T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1) * 0.8; return [tuple(p) for p in np.vstack([L + N, (L - N)[::-1]])]


oval = lambda X, Y, a, h, t=0.0: [(X + u * math.cos(t) - v * math.sin(t), Y + u * math.sin(t) + v * math.cos(t)) for u, v in so.oval(a, h, n=20)]


def add_marks(b, tree):
    at = lambda X, Y, l: flat(X, Y, np.full(np.size(X), 0.1)); o = -DOWN; F = Flank(V, H)
    laid(b, "spot", "under", tree, at, o, [(oval(200, 192, 7.5, 8), YELLOW), (oval(226, 189, 5, 6), YELLOW), (oval(385, 268, 10.5, 7.5, 0.7), YELLOW), (oval(402, 313, 16.5, 20), YELLOW)], lift=0.0028)
    laid(b, "spotb", "under", tree, at, -V.N, [(oval(200, 192, 7.5, 8), YELLOW), (oval(226, 189, 5, 6), YELLOW)], lift=0.0028)
    FLASH = [(129, 274), (128, 258), (133, 238), (146, 219), (158, 205), (169, 201), (175, 208), (171, 219), (164, 227), (166, 241), (158, 254), (147, 263), (147, 274)]
    side = lambda X, Y, l: flat(X, Y, np.full(np.size(X), 0.18)); laid(b, "flash", "head", tree, side, o, [(FLASH, YELLOW)], lift=0.0026)
    laid(b, "flashb", "head", tree, lambda X, Y, l: F.turn(side(X, Y, l)), unit(*(o - 2 * (o @ H.S) * H.S)), [(FLASH, YELLOW)], lift=0.0026)


def eelektross(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); add_body(b); add_arms(b); tree = b.skin(0.0074); add_marks(b, tree); add_suckers(b); add_fins(b); b.build(voxel=0.0074, smooth=4, band=0.004, wband=0.05)
    h = tree.ray_cast(Vector(V(147, 245, 0.18)) - 0.3 * Vector(DOWN), Vector(DOWN)); p = np.array(h[0]); n = unit(*(np.array(h[1]) + V.N * 0.3)); F = Flank(V, H); m = F.turn(p[None])[0]; nm = n - 2 * (n @ H.S) * H.S
    hy.gaze(b, tree, [(p, n), (m, nm)], (0.0255, 0.0265), so.oval(1, 1, n=16), [(None, RED, None), (so.oval(0.38, 0.4, (-0.14, 0.0)), INK, None), (so.oval(0.13, 0.13, (-0.28, 0.2)), "#FFFFFF", None)], INK, brow=(0.3, 0.35), rim=1.12, line=0.26, fine=0.012, base=0.004)
    k.export(out)


if __name__ == "__main__":
    eelektross(*args())
