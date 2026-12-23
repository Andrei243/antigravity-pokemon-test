# Aurifer, the mine guardian (Carpathia No. 10109), sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py), grown from aurel.py (its gold) and sarel.py (its hewn stone):
#   blender --background --factory-startup --python sculpts/aurifer.py -- <the export's Aurifer.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10109-Aurifer.jpg) and its brief (CP-dex-2b-mountains-more.md, "109.
# Aurifer: the mine guardian"): what the nugget grows into. A golem of milk quartz as it breaks out of a vein, great hewn blocks
# with bright gold run in all the joints between them. A hump of boulders over a low square head, a slab of a brow over two small
# amber eyes, a jaw like an anvil; plates of grey iron ore on the shoulders, the wrists, the belt and the knees; spires of gold
# crystal out of the shoulders, the forearms and the back; arms thick as pit props down to its shins, with fists of gold.
#
# A block is a piece of its own, flat faces with a worn pale rim (rimmed); the gold between them is one skin underneath.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, smoothstep, unit, outward, eye_look, polygon, sibling, args

a_ = sibling("aurel")
s_, m, mix, noise, cut, ball, Hewn, gold, lit = a_.s_, a_.m, a_.mix, a_.noise, a_.s_.cut, a_.ball, a_.Hewn, a_.gold, a_.lit
crystal = sibling("stalaghet").crystal

QUARTZ, MILK, HONEY, SHADE, RIM = "#E0D3B0", "#EFE6C9", "#E8CC8A", "#B9A680", "#F9F3DF"
ORE, ORELT, OREDK, ORERIM = "#5D5953", "#77736B", "#43403B", "#928D83"
VEIN, FLECK, VEINDK = "#D29A28", "#FBE07A", "#8F611C"
INK = "#2A1C10"
SIZE = 0.94                                                                                         # drawn a little under and over one unit, made its own size at the end


