# Bergbreaker (No. 6713 of our own, grown from Avalugg-Hisui) sculpted from nothing on the skeleton and clips of the
# game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/bergbreaker.py -- <the export's Bergbreaker.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/6713-Bergbreaker.jpg) and its sheet, whose side view is read in its own
# pixels: a beast of grey layered rock under ice, on four thick legs with claws of ice; a jaw that is a ram, a great wedge of
# ice coming to a point low in front like a ship's bow, held between two curled guards of rock; small lit eyes under a
# heavy cap of stone; on its back long slabs of ice, all tilted one way, and little Bergmite that ride in the cracks.
# Helpers other scripts may take: tablet (a long tilted slab of ice between two places), stone (a rough boulder).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import bpy
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, slab, srgb, inside, smoothstep, unit, spline, outward, tri, sibling, args

gr = sibling("glacirune"); Bird, ramp = gr.Bird, gr.ramp

cutout = sibling("totemsight").cutout
root = sibling("apricharge").root
eyes_of = sibling("excavabbit").eyes_of
so = sibling("somnarna")
ease = sibling("aurelias").ease
brush = sibling("pyropaladin").brush

ICE, ICEDK, ICELT, TEAL = ("#6D9DB0", "#94C0CE", "#B9DCE3"), ("#5B8A9E", "#7DADBE", "#A3CBD6"), ("#79A8B8", "#9BC3D0", "#B4D7E0"), ("#5FA9B2", "#7FC6CB", "#A9E0E0")
EDGE, ROCKEDGE = "#D9EEF1", "#9AA6A8"
ROCK, WOODY = ("#434E53", "#657278", "#86949A"), ("#363F45", "#647077", "#8C999C")
FACE, DARK, INK = "#8FBDCB", "#2E383E", "#1B2328"
Q = 0.63 / 485


def S(X, Y, x=0.0):
    """A place of the sheet's side view, x to its left flank's side."""
    return np.array([x, (X - 780) * Q, (632 - Y) * Q])


def block(b, name, P, tones, edge, bone, inset=0.0, wide=0.0, merge=11.0):
    """A solid of flat faces, each in its own tone by how it looks at the sky (tones from shade to light) and no two quite alike: a
    net of bright edges over them all would be stained glass."""
    V, F = hull(P, merge=merge); C = np.zeros((len(V), 3)); r = np.random.RandomState(len(name) * 7 + int(abs(V).sum() * 1000) % 977)
    for f in F:
        n = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); n = n / max(np.linalg.norm(n), 1e-12); C[f] = ramp(n @ unit(0.25, -0.45, 0.86) + r.uniform(-0.1, 0.1), [(-0.75, tones[0]), (-0.05, tones[1]), (0.5, tones[1]), (0.95, tones[2])]) * r.uniform(0.95, 1.04)
    b.add(name, (V, F), None, bone, tint=np.clip(C, 0, 1), fuse=False, surface="shell")


def tablet(b, name, p, t, face, wide, thick, bone="body", tones=ICE, seed=0, line=False, edge=EDGE):
    """A slab of ice from p to t, its broad side looking along face: a long uneven hexagon with bevelled rims. line lays a crack
    and a glint on its broad side."""
    p, t = np.array(p, float), np.array(t, float); L = np.linalg.norm(t - p); d = (t - p) / L; n = np.array(face, float); n = unit(*(n - d * (n @ d))); s = np.cross(n, d); r = np.random.RandomState(seed)
    O = np.array([(0.0, -0.26), (0.0, 0.3), (0.16, 0.5), (0.6, 0.47), (0.88, 0.27), (1.0, 0.05), (0.96, -0.14), (0.7, -0.42), (0.24, -0.5)]) + r.uniform(-0.035, 0.035, (9, 2)) * ((1,), ) ; O[5] = (1.0, 0.04)
    P = []
    c = np.array([0.46, 0.0])
    for a, u in O:
        g = c + (np.array([a, u]) - c) * (0.84, 0.72)
        P += [p + d * L * a + s * wide * u + n * thick * 0.05, p + d * L * g[0] + s * wide * g[1] + n * thick * 0.5, p + d * L * g[0] + s * wide * g[1] - n * thick * 0.5]
    block(b, name, P, tones, edge, bone, inset=0.14, wide=0.006)
    if line:
        o = p + n * (thick * 0.5 + 0.0006)
        for j, (Z, w, c_) in enumerate((([(-0.05, 0.86), (0.06, 0.72), (-0.02, 0.6), (0.09, 0.44), (0.03, 0.34)], 0.0026, "#5C8C9F"), ([(-0.2, 0.7), (-0.27, 0.48), (-0.24, 0.3)], 0.0045, "#DDF1F3"))):
            b.add(f"{name}line{j}", slab(brush([(u * wide, a * L) for u, a in Z], w, (0.1, 1, 0.8, 0.1)), o, s, d, 0.0028), c_, bone, fuse=False, surface="shell")


