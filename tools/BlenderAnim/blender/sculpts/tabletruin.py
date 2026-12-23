# Tabletruin (No. 3001 of our own, grown from Wo-Chien) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/tabletruin.py -- <the export's Tabletruin.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/3001-Tabletruin.jpg) and the side and back views of its three-view sheet:
# the snail of ruin overgrown. Its wooden tablets no longer lie as a shell: eight of them stand in a fan behind it, each cut
# with signs that burn red, and those a player must see first; the shell is a mound of bark and fallen leaves held by roots;
# the leaves that heaped its head have become a hood of hanging moss with nothing in its dark but two lit eyes.
# For others: `plank` (old timber: boards of unlike length side by side, each with chipped corners and its grain), `hanging`
# (a fall of moss or thatch from a hood's profile, open in front), `rooted` (roots let down over a skin to the ground).
# Joints: body (0, 0.021, 0.17), head (-0.032, -0.127, 0.233), ear (-0.032 +- 0.053, -0.095, 0.498), which carry nothing here.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, unit, spline, smoothstep, inside, outward, sibling, args

ho = sibling("hoarsteed")
Limb, Metric, ramp, Bird, cutout, so, ex, tone, tier = ho.Limb, ho.Metric, ho.ramp, ho.Bird, ho.cutout, ho.so, ho.ex, ho.tone, ho.tier
ta = sibling("tanglewood"); ropes, creep, foliage = ta.ropes, ta.creep, ta.foliage
rd = sibling("runedolmen"); rd.RUNE, rd.GLOW, rd.CUT = "#FF4B4B", "#FF3A3A", "#3A1E1A"
brush = sibling("lelenui").brush
ease = sibling("aurelias").ease
noise = sibling("borealosaur").noise

WOOD = ("#5A5142", "#726855", "#3C352B")
GRAIN, SEAM = "#3B342A", "#2A241C"
MOSS = ("#1E2517", "#2F3823", "#46512F")
FELT = ("#222B1A", "#354029", "#4E5A35")
BARK, BARKD, BARKL = "#3F382D", "#2B261E", "#524939"
SHELL, SHELLD = "#483F31", "#2D271F"
ROOT = ("#4F4934", "#59533C", "#463F2F", "#524B38")
DARK, EYE = "#0F0D0C", (1.0, 0.24, 0.26)
HX = -0.02                                      # the head's middle line


# ==== the snail ===============================================================================================================
M = Metric()
FOOT = Limb(M, [(-0.23, 0.07, 0.07, 0.0, 0.12), (-0.18, 0.09, 0.09, 0.0, 0.165), (-0.09, 0.09, 0.09, 0.005, 0.18), (0.04, 0.08, 0.08, 0.012, 0.18), (0.16, 0.06, 0.06, 0.03, 0.15), (0.28, 0.036, 0.036, 0.05, 0.095), (0.375, 0.017, 0.017, 0.07, 0.035)], ref=(0, 0, 1))
C, R = np.array([0.015, 0.085, 0.3]), np.array([0.185, 0.17, 0.185])                     # the mound on its back


def add_body(b):
    flat = lambda q: (np.column_stack([q[0][:, 0], q[0][:, 1], np.maximum(q[0][:, 2], 0.004)]), q[1])
    b.add("foot", flat(FOOT.shape(28)), BARK, "body")
    b.add("breast", flat(Limb(M, [(-0.185, 0.0, 0.12, HX, 0.16), (-0.195, 0.06, 0.1, HX, 0.135), (-0.205, 0.14, 0.082, HX, 0.112), (-0.2, 0.22, 0.08, HX, 0.1), (-0.17, 0.3, 0.08, HX, 0.09)]).shape(26)), BARK, "body")
    b.add("face", ell((HX, -0.185, 0.3), (0.112, 0.098, 0.1)), DARK, "head")
    b.add("skull", ell((HX, -0.145, 0.33), (0.128, 0.11, 0.085)), MOSS[0], "head")
    b.add("mound", ell(C, R, sub=5), SHELL, "body")
    b.paint(lambda P: 0.75 * inside(np.sin(46 * (P[:, 1] - 0.45 * P[:, 2]) + 1.3 * np.sin(9 * P[:, 0] + 7 * P[:, 2])) + 0.45, 0.35), SHELLD, on=["mound"])
    b.paint(lambda P: 0.7 * inside(-(np.sin(38 * P[:, 0] + 2.2 * np.sin(17 * P[:, 2])) * np.sin(13 * P[:, 2] + 9 * P[:, 0])) + 0.45, 0.25), BARKL, on=["breast", "foot"])
    b.paint(lambda P: 0.75 * smoothstep(0.1, 0.0, P[:, 2]), BARKD, on=["breast", "foot"])
    b.paint(lambda P: inside(np.hypot((P[:, 0] - HX) / 0.108, (P[:, 2] - 0.292) / 0.078) - 1, 0.05) * inside(P[:, 1] + 0.17, 0.02), DARK, on=["face", "skull", "breast"])


