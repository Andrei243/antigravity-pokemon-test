# Bradonor, the snow fir (Carpathia No. 10077), sculpted from nothing on the skeleton and clips of the game's own export of
# it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/bradonor.py -- <the export's Bradonor.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10077-Bradonor.jpg) and its brief (CP-dex-2-mountains.md, "77.
# Bradonor: the snow fir"): a stately giant of a fir. Its crown is a cloak: boughs in falls that droop to points, each fall
# wider than the one above and none of them level, heaped with snow that has slid to their ends and hung with icicles; the
# third fall parts over a shaded face with two frost-blue lights for eyes, a moustache of snow and a long beard of ice; two
# boughs are its arms, wood at the shoulder, a sleeve of fir and snow over the forearm, long hands of twigs at the knee; and
# its trunk splits into two thick legs of twisted root that run out over the ground.
#
# stejaron.py takes from here (sibling): fall (a drooping shell of foliage), pad (snow, or moss, heaped on one), skin (a limb
# of roots melted and barked), hand, lights (eyes that are lamps) and shell.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, srgb, smoothstep, unit, spline, frames, outward, sibling, args

w = sibling("mumapadura")                    # twine, relief, whole, noise: how the forest mother's roots are wound
m, mix, ramp = w.m, w.mix, w.ramp

BARK, GROOVE, RIDGE = "#574739", "#241B15", "#7A6552"
FIR, FIRDK, FIRLT = "#3A5F48", "#213C33", "#4F7B58"
SNOW, SNOWSH, SNOWDK = "#DDEAEE", "#A9C8D4", "#86AEBE"
ICE, ICEDK = "#BFE3EC", "#7FB4CC"
SHADE, CONE, CONEDK = "#1C2C28", "#7A6154", "#43332C"
GLOW, LIGHT = "#8BE9FA", "#2FB8D8"


# ==== shells ======================================================================================================================
def shell(G, inner, Co, Ci, closed=False):
    """A closed two-sided sheet from a grid of points G (nu x nv x 3) and the grid of its inner side, with their colours."""
    nu, nv = G.shape[:2]; V = np.vstack([G.reshape(-1, 3), inner.reshape(-1, 3)]); C = np.vstack([Co.reshape(-1, 3), Ci.reshape(-1, 3)])
    o = nu * nv; i = lambda a, b: (a % nu) * nv + b; F = []
    for a in range(nu if closed else nu - 1):
        for b in range(nv - 1):
            F.append([i(a, b), i(a + 1, b), i(a + 1, b + 1), i(a, b + 1)]); F.append([o + i(a, b), o + i(a, b + 1), o + i(a + 1, b + 1), o + i(a + 1, b)])
        F.append([i(a, nv - 1), i(a + 1, nv - 1), o + i(a + 1, nv - 1), o + i(a, nv - 1)]); F.append([i(a + 1, 0), i(a, 0), o + i(a, 0), o + i(a + 1, 0)])
    if not closed:
        for b in range(nv - 1):
            F.append([i(0, b), i(0, b + 1), o + i(0, b + 1), o + i(0, b)]); F.append([i(nu - 1, b + 1), i(nu - 1, b), o + i(nu - 1, b), o + i(nu - 1, b + 1)])
    V, F2 = outward((V, F))
    return (V, F2), C


def fall(at, th0, th1, teeth, reach, seed, tones=(FIRLT, FIR, FIRDK), deep=0.16, nv=9, thick=0.014, closed=False, top=0.0, ribs=0.012, shade=None):
    """A fall of boughs: at(th, s) -> points and outward normals, th round it and s down it (1 its middle length); teeth
    points along its lower edge, reach(th) how far each hangs. Returns the shell and its colours."""
    rs = np.random.RandomState(seed); d = (th1 - th0) / teeth
    v = th0 + d * (np.arange(teeth + 1) + np.r_[0, rs.uniform(-0.2, 0.2, teeth - 1), 0]); tip = (v[:-1] + v[1:]) / 2 + rs.uniform(-0.12, 0.12, teeth) * d
    th, L, hi = [], [], []
    cut = lambda a: reach(a) * (1 - deep * rs.uniform(0.7, 1.3))
    lv = [cut(a) for a in v]
    if closed: lv[-1] = lv[0]
    for j in range(teeth):
        lt = reach(tip[j]) * (1 + deep * rs.uniform(0.2, 1.0))
        for a, l, h in ((v[j], lv[j], 0.0), ((v[j] * 0.45 + tip[j] * 0.55), lv[j] * 0.52 + lt * 0.48, 0.7), (tip[j], lt, 1.0), ((v[j + 1] * 0.45 + tip[j] * 0.55), lv[j + 1] * 0.52 + lt * 0.48, 0.7)):
            th.append(a); L.append(l); hi.append(h)
    if not closed:
        th.append(v[-1]); L.append(lv[-1]); hi.append(0.0)
    th, L, hi = map(np.array, (th, L, hi)); q = np.linspace(0, 1, nv)
    S = top + (L - top)[:, None] * q[None]; T = np.repeat(th[:, None], nv, 1)
    P, N = at(T, S); rise = (hi[:, None] - 0.45) * ribs * smoothstep(0.1, 0.8, q)[None]
    G = P + N * rise[..., None]; I = P - N * thick
    f = q[None] * 0.75 + 0.25 * hi[:, None]
    C = ramp(1 - f.ravel(), [(0, tones[0]), (0.3, tones[1]), (1, tones[1])])
    C = mix(C, tones[2], ((1 - hi[:, None]) * smoothstep(0.15, 0.7, q)[None]).ravel() * 0.75)
    if shade is not None:
        C = mix(C, tones[2], shade(T, S).ravel())
    return shell(G, I, C.reshape(G.shape), np.tile(srgb(tones[2]) * 0.7, (*G.shape[:2], 1)), closed)


