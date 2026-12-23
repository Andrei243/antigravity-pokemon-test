# Regidraconis (No. 2895 of our own, grown from Regidrago) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/regidraconis.py -- <the export's Regidraconis.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2895-Regidraconis.jpg) and its three views: Regidrago's ball of a
# giant risen into a golem of green stone: a dark plate down its breast on which its dots are a ring of six about a
# seventh; its one arm a whole dragon's head with its jaws agape, its other a great clawed fist; a stone tail; orange
# crystals out of its shoulders, fists, knees, back and toes; and what a player must see first, the second dragon's head,
# of glowing crystal, reared up from its back.
# The stones and the lit dots are regimonolith.py's (Golem, lamps). For others: Frame (places forward, up and aside of a
# head's own hinge, in a drawing's pixels), gem (a long crystal toned by face, alight).
# Joints: body (0, 0, 0.42), head (0, 0, 0.56), arm (0.15, 0, 0.48), leg (0.08, 0, 0.24).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, srgb, unit, axes, spline, spread, outward, sibling, args

m = sibling("regimonolith"); Golem, block, boulder, faced, lamps = m.Golem, m.block, m.boulder, m.faced, m.lamps
line_on = sibling("reefcrown").line_on
reweigh = sibling("nimbolga").reweigh

GREEN = ("#5C9465", "#3F7B55", "#255A46")
DEEP = ("#437F5A", "#2D674B", "#1C493B")
MOSS = ("#4F8A5E", "#367150", "#205040")
PLATE = ("#35534B", "#263F3A", "#1A2D2A")
CORE, CRACK = "#18292A", "#17382D"
GEM = ("#FFC695", "#F78A48", "#D3602A")
FLESH = ("#FFB67E", "#F98F4E", "#D9672F")
MAW, MAWDK = ("#8E4A26", "#743A1D", "#552813"), "#4A2210"
GLOW = "#F58A48"
DOT, HEART, DIM, HOT = "#FFF3DC", "#FFFFFF", "#4B625A", "#FFC98A"


def gem(b, name, p, d, L, r, bone, seed=0, tones=GEM, n=6, waist=0.36, flat=0.86, sunk=0.22, mirror=False):
    """A crystal: six-sided, broadest a third of the way up, drawn to a point a hair off its middle, a tone to each face, alight."""
    p, d = np.array(p, float), unit(*d); e1, e2 = axes(d); rs = np.random.RandomState(seed + 11); P = [p + d * L + e1 * r * 0.12]
    for t, g in ((-sunk, 0.7), (waist, 1.0), (0.66, 0.66)):
        P += [p + d * L * (t + (0.05 * rs.randn() if t > 0 else 0)) + (e1 * math.cos(a) + e2 * math.sin(a) * flat) * r * g * (1 + 0.07 * rs.randn()) for a in np.arange(n) * 2 * math.pi / n + seed * 1.3]
    V, F = hull(P, 7.0); b.add(name, (V, F), None, bone, tint=faced(V, F, tones, seed, at=(0.3, -0.3)), fuse=False, glow=GLOW, mirror=mirror, surface="shell")


class Frame:
    """A head's own measures: (X, Y) a drawing's pixels, w aside of its middle; o its hinge there and here, face the bearing it
    looks along (degrees toward +X from straight ahead), nod how far down."""

    def __init__(self, pixel, at, scale, face=0.0, nod=0.0):
        self.p, self.o, self.s = pixel, np.array(at, float), scale; a, n = math.radians(face), math.radians(nod); f = np.array([math.sin(a), -math.cos(a), 0])
        self.w = np.array([math.cos(a), math.sin(a), 0]); z = np.array([0, 0, 1.0]); self.f = f * math.cos(n) - z * math.sin(n); self.u = z * math.cos(n) + f * math.sin(n)

    def __call__(self, X, Y, w=0.0):
        return self.o + self.f * (self.p[0] - X) * self.s + self.u * (self.p[1] - Y) * self.s + self.w * w

    def way(self, dX, dY, w=0.0):
        return unit(*(-self.f * dX - self.u * dY + self.w * w))

    def rock(self, P):
        """Corners for a hull: (X, Y, half width) each, given to both sides."""
        return [self(X, Y, s * w) for X, Y, w in P for s in ((1, -1) if w else (1,))]


