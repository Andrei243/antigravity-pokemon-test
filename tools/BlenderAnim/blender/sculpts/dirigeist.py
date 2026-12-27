# Dirigeist (No. 2426 of our own, grown from Drifblim) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dirigeist.py -- <the export's Dirigeist.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2426-Dirigeist.jpg): Drifblim's balloon drawn out into an airship's
# envelope, dark violet panels swelling in a net of ghostly sinew whose lines end in thorns round a lilac face: lit
# slanting eyes, a crooked stitched grin, sewn scars; its cloud lies the whole length of its back; torn fins of mist at
# the tail; four long streamers waving down from its flanks where the ribbon arms were; and slung beneath on cords the
# gondola: a boat of dark cloth hung with pale and plum rags, small lit eyes looking out of it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, loop, srgb, unit, spline, outward, smoothstep, inside, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes
cutout = sibling("totemsight").cutout
caster = sibling("cerberhound").caster
web = sibling("prismaria").web
stream = sibling("suiseiren_first").stream
share = sibling("carillone").share
smoke = sibling("hexmagistra").smoke

TOP, MID, LOW = "#6A4E88", "#45386A", "#2A2648"
NET, NETLT, NETDK = "#9184AC", "#B2A6CC", "#6A5E88"
FACE, FACELT, FACEDK, INK = "#7F72A0", "#9A8CC0", "#5C5080", "#1A152C"
GLOW, BONE = "#FAFDD8", "#D2CDBE"
MIST, MISTLT, MISTDK, CLOUD, CLOUDDK = "#A49AC6", "#C9C0E2", "#7A6F9C", "#D3C6E8", "#A596C8"
CLOTH, CLOTH2, PALE, RAG, HOLLOW = "#262A42", "#343A56", "#C3C6DC", "#7C4F8E", "#14142A"

CY0, LONG, CZ = -0.385, 0.83, 0.862                       # where the nose is, how long the envelope, how high its middle line
PROF = spline([(math.sqrt(s), r, 0) for s, r in ((0, 0), (0.012, 0.047), (0.05, 0.095), (0.12, 0.142), (0.24, 0.188), (0.4, 0.21), (0.55, 0.203), (0.7, 0.169), (0.84, 0.112), (0.94, 0.054), (1.0, 0.012))], per=8)[:, :2]


def radius(y):
    return np.interp(np.sqrt(np.clip((np.asarray(y, float) - CY0) / LONG, 0, 1)), PROF[:, 0], PROF[:, 1])


def env(a, y, lift=0.0):
    """The envelope's surface: a degrees round it from the top toward +X, at a place along it; lift stands off it."""
    a, y = np.radians(np.asarray(a, float)), np.asarray(y, float); r = radius(y); g = np.clip((radius(y + 0.004) - radius(y - 0.004)) / 0.008, -4, 4); q = 1 / np.sqrt(1 + g * g)
    R = r + lift * q
    return np.stack(np.broadcast_arrays(R * np.sin(a), y - lift * q * g, CZ + R * np.cos(a)), -1)


def add_envelope(b):
    def shape(V):
        s = (1 + V[:, 1]) / 2; s = np.where(s < 0.5, 2 * s * s, 1 - 2 * (1 - s) ** 2) * 0.5 + 0.5 * s      # points gathered at the ends
        y = CY0 + LONG * np.clip(s, 0, 1); d = np.hypot(V[:, 0], V[:, 2]) + 1e-9; r = radius(y)
        return np.stack([V[:, 0] / d * r, y, V[:, 2] / d * r], -1)
    b.add("hull", ell((0, 0, CZ), (1, 1, 1), deform=shape, sub=5), MID, "body")
    up = lambda P: (P[:, 2] - CZ) / 0.21
    b.paint(lambda P: smoothstep(0.05, 0.75, up(P)), TOP)
    b.paint(lambda P: smoothstep(-0.05, -0.55, up(P)), LOW)
    # the panels swell between the net's lines: darker along them
    def seam(P):
        a = np.degrees(np.arctan2(P[:, 0], P[:, 2] - CZ)); d = np.abs((a / 45 + 0.5) % 1 - 0.5) * math.radians(45) * np.hypot(P[:, 0], P[:, 2] - CZ)
        e = np.min([np.abs(P[:, 1] - y) for y in RINGS], axis=0)
        return 0.55 * np.clip(1 - np.minimum(d, e) / 0.034, 0, 1) * (P[:, 1] > RINGS[0])
    b.paint(seam, INK)
    b.paint(lambda P: inside(P[:, 1] - RINGS[0], 0.004), FACE)
    b.paint(lambda P: inside(P[:, 1] - RINGS[0], 0.004) * 0.9 * np.clip(1.3 - np.hypot(P[:, 0] / 0.075, (P[:, 2] - CZ - 0.105) / 0.05), 0, 1), FACELT)
    b.paint(lambda P: inside(P[:, 1] - RINGS[0], 0.004) * 0.7 * smoothstep(CZ - 0.06, CZ - 0.15, P[:, 2]), FACEDK)


