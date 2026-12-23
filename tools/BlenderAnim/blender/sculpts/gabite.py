# Gabite (No. 444) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/gabite.py -- <the export's Gabite.glb> <out.glb>
# From its two pictures: a land shark half grown. A wedge of a head as long as two fifths of its height, carried forward and
# turned, with two blunt lobes like engines on its crown, a pale band round each; a dark almond of an eye under the brow; a
# red throat that widens down a deep belly and ends in teeth over pale lavender; thighs like eggs on short clawed feet; arms
# bent out with one great claw and a blade of fin at the elbow; a sickle on the back and a tail like a cone with its own.
# gabite(src, out, notch=True): the male's back fin is bitten out behind (gabitef.py builds hers whole). Garchomp grows
# from this script's helpers: loft, fin, claw, ringed, turned over by both(), and share().
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, inside, smoothstep, unit, spline, srgb, outward, args, sibling

g = sibling("glacirune"); ramp = g.ramp
eyes5 = sibling("pharaurum").eyes5
Place, follow = sibling("dialga").Place, sibling("dialga").follow

BLUE, BLUELT, BLUEDK, LINE = "#5890C2", "#6BA4D4", "#3F6E9C", "#26405F"
RED, REDDK, PALE, PALEDK = "#E4503B", "#BC3A2C", "#BDBFE2", "#9395BE"
WHITE = [(0, "#C4C6D0"), (0.3, "#E6E7EC"), (1, "#F1F2F4")]
INK, IRIS = "#1D2A38", "#F6DE34"


# ---- helpers ---------------------------------------------------------------------------------------------------------------
def loft(S, seg=36):
    """A closed body along y from stations (y, half width, bottom, height of its widest, top, squareness): a head, a jaw."""
    S = np.array(S, float); n = 4 * (len(S) - 1) + 1; t = np.linspace(0, len(S) - 1, n)
    Q = spline([(s[0], s[1], s[2]) for s in S], per=4); Q2 = spline([(s[3], s[4], s[5]) for s in S], per=4)
    a = np.linspace(0, 2 * math.pi, seg, endpoint=False); c, s = np.cos(a), np.sin(a); V = []
    for (y, w, lo), (mid, hi, e) in zip(Q, Q2):
        x = np.sign(c) * np.abs(c) ** (2 / e) * max(w, 1e-3); h = np.where(s > 0, hi - mid, mid - lo); z = mid + np.sign(s) * np.abs(s) ** (2 / e) * h
        V.append(np.stack([x, np.full(seg, y), z], 1))
    F = [[i * seg + j, i * seg + (j + 1) % seg, i * seg + seg + (j + 1) % seg, i * seg + seg + j] for i in range(n - 1) for j in range(seg)]
    F += [list(range(seg))[::-1], [(n - 1) * seg + j for j in range(seg)]]
    return outward((np.concatenate(V), F))


def fin(lead, trail, thick, per=4, across=6, bow=0.0):
    """A fleshy fin between a leading and a trailing edge of as many corners each, thick in front and keen behind; returns the
    shape and each point's place (along, across)."""
    f = lambda P: np.concatenate([np.array(P[i], float) + (np.array(P[i + 1], float) - np.array(P[i], float)) * np.linspace(0, 1, per, endpoint=False)[:, None] for i in range(len(P) - 1)] + [np.array(P[-1:], float)])
    A, B = f(lead), f(trail); n = len(A); w = np.linspace(0, 1, across); u = np.linspace(0, 1, n)
    G = A[:, None] + (B - A)[:, None] * w[None, :, None]
    N = np.cross(np.gradient(G, axis=0).sum(1), B - A); m = unit(*N[np.argmax(np.linalg.norm(N, axis=1))]); N = np.tile(m, (n, 1))
    h = thick / 2 * (np.interp(w, [0, 0.14, 0.4, 1], [0.35, 0.95, 1, 0.12]))[None] * np.interp(u, [0, 0.7, 1], [1, 0.75, 0.2])[:, None]
    G = G + N[:, None] * (bow * np.sin(np.pi * w))[None, :, None]
    R = np.concatenate([G + N[:, None] * h[..., None], (G - N[:, None] * h[..., None])[:, ::-1]], 1); k = 2 * across
    F = [[i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j] for i in range(n - 1) for j in range(k)] + [list(range(k))[::-1], [(n - 1) * k + j for j in range(k)]]
    return outward((R.reshape(-1, 3), F)), np.repeat(u, k), np.tile(np.concatenate([w, w[::-1]]), n)


