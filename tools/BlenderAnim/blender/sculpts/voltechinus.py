# Voltechinus (No. 2871 of our own, grown from Pincurchin) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/voltechinus.py -- <the export's Voltechinus.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2871-Voltechinus.jpg): Pincurchin swollen to a round purple boulder of
# an urchin that bristles with long black spines banded in yellow, the longest of them crackling at their points; low on
# its front a round mouth full of teeth inside a wheel of short banded spines, two lit yellow eyes over it; and a wreath
# of sea foam about its foot.
# Skeleton: root (the foam), body (0, 0, 0.1).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, slab, torus, srgb, inside, smoothstep, unit, axes, spread, eye_look, outward, sibling, args

g = sibling("glacirune"); Bird, steady = g.Bird, g.steady
cutout = sibling("totemsight").cutout
cast_on = sibling("pharaurum").cast_on
el = sibling("elderdrake")
el.CLOUD, el.CLOUD_LT, el.CLOUD_DK, el.FOLD = "#BFD9E6", "#D9E8EF", "#8FB4CB", "#86AAC2"

PURPLE, PURPLE_LT, PURPLE_DK, LIP = "#59427F", "#765B96", "#3B2A57", "#3A2A52"
BLACK, YELLOW, GLOW = "#292922", "#F6CE1C", "#FFE24A"
MAW, TOOTH = "#2C141F", "#F0E2BC"
C, R = np.array([0, 0, 0.1395]), np.array([0.139, 0.137, 0.139])
PX = 0.139 / 248                                                                   # a pixel of the drawing
RIGHT, AWAY, UP = np.array([math.cos(0.55), math.sin(0.55), 0]), np.array([-math.sin(0.55), math.cos(0.55), 0]), np.array([0, 0, 1.0])


def spine(b, name, p, d, L, r, bands, sparks=False, m=7, sink=0.012):
    """A straight spine from the skin at p along d, black with crisp yellow bands [(from, to)...] in shares of its length."""
    d = unit(*d); x, y = axes(d); a = 2 * math.pi * np.arange(m) / m; end = 0.86 if sparks else 1.0
    T = [(-sink / L, 0)]
    for f, t in bands:
        T += [(f, 0), (f, 1), (t, 1), (t, 0)]
    T += [(end, 0)] if sparks else [(0.97, 0)]
    V, Q = [], []
    for t, c in T:
        w = r * (1 - 0.94 * max(t, 0) ** 1.08); e = np.cos(a)[:, None] * x + np.sin(a)[:, None] * y
        V.append(p + d * L * t + e * w); Q.append(srgb((BLACK, YELLOW)[c]) * (0.78 + 0.5 * np.clip(e @ unit(0.3, -0.6, 0.75), 0, 1))[:, None])
    n = len(T); V = np.vstack(V + [[p + d * L * (end + 0.0)] if sparks else [p + d * L], [p - d * sink]]); Q = np.vstack(Q + [[srgb(BLACK)] * 2])
    F = [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for i in range(n - 1) for j in range(m)]
    F += [[n * m - m + j, n * m - m + (j + 1) % m, n * m] for j in range(m)] + [[(j + 1) % m, j, n * m + 1] for j in range(m)]
    b.add(name, outward((V, F)), None, "body", tint=np.clip(Q, 0, 1), fuse=False, surface="shell")
    if sparks:
        crackle(b, name, p, d, L, r, end)


def bolt(o, d, s, size, w):
    """A forked zigzag of light in the plane of d and s, its root and point drawn out thin."""
    L = np.array([(0, 0), (0.3, 0.2), (0.4, -0.05), (0.72, 0.2), (0.8, -0.03), (1.12, 0.12)]); W = [0.15, 0.95, 1.0, 1.0, 0.8, 0.05]
    T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1) * (np.array(W) * w / size)[:, None]
    O = np.vstack([L + N, (L - N)[::-1]]) * size
    return slab(O, o, d, s, 0.0065)