# ==== the body ====================================================================================================================
C, R = np.array([0.0, 0.0, 0.435]), np.array([0.152, 0.15, 0.17])


def add_core(b):
    b.add("trunk", ell(C, R * 0.86), CORE, "body"); b.add("waist", ell((0, 0.0, 0.27), (0.1, 0.085, 0.07)), CORE, "body"); b.add("nape", ell((0, 0.06, 0.53), (0.09, 0.07, 0.06)), CORE, "body")
    for s, q in ((1, "R"), (-1, "L")):
        b.add(f"arm{q}", tube([(0.18 * s, 0.01, 0.49), (0.232 * s, 0.0, 0.40), (0.268 * s, -0.02, 0.31)], [0.052, 0.045, 0.045]), CORE, f"arm{q}")
        b.add(f"leg{q}", tube([(0.08 * s, 0, 0.26), (0.118 * s, -0.012, 0.16), (0.132 * s, 0.0, 0.055)], [0.055, 0.052, 0.05]), CORE, f"leg{q}")


def add_trunk(b):
    # the two halves of its breast, parted by the dark plate
    T = []
    for s in (1, -1):
        rs = np.random.RandomState(5 + s); P = []; gap = 0.052 if s > 0 else 0.058
        for d in spread(150, 0.7 * s):
            p = C + d * R * (1.0 + 0.03 * rs.randn()); p[2] = min(p[2], 0.598)
            if p[0] * s > gap:
                P.append(p)
        for q in np.linspace(-75, 80, 9):
            a = math.radians(q); g = gap - 0.02 * max(0, -math.sin(a)); P.append(C + np.array([g * s, -R[1] * math.cos(a) * 0.985, R[2] * math.sin(a) * 0.985])); P.append(C + np.array([gap * s, R[1] * math.cos(a) * 0.93, R[2] * math.sin(a) * 0.93]))
        T.append(b.stone(f"breast{s}", hull(P, 11.0), GREEN, "body", 20 + s, wild=0.03, at=(0.42, -0.42)))
        # the thick lip of stone along each half's inner edge, and two slabs laid on it
        for i, (x, z, hw, hh, r) in enumerate(((0.075, 0.545, 0.03, 0.05, -14), (0.078, 0.44, 0.03, 0.062, -4), (0.066, 0.335, 0.03, 0.05, 16))):
            y = -R[1] * math.sqrt(max(1 - (x / R[0]) ** 2 - ((z - C[2]) / R[2]) ** 2, 0.05)); b.stone(f"lip{s}{i}", block((x * s, y + 0.008, z), (hw, 0.024, hh), rot=(-(z - C[2]) * 190, r * s, 22 * s), seed=60 + i + s, cham=0.4), (GREEN, MOSS, DEEP)[i], "body", i)
    face = b.stone("plate", hull([C + np.array([x, y, z]) for x, y, z in ((-0.064, -0.139, 0.075), (0.064, -0.139, 0.075), (-0.068, -0.146, 0.0), (0.068, -0.146, 0.0), (-0.052, -0.132, -0.08), (0.052, -0.132, -0.08), (-0.044, -0.112, 0.115), (0.044, -0.112, 0.115), (-0.038, -0.04, 0.166), (0.038, -0.04, 0.166), (0, 0.0, 0.1), (0, 0, -0.1), (-0.03, -0.1, -0.13), (0.03, -0.1, -0.13))], 6.0), PLATE, "body", 3, wild=0.02, at=(0.7, -0.2))
    b.stone("navel", block((0, -0.088, 0.303), (0.04, 0.03, 0.03), rot=(-14, 0, 0), seed=9, cham=0.4), PLATE, "body", 9)
    b.stone("back", block((0, 0.112, 0.43), (0.078, 0.045, 0.13), seed=12, cham=0.34), MOSS, "body", 12); b.stone("backlow", block((0, 0.085, 0.305), (0.1, 0.052, 0.05), seed=13, cham=0.34), DEEP, "body", 13)
    b.stone("belt", block((0, -0.004, 0.268), (0.122, 0.1, 0.03), seed=14, cham=0.36, taper=(0.1, 0.1)), MOSS, "body", 14); b.stone("groin", block((0, -0.022, 0.214), (0.07, 0.08, 0.042), seed=15, taper=(0.4, 0.3), cham=0.36), DEEP, "body", 15)
    # the tail: stones each smaller than the last, swung toward +X
    L = [((0.012, 0.115, 0.225), 0.078), ((0.045, 0.175, 0.165), 0.066), ((0.092, 0.225, 0.115), 0.055), ((0.145, 0.255, 0.078), 0.045), ((0.196, 0.265, 0.053), 0.035), ((0.238, 0.262, 0.038), 0.025)]
    for i, (p, r) in enumerate(L):
        b.stone(f"tail{i}", boulder(p, (r, r * 1.04, r), seed=30 + i, n=24, square=2.3, jit=0.05, merge=12), (DEEP, MOSS)[i % 2], "body", 30 + i)
    b.stone("tailtip", hull([np.array((0.24, 0.262, 0.036)) + np.array(q) for q in ((0, -0.02, 0), (0, 0.022, 0), (0, 0, 0.022), (0, 0, -0.02), (0.075, -0.012, -0.004))]), DEEP, "body", 40)
    for i, (j, l, r) in enumerate(((0, 0.075, 0.022), (1, 0.07, 0.021), (2, 0.06, 0.018), (3, 0.056, 0.017), (4, 0.046, 0.014))):
        p, q = L[j]; gem(b, f"tailgem{i}", np.array(p) + unit(0.1, 0.35, 1) * q * 0.86, (0.1, 0.45, 1), l, r, "body", i + 3)
        if j in (1, 3):
            gem(b, f"tailgemb{i}", np.array(p) + unit(0.75, 0.3, 0.6) * q * 0.9, (0.8, 0.45, 0.6), l * 0.65, r * 0.75, "body", i + 13)
    return T, face


