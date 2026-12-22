# Stejaron, the ancient oak giant (Carpathia No. 10098), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/stejaron.py -- <the export's Stejaron.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10098-Stejaron.jpg) and its brief (CP-dex-2b-mountains-more.md, "98.
# Stejaron: the ancient oak giant"): a hunched giant of gnarled oak, broad as it is tall at the crown. Its largest mass is that
# crown, a dome of lobed leaves carried on boughs that leave its shoulders and its cap; under it a scowling wooden face thrust
# forward and low, capped with an acorn's cup, its beard a fringe of root; a chest and arms of wound wood, the forearms thicker
# than the arms above them, great hands hanging at the knee; short legs, a boss of wood at each knee, that flare into roots.
# Riveted iron is bound over it, a breastplate of two halves, straps, a girdle, thigh and arm bands, and acorns are set along its
# limbs like rivets.
#
# The way of building (wound wood, bark, hands, lit eyes) is bradonor.py's; its own here: oak_leaf, plate (iron laid on a skin
# by rays, hammered smooth), acorn, cup.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, srgb, smoothstep, unit, spline, frames, spread, outward, sibling, args

b = sibling("bradonor")
w, m, mix, ramp = b.w, b.m, b.mix, b.ramp

BARK, GROOVE, RIDGE = "#5E5040", "#221A13", "#82705A"
FACE = "#74644F"
LEAF, LEAFLT, LEAFDK, VEIN = "#3F6A2E", "#5C8A3E", "#1F3A1A", "#28481F"
CUP, CUPDK, CUPLT = "#6B5233", "#38291A", "#8A6C44"
NUT, NUTLT = "#86592F", "#AC7A44"
IRON, IRONLT, IRONDK, RIVET = "#6A6B69", "#8C8E8B", "#343534", "#A2A5A2"
GLOW, LIGHT = "#FFC457", "#F08A18"


# ==== leaves, acorns, the cup ========================================================================================================
def oak_leaf(base, d, face, L, W, fold=0.16, curl=0.14, tone=0.0, lobes=3):
    """An oak's leaf: lobed on both sides, folded a little along its rib, its tip bent back. A closed thin piece."""
    d = unit(*d); f = np.array(face, float); f = unit(*(f - d * (f @ d))); s = np.cross(d, f); base = np.array(base, float)
    n = lobes * 6 + 2; t = np.linspace(0, 1, n)
    env = np.interp(t, [0, 0.12, 0.3, 0.6, 0.84, 0.95, 1], [0.08, 0.3, 0.74, 1.0, 0.84, 0.5, 0.12])
    hw = W * 0.5 * env * (1 - 0.52 * np.abs(np.cos(math.pi * (t * (lobes + 0.4) + 0.05))) ** 4.0 * smoothstep(0.08, 0.2, t) * smoothstep(1.0, 0.9, t))
    mid = base + d * (L * t)[:, None] - f * (curl * L * t ** 2.2)[:, None]
    e = lambda g: mid + s * (hw * g)[:, None] + f * (fold * hw)[:, None] + d * (hw * 0.12)[:, None]
    A, B, R, U = e(1), e(-1), mid + f * 0.0015, mid - f * 0.006
    V = np.stack([A, R, B, U], 1).reshape(-1, 3); F = []
    for i in range(n - 1):
        for j in range(4):
            F.append([i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) * 4 + (j + 1) % 4, (i + 1) * 4 + j])
    F += [[3, 2, 1, 0], [(n - 1) * 4 + j for j in range(4)]]
    edge = mix(np.tile(srgb(LEAF), (n, 1)), LEAFLT if tone > 0 else LEAFDK, np.full(n, abs(tone)))
    C = np.stack([edge * 1.06, np.tile(srgb(VEIN), (n, 1)), edge * 0.9, np.tile(srgb(LEAFDK), (n, 1))], 1).reshape(-1, 3)
    return outward((V, F)), C


def acorn(p, n, r, down=(0, 0, -1)):
    """An acorn set in the bark at p, its cup above, its nut hanging along the skin."""
    p, n, dn = np.array(p, float), unit(*n), np.array(down, float); u = -unit(*(dn - n * (n @ dn))); c = p + n * r * 0.55
    def put(V): s = np.cross(u, n); return c + V[:, :1] * s + V[:, 1:2] * n + V[:, 2:] * u
    V, F = ell((0, 0, -r * 0.42), (r * 0.82, r * 0.82, r * 1.15), sub=2); q = np.clip(-V[:, 2] / r, 0, 1.6)
    S, C = [(put(V), F)], [mix(np.tile(srgb(NUT), (len(V), 1)), NUTLT, smoothstep(0.1, 0.9, V[:, 1] / r))]
    V, F = ell((0, 0, r * 0.3), (r * 1.02, r * 1.02, r * 0.62), sub=2); S.append((put(V), F)); C.append(np.tile(srgb(CUPDK), (len(V), 1)))
    V, F = tube([(0, 0, r * 0.8), (0, 0, r * 1.25)], [r * 0.2, r * 0.16], seg=6, per=1); S.append((put(V), F)); C.append(np.tile(srgb(CUPDK), (len(V), 1)))
    return m.join([outward(x) for x in S]), np.vstack(C)


