# Delfinel (Carpathia No. 10129, Water) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/delfinel.py -- <the export's Delfinel.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10129-Delfinel.jpg) and its brief (CP-dex-3, "129"): a dolphin calf
# at the top of its leap, one arc from a laughing beak over a round brow and back down to its flukes; slate grey above, cream
# from its chin to its tail, a few cream freckles; one bold bright eye a side; a back fin that curls over like a snail; and
# the small wave it leaps out of, which its brief names. The drops that fly round it in the picture are left out.
#
# It stands on the frame of stiucuta.py (Swim: the picture as the front camera sees it) and calutmar.py's column, as
# delfinora.py does, which it grows into; the paddles are somnel.py's. WAVE = False builds it without its wave.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, sheet, srgb, inside, smoothstep, unit, spline, outward, sibling, args

s = sibling("stiucuta"); column = sibling("calutmar").column; paddle = sibling("somnel").paddle; spots = sibling("guvizel").spots
Swim, flesh, soft, UPZ, EYE, K = s.Swim, s.flesh, s.soft, s.UPZ, s.EYE, s.K
ramp, mix, tint, tress, build, surface_of, lay_eyes, steady = s.ramp, s.mix, s.tint, s.tress, s.build, s.surface_of, s.lay_eyes, s.steady

WAVE = True
C = dict(grey="#80939B", deep="#647883", lite="#9DB0B7", belly="#EFE9CC", low="#CBB9A4", mouth="#6B3540", tongue="#E98C86", ink="#17222E", sea="#4C9CCB", seadk="#2F74A6", sealt="#86C6E6", foam="#E6F1F4", foamlow="#B9D6E2")
W = Swim(540, 400, 1250, -24, off=(0.0, 0.0, 0.345), tilt=4)
PAIRS = [(334, 398, 422, 166), (390, 472, 524, 190), (455, 516, 612, 250), (520, 548, 667, 340), (562, 578, 695, 440), (588, 612, 694, 535), (603, 645, 668, 640), (612, 668, 656, 672)]


def bright(u, v):
    """A great merry eye: white at its sides, a deep slate iris that lightens below, its pupil, two glints."""
    c = np.tile(srgb("#F6F9FA"), (len(u), 1)); q = np.hypot((u + 0.06) / 0.74, (v - 0.02) / 0.94); c[q < 1] = srgb("#1A2A3C"); c[(q < 0.84) & (v < -0.12)] = srgb("#5E7E90")
    c[np.hypot((u + 0.06) / 0.42, (v - 0.08) / 0.56) < 1] = srgb("#0E1825"); c[np.hypot((u + 0.26) / 0.27, (v - 0.42) / 0.27) < 1] = srgb("#FFFFFF"); c[np.hypot((u - 0.2) / 0.13, (v + 0.42) / 0.13) < 1] = srgb("#DCEAF0")
    return c


ROUND = soft([(-1.0, -0.1), (-0.86, 0.5), (-0.45, 0.92), (0.05, 1.0), (0.55, 0.86), (0.92, 0.4), (1.0, -0.15), (0.84, -0.66), (0.4, -0.96), (-0.1, -1.0), (-0.6, -0.84), (-0.92, -0.5)], 60)