RINGS = [-0.215, -0.07, 0.075, 0.21, 0.32]


def add_net(b):
    st = dict(fuse=False, surface="skin")
    def tone(V):
        g = np.clip((V[:, 2] - CZ) / 0.2, -1, 1)[:, None]
        return np.where(g > 0, srgb(NET) * (1 - g) + srgb(NETLT) * g, srgb(NET) * (1 + g) + srgb(NETDK) * -g)
    for i, y in enumerate(RINGS):
        V, F = loop([env(a, y, 0.001) for a in np.arange(0, 360, 15)], [0.0135 + 0.0045 * abs(math.sin(math.radians(4 * a))) ** 0.01 - 0.0045 * abs(math.sin(math.radians(4 * a))) for a in np.arange(0, 360, 15)], seg=8, per=3)
        b.add(f"ring{i}", (V, F), None, "body", tint=tone(V), **st)
    ye = CY0 + LONG * 0.985
    for i in range(8):
        a = 45 * i; y0 = RINGS[0] - (0.062 if i % 2 == 0 else 0.05); Y = np.concatenate([np.linspace(y0, RINGS[0], 5), np.linspace(RINGS[0] + 0.015, ye, 34)])
        r = np.array([0.013 + 0.0065 * max(0.0, 1 - min(abs(y - q) for q in RINGS) / 0.03) for y in Y]) * np.interp(Y, [0.3, ye], [1, 0.55]); r[:5] = [0.001, 0.006, 0.011, 0.016, 0.0195]
        V, F = outward(tube([env(a, y, 0.001) for y in Y], r, seg=8, per=1)); b.add(f"line{i}", (V, F), None, "body", tint=tone(V), **st)
        b2 = a + 22.5                                     # a thorn between each two lines, off the first ring toward the face
        V, F = outward(tube([env(b2, RINGS[0] + 0.004, 0.0), env(b2, RINGS[0] - 0.015, 0.001), env(b2 + 4, RINGS[0] - 0.034, 0.0)], [0.014, 0.009, 0.001], seg=7, per=2)); b.add(f"thorn{i}", (V, F), None, "body", tint=tone(V), **st)


# ---- the face ----------------------------------------------------------------------------------------------------------
def ray(u, v):
    a = u / 0.15; d = np.array([math.sin(a), -math.cos(a), 0.0]); return np.array([0, -0.21, v]) + d * 0.35, -d


