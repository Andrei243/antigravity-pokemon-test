# Formicarch (No. 2632 of our own, grown from Durant) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/formicarch.py -- <the export's Formicarch.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2632-Formicarch.jpg) and the side view of its three-view sheet, whose
# own pixels its places are written in: Durant grown into the queen of its nest. A long-legged ant in riveted iron: a
# brass crown on its head with tall horns of steel, three red eyes to a side, two great saw-toothed mandibles; a plated
# back with four wings of veined steel laid over it; a long abdomen banded pale and dark, ending in a spike; and six
# jointed legs of iron and brass. Its measures are a sheet's pixel to a thousandth, set to the export's height by Bird.
# The frame (Sheet, Limb, metal, band) is cobaltarch.py's. `steel_wing` is used through sibling("formicarch").
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, lathe, slab, loop, srgb, unit, spline, smoothstep, inside, outward, sibling, args

cb = sibling("cobaltarch")
Bird, ramp, states, cutout, caster, lick, so, Sheet, Limb, metal, band, rim, tone = cb.Bird, cb.ramp, cb.states, cb.cutout, cb.caster, cb.lick, cb.so, cb.Sheet, cb.Limb, cb.metal, cb.band, cb.rim, cb.tone
la = sibling("lancelier"); la.BOLT = "#A4A9AC"; bolts = la.bolts
vane = sibling("glacirune").vane

IRON, DARK, STEEL, BRASS = ("#54585D", "#8C9298", "#2B2D31"), ("#3A3B3D", "#5F6265", "#1F2022"), ("#646B71", "#A6ADB1", "#383D43"), ("#7A673F", "#B8A270", "#43371F")
PANE, PALE, SOOT, RED, INK = ("#64696E", "#8E9499"), "#97958E", "#3A3934", "#D8281E", "#120E10"
S = Sheet(712, 638, 0.001, -1)
SW = math.radians(10)
ab = lambda X, Y, x=0.0: S(780 + (X - 780) * math.cos(SW), Y, x + (X - 780) * math.sin(SW))     # the abdomen, a little to its right

THORAX = Limb(S, [(628, 268, 32, 0, 30), (662, 296, 60, 0, 50), (705, 324, 66, 0, 55), (748, 352, 56, 0, 49), (784, 376, 34, 0, 32)], ref=(0, 0, 1))


def add_body(b):
    b.add("thorax", THORAX.shape(26), DARK[0], "body"); b.add("chest", ell(S(690, 362), (0.05, 0.075, 0.04), rot=(-28, 0, 0)), DARK[0], "body"); b.add("neck", tube([S(650, 288), S(622, 276), S(604, 268)], [0.036, 0.032, 0.034]), "#28292B", "head")
    b.add("head", ell(S(592, 262), (0.047, 0.047, 0.052)), IRON[0], "head"); b.add("face", ell(S(566, 276), (0.037, 0.03, 0.036)), IRON[0], "head")
    b.add("snout", ell(S(548, 288), (0.0215, 0.018, 0.024), rot=(20, 0, 0)), IRON[0], "head"); b.add("temple", ell(S(584, 262, 32), (0.02, 0.032, 0.026)), IRON[0], "head", mirror=True)
    b.add("brow", tube([S(546, 262, 7), S(552, 250, 20), S(566, 243, 35), S(588, 238, 44)], [0.0085, 0.0105, 0.0105, 0.006]), IRON[0], "head", mirror=True)


def add_plates(b, tree):
    """Three riveted plates over the back, each under the one before it, their feet cut to a point."""
    T = THORAX.at(tree, 0.05)
    for i, (v0, v1, w, l) in enumerate(((66, 92, 82, 0.007), (38, 71, 98, 0.0125), (10, 43, 106, 0.018))):
        U = (-w, -w * 0.72, -w * 0.4, 0, w * 0.4, w * 0.72, w); band(b, f"plate{i}", T, U, (v0 + 6, v0 + 1, v0, v0, v0, v0 + 1, v0 + 6), (v1 - 6, v1, v1, v1, v1, v1, v1 - 6), l, 0.022, IRON, "body", nu=23, nv=5)
        q = [(u * s, v) for s in (1, -1) for u, v in ((w * 0.9, v0 + 8), (w * 0.88, v1 - 9), (w * 0.62, v0 + 4), (w * 0.62, v1 - 4), (w * 0.3, v0 + 4), (w * 0.3, v1 - 4))]
        P = T(np.array([p[0] for p in q]), np.array([p[1] for p in q]), np.full(len(q), l)); P2 = T(np.array([p[0] for p in q]), np.array([p[1] for p in q]), np.full(len(q), l + 0.1)); bolts(b, f"bolts{i}", [(a, unit(*(c - a))) for a, c in zip(P, P2)], "body", 0.0058)
    for i, (X, Y, h) in enumerate(((694, 238, 0.024), (728, 256, 0.024))):
        p = S(X, Y); metal(b, f"thorn{i}", hull([p + (0.012, 0, -0.008), p + (-0.012, 0, -0.008), p + (0, 0.014, -0.012), p + (0, -0.014, -0.008), p + (0, -0.006, h)]), IRON, "body")


