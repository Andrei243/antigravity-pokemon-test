# Fininui (No. 2788 of our own, from Tapu Fini) sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/fininui.py -- <the export's Fininui.glb> <out.glb>
#
# From its drawing: Tapu Fini grown into a sea spirit between the two halves of its shell, each now a great carved mask of wine
# and violet: a frowning face in relief with gold-ringed eyes, a heavy nose, a gold mouth, a teal drop on its brow and bands of
# teal, violet and gold, dark and hollow within. She is slender and violet, darker below, pale lines on breast and thighs, fins
# at the forearms and scrolls at the hips, small horns, finned ears, lit eyes and a mass of teal hair that streams up and back;
# from the shoulders springs the ring of banded feathers (the new feature); her legs run into a tail of long ribbons, indigo,
# teal and violet, that sweeps round to +X and curls; two thin bands of mist wind about it.
# The skeleton: body (0, 0, 0.542), head (0, -0.034, 0.588), armR (0.04, -0.034, 0.565). The export hovers, 0.094 to 0.875.
# plume, Plate and lit_eyes are lelenui.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, unit, spline, smoothstep, outward, sibling, args
le = sibling("lelenui")
Bird, ramp, cutout, Limb = le.Bird, le.ramp, le.cutout, le.Limb
plume, Plate, brush, ring, smooth, scroll_at, lit_eyes, cast_on = le.plume, le.Plate, le.brush, le.ring, le.smooth, le.scroll_at, le.lit_eyes, le.cast_on
tress = sibling("majesthound").tress
smoke = sibling("hexmagistra").smoke

SKIN, SKIN2, DUSK, INDIGO, PALE = "#7566A9", "#52458A", "#372F6E", "#2F3370", "#A99BD6"
TEAL, TEAL2, GOLD, BASE, VIOLET, DARK = "#3E93A8", "#62C6CE", "#C9AE68", "#5A3B70", "#6C5CAC", "#2A2656"
HAIR = [(0, "#2C6A90"), (0.35, "#3E9CB0"), (0.75, "#5CC4C6"), (1, "#7ED8D2")]

SHELLPX = [(200, 28), (165, 55), (150, 110), (125, 170), (85, 220), (72, 280), (75, 350), (65, 430), (72, 560), (80, 610), (110, 650), (125, 700), (165, 790), (185, 870), (225, 930), (260, 1010), (320, 1090), (400, 1180), (450, 1240), (530, 1290), (640, 1345), (740, 1395), (840, 1418), (885, 1415), (905, 1370), (912, 1270), (935, 1130), (965, 1000), (975, 860), (965, 740), (915, 610), (880, 500), (850, 380), (800, 320), (750, 290), (715, 245), (640, 215), (590, 150), (520, 110), (470, 90), (420, 45), (340, 45), (280, 28)]


