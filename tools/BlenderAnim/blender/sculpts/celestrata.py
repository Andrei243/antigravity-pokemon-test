# Celestrata (No. 2797 of our own, grown from Celesteela) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/celestrata.py -- <the export's Celestrata.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2797-Celestrata.jpg) and its three views: Celesteela's floating figure
# with its arms of rocket stages grown into a station: a great standing collar and a mantle of steel panels round a masked
# face with lit blue eyes under a spire, gold-edged white shoulders with a needle on each, arms of three stages that end in
# finned drums and nozzles, a skirt of steel over five engines whose flames burn long and blue; and what a player must see
# first, the ring of white panels that turns about its waist.
# `panels` (a plated sheet with its joints drawn), `stage` (a sleeve turned about any axis) and `jet` (a flame with torn
# tongues and a pale heart, in one mesh) are of use to others.
# Joints: body (0, 0, 0.543), head (0, -0.01, 0.73), arm (0.04, 0, 0.708). There are no legs: it floats on its fire.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, torus, slab, srgb, unit, axes, spline, smoothstep, outward, boxy, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
tone = sibling("guillotyne").tone
quilt = sibling("pharaurum").quilt
cutout, caster = sibling("totemsight").cutout, sibling("cerberhound").caster
so, ex = sibling("somnarna"), sibling("excavabbit")
lick = sibling("kirinine").lick

STEEL = ("#76838A", "#ABB8BC", "#48535A")                       # as tone takes them: coat, light, shade
SAGE = ("#7C9F8F", "#B0CDBE", "#4D6A5D")
WHITE = ("#CDCDC8", "#E6E6E1", "#8B9093")
SILVER = ("#A4ADB3", "#D3DADD", "#646E76")
GOLD = ("#BF9E50", "#E8D08C", "#7A5F2C")
DARK = ("#3A4148", "#59636B", "#22272C")
BLUE, BLUEL, INK = "#2F8FE8", "#BDF0FF", "#14202B"
GLOW = (0.2, 0.55, 0.9)


def metal(b, name, shape, m, bone, mirror=False, **kw):
    V, F = outward(shape); b.add(name, (V, F), None, bone, tint=tone(V, F, m), fuse=False, mirror=mirror, surface="metal", **kw)


def panels(b, name, at, us, vs, m, bone, thick=0.012, w=0.004, ends=True, mirror=False, joint=0.42, inner=None):
    """A plated sheet: at(u, v) over 0..1 each, its joints dark lines at the places us and vs, w wide in shares."""
    def st(q, n):
        s = set(np.linspace(0, 1, n))
        for x in q:
            s |= {x - w - 1e-4, x - w, x + w, x + w + 1e-4}
        return np.array(sorted(x for x in s if 0 <= x <= 1))
    U, W = st(us, 41), st(vs, 9); (V, F), _ = quilt(at, U, W, thick, lambda u, v: np.zeros((len(u), 3))); C = tone(V, F, m); u, v = (q.ravel() for q in np.meshgrid(U, W, indexing="ij"))
    line = np.zeros(len(u), bool)
    for q, x in [(u, x) for x in us] + [(v, x) for x in vs]:
        line |= np.abs(q - x) <= w + 1e-6
    n = len(u); C[:n][line] *= joint; C[n:][line] *= joint
    if inner:                                                    # its other face in a metal of its own
        G = tone(V, F, inner); far = n if ((V[:n] - V.mean(0)) ** 2).sum() > ((V[n:] - V.mean(0)) ** 2).sum() else 0; C[far:far + n] = G[far:far + n]; C[far:far + n][line] *= joint
    b.add(name, (V, F), None, bone, tint=C, fuse=False, mirror=mirror, surface="metal")


def stage(b, name, p, d, prof, m, bone, seg=24, mirror=True, marks=()):
    """A sleeve about the axis d from p: prof (radius, place along it), marks the places of its rows that are dark joints."""
    V, F = lathe(p, d, prof, seg=seg); C = tone(V, F, m); t = (V - np.array(p)) @ unit(*d)
    for x in marks:
        C[np.abs(t - x) < 1e-4] *= 0.45
    b.add(name, (V, F), None, bone, tint=C, fuse=False, mirror=mirror, surface="metal")


