# Urngeist (No. 2855 of our own, grown from Polteageist) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/urngeist.py -- <the export's Urngeist.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2855-Urngeist.jpg) and its three views: Polteageist's pot grown into a
# tall tea urn of pale china on a turned foot, blue and gold scrolls round its shoulder and its base, the broken spout
# kept, and below it its new feature, a brass tap with a cross for a handle; out of its open mouth the tea's ghost, a
# great violet flame of a head with lit slanted eyes and a ragged grin, two long hands of vapour, the lid pushed off at a
# tilt and a darker, magenta-hearted fire pouring up behind it; and two chipped cups that float at its sides, each filled
# by a stream of the same tea. The skeleton is one bone: everything is the body's, and it hovers as its export does.
# For others: vessel (a turned pot with a colour at each height), broken (a pipe with a snapped mouth), lick (a tongue of
# vapour whose colour runs along it), scrolls (a painter's hanging flower), cup, tap.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, torus, srgb, inside, smoothstep, unit, spline, frames, axes, outward, sibling, args

Bird = sibling("glacirune").Bird
ex = sibling("excavabbit"); eyes_of, lit, solid, ramp = ex.eyes_of, ex.lit, ex.solid, ex.ramp
cutout = sibling("totemsight").cutout
ca = sibling("carillone"); Turned, stroke, drop = ca.Turned, ca.stroke, ca.drop
Face = sibling("somnarna").Face

CHINA, SHADOW, LILAC, INNER = "#BFCBD3", "#9AA1BC", "#8E8CAE", "#6D6684"
BLUE, GOLD, GOLDLT, STAIN = "#6A80BA", "#A98A4C", "#C8AC68", "#A89C90"
BRASS = ("#46331A", "#836838", "#B9985A")
GHOST, PALE, FOLD, TEA = "#8262A8", "#A98FC8", "#65488C", "#5B3A80"
DARK, WINE, ROSE = "#46266E", "#7C3480", "#B84C8E"
LIGHT, INK = "#F4DEFC", "#3C2358"
GLOW, BURN = (0.8, 0.6, 0.9), (0.46, 0.2, 0.45)
CAM = (0.515, -0.845, 0.17)

URN = [(0.0980, 0.094), (0.1020, 0.100), (0.1030, 0.118), (0.0960, 0.134), (0.0780, 0.150), (0.0580, 0.172), (0.0545, 0.190), (0.0660, 0.202), (0.0800, 0.207), (0.0815, 0.215), (0.0960, 0.221), (0.1180, 0.232), (0.1290, 0.252), (0.1300, 0.300), (0.1300, 0.400), (0.1300, 0.470), (0.1275, 0.496), (0.1170, 0.520), (0.1020, 0.536), (0.0985, 0.545), (0.1060, 0.553), (0.1140, 0.561), (0.1155, 0.570), (0.1110, 0.577)]


def vessel(b, name, prof, c, d, colour, seg=56, per=3, inner=None, surface="shell"):
    """A turned pot about c along d: prof is (radius, height) up its outside, colour(h, a) gives each point's; inner (radius,
    height) rows run on down its inside in the colour INNER to a floor."""
    P = spline([(r, h, 0) for r, h in prof], per=per)[:, :2]; m = len(P); inn = np.array(inner if inner else []).reshape(-1, 2); Q = np.vstack([P, inn]); d = unit(*d); x, y = axes(d)
    a = np.linspace(0, 2 * math.pi, seg, endpoint=False); R = np.array([np.array(c) + d * h + (np.cos(a)[:, None] * x + np.sin(a)[:, None] * y) * r for r, h in Q]); V, F = solid(R)
    C = np.vstack([colour(np.full(seg, h), a) for _, h in P] + [np.tile(srgb(INNER), (seg, 1))] * len(inn)); b.add(name, (V, F), None, "body", tint=np.vstack([C, C[:1], C[-1:]]), fuse=False, surface=surface)


def lick(b, name, pts, radii, stops, f=0.62, face=CAM, n=20, seg=9, glow=None, swirl=0.0):
    """A tongue of vapour: a tapering strand flattened across face, its colour running along it."""
    L = spline(pts, n=n); t = np.linspace(0, 1, n); V, F = tube(L, np.interp(t, np.linspace(0, 1, len(radii)), radii), seg=seg, per=1); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); c = unit(*face); q = V - L[j]
    V = V - np.outer((q @ c) * (1 - f), c); u = np.clip((q @ np.array([0, 0, 1.0])) / max(max(radii), 1e-6), -1, 1)
    b.add(name, outward((V, F)), None, "body", tint=np.clip(ramp(t[j], stops) * (1 + 0.10 * u)[:, None], 0, 1), fuse=False, glow=glow, surface="skin")


