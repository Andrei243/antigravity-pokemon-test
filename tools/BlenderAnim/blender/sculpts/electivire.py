# Electivire (No. 466) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/electivire.py -- <the export's Electivire.glb> <out.glb>
# From its two pictures: a yeti of yellow fur, wider at the arms than it is tall. A domed head set low before the shoulders,
# a black mask right round it with two orange eyes, a yellow nose let down into it, a grin of square teeth, two balls on
# stalks; a mane that falls from the mask in broad points over shoulders and breast; a barrel of a body with one black
# stripe down it and a torn black field at each side; forearms as thick as its thighs, black fingers, the left hand held
# out open; bowed legs with black rings, shaggy cuffs and white claws; and two black cables that rise from its back.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, blade, inside, smoothstep, unit, tri, srgb, spline, outward, args, sibling

g = sibling("glacirune"); ramp = g.ramp
eyes5 = sibling("pharaurum").eyes5; poly = sibling("voltcourser").poly; ease = sibling("aurelias").ease

YELLOW, YELLOWDK, YELLOWLT = "#E0B92C", "#B88F1E", "#EBCB4C"
BLACK, BLACKLT, WHITE, INK = "#34393D", "#4A5156", "#D9DADB", "#151517"
ORANGE, RED = "#EE6A22", "#D9482A"


def field(O, edge=0.003, front=0.0):
    """A field of colour as it is seen from straight ahead: its outline in x and height, on what faces forward of front."""
    m = poly(O, lambda x, z: (x, z), edge)
    return lambda P: m(np.stack([P[:, 1], P[:, 0], P[:, 2]], 1)) * (P[:, 1] < front)


def ring(p, d, half, jag=0.0, n=7, edge=0.003, reach=0.2):
    """A band of colour square to a limb: p a place on its line, d the way the limb runs."""
    p, d = np.array(p, float), unit(*d); a = unit(*np.cross(d, (0.3, 0.2, 1.0))); c = np.cross(d, a)
    def m(P):
        q = P - p; t = q @ d; w = half + (jag * tri(np.arctan2(q @ a, q @ c) / (2 * math.pi) * n) if jag else 0)
        return inside(np.abs(t) - w, edge) * inside(np.linalg.norm(q - np.outer(t, d), axis=1) - reach, 0.01)
    return m


def claw(b, name, bone, p, d, L, r, stops=((0, "#B9BCC0"), (0.4, WHITE), (1, "#E6E7E8")), droop=0.2, mirror=False, seg=10):
    """A claw: round at its root, bent down to a point."""
    p, d = np.array(p, float), unit(*d); z = np.array([0, 0, 1.0])
    V, F = outward(tube([p - d * L * 0.3, p + d * L * 0.25 + z * L * 0.04, p + d * L * 0.65, p + d * L - z * L * droop], [r, r, r * 0.68, 0.0015], seg=seg, per=4)); t = np.clip((V - p) @ d / L, 0, 1)
    b.add(name, (V, F), None, bone, tint=ramp(t, list(stops)), fuse=False, mirror=mirror, surface="shell")


HC, HR = np.array([0, -0.155, 0.605]), np.array([0.182, 0.157, 0.136])


