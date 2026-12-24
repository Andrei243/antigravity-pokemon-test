# Persian-Alola sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/persianalola.py -- <the export's Persian-Alola.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a cat with a face like a cushion,
# and quite aware that it is loved. The head is a great blue-grey round with a jewel in it; under heavy lilac lids it looks
# down its nose at everyone; a small smug mouth, three whiskers to a side, ears hemmed in slate; and it comes on slowly,
# shoulders low and hips high, one soft paw before the other, the tail rolled up at its end like a fern.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
FUR, FURDK, FURLT, SLATE, SLATELT, INNER, LID, GEM, GEMLT, WHITE, INK = "#B8C2DE", "#828CB2", "#DAE2F4", "#3C5060", "#5C7484", "#D4DCE2", "#9C9CD0", "#1C94D4", "#74DCF8", "#FCFCFC", "#121418"
q = 0.00168


def persianalola(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = Low(b, q, 240, 500, slope=-0.42)
    V.lump("skull", "head", 163, 278, 20, (91, 79, 72), FUR, 0, sub=5, fuse=True); V.lump("chopL", "head", 133, 309, 76, (20, 18, 20), FUR, 0, sub=4, fuse=True); V.lump("chopR", "head", 172, 314, 76, (21, 19, 20), FUR, 0, sub=4, fuse=True); face = b.skin(0.0075, 4)
    V.flesh("trunk", "body", [(196, 262, -20, 58), (226, 220, -8, 62), (264, 190, 0, 66), (302, 192, 0, 60)], FUR, seg=28)
    V.flesh("legL", "legL", [(172, 306, 0, 36), (160, 356, 16, 27), (162, 404, 26, 23), (168, 440, 34, 23), (172, 466, 42, 28)], FUR, seg=20); V.flesh("legR", "legR", [(240, 268, 6, 42), (246, 320, 8, 31), (240, 380, 8, 23), (234, 420, 8, 23), (222, 450, 16, 24)], FUR, seg=20)
    V.flesh("hindR", "hindR", [(312, 208, 14, 50), (326, 262, 20, 38), (340, 310, 22, 25), (342, 350, 22, 21), (338, 380, 28, 25), (334, 396, 36, 25)], FUR, seg=22); V.flesh("hindL", "hindL", [(276, 250, -30, 40), (268, 320, -32, 24), (266, 366, -32, 13), (260, 392, -26, 11)], FUR, seg=18)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; on = ["skull", "chop", "trunk", "leg", "hind"]; b.paint(lambda P: 0.5 * smoothstep(0, -56, D(P)), FURDK, on=on); b.paint(lambda P: 0.55 * smoothstep(312, 352, Y(P)), FURDK, on=["skull"]); b.paint(lambda P: 0.55 * np.exp(-(((X(P) - 246) / 40) ** 2 + ((Y(P) - 330) / 60) ** 2)), FURDK, on=["trunk", "legR"]); b.paint(lambda P: 0.7 * np.exp(-(((X(P) - 150) / 40) ** 2 + ((Y(P) - 232) / 16) ** 2)) * (D(P) > 0), FURLT, on=["skull"]); b.paint(lambda P: 0.6 * np.exp(-(((X(P) - 270) / 34) ** 2 + ((Y(P) - 150) / 16) ** 2)) * (D(P) > -20), FURLT, on=["trunk"]); b.paint(lambda P: 0.5 * np.exp(-(((Y(P) - 440) / 16) ** 2)) * (D(P) > 0), FURLT, on=["legL"])
    V.roll("tail", "tail", [(300, 152, -6, 15), (326, 134, -12, 11), (360, 128, -18, 10), (396, 137, -24, 10), (428, 160, -30, 11), (450, 194, -34, 12), (466, 226, -36, 13), (460, 250, -34, 13), (444, 252, -32, 13), (436, 236, -30, 12), (445, 224, -28, 9), (456, 231, -26, 6)], FUR, seg=16, surface="fur")
    for t, s, O_, I in (("R", 1, [(190, 240), (212, 207), (238, 186), (262, 181), (281, 190), (287, 210), (277, 232), (250, 247), (222, 246)], [(222, 218), (246, 202), (268, 200), (279, 211), (270, 230), (249, 243), (228, 240)]), ("L", -1, [(137, 234), (126, 202), (108, 172), (90, 156), (74, 164), (69, 184), (78, 206), (96, 223), (116, 232)], [(76, 174), (90, 173), (104, 184), (118, 208), (112, 222), (96, 220), (82, 204), (75, 188)])):
        V.sail("ear" + t, "head", O_, SLATE, lambda X_, Y_, s=s: (92 if s > 0 else 24) - 0.10 * np.abs(np.asarray(X_, float) - 163), 7, fine=11, smooth=3, surface="fur"); V.sail("earin" + t, "head", I, INNER, lambda X_, Y_, s=s: (99.5 if s > 0 else 31.5) - 0.10 * np.abs(np.asarray(X_, float) - 163), 1.6, fine=10, smooth=3, surface="fur"); V.sail("earb" + t, "head", [(x * 0.94 + (230 if s > 0 else 104) * 0.06, y * 0.94 + 210 * 0.06) for x, y in O_], FUR, lambda X_, Y_, s=s: (84 if s > 0 else 16) - 0.10 * np.abs(np.asarray(X_, float) - 163), 3, fine=11, smooth=3, surface="fur")
    V.lump("gem", "head", 159, 255, 90, (13.5, 13, 8), GEM, 0, sub=4, surface="shell"); V.lump("gemlt", "head", 155, 250, 95, (7, 4.6, 4), GEMLT, 0, sub=3, surface="shell"); V.lump("nose", "head", 153, 302, 97, (13.5, 6, 6), SLATE, 0, sub=3, surface="shell")
    M = lambda n, L, l=0.9: V.marks(n, "head", face, L, d=170, lift=l, fine=5); M("mouth", [(line((152, 306), (151, 318), (144, 327), (132, 328), w=1.3), INK), (line((151, 318), (158, 328), (172, 333), w=1.3), INK), (line((118, 300), (116, 312), (122, 322), w=1.2), INK), (line((187, 309), (190, 320), (183, 329), w=1.2), INK)])
    F = lambda n, bone, L, c, f=0.9, s=8, **kw: V.leaf(n, bone, L, c, f, seg=s, **{"surface": "shell", **kw}); F("fang0", "head", [(130, 325, 92, 4), (129, 329, 92, 3), (129, 334, 91, 0.8)], WHITE); F("fang1", "head", [(172, 330, 92, 4), (172, 334, 92, 3), (171, 339, 91, 0.8)], WHITE)
    for i, L in enumerate(([(90, 276, 56, 3), (66, 262, 62, 4), (46, 236, 60, 0.8)], [(90, 293, 58, 3), (62, 284, 66, 4), (37, 260, 64, 0.8)], [(92, 311, 56, 3), (62, 305, 64, 4), (39, 287, 62, 0.8)], [(218, 289, 60, 3), (256, 285, 68, 4), (289, 256, 66, 0.8)], [(220, 304, 58, 3), (254, 308, 66, 4), (288, 294, 64, 0.8)], [(218, 318, 54, 3), (250, 329, 62, 4), (286, 320, 60, 0.8)])):
        F(f"whisker{i}", "head", L, FURLT, 0.8, 7, surface="fur")
    for bone, C in (("legL", ((150, 474, 60), (174, 477, 66), (196, 472, 58))), ("hindR", ((315, 396, 50), (334, 400, 56), (354, 396, 50))), ("legR", ((208, 458, 34), (224, 462, 38), (240, 458, 32)))):
        for i, (x, y, d) in enumerate(C):
            V.lump(f"toe{bone}{i}", bone, x, y, d, (12.5, 17, 14), FUR, 0, sub=3, surface="fur")
            if bone != "legR":
                V.lump(f"nail{bone}{i}", bone, x, y + 15, d + 8, (5, 3.4, 4), WHITE, 0, sub=2, surface="shell")
    b.build(voxel=0.0102, smooth=5, band=0.0045, wband=0.04)
    lid = [(-1.2, -0.28), (1.2, 0.42), (1.2, 1.3), (-1.2, 1.3)]; bar = [(-1.2, -0.36), (1.2, 0.34), (1.2, 0.50), (-1.2, -0.20)]
    hy.gaze(b, face, eyes_at(V, face, ((187, 284, 0.18), (126, 275, -0.28))), (19.5 * q, 19 * q), so.oval(1.0, 1.0), [(None, WHITE, None), (so.oval(0.09, 0.30, (-0.32, -0.24)), INK, None), (lid, LID, None), (bar, INK, None)], INK, brow=(0.05, 0.4), rim=1.07, line=0.28, fine=0.0088, base=0.0018)
    k.export(out)


if __name__ == "__main__":
    persianalola(*args())
