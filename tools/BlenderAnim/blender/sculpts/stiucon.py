# Stiucon (Carpathia No. 10152, Water / Dark) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/stiucon.py -- <the export's Stiucon.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10152-Stiucon.jpg) and its brief (CP-dex-3b, "152"): Stiucuta grown
# into a pike as long as a serpent, coiled to strike: one line that comes out of a long flat-billed head, over an arch, down
# the front of a pale belly, round under itself, up and back behind its own neck to a ragged tail; near black along its back,
# olive on its flanks with rows of pale spots, cream below; torn fins like water weed; jaws open on needle teeth; a blank
# yellow eye. The drops of water flying off it are left out.
#
# It stands on the frame of stiucuta.py (Swim: the picture as the front camera sees it; rope, dots, ropefin along stimara's
# Cord). The hinder half lies behind the neck, so the coil never touches itself; the head is turned to near profile.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, spline, outward, sibling, args

s = sibling("stiucuta")
Swim, rope, dots, ropefin, disc, R, K, UPZ = s.Swim, s.rope, s.dots, s.ropefin, s.disc, s.R, s.K, s.UPZ
Cord, veil, ramp, loft, tint, build, surface_of, lay_eyes = s.Cord, s.veil, s.ramp, s.loft, s.tint, s.build, s.surface_of, s.lay_eyes
held = sibling("furtunaur").held

C = dict(back="#1F2E25", dark="#5C6336", flank="#7F8648", pale="#A3A763", spot="#DCDC8A", belly="#E9E8CC", low="#C3BD9C", face="#7B8049", jaw="#DDD8BC", mouth="#8E5F52", deep="#54332F", tooth="#F2EEDC", eye="#F6E79A", ink="#141B15")
FIN = ("#34503C", "#66AB8E", "#A6DAC2", "#3C5E45")
W = Swim(560, 950, 1450, -27, off=(0.0, 0.02, 0.089))
# the line from the tail's end to the head: the picture's place, half as thick (px), how far toward the camera
LINE = [(244, 652, 12, -0.27), (300, 610, 21, -0.28), (390, 565, 27, -0.29), (490, 528, 31, -0.3), (590, 504, 34, -0.3), (690, 490, 36, -0.29), (770, 478, 38, -0.27), (840, 494, 41, -0.24), (893, 548, 44, -0.2), (900, 625, 48, -0.15),
        (850, 705, 55, -0.1), (760, 765, 64, -0.05), (650, 803, 74, 0.0), (560, 795, 84, 0.04), (500, 725, 91, 0.07), (515, 630, 91, 0.09), (590, 545, 87, 0.09), (655, 462, 84, 0.08), (674, 375, 83, 0.07), (642, 295, 82, 0.07), (575, 243, 81, 0.08),
        (500, 229, 80, 0.095), (425, 250, 80, 0.115), (360, 290, 74, 0.13)]
V3 = lambda r, z, e: R * r + UPZ * z + K * e
# which way its back looks: to the picture's right, up, toward the camera
BACK = {0: V3(-0.3, 1, 0.25), 5: V3(0, 1, 0.25), 7: V3(0.35, 1, 0.45), 8: V3(-0.1, 0.5, 1), 9.2: V3(-1, 0, 0.55), 10.5: V3(-0.8, 0.7, 0.35), 12: V3(-0.1, 1, 0.1), 13: V3(0.6, 0.8, -0.15), 14: V3(1, 0.15, -0.4), 16: V3(0.8, -0.5, -0.4), 17: V3(1, -0.2, -0.38), 18: V3(1, 0.15, -0.35),
        19: V3(0.8, 0.7, -0.3), 20: V3(0.35, 1, -0.25), 21: V3(0, 1, -0.2), 23: V3(-0.4, 1, -0.1)}
CORD = Cord([W.deep(x, y, e) for x, y, _, e in LINE], [r / 1450 for _, _, r, _ in LINE], BACK, [(6.0, "tail"), (10.0, "body"), (18.0, "body"), (22.3, "head")], n=301)
H = W.turned(360, 290, 0.13, -40)


