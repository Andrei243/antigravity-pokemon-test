# Dragonair sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dragonair.py -- <the export's Dragonair.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (tapukoko.py's Easel): a river that has stood
# up. One line all the way: from a whip with two crystals on it the body comes forward along the ground, goes round in one wide
# bend thicker than itself, and rises before you in a long swan's neck, white breast forward and a blue back behind it, to a
# small gentle head bent down. A white horn, a crystal at the throat, and for ears a pair of white wings.
#
# WRITTEN TO BE GROWN FROM: river (a body along a line in two colours, its belly turning as it goes, the edge between them clean) and
# crystal (a dark glass ball with its light in it) serve its kin.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, tube, srgb, smoothstep, unit, spline, outward, args, sibling

tk = sibling("tapukoko"); hy, lx, so, ball, Z, oval, line, Easel = tk.hy, tk.lx, tk.so, tk.ball, tk.Z, tk.oval, tk.line, tk.Easel
eyes_at = sibling("scorbunny").eyes_at
BLUE, BLUEDK, BLUELT, WHITE, SHADE, INDIGO, INDIGODK, PEARL, INK, WINE = "#2B9BE4", "#1A6CB4", "#6CC4F6", "#F6F7FA", "#C3CCDA", "#4A55B8", "#242C80", "#E4E8FF", "#120F1A", "#8E2A5C"
q = 0.00205
G = 500
# (right in the picture, near, height, half width, all in pixels; the bone; which way its belly looks: right, up, near; half of the white in degrees)
PATH = [(88, -22, 212, 1.4, "body", (0, -1, 0), 40), (78, -22, 194, 4, "body", (0, -1, 0), 40), (69, -24, 168, 6.5, "body", (-0.6, -0.8, 0), 40), (64, -28, 134, 8, "body", (-0.8, -0.6, 0), 42), (72, -36, 100, 10, "body", (-0.6, -0.8, 0), 44), (96, -48, 66, 13, "body", (-0.3, -1, 0), 46), (136, -64, 40, 18, "body", (0, -1, 0), 50), (186, -84, 28, 23, "body", (0, -1, -0.1), 52), (244, -104, 30, 28, "seg1", (0, -1, -0.2), 54), (304, -114, 33, 32, "seg2", (0.1, -1, -0.3), 56), (360, -104, 36, 35, "seg3", (0.4, -1, -0.3), 58),
        (404, -68, 38, 37, "seg3", (0.9, -0.9, 0), 60), (424, -20, 39, 38, "seg4", (1, -0.9, 0.3), 60), (408, 28, 40, 39, "seg5", (0.7, -0.9, 0.7), 60), (364, 62, 41, 40, "seg5", (0.2, -0.9, 1), 61), (308, 78, 42, 41, "seg6", (0, -0.9, 1), 62), (254, 74, 46, 42, "seg6", (-0.3, -0.8, 1), 63), (216, 56, 66, 42, "seg7", (-0.8, -0.5, 1), 64), (203, 40, 102, 38.5, "seg8", (-1, -0.1, 0.9), 64), (207, 30, 144, 33, "seg8", (-1, 0.1, 0.8), 63), (219, 26, 188, 27, "seg9", (-1, 0.1, 0.75), 62), (235, 26, 228, 21.5, "seg10", (-1, 0.1, 0.75), 58), (252, 28, 264, 17, "seg10", (-1, 0, 0.75), 34), (267, 30, 298, 15, "seg11", (-1, 0, 0.75), 4), (277, 32, 330, 15, "seg11", (-1, 0, 0.75), 4)]


