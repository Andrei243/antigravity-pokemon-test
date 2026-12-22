# Mumapadura, the forest mother (Carpathia No. 10244), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mumapadura.py -- <the export's Mumapadura.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10244-Mumapadura.jpg) and its brief (CP-dex-6, "244.
# Mumapadura: the forest mother"): Muma Padurii, half tree and half old woman. A hunched crone made of twisted roots:
# every limb is a bundle of them wound round one another, the legs bent and set wide and running out over the ground;
# over her back a hump of arching bark grown with olive moss, brackets of fungus, ferns and a hollow with an owl in it;
# her old face thrust out low in front of it, long-nosed and heavy-browed, its eyes two pale lights in dark sockets,
# between two curtains of hanging moss that reach her knees. Her right arm hangs, bent back at an elbow that has thrown
# out a branch, its fingers long twigs; her left is stretched out before her on a crooked staff; behind that shoulder a
# bare bough hung with moss.
#
# She is laid out looking straight ahead and turned YAW degrees toward -X, her head back toward the front camera, so that
# both eyes show, as the picture has them: the staff then stands clear of her face in both of the game's views. The arms are skins of their own, so that they
# swing without webs. mumapaduratale.py takes Dress, YAW, HUMP, HUMPR, bark and bough from here (sibling).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, torus, axes, srgb, inside, smoothstep, unit, spline, frames, outward, sibling, args

m = sibling("murgila")                       # its tint, build, melt, join, Head and tress
Dress = sibling("maiastra").Dress            # a kit turned about the upright
ramp, mix = m.ramp, m.mix

BARK, GROOVE, RIDGE, FACE = "#6E5A45", "#33281C", "#93805F", "#8A7658"
MOSS, MOSSLT, MOSSDK = "#566030", "#7A8444", "#3C4424"
HAIR, HAIRLT, HAIRDK = "#7C805A", "#A3A67E", "#555A3C"
CAP, CAPDK, GILL = "#9A7F66", "#73523E", "#DCC8A8"
STAFF, OWL, OWLLT, HOLLOW = "#83694A", "#A3907C", "#E4D8C2", "#1C150E"
SOCKET, GLOW = "#241C14", "#C8FFE0"
LIGHT = "#9FF5CC"

YAW = 18.0
HUMP, HUMPR = np.array([0.0, 0.055, 0.835]), np.array([0.195, 0.2, 0.158])


# ==== roots ========================================================================================================================
def twine(line, ring, count, r, turns=0.4, phase=0.0, n=21, tails=None, core=0.9):
    """A limb as a bundle of roots: count strands wound turns times round a line, each ring from it and r thick (both at
    each of the line's points), over a core. tails(i, end, way): more points for strand i past the line's end."""
    P = spline(line, n=n); T, A, B = frames(P); t = np.linspace(0, 1, n)
    R = np.interp(t, np.linspace(0, 1, len(ring)), ring); rr = np.interp(t, np.linspace(0, 1, len(r)), r)
    S = [tube(P[::2], (R * core)[::2], seg=14, per=2)]
    for i in range(count):
        a = phase + 2 * math.pi * (i / count + turns * t) + 0.18 * np.sin(5 * t + i * 1.9)
        o = np.cos(a)[:, None] * A + np.sin(a)[:, None] * B
        L = list((P + o * R[:, None])[::2]); q = list((rr * (1 + 0.16 * np.sin(7 * t + 2.3 * i)))[::2])
        if tails:
            more, thin = tails(i, L[-1], o[-1]); L += more; q += thin
        S.append(tube(L, q, seg=9, per=3))
    return S


def relief(P, F, rounds=14):
    """How far each point of a skin stands over (or lies under) the same skin smoothed: its ridges and its grooves; and
    its normals."""
    F4 = [f if len(f) == 4 else list(f) + [f[-1]] for f in F]; Q = np.array([f[:4] for f in F4])
    e = np.vstack([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]]); e = e[e[:, 0] != e[:, 1]]; e = np.vstack([e, e[:, ::-1]])
    n = len(P); deg = np.maximum(np.bincount(e[:, 0], minlength=n), 1)
    S = P.copy()
    for _ in range(rounds):
        S = np.stack([np.bincount(e[:, 0], weights=S[e[:, 1], c], minlength=n) for c in range(3)], 1) / deg[:, None]
    fn = np.cross(P[Q[:, 2]] - P[Q[:, 0]], P[Q[:, 3]] - P[Q[:, 1]])
    N = np.stack([np.bincount(Q.ravel(), weights=np.repeat(fn[:, c], 4), minlength=n) for c in range(3)], 1)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    return ((P - S) * N).sum(1), N


def whole(shape):
    """Only the largest piece of a skin: no specks off its thin ends and no hollows shut inside it."""
    P, F = np.asarray(shape[0]), [list(f) for f in shape[1]]; g = np.arange(len(P))
    def root(i):
        while g[i] != i:
            g[i] = g[g[i]]; i = g[i]
        return i
    for f in F:
        a = root(f[0])
        for j in f[1:]:
            g[root(j)] = a
    r = np.array([root(i) for i in range(len(P))]); best = np.bincount(r).argmax()
    keep = np.flatnonzero(r == best); to = -np.ones(len(P), int); to[keep] = np.arange(len(keep))
    return outward((P[keep], [[int(to[j]) for j in f] for f in F if r[f[0]] == best]))


