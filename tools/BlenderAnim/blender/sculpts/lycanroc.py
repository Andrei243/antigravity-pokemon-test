# Lycanroc, the Midday Form, sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/lycanroc.py -- <the export's Lycanroc.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (tapukoko.py's Easel): a wolf about to
# spring. The chest is down between the forelegs, one flung out ahead, the haunches high behind and the tail up over
# them like a wave; a broad fox face low to the ground with blue eyes under straight brows, cheeks in points; and round
# the neck a white mane that stands on end, with splinters of dark rock growing out of it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, hull, outward, args, sibling

tk = sibling("tapukoko"); hy, lx, lock, so, ball, Z, Head, laid, Flank, line, oval, Easel = tk.hy, tk.lx, tk.lock, tk.so, tk.ball, tk.Z, tk.Head, tk.laid, tk.Flank, tk.line, tk.oval, tk.Easel
lit = sibling("regirock").lit
TAN, TANLT, TANDK, WHITE, WHITEDK, ROCK, ROCKLT, ROCKDK, PINK, BLUE, INK = "#CDA28C", "#E2BCA8", "#A57A66", "#F5F4F4", "#CBC7CA", "#5E554C", "#7A7065", "#3D3630", "#F0A5B6", "#4A9FE0", "#1B1A1C"
q = 0.00136
LEGS = {"legL": ([(206, 376, -16, 34), (190, 408, -18, 27), (166, 438, -18, 17), (136, 458, -18, 12.5), (108, 476, -18, 11.5), (88, 490, -17, 13)], (66, 498, -16), 1.05), "legR": ([(286, 350, 16, 36), (306, 376, 19, 29), (312, 402, 20, 20), (308, 432, 20, 13), (303, 458, 20, 11.5), (300, 474, 20, 13.5)], (272, 486, 24), 1.05),
        "hindL": ([(322, 326, -16, 34), (306, 366, -20, 24), (292, 404, -22, 13), (286, 436, -22, 10), (284, 460, -22, 10.5), (281, 474, -22, 12)], (258, 482, -20), 0.9), "hindR": ([(366, 312, 14, 46), (386, 340, 18, 40), (412, 364, 20, 25), (430, 390, 20, 15), (436, 420, 20, 11.5), (441, 446, 20, 12), (440, 458, 20, 13.5)], (415, 468, 24), 1.0)}


def add_body(b, V):
    V.flesh("trunk", "body", [(218, 338, 0, 50), (252, 322, 0, 50), (290, 306, 0, 43), (326, 300, 0, 40), (356, 300, 0, 40), (380, 312, 0, 30)], TAN, seg=28)
    for t, (L, foot, k) in LEGS.items():
        V.flesh(t, t, L, TAN, seg=22); X, Y, d = foot; X0, Y0, d0, w0 = L[-1]
        V.flesh("foot" + t, t, [(X0 + 2, Y0 + 3, d0, 13 * k), ((X + X0) / 2, (Y + Y0) / 2, (d + d0) / 2, 13 * k), (X, Y - 1, d, 10.5 * k)], WHITE, seg=18); e = unit(*(V.at(X, Y, d) - V.at(X0, Y, d0))); s = np.cross(Z, e)
        for i in (-1, 0, 1):                       # three toes, a claw of rock on each
            c = V.at(X, Y, d) + s * i * 9.5 * k * q - e * abs(i) * 4 * q; b.add(f"toe{t}{i}", ball(c, np.array((7, 12, 8.5)) * k * q, s, Z), WHITE, t)
            A = [c + e * 2 * q + s * a * 6.4 * k * q + Z * z * q for a, z in ((-1, -7), (1, -7), (-0.9, 2), (0.9, 2), (0, 8.5))] + [c + e * (24 + 2 * (i == 0)) * k * q - Z * 8 * q, c + e * 12 * k * q + Z * 5 * q]; W, F = hull(A, merge=4); b.add(f"claw{t}{i}", (W, F), None, t, tint=lit(W, F, (ROCKDK, ROCK, ROCKLT), i + 2), fuse=False, surface="shell")
    def sock(P):
        X, Y = V.pic(P); n = P @ V.N / q - V.K(X); f = np.maximum(smoothstep(3, -3, X - np.interp(Y, [420, 455], [148, 140])) * (n < 2), smoothstep(-3, 3, Y - np.interp(X, [292, 302, 316], [398, 406, 446])) * (n > 0) * (X < 335) * (X > 230)); f = np.maximum(f, smoothstep(-3, 3, Y - 402) * (n < 0) * (X > 262) * (X < 330)); return np.maximum(f, smoothstep(-3, 3, X - np.interp(Y, [320, 350, 380, 400], [404, 414, 426, 410])) * (n > 0) * (X > 395))
    b.paint(sock, WHITE, on=["leg", "hind"]); b.paint(lambda P: 0.6 * smoothstep(-2 * q, -30 * q, (P @ V.N) - V.K(V.pic(P)[0]) * q), TANDK, on=["trunk"]); b.paint(lambda P: 0.45 * smoothstep(332, 350, V.pic(P)[1]) * (V.pic(P)[0] > 250) * (V.pic(P)[1] < 372), TANDK, on=["trunk", "legL", "hindL"])