# ==== blocks =========================================================================================================================
def rimmed(planes, look, rim, w=0.0085, small=0.0, worn=1.0):
    """A block as its planes cut it, each face a plate in its own tone inside a rim of width w: (V, F) and a colour a point.
    look(middles, ways out, a number each) gives the faces' tones, a row to a face; faces smaller than small are left as rim; worn: how
    pale the rims are."""
    H = Hewn(planes, 9.0); V, F, C, at = [], [], [], 0; mid = np.array([q.mean(0) for q, _ in H.polys]); T = look(mid, np.array([n for _, n in H.polys]), np.arange(len(mid)))
    for (q, n), t in zip(H.polys, T):
        c = q.mean(0); p = q
        for a, b in zip(q, np.roll(q, -1, 0)):                                                       # the face drawn in by w
            i = np.cross(n, b - a); i = i / max(np.linalg.norm(i), 1e-9); d = (p - a) @ i - w; r = []
            for j in range(len(p)):
                x, y = d[j], d[(j + 1) % len(p)]; u, v = p[j], p[(j + 1) % len(p)]
                if x >= 0: r.append(u)
                if x * y < 0: r.append(u + (v - u) * x / (x - y))
            p = np.array(r)
            if len(p) < 3: break
        N = len(q); V.append(q); C.append(t + (np.tile(rim, (N, 1)) - t) * 0.75 * worn)
        if len(p) < 3 or np.linalg.norm(np.cross(p, np.roll(p, -1, 0)).sum(0)) / 2 < small: F.append(list(range(at, at + N))); at += N; continue
        o = p.mean(0); ex = unit(*(q[1] - q[0])); ey = np.cross(n, ex); ang = lambda P: np.arctan2((P - o) @ ey, (P - o) @ ex); A, B = ang(q), ang(p); M = len(p)
        V += [p, p]; C += [t + (np.tile(rim, (M, 1)) - t) * 0.35 * worn, np.tile(t, (M, 1))]; F.append(list(range(at + N + M, at + N + 2 * M)))
        i0, j0 = int(A.argmin()), int(B.argmin()); i = j = 0; un = lambda X, k0, k, L: X[(k0 + k) % L] + 2 * math.pi * ((k0 + k) // L - (1 if k0 + k >= L else 0) + (1 if (k0 + k) % L < k0 or k >= L else 0))
        a_s, b_s = np.r_[np.sort(A), np.sort(A)[0] + 2 * math.pi], np.r_[np.sort(B), np.sort(B)[0] + 2 * math.pi]
        while i < N or j < M:
            u, v = at + (i0 + i) % N, at + N + (j0 + j) % M
            if j >= M or (i < N and a_s[i + 1] <= b_s[j + 1]): F.append([u, at + (i0 + i + 1) % N, v]); i += 1
            else: F.append([u, at + N + (j0 + j + 1) % M, v]); j += 1
        at += N + 2 * M
    return (np.vstack(V), F), np.vstack(C)


def quartz(seed):
    def look(P, N, K):
        rs = np.random.RandomState(seed); r = rs.uniform(-1, 1, len(K)); C = np.tile(srgb(QUARTZ), (len(K), 1)); q = lit(N) + 0.3 * r
        C = mix(C, MILK, smoothstep(0.2, 0.5, q)); C = mix(C, SHADE, smoothstep(0.12, -0.35, q) * 0.85); return mix(C, HONEY, (rs.uniform(0, 1, len(K)) < 0.16) * 0.7)
    return look


def ore(seed):
    def look(P, N, K):
        r = np.random.RandomState(seed).uniform(-1, 1, len(K)); C = np.tile(srgb(ORE), (len(K), 1)); q = lit(N) + 0.2 * r; return mix(mix(C, ORELT, smoothstep(0.2, 0.7, q)), OREDK, smoothstep(0.0, -0.5, q))
    return look


def bullion(seed):
    def look(P, N, K):
        r = np.random.RandomState(seed).uniform(-1, 1, len(K)); return gold(P, a_.unitrows(N + np.array((0, 0, 0.12)) * r[:, None]), seed=seed * 0.1, high=0.95, low=0.12)
    return look


NOD = lambda P: {"head": np.full(len(P), 0.3), "body": np.full(len(P), 0.7)}                          # most of its nods the trunk's, or the brow hides the eyes


class Lot:
    """The blocks gathered by the bone they hang on, laid as one piece to each bone and stuff."""
    def __init__(self): self.d = {}

    def put(self, bone, planes, stuff="quartz", seed=1, w=None):
        f, rim, g = {"quartz": (quartz, RIM, 0.0075), "ore": (ore, ORERIM, 0.0075), "gold": (bullion, "#F3D873", 0.0065)}[stuff]; S, C = rimmed(planes, f(seed), srgb(rim), w or g, small=0.00012, worn={"quartz": 0.3, "ore": 0.7, "gold": 0.45}[stuff]); self.d.setdefault((bone, stuff), []).append((S, C))

    def spire(self, bone, b, t, r, seed, tip=0.55, pale=0.6):
        """A crystal of gold, paler toward its point."""
        (V, F), u = crystal(b, t, r, 4000 + seed, sides=6, tip=tip, waist=1.0, nz=7, lean=0.3); fn = np.zeros((len(V), 3))
        for f in F:
            n = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); fn[f] += n
        N = a_.unitrows(fn); C = gold(V, N, seed=seed * 0.1, high=0.55, low=0.08); C = mix(C, "#F5EBC4", smoothstep(0.45, 1.0, u) * pale * smoothstep(-0.4, 0.2, lit(N))); self.d.setdefault((bone, "gold"), []).append(((V, F), C))

    def lay(self, k):
        for (bone, stuff), L in self.d.items(): m.tint(k, f"{stuff}{bone}", m.join([s for s, _ in L]), np.vstack([c for _, c in L]), bone, surface="shell" if stuff != "gold" else "metal", **({"share": NOD} if bone == "head" else {}))


