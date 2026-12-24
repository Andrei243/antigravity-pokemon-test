# Latios (No. 381) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/latios.py -- <the export's Latios.glb> <out.glb>
# From its two pictures: Latias's brother (latias.py's way), a blue jet stretched out in flight: a long body from a white
# breast to a blue back, a flat head thrust forward with a blue cap, a pale lozenge and hard red eyes, two swept white ears,
# one wing straight up and one swept back along the body, notched fins behind and two blue arms drawn up beneath.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, g, pad, painted, claws = L_.U, L_.C, L_.g, L_.pad, L_.painted, L_.claws
BLUE, BLUELT, BLUEDK, WHITE, SHADE, INK = "#3E93DC", "#66B2EE", "#2A6DB0", "#ECEEF4", "#BFC5D4", "#1A171C"


def latios(src, out):
    B = L_.Short(215, 400, 0.0016, 0.78); Q = B.q; at = B.at; k = Kit(src, coat="skin"); b = g.Bird(k); A = lambda n, s, c=WHITE, bone="body": b.add(n, s, c, bone)
    A("trunk", tube([at(80, 316, 0.075), at(128, 298, 0.055), at(188, 282, 0.025), at(250, 276, -0.01), at(306, 268, -0.05), at(350, 262, -0.075)], [27 * Q, 34 * Q, 47 * Q, 56 * Q, 42 * Q, 20 * Q], seg=36, per=8))
    A("head", ell(at(58, 320, 0.09), (36 * Q, 36 * Q, 29 * Q), sub=5)); A("snout", tube([at(50, 324, 0.095), at(28, 333, 0.11), at(9, 341, 0.12)], [25 * Q, 17 * Q, 5 * Q], seg=24, per=8))
    for i, (P, d) in enumerate((([(58, 306), (66, 272), (80, 238)], 0.045), ([(78, 316), (100, 284), (124, 254)], 0.13))):
        A(f"ear{i}", B.flat(tube([at(x, y, d) for x, y in P], [19 * Q, 12 * Q, 1.5 * Q], seg=18, per=8), d, 0.6)); A(f"notch{i}", B.flat(tube([at(P[1][0] + 2, P[1][1], d), at(P[2][0] + 6, P[2][1] + 18, d)], [8 * Q, 1.5 * Q], seg=14), d, 0.6))
    A("shoulder", ell(at(238, 312, 0.075), (0.04, 0.04, 0.032)))
    X = lambda P: B.back(P)[0]; white = painted(B, [(92, 300), (128, 280), (182, 262), (224, 244), (214, 262), (170, 276), (152, 288), (182, 292), (240, 294), (296, 292), (318, 292), (296, 312), (252, 324), (190, 330), (130, 332), (90, 344), (64, 340)])
    b.paint(lambda P: smoothstep(112, 126, X(P)[:, 0]) * (1 - white(P)), BLUE, on=["trunk"]); b.paint(white, WHITE, on=["trunk", "shoulder"]); b.paint(lambda P: 0.45 * smoothstep(0.02, -0.08, P @ B.N), SHADE, on=["head", "ear"]); b.paint(lambda P: 0.5 * smoothstep(290, 335, X(P)[:, 1]) * smoothstep(150, 200, X(P)[:, 0]) * (1 - white(P)), BLUEDK, on=["trunk"])
    b.paint(painted(B, [(2, 346), (12, 326), (30, 304), (50, 292), (80, 292), (86, 316), (72, 334), (44, 337), (18, 346)], ease=False), BLUE, on=["head", "snout"]); b.paint(painted(B, [(24, 318), (34, 302), (50, 296), (58, 306), (48, 320), (30, 326)]), WHITE, on=["head", "snout"])
    pad(b, B, "wingL", [(180, 262), (184, 200), (186, 128), (188, 80), (200, 108), (212, 104), (206, 122), (214, 130), (210, 146), (228, 200), (256, 248)], lambda u, v: -0.04 - 0.03 * (260 - v) / 180, BLUE, "wingL", thick=0.03)
    pad(b, B, "wingR", [(142, 280), (190, 260), (260, 244), (340, 222), (430, 190), (418, 200), (424, 204), (402, 212), (404, 220), (376, 226), (300, 256), (224, 288), (170, 294)], lambda u, v: 0.095 + 0.02 * (u - 142) / 290, BLUE, "wingR", thick=0.026)
    pad(b, B, "tailA", [(296, 246), (330, 220), (372, 200), (362, 218), (384, 214), (368, 232), (390, 236), (360, 250), (330, 264)], -0.09, BLUE, "tail", thick=0.024); pad(b, B, "tailB", [(318, 262), (350, 246), (392, 240), (376, 258), (398, 268), (374, 278), (388, 298), (360, 296), (362, 316), (334, 300), (314, 290)], -0.045, BLUEDK, "tail", thick=0.026)
    for t, j, P, d in (("R", [(248, 322, 0.085), (254, 336, 0.09)], [(266, 330), (252, 356), (238, 380)], 0.095), ("L", [(140, 324, 0.03), (142, 338, 0.04)], [(146, 334), (140, 350), (134, 364)], 0.03)):
        q = 1.0 if t == "R" else 0.75; b.add("joint" + t, outward(tube([at(*p) for p in j], [0.0125, 0.0125], seg=12)), "#C9CCD6", "arm" + t, fuse=False, surface="skin"); P = [at(x, y, d) for x, y in P]; b.add("arm" + t, outward(tube(P, [0.02 * q, 0.028 * q, 0.017 * q], seg=18, per=8)), BLUE if t == "R" else SHADE, "arm" + t, fuse=False, surface="skin"); claws(b, B, "claw" + t, P[-1], unit(*(P[-1] - P[-2])), 3, 0.024, 0.0095, "arm" + t)
    ob = b.build(voxel=0.006, smooth=5, band=0.004, wband=0.035)
    for t in "LR":
        C.share(ob, "wing" + t, "body", 0.4); C.share(ob, "arm" + t, "body", 0.5)
    EYE = [(-1.0, -0.5), (-0.3, 0.1), (0.45, 0.62), (1.0, 0.85), (0.92, -0.05), (0.45, -0.7), (-0.4, -0.85)]
    def look(u, v):
        c = np.tile(srgb("#F2F0EE"), (len(u), 1)); c[np.hypot((u - 0.02) / 0.46, (v + 0.1) / 0.66) < 1] = srgb("#C8283A"); c[np.hypot((u - 0.0) / 0.18, (v + 0.1) / 0.36) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(44, 326, 0.09), B.N * s - B.E * 0.34 + np.array([0, 0, 0.12])) for s in (1, -1)], (0.0225, 0.0165), EYE, look, BLUE, rimwide=1.18, cut=(0.12, 0.5), shut=1.0, lw=0.22); k.export(out)


if __name__ == "__main__":
    latios(*args())
