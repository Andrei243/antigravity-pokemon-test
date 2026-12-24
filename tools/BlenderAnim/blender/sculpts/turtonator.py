# Turtonator (No. 776) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/turtonator.py -- <the export's Turtonator.glb> <out.glb>
# From its two pictures, which show it from behind: a turtle that is a mine. The shell a yellow star in a red frame with dark spikes set
# round a burning cross, a visor of the same star over a scowl and a hooked beak, a pale soft front it does not like seen,
# and a tail of red boxes. Its front is laid out here as its back is there, on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
RED, REDLT, REDDK, YEL, YELLT, YELDK, SPIKE, SPIKELT, SPIKEDK, HIDE, HIDELT, HIDEDK, WHITE, INK = "#DC4E58", "#F08A8E", "#98283A", "#F2DC3A", "#FBF08E", "#BCA01C", "#5A3632", "#805450", "#3A201E", "#B4B49C", "#D6D6C2", "#828470", "#FAFAF6", "#17131A"
B = L_.Short(280, 540, 0.00196, 0.88); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def stone(b, n, P, bone, base, light, dark, merge=3, surface="shell"):
    """A block with flat faces from its corners, each face shaded by the way it looks."""
    V, F = hull(P, merge=merge); V = np.array(V); K = np.zeros((len(V), 3)); L = unit(*(N * 0.55 - E * 0.25 + UP * 0.6))
    for f in F:
        q = V[list(f)]; m = np.cross(q[1] - q[0], q[2] - q[0]); a = float(np.clip((m / max(1e-12, np.linalg.norm(m))) @ L, -1, 1)); K[list(f)] = srgb(base) * (1 - abs(a)) + srgb(light if a > 0 else dark) * abs(a)
    b.add(n, (V, F), None, bone, tint=K, fuse=False, surface=surface)


def sharp(P, f=0.12):
    """A line's corners kept: each is two points close by."""
    P = [np.array(p, float) for p in P]; O = [P[0]]
    for a, p, c in zip(P, P[1:], P[2:]): O += [p + (a - p) * f, p + (c - p) * f]
    return O + [P[-1]]


def ringed(c, rs, zs, n=10, q=0.2, sq=1.0):
    return [np.array(c) + (E * math.cos(a) + N * math.sin(a) * sq) * r * Q - UP * z * Q for r, z in zip(rs, zs) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1] + q]


