# Babelossus, the great stone face (Carpathia No. 10082), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/babelossus.py -- <the export's Babelossus.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10082-Babelossus.jpg) and its brief (CP-dex-2-mountains.md, "82.
# Babelossus: the great stone face"): a sentinel of the plateau hewn out of its own sandstone. A great solemn face, a third of its
# height, blocks for brows, blank stone eyes, a wedge of a nose, a long mouth turned down, a square chin; behind it the crown
# falls away in a hill of rock to two broad ledges for shoulders, layered like a cliff's edge and grown over with turf and small
# flowers; a chest in slabs, forearms wider than anything above them, square-fingered hands at the knee, short thick legs with a
# block at each knee and flat broad feet. Rust and cream beds run through all of it, lichen is on it everywhere, and old signs
# glow violet across its brow.
#
# The rock is babelith.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, srgb, smoothstep, unit, spline, outward, sibling, args

l = sibling("babelith"); b = sibling("bradonor"); Bunch = sibling("cerbel").Bunch
w, m, mix, ramp, noise, stone, laid = l.w, l.m, l.mix, l.ramp, l.noise, l.stone, l.laid
SAND, SANDLT, SANDDK, CREASE = l.SAND, l.SANDLT, l.SANDDK, l.CREASE
TURF, TURFLT, TURFDK = "#6E8C3C", "#8FA64E", "#48622A"
RUNE, RUNELT = "#B86CFF", "#9038F0"

BEDS = l.Strata(0.02, 1.78, 13, 85, [(0.17, 0.02, 1), (0.215, 0.017, 0), (0.33, 0.014, 0), (0.505, 0.023, 1), (0.555, 0.019, 0), (0.655, 0.02, 1), (0.7, 0.017, 0), (0.795, 0.018, 1), (0.945, 0.024, 1), (0.99, 0.018, 0), (1.07, 0.024, 1), (1.115, 0.016, 0), (1.44, 0.024, 1), (1.485, 0.018, 0), (1.6, 0.02, 1)], wave=0.026, scale=1.6)
HO, YAW = (0.0, -0.2, 1.455), -5.0
H = m.Head(HO, 3, YAW, 1.1)

HIP = {1: (0.2, 0.02, 0.56), -1: (-0.2, 0.0, 0.56)}
KNEE = {1: (0.255, -0.02, 0.4), -1: (-0.25, -0.09, 0.4)}
FOOT = {1: (0.29, 0.03, 0.06), -1: (-0.275, -0.1, 0.06)}


def flat(s):
    V, F = s; V = np.array(V, float); V[:, 2] = np.maximum(V[:, 2], 0.0); return V, F


