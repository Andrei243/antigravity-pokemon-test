# Salamence sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/salamence.py -- <the export's Salamence.glb> <out.glb>
# From its 3D picture, which has the game's own view of it, laid out in its pixels on the plane the front camera sees (hypno.py's
# View): a dragon crouched like a lizard on four thick splayed legs, its long neck thrown up and round to roar aside. Two great
# red crescents of wings stand up off its shoulders, broad to both cameras; its tail runs back and round behind it, red
# below; white plates lap over the breast. The head is a flat blue wedge with red brows and three long spines at either
# side, up, out and down, the lower jaw a white scoop hanging open round a red mouth.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, slab, outward, args, sibling

sc = sibling("sceptile"); hy, lx, lock, so, ball, limb, blob, cutout, Z = sc.hy, sc.lx, sc.lock, sc.so, sc.ball, sc.limb, sc.blob, sc.cutout, sc.Z
BLUE, BLUEDK, BLUELT, RED, REDDK, WHITE, WHITEDK = "#2495B8", "#176F8C", "#3FB4D4", "#B71A3A", "#8C1230", "#D9E0E6", "#A6B2BE"
MAW, TONGUE, INK = "#7E1C28", "#DB7C78", "#14181C"
q = 0.00165
V = hy.View(q, 270, 474)
H = sc.Head(V, V(105, 228, 0.2), 48, -3, 1.05)

NEAR = [(248, 121), (264, 113), (292, 108), (335, 109), (378, 117), (412, 132), (442, 155), (467, 186), (487, 222), (499, 262), (503, 305), (496, 342), (481, 319), (458, 304), (428, 295), (400, 292), (370, 295), (346, 308), (330, 326), (318, 345), (285, 340), (274, 314), (296, 290), (312, 261), (319, 230), (315, 200), (305, 174), (291, 154), (270, 135)]
FAR = [(82, 163), (104, 154), (150, 150), (196, 156), (242, 173), (288, 201), (326, 238), (330, 262), (300, 262), (282, 268), (272, 284), (271, 314), (274, 335), (238, 330), (231, 300), (223, 272), (204, 242), (180, 214), (150, 191), (112, 173)]


def add_body(b):
    b.add("trunk", tube([(0, -0.175, 0.168), (0, -0.07, 0.162), (0, 0.06, 0.15), (0, 0.18, 0.125), (0, 0.27, 0.112)], [0.106, 0.124, 0.118, 0.092, 0.068], seg=28), BLUE, "body")
    b.add("neck", tube(V.line([(236, 346, 0.1), (210, 318, 0.135), (172, 280, 0.165), (140, 248, 0.19)]), np.array([44, 34, 27, 27]) * q, seg=24), BLUE, "head")
    b.add("saddle", ell((0, -0.05, 0.215), (0.1, 0.1, 0.06)), BLUE, "body")
    for t, s in (("R", 1), ("L", -1)):
        w = 0.03 if s < 0 else 0.0
        b.add("leg" + t, tube([((0.09 + w * 0.3) * s, -0.1, 0.18), ((0.15 + w) * s, -0.115, 0.135), ((0.178 + w * 1.6) * s, -0.13, 0.08), ((0.182 + w * 1.8) * s, -0.14, 0.05)], [0.07, 0.066, 0.056, 0.05], seg=20), BLUE, "leg" + t)
        b.add("hind" + t, tube([(0.08 * s, 0.17, 0.125), (0.14 * s, 0.175, 0.115), (0.168 * s, 0.185, 0.07), (0.17 * s, 0.18, 0.043)], [0.066, 0.063, 0.05, 0.043], seg=20), BLUE, "hind" + t)
        for nm, c, r in (("leg", np.array([(0.183 + w * 1.8) * s, -0.158, 0.0]), 0.05), ("hind", np.array([0.171 * s, 0.163, 0.0]), 0.043)):
            b.add(nm + t + "foot", ell(c + (0, 0, r * 0.62), (r * 0.98, r * 1.05, r * 0.62)), BLUE, nm + t)
            for i in (-1, 0, 1):
                a = math.radians(30 * i + 8 * s); f = np.array([math.sin(a), -math.cos(a), 0]); p = c + f * r * 0.72 + Z * r * 0.55
                b.add(f"claw{nm}{t}{i}", outward(tube([p, p + f * r * 0.42 + Z * r * 0.02, p + f * r * 0.86 - Z * r * 0.5], [r * 0.33, r * 0.29, 0.0012], seg=12, per=5)), WHITE, nm + t, fuse=False, surface="shell")
    # the plates of the breast: white under a stepped edge, each lapping the next with a line of shade
    O = [(160, 392), (181, 402), (181, 389), (221, 387), (228, 397), (257, 389), (278, 410), (300, 452), (300, 480), (150, 480), (150, 420)]
    front = lambda P: inside(-(P @ V.N) + 0.01, 0.004)
    b.paint(lambda P: lx.poly_mask(*V.pic(P), O, edge=1.2) * front(P), WHITE, on=["trunk", "neck"]); b.paint(lambda P: inside(P[:, 2] - 0.058, 0.004) * inside(P[:, 1] - 0.16, 0.004), WHITE, on=["trunk"])
    for L in ([(181, 389), (187, 412), (204, 432), (232, 450), (262, 462)], [(228, 396), (238, 416), (260, 436), (296, 452)], [(163, 404), (172, 424), (190, 444)]):
        A = spline([(x, y, 0) for x, y in L], per=5)[:, :2]; N = np.gradient(A, axis=0); N = np.stack([-N[:, 1], N[:, 0]], 1) / np.linalg.norm(N, axis=1, keepdims=True); w = 3.2
        b.paint(lambda P, R=[tuple(p) for p in A] + [tuple(p) for p in (A + N * w)[::-1]]: 0.9 * lx.poly_mask(*V.pic(P), R, edge=1.1) * front(P) * (lx.poly_mask(*V.pic(P), O, edge=1.2) > 0.5), WHITEDK, on=["trunk"])
    b.paint(lambda P: lx.poly_mask(*V.pic(P), [(112, 292), (124, 268), (146, 268), (166, 283), (184, 304), (199, 331), (201, 349), (188, 359), (173, 352), (161, 326), (146, 303)], edge=1.3) * front(P), RED, on=["neck", "trunk", "saddle", "leg"])
    b.paint(lambda P: 0.7 * smoothstep(0.19, 0.26, P[:, 2]) * smoothstep(0.05, -0.02, np.abs(P[:, 0]) - 0.05) * smoothstep(-0.13, -0.07, P[:, 1]) * (P[:, 2] < 0.34), BLUELT, on=["trunk", "saddle"])