def add_masks(b):
    p = Plate(b, (0.25, -0.004, 0.462), (0.73, -0.68, 0.0), (520, 723), 0.000312, 0.00029, (0.165, 0.27), 0.062, lean=-0.1)
    p.cut("mask", SHELLPX, 0.0, None, sunk=0.02, tint=lambda x, y: ramp((y - 30) / 1390, [(0, "#8A6480"), (0.5, "#7A5674"), (1, "#694A68")]), fine=0.06)
    c = np.array([520, 723.0]); inner = lambda q: [tuple(c + (np.array(P) - c) * q) for P in SHELLPX]
    p.cut("ground", [tuple(c + (np.array(P) - c) * (0.955, 0.97) - (10, 0)) for P in SHELLPX], 0.0035, None, tint=lambda x, y: ramp((y - 30) / 1390, [(0, "#5C3F7E"), (0.45, BASE), (1, "#4A3268")]), fine=0.055)
    for i, (q, col) in enumerate(((0.93, "#3A3474"), (0.72, "#2F2A62"), (0.48, "#25214E"))):
        p.cut(f"hollow{i}", inner(q), -0.0185 - 0.0022 * i, col, sunk=0.004, fine=0.07)
    n = [0]
    def lay(P, col, h=0.0065, w=None, fine=0.03, surface="shell", m=13):
        p.cut(f"carve{n[0]}", brush(P, w, m) if w else smooth(P, 2), h, col, fine=fine, surface=surface); n[0] += 1
    # The fan of bands over the brow
    lay([(168, 62), (152, 120), (168, 245), (196, 305), (216, 295), (226, 180), (228, 64)], TEAL); lay([(250, 66), (240, 180), (252, 300), (288, 318), (288, 200), (304, 78)], VIOLET)
    lay([(352, 88), (322, 200), (316, 340), (362, 386), (382, 366), (402, 220), (420, 104), (390, 84)], "#7F74C4", 0.012); lay([(112, 200), (138, 290), (160, 410)], VIOLET, w=48)
    for P in ([(238, 66), (228, 180), (226, 292)], [(316, 82), (296, 200), (298, 326)]):
        lay(P, GOLD, 0.0085, w=19, surface="metal", m=9)
    # The drop on the brow
    D = [(246, 338), (206, 372), (192, 460), (216, 560), (320, 645), (346, 560), (342, 460), (310, 390)]; q = np.array([262, 470.0])
    for i, (g, col) in enumerate(((1.0, TEAL), (0.76, GOLD), (0.54, "#4C3E8A"))):
        lay([tuple(q + (np.array(P) - q) * g) for P in D], col, 0.0085 + 0.0025 * i)
    lay(ring((252, 468), (27, 35), 14), TEAL2, 0.0165)
    # Brows, with their dots, and the gold scrolls over them
    lay([(362, 640), (358, 560), (400, 440), (500, 350), (620, 285), (690, 268), (716, 310), (690, 370), (600, 410), (500, 445), (430, 530), (408, 640), (412, 722), (384, 700)], VIOLET, 0.0115)
    lay([(78, 550), (160, 570), (230, 610), (310, 680), (326, 745), (290, 712), (200, 660), (110, 640), (85, 605)], VIOLET, 0.0115)
    for x, y, r in ((622, 345, 20), (530, 390, 17), (456, 448, 15), (404, 530, 13), (98, 588, 16), (146, 600, 15), (205, 630, 13)):
        lay(ring((x, y), (r, r), 10), TEAL2, 0.0145)
    lay([(352, 540), (396, 432), (500, 335), (612, 272), (668, 232)], TEAL, 0.0085, w=30); lay([(366, 478), (430, 388), (520, 318), (568, 250), (545, 190), (482, 184), (455, 228), (490, 262), (512, 236)], GOLD, 0.011, w=26, surface="metal", m=20)
    lay([(80, 482), (140, 532), (220, 585)], GOLD, 0.0085, w=20, surface="metal"); lay([(82, 384), (116, 400), (116, 445), (86, 452)], GOLD, 0.0085, w=20, surface="metal")
    # The eyes, gold rings on dark
    lay([(432, 716), (462, 625), (528, 545), (620, 492), (684, 470), (664, 562), (626, 648), (540, 700)], TEAL, 0.0085); lay([(458, 696), (492, 622), (552, 556), (652, 494), (634, 575), (590, 645), (520, 682)], INDIGO, 0.0112)
    lay(ring((545, 600), (56, 58), 18), GOLD, 0.0142, surface="metal"); lay(ring((543, 600), (34, 36), 14), "#4C9FB4", 0.0168)
    lay([(142, 704), (200, 686), (270, 712), (328, 762), (290, 796), (210, 780)], TEAL, 0.0085); lay([(160, 712), (205, 700), (262, 722), (305, 762), (280, 780), (215, 768)], INDIGO, 0.0112)
    lay(ring((236, 742), (38, 36), 16), GOLD, 0.0142, surface="metal"); lay(ring((235, 741), (22, 21), 12), "#4C9FB4", 0.0168)
    lay([(440, 745), (560, 775), (655, 728), (716, 600)], TEAL, 0.0085, w=36); lay([(420, 800), (570, 822), (700, 760), (762, 620), (800, 510)], VIOLET, 0.0065, w=34)
    lay([(182, 830), (250, 872), (330, 834)], TEAL, 0.0085, w=30)
    # The nose, standing out, its near side lit
    lay([(340, 700), (328, 800), (346, 900), (380, 962), (470, 988), (504, 925), (552, 884), (552, 832), (500, 808), (462, 838), (400, 738)], "#5A4C9A", 0.021, fine=0.025); lay([(346, 722), (344, 810), (380, 905), (432, 950), (456, 900), (420, 800), (384, 736)], "#7E74C2", 0.0245)
    # The cheek's leaf, the gold mouth, the chin's bands
    lay([(882, 606), (842, 690), (776, 765), (768, 836), (802, 868), (832, 765), (892, 690)], TEAL, 0.0085); lay([(872, 632), (812, 740), (788, 842)], GOLD, 0.011, w=23, surface="metal")
    lay([(462, 1112), (470, 1060), (560, 1034), (680, 1028), (762, 1070), (660, 1088), (560, 1106), (500, 1150)], INDIGO, 0.0085)
    lay([(582, 908), (640, 962), (758, 988), (818, 1056), (778, 1112), (640, 1106), (545, 1142), (505, 1218), (440, 1208)], GOLD, 0.011, w=40, surface="metal", m=20); lay([(712, 916), (800, 958), (872, 1032), (902, 1096)], GOLD, 0.0085, w=26, surface="metal")
    lay([(640, 1124), (700, 1222), (800, 1292), (888, 1330)], TEAL, 0.0085, w=44); lay([(536, 1172), (604, 1284), (706, 1352), (820, 1392)], VIOLET, 0.0085, w=42); lay([(858, 1172), (842, 1235), (782, 1226), (770, 1182), (806, 1164)], TEAL2, 0.0105, w=24)