def block(k, name, bone, c, r, A, seed, cut=0.4, low=1.0, base=1.0, tip=1.0, cuts=0, patches=(), rough=0.07, long=(0.0, 0.0)):
    """A block hewn square, a piece of its own so that its faces stay flat and its edges hard: r its half sizes along the three
    ways A it is laid (rows: across, away from its front, along), its edges struck off by about cut of its least. low: how
    high its front is at the far end; base, tip: the breadth of its two ends; long: how much it runs on past them. What was
    struck off is pale, its flanks and the edge at its foot dark, so that each stands clear of the next."""
    rs = np.random.RandomState(seed); r = np.array(r, float); e = cut * r.min(); A = np.array(A, float); P = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                q = r * (1 + rs.uniform(-rough, rough, 3)); g = e * rs.uniform(0.55, 1.45, 3)
                for i in range(3):
                    p = q - g; p[i] = q[i]; p = p * (sx, sy, sz); p[:2] *= tip if sz > 0 else base
                    if sz > 0 and sy < 0: p[2] = -r[2] + (p[2] + r[2]) * low
                    p[2] += sz * long[int(sz > 0)]; P.append(p)
    V, F = hull(np.array(P) @ A + np.array(c, float), merge=9); N = np.zeros_like(V)
    for f in F: N[f] = unit(*np.sum([np.cross(V[f[i]] - V[f[0]], V[f[i + 1]] - V[f[0]]) for i in range(1, len(f) - 1)], 0))
    if cuts:                                                                    # finer, for what is painted on it: each face in rounds about its middle
        V2, F2, N2 = [], [], []
        for f in F:
            R = np.vstack([V[f[i]] + (V[f[(i + 1) % len(f)]] - V[f[i]]) * t for i in range(len(f)) for t in np.linspace(0, 1, cuts, endpoint=False)]); o, z, M = V[f].mean(0), len(V2), len(R)
            V2 += [o] + [o + (p - o) * g for g in np.linspace(0, 1, cuts + 1)[1:] for p in R]; F2 += [[z, z + 1 + i, z + 1 + (i + 1) % M] for i in range(M)]
            F2 += [[z + 1 + a * M + i, z + 1 + (a + 1) * M + i, z + 1 + (a + 1) * M + (i + 1) % M, z + 1 + a * M + (i + 1) % M] for a in range(cuts - 1) for i in range(M)]; N2 += [N[f[0]]] * (1 + cuts * M)
        V, F, N = np.array(V2), F2, np.array(N2)
    D = N @ A.T; flank, foot, struck = np.abs(D[:, 0]), -D[:, 2], smoothstep(0.94, 0.82, np.abs(D).max(1))
    C = mix(np.tile(srgb(SAND), (len(V), 1)), SANDLT, 0.25 + struck * 0.65); C = mix(C, SANDLT, smoothstep(0.4, 0.9, N[:, 2]) * 0.4); C = mix(C, SANDDK, smoothstep(0.0, -0.6, N[:, 2]) * 0.7)
    C = mix(C, CREASE, np.maximum(smoothstep(0.82, 0.97, flank) * 0.8, smoothstep(0.35, 0.65, foot) * 0.9))
    m.tint(k, name, (V, F), l.lichen(V, C * (1 + rs.uniform(-0.07, 0.05)), patches, 1.6), bone, surface="shell")


def add_body(k):
    n = [0]
    def lay(S, tag, bone="body"):
        for s in S:
            k.add(f"{tag}{n[0]}", s, SAND, bone, surface="shell"); n[0] += 1
    f = (0, -1, 0)
    # pelvis, the waist's slabs, the breast in two, the back
    lay([stone((0, 0.0, 0.575), (0.235, 0.17, 0.1), 1, taper=1.15), stone((0, -0.01, 0.7), (0.315, 0.2, 0.055), 2), stone((0, -0.005, 0.795), (0.3, 0.19, 0.055), 3), stone((0, 0.0, 0.93), (0.345, 0.205, 0.095), 4, taper=1.12)], "waist")
    for s in (1, -1):
        lay([stone((0.19 * s, -0.09, 1.09), (0.205, 0.165, 0.115), 5 + s, laid((0.06 * s, -0.12, 1), (0.16 * s, -1, 0.1)), taper=0.96)], "breast")
        lay([stone((0.19 * s, 0.12, 1.06), (0.23, 0.13, 0.17), 9 + s)], "back")
        # the ledge over the shoulder: a cliff's edge in three courses, each set back from the one below
        lay([stone((0.535 * s, 0.01, 1.175), (0.23, 0.215, 0.07), 20 + s, laid((-0.08 * s, 0, 1), f), rough=0.05), stone((0.555 * s, 0.01, 1.265), (0.245, 0.235, 0.048), 23 + s, laid((-0.05 * s, 0, 1), f), rough=0.045), stone((0.47 * s, 0.045, 1.335), (0.225, 0.19, 0.045), 26 + s, laid((-0.05 * s, 0, 1), f), rough=0.05)], "ledge")
        # the hill behind the head
        lay([stone((0.235 * s, 0.075, 1.37), (0.23, 0.19, 0.16), 30 + s, laid((-0.45 * s, 0, 1), f), taper=0.75), stone((0.12 * s, 0.07, 1.54), (0.19, 0.18, 0.15), 33 + s, laid((-0.32 * s, -0.05, 1), f), taper=0.72)], "hill")
    lay([stone((0, 0.02, 1.66), (0.18, 0.18, 0.1), 40, taper=0.75), stone((0, 0.02, 1.25), (0.32, 0.17, 0.12), 41)], "hilltop")
    for s, nm in ((1, "R"), (-1, "L")):
        h, q, t = (np.array(x[s]) for x in (HIP, KNEE, FOOT)); o = unit(0.28 * s, -1, 0); bn = f"leg{nm}"
        lay([stone((h + q) / 2 + (0, 0.01, 0.01), (0.155, 0.16, 0.145), 50 + s, laid(h - q, o), taper=0.95), stone((q * 0.5 + t * 0.5) + (0, 0.02, -0.01), (0.175, 0.17, 0.17), 53 + s, laid(q - t, o), taper=0.86)], f"leg{nm}", bn)
        lay([stone(q + o * 0.135 + (0, 0, -0.005), (0.095, 0.055, 0.07), 56 + s, laid((0, 0.1, 1), o), square=6), flat(stone(t + o * 0.03 + (0, 0, -0.005), (0.2, 0.18, 0.085), 59 + s, laid((0, 0.12, 1), o), taper=0.72))], f"foot{nm}", bn)
        x = unit(-o[1], o[0], 0)
        for i in (-1, 0, 1):                                    # three toes, blocks of their own, standing apart
            y = unit(*(o + 0.22 * i * x)); block(k, f"toe{nm}{i}", bn, t * (1, 1, 0) + o * (0.2 - 0.035 * abs(i)) + x * i * 0.134 + (0, 0, 0.061), (0.063, 0.098, 0.056), laid((0, 0, 1), y), 162 + i + 4 * s, cut=0.4, low=0.68, tip=0.96)


