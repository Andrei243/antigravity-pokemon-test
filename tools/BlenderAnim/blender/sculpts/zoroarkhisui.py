# Zoroark-Hisui sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/zoroarkhisui.py -- <the export's Zoroark-Hisui.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a grudge with a fox inside. A
# mountain of white hair, reddening as it falls and coming off everywhere in flames that drift like smoke; far down in the front of
# it a thin pale face with one yellow eye; and under it a lean body crouched to spring, spotted with red wounds, a paw raised.
#
# strand(...) serves the other forms too: a lock, a ribbon or a feather that changes colour along its length.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
from sculptkit import outward, spline, tube
WHITE, WHITEDK, PINK, RED, REDDK, PALE, PALEDK, PURPLE, PURPLELT, YELLOW, INK = "#F8F6F6", "#CFC9CC", "#F6A0A0", "#EC5054", "#B2343C", "#DCE2E2", "#A8B2B4", "#4E3C58", "#7C6888", "#F6DC4C", "#1C161C"
q = 0.00181


def strand(V, name, bone, L, look, f=1.0, seg=12, per=5, **kw):
    """A tube along (X, Y, depth, half width in pixels), squashed to f toward the viewer; look: a colour, or (share of its length, colour) stops."""
    A = np.array(L, float); P = np.array([V.at(*p[:3]) for p in A]); Q, F = tube(P, np.maximum(A[:, 3], 0.6) * V.q, seg=seg, per=per); W = np.array(Q, float); C = np.array(spline(P, per=12)); i = np.argmin(((W[:, None] - C[None]) ** 2).sum(2), axis=1); W -= (1 - f) * ((W - C[i]) @ V.N)[:, None] * V.N
    if isinstance(look, str):
        tint = np.tile(srgb(look), (len(W), 1))
    else:
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); t = (s / s[-1])[i]; K = np.array([srgb(c) for _, c in look]); tint = np.stack([np.interp(t, [a for a, _ in look], K[:, j]) for j in range(3)], 1)
    V.b.add(name, outward((W, [list(g) for g in F])), None, bone, tint=tint, **{"fuse": False, "surface": "fur", **kw})