def stone(b, name, c, r, bone, tones=ROCK, seed=0, rot=0.0, n=26, edge=ROCKEDGE, flat=0.0):
    """A rough boulder: the hull of n places on an uneven ellipsoid; flat cuts its underside level."""
    q = np.random.RandomState(seed); V = q.normal(size=(n, 3)); V /= np.linalg.norm(V, axis=1, keepdims=True); V = np.sign(V) * np.abs(V) ** 0.8; V *= q.uniform(0.86, 1.06, (n, 1))
    if flat:
        V[:, 2] = np.maximum(V[:, 2], -flat)
    a = math.radians(rot); V = V * np.array(r); V = np.stack([V[:, 0], V[:, 1] * math.cos(a) - V[:, 2] * math.sin(a), V[:, 1] * math.sin(a) + V[:, 2] * math.cos(a)], 1)
    block(b, name, V + np.array(c), tones, edge, bone, inset=0.1, wide=0.003, merge=16.0)


def add_body(b):
    b.add("chest", ell(S(690, 425), (0.132, 0.095, 0.095)), "#59656A", "body")
    b.add("barrel", ell(S(775, 432), (0.142, 0.15, 0.1)), "#59656A", "body")
    b.add("rump", ell(S(862, 428), (0.118, 0.085, 0.088)), "#59656A", "body")
    b.add("mound", ell(S(765, 385), (0.13, 0.155, 0.05)), "#7FAEBD", "body")
    b.add("neck", tube([S(690, 400), S(640, 392), S(606, 372)], [0.09, 0.078, 0.066]), "#7FAEBD", "head")
    b.add("skull", ell(S(584, 330), (0.082, 0.072, 0.056)), FACE, "head")
    b.add("snout", ell(S(540, 342), (0.054, 0.042, 0.027)), FACE, "head")
    b.add("cheek", ell(S(566, 338, 0.05), (0.034, 0.04, 0.028)), FACE, "head", mirror=True)
    # ice over the top of the trunk in a ragged edge; the rock below in beds, dark between them
    edge = lambda P: S(0, 418)[2] + 0.018 * tri(P[:, 1] * 9 + np.sign(P[:, 0]) * 0.2) + 0.007 * tri(P[:, 1] * 27)
    trunk = ["chest", "barrel", "rump", "mound"]
    b.paint(lambda P: inside(P[:, 2] - edge(P), 0.003), "#59656A", on=trunk)
    b.paint(lambda P: inside(edge(P) - P[:, 2], 0.003), "#7FAEBD", on=trunk)
    b.paint(lambda P: inside(P[:, 2] - edge(P), 0.003) * smoothstep(0.55, 0.95, np.sin(P[:, 2] * 210 + 1.6 * np.sin(P[:, 1] * 26) + 2.2 * np.sin(P[:, 0] * 17))), DARK, on=trunk)
    b.paint(lambda P: 0.6 * smoothstep(S(0, 455)[2], S(0, 505)[2], P[:, 2]), DARK, on=trunk)
    # the sockets, dark under the brow
    for s in (1, -1):
        c = S(545, 326, 0.049 * s); b.paint(lambda P, c=c: inside(np.linalg.norm((P - c) / (0.034, 0.05, 0.021), axis=1) - 1, 0.12), "#33444E", on=["skull", "snout", "cheek"])


