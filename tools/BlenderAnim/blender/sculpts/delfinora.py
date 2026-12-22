# Delfinora (Carpathia No. 10130, Water / Psychic) sculpted from nothing on the skeleton and clips of the game's own export
# of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/delfinora.py -- <the export's Delfinora.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10130-Delfinora.jpg) and its brief (CP-dex-3, "130"): a dolphin at
# the top of its leap, one curve from a smiling beak over a round back down to a tail that hangs straight and opens into a
# gown: long sashes of teal, gold and silver that stream forward under it, one down and one behind; deep sea blue over a
# cream belly, an hourglass of gold in silver on each flank with a few sparks round it, a crescent of light on its brow, a
# back fin that sweeps off and curls at its end, long flippers trimmed with silver. The rings of light drawn round its head
# are an effect, and would cover its face: they are left out.
#
# It stands on the frame of stiucuta.py (Swim: the picture as the front camera sees it) and calutmar.py's column.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, sheet, scroll, srgb, inside, smoothstep, unit, spline, outward, sibling, args

s = sibling("stiucuta"); column = sibling("calutmar").column; finely = sibling("proteu").finely
Swim, flesh, soft, UPZ, EYE, K = s.Swim, s.flesh, s.soft, s.UPZ, s.EYE, s.K
ramp, mix, tint, tress, build, surface_of, lay_eyes = s.ramp, s.mix, s.tint, s.tress, s.build, s.surface_of, s.lay_eyes

C = dict(blue="#2D6D8A", deep="#1F4F66", lite="#3E85A0", belly="#F3EDD2", low="#D3C9A8", gold="#FAE468", silver="#B4BDC3", silverlow="#8E989F", moon="#F3F2A6", teal="#357485", teallit="#5399A8", tealdk="#265F70", golddk="#D9BA42", ink="#142733")
W = Swim(560, 945, 941, -30, off=(0.0, 0.0, 0.109))
PAIRS = [(368, 366, 398, 161), (410, 392, 482, 178), (462, 414, 588, 232), (520, 448, 655, 303), (574, 494, 700, 380), (606, 540, 723, 465), (627, 588, 726, 545), (636, 640, 712, 625), (636, 688, 688, 682), (634, 724, 670, 720)]


def look(u, v):
    """A calm eye: white at its corners, a slate-blue iris, its pupil, a glint."""
    c = np.tile(srgb("#F4F7F7"), (len(u), 1)); q = np.hypot((u + 0.04) / 0.56, (v - 0.02) / 0.94); c[q < 1] = srgb("#2B4654"); c[(q < 0.84) & (v < 0.3)] = srgb("#6E93A3")
    c[np.hypot((u + 0.04) / 0.28, v / 0.5) < 1] = srgb("#0F1C24"); c[np.hypot((u + 0.26) / 0.17, (v - 0.32) / 0.26) < 1] = srgb("#FFFFFF")
    return c


CALM = soft([(-1.0, -0.42), (-0.6, 0.22), (0.0, 0.6), (0.55, 0.7), (1.0, 0.5), (0.86, -0.12), (0.4, -0.62), (-0.1, -0.78), (-0.62, -0.72)], 64)