# ==== the golem ======================================================================================================================
def add_core(k):
    """The gold itself, seen only in the joints."""
    G = lambda n, s, b: k.add(n, s, VEIN, b, surface="metal")
    G("chest", ell((0, 0.03, 0.61), (0.225, 0.188, 0.195), sub=4), "body"); G("hump", ell((0, 0.055, 0.78), (0.2, 0.186, 0.118), sub=4), "body"); G("belly", ell((0, 0.01, 0.42), (0.18, 0.143, 0.15), sub=4), "body"); G("hips", ell((0, 0.01, 0.31), (0.16, 0.11, 0.06), sub=3), "body")
    for s, S in ((1, "R"), (-1, "L")):
        o = -0.025 if s < 0 else 0.0; G(f"arm{S}", tube([(0.25 * s, 0, 0.64), (0.345 * s, -0.01 + o, 0.55), (0.375 * s, -0.03 + o, 0.4), (0.38 * s, -0.055 + o, 0.2)], [0.09, 0.09, 0.09, 0.065], seg=14, per=4), f"arm{S}")
        G(f"leg{S}", tube([(0.12 * s, 0.0, 0.33), (0.16 * s, -0.03 + o, 0.24), (0.17 * s, -0.01 + o, 0.12), (0.17 * s, -0.02 + o, 0.06)], [0.085, 0.082, 0.07, 0.056], seg=14, per=4), f"leg{S}")


def glitter(P, C):
    C = mix(C, VEINDK, smoothstep(0.25, 0.7, noise(P, 1.1, 1.0)) * 0.55); return mix(C, FLECK, smoothstep(0.3, 0.42, noise(P, 2.6, 4.0)) * 0.95)


def add_trunk(L):
    q = lambda c, r, n, sd, turn=(0, 0, 0), **kw: L.put("body", ball(c, r, n, sd, turn, depth=(0.88, 1.0), **kw), seed=sd)
    q((-0.108, 0.0, 0.845), (0.142, 0.165, 0.115), 15, 1, (0, 10, 4)); q((0.128, 0.0, 0.835), (0.118, 0.15, 0.118), 15, 2, (0, -14, -4)); q((-0.01, -0.13, 0.765), (0.115, 0.08, 0.085), 13, 4, (30, 0, 5)); q((0.01, 0.18, 0.848), (0.13, 0.085, 0.088), 14, 11, (-30, 0, 0))
    q((0.128, 0.195, 0.715), (0.102, 0.075, 0.09), 14, 3, (-20, 0, -18)); q((-0.105, 0.2, 0.71), (0.115, 0.07, 0.095), 14, 5, (-20, 0, 16)); q((0.015, 0.215, 0.6), (0.1, 0.055, 0.075), 13, 6)
    q((0.155, 0.17, 0.59), (0.066, 0.06, 0.085), 13, 7, (0, 0, -30)); q((-0.15, 0.175, 0.59), (0.066, 0.06, 0.085), 13, 8, (0, 0, 30)); q((0.085, 0.165, 0.46), (0.085, 0.045, 0.062), 13, 9, (0, 0, -12)); q((-0.092, 0.165, 0.46), (0.082, 0.045, 0.062), 13, 10, (0, 0, 12))
    for s in (1, -1):
        L.put("body", cut((0.114 * s, -0.152, 0.565), (0.1, 0.06, 0.08), 20 + s, (-10, 8 * s, 24 * s), edge=0.36, corner=0.75, lean=6), seed=20 + s)                                # the breast
        q((0.222 * s, 0.0, 0.525), (0.042, 0.1, 0.085), 13, 23 + s, (0, 8 * s, 0)); q((0.186 * s, 0.075, 0.415), (0.045, 0.085, 0.062), 13, 220 + s, (0, 8 * s, 0)); q((0.198 * s, -0.085, 0.7), (0.055, 0.075, 0.075), 13, 223 + s); q((0.16 * s, -0.09, 0.425), (0.04, 0.05, 0.05), 12, 26 + s)
        for i, (z, y, x, h) in enumerate(((0.448, -0.146, 0.06, (0.046, 0.022, 0.027)), (0.383, -0.138, 0.054, (0.043, 0.022, 0.027)))): L.put("body", cut((x * s, y, z), h, 30 + 2 * i + s, (4, 6 * s, 12 * s), edge=0.34, corner=0.7, lean=5), seed=30 + 2 * i + s)
        L.put("body", cut((0.125 * s, -0.07, 0.327), (0.07, 0.072, 0.03), 40 + s, (0, -16 * s, 28 * s), edge=0.3, corner=0.6), "ore", 40 + s); L.put("body", cut((0.09 * s, 0.1, 0.325), (0.09, 0.045, 0.035), 43 + s, (0, -4 * s, -16 * s), edge=0.3, corner=0.6), "ore", 43 + s)
    L.put("body", cut((0.0, -0.115, 0.293), (0.07, 0.04, 0.046), 46, (8, 0, 0), edge=0.36, corner=1.1, lean=4), "ore", 46)
    L.spire("body", (-0.135, 0.07, 0.86), (-0.2, 0.1, 0.975), 0.036, 1); L.spire("body", (0.13, -0.03, 0.855), (0.17, -0.05, 0.965), 0.036, 2); L.spire("body", (0.06, 0.2, 0.84), (0.09, 0.265, 0.945), 0.04, 3); L.spire("body", (-0.08, 0.215, 0.75), (-0.11, 0.3, 0.83), 0.03, 4); L.spire("body", (0.12, 0.215, 0.68), (0.15, 0.29, 0.74), 0.026, 5)