def add_tail(b):
    T = [(350, 392, -0.12, 34), (405, 388, -0.21, 34), (446, 385, -0.235, 32), (460, 386, -0.285, 29), (430, 394, -0.335, 27), (340, 408, -0.355, 24), (230, 414, -0.335, 20), (125, 402, -0.28, 14), (62, 384, -0.23, 8), (14, 358, -0.18, 0.8)]
    limb(b, V, "tail", "tail", T, BLUE, seg=24); L = spline(V.line(T), n=121); r = np.interp(np.linspace(0, 1, 121), np.linspace(0, 1, len(T)), [p[3] * q for p in T])
    def low(P):
        D = np.empty(len(P))
        for i in range(0, len(P), 3000):
            p = P[i:i + 3000]; j = ((p[:, None] - L[None]) ** 2).sum(2).argmin(1); D[i:i + 3000] = (p[:, 2] - L[j, 2]) + 0.42 * r[j]
        return inside(D, 0.0035)
    b.paint(low, RED); b.k.weigh = sibling("ponyta").shared(lambda P: 0.55 + 0.45 * (P[:, 1] < 0.2) * smoothstep(0.24, 0.2, P[:, 1]), "tail", "body", 0.9)
    b.build(voxel=0.0095, smooth=4, name="tail", wband=0.05)


def add_wings(b):
    """Each a thick plate cut to its outline on the picture's plane, then bowed: its points lean back, its middle forward."""
    for t, O, d0, mid in (("R", NEAR, 0.035, (385, 210)), ("L", FAR, -0.075, (215, 215))):
        root = np.array([300, 318] if t == "R" else [262, 312]); A = root + (spline([(x, y, 0) for x, y in O], per=3, closed=True)[:, :2] - root) * 1.13; mid = tuple(root + (np.array(mid) - root) * 1.13); b.add("wing" + t, slab([((x - V.x0) * q, (V.g - y) * q) for x, y in A], V.N * d0 + Z * 0.17 * d0, V.E, Z, 0.021), RED, "wing" + t)
        c = np.array([(mid[0] - V.x0) * q, (V.g - mid[1]) * q])
        r = lambda P, c=c: np.hypot(P @ V.E - c[0], (P[:, 2] - c[1]) * 0.9)
        b.paint(lambda P, r=r: 0.75 * smoothstep(0.1, 0.24, r(P)), REDDK)
        ob = b.build(voxel=0.0072, smooth=3, name="wing" + t, surface="leaf"); P = np.array([v.co for v in ob.data.vertices]); rr = r(P); W = P + np.outer(0.03 - 1.35 * rr ** 2, V.N)
        ob.data.vertices.foreach_set("co", W.ravel()); ob.data.update()