def both(b, name, make, bone, sides=(1, -1), **kw):
    """A piece for each side: make(s) gives its shape (and tint) in the model's own places."""
    for s in sides:
        q = make(s); shape, t = q if isinstance(q[0], tuple) else (q, None)
        b.add(name + ("R" if s > 0 else "L"), shape, kw.get("colour"), bone.format(s="R" if s > 0 else "L"), tint=t, **{k: v for k, v in kw.items() if k != "colour"})


def over(P, s):
    return np.array(P, float) * (s, 1, 1)


def claw(P, r, stops=WHITE, seg=12, flat=1.0, across=(1, 0, 0)):
    """A horn along P, broad at its root and drawn to a point; flat squeezes it across a direction."""
    P = np.array(P, float); V, F = tube(P, np.array([0.86, 1.0, 0.62, 0.04][:len(P)] if len(P) == 4 else [1, 0.7, 0.05]) * r, seg=seg, per=5)
    L = spline(P, n=40); i = np.argmin(((V[:, None] - L[None]) ** 2).sum(2), axis=1)
    if flat != 1:
        a = unit(*across); V = V - np.outer(((V - L[i]) @ a) * (1 - flat), a)
    return outward((V, F)), ramp(i / 39, stops)


def ringed(b, tree, name, c, d, a0, a1, r, bone, colour=LINE, ref=(0, 0, 1.0), n=17, far=0.4):
    """A dark line round a limb: cast at the skin from its axis at c along d, from a0 to a1 degrees round from ref."""
    c, d = np.array(c, float), unit(*d); e = np.array(ref, float); e = unit(*(e - d * (e @ d))); f = np.cross(d, e); P = []
    for a in np.radians(np.linspace(a0, a1, n)):
        q = e * math.cos(a) + f * math.sin(a); h = tree.ray_cast(Vector(c), Vector(q), far)
        if h[0] is not None:
            P.append(np.array(h[0]) + q * r * -0.1)
    b.add(name, outward(tube(P, np.r_[0.0006, np.full(len(P) - 2, r), 0.0006], seg=6, per=2)), colour, bone, fuse=False)


def share(ob, frm, to, q):
    """Every point that hangs on the bone frm keeps q of that and gives the rest to another."""
    A, B = ob.vertex_groups[frm], ob.vertex_groups[to]
    for v in ob.data.vertices:
        w = {x.group: x.weight for x in v.groups}; a = w.get(A.index, 0)
        if a > 0:
            B.add([v.index], w.get(B.index, 0.0) + a * (1 - q), "REPLACE"); A.add([v.index], a * q, "REPLACE")


def skin_of(b, voxel=0.009):
    return b.skin(voxel, 4)


# ---- Gabite ----------------------------------------------------------------------------------------------------------------
HC = np.array([0.0, -0.10, 0.955])
YAW = -27


def add_body(b):
    A = lambda n, s, c=BLUE, bone="body", **kw: b.add(n, s, c, bone, **kw)
    A("belly", ell((0, -0.045, 0.37), (0.165, 0.165, 0.185), rot=(-12, 0, 0)))
    A("rump", ell((0, 0.055, 0.35), (0.16, 0.15, 0.15)))
    A("chest", ell((0, -0.025, 0.62), (0.126, 0.108, 0.16), rot=(6, 0, 0)))
    A("waist", tube([(0, -0.035, 0.42), (0, -0.032, 0.52), (0, -0.025, 0.62)], [0.158, 0.138, 0.115], seg=28))
    A("yoke", ell((0, 0.0, 0.7), (0.145, 0.082, 0.065)))
    A("neck", tube([(0, -0.02, 0.66), (0, -0.045, 0.77), (0, -0.075, 0.87)], [0.1, 0.085, 0.088], seg=24), bone="head")
    A("tail", tube(TAIL, [0.135, 0.118, 0.085, 0.045, 0.004], seg=24), bone="tail")
    A("thigh", ell((0.176, -0.005, 0.335), (0.116, 0.146, 0.172), rot=(14, -10, 0)), bone="leg{s}", mirror=True)
    for s, x, y, w in FEET:
        t = "R" if s > 0 else "L"; q = math.radians(w); d = np.array([math.sin(q), -math.cos(q), 0]); o = np.array([x, y, 0])
        A("shin" + t, tube([over((0.18, -0.02, 0.24), s), o + (0, 0, 0.14), o + d * 0.012 + (0, 0, 0.075)], [0.09, 0.056, 0.058], seg=20), bone="leg" + t)
        V, F = ell((0, 0, 0), (0.079, 0.1, 0.05)); V[:, 2] = np.maximum(V[:, 2], -0.04); m = np.array([[math.cos(q), math.sin(q), 0], [-math.sin(q), math.cos(q), 0], [0, 0, 1]])
        A("foot" + t, (V @ m + o + d * 0.062 + (0, 0, 0.042), F), bone="leg" + t)


