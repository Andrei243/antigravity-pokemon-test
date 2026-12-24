# Nidoran, the female, sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/nidoranf.py -- <the export's Nidoran.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): something small and blue
# with a great deal to say. All head, thrown back and shouting, two front teeth over a red throat; ears like open shells blown
# back, light in the middle and dark round it; long whiskers. The body behind is one round egg from the neck to the tail, on
# short legs, spotted in indigo, with two thorns down its back.
#
# WRITTEN TO BE GROWN FROM: ear (a leaf of an ear and what is painted in it), claws, thorn and spots serve nidorina.py and nidoranm.py.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

sk = sibling("skeledirge"); tk = sk.tk; Low = sk.Low; hy, lx, so, Z, oval, line = tk.hy, tk.lx, tk.so, tk.Z, tk.oval, tk.line
sb = sibling("scorbunny"); sharp, eyes_at = sb.sharp, sb.eyes_at
across = sibling("tinglu").across
BLUE, BLUEDK, BLUELT, INDIGO, SKY, WHITE, SHADE, THROAT, TONGUE, RED, INK = "#B9C6EA", "#8896C8", "#DCE5FB", "#565CB4", "#5FB4F2", "#F7F7F8", "#D2D4DA", "#74222A", "#E8736E", "#CC1034", "#1C1C30"
q = 0.00142


def ear(V, n, bone, O_, skin, areas, d, thick=6.5, back=False, fine=15):
    """An ear from its outline; areas (outline, colour) lie in it one on another, on its face, or with back on the side away."""
    base = d if callable(d) else (lambda X, Y: np.full(np.shape(X), float(d))); V.sail(n, bone, O_, skin, base, thick, fine=fine, smooth=3, surface="fur"); s = -1 if back else 1
    for i, (P, c) in enumerate(areas):
        V.sail(f"{n}in{i}", bone, P, c, lambda X, Y, i=i: base(np.asarray(X, float), np.asarray(Y, float)) + s * (thick - 1.4 + 1.3 * i), 2.6, fine=fine, smooth=3, surface="skin")


def claws(V, n, bone, L, colour=WHITE, w=6.0):
    """Claws, each from where it leaves the foot to its point: (x, y, d) twice."""
    for i, (a, e) in enumerate(L):
        a, e = np.array(a, float), np.array(e, float); e = a + (e - a) * 0.86; m = a * 0.5 + e * 0.5 - (0, 2, -2); V.leaf(f"{n}{i}", bone, [(*a, w * 1.15), (*m, w * 1.05), (*e, 1.2)], colour, 0.9, seg=12)


def thorn(V, n, bone, L, colour):
    V.flesh(n, bone, L, colour, seg=18)


def spots(b, V, n, bone, tree, L, colour, d=150, out=None, lift=0.9, fine=6):
    """Spots: (x, y, half long, half wide, degrees) or an outline."""
    for i, s in enumerate(L):
        V.marks(f"{n}{i}", bone, tree, [(oval(*s) if np.isscalar(s[0]) else s, colour)], d=d, lift=lift, fine=fine, out=out)