def noise(P, f=1.0, s=0.0):
    x, y, z = P[:, 0] * f, P[:, 1] * f, P[:, 2] * f
    return (np.sin(23 * x + 2.1 * np.sin(17 * z + s) + s) + np.sin(27 * z + 1.7 * np.sin(21 * y - s)) + np.sin(25 * y + 2.0 * np.sin(19 * x + 2 * s))) / 3


def bark(P, F, C, moss=None, size=0.004, light=1.0):
    """Bark's colours for a skin that has the colours C: its grooves dark, its ridges worn pale, moss where moss(P, N) says."""
    h, N = relief(P, F); h = h / size
    C = C * (1 + 0.1 * noise(P, 1.7, 1.0))[:, None]
    if moss is not None:
        w = np.clip(moss(P, N), 0, 1); g = 0.5 + 0.5 * noise(P, 3.1, 2.0)
        M = mix(mix(np.tile(srgb(MOSS), (len(P), 1)), MOSSLT, smoothstep(0.55, 0.85, g) * 0.75), MOSSDK, smoothstep(0.42, 0.2, g) * 0.7)
        C = C * (1 - w[:, None]) + M * w[:, None]
    else:
        w = np.zeros(len(P))
    C = mix(C, RIDGE, smoothstep(0.15, 1.0, h) * 0.55 * light * (1 - w * 0.8))
    return mix(C, GROOVE, smoothstep(-0.1, -0.85, h) * (0.85 - 0.35 * w))


def bough(P0, d, L, r, forks, bend=(0, 0, 0.3)):
    """A bare bough from P0 along d, crooked, with forks (where along it, which way, how long)."""
    P0, d, b = np.array(P0, float), unit(*d), np.array(bend, float)
    s = axes(d)[0]
    at = lambda t: P0 + d * L * t + b * L * t * t + s * L * 0.05 * math.sin(t * 7.0)
    S = [tube([at(t) for t in (0, 0.25, 0.5, 0.75, 1.0)], [r, r * 0.8, r * 0.64, r * 0.46, r * 0.26], seg=8, per=3)]
    for t, w, l in forks:
        w = unit(*w); q = at(t); rr = r * (0.75 - 0.5 * t)
        S.append(tube([q, q + w * L * l * 0.4 + s * L * 0.02, q + w * L * l * 0.75 + b * L * l * 0.1, q + w * L * l + b * L * l * 0.4], [rr, rr * 0.82, rr * 0.62, rr * 0.34], seg=7, per=3))
    return S


# ==== the body =====================================================================================================================
HIP = {1: (0.105, 0.075, 0.45), -1: (-0.11, 0.02, 0.45)}
KNEE = {1: (0.175, 0.06, 0.285), -1: (-0.165, -0.085, 0.285)}
ANKLE = {1: (0.185, 0.125, 0.12), -1: (-0.185, -0.05, 0.12)}


def add_body(d):
    n = [0]
    def lay(S, tag, bone, colour=BARK):
        for s in S:
            d.add(f"{tag}{n[0]}", s, colour, bone, surface="leaf"); n[0] += 1
    line = [(0, 0.045, 0.42), (0, 0.05, 0.52), (0, 0.005, 0.64), (0, -0.075, 0.74), (0, -0.17, 0.79)]
    lay(twine(line, (0.05, 0.088, 0.105, 0.105, 0.07), 11, (0.016, 0.028, 0.031, 0.031, 0.026), turns=0.3, core=0.95), "trunk", "body")
    d.add("shoulders", ell((0, -0.02, 0.745), (0.185, 0.115, 0.09)), BARK, "body", surface="leaf")
    d.add("hump", ell(HUMP, HUMPR, rot=(10, 0, 0)), BARK, "body", surface="leaf")
    # ridges of bark arching over the hump from her back to the nape
    S = []
    for i, psi in enumerate((-72, -50, -29, -9, 11, 31, 52, 74)):
        a = np.radians(np.linspace(-38, 176, 13)); p = np.radians(psi + 9 * np.sin(a * 2.3 + i * 1.7))
        u = np.stack([np.sin(p), np.cos(p) * np.cos(a), np.cos(p) * np.sin(a)], 1)
        L = HUMP + u * HUMPR * (0.985 + 0.02 * np.sin(a * 5 + i))[:, None]
        S.append(tube(L, 0.024 + 0.009 * np.sin(np.linspace(0.3, 2.8, 13)) + 0.004 * np.sin(a * 6 + i), seg=9, per=2))
    lay(S, "ridge", "body")
    # shoulders of root where the arms leave
    for s in (1, -1):
        lay([ell((0.165 * s, -0.04, 0.74), (0.062, 0.07, 0.07)), tube([(0.05 * s, 0.1, 0.86), (0.15 * s, 0.03, 0.83), (0.19 * s, -0.04, 0.75), (0.13 * s, -0.08, 0.64), (0.07 * s, -0.05, 0.54)], [0.03, 0.036, 0.036, 0.03, 0.022], seg=9, per=3),
             tube([(0.02 * s, -0.12, 0.8), (0.1 * s, -0.12, 0.74), (0.12 * s, -0.07, 0.62), (0.09 * s, 0.0, 0.5)], [0.026, 0.03, 0.028, 0.02], seg=9, per=3)], f"yoke{'R' if s > 0 else 'L'}", "body")
    # the legs: roots wound from the hip over a bent knee, running out over the ground
    for s, nm in ((1, "R"), (-1, "L")):
        h, k, a = (np.array(q[s]) for q in (HIP, KNEE, ANKLE))
        def tails(i, end, way, s=s):
            o = unit(way[0], way[1], 0); L = (0.135, 0.1, 0.15, 0.11, 0.14, 0.095, 0.125, 0.11)[i % 8]
            if o[0] * s < -0.35:
                L *= 0.62                                                                                         # shorter between her feet
            w = np.array([-o[1], o[0], 0]) * 0.03 * (-1) ** i
            q = np.array([end[0], end[1], 0])
            return [q + o * 0.032 + (0, 0, 0.062), q + o * L * 0.62 + w * 0.6 + (0, 0, 0.03), q + o * L + w + (0, 0, 0.015)], [0.034, 0.026, 0.012]
        lay(twine([h + (0, 0, 0.05), h, (h + k) / 2 + (0.012 * s, -0.012, 0), k, (k + a) / 2 + (0, 0.012, 0), a], (0.062, 0.076, 0.07, 0.064, 0.052, 0.056), 8, (0.03, 0.036, 0.034, 0.034, 0.03, 0.036), turns=0.5 * s, phase=0.4, n=23, tails=tails), f"leg{nm}", f"leg{nm}")
        lay([ell(k + (0.028 * s, -0.052, 0.0), (0.04, 0.034, 0.046)), torus(k + (0.036 * s, -0.076, 0.0), (0.35 * s, -1, 0.1), 0.024, 0.0085, seg=20, rseg=8)], f"leg{nm}knot", f"leg{nm}")
    # pads of moss heaped on the hump: over her far shoulder, down her back, at the nape
    rs = np.random.RandomState(244)
    for i, (x, y, z, r) in enumerate(((0.13, 0.13, 0.9, 0.062), (0.165, 0.07, 0.85, 0.056), (0.185, 0.115, 0.78, 0.05), (0.09, 0.2, 0.86, 0.058), (0.14, 0.185, 0.77, 0.05), (0.03, 0.225, 0.8, 0.05), (-0.13, 0.12, 0.905, 0.06), (-0.17, 0.05, 0.86, 0.055),
                                          (-0.08, 0.2, 0.86, 0.056), (-0.15, 0.17, 0.79, 0.05), (0.0, 0.17, 0.955, 0.05), (-0.055, 0.03, 0.985, 0.05), (0.19, 0.005, 0.79, 0.046), (-0.19, -0.02, 0.8, 0.046))):
        for q in range(4):
            o = rs.normal(size=3); o = o / np.linalg.norm(o) * r * 0.55
            d.add(f"moss{i}{q}", ell(np.array((x, y, z)) + o, np.array((1, 1, 0.8)) * r * rs.uniform(0.5, 0.72), sub=3), MOSS, "body", surface="fur")


