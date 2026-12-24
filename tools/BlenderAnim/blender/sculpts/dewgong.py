# Dewgong sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dewgong.py -- <the export's Dewgong.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a white seal at the
# bottom of a dive, the whole of it one curve from the nose under the belly and up over its own back to the fluke. A round head
# with a short soft muzzle and a small horn, wide dark eyes; a full breast that thins and thins into the tail; flippers like
# wet silk, ruffled at the edge, one spread toward you, one behind.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

sk = sibling("skeledirge"); tk = sk.tk; Low = sk.Low; hy, lx, so, Z, oval, line = tk.hy, tk.lx, tk.so, tk.Z, tk.oval, tk.line
eyes_at = sibling("scorbunny").eyes_at
SNOW, SHADE, DEEP, INK, BROWN = "#F1F1F7", "#C7C6DA", "#A9A8C4", "#15121A", "#4A3036"
q = 0.00168


def add_body(b, V):
    V.flesh("trunk", "body", [(150, 262, 0, 56), (166, 292, 0, 72), (202, 324, 0, 90), (252, 341, 0, 97), (304, 346, 0, 91), (352, 344, 0, 78), (396, 326, 0, 63), (424, 298, 0, 50)], SNOW, seg=34, per=8); V.flesh("nape", "body", [(178, 220, -4, 50), (214, 262, -2, 48), (262, 288, 0, 44)], SNOW, seg=24)
    V.flesh("stem", "tail", [(410, 312, 0, 54), (434, 282, 0, 41), (447, 248, 0, 28), (448, 214, 0, 19.5), (438, 184, 0, 14), (420, 160, 0, 11), (398, 142, 0, 7)], SNOW, seg=24, per=8)
    Y = lambda P: V.pic(P)[1]; X = lambda P: V.pic(P)[0]; b.paint(lambda P: 0.75 * smoothstep(8, -70, V.deep(P)), SHADE, on=["trunk", "nape", "stem"]); b.paint(lambda P: 0.8 * smoothstep(356, 440, Y(P)), SHADE, on=["trunk"]); b.paint(lambda P: 0.6 * smoothstep(272, 244, Y(P)) * (X(P) < 190), SHADE, on=["trunk"])


def silk(V, n, bone, O_, d, root, k=5.0, amp=6.0, thick=4.0, dark=SHADE, a0=0.0):
    """A flipper from its outline: folds run out from its root, deeper toward the edge, shaded in the hollows."""
    R = np.array(root, float); P = np.array(O_, float); far = np.hypot(*(P - R).T).max()
    def fold(X, Y):
        v = np.stack([np.asarray(X, float) - R[0], np.asarray(Y, float) - R[1]], -1); r = np.hypot(v[..., 0], v[..., 1]) / far; return np.cos(k * np.arctan2(v[..., 1], v[..., 0]) + a0) * smoothstep(0.1, 0.9, r), r
    base = d if callable(d) else (lambda X, Y: d); V.sail(n, bone, O_, lambda X, Y: (lambda f, r: srgb(SNOW) + (srgb(dark) - srgb(SNOW)) * np.clip(0.26 - 0.45 * f, 0, 0.7)[:, None])(*fold(X, Y)), lambda X, Y: base(np.asarray(X, float), np.asarray(Y, float)) + amp * fold(X, Y)[0], thick, fine=10, smooth=3, surface="skin")


def add_fins(b, V):
    silk(V, "fluke", "tail", [(440, 176), (424, 156), (396, 128), (364, 96), (334, 60), (314, 40), (298, 35), (297, 50), (297, 63), (283, 74), (276, 92), (277, 108), (281, 124), (278, 142), (270, 156), (268, 174), (276, 190), (290, 202), (295, 214), (299, 228), (314, 224), (330, 204), (346, 186), (370, 174), (402, 169), (428, 176), (440, 190)], 0, (440, 178), 15, 7.0, 5.0)
    silk(V, "flipR", "legR", [(206, 292), (214, 316), (224, 346), (234, 378), (250, 410), (270, 440), (294, 462), (318, 472), (334, 473), (342, 450), (352, 432), (374, 424), (388, 412), (393, 394), (396, 380), (411, 372), (409, 360), (396, 357), (372, 360), (344, 361), (316, 350), (292, 326), (272, 300), (240, 284)], lambda X, Y: 103 + 0.08 * (Y - 300) - 0.05 * (X - 250) - 14 * smoothstep(334, 288, Y), (226, 282), 11, 5.0, 5.5, a0=2.0)
    silk(V, "flipL", "legL", [(128, 356), (104, 362), (78, 356), (54, 340), (47, 322), (50, 304), (48, 292), (40, 280), (38, 264), (46, 252), (43, 241), (50, 237), (72, 254), (96, 278), (130, 300)], -34, (136, 326), 9, 6.0, 5.0, a0=1.0)


def add_head(b, V):
    V.lump("skull", "head", 160, 181, 6, (65, 72, 65), SNOW, 0, sub=5, fuse=True); V.lump("muzzle", "head", 101, 195, 30, (42, 25, 38), SNOW, 14, sub=4, fuse=True); V.lump("lip", "head", 132, 212, 42, (44, 24, 34), SNOW, 24, sub=4, fuse=True); V.flesh("horn", "head", [(172, 122, -2, 15), (177, 102, -2, 9), (180, 82, -2, 2)], SNOW)
    b.paint(lambda P: 0.7 * smoothstep(212, 254, V.pic(P)[1]), SHADE, on=["skull", "lip"]); b.paint(lambda P: 0.65 * smoothstep(0, -56, V.deep(P)), SHADE, on=["skull", "muzzle"]); b.paint(lambda P: 0.5 * smoothstep(204, 222, V.pic(P)[1]) * (V.pic(P)[0] < 110), SHADE, on=["muzzle"])
    for i, L in enumerate(([(72, 208, 40, 5), (71, 214, 42, 4.2), (70, 225, 42, 0.7)], [(118, 230, 66, 5.5), (117, 237, 68, 4.6), (116, 250, 68, 0.7)])):
        V.leaf(f"fang{i}", "head", L, "#FFFFFF", 0.8, seg=10)


def dewgong(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); V = Low(b, q, 256, 514, slope=-0.42); add_head(b, V); face = b.skin(0.0088, 5); add_body(b, V)
    M = lambda n, L, l=0.9, f=5.0: V.marks(n, "head", face, L, d=140, lift=l, fine=f); M("nose", [(oval(99, 183, 11, 4.4, 24), INK)], 1.4); M("mouth", [(line((66, 206), (84, 211), (104, 224), (126, 236), (148, 240), (166, 234), w=1.6), "#8E8CA8")], 1.8)
    add_fins(b, V); b.build(voxel=0.0098, smooth=6, band=0.006, wband=0.07)
    hy.gaze(b, face, eyes_at(V, face, ((154, 187, 0.12), (108, 147, -0.88))), (17.5 * q, 20 * q), [(-1.0, -0.42), (-0.78, 0.35), (-0.3, 0.92), (0.3, 1.0), (0.85, 0.62), (0.98, -0.05), (0.62, -0.92), (0.0, -0.85), (-0.6, -0.62)], [(None, INK, None), (so.oval(0.62, 0.40, (0.0, -0.5)), BROWN, None), (so.oval(0.33, 0.33, (0.08, 0.46)), "#FFFFFF", None)], INK, brow=(0.35, 0.3), rim=1.05, line=0.16, fine=0.0090, base=0.0020)
    k.export(out)


if __name__ == "__main__":
    dewgong(*args())