# ==== the fan =================================================================================================================
def plank(b, name, o, a, boards, thick, bone, y, seed=0, lean=0.1):
    """
    Old timber stood up from o at a degrees from upright (toward +X), its face ahead: boards (from, to, how high, tone) side by
    side in metres across it, with a dark seam between, chipped corners, and the grain drawn down each. Gives at(u, v, lift),
    its front face, for what is cut in it: u across, v up from o.
    """
    r = math.radians(a); up = np.array([math.sin(r), lean * math.cos(r), math.cos(r)]); up /= np.linalg.norm(up); x = unit(math.cos(r), 0, -math.sin(r)); n = np.cross(up, x) * -1; n = n if n[1] < 0 else -n
    o = np.array(o, float) + (0, y, 0); rs = np.random.RandomState(seed)
    at = lambda u, v, l: o + np.ravel(u)[:, None] * x + np.ravel(v)[:, None] * up + (np.ravel(np.broadcast_to(l, np.shape(u))) + thick / 2)[:, None] * n
    for i, (u0, u1, h, g) in enumerate(boards):
        P, e = [], 0.0075; q = rs.uniform(-0.6, 0.6)
        for v, w in ((0.0, 0), (h * 0.55, 0), (h - 0.016, 0), (h, 1)):
            for u, s in ((u0, 1), (u1, -1)):
                k = e * rs.uniform(0.7, 1.7); t = (v if not w else h + q * (0.012 if s > 0 else -0.012)); d = 0.011 * w + 0.0012 * rs.rand(); j = 0.003 * rs.uniform(-1, 1)
                for f in (1, -1):
                    P += [o + x * (u + s * (d + k) + j) + up * t + n * f * (thick / 2 - 0.007 * w), o + x * (u + s * d + j) + up * t + n * f * (thick / 2 - k * 0.8 - 0.004 * w)]
        V, F = hull(P, 7.0); c = tone(V, F, WOOD) * g; c *= (0.72 + 0.28 * smoothstep(0.1, 0.3, (V - o) @ up))[:, None] * (1 + 0.1 * noise(V, 0.6, seed + i))[:, None]
        b.add(f"{name}b{i}", (V, F), None, bone, tint=np.clip(c, 0, 1), fuse=False, surface="shell")
        w = u1 - u0
        for j in range(3 if w > 0.05 else 1):                              # the grain, on both faces
            u = u0 + w * ((j + 0.5 + rs.uniform(-0.25, 0.25)) / (3 if w > 0.05 else 1)); v0, v1 = h * rs.uniform(0.3, 0.62), h * rs.uniform(0.72, 0.93); m = (v0 + v1) / 2; O = brush([(u, v0), (u + rs.uniform(-0.004, 0.004), m), (u + rs.uniform(-0.002, 0.002), v1)], 0.0042, 7)
            b.add(f"{name}g{i}{j}", cutout(at, O, 0.0006, 0.003, 0.2), GRAIN, bone, fuse=False, surface="shell")
            b.add(f"{name}k{i}{j}", cutout(at, [(p + 0.007, q_ - 0.02) for p, q_ in O], -thick + 0.0022, 0.003, 0.2), GRAIN, bone, fuse=False, surface="shell")
    return at


