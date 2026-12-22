# Starcarno, the delta heron (Carpathia No. 10122), sculpted from nothing on the skeleton and clips of the game's own export of
# it (sculptkit.py), grown from Starcel (starcel.py, through sibling("starcel"): the frame of the long-legged birds):
#   blender --background --factory-startup --python sculpts/starcarno.py -- <the export's Starcarno.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10122-Starcarno.jpg) and its brief (CP-dex-3, "122. Starcarno: the
# delta heron"): the cross chick grown tall and elegant: a purple-grey heron on one thin leg, the other drawn up with its toes
# curled; a long bare S of a neck, white plumes down its front that end in long ragged points over the breast; a small stern
# head, a golden dagger of a bill, a black crest swept back and two black plumes that trail behind it like ribbons; a teal
# mantle breaking into white over the back, and long folded wings in rows, purple over dark teal quills. (The reeds of the
# brief are scenery.)
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, spline, outward, args, sibling

W = sibling("starcel")
C, av, m, gl, Fur, look, plume, mix, I, wisps, stand, hung = W.C, W.av, W.m, W.gl, W.Fur, W.look, W.plume, W.mix, W.I, W.wisps, W.stand, W.hung
Picture, Fold, ROUND, LEAF, FINGER, WISP, UP = W.Picture, W.Fold, W.ROUND, W.LEAF, W.FINGER, W.WISP, W.UP

PURPLE, PURPLELT, PURPLEDK, TEAL, TEALLT, TEALDK, DARK = "#837C99", "#A19BB4", "#645F7C", "#5E7787", "#86A0AC", "#455B6B", "#3E4B5B"
WHITE, WHITEDK, ICE = "#E1E6EB", "#B9C4D2", "#C4D4EA"
CREST, CRESTLT, CRESTDK = "#343B47", "#56636E", "#22262F"
BEAK, BEAKLT, BEAKDK, SHIN, SHINDK, CLAWC, INK = "#DDB25C", "#F0CC82", "#B08A48", "#D0B077", "#A98A58", "#8F7448", "#14161A"
U, X0, GROUND, YAW = 0.0013, 444, 945, 28
BIG = 1.2                                                               # the head over the picture's, to be found at the game's size


def trunk(p):
    p.ball("body", 1024 - 628, 446, (84, 178, 98), PURPLE, "body", rot=(-38, 0, 0))
    p.ball("breast", 1024 - 516, 440, (68, 82, 86), PURPLE, "body", rot=(-24, 0, 0))
    p.ball("rump", 1024 - 738, 552, (42, 74, 40), PURPLEDK, "tail", rot=(-44, 0, 0))
    N = I((520, 462), (438, 430), (402, 356), (426, 292), (484, 240), (508, 190), (478, 148)); R = [66, 50, 39, 34, 32.5, 33, 36]
    p.d.add("neck", tube([p.at(*q) for q in N], [r * p.u for r in R]), PURPLE, "head")
    for s, b, L in ((1, "R", I((640, 510), (632, 566), (634, 612))), (-1, "L", I((640, 500), (650, 556), (660, 606)))):
        p.d.add(f"thigh{b}", tube([p.at(*q, x * s) for q, x in zip(L, (44, 46, 44))], [r * p.u for r in (56, 40, 20)]), PURPLE, f"leg{b}")


def head(p):
    k = p.k; H = m.Head(p.d.out(p.at(1024 - 438, 152)), 20, 32, p.u * BIG)
    k.add("skull", H.put(ell((0, 4, 0), (35, 50, 34))), WHITE, "head")
    k.add("muzzle", H.put(ell((0, -38, -8), (22, 24, 21))), WHITE, "head")
    for s, b in ((1, "R"), (-1, "L")):
        k.add(f"cheek{b}", H.put(ell((17 * s, -8, -14), (21, 34, 20))), WHITE, "head")
        k.add(f"brow{b}", H.put(tube([(7 * s, -50, 7), (20 * s, -38, 17), (31 * s, -14, 24), (32 * s, 12, 25)], [6.5, 9.5, 8.5, 3])), TEAL, "head")
    av.beak(H, k, "beaklow", [(0, -38, -19), (0, -90, -21), (0, -140, -19), (0, -172, -15)], [16.5, 11.5, 6, 1], [(0, BEAKDK), (0.5, "#C39A50"), (1, "#CFA556")], wide=0.92)
    av.beak(H, k, "beak", [(0, -38, -5), (0, -74, -5), (0, -126, -11), (0, -182, -17)], [21.5, 18, 10.5, 1], [(0, "#D2A650"), (0.25, BEAKLT), (0.75, BEAK), (1, "#CFA050")], wide=0.84)
    for s in (1, -1):
        k.add(f"gape{s}", outward(H.put(tube([(10 * s, -112, -15), (16 * s, -70, -14), (22 * s, -40, -13), (29 * s, -20, -8)], [1.4, 2.6, 4.4, 1.6], seg=10, per=4))), "#C99C4C", "head", fuse=False, surface="shell")
        k.add(f"nostril{s}", H.put(ell((14.6 * s, -68, 1), (2, 9, 2.6), rot=(6, 0, 0), sub=2)), "#80602C", "head", fuse=False, surface="shell")
    return H