def add_abdomen(b):
    L = Limb(S, [(776, 396, 42, 0, 38), (812, 402, 74, 0, 66), (858, 424, 86, 0, 78), (904, 456, 72, 0, 67), (942, 488, 46, 0, 45), (964, 510, 24, 0, 24)], ref=(0, 0, 1)); Lc = [(776, 396), (812, 402), (858, 424), (904, 456), (942, 488), (964, 510)]
    C = spline([ab(*p) for p in Lc], n=76); t = np.linspace(0, 1, 76); f = lambda w: np.interp(t, np.linspace(0, 1, 6), w); h, w = (np.convolve(np.pad(f(q), 4, "edge"), np.ones(9) / 9, "valid") for q in (L.h, L.w)); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); A = np.cross(T, (0, 0, 1.0)); A /= np.linalg.norm(A, axis=1, keepdims=True); U = np.cross(A, T); seg = 36; V, C2 = [], []
    a = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    for i in range(76):                                                                     # six plates, each a little proud of the next, pale before and dark behind
        q = (t[i] * 6.0 + 0.45) % 1.0; k = 0.955 + 0.06 * q; V.append(C[i] + (np.cos(a)[:, None] * A[i] * w[i] + np.sin(a)[:, None] * U[i] * h[i]) * k); s = (q + 0.07 * np.sin(a) * np.sign(np.sin(a) + 0.35)); C2.append(np.where(((q > 0.04) & (q < 0.52))[..., None] if np.ndim(q) else np.full((seg, 1), 0.04 < q < 0.52), srgb(PALE)[None], srgb(SOOT)[None]))
    F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(75) for j in range(seg)] + [list(range(seg))[::-1], [75 * seg + j for j in range(seg)]]
    V, F = outward((np.vstack(V), F)); n = cb.sibling("atlascross").normals(V, F) @ unit(0.25, -0.45, 0.85); g = 0.6 + 0.3 * smoothstep(-0.7, 0.4, n) + 0.55 * smoothstep(0.62, 0.95, n); b.add("abdomen", (V, F), None, "body", tint=np.clip(np.vstack(C2) * g[:, None], 0, 1), fuse=False, surface="metal")
    e = C[-1]; d = unit(*(ab(988, 566) - e)); x = unit(*np.cross(d, (0, 0, 1))); y = np.cross(x, d)
    metal(b, "cap", hull([e - d * 0.02 + x * 0.03, e - d * 0.02 - x * 0.03, e - d * 0.02 + y * 0.032, e - d * 0.02 - y * 0.028, e + d * 0.026 + x * 0.018, e + d * 0.026 - x * 0.018, e + d * 0.034 + y * 0.02, e + d * 0.018 - y * 0.018]), IRON, "body")
    metal(b, "sting", hull([e + d * 0.01 + x * 0.017, e + d * 0.01 - x * 0.017, e + d * 0.01 + y * 0.019, e + d * 0.01 - y * 0.017, e + d * 0.075 - y * 0.012]), STEEL, "body")
    for i in range(1, 6):                                                                   # a row of rivets low on each flank
        j = int((i - 0.45) / 6.0 * 75) + 4
        for s in (1, -1):
            o = A[j] * s * 0.93 - U[j] * 0.36; bolts(b, f"flank{i}{s}", [(C[j] + A[j] * s * 0.93 * w[j] * 0.99 - U[j] * 0.36 * h[j] * 0.99, unit(*o))], "body", 0.0055)


LEGS = [("leg{s}", [(666, 352, 50), (664, 426, 70), (602, 404, 106), (570, 500, 128), (550, 604, 138)], (-0.35, -1)), ("mid{s}", [(712, 388, 46), (714, 456, 76), (712, 428, 122), (712, 520, 142), (712, 604, 148)], (0.25, -1)),
        ("hind{s}", [(748, 392, 44), (764, 470, 68), (818, 436, 104), (838, 520, 122), (856, 604, 132)], (0.35, 0.94))]


