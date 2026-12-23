# Yokozan (No. 2297 of our own, grown from Hariyama) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/yokozan.py -- <the export's Yokozan.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2297-Yokozan.jpg): the wrestler become its sport's grand champion, a
# red boar of a man as wide as he is tall: a pale belly under two slabs of chest, a tusked scowling face, his hair swept
# back into a topknot, forearms scaled in red and navy that end in enormous hands, and round his waist, over a navy skirt
# and an embroidered apron edged in gold, the thick white rope with its paper streamers that only a champion wears.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, cord, slab, lathe, srgb, inside, smoothstep, tri, unit, spline, on_ell, outward, sibling, args

gl = sibling("glacirune")
Bird, vane = gl.Bird, gl.vane
steady, lay_eyes, lick = gl.steady, gl.lay_eyes, sibling("kirinine").lick
cutout, strand, normals = sibling("totemsight").cutout, sibling("bovarch").strand, sibling("atlascross").normals

RED, RED_LIGHT, RED_DARK = "#9E3944", "#B64B53", "#6C2632"
CREAM, CREAM_DARK, NAVY, NAVY_DARK, NAVY_LIGHT = "#EDE4CD", "#C9B89E", "#3A3C5A", "#25263D", "#555A80"
GOLD, ROPE, ROPE2, PAPER = "#D9AE4E", "#F1EEE4", "#D3CEC0", "#F6F5EE"
HAIR, HAIR_LIGHT, HAIR_DARK, TIE = "#4B3F39", "#64564C", "#362C29", "#B08A5C"
CLAW, NOSE, INK, IVORY, EYE = "#8A746A", "#6B3A41", "#23141A", "#F3E6C8", "#F6CF3C"

H, HR = np.array([0.0, -0.118, 0.668]), np.array([0.084, 0.084, 0.076])               # the skull


def add_body(b):
    b.add("belly", ell((0, -0.03, 0.425), (0.168, 0.15, 0.122)), RED, "body")
    b.add("hips", ell((0, 0.012, 0.315), (0.16, 0.13, 0.09)), NAVY, "body")
    b.add("chest", ell((0, 0.012, 0.535), (0.19, 0.13, 0.095)), RED, "body")
    b.add("back", ell((0, 0.07, 0.505), (0.165, 0.095, 0.125)), RED, "body")
    b.add("pec", ell((0.083, -0.092, 0.545), (0.088, 0.062, 0.054), rot=(-8, -8, 0)), RED, "body", mirror=True)
    b.add("trap", tube([(0.03, 0.02, 0.655), (0.1, 0.02, 0.61), (0.16, 0.012, 0.565)], [0.07, 0.062, 0.055]), RED, "body", mirror=True)
    b.add("neck", tube([(0, 0.01, 0.6), (0, -0.05, 0.635), (0, -0.09, 0.66)], [0.105, 0.09, 0.078]), RED, "head")
    # the legs: great thighs under the skirt, navy leggings, straps over broad red feet
    b.add("thigh", ell((0.12, -0.004, 0.225), (0.091, 0.1, 0.085), rot=(0, -14, 0)), RED, "leg{s}", mirror=True)
    b.add("knee", ell((0.155, -0.064, 0.17), (0.053, 0.042, 0.045)), NAVY, "leg{s}", mirror=True)
    b.add("shin", tube([(0.138, -0.012, 0.19), (0.16, 0.002, 0.12), (0.166, 0.006, 0.07)], [0.08, 0.071, 0.06]), NAVY, "leg{s}", mirror=True)
    b.add("foot", ell((0.172, -0.042, 0.04), (0.067, 0.088, 0.041), rot=(0, 0, 8)), RED, "leg{s}", mirror=True)
    for i, dx in enumerate((-0.041, 0.0, 0.041)):
        y = -0.12 + 7 * dx * dx
        b.add(f"toe{i}", ell((0.186 + dx, y + 0.12 * dx, 0.029), (0.0255, 0.031, 0.029)), RED, "leg{s}", mirror=True)
        b.add(f"nail{i}", ell((0.189 + dx * 1.05, y - 0.022 + 0.12 * dx, 0.026), (0.0165, 0.0185, 0.0215), rot=(24, 0, 0), sub=2), CLAW, "leg{s}", fuse=False, mirror=True, surface="shell")
    b.add("strap", lathe((0.167, 0.002, 0.066), (0.02, -0.12, 1), [(0.055, -0.014), (0.0745, -0.016), (0.078, 0.0), (0.0745, 0.018), (0.055, 0.014), (0.055, -0.014)], seg=28), NAVY_DARK, "leg{s}", fuse=False, mirror=True, surface="cloth")