def add_body(b, V):
    V.lump("rump", "body", 308, 374, 0, (76, 87, 78), BLUE, 0, sub=5, fuse=True); V.lump("breast", "body", 226, 356, 4, (84, 78, 68), BLUE, 12, sub=5, fuse=True); V.flesh("back", "body", [(230, 312, 0, 56), (276, 326, 0, 56), (320, 346, 0, 52)], BLUE, seg=26)
    V.flesh("legR", "legR", [(256, 352, 34, 46), (258, 398, 46, 36), (256, 444, 50, 29), (254, 478, 52, 27)], BLUE, seg=22); V.flesh("legL", "legL", [(170, 356, -18, 42), (163, 402, -26, 32), (160, 446, -28, 27), (158, 474, -28, 26)], BLUE, seg=22); V.lump("footR", "hindR", 332, 474, 44, (42, 18, 34), BLUE, 0, sub=4, fuse=True); V.lump("footL", "hindL", 258, 476, -46, (36, 17, 32), BLUE, 0, sub=3, fuse=True); V.flesh("hockR", "hindR", [(326, 424, 32, 48), (334, 456, 40, 38)], BLUE); V.flesh("hockL", "hindL", [(276, 420, -40, 40), (266, 456, -46, 30)], BLUE)
    thorn(V, "thorn0", "body", [(358, 330, -2, 27), (378, 316, -6, 17), (401, 298, -10, 3)], BLUE); thorn(V, "thorn1", "tail", [(368, 368, -2, 22), (386, 363, -5, 12), (403, 358, -8, 3)], BLUE)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; sun = lambda c, r, k: (lambda P: k * np.exp(-(((np.stack(V.pic(P), 1) - c) / r) ** 2).sum(1)) * (D(P) > 0))
    b.paint(lambda P: 0.55 * smoothstep(4, -64, D(P)), BLUEDK, on=["rump", "breast", "back", "leg", "foot", "hock"]); b.paint(lambda P: 0.6 * smoothstep(412, 458, Y(P)), BLUEDK, on=["rump", "breast", "hock"]); b.paint(sun((322, 372), (30, 44), 0.7), BLUELT, on=["rump"]); b.paint(sun((250, 392), (16, 44), 0.6), BLUELT, on=["legR"]); b.paint(lambda P: 0.5 * smoothstep(346, 322, Y(P)) * (X(P) < 270), BLUEDK, on=["breast", "back"])
    claws(V, "clR", "legR", (((240, 486, 74), (236, 499, 84)), ((256, 486, 78), (256, 504, 90)), ((271, 484, 72), (275, 498, 80)))); claws(V, "clL", "legL", (((144, 482, -8), (135, 494, 0)), ((158, 484, -4), (154, 499, 6)), ((172, 482, -8), (174, 494, 0)))); claws(V, "clH", "hindR", (((308, 480, 70), (304, 494, 80)), ((326, 484, 76), (326, 498, 86)), ((345, 482, 74), (350, 494, 82))))


def add_head(b, V):
    V.lump("skull", "head", 200, 232, 8, (78, 74, 70), BLUE, 0, sub=5, fuse=True); V.flesh("muzzle", "head", [(176, 200, 14, 46), (142, 189, 20, 33), (122, 188, 22, 24)], BLUE, seg=24); V.lump("jaw", "head", 162, 262, 14, (62, 62, 56), BLUE, 0, sub=4, fuse=True); V.flesh("horn", "head", [(204, 176, 6, 20), (204, 152, 5, 13), (203, 134, 4, 5.5)], BLUE)
    D = V.deep; Y = lambda P: V.pic(P)[1]; b.paint(lambda P: 0.5 * smoothstep(0, -60, D(P)), BLUEDK, on=["skull", "muzzle", "jaw"]); b.paint(lambda P: 0.55 * smoothstep(276, 324, Y(P)), BLUEDK, on=["jaw", "skull"]); b.paint(lambda P: 0.65 * np.exp(-(((np.stack(V.pic(P), 1) - (170, 226)) / (30, 26)) ** 2).sum(1)) * (D(P) > 0), BLUELT, on=["skull", "muzzle", "jaw"])
    V.leaf("tooth", "head", [(116, 194, 40, 9), (114, 202, 46, 10.5), (112, 209, 48, 10.5), (111, 214, 48, 9.5)], WHITE, 0.7, seg=16, surface="shell")
    ear(V, "earR", "head", [(262, 204), (274, 188), (286, 173), (308, 159), (330, 152), (344, 148), (343, 153), (334, 159), (360, 158), (376, 167), (400, 185), (424, 201), (447, 211), (448, 217), (434, 221), (418, 223), (402, 247), (387, 276), (374, 288), (358, 293), (330, 290), (288, 291), (278, 268), (270, 234)], BLUE, [([(268, 214), (290, 197), (320, 183), (346, 182), (372, 193), (391, 209), (396, 226), (387, 251), (372, 275), (356, 281), (320, 279), (285, 277), (276, 246)], INDIGO), ([(268, 214), (290, 197), (318, 183), (340, 189), (356, 207), (363, 228), (357, 253), (342, 269), (320, 278), (285, 277), (276, 246)], SKY)], lambda X, Y: 40 - 0.10 * (X - 264))
    ear(V, "earL", "head", [(236, 202), (240, 174), (246, 160), (254, 152), (253, 159), (272, 157), (300, 171), (330, 188), (348, 200), (332, 214), (314, 236), (280, 242), (250, 230)], BLUE, [([(243, 206), (252, 176), (274, 168), (306, 184), (322, 200), (306, 224), (276, 232)], INDIGO), ([(243, 206), (252, 180), (272, 178), (290, 196), (284, 216), (268, 228)], SKY)], lambda X, Y: -52 - 0.10 * (X - 236), back=True)
    for i, L in enumerate(([(104, 238, -6, 4), (84, 258, -16, 3.6), (62, 281, -26, 0.8)], [(112, 268, -10, 4), (100, 284, -18, 3.4), (85, 301, -26, 0.8)])):
        V.roll(f"whiskL{i}", "head", L, BLUELT, seg=10, surface="skin")


