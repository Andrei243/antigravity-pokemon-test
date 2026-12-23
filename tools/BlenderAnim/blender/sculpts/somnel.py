# Somnel (Carpathia No. 10117, Water) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/somnel.py -- <the export's Somnel.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10117-Somnel.jpg) and its brief (CP-dex-3, "117"): a small smooth
# catfish that is always half asleep: a broad flat head that is a third of it, a mouth from one side of it to the other hanging
# open over a pale lip, eyes under lids that have come half way down; a deep pale belly under an olive back; a body that
# narrows and swings away to a tail of two soft lobes; fleshy paddles for fins, two long whiskers that fall in curves and
# taper, two short ones on its chin, and one bubble at the corner of its mouth, its snore.
#
# It stands on the frame of stiucuta.py (Swim: the picture as the front camera sees it) and keeps the eyes and lips of
# somnoros.py, which it grows into. ball is guvizel.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args

s = sibling("stiucuta"); ball = sibling("guvizel").ball
Swim, soft, UPZ, EYE, K = s.Swim, s.soft, s.UPZ, s.EYE, s.K
ramp, mix, tint, tress, build, surface_of, lay_eyes, steady = s.ramp, s.mix, s.tint, s.tress, s.build, s.surface_of, s.lay_eyes, s.steady

C = dict(olive="#5C5C3C", back="#4A4A31", lit="#737350", lid="#7A7955", lip="#D2D0A2", belly="#BDBC8C", low="#938E6A", fin="#56563A", finlit="#6E6D4A", findk="#43432D", mouth="#33281D", tongue="#94705C", ink="#14150F", whisk="#7F7C54", whiskdk="#5B5A3B", nose="#2E2E1F")
W = Swim(500, 510, 1400, -29, off=(0.0, 0.0, 0.208))
H = W.turned(376, 470, 0.05, -4)


def drowsy(u, v):
    """The half of a pale eye that shows under its lid: a dark pupil up against the lid, a glint."""
    c = np.tile(srgb("#E8E8CE"), (len(u), 1)); c[v < -0.42] = srgb("#BFC0A0"); c[np.hypot((u + 0.02) / 0.4, (v - 0.3) / 0.62) < 1] = srgb("#13150D"); c[np.hypot((u + 0.2) / 0.13, (v - 0.12) / 0.18) < 1] = srgb("#FFFFFF")
    return c


HALF = soft([(-1.0, 0.36), (-0.5, 0.44), (0.0, 0.44), (0.5, 0.4), (1.0, 0.28), (0.88, -0.3), (0.5, -0.76), (0.0, -0.95), (-0.5, -0.8), (-0.9, -0.3)], 56)


def paddle(k, name, P, r, axis, bone, tones, f=0.34, seg=16, share=None, end=0.7):
    """A fleshy fin through places, broad and round at its end, lit down its middle."""
    a = np.linspace(0, math.pi / 2, 9)[1:]; g = np.concatenate([np.linspace(0, end, 11), end + (1 - end) * np.sin(a)]); q = np.interp(g, np.linspace(0, 1, len(r)), r) * np.concatenate([np.ones(11), np.cos(a)])
    L = spline(P, n=61); V, t, w = tress(np.stack([np.interp(g * 60, np.arange(61), np.asarray(L)[:, i]) for i in range(3)], -1), list(q), axis, f, seg=seg, per=1); tint(k, name, V, mix(ramp(t, [(0, tones[2]), (0.35, tones[0]), (1, tones[0])]), tones[1], 0.8 * np.exp(-((w + 0.15) / 0.4) ** 2) * smoothstep(0.15, 0.4, t) * smoothstep(1.0, 0.75, t)), bone, share=share, surface="skin")