def add_arms(L):
    for s, S in ((1, "R"), (-1, "L")):
        b = f"arm{S}"; o = -0.03 if s < 0 else 0.0
        L.put(b, ball((0.305 * s, -0.005, 0.69), (0.142, 0.155, 0.118), 19, 50 + s, (0, 14 * s, 0), depth=(0.86, 1.0)), "ore", 50 + s); L.put(b, ball((0.35 * s, -0.005, 0.625), (0.1, 0.13, 0.05), 14, 53 + s, (0, 26 * s, 0)), "ore", 53 + s)
        L.spire(b, (0.3 * s, 0.03, 0.74), (0.42 * s, 0.045, 0.985), 0.076, 10 + s, tip=0.6); L.spire(b, (0.235 * s, -0.045, 0.75), (0.25 * s, -0.06, 0.92), 0.043, 13 + s); L.spire(b, (0.39 * s, -0.01, 0.7), (0.475 * s, -0.02, 0.8), 0.038, 16 + s); L.spire(b, (0.31 * s, -0.12, 0.7), (0.335 * s, -0.185, 0.73), 0.032, 19 + s, tip=0.7, pale=0.2)
        L.spire(b, (0.31 * s, 0.11, 0.7), (0.35 * s, 0.18, 0.79), 0.036, 90 + s)
        q = lambda c, r, n, sd, turn=(0, 0, 0): L.put(b, ball((c[0] * s, c[1] + o, c[2]), r, n, sd + s, turn, depth=(0.87, 1.0)), seed=sd + s)
        q((0.392, -0.045, 0.545), (0.066, 0.075, 0.066), 14, 56, (0, 20 * s, 0)); q((0.3, -0.075, 0.545), (0.047, 0.045, 0.06), 13, 59); q((0.35, 0.065, 0.54), (0.082, 0.045, 0.068), 13, 62)
        L.put(b, cut((0.335 * s, -0.09 + o, 0.4), (0.061, 0.054, 0.08), 65 + s, (0, 6 * s, 18 * s), edge=0.36, corner=0.7, lean=6), seed=65 + s); L.put(b, cut((0.445 * s, -0.05 + o, 0.405), (0.049, 0.082, 0.085), 68 + s, (0, -8 * s, -20 * s), edge=0.36, corner=0.7, lean=6), seed=68 + s); L.put(b, cut((0.385 * s, 0.052 + o, 0.405), (0.075, 0.042, 0.078), 71 + s, (0, 0, 0), edge=0.36, corner=0.7, lean=6), seed=71 + s)
        L.spire(b, (0.455 * s, 0.0 + o, 0.33), (0.51 * s, 0.01 + o, 0.545), 0.045, 22 + s, tip=0.6); L.spire(b, (0.47 * s, -0.055 + o, 0.33), (0.52 * s, -0.075 + o, 0.45), 0.028, 25 + s)
        C = np.array((0.388 * s, -0.045 + o, 0.292))
        for i, a in enumerate(np.radians((-8, 58, 122, 180, 238, 302))):                              # the cuff of ore
            u = np.array((math.sin(a), -math.cos(a), 0)); M = np.stack([np.cross(u, (0, 0, 1.0)), u, (0, 0, 1.0)]); M[0] = np.cross(M[1], M[2]); L.put(b, cut(C + u * 0.082, (0.056, 0.03, 0.038 + 0.007 * (i % 2)), 74 + i + 7 * s, M, edge=0.34, corner=0.7, lean=5), "ore", 74 + i)
        H = np.array((0.385 * s, -0.065 + o, 0.18)); L.put(b, cut(H + (0, 0.012, 0.026), (0.108, 0.088, 0.062), 85 + s, (0, 0, 4 * s), edge=0.34, corner=0.7), seed=85 + s)
        g = lambda c, h, sd, turn=(0, 0, 0): L.put(b, cut(H + (c[0] * s, c[1], c[2]), h, sd, (turn[0], turn[1] * s, turn[2] * s), edge=0.34, corner=0.6, lean=6), "gold", sd)
        for i, (x, y, z) in enumerate(((-0.1, -0.06, -0.022), (-0.034, -0.088, -0.03), (0.034, -0.086, -0.028), (0.1, -0.056, -0.018))):                                         # four fingers curled under, the thumb over the first of them
            L.put(b, cut(H + (x * s, y + 0.004, z + 0.012), (0.029, 0.05, 0.036), 110 + i + 9 * s, (-12, 0, (15 - 10 * i) * s), edge=0.36, corner=0.6, lean=4), "gold", 110 + i + 9 * s)
            L.put(b, cut(H + (x * 0.96 * s, y + 0.03, z - 0.05), (0.0275, 0.056, 0.036), 100 + i + 9 * s, (18, 0, (12 - 8 * i) * s), edge=0.36, corner=0.5, lean=3, true=("-y", "+z", "+x", "-x")), "gold", 100 + i + 9 * s)
        g((-0.112, -0.075, 0.045), (0.043, 0.07, 0.045), 108 + 9 * s, (30, 14, -14))