def add_body(b):
    T = [(0, 0.006, 0.69), (0, 0.004, 0.655), (0, -0.002, 0.622), (0, 0.004, 0.572), (0, 0.008, 0.52), (0, 0.004, 0.455), (0, 0.004, 0.395), (-0.012, 0.016, 0.33), (-0.04, 0.036, 0.265), (-0.062, 0.05, 0.215)]
    W = [0.019, 0.0215, 0.049, 0.0345, 0.054, 0.054, 0.045, 0.037, 0.03, 0.022]; D = [0.019, 0.0215, 0.034, 0.029, 0.043, 0.047, 0.041, 0.035, 0.029, 0.022]
    L = Limb(T, D, W, (0, -1, 0)); b.add("trunk", L.solid(0, 1, 60, 36), SKIN, "body")
    b.add("bust", ell((0.021, -0.026, 0.612), (0.0205, 0.018, 0.0195)), SKIN2, "body", mirror=True)
    b.paint(lambda P: smoothstep(0.505, 0.43, P[:, 2]), SKIN2, on=["trunk"]); b.paint(lambda P: smoothstep(0.42, 0.3, P[:, 2]), DUSK, on=["trunk"])
    b.paint(lambda P: smoothstep(0.026, 0.036, np.abs(P[:, 0]) + 0.55 * np.clip(P[:, 1], 0, 1)) * smoothstep(0.5, 0.52, P[:, 2]) * smoothstep(0.66, 0.645, P[:, 2]), SKIN2, on=["trunk"])
    tt = np.linspace(0, 1, 240); zz = L.at(np.zeros(240), tt, 0.0)[:, 2]; o = np.argsort(zz); ZS, TS = zz[o], tt[o]
    at = lambda s: (lambda u, v, l: L.at(s * np.degrees(np.asarray(u) / 0.045), np.interp(np.asarray(v), ZS, TS), l))
    for s, side in ((1, "R"), (-1, "L")):
        # Pale engraving: the breast, the belly, long strokes down the thighs, front and back
        for i, (P, w) in enumerate((([(0.004, 0.655), (0.016, 0.644), (0.034, 0.644)], 0.007), ([(0.006, 0.585), (0.02, 0.572), (0.034, 0.585)], 0.007), ([(0.014, 0.5), (0.03, 0.47), (0.03, 0.43), (0.018, 0.39)], 0.0095), ([(0.036, 0.49), (0.048, 0.45), (0.044, 0.405), (0.032, 0.36)], 0.0085), ([(0.008, 0.43), (0.013, 0.39), (0.009, 0.345)], 0.007), ([(0.125, 0.64), (0.108, 0.61), (0.12, 0.575)], 0.008), ([(0.112, 0.5), (0.1, 0.46), (0.108, 0.41)], 0.009), ([(0.128, 0.49), (0.122, 0.44), (0.13, 0.39)], 0.008))):
            b.add(f"line{side}{i}", cutout(at(s), brush(P, w, 12), 0.0026, 0.005, 0.02), PALE if i < 2 else "#8A7CC2", "body", fuse=False, surface="skin")
        # The hip's fin with its scroll
        o_ = np.array([0.046 * s, 0.004, 0.5]); ex, ez, n = unit(0.72 * s, 0.45, 0), np.array([0, 0, 1.0]), unit(0.45 * s, -0.8, 0.1)
        pl = lambda u, v, l: o_ + np.multiply.outer(np.asarray(u), ex) + np.multiply.outer(np.asarray(v), ez) + np.multiply.outer(np.broadcast_to(l, np.shape(u)) + 0.35 * np.asarray(u) ** 2 / 0.05, n)
        F = [(-0.012, 0.034), (0.012, 0.05), (0.03, 0.078), (0.036, 0.045), (0.058, 0.02), (0.066, -0.02), (0.058, -0.075), (0.044, -0.035), (0.02, -0.03), (-0.01, -0.02)]
        b.add(f"hip{side}", cutout(pl, smooth(F, 2), 0.006, 0.012, 0.02), SKIN, "body", fuse=False, surface="scales")
        q = [o_ + ex * (0.028 + r * math.cos(a)) + ez * (0.01 + r * math.sin(a)) + n * 0.0135 for a, r in zip(np.linspace(-1.8, 6.6, 22), np.linspace(0.026, 0.005, 22))]
        b.add(f"hipcurl{side}", outward(tube(q, np.linspace(0.0052, 0.0036, 22), seg=7, per=1)), DUSK, "body", fuse=False, surface="scales")
    S, E, H = np.array([0.044, 0.002, 0.632]), np.array([0.09, 0.004, 0.555]), np.array([0.112, -0.05, 0.472])
    b.add("arm", tube([S, S * 0.5 + E * 0.5 + (0.005, 0, 0.003), E, E * 0.5 + H * 0.5 + (0.003, 0, -0.003), H], [0.0185, 0.0155, 0.0145, 0.015, 0.0115], seg=14), SKIN2, "arm{s}", mirror=True)
    b.paint(lambda P: smoothstep(0.552, 0.535, P[:, 2]), SKIN, on=["arm"])
    d = unit(0.12, -0.5, -0.9); b.add("hand", ell(H + d * 0.01, (0.0125, 0.0135, 0.0185)), SKIN, "arm{s}", mirror=True)
    for i, g in enumerate((-0.4, 0.02, 0.42)):
        e = unit(*(d + np.array([g, -0.12, 0]))); p = H + d * 0.018
        b.add(f"finger{i}", outward(tube([p, p + e * 0.022, p + e * 0.046 + (0, 0.003, -0.002)], [0.0074, 0.0064, 0.0014], seg=8, per=3)), PALE, "arm{s}", fuse=False, mirror=True, surface="skin")
    for i, (t, L_, w) in enumerate(((0.12, 0.092, 0.0165), (0.42, 0.07, 0.014))):
        p = E + (H - E) * t + (0.006, 0.004, 0); e = unit(0.42, 0.35, 0.86); f = unit(0.5, -0.85, 0)
        V, F = outward(tube([p, p + e * L_ * 0.4 + (0.008, 0, 0), p + e * L_ * 0.75 + (0.007, 0, 0), p + e * L_], [w * 0.85, w, w * 0.55, 0.001], seg=12, per=3)); V = V - np.outer((V - p) @ f * 0.6, f)
        b.add(f"armfin{i}", (V, F), None, "arm{s}", tint=ramp((V - p) @ e / L_, [(0, SKIN2), (0.5, "#9A83D0"), (1, "#B79AE4")]), fuse=False, mirror=True, surface="scales")