def pad(at, a0, s0, da, ds, h, seed, lobes=5, light=SNOW, dark=SNOWSH, rim=SNOWDK, nr=6, seg=30, slide=0.18, sink=0.012, wild=0.15, taper=0.35):
    """Snow heaped on a fall: a soft lobed cushion centred at (a0, s0) of its measures, thickest toward its lower edge."""
    rs = np.random.RandomState(seed); t = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    out = 1 + sum(rs.uniform(0.5, 1.2) * wild * np.sin(n * t + rs.uniform(0, 6.3)) * g for n, g in ((2, 1), (3, 1.2), (lobes, 0.6), (lobes + 3, 0.35)))
    R = np.sin(np.linspace(0, 1, nr + 1)[1:] * math.pi / 2); V, C, F = [], [], []
    def put(r, tt, o):
        a = a0 + da * r * o * np.cos(tt) * (1 - taper * r * np.sin(tt)); s = s0 + ds * r * o * np.sin(tt); P, N = at(a, s); u = np.sqrt(np.clip(1 - r * r, 0, 1)) * (1 + slide * r * np.sin(tt))
        return P + N * (h * u - sink * r ** 6)[..., None], N
    c, _ = put(np.zeros(1), np.zeros(1), np.ones(1)); V = [c]; C = [srgb(light)[None]]
    for i, r in enumerate(R):
        P, N = put(np.full(seg, r), t, out); V.append(P)
        low = smoothstep(-0.2, 1.0, np.sin(t)) * smoothstep(0.55, 1.0, r)
        C.append(mix(mix(np.tile(srgb(light), (seg, 1)), dark, np.maximum(low, smoothstep(0.8, 1.0, r) * 0.6)), rim, smoothstep(0.93, 1.0, r) * low))
    V, C = np.vstack(V), np.vstack(C); F = [[0, 1 + j, 1 + (j + 1) % seg] for j in range(seg)]
    F += [[1 + i * seg + j, 1 + (i + 1) * seg + j, 1 + (i + 1) * seg + (j + 1) % seg, 1 + i * seg + (j + 1) % seg] for i in range(nr - 1) for j in range(seg)]
    F.append([1 + (nr - 1) * seg + j for j in range(seg)][::-1])
    return outward((V, F)), C


def icicles(P, L, r, seed, n=3, gap=0.03, along=(1, 0, 0)):
    """A few icicles side by side hanging from P, the middle one the longest."""
    rs = np.random.RandomState(seed); P, e = np.array(P, float), unit(*along); S, C = [], []
    for i in range(n):
        g = i - (n - 1) / 2; l = L * (1 - 0.3 * abs(g)) * rs.uniform(0.75, 1.1); q = P + e * g * gap; rr = r * rs.uniform(0.8, 1.15)
        a = np.linspace(0, 2 * math.pi, 5, endpoint=False) + rs.uniform(0, 1)
        V, F = hull([q + (math.cos(x) * rr, math.sin(x) * rr, 0.014) for x in a] + [q + (math.cos(x) * rr * 0.55, math.sin(x) * rr * 0.55, -l * 0.45) for x in a + 0.4] + [q + (0, 0, -l)], merge=0)
        S.append((V, F)); C.append(ramp(np.clip((q[2] - V[:, 2]) / l, 0, 1), [(0, SNOW), (0.35, ICE), (1, ICEDK)]))
    return m.join(S), np.vstack(C)


def fircone(P, L, r, tilt=(0.1, 0.0)):
    """A cone hanging from P: five rounds of blunt scales, each round in the gaps of the last."""
    P = np.array(P, float); S, C = [ell(P + (0, 0, -L * 0.5), (r * 0.8, r * 0.8, L * 0.48), sub=2)], []
    C.append(np.tile(srgb(CONEDK), (len(S[0][0]), 1)))
    for i in range(4):
        z = -L * (0.12 + 0.225 * i); rr = r * (0.8, 1.06, 0.98, 0.62)[i]
        for j in range(5):
            a = 2 * math.pi * (j + 0.5 * (i % 2)) / 5; o = np.array([math.cos(a), math.sin(a), 0]); t = np.array([-o[1], o[0], 0])
            q = P + o * rr * 0.55 + (0, 0, z); V, F = hull([q + t * rr * 0.42, q - t * rr * 0.42, q + o * rr * 0.5 + t * rr * 0.3 + (0, 0, -L * 0.1), q + o * rr * 0.5 - t * rr * 0.3 + (0, 0, -L * 0.1), q + o * rr * 0.12 + (0, 0, -L * 0.2), q + o * rr * 0.6 + (0, 0, -L * 0.15)], merge=0)
            S.append((V, F)); C.append(np.tile(srgb(CONE), (len(V), 1)))
    return m.join(S), np.vstack(C)


