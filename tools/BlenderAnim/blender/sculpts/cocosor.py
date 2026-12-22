# Cocosor, the rooster who crows the dawn (Carpathia No. 10034), sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py), grown from Cocosel (cocosel.py, through sibling("cocosel"): the same body, legs and wing
# laid over the same places of its picture, in its own colours):
#   blender --background --factory-startup --python sculpts/cocosor.py -- <the export's Cocosor.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10034-Cocosor.jpg) and its brief (CP-dex-1b, "34. Cocosor: the
# rooster who crows the dawn"): a proud fighting cock in full crow: a towering red comb cut like a flame, a small fierce red
# face, the hooked bill wide open over two long wattles; golden hackles that fall from the crown over the breast and back to a
# torn hem; a dark red body that runs into bottle green; dark red shoulders over green falls of feathers and long dark red
# quills; a tuft of gold at the rump, and out of it a fountain of green-black sickle feathers, a dozen arcs that rise and
# fall; long yellow plated legs, each with a great curved spur. The rings of its voice in the air are left out (a drawn
# effect): the open bill, its jaw on a bone of its own, and the thrown-up head say it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, spline, outward, args, sibling

C = sibling("cocosel")
av, m, Fur, look, plume, mix = C.av, C.m, C.Fur, C.look, C.plume, C.mix
ROUND, LEAF, UP = C.ROUND, C.LEAF, C.UP

MAROON, MAROONLT, MAROONDK, GREEN, GREENLT, GREENDK = "#7E3022", "#9A4430", "#5A2018", "#315A3E", "#5C8F66", "#1E3B2B"
GOLD, GOLDLT, GOLDDK, FACE = "#E8B54E", "#F6D274", "#B87A2C", "#A8402C"
COMB, COMBLT, COMBDK, BEAK, BEAKDK, MOUTH, INK = "#DC4836", "#F0705A", "#A82A20", "#E3B974", "#B98A48", "#5A1A18", "#180E0C"
SHIN, SHINDK, CLAWC, SPUR = "#E5BB5C", "#BF8E3E", "#DCC690", "#E9DDC0"
U = 0.00128                                                             # the picture's pixels on the model
BIG = 1.12                                                              # the head a little over the picture's, to be found at the game's size


def head(p):
    """The head is laid out in the picture's pixels from its middle; the comb's places are (back, up) in its midline."""
    k = p.k; H = m.Head(p.d.out(p.at(620, 258)), -4, 34, p.u * BIG)
    k.add("skull", H.put(ell((0, 6, -2), (49, 62, 54))), GOLD, "head")
    k.add("face", H.put(ell((0, -26, -4), (42, 40, 42))), FACE, "head")
    for s in (1, -1):
        k.add(f"lid{s}", H.put(tube([(16 * s, -58, 10), (34 * s, -44, 20), (46 * s, -16, 24)], [8, 9, 5])), FACE, "head")
    # the bill, wide open: the upper half hooked, the lower on the jaw's bone, the throat dark between them
    av.beak(H, k, "beak", [(0, -48, 6), (0, -76, 15), (0, -102, 11), (0, -118, -6)], [25, 20.5, 12, 1.5], [(0, BEAKDK), (0.25, BEAK), (0.8, "#F0CC8C"), (1, "#D9AE68")], wide=0.92)
    av.beak(H, k, "beaklow", [(0, -44, -22), (0, -70, -37), (0, -96, -48)], [20, 15.5, 3], [(0, BEAKDK), (0.4, "#D2A560"), (1, "#E3BC7C")], wide=1.1, bone="jaw")
    k.add("throat", outward(H.put(ell((0, -52, -9), (21, 24, 20), sub=3))), MOUTH, "head", fuse=False, surface="skin")
    k.add("tongue", outward(H.put(tube([(0, -52, -22), (0, -74, -27), (0, -90, -30)], [9, 8, 2.5], seg=10, per=4))), "#D9705E", "jaw", fuse=False, surface="skin")
    for s in (1, -1):
        k.add(f"nostril{s}", H.put(ell((15 * s, -72, 20), (3, 6, 3.4), sub=2)), "#8A602C", "head", fuse=False, surface="shell")
    # the comb: tongues of flame out of one ridge, run into one skin, their points laid on whole
    c = lambda a, z: np.array([0, a, z], float); X = (1.0, 0, 0)
    ridge = m.tress([c(-72, 30), c(-44, 54), c(4, 60), c(56, 46), c(84, 18)], (13, 27, 33, 30, 13), X, 0.6, seg=14)[0]
    F_ = (([(46, 62), (66, 104), (74, 146), (92, 190)], (32, 27, 18, 2)), ([(0, 72), (14, 112), (12, 142), (20, 176)], (27, 22, 13, 2)), ([(-42, 66), (-36, 100), (-40, 118), (-34, 140)], (20, 16, 9, 2)),
          ([(66, 54), (102, 80), (114, 102), (132, 128)], (24, 18, 11, 2)), ([(76, 40), (108, 40), (124, 50), (142, 66)], (18, 14, 9, 2)))
    whole = [m.tress([c(*q) for q in L], R, X, 0.55, seg=12) for L, R in F_]
    V, G = m.melt(k, [H.put(ridge)] + [H.put(s[0]) for s in whole], 0.0058, 4)
    fire = [(0, COMBDK), (0.3, COMB), (0.7, "#E8583F"), (1, COMBLT)]
    tone = lambda V: m.ramp(np.clip((((V - H.o) @ H.M)[:, 2] / H.s - 36) / 130, 0, 1), fire)
    S = [(V, G)] + [H.put(s[0]) for s in whole]; V, G = m.join(S)
    m.tint(k, "comb", (V, G), tone(V), "head", surface="skin")
    # wattles and ear lobes
    for i, (x, y, z, r, L) in enumerate(((15, -42, -30, 21, 74), (-15, -52, -30, 20, 70))):
        P = [(x * 0.7, y + 6, z), (x, y, z - L * 0.3), (x * 1.1, y - 1, z - L * 0.68), (x, y + 2, z - L)]
        V, G = m.tress(P, (r * 0.62, r * 0.86, r * 1.1, r * 0.62), X, 0.55, seg=14)[0]; V = H.put((V, G))[0]
        m.tint(k, f"wattle{i}", (V, G), m.ramp(np.clip(-(((V - H.o) @ H.M)[:, 2] / H.s + 30) / L, 0, 1), [(0, COMBDK), (0.4, "#CE4534"), (1, COMBLT)]), "head", surface="skin")
    for s in (1, -1):
        k.add(f"lobe{s}", outward(H.put(ell((41 * s, 10, -30), (9, 17, 25), rot=(-16, 0, 0), sub=3))), "#C94434", "head", fuse=False, surface="skin")
        k.add(f"ear{s}", outward(H.put(m.tress([(43 * s, -2, -1), (49 * s, 14, 1), (50 * s, 34, 6)], (5, 9, 2), (1, 0, 0), 0.5)[0])), GOLDLT, "head", fuse=False)
    return H


