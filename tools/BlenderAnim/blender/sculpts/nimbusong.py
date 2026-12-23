# Nimbusong (No. 2334 of our own, grown from Altaria) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/nimbusong.py -- <the export's Nimbusong.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2334-Nimbusong.jpg) and its three views: Altaria grown into a singer
# robed in weather: the cotton of its wings has become a mantle of cloud, a great roll of it round the shoulders, open at
# the breast, and a gown below that hides the whole body and streams away behind into a curling train. Out of it rises a
# long blue neck, paler down its front, to a hook-billed head with a hard, calm eye; swept back from the crown a comb of
# indigo points and long plumes that arch over and hang behind, each ending in gold round a dark eye; more of the same
# plumes under it, for a tail; and two small clawed feet let down out of the gown.
# The skeleton is Altaria's: body (0, 0, 0.371), wings (0.1, 0.02, 0.391), tail (0, 0.16, 0.261), head (0, -0.08, 0.671), legs
# (0.05, 0, 0.211). It hovers, its lowest point at 0.09.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Euler
from sculptkit import Kit, ell, tube, ribbon, srgb, inside, smoothstep, unit, spline, on_ell, outward, sibling, args

g_ = sibling("glacirune")
Bird, vane, ramp = g_.Bird, g_.vane, g_.ramp
lick = sibling("kirinine").lick
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
ease_wings = sibling("ocellwing").ease_wings

DEEP, BLUE, PALE, FACE = "#235191", "#2F74BB", "#74BAE4", "#3A84C8"
INDIGO, INDIGO2, PLUME, PLUME2, PLUME3 = "#33459F", "#4F6CC4", "#2A62AC", "#4B93CC", "#1F4C8E"
GOLD, NAVY, BILL, BILL2, LEG, CLAW = "#CDA24A", "#25326C", "#86B8DA", "#5F92BC", "#33699F", "#C8AC72"
CLOUD, CLOUD2, FOLD, UNDER, TOP = "#C6E2F4", "#B7D8EF", "#8DB9DC", "#97C1E2", "#EDF7FD"
WHITE, INK = "#DCEDF8", "#14234A"

H, HR = np.array([0, -0.188, 0.727]), np.array([0.056, 0.067, 0.055])
NAPE, BIG = H + (0, 0.028, -0.035), 1.27                       # the head is grown from the top of the neck: small on so long a one it is lost
CAM = (0.52, -0.85, 0.17)


# ---- the bird in the cloud -------------------------------------------------------------------------------------------------
NECK = [(0, -0.045, 0.43), (0, -0.095, 0.51), (0, -0.145, 0.585), (0, -0.152, 0.655), (0, -0.158, 0.7)]