TAIL = [(0.0, 0.1, 0.36), (0.05, 0.225, 0.335), (0.115, 0.355, 0.335), (0.19, 0.5, 0.355), (0.255, 0.635, 0.385)]
FEET = ((1, 0.19, 0.035, 14), (-1, -0.185, -0.02, -16))


def paint_body(b):
    """The red of throat and belly by its angle round the trunk, the teeth it ends in, the lavender under them."""
    yc = lambda z: np.interp(z, [0.3, 0.45, 0.62, 0.77, 0.87], [-0.03, -0.03, -0.03, -0.045, -0.075])
    ang = lambda P: np.arctan2(P[:, 0], -(P[:, 1] - yc(P[:, 2])))
    reach = lambda z: np.interp(z, [0.3, 0.38, 0.48, 0.58, 0.68, 0.78, 0.9], [1.14, 1.12, 1.02, 0.88, 0.74, 0.7, 0.74])
    trunk = ["belly", "chest", "yoke", "neck", "rump", "waist"]
    b.paint(lambda P: 0.5 * smoothstep(0.02, 0.12, P[:, 1] - 0.4 * np.clip(P[:, 2] - 0.5, 0, 1)) * (P[:, 2] > 0.2), BLUEDK)
    b.paint(lambda P: 0.6 * inside(P[:, 2] - 0.075, 0.03), BLUEDK, on=["foot", "shin"])
    b.paint(lambda P: 0.5 * np.exp(-((np.abs(P[:, 0]) - 0.2) / 0.06) ** 2 - ((P[:, 2] - 0.4) / 0.08) ** 2) * (P[:, 1] < -0.02), BLUELT, on=["thigh"])
    # lavender: under the red, between the thighs and on beneath the tail
    b.paint(lambda P: inside(np.abs(ang(P)) - 1.15, 0.03) * inside(P[:, 2] - 0.42, 0.004) * (P[:, 1] < 0.02), PALE, on=["belly", "rump"])
    b.paint(lambda P: inside(P[:, 2] - np.interp(P[:, 1], [0, 0.1, 0.3, 0.45, 0.55], [0.27, 0.262, 0.275, 0.318, 0.35]), 0.0065) * (P[:, 1] > 0.0), PALE, on=["belly", "rump", "tail"])
    b.paint(lambda P: 0.7 * inside(P[:, 2] - 0.24, 0.03), PALEDK, on=["belly", "rump", "tail"])
    def red(P):
        a = ang(P); z = P[:, 2]; low = np.interp(a, [-1.2, -0.62, -0.45, -0.3, 0.12, 1.1], [0.345, 0.315, 0.32, 0.405, 0.31, 0.368])
        return inside((np.abs(a) - reach(z)) * 0.12, 0.0065) * inside(low - z, 0.003) * inside(z - 0.93, 0.004)
    b.paint(red, RED, on=trunk)
    b.paint(lambda P: 0.45 * red(P) * np.maximum(smoothstep(0.42, 0.32, P[:, 2]), smoothstep(0.79, 0.86, P[:, 2])), REDDK, on=trunk)