def mossy(d):
    """Where moss has taken: whatever looks up on her back and shoulders, in patches on her legs and at the root of things."""
    def f(P, N):
        Q = d.back(P); z = P[:, 2]; n = noise(P, 0.85, 0.6)
        top = smoothstep(0.1, 0.5, N[:, 2] + 0.45 * n) * smoothstep(0.62, 0.74, z) * smoothstep(-0.2, -0.1, Q[:, 1])
        legs = smoothstep(0.45, 0.72, noise(P, 0.7, 3.1) + 0.3 * N[:, 2]) * smoothstep(0.5, 0.42, z)
        return np.maximum(top, legs * 0.9)
    return f


# ==== what has grown on her ==========================================================================================================
def skin_of(k, voxel):
    P, F = k._fuse(voxel, 3)
    return BVHTree.FromPolygons(P.tolist(), F)


def bracket(d, name, p, out, w, bone="body", tilt=0.1):
    """A bracket of fungus: a half round shelf standing out of the bark at p, ringed brown above with a pale lip and gills."""
    e = unit(out[0], out[1], tilt); s = unit(-e[1], e[0], 0); u = np.cross(e, s); u = u if u[2] > 0 else -u
    V, F = ell((0, 0, 0), (1, 1, 1), sub=3)
    x, y, z = V[:, 0], V[:, 1], V[:, 2]; r = np.hypot(x, y)
    wave = 1 + 0.07 * np.sin(3 * np.arctan2(y, x) + 1.7 * len(name)) + 0.035 * np.sin(8 * np.arctan2(y, x) + len(name))
    h = np.where(z > 0, 0.2 * z + 0.05 * (1 - r) * (z > 0), 0.085 * z)
    W = np.array(p) + np.outer(x * w * 0.5 * wave, s) + np.outer((y * 0.56 + 0.1) * w * wave, e) + np.outer(h * w * (1.25 - 0.45 * y) + 0.05 * w * r * r - 0.05 * w * y, u)
    C = ramp(r, [(0, CAPDK), (0.42, CAP), (0.55, "#86684F"), (0.72, "#AD927A"), (0.86, "#8E6A56"), (0.95, GILL), (1, GILL)])
    C[z < -0.12] = srgb("#C2AC8E")
    d.add(name, outward((W, F)), None, bone, tint=C, surface="shell")


