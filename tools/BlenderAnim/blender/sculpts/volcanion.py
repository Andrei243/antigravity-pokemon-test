# Volcanion (No. 721) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/volcanion.py -- <the export's Volcanion.glb> <out.glb>
# From its two pictures: a steam engine of a beast. A great ring of pipe stands over its back, studded with blue lights
# and nozzles, round a hump like a mountain; a low head with two horns, a blue eye and a gold ruff of a beard; and legs in
# three parts, a red ball at the shoulder, a teal joint with a gold collar, and a drum of a forearm that spreads over
# three gold claws. Laid out in the picture's pixels on lugia.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, lathe, torus, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, painted = L_.U, L_.C, L_.D, L_.g, L_.painted
RED, REDLT, REDDK, TEAL, TEALDK, GOLD, GOLDLT, BLUE, INK = "#B5313A", "#D65C60", "#7A1D28", "#2F5866", "#1E3C48", "#EBB43A", "#F8D66E", "#4FC4EC", "#17141A"
B = U.Board(281, 545, 0.0014, 0.0); Q = B.q; at = B.at


def drum(k, n, p, q, r0, r1, bone):
    """A forearm: a drum of turning from its shoulder p to its foot q, a rolled rim at its top, spreading below."""
    p, q = np.array(p), np.array(q); d = q - p; L = np.linalg.norm(d); R = lambda t: (r0 + (r1 - r0) * t ** 1.6) * Q
    k.add("drum" + n, lathe(p, d, [(0, -0.05 * L), (R(0) * 0.62, -0.05 * L), (R(0) * 0.92, 0.02 * L), (R(0) * 1.06, 0.1 * L), (R(0) * 1.0, 0.18 * L), (R(0.4), 0.4 * L), (R(0.75), 0.75 * L), (R(1), 0.97 * L), (R(1) * 0.94, L), (0, L)], seg=40), RED, bone, fuse=False, surface="shell")


