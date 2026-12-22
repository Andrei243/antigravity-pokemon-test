# Nailar, the reed bird (Carpathia No. 10196), sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py), with the long legs of starcel.py and the plumes of acvilet.py (through sibling):
#   blender --background --factory-startup --python sculpts/nailar.py -- <the export's Nailar.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10196-Nailar.jpg) and its brief (CP-dex-7, "196. Nailar: the panpipe
# bird"): a tall crane made of cut reeds: its body a bundle of them, their mouths open, bound in a great green leaf; its neck
# an S of jointed cane, a small round face in a hood folded from a leaf, tied under the chin, twigs with new leaves for horns;
# its wings two sets of panpipes, a dozen graded pipes each, held by a carved band and knotted at the wrist, spread and
# cupped forward; leaf-wrapped thighs over thin green jointed legs; a tail of long reed leaves and ears of barley.
#
# nailartale.py takes from here: reed (a pipe with an open mouth and its joints), wing_at (a place on the wing), PIPES (the
# first row of pipes: where each has its mouth and its end), band.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from types import SimpleNamespace
from sculptkit import Kit, ell, tube, lathe, loop, torus, sheet, srgb, inside, smoothstep, tri, unit, spline, outward, args, sibling

W = sibling("starcel")
C, av, m, look, plume, mix, I, stand = W.C, W.av, W.m, W.look, W.plume, W.mix, W.I, W.stand
Picture, ROUND, LEAF, FINGER, UP = W.Picture, W.ROUND, W.LEAF, W.FINGER, W.UP
GRASS = ((0, 0.4), (0.1, 0.66), (0.3, 1), (0.52, 0.94), (0.74, 0.66), (0.9, 0.3), (0.97, 0.1), (1, 0.01))

FACE, FACELT, BLUSH, BEAKC, BEAKDK = "#D6B272", "#E6C78C", "#C98A5A", "#B98A5C", "#8F6440"
GREEN, GREENLT, GREENDK, VEIN = "#5E8A30", "#7FA646", "#3F6220", "#A3BE66"
BANDC, BANDLT, BANDDK = "#44682A", "#7C9C4C", "#2C481A"
PIPE = (("#CD9544", "#EFC47E", "#966226"), ("#B97F38", "#DDAA62", "#845220"))
STEM, STEMLT, STEMDK = "#BBBE7E", "#D9DAA4", "#8E935A"
RIM, BORE, BOREDK = "#E9CC96", "#8A5E34", "#4A311C"
SHIN, SHINDK, CLAWC, EAR, INK = "#7E8F42", "#5B6C2C", "#C7AA70", "#D8B87C", "#3A2418"
U, X0, GROUND, YAW = 0.00143, 537, 950, -4


# ==== a cut reed ================================================================================================================
def reed(add, name, a, b, r, cols, bone, nodes=(), flare=1.05, seg=16, bore=0.75, **kw):
    """
    A pipe of cane from its open mouth a to its closed foot b, r thick: a pale cut rim round a dark bore with a floor to it,
    raised joints at shares of its length (nodes), light along one side of it and shade along the other. cols: its colour,
    its light and its shade. add is a Dress's or a Kit's.
    """
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; dep = min(r * 2.2, L * 0.4)
    prof = [(0, dep), (r * bore * 0.94, dep), (r * bore, 0.004 * L), (r * (bore + 0.06), -r * 0.05), (r * flare * 0.97, -r * 0.05), (r * flare, r * 0.1), (r * 1.0, r * 0.5)]
    for q in nodes:
        s = q * L; prof += [(r * 0.985, s - r * 0.34), (r * 1.13, s - r * 0.12), (r * 1.13, s + r * 0.1), (r * 0.99, s + r * 0.3)]
    prof += [(r * 0.98, L - r * 0.26), (r * 0.8, L - r * 0.02), (0, L)]
    V, F = lathe(a, d, prof, seg=seg); V = np.asarray(V); s = (V - a) @ d; q = V - a - s[:, None] * d; rad = np.linalg.norm(q, axis=1); up = unit(-0.55, -0.55, 0.62); up = unit(*(up - d * (up @ d))); lit = np.where(rad > 1e-6, (q @ up) / np.maximum(rad, 1e-6), 0)
    base, lt, dk = cols; D = m.ramp(np.clip(s / L, 0, 1), [(0, base), (0.5, base), (1, dk)]); D = mix(D, lt, 0.75 * smoothstep(0.35, 0.95, lit)); D = mix(D, dk, 0.6 * smoothstep(-0.2, -0.95, lit))
    for n in nodes:
        D = mix(D, dk, 0.85 * np.exp(-((s - n * L - r * 0.24) / (r * 0.13)) ** 2))
    inner = (rad < r * (bore + 0.03)) & (s < dep * 1.05); D[inner] = m.ramp(np.clip(s[inner] / dep, 0, 1), [(0, BORE), (1, BOREDK)]); D[(rad > r * (bore + 0.02)) & (s < r * 0.02)] = srgb(RIM)
    add(name, (V, F), None, bone, tint=D, **kw)