def river(b, V, name, path, at, seg=36, per=7, k0=13):
    """The body along path. Under it lies a thinner one that carries the bones; k0 of each ring's columns are the belly's, so
    that the two colours meet along the columns and never across them."""
    C = np.array([at(*p[:3]) for p in path]); r = np.array([p[3] for p in path]) * V.q
    for i in range(len(path) - 1):
        b.add(f"core{i}", tube(np.array([C[i], (C[i] + C[i + 1]) / 2, C[i + 1]]), np.array([r[i], (r[i] + r[i + 1]) / 2, r[i + 1]]) * (0.55 if i < 5 else 0.70), seg=14, per=3), BLUE, path[i][4])
    n = (len(path) - 1) * per + 1; t = np.linspace(0, len(path) - 1, n); I = np.arange(len(path)); c = spline(C, n=n); u = np.linspace(0, len(path) - 1, len(c)); R = np.interp(u, np.linspace(0, len(path) - 1, len(spline([(i, w, 0) for i, w in zip(I, r)], n=n))), spline([(i, w, 0) for i, w in zip(I, r)], n=n)[:, 1]); B = np.array([V.m * p[5][0] * V.E + p[5][1] * Z + p[5][2] * V.N for p in path]); H = np.radians([p[6] for p in path])
    m = len(c); T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); W, K = [], []; A0 = np.linspace(-1, 1, k0); A1 = np.linspace(0, 1, seg - k0 + 2)
    for i in range(m):
        f = np.array([np.interp(u[i], I, B[:, j]) for j in range(3)]); f = unit(*(f - T[i] * (f @ T[i]))); s = np.cross(T[i], f); h = np.interp(u[i], I, H); a = np.concatenate([A0 * h, h + A1 * (2 * math.pi - 2 * h)])
        for j, x in enumerate(a):
            o = f * math.cos(x) + s * math.sin(x); W.append(c[i] + o * max(R[i], 0.0008))
            if j < k0:
                w = np.clip(0.75 * np.clip(-(o @ Z) - 0.15, 0, 1), 0, 1); K.append(srgb(WHITE) * (1 - w) + srgb(SHADE) * w)
            else:
                w = np.clip(0.55 * np.clip(-(o @ V.N) - 0.1, 0, 1) + 0.35 * np.clip(-(o @ Z), 0, 1), 0, 0.9); l = 0.45 * np.clip(o @ unit(*(Z + V.N * 0.6)), 0, 1) ** 3; K.append((srgb(BLUE) * (1 - w) + srgb(BLUEDK) * w) * (1 - l) + srgb(BLUELT) * l)
    L = k0 + len(A1); F = [[i * L + j, i * L + (j + 1) % L, (i + 1) * L + (j + 1) % L, (i + 1) * L + j] for i in range(m - 1) for j in range(L) if j not in (k0 - 1, L - 1)] + [list(range(L))[::-1], [(m - 1) * L + j for j in range(L)]]
    b.add(name, outward((np.array(W), F)), None, "under", tint=np.array(K), fuse=False, surface="scales")


def crystal(b, V, n, bone, c, r):
    """A ball of dark glass with the light held in the middle of it."""
    W, F = ball(c, np.array((r, r, r)) * V.q, V.E, Z, sub=4); W = np.array(W, float); d = (W - c) / (r * V.q); g = d @ unit(*(V.N * 0.9 + Z * 0.35 - V.E * 0.2)); a, k = np.clip((g - 0.1) / 0.55, 0, 1)[:, None], np.clip((g - 0.62) / 0.34, 0, 1)[:, None]; b.add(n, (W, F), None, bone, tint=(srgb(INDIGODK) * (1 - a) + srgb(INDIGO) * a) * (1 - k) + srgb(PEARL) * k, fuse=False, surface="shell")


