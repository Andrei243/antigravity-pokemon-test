# Spiriduke (Carpathia No. 10028) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/spiriduke.py -- <the export's Spiriduke.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10028-Spiriduke.jpg) and its brief (CP-dex-1-plateau.md, 28): the
# house imp grown old, hanging in the air. A knitted red cap as large as its head, its cuff low on the brow, the bag of it
# fallen over behind the near ear to a brass bell at the shoulder; a tan face all creases, two glowing green eyes narrowed
# under a scowl, a nose like a carrot and a sly smile; ears as long as the head is wide, hollow, their points up; a dark red
# waistcoat corded and embroidered in gold, open over a thin chest; in the far hand a clay lamp with its flame, in the near
# one an iron ring with four old keys, each hanging by itself; below the waistcoat the body goes to hearth smoke that turns
# over in eddies and curls away, sparks in it.
#
# spiriduketale.py builds this again with a dress of its own: air (the smoke's colours) and hearth (what burns on the lamp;
# LAMP is the place of its wick, LAMPBONE the bone that carries it).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, sheet, srgb, smoothstep, tri, unit, spline, outward, flame, torus, lathe, sibling, args

ct = sibling("cartitel")
nv, mi, ly, lu, ie, mu, Pic = ct.nv, ct.mi, ct.ly, ct.lu, ct.ie, ct.mu, ct.Pic
Fur, Frame, loft, mix, tint, build = nv.Fur, nv.Frame, nv.loft, nv.mix, nv.tint, nv.build

SKIN, SKIND, SKINL, EARIN, CREASE = "#C39D74", "#94704F", "#DCBC94", "#A97662", "#6E4C37"
CAP, CAPL, CAPD, CUFF, CUFFL, CUFFD = "#BC4538", "#D8685A", "#872C28", "#C9503F", "#E27A66", "#8E3029"
VEST, VESTD, GOLD, GOLDL, GOLDD = "#7A2C30", "#4E1C22", "#D9AE4C", "#F3D88A", "#8E6A28"
IRON, IRONL, RUST, CLAY, CLAYL, CLAYD = "#5B514D", "#8C827C", "#8A5136", "#B5714E", "#D79A74", "#7A4630"
AIR = dict(top="#A98F7A", mid="#8E827C", dark="#645A5B", light="#B3A79F", spark="#FF9A4A")
INK, GREEN, GREEND, GREENL = "#2A1A16", "#3FE39A", "#1C8E60", "#B9FFDC"

# Skeleton: body (0, 0, 0.503), tail (0, 0, 0.403), arms (+-0.09, 0, 0.583), head (0, 0, 0.633), ears (+-0.1, 0, 0.743).
VOXEL, SMOOTH, ARM = 0.0056, 3, 0.5
PX = Pic(0.00104, 485, 1089, yaw=0)
R_, TOWARD = np.array(Pic.R), unit(*(Pic.A * -0.9848 + np.array([0, 0, 0.1736])))
FACE = -np.array(Pic.A)                                                                      # level, toward the front camera
LAMP = PX.mid_(188, 506, -0.29)
LAMPBONE = "armL"
TORSO = [(0.36, 0.115, 0.098), (0.4, 0.124, 0.104), (0.45, 0.121, 0.1), (0.5, 0.116, 0.09), (0.55, 0.113, 0.082), (0.58, 0.1, 0.074), (0.6, 0.08, 0.064), (0.625, 0.05, 0.05)]
CY = 0.01


def share_of(side):
    return lambda V, side=side: {f"arm{side}": np.full(len(V), ARM), "body": np.full(len(V), 1 - ARM)}


def girth(z):
    return [np.interp(z, [t[0] for t in TORSO], [t[i] for t in TORSO]) for i in (1, 2)]