def add_body(b):
    A = lambda n, s, c=YELLOW, bone="body", **kw: b.add(n, s, c, bone, **kw)
    A("belly", ell((0, 0.0, 0.33), (0.186, 0.158, 0.145)))
    A("breast", ell((0, 0.01, 0.45), (0.19, 0.15, 0.14)))
    A("hump", ell((0, 0.05, 0.52), (0.185, 0.125, 0.105)))
    for s, tag, y in ((1, "R", 0.01), (-1, "L", -0.03)):
        P = [(0.105 * s, y, 0.26), (0.158 * s, y - 0.025, 0.2), (0.178 * s, y - 0.018, 0.13), (0.186 * s, y - 0.01, 0.07)]
        A("leg" + tag, tube(P, [0.088, 0.083, 0.075, 0.074], seg=20), bone="leg" + tag)
        A("foot" + tag, ell((0.2 * s, y - 0.052, 0.036), (0.083, 0.108, 0.045)), BLACK, "leg" + tag)
        # the shaggy cuff over the foot
        for i in range(11):
            a = 2 * math.pi * i / 11 + 0.2; d = np.array([math.cos(a), math.sin(a), 0]); p = np.array([0.188 * s, y - 0.014, 0.088]) + d * 0.06
            A(f"cuff{tag}{i}", tube([p, p + d * 0.022 - (0, 0, 0.018), p + d * 0.036 - (0, 0, 0.048)], [0.027, 0.02, 0.003], seg=10), bone="leg" + tag)
        d = unit(0.02 * s, 0.008, -0.07); b.paint(ring((0.18 * s, y - 0.016, 0.13), d, 0.02, reach=0.11), BLACK, on=["leg" + tag])
        b.paint(lambda P, s=s, y=y: ring((0.126 * s, y - 0.02, 0.222), (0.62 * s, -0.12, -0.75), 0.0165, reach=0.12)(P) * (P[:, 1] < y + 0.02) * inside(0.108 - P[:, 0] * s, 0.004), BLACK, on=["leg" + tag])
        for i, q in enumerate((-0.05, 0.0, 0.05)):
            claw(b, f"toe{tag}{i}", "leg" + tag, (0.202 * s + q, y - 0.135 + abs(q) * 0.45, 0.033), (q * 5 + 0.1 * s, -1, -0.05), 0.07, 0.0235)
    # the stripe down the middle and the torn fields at its sides
    b.paint(field([(-0.034, 0.52), (0.034, 0.52), (0.04, 0.35), (0.04, 0.17), (-0.04, 0.17), (-0.04, 0.35)], front=-0.02), BLACK, on=["belly", "breast"])
    for s in (1, -1):
        O = [(0.225, 0.52), (0.082, 0.52), (0.098, 0.44), (0.06, 0.382), (0.108, 0.385), (0.082, 0.332), (0.118, 0.342), (0.128, 0.318), (0.148, 0.338), (0.165, 0.32), (0.225, 0.36)]
        b.paint(field([(x * s, z) for x, z in O], front=0.03), BLACK, on=["belly", "breast"])
    # two bars across its back
    for z, w, h in ((0.44, 0.13, 0.021), (0.35, 0.11, 0.019)):
        b.paint(lambda P, z=z, w=w, h=h: inside(np.abs(P[:, 2] - z - 0.12 * np.abs(P[:, 0])) - h * np.clip(1 - np.abs(P[:, 0]) / w, 0, 1) ** 0.6, 0.003) * (P[:, 1] > 0.05), BLACK, on=["belly", "breast", "hump"])


def add_head(b):
    A = lambda n, s, c=YELLOW, bone="head", **kw: b.add(n, s, c, bone, **kw)
    A("skull", ell(HC, HR))
    A("jaw", ell(HC + (0, -0.03, -0.06), (0.128, 0.115, 0.07)))
    A("nose", ell(HC + (0, -0.147, -0.043), (0.031, 0.024, 0.026)))
    # the mask right round it: lower in front, a notch let down for the nose
    def mask(P):
        x, y, z = P[:, 0], P[:, 1] - HC[1], P[:, 2] - HC[2]; a = np.arctan2(np.abs(x), -y); f = np.cos(np.clip(a, 0, math.pi))
        mid = 0.028 - 0.058 * f; top = 0.034 - 0.008 * np.clip(1 - a / 0.5, 0, 1); low = 0.036
        k = inside(z - mid - top, 0.0042) * inside(mid - low - z, 0.0042)
        return k * (1 - inside(np.abs(x) - 0.02 - 0.55 * np.clip(-0.012 - z, 0, 0.02) + 0.35 * np.clip(-0.045 - z, 0, 1), 0.003) * inside(z + 0.022 - 0.0, 0.003) * (y < 0)) * inside(np.linalg.norm((P - HC) / (HR * 1.12), axis=1) - 1, 0.03)
    b.paint(mask, BLACK, on=["skull", "jaw", "nose"])
    b.k.decal(HC + (0, -0.135, 0.066), unit(0, -1, 0.5), (0.0205, 0.0205), BLACK, eps=0.003, rings=5, segs=40)
    for s, tag in ((1, "R"), (-1, "L")):
        A("stalk" + tag, tube([HC + (0.076 * s, 0.01, 0.108), HC + (0.096 * s, 0.002, 0.15), HC + (0.112 * s, 0.0, 0.17)], [0.021, 0.015, 0.015]))
        A("ball" + tag, ell(HC + (0.122 * s, 0.0, 0.184), (0.0365, 0.0365, 0.0365), sub=3), fuse=False, surface="fur")
        A("nostril" + tag, ell(HC + (0.0095 * s, -0.1695, -0.038), (0.0028, 0.0024, 0.0032), sub=2), INK, fuse=False)
    # the mane: broad points that hang from the mask's edge, one mass with the head
    rows = ((0.15, -0.012, [(98, 0.03, 0.15), (116, 0.03, 0.165), (136, 0.03, 0.15), (158, 0.03, 0.13), (180, 0.03, 0.12)], 0.55, 0.0), (0.135, -0.078, [(50, 0.0, 0.1), (66, 0.0, 0.15), (82, 0.0, 0.185), (100, 0.0, 0.185), (118, 0.0, 0.17), (140, 0.0, 0.15), (165, 0.0, 0.14)], 0.82, 0.4))
    for i, (r, dz, L, fall, off) in enumerate(rows):
        for j, (a, _, long) in enumerate(L):
            for s in ((1, -1) if a < 180 else (1,)):
                q = math.radians(a) * s; o = np.array([math.sin(q), -math.cos(q), 0]); p = HC + o * r * (1.0, 0.9, 1) + (0, 0, dz); k = long * (1.3 if s > 0 else 1.22); d = unit(*(o - (0, 0, fall)))
                A(f"mane{i}{j}{s}", blade([p - o * 0.03, p + d * k * 0.35 + (0, 0, 0.012), p + d * k * 0.72, p + d * k - (0, 0, k * 0.22)], [0.05, 0.047, 0.032, 0.003], unit(o[0] * fall, o[1] * fall, 1), 0.55), bone="head" if i == 0 else "body")
    b.paint(lambda P: 0.55 * inside(P[:, 2] - 0.455 + 0.0 * P[:, 0], 0.03), YELLOWDK, on=["mane1"])
    b.paint(lambda P: 0.5 * smoothstep(0.3, 0.18, P[:, 2]) * (P[:, 2] > 0.17), YELLOWDK, on=["belly"])