# ==== wood =======================================================================================================================
def bark(P, F, C, size=0.005, ridge=RIDGE, groove=GROOVE, light=1.0):
    h, N = w.relief(P, F); h = h / size
    C = C * (1 + 0.1 * w.noise(P, 1.2, 1.0))[:, None]
    C = mix(C, ridge, smoothstep(0.1, 1.0, h) * 0.6 * light)
    return mix(C, groove, smoothstep(-0.05, -0.55, h) * 0.92)


def skin(k, S, name, bone, base=BARK, voxel=0.0095, size=0.005, share=None, smooth=2):
    """A limb of roots or stone as one skin of its own, so that it swings without a web."""
    P, F = w.whole(m.melt(k, S, voxel, smooth))
    m.tint(k, name, (P, F), bark(P, F, np.tile(srgb(base), (len(P), 1)), size=size), bone, share=share, surface="leaf")
    return P, F


def hand(wr, d, f, L, r, seed=1, thumb=1, curl=0.35):
    """A hand of four long jointed twigs and a thumb: from the wrist wr along d, its palm looking along f."""
    d, f = unit(*d), np.array(f, float); f = unit(*(f - d * (f @ d))); s = np.cross(d, f); wr = np.array(wr, float); rs = np.random.RandomState(seed)
    S = [m.loft([(wr - d * L * 0.12, r * 1.5, r * 1.3, r * 1.3), (wr + d * L * 0.1, r * 2.2, r * 1.3, r * 1.3), (wr + d * L * 0.34, r * 2.9, r * 1.1, r * 1.1)], f, side=s)]
    for i, (g, l) in enumerate(((-1.5, 0.82), (-0.5, 1.0), (0.5, 0.97), (1.5, 0.8))):
        b = wr + d * L * 0.3 + s * r * 1.45 * g; e = s * g * L * 0.075; l = l * L * 0.8; q = rs.uniform(-0.02, 0.02)
        S.append(tube([b, b + d * l * 0.3 + e * 0.8 - f * l * 0.09, b + d * l * 0.62 + e * (1.2 + q) + f * l * curl * 0.22, b + d * l * 0.88 + e * 1.2 + f * l * curl * 0.75], [r, r * 1.02, r * 0.86, r * 0.34], seg=9, per=4))
        S.append(ell(b + d * l * 0.31 + e * 0.8 - f * l * 0.09, (r * 1.2,) * 3, sub=2)); S.append(ell(b + d * l * 0.62 + e * 1.2 + f * l * curl * 0.22, (r * 1.02,) * 3, sub=2))
    b = wr + d * L * 0.12 + s * thumb * r * 1.9
    S.append(tube([b, b + s * thumb * L * 0.16 + d * L * 0.1 + f * L * 0.03, b + s * thumb * L * 0.2 + d * L * 0.32 + f * L * 0.09, b + s * thumb * L * 0.13 + d * L * 0.52 + f * L * 0.16], [r * 1.05, r * 1.05, r * 0.86, r * 0.34], seg=9, per=4))
    return S


# ==== the body ===================================================================================================================
HIP = {1: (0.135, 0.03, 0.53), -1: (-0.13, -0.01, 0.53)}
KNEE = {1: (0.255, 0.02, 0.34), -1: (-0.215, -0.12, 0.34)}
ANKLE = {1: (0.32, 0.105, 0.125), -1: (-0.245, -0.075, 0.125)}


def add_body(k):
    n = [0]
    def lay(S, tag, bone, colour=BARK):
        for s in S:
            k.add(f"{tag}{n[0]}", s, colour, bone, surface="leaf"); n[0] += 1
    lay(w.twine([(0, 0.02, 0.46), (0, 0.03, 0.62), (0, 0.04, 0.8), (0, 0.05, 1.0), (0, 0.05, 1.2)], (0.13, 0.145, 0.15, 0.13, 0.08), 11, (0.045, 0.045, 0.046, 0.04, 0.03), turns=0.16, core=1.0), "trunk", "body")
    lay([ell((0, 0.02, 0.92), (0.27, 0.17, 0.13))], "yoke", "body")
    for s, nm in ((1, "R"), (-1, "L")):
        h, q, a = (np.array(g[s]) for g in (HIP, KNEE, ANKLE))
        def tails(i, end, way, s=s):
            o = unit(way[0], way[1], 0); L = (0.2, 0.15, 0.22, 0.17, 0.2, 0.15, 0.19)[i % 7]
            if o[0] * s < -0.3: L *= 0.62
            if o[1] > 0.3: L *= 0.75
            b = np.array([-o[1], o[0], 0]) * 0.045 * (-1) ** i; e = np.array([end[0], end[1], 0])
            return [e + o * 0.055 + (0, 0, 0.082), e + o * L * 0.62 + b * 0.6 + (0, 0, 0.045), e + o * L + b + (0, 0, 0.016)], [0.05, 0.04, 0.014]
        lay(w.twine([h + (-0.03 * s, 0, 0.1), h, (h + q) / 2 + (0.014 * s, -0.012, 0), q, (q + a) / 2 + (0, 0.01, 0), a], (0.09, 0.108, 0.108, 0.094, 0.078, 0.084), 10, (0.034, 0.04, 0.04, 0.038, 0.036, 0.044), turns=0.32 * s, phase=0.5, n=23, tails=tails), f"leg{nm}", f"leg{nm}")
        c = q + (0.02 * s, -0.115, 0.015)
        lay([ell(c, (0.05, 0.035, 0.062)), ell(c + (0.0, -0.018, 0), (0.026, 0.026, 0.036))], f"leg{nm}knot", f"leg{nm}")
    # the shaded face behind the fringe, and the root of the beard
    k.add("facemass", ell((0, -0.17, 1.045), (0.185, 0.125, 0.145)), SHADE, "head", surface="leaf")
    for s in (1, -1):
        k.add(f"browridge{s}", tube([(0.15 * s, -0.2, 1.138), (0.08 * s, -0.262, 1.126), (0.012 * s, -0.286, 1.088)], [0.014, 0.02, 0.022]), "#2A3F36", "head", surface="leaf")
    k.add("nose", ell((0, -0.285, 1.02), (0.028, 0.03, 0.045)), "#2A3F36", "head", surface="leaf")