def add_body(k):
    k.add("trunk", loft([((0, CY, z), a, b, b) for z, a, b in TORSO], (0, 1, 0), seg=34), SKIN, "body"); k.add("neck", tube([(0, 0.004, 0.59), (-0.008, -0.006, 0.66)], [0.05, 0.05], seg=18), SKIN, "head")
    S = [PX.flat(x, y, a) for x, y, a in ((490, 660, 0), (490, 715, 0), (468, 772, 0), (484, 826, -0.01), (532, 856, -0.02), (582, 846, -0.02), (606, 872, -0.01), (582, 908, 0), (558, 928, 0), (574, 956, 0))]
    k.add("smoke", tube(S, [0.116, 0.112, 0.08, 0.057, 0.041, 0.036, 0.032, 0.023, 0.014, 0.004], seg=26), SKIN, "tail")
    for i, (L, r) in enumerate((([(514, 806), (556, 804), (566, 772), (598, 752), (616, 702)], (0.038, 0.024, 0.0185, 0.014, 0.003)), ([(420, 690), (374, 706), (346, 742), (364, 784), (350, 830)], (0.046, 0.026, 0.019, 0.014, 0.003)), ([(446, 806), (412, 844), (420, 890), (462, 922), (522, 926)], (0.044, 0.026, 0.019, 0.014, 0.003)))):
        k.add(f"wisp{i}", tube([PX.flat(x, y, 0.02 - 0.05 * (i == 2)) for x, y in L], list(r), seg=16), SKIN, "tail")
    for side, L, r in (("R", [(596, 524, 0.1), (632, 552, 0.152), (662, 596, 0.19), (676, 644, 0.2)], (0.034, 0.033, 0.029, 0.024)), ("L", [(396, 532, -0.09), (366, 570, -0.122), (344, 600, -0.146), (312, 580, -0.176), (288, 560, -0.2)], (0.034, 0.031, 0.03, 0.026, 0.023))):
        Q = [PX.mid_(*p) for p in L]; k.add(f"arm{side}", tube(Q, list(r), seg=18), SKIN, f"arm{side}")
    return S


HANDR, HANDL = PX.mid_(684, 684, 0.205), PX.mid_(262, 552, -0.22)


def add_hands(k):
    ie.fist(k, "R", HANDR, unit(0.04, 0, -1), -FACE, 0.041, SKIN, CREASE, "armR", thumb=-1, grip=0.05); ie.fist(k, "L", HANDL, unit(*(-R_ + (0, 0, 0.12))), FACE, 0.038, SKIN, CREASE, "armL", thumb=1, grip=0.1)


# ==== the head ===================================================================================================================
def head_frame(k):
    return Frame(k, (-0.018, -0.02, 0.704), 0.13, yaw=6, pitch=0)


EARS = {1: (np.array([0.09, -0.006, 0.688]), np.array([0.372, 0.05, 0.862]), unit(0.36, -0.93, 0.05)), -1: (np.array([-0.118, 0.0, 0.692]), np.array([-0.31, 0.03, 0.866]), unit(0.12, -0.99, 0.05))}


def ear_at(s, u, v):
    a, b, n = EARS[s]; d = b - a; L = np.linalg.norm(d); w = np.cross(n, d / L); w = w if w[2] > 0 else -w; W = 0.054 * np.interp(u, [0, 0.1, 0.24, 0.42, 0.62, 0.8, 0.92, 1.0], [0.62, 0.86, 1.0, 0.92, 0.66, 0.36, 0.16, 0.02])
    u, v, W = np.asarray(u)[..., None], np.asarray(v)[..., None], np.asarray(W)[..., None]
    return a + d * u + w * (W * v - 0.03 * np.sin(np.pi * u) + 0.012 * (1 - v) * np.exp(-((u - 0.1) / 0.1) ** 2) * -1) + n * (0.02 * v ** 2 * np.sin(np.pi * np.clip(u + 0.12, 0, 1)) - 0.008)


