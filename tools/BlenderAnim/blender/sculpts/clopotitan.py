# Clopotitan, the bell tower (Carpathia No. 10084), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/clopotitan.py -- <the export's Clopotitan.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10084-Clopotitan.jpg) and its brief (CP-dex-2-mountains, "84.
# Clopotitan: the bell tower"): the belfry of a wooden mountain church that has got up and walks. A steep shingled roof
# drawn up to a needle, with Clopotel's strap still tied round it in a tattered bow; under it an open belfry of posts and
# arches, black inside, where the great bronze bell hangs like a heart and two eyes burn in the dark over it; a shingled
# skirt strapped with iron at its corners. Its arms are hewn beams, a slanting one for a shoulder and a great mossy block
# banded with iron for a forearm, with fingers of split wood; its legs two short square trunks.
#
# The bell, its bronze, the bow and strap are Clopotel's (sibling("clopotel")).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, smoothstep, unit, slab, outward, sibling, args

c_ = sibling("clopotel")
fr, u_, m, mix, flat, noise = c_.fr, c_.u_, c_.m, c_.mix, c_.flat, c_.noise
TOWARD, RIGHT, UP, Place = c_.TOWARD, c_.RIGHT, c_.UP, c_.Place

WOOD, WOODLT, WOODDK, WOODEND, PITCH = "#70563D", "#8F7452", "#3A2A1D", "#8E7455", "#0A0808"
SHINGLE, SHINGLELT, SHINGLEDK = "#585043", "#766D5A", "#393229"
IRON, IRONLT, IRONDK, RUST, MOSS, MOSSDK = "#6B675F", "#98938A", "#45423D", "#7A5238", "#67783A", "#46552A"
AT = Place(520, 995, 0.00178)
U = AT.U
YAW = math.radians(26); F0 = TOWARD * math.cos(YAW) - RIGHT * math.sin(YAW); R0 = RIGHT * math.cos(YAW) + TOWARD * math.sin(YAW)      # its front and its right
G1, G2, G3 = noise(3, 60.0, 21.0), noise(8, 95.0, 38.0), noise(14, 130.0, 50.0)


def loc(r, f, h):
    """A place of the tower: to its right, to its front, and over the ground, in the picture's pixels."""
    r, f, h = (np.asarray(v, float)[..., None] for v in (r, f, h)); return (R0 * r + F0 * f + UP * h) * U


# ==== carpentry ====================================================================================================================
def grain(s, c, end, moss=0.0, seed=0.0, base=WOOD, light=WOODLT, dark=WOODDK):
    """Weathered wood by places along and across it (pixels): long streaks, a knot's shade, pale ends, moss from above."""
    a = G1(s * 0.16 + seed * 41, c * 1.5 + seed * 17) + 0.5 * G2(s * 0.3 - seed * 23, c * 2.4); C = mix(flat(base, len(s)), light, smoothstep(0.02, 0.5, a) * 0.8); C = mix(C, dark, smoothstep(0.1, 0.42, -a) * 0.6)
    x = (c + 14 + 12 * G1(s * 0.6 + seed * 31, c * 0.1)) / 33; w = np.round(x); C = mix(C, dark, smoothstep(8.5, 3.0, np.abs(x - w) * 33) * smoothstep(-0.22, 0.02, G2(s * 0.8 + w * 131, w * 77 + seed * 13)) * 0.92)
    if moss:
        g = G2(s * 1.5 + seed * 90, c * 1.7 + 20) + 0.5 * G1(s * 2.0, c * 2.0) + moss; C = mix(C, MOSS, smoothstep(0.42, 0.5, g)); C = mix(C, MOSSDK, smoothstep(0.42, 0.48, g) * smoothstep(0.72, 0.58, g) * 0.6)
    return C


def ironed(s, c, end, seed=0.0):
    C = mix(flat(IRON, len(s)), IRONLT, smoothstep(0.1, 0.9, G3(s * 1.4 + seed * 50, c * 1.4)) * 0.7); return mix(C, RUST, smoothstep(0.3, 0.7, G2(s * 1.6 - seed * 70, c * 1.6)) * 0.55)