def add_fringe(k):
    """A short fringe of fir on the head itself, over the hollow of its face: when it nods, no bare brow comes out from under the crown."""
    def at(th, s):
        th, s = np.broadcast_arrays(np.asarray(th, float), np.asarray(s, float)); r = np.interp(s, [0, 0.4, 1, 1.3], [0.02, 0.13, 0.2, 0.215]); z = np.interp(s, [0, 0.4, 1, 1.3], [1.225, 1.205, 1.146, 1.106])
        return np.stack([np.sin(th) * r, -0.16 - np.cos(th) * r * 0.76, z], -1), np.stack([np.sin(th) * 0.7, -np.cos(th) * 0.7, np.full_like(r, 0.6)], -1)
    m.tint(k, "fringe", *fall(at, -2.1, 2.1, 15, lambda th: 1.0 + 0.3 * abs(math.sin(th)), 21, nv=6, deep=0.24, ribs=0.012, thick=0.01), "head", surface="leaf")


# the crown: where each fall lies. Height and radius down it, with the boughs' own envelopes
def cone(rows, squash=(1.0, 0.86, 0.74), wave=None):
    """at(th, s) for a fall whose rows are (s, radius, height); th 0 is the front, a quarter turn +X. squash: how deep it is
    to the sides, behind and before."""
    R = np.array(rows, float)
    def at(th, s):
        th, s = np.broadcast_arrays(np.asarray(th, float), np.asarray(s, float))
        r = np.interp(s, R[:, 0], R[:, 1]) + np.maximum(s - R[-1, 0], 0) * (R[-1, 1] - R[-2, 1]) / (R[-1, 0] - R[-2, 0])
        z = np.interp(s, R[:, 0], R[:, 2]) + np.maximum(s - R[-1, 0], 0) * (R[-1, 2] - R[-2, 2]) / (R[-1, 0] - R[-2, 0])
        if wave is not None:
            dr, dz = wave(th, s); r, z = r + dr, z + dz
        c = np.cos(th); sq = np.where(c > 0, squash[2], squash[1]); sq = squash[0] + (sq - squash[0]) * np.abs(c)
        P = np.stack([np.sin(th) * r * squash[0], -np.cos(th) * r * sq, z], -1)
        N = np.stack([np.sin(th) * 0.75, -np.cos(th) * 0.75, np.full_like(r, 0.66)], -1)
        return P, N
    return at


def bumps(th, places):
    """A sum of soft peaks round the crown: (where, how high, how wide), in degrees."""
    o = np.zeros_like(np.asarray(th, float))
    for a, h, b in places:
        d = (np.degrees(th) - a + 180) % 360 - 180
        o = o + h * np.clip(1 - np.abs(d) / b, 0, 1) ** 1.05
    return o


BOUGHS = {
    1: [(-84, 0.42, 46), (88, 0.42, 46), (28, 0.18, 30), (-32, 0.14, 26), (164, 0.32, 40)],
    2: [(-80, 0.44, 44), (78, 0.44, 46), (140, 0.3, 32), (-150, 0.34, 40), (18, 0.14, 24), (-34, 0.14, 20)],
    3: [(-82, 0.42, 42), (80, 0.42, 44), (138, 0.3, 32), (-138, 0.3, 34), (178, 0.26, 28)],
}


