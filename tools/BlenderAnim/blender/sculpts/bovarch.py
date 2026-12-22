# Bovarch (No. 2128 of our own, grown from Tauros) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/bovarch.py -- <the export's Bovarch.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2128-Bovarch.jpg): Tauros grown into the bull that leads the herd:
# heavier, a third of it shoulder, its coat gone from tan to the dun of dust with paler patches on flank and haunch. The
# mane is a black mountain now, highest over the withers, and falls from the jaw to between the knees; the three studs of
# the brow have become a crest of split grey rock down to the bridge of the nose, and out from under it go two horns as
# wide as it is tall, ringed, that turn up and in to their points. The three whip tails keep their tufts, black flames.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, torus, hull, srgb, inside, unit, on_ell, spline, polygon, outward, sibling, args

lick = sibling("kirinine").lick
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

HIDE, PALE, SHADE = "#84705F", "#A28D67", "#66564A"
MANE, MANE2, MANE3 = "#35312C", "#443F39", "#292622"
HORN, HORN2, RING = "#A89A84", "#8B7D6A", "#62574A"
ROCK, ROCK2, ROCK3 = "#918B82", "#7C766D", "#A5A096"
HOOF, NOSE, EARIN, INK, WHITE = "#4A433C", "#5B4B42", "#5F4C42", "#1D1814", "#EFEAE0"

H, HR = np.array([0, -0.4, 0.635]), np.array([0.115, 0.13, 0.12])                     # the head
LEG_X, FORE_Y, HIND_Y = 0.142, -0.19, 0.225


