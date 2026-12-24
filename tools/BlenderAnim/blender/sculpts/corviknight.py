# Corviknight sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/corviknight.py -- <the export's Corviknight.glb> <out.glb>
# From its 3D picture, laid out in its pixels, read in a mirror so that it faces as the others do, on the plane the game's front
# camera sees (tapukoko.py's Easel): a raven in plate. The helm comes down over the eyes in a scowling visor with horns along
# it, the beak its nose piece; the breast hangs in tiers like a gorget; the wings are folded into a cloak, stiff feathers as
# broad as shields under an upright collar, and reach back past the tail. Skirts of feather over bare grey shanks, dark talons.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, tube, srgb, smoothstep, unit, spline, hull, outward, args, sibling

tk = sibling("tapukoko"); hy, lx, lock, so, ball, Z, Head, Flank, pane, line, Easel = tk.hy, tk.lx, tk.lock, tk.so, tk.ball, tk.Z, tk.Head, tk.Flank, tk.pane, tk.line, tk.Easel
lit = sibling("regirock").lit
STEEL, STEELDK, STEELLT, EDGE, NIGHT, GREY, GREYDK, RED, INK = "#484570", "#2F2C50", "#605E92", "#8582B8", "#25223F", "#565C61", "#3B4045", "#EE2A34", "#0B0A0D"
q = 0.00172
YAW = 64


def bell(b, V, B, name, bone, L, teeth, colour, dark, seg=40, rows=9, deep=0.12, drop=0.0):
    """A skirt of plate round a line (X, Y, depth, radius in pixels), open below, its hem let down in points: teeth are (degrees
    round from the way he looks, share of the line's length further down, half width in degrees); drop is how far down it is all lit."""
    A = np.array(L, float); S = spline(A[:, :3], n=60); r = spline([(i, w, 0) for i, w in enumerate(A[:, 3])], n=60)[:, 1]; t = np.linspace(0, 1, 60); W, C = [], []
    T = np.linspace(0, 2 * math.pi, seg, endpoint=False); hem = np.array([0.80 + max([0.0] + [h * max(0.0, 1 - abs((math.degrees(a) - c + 180) % 360 - 180) / w) for c, h, w in teeth]) for a in T]); f, s = unit(*(B.F * (1, 1, 0))), unit(*(B.S * (1, 1, 0)))
    for inner in (0, 1):
        for i in range(rows):
            k = i / (rows - 1) if not inner else 1 - i / (rows - 1)
            for a, h in zip(T, hem):
                g = k * h; p = V.at(*[np.interp(g, t, S[:, j]) for j in range(3)]); w = np.interp(g, t, r) * q * (1 - deep * inner); W.append(p + (f * math.cos(a) + s * math.sin(a)) * w); e = 0.55 * smoothstep(0.80, 1.0, k); C.append(srgb(dark) if inner else (srgb(dark) * (1 - k) * 0.35 + srgb(colour) * (1 - (1 - k) * 0.35)) * (1 - e) + srgb(EDGE) * e)
    n, m = seg, 2 * rows; F = [[i * n + j, i * n + (j + 1) % n, ((i + 1) % m) * n + (j + 1) % n, ((i + 1) % m) * n + j] for i in range(m) for j in range(n)]
    b.add(name, outward((np.array(W), F)), None, bone, tint=np.array(C), fuse=False, surface="metal")


def add_body(b, V, B):
    V.flesh("trunk", "body", [(318, 104, -8, 38), (330, 140, -4, 52), (344, 186, 0, 64), (344, 240, 0, 70), (326, 292, -2, 62), (306, 330, -4, 46)], STEEL, seg=30); V.flesh("back", "body", [(320, 170, -8, 52), (292, 226, -8, 60), (264, 286, -8, 52), (236, 336, -8, 34)], STEELDK, seg=26)
    b.paint(lambda P: 0.7 * smoothstep(250, 320, V.pic(P)[1]), NIGHT, on=["trunk"])
    bell(b, V, B, "tier2", "body", [(340, 160, 0, 52), (344, 200, 0, 72), (342, 242, 0, 76), (334, 292, 0, 71), (322, 340, 0, 58)], [(0, 0.10, 60), (52, 0.0, 30), (180, 0.05, 80)], STEELDK, NIGHT)
    bell(b, V, B, "tier1", "body", [(334, 128, 0, 48), (344, 170, 0, 70), (346, 214, 0, 80), (342, 256, 0, 79), (334, 292, 0, 71)], [(26, 0.09, 60), (-60, 0.05, 50), (180, 0.05, 80)], STEEL, NIGHT)
    bell(b, V, B, "tier0", "body", [(320, 92, -4, 38), (332, 128, 0, 54), (344, 168, 0, 72), (348, 206, 0, 81), (346, 246, 0, 80), (340, 290, 0, 68)], [(8, 0.24, 40), (56, 0.03, 26), (-50, 0.03, 26), (90, 0.0, 30), (180, 0.02, 60)], STEEL, NIGHT)
    for i, (a, f, z, h) in enumerate(((62, 0, 18, 22), (-62, 0, 18, 22), (20, 0, -26, 20), (-20, 0, -26, 20))):          # the thorns of the gorget
        o = B.way(math.sin(math.radians(a)), math.cos(math.radians(a)), -0.15); c = V.at(336, 150 - z, 0); r = np.interp(150 - z, [128, 168, 206], [54, 72, 82]) * q; b.add(f"thorn{i}", outward(tube([c + o * (r - 8 * q), c + o * (r + h * 0.4 * q), c + o * (r + h * q)], np.array([15, 8, 0.6]) * q, seg=10, per=4)), STEELLT, "body", fuse=False, surface="metal")