def add_legs(L):
    for s, S in ((1, "R"), (-1, "L")):
        b = f"leg{S}"; o = -0.035 if s < 0 else 0.0; q = lambda c, r, n, sd, turn=(0, 0, 0): L.put(b, ball((c[0] * s, c[1] + o, c[2]), r, n, sd + s, turn, depth=(0.87, 1.0)), seed=sd + s)
        q((0.165, -0.065, 0.268), (0.078, 0.06, 0.068), 14, 120, (0, 0, 10 * s)); q((0.15, 0.072, 0.25), (0.085, 0.05, 0.078), 13, 123); q((0.238, 0.0, 0.25), (0.034, 0.062, 0.062), 12, 126)
        L.put(b, cut((0.175 * s, -0.118 + o, 0.185), (0.045, 0.026, 0.044), 129 + s, (8, 0, 8 * s), edge=0.4, corner=0.9), "ore", 129 + s)
        L.put(b, cut((0.145 * s, -0.075 + o, 0.112), (0.052, 0.04, 0.05), 132 + s, (0, 0, 14 * s), edge=0.36, corner=0.7), seed=132 + s); L.put(b, cut((0.232 * s, -0.02 + o, 0.125), (0.034, 0.066, 0.055), 135 + s, (0, 0, 0), edge=0.36, corner=0.7), seed=135 + s); q((0.17, 0.065, 0.12), (0.075, 0.04, 0.062), 13, 138)
        L.put(b, cut((0.178 * s, 0.004 + o, 0.034), (0.086, 0.085, 0.034), 141 + s, (0, 0, 6 * s), edge=0.32, corner=0.6, true=("-z",)), seed=141 + s)
        for i, x in enumerate((-0.058, 0.0, 0.058)): L.put(b, cut(((0.18 + x) * s, -0.098 + 0.012 * abs(i - 1) + o, 0.034), (0.03, 0.042, 0.034), 144 + i + 4 * s, (0, 0, 8 * (i - 1) * s), edge=0.32, corner=0.55, true=("-z",)), seed=144 + i + 4 * s)


# ==== the head =======================================================================================================================
H = m.Head((0.0, -0.225, 0.65), 6, -6, 1.13)
EYE = (0.054, -0.104, 0.009)


def turned(planes): return [(H.M @ np.array(n), H.at(*p)) for n, p in planes]