def add_arms(k):
    for s, nm in ((1, "R"), (-1, "L")):
        fwd = -0.02 if s > 0 else -0.09
        a, e, r, h = np.array((0.52 * s, 0.0, 1.14)), np.array((0.575 * s, 0.03, 0.93)), np.array((0.615 * s, 0.01 + fwd * 0.5, 0.71)), np.array((0.625 * s, -0.04 + fwd, 0.475)); o = unit(-0.25 * s, -1, 0); S = []
        S += [stone(a * 0.45 + e * 0.55, (0.135, 0.14, 0.15), 70 + s, laid(a - e, o)), stone(e + (0, 0.0, -0.015), (0.115, 0.12, 0.06), 73 + s, laid(a - e, o))]
        S += [stone(r + (0, 0, 0.03), (0.172, 0.175, 0.175), 76 + s, laid(e - h, o), rough=0.06, square=5), stone(r + (0.004 * s, 0, -0.15), (0.165, 0.165, 0.055), 79 + s, laid(e - h, o), rough=0.05)]
        # the hand in hewn blocks, its back to the front and the camera: the fingers side by side along sp, each fallen a little
        # apart from the next, broad at the knuckle and half closed on the palm; the thumb apart from them, on the inner side
        bk = unit(0.6, -0.8, 0) if s > 0 else unit(-0.2, -1, 0); sp = np.array((-bk[1] * s, bk[0] * s, 0)); up = np.array((0, 0, 1.0)); bn = f"arm{nm}"; seed = 290 + 40 * s
        block(k, f"palm{nm}", bn, h - up * 0.02, (0.148, 0.078, 0.092), laid(-up, bk), seed, cut=0.45, base=0.86, tip=1.04, cuts=6, patches=[(h + bk * 0.08 + sp * 0.06 + up * 0.01, 0.04), (h + bk * 0.08 - sp * 0.08 - up * 0.06, 0.024)])
        def digit(tag, p, d, turns, L, r, i):
            """Blocks end to end from p along d, each turned (degrees) in toward the palm, run into one another at the joints."""
            T_ = np.radians(turns)
            for j, (a, l_) in enumerate(zip(T_, L)):
                w_, f_, g = d * math.cos(a) - bk * math.sin(a), bk * math.cos(a) + d * math.sin(a), 1 - 0.07 * j; e0 = r[1] * math.tan((a - T_[j - 1]) / 2) * 0.8 if j else 0.02; e1 = r[1] * math.tan((T_[j + 1] - a) / 2) * 0.5 if j < len(L) - 1 else 0.0
                block(k, f"{tag}{j}", bn, p + w_ * l_ * 0.5, (r[0] * g, r[1] * g, l_ * 0.5), laid(w_, f_), seed + 5 * i + j + 1, cut=0.4, tip=0.96 if j < len(L) - 1 else 0.84, long=(e0, e1), rough=0.05); p = p + w_ * l_
        for i, y in enumerate((-0.122, -0.041, 0.041, 0.12)):
            a = math.radians((i - 1.4) * 8); digit(f"finger{nm}{i}", h + sp * y + bk * (0.024, -0.008, 0.024, -0.014)[i] - up * (0.1, 0.108, 0.106, 0.09)[i], unit(*(sp * math.sin(a) - up * math.cos(a))), ((4, 34, 66), (14, 48, 80), (2, 30, 60), (16, 46, 78))[i], np.array((0.082, 0.07, 0.056)) * (0.96, 1.06, 1.04, 0.9)[i], (0.0415, 0.047), i)
        t = h - sp * 0.128 + bk * 0.03 + up * 0.005; d0 = unit(*(-sp * 0.72 - up * 0.68 + bk * 0.15))
        digit(f"thumb{nm}a", t, d0, (0,), (0.108,), (0.045, 0.047), 5); digit(f"thumb{nm}b", t + d0 * 0.1, unit(*(-sp * 0.1 - up + bk * 0.12)), (0,), (0.088,), (0.041, 0.043), 6)
        P, F = w.whole(m.melt(k, S, 0.0132, 1)); P = BEDS.weather(P, F, amp=0.008, soft=0.013, groove=1.1, keep=lambda q: smoothstep(0.42, 0.37, q[:, 2]))
        T = BVHTree.FromPolygons(P.tolist(), F); L = l.patches_on(T, [(r, (0.5 * s, -1, 0.35), 0.062), (r, (1 * s, -0.35, -0.3), 0.055), (r, (0.15 * s, -1, -0.4), 0.04), (r, (0.7 * s, 1, 0.3), 0.07), (r, (-0.2 * s, 1, -0.3), 0.045), (h, (0.6 * s, -1, 0.1), 0.045), (h, (1 * s, 0.4, -0.1), 0.05), (e, (0.3 * s, -1, 0.4), 0.032), (r, (1 * s, 0.3, 0.5), 0.05)], far=0.5)
        m.tint(k, f"armskin{nm}", (P, F), l.rock(P, F, np.tile(srgb(SAND), (len(P), 1)), size=0.006, strata=BEDS, patches=L, k=1.6), f"arm{nm}", surface="shell")