# ==== the wings =================================================================================================================
#          mouth (out, py)  foot (out, py)  half its thickness; out is measured from the midline of the picture
PIPES = (((78, 432), (98, 494), 13), ((106, 426), (124, 503), 13), ((132, 416), (152, 515), 13.5), ((155, 404), (180, 528), 14), ((177, 380), (209, 540), 14.5), ((198, 348), (240, 553), 15.5),
         ((207, 264), (266, 570), 16), ((234, 262), (307, 596), 17), ((266, 272), (344, 624), 18), ((299, 286), (380, 656), 19), ((334, 310), (449, 690), 21))
BAND = ((60, 470), (110, 474), (170, 462), (230, 440), (290, 408), (330, 388), (372, 400))


def wing_at(p, o, py, off=0.0):
    """A place on the spread wing: o out from the midline and py down the picture; the wing is swept back and then cupped
    forward toward its end; off is how far before it (toward the front)."""
    o = 60 + (o - 60) * 0.86; return np.array([o, 8 + 0.24 * (o - 60) - 0.00086 * (o - 60) ** 2 - off, p.g - py]) * p.u


def band(p, name, line, half, off, cols, back=True, wing=wing_at):
    """A band of carved leaf laid along the pipes, before them and behind: a rim along both edges, a scroll between."""
    S = spline(np.array([(a, b, 0.0) for a, b in line]), n=81); n = 57
    for g in ((1, -1) if back else (1,)):
        def at(q, v):
            i = q * 80; o, y = np.interp(i, np.arange(81), S[:, 0]), np.interp(i, np.arange(81), S[:, 1]); h = half * (0.7 + 0.5 * q)
            P = np.array([[wing(p, o[a, b], y[a, b] + (v[a, b] * 2 - 1) * h[a, b], g * (off + 5 * math.sin(math.pi * v[a, b]))) for b in range(o.shape[1])] for a in range(o.shape[0])]); return P
        nv = 9; V, F = sheet(at, n, nv, 7 * p.u); q = np.repeat(np.linspace(0, 1, n), nv); v = np.tile(np.linspace(0, 1, nv), n)
        D = np.tile(srgb(cols[0]), (len(q), 1)); c = 0.5 + 0.26 * np.sin(q * 34); D = mix(D, cols[1], np.exp(-((v - c) / 0.085) ** 2) * 0.9); D = mix(D, cols[2], np.exp(-((v - c - 0.2) / 0.09) ** 2) * 0.7); D = mix(D, cols[1], 0.75 * (np.abs(v - 0.5) > 0.44))
        p.d.add(f"{name}{'fb'[g < 0]}", outward((V, F)), None, "wing{s}", tint=np.vstack([D, D]), mirror=True, surface="leaf")


def leaves(p, name, root, tips, h, bone, face, cols=(GREENLT, GREEN), mirror=False, shape=LEAF, thick=5):
    """A few leaves from one place, each to its own tip; places of the bird's own."""
    for i, t in enumerate(tips):
        a, b = np.array(root, float), np.array(t, float); c = cols[i % len(cols)]
        plume(p.d, f"{name}{i}", bone, [a, (a + b) / 2 + np.array([0, 0, 0.12 * np.linalg.norm(b - a)]), b], h * p.u, look([(0, GREENDK), (0.35, c), (1, c)], heart=[(0, VEIN), (1, c)], shade=0.22), face, shape, thick * p.u, surface="leaf", mirror=mirror)


