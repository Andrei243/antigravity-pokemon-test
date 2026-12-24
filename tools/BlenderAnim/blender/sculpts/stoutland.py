# Stoutland sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/stoutland.py -- <the export's Stoutland.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): an old sea-dog of a
# terrier, all moustache. It parts at the nose; one half hangs, the other is flung back over the shoulder and the whole length
# of the body like a cape in a wind, cream and then buff; brows like a burst of straw over small black eyes; under it all a
# shaggy blue-grey coat to the ground, with brown paws out of it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
CREAM, CREAMDK, BUFF, BUFFDK, BROWN, BROWNDK, NAVY, SLATE, SLATEDK, SLATELT, WHITE, INK = "#F5E9BE", "#CDB986", "#E2C8A2", "#BC9A74", "#AC6426", "#74400F", "#1C3560", "#5C7B7A", "#36504F", "#7E9E9A", "#F6F6F4", "#121010"
q = 0.00127


class Pressed(Low):
    """The picture is too long for the game's board: what lies behind the shoulder is drawn in to five sixths of its length."""

    def at(V, X, Y, d=0.0):
        return Low.at(V, X if X < 150 else 150 + (X - 150) * 0.82, Y, d)

    def pic(V, P):
        X, Y = Low.pic(V, P); return np.where(X < 150, X, 150 + (X - 150) / 0.82), Y


