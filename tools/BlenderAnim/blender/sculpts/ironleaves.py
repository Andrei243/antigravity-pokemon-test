# Iron Leaves sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ironleaves.py -- "<the export's Iron Leaves.glb>" <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (tapukoko.py's Easel): a stag that somebody
# built. A neck of three rings on a grey pipe carries a small white face under two green blades that sweep back like antlers, a
# rose dome between them full of sparks; rose leaves at the throat, polished shells at shoulder and haunch, and below them legs no
# thicker than they must be, each with a rose cuff and a black hoof it stands on the point of. Grey shows wherever shells part.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, outward, loop, args, sibling

tk = sibling("tapukoko"); hy, lx, so, ball, Z, oval, line, Easel = tk.hy, tk.lx, tk.so, tk.ball, tk.Z, tk.oval, tk.line, tk.Easel
sb = sibling("scorbunny"); sharp, eyes_at = sb.sharp, sb.eyes_at
GREEN, GREENDK, GREENLT, ROSE, ROSEDK, GREY, GREYDK, GREYLT, BLACK, WHITE, INK = "#3E9E42", "#28702E", "#66C662", "#F2436E", "#C22A54", "#B4B6BC", "#85888F", "#D6D8DC", "#343638", "#FBF8FA", "#1C1A1E"
q = 0.00202


def drum(b, n, bone, A, B, ra, rb, colour, seg=30, lip=0.10):
    """A tapering barrel from A to B with its edges eased."""
    A, B = np.array(A), np.array(B); a = unit(*(B - A)); x = unit(*np.cross(a, (0.3, 0.9, 0.2))); y = np.cross(a, x); T = np.linspace(0, 2 * math.pi, seg, endpoint=False); L = np.linalg.norm(B - A); e = lip * min(ra, rb); R = [(0, ra - e), (e, ra), (L * 0.5, (ra + rb) / 2), (L - e, rb), (L, rb - e)]
    W = [A + a * h + (x * math.cos(t) + y * math.sin(t)) * r for h, r in R for t in T]; F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(4) for j in range(seg)] + [list(range(seg))[::-1], [4 * seg + j for j in range(seg)]]; b.add(n, outward((np.array(W), F)), colour, bone, fuse=False, surface="metal")