def add_face(b, tree):
    at = caster(tree, ray); st = dict(fuse=False)
    # the grin: a crooked line sewn across the face, thorned above and below
    mid = lambda u: CZ - 0.083 + 2.5 * (u + 0.012) ** 2 - 0.12 * u
    U = np.linspace(-0.165, 0.175, 35); T = [(-0.135, 1, 0.02), (-0.105, -1, 0.024), (-0.072, 1, 0.026), (-0.038, -1, 0.034), (-0.002, 1, 0.026), (0.036, -1, 0.036), (0.072, 1, 0.024), (0.105, -1, 0.022), (0.14, 1, 0.026)]
    def outline(g):
        def edge(sg):
            Q = []
            for u in U:
                w = 0.0065 * min(1.0, (min(u + 0.165, 0.175 - u)) / 0.03 + 0.25) + g
                Q.append((u, mid(u) + sg * w))
            for c, k, h in T:
                if k == sg:
                    Q = [q for q in Q if abs(q[0] - c) > 0.0125] + [(c - 0.0115, mid(c - 0.0115) + sg * (0.006 + g)), (c + 0.003, mid(c) + sg * (h + 1.6 * g)), (c + 0.0115, mid(c + 0.0115) + sg * (0.006 + g))]
            return sorted(Q)
        return edge(1) + edge(-1)[::-1]
    b.add("grinline", cutout(at, outline(0.0045), 0.0025, 0.008, 0.026), INK, "body", **st)
    b.add("grin", cutout(at, outline(0.0), 0.0055, 0.008, 0.026), BONE, "body", **st)
    # sewn scars: a dark seam and its stitches
    for i, P in enumerate(([(0.052, CZ + 0.062), (0.057, CZ + 0.095), (0.082, CZ + 0.13)], [(-0.07, CZ + 0.055), (-0.068, CZ + 0.085), (-0.062, CZ + 0.115)], [(0.06, CZ - 0.112), (0.088, CZ - 0.135), (0.11, CZ - 0.15)])):
        L = spline([(u, v, 0) for u, v in P], n=13)[:, :2]; Q = at(L[:, 0], L[:, 1], np.full(13, 0.0005)); b.add(f"scar{i}", outward(tube(Q, [0.0032] * 13, seg=6, per=1)), INK, "body", **st)
        for j in (2, 5, 8, 11)[:4 if i else 4]:
            d = L[j] - L[j - 1]; d = np.array([-d[1], d[0]]) / np.linalg.norm(d); e = L[j] + np.array([d * x for x in (-0.014, 0, 0.014)]); Q = at(e[:, 0], e[:, 1], np.full(3, 0.0015))
            b.add(f"stitch{i}{j}", outward(tube(Q, [0.0028] * 3, seg=5, per=1)), INK if i else "#D8D4E4", "body", **st)
    for s in (1, -1):                                    # the crease of the brow over each eye, in to the nose
        L = spline([(s * u, CZ + v, 0) for u, v in ((0.02, -0.012), (0.03, 0.002), (0.062, 0.026), (0.1, 0.05), (0.13, 0.052))], n=14)
        b.add(f"crease{s}", outward(tube(at(L[:, 0], L[:, 1], np.full(14, 0.001)), np.interp(np.linspace(0, 1, 14), [0, 0.35, 1], [0.003, 0.0062, 0.002]), seg=6, per=1)), INK, "body", **st)


# ---- cloud, fins, streamers --------------------------------------------------------------------------------------------------
def add_wisps(b):
    C = [(0, CLOUDDK), (0.3, CLOUD), (1, "#E4DAF2")]
    for i, (P, w) in enumerate((([(0.0, -0.21, 1.075), (0.03, -0.17, 1.105), (0.075, -0.14, 1.115), (0.1, -0.1, 1.145)], 0.02), ([(0.02, 0.02, 1.13), (0.05, 0.06, 1.155), (0.1, 0.08, 1.15), (0.13, 0.11, 1.17)], 0.018),
                                      ([(0.02, 0.17, 1.075), (0.05, 0.21, 1.105), (0.1, 0.24, 1.1), (0.125, 0.28, 1.125)], 0.018), ([(0.0, 0.26, 1.02), (0.02, 0.32, 0.99), (0.01, 0.37, 0.95)], 0.022))):
        smoke(b, f"wisp{i}", P, [w, w * 1.1, w * 0.7, 0.002], C, "body", 0.75, n=14, seg=8)


