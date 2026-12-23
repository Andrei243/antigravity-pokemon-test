# Obsidhound (No. 6059 of our own, grown from Hisuian Arcanine) sculpted from nothing on the skeleton and clips of the
# game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/obsidhound.py -- <the export's Obsidhound.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/6059-Obsidhound.jpg) and its three views: Arcanine's horn of rock grown
# into a helmet of black glass, three horns and a mask over brow, nose and cheeks, two burning eyes in it; a lion's mane
# of dark red with fire running in it, cream at the chin and the breast; and down its back the same glass in great plates
# that lie one over the next, fire licking up between them. A heavy red beast, cream beneath, dark plates of old lava
# showing on shoulder and thigh, claws of glass, and a tail that rises in one S and goes up in smoke and embers.
# Places are read off the sheet's side view: S(X, Y, x); the head is written in its own measure, hp(x, y, z).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, spline, outward, args, sibling

g = sibling("glacirune"); ramp = g.ramp
lick = sibling("kirinine").lick
rt = sibling("raitenko")
tress = sibling("majesthound").tress
fire = sibling("simiscorch").fire
eyes5 = sibling("pharaurum").eyes5
ease = sibling("aurelias").ease

RED, REDLT, REDDK, SPOT = "#9A432E", "#B05238", "#74301F", "#5A2A26"
CREAM, CREAMDK = "#DACBB0", "#B8A486"
MANE = [(0, "#4C161A"), (0.35, "#701F20"), (0.75, "#8C2B24"), (1, "#A83A28")]
MANELT = [(0, "#5C1A1C"), (0.35, "#842822"), (0.75, "#A43828"), (1, "#C04C2E")]
FURC = [(0, CREAMDK), (0.4, CREAM), (1, "#E8DDC8")]
GLASS = ("#0C0C11", "#1B1B23", "#34343F", "#6C7088")
NOSE, INK = "#1A181C", "#100A0A"
CAM = (0.5, -0.85, 0.2)

Q = 0.0019
S = lambda X, Y, x=0.0: np.array([x, (X - 725) * Q, (640 - Y) * Q])
HC, R = S(528, 262), 0.112
hp = lambda x, y, z: HC + np.array([x, y, z], float) * R


def glass(b, name, pts, bone, mirror=False, merge=4.0, seed=0):
    """Black glass: flat faces, each its own dark, the ones that catch the light a cold grey."""
    V, F = hull(pts, merge=merge); rs = np.random.RandomState(seed + len(name)); C = np.zeros((len(V), 3)); up = unit(0.25, -0.45, 0.85)
    for f in F:
        n = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); n /= np.linalg.norm(n) + 1e-12; t = np.clip(0.3 + 0.42 * (n @ up) + rs.uniform(-0.12, 0.16), 0, 1); C[f] = ramp([t], [(0, GLASS[0]), (0.45, GLASS[1]), (0.75, GLASS[2]), (1, GLASS[3])])[0]
    b.add(name, (V, F), None, bone, tint=C, fuse=False, mirror=mirror, surface="metal")


def blade(p, d, L, w, t, face, curl=0.0, tip=0.05):
    """The corners of a plate of glass: a foot, a broad shoulder, a point; a ridge down the face it shows."""
    p, d = np.array(p, float), unit(*d); n = np.array(face, float); n = unit(*(n - d * (n @ d))); x = np.cross(d, n); P = []
    for f, k, h in ((-0.12, 0.72, 0.7), (0.16, 0.98, 1.0), (0.42, 1.0, 1.0), (0.7, 0.68, 0.75), (0.9, 0.3, 0.45), (1.0, tip, 0.12)):
        c = p + d * L * f + n * curl * L * f * f; P += [c + x * w * k, c - x * w * k, c + n * t * h + x * w * k * 0.25, c + n * t * h - x * w * k * 0.3, c - n * t * 0.6 * h]
    return P