FO = np.array([0.012, 0.0, 0.345])               # where the tablets come together
#        angle, height, boards' edges, how far back, its signs, their size
FAN = [(-1.5, 0.475, (-0.066, -0.045, 0.026, 0.064), 0.168, "CSA", 0.062), (20, 0.445, (-0.052, 0.034, 0.052), 0.176, "MNR", 0.057), (42, 0.43, (-0.052, 0.032, 0.052), 0.168, "YOM", 0.056), (65, 0.415, (-0.051, 0.036, 0.051), 0.176, "RHV", 0.054), (89, 0.4, (-0.049, 0.031, 0.049), 0.168, "SP", 0.056),
       (-24.5, 0.42, (-0.052, -0.034, 0.052), 0.176, "YPM", 0.056), (-47, 0.405, (-0.051, -0.033, 0.051), 0.168, "MOL", 0.054), (-70, 0.39, (-0.048, -0.031, 0.048), 0.176, "LS", 0.056)]


def add_fan(b):
    for i, (a, h, E, y, text, size) in enumerate(FAN):
        rs = np.random.RandomState(40 + i); boards = [(p, q, h * (1 - (0.0 if q - p > 0.06 else 0.05)), 1.0 if q - p > 0.06 else 0.86) for j, (p, q) in enumerate(zip(E, E[1:]))]; mid = max(zip(E, E[1:]), key=lambda q: q[1] - q[0]); mid = sum(mid) / 2
        at = plank(b, f"tab{i}", FO, a, boards, 0.047, "body", y, seed=i)
        n = len(text); top = h - 0.056; low = 0.232 if n == 3 else 0.262; places = [(mid - 0.004 * (1 if j % 2 else -1), top - (top - low) * j / (n - 1)) for j in range(n)]
        # the signs are read upright on the steep ones and along the board on the level ones, as the drawing turns them
        rd.runes(b, f"sign{i}", at, text, places, size, "body", w=0.165, lift=0.003, turn=0.0)
        # moss crept up from the mound, a ragged growth on each face
        for f, l in ((1, 0.0045), (-1, -0.047 - 0.0015)):
            w0, w1 = E[0] - 0.002, E[-1] + 0.002; m = 14; T = [(w0 + (w1 - w0) * j / m, 0.15 + (0.05 * (f < 0)) + 0.016 * (j % 2) + 0.022 * rs.rand() + 0.05 * abs(j / m - 0.5) ** 1.5 * 2.8) for j in range(m + 1)]
            V, F = cutout(at, [(w0, 0.08)] + T + [(w1, 0.08)], l, 0.006, 0.05); b.add(f"creep{i}{f}", (V, F), None, "body", tint=ramp(0.5 + 0.5 * noise(V, 1.0, i), [(0, MOSS[0]), (0.6, MOSS[1]), (1, MOSS[2])]), fuse=False, surface="leaf")
        if i % 2 == 0:                                                      # and a stain of it toward the top of every other back
            c = (rs.uniform(-0.015, 0.02), h * 0.74); O = [(c[0] + 0.03 * math.cos(t) * g, c[1] + 0.045 * math.sin(t) * g) for t, g in ((2 * math.pi * j / 17, rs.uniform(0.62, 1.05)) for j in range(17))]
            V, F = cutout(at, O, -0.047 - 0.0016, 0.005, 0.05); b.add(f"stain{i}", (V, F), None, "body", tint=ramp(0.5 + 0.5 * noise(V, 1.0, i + 9), [(0, MOSS[0]), (1, MOSS[1])]), fuse=False, surface="leaf")
        # vines over the backs
        if i % 2:
            r = math.radians(a); L = [(0.02, 0.1), (0.035, 0.2), (0.0, 0.26), (0.022, 0.32), (-0.012, h * 0.86)]; P = at(np.array([q[0] for q in L]), np.array([q[1] for q in L]), -0.047 - 0.006)
            ropes(b, f"backvine{i}", [(P, [0.0085, 0.008, 0.0075, 0.006, 0.003])], "body", ROOT[1:], per=4)
        if i == 4 or i == 7:                                                # moss hung from the level ones
            for j in range(4):
                u, v = E[-1] if a > 0 else E[0], 0.2 + 0.05 * j; p = at(np.array([u * 0.96]), np.array([v]), -0.02)[0]; l = (0.13, 0.17, 0.1, 0.12)[j] * (1 if i == 4 else 0.62)
                ropes(b, f"hang{i}{j}", [([p + (0, 0, 0.012), p + (0.006, 0.004, -l * 0.45), p + (-0.004, 0.0, -l)], [0.0115, 0.0085, 0.0025])], "body", ("#3C452B", "#303924"), per=4)