def add_mouth(b):
    """A grin: one band of teeth round the muzzle, a dark line over and under it and between the teeth."""
    tree = b.skin(0.0095, 3)
    def at(x, z):
        d = unit(x * 5.0, -1, 0); h = tree.ray_cast(Vector(HC + (0, -0.02, z) + d * 0.4), Vector(-d)); return np.array(h[0]), d
    X = np.linspace(-0.08, 0.08, 23); zc = lambda x: -0.092 + 1.9 * x * x + 0.05 * x; hh = lambda x: 0.0145 * np.clip(1 - (np.abs(x) / 0.086) ** 4, 0.03, 1)
    M = [at(x, zc(x)) for x in X]; V = np.array([[p + d * 0.0035 + (0, 0, hh(x)), p + d * 0.0075, p + d * 0.0035 - (0, 0, hh(x)), p - d * 0.012] for (p, d), x in zip(M, X)]); n = len(X)
    F = [[i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j] for i in range(n - 1) for j in range(4)] + [[3, 2, 1, 0], [n * 4 - 4 + j for j in range(4)]]
    b.add("teeth", outward((V.reshape(-1, 3), F)), WHITE, "head", fuse=False, surface="shell")
    for i, k in enumerate((1, -1)):
        b.add(f"lip{i}", outward(tube([p + d * 0.004 + (0, 0, k * hh(x)) for (p, d), x in zip(M, X)], [0.0033] * n, seg=6, per=1)), INK, "head", fuse=False)
    for i, x in enumerate((-0.05, -0.017, 0.017, 0.05)):
        p, d = at(x, zc(x)); b.add(f"gap{i}", outward(tube([p + d * 0.0062 + (0, 0, 0.012), p + d * 0.009, p + d * 0.0062 - (0, 0, 0.012)], [0.0017] * 3, seg=6, per=2)), INK, "head", fuse=False)


ARMS = {"L": [(-0.165, 0.0, 0.515), (-0.265, -0.01, 0.445), (-0.31, -0.03, 0.35), (-0.335, -0.06, 0.255)], "R": [(0.165, 0.0, 0.515), (0.265, -0.03, 0.475), (0.335, -0.1, 0.43), (0.375, -0.185, 0.39)]}