# ==== the face =======================================================================================================================
def mouth_z(x): return -0.142 - 2.6 * np.abs(x) ** 2


def add_head(k):
    n = [0]
    def lay(tag, S):
        for s in S:
            k.add(f"{tag}{n[0]}", H.put(s), SAND, "head", surface="shell"); n[0] += 1
    lay("skull", [stone((0, 0.02, 0.1), (0.215, 0.18, 0.195), 201, taper=0.8, square=3.6, n=44), stone((0, 0.0, -0.075), (0.205, 0.17, 0.17), 202, taper=1.06, square=4, n=40)])
    lay("chin", [stone((0, -0.135, -0.222), (0.105, 0.06, 0.052), 203, square=5), stone((0, -0.06, -0.2), (0.17, 0.12, 0.06), 204)])
    lay("nose", [stone((0, -0.205, 0.018), (0.038, 0.05, 0.082), 205, laid((0, 0.3, 1), (0, -1, 0)), taper=0.72, square=6, n=26), stone((0, -0.205, -0.058), (0.07, 0.048, 0.03), 206, square=4, n=26)])
    lay("philtrum", [stone((0, -0.155, -0.1), (0.085, 0.045, 0.045), 207)])
    for s in (1, -1):
        lay("brow", [stone((0.113 * s, -0.165, 0.125), (0.098, 0.062, 0.043), 210 + s, laid((-0.24 * s, 0.1, 1), (0.25 * s, -1, 0)), square=4.5, n=30, rough=0.04)])
        lay("cheek", [stone((0.135 * s, -0.115, -0.045), (0.06, 0.07, 0.072), 213 + s, laid((-0.35 * s, 0, 1), (0.4 * s, -1, 0)), n=26), stone((0.14 * s, -0.085, -0.15), (0.055, 0.075, 0.085), 216 + s, laid((-0.1 * s, 0, 1), (0.4 * s, -1, 0)), n=26)])
        lay("ball", [ell((0.106 * s, -0.128, 0.05), (0.056, 0.05, 0.043), sub=3)])
        lay("bag", [tube([(0.178 * s, -0.115, 0.05), (0.157 * s, -0.15, 0.006), (0.1 * s, -0.17, -0.006), (0.052 * s, -0.172, 0.012)], [0.013, 0.016, 0.016, 0.011], seg=8, per=4)])
        lay("fold", [tube([(0.062 * s, -0.19, -0.045), (0.105 * s, -0.168, -0.09), (0.142 * s, -0.135, -0.165)], [0.014, 0.016, 0.01], seg=8, per=4)])
    lay("lip", [tube([(0.11, -0.135, -0.168), (0.055, -0.178, -0.13), (0, -0.19, -0.12), (-0.055, -0.178, -0.13), (-0.11, -0.135, -0.168)], [0.014, 0.019, 0.02, 0.019, 0.014], seg=8, per=4), tube([(0.095, -0.138, -0.19), (0, -0.182, -0.165), (-0.095, -0.138, -0.19)], [0.013, 0.021, 0.013], seg=8, per=4)])