def add_bird(b):
    b.add("breast", ell((0, -0.07, 0.42), (0.075, 0.07, 0.115), rot=(-14, 0, 0)), BLUE, "body")
    b.add("necklow", tube(NECK[:3], [0.068, 0.056, 0.046], seg=20), BLUE, "body")
    b.add("neckup", tube(NECK[2:], [0.046, 0.0385, 0.039], seg=20), BLUE, "head")
    shrunk = lambda f: (lambda P: f(NAPE + (P - NAPE) / BIG))                    # the head's own places
    b.add("skull", ell(H, HR), FACE, "head")
    b.add("cheek", ell(H + (0.026, -0.018, -0.016), (0.034, 0.045, 0.033)), FACE, "head", mirror=True)
    b.add("brow", tube([H + (0.014, -0.066, 0.012), H + (0.034, -0.05, 0.028), H + (0.05, -0.014, 0.036), H + (0.05, 0.018, 0.037)], [0.0095, 0.012, 0.012, 0.007]), PALE, "head", mirror=True)
    # paler down the front from the chin, darker down the back
    front = spline(NECK, n=60)
    def ahead(P):
        j = ((P[:, None, 1:] - front[None, :, 1:]) ** 2).sum(2).argmin(1); q = P - front[j]
        return -q[:, 1] * 0.86 - q[:, 2] * 0.5 - 1.05 * np.abs(q[:, 0])                # above nought: the front
    b.paint(lambda P: inside(-0.002 - 0.0025 * np.sin(P[:, 2] * 90) - ahead(P), 0.004) * inside(P[:, 2] - 0.695, 0.004), PALE, on=["neck", "breast"])
    b.paint(lambda P: 0.9 * smoothstep(-0.028, -0.05, ahead(P)), DEEP, on=["neck", "breast"])
    b.paint(shrunk(lambda P: 0.8 * smoothstep(H[2] + 0.018, H[2] + 0.045, P[:, 2]) * (P[:, 1] > -0.225)), BLUE, on=["skull"])
    b.paint(shrunk(lambda P: inside(np.hypot((P[:, 1] - H[1] + 0.012) / 0.042, (P[:, 2] - H[2] + 0.027) / 0.0155) - 1, 0.12) * (np.abs(P[:, 0]) > 0.02)), PALE, on=["cheek", "skull"])
    # the bill: deep at its root, hooked over at its point
    P = [H + np.array(p) for p in ((0, -0.045, -0.002), (0, -0.08, 0.001), (0, -0.108, -0.009), (0, -0.127, -0.03), (0, -0.128, -0.056))]
    V, F = tube(P, [0.035, 0.0285, 0.0205, 0.0115, 0.0015], seg=16, per=5); V = V * (0.84, 1, 1)
    t = np.clip((H[1] - 0.06 - V[:, 1]) / 0.09, 0, 1)
    b.add("bill", outward((V, F)), None, "head", tint=ramp(t, [(0, BILL), (0.6, "#A6CEE6"), (1, "#7FA9C6")]) * (1 - 0.22 * smoothstep(H[2] - 0.004, H[2] - 0.022, V[:, 2]) * (V[:, 1] > H[1] - 0.12))[:, None], fuse=False, surface="shell")
    V, F = tube([H + np.array(p) for p in ((0, -0.045, -0.028), (0, -0.08, -0.031), (0, -0.108, -0.038))], [0.025, 0.018, 0.005], seg=12, per=4)
    b.add("lowbill", outward((V * (0.84, 1, 1), F)), BILL2, "head", fuse=False, surface="shell")
    b.add("nostril", ell(H + (0.0165, -0.106, 0.008), (0.003, 0.0065, 0.003), sub=2), "#3F6B92", "head", fuse=False, mirror=True)
    # the feet, let down short out of the gown: a thigh, a shank, three toes and a spur, brass at their points
    b.add("thigh", ell((0.06, -0.062, 0.265), (0.036, 0.042, 0.06)), LEG, "leg{s}", mirror=True)
    knee, foot = np.array([0.072, -0.118, 0.212]), np.array([0.079, -0.094, 0.158])
    b.add("shank", outward(tube([(0.062, -0.07, 0.25), knee, foot], [0.029, 0.0195, 0.0165], seg=12, per=5)), LEG, "leg{s}", fuse=False, mirror=True, surface="scales")
    for i, (a, L) in enumerate(((-34, 0.043), (0, 0.048), (34, 0.043), (180, 0.026))):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0.0])
        T = [foot - (0, 0, 0.002), foot + d * L * 0.48 - (0, 0, 0.012), foot + d * L * 0.72 - (0, 0, 0.034)]                  # let down, curled
        b.add(f"toe{i}", outward(tube(T, [0.0145, 0.0115, 0.0095], seg=10, per=4)), "#3E78B0", "leg{s}", fuse=False, mirror=True, surface="scales")
        b.add(f"talon{i}", outward(tube([T[2] + (0, 0, 0.003), T[2] + d * 0.002 - (0, 0, 0.013), T[2] - d * 0.007 - (0, 0, 0.025)], [0.0088, 0.0068, 0.001], seg=8, per=3)), CLAW, "leg{s}", fuse=False, mirror=True, surface="shell")