def cup(H, c, r, rows=7, cols=17):
    """An acorn's cup for a cap: a dome of staggered scales, its rim rolled under."""
    nu, nv = cols * 5, 33; a = np.linspace(0, 2 * math.pi, nu, endpoint=False); q = np.linspace(0, 1, nv); U, Q = np.meshgrid(a, q, indexing="ij")
    ph = np.interp(Q, [0, 0.8, 0.92, 1], [0.03, 1.66, 2.0, 2.25]); rad = np.interp(Q, [0, 0.8, 0.92, 1], [1, 1, 0.94, 0.8])
    row = np.clip(Q / 0.86, 0, 1) * rows; i = np.minimum(np.floor(row), rows - 1); fr = row - i; col = (U / (2 * math.pi) * cols + 0.5 * (i % 2)) % 1.0
    h = np.clip(1 - np.abs(col * 2 - 1) ** 2.2 - 0.55 * (1 - fr) ** 2, 0, 1) * smoothstep(0, 0.35, 1.0 - np.abs(fr - 0.62)) * smoothstep(0.98, 0.86, Q)
    h = np.where(Q < 0.86, h, 0.35)
    P = np.stack([np.sin(ph) * np.cos(U), np.sin(ph) * np.sin(U), np.cos(ph)], -1) * (rad * (1 + 0.075 * h))[..., None] * np.array(r) + np.array(c)
    C = ramp(h.ravel(), [(0, CUPDK), (0.35, CUP), (0.8, CUP), (1, CUPLT)])
    V = np.vstack([P.reshape(-1, 3), [np.array(c) + (0, 0, r[2] * 1.02), np.array(c) + (0, 0, -r[2] * 0.4)]]); n = nu * nv
    F = [[x * nv + y, ((x + 1) % nu) * nv + y, ((x + 1) % nu) * nv + y + 1, x * nv + y + 1] for x in range(nu) for y in range(nv - 1)]
    F += [[n, ((x + 1) % nu) * nv, x * nv] for x in range(nu)] + [[n + 1, x * nv + nv - 1, ((x + 1) % nu) * nv + nv - 1] for x in range(nu)]
    return outward(H.put((V, F))), np.vstack([C, srgb(CUP)[None], srgb(CUPDK)[None]])


# ==== iron =========================================================================================================================
def plate(tree, line, a0, a1, face, thick=0.017, lift=0.004, nu=15, nv=11, R=0.5, rivets=(), rr=0.0125, even=5, rough=0.0, edge=0.12):
    """Iron bound on a limb or the trunk: along the line from its first point to its last (v), round it from a0(v) to a1(v)
    degrees (u; nought looks along face). Laid on the skin by rays from outside, hammered smooth, its rim turned down and dark.
    rivets: (u, v) each. Returns pieces: (shape, colours)."""
    v = np.linspace(0, 1, nv); L = spline(line, n=nv) if len(line) > 1 else None; T, X, Y = frames(L, face=face); g = np.linspace(0, 1, nu)
    fa0, fa1 = (f if callable(f) else (lambda q, f=f: np.full_like(np.asarray(q, float), f)) for f in (a0, a1))
    def ray(u, q):
        c, x, y = (np.array([np.interp(q, v, M[:, i]) for i in range(3)]) for M in (L, X, Y)); a = math.radians(float(fa0(q)) + (float(fa1(q)) - float(fa0(q))) * u)
        d = x * math.sin(a) + y * math.cos(a); return c, d / np.linalg.norm(d)
    D, O, W = np.zeros((nu, nv)), np.zeros((nu, nv, 3)), np.zeros((nu, nv, 3))
    for i in range(nu):
        for j in range(nv):
            c, d = ray(g[i], v[j]); h = tree.ray_cast(Vector(c + d * R), Vector(-d)); O[i, j], W[i, j] = c, d; D[i, j] = np.nan if h[0] is None else R - h[3]
    D = np.where(np.isnan(D), np.nanmedian(D), D)
    for _ in range(even):                                       # hammered over: never under the wood it covers
        E = np.pad(D, 1, mode="edge"); S = (E[2:, 1:-1] + E[:-2, 1:-1] + E[1:-1, 2:] + E[1:-1, :-2]) / 4; D = np.maximum(S, D * 0.6 + S * 0.4)
    G, B = np.meshgrid(g, v, indexing="ij"); near = np.minimum(np.minimum(G, 1 - G) * (nu / nv), np.minimum(B, 1 - B)); rim = smoothstep(0, edge, near)
    up = lift + thick * (0.45 + 0.55 * rim); P = O + W * (D + up)[..., None]; I = O + W * (D - 0.014)[..., None]
    C = mix(np.tile(srgb(IRON), (nu * nv, 1)), IRONLT, (smoothstep(0.35, 0.95, B) * rim * 0.75).ravel()); C = mix(C, IRONDK, ((1 - rim) * 0.95).ravel())
    out = [b.shell(P, I, C.reshape(P.shape), np.tile(srgb(IRONDK), (nu, nv, 1)))]; S = []
    for u, q in rivets:
        i, j = u * (nu - 1), q * (nv - 1); i0, j0 = int(min(i, nu - 2)), int(min(j, nv - 2)); fi, fj = i - i0, j - j0
        p = (P[i0, j0] * (1 - fi) + P[i0 + 1, j0] * fi) * (1 - fj) + (P[i0, j0 + 1] * (1 - fi) + P[i0 + 1, j0 + 1] * fi) * fj; S.append(ell(p + W[i0, j0] * rr * 0.2, (rr,) * 3, sub=2))
    if S:
        V, F = m.join(S); out.append(((V, F), np.tile(srgb(RIVET), (len(V), 1))))
    return out