def fern(d, name, p, way, L, face, bone="body"):
    """One frond: a rib that arches over, pairs of leaflets along it, longest a third of the way up."""
    p, w = np.array(p, float), unit(*way); f = np.array(face, float); f = unit(*(f - w * (f @ w))); s = np.cross(f, w)
    at = lambda t: p + w * L * t - np.array([0, 0, 1.0]) * L * 0.32 * t * t + s * 0.0
    S = [tube([at(t) for t in (0, 0.35, 0.7, 1.0)], [0.0065, 0.006, 0.0045, 0.001], seg=6, per=3)]
    for i in range(10):
        t = 0.12 + 0.84 * i / 9; T = unit(*(at(t + 0.02) - at(t))); l = L * 0.38 * math.sin(math.pi * (0.26 + 0.7 * t) ** 1.05) ** 0.9 + 0.008
        for g in (1, -1):
            e = unit(*(s * g + T * 0.5)); q = at(t)
            S.append(hull([q - T * 0.0075, q + T * 0.0075, q + e * l * 0.45 + T * 0.0078, q + e * l * 0.45 - T * 0.0072, q + e * l * 0.4 + f * 0.005, q + e * l * 0.4 - f * 0.005, q + e * l + T * 0.006], merge=0))
    d.add(name, m.join(S), "#5E7434" if len(name) % 2 else "#4C6229", bone, fuse=False, surface="leaf")


def hang(d, name, p, L, r, bone, tones, seed, sway=0.012, axis=(1, 0.3, 0), spread_=(0, 0)):
    """A beard of moss that hangs from p: a ragged tapering lock."""
    rs = np.random.RandomState(seed); n = 7; t = np.linspace(0, 1, n)
    P = np.array(p, float)[None] + np.stack([spread_[0] * t + sway * np.sin(t * 5 + seed), spread_[1] * t + sway * np.cos(t * 4 + 2 * seed), -L * t], 1)
    q = np.linspace(0, 1, 19); R = r * (1 - q) ** 0.6 * (1 + 0.3 * np.sin(q * 26 + seed) * (q > 0.12)) + 0.002
    shp, a, b = m.tress(P, R, axis, 0.5, seg=8, per=3)
    C = ramp(np.clip(a + rs.uniform(-0.1, 0.1), 0, 1), tones) * (1 - 0.22 * (np.abs(b) > 0.7))[:, None]
    d.add(name, shp, None, bone, tint=C, surface="fur")


HAIRS = [(0, HAIRLT), (0.35, HAIR), (0.75, HAIR), (1, HAIRDK)]


def owl(d, name, p, look, h):
    """A small owl sitting: tufts, a pale face with two dark round eyes, a barred breast."""
    p, e = np.array(p, float), unit(*look); s = unit(-e[1], e[0], 0); u = np.array([0, 0, 1.0])
    at = lambda a, b, c: p + (s * a + e * b + u * c) * h
    R = np.stack([s, e, u], 1)
    put = lambda c, r, sub=3: outward((ell((0, 0, 0), np.array(r) * h, sub=sub)[0] @ R.T + at(*c), ell((0, 0, 0), (1, 1, 1), sub=sub)[1]))
    S = [put((0, 0, 0.42), (0.36, 0.32, 0.44)), put((0, 0.04, 0.8), (0.38, 0.32, 0.28))]
    for g in (1, -1):
        S.append(hull([at(0.1 * g, 0.1, 0.98), at(0.34 * g, 0.05, 0.88), at(0.2 * g, -0.1, 0.94), at(0.22 * g, 0.22, 0.9), at(0.36 * g, 0.08, 1.26)], merge=0))
    d.add(f"{name}body", m.join(S), OWL, "body", fuse=False, surface="fur")
    d.add(f"{name}face", m.join([put((0.17 * g, 0.27, 0.8), (0.18, 0.1, 0.18), 2) for g in (1, -1)] + [put((0, 0.24, 0.4), (0.22, 0.12, 0.28), 2)]), OWLLT, "body", fuse=False, surface="fur")
    d.add(f"{name}eyes", m.join([put((0.17 * g, 0.36, 0.8), (0.095, 0.05, 0.095), 2) for g in (1, -1)]), "#2A1C10", "body", fuse=False)
    d.add(f"{name}bill", hull([at(0.06, 0.32, 0.76), at(-0.06, 0.32, 0.76), at(0, 0.42, 0.74), at(0, 0.36, 0.6)], merge=0), "#D8A24A", "body", fuse=False)





