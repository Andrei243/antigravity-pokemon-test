# Somnarna (No. 2518 of our own, grown from Musharna) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/somnarna.py -- <the export's Somnarna.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2518-Somnarna.jpg): Musharna woken and grown into a great round
# dream-tapir on four stub legs: rose above and lilac below, with Munna's flowers on its flanks, a short drooping trunk,
# lobed ears, eyes half open and full of light, a broad band of night sky with stars and moons right across its back; and
# the smoke of its brow grown into a loose ring that drifts round its whole body, low under the trunk, high behind, a thin
# thread between a few scalloped billows, with curls, stars and bubbles in it. Everything is measured in the model's own height.
# `Face` (an eye's place on a fused surface) and `eye` (an eye of exact, stacked pieces in the five states) are used by
# the other scripts of its lot through sibling("somnarna").
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, sheet, srgb, unit, spline, smoothstep, inside, outward, scroll, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
cutout = sibling("totemsight").cutout
caster = sibling("cerberhound").caster
states = sibling("raitenko").states

# the head is paler than the body, the feet deeper, the cloud stronger: parts that part in the shiny, each in a tint of its own
HEAD, HEADLOW, EAR, LOBE = "#F6BEDD", "#EDB4DE", "#F0B8E0", "#E0AAE8"
BODY, LILAC, DEEP, FOOT, FLOWER, NAIL = "#E6A2C8", "#C9A0DC", "#BE90CE", "#A97CC8", "#D97BB0", "#F6D8E2"
LINE, LIGHT, LIGHT2, STAR = "#7E4378", "#FFF3B8", "#FFD97E", "#FFF2A0"
NIGHT = [(0.0, "#8672BE"), (0.35, "#8069BC"), (0.75, "#A25FAE"), (1.0, "#B263A8")]
CPINK, CLILAC, CDEEP, CPALE = "#FA86D0", "#B98AF2", "#9A6CDC", "#FFA0E4"
# where the smoke gathers into billows: degrees round from the front toward +X, the billow's size, how far behind it its tail runs
BILLOWS = ((-38, 0.092, 74), (24, 0.058, 42), (74, 0.108, 58), (113, 0.064, 38), (160, 0.104, 58), (206, 0.086, 54), (254, 0.066, 48))

# --- eyes of exact pieces -----------------------------------------------------------------------------------------
class Face:
    """A place on a fused surface seen along its own normal: at(u, v, lift) lands u outward and v up of it, on either side."""

    def __init__(self, tree, p, n, s=1, up=(0, 0, 1.0)):
        m = np.array([s, 1, 1.0]); self.n = unit(*(np.array(n, float) * m)); self.p = np.array(p, float) * m
        x = unit(*np.cross(np.array(up, float) * m, self.n)); self.y = np.cross(self.n, x); self.x = x * (1 if s > 0 else -1)
        self.at = caster(tree, lambda u, v: (self.p + self.x * u + self.y * v + self.n * 0.25, -self.n))


def oval(a, b, c=(0.0, 0.0), n=30, p=2.0):
    t = np.linspace(0, 2 * math.pi, n, endpoint=False); C, S = np.cos(t), np.sin(t)
    return [(c[0] + a * np.sign(x) * abs(x) ** (2 / p), c[1] + b * np.sign(y) * abs(y) ** (2 / p)) for x, y in zip(C, S)]


def clip(O, a, slope):
    """An outline cut by a line: what lies over v = a + slope * u is taken off."""
    d = [v - a - slope * u for u, v in O]; R = []
    for i in range(len(O)):
        j = (i + 1) % len(O)
        if d[i] <= 0:
            R.append(O[i])
        if (d[i] <= 0) != (d[j] <= 0):
            t = d[i] / (d[i] - d[j]); R.append((O[i][0] + (O[j][0] - O[i][0]) * t, O[i][1] + (O[j][1] - O[i][1]) * t))
    return R


def stroke(P, w):
    """A line drawn with a brush, thick in the middle and fine at its ends, as an outline."""
    L = spline([(u, v, 0) for u, v in P], n=19)[:, :2]; T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = np.stack([-T[:, 1], T[:, 0]], 1) * (w / 2 * np.interp(np.linspace(0, 1, 19), [0, 0.25, 0.75, 1], [0.3, 1, 1, 0.3]))[:, None]
    return [tuple(q) for q in L + N] + [tuple(q) for q in (L - N)[::-1]]


