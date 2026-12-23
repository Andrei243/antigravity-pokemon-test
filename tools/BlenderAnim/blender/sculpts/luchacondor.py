# Luchacondor (No. 2701 of our own, grown from Hawlucha) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/luchacondor.py -- <the export's Luchacondor.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kalos/2701-Luchacondor.jpg): Hawlucha grown into a condor and a champion:
# a broad green wrestler in a maroon and gold singlet, a bald pink neck in a white ruff, a green mask with maroon flames
# round two glaring eyes, a hooked beak, a headdress of long red feathers standing in a band of gold ones, black wings
# with red tips that hang from its forearms, and round its waist the belt: rows of gold feathers and a shield.
# It stands with both fists before it at the belt's height and out at its sides, so that the belt shows between the wings.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, frames, outward, on_ell, sibling, args

g_ = sibling("glacirune"); Bird, ramp, vane, ROUND = g_.Bird, g_.ramp, g_.vane, g_.ROUND
lock = sibling("lancerow").lock
petal = sibling("musadon").petal
cutout = sibling("totemsight").cutout
q_ = sibling("dryadeon"); seen, stroke = q_.seen, q_.stroke
clean_eyes = sibling("signalmus").clean_eyes
talon = sibling("rimeripper").talon

GREEN, GREEN2, GREEN3 = "#255F3D", "#1B4730", "#357850"
MAROON, FLAMES, GOLD, GOLD2, GOLD3 = "#7E1F38", "#9A2740", "#DDB13C", "#A9761F", "#F1D267"
BLACK, BLACK2, RED, ORANGE = "#2D3138", "#3E444E", "#B62A1B", "#DE4A24"
SKIN, SKIN2, WHITE, WHITE2 = "#BE7A70", "#96574F", "#D2CFD0", "#A9A3AB"
LEG, LEG2, CLAW, TAN, HORN, INK = "#93705F", "#6E5147", "#3E3638", "#B98052", "#4E3A38", "#17131A"

HC, HR = np.array([0, -0.03, 0.466]), np.array([0.054, 0.06, 0.054])
SH, EL, WR = np.array([0.098, 0.002, 0.368]), np.array([0.153, 0.036, 0.306]), np.array([0.143, -0.066, 0.272])


def add_body(b):
    k = b.k
    k.add("pelvis", ell((0, 0.006, 0.226), (0.071, 0.058, 0.05)), GREEN, "body")
    k.add("waist", ell((0, 0.002, 0.283), (0.069, 0.054, 0.062)), GREEN, "body")
    k.add("chest", ell((0, 0.004, 0.345), (0.094, 0.066, 0.06)), GREEN, "body")
    k.add("pec", ell((0.04, -0.036, 0.35), (0.047, 0.032, 0.036), rot=(0, 10, 0)), GREEN, "body", mirror=True)
    k.add("lat", ell((0.05, 0.026, 0.345), (0.05, 0.042, 0.06)), GREEN, "body", mirror=True)
    k.add("thigh", ell((0.066, -0.008, 0.168), (0.05, 0.057, 0.074), rot=(8, -10, 0)), GREEN, "leg{s}", mirror=True)
    k.add("knee", ell((0.076, -0.024, 0.128), (0.036, 0.04, 0.038)), GREEN, "leg{s}", mirror=True)
    k.add("cuff", tube([(0.076, -0.012, 0.13), (0.08, 0.004, 0.092)], [0.034, 0.026]), GREEN, "leg{s}", mirror=True)