# ==== the urn ================================================================================================================
def around(deg):
    return math.radians(deg) * 0.13


def add_urn(b):
    def china(h, a):
        t = np.interp(h, [0.094, 0.135, 0.175, 0.205, 0.24, 0.34, 0.50, 0.545, 0.577], [0.35, 0.15, 0.75, 0.55, 0.30, 0.0, 0.0, 0.40, 0.05]); return srgb(CHINA) * (1 - t)[:, None] + srgb(SHADOW) * t[:, None]
    vessel(b, "urn", URN, (0, 0, 0), (0, 0, 1), china, inner=[(0.1040, 0.574), (0.0960, 0.560), (0.0930, 0.550)])
    for i, (r, z, w) in enumerate(((0.1305, 0.482, 0.0034), (0.1225, 0.2350, 0.0034), (0.1025, 0.1235, 0.0032), (0.1135, 0.5745, 0.0042))):
        b.add(f"gold{i}", torus((0, 0, z), (0, 0, 1), r, w, seg=56, rseg=6), GOLD, "body", fuse=False, surface="metal")
    b.add("tea", outward(lathe((0, 0, 0.552), (0, 0, 1), [(0, 0), (0.0965, 0), (0.0965, 0.010), (0.05, 0.016), (0, 0.018)], seg=36)), TEA, "body", fuse=False, surface="skin")


def scrolls(b, T, name, u, z, s, up, tones=(BLUE, GOLD), fine=0.014, wide=1.0):
    """The painter's hanging flower: a palmette of five petals and to each side of it a vine that rolls into two curls."""
    ink = lambda n, O, c: b.add(f"{name}{n}", cutout(lambda a, h, l: T.at(a, h, l), [(u + x * s, z + y * s * up) for x, y in O], 0.0028, 0.006, fine), c, "body", fuse=False, surface="shell")
    turn = lambda O, a: [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for x, y in O]
    for i, (a, L, w) in enumerate(((0, 0.50, 0.105), (0.62, 0.40, 0.090), (-0.62, 0.40, 0.090), (1.25, 0.30, 0.075), (-1.25, 0.30, 0.075))):
        ink(f"petal{i}", turn([(x, y) for x, y in drop(0, 0.10 + L / 2, w, L / 2, 12)], a), tones[1] if i % 2 == 0 else tones[0])
    for g in (1, -1):
        ink(f"vine{g}", stroke([(0.16 * g, 0.02), (0.46 * g, 0.20), (0.78 * g, 0.16), (1.08 * g * wide, -0.06), (1.42 * g * wide, -0.02)], [0.10, 0.12, 0.12, 0.10, 0.03], n=16), tones[0])
        ink(f"curl{g}", stroke([(0.60 * g, 0.20), (0.74 * g, 0.44), (0.98 * g, 0.46), (1.02 * g, 0.28), (0.88 * g, 0.24)], [0.09, 0.11, 0.10, 0.09, 0.06], n=16), tones[0])
        ink(f"leaf{g}", stroke([(1.00 * g * wide, 0.00), (1.14 * g * wide, 0.20), (1.32 * g * wide, 0.26)], [0.10, 0.10, 0.02], n=10), tones[1])
        ink(f"tail{g}", stroke([(0.36 * g, 0.12), (0.44 * g, -0.10), (0.62 * g, -0.16)], [0.08, 0.08, 0.02], n=10), tones[1])


