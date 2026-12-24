# Eelektrik (No. 603) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/eelektrik.py -- <the export's Eelektrik.glb> <out.glb>
# From its two pictures: an eel with a drain for a mouth. A ring of red lips round a cross of teeth, a pale eye set in a yellow link,
# fins like paddles above and below, and a long dark coil with a cream underside going down to a red fan. In the picture's
# pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BLUE, BLUELT, BLUEDK, CREAM, CREAMLT, CREAMDK, RED, REDDK, GOLD, GOLDDK, WHITE, INK = "#3E5C88", "#6E8CB8", "#243A5C", "#E8E0A8", "#FBF6D2", "#B0A668", "#D85C62", "#96343C", "#F4CC3A", "#BE9420", "#F6F6F2", "#17131A"
B = L_.Short(262, 520, 0.00192, 0.88); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def eelektrik(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLUE: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    M = [(170, 250), (212, 226), (262, 212), (312, 216), (352, 240), (372, 282), (362, 332), (322, 384), (272, 428), (244, 466), (256, 498), (296, 506), (346, 482), (366, 472)]; R = [58, 63, 60, 52, 46, 42, 39, 36, 31, 25, 21, 17, 17, 13]; BN = "body"
    A("front", T([(208, 229, 0.0)] + [(*p, 0.0) for p in M[2:4]], [57] + R[2:4], 40), "head"); A("coil", T([(*p, -0.004 * max(0, i - 4)) for i, p in enumerate(M[2:11])], R[2:11], 40)); A("end", T([(*p, -0.028) for p in M[9:]], R[9:], 30), "tail")
    # lips like a hose's end, a cross of teeth within
    c = np.array(at(150, 262, 0.0)); ax = unit(*(-E * 0.86 - UP * 0.22 + N * 0.46)); J("lips", lathe(c - ax * 34 * Q, ax, [(0, 0), (57 * Q, 0), (61 * Q, 22 * Q), (58 * Q, 48 * Q), (50 * Q, 60 * Q), (42 * Q, 58 * Q), (38 * Q, 48 * Q), (0, 48 * Q)], seg=48), "head", RED); J("maw", lathe(c + ax * 13 * Q, ax, [(0, 0), (39 * Q, 0), (39 * Q, 6 * Q), (0, 7 * Q)], seg=40), "head", WHITE, "shell"); s = unit(*np.cross(ax, UP)); u = np.cross(s, ax); u = u if u[2] > 0 else -u
    for i, a in enumerate((0.72, -0.72)):
        d = s * math.cos(a) + u * math.sin(a); e = np.cross(ax, d); J(f"cross{i}", hull([c + d * x * 37 * Q + e * y * 6.5 * Q + ax * z * Q for x in (-1, 1) for y in (-1, 1) for z in (17, 21.5)], merge=1), "head", INK, "shell")
    [J(f"nostril{i}", ell(c + ax * 22 * Q + u * 47 * Q + s * x * Q, (4 * Q,) * 3, sub=3), "head", REDDK) for i, x in enumerate((-9, 9))]
    # paddles, each ribbed
    rib = lambda p, q, w=3: ([p, (q[0] - w, q[1]), (q[0] + w, q[1])], CREAMDK); pad(b, B, "crest", soft([(192, 166), (178, 126), (162, 82), (168, 54), (188, 42), (212, 40), (236, 50), (248, 72), (246, 104), (240, 162)]), 0.0, CREAM, "head", thick=0.026, fields=[rib((206, 164), (184, 46)), rib((224, 164), (222, 44))])
    for s_, o in ((1, 0.108), (-1, -0.108)):
        pad(b, B, f"paddle{s_}", soft([(232, 282), (256, 284), (272, 312), (278, 346), (266, 370), (236, 378), (214, 364), (210, 336), (218, 304)]), lambda x, y, s_=s_, o=o: o + s_ * 0.0008 * (y - 290), CREAM, "body", thick=0.024, fields=[rib((242, 284), (232, 374)), rib((250, 284), (260, 370))])
    for j, (y0, lean) in enumerate(((-0.028, 0.0),)):
        pad(b, B, "fan", soft([(346, 494), (322, 484), (316, 458), (326, 426), (352, 412), (392, 408), (430, 420), (460, 452), (448, 474), (420, 492), (380, 502)]), lambda x, y: -0.028 + 0.0004 * (x - 350), RED, "tail", thick=0.024, fields=[([(352, 472), (346, 412), (352, 411)], REDDK), ([(362, 470), (402, 410), (408, 412)], REDDK), ([(370, 474), (458, 448), (460, 454)], REDDK)])
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    # the underside: whatever faces the inside of its coil
    S = np.array([[*p] for p in M], float); 
    def under(P):
        x = X(P); q = np.concatenate([S[i] + (S[i + 1] - S[i]) * f for i in range(len(S) - 1) for f in np.linspace(0, 1, 9)[:-1]]).reshape(-1, 2); i = np.argmin(((x[:, None] - q[None]) ** 2).sum(2), 1); t = np.gradient(q, axis=0); t = t / np.linalg.norm(t, axis=1)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1); r = np.interp(np.arange(len(q)) / 8.0, np.arange(len(R)), R); return ((x - q[i]) * n[i]).sum(1) / r[i], i / 8.0
    b.paint(lambda P: (lambda a: smoothstep(0.40, 0.46, a[0]) * smoothstep(1.2, 1.9, a[1]) * smoothstep(10.6, 10.0, a[1]))(under(P)), CREAM); b.paint(lambda P: (lambda a: 0.5 * smoothstep(0.75, 1.0, a[0]) * smoothstep(1.4, 2.0, a[1]) * smoothstep(10.6, 10.0, a[1]))(under(P)), CREAMDK)
    [b.paint(lambda P, x=x, y=y, r=r: smoothstep(1.06, 0.94, np.hypot((X(P)[:, 0] - x) / r, (X(P)[:, 1] - y) / (r * 0.95))), GOLD) for x, y, r in ((327, 215, 15), (372, 246, 12.5), (377, 300, 13))]
    b.paint(lambda P: smoothstep(1.2, -1.2, U.apart(X(P), [(184, 278), (190, 262), (200, 246), (198, 222), (210, 198), (232, 194), (248, 210), (262, 214), (264, 228), (250, 240), (242, 258), (222, 276), (206, 276), (196, 286)])), GOLD, on=["front", "coil"])
    b.build(voxel=0.0066, smooth=4, band=0.003, wband=0.045)
    EYE = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
    def look(u, v):
        q = np.hypot(u, v); c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot((u + 0.02) / 0.2, v / 0.24) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(226, 236, 0.0), N * 0.98 - E * 0.1), (at(226, 236, 0.0), -N * 0.98 - E * 0.1)], (0.030, 0.037), EYE, look, GOLD, rimwide=1.1, cut=(0.25, 0.4), shut=0.85, lw=0.22); k.export(out)


if __name__ == "__main__":
    eelektrik(*args())
