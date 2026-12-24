# Sandslash sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/sandslash.py -- <the export's Sandslash.glb> <out.glb>
# From its 3D picture, laid out in its pixels, read in a mirror so that it stands as its bones do, on the plane the game's front
# camera sees (skeledirge.py's Low): a pangolin that has turned round to fight. Bent forward over thick thighs, one pair of long
# white claws thrust out at you, the other hand raised; a narrow mask of a face, all brow and nose, with a horn on it. Behind it
# stands a whole sheaf of quills, each as fat as an arm and brought to a point, laid over one another from crown to tail.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, tube, srgb, smoothstep, unit, outward, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, eyes_at, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.eyes_at, nf.sharp
YELLOW, YELLOWDK, YELLOWLT, TAN, TANDK, QUILL, QUILLDK, QUILLLT, WHITE, INK = "#E8C020", "#AF8A0E", "#FBE15A", "#E4C2A2", "#BA9478", "#A8601C", "#5E300C", "#D08836", "#F6F6F8", "#0E0C0C"
q = 0.00164
# each quill's point and root in the picture's pixels, with their depths, and how thick it is
QUILLS = [((325, 72, -6), (346, 178, 4), 25), ((360, 110, -22), (366, 192, -10), 18), ((378, 104, 14), (378, 196, 22), 20), ((304, 99, 34), (334, 196, 34), 23), ((266, 83, -4), (304, 188, 4), 24), ((237, 93, -26), (280, 188, -20), 22), ((200, 102, 6), (266, 204, 12), 27), ((187, 119, -30), (254, 212, -24), 22), ((143, 120, -6), (236, 226, 4), 28), ((106, 147, -14), (218, 238, -6), 26), ((195, 162, 48), (290, 224, 42), 25), ((94, 187, 14), (226, 258, 20), 29), ((148, 214, 54), (270, 252, 46), 26), ((94, 206, -26), (204, 256, -18), 23), ((69, 236, 4), (206, 282, 14), 26), ((205, 245, 72), (304, 246, 56), 24), ((68, 264, -20), (192, 288, -12), 22), ((64, 310, 14), (186, 304, 20), 26), ((130, 262, 50), (246, 280, 46), 25), ((286, 120, 36), (322, 206, 40), 20),
          ((262, 92, -58), (308, 200, -44), 24), ((206, 112, -62), (278, 212, -50), 27), ((150, 142, -60), (250, 234, -52), 28), ((104, 182, -56), (230, 256, -48), 28), ((186, 176, -84), (284, 238, -60), 26), ((84, 224, -58), (212, 278, -46), 26), ((142, 226, -88), (262, 266, -62), 26), ((82, 276, -52), (196, 298, -42), 24), ((196, 244, -94), (296, 256, -62), 24), ((308, 104, -50), (338, 196, -38), 22), ((120, 270, -80), (240, 290, -58), 24)]


def quill(b, V, n, bone, tip, root, w):
    """A fat quill, dark at the root and along its underside, light on its shoulder."""
    t, r = np.array(tip, float), np.array(root, float); S = [(0.0, 0.62), (0.25, 0.95), (0.5, 1.0), (0.75, 0.62), (0.92, 0.24), (1.0, 0.03)]; L = [r + (t - r) * s for s, _ in S]; W, F = tube([V.at(*p) for p in L], np.array([w * k for _, k in S]) * V.q, seg=14, per=3); W = np.array(W, float); a, e = V.at(*r), V.at(*t); d = e - a; s = ((W - a) @ d) / (d @ d); o = W - a - s[:, None] * d; o /= np.linalg.norm(o, axis=1, keepdims=True) + 1e-9
    k = np.clip(0.85 * smoothstep(0.55, 0.0, s) + 0.5 * np.clip(-(o @ Z), 0, 1), 0, 1)[:, None]; l = (0.7 * np.clip(o @ unit(*(Z + V.N * 0.4)), 0, 1) ** 2 * smoothstep(0.2, 0.5, s))[:, None]; b.add(n, outward((W, F)), None, bone, tint=(srgb(QUILL) * (1 - k) + srgb(QUILLDK) * k) * (1 - l) + srgb(QUILLLT) * l, fuse=False, surface="shell")


def claw(V, n, bone, L, c=WHITE):
    V.leaf(n, bone, L, c, 0.8, seg=14, surface="shell")