def iron(k, name, bone, tree, *a, share=None, **kw):
    for i, (s, C) in enumerate(plate(tree, *a, **kw)):
        m.tint(k, f"{name}{i}", s, C, bone, share=share, surface="metal")


# ==== the wood =======================================================================================================================
HIP = {1: (0.14, 0.02, 0.55), -1: (-0.14, 0.0, 0.55)}
KNEE = {1: (0.255, -0.03, 0.36), -1: (-0.235, -0.13, 0.36)}
ANKLE = {1: (0.295, 0.06, 0.13), -1: (-0.265, -0.07, 0.13)}
ARM = {1: [(0.33, 0.0, 1.07), (0.44, 0.03, 0.97), (0.545, 0.045, 0.8), (0.62, 0.0, 0.63), (0.655, -0.05, 0.47)],
       -1: [(-0.33, -0.01, 1.07), (-0.43, 0.0, 0.96), (-0.52, 0.0, 0.79), (-0.585, -0.08, 0.62), (-0.605, -0.15, 0.475)]}
SPINE = [(0, 0.0, 0.5), (0, 0.01, 0.64), (0, 0.0, 0.8), (0, -0.01, 0.95), (0, 0.0, 1.08)]


def trunk_parts():
    S = [m.loft([((0, 0.01, 0.46), 0.15, 0.12, 0.13), ((0, 0.01, 0.57), 0.165, 0.125, 0.135), ((0, 0.0, 0.68), 0.185, 0.135, 0.145), ((0, -0.01, 0.83), 0.27, 0.165, 0.17), ((0, -0.01, 0.96), 0.325, 0.17, 0.18), ((0, 0.03, 1.08), 0.29, 0.14, 0.15), ((0, 0.05, 1.17), 0.17, 0.12, 0.12)], (0, 1, 0), sq=2.3, seg=30)]
    for s in (1, -1):                                                       # breast, belly in blocks, the broad back
        S += [ell((0.125 * s, -0.125, 0.92), (0.135, 0.075, 0.1), rot=(0, 8 * s, 0)), ell((0.062 * s, -0.12, 0.735), (0.062, 0.045, 0.052)), ell((0.06 * s, -0.112, 0.64), (0.06, 0.042, 0.048)), ell((0.14 * s, 0.13, 0.95), (0.15, 0.08, 0.13)), ell((0.3 * s, 0.0, 1.06), (0.13, 0.13, 0.12))]
    return S