def volcanion(src, out):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=RED: b.add(n, s, c, bone)
    # the body: a mountain of a hump over a deep belly
    A("hump", tube([at(279, 196, -0.02), at(277, 262, -0.015), at(275, 324, 0.0), at(272, 374, 0.012)], [15 * Q, 53 * Q, 80 * Q, 84 * Q], seg=40, per=8)); A("belly", tube([at(214, 356, 0.03), at(268, 384, 0.02), at(336, 366, -0.02), at(386, 366, -0.05)], [47 * Q, 56 * Q, 60 * Q, 40 * Q], seg=34, per=8)); A("neck", tube([at(246, 330, 0.03), at(208, 324, 0.07)], [60 * Q, 48 * Q], seg=30), c=RED)
    # the ring: a pipe from hip to hip over the hump, its bands, lights and nozzles
    cx, cy, R = 281, 188, 97; ang = np.linspace(math.radians(218), math.radians(-48), 46); P = [at(cx + R * math.cos(a), cy - R * math.sin(a), -0.045) for a in ang]; P = [at(196, 300, -0.02)] + P + [at(338, 298, -0.02)]
    k.add("ring", outward(tube(P, [22 * Q] + [28.5 * Q] * (len(P) - 2) + [24 * Q], seg=30, per=3)), RED, "tail", fuse=False, surface="shell"); rp = lambda deg, rr=0.0, d=0.0: np.array(at(cx + (R + rr) * math.cos(math.radians(deg)), cy - (R + rr) * math.sin(math.radians(deg)), -0.045 + d)); tan = lambda deg: unit(*(rp(deg + 2) - rp(deg - 2)))
    for i, a in enumerate((152, 198, 30, -8)):
        k.add(f"band{i}", torus(rp(a), tan(a), 28.6 * Q, 2.2 * Q, seg=36, rseg=10), BLUE, "tail", fuse=False, surface="shell")
    k.add("cuffR", outward(tube([rp(-34) - tan(-34) * -0.014, rp(-34) - tan(-34) * 0.014], [30.5 * Q, 30.5 * Q], seg=30, per=3)), "#3AA8D4", "tail", fuse=False, surface="shell")
    for i, a in enumerate((206, 176, 129, 51, 8, -26)):
        for s in (1, -1):
            k.add(f"light{i}{s}", ell(rp(a, 0, s * 26 * Q), (12 * Q, 12 * Q, 12 * Q), sub=4), BLUE, "tail", fuse=False, glow=BLUE)
    for i, (rr, d) in enumerate(((0, 27 * Q), (28, 0.0), (-28, 0.0), (0, -27 * Q))):
        V, F = ell((0, 0, 0), (16 * Q, 8 * Q, 8.5 * Q) if d else (13 * Q, 13 * Q, 7 * Q), sub=4); k.add(f"gold{i}", (V + rp(90, rr, d), F), GOLD, "tail", fuse=False, surface="shell")
    k.add("split", torus(rp(90), tan(90), 28.7 * Q, 1.5 * Q, seg=36, rseg=8), REDDK, "tail", fuse=False)
    for i, a in enumerate((178, 126, 54, 2, -36)):
        o = rp(a, 24); v = unit(*(rp(a, 40) - rp(a, 0))); k.add(f"nozzle{i}", lathe(o, v, [(x * Q, h * Q) for x, h in ((0, 0), (14, 0), (13, 16), (10, 19), (8, 19), (7, 12), (0, 12))], seg=26), REDLT if i % 2 else RED, "tail", fuse=False, surface="shell")
    # the legs: ball, collar, joint, drum, claws
    LG = (("legR", (322, 350, 0.085), (344, 372, 0.115), (366, 404, 0.14), (382, 516, 0.175), 36, 43, 62, 21, ((-34, 26, 0.02), (0, 30, 0.036), (36, 24, 0.028))), ("legL", (196, 366, 0.055), (178, 384, 0.07), (166, 404, 0.075), (142, 476, 0.09), 31, 35, 46, 17, ((-36, 10, 0.03), (-20, 17, 0.045), (6, 17, 0.046))),
          ("hindR", (388, 366, -0.04), (410, 384, -0.045), (424, 402, -0.045), (440, 456, -0.045), 33, 29, 37, 15, ((-16, 14, 0.026), (2, 17, 0.028), (20, 13, 0.022))), ("hindL", (262, 392, -0.12), (250, 400, -0.14), (244, 408, -0.15), (232, 448, -0.155), 30, 26, 32, 14, ((-20, 10, 0.02), (-6, 14, 0.028), (10, 14, 0.028))))
    for n, s, j, p, q, rs, r0, r1, rj, T in LG:
        s_, j_, p_, q_ = (np.array(at(*x)) for x in (s, j, p, q)); k.add("ball" + n, ell(s_, (rs * Q,) * 3, sub=5), RED, n, fuse=False, surface="shell"); v = unit(*(p_ - s_)); k.add("collar" + n, torus(s_ + v * rs * 0.78 * Q, v, rs * 0.66 * Q, rs * 0.13 * Q, seg=36, rseg=10), GOLD, n, fuse=False, surface="shell"); k.add("joint" + n, outward(tube([s_, j_, p_ + (q_ - p_) * 0.1], [rj * Q, rj * Q, rj * Q], seg=22, per=6)), TEAL, n, fuse=False, surface="skin"); drum(k, n, p_, q_, r0, r1, n)
        for i, (x, y, z) in enumerate(T):
            a = np.array(at(q[0] + x * 0.62, q[1] - 6, q[2] + z * 1.1)); e = np.array(at(q[0] + x * 1.12, q[1] + y, q[2] + z * 1.9)); rr = r1 * 0.3; k.add(f"claw{n}{i}", outward(tube([a, (a + e) / 2 + (0, 0, 0.004), e], [rr * Q, rr * 0.82 * Q, rr * 0.1 * Q], seg=18, per=6)), GOLD, n, fuse=False, surface="shell")
    # the tail's fin, red with a teal web
    k.add("fin", hull([at(*p) for p in ((372, 356, -0.03), (386, 336, -0.05), (446, 296, -0.075), (420, 368, -0.045), (392, 384, -0.03), (396, 352, -0.02), (404, 350, -0.085))], merge=5), RED, "tail", fuse=False, surface="shell"); k.add("web", hull([at(*p) for p in ((384, 366, -0.018), (406, 340, -0.03), (424, 330, -0.05), (414, 370, -0.028), (394, 380, -0.02), (400, 356, -0.012))], merge=5), TEAL, "body", fuse=False, surface="skin")
    # the head: a wedge of a mask, two horns, the gold beard and cheeks
    A("skull", ell(at(198, 308, 0.115), (46 * Q, 38 * Q, 39 * Q), rot=(0, -14, 0), sub=5), "head"); A("snout", tube([at(188, 322, 0.13), at(172, 344, 0.146), at(164, 358, 0.152)], [31 * Q, 21 * Q, 12 * Q], seg=26, per=8), "head"); A("jaw", tube([at(206, 340, 0.125), at(184, 364, 0.14), at(170, 372, 0.146)], [21 * Q, 14 * Q, 8 * Q], seg=22, per=6), "head", TEAL)
    for n, L, R, d in (("hornL", [(184, 292), (158, 280), (133, 274)], [21, 14, 1.2], (0.1, 0.09, 0.08)), ("hornR", [(222, 290), (244, 268), (266, 246)], [23, 15, 1.2], (0.14, 0.15, 0.152))):
        A(n, tube([at(x, y, e) for (x, y), e in zip(L, d)], [r * Q for r in R], seg=22, per=8), "head")
    k.add("tealR", hull([at(*p) for p in ((228, 300, 0.158), (268, 262, 0.154), (262, 312, 0.13), (238, 346, 0.13), (246, 304, 0.142), (228, 320, 0.13))], merge=5), TEAL, "head", fuse=False, surface="skin")
    k.add("ruffR", hull([at(*p) for p in ((206, 338, 0.168), (222, 326, 0.168), (264, 318, 0.158), (254, 344, 0.158), (242, 340, 0.164), (232, 362, 0.162), (216, 348, 0.172), (232, 336, 0.176), (228, 340, 0.145))], merge=5), GOLD, "head", fuse=False, surface="shell"); k.add("ruffL", hull([at(*p) for p in ((172, 332, 0.092), (150, 330, 0.078), (152, 352, 0.082), (166, 362, 0.1), (164, 340, 0.076))], merge=5), GOLD, "head", fuse=False, surface="shell")
    k.add("beard", hull([at(*p) for p in ((164, 364, 0.158), (192, 356, 0.158), (208, 352, 0.158), (190, 374, 0.158), (176, 392, 0.158), (166, 384, 0.158), (158, 374, 0.15), (180, 372, 0.172), (184, 368, 0.13))], merge=5), GOLD, "head", fuse=False, surface="shell")
    k.add("browR", hull([at(*p) for p in ((180, 326, 0.166), (186, 312, 0.17), (206, 302, 0.17), (222, 304, 0.164), (204, 312, 0.176), (192, 326, 0.17), (200, 308, 0.15))], merge=5), GOLD, "head", fuse=False, surface="shell"); k.add("browL", hull([at(*p) for p in ((170, 322, 0.14), (158, 312, 0.118), (152, 298, 0.1), (164, 318, 0.112), (160, 304, 0.12))], merge=5), GOLD, "head", fuse=False, surface="shell")
    X = lambda P: B.back(P)[0]; b.paint(lambda P: 0.55 * smoothstep(0.0, -0.13, P @ B.N), REDDK, on=["hump", "belly"]); b.paint(lambda P: 0.55 * np.exp(-((X(P)[:, 0] - 288) / 24) ** 2 - ((X(P)[:, 1] - 260) / 46) ** 2) * (P @ B.N > 0.0), REDLT, on=["hump"]); b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 0] - 196) / 24) ** 2 - ((X(P)[:, 1] - 284) / 10) ** 2), REDLT, on=["skull"])
    for O in ([(268, 402), (284, 360), (308, 392), (286, 424)], [(208, 402), (222, 378), (240, 404), (230, 420)]):
        b.paint(painted(B, O, ease=False), GOLD, on=["belly", "hump", "neck"])
    ob = b.build(voxel=0.0064, smooth=4, band=0.004, wband=0.035); C.share(ob, "head", "body", 0.8)
    EYE = [(-1.0, -0.55), (-0.4, 0.05), (0.3, 0.5), (1.0, 0.8), (0.9, 0.0), (0.4, -0.65), (-0.4, -0.8)]
    def look(u, v):
        c = np.tile(srgb("#F2F6F8"), (len(u), 1)); q = np.hypot((u + 0.02) / 0.5, (v + 0.08) / 0.7); c[q < 1] = srgb("#3FA6DC"); c[q < 0.42] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(194, 326, 0.12), B.N - B.E * 0.24 + np.array([0, 0, 0.08])), (at(168, 324, 0.12), -B.N * 0.2 - B.E * 0.95 + np.array([0, 0, 0.1]))], (0.0215, 0.0155), EYE, look, RED, rimwide=1.2, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    volcanion(*args())
