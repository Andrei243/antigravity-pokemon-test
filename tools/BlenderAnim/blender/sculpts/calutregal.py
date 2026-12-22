# Calutregal (Carpathia No. 10132, Water / Fairy) sculpted from nothing on the skeleton and clips of the game's own export
# of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/calutregal.py -- <the export's Calutregal.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10132-Calutregal.jpg) and its brief (CP-dex-3, "132"): Calutmar grown
# into the steed of the sea's court: the head of a proud mare on a tall S of a body, pearl plates down its breast, cream
# behind with scrolls of coral; a rose mane that falls from its throat and streams out before it to sea-green ends; a webbed
# crest from between its ears down its nape, a webbed ear a side, two fins like wings, one at its tail; a crown of small
# shells on its brow, and strings of pearls round the coil of its tail.
#
# It stands on the frames of stiucuta.py (Swim) and calutmar.py (column, plated, webbed): the picture as the front camera
# sees it. Everything on its flanks is on both of them.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, scroll, srgb, inside, smoothstep, unit, spline, outward, sibling, args

y = sibling("calutmar"); s = y.s
Swim, disc, UPZ, EYE = s.Swim, s.disc, s.UPZ, s.EYE
Cord, veil, ramp, mix, tint, tress, build, surface_of, lay_eyes = s.Cord, s.veil, s.ramp, s.mix, s.tint, s.tress, s.build, s.surface_of, s.lay_eyes

PEARL = dict(skin="#FAF1DF", low="#E3CDBE", groove="#B58E84", belly="#FCF6EA", lilac="#ECE5F3", gold="#FBEBC9", rose="#F8D5CB", coral="#F0897A", coral2="#F7A794", hem="#EBD3C6", mint="#8EDFCB", mintlit="#C4F2E5", mintdk="#5CC4AE",
             ink="#3B2A33", lid="#EFD9CB", shell="#EE9280", shell2="#F9D9CB", bead="#F1E6E6", nose="#F6CDBE")
W = Swim(500, 930, 905, -30, off=(0.0, 0.0, 0.114))
PAIRS = [(512, 290, 582, 270), (488, 336, 594, 318), (473, 392, 594, 384), (445, 432, 588, 440), (413, 490, 576, 500), (395, 550, 572, 560), (398, 606, 582, 602), (422, 654, 602, 636), (462, 692, 618, 672), (512, 720, 631, 708), (544, 752, 640, 752), (556, 794, 637, 806), (546, 836, 615, 866),
         (518, 858, 570, 908), (499, 861, 498, 917), (470, 845, 436, 886), (463, 812, 414, 818), (470, 793, 440, 758), (491, 787, 491, 746), (506, 800, 538, 784), (506, 816, 534, 830), (499, 817, 506, 842), (494, 814, 481, 827), (494, 808, 483, 803)]
RINGS = [-0.5, 0.9, 1.75, 2.6, 3.5, 4.4, 5.35, 6.35, 7.4, 8.5, 9.5, 10.4, 11.2, 24.0]


def almond(u, v):
    """A blue iris in a pale eye, its pupil, a glint."""
    c = np.tile(srgb("#FBF8F6"), (len(u), 1)); q = np.hypot((u - 0.12) / 0.56, (v + 0.02) / 0.82); c[q < 1] = srgb("#2F6F8C"); c[(q < 0.84) & (v < 0.25)] = srgb("#5FA9C2"); c[(q < 0.84) & (v >= 0.25)] = srgb("#3F87A3")
    c[np.hypot((u - 0.12) / 0.27, v / 0.42) < 1] = srgb("#17222E"); c[np.hypot((u + 0.08) / 0.17, (v - 0.32) / 0.24) < 1] = srgb("#FFFFFF")
    return c


LASH = s.soft([(-1.0, -0.5), (-0.72, 0.1), (-0.25, 0.62), (0.3, 0.82), (0.75, 0.72), (1.0, 0.5), (0.84, -0.05), (0.45, -0.58), (-0.05, -0.8), (-0.6, -0.76)], 64)