def add_legs(b):
    for s, sd in ((1, "R"), (-1, "L")):
        root(b, "fore" + sd, [S(706, 420, 0.128 * s), S(704, 485, 0.15 * s), S(690, 545, 0.158 * s), S(676, 604, 0.16 * s)], [0.07, 0.069, 0.056, 0.06], [0.07, 0.07, 0.058, 0.062], (s, -0.2, 0), "leg" + sd, WOODY, ridges=7, twist=-1.9 * s, n=44, m=52, seed=0.7, deep=0.13)
        root(b, "haunch" + sd, [S(850, 412, 0.105 * s), S(842, 462, 0.138 * s), S(850, 508, 0.146 * s), S(884, 556, 0.148 * s), S(890, 604, 0.15 * s)], [0.06, 0.086, 0.074, 0.05, 0.054], [0.06, 0.09, 0.077, 0.052, 0.056], (s, 0.1, 0), "hind" + sd, WOODY, ridges=7, twist=-1.0 * s, n=44, m=52, seed=2.1, deep=0.13)
        for nm, c, bone, z in (("fore", S(664, 606, 0.162 * s), "leg" + sd, 1.0), ("hind", S(880, 607, 0.152 * s), "hind" + sd, 0.9)):
            stone(b, nm + "foot" + sd, c + (0, 0, 0.004), (0.079 * z, 0.077 * z, 0.043), bone, WOODY, seed=5 + (s > 0), n=44, flat=0.72)
            for i, a in enumerate((-66, -22, 22, 66)):              # four claws of ice, tall at their roots
                q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); e = np.array([d[1], -d[0], 0]); o = c + d * 0.058 * z; g = 0.0205 * z; h = 0.07 * z * (1.1 if abs(a) < 30 else 0.92)
                P = [o - d * 0.02 + (0, 0, h - 0.03), o + e * g + d * 0.002 + (0, 0, 0.012), o - e * g + d * 0.002 + (0, 0, 0.012), o + e * g * 0.95 + (0, 0, -0.018), o - e * g * 0.95 + (0, 0, -0.018), o + d * 0.027 * z + (0, 0, 0.012), o - d * 0.02 + (0, 0, -0.026), o + d * 0.052 * z + (0, 0, -0.0305)]
                block(b, f"{nm}claw{i}{sd}", P, ICELT, EDGE, bone, inset=0.12, wide=0.003)
        # ice that has run down over the foreleg, and a plate of it on the hock
        for i, (p, t, w) in enumerate(((S(716, 432, 0.196 * s), S(738, 520, 0.2 * s), 0.05), (S(690, 436, 0.198 * s), S(700, 494, 0.219 * s), 0.052), (S(734, 430, 0.176 * s), S(752, 488, 0.176 * s), 0.05))):
            tablet(b, f"run{i}{sd}", p, t, (s, 0.12, 0.1), w, 0.026, "leg" + sd, TEAL, seed=i + 40)
        tablet(b, "hock" + sd, S(936, 596, 0.17 * s), S(922, 524, 0.166 * s), (0.45 * s, 1, 0), 0.066, 0.034, "hind" + sd, ICE, seed=31)