def add_tail(b, V):
    w = lambda n, L, c=WHITE, **kw: V.flesh(n, "tail", L, c, seg=24, surface="fur", **kw); w("tail", [(366, 272, 0, 21), (366, 244, 0, 26), (376, 216, 0, 32), (398, 202, 0, 33), (424, 212, 0, 38), (438, 246, 0, 40), (442, 288, 0, 33), (446, 326, 0, 22), (448, 352, 0, 16)])
    P = lambda n, L, c=WHITE: V.leaf(n, "tail", L, c, 0.6); P("tail0", [(442, 330, 0, 18), (450, 360, 0, 14), (472, 382, 0, 0.8)]); P("tail1", [(438, 344, -4, 15), (446, 380, -4, 12), (464, 404, -4, 0.8)], WHITEDK); P("tail2", [(424, 192, 0, 14), (440, 188, 0, 9), (459, 190, 0, 0.8)]); P("tail3", [(456, 262, 2, 18), (466, 292, 2, 12), (460, 316, 2, 0.8)]); P("tail4", [(400, 178, 4, 12), (420, 176, 4, 9), (446, 182, 4, 0.8)]); P("tail5", [(432, 330, 4, 15), (426, 366, 4, 11), (432, 396, 4, 0.8)], "#E6E3E5")
    b.paint(lambda Q: 0.6 * np.maximum(smoothstep(396, 470, V.pic(Q)[0]) * smoothstep(190, 260, V.pic(Q)[1]), smoothstep(0, -34 * q, Q @ V.N - V.K(V.pic(Q)[0]) * q)), WHITEDK); b.build(voxel=0.0076, smooth=4, name="brush", surface="fur", band=0.004, wband=0.03)