# ---- the beast ----------------------------------------------------------------------------------------------------------------
def add_body(b):
    b.add("chest", ell(S(640, 412), (0.132, 0.14, 0.155)), RED, "body")
    b.add("middle", ell(S(738, 412), (0.112, 0.15, 0.108)), RED, "body")
    b.add("croup", ell(S(832, 418), (0.118, 0.115, 0.122)), RED, "body")
    b.add("breast", ell(S(592, 430), (0.105, 0.085, 0.13), rot=(16, 0, 0)), RED, "body")
    b.add("neck", tube([S(640, 380), S(590, 320), S(548, 280)], [0.125, 0.118, 0.098]), RED, "head")
    # forelegs: heavy, set wide, a little bent, on great paws
    rt.beast_leg(b, "fore", "leg{s}", RED, (S(632, 425, 0.096), (0.082, 0.098, 0.13)), (0, 0, 0), [S(634, 440, 0.106), S(640, 510, 0.114), S(620, 565, 0.118), S(610, 592, 0.12)], [0.082, 0.07, 0.06, 0.062])
    rt.beast_leg(b, "hind", "hind{s}", RED, (S(842, 442, 0.092), (0.082, 0.115, 0.14)), (-14, 0, 0), [S(836, 460, 0.1), S(852, 508, 0.108), S(884, 545, 0.112), S(880, 585, 0.114), S(872, 604, 0.115)], [0.092, 0.074, 0.05, 0.048, 0.05])
    rt.beast_paw(b, "forepaw", "leg{s}", RED, "#17171D", S(598, 640, 0.122), (0.088, 0.105, 0.052), toes=4, claws=0)
    rt.beast_paw(b, "hindpaw", "hind{s}", RED, "#17171D", S(856, 640, 0.118), (0.075, 0.09, 0.044), toes=4, claws=0)
    Y = lambda X: (X - 725) * Q; Z = lambda y: (640 - y) * Q
    # cream under the belly, down the backs of the legs and between them, on the breast
    def cream(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; w = 0.006 * np.sin(y * 150) + 0.004 * np.sin(y * 330 + 1)
        mid1 = np.interp(z, [Z(604), Z(565), Z(510), Z(440)], [Y(608), Y(620), Y(640), Y(640)]); mid2 = np.interp(z, [Z(610), Z(585), Z(545), Z(508), Z(480)], [Y(872), Y(880), Y(884), Y(858), Y(850)])
        back1 = inside(mid1 + 0.034 - y + 0.004 * np.sin(z * 95), 0.008) * (y < 0.0) * inside(z - 0.37, 0.012)
        back2 = inside(mid2 + 0.026 - y + 0.004 * np.sin(z * 90), 0.008) * (y > 0.1) * inside(z - 0.25, 0.012)
        inner = inside(x - 0.074, 0.006) * inside(z - 0.33, 0.02)
        front = inside(np.hypot(P[:, 0] / 0.1, (z - 0.37) / 0.13) - 1, 0.06) * (y < Y(600))
        return np.maximum.reduce([back1, back2, inner, front])
    b.paint(cream, CREAM, on=["chest", "croup", "breast", "fore", "hind"])
    b.paint(lambda P: inside(P[:, 2] - (0.352 + 0.006 * np.sin(P[:, 1] * 150)), 0.008) * inside(np.abs(P[:, 0]) - 0.088, 0.008), CREAM, on=["chest", "middle", "croup", "breast"])
    # old lava on shoulder, foreleg and thigh: paint, seen from the side
    for X, y_, a, c, t in ((634, 430, 20, 14, -25), (664, 416, 15, 13, 10), (642, 512, 18, 16, -30), (640, 544, 15, 14, -10), (824, 428, 17, 20, 5), (854, 414, 12, 15, -10), (826, 468, 15, 15, 0), (854, 456, 14, 20, 0)):
        def spot(P, X=X, y_=y_, a=a, c=c, t=math.radians(t)):
            u, v = P[:, 1] / Q + 725 - X, 640 - P[:, 2] / Q - y_; p, q = u * math.cos(t) + v * math.sin(t), v * math.cos(t) - u * math.sin(t)
            return 0.9 * inside(((np.abs(p) / a) ** 2.6 + (np.abs(q) / c) ** 2.6) ** (1 / 2.6) - 1, 0.3) * (np.abs(P[:, 0]) > 0.07)
        b.paint(spot, SPOT, on=["chest", "middle", "croup", "fore", "hind"])


def add_claws(b):
    for tag, c, (rx, ry, rz), k, bone in (("f", S(598, 640, 0.122), (0.088, 0.105, 0.052), 1.0, "leg{s}"), ("h", S(856, 640, 0.118), (0.075, 0.09, 0.044), 0.8, "hind{s}")):
        for i in range(4):
            q = (i - 1.5) / 2; t = c + np.array([q * rx * 0.98, -ry * (0.78 - 0.34 * q * q), rz * 0.8]); d = unit(q * 0.4, -1, 0); p = t + d * ry * 0.3; L = 0.075 * k; r = 0.0175 * k
            P = [p - d * L * 0.2, p + d * L * 0.25 + (0, 0, L * 0.12), p + d * L * 0.62 - (0, 0, L * 0.05), p + d * L * 0.78 - (0, 0, min(L * 0.5, p[2] - 0.004))]
            V, F = lick(P, np.array([r, r * 1.05, r * 0.7, 0.0015]), (1, 0, 0), 0.85); n = np.clip((V[:, 2] - V[:, 2].min()) / np.ptp(V[:, 2]), 0, 1)
            b.add(f"claw{tag}{i}", (V, F), None, bone, tint=ramp(n, [(0, GLASS[0]), (0.6, GLASS[1]), (0.9, GLASS[2]), (1, "#565A6C")]), fuse=False, mirror=True, surface="metal")


# ---- the head -------------------------------------------------------------------------------------------------------------------
def add_head(b):
    A = lambda n, s, c, **kw: b.add(n, s, c, "head", **kw); E = lambda c, r, **kw: ell(hp(*c), np.array(r) * R, **kw)
    A("skull", E((0, 0, 0.0), (0.92, 0.9, 0.86)), RED)
    A("cheekf", E((0.46, -0.3, -0.24), (0.46, 0.5, 0.46)), RED, mirror=True)
    A("snout", tube([hp(0, -0.55, -0.1), hp(0, -1.0, -0.2), hp(0, -1.34, -0.28)], np.array([0.56, 0.5, 0.42]) * R, seg=18), REDLT)
    A("lipf", E((0.24, -1.2, -0.42), (0.3, 0.36, 0.24)), REDLT, mirror=True)
    A("chin", E((0, -1.0, -0.66), (0.36, 0.42, 0.24)), CREAM)
    b.paint(lambda P: inside((P[:, 2] - HC[2]) / R + 0.56, 0.03) * inside(P[:, 1] - HC[1] + 0.3 * R, 0.02), CREAM, on=["cheekf", "skull", "chin"])
    A("nose", hull([hp(*p) for p in ((-0.26, -1.62, -0.06), (0.26, -1.62, -0.06), (0, -1.86, -0.3), (-0.16, -1.5, 0.06), (0.16, -1.5, 0.06), (-0.22, -1.78, -0.16), (0.22, -1.78, -0.16), (0, -1.5, -0.36))], merge=1), NOSE, fuse=False, surface="shell")


def add_mouth(b):
    tree = b.skin(0.0095, 3)
    for s in (1, -1):
        P = []
        for x, z in ((0.0, -0.5), (0.13, -0.535), (0.3, -0.565), (0.46, -0.6), (0.6, -0.68)):
            d = unit(x * s * 1.1, -1, 0); o = hp(0, -0.8, z); h = tree.ray_cast(Vector(o + d * R * 2), Vector(-d)); P.append(np.array(h[0]) + d * 0.001)
        b.add(f"mouth{s}", outward(tube(P, [0.004, 0.005, 0.005, 0.0045, 0.0012], seg=6, per=4)), INK, "head", fuse=False)
    b.add("philtrum", outward(tube([hp(0, -1.8, -0.36), hp(0, -1.77, -0.5)], [0.005, 0.005], seg=6, per=2)), INK, "head", fuse=False)


def add_helm(b):
    """The helmet: every plate a hull; brow and cheek leave the eye's place clear between them."""
    G = lambda n, P, m=False, seed=0: glass(b, n, [hp(*p) for p in P], "head", m, seed=seed)
    G("bridge", [(-0.22, -0.88, 0.5), (0.22, -0.88, 0.5), (-0.36, -1.05, 0.16), (0.36, -1.05, 0.16), (-0.33, -1.46, -0.06), (0.33, -1.46, -0.06), (-0.2, -1.62, 0.04), (0.2, -1.62, 0.04), (0, -1.2, 0.46), (0, -1.74, 0.0), (0, -1.55, 0.2), (0, -0.7, 0.3)])
    G("horn", [(-0.4, -0.78, 0.42), (0.4, -0.78, 0.42), (0, -1.1, 0.4), (-0.36, -0.3, 0.8), (0.36, -0.3, 0.8), (0.0, -0.98, 0.95), (-0.3, -0.72, 1.05), (0.3, -0.72, 1.05), (-0.12, -0.6, 1.65), (0.12, -0.6, 1.65), (0, -0.3, 1.2), (0.0, -0.36, 2.2)], seed=3)
    G("brow", [(0.1, -1.18, 0.16), (0.16, -1.1, 0.46), (0.5, -1.1, 0.29), (0.86, -0.82, 0.42), (1.06, -0.4, 0.52), (0.5, -0.8, 0.72), (0.9, -0.42, 0.86), (0.3, -0.7, 0.4), (0.7, -0.5, 0.4)], True, 5)
    G("sidehorn", [(0.66, -0.74, 0.55), (1.02, -0.4, 0.5), (0.98, -0.1, 0.56), (0.62, -0.3, 0.75), (0.8, -0.6, 0.9), (1.08, -0.2, 0.95), (0.86, -0.1, 1.05), (1.0, 0.02, 1.5)], True, 7)
    G("midhorn", [(0.3, -0.82, 0.55), (0.62, -0.62, 0.6), (0.3, -0.45, 0.75), (0.6, -0.35, 0.78), (0.4, -0.72, 0.95), (0.58, -0.5, 0.98), (0.5, -0.32, 1.38)], True, 9)
    G("cheekplate", [(0.56, -0.96, -0.1), (0.84, -0.72, 0.06), (1.12, -0.2, 0.22), (1.3, 0.12, 0.16), (1.02, -0.2, -0.12), (0.94, -0.36, -0.46), (0.74, -0.58, -0.78), (0.6, -0.78, -0.5), (0.5, -0.7, -0.2), (0.86, -0.7, -0.24), (0.9, -0.1, 0.0)], True, 11)
    # one tongue of fire in the glass of the brow
    fire(b, "mark", [hp(0, -1.12, 0.52), hp(0.0, -1.06, 0.68), hp(0.02, -1.0, 0.9)], [0.0075, 0.0095, 0.001], "head", face=(0, -1, 0.2), flat=0.6)
    for s, t in ((1, "R"), (-1, "L")):
        o = lambda P: [hp(x * s, y, z) for x, y, z in P]
        b.add("ear" + t, hull(o([(0.72, 0.18, 0.4), (0.98, 0.38, 0.2), (0.8, 0.52, 0.4), (1.16, 0.3, 0.62), (0.86, 0.14, 0.86), (1.12, 0.36, 1.12), (0.96, 0.5, 0.8)]), merge=1), RED, "ear" + t, fuse=False, surface="fur")
        b.add("earin" + t, hull(o([(0.8, 0.12, 0.44), (0.98, 0.26, 0.32), (1.12, 0.24, 0.62), (0.9, 0.1, 0.8), (1.09, 0.28, 1.0), (0.94, 0.3, 0.6)]), merge=1), CREAM, "ear" + t, fuse=False, surface="fur")


EYE = [(-1.0, -0.6), (-0.5, -0.05), (0.05, 0.32), (0.6, 0.62), (1.0, 0.78), (0.95, 0.1), (0.5, -0.45), (0.0, -0.72), (-0.6, -0.8)]


def look(u, v):
    return ramp(np.clip(np.hypot(u / 0.95, (v + 0.04) / 0.8), 0, 1), [(0, "#FFF0A0"), (0.45, "#FFC83C"), (1, "#F07A18")])


# ---- the mane --------------------------------------------------------------------------------------------------------------------
FLAME = [(0, "#FFC850"), (0.35, "#FB9A34"), (0.75, "#EE6424"), (1, "#D2401C")]


def small(b, name, P, R, bone, face):
    """A thin tongue of fire that lies on fur, of few points."""
    L = spline(P, n=13); t = np.linspace(0, 1, 13); V, F = tube(L, np.interp(t, np.linspace(0, 1, len(R)), R), seg=7, per=1); c = unit(*face); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); V = V - np.outer(((V - L[j]) @ c) * 0.45, c)
    b.add(name, outward((V, F)), None, bone, tint=ramp(t[j], FLAME), fuse=False, glow="#FF9A3A", surface="skin")