# ---- the plumes ---------------------------------------------------------------------------------------------------------------
def plume(b, name, bone, pts, half, face=CAM, stem=0.24, dark=False):
    """A long plume, a stem that widens to its end, and there a point of gold round a dark eye with a crescent of light,
    on both its faces."""
    n = 45; L = spline(pts, n=n); t = np.linspace(0, 1, n)
    w = half * np.interp(t, [0, 0.3, 0.58, 0.76, 0.86, 0.94, 1], [stem, 0.42, 0.78, 1.0, 0.84, 0.42, 0.02])
    shp, f, g, s = vane(L, w, w, face, 0.0115)
    A, B_ = (PLUME3, PLUME) if dark else (PLUME, PLUME2)
    c = ramp(f, [(0, A), (0.5, B_), (0.8, A), (1, A)]) * (1 - 0.2 * (g > 0.5) + 0.0 * s)[:, None]
    c[g == 0] = ramp(f, [(0, B_), (0.6, "#6FB4DE" if not dark else PLUME2), (1, B_)])[g == 0]
    b.add(name, shp, None, bone, tint=c, fuse=False)
    def over(tag, t0, t1, shape, thick, colour, m=19):
        q = np.linspace(t0 * (n - 1), t1 * (n - 1), m); M = np.stack([np.interp(q, np.arange(n), L[:, j]) for j in range(3)], 1)
        b.add(name + tag, ribbon(M, 2 * half * np.interp(np.linspace(0, 1, m), *zip(*shape)), thick=thick, face=face, per=1), colour, bone, fuse=False)
    over("gold", 0.6, 1.005, ((0, 0.02), (0.2, 0.62), (0.4, 1.07), (0.62, 0.95), (0.84, 0.48), (1, 0.02)), 0.0145, GOLD)
    over("eye", 0.66, 0.925, ((0, 0.02), (0.2, 0.55), (0.42, 0.87), (0.65, 0.76), (0.88, 0.3), (1, 0.02)), 0.0185, NAVY)
    over("spark", 0.735, 0.83, ((0, 0.02), (0.5, 0.36), (1, 0.02)), 0.0225, "#4F86C8", m=9)