def add_legs(b):
    for s, q in ((1, "R"), (-1, "L")):
        G = f"leg{q}"; o = 0 if s > 0 else 50; at = lambda x, y, z: (x * s, y, z)
        b.stone("thigh" + q, block(at(0.112, -0.016, 0.205), (0.07, 0.08, 0.068), rot=(-8, -16 * s, 8 * s), seed=3 + o, cham=0.36), GREEN, G, 3 + o); b.stone("ham" + q, boulder(at(0.115, 0.05, 0.2), (0.056, 0.048, 0.06), seed=4 + o, n=20), DEEP, G, 4 + o)
        b.stone("shin" + q, block(at(0.138, -0.004, 0.092), (0.07, 0.076, 0.062), rot=(0, 0, 8 * s), seed=5 + o, cham=0.36, taper=(-0.05, -0.05)), MOSS, G, 5 + o); b.stone("foot" + q, block(at(0.144, -0.008, 0.032), (0.078, 0.084, 0.032), rot=(0, 0, 10 * s), seed=6 + o, cham=0.36), DEEP, G, 6 + o)
        for i, (x, y, a) in enumerate(((0.1, -0.086, -16), (0.145, -0.1, 4), (0.192, -0.088, 24))):
            w = math.radians(a); d = np.array([math.sin(w) * s, -math.cos(w), -0.12]); b.stone(f"toe{q}{i}", block(at(x, y, 0.031), (0.025, 0.026, 0.026), seed=8 + i + o, cham=0.4), GREEN, G, 8 + i + o); gem(b, f"toegem{q}{i}", np.array(at(x, y, 0.027)) + d * 0.018, d, 0.052, 0.0185, G, i + 4, waist=0.2, sunk=0.3)
        gem(b, f"heelgem{q}", at(0.17, 0.066, 0.03), (0.5 * s, 1, 0.0), 0.05, 0.018, G, 9, sunk=0.4)
        # the crystals that stand before the knee
        for i, (x, y, z, d, l, r) in enumerate(((0.15, -0.08, 0.105, (0.12, -0.32, 1), 0.105, 0.03), (0.196, -0.06, 0.1, (0.55, -0.3, 1), 0.066, 0.02), (0.11, -0.082, 0.1, (-0.35, -0.35, 1), 0.058, 0.0175))):
            gem(b, f"kneegem{q}{i}", at(x, y, z), (d[0] * s, d[1], d[2]), l, r, G, i + 17 + o)