def add_cloud(k):
    """The cloud on its back, a mesh of its own: great unlike puffs sunk into one another."""
    for i, (x, y, z, r) in enumerate(((0.012, -0.262, 1.004, 0.03), (-0.012, -0.302, 0.984, 0.0195), (0.0, -0.205, 1.035, 0.042), (0.012, -0.145, 1.066, 0.056), (-0.012, -0.075, 1.085, 0.064), (0.022, -0.02, 1.092, 0.052), (0.0, 0.045, 1.085, 0.066), (0.02, 0.115, 1.066, 0.05), (-0.005, 0.165, 1.05, 0.055), (0.012, 0.225, 1.02, 0.042), (0.0, 0.27, 0.998, 0.032),
                                          (0.055, -0.085, 1.06, 0.043), (-0.058, -0.03, 1.056, 0.047), (0.06, 0.04, 1.055, 0.045), (-0.055, 0.08, 1.045, 0.045), (0.045, 0.16, 1.03, 0.036), (-0.045, -0.13, 1.04, 0.04), (-0.04, 0.19, 1.018, 0.034))):
        k.add(f"puff{i}", ell((x, y, z), (r, r * 1.08, r * 0.86), sub=3), CLOUD, "body")
    k.paint(lambda P: 0.85 * smoothstep(0.045, -0.02, P[:, 2] - (CZ + radius(P[:, 1])) - 0.012 * np.sin(38 * P[:, 1])), CLOUDDK)
    k.build(name="cloud", voxel=0.0105, smooth=5, band=0.01)


def add_fins(b):
    S = [(0, NETDK), (0.35, MIST), (1, MISTLT)]
    o = lambda y, z, x=0.0: np.array([x, y, CZ + z])
    def fin(name, R, tips):
        web(b, name, [spline(r, n=9) for r in R], "body", S, cut=0.5, n=5, nu=9, thick=0.013, ribs=False)
        for i, (p, q, e, w) in enumerate(tips):
            g = R[i][0] * 0.35 + np.asarray(p) * 0.65
            smoke(b, f"{name}tip{i}", [g, p, q, e], [0.004, w, w * 0.72, 0.002], [(0, MIST), (1, MISTLT)], "body", 0.6, n=10, seg=8, face=(0.8, -0.5, 0.1))
    fin("fintop", [[o(0.3, 0.09), o(0.335, 0.17, 0.015), o(0.4, 0.235, 0.05)], [o(0.33, 0.075), o(0.39, 0.15, 0.02), o(0.475, 0.205, 0.06)], [o(0.365, 0.06), o(0.44, 0.115, 0.02), o(0.525, 0.15, 0.055)], [o(0.4, 0.035), o(0.47, 0.07, 0.015), o(0.54, 0.095, 0.045)]],
        [(o(0.385, 0.222, 0.045), o(0.44, 0.262, 0.07), o(0.51, 0.262, 0.1), 0.017), (o(0.46, 0.193, 0.055), o(0.52, 0.215, 0.08), o(0.58, 0.205, 0.105), 0.017), (o(0.51, 0.142, 0.05), o(0.56, 0.155, 0.07), o(0.605, 0.14, 0.09), 0.014)])
    fin("finlow", [[o(0.31, -0.085), o(0.35, -0.155, 0.015), o(0.41, -0.205, 0.045)], [o(0.35, -0.065), o(0.415, -0.12, 0.02), o(0.49, -0.155, 0.055)], [o(0.395, -0.035), o(0.46, -0.075, 0.015), o(0.535, -0.1, 0.045)]],
        [(o(0.4, -0.195, 0.04), o(0.455, -0.225, 0.065), o(0.52, -0.215, 0.09), 0.016), (o(0.48, -0.15, 0.05), o(0.535, -0.165, 0.075), o(0.59, -0.15, 0.1), 0.015)])
    for s in (1, -1):                                    # and one of mist to each side
        smoke(b, f"sidefin{s}", [o(0.33, 0.0, 0.1 * s), o(0.41, 0.004, 0.115 * s), o(0.485, -0.012, 0.15 * s), o(0.545, 0.012, 0.17 * s), o(0.6, 0.0, 0.2 * s)], [0.012, 0.026, 0.02, 0.012, 0.002], S, "body", 0.6, face=(0, -0.3, 1))
        smoke(b, f"sidetip{s}", [o(0.45, -0.004, 0.13 * s), o(0.5, 0.03, 0.165 * s), o(0.55, 0.035, 0.2 * s)], [0.013, 0.012, 0.002], S, "body", 0.6, n=10, seg=8, face=(0, -0.3, 1))


def silk(t, a):
    """The streamers: pale along one edge, a deeper back, paler toward the end."""
    s = np.cos(np.radians(a) - 0.6); C = ramp(t, [(0, NET), (0.3, MIST), (0.75, "#B3A8D2"), (1, MISTLT)])
    C[s > 0.93] = srgb("#DCD4EE"); C[s < -0.25] *= 0.72
    return C


