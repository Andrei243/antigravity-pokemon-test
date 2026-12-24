# Pupitar sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pupitar.py -- <the export's Pupitar.glb> <out.glb>
# From its 3D picture, laid out in its pixels, read in a mirror, on the plane the game's front camera sees (skeledirge.py's Low): a shell
# with somebody in it. A heavy steel-blue cocoon, tilted, tapering to a blunt end below in overlapping bands; round the face stand
# thick spikes, as broad at the root as they are long, and a split crest on top; and in the face, cut like windows,
# two great black sockets with white eyes, and two black slots over them.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.sharp
STEEL, STEELDK, STEELLT, SEAM, WHITE, RED, INK = "#8DA4D6", "#5B6C9C", "#B6CBF2", "#4C5C8A", "#FAFAFC", "#E41C48", "#0E0E12"
q = 0.00124
SPIKES = [[(270, 145, 14, 62), (238, 98, 8, 34), (216, 62, 6, 13), (210, 46, 6, 5.5)], [(238, 188, 18, 58), (172, 166, 12, 31), (116, 144, 8, 12), (94, 138, 8, 5.5)], [(238, 268, 18, 54), (168, 291, 12, 31), (110, 309, 8, 11), (87, 313, 8, 5)], [(372, 172, 62, 32), (338, 108, 52, 20), (309, 68, 46, 9), (303, 58, 46, 5)], [(378, 172, 52, 34), (375, 104, 38, 21), (373, 54, 30, 10), (373, 40, 30, 7)], [(396, 150, 22, 26), (408, 112, 8, 11), (414, 92, 4, 5)], [(392, 140, -16, 26), (398, 112, -28, 10), (399, 100, -32, 4)],
          [(276, 160, -56, 52), (240, 112, -88, 24), (222, 88, -104, 5)], [(250, 220, -62, 54), (186, 214, -104, 25), (152, 210, -126, 5)], [(262, 290, -56, 48), (200, 322, -96, 22), (170, 338, -116, 5)], [(176, 394, 4, 24), (148, 398, 4, 14), (127, 405, 4, 5)], [(226, 420, -44, 24), (214, 440, -66, 12), (206, 450, -78, 4)]]


def pupitar(src, out):
    k = Kit(src, coat="shell"); b = lx.Beast(k); V = Low(b, q, 286, 530, flip=True, slope=0.10)
    V.flesh("shell", "body", [(326, 188, 0, 102), (314, 240, 0, 116), (300, 290, 0, 112), (262, 345, 0, 100), (228, 392, -2, 72), (206, 430, -4, 46), (197, 452, -5, 26)], STEEL, seg=40); V.lump("brow", "body", 330, 262, 16, (92, 96, 92), STEEL, 0, sub=5, fuse=True); face = b.skin(0.0078, 4)
    for i, L in enumerate(SPIKES):
        V.flesh(f"spike{i}", "body", L, STEEL, seg=20)
    V.flesh("spikec", "body", [(258, 322, 66, 38), (230, 358, 64, 20), (207, 393, 54, 4)], STEEL, seg=20)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; sun = lambda c, r, k_: (lambda P: k_ * np.exp(-(((np.stack(V.pic(P), 1) - c) / r) ** 2).sum(1)) * (D(P) > 0)); on = ["shell", "brow", "spike"]
    b.paint(lambda P: 0.45 * smoothstep(10, -100, D(P)), STEELDK, on=on); b.paint(lambda P: 0.5 * smoothstep(320, 440, Y(P)), STEELDK, on=["shell", "brow"]); b.paint(sun((330, 225), (40, 46), 0.7), STEELLT, on=["brow", "shell"]); b.paint(sun((250, 160), (34, 30), 0.5), STEELLT, on=["shell", "spike0", "spike1"])
    b.paint(lambda P: 0.45 * lx.poly_mask(X(P), Y(P), [(206, 390), (260, 370), (302, 349), (366, 298), (371, 326), (356, 375), (335, 411), (290, 413), (222, 390)], edge=2.0) * (D(P) > 10), STEELDK, on=["shell", "brow"])
    bands = [(line((160, 336), (174, 358), (202, 380), (240, 400), (290, 413), (330, 409), w=2.0), SEAM), (line((164, 420), (182, 441), (210, 456), (232, 459), (246, 456), w=2.0), SEAM)]; V.marks("bandf", "body", face, bands, d=190, lift=1.0, fine=6); V.marks("bandb", "body", face, bands, d=0, lift=1.0, fine=6, out=-V.N)
    M = lambda n, L, l=1.0, f=6.0: V.marks(n, "body", face, L, d=190, lift=l, fine=f); M("slot", [(sharp([(275, 196), (290, 184), (303, 178), (314, 182), (327, 202), (338, 232), (332, 237), (310, 228), (281, 207)]), INK), (sharp([(404, 250), (408, 230), (415, 216), (418, 232), (413, 250)]), INK)]); M("jaw", [(line((222, 384), (262, 369), (302, 349), (340, 321), (366, 298), w=1.8), SEAM), (line((366, 298), (371, 326), (360, 362), (346, 392), w=1.8), SEAM)])
    b.build(voxel=0.0088, smooth=4, band=0.0045, wband=0.05)
    hy.gaze(b, face, eyes_at(V, face, ((279, 266, 0.42), (398, 294, -0.98))), (50 * q, 49 * q), [(0.52, 0.98), (-0.45, 0.42), (-1.0, 0.0), (-0.76, -0.54), (-0.35, -0.92), (0.16, -1.04), (0.72, -0.76), (1.0, -0.2), (0.88, 0.42)], [(None, INK, None), (so.oval(0.58, 0.74, (0.02, 0.02)), WHITE, None), (so.oval(0.15, 0.24, (-0.12, 0.10)), RED, None), (so.oval(0.06, 0.09, (-0.14, 0.20)), "#FFFFFF", None)], "#5F72A6", brow=(0.05, 0.55), rim=1.10, line=0.20, fine=0.0120, base=0.0020, shut=INK, head="body")
    k.export(out)


if __name__ == "__main__":
    pupitar(*args())