def jet(b, name, p, d, r, L, bone, tongues=7, seed=0):
    """A flame from an engine: a swelling heart, pale at its root, and tongues round it that part, bend and end in points of
    unlike length, blue at their tips."""
    rs = np.random.RandomState(seed); d = unit(*d); a, c = axes(d); p = np.array(p, float); V_, F_, C_, n = [], [], [], 0
    def put(shape, tint):
        nonlocal n
        V, F = shape; V_.append(V); F_.extend([[q + n for q in f] for f in F]); n += len(V); C_.append(tint)
    line = [p, p + d * L * 0.14, p + d * L * 0.32, p + d * L * 0.52, p + d * L * 0.74]; V, F = outward(tube(line, np.array([0.84, 1.08, 1.0, 0.62, 0.06]) * r, seg=16, per=4)); t = ((V - p) @ d) / L
    put((V, F), ramp(t, [(0.0, "#D8FBFF"), (0.3, "#9BE6FF"), (0.6, "#5BB8FF"), (0.8, "#3C8DF2")]))
    for i in range(tongues):
        q = 2 * math.pi * (i + rs.uniform(-0.2, 0.2)) / tongues; g = a * math.cos(q) + c * math.sin(q); s_ = np.cross(d, g) * rs.choice([-1, 1]); l = L * (1.0 if i == 0 else rs.uniform(0.62, 0.92)); w = r * rs.uniform(0.42, 0.52)
        P = [p + g * r * 0.45 + d * l * 0.06, p + g * r * 0.76 + d * l * 0.3, p + g * r * 0.82 + d * l * 0.58 + s_ * r * 0.12, p + g * r * 0.74 + d * l * 0.82 - s_ * r * 0.05, p + g * r * 1.08 + d * l + s_ * r * 0.12]
        V, F = lick(P, [w * 0.6, w * 1.05, w * 0.9, w * 0.5, 0.0012], g, 0.72); t = ((V - p) @ d) / l; edge = np.abs((V - p - g * r * 0.7) @ np.cross(d, g)) / w
        put((V, F), ramp(t * 0.85 + 0.12 * edge, [(0.0, "#D2F9FF"), (0.34, "#93E0FF"), (0.62, "#4DA6FA"), (1.0, "#2A62E0")]))
    b.add(name, (np.vstack(V_), F_), None, bone, tint=np.vstack(C_), fuse=False, glow=GLOW, surface="skin")


