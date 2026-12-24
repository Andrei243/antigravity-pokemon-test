# Zigzagoon-Galar sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/zigzagoongalar.py -- <the export's Zigzagoon-Galar.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a small punk who never stops. All
# coat and mouth: a white face with a black star round each pink eye, a jagged grin and a tongue that will not go back in;
# and behind it the coat in saw-toothed rings, black and white by turns, laid like slates, to a black brush.
#
# slate(...) serves linoonegalar.py too: one tooth of such a coat, a flat-sided point.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
from sculptkit import outward, spline
WHITE, WHITEDK, BLACK, BLACKLT, PINK, PINKDK, MAW, TONGUE, TONGUELT, INK = "#F6F5F4", "#CFCDD0", "#2C2826", "#48423E", "#F0408C", "#B01E60", "#B03064", "#F490B4", "#FBB8D0", "#141012"
q = 0.00086


def slate(V, name, bone, p, tip, wide, out, colour, thick=0.32):
    """A point from p to tip (places in the world), wide pixels across its shoulders, standing on the side that looks along out."""
    p, tip, out = np.array(p, float), np.array(tip, float), np.array(out, float); u = tip - p; out = out - u * (out @ u) / (u @ u); out /= np.linalg.norm(out); s = np.cross(u, out); s /= np.linalg.norm(s); m = p + u * 0.36; w = wide * V.q; W = [p + s * w * 0.62, p - s * w * 0.62, m + s * w, m - s * w, m + out * w * thick, p + out * w * thick * 0.5, tip, m - out * w * thick * 0.6, p - out * w * thick * 0.5]
    V.b.add(name, outward((np.array(W), [[0, 2, 4, 5], [1, 5, 4, 3], [2, 6, 4], [3, 4, 6], [2, 7, 6], [3, 6, 7], [0, 8, 7, 2], [1, 3, 7, 8], [0, 5, 1, 8]])), colour, bone, fuse=False, surface="fur")