def eye(b, f, name, state, layers, half, ink, brow=(0.35, 0.55), bone="head", line=0.3, fine=0.02, width=0.86, surface="skin"):
    """
    One eye in one of the five states on the place f (a Face): layers are (outline, colour or a function of u and v,
    glow, lift), the lowest first, shown whole in Open and cut by a brow line in Fierce (brow: its height at the middle
    and its rise outward, in half heights and as a slope); the closed states are a line of ink on the bare skin.
    """
    a, h = half; w = h * line
    def lay(nm, O, colour, glow, lift):
        if len(O) < 3:
            return
        P, F = cutout(f.at, O, lift, 0.006, fine)
        kw = dict(fuse=False, surface=surface)
        if glow:
            kw["glow"] = glow
        if callable(colour):
            Q = P - f.p; b.add(nm, (P, F), None, bone, tint=colour(Q @ f.x, Q @ f.y), **kw)
        else:
            b.add(nm, (P, F), colour, bone, **kw)
    if state in ("Open", "Fierce"):
        for i, (O, colour, glow, lift) in enumerate(layers):
            lay(f"{name}{i}", clip(O, brow[0] * h, brow[1]) if state == "Fierce" else O, colour, glow, lift)
        if state == "Fierce":
            u = a * 1.15; lay(f"{name}brow", stroke([(-u, brow[0] * h - brow[1] * u), (0, brow[0] * h), (u, brow[0] * h + brow[1] * u)], w * 1.15), ink, None, max(q[3] for q in layers) + 0.002)
        return
    u = a * width
    if state == "Shut":
        lay(f"{name}lid", stroke([(-u, 0.02 * h), (-u * 0.5, -0.28 * h), (0, -0.38 * h), (u * 0.5, -0.28 * h), (u, 0.02 * h)], w), ink, None, 0.003)
    elif state == "Smile":
        lay(f"{name}lid", stroke([(-u, -0.3 * h), (-u * 0.5, 0.06 * h), (0, 0.18 * h), (u * 0.5, 0.06 * h), (u, -0.3 * h)], w), ink, None, 0.003)
    else:
        lay(f"{name}lida", stroke([(u * 0.9, 0.5 * h), (0, 0.24 * h), (-u * 0.85, 0.0)], w), ink, None, 0.003)
        lay(f"{name}lidb", stroke([(u * 0.9, -0.5 * h), (0, -0.24 * h), (-u * 0.85, 0.0)], w), ink, None, 0.0036)


def star(r, k=0.45, n=5, turn=90.0, c=(0.0, 0.0)):
    return [(c[0] + (r if i % 2 == 0 else r * k) * math.cos(math.radians(turn + 180 * i / n)), c[1] + (r if i % 2 == 0 else r * k) * math.sin(math.radians(turn + 180 * i / n))) for i in range(2 * n)]


def moon(r, c=(0.0, 0.0), turn=0.0):
    A = [(math.cos(t) * r, math.sin(t) * r) for t in np.radians(np.linspace(50, 310, 15))]
    B = [(0.42 * r + math.cos(t) * r * 0.8, math.sin(t) * r * 0.8) for t in np.radians(np.linspace(287, 73, 11))]
    q = math.radians(turn); return [(c[0] + x * math.cos(q) - y * math.sin(q), c[1] + x * math.sin(q) + y * math.cos(q)) for x, y in A + B]


def blossom(r, c, turn, n=5):
    t = np.linspace(0, 2 * math.pi, 40, endpoint=False); q = r * (0.68 + 0.32 * np.abs(np.cos(n * t / 2)) ** 0.8)
    return [(c[0] + a * math.cos(x + turn), c[1] + a * math.sin(x + turn)) for a, x in zip(q, t)]


# --- Somnarna -----------------------------------------------------------------------------------------------------
C, R = np.array([0, 0.07, 0.565]), np.array([0.425, 0.45, 0.435])
H, HR = np.array([0, -0.375, 0.6]), np.array([0.285, 0.25, 0.265])