# ==== the trunk =====================================================================================================================
def add_trunk(b):
    b.add("core", tube([(0, 0.01, 0.5), (0, 0.01, 0.64), (0, 0.01, 0.74), (0, 0.01, 0.8)], [0.04, 0.043, 0.075, 0.07], seg=20), DARK[0], "body")
    oval = lambda rows, y=0.008, dy=0.78, n=2.4: (lambda u, v: _oval(u, v, rows, y, dy, n))
    # chest: sage plates drawn down to a point, white ribs at its sides
    panels(b, "chest", oval([(0.835, 0.1), (0.8, 0.14), (0.755, 0.142), (0.71, 0.108), (0.672, 0.066)]), (0.08, 0.2, 0.3, 0.42, 0.58, 0.7, 0.8, 0.92), (0.6,), SAGE, "body", w=0.003)
    for i, (z, r) in enumerate(((0.768, 0.149), (0.741, 0.143))):
        for s in (1, -1):
            a = np.radians(np.linspace(38, 142, 13)) * s; P = np.stack([np.sin(a) * r, 0.008 - np.cos(a) * r * 0.8, z - 0.012 * np.cos(a * 2)], 1); metal(b, f"rib{i}{s}", tube(P, [0.006] + [0.012] * 11 + [0.006], seg=8, per=2), WHITE, "body")
    panels(b, "waist", oval([(0.69, 0.07), (0.65, 0.057), (0.6, 0.06), (0.57, 0.074)]), (0.125, 0.375, 0.5, 0.625, 0.875), (0.33, 0.66), STEEL, "body", w=0.004)
    metal(b, "stomach", hull([(x * s, y, z) for s in (1, -1) for x, y, z in ((0.075, -0.075, 0.742), (0.0, -0.118, 0.735), (0.05, -0.07, 0.685), (0.0, -0.06, 0.632), (0.0, -0.088, 0.68), (0.03, -0.03, 0.7))]), SAGE, "body")
    # the hips: white plates, a gold clasp and a sage point before them
    for s in (1, -1):
        P = [(0.016, -0.078, 0.605), (0.09, -0.052, 0.63), (0.108, -0.02, 0.615), (0.104, -0.03, 0.568), (0.07, -0.076, 0.542), (0.024, -0.096, 0.562)]; Q = [(x * s, y, z) for x, y, z in P] + [(x * s * 0.8, y * 0.4, z) for x, y, z in P]
        metal(b, f"hip{s}", hull(Q), WHITE, "body"); q = np.array((0.071 * s, -0.081, 0.584)); metal(b, f"hiplamp{s}", ell(q, (0.0125, 0.006, 0.008), rot=(0, 0, 32 * s), sub=2), SAGE, "body")
    metal(b, "clasp", hull([(0, -0.118, 0.6), (0, -0.106, 0.638), (0.03, -0.088, 0.6), (-0.03, -0.088, 0.6), (0, -0.108, 0.566), (0, -0.05, 0.6)]), GOLD, "body")
    metal(b, "tasset", hull([(0, -0.122, 0.565), (0.026, -0.1, 0.572), (-0.026, -0.1, 0.572), (0.016, -0.106, 0.535), (-0.016, -0.106, 0.535), (0, -0.116, 0.505), (0, -0.07, 0.56)]), SAGE, "body")
    # the crest on its breast: gold round a blue stone
    c = np.array((0, -0.152, 0.79)); X, Zz = (1, 0, 0), unit(0, -0.18, 1)
    O = [(0, 0.05), (0.022, 0.045), (0.032, 0.015), (0.02, -0.02), (0.026, -0.036), (0.01, -0.05), (0, -0.092)]; metal(b, "crest", slab(O + [(-x, y) for x, y in O[-2:0:-1]], c, X, Zz, 0.03), GOLD, "body")
    metal(b, "crestin", slab([(0, -0.012), (0.012, -0.03), (0, -0.075), (-0.012, -0.03)], c + (0, -0.004, 0), X, Zz, 0.03), SILVER, "body")
    V, F = ell(c + (0, -0.014, 0.014), (0.0165, 0.012, 0.021), sub=3); b.add("stone", (V, F), None, "body", tint=ramp((c[2] + 0.035 - V[:, 2]) / 0.042, [(0, BLUEL), (1, BLUE)]), fuse=False, glow=GLOW)


def _oval(u, v, rows, y, dy, n):
    v = np.asarray(v, float); s = np.linspace(0, 1, len(rows)); z, r = np.interp(v, s, [q[0] for q in rows]), np.interp(v, s, [q[1] for q in rows]); a = 2 * math.pi * np.minimum(np.asarray(u, float), 0.99999)
    e = (np.abs(np.sin(a)) ** n + np.abs(np.cos(a)) ** n) ** (1 / n); return np.stack([np.sin(a) / e * r, y + np.cos(a) / e * r * dy, z], -1)


# ==== the collar, the mantle and the shoulders ========================================================================================
def ring_at(a, rows):
    """a in degrees from straight ahead: the rows' (angle: value) looked up by how far round it is."""
    return np.interp(np.abs((a + 180) % 360 - 180), *zip(*rows))


COLLAR_TOP = [(16, 0.815), (32, 0.86), (55, 0.915), (85, 0.965), (120, 1.008), (180, 1.022)]


def collar_at(u, v):
    a = 15 + 330 * u; q = np.radians(a); top = ring_at(a, COLLAR_TOP); low = ring_at(a, [(15, 0.79), (60, 0.822), (120, 0.828), (180, 0.822)]); r0, r1 = 0.112, ring_at(a, [(15, 0.132), (45, 0.15), (90, 0.166), (180, 0.178)])
    h = np.asarray(v, float); r = r0 + (r1 - r0) * h ** 0.8; return np.stack([np.sin(q) * r, 0.006 - np.cos(q) * r * ring_at(a, [(0, 1.08), (90, 1), (180, 0.95)]), low + (top - low) * h], -1)