def paint_body(b):
    k = b.k
    # the pale belly, its edge cut in points against the red flanks, and up between the slabs of the chest to the chin
    def front(P):
        w = np.interp(P[:, 2], [0.28, 0.36, 0.44, 0.5, 0.54, 0.58, 0.62], [0.115, 0.138, 0.142, 0.115, 0.03, 0.03, 0.05])
        w = w + 0.01 * tri(P[:, 2] / 0.047) * (P[:, 2] < 0.5)
        return inside(np.abs(P[:, 0]) - w, 0.003) * (P[:, 1] < -0.02)
    k.paint(front, CREAM, on=["belly", "chest", "neck"])
    k.paint(lambda P: inside(np.abs(P[:, 0]) - np.interp(P[:, 2], [0.49, 0.54, 0.62], [0.018, 0.012, 0.03]), 0.004) * inside(P[:, 1] + 0.05, 0.01) * inside(P[:, 2] - 0.62, 0.004), CREAM, on=["pec"])
    k.paint(lambda P: 0.5 * smoothstep(0.55, 0.62, P[:, 2]) * (P[:, 1] > -0.03), RED_LIGHT, on=["trap", "chest"])
    k.paint(lambda P: 0.45 * (1 - smoothstep(0.02, 0.05, P[:, 2])), RED_DARK, on=["foot", "toe"])


HAND = np.array([0.286, -0.082, 0.264])