def add_mane(b):
    """Broad combed locks in four rows that leave the face and stream back and down; cream at the cheeks, chin and breast."""
    b.add("manecore", ell(S(584, 262), (0.168, 0.112, 0.196)), "#6A1E20", "head")
    b.add("manelow", ell(S(572, 372), (0.128, 0.085, 0.135), rot=(14, 0, 0)), "#6A1E20", "body")
    rs = np.random.RandomState(6059); n = [0]

    def lock(p, d, L, w, bone, st, face, lift=0.25, droop=0.0, th=0.3):
        p, d, f = np.array(p, float), unit(*d), unit(*face); k = n[0]; n[0] += 1
        P = [p - d * L * 0.12, p + d * L * 0.28 + f * L * 0.05, p + d * L * 0.6 + f * L * 0.04 - (0, 0, L * droop * 0.4), p + d * L * 0.86 + f * L * lift * 0.35 - (0, 0, L * droop * 0.7), p + d * L * 1.04 + f * L * lift - (0, 0, L * droop * 0.6)]
        tress(b, f"mane{k}", P, [w * 0.55, w, w * 0.92, w * 0.5, 0], [w * th * 0.7, w * th, w * th, w * th * 0.6, 0], bone, stops=st, ridges=3, face=f, n=11, m=12, seed=1.3 * k, deep=0.14)
    C = lambda th, y, r: np.array([math.sin(th) * r * 0.98, y, 0.715 + math.cos(th) * r * 1.02])
    for row, (y, r, L, w, m, a1) in enumerate(((-0.36, 0.118, 0.19, 0.043, 8, 118), (-0.305, 0.16, 0.185, 0.05, 8, 128), (-0.25, 0.162, 0.165, 0.054, 7, 128), (-0.215, 0.14, 0.17, 0.06, 5, 122), (-0.175, 0.092, 0.17, 0.062, 4, 122), (-0.155, 0.04, 0.16, 0.058, 2, 110))):
        for i in range(m):
            for s in (1, -1):
                q = (i + 0.5 * (row % 2)) / (m - 0.5)
                if q == 0 and s < 0:
                    continue
                th = math.radians(a1 * q) * s; p = C(th, y, r); rad = unit(math.sin(th), 0, math.cos(th)); d = rad * (0.6, 0.42, 0.3, 0.22, 0.2, 0.15)[row] + np.array([0, 1.0, -0.12 * max(row - 1, 0)]) + np.array([0, 0, -0.75]) * q ** 2.5
                lock(p, d, L * rs.uniform(0.88, 1.15), w, "head", MANELT if rs.rand() < 0.36 else MANE, rad + np.array([0, -0.2, 0.1]), lift=rs.uniform(0.1, 0.24))
    # down the sides of the neck and over the breast, to a point
    for i, (x, X, Y, d, L, w) in enumerate(((0.12, 548, 330, (0.35, 0.35, -1), 0.2, 0.048), (0.14, 570, 335, (0.25, 0.35, -1), 0.18, 0.048), (0.14, 590, 325, (0.2, 0.6, -1), 0.15, 0.046), (0.085, 530, 335, (0.12, 0.1, -1), 0.22, 0.048), (0.115, 552, 375, (0.05, 0.2, -1), 0.17, 0.046), (0.06, 528, 372, (-0.05, 0.12, -1), 0.17, 0.046), (0.13, 585, 385, (0.1, 0.45, -1), 0.15, 0.044))):
        for s in (1, -1):
            lock(S(X, Y, x * s), (d[0] * s, d[1], d[2]), L, w, "body", MANELT if i % 3 == 0 else MANE, (0.8 * s, -0.7, 0.1), lift=0.08)
    lock(S(526, 395), (0, 0.12, -1), 0.14, 0.05, "body", MANE, (0, -1, 0.1), lift=0.05)
    # cream: the ruff behind the cheeks, the beard, the bib
    for i, (x, y, z, d, L, w) in enumerate(((0.95, 0.12, 0.05, (0.9, 0.55, 0.15), 0.085, 0.03), (0.92, 0.05, -0.28, (0.9, 0.45, -0.35), 0.1, 0.034), (0.8, -0.1, -0.56, (0.65, 0.3, -0.8), 0.105, 0.034), (0.58, -0.3, -0.76, (0.35, 0.15, -1), 0.105, 0.034), (0.3, -0.72, -0.8, (0.12, 0.05, -1), 0.09, 0.03))):
        for s in (1, -1):
            lock(hp(x * s, y, z), (d[0] * s, d[1], d[2]), L, w, "head", FURC, (0.6 * s, -0.8, 0.1), lift=0.1, th=0.34)
    lock(hp(0, -1.05, -0.8), (0, 0.15, -1), 0.1, 0.034, "head", FURC, (0, -1, 0), lift=0.06, th=0.4)
    for i, (x, Y, L) in enumerate(((0.0, 332, 0.16), (0.042, 326, 0.13), (-0.042, 326, 0.13))):
        lock(np.array([x, -0.415 + abs(x) * 0.4, (640 - Y) * Q]), (x * -1.5, 0.2, -1), L, 0.034, "head", FURC, (x * 5, -1, 0.1), lift=0.04, th=0.34)
    # the fire that runs in it
    for i, (x, X, Y, P, w) in enumerate(((0.168, 545, 372, [(0, 0), (20, -28), (18, -58), (40, -92)], 0.017), (0.165, 552, 350, [(0, 0), (-14, -6), (-22, 14), (-26, 34)], 0.012), (0.195, 598, 252, [(0, 0), (18, 4), (40, -6), (58, -14)], 0.011), (0.17, 588, 208, [(0, 0), (14, -10), (32, -14), (46, -8)], 0.011), (0.115, 578, 165, [(0, 0), (14, -8), (30, -8), (44, -2)], 0.011), (0.19, 604, 300, [(0, 0), (10, -14), (8, -28), (16, -42)], 0.01))):
        for s in (1, -1):
            if s < 0 and i in (3, 5):
                continue
            small(b, f"vein{i}{s}", [S(X + u, Y + v, (x + 0.004 - 0.00012 * u) * s) for u, v in P], [w * 0.5, w, w * 0.75, 0.001], "head" if i > 1 else "body", (s, -0.45, 0.1))