def timber(k, name, a, b, wa, wb, side, bone, tone=grain, share=None, seed=0.0, rough=0.0, step=26, surface="leather", cut=0.0, **kw):
    """A squared beam from a to b (places), wa and wb its half breadth and half depth at each (pixels), side the way its breadth
    runs. Its corners are a little out of true by rough, its end b cut on the slant by cut. Coloured by tone(along, across, end)."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d) / U; d = d / np.linalg.norm(d); x = np.asarray(side, float); x = unit(*(x - d * (x @ d))); y = np.cross(d, x); rs = np.random.RandomState(int(seed * 97) + 7)
    E = [[o + (x * sx * (w[0] + rs.uniform(-1, 1) * rough) + y * sy * (w[1] + rs.uniform(-1, 1) * rough) + d * (rs.uniform(-1, 0.4) * rough + (cut * sx if o is b else 0))) * U for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for o, w in ((a, wa), (b, wb))]
    V, F, S, C, Z = [], [], [], [], []; n = 0
    def face(p, q, r, t, lp, lq, c0, c1, end):
        nonlocal n
        nu, nv = max(2, int(abs(lq - lp) / step) + 1), max(3, int(abs(c1 - c0) / 7) + 1); u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij"); w = lambda M: M[..., None]
        P = w((1 - u) * (1 - v)) * p + w(u * (1 - v)) * q + w(u * v) * r + w((1 - u) * v) * t; V.append(P.reshape(-1, 3)); S.append((lp + (lq - lp) * u).ravel()); C.append((c0 + (c1 - c0) * v).ravel()); Z.append(np.full(nu * nv, end)); ix = np.arange(nu * nv).reshape(nu, nv) + n; F.extend(np.stack([ix[:-1, :-1], ix[1:, :-1], ix[1:, 1:], ix[:-1, 1:]], -1).reshape(-1, 4).tolist()); n += nu * nv
    for i in range(4):
        j = (i + 1) % 4; w = 2 * (wa[0] if i % 2 == 0 else wa[1]); face(E[0][i], E[1][i], E[1][j], E[0][j], 0, L, i * 61.0, i * 61.0 + w, 0)
    for e, l in ((0, 0), (1, L)):
        Q = E[e]; face(Q[0], Q[1], Q[2], Q[3], l, l + 2 * wa[0], 260.0 + e * 40, 260 + e * 40 + 2 * wa[1], 1)
    V = np.vstack(V); mid = V.mean(0); g = sum(float(np.dot(np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]), V[f[0]] - mid)) for f in F[:1])
    out = [];                                                                                           # each face turned outward by itself
    for f in F:
        out.append(f if np.dot(np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]), V[f].mean(0) - mid) > 0 else f[::-1])
    s, c, z = np.concatenate(S), np.concatenate(C), np.concatenate(Z); m.tint(k, name, (V, out), tone(s, c, z, seed=seed, **kw), bone, share=share, surface=surface); return a, b, x, y, d


def rivet(k, name, p, r, bone, share=None):
    V, F = ell(p, np.full(3, r * U), sub=1); m.tint(k, name, (V, F), mix(flat(IRONDK, len(V)), IRONLT, smoothstep(0, 1, (V[:, 2] - p[2]) / (r * U)) * 0.7), bone, share=share, surface="metal")


def bands(k, name, a, b, w, side, spots, bone, high=17, share=None, seed=0.0, rivets=2):
    """Iron bands round a beam from a to b of half breadth w, at spots along it (shares)."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit(*(b - a))
    for i, q in enumerate(spots):
        o = a + (b - a) * q; _, _, x, y, _ = timber(k, f"{name}{i}", o - d * high * U, o + d * high * U, w, w, side, bone, ironed, share, seed + i, step=14, surface="metal")
        for j, (n, s, e, l) in enumerate(((x, y, w[0], w[1]), (-x, y, w[0], w[1]), (y, x, w[1], w[0]), (-y, x, w[1], w[0]))):
            if n @ TOWARD > 0.2 or n @ -TOWARD > 0.2:
                for g in np.linspace(-0.62, 0.62, rivets):
                    rivet(k, f"{name}{i}r{j}{g:.1f}", o + n * e * U + s * l * g * U, 6.5, bone, share)


SIDES = ((F0, R0), (R0, -F0), (-F0, -R0), (-R0, F0))