def skin(p, H):
    def f(P, D):
        x, px, py = p.seen(P); q = (P - H.o) @ H.M / H.s
        edge = np.interp(px, [390, 450, 540, 640, 720], [500, 520, 548, 556, 560]); body = py > 372
        E = mix(D, GREEN, body * smoothstep(edge - 34, edge + 30, py)); E = mix(E, GREENDK, 0.7 * body * smoothstep(600, 650, py) * smoothstep(40, 14, np.abs(x)))
        hd = np.linalg.norm(q / (56, 80, 62), axis=1) < 1.05; up = q[:, 2]; back = q[:, 1]
        red = inside(back - np.interp(up, [-50, -10, 20, 40], [-14, 8, 0, -30]), 7) * inside(up - 38, 6)
        E = mix(E, "#D49A3C", inside(py - np.interp(px, [560, 640], [400, 470]), 14) * (~hd)); E = mix(E, GOLD, hd * 1.0); E = mix(E, FACE, hd * red)
        return mix(E, "#7E2A1E", hd * red * 0.75 * np.exp(-((q - np.array([0, -40, 8])) ** 2 / (400, 260, 130))[:, 1:].sum(1)))
    return f


SHAFT = ((0, 0.3), (0.2, 0.7), (0.45, 1), (0.66, 0.9), (0.82, 0.58), (0.93, 0.26), (1, 0.02))


