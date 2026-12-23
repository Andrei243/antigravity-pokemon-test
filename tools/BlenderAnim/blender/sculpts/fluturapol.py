# Fluturapol (Carpathia No. 10075), sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/fluturapol.py -- <the export's Fluturapol.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10075-Fluturapol.jpg) and its brief (CP-dex-2, "75. Fluturapol: the
# mountain butterfly"): an Apollo of the high meadows in the air, its body hung at a slant. Great cream wings with smoky
# scalloped borders, ink spots, fine veins and red eyes ringed in black; a small round slate head with dark almond eyes and a
# quiet smile; two long feelers ending in white tufts; a grey fur collar tipped with white; a ringed body, slate along the
# back with a row of ember spots, ash below, with white hair between; six short furred legs.
#
# Laid out on its picture by chirpet.py's Page. The picture faces right: its places are those of the picture turned over
# (x is 1024 less the picture's). The fur, the legs and the way a painted wing is split are fluturnopt.py's, the tufts
# fluturel.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, srgb, inside, smoothstep, unit, spline, lumpy, outward, sibling, args

fp, fl = sibling("fluturnopt"), sibling("fluturel")
ch = fp.ch
Page, Frame, mix, tint, build, tone, curve, line_far, within, R_, B_ = ch.Page, ch.Frame, ch.mix, ch.tint, ch.build, ch.tone, ch.curve, ch.line_far, ch.within, ch.R_, ch.B_

CREAM, EDGE, SPOT, GREY, RED, EMBER, VEIN, BLUSH = "#EEECDF", "#47454B", "#17151A", "#38363B", "#EE2A22", "#FF8A22", "#8D877C", "#B9A7A3"
HEAD, HEADL, FUR, FURL, FURD, TIP, SLATE, SLATED, ASH, LEG, CLAW, DOT, INK = "#474B58", "#626778", "#8E8B91", "#A5A2A6", "#6F6D74", "#E4E1DF", "#4B4C54", "#33343B", "#9A9695", "#60646E", "#27272D", "#F0562A", "#1B1A20"
SLOPE = 0.5