def shingles(k, name, rows, n, bone="body", seed=0, thick=10, over=0.3):
    """Courses of shingles on the four sides of a tower: rows of (height, half breadth) from the lowest edge up."""
    rs = np.random.RandomState(seed); q = 0
    for i, ((h0, w0), (h1, w1)) in enumerate(zip(rows, rows[1:])):
        up = np.array([h1 - h0, w1 - w0], float)
        for j, (nn, s) in enumerate(SIDES):
            cnt = max(2, int(round(n * (w0 + w1) / (rows[0][1] * 2)))); e = np.linspace(-1, 1, cnt + 1); e[1:-1] += rs.uniform(-0.16, 0.16, cnt - 1) * 2 / cnt
            V, F, C = [], [], []
            for a, b in zip(e, e[1:]):
                drop, lift = rs.uniform(-5, 7), rs.uniform(-1.2, 1.2); hb, wb = h0 - drop, w0 - up[1] / up[0] * drop; ht, wt = h0 + up[0] * (1 + over), w0 + up[1] * (1 + over); P = []
                for w, h, o in ((wb, hb, thick + lift), (wb, hb, 0.0), (wt, ht, 1.5), (wt, ht, -4.0)):
                    for x in (a, b):
                        P.append((nn * (w + o) + s * x * (w + (o if abs(x) > 0.999 else 0) - 0.0) + UP * h) * U)
                P = np.array(P); f = [[0, 1, 5, 4][::1], [0, 2, 3, 1], [2, 6, 7, 3], [0, 4, 6, 2], [1, 3, 7, 5], [4, 5, 7, 6]]; mid = P.mean(0); tone = rs.uniform(); c = mix(mix(flat(SHINGLE, 1), SHINGLELT, np.array([max(0, tone - 0.55) * 1.9])), SHINGLEDK, np.array([max(0, 0.45 - tone) * 1.9]))[0]
                for g in f:
                    Q = P[g]; g_ = [0, 1, 2, 3]; g_ = g_ if np.dot(np.cross(Q[1] - Q[0], Q[2] - Q[0]), Q.mean(0) - mid) > 0 else g_[::-1]; F.append([len(V) * 4 + z for z in g_]); V.append(Q); C.append(np.tile(c * (0.62 if g == f[1] else 1.0), (4, 1)) * (np.array([1, 1, 0.8, 0.8])[:, None] if g == f[0] else 1.0))
            m.tint(k, f"{name}{i}_{j}", (np.vstack(V), F), np.vstack(C), bone, surface="leather"); q += 1


def panel(k, name, outline, i, off, thick, colour, bone="body", z=0.0):
    """A flat piece in one of the tower's four walls: its outline in (along the wall, height), off how far from the middle."""
    n, s = SIDES[i]; k.add(name, slab(np.array(outline, float) * U, (n * off + UP * z) * U, s, UP, thick * U), colour, bone, fuse=False, surface="leather")


# ==== the tower ====================================================================================================================
ROOF = [(634, 195), (666, 161), (700, 127), (735, 96), (770, 68), (806, 43)]
NEEDLE = [(806, 40), (846, 28), (892, 19)]
SKIRT = [(203, 184), (248, 172), (292, 162), (336, 153)]