def add_head(k, F):
    F.add("skull", ell((0, 0.05, 0.12), (1.0, 0.98, 0.86)), SKIN); F.add("face", ell((0, -0.2, -0.2), (0.9, 0.8, 0.72)), SKIN)
    F.add("jaw", ell((0, -0.36, -0.52), (0.64, 0.6, 0.4)), SKIN); F.add("chin", ell((0, -0.74, -0.76), (0.26, 0.22, 0.17)), SKIN)
    F.add("cheek", ell((0.52, -0.68, -0.28), (0.27, 0.24, 0.2)), SKIN, both=True)
    bare = Fur(k, VOXEL, SMOOTH, 1).tree
    F.add("nose", tube([(0, -0.86, 0.22), (0, -1.12, 0.02), (0, -1.42, -0.24), (0, -1.68, -0.46), (0.0, -1.86, -0.62)], [0.17, 0.24, 0.21, 0.14, 0.035], seg=20), SKIN)
    F.add("wing", ell((0.2, -1.0, -0.16), (0.14, 0.17, 0.12)), SKIN, both=True)
    for s in (1, -1):
        F.add(f"brow{s}", tube([(0.13 * s, -1.0, 0.2), (0.3 * s, -0.98, 0.33), (0.55 * s, -0.86, 0.44), (0.78 * s, -0.62, 0.4)], [0.07, 0.1, 0.095, 0.04], seg=12, per=5), SKIN)
        F.add(f"bag{s}", tube([(0.2 * s, -0.9, -0.03), (0.45 * s, -0.88, -0.08), (0.72 * s, -0.68, 0.02)], [0.035, 0.06, 0.03], seg=10, per=5), SKIN)
        k.add(f"lobe{s}", sheet(lambda u, v, s=s: ear_at(s, u, v * 2 - 1), 26, 15, 0.02), SKIN, "earR" if s > 0 else "earL")
        E = [ear_at(s, u, -1.0) for u in (0.02, 0.12, 0.24, 0.4, 0.58, 0.76, 0.92)] + [ear_at(s, 1.0, 0.0)] + [ear_at(s, u, 1.0) for u in (0.92, 0.76, 0.58, 0.4, 0.24, 0.12, 0.02)]; k.add(f"rim{s}", tube(E, [0.013, 0.013, 0.013, 0.0125, 0.012, 0.011, 0.009, 0.006, 0.009, 0.011, 0.012, 0.0125, 0.013, 0.013, 0.013], seg=12), SKIN, "earR" if s > 0 else "earL")
    return bare


def add_creases(k, F, tree):
    def line(name, pts, r, colour=CREASE):
        L = [ie.cast(tree, F, x, z, d=(0.45 * np.sign(x) * min(1, abs(x) * 2), -1, 0), y=0) for x, _, z in spline([(x, 0, z) for x, z in pts], per=5)]; n = len(L); k.add(name, tube(L, [r * F.g * min(1, 0.35 + 0.4 * min(i, n - 1 - i)) for i in range(n)], seg=6, per=1), colour, "head", fuse=False)
    line("smile", [(-0.4, -0.42), (-0.22, -0.53), (0.05, -0.56), (0.34, -0.49), (0.58, -0.32), (0.66, -0.2)], 0.026, INK); line("dimple", [(0.6, -0.17), (0.68, -0.2), (0.73, -0.27)], 0.02)
    line("lip", [(-0.06, -0.68), (0.06, -0.7), (0.17, -0.67)], 0.016); line("fold0", [(-0.24, 0.55), (0.0, 0.6), (0.26, 0.56)], 0.016); line("fold1", [(-0.17, 0.44), (0.0, 0.48), (0.17, 0.45)], 0.014)
    for s in (1, -1):
        line(f"frown{s}", [(0.05 * s, 0.38), (0.07 * s, 0.27), (0.05 * s, 0.18)], 0.017); line(f"crow{s}", [(0.82 * s, 0.12), (0.9 * s, 0.16)], 0.014); line(f"under{s}", [(0.34 * s, -0.14), (0.5 * s, -0.17), (0.68 * s, -0.08)], 0.015)