def add_arms(b):
    k = b.k
    k.add("shoulder", ell(SH + (0.004, 0, 0.0), (0.04, 0.044, 0.042)), GREEN, "wing{s}", mirror=True)
    k.add("trap", ell((0.052, 0.012, 0.388), (0.05, 0.036, 0.028), rot=(0, 18, 0)), GREEN, "body", mirror=True)
    k.add("upper", tube([SH, (SH + EL) / 2 + (0.01, 0.004, 0.004), EL], [0.036, 0.034, 0.03]), GREEN, "wing{s}", mirror=True)
    k.add("fore", tube([EL, (EL + WR) / 2 + (0.006, 0, 0.004), WR], [0.031, 0.029, 0.021]), GREEN, "wing{s}", mirror=True)
    k.add("neck", tube([(0, 0.008, 0.38), (0, -0.01, 0.42), (0, -0.024, 0.45)], [0.05, 0.043, 0.041]), SKIN, "head")
    k.add("wattle", ell((0, -0.044, 0.412), (0.026, 0.02, 0.03)), SKIN, "head")
    k.add("head", ell(HC, HR), GREEN, "head")
    k.add("jaw", ell(HC + (0, -0.018, -0.026), (0.041, 0.043, 0.032)), GREEN, "head")
    # the mask ends in a hem under the jaw
    k.paint(lambda P: inside(P[:, 2] - 0.425 - 0.25 * (P[:, 1] + 0.03), 0.003) * (P[:, 2] > 0.37), SKIN, on=["neck", "jaw", "head", "wattle"])
    k.paint(lambda P: 0.5 * inside(np.abs(P[:, 2] - 0.402 + 0.35 * P[:, 1]) - 0.0035, 0.003), SKIN2, on=["neck", "wattle"])
    k.paint(lambda P: 0.5 * smoothstep(0.02, 0.07, P[:, 1]), GREEN2, on=["lat", "chest", "waist", "pelvis"])


def add_singlet(b, tree):
    """The maroon of its singlet, each panel in a gold hem, laid on chest, back and thighs."""
    def panel(name, at, O, bone, hem=0.0042, **kw):
        m = np.mean(O, 0); P = np.array(spline([(*q, 0) for q in O], closed=True, per=3))[:, :2] if kw.pop("soft", False) else np.array(O, float)
        T = np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); N = np.stack([T[:, 1], -T[:, 0]], 1)
        N = N if ((P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]).sum() > 0) else -N
        b.add(name + "hem", cutout(at, (P + N * hem).tolist(), 0.0022, 0.006, 0.011), GOLD, bone, fuse=False, surface="cloth", **kw)
        b.add(name, cutout(at, P.tolist(), 0.0038, 0.006, 0.011), MAROON, bone, fuse=False, surface="cloth", **kw)
    front, rear = seen(tree, (0, 0, 0), (0, -1, 0)), seen(tree, (0, 0, 0), (0, 1, 0))
    panel("breast", front, [(0.02, 0.352), (0.029, 0.342), (0.038, 0.35), (0.047, 0.341), (0.056, 0.351), (0.066, 0.344), (0.079, 0.362), (0.083, 0.335), (0.074, 0.306), (0.03, 0.306), (0.026, 0.326)], "body", mirror=True)
    panel("rearpanel", rear, [(-0.03, 0.378), (-0.046, 0.366), (-0.042, 0.35), (-0.058, 0.338), (-0.05, 0.318), (-0.054, 0.304), (-0.078, 0.306), (-0.087, 0.335), (-0.08, 0.375), (-0.055, 0.39)], "body", mirror=True)
    c = np.array([0.066, -0.008, 0.17]); th = seen(tree, c, unit(-0.16, -1, 0.05))
    panel("thighin", th, [(-0.034, 0.03), (0.004, 0.047), (0.02, 0.03), (0.016, 0.006), (0.004, -0.02), (-0.004, -0.045), (-0.016, -0.03), (-0.031, -0.012)], "leg{s}", mirror=True)
    th = seen(tree, c, unit(0.93, -0.36, 0.05))
    panel("thighout", th, [(-0.028, 0.026), (-0.012, 0.016), (-0.008, 0.032), (0.006, 0.014), (0.016, 0.026), (0.03, 0.008), (0.022, -0.008), (0.012, 0.0), (0.004, -0.024), (-0.006, -0.004), (-0.016, -0.016), (-0.02, 0.004)], "leg{s}", hem=0.0036, mirror=True)