def add_streamers(b):
    for s, sd in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1])
        F = [(0.175, -0.07, 0.99), (0.217, -0.085, 0.86), (0.218, -0.11, 0.735), (0.275, -0.125, 0.6), (0.362, -0.14, 0.475), (0.395, -0.15, 0.345), (0.352, -0.145, 0.232), (0.342, -0.145, 0.172), (0.39, -0.145, 0.143), (0.452, -0.14, 0.185)]
        stream(b, "front" + sd,  [np.array(p) * m for p in F], [0.012, 0.02, 0.026, 0.031, 0.034, 0.034, 0.031, 0.028, 0.02, 0.002], (0.3 * s, -0.95, 0.12), silk, "arm" + sd, f=0.32, n=56, seg=12)
        smoke(b, f"front{sd}tip", [np.array(p) * m for p in ((0.345, -0.145, 0.18), (0.382, -0.15, 0.138), (0.43, -0.15, 0.128), (0.463, -0.145, 0.14))], [0.014, 0.014, 0.009, 0.002], [(0, "#B3A8D2"), (1, MISTLT)], "arm" + sd, 0.5, n=12, seg=8)
        G = [(0.165, 0.2, 0.95), (0.196, 0.205, 0.85), (0.2, 0.215, 0.73), (0.235, 0.235, 0.62), (0.305, 0.25, 0.535), (0.33, 0.255, 0.43), (0.36, 0.26, 0.345), (0.42, 0.262, 0.322), (0.455, 0.262, 0.365)]
        stream(b, "back" + sd, [np.array(p) * m for p in G], [0.01, 0.018, 0.024, 0.029, 0.031, 0.03, 0.026, 0.017, 0.002], (0.35 * s, -0.93, 0.12), silk, "backArm" + sd, f=0.32, n=50, seg=12)


# ---- the gondola -------------------------------------------------------------------------------------------------------------
GO = np.array([0.0, -0.005]); RX, RY = 0.115, 0.155


def rim_z(a):
    return 0.492 + 0.022 * np.cos(2 * np.radians(a))


def wall(a, d, lift=0.0):
    """The gondola's side: a degrees round from the front toward +X, d below its rim; low down it flares and streams back."""
    a, d = np.asarray(a, float), np.asarray(d, float); t = np.radians(a); g = 1 + 0.55 * np.clip(d, 0, 1) + 0.07 * np.clip(d / 0.15, 0, 1) * np.cos(7 * t); k = np.asarray(lift, float)
    return np.stack(np.broadcast_arrays(GO[0] + (RX * g + k) * np.sin(t), GO[1] - (RY * g + k) * np.cos(t) + 0.75 * np.clip(d, 0, 1) ** 1.8, rim_z(a) - d), -1)