# the head in its own measures: y back, z up about HC. Its upper half, its jaw, the mouth's line between
UPPER = [(-0.292, 0.012, -0.124, -0.115, -0.104, 2.0), (-0.265, 0.05, -0.128, -0.108, -0.062, 2.2), (-0.2, 0.083, -0.124, -0.085, 0.012, 2.3), (-0.12, 0.112, -0.113, -0.05, 0.09, 2.3), (-0.03, 0.128, -0.11, -0.02, 0.139, 2.2), (0.06, 0.115, -0.11, -0.01, 0.138, 2.1), (0.12, 0.066, -0.07, 0.0, 0.09, 2.0)]
LOWER = [(-0.262, 0.012, -0.135, -0.128, -0.12, 2.0), (-0.23, 0.05, -0.156, -0.134, -0.1, 2.2), (-0.15, 0.084, -0.17, -0.13, -0.09, 2.3), (-0.06, 0.1, -0.168, -0.12, -0.08, 2.3), (0.02, 0.085, -0.15, -0.11, -0.06, 2.2)]
MOUTH = lambda y: np.interp(y, [-0.3, -0.2, -0.05, 0.03], [-0.128, -0.12, -0.1, -0.096])
LOBE = np.array([(0.132, -0.105, 0.055), (0.15, -0.03, 0.074), (0.166, 0.045, 0.098), (0.18, 0.108, 0.122)])


def head(b):
    return Place(b, HC, yaw=YAW, pitch=0)


def add_head(b):
    h = head(b); M = h.M; loc = lambda P: (P - HC) @ M
    h.add("upper", loft(UPPER), BLUE); h.add("lower", loft(LOWER), RED, bone="jaw")
    h.add("cheek", ell((0.07, -0.02, -0.075), (0.052, 0.095, 0.06)), BLUE, both=True)
    h.add("brow", tube([(0.088, -0.188, -0.022), (0.108, -0.13, 0.014), (0.128, -0.07, 0.035)], [0.012, 0.018, 0.016]), BLUE, both=True)
    h.add("lobe", tube(LOBE, [0.066, 0.086, 0.086, 0.066], seg=24, per=6), BLUE, both=True)
    ax = unit(*(LOBE[-1] - LOBE[0])); mid = LOBE.mean(0)
    def band(P):
        q = loc(P); q = np.c_[np.abs(q[:, 0]), q[:, 1:]]; t = (q - mid) @ ax; r = np.linalg.norm(q - mid - np.outer(t, ax), axis=1)
        return inside(np.abs(t - 0.03) - 0.038, 0.004) * (r < 0.11)
    b.paint(lambda P: 0.55 * smoothstep(0.02, 0.1, loc(P)[:, 2]) * (loc(P)[:, 1] < 0.03), BLUELT, on=["upper"])
    b.paint(band, PALE, on=["lobe"])
    b.paint(lambda P: 0.35 * band(P) * smoothstep(0.06, -0.02, loc(P)[:, 2] - 0.09), PALEDK, on=["lobe"])
    # the mouth: red below its line, blue above; its corner turned up behind
    b.paint(lambda P: inside(loc(P)[:, 2] - MOUTH(loc(P)[:, 1]), 0.0022) * (loc(P)[:, 1] < 0.022) * (P[:, 2] > 0.79) * (np.linalg.norm(loc(P)[:, :2] / (0.13, 0.31), axis=1) < 1.05), RED, on=["lower", "upper", "neck", "cheek"])
    b.paint(lambda P: inside(MOUTH(loc(P)[:, 1]) - loc(P)[:, 2], 0.0022) * (loc(P)[:, 1] < 0.03), BLUE, on=["lower", "upper", "neck", "cheek"])
    return h, loc


def add_teeth(b, h, tree):
    for i, (y, L) in enumerate(((-0.112, 0.04), (-0.07, 0.034))):
        for s in (1, -1):
            o = h.at((0.3 * s, y, MOUTH(y) - 0.004)); q = tree.ray_cast(Vector(o), Vector(h.way((-s, 0, 0))))
            if q[0] is None:
                continue
            p = np.array(q[0]) - h.way((-s, 0, 0)) * 0.002; d = h.way((0.12 * s, -0.12, -1)); f = h.way((0, 1, 0))
            V, F = hull([p + f * 0.0165 + (0, 0, 0.008), p - f * 0.0165 + (0, 0, 0.008), p + h.way((s, 0, 0)) * 0.012 + (0, 0, 0.008), p - h.way((s, 0, 0)) * 0.012 + (0, 0, 0.008), p + d * L])
            b.add(f"fang{i}{s}", (V, F), "#EDEEF2", "head", fuse=False, surface="shell")