def mantle_at(u, v):
    a = 9 + 342 * u; q = np.radians(a); r = ring_at(a, [(9, 0.165), (40, 0.2), (75, 0.245), (110, 0.24), (150, 0.19), (180, 0.18)]); z = ring_at(a, [(9, 0.725), (28, 0.735), (50, 0.782), (80, 0.815), (120, 0.81), (155, 0.76), (180, 0.735)])
    z0 = ring_at(a, [(9, 0.812), (30, 0.838), (90, 0.852), (180, 0.848)]); h = np.asarray(v, float); rr = 0.113 + (r - 0.113) * h ** 0.85; return np.stack([np.sin(q) * rr, 0.004 - np.cos(q) * rr * 0.86, z0 + (z - z0) * h ** 1.5], -1)


def add_mantle(b):
    U = np.linspace(0, 1, 53)
    panels(b, "collar", collar_at, tuple(np.linspace(0.06, 0.94, 14)), (), SAGE, "body", thick=0.013, w=0.0022, inner=STEEL)
    metal(b, "collarrim", tube(collar_at(U, np.ones(53)), [0.0088] * 53, seg=8, per=1), SILVER, "body")
    panels(b, "mantle", mantle_at, tuple(np.linspace(0.05, 0.95, 20)), (0.62,), STEEL, "body", thick=0.014, w=0.0018)
    metal(b, "mantlerim", tube(np.vstack([mantle_at(np.zeros(4), np.linspace(0, 0.9, 4)), mantle_at(U, np.ones(53)), mantle_at(np.ones(4), np.linspace(0.9, 0, 4))]), [0.0075] * 61, seg=8, per=1), SILVER, "body")
    # the shoulders: white wings of plate from under the mantle, a gold edge, a needle on each
    def wing(u, v):
        a = np.radians(38 + 108 * u); r = 0.2 + 0.115 * v * np.sin(np.pi * np.clip(0.1 + 0.8 * u, 0, 1)) ** 0.6; z = 0.822 - 0.012 * v - 0.055 * np.abs(2 * u - 1) ** 2.0 - 0.03 * v ** 2; return np.stack([np.sin(a) * r, -np.cos(a) * r * 0.92, z], -1)
    panels(b, "wing", wing, (0.2, 0.4, 0.6, 0.8), (0.55,), WHITE, "body", thick=0.014, w=0.005, mirror=True, joint=0.55)
    metal(b, "wingrim", tube(wing(np.linspace(0, 1, 21), np.ones(21)), [0.0095] * 21, seg=8, per=1), GOLD, "body", True)
    p = np.array((0.205, 0.0, 0.828)); metal(b, "needlebase", lathe(p, (0, 0, 1), [(0, 0), (0.021, 0.0), (0.016, 0.012), (0.011, 0.03), (0, 0.03)], seg=14), GOLD, "body", True)
    metal(b, "needle", lathe(p, (0, 0, 1), [(0, 0.028), (0.009, 0.028), (0.015, 0.038), (0.009, 0.046), (0.0085, 0.056), (0.0135, 0.063), (0.0075, 0.072), (0.0045, 0.1), (0, 0.128)], seg=12), SILVER, "body", True)


# ==== the arms ======================================================================================================================
S_, D_ = np.array((0.212, 0.0, 0.782)), None
HAND = np.array((0.432, -0.062, 0.3)); D_ = unit(*(HAND - S_)); LEN = float(np.linalg.norm(HAND - S_))