def add_tail(b):
    """Long ribbons that fall from the legs' end, sweep under to +X and curl: the main course, and each ribbon's own offset."""
    C = np.array([(-0.02, 0.022, 0.33), (-0.06, 0.042, 0.262), (-0.088, 0.05, 0.202), (-0.072, 0.045, 0.158), (-0.012, 0.03, 0.142), (0.052, 0.015, 0.15), (0.108, 0.005, 0.182)])
    IN, TE, VI = [(0, DUSK), (0.5, "#34407E"), (1, "#3E6A9C")], [(0, "#3A3F7C"), (0.35, "#34718E"), (1, "#4DA6AC")], [(0, DUSK), (0.5, "#5A4294"), (1, "#7A58B4")]
    R = [  # colour, offsets at the root and on the bow (out from the bend), its share of the course, half width, the curl at its end
        (IN, (0, 0.004, 0), -0.002, 1.0, 0.0175, 1), (TE, (0.0, -0.022, 0.004), 0.011, 0.96, 0.0125, 1), (VI, (0.014, -0.02, 0), -0.02, 0.93, 0.0135, 1), (IN, (-0.016, -0.006, 0), 0.032, 1.0, 0.0145, 1),
        (TE, (0.01, 0.024, 0.0), -0.006, 0.97, 0.0155, 0), (VI, (-0.016, -0.012, 0.01), 0.036, 0.74, 0.0145, 0), (TE, (0.02, 0.0, 0.01), -0.044, 0.8, 0.013, 1), (VI, (0.0, 0.026, 0.0), 0.018, 0.88, 0.0155, 1),
        (TE, (-0.018, -0.004, 0.0), 0.05, 0.6, 0.0125, 0), (IN, (0.004, -0.024, 0.0), -0.006, 0.84, 0.012, 0)]
    mid = np.array([0.0, 0.03, 0.215])
    for i, (col, o0, off, share, w, curl) in enumerate(R):
        L = spline(C, n=40); m = int(39 * share) + 1; P = L[:m].copy(); t = np.linspace(0, 1, m); d = L[:m] - mid; d[:, 1] = 0; d /= np.linalg.norm(d, axis=1, keepdims=True)
        P += d * (off * smoothstep(0.05, 0.5, t))[:, None] + np.multiply.outer(1 - smoothstep(0, 0.6, t), np.array(o0)) + np.array([0, (0.0, -0.028, -0.02, -0.014, 0.022, -0.012, 0.0, 0.024, -0.02, -0.022)[i], 0]) * smoothstep(0.2, 0.7, t)[:, None]
        P = list(P[::4]) + [P[-1]]
        e = unit(*(P[-1] - P[-3]))
        if curl:
            u = np.cross(e, (0, 1.0, 0)); u = u * np.sign(u[2] + 1e-6); r = 0.024 - 0.0018 * i; c = P[-1] + u * r
            P += [c - u * r * math.cos(a) * q + e * r * math.sin(a) * q for a, q in zip(np.linspace(0.6, 4.6, 7), np.linspace(1, 0.45, 7))]
        else:
            q = P[-1]; h = off > 0.02      # an early end hangs out and down, the others lift
            P += [q + e * 0.032 + (0, 0, 0.01 - 0.026 * h), q + e * 0.066 + (0, 0, 0.034 - 0.044 * h), q + e * 0.082 + (0, 0, 0.06 - 0.04 * h)]
        P = [np.maximum(p, (-9, -9, 0.108)) for p in P]
        tress(b, f"ribbon{i}", P, [w * 0.7, w * 1.1, w * 1.25, w, w * 0.62, 0.0015], [w * 0.55, w * 0.7, w * 0.62, w * 0.45, w * 0.32, 0.001], "body", stops=col, ridges=4, face=(0.35, -0.9, 0.25), n=30, m=14, seed=i * 1.7, deep=0.16)