def wings(p):
    wood = dict(mirror=True, surface="wood")
    for i, ((a, y0), (b, y1), r) in enumerate(PIPES):
        big = i > 5; reed(p.d.add, f"pipe{i}", wing_at(p, a, y0, 0 if big else 6), wing_at(p, b, y1, 0 if big else 6), r * p.u, PIPE[i % 2], "wing{s}", nodes=((0.62, 0.86) if i > 8 else (0.72,) if big else (0.62,)), **wood)
    p.d.add("arm", outward(tube([wing_at(p, *q, -20) for q in ((30, 470), (80, 442), (140, 436), (190, 452))], [17 * p.u, 15 * p.u, 13 * p.u, 9 * p.u], seg=12)), GREEN, "wing{s}", mirror=True, fuse=False, surface="leaf")
    band(p, "band", BAND, 24, 20, (BANDC, BANDLT, BANDDK))
    (a, y0), (b, y1), r = PIPES[-1]; w0, w1 = wing_at(p, a, y0), wing_at(p, b, y1); d = unit(*(w1 - w0))                             # the knot at the wrist, and its leaves
    for j, t in enumerate((0.19, 0.235, 0.28, 0.325)):
        c = w0 + (w1 - w0) * t; e = unit(*(d + np.array([0.22 * (-1) ** j, 0.1, 0]))); p.d.add(f"knot{j}", torus(c, e, (r + 6.5) * p.u, 9.5 * p.u, seg=22, rseg=9), (BANDC, GREEN)[j % 2], "wing{s}", mirror=True, fuse=False, surface="leaf")
    c = wing_at(p, 386, 402, 12)
    leaves(p, "wristleaf", c, (wing_at(p, 418, 338, 16), wing_at(p, 460, 462, 18), wing_at(p, 430, 446, 34), wing_at(p, 446, 380, 6)), 11, "wing{s}", (0, -1, 0.15), mirror=True)


# ==== the body, the neck and the head ===========================================================================================
def body(p):
    u = p.u; V_ = lambda x, y, py: np.array([x, y, p.g - py]) * u
    p.d.add("core", ell(V_(0, 6, 540), np.array([54, 50, 92]) * u), "#A67C44", "body"); p.d.add("hips", ell(V_(0, 14, 604), np.array([50, 48, 40]) * u), "#8F6B3C", "body")
    S = (STEM, STEMLT, STEMDK); P = PIPE
    #      degrees round from the front toward +X, mouth's py, foot's py, half its thickness, colours
    for i, (a, y0, y1, r, c) in enumerate(((-62, 430, 612, 15, P[0]), (-36, 416, 624, 15, (("#E3C27C", "#F3DDA6", "#B8924E"))), (-10, 436, 632, 17, P[0]), (18, 464, 634, 17, (("#DCCB95", "#F0E4BC", "#B09A62"))), (44, 424, 626, 16, S), (70, 404, 616, 17, P[1]), (98, 390, 606, 16, P[0]), (128, 384, 600, 16, P[1]), (158, 398, 598, 16, P[0]), (-172, 390, 600, 16, P[1]), (-142, 402, 604, 16, P[0]), (-114, 394, 606, 16, P[1]), (-88, 412, 610, 15, P[0]))):
        q = math.radians(a); e = np.array([math.sin(q), -math.cos(q)]); R0, R1 = 54, 46
        reed(p.d.add, f"trunk{i}", V_(e[0] * R0, e[1] * R0 * 0.92 + 4, y0), V_(e[0] * R1, e[1] * R1 * 0.95 + 8, y1 + (i * 7) % 5 * 7 - 4), r * u, c, "body", surface="wood", seg=14)
    # the leaf bound round them: broad, folded over itself at the front, its ribs pale
    nu, nv = 61, 13
    def at(q, v):
        a = (q - 0.5) * math.tau * 1.06; lo = 598 - 12 * np.cos(a) + 10 * np.sin(a) * 0.4; hi = 480 + 20 * np.sin(a + 0.6); py = hi + (lo - hi) * v; R = 71 + 14 * np.sin(np.pi * np.clip(v * 0.9 + 0.12, 0, 1)) - 20 * v ** 3 + 7 * (q - 0.5)
        return np.stack([np.sin(a) * R, -np.cos(a) * R * 0.95 + 5, p.g - py], -1) * u
    V, F = sheet(at, nu, nv, 7 * u); q = np.repeat(np.linspace(0, 1, nu), nv); v = np.tile(np.linspace(0, 1, nv), nu); t = (q * 7.0) % 1.0
    D = m.ramp(v, [(0, GREENLT), (0.25, GREEN), (0.8, GREEN), (1, GREENDK)]); rib = np.abs(((q * 9 + v * 0.8) % 1.0) - 0.5); D = mix(D, VEIN, 0.7 * smoothstep(0.1, 0.02, rib) * (v > 0.06)); D = mix(D, GREENDK, 0.5 * np.exp(-((rib - 0.16) / 0.06) ** 2))
    p.d.add("wrap", outward((V, F)), None, "body", tint=np.vstack([D, D]), surface="leaf")
    ring = [V_(math.sin(a) * 84, -math.cos(a) * 80 + 5, 552 + 8 * math.cos(a) + 5 * math.sin(2 * a)) for a in np.linspace(0, math.tau, 25)[:-1]]; p.d.add("cord", loop(ring, 4.2 * u, seg=8, per=2), GREENDK, "body", fuse=False, surface="leaf")
    k0 = V_(66, -62, 500); p.d.add("tie", ell(k0, np.array([15, 12, 14]) * u, sub=3), GREENLT, "body", fuse=False, surface="leaf")
    leaves(p, "tieleaf", k0, (V_(84, -66, 446), V_(122, -58, 520), V_(52, -84, 552), V_(98, -60, 556)), 13, "body", (0.5, -0.85, 0.1))
    for i, (x, y, py) in enumerate(((-46, 6, 404), (44, 30, 396), (0, 52, 396))):                                             # shoots at its shoulders
        r = V_(x, y, py); g = 1 if x >= 0 else -1; leaves(p, f"shoot{i}", r, (r + np.array([g * 14, 4, 50]) * u, r + np.array([g * 38, 2, 34]) * u, r + np.array([-g * 14, 8, 36]) * u), 8, "body", (0.1, -1, 0.1))