def zigzagoongalar(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = Low(b, q, 262, 416, slope=-0.62)
    V.lump("head", "head", 158, 206, 6, (82, 80, 76), WHITE, 0, sub=5, fuse=True); face = b.skin(0.0052, 4)
    V.lump("chest", "body", 222, 262, 0, (76, 84, 72), WHITE, 0, sub=5, fuse=True); V.lump("trunk", "body", 288, 288, 0, (72, 72, 66), WHITE, 0, sub=5, fuse=True); V.flesh("rump", "body", [(320, 302, 0, 58), (354, 316, 0, 50), (384, 326, 0, 36)], WHITE, seg=24); V.flesh("tail", "tail", [(376, 330, 0, 40), (408, 332, 0, 42), (438, 328, 0, 28), (458, 326, 0, 8)], BLACK, seg=22)
    b.paint(lambda P: 0.45 * smoothstep(0, -70, V.deep(P)), WHITEDK, on=["head", "chest", "trunk", "rump"])
    # The coat: rings of slates round a line that runs back from the head
    A = np.array([(156, 212, 0, 78), (196, 236, 0, 88), (240, 262, 0, 86), (286, 284, 0, 78), (330, 304, 0, 66), (372, 322, 0, 50), (410, 332, 0, 44), (450, 330, 0, 24)], float); n_ = 0
    def ring(t, count, reach, wide, colour, bone, a0=0.0, a1=360.0, dip=0.0):
        nonlocal n_
        i = min(int(t), len(A) - 2); f = t - i; c = A[i] * (1 - f) + A[i + 1] * f; g = A[i + 1] - A[i]; g = g[:3] / np.linalg.norm(g[:3]); side = np.array((-g[1], g[0], 0.0)); C = V.at(*c[:3]); G = V.at(*(c[:3] + g * 10)) - V.at(*(c[:3] - g * 10)); G /= np.linalg.norm(G); P = V.at(*(c[:3] + side * 10)) - V.at(*(c[:3] - side * 10)); P = P - G * (P @ G); P /= np.linalg.norm(P); N = np.cross(G, P)
        for j in range(count):
            a = math.radians(a0 + (a1 - a0) * (j + 0.5 * (n_ % 2)) / count); o = P * math.cos(a) + N * math.sin(a); r = c[3] * V.q; tl = reach * (1.18 if j % 2 else 0.88); slate(V, f"slate{n_}_{j}", bone, C + o * r * 0.94 - G * 14 * V.q, C + o * (r * 1.02 + dip * V.q) + G * tl * V.q, wide, o, colour)
        n_ += 1
    ring(0.45, 7, 50, 30, WHITE, "head", 172, 368, 6.0)
    for t, c, bone, r, w, L, d in ((1.25, WHITE, "head", 10, 34, 58, 8), (1.9, BLACK, "body", 10, 33, 56, 8), (2.7, WHITE, "body", 10, 31, 54, 8), (3.45, BLACK, "body", 9, 30, 52, 8), (4.2, WHITE, "body", 9, 26, 48, 7), (4.85, BLACK, "body", 8, 24, 46, 7), (5.35, WHITE, "tail", 8, 20, 40, 8), (5.75, BLACK, "tail", 9, 24, 62, 16), (6.3, BLACK, "tail", 8, 20, 56, 12), (6.9, BLACK, "tail", 6, 14, 36, 4)):
        ring(t, r, L, w, c, bone, dip=d)
    # Beard and breast
    for i, (x0, y0, x, y, d, w, c, bone) in enumerate(((98, 262, 76, 285, 26, 12, WHITE, "head"), (92, 244, 66, 256, 22, 12, WHITE, "head"), (90, 214, 66, 222, 18, 11, WHITE, "head"), (116, 268, 112, 317, 44, 17, WHITE, "head"), (204, 262, 214, 302, 60, 17, WHITE, "head"), (222, 244, 240, 292, 54, 15, WHITE, "head"), (190, 270, 180, 312, 58, 14, WHITE, "head"), (118, 292, 111, 350, 22, 20, BLACK, "body"), (146, 300, 140, 365, 32, 23, BLACK, "body"), (176, 306, 187, 379, 38, 24, BLACK, "body"), (204, 304, 208, 360, 44, 21, BLACK, "body"), (228, 306, 236, 362, 46, 21, BLACK, "body"), (160, 330, 156, 376, 14, 16, WHITE, "body"), (190, 344, 201, 394, 22, 18, WHITE, "body"), (216, 350, 214, 398, 30, 16, BLACK, "body"), (234, 352, 236, 405, 34, 17, BLACK, "body"))):
        p, tp = V.at(x0, y0, d), V.at(x, y, d + 6); slate(V, f"beard{i}", bone, p, tp, w, V.N, c)
    # Ears: three points each
    for t, d, E_ in (("R", 30, ((232, 178, 252, 90, 26), (246, 176, 307, 101, 27), (252, 184, 320, 149, 22), (226, 176, 222, 122, 18))), ("L", -34, ((112, 146, 121, 76, 21), (124, 146, 148, 97, 16), (102, 154, 92, 112, 16)))):
        for i, (x0, y0, x, y, w) in enumerate(E_):
            V.leaf(f"ear{t}{i}", "head", [(x0, y0, d, w * 0.62), ((x0 + x) / 2, (y0 + y) / 2, d + 5, w), (x, y, d, 1)], WHITE, 0.45, seg=10, surface="fur")
    M = lambda n, L, l=0.9, f=5.0: V.marks(n, "head", face, L, d=170, lift=l, fine=f)
    M("star", [([(98, 170), (120, 165), (158, 166), (178, 144), (197, 170), (221, 178), (204, 199), (206, 225), (180, 210), (148, 217), (148, 196), (132, 182), (112, 184), (100, 196), (90, 190)], BLACK)]); M("starL", [([(99, 152), (99, 172), (96, 196), (88, 214), (80, 224), (80, 196), (86, 170)], BLACK)])
    M("maw", [([(92, 246), (99, 250), (106, 235), (119, 246), (128, 234), (146, 246), (160, 234), (184, 250), (218, 236), (206, 256), (190, 272), (168, 284), (140, 292), (124, 292), (108, 276)], MAW)]); M("lip", [(line((90, 242), (100, 268), (114, 286), (126, 297), w=2.6), WHITE), (line((220, 235), (208, 256), (192, 274), w=2.6), WHITE)], 2.0)
    V.lump("snout", "head", 122, 214, 44, (39, 28, 37), WHITE, 0, sub=4, surface="fur")
    for i, (x, y, d, w) in enumerate(((104, 236, 68, 8), (121, 240, 72, 8), (138, 239, 74, 8), (154, 235, 72, 8), (172, 238, 72, 9))):
        slate(V, f"grin{i}", "head", V.at(x, y - 9, d), V.at(x + 1, y + 13, d + 6), w, V.N, WHITE)
    V.lump("nose", "head", 112, 200, 84, (18, 13, 10), BLACK, 0, sub=3, surface="shell")
    V.flesh("tongue", "head", [(182, 262, 66, 16), (166, 276, 84, 24), (160, 300, 92, 27), (164, 316, 88, 20), (166, 328, 82, 7)], TONGUE, seg=20, fuse=False, surface="skin"); V.marks("groove", "head", V.tree("tongue"), [(line((158, 262), (152, 278), (156, 294), (163, 308), w=1.4), "#C85C84")], d=170, lift=0.8, fine=5)
    F = lambda n, bone, L, c, f=0.9, s=8: V.leaf(n, bone, L, c, f, seg=s, surface="shell"); F("fang0", "head", [(114, 288, 66, 5), (115, 280, 68, 4), (115, 268, 68, 0.8)], WHITE); F("fang1", "head", [(192, 274, 66, 6), (188, 268, 68, 5), (183, 262, 68, 0.8)], WHITE)
    # Paws
    V.flesh("armR", "legR", [(268, 300, 50, 34), (252, 308, 74, 32), (236, 308, 84, 29)], BLACK, seg=22, fuse=False, surface="fur"); V.flesh("armL", "legL", [(124, 308, -4, 30), (96, 312, 0, 27), (66, 318, 6, 23)], BLACK, seg=20, fuse=False, surface="fur"); V.flesh("footR", "hindR", [(276, 366, 40, 24), (274, 388, 48, 20), (270, 398, 52, 14)], WHITE, seg=18, fuse=False, surface="fur"); V.flesh("footL", "hindL", [(340, 356, -34, 22), (364, 362, -34, 17), (376, 360, -32, 11)], WHITE, seg=16, fuse=False, surface="fur")
    for i, (bone, x0, y0, d0, x, y, d, w, c) in enumerate((("legR", 230, 292, 96, 223, 273, 104, 8, WHITE), ("legR", 249, 290, 100, 250, 271, 108, 9, WHITE), ("legR", 268, 294, 94, 276, 277, 102, 9, WHITE), ("legL", 58, 308, 10, 40, 316, 14, 6, WHITE), ("legL", 54, 318, 14, 36, 326, 18, 6, WHITE), ("legL", 56, 328, 12, 38, 337, 14, 6, WHITE), ("hindR", 264, 404, 56, 268, 418, 62, 6, BLACK), ("hindR", 276, 400, 58, 282, 414, 64, 6, BLACK), ("hindR", 286, 392, 54, 294, 405, 58, 6, BLACK), ("hindL", 382, 330, -30, 395, 338, -28, 6, BLACK), ("hindL", 378, 346, -28, 389, 352, -26, 6, BLACK), ("hindL", 372, 360, -28, 384, 364, -26, 6, BLACK))):
        F(f"claw{i}", bone, [(x0, y0, d0, w), ((x0 + x) / 2, (y0 + y) / 2, (d0 + d) / 2 + 2, w * 0.8), (x, y, d, 0.8)], c)
    b.build(voxel=0.0068, smooth=4, band=0.003, wband=0.026)
    hy.gaze(b, face, eyes_at(V, face, ((179, 189, 0.30), (91, 195, -0.75))), (22 * q, 15.5 * q), [(-1.0, 0.86), (0.0, 0.92), (1.0, 0.92), (0.98, 0.0), (0.62, -0.76), (0.0, -1.0), (-0.62, -0.76), (-0.98, 0.0)], [(None, PINK, None), (so.oval(0.22, 0.58, (0.04, 0.14)), INK, None), (so.oval(0.24, 0.26, (-0.42, 0.52)), "#FFFFFF", None)], INK, brow=(0.05, 0.3), rim=1.12, line=0.30, fine=0.0050, base=0.0018, shut=PINK)
    k.export(out)


if __name__ == "__main__":
    zigzagoongalar(*args())