def add_arms(b):
    """The arms, a mesh of their own: shoulders like boulders, scaled forearms and hands as large as the head."""
    b.add("shoulder", ell((0.208, 0.004, 0.545), (0.088, 0.092, 0.086), rot=(0, 18, 0)), RED, "arm{s}", mirror=True)
    b.add("upper", tube([(0.232, 0.004, 0.52), (0.26, 0.008, 0.455), (0.27, 0.0, 0.405)], [0.071, 0.067, 0.058]), RED, "arm{s}", mirror=True)
    b.add("fore", tube([(0.27, 0.0, 0.41), (0.279, -0.03, 0.352), (0.283, -0.052, 0.305)], [0.063, 0.068, 0.056]), NAVY, "arm{s}", mirror=True)
    b.add("palm", ell(HAND, (0.057, 0.07, 0.061), rot=(12, 0, 0)), RED, "arm{s}", mirror=True)
    for i, (y, L) in enumerate(((-0.054, 0.92), (-0.018, 1.0), (0.018, 0.96), (0.05, 0.84))):
        o = HAND + (0.02, y, -0.024)
        P = [o, o + (0.02, -0.006, -0.04 * L), o + (0.006, -0.008, -0.073 * L)]
        b.add(f"finger{i}", tube(P, [0.0265, 0.0265, 0.0215]), RED, "arm{s}", mirror=True)
        b.add(f"claw{i}", lick([P[2] + (0.002, 0, 0.004), P[2] + (-0.005, -0.004, -0.022), P[2] + (-0.024, -0.008, -0.04)], [0.0175, 0.0145, 0.0014], (0, 1, 0), 0.85), CLAW, "arm{s}", fuse=False, mirror=True, surface="shell")
    T = [HAND + (-0.03, -0.044, 0.012), HAND + (-0.052, -0.07, -0.022), HAND + (-0.052, -0.078, -0.058)]
    b.add("thumb", tube(T, [0.0285, 0.0265, 0.0215]), RED, "arm{s}", mirror=True)
    b.add("thumbclaw", lick([T[2] + (0, 0, 0.004), T[2] + (0.004, -0.004, -0.02), T[2] + (0.017, -0.004, -0.037)], [0.0175, 0.0145, 0.0014], (0, 1, 0), 0.85), CLAW, "arm{s}", fuse=False, mirror=True, surface="shell")
    b.k.paint(lambda P: inside(np.sqrt((((np.abs(P) * (1, 0, 0) + P * (0, 1, 1)) - (0.205, -0.06, 0.445)) ** 2 / np.array([0.052, 0.06, 0.05]) ** 2).sum(1)) - 1, 0.06), CREAM, on=["upper"])

    # the scales, in staggered rounds on the outer side of the forearm: a red crest that stands up over the elbow, navy
    # under it, red again down to the wrist's red cord, navy over the back of the hand and red at the knuckles
    def scale(name, a, z, rise, L, w, colour, r, c, lift=0.0):
        q = math.radians(a); o = np.array([math.cos(q), math.sin(q), 0]); p = np.array([c[0], c[1], z]) + o * r
        d = unit(*(np.array([0, 0, rise]) + o * (0.15 if rise > 0 else 0.07))); n = o - d * (o @ d); P = spline([p, p + d * L * 0.5 + o * (0.007 + lift), p + d * L + o * (0.004 + lift)], n=6)
        W = np.array([0.7, 0.98, 1.06, 0.98, 0.72, 0.2]) * w / 2
        (V, F), t, u, f = vane(P, W, W, n, 0.022)
        light = 0.8 + 0.32 * np.clip(normals(V, F) @ unit(0.3, -0.5, 0.8), 0, 1)[:, None] - 0.12 * (np.abs(u) > 0.5)[:, None]
        b.add(name, (V, F), None, "arm{s}", tint=np.clip(srgb(colour) * light, 0, 1), fuse=False, mirror=True, surface="shell")
    n = 0
    for z, rise, A, L, w, col, r, c in ((0.385, 1, (-118, -78, -38, 2, 42, 82), 0.088, 0.054, RED, 0.06, (0.272, -0.002)),
                                        (0.405, -1, (-118, -78, -38, 2, 42, 82), 0.058, 0.054, NAVY_LIGHT, 0.066, (0.275, -0.008)), (0.38, -1, (-98, -58, -18, 22, 62), 0.07, 0.054, RED, 0.069, (0.278, -0.022)),
                                        (0.292, -1, (-100, -60, -20, 20, 60), 0.05, 0.05, NAVY, 0.053, (0.285, -0.062)), (0.268, -1, (-82, -42, -2, 38), 0.052, 0.05, NAVY_LIGHT, 0.06, (0.287, -0.072)), (0.252, -1, (-66, -26, 14, 54), 0.045, 0.043, RED_LIGHT, 0.06, (0.288, -0.08))):
        for a in A:
            scale(f"scale{n}", a, z, rise, L, w, col, r, c); n += 1
    # the wrist's cord
    c, ax = np.array([0.282, -0.05, 0.31]), unit(0.03, -0.38, 1); x = unit(*np.cross((0, 1.0, 0), ax)); y = np.cross(ax, x)
    ring = [c + (x * math.cos(t) + y * math.sin(t)) * 0.07 for t in np.linspace(math.pi * 0.8, math.pi * 2.82, 17)]
    for i, s in enumerate(cord(ring, 0.0165, strands=2, turns=7, seg=8, per=5)):
        b.add(f"wristcord{i}", s, (RED_LIGHT, RED_DARK)[i], "arm{s}", fuse=False, mirror=True, surface="cloth")


def skirt_at(u, z, lift=0.0):
    """The skirt's surface: u along it from straight ahead to its right (0.6 is right behind), z up it."""
    a = np.asarray(u, float) / 0.6 * math.pi; z = np.asarray(z, float); g = np.clip(0.405 - z, 0, 1)
    rx, ry = 0.172 + 0.33 * g + np.asarray(lift, float), 0.15 + 0.3 * g + np.asarray(lift, float)
    return np.stack([np.sin(a) * rx, 0.004 - np.cos(a) * ry, z + 0 * a], -1)


def apron_at(x, z, lift=0.0):
    x, z = np.asarray(x, float), np.asarray(z, float)
    y = np.interp(z, [0.1, 0.2, 0.28, 0.335, 0.4, 0.46], [-0.168, -0.182, -0.194, -0.196, -0.188, -0.168]) + 1.5 * x * x
    return np.stack([x, y - np.asarray(lift, float), z], -1)