def add_legs(b):
    for i in range(9):                                                     # down over the shank
        a = 2 * math.pi * i / 9 + 0.2; o = np.array([math.sin(a), -math.cos(a), 0])
        b.add(f"down{i}", lock(np.array([0.08, 0.002, 0.108]) + o * 0.022, (o[0] * 0.35, o[1] * 0.35, -1), 0.034, 0.024, 0.012, up=o), GREEN2 if i % 2 else GREEN, "leg{s}", fuse=False, mirror=True)
    P = [(0.08, 0.004, 0.105), (0.083, 0.014, 0.066), (0.085, 0.002, 0.026)]
    L = spline(P, n=25); V, F = outward(tube(L, 0.0185 + 0.0016 * np.sign(np.sin(np.arange(25) * 1.57)), seg=12, per=1)); C = np.where((np.sin(np.clip(np.rint((0.105 - V[:, 2]) / 0.0033), 0, 24) * 1.57) > 0)[:, None], srgb(LEG), srgb(LEG2))
    b.add("shank", (V, F), None, "leg{s}", tint=C, fuse=False, mirror=True, surface="scales")
    f = np.array([0.085, -0.002, 0.021])
    b.add("instep", outward(ell(f + (0, -0.006, 0.002), (0.024, 0.03, 0.02), sub=3)), LEG, "leg{s}", fuse=False, mirror=True, surface="scales")
    for i, (a, Lg) in enumerate(((-34, 0.06), (2, 0.068), (40, 0.06), (165, 0.036))):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0])
        P = [f + d * 0.008, f + d * Lg * 0.5 + (0, 0, 0.006), f + d * Lg * 0.85 + (0, 0, -0.004), f + d * Lg - (0, 0, 0.0085)]
        b.add(f"toe{i}", outward(tube(P, [0.0145, 0.0125, 0.0125, 0.0105], seg=10, per=4)), LEG, "leg{s}", fuse=False, mirror=True, surface="scales")
        p = P[-1]; talon(b, f"claw{i}", [p + (0, 0, 0.006) - d * 0.003, p + d * 0.015 + (0, 0, 0.007), p + d * 0.028 - (0, 0, 0.011)], 0.0145, d * 0.3 + np.array([0, 0, 1.0]), "leg{s}", [(0, "#5A4E50"), (1, "#2C2628")], mirror=True)


def quill(b, name, p, d, L, w, face, stops, bone, off=0.0, bow=0.0, tilt=8.0, thick=0.0068, mirror=True, shape=ROUND):
    """A long feather from p along d, its face looking along face, colours running to its tip, one half in its own shade."""
    p, d = np.array(p, float), unit(*d); n = np.array(face, float); n = unit(*(n - d * (n @ d))); s = np.cross(d, n); t = np.array([q[0] for q in shape])
    P = [p + n * off + d * L * f + s * L * bow * (f - f * f * 1.4) - n * L * 0.05 * f * f for f in t]
    (V, F), f, g, u = vane(P, np.array([q[1] for q in shape]) * w / 2, np.array([q[2] for q in shape]) * w / 2, n, thick, tilt)
    C = ramp(f + 0.06 * np.abs(g) * (f < 0.95), stops) * np.where(g > 0.5, 0.82, np.where(np.abs(g) < 0.5, 1.08, 1.0))[:, None]
    b.add(name, (V, F), None, bone, tint=np.clip(C, 0, 1), fuse=False, mirror=mirror, surface="leaf")