def knitted(k, name, L, Rx, ribs, colours, bone, N=90, base=None, bump=0.028, cable=0.0):
    """A knitted bag swept along L, its ribs standing out of it. base: the first ring's own half axes."""
    n = len(L); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); t = np.linspace(0, 2 * math.pi, N, endpoint=False); A = np.zeros_like(L); a = unit(1, 0, 0)
    for i in range(n): a = unit(*(a - T[i] * (a @ T[i]))); A[i] = a
    B = np.cross(T, A); s = np.linspace(0, 1, n)[:, None]; rib = np.cos(t * ribs)[None] * (1 - 0.5 * s); purl = np.cos(np.arange(n) * 1.9)[:, None] * np.cos(t * ribs)[None]
    G = Rx[:, None] * (1 + bump * rib * 0.7 + bump * 0.5 * purl); V = L[:, None] + A[:, None] * (G * np.cos(t))[..., None] + B[:, None] * (G * np.sin(t))[..., None]; V = V.reshape(-1, 3); q = (rib * 0.7 + purl * 0.4).ravel(); c, l, d = colours
    C = mix(mix(np.tile(srgb(c), (len(V), 1)), d, smoothstep(-0.35, -0.95, q) * 0.75), l, smoothstep(0.55, 1.0, q) * 0.55); F = [[i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j] for i in range(n - 1) for j in range(N)] + [list(range(N))[::-1], [(n - 1) * N + j for j in range(N)]]
    tint(k, name, outward((V, F)), C, bone, surface="cloth")


def add_cap(k, F):
    n = unit(0.0, 0.26, 1.0); c = F.at((0.0, 0.1, 0.62)); L = spline([c - n * 0.004, c + (0.008, 0.016, 0.062), c + (0.044, 0.05, 0.116), c + (0.104, 0.104, 0.112), c + (0.158, 0.156, 0.044), c + (0.182, 0.186, -0.06), c + (0.202, 0.2, -0.15), c + (0.222, 0.214, -0.222)], n=54)
    K = [int(np.linalg.norm(L - (c + np.array(p)), axis=1).argmin()) for p in ((0, 0, 0), (0.008, 0.016, 0.062), (0.044, 0.05, 0.116), (0.104, 0.104, 0.112), (0.158, 0.156, 0.044), (0.182, 0.186, -0.06), (0.202, 0.2, -0.15), (0.222, 0.214, -0.222))]
    R = np.interp(np.arange(54), K, [0.148, 0.15, 0.124, 0.09, 0.064, 0.046, 0.03, 0.013])
    for _ in range(3): R[1:-1] = (R[:-2] + 2 * R[1:-1] + R[2:]) / 4
    knitted(k, "cap", L, R, 22, (CAP, CAPL, CAPD), "head", N=88)
    # the cuff: a rolled band, its knit in chevrons
    a = unit(1, 0, 0); b = np.cross(n, a); N, m = 132, 14; t = np.linspace(0, 2 * math.pi, N, endpoint=False); h = np.linspace(0, 2 * math.pi, m, endpoint=False); tt, hh = np.meshgrid(t, h, indexing="ij"); q = np.cos(tt * 22 + 2.2 * np.abs(np.sin(hh)) * np.sign(np.cos(hh)))
    out = 0.0165 * np.cos(hh) * (1 + 0.16 * q * (np.cos(hh) > 0)); up = 0.036 * np.sin(hh); e = np.cos(tt)[..., None] * a * (0.146 + out)[..., None] + np.sin(tt)[..., None] * b * (0.143 + out)[..., None]
    V = (c + n * 0.004 + e + n * up[..., None]).reshape(-1, 3); q = q.ravel(); C = mix(mix(np.tile(srgb(CUFF), (len(V), 1)), CUFFD, smoothstep(-0.3, -0.9, q) * 0.85), CUFFL, smoothstep(0.45, 1.0, q) * 0.6)
    tint(k, "cuff", outward((V, [[i * m + j, i * m + (j + 1) % m, ((i + 1) % N) * m + (j + 1) % m, ((i + 1) % N) * m + j] for i in range(N) for j in range(m)])), C, "head", surface="cloth")
    # the bell
    e = L[-1]; d = unit(0.05, 0, -1); r = 0.028; p = e + d * r * 1.15; k.add("bell", outward(ell(p, (r, r, r), sub=3)), GOLD, "head", fuse=False, surface="metal"); k.add("bellband", outward(torus(p, d, r * 1.0, r * 0.13, seg=26, rseg=8)), GOLDL, "head", fuse=False, surface="metal")
    f = unit(*(FACE - d * (FACE @ d))); k.add("bellslit", outward(tube([p + (f * math.cos(a) + d * math.sin(a)) * r * 0.99 for a in np.linspace(0.32, 1.35, 6)], [r * 0.17, r * 0.12, r * 0.1, r * 0.1, r * 0.1, r * 0.1], seg=8, per=1)), INK, "head", fuse=False); k.add("bellloop", outward(torus(e + d * 0.001, FACE, r * 0.3, r * 0.12, seg=14, rseg=6)), GOLDD, "head", fuse=False, surface="metal")