def add_cloth(b):
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        at = lambda u, z, lift=0.0, m=m: skirt_at(u, z, lift) * m
        for i, (O, I) in enumerate((([(0.115, 0.418), (0.3, 0.444), (0.3, 0.245), (0.225, 0.268), (0.105, 0.258)], [(0.127, 0.404), (0.292, 0.428), (0.292, 0.262), (0.224, 0.284), (0.119, 0.274)]),
                                    ([(0.31, 0.446), (0.602, 0.446), (0.602, 0.222), (0.45, 0.262), (0.31, 0.245)], [(0.318, 0.43), (0.602, 0.43), (0.602, 0.239), (0.45, 0.278), (0.318, 0.263)]))):
            b.add(f"skirtgold{i}{side}", cutout(at, O, 0.004, sunk=0.016, fine=0.03), GOLD, "body", fuse=False, surface="metal")
            b.add(f"skirt{i}{side}", cutout(at, I, 0.0075, sunk=0.022, fine=0.03), NAVY, "body", fuse=False, surface="cloth")
    # the apron: a shield of navy edged in gold, red and gold scrolls on it, its head standing over the rope
    half = lambda pts: pts + [(-x, z) for x, z in pts[::-1] if x > 0]
    b.add("apron", cutout(apron_at, half([(0.045, 0.452), (0.098, 0.412), (0.105, 0.35), (0.096, 0.215), (0.05, 0.145), (0.0, 0.108)]), 0.002, sunk=0.014, fine=0.025), GOLD, "body", fuse=False, surface="metal")
    b.add("aproncloth", cutout(apron_at, half([(0.084, 0.342), (0.0835, 0.222), (0.042, 0.157), (0.0, 0.126)]), 0.006, sunk=0.018, fine=0.025), NAVY, "body", fuse=False, surface="cloth")
    b.add("apronhead", cutout(apron_at, half([(0.039, 0.439), (0.085, 0.404), (0.09, 0.362)]), 0.006, sunk=0.018, fine=0.025), RED, "body", fuse=False, surface="cloth")
    b.add("crestgold", cutout(apron_at, [(-0.066, 0.374), (-0.056, 0.402), (-0.036, 0.4), (-0.028, 0.42), (-0.01, 0.41), (0, 0.426), (0.01, 0.41), (0.028, 0.42), (0.036, 0.4), (0.056, 0.402), (0.066, 0.374), (0.045, 0.386), (0.02, 0.38), (0, 0.392), (-0.02, 0.38), (-0.045, 0.386)], 0.0095, sunk=0.01, fine=0.02), GOLD, "body", fuse=False, surface="metal")
    for s, side in ((1, "R"), (-1, "L")):
        q = lambda pts: [(x * s, z) for x, z in pts]
        b.add(f"flamered{side}", cutout(apron_at, q([(0.0825, 0.312), (0.054, 0.272), (0.056, 0.25), (0.034, 0.234), (0.038, 0.212), (0.017, 0.2), (0.018, 0.18), (0.003, 0.17), (0.003, 0.132), (0.042, 0.158), (0.0825, 0.222)]), 0.009, sunk=0.01, fine=0.02), RED, "body", fuse=False, surface="cloth")
        b.add(f"flamegold{side}", cutout(apron_at, q([(0.0825, 0.285), (0.066, 0.262), (0.068, 0.24), (0.05, 0.226), (0.056, 0.206), (0.037, 0.196), (0.037, 0.178), (0.018, 0.168), (0.006, 0.142), (0.03, 0.151), (0.058, 0.182), (0.077, 0.215)]), 0.012, sunk=0.01, fine=0.02), GOLD, "body", fuse=False, surface="metal")
    # the boar's own tail, out between the back panels
    b.add("tail", lick([(0, 0.175, 0.335), (0.004, 0.226, 0.322), (0.012, 0.25, 0.29), (0.022, 0.238, 0.262), (0.034, 0.24, 0.246)], [0.026, 0.024, 0.0215, 0.0155, 0.0015], (1, 0, 0), 0.9), RED, "body", fuse=False)
    # the straps over the shoulders
    b.add("brace", blade([(0.128, -0.085, 0.588), (0.127, -0.05, 0.636), (0.118, 0.012, 0.672), (0.112, 0.08, 0.64), (0.108, 0.15, 0.56)], [0.034, 0.037, 0.038, 0.037, 0.034], (0.45, 0.0, 1), 0.42), NAVY, "body", fuse=False, mirror=True, surface="cloth")