def skin(p, H):
    def f(P, D):
        x, px, py = p.seen(P); ox = 1024 - px; q = (P - H.o) @ H.M / H.s; hd = np.linalg.norm(q / (1, 1.3, 1), axis=1) < 46
        neck = (~hd) & (ox < 545) & (py < 470)
        # the white front of the neck: before a line that runs down its middle
        mid = np.interp(py, [150, 190, 240, 292, 356, 430, 470], [496, 486, 462, 412, 384, 404, 440])
        D = mix(D, WHITE, neck * inside(ox - mid + 0.10 * np.abs(x) - 5 * tri(py / 17), 6) * (py > 185))
        D = mix(D, PURPLEDK, neck * smoothstep(20, 60, ox - mid) * 0.35)
        body = (~hd) & (ox >= 500)
        D = mix(D, TEAL, body * (py > 305) * smoothstep(ox * 0.62 + 24, ox * 0.62 - 16, py))
        D = mix(D, "#565A70", body * smoothstep(490, 560, py) * smoothstep(620, 560, ox) * 0.8)
        up = q[:, 2]
        D = mix(D, CREST, hd * smoothstep(9, 17, up + 0.12 * q[:, 1])); D = mix(D, PURPLE, hd * smoothstep(22, 40, q[:, 1]) * smoothstep(12, 0, up))
        return mix(D, "#6B6480", hd * 0.8 * np.exp(-(((np.abs(q[:, 0]) - 22) / 12) ** 2 + ((q[:, 1] + 24) / 18) ** 2 + ((up - 3) / 9) ** 2)))
    return f