# ==== the wings: outline, axis, depth, border, spots (x, y, half width, half height), eyes (x, y, half width, half height, with a heart of ember) =====
WINGS = (("R1", "wingR", [(475, 465), (500, 415), (535, 360), (580, 300), (635, 245), (695, 200), (770, 162), (830, 142), (865, 141), (890, 160), (901, 195), (901, 240), (894, 285), (884, 320), (879, 350), (871, 390), (855, 440), (830, 475), (795, 500), (760, 515), (720, 516), (660, 506), (595, 501), (535, 504), (490, 512)], ((484, 490), (896, 170)), (12, -0.10), 0.34,
          [(790, 140), (795, 162), (810, 182), (836, 202), (849, 227), (849, 270), (837, 295), (836, 323), (820, 336), (828, 365), (815, 400), (803, 430), (797, 460), (775, 480), (755, 505), (716, 524), (900, 560), (960, 330), (940, 110)],
          ((768, 188, 13, 15), (700, 236, 13, 16), (661, 320, 21, 24), (591, 382, 25, 26), (679, 456, 25, 23), (805, 221, 9, 8), (820, 265, 11, 14), (802, 307, 14, 13), (744, 318, 12, 9), (794, 359, 12, 12), (784, 415, 12, 13), (762, 468, 8, 8)), ((749, 274, 31, 32, 0),),
          ([(486, 494), (575, 425), (640, 365), (700, 300), (790, 215), (896, 190)], [(520, 430), (600, 335), (690, 250), (780, 178)], [(640, 365), (720, 335), (878, 338)], [(645, 388), (740, 382), (850, 404)], [(605, 421), (700, 425), (835, 465)], [(500, 505), (600, 482), (700, 486), (775, 506)]), 100, 64),
         ("R2", "wingR", [(498, 508), (535, 504), (595, 501), (660, 507), (705, 515), (750, 535), (790, 560), (820, 590), (832, 620), (840, 655), (830, 700), (820, 730), (790, 765), (750, 787), (720, 792), (670, 780), (645, 760), (635, 730), (615, 680), (590, 640), (555, 605), (512, 566)], ((502, 530), (800, 756)), (26, -0.08), 0.3,
          [(736, 505), (750, 537), (771, 560), (788, 585), (791, 615), (813, 645), (812, 685), (796, 715), (771, 731), (750, 755), (720, 766), (685, 765), (650, 750), (620, 722), (640, 850), (820, 850), (900, 650), (830, 520)],
          ((666, 698, 16, 19), (643, 718, 13, 15), (801, 669, 8, 11), (769, 706, 12, 12), (736, 740, 11, 12), (694, 755, 9, 6)), ((662, 538, 32, 27, 1), (738, 637, 36, 36, 1)),
          ([(506, 536), (590, 545), (655, 556), (780, 576)], [(510, 545), (560, 580), (610, 612), (674, 622)], [(674, 622), (670, 590), (625, 556)], [(678, 624), (740, 666), (830, 712)], [(664, 628), (720, 700), (790, 760)], [(644, 630), (690, 720), (720, 790)]), 78, 54),
         ("L1", "wingL", [(334, 440), (310, 400), (280, 355), (245, 305), (205, 260), (165, 222), (130, 202), (112, 201), (104, 220), (105, 250), (117, 295), (140, 340), (165, 385), (180, 425), (192, 460), (210, 500), (235, 535), (260, 550), (290, 551), (322, 545), (400, 520), (400, 470)], ((372, 500), (108, 206)), (66, 0.10), 0.36,
          [(176, 215), (165, 232), (153, 238), (151, 275), (158, 315), (173, 350), (188, 380), (198, 410), (213, 450), (223, 490), (245, 520), (270, 556), (200, 600), (60, 400), (60, 170)],
          ((171, 260, 8, 12), (202, 290, 9, 14), (246, 371, 10, 19), (285, 413, 11, 21), (282, 508, 12, 17), (179, 330, 7, 12), (203, 384, 9, 12), (216, 426, 7, 10), (231, 471, 7, 11)), ((212, 344, 18, 30, 0),),
          ([(350, 480), (290, 440), (235, 385), (170, 330), (118, 292)], [(335, 455), (270, 370), (200, 290), (130, 230)], [(290, 440), (240, 425), (180, 420)], [(345, 485), (280, 480), (206, 490)]), 74, 46),
         ("L2", "wingL", [(330, 520), (290, 555), (277, 585), (272, 620), (277, 660), (290, 695), (310, 730), (330, 755), (360, 780), (390, 795), (405, 780), (408, 745), (410, 705), (420, 660), (420, 600), (380, 530)], ((370, 530), (394, 794)), (84, 0.06), 0.3,
          [(262, 590), (283, 622), (286, 650), (301, 680), (316, 712), (336, 750), (366, 763), (400, 772), (430, 790), (420, 830), (300, 800), (230, 680), (240, 590)],
          ((374, 716, 10, 14), (389, 730, 9, 13), (312, 700, 6, 7), (337, 727, 7, 9), (362, 750, 7, 8)), ((305, 574, 15, 21, 1), (322, 668, 20, 28, 1)),
          ([(360, 560), (320, 610), (276, 650)], [(366, 580), (340, 680), (330, 752)], [(374, 580), (370, 690), (372, 784)]), 60, 34))


def drawn_in(w, f=0.905):
    """A near wing a little narrower than the picture's, or idle carries its edge out of the game's cell."""
    x0 = 484; s = lambda p: (x0 + (p[0] - x0) * f, *p[1:]); tag, bone, O, ax, d, own, border, spots, eyes, vs, nu, nv = w
    return (tag, bone, [s(p) for p in O], tuple(s(p) for p in ax), d, own, [s(p) for p in border], [s(p) for p in spots], [s(p) for p in eyes], [[s(p) for p in l] for l in vs], nu, nv) if tag[0] == "R" else w


def painted(border, spots, eyes, vs, root):
    L = [curve(l) for l in vs]
    def f(x, y, edge):
        q = np.stack([x, y], 1); c = tone(CREAM, len(x)); c = mix(c, BLUSH, 0.85 * smoothstep(135, 20, np.hypot(x - root[0], y - root[1])))
        for l in L:
            c = mix(c, VEIN, 0.75 * inside(line_far(q, l) - 2.0, 2.8))
        c = mix(c, EDGE, within(x, y, border, 2.8))
        for a, b, w, h in spots:
            c = mix(c, SPOT if w * h > 200 else GREY, inside(np.hypot((x - a) / w, (y - b) / h) - 1.08, 2.6 / min(w, h)))
        for a, b, w, h, heart in eyes:
            r = np.hypot((x - a) / w, (y - b) / h); s = 2.6 / min(w, h); c = mix(c, SPOT, inside(r - 1.06, s)); c = mix(c, RED, inside(r - 0.72, s)); c = mix(c, EMBER, heart * inside(r - 0.4, s))
        return c
    return f