def add_body(k):
    n = [0]
    def lay(S, tag, bone, colour=BARK):
        for s in S:
            k.add(f"{tag}{n[0]}", s, colour, bone, surface="leaf"); n[0] += 1
    lay(trunk_parts(), "trunk", "body")
    # cords of wood standing on it: over the shoulders, down the flanks, up the back
    rs = np.random.RandomState(98); S = []
    for i, th in enumerate(np.radians((62, 80, 98, 116, 134, 152, 170, 188, 206, 224, 242, 260, 278, 298))):
        P = []
        for z, rx, ry in ((0.52, 0.16, 0.13), (0.64, 0.18, 0.145), (0.78, 0.245, 0.17), (0.92, 0.32, 0.195), (1.04, 0.32, 0.17), (1.14, 0.2, 0.135)):
            a = th + 0.1 * math.sin(z * 9 + i); P.append((math.sin(a) * rx, -math.cos(a) * ry + 0.015, z))
        S.append(tube(P, 0.027 + 0.008 * np.sin(np.linspace(0, 3, 6) + i), seg=9, per=3))
    lay(S, "cord", "body")
    for s, nm in ((1, "R"), (-1, "L")):
        h, q, a = (np.array(g[s]) for g in (HIP, KNEE, ANKLE))
        def tails(i, end, way, s=s):
            o = unit(way[0], way[1], 0); L = (0.2, 0.14, 0.21, 0.16, 0.19, 0.14, 0.2, 0.16, 0.2)[i % 9]
            if o[0] * s < -0.3: L *= 0.66
            if o[1] > 0.3: L *= 0.75
            t = np.array([-o[1], o[0], 0]) * 0.045 * (-1) ** i; e = np.array([end[0], end[1], 0])
            return [e + o * 0.06 + (0, 0, 0.08), e + o * L * 0.62 + t * 0.6 + (0, 0, 0.042), e + o * L + t + (0, 0, 0.016)], [0.048, 0.037, 0.014]
        lay(w.twine([h + (-0.03 * s, 0, 0.06), (h + q) / 2 + (0.012 * s, -0.02, 0.01), q, (q + a) / 2 + (0, 0.02, 0), a], (0.092, 0.1, 0.082, 0.092, 0.1), 9, (0.036, 0.04, 0.036, 0.042, 0.047), turns=0.22 * s, phase=0.4, n=23, tails=tails), f"leg{nm}", f"leg{nm}")


def add_arms(k):
    trees = {}
    for s, nm in ((1, "R"), (-1, "L")):
        L = np.array(ARM[s]); el, wr = L[2], L[4]; d = unit(*(wr - L[3])) * 0.4 + np.array([0.01 * s, 0.03, -1.0]) * 0.75
        S = [m.loft([(L[0], 0.12, 0.12, 0.12), (L[1], 0.118, 0.12, 0.12), (L[2], 0.088, 0.09, 0.09), (L[3], 0.112, 0.11, 0.112), (L[4], 0.082, 0.08, 0.08)], (0, 1, 0), seg=22)]
        S += w.twine(L, (0.105, 0.11, 0.076, 0.104, 0.07), 8, (0.034, 0.034, 0.03, 0.034, 0.028), turns=0.3 * s, n=21)
        S += [ell(L[1] + (0.02 * s, -0.01, 0.035), (0.105, 0.115, 0.1))]
        S += b.hand(wr + d * 0.02, d, (-0.6 * s, 0.35, 0), 0.34, 0.035, seed=9 + s, thumb=-1, curl=0.55)
        S += w.bough(el + (0.05 * s, 0.02, -0.03), (0.75 * s, 0.35, 0.7), 0.2 if s > 0 else 0.17, 0.034, [(0.55, (0.8 * s, 0.1, 0.55), 0.42)], bend=(0, 0, 0.35))
        P, F = b.skin(k, S, f"armskin{nm}", f"arm{nm}", base=BARK, voxel=0.014, size=0.0055)
        trees[s] = BVHTree.FromPolygons(P.tolist(), F)
    return trees


# ==== the crown ======================================================================================================================
DOME, DOMER = np.array([0.0, 0.13, 1.36]), np.array([0.66, 0.4, 0.29])