def add_arms(b):
    A = "arm{s}"; x_, y_ = axes(D_); o = unit(*(np.array((1.0, -0.15, 0.3)) - D_ * (np.array((1.0, -0.15, 0.3)) @ D_))); f = np.cross(D_, o)
    metal(b, "ball", ell(S_ + (0.004, 0, 0.0), (0.058, 0.056, 0.054), sub=3), SAGE, A, True)
    n = unit(0.8, -0.56, 0.12); b.add("lens", ell(S_ + n * 0.052, (0.014, 0.014, 0.014), sub=2), BLUE, A, fuse=False, mirror=True, glow=GLOW); metal(b, "lensrim", torus(S_ + n * 0.05, n, 0.0165, 0.0048, seg=16, rseg=6), SILVER, A, True)
    L = LEN; pr = lambda *q: [(r, t * L) for r, t in q]
    stage(b, "piston", S_, D_, pr((0, 0.05), (0.041, 0.05), (0.041, 0.7), (0, 0.7)), DARK, A)
    for i in range(6):                                           # its rods, seen between the sleeves
        q = 2 * math.pi * i / 6; w = (x_ * math.cos(q) + y_ * math.sin(q)) * 0.043; metal(b, f"rod{i}", tube([S_ + w + D_ * L * 0.06, S_ + w + D_ * L * 0.69], [0.0072, 0.0072], seg=6, per=1), STEEL, A, True)
    stage(b, "cuff", S_, D_, pr((0, 0.085), (0.048, 0.085), (0.0505, 0.1), (0.0505, 0.15), (0.046, 0.16), (0, 0.16)), STEEL, A)
    stage(b, "stagea", S_, D_, pr((0, 0.155), (0.052, 0.155), (0.055, 0.165), (0.067, 0.315), (0.067, 0.325), (0, 0.325)), WHITE, A)
    stage(b, "stageaj", S_, D_, pr((0.03, 0.31), (0.0705, 0.31), (0.0715, 0.342), (0.066, 0.35), (0.03, 0.35), (0.03, 0.31)), SAGE, A)
    stage(b, "stageb", S_, D_, pr((0, 0.4), (0.062, 0.4), (0.0655, 0.412), (0.0815, 0.6), (0.0815, 0.61), (0, 0.61)), WHITE, A)
    stage(b, "stagebj0", S_, D_, pr((0.03, 0.385), (0.065, 0.385), (0.0675, 0.4), (0.066, 0.42), (0.03, 0.42), (0.03, 0.385)), STEEL, A)
    stage(b, "stagebj", S_, D_, pr((0.03, 0.6), (0.085, 0.6), (0.086, 0.632), (0.079, 0.642), (0.03, 0.642), (0.03, 0.6)), STEEL, A)
    stage(b, "stagec", S_, D_, pr((0, 0.69), (0.08, 0.69), (0.087, 0.704), (0.0915, 0.8), (0.0918, 0.803), (0.0955, 0.9), (0, 0.9)), SAGE, A, marks=(0.8 * L, 0.803 * L))
    stage(b, "stagecj", S_, D_, pr((0.03, 0.685), (0.0865, 0.685), (0.09, 0.7), (0.088, 0.716), (0.03, 0.716), (0.03, 0.685)), STEEL, A)
    stage(b, "stagecs", S_, D_, pr((0, 0.89), (0.098, 0.89), (0.099, 0.965), (0.09, 0.985), (0.072, 0.985), (0.06, 0.96), (0, 0.96)), STEEL, A)
    stage(b, "nozzle", S_, D_, pr((0, 0.95), (0.044, 0.95), (0.046, 1.0), (0.052, 1.005), (0.05, 1.035), (0.056, 1.04), (0.058, 1.1), (0.05, 1.1), (0.04, 1.04), (0, 1.03)), SILVER, A)
    # four fins on the drum, long and swept past its end, and one on the first sleeve
    for i, q in enumerate((35, 125, 215, 305)):
        g = o * math.cos(math.radians(q)) + f * math.sin(math.radians(q)); O = [(0.082, 0.76 * L), (0.104, 0.82 * L), (0.152, 0.94 * L), (0.156, 1.07 * L), (0.13, 1.0 * L), (0.1, 0.985 * L), (0.084, 0.96 * L)]
        metal(b, f"fin{i}", slab(O, S_, g, D_, 0.016), SILVER if i % 2 else WHITE, A, True)
    metal(b, "finlet", slab([(0.05, 0.25 * L), (0.066, 0.3 * L), (0.088, 0.17 * L), (0.094, 0.06 * L), (0.075, 0.12 * L)], S_, o, D_, 0.014), SAGE, A, True)