def add_tower(k, at):
    shingles(k, "roof", ROOF, 7, seed=5); shingles(k, "needle", NEEDLE, 3, seed=9, thick=6)
    timber(k, "point", loc(0, 0, 886), loc(0, 0, 984), (24, 24), (2.0, 2.0), R0, "body", ironed, seed=1, surface="metal")
    timber(k, "eaves", loc(0, 0, 626), loc(0, 0, 641), (180, 180), (188, 188), R0, "body", seed=2, base=WOODDK, light=WOOD, dark="#2E241B", step=20)
    for i, (n, s) in enumerate(SIDES):                                                                                   # plates, sill beams, posts, arches
        timber(k, f"plate{i}", (n * 138 - s * 150 + UP * 618) * U, (n * 138 + s * 150 + UP * 618) * U, (12, 13), (12, 13), UP, "body", seed=10 + i)
        timber(k, f"sill{i}", (n * 150 - s * 164 + UP * 348) * U, (n * 150 + s * 164 + UP * 348) * U, (16, 15), (16, 15), UP, "body", seed=20 + i, rough=1.5)
        o = (n + s) * 139; timber(k, f"post{i}", (o + UP * 350) * U, (o + UP * 628) * U, (18, 18), (18, 18), R0, "body", seed=30 + i, rough=1.5)
        a = np.linspace(0, math.pi, 15); X, Y = 124, 88; p = 2 / 2.7; arch = [(-X, 612), (-X, 500)] + [(-X * 0.95 * abs(math.cos(t)) ** p * (1 if t < math.pi / 2 else -1), 520 + Y * abs(math.sin(t)) ** p) for t in a] + [(X, 500), (X, 612)]; panel(k, f"arch{i}", arch, i, 134, 16, WOOD if i in (0, 1) else "#6A543E")
        if i:                                                                                                            # the low wall, of planks
            for j, x in enumerate(np.linspace(-1, 1, 6)[:-1]):
                panel(k, f"plank{i}{j}", [(x * 122, 360), (x * 122 + 47.5, 360), (x * 122 + 47.5, 452 + (j * 37 % 5) * 2), (x * 122, 452 + (j * 53 % 5) * 2)], i, 132, 12 + j % 2 * 5, (WOOD, "#6A543E", "#866D50")[(i + j) % 3])
            timber(k, f"rail{i}", (n * 136 - s * 128 + UP * 458) * U, (n * 136 + s * 128 + UP * 458) * U, (9, 14), (9, 14), UP, "body", seed=40 + i)
    for i in (2, 3):                                                                                                     # the dark inside
        panel(k, f"dark{i}", [(-126, 350), (126, 350), (126, 624), (-126, 624)], i, 118, 8, PITCH)
    timber(k, "floor", loc(0, 0, 340), loc(0, 0, 366), (140, 140), (140, 140), R0, "body", base="#1A1410", light="#261D16", dark=PITCH, step=30)
    timber(k, "under", loc(0, 0, 214), loc(0, 0, 330), (166, 166), (142, 142), R0, "body", base="#15110E", light="#1B1613", dark=PITCH, step=60); shingles(k, "skirt", SKIRT, 7, seed=12)
    for g, h in ((1, 1), (-1, 1), (1, -1), (-1, -1)):                                                                      # iron at the corners
        timber(k, f"strap{g}{h}", loc(g * 150, h * 150, 392), loc(g * 180, h * 180, 200), (21, 21), (21, 21), R0, "body", ironed, seed=50 + g + h * 2, surface="metal", step=18)
        timber(k, f"bracket{g}{h}", loc(g * 139, h * 139, 578), loc(g * 139, h * 139, 626), (22, 22), (22, 22), R0, "body", ironed, seed=60 + g + h * 2, surface="metal", step=18)
        for j, q in enumerate((0.1, 0.5, 0.9)):
            o = loc(g * (150 + 30 * q), h * (150 + 30 * q), 392 - 192 * q)
            for z, w in enumerate((R0 * g, F0 * h)):
                rivet(k, f"rv{g}{h}{j}{z}", o + w * 22 * U, 6.5, "body")


BELL = ((482, 470, 17), (420, 520, 13), (505, 545, 15), (455, 560, 10), (540, 500, 12), (440, 470, 9))


def add_bell(k, at):
    """The great bell, hung from its loop in the front of the belfry, its mouth a little toward whoever looks."""
    turn = c_.about(R0, -22) @ np.stack([R0, F0, -UP], 1); O = loc(-34, 14, 532)
    c_.talanga(k, at, O, turn, 146, (44, 44), (97, 97), BELL, chip=(100, 8, 0.12), thick=9, nr=46, q=80, n=2.0, prof=((0, 0.0), (0.1, 0.2), (0.35, 0.33), (0.6, 0.47), (0.78, 0.66), (0.9, 0.88), (1.0, 1.04)), lines=(0.17, 0.74))
    V, F = outward(tube([O + (R0 * math.cos(t) * 19 + UP * (math.sin(t) * 34 - 6)) * U for t in np.linspace(-0.2, math.pi + 0.2, 11)], [8.5 * U] * 11, seg=9, per=2)); m.tint(k, "crown", (V, F), flat(c_.BRONZEDK, len(V)), "body", surface="metal")
    timber(k, "yoke", loc(-128, 14, 575), loc(90, 14, 575), (9, 9), (9, 9), UP, "body", seed=71, base=WOODDK, light=WOOD)
    d = turn[:, 2]; swing = lambda P: {"clapper": np.full(len(P), 0.35), "body": np.full(len(P), 0.65)}; e = O + d * 164 * U; V, F = outward(tube([O + d * 40 * U, O + d * 100 * U, e], np.array([8, 8, 9]) * U, seg=8, per=3)); m.tint(k, "stem", (V, F), flat(c_.BRONZEDK, len(V)), "clapper", share=swing, surface="metal"); V, F = ell(e, np.array([19, 19, 22]) * U, sub=2); m.tint(k, "ball", (V, F), mix(flat(c_.BRONZEDK, len(V)), c_.BRONZELT, smoothstep(-0.2, 0.9, (V - e) @ unit(*(UP + TOWARD * 0.6 - RIGHT * 0.4)) / (20 * U))), "clapper", share=swing, surface="metal")