# ==== the mound ================================================================================================================
def add_mound(b, tree):
    k = lambda p, m: p[1] > -0.075 and abs(p[2] - C[2]) < 0.2 and (p[2] > 0.33 + 0.04 * math.sin(9 * p[0] + 30 * p[1]) or (p[1] > 0.09 and p[2] > 0.2 + 0.03 * math.sin(17 * p[0])))
    foliage(b, "fall", tree, lambda p, m: k(p, m) and p[2] > 0.17, "body", 3, size=0.085, gap=0.029, tries=3500, tones=("#2B331F", "#414A2C", "#566037"), lift=0.55, most=170)
    foliage(b, "rust", tree, lambda p, m: k(p, m), "body", 11, size=0.08, gap=0.058, tries=2000, tones=("#3D251E", "#573429", "#6E4631"), lift=0.7, most=46)
    foliage(b, "tan", tree, lambda p, m: k(p, m), "body", 21, size=0.078, gap=0.064, tries=2000, tones=("#403621", "#5F5130", "#77673C"), lift=0.72, most=36)
    # the moss of its back, from under the hood to the tail's end
    f = FOOT.at(tree)
    for j, (v0, v1, w, n, sd) in enumerate(((62, 97, 62, 9, 5), (40, 78, 70, 11, 6))):
        S = lambda u, s: np.array([f([a], [t], [0.0])[0] for a, t in zip(np.ravel((u - 0.5) * 2 * w), np.ravel(s))]).reshape(np.shape(u) + (3,))
        tier(b, f"back{j}", S, n, lambda u: np.full(np.shape(u), float(v0)), lambda u, v0=v0, v1=v1: v1 - 18 * np.abs(u - 0.5) * 2, "body", MOSS, deep=0.32, bump=0.012, thick=0.012, rise=0.008, per=6, nv=6, seed=sd, surface="leaf", tilt=0)
    for s in (1, -1):                                                       # and down both flanks
        S = lambda u, a, s=s: np.array([f([q * s], [t], [0.0])[0] for q, t in zip(np.ravel(a), np.ravel(26 + 52 * u))]).reshape(np.shape(u) + (3,))
        tier(b, f"flank{s}", S, 9, lambda u: np.full(np.shape(u), 28.0), lambda u: 84 - 14 * u, "body", MOSS, deep=0.42, bump=0.011, thick=0.012, rise=0.007, per=6, nv=6, seed=8 + s, surface="leaf", tilt=0)


# ==== the hood =================================================================================================================
HOOD = np.array([(0.0, 0.006, 0.436), (0.12, 0.05, 0.431), (0.26, 0.095, 0.408), (0.4, 0.128, 0.366), (0.55, 0.15, 0.305), (0.7, 0.164, 0.235), (0.85, 0.176, 0.16), (1.0, 0.184, 0.085)])


def hood(a, s, lift=0.0):
    """The hood's outside: a the bearing from straight ahead toward +X, s from its crown to its hem."""
    a, s = np.broadcast_arrays(np.asarray(a, float), np.asarray(s, float)); r = np.interp(s, HOOD[:, 0], HOOD[:, 1]) + lift; z = np.interp(s, HOOD[:, 0], HOOD[:, 2])
    lump = 1 + 0.035 * np.sin(5 * a + 6 * s) * np.minimum(s * 3, 1); return np.stack([HX + np.sin(a) * r * lump, -0.155 - np.cos(a) * r * 0.82 * lump, z + 0.3 * lift], -1)


def hanging(b, name, a0, a1, s0, s1, teeth, lift, bone, tones, seed, **kw):
    """One fall of moss over the hood between two bearings (degrees), from s0 down to s1(u), its hem in uneven locks."""
    S = lambda u, s: hood(np.radians(a0 + (a1 - a0) * u), s, lift)
    tier(b, name, S, teeth, lambda u: np.full(np.shape(u), float(s0)), s1 if callable(s1) else (lambda u: np.full(np.shape(u), float(s1))), bone, tones, seed=seed, surface="leaf", tilt=0, **kw)