def add_fins(b, notch=True):
    """The sickle on the back and the tail's: each leans out toward +X, so that neither of the game's cameras has it edge-on."""
    ex = unit(0.56, 0.83, 0); o = np.array([0.0, 0.03, 0]); at = lambda r, z: o + ex * r + (0, 0, z)
    lead = [at(0.0, 0.8), at(0.05, 0.875), at(0.13, 0.96), at(0.205, 1.02), at(0.3, 1.075)]
    trail = [at(0.13, 0.57), at(0.205, 0.665), at(0.225 if not notch else 0.228, 0.725), at(0.255, 0.83), at(0.3, 1.075)]
    lead = spline(lead, per=2).tolist(); trail = [np.array(p) for p in trail]; trail = np.concatenate([[p, (p + q) / 2] for p, q in zip(trail, trail[1:])] + [trail[-1:]]).tolist()
    if notch:
        lead = [at(0.0, 0.8), at(0.03, 0.845), at(0.07, 0.897), at(0.0755, 0.904), at(0.186, 1.01), at(0.3, 1.075)]
        trail = [at(0.12, 0.57), at(0.232, 0.7), at(0.185, 0.795), at(0.258, 0.797), at(0.281, 0.94), at(0.3, 1.075)]
    (V, F), u, w = fin(lead, trail, 0.05); b.add("dorsal", (V, F), None, "body", tint=ramp(w, [(0, BLUELT), (0.25, BLUE), (1, "#4A7FB0")]), fuse=False, surface="scales")
    q = np.array(TAIL[2]) + (0, 0, 0.055); e = unit(0.5, 0.87, 0); k = lambda r, z: q + e * r + (0, 0, z)
    (V, F), u, w = fin([k(0.0, -0.01), k(0.055, 0.06), k(0.135, 0.125)], [k(0.15, -0.035), k(0.145, 0.03), k(0.135, 0.125)], 0.04)
    b.add("tailfin", (V, F), None, "tail", tint=ramp(w, [(0, BLUELT), (0.3, BLUE), (1, "#4A7FB0")]), fuse=False, surface="scales")


def add_lines(b, tree):
    for i, z in enumerate((0.775, 0.805, 0.835)):
        ringed(b, tree, f"neck{i}", (0, np.interp(z, [0.77, 0.87], [-0.045, -0.075]), z), (0, -0.2, 1), 68, 250, 0.0033, "head", ref=(0, -1, 0), n=25)
    for i, j in enumerate((0.33, 0.42, 0.51)):
        L = spline(TAIL, n=101); p = L[int(j * 100)]; d = L[int(j * 100) + 2] - L[int(j * 100) - 2]; ringed(b, tree, f"tail{i}", p, d, -112, 112, 0.0033, "tail", n=25)


def spur(o, d, up, L, w, t=0.016):
    """A bone plate on the thigh: a flat hooked blade, one edge straight."""
    o, d = np.array(o, float), unit(*d); u = np.array(up, float); u = unit(*(u - d * (u @ d))); n = np.cross(d, u)
    P = [o - u * w * 0.5 - d * 0.02, o + u * w * 0.5 - d * 0.02, o + u * w * 0.62 + d * L * 0.25, o - u * w * 0.3 + d * L * 0.3]
    return hull([p + n * t * k for p in P for k in (1, -1)] + [o + u * w * 0.75 + d * L])


def add_claws(b):
    for s, x, y, w in FEET:
        t = "R" if s > 0 else "L"
        for i, a in enumerate((-27, 0, 27)):
            q = math.radians(w + a); d = np.array([math.sin(q), -math.cos(q), 0]); q0 = math.radians(w); p = np.array([x, y, 0]) + np.array([math.sin(q0), -math.cos(q0), 0]) * 0.062 + d * np.array([0.079, 0.1, 0])[1] * (0.86 if a else 0.93)
            sh, c = claw([p + (0, 0, 0.04) - d * 0.02, p + d * 0.018 + (0, 0, 0.043), p + d * 0.05 + (0, 0, 0.03), p + d * 0.078 + (0, 0, 0.004)], 0.0235)
            b.add(f"toe{t}{i}", sh, None, "leg" + t, tint=c, fuse=False, surface="shell")
    both(b, "spurA", lambda s: tuple([over(V, s), F] if s > 0 else [over(V, s), [f[::-1] for f in F]] for V, F in [spur((0.238, -0.095, 0.415), (0.62, -0.38, 0.72), (0.25, -0.5, 0.8), 0.14, 0.078)])[0], "leg{s}", colour="#F0F0F3", fuse=False, surface="shell")
    both(b, "spurB", lambda s: tuple([over(V, s), F] if s > 0 else [over(V, s), [f[::-1] for f in F]] for V, F in [spur((0.262, -0.095, 0.33), (0.75, -0.42, 0.42), (0.25, -0.5, 0.8), 0.085, 0.055)])[0], "leg{s}", colour="#E4E5EB", fuse=False, surface="shell")