def add_paint(b):
    T = Turned((0, 0, 0), (0, 0, 1), [(r, z) for r, z in URN[11:18]], 0.13)
    for i, a in enumerate((52, 128, 204, 280)):
        scrolls(b, T, f"high{i}", around(a), 0.462, 0.066, -1); scrolls(b, T, f"low{i}", around(a), 0.254, 0.066, 1)
    # hair cracks and an old stain; the potter's stamp on the foot
    for i, P in enumerate(([(100, 0.440), (96, 0.415), (101, 0.398), (97, 0.380)], [(20, 0.330), (25, 0.350), (22, 0.372)])):
        b.add(f"crack{i}", outward(tube([T.at(around(a), z, 0.0004) for a, z in P], [0.0010, 0.0017, 0.0017, 0.0006][:len(P)], seg=5, per=3)), LILAC, "body", fuse=False, surface="shell")
    W = Turned((0, 0, 0), (0, 0, 1), [(r, z) for r, z in URN[2:6]], 0.09); u0, z0 = 0.075, 0.1475
    ring = lambda r, w: [(u0 + (r + w) * math.cos(q), z0 + (r + w) * 0.8 * math.sin(q)) for q in np.linspace(0, 6.0, 17)] + [(u0 + r * math.cos(q), z0 + r * 0.8 * math.sin(q)) for q in np.linspace(6.0, 0, 17)]
    b.add("stamp", cutout(lambda a, h, l: W.at(a, h, l), ring(0.0165, 0.0034), 0.0024, 0.005, 0.01), "#7C7F92", "body", fuse=False, surface="shell"); b.add("stampbar", cutout(lambda a, h, l: W.at(a, h, l), [(u0 - 0.010, z0 - 0.003), (u0 + 0.010, z0 - 0.003), (u0 + 0.010, z0 + 0.003), (u0 - 0.010, z0 + 0.003)], 0.0024, 0.005, 0.01), "#7C7F92", "body", fuse=False, surface="shell")



def broken(b, name, pts, radii, colour, inside_, jag=0.010, seg=20, deep=5, seed=1):
    """A pipe whose mouth is snapped off: a jagged lip and the dark of its bore behind it."""
    L = spline(pts, n=24); T, X, Y = frames(L); r = np.interp(np.linspace(0, 1, 24), np.linspace(0, 1, len(radii)), radii); a = np.linspace(0, 2 * math.pi, seg, endpoint=False); rs = np.random.RandomState(seed)
    teeth = np.where(np.arange(seg) % 3 == 0, 1.0, np.where(np.arange(seg) % 3 == 1, 0.1, -0.7)) * jag * rs.uniform(0.6, 1.3, seg); ring = lambda i, k, off=0.0: L[i] + (np.cos(a)[:, None] * X[i] + np.sin(a)[:, None] * Y[i]) * r[i] * k + T[i] * (off if np.isscalar(off) else off[:, None])
    R = [ring(i, 1.0) for i in range(23)] + [ring(23, 1.02, teeth), ring(23, 0.80, teeth - 0.001)] + [ring(23 - i, 0.76, 0.0) for i in range(1, deep)]; V, F = solid(np.array(R)); n = len(R); t = np.concatenate([np.repeat(np.arange(n), seg), [0, n - 1]])
    C = np.where((t >= 25)[:, None], srgb(inside_), srgb(colour)); C[t == 24] = srgb(SHADOW); g = np.clip(1 - t / 8.0, 0, 1)[:, None] * 0.35; C = C * (1 - g) + srgb(SHADOW) * g
    b.add(name, (V, F), None, "body", tint=C, fuse=False, surface="shell"); return L


def add_spout(b):
    q = math.radians(-8); o = np.array([math.sin(q), -math.cos(q), 0]); P = lambda r, z: o * r + np.array([0, 0, z])
    broken(b, "spout", [P(0.100, 0.398), P(0.138, 0.408), P(0.172, 0.442), P(0.190, 0.492), P(0.214, 0.526), P(0.246, 0.536)], [0.046, 0.044, 0.034, 0.025, 0.0245, 0.031], CHINA, INNER)
    s = np.cross(o, (0, 0, 1.0))
    for i, L in enumerate(([P(0.196, 0.516) + s * 0.0245, P(0.186, 0.494) + s * 0.0258, P(0.186, 0.474) + s * 0.0285, P(0.176, 0.462) + s * 0.0305],)):
        for g in (1, -1):
            b.add(f"spoutcrack{i}{g}", outward(tube([p - s * (0 if g > 0 else 2 * ((p @ s) - 0)) for p in L], [0.0012, 0.0018, 0.0018, 0.0006], seg=5, per=2)), LILAC, "body", fuse=False, surface="shell")