def add_hood(b):
    kw = dict(deep=0.34, bump=0.014, thick=0.013, rise=0.006, per=5, nv=9)
    hanging(b, "hem", 47, 318, 0.42, lambda u: 1.0 - 0.1 * np.sin(math.pi * u), 24, 0.0, "head", MOSS, 2, **kw)
    hanging(b, "mid", 41, 326, 0.24, lambda u: 0.86 - 0.12 * np.sin(math.pi * u), 23, 0.011, "head", FELT, 4, **kw)
    # the short fringe over the eyes, longer to the sides of the face
    hanging(b, "fringe", -48, 48, 0.12, lambda u: 0.455 + 0.42 * np.abs(2 * u - 1) ** 2.6, 13, 0.011, "head", FELT, 6, deep=0.24, bump=0.012, thick=0.012, rise=0.01, per=5, nv=8)
    hanging(b, "cap", 0, 360, 0.0, lambda u: 0.42 - 0.08 * np.cos(2 * math.pi * u), 19, 0.02, "head", ("#26301E", "#3A452B", "#546138"), 9, deep=0.4, bump=0.013, thick=0.014, rise=0.004, per=5, nv=8, closed=True)
    b.add("crest", ell((HX, -0.155, 0.436), (0.045, 0.038, 0.016), sub=2), "#46532F", "head", fuse=False, surface="leaf")
    # a few dead leaves caught in it
    for i, (a, s, w, c) in enumerate((q[0], q[1], q[2] * 0.8, q[3]) for q in ((48, 0.52, 0.05, "#84623A"), (74, 0.7, 0.046, "#7A4632"), (22, 0.22, 0.04, "#8F7C48"), (-55, 0.4, 0.045, "#7A6A3C"), (160, 0.5, 0.05, "#7A4632"), (205, 0.68, 0.046, "#8F7C48"), (115, 0.36, 0.044, "#75633A"))):
        r = math.radians(a); p = hood(r, s, 0.024); n = unit(math.sin(r), -math.cos(r), 0.35); d = unit(math.sin(r + 0.9), -math.cos(r + 0.9), -1.4); d = unit(*(d - n * (d @ n))); x = np.cross(d, n)
        V, F = hull([p - d * w, p + d * w, p + d * w * 0.1 + x * w * 0.5, p + d * w * 0.1 - x * w * 0.5, p - d * w * 0.55 + x * w * 0.36, p - d * w * 0.55 - x * w * 0.36, p + n * 0.009, p - n * 0.004]); b.add(f"dead{i}", (V, F), None, "head", tint=tone(V, F, (c, "#A08A5C", "#4A3324")), fuse=False, surface="leaf")


# ==== the roots ================================================================================================================
def rooted(b, name, tree, starts, bone, seed=0, ground=0.012):
    """Roots let down over a skin from their starts (place, way, length on the skin, radius, then the places they run on through
    in the open to their ends), thick where they leave and drawn to a point."""
    L = []
    for i, (p, way, long, r, run) in enumerate(starts):
        P = creep(tree, p, way, long, r, n=7, wander=0.55, seed=seed + i, sunk=0.7) if long else [np.array(p, float)]
        P = list(P) + [np.array(q, float) for q in run]; m = len(P); L.append((P, r * np.interp(np.linspace(0, 1, m), [0, 0.15, 0.6, 0.85, 1], [0.7, 1, 0.86, 0.6, 0.16])))
    ropes(b, name, L, bone, ROOT, seg=8, per=3)