def add_body(b):
    b.add("body", ell(C, R), BODY, "body")
    b.add("head", ell(H, HR), HEAD, "head")
    b.add("cheek", ell((0.12, -0.42, 0.515), (0.16, 0.155, 0.13)), HEAD, "head", mirror=True)
    # the trunk: broad from the brow, drooping, its tip turned a little under
    b.add("trunk", tube([(0, -0.47, 0.63), (0, -0.565, 0.53), (0, -0.605, 0.43), (0, -0.59, 0.345)], [0.17, 0.125, 0.092, 0.07]), HEAD, "head")
    # four stubs, the fore pair on its two leg bones, the hind pair on the body, which has none for them
    for s, sd in ((1, "R"), (-1, "L")):
        for nm, x, y, r, bn in (("fore", 0.205, -0.17, 0.115, "leg" + sd), ("hind", 0.215, 0.33, 0.122, "body")):
            b.add(nm + sd, tube([(x * s, y, 0.32), (x * 1.03 * s, y - 0.008, 0.2), (x * 1.05 * s, y - 0.018, 0.115)], [r * 1.12, r, r * 0.94]), LILAC, bn)
            b.add(nm + "sole" + sd, ell((x * 1.05 * s, y - 0.022, 0.06), (r * 1.04, r * 1.08, 0.06)), LILAC, bn)
            for i, a in enumerate((-42, 0, 42)):
                a = math.radians(a + 14 * s); p = np.array([x * 1.05 * s + math.sin(a) * r * 1.0, y - 0.022 - math.cos(a) * r * 1.03, 0.042])
                b.add(f"nail{nm}{sd}{i}", ell(p, (0.036, 0.024, 0.038), rot=(0, 0, math.degrees(a)), sub=2), NAIL, bn, fuse=False, surface="shell")
    # the ears: thin, held out and back, their lower edge in three lobes
    ex = unit(0.9, 0.44, 0); O = np.array([0.2, -0.315, 0.77])
    for i, (u, z, a, h) in enumerate(((0.06, 0.02, 0.1, 0.075), (0.17, 0.0, 0.1, 0.085), (0.125, -0.115, 0.062, 0.08), (0.215, -0.105, 0.062, 0.078), (0.285, -0.03, 0.056, 0.064))):
        b.add(f"ear{i}", ell(O + ex * u + (0, 0, z), (a, 0.032, h), rot=(0, 0, 26)), EAR if i < 2 else LOBE, "head", mirror=True)
    b.add("stub", tube([(0.05, 0.49, 0.45), (0.075, 0.56, 0.42), (0.1, 0.6, 0.37)], [0.034, 0.028, 0.012]), "#EE8FA4", "body")
    # rose where the light falls, lilac below; the head keeps its own pale rose
    fall = lambda P: smoothstep(0.62, 0.2, P[:, 2] + 0.12 * P[:, 1])
    b.paint(fall, LILAC, on=["body", "fore", "hind"]); b.paint(fall, HEADLOW, on=["head", "cheek", "trunk"])
    b.paint(lambda P: 0.55 * smoothstep(0.24, 0.12, P[:, 2]) * (np.abs(P[:, 0]) < 0.4), DEEP, on=["body"])
    b.paint(lambda P: smoothstep(0.13, 0.07, P[:, 2]), FOOT, on=["fore", "hind"])