def add_legs(b):
    for i, (bn, P, f) in enumerate(LEGS):
        P = [S(*p) for p in P]; kw = dict(mirror=True)
        metal(b, f"ball{i}", ell(P[0] + (0.002, 0, 0.008), (0.026, 0.027, 0.028) if i == 0 else (0.02, 0.02, 0.024), sub=3), BRASS, bn, True)
        for j, (R, t) in enumerate((((0.0165, 0.0135, 0.015), IRON), ((0.0145, 0.0125, 0.0145), IRON), ((0.0155, 0.0155, 0.012), IRON), ((0.0135, 0.0125, 0.0095), BRASS if i != 1 else IRON))):
            p, q = P[j], P[j + 1]; metal(b, f"seg{i}{j}", tube([p, p + (q - p) * 0.4, q], R, seg=11, per=3), t, bn, True)
            if j < 3:
                metal(b, f"joint{i}{j}", ell(q, (0.0165, 0.0165, 0.016) if j else (0.0155,) * 3, sub=2), BRASS, bn, True)
        g = P[4]; d = unit(0.25 + 0.2 * (i == 1), f[1] if i != 1 else -0.9, 0); end = np.array([g[0], g[1], 0.012]) + d * 0.036
        for j in range(3):                                                                  # the foot, three short rings and two claws
            c = g + (end - g) * (j + 0.3) / 3; metal(b, f"ring{i}{j}", ell(c, (0.013, 0.013, 0.0125), sub=2), BRASS, bn, True)
        s = np.cross(d, (0, 0, 1.0))
        for e in (-1, 1):
            o = end + s * 0.007 * e; metal(b, f"claw{i}{e}", lick([o - d * 0.006, o + d * 0.014 + s * 0.008 * e + (0, 0, 0.006), o + d * 0.034 + s * 0.012 * e - (0, 0, 0.0115)], [0.0095, 0.0088, 0.0008], s, 0.8), STEEL, bn, True)
    q = [S(*p) for p in ((594, 470, 122), (584, 510, 130), (576, 552, 134))]
    for i, p in enumerate(q):                                                               # thorns behind the fore shin
        metal(b, f"shin{i}", lick([p, p + (0.004, 0.016, -0.004), p + (0.006, 0.026, -0.02)], [0.008, 0.007, 0.0008], (1, 0, 0), 0.8), STEEL, "leg{s}", True)


def steel_wing(b, name, o, d, face, L, W, veins, bone, lead=0.004):
    """A wing of thin steel: a pale rim and pale veins round panes of darker metal; veins are lines of (along, across)."""
    o, d = np.array(o, float), unit(*d); n = np.array(face, float); n = unit(*(n - d * (n @ d))); e = np.cross(n, d); e = e * np.sign(e[2] + 1e-6)
    t = np.array([0, 0.06, 0.2, 0.42, 0.64, 0.82, 0.94, 1.0]); up = W * np.array([0.12, 0.17, 0.3, 0.44, 0.5, 0.46, 0.32, 0.16]); dn = W * np.array([0.12, 0.2, 0.42, 0.62, 0.66, 0.42, 0.16, -0.06])
    f = lambda g, m: [(p[0], p[1]) for p in spline([(L * (m + x * (1 - 2 * m)), u * g, 0) for x, u in zip(t, up)], per=4)[:, :2]] + [(p[0], p[1]) for p in spline([(L * (m + x * (1 - 2 * m)), -v * g, 0) for x, v in list(zip(t, dn))[::-1]], per=4)[:, :2]]
    metal(b, name, slab(f(1.0, 0.0), o, d, e, 0.0085), STEEL, bone, True); V, F = outward(slab(f(0.86, 0.022), o, d, e, 0.0115)); k = np.clip((V - o) @ d / L, 0, 1)[:, None]; gl = 0.16 * (np.abs(k - 0.55 - ((V - o) @ e)[:, None] / W * 0.35) < 0.06)
    b.add(name + "pane", (V, F), None, bone, tint=srgb(PANE[0]) * (1 - k) + srgb(PANE[1]) * k + gl, fuse=False, mirror=True, surface="metal")
    at = lambda s, g: o + d * L * s + e * (np.interp(s, t, up if g > 0 else dn) * g)
    for i, q in enumerate(veins):
        P = spline([at(*x) for x in q], n=11); T = np.gradient(P, axis=0); A = np.cross(n, T); A /= np.linalg.norm(A, axis=1, keepdims=True); r = np.linspace(lead if i == 0 else 0.0032, 0.0018, 11)[:, None]; h = n * (0.0085 if i == 0 else 0.0072)
        V = np.stack([P + A * r + h, P - A * r + h, P - A * r - h, P + A * r - h], 1).reshape(-1, 3); F = [[j * 4 + c, j * 4 + (c + 1) % 4, j * 4 + 4 + (c + 1) % 4, j * 4 + 4 + c] for j in range(10) for c in range(4)] + [[3, 2, 1, 0], [40, 41, 42, 43]]; b.add(f"{name}vein{i}", outward((V, F)), "#A7ADB1", bone, fuse=False, mirror=True, surface="metal")