def add_wings(b):
    """Each wing hangs from its forearm: long feathers from the hand, shorter ones back to the elbow and under the arm, and
    two rows of green over their roots on the outer side."""
    arm = lambda t: WR + (EL - WR) * t if t <= 1 else EL + (SH - EL) * (t - 1); face = unit(0.56, -0.8, 0.12)                # broad to both cameras
    DARK = [(0, BLACK), (0.58, BLACK2), (0.64, BLACK2), (0.7, RED), (0.86, ORANGE), (1, "#EA5F2E")]; DARK2 = [(0, BLACK), (0.66, BLACK2), (0.72, BLACK2), (0.8, RED), (1, ORANGE)]
    G1 = [(0, GREEN2), (0.5, GREEN), (1, GREEN)]; G2 = [(0, GREEN), (0.6, GREEN3), (1, GREEN)]
    way = lambda t: unit(0.5 - 0.16 * min(t, 1), -0.02 + 0.66 * min(t, 1) - 0.25 * max(t - 1, 0), -1.0)
    for i in range(13):
        t = -0.14 + 1.75 * (i / 12) ** 1.1; L = np.interp(t, [-0.14, 0.12, 0.5, 1, 1.6], [0.268, 0.29, 0.28, 0.23, 0.138])
        quill(b, f"long{i}", arm(t) + (0, 0, -0.008), way(t), L, 0.046 if t < 1 else 0.04, face, DARK if t < 0.75 else DARK2, "wing{s}", off=0.0014 * (i % 3) - 0.002)
    for i in range(12):
        t = -0.1 + 1.72 * i / 11; L = np.interp(t, [-0.1, 0.12, 0.5, 1, 1.6], [0.108, 0.13, 0.13, 0.11, 0.08])
        for s, g in ((1, 1.0), (-1, 0.86)):
            quill(b, f"cover{i}{s}", arm(t), way(t), L * g, 0.043, face, G1, "wing{s}", off=(0.0075 + 0.0014 * (i % 3)) * s)
    for i in range(12):
        t = -0.06 + 1.7 * i / 11
        for s in (1, -1):
            quill(b, f"small{i}{s}", arm(t) + (0.002, 0, 0.012), way(t), np.interp(t, [0, 1, 1.6], [0.07, 0.078, 0.06]), 0.038, face, G2, "wing{s}", off=(0.014 + 0.0014 * (i % 3)) * s)
    for i in range(7):                                                     # a tuft at the shoulder's top
        a = math.radians(-70 + 30 * i); o = np.array([0.6 + 0.4 * math.cos(a), math.sin(a), 0.1])
        b.add(f"epaulet{i}", lock(SH + (0.012, 0, 0.03) + unit(*o) * 0.026, (o[0], o[1], -1.1), 0.045, 0.03, 0.012, up=o), (GREEN3, GREEN)[i % 2], "wing{s}", fuse=False, mirror=True)


def add_hands(b):
    """A fist of talons at the end of each wing, before it at the belt's height."""
    d = unit(-0.1, -1, -0.12); c = WR + d * 0.028; x = unit(*np.cross(d, (0, 0, 1.0))); z = np.cross(x, d)
    b.add("wrist", outward(tube([WR - d * 0.006, WR + d * 0.02], [0.0205, 0.0205], seg=12)), LEG, "wing{s}", fuse=False, mirror=True, surface="scales")
    b.add("palm", outward(ell(c + d * 0.004, (0.0225, 0.0235, 0.0205), sub=3)), LEG, "wing{s}", fuse=False, mirror=True, surface="scales")
    for i, t in enumerate((-1, 0, 1)):
        p = c + x * t * 0.0135 + z * 0.0135
        P = [p, p + d * 0.022 + z * 0.006, p + d * 0.034 - z * 0.01, p + d * 0.027 - z * 0.025]
        b.add(f"finger{i}", outward(tube(P, [0.0085, 0.009, 0.0088, 0.0075], seg=9, per=4)), "#A17C69", "wing{s}", fuse=False, mirror=True, surface="scales")
        talon(b, f"nail{i}", [P[3] + z * 0.003, P[3] - z * 0.013 - d * 0.004, P[3] - z * 0.02 - d * 0.017], 0.0115, d, "wing{s}", [(0, "#5A4E50"), (1, "#2C2628")], mirror=True)
    p = c - x * 0.018 - z * 0.004; P = [p, p + d * 0.016 - x * 0.006 - z * 0.006, p + d * 0.024 + x * 0.004 - z * 0.016]
    b.add("thumb", outward(tube(P, [0.0085, 0.0085, 0.007], seg=9, per=4)), LEG, "wing{s}", fuse=False, mirror=True, surface="scales")