def face_worn(P, F):
    L = (P - H.o) @ H.M / H.s; f = L[:, 1] < -0.05; a = np.abs(L[:, 0]); d = 0.022 * np.exp(-((np.hypot((a - 0.106) / 0.062, (L[:, 2] - 0.05) / 0.04) - 1.05) / 0.2) ** 2) * f
    d += 0.02 * np.exp(-((L[:, 2] - mouth_z(L[:, 0])) / 0.009) ** 2) * smoothstep(0.125, 0.105, a) * f
    return P + (np.array([0, 1.0, 0]) @ H.M.T)[None] * d[:, None]


def glyphs(tree):
    """Old signs in a row across the brow, each a few strokes cut in the stone and lit from within."""
    G = [[[(-1, 1), (0.6, 1), (-0.3, 0.1), (0.9, 0), (-0.4, -1)]], [[(0.3, -1), (0.3, 1), (-0.7, 0.35)], [(-0.75, -0.45), (-0.6, -0.5)]], [[(-0.6, -1), (-0.6, 1), (0.8, 0.45), (-0.3, -0.1), (0.8, -1)]],
         [[(0, 0.35), (0.6, -0.15), (0, -0.65), (-0.6, -0.15), (0, 0.35)], [(-0.85, 1.05), (-0.5, 0.6)], [(0.85, 1.05), (0.5, 0.6)], [(-0.4, -0.95), (0, -1.35), (0.4, -0.95)]], [[(-0.8, 0.9), (0.7, 0.9), (0.7, -0.1)], [(-0.7, 0.1), (-0.7, -0.9), (0.8, -0.9)]]]
    S = []
    for g, x0 in zip(G, (-0.132, -0.066, 0.0, 0.066, 0.13)):
        for line in g:
            Q = []
            for a, c in zip(line[:-1], line[1:]):
                for t in np.linspace(0, 1, 4)[:-1]: Q.append((a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t))
            Q.append(line[-1]); P = []
            for u, v in Q:
                x, z = x0 + u * 0.024, 0.214 + v * 0.029 - 0.55 * x0 * x0; h = tree.ray_cast(Vector(H.at(x, -0.6, z)), Vector(H.way(0, 1, 0)))
                if h[0] is not None: P.append(np.array(h[0]) + np.array(h[1]) * 0.002)
            if len(P) > 1: S.append(tube(P, [0.0078] * len(P), seg=6, per=1))
    return m.join([outward(s) for s in S])


