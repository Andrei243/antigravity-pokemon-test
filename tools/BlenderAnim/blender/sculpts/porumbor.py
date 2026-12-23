# Porumbor, the general of the boulevard's pigeons (Carpathia No. 10216), sculpted from nothing on the skeleton and clips of
# the game's own export of it (sculptkit.py), on its first stage's frame (porumbel.py, through sibling("porumbel")):
#   blender --background --factory-startup --python sculpts/porumbor.py -- <the export's Porumbor.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10216-Porumbor.jpg) and its brief (CP-dex-4b, "216. Porumbor: a
# boulevard pigeon"): Porumbel grown into an old general: a great chest thrown out under a cape of feathers in falls, green,
# then violet, then green again with violet points; hung on it a gold leaf, a gold medal and a violet ribbon with its bars;
# gold epaulettes with a fringe of gold feathers on both shoulders; a small stern head, chin up, white brows down hard over
# orange eyes, and a crest curled back like a plume; long folded wings with the two bars; a long tail; thick pink feet.
# (The brief's statue is scenery and is left out.)
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, slab, srgb, inside, smoothstep, tri, unit, spline, outward, args, sibling

b = sibling("porumbel")
C, av, m, Fur, look, plume, mix, I = b.C, b.av, b.m, b.Fur, b.look, b.plume, b.mix, b.I
ROUND, LEAF, FINGER, UP = b.ROUND, b.LEAF, b.FINGER, b.UP
GREY, HEADC, HEADDK, WINGC, WINGLT, BELLY, UNDER, BAR = "#8791A8", "#77839A", "#616C83", "#8F9AB1", "#9FAAC0", "#BFC8DB", "#666D86", "#454A57"
GREEN, GREENLT, GREENDK, VIOLET, VIOLETLT, VIOLETDK = "#2E9C74", "#56D39A", "#256A60", "#7C58BE", "#9C80DC", "#51438C"
GOLD, GOLDLT, GOLDDK, WHITE, RIBBON, RIBBONDK = "#D9AC45", "#F2D27C", "#A57A2A", "#E4E8F0", "#A78FE4", "#46377C"
U, X0, GROUND, YAW = 0.00108, 515, 908, 9
VIEW = np.array([math.sin(math.radians(31.5)), -math.cos(math.radians(31.5)), 0.0])


def trunk(p):
    p.ball("body", 505, 600, (222, 236, 200), GREY, "body", rot=(-16, 0, 0))
    p.ball("breast", 420, 530, (202, 186, 194), GREY, "body", rot=(-14, 0, 0))
    p.ball("rump", 640, 660, (124, 186, 96), GREY, "tail", rot=(-8, 0, 0))
    p.d.add("neckroot", tube([p.at(444, 452), p.at(452, 372)], [172 * p.u, 146 * p.u]), GREY, "body")
    p.d.add("neck", tube([p.at(446, 430), p.at(454, 360), p.at(466, 292), p.at(472, 240)], [162 * p.u, 138 * p.u, 112 * p.u, 94 * p.u]), HEADC, "head")
    for s, n, px in ((1, "R", 538), (-1, "L", 505)):
        o = np.array([84 * s, 0, 0]) * p.u
        p.d.add(f"thigh{n}", tube([p.at(px, 700) + o * 0.9, p.at(px, 762) + o, p.at(px, 804) + o], [r * p.u for r in (92, 72, 42)]), UNDER, f"leg{n}")


def head(p):
    k = p.k; H = m.Head(p.d.out(p.at(472, 222)), -5, 3, p.u)
    k.add("skull", H.put(ell((0, 8, 2), (101, 104, 97))), HEADC, "head")
    k.add("muzzle", H.put(ell((0, -64, -22), (48, 46, 42))), HEADC, "head")
    for s, n in ((1, "R"), (-1, "L")):
        k.add(f"cheek{n}", H.put(ell((40 * s, -22, -40), (62, 66, 48))), HEADC, "head")
    low = lambda *P: [(x, y + 26, z) for x, y, z in P]
    b.bill(type("At", (), dict(put=lambda s, shp: H.put((np.asarray(shp[0]) * 0.98 + (0, 24, 2), shp[1])), o=H.at(0, 24, 2), M=H.M, s=H.s * 0.98))(), k, 0.86)
    return H


