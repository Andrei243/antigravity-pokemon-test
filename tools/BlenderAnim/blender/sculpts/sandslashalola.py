# Sandslash-Alola sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/sandslashalola.py -- <the export's Sandslash-Alola.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a hedgehog that moved into the
# snow and took the icicles with it. Its back is a stand of great ice spikes, clear at the tip and deep blue at the root,
# the tallest straight up from the brow; under them a sharp white-chinned mask with three pale plates, heavy blue
# arms that hang to hooks as long as the forearm, a white belly, and a thick tail.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

import sculptkit; sculptkit.share_siblings()          # the long line it borrows from is read once
nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
strand = sibling("zoroarkhisui").strand
SKY, SKYDK, SKYLT, WHITE, WHITEDK, ICE, ICELT, DEEP, TEAL, CLAW, CLAWDK, INK = "#A6CCDE", "#7098AE", "#CCE6F0", "#F8F8FA", "#C6C8D2", "#86DCEC", "#C2F6FC", "#2C9CBC", "#1C6478", "#F0F0F0", "#B8BABE", "#0E1216"
q = 0.00180


def sandslashalola(src, out):
    k = Kit(src, coat="scales"); b = lx.Beast(k); V = Low(b, q, 262, 500, flip=True, slope=0.30)
    V.lump("skull", "head", 338, 262, 4, (49, 38, 44), SKYLT, 14, sub=5, fuse=True); V.flesh("snout", "head", [(338, 284, 8, 30), (354, 304, 14, 18), (364, 318, 18, 9)], SKYLT, seg=22); face = b.skin(0.0070, 4); V.flesh("neck", "head", [(312, 292, 0, 28), (300, 316, 0, 32)], WHITE, seg=20)
    V.lump("trunk", "body", 276, 366, 0, (66, 64, 58), SKY, 0, sub=5, fuse=True); V.flesh("back", "body", [(284, 316, -4, 38), (252, 330, -10, 46), (226, 352, -12, 44)], SKY, seg=24); V.flesh("tail", "tail", [(218, 396, -6, 34), (178, 408, -6, 24), (130, 410, -4, 17), (92, 403, -2, 10), (58, 393, 0, 1.6)], SKY, seg=20)
    V.flesh("armR", "armR", [(246, 310, 34, 17), (214, 318, 48, 28), (174, 328, 58, 34), (142, 342, 62, 31), (124, 354, 62, 22)], SKY, seg=22); V.flesh("armL", "armL", [(336, 314, -14, 22), (374, 326, -18, 30), (408, 344, -16, 31), (430, 358, -12, 23)], SKY, seg=22)
    V.lump("thighR", "legR", 222, 398, 36, (36, 48, 32), SKY, 0, sub=4, fuse=True); V.flesh("footR", "legR", [(214, 438, 38, 20), (218, 456, 46, 22), (234, 464, 54, 18)], SKY, seg=20); V.lump("thighL", "legL", 326, 388, -24, (28, 46, 30), SKY, 0, sub=4, fuse=True); V.flesh("footL", "legL", [(306, 436, -16, 17), (320, 441, -8, 16), (338, 444, -2, 13)], SKY, seg=18)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; poly = lambda O_, e=2.0: (lambda P: lx.poly_mask(X(P), Y(P), O_, edge=e)); on = ["skull", "snout", "trunk", "back", "tail", "arm", "thigh", "foot"]
    b.paint(lambda P: 0.5 * smoothstep(0, -46, D(P)), SKYDK, on=on); b.paint(lambda P: 0.45 * smoothstep(400, 440, Y(P)), SKYDK, on=["thigh", "tail"]); b.paint(lambda P: 0.7 * np.exp(-(((X(P) - 216) / 16) ** 2 + ((Y(P) - 380) / 20) ** 2)) * (D(P) > 0), SKYLT, on=["thighR"]); b.paint(lambda P: 0.7 * np.exp(-(((X(P) - 172) / 26) ** 2 + ((Y(P) - 316) / 10) ** 2)) * (D(P) > 0), SKYLT, on=["armR"])
    b.paint(lambda P: poly([(262, 300), (344, 280), (345, 330), (340, 366), (326, 404), (302, 428), (262, 428), (252, 396), (248, 350)])(P) * smoothstep(-4, 4, D(P)), WHITE, on=["trunk", "back", "neck"]); b.paint(poly([(300, 276), (330, 294), (352, 296), (366, 326), (330, 330), (290, 300)]), WHITE, on=["skull", "snout"]); b.paint(poly([(270, 190), (400, 190), (392, 272), (379, 274), (368, 256), (352, 278), (338, 262), (318, 240), (306, 252), (306, 278), (296, 276), (270, 270)]), DEEP, on=["skull"])
    I2 = [(0, DEEP), (0.25, DEEP), (0.62, ICE), (1, ICELT)]
    for i, (bone, x0, y0, d0, w, x, y, d) in enumerate((("head", 330, 236, -4, 48, 287, 68, -10), ("body", 258, 262, -8, 43, 201, 111, -20), ("body", 262, 290, 26, 32, 201, 194, 40), ("body", 218, 292, 24, 30, 146, 217, 42), ("body", 214, 276, -12, 36, 121, 176, -24), ("body", 178, 316, 26, 22, 112, 269, 40), ("body", 190, 306, -14, 29, 74, 260, -26), ("body", 176, 346, -4, 22, 85, 319, -10), ("head", 370, 262, -30, 22, 416, 207, -40), ("body", 260, 282, -46, 32, 214, 178, -66), ("body", 222, 310, -46, 28, 146, 226, -68), ("body", 188, 334, -40, 22, 108, 290, -58))):
        p, t = np.array((x0, y0, d0), float), np.array((x, y, d), float); u = t - p; strand(V, f"ice{i}", bone, [(*(p - u * 0.10), w * 0.62), (*(p + u * 0.10), w * 0.98), (*(p + u * 0.36), w * 0.84), (*(p + u * 0.70), w * 0.42), (*t, 1)], I2, 0.72, seg=9, per=4, surface="shell")
    F = lambda n, bone, L, c, f=0.55, s=11, **kw: V.leaf(n, bone, L, c, f, seg=s, **{"surface": "shell", **kw})
    F("plate0", "head", [(326, 256, 36, 11), (300, 238, 40, 17), (274, 212, 38, 11), (256, 193, 34, 1.4)], WHITE); F("plate1", "head", [(362, 276, 34, 11), (364, 246, 36, 15), (358, 222, 30, 10), (352, 205, 24, 1.4)], WHITE); F("plate2", "head", [(384, 258, -8, 9), (392, 226, -10, 13), (397, 200, -12, 9), (393, 179, -12, 1.4)], WHITE)
    for i, (bone, L) in enumerate((("armR", [(118, 350, 72, 12), (106, 384, 78, 14), (104, 416, 80, 11), (124, 452, 80, 1)]), ("armR", [(156, 352, 80, 18), (136, 388, 86, 18), (128, 412, 87, 12), (146, 446, 86, 1)]), ("armR", [(128, 354, 48, 12), (120, 388, 46, 12), (118, 412, 46, 9), (134, 440, 46, 1)]), ("armL", [(408, 364, -2, 12), (424, 388, 0, 12), (430, 408, 0, 8), (420, 427, 0, 1)]), ("armL", [(436, 364, -8, 13), (446, 392, -8, 12), (448, 412, -8, 8), (437, 431, -8, 1)]), ("armL", [(424, 366, -26, 11), (438, 392, -28, 10), (442, 410, -28, 7), (434, 424, -28, 1)]),
                              ("legR", [(222, 466, 64, 9), (232, 482, 70, 7.5), (239, 502, 70, 1)]), ("legR", [(240, 464, 64, 9), (250, 480, 70, 7.5), (258, 502, 70, 1)]), ("legL", [(340, 440, 6, 7.5), (356, 444, 10, 6), (375, 451, 10, 1)]), ("legL", [(336, 449, 8, 7.5), (352, 453, 12, 6), (368, 460, 12, 1)]))):
        F(f"hook{i}", bone, L, CLAW, 0.85, 10)
    for i, (bone, x0, y0, d0, x, y, d, w) in enumerate((("armR", 124, 338, 66, 102, 376, 64, 15), ("armR", 138, 344, 74, 137, 372, 82, 16), ("armR", 164, 340, 78, 188, 362, 80, 17), ("armR", 150, 338, 78, 148, 366, 86, 14), ("armL", 414, 352, 4, 398, 376, 6, 13), ("armL", 436, 352, -2, 426, 380, 2, 14), ("armL", 440, 348, -14, 453, 372, -14, 13), ("legR", 226, 456, 62, 218, 482, 64, 11), ("legR", 240, 454, 64, 234, 480, 70, 11), ("legR", 244, 454, 58, 254, 480, 58, 10))):
        F(f"tuft{i}", bone, [(x0, y0, d0, w * 0.8), ((x0 + x) / 2, (y0 + y) / 2, (d0 + d) / 2 + 4, w), (x, y, d, 1)], SKY, 0.6, 8, surface="scales")
    b.build(voxel=0.0098, smooth=4, band=0.0045, wband=0.04)
    hy.gaze(b, face, eyes_at(V, face, ((331, 283, 0.10), (376, 277, -0.8))), (18.5 * q, 13.5 * q), [(1.0, 1.02), (0.4, 0.66), (-0.4, 0.05), (-1.0, -0.82), (-0.2, -0.9), (0.5, -0.62), (0.95, 0.1)], [(None, INK, None), (so.oval(0.36, 0.30, (0.20, -0.36)), TEAL, None), (so.oval(0.24, 0.36, (-0.12, 0.02)), "#FFFFFF", None)], INK, brow=(0.05, 0.3), rim=1.08, line=0.36, fine=0.0068, base=0.0020)
    k.export(out)


if __name__ == "__main__":
    sandslashalola(*args())