def crackle(b, name, p, d, L, r, end):
    """What makes the longest spines: a lit point and two bolts that leap past it."""
    V, F = ell((0, 0, 0), (1, 1, 1), sub=2); x, y = axes(d); w = r * (1 - 0.94 * end ** 1.08) * 1.35; ln = L * (1.03 - end) / 2
    V = V * np.array([w, w, 1])[None] * np.stack([np.sqrt(np.clip(0.55 - 0.55 * V[:, 2], 0, 1)) + 0.18] * 2 + [np.full(len(V), ln)], 1)
    b.k.add(name + "tip", outward((p + d * (L * end + ln) + V[:, :1] * x + V[:, 1:2] * y + V[:, 2:] * d, F)), GLOW, "body", fuse=False, glow=GLOW)
    face = unit(0.52, -0.85, 0.12); s = np.cross(face, d); s = unit(*s)
    for q, t, z, tilt in ((1, 0.7, 0.05, 0.02), (-1, 0.8, 0.04, 0.06)):
        a = unit(*(d + s * q * tilt)); c = s * q - a * (s * q @ a)
        if q == 1: b.k.add(f"{name}bolt{q}", bolt(p + d * L * t + s * q * (r * 0.4 + 0.0065), a, c, z, 0.003), GLOW, "body", fuse=False, glow=GLOW)


# the outline's spines, as the drawing has them: degrees round the picture from its right, a lean toward (-) or from (+) the camera, length, thickness
LONG = [(82, -0.12, 236, 26), (104, 0.1, 224, 25), (127, -0.08, 226, 24), (149, 0.06, 216, 23), (59, 0.1, 232, 25), (37, -0.1, 232, 23), (13, 0.02, 222, 22), (184, 0.0, 168, 20), (-5, 0.16, 176, 19), (163, -0.2, 176, 21)]
MID = [(115, -0.34, 158, 19), (93, 0.3, 165, 19), (71, -0.3, 178, 20), (71, 0.42, 160, 19), (48, 0.32, 170, 19), (48, -0.32, 180, 20), (25, 0.2, 200, 21), (25, -0.3, 176, 20), (3, -0.24, 132, 17), (138, 0.32, 160, 19), (138, -0.36, 150, 19), (160, 0.3, 150, 18), (172, 0.14, 128, 16), (174, -0.24, 104, 15), (196, 0.1, 92, 14), (194, -0.22, 84, 13), (-16, -0.06, 116, 15), (-18, 0.26, 104, 15)]
# those that stand on the face turned to the camera, by the place of their roots in the drawing
FRONT = [(410, 478, 150, 19), (472, 452, 118, 16), (492, 505, 128, 18), (562, 440, 150, 20), (534, 546, 112, 17), (622, 520, 168, 21), (578, 580, 104, 15), (588, 636, 72, 13), (660, 640, 140, 16), (606, 678, 100, 15), (360, 470, 128, 17), (700, 560, 150, 18), (650, 470, 160, 19)]
BACK = [(420, 470, 150, 20), (500, 430, 170, 20), (590, 460, 160, 20), (360, 540, 130, 18), (470, 530, 120, 17), (560, 545, 118, 17), (655, 540, 150, 19), (420, 620, 90, 15), (640, 640, 96, 15)]


def add_spines(b, tree):
    def root(d):
        h = tree.ray_cast(Vector(C + d * 0.5), Vector(-d)); return np.array(h[0]), np.array(h[1])
    n = 0
    for group, lit in ((LONG, True), (MID, False)):
        for i, (f, lean, L, r) in enumerate(group):
            a = math.radians(f); d = unit(*(RIGHT * math.cos(a) + UP * math.sin(a) + AWAY * lean)); p, _ = root(d)
            j = 0.03 * math.sin(n * 2.1)
            spine(b, f"spine{n}", p, d, L * PX * ((0.77 if abs(math.sin(a)) < 0.45 else 0.93 if abs(math.sin(a)) < 0.65 else 1.03) if lit else 0.96), r * PX, [(0.2 + j, 0.33 + j), (0.6 + j, 0.68 + j)] if L > 140 else [(0.3 + j, 0.46 + j)], sparks=lit and math.sin(a) > 0.3); n += 1
    for group, s in ((FRONT, -1), (BACK, 1)):
        for u, v, L, r in group:
            x, z = (u - 505) / 250 * (1 if s < 0 else -1), (610 - v) / 250; d = unit(*(RIGHT * x + UP * z + AWAY * s * math.sqrt(max(1 - x * x - z * z, 0.02)))); p, _ = root(d)
            j = 0.03 * math.sin(n * 2.1)
            spine(b, f"spine{n}", p, unit(*(d + (RIGHT * (x + 0.12) + UP * (z + 0.4)) * 0.75)), L * PX * 1.08, r * PX, [(0.24 + j, 0.4 + j)], m=7); n += 1


