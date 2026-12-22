# Arichip, a hedgehog (Carpathia No. 10019), sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/arichip.py -- <the export's Arichip.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10019-Arichip.jpg) and its brief (CP-dex-1-plateau.md, "19. Arichip: a
# hedgehog"): low on four short legs, a small brown face that runs out to a black nose, round ears, round dark eyes; and from
# brow to rump, down to its flanks, a coat of fallen leaves in place of prickles, oak, maple and hornbeam, each with its own
# colour, its ribs and its lobes, rooted toward the face and swept back over the next, their tips lifted; one oak leaf stands
# up between the ears; and a red apple has stuck in it.
#
# aricorn.py is hedgehog() again with other leaves, other fruit and a greyer face, on a skeleton 1.6 times this one.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, lathe, srgb, smoothstep, unit, outward, sibling, args

w = sibling("mumapadura"); v = sibling("vantulet"); lay_eyes = sibling("pincerex").lay_eyes
m, mix, ramp, noise = w.m, w.mix, w.ramp, w.noise

FUR, FURLT, FURDK, LINING = "#A2694A", "#BC8160", "#7C4C36", "#7A4A3C"
NOSE, INK, EYE, SHEEN = "#262223", "#1D1412", "#2A1B17", "#6B4636"
AUTUMN = ("#DFA932", "#D37F2A", "#AE4F28", "#E3C141", "#C8642A", "#96561F")

ARICHIP = dict(K=1.0, leaves=AUTUMN, few=(), kinds=("oak", "plain", "maple", "plain"), pad="#7A4318", seed=19, blush="#D29A7C", muzzle=None, brows=False, claws=None, lift=0.24,
               fruit=[("apple", 657, 386, 0.031, 1)])

BC, BR = np.array((0.0, 0.06, 0.195)), np.array((0.163, 0.195, 0.142))                        # the coat's own ball
at = v.View(540, 822, 0.000594, 0.0)


# ==== leaves =========================================================================================================================
def leaf(base, d, face, L, W, kind, colour, seed=0, curl=0.16, fold=0.2):
    """A leaf in one closed piece from its root along d, looking along face: "oak" with round lobes, "maple" with pointed
    ones, "plain" with a toothed edge. Its rib and side ribs are drawn in its colour, one half darker than the other."""
    d = unit(*d); f = np.array(face, float); f = unit(*(f - d * (f @ d))); s = np.cross(d, f); base = np.array(base, float); rs = np.random.RandomState(seed)
    n = {"oak": 27, "maple": 25, "plain": 21}[kind]; t = np.linspace(0, 1, n)
    if kind == "oak": h = np.interp(t, [0, 0.12, 0.32, 0.62, 0.85, 0.95, 1], [0.05, 0.28, 0.7, 1.0, 0.8, 0.48, 0.1]) * (1 - 0.42 * np.abs(np.cos(math.pi * (t * 3.5 + 0.02))) ** 3 * smoothstep(0.08, 0.2, t) * smoothstep(1.0, 0.9, t)); fwd = 0.42
    elif kind == "maple": h = np.interp(t, [0, 0.08, 0.2, 0.33, 0.42, 0.5, 0.63, 0.72, 0.84, 1], [0.04, 0.3, 0.62, 1.05, 0.62, 0.5, 0.82, 0.42, 0.3, 0.02]); fwd = 0.5
    else: h = np.maximum(np.sin(math.pi * t ** 0.78) ** 0.85, 0.03) * (1 + 0.07 * np.where(np.arange(n) % 3 == 0, 1, -0.6)) * 0.92; fwd = 0.4
    h = h * W / 2; arch = f[None] * (curl * L * (t ** 2.0 - 0.75 * t))[:, None]; mid = base + d * (L * t)[:, None] + arch + s * (rs.uniform(-0.05, 0.05) * L * np.sin(math.pi * t))[:, None]
    row = lambda g: mid + s * (h * g)[:, None] + f * (fold * h * abs(g))[:, None] + d * (h * abs(g) * fwd)[:, None]
    U = [row(1), row(0.5), row(0.0), row(-0.5), row(-1)]; V = np.stack(U + [mid - f * 0.035 * W], 1).reshape(-1, 3); F = [[i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j] for i in range(n - 1) for j in range(6)] + [[5, 4, 3, 2, 1, 0], [(n - 1) * 6 + j for j in range(6)]]
    c = srgb(colour) * rs.uniform(0.9, 1.1); C = np.stack([np.tile(c * g, (n, 1)) for g in (1.14, 1.12, 1.0, 0.84, 0.86, 0.45)], 1); rib = c * 0.42
    C[:, 2] = rib; C[2::5, 1] = c * 0.62; C[2::5, 3] = c * 0.52
    return outward((V, F)), C.reshape(-1, 3)