BOW = {
    "loopL": ([(486, 166, 44), (446, 124, 30), (402, 106, 28), (366, 124, 36), (352, 174, 56), (370, 218, 76), (412, 228, 80), (456, 210, 70), (488, 190, 54)],
              [(484, 174, 52), (452, 160, 66), (418, 156, 72), (396, 164, 64), (394, 180, 48), (408, 193, 34), (440, 195, 34), (470, 189, 40), (488, 183, 48)], (420, 172, 52)),
    "loopR": ([(506, 166, 48), (556, 122, 34), (608, 94, 30), (654, 94, 38), (676, 130, 58), (672, 188, 80), (644, 224, 86), (598, 226, 78), (548, 204, 66), (508, 188, 56)],
              [(510, 175, 54), (558, 158, 68), (600, 146, 76), (634, 146, 70), (646, 160, 54), (640, 180, 38), (616, 192, 34), (578, 190, 38), (542, 184, 46), (510, 181, 52)], (612, 168, 58)),
    "tailL": ([(486, 186, 48), (452, 212, 74), (412, 240, 96), (350, 266, 112)], [(500, 200, 54), (474, 232, 84), (434, 264, 108), (384, 294, 126)], None),
    "tailR": ([(508, 184, 48), (556, 212, 72), (606, 240, 84), (690, 268, 80)], [(494, 198, 56), (532, 236, 88), (576, 268, 104), (636, 296, 104)], None)}


for _n in ("loopL", "loopR"):                                                                    # broad bands: their eyes drawn in
    _a, _b, _h = BOW[_n]; _c = np.mean(_b, 0); BOW[_n] = (_a, [tuple(_c + (np.array(q) - _c) * (0.8, 0.72, 1)) for q in _b], _h)


def torn(p):
    """The end of a strap in tatters."""
    V = p["V"]; n = len(V) // 10; R = V.reshape(n, 10, 3); d = R[-1] - R[-6]
    for j, q in zip((0, 1, 2, 3, 4), (0.5, -0.7, 0.35, -0.5, 0.2)):
        for z in (j, 9 - j):
            R[-1, z] += d[z] * q; R[-2, z] += d[z] * q * 0.6
    p["V"] = R.reshape(-1, 3)


def cloth(t, b, o, seed=0.0):
    C = mix(flat("#74684F", len(t)), "#95886A", smoothstep(0.1, 0.8, np.sin(t * 9 + seed) * 0.5 + 0.5) * 0.7 * (np.abs(b) < 0.8)); C = mix(C, "#463D30", (np.abs(b) > 0.95) * 0.5); return mix(C, "#4A4133", (~o) * 0.88)


# ==== its limbs ====================================================================================================================
def digits(k, tag, at, L, w, side, bone, seed, share=None):
    """A finger of split wood: places of its joints, w its half breadth and depth."""
    for i, (a, b) in enumerate(zip(L, L[1:])):
        a, b = np.asarray(at(*a)), np.asarray(at(*b)); e = (b - a) * 0.12; timber(k, f"{tag}{i}", a - e, b + e, w, (w[0] * 0.9, w[1] * 0.9), side, bone, share=share, seed=seed + i, rough=1.5)