def crest(p, H):
    """A plume curled back from the crown and up at its end, and a shorter one under it; its plane leans to +X."""
    X = np.array([0.34, 0, 0]); q = lambda y, z: H.at(*(X * max(y - 40, 0) + (0, y, z)))
    for i, (L, R) in enumerate((([(40, 66), (96, 74), (146, 78), (182, 104), (184, 146), (166, 166)], (34, 33, 28, 23, 14, 2)), ([(62, 44), (112, 46), (156, 38), (186, 46), (200, 70)], (28, 27, 21, 14, 2)))):
        V, G, = m.tress([q(*a) for a in L], [r * p.u for r in R], H.way(1, -0.34, 0), 0.62, seg=14, per=6)[0]
        t = np.clip(((V - H.o) @ H.M / H.s)[:, 1] / 190, 0, 1)
        m.tint(p.k, f"crest{i}", (V, G), m.ramp(t, [(0, HEADC), (0.5, "#8894AB"), (1, "#A9B4C8")]), "head")


def skin(p, H):
    def f(P, D):
        x, px, py = p.seen(P); q = (P - H.o) @ H.M / H.s; a = p.d.back(P) / p.u; th = np.degrees(np.arctan2(a[:, 0], -a[:, 1])); D = np.array(D)
        hd = np.linalg.norm((q - (0, 0, -4)) / (120, 122, 112), axis=1) < 1.0
        D = mix(D, UNDER, (~hd) * smoothstep(690, 775, py))
        front = inside(np.abs(th) - np.interp(py, [500, 560, 640, 720, 768], [56, 60, 56, 46, 20]) - 6 * tri(py / 58.0), 2.4) * inside(py - 766 - 10 * tri(th / 16.0), 6)
        D = mix(D, BELLY, front * (~hd) * smoothstep(470, 500, py))
        D = mix(D, GREENDK, (~hd) * inside(py - 400 - 90 * (0.5 + 0.5 * np.cos(np.radians(th))) ** 1.4, 8) * inside(300 - py, 8) * (a[:, 1] < 130))
        return mix(D, HEADDK, hd * smoothstep(-46, -84, q[:, 2]) * 0.8)
    return f


def cape(p, F):
    way = (0, -0.04, -1); lie = dict(flick=0.12, ridge=0.14, wild=0.2, sharp=0.8, thick=7 * p.u, lift=7 * p.u); ln = lambda a, c: [a, a, a, a * 1.1, c, a * 1.1, a, a, a]
    G = [(0, GREENDK), (0.35, GREENDK), (0.6, GREEN), (0.82, GREENLT), (0.92, GREEN), (1, GREEN)]
    b.graded(p, F, "cape0", p.ring(452, 494, 432, 186, 186, -128, 128, 27, dip=1.4), way, 11, [50, 60, 70, 84, 108, 84, 70, 60, 50], 74, [(0, GREENDK), (0.3, GREEN), (0.74, "#2F9070"), (0.86, VIOLETDK), (0.94, VIOLET), (1, VIOLETLT)], "body", 1, **{**lie, "lift": 5 * p.u})
    b.graded(p, F, "cape1", p.ring(452, 432, 372, 172, 172, -186, 186, 27, dip=1.6), way, 13, ln(46, 62), 44, [(0, VIOLETDK), (0.35, VIOLETDK), (0.65, VIOLET), (1, VIOLETLT)], "body", 2, **lie)
    b.graded(p, F, "cape2", p.ring(454, 380, 340, 152, 150, -179, 193, 27, dip=1.5), way, 12, ln(50, 72), 40, G, "head", 3, **lie)
    b.graded(p, F, "cape3", p.ring(460, 334, 308, 130, 128, -186, 186, 27, dip=1.4), way, 11, ln(44, 60), 36, G, "head", 4, **lie)
    b.graded(p, F, "cape4", p.ring(466, 298, 280, 112, 110, -180, 192, 27, dip=1.3), way, 10, ln(36, 42), 28, [(0, HEADC), (0.35, HEADDK), (0.65, GREENDK), (0.9, GREENLT), (1, GREEN)], "head", 5, **lie)