def add_shoulders(b):
    for s, q in ((1, "R"), (-1, "L")):
        A = f"arm{q}"; o = 0 if s > 0 else 50; at = lambda x, y, z: (x * s, y, z); v = lambda x, y, z: (x * s, y, z)
        b.stone("shoulder" + q, boulder(at(0.212, 0.008, 0.49), (0.083, 0.094, 0.082), rot=(0, 12 * s, 14 * s), seed=2 + o, n=30, square=2.5, jit=0.04, merge=12), GREEN, A, 2 + o)
        b.stone("upper" + q, block(at(0.248, 0.0, 0.392), (0.056, 0.062, 0.048), rot=(0, -16 * s, 6 * s), seed=7 + o, cham=0.34), DEEP, A, 7 + o)
        # a great crystal on each shoulder with lesser ones about it
        for i, (p, d, l, r) in enumerate((((0.225, 0.02, 0.55), (0.42, 0.12, 1), 0.185, 0.045), ((0.165, -0.035, 0.555), (0.05, -0.25, 1), 0.105, 0.03), ((0.268, -0.03, 0.525), (0.9, -0.25, 0.8), 0.078, 0.023), ((0.215, -0.07, 0.52), (0.2, -0.85, 0.55), 0.052, 0.018), ((0.258, 0.055, 0.53), (0.7, 0.6, 0.7), 0.085, 0.025), ((0.175, 0.06, 0.555), (0.1, 0.5, 1), 0.085, 0.024))):
            gem(b, f"shgem{q}{i}", at(*p), v(*d), l * (1 if s > 0 else 0.88), r, A if i not in (1, 5) else "body", i + 31 + o)


def add_fist(b):
    """The +X arm: a forearm like a boulder, heavy with crystals, and four hooked claws under it."""
    A = "armR"; c = np.array((0.302, -0.026, 0.262))
    b.stone("forearm", hull([c + np.array(q) for q in ((-0.045, -0.05, 0.12), (0.05, -0.05, 0.13), (-0.045, 0.05, 0.12), (0.05, 0.05, 0.13), (-0.07, -0.062, 0.05), (0.078, -0.06, 0.06), (-0.07, 0.066, 0.05), (0.078, 0.066, 0.06), (-0.05, -0.088, 0.03), (0.05, -0.088, 0.04), (-0.066, -0.07, -0.07), (0.076, -0.07, -0.06), (-0.066, 0.062, -0.07), (0.076, 0.062, -0.06), (-0.04, -0.088, -0.07), (0.05, -0.088, -0.066), (-0.045, 0.0, -0.11), (0.055, 0.0, -0.105), (-0.04, 0.088, 0.0), (0.05, 0.088, 0.0))], 8.0), GREEN, A, 44, wild=0.03)
    for i, (x, y) in enumerate(((0.072, -0.03), (0.034, -0.066), (-0.012, -0.076), (-0.052, -0.05))):
        p = c + np.array((x * 0.92, y * 0.9, -0.098)); b.stone(f"knuckle{i}", block(p, (0.026, 0.029, 0.026), rot=(10, 0, 0), seed=45 + i, cham=0.4), MOSS, A, 45 + i); d = unit(x * 2.0, y * 5.0 - 0.1, -1)
        q = p + d * 0.022; gem(b, f"claw{i}", q, d, 0.055, 0.0235, A, i + 50, waist=0.3, sunk=0.4); gem(b, f"clawtip{i}", q + d * 0.03, unit(x * 0.2, -0.05, -1) + np.array((0, 0.15, 0)), 0.068, 0.0195, A, i + 55, waist=0.14, sunk=0.25)
    b.stone("thumb", block(c + np.array((-0.074, -0.066, -0.05)), (0.026, 0.028, 0.03), rot=(14, 14, 0), seed=52, cham=0.4), MOSS, A, 52); gem(b, "thumbclaw", c + np.array((-0.084, -0.082, -0.072)), (-0.1, -0.35, -1), 0.078, 0.021, A, 60, waist=0.2, sunk=0.3)
    for i, (p, d, l, r) in enumerate((((0.066, 0.02, 0.075), (0.42, 0.22, 1), 0.17, 0.04), ((0.078, 0.03, 0.0), (0.95, 0.2, 0.75), 0.085, 0.024), ((0.076, -0.035, 0.02), (0.85, -0.55, 0.75), 0.07, 0.021), ((0.074, 0.0, -0.06), (1, 0.1, 0.35), 0.06, 0.019), ((0.02, -0.084, 0.05), (0.2, -1, 0.75), 0.062, 0.02), ((0.045, 0.07, 0.03), (0.35, 1, 0.8), 0.08, 0.023), ((0.03, 0.08, -0.05), (0.2, 1, 0.4), 0.056, 0.018), ((0.052, -0.074, -0.02), (0.55, -1, 0.6), 0.05, 0.017))):
        gem(b, f"fistgem{i}", c + np.array(p), d, l, r, A, i + 70)