def add_wave(k):
    """The wave it leaps out of: a crown of water thrown up round its tail, high on its two sides and low before and behind,
    whose lip turns over into foam."""
    c = C; o = W.deep(560, 806, 0.0); X, Y = s.R, K; nu, nv = 109, 13; o = o * (1, 1, 0)
    bump = lambda a, m, w: np.exp(-((np.angle(np.exp(1j * (a - math.radians(m)))) / math.radians(w)) ** 2))
    def at(u, v):
        a = 2 * math.pi * u; left, right = bump(a, 172, 46), bump(a, 8, 36)
        h = 0.045 + 0.13 * left + 0.095 * right + (0.007 * np.sin(9 * a + 0.6) + 0.006 * np.sin(14 * a)) * (0.5 + left + right)
        out_ = 1.0 - 0.16 * np.sin(v * math.pi * 0.9) + (0.2 + 0.26 * left + 0.12 * right) * smoothstep(0.55, 1.0, v); z = h * (np.sin(np.clip(v / 0.84, 0, 1) * math.pi / 2) - 0.3 * smoothstep(0.84, 1.0, v) * (0.4 + left))
        return o + X * (0.152 * out_ * np.cos(a))[..., None] + Y * (0.106 * out_ * np.sin(a))[..., None] + UPZ * (z + 0.002)[..., None]
    V, F = sheet(at, nu, nv, 0.013); u, v = np.repeat(np.linspace(0, 1, nu), nv), np.tile(np.linspace(0, 1, nv), nu); a = 2 * math.pi * u; col = []
    for side in (1, 0):
        q = ramp(v, [(0, c["seadk"]), (0.35, c["sea"]), (0.7, c["sealt"]), (1, c["sealt"])] if side else [(0, c["sea"]), (0.5, c["sea"]), (1, c["sealt"])])
        q = mix(q, c["sealt"] if side else c["seadk"], 0.75 * smoothstep(0.25, 0.4, np.sin(11 * a + 5 * v)) * smoothstep(0.1, 0.25, v) * smoothstep(0.62, 0.5, v)); col.append(mix(q, c["foam"], smoothstep(-0.03, 0.03, v - 0.72 - 0.1 * np.sin(10 * a + 0.8) - 0.05 * np.sin(6 * a))))
    S_ = outward((V, F)); P = np.array(S_[0]); mid = 0.5 * (V[:nu * nv] + V[nu * nv:]); inner = ((V[:nu * nv] - o) * (1, 1, 0) * (mid - o)).sum(1) < ((mid - o) * (1, 1, 0) * (mid - o)).sum(1); first = inner.mean() < 0.5
    tint(k, "crown", S_, np.vstack([col[0], col[1]] if first else [col[1], col[0]]), "root", surface="crystal")
    th = np.linspace(0, 2 * math.pi, 40, endpoint=False); rows = [(1.0, 0.0), (0.94, 0.02), (0.6, 0.032), (0.3, 0.036)]; D = np.array([o + X * 0.15 * f * math.cos(t) + Y * 0.104 * f * math.sin(t) + UPZ * z for f, z in rows for t in th] + [o, o + UPZ * 0.036]); m = 40
    F = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(3) for j in range(m)] + [[4 * m, (j + 1) % m, j] for j in range(m)] + [[4 * m + 1, 3 * m + j, 3 * m + (j + 1) % m] for j in range(m)]
    tint(k, "pool", outward((D, F)), np.array([srgb(c["seadk"] if f > 0.9 else c["foam"] if (f < 0.65 and math.sin(5 * t + f * 9) > 0.2) else c["sea"]) for f, z in rows for t in th] + [srgb(c["seadk"]), srgb(c["foam"])]), "root", surface="crystal")