def orders(p, F):
    """What hangs on its breast, a feather's breadth proud of the cape: places are the picture's."""
    def on(px, py, off):
        o = p.d.out(p.at(px, py)); q, n, _, _ = F.tree.ray_cast(tuple(o + VIEW * 1.2), tuple(-VIEW)); q, n = np.array(q), np.array(n)
        n = unit(*(n * 0.6 + VIEW * 0.4)); ex = unit(*np.cross(n, UP)) * -1; ez = np.cross(n, ex); ez = ez if ez[2] > 0 else -ez
        return q + n * off * p.u, unit(*np.cross(UP, n)), unit(*(UP - n * n[2])), n
    def flat(name, px, py, off, outline, colour, thick=9, surface="metal", scale=1.0):
        o, ex, ez, n = on(px, py, off); scale = scale * 1.18; p.k.add(name, slab([(x * scale * p.u, z * scale * p.u) for x, z in outline], o, ex, ez, thick * p.u), colour, "body", fuse=False, surface=surface)
    # the violet ribbon, its end cut in a swallow's tail, two bars across it
    flat("ribbon", 412, 530, 32, [(-30, 58), (30, 58), (31, -58), (0, -30), (-31, -58)], RIBBON, 9, "skin")
    for i, z in enumerate((30, 4)):
        flat(f"bar{i}", 412, 530, 37, [(-31, z + 7), (31, z + 7), (31, z - 7), (-31, z - 7)], RIBBONDK, 9, "skin")
    # the gold leaf
    LEAFY = [(-20, 40), (20, 40), (18, 16), (36, 8), (22, -10), (28, -28), (12, -28), (0, -56), (-12, -28), (-28, -28), (-22, -10), (-36, 8), (-18, 16)]
    flat("leaf", 326, 556, 30, LEAFY, GOLD, 11); flat("vein", 326, 556, 35, [(-4, 38), (4, 38), (3, -44), (-3, -44)], GOLDDK, 9)
    # a medal on its own short ribbon, and a disc on the far breast
    flat("ribbon2", 476, 498, 32, [(-24, 38), (24, 38), (24, -14), (0, -34), (-24, -14)], RIBBONDK, 9, "skin")
    for name, px, py, r in (("medal", 476, 552, 31), ("disc", 262, 488, 28)):
        o, ex, ez, n = on(px, py, 33); th = np.linspace(0, math.tau, 24, endpoint=False)
        p.k.add(name, slab([(math.cos(a) * r * p.u, math.sin(a) * r * p.u) for a in th], o, ex, ez, 12 * p.u), GOLD, "body", fuse=False, surface="metal")
        p.k.add(name + "boss", ell(o + n * 6 * p.u, np.array([r, r, r]) * 0.52 * p.u, sub=3), GOLDLT, "body", fuse=False, surface="metal")