def add_gondola(b):
    st = dict(fuse=False, surface="cloth")
    b.add("hold", outward(ell((GO[0], GO[1] + 0.004, 0.395), (RX * 0.97, RY * 0.97, 0.095), sub=3)), HOLLOW, "body", **st)
    def rags(name, a0, a1, low, colour, lift, top=-0.004, teeth=((0.0, 0.8), (0.1, 0.92), (0.2, 1.0), (0.3, 0.84), (0.42, 0.8), (0.55, 0.92), (0.64, 0.82), (0.76, 0.86), (0.88, 0.98), (1.0, 0.8))):
        """A hanging of cloth from a0 to a1 round the rim, torn at its foot: teeth say how far down each point hangs."""
        O = [(a0 + (a1 - a0) * f, low * h) for f, h in teeth]; U = np.linspace(a1, a0, 5)
        b.add(name, cutout(lambda u, v, l: wall(u * 480, v, l), [(x / 480, y) for x, y in O] + [(x / 480, top) for x in U], lift, 0.009, 0.034), colour, "body", **st)
    # under everything the long plum rags, then the dark sides, then the pale cloths tied at the corners
    for i, (a, w, L) in enumerate(((-24, 34, 0.31), (14, 34, 0.35), (52, 36, 0.33), (92, 34, 0.35), (130, 34, 0.31), (170, 38, 0.33), (-62, 36, 0.33), (-100, 34, 0.35), (-140, 36, 0.31))):
        k = ((0.0, 0.5), (0.1, 0.66), (0.2, 0.76), (0.3, 0.7), (0.46, 0.86), (0.66, 1.0), (0.74, 0.86), (0.84, 0.7), (1.0, 0.55)) if i % 2 else ((0.0, 0.55), (0.18, 0.72), (0.38, 0.95), (0.48, 0.8), (0.6, 0.72), (0.8, 0.84), (0.92, 0.72), (1.0, 0.5))
        rags(f"plum{i}", a - w / 2, a + w / 2, L, (RAG, "#6A437C")[i % 2], 0.003, teeth=k)
    for i, (a0, a1, L, c) in enumerate(((-34, 34, 0.185, CLOTH), (34, 100, 0.215, CLOTH2), (100, 146, 0.2, CLOTH), (146, 214, 0.2, CLOTH2), (214, 260, 0.2, CLOTH), (260, 326, 0.215, CLOTH2))):
        rags(f"side{i}", a0, a1, L, c, 0.0105)
    for i, (a, w, L) in enumerate(((44, 30, 0.225), (106, 26, 0.24), (150, 26, 0.21), (-44, 30, 0.225), (-106, 26, 0.24), (-150, 26, 0.21))):
        t = ((0.0, 0.5), (0.08, 0.7), (0.22, 0.82), (0.36, 0.76), (0.55, 0.9), (0.76, 1.0), (0.84, 0.8), (0.94, 0.66), (1.0, 0.4))
        rags(f"pale{i}", a - w / 2, a + w / 2, L, (PALE, "#A9A8CA")[i % 3 == 2], 0.0175, teeth=t if a > 0 else [(1 - f, h) for f, h in t[::-1]])
    # the rim: a roll of sinew with swags of it hung between the knots
    A = np.arange(0, 360, 15.0); b.add("rim", loop([wall(a, 0.0, 0.007) for a in A], 0.0155, seg=9, per=2), NET, "body", **st)
    K = [28, 62, 118, 152, 208, 242, 298, 332]
    for i, a in enumerate(K):
        z = K[(i + 1) % 8] + (360 if i == 7 else 0); Q = [wall(a + (z - a) * f, 0.006 + 0.034 * math.sin(math.pi * f), 0.02) for f in np.linspace(0, 1, 7)]
        b.add(f"swag{i}", outward(tube(Q, [0.007, 0.0095, 0.0115, 0.012, 0.0115, 0.0095, 0.007], seg=7, per=2)), (NETLT, NET)[i % 2], "body", **st)
        b.add(f"knot{i}", outward(ell(wall(a, 0.0, 0.016), (0.019, 0.019, 0.017), sub=2)), NETLT, "body", **st)
    # the cords it hangs by, forked where they meet the envelope
    for i, (a, y, e) in enumerate(((28, -0.19, 142), (62, -0.05, 122), (118, 0.09, 122), (152, 0.2, 140), (208, 0.2, 220), (242, 0.09, 238), (298, -0.05, 238), (332, -0.19, 218))):
        p, q = wall(a, 0.0, 0.01), env(e, y, -0.004); m = p + (q - p) * 0.55 + np.array([0, 0, -0.008]); r = env(e + (14 if a < 180 else -14), y + 0.045, -0.004)
        b.add(f"cord{i}", outward(tube([p, m, q], [0.0125, 0.0085, 0.0155], seg=8, per=4)), NET, "body", **st)
        b.add(f"fork{i}", outward(tube([m, (m + r) / 2 + np.array([0, 0.004, -0.004]), r], [0.007, 0.007, 0.0125], seg=7, per=3)), NETLT, "body", **st)
    # the small lights that look out of it: a pair ahead, a pair on each quarter
    for i, (a, d, w, h) in enumerate(((-13, 0.064, 0.0135, 0.0225), (15, 0.064, 0.0155, 0.025), (121, 0.056, 0.0105, 0.018), (135, 0.056, 0.0095, 0.0165), (-121, 0.056, 0.0105, 0.018), (-135, 0.056, 0.0095, 0.0165))):
        for nm, k, lf, c in (("ring", 1.4, 0.0135, "#0E0E1E"), ("light", 1.0, 0.0165, GLOW)):
            O = [((a / 480) + k * w * math.cos(t) * 0.95, d + k * h * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
            b.add(f"{nm}{i}", cutout(lambda u, v, l: wall(u * 480, v, l), O, lf, 0.006, 0.02), c, "body", fuse=False, glow=GLOW if nm == "light" else None)
    for i, (x, y, L) in enumerate(((0.05, -0.16, 0.07), (-0.05, -0.13, 0.06), (0.06, 0.02, 0.075), (-0.06, 0.06, 0.075), (0.04, 0.17, 0.08), (-0.04, 0.22, 0.07))):      # mist dripping from the belly
        z = CZ - math.sqrt(max(float(radius(y)) ** 2 - x * x, 0)); smoke(b, f"drip{i}", [(x, y, z + 0.012), (x + 0.004, y + 0.02, z - L * 0.35), (x - 0.006, y + 0.045, z - L * 0.6), (x + 0.01, y + 0.08, z - L)], [0.022, 0.0165, 0.011, 0.002], [(0, NETDK), (0.4, MIST), (1, MISTLT)], "body", 0.7, n=12, seg=8)


EYE = [(-1.0, -0.5), (-0.6, -0.02), (-0.1, 0.4), (0.4, 0.78), (0.78, 0.9), (1.0, 0.45), (0.97, -0.15), (0.7, -0.68), (0.2, -0.92), (-0.35, -0.86), (-0.78, -0.7)]


def look(u, v):
    c = np.tile(srgb(GLOW), (len(u), 1)); c[np.hypot((u - 0.12) / 0.86, (v + 0.05) / 0.86) > 1] = srgb("#E6E796")
    return c


def dirigeist(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_envelope(b)
    tree = b.skin(0.0088, 3)
    add_net(b); add_face(b, tree); add_wisps(b); add_fins(b); add_streamers(b); add_gondola(b)
    parts = [dict(q) for q in k.parts if not q["fuse"]]
    ob = b.build(voxel=0.0088, smooth=3)
    for sd in "RL":                                      # a streamer springs from the flank and swings lower down
        for nm, bone, lo, hi in (("front", "arm", 0.46, 0.78), ("back", "backArm", 0.46, 0.78)):
            up = lambda P, lo=lo, hi=hi: 1 - smoothstep(lo, hi, P[:, 2])
            share(b, ob, parts, (nm + sd,), {bone + sd: up, "body": lambda P, up=up: 1 - up(P)})
    E = []
    for s in (1, -1):
        p, d = ray(0.082 * s, CZ + 0.004); h = tree.ray_cast(Vector(p), Vector(d))[0]; n = unit(0.55 * s, -0.83, 0.04)
        E.append((steady(k, np.array(h), n, reach=0.003), n))
    add_cloud(k)
    half = (0.0445, 0.036); poly = gl.ALMOND
    def lay(st):
        lay_eyes(k, st, E, half, EYE, look, FACE, INK, rimwide=1.24, line=0.24)
        if st in ("Open", "Fierce"):
            gl.ALMOND = [(0.86 * u, 0.86 * v) for u, v in (EYE if st == "Open" else [(-1.0, -0.5), (-0.5, -0.24), (0.1, 0.0), (0.62, 0.26), (0.98, 0.42), (0.97, -0.15), (0.7, -0.68), (0.2, -0.92), (-0.35, -0.86), (-0.78, -0.7)])]
            for s, (p, n) in zip((1, -1), E):
                gl.lens(LensOn(b), p, n, s, half, GLOW, lift=0.0085)
    k.eye_states(lay)
    gl.ALMOND = poly
    k.export(out)


class LensOn:
    """The kit handed to the birds' glass, its bone put right: this body has no head bone."""

    def __init__(self, b):
        self.k = self; self.inner = b.k; self.surfaces, self.name = b.k.surfaces, b.k.name

    def add(self, name, shape, colour, bone, **kw):
        self.inner.add(name, shape, colour, "body", **kw)


if __name__ == "__main__":
    dirigeist(*args())