def add_crown(k):
    def lift(th, s):
        """The long boughs run out nearly level, their ends turned up a little; those before and behind hang."""
        side = bumps(th, [(88, 1, 62), (-88, 1, 62), (180, 0.6, 60), (132, 0.4, 40), (-132, 0.4, 40)])
        return 0.03 * side * np.maximum(s - 0.8, 0), 0.115 * side * np.maximum(s - 0.72, 0)
    A1 = cone([(0, 0.008, 1.745), (0.12, 0.032, 1.675), (0.5, 0.095, 1.545), (0.8, 0.165, 1.455), (1.0, 0.235, 1.405)], wave=lift)
    A2 = cone([(0, 0.07, 1.56), (0.35, 0.15, 1.42), (0.7, 0.25, 1.3), (1.0, 0.36, 1.225)], wave=lift)
    A3 = cone([(0, 0.12, 1.38), (0.35, 0.235, 1.21), (0.7, 0.36, 1.09), (1.0, 0.485, 1.025)], squash=(1.0, 0.82, 0.86), wave=lift)
    front = lambda th: smoothstep(62, 39, np.abs(np.degrees(th)))                                     # where the third fall parts over the face
    E1 = lambda th: 0.88 + bumps(th, BOUGHS[1]); E2 = lambda th: 0.86 + bumps(th, BOUGHS[2])
    E3 = lambda th: (0.86 + bumps(th, BOUGHS[3])) * (1 - 0.44 * front(th))
    pi = math.pi; n = [0]
    def lay(shape, C, bone="body", surface="leaf", tag="bough", share=None):
        m.tint(k, f"{tag}{n[0]}", shape, C, bone, surface=surface, share=share); n[0] += 1
    under = lambda E, g: (lambda T, S: smoothstep(g + 0.24, g, S / E(T)) * 0.85)
    for A, E, cnt, sd in ((A3, E3, 27, 3), (A2, E2, 21, 2), (A1, E1, 15, 1)):
        lay(*fall(A, -pi, pi, cnt, E, sd, closed=True, nv=9, shade=under(E, 0.58), deep=0.2, ribs=0.02))
        up = lambda th, s, A=A: (lambda q: (q[0] + q[1] * 0.024, q[1]))(A(th, s))
        if A is not A1:
            lay(*fall(up, -pi + 0.1, pi + 0.1, cnt - 6, lambda th, E=E: E(th) * 0.62, sd + 10, closed=True, nv=7, deep=0.24, ribs=0.02))
    # the skirt under the arms, open before the beard and the trunk; a last tuft behind between the legs
    A4 = cone([(0, 0.24, 0.95), (0.4, 0.31, 0.8), (0.8, 0.37, 0.65), (1.0, 0.43, 0.58)], squash=(1.0, 0.82, 0.8), wave=lift)
    E4 = lambda th: 0.8 + bumps(th, [(56, 0.3, 26), (92, 0.36, 26), (128, 0.2, 28), (-56, 0.34, 26), (-92, 0.3, 26), (-128, 0.24, 28), (180, 0.34, 34)])
    a0 = math.radians(33)
    lay(*fall(A4, a0, 2 * pi - a0, 21, lambda th: E4((th + pi) % (2 * pi) - pi), 4, nv=8, deep=0.24, ribs=0.026, shade=lambda T, S: smoothstep(0.75, 0.5, S) * 0.9))
    up4 = lambda th, s: (lambda q: (q[0] + q[1] * 0.022, q[1]))(A4(th, s))
    lay(*fall(up4, a0 + 0.06, 2 * pi - a0 - 0.06, 15, lambda th: 0.58 * E4((th + pi) % (2 * pi) - pi), 5, nv=7, deep=0.34, ribs=0.026))
    lay(*fall(cone([(0, 0.12, 0.62), (0.5, 0.17, 0.5), (1, 0.19, 0.38)]), pi - 1.15, pi + 1.15, 7, lambda th: 1 + 0.12 * math.sin(th * 5), 6, nv=6))
    # snow: the cap at the top run down its boughs, then heaps slid to the ends of the long ones
    th = np.linspace(-pi, pi, 44, endpoint=False); q = np.linspace(0, 1, 11)
    E = 0.5 + bumps(th, [(-98, 0.2, 34), (75, 0.52, 40), (14, 0.1, 24), (170, 0.3, 40), (-150, 0.16, 26)]) + 0.03 * np.sin(5 * th + 1)
    T, Q = np.repeat(th[:, None], 11, 1), E[:, None] * q[None]; P, N = A1(T, Q)
    G = P + N * (0.034 * np.sqrt(np.clip(1.02 - q ** 5, 0, 1)) - 0.004)[None, :, None]; G[:, 0] = (0.004, 0, 1.778)
    C = mix(np.tile(srgb(SNOW), (44 * 11, 1)), SNOWSH, np.tile(smoothstep(0.78, 0.97, q), 44)); lay(*shell(G, P - N * 0.004, C.reshape(G.shape), np.tile(srgb(SNOWDK), (44, 11, 1)), closed=True), surface="fur", tag="snow")
    R = math.radians
    for i, (A, a, s, da, ds, h) in enumerate(((A1, -84, 0.95, 22, 0.17, 0.022), (A1, -22, 0.78, 7, 0.1, 0.016),
                                              (A2, -78, 0.82, 34, 0.32, 0.03), (A2, 78, 0.86, 22, 0.25, 0.026), (A2, 150, 0.84, 33, 0.26, 0.032), (A2, -146, 0.8, 26, 0.22, 0.028),
                                              (A3, -80, 0.86, 30, 0.32, 0.034), (A3, 82, 0.9, 21, 0.24, 0.028), (A3, 138, 0.86, 27, 0.28, 0.034), (A3, -146, 0.86, 33, 0.27, 0.034),
                                              (A4, 62, 0.7, 15, 0.09, 0.024), (A4, 76, 0.98, 14, 0.07, 0.022), (A4, -60, 0.76, 11, 0.1, 0.022), (A4, 172, 0.8, 32, 0.1, 0.028), (A4, -118, 0.86, 14, 0.08, 0.022), (A4, 120, 0.92, 15, 0.08, 0.022))):
        up = lambda th, q, A=A: (lambda g: (g[0] + g[1] * 0.02, g[1]))(A(th, q))
        lay(*pad(up, R(a), s, R(da), ds, h, 30 + i), surface="fur", tag="snow")
    # ice under the ends of the boughs
    for i, (A, E, a, L, cnt) in enumerate(((A1, E1, -88, 0.075, 2), (A1, E1, 92, 0.075, 2), (A2, E2, -84, 0.12, 3), (A2, E2, 80, 0.11, 3), (A2, E2, 30, 0.12, 3), (A2, E2, 132, 0.1, 3), (A2, E2, -136, 0.1, 3), (A3, E3, -86, 0.13, 3), (A3, E3, 82, 0.13, 3),
                                           (A3, E3, 128, 0.12, 3), (A3, E3, -132, 0.13, 3), (A3, E3, 172, 0.12, 3), (A3, E3, 64, 0.12, 2), (A4, E4, 60, 0.12, 2), (A4, E4, 180, 0.13, 3), (A4, E4, -92, 0.12, 2), (A4, E4, 96, 0.1, 2))):
        P, N = A(R(a), E(np.array(R(a))) * 0.93); t = (math.cos(R(a)), math.sin(R(a)), 0)
        lay(*icicles(P - (0, 0, 0.008), L, 0.0135, 60 + i, cnt, 0.032, t), surface="shell", tag="ice")
    for i, (a, L) in enumerate(((45, 0.12), (92, 0.135), (-47, 0.115), (-88, 0.13), (150, 0.12))):
        P, N = A4(R(a), E4(np.array(R(a))) * 0.95); lay(*fircone(P + N * 0.012, L, 0.044), tag="cone")


