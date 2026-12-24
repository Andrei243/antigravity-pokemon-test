# Armaldo sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/armaldo.py -- <the export's Armaldo.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (hypno.py's View): a crab that learned to
# stand. A tall blue bell of a body running up without a neck into a broad blunt head; a yellow breastplate with two black
# sockets, and out of each on a ball an arm that is all folded blade; a black-kneed pair of heavy legs; three white plumes
# tipped with red at either side of the throat; two black wing cases rimmed with yellow behind, and a thick tail with two
# black blades. The face is a black shield with two red marks, a yellow chin under it, and the eyes stand out at its sides
# in the mouths of two blue horns.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, slab, outward, args, sibling

sc = sibling("sceptile"); hy, lx, lock, so, ball, limb, blob, cutout, Z, plume = sc.hy, sc.lx, sc.lock, sc.so, sc.ball, sc.limb, sc.blob, sc.cutout, sc.Z, sc.plume
um = hy.um
BLUE, BLUEDK, BLUELT, YELLOW, YELLOWDK, BLACK, HOLE, RED, WHITE, INK = "#5C9DCB", "#3D769F", "#7DB8E0", "#E6CC58", "#C3A439", "#3F4247", "#121316", "#D93A55", "#DCE2E7", "#23303A"
q = 0.0021
V = hy.View(q, 196, 492)
H = sc.Head(V, V(170, 150, 0.09), 22, 2, 1.0)

BREAST = [(146, 258), (174, 285), (238, 251), (253, 290), (263, 322), (248, 330), (222, 363), (174, 338), (129, 359), (120, 326), (126, 288)]
RIM = [(129, 357), (146, 386), (166, 406), (190, 419), (213, 408), (238, 380), (226, 360), (206, 394), (186, 408), (165, 397), (149, 378), (142, 350)]
STRIPR = [(203, 196), (218, 172), (226, 214), (239, 254), (221, 262), (214, 236)]
STRIPL = [(136, 196), (152, 204), (151, 232), (149, 264), (141, 258), (143, 228)]


def line(L, half=1.9):
    A = np.array(L, float)
    def f(P):
        X, Y = V.pic(P); Q = np.stack([X, Y], 1); d = np.full(len(P), 99.0)
        for a, c in zip(A, A[1:]):
            e = c - a; t = np.clip(((Q - a) @ e) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(*(Q - a - t[:, None] * e).T))
        return 0.85 * inside(d - half, 1.3) * inside(0.02 - P @ V.N, 0.006)
    return f


def add_body(b):
    b.add("trunk", hy.turned(V, [(158, 0), (164, 32), (184, 45), (214, 48), (246, 57), (280, 70), (314, 78), (350, 80), (384, 73), (410, 56), (428, 24), (433, 0)], lambda y: 184 + 14 * smoothstep(190, 330, y), deep=0.84), BLUE, "body")
    limb(b, V, "tail", "tail", [(256, 392, -0.09, 44), (308, 398, -0.14, 36), (357, 393, -0.175, 27), (397, 375, -0.195, 19), (430, 351, -0.205, 11.5), (452, 331, -0.21, 3)], BLUE, seg=24)
    front = lambda P: inside(0.03 - P @ V.N, 0.006); own = ["trunk"]
    b.paint(lambda P: 0.7 * lx.poly_mask(*V.pic(P), [(150, 200), (206, 196), (222, 262), (174, 286), (148, 262)], edge=1.5) * front(P), BLUELT, on=own)
    for O in (BREAST, RIM, STRIPR, STRIPL):
        b.paint(lambda P, O=O: lx.poly_mask(*V.pic(P), O, edge=1.2) * front(P), YELLOW, on=own)
    b.paint(line([(174, 285), (173, 338)], 1.3), YELLOWDK, on=own)
    for L in ([(150, 225), (160, 232), (175, 235), (196, 231), (211, 225)], [(149, 248), (158, 257), (174, 261), (196, 256), (218, 247)], [(140, 370), (160, 376), (184, 378), (206, 376), (224, 372)]):
        b.paint(line(L), INK, on=own)
    for X, Y, u, v in ((214, 313, 22, 28), (139, 318, 14, 22)):
        b.paint(lambda P, X=X, Y=Y, u=u, v=v: inside((np.hypot((V.pic(P)[0] - X) / u, (V.pic(P)[1] - Y) / v) - 1) * u, 1.3) * front(P), HOLE, on=own)
    b.paint(lambda P: 0.7 * smoothstep(V(0, 380)[2], V(0, 430)[2], P[:, 2]), BLUEDK, on=own); b.paint(lambda P: 0.6 * smoothstep(0.02, -0.025, P[:, 2] - np.interp(V.pic(P)[0], [260, 360, 440], [V(0, y, -0.18)[2] for y in (398, 394, 352)])), BLUEDK, on=["tail"])