def rope_at(a):
    """The rope's middle line round the waist, a from straight ahead: it sags in front."""
    c = math.cos(a)
    return np.array([0.214 * math.sin(a), 0.004 - 0.192 * c - 0.012 * max(c, 0) ** 4, 0.372 - 0.034 * (0.5 + 0.5 * c) ** 2])


def add_rope(b):
    """The champion's rope: two great strands wound round one another, a knot behind, and four folded papers in front."""
    ring = [rope_at(a) for a in np.linspace(math.pi * 1.0, -math.pi * 0.98, 33)]
    for i, s in enumerate(cord(ring, 0.0335, strands=3, turns=8.0, seg=10, per=4)):
        b.add(f"rope{i}", s, (ROPE, ROPE2, "#E4E0D3")[i], "body", fuse=False, surface="cloth")
    K = np.array([0.012, 0.226, 0.378])
    for i, (dx, r) in enumerate(((0.04, 1.0), (-0.04, -1.0))):
        L = [K + (dx * f, y - 0.006, z) for f, y, z in ((0.0, 0.0, 0.0), (0.7, 0.012, 0.032), (1.3, 0.004, 0.022), (1.35, 0.0, -0.018), (0.75, 0.01, -0.03), (0.0, 0.004, -0.004))]
        for j, s in enumerate(cord(L, 0.0195, strands=2, turns=2.0 * r, seg=8, per=4)):
            b.add(f"knot{i}{j}", s, (ROPE, ROPE2)[j], "body", fuse=False, surface="cloth")
    b.add("knotheart", outward(ell(K + (0, 0.016, 0), (0.028, 0.026, 0.03), sub=3)), ROPE, "body", fuse=False, surface="cloth")
    # the papers: four folds each, turned by turns to one side and the other
    for i, (a, L) in enumerate(((-0.56, 1.0), (0.0, 1.1), (0.56, 1.0))):
        o = rope_at(a); n = unit(math.sin(a), -math.cos(a), 0.05); ex = unit(math.cos(a), math.sin(a), 0); w, h = 0.041, 0.04 * L
        for j in range(4):
            c = o + n * (0.024 + 0.006 * (j % 2)) + ex * (0.0125 if j % 2 else -0.0065) - np.array([0, 0, 0.03 + h * 0.8 * j])
            b.add(f"paper{i}{j}", slab([(-w / 2, h / 2 - 0.009), (w / 2, h / 2 + 0.009), (w / 2, -h / 2 + 0.009), (-w / 2, -h / 2 - 0.009)], c, ex, (0, 0, 1), 0.0075), PAPER if j % 2 == 0 else "#DDDBD4", "body", fuse=False, surface="cloth")