def calf(src, out):
    c = C; k = Kit(src, coat="skin")
    cord = column(W, PAIRS, [(0.3, "head"), (1.5, "body"), (4.4, "body"), (6.4, "tail"), (7.0, "tail")], slim=0.97); wide = lambda q: float(np.interp(q, [0, 2, 5, 7], [0.9, 0.86, 0.84, 0.8]))
    k.add("trunk", flesh(cord, 0.35, 7, wide), c["grey"], "body")
    k.add("melon", W.form([(272, 262, 292, 322, 44), (288, 220, 314, 338, 72), (318, 186, 342, 356, 94), (364, 163, 382, 380, 108), (426, 157, 424, 398, 114)], sq=2.0, seg=30), c["grey"], "head")
    k.add("beak", W.form([(236, 264, 240, 309, 28), (254, 257, 260, 317, 36), (278, 257, 288, 324, 43), (312, 262, 322, 328, 54)], sq=2.05, seg=26), c["grey"], "head")
    k.add("jaw", W.form([(268, 350, 273, 386, 24), (288, 352, 296, 405, 38), (316, 348, 326, 412, 50), (348, 340, 356, 418, 66), (382, 340, 390, 428, 82)], sq=2.05, seg=26), c["belly"], "head")
    for sd in (1, -1):
        g = lambda P: P if sd > 0 else [W.flip(p) for p in P]
        k.add(f"cheek{sd}", ell(g([W.at(392, 292, 0.05)])[0], (0.036, 0.06, 0.055)), c["grey"], "head")
    k.paint(lambda P: 0.8 * smoothstep(75, 20, np.abs(cord.near(P)[1])) * smoothstep(1.6, 3.6, cord.k[cord.near(P)[0]]), c["deep"], on=["trunk"])
    k.paint(W.region([(282, 230), (320, 180), (390, 158), (440, 165), (400, 205), (340, 222), (300, 250)], edge=20), c["lite"])
    k.paint(W.region([(352, 322), (385, 312), (420, 316), (450, 336), (474, 368), (494, 404), (540, 430), (585, 434), (618, 453), (636, 484), (624, 501), (641, 526), (649, 560), (642, 596), (630, 642), (618, 676), (590, 670), (572, 600), (540, 585), (460, 545), (370, 490), (300, 430), (245, 410), (250, 350), (300, 372)], edge=4), c["belly"])
    k.paint(lambda P: W.region([(560, 572), (600, 588), (646, 584), (650, 620), (630, 680), (590, 680)], edge=7)(P), c["low"]); k.paint(lambda P: 0.7 * W.region([(300, 408), (330, 398), (356, 384), (350, 410), (330, 424), (400, 480), (470, 520), (560, 566), (520, 580), (380, 510), (290, 430)], edge=5)(P), c["low"])
    # the open mouth, cut through from side to side: its corner is where the picture has it on the near cheek
    G = [W.own(x, y, d) for x, y, d in ((205, 300, 0), (238, 310, 0.012), (274, 326, 0.024), (318, 326, 0.04), (352, 318, 0.056), (374, 311, 0.064), (366, 332, 0.062), (346, 352, 0.054), (320, 370, 0.042), (298, 374, 0.03), (280, 364, 0.02), (262, 350, 0), (205, 350, 0))]
    n = len(G); V = np.array([W.put(np.array((sd * 0.12, q[1], q[2]))) for sd in (1, -1) for q in G]); mid = [W.put(np.array((sd * 0.12, *np.mean(G, 0)[1:]))) for sd in (1, -1)]
    cap = [(i, (i + 1) % n) for i in range(n)]; k.add("gape", outward((np.vstack([V, mid]), [[a, b_, n + b_, n + a] for a, b_ in cap] + [[2 * n, b_, a] for a, b_ in cap] + [[2 * n + 1, n + a, n + b_] for a, b_ in cap])), c["mouth"], "head", carve=True)
    k.paint(W.region([(232, 309), (250, 316), (274, 327), (318, 327), (354, 319), (376, 311), (368, 334), (348, 354), (322, 370), (300, 375), (288, 371), (280, 358), (272, 342), (245, 325)], edge=2.5, smooth=False), c["mouth"])
    tree = surface_of(k, 0.0058, 4); share = lambda V: cord.share(cord.k[cord.near(np.asarray(V))[0]])
    # ---- the open mouth: its dark, the tongue, the line of its lip
    k.add("tongue", W.form([(284, 356, 288, 387, 16), (300, 340, 310, 390, 32), (326, 326, 340, 384, 44)], seg=20), c["tongue"], "head", fuse=False, surface="skin")
    W.line(k, tree, "smile", [(352, 319), (366, 313), (378, 306), (386, 305)], [1.2, 3.6, 3.8, 1.2], c["ink"], "head")
    spots(W, k, tree, "freckle", [(460, 317, 12, 9, 10), (481, 306, 6, 5.5, 0), (484, 326, 6, 5.5, 0), (640, 460, 9, 11, -10), (657, 452, 5.5, 5.5, 0), (650, 494, 6.5, 6.5, 0), (663, 474, 5, 5, 0)], c["belly"], share, lift=0.003)
    # ---- fins
    T = (c["grey"], c["lite"], c["deep"])
    P = [W.at(x, y) for x, y in ((560, 262), (606, 226), (652, 214), (678, 238), (672, 272), (646, 280), (630, 262), (640, 244), (654, 250))]
    V, t, w = tress(P, [q / 1250 for q in (50, 46, 39, 33, 28, 23, 20, 18, 14)], W.N, 0.5, seg=16, per=7); tint(k, "curl", V, mix(ramp(t, [(0, c["grey"]), (0.4, c["grey"]), (0.75, c["deep"]), (1, c["deep"])]), c["lite"], 0.6 * np.exp(-((w - 0.2) / 0.35) ** 2) * smoothstep(0.05, 0.15, t) * smoothstep(0.5, 0.35, t)), "dorsal", surface="skin")
    for sd, bone in ((1, "finR"), (-1, "finL")):
        g = lambda P: P if sd > 0 else [W.flip(p) for p in P]
        paddle(k, f"flipper{sd}", g([W.at(504, 382, 0.076), W.at(526, 434, 0.112), W.at(552, 484, 0.128), W.at(570, 514, 0.136)]), [0.02, 0.036, 0.031, 0.022], W.way((0.9, 0.35, -0.1), sd), bone, T, end=0.75)
    hold = lambda V: {"tail": 0.7 + 0 * V[:, 0], "body": 0.3 + 0 * V[:, 0]}
    paddle(k, "flukenear", [W.at(640, 652, 0.0), W.at(664, 690, 0.045), W.at(688, 730, 0.08), W.at(698, 768, 0.092)], [0.022, 0.036, 0.036, 0.02], W.way((0.35, 1, -0.3)), "tail", T, share=hold, end=0.75)
    paddle(k, "flukefar", [W.at(638, 652, 0.0), W.at(604, 686, -0.045), W.at(566, 718, -0.08), W.at(538, 738, -0.1)], [0.022, 0.036, 0.033, 0.018], W.way((-0.35, 1, -0.3)), "tail", T, share=hold, end=0.75)
    k.weigh = cord.weigh(["body"])
    if WAVE: add_wave(k)
    build(k, voxel=0.0058, smooth=4, band=0.012, wband=0.03)
    E = W.eyes(k, 410, 268, 0.09, (0.88, 0.46, 0.06), reach=0.0024)
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.0275, 0.0315), ROUND, bright, c["grey"], c["ink"], rimwide=1.13, shut=1.0, line=0.15, rings=24, segs=80))
    k.export(out)


if __name__ == "__main__":
    calf(*args())