def add_body(k):
    k.add("barrel", ell((0, 0.04, 0.45), (0.18, 0.28, 0.195)), HIDE, "body")
    k.add("belly", ell((0, 0.0, 0.33), (0.15, 0.22, 0.1)), HIDE, "body")
    k.add("chest", ell((0, -0.16, 0.48), (0.195, 0.165, 0.24)), HIDE, "body")
    k.add("rump", ell((0, 0.2, 0.485), (0.172, 0.135, 0.165)), HIDE, "body")
    # the forelegs: a great shoulder, a forearm bulging over the knee, a short cannon
    k.add("shoulder", ell((LEG_X - 0.01, FORE_Y + 0.015, 0.42), (0.095, 0.125, 0.18)), HIDE, "leg{s}", mirror=True)
    k.add("fore", tube([(LEG_X, FORE_Y, 0.38), (LEG_X + 0.012, FORE_Y - 0.004, 0.27), (LEG_X + 0.013, FORE_Y - 0.014, 0.185), (LEG_X + 0.014, FORE_Y - 0.004, 0.115), (LEG_X + 0.016, FORE_Y - 0.018, 0.058)],
                       [0.098, 0.08, 0.063, 0.052, 0.057]), HIDE, "leg{s}", mirror=True)
    # the hind ones: a haunch, the hock set back
    k.add("thigh", ell((LEG_X - 0.012, HIND_Y + 0.0, 0.41), (0.098, 0.14, 0.18)), HIDE, "hind{s}", mirror=True)
    k.add("hind", tube([(LEG_X, HIND_Y - 0.01, 0.34), (LEG_X + 0.008, HIND_Y + 0.03, 0.245), (LEG_X + 0.01, HIND_Y + 0.062, 0.175), (LEG_X + 0.012, HIND_Y + 0.042, 0.11), (LEG_X + 0.014, HIND_Y + 0.018, 0.058)],
                       [0.1, 0.071, 0.053, 0.047, 0.053]), HIDE, "hind{s}", mirror=True)
    for nm, bone, y in (("hoof", "leg{s}", FORE_Y - 0.03), ("hhoof", "hind{s}", HIND_Y + 0.004)):
        x = LEG_X + 0.016
        for g in (1, -1):                                                              # cloven
            P = [(x + g * a, y + b, z) for a, b, z in ((0.003, -0.066, 0.0), (0.034, -0.052, 0.0), (0.063, -0.005, 0.0), (0.06, 0.045, 0.0), (0.003, 0.05, 0.0),
                                                       (0.005, -0.04, 0.054), (0.03, -0.033, 0.056), (0.05, 0.0, 0.058), (0.046, 0.036, 0.055), (0.005, 0.04, 0.055))]
            k.add(f"{nm}{g}", hull(P, merge=6), HOOF, bone, fuse=False, mirror=True, surface="shell")
            k.add(f"{nm}dew{g}", hull([(x + g * 0.034 + a, y + 0.054 + b, 0.072 + c) for a, b, c in ((0.014, 0, 0.012), (-0.014, 0, 0.012), (0.011, 0.012, -0.012), (-0.011, 0.012, -0.012), (0, 0.022, 0.0), (0, -0.02, 0.0))]), HOOF, bone, fuse=False, mirror=True, surface="shell")
        # the fetlock's hair over it
        for i, a in enumerate((-100, -50, 0, 50, 100, 155, 205)):
            q = math.radians(a); o = np.array([math.sin(q), -math.cos(q), 0]); p = np.array([x, y + 0.02, 0.088]) + o * 0.043
            k.add(f"{nm}hair{i}", lick([p + (0, 0, 0.03), p + o * 0.004, p + o * 0.012 - (0, 0, 0.026), p + o * 0.018 - (0, 0, 0.046)], [0.014, 0.025, 0.017, 0.002], o, 0.36), SHADE, bone, fuse=False, mirror=True)
    # dust: pale patches on flank, haunch, shoulder and forearm
    def blot(c, r, wob=0.0):
        return lambda P: 0.75 * inside((np.linalg.norm((np.abs(P * (1, 0, 0)) + P * (0, 1, 1) - c) / r, axis=1) - 1 + 0.16 * np.sin(P[:, 1] * 34 + P[:, 2] * 21 + wob) + 0.09 * np.sin(P[:, 2] * 52 - P[:, 1] * 17 + wob)) * 0.1, 0.016)
    k.paint(blot((0.19, 0.045, 0.46), (0.14, 0.095, 0.125)), PALE, on=["barrel", "belly", "thigh", "shoulder"])
    k.paint(blot((0.2, 0.265, 0.45), (0.12, 0.075, 0.12), 2.0), PALE, on=["thigh", "rump", "hind"])
    k.paint(blot((0.07, 0.24, 0.655), (0.085, 0.09, 0.05), 1.0), PALE, on=["rump", "barrel"])
    k.paint(blot((0.21, -0.225, 0.31), (0.07, 0.06, 0.055), 3.0), PALE, on=["fore", "shoulder"])
    k.paint(lambda P: 0.6 * inside(P[:, 2] - 0.16, 0.045), SHADE, on=["fore", "hind"])


def strand(k, name, p, n, d, L, r, colour, bone, flick=0.1, f=0.55, mirror=False):
    """A lock of the mane lying on it: its root sunk, along d, its last quarter lifting clear."""
    p, n = np.array(p, float), unit(*n); d = np.array(d, float); d = unit(*(d - n * (n @ d)))
    P = [p - d * L * 0.22 - n * r * 0.5, p + d * L * 0.12 + n * r * 0.12, p + d * L * 0.45 + n * r * 0.1, p + d * L * 0.76 + n * L * flick * 0.35, p + d * L + n * L * flick]
    k.add(name, lick(P, [r * 0.7, r, r * 0.95, r * 0.58, 0.002], n, f), colour, bone, fuse=False, mirror=mirror)


HUMP = (np.array([0, -0.11, 0.69]), np.array([0.186, 0.235, 0.235]))
RUFF = (np.array([0, -0.245, 0.565]), np.array([0.205, 0.15, 0.225]))
BEARD = (np.array([0, -0.29, 0.4]), np.array([0.125, 0.1, 0.18]))