HC = np.array([0, -0.016, 0.742])


def add_head(b):
    b.add("skull", ell(HC + (0, 0.006, 0.012), (0.049, 0.049, 0.05)), SKIN, "head"); b.add("jaw", ell(HC + (0, -0.013, -0.022), (0.035, 0.036, 0.042)), SKIN, "head"); b.add("chin", ell(HC + (0, -0.025, -0.049), (0.0155, 0.0175, 0.016)), SKIN, "head")
    b.add("nose", tube([HC + (0, -0.046, 0.004), HC + (0, -0.055, -0.023)], [0.0042, 0.0064], seg=10), SKIN, "head")
    b.paint(lambda P: smoothstep(0.028, 0.036, np.abs(P[:, 0]) + 0.5 * np.clip(P[:, 1] + 0.03, 0, 1)) * smoothstep(0.7, 0.72, P[:, 2]), SKIN2, on=["skull", "jaw"])
    for i, (d, L_, w) in enumerate((((0.82, 0.38, 0.5), 0.064, 0.015), ((0.95, 0.42, 0.05), 0.056, 0.015), ((0.75, 0.4, -0.45), 0.042, 0.013))):
        d = unit(*d); p = HC + (0.038, 0.004, 0.004 - 0.01 * i); f = unit(0.3, -0.9, 0.2); n = f - d * (f @ d); n /= np.linalg.norm(n)
        V, F = outward(tube([p, p + d * L_ * 0.4, p + d * L_ * 0.75, p + d * L_], [w, w * 1.05, w * 0.55, 0.001], seg=12, per=3)); V = V - np.outer((V - p) @ n * 0.62, n)
        b.add(f"ear{i}", (V, F), None, "head", tint=ramp((V - p) @ d / L_, [(0, SKIN2), (0.6, "#7E6CB8"), (1, "#5D7FB8")]), fuse=False, mirror=True, surface="scales")
    for i, (P, r) in enumerate((([(0.026, -0.036, 0.046), (0.042, -0.034, 0.072), (0.046, -0.022, 0.098), (0.04, -0.01, 0.118)], 0.0105), ([(0.042, -0.02, 0.034), (0.062, -0.012, 0.052), (0.068, 0.0, 0.074)], 0.008))):
        b.add(f"horn{i}", outward(tube([HC + q for q in P], list(np.linspace(r, 0.0015, len(P))), seg=9, per=4)), "#6E62A8", "head", fuse=False, mirror=True, surface="shell")
    # The hair: thick locks from the brow over the crown, streaming up and back, their ends rolling
    B = lambda x, y, z: HC + (x, y, z)
    for i, (P, w) in enumerate((
            ([B(0.0, -0.036, 0.046), B(-0.004, -0.014, 0.08), B(-0.006, 0.034, 0.1), B(0.02, 0.078, 0.104), B(0.052, 0.104, 0.13)], 0.026),
            ([B(0.018, -0.032, 0.044), B(0.032, -0.004, 0.076), B(0.046, 0.04, 0.086), B(0.074, 0.078, 0.076), B(0.106, 0.094, 0.1)], 0.025),
            ([B(-0.018, -0.032, 0.044), B(-0.036, 0.0, 0.074), B(-0.042, 0.048, 0.082), B(-0.022, 0.092, 0.082), B(0.006, 0.12, 0.106)], 0.026),
            ([B(0.03, -0.018, 0.034), B(0.052, 0.016, 0.046), B(0.062, 0.056, 0.04), B(0.084, 0.082, 0.024), B(0.112, 0.088, 0.044)], 0.025),
            ([B(-0.032, -0.016, 0.034), B(-0.052, 0.018, 0.044), B(-0.052, 0.062, 0.036), B(-0.028, 0.098, 0.032), B(0.004, 0.118, 0.05)], 0.027),
            ([B(0.0, 0.02, 0.05), B(0.006, 0.062, 0.056), B(0.018, 0.092, 0.034), B(0.042, 0.104, 0.008), B(0.076, 0.104, 0.016)], 0.033),
            ([B(-0.03, 0.03, 0.02), B(-0.036, 0.064, 0.004), B(-0.022, 0.086, -0.022), B(0.006, 0.096, -0.034), B(0.036, 0.098, -0.024)], 0.029),
            ([B(0.03, 0.03, 0.02), B(0.042, 0.06, 0.0), B(0.044, 0.074, -0.034), B(0.056, 0.078, -0.056), B(0.08, 0.074, -0.05)], 0.025),
            ([B(-0.012, 0.036, 0.0), B(-0.016, 0.062, -0.024), B(-0.012, 0.07, -0.056), B(0.006, 0.072, -0.078), B(0.03, 0.07, -0.076)], 0.026))):
        P = [np.array(p) for p in P]; e = unit(*(P[-1] - P[-2])); u = unit(*(np.cross(np.cross(e, (0, 0, 1.0)), e))) ; c = P[-1] + u * 0.011
        P += [c - u * 0.011 * math.cos(a) * q + e * 0.013 * math.sin(a) * q for a, q in ((0.9, 1), (2.0, 0.9), (3.1, 0.7))]
        tress(b, f"lock{i}", P, [w * 0.55, w * 1.1, w * 1.15, w * 0.85, w * 0.5, w * 0.3, 0.001], [w * 0.4, w * 0.72, w * 0.7, w * 0.5, w * 0.34, w * 0.2, 0.001], "head", stops=HAIR, ridges=5, face=(0.2, -0.5, 0.8), n=22, m=16, seed=i * 2.1, deep=0.16)