def add_legs(b):
    limb(b, V, "legR", "legR", [(256, 386, 0.03, 45), (270, 412, 0.06, 44), (282, 444, 0.07, 37), (290, 464, 0.075, 33)], BLUE, seg=26); limb(b, V, "legL", "legL", [(142, 384, 0.0, 40), (116, 402, -0.005, 36), (110, 434, -0.01, 30), (114, 451, -0.01, 29)], BLUE, seg=26)
    for t, X, Y, d, r in (("R", 292, 480, 0.09, 34), ("L", 112, 466, 0.005, 31)):
        c = V(X, Y, d); c[2] = 0.034; f = V.way(-0.3, 0, 0.95); s = np.cross(Z, f); b.add("foot" + t, ball(c + f * 0.012, (r * q, r * q * 1.12, 0.034), s, Z), BLUE, "leg" + t)
        for i, a in enumerate((-0.5, 0.5)):
            g = unit(*(f * math.cos(a) + s * math.sin(a))); p = c + g * r * q * 0.86; p[2] = 0.024; b.add(f"nail{t}{i}", outward(tube([p, p + g * 0.02 - Z * 0.001, p + g * 0.046 - Z * 0.018], [0.0185, 0.0165, 0.002], seg=14, per=5)), WHITE, "leg" + t, fuse=False, surface="shell")
    for t, X, Y, d, r in (("R", 274, 438, 0.143, (26, 23)), ("L", 104, 417, 0.052, (20, 23))):
        b.add("knee" + t, ball(V(X, Y, d), (r[0] * q, 0.034, r[1] * q), V.way(1, 0, 0.12 if t == "R" else 0.35), Z), BLACK, "leg" + t, fuse=False, surface="shell")


def add_arms(b):
    """A ball in the socket, and on it an arm folded like a jackknife: two blue plates that lap and a black blade."""
    for t, L, bl in (("R", ([(208, 300, 0.165, 17), (220, 298, 0.19, 14)], [(220, 292, 0.2, 13), (238, 310, 0.225, 24), (250, 338, 0.24, 23), (257, 360, 0.245, 3)], [(234, 330, 0.215, 12), (250, 352, 0.235, 21), (264, 374, 0.25, 17), (271, 393, 0.255, 3)]), [(262, 374, 0.235, 13), (270, 398, 0.245, 11), (276, 420, 0.25, 7), (279, 437, 0.25, 0.8)]),
                     ("L", ([(141, 303, 0.12, 13.5), (126, 309, 0.14, 7), (106, 316, 0.155, 7)], [(112, 316, 0.155, 11), (88, 324, 0.165, 21), (62, 344, 0.17, 18), (42, 364, 0.17, 2)], [(100, 336, 0.145, 11), (74, 354, 0.155, 21), (52, 376, 0.16, 16), (39, 390, 0.16, 3)]), [(62, 378, 0.145, 15), (52, 398, 0.15, 13), (46, 418, 0.15, 8), (43, 437, 0.15, 0.8)])):
        limb(b, V, "peg" + t, "arm" + t, L[0], BLUE); f = V.way(-0.2 if t == "R" else 0.25, 0.2, 1)
        for i, P in enumerate(L[1:]):
            plume(b, V, f"plate{t}{i}", "arm" + t, P, BLUELT if i == 0 else BLUE, face=f, f=0.62, fuse=False, seg=20, surface="shell")
        plume(b, V, "blade" + t, "arm" + t, bl, BLACK, face=f, f=0.42, fuse=False, seg=14, surface="shell")


def add_plumes(b):
    """White feathers with a red end cut slantwise."""
    for t, s, R in (("R", 1, [((232, 197), (292, 182), 15), ((242, 226), (303, 213), 15.5), ((252, 256), (320, 250), 15.5)]), ("L", -1, [((152, 199), (93, 189), 12), ((150, 228), (82, 221), 12.5), ((147, 259), (78, 256), 13)])):
        for i, (p, e, w) in enumerate(R):
            d0 = 0.015 if s > 0 else 0.0; O, T = V(*p, d0), V(*e, d0 - 0.02); a = unit(*(T - O)); L = np.linalg.norm(T - O); w *= q; P = [(0.35, 0.0), (0.85, 0.2), (1.0, 0.5), (0.86, 0.78), (0.0, 1.0)]
            cut = [(-1.4 * w, 0.56 * L), (-0.2 * w, 0.42 * L), (1.4 * w, 0.62 * L), (1.4 * w, 1.1 * L), (-1.4 * w, 1.1 * L)]
            um.vane(b, f"feather{t}{i}", O, a, V.way(-0.15, 0.15, 1), [(-u * w, v * L) for u, v in P], [(u * w, v * L) for u, v in P], um.fields(WHITE, (cut, RED), edge=0.0022), "body", high=0.011, low=0.011, n=34, m=21, surface="shell")