def add_head(b):
    b.add("skull", ell(H, HR), RED, "head")
    b.add("snout", tube([H + (0, -0.04, -0.012), H + (0, -0.095, -0.026), H + (0, -0.12, -0.03)], [0.056, 0.043, 0.039]), RED, "head")
    b.add("jaw", tube([H + (0, -0.02, -0.058), H + (0, -0.066, -0.068), H + (0, -0.1, -0.068)], [0.062, 0.047, 0.035]), CREAM, "head")
    b.add("cheek", ell(H + (0.052, -0.03, -0.038), (0.037, 0.048, 0.042)), RED, "head", mirror=True)
    b.add("brow", tube([H + (0.078, -0.03, 0.044), H + (0.052, -0.07, 0.039), H + (0.017, -0.09, 0.016)], [0.0165, 0.0205, 0.0165]), RED, "head", mirror=True)
    b.k.paint(lambda P: inside(P[:, 2] - (H[2] - 0.052 + 0.35 * np.clip(-0.2 - P[:, 1], 0, 0.02)), 0.003) * (P[:, 1] < -0.11), CREAM, on=["snout", "cheek", "skull", "jaw"])
    b.k.paint(lambda P: 0.6 * inside(np.hypot((np.abs(P[:, 0]) - 0.047) / 0.04, (P[:, 2] - H[2] - 0.006) / 0.024) - 1, 0.3) * (P[:, 1] < -0.15), RED_DARK, on=["skull", "snout", "brow", "cheek"])
    # the nose's flat round end with its two nostrils
    o, d = H + (0, -0.146, -0.027), unit(0, -1, 0.12)
    b.add("nose", lathe(o, d, [(0, 0), (0.038, 0), (0.045, 0.006), (0.0435, 0.016), (0.033, 0.021), (0, 0.021)], seg=28), NOSE, "head", fuse=False)
    for s in (1, -1):
        b.add(f"nostril{s}", ell(o + d * 0.0205 + (0.0155 * s, 0, 0.001), (0.0085, 0.0045, 0.0145), rot=(0, 12 * s, 0), sub=2), INK, "head", fuse=False)
    b.add("tusk", lick([H + (0.05, -0.11, -0.072), H + (0.068, -0.13, -0.06), H + (0.074, -0.135, -0.04), H + (0.068, -0.132, -0.016)], [0.018, 0.0175, 0.0125, 0.0013], (0.3, 1, 0), 0.9), IVORY, "head", fuse=False, mirror=True, surface="shell")
    b.add("tooth", lick([H + (0.068, -0.076, -0.066), H + (0.08, -0.086, -0.052), H + (0.081, -0.086, -0.032)], [0.0125, 0.0105, 0.0012], (0.3, 1, 0), 0.9), IVORY, "head", fuse=False, mirror=True, surface="shell")
    # the ears: short, upright, a dark hollow in front
    E = [H + (0.066, -0.004, 0.044), H + (0.092, -0.01, 0.072), H + (0.108, -0.014, 0.1), H + (0.114, -0.012, 0.13)]
    b.add("ear", outward(blade(E, [0.024, 0.029, 0.021, 0.002], (0.35, -1, 0), 0.45)), RED, "head", fuse=False, mirror=True)
    b.add("earin", outward(blade([p + np.array([0.003, -0.0095, 0]) for p in E[:3]] + [E[3] + np.array([-0.002, -0.004, -0.014])], [0.013, 0.019, 0.013, 0.0015], (0.35, -1, 0), 0.4)), RED_DARK, "head", fuse=False, mirror=True)