def add_back(b):
    up = (0, -0.72, 0.7)
    for i, (p, t, x0, x1, w, th, f, T, ln) in enumerate((((648, 338), (822, 142), 0.004, 0.02, 0.165, 0.07, (0.25, -0.75, 0.65), ICELT, True), ((706, 352), (856, 200), 0.092, 0.125, 0.135, 0.062, (0.5, -0.7, 0.55), ICE, True), ((640, 410), (786, 262), 0.168, 0.2, 0.148, 0.066, (0.75, -0.55, 0.4), ICELT, True),
                                                       ((752, 408), (884, 276), 0.15, 0.178, 0.12, 0.056, (0.7, -0.55, 0.5), ICE, True), ((690, 350), (838, 208), -0.094, -0.13, 0.13, 0.06, (-0.5, -0.7, 0.55), ICE, True), ((646, 408), (772, 282), -0.168, -0.196, 0.13, 0.062, (-0.75, -0.55, 0.4), ICELT, True),
                                                       ((752, 408), (872, 300), -0.15, -0.172, 0.116, 0.056, (-0.7, -0.55, 0.5), ICE, False), ((748, 352), (868, 236), 0.0, -0.012, 0.13, 0.058, up, ICEDK, False), ((806, 392), (902, 312), 0.052, 0.062, 0.115, 0.052, up, ICE, False), ((806, 392), (896, 322), -0.058, -0.07, 0.11, 0.052, up, ICEDK, False))):
        tablet(b, f"slab{i}", S(*p, x0), S(*t, x1), f, w, th, tones=T, seed=i + 3, line=ln)
    # the ledges over the rump, and the lumps under the great slabs
    for i, (p, t, x0, x1, w, th, T) in enumerate((((840, 404), (962, 396), 0.0, 0.0, 0.15, 0.05, ICE), ((836, 400), (930, 408), 0.082, 0.098, 0.1, 0.046, ICELT), ((836, 400), (930, 410), -0.082, -0.098, 0.1, 0.046, ICE), ((800, 392), (882, 376), 0.03, 0.02, 0.12, 0.05, ICELT))):
        tablet(b, f"ledge{i}", S(*p, x0), S(*t, x1), (0, 0.15, 1), w, th, tones=T, seed=i + 20)
    for i, (c, r) in enumerate(((S(705, 428, 0.158), (0.042, 0.055, 0.034)), (S(705, 428, -0.158), (0.042, 0.055, 0.034)), (S(790, 414, 0.148), (0.03, 0.055, 0.024)), (S(790, 414, -0.148), (0.03, 0.055, 0.024)), (S(655, 395, 0.105), (0.045, 0.05, 0.035)), (S(655, 395, -0.105), (0.045, 0.05, 0.035)))):
        stone(b, f"lump{i}", c, r, "body", ICEDK, seed=i + 60, edge="#A9D0DA")
    stone(b, "rumprock", S(914, 432), (0.085, 0.045, 0.034), "body", seed=71)
    tablet(b, "splinter1", S(716, 446, 0.196), S(744, 384, 0.214), (1, -0.1, 0.1), 0.05, 0.03, tones=ICE, seed=81); tablet(b, "splinter2", S(716, 446, -0.196), S(744, 384, -0.214), (-1, -0.1, 0.1), 0.05, 0.03, tones=ICE, seed=82)


def bergmite(b, name, c, way, g=1.0):
    """A small rider: a gem of ice with two dark eyes, looking out of its crack."""
    d = unit(*way); s = unit(*np.cross((0, 0, 1.0), d)); u = np.cross(d, s); c = np.array(c, float); at = lambda x, y, z: c + (s * x + u * y + d * z) * g
    P = [at(x, y, z) for x, y, z in ((-0.012, -0.024, 0.01), (0.012, -0.024, 0.01), (-0.027, -0.012, 0.004), (0.027, -0.012, 0.004), (-0.014, -0.012, 0.019), (0.014, -0.012, 0.019), (-0.03, 0.006, 0.0), (0.03, 0.006, 0.0), (-0.015, 0.01, 0.018), (0.015, 0.01, 0.018), (0.004, 0.046, -0.004), (-0.018, -0.02, -0.02), (0.018, -0.02, -0.02), (0.021, 0.033, -0.004), (-0.023, 0.028, -0.004))]
    block(b, name, P, ("#A5CFD9", "#C5E3E8", "#DDF0F1"), "#EEF9FA", "body", inset=0.1, wide=0.002)
    for i, x in enumerate((-0.0088, 0.0088)):
        b.add(f"{name}eye{i}", outward(ell(at(x, -0.0015, 0.0178), (0.005 * g,) * 3, sub=2)), INK, "body", fuse=False, surface="shell")
    for i, x in enumerate((-1, 1)):
        b.add(f"{name}spike{i}", hull([at(x * 0.024, 0.01, 0.004), at(x * 0.024, -0.004, 0.004), at(x * 0.022, 0.003, 0.012), at(x * 0.022, 0.003, -0.008), at(x * 0.039, 0.012, 0.0)]), "#B9DCE3", "body", fuse=False, surface="shell")