# ==== the arms ====================================================================================================================
def add_arms(k):
    J = {1: [(0.27, -0.02, 0.93), (0.41, 0.01, 0.84), (0.54, 0.05, 0.71), (0.635, 0.0, 0.58), (0.675, -0.06, 0.465)],
         -1: [(-0.27, -0.03, 0.93), (-0.4, -0.05, 0.83), (-0.51, -0.07, 0.7), (-0.59, -0.17, 0.585), (-0.625, -0.26, 0.485)]}
    for s, nm in ((1, "R"), (-1, "L")):
        L = np.array(J[s]); el, wr = L[2], L[4]; d = unit(*(wr - L[3])) * 0.45 + np.array([0.02 * s, 0.05, -1.0]) * 0.7
        S = w.twine(L, (0.066, 0.064, 0.06, 0.05, 0.04), 8, (0.027, 0.027, 0.026, 0.024, 0.022), turns=0.4 * s, n=21)
        S.append(ell(el, (0.075, 0.07, 0.07)))
        S += hand(wr, d, (-0.55 * s, 0.35, 0), 0.38, 0.0265, seed=5 + s, thumb=-1, curl=0.5)
        if s > 0:
            S += w.bough(el + (0.02, 0.03, 0), (0.55, 0.42, 0.95), 0.27, 0.036, [(0.5, (-0.1, -0.1, 1), 0.42)], bend=(0.02, 0, 0.1))
        else:
            S += w.bough(el + (-0.02, 0.0, -0.02), (-1.0, -0.15, 0.12), 0.2, 0.026, [(0.6, (-0.6, -0.2, -0.6), 0.35)], bend=(0, 0, 0.05))
        skin(k, S, f"armskin{nm}", f"arm{nm}", voxel=0.012, size=0.0045)
        # a sleeve of fir laid over the forearm from above the elbow to the knuckles, its fringe hanging past both sides
        Q = spline([L[1] * 0.35 + L[2] * 0.65 + (0, 0, 0.02), L[2] + (0.012 * s, 0.01, 0.01), L[3] + (0.02 * s, 0, 0.02), L[4] + (0.02 * s, -0.01, 0.02), L[4] + d * 0.09 + (0.03 * s, -0.02, 0.01)], n=25)
        T, X, Y = frames(Q, face=(0.75 * s, -0.25, 0.62)); g = np.linspace(0, 1, 25); wide = np.interp(g, [0, 0.25, 0.7, 1], [0.085, 0.115, 0.115, 0.085])
        def on(a, q, lift=0.0):
            """a runs down the forearm (nought to one), q from its ridge out to one side or the other."""
            a, q = np.broadcast_arrays(np.asarray(a, float), np.asarray(q, float)); e = np.clip(a, 0, 1); I = lambda M: np.stack([np.interp(e, g, M[:, c]) for c in range(3)], -1)
            W = np.interp(e, g, wide); ph = q * 1.45; c, t, x, y = I(Q), I(T), I(X), I(Y)
            P = c + (x * np.sin(ph)[..., None] * 1.0 + y * np.cos(ph)[..., None] * 0.86) * W[..., None] + t * ((a - e) * 0.42 + np.abs(q) * 0.055)[..., None] + (y * -0.02 + np.array([0, 0, -0.05])) * (np.maximum(np.abs(q) - 0.9, 0) ** 1.0)[..., None]
            N = x * np.sin(ph)[..., None] + y * np.cos(ph)[..., None]
            return P + N * lift, N
        for side in (1, -1):
            f = lambda a, q, side=side: on(a, q * side)
            sh, C = fall(f, -0.02, 1.1, 10, lambda a: 1.02 + 0.24 * a, 70 + side + 2 * s, nv=8, deep=0.2, ribs=0.008, thick=0.012)
            m.tint(k, f"sleeve{nm}{side}", sh, C, f"arm{nm}", surface="leaf")
            f2 = lambda a, q, side=side: on(a, q * side, 0.016)
            sh, C = fall(f2, 0.02, 1.02, 8, lambda a: 0.62, 80 + side + 2 * s, nv=6, deep=0.22, ribs=0.006, thick=0.012)
            m.tint(k, f"sleeveup{nm}{side}", sh, C, f"arm{nm}", surface="leaf")
        for i, (a, q, da, dq, h) in enumerate(((0.36, 0.1, 0.4, 0.62, 0.045), (0.8, -0.12, 0.26, 0.5, 0.036), (0.62, 0.85, 0.1, 0.16, 0.018))):
            sh, C = pad(lambda x, y: on(x, y, 0.024), a, q * (1 if s > 0 else -1), da, dq, h, 90 + i + 5 * s, lobes=6)
            m.tint(k, f"armsnow{nm}{i}", sh, C, f"arm{nm}", surface="fur")
        for i, (a, q, l) in enumerate(((0.3, 1.1, 0.1), (0.75, 1.15, 0.13), (0.55, -1.1, 0.12), (1.0, 0.8, 0.12))):
            P, _ = on(np.array(a), np.array(q)); sh, C = icicles(P, l, 0.0125, 97 + i + 7 * s, 2, 0.03, (0, 1, 0)); m.tint(k, f"armice{nm}{i}", sh, C, f"arm{nm}", surface="shell")
        for i, (p, l) in enumerate(((el + np.array((0.16 * s if s > 0 else -0.14, 0.1 if s > 0 else -0.03, 0.2 if s > 0 else 0.0)), 0.13),)):
            sh, C = icicles(p, l, 0.0125, 113 + s, 2, 0.032, (1, 0.6, 0)); m.tint(k, f"twigice{nm}{i}", sh, C, f"arm{nm}", surface="shell")