def beads(k, name, P, r, colour, bone, share=None):
    """Pearls along a line of places, each a little out of the skin."""
    for i, (p, n) in enumerate(P):
        V, F = ell(p + n * r * 0.55, (r, r, r), sub=2); t = np.clip((V[:, 2] - p[2]) / r * 0.5 + 0.5, 0, 1); tint(k, f"{name}{i}", (V, F), ramp(t, [(0, "#C9B4BB"), (0.5, colour), (1, "#FFFBF7")]), bone, share=share, surface="shell")


def strung(W, tree, path, gap, side):
    """Even places along a line of the picture, on the skin."""
    L = spline([(x, z, 0) for x, z in path], per=12); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); n = max(int(round(d[-1] / gap)), 2)
    P = [W.cast(tree, *[float(np.interp(q, d, L[:, i])) for i in (0, 1)], side=side) for q in np.linspace(0, d[-1], n + 1)]
    return [(p, m) for p, m in P if p is not None]


def queen(src, out):
    c = PEARL; k = Kit(src, coat="scales"); H = W.turned(470, 262, 0.0, -22)
    cord = y.column(W, PAIRS, [(0.9, "head"), (3.0, "body"), (8.0, "body"), (11.0, "tail")])
    on = lambda V: cord.share(cord.k[cord.near(np.asarray(V))[0]])
    # ---- the head
    k.add("skull", H.form([(334, 350, 352, 377, 15), (344, 330, 380, 374, 21), (366, 300, 402, 354, 22), (384, 264, 432, 338, 30), (396, 230, 468, 322, 42), (424, 206, 502, 306, 48), (468, 200, 518, 280, 43), (502, 214, 524, 252, 28)], sq=2.05, seg=26, per=6), c["skin"], "head")
    k.add("poll", tube([W.at(500, 262), W.at(534, 292)], [0.058, 0.06], seg=20), c["skin"], "head")
    for sd in (1, -1):
        g = lambda P: P if sd > 0 else [H.flip(p) for p in P]
        k.add(f"cheek{sd}", ell(g([H.at(478, 284, 0.03)])[0], (0.028, 0.036, 0.036)), c["skin"], "head")
        k.add(f"nose{sd}", ell(g([H.at(354, 352, 0.013)])[0], (0.013, 0.016, 0.015)), c["skin"], "head")
        k.add(f"brow{sd}", tube(g([H.at(a, b, d) for a, b, d in ((420, 252, 0.034), (444, 240, 0.043), (470, 243, 0.046))]), [0.005, 0.009, 0.006], seg=9), c["skin"], "head")
        # the ears of a horse, rose inside
        E = g([H.at(a, b, d) for a, b, d in ((482, 210, 0.038), (491, 176, 0.052), (507, 140, 0.064), (524, 104, 0.072))]); f = H.way((0.75, 0.62, 0.1), sd)
        V, t, w = tress(E, [0.011, 0.0235, 0.019, 0.0015], f, 0.5, seg=14); tint(k, f"ear{sd}", V, ramp(t, [(0, c["skin"]), (1, c["skin"])]), "earR" if sd > 0 else "earL", surface="skin")
        V, t, w = tress([p + f * 0.0085 for p in E], [0.004, 0.0135, 0.0105, 0.001], f, 0.45, seg=12); tint(k, f"earin{sd}", V, ramp(t, [(0, c["coral2"]), (0.6, c["rose"]), (1, c["rose"])]), "earR" if sd > 0 else "earL", surface="skin")
    tree = surface_of(k, 0.0062, 4)
    muz = H.at(338, 366); k.paint(lambda P: 0.8 * smoothstep(0.085, 0.03, np.linalg.norm(P - muz, axis=1)), c["nose"])
    H.patch(k, tree, "blaze", [(396, 216), (414, 212), (434, 216), (422, 230), (404, 252), (398, 236)], c["coral2"], "head", rings=3, n=24, lift=0.0026)
    H.bar(k, tree, "tear", [(406, 306, 1.5), (418, 288, 4.5), (430, 274, 4)], c["coral2"], "head", lift=0.0026)
    H.bar(k, tree, "blush1", [(452, 292, 1.5), (470, 284, 3.6), (486, 272, 1.5)], c["coral2"], "head", lift=0.0026)
    H.bar(k, tree, "blush2", [(462, 302, 1.2), (478, 296, 3.0), (490, 288, 1.2)], c["coral2"], "head", lift=0.0026)
    H.bar(k, tree, "lash", [(414, 266, 1.6), (428, 252, 3.6), (446, 245, 4.6), (464, 246, 4.4), (482, 240, 1.0)], c["ink"], "head", lift=0.0055)
    H.line(k, tree, "nostril", [(350, 354), (356, 347), (362, 352)], [2, 5, 2], "#9A5A55", "head")
    H.line(k, tree, "mouth", [(339, 370), (352, 368), (366, 366), (374, 360)], [1.5, 2.8, 2.8, 1.0], "#A5655E", "head")
    # ---- the body: pearl plates before, cream behind, smooth rings down the tail
    edge = lambda q: float(np.interp(q, [0, 9.5, 11, 12.2, 13], [104, 106, 122, 155, 185]))
    wide = lambda q: float(np.interp(q, [0, 2, 5, 9, 12, 23], [0.80, 0.76, 0.72, 0.8, 0.95, 0.95]))
    def look(q, A, f):
        i, _ = y.phase(q, RINGS); e = edge(q); u = np.clip((A - e) / (180 - e + 1e-6), 0, 1)
        front = ramp(u + 0.16 * math.sin(2.4 * i) + 0.2 * f, [(0, c["rose"]), (0.22, c["belly"]), (0.5, c["lilac"]), (0.72, c["belly"]), (0.95, c["gold"]), (1.2, c["belly"])])
        front = mix(front, c["low"], np.full(len(A), 0.55 * float(smoothstep(0.7, 1.0, f)))); back = ramp(A / 180, [(0, c["skin"]), (0.3, c["skin"]), (0.62, c["low"])]) if q < 10.5 else ramp(A / 180, [(0, c["skin"]), (0.55, c["skin"]), (1, c["low"])])
        m = smoothstep(e - 0.5, e + 0.5, A); C = back * (1 - m[:, None]) + front * m[:, None]
        g = float(smoothstep(0.1, 0.03, f) + smoothstep(0.94, 0.985, f)) * (q < 11.2); C = mix(C, c["groove"], m * min(g, 1) * 0.9)
        return mix(C, c["groove"], 0.85 * np.exp(-((A - e + 5) / 3.0) ** 2) * (e < 165))
    y.plated(k, "hide", cord, RINGS, look, wide, "body", flare=0.03, edge=edge, ridge=0.03, rib=0.03)
    hide = k.parts[-1]; skin = BVHTree.FromPolygons(np.asarray(hide["V"]).tolist(), [list(f) for f in hide["F"]])
    for i, path in enumerate(([(588, 296, 2), (574, 322, 6), (563, 352, 8), (564, 380, 8), (580, 392, 5), (588, 380, 2)], [(590, 430, 2), (572, 458, 8), (540, 480, 9), (510, 502, 8), (496, 534, 8), (498, 572, 9), (522, 604, 10), (552, 632, 11), (572, 662, 9), (570, 688, 6), (582, 698, 2)],
                              [(596, 610, 2), (604, 640, 6), (616, 668, 7), (626, 700, 2)], [(584, 748, 2), (604, 762, 6), (612, 790, 7), (604, 818, 2)], [(556, 858, 2), (560, 880, 6), (548, 898, 7), (530, 900, 2)], [(478, 902, 2), (460, 892, 6), (446, 874, 6), (440, 860, 2)], [(424, 836, 2), (432, 812, 6), (428, 790, 6), (442, 768, 2)])):
        W.bar(k, skin, f"scroll{i}", path, c["coral"], "body", share=on, lift=0.0032, per=8, surface="scales")
    r = 0.0085
    for i, path in enumerate(([(470, 743), (490, 756), (500, 772), (498, 790)], [(414, 868), (420, 844), (440, 830), (466, 824)], [(488, 860), (492, 884), (508, 906), (540, 918)], [(546, 838), (572, 850), (604, 852), (634, 832)], [(556, 794), (590, 790), (618, 768), (638, 724)])):
        for sd in (1, -1): beads(k, f"pearl{i}{sd}", strung(W, skin, path, 2 * r * 905 * 0.98, sd), r, c["bead"], "tail", share=on)
    # ---- the mane: long locks from its throat, rose to sea-green
    tones = [(0, c["coral"]), (0.28, "#F39584"), (0.5, c["coral2"]), (0.64, c["hem"]), (0.78, c["mint"]), (1, c["mintdk"])]
    hang = lambda V: {"head": np.full(len(V), 0.35), "body": np.full(len(V), 0.65)}
    LOCKS = [(0.0, (15, 17, 13, 9, 6, 1), [(472, 326), (418, 388), (345, 416), (294, 432), (274, 462), (272, 494)]), (0.02, (18, 24, 20, 15, 11, 7, 1), [(474, 332), (412, 408), (334, 446), (276, 478), (250, 532), (256, 582), (282, 612)]),
             (0.045, (20, 30, 31, 27, 24, 19, 12, 1), [(478, 340), (428, 424), (356, 482), (306, 548), (292, 622), (322, 682), (362, 724), (368, 774)]), (0.03, (18, 27, 27, 22, 17, 11, 1), [(480, 348), (446, 432), (398, 496), (366, 560), (370, 622), (404, 664), (419, 714)]),
             (0.055, (8, 11, 12, 10, 7, 1), [(480, 342), (438, 412), (388, 462), (346, 520), (330, 584), (338, 632)]), (0.05, (8, 11, 11, 8, 5, 1), [(482, 350), (454, 424), (418, 484), (392, 540), (384, 596), (398, 636)]), (0.03, (7, 9, 9, 7, 4, 1), [(474, 332), (404, 396), (336, 428), (290, 462), (268, 512), (274, 556)]),
             (-0.02, (18, 24, 22, 17, 11, 1), [(478, 344), (438, 424), (384, 486), (344, 552), (338, 616), (352, 664)]), (-0.05, (16, 22, 18, 13, 8, 1), [(474, 336), (414, 398), (352, 440), (318, 494), (314, 552), (330, 596)])]
    for i, (sd, rad, path) in enumerate(LOCKS):
        n = len(path); P = [W.at(a, b, sd * min(j / 2, 1) + 0.0) for j, (a, b) in enumerate(path)]
        V, t, w = tress(P, [q * 1.12 / 905 for q in rad], EYE, 0.36, seg=12, per=6); C = mix(mix(ramp(t, tones), "#D96F62", 0.5 * smoothstep(-0.55, -0.95, w) * smoothstep(0.8, 0.5, t)), "#FCC9B8" if sd >= 0 else c["coral"], 0.6 * np.exp(-((w - 0.35) / 0.3) ** 2) * smoothstep(0.05, 0.3, t) * smoothstep(0.75, 0.5, t))
        tint(k, f"lock{i}", V, C, "body", share=hang, surface="skin")
    # ---- crest, ears, wings, tail
    web = (c["coral"], "#F6A08E", c["hem"], c["coral"]); rib = (c["mint"], c["mintlit"]); wb = lambda *a, **q: y.webbed(k, W, *a, **{**dict(cut=0.24, thick=0.012), **q})
    crest = [[(442, 198), (430, 146), (441, 100)], [(462, 196), (474, 118), (519, 74)], [(496, 200), (554, 116), (636, 97)], [(516, 226), (612, 168), (722, 188)], [(540, 262), (642, 244), (727, 308)], [(572, 290), (640, 318), (669, 394)], [(584, 328), (620, 372), (622, 437)], [(588, 380), (600, 420), (590, 452)]]
    wb("crest", [[(a, b, 0) for a, b in q] for q in crest], web, rib, "head", r=[0.007, 0.0085, 0.0095, 0.0095, 0.009, 0.0085, 0.0075, 0.002], cut=(0.35, 0.22, 0.24, 0.26, 0.28, 0.3, 0.25), at=H, nq=11)
    wb("earfin", [[(500, 246, 0.05), (540, 206, 0.07), (588, 153, 0.09)], [(506, 254, 0.05), (548, 228, 0.072), (593, 212, 0.09)], [(508, 262, 0.05), (548, 252, 0.07), (584, 250, 0.086)], [(504, 270, 0.048), (536, 276, 0.066), (564, 286, 0.08)]], web, rib, "head", pair="head", r=0.006, cut=0.2, thick=0.009, at=H)
    wing = [[(536, 552, 0.066), (590, 482, 0.095), (690, 398, 0.13), (839, 310, 0.165)], [(540, 556, 0.066), (620, 506, 0.095), (706, 458, 0.125), (782, 424, 0.145)], [(542, 560, 0.066), (640, 546, 0.1), (750, 532, 0.135)], [(542, 566, 0.066), (630, 584, 0.095), (712, 602, 0.12)], [(540, 572, 0.066), (606, 624, 0.085), (694, 663, 0.105)]]
    wb("wing", wing, web, rib, "finR", pair="finL", r=[0.0115, 0.006, 0.009, 0.0085, 0.008], cut=(0.12, 0.14, 0.2, 0.22), thick=0.013, nq=12)
    low = [[(612, 664, 0), (668, 688, 0), (722, 743, 0)], [(622, 700, 0), (668, 744, 0), (692, 831, 0)], [(630, 742, 0), (646, 772, 0), (652, 804, 0)]]
    wb("tailfin", [[(a, b, 0.0) for a, b, _ in q] for q in low], web, rib, "body", r=[0.008, 0.008, 0.004], cut=(0.26, 0.2), share=on)
    # ---- the crown
    F = H.way((0.55, 0.8, 0.12)); rt = unit(*np.cross(F, UPZ)); up = unit(*np.cross(rt, F))
    def cockle(name, p, size, lean=0.0):
        rays = []
        for a in np.linspace(-78, 78, 7):
            q = math.radians(a + lean); d = up * math.cos(q) - rt * math.sin(q); rays.append([p, p + d * size * 0.5 + F * size * 0.34, p + d * size * (1.0 - 0.1 * abs(a) / 78) + F * size * 0.1])
        V, C, x = veil(rays, (c["shell2"], c["shell"], c["shell"], c["shell2"]), cut=0.025, valley=None, thick=size * 0.36, nq=8, fold=0.0); tint(k, name, V, C, "head", surface="shell")
    cockle("cockle", H.at(418, 210, 0.012), 0.062)
    for i, (path, sd, rr) in enumerate(((((392, 212), (380, 194), (368, 174)), 0.0, 13), (((452, 208), (462, 186), (472, 158)), 0.03, 14), (((436, 208), (440, 196), (446, 178)), 0.026, 9))):
        V, t, _ = tress([H.at(a, b, sd) for a, b in path], [rr / 905, rr * 0.7 / 905, 0.0015], None, 1.0, seg=12, per=8); tint(k, f"cone{i}", V, mix(ramp(t, [(0, c["shell2"]), (1, c["shell2"])]), c["shell"], 0.5 + 0.5 * np.sin(t * 2 * math.pi * 3.5)), "head", surface="shell")
    k.add("snail", outward(scroll(H.at(482, 200, 0.045), H.way((0.9, 0.42, 0.1)), UPZ, 0.002, 0.0145, 1.6, (0.0045, 0.0072), hand=-1)), c["shell"], "head", fuse=False, surface="shell")
    for sd in (1, -1): beads(k, f"crownbead{sd}", strung(H, tree, [(392, 220), (420, 216), (452, 214), (484, 216)] if sd > 0 else [(452, 214), (484, 216)], 15, sd), 0.0078, c["bead"], "head")
    build(k, voxel=0.0062, smooth=4, band=0.01, wband=0.02)
    E = H.eyes(k, 444, 263, 0.045, (0.92, 0.38, 0.08), reach=0.0024)
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.0285, 0.0215), LASH, almond, c["lid"], c["ink"], rimwide=1.17, shut=1.0, line=0.2, rings=24, segs=96, cut=True))
    k.export(out)


if __name__ == "__main__":
    queen(*args())