def add_belt(b, tree):
    """The title: four rows of gold feathers that run back round the waist from a shield in a burst of longer ones."""
    b.add("beltcore", outward(ell((0, 0.002, 0.27), (0.078, 0.064, 0.044), sub=4)), GOLD2, "body", fuse=False, surface="metal")
    E = np.array([0.0815, 0.0675]); n = 0
    for r, z in enumerate((0.238, 0.256, 0.276, 0.295)):
        k_ = 1 - 0.55 * ((z - 0.268) / 0.05) ** 2 * 0.35
        for i in range(12):
            a = 172 - 13.6 * (i + 0.5 * (r % 2))
            if a < 14:
                continue
            q = math.radians(a); p = np.array([E[0] * math.sin(q) * k_, 0.002 - E[1] * math.cos(q) * k_, z]); o = unit(math.sin(q) / E[0], -math.cos(q) / E[1], 0); s = unit(*np.cross((0, 0, 1.0), o))
            tone = (("#84540F", "#C99628", GOLD3), ("#6E4510", "#A8781F", "#DDB445"), ("#93611A", "#D8A832", "#F6DC7E"))[(i + 2 * r) % 3]
            petal(b, f"gold{n}", p - s * 0.012 - o * 0.002, s * 1.0 + np.array([0, 0, 0.32 * (z - 0.262) / 0.03]) + o * 0.1, o, 0.05, 0.026, [(0, tone[0]), (0.5, tone[1]), (1, tone[2])], "body", curl=0.13, thick=0.0062, mirror=True, shape=(0.6, 0.95, 1.0, 0.72, 0.05)); n += 1
    c = np.array([0, -0.074, 0.27]); f = np.array([0, -1.0, 0.04])
    for ring, (m, L, w, y) in enumerate(((15, 0.068, 0.022, 0.0), (13, 0.056, 0.021, -0.005))):
        for i in range(m):
            a = math.radians(-90 + 360 * (i + 0.5 * ring) / m) ; d = np.array([math.cos(a), 0.14, math.sin(a)]); g = 1 + 0.22 * max(math.sin(a), 0) - 0.1 * max(-math.sin(a), 0)
            petal(b, f"burst{ring}{i}", c + d * 0.012 + (0, 0.004 + y, 0), d, f, L * g, w, [(0, "#8A5C18"), (0.5, "#C99A30" if ring else "#B78526"), (1, GOLD3)], "body", curl=0.08, thick=0.0065, shape=(0.6, 0.9, 1.0, 0.74, 0.05))
    flat = lambda y: (lambda u, v, l: np.stack([np.ravel(u), y + 0.5 * np.ravel(u) ** 2 / 0.05 - np.ravel(np.broadcast_to(l, np.shape(u))), np.ravel(v) + c[2]], 1))
    S = [(0, 0.045), (0.018, 0.036), (0.032, 0.037), (0.0325, 0.0), (0.0275, -0.022), (0.014, -0.038), (0, -0.045)]; S = S + [(-x, y) for x, y in S[-2:0:-1]]; sc = lambda k_: [(x * k_, y * k_) for x, y in S]
    at = flat(-0.0845)
    for nm, O, lift, sunk, col in (("shield", sc(1.0), 0.004, 0.014, GOLD), ("shieldrim", sc(0.89), 0.0052, 0.008, GOLD2), ("shieldface", sc(0.81), 0.0064, 0.008, "#C9720F")):
        b.add(nm, cutout(at, O, lift, sunk, 0.012), col, "body", fuse=False, surface="metal")
    for i, (a, L, w, col) in enumerate(((-58, 0.03, 0.013, "#DE7A12"), (58, 0.03, 0.013, "#DE7A12"), (-34, 0.042, 0.014, "#EE8F16"), (34, 0.042, 0.014, "#EE8F16"), (-14, 0.05, 0.013, "#F4A62A"), (14, 0.05, 0.013, "#F4A62A"), (0, 0.057, 0.015, "#FBC850"))):
        q = math.radians(a); d = np.array([math.sin(q), math.cos(q)]); s = np.array([d[1], -d[0]]); o = np.array([0, -0.03]) + d * 0.002
        O = [tuple(o + d * L * f + s * w / 2 * g) for f, g in ((0, 0.25), (0.3, 0.85), (0.55, 1), (0.8, 0.6), (1, 0), (0.8, -0.6), (0.55, -1), (0.3, -0.85), (0, -0.25))]
        b.add(f"flame{i}", cutout(at, O, 0.0078 + 0.0008 * i, 0.006, 0.012), col, "body", fuse=False, surface="metal")


