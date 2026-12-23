# Coronafrill (No. 2695 of our own, grown from Heliolisk) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/coronafrill.py -- <the export's Coronafrill.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kalos/2695-Coronafrill.jpg): Heliolisk lit up: a lithe runner of a lizard,
# black over a yellow throat and belly with fire along every border, a low crest of orange scales from nape to tail; the
# frill is open, two great fans of six black pleats each that glow orange to their edges and wear a corona of flame; and
# the long tail swings up behind it into a ring set with rods of light, a second small sun.
# For others: fan (a pleated half frill, its two faces coloured apart), corona (a band of flames round any edge), along
# (how far round a bending spine a point lies, for markings that follow a body from throat to tail).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, boxy, spline, tri, outward, sibling, args

g, rt = sibling("glacirune"), sibling("raitenko")
Bird, ramp, steady, lay_eyes, Skin = g.Bird, g.ramp, g.steady, g.lay_eyes, rt.Skin
cutout, tone = sibling("totemsight").cutout, sibling("guillotyne").tone

BLACK, YELLOW, ORANGE, SHADE = "#3B3E35", "#E4E224", "#F0801E", "#B9B21E"
CLAW = ("#5A5A52", "#8A8A7E", "#34342F")
INK, EYE, EYE2 = "#141410", "#F7A03A", "#D8541C"
FLAME = (0.55, 0.42, 0.1)

SPINE = [(0, -0.058, 0.52), (0, -0.05, 0.462), (0, -0.018, 0.402), (0, 0.03, 0.325), (0, 0.082, 0.262), (0.012, 0.155, 0.196), (0.045, 0.235, 0.153), (0.1, 0.31, 0.155), (0.15, 0.352, 0.215), (0.16, 0.345, 0.285), (0.147, 0.32, 0.345), (0.138, 0.306, 0.4)]
SPINER = [0.036, 0.041, 0.059, 0.062, 0.06, 0.046, 0.034, 0.026, 0.021, 0.0175, 0.015, 0.013]
RC, RN = np.array([0.183, 0.3, 0.412]), unit(-0.3, 0.92, 0.12)            # the tail's ring: its middle, the way it faces
RX = unit(*np.cross((0, 0, 1.0), RN)) * -1; RZ = np.cross(RN, RX) * (1 if np.cross(RN, RX)[2] > 0 else -1)
HC = np.array([0, -0.088, 0.55])
GROW = 1.13
FC = np.array([0, -0.047, 0.552])                                          # what the two fans are spread about


