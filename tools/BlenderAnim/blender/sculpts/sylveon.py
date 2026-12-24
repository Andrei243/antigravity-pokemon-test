# Sylveon sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/sylveon.py -- <the export's Sylveon.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a gift that wrapped itself. A
# big soft head on a slight white body, sky-blue eyes, ears as tall as it is; a bow at the ear and one at the throat, and from
# each two ribbons that float as they please, over the brow, out behind, across the back and round the forelegs, every one
# ending in pink, blue and a pale blue swallowtail.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
from sculptkit import outward, spline
WHITE, WHITEDK, PINK, PINKDK, PINKLT, BLUE, SKY, EYE, EYEDK, INK = "#F8F4F4", "#D2C6CC", "#F09AAE", "#C66E86", "#F8BCC8", "#3E8ADC", "#8CCAF0", "#8CD0F0", "#2C5C80", "#22242C"
q = 0.00105


def sylveon(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = Low(b, q, 205, 492, slope=-0.40)
    V.lump("skull", "head", 168, 268, 12, (53, 48, 47), WHITE, 0, sub=5, fuse=True); V.lump("cheeks", "head", 168, 286, 18, (49, 33, 42), WHITE, 0, sub=4, fuse=True); face = b.skin(0.0046, 4); V.flesh("neck", "head", [(172, 306, 0, 25), (174, 330, 0, 25)], WHITE, seg=20)
    V.flesh("trunk", "body", [(176, 342, 0, 30), (186, 366, 0, 37), (222, 364, 0, 35), (258, 362, 0, 37), (282, 366, 0, 36)], WHITE, seg=28)
    LEGS = {"legR": [(186, 380, 14, 25), (174, 420, 20, 15.5), (162, 454, 24, 12.5), (152, 480, 28, 12), (146, 490, 34, 11)], "legL": [(188, 384, -16, 21), (190, 426, -22, 13), (190, 460, -22, 11.5), (188, 480, -20, 11), (184, 486, -14, 10.5)], "hindR": [(284, 378, 12, 34), (304, 416, 20, 19), (310, 450, 22, 12.5), (306, 478, 24, 12), (301, 490, 32, 11)], "hindL": [(264, 384, -16, 28), (274, 424, -24, 14), (270, 456, -24, 11.5), (264, 478, -22, 11), (260, 484, -16, 10.5)]}
    for n, L in LEGS.items():
        V.flesh(n, n, L, WHITE, seg=20)
    V.flesh("tail", "tail", [(286, 338, 0, 14), (316, 334, -10, 15), (340, 306, -18, 16), (354, 270, -22, 10), (352, 239, -24, 1.4)], PINK, seg=18); V.flesh("tuft", "tail", [(306, 336, 2, 12), (330, 328, 2, 9), (351, 313, 0, 1.2)], PINK, seg=14)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; b.paint(lambda P: 0.55 * smoothstep(0, -34, D(P)), WHITEDK, on=["trunk", "leg", "hind", "skull", "cheeks", "neck"]); b.paint(lambda P: 0.5 * smoothstep(376, 402, Y(P)), WHITEDK, on=["trunk"]); b.paint(lambda P: 0.45 * smoothstep(306, 322, Y(P)), WHITEDK, on=["cheeks", "neck"]); b.paint(lambda P: 0.5 * smoothstep(-4, -30, D(P)), PINKDK, on=["tail"])
    b.paint(lambda P: np.maximum(smoothstep(1.8, -1.8, Y(P) - np.interp(X(P), [112, 127, 146, 160, 171, 186, 206, 222, 240], [252, 244, 239, 256, 277, 259, 251, 262, 270])), smoothstep(-6, -12, D(P) - 6) * smoothstep(300, 294, Y(P))), PINK, on=["skull", "cheeks"])
    for n, A_, B_ in (("legR", [140, 178], [462, 451]), ("legL", [176, 204], [448, 440]), ("hindR", [296, 326], [452, 428]), ("hindL", [256, 288], [447, 426])):
        b.paint(lambda P, A_=A_, B_=B_: smoothstep(-1.6, 1.6, Y(P) - np.interp(X(P), A_, B_)), PINK, on=[n])
    F = lambda n, bone, L, c, f=0.4: V.leaf(n, bone, L, c, f, seg=16)
    F("earL", "head", [(154, 226, 8, 14), (146, 184, 2, 25), (146, 128, -4, 28), (148, 82, -8, 16), (147, 60, -9, 3)], PINK, 0.36); F("earLin", "head", [(151, 217, 20, 1.5), (149, 196, 15, 7.5), (149, 164, 11, 9), (150, 130, 6, 6), (150, 112, 2, 1)], BLUE, 0.35); F("earR", "head", [(208, 226, 6, 14), (232, 196, 2, 25), (268, 160, -4, 28), (302, 134, -8, 16), (322, 123, -10, 2.5)], PINK, 0.36); F("earRin", "head", [(216, 226, 19, 1.5), (230, 211, 17, 7), (250, 192, 13, 8.5), (266, 178, 9, 5), (276, 169, 6, 1)], BLUE, 0.35); F("earRt", "head", [(262, 188, 2, 14), (284, 180, 0, 9), (304, 170, -3, 1)], PINK, 0.4)
    for i, (x0, y0, x, y) in enumerate(((140, 226, 117, 208), (138, 234, 117, 231), (142, 222, 130, 204))):
        F(f"tuftc{i}", "head", [(x0, y0, 14, 10), ((x0 + x) / 2, (y0 + y) / 2, 16, 7.5), (x, y, 14, 0.8)], PINK if i % 2 else PINKLT, 0.6)
    def bow(n, L):
        for i, (x, y, d, r, c, t) in enumerate(L):
            V.lump(f"{n}{i}", "head", x, y, d, r, c, t, sub=4 if c == WHITE else 3)
    bow("bow", [(196, 214, 50, (17, 38, 11), WHITE, -8), (246, 246, 50, (31, 19, 11), WHITE, -34), (210, 228, 58, (11, 20, 8), PINKLT, -4), (230, 238, 58, (17, 14, 8), PINKLT, -20), (216, 240, 60, (8, 8, 7), PINK, 0)]); bow("tie", [(139, 330, 52, (17, 28, 11), WHITE, -14), (176, 332, 50, (16, 28, 11), WHITE, 12), (145, 333, 60, (10, 15.5, 7), PINKLT, -8), (164, 333, 60, (9.5, 15.5, 7), PINKLT, 8), (154, 333, 64, (5.5, 7, 5), PINK, 0)])
    def ribbon(n, bone, L, w, tips):
        """A band w wide along L: white, then a cuff of pink and one of blue, and a swallowtail to the two tips."""
        A = np.array(L, float); W = spline(A, n=44); S = np.linspace(0, 1, 44)
        def strip(m, a, z, colour, grow=1.0, thick=2.0):
            idx = np.linspace(a, z, max(5, int((z - a) * 44))); P = np.stack([np.interp(idx, S, W[:, j]) for j in range(3)], 1); T = np.gradient(P, axis=0); Q, F_ = [], []
            for p, t in zip(P, T):
                c = V.at(*p); tw = V.at(*(p + t * 0.5)) - V.at(*(p - t * 0.5)); tw /= np.linalg.norm(tw) + 1e-9; side = np.cross(tw, V.N * 0.92 + Z * 0.25); side /= np.linalg.norm(side) + 1e-9; nn = np.cross(side, tw); Q += [c + side * w * grow * V.q + nn * thick * V.q, c - side * w * grow * V.q + nn * thick * V.q, c - side * w * grow * V.q - nn * thick * V.q, c + side * w * grow * V.q - nn * thick * V.q]
            m_ = len(P)
            for i in range(m_ - 1):
                F_ += [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for j in range(4)]
            F_ += [(3, 2, 1, 0), tuple(4 * (m_ - 1) + j for j in range(4))]; b.add(m, outward((np.array(Q), [list(f) for f in F_])), colour, bone, fuse=False, surface="fur")
        strip(n + "w", 0.0, 0.84, WHITE); strip(n + "p", 0.835, 0.92, PINK, 1.04, 2.4); strip(n + "b", 0.915, 1.0, BLUE, 1.08, 2.8); e = A[-1]; pe = A[-2]; u = (e - pe) / (np.linalg.norm(e - pe) + 1e-9)
        for i, t in enumerate(tips):
            t = np.array(t, float); F(f"{n}t{i}", bone, [(*(e - u * 3), w * 0.55), (*((e + t) / 2), w * 0.60), (*t, 1.2)], SKY, 0.35)
    ribbon("rib0", "head", [(196, 214, 30), (172, 196, -14), (136, 200, -34), (106, 186, -30), (95, 158, -8), (106, 138, 22), (128, 124, 36), (148, 114, 42)], 12, ((160, 90, 44), (175, 104, 46))); ribbon("rib1", "head", [(244, 256, 34), (284, 262, 26), (318, 252, 16), (346, 226, 8), (368, 206, 4), (390, 192, 2)], 12.5, ((414, 170, 0), (423, 189, 0)))
    ribbon("rib2", "body", [(180, 338, 42), (214, 338, 50), (248, 322, 46), (282, 302, 22), (306, 310, -30), (322, 340, -48), (324, 372, -46), (323, 398, -40)], 11.5, ((330, 416, -38), (317, 416, -38))); ribbon("rib3", "body", [(142, 344, 44), (124, 364, 40), (118, 392, 30), (142, 412, 44), (182, 416, 56), (204, 436, 44), (190, 460, 38), (160, 470, 34)], 11, ((124, 451, 26), (121, 469, 30)))
    M = lambda n, L, l=0.9: V.marks(n, "head", face, L, d=130, lift=l, fine=4); M("nose", [(oval(169, 290, 3, 1.6, 10), INK)]); M("smile", [(line((156, 300), (162, 305), (170, 306), (178, 304), w=1.3), INK)])
    b.build(voxel=0.0058, smooth=4, band=0.0032, wband=0.028)
    hy.gaze(b, face, eyes_at(V, face, ((199, 279, 0.38), (143, 270, -0.42))), (15 * q, 19 * q), [(-0.94, -0.2), (-0.7, 0.55), (-0.1, 1.0), (0.6, 0.86), (0.96, 0.2), (0.9, -0.45), (0.3, -1.0), (-0.45, -0.88)], [(None, EYE, None), (so.oval(0.36, 0.42, (-0.05, 0.02)), EYEDK, None), (so.oval(0.30, 0.40, (-0.22, 0.44)), "#FFFFFF", None), (so.oval(0.46, 0.22, (0.05, -0.64)), "#C4ECFB", None)], EYEDK, brow=(0.05, 0.6), rim=1.08, line=0.26, fine=0.0056, base=0.0012, shut=INK)
    k.export(out)


if __name__ == "__main__":
    sylveon(*args())
