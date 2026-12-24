# Naganadel sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/naganadel.py -- <the export's Naganadel.glb> <out.glb>
# From its 3D picture, laid out in its pixels, read in a mirror so that it lies as its bones do, on the plane the game's front camera sees
# (skeledirge.py's Low): a wasp whose sting is the engine of it. The great violet abdomen, ringed with magenta, trails its white
# needle as long as the rest, with two lesser ones beside; out of the front of it climbs a thin arched neck to a small horned dragon's head,
# the second face, visored in cyan; small clawed arms, spurs at the shoulder, and ragged wings with a magenta star in each web.
#
# The picture shows it from behind its sting; here the head looks the way it flies, which is the way its bones face.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
from sculptkit import spline
VIO, VIODK, VIOLT, DEEP, DEEPDK, PINKM, PINKDK, PINKLT, BONE, BONEDK, CYAN, INK = "#9A6CDC", "#6A42AC", "#BE98F4", "#5A28A8", "#3A1678", "#E83CB0", "#A41E7C", "#F884D0", "#EFE4F2", "#BCA8C8", "#7CF0F4", "#161020"
q = 0.00150


def naganadel(src, out):
    k = Kit(src, coat="shell"); b = lx.Beast(k); V = Low(b, q, 290, 402, flip=True, slope=0.72)
    V.lump("sac", "body", 258, 296, 0, (78, 68, 68), DEEP, 0, sub=5, fuse=True); V.flesh("root", "body", [(214, 306, 0, 54), (190, 312, 0, 44), (174, 316, 0, 32)], PINKM, seg=30); V.flesh("thorax", "body", [(306, 262, 0, 38), (326, 240, 0, 27), (340, 224, 0, 21)], VIO, seg=24)
    V.flesh("neck", "head", [(338, 226, 0, 19), (354, 206, 0, 14), (358, 184, 0, 12.5), (350, 164, 0, 13), (352, 148, 0, 15)], VIO, seg=22); V.lump("skull", "head", 362, 142, 0, (22, 18, 18), VIO, 0, sub=4, fuse=True); V.flesh("snout", "head", [(372, 145, 0, 15), (390, 151, 0, 10), (404, 156, 0, 6), (410, 157, 0, 3)], VIO, seg=20); face = b.skin(0.0070, 4)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; sun = lambda c, r, k_: (lambda P: k_ * np.exp(-(((np.stack(V.pic(P), 1) - c) / r) ** 2).sum(1)) * (D(P) > 0))
    b.paint(lambda P: 0.55 * smoothstep(300, 366, Y(P)), DEEPDK, on=["sac"]); b.paint(lambda P: 0.45 * smoothstep(-10, -64, D(P)), DEEPDK, on=["sac"]); b.paint(lambda P: smoothstep(1.06, 0.98, (((X(P) - 264) / 62) ** 2 + ((Y(P) - 232) / 16) ** 2) ** 0.5), VIO, on=["sac"]); b.paint(sun((268, 268), (26, 14), 0.5), VIOLT, on=["sac"])
    b.paint(lambda P: smoothstep(1.05, 0.97, (((X(P) - 268) / 38) ** 2 + ((Y(P) - 312) / 34) ** 2) ** 0.5) * smoothstep(20, 34, np.abs(D(P))), VIO, on=["sac"]); b.paint(lambda P: smoothstep(-2.5, 2.5, 226 + 9 * np.cos((Y(P) - 300) / 9.0) - X(P)), PINKM, on=["sac"]); b.paint(lambda P: 0.7 * smoothstep(3.6, 1.8, np.abs(X(P) - 206 - 0.0016 * (Y(P) - 308) ** 2 * -1)), PINKDK, on=["sac", "root"]); b.paint(lambda P: 0.55 * smoothstep(316, 356, Y(P)), PINKDK, on=["root"])
    b.paint(lambda P: 0.55 * smoothstep(0, -18, D(P)), VIODK, on=["neck", "skull", "snout", "thorax"]); b.paint(lambda P: smoothstep(-1.5, 1.5, np.interp(Y(P), [140, 164, 184, 206, 230, 262], [334, 340, 350, 346, 330, 300]) - X(P)), DEEP, on=["neck", "thorax"]); b.paint(lambda P: smoothstep(-1.5, 1.5, Y(P) - np.interp(X(P), [352, 372, 392, 412], [156, 153, 156, 159])), PINKM, on=["skull", "snout"])
    S_ = lambda n, bone, L, seg=20: V.roll(n, bone, L, BONE, seg=seg, per=6, surface="shell")
    S_("needle", "body", [(204, 310, 0, 33), (184, 315, 0, 29), (160, 322, 0, 21), (120, 334, 0, 16.5), (76, 347, 0, 14.5), (44, 356, 0, 13), (30, 361, 0, 12)], 24); V.roll("needlet", "body", [(33, 360, 0, 12), (24, 363, 0, 11), (14, 367, 0, 7), (4, 371, 0, 1)], INK, seg=20, surface="shell"); V.roll("needler", "body", [(83, 345, 0, 14.6), (82, 345.4, 0, 15.8), (79, 346, 0, 15.8), (78, 346.4, 0, 14.6)], BONEDK, seg=22, per=2, surface="shell"); V.leaf("needles", "body", [(150, 336, 0, 5), (128, 350, 0, 4), (110, 362, 0, 0.8)], BONEDK, 0.5, seg=8, surface="shell")
    for t, s in (("R", 1), ("L", -1)):
        S_("dart" + t, "body", [(258, 316, 52 * s, 13), (256, 330, 64 * s, 11), (252, 350, 72 * s, 7.6), (250, 360, 76 * s, 6.6)]); V.roll("dartt" + t, "body", [(250, 359, 75.5 * s, 6.6), (248, 366, 78 * s, 5), (246, 374, 80 * s, 1)], INK, seg=14, surface="shell"); V.leaf("fin" + t, "body", [(300, 302, 52 * s, 5), (320, 304, 66 * s, 7), (344, 303, 78 * s, 0.9)], DEEP, 0.35, seg=10, surface="shell")
        V.leaf("spur" + t, "body", [(330, 228, 18 * s, 10), (344, 210, 38 * s, 8), (356, 186, 58 * s, 0.9)], BONE, 0.9, seg=14, surface="shell"); V.roll("arm" + t, "arm" + t, [(336, 238, 16 * s, 9), (352, 250, 32 * s, 6.6), (362, 268, 40 * s, 5.4)], VIO, seg=14, surface="skin"); V.roll("hand" + t, "arm" + t, [(362, 268, 40 * s, 5.4), (376, 262, 48 * s, 4.8), (386, 256, 52 * s, 4.4)], VIOLT, seg=12, surface="skin")
        for i, (x, y, d) in enumerate(((398, 244, 50), (404, 262, 58), (392, 274, 62))):
            V.leaf(f"claw{t}{i}", "arm" + t, [(384, 257, 51 * s, 4.4), ((384 + x) / 2 + 2, (257 + y) / 2, (51 + d) / 2 * s, 4.4), (x, y, d * s, 0.8)], PINKM, 0.8, seg=8, surface="shell")
        wing = [(334, 222), (330, 184), (318, 146), (296, 116), (262, 104), (300, 98), (270, 86), (232, 86), (196, 98), (158, 76), (168, 112), (150, 134), (118, 132), (148, 158), (142, 196), (152, 236), (168, 268), (180, 226), (204, 198), (232, 194), (252, 212), (272, 194), (296, 198), (314, 220)]
        web = [(324, 208), (318, 176), (304, 142), (280, 118), (246, 104), (212, 108), (184, 122), (166, 146), (158, 180), (160, 220), (166, 240), (176, 210), (200, 186), (232, 182), (252, 198), (272, 182), (298, 186)]
        dd = lambda X_, Y_, s=s: s * (12 + 0.78 * np.maximum(334 - np.asarray(X_, float), 0))
        V.sail("wing" + t, "wing" + t, wing, VIO, dd, 6.5, fine=10, surface="skin")
        for f in (1, -1):
            V.sail(f"web{t}{f}", "wing" + t, web, lambda X_, Y_: srgb(DEEP) + (srgb(DEEPDK) - srgb(DEEP)) * smoothstep(130, 230, np.asarray(Y_))[:, None], lambda X_, Y_, f=f, dd=dd: dd(X_, Y_) + f * 5.4, 2.6, fine=11, surface="skin"); V.sail(f"stara{t}{f}", "wing" + t, sharp([(196, 116), (204, 128), (218, 128), (208, 138), (212, 154), (198, 146), (184, 154), (188, 138), (176, 130), (190, 128)]), PINKM, lambda X_, Y_, f=f, dd=dd: dd(X_, Y_) + f * 8.4, 2.0, fine=8, surface="skin"); V.sail(f"starb{t}{f}", "wing" + t, sharp([(160, 178), (168, 186), (178, 184), (172, 194), (176, 204), (164, 200), (156, 206)]), PINKM, lambda X_, Y_, f=f, dd=dd: dd(X_, Y_) + f * 8.4, 2.0, fine=8, surface="skin")
        V.leaf("thumb" + t, "wing" + t, [(300, 112, s * 40, 7), (324, 98, s * 32, 5), (352, 92, s * 26, 0.9)], PINKM, 0.6, seg=10, surface="shell")
        V.leaf("horn" + t, "head", [(360, 132, 9 * s, 7), (340, 122, 15 * s, 5.5), (314, 116, 20 * s, 0.9)], PINKM, 0.6, seg=10, surface="shell"); V.leaf("hornb" + t, "head", [(358, 142, 12 * s, 6), (338, 138, 19 * s, 4.6), (318, 138, 24 * s, 0.8)], PINKDK, 0.6, seg=10, surface="shell"); V.leaf("tusk" + t, "head", [(350, 140, 15 * s, 6), (366, 133, 20 * s, 4.4), (386, 127, 21 * s, 0.8)], BONE, 0.9, seg=10, surface="shell")
    V.leaf("crest", "head", [(366, 128, 0, 8), (356, 114, 0, 6.5), (342, 100, 0, 0.9)], VIO, 0.6, seg=12, surface="shell"); V.leaf("nosehorn", "head", [(394, 145, 0, 6), (400, 138, 0, 4), (404, 128, 0, 0.8)], VIO, 0.7, seg=10, surface="shell")
    b.build(voxel=0.0086, smooth=4, band=0.0045, wband=0.035)
    hy.gaze(b, face, eyes_at(V, face, ((376, 144, 0.05),)) + [across(V, face, 374, 142, tip=0.8, turn=0.5)], (14.5 * q, 8 * q), [(-1.0, -0.62), (-0.2, 0.36), (0.5, 0.95), (1.0, 0.72), (0.82, -0.25), (0.2, -0.82), (-0.5, -0.96)], [(None, CYAN, "#2C8088"), (so.oval(0.36, 0.52, (-0.05, 0.0)), "#E8FFFF", "#6CB8BC")], INK, brow=(0.05, 0.5), rim=1.16, line=0.55, fine=0.0066, base=0.0018)
    k.export(out)


if __name__ == "__main__":
    naganadel(*args())