# ==== the ring, the skirt, the engines =================================================================================================
def add_ring(b):
    """The station: ten panels, white above with their joints drawn, a dark truss between two white rails at the rim."""
    c = np.array((0, 0.0, 0.557)); n = unit(0, -0.08, 1); x = np.array([1.0, 0, 0]); y = np.cross(n, x); N = 10; R0, R1, H = 0.158, 0.24, 0.022
    # its panels slope outward like a dish turned over: level, the ring would be a line to cameras that look ten degrees down
    P = lambda a, r, h: c + (x * np.cos(a)[..., None] + y * np.sin(a)[..., None]) * r + n * (np.asarray(h) + 0.014 - 0.36 * (np.asarray(r) - R0))[..., None]
    for i in range(N):
        a0, a1 = 2 * math.pi * (i + 0.06) / N, 2 * math.pi * (i + 0.94) / N; A = np.linspace(a0, a1, 9)
        prof = [(R0, -H), (R0 - 0.002, H - 0.004), (R0 + 0.004, H), (R1 - 0.005, H), (R1, H - 0.004), (R1 + 0.001, 0.007), (R1 - 0.011, 0.006), (R1 - 0.011, -0.007), (R1, -0.008), (R1, -H), (R1 - 0.005, -H - 0.002)]
        G = np.array([[P(a, r, h) for r, h in prof] for a in A]); V, F = ex.solid(G); C = tone(V, F, WHITE); m = len(prof)
        for j in (6, 7):
            C[np.arange(9) * m + j] = srgb(DARK[0])
        b.add(f"panel{i}", (V, F), None, "body", tint=C, fuse=False, surface="metal")
        for j, (r0, r1, k0, k1) in enumerate(((R0 + 0.008, R1 - 0.008, 0.333, 0.333), (R0 + 0.008, R1 - 0.008, 0.667, 0.667), (0.199, 0.2005, 0.05, 0.95))):
            w = 0.0022; A2 = np.linspace(a0 + (a1 - a0) * k0, a0 + (a1 - a0) * k1, 7 if j == 2 else 2)
            if j < 2:
                t = np.array([-w, w]) / 0.2; q = a0 + (a1 - a0) * k0; Q = [P(q - w / r, r, H + h) for r in (r0, r1) for h in (-0.004, 0.0015)] + [P(q + w / r, r, H + h) for r in (r0, r1) for h in (-0.004, 0.0015)]; V, F = hull(Q)
            else:
                V, F = ex.solid(np.array([[P(a, 0.198, H - 0.004), P(a, 0.198, H + 0.0015), P(a, 0.202, H + 0.0015), P(a, 0.202, H - 0.004)] for a in A2]))
            b.add(f"joint{i}{j}", (V, F), "#7C8489", "body", fuse=False, surface="metal")
    a = np.linspace(0, 2 * math.pi, 49)[:-1]; from_ = [P(q, (R0 + R1) / 2, 0.0) for q in a]
    metal(b, "ringcore", torus(c, n, (R0 + R1) / 2, 0.0155, seg=48, rseg=8), DARK, "body")
    for i, q in enumerate((40, 140, 220, 320)):                  # four struts to the hips
        q = math.radians(q); metal(b, f"strut{i}", tube([P(q, 0.06, 0.0), P(q, 0.165, 0.0)], [0.009, 0.009], seg=8, per=1), STEEL, "body")


