# Belugrand (Carpathia No. 10116, Water / Rock) sculpted from nothing on the skeleton and clips of the game's own export of
# it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/belugrand.py -- <the export's Belugrand.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10116-Belugrand.jpg) and its brief (CP-dex-3, "116"): the beluga
# sturgeon of the Danube, as old as the river: a great blunt head with a wide pale-lipped mouth and whiskers under it, a
# body that is deepest behind the head and draws out long to a shark's tail, slate above and pale below; a crown of raw rock
# over the brow, a row of rock down the back and two down each flank, dwindling to the tail; fins edged with the same rock;
# a tiny old eye under a stone brow.
#
# It stands on the frame of stiucuta.py (Swim: the picture as the front camera sees it).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, spline, outward, sibling, args

s = sibling("stiucuta")
Swim, soft, UPZ, EYE, K = s.Swim, s.soft, s.UPZ, s.EYE, s.K
veil, ramp, mix, tint, tress, build, surface_of, lay_eyes = s.veil, s.ramp, s.mix, s.tint, s.tress, s.build, s.surface_of, s.lay_eyes

C = dict(body="#5A707B", deep="#3D4F5A", lite="#6E8692", pale="#A6BCC6", mid="#7F98A4", lip="#B3C6CE", rock="#77796F", rocklit="#98998B", rockdk="#50534D", barb="#8B9494", barbdk="#5E6868", mouth="#4B3C42", ink="#1B262C")
W = Swim(470, 840, 900, -25, off=(0.0, 0.02, 0.052))
ROWS = [(98, 516, 106, 642, 62), (124, 480, 136, 674, 94), (165, 452, 185, 694, 114), (230, 422, 250, 708, 127), (310, 384, 320, 724, 135), (390, 334, 400, 738, 138), (480, 302, 480, 738, 131), (570, 312, 570, 706, 113), (650, 348, 655, 660, 89), (725, 388, 735, 610, 61), (790, 420, 800, 560, 37), (842, 420, 850, 508, 22)]
HOLD = W.hold([(320, "head"), (460, "body"), (640, "body"), (800, "tail")])


def crag(p, u, a, b, h, along, seed, sink=0.35):
    """A raw stone: standing h out of p along u, half as wide as a along the body and b across it, its faces lit by the way each
    looks, no two alike."""
    rs = np.random.RandomState(seed); u = unit(*u); x = along - u * (along @ u); x = unit(*x); z = np.cross(u, x); P = []
    for t, g, n in ((-sink, 0.92, 6), (0.12, 1.0, 6), (0.52, 0.78, 5), (0.86, 0.36, 4)):
        o = rs.uniform(0, 6.28)
        for i in range(n):
            q = o + 2 * math.pi * (i + rs.uniform(-0.28, 0.28)) / n; j = g * rs.uniform(0.82, 1.1); P.append(p + u * h * (t + rs.uniform(-0.05, 0.05)) + x * a * j * math.cos(q) + z * b * j * math.sin(q))
    P.append(p + u * h); V, F = hull(P, merge=9.0); col = np.zeros((len(V), 3))
    for f in F:
        n = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); n = n / max(np.linalg.norm(n), 1e-12); g = 0.5 + 0.38 * n[2] + 0.16 * (n @ EYE) + rs.uniform(-0.13, 0.13); col[f] = ramp(np.array([g]), [(0.1, C["rockdk"]), (0.5, C["rock"]), (0.95, C["rocklit"])])[0]
    return (V, F), col


def old(u, v):
    """An old, calm eye: a pale ring, a dark pupil, a small glint."""
    c = np.tile(srgb("#D9DDD6"), (len(u), 1)); q = np.hypot((u + 0.05) / 0.62, (v + 0.1) / 0.8); c[q < 1] = srgb("#8C8462"); c[np.hypot((u + 0.05) / 0.4, (v + 0.1) / 0.52) < 1] = srgb("#15191B"); c[np.hypot((u + 0.24) / 0.17, (v - 0.12) / 0.2) < 1] = srgb("#FFFFFF")
    return c


HEAVY = soft([(-1.0, -0.2), (-0.5, 0.2), (0.0, 0.36), (0.55, 0.36), (1.0, 0.1), (0.8, -0.42), (0.35, -0.75), (-0.2, -0.8), (-0.7, -0.6)], 56)