def add_wings(b):
    face = (0.36, -0.8, 0.48)
    steel_wing(b, "forewing", S(716, 284, 26), S(934, 176, 128) - S(716, 284, 26), face, 0.262, 0.088, [[(0.02, 0.0), (0.3, 0.55), (0.65, 0.62), (0.94, 0.5)], [(0.03, -0.1), (0.35, 0.02), (0.6, -0.1), (0.9, 0.05)], [(0.05, -0.3), (0.35, -0.55), (0.62, -0.9)], [(0.4, 0.0), (0.52, 0.3), (0.58, 0.62)], [(0.6, -0.1), (0.7, 0.2), (0.78, 0.6)], [(0.5, -0.05), (0.62, -0.4), (0.78, -0.75)], [(0.7, -0.05), (0.82, -0.3), (0.9, -0.5)]], "body")
    steel_wing(b, "hindwing", S(736, 304, 28), S(910, 262, 138) - S(736, 304, 28), face, 0.205, 0.062, [[(0.02, 0.0), (0.35, 0.5), (0.9, 0.5)], [(0.04, -0.2), (0.4, -0.1), (0.88, -0.05)], [(0.4, -0.1), (0.55, -0.45), (0.7, -0.8)], [(0.55, -0.08), (0.65, 0.3), (0.75, 0.6)]], "body")


# --- the head ----------------------------------------------------------------------------------------------------------
def add_crown(b, tree):
    c = S(592, 224); R = np.array((0.0475, 0.0475)); tip = lambda y: -0.17 * y
    at = lambda a, dz=0.0, k=1.0: c + np.array([math.sin(a) * R[0] * k, -math.cos(a) * R[1] * k, dz - 0.16 * math.cos(a) * R[1]])
    n = 48; A = np.linspace(0, 2 * math.pi, n, endpoint=False); V = []; low = lambda a: -0.014 - 0.017 * max(1 - abs(math.atan2(math.sin(a), math.cos(a))) / 0.42, 0); up = lambda i: 0.012 + 0.0095 * (0.5 + 0.5 * math.cos(2 * math.pi * i / 4))
    for i, a in enumerate(A):
        V += [at(a, low(a), 1.04), at(a, up(i), 1.1), at(a, up(i), 0.96), at(a, low(a), 0.9)]
    F = [[i * 4 + j, i * 4 + (j + 1) % 4, ((i + 1) % n) * 4 + (j + 1) % 4, ((i + 1) % n) * 4 + j] for i in range(n) for j in range(4)]; metal(b, "crown", (np.array(V), F), BRASS, "head")
    metal(b, "crownlip", loop([at(a, low(a), 1.05) for a in A[::2]], 0.0046, seg=6, per=2), BRASS, "head"); bolts(b, "crownbolts", [(at(a, -0.001, 1.08), np.array([math.sin(a), -math.cos(a), 0])) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False) + 0.26], "head", 0.0052)
    b.add("cap", ell(c + (0, 0, 0.002), (0.045, 0.045, 0.026), sub=3), "#2C2D30", "head", fuse=False, surface="metal")
    # the horns of steel: one great one before, two and two at the sides, one behind
    for i, (a, L, w, back, out) in enumerate(((0.0, 0.122, 0.019, -0.026, 0.002), (0.98, 0.09, 0.0145, -0.004, 0.004), (-0.98, 0.09, 0.0145, -0.004, 0.004), (2.0, 0.092, 0.0145, 0.004, 0.004), (-2.0, 0.092, 0.0145, 0.004, 0.004), (3.14, 0.076, 0.0135, 0.012, 0.0))):
        o = np.array([math.sin(a), -math.cos(a), 0]); s = np.array([-o[1], o[0], 0]); p = at(a, 0.002, 1.0); u = np.array([0, 0, 1.0]); m = p + u * L * 0.4 + o * (0.006 + out); t = p + u * L + o * (0.004 + out * 0.9)
        metal(b, f"horn{i}", hull([p + s * w - u * 0.006, p - s * w - u * 0.006, p + o * w * 0.75 - u * 0.004, p - o * w * 0.6 - u * 0.004, m + s * w * 0.55, m - s * w * 0.55, m + o * w * 0.44, m - o * w * 0.38, t]), STEEL, "head")