def hackles(p, F):
    """The golden cape: ring under ring of long pointed feathers from the crown down over the breast and the back."""
    G = [look([(0, GOLDDK), (0.35, "#D79C3C"), (0.7, GOLD), (1, a)], heart=[(0, GOLDDK), (0.5, b), (1, a)], shade=0.12) for a, b in ((GOLDLT, "#EFC05C"), ("#EBBB55", "#D9A242"), ("#FBDC86", "#F2C766"))]
    rs = np.random.RandomState(34)
    for r, (px, f0, b0, rx, n, L, half, bone) in enumerate(((634, 444, 374, 104, 28, 96, 17, "body"), (630, 416, 350, 98, 27, 98, 17, "body"), (622, 382, 326, 88, 25, 98, 16, "head"), (616, 348, 302, 76, 22, 94, 15, "head"), (612, 316, 278, 62, 18, 88, 14, "head"), (616, 286, 250, 52, 14, 74, 12, "head"))):
        o = 360 / n * 0.5 * (r % 2); line = p.ring(px, f0, b0, rx, rx, -180 + o, 180 + o - 360 / n, n)
        for i, q in enumerate(line):
            a = math.radians(-180 + o + 360 / n * i); fore = 0.5 + 0.5 * math.cos(a)
            if r > 4 and fore > 0.7:                                                                     # the face hangs there
                continue
            p.lock(F, f"hackle{r}_{i}", q, (0.16 * math.sin(a) + rs.uniform(-0.09, 0.09), 0.34 * (1 - fore) - 0.04, -1), L * rs.uniform(0.88, 1.14), half, G[(i + r) % 3], bone, SHAFT, flick=0.09 + 0.05 * (1 - fore), lift=0.05 + 0.05 * r + 0.04 * (i % 2), sink=0.9, thick=6)


    p.fall(F, "crown", p.ring(614, 262, 246, 54, 56, 72, 288, 15), (0, 0.4, -1), 8, 46, 24, GOLD, "head", flick=0.2, lift=8 * p.u, ridge=0.2)


def saddle(p):
    """Gold about the root of the tail, on both sides of it."""
    G = [look([(0, GOLDDK), (0.5, a), (1, b)], heart=[(0, GOLDDK), (1, b)]) for a, b in (("#DFA443", GOLD), ("#C98E36", "#E3AC48"))]
    for sg in (1, -1):
        for i, (a, b, h) in enumerate(((424, 422, 11), (396, 418, 13), (404, 446, 13), (350, 446, 14), (376, 470, 14), (334, 490, 14), (366, 502, 14), (334, 536, 14), (360, 552, 14), (350, 592, 14), (384, 596, 12))):
            r = (456 - 3 * i, 462 + 8 * i)
            plume(p.d, f"saddle{'fb'[sg < 0]}{i}", "tail", [p.at(*r, 30 * sg), p.at((r[0] * 0.55 + a * 0.45), (r[1] * 0.55 + b * 0.45) - 10, 52 * sg), p.at(a, b, (40 + 8 * (i % 2)) * sg)], h * p.u, G[i % 2], (sg, 0, 0.12), LEAF, 9 * p.u, tilt=9 * sg)


SICKLE = ((0, 0.42), (0.12, 0.66), (0.35, 0.95), (0.6, 1), (0.8, 0.78), (0.91, 0.44), (0.97, 0.18), (1, 0.02))
ARCS = (                                                                 # the sickles on the picture, how broad and how far to a side each ends
    ([(424, 470), (424, 380), (398, 306), (338, 262), (262, 250)], 24, -26), ([(428, 474), (438, 386), (412, 312), (352, 262), (276, 264), (226, 306)], 25, 30),
    ([(418, 466), (402, 350), (334, 272), (240, 258), (160, 318), (130, 400), (156, 486)], 31, 8), ([(414, 474), (384, 372), (310, 306), (238, 308), (190, 366), (186, 432), (212, 494)], 26, -34),
    ([(410, 476), (366, 398), (300, 366), (236, 392), (192, 450), (182, 502), (204, 552)], 27, 38), ([(406, 484), (356, 420), (296, 412), (246, 462), (238, 530), (252, 574), (236, 616)], 26, -12),
    ([(402, 490), (354, 452), (308, 470), (280, 528), (282, 584), (300, 630)], 24, 24), ([(400, 498), (358, 480), (326, 508), (310, 556), (318, 588), (338, 612)], 21, -34), ([(398, 506), (366, 506), (346, 534), (342, 566), (352, 592)], 18, 34))


def sickles(p):
    Q = [look([(0, "#13261C"), (0.25, a), (0.5, b), (0.75, a), (1, "#1A3326")], heart=[(0, "#1A3326"), (0.3, b), (0.48, c), (0.62, b), (1, "#24452F")], shade=0.3) for a, b, c in (("#2B5A3E", "#3F7E56", "#8CC79A"), ("#234A34", "#346A49", "#6FAE82"), ("#2F6345", "#478A60", "#9AD2A6"))]
    for i, (L, h, x) in enumerate(ARCS):
        n = len(L); P = [p.at(a, b, x * t) for (a, b), t in zip(L, np.linspace(0.25, 1.5, n))]
        plume(p.d, f"sickle{i}", "tail", P, h * p.u, Q[(2, 1, 0, 1, 2, 0, 1, 2, 0)[i]], (1, 0.0, 0.0), SICKLE, 15 * p.u, tilt=(7, -7)[x < 0], n=22)