def tap(b, o, z, r0, s=1.0):
    """A brass tap let into a wall: o the way it runs out, z its height, r0 where the wall is: a flange, a pipe, the valve with
    its cross, and the nose turned down."""
    o = unit(*o); up = np.array([0, 0, 1.0]); x = np.cross(o, up); P = lambda r, h=0.0, e=0.0: o * (r0 + r * s) + up * (z + h * s) + x * e * s
    def put(n, shape):
        V, F = shape; b.add("tap" + n, (V, F), None, "body", tint=lit(V, F, BRASS), fuse=False, surface="metal")
    put("flange", outward(lathe(P(-0.006), o, [(0, 0), (0.026 * s, 0), (0.0285 * s, 0.006 * s), (0.024 * s, 0.012 * s), (0.016 * s, 0.015 * s), (0, 0.016 * s)], seg=20)))
    put("pipe", outward(tube([P(0), P(0.030), P(0.060), P(0.083, -0.004), P(0.095, -0.022), P(0.096, -0.044)], np.array([0.0120, 0.0115, 0.0130, 0.0135, 0.0130, 0.0135]) * s, seg=12, per=4)))
    put("nose", outward(lathe(P(0.096, -0.040), -up, [(0, 0), (0.0145 * s, 0), (0.0165 * s, 0.006 * s), (0.0165 * s, 0.013 * s), (0.0105 * s, 0.013 * s), (0, 0.010 * s)], seg=16)))
    put("valve", outward(lathe(P(0.052, -0.018), up, [(0, 0), (0.0150 * s, 0), (0.0180 * s, 0.006 * s), (0.0180 * s, 0.026 * s), (0.0135 * s, 0.034 * s), (0.0100 * s, 0.038 * s), (0.0100 * s, 0.052 * s), (0.0135 * s, 0.056 * s), (0.0135 * s, 0.064 * s), (0, 0.068 * s)], seg=16)))
    put("bar", outward(tube([P(0.052, 0.044, -0.034), P(0.052, 0.044, 0), P(0.052, 0.044, 0.034)], np.array([0.0078, 0.0070, 0.0078]) * s, seg=10, per=2))); put("cross", outward(tube([P(0.030, 0.044), P(0.074, 0.044)], np.array([0.0070, 0.0070]) * s, seg=10, per=2)))
    for i, p in enumerate((P(0.052, 0.044, -0.037), P(0.052, 0.044, 0.037), P(0.028, 0.044), P(0.076, 0.044))):
        put(f"ball{i}", outward(ell(p, (0.0100 * s,) * 3, sub=2)))


def add_lid(b):
    c, d = np.array([0.070, 0.034, 0.640]), unit(0.30, 0.62, 0.70); china = lambda h, a: np.tile(srgb(CHINA), (len(h), 1))
    b.add("lid", outward(lathe(c, d, [(0, 0.030), (0.070, 0.004), (0.080, -0.004), (0.090, -0.004), (0.0935, 0.002), (0.0925, 0.012), (0.082, 0.016), (0.080, 0.026), (0.070, 0.038), (0.050, 0.050), (0.026, 0.056), (0, 0.057)], seg=36)), CHINA, "body", fuse=False, surface="shell")
    b.add("lidinner", outward(lathe(c, d, [(0, 0.026), (0.040, 0.018), (0.068, 0.0025), (0.080, -0.0055), (0.080, 0.0), (0, 0.034)], seg=32)), INNER, "body", fuse=False, surface="shell")
    for i, (r, h) in enumerate(((0.0935, 0.006), (0.0805, 0.021))):
        b.add(f"lidgold{i}", torus(c + d * h, d, r, 0.0032, seg=40, rseg=6), GOLD, "body", fuse=False, surface="metal")
    b.add("knob", outward(lathe(c, d, [(0, 0.050), (0.017, 0.052), (0.0125, 0.060), (0.0125, 0.066), (0.023, 0.071), (0.0250, 0.079), (0.019, 0.087), (0, 0.090)], seg=20)), CHINA, "body", fuse=False, surface="shell")