def add_hair(b):
    k = b.k; rs = np.random.RandomState(2297)
    C, R = H + (0, 0.032, 0.022), np.array([0.094, 0.09, 0.077])
    b.add("scalp", ell(C, R), HAIR, "head")
    b.add("nape", ell((0, 0.018, 0.65), (0.085, 0.07, 0.085)), HAIR, "head")
    KNOT = np.array([0.0, -0.022, 0.762]); n = 0
    tones = (HAIR, HAIR_LIGHT, HAIR, HAIR_DARK)
    # combed back over the skull from the brow to the tie, each lock lying along it
    for r, (el, A, span) in enumerate(((26, (-62, -40, -20, 0, 20, 40, 62), 0.62), (36, (-118, -90, -66, 66, 90, 118), 0.8), (52, (-100, -60, -30, 0, 30, 60, 100, 140, 180, 220), 0.86))):
        for a in A:
            q, e = math.radians(a), math.radians(el); d0 = np.array([math.sin(q) * math.cos(e), -math.cos(q) * math.cos(e), math.sin(e)]); d1 = unit(0, 0.1, 1); P = []
            for t, lift in ((-0.16 - 0.07 * (n % 2), 0.0), (0.2, 0.005), (0.55, 0.007), (0.85, 0.008), (1.0, 0.012)):
                P.append(on_ell(C, R, d0 * (1 - t * span) + d1 * t * span, lift + 0.003 * (n % 2))[0])
            b.add(f"hair{n}", lick(P, [0.0025, 0.0195, 0.0205, 0.0145, 0.002], on_ell(C, R, d0 + d1)[1], 0.55), tones[n % 4], "head", fuse=False, surface="hair"); n += 1
    # down the neck to a point between the shoulders
    for r, (z, y, A, L, w) in enumerate(((0.7, 0.03, (62, 90, 118, 146, 180, 214, 242, 270, 298), 0.105, 0.023), (0.655, 0.03, (85, 112, 140, 168, 192, 220, 248, 275), 0.115, 0.024), (0.6, 0.034, (125, 152, 180, 208, 235), 0.12, 0.024), (0.55, 0.05, (156, 180, 204), 0.115, 0.022))):
        for a in A:
            q = math.radians(a + rs.uniform(-5, 5)); o = np.array([math.sin(q), -math.cos(q), 0.0]); p = np.array([o[0] * (0.085 - 0.012 * r), y + o[1] * (0.05 + 0.024 * r), z])
            strand(k, f"mane{n}", p, o + (0, 0, 0.15), (-o[0] * 0.45 * (r > 0), 0.35, -1), L * rs.uniform(0.88, 1.14), w, tones[(n * 3) % 4], "head" if r < 2 else "body", flick=0.13); n += 1
    # the whiskers along the jaw
    for i, (p, d, L) in enumerate((((0.079, -0.112, 0.694), (0.45, 0.2, -1), 0.075), ((0.084, -0.1, 0.665), (0.6, 0.05, -1), 0.085), ((0.082, -0.122, 0.64), (0.45, -0.2, -1), 0.075), ((0.084, -0.075, 0.64), (0.75, 0.35, -0.8), 0.085), ((0.074, -0.1, 0.618), (0.45, 0.0, -1), 0.065))):
        strand(k, f"beard{i}", p, (1, -0.3, 0.1), d, L, 0.023, tones[i % 4], "head", flick=0.16, mirror=True)
    # the topknot: a tie, a stalk of hair, and its tuft folded over back and to one side, ragged at the end
    b.add("tie", lathe(KNOT - (0, 0.002, 0.012), (0, 0.22, 1), [(0, 0), (0.027, 0), (0.0305, 0.007), (0.0305, 0.018), (0.027, 0.025), (0, 0.025)], seg=20), TIE, "head", fuse=False, surface="cloth")
    T, TR = KNOT + (0.006, 0.018, 0.047), np.array([0.051, 0.054, 0.04])
    b.add("tuft", outward(ell(T, TR, sub=3)), HAIR, "head", fuse=False, surface="hair")
    # locks that rise from the tie in front, go over the ball and come down behind it to points
    for i, x in enumerate((-0.95, -0.6, -0.28, 0.0, 0.28, 0.6, 0.95)):
        P = [on_ell(T, TR, (x * f, -math.cos(t), math.sin(t)), l)[0] for t, f, l in ((-0.7, 0.45, 0.0), (0.35, 0.9, 0.003), (1.35, 1.0, 0.004), (2.35, 0.9, 0.003))]
        P.append(P[-1] + (0.012 * x + 0.006, 0.02 + 0.012 * (i % 2), -0.02 - 0.008 * (i % 3)))
        b.add(f"knot{i}", lick(P, [0.009, 0.0165, 0.0175, 0.014, 0.0015], (x, 0, 1), 0.5), tones[(i * 3 + 1) % 4], "head", fuse=False, surface="hair")


def yokozan(src, out):
    k = Kit(src, coat="skin")
    b = Bird(k)
    add_body(b)
    paint_body(b)
    add_head(b)
    add_hair(b)
    add_cloth(b)
    add_rope(b)
    # the mouth, set hard, down at its corners
    k.decal(H + (0.044, -0.098, -0.056), unit(0.8, -0.6, -0.05), (0.03, 0.0048), INK, up=(0.12, 0.0, 1), eps=0.0028, rings=5, segs=32, mirror=True)
    b.build(voxel=0.0072, smooth=4, band=0.006, wband=0.035)
    add_arms(b)
    b.build(voxel=0.0076, smooth=3, band=0.006, name="arms")

    CE, CL, CK = srgb(EYE), srgb("#FFF0A0"), srgb(INK)
    def look(u, v):
        c = np.tile(CE, (len(u), 1))
        c[v < -0.42] = CL
        c[np.hypot((u + 0.18) / 0.2, (v + 0.08) / 0.44) < 1] = CK
        return c
    EYES = [(-1.0, -0.62), (-0.4, -0.08), (0.25, 0.4), (1.0, 0.86), (0.94, 0.1), (0.55, -0.58), (-0.1, -0.9), (-0.65, -0.9)]
    n0 = unit(0.55, -0.83, 0.05); E = []
    for s in (1, -1):
        n = n0 * (s, 1, 1); E.append((steady(k, H + (0.049 * s, -0.073, 0.006), n, reach=0.0024), n))
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.03, 0.0225), EYES, look, "#8A323D", INK if state in ("Open", "Fierce") else "#14080C", rimwide=1.22, shut=1.0, line=0.22, rings=24, segs=80, lift=-0.0012))
    k.export(out)


if __name__ == "__main__":
    yokozan(*args())