def add_skirt(b):
    def at(u, v, more=0.0):
        a = np.radians(15 + 330 * np.asarray(u, float)); v = np.asarray(v, float); r = np.interp(v, [0, 0.3, 0.65, 1], [0.078, 0.122, 0.17, 0.208]) + more + 0.004 * np.abs(np.sin(a * 5)); z = 0.585 - 0.255 * v + 0.012 * v * np.cos(a * 5); return np.stack([np.sin(a) * r, 0.006 - np.cos(a) * r * 0.92, z], -1)
    panels(b, "skirt", at, (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9), (), STEEL, "body", thick=0.013, w=0.0025, inner=DARK)
    U = np.linspace(0, 1, 61); band = lambda u, v: at(u, 0.885 + 0.1 * v, 0.0075); (V, F), _ = quilt(band, np.linspace(0, 1, 61), np.linspace(0, 1, 3), 0.009, lambda u, v: np.zeros((len(u), 3))); metal(b, "hem", (V, F), GOLD, "body")
    metal(b, "hemrim", tube(np.vstack([at(np.zeros(5), np.linspace(0.05, 0.96, 5)), at(U, np.ones(61)), at(np.ones(5), np.linspace(0.96, 0.05, 5))]), [0.0072] * 71, seg=6, per=1), SILVER, "body")
    metal(b, "tabard", hull([(x * s, y, z) for s in (1, -1) for x, y, z in ((0.03, -0.1, 0.53), (0.056, -0.186, 0.31), (0.05, -0.18, 0.285), (0.02, -0.02, 0.5), (0.04, -0.1, 0.285))]), SAGE, "body")
    c = np.array((0, -0.192, 0.335)); metal(b, "tabardmark", slab([(-0.04, -0.018), (0, 0.032), (0.04, -0.018), (0.04, -0.03), (0, 0.014), (-0.04, -0.03)], c, (1, 0, 0), unit(0, 0.36, 1), 0.012), GOLD, "body")
    E = [((0.0, -0.118, 0.35), 0.056, 0.252, 7), ((0.118, -0.028, 0.358), 0.05, 0.236, 6), ((-0.118, -0.028, 0.358), 0.05, 0.226, 6), ((0.072, 0.108, 0.358), 0.05, 0.236, 6), ((-0.072, 0.108, 0.358), 0.05, 0.218, 6)]
    for i, (p, r, L, n) in enumerate(E):
        p = np.array(p); d = unit(p[0] * 0.5, p[1] * 0.4, -1); prof = [(0, 0)]
        for j in range(5):
            q = r * (0.8 + 0.055 * j); prof += [(q, 0.024 * j), (q * 1.05, 0.024 * j + 0.012), (q, 0.024 * j + 0.0235)]
        prof += [(r * 0.86, 0.119), (r * 0.7, 0.09), (0, 0.09)]; stage(b, f"engine{i}", p, d, prof, SILVER if i == 0 else STEEL, "body", seg=20, mirror=False)
        jet(b, f"jet{i}", p + d * 0.1, d, r * 1.0, L, "body", tongues=n, seed=i + 3)


# ==== the head =======================================================================================================================
H = np.array([0.0, -0.032, 0.918])


def add_head(b):
    P = lambda x, y, z: H + np.array([x, y, z])
    b.add("skull", ell(H, (0.069, 0.07, 0.074), deform=boxy(2.3)), DARK[0], "head"); b.add("jaw", ell(P(0, -0.022, -0.044), (0.042, 0.044, 0.04)), DARK[0], "head")
    metal(b, "neck", lathe((0, 0.0, 0.79), unit(0, -0.12, 1), [(0, 0), (0.05, 0), (0.05, 0.03), (0.044, 0.034), (0.044, 0.1), (0, 0.1)], seg=20), DARK, "head")
    # the dome, and the spire on it: sage, white with gold at its foot, a steel bell and a needle
    metal(b, "dome", lathe(P(0, 0.012, 0.028), (0, 0.04, 1), [(0, -0.05), (0.074, -0.05), (0.076, 0.0), (0.068, 0.026), (0.052, 0.046), (0.034, 0.06), (0, 0.06)], seg=28), SAGE, "head")
    metal(b, "spirefoot", lathe(P(0, 0.014, 0.082), (0, 0.03, 1), [(0, 0), (0.037, 0.0), (0.035, 0.012), (0.026, 0.024), (0, 0.024)], seg=18), GOLD, "head")
    metal(b, "spire", lathe(P(0, 0.0145, 0.1), (0, 0.02, 1), [(0, 0), (0.026, 0.0), (0.02, 0.025), (0.0145, 0.046), (0.026, 0.05), (0.0275, 0.055), (0.014, 0.068), (0.0095, 0.074), (0.0085, 0.09), (0, 0.118)], seg=18), SILVER, "head")