# ==== the beard ====================================================================================================================
def add_beard(k):
    slack = lambda P: (lambda h: {"head": h, "body": 1 - h})(np.clip((P[:, 2] - 0.72) / 0.24, 0.1, 1))
    tones = [(0, SNOW), (0.35, "#CFE3EA"), (0.7, ICE), (1, ICEDK)]; rs = np.random.RandomState(77); i = 0
    for row, (cnt, y0, L0, r0, z0) in enumerate(((12, -0.225, 0.37, 0.036, 0.985), (9, -0.265, 0.45, 0.035, 0.965))):
        for j in range(cnt):
            u = (j - (cnt - 1) / 2) / ((cnt - 1) / 2); L = L0 * (1 - 0.42 * abs(u) ** 1.6) * rs.uniform(0.86, 1.1); x = u * (0.205 - 0.035 * row)
            a = np.array([x * 0.86, y0 + 0.09 * u * u, z0 + 0.03 * abs(u)])
            P = [a, a + (x * 0.12, -0.035, -L * 0.2), a + (x * 0.16, -0.035 + rs.uniform(-0.01, 0.01), -L * 0.55), a + (x * 0.05 + rs.uniform(-0.012, 0.012), -0.005, -L)]
            q = np.linspace(0, 1, 15); R = r0 * (1 - q) ** 0.62 * (1 + 0.1 * np.sin(q * 15 + j)) + 0.0015
            sh, f, b = m.tress(P, R, (x * 2, -1, 0), 0.62, seg=8, per=4)
            C = mix(ramp(f, tones), SNOWDK, smoothstep(0.55, 1.0, np.abs(b)) * 0.55)
            m.tint(k, f"beard{i}", sh, C, "head", share=slack, surface="fur"); i += 1
    # the moustache: two heavy wings of snow over the mouth, their ends hanging in points
    for s in (1, -1):
        for j, (x1, z1, r, y) in enumerate(((0.12, 0.915, 0.036, -0.318), (0.175, 0.87, 0.032, -0.28), (0.075, 0.925, 0.03, -0.335))):
            P = [(0.004 * s, -0.318, 1.0), (x1 * 0.45 * s, y - 0.012, 0.997), (x1 * 0.9 * s, y, 0.96), (x1 * 1.08 * s, y + 0.012, z1 - 0.03)]
            q = np.linspace(0, 1, 13); R = r * np.interp(q, [0, 0.35, 0.75, 1], [0.72, 1.05, 0.75, 0.05])
            sh, f, b = m.tress(P, R, (0.2 * s, -1, 0.2), 0.8, seg=10, per=4)
            m.tint(k, f"tache{s}{j}", sh, mix(ramp(f, [(0, SNOW), (0.6, SNOW), (1, ICE)]), SNOWSH, smoothstep(0.6, 1.0, np.abs(b)) * 0.6), "head", surface="fur")
    k.add("maw", outward(ell((0, -0.315, 0.927), (0.062, 0.02, 0.026), deform=lambda V: V * np.stack([1 + 0 * V[:, 0], 1 + 0 * V[:, 0], 1 + 0 * V[:, 0]], 1) - np.stack([0 * V[:, 0], 0 * V[:, 0], 0.9 * V[:, 0] ** 2], 1), sub=3)), "#16211F", "head", fuse=False)