def cup(b, tag, c, d, R, away, seed):
    """A china teacup about its rim's middle c, d up out of it: gold lip, tea in it, a looped handle on the side away, a band of
    scrolls and a crack down from a nick in its lip."""
    c = np.array(c, float); d = unit(*d); h = np.array(away, float); h = unit(*(h - d * (h @ d)))
    prof = [(0.0, -1.18), (0.46, -1.18), (0.50, -1.10), (0.44, -1.02), (0.62, -0.90), (0.84, -0.62), (0.95, -0.30), (1.02, -0.04), (1.02, 0.02)]; prof = [(r * R, z * R) for r, z in prof]
    b.add("cup" + tag, outward(lathe(c, d, prof[:1] + [p for p in prof[1:]] + [(0.93 * R, 0.02 * R), (0.88 * R, -0.16 * R), (0, -0.16 * R)], seg=32)), CHINA, "body", fuse=False, surface="shell")
    b.add("cuptea" + tag, outward(lathe(c, d, [(0, -0.17 * R), (0.915 * R, -0.17 * R), (0.92 * R, -0.09 * R), (0.5 * R, -0.05 * R), (0, -0.03 * R)], seg=26)), TEA, "body", fuse=False, surface="skin")
    b.add("cuplip" + tag, torus(c + d * 0.015 * R, d, 0.975 * R, 0.052 * R, seg=32, rseg=6), GOLD, "body", fuse=False, surface="metal"); b.add("cupfoot" + tag, torus(c - d * 1.10 * R, d, 0.49 * R, 0.045 * R, seg=22, rseg=5), GOLD, "body", fuse=False, surface="metal")
    P = lambda x, z: c + h * x * R + d * z * R; b.add("cupear" + tag, outward(tube([P(0.90, -0.16), P(1.28, -0.06), P(1.56, -0.26), P(1.46, -0.60), P(1.10, -0.72), P(0.76, -0.66)], np.array([0.105, 0.10, 0.10, 0.10, 0.10, 0.10]) * R, seg=9, per=4)), CHINA, "body", fuse=False, surface="shell")
    T = Turned(c, d, prof[4:], R)
    for i in range(3):
        a = (i * 2.05 + seed) * R; f = lambda x, y: (a + x * R, (-0.40 + y) * R)
        for j, (L, w, col) in enumerate((([(-0.62, 0.10), (-0.30, 0.0), (-0.10, 0.14), (-0.22, 0.24)], 0.10, BLUE), ([(0.62, 0.10), (0.30, 0.0), (0.10, 0.14), (0.22, 0.24)], 0.10, BLUE), ([(0, 0.12), (0, -0.08), (0, -0.22)], 0.13, GOLD))):
            b.add(f"cuppaint{tag}{i}{j}", cutout(lambda u, v, l: T.at(u, v, l), stroke([f(*p) for p in L], [w * R * 0.8, w * R, w * R * 0.4], n=10), 0.0022, 0.005, 0.012), col, "body", fuse=False, surface="shell")


# ==== the tea ================================================================================================================
HC, HN = np.array([-0.056, -0.112, 0.742]), unit(0.30, -0.95, 0.02)