def turtonator(src, out):
    k = Kit(src, coat="scales"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=HIDE: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("belly", ell(at(280, 350, 0.03), (104 * Q, 84 * Q, 116 * Q), sub=5)); A("breast", ell(at(276, 278, 0.03), (84 * Q, 66 * Q, 70 * Q), sub=5)); A("neck", T([(272, 250, 0.02), (262, 206, 0.075), (252, 178, 0.115)], [56, 45, 42], 34), "head"); A("head", ell(at(248, 158, 0.13), (52 * Q, 52 * Q, 42 * Q), sub=5), "head")
    # the shell on its back: an eight-pointed star in a red frame
    c = np.array(at(292, 312, -0.115)); d = unit(*(-N * 0.97 + UP * 0.20)); s = unit(*np.cross(UP, d)); u = np.cross(d, s); st = lambda R, r, z, q=0.0: [c + (s * math.cos(i * math.pi / 8 + q) + u * math.sin(i * math.pi / 8 + q)) * (R if i % 2 == 0 else r) * Q + d * z * Q for i in range(16)]
    def ringed_star(n, A_, B_, col, lt, dk, base=0):
        for i in range(16):
            j = (i + 1) % 16; stone(b, f"{n}{i}", [A_[i], A_[j], B_[i], B_[j]] + [p - d * 0.03 for p in (A_[i], A_[j], B_[i], B_[j])], "body", col, lt, dk, 1)
    J("core", lathe(c - d * 78 * Q, d, [(0, 0), (110 * Q, 8 * Q), (150 * Q, 34 * Q), (162 * Q, 66 * Q), (150 * Q, 78 * Q), (0, 80 * Q)], seg=48), "body", REDDK, "shell"); ringed_star("rim", st(206, 170, -26), st(200, 158, 14), RED, REDLT, REDDK); ringed_star("frame", st(200, 158, 14), st(172, 122, 44), RED, REDLT, REDDK); ringed_star("gold", st(172, 122, 44), st(96, 70, 70), YEL, YELLT, YELDK); stone(b, "goldtop", st(96, 70, 70) + st(96, 70, 30) + [c + d * 80 * Q], "body", YEL, YELLT, YELDK, 2)
    for i in range(8):
        big = i % 2 == 0; a = i * math.pi / 4 + math.pi / 8 + 0.0; v = s * math.cos(a) + u * math.sin(a); g_ = np.cross(d, v); R0 = 84 if big else 128; p = c + v * R0 * Q + d * (62 if big else 44) * Q; L = 132 if big else 62; w = 40 if big else 25; tip = p + unit(*(v * 0.75 + d * 0.72)) * L * Q; stone(b, f"spike{i}", [p + v * h * w * 1.25 * Q + g_ * k_ * w * Q for h, k_ in ((1, 0), (0.25, 0.9), (-1, 0.12), (-1, -0.12), (0.25, -0.9))] + [p + v * h * w * 1.1 * Q + g_ * k_ * w * 0.8 * Q - d * 26 * Q for h, k_ in ((1, 0), (0.25, 0.9), (-1, 0), (0.25, -0.9))] + [tip], "body", SPIKE, SPIKELT, SPIKEDK, 2)
        if big: stone(b, f"flame{i}", [c + d * 76 * Q + g_ * k_ * 12 * Q for k_ in (-1, 1)] + [c + v * 74 * Q + d * 66 * Q + g_ * k_ * 30 * Q for k_ in (-1, 1)] + [c + v * 112 * Q + d * 56 * Q + g_ * k_ * 40 * Q for k_ in (-1, 1)] + [c + v * 60 * Q + d * 84 * Q, c + v * 60 * Q + d * 40 * Q], "body", RED, REDLT, REDDK, 2)
    # the visor: the star again, laid over its brow
    o = np.array(at(246, 116, 0.115)); d2 = unit(*(UP * 0.93 + N * 0.36)); s2 = unit(*np.cross(UP, N)) * -1; s2 = unit(*(E - d2 * (E @ d2))); u2 = np.cross(d2, s2); u2 = u2 if u2 @ N > 0 else -u2; RV = [108, 66, 84, 58, 84, 66, 108, 58, 84, 58, 84, 58]; star2 = lambda f, z: [o + (s2 * math.cos(i * math.pi / 6) + u2 * math.sin(i * math.pi / 6) * 0.86) * RV[i] * f * Q + d2 * z * Q for i in range(12)]
    P0, P1, P2 = star2(1.0, 0), star2(0.70, 20), star2(0.26, 32)
    for i in range(12):
        j = (i + 1) % 12; stone(b, f"visor{i}", [P0[i], P0[j], P1[i], P1[j]] + [p - d2 * 0.022 for p in (P0[i], P0[j], P1[i], P1[j])], "head", RED, REDLT, REDDK, 1); stone(b, f"visorb{i}", [P1[i], P1[j], P2[i], P2[j]] + [p - d2 * 0.03 for p in (P1[i], P1[j], P2[i], P2[j])], "head", YEL, YELLT, YELDK, 1)
    stone(b, "visorc", P2 + [p - d2 * 0.03 for p in P2] + [o + d2 * 40 * Q], "head", SPIKE, SPIKELT, SPIKEDK, 2)
    # the beak in its yellow edge
    h0 = np.array(at(246, 176, 0.225)); stone(b, "beakb", [h0 + E * x * Q - UP * y * Q + N * z * Q for x, y, z in ((-26, -10, -14), (26, -10, -14), (-19, 14, -10), (19, 14, -10), (0, 44, 6), (0, -12, 14), (0, 16, 26), (0, 10, -34))], "head", YEL, YELLT, YELDK, 2); stone(b, "beak", [h0 + E * x * Q - UP * y * Q + N * z * Q for x, y, z in ((-14, -8, 6), (14, -8, 6), (-11, 12, 10), (11, 12, 10), (0, 40, 12), (0, -9, 24), (0, 14, 36), (0, 6, -10))], "head", SPIKE, SPIKELT, SPIKEDK, 2)
    # arms with one hook each, legs, red feet, the tail of boxes
    for t, w in (("L", -1), ("R", 1)):
        A("arm" + t, T([(280 + 76 * w, 290, 0.05), (280 + 118 * w, 322, 0.11), (280 + 122 * w, 350, 0.155), (280 + 96 * w, 346, 0.20), (280 + 78 * w, 316, 0.21)], [40, 32, 27, 20, 1.5], 30), "arm" + t); A("leg" + t, T([(280 + 58 * w, 420, 0.03), (280 + 72 * w, 476, 0.06)], [56, 42], 32), "leg" + t); f0 = np.array(at(280 + 74 * w, 540, 0.08)); stone(b, "foot" + t, [f0 + E * x * w * Q + N * z * Q + UP * y * Q for x, z, y in ((-44, 40, 0), (4, 58, 0), (48, 36, 0), (46, -34, 0), (-42, -34, 0), (-32, 20, 58), (30, 18, 62), (28, -24, 58), (-28, -24, 54), (2, 40, 34))], "leg" + t, RED, REDLT, REDDK, 2); [stone(b, f"cuff{t}{i}", [f0 + (E * math.cos(a_) * 36 + N * math.sin(a_) * 32) * Q + UP * 50 * Q for a_ in (h - 0.5, h + 0.5)] + [f0 + (E * math.cos(h) * 45 + N * math.sin(h) * 40) * Q + UP * 88 * Q, f0 + (E * math.cos(h) * 24 + N * math.sin(h) * 20) * Q + UP * 48 * Q], "leg" + t, RED, REDLT, REDDK, 1) for i, h in enumerate(np.linspace(0, 2 * math.pi, 7)[:-1])]
    for i, (x, y, d_, r) in enumerate(((286, 470, -0.14, 34), (320, 492, -0.21, 38), (366, 506, -0.28, 42))): q = np.array(at(x, y, d_)); m = [[math.cos(0.5 + i * 0.3), math.sin(0.5 + i * 0.3)]]; e1 = E * m[0][0] + N * m[0][1]; e2 = N * m[0][0] - E * m[0][1]; stone(b, f"box{i}", [q + (e1 * a_ + e2 * b_ + UP * c_ * 0.8) * r * Q for a_ in (-1, 1) for b_ in (-1, 1) for c_ in (-1, 1)] + [q + (e1 * a_ + e2 * b_) * r * 1.18 * Q for a_, b_ in ((1, 0), (-1, 0), (0, 1), (0, -1))], "tail" if i else "body", RED, REDLT, REDDK, 2)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(lambda P: 0.45 * smoothstep(400, 470, X(P)[:, 1]), HIDEDK, on=["belly", "leg"]); b.paint(lambda P: 0.45 * np.exp(-((X(P)[:, 0] - 262) / 50) ** 2 - ((X(P)[:, 1] - 306) / 36) ** 2) * (dep(P) > 0.1), HIDELT, on=["belly", "breast"]); b.paint(lambda P: 0.5 * smoothstep(1.4, 0.3, np.abs(((X(P)[:, 1] - 300 - 0.0016 * (X(P)[:, 0] - 278) ** 2) % 42) - 21)) * (dep(P) > 0.08) * (np.abs(X(P)[:, 0] - 278) < 70) * (X(P)[:, 1] > 270), HIDEDK, on=["belly", "breast"])
    b.build(voxel=0.0076, smooth=4, band=0.0035, wband=0.04)
    EYE = [(-0.98, -0.45), (0.0, 0.2), (0.95, 0.75), (0.95, 0.0), (0.5, -0.75), (-0.2, -0.95), (-0.7, -0.85)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); q = np.hypot((u + 0.02) / 0.42, (v + 0.12) / 0.52); c[q < 1] = srgb(SPIKE); c[q < 0.5] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(276, 168, 0.2), N * 0.93 + E * 0.32), (at(218, 168, 0.2), N * 0.93 - E * 0.32)], (0.041, 0.037), EYE, look, HIDE, rimwide=1.14, cut=(0.2, 0.3), shut=0.9, lw=0.22); k.export(out)


if __name__ == "__main__":
    turtonator(*args())