def add_growth(d, tree):
    M = d.back
    def on(p, way):
        """The skin met from outside on the way to a place, and how far to sink into it."""
        o = d.out(p); w = d.out(unit(*way)); h = tree.ray_cast(Vector(o + w * 0.5), Vector(-w))
        return M(np.array(h[0])) if h[0] is not None else np.array(p, float)
    for i, (p, w, size) in enumerate((((0.1, 0.13, 0.875), (0.8, 0.55, 0.2), 0.17), ((0.1, 0.1, 0.795), (0.95, 0.45, 0), 0.16), ((0.08, 0.13, 0.72), (0.75, 0.75, 0), 0.135), ((0.06, 0.0, 0.625), (1, -0.2, 0), 0.085), ((0.07, 0.02, 0.58), (1, 0.05, 0), 0.07),
                                      ((-0.06, 0.12, 0.9), (-0.75, 0.75, 0.3), 0.15), ((-0.1, 0.12, 0.81), (-0.7, 0.8, 0), 0.14), ((0.0, 0.12, 0.72), (-0.15, 1, 0), 0.15), ((0.02, 0.1, 0.66), (0.25, 1, 0), 0.11), ((-0.1, 0.05, 0.33), (-1, 0.4, 0), 0.08), ((0.15, 0.06, 0.36), (0.9, 0.5, 0), 0.085))):
        bracket(d, f"shelf{'x' * i}", on(p, w), w, size, bone="body" if p[2] > 0.5 else ("legR" if p[0] > 0 else "legL"))
    fc = (0.75, -0.65, 0.2)                                                       # toward the front camera, from her own side
    for i, (p, w, L) in enumerate((((0.09, 0.2, 0.93), (0.45, 0.75, 0.75), 0.2), ((0.05, 0.2, 0.95), (0.25, 0.55, 1.1), 0.21), ((0.0, 0.2, 0.95), (-0.15, 0.5, 1.1), 0.17), ((0.13, 0.17, 0.9), (0.85, 0.7, 0.3), 0.18), ((-0.12, 0.08, 0.95), (-0.55, 0.0, 1), 0.17), ((-0.15, 0.1, 0.92), (-0.9, 0.35, 0.7), 0.17), ((-0.09, 0.03, 0.97), (-0.2, -0.45, 1), 0.13))):
        fern(d, f"fern{'x' * i}", p, w, L, fc)
    # the hollow in the hump with its owl, on the side the front camera looks at, and a second owl behind her
    c = on(HOLE, HOLEN); n = unit(*HOLEN)
    owl(d, "owl", c - np.array(n) * 0.028 - (0, 0, 0.045), (0.75, -0.62, 0), 0.078)
    c2 = on((-0.02, 0.1, 0.94), (-0.35, 0.8, 0.5))
    owl(d, "owlet", c2 + (0, 0, -0.012), (-0.5, 0.85, 0), 0.068)
    # curling root hairs at the hump's edge and a strand or two of vine slung over her breast
    for i, (p, w) in enumerate((((0.17, 0.19, 0.72), (0.8, 0.7, 0.1)), ((0.12, 0.23, 0.68), (0.4, 1, -0.2)), ((-0.17, 0.17, 0.72), (-0.8, 0.7, 0.1)), ((0.19, 0.12, 0.7), (1, 0.3, -0.35)))):
        p, w = np.array(p), unit(*w); u = np.array([0, 0, 1.0])
        d.add(f"tendril{i}", outward(tube([p - w * 0.03, p + w * 0.045 - u * 0.012, p + w * 0.085 + u * 0.004, p + w * 0.11 + u * 0.035], [0.011, 0.008, 0.0055, 0.0015], seg=7, per=4)), BARK, "body", fuse=False, surface="leaf")
    for i, (a, b, c_) in enumerate((((0.17, -0.075, 0.8), (0.1, -0.17, 0.66), (0.02, -0.215, 0.74)), ((0.18, -0.06, 0.77), (0.125, -0.145, 0.59), (0.03, -0.19, 0.69)))):
        d.add(f"vine{i}", outward(tube([a, (np.array(a) + b) / 2 + (0.01, -0.012, -0.01), b, (np.array(b) + c_) / 2 + (0, -0.01, -0.015), c_], [0.0065] * 5, seg=7, per=5)), MOSSDK, "body", fuse=False, surface="leaf")
    # the bough behind her far shoulder, hung with moss
    S = bough((-0.15, -0.02, 0.84), (-0.72, -0.5, 0.42), 0.27, 0.03, [(0.42, (-0.1, -0.35, 1), 0.42), (0.68, (-1, 0.25, 0.35), 0.4), (0.8, (-0.35, -1, 0.1), 0.35)], bend=(0.05, -0.05, 0.28))
    P, F = m.join(S); d.add("bough", (P, F), BARK, "body", fuse=False, surface="leaf")
    for i, (t, L, r) in enumerate(((0.3, 0.1, 0.017), (0.42, 0.16, 0.02), (0.55, 0.13, 0.019), (0.67, 0.19, 0.02), (0.8, 0.12, 0.017), (0.92, 0.08, 0.012))):
        q = np.array((-0.15, -0.02, 0.84)) + np.array(unit(-0.72, -0.5, 0.42)) * 0.27 * t + np.array((0.05, -0.05, 0.28)) * 0.27 * t * t
        hang(d, f"beard{i}", q + (0, 0, 0.012), L, r, "body", [(0, MOSSLT), (0.3, "#6E7C3E"), (1, MOSSDK)], 11 + i, axis=(0.7, -0.6, 0), sway=0.006)


HOLE, HOLEN = (0.075, 0.02, 0.9), unit(0.75, -0.5, 0.55)


# ==== the arms =======================================================================================================================
def finger(pts, r):
    return tube(pts, [r, r * 0.95, r * 0.8, r * 0.62, r * 0.16][:len(pts)], seg=8, per=3)