def add_mane(k):
    k.add("hump", ell(*HUMP), MANE, "body")
    k.add("ruff", ell(*RUFF), MANE, "body")
    k.add("beard", ell(*BEARD), MANE, "body")
    k.add("poll", ell((0, -0.31, 0.71), (0.135, 0.12, 0.13)), MANE, "head")
    tone = (MANE, MANE2, MANE, MANE3)
    n = 0
    # over the hump: from the poll back and down in rows, the last a ragged hem over the back and shoulders
    for r, (el, count, L, w) in enumerate(((78, 5, 0.13, 0.044), (56, 9, 0.14, 0.046), (34, 11, 0.15, 0.047), (13, 13, 0.155, 0.047), (-8, 12, 0.15, 0.045))):
        for i in range(count):
            a = math.radians(-128 + 256 * (i + 0.5 * (r % 2) * (1 - 2 * i / count)) / (count - 1))      # from straight behind
            e = math.radians(el)
            d = np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)])
            p, nr = on_ell(*HUMP, d)
            w_ = np.array([math.sin(a) * 0.5, 0.95, -0.55 if el < 60 else -0.1])
            strand(k, f"hump{n}", p, nr, w_, L * (1 + 0.14 * ((n * 7) % 3 - 1)), w, tone[n % 4], "body", flick=0.13 if el > 0 else 0.1)
            n += 1
    # the crest: tufts that break the hump's outline, laid back
    for i, (y, z) in enumerate(((-0.27, 0.875), (-0.2, 0.905), (-0.13, 0.92), (-0.06, 0.91), (0.01, 0.875), (0.075, 0.82))):
        for s in (1, -1):
            strand(k, f"crest{i}{s}", (0.03 * s, y, z - 0.008), (0.25 * s, 0.25 * (y + 0.12) * 4, 1), (0.12 * s, 1, 0.12), 0.115, 0.034, tone[(i + (s > 0)) % 3], "body", flick=0.24)
    # the ruff: down either side of the face and throat, over the shoulders
    for r, (el, L, w) in enumerate(((38, 0.16, 0.044), (10, 0.18, 0.047), (-16, 0.18, 0.046), (-38, 0.16, 0.042))):
        for i, a in enumerate((22, 46, 70, 95)):
            if r == 0 and i == 0:
                continue
            q = math.radians(a + 9 * (r % 2)); e = math.radians(el)
            d = np.array([math.sin(q) * math.cos(e), -math.cos(q) * math.cos(e), math.sin(e)])
            p, nr = on_ell(*RUFF, d)
            for s in (1, -1):
                strand(k, f"ruff{r}{i}{s}", p * (s, 1, 1), nr * (s, 1, 1), (0.12 * s, 0.18 + 0.2 * i / 3, -1), L * (1 + 0.1 * ((n * 5) % 3 - 1)), w, tone[n % 4], "body", flick=0.09)
                n += 1
    # the beard: long, to a point between the knees
    for i, (x, z, L, w) in enumerate(((0.0, 0.52, 0.19, 0.045), (0.05, 0.5, 0.19, 0.044), (0.095, 0.49, 0.18, 0.042), (0.022, 0.42, 0.18, 0.045), (0.07, 0.4, 0.17, 0.042), (0.105, 0.37, 0.14, 0.038),
                                      (0.0, 0.33, 0.165, 0.044), (0.045, 0.32, 0.15, 0.04), (0.078, 0.3, 0.12, 0.034), (0.02, 0.265, 0.11, 0.036))):
        d = np.array([x / BEARD[1][0], -1.0, 0.0]); d = d / np.linalg.norm(d); zz = np.clip((z - BEARD[0][2]) / BEARD[1][2], -0.93, 0.93); d = d * math.sqrt(1 - zz * zz)
        p = BEARD[0] + BEARD[1] * np.array([d[0], d[1], zz]); nr = unit(*((p - BEARD[0]) / BEARD[1] ** 2))
        for s in ((1, -1) if x else (1,)):
            strand(k, f"beard{i}{s}", p * (s, 1, 1), nr * (s, 1, 1), (0.1 * s * (x > 0.04) - 0.12 * s * (z < 0.34), 0.1 if z < 0.35 else 0, -1), L, w, tone[(i + (s > 0)) % 4], "body", flick=0.06)
    # and the hair behind each elbow, under the chest
    for i, (y, z, L) in enumerate(((-0.11, 0.375, 0.13), (-0.075, 0.36, 0.14), (-0.095, 0.31, 0.115), (-0.045, 0.32, 0.09))):
        strand(k, f"elbow{i}", (0.198 - 0.012 * i, y, z), (1, 0.35, -0.1), (0, 0.25, -1), L, 0.034, tone[i % 4], "leg{s}", flick=0.1, mirror=True)


