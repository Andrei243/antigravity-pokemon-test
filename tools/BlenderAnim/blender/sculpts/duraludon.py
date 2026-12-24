# Duraludon (No. 884) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/duraludon.py -- <the export's Duraludon.glb> <out.glb>
# From its two pictures: a tower of brushed steel that leans over whoever stands before it. One long wedge from the hips
# to the brow with a crack down its flank; a small chiselled head bent forward on top under a red beacon; stub arms that
# open into stars of blue steel, a blue keel under the belly, great smooth boulders of legs, a wedge of a tail. All hard
# plates (hulls) but for the head, which is fused for its eyes. In the picture's pixels (512) on latias.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g = L_.U, L_.C, L_.D, L_.g; blade = sibling("eternatus").blade
STEEL, STEELLT, STEELDK, BLUE, BLUELT, BLUEDK, RED, REDDK, GOLD, LINE, INK = "#DCDDE6", "#EDEEF4", "#B4B7C6", "#2E4E86", "#4668A6", "#1E3258", "#C4544C", "#8A302C", "#E8C050", "#7C8094", "#1A1C28"
B = L_.Short(262, 504, 0.0016, 0.92); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def duraludon(src, out):
    k = Kit(src, coat="metal"); b = k.bird = g.Bird(k); H = lambda n, P, bone, c=STEEL, m=2: b.add(n, hull([np.array(at(*p)) for p in P], merge=m), c, bone, fuse=False, surface="metal")
    # the tower, with a taller fin of a back
    LO, RI, RB = ((206, 128, 0.02), (172, 398, 0.03)), ((254, 128, 0.075), (290, 412, 0.15)), ((302, 70, -0.01), (398, 372, 0.0))
    H("tower", [*LO, *RI, *RB, (214, 122, -0.05), (196, 392, -0.11), (296, 78, -0.06), (372, 380, -0.12)], "body", STEEL, 1); H("fin", [(262, 62, 0.0), (300, 66, -0.004), (308, 92, 0.004), (276, 112, 0.02), (270, 90, -0.05), (302, 72, -0.056), (298, 60, -0.03)], "body", STEELLT)
    mix = lambda L, y: np.array(L[0]) + (np.array(L[1]) - np.array(L[0])) * (y - L[0][1]) / (L[1][1] - L[0][1])
    def face(x, y, A, Z, lift=0.002):                     # the depth of a point of the picture on the tower's face between two edges
        p, q = mix(A, y), mix(Z, y); t = (x - p[0]) / (q[0] - p[0]); return at(x, y, p[2] + (q[2] - p[2]) * t + lift)
    ZIG = [(264, 142), (282, 163), (266, 196), (291, 235), (279, 262), (300, 296), (291, 326), (316, 378), (304, 406)]; P = [face(x, y, RI, RB) for x, y in ZIG]
    for i in range(len(P) - 1):
        b.add(f"crack{i}", outward(tube([P[i], P[i + 1]], [1.9 * Q] * 2, seg=8, per=2)), LINE, "body", fuse=False, surface="metal")
    b.add("slot", outward(tube([face(253, 310, LO, RI), face(264, 299, LO, RI)], [3.6 * Q] * 2, seg=10, per=2)), INK, "body", fuse=False, surface="metal")
    for i, y in enumerate((204, 272)):
        b.add(f"joint{i}", outward(tube([face(mix(LO, y)[0] + 1, y, LO, RI, 0.0004), face(mix(RI, y)[0] - 1, y, LO, RI, 0.0004)], [0.9 * Q] * 2, seg=6, per=2)), STEELDK, "body", fuse=False, surface="metal")
    H("keel", [(170, 398, 0.032), (202, 370, 0.075), (292, 410, 0.155), (320, 410, 0.06), (292, 440, 0.09), (262, 448, 0.09), (212, 432, 0.07), (330, 404, -0.03), (250, 440, 0.0), (194, 402, -0.04)], "body", BLUE)
    H("hips", [(186, 380, -0.02), (196, 380, 0.04), (370, 376, 0.0), (380, 400, -0.06), (300, 380, -0.14), (210, 380, -0.12), (280, 438, -0.05), (340, 430, -0.08), (220, 430, -0.08)], "body", STEELDK)
    # the arms: one flung out, one thrust at whoever looks
    H("armL", [(196, 238, 0.0), (190, 286, 0.01), (150, 238, 0.045), (110, 243, 0.05), (92, 262, 0.03), (94, 294, 0.04), (130, 322, 0.045), (176, 290, 0.06), (150, 240, -0.045), (110, 246, -0.05), (100, 292, -0.045), (134, 318, -0.04), (184, 280, -0.05)], "armL")
    for i, (r, tip) in enumerate((((104, 262), (49, 263)), ((106, 288), (48, 318)), ((120, 306), (87, 349)))):
        blade(b, f"clawL{i}", at(*r, 0.0), at(*tip, 0.01), 17 * Q, 24 * Q, UP if i < 2 else E, "armL", (BLUE, BLUELT, BLUE)[i], mid=0.3); blade(b, f"sheathL{i}", at(r[0] + 16, r[1] - 2, -0.004), at(tip[0] + 14, tip[1] - (6 if i < 2 else 12), 0.004), 17 * Q, 21 * Q, UP if i < 2 else E, "armL", STEEL, mid=0.4)
    PEN = [(300, 290), (366, 264), (398, 322), (362, 363), (304, 346)]; c = (348, 314)
    H("armR", [(306, 230, 0.02), (318, 226, 0.06), (362, 244, 0.06), (352, 262, 0.0)] + [(x, y, 0.205) for x, y in PEN] + [((x - c[0]) * 1.08 + c[0], (y - c[1]) * 1.08 + c[1], 0.16) for x, y in PEN], "armR", STEELLT)
    for i in range(5):
        p, q = PEN[i], PEN[(i + 1) % 5]; H(f"star{i}", [(*p, 0.206), (*q, 0.206), (*c, 0.2), (*c, 0.228), (p[0] * 0.98 + c[0] * 0.02, p[1] * 0.98 + c[1] * 0.02, 0.212)], "armR", (BLUE, BLUELT, BLUEDK, BLUE, BLUELT)[i], 0.5)
    for i, t in enumerate((0.18, 0.42)):
        H(f"cuff{i}", [(306 + 46 * t + o, 228 + 12 * t + y, d) for o in (0, 6) for y, d in ((-2, 0.064), (18, 0.075), (34, 0.05), (6, 0.03))], "armR", LINE)
    # the legs: worn boulders, blue at the toe
    H("legL", [(98, 468, 0.05), (112, 474, 0.09), (112, 400, 0.03), (150, 338, 0.03), (196, 330, 0.02), (176, 352, 0.075), (142, 404, 0.095), (150, 478, 0.115), (214, 480, 0.105), (250, 458, 0.08), (240, 400, 0.05), (110, 476, -0.05), (150, 480, -0.1), (230, 478, -0.08), (120, 400, -0.05), (160, 346, -0.07), (220, 350, -0.06), (250, 460, -0.02)], "legL", STEEL, 1)
    H("legR", [(306, 470, 0.17), (318, 498, 0.19), (314, 390, 0.13), (340, 350, 0.11), (330, 396, 0.18), (352, 400, 0.195), (356, 500, 0.215), (396, 362, 0.07), (424, 392, 0.09), (444, 440, 0.09), (448, 474, 0.08), (426, 494, 0.14), (380, 500, 0.19), (330, 500, 0.02), (400, 494, 0.0), (440, 470, 0.0), (330, 380, 0.0), (400, 370, -0.02)], "legR", STEEL, 1)
    for t, x, y, d in (("L", 107, 478, 0.094), ("R", 334, 502, 0.21)):
        H("toe" + t, [(x - 11, y, d - 0.01), (x + 11, y, d + 0.004), (x, y - 28, d - 0.01), (x + 1, y - 2, d + 0.018), (x, y - 16, d + 0.012), (x, y, d - 0.04)], "leg" + t, BLUE)
    for i, (x, y0, y1, d) in enumerate(((416, 420, 498, 0.142), (438, 404, 478, 0.098))):
        blade(b, f"ridge{i}", at(x - 8, y0, d - 0.01), at(x, y1, d + 0.006), 7 * Q, 9 * Q, E, "legR", STEELLT, mid=0.7, blunt=0.4)
    H("tail", [(366, 276, -0.06), (380, 356, -0.04), (398, 268, -0.12), (442, 268, -0.13), (464, 292, -0.12), (424, 332, -0.08), (398, 360, -0.08), (360, 320, -0.16), (430, 300, -0.17), (340, 270, -0.12)], "tail")
    # the head, in its own axes: F where it looks, S its left
    F, S = unit(*(N * 0.66 - E * 0.75)), unit(*(E * 0.66 + N * 0.75)); hc = np.array(at(240, 98, 0.05)); hd = lambda s, f, z: hc + (S * s + F * f + UP * z) * Q
    HP = [hd(s * x, f, z) for s in (1, -1) for x, f, z in ((17, -34, 44), (17, 16, 40), (22, 34, 24), (20, 52, 4), (17, 50, -16), (9, 34, -50), (30, 4, 14), (27, 0, -30), (28, -40, 12), (22, -36, -30), (15, 8, -46))]
    b.add("skull", hull(HP, merge=2), STEELLT, "head"); b.add("neck", tube([hd(0, -10, -4), hd(0, -30, -40)], [26 * Q, 26 * Q], seg=20), STEEL, "head")
    for s in (1, -1):
        b.add(f"jaw{s}", hull([hd(s * x, f, z) for x, f, z in ((28, 12, -22), (29, -10, -26), (19, 22, -45), (16, -2, -50), (12, 4, -30))], merge=2), BLUE, "head", fuse=False, surface="metal"); b.add(f"ridge_h{s}", hull([hd(s * x, f, z) for x, f, z in ((8, 20, 40), (18, 14, 42), (10, -10, 54), (18, -14, 50), (12, -20, 42))], merge=2), STEEL, "head", fuse=False, surface="metal")
    H("beacon", [(246, 48, 0.03), (258, 50, 0.045), (274, 30, 0.03), (274, 12, 0.016), (262, 14, 0.03), (250, 32, 0.036), (258, 44, 0.0), (270, 16, 0.0), (272, 34, 0.004)], "head", RED); H("beaconline", [(253, 44, 0.047), (257, 45, 0.049), (268, 21, 0.034), (265, 20, 0.036), (258, 36, 0.03)], "head", REDDK)
    b.build(voxel=0.0046, smooth=1, band=0.004, wband=0.03)
    EYE = [(-1.0, -0.5), (-0.1, 0.1), (1.0, 1.0), (0.9, 0.0), (0.7, -0.8), (-0.2, -0.8)]
    def look(u, v):
        c = np.tile(srgb(GOLD), (len(u), 1)); q = np.hypot((u + 0.2) / 0.22, (v + 0.36) / 0.4); c[q < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(hd(s * 20, 10, -6), S * s * 0.97 + F * 0.22) for s in (1, -1)], (0.031, 0.025), EYE, look, STEELLT, rimwide=1.1, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    duraludon(*args())