NECK = ((2, -14, 470), (-8, -26, 410), (-9, -28, 352), (0, -14, 300), (10, 2, 258), (8, 2, 220))


def neck(p):
    """An S of jointed cane, five lengths of it, each a little turned from the last, and a thinner brown one bound beside."""
    u = p.u; N = [np.array([x, y, p.g - py]) * u for x, y, py in NECK]; R = (25, 23.5, 22, 20.5, 19.5, 18.5); cols = ((STEM, STEMLT, STEMDK), (STEM, STEMLT, STEMDK), ("#CDBF82", "#E6DDAE", "#9C8D54"), ("#D3B676", "#EBD6A2", "#A2824A"), ("#D3B676", "#EBD6A2", "#A2824A"))
    for i in range(5):
        a, b = N[i], N[i + 1]; V, F = tube([a, a + (b - a) * 0.08, (a + b) / 2, b - (b - a) * 0.08, b], [R[i] * 1.0 * u, R[i] * u, R[i] * 0.95 * u, R[i + 1] * 1.04 * u, R[i + 1] * u], seg=16, per=4); V = np.asarray(V)
        n = unit(-0.6, -0.75, 0.2); c = np.array([np.interp(V[:, 2], (a[2], b[2]), (a[j], b[j])) for j in range(2)]).T; o = V[:, :2] - c; lit = (o @ n[:2]) / np.maximum(np.linalg.norm(o, axis=1), 1e-6)
        D = mix(np.tile(srgb(cols[i][0]), (len(V), 1)), cols[i][1], 0.7 * smoothstep(0.3, 0.95, lit)); D = mix(D, cols[i][2], 0.6 * smoothstep(-0.2, -0.95, lit)); p.d.add(f"neck{i}", outward((V, F)), None, "neck", tint=D, surface="wood")
        if i:
            d = unit(*(N[i + 1] - N[i - 1])); p.d.add(f"joint{i}", torus(a, d, (R[i] + 0.5) * u, 4.2 * u, seg=24, rseg=9), cols[i][2], "neck", fuse=False, surface="wood"); p.d.add(f"jointball{i}", ell(a, np.ones(3) * R[i] * 1.0 * u, sub=3), cols[i][0], "neck", fuse=False, surface="wood")
    B = [N[1] + np.array([28, 16, 0]) * u, N[2] + np.array([29, 17, 0]) * u, N[3] + np.array([27, 16, 0]) * u, N[4] + np.array([24, 15, 0]) * u, N[5] + np.array([18, 14, 0]) * u]
    p.d.add("cane", outward(tube(B, [11 * u, 11.5 * u, 11 * u, 11 * u, 10 * u], seg=12, per=5)), PIPE[1][0], "neck", fuse=False, surface="wood")
    for i in (1, 2, 3):
        p.d.add(f"canejoint{i}", torus(B[i], unit(*(B[i + 1] - B[i - 1])), 11.5 * u, 3 * u, seg=18, rseg=8), PIPE[1][2], "neck", fuse=False, surface="wood")
    leaves(p, "neckleaf", B[3], (B[3] + np.array([40, 4, 26]) * u, B[3] + np.array([22, -4, -36]) * u, B[3] + np.array([34, 6, -8]) * u), 8, "neck", (0.3, -0.9, 0.2))