def add_roots(b, tree):
    # the breast's own bark: cracks down it, and roots grown into it side by side
    B = lambda a, z: np.array([HX + math.sin(math.radians(a)) * 0.3, -0.19 - math.cos(math.radians(a)) * 0.3, z])
    def on(a, z, l=0.0):
        d = -unit(math.sin(math.radians(a)), -math.cos(math.radians(a)), 0); h = tree.ray_cast(Vector(B(a, z)), Vector(d)); return np.array(h[0]) - d * l
    rs = np.random.RandomState(5)
    for i, a in enumerate((-58, -40, -25, -9, 8, 22, 38, 55)):
        z0, z1 = rs.uniform(0.1, 0.2), rs.uniform(0.02, 0.05); q = np.linspace(0, 1, 7); P = [on(a + 5 * math.sin(3 * t + i), z0 + (z1 - z0) * t, 0.0006) for t in q]
        b.add(f"crack{i}", outward(tube(P, 0.0042 * np.array([0.2, 0.8, 1, 0.9, 1, 0.6, 0.2]), seg=6, per=2)), "#251F18", "body", fuse=False)
    L = []
    for i, a in enumerate((-84, -72, -50, 47, 66, 79, 92, 104, -98)):
        q = np.linspace(0, 1, 8); r = rs.uniform(0.012, 0.018); L.append(([on(a + 7 * math.sin(4 * t + 1.7 * i), 0.215 - 0.2 * t, r * 0.35) for t in q], [r * k for k in (0.7, 1, 0.95, 1, 0.95, 1.05, 1.1, 0.9)]))
    ropes(b, "sheath", L, "body", ("#473F30", "#3F382B", "#4E4635"), seg=7, per=2)
    # roots that lie along the foot toward its tail
    f = FOOT.at(tree)
    L = []
    for i, (s, a0, a1, v0, v1, r) in enumerate(((1, 66, 98, 34, 84, 0.015), (1, 84, 96, 26, 70, 0.0165), (1, 52, 88, 48, 92, 0.012), (-1, 66, 98, 34, 84, 0.015), (-1, 84, 96, 26, 70, 0.0165), (-1, 52, 88, 48, 92, 0.012))):
        t = np.linspace(0, 1, 9); P = f(s * (a0 + (a1 - a0) * t + 7 * np.sin(7 * t + i)), v0 + (v1 - v0) * t, np.full(9, r * 0.55)); L.append((list(P), [r * k for k in (0.6, 1, 1, 0.95, 0.9, 0.8, 0.65, 0.4, 0.12)]))
    ropes(b, "along", L, "body", ROOT, seg=7, per=2)
    # over the mound, from its top down the front and the flanks to the ground
    rooted(b, "mroot", tree, [((0.06, -0.02, 0.5), (0.301, -0.570, -1.000), 0.3, 0.0165, [(0.2, -0.09, 0.09), (0.225, -0.11, 0.026), (0.249, -0.142, 0.013), (0.301, -0.123, 0.008)]),
                              ((0.12, 0.03, 0.47), (0.688, -0.190, -1.000), 0.33, 0.018, [(0.225, 0.03, 0.06), (0.215, 0.000, 0.013), (0.275, 0.029, 0.013), (0.331, 0.010, 0.009)]),
                              ((0.15, 0.09, 0.42), (0.602, 0.145, -1.000), 0.27, 0.014, [(0.205, 0.12, 0.07), (0.235, 0.15, 0.02), (0.258, 0.165, 0.012), (0.310, 0.204, 0.013)]),
                              ((0.03, -0.07, 0.45), (0.645, -0.285, -0.700), 0.25, 0.0125, [(0.21, -0.02, 0.12), (0.215, -0.03, 0.04)]),
                              ((-0.08, 0.0, 0.47), (-0.602, -0.190, -1.000), 0.33, 0.017, [(-0.205, -0.01, 0.07), (-0.23, -0.03, 0.018), (-0.258, -0.019, 0.012), (-0.318, -0.057, 0.012)]),
                              ((-0.13, 0.07, 0.44), (-0.602, 0.194, -1.000), 0.28, 0.014, [(-0.195, 0.12, 0.07), (-0.23, 0.16, 0.018), (-0.267, 0.175, 0.012), (-0.301, 0.213, 0.013)]),
                              ((0.03, 0.2, 0.44), (0.25, 1, -1), 0.3, 0.014, [(0.095, 0.225, 0.13), (0.125, 0.25, 0.06), (0.15, 0.29, 0.018), (0.2, 0.31, 0.012), (0.235, 0.345, 0.014)]),
                              ((-0.05, 0.2, 0.42), (-0.3, 1, -1), 0.28, 0.013, [(-0.08, 0.23, 0.13), (-0.105, 0.255, 0.06), (-0.12, 0.3, 0.018), (-0.17, 0.32, 0.012), (-0.2, 0.35, 0.014)])], "body", 3)
    # from under the hood down the breast and out over the ground
    rooted(b, "broot", tree, [((0.1, -0.2, 0.2), (0.258, -0.190, -1.000), 0.12, 0.018, [(0.16, -0.24, 0.05), (0.19, -0.285, 0.018), (0.215, -0.304, 0.013), (0.258, -0.285, 0.009)]),
                              ((0.13, -0.14, 0.2), (0.516, 0.097, -1.000), 0.13, 0.02, [(0.2, -0.14, 0.05), (0.235, -0.18, 0.02), (0.258, -0.204, 0.013), (0.310, -0.233, 0.010)]),
                              ((0.055, -0.25, 0.2), (0.129, -0.380, -1.000), 0.13, 0.0135, [(0.09, -0.3, 0.035), (0.095, -0.328, 0.013), (0.138, -0.356, 0.009)]),
                              ((-0.12, -0.22, 0.2), (-0.258, -0.190, -1.000), 0.13, 0.018, [(-0.185, -0.25, 0.05), (-0.22, -0.29, 0.018), (-0.241, -0.294, 0.013), (-0.292, -0.271, 0.013)]),
                              ((-0.15, -0.14, 0.2), (-0.516, 0.097, -1.000), 0.13, 0.019, [(-0.21, -0.13, 0.05), (-0.215, -0.142, 0.013), (-0.267, -0.152, 0.013), (-0.323, -0.180, 0.012)]),
                              ((-0.075, -0.25, 0.19), (-0.086, -0.380, -1.000), 0.12, 0.0125, [(-0.11, -0.3, 0.035), (-0.120, -0.328, 0.013), (-0.163, -0.347, 0.009)])], "body", 13)
    # the feelers that hang out of the dark of its face
    L = []
    for i, (x, l, w) in enumerate(((0.07, 0.15, 0.012), (0.035, 0.11, -0.012), (-0.045, 0.12, 0.014), (-0.085, 0.16, -0.012), (0.0, 0.075, 0.008))):
        p = np.array([HX + x, -0.268 + 0.35 * abs(x) * 0.6, 0.262]); L.append(([p + (0, 0.02, 0.012), p + (w * 0.5, -0.008, -l * 0.3), p + (-w * 0.7, -0.012, -l * 0.62), p + (w, -0.014, -l)], [0.0095, 0.009, 0.0068, 0.002]))
    ropes(b, "feeler", L, "head", ROOT, seg=7, per=4)