def add_arms(k, at):
    s = R0 * 0.8 + F0 * 0.6; a, b = at(716, 452, 82), at(800, 632, 128); timber(k, "upperR", a, b, (45, 30), (42, 30), RIGHT, "armR", seed=81, rough=3); rivet(k, "pinR", at(757, 486, 128), 11, "armR")
    a, b = at(852, 566, 132), at(832, 868, 150); w = (66, 54); timber(k, "foreR", a, b, w, (68, 56), RIGHT, "armR", seed=82, rough=5, moss=0.3, cut=6); bands(k, "bandR", a, b, (74, 62), RIGHT, (0.36, 0.78), "armR", high=19, seed=3)
    for i, (x, x1, y1, x2, y2, t) in enumerate(((874, 872, 920, 838, 952, 128), (846, 838, 940, 792, 966, 164), (806, 796, 916, 762, 944, 196))):
        digits(k, f"fingerR{i}", at, [(x, 846, t), (x1, y1, t + 6), (x2, y2, t + 8)], (26, 26), RIGHT, "armR", 90 + i * 3)
    digits(k, "thumbR", at, [(784, 818, 186), (738, 850, 212), (730, 908, 222), (752, 926, 224)], (21, 24), RIGHT, "armR", 99)
    a, b = at(318, 462, -26), at(262, 640, -14); timber(k, "upperL", a, b, (32, 26), (32, 26), RIGHT, "armL", seed=101, rough=3)
    a, b = at(258, 628, -8), at(196, 812, 12); timber(k, "foreL", a, b, (56, 46), (56, 46), RIGHT, "armL", seed=102, rough=4, moss=0.22, cut=-6); bands(k, "bandL", a, b, (63, 53), RIGHT, (0.24, 0.76), "armL", high=18, seed=6)
    for i, (x, x1, y1, x2, y2, t) in enumerate(((178, 158, 866, 200, 900, 2), (200, 190, 884, 240, 912, 32), (226, 226, 868, 268, 888, 58))):
        digits(k, f"fingerL{i}", at, [(x, 794, t), (x1, y1, t + 6), (x2, y2, t + 8)], (24, 24), RIGHT, "armL", 110 + i * 3)
    digits(k, "thumbL", at, [(238, 780, 60), (272, 808, 84), (276, 852, 92)], (18, 21), RIGHT, "armL", 119)


def add_legs(k, at):
    for tag, bone, x0, x1, t0, t1, g in (("R", "legR", 632, 640, 34, 52, 1), ("L", "legL", 386, 372, -26, -8, -1)):
        a, b = at(x0, 776, t0), at(x1, 992, t1); timber(k, "shank" + tag, a, b, (62, 56), (70, 62), R0, bone, seed=130 + g, rough=4); bands(k, "anklet" + tag, a, b, (74, 67), R0, (0.62,), bone, high=15, seed=8 + g)
        for i, r in enumerate((-36, 36)):                                                                                 # two toes, hewn out of the block's foot
            o = at(x1, 992, t1) + R0 * r * U; timber(k, f"toe{tag}{i}", o + (F0 * 30 + UP * 26) * U, o + (F0 * (106 - i * 8) + UP * 21) * U, (31, 27), (27, 21), R0, bone, seed=140 + i + g, rough=2.5)


# ==== its eyes =====================================================================================================================
def moon(top, low, slant, w):
    """An eye of fire: (u, v) about its middle, u toward the other eye. top and low how far it reaches up and down."""
    u = np.linspace(-1, 1, 13); a = np.sqrt(np.clip(1 - u ** 2, 0, 1)); T, L = u * -slant + top * a, u * -slant * 0.55 - low * a; return [(x * w, y) for x, y in zip(u, T)] + [(x * w, y) for x, y in zip(u[::-1][1:-1], L[::-1][1:-1])]


LOOKS = {"Open": (moon(8, 22, 9, 31), "#FFD23C", "#FFF6B8"), "Shut": (moon(-7, 13, 2, 27), "#B9721C", "#E0A038"), "Squeeze": (moon(3, 7, 13, 25), "#FFC83A", "#FFF0A0"), "Fierce": (moon(6, 21, 15, 34), "#FF8A1E", "#FFE27A"), "Smile": (moon(16, -8, -1, 28), "#FFD23C", "#FFF6B8")}
EYES = ((408, 421), (506, 421))


def add_eyes(k, at, state):
    o, col, core = LOOKS[state]
    for i, (x, y) in enumerate(EYES):
        g = 1 if i == 0 else -1; t = 110 + (x - 472) * 0.44; Q = np.array([at(x + g * u, y - v, t) for u, v in o]); c = Q.mean(0); face = TOWARD
        V, F = c_.pillow(Q, c, face * 5 * U, rings=2); m.tint(k, f"eye{i}", (V, F), flat(col, len(V)), "body", glow="#FFC030"); q = c + (Q - c) * (0.6, 0.6, 0.5); V, F = c_.pillow(q, c, face * 9 * U, rings=2); m.tint(k, f"core{i}", (V, F), flat(core, len(V)), "body", glow="#FFE070")


def clopotitan(src, out):
    k = Kit(src, coat="leather"); at = AT; add_tower(k, at); add_bell(k, at); c_.bow(k, at, BOW, ((497, 178, 66), (26, 32, 24), 8), 8, "bow", tone=cloth, jag=torn); add_arms(k, at); add_legs(k, at); u_.build(k, None); c_.eye_states(k, lambda s: add_eyes(k, at, s)); k.export(out)


if __name__ == "__main__":
    clopotitan(*args())
