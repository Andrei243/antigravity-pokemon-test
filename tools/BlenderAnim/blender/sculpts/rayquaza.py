# Rayquaza (No. 384) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/rayquaza.py -- <the export's Rayquaza.glb> <out.glb>
# From its two pictures: an emerald serpent of the sky lying in one great coil with its head reared over it. The body is a
# chain of lengths parted by black seams, marked with yellow rings and lines; plates edged in red stand from it; the head is
# a long wedge with its jaws open, two great blade horns and two shorter ones along the jaw; two small arms with white claws
# hang below the neck, and the tail ends in a fan edged in red. Laid out in the picture's pixels on lugia.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, slab, smoothstep, inside, unit, spline, frames, outward, srgb, args, sibling

U = sibling("lugia"); D = U.D; C = U.C; g = D.g; S_ = sibling("skarmory")
GREEN, GREENLT, GREENDK, YELLOW, BLACK, RED, REDDK = "#2E9E5B", "#4FC07C", "#1B6E3E", "#F0D23C", "#16201B", "#E2475A", "#B02C3E"
MOUTH, TONGUE, WHITE, INK = "#C24A5E", "#EE8FA0", "#EEF1EE", "#131715"
B = U.Board(152, 446, 0.002, 0.0); Q = B.q; at = B.at
S_.B, S_.Q = B, Q                                                                     # skarmory.py's blades on this board
# the body from the tail's root round the coil to the head: pixels, depth, radius in pixels
PATH = [(392, 342, -0.2, 11), (338, 300, -0.205, 15), (272, 266, -0.19, 19), (196, 254, -0.165, 22), (112, 262, -0.115, 25), (52, 288, -0.045, 28), (24, 330, 0.035, 30), (48, 374, 0.115, 32), (112, 392, 0.155, 33), (176, 374, 0.15, 33), (218, 330, 0.115, 33), (238, 278, 0.08, 34), (240, 226, 0.045, 34), (214, 182, 0.03, 32), (164, 158, 0.045, 30), (120, 160, 0.06, 29)]


def serpent(b, n=390, seg=56):
    """The body as one tube: its skin, its seams and its marks are colours of its own points."""
    P = [at(x, y, d) for x, y, d, r in PATH]; L = np.array(spline([tuple(p) for p in P], per=60)); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); T = s[-1]; k = np.linspace(0, T, n); L = np.stack([np.interp(k, s, L[:, i]) for i in range(3)], 1)
    kn = [s[min(i * 60, len(s) - 1)] for i in range(len(PATH))]; R = np.interp(k, kn, [p[3] for p in PATH]) * Q * 1.04; t = k / T; cuts = np.array([0.085, 0.175, 0.27, 0.36, 0.455, 0.55, 0.645, 0.735, 0.82, 0.9])
    TT, X, Y = frames(L); up = np.array([0, 0, 1.0]); V, K = [], []; G_, H_, LT, DK, Y_, BK = [srgb(c) for c in (GREEN, GREENLT, GREENLT, GREENDK, YELLOW, BLACK)]
    for i in range(n):
        w = T_ = TT[i]; o = up - w * (up @ w); o /= np.linalg.norm(o) + 1e-9; q = np.cross(w, o); a = np.linspace(0, 2 * math.pi, seg, endpoint=False); j = np.abs(cuts - t[i]).min(); r = R[i] * (1 - 0.09 * np.exp(-(j / 0.0032) ** 2) + 0.022 * np.exp(-((j - 0.011) / 0.005) ** 2)); V.append(L[i] + r * (np.outer(np.cos(a), o) + np.outer(np.sin(a), q)))
        c = np.tile(G_, (seg, 1)); m = np.clip(np.cos(a), 0, 1)[:, None] * 0.35; c = c * (1 - m) + H_ * m; m = np.clip(-np.cos(a), 0, 1)[:, None] * 0.55; c = c * (1 - m) + DK * m
        # between two seams: a yellow ring on each flank, a pair of lines on the lengths of the neck
        e = np.searchsorted(cuts, t[i]); lo, hi = (cuts[e - 1] if e else 0.0), (cuts[e] if e < len(cuts) else 1.0); f = (t[i] - lo) / (hi - lo)
        for side in (1, -1):
            v = (np.angle(np.exp(1j * (a - side * 1.12)))) * R[i]
            if e % 2 == 0 and 0 < e < len(cuts) - 1:
                h = np.hypot((f - 0.5) * (hi - lo) * T / (0.3 * (hi - lo) * T), v / (0.62 * R[i])); y = np.exp(-((h - 1) / 0.17) ** 4)
            else:
                y = np.exp(-((np.abs(v) - 0.2 * R[i] * (1 + 0.7 * math.sin(f * math.pi))) / (0.085 * R[i])) ** 4) * float(smoothstep(0.06, 0.12, np.array(f)) * smoothstep(0.94, 0.88, np.array(f)))
            y = np.asarray(y)[:, None]; c = c * (1 - y) + Y_ * y
        m = math.exp(-(j / 0.0042) ** 4); c = c * (1 - m) + BK * m; K.append(c)
    V.append(L[:1] - TT[0] * R[0] * 0.5); V.append(L[-1:] + TT[-1] * R[-1] * 0.4); K += [K[0][:1], K[-1][:1]]; F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(n - 1) for j in range(seg)] + [[n * seg, (j + 1) % seg, j] for j in range(seg)] + [[n * seg + 1, (n - 1) * seg + j, (n - 1) * seg + (j + 1) % seg] for j in range(seg)]
    return outward((np.concatenate(V), F)), np.clip(np.concatenate(K), 0, 1), L, R