def add_jaws(b):
    """The -X arm: a dragon's head of stone, its jaws agape, looking out ahead of it."""
    A = "armL"; H = Frame((700, 480), (-0.262, -0.052, 0.292), 0.000355, face=-24, nod=4); st = lambda n, P, t, s, **k: b.stone(n, hull(H.rock(P), 6.0), t, A, s, **k)
    st("muzzle", [(45, 590, 0.022), (70, 500, 0.034), (135, 418, 0.03), (210, 425, 0.034), (330, 350, 0.04), (120, 685, 0.026), (222, 630, 0.046), (330, 605, 0.052), (420, 575, 0.056), (400, 400, 0.052), (300, 470, 0.052), (150, 520, 0.044), (470, 420, 0.05)], GREEN, 1, wild=0.03)
    st("skull", [(330, 345, 0.03), (395, 218, 0.032), (540, 192, 0.044), (690, 200, 0.044), (770, 240, 0.05), (835, 360, 0.054), (800, 450, 0.058), (620, 530, 0.066), (400, 580, 0.054), (420, 420, 0.056), (560, 420, 0.07), (720, 400, 0.068), (520, 300, 0.05)], GREEN, 2, wild=0.03)
    for s in (1, -1):
        b.stone(f"brow{s}", hull([H(X, Y, w * s) for X, Y, w in ((400, 355, 0.05), (440, 385, 0.06), (455, 245, 0.04), (560, 190, 0.045), (670, 205, 0.054), (660, 262, 0.07), (560, 268, 0.076), (500, 330, 0.074), (430, 300, 0.066))], 6.0), MOSS, A, 5)
        b.add(f"beastsocket{s}", hull([H(X, Y, w * s) for X, Y, w in ((470, 392, 0.066), (600, 385, 0.073), (640, 262, 0.069), (560, 255, 0.066), (470, 392, 0.05), (600, 385, 0.05), (640, 262, 0.05), (560, 255, 0.05))], 3.0), "#17382D", A, fuse=False, surface="shell")
        b.add(f"beasteye{s}", hull([H(X, Y, w * s) for X, Y, w in ((492, 372, 0.0725), (572, 368, 0.0765), (588, 292, 0.074), (560, 280, 0.0725), (492, 372, 0.05), (572, 368, 0.05), (588, 292, 0.05), (560, 280, 0.05))], 3.0), "#FF9A50", A, fuse=False, glow=GLOW, surface="shell")
        b.add(f"beastnose{s}", hull([H(X, Y, w * s) for X, Y, w in ((158, 565, 0.0455), (165, 520, 0.0465), (215, 478, 0.045), (212, 512, 0.0475), (158, 565, 0.03), (215, 478, 0.03))], 3.0), "#17382D", A, fuse=False, surface="shell")
    st("ramus", [(690, 470, 0.052), (800, 452, 0.056), (862, 480, 0.054), (850, 690, 0.05), (760, 760, 0.048), (640, 690, 0.056), (690, 560, 0.062), (790, 600, 0.066)], MOSS, 3)
    st("mandible", [(645, 672, 0.054), (560, 745, 0.054), (470, 868, 0.05), (240, 932, 0.034), (262, 990, 0.026), (340, 1040, 0.02), (440, 1005, 0.032), (515, 1035, 0.03), (560, 920, 0.044), (700, 790, 0.05), (610, 830, 0.058), (400, 930, 0.05)], GREEN, 4)
    b.stone("maw", hull(H.rock([(640, 510, 0.046), (700, 470, 0.044), (400, 575, 0.042), (640, 690, 0.042), (560, 730, 0.04), (740, 640, 0.036)]), 6.0), MAW, A, 6); b.stone("beasttongue", hull(H.rock([(620, 660, 0.026), (520, 690, 0.028), (400, 800, 0.022), (330, 880, 0.012), (460, 850, 0.026), (600, 740, 0.024)]), 6.0), ("#A85A30", "#8E4622", "#6C3417"), A, 7)
    n = 0
    for X, Y, dx, dy, l, r, w in ((95, 665, 0.6, 1, 0.034, 0.0115, 0.021), (190, 632, 0.15, 1, 0.03, 0.011, 0.034), (262, 600, 0.25, 1, 0.062, 0.0165, 0.044), (365, 578, -0.05, 1, 0.042, 0.0125, 0.049), (482, 545, 0.05, 1, 0.034, 0.0125, 0.054),
                                  (240, 935, -0.12, -1, 0.05, 0.0115, 0.028), (292, 935, -0.05, -1, 0.024, 0.009, 0.036), (345, 925, -0.05, -1, 0.026, 0.009, 0.042), (420, 905, -0.25, -1, 0.056, 0.0145, 0.045), (492, 850, -0.15, -1, 0.034, 0.011, 0.048), (540, 775, -0.15, -1, 0.026, 0.0095, 0.05), (598, 715, -0.25, -1, 0.034, 0.012, 0.052)):
        for s in (1, -1):
            gem(b, f"tusk{n}", H(X, Y, w * s), H.way(dx, dy, 0.04 * s), l, r, A, n, waist=0.12, sunk=0.35, n=5); n += 1
    for i, (X, Y, w, dx, dy, dw, l, r) in enumerate(((560, 215, 0.022, 0.5, -1, 0.12, 0.09, 0.026), (560, 215, -0.022, 0.5, -1, -0.12, 0.09, 0.026), (700, 225, 0.03, 0.75, -1, 0.2, 0.082, 0.024), (700, 225, -0.03, 0.75, -1, -0.2, 0.082, 0.024), (850, 610, 0.03, 1, 0.1, 0.4, 0.05, 0.018), (850, 610, -0.03, 1, 0.1, -0.4, 0.05, 0.018))):
        gem(b, f"crowngem{i}", H(X, Y, w), H.way(dx, dy, dw), l, r, A, i + 90)
    b.stone("wrist", block((-0.262, -0.01, 0.318), (0.05, 0.056, 0.046), rot=(0, 10, 0), seed=77, cham=0.36), DEEP, A, 77)