# ==== the waistcoat =================================================================================================================
Z0, Z1 = 0.446, 0.628
SHELL = [(0.44, 0.146, 0.13), (0.47, 0.134, 0.113), (0.51, 0.129, 0.1), (0.555, 0.131, 0.095), (0.585, 0.126, 0.09), (0.608, 0.104, 0.08), (0.628, 0.07, 0.064)]
def edge(z): return np.radians(np.interp(z, [Z0, 0.5, 0.56, Z1], [33, 31, 27, 34]))
def on_vest(t, z, o=0.0):
    t, z = np.asarray(t, float), np.asarray(z, float); a, b = [np.interp(z, [q[0] for q in SHELL], [q[i] for q in SHELL]) for i in (1, 2)]; f = o
    return np.stack([(a + f) * np.sin(t), CY - (b + f) * np.cos(t), z - 0.014 * np.exp(-((np.abs(t) - edge(z)) / 0.3) ** 2) * np.clip((0.5 - z) / 0.05, 0, 1)], -1)


def add_vest(k):
    at = lambda u, v: on_vest(edge(Z0 + (Z1 - Z0) * u) + (2 * math.pi - 2 * edge(Z0 + (Z1 - Z0) * u)) * v, Z0 + (Z1 - Z0) * u); V, F = sheet(at, 22, 80, 0.011); z = V[:, 2]
    tint(k, "vest", outward((V, F)), mix(np.tile(srgb(VEST), (len(V), 1)), VESTD, np.maximum(smoothstep(0.02, 0.1, V[:, 1]) * 0.55, 0.6 * smoothstep(0.0, -0.9, np.cos(np.arctan2(V[:, 0], -V[:, 1]) * 9)) * smoothstep(0.52, 0.46, z))), "body", surface="cloth")
    g = lambda name, P, r, c=GOLD: k.add(name, outward(tube(P, r if isinstance(r, list) else [r] * len(P), seg=8, per=2)), c, "body", fuse=False, surface="metal")
    zs = np.linspace(Z0, Z1, 9); t = np.linspace(edge(Z0), 2 * math.pi - edge(Z0), 34); g("hem", on_vest(t, np.full(34, Z0), 0.002), 0.0078); t = np.linspace(edge(Z1), 2 * math.pi - edge(Z1), 20); g("collar", on_vest(t, np.full(20, Z1), 0.002), 0.0068)
    for s in (1, -1):
        g(f"front{s}", on_vest(s * edge(zs), zs, 0.002), 0.0074)
        way = lambda d, z: on_vest(s * (edge(z) + np.asarray(d) / 0.105), z, 0.007)
        for i, L in enumerate(([(0.018, 0.588), (0.03, 0.584), (0.032, 0.568), (0.019, 0.552), (0.019, 0.534), (0.034, 0.522), (0.05, 0.528), (0.05, 0.543), (0.04, 0.544)], [(0.018, 0.472), (0.03, 0.49), (0.045, 0.482), (0.055, 0.466), (0.07, 0.468), (0.08, 0.484), (0.07, 0.496), (0.061, 0.488)], [(0.018, 0.5), (0.026, 0.508), (0.02, 0.516)])):
            P = spline([(d, 0, q) for d, q in L], per=4); m = len(P); g(f"curl{s}{i}", way(P[:, 0], P[:, 2]), [0.0046 * min(1, 0.45 + 0.2 * min(j, m - 1 - j)) for j in range(m)], GOLDL)
    for side, a, b in (("R", (0.105, 0.0, 0.0), 1), ("L", (0.0, 0.0, 0.0), -1)):
        Q = [p for p in k.parts if p["name"] == f"arm{side}"][0]["V"]; L = spline([PX.mid_(*p) for p in (((596, 524, 0.1), (632, 552, 0.152), (662, 596, 0.19)) if b > 0 else ((396, 532, -0.09), (366, 570, -0.122), (344, 600, -0.146)))], n=60); i = int(np.abs(np.abs(L[:, 0]) - (0.13 if b > 0 else 0.122)).argmin()); c, d = L[i], unit(*(L[i + 2] - L[i - 2])); k.add(f"armhole{side}", outward(torus(c, d, 0.0375, 0.0078, seg=30, rseg=8)), GOLD, "body", fuse=False, surface="metal")