def add_wings(b, V, F):
    """The near wing as the picture has it, and its double on the far side."""
    d = lambda lift: (lambda X, Y: 72 + lift - ((np.asarray(X, float) - 290) / 120) ** 2 * 26 - ((np.asarray(Y, float) - 235) / 130) ** 2 * 10)
    def plate(n, A, C, lift, c0=STEEL, tip=STEELDK, gleam=None, th=5.0, m=13, nn=26):
        def look(X, Y):
            y = np.array(A + C)[:, 1]; k = np.clip((Y - y.min()) / (np.ptp(y) + 1e-6), 0, 1)[:, None]; W = srgb(c0) * (1 - k ** 1.5) + srgb(tip) * k ** 1.5
            if gleam:
                g = np.exp(-(((np.stack([X, Y], 1) - gleam[:2]) / gleam[2:4]) ** 2).sum(1))[:, None] * 0.75; W = W * (1 - g) + srgb(STEELLT) * g
            return W
        for t, bone in (("R", "wingR"), ("L", "wingL")):
            on = V.on(d(lift)); at = on if t == "R" else (lambda X, Y, l, on=on: F.turn(on(X, Y, l))); pane(b, f"{n}{t}", bone, at, A, C, th * q, th * q, look, n=nn, m=m, surface="metal")
    # the flight feathers, long and dark, one over another
    plate("fly3", [(196, 300), (150, 340), (104, 378), (100, 388)], [(262, 330), (214, 372), (150, 396), (100, 389)], -26, STEELDK, NIGHT); plate("fly2", [(190, 262), (152, 306), (108, 348), (76, 370), (66, 384)], [(268, 318), (222, 350), (150, 378), (98, 386), (67, 386)], -15, STEELDK, NIGHT, (150, 330, 60, 18))
    plate("fly1", [(196, 240), (166, 286), (138, 322), (104, 354), (92, 366)], [(258, 300), (222, 334), (172, 352), (126, 366), (93, 367)], -6, STEEL, STEELDK)
    # the cloak: broad blades hung from the collar
    plate("cloak4", [(222, 160), (198, 192), (172, 236), (160, 274)], [(250, 168), (222, 214), (188, 254), (161, 275)], 2, STEELLT, STEEL); plate("cloak3", [(224, 162), (202, 206), (176, 250), (164, 293)], [(264, 172), (232, 232), (200, 272), (165, 294)], 5, STEEL, STEEL)
    plate("cloak2", [(236, 162), (222, 218), (196, 272), (186, 321)], [(298, 172), (276, 246), (244, 300), (187, 322)], 9, STEEL, STEEL, (246, 246, 30, 26)); plate("cloak1", [(276, 162), (266, 228), (240, 288), (225, 337)], [(342, 166), (337, 214), (318, 274), (276, 316), (226, 338)], 14, STEEL, STEEL, (304, 218, 34, 30))
    # the collar that stands up over the shoulder, and its rolled edge
    wall = lambda X, Y: d(16)(X, Y) + 10 * smoothstep(176, 126, np.asarray(Y, float)); A, C = [(219, 126), (240, 134), (270, 146), (305, 152), (341, 153)], [(222, 172), (250, 180), (285, 188), (315, 194), (339, 199)]
    for t, bone in (("R", "wingR"), ("L", "wingL")):
        g = F.turn if t == "L" else (lambda P: P); on = V.on(wall); pane(b, "wall" + t, bone, lambda X, Y, l, on=on, g=g: g(on(X, Y, l)), A, C, 5 * q, 5 * q, lambda X, Y: srgb(STEELDK) + (srgb(STEEL) - srgb(STEELDK)) * smoothstep(196, 150, Y)[:, None], n=30, m=11, surface="metal")
        R = [g(np.array([V.at(x, y, float(wall(x, y)))]))[0] for x, y in ((217, 126), (228, 125), (246, 135), (274, 147), (308, 153), (341, 154))]; b.add("rim" + t, outward(tube(R, np.array([5, 7, 7, 7, 7, 6.5]) * q, seg=12, per=5)), STEELLT, bone, fuse=False, surface="metal")
        for i, L in enumerate(([(251, 139), (254, 158), (252, 178)], [(293, 151), (292, 170), (293, 190)], [(252, 182), (238, 212), (222, 234)], [(292, 188), (287, 210), (278, 236)], [(262, 262), (246, 286), (228, 308)])):
            b.add(f"seam{t}{i}", outward(tube([g(np.array([V.at(x, y, float((wall if y < 200 and i < 2 else d(14))(x, y)) + 5.6)]))[0] for x, y in L], np.array([0.7, 1.5, 0.6]) * q, seg=6, per=5)), NIGHT, bone, fuse=False, surface="metal")