def add_body(b, V):
    V.flesh("chest", "body", [(190, 216, 4, 30), (188, 240, 10, 41), (188, 268, 12, 44), (194, 292, 6, 34)], GREEN, seg=28); V.flesh("barrel", "body", [(208, 246, 0, 38), (246, 252, 0, 37), (284, 254, 0, 36), (314, 260, 0, 34), (334, 268, 0, 26)], GREEN, seg=26); V.lump("rump", "body", 300, 240, 0, (32, 27, 34), GREEN, 0, sub=4, fuse=True)
    n = lambda P: V.pic(P); b.paint(lambda P: 0.6 * smoothstep(262, 296, n(P)[1]) * (n(P)[0] > 215), GREENDK, on=["barrel"]); b.paint(lambda P: 0.55 * np.exp(-(((np.stack(n(P), 1) - (208, 226)) / (16, 22)) ** 2).sum(1)), GREENLT, on=["chest"]); b.paint(lambda P: 0.45 * smoothstep(222, 208, n(P)[1]), GREENLT, on=["barrel", "rump"])
    # the rings of the neck on their pipe
    V.roll("pipe", "neck", [(194, 216, 6, 15), (192, 170, 6, 14), (191, 112, 6, 13)], GREYDK, seg=18, per=4); D = lambda n, y0, y1, r0, r1, c=GREEN, bone="neck": drum(b, n, bone, V.at(194 - (205 - y0) * 0.02, y0, 6), V.at(194 - (205 - y1) * 0.02, y1, 6), r0 * q, r1 * q, c); D("collar0", 211, 202, 24, 22, GREYLT, "body"); D("ring0", 203, 177, 24.5, 20.5); D("gap0", 177, 173, 18, 18, GREYLT); D("ring1", 173, 151, 20.5, 18.5); D("gap1", 151, 146, 16, 16, GREYLT); D("ring2", 146, 118, 17.5, 16)
    for i, (P, w) in enumerate((([(280, 208, -6), (292, 176, -22), (307, 141, -30)], 12), ([(296, 208, 4), (310, 174, -2), (324, 137, -8)], 15), ([(308, 220, 16), (328, 190, 18), (351, 149, 16)], 15))):
        (x0, y0, d0), (x1, y1, d1), (x2, y2, d2) = P; V.leaf(f"plume{i}", "tail", [(x0, y0, d0, w * 0.75), (x1, y1, d1, w), ((x1 + x2) / 2, (y1 + y2) / 2 + 2, (d1 + d2) / 2, w * 0.95), (x2, y2, d2, 1.2)], (GREENDK, GREEN, "#48AC4A")[i], 0.32, seg=14, surface="metal")
    for s, d in (("R", 24), ("L", -26)):
        e = 1 if s == "R" else -1; V.roll("spine" + s, "body", [(306, 246, d, 14), (322, 242, d + 8 * e, 19), (350, 232, d + 14 * e, 14), (398, 214, d + 22 * e, 0.8)], GREEN, seg=16, surface="metal")
        for i in range(3):
            V.leaf(f"slat{s}{i}", "body", [(318 - i * 6, 256 + i * 18, d + 8 * e, 9), (290 - i * 3, 266 + i * 19, d + 16 * e, 11), (252, 278 + i * 20, d + 18 * e, 9)], (GREENLT, GREEN, GREENDK)[i], 0.36, seg=12, surface="metal")
    for s, o in (("R", 1), ("L", -1)):          # the leaves at the throat
        r, m, e = ((200, 156, 16), (246, 132, 18), (300, 104, 6)) if o > 0 else ((178, 152, 0), (160, 134, -14), (141, 110, -22)); k = 1.0 if o > 0 else 0.62; g = lambda a, c, t: tuple(np.array(a) * (1 - t) + np.array(c) * t)
        V.leaf("rose" + s, "neck", [(*r, 4 * k), (*g(r, m, 0.7), 14 * k), (*m, 18 * k), (*g(m, e, 0.45), 14 * k), (*e, 0.8)], ROSE, 0.42, seg=14, surface="metal"); V.leaf("sheath" + s, "neck", [(*r, 6 * k), (*g(r, m, 0.45), 15.5 * k), (*g(r, m, 0.9), 16.5 * k), (*g(m, e, 0.16), 3 * k)], GREENLT, 0.62, seg=14, surface="metal")