def add_ghost(b):
    B = lambda n, c, r, rot=(0, 0, 0): b.add(n, ell(c, r, rot=rot), GHOST, "body", surface="skin")
    B("head", HC, (0.088, 0.082, 0.092)); B("crown", HC + (0.004, 0.012, 0.050), (0.070, 0.068, 0.058)); B("chin", HC + (0.012, 0.010, -0.066), (0.062, 0.060, 0.050))
    b.add("neck", tube([(0.010, 0.006, 0.548), (0.006, -0.012, 0.590), (-0.012, -0.044, 0.640), (-0.040, -0.082, 0.690)], [0.070, 0.056, 0.056, 0.064], seg=18), GHOST, "body", surface="skin")
    # its crown streams off to +X and flicks up at the end; smaller flames leave it all round, each fused at its root
    b.add("stream", tube([HC + (-0.010, 0.010, 0.070), HC + (0.030, 0.022, 0.100), HC + (0.082, 0.030, 0.096), HC + (0.124, 0.036, 0.106)], [0.056, 0.044, 0.030, 0.017], seg=14), GHOST, "body", surface="skin")
    s = [HC + (0.112, 0.034, 0.102), HC + (0.150, 0.038, 0.112), HC + (0.172, 0.036, 0.142), HC + (0.166, 0.034, 0.172)]; lick(b, "tip", s, [0.020, 0.0175, 0.012, 0.0008], [(0, GHOST), (0.4, "#84408C"), (1, ROSE)], 0.8)
    R = [((-0.076, 0.0, -0.030), (-0.106, 0.0, 0.010), (-0.098, 0.0, 0.056), (-0.116, 0.0, 0.094), 0.024), ((-0.060, 0.0, 0.044), (-0.076, 0.004, 0.084), (-0.056, 0.008, 0.112), (-0.066, 0.010, 0.140), 0.024), ((-0.018, 0.01, 0.086), (-0.010, 0.012, 0.118), (0.012, 0.014, 0.132), (0.012, 0.016, 0.158), 0.022),
         ((0.074, 0.02, 0.010), (0.106, 0.028, 0.022), (0.116, 0.032, 0.052), (0.136, 0.036, 0.064), 0.021), ((-0.056, 0.01, -0.070), (-0.096, 0.014, -0.084), (-0.126, 0.014, -0.070), (-0.150, 0.016, -0.080), 0.020), ((0.064, 0.014, -0.058), (0.096, 0.026, -0.060), (0.108, 0.03, -0.036), (0.102, 0.034, -0.012), 0.020)]
    for i, (*P, r) in enumerate(R):
        lick(b, f"wisp{i}", [HC + p for p in P], [r, r * 0.9, r * 0.55, 0.0008], [(0, GHOST), (0.5, "#7A56A2"), (1, "#6A3A8C" if i % 2 else "#94408E")], 0.85)
    # the folds of its flow, dark clefts and pale ridges that climb with it, left off the face
    cx = lambda z: np.interp(z, [0.56, 0.64, 0.70, 0.76, 0.84], [0.008, -0.012, -0.044, -0.056, -0.040]); cy = lambda z: np.interp(z, [0.56, 0.64, 0.70, 0.76, 0.84], [0.0, -0.044, -0.090, -0.108, -0.096])
    def flow(P, k, ph, w):
        a = np.arctan2(P[:, 0] - cx(P[:, 2]), -(P[:, 1] - cy(P[:, 2]))); q = np.sin(k * a + 26 * (P[:, 2] - 0.55) + 1.5 * np.sin(17 * P[:, 2]) + ph); face = np.clip(np.linalg.norm((P - HC - HN * 0.07) * (1, 1, 0.9), axis=1) / 0.080 - 0.75, 0, 1) ** 0.7; return smoothstep(1 - w, 1.0, q) * np.clip(face * 1.6, 0, 1)
    b.paint(lambda P: flow(P, 5, 0.0, 0.75) * 0.75, FOLD, on=["head", "crown", "chin", "neck", "stream"]); b.paint(lambda P: flow(P, 5, 2.6, 0.60) * 0.70, PALE, on=["head", "crown", "chin", "neck", "stream"])
    b.paint(lambda P: inside(P[:, 2] - 0.585, 0.03) * 0.7, TEA)


def grin(w, h, sag, seed=2):
    """A ragged grin: wide, turned up at its corners, both its edges bitten."""
    g = np.random.RandomState(seed); x = np.linspace(-1, 1, 13); y = -sag * (1 - x * x) + 0.12 * h * x; e = np.clip(1 - np.abs(x) ** 4, 0, 1); k = g.uniform(0.8, 1.15, 13)
    top = y + h * e * np.where(np.arange(13) % 2 == 0, 0.62, 0.20) * k; low = y - h * e * np.where(np.arange(13) % 2 == 0, 0.45, 0.95) * k; return [(a * w, q) for a, q in zip(x, top)] + [(a * w, q) for a, q in zip(x[1:-1][::-1], low[1:-1][::-1])]


def add_mouth(b, tree):
    p = HC + (0.004, 0, -0.040); q = np.array(tree.ray_cast(tuple(p + HN * 0.3), tuple(-HN))[0]); f = Face(tree, q, HN, 1)
    b.add("mouthrim", cutout(f.at, [(x * 1.08, y * 1.22 - 0.0008) for x, y in grin(0.054, 0.0185, 0.0165)], 0.0028, 0.006, 0.010), INK, "body", fuse=False, surface="skin")
    b.add("mouth", cutout(f.at, grin(0.054, 0.0185, 0.0165), 0.0046, 0.006, 0.010), LIGHT, "body", fuse=False, glow=GLOW, surface="skin")