def fluturapol(src, out):
    k = Kit(src, coat="fur"); U = 0.00098; g = Page(k, U, 450, 936); at = g.at; mid = lambda x: SLOPE * (x - 450); V = 4.9 * U
    # ---- the head on its collar; the body, ringed, hung at a slant
    F = Frame(k, at(374, 499, mid(374) - 34), 67 * U, yaw=10, pitch=-3)
    F.add("head", ell((0, 0, 0), (1.0, 0.96, 0.94), sub=5), HEAD)
    g.barrel("collar", [(378, 560, mid(378) + 4, 54, 48, 44), (408, 548, mid(408) + 12, 70, 72, 70), (440, 540, mid(440) + 10, 72, 80, 74), (468, 540, mid(468) + 4, 56, 64, 58)], FUR, "body"); g.barrel("breast", [(386, 588, mid(386) - 14, 42, 34, 36), (424, 606, mid(424) - 14, 62, 50, 54), (458, 612, mid(458) - 4, 62, 54, 56)], FURD, "body")
    B = [(446, 600, 68), (474, 646, 75), (498, 692, 77), (518, 736, 72), (533, 776, 59), (543, 808, 36), (546, 826, 16)]; up = unit(*(R_ * 0.86 + np.array((0, 0, 0.5)))); n = 6 * 7 + 1; t = np.linspace(0, 6, n); X, Y, W = (np.interp(t, range(7), [b[i] for b in B]) for i in range(3))
    g.barrel("belly", [(x, y, mid(x) * 0.8 + 6, w * r, w * r, w * r) for x, y, w, r in zip(X, Y, W, 0.955 + 0.07 * np.abs(np.sin(np.pi * t * 0.95)) ** 0.6)], ASH, "body", ref=up)
    # ---- white points of fur, at the outline and over the breast
    dc = lambda x, y: mid(x) + 8
    fp.fringe(g, "crown", [(404, 446), (440, 452), (478, 470), (504, 506)], dc, 5, 30, 40, 18, TIP, "body", seed=3); fp.fringe(g, "nape", [(508, 520), (512, 556), (504, 590), (486, 620)], dc, 4, 40, 38, 18, TIP, "body", seed=5)
    fp.fringe(g, "bib", [(478, 616), (440, 624), (400, 618), (366, 602), (338, 574)], lambda x, y: mid(x) - 56, 7, -4, 44, 19, "#BCB9BC", "body", seed=7); fp.fringe(g, "shoulder", [(508, 552), (488, 574), (456, 586), (430, 588)], lambda x, y: mid(x) - 58, 5, 0, 44, 18, TIP, "body", seed=9)
    # ---- the feelers and their white tufts
    fe = lambda j, P: tone(HEAD, len(P)); lines = (("R", [(384, 458), (391, 400), (408, 344), (402, 292), (388, 262)], -86, 20), ("L", [(334, 456), (337, 384), (324, 322), (302, 280), (292, 268)], -64, 19))
    for tag, L, d, r in lines:
        g.rod(f"feeler{tag}", [(x, y, d, 7.4) for x, y in curve(L, 13)], fe, "head", seg=9, per=3, soft=2); x, y = L[-1]; V_, Q = ell((0, 0, 0), (r * U, r * U, r * U), sub=3, deform=lumpy(5, 4, 0.26)); shp = outward((V_ + at(x - 7, y - 10, d), Q)); tint(k, f"knob{tag}", shp, mix(tone("#F1EEE6", len(V_)), "#C9C4BC", 0.8 * smoothstep(0.2, -0.8, V_[:, 2] / (r * U))), "head", surface="fur")
    # ---- the face that stays
    F.patch((-0.03, -0.92, -0.42), (-0.03, -1, -0.34), (0.3, 0.13), lambda u, v: np.where(((np.abs(v - (1.1 * u * u - 0.55)) < 0.3) & (np.abs(u) < 0.92))[:, None], srgb(INK), srgb(HEAD)), eps=0.0022, rings=14, segs=54)
    # ---- the wings
    for tag, bone, O, ax, (d0, sl), own, border, spots, eyes, vs, nu, nv in map(drawn_in, WINGS):
        a = np.array(ax[0], float); g.vane(f"wing{tag}", O, ax, lambda x, y, a=a, d0=d0, sl=sl: d0 + sl * np.hypot(x - a[0], y - a[1]), painted(border, spots, eyes, vs, ax[0]), bone, nu=nu, nv=nv, thick=5, surface="fur", share=lambda P, bone=bone, w=own: {bone: np.full(len(P), w), "body": np.full(len(P), 1 - w)}); fp.crisp(k, f"wing{tag}")
    # ---- six furred legs
    hold = lambda b, w: (lambda P: {b: np.full(len(P), w), "body": np.full(len(P), 1 - w)}); coat = lambda j, P: mix(tone(LEG, len(P)), SLATED, 0.7 * smoothstep(0.9, 0.0, j))
    for tag, b, P, tip in (("a", "legR", [(446, 572, -70, 17), (452, 598, -84, 23), (438, 622, -94, 21), (426, 638, -98, 13)], (-0.3, 1)), ("b", "legR", [(482, 610, -58, 17), (486, 642, -74, 24), (474, 670, -82, 21), (466, 684, -84, 13)], (-0.2, 1)), ("c", "legR", [(530, 676, -44, 16), (526, 706, -56, 20), (518, 726, -60, 13)], (-0.2, 1)),
                           ("d", "legL", [(344, 588, -40, 16), (340, 614, -54, 21), (346, 636, -60, 18), (350, 650, -62, 12)], (0.15, 1)), ("e", "legL", [(396, 634, -34, 17), (388, 662, -48, 22), (396, 688, -54, 18), (400, 700, -56, 12)], (0.15, 1)), ("f", "legL", [(440, 706, -14, 16), (432, 734, -26, 21), (434, 758, -32, 13)], (0.0, 1)), ("g", "legL", [(500, 782, 10, 16), (490, 806, 2, 18), (490, 822, 0, 12)], (0.05, 1))):
        fp.limb(g, f"leg{tag}", P, coat, "body", CLAW, claws=1, tip=tip, size=1.15, share=hold(b, 0.4))
    # ---- white hair along the body's side
    for i, (x, y, w, L, d) in enumerate(((588, 712, 4, 27, 26), (584, 768, -20, 27, 36), (538, 716, 236, 26, -66), (566, 764, 238, 24, -48), (508, 668, 236, 24, -78))):
        fl.hairs(g, f"hair{i}", x, y, d, w, (L * 1.2, 21), "body", colours=(TIP, "#A8A4A8"))

    def skin(P, C0):
        x, y, d = g.on(P); c = np.array(C0); q = F.back(P); hd = inside(np.linalg.norm(q * (1, 1, 1.04), axis=1) - 1.05, 0.04) * (np.abs(c - srgb(HEAD)).max(1) < 0.09); bel = 1 - inside(0.02 - np.abs(c - srgb(ASH)).max(1), 0.008); bel = (np.abs(c - srgb(ASH)).max(1) < 0.04) * 1.0
        cx = np.interp(y, [b[1] for b in B], [b[0] for b in B]); r = (x - cx) * 0.86 - 0.0 * y; back = r + 0.42 * np.abs(d - mid(x) * 0.8 - 6)                                                          # round toward the back, whichever side it is seen from
        s = (x - 446) * 0.42 + (y - 600) * 0.9; g_ = np.min([np.abs(s + 0.10 * r + 0.0016 * r * r - v) for v in (44, 84, 124, 164, 200)], 0)
        c = mix(c, FURD, 0.6 * bel * smoothstep(66, 26, s)); c = mix(c, SLATE, bel * inside(33 - back, 4)); c = mix(c, SLATED, 0.75 * bel * inside(g_ - 3.4, 3.2))
        for a, b in ((519, 612), (548, 654), (569, 698), (579, 742)):
            e = np.hypot((x - a - 0) / 12.5, (y - b) / 14.5); c = mix(c, SLATED, bel * inside(e - 1.3, 0.2)); c = mix(c, DOT, bel * inside(e - 1.0, 0.2))
        c = mix(c, HEADL, 0.8 * hd * inside(np.hypot((q[:, 0] + 0.2) / 0.34, (q[:, 2] - 0.7) / 0.18) - 1, 0.5) * (q[:, 1] < 0.1)); return mix(c, SLATED, 0.55 * hd * smoothstep(-0.55, -0.95, q[:, 2]))
    build(k, skin, voxel=V, smooth=2, band=0.004, wband=0.025)
    ALMOND = [(1.0, 0.42), (0.6, 0.86), (0.05, 1.0), (-0.5, 0.78), (-0.9, 0.2), (-0.98, -0.4), (-0.7, -0.86), (-0.1, -1.0), (0.45, -0.82), (0.85, -0.3)]
    def look(u, v):
        c = mix(tone("#231A1C", len(u)), "#5A3A34", 0.9 * smoothstep(-0.2, -0.85, v)); c[np.hypot(u + 0.12, (v - 0.4)) < 0.27] = srgb("#FFFFFF"); c[np.hypot(u - 0.34, (v + 0.42)) < 0.12] = srgb("#CFC4C4"); return c
    ch.eyes(k, F, (0.54, -0.82, 0.06), (0.54, -0.82, 0.05), (0.3, 0.34), ALMOND, look, HEADL, INK, rim=INK, up=(-0.12, 0, 1), lift=0.0032, line=0.15, rimwide=1.18, shut=1.0, rings=14, segs=44); k.export(out)


if __name__ == "__main__":
    fluturapol(*args())