def add_marks(b, trunk, whole):
    """The band of night over the back, and Munna's flowers either side of it."""
    axis = np.array([0, 0.09, 0.5]); W = 0.5                          # u: degrees round from the top / 100, v: back along
    def ray(u, v):
        a = u * 100 * math.pi / 180; d = np.array([math.sin(a), 0, math.cos(a)]); return axis + d * 0.8 + (0, v, 0), -d
    at = caster(trunk, ray); st = dict(fuse=False, surface="skin")
    e = np.linspace(-1.12, 1.12, 45); G = np.stack([at(e, (1 - q) * (-0.105 + 0.05 * e * e) + q * (0.17 - 0.03 * e * e), np.full(45, -0.001)) for q in np.linspace(0, 1, 9)], 1)
    P, F = outward(sheet(lambda u, v: G, 45, 9, 0.013))
    b.add("night", (P, F), None, "body", tint=ramp((P[:, 2] - 0.4) / 0.6, NIGHT), **st)
    k = 1 / (R[2] * 100 * math.pi / 180) * 0.92                                                       # a length round the back, in u
    put = lambda O, c: [(c[0] + x * k, c[1] + y) for x, y in O]
    n = 0
    for u, v, r, kind in ((-0.02, 0.06, 0.05, "s"), (0.2, -0.03, 0.05, "s"), (0.42, 0.09, 0.075, "m"), (0.36, -0.03, 0.033, "s"), (0.62, 0.0, 0.056, "s"), (0.68, 0.115, 0.034, "s"), (0.84, 0.075, 0.046, "m"), (0.92, -0.01, 0.04, "s"), (0.21, 0.1, 0.03, "s"),
                          (-0.24, -0.04, 0.066, "m"), (-0.26, 0.09, 0.044, "s"), (-0.5, 0.03, 0.056, "s"), (-0.7, 0.1, 0.04, "s"), (-0.74, -0.03, 0.05, "s"), (-0.95, 0.05, 0.05, "s")):
        O = star(r, 0.47, turn=100 + 37 * n) if kind == "s" else moon(r, turn=30)
        b.add(f"star{n}", cutout(at, put(O, (u, v)), 0.0085, 0.009, 0.05), STAR, "body", glow=STAR, **st); n += 1
    for i, (u, v) in enumerate(((0.1, 0.02), (0.3, 0.035), (0.31, 0.135), (0.52, -0.045), (0.53, 0.05), (0.73, 0.04), (0.78, -0.03), (0.98, 0.06), (-0.12, 0.03), (-0.37, 0.05), (-0.4, -0.04), (-0.6, -0.04), (-0.61, 0.1), (-0.85, 0.02), (0.08, 0.13))):
        b.add(f"dot{i}", cutout(at, put(oval(0.011, 0.011, n=8), (u, v)), 0.0085, 0.009, 0.05), STAR, "body", glow=STAR, **st)
    for i, (u, v, r) in enumerate(((0.46, -0.2, 0.1), (0.16, -0.23, 0.062), (0.8, -0.15, 0.05), (0.98, -0.2, 0.058), (0.36, 0.255, 0.075), (0.78, 0.225, 0.055), (0.05, 0.28, 0.05), (-0.42, -0.21, 0.095), (-0.8, -0.18, 0.06), (-0.34, 0.265, 0.08), (-0.8, 0.24, 0.06))):
        b.add(f"flower{i}", cutout(at, put(blossom(r, (0, 0), 0.5 + i), (u, v)), 0.003, 0.01, 0.06), FLOWER, "body", **st)
    # the smile, from the trunk's side up over the cheek; three folds across the trunk; the lids' creases
    f = Face(whole, (0.0, -0.5, 0.5), (0, -1, 0))
    for s in (1, -1):
        g = Face(whole, (0.17, -0.53, 0.45), (0.55, -0.83, 0), s)
        L = spline([(-0.075, -0.045, 0), (-0.03, -0.062, 0), (0.05, -0.05, 0), (0.115, 0.0, 0), (0.15, 0.065, 0)], n=22)
        b.add(f"smile{s}", outward(tube(g.at(L[:, 0], L[:, 1], np.full(22, 0.0)), np.interp(np.linspace(0, 1, 22), [0, 0.4, 1], [0.008, 0.0095, 0.004]), seg=7, per=1)), LINE, "head", fuse=False)
    for i, (z, w) in enumerate(((0.03, 0.075), (-0.04, 0.062), (-0.1, 0.05))):
        L = spline([(-w, z - 0.012, 0), (0, z, 0), (w, z - 0.012, 0)], n=11)
        b.add(f"fold{i}", outward(tube(f.at(L[:, 0], L[:, 1], np.full(11, -0.002)), np.interp(np.linspace(0, 1, 11), [0, 0.5, 1], [0.002, 0.0062, 0.002]), seg=6, per=1)), "#BC7CA2", "head", fuse=False)