def add_head(k):
    k.add("neck", tube([(0, -0.2, 0.6), (0, -0.33, 0.635)], [0.14, 0.12]), HIDE, "head")
    k.add("head", ell(H, HR), HIDE, "head")
    k.add("cheek", ell(H + (0.052, -0.045, -0.055), (0.06, 0.09, 0.065)), HIDE, "head", mirror=True)
    k.add("muzzle", tube([H + (0, -0.04, -0.03), H + (0, -0.1, -0.08), H + (0, -0.135, -0.122)], [0.1, 0.087, 0.081]), HIDE, "head")
    k.add("pad", ell(H + (0, -0.165, -0.118), (0.087, 0.05, 0.052)), HIDE, "head")
    k.add("lip", ell(H + (0, -0.14, -0.178), (0.074, 0.06, 0.036), rot=(10, 0, 0)), HIDE, "head")
    # the bridge of the nose and the lips pale, the pad of the nose dark
    k.paint(lambda P: 0.9 * inside(np.abs(P[:, 0]) - 0.052 - 0.1 * np.clip(0.56 - P[:, 2], 0, 0.2), 0.006) * (P[:, 1] < H[1] - 0.08), PALE, on=["head", "muzzle", "cheek", "lip", "pad"])
    k.paint(lambda P: 0.8 * inside((np.hypot(P[:, 0] / 0.09, (P[:, 2] - H[2] + 0.118) / 0.04) - 1) * 0.05, 0.004) * (P[:, 1] < H[1] - 0.15), NOSE, on=["muzzle", "pad", "lip"])
    for s in (1, -1):                                                                  # nostrils like commas, wide apart
        k.decal(H + (0.046 * s, -0.203, -0.108), unit(0.45 * s, -1, 0.1), (0.0215, 0.0145), INK, up=(-0.75 * s, 0, 1), eps=0.0035, rings=6, segs=36, outline=polygon([(-1, 0.1 * s), (-0.3, 0.75), (0.5, 0.8), (1, 0.1), (0.4, -0.7), (-0.5, -0.65)]))
    # the mouth, its corners down
    k.add("mouth", outward(tube([H + (x, -0.2065 + 6.6 * x * x, -0.158 - 2.8 * x * x) for x in (-0.06, -0.042, -0.021, 0, 0.021, 0.042, 0.06)], [0.002, 0.0045, 0.0052, 0.0052, 0.0052, 0.0045, 0.002], seg=8, per=3)), INK, "head", fuse=False)
    # a heavy lid of brow over each eye, down toward the nose
    k.add("brow", tube([H + p for p in ((0.034, -0.128, -0.006), (0.064, -0.122, 0.014), (0.097, -0.09, 0.034), (0.115, -0.04, 0.034))], [0.016, 0.024, 0.024, 0.014]), HIDE, "head", mirror=True)
    # ears: long leaves held level under the horns
    E = [H + p for p in ((0.09, 0.02, 0.03), (0.15, 0.022, 0.028), (0.205, 0.016, 0.014), (0.25, 0.01, -0.008))]
    ax = unit(0.1, -1, 0.25)
    k.add("ear", lick(E, [0.024, 0.042, 0.036, 0.003], ax, 0.45), HIDE, "head", fuse=False, mirror=True)
    k.add("earin", lick([p + ax * 0.0125 for p in E[:3]] + [E[2] * 0.4 + E[3] * 0.6 + ax * 0.006], [0.01, 0.024, 0.02, 0.002], ax, 0.35), EARIN, "head", fuse=False, mirror=True)