def add_head(L, k):
    q = lambda c, h, sd, turn=(0, 0, 0), **kw: L.put("head", turned(cut(c, h, sd, turn, **{**dict(edge=0.3, corner=0.6, lean=4), **kw})), seed=sd)
    L.put("head", turned(ball((0, 0.02, 0.028), (0.128, 0.12, 0.1), 18, 200, depth=(0.9, 1.0), flat=(((0, -1, 0), 0.72),))), seed=200)
    for s in (1, -1): q((0.067 * s, -0.074, 0.07), (0.073, 0.07, 0.04), 201 + s, (-20, -9 * s, 12 * s), edge=0.42, corner=0.75)                                              # the brow, in two halves that fall to the middle
    q((0.0, -0.098, -0.064), (0.106, 0.062, 0.046), 203, (8, 0, 0), edge=0.45, corner=0.8); q((0.0, -0.035, -0.09), (0.088, 0.075, 0.034), 204)
    V, F = Hewn(turned(cut((0.002, -0.062, 0.068), (0.0075, 0.066, 0.034), 215, (-20, 0, 12), edge=0.12, corner=0.3)), 0.05).shape; m.tint(k, "vein", (V, F), glitter(V, np.tile(srgb(VEIN), (len(V), 1))), "head", surface="metal", share=NOD)
    for s in (1, -1): q((0.105 * s, -0.045, -0.018), (0.034, 0.062, 0.058), 206 + s, (0, 6 * s, 12 * s), corner=0.8)
    V, F = Hewn(turned(cut((0, -0.05, 0.005), (0.1, 0.05, 0.05), 210, edge=0.15, corner=0.2, true=("-y",))), 0.012).shape; m.tint(k, "face", (V, F), mix(np.tile(srgb("#C9BB98"), (len(V), 1)), "#8E7A58", smoothstep(0.03, 0.05, ((V - H.o) @ H.M)[:, 2]) * 0.8), "head", share=NOD)
    L.put("head", turned(cut((0.118, -0.012, 0.012), (0.017, 0.02, 0.026), 212, (0, 10, 0), edge=0.4, corner=0.8)), "gold", 212)
    return V, F


GLARE = [(-1.0, -0.38), (-0.75, -0.78), (-0.2, -1.0), (0.45, -0.9), (0.9, -0.45), (1.0, 0.25), (0.88, 0.82), (0.45, 0.66), (-0.1, 0.38), (-0.6, 0.1)]


def amber(u, v):
    C = np.tile(srgb("#F3D9A0"), (len(u), 1)); r = np.hypot((u + 0.08) * 1.05, (v + 0.12) * 0.62); C = mix(C, "#D98B27", smoothstep(0.62, 0.54, r)); C = mix(C, "#8A4A14", smoothstep(0.36, 0.5, r) * (r < 0.62) * 0.6)
    C = mix(C, "#24130A", smoothstep(0.28, 0.21, r)); C[np.hypot(u + 0.24, v - 0.02) < 0.12] = srgb("#FFF6DC"); C = mix(C, INK, smoothstep(0.8, 0.88, np.hypot(u, v))); C[v > 0.05 + 0.55 * u] = srgb(INK); return C


def aurifer(src, out):
    k = Kit(src, coat="shell"); L = Lot(); add_trunk(L); add_arms(L); add_legs(L); P, F = add_head(L, k); L.lay(k); add_core(k)
    m.build(k, glitter, voxel=0.0125, smooth=1, band=0.01, wband=0.02); W = np.zeros((len(P), len(k.bones))); W[:, k.bones.index("head")] = 0.3; W[:, k.bones.index("body")] = 0.7; k.surfaces["face"] = (P, F, W)
    keep = k.name; k.name = "face"; n = H.way(0, -1, 0); E = [(s, m.steady(k, H.at(EYE[0] * s, EYE[1], EYE[2]), n, reach=0.003)) for s in (1, -1)]; k.name = keep
    def lay(state):
        g = eye_look(state, amber, srgb("#C9BB98"), srgb(INK), line=0.2)
        for s, p in E:
            o = polygon([(u * s, v) for u, v in (GLARE if s > 0 else GLARE[::-1])]); k.decal(p, n, (0.04, 0.03), lambda u, v, s=s: (amber if state in ("Open", "Fierce") else g)(u * s, v), eps=0.004, rings=14, segs=48, outline=o)
    k.eye_states(lay, surface="face"); s_.at_size(k, SIZE); k.export(out)


if __name__ == "__main__":
    aurifer(*args())