def wing(p):
    dk = dict(shade=0.2)
    Q = [look([(0, "#3E1712"), (0.45, c), (0.9, e), (1, "#C06A48")], heart=[(0, "#3E1712"), (1, "#C87650")], **dk) for c, e in ((MAROON, "#9C4530"), ("#6A271B", "#87392A"))]
    R2 = [look([(0, "#142A1E"), (0.4, c), (0.84, e), (1, "#8AB98E")], **dk) for c, e in ((GREEN, "#4B7D58"), ("#284C35", "#3F6E4C"))]
    R1 = [look([(0, "#142A1E"), (0.4, c), (0.82, e), (1, "#82B286")], **dk) for c, e in (("#355F42", GREENLT), ("#2B5139", "#4A7C57"))]
    R0 = [look([(0, MAROONDK), (0.5, c), (0.9, c), (1, "#A8523A")], **dk) for c in (MAROON, "#6E281C")]; R0[1].dark = "#6E281C"
    C.folded(p, GREENDK, "#853424", R0, R1, R2, Q)


def spurs(p, legs):
    for side, s, knee, foot in legs:
        c = knee + (foot - knee) * 0.6; q = lambda y, z: c + np.array([2 * s, y, z]) * p.u
        V = tube([q(4, -4), q(28, -10), q(52, 2), q(68, 30), q(72, 50)], [r * p.u for r in (11, 9.5, 7, 3.6, 0.8)], seg=12, per=5)
        t = np.clip((V[0][:, 1] - c[1]) / (72 * p.u), 0, 1)
        p.d.add(f"spur{side}", outward(V), None, f"leg{side}", tint=m.ramp(t, [(0, "#C9A868"), (0.35, SPUR), (1, "#F6EEDA")]), surface="shell")


CUT = [(-1.0, -0.1), (-0.5, 0.3), (0.0, 0.56), (0.5, 0.74), (0.92, 0.74), (1.04, 0.1), (0.86, -0.5), (0.46, -0.88), (0.0, -1.0), (-0.5, -0.92), (-0.86, -0.68)]


def cocosor(src, out_path):
    k = Kit(src, coat="fur"); p = C.Picture(k, U, 532, 925, 21.5)
    C.trunk(p, (MAROON, MAROON, GREEN), ((634, 446, 96), (618, 392, 88), (606, 340, 74), (608, 292, 56), (616, 262, 46))); H = head(p)
    F = Fur(k, 0.0085, 4, seed=34)
    hackles(p, F); C.thigh_falls(p, F, (GREENDK, "#38664A"))
    p.fall(F, "belly", p.ring(600, 580, 570, 90, 120, -112, 112), (0, 0.2, -1), 12, 26, 22, "#3C6A4C", "body")
    p.fall(F, "belly1", p.ring(616, 545, 535, 90, 110, -112, 112), (0, 0.15, -1), 12, 26, 22, "#5E3A28", "body")
    back = lambda px, py, w: [p.d.out(p.at(px, py) + np.array([x * w, 0, -abs(x) ** 2 * w * 0.5]) * p.u) for x in np.linspace(-1, 1, 11)]
    for r, (px, py, w, n, c) in enumerate(((452, 436, 48, 5, GOLDDK), (478, 424, 58, 6, MAROONLT), (506, 412, 64, 6, MAROON), (536, 402, 68, 6, MAROONLT))):
        p.fall(F, f"mantle{r}", back(px, py, w), (0, 1, -0.5), n, 34, 26, c, "body")
    saddle(p); sickles(p); wing(p)
    spurs(p, C.shins(p, SHIN, CLAWC, r=1.1, scute=SHINDK, L=84, claw=34))
    E0, W = (36, -34, 2), (0.86, -0.5, 0.06); half = (19 * H.s, 18.5 * H.s)
    m.brow(k, H, F.tree, E0, W, [(-1.3, 0.0), (-0.5, 0.56), (0.4, 0.98), (1.25, 1.16)], half, [3.4 * p.u, 5.6 * p.u, 5.4 * p.u, 2 * p.u], "#54170F", f=0.7)
    m.build(k, skin(p, H), voxel=0.0085, smooth=4, band=0.009, wband=0.04)
    E = av.eye_places(k, H, E0, W)
    eye = av.round_eye([(0, "#FFF8E4"), (0.6, "#FBEFD0"), (1, "#E2C890")], INK, INK, at=(-0.16, -0.04), size=0.45, glint=((-0.34, 0.16, 0.18),))
    k.eye_states(lambda s: av.lay_eyes(k, s, E, half, CUT, eye, FACE, INK, rimwide=1.2, shut=1.0, line=0.19, rings=24, segs=72))
    k.export(out_path)


if __name__ == "__main__":
    cocosor(*args())