def add_crystal_head(b):
    """The second head: a dragon of glowing crystal on a neck of facets, reared from between its shoulders."""
    H = Frame((560, 620), (0.012, -0.018, 0.735), 0.000325, face=-10, nod=2); G = "head"
    def glass(name, P, seed=0, tones=FLESH, both=False):
        V, F = hull(P, 7.0); b.add("cry" + name, (V, F), None, G, tint=faced(V, F, tones, seed, wild=0.06, at=(0.35, -0.3)), fuse=False, glow=GLOW, surface="shell")
    spike = lambda name, X, Y, w, dx, dy, dw, l, r, seed, tones=GEM: gem(b, "cry" + name, H(X, Y, w), H.way(dx, dy, dw), l, r, G, seed, tones, waist=0.22)
    glass("muzzle", H.rock([(80, 555, 0.012), (108, 470, 0.018), (220, 440, 0.021), (275, 378, 0.022), (125, 652, 0.012), (195, 595, 0.025), (300, 582, 0.031), (400, 590, 0.035), (380, 470, 0.034), (250, 520, 0.03), (360, 370, 0.028)]), 1)
    glass("skull", H.rock([(275, 375, 0.02), (320, 350, 0.022), (480, 325, 0.03), (640, 350, 0.034), (700, 480, 0.036), (650, 560, 0.044), (580, 600, 0.044), (480, 570, 0.042), (380, 580, 0.036), (370, 460, 0.038), (520, 450, 0.047)]), 2)
    spike("nose", 150, 455, 0, 0.35, -1, 0, 0.046, 0.0165, 3); spike("fore0", 370, 355, 0, 0.2, -1, 0, 0.044, 0.015, 4)
    for s in (1, -1):
        glass(f"brow{s}", [H(X, Y, w * s) for X, Y, w in ((370, 465, 0.036), (400, 400, 0.036), (550, 375, 0.044), (670, 265, 0.05), (610, 405, 0.054), (500, 440, 0.055), (410, 488, 0.044), (520, 400, 0.03))], 5, GEM)
        b.add(f"cryeye{s}", hull([H(X, Y, w * s) for X, Y, w in ((425, 488, 0.0455), (488, 494, 0.05), (520, 448, 0.0505), (470, 450, 0.049), (425, 488, 0.03), (488, 494, 0.03), (520, 448, 0.03), (470, 450, 0.03))], 3.0), "#FFFBEA", G, fuse=False, glow="#FFF3D0", surface="shell")
        glass(f"cheek{s}", [H(X, Y, w * s) for X, Y, w in ((480, 560, 0.044), (590, 550, 0.05), (705, 500, 0.054), (580, 605, 0.05), (560, 520, 0.03), (600, 600, 0.03))], 6, GEM)
        # the great horns, each a shaft and a blade, the frill of spikes behind the jaw
        a, m_, t = H(600, 390, 0.03 * s), H(800, 300, 0.05 * s), H(1050, 95, 0.07 * s); d = unit(*(m_ - a)); gem(b, f"cryhorn{s}", a, d, np.linalg.norm(m_ - a) * 1.55, 0.021, G, 8, GEM, waist=0.45); gem(b, f"cryblade{s}", a + (m_ - a) * 0.72, unit(*(t - m_)), np.linalg.norm(t - m_) * 1.25, 0.0185, G, 9, GEM, waist=0.2)
        for i, (X, Y, w, dx, dy, l, r) in enumerate(((680, 520, 0.036, 1, -0.12, 0.095, 0.0175), (690, 610, 0.034, 1, 0.12, 0.08, 0.0165), (640, 700, 0.034, 1, 0.12, 0.05, 0.015), (470, 335, 0.018, 0.1, -1, 0.03, 0.012))):
            spike(f"frill{s}{i}", X, Y, w * s, dx, dy, 0.35 * s, l, r, 10 + i)
    glass("jawback", H.rock([(600, 610, 0.036), (690, 640, 0.032), (625, 750, 0.034), (480, 735, 0.034), (500, 640, 0.03), (600, 800, 0.024)]), 11); glass("jaw", H.rock([(500, 725, 0.034), (600, 800, 0.028), (420, 880, 0.028), (385, 950, 0.018), (280, 985, 0.01), (215, 945, 0.014), (198, 850, 0.017), (310, 872, 0.026), (410, 800, 0.031)]), 12)
    glass("throat", H.rock([(300, 588, 0.024), (480, 575, 0.03), (560, 700, 0.026), (420, 790, 0.024), (520, 760, 0.026), (600, 640, 0.02)]), 13, ("#D9713A", "#C25826", "#A04519"))
    k = 0
    for X, Y, w, dy, l, r in ((125, 635, 0.01, 1, 0.022, 0.0085), (235, 592, 0.024, 1, 0.034, 0.01), (375, 585, 0.031, 1, 0.024, 0.0085), (205, 870, 0.015, -1, 0.036, 0.0088), (312, 868, 0.023, -1, 0.034, 0.0095), (412, 800, 0.028, -1, 0.032, 0.0092)):
        for s in (1, -1):
            gem(b, f"cryfang{k}", H(X, Y, w * s), H.way(0.05, dy, 0.05 * s), l, r, G, k, ("#FFE3C6", "#FFC08C", "#F0914F"), waist=0.12, n=5); k += 1
    for i, (X, Y, l) in enumerate(((330, 940, 0.03), (270, 960, 0.034))):
        spike(f"chin{i}", X, Y, 0, 0.1 - 0.3 * i, 1, 0, l, 0.0125, 20 + i)
    # the neck: rings of facets from the back up to the skull, spikes down behind it
    L = spline([(0.006, 0.105, 0.5), (0.008, 0.128, 0.575), (0.01, 0.112, 0.655), (0.012, 0.06, 0.715), (0.012, 0.01, 0.74)], n=8); T = np.gradient(L, axis=0); W = [0.076, 0.066, 0.06, 0.056, 0.052, 0.049, 0.046, 0.042]; rs = np.random.RandomState(4)
    for i in range(7):
        P = []
        for j, g in ((i, 1.0), (i + 1, 1.04)):
            d = unit(*T[j]); e1, e2 = unit(*np.cross(d, (0, 1, 0.3))), None; e2 = np.cross(d, e1); P += [L[j] + (e1 * math.cos(a) + e2 * math.sin(a) * 0.92) * W[j] * g * (1 + 0.05 * rs.randn()) + d * 0.008 * rs.randn() for a in np.arange(7) * 2 * math.pi / 7 + 0.45 * i]
        glass(f"neck{i}", P, 30 + i, FLESH if i % 2 else ("#FFBE88", "#F48644", "#CC5D28"))
    for i, j in enumerate((1, 2, 3, 4, 5, 6)):
        d = unit(*T[j]); o = np.array([0, 1.0, 0.55]); o = unit(*(o - d * (o @ d))); gem(b, f"crymane{i}", L[j] + o * W[j] * 0.8, o * 0.85 - d * 0.75, 0.085 - 0.006 * i, 0.021 - 0.001 * i, G, 40 + i)
        for s in (1, -1):
            if i % 2 == 0:
                q = unit(*(o * 0.55 + np.array([0.85 * s, 0, 0]))); gem(b, f"crymaneb{i}{s}", L[j] + q * W[j] * 0.82, q * 0.8 - d * 0.7, 0.056, 0.0165, G, 50 + i)