def zoroarkhisui(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = Low(b, q, 285, 502, slope=-0.25)
    V.lump("mane0", "head", 262, 200, -6, (76, 58, 62), WHITE, 0, sub=5, fuse=True); V.lump("mane1", "head", 200, 226, 0, (60, 52, 54), WHITE, 0, sub=5, fuse=True); V.lump("mane2", "head", 312, 226, -12, (30, 52, 44), WHITE, 0, sub=4, fuse=True); V.lump("mane3", "head", 222, 156, -26, (50, 26, 36), WHITE, -6, sub=4, fuse=True)
    H = [(0, WHITE), (0.34, WHITE), (0.5, PINK), (0.68, RED), (1, REDDK)]
    for n, L, c in (("fall0", [(160, 214, 30, 26), (156, 256, 34, 30), (164, 300, 34, 28), (180, 338, 34, 20), (192, 374, 32, 13)], [(0, WHITE), (0.35, WHITE), (0.55, PINK), (0.74, PINK), (0.86, RED), (1, RED)]), ("fall1", [(214, 238, 48, 16), (200, 268, 54, 22), (190, 300, 56, 19), (198, 334, 54, 14), (206, 364, 50, 9), (200, 390, 46, 8)], H), ("cheek", [(300, 226, 26, 12), (292, 252, 44, 21), (284, 288, 52, 27), (274, 318, 48, 20), (256, 334, 42, 5)], [(0, WHITE), (0.42, WHITE), (0.62, PINK), (0.78, RED), (1, RED)]), ("under", [(282, 318, 34, 14), (252, 326, 38, 19), (234, 346, 36, 15), (222, 366, 32, 11), (212, 386, 30, 1)], [(0, RED), (1, REDDK)])):
        strand(V, n, "head", L, c, 0.8, seg=18)
    V.flesh("face", "head", [(242, 250, 62, 13), (241, 274, 70, 19), (233, 298, 74, 17.5), (220, 316, 77, 10.5), (208, 331, 79, 2.4)], PALE, seg=22, per=5, fuse=False, surface="fur"); V.flesh("earL", "head", [(240, 258, 62, 13), (241, 244, 60, 10), (242, 227, 56, 1.4)], PALE, seg=14, per=5, fuse=False, surface="fur"); tree = V.tree("face", "earL")
    V.flesh("torso", "body", [(312, 268, -14, 30), (318, 306, -6, 28), (318, 336, -2, 26), (312, 362, 0, 25)], PALE, seg=22)
    V.flesh("legL", "legL", [(300, 362, 8, 24), (262, 374, 22, 21), (234, 390, 28, 16), (229, 420, 24, 11), (228, 446, 24, 11), (206, 466, 32, 11), (188, 470, 38, 9)], PALE, seg=18); V.flesh("legR", "legR", [(330, 366, -4, 24), (350, 400, 4, 20), (374, 438, 8, 14), (398, 444, 6, 11), (410, 464, 12, 13), (410, 486, 20, 13)], PALE, seg=18)
    V.flesh("armR", "armR", [(312, 312, 18, 13), (340, 310, 30, 10), (356, 322, 36, 11), (346, 356, 42, 16), (332, 380, 46, 15), (324, 392, 48, 11)], PALE, seg=18); V.flesh("armL", "armL", [(288, 334, -22, 13), (274, 366, -26, 11), (264, 404, -22, 12), (257, 426, -18, 11)], PALE, seg=16)
    low_ = b.skin(0.0085, 4); X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; hair = ["mane"]; low = ["torso", "leg", "arm"]
    b.paint(lambda P: 0.55 * smoothstep(-10, -66, D(P)), WHITEDK, on=hair); b.paint(lambda P: 0.45 * smoothstep(240, 280, Y(P)) * smoothstep(255, 330, X(P)), WHITEDK, on=["mane"])
    b.paint(lambda P: 0.8 * smoothstep(166, 136, X(P)) * smoothstep(232, 262, Y(P)), PINK, on=["mane1"]); b.paint(lambda P: 0.5 * smoothstep(0, -26, D(P)), PALEDK, on=low)
    M = lambda n, bone, L, l=0.9, f=6.0, tree=low_: V.marks(n, bone, tree, L, d=170, lift=l, fine=f); M("inner", "head", [(sharp([(228, 275), (232, 256), (238, 246), (243, 256), (245, 274), (240, 271), (236, 276), (232, 271)]), PURPLE)], tree=tree)
    M("wa", "armR", [(oval(340, 361, 9, 20, 16), RED), (oval(319, 373, 4.5, 10.5, 12), RED)]); M("wb", "legL", [(oval(243, 368, 17, 4.4, -32), RED), (oval(236, 388, 8.5, 4.5, -14), RED), (oval(206, 450, 14, 4.6, -40), RED)]); M("wc", "legR", [(oval(363, 414, 7.5, 19, -26), RED), (oval(410, 464, 6, 9, -8), RED)])
    W3 = [(0, WHITE), (0.42, WHITE), (0.62, PINK), (0.78, RED), (1, REDDK)]; R2 = [(0, PINK), (0.25, RED), (1, REDDK)]; P2 = [(0, PALE), (0.35, PALE), (0.75, PINK), (1, "#E88888")]
    for i, (L, c) in enumerate((([(256, 150, -14, 17), (244, 122, -20, 8), (252, 98, -26, 8), (284, 90, -32, 8), (326, 104, -34, 10), (366, 110, -34, 9), (392, 96, -32, 8), (386, 76, -30, 4), (389, 59, -28, 0.8)], W3), ([(308, 178, -18, 20), (322, 150, -22, 12), (346, 141, -26, 9), (368, 158, -28, 9), (396, 180, -28, 7), (424, 178, -26, 5), (428, 169, -25, 3), (411, 162, -24, 0.8)], W3), ([(280, 162, -10, 13), (274, 142, -12, 5), (276, 130, -13, 3.4), (297, 127, -14, 0.8)], [(0, WHITE), (0.5, WHITE), (0.8, PINK), (1, PINK)]), ([(210, 146, -30, 22), (182, 152, -34, 15), (166, 168, -32, 12), (160, 182, -26, 9)], [(0, WHITE), (0.3, PINK), (0.7, RED), (1, RED)]),
                              ([(160, 238, -10, 16), (128, 234, -12, 12), (104, 214, -12, 11), (114, 194, -10, 5), (111, 178, -8, 3.6), (120, 168, -8, 0.8)], R2), ([(180, 326, 4, 13), (146, 326, 2, 10), (122, 336, 0, 9), (122, 366, 2, 7), (104, 382, 4, 6), (90, 366, 4, 4), (79, 358, 4, 0.8)], R2), ([(198, 380, 32, 11), (192, 402, 34, 9), (168, 408, 36, 7), (146, 396, 36, 6), (148, 376, 34, 4), (162, 360, 34, 0.8)], [(0, RED), (1, REDDK)]), ([(262, 196, 44, 12), (222, 184, 58, 11), (184, 182, 58, 10), (152, 200, 52, 9), (144, 224, 50, 7), (152, 250, 48, 6), (148, 268, 46, 4), (133, 277, 44, 0.8)], [(0, WHITE), (0.55, WHITE), (0.68, PINK), (0.82, RED), (1, REDDK)]), ([(276, 262, 52, 14), (288, 246, 54, 11), (300, 230, 50, 5), (307, 221, 46, 0.8)], WHITE))):
        strand(V, f"lock{i}", "head", L, c, seg=14, surface="fur")
    for i, (bone, L) in enumerate((("legR", [(400, 446, 6, 9), (396, 430, 2, 7), (416, 416, 0, 6), (408, 396, -2, 5), (420, 384, -4, 3.4), (428, 370, -5, 0.8)]), ("legR", [(364, 398, -4, 12), (364, 366, -8, 8), (376, 352, -12, 6), (404, 352, -14, 3.6), (413, 336, -14, 0.8)]), ("armR", [(352, 318, 32, 9), (364, 302, 28, 7), (378, 292, 26, 4), (384, 278, 24, 0.8)]), ("armL", [(258, 412, -16, 9), (276, 414, -16, 7), (288, 402, -16, 4.5), (298, 400, -16, 0.8)]))):
        strand(V, f"wisp{i}", bone, L, P2, seg=12)
    strand(V, "wispr", "armL", [(246, 424, -24, 4), (276, 426, -24, 6), (290, 442, -24, 5), (304, 440, -24, 3.4), (309, 430, -24, 0.8)], [(0, RED), (1, RED)])
    for i, (bone, L) in enumerate((("legL", [(184, 468, 42, 7), (174, 472, 48, 5.5), (159, 477, 52, 0.8)]), ("legL", [(190, 473, 46, 7), (182, 477, 54, 5.5), (170, 481, 58, 0.8)]), ("legL", [(198, 474, 48, 7), (193, 479, 56, 5.5), (181, 484, 60, 0.8)]), ("legR", [(399, 484, 28, 7), (397, 492, 32, 6), (394, 503, 34, 0.9)]), ("legR", [(410, 486, 32, 7), (410, 494, 37, 6), (410, 503, 39, 0.9)]), ("legR", [(421, 484, 28, 7), (424, 492, 32, 6), (427, 503, 34, 0.9)]), ("armR", [(314, 390, 56, 6.5), (309, 400, 60, 5.5), (302, 413, 62, 0.8)]), ("armR", [(325, 394, 58, 6.5), (320, 404, 62, 5.5), (314, 416, 64, 0.8)]), ("armR", [(335, 398, 54, 6.5), (330, 410, 58, 5.5), (323, 424, 60, 0.8)]), ("armL", [(251, 430, -12, 5), (251, 438, -9, 4), (253, 445, -8, 0.8)]), ("armL", [(260, 430, -10, 5), (260, 438, -7, 4), (260, 446, -6, 0.8)]))):
        V.leaf(f"claw{i}", bone, L, PURPLE, 0.9, seg=9, surface="shell")
    b.build(voxel=0.0100, smooth=4, band=0.005, wband=0.04)
    # The far eye, on the cheek nobody sees from the front: found from its own side
    c, u = V.at(231, 302, 74), unit(*(0.80 * V.m * np.array(V.E) - 0.60 * np.array(V.N))); h = np.array(tree.ray_cast(tuple(c + u * 0.2), tuple(-u))[0]); far = (h * (-1, 1, 1), np.array(u) * (-1, 1, 1))
    hy.gaze(b, tree, list(eyes_at(V, tree, ((233, 302, 0.10),))) + [far], (8.5 * q, 12.5 * q), [(-0.75, -0.9), (-0.95, -0.1), (-0.35, 0.72), (0.35, 1.05), (0.85, 0.45), (0.75, -0.3), (0.1, -0.95)], [(None, YELLOW, None), (so.oval(0.24, 0.30, (-0.05, -0.05)), RED, None)], INK, brow=(0.05, 0.5), rim=1.16, line=0.4, fine=0.0082, base=0.0020)
    k.export(out)


if __name__ == "__main__":
    zoroarkhisui(*args())