def nidoranf(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = Low(b, q, 258, 503, slope=-0.36); add_head(b, V); face = b.skin(0.0066, 4); add_body(b, V); tree = b.skin(0.0076, 4)
    M = lambda n, L, l=0.9, f=5.0: V.marks(n, "head", face, L, d=150, lift=l, fine=f)
    M("maw", [([(119, 214), (134, 220), (142, 230), (147, 256), (147, 278), (136, 284), (124, 283), (117, 252), (109, 222)], THROAT)], 1.6, 7); M("tongue", [([(126, 282), (127, 271), (136, 262), (146, 259), (146, 278), (136, 283)], TONGUE)], 2.8); M("nostril", [(line((122, 172), (125, 169), (129, 168), w=1.6), INK)])
    M("whisk", [([(196, 222), (199, 221), (222, 235), (250, 253), (283, 280), (245, 256), (216, 239)], "#EAF0FE"), ([(183, 239), (187, 238), (204, 256), (220, 274), (234, 298), (212, 272), (196, 256)], "#EAF0FE")], 2.4)
    spots(b, V, "spot", "under", tree, [(322, 304, 21, 9.5, 42), (288, 350, 16, 9.5, 58), (279, 390, 10.5, 6.5, 78), (368, 402, 20, 7.5, -72), (322, 444, 7.5, 5, 0)], INDIGO); spots(b, V, "spotb", "under", tree, [(330, 330, 18, 10, 30), (292, 366, 15, 9, 60), (346, 390, 17, 10, -60), (300, 420, 9, 6, 0), (250, 352, 11, 7, 40)], INDIGO, 0, -V.N)
    b.build(voxel=0.0076, smooth=5, band=0.005, wband=0.045)
    hy.gaze(b, face, eyes_at(V, face, ((208, 200, 0.10),)) + [across(V, face, 200, 200, tip=0.8, turn=-0.5)], (27 * q, 17 * q), [(-1.05, 0.80), (-0.2, 0.92), (0.6, 0.85), (0.98, 0.62), (0.94, -0.2), (0.76, -1.08), (0.36, -0.72), (-0.3, -0.05)], [(None, "#F4F4F6", None), (so.oval(0.34, 0.95, (-0.02, 0.42)), RED, None), (so.oval(0.16, 0.36, (-0.30, 0.55)), "#FFFFFF", None)], INK, brow=(0.12, 0.45), rim=1.08, line=0.35, fine=0.0105, base=0.0016)
    k.export(out)


if __name__ == "__main__":
    nidoranf(*args())