def coat(k, X, fruits):
    """The leaves in rounds from the brow back, each rooted under the one before it."""
    rs = np.random.RandomState(X["seed"]); S, C = [], []; pole = unit(0, -0.95, -0.12); x = np.array((1.0, 0, 0)); y = np.cross(pole, x)
    for i, (phi, n, L) in enumerate(((168, 5, 0.1), (152, 9, 0.12), (136, 12, 0.125), (120, 15, 0.13), (104, 18, 0.13), (89, 19, 0.128), (74, 19, 0.122), (59, 17, 0.112), (45, 14, 0.1), (32, 10, 0.085))):
        for j in range(n):
            p = math.radians(phi + rs.uniform(-4, 4)); a = 2 * math.pi * (j + 0.5 * (i % 2) + rs.uniform(-0.16, 0.16)) / n; e = pole * math.cos(p) + (x * math.cos(a) + y * math.sin(a)) * math.sin(p); q = BC + BR * e
            if q[2] < 0.118 - 0.02 * (q[1] > 0.1) or np.linalg.norm((q - np.array((0, -0.12, 0.145))) / np.array((0.1, 0.1, 0.075))) < 1: continue
            N = unit(*(e / BR)); away = N * (N @ pole) - pole; d = unit(*(unit(*away) + np.array((0, 0, 0.12 if q[2] > 0.2 else -0.25)) * (phi < 110) + np.array((0, 0, -1.6)) * smoothstep(100, 150, np.array([phi]))[0])); d = unit(*(d - N * (d @ N))); ln = L * rs.uniform(0.88, 1.14) * (0.72 if q[2] < 0.15 else 1.0); kind = X["kinds"][rs.randint(len(X["kinds"]))]
            few = len(X["few"]) and rs.rand() < 0.17; kind = ("oak", "maple")[rs.randint(2)] if few else kind; col = X["few"][rs.randint(len(X["few"]))] if few else X["leaves"][rs.randint(len(X["leaves"]))]
            s, c = leaf(q - N * 0.012, d + N * X["lift"] * rs.uniform(0.75, 1.35) * (1.0 if phi < 45 else 0.6 if phi < 70 else 0.3), N, ln, ln * {"oak": 0.68, "maple": 0.84, "plain": 0.6}[kind], kind, col, seed=1000 * i + j); S.append(s); C.append(c)
    s, c = leaf((0.004, -0.137, 0.206), (-0.02, 0.3, 1), (0.25, -1, 0.35), 0.108, 0.072, "oak", X["leaves"][0] if not X["few"] else X["few"][0], seed=7, curl=0.1); S.append(s); C.append(c)      # the one that stands between the ears
    m.tint(k, "leaves", m.join(S), np.vstack(C), "body", surface="leaf"); V, F = ell(BC, tuple(BR * 0.965), sub=4); m.tint(k, "pad", (V, F), np.tile(srgb(X["pad"]), (len(V), 1)), "body", surface="leaf")
    for i, (kind, px, py, r, side) in enumerate(fruits): fruit(k, f"fruit{i}", kind, px, py, r, side)