def sash(k, name, lines, tones, share, thick=0.011, nu=46, sway=0.013, waves=2.4, seed=0.0):
    """Cloth of a few long strips side by side: lines, the seams between them, each (x, y, how far toward the camera) places of
    the picture from its root; tones: a strip's colours (lit, in its folds). It waves across the view as it runs."""
    L = []; g = np.linspace(0, 1, 41); far = [np.linalg.norm(W.deep(*a[len(a) // 2]) - W.deep(*b[len(b) // 2])) for a, b in zip(lines, lines[1:])]; amp = min(1.0, float(np.mean(far)) / 0.027)
    for i, q in enumerate(lines):
        q = spline([W.deep(*p) for p in q], n=41); t = np.gradient(q, axis=0); o = np.cross(K, t / np.linalg.norm(t, axis=1)[:, None]); rim = i in (0, len(lines) - 1)
        L.append(q + o * (amp * (0.0085 if rim else 0.005) * smoothstep(0.12, 0.4, g) * smoothstep(1.02, 0.86, g) * np.sin(2 * math.pi * (waves * 1.7 * g ** 1.15) + seed * 2 + 1.1 * i))[:, None])
    for i, (lit, low) in enumerate(tones):
        a, b = L[i], L[i + 1]
        def at(u, v):
            g = u * 40; run = lambda q: np.stack([np.interp(g, np.arange(41), q[:, j]) for j in range(3)], -1)
            w = np.sin(2 * math.pi * waves * u + seed + 0.9 * (i + v)) * sway * smoothstep(0.05, 0.4, u) + 0.35 * sway * np.cos(math.pi * v * 2) * smoothstep(0.02, 0.3, u)
            return run(a) + (run(b) - run(a)) * v[..., None] + K * w[..., None]
        S = outward(sheet(at, nu, 6, thick)); n = nu * 6; u = np.repeat(np.linspace(0, 1, nu), 6); v = np.tile(np.linspace(0, 1, 6), nu)
        fold = 0.5 + 0.5 * np.sin(2 * math.pi * waves * u + seed + 0.9 * (i + v) + 0.8); edge = np.exp(-(np.minimum(v, 1 - v) / 0.09) ** 2)
        c = mix(mix(np.tile(srgb(lit), (n, 1)), low, 0.55 * fold), low, 0.55 * edge); tint(k, f"{name}{i}", S, np.vstack([c, c]), "flukes", share=share, surface="skin")


def dolphin(src, out):
    c = C; k = Kit(src, coat="skin")
    cord = column(W, PAIRS, [(0.2, "head"), (1.6, "body"), (4.6, "body"), (6.6, "tail"), (9.0, "tail")], slim=0.96)
    wide = lambda q: float(np.interp(q, [0, 2, 5, 9], [0.84, 0.84, 0.8, 0.72]))
    k.add("trunk", flesh(cord, 0.55, 9, wide), c["blue"], "body")
    k.add("melon", W.form([(203, 291, 207, 325, 13), (222, 276, 234, 331, 21), (243, 264, 266, 332, 27), (257, 224, 302, 336, 50), (284, 188, 334, 350, 66), (326, 167, 364, 368, 77), (376, 160, 396, 384, 83), (440, 176, 446, 394, 78)], sq=2.05, seg=28), c["blue"], "head")
    for sd in (1, -1):
        g = lambda P: P if sd > 0 else [W.flip(p) for p in P]
        k.add(f"cheek{sd}", ell(g([W.at(350, 294, 0.052)])[0], (0.032, 0.046, 0.03)), c["blue"], "head")
        k.add(f"brow{sd}", tube(g([W.at(a, b, d) for a, b, d in ((312, 262, 0.05), (336, 246, 0.066), (364, 252, 0.076))]), [0.007, 0.0105, 0.007], seg=9), c["blue"], "head")
    k.paint(lambda P: 0.75 * smoothstep(70, 20, np.abs(cord.near(P)[1])) * smoothstep(0.4, 1.6, cord.k[cord.near(P)[0]]), c["deep"])
    k.paint(W.region([(230, 262), (262, 200), (330, 158), (420, 158), (420, 215), (340, 232), (270, 262)], edge=26), c["lite"])
    belly = [(190, 311), (225, 314), (262, 309), (300, 298), (330, 288), (352, 287), (382, 304), (420, 338), (470, 358), (530, 392), (584, 434), (626, 492), (650, 552), (662, 612), (655, 662), (640, 712), (600, 720), (560, 600), (470, 480), (330, 400), (180, 360)]
    k.paint(W.region(belly, edge=4.5), c["belly"]); k.paint(lambda P: 0.7 * W.region([(190, 324), (262, 326), (330, 334), (400, 372), (470, 402), (540, 440), (596, 496), (628, 560), (640, 640), (634, 720), (560, 640), (470, 500), (330, 420), (180, 380)], edge=7)(P), c["low"])
    tree = surface_of(k, 0.0053, 4); on = lambda V: cord.share(cord.k[cord.near(np.asarray(V))[0]])
    lay = lambda nm, O, col, lift, **q: W.patch(k, tree, nm, O, col, "body", share=on, lift=lift, sink=0.003, **q)
    lay("silverA", [(480, 260), (530, 261), (580, 282), (608, 320), (624, 358), (634, 386), (614, 404), (592, 386), (552, 362), (516, 324), (496, 292)], c["silver"], 0.0032, rings=6, n=48)
    lay("silverB", [(602, 372), (626, 364), (662, 384), (690, 420), (699, 456), (694, 526), (668, 497), (634, 464), (613, 426), (600, 396)], c["silver"], 0.0034, rings=6, n=48)
    lay("goldA", [(506, 272), (546, 279), (582, 308), (602, 346), (616, 380), (606, 390), (572, 356), (538, 332), (518, 302)], c["gold"], 0.0062, rings=5, n=40)
    lay("goldB", [(608, 378), (622, 378), (644, 398), (672, 430), (683, 488), (650, 464), (626, 430), (612, 400)], c["gold"], 0.0064, rings=5, n=40)
    ring = lambda x, y, r: [(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)]
    for i, (x, y, r, col) in enumerate(((637, 353, 8, "gold"), (633, 326, 5.5, "gold"), (654, 336, 5.5, "gold"), (593, 398, 8, "gold"), (574, 396, 5.5, "gold"), (590, 416, 5, "gold"), (459, 254, 6.5, "silver"), (482, 243, 6, "silver"), (474, 280, 6.5, "silver"), (676, 526, 7, "silver"), (706, 500, 5.5, "silver"), (692, 546, 5.5, "silver"))):
        lay(f"spark{i}", ring(x, y, r), c[col], 0.0034, rings=2, n=16)
    W.bar(k, tree, "moon", [(304, 201, 0.7), (288, 208, 3.2), (279, 223, 5.8), (284, 240, 8.0), (301, 249, 8.6), (319, 242, 6.8), (330, 223, 3.6), (328, 202, 0.7)], c["moon"], "head", lift=0.005, sides=(1,), per=7)
    k.parts[-1]["glow"] = c["moon"]
    W.line(k, tree, "smile", [(199, 309), (228, 313), (262, 309), (298, 297), (322, 288), (336, 280)], [2.0, 3.2, 3.2, 3.2, 3.4, 1.2], c["ink"], "head")
    W.bar(k, tree, "lash", [(318, 256, 0.6), (332, 246, 1.9), (348, 243, 2.3), (364, 247, 1.8), (374, 251, 0.6)], c["ink"], "head", lift=0.0078)
    # ---- fins
    f = [W.at(x, y) for x, y in ((606, 268), (642, 228), (690, 220), (728, 242), (757, 266), (784, 263), (793, 240), (780, 223), (766, 231))]
    V, t, w = tress(f, [q / 941 for q in (58, 46, 29, 20, 15, 11.5, 9, 6.5, 3)], W.N, 0.36, seg=18, per=6); low = V[0] @ UPZ; line = spline(f, per=6); j = ((V[0][:, None] - line[None]) ** 2).sum(2).argmin(1)
    side = np.sign(np.array([np.cross(np.gradient(line, axis=0)[a], W.N) @ (p - line[a]) for a, p in zip(j, V[0])])); down = np.abs(w) * (side > 0)
    tint(k, "backfin", V, mix(mix(ramp(t, [(0, c["blue"]), (0.5, c["blue"]), (1, c["lite"])]), c["silver"], smoothstep(0.42, 0.56, down) * smoothstep(0.16, 0.3, t)), c["silver"], np.zeros(len(t))), "dorsal", surface="skin")
    for sd, bone in ((1, "finR"), (-1, "finL")):
        g = lambda P: P if sd > 0 else [W.flip(p) for p in P]; ax = W.way((0.86, 0.4, -0.2), sd)
        P = g([W.at(*p) for p in ((436, 330, 0.066), (462, 392, 0.092), (500, 458, 0.118), (544, 516, 0.142), (590, 557, 0.158))])
        V, t, w = tress(P, [q / 941 for q in (36, 44, 37, 24, 3)], ax, 0.34, seg=18, per=6); tint(k, f"flipper{sd}", V, mix(ramp(t, [(0, c["blue"]), (0.6, c["blue"]), (1, c["deep"])]), c["lite"], 0.5 * np.exp(-((w + 0.1) / 0.35) ** 2) * smoothstep(0.1, 0.35, t) * smoothstep(0.9, 0.6, t)), bone, surface="skin")
        E = g([W.at(*p) for p in ((512, 398, 0.108), (534, 436, 0.124), (558, 480, 0.142), (580, 526, 0.156), (594, 560, 0.162))]); V, t, _ = tress(E, [0.003, 0.0085, 0.0085, 0.006, 0.001], None, 1.0, seg=9, per=5); tint(k, f"trim{sd}", V, np.tile(srgb(c["silver"]), (len(t), 1)), bone, surface="skin")
        k.add(f"curl{sd}", outward(scroll(g([W.at(516, 420, 0.124)])[0], ax, UPZ, 0.003, 0.0145, 1.15, (0.0045, 0.0065), hand=sd)), c["silver"], bone, fuse=False, surface="skin")
    # ---- the gown of its tail
    e0 = (cord.at(8.6)[0] - W.o) @ K; near = lambda P, d=0.0: [(x, z, e0 + e + d) for x, z, e in P]
    root = cord.at(8.4)[0]
    def hang(V):
        q = np.linalg.norm(np.asarray(V) - root, axis=1); b = 0.55 * smoothstep(0.08, 0.42, q); fl = (1 - b) * smoothstep(-0.02, 0.1, q) * 0.75; return {"flukes": fl, "body": b, "tail": 1 - b - fl}
    T, G, S = (c["teallit"], c["teal"]), (c["gold"], c["golddk"]), (c["silver"], c["silverlow"]); D = (c["teal"], c["tealdk"])
    A = [[(652, 664, 0), (590, 700, 0.03), (500, 700, 0.07), (425, 668, 0.09), (345, 690, 0.1), (262, 742, 0.1)], [(652, 676, 0), (590, 722, 0.03), (505, 728, 0.07), (430, 696, 0.09), (358, 708, 0.1), (272, 748, 0.1)], [(653, 688, 0), (590, 744, 0.03), (505, 760, 0.07), (432, 734, 0.09), (376, 724, 0.1), (346, 762, 0.1)],
         [(654, 698, 0), (592, 766, 0.03), (508, 790, 0.07), (436, 772, 0.09), (384, 768, 0.1), (330, 800, 0.1)], [(655, 706, 0), (596, 786, 0.03), (520, 818, 0.065), (456, 800, 0.085), (396, 794, 0.09), (338, 806, 0.1)]]
    sash(k, "sashA", [near(q) for q in A], [T, G, S, T], hang, seed=0.4)
    B_ = [[(656, 690, -0.01), (624, 780, -0.01), (560, 840, 0.0), (480, 850, 0.02), (410, 852, 0.03), (362, 870, 0.04)], [(660, 696, -0.01), (634, 796, -0.01), (572, 862, 0.0), (488, 872, 0.02), (405, 868, 0.03), (330, 888, 0.04)], [(664, 702, -0.01), (644, 812, -0.01), (584, 886, 0.0), (496, 900, 0.02), (390, 892, 0.03), (268, 866, 0.045)],
          [(668, 706, -0.01), (656, 830, -0.01), (598, 912, 0.0), (505, 934, 0.02), (400, 922, 0.035), (300, 898, 0.045), (252, 850, 0.05)]]
    sash(k, "sashB", [near(q, -0.03) for q in B_], [S, G, T], hang, seed=1.7)
    E = [[(650, 700, 0), (640, 770, 0.02), (654, 830, 0.03), (626, 876, 0.04), (606, 942, 0.04)], [(660, 700, 0), (662, 770, 0.02), (676, 830, 0.03), (650, 878, 0.04), (609, 946, 0.04)], [(672, 698, 0), (690, 770, 0.02), (700, 830, 0.03), (672, 884, 0.04), (612, 949, 0.04)]]
    sash(k, "sashC", [near(q, 0.03) for q in E], [G, T], hang, seed=2.6, waves=1.8)
    F = [[(690, 640, 0), (706, 690, -0.02), (744, 742, -0.04), (722, 800, -0.05), (762, 829, -0.05)], [(692, 632, 0), (716, 684, -0.02), (756, 738, -0.04), (738, 790, -0.05), (764, 827, -0.05)], [(694, 624, 0), (726, 676, -0.02), (770, 734, -0.04), (758, 790, -0.05), (768, 826, -0.05)]]
    sash(k, "sashD", [near(q, -0.02) for q in F], [G, T], hang, seed=0.0, waves=1.5)
    G_ = [[(630, 566, 0), (590, 604, 0.02), (556, 632, 0.03), (520, 664, 0.04)], [(634, 588, 0), (600, 626, 0.02), (566, 652, 0.03), (522, 667, 0.04)], [(638, 612, 0), (612, 654, 0.02), (576, 680, 0.03), (526, 672, 0.04)]]
    sash(k, "sashE", [near(q, 0.02) for q in G_], [T, G], hang, seed=1.0, waves=1.2, thick=0.009)
    for i, (path, d, r) in enumerate((([(318, 726), (284, 746), (258, 750), (244, 738), (246, 724)], 0.1, 0.0135), ([(290, 892), (262, 868), (252, 846), (262, 832)], 0.02, 0.013), ([(622, 916), (606, 944), (590, 940), (586, 924)], 0.07, 0.0125), ([(744, 812), (762, 830), (752, 842), (738, 836)], -0.07, 0.0115), ([(546, 660), (524, 672), (512, 662), (516, 650)], 0.06, 0.0105))):
        V, t, _ = tress([W.deep(x, y, e0 + d) for x, y in path], [r * 0.1, r * 0.95, r * 0.8, r * 0.45, 0.001][:len(path) - 1] + [0.001], None, 1.0, seg=9, per=5); tint(k, f"sashcurl{i}", V, np.tile(srgb(c["teallit"]), (len(t), 1)), "flukes", share=hang, surface="skin")
    k.weigh = cord.weigh(["body"]); parts = [p for p in k.parts if p["name"].startswith("sash")]
    build(k, voxel=0.0053, smooth=4, band=0.02, wband=0.03)
    for p in parts: finely(p)
    E = W.eyes(k, 344, 266, 0.07, (0.94, 0.3, 0.1), reach=0.0026)
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.0295, 0.0195), CALM, look, c["blue"], c["ink"], rimwide=1.16, shut=1.0, line=0.2, rings=24, segs=96))
    k.export(out)


if __name__ == "__main__":
    dolphin(*args())