def add_ruff(b, tree):
    n = 0
    for r, (z, y0, m, L, w) in enumerate(((0.386, 0.004, 21, 0.05, 0.033), (0.402, 0.002, 18, 0.05, 0.033), (0.417, -0.002, 14, 0.042, 0.03))):
        for i in range(m):
            a = 2 * math.pi * (i + 0.5 * (r % 2)) / m; o = np.array([math.sin(a), -math.cos(a), 0]); fr = max(0.0, math.cos(a))
            R = np.array([0.086 - 0.013 * r, 0.06 - 0.007 * r]); p = np.array([R[0] * o[0], y0 + R[1] * o[1], z - 0.012 * fr])
            b.add(f"ruff{n}", lock(p, (o[0] * 0.8 * (1 - 0.6 * fr), o[1] * (0.35 + 0.1 * fr), -1 + 0.35 * (1 - fr)), L * (1 + 0.5 * fr ** 3 + 0.12 * math.sin(i * 2.3)), w, 0.018, up=o, flick=0.12), (WHITE, WHITE2, "#C2BEC2")[(i + r) % 3], "body", fuse=False, surface="fur"); n += 1
    b.add("ruffcore", outward(ell((0, 0.0, 0.396), (0.082, 0.06, 0.022), sub=3)), WHITE2, "body", fuse=False, surface="fur")


def add_tail(b):
    for i in range(9):
        t = (i - 4) / 4; q = [(0, BLACK), (0.62, BLACK2), (0.7, BLACK2), (0.79, RED), (1, ORANGE)]
        quill(b, f"tail{i}", (0.026 * t, 0.05 - 0.006 * abs(t), 0.225), (0.62 * t + 0.1, 0.62, -1), 0.205 - 0.022 * abs(t), 0.044, (0.0, 1, 0.55), q, "body", off=0.0022 * (2 - abs(i - 4) % 3) + 0.001 * i, mirror=False)


def add_mask(b, tree):
    """The maroon flames of the mask round each eye, on the brow and down the cheek."""
    p, n = on_ell(HC, HR, (0.6, -0.76, 0.12)); at = seen(tree, p, n)
    O = [(-0.026, 0.0), (-0.018, 0.012), (-0.006, 0.0165), (-0.004, 0.029), (0.008, 0.0205), (0.022, 0.032), (0.022, 0.0195), (0.041, 0.022), (0.031, 0.01), (0.044, 0.001), (0.029, -0.003), (0.034, -0.017), (0.019, -0.0105), (0.013, -0.024), (0.004, -0.0135), (-0.012, -0.0145), (-0.02, -0.01)]
    b.add("flames", cutout(at, O, 0.0016, 0.006, 0.01), FLAMES, "head", fuse=False, mirror=True, surface="cloth")
    p, n = on_ell(HC, HR, (0.9, -0.4, -0.35)); at = seen(tree, p, n)
    b.add("cheekmark", cutout(at, stroke([(-0.022, -0.008), (-0.006, -0.012), (0.01, -0.004), (0.02, 0.012)], 0.0052), 0.0016, 0.006, 0.01), FLAMES, "head", fuse=False, mirror=True, surface="cloth")
    at = seen(tree, HC + (0, -0.05, 0.03), unit(0, -0.8, 0.62))
    b.add("browmark", cutout(at, [(0, -0.014), (0.007, 0.0), (0.016, 0.006), (0.0075, 0.009), (0.0, 0.022), (-0.0075, 0.009), (-0.016, 0.006), (-0.007, 0.0)], 0.0016, 0.006, 0.01), FLAMES, "head", fuse=False, surface="cloth")
    # the hem under the jaw
    # the beak: a tan root, a dark hook, and the lower half beneath it
    P = [HC + np.array(q) for q in ((0, -0.046, -0.004), (0, -0.076, 0.002), (0, -0.106, -0.005), (0, -0.124, -0.024), (0, -0.122, -0.047))]
    V, F = tube(P, [0.026, 0.0232, 0.0195, 0.0125, 0.0015], seg=16, per=6); V = V * (0.92, 1, 1); L = spline(P, per=8); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1) / (len(L) - 1)
    b.add("beak", outward((V, F)), None, "head", tint=ramp(j + 0.03 * np.sin(V[:, 2] * 300), [(0, TAN), (0.36, "#C08A5C"), (0.44, "#8A6250"), (0.52, HORN), (0.8, "#5C4644"), (1, "#3A2C2C")]), fuse=False, surface="shell")
    V, F = tube([HC + np.array(q) for q in ((0, -0.04, -0.026), (0, -0.078, -0.024), (0, -0.1, -0.03))], [0.0205, 0.0165, 0.006], seg=12, per=4)
    b.add("lowbeak", outward((V * (0.92, 1, 1), F)), "#9C6A46", "head", fuse=False, surface="shell")
    b.add("nostril", outward(ell(HC + (0.0195, -0.084, 0.006), (0.003, 0.0062, 0.0034), sub=2)), "#4A3028", "head", fuse=False, mirror=True)
    b.add("browridge", outward(tube([HC + np.array(q) for q in ((0.013, -0.062, 0.013), (0.032, -0.0535, 0.0225), (0.05, -0.034, 0.034))], [0.0045, 0.0068, 0.003], seg=9, per=5)), GREEN2, "head", fuse=False, mirror=True, surface="cloth")