def ghosthand(b, tag, w, d, palm, s, side):
    """A long hand of vapour: a flat palm and five thin fingers that spread and hook."""
    w = np.array(w, float); d = unit(*d); n = np.array(palm, float); n = unit(*(n - d * (n @ d))); x = np.cross(d, n) * side; tone = [(0, "#8E70B4"), (0.5, PALE), (1, "#B9A2D4")]
    lick(b, f"palm{tag}", [w - d * 0.2 * s, w + d * 0.25 * s, w + d * 0.62 * s], [0.20 * s, 0.33 * s, 0.24 * s], [(0, "#8E70B4"), (1, PALE)], 0.55, n)
    for i, (u, L, sp) in enumerate(((-0.95, 0.62, -0.75), (-0.42, 0.92, -0.28), (0.06, 1.0, 0.05), (0.52, 0.94, 0.36), (0.80, 0.70, 0.95))):
        p = w + d * (0.55 if i < 4 else 0.22) * s + x * u * 0.25 * s; e = unit(*(d + x * sp)); q = p + e * 0.36 * L * s + n * 0.02 * s; r = q + unit(*(e + n * 0.55)) * 0.30 * L * s; t = r + unit(*(e * 0.5 + n * 1.0)) * 0.22 * L * s
        lick(b, f"finger{tag}{i}", [p, q, r, t], [0.105 * s, 0.092 * s, 0.075 * s, 0.012 * s], tone, 0.9, n, n=13, seg=7)


def add_hands(b):
    A = [HC + (-0.040, 0.004, -0.070), (-0.128, -0.118, 0.640), (-0.176, -0.130, 0.660), (-0.212, -0.140, 0.690)]
    lick(b, "armL", A, [0.030, 0.0175, 0.0135, 0.0175], [(0, GHOST), (0.5, "#9276B8"), (1, PALE)], 0.8); ghosthand(b, "L", (-0.216, -0.141, 0.692), (-0.80, -0.35, 0.30), (0.10, -0.55, -0.85), 0.082, 1)
    lick(b, "armR", [(0.050, -0.020, 0.610), (0.074, -0.028, 0.650), (0.062, -0.030, 0.694), (0.078, -0.034, 0.734)], [0.024, 0.0150, 0.0120, 0.0165], [(0, GHOST), (0.5, "#9276B8"), (1, PALE)], 0.8); ghosthand(b, "R", (0.080, -0.035, 0.738), (0.42, 0.10, 0.90), (0.55, -0.80, 0.10), 0.080, 1)


def add_fire(b):
    """What boils over behind the lid: a broad body of dark violet fire that climbs to +X, magenta at its heart."""
    S = [(0, DARK), (0.45, "#5A2A7C"), (0.8, WINE), (1, ROSE)]; o = np.array([0.080, 0.036, 0.572])
    for i, (P, r) in enumerate((([(0, 0, 0), (0.062, 0.018, 0.018), (0.104, 0.030, 0.060), (0.112, 0.032, 0.120), (0.142, 0.036, 0.172), (0.176, 0.040, 0.208)], [0.034, 0.050, 0.054, 0.042, 0.024, 0.0008]), ([(0.030, 0.012, 0.020), (0.074, 0.040, 0.066), (0.078, 0.050, 0.124), (0.106, 0.052, 0.170)], [0.040, 0.044, 0.027, 0.0008]),
                                ([(0.050, 0.010, 0.006), (0.116, 0.022, 0.012), (0.158, 0.028, 0.050), (0.154, 0.030, 0.094), (0.178, 0.032, 0.122)], [0.036, 0.040, 0.032, 0.018, 0.0008]), ([(0.060, 0.006, -0.002), (0.128, 0.014, -0.008), (0.178, 0.018, 0.014), (0.196, 0.022, 0.050)], [0.028, 0.031, 0.020, 0.0008]))):
        lick(b, f"fire{i}", [o + p for p in P], r, S, 0.66, glow=BURN)
    for i, (P, r) in enumerate((([(0.030, 0, 0.004), (0.078, 0.016, 0.030), (0.102, 0.020, 0.074), (0.114, 0.022, 0.118)], [0.020, 0.028, 0.019, 0.0008]), ([(0.070, 0.004, 0.004), (0.128, 0.010, 0.022), (0.150, 0.014, 0.056)], [0.017, 0.020, 0.0008]))):
        lick(b, f"heart{i}", [o + np.array(p) + unit(*CAM) * 0.031 for p in P], r, [(0, WINE), (0.4, ROSE), (1, "#D06AA6")], 0.5, glow=BURN)
    lick(b, "spill", [(0.020, -0.020, 0.560), (0.060, -0.006, 0.590), (0.086, 0.016, 0.600)], [0.030, 0.034, 0.030], [(0, TEA), (1, DARK)], 0.8)