def add_arms(d):
    k = d.k
    def skin(S, name, bone, base=BARK, voxel=0.0081):
        P, F = whole(m.melt(k, [(d.out(V), G) for V, G in S], voxel, 2))
        C = bark(P, F, np.tile(srgb(base), (len(P), 1)), moss=lambda P, N: smoothstep(0.45, 0.8, N[:, 2] + 0.5 * noise(P, 0.9, 1.4)) * smoothstep(0.5, 0.58, P[:, 2]) * 0.9)
        m.tint(k, name, (P, F), C, bone, surface="leaf")
    # the right arm hangs: down and back to the elbow, forward to a hand of long twigs before the thigh
    sh, el, wr = np.array((0.17, -0.035, 0.745)), np.array((0.275, 0.07, 0.6)), np.array((0.235, -0.175, 0.5))
    S = twine([sh, (sh + el) / 2 + (0.02, 0.0, 0.015), el, (el + wr) / 2 + (0.006, 0.0, 0.004), wr], (0.05, 0.044, 0.038, 0.034, 0.028), 6, (0.022, 0.021, 0.02, 0.018, 0.015), turns=0.7, n=21)
    S += [ell(el + (0.004, 0.012, -0.002), (0.05, 0.05, 0.048)), ell(wr + (-0.006, -0.03, -0.022), (0.034, 0.045, 0.038), rot=(35, 0, 0))]
    S += bough(el + (0.005, 0.02, 0.01), (0.25, 0.85, 0.4), 0.21, 0.026, [(0.35, (0.75, 0.6, 0.1), 0.42), (0.6, (-0.15, 0.55, 1), 0.38), (0.72, (0.5, 1, 0.0), 0.36)], bend=(0, 0, 0.2))
    for i, (dx, fy, fz, L) in enumerate(((0.036, -0.045, -0.03, 0.19), (0.012, -0.062, -0.035, 0.225), (-0.013, -0.06, -0.035, 0.215), (-0.036, -0.042, -0.03, 0.175))):
        b = wr + (dx * 0.8, fy, fz); s = dx * 1.15
        S.append(finger([b + (0, 0.025, 0.012), b + (s * 0.6, -0.034, -L * 0.22), b + (s * 1.2, -0.03, -L * 0.5), b + (s * 1.5, -0.002, -L * 0.8), b + (s * 1.45, 0.03, -L)], 0.0145))
    t = wr + (-0.03, -0.01, -0.012)
    S.append(finger([t, t + (-0.036, -0.03, -0.028), t + (-0.058, -0.05, -0.075), t + (-0.06, -0.05, -0.125)], 0.0145))
    skin(S, "armskinR", "armR")
    # the left arm reaches out to the staff
    sh, el, wr = np.array((-0.17, -0.05, 0.745)), np.array((-0.255, -0.135, 0.565)), np.array((-0.225, -0.315, 0.645))
    S = twine([sh, (sh + el) / 2 + (-0.018, 0.012, 0.005), el, (el + wr) / 2 + (0, -0.008, -0.012), wr], (0.05, 0.043, 0.038, 0.033, 0.027), 6, (0.022, 0.021, 0.02, 0.018, 0.015), turns=-0.7, n=21)
    S += [ell(el + (-0.004, 0.0, -0.014), (0.047, 0.05, 0.045)), ell(wr + (0.004, -0.03, 0.022), (0.036, 0.044, 0.03), rot=(-28, 0, 0))]
    S += bough(el + (0, 0.02, -0.012), (-0.3, 0.75, -0.45), 0.1, 0.018, [(0.5, (-0.7, 0.4, 0.1), 0.5)], bend=(0, 0, 0.1))
    top = wr + (0.004, -0.072, 0.012)
    for i, dx in enumerate((-0.042, -0.0145, 0.0145, 0.042)):
        b = wr + (dx * 0.7, -0.04, 0.028); lift = (0.006, 0.014, 0.014, 0.004)[i]
        S.append(finger([b + (0, 0.022, -0.004), b + (dx * 0.5, -0.028, 0.016 + lift), b + (dx * 0.65, -0.072, -0.002 + lift), b + (dx * 0.5, -0.08, -0.05), b + (dx * 0.3, -0.058, -0.092)], 0.0125))
    b = wr + (0.032, -0.022, 0.0); S.append(finger([b, b + (0.02, -0.03, -0.022), b + (0.012, -0.056, -0.05), b + (-0.014, -0.074, -0.066)], 0.0125))
    skin(S, "armskinL", "armL")
    foot = np.array((-0.165, -0.33, 0.012))
    P = [top + (0, 0, 0.018), top + (0.004, 0.004, -0.06), top * 0.74 + foot * 0.26 + (-0.022, 0.0, 0.0), top * 0.5 + foot * 0.5 + (0.016, -0.004, 0.01), top * 0.24 + foot * 0.76 + (-0.014, 0.0, 0.0), foot]
    S = [tube(P, [0.026, 0.021, 0.0225, 0.0205, 0.0215, 0.0195], seg=11, per=4), ell(P[2] + (-0.012, 0, 0.0), (0.024, 0.024, 0.026), sub=3), ell(P[3] + (0.013, 0, 0.004), (0.022, 0.022, 0.026), sub=3), tube([P[4], P[4] + (-0.03, 0.004, 0.026), P[4] + (-0.045, 0.006, 0.052)], [0.014, 0.01, 0.004], seg=8, per=3)]
    P, F = whole(m.melt(k, [(d.out(V), G) for V, G in S], 0.008, 2))
    m.tint(k, "staff", (P, F), bark(P, F, np.tile(srgb(STAFF), (len(P), 1)), size=0.003), "armL", surface="leaf")


# ==== the head =======================================================================================================================
HO = (0.0, -0.285, 0.765)