def add_legs(b, V):
    F = lambda n, bone, L, c=GREEN, sg=20: V.flesh(n, bone, L, c, seg=sg)
    G = lambda n, bone, L: V.roll(n, bone, L, GREEN, seg=24, per=8, surface="metal"); G("shR", "legR", [(240, 256, 30, 20), (242, 278, 36, 26), (238, 306, 40, 24), (228, 332, 42, 19), (218, 354, 40, 15), (208, 360, 40, 7)]); G("shL", "legL", [(160, 246, -14, 19), (150, 264, -12, 21), (156, 290, -10, 17), (170, 312, -6, 13.5), (166, 332, -2, 10), (160, 339, 0, 5)])
    F("haR", "hindR", [(338, 268, 22, 28), (340, 294, 26, 25), (346, 316, 26, 18), (352, 332, 26, 12)]); F("haL", "hindL", [(296, 276, -30, 26), (300, 298, -30, 21), (306, 314, -30, 14)])
    b.paint(lambda P: 0.55 * smoothstep(300, 350, V.pic(P)[1]) * (V.pic(P)[1] < 366), GREENDK, on=["haR", "haL"])
    # below the joint each leg is a sleeve, a rose cuff that rises behind, a shaft and a hoof
    for t, bone, J, S, w, H in (("R", "legR", (231, 352, 42), (233, 382, 42), 1.0, [(236, 408, 42, 17), (232, 440, 42, 15.5), (226, 470, 44, 13), (217, 492, 48, 10.5), (204, 507, 54, 4)]), ("L", "legL", (184, 326, -4, ), (194, 352, -4), 0.86, [(202, 376, -4, 17), (205, 414, -4, 15), (204, 450, -2, 12.5), (199, 478, 2, 10), (188, 496, 6, 4)]), ("HR", "hindR", (354, 330, 26), (357, 346, 26), 0.9, [(357, 362, 26, 17), (352, 400, 26, 15), (344, 436, 28, 12.5), (334, 466, 32, 10), (320, 482, 38, 4)]), ("HL", "hindL", (308, 312, -30), (309, 326, -30), 0.8, [(309, 342, -30, 17), (307, 384, -30, 15), (302, 422, -28, 12.5), (294, 452, -24, 10), (281, 468, -18, 4)])):
        drum(b, "pin" + t, bone, V.at(*J), V.at(*S), 12 * w * q, 11 * w * q, GREYLT if t[0] == "H" else GREENDK, seg=20); V.flesh("shaft" + t, bone, [(S[0], S[1] - 2, S[2], 15 * w)] + [(x, y, d, r * w) for x, y, d, r in H], GREEN, seg=18)
        m = H[len(H) - 3]; b.paint(lambda P, m=m, H=H: (lambda x, y: smoothstep(-1.5, 1.5, y - (m[1] - 14 + 1.55 * np.abs(x - np.interp(y, [h[1] for h in H], [h[0] for h in H]) + 5))))(*V.pic(P)), BLACK, on=["shaft" + t])
        c = V.at(H[0][0], H[0][1] - 4, H[0][2]); r = H[0][3] * w * 1.10 * q; hi = (18 if t[0] != "H" else 13) * q; T = np.linspace(0, 2 * math.pi, 30, endpoint=False); f, s = unit(*(-V.E * 0.72 + V.N * 0.70)), None; f = unit(*(f * (1, 1, 0))); s = np.cross(Z, f)
        b.add("cuff" + t, outward(loop([c + (f * math.cos(a) + s * math.sin(a)) * r * (1 + 0.10 * (1 - math.cos(a)) / 2) - Z * hi * math.cos(a) for a in T], 4.6 * w * q, seg=10, per=2)), ROSE, bone, fuse=False, surface="metal")
        for i, a in enumerate((0.5, -0.9, 2.2)):
            p = c + (f * math.cos(a) + s * math.sin(a)) * r * 1.06 - Z * hi * math.cos(a) + (f * math.cos(a) + s * math.sin(a)) * 4.0 * w * q; b.add(f"spark{t}{i}", outward(ball(p, np.array((1.7, 1.7, 1.7)) * q, V.E, Z, sub=1)), WHITE, bone, fuse=False, surface="skin")