def along(P, line, n=240):
    """Each point's place along a spine and how far round from its underside it lies (0 beneath, pi on the back)."""
    L = spline(line, n=n); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    j = np.concatenate([((Q[:, None] - L[None]) ** 2).sum(2).argmin(1) for Q in np.array_split(P, max(len(P) // 4000, 1))]); o = P - L[j]; o = o - T[j] * (o * T[j]).sum(1, keepdims=True)
    f = np.cross(T[j], np.array([1.0, 0, 0])); f = f / np.linalg.norm(f, axis=1, keepdims=True); o = o / (np.linalg.norm(o, axis=1, keepdims=True) + 1e-9)
    f = np.where((f @ np.array([0, -0.7, -0.7]))[:, None] < 0, -f, f)
    return j / (n - 1), np.arccos(np.clip((o * f).sum(1), -1, 1)), L


def fan(b, name, at, edges, rows, bone, front, back, thick=0.008, m=7, nr=19, start=0.05, pleat=0.006):
    """Half a frill: panels between the angles of edges, each from its outer radius at one side to that at the other (rows),
    folded down its middle; at(angle, radius, off) is its surface, front and back the colours along a panel."""
    A, R, C, D = [], [], [], []
    for (a0, a1), (r0, r1) in zip(zip(edges, edges[1:]), rows):
        for i in range(m):
            f = i / (m - 1); A.append(a0 + (a1 - a0) * (0.004 + 0.992 * f)); R.append(r0 + (r1 - r0) * f); C.append(abs(2 * f - 1)); D.append(math.sin(math.pi * f))
    A, R, C, D = map(np.array, (A, R, C, D)); v = np.linspace(0, 1, nr) ** 0.85; nA = len(A); V, K = [], []
    for side in (1, -1):
        for j in range(nr):
            q = start + (1 - start) * v[j]; V.append(at(A, R * q, pleat * D * v[j] + side * thick / 2 * (1 - 0.4 * v[j])))
            c = ramp(np.full(nA, v[j]), front if side > 0 else back)
            if side > 0:
                c = c * (1 - 0.1 * D[:, None])
            c = np.where((C > 0.99)[:, None], c * 0.35, c); K.append(c)
    V, K = np.vstack(V), np.vstack(K); o = nr * nA; F = []; w = lambda j, i: j * nA + i
    for j in range(nr - 1):
        for i in range(nA - 1):
            F += [[w(j, i), w(j, i + 1), w(j + 1, i + 1), w(j + 1, i)], [o + w(j, i), o + w(j + 1, i), o + w(j + 1, i + 1), o + w(j, i + 1)]]
        for i, flip in ((0, 1), (nA - 1, 0)):
            q = [w(j, i), w(j + 1, i), o + w(j + 1, i), o + w(j, i)]; F.append(q if flip else q[::-1])
    for i in range(nA - 1):
        for j, flip in ((0, 0), (nr - 1, 1)):
            q = [w(j, i), w(j, i + 1), o + w(j, i + 1), o + w(j, i)]; F.append(q if flip else q[::-1])
    b.add(name, outward((V, F)), None, bone, tint=K, fuse=False, surface="skin")


def corona(b, name, at, a0, a1, edge, bone, count=12, deep=0.95, tall=(0.03, 0.062), seed=4, gap=0.012, thick=0.0065, stops=((0, "#FFF6A0"), (0.42, "#FFE935"), (0.72, "#FBB321"), (0.9, "#F07A1C"), (1, "#DE4F16"))):
    """Flames round an edge: edge(angle) the radius they stand on; they run from pale gold to a red rim and light themselves."""
    r = np.random.RandomState(seed); w = r.uniform(0.75, 1.25, count); w = np.concatenate([[0], np.cumsum(w)]) / w.sum(); A, O = [], []
    for i in range(count):
        h = r.uniform(*tall) * (1.18 if i % 2 else 0.82); p = r.uniform(0.38, 0.66)
        for f in np.linspace(0, 1, 9)[: 9 if i == count - 1 else 8]:
            f = p if abs(f - p) < 0.0626 and abs(f - p) == min(abs(np.linspace(0, 1, 9) - p)) else f
            x = 1 - f / p if f < p else (f - p) / (1 - p); A.append(a0 + (a1 - a0) * (w[i] + (w[i + 1] - w[i]) * f)); O.append(gap + h * (1 - x) ** 1.25)
    A, O = np.array(A), np.array(O); E = edge(A); nA, nr = len(A), 9; v = np.linspace(0, 1, nr); V, K = [], []
    for side in (1, -1):
        for x in v:
            V.append(at(A, E * deep + (E + O - E * deep) * x, np.full(nA, side * thick / 2 * (1 - 0.7 * x)))); K.append(ramp(np.full(nA, x), stops))
    V, K = np.vstack(V), np.vstack(K); o = nr * nA; F = []; q_ = lambda j, i: j * nA + i
    for j in range(nr - 1):
        for i in range(nA - 1):
            F += [[q_(j, i), q_(j, i + 1), q_(j + 1, i + 1), q_(j + 1, i)], [o + q_(j, i), o + q_(j + 1, i), o + q_(j + 1, i + 1), o + q_(j, i + 1)]]
        for i, flip in ((0, 1), (nA - 1, 0)):
            q = [q_(j, i), q_(j + 1, i), o + q_(j + 1, i), o + q_(j, i)]; F.append(q if flip else q[::-1])
    for i in range(nA - 1):
        for j, flip in ((0, 0), (nr - 1, 1)):
            q = [q_(j, i), q_(j, i + 1), o + q_(j, i + 1), o + q_(j, i)]; F.append(q if flip else q[::-1])
    b.add(name, outward((V, F)), None, bone, tint=K, glow=FLAME, fuse=False, surface="skin")


def frill(b):
    E = np.radians([13, 36, 59, 82, 107, 132, 158]); R = [(0.18, 0.166), (0.183, 0.168), (0.182, 0.166), (0.178, 0.163), (0.172, 0.156), (0.163, 0.146)]
    front = [(0, "#24272D"), (0.58, "#262930"), (0.76, "#4A2C1E"), (0.89, "#B4501C"), (1, "#F28526")]
    back = [(0, "#2B2E34"), (0.8, "#23262C"), (0.94, "#4A2C1E"), (1, "#C05A1E")]
    for s in (1, -1):
        def at(a, r, off, s=s):
            a, r, off = np.broadcast_arrays(a, r, off)
            return FC + np.stack([s * np.sin(a) * r, 0.02 + 0.3 * r - off, np.cos(a) * r], -1)      # swept back a little toward its rim
        fan(b, f"fan{s}", at, E, R, "head", front, back)
        mid = (E[:-1] + E[1:]) / 2; rr = np.array([(p + q) / 2 for p, q in R])
        corona(b, f"corona{s}", at, math.radians(9), math.radians(163), lambda a: np.interp(a, mid, rr) - 0.003, "head", seed=5 if s > 0 else 8)
        for i, a in enumerate(E):                                                                      # a dark rib along every fold
            q = np.linspace(0.2, 0.88, 5) * (R[min(i, 5)][0]); L = at(np.full(5, a), q, np.full(5, 0.003))
            b.add(f"rib{s}{i}", outward(tube(L, [0.0075, 0.0065, 0.005, 0.004, 0.002], seg=6, per=2)), "#1E2026", "head", fuse=False)


def ring(b):
    """The tail's end: a ring of tail, rods of dark horn that heat to orange, a leaf of light on each."""
    n = 19
    for i in range(n):
        a = math.radians(214 - (i + 0.5) * 292 / n); d = RX * math.cos(a) + RZ * math.sin(a); x = np.cross(RN, d); c = RC + d * 0.0
        box = lambda r0, r1, w0, w1, h: [c + d * r + x * w * p + RN * h * q for r, w in ((r0, w0), (r1, w1)) for p in (1, -1) for q in (1, -1)]
        V, F = hull(box(0.046, 0.079, 0.0036, 0.0066, 0.006)); f = ((V - c) @ d - 0.046) / 0.033
        b.add(f"rod{i}", (V, F), None, "tail", tint=ramp(f, [(0, "#2A2C2A"), (0.45, "#5A3420"), (1, "#E0701E")]), fuse=False, surface="shell")
        long = 0.05 if i % 2 else 0.043
        V, F = hull([c + d * r + x * p + RN * q for r, p, q in ((0.074, 0.005, 0.004), (0.074, -0.005, 0.004), (0.074, 0.005, -0.004), (0.074, -0.005, -0.004), (0.074 + long * 0.62, 0.0115, 0), (0.074 + long * 0.62, -0.0115, 0), (0.074 + long * 0.55, 0, 0.006), (0.074 + long * 0.55, 0, -0.006), (0.074 + long, 0, 0))])
        f = np.abs((V - c) @ x) / 0.0115; q = ((V - c) @ d - 0.074) / long
        b.add(f"leaf{i}", (V, F), None, "tail", tint=ramp(np.maximum(f * 0.6, np.abs(q - 0.4) * 1.1), [(0, "#FFF7A8"), (0.5, "#FFE337"), (1, "#F9A71F")]), glow=FLAME, fuse=False, surface="skin")


def add_body(k):
    L = [RC + (RX * math.cos(math.radians(a)) + RZ * math.sin(math.radians(a))) * (0.047 - 0.006 * i / 9) for i, a in enumerate(np.linspace(196, -64, 10))]
    line = SPINE[4:-1] + [tuple(q) for q in L]; r = SPINER[4:-1] + list(np.linspace(0.0135, 0.0075, 10))
    k.add("tail", tube(line, r, seg=16, per=6), BLACK, "tail")
    k.add("trunk", tube(SPINE[1:6], [0.045, 0.06, 0.062, 0.061, 0.045], seg=20), BLACK, "body")
    k.add("chest", ell((0, -0.022, 0.392), (0.064, 0.056, 0.056), rot=(28, 0, 0)), BLACK, "body")
    k.add("hips", ell((0, 0.072, 0.268), (0.064, 0.07, 0.058), rot=(24, 0, 0)), BLACK, "body")
    k.add("neck", tube(SPINE[:3], [0.036, 0.04, 0.05]), BLACK, "body")
    k.add("thigh", ell((0.06, 0.042, 0.23), (0.043, 0.066, 0.082), rot=(-28, 0, 6)), BLACK, "leg{s}", mirror=True)
    k.add("shin", tube([(0.071, 0.005, 0.185), (0.074, -0.004, 0.152), (0.077, 0.05, 0.1), (0.079, 0.052, 0.062), (0.08, 0.03, 0.028)], [0.038, 0.034, 0.027, 0.0225, 0.023]), BLACK, "leg{s}", mirror=True)
    k.add("foot", ell((0.081, 0.006, 0.018), (0.027, 0.045, 0.0175)), BLACK, "leg{s}", mirror=True)
    for i, dx in enumerate((-0.024, 0.0, 0.024)):
        k.add(f"toe{i}", tube([(0.081 + dx * 0.6, -0.015, 0.019), (0.082 + dx * 1.5, -0.054 + abs(dx) * 0.4, 0.0135)], [0.0145, 0.0115]), BLACK, "leg{s}", mirror=True)
    k.add("head", ell(HC, (0.053, 0.062, 0.045)), BLACK, "head")
    k.add("snout", ell(HC + (0, -0.062, -0.006), (0.036, 0.054, 0.027), rot=(8, 0, 0)), BLACK, "head")
    k.add("jaw", ell(HC + (0, -0.05, -0.026), (0.037, 0.058, 0.017), rot=(5, 0, 0)), YELLOW, "head")
    k.add("brow", ell(HC + (0.032, -0.03, 0.03), (0.018, 0.034, 0.013), rot=(12, 10, -14)), BLACK, "head", mirror=True)


def paints(k):
    trunk = ["trunk", "chest", "hips", "neck", "tail"]
    def marks(P):
        t, a, L = along(P, SPINE); jag = 0.16 * tri(t * 19) + 0.1 * tri(t * 31 + 0.3)
        return t, a, jag
    wide = lambda t: np.interp(t, [0, 0.12, 0.3, 0.42, 0.55, 0.72, 0.8, 1], [1.25, 1.2, 1.15, 1.1, 1.0, 0.75, 0.2, -0.6])
    fire = lambda t: np.interp(t, [0, 0.1, 0.25, 0.4, 0.6, 0.75, 0.82, 1], [0.55, 0.5, 0.3, 0.26, 0.22, 0.2, 0.1, 0])
    def edge(P, extra=False):
        t, a, jag = marks(P); w = wide(t) + jag * 1.1 + (fire(t) + 0.12 * tri(t * 23 + 0.4) if extra else 0)
        return inside(a - w, 0.05) * inside(t - 0.8, 0.01)
    k.paint(lambda P: edge(P, True), ORANGE, on=trunk)
    k.paint(edge, YELLOW, on=trunk)
    k.paint(lambda P: edge(P) * 0.75 * smoothstep(0.07, 0.0, along(P, SPINE)[0]), ORANGE, on=["neck", "trunk"])
    def dorsal(P):
        t, a, jag = marks(P); return inside(2.55 + 0.3 * tri(t * 21) - a, 0.05) * inside(0.1 - t, 0.02) * inside(t - 0.74, 0.03)
    k.paint(dorsal, ORANGE, on=trunk)
    # the legs: yellow within and behind, broken by black at the edges
    k.paint(lambda P: inside(P[:, 0] * np.sign(P[:, 0]) - (0.066 + 0.008 * tri(P[:, 2] * 26) + 0.01 * tri(P[:, 1] * 17)), 0.003) * inside(P[:, 2] - 0.25, 0.01) * inside(P[:, 1] - 0.09, 0.01) * inside(-0.03 - P[:, 1], 0.01), YELLOW, on=["thigh", "shin"])
    k.paint(lambda P: inside(0.052 + 0.01 * tri(P[:, 2] * 34) - P[:, 1], 0.003) * inside(P[:, 2] - 0.13, 0.004) * inside(0.012 - P[:, 2], 0.004), YELLOW, on=["shin", "foot"])
    k.paint(lambda P: inside(P[:, 2] - 0.011, 0.002), YELLOW, on=["foot", "toe"])


def add_marks(b, tree):
    k = b.k; at = Skin(tree).side(); ylw = lambda n, o, bone, l=0.0035, c=YELLOW: b.add(n, cutout(at, o, l, sunk=0.007, fine=0.012), c, bone, fuse=False, mirror=True)
    # the thigh's flame
    ylw("thighmark", [(0.052, 0.292), (0.06, 0.262), (0.078, 0.272), (0.074, 0.244), (0.09, 0.248), (0.08, 0.222), (0.088, 0.206), (0.07, 0.196), (0.062, 0.178), (0.05, 0.202), (0.036, 0.206), (0.047, 0.226), (0.031, 0.242), (0.05, 0.254)], "leg{s}")
    ylw("thighmark2", [(0.082, 0.302), (0.098, 0.29), (0.101, 0.272), (0.092, 0.276), (0.086, 0.288)], "leg{s}")
    ylw("shinmark", [(0.012, 0.166), (0.022, 0.15), (0.034, 0.146), (0.03, 0.128), (0.02, 0.134), (0.008, 0.146)], "leg{s}")
    ylw("neckfire", [(-0.05, 0.505), (-0.032, 0.48), (-0.036, 0.462), (-0.02, 0.45), (-0.03, 0.428), (-0.044, 0.45), (-0.052, 0.475)], "body", c=ORANGE)
    # a crest of small scales, nape to tail
    t, L = np.linspace(0.13, 0.7, 23), spline(SPINE, n=400); G = np.gradient(L, axis=0); G /= np.linalg.norm(G, axis=1, keepdims=True); R = np.interp(np.linspace(0, 1, 400), np.linspace(0, 1, len(SPINER)), SPINER)
    bones = lambda q: "body" if q < 0.42 else "tail"
    for i, q in enumerate(t):
        j = int(q * 399); T = G[j]; o = unit(*np.cross(T, (1.0, 0, 0))); o = o if o @ np.array([0, 0.7, 0.7]) > 0 else -o; x = np.cross(o, T)
        h = tree.ray_cast(Vector(L[j] + o * 0.14), Vector(-o)); p = np.array(h[0]) if h[0] is not None else L[j] + o * R[j]
        z = np.interp(q, [0.13, 0.3, 0.55, 0.7], [0.8, 1.15, 0.95, 0.5]) * (1.12 if i % 2 else 0.9)
        V, F = hull([p - o * 0.006 - T * 0.014 * z, p - o * 0.006 + T * 0.012 * z, p + x * 0.0085 * z, p - x * 0.0085 * z, p + o * 0.025 * z + T * 0.017 * z, p + o * 0.012 * z - T * 0.004])
        b.add(f"crest{i}", (V, F), None, bones(q), tint=tone(V, F, ("#EE7A1C", "#FFA03A", "#B9501A")), fuse=False, surface="skin")


def add_head(b, tree):
    k = b.k; H = HC; cast = lambda o, d: np.array(tree.ray_cast(Vector(o), Vector(unit(*d)))[0])
    P = [cast((x, -0.6, H[2] - 0.0175), (0, 1, 0)) for x in (0.0, 0.016, 0.028)] + [cast((0.3, H[1] + y, H[2] + z), (-1, 0, 0)) for y, z in ((-0.06, -0.0165), (-0.03, -0.014), (-0.004, -0.004))]
    for s in (1, -1):
        k.add(f"mouth{s}", outward(tube([p * (s, 1, 1) for p in P], [0.0036, 0.0036, 0.0036, 0.0036, 0.0036, 0.002], seg=6, per=3)), INK, "head", fuse=False)
    side = Skin(tree).side()
    for n, o, c in (("cheekA", [(-0.1, 0.552), (-0.083, 0.566), (-0.076, 0.558), (-0.088, 0.546)], YELLOW), ("cheekB", [(-0.094, 0.54), (-0.074, 0.549), (-0.071, 0.54), (-0.085, 0.533)], YELLOW)):
        b.add(n, cutout(side, o, 0.0028, sunk=0.006, fine=0.01), c, "head", fuse=False, mirror=True)
    for s in (1, -1):                                                                              # a line of ember over each eye to the nose
        L = [cast((s * x, H[1] + y, 0.8), (0, 0, -1)) for x, y in ((0.012, -0.09), (0.02, -0.06), (0.034, -0.03), (0.036, 0.008))]
        k.add(f"browline{s}", outward(tube([p + (0, 0, 0.0005) for p in L], [0.002, 0.0038, 0.0042, 0.002], seg=6, per=4)), ORANGE, "head", fuse=False)
    k.decal(H + (0.016, -0.112, 0.004), unit(0.6, -1, 0.35), (0.0058, 0.0038), INK, eps=0.002, mirror=True, rings=5, segs=20)
    for i, dx in enumerate((-0.024, 0.0, 0.024)):
        x, y = 0.082 + dx * 1.55, -0.058 + abs(dx) * 0.4
        V, F = outward(tube([(x, y, 0.015), (x + dx * 0.2, y - 0.014, 0.014), (x + dx * 0.3, y - 0.027, 0.003)], [0.0092, 0.0075, 0.001], seg=7, per=2)); k.add(f"claw{i}", (V, F), CLAW[0], "leg{s}", fuse=False, mirror=True, surface="shell")


def add_arms(b):
    k = b.k
    k.add("shoulder", ell((0.058, -0.018, 0.412), (0.028, 0.032, 0.036)), BLACK, "arm{s}", mirror=True)
    k.add("arm", tube([(0.062, -0.014, 0.408), (0.088, 0.012, 0.352), (0.092, -0.008, 0.326), (0.086, -0.062, 0.302), (0.08, -0.086, 0.288)], [0.026, 0.0225, 0.0215, 0.0185, 0.0145]), BLACK, "arm{s}", mirror=True)
    k.add("palm", ell((0.078, -0.098, 0.279), (0.018, 0.018, 0.013), rot=(20, 0, 0)), BLACK, "arm{s}", mirror=True)
    k.paint(lambda P: inside(np.abs(P[:, 0]) - (0.078 + 0.005 * tri(P[:, 2] * 40)), 0.0025) * inside(P[:, 2] - 0.385, 0.004) * inside(-0.075 - P[:, 1], 0.004), YELLOW, on=["arm"])
    for i, dx in enumerate((-0.016, 0.0, 0.016)):
        a, c, e = np.array((0.078 + dx * 0.8, -0.106, 0.275)), np.array((0.078 + dx * 1.7, -0.126, 0.262)), np.array((0.078 + dx * 2.0, -0.134, 0.243))
        k.add(f"finger{i}", tube([a, c, e], [0.0092, 0.0085, 0.0075]), BLACK, "arm{s}", mirror=True)
        k.add(f"nail{i}", outward(tube([e, e + (dx * 0.1, -0.003, -0.011), e + (dx * 0.05, 0.002, -0.023)], [0.0078, 0.006, 0.001], seg=7, per=2)), CLAW[0], "arm{s}", fuse=False, mirror=True, surface="shell")
    k.add("thumb", tube([(0.066, -0.092, 0.277), (0.054, -0.105, 0.262)], [0.0088, 0.0075]), BLACK, "arm{s}", mirror=True)
    tree = b.skin(0.0062, 3); at = Skin(tree).side()
    for i, o in enumerate(([(-0.034, 0.425), (-0.022, 0.436), (-0.014, 0.42), (-0.026, 0.408)], [(-0.018, 0.4), (-0.006, 0.408), (0.0, 0.392), (-0.011, 0.385)], [(-0.035, 0.396), (-0.026, 0.402), (-0.022, 0.39), (-0.031, 0.384)], [(-0.03, 0.327), (-0.018, 0.334), (-0.014, 0.324), (-0.027, 0.317)])):
        b.add(f"armspot{i}", cutout(at, o, 0.003, sunk=0.006, fine=0.01), YELLOW, "arm{s}", fuse=False, mirror=True)
    for i, (d, L) in enumerate((((0.35, 1, 0.35), 0.045), ((0.4, 0.9, 0.95), 0.042), ((0.3, 0.9, -0.25), 0.032))):       # the elbow's flame
        p = np.array((0.096, 0.006, 0.338)); d = unit(*d); x = unit(*np.cross(d, (1.0, 0, 0)))
        V, F = hull([p + x * 0.013, p - x * 0.013, p + (0.007, 0, 0), p - (0.007, 0, 0), p + d * L * 0.45 + x * 0.01, p + d * L * 0.45 - x * 0.01, p + d * L])
        b.add(f"elbow{i}", (V, F), None, "arm{s}", tint=tone(V, F, ("#F0801E", "#FFA53E", "#C2551A")), fuse=False, mirror=True, surface="skin")


OVAL = [(-1.0, -0.12), (-0.55, 0.62), (0.1, 0.92), (0.75, 0.62), (1.0, 0.0), (0.65, -0.65), (0.0, -0.88), (-0.65, -0.6)]


def look(u, v):
    r = np.hypot(u, v); c = ramp(np.clip(r, 0, 1), [(0, "#FFD05A"), (0.55, EYE), (1, EYE2)]); c[np.hypot(u / 0.19, v / 0.66) < 1] = srgb(INK); c[np.hypot(u - 0.34, v - 0.36) < 0.17] = srgb("#FFFFF0")
    return c


def coronafrill(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(k); paints(k)
    tree = b.skin(0.0062, 3)
    add_marks(b, tree); add_head(b, tree)
    big = b.grow((0, -0.052, 0.525), GROW)
    for d in k.decals:
        d["c"] = big(d["c"]); d["half"] = tuple(GROW * h for h in d["half"])
    frill(b); ring(b)
    b.build(voxel=0.0062, smooth=3, band=0.0045, wband=0.045)
    N = [unit(0.8 * s, -0.58, 0.14) for s in (1, -1)]
    E = [(steady(k, big(HC + np.array((0.045 * s, -0.036, 0.009))), n, reach=0.0024), n) for s, n in zip((1, -1), N)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.025, 0.0235), OVAL, look, BLACK, INK if state in ("Open", "Fierce") else "#E8902E", rimwide=1.22, shut=1.05, line=0.17, rings=26, segs=72, lift=-0.0015))
    add_arms(b)
    b.build(voxel=0.0062, smooth=3, band=0.0045, wband=0.03, name="arms")
    k.export(out)


if __name__ == "__main__":
    coronafrill(*args())