def add_crown(k):
    S = []
    for i, (p, q, r, r1) in enumerate((((0.33, 0.06, 1.1), (0.52, 0.14, 1.36), 0.06, 0.02), ((-0.33, 0.05, 1.1), (-0.5, 0.12, 1.36), 0.055, 0.02), ((0.17, 0.02, 1.26), (0.36, 0.08, 1.45), 0.035, 0.014), ((-0.17, 0.0, 1.26), (-0.34, 0.06, 1.45), 0.033, 0.014),
                                       ((0.1, -0.02, 1.33), (0.18, 0.02, 1.55), 0.026, 0.012), ((-0.08, -0.03, 1.33), (-0.17, 0.0, 1.55), 0.026, 0.012), ((0.0, 0.12, 1.15), (0.0, 0.22, 1.45), 0.07, 0.03))):
        p, q = np.array(p), np.array(q); c = (p + q) / 2 + np.array([0.05 * np.sign(p[0]), 0, -0.02])
        S.append(tube([p, c, q], [r, r * 0.7, r1], seg=9, per=5)); e = q + (q - c) * 0.35
        S.append(tube([c, c + (q - c) * 0.5 + (0.05 * np.sign(p[0]), -0.05, 0.0), c + (q - p) * 0.35 + (0.12 * np.sign(p[0]), -0.09, 0.03)], [r * 0.55, r * 0.42, r * 0.2], seg=7, per=4))
    P, F = m.join(S); k.add("boughs", (P, F), BARK, "crown", fuse=False, surface="leaf")
    for i, (c, r) in enumerate((((0, 0.15, 1.38), (0.36, 0.2, 0.17)), ((0.32, 0.14, 1.32), (0.2, 0.17, 0.12)), ((-0.32, 0.14, 1.32), (0.2, 0.17, 0.12)))):
        k.add(f"dark{i}", outward(ell(c, r, sub=3)), LEAFDK, "crown", fuse=False, surface="leaf")
    rs = np.random.RandomState(1098); S, C = [], []
    def put(p, d, face, L, tone):
        s, c = oak_leaf(p, d, face, L, L * rs.uniform(0.68, 0.78), tone=tone, curl=rs.uniform(0.05, 0.22)); S.append(s); C.append(c)
    # each leaf looks out of the crown, to the front or the back more than to the sides, and points away from its foot, so
    # that both cameras see it broad; they overlap from the rim in, the ones at the rim standing clear of it
    foot = np.array([0.0, 0.13, 1.12])
    for g, side in ((-1, 0), (1, 1)):
        for ring, (cnt, reach, dep, a0, a1) in enumerate(((13, 1.0, 0.2, -12, 192), (12, 0.8, 0.56, -4, 184), (10, 0.56, 0.84, 4, 176), (6, 0.3, 1.0, 18, 162))):
            for i in range(cnt):
                a = math.radians(a0 + (a1 - a0) * (i + 0.25 * (ring % 2)) / (cnt - 1 + 0.25)) + rs.uniform(-0.05, 0.05); L = rs.uniform(0.27, 0.32) * (1 - 0.05 * ring)
                q = np.array([math.cos(a) * reach, 0, math.sin(a) * reach]); e = np.array([q[0] * 0.8, 0.13 + g * dep * (0.31 if g < 0 else 0.4), 1.2 + q[2] * 0.47])
                if g < 0 and ring > 0 and abs(e[0]) < 0.27 and e[2] < 1.4: continue
                r = e - foot; way = unit(r[0], 0.25 * g * dep, r[2] * 1.1) + rs.normal(size=3) * (0.13, 0.05, 0.13)
                put(e - way * L * 0.9, way, (q[0] * 0.55 + 0.15 * rs.normal(), g * 0.9, 0.3 + 0.12 * rs.normal()), L, rs.uniform(-0.6, 0.75))
    for s in (1, -1):                                              # the ends of the crown hang down past its boughs
        for i, (x, y, z, dx, dz) in enumerate(((0.62, -0.06, 1.22, 0.9, -0.6), (0.52, -0.1, 1.2, 0.35, -0.9), (0.66, 0.1, 1.27, 1, -0.25), (0.6, 0.26, 1.2, 0.8, -0.7), (0.45, 0.33, 1.16, 0.4, -0.9), (0.56, 0.02, 1.16, 0.7, -0.8))):
            put((x * s, y, z), (dx * s, 0.05, dz), (0.5 * s, -0.8 if y < 0.1 else 0.8, 0.3), 0.23, rs.uniform(-0.5, 0.5))
    for i in range(6):                                             # and over its nape
        a = -1 + 0.4 * i; put((0.36 * a, 0.42, 1.24 + 0.04 * (i % 2)), (0.35 * a, 0.25, -1), (0.2 * a, 1, 0.35), 0.25, rs.uniform(-0.5, 0.5))
    m.tint(k, "leaves", m.join(S), np.vstack(C), "crown", surface="leaf")
    # the twigs at its elbows
    for s, nm in ((1, "R"), (-1, "L")):
        el = np.array(ARM[s][2]) + (0.05 * s, 0.02, -0.03); d = unit(0.75 * s, 0.35, 0.7); L = 0.2 if s > 0 else 0.17; e = el + d * L + np.array((0, 0, 0.35)) * L; g = el + d * L * 0.7 + np.array((0.8 * s, 0.1, 0.55)) * L * 0.42; S, C = [], []
        for p, q in ((e, (-0.3 * s, -0.3, 1)), (e, (0.8 * s, -0.4, 0.7)), (e, (0.3 * s, 0.6, 0.8)), (g, (1 * s, -0.1, -0.1)), (g, (0.7 * s, 0.3, 0.8))):
            sh, c = oak_leaf(p, q, (0.4, -0.75, 0.4), 0.145, 0.105, tone=rs.uniform(0, 0.7), lobes=2); S.append(sh); C.append(c)
        m.tint(k, f"twig{nm}", m.join(S), np.vstack(C), f"arm{nm}", surface="leaf")


# ==== the head =======================================================================================================================
HO, YAW = (0.015, -0.225, 1.07), -9.0