def add_riders(b):
    for i, (X, Y, x, way, g) in enumerate(((708, 262, 0.096, (0.62, -0.75, 0.15), 1.05), (650, 326, 0.128, (0.5, -0.85, 0.1), 0.95), (806, 320, 0.2, (0.95, -0.3, 0.1), 1.0), (742, 386, 0.232, (0.85, -0.5, 0.0), 0.85), (884, 344, 0.0, (-0.45, 0.85, 0.2), 1.1), (838, 262, -0.085, (-0.5, 0.84, 0.15), 1.05), (838, 330, -0.165, (-0.8, 0.6, 0.1), 0.95))):
        bergmite(b, f"mite{i}", S(X, Y, x), way, g)


def add_jaw(b):
    k = 1.07; o = S(612, 385); J = lambda X, Y, x: o + (S(X, Y, x) - o) * (1.0, k, k)
    tip = J(500, 526, 0.0)
    P = [J(606, 352, 0.1), J(606, 352, -0.1), J(456, 372, 0.138), J(456, 372, -0.138), J(446, 374, 0.05), J(446, 374, -0.05), J(494, 440, 0.088), J(494, 440, -0.088), tip + (0.012, 0, 0), tip - (0.012, 0, 0), tip + (0, 0.03, 0.008), J(606, 446, 0.06), J(606, 446, -0.06), J(560, 486, 0.03), J(560, 486, -0.03)]
    block(b, "ram", P, ("#5F92A6", "#86B3C3", "#9DC5D1"), EDGE, "head", inset=0.08, wide=0.006, merge=8.0)
    # standing ridges down its face, like a bow's planks of ice, each its own length
    for i, (x0, x1, dn, off, T) in enumerate(((-0.112, -0.062, 0.66, 0.011, ICE), (-0.05, 0.03, 0.93, 0.024, ICELT), (0.045, 0.118, 0.78, 0.013, ICELT))):
        lip = lambda x: J(np.interp(abs(x), [0, 0.05, 0.138], [446, 446, 456]), 373, x)
        a, c = lip(x0), lip(x1); m = (a + c) / 2; g = m + (tip - m) * dn; f = np.array([0, -off, 0]); side = (c - a) * 0.5
        h = m + (tip - m) * dn * 0.45
        block(b, f"plank{i}", [a + (0, 0.02, 0.002), c + (0, 0.02, 0.002), a * 0.8 + m * 0.2 + f, c * 0.8 + m * 0.2 + f, h - side * 0.72 + f * 0.95, h + side * 0.62 + f * 0.8, h - side * 0.8 + (0, 0.02, 0), h + side * 0.8 + (0, 0.02, 0), g + f * 0.35, g + (0, 0.02, 0)], T, EDGE, "head", inset=0.1, wide=0.004)
    for s in (1, -1):                                         # and along its flanks, under the guards
        for i, (X0, X1, Y1, dn) in enumerate(((490, 520, 474, 0.9), (532, 566, 466, 0.9))):
            a, c = J(X0, 404, 0.113 * s), J(X1, 414, 0.105 * s); g = J((X0 + X1) / 2 + 16, Y1 + 14, 0.045 * s); f = np.array([0.013 * s, 0, 0])
            block(b, f"flankplank{i}{s}", [a, c, a + f, c + f, (a + c) / 2 * 0.5 + g * 0.5 + f * 1.1, g, g + (-0.02 * s, 0, 0), a - f * 2, c - f * 2], ICEDK if i else ICE, "#B5D8E1", "head", inset=0.1, wide=0.004)
    # the guards: rock curled round from the cheek to a horn before the eye
    for s, sd in ((1, "R"), (-1, "L")):
        root(b, "guard" + sd, [S(628, 306, 0.088 * s), S(640, 350, 0.112 * s), S(622, 398, 0.13 * s), S(578, 414, 0.142 * s), S(538, 396, 0.146 * s), S(515, 366, 0.144 * s), S(506, 338, 0.14 * s)], [0.04, 0.064, 0.072, 0.064, 0.05, 0.028, 0.001], [0.026, 0.036, 0.036, 0.032, 0.026, 0.017, 0.001], (s, -0.25, 0.05), "head", WOODY, ridges=7, twist=0.35 * s, n=56, m=48, seed=1.2, deep=0.16)