def fruit(k, name, kind, px, py, r, side):
    """A fruit sunk by a third in the coat where the picture has it (side 1), or as seen from the game's other camera (-1)."""
    d = v.NEAR * side; R = v.RIGHT * side; o = R * (px - 540) * at.k + np.array((0, 0, (822 - py) * at.k)); a = (o - BC) / (BR * 1.08); u = d / (BR * 1.08); A, B, D = u @ u, a @ u, a @ a - 1; q = B * B - A * D
    p = o + d * ((-B + math.sqrt(q)) / A if q > 0 else -B / A)
    if q <= 0: p = BC + (p - BC) / np.linalg.norm((p - BC) / (BR * 1.06))                          # beyond the coat's outline: on its edge
    N = unit(*((p - BC) / BR ** 2)); c = p + N * r * (0.42 if q > 0 else 0.05); up = unit(*(np.array((0.25, 0.1, 1.0)) + N * 0.35)); red = {"apple": "#C02B2C", "plum": "#E8BC38", "pear": "#A9B83A"}[kind]; lt = {"apple": "#E4604E", "plum": "#F6DC74", "pear": "#CDD766"}[kind]
    prof = {"apple": [(0, 0.72), (0.3, 0.84), (0.62, 0.8), (0.93, 0.42), (1.0, 0.02), (0.88, -0.45), (0.56, -0.82), (0.24, -0.9), (0, -0.8)], "plum": [(0, 0.95), (0.4, 0.9), (0.78, 0.6), (0.98, 0.1), (0.9, -0.42), (0.55, -0.85), (0, -1.0)],
            "pear": [(0, 1.5), (0.24, 1.44), (0.4, 1.1), (0.5, 0.62), (0.84, 0.12), (1.0, -0.36), (0.86, -0.82), (0.45, -1.1), (0, -1.08)]}[kind]
    V, F = lathe(c, up, [(a * r, b * r) for a, b in prof], seg=22); C = mix(np.tile(srgb(red), (len(V), 1)), lt, smoothstep(0.75, 0.3, np.linalg.norm(V - (c + unit(*(N + up * 0.9 - v.RIGHT * 0.3 * side)) * r), axis=1) / r) * 0.8); C = mix(C, "#6E2016" if kind == "apple" else "#8A6A1E", smoothstep(0.5, 0.95, -((V - c) @ up) / r) * 0.5)
    m.tint(k, name, outward((V, F)), C, "body", surface="metal"); h = {"apple": 0.72, "plum": 0.92, "pear": 1.46}[kind]
    V, F = tube([c + up * r * (h - 0.1), c + up * r * (h + 0.3) + R * r * 0.1, c + up * r * (h + 0.55) + R * r * 0.32], [r * 0.09, r * 0.09, r * 0.12], seg=7, per=3); m.tint(k, name + "stem", outward((V, F)), np.tile(srgb("#4E3420"), (len(V), 1)), "body", surface="leaf")


# ==== the animal =====================================================================================================================
H = m.Head((0.0, -0.135, 0.15), 5, -2.0, 1.08)


