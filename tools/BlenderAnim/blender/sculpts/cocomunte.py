# Cocomunte, the capercaillie cock (Carpathia No. 10093), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py), on the frame of the standing birds (porumbel.py and cocosel.py, through sibling):
#   blender --background --factory-startup --python sculpts/cocomunte.py -- <the export's Cocomunte.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10093-Cocomunte.jpg) and its brief (CP-dex-2b, "93. Cocomunte: a
# capercaillie cock"): a mountain grouse in full display: the neck stretched up and thick with grey feathers, a beard
# ruffled under the open pale bill, great red brows that end in two flames; a breast like green enamel, blue at its torn
# edge; slate wings let down and half open, their long feathers spread beside its shaggy black legs; and behind it all the
# fan of its tail, wide as the bird is tall, three rows of round feathers one within another, crossed by a broken white band
# and edged with white. Its call's pale rings are an effect and are left to the battle.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, tri, unit, spline, outward, args, sibling

b = sibling("porumbel")
C, av, m, Fur, look, plume, mix, I = b.C, b.av, b.m, b.Fur, b.look, b.plume, b.mix, b.I
ROUND, LEAF, FINGER, UP, OVAL = b.ROUND, b.LEAF, b.FINGER, b.UP, b.OVAL
BODY, BODYDK, NECK, NECKLT, NECKDK, HEADC = "#29323D", "#1B2028", "#364350", "#54677A", "#242D38", "#42525F"
GREEN, GREENLT, TEAL, BLUE = "#0F9C5E", "#3BE08E", "#0F5F56", "#17324A"
WINGC, WINGLT, WINGDK, COVERT, COVERTLT, QUILL, QUILLDK = "#4A5866", "#5C6C7B", "#262D34", "#5F6B77", "#98A4B0", "#434A54", "#292D33"
FAN, FANDK, FANMID, FANIN, WHITE = "#232E3B", "#19212B", "#34435F", "#4B5969", "#D3DAE1"
RED, REDLT, REDDK, BEAK, BEAKLT, BEAKDK = "#D9322C", "#F0604E", "#A11E20", "#A9A892", "#CFCDB8", "#77766A"
MOUTH, TONGUE, TOE, CLAW, INK = "#3A1218", "#C96A66", "#6A6362", "#2E2B2E", "#0E0E12"
RIGHT = np.array([0.853, 0.522, 0])                                     # across the picture of the game's front camera
U, X0, GROUND, YAW = 0.00099, 525, 910, 8.5


def trunk(p):
    p.ball("body", 500, 606, (142, 178, 122), BODY, "body", rot=(-28, 0, 0))
    p.ball("breast", 418, 536, (134, 126, 132), BODY, "body", rot=(-12, 0, 0))
    p.ball("rump", 622, 594, (92, 120, 72), BODY, "tail", rot=(8, 0, 0))
    p.d.add("neckroot", tube([p.at(424, 470), p.at(430, 390)], [106 * p.u, 82 * p.u]), NECK, "body")
    p.d.add("neck", tube([p.at(426, 440), p.at(434, 360), p.at(438, 290), p.at(438, 236)], [94 * p.u, 73 * p.u, 64 * p.u, 60 * p.u]), NECK, "head")
    for s, n, px in ((1, "R", 530), (-1, "L", 500)):
        o = np.array([80 * s, 0, 0]) * p.u; f = p.at(0, 0) * 0 + np.array([0, (6, -40)[s < 0], 0]) * p.u
        p.d.add(f"thigh{n}", tube([p.at(px, 670) + o * 0.9, p.at(px, 730) + o * 1.03, p.at(px + 6, 790) + o * 1.08 + f * 0.4, p.at(px, 846) + o * 1.1 + f, p.at(px, 872) + o * 1.1 + f], [r * p.u for r in (76, 58, 38, 28, 22)]), BODYDK, f"leg{n}")