def add_horns(k):
    P = [np.array(p) for p in ((0.055, -0.385, 0.735), (0.13, -0.392, 0.742), (0.225, -0.4, 0.73), (0.315, -0.405, 0.742), (0.366, -0.402, 0.8), (0.368, -0.39, 0.872), (0.332, -0.375, 0.935), (0.282, -0.365, 0.968))]
    R = [0.056, 0.056, 0.054, 0.049, 0.042, 0.033, 0.021, 0.004]
    L = spline(P, n=97); Rr = np.interp(np.linspace(0, 1, 97), np.linspace(0, 1, 8), R)
    k.add("horn", outward(tube(L[::4], Rr[::4], seg=20, per=2)), HORN, "head", fuse=False, mirror=True, surface="shell")
    # the rings: ridges, crowded at the root and further apart toward the point
    for i, j in enumerate((17, 21, 29, 33, 42, 47, 58, 63, 73)):
        k.add(f"ring{i}", torus(L[j], L[j + 1] - L[j - 1] + (0.0, 0.0, 0.0012 * (i % 3 - 1)), Rr[j] - 0.0025, (0.0085, 0.0062)[i % 2], seg=24, rseg=6), RING if i % 2 == 0 else HORN2, "head", fuse=False, mirror=True, surface="shell")


def stone(k, name, c, n, up, w, h, t, seed, colour):
    """A split of grey rock lying on the brow: a kite of uneven corners, blunt below and broken to a point above."""
    rs = np.random.RandomState(seed)
    n = unit(*n); u = np.array(up, float); u = unit(*(u - n * (u @ n))); x = np.cross(u, n)
    P = []
    for a, b in ((-0.45, -1.0), (0.45, -0.95), (0.95, -0.15), (0.8, 0.55), (0.1, 1.08), (-0.75, 0.62), (-1.0, -0.2)):
        a, b = a * rs.uniform(0.88, 1.1), b * rs.uniform(0.9, 1.08)
        for g, z in ((1.0, -0.6), (1.0, 0.35), (0.62, 1.0)):
            P.append(np.array(c) + x * a * w * g + u * b * h * (g if g > 0.9 else 0.68) + n * t * z * (1 + 0.35 * b * (z > 0.3)))
    k.add(name, hull(P, merge=5), colour, "head", fuse=False, surface="shell")