def tabletruin(src, out):
    k = Kit(src, coat="leaf"); b = Bird(k)
    add_body(b); tree = b.skin(0.0085)
    add_fan(b); add_mound(b, tree); add_hood(b); add_roots(b, tree)
    b.build(voxel=0.0095, smooth=4, band=0.006, wband=0.05)
    look = lambda u, v: ramp(np.hypot(u * 0.8 + 0.1, v), [(0, "#FFE0DC"), (0.4, "#FF8A84"), (0.85, "#FF3F45"), (1, "#E8242E")])
    almond = [(-1.0, -0.62), (-0.5, 0.05), (0.1, 0.55), (0.7, 0.86), (1.0, 0.74), (0.88, 0.02), (0.35, -0.6), (-0.3, -0.86)]
    # laid about the head's own middle, which is not the model's: each eye alone
    P, F, _ = k.surfaces[k.name]
    from mathutils.bvhtree import BVHTree
    skin = BVHTree.FromPolygons(P.tolist(), F); plain = so.Face
    class Aside(plain):
        def __init__(self, tree, p, n, s=1, up=(0, 0, 1.0)):
            plain.__init__(self, tree, (p[0], p[1], p[2]), n, s, up); self.p = self.p + (HX, 0, 0); f = self; self.at = so.caster(tree, lambda u, v: (f.p + f.x * u + f.y * v + f.n * 0.25, -f.n))
    ex.so.Face = Aside
    ex.eyes_of(b, skin, (0.047, -0.272, 0.302), unit(0.42, -0.9, 0.05), (0.034, 0.0235), almond, [(None, look, EYE)], "#2A0B0C", brow=(0.2, 0.5), line=0.3, rim=1.2, shut="#D8343A")
    for o in [k.arm.children[i] for i in range(len(k.arm.children))]:          # the head stands low in the hood: a whole nod would draw it over the eyes
        if o.type == "MESH":
            ease(o, {"head": 0.62})
    k.export(out)


if __name__ == "__main__":
    tabletruin(*args())