# ==== what it holds =================================================================================================================
def key(k, i, p, d, long):
    """An old key hung by its bow from p, its shaft along d, its bit to one side, all of it turned to the front camera."""
    n = FACE; w = unit(*np.cross(n, d)); s = -1 if i < 2 else 1; q = p + d * 0.013; add = lambda name, sh, c: k.add(f"key{i}{name}", outward(sh), c, "armR", fuse=False, surface="metal", share=None) or k.parts[-1].update(share=share_of("R")); c = IRON if i % 2 else "#6A5A50"
    k.add(f"key{i}bow", outward(torus(q, n, 0.0135, 0.0052, seg=18, rseg=7)), c, "armR", fuse=False, surface="metal"); a = q + d * 0.016; b = q + d * long
    k.add(f"key{i}shaft", outward(tube([a - d * 0.004, a + d * 0.003, a + d * 0.006, a + d * 0.012, b], [0.0085, 0.0095, 0.0062, 0.0062, 0.0066], seg=9, per=1)), c, "armR", fuse=False, surface="metal")
    for j, (h, l) in enumerate(((0.008, 0.024), (0.026, 0.018))):
        m = b - d * h + w * s * l * 0.5; V = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float) * 0.5; V = m + V[:, :1] * w * l + V[:, 1:2] * n * 0.0085 + V[:, 2:] * d * 0.0105
        k.add(f"key{i}bit{j}", outward((V, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])), RUST if j else c, "armR", fuse=False, surface="metal")


def add_keys(k):
    R = 0.058; c = HANDR + (0, 0, -0.052) + FACE * 0.004; k.add("ring", outward(torus(c, FACE, R, 0.0068, seg=44, rseg=9)), IRON, "armR", fuse=False, surface="metal")
    for i, (a, tilt, long, o) in enumerate(((-34, -15, 0.092, 0.004), (-8, -2, 0.104, -0.004), (20, 14, 0.092, 0.005), (46, 30, 0.088, -0.003))):
        r = math.radians(a); p = c + (R_ * math.sin(r) + np.array([0, 0, -math.cos(r)])) * (R - 0.004) + FACE * o; t = math.radians(tilt); key(k, i, p, unit(*(R_ * math.sin(t) + np.array([0, 0, -math.cos(t)]))), long)


def wick(k):
    """The lamp's own small flame and its heart."""
    k.add("flame", flame(LAMP + (0, 0, -0.004), (0.04, 0, 1), 0.088, 0.046, thick=0.02, lean=0.16), "#FF9A48", LAMPBONE, fuse=False, glow="#FF8E3C"); k.add("flameheart", flame(LAMP + FACE * 0.012 + (0, 0, -0.002), (0.04, 0, 1), 0.05, 0.026, thick=0.012, lean=0.14), "#FFE9A8", LAMPBONE, fuse=False, glow="#FFE9A8")