def edged(b, name, O, d, bone, thick=0.014, rim=5.5):
    """A plate on the picture's plane from its outline in pixels, edged in red."""
    c = np.mean(O, 0); P = lambda o: [((x - c[0]) * Q, (c[1] - y) * Q) for x, y in o]; E = np.array(O, float) - c; I = [tuple(c + e * max(0.1, 1 - rim / np.linalg.norm(e))) for e in E]
    b.add(name + "rim", slab(P(O), at(c[0], c[1], d), B.E, (0, 0, 1), thick), RED, bone, fuse=False, surface="scales"); b.add(name, slab(P(I), at(c[0], c[1], d), B.E, (0, 0, 1), thick * 1.7), GREEN, bone, fuse=False, surface="scales")


def rayquaza(src, out):
    k = Kit(src, coat="scales"); b = g.Bird(k); (V, F), K, L, R = serpent(b)
    b.add("serpent", (V, F), None, "body", tint=K, fuse=False, surface="scales")
    edged(b, "plate0", [(58, 352), (66, 326), (122, 326), (132, 368), (62, 372)], 0.12, "body"); edged(b, "plate1", [(38, 398), (112, 404), (122, 420), (106, 446), (44, 432)], 0.145, "body")
    edged(b, "plate2", [(60, 224), (110, 220), (124, 250), (118, 274), (46, 268)], -0.135, "body"); edged(b, "plate3", [(228, 176), (246, 198), (296, 206), (294, 276), (262, 292), (244, 240)], 0.0, "body")
    edged(b, "fan0", [(388, 330), (470, 380), (424, 384), (398, 352)], -0.2, "tail", rim=5); edged(b, "fan1", [(384, 340), (400, 350), (436, 404), (404, 410)], -0.19, "tail", rim=5)
    # the arms: a small shoulder, a bent arm and a hand of three claws
    for t, P in (("R", [(246, 244, 0.13), (272, 276, 0.15), (258, 304, 0.18), (226, 310, 0.2)]), ("L", [(206, 240, 0.12), (186, 268, 0.15), (166, 282, 0.18), (142, 284, 0.2)])):
        P = [at(*p) for p in P]; b.add("arm" + t, outward(tube(P, [0.03, 0.0235, 0.02, 0.0225], seg=18, per=8)), GREEN, "arm" + t, fuse=False, surface="scales"); b.add("shoulder" + t, ell(P[0], (0.034, 0.034, 0.034), sub=3), GREENLT, "arm" + t, fuse=False, surface="scales"); e = P[-1]; d = unit(*(e - P[-2]))
        for i, (u, z) in enumerate(((0.75, -0.55), (0.0, -0.45), (-0.8, -0.2))):
            q = unit(*(d * 0.8 + B.N * u * 0.7 + np.array([0, 0, z]))); b.add(f"claw{t}{i}", outward(tube([e, e + q * 0.03, e + q * 0.056, e + q * 0.078], [0.017, 0.016, 0.012, 0.0015], seg=12, per=5)), WHITE, "arm" + t, fuse=False, surface="shell")
    add_head(b)
    CHAIN = ["body", "seg2", "seg4", "seg6", "seg8", "seg10", "head"]
    def along(V):
        """The coil lies still on the body; from its last quarter the neck goes over to the head bone by bone, the tail to its own."""
        def place(v):                                                                  # the share of the way along the line, between its points too
            i = np.clip(((v[:, None] - L[None]) ** 2).sum(2).argmin(1), 1, len(L) - 2); e = L[i + 1] - L[i - 1]; return (i + np.clip(((v - L[i]) * e).sum(1) / (e * e).sum(1) * 2, -1, 1)) / (len(L) - 1)
        t = np.concatenate([place(v) for v in np.array_split(V, 40)]); f = np.clip((t - 0.7) / 0.27, 0, 1) * (len(CHAIN) - 1); w = {n: np.clip(1 - np.abs(f - i), 0, 1) for i, n in enumerate(CHAIN)}; q = 0.8 * smoothstep(0.2, 0.05, t); w["body"] = w["body"] * (1 - q); w["tail"] = q; return w
    root = lambda t: lambda V: {**{n: w * 0.8 for n, w in along(V).items()}, "arm" + t: 0.2}
    sibling("froslass").rig(b, {"serpent": along, "plate3": along, "armR": root("R"), "armL": root("L"), "shoulderR": root("R"), "shoulderL": root("L"), "clawR": root("R"), "clawL": root("L")}, voxel=0.0062, smooth=4, band=0.004, wband=0.03)
    V, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(V.tolist(), F); EYE = [(-1.0, -0.65), (-0.35, 0.0), (0.4, 0.5), (1.0, 0.75), (0.85, -0.1), (0.4, -0.7), (-0.4, -0.9)]; E = []
    def look(u, v):
        c = np.tile(srgb(YELLOW), (len(u), 1)); c[np.hypot((u - 0.05) / 0.26, (v + 0.12) / 0.4) < 1] = srgb(INK); return c
    for s in (1, -1):
        m = unit(*(B.N * s - B.E * 0.3 + np.array([0, 0, 0.35]))); E.append((np.array(tree.ray_cast(Vector(hd(62, 176) + m * 0.4), Vector(-m))[0]), m))
    D.eyes5(b, k.name, E, (0.03, 0.02), EYE, look, GREEN, INK, rim=INK, rimwide=1.42, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


def hd(X, Y, d=0.0):
    """A place on the head, drawn 1.15 times its size about the neck's end."""
    return at(118 + (X - 118) * 1.15, 160 + (Y - 160) * 1.15, 0.06 + d)


def add_head(b):
    A = lambda n, s, c=GREEN, **kw: b.add(n, s, c, "head", **kw)
    A("skull", tube([hd(124, 160), hd(96, 156), hd(64, 172), hd(34, 188), hd(12, 199)], [0.062, 0.066, 0.05, 0.032, 0.007], seg=30, per=8)); A("jaw", tube([hd(112, 172), hd(96, 192), hd(78, 214), hd(66, 226)], [0.046, 0.034, 0.024, 0.006], seg=22, per=8))
    b.paint(lambda P: 0.45 * smoothstep(hd(60, 180)[2], hd(60, 215)[2], P[:, 2]), GREENDK, on=["skull", "jaw"]); b.paint(lambda P: 0.6 * np.exp(-((B.back(P)[0] - np.array([80, 140])) ** 2).sum(1) / 700), GREENLT, on=["skull"])
    o = hd(74, 194); W = [(-0.1, 0.0), (-0.03, 0.034), (0.052, 0.046), (0.062, 0.004), (0.018, -0.046), (-0.006, -0.078), (-0.03, -0.044)]; b.add("maw", slab(W, o, B.E, (0, 0, 1), 0.052), MOUTH, "head", fuse=False)
    b.add("tongue", outward(B.flat(tube([hd(98, 190), hd(84, 202), hd(72, 214)], [0.0145, 0.0155, 0.004], seg=14, per=6), 0.06, 2.0)), TONGUE, "head", fuse=False)
    for s in (1, -1):
        for i, (x, y, L) in enumerate(((18, 204, 0.034), (40, 196, 0.022), (74, 222, -0.024))):
            p = hd(x, y, 0.02 * s); b.add(f"fang{i}{s}", outward(tube([p + (0, 0, L * 0.35), p - (0, 0, L * 0.2), p - (0, 0, L)], [0.0085, 0.007, 0.001], seg=10)), WHITE, "head", fuse=False, surface="shell")
    # two great blades of horns, a pair of shorter ones along the jaw, the yellow line of the brow
    st = [(0, GREEN), (0.5, GREENLT), (1, GREEN)]
    for n, P, w, d in (("hornL", [(82, 146), (70, 104), (48, 58), (28, 20)], 17, -0.045), ("hornR", [(110, 142), (160, 112), (206, 82), (262, 50)], 17, 0.055), ("spurR", [(116, 170), (134, 196), (158, 246)], 11, 0.085), ("spurL", [(100, 172), (112, 190), (122, 214)], 8, -0.03)):
        S_.blade(b, n, [(118 + (x - 118) * 1.0, y, 0.06 + d) for x, y in P], w, st, "head", thick=0.017, peak=0.55, surface="scales")
    for s in (1, -1):
        b.add(f"line{s}", outward(tube([hd(112, 128, 0.02 * s), hd(84, 128, 0.024 * s), hd(56, 152, 0.022 * s)], [0.003, 0.0055, 0.0025], seg=8, per=8)), YELLOW, "head", fuse=False, surface="scales")


if __name__ == "__main__":
    rayquaza(*args())