def sturgeon(src, out):
    c = C; k = Kit(src, coat="skin")
    k.add("trunk", W.form(ROWS, sq=2.25, seg=34), c["body"], "body"); bare = surface_of(k, 0.012, 4)
    on = lambda path, d=0.0, sd=1: [W.cast(bare, x, y, side=sd, lift=d)[0] for x, y in path]
    for sd in (1, -1):
        k.add(f"lipup{sd}", tube(on([(96, 574), (130, 574), (180, 566), (240, 568), (296, 582), (344, 604)], -0.002, sd), [0.0145, 0.017, 0.0185, 0.0175, 0.015, 0.009], seg=12), c["lip"], "head")
        k.add(f"liplow{sd}", tube(on([(98, 614), (132, 622), (190, 622), (250, 617), (304, 613), (340, 616)], -0.002, sd), [0.0135, 0.0165, 0.017, 0.016, 0.0125, 0.008], seg=12), c["lip"], "head")
        k.add(f"brow{sd}", tube(on([(248, 520), (278, 500), (312, 488), (346, 478)], -0.004, sd), [0.012, 0.02, 0.021, 0.012], seg=12), c["body"], "head")
        k.add(f"bag{sd}", tube(on([(262, 534), (286, 546), (312, 540), (326, 524)], -0.006, sd), [0.007, 0.0105, 0.0105, 0.007], seg=10), c["body"], "head")
        k.add(f"jowl{sd}", ell(on([(392, 590)], -0.05, sd)[0], (0.07, 0.1, 0.11)), c["body"], "head")
        r = W.at(500, 640, 0.1); k.add(f"shoulder{sd}", ell(r if sd > 0 else W.flip(r), (0.055, 0.06, 0.05)), c["body"], "body")
    tail = [W.at(x, y) for x, y in ((770, 485), (826, 458), (876, 392), (916, 318), (956, 256), (992, 214))]; k.add("lobe", tress(tail, [0.06, 0.042, 0.0255, 0.0165, 0.0105, 0.003], W.N, 0.5, seg=16)[0], c["body"], "tail")
    k.add("lobelow", tress([W.at(x, y) for x, y in ((770, 500), (822, 508), (872, 552), (912, 588))], [0.05, 0.031, 0.0175, 0.006], W.N, 0.5, seg=16)[0], c["body"], "tail")
    # ---- its colours
    k.paint(W.region([(60, 440), (150, 380), (300, 330), (470, 270), (640, 310), (800, 400), (880, 340), (1000, 180), (1000, 260), (900, 420), (820, 470), (700, 430), (560, 378), (430, 392), (330, 440), (200, 478)], edge=24), c["deep"])
    pale = [(40, 556), (92, 556), (190, 546), (300, 566), (342, 586), (350, 552), (388, 542), (414, 556), (420, 600), (402, 640), (352, 668), (260, 688), (180, 700), (40, 720)]
    belly = [(180, 690), (300, 684), (400, 652), (452, 640), (500, 672), (548, 636), (546, 606), (574, 572), (604, 582), (640, 560), (668, 566), (712, 548), (760, 516), (806, 486), (850, 462), (880, 480), (900, 560), (800, 640), (650, 720), (500, 790), (200, 790)]
    hide = ["trunk", "jowl", "shoulder"]; k.paint(W.region(belly, edge=5), c["mid"], on=hide); k.paint(W.region([(x, y) for x, y in belly[6:17]] + [(640, 650), (560, 668)], edge=5), c["pale"], on=hide); k.paint(W.region(pale, edge=3), c["pale"])
    k.paint(lambda P: 0.55 * W.region([(150, 668), (280, 660), (400, 620), (440, 660), (400, 730), (200, 740)], edge=14)(P), c["mid"])
    tree = surface_of(k, 0.0085, 4)
    gape = [(97, 596), (128, 592), (180, 590), (240, 590), (292, 595), (330, 605), (290, 604), (236, 604), (180, 606), (128, 606)]
    W.bar(k, tree, "gape", [(88, 596, 5), (112, 597, 8), (150, 598, 10), (205, 597, 10.5), (258, 598, 8.5), (302, 602, 5), (338, 610, 2)], c["mouth"], "head", lift=0.004)
    W.line(k, tree, "corner", [(330, 600), (346, 612), (356, 626), (346, 634)], [1.5, 4, 3.5, 1], c["ink"], "head", share=HOLD)
    W.line(k, tree, "gill", [(402, 448), (440, 470), (464, 512), (474, 566), (466, 620), (444, 664)], [1.5, 5, 6.5, 6.5, 5, 1.5], c["deep"], "head", share=HOLD)
    W.line(k, tree, "gill2", [(436, 552), (450, 590), (444, 630), (424, 660)], [1, 3.5, 3.5, 1], c["deep"], "head", share=HOLD)
    W.line(k, tree, "nostril", [(184, 526), (192, 530), (200, 538)], [2.5, 7.5, 3], c["ink"], "head")
    for i, (path, r) in enumerate((([(556, 520), (560, 545), (556, 566)], 2.2), ([(622, 508), (628, 528), (626, 548)], 2.2), ([(690, 505), (694, 520), (692, 536)], 2.0), ([(250, 716), (320, 706), (390, 676)], 2.4))): W.line(k, tree, f"crease{i}", path, [0.8, r, 0.8], c["deep"], "body", share=HOLD)
    # ---- the rock: (the picture's place of its foot, half as wide, its point, near flank only or the middle line: side)
    n = 0
    def stone(x, y, w, tx, ty, sd=None, deep=0.75):
        """sd None: on the skin seen there, and on the far flank too; a number: that far from the middle line, one only."""
        nonlocal n; n += 1; a = w / 900
        P = [W.at(x, y, sd)] if sd is not None else [W.cast(tree, x, y, side=q)[0] for q in (1, -1)]
        for j, p in enumerate(P):
            t = W.deep(tx, ty, (P[0] - W.o) @ K + (0.0 if sd is not None else 0.35 * a)); d = t - P[0]
            if j: d = W.way((d @ W.N, d @ W.F, d[2]), -1) * np.linalg.norm(d)
            S, col = crag(p, d, a, a * deep, np.linalg.norm(d), W.F, 100 + n); w_ = {b: np.full(len(S[0]), float(q[0])) for b, q in HOLD(p[None]).items()}
            tint(k, f"rock{n}{'ab'[j]}", S, col, "body", share=lambda V, w_=w_: w_, surface="shell")
    for q in ((294, 392, 54, 310, 276, 0.0, 0.9), (352, 352, 34, 374, 286, 0.0, 0.9), (226, 416, 32, 219, 322, 0.0, 0.9), (170, 446, 20, 165, 386, 0.0, 0.9), (130, 482, 18, 122, 446, 0.0, 0.9)): stone(*q)
    for x, y, w, tx, ty in ((404, 332, 30, 413, 262), (456, 314, 31, 474, 252), (510, 308, 25, 521, 266), (553, 318, 21, 558, 281), (594, 332, 22, 606, 302), (636, 352, 17, 648, 334), (672, 372, 13, 681, 358), (706, 390, 9, 713, 380)): stone(x, y, w, tx, ty, 0.0, 0.8)
    for q in ((212, 452, 40, 204, 366), (300, 426, 36, 334, 362), (374, 392, 42, 413, 336), (404, 428, 28, 436, 390), (356, 450, 30, 396, 418), (250, 462, 24, 262, 432), (262, 512, 24, 246, 500), (298, 494, 30, 318, 466), (336, 474, 20, 352, 456)): stone(*q)
    for x, y, w in ((460, 350, 21), (514, 340, 23), (564, 347, 19), (608, 362, 15), (648, 385, 10), (500, 446, 38), (570, 440, 36), (630, 456, 33), (678, 470, 22), (710, 476, 19), (740, 482, 16), (766, 481, 13), (790, 475, 10), (810, 469, 8)):
        w *= 1.16 if y > 400 else 1.08; stone(x + w * 0.1, y + w * 0.15, w, x + w * 0.35, y - w * 0.8)
    # ---- fins, slate at the root and rock at the edge
    grit = (c["deep"], c["rockdk"], c["rock"], c["rockdk"])
    def slabfin(name, rays, bone, pair=None, arm=None, thick=0.03, cut=0.14, share=None):
        W.fin(k, name, rays, grit, bone, pair=pair, share=share, thick=thick, cut=cut, valley=0.25, nq=10, fold=0.25)
        if arm:
            for bn, f in ((bone, False),) + (((pair, True),) if pair else ()):
                P = [W.at(*q[:3]) for q in arm]; P = [W.flip(p) for p in P] if f else P; V, t, w = tress(P, [q[3] / 900 for q in arm], W.way((0.75, 0.2, 0.62), -1 if f else 1), 0.42, seg=16, per=6)
                tint(k, f"{name}arm{f}", V, ramp(t, [(0, c["body"]), (0.5, c["body"]), (0.8, c["deep"]), (1, c["rockdk"])]), bn, share=share, surface="skin")
    slabfin("pectoral", [[(520, 628, 0.13), (606, 668, 0.21), (648, 706, 0.245)], [(516, 640, 0.13), (616, 706, 0.215), (672, 756, 0.262)], [(508, 650, 0.13), (612, 744, 0.215), (724, 838, 0.28)], [(494, 656, 0.13), (570, 758, 0.205), (640, 822, 0.25)], [(480, 654, 0.13), (524, 746, 0.19), (560, 790, 0.22)], [(464, 648, 0.13), (476, 700, 0.165), (498, 742, 0.19)]],
            "finR", "finL", arm=[(488, 622, 0.115, 44), (524, 668, 0.17, 40), (572, 724, 0.21, 25), (622, 772, 0.236, 4)], cut=0.07)
    slabfin("pelvic", [[(716, 618, 0.05), (764, 632, 0.09), (786, 654, 0.105)], [(710, 630, 0.05), (770, 660, 0.09), (822, 704, 0.12)], [(696, 636, 0.05), (740, 676, 0.085), (772, 700, 0.105)], [(680, 638, 0.05), (702, 668, 0.075), (722, 688, 0.09)]], "body", "body", arm=[(690, 618, 0.04, 22), (722, 640, 0.07, 18), (756, 668, 0.09, 4)], thick=0.024, share=HOLD)
    slabfin("anal", [[(806, 548, 0), (816, 566, 0.0), (818, 580, 0.0)], [(790, 560, 0), (808, 588, 0.0), (822, 602, 0.0)], [(764, 578, 0), (782, 596, 0.0), (796, 600, 0.0)]], "tail", thick=0.022, share=HOLD)
    slabfin("dorsal", [[(700, 392, 0), (730, 362, 0.0), (768, 341, 0.0)], [(730, 402, 0), (756, 382, 0.0), (774, 372, 0.0)], [(758, 414, 0), (772, 406, 0.0), (780, 412, 0.0)]], "tail", thick=0.026, share=HOLD)
    slabfin("tailrock", [[(880, 392, 0), (936, 300, 0), (994, 216, 0)], [(872, 414, 0), (930, 352, 0), (974, 296, 0)], [(862, 438, 0), (906, 402, 0), (944, 352, 0)], [(854, 462, 0), (890, 450, 0), (926, 424, 0)], [(852, 482, 0), (890, 494, 0), (930, 498, 0)], [(850, 502, 0), (894, 540, 0), (938, 562, 0)], [(842, 516, 0), (894, 576, 0), (956, 614, 0)]], "tail", thick=0.03, cut=0.1)
    # ---- whiskers
    for i, (far, pts) in enumerate(((0, [(106, 650), (98, 700), (88, 742), (76, 782)]), (0, [(128, 658), (120, 704), (134, 760), (128, 830)]), (0, [(152, 662), (148, 700), (160, 730), (161, 756)]), (0, [(188, 664), (202, 700), (194, 740), (202, 776)]), (0, [(228, 664), (226, 706), (242, 748), (240, 794)]), (0, [(262, 656), (282, 700), (302, 746), (334, 792)]), (1, [(200, 664), (214, 706), (206, 746), (216, 784)]), (1, [(250, 660), (262, 706), (282, 742), (292, 784)]))):
        p, m = W.cast(tree, *pts[0], side=-1 if far else 1); e = (W.cast(tree, *pts[0])[0] - W.o) @ K; Q = [W.deep(x, y, e + 0.02 * j) for j, (x, y) in enumerate(pts)]; Q = [W.flip(q) for q in Q] if far else Q; Q[0] = p - m * 0.01
        V, t, _ = tress(Q, [0.0115, 0.0105, 0.0085, 0.0018], None, 1.0, seg=9, per=6); tint(k, f"whisker{i}", V, ramp(t, [(0, c["mid"]), (0.2, c["barb"]), (1, c["barbdk"])]), "head", surface="skin")
    k.weigh = W.weigh(["body", "head", "tail"], HOLD)
    build(k, voxel=0.0085, smooth=4, band=0.01, wband=0.03)
    E = W.eyes(k, 292, 520, 0.13, (0.9, 0.42, 0.1), reach=0.003)
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.0275, 0.0225), HEAVY, old, c["body"], c["ink"], rimwide=1.2, shut=1.0, line=0.2, rings=20, segs=64))
    k.export(out)


if __name__ == "__main__":
    sturgeon(*args())