def band_tint(shift, first, second):
    """A feather's woven bands, slanting down either side of its shaft."""
    stops = [(-1, "#5B3F94"), (0.08, second), (0.2, first), (0.31, "#5C48A8"), (0.42, second), (0.5, "#6A46A6"), (0.56, first), (0.68, second), (0.73, "#5C48A8"), (0.79, first), (9, first)]
    T = np.array([s[0] for s in stops]); K = [srgb(s[1]) for s in stops]
    def f(t, s):
        x = t - 0.16 * np.abs(s) + shift; i = np.clip(np.searchsorted(T, x, side="right") - 1, 0, len(T) - 1); a = np.array(K)[i]; nx = np.array(K)[np.minimum(i + 1, len(T) - 1)]; e = np.where(i + 1 < len(T), T[np.minimum(i + 1, len(T) - 1)], 9)
        g = smoothstep(-0.012, 0.0, x - e)[:, None]; return a * (1 - g) + nx * g
    return f


def add_feathers(b):
    dots = [(ring((q, z), (0.013, 0.095), 8), "#A9C6F2", None) for q, z in ((0.41, 0.3), (0.44, 0.5), (0.47, 0.7), (0.41, -0.3), (0.44, -0.5), (0.47, -0.7))]
    eye = [(smooth([(0.97, 0), (0.88, 0.5), (0.79, 0.42), (0.75, 0), (0.79, -0.42), (0.88, -0.5)], 3), "#7E62C8", None), (ring((0.84, 0), (0.04, 0.26), 14), "#D457B8", None)]
    f = (0.36, -0.93, 0.08); kw = dict(shaft="#8E8CC0", thick=0.0125, surface="leaf", fine=0.0165)
    plume(b, "tallf", (0.036, 0.034, 0.646), (0.44, 0.12, 0.9), f, 0.285, 0.043, band_tint(0.0, "#3C7CC6", "#B044A8"), dots, up=(0.45, 0.78), dn=(0.35, 0.62), bow=0.06, curl=0.02, **kw)
    plume(b, "midf", (0.042, 0.04, 0.636), (0.79, 0.1, 0.6), f, 0.252, 0.042, band_tint(-0.04, "#4166BE", "#B848A4"), eye + dots, up=(0.4, 0.68), dn=(0.5, 0.72), bow=0.04, curl=0.0, **kw)
    plume(b, "lowf", (0.042, 0.03, 0.622), (0.97, 0.06, 0.2), f, 0.232, 0.039, band_tint(0.03, "#3C7CC6", "#A244A6"), dots, up=(0.42, 0.7), dn=(0.36, 0.66), bow=0.02, curl=-0.02, **kw)