def feathers(p, F, H):
    w = dict(flick=0.16, wild=0.4, sway=0.1)
    back = lambda px, py, r, tilt=0.5: [p.d.out(p.at(1024 - px, py) + np.array([x * r, 0, -abs(x) ** 2 * r * tilt]) * p.u) for x in np.linspace(-1, 1, 11)]
    for r, (px, py, wd, n, L, c) in enumerate(((752, 494, 42, 5, 66, TEALDK), (708, 428, 58, 6, 74, WHITEDK), (668, 382, 68, 6, 72, TEALLT), (620, 350, 72, 7, 66, TEAL), (572, 338, 66, 6, 60, TEALLT), (534, 356, 52, 5, 48, TEAL))):
        p.fall(F, f"mantle{r}", back(px, py, wd), (0, 1, -0.5), n, L, 34, c, "body", **w)
    # the white of its front: long points over the breast, shorter falls up the throat
    G = [look([(0, WHITEDK), (0.4, c), (1, e)], shade=0.1) for c, e in ((WHITE, "#F4F7F9"), (ICE, WHITE))]
    wisps(p, "breast", "body", [(I(*L), h, xs) for L, h, xs in (([(462, 446), (482, 500), (500, 582)], 12, (18, 26)), ([(444, 442), (458, 500), (468, 558)], 12, (30, 36)), ([(420, 420), (424, 468), (424, 526)], 11, (12, 14)),
        ([(434, 436), (444, 480), (448, 530)], 11, (-14, -22)), ([(456, 446), (470, 492), (484, 548)], 11, (-32, -40)))], G, thick=11, tilt=10)
    for r, (px, f0, b0, rx, a, n, L, c, b) in enumerate(((452, 458, 452, 54, 104, 7, [50, 70, 80, 70, 50], WHITE, "body"), (430, 424, 414, 48, 92, 6, [44, 58, 64, 58, 44], ICE, "body"), (408, 388, 378, 42, 84, 6, 50, WHITE, "head"),
                                                       (404, 348, 340, 38, 80, 5, 46, "#D7DFE8", "head"), (416, 308, 304, 36, 76, 5, 42, WHITE, "head"), (444, 272, 270, 34, 70, 4, 36, "#D7DFE8", "head"))):
        p.fall(F, f"front{r}", p.ring(1024 - px, f0, b0, rx, rx, -a, a), (0, 0.06, -1), n, L, 26, c, b, **w)
    for s, b, px in ((1, "R", 634), (-1, "L", 658)):
        for r, (py, R, n, L, c) in enumerate(((602, 23, 6, 32, PURPLEDK), (564, 38, 7, 42, PURPLE), (522, 50, 8, 44, "#8C86A2"))):
            line = [p.d.out(p.at(1024 - px + r * 3, py, 46 * s) + np.array([s * math.cos(a) * R, math.sin(a) * R, 0]) * p.u) for a in np.radians(np.linspace(-170, 175, 15))]
            p.fall(F, f"cuff{b}{r}", line, (0.05 * s, 0.05, -1), n, L, 20, c, f"leg{b}", lift=2 * p.u, ridge=0.16, **w)
    # the white runs out in points over the purple of its sides, and the flank's own feathers lie under the wing
    V = [look([(0, c), (0.6, c), (1, e)], shade=0.12) for c, e in (("#776F8E", "#8D86A3"), ("#6A6482", "#7E7696"))]
    for s in (1, -1):
        for i, (a, b_, y, L, h) in enumerate(((548, 520, 0.7, 62, 17), (576, 546, 0.9, 60, 17), (604, 560, 1.1, 58, 16), (530, 486, 0.6, 64, 17), (562, 508, 0.8, 62, 17), (590, 530, 1.0, 60, 17), (520, 450, 0.55, 62, 17), (548, 470, 0.7, 62, 17), (576, 490, 0.9, 60, 17))):
            p.lock(F, f"flank{'RL'[s < 0]}{i}", p.at(1024 - a, b_, 84 * s), (0.1 * s, y, -1), L, h, V[i % 2], "body", W.TEAR, flick=0.04, own=True)
        for i, (a, b_, y, L, h) in enumerate(((446, 424, 0.3, 92, 12), (458, 446, 0.42, 104, 12.5), (474, 456, 0.62, 100, 12), (488, 446, 0.85, 82, 11), (462, 420, 0.7, 66, 10.5))):
            p.lock(F, f"point{'RL'[s < 0]}{i}", p.at(1024 - a, b_, 70 * s), (0.06 * s, y, -1), L, h, G[i % 2], "body", WISP, flick=0.1, free=0.45, own=True)
    for s, b in ((1, "R"), (-1, "L")):
        F.tier(f"cheekfall{b}", [H.at(s * 34 * math.sqrt(max(0.1, 1 - (z / 46) ** 2)), 14, z) for z in np.linspace(14, -32, 7)], H.way(0.3 * s, 1, -0.4), 5, 26 * H.s, 10 * H.s, WHITE, "head", ridge=0.2, flick=0.25, wild=0.4)
    h = H.s
    av.hood(F, H, "crown", ((22, -120, 120, 6, 34 * h, 16 * h, 0.3, 0.2, PURPLEDK), (6, -84, 84, 6, 34 * h, 16 * h, 0.4, 0.05, CREST), (-14, -70, 70, 5, 34 * h, 16 * h, 0.42, 0.0, TEALLT), (-32, -46, 46, 4, 30 * h, 13 * h, 0.4, 0.0, TEAL)), (35, 50, 34), flick=0.25, wild=0.4, sharp=0.95, sway=0.1, ridge=0.16)


def crest(p):
    c = lambda a, b, e, h: look([(0, a), (0.5, b), (1, e)], heart=[(0, b), (1, h)], shade=0.25)
    G = [c(CRESTDK, CREST, CREST, CRESTLT), c(CREST, TEALDK, TEAL, TEALLT)]
    wisps(p, "crest", "head", [(I((436, 128), (478, 102), (508, 78), (530, 44)), 15, (6, 12), 0), (I((446, 134), (490, 112), (522, 102), (550, 86)), 14, (24, 34), 0), (I((450, 134), (494, 108), (522, 94), (544, 74)), 13, (-18, -28), 0),
        (I((416, 126), (440, 100), (454, 84), (464, 62)), 11, (14, 18), 1), (I((398, 134), (398, 114), (406, 100), (416, 90)), 9, (12, 16), 0), (I((412, 128), (430, 104), (442, 92), (450, 78)), 10, (-14, -18), 1), (I((470, 146), (504, 138), (524, 146), (540, 160)), 11, (22, 26), 0), (I((470, 146), (504, 138), (524, 142), (540, 152)), 11, (-22, -28), 0)], G, tilt=8, thick=12)
    # the two long plumes, trailing like ribbons
    R = [look([(0, CRESTDK), (0.3, CREST), (0.8, "#3F4A56"), (1, CRESTLT)], heart=[(0, CREST), (0.6, CRESTLT), (1, TEALLT)], shade=0.25)]
    wisps(p, "ribbon", "head", [(I((474, 122), (540, 122), (600, 150), (664, 198), (726, 232), (784, 234), (826, 200)), 12.5, (12, 34)), (I((478, 130), (540, 146), (590, 196), (640, 252), (700, 292), (762, 304), (816, 284)), 12.5, (-10, -30))], R,
          tilt=6, thick=13, n=26, shape=((0, 0.5), (0.2, 0.72), (0.5, 0.9), (0.72, 1), (0.88, 0.72), (0.96, 0.32), (1, 0.02)))