def animal(k, X):
    n = [0]
    def lay(S, bone, tag="b"):
        for s in S: k.add(f"{tag}{n[0]}", s, FUR, bone, surface="fur"); n[0] += 1
    lay([ell((0, 0.045, 0.128), (0.122, 0.175, 0.082), sub=4), ell((0, 0.15, 0.13), (0.1, 0.1, 0.08), sub=4), ell((0, -0.06, 0.135), (0.092, 0.09, 0.076), sub=4)], "body")
    lay([H.put(m.loft([((0, 0.05, 0.012), 0.074, 0.068, 0.066), ((0, -0.005, 0.01), 0.082, 0.07, 0.07), ((0, -0.05, -0.002), 0.071, 0.058, 0.06), ((0, -0.084, -0.02), 0.05, 0.039, 0.045), ((0, -0.112, -0.034), 0.031, 0.024, 0.028), ((0, -0.128, -0.038), 0.021, 0.018, 0.018)], (0, 0, 1), seg=28))], "head", "h")
    for s, nm in ((1, "R"), (-1, "L")):
        lay([H.put(ell((0.05 * s, -0.012, -0.018), (0.034, 0.045, 0.036)))], "head", "h")                 # the cheek, with three tufts at its back edge
        for y, z, g in ((0.034, -0.012, 1.0), (0.026, -0.036, 0.9), (0.008, -0.052, 0.75)): lay([H.put(tube([(0.062 * s, y - 0.03, z + 0.006), (0.076 * s, y - 0.006, z - 0.004), (0.082 * s, y + 0.018 * g, z - 0.014)], [0.016, 0.0125, 0.002], seg=8, per=3))], "head", "h")
        e = H.at(0.063 * s, 0.022, 0.058); o = H.way(0.35 * s, -0.85, 0.2); up = unit(*(H.way(0.35 * s, 0, 1) - o * (H.way(0.35 * s, 0, 1) @ o))); sd = np.cross(o, up)
        E, G = ell((0, 0, 0), (0.0285, 0.0285, 0.0115), sub=3); E[:, 2] -= 0.0105 * np.exp(-((E[:, 0] ** 2 + (E[:, 1]) ** 2) / 0.018 ** 2)) * (E[:, 2] > 0) * 1.4; lay([outward((e + np.outer(E[:, 0], sd) + np.outer(E[:, 1], up) + np.outer(E[:, 2], o), G))], f"ear{nm}", "e")
        for bone, y, z0, back in ((f"leg{nm}", -0.072 if s > 0 else -0.096, 0.105, 0.0), (f"hind{nm}", 0.115 if s > 0 else 0.142, 0.105, 0.012)):
            x = 0.078 * s; lay([tube([(x * 0.86, y + back, z0), (x * 1.0, y + back * 1.2, 0.062), (x * 1.02, y - 0.004, 0.024)], [0.042, 0.034, 0.025], seg=16, per=4), ell((x * 1.04, y - 0.012, 0.0155), (0.027, 0.034, 0.0155))], bone, "l")
            for i in (-1, 0, 1):
                c = np.array((x * 1.04 + i * 0.0155, y - 0.042 + 0.006 * abs(i), 0.0105)); lay([ell(c, (0.0095, 0.0125, 0.0098))], bone, "l")
                if X["claws"]: V, F = tube([c + (0, -0.006, 0.002), c + (0, -0.016, 0.001), c + (0, -0.0225, -0.0065)], [0.0052, 0.0042, 0.001], seg=7, per=3); V[:, 2] = np.maximum(V[:, 2], 0.0005); m.tint(k, f"claw{bone}{i}", outward((V, F)), np.tile(srgb(X["claws"]), (len(V), 1)), bone, surface="shell")
    V, F = H.put(ell((0, -0.142, -0.029), (0.0175, 0.013, 0.013), sub=3)); C = mix(np.tile(srgb(NOSE), (len(V), 1)), "#8C8686", smoothstep(0.011, 0.004, np.linalg.norm(V - H.at(0.004, -0.152, -0.0195), axis=1))); m.tint(k, "nose", (V, F), C, "head", surface="metal")


def fur(k, X, K):
    def skin(P, C):
        P = P / K; h, N = w.relief(P, k.surfaces[k.name][1]); Q = (P - H.o) @ H.M / H.s; hd = smoothstep(0.075, 0.045, Q[:, 1]); C = np.tile(srgb(FUR), (len(P), 1)); C = mix(C, FURLT, smoothstep(0.35, 0.95, N[:, 2]) * 0.35 + smoothstep(0.0, -0.05, Q[:, 1]) * hd * 0.15)
        C = mix(C, FURDK, smoothstep(0.1, -0.7, N[:, 2]) * 0.55); C = mix(C, FURDK, smoothstep(-0.0006, -0.0022, h) * 0.6)
        if X["muzzle"]: C = mix(C, X["muzzle"], smoothstep(-0.066, -0.073, Q[:, 1] + 0.42 * np.abs(Q[:, 0]) + 0.4 * Q[:, 2]))
        for s, nm in ((1, "R"), (-1, "L")):
            e = H.at(0.063 * s, 0.022, 0.058) + H.way(0.35 * s, -0.85, 0.2) * 0.004; C = mix(C, LINING, smoothstep(0.0215, 0.0175, np.linalg.norm(P - e, axis=1)) * 0.95)
            b = np.hypot((Q[:, 0] - 0.066 * s) / 0.7 * 1.0, Q[:, 2] + 0.017); C = mix(C, X["blush"], smoothstep(1.1, 0.8, np.hypot((Q[:, 1] + 0.036) / 0.0155, (Q[:, 2] + 0.0155) / 0.0078)) * (Q[:, 0] * s > 0.03) * 0.85)
        return C
    return skin