def add_cap(b):
    stone(b, "cap", S(594, 291), (0.088, 0.075, 0.047), "head", seed=11, rot=-16, n=70); stone(b, "capfront", S(556, 300, 0.0), (0.05, 0.036, 0.034), "head", ("#465157", "#687478", "#8A9698"), seed=13, rot=-24, n=44)
    for s, sd in ((1, "R"), (-1, "L")):
        c = S(547, 309, 0.046 * s); d = unit(0.9 * s, 0.3, 0.42); e = unit(0.2 * s, -0.9, 0.1); u = np.cross(d, e) * s; r = np.random.RandomState(4)
        P = [c + d * a * 0.047 + e * q * 0.031 + np.array([0, 0, 1.0]) * h * 0.0165 for a, q, h in ((-1, -0.2, 0.1), (-0.86, 0.55, -0.7), (-0.9, 0.4, 0.75), (-0.2, 1.0, -0.8), (-0.1, 0.9, 0.7), (0.6, 0.85, -0.75), (0.65, 0.7, 0.7), (1.0, 0.1, -0.5), (1.02, 0.0, 0.5), (0.4, -0.9, 0.9), (-0.4, -0.9, 0.9), (0.4, -0.9, -0.8), (-0.4, -0.9, -0.8), (0.1, 0.1, 1.15))]
        block(b, "browrock" + sd, P, ROCK, ROCKEDGE, "head", inset=0.1, wide=0.003)
        stone(b, "caprear" + sd, S(612, 298, 0.076 * s), (0.036, 0.054, 0.03), "head", seed=17 + (s > 0), n=40)
    # snow-ice that lies on the cap
    stone(b, "capice", S(602, 272, 0.004), (0.066, 0.056, 0.027), "head", ICELT, seed=23, rot=-14, n=50, edge="#DDF1F3"); stone(b, "capice2", S(553, 299, 0.052), (0.022, 0.015, 0.009), "head", ICELT, seed=25, n=18, edge="#DDF1F3"); stone(b, "capice3", S(612, 280, 0.08), (0.019, 0.03, 0.012), "head", ICELT, seed=26, n=18, edge="#DDF1F3")


def add_marks(b, tree):
    for s in (1, -1):
        f = so.Face(tree, S(512, 340, 0.019), (0.3, -0.95, 0.25), s).at
        b.add(f"nostril{s}", cutout(f, brush([(-0.008, -0.004), (0.0, 0.003), (0.01, 0.002)], 0.0042, (0.4, 1, 0.3), n=9), 0.0016, 0.006, 0.01), "#3C5562", "head", fuse=False)


EYE = [(1.0, 0.42), (0.4, 0.5), (-0.3, 0.12), (-1.0, -0.5), (-0.5, -0.82), (0.1, -0.86), (0.7, -0.5)]


def bergbreaker(src, out):
    k = Kit(src, coat="shell"); b = Bird(k)
    add_body(b); tree = b.skin(0.0068, 3)
    add_marks(b, tree); add_legs(b); add_back(b); add_riders(b); add_jaw(b); add_cap(b)
    b.build(voxel=0.0068, smooth=3, band=0.005, wband=0.04)
    P, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F)
    glow = lambda u, v: ramp(np.hypot(u / 0.9, (v + 0.15) / 0.75), [(0, "#E8FFFF"), (0.4, "#A9F6F8"), (0.8, "#5FDDE6"), (1.1, "#2FA9BC")])
    eyes_of(b, tree, S(540, 326, 0.0475), (0.5, -0.85, 0.05), (0.022, 0.0142), EYE, [(None, glow, "#5FDDE6")], INK, brow=(0.0, 0.5), line=0.34, fine=0.01, rim=1.26, shut="#0F1518")
    for o in bpy.data.objects:                       # the ram is long: a full nod would lay it over the eyes or in the ground
        if o.type == "MESH":
            ease(o, {"head": 0.68})
    k.export(out)


if __name__ == "__main__":
    bergbreaker(*args())