def add_cases(b):
    """The wing cases: a yellow plate with a black one let into both its faces."""
    for t, O, I, d in (("R", [(262, 274), (284, 288), (306, 314), (328, 352), (341, 384), (348, 412), (314, 404), (276, 392), (256, 340)], [(268, 290), (284, 302), (304, 330), (322, 362), (335, 399), (312, 393), (276, 380), (262, 336)], -0.115), ("L", [(136, 296), (118, 314), (107, 342), (103, 372), (108, 383), (130, 366), (150, 340)], [(136, 312), (122, 324), (113, 346), (110, 370), (128, 354), (146, 332)], -0.125)):
        way = unit(*(V.E * (0.96 if t == "R" else 0.96) + V.N * (-0.28 if t == "R" else 0.28))); c = np.array(O, float).mean(0); o = V(c[0], c[1], d)
        for nm, Q, th, col in (("rim", O, 0.02, YELLOW), ("pane", I, 0.0265, BLACK)):
            b.add(nm + t, slab([((X - c[0]) * q, (c[1] - Y) * q) for X, Y in Q], o, way, Z, th), col, "body", fuse=False, surface="shell")
    for i, L in enumerate(([(410, 364, -0.195, 11), (407, 337, -0.195, 11.5), (409, 315, -0.195, 8), (411, 296, -0.195, 0.8)], [(426, 360, -0.205, 9), (438, 334, -0.206, 11), (451, 310, -0.208, 7), (460, 292, -0.21, 0.8)])):
        plume(b, V, f"fin{i}", "tail", L, BLACK, f=0.4, fuse=False, seg=14, surface="shell")


def add_head(b):
    A = lambda n, s, c=BLUE, **kw: b.add(n, s, c, "head", **kw)
    A("skull", H.ball(0, -0.02, 0.0, (0.09, 0.095, 0.058))); A("muzzle", H.ball(0, 0.028, -0.034, (0.09, 0.096, 0.05))); A("chin", H.ball(0, 0.008, -0.075, (0.087, 0.09, 0.044)), YELLOW)
    b.paint(lambda P: inside(H.back(P)[2] + 0.071 - 0.05 * np.abs(H.back(P)[0]) / 0.09, 0.0028) * inside(-0.06 - H.back(P)[1], 0.006), YELLOW, on=["chin", "muzzle"])
    b.paint(lambda P: inside(np.abs(H.back(P)[2] + 0.071 - 0.05 * np.abs(H.back(P)[0]) / 0.09) - 0.0018, 0.002) * inside(-0.05 - H.back(P)[1], 0.006), YELLOWDK, on=["chin", "muzzle"])
    # the shield, tilted back over the brow
    A("shield", H.ball(0, 0.036, 0.006, (0.079, 0.088, 0.058), tilt=16), BLACK)
    for t, s in (("R", 1), ("L", -1)):
        lock(b, "horn" + t, H.line([(0.062 * s, -0.012, -0.004), (0.102 * s, 0.0, 0.008), (0.14 * s, 0.004, 0.022), (0.184 * s, -0.01, 0.052)]), np.array([0.034, 0.039, 0.034, 0.003]) * H.k, H.way(0.15 * s, 1, 0), BLUE, "head", f=0.8)


def add_marks(b, tree):
    for i, s in enumerate((1, -1)):
        n = H.way(0.42 * s, 0.86, 0.32); p = H(0.036 * s, 0.112, 0.018); m = np.array([s, 1, 1]); f = so.Face(tree, p * m, n * m, s)
        O = [(-0.024, -0.026), (-0.019, 0.002), (0.0, 0.021), (0.021, 0.029), (0.029, 0.02), (0.024, 0.0), (0.004, -0.017)]
        b.add(f"mark{i}", cutout(f.at, [tuple(p_[:2]) for p_ in spline([(*o, 0) for o in O], per=4, closed=True)], 0.0045, 0.009, 0.009), RED, "head", fuse=False, surface="shell")


POD = [(-1.0, -0.7), (-0.75, 0.05), (-0.2, 0.62), (0.45, 0.95), (1.02, 1.0), (0.95, 0.35), (0.62, -0.35), (0.05, -0.78), (-0.5, -0.9)]


def armaldo(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k)
    add_head(b); tree = b.skin(0.007); add_marks(b, tree); add_body(b); add_legs(b); add_arms(b); add_plumes(b); add_cases(b)
    b.build(voxel=0.0076, smooth=4, band=0.004, wband=0.05)
    E = [(H(0.13 * s, 0.05, 0.012), H.way(0.3 * s, 1, 0.04)) for s in (1, -1)]
    hy.gaze(b, tree, E, (0.0395, 0.0315), POD, [(None, WHITE, None), (so.oval(0.12, 0.34, (-0.16, -0.06)), "#101216", None), (so.oval(0.045, 0.1, (-0.2, 0.08)), "#FFFFFF", None)], INK, brow=(0.22, 0.5), rim=1.09, line=0.26, fine=0.013, base=0.006)
    k.export(out)


if __name__ == "__main__":
    armaldo(*args())