def add_head(k):
    H = m.Head(HO, 6, YAW, 1.0); n = [0]
    def lay(tag, S, colour=FACE):
        for s in S:
            k.add(f"{tag}{n[0]}", H.put(s), colour, "head", surface="leaf"); n[0] += 1
    lay("skull", [ell((0, 0.02, 0.03), (0.165, 0.15, 0.165)), ell((0, -0.03, -0.09), (0.13, 0.115, 0.1))])
    lay("neck", [tube([(0, 0.2, -0.02), (0, 0.1, 0.0), (0, 0.02, 0.0)], [0.15, 0.14, 0.12])], BARK)
    for s in (1, -1):
        lay("brow", [tube([(0.158 * s, -0.075, 0.098), (0.1 * s, -0.142, 0.094), (0.026 * s, -0.17, 0.045)], [0.026, 0.038, 0.034], seg=10, per=4), tube([(0.15 * s, -0.09, 0.128), (0.07 * s, -0.142, 0.122), (0.02 * s, -0.15, 0.09)], [0.014, 0.017, 0.013], seg=8, per=4)])
        lay("cheek", [ell((0.1 * s, -0.115, -0.03), (0.05, 0.045, 0.04)), tube([(0.04 * s, -0.165, -0.045), (0.088 * s, -0.142, -0.085), (0.092 * s, -0.115, -0.14)], [0.016, 0.018, 0.013], seg=8, per=4), tube([(0.14 * s, -0.07, 0.0), (0.135 * s, -0.07, -0.06), (0.115 * s, -0.07, -0.13)], [0.02, 0.02, 0.015], seg=8, per=4)])
        lay("nostril", [ell((0.036 * s, -0.183, -0.04), (0.026, 0.028, 0.024))])
    lay("nose", [tube([(0, -0.145, 0.06), (0, -0.183, 0.015), (0, -0.212, -0.035)], [0.024, 0.03, 0.036], seg=12, per=5)])
    lay("lip", [tube([(0.088, -0.118, -0.128), (0.046, -0.155, -0.1), (0, -0.166, -0.092), (-0.046, -0.155, -0.1), (-0.088, -0.118, -0.128)], [0.015, 0.02, 0.02, 0.02, 0.015], seg=8, per=4), tube([(0.07, -0.118, -0.152), (0, -0.156, -0.135), (-0.07, -0.118, -0.152)], [0.014, 0.021, 0.014], seg=8, per=4)])
    # the beard: roots from the jaw, the middle ones longest; bark hanging at the temples
    rs = np.random.RandomState(9); i = 0
    for row, (cnt, y, L0, r) in enumerate(((10, -0.07, 0.22, 0.037), (7, -0.115, 0.27, 0.036))):
        for j in range(cnt):
            u = (j - (cnt - 1) / 2) / ((cnt - 1) / 2); L = L0 * (1 - 0.45 * abs(u) ** 1.5) * rs.uniform(0.88, 1.1); a = np.array([u * (0.15 - 0.025 * row), y + 0.06 * u * u, -0.135 + 0.035 * abs(u)])
            P = [H.at(*(a + (0, 0.02, 0.03))), H.at(*(a + (u * 0.012, -0.022, -L * 0.3))), H.at(*(a + (-u * 0.01, -0.012, -L * 0.68))), H.at(*(a + (-u * 0.03 + 0.012 * (-1) ** j, 0.012, -L)))]
            q = np.linspace(0, 1, 15); R = r * np.interp(q, [0, 0.25, 0.7, 1], [0.8, 1.05, 0.72, 0.06])
            sh, f, e = m.tress(P, R, H.way(u, -1, 0), 0.75, seg=9, per=4); C = mix(mix(ramp(f, [(0, FACE), (0.4, BARK), (1, "#4C3F31")]), RIDGE, smoothstep(0.35, 0.0, np.abs(e)) * 0.5), GROOVE, smoothstep(0.6, 1.0, np.abs(e)) * 0.85)
            m.tint(k, f"beard{i}", sh, C, "head", surface="leaf"); i += 1
    for s in (1, -1):
        for j, (y, L) in enumerate(((-0.03, 0.27), (0.02, 0.33), (0.07, 0.27))):
            a = np.array([0.158 * s, y, 0.1]); P = [H.at(*a), H.at(*(a + (0.022 * s, 0, -L * 0.35))), H.at(*(a + (0.012 * s, 0, -L * 0.7))), H.at(*(a + (0.03 * s, 0.006, -L)))]; q = np.linspace(0, 1, 13)
            sh, f, e = m.tress(P, 0.034 * np.interp(q, [0, 0.4, 1], [0.8, 1, 0.08]), H.way(s, -0.2, 0), 0.6, seg=8, per=4); m.tint(k, f"temple{s}{j}", sh, mix(np.tile(srgb(BARK), (len(f), 1)), GROOVE, smoothstep(0.55, 1, np.abs(e)) * 0.8), "head", surface="leaf")
    return H