def haze(t):
    """The smoke's middle line: t in degrees from the front toward +X. It hangs loose of the body all the way round, low and slack
    before the trunk, and climbs to the height of the back behind."""
    a = np.radians(np.asarray(t, float))
    x = 0.54 * np.sin(a) + 0.02 * np.sin(2 * a + 0.5); y = 0.0 - 0.615 * np.cos(a) + 0.02 * np.cos(2 * a)
    z = 0.545 - 0.335 * np.cos(a) + 0.05 * np.sin(2 * a + 0.3) + 0.042 * np.sin(3 * a - 0.5)
    return np.stack([x, y, z], -1)


def girth(t):
    """How thick the smoke is there: each billow a round head with a long tail thinning out behind it, a thread between them."""
    t = np.asarray(t, float); r = 0.031 + 0 * t
    for c, h, tail in BILLOWS:
        d = (t - c + 180) % 360 - 180; r = np.maximum(r, 0.031 + (h - 0.031) * 0.86 * np.where(d > 0, np.exp(-(d / 11) ** 2), np.exp(-(np.abs(d) / (0.42 * tail)) ** 1.5)))
    return r


def facing(t, e):
    """A place on the smoke's line and the way out of it: e degrees up from level."""
    q = haze(t); o = unit(q[0], q[1], 0); return q, unit(*(o * math.cos(math.radians(e)) + np.array([0, 0, math.sin(math.radians(e))])))


def add_cloud(b):
    """The smoke of its dreams, a loose ring round it: billows with scalloped heads, each trailing a tail that thins to a thread
    before the next."""
    T = np.arange(0, 360, 8.0); Q, r = haze(T), girth(T); Q = np.vstack([Q, Q[:2]]); r = np.concatenate([r, r[:2]])
    b.add("cloud", tube(Q, r, seg=16, per=3), CLILAC, "body"); rs = np.random.RandomState(18); n, puffs = 0, []
    for c, h, tail in BILLOWS:
        deg = math.degrees(h / 0.6)                                                # the billow's own radius, in degrees of the ring
        for d, e, k, off in ((0.66, 50, 0.62, 0.62), (-0.35, 84, 0.68, 0.66), (0.8, -14, 0.56, 0.6), (-0.05, 14, 0.78, 0.55), (-1.4, 60, 0.52, 0.58), (-2.35, 40, 0.4, 0.46)):   # its head in scallops, smaller down the tail
            q, o = facing(c + d * deg, e + rs.uniform(-9, 9)); rr = h * k * rs.uniform(0.92, 1.1)
            b.add(f"puff{n}", ell(q + o * h * off, (rr, rr, rr * 0.93), sub=3), CPINK, "body"); puffs.append((q + o * h * off, rr)); n += 1
    A_ = np.arange(0, 360, 2.0); L, G = haze(A_), girth(A_); O = np.stack([L[:, 0], L[:, 1], 0 * A_], 1); O /= np.linalg.norm(O, axis=1, keepdims=True)
    def where(P):
        """How high over the line each point is (in the smoke's own thickness), and how it lies in a slow twist round it."""
        j = np.linalg.norm(P[:, None] - L[None], axis=2).argmin(1); d = P - L[j]; h = d[:, 2] / G[j]
        return h, np.sin(np.arctan2(d[:, 2], (d * O[j]).sum(1)) + np.radians(A_[j]) * 4)
    b.paint(lambda P: 0.75 * smoothstep(0.1, 0.8, where(P)[1]), CPINK, on=["cloud"])
    b.paint(lambda P: 0.85 * smoothstep(0.0, -0.95, where(P)[0]), CDEEP)
    b.paint(lambda P: 0.8 * smoothstep(0.75, 1.5, where(P)[0]), CPALE)
    P0, R0 = np.array([p for p, _ in puffs]), np.array([q for _, q in puffs])
    near = lambda P: np.sort(np.linalg.norm(P[:, None] - P0[None], axis=2) / R0[None], axis=1)
    b.paint(lambda P: 0.7 * inside(near(P)[:, 1] - near(P)[:, 0] - 0.09, 0.09) * inside(near(P)[:, 0] - 1.25, 0.1), CDEEP, on=["puff", "cloud"])       # the folds between a billow's scallops