# ---- the plates of its back ------------------------------------------------------------------------------------------------------
def add_plates(b):
    """The spine's great plates, the largest at the withers, each lying back over the next, with smaller ones down either side."""
    W = ((662, 336, 772, 190, 0.086, 0.052), (698, 348, 818, 234, 0.086, 0.05), (732, 357, 850, 276, 0.082, 0.044), (764, 366, 872, 322, 0.072, 0.036), (798, 370, 896, 345, 0.06, 0.03), (828, 374, 908, 364, 0.046, 0.024))
    for i, (X0, Y0, X1, Y1, w, t) in enumerate(W):
        p, e = S(X0, Y0), S(X1, Y1); d = e - p; L = np.linalg.norm(d) * 1.16; w, t = w * 1.2, t * 1.15; lean = 0.055 if i % 2 else -0.035
        glass(b, f"plate{i}", blade(p, d + np.array([lean, 0, 0]) * (1.3 if i % 2 else 1), L, w, t, (0, -0.55, 1), curl=-0.04), "body", seed=20 + i)
    for i, (X0, Y0, X1, Y1, x, w, t) in enumerate(((676, 352, 744, 300, 0.088, 0.054, 0.034), (716, 362, 788, 322, 0.092, 0.054, 0.032), (754, 370, 826, 340, 0.088, 0.05, 0.03), (792, 376, 860, 354, 0.078, 0.042, 0.026), (826, 382, 884, 368, 0.062, 0.034, 0.022))):
        p, e = S(X0, Y0, x + 0.004), S(X1, Y1 - 16, x + 0.088); d = e - p; glass(b, f"wing{i}", blade(p, d, np.linalg.norm(d) * 1.12, w * 1.2, t * 1.2, (0.75, -0.3, 0.8), curl=-0.05), "body", True, seed=40 + i)
    # the shoulder's
    for i, (X0, Y0, X1, Y1, x, w, t) in enumerate(((622, 366, 688, 296, 0.142, 0.046, 0.034), (634, 402, 712, 330, 0.15, 0.054, 0.038), (664, 408, 728, 366, 0.138, 0.042, 0.03), (612, 424, 640, 372, 0.15, 0.028, 0.024))):
        p, e = S(X0, Y0, x), S(X1, Y1, x + 0.045); d = e - p; glass(b, f"shoulder{i}", blade(p, d, np.linalg.norm(d), w, t, (1, -0.25, 0.3), curl=-0.04), "body", True, seed=60 + i)
    tree = b.skin(0.0095, 3)
    for i, (X, Y, a, c) in enumerate(((742, 388, 15, 9), (806, 384, 8, 7))):
        y, z = S(X, Y)[1:]; h = tree.ray_cast(Vector((0.5, y, z)), Vector((-1, 0, 0))); p = np.array(h[0]); n = np.array(h[1]); u = unit(*np.cross(n, (0, 0.35, 1))); v = np.cross(n, u)
        glass(b, f"chip{i}", [p + u * a * Q * k * math.cos(t) + v * c * Q * k * math.sin(t) + n * h_ for k, h_ in ((1.0, -0.004), (0.9, 0.007), (0.5, 0.012)) for t in np.linspace(0, 2 * math.pi, 7)[:-1]], "body", True, seed=80 + i)
    # fire between them
    for i, (X, Y, x, P, w) in enumerate(((708, 322, 0.045, [(0, 0), (10, -36), (34, -62), (36, -98), (62, -118)], 0.021), (748, 330, -0.03, [(0, 0), (22, -30), (24, -60), (50, -86)], 0.018), (770, 338, 0.06, [(0, 0), (16, -28), (30, -44), (34, -76)], 0.0185), (806, 346, 0.0, [(0, 0), (16, -22), (18, -44), (36, -62)], 0.0155), (712, 318, 0.165, [(0, 0), (8, -26), (28, -42), (32, -72)], 0.0175), (758, 330, 0.162, [(0, 0), (10, -22), (28, -36), (34, -62)], 0.0165), (724, 338, -0.105, [(0, 0), (8, -22), (26, -34), (32, -58)], 0.0155))):
        fire(b, f"lick{i}", [S(X + u, Y + v, x + 0.0006 * u) for u, v in P], ([w * 0.8, w, w * 0.8, w * 0.45, 0.001] if len(P) == 5 else [w * 0.8, w, w * 0.65, 0.001]), "body", face=(0.8, -0.55, 0.2), flat=0.55, hot=0.02)