def add_mane(b, V):
    V.lump("mane", "body", 232, 316, 4, (56, 60, 54), WHITE, 14, sub=4, surface="fur"); V.lump("bib", "body", 214, 372, 4, (36, 44, 34), WHITE, 0, sub=3, surface="fur")
    P = lambda i, L, c=WHITE, f=0.5: V.leaf(f"lock{i}", "body", L, c, f); GREY_ = "#E3E0E3"
    for i, (L, c) in enumerate((([(214, 292, 26, 22), (222, 256, 30, 20), (232, 234, 26, 11), (230, 215, 22, 0.8)], WHITE), ([(196, 296, 22, 18), (184, 276, 24, 14), (174, 247, 20, 0.8)], WHITE), ([(256, 292, 30, 22), (270, 264, 30, 16), (278, 238, 24, 0.8)], WHITE), ([(262, 306, 38, 26), (286, 292, 40, 18), (303, 274, 34, 0.8)], WHITE), ([(254, 322, 46, 28), (276, 316, 48, 20), (300, 298, 42, 0.8)], GREY_), ([(240, 334, 50, 28), (276, 338, 52, 20), (313, 340, 44, 0.8)], WHITE), ([(238, 358, 44, 26), (262, 376, 46, 18), (286, 386, 38, 0.8)], GREY_), ([(238, 372, 32, 26), (250, 404, 32, 20), (252, 438, 26, 0.8)], GREY_), ([(222, 382, 30, 24), (226, 420, 30, 18), (223, 457, 24, 0.8)], WHITE), ([(204, 384, 20, 20), (206, 412, 22, 13), (210, 440, 18, 0.8)], WHITE), ([(256, 366, 26, 22), (266, 396, 24, 15), (264, 422, 18, 0.8)], WHITE))):
        P(i, L, c)
        if i not in (0, 9):                         # the far side bristles too
            P(f"b{i}", [(X, Y - 3, -d, w) for X, Y, d, w in L], WHITEDK)
    for i, L in enumerate(([(206, 268, -14, 18), (208, 240, -18, 14), (214, 216, -18, 0.8)], [(246, 280, -8, 20), (254, 252, -12, 15), (258, 226, -12, 0.8)])):
        P(f"t{i}", L, WHITEDK)


def add_rocks(b, V):
    R = lambda n, L, seed: (lambda S: b.add(n, S, None, "body", tint=lit(np.array(S[0]), S[1], (ROCKDK, ROCK, ROCKLT), seed), fuse=False, surface="shell"))(hull([V.at(*p) for p in L], merge=4))
    for s in (1, -1):
        o = lambda d: d * s + (0 if s > 0 else -4); t = "n" if s > 0 else "f"
        R("shard0" + t, [(202, 288, o(42)), (220, 300, o(44)), (216, 284, o(56)), (240, 278, o(46)), (246, 270, o(36)), (224, 260, o(36)), (240, 262, o(56)), (266, 228, o(40)), (214, 290, o(24))], 1); R("shard1" + t, [(228, 366, o(52)), (238, 388, o(48)), (244, 372, o(66)), (256, 366, o(52)), (272, 392, o(52)), (300, 398, o(46)), (240, 376, o(34))], 2)
    P = V.leaf; P("ruffT", "body", [(240, 268, 0, 18), (252, 246, 0, 12), (262, 230, -2, 0.8)], "#E3E0E3")
    R("shard2", [(268, 280, 10), (290, 278, 8), (280, 272, 20), (292, 252, 6), (280, 276, -8)], 3); R("shard3", [(118, 304, -30), (134, 300, -30), (134, 288, -30), (112, 290, -22), (112, 290, -42), (91, 266, -34)], 4); R("shard5", [(226, 262, -4), (246, 268, -4), (238, 266, 12), (238, 264, -20), (250, 226, -8)], 6)