def head(p):
    k, u = p.k, p.u; H = m.Head(p.d.out(np.array([4, -14, p.g - 186]) * u), 2, 6, u * 1.18)
    k.add("face", H.put(ell((0, -6, -2), (39, 40, 39))), FACE, "head")
    # the hood, one leaf folded: a rounded shell with a peak behind the crown and a point at the nape, open round the face
    def shape(V):
        V = V.copy(); z = V[:, 2]; b = np.clip(V[:, 1], -1, 1); peak = np.clip(z - 0.62, 0, 1) ** 1.2 * np.exp(-((V[:, 0] / 0.42) ** 2) - ((b - 0.12) / 0.42) ** 2); V[:, 2] += 1.5 * peak; V[:, 1] += 0.35 * peak
        nape = np.clip(b - 0.68, 0, 1) ** 1.2 * np.exp(-(V[:, 0] / 0.4) ** 2 - ((z - 0.1) / 0.4) ** 2); V[:, 1] += 1.5 * nape; V[:, 2] += 0.4 * nape; return V
    V, F = ell((0, 13, 3), (52, 47, 53), deform=shape, sub=5); q = (np.asarray(V) - (0, 13, 3)) / (52, 47, 53); r = np.abs(((np.arctan2(q[:, 0], q[:, 2]) * 0.95 + q[:, 1] * 0.6 + 0.25) % 1.0) - 0.5)
    D = mix(np.tile(srgb(GREEN), (len(V), 1)), GREENLT, 0.7 * smoothstep(-0.2, 0.9, q[:, 2])); D = mix(D, VEIN, 0.6 * smoothstep(0.05, 0.015, r) + 0.7 * np.exp(-(q[:, 0] / 0.06) ** 2) * (q[:, 1] > -0.3)); D = mix(D, GREENDK, 0.45 * np.exp(-((r - 0.11) / 0.05) ** 2) + 0.4 * smoothstep(-0.3, -0.9, q[:, 2]))
    m.tint(k, "hood", outward(H.put((V, F))), D, "head", surface="leaf")
    rim = [(math.sin(a) * (41.5 + 1.5 * math.cos(2 * a)), -21 - 4 * math.cos(a) - 6 * (1 - abs(math.cos(a))) * 0, 1 + math.cos(a) * 43 + (7 * max(0, math.cos(a)) ** 14)) for a in np.linspace(0, math.tau, 33)[:-1]]
    k.add("rim", H.put(loop(rim, 5.4, seg=10, per=2)), GREENLT, "head", fuse=False, surface="leaf")
    dw = lambda n, L, h, c, face=(0, -1, 0.1), sh=LEAF: plume(p.w, n, "head", [H.at(*q) for q in L], h * H.s, look([(0, GREENDK), (0.4, c), (1, c)], heart=[(0, VEIN), (1, c)], shade=0.22), H.way(*face), sh, 4.5 * H.s, surface="leaf")
    dw("fringe", [(0, -26, 41), (1, -42, 33), (0, -47, 20)], 10, GREENLT)
    k.add("chin", H.put(ell((0, -26, -46), (9, 8, 8), sub=3)), GREENLT, "head", fuse=False, surface="leaf")
    for i, (t, c) in enumerate((((-30, -30, -58), GREENLT), ((30, -30, -56), GREEN), ((-13, -32, -74), GREEN), ((14, -31, -72), GREENLT))):
        dw(f"bow{i}", [(0, -27, -46), (t[0] * 0.55, -34, (t[2] - 46) / 2 + 3), t], 8.5, c)
    # twigs for horns, cut across, with new leaves
    for s, L, r in ((1, ((24, 14, 42), (34, 18, 66), (42, 20, 92)), 9), (-1, ((-24, 12, 44), (-30, 15, 64), (-36, 16, 84)), 7)):
        P = [H.at(*q) for q in L]; reed(k_add(k), f"twig{s}", P[2], P[0], r * H.s, (PIPE[0][0], PIPE[0][1], PIPE[0][2]), "head", nodes=(0.45,), seg=12, bore=0.66, surface="wood")
        e = np.array(L[2], float)
        for i, (dx, dy, dz, h) in enumerate(((26, -2, 6, 6.5), (6, -6, 30, 6), (-14, 0, 22, 5.5)) if s > 0 else ((-20, -2, 10, 5.5), (-2, -4, 26, 5.5))):
            dw(f"bud{s}{i}", [tuple(e - (e - L[1]) * 0.25), tuple(e + np.array([dx, dy, dz]) * 0.6 + (0, 0, 3)), tuple(e + np.array([dx, dy, dz]) * 1.35)], h, (GREENLT, GREEN)[i % 2])
    av.beak(H, k, "beak", [(0, -38, 2), (0, -52, 1), (0, -61, -6), (0, -62, -14)], [11, 9.5, 6, 1.2], [(0, BEAKC), (0.5, "#C79A6A"), (1, BEAKDK)], wide=0.95)
    av.beak(H, k, "beaklow", [(0, -38, -9), (0, -49, -12), (0, -55, -13)], [8, 6, 1.4], [(0, BEAKDK), (1, BEAKC)], wide=1.0)
    for s in (1, -1):
        k.add(f"smile{s}", outward(H.put(tube([(4 * s, -52, -8.5), (9 * s, -47, -8), (13.5 * s, -42.5, -5)], [1.0, 1.6, 0.9], seg=7, per=4))), "#6E472B", "head", fuse=False)
        k.add(f"brow{s}", outward(H.put(tube([(12 * s, -42.6, 17.5), (18 * s, -40.5, 21), (24 * s, -36, 20)], [1.2, 2.4, 1.0], seg=7, per=4))), BEAKDK, "head", fuse=False)
    return H