# ---- the tail ------------------------------------------------------------------------------------------------------------------------
def add_tail(b):
    """One great lock that sweeps out and climbs in an S: cream beneath, red, then brown smoke with fire in it."""
    T = lambda r, z, o=0.0: np.array([0.0, 0.27, 0]) + unit(0.62, 0.78, 0) * r + unit(0.52, -0.85, 0) * o + np.array([0, 0, z]); face = (0.55, -0.82, 0.12)
    L = [(0.0, 0.5), (0.08, 0.425), (0.19, 0.42), (0.265, 0.51), (0.225, 0.63), (0.17, 0.735), (0.2, 0.85), (0.265, 0.93), (0.25, 1.0)]
    ST = [(0, RED), (0.3, RED), (0.42, "#8A3C28"), (0.58, "#5C3024"), (0.8, "#42281F"), (1, "#33211C")]
    tress(b, "tail", [T(*p) for p in L], [0.05, 0.072, 0.092, 0.1, 0.1, 0.088, 0.068, 0.04, 0], [0.045, 0.055, 0.062, 0.062, 0.06, 0.052, 0.04, 0.022, 0], "tail", stops=ST, ridges=5, face=face, n=40, m=26, seed=2.0, deep=0.12)
    # locks that leave it: cream along the lower bend, red and smoke higher up
    for i, (P, w, st) in enumerate((([(0.03, 0.43), (0.1, 0.365), (0.19, 0.345), (0.28, 0.385), (0.33, 0.46)], 0.05, FURC), ([(0.1, 0.4), (0.2, 0.375), (0.29, 0.43), (0.33, 0.53)], 0.044, FURC), ([(0.02, 0.45), (0.07, 0.37), (0.14, 0.325), (0.22, 0.33)], 0.04, FURC),
                                     ([(0.24, 0.46), (0.31, 0.52), (0.33, 0.6), (0.35, 0.68)], 0.046, [(0, RED), (0.6, "#8A3C28"), (1, "#6A3224")]), ([(0.24, 0.58), (0.29, 0.66), (0.27, 0.74), (0.3, 0.8)], 0.042, [(0, "#74382A"), (1, "#4A2C22")]), ([(0.16, 0.62), (0.1, 0.7), (0.1, 0.79), (0.075, 0.85)], 0.042, [(0, "#6A3426"), (1, "#3C261F")]), ([(0.17, 0.74), (0.13, 0.83), (0.16, 0.92), (0.15, 0.97)], 0.034, [(0, "#4C2C22"), (1, "#33211C")]))):
        for o in ((0.022,) if i > 2 else (0.02, -0.02)):
            tress(b, f"tail{i}{o}", [T(r, z, o) for r, z in P], ([w * 0.5, w, w, w * 0.6, 0] if len(P) == 5 else [w * 0.5, w, w * 0.75, 0]), ([w * 0.35, w * 0.6, w * 0.6, w * 0.35, 0] if len(P) == 5 else [w * 0.35, w * 0.7, w * 0.5, 0]), "tail", stops=st, ridges=3, face=face, n=14, m=12, seed=0.9 * i, deep=0.13)
    for i, (P, w) in enumerate((([(0.2, 0.48), (0.225, 0.55), (0.2, 0.62), (0.215, 0.7)], 0.014), ([(0.24, 0.6), (0.215, 0.66), (0.19, 0.7), (0.2, 0.78)], 0.012), ([(0.175, 0.76), (0.19, 0.82), (0.215, 0.86), (0.225, 0.93)], 0.011), ([(0.145, 0.56), (0.17, 0.6), (0.155, 0.66), (0.17, 0.72)], 0.011), ([(0.27, 0.45), (0.29, 0.51), (0.27, 0.57), (0.285, 0.63)], 0.0115))):
        for o in (1, -1):
            small(b, f"ember{i}{o}", [T(r, z, 0.053 * o) for r, z in P], [w * 0.45, w * 0.9, w * 0.6, 0.001], "tail", np.array(face) * o)


def obsidhound(src, out):
    k = Kit(src, coat="fur"); b = g.Bird(k)
    add_body(b); add_head(b); add_mouth(b); add_claws(b); add_plates(b); add_mane(b); add_helm(b); add_tail(b)
    ob = b.build(voxel=0.0108, smooth=3, band=0.005, wband=0.035); ease(ob, {"ear": 0.35})
    n = unit(0.42, -0.9, 0.06); p = hp(0.4, -0.86, 0.12)
    eyes5(b, k.name, [(p * (s, 1, 1), n * (s, 1, 1)) for s in (1, -1)], (0.032, 0.025), EYE, look, "#94412D", "#FFB040", rim=INK, rimwide=1.22, glass=look, glow=(0.46, 0.25, 0.03), cut=(0.12, 0.5), shut=1.0, gfine=0.3, lw=0.2)
    k.export(out)


if __name__ == "__main__":
    obsidhound(*args())