def add_head(b):
    A = lambda n, s, c=BLUE, **kw: b.add(n, s, c, "head", **kw)
    A("skull", H.ball(0, 0.012, 0.002, (0.066, 0.088, 0.044))); A("snout", H.tube([(0, 0.06, -0.006, 0.042), (0, 0.12, -0.013, 0.031), (0, 0.17, -0.022, 0.0185), (0, 0.186, -0.026, 0.011)]))
    A("side", H.ball(0.036, 0.075, -0.013, (0.026, 0.07, 0.02))); A("sidel", H.ball(-0.036, 0.075, -0.013, (0.026, 0.07, 0.02)))
    for t, s in (("R", 1), ("L", -1)):
        A("brow" + t, H.tube([(0.026 * s, 0.137, 0.006, 0.009), (0.044 * s, 0.1, 0.021, 0.0175), (0.051 * s, 0.045, 0.032, 0.022), (0.045 * s, -0.02, 0.034, 0.02), (0.034 * s, -0.062, 0.022, 0.012)], seg=16), RED)
        for nm, p, m, e, w in (("up", (0.045, -0.02, 0.0), (0.105, -0.022, 0.055), (0.186, -0.022, 0.135), 0.032), ("out", (0.045, -0.03, -0.006), (0.1, -0.05, -0.002), (0.17, -0.068, 0.006), 0.02), ("down", (0.042, -0.03, -0.018), (0.092, -0.036, -0.058), (0.152, -0.036, -0.12), 0.031)):
            lock(b, nm + t, H.line([(a * s, f, z) for a, f, z in (p, m, e)]), np.array([w, w * 0.62, 0.0014]) * H.k, H.F, BLUE, "head", f=0.62)
    # the mouth: a white scoop hung from the cheeks, red within
    A("throat", H.ball(0, -0.012, -0.055, (0.05, 0.045, 0.05)), WHITE)
    A("scoop", H.ball(0, 0.03, -0.1, (0.052, 0.068, 0.03), tilt=36), WHITE)
    A("rim", H.tube([(0.05, -0.022, -0.045, 0.0125), (0.053, 0.015, -0.078, 0.014), (0.043, 0.055, -0.108, 0.0145), (0.021, 0.078, -0.12, 0.0145), (0, 0.084, -0.122, 0.0145), (-0.021, 0.078, -0.12, 0.0145), (-0.043, 0.055, -0.108, 0.0145), (-0.053, 0.015, -0.078, 0.014), (-0.05, -0.022, -0.045, 0.0125)], seg=14), WHITE)
    def maw(P):
        s, f, z = H.back(P); top = -0.034; low = -0.05 - 0.86 * np.clip(f + 0.02, 0, 1); return inside(np.abs(s) - 0.041, 0.0028) * inside(z - top, 0.0026) * inside(-0.014 - f, 0.003) * inside(low - z - 0.004, 0.0028) * inside(f - 0.082, 0.003)
    b.paint(maw, MAW, on=["throat", "scoop", "skull", "snout", "side", "neck"])


def add_mouth(b):
    W, F = H.tube([(0, 0.0, -0.066, 0.02), (0, 0.03, -0.088, 0.025), (0, 0.058, -0.104, 0.017)], seg=18); b.add("tongue", (W, F), TONGUE, "head", fuse=False, surface="skin")
    for s in (1, -1):
        for i, (p, e, r) in enumerate((((0.017, 0.168, -0.034), (0.0175, 0.17, -0.058), 0.0062), ((0.032, 0.128, -0.031), (0.033, 0.13, -0.053), 0.0068), ((0.036, 0.066, -0.108), (0.036, 0.066, -0.086), 0.0075))):
            p, e = H(p[0] * s, *p[1:]), H(e[0] * s, *e[1:]); b.add(f"fang{i}{s}", outward(tube([p, (p + e) / 2, e], [r, r * 0.85, 0.0008], seg=10, per=4)), WHITE, "head", fuse=False, surface="shell")


LID = [(-1.05, -0.5), (-0.5, 0.05), (0.3, 0.6), (1.05, 0.95), (1.0, 0.1), (0.6, -0.75), (0.0, -0.95), (-0.6, -0.9)]


def places():
    return [(H(0.062 * s, 0.075, 0.001), H.way(s, 0.62, 0.12)) for s in (1, -1)]


def salamence(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k)
    add_head(b); tree = b.skin(0.0056); add_mouth(b); add_body(b)
    sibling("ponyta").crumbs(b.build(voxel=0.0068, smooth=4, band=0.004, wband=0.045), 30)
    add_tail(b); add_wings(b)
    hy.gaze(b, tree, places(), (0.03, 0.0165), LID, [(None, "#F1F4F5", None), (so.oval(0.2, 0.62, (-0.32, -0.2)), INK, None), (so.oval(0.075, 0.18, (-0.38, 0.05)), "#FFFFFF", None)], INK, brow=(0.0, 0.5), rim=1.12, line=0.34, fine=0.011, base=0.007)
    k.export(out)


if __name__ == "__main__":
    salamence(*args())