def add_tail(b, V, B):
    c = V.at(236, 336, -4); f, s = unit(*(B.F * (1, 1, 0))), B.S
    for i, a in enumerate((-20, 20, -10, 10, 0)):
        o = unit(*(-f * math.cos(math.radians(a)) + s * math.sin(math.radians(a)) - Z * 0.30)); L = [c, c + o * 60 * q, c + o * 104 * q, c + o * (146 - abs(a) * 0.9) * q]; lock(b, f"rect{i}", L, np.array([17, 23, 24, 5]) * q, Z, NIGHT if i < 2 else STEELDK, "tail", f=0.22, fuse=False, seg=12, surface="metal")


def add_legs(b, V, B):
    for t, bone, X, d, T in (("R", "legR", 0, 44, ((258, 300, 40), (252, 336, 41), (246, 366, 33), (242, 398, 12))), ("L", "legL", 96, -46, ((256, 300, 40), (252, 336, 41), (248, 366, 33), (245, 398, 12)))):
        P = [(x + X, y, d, r) for x, y, r in T]; hem = [(0, 0.10, 50), (60, 0.0, 30), (180, 0.12, 60)]
        bell(b, V, B, "skirtb" + t, bone, [(P[0][0], 312, d, 40), (P[1][0], 350, d, 45), (P[2][0], 380, d, 36), (P[3][0], 414, d, 16)], hem, STEELDK, NIGHT, seg=30); bell(b, V, B, "skirt" + t, bone, [(P[0][0] + 6, 288, d, 34), (P[0][0] + 2, 312, d, 46), (P[1][0], 340, d, 50), (P[2][0], 384, d, 42)], hem, STEEL, NIGHT, seg=30)
        V.flesh("thigh" + t, bone, [(P[0][0] + 14, 300, d * 0.8, 34), (P[1][0], 344, d, 34), (P[2][0] - 2, 370, d, 22)], NIGHT); ax = P[3][0] - (24 if t == "R" else 14); g = 500 + 0.17 * (V.slope * (ax - V.x0) + d) - 10
        V.flesh("shank" + t, bone, [(P[2][0], 366, d, 15), ((P[2][0] + ax) / 2, 400, d, 12.5), (ax - 2, 432, d, 12), (ax, g - 24, d, 14), (ax, g - 8, d, 13)], GREY); o = V.at(ax, g, d); f = unit(*(B.F * (1, 1, 0) + N_ * 0.35)); s = np.cross(Z, f)
        for i, a in enumerate((-34, 0, 34, 180)):
            r = math.radians(a); w = f * math.cos(r) + s * math.sin(r); e = 0.72 if a == 180 else 1.0; b.add(f"toe{t}{i}", tube([o + Z * 9 * q, o + w * 16 * e * q + Z * 5 * q, o + w * 34 * e * q + Z * 1 * q], np.array([12, 9.5, 8.5]) * q, seg=14, per=4), GREY, bone)
            K = [o + w * u * e * q + Z * h * q for u, h in ((26, 0), (40, 6), (54, 5), (70, -4), (82, -9.5))]; lock(b, f"talon{t}{i}", K, np.array([9, 13, 12, 7, 0.8]) * q, Z, STEEL, bone, f=0.85, fuse=False, seg=12, surface="metal")
    b.paint(lambda P: 0.5 * smoothstep(400, 372, V.pic(P)[1]), GREYDK, on=["shank"])


N_ = hy.View.N