def head(p):
    k = p.k; H = m.Head(p.d.out(p.at(438, 214)), -12, 29, p.u * 1.2)
    k.add("skull", H.put(ell((0, 4, 2), (54, 60, 51))), HEADC, "head")
    k.add("muzzle", H.put(ell((0, -40, -6), (30, 30, 27))), HEADC, "head")
    av.beak(H, k, "beaklow", [(0, -44, -20), (0, -70, -29), (0, -94, -34)], [21, 16, 3], [(0, BEAKDK), (0.5, BEAK), (1, BEAKLT)], wide=1.05)
    av.beak(H, k, "beak", [(0, -42, 2), (0, -74, 16), (0, -102, 13), (0, -112, -7)], [25, 22, 13.5, 1.8], [(0, BEAKDK), (0.35, BEAK), (0.7, BEAKLT), (1, BEAK)], wide=0.92)
    k.add("mouth", outward(H.put(tube([(0, -36, -9), (0, -66, -8), (0, -84, -7)], [24, 18, 4], seg=16))), MOUTH, "head", fuse=False, surface="skin")
    k.add("tongue", outward(H.put(tube([(0, -52, -17), (0, -74, -21), (0, -90, -26)], [9.5, 8.5, 3], seg=12))), TONGUE, "head", fuse=False, surface="skin")
    return H


def beard(p, H):
    """The beard, ruffled out in a wedge under the bill, dark on the neck's grey."""
    T = ((0, 0.7), (0.3, 1), (0.6, 0.82), (0.85, 0.42), (1, 0.03))
    for j, (n, w, z, L, fw) in enumerate(((6, 74, -34, 92, 0.42), (5, 56, -36, 82, 0.75), (3, 30, -36, 62, 1.0))):
        for i, a in enumerate(np.radians(np.linspace(-w, w, n))):
            L_ = L * (1 - 0.16 * (i % 2)); s, c = math.sin(a), math.cos(a); d = unit(s * fw * 1.1, -c * fw, -1); o = np.array([s * 30, -12 - c * (26 + 6 * j), z])
            P = [H.at(*(o + d * L_ * t + np.array([s, -c, 0]) * 12 * math.sin(math.pi * t))) for t in (0, 0.34, 0.68, 1)]
            plume(p.w, f"beard{j}{i}", "head", P, 17 * H.s, look([(0, "#141920"), (0.6, "#1F2730"), (1, "#36424F")]), H.way(s, -c, 0.35), T, 11 * H.s, tilt=8, n=6)


def brows(p, H):
    """The great red brow over each eye, swollen, ending behind in two flames."""
    for s in (1, -1):
        q = lambda *P: [H.at(x * s, y, z) for x, y, z in P]; r = lambda *R: [v * H.s for v in R]
        S = [outward(tube(q((29, -47, 20), (41, -38, 33), (49, -20, 39), (51, 0, 36), (50, 14, 26)), r(7, 12.5, 15, 14, 8), seg=14, per=5))]
        for L, R in (([(48, -2, 38), (52, 24, 40), (55, 46, 52), (56, 58, 74)], (13, 11.5, 8, 2.6)), ([(50, 4, 28), (54, 26, 24), (57, 46, 28), (58, 58, 41)], (10, 9, 6, 2.4))):
            S.append(m.tress(q(*L), r(*R), H.way(s, 0, 0.1), 0.66, seg=12, per=5)[0])
        V, G = m.melt(p.k, S, 0.0042, 2); a = (V - H.o) @ H.M / H.s
        m.tint(p.k, f"brow{'ab'[s < 0]}", (V, G), m.ramp(np.clip((a[:, 2] - 18) / 36, 0, 1), [(0, REDDK), (0.4, RED), (1, REDLT)]), "head", surface="skin")


def skin(p, H):
    def f(P, D):
        x, px, py = p.seen(P); q = (P - H.o) @ H.M / H.s; a = p.d.back(P) / p.u; th = np.degrees(np.arctan2(a[:, 0], -a[:, 1] - 20)); D = np.array(D)
        hd = np.linalg.norm(q / (66, 70, 62), axis=1) < 1.0; bd = (~hd) & (py > 454)
        # the breast: a shield of green enamel, blue toward its torn edge, light where it swells
        e = np.abs(th); w = np.interp(py, [430, 480, 540, 600, 640, 668], [66, 70, 66, 52, 32, 8]) + 4 * tri(py / 24.0)
        sh = inside(e - w, 2.5) * bd * (a[:, 1] < 30)
        t = np.clip(np.hypot(th / 62, (py - 520) / 124), 0, 1); G = m.ramp(t, [(0, GREEN), (0.42, GREEN), (0.72, TEAL), (1, BLUE)])
        D = mix(D, G, sh)
        gl = np.exp(-((py - 506 - 0.006 * th ** 2 - 5 * tri(th / 9.0)) / 15) ** 2 - ((th + 2) / 30) ** 4)
        D = mix(D, GREENLT, gl * sh * 0.8)
        D = mix(D, NECKDK, (~hd) * (py < 430) * smoothstep(0.2, 0.9, a[:, 1] / 70) * 0.6)
        return mix(D, HEADC, hd * 1.0)
    return f