def add_back(b):
    for i, (x, y, z, d, l, r) in enumerate(((0.085, 0.118, 0.51, (0.5, 1, 0.55), 0.1, 0.028), (-0.085, 0.118, 0.51, (-0.5, 1, 0.55), 0.1, 0.028), (0.0, 0.15, 0.47, (0, 1, 0.45), 0.085, 0.027), (0.075, 0.136, 0.425, (0.45, 1, 0.3), 0.075, 0.023), (-0.075, 0.136, 0.425, (-0.45, 1, 0.3), 0.075, 0.023), (0.0, 0.15, 0.38, (0, 1, 0.2), 0.062, 0.022), (0.08, 0.12, 0.335, (0.5, 1, 0.0), 0.064, 0.021), (-0.08, 0.12, 0.335, (-0.5, 1, 0.0), 0.064, 0.021))):
        gem(b, f"backgem{i}", (x, y, z), d, l * 1.4, r * 1.3, "body", i + 100)
    for i, (x, y, z, d, l, r) in enumerate(((0.118, -0.095, 0.345, (0.8, -0.7, 0.45), 0.07, 0.021), (0.135, -0.07, 0.325, (1, -0.4, 0.2), 0.06, 0.019), (0.1, -0.1, 0.318, (0.6, -0.9, 0.05), 0.046, 0.016), (-0.125, -0.085, 0.33, (-0.85, -0.6, 0.3), 0.062, 0.02), (-0.14, -0.05, 0.31, (-1, -0.2, 0.0), 0.05, 0.017), (0.082, -0.1, 0.56, (0.35, -0.55, 1), 0.085, 0.0255))):
        gem(b, f"sidegem{i}", (x, y, z), d, l, r, "body", i + 120)