def spots():
    """Two rows of spots down each flank and a third of small ones here and there, a little uneven."""
    rs = np.random.RandomState(152); out_ = []; n = np.linspace(0, CORD.L, CORD.n)
    for row, (a, gap, big) in enumerate(((52, 0.86, 1.0), (78, 0.92, 1.0), (101, 1.7, 0.72))):
        q = np.interp(1.4, CORD.k, n) + row * 0.02
        while q < np.interp(22.2, CORD.k, n):
            kk = float(np.interp(q, n, CORD.k)); r = CORD.at(kk)[4]; g = big * (0.85 + 0.3 * rs.rand())
            for sd in (1, -1): out_.append((kk, sd * (a + 5 * (rs.rand() - 0.5)), max(0.215 * r, 0.0055) * g, max(0.13 * r, 0.0036) * g))
            q += r * gap * (0.88 + 0.24 * rs.rand())
    return out_


def teeth(k, name, rows, bone, share=None):
    """Needles: each (root x, y, side, tip x, y, half as wide), on both sides."""
    for i, (x0, y0, d, x1, y1, w) in enumerate(rows):
        a, b = H.at(x0, y0, d), H.at(x1, y1, d * 1.05); t = unit(*(b - a)); u = unit(*np.cross(t, H.N)); v = np.cross(t, u); r = w / H.px
        P = [a - t * r + (u * math.cos(q) + v * math.sin(q)) * r for q in np.linspace(0, 2 * math.pi, 5, endpoint=False)] + [b]
        for sd in (1, -1):
            V, F = hull(P if sd > 0 else [H.flip(p) for p in P]); w_ = {n: np.full(len(V), g) for n, g in (share or {bone: 1.0}).items()}
            tint(k, f"{name}{i}{sd}", (V, F), np.tile(srgb(C["tooth"]), (len(V), 1)), bone, share=lambda P, w_=w_: w_, surface="shell")


def eye(u, v):
    c = np.tile(srgb(C["eye"]), (len(u), 1)); c[(v < -0.35) | (np.hypot(u, v) > 0.84)] = srgb("#D9B24A"); c[np.hypot(u + 0.2, v + 0.02) < 0.3] = srgb("#FFFCEA")
    return c


# a round eye under a brow that slopes down toward the bill
GLARE = [(-1.0, -0.12), (-0.5, 0.08), (0.0, 0.3), (0.5, 0.52), (0.86, 0.6), (1.0, 0.1), (0.86, -0.5), (0.5, -0.87), (0.0, -1.0), (-0.5, -0.87), (-0.86, -0.5)]


JAW = {"jaw": 0.3, "head": 0.7}


def add_head(k):
    # the upper jaw and skull, then the lower jaw: each section's top and bottom in the picture and half its width
    k.add("skull", H.form([(92, 384, 97, 408, 26), (112, 366, 124, 404, 37), (148, 336, 162, 397, 41), (188, 300, 210, 388, 44), (226, 262, 262, 380, 54), (276, 236, 318, 376, 66), (326, 214, 366, 380, 74), (380, 196, 410, 366, 78)], sq=2.2, seg=26), C["face"], "head")
    k.add("mandible", H.form([(141, 466, 146, 492, 25), (166, 460, 180, 494, 34), (208, 437, 224, 480, 40), (250, 406, 272, 452, 46), (292, 370, 322, 420, 56), (338, 344, 372, 392, 62)], sq=2.2, seg=26), C["jaw"], "jaw")
    for sd in (1, -1):
        P = [H.at(x, y, d) for x, y, d in ((214, 306, 0.026), (240, 290, 0.037), (268, 278, 0.043), (300, 276, 0.043))]
        k.add(f"brow{sd}", tube(P if sd > 0 else [H.flip(p) for p in P], [0.006, 0.0115, 0.0125, 0.007], seg=10), C["face"], "head")
        p = H.at(262, 306, 0.027); k.add(f"socket{sd}", ell(p if sd > 0 else H.flip(p), (0.016, 0.026, 0.017)), C["face"], "head")
        p = H.at(338, 318, 0.034); k.add(f"cheek{sd}", ell(p if sd > 0 else H.flip(p), (0.022, 0.034, 0.036)), C["face"], "head")
    # the crown's dark, with a torn edge
    top = [(90, 380), (140, 345), (186, 322), (212, 325), (240, 318), (262, 326), (288, 318), (300, 300), (312, 282), (330, 285), (345, 262), (366, 268), (384, 240), (420, 250)]
    return top