def catfish(src, out):
    c = C; k = Kit(src, coat="skin"); hold = W.hold([(380, "head"), (480, "body"), (640, "body"), (810, "tail")])
    k.add("trunk", W.form([(410, 318, 410, 694, 150), (460, 300, 462, 716, 176), (520, 294, 526, 728, 182), (590, 322, 598, 724, 162), (660, 374, 668, 700, 132), (730, 434, 738, 652, 98), (796, 478, 800, 600, 64), (850, 492, 850, 566, 40)], sq=2.05), c["olive"], "body")
    B = lambda *a, **q: ball(k, H, *a, **q)
    B("skull", 0.0, 0.0, 0.022, (0.146, 0.142, 0.088), c["olive"], "head"); B("nape", -0.07, 0.0, 0.03, (0.148, 0.12, 0.098), c["olive"], "head"); B("jaw", 0.006, 0.0, -0.052, (0.139, 0.137, 0.09), c["olive"], "head"); B("gullet", -0.045, 0.0, -0.082, (0.142, 0.145, 0.108), c["olive"], "head")
    B("orb", 0.068, 0.098, 0.064, (0.038, 0.04, 0.037), c["olive"], "head", both=True)
    bare = surface_of(k, 0.008, 4); on = lambda path, d=0.0: [W.cast(bare, x, y, lift=d)[0] for x, y in path]
    UP = [(228, 486), (256, 470), (300, 456), (352, 454), (406, 464), (446, 482), (472, 496)]; LO = [(232, 494), (264, 511), (308, 520), (356, 522), (404, 518), (444, 508), (470, 500)]
    k.add("lipup", tube(on(UP), [0.007, 0.0105, 0.0125, 0.013, 0.0125, 0.0105, 0.007], seg=12), c["back"], "head"); k.add("liplow", tube(on(LO), [0.007, 0.0115, 0.0145, 0.0155, 0.0145, 0.0115, 0.007], seg=12), c["lip"], "head")
    # ---- the hide: olive, darker down the back, a lit brow; pale from the lip back to the tail
    def edge(P):
        q = W.back(P); return q[:, 2] - np.interp(q[:, 1], [-0.31, -0.2, -0.13, -0.085, -0.045, 0.0, 0.05, 0.3], [-0.05, -0.066, -0.066, -0.052, 0.012, 0.024, 0.014, 0.014])
    k.paint(lambda P: smoothstep(0.02, 0.09, edge(P) - 0.03) * smoothstep(0.02, -0.06, W.back(P)[:, 1]), c["back"])
    k.paint(lambda P: 0.8 * inside(np.linalg.norm((H.back(P) - (0.0, 0.02, 0.1)) / (0.085, 0.075, 0.05), axis=1) - 1, 0.3), c["lit"], on=["skull", "nape"])
    k.paint(lambda P: inside(edge(P), 0.0045), c["belly"], on=["trunk", "skull", "nape", "jaw", "gullet"]); k.paint(lambda P: smoothstep(0.008, -0.008, W.back(P)[:, 2] + np.interp(W.back(P)[:, 1], [-0.3, -0.15, 0, 0.1, 0.2], [0.075, 0.1, 0.085, 0.07, 0.06])), c["low"])
    k.paint(lambda P: inside(np.linalg.norm((H.back(P) * (1, 1, 1) - np.stack([0.098 * np.sign(H.back(P)[:, 0]), 0 * P[:, 0] + 0.071, 0 * P[:, 0] + 0.072], 1)) / (0.043, 0.05, 0.04), axis=1) - 1, 0.12), c["lid"], on=["orb"])
    tree = surface_of(k, 0.0062, 4)
    W.bar(k, tree, "gape", [(236, 487, 3), (268, 487, 11), (312, 487, 19), (356, 488, 21), (402, 490, 17), (440, 494, 9), (464, 498, 2)], c["mouth"], "head", lift=0.004, sides=(1,), per=7)
    W.bar(k, tree, "tongue", [(302, 498, 2), (330, 497, 8), (364, 498, 9.5), (400, 499, 7), (424, 500, 1.5)], c["tongue"], "head", lift=0.0068, sides=(1,), per=7)
    W.line(k, tree, "smirk", [(470, 497), (496, 492), (516, 484), (524, 476)], [3, 4, 4, 1], c["ink"], "head", sides=(1,)); W.line(k, tree, "smirkfar", [(231, 488), (224, 482), (221, 474)], [3, 4, 1], c["ink"], "head", sides=(1,))
    W.line(k, tree, "gill", [(588, 432), (600, 478), (596, 524), (574, 556), (548, 566)], [0.8, 4.5, 5, 4.5, 0.8], c["ink"], "head", share=hold); W.line(k, tree, "chin", [(300, 540), (340, 549), (384, 546)], [0.8, 3.6, 0.8], c["low"], "head", sides=(1,))
    for i, x in enumerate((376, 300)): W.line(k, tree, f"nostril{i}", [(x - 6, 437), (x, 430), (x + 7, 434)], [2, 5.5, 2], c["nose"], "head", sides=(1,))
    # ---- fins, all of them flesh
    T = (c["fin"], c["finlit"], c["findk"])
    paddle(k, "dorsal", [W.at(500, 318), W.at(560, 306), W.at(620, 322), W.at(662, 362), W.at(692, 408)], [0.012, 0.03, 0.037, 0.03, 0.008], W.N, "body", T, f=0.4, share=hold)
    paddle(k, "nub", [W.at(720, 456), W.at(752, 450), W.at(782, 466), W.at(794, 482)], [0.008, 0.021, 0.02, 0.006], W.N, "body", T, f=0.45, share=hold)
    paddle(k, "lobeup", [W.at(838, 528), W.at(868, 484), W.at(896, 446), W.at(914, 424)], [0.02, 0.029, 0.036, 0.034], W.N, "tail", T, f=0.36)
    paddle(k, "lobelow", [W.at(838, 522), W.at(868, 548), W.at(888, 578), W.at(898, 594)], [0.02, 0.027, 0.031, 0.029], W.N, "tail", T, f=0.36)
    for sd, bone in ((1, "finR"), (-1, "finL")):
        g = lambda P: P if sd > 0 else [W.flip(p) for p in P]
        paddle(k, f"pectoral{sd}", g([W.at(596, 536, 0.108), W.at(620, 576, 0.14), W.at(642, 622, 0.158), W.at(656, 652, 0.165)]), [0.022, 0.034, 0.036, 0.032], W.way((0.9, 0.3, -0.1), sd), bone, T)
        paddle(k, f"pelvic{sd}", g([W.at(566, 706, 0.05), W.at(598, 728, 0.066), W.at(634, 746, 0.076), W.at(654, 752, 0.08)]), [0.016, 0.022, 0.024, 0.02], UPZ, "body", T, share=hold)
    paddle(k, "anal", [W.at(700, 672), W.at(736, 670), W.at(770, 654), W.at(796, 638)], [0.014, 0.021, 0.024, 0.02], W.N, "body", T, share=hold)
    # ---- whiskers: two long ones that fall and turn out, two short on the chin
    e0 = lambda x, y: (W.cast(tree, x, y)[0] - W.o) @ K
    a, b = e0(466, 484), e0(238, 482)
    for i, p in enumerate(([(462, 482, a - 0.012), (488, 508, a + 0.016), (508, 562, a + 0.04), (526, 630, a + 0.06), (552, 698, a + 0.07), (598, 756, a + 0.06), (652, 782, a + 0.03), (712, 768, a - 0.02)],
                           [(242, 480, b - 0.012), (218, 508, b + 0.008), (202, 560, b + 0.018), (194, 626, b + 0.02), (186, 690, b + 0.01), (174, 738, b - 0.005), (152, 760, b - 0.015), (126, 760, b - 0.03)])):
        r = np.interp(np.linspace(0, 1, len(p)), [0, 0.12, 0.5, 0.8, 1], [0.0135, 0.012, 0.0105, 0.0078, 0.0016]); V, t, _ = tress([W.deep(*q) for q in p], list(r), None, 1.0, seg=10, per=7); root = np.array(W.deep(*p[0]))
        def hang(P, root=root): g = 0.55 * smoothstep(0.04, 0.3, np.linalg.norm(np.asarray(P) - root, axis=1)); return {"head": 1 - g, "body": g}
        tint(k, f"whisker{i}", V, ramp(t, [(0, c["whisk"]), (0.55, c["whisk"]), (1, c["whiskdk"])]), "head", share=hang, surface="skin")
    for i, p in enumerate(([(284, 556), (270, 584), (266, 612)], [(406, 558), (420, 588), (424, 618)])):
        q, m = W.cast(tree, *p[0]); d = (q - W.o) @ K; V, t, _ = tress([q - m * 0.008, W.deep(*p[1], d + 0.016), W.deep(*p[2], d + 0.014)], [0.0082, 0.0074, 0.002], None, 1.0, seg=9, per=5); tint(k, f"barb{i}", V, np.tile(srgb(c["whisk"]), (len(t), 1)), "head", surface="skin")
    # ---- its bubble
    o = W.deep(158, 308, b + 0.0); V, F = ell(o, (0.03, 0.03, 0.03), sub=4); n = (V - o) / 0.03; X = np.cross(UPZ, EYE); X /= np.linalg.norm(X); Y = np.cross(EYE, X); u, v = n @ X, n @ Y
    col = np.tile(srgb("#BFE0E4"), (len(V), 1)); col = mix(col, "#C6B8E6", smoothstep(0.0, 0.7, u - 0.3 * v)); col = mix(col, "#A8DCC8", 0.8 * smoothstep(0.2, 0.8, -v)); col = mix(col, "#8FB2C6", smoothstep(0.82, 0.96, np.hypot(u, v))); col = mix(col, "#FFFFFF", smoothstep(0.05, -0.05, np.hypot((u + 0.38) / 0.27, (v - 0.42) / 0.2) - 1))
    tint(k, "bubble", outward((V, F)), col, "head", surface="shell")
    V, t, _ = tress([o + X * 0.014 - Y * 0.02, o + X * 0.022 - Y * 0.031, o + X * 0.024 - Y * 0.041], [0.012, 0.007, 0.0015], None, 1.0, seg=9, per=4); tint(k, "bubbletail", V, np.tile(srgb("#B4C9DE"), (len(t), 1)), "head", surface="shell")
    k.weigh = W.weigh(["head", "body"], hold)
    build(k, voxel=0.0062, smooth=4, band=0.01, wband=0.022)
    E = []
    for sd in (1, -1):
        w = H.way((0.3, 0.95, 0.02), sd); q = H.put(np.array((0.099 * sd, 0.07, 0.059))) + w * 0.036; E.append((steady(k, q, w, reach=0.0024), w))
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.0305, 0.03), HALF, drowsy, c["lid"], c["ink"], rimwide=1.15, shut=0.98, line=0.17, rings=24, segs=80))
    k.export(out)


if __name__ == "__main__":
    catfish(*args())