def feathers(p, F):
    lie = dict(flick=0.14, ridge=0.15, wild=0.3, sharp=0.9, thick=6 * p.u, lift=5 * p.u); way = (0, -0.03, -1)
    G = [[(0, NECKDK), (0.4, a), (0.85, c), (1, c)] for a, c in ((NECK, NECKLT), ("#303C48", "#4A5B6C"))]
    # the neck, fall over fall down to a collar on the breast
    for i, (px, f0, b0, r, n, L, bone, o) in enumerate(((424, 418, 404, 104, 12, 50, "body", 0), (430, 376, 368, 84, 10, 46, "head", 12), (436, 336, 330, 70, 9, 44, "head", -8), (438, 298, 292, 65, 9, 40, "head", 10), (438, 262, 254, 62, 8, 36, "head", -6))):
        b.graded(p, F, f"neck{i}", p.ring(px, f0, b0, r, r, -186 + o, 186 + o, 25), way, n, L, 30, G[i % 2], bone, 20 + i, **lie)

    # the torn hem of the green, and the belly's dark feathers
    b.graded(p, F, "hem", p.ring(420, 612, 520, 134, 128, -62, 62, 17, dip=1.2), (0, 0.1, -1), 7, [40, 54, 84, 54, 40], 36, [(0, TEAL), (0.5, "#134A56"), (1, BLUE)], "body", 50, **lie)
    for n, x, px, dy in (("R", 88, 530, 6), ("L", -88, 500, -40)):
        s = 1 if x > 0 else -1
        for r, (py, R, c, L, g) in enumerate(((846, 28, 6, 32, 1.0), (806, 35, 6, 38, 0.6), (760, 48, 7, 42, 0.2), (716, 62, 7, 42, 0.0))):
            line = [p.d.out(p.at(px, py) + np.array([x + s * math.cos(a) * R, dy * g + math.sin(a) * R, 0]) * p.u) for a in np.radians(np.linspace(-170, 175, 15))]
            p.fall(F, f"trouser{n}{r}", line, (0.12 * s, 0.05, -1), c, L, 22, ("#1D222A", "#2C343E")[r % 2], f"leg{n}", lift=3 * p.u, ridge=0.16, flick=0.2)


def wing(p):
    w = C.Fold(p.right, I((520, 510))[0], I((830, 830))[0], (128, 172, 200, 222, 240, 256), 150, sag=(10, 40))
    Q = [look([(0, QUILLDK), (0.4, a), (0.9, c), (1, "#7B8591")], heart=[(0, QUILLDK), (1, "#2B3036")], shade=0.26) for a, c in ((QUILL, "#5E6771"), ("#474D57", QUILL))]
    w.row("quill", 6, I((600, 650), (740, 610)), I((662, 808), (722, 856), (786, 888), (846, 884), (864, 846), (846, 800)), 38, Q, -8, step=4, shape=((0, 0.45), (0.2, 0.75), (0.5, 1), (0.74, 0.9), (0.9, 0.56), (1, 0.05)), thick=14)
    T = [look([(0, WINGDK), (0.4, a), (0.84, c), (1, COVERTLT)], bars=[(0.93, 1.01, COVERTLT)], shade=0.2) for a, c in ((COVERT, "#8A97A4"), ("#6C7783", COVERT))]
    w.row("second", 6, I((570, 620), (730, 600)), I((606, 752), (654, 764), (704, 764), (752, 746), (784, 712), (790, 670)), 33, T, 10, step=3, thick=14)
    v = b.Shield(p, (495, 500), 39, [(-10, 0), (6, 26), (52, 70), (110, 82), (190, 76), (262, 52), (314, 22), (326, 0)], [(-12, -8), (0, -34), (30, -78), (70, -110), (120, -130), (190, -122), (256, -82), (310, -28), (326, -6)], (122, 168, 198, 216, 232, 240), tuck=(12, 46))
    v.add("wing", lambda u: m.ramp(np.clip(u / 320, 0, 1), [(0, WINGLT), (0.4, WINGC), (0.62, "#56636F"), (1, "#66727E")]), ((112, 128, WINGDK), (152, 200, WINGDK)), lobes=5, deep=20, skew=-16, n=52, thick=22)