FN = unit(0.035, -0.97, -0.21); FO = C + FN * 0.1375; GROW = 1.12
FX = unit(*np.cross(UP, FN)); FY = np.cross(FN, FX)
EX, EZ, ER = 0.0455, 0.0585, 0.014                                                  # the eyes from the mouth's middle


def add_mouth(b, tree):
    k = b.k
    for i in range(26):                                                            # the wheel of spines, parted for the eyes
        a = 2 * math.pi * (i + 0.5) / 26; e = FX * math.cos(a) + FY * math.sin(a); off = min(abs(math.degrees(a) - q) for q in (49.5, 130.5))
        o = FO + e * 0.0375 * GROW; h = tree.find_nearest(Vector(o + FN * 0.01)); p, nr = np.array(h[0]), np.array(h[1])
        L = (0.044 if i % 2 else 0.036) * GROW * (0.52 if off < 8 else 0.8 if off < 20 else 1)
        t = e - nr * (e @ nr); spine(b, f"wheel{i}", p - nr * 0.001, unit(*t) + nr * (0.34 if i % 2 else 0.6), L, 0.0077, [(0.36, 0.58)], m=6, sink=0.006)
    for i in range(16):                                                            # teeth, the lower ones broader
        a = 2 * math.pi * (i + 0.5) / 16; e = FX * math.cos(a) + FY * math.sin(a); L = (0.0135, 0.0095)[i % 2] * (1.1 if e[2] < 0 else 1.0)
        p = FO + e * 0.0272 * GROW - FN * 0.0035; d = unit(*(-e + FN * 0.12)); x, y = axes(d)
        V = np.array([p - d * 0.004 + (x * math.cos(q) + y * math.sin(q)) * 0.0046 for q in np.arange(6) * math.pi / 3] + [p + d * L]); F = [[j, (j + 1) % 6, 6] for j in range(6)] + [[5, 4, 3, 2, 1, 0]]
        k.add(f"tooth{i}", outward((V, F)), TOOTH, "body", fuse=False, surface="shell")


def add_foam(b):
    c = el.Cloud(b, "foam", "root"); rs = np.random.RandomState(2871)
    b.add("foamring", torus((0, 0, 0.026), (0, 0, 1), 0.143, 0.019), el.CLOUD, "root")
    for i in range(22):
        a = 2 * math.pi * i / 22 + rs.uniform(-0.09, 0.09); d = np.array([math.sin(a), -math.cos(a), 0]); r = rs.choice([0.018, 0.026, 0.036]) * rs.uniform(0.92, 1.1)
        c.puff(C * (1, 1, 0) + d * (0.166 + rs.uniform(-0.007, 0.007) - r * 0.4) + (0, 0, r * 1.1), r)
    for i in range(20):
        a = 2 * math.pi * (i + 0.5) / 20 + rs.uniform(-0.12, 0.12); d = np.array([math.sin(a), -math.cos(a), 0]); ahead = float(smoothstep(0.45, 0.95, d @ (FN * (1, 1, 0)))); r = rs.uniform(0.017, 0.029) * (1 - 0.3 * ahead)
        c.puff(d * 0.141 + (0, 0, (0.05 + rs.uniform(-0.004, 0.012)) * (1 - 0.42 * ahead)), r)
    for i, (f, z, r) in enumerate(((70, 0.075, 0.017), (100, 0.082, 0.021), (145, 0.078, 0.019), (190, 0.083, 0.023), (235, 0.076, 0.018), (275, 0.08, 0.02), (305, 0.068, 0.015))):
        a = math.radians(f); c.puff((0.136 * math.sin(a), -0.136 * math.cos(a), z), r)
    c.shade(light=0.1, dark=-0.1, fold=0.55, gap=0.0026)
    b.build(name="foam", voxel=0.0062, smooth=3, band=0.004)
    for i in range(17):                                                            # single bubbles that cling above it and roll before it
        f = rs.uniform(35, 325); a = math.radians(f); z = rs.uniform(0.078, 0.112); r = rs.uniform(0.0035, 0.0075); q = 0.139 * math.sqrt(max(1 - ((z - C[2]) / 0.139) ** 2, 0)) + r * 0.45
        V, F = ell((q * math.sin(a), -q * math.cos(a), z), (r, r, r), sub=2); w = smoothstep(-0.3, 0.9, (V[:, 2] - z) / r)[:, None]
        b.add(f"bubble{i}", (V, F), None, "body", tint=srgb("#A9CBDD") * (1 - w) + srgb("#E3EFF5") * w, fuse=False)
    b.build(name="bubbles")