def fininui(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_masks(b); add_body(b); add_tail(b); add_head(b); add_feathers(b)
    G = 1.22; g = b.grow((0, 0.0, 0.694), G); big = lambda P: [(u * G, v * G) for u, v in P]      # a small head is lost at the game's size
    tree = b.skin(0.0056, 4); at = cast_on(tree, (0, -1, 0.45), o=g(HC + (0, -0.03, 0.036)))
    b.add("gem", cutout(at, smooth(big([(0, -0.019), (-0.006, -0.002), (0, 0.014), (0.006, -0.002)]), 3), 0.003, 0.005, 0.01), "#58B8C4", "head", fuse=False, surface="shell")
    at = cast_on(tree, (0, -1, 0.0), o=g(HC + (0, -0.03, 0.0)))
    b.add("mouth", cutout(at, smooth(big([(-0.0125, -0.037), (-0.004, -0.0345), (0, -0.0355), (0.004, -0.0345), (0.0125, -0.037), (0, -0.0415)]), 3), 0.0026, 0.004, 0.008), "#4A3A80", "head", fuse=False, surface="skin")
    for s, side in ((1, "R"), (-1, "L")):
        at = cast_on(tree, (0.4 * s, -0.9, 0.2), o=g(HC + (0.022 * s, -0.036, 0.0)))
        for i, (P, w) in enumerate((([(-0.016 * s, 0.018), (0.002 * s, 0.0265), (0.018 * s, 0.031)], 0.008), ([(0.008 * s, -0.016), (0.012 * s, -0.026), (0.008 * s, -0.036)], 0.0055))):
            b.add(f"mark{side}{i}", cutout(at, brush(big(P), w, 9), 0.0028, 0.005, 0.01), DUSK, "head", fuse=False, surface="skin")
    # Two bands of mist about the legs and the tail
    M = [(0, "#5AA0C4"), (0.35, "#7CC4D6"), (0.75, "#70B2D6"), (1, "#8FA2DC")]
    smoke(b, "mist0", [(0.1, 0.075, 0.275), (0.072, 0.03, 0.302), (0.046, -0.028, 0.318), (0.006, -0.05, 0.356), (-0.04, -0.036, 0.388), (-0.075, 0.01, 0.392), (-0.108, 0.04, 0.418), (-0.1, 0.05, 0.446), (-0.084, 0.05, 0.438)], [0.0015, 0.009, 0.0135, 0.0115, 0.0135, 0.012, 0.009, 0.006, 0.0015], M, "body", f=0.36, n=30)
    smoke(b, "mist1", [(0.11, -0.03, 0.286), (0.082, -0.045, 0.262), (0.052, -0.045, 0.272), (0.022, -0.05, 0.25), (0.026, -0.056, 0.222), (0.05, -0.056, 0.22), (0.05, -0.056, 0.234)], [0.0015, 0.0075, 0.0085, 0.0085, 0.0075, 0.006, 0.0015], M, "body", f=0.55, n=26)
    b.build(voxel=0.006, smooth=4, band=0.004, wband=0.035)

    def look(u, v):
        r = (u / 0.7) ** 2 + (v / 0.95) ** 2; return ramp(np.clip(r, 0, 1.8), [(0, "#E8FFFB"), (0.6, "#A4F0EA"), (1.1, "#54C4D0"), (1.8, "#3A84B0")])
    O = [(-1, -0.45), (-0.6, 0.2), (0, 0.66), (0.6, 0.84), (1.05, 0.8), (0.88, 0.1), (0.45, -0.5), (-0.1, -0.72), (-0.6, -0.7)]
    lit_eyes(b, g(HC + (0.0245, -0.038, 0.0)), (0.42, -0.9, 0.05), (0.0255, 0.0178), smooth(O, 3), look, "#241F50", rim="#241F50", glow=(0.45, 0.9, 0.9), cut=(0.3, 0.42))
    k.export(out)


if __name__ == "__main__":
    fininui(*args())