def pike(src, out):
    k = Kit(src, coat="scales"); top = add_head(k)
    k.add("nape", CORD.tube(22.3, 23), C["face"], "head")
    tree = surface_of(k, 0.0048, 4)
    crown = H.under(tree, top); k.paint(lambda P: 1 - crown(P, 0.003), C["back"], on=["skull", "nape", "brow", "socket", "cheek"])
    chin = H.under(tree, [(300, 372), (330, 352), (360, 345), (400, 340), (430, 345)]); k.paint(lambda P: chin(P, 0.003), C["jaw"], on=["skull", "nape", "cheek"])
    # gums and the throat behind them
    gum = lambda rows: H.form(rows, sq=2.3, seg=18, per=3)
    k.add("palate", gum([(118, 394, 121, 409, 26), (165, 384, 170, 402, 31), (215, 372, 224, 394, 36), (268, 356, 280, 386, 46), (322, 340, 332, 372, 52)]), C["mouth"], "head", fuse=False, surface="skin")
    S = gum([(158, 456, 164, 474, 23), (206, 430, 214, 452, 31), (248, 398, 258, 424, 37), (290, 364, 302, 392, 46), (326, 340, 340, 366, 52)]); w = {n: np.full(len(S[0]), g) for n, g in JAW.items()}
    tint(k, "tongue", S, np.tile(srgb(C["mouth"]), (len(S[0]), 1)), "jaw", share=lambda P, w=w: w, surface="skin")
    k.add("throat", gum([(262, 378, 272, 402, 34), (300, 352, 312, 392, 48), (340, 336, 352, 376, 58)]), C["deep"], "head", fuse=False, surface="skin")
    teeth(k, "fang", [(108, 402, 0.018, 105, 426, 5.5), (128, 401, 0.022, 124, 424, 5), (150, 397, 0.0245, 147, 426, 6), (173, 393, 0.026, 172, 416, 5), (196, 389, 0.0275, 194, 420, 6), (220, 384, 0.03, 220, 406, 5), (244, 379, 0.033, 243, 402, 5.5), (266, 375, 0.0365, 268, 392, 4.5)], "head")
    teeth(k, "tusk", [(150, 470, 0.0145, 145, 446, 5), (168, 462, 0.02, 162, 432, 6), (190, 450, 0.0225, 184, 424, 5.5), (212, 437, 0.0255, 204, 408, 6), (234, 421, 0.028, 226, 397, 5), (255, 404, 0.0305, 248, 382, 5)], "jaw", share=JAW)
    H.line(k, tree, "lip", [(94, 398), (125, 402), (170, 394), (225, 384), (275, 374), (318, 362), (330, 346)], [2.0, 3.5, 3.5, 4, 4.5, 1.5], C["ink"], "head")
    H.line(k, tree, "nostril", [(136, 377), (143, 372), (151, 374)], [1.5, 4, 1.5], C["ink"], "head")
    H.line(k, tree, "gill", [(368, 262), (392, 286), (400, 318), (388, 348), (362, 376)], [1.0, 3.6, 4.6, 3.6, 1.0], C["ink"], "head")
    # the body
    rope(k, "hide", CORD, [(0, C["back"]), (42, C["dark"]), (68, C["flank"]), (93, C["pale"]), (113, C["belly"])], "body", z=22.7)
    dots(k, "spots", CORD, spots(), C["spot"], "body")
    # its fins, torn like weed
    fin = lambda nm, spec, **kw: ropefin(k, W, nm, CORD, spec, FIN, **{**dict(cut=0.45, valley=0.24), **kw})
    fin("nape1", [(22.6, 366, 128, -0.01), (22.2, 398, 118, 0.0), (21.9, 424, 86, 0.0), (21.5, 454, 120, 0.0), (21.1, 452, 146, 0.0)], cut=0.5, thick=0.012)
    fin("crest1", [(21.2, 540, 78, 0.0), (20.8, 612, 48, 0.0), (20.4, 600, 96, 0.0), (20.1, 640, 122, 0.0), (19.8, 652, 146, 0.0)], cut=(0.2, 0.4, 0.45, 0.4))
    fin("crest2", [(19.8, 768, 122, 0.0), (19.5, 910, 164, 0.0), (19.2, 846, 214, 0.0), (18.9, 862, 264, 0.0), (18.5, 838, 312, 0.0), (18.1, 800, 352, 0.0)], cut=(0.3, 0.4, 0.42, 0.42, 0.4), thick=0.02)
    fin("flankfin", [(16.4, 604, 722, 0.05), (16.6, 640, 690, 0.055), (16.8, 664, 664, 0.05), (17.0, 676, 612, 0.04)], cut=0.4)
    fin("belly1", [(13.5, 532, 975, 0.02), (13.3, 552, 930, 0.02), (13.1, 556, 888, 0.02)], cut=0.4)
    fin("belly2", [(12.9, 742, 972, 0.04), (12.6, 724, 926, 0.04), (12.3, 728, 888, 0.03)], cut=0.42, thick=0.018)
    fin("belly3", [(11.4, 860, 852, 0.02), (11.1, 922, 814, 0.02), (10.8, 868, 802, 0.02)], cut=0.42)
    fin("inner", [(11.8, 690, 692, 0.0), (11.4, 796, 610, 0.0), (11.1, 772, 660, 0.0), (10.8, 790, 690, 0.0)], cut=0.42)
    fin("rear", [(6.6, 796, 368, 0.0), (7.2, 846, 400, 0.0), (7.7, 902, 314, 0.0), (8.1, 936, 398, 0.0), (8.5, 958, 462, 0.0), (8.9, 964, 540, 0.0)], cut=(0.45, 0.4, 0.4, 0.4, 0.4), thick=0.02)
    fin("tailtop", [(1.4, 262, 566, 0.0), (1.8, 238, 540, 0.0), (2.2, 226, 502, 0.0), (2.7, 340, 506, 0.0), (3.1, 392, 516, 0.0)], cut=(0.4, 0.4, 0.45, 0.3))
    fin("taillow", [(2.4, 336, 690, 0.0), (2.9, 346, 640, 0.0), (3.4, 424, 636, 0.0)], cut=0.45)
    P = lambda x, y, d=0.0: W.deep(x, y, -0.27 + d)
    rays = [[P(262, 636), P(200, 652, 0.01), P(130, 690, 0.02), P(76, 752, 0.02)], [P(250, 644), P(190, 690, 0.02), P(150, 730, 0.02), P(120, 790, 0.03)], [P(246, 650), P(200, 740, 0.03), P(140, 830, 0.03), P(52, 876, 0.03)], [P(246, 654), P(226, 760, 0.02), P(190, 840, 0.02), P(134, 902, 0.02)],
            [P(248, 656), P(240, 750, 0.01), P(232, 820, 0.01), P(212, 872, 0.0)], [P(254, 654), P(272, 710, 0.0), P(290, 760, -0.01), P(300, 818, -0.01)], [P(262, 646), P(290, 680, 0.0), P(304, 700, 0.0), P(308, 730, -0.01)]]
    S, c, _ = veil(rays, FIN, cut=(0.35, 0.3, 0.3, 0.42, 0.45, 0.3), valley=0.24, thick=0.02, nq=11); w = CORD.share(np.zeros(len(S[0]))); tint(k, "tailveil", S, c, "tail", share=lambda P, w=w: w, surface="skin")
    for sd, bone in ((1, "finR"), (-1, "finL")):
        L = [[H.at(398, 352, 0.03), H.at(455, 352, 0.05), H.at(538, 368, 0.07)], [H.at(396, 362, 0.03), H.at(460, 380, 0.055), H.at(545, 424, 0.08)], [H.at(392, 370, 0.03), H.at(430, 396, 0.05), H.at(488, 418, 0.068)]]
        S, c, _ = veil([[p if sd > 0 else H.flip(p) for p in r] for r in L], FIN, cut=0.4, valley=0.3, thick=0.015, nq=9); w2 = {bone: np.full(len(S[0]), 0.35), "head": np.full(len(S[0]), 0.65)}
        tint(k, f"pectoral{sd}", S, c, bone, share=lambda P, w2=w2: w2, surface="skin")
    jaw = lambda P, X, bi: X
    def weigh(P, X, bi):
        w = X[:, bi["jaw"]].copy(); X = X.copy(); X[:, bi["jaw"]] = w * JAW["jaw"]; X[:, bi["head"]] += w * JAW["head"]
        return X
    k.weigh = weigh
    build(k, voxel=0.0048, smooth=4, band=0.004, wband=0.02)
    E = H.eyes(k, 258, 306, 0.04, (0.95, 0.24, 0.2))
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.0165, 0.0165), GLARE, eye, C["pale"], C["ink"], rimwide=1.32, shut=1.0, line=0.2, rings=16, segs=48, cut=True))
    k.export(out)


if __name__ == "__main__":
    pike(*args())