def add_dreams(b, tree):
    """What drifts in the smoke: a curl on each great billow, a few stars, bubbles and a moon, on the side that looks out and up."""
    for i, (t, e, kind, r) in enumerate(((74, 14, "curl", 0.078), (-38, 14, "curl", 0.066), (160, 14, "curl", 0.076), (206, 16, "curl", 0.06), (113, 14, "curl", 0.046), (46, 12, "star", 0.036), (-66, 14, "star", 0.038), (94, 10, "star", 0.034), (137, 14, "star", 0.042), (186, 14, "star", 0.038),
                                         (254, 16, "moon", 0.046), (24, 6, "bubble", 0.034), (62, 8, "bubble", 0.022), (-90, 12, "bubble", 0.026), (147, 10, "bubble", 0.026), (232, 12, "bubble", 0.024))):
        q, n = facing(t, e)
        f = Face(tree, q, n); lay = lambda nm, O, c, l: b.add(f"dream{i}{nm}", cutout(f.at, O, l, 0.008, 0.03), c, "body", fuse=False, glow=c, surface="skin")
        if kind == "curl":
            k = np.linspace(0, 1, 26); a = 2 * math.pi * 1.4 * k + 0.6 * i; q = r * (0.1 + 0.9 * k)
            b.add(f"curl{i}", outward(tube(f.at(q * np.cos(a), q * np.sin(a), np.full(26, 0.001)), 0.0085 * np.interp(k, [0, 0.2, 0.8, 1], [0.6, 1, 1, 0.3]), seg=6, per=1)), "#8C50CC", "body", fuse=False)
        elif kind == "star":
            lay("a", star(r, 0.5, turn=90 + 20 * i), "#FFE9FA", 0.005)
        elif kind == "moon":
            lay("a", moon(r, turn=20), "#FFE9FA", 0.005)
        else:
            lay("a", oval(r, r, n=18), "#FFE9FA", 0.004); lay("b", oval(r * 0.68, r * 0.68, n=16), "#C9A0F6", 0.006); lay("c", oval(r * 0.2, r * 0.2, (-r * 0.28, r * 0.28), n=8), "#FFFFFF", 0.008)


def somnarna(src, out):
    k = Kit(src, coat="skin"); b = Bird(k, 0.327)
    # the back alone, for what is cast on it
    b.add("body", ell(C, R), BODY, "body"); trunk = b.skin(0.016); k.parts.clear()
    add_body(b)
    whole = b.skin(0.0142)
    add_marks(b, trunk, whole)
    b.build(voxel=0.0142, smooth=5, band=0.008, wband=0.04)
    add_cloud(b); cloud = b.skin(0.0165)
    add_dreams(b, cloud)
    b.build(voxel=0.0145, smooth=3, band=0.02, name="cloud")
    # the eyes: half open, the lid level across a bowl of light
    P = [Face(whole, (0.182, -0.53, 0.615), (0.5, -0.86, 0.1), s) for s in (1, -1)]
    a, h = 0.062, 0.05
    bowl = lambda g: clip([(x, y) for x, y in oval(a * g, h * g, n=36)], 0.2 * h, 0.0)
    glow = lambda u, v: ramp((v + h) / (1.2 * h), [(0, LIGHT2), (0.55, LIGHT), (1, "#FFFDEC")])
    lid = stroke([(-a * 1.28, 0.02 * h), (-a * 0.6, 0.27 * h), (0, 0.3 * h), (a * 0.6, 0.27 * h), (a * 1.35, 0.06 * h)], 0.021)
    crease = stroke([(-a * 0.8, 0.85 * h), (0, 1.08 * h), (a * 0.85, 0.82 * h)], 0.01)
    def lay(state):
        for f, sd in zip(P, "RL"):
            eye(b, f, "eye" + sd, state, [(bowl(1.24), "#C85688", None, 0.003), (bowl(1.0), glow, (1.0, 0.86, 0.5), 0.006)], (a, h), LINE, brow=(0.05, 0.42), line=0.4)
            if state == "Open":
                b.add("lid" + sd, cutout(f.at, lid, 0.0095, 0.008, 0.03), LINE, "head", fuse=False, surface="skin")
            if state in ("Open", "Fierce"):
                b.add("crease" + sd, cutout(f.at, crease, 0.003, 0.006, 0.03), "#BC7CA2", "head", fuse=False, surface="skin")
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    somnarna(*args())