def face(k, X, K):
    P, F, _ = k.surfaces[k.name]; T = BVHTree.FromPolygons((np.asarray(P) / K).tolist(), F)
    def near(p, lift): q, n_, _, _ = T.find_nearest(Vector(H.at(*p))); return np.array(q) + np.array(n_) * lift
    for s in (1, -1):
        V, G = tube([near(p, 0.0004) for p in ((0.001 * s, -0.132, -0.056), (0.017 * s, -0.12, -0.057), (0.034 * s, -0.098, -0.052), (0.05 * s, -0.074, -0.043), (0.058 * s, -0.06, -0.033))], [0.0013, 0.0019, 0.0021, 0.002, 0.001], seg=6, per=4); m.tint(k, f"smile{s}", outward((V, G)), np.tile(srgb("#3C2219"), (len(V), 1)), "head", surface="fur")
        if X["brows"]:
            V, G = tube([near(p, 0.0012) for p in ((0.026 * s, -0.056, 0.046), (0.042 * s, -0.047, 0.05), (0.058 * s, -0.033, 0.044))], [0.0028, 0.0042, 0.0026], seg=7, per=4); m.tint(k, f"kind{s}", outward((V, G)), np.tile(srgb("#5B3423"), (len(V), 1)), "head", surface="fur")
    m.build(k, name="marks")
    E = []
    for s in (1, -1):
        n = H.way(0.5 * s, -0.86, 0.26); h = T.ray_cast(Vector(H.at(0.042 * s, -0.066, 0.02) + n * 0.2), Vector(-n)); E.append((m.steady(k, np.array(h[0]) * K, n, reach=0.0024 * K) / K, n))
    def eye(a, b):
        C = np.tile(srgb(EYE), (len(a), 1)); C = mix(C, SHEEN, smoothstep(0.55, 0.4, np.hypot(a / 0.9, (b + 0.66) / 0.55))); C = mix(C, INK, smoothstep(0.8, 0.9, np.hypot(a, b))); return mix(C, "#FFFFFF", smoothstep(1.08, 0.9, np.hypot((a + 0.12) / 0.32, (b - 0.4) / 0.3)))
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0128, 0.0152), [(math.cos(t), math.sin(t)) for t in np.linspace(0, 6.2832, 36, endpoint=False)], eye, FUR, INK, rimwide=1.0, shut=1.2, line=0.13, lift=-0.0022, rings=14, segs=48))


def scaled(k, K):
    """Everything laid on the kit from here on in Arichip's measure, K times as large."""
    add, decal = k.add, k.decal
    k.add = lambda name, shape, *a, **q: add(name, (np.asarray(shape[0], float) * K, shape[1]), *a, **q)
    def d(c, n, half, *a, eps=0.004, **q): return decal(np.array(c, float) * K, n, (half[0] * K, half[1] * K), *a, eps=eps * K ** 0.5, **q)
    k.decal = d


def hedgehog(src, out, X):
    k = Kit(src, coat="fur"); K = X["K"]; scaled(k, K)
    animal(k, X); coat(k, X, X["fruit"]); m.build(k, fur(k, X, K), voxel=0.0056 * K, smooth=2, band=0.006 * K, wband=0.03 * K); face(k, X, K)
    k.export(out)


if __name__ == "__main__":
    hedgehog(*args(), ARICHIP)