def add_head(b, V):
    V.lump("face", "head", 184, 87, 13, (29, 21, 28), GREYLT, 8, sub=4, fuse=True); V.lump("nape", "head", 200, 82, -4, (31, 27, 30), GREEN, 0, sub=4, fuse=True); V.flesh("throat", "head", [(192, 122, 6, 16), (194, 104, 4, 18), (204, 84, -4, 24), (222, 70, -10, 18), (244, 58, -14, 10)], GREENDK); b.paint(lambda P: 0.6 * smoothstep(92, 108, V.pic(P)[1]), GREYDK, on=["face"])
    V.lump("dome", "head", 189, 57, 0, (37, 31, 31), ROSE, -14, sub=5)
    for i, (x, y, w) in enumerate(((206, 27, 3.0), (212, 33, 2.0), (175, 39, 2.2), (173, 70, 3.2), (159, 80, 2.4), (190, 48, 1.8), (222, 42, 2.0), (182, 56, 1.6))):
        h = V.tree("dome").ray_cast(tuple(V.at(x, y + 2, 80)), tuple(-unit(*(V.N + 0.17 * Z)))); b.add(f"glint{i}", outward(ball(np.array(h[0]), np.array((w, w, w)) * 0.8 * q, V.E, Z, sub=1)), WHITE, "head", fuse=False, surface="skin") if h[0] is not None else None
    S = lambda n, A, C, d, c=GREEN, th=4.4: V.fin(n, "head", A, C, c, d, th, n=60, m=11, back=GREENDK, surface="metal")
    look = lambda X, Y: srgb(GREEN) + (srgb("#52B252") - srgb(GREEN)) * smoothstep(60, 24, Y)[:, None]; dr = lambda X, Y: np.interp(X, [150, 176, 206, 240, 290, 345, 386], [44, 47, 44, 32, 6, -18, -32]); S("bladeR", [(151, 97), (166, 82), (188, 64), (212, 48), (238, 36), (290, 31), (334, 27), (344, 18), (364, 14), (380, 17), (386, 22)], [(151, 99), (170, 90), (192, 78), (214, 70), (250, 61), (290, 54), (330, 46), (352, 41), (370, 34), (380, 28), (386, 23)], dr, look)
    dl = lambda X, Y: np.interp(Y, [0, 16, 40, 70, 98], [-34, -30, -8, 24, 44]); S("bladeL", [(150, 99), (144, 76), (136, 50), (124, 28), (113, 11), (116, 4)], [(152, 97), (157, 74), (168, 48), (160, 27), (141, 15), (147, 7)], dl, look); V.leaf("tipL", "head", [(116, 9, -34, 4), (130, 6, -34, 7), (147, 7, -33, 3)], GREEN, 0.6)


def ironleaves(src, out):
    k = Kit(src, coat="metal"); b = lx.Beast(k); V = Easel(b, q, 240, 496, slope=-0.72); add_head(b, V); face = b.skin(0.0072, 3); add_body(b, V); chest = b.skin(0.0090, 3)
    V.marks("breast", "body", chest, [(sharp([(184, 232), (191, 250), (201, 270), (211, 286), (208, 300), (196, 306), (182, 302), (168, 290), (157, 272), (153, 252), (156, 240), (160, 262), (167, 279), (175, 254)]), GREYLT)], d=110, lift=2.4, fine=8); V.marks("seam", "body", chest, [(line((195, 268), (187, 282), (189, 302), w=1.8), GREYDK), (line((166, 281), (172, 292), (182, 301), w=1.8), GREYDK)], d=110, lift=4.2, fine=5)
    V.marks("strip", "head", face, [(sharp([(180, 88), (184, 80), (196, 73), (212, 70), (208, 80), (196, 86)]), INK)], d=100, lift=1.2, fine=5); add_legs(b, V); tree = b.skin(0.0090, 3)
    V.marks("haunch", "under", tree, [(sharp([(320, 262), (336, 256), (349, 262), (350, 284), (340, 304), (326, 312), (316, 296), (314, 276)]), GREYLT)], d=110, lift=1.8, fine=8); V.marks("ribs", "under", tree, [(line((316, 270), (332, 266), (344, 258), w=1.6), GREYDK), (line((321, 304), (338, 298), (349, 282), w=1.6), GREYDK)], d=110, lift=3.4, fine=5)
    b.build(voxel=0.0090, smooth=3, band=0.003, wband=0.028)
    hy.gaze(b, face, eyes_at(V, face, ((193, 80, 0.45), (163, 90, -0.75))), (13.5 * q, 7.0 * q), [(-1.0, -0.8), (-0.3, 0.1), (0.4, 0.65), (1.0, 1.0), (0.95, 0.2), (0.5, -0.5), (-0.3, -0.95)], [(None, INK, None), (so.oval(0.30, 0.62, (0.05, 0.0)), ROSE, ROSE), (so.oval(0.10, 0.30, (0.05, 0.05)), INK, None)], INK, brow=(0.05, 0.6), rim=1.12, line=0.5, fine=0.0076, base=0.0040, shut=ROSE)
    k.export(out)


if __name__ == "__main__":
    ironleaves(*args())