def add_crest(k):
    on = lambda x, z: on_ell(H, HR * 1.0, (x / HR[0], -math.sqrt(max(1 - (x / HR[0]) ** 2 - (z / HR[2]) ** 2, 0.02)), z / HR[2]))
    T = (ROCK, ROCK2, ROCK3)
    for i, (x, z, w, h, t, lean) in enumerate(((0.0, -0.012, 0.034, 0.055, 0.036, 0.0),
                                               (0.042, 0.03, 0.034, 0.035, 0.034, 0.35), (-0.042, 0.03, 0.034, 0.035, 0.034, -0.35), (0.0, 0.05, 0.036, 0.044, 0.044, 0.05),
                                               (0.08, 0.052, 0.036, 0.036, 0.036, 0.7), (-0.08, 0.052, 0.036, 0.036, 0.036, -0.7), (0.042, 0.08, 0.042, 0.05, 0.046, 0.25), (-0.043, 0.078, 0.042, 0.05, 0.044, -0.25),
                                               (0.09, 0.085, 0.04, 0.042, 0.042, 0.6), (-0.09, 0.085, 0.04, 0.042, 0.042, -0.6))):
        p, n = on(x, z)
        stone(k, f"rock{i}", p, n, (lean, 0.35, 1), w, h, t, 21 + i, T[(i * 2 + i // 3) % 3])
    # the crown of it: three great splits standing back over the poll
    for i, (x, y, z, w, h, t, lean, c) in enumerate(((0.0, -0.445, 0.785, 0.052, 0.066, 0.042, 0.04, ROCK3), (0.077, -0.43, 0.775, 0.05, 0.072, 0.042, 0.42, ROCK), (-0.078, -0.43, 0.772, 0.05, 0.067, 0.042, -0.45, ROCK2))):
        stone(k, f"crown{i}", (x, y, z), (0.35 * lean, -1, 0.55), (lean, 0.4, 1), w, h, t, 41 + i, c)


def add_tails(k):
    B = np.array([0.0, 0.295, 0.56])
    for i, (pts, d) in enumerate((([(0.03, 0.375, 0.545), (0.1, 0.445, 0.56), (0.185, 0.46, 0.625), (0.185, 0.445, 0.705), (0.13, 0.43, 0.76)], (-0.05, 0.02, 1)),
                                  ([(0.045, 0.37, 0.5), (0.13, 0.425, 0.465), (0.225, 0.43, 0.485), (0.27, 0.42, 0.55)], (0.12, 0.0, 1)),
                                  ([(0.025, 0.365, 0.47), (0.075, 0.42, 0.385), (0.145, 0.44, 0.325), (0.205, 0.43, 0.315)], (1, -0.05, 0.42)))):
        P = [B + (0, -0.03, 0.0), B] + [np.array(p) for p in pts]
        k.add(f"whip{i}", outward(tube(P, np.interp(np.linspace(0, 1, len(P)), [0, 0.3, 1], [0.034, 0.022, 0.0165]), seg=12, per=6)), HIDE, "tail", fuse=False)
        e, d = P[-1], unit(*d); face = (0.5, -0.85, 0.15); s = unit(*np.cross(d, face)); s = s if s[0] > 0 else -s
        for j, (a, L, w, c, g) in enumerate(((0.05, 0.155, 0.034, MANE, 0.3), (0.38, 0.115, 0.027, MANE2, 0.16), (-0.35, 0.105, 0.027, MANE3, -0.1), (0.0, 0.08, 0.036, MANE2, 0.0))):
            q = unit(*(d + s * a)); b = e - q * 0.024
            k.add(f"tuft{i}{j}", lick([b, b + q * L * 0.32 - s * L * 0.05, b + q * L * 0.65, b + q * L * 0.88 + s * L * g * 0.45, b + q * L + s * L * g], [w * 0.55, w, w * 0.9, w * 0.45, 0.002], face, 0.75), c, "tail", fuse=False)


# ---- the eyes: its forebear's, small and angry, cut by the brow ------------------------------------------------------------
ALMOND = [(-1.0, -0.42), (-0.5, 0.05), (0.1, 0.42), (0.7, 0.72), (1.02, 0.6), (0.98, -0.05), (0.6, -0.66), (0.0, -0.9), (-0.62, -0.8)]


def eye(u, v):
    c = np.tile(srgb(WHITE), (len(u), 1))
    c[np.hypot((u + 0.1) / 0.6, (v + 0.12) / 0.85) < 1] = srgb("#4A3426")
    c[np.hypot((u + 0.1) / 0.42, (v + 0.12) / 0.62) < 1] = srgb(INK)
    c[np.hypot((u + 0.02) / 0.15, (v - 0.12) / 0.18) < 1] = (1, 1, 1)
    return c


def bovarch(src, out):
    k = Kit(src, coat="fur")
    add_body(k)
    add_mane(k)
    add_head(k)
    add_horns(k)
    add_crest(k)
    add_tails(k)
    k.build(voxel=0.01, smooth=4, band=0.005, wband=0.05)
    n = unit(0.66, -0.75, 0.05)
    p = H + np.array([0.083, -0.1, -0.012])
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0025), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.032, 0.0245), ALMOND, eye, HIDE, INK, rimwide=1.18, shut=1.0, line=0.2, rings=22, segs=64))
    k.export(out)


if __name__ == "__main__":
    bovarch(*args())