# ==== eyes that are lamps ===========================================================================================================
def lights(k, places, half, outline, glow, light, lid, ink, cut=(0.1, 0.62), deep=0.02, core="#F2FEFF", up=(0, 0, 1.0), surface=None, rim=None, bone="head", stout=1.0, crack=None):
    """Eyes that give their own light: a bead of an outline (u outward, v up, in halves) set at each place (side, point, the
    way it looks), a paler heart in it; lids of the face's own colour close over them. cut: the slant of the lid when fierce. stout: how
    much thicker the line of a closed eye is; crack: the light that comes through it (none: a line of ink)."""
    P, F, _ = k.surfaces[surface or k.name]; tree = BVHTree.FromPolygons(P.tolist(), F); up = np.array(up)
    O = spline([(a, b, 0) for a, b in outline], n=26, closed=True)[:, :2]
    LINES = {"Shut": [[(-0.92, 0.1), (-0.45, -0.25), (0.1, -0.35), (0.55, -0.22), (0.95, 0.14)]], "Smile": [[(-0.9, -0.3), (-0.45, 0.2), (0.0, 0.36), (0.45, 0.2), (0.9, -0.3)]],
             "Squeeze": [[(0.8, 0.6), (0.1, 0.24), (-0.6, 0.0)], [(-0.6, 0.0), (0.1, -0.24), (0.8, -0.6)]]}
    E = []
    for s, p, n in places:
        n = unit(*n); h = tree.ray_cast(Vector(np.array(p) + n * 0.3), Vector(-n)); x = unit(*np.cross(up, n)); E.append((s, np.array(h[0]), n, x, np.cross(n, x)))
    def bead(q, n, x, y, s, g, O, z=0.0, thick=deep):
        R = np.array([q + (x * a * s * half[0] + y * b * half[1]) * e + n * (f * thick + z) for e, f in ((g, -0.6), (g, 0.25), (g * 0.62, 0.62)) for a, b in O])
        return w._lens(R, len(O), q + n * (thick * 0.72 + z), q - n * thick)
    def lay(state):
        o = O.copy()
        if state == "Fierce":
            o[:, 1] = np.minimum(o[:, 1], cut[0] - 0.1 + cut[1] * o[:, 0])
        for s, q, n, x, y in E:
            if rim is not None:
                k.add(f"rim{s}", bead(q, n, x, y, s, 1.24, o, z=-deep * 0.42), rim, bone, fuse=False)
            if state in ("Open", "Fierce"):
                k.add(f"light{s}", bead(q, n, x, y, s, 1.0, o), glow, bone, fuse=False, glow=light)
                c = q - x * s * half[0] * 0.12 - y * half[1] * 0.12
                k.add(f"heart{s}", bead(c, n, x, y, s, 0.5, o, z=deep * 0.42), core, bone, fuse=False, glow=core)
                continue
            k.add(f"lid{s}", bead(q, n, x, y, s, 1.04, O), lid, bone, fuse=False, surface="leaf")
            for i, L in enumerate(LINES[state]):
                k.add(f"crease{i}{s}", outward(tube([q + x * a * s * half[0] + y * b * half[1] + n * deep * (0.82 - 0.5 * (a * a + b * b)) for a, b in L], [half[0] * 0.045 * stout] + [half[0] * 0.085 * stout] * (len(L) - 2) + [half[0] * 0.045 * stout], seg=6, per=4)), ink, bone, fuse=False, glow=crack)
    k.eye_states(lay, surface=surface)


def bradonor(src, out):
    k = Kit(src, coat="leaf")
    add_body(k); add_crown(k); add_fringe(k); add_arms(k); add_beard(k)
    def wood(P, C):
        F = k.surfaces[k.name][1]; dark = C[:, 1] > C[:, 0] * 1.05
        S = bark(P, F, C, size=0.006)
        S[dark] = C[dark]
        return S
    m.build(k, wood, voxel=0.0122, smooth=2, band=0.008, wband=0.03)
    lights(k, [(s, (0.09 * s, -0.27, 1.088), (0.3 * s, -1, 0.05)) for s in (1, -1)], (0.073, 0.048), [(-0.95, -0.35), (-0.5, -0.8), (0.2, -0.85), (0.85, -0.3), (1.0, 0.35), (0.6, 0.72), (-0.2, 0.42), (-0.8, 0.02)], GLOW, LIGHT, "#33463C", "#B4F1FB", deep=0.022, stout=1.9, crack=LIGHT)
    k.export(out)


if __name__ == "__main__":
    bradonor(*args())