def add_lamp(k):
    c = LAMP + (0, 0, -0.036); add = lambda name, sh, col: k.add(name, outward(sh), col, LAMPBONE, fuse=False, surface="shell"); S = np.stack([R_, FACE, (0, 0, 1.0)])
    prof = [(0, -0.04), (0.031, -0.04), (0.033, -0.034), (0.017, -0.026), (0.02, -0.02), (0.038, -0.012), (0.045, 0.0), (0.044, 0.009), (0.035, 0.016), (0.03, 0.017), (0.024, 0.026), (0.012, 0.031), (0.0, 0.032)]
    V, F = lathe((0, 0, 0), (0, 0, 1), prof, seg=36); h = V[:, 2]; V = V * [1.22, 1, 1]; C = mix(mix(np.tile(srgb(CLAY), (len(V), 1)), CLAYD, np.maximum(smoothstep(-0.005, -0.022, h), (np.abs(h - 0.0165) < 0.002) * 1.0)), CLAYL, smoothstep(0.004, 0.009, h) * smoothstep(0.014, 0.01, h)); tint(k, "lamp", outward((V @ S + c, F)), C, LAMPBONE, surface="shell")
    add("spout", tube([c - R_ * 0.03 + (0, 0, -0.004), c - R_ * 0.058 + (0, 0, 0.0), c - R_ * 0.076 + (0, 0, 0.012), c - R_ * 0.09 + (0, 0, 0.017)], [0.024, 0.0175, 0.013, 0.0105], seg=14), CLAY); add("lip", torus(c - R_ * 0.0905 + (0, 0, 0.0172), unit(*(-R_ + (0, 0, 0.4))), 0.0088, 0.0042, seg=16, rseg=6), CLAYL)
    add("handle", tube([c + R_ * 0.045 + (0, 0, 0.008), c + R_ * 0.062 + (0, 0, 0.026), c + R_ * 0.086 + (0, 0, 0.024), c + R_ * 0.09 + (0, 0, 0.0), c + R_ * 0.072 + (0, 0, -0.014), c + R_ * 0.046 + (0, 0, -0.006)], [0.0075] * 6, seg=9), CLAY)


# ==== colour ========================================================================================================================
def skin(F, S, air):
    Q = spline(S, n=120)
    def colour(P, C):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]; q = F.back(P); hd = (z > 0.6) & (np.abs(x + 0.018) < 0.16)
        C = mix(C, SKIND, 0.5 * smoothstep(0.03, 0.1, y) * (z > 0.45)); C = mix(C, SKIND, hd * smoothstep(-0.62, -0.95, q[:, 2]) * 0.8); C = mix(C, SKINL, hd * smoothstep(0.22, 0.1, np.linalg.norm((q - (0.56, -0.86, -0.2)) * (1, 0.6, 1.3), axis=1)) * 0.7)
        nose = hd * smoothstep(-1.02, -1.25, q[:, 1]); C = mix(C, "#D08E72", nose * smoothstep(-1.1, -1.7, q[:, 1]) * 0.75); C = mix(C, SKIND, hd * smoothstep(0.09, 0.0, np.abs(q[:, 2] + 0.33 - 0.25 * (np.abs(q[:, 0]) - 0.2))) * (np.abs(q[:, 0]) < 0.34) * (q[:, 1] < -0.7) * (q[:, 1] > -1.12) * 0.7)
        for s in (1, -1):                                                                    # the hollows of the ears
            a, b, n = EARS[s]; d = b - a; u = np.clip((P - a) @ d / (d @ d), 0, 1); m = ear_at(s, u, np.zeros(len(P))); w = np.cross(n, unit(*d)); w = w if w[2] > 0 else -w; W = 0.054 * np.interp(u, [0, 0.1, 0.24, 0.42, 0.62, 0.8, 0.92, 1.0], [0.62, 0.86, 1.0, 0.92, 0.66, 0.36, 0.16, 0.02]); v = (P - m) @ w / W
            e = (x * s > (0.12 if s > 0 else 0.145)) & (z > 0.6) & (np.abs(v) < 1.3); f = smoothstep(-0.002, 0.003, (P - m) @ n - 0.02 * v * v * np.sin(np.pi * np.clip(u + 0.12, 0, 1))); C = mix(C, EARIN, e * f * smoothstep(0.74, 0.62, np.abs(v + 0.05)) * smoothstep(0.07, 0.13, u) * smoothstep(0.94, 0.86, u)); C = mix(C, "#7E5145", e * f * smoothstep(0.16, 0.05, np.abs(v - 0.3 + 0.5 * u)) * smoothstep(0.12, 0.2, u) * smoothstep(0.7, 0.5, u) * 0.8)
        # from flesh to smoke
        Z = np.linalg.norm(P[:, None] - Q[None, ::4], axis=2); H = np.exp(-(Z - Z.min(1)[:, None]) / 0.012); s = H @ np.arange(0, 120, 4) / H.sum(1) / 119; i = np.round(s * 119).astype(int); T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); r = P - Q[i]; side = np.cross(T[i], TOWARD); a = np.arctan2(np.einsum("ij,ij->i", r, side), r @ TOWARD); g = np.linalg.norm(r, axis=1)
        e = np.sin(a * 1.6 + s * 13 + 0.8 * np.sin(s * 21 + a)); m = smoothstep(0.445, 0.385, z + 0.018 * np.sin(x * 38 + 1)); D = mix(np.tile(srgb(air["top"]), (len(P), 1)), air["mid"], smoothstep(0.415, 0.33, z)); D = mix(D, air["dark"], np.maximum(smoothstep(0.35, 0.72, e) * smoothstep(0.43, 0.36, z), smoothstep(0.24, 0.15, z) * 0.6)); D = mix(D, air["light"], smoothstep(-0.55, -0.88, e) * smoothstep(0.42, 0.36, z) * 0.75)
        m = m * (np.hypot(x, y) < 0.3) * (np.abs(x) < 0.19); return C * (1 - m[:, None]) + D * m[:, None]
    return colour