def stoutland(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = Pressed(b, q, 235, 490, slope=-0.52)
    V.lump("skull", "head", 130, 270, 0, (40, 42, 38), BROWN, 0, sub=4, fuse=True); V.lump("muzzle", "head", 102, 288, 30, (30, 23, 24), CREAM, 0, sub=4, fuse=True); face = b.skin(0.0060, 4)
    V.flesh("throat", "head", [(128, 300, 4, 34), (122, 326, 6, 32)], BROWN); V.lump("chest", "body", 134, 366, 4, (44, 50, 40), NAVY, 0, sub=4, fuse=True); V.flesh("trunk", "body", [(136, 412, 0, 44), (190, 420, 0, 50), (260, 420, 0, 50), (330, 420, 0, 47), (382, 414, 0, 34)], SLATE, seg=30)
    V.flesh("sweep", "head", [(108, 298, 38, 21), (142, 308, 50, 31), (178, 326, 56, 38)], CREAM, seg=26); V.flesh("cape", "body", [(170, 322, 56, 37), (214, 345, 56, 43), (262, 348, 50, 45), (308, 347, 40, 47), (350, 322, 26, 50), (384, 300, 10, 38), (416, 288, -2, 24), (440, 280, -8, 11), (460, 274, -12, 2)], CREAM, seg=30); V.flesh("hang", "head", [(92, 294, 28, 22), (80, 322, 22, 20), (82, 356, 18, 17), (82, 386, 16, 9), (84, 404, 16, 1.5)], CREAM, seg=20)
    for i, (P, c) in enumerate((([(416, 298, -6, 14), (432, 308, -10, 8), (444, 316, -12, 1)], BUFF), ([(406, 308, -6, 14), (420, 322, -10, 7), (429, 332, -12, 1)], BUFF))):
        V.flesh(f"wisp{i}", "body", P, c)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep
    ragged = lambda P: X(P) - (308 + 22 * np.abs((Y(P) / 17.0) % 2 - 1)); b.paint(lambda P: smoothstep(-3, 3, ragged(P)), BUFF, on=["cape"]); b.paint(lambda P: 0.55 * smoothstep(350, 396, Y(P)), CREAMDK, on=["cape", "sweep"]); b.paint(lambda P: 0.55 * smoothstep(350, 402, Y(P)) * (ragged(P) > 0), BUFFDK, on=["cape"]); b.paint(lambda P: 0.5 * smoothstep(320, 390, Y(P)), BUFFDK, on=["hang"]); b.paint(lambda P: 0.6 * smoothstep(0, -46, D(P)), SLATEDK, on=["trunk"]); b.paint(lambda P: 0.6 * smoothstep(430, 470, Y(P)), SLATEDK, on=["trunk"]); b.paint(lambda P: 0.45 * smoothstep(0, -40, D(P)), BROWNDK, on=["skull", "throat"])
    leaf = lambda n, bone, P, c, f=0.45: V.leaf(n, bone, P, c, f, seg=8)
    for i, x in enumerate((92, 114, 142, 172, 202, 232, 262, 292, 322, 352)):          # the coat's hem, near side, far side
        for s, e in ((40, 0), (-40, 1)):
            leaf(f"hem{i}{e}", "body", [(x + 8, 438, s, 19), (x + 4, 466, s * 1.12, 15), (x - 3 + 5 * (i % 2), 486 + 0.17 * s, s * 1.12, 0.9)], SLATEDK if i % 2 else SLATE)
    for i, (x0, y0, x, y, d) in enumerate(((200, 396, 208, 434, 52), (222, 402, 228, 444, 52), (240, 402, 246, 452, 52), (330, 402, 347, 410, 46), (345, 396, 366, 406, 40))):
        leaf(f"lock{i}", "body", [(x0, y0, d - 4, 15), ((x0 + x) / 2 + 3, (y0 + y) / 2, d, 12), (x, y, d, 0.9)], NAVY if i > 2 else SLATELT)
    for i, (x, y, d) in enumerate(((412, 394, 14), (424, 399, 4), (424, 410, 18), (408, 436, 26), (420, 422, -10), (410, 404, -26), (400, 440, -20))):
        leaf(f"rear{i}", "body", [(368, 414 + (y - 414) * 0.4, d * 0.5, 22), (396, 414 + (y - 414) * 0.75, d * 0.9, 16), (x, y, d, 0.9)], SLATE if i % 2 else SLATELT, 0.55)
    for i, (x, y) in enumerate(((104, 410), (118, 412), (133, 408), (92, 398))):
        leaf(f"bib{i}", "body", [(x + 6, 372, 38, 13), (x + 3, 392, 41, 10), (x, y, 41, 0.9)], NAVY)
    for i, (x, y) in enumerate(((112, 352), (124, 350), (137, 352), (149, 345))):
        leaf(f"ruff{i}", "head", [(x + 2, 318, 36, 12), (x + 1, 336, 40, 9), (x, y, 42, 0.9)], BROWN)
    for i, (x0, x, y, d) in enumerate(((84, 79, 342, 46), (93, 90, 332, 52), (112, 116, 330, 58), (128, 142, 331, 62), (146, 155, 325, 66))):
        leaf(f"fringe{i}", "head", [(x0, 292, d - 6, 13), ((x0 + x) / 2, 310, d - 1, 10), (x, y, d, 0.9)], CREAM if i % 2 else "#EADCAE")
    for i, (x, y, d) in enumerate(((50, 224, 30), (57, 258, 44), (94, 215, 40), (132, 181, 26), (181, 221, 36), (166, 247, 46), (112, 206, 4))):          # the brows
        leaf(f"brow{i}", "head", [(106, 256, 40, 8), (106 + (x - 106) * 0.45, 254 + (y - 254) * 0.42, 42 + (d - 42) * 0.4, 13), (x, y, d, 0.9)], CREAM, 0.6)
    leaf("earR", "head", [(146, 246, 14, 13), (170, 220, 14, 21), (198, 202, 10, 14), (226, 189, 6, 0.9)], BROWN, 0.35); leaf("earRin", "head", [(158, 230, 21, 6), (176, 217, 21, 9), (201, 206, 15, 0.9)], NAVY, 0.25); leaf("earL", "head", [(108, 246, -22, 13), (94, 218, -28, 15), (88, 199, -30, 4)], BROWN, 0.4)
    for i, (x, y) in enumerate(((214, 269), (208, 292), (201, 306))):
        leaf(f"cheek{i}", "head", [(150, 278 + i * 6, 6, 15), (180, 276 + i * 9, 6, 10), (x, y, 4, 0.9)], BROWN, 0.6)
    paw = lambda n, bone, P: V.flesh(n, bone, P, BROWN, seg=20); paw("pawR", "legR", [(196, 414, 44, 21), (172, 410, 62, 19), (150, 408, 68, 14)]); V.flesh("armL", "legL", [(124, 414, -10, 34), (92, 440, -4, 25), (76, 456, 0, 19)], SLATE); paw("pawL", "legL", [(82, 452, 0, 17), (68, 472, 6, 15), (54, 483, 12, 12)]); paw("pawHR", "hindR", [(372, 436, 18, 19), (376, 462, 22, 16), (374, 480, 28, 14)]); paw("pawHL", "hindL", [(312, 446, -26, 19), (308, 468, -28, 15), (302, 478, -24, 12)])
    for i, (x, y, d) in enumerate(((62, 446, 6), (50, 456, 10), (40, 458, 4))):
        leaf(f"cuff{i}", "legL", [(96, 432, 4, 15), ((96 + x) / 2, (432 + y) / 2, d + 4, 11), (x, y, d, 0.9)], SLATELT if i % 2 else SLATE, 0.5)
    for n, bone, T in (("R", "legR", ((138, 416, 80), (150, 420, 82), (161, 424, 80))), ("L", "legL", ((42, 494, 22), (51, 496, 24), (61, 496, 22))), ("HR", "hindR", ((364, 492, 38), (374, 494, 40), (384, 492, 38))), ("HL", "hindL", ((294, 484, -12), (302, 486, -10), (310, 484, -12)))):
        for i, (x, y, d) in enumerate(T):
            leaf(f"claw{n}{i}", bone, [(x + 4, y - 12, d - 8, 6), (x + 1, y - 6, d - 2, 5), (x - 2, y + 3, d, 0.8)], WHITE, 0.9)
    V.lump("nose", "head", 96, 291, 56, (7.5, 6, 5), INK, 0, sub=3, surface="shell"); mz = b.skin(0.0060, 4); V.marks("whisk", "head", mz, [(line(*P, w=0.8), INK) for P in (((106, 288), (118, 284), (134, 282)), ((106, 293), (116, 292), (127, 293)), ((89, 290), (84, 290), (79, 291)), ((89, 294), (84, 297), (80, 301)))], d=150, lift=0.9, fine=4)
    b.build(voxel=0.0088, smooth=4, band=0.0035, wband=0.03)
    hy.gaze(b, mz, eyes_at(V, mz, ((126, 272, 0.20), (86, 275, -0.95))), (14 * q, 10 * q), [(-1.0, -0.6), (-0.3, 0.2), (0.4, 0.8), (1.0, 1.0), (0.98, 0.1), (0.5, -0.7), (-0.3, -1.0)], [(None, WHITE, None), (so.oval(0.36, 0.66, (-0.30, -0.1)), INK, None), (so.oval(0.10, 0.18, (-0.26, 0.16)), "#FFFFFF", None)], INK, brow=(0.05, 0.6), rim=1.10, line=0.42, fine=0.0066, base=0.0022)
    k.export(out)


if __name__ == "__main__":
    stoutland(*args())