def add_head(d):
    """The old face, in a finer skin of its own, and the two curtains of moss that hang from its crown."""
    H = m.Head(d.out(HO), 5, YAW - 36, 1.14); k = d.k; n = [0]
    def lay(tag, S, colour=FACE):
        for s in S:
            k.add(f"{tag}{n[0]}", H.put(s), colour, "head", surface="leaf"); n[0] += 1
    lay("skull", [ell((0, 0.012, 0.03), (0.076, 0.085, 0.098)), ell((0, -0.02, -0.06), (0.056, 0.058, 0.062)), ell((0, -0.03, 0.06), (0.062, 0.05, 0.045))])
    lay("neck", [tube([(0, 0.13, -0.01), (0, 0.06, -0.01), (0, 0.0, -0.01)], [0.075, 0.066, 0.055])], BARK)
    for s in (1, -1):
        lay("brow", [tube([(0.078 * s, -0.03, 0.056), (0.05 * s, -0.076, 0.052), (0.014 * s, -0.096, 0.026)], [0.011, 0.0185, 0.017], seg=10, per=4)])
        lay("cheek", [ell((0.05 * s, -0.058, -0.02), (0.026, 0.028, 0.024)), tube([(0.02 * s, -0.09, -0.03), (0.042 * s, -0.08, -0.06), (0.04 * s, -0.062, -0.1)], [0.01, 0.0115, 0.008], seg=8, per=4),
                      tube([(0.066 * s, -0.045, -0.03), (0.064 * s, -0.04, -0.065), (0.05 * s, -0.035, -0.105)], [0.009, 0.0095, 0.007], seg=8, per=4)])
        lay("wing", [ell((0.02 * s, -0.106, -0.042), (0.015, 0.017, 0.014))])
        # wrinkles over the brow, arched, standing in ridges

    lay("nose", [tube([(0, -0.082, 0.03), (0, -0.11, 0.002), (0, -0.138, -0.034), (0, -0.134, -0.062)], [0.0125, 0.0145, 0.02, 0.0125], seg=12, per=5)])
    lay("lip", [tube([(0.036, -0.07, -0.083), (0.018, -0.09, -0.07), (0, -0.095, -0.067), (-0.018, -0.09, -0.07), (-0.036, -0.07, -0.083)], [0.0075, 0.0105, 0.0105, 0.0105, 0.0075], seg=8, per=4),
                tube([(0.028, -0.072, -0.1), (0, -0.088, -0.092), (-0.028, -0.072, -0.1)], [0.0075, 0.011, 0.0075], seg=8, per=4)])
    lay("chin", [ell((0, -0.06, -0.119), (0.034, 0.029, 0.025))])
    # her hair: from a parting on the crown over the temples, straight down past the breast, ragged at its ends
    fall = lambda p: H.at(*p)
    rs = np.random.RandomState(7); i = 0
    for s in (1, -1):
        for j, (x, y, L, r) in enumerate(((0.082, -0.034, 0.36, 0.015), (0.09, -0.014, 0.46, 0.021), (0.097, 0.008, 0.33, 0.023), (0.1, 0.03, 0.5, 0.024), (0.098, 0.054, 0.36, 0.024), (0.087, 0.08, 0.43, 0.026), (0.066, 0.1, 0.31, 0.027), (0.036, 0.113, 0.36, 0.028),
                                          (0.075, -0.046, 0.24, 0.0085), (0.106, 0.018, 0.27, 0.012), (0.106, 0.066, 0.3, 0.012))):
            L = L * (1.0 if s > 0 else 0.92) * (1 + 0.06 * math.sin(j * 2.7))
            a = [fall((0.006 * s, y * 0.45 - 0.01, 0.13)), fall((x * 0.6 * s, y * 0.8, 0.118)), fall((x * 0.97 * s, y, 0.066)), fall((x * 1.05 * s, y, 0.0))]
            e = a[-1]; q = rs.uniform(-0.012, 0.012, (4, 2))
            P = a + [e + (q[0, 0], q[0, 1], -L * 0.3), e + (q[1, 0], q[1, 1], -L * 0.56), e + (q[2, 0], q[2, 1], -L * 0.8), e + (q[3, 0], q[3, 1], -L)]
            t = np.linspace(0, 1, 30); R = r * np.interp(t, [0, 0.12, 0.36, 0.6, 0.85, 1], [0.7, 1.0, 1.05, 0.82, 0.46, 0.05]) * (1 + 0.3 * np.sin(t * 46 + 2 * j) * smoothstep(0.42, 0.6, t))
            shp, f, b = m.tress(P, R, H.way(s, -0.12 + 0.012 * j * (j < 8), 0.1) if j < 5 or j > 7 else H.way(0.5 * s, 1, 0.1), 0.42, seg=8, per=2)
            C = ramp(f, [(0, HAIR), (0.18, HAIRLT if j % 2 else HAIR), (0.55, HAIR if j % 2 else "#5F6A44"), (1, HAIRDK)]) * (1 - 0.28 * (np.abs(b) > 0.75))[:, None]
            m.tint(k, f"hair{i}", shp, C, "head", surface="fur"); i += 1
    k.add("scalp", outward(H.put(ell((0, 0.022, 0.05), (0.082, 0.088, 0.09)))), HAIRDK, "head", fuse=False, surface="fur")
    return H