def epaulettes(p):
    """A domed gold plate on each shoulder and a fringe of gold feathers fallen out round it."""
    G = [look([(0, GOLDDK), (0.4, c), (0.85, e), (1, GOLDLT)], heart=[(0, GOLDDK), (1, c)], shade=0.2) for c, e in ((GOLD, "#E5BE60"), ("#C99A38", GOLD))]
    c = p.at(566, 414) + np.array([190, 0, 0]) * p.u; t_ = math.radians(34)
    X, Y, N = np.array([math.cos(t_), 0, -math.sin(t_)]), np.array([0, 1.0, 0]), np.array([math.sin(t_), 0, math.cos(t_)])      # the plate's own way: it slopes out with the shoulder
    for i, a in enumerate(np.radians(np.linspace(-84, 100, 8))):
        e = X * math.cos(a) + Y * math.sin(a); L = (92, 104, 112, 116, 118, 116, 110, 98)[i]
        P = [c + (e * L * t - N * (6 + 16 * t ** 2) - UP * 16 * t ** 2) * p.u for t in (0.3, 0.55, 0.8, 1)]
        plume(p.d, f"fringe{i}", "wing{s}", P, 25 * p.u, G[i % 2], unit(*(N + e * 0.2)), LEAF, 14 * p.u, tilt=6, mirror=True, surface="metal", share=b.calm(0.3))
    disc = lambda r, h, up, sub: outward(((lambda V: c + (V[:, :1] * X * r + V[:, 1:2] * Y * r * 1.06 + (V[:, 2:] * h + up) * N) * p.u)(np.asarray(ell((0, 0, 0), (1, 1, 1), sub=sub)[0])), ell((0, 0, 0), (1, 1, 1), sub=sub)[1]))
    for name, shp, col in (("plate", disc(66, 19, 0, 4), GOLD), ("boss", disc(44, 17, 11, 3), "#E9C468")):       # they keep to the shoulder when the wing lifts
        p.d.add(name, shp, None, "wing{s}", tint=np.tile(srgb(col), (len(shp[0]), 1)), mirror=True, fuse=False, surface="metal", share=b.calm(0.3))


def wing(p):
    w = C.Fold(p.right, I((610, 450))[0], I((930, 700))[0], (180, 226, 226, 206, 170, 120), 130, sag=(16, 60))
    Q = [b.quill("#6C7488", "#7F889C"), b.quill("#565D70", "#6C7488")]
    w.row("quill", 4, I((680, 640), (740, 540)), I((880, 716), (944, 706), (926, 668), (890, 628)), 36, Q, -14, step=4.5, shape=FINGER, thick=16)
    T = [b.tips(WINGC, "#97A2B9", None, root=HEADDK), b.tips("#7F8AA1", WINGC, None, root=HEADDK)]
    w.row("tertial", 4, I((700, 630), (760, 550)), I((760, 716), (812, 708), (846, 684), (846, 648)), 38, T, -2, step=3, thick=16)
    v = b.Shield(p, (570, 440), 42, [(-14, 0), (8, 36), (48, 81), (121, 89), (195, 75), (261, 54), (314, 30), (336, -8)], [(-14, -8), (0, -67), (48, -105), (110, -130), (174, -133), (227, -118), (272, -92), (312, -56), (336, -20)], (190, 232, 250, 250, 238, 214), tuck=(26, 70))
    v.add("wing", lambda u: m.ramp(np.clip(u / 330, 0, 1), [(0, WINGLT), (0.5, WINGC), (1, "#828DA4")]), ((128, 182, BAR), (228, 270, BAR)))


def tail(p):
    T = [look([(0, UNDER), (0.35, a), (0.72, c), (1, "#565C6D")], bars=[(0.8, 1.01, "#4A4F5E")], heart=[(0, "#565C6D"), (1, a)], shade=0.18) for a, c in (("#727A8E", "#8790A5"), ("#666E82", "#7A8398"))]
    for i, (dx, dy, dz, L, h) in enumerate(((-0.1, 1, -0.24, 330, 38), (0.6, 0.9, -0.02, 306, 38), (0.05, 1, -0.24, 350, 40), (0.48, 0.92, -0.08, 336, 40), (0.2, 1, -0.2, 362, 41), (0.35, 0.96, -0.14, 356, 41))):
        e = unit(dx, dy, dz); o = p.at(660, 680) + np.array([dx * 70, 0, 0]) * p.u
        plume(p.d, f"tail{i}", "tail", [o, o + e * L * 0.5 * p.u + UP * 9 * p.u, o + e * L * p.u], h * p.u, T[i % 2], (0.55, -0.45, 0.78), FINGER, 14 * p.u, tilt=5, n=6)