def wing(p):
    dk = dict(shade=0.2)
    Q = [look([(0, DARK), (0.5, c), (0.9, e), (1, e)], heart=[(0, DARK), (1, TEALLT)], **dk) for c, e in ((TEALDK, TEAL), (DARK, "#51697A"))]
    S = [look([(0, PURPLEDK), (0.55, c), (0.9, c), (1, e)], heart=[(0, PURPLEDK), (1, PURPLELT)], **dk) for c, e in (("#8D87A3", PURPLELT), ("#7B7492", "#968FAB"))]
    w = Fold(p, I((548, 368))[0], I((820, 610))[0], (78, 96, 100, 88, 62, 32), 84)
    w.pad("wingmass", I((660, 474))[0], (13, 146, 68), PURPLEDK, off=-8)
    w.row("quill", 8, I((620, 520), (716, 452)), I((650, 548), (704, 586), (752, 608), (798, 616), (822, 606), (816, 566), (798, 526), (774, 486)), 18, Q, 3, step=1.4, shape=FINGER, thick=8)
    w.row("tert", 6, I((590, 486), (700, 420)), I((612, 536), (660, 566), (710, 580), (754, 576), (774, 546), (764, 504)), 22, S[::-1], 11, step=1.0)
    w.row("second", 7, I((562, 452), (670, 398)), I((582, 510), (628, 536), (674, 546), (712, 540), (734, 512), (732, 478), (716, 446)), 23, S, 18, step=1.0)
    w.row("covert", 7, I((550, 414), (638, 372)), I((566, 466), (598, 490), (636, 498), (670, 490), (690, 464), (690, 434), (674, 406)), 22, S[::-1], 25, step=1.0)
    w.pad("shoulder", I((588, 404))[0], (14, 60, 50), PURPLE, off=22, turn=-6, tint=lambda a, b: m.ramp(np.clip(0.5 + 0.5 * a, 0, 1), [(0, "#928BA8"), (0.5, PURPLE), (1, "#7B7492")]))


def tail(p):
    Q = [look([(0, DARK), (0.6, c), (1, e)], shade=0.2) for c, e in (("#524D68", PURPLEDK), ("#5F5976", "#77708E"))]
    wisps(p, "tail", "tail", [(I((704, 548), (726, 600), (756, 644)), 20, (18, 24)), (I((718, 548), (754, 608), (790, 658)), 22, (4, 6)), (I((728, 544), (770, 602), (808, 650)), 21, (-10, -16)), (I((736, 540), (780, 590), (816, 626)), 19, (-24, -34)), (I((694, 548), (706, 590), (728, 630)), 18, (-22, -30))], Q, shape=FINGER, tilt=5, thick=10)


def starcarno(src, out_path):
    k = Kit(src, coat="fur"); p = Picture(k, U, X0, GROUND, YAW)
    trunk(p); H = head(p)
    F = Fur(k, 0.0078, 4, seed=122)
    feathers(p, F, H); crest(p); wing(p); tail(p)
    r = (13.5, 19.5, 12.5, 14.5)
    stand(p, "shin", "R", 46, *I((636, 600), (652, 708)), 1024 - 646, r, SHIN, CLAWC, L=94, toe=12, claw=30, plates=6, plate=SHINDK, turn=0)
    hung(p, "shin", "L", 46, *I((662, 596), (706, 668), (548, 776)), r, [(I((526, 796), (514, 830), (528, 858)), 16), (I((540, 804), (534, 838), (550, 862)), -4), (I((556, 804), (556, 832), (570, 852)), -26), (I((562, 780), (580, 788), (584, 808)), 0)], 11.5, SHIN, CLAWC, claw=28, plates=5, plate=SHINDK)
    m.build(k, skin(p, H), voxel=0.0078, smooth=4, band=0.008, wband=0.035)
    E = av.eye_places(k, H, (24, -27, 4), (0.8, -0.59, 0.06))
    eye = av.round_eye([(0, "#F2F4F2"), (0.6, "#E6EAEA"), (1, "#A3ABB2")], INK, INK, at=(-0.12, -0.1), size=0.42, glint=((-0.34, 0.16, 0.14),))
    k.eye_states(lambda s: av.lay_eyes(k, s, E, (15.5 * H.s, 12.5 * H.s), W.CUT, eye, WHITEDK, INK, rimwide=1.26, shut=1.0, line=0.18, rings=24, segs=72))
    # the neck bends along its length: its foot stays with the breast, its top goes with the head; the crest is the head's whole
    def share(P):
        _, px, py = p.seen(P); ox = 1024 - px
        return np.maximum(smoothstep(372, 196, py), (ox > 545) * 1.0)
    W.ease(k, share)
    k.export(out_path)


if __name__ == "__main__":
    starcarno(*args())