def add_cups(b):
    cup(b, "R", (0.214, -0.106, 0.318), (0.10, -0.32, 0.94), 0.062, (0.9, 0.15, 0.1), 0.2); cup(b, "L", (-0.246, -0.020, 0.392), (0.22, -0.40, 0.90), 0.056, (-0.95, -0.1, 0.2), 0.9)
    S = [(0, "#6E4C96"), (0.35, GHOST), (0.7, "#8A6AB0"), (1, TEA)]
    lick(b, "pourR", [(0.112, 0.020, 0.456), (0.176, 0.014, 0.476), (0.236, -0.006, 0.462), (0.252, -0.026, 0.416), (0.214, -0.056, 0.388), (0.194, -0.090, 0.360), (0.206, -0.106, 0.314)], [0.030, 0.0265, 0.0245, 0.0245, 0.0245, 0.0245, 0.036], S, 0.8, n=30)
    lick(b, "pourL", [(-0.112, 0.010, 0.462), (-0.166, 0.006, 0.492), (-0.214, -0.004, 0.494), (-0.226, -0.014, 0.456), (-0.238, -0.020, 0.424), (-0.246, -0.022, 0.388)], [0.028, 0.0245, 0.0225, 0.0235, 0.0235, 0.034], S, 0.8, n=26)
    for i, (P, r) in enumerate((([(0.232, -0.006, 0.474), (0.268, -0.006, 0.486), (0.278, -0.008, 0.514)], 0.015), ([(0.256, -0.022, 0.430), (0.290, -0.024, 0.436), (0.302, -0.026, 0.460)], 0.014), ([(0.200, -0.060, 0.394), (0.170, -0.078, 0.402), (0.160, -0.084, 0.428)], 0.012),
                                ([(-0.206, -0.004, 0.504), (-0.236, -0.006, 0.520), (-0.232, -0.008, 0.546)], 0.014), ([(-0.226, -0.020, 0.440), (-0.200, -0.036, 0.436), (-0.190, -0.044, 0.456)], 0.012))):
        lick(b, f"flick{i}", P, [r, r * 0.8, 0.0008], [(0, GHOST), (1, "#94509C")], 0.8, n=12, seg=7)


EYEO = [(-1.0, -0.55), (-0.45, -0.10), (0.10, 0.42), (0.62, 0.86), (1.05, 1.05), (0.98, 0.20), (0.60, -0.52), (0.0, -0.88), (-0.55, -0.90)]


def urngeist(src, out):
    k = Kit(src, coat="shell"); b = Bird(k)
    add_ghost(b); tree = b.skin(0.0066)
    add_mouth(b, tree); add_urn(b); add_paint(b); add_spout(b); tap(b, (-0.10, -1.0, 0), 0.292, 0.128, 1.18); add_lid(b); add_hands(b); add_fire(b); add_cups(b)
    b.build(voxel=0.0066, smooth=3, band=0.004)
    # the face looks a little to +X, so its two eyes are laid apart, each on its own place
    x = unit(*np.cross((0, 0, 1.0), HN)); so = sibling("somnarna"); states = sibling("raitenko").states; a, h = 0.0255, 0.0205
    P = [np.array(tree.ray_cast(tuple(HC + x * 0.0365 * s + (0, 0, 0.012) + HN * 0.3), tuple(-HN))[0]) for s in (1, -1)]; E = [Face(tree, p, unit(*(HN + x * 0.30 * s)), 1) for p, s in zip(P, (1, -1))]
    for f, s in zip(E, (1, -1)):
        if s < 0:
            f.at = (lambda u, v, l, g=f.at: g(-np.ravel(u), v, l)); f.x = -f.x
    smooth = lambda O, g: [(u * a * g, v * h * g) for u, v in spline([(*q, 0) for q in O], per=4, closed=True)[:, :2]]
    def lay(state):
        for f, nm in zip(E, "RL"):
            L = [(smooth(EYEO, 1.26), INK, None, 0.0030), (smooth(EYEO, 1.0), LIGHT, GLOW, 0.0048)]
            so.eye(b, f, "eye" + nm, state, L, (a, h), INK if state == "Fierce" else LIGHT, brow=(0.0, 0.7), bone="body", line=0.36, fine=0.010)
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    urngeist(*args())