def add_arms(b):
    A = lambda n, s, bone, c=YELLOW, **kw: b.add(n, s, c, bone, **kw)
    for tag, P in ARMS.items():
        s = 1 if tag == "R" else -1; bone = "arm" + tag; P = [np.array(p) for p in P]; d = unit(*(P[-1] - P[-2]))
        A("arm" + tag, tube(P, [0.082, 0.082, 0.096, 0.088], seg=22), bone)
        A("fist" + tag, ell(P[-1] + d * 0.02, (0.088, 0.085, 0.07)), bone)
        q = (P[1] * 0.35 + P[2] * 0.65); b.paint(ring(q, P[2] - P[1], 0.0245, reach=0.14), BLACK, on=["arm" + tag])
        for i, (o, k) in enumerate(((-0.02, 1.0), (0.03, 0.72))):
            p = np.array([0.225 * s, 0.01 + o, 0.525]); A(f"tuft{tag}{i}", tube([p - (0, 0, 0.03), p + (0.02 * s, 0, 0.03 * k), p + (0.028 * s, 0.006, 0.085 * k)], [0.042, 0.028, 0.003], seg=12), bone)
        # black fingers: the right hand's curl to the ground, the left one's are spread to the front
        if tag == "L":
            H = P[-1] + d * 0.055; F = [((-0.045, -0.035, 0.0), (-0.05, -0.2, -1), 0.082), ((-0.005, -0.055, 0.0), (0.05, -0.3, -1), 0.088), ((0.04, -0.035, 0.0), (0.2, -0.15, -1), 0.08), ((0.062, 0.02, 0.02), (0.5, 0.0, -0.9), 0.062)]
        else:
            H = P[-1] + d * 0.06; F = [((0.05, -0.005, 0.052), (0.62, -0.55, 0.55), 0.098), ((0.066, -0.01, 0.012), (0.8, -0.55, 0.12), 0.106), ((0.058, -0.012, -0.03), (0.75, -0.5, -0.4), 0.098), ((-0.055, -0.03, -0.028), (-0.2, -0.75, -0.55), 0.075)]
        for i, (o, e, L) in enumerate(F):
            p, e = H + np.array(o), unit(*e); c = p + e * L; bend = np.array([0, -0.012, 0]) if tag == "L" else np.array([-0.006, -0.012, 0.0])
            V, G_ = outward(tube([p - e * 0.02, p + e * L * 0.5 - bend * 0.4, c + bend], [0.0215, 0.0225, 0.0225], seg=14, per=5)); t = np.clip((V - p) @ e / L, 0, 1)
            b.add(f"finger{tag}{i}", (V, G_), None, bone, tint=ramp(t, [(0, BLACK), (1, BLACKLT)]), fuse=False, surface="skin")


def add_cables(b):
    for s, tag, P in ((1, "R", [(0.06, 0.13, 0.5), (0.13, 0.2, 0.53), (0.25, 0.19, 0.585), (0.36, 0.13, 0.65), (0.41, 0.09, 0.735)]), (-1, "L", [(-0.06, 0.13, 0.5), (-0.14, 0.19, 0.5), (-0.27, 0.17, 0.525), (-0.375, 0.12, 0.6), (-0.4, 0.09, 0.725)])):
        L = spline(P, n=40); C = ramp(np.linspace(0, 1, 40), [(0, BLACK), (1, BLACKLT)]); V, F = tube(L, [0.0205] * 40, seg=14, per=1)
        b.add("cable" + tag, outward((V, F)), BLACK, "cable" + tag, fuse=False, surface="plastic")
        d = unit(*(L[-1] - L[-3])); b.add("tip" + tag, outward(tube([L[-1] - d * 0.006, L[-1] + d * 0.022, L[-1] + d * 0.034], [0.0235, 0.0235, 0.017], seg=14, per=3)), RED, "cable" + tag, fuse=False, surface="glow")


EYE = [tuple(p[:2]) for p in spline(np.array([(-1.0, -0.2, 0), (-0.6, 0.24, 0), (0.0, 0.62, 0), (0.62, 0.86, 0), (1.0, 0.45, 0), (0.98, -0.3, 0), (0.55, -0.86, 0), (-0.1, -0.98, 0), (-0.72, -0.74, 0)], float), per=4, closed=True)]


def look(u, v):
    c = np.tile(srgb(ORANGE), (len(u), 1)); d = np.hypot(u - 0.02, v + 0.08)
    c[d < 0.5] = srgb("#2A2226"); c[np.hypot((u + 0.3) / 0.19, (v - 0.16) / 0.19) < 1] = 1.0
    return c


def electivire(src, out):
    k = Kit(src, coat="fur"); b = g.Bird(k)
    add_body(b); add_head(b); add_mouth(b); add_cables(b)
    b.build(voxel=0.0079, smooth=4, band=0.005, wband=0.032)
    p, n = HC + (0.066, -0.14, -0.022), unit(0.42, -1, 0.0)
    eyes5(b, k.name, [(p * (s, 1, 1), n * (s, 1, 1)) for s in (1, -1)], (0.027, 0.026), EYE, look, BLACK, ORANGE, rim=INK, rimwide=1.14, cut=(0.12, 0.6), shut=0.95, lw=0.2)
    add_arms(b); arms = b.build(voxel=0.0084, smooth=4, band=0.005, wband=0.03, name="arms"); ease(arms, {"arm": 0.8})
    k.export(out)


if __name__ == "__main__":
    electivire(*args())