def add_head(b, V, H):
    r = lambda *p: np.array(p) * q; b.add("skull", H.ball(0, -4 * q, 6 * q, r(50, 50, 45)), TAN, "head"); b.add("cheeks", H.ball(0, 8 * q, -14 * q, r(47, 42, 33)), TAN, "head"); b.add("muzzle", H.tube([(0, 26 * q, -20 * q, 27 * q), (0, 52 * q, -28 * q, 18.5 * q), (0, 70 * q, -30 * q, 12.5 * q)], seg=24), WHITE, "head"); b.add("chin", H.ball(0, 40 * q, -40 * q, r(20, 26, 10)), WHITE, "head")
    def mask(P):                                    # white round each eye, up over the brow and down into the muzzle
        s, f, z = (v / q for v in H.back(P)); s = np.abs(s); return lx.poly_mask(s, z, [(4, -14), (12, -6), (13, 26), (36, 16), (41, -2), (38, -20), (26, -32), (0, -44), (0, -16)], edge=2.0) * (f > 4)
    b.paint(mask, WHITE, on=["skull", "cheeks"]); b.paint(lambda P: 0.55 * smoothstep(-34 * q, -52 * q, H.back(P)[2]), WHITEDK, on=["muzzle", "chin", "cheeks"])
    b.paint(lambda P: (lambda h: 0.6 * np.exp(-(h[0] / (12 * q)) ** 2) * smoothstep(-6 * q, 10 * q, h[2]) * (h[1] > 0))(H.back(P)), TANLT, on=["skull"])
    b.add("nose", outward(H.ball(0, 81 * q, -25 * q, r(11.5, 9.5, 9))), INK, "head", fuse=False, surface="shell")
    for s in (1, -1):
        K = lambda n, L, c, f=0.5, ax=None: lock(b, f"{n}{s}", spline([H(s * x * q, y * q, z * q) for x, y, z, w in L], n=8), np.maximum(spline([(i, p[3], 0) for i, p in enumerate(L)], n=8)[:, 1], 0.6) * q, H.F if ax is None else ax, c, "head", f=f, fuse=False, seg=14, surface="fur")
        K("cheekA", [(34, -2, 22, 18), (56, -10, 22, 13), (78, -18, 20, 0.7)], TAN); K("cheekB", [(34, 4, -4, 24), (66, -2, -10, 18), (98, -12, -18, 0.7)], TAN); K("cheekC", [(28, 10, -24, 20), (52, 6, -36, 14), (74, 0, -48, 0.7)], TAN); K("cheekD", [(14, 14, -34, 14), (24, 10, -52, 9), (30, 6, -68, 0.7)], TANDK)
        e = unit(*(H.F * 0.9 + H.S * s * 0.42)); K("ear", [(27, -6, 28, 25), (33, -9, 50, 26), (39, -13, 76, 17), (45, -18, 106, 1)], TAN, 0.4, e); K("eartip", [(38, -12, 70, 9), (39.6, -13.6, 77, 14.4), (41.4, -15, 88, 10.6), (43.2, -16.6, 98, 6), (45.4, -18.4, 109, 0.8)], ROCK, 0.46, e); K("earin", [(28, 3, 34, 13), (33.5, 1, 50, 15), (37, -3, 66, 9), (39.6, -6, 80, 0.7)], PINK, 0.32, e)


def lycanroc(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = Easel(b, q, 262, 488, slope=-0.7); H = Head(V, V.at(138, 344, 14), 17, 8); add_head(b, V, H); face = b.skin(0.0054); add_body(b, V); add_mane(b, V); add_rocks(b, V); E = []
    for s in (1, -1):
        d = H.way(s * 0.28, 1, -0.02); h = face.ray_cast(Vector(H(s * 25.5 * q, 0, -5 * q) + d * 0.2), Vector(-d)); E.append((np.array(h[0]), d))
    b.build(voxel=0.0061, smooth=4, band=0.0032, wband=0.05)
    L = [(-1.0, -0.72), (-0.45, -0.1), (0.25, 0.55), (0.75, 1.0), (1.0, 0.45), (0.95, -0.25), (0.55, -0.85), (-0.1, -1.0), (-0.65, -0.95)]
    hy.gaze(b, face, E, (16.5 * q, 15.5 * q), L, [(None, WHITE, None), (so.oval(0.74, 0.86, (0.06, -0.12)), BLUE, None), (so.oval(0.3, 0.36, (0.0, -0.06)), INK, None), (so.oval(0.16, 0.16, (-0.18, 0.12)), "#FFFFFF", None)], INK, brow=(0.1, 0.45), rim=1.13, line=0.3, fine=0.008, base=0.0022)
    add_tail(b, V); k.export(out)


if __name__ == "__main__":
    lycanroc(*args())