def add_mask(b, tree):
    at = caster(tree, lambda u, v: (np.array([u * 1.5, -0.6, H[2] + v]), unit(-u * 1.35, 1, 0)))
    kw = dict(fuse=False, surface="metal")
    def plate(name, O, m, lift=0.008):
        V, F = cutout(at, O, lift, 0.016, 0.014); b.add(name, (V, F), None, "head", tint=tone(V, F, m), **kw)
    for s in (1, -1):
        q = lambda O: [(x * s, z) for x, z in O]
        plate(f"cheek{s}", q([(0.0085, -0.018), (0.022, -0.02), (0.052, -0.004), (0.062, -0.012), (0.06, -0.05), (0.04, -0.082), (0.014, -0.102), (0.0095, -0.06)]), SILVER)
        plate(f"brow{s}", q([(0.004, 0.012), (0.004, 0.044), (0.03, 0.056), (0.064, 0.056), (0.066, 0.034), (0.042, 0.03), (0.018, 0.016), (0.006, -0.004)]), SILVER, 0.012)
        # gold horns up from the temples, and a steel guard at each ear
        p = P0 = H + np.array([0.058 * s, -0.052, 0.036]); metal(b, f"horn{s}", lick([p, p + (0.022 * s, 0.002, 0.008), p + (0.036 * s, 0.006, 0.034), p + (0.03 * s, 0.01, 0.072)], [0.011, 0.012, 0.0095, 0.0015], (0, 1, 0), 0.9), GOLD, "head")
        q0 = H + np.array([0.07 * s, -0.02, 0.0]); metal(b, f"ear{s}", hull([q0 + np.array([x * s, y, z]) for x, y, z in ((0, -0.03, 0.02), (0, 0.03, 0.026), (0, -0.026, -0.022), (0, 0.02, -0.018), (0.014, -0.02, 0.012), (0.016, 0.03, 0.03), (0.02, 0.052, 0.052))]), WHITE, "head")
        b.add(f"earlamp{s}", ell(q0 + (0.013 * s, -0.012, 0.004), (0.006, 0.016, 0.009), sub=2), BLUE, "head", fuse=False, glow=GLOW)
    c = H + np.array([0, -0.0905, 0.044]); O = [(0, 0.058), (0.012, 0.03), (0.03, 0.036), (0.022, 0.008), (0.014, -0.012), (0, -0.032)]; metal(b, "tiara", slab(O + [(-x, y) for x, y in O[-2:0:-1]], c, (1, 0, 0), unit(0, 0.3, 1), 0.016), GOLD, "head")
    b.add("tiarastone", ell(c + (0, -0.01, 0.003), (0.0115, 0.008, 0.0145), sub=2), BLUE, "head", fuse=False, glow=GLOW)


def eyes(b, tree, g):
    """Slits of blue light deep between the brow plates and the cheeks."""
    E = [so.Face(tree, g(H + np.array([0.036, -0.06, 0.008])), (0.42, -0.9, 0.04), s) for s in (1, -1)]; half = (0.0365, 0.02); a, h = half
    O = [(u * a, v * h) for u, v in ((-1.0, -0.55), (-0.3, 0.12), (0.45, 0.75), (1.05, 0.95), (0.85, -0.1), (0.3, -0.75), (-0.45, -0.95))]
    look = lambda u, v: ramp(np.hypot(u / a, v / h * 0.8), [(0, "#F4FEFF"), (0.5, BLUEL), (1.1, "#4FB4FF")])
    def lay(state):
        for f, sd in zip(E, "RL"):
            so.eye(b, f, "eye" + sd, state, [(O, look, GLOW, 0.0105)], half, INK if state in ("Open", "Fierce") else "#5FC0FF", brow=(0.25, 0.55), line=0.34, fine=0.006, surface="metal")
    sibling("raitenko").states(b, lay)


def ease_arms(ob, share):
    """The clips throw the arms straight ahead; these are as heavy as the body, and follow in a share, whole."""
    sibling("aurelias").ease(ob, {"arm": share})


def celestrata(src, out):
    k = Kit(src, coat="metal"); b = Bird(k)
    add_trunk(b); add_head(b); tree = b.skin(0.0058)
    add_mask(b, tree)
    # the face stands deep in a collar: it is made a quarter larger, and its spire only lifted
    g = b.grow((0, -0.01, 0.87), 1.24, keep=("neck", "spire"))
    for p in k.parts:
        if p["name"].startswith("spire"):
            p["V"] = p["V"] + np.array([0, 0.002, 0.03])
    tree = b.skin(0.0058); add_mantle(b); add_arms(b); add_ring(b); add_skirt(b)
    ob = b.build(voxel=0.0058, smooth=3, band=0.004, wband=0.03); ease_arms(ob, 0.5)
    eyes(b, tree, g)
    k.export(out)


if __name__ == "__main__":
    celestrata(*args())