def tail(p):
    """The fan, three rows of round feathers on both of its faces, turned to both of the game's cameras."""
    o = p.d.out(p.at(668, 566)); n = unit(0.5, -0.83, 0.1); T_ = ((0, 0.16), (0.3, 0.42), (0.58, 0.76), (0.8, 1), (0.91, 0.9), (0.97, 0.62), (1, 0.24))
    r = lambda a: np.interp(a, [-26, 0, 30, 60, 85, 110, 135, 162], [262, 284, 312, 344, 350, 330, 282, 214])
    def put(name, a, L, h, col, off, bend=0.0):
        q = math.radians(a); e = RIGHT * math.cos(q) + UP * math.sin(q)
        P = [o + e * L * p.u * t + n * (off + 26 * t ** 2 + bend * math.sin(math.pi * t)) * p.u for t in (0, 0.34, 0.67, 1)]
        plume(p.w, name, "tail", P, h * p.u, col, n if off >= 0 else -n, T_, 11 * p.u, tilt=5, n=8)
    white = lambda t0, t1, tip, c0, c1: look([(0, FANDK), (0.35, c0), (0.8, c1), (1, c1)], bars=[(t0, t1, WHITE)] + ([(tip, 1.01, WHITE)] if tip else []), shade=0.16)
    A = np.linspace(-26, 162, 13)
    for i, a in enumerate(A):
        j = 0.03 * (-1) ** i; put(f"fan{i}", a, r(a), 42, white(0.62 + j, 0.7 + j, 0, FANMID, FAN), (i - 6) * 1.6)
    for sg in (1, -1):
        for i, a in enumerate(np.linspace(-18, 152, 9)):
            put(f"mid{'fb'[sg < 0]}{i}", a, r(a) * 0.6, 35, white(0, 0, 0.9, "#2A3750", FANMID), sg * (16 + 2 * (i % 2)))
        for i, a in enumerate(np.linspace(-10, 142, 7)):
            put(f"in{'fb'[sg < 0]}{i}", a, r(a) * 0.37, 29, white(0, 0, 0.86, FANIN, "#5A6979"), sg * (30 + 2 * (i % 2)))


def cocomunte(src, out_path):
    k = Kit(src, coat="fur"); p = b.Left(k, U, X0, GROUND, YAW)
    trunk(p); H = head(p); beard(p, H); brows(p, H); F = Fur(k, 0.0076, 4, seed=93)
    feathers(p, F); wing(p); tail(p)
    for side, s, px, dy, turn in (("R", 1, 530, 6, 4), ("L", -1, 500, -40, -8)):
        o = lambda py, x, y=0.0: p.at(px, py) + np.array([x * s, y, 0]) * p.u
        av.leg(p.d, "shin", side, o(856, 88, dy), o(872, 88, dy + 4), o(p.g - 13, 88, dy), [q * p.u for q in (15, 15, 14, 15)], TOE, CLAW, L=80 * p.u, r=13.5 * p.u, claw=32 * p.u, turn=turn)
    m.build(k, skin(p, H), voxel=0.0076, smooth=4, band=0.009, wband=0.024)
    E = av.eye_places(k, H, (46, -28, 7), (0.84, -0.54, 0.02))
    eye = av.round_eye([(0, "#E0B070"), (0.5, "#B9824A"), (1, "#7C5230")], INK, INK, at=(-0.08, 0.0), size=0.56, glint=((-0.3, 0.32, 0.24), (0.26, -0.34, 0.12)))
    k.eye_states(lambda s: av.lay_eyes(k, s, E, (18.5 * H.s, 18.5 * H.s), OVAL, eye, "#6A7C8B", INK, rimwide=1.22, shut=1.05, line=0.2, rings=24, segs=72))
    k.export(out_path)


if __name__ == "__main__":
    cocomunte(*args())