def add_iron(k, tree, arms, legs):
    """Two breast halves, a strap over each shoulder, a girdle, plates on the thighs, bands on the forearms."""
    f = (0, -1, 0)
    Z = lambda lo, hi: [(0, -0.0, lo), (0, 0.0, (lo + hi) / 2), (0, 0.0, hi)]
    for s, g in ((1, 1), (-1, -1)):
        a0, a1 = (lambda v: 2 + 0 * v, lambda v: 74 + 14 * v) if s > 0 else (lambda v: -74 - 14 * v, lambda v: -2 + 0 * v)
        U = (lambda u: u) if s > 0 else (lambda u: 1 - u)
        iron(k, f"breast{s}", "body", tree, Z(0.79, 0.955), a0, a1, f, nu=19, nv=13, rivets=[(U(u), 0.12) for u in (0.08, 0.3, 0.52, 0.74, 0.92)] + [(U(0.92), 0.85), (U(0.07), 0.85), (U(0.5), 0.87)])
        lo, hi = (lambda v: 40 + 6 * v, lambda v: 66 + 4 * v) if s > 0 else (lambda v: -66 - 4 * v, lambda v: -40 - 6 * v)
        iron(k, f"strap{s}", "body", tree, [(0.05 * s, 0.02, 0.93), (0.05 * s, 0.03, 1.02), (0.05 * s, 0.05, 1.1)], lo, hi, f, nu=9, nv=11, rivets=[(0.5, 0.15), (0.5, 0.5), (0.5, 0.85)])
        nm = "R" if s > 0 else "L"; h, q, a = (np.array(x[s]) for x in (HIP, KNEE, ANKLE))
        iron(k, f"thigh{s}", f"leg{nm}", legs, [h * 0.6 + q * 0.4, h * 0.36 + q * 0.64, h * 0.12 + q * 0.88][::-1], lambda v: -34 - 14 * v, lambda v: 34 + 14 * v, (0.3 * s, -1, 0), R=0.26, lift=0.002, nu=11, nv=9, rivets=[(0.14, 0.15), (0.86, 0.15), (0.14, 0.85), (0.86, 0.85)])
        L = np.array(ARM[s])
        for i, (t0, t1, x0, x1) in enumerate(((0.56, 0.95, -84, 12),)):
            Q = spline(L, n=41); i0, i1 = int(t0 * 40), int(t1 * 40)
            iron(k, f"band{s}{i}", f"arm{nm}", arms[s], [Q[i1], Q[(i0 + i1) // 2], Q[i0]], x0 if s > 0 else -x1, x1 if s > 0 else -x0, (-0.2 * s, -1, 0.1), R=0.26, nu=13, nv=11, rivets=[(u, v) for u in (0.12, 0.88) for v in (0.12, 0.5, 0.88)])
    iron(k, "girdle", "body", tree, Z(0.545, 0.625), -108, 108, f, nu=33, nv=9, rivets=[(u, 0.5) for u in np.linspace(0.05, 0.95, 9)])
    iron(k, "girdleback", "body", tree, Z(0.545, 0.625), 112, 248, f, nu=21, nv=9, rivets=[(u, 0.5) for u in np.linspace(0.08, 0.92, 5)])
    iron(k, "fauld", "body", tree, [(0, 0.0, 0.47), (0, 0, 0.52), (0, 0, 0.575)], lambda v: -26 - 14 * v, lambda v: 26 + 14 * v, f, nu=13, nv=9, lift=0.012, rivets=[(0.15, 0.7), (0.85, 0.7), (0.3, 0.2), (0.7, 0.2)])


def add_acorns(k, tree, arms, legs):
    def set_(t, c, d, bone, name, r=0.026):
        d = unit(*d); h = t.ray_cast(Vector(np.array(c, float) + d * 0.35), Vector(-d))
        if h[0] is None: return
        s, C = acorn(np.array(h[0]), d, r); m.tint(k, name, s, C, bone, surface="shell")
    n = 0
    for s, nm in ((1, "R"), (-1, "L")):
        Q = spline(np.array(ARM[s]), n=41)
        for i, (t, a) in enumerate(((0.12, 25), (0.17, 62), (0.27, 10), (0.42, 48), (0.5, 110), (0.62, 75), (0.86, 62), (0.72, 135), (0.3, 160))):
            a = math.radians(a); set_(arms[s], Q[int(t * 40)], (math.sin(a) * s, -math.cos(a), 0.05), f"arm{nm}", f"acorn{n}", 0.027); n += 1
        h, q, a_ = (np.array(x[s]) for x in (HIP, KNEE, ANKLE))
        for i, (t, a) in enumerate(((0.35, 20), (0.45, 75), (0.3, -40), (0.2, 150), (0.5, 170))):
            a = math.radians(a); set_(legs, q * (1 - t) + a_ * t, (math.sin(a) * s, -math.cos(a), 0), f"leg{nm}", f"acorn{n}", 0.025); n += 1
        c = q + (0.01 * s, -0.01, 0.0)                                      # the boss at each knee: a split of wood
        o = unit(0.3 * s, -1, 0); x = unit(-o[1], o[0], 0); z = np.array([0, 0, 1.0]); c = c + o * 0.095
        V, F = hull([c + x * u * 0.075 + z * v * 0.062 + o * d for u, v, d in ((-1, -0.7, -0.03), (1, -0.7, -0.03), (1.1, 0.6, -0.03), (-1.05, 0.7, -0.03), (-0.6, -1, 0.012), (0.65, -0.95, 0.012), (0.75, 0.75, 0.03), (-0.7, 0.9, 0.03), (0, -0.2, 0.045), (0.1, 1.05, 0.02))], merge=6)
        m.tint(k, f"boss{nm}", (V, F), mix(np.tile(srgb(RIDGE), (len(V), 1)), BARK, smoothstep(0.3, -0.6, (V[:, 2] - c[2]) / 0.062)), f"leg{nm}", surface="leaf")


NOD = {"head": 0.35, "body": 0.4, "root": 0.25}


def lean():
    """The head nods about half as far as its bone does, so that the cap never comes down over the face: whatever hangs on that
    bone (face, cap, beard, the eyes in every state) hangs on the same three in the same shares. The eye on the far side of
    the nose stands a little out of its socket, or the nose hides it from before as soon as the head goes down."""
    way = np.array([[math.cos(math.radians(YAW)), -math.sin(math.radians(YAW)), 0], [math.sin(math.radians(YAW)), math.cos(math.radians(YAW)), 0], [0, 0, 1]]) @ (-0.01, -0.01, -0.01)
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        G = o.vertex_groups; h = G["head"].index; on = [v.index for v in o.data.vertices if any(g.group == h and g.weight > 0 for g in v.groups)]
        if on:
            for bone, share in NOD.items(): G[bone].add(on, share, "REPLACE")
        if o.name.startswith("eyes."):
            for v in o.data.vertices:
                if v.co.x < 0: v.co += Vector(way)


def stejaron(src, out):
    k = Kit(src, coat="leaf")
    add_body(k)
    P, F = k._fuse(0.0125, 2); tree = BVHTree.FromPolygons(P.tolist(), F)
    arms = add_arms(k)
    add_iron(k, tree, arms, tree); add_acorns(k, tree, arms, tree); add_crown(k)
    def wood(P, C):
        return b.bark(P, k.surfaces[k.name][1], C, size=0.006, ridge=RIDGE, groove=GROOVE)
    m.build(k, wood, voxel=0.014, smooth=2, band=0.008, wband=0.03)
    H = add_head(k)
    s, C = cup(H, (0, -0.005, 0.135), (0.232, 0.222, 0.165)); m.tint(k, "cup", s, C, "head", surface="shell")
    k.add("stalk", outward(H.put(tube([(0, 0.0, 0.29), (0.01, 0.0, 0.33), (0.035, -0.012, 0.365)], [0.024, 0.021, 0.024], seg=9))), CUP, "head", fuse=False, surface="leaf")
    def face(P, C):
        S = b.bark(P, k.surfaces["face"][1], C, size=0.0042, ridge="#94826A", groove=GROOVE)
        L = (P - H.o) @ H.M; ax = np.abs(L[:, 0]); front = L[:, 1] < -0.05
        S = mix(S, GROOVE, smoothstep(1.2, 0.8, np.sqrt(((ax - 0.074) / 0.052) ** 2 + ((L[:, 2] - 0.03) / 0.032) ** 2)) * front * 0.8)
        return mix(S, "#17100B", ((np.abs(L[:, 2] - (-0.115 - 2.6 * L[:, 0] ** 2)) < 0.0075) & (ax < 0.092) & front) * 0.95)
    m.build(k, face, voxel=0.0104, smooth=2, band=0.005, wband=0.03, name="face")
    b.lights(k, [(s, H.at(0.074 * s, -0.12, 0.028), H.way(0.34 * s, -1, 0.0)) for s in (1, -1)], (0.052, 0.031), [(-0.95, -0.45), (-0.4, -0.85), (0.4, -0.8), (0.95, -0.1), (0.85, 0.5), (0.3, 0.45), (-0.4, 0.05), (-0.9, -0.15)], GLOW, LIGHT, "#6A5946", "#150E09", surface="face", deep=0.02, core="#FFF0B8")
    lean(); k.export(out)


if __name__ == "__main__":
    stejaron(*args())
