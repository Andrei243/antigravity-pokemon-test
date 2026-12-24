# Goodra-Hisui sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/goodrahisui.py -- <the export's Goodra-Hisui.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a dragon that carries an iron
# house. The shell is a wheel of dull steel taller than it is, wound out of its own tail, with two dark spots where the tail goes
# in; from under it comes a soft pink body on two pointed feet, a long neck bowed low, a sulky face, horns that arch back like
# fountains, and hands held up before it, dripping.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

import sculptkit; sculptkit.share_siblings()          # the long line it borrows from is read once
nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
strand = sibling("zoroarkhisui").strand
PINK, PINKDK, PINKLT, VIOLET, VIOLETDK, STEEL, STEELDK, STEELLT, SPOT, SPOTLT, SLIME, WHITE, INK = "#DDC0DC", "#A886AC", "#F2DEF2", "#A488D8", "#7458AC", "#D4D8E6", "#9A9EB4", "#F6F8FE", "#525C74", "#8496AC", "#B8CCD4", "#FFFFFF", "#2A2632"
q = 0.00191


def goodrahisui(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); V = sibling("frogadier").pressed(150, 360, 0.90)(b, q, 268, 499, slope=-0.42)
    V.lump("skull", "head", 100, 288, 0, (36, 34, 33), PINK, 0, sub=5, fuse=True); V.flesh("snout", "head", [(98, 306, 0, 26), (88, 316, 0, 17), (78, 322, 0, 9)], PINK, seg=22); face = b.skin(0.0070, 4); V.flesh("neck", "head", [(116, 278, 0, 28), (144, 270, 0, 23), (170, 288, 0, 24)], PINK, seg=22)
    V.flesh("trunk", "body", [(184, 304, 0, 26), (206, 340, 0, 30), (232, 374, 0, 38), (274, 388, 0, 45), (316, 386, 0, 48), (342, 382, 0, 38)], PINK, seg=26)
    V.flesh("legR", "legR", [(332, 384, 18, 36), (342, 418, 24, 28), (354, 452, 26, 15), (356, 476, 26, 9), (352, 492, 32, 7), (346, 502, 40, 3)], PINK, seg=20); V.flesh("legL", "legL", [(262, 406, -22, 28), (258, 438, -26, 19), (262, 458, -26, 10), (258, 472, -20, 8), (244, 479, -12, 3)], PINK, seg=18)
    V.flesh("armR", "armR", [(252, 352, 30, 14), (248, 374, 38, 13), (224, 388, 46, 11), (200, 390, 50, 9), (186, 398, 52, 6)], PINK, seg=16); V.flesh("armL", "armL", [(204, 358, -18, 13), (184, 380, -22, 11), (164, 404, -20, 9), (160, 418, -18, 6)], PINK, seg=16)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; poly = lambda O_, e=2.0: (lambda P: lx.poly_mask(X(P), Y(P), O_, edge=e)); on = ["skull", "snout", "neck", "trunk", "leg", "arm"]
    b.paint(lambda P: 0.5 * smoothstep(0, -40, D(P)), PINKDK, on=on); b.paint(lambda P: 0.6 * np.exp(-(((X(P) - 90) / 18) ** 2 + ((Y(P) - 276) / 12) ** 2)), PINKLT, on=["skull"]); b.paint(lambda P: 0.45 * smoothstep(440, 480, Y(P)), PINKDK, on=["leg"])
    for n, O_ in ((["skull", "snout"], [(60, 326), (100, 317), (130, 298), (150, 280), (150, 320), (122, 340), (60, 345)]), (["neck", "trunk"], [(130, 292), (150, 274), (174, 282), (198, 312), (224, 354), (228, 384), (190, 384), (170, 340), (150, 306)]), (["trunk"], [(200, 384), (250, 384), (304, 399), (330, 420), (350, 450), (280, 470), (200, 430)])):
        b.paint(poly(O_), VIOLET, on=n)
    # The shell: a wheel, its last turn wound on from the tail
    turn_ = lambda P: srgb(STEEL)
    def steel(W, d0):
        XX, YY = V.pic(W); h = V.deep(W) - d0; g = np.exp(-(((XX - 300) / 62) ** 2 + ((YY - 200) / 44) ** 2))[:, None] * (h > 0)[:, None]; s = smoothstep(250, 350, YY)[:, None] * 0.75; c = srgb(STEEL) * (1 - s) + srgb(STEELDK) * s; c = c * (1 - 0.35 * (h < -10)[:, None]) + srgb(STEELDK) * 0.35 * (h < -10)[:, None]; return c * (1 - 0.8 * g) + srgb(STEELLT) * 0.8 * g
    ball = sibling("riolu").ball; from sculptkit import outward, tube
    e_ = V.at(340, 230, 0) - V.at(300, 230, 0); S_ = ball(V.at(324, 230, 0), np.array((125, 62, 119)) * V.q, e_ / np.linalg.norm(e_), Z, sub=5); b.add("wheel", outward(S_), None, "tail", tint=steel(np.array(S_[0]), 0), fuse=False, surface="metal")
    L = np.array([(322, 384, 0, 40), (374, 380, 0, 48), (420, 346, 0, 44), (446, 296, 0, 36), (452, 244, 0, 27), (438, 194, 0, 21), (408, 154, 0, 15), (368, 128, 0, 10), (330, 118, 0, 5)], float); Q, F_ = tube([V.at(*p[:3]) for p in L], L[:, 3] * V.q, seg=26, per=8); W = np.array(Q); XX, YY = V.pic(W); rr = np.hypot(XX - 326, YY - 232); edge = np.interp(np.degrees(np.arctan2(YY - 232, XX - 326)), [-20, 10, 30, 50, 70, 100], [146, 143, 141, 146, 158, 172]); m = smoothstep(-1.5, 1.5, rr - edge)[:, None]; b.add("coil", outward((W, [list(f) for f in F_])), None, "tail", tint=steel(W, 0) * (1 - m) + srgb(VIOLET) * m, fuse=False, surface="metal")
    V.lump("hub", "tail", 387, 225, 52, (20, 26, 22), STEELLT, 0, sub=4, surface="metal"); T = V.tree("wheel", "coil"); M = lambda n, bone, t, L_, l=0.9, f=7.0: V.marks(n, bone, t, L_, d=190, lift=l, fine=f)
    M("wind", "tail", T, [(line((372, 204), (388, 192), (412, 198), (434, 226), (438, 262), (424, 304), (398, 332), (366, 348), (334, 349), w=1.7), STEELDK)]); M("spots", "tail", T, [(oval(394, 384, 11, 23, 6), SPOT), (oval(425, 361, 9, 20, 12), SPOT)]); M("spotl", "tail", T, [(oval(396, 395, 7, 11, 10), SPOTLT), (oval(427, 370, 6, 9, 14), SPOTLT)], 1.8)
    V.lump("cheek", "head", 126, 291, 24, (9.5, 17, 6), SPOT, -16, sub=3, surface="shell"); V.lump("cheekl", "head", 129, 300, 27, (6, 7, 4.4), SPOTLT, -16, sub=3, surface="shell"); M("mouth", "head", face, [(line((99, 320), (97, 327), (92, 332), w=1.2), INK)])
    G = [(0, PINK), (0.5, PINKLT), (1, PINK)]
    for i, (L, f) in enumerate((([(100, 268, 14, 12), (98, 240, 22, 12), (116, 208, 28, 13), (152, 187, 30, 12), (192, 184, 30, 11), (224, 206, 28, 10), (244, 238, 26, 8), (266, 260, 24, 5), (290, 272, 24, 5), (297, 262, 24, 4.4), (284, 252, 24, 3.4), (276, 252, 26, 1.5)], 1), ([(86, 266, -12, 10), (66, 244, -20, 11), (62, 216, -24, 11), (82, 202, -26, 9), (112, 204, -28, 8), (142, 222, -28, 6.4), (172, 242, -28, 4.6), (196, 248, -28, 3.6), (199, 243, -28, 3), (184, 238, -28, 1)], 1), ([(84, 270, 14, 6), (74, 254, 18, 5), (66, 238, 20, 1)], 1), ([(74, 276, -6, 6), (54, 268, -10, 4.6), (36, 255, -12, 1)], 1))):
        strand(V, f"horn{i}", "head", L, G if i != 1 else [(0, PINKDK), (1, PINK)], f, seg=14, surface="skin")
    for i, (bone, x, y, z, r, d) in enumerate((("head", 113, 324, 363, 6, 20), ("head", 106, 324, 342, 4, 16), ("head", 121, 322, 339, 4, 22), ("armR", 219, 394, 428, 5.5, 46), ("armR", 208, 394, 414, 5, 48), ("armR", 214, 394, 408, 7, 47), ("armL", 185, 398, 433, 5, -14), ("armL", 176, 398, 420, 4, -16), ("armL", 180, 396, 412, 6, -15))):
        V.roll(f"drip{i}", bone, [(x, y - 8, d, r), (x, y + (z - y) * 0.45, d + 2, r * 0.8), (x, z - r, d + 3, r * 1.0)], SLIME, seg=10, per=4, surface="skin")
    for i, (bone, L) in enumerate((("armR", [(192, 394, 52, 6), (184, 400, 56, 4.6), (178, 404, 57, 1)]), ("armR", [(198, 392, 46, 6), (186, 390, 44, 4.6), (180, 396, 43, 1)]), ("armL", [(162, 412, -14, 6), (154, 418, -10, 4.6), (158, 426, -8, 1)]), ("armL", [(162, 412, -24, 6), (164, 422, -26, 4), (166, 428, -26, 1)]))):
        V.leaf(f"finger{i}", bone, L, PINK, 0.9, seg=9, surface="skin")
    b.build(voxel=0.0100, smooth=5, band=0.0045, wband=0.04)
    hy.gaze(b, face, eyes_at(V, face, ((100, 307, 0.28),)) + [across(V, face, 82, 306, tip=0.8, turn=-0.5)], (13 * q, 8.5 * q), [(-1.0, 0.45), (0.0, 0.72), (1.0, 0.98), (0.92, -0.1), (0.4, -0.85), (-0.2, -0.95), (-0.7, -0.25)], [(None, WHITE, None), (so.oval(0.52, 0.95, (-0.16, 0.10)), "#4A5874", None), (so.oval(0.36, 0.34, (-0.12, -0.42)), "#8CA4B8", None), (so.oval(0.14, 0.22, (-0.40, 0.42)), "#FFFFFF", None)], INK, brow=(0.05, 0.4), rim=1.12, line=0.42, fine=0.0080, base=0.0020)
    k.export(out)


if __name__ == "__main__":
    goodrahisui(*args())
