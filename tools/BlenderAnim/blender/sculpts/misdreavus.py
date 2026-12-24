# Misdreavus sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/misdreavus.py -- <the export's Misdreavus.glb> <out.glb>
# From its 3D picture, laid out in its pixels, read in a mirror, on the plane the game's front camera sees (skeledirge.py's Low): a head
# in a gale. A round face with heavy-lidded eyes and a small wicked smile, and off it the hair streams in great soft lobes that
# end in pink wisps; a ragged little gown of points hangs under it, and round the neck are beads, each a ball by itself, one far bigger.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at
TEAL, TEALDK, TEALLT, PINK, PINKDK, BEAD, BEADLT, WHITE, YELLOW, RED, INK = "#3F8DA9", "#235A72", "#6FBFDA", "#F093B0", "#C8688A", "#E0405A", "#F58A98", "#FFFFFF", "#F8D82A", "#F03C58", "#121018"
q = 0.00164


def add_hair(b, V):
    F = lambda n, L, s=26: V.flesh(n, "body", L, TEAL, seg=s); B = lambda n, x, y, d, r: V.lump(n, "body", x, y, d, r, TEAL, 0, sub=4, fuse=True)
    F("top", [(345, 150, 24, 46), (300, 132, 10, 52), (252, 120, -10, 38), (214, 112, -24, 25), (200, 108, -28, 20)]); F("side", [(260, 185, -26, 62), (205, 190, -42, 52), (160, 204, -50, 40), (124, 206, -52, 38), (106, 216, -52, 32)]); F("under", [(215, 245, -60, 44), (165, 258, -72, 32), (136, 276, -78, 18)])
    B("crown", 372, 168, 0, (56, 46, 54)); B("roll", 424, 204, -16, (51, 57, 46)); B("curl", 420, 278, -28, (33, 36, 32)); B("back", 300, 210, -66, (92, 88, 56)); F("low", [(385, 310, -36, 44), (404, 344, -44, 32), (382, 370, -48, 22)])
    for i, L in enumerate(([(214, 104, -28, 21), (192, 98, -32, 19), (184, 80, -34, 12), (189, 57, -34, 1)], [(204, 100, -26, 17), (186, 84, -28, 10), (180, 63, -30, 1)], [(206, 96, -36, 16), (200, 82, -40, 9), (201, 66, -42, 1)], [(196, 104, -20, 12), (214, 92, -10, 9), (238, 87, 4, 1)], [(196, 110, -26, 14), (188, 122, -28, 8), (191, 136, -30, 1)],
                       [(116, 232, -54, 30), (94, 256, -58, 27), (62, 266, -60, 20), (43, 251, -60, 10), (40, 230, -60, 1)], [(96, 238, -48, 20), (86, 222, -48, 10), (82, 202, -48, 1)], [(134, 290, -78, 15), (124, 310, -82, 13), (95, 310, -84, 1)], [(136, 296, -84, 14), (128, 322, -88, 11), (98, 318, -92, 1)], [(140, 300, -80, 13), (134, 324, -82, 9), (116, 328, -82, 1)],
                       [(366, 380, -48, 22), (358, 402, -46, 19), (378, 416, -44, 10), (400, 412, -44, 1)], [(352, 384, -48, 13), (344, 398, -48, 9), (332, 398, -46, 1)])):
        V.leaf(f"wisp{i}", "body", L, PINK if i % 3 != 1 else "#E07C9C", 0.75, seg=14)


def add_gown(b, V):
    V.flesh("waist", "body", [(262, 322, -10, 62), (242, 356, -4, 66), (236, 386, 0, 62)], TEAL, seg=28)
    for i, L in enumerate(([(215, 380, -4, 48), (170, 391, -10, 25), (136, 392, -14, 9)], [(226, 388, 18, 48), (213, 428, 28, 25), (207, 452, 32, 9)], [(258, 388, 18, 48), (288, 426, 26, 25), (299, 450, 30, 9)], [(268, 368, 0, 46), (318, 376, -4, 24), (344, 382, -6, 9)], [(190, 340, -14, 40), (156, 312, -26, 24), (143, 296, -32, 12)], [(214, 392, -30, 46), (184, 420, -62, 24), (172, 436, -78, 9)], [(258, 392, -30, 46), (262, 426, -66, 24), (264, 444, -84, 9)], [(276, 376, -26, 42), (318, 396, -58, 22), (338, 406, -74, 8)])):
        V.flesh(f"point{i}", "body", L, TEAL, seg=20)


def misdreavus(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); V = Low(b, q, 272, 503, flip=True, slope=0.10); V.lump("face", "body", 314, 234, 12, (119, 109, 100), TEAL, 8, sub=5, fuse=True); face = b.skin(0.0086, 4); add_hair(b, V); add_gown(b, V)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; hair = ["top", "side", "under", "crown", "roll", "curl", "back", "low"]; sun = lambda c, r, k_: (lambda P: k_ * np.exp(-(((np.stack(V.pic(P), 1) - c) / r) ** 2).sum(1)) * (D(P) > 0))
    b.paint(lambda P: 0.5 * smoothstep(10, -90, D(P)), TEALDK, on=hair + ["face", "waist", "point"]); b.paint(lambda P: 0.55 * smoothstep(270, 346, Y(P)), TEALDK, on=["face"]); b.paint(lambda P: 0.7 * smoothstep(350, 320, Y(P)), TEALDK, on=["waist"]); b.paint(sun((352, 172), (42, 36), 0.85), TEALLT, on=["face", "crown", "top"]); b.paint(sun((246, 372), (40, 26), 0.6), TEALLT, on=["waist", "point"]); b.paint(sun((430, 190), (24, 26), 0.6), TEALLT, on=["roll"]); b.paint(lambda P: 0.5 * smoothstep(220, 262, Y(P)), TEALDK, on=["side", "under", "low"])
    for i, (x, y, d, r) in enumerate(((206, 286, 22, 10), (222, 302, 46, 12.5), (241, 320, 66, 17.5), (283, 354, 84, 27.5), (322, 368, 72, 17.5), (342, 360, 50, 12.5), (352, 344, 26, 10))):
        V.lump(f"bead{i}", "body", x, y, d, (r, r, r), BEAD, 0, sub=4 if r > 20 else 3); V.lump(f"shine{i}", "body", x - r * 0.34, y - r * 0.40, d + r * 0.80, (r * 0.24, r * 0.20, r * 0.10), BEADLT, 0, sub=2)
    V.marks("smile", "body", face, [(line((339, 226), (345, 243), (358, 254), (373, 258), (386, 253), w=3.0), INK)], d=170, lift=0.9, fine=6)
    b.build(voxel=0.0092, smooth=5, band=0.005, wband=0.05)
    hy.gaze(b, face, eyes_at(V, face, ((305, 195, 0.45), (409, 252, -0.92))), (43 * q, 28.5 * q), [(0.97, 0.98), (0.0, 0.88), (-0.5, 0.52), (-1.0, -0.08), (-0.62, -0.66), (-0.08, -1.0), (0.5, -0.68), (0.92, 0.1)], [(None, YELLOW, None), (so.oval(0.60, 1.1, (-0.44, -0.08)), RED, None), (so.oval(0.24, 0.46, (-0.34, 0.20)), INK, None), (so.oval(0.12, 0.19, (-0.16, 0.16)), WHITE, None)], INK, brow=(0.05, 0.6), rim=1.12, line=0.24, fine=0.0125, base=0.0022, head="body")
    k.export(out)


if __name__ == "__main__":
    misdreavus(*args())