def k_add(k):
    """A Kit's add with a tint, as a Dress has it."""
    return lambda name, shape, colour, bone, tint=None, **kw: m.tint(k, name, shape, tint, bone, **kw)


# ==== legs and tail =============================================================================================================
def legs(p):
    u = p.u
    for side, s, hip, knee, foot_, x, turn in (("R", 1, (1024 - 536, 596), (1024 - 582, 712), 1024 - 594, (46, 62, 88), 20), ("L", -1, (1024 - 470, 600), (1024 - 486, 708), 1024 - 396, (46, 60, 88), -18)):
        a, b, c = stand(p, "shank", side, x, hip, knee, foot_, (17, 21, 13.5, 17), SHIN, CLAWC, L=96, toe=12.5, claw=30, plates=0, plate=SHINDK, scutes=3, turn=turn)
        bone = f"leg{side}"; d = c - b
        for j, t in enumerate((0.22, 0.44, 0.66, 0.86)):                                                                     # the joints of the cane
            q = b + d * t; p.d.add(f"node{side}{j}", torus(q, unit(*d), (13.6 + 1.6 * t) * u, 3.1 * u, seg=20, rseg=8), SHINDK, bone, fuse=False, surface="wood")
        e = unit(*(b - a)); T = [a - e * 26 * u, a + (b - a) * 0.3, a + (b - a) * 0.66, b - e * 4 * u]
        p.d.add(f"thigh{side}", outward(tube(T, [37 * u, 33 * u, 24 * u, 22 * u], seg=16, per=5)), FACE, bone, fuse=False, surface="wood"); p.d.add(f"cuff{side}", torus(b - e * 8 * u, e, 21 * u, 5 * u, seg=22, rseg=8), "#B08A50", bone, fuse=False, surface="wood")
        X = unit(*np.cross(e, (0, 1, 0))); Y = np.cross(e, X)                                                                # leaves wrapped down it
        for i in range(7):
            q = math.tau * (i + 0.3 * (s > 0)) / 7; n = X * math.cos(q) + Y * math.sin(q); L = 0.84 if i % 2 else 0.98; c_ = (GREEN, GREENLT)[i % 2]
            plume(p.d, f"thighleaf{side}{i}", bone, [a - e * 30 * u + n * 30 * u, a + (b - a) * 0.12 + n * 41 * u, a + (b - a) * 0.45 * L + n * 36 * u, a + (b - a) * 0.86 * L + n * 27 * u], 21 * u, look([(0, GREENDK), (0.4, c_), (1, c_)], heart=[(0, VEIN), (1, VEIN)], shade=0.25), n, LEAF, 7 * u, surface="leaf")