def add_cracks(b, T, face):
    f = (0, 1, 0)
    for j, (s, tr) in enumerate(zip((1, -1), T)):
        for i, P in enumerate(([(0.07, 0.5), (0.095, 0.488), (0.108, 0.498), (0.118, 0.49)], [(0.075, 0.41), (0.1, 0.402), (0.11, 0.418), (0.122, 0.412)], [(0.11, 0.36), (0.1, 0.38), (0.112, 0.398)], [(0.1, 0.55), (0.105, 0.53), (0.095, 0.515)])):
            line_on(b.k, tr, f"crack{j}{i}", [(x * s, -0.4, z + 0.006 * (s < 0)) for x, z in P], f, 0.0036, CRACK, "body")


def regidraconis(src, out):
    k = Kit(src, coat="shell"); b = Golem(k)
    add_core(b); T, face = add_trunk(b); add_legs(b); add_shoulders(b); add_fist(b); add_jaws(b); add_crystal_head(b); add_back(b); add_cracks(b, T, face)
    parts = list(k.parts); ob = b.build(voxel=0.011, band=0.004, wband=0.03)
    # the crystal head hangs from the back, off the head's joint: it follows its nod by a share
    reweigh(b, ob, parts, ("cry",), lambda P: {"head": np.full(len(P), 0.6), "body": np.full(len(P), 0.4)})
    c, r = (0.002, 0.462), 0.0385
    spots = m.ring_on(face, c, r, 6, turn=60.0, spread_=0.006, extra=((0, 0, 1.0),)); spots = [(p + n * 0.001, n, q) for p, n, q in spots]
    k.eye_states(lambda state: lamps(k, state, spots, 0.0118, DOT, HEART, DIM, HOT, "body", c[1] - 0.012))
    k.export(out)


if __name__ == "__main__":
    regidraconis(*args())
