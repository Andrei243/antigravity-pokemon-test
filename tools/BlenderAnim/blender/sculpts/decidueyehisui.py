# Decidueye-Hisui sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/decidueyehisui.py -- <the export's Decidueye-Hisui.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a wandering master of the open
# hand. The hat is a thatch of red feathers with an orange crown and a white topknot, and one ringed eye looks out from under
# it; a red collar of leaves with an amber brooch; white trousers that end in feather gaiters over black feet; one wing thrown up
# with the fist at its end, showing its yellow darts, and the other hanging like a cloak.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

import sculptkit; sculptkit.share_siblings()          # the long line it borrows from is read once
nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
strand = sibling("zoroarkhisui").strand
WHITE, WHITEDK, RED, REDDK, REDLT, ORANGE, YELLOW, BROWN, BROWNDK, BROWNLT, OLIVE, OLIVEDK, BLACK, INK = "#F6F4F0", "#C8C2BA", "#D8141E", "#8E0A14", "#F0444A", "#F49C20", "#F8C42C", "#B48644", "#805C28", "#CCA462", "#5E4C22", "#3E3214", "#22282A", "#101214"
q = 0.00144


def decidueyehisui(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = Low(b, q, 212, 502, slope=-0.08)
    V.lump("skull", "head", 208, 178, 2, (45, 35, 38), WHITE, 0, sub=4, fuse=True); face = b.skin(0.0062, 4); V.flesh("neck", "head", [(208, 200, 0, 27), (206, 226, 0, 30)], WHITE, seg=20)
    V.flesh("trunk", "body", [(204, 238, 0, 33), (202, 272, 0, 38), (208, 308, 0, 46), (214, 336, 0, 44)], WHITE, seg=28); V.flesh("legL", "legL", [(192, 338, 6, 34), (182, 368, 10, 24), (174, 402, 12, 20), (168, 430, 14, 25), (168, 448, 14, 27)], WHITE, seg=22); V.flesh("legR", "legR", [(242, 340, 6, 34), (260, 372, 10, 24), (268, 406, 12, 21), (278, 434, 14, 27), (280, 452, 14, 29)], WHITE, seg=22)
    V.flesh("armR", "wingR", [(246, 246, 2, 24), (286, 262, 8, 33), (332, 262, 14, 39), (366, 232, 20, 38), (380, 190, 24, 32), (372, 154, 28, 24), (352, 124, 32, 23), (338, 114, 34, 22)], BROWN, seg=24); V.flesh("armL", "wingL", [(176, 242, 2, 20), (142, 250, 8, 25), (116, 268, 12, 24), (106, 284, 14, 18)], BROWN, seg=22); arm = b.skin(0.0090, 4)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; b.paint(lambda P: 0.5 * smoothstep(0, -36, D(P)), WHITEDK, on=["trunk", "leg", "neck", "skull"]); b.paint(lambda P: 0.5 * smoothstep(330, 372, Y(P)), WHITEDK, on=["trunk"]); b.paint(lambda P: 0.5 * smoothstep(8, -24, D(P)), BROWNDK, on=["arm"]); b.paint(lambda P: 0.55 * smoothstep(276, 306, Y(P)), BROWNDK, on=["armR"]); b.paint(lambda P: smoothstep(-3, 3, X(P) - np.interp(Y(P), [130, 166, 210, 250, 280], [400, 408, 402, 392, 374])), OLIVE, on=["armR"])
    F = lambda n, bone, L, c, f=0.35, s=9, **kw: V.leaf(n, bone, L, c, f, seg=7, **kw) if "face" in kw else strand(V, n, bone, L, c, f, seg=s, per=3, **kw)
    def quill(n, bone, x0, y0, d0, x, y, d, w, c, f=0.35, s=9, bow=0.0):
        F(n, bone, [(x0, y0, d0, w * 0.7), (x0 * 0.62 + x * 0.38, y0 * 0.62 + y * 0.38 + bow, d0 * 0.6 + d * 0.4 + 2, w), (x0 * 0.2 + x * 0.8, y0 * 0.2 + y * 0.8 + bow, d0 * 0.2 + d * 0.8, w * 0.92), (x, y, d, w * 0.42)], c, f, s)
    for i, (x0, y0, x, y, w) in enumerate(((386, 146, 444, 170, 18), (386, 180, 457, 214, 21), (382, 214, 450, 258, 21), (368, 246, 428, 300, 20), (346, 270, 392, 327, 19), (316, 282, 347, 340, 19), (286, 280, 299, 338, 18))):
        quill(f"prim{i}", "wingR", x0, y0, 12, x, y, 6, w, OLIVE if i % 2 else "#54441E", 0.3, 10)
    for i, (x, y, r, t) in enumerate(((366, 166, (9, 13), -10), (357, 204, (10, 12), 20), (341, 230, (11, 10), 40), (315, 249, (11, 9), 60), (284, 258, (11, 9), 70))):
        a = math.radians(t); P = [(x + math.cos(a) * u * r[0] - math.sin(a) * v * r[1], y + math.sin(a) * u * r[0] + math.cos(a) * v * r[1]) for u, v in ((-0.8, -1.0), (0.9, 0.1), (-0.9, 1.0))]; V.marks(f"dart{i}", "wingR", arm, [(sharp(P), YELLOW)], d=140, lift=1.1, fine=6)
    V.lump("palm", "wingR", 338, 116, 40, (28, 24, 20), BROWN, 0, sub=4, surface="fur")
    for i, (x, y, d, r, t) in enumerate(((325, 104, 58, (14, 11, 10), 0), (352, 118, 62, (14, 18, 11), 8), (328, 130, 62, (15, 14, 11), 0))):
        V.lump(f"tipb{i}", "wingR", x + (3 if i == 1 else -3), y - (4 if i < 2 else -3), d - 7, (r[0] * 1.08, r[1] * 1.05, r[2]), BROWN, t, sub=3, surface="fur"); V.lump(f"tip{i}", "wingR", x, y, d, r, WHITE, t, sub=3, surface="shell")
    for i, (x0, y0, x, y, w) in enumerate(((112, 280, 62, 325, 14), (118, 286, 73, 346, 15), (128, 290, 96, 354, 16), (142, 290, 134, 353, 15), (152, 284, 156, 338, 14))):
        quill(f"cloakd{i}", "wingL", x0, y0, 10, x, y, 8, w, OLIVE if i % 2 else "#54441E", 0.3)
    for i, (x0, y0, x, y, w) in enumerate(((120, 262, 58, 273, 13), (118, 270, 74, 298, 14), (128, 272, 95, 310, 15), (138, 274, 123, 317, 14), (150, 270, 146, 319, 13))):
        quill(f"cloak{i}", "wingL", x0, y0, 26, x, y, 22, w, BROWN if i % 2 else BROWNLT, 0.35)
    V.marks("cut", "wingL", arm, [(line((119, 264), (128, 252), (134, 243), w=2.4), WHITE), (line((101, 257), (110, 246), (118, 239), w=1.8), WHITE)], d=140, lift=1.0, fine=6)
    for i, (x0, y0, d0, x, y, d) in enumerate(((212, 326, -30, 217, 387, -40), (226, 326, -34, 244, 387, -44), (246, 306, -30, 300, 385, -40), (196, 320, -30, 190, 370, -40))):
        quill(f"tail{i}", "body", x0, y0, d0, x, y, d, 14, REDDK if i % 2 else "#A40E18", 0.35)
    # The hat: a brim of long red feathers from the crown, a lid of orange, a white topknot in yellow leaves
    for i in range(20):
        a = 2 * math.pi * i / 20; sa, ca = math.sin(a), math.cos(a); cut = 0.80 if 0.0 <= math.degrees(a) <= 34 else 1.0; x, d = 212 + 104 * sa * cut, 74 * ca * cut; y = 180 + 18 * abs(sa) ** 1.5 * (1.4 if sa < 0 else 0.8) - (4 if ca > 0.8 else 0) + (6 if i % 2 else 0); F(f"brim{i}", "head", [(212 + 22 * sa, 143, 16 * ca, 10), (212 + 62 * sa * cut, 151 + 0.1 * abs(d), 44 * ca * cut, 17), (212 + 88 * sa * cut, 168, 64 * ca * cut, 12), (x, y, d, 1)], RED if i % 3 else REDLT, 0.4, 9, face=tuple(np.array(V.N) * ca * 0.75 + V.E * sa * 0.75 + Z * 0.62))
    V.lump("lid", "head", 212, 147, 0, (58, 16, 42), ORANGE, 0, sub=4, surface="fur")
    for i, (x, y, d, w) in enumerate(((191, 66, 8, 15), (234, 60, 6, 17), (267, 86, 0, 14), (174, 91, 0, 13), (263, 114, 4, 10), (212, 78, 22, 15), (206, 80, -22, 15), (240, 84, -24, 14), (180, 104, -20, 12))):
        F(f"knot{i}", "head", [(212, 138, 0, 9), (212 * 0.5 + x * 0.5, 138 * 0.5 + y * 0.5, d * 0.7, w), (x, y, d, 1)], WHITE if i % 2 == 0 else "#E8E6E4", 0.5, 10)
    for i, (x, y, d) in enumerate(((193, 115, 22), (211, 109, 30), (234, 121, 22), (200, 116, -24), (226, 116, -24))):
        F(f"sprig{i}", "head", [(212 * 0.8 + x * 0.2, 140, d * 0.6, 8), (212 * 0.4 + x * 0.6, 129, d * 0.95, 9), (x, y, d, 0.9)], YELLOW, 0.5, 10, surface="leaf")
    # The collar
    for i, (x, y, d) in enumerate(((146, 196, 6), (142, 211, 14), (138, 237, 26), (128, 263, 34), (123, 282, 38), (139, 304, 44), (171, 297, 50), (290, 198, 4), (284, 226, 14), (255, 228, 36), (268, 252, 38), (275, 277, 40), (256, 307, 46), (215, 300, 50), (262, 200, 10), (160, 262, -40), (190, 290, -46), (222, 290, -46), (250, 262, -40), (150, 224, -30), (264, 226, -30))):
        c = np.array((204, 236, 0.0)); t = np.array((x, y, d), float); u = t - c; F(f"leaf{i}", "body", [(*(c + u * 0.30 + (0, 0, 18 if d > 0 else -18)), 13), (*(c + u * 0.66 + (0, 0, 8 if d > 0 else -4)), 14), (*t, 1)], RED if i % 3 else REDLT, 0.4, 9)
    for i, (x0, y0, x, y) in enumerate(((190, 218, 163, 202), (196, 214, 180, 208), (218, 214, 238, 196), (206, 216, 208, 210))):
        F(f"lapel{i}", "body", [(x0, y0 + 8, 38, 11), ((x0 + x) / 2, (y0 + y) / 2 + 3, 46, 9), (x, y, 46, 1)], RED if i % 2 else REDLT, 0.5, 9)
    F("broochl", "body", [(192, 228, 60, 9), (180, 240, 62, 10), (167, 256, 58, 1.4)], YELLOW, 0.5, 12, surface="shell"); F("broochr", "body", [(191, 228, 60, 9), (203, 240, 63, 10), (216, 257, 60, 1.4)], ORANGE, 0.5, 12, surface="shell")
    # Gaiters and feet
    for bone, C, W_ in (("legL", (168, 442), ((115, 422, 4), (128, 446, 34), (162, 468, 48), (192, 466, 46), (212, 438, 28), (207, 424, 0), (140, 452, -20), (190, 456, -22))), ("legR", (280, 446), ((231, 440, 10), (246, 456, 38), (280, 472, 52), (310, 470, 48), (328, 448, 26), (324, 430, 0), (250, 458, -20), (304, 460, -22)))):
        for i, (x, y, d) in enumerate(W_):
            F(f"gait{bone}{i}", bone, [(C[0] * 0.6 + x * 0.4, C[1] - 6, d * 0.6 + 6, 13), (C[0] * 0.3 + x * 0.7, max(y, C[1]) + 2, d * 0.95 + 6, 12), (x, y, d + 4, 1)], WHITE if i % 2 else "#ECE8E2", 0.6, 9)
    for i, (bone, L, cl) in enumerate((("legL", [(160, 466, 20, 16), (118, 462, 36, 13), (88, 462, 44, 11)], (75, 490)), ("legL", [(164, 470, 28, 16), (134, 474, 46, 13), (112, 476, 54, 11)], (98, 499)), ("legL", [(174, 466, 20, 15), (198, 463, 30, 12), (210, 464, 34, 10)], (223, 486)), ("legR", [(274, 470, 24, 16), (254, 471, 40, 13), (244, 474, 48, 12)], (238, 502)), ("legR", [(286, 470, 24, 16), (312, 469, 38, 13), (326, 473, 44, 12)], (339, 502)))):
        V.roll(f"foot{i}", bone, L, BLACK, seg=16, surface="skin"); e = L[-1]; s = 1 if cl[0] > e[0] else -1; F(f"claw{i}", bone, [(e[0] + s * 3, e[1] - 6, e[2] + 6, 9), (e[0] + s * 9, e[1] + 7, e[2] + 9, 7), (cl[0], cl[1], e[2] + 6, 1)], WHITE, 0.8, 10, surface="shell")
    M = lambda n, L, l=0.9, f=4.0: V.marks(n, "head", face, L, d=170, lift=l, fine=f)
    M("mask", [([(184, 176), (198, 166), (214, 170), (236, 172), (250, 178), (244, 188), (232, 194), (222, 198), (214, 202), (204, 206), (190, 204), (182, 190)], BLACK)]); V.roll("beak", "head", [(198, 184, 32, 12), (197, 196, 42, 9.5), (197, 208, 42, 2)], BLACK, seg=16)
    M("gold", [(line((199, 170), (204, 178), (212, 188), (224, 192), (232, 196), w=1.8), YELLOW)], 1.8)
    b.build(voxel=0.0100, smooth=4, band=0.0035, wband=0.032)
    hy.gaze(b, face, eyes_at(V, face, ((223, 183, 0.25), (179, 187, -0.65))), (12 * q, 9 * q), [(-1.0, -0.2), (-0.4, 0.55), (0.4, 0.8), (1.0, 0.5), (0.9, -0.3), (0.3, -0.95), (-0.5, -0.8)], [(None, WHITE, None), (so.oval(0.62, 0.90, (0.05, 0.0)), ORANGE, None), (so.oval(0.28, 0.40, (0.05, 0.0)), RED, None), ([(-1.2, 0.08), (0.0, 0.38), (1.2, 0.55), (1.2, 1.3), (-1.2, 1.3)], BLACK, None)], INK, brow=(0.05, 0.4), rim=1.14, line=0.4, fine=0.0060, base=0.0028)
    k.export(out)


if __name__ == "__main__":
    decidueyehisui(*args())