def add_head(b, V):
    V.flesh("nape", "head", [(281, 178, 32, 18), (274, 162, 34, 27)], BLUE); V.lump("skull", "head", 264, 154, 36, (37, 37, 37), BLUE, 0, sub=5, fuse=True); V.flesh("snout", "head", [(260, 176, 44, 30), (253, 194, 58, 23), (248, 204, 68, 18.5), (246, 207, 72, 15)], BLUE, seg=22)
    b.paint(lambda P: 0.6 * np.exp(-(((np.stack(V.pic(P), 1) - (258, 138)) / (20, 14)) ** 2).sum(1)) * (P @ V.N > 30 * q), BLUELT, on=["skull"]); b.paint(lambda P: 0.55 * smoothstep(30 * q, -4 * q, P @ V.N), BLUEDK, on=["skull", "nape"]); b.paint(lambda P: 0.55 * smoothstep(204, 222, V.pic(P)[1]), BLUEDK, on=["snout"])
    V.roll("horn", "head", [(250, 158, 66, 8.5), (240, 159, 82, 6.2), (227, 160, 98, 0.8)], WHITE, seg=16, surface="shell")
    for t, bone, S in (("R", "earR", ([(300, 152, 28, 17), (308, 124, 24, 17), (320, 92, 18, 11), (328, 62, 12, 0.8)], [(306, 150, 24, 13), (320, 120, 19, 12), (330, 100, 14, 7), (334, 84, 10, 0.8)], [(310, 152, 21, 11), (324, 130, 16, 10), (333, 116, 12, 6), (337, 103, 9, 0.8)], [(310, 156, 18, 10), (323, 144, 13, 8), (331, 134, 10, 5), (335, 124, 8, 0.8)])), ("L", "earL", ([(236, 146, 10, 13), (228, 122, 4, 13), (216, 102, -2, 9), (204, 82, -8, 0.8)], [(234, 146, 6, 10), (224, 126, 0, 9), (216, 114, -4, 6), (209, 101, -8, 0.8)], [(233, 148, 3, 9), (224, 136, -3, 7), (218, 126, -7, 4.5), (213, 116, -9, 0.8)]))):
        for i, L in enumerate(S):
            V.leaf(f"wing{t}{i}", bone, L, WHITE if i % 2 == 0 else "#E7EBF2", 0.42, seg=14, surface="skin")
    V.lump("rootR", "earR", 304, 154, 30, (17, 18, 13), WHITE, 0, sub=3); V.lump("rootL", "earL", 234, 144, 10, (11, 12, 9), WHITE, 0, sub=3)
    V.marks("curl", "earR", V.tree("rootR"), [(line((299, 150), (304, 143), (312, 146), (315, 154), w=1.5), "#93A2A8"), (line((299, 150), (304, 158), (311, 163), w=1.5), "#93A2A8")], d=100, lift=0.9, fine=4)


def dragonair(src, out):
    k = Kit(src, coat="scales"); b = lx.Beast(k); V = Easel(b, q, 258, G); add_head(b, V); face = b.skin(0.0070, 4); at = lambda x, d, z: V.at(x, G - z + 0.17 * d, d); river(b, V, "river", PATH, at)
    crystal(b, V, "throat", "seg10", at(240, 43, 262), 13); crystal(b, V, "bead0", "body", at(68, -23, 172), 14.5); crystal(b, V, "bead1", "body", at(75, -22, 193), 10.5)
    V.marks("mouth", "head", face, [(line((236, 206), (246, 212), (260, 210), (274, 200), w=1.3), "#12568E")], d=130, lift=0.9, fine=4); b.build(voxel=0.0100, smooth=2, band=0.004, wband=0.07)
    hy.gaze(b, face, eyes_at(V, face, ((275, 172, 0.42), (237, 171, -0.80))), (9.6 * q, 18 * q), [(-0.9, -0.7), (-1.0, 0.1), (-0.6, 0.8), (0.0, 1.0), (0.6, 0.72), (1.0, -0.1), (0.8, -0.68), (0.0, -1.0), (-0.5, -1.0)], [(None, INK, None), (so.oval(0.62, 0.40, (0.05, -0.42)), WINE, None), (so.oval(0.42, 0.32, (-0.12, 0.36)), "#FFFFFF", None)], INK, brow=(0.3, 0.3), rim=1.08, line=0.2, fine=0.0066, base=0.0018)
    k.export(out)


if __name__ == "__main__":
    dragonair(*args())
