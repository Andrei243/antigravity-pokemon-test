# Toedscruel (No. 949) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/toedscruel.py -- <the export's Toedscruel.glb> <out.glb>
# From its two pictures: a mushroom that went to the bad. A black hat pulled low with pink blisters under a gilt torn hem, two cold eyes in its
# shade, a snout like a pipe, and a crowd of long cream tentacles dipped in yellow, one of them raised to hit you. In the
# picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BLACK, BLACKLT, BLACKDK, CREAM, CREAMDK, YEL, YELLT, YELDK, PINK, PINKLT, GILT, WHITE, INK = "#36343A", "#5C5862", "#201E24", "#F2F0C4", "#C8C48C", "#ECE048", "#F8F094", "#BCAE22", "#F0AE9C", "#FAD4C8", "#C8A83A", "#FAFAF6", "#17131A"
B = L_.Short(290, 552, 0.00168, 0.90); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def toedscruel(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=CREAM: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("face", T([(318, 120, 0.0), (318, 166, 0.0), (320, 200, 0.0)], [70, 74, 60], 40), "head")
    # the hat: a pointed crown, a brim that waves, cream beneath
    c = np.array(at(316, -12, 0.0)); n_ = 80; wav = lambda a: 9 * math.sin(5 * a + 0.4) + 5 * math.sin(8 * a) - 27 * math.exp(-((a - 1.62) / 0.62) ** 2); prof = [(1, 2), (16, 5), (30, 18), (44, 42), (64, 76), (90, 106), (122, 126), (152, 138), (184, 146)]; under = [(182, 154), (150, 148), (112, 142), (72, 140), (1, 140)]; V = []
    for r, y in prof + under: q = max(0.0, (r - 60) / 124); V += [c + (E * math.cos(a) + N * math.sin(a) * 0.96) * (r + wav(a) * 0.5 * q) * Q - UP * (y + wav(a) * q * 1.2) * Q for a in np.linspace(0, 2 * math.pi, n_ + 1)[:-1]]
    m_ = len(prof) + len(under); F = [[i * n_ + j, (i + 1) * n_ + j, (i + 1) * n_ + (j + 1) % n_, i * n_ + (j + 1) % n_] for i in range(m_ - 1) for j in range(n_)] + [list(range(n_)), [(m_ - 1) * n_ + j for j in range(n_)][::-1]]; V = np.array(V); tint = np.array([srgb(BLACK)] * (len(prof) * n_) + [srgb(CREAM)] * (len(under) * n_)); V, F = outward((V, F)); b.add("hat", (np.array(V), F), None, "head", tint=tint, fuse=False, surface="skin"); J("hem", tube([c + (E * math.cos(a) + N * math.sin(a) * 0.96) * (184 + wav(a) * 0.5) * Q - UP * (150 + wav(a) * 1.2) * Q for a in np.linspace(0, 2 * math.pi, 97)], [5 * Q] * 97, seg=10, per=1), "head", CREAM, "skin")
    # blisters, each with its gilt edge
    for i, (a, r, y, w, h) in enumerate(((0.50, 50, 72, 46, 50), (2.75, 50, 68, 44, 46), (4.71, 46, 74, 46, 46), (1.72, 56, 80, 18, 18))):
        v = E * math.cos(a) + N * math.sin(a) * 0.96; o = c + v * r * Q - UP * y * Q; J(f"blister{i}", ell(o, (w * Q, w * Q, h * Q), sub=5), "head", PINK, "skin")
        if i < 3:
            ax_ = unit(*(v * 0.62 + UP * 0.78)); e1 = unit(*np.cross(ax_, UP)); e2 = np.cross(ax_, e1); J(f"gilt{i}", tube([o - ax_ * 5 * Q + (e1 * math.cos(t) + e2 * math.sin(t)) * (w * 0.985 + 1.5 * math.sin(9 * t)) * Q for t in np.linspace(0, 2 * math.pi, 73)], [3.6 * Q] * 73, seg=8, per=1), "head", YEL, "skin")
    # the pipe of a snout
    J("snout", T([(299, 194, 0.120), (293, 214, 0.150), (284, 238, 0.170), (278, 258, 0.180)], [24, 21, 18, 22], 28), "head", BLACK, "skin"); p0, p1 = np.array(at(284, 238, 0.170)), np.array(at(278, 258, 0.180)); d_ = unit(*(p1 - p0)); e1 = unit(*np.cross(d_, E)); e2 = np.cross(d_, e1); o = p1 + d_ * 15 * Q; J("rim", tube([o + (e1 * math.cos(t) + e2 * math.sin(t)) * 18 * Q for t in np.linspace(0, 2 * math.pi, 33)], [6.5 * Q] * 33, seg=12, per=1), "head", GILT, "skin"); J("bore", ell(o, (15 * Q, 15 * Q, 9 * Q), sub=4), "head", "#7A5A1C", "skin"); [J(f"horn{s}", T([(298 + 6 * s, 190, 0.130), (298 + 22 * s, 190, 0.130), (298 + 30 * s, 182, 0.120)], [13, 10, 1], 16), "head", BLACK, "skin") for s in (-1, 1)]
    # tentacles: cream to the knee, then yellow
    def arm(n, L, R, bone, f0=0.40, f1=0.56):
        P = np.array([at(*p) for p in L]); f = np.linspace(0, len(P) - 1, 60); C = np.stack([np.interp(f, range(len(P)), P[:, j]) for j in range(3)], 1); r = np.interp(f, range(len(P)), R) * Q
        for _ in range(24): C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4
        V, F = outward(tube([p for p in C], list(r), seg=16, per=1)); V = np.array(V); i = np.argmin(np.linalg.norm(V[:, None, :] - C[None], axis=2), 1) / 59; w = smoothstep(f0, f1, i)[:, None]; b.add(n, (V, F), None, bone, tint=srgb(CREAM) * (1 - w) + srgb(YEL) * w, fuse=False, surface="skin")
    for i, (L, bn) in enumerate((([(262, 208, 0.05), (240, 262, 0.08), (238, 380, 0.08), (246, 480, 0.09), (232, 526, 0.10), (212, 540, 0.11)], "legL"), ([(278, 180, -0.06), (266, 260, -0.08), (264, 380, -0.08), (262, 460, -0.075), (240, 486, -0.065), (198, 492, -0.055)], "hindL"), ([(312, 190, -0.03), (306, 280, -0.03), (306, 380, -0.03), (306, 440, -0.03), (308, 474, -0.03)], "hindR"), ([(356, 208, 0.06), (376, 262, 0.11), (366, 380, 0.115), (354, 480, 0.12), (352, 520, 0.13), (358, 546, 0.135)], "legR"), ([(382, 170, 0.0), (408, 250, 0.0), (400, 370, 0.0), (400, 470, 0.005), (422, 506, 0.02), (446, 516, 0.03)], "legR.001"), ([(376, 176, -0.08), (392, 260, -0.10), (386, 380, -0.10), (396, 450, -0.10), (416, 480, -0.09), (434, 486, -0.08)], "hindR.001"), ([(330, 190, -0.09), (344, 270, -0.12), (340, 380, -0.12), (352, 450, -0.12), (372, 470, -0.11)], "hindR"))): R = [13] * (len(L) - 2) + [12, 13]; arm(f"tent{i}", L, R, bn)
    arm("armL", [(264, 206, 0.06), (226, 250, 0.11), (178, 286, 0.14), (140, 272, 0.15), (114, 216, 0.155), (82, 178, 0.155), (68, 200, 0.155), (66, 226, 0.155)], [10, 10, 10, 10, 12, 16, 22, 21], "armL", 0.40, 0.62); arm("armR", [(332, 214, 0.08), (338, 238, 0.13), (350, 262, 0.15), (340, 284, 0.17), (308, 306, 0.175)], [10, 10, 15, 23, 22], "armR", 0.34, 0.50)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(lambda P: 0.35 * smoothstep(150, 120, X(P)[:, 1]), CREAMDK, on=["face"])
    b.build(voxel=0.0066, smooth=4, band=0.0028, wband=0.030)
    EYE = [(-0.98, 0.10), (0.0, 0.42), (0.98, 0.66), (0.85, 0.0), (0.45, -0.52), (-0.1, -0.66), (-0.65, -0.40)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot((u + 0.05) / 0.10, (v - 0.05) / 0.36) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(344, 180, 0.12), N * 0.93 + E * 0.36), (at(256, 183, 0.12), N * 0.76 - E * 0.65)], (0.039, 0.034), EYE, look, CREAM, rimwide=1.08, cut=(0.15, 0.2), shut=0.9, lw=0.22); k.export(out)


if __name__ == "__main__":
    toedscruel(*args())