def mumapadura(src, out):
    k = Kit(src, coat="leaf")
    d = Dress(k, YAW)
    add_body(d)
    # the owl's hollow: a ring of bark and what is cut out of it
    c = np.array(HOLE) + np.array(HOLEN) * 0.098
    tree = skin_of(k, 0.0095)
    h = tree.ray_cast(Vector(d.out(np.array(HOLE) + np.array(HOLEN) * 0.5)), Vector(-d.out(HOLEN))); c = d.back(np.array(h[0]))
    d.add("hollowring", torus(c - np.array(HOLEN) * 0.004, HOLEN, 0.056, 0.0175, seg=28, rseg=10), BARK, "body", surface="leaf")
    d.add("hollowcut", ell(c - np.array(HOLEN) * 0.012, (0.044, 0.044, 0.044)), HOLLOW, "body", carve=True)
    add_growth(d, tree)
    add_arms(d)
    def body(P, C):
        F = k.surfaces[k.name][1]
        w = smoothstep(0.02, 0.2, C[:, 1] * 2 - C[:, 0] - C[:, 2])                                   # what came in green is moss already
        S = bark(P, F, C, moss=mossy(d), size=0.0045)
        dark = C.max(1) < 0.02
        S[dark] = C[dark]
        return S
    m.build(k, body, voxel=0.0107, smooth=2, band=0.006, wband=0.04)
    H = add_head(d)
    def face(P, C):
        F = k.surfaces["face"][1]
        S = bark(P, F, C, size=0.0026, light=0.8)
        for s in (1, -1):
            S = mix(S, SOCKET, smoothstep(1.25, 0.8, np.linalg.norm((P - H.at(0.039 * s, -0.082, 0.012)) / (0.036, 0.036, 0.024), axis=1)) * 0.95)
        L = (P - H.o) @ H.M / H.s
        ax = np.abs(L[:, 0]); front = L[:, 1] < -0.03
        for j, (z, w) in enumerate(((0.082, 0.05), (0.098, 0.046), (0.114, 0.036))):                 # the furrows of her brow
            c = z + 0.006 * np.sin(ax * 90 + j) - 1.6 * ax ** 2
            S = mix(S, GROOVE, np.exp(-((L[:, 2] - c) / 0.0032) ** 2) * smoothstep(w, w * 0.7, ax) * front * 0.75)
        for x0, x1, z0, z1 in ((0.034, 0.05, -0.052, -0.115), (0.054, 0.066, -0.03, -0.1)):          # and of her cheeks
            u = np.clip((L[:, 2] - z0) / (z1 - z0), 0, 1); c = x0 + (x1 - x0) * u + 0.004 * np.sin(u * 5)
            S = mix(S, GROOVE, np.exp(-((ax - c) / 0.0032) ** 2) * ((L[:, 2] < z0) & (L[:, 2] > z1)) * front * 0.6)
        line = np.abs(L[:, 2] - (-0.081 - 5.0 * L[:, 0] ** 2)) < 0.0045
        return mix(S, SOCKET, (line & (np.abs(L[:, 0]) < 0.044) & (L[:, 1] < -0.045)) * 0.9)
    m.build(k, face, voxel=0.0064, smooth=2, band=0.004, wband=0.04, name="face")
    eyes(k, H)
    k.export(out)


def eyes(k, H):
    """Two pale lights in the sockets: lenses of their own light, lids of bark that close over them."""
    whole, k.name = k.name, "face"
    E = [(s, H.way(0.42 * s, -1, 0.02)) for s in (1, -1)]
    E = [(s, n, m.steady(k, H.at(0.039 * s, -0.08, 0.012), n, reach=0.0022)) for s, n in E]
    k.name = whole
    P, F, _ = k.surfaces["face"]; tree = BVHTree.FromPolygons(P.tolist(), F)
    half = (0.027, 0.0185); LID, INK = "#8E7A5A", "#1E160E"
    # how each closed state's line runs over the lid, from the nose out (u) and up (v), in the eye's own halves
    LINES = {"Shut": [[(-0.92, 0.12), (-0.45, -0.22), (0.1, -0.32), (0.55, -0.2), (0.95, 0.16)]], "Smile": [[(-0.9, -0.3), (-0.45, 0.2), (0.0, 0.36), (0.45, 0.2), (0.9, -0.3)]],
             "Squeeze": [[(0.8, 0.62), (0.1, 0.24), (-0.6, 0.0)], [(-0.6, 0.0), (0.1, -0.24), (0.8, -0.6)]]}
    def lay(state):
        for s, n, p in E:
            x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x); h = tree.ray_cast(Vector(p + n * 0.1), Vector(-n)); q = np.array(h[0]) + n * 0.004
            th = np.linspace(0, 2 * math.pi, 22, endpoint=False); u, v = np.cos(th), np.sin(th)
            if state == "Fierce":
                v = np.minimum(v, 0.07 + 0.4 * u * s)                                                   # the lid slants down to the nose
            R = np.array([q + x * a * half[0] * g + y * b * half[1] * g + n * z for g, z in ((1, -0.006), (0.96, 0.001), (0.6, 0.0052)) for a, b in zip(u, v)])
            bead = _lens(R, 22, q + n * 0.0065, q - n * 0.008)
            if state in ("Open", "Fierce"):
                k.add(f"light{s}", bead, GLOW, "head", fuse=False, glow=LIGHT)
                continue
            k.add(f"lid{s}", bead, LID, "head", fuse=False, surface="leaf")
            for i, L in enumerate(LINES[state]):
                P = [q + x * a * s * half[0] + y * b * half[1] + n * (0.0078 - 0.0072 * (a * a + b * b)) for a, b in L]
                k.add(f"crease{i}{s}", outward(tube(P, [0.0016] + [0.0026] * (len(P) - 2) + [0.0016], seg=6, per=4)), INK, "head", fuse=False)
    k.eye_states(lay, surface="face")


def _lens(R, n, front, back):
    """Rings of n points closed before and behind: a smooth bead."""
    V = np.array(list(R) + [front, back]); m_ = len(R) // n
    F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(m_ - 1) for j in range(n)]
    F += [[(m_ - 1) * n + j, (m_ - 1) * n + (j + 1) % n, m_ * n] for j in range(n)] + [[(j + 1) % n, j, m_ * n + 1] for j in range(n)]
    return outward((V, F))


if __name__ == "__main__":
    mumapadura(*args())