# ==== turf ===========================================================================================================================
def add_turf(k, tree):
    """Turf on the two ledges and up the foot of the hill, ragged at its edge, with tufts of grass and small flowers."""
    rs = np.random.RandomState(1082)
    def on(x, y, top=1.62):
        h = tree.ray_cast(Vector((x, y, top)), Vector((0, 0, -1))); return (np.array(h[0]), np.array(h[1])) if h[0] is not None and h[0][2] > 1.2 else None
    for s in (1, -1):
        c = np.array((0.53 * s, 0.015)); nu, nv = 40, 7; th = np.linspace(0, 2 * math.pi, nu, endpoint=False); G = np.zeros((nu, nv, 3))
        E = 1 + 0.1 * np.sin(3 * th + s) + 0.07 * np.sin(7 * th) + 0.09 * (np.arange(nu) % 2)
        for i in range(nu):
            for j in range(nv):
                r = E[i] * (j / (nv - 1)); p = on(c[0] + math.cos(th[i]) * r * 0.222, c[1] + math.sin(th[i]) * r * 0.2); G[i, j] = p[0] if p else G[i, j - 1] + (0, 0, -0.02)
        q = np.linspace(0, 1, nv)[None]; U = G + np.array([0, 0, 1.0]) * (0.02 * np.sqrt(np.clip(1.03 - q ** 4, 0, 1)))[..., None]; C = mix(np.tile(srgb(TURF), (nu * nv, 1)), TURFLT, smoothstep(0.1, 0.6, noise(U.reshape(-1, 3), 0.5, 2.0))); C = mix(C, TURFDK, np.repeat(smoothstep(0.75, 1.0, q), nu, 0).ravel())
        m.tint(k, f"turf{s}", *(lambda sh: (sh[0], sh[1]))(b.shell(U, G - (0, 0, 0.02), C.reshape(U.shape), np.tile(srgb(TURFDK), (nu, nv, 1)), closed=True)), "body", surface="leaf")
        B = Bunch()
        for i in range(17):
            a, r = rs.uniform(0, 6.28), rs.uniform(0.35, 1.0) ** 0.5; p = on(c[0] + math.cos(a) * r * 0.215, c[1] + math.sin(a) * r * 0.19)
            if not p: continue
            for j in range(4):
                o = np.array([rs.uniform(-1, 1), rs.uniform(-1, 1), 0]); q = p[0] + o * 0.012 + (0, 0, 0.012); L = rs.uniform(0.055, 0.1); t = q + o * 0.35 * L + (0, 0, L); x = unit(-o[1] - 0.3, o[0] + 0.4, 0) * 0.0085
                B.add(hull([q - x, q + x, q + np.cross(x, (0, 0, 1)), t], merge=0), (TURFLT, TURF, TURFDK, TURF)[j])
        for i, (x, y, kind) in enumerate(((0.64, -0.16, 0), (0.5, -0.18, 1), (0.72, -0.05, 2), (0.42, -0.15, 0), (0.6, -0.04, 1), (0.5, 0.12, 2), (0.7, 0.13, 0), (0.58, 0.2, 1), (0.36, -0.12, 2))):
            p = on(x * s, y)
            if not p: continue
            c2 = p[0] + (0, 0, 0.055 + 0.016 * (i % 3)); B.stalk([p[0], c2], 0.0055, TURFDK, seg=5, per=1); B.flower(c2, (0.25 * s, -0.55 if y < 0.08 else 0.55, 0.75), 0.027, None, ("#F6CE3C", "#F3F1EA", "#A46CE0")[kind], ("#E09A20", "#D8D4C4", "#7C46BC")[kind], ("#D07A18", "#F0C040", "#F6D860")[kind], cup=0.15, wide=0.72)
        B.put(k, f"meadow{s}", "body")


SPOTS = [((0, 0, z), d, r) for z, d, r in ((1.09, (0.35, -1, 0.05), 0.075), (1.06, (-0.5, -1, 0), 0.066), (0.95, (0.62, -1, 0), 0.045), (0.9, (-0.62, -1, 0), 0.052), (0.79, (0.1, -1, 0), 0.028), (1.42, (1, -0.45, 0), 0.05), (1.45, (-1, -0.4, 0.1), 0.05), (1.2, (0.9, -0.55, 0), 0.04), (1.2, (-0.95, -0.55, 0), 0.036),
         (1.1, (0.3, 1, 0), 0.085), (1.35, (-0.3, 1, 0.1), 0.08), (0.93, (-0.45, 1, 0), 0.06), (1.55, (0.35, 1, 0.1), 0.06), (0.7, (0.35, 1, 0), 0.05), (1.26, (0.75, 0.6, 0), 0.045), (1.74, (0.5, -0.3, 0.8), 0.045))]