def add_crown(b):
    """The headdress: a gold band across the brow, gold feathers standing in it, and behind them the long red plumes that
    rise, stream back and fall over its shoulders."""
    arc = lambda a: HC + np.array([0.0575 * math.sin(a), -0.034 * math.cos(a) + 0.004, 0.047 * math.cos(a) - 0.006]) + np.array([0, 0.016, 0.0]) * (1 - math.cos(a))
    A = np.radians(np.linspace(-116, 116, 41)); L = np.array([arc(a) for a in A])
    b.add("band", outward(tube(L, [0.0068] * 41, seg=8, per=1)), GOLD, "head", fuse=False, surface="metal")
    b.add("band2", outward(tube(L + (0, -0.006, -0.0055), [0.0042] * 41, seg=7, per=1)), GOLD2, "head", fuse=False, surface="metal")
    out_ = lambda a, back: unit(math.sin(a), back, math.cos(a))
    for r, (m, Lg, back, w) in enumerate(((13, 0.045, 0.25, 0.021), (12, 0.036, -0.12, 0.018))):
        for i in range(m):
            a = math.radians(-104 + 208 * i / (m - 1)); petal(b, f"leaf{r}{i}", arc(a) + (0, 0.004 - 0.004 * r, 0), out_(a, back), (0.0, -1, 0.35), Lg, w, [(0, "#8A5C18"), (0.45, "#C99A30"), (1, GOLD3)], "head", curl=-0.05, thick=0.006, shape=(0.6, 0.9, 1.0, 0.76, 0.06))
    petal(b, "heart", arc(0) + (0, -0.007, 0.0), (0, 0.1, 1), (0, -1, 0.3), 0.056, 0.022, [(0, "#8E1F1C"), (0.5, "#B92A20"), (1, ORANGE)], "head", curl=0.02, thick=0.0085, shape=(0.6, 0.95, 1.0, 0.7, 0.05))
    g = arc(0) + (0, -0.0115, 0.002)
    for nm, k_, y, col in (("gemrim", 1.0, 0.0, GOLD), ("gem", 0.68, -0.0025, "#1F7A4E")):
        from sculptkit import hull
        b.add(nm, hull([g + (x * k_, y + d_, z * k_) for x, z in ((-0.0095, 0.011), (0.0095, 0.011), (0.0075, -0.011), (-0.0075, -0.011)) for d_ in (-0.003, 0.005)]), col, "head", fuse=False, surface="metal")
    b.add("scalp", outward(ell(HC + (0, 0.022, 0.012), (0.055, 0.052, 0.055), sub=3)), GREEN2, "head", fuse=False, surface="leaf")
    n = 0; RD = [(0, GREEN2), (0.2, "#28603F"), (0.32, "#6A3A26"), (0.45, "#A9291F"), (0.85, "#CF3B22"), (1, ORANGE)]; GR = [(0, GREEN2), (0.55, GREEN), (0.72, "#7E3524"), (0.85, "#BE3320"), (1, ORANGE)]
    for r, (m, span, up, back, fall, w, s0) in enumerate(((13, 90, 0.09, 0.178, 0.075, 0.032, 0), (12, 94, 0.068, 0.155, 0.09, 0.032, 1), (10, 100, 0.042, 0.12, 0.115, 0.032, 0), (7, 95, 0.02, 0.085, 0.13, 0.034, 1))):
        for i in range(m):
            t = (i / (m - 1)) * 2 - 1; a = math.radians(span * t); o = out_(a, 0.0); g = 1 + 0.12 * math.sin(i * 2.7 + r * 1.3); p = arc(a) + (0, 0.014, 0) - o * 0.012 * r; dn = fall * (1 - 0.35 * abs(t)); bk = back * g
            P = [p, p + o * up * 0.72 + (0, bk * 0.14, 0), p + o * up + (0, bk * 0.45, 0), p + o * up * 0.95 + (0, bk * 0.76, -dn * 0.35), p + o * up * 0.85 + (0, bk * 1.0, -dn * 1.05)]
            L_ = spline(P, n=13); q = np.linspace(0, 1, 13); W = np.interp(q, [0, 0.15, 0.5, 0.78, 0.92, 1], [0.35, 0.7, 1, 0.8, 0.42, 0.02]) * w / 2
            (V, F), f, u, sd = vane(L_, W, W, o + np.array([0, 0.25, 0.35]), 0.0072, 0)
            C = ramp(f, RD if (i + s0) % 3 else GR); e = (np.abs(u) > 0.5) & (f > 0.5) & (f < 0.97); C = C * np.where(u > 0.5, 0.86, 1.0)[:, None]; C[np.abs(u) < 0.5] *= 1.12
            b.add(f"plume{n}", (V, F), None, "head", tint=np.clip(C, 0, 1), fuse=False, surface="leaf"); n += 1
    # the two streamers before each shoulder
    for i, (x, y, Lg, stops) in enumerate(((0.05, 0.004, 0.125, [(0, GOLD2), (0.12, RED), (0.8, "#A9291F"), (1, ORANGE)]), (0.044, -0.012, 0.135, [(0, GOLD2), (0.12, GREEN3), (0.8, GREEN), (1, "#8DA23C")]))):
        p = HC + np.array([x, y + 0.012, -0.022]); P = [p, p + (0.012, -0.012, -0.035), p + (0.014, -0.034, -0.08), p + (0.004, -0.052, -Lg)]
        L_ = spline(P, n=11); W = np.interp(np.linspace(0, 1, 11), [0, 0.2, 0.7, 0.9, 1], [0.5, 0.85, 1, 0.6, 0.03]) * 0.0125
        for nm, k_, th, st in (("hem", 1.28, 0.005, None), ("", 1.0, 0.0078, stops)):
            (V, F), f, u, sd = vane(L_, W * k_, W * k_, (0.75, -0.6, 0.2), th); b.add(f"streamer{i}{nm}", (V, F), GOLD if st is None else None, "head", tint=None if st is None else ramp(f, st), fuse=False, mirror=True, surface="cloth")