def add_sparks(k, tree, air):
    d = Pic.A * 0.9848 - np.array([0, 0, 0.1736])
    for i, (x, y, r) in enumerate(((410, 716, 0.0066), (450, 738, 0.0052), (536, 752, 0.0062), (494, 788, 0.0056), (430, 808, 0.0058), (500, 838, 0.0062), (566, 836, 0.0052), (612, 862, 0.0056), (584, 702, 0.0056))):
        for f in (1, -1):
            h = tree.ray_cast(Vector(PX.flat(x, y) - d * f * 2), Vector(d * f))
            if h[0] is not None: k.add(f"spark{i}{f}", outward(ell(np.array(h[0]), (r, r, r), sub=1)), air["spark"], "tail", fuse=False, glow=air["spark"])


EYE = [(-1.0, -0.3), (-0.6, 0.12), (0.0, 0.42), (0.6, 0.62), (1.02, 0.6), (0.9, -0.02), (0.55, -0.5), (0.0, -0.7), (-0.58, -0.62)]


def gleam(u, v):
    c = np.tile(srgb(GREEN), (len(u), 1)); c = mix(c, GREENL, smoothstep(0.62, 0.95, np.hypot(u / 1.0, v / 0.8)) * 0.35); c[np.hypot((u - 0.05) / 0.42, (v + 0.02) / 0.6) < 1] = srgb("#23B877"); c[np.hypot((u - 0.05) / 0.17, (v + 0.02) / 0.36) < 1] = srgb("#0D4A34"); c[np.hypot((u - 0.24) / 0.2, (v - 0.16) / 0.22) < 1] = (0.98, 1.0, 0.99)
    return c


def spiriduke(src, out, air=AIR, hearth=wick):
    k = Kit(src, coat="skin")
    S = add_body(k); add_hands(k); F = head_frame(k); bare = add_head(k, F)
    tree = Fur(k, VOXEL, SMOOTH, 1).tree
    add_creases(k, F, bare); add_sparks(k, tree, air); add_cap(k, F); add_vest(k); add_keys(k); add_lamp(k); hearth(k)
    for p in k.parts:                                                                        # what is held rides as the hands do
        if not p["fuse"] and p["bone"] in ("armR", "armL"): p["share"] = share_of(p["bone"][-1])
    k.weigh = ct.hold
    build(k, skin(F, S, air), voxel=VOXEL, smooth=SMOOTH, band=0.005, wband=0.026)
    lu.eyes(k, F, (0.43, -0.93, 0.13), (0.34, -0.94, 0.02), (0.305, 0.2), EYE, gleam, SKIN, INK, rim=INK, rimwide=1.2, line=0.2, lift=0.004)
    k.export(out)


if __name__ == "__main__":
    spiriduke(*args())