def babelossus(src, out):
    k = Kit(src, coat="shell")
    add_body(k); tree = l.on_skin(k, 0.0145)
    L = l.patches_on(tree, SPOTS) + l.patches_on(tree, [((HIP[s][0], 0, 0.5), (0.4 * s, -1, 0.1), 0.055) for s in (1, -1)] + [((KNEE[s][0], 0, 0.22), (0.5 * s, 1, 0), 0.05) for s in (1, -1)] + [((KNEE[1][0], 0, 0.25), (1, -0.5, 0), 0.04)], far=0.6)
    add_arms(k); add_turf(k, tree); done = l.chiselled(k, lambda P, F: (lambda Q: np.column_stack([Q[:, :2], np.maximum(Q[:, 2], 0)]))(BEDS.weather(P, F, amp=0.0085, soft=0.013, groove=1.1, keep=lambda q: smoothstep(0.12, 0.08, q[:, 2]) * 0.9)))
    m.build(k, lambda P, C: l.rock(P, k.surfaces[k.name][1], C, size=0.0075, strata=BEDS, patches=L, k=1.6), voxel=0.0156, smooth=1, band=0.01, wband=0.03); done()
    add_head(k); P, F = k._fuse(0.011, 1); P = face_worn(P, F); T = BVHTree.FromPolygons(P.tolist(), F)
    FL = l.patches_on(T, [(H.at(*c), H.way(*d), r) for c, d, r in (((0.17, 0, -0.03), (0.5, -1, 0), 0.034), ((-0.16, 0, -0.06), (-0.4, -1, 0), 0.026), ((0.035, 0, -0.225), (0, -1, 0), 0.03), ((0.1, 0, 0.29), (0.2, -1, 0.5), 0.04), ((-0.14, 0, 0.27), (-0.4, -1, 0.3), 0.032), ((0.19, 0.03, -0.12), (1, -0.4, 0), 0.034))], far=0.4)
    k.add("signs", glyphs(T), RUNE, "head", fuse=False, glow=RUNELT)
    done = l.chiselled(k, face_worn)
    def face(P, C):
        C = l.rock(P, k.surfaces["face"][1], C, size=0.0045, patches=FL, k=1.6, blot=0.3); Q = (P - H.o) @ H.M / H.s; a = np.abs(Q[:, 0]); f = Q[:, 1] < -0.06
        C = mix(C, CREASE, smoothstep(1.25, 0.8, np.hypot((a - 0.105) / 0.07, (Q[:, 2] - 0.056) / 0.036)) * f * 0.8); C = mix(C, "#2B231D", np.exp(-((Q[:, 2] - mouth_z(Q[:, 0])) / 0.0115) ** 2) * smoothstep(0.13, 0.112, a) * f * 0.95)
        for x0, x1, z0, z1 in ((0.066, 0.158, -0.055, -0.185),):
            t = np.clip((Q[:, 2] - z0) / (z1 - z0), 0, 1); C = mix(C, CREASE, np.exp(-((a - x0 - (x1 - x0) * t ** 1.3) / 0.008) ** 2) * ((Q[:, 2] < z0) & (Q[:, 2] > z1)) * f * 0.75)
        return C
    m.build(k, face, voxel=0.011, smooth=1, band=0.006, wband=0.03, name="face"); done()
    l.stone_eyes(k, [(s, H.at(0.106 * s, -0.17, 0.05), H.way(0.3 * s, -1, 0.0)) for s in (1, -1)], (0.05, 0.031), [(-1.0, -0.15), (-0.5, -0.7), (0.15, -0.85), (0.8, -0.45), (1.0, 0.1), (0.6, 0.66), (0.0, 0.8), (-0.6, 0.45)], "#C9C0AA", "#8C8270", "#A59B86", "#241D17", surface="face", lift=0.005, fierce=(0.0, 0.62), rim=1.14)
    k.export(out)


if __name__ == "__main__":
    babelossus(*args())