def tail(p):
    u = p.u; V_ = lambda x, y, py: np.array([x, y, p.g - py]) * u; r0 = np.array([0, 44, p.g - 588.0]) * u
    T = ((0, 262, 640, 19), (62, 262, 632, 18), (-60, 258, 636, 18), (30, 268, 706, 20), (-34, 266, 710, 20), (112, 236, 676, 18), (-108, 232, 680, 18), (64, 252, 762, 20), (-66, 250, 766, 20), (0, 236, 802, 21), (116, 206, 742, 17), (-112, 204, 748, 17), (34, 188, 830, 18), (-34, 186, 830, 18))
    for i, (x, y, py, h) in enumerate(T):
        e = V_(x, y, py); c = (GREEN, GREENLT, "#4F7A2A")[i % 3]; bow = np.array([x * 0.0002, 0.0, 0.052 + 0.0001 * abs(x)]); f = unit(x * 0.004, 0.55, 0.8)
        plume(p.d, f"blade{i}", "tail", [r0 + np.array([x * 0.12, 0, 0]) * u + (e - r0) * q + bow * 4 * q * (1 - q) for q in np.linspace(0, 1, 7)], h * u, look([(0, GREENDK), (0.35, c), (1, c)], heart=[(0, VEIN), (0.8, VEIN), (1, c)], shade=0.25), f, GRASS, 7 * u, tilt=7, surface="leaf")
    for i, (x, y, py) in enumerate(((84, 262, 664), (-20, 262, 822), (-88, 244, 806))):                                       # barley: a thin stalk and its ear
        e = V_(x, y, py); S = [r0 + (e - r0) * q + np.array([0, 0, 0.07]) * 4 * q * (1 - q) for q in np.linspace(0, 1, 6)]; p.d.add(f"stalk{i}", outward(tube(S, [3.6 * u, 3.4 * u, 3 * u, 2.8 * u, 2.6 * u, 2.2 * u], seg=7, per=4)), "#C49C5C", "tail", fuse=False, surface="leaf")
        d = unit(*(S[-1] - S[-2])); X = unit(*np.cross(d, (0, 0.3, 1))); Y = np.cross(d, X)
        for j in range(9):
            g = (-1) ** j; q = S[-1] + d * (j * 6.2 - 8) * u; n = X * g * (1 if j % 3 else 0.2) + Y * (0.7 if j % 3 == 0 else 0.1)
            plume(p.d, f"grain{i}{j}", "tail", [q, q + (d * 10 + n * 7) * u, q + (d * (34 if j > 5 else 26) + n * 9) * u], 5.6 * u, look([(0, "#B08848"), (0.5, EAR), (1, "#EBD6A0")]), Y, LEAF, 6 * u, surface="leaf")


def nailar(src, out_path):
    k = Kit(src, coat="skin"); p = Picture(k, U, X0, GROUND, YAW)
    body(p); neck(p); H = head(p); wings(p); legs(p); tail(p)
    def skin(P, D):
        q = (P - H.o) @ H.M / H.s; hd = np.linalg.norm(q, axis=1) < 60
        D = mix(D, FACELT, hd * 0.7 * smoothstep(0, 24, q[:, 2])); return mix(D, BLUSH, hd * 0.55 * np.exp(-(((np.abs(q[:, 0]) - 25) / 7) ** 2 + ((q[:, 2] + 9) / 5) ** 2)) * (q[:, 1] < 0))
    m.build(k, skin, voxel=0.0075, smooth=4, band=0.01, wband=0.03)
    E = av.eye_places(k, H, (18.5, -40, 6), (0.44, -0.88, 0.08))
    eye = av.round_eye([(0, "#5C3A26"), (0.45, INK), (1, INK)], "#1E120C", "#1E120C", at=(-0.02, 0.04), size=0.62, glint=((-0.26, 0.36, 0.26), (0.24, -0.36, 0.12)))
    k.eye_states(lambda s: av.lay_eyes(k, s, E, (7.6 * H.s, 9.6 * H.s), C.OVAL, eye, "#DEBD80", "#2A1A12", rimwide=1.08, shut=1.25, line=0.2, rings=20, segs=60))
    k.export(out_path)


if __name__ == "__main__":
    nailar(*args())