EYE = [(-1.0, -0.42), (-0.5, 0.02), (0.0, 0.34), (0.5, 0.66), (1.0, 0.94), (1.02, 0.2), (0.66, -0.5), (0.05, -0.82), (-0.6, -0.8)]


def look(u, v):
    """A white eye, a small iris drawn in toward the beak under the brow."""
    C = np.tile(srgb("#F1EEEA"), (len(u), 1)); r = np.hypot((u + 0.12) / 0.44, (v - 0.02) / 0.52); C[v > 0.62 * u + 0.12] = srgb("#CFC8C6")
    C[r < 1] = srgb("#5B3A34"); C[r < 0.66] = srgb(INK); C[np.hypot((u + 0.28) / 0.12, (v - 0.12) / 0.14) < 1] = (1, 1, 1)
    return C


def luchacondor(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b)
    trunk = b.skin(0.0055)
    add_singlet(b, trunk); add_belt(b, trunk); add_legs(b); add_tail(b)
    add_arms(b)
    tree = b.skin(0.0055)
    add_wings(b); add_hands(b); add_ruff(b, tree); add_mask(b, tree); add_crown(b)
    b.build(voxel=0.0055, smooth=4, band=0.005, wband=0.03)
    n = unit(0.62, -0.77, 0.08); p = on_ell(HC, HR, (0.6, -0.76, 0.1))[0]
    clean_eyes(b, p, n, (0.0188, 0.0138), EYE, look, INK, rim=INK, rimwide=1.24, cut=(0.18, 0.62), line=0.44, lift=0.0016)
    k.export(out)


if __name__ == "__main__":
    luchacondor(*args())