def add_head(b, V, H):
    Q = lambda s, f, z: H(s * q, f * q, z * q); r = lambda *p: np.array(p) * q
    b.add("skull", H.ball(0, 0, 0, r(40, 46, 41)), STEEL, "head"); b.add("cheeks", H.ball(0, 22 * q, -10 * q, r(35, 40, 30)), STEEL, "head"); V.flesh("neck", "head", [(318, 96, -6, 36), (322, 122, -4, 42)], STEELDK)
    T = lambda n, L, c, f=1.0, fuse=False: lock(b, n, spline([Q(*p[:3]) for p in L], n=12), np.maximum(spline([(i, p[3], 0) for i, p in enumerate(L)], n=12)[:, 1], 0.6) * q, H.S, c, "head", f=f, fuse=fuse, seg=18, surface="metal")
    T("beak", [(0, 34, 2, 31), (0, 62, -1, 28), (0, 88, -5, 21), (0, 108, -12, 14), (0, 122, -23, 7), (0, 128, -34, 1)], STEELLT, 0.72); T("jaw", [(0, 30, -28, 27), (0, 56, -33, 22), (0, 82, -31, 15), (0, 104, -27, 8), (0, 114, -25, 1.5)], GREY, 0.8)
    P = lambda n, L, tones=(STEELDK, STEEL, STEELLT), seed=3: (lambda M: b.add(n, M, None, "head", tint=lit(M[0], M[1], tones, seed), fuse=False, surface="metal"))(hull([Q(*p) for p in L], merge=2))
    for s, t in ((1, "R"), (-1, "L")):
        g = lambda *L: [(s * x, y, z) for x, y, z in L]
        P("visor0" + t, g((38, 14, 13), (42, 34, 10), (38, 44, 48), (32, 34, 26), (30, 60, 30), (34, 62, 6), (14, 30, 38), (12, 60, 30)), (STEEL, STEELLT, EDGE)); P("visor1" + t, g((36, 52, 7), (32, 58, 30), (12, 58, 30), (12, 90, 24), (15, 100, 46), (18, 92, 8), (24, 84, -2), (8, 96, 4)), (STEEL, STEELLT, EDGE))
        P("cheekp" + t, g((38, -18, 14), (30, -44, 8), (40, 2, -34), (43, 14, -12), (37, 34, -22), (34, 46, -30), (28, 20, -36), (40, 0, 10), (42, 22, -4)), (STEELDK, STEEL, STEELLT), 5)
        T("horn" + t, [(s * 17, -14, 32, 13), (s * 19, -18, 46, 10), (s * 21, -17, 62, 0.8)], STEELDK, 0.8); T("hornb" + t, [(s * 26, -30, 16, 14), (s * 31, -42, 26, 9), (s * 34, -52, 32, 0.8)], STEEL, 0.7)
        P("lip" + t, g((33, 40, -26), (30, 60, -28), (22, 90, -26), (24, 84, -14), (32, 56, -14), (34, 44, -34)), (STEEL, STEELLT, EDGE), 7)
    T("crest0", [(0, 8, 34, 18), (0, 16, 52, 14), (0, 24, 76, 0.8)], STEEL, 0.6); T("crest1", [(0, -22, 30, 18), (0, -26, 48, 13), (0, -24, 68, 0.8)], STEEL, 0.6); T("crest2", [(0, 42, 34, 12), (0, 50, 44, 8), (0, 56, 56, 0.8)], STEELDK, 0.6)


def corviknight(src, out):
    k = Kit(src, coat="metal"); b = lx.Beast(k); V = Easel(b, q, 262, 500, flip=True, slope=0.40); B = Head(V, V.at(330, 236, 0), YAW); F = Flank(V, B); H = Head(V, V.at(320, 80, 4), 60, 2)
    add_head(b, V, H); face = b.skin(0.0076); add_body(b, V, B); add_wings(b, V, F); add_tail(b, V, B); add_legs(b, V, B); b.build(voxel=0.0095, smooth=3, band=0.004, wband=0.045)
    E = []
    for s in (1, -1):
        h = face.ray_cast(tuple(H(s * 0.3, 40 * q, 1 * q)), tuple(-H.S * s)); E.append((np.array(h[0]), unit(*(H.S * s * 0.92 + H.F * 0.36))))
    hy.gaze(b, face, E, (31 * q, 16 * q), [(-1.0, -0.35), (-0.3, 0.02), (0.4, 0.45), (1.0, 0.95), (1.02, 0.2), (0.7, -0.65), (0.1, -1.0), (-0.55, -0.85)], [(None, INK, None), (so.oval(0.23, 0.56, (-0.18, -0.28)), RED, RED), (so.oval(0.09, 0.22, (-0.18, -0.12)), "#FFFFFF", None)], INK, brow=(0.1, 0.4), rim=1.08, line=0.34, fine=0.0135, base=0.002, shut="#B9B6DA")
    k.export(out)


if __name__ == "__main__":
    corviknight(*args())