def add_crest(b):
    # long plumes from the crown, up a little, over and down behind
    o = H + (0, 0.012, 0.052)
    for i, (P, half) in enumerate((([(0.012, 0.0, 0.0), (0.03, 0.062, 0.05), (0.08, 0.165, 0.057), (0.155, 0.285, 0.008), (0.215, 0.36, -0.115)], 0.03),
                                   ([(-0.012, 0.0, 0.0), (-0.058, 0.045, 0.042), (-0.155, 0.1, 0.05), (-0.255, 0.155, -0.006), (-0.31, 0.19, -0.115)], 0.029),
                                   ([(0.0, 0.005, 0.003), (0.002, 0.075, 0.062), (0.015, 0.195, 0.066), (0.045, 0.325, 0.038), (0.085, 0.43, 0.066)], 0.028),
                                   ([(0.022, 0.0, -0.006), (0.06, 0.05, 0.022), (0.122, 0.12, 0.014), (0.175, 0.172, -0.05), (0.19, 0.19, -0.14)], 0.027))):
        plume(b, f"crest{i}", "head", [o + np.array(p) for p in P], half, face=(0.45, -0.72, 0.5) if i != 2 else (0.5, -0.5, 0.7))
    # the comb: indigo points swept back off the head
    k = 0
    for p, d, L, r in (((0.016, 0.022, 0.046), (0.2, 1.0, 0.5), 0.085, 0.0165), ((0.033, 0.036, 0.028), (0.48, 1.0, 0.36), 0.105, 0.0175), ((0.042, 0.04, 0.0), (0.6, 1.0, -0.02), 0.09, 0.016), ((0.036, 0.0, 0.04), (0.42, 0.9, 0.7), 0.062, 0.013)):
        for s in (1, -1):
            m = np.array([s, 1, 1.0]); q, e = H + np.array(p) * m, unit(*d) * m; u = np.array([0, 0, 1.0]); u = unit(*(u - e * (u @ e)))
            P = [q - e * L * 0.18, q + e * L * 0.3 - u * L * 0.05, q + e * L * 0.68 + u * L * 0.0, q + e * L + u * L * 0.16]
            b.add(f"comb{k}", outward(lick(P, [r * 0.8, r, r * 0.72, 0.001], np.cross(e, u) + np.array([0.5, -0.6, 0.2]), 0.55)), (INDIGO, INDIGO2, INDIGO, INDIGO2)[k // 2], "head", fuse=False); k += 1


def add_tail(b):
    o = np.array([0.0, 0.07, 0.24])
    for i, (P, half) in enumerate((([(0.02, 0.0, 0.0), (0.08, -0.035, -0.08), (0.175, -0.1, -0.112), (0.275, -0.15, -0.075), (0.33, -0.165, 0.055)], 0.0315),
                                   ([(0.02, 0.01, 0.0), (0.07, 0.0, -0.085), (0.165, -0.01, -0.12), (0.28, -0.02, -0.102), (0.372, -0.03, -0.03)], 0.0315),
                                   ([(0.015, 0.01, 0.0), (0.05, 0.03, -0.08), (0.125, 0.065, -0.115), (0.225, 0.095, -0.108), (0.325, 0.105, -0.045)], 0.0295),
                                   ([(-0.01, 0.02, 0.0), (-0.025, 0.02, -0.07), (-0.065, -0.005, -0.11), (-0.125, -0.04, -0.12), (-0.19, -0.065, -0.09)], 0.0275))):
        plume(b, f"tail{i}", "tail", [o + np.array(p) for p in P], half, face=(0.3, -0.72, 0.62), stem=0.3, dark=True)


# ---- the cloud ------------------------------------------------------------------------------------------------------------------
def add_cloud(b):
    """The mantle, a mesh of its own: few great billows, unlike one another, small ones on their edges, and the folds
    between them painted."""
    rows = []                                                    # middle, radii, the turn of its axes
    def lobe(name, c, r, bone, rot=(0, 0, 0), sub=3):
        n = len(rows); b.add(f"{name}{n}", ell(c, r, rot=rot, sub=sub), (CLOUD, CLOUD2, CLOUD)[n % 3], bone)
        rows.append((np.array(c, float), np.array(r, float), np.array(Euler([math.radians(a) for a in rot]).to_matrix())))
    # the roll round the shoulders: high behind, falling forward on each side of the breast, no side like the other
    for c, r, rot in (((0.0, 0.1, 0.59), (0.12, 0.09, 0.093), (0, 0, 0)), ((0.112, 0.06, 0.578), (0.1, 0.094, 0.09), (0, 0, 0)), ((-0.108, 0.068, 0.57), (0.102, 0.088, 0.094), (0, 0, 0)),
                      ((0.168, -0.014, 0.532), (0.082, 0.102, 0.084), (18, 0, 0)), ((-0.163, -0.004, 0.538), (0.086, 0.098, 0.08), (14, 0, 0)), ((0.13, -0.088, 0.478), (0.072, 0.074, 0.088), (24, 0, 0)), ((-0.136, -0.08, 0.468), (0.07, 0.078, 0.094), (20, 0, 0)),
                      ((0.084, -0.112, 0.402), (0.052, 0.05, 0.088), (12, -14, 0)), ((-0.076, -0.106, 0.382), (0.05, 0.052, 0.098), (10, 16, 0))):
        lobe("cloud", c, r, "body", rot)
    for x, y, z, r in ((0.06, 0.1, 0.66, 0.055), (-0.045, 0.105, 0.662, 0.062), (-0.125, 0.055, 0.645, 0.05), (0.152, 0.045, 0.632, 0.054), (0.21, 0.025, 0.575, 0.048), (-0.205, 0.02, 0.588, 0.045), (-0.222, -0.05, 0.525, 0.046), (0.217, -0.062, 0.525, 0.05),
                       (0.183, -0.128, 0.458, 0.042), (-0.187, -0.125, 0.492, 0.041), (-0.158, -0.138, 0.424, 0.04), (0.136, -0.148, 0.4, 0.036), (0.02, 0.172, 0.615, 0.055), (0.115, 0.14, 0.56, 0.052), (-0.1, 0.15, 0.555, 0.05)):
        lobe("cloud", (x, y, z), (r, r, r * 0.93), "body")
    # the gown: closed under the breast, long folds down its sides and its back to the hem
    for c, r, rot in (((0.0, 0.055, 0.42), (0.15, 0.125, 0.13), (0, 0, 0)), ((0.0, 0.05, 0.31), (0.13, 0.13, 0.115), (0, 0, 0)), ((0.03, -0.092, 0.306), (0.092, 0.056, 0.058), (0, 18, 0)), ((-0.082, -0.072, 0.284), (0.062, 0.062, 0.056), (0, 0, 0)), ((0.105, -0.05, 0.268), (0.056, 0.06, 0.058), (0, 0, 0)),
                      ((0.0, 0.165, 0.42), (0.098, 0.072, 0.12), (12, 0, 0)), ((0.09, 0.145, 0.33), (0.07, 0.08, 0.11), (20, 0, 0)), ((-0.095, 0.14, 0.34), (0.074, 0.08, 0.112), (20, 0, 0)), ((0.0, 0.0, 0.232), (0.105, 0.085, 0.056), (0, 0, 0)), ((-0.045, 0.12, 0.236), (0.075, 0.075, 0.058), (0, 0, 0)), ((0.06, 0.115, 0.24), (0.08, 0.075, 0.062), (0, 0, 0))):
        lobe("cloud", c, r, "body", rot)
    # the wings, folded in it: long lobes that hang from the shoulder back and down, the last one's end rounded off below
    for s, bn in ((1, "wingR"), (-1, "wingL")):
        for (x, y, z), r, rot in (((0.172, 0.01, 0.415), (0.06, 0.066, 0.118), (30, 0, 0)), ((0.176, 0.082, 0.368), (0.053, 0.056, 0.122), (40, 0, 0)), ((0.15, 0.125, 0.43), (0.056, 0.06, 0.1), (32, 0, 0)), ((0.158, -0.04, 0.342), (0.05, 0.052, 0.088), (22, 0, 0)), ((0.168, 0.012, 0.312), (0.045, 0.046, 0.05), (0, 0, 0))):
            lobe("cloudwing", (x * s, y, z), r, bn, rot)
    # the train: it sinks, streams back to +X, rises and curls over, a small second one beside it, billows down its under side
    T = [(0.02, 0.13, 0.285), (0.055, 0.22, 0.238), (0.108, 0.318, 0.258), (0.152, 0.385, 0.345), (0.18, 0.425, 0.42), (0.214, 0.47, 0.425), (0.237, 0.5, 0.365), (0.236, 0.506, 0.312)]
    TR = [0.1, 0.088, 0.07, 0.053, 0.041, 0.029, 0.016, 0.006]
    b.add("train", tube(T, TR, seg=18), CLOUD, "tail")
    b.add("trainlet", tube([(0.08, 0.27, 0.25), (0.158, 0.362, 0.27), (0.212, 0.41, 0.33), (0.25, 0.437, 0.325), (0.264, 0.446, 0.272)], [0.06, 0.043, 0.028, 0.016, 0.006], seg=14), CLOUD2, "tail")
    for c, r in (((0.0, 0.225, 0.318), 0.062), ((-0.03, 0.195, 0.265), 0.058), ((0.02, 0.255, 0.198), 0.05), ((0.085, 0.3, 0.193), 0.045), ((0.046, 0.306, 0.318), 0.05), ((0.137, 0.3, 0.215), 0.042), ((0.09, 0.366, 0.33), 0.042), ((0.172, 0.35, 0.262), 0.034), ((0.128, 0.415, 0.402), 0.034), ((0.172, 0.448, 0.452), 0.026)):
        lobe("billow", c, (r, r, r * 0.92), "tail")
    C, R, M = np.array([q[0] for q in rows]), np.array([q[1] for q in rows]), np.array([q[2] for q in rows])
    # light on what looks up, its own blue in the folds and below
    def out(P):
        Q = np.einsum("nij,njk->nik", np.transpose(P[:, None] - C[None], (1, 0, 2)), M) / R[:, None]                                  # each lobe's own measure
        return ((np.linalg.norm(Q, axis=2) - 1) * R.mean(1)[:, None]).T
    def folds(P):
        D = np.sort(out(P), axis=1); return 0.55 * inside(D[:, 1] - D[:, 0] - 0.004, 0.012)
    def own(P):
        i = out(P).argmin(1); return (P[:, 2] - C[i, 2]) / np.sqrt((M[i, 2] ** 2 * R[i] ** 2).sum(1))
    b.paint(lambda P: 0.85 * smoothstep(0.2, -0.7, own(P)), UNDER, on=["cloud", "billow"])
    b.paint(lambda P: 0.95 * smoothstep(0.35, 0.8, own(P)), TOP, on=["cloud", "billow"])
    b.paint(folds, FOLD, on=["cloud", "billow"])
    b.paint(lambda P: 0.55 * smoothstep(0.3, 0.2, P[:, 2]) * (P[:, 1] < 0.2), UNDER, on=["cloud"])
    L = spline(T, n=90); r = np.interp(np.linspace(0, 1, 90), np.linspace(0, 1, 8), TR); G = np.gradient(L, axis=0); G /= np.linalg.norm(G, axis=1, keepdims=True)
    up = np.array([0, -0.45, 0.9]); N = up - G * (G @ up)[:, None]; N /= np.linalg.norm(N, axis=1, keepdims=True)
    def over(P):
        j = ((P[:, None] - L[None]) ** 2).sum(2).argmin(1); return ((P - L[j]) * N[j]).sum(1) / r[j]
    b.paint(lambda P: 0.95 * smoothstep(0.15, -0.55, over(P)), "#82AED6", on=["train"])
    b.paint(lambda P: 0.95 * smoothstep(0.3, 0.75, over(P)), TOP, on=["train"])
    b.paint(lambda P: 0.8 * inside(np.abs(over(P) + 0.28 + 0.1 * np.sin(P[:, 1] * 40)) - 0.05, 0.05) * (P[:, 1] > 0.3), FOLD, on=["train"])


# ---- the eyes -------------------------------------------------------------------------------------------------------------------
ALMOND = [(-1.0, -0.72), (-0.5, -0.12), (0.05, 0.24), (0.6, 0.46), (1.0, 0.42), (0.86, -0.2), (0.4, -0.72), (-0.15, -0.94), (-0.65, -0.96)]


def look(u, v):
    c = np.tile(srgb(WHITE), (len(u), 1)); q = np.hypot((u + 0.02) / 0.52, (v + 0.22) / 0.72)
    c[q < 1] = srgb("#5FA8DC"); c[(q < 1) & (v > -0.05)] = srgb("#3C7EBB"); c[np.hypot((u + 0.02) / 0.25, (v + 0.22) / 0.42) < 1] = srgb(INK)
    c[np.hypot((u + 0.2) / 0.14, (v + 0.04) / 0.16) < 1] = srgb("#FFFFFF")
    return c


def nimbusong(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_cloud(b)
    b.build(voxel=0.0088, smooth=4, band=0.014, wband=0.06, name="cloud")
    ease_wings(k, 0.4)
    add_bird(b)
    add_crest(b)
    grown = b.grow(NAPE, BIG, keep=("neck", "crest"))
    add_tail(b)
    b.build(voxel=0.0058, smooth=4, band=0.005, wband=0.04)
    n = unit(0.78, -0.62, 0.06); p = grown(H + (0.052, -0.042, 0.0055))
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0018), n * (s, 1, 1)) for s in (1, -1)]
    def lay(state):
        open_ = state in ("Open", "Fierce")
        lay_eyes(k, state, E, (0.029, 0.0215), ALMOND, look, FACE, INK, rimwide=1.22, lift=0.0 if open_ else 0.0015, shut=0.94, line=0.26, rings=32, segs=104)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    nimbusong(*args())