def add_jaws(b):
    """The mandibles: a brass socket at each cheek and a great flat sickle from it, saw-toothed within."""
    P = [S(570, 294, 38), S(545, 304, 80), S(511, 342, 100), S(478, 392, 82), S(460, 436, 40)]; n = 34; L = spline(P, n=n); t = np.linspace(0, 1, n); face = (0.1, -0.62, 0.78)
    outer = np.interp(t, [0, 0.2, 0.5, 0.8, 1], [0.013, 0.021, 0.02, 0.013, 0.0005]); inner = np.interp(t, [0, 0.2, 0.5, 0.8, 1], [0.013, 0.022, 0.026, 0.017, 0.0005]); saw = np.array([0.0, 1.0, 0.45])[np.arange(n) % 3]; inner = np.where((t > 0.3) & (t < 0.88), inner * (0.62 + 0.75 * saw), inner)
    for s in (1, -1):
        M = L * (s, 1, 1); (V, F), a, g, sd = vane(M, inner if s > 0 else outer, outer if s > 0 else inner, (face[0] * s, face[1], face[2]), 0.024); V2 = V
        q = np.linalg.norm(V[(np.abs(g) > 0.5)][:1] - M[0]); metal(b, f"jaw{s}", (V2, F), STEEL, "head")
        p = S(572, 291, 38 * s); metal(b, f"socket{s}", ell(p, (0.021, 0.018, 0.0165), sub=3), BRASS, "head"); metal(b, f"socketrim{s}", tube([p + (0.013 * s, -0.014, 0.012), p + (0.021 * s, -0.009, -0.001), p + (0.013 * s, -0.012, -0.0145)], [0.004, 0.0065, 0.004], seg=8), BRASS, "head")
        o = S(541, 304, 9 * s); metal(b, f"fang{s}", lick([o + (0, 0.004, 0.008), o + (0.012 * s, -0.007, -0.006), o + (0.0095 * s, -0.01, -0.02), o + (-0.004 * s, -0.008, -0.03)], [0.009, 0.0095, 0.007, 0.0008], (0, 1, 0), 0.75), STEEL, "head")


def formicarch(src, out):
    k = Kit(src, coat="metal"); b = Bird(k, 0.61)
    add_body(b); tree = b.skin(0.0062)
    add_plates(b, tree); add_abdomen(b); add_legs(b); add_wings(b); add_crown(b, tree); add_jaws(b)
    side = [so.Face(tree, S(588, 250, 44), (0.95, -0.35, 0.1), s) for s in (1, -1)]
    for f, sd in zip(side, "RL"):                                                           # two lesser eyes behind each great one, always lit
        for i, (u, v, r) in enumerate(((0.002, 0.004, 1.0), (0.0, -0.019, 0.86))):
            b.add(f"lesser{i}{sd}rim", cutout(f.at, so.oval(0.0135 * r, 0.0095 * r, (u, v), n=16), 0.0022, 0.006, 0.02), INK, "head", fuse=False); b.add(f"lesser{i}{sd}", cutout(f.at, so.oval(0.0096 * r, 0.0064 * r, (u, v), n=14), 0.0036, 0.006, 0.02), RED, "head", fuse=False, glow=(1.0, 0.1, 0.06))
    b.build(voxel=0.0062, smooth=4, band=0.004, wband=0.02)
    a, h = 0.0205, 0.0135; E = [so.Face(tree, S(560, 262, 31), (0.62, -0.78, 0.06), s) for s in (1, -1)]
    shape = lambda g: [(x * a * g, y * h * g) for x, y in [(-1.1, -0.6), (-0.6, 0.1), (0.0, 0.5), (0.6, 0.85), (1.05, 0.95), (1.0, 0.1), (0.5, -0.65), (-0.1, -0.95), (-0.7, -0.9)]]
    fire = lambda u, v: ramp(np.clip(np.hypot((u + 0.1 * a) / a, (v + 0.1 * h) / h), 0, 1), [(0, "#FF8A5A"), (0.4, "#EE3222"), (1, "#B01612")])
    def lay(state):
        for f, sd in zip(E, "RL"):
            if state in ("Open", "Fierce"):
                b.add("rim" + sd, cutout(f.at, shape(1.5), 0.0014, 0.006, 0.014), INK, "head", fuse=False)
            so.eye(b, f, "eye" + sd, state, [(shape(1.0), fire, (1.0, 0.1, 0.06), 0.0048)], (a, h), INK, brow=(0.08, 0.62), line=0.42, fine=0.011)
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    formicarch(*args())