def add_body(b, V):
    V.flesh("trunk", "body", [(300, 252, 4, 40), (278, 290, 4, 50), (258, 332, 4, 56), (244, 368, 0, 52)], YELLOW, seg=28); V.flesh("back", "body", [(320, 206, -4, 40), (278, 226, -8, 54), (234, 262, -10, 54), (206, 304, -10, 44)], QUILLDK, seg=26); V.flesh("neck", "head", [(300, 262, 8, 34), (330, 248, 20, 36)], YELLOW)
    V.lump("thighR", "legR", 192, 348, 34, (48, 64, 42), YELLOW, 6, sub=5, fuse=True); V.flesh("shinR", "legR", [(168, 392, 40, 30), (160, 424, 44, 23), (168, 450, 48, 19)], YELLOW); V.lump("thighL", "legL", 268, 366, -30, (42, 48, 36), YELLOW, 0, sub=4, fuse=True); V.flesh("shinL", "legL", [(268, 396, -28, 27), (262, 428, -26, 22), (264, 452, -24, 18)], YELLOW)
    V.flesh("tail", "tail", [(200, 338, -18, 44), (142, 348, -28, 34), (92, 362, -38, 22), (52, 374, -46, 9), (38, 378, -48, 3)], YELLOW, seg=20)
    V.flesh("armR", "armR", [(278, 288, 32, 30), (294, 312, 52, 38), (322, 334, 70, 35), (340, 344, 78, 27)], YELLOW, seg=22); V.flesh("armL", "armL", [(330, 250, -26, 26), (362, 206, -34, 24), (398, 168, -36, 23), (432, 156, -36, 21), (442, 176, -34, 18)], YELLOW, seg=20)
    X, Y = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1]; D = V.deep; sun = lambda c, r, k: (lambda P: k * np.exp(-(((np.stack(V.pic(P), 1) - c) / r) ** 2).sum(1)) * (D(P) > 10))
    b.paint(lambda P: lx.poly_mask(X(P), Y(P), [(262, 284), (280, 270), (330, 262), (346, 300), (318, 372), (284, 384), (250, 388), (230, 382), (234, 344), (244, 310)], edge=1.8) * (D(P) > 0), TAN, on=["trunk", "neck"]); b.paint(lambda P: 0.55 * smoothstep(0, -46, D(P)), YELLOWDK, on=["trunk", "thigh", "shin", "tail", "arm"]); b.paint(lambda P: 0.55 * smoothstep(376, 420, Y(P)) * smoothstep(446, 420, Y(P)), YELLOWDK, on=["shin", "thigh"]); b.paint(sun((200, 334), (20, 34), 0.8), YELLOWLT, on=["thighR"]); b.paint(sun((292, 300), (22, 18), 0.6), YELLOWLT, on=["armR"])
    for i, L in enumerate(([(334, 322, 86, 15), (366, 332, 96, 16), (408, 350, 104, 10), (446, 371, 110, 1)], [(328, 352, 84, 14), (366, 362, 94, 15), (408, 372, 102, 9), (442, 380, 108, 1)])):
        claw(V, f"clawR{i}", "armR", L)
    for i, L in enumerate(([(436, 176, -28, 11), (456, 196, -24, 11), (468, 218, -22, 7), (470, 236, -22, 0.9)], [(446, 160, -38, 11), (466, 178, -36, 11), (476, 200, -34, 7), (476, 222, -34, 0.9)])):
        claw(V, f"clawL{i}", "armL", L)
    for t, bone, L in (("a", "legR", [(158, 450, 54, 11), (166, 472, 62, 9.5), (175, 502, 72, 1)]), ("b", "legR", [(176, 448, 52, 10), (182, 470, 60, 9), (187, 500, 68, 1)]), ("c", "legL", [(254, 454, -18, 10), (254, 474, -10, 9), (256, 502, 0, 1)]), ("d", "legL", [(272, 452, -18, 10), (274, 474, -10, 9), (272, 501, 0, 1)])):
        claw(V, "talon" + t, bone, L)


def add_head(b, V):
    V.lump("skull", "head", 346, 222, 34, (55, 42, 46), YELLOW, 0, sub=5, fuse=True); V.lump("cheeks", "head", 346, 244, 40, (50, 34, 42), TAN, 0, sub=4, fuse=True); V.flesh("snout", "head", [(350, 246, 54, 36), (356, 268, 74, 23), (358, 282, 84, 15)], YELLOW, seg=24)
    X, Y = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1]; L_ = [(280, 226), (306, 222), (326, 244), (342, 262), (347, 284), (351, 292), (366, 292), (371, 280), (378, 258), (394, 238), (412, 226)]; low = lambda P: smoothstep(-1.4, 1.4, Y(P) - np.interp(X(P), [p[0] for p in L_], [p[1] for p in L_])); b.paint(low, TAN, on=["skull", "snout"]); b.paint(lambda P: 1 - low(P), YELLOW, on=["cheeks"]); b.paint(lambda P: 0.55 * smoothstep(262, 296, Y(P)) * low(P), TANDK, on=["snout", "cheeks"]); b.paint(lambda P: 0.5 * smoothstep(20, -10, V.deep(P)), YELLOWDK, on=["skull"])
    V.leaf("horn", "head", [(364, 232, 80, 13), (366, 206, 86, 17), (367, 182, 82, 13), (366, 154, 74, 0.9)], YELLOWLT, 0.8, seg=16, surface="shell")
    for n, L in (("R", [(320, 206, 40, 15), (294, 176, 34, 20), (270, 147, 26, 15), (248, 127, 18, 1)]), ("L", [(394, 212, 30, 12), (406, 176, 26, 14), (415, 148, 22, 9), (421, 131, 18, 0.9)])):
        V.leaf("ear" + n, "ear" + n, L, YELLOW, 0.62, seg=16)


def sandslash(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); V = Low(b, q, 262, 500, flip=True, slope=0.20); add_head(b, V); face = b.skin(0.0074, 4); add_body(b, V)
    for i, (t, r, w) in enumerate(QUILLS):
        quill(b, V, f"quill{i}", "head" if r[0] > 330 else "body", t, r, w)
    b.build(voxel=0.0086, smooth=4, band=0.0045, wband=0.045)
    hy.gaze(b, face, eyes_at(V, face, ((323, 238, 0.45), (386, 240, -0.95))), (19 * q, 20.5 * q), [(-0.95, -0.98), (-0.8, -0.1), (-0.1, 0.72), (0.88, 1.02), (0.98, 0.3), (0.86, -0.18), (0.2, -0.72)], [(None, INK, None), (so.oval(0.30, 0.42, (-0.40, -0.08)), "#FFFFFF", None)], INK, brow=(0.1, 0.7), rim=1.04, line=0.3, fine=0.0095, base=0.0018)
    k.export(out)


if __name__ == "__main__":
    sandslash(*args())