#        shoulder, elbow, wrist, claw's middle and point, the fin's point
ARMS = {1: [(0.128, 0.0, 0.725), (0.262, 0.075, 0.665), (0.232, -0.13, 0.565), (0.212, -0.2, 0.52), (0.196, -0.205, 0.41), (0.355, 0.175, 0.455)],
        -1: [(-0.128, 0.0, 0.725), (-0.268, -0.005, 0.675), (-0.305, -0.17, 0.555), (-0.31, -0.235, 0.5), (-0.302, -0.235, 0.39), (-0.43, 0.02, 0.475)]}


def add_arms(b):
    for s, P in ARMS.items():
        t = "R" if s > 0 else "L"; S, E, W, C, D, T = [np.array(p, float) for p in P]; f = unit(*(W - E))
        b.add("arm" + t, tube([S * (0.5, 1, 1) - (0, 0, 0.012), S, (S + E) / 2 + (0, 0, 0.006), E], [0.05, 0.056, 0.043, 0.041], seg=18), BLUE, "arm" + t)
        b.add("fore" + t, tube([E, (E + W) / 2 + (0, 0, 0.004), W, W + f * 0.03 - (0, 0, 0.006)], [0.044, 0.041, 0.04, 0.036], seg=18), BLUE, "arm" + t)
        sh, c = claw([W + f * 0.012 + (0, 0, 0.012), W + f * 0.05 + (0, 0, 0.0), C - (0, 0, 0.02), D], 0.034, flat=0.72, across=(1, 0.2, 0)); b.add("claw" + t, sh, None, "arm" + t, tint=c, fuse=False, surface="shell")
        dn = np.array([0, 0, -0.018]); (V, F), u, w = fin([E - f * 0.03 + (0, 0, 0.012), E + (T - E) * 0.5 + (0, 0, 0.012), T], [W - f * 0.01 + dn, W + (T - W) * 0.52 + (0, 0, -0.012), T + (0.001, 0.001, -0.004)], 0.04, per=6)
        b.add("elbowfin" + t, (V, F), None, "arm" + t, tint=ramp(w, [(0, BLUELT), (0.4, BLUE), (1, "#4A7FB0")]), fuse=False, surface="scales")


EYE = [(-1.05, -0.72), (-0.5, 0.05), (0.1, 0.72), (0.42, 1.0), (0.8, 0.66), (1.0, 0.2), (0.75, -0.4), (0.25, -0.86), (-0.35, -0.95)]


def look(u, v):
    c = np.tile(srgb(INK), (len(u), 1)); d = np.hypot((u - 0.2) / 0.42, (v - 0.3) / 0.76)
    c[d < 1] = srgb(IRIS); c[np.hypot((u - 0.2) / 0.18, (v - 0.42) / 0.36) < 1] = srgb("#0D1218"); c[np.hypot((u - 0.05) / 0.075, (v - 0.5) / 0.13) < 1] = srgb("#FFFBE0")
    return c


def gabite(src, out, notch=True):
    k = Kit(src, coat="scales"); b = g.Bird(k)
    add_body(b); paint_body(b); h, loc = add_head(b); tree = skin_of(b)
    add_teeth(b, h, tree); add_lines(b, tree); add_fins(b, notch); add_claws(b)
    ob = follow(k, lambda: b.build(voxel=0.0086, smooth=4, band=0.006, wband=0.032), ("spur", "neck", "tail")); share(ob, "jaw", "head", 0.3)
    P = [h.at((0.1 * s, -0.142, -0.036)) for s in (1, -1)]; N = [h.way((0.9 * s, -0.5, 0.08)) for s in (1, -1)]
    eyes5(b, k.name, list(zip(P, N)), (0.056, 0.036), EYE, look, BLUE, INK, cut=(0.14, 0.62), shut=0.86, lw=0.2)
    add_arms(b); ob = b.build(voxel=0.0086, smooth=4, band=0.006, wband=0.03, name="arms"); share(ob, "armR", "body", 0.6); share(ob, "armL", "body", 0.6)
    k.export(out)


if __name__ == "__main__":
    gabite(*args())