def small(p, F, H):
    W = [look([(0, "#C8CFDC"), (0.4, WHITE), (1, "#F2F4F8")], shade=0.1)]
    n = 0
    for s in (1, -1):                                                   # the brows: white feathers laid back over each eye, from the bill up and out
        for i, (a, e, h) in enumerate((((33, -96, 28), (74, -76, 50), 12), ((40, -92, 32), (86, -58, 66), 14), ((52, -82, 40), (100, -36, 80), 14), ((64, -70, 44), (110, -12, 74), 13), ((74, -58, 38), (116, -4, 50), 11))):
            P = []
            for t in (0, 0.35, 0.7, 1):
                c = np.array(a) + (np.array(e) - np.array(a)) * t; q, nn = F.near(H.at(c[0] * s, c[1], c[2])); P.append(q + nn * (5 + 8 * math.sin(math.pi * t) + 12 * t ** 2) * p.u)
            plume(p.w, f"brow{n}", "head", P, h * p.u, W[0], H.way(0.62 * s, -0.7, 0.25), LEAF, 13 * p.u); n += 1
    K = [look([(0, HEADC), (0.4, "#8590A7"), (1, "#A2ADC2")], shade=0.12)]
    for j, (y, z, L) in enumerate(((0, -14, 40), (4, -34, 44), (0, -56, 38))):
        b.tufts(p, F, H, f"cheeks{j}", (98, y, z), (0.5, 0.8, 0.2 - 0.24 * j), (L,), 17, 0, K, n=1, lift=0.2, flick=0.3)
    b.smile(p, F, H, ((18, -106, -34), (36, -98, -33), (52, -86, -26)), 3.2)
    for n, x, px in (("R", 84, 538), ("L", -84, 505)):
        b.cuff(p, F, f"cuff{n}", f"leg{n}", px, x, ((790, 50, 7, 32), (748, 72, 7, 32)), (UNDER, "#6E758E"))


CUT = [(-1.0, -0.36), (-0.5, -0.02), (0.0, 0.3), (0.5, 0.6), (0.9, 0.74), (1.04, 0.24), (0.9, -0.36), (0.52, -0.8), (0.0, -0.96), (-0.5, -0.88), (-0.86, -0.66)]


def porumbor(src, out_path):
    k = Kit(src, coat="fur"); k.scale_ = 1.4; p = b.Left(k, U, X0, GROUND, YAW)
    trunk(p); H = head(p); F = Fur(k, 0.0085, 4, seed=216)
    cape(p, F); orders(p, F); epaulettes(p); small(p, F, H); crest(p, H); wing(p); tail(p)
    b.feet(p, F, (("R", 544, 86, 4, 804, 844), ("L", 498, 88, -8, 804, 844)), r=21, L=88, claw=38, shin=26)
    m.build(k, skin(p, H), voxel=0.0085, smooth=4, band=0.01, wband=0.026)
    E = av.eye_places(k, H, (62, -78, 12), (0.62, -0.78, 0.05))
    eye = av.round_eye([(0, "#FFC46A"), (0.45, "#F09A34"), (1, "#C96A1C")], b.INK, b.INK, at=(-0.14, -0.06), size=0.46, glint=((-0.32, 0.12, 0.18), (0.16, -0.36, 0.1)))
    k.eye_states(lambda s: av.lay_eyes(k, s, E, (30 * p.u, 28 * p.u), CUT, eye, HEADC, b.INK, rimwide=1.2, shut=1.0, line=0.18, rings=28, segs=80))
    k.export(out_path)


if __name__ == "__main__":
    porumbor(*args())