def voltechinus(src, dest):
    k = Kit(src, coat="shell"); b = Bird(k)
    k.add("body", ell(C, R, sub=5), PURPLE, "body")
    tree = b.skin(0.0042, 3)
    k.add("lip", torus(FO + FN * 0.0005, FN, 0.0325 * GROW, 0.0068 * GROW), LIP, "body")
    for i, d in enumerate(spread(70, 0.4)):                                        # the pocks of its hide
        if d[2] > -0.35 and d @ FN < 0.8:
            r = 0.0045 + 0.0045 * (0.5 + 0.5 * math.sin(i * 2.7)); k.add(f"pock{i}", ell(C + d * R * 0.985, (r * 1.3, r * 1.3, r), sub=2), PURPLE_LT if i % 3 else PURPLE, "body")
    k.paint(lambda P: 0.75 * smoothstep(0.35, 1.0, ((P - C) / R) @ unit(-0.25, -0.35, 0.9)), PURPLE_LT, on=["body"])
    k.paint(lambda P: 0.9 * smoothstep(0.05, -0.6, ((P - C) / R) @ unit(-0.3, -0.35, 0.88)), PURPLE_DK, on=["body", "pock"])
    k.add("maw", ell(FO - FN * 0.002, np.array([0.0285, 0.0285, 0.0285]) * GROW), MAW, "body", carve=True)
    add_spines(b, tree); add_mouth(b, tree)
    b.build(voxel=0.0042, smooth=3, band=0.004)
    add_foam(b)
    E = []
    for s in (1, -1):
        q = FO + FX * EX * s + FY * EZ; n = unit(*(FN + FX * 0.28 * s + FY * 0.3)); h = tree.ray_cast(Vector(q + n * 0.2), Vector(-n)); E.append((steady(k, np.array(h[0]), n, reach=0.0014), n))
    full = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
    def lay(state):
        f = eye_look(state, None, srgb(PURPLE), srgb(YELLOW), line=0.2)
        for s, (p, n) in zip((1, -1), E):
            if state in ("Open", "Fierce"):
                k.decal(p, n, (ER * 1.3, ER * 1.3), "#1C1226", eps=0.0016, rings=6, segs=48)
                at = cast_on(tree, n, o=p); cut = lambda u, v: (s * u * ER, min(v, 0.1 + 0.62 * u) * ER) if state == "Fierce" else (s * u * ER, v * ER)
                k.add(f"eye{s}", outward(cutout(at, [cut(*q) for q in full], 0.0044, 0.005, 0.006)), "#FFE85E", "body", fuse=False, glow="#FFE85E")
                w = [(s * 0.0 * ER - 0.3 * ER + u * ER * 0.27, 0.34 * ER + v * ER * 0.27) for u, v in full[::3]]
                if state == "Open":
                    k.add(f"glint{s}", outward(cutout(at, w, 0.0058, 0.003, 0.006)), "#FFFDE0", "body", fuse=False, glow="#FFFDE0")
            else:
                k.decal(p, n, (ER * 1.25, ER * 1.25), f if s > 0 else (lambda u, v: f(-u, v)), eps=0.0028, rings=26, segs=80)
    k.eye_states(lay)
    k.export(dest)


if __name__ == "__main__":
    voltechinus(*args())
