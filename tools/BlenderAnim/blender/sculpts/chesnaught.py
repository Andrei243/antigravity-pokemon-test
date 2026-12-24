# Chesnaught sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/chesnaught.py -- <the export's Chesnaught.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a knight inside a walnut. The
# shell is a dome wider than he is, bound in green and red like a tabard, with two horns of spines out of the shoulders; the
# small stern face looks out of its hood in a white mane; long armoured arms, white and backed in green, end in three brown
# claws; banded legs like tree trunks.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
TAN, TANDK, TANLT, GREEN, GREENDK, GREENLT, REDC, WHITE, WHITEDK, BROWN, BROWNDK, BROWNLT, SEAM, INK = "#DCCB98", "#A8925E", "#F2E8C4", "#5FA046", "#35692A", "#8CC86C", "#D0203A", "#F6F6F4", "#C2C6C8", "#5E3A20", "#3A2212", "#7E5434", "#9A865A", "#141210"
q = 0.00206


def chesnaught(src, out):
    k = Kit(src, coat="shell"); b = lx.Beast(k); V = sibling("frogadier").pressed(170, 335, 0.72)(b, q, 252, 491, slope=-0.08)
    V.lump("shell", "body", 258, 264, -30, (116, 88, 84), TAN, 0, sub=5, fuse=True); V.lump("yoke", "body", 250, 264, 26, (74, 46, 44), TAN, 0, sub=4, fuse=True); V.flesh("trunk", "body", [(250, 300, 6, 48), (252, 338, 4, 46), (252, 366, 0, 46)], TAN, seg=28)
    V.lump("hood", "head", 244, 216, 38, (50, 38, 40), TAN, 0, sub=4, fuse=True); V.lump("face", "head", 240, 220, 58, (36, 34, 34), WHITE, 0, sub=4, fuse=True); face = b.skin(0.0090, 4); V.flesh("throat", "body", [(245, 244, 52, 23), (247, 272, 50, 21)], WHITE, seg=18)
    ARMS = {"armL": [(182, 262, -2, 27), (146, 286, 8, 27), (112, 318, 18, 32), (84, 346, 26, 34), (70, 366, 32, 26)], "armR": [(336, 266, 0, 29), (376, 292, 10, 32), (412, 326, 20, 36), (438, 352, 28, 32), (448, 366, 32, 25)]}
    for n, L in ARMS.items():
        V.flesh(n, n, L, WHITE, seg=24)
    V.flesh("legL", "legL", [(222, 366, 4, 36), (198, 398, 8, 29), (194, 434, 12, 26), (198, 468, 16, 26)], TAN, seg=24); V.flesh("footL", "legL", [(196, 472, 20, 24), (178, 480, 40, 18), (166, 486, 52, 12)], TAN, seg=18); V.flesh("legR", "legR", [(288, 366, 6, 40), (314, 398, 10, 34), (322, 434, 16, 30), (322, 468, 20, 30)], TAN, seg=24); V.flesh("footR", "legR", [(324, 474, 26, 28), (328, 484, 44, 22), (330, 490, 56, 15)], TAN, seg=18)
    V.flesh("tail", "body", [(270, 372, -40, 36), (298, 412, -62, 24), (334, 434, -76, 14), (368, 440, -84, 8), (396, 436, -90, 1.5)], TAN, seg=18); tree = b.skin(0.0110, 4)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; sun = lambda c, r, k_: (lambda P: k_ * np.exp(-(((np.stack(V.pic(P), 1) - c) / r) ** 2).sum(1)) * (D(P) > 0))
    b.paint(lambda P: 0.5 * smoothstep(-20, -110, D(P)), TANDK, on=["shell", "tail"]); b.paint(sun((292, 206), (34, 18), 0.7), TANLT, on=["shell", "hood"]); b.paint(lambda P: 0.45 * smoothstep(320, 372, Y(P)), TANDK, on=["trunk"]); b.paint(sun((314, 408), (14, 40), 0.6), TANLT, on=["legR"]); b.paint(sun((194, 400), (12, 36), 0.6), TANLT, on=["legL"])
    b.paint(lambda P: smoothstep(-2, 2, Y(P) - 286) * smoothstep(-34, -26, D(P)), BROWN, on=["shell"]); b.paint(lambda P: 0.6 * smoothstep(300, 340, Y(P)) * smoothstep(-34, -26, D(P)), BROWNDK, on=["shell"]); b.paint(lambda P: smoothstep(-2, 2, Y(P) - (322 - 0.0040 * (X(P) - 258) ** 2)), GREEN, on=["shell"])
    for n, A_, B_ in (("armL", [30, 48, 70, 104, 150, 200], [392, 350, 326, 304, 272, 246]), ("armR", [320, 360, 400, 440, 462, 480], [240, 256, 282, 314, 340, 392])):
        b.paint(lambda P, A_=A_, B_=B_: np.maximum(smoothstep(3, -3, Y(P) - np.interp(X(P), A_, B_)), smoothstep(-16, -24, D(P) - 12)), GREEN, on=[n])
    b.paint(lambda P: 0.4 * smoothstep(20, -14, D(P)), WHITEDK, on=["arm"]); b.paint(lambda P: smoothstep(2, -2, Y(P) - np.interp(X(P), [290, 330, 366, 396], [404, 430, 437, 440])), GREEN, on=["tail"]); b.paint(lambda P: smoothstep(-2, 2, D(P) - 26 - 0.0 * X(P)) * smoothstep(-2, 2, Y(P) - 466), BROWN, on=["footL"]); b.paint(lambda P: smoothstep(-2, 2, D(P) - 38) * smoothstep(-2, 2, Y(P) - 472), BROWN, on=["footR"]); b.paint(lambda P: 0.45 * smoothstep(238, 262, Y(P)), WHITEDK, on=["face", "throat"])
    M = lambda n, L, l=1.0, f=8.0, bone="body", t=tree, d=190: V.marks(n, bone, t, L, d=d, lift=l, fine=f)
    M("tabl", [([(150, 264), (152, 246), (160, 239), (172, 252), (181, 262), (183, 283), (199, 272), (193, 250), (189, 235), (193, 219), (204, 206), (213, 203), (207, 222), (206, 246), (213, 266), (222, 277), (206, 290), (186, 311), (172, 286), (160, 264)], GREEN)]); M("tabr", [([(274, 194), (292, 208), (303, 225), (306, 242), (300, 258), (291, 272), (308, 284), (318, 268), (331, 254), (346, 241), (358, 240), (369, 262), (350, 260), (331, 285), (313, 311), (290, 290), (274, 276), (288, 252), (290, 224), (282, 206)], GREEN)]); M("tabm", [([(206, 288), (222, 276), (250, 285), (273, 276), (292, 289), (270, 302), (249, 313), (226, 302)], GREEN)], 1.4)
    M("braid", [(line((214, 201), (200, 212), (191, 226), (189, 240), (193, 254), (200, 272), (184, 285), (176, 270), (166, 250), (158, 240), w=3.4), REDC), (line((268, 190), (290, 205), (303, 224), (307, 240), (301, 256), (292, 271), (308, 284), (318, 268), (332, 252), (346, 239), (358, 238), w=3.4), REDC)], 2.6, 7)
    for t, x, y in (("L", 178, 256), ("R", 316, 250)):
        dd = float(V.deep(np.array([tree.ray_cast(tuple(V.at(x, y, 190)), tuple(-V.N))[0]]))[0]); V.leaf("stud" + t, "body", [(x, y + 8, dd - 6, 17), (x + (-4 if t == "L" else 1), y, dd + 14, 12), (x + (-14 if t == "L" else 6), y - 14, dd + 34, 1)], TANDK if t == "L" else TAN, 0.9, seg=14, surface="shell")
    for n, L in (("L", [(196, 216, -24, 32), (170, 178, -34, 17), (143, 138, -44, 1.5)]), ("R", [(322, 216, -24, 34), (360, 176, -34, 17), (396, 138, -44, 1.5)]), ("Lb", [(212, 224, -80, 28), (190, 196, -116, 14), (170, 166, -146, 1.4)]), ("Rb", [(302, 224, -80, 28), (328, 196, -116, 14), (350, 166, -146, 1.4)])):
        V.leaf("spine" + n, "body", [(L[0]), (L[1]), (L[2])], TANLT if len(n) == 1 else TAN, 0.95, seg=16, surface="shell")
    F = lambda n, bone, L, c, f=0.55: V.leaf(n, bone, L, c, f, seg=10)
    for i, (x, y) in enumerate(((195, 212), (188, 231), (198, 245), (214, 257), (243, 266), (270, 257), (288, 248), (302, 228), (290, 210), (264, 196), (216, 196))):
        F(f"mane{i}", "head", [(240 + (x - 240) * 0.42, 222 + (y - 222) * 0.42, 74, 12), (240 + (x - 240) * 0.72, 222 + (y - 222) * 0.72, 78, 11), (x, y, 72, 0.9)], WHITE if i % 2 == 0 else "#E8EAEA")
    for i, (x, y) in enumerate(((207, 306), (211, 323), (224, 338), (239, 350), (259, 350), (275, 336), (291, 320), (288, 303))):
        F(f"bib{i}", "body", [(248 + (x - 248) * 0.3, 294, 54, 13), (248 + (x - 248) * 0.66, 294 + (y - 294) * 0.6, 57, 12), (x, y, 52, 0.9)], WHITE if i % 2 == 0 else "#E4E6E6")
    for n, bone, C in (("L", "armL", ([(54, 350, 48, 13), (48, 370, 56, 10), (40, 391, 58, 1)], [(84, 344, 58, 14), (78, 362, 66, 11), (68, 382, 68, 1)], [(64, 372, 54, 13), (63, 390, 62, 10), (63, 412, 64, 1)])), ("R", "armR", ([(434, 342, 64, 14), (430, 360, 72, 11), (426, 380, 74, 1)], [(443, 374, 60, 13), (443, 392, 68, 10), (441, 414, 70, 1)], [(462, 354, 50, 13), (470, 376, 56, 10), (473, 400, 58, 1)]))):
        for i, L in enumerate(C):
            F(f"claw{n}{i}", bone, L, BROWN if i != 1 else BROWNLT, 0.85)
    for i, (bone, L) in enumerate((("armL", [(96, 312, 6, 11), (86, 304, 2, 7), (75, 293, -2, 1)]), ("armL", [(66, 338, 8, 12), (58, 324, 4, 8), (48, 309, 0, 1)]), ("armR", [(412, 300, 4, 11), (422, 300, 0, 7), (433, 292, -4, 1)]), ("armR", [(444, 330, 8, 12), (454, 324, 4, 8), (463, 313, 0, 1)]))):
        F(f"thorn{i}", bone, L, GREENLT, 0.8)
    LN = lambda n, bone, P, d=190: V.marks(n, bone, tree, [(line(*p, w=1.6), SEAM) for p in P], d=d, lift=0.8, fine=8)
    LN("bandL", "legL", [((180, 384), (196, 396), (214, 402)), ((172, 424), (190, 431), (214, 424)), ((174, 454), (196, 458), (218, 462))]); LN("bandR", "legR", [((292, 402), (310, 390), (336, 384)), ((294, 434), (318, 442), (346, 432)), ((292, 466), (320, 464), (348, 463))])
    M("plate", [(sharp([(217, 202), (229, 200), (238, 191), (248, 200), (260, 200), (249, 213), (238, 219), (227, 212)]), BROWN), ], 1.0, 5, "head", face); M("gem", [(sharp([(228, 210), (238, 208), (249, 210), (238, 220)]), REDC)], 1.9, 5, "head", face); M("frown", [(line((225, 232), (232, 226), (244, 225), (254, 231), w=1.4), "#8A9094")], 0.9, 5, "head", face)
    b.build(voxel=0.0120, smooth=4, band=0.0055, wband=0.06)
    hy.gaze(b, face, eyes_at(V, face, ((260, 209, 0.45), (217, 210, -0.45))), (10 * q, 9.5 * q), [(-1.0, -0.6), (-0.2, 0.25), (0.6, 1.0), (1.0, 0.85), (0.92, -0.2), (0.4, -0.95), (-0.5, -0.95)], [(None, WHITE, None), (so.oval(0.42, 0.80, (-0.22, -0.10)), INK, None), (so.oval(0.12, 0.20, (-0.16, 0.18)), "#FFFFFF", None)], INK, brow=(0.05, 0.6), rim=1.20, line=0.55, fine=0.0085, base=0.0026)
    k.export(out)


if __name__ == "__main__":
    chesnaught(*args())
