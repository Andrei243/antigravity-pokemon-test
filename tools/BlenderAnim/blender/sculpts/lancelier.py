# Lancelier (No. 2589 of our own, grown from Escavalier) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/lancelier.py -- <the export's Lancelier.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2589-Lancelier.jpg): Escavalier grown into a hunched paladin of iron
# over dark chitin: a small visored helmet between two stag horns, eyes like coals and a beetle's mandibles under it;
# Escavalier's red plume grown to a great crest that arches over its back; spiked pauldrons, a riveted breastplate, a
# torn red cape; one long fluted lance in its left hand and, on its right arm, a tall spiked shield of brown shell with
# crimson scrolls. Its skeleton hovers and has no leg bones: the armoured legs hang bent under it on the body's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, sheet, lathe, srgb, unit, axes, spline, smoothstep, inside, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
states = sibling("raitenko").states
lick = sibling("kirinine").lick
cutout = sibling("totemsight").cutout
caster = sibling("cerberhound").caster
so = sibling("somnarna")
gu = sibling("guillotyne")
ease = sibling("aurelias").ease
ch = sibling("chinchillux")

IRON, RIM, DULL = ("#6C737C", "#B4BBC3", "#393E46"), ("#868D96", "#D0D6DC", "#4A4F58"), ("#525862", "#8D949D", "#2C3038")
HORN, HORN2, FLESH, FLESH2, FACE = "#A39B92", "#DCD8D0", "#35302A", "#4C453B", "#3A2822"
RED, RED2, DEEP, BROWN, BROWN2, SCROLL = "#A8242C", "#CF3F42", "#5C1218", "#75624A", "#544532", "#A3183A"
BOLT, INK, CLAW = "#B9BFC6", "#1A1514", "#A9A79F"
H, HR = np.array([0, -0.15, 0.695]), np.array([0.077, 0.08, 0.088])


def iron(b, name, shape, bone, metal=IRON, mirror=False):
    V, F = outward(shape); b.add(name, (V, F), None, bone, tint=gu.tone(V, F, metal), fuse=False, mirror=mirror, surface="metal")


def spike(b, name, p, d, L, r, bone, mirror=False, metal=RIM, seg=7):
    """A cone of iron on a low collar."""
    iron(b, name, lathe(p, d, [(0, -0.012), (r * 1.25, -0.012), (r * 1.2, 0.002), (r, 0.006), (r * 0.52, L * 0.55), (0, L)], seg=seg), bone, metal, mirror)


def bolts(b, name, places, bone, r=0.0075, mirror=False):
    V, F = [], []
    for p, n in places:
        v, f = lathe(p, n, [(0, -0.003), (r, -0.003), (r * 0.75, r * 0.55), (0, r * 0.8)], seg=7); F += [[i + len(V) for i in q] for q in f]; V += v.tolist()
    b.add(name, (np.array(V), F), BOLT, bone, fuse=False, mirror=mirror, surface="metal")


def shell(c, r, a, e, thick=0.012, tilt=(0, 0, 0), n=(17, 9), edge=None):
    """A piece of an ellipsoid as plate: a from-to in degrees round from the front toward +X, e in degrees up."""
    from mathutils import Euler
    c, r = np.array(c, float), np.array(r, float); M = np.array(Euler([math.radians(t) for t in tilt]).to_matrix())
    def at(u, v):
        A = np.radians(a[0] + (a[1] - a[0]) * u); lo = e[0] if edge is None else edge(np.degrees(A)); E = np.radians(lo + (e[1] - lo) * v)
        return np.stack([np.cos(E) * np.sin(A), -np.cos(E) * np.cos(A), np.sin(E)], -1) * r @ M.T + c
    return outward(sheet(at, n[0], n[1], thick)), at


def limb(b, name, P, R, bone, mirror=True, colour=FLESH):
    b.add(name, tube(P, R), colour, bone, mirror=mirror)


# --- the chitin under the iron ---------------------------------------------------------------------------------------
HIP, KNEE, ANKLE = np.array([0.082, 0.015, 0.355]), np.array([0.138, -0.052, 0.215]), np.array([0.138, 0.03, 0.082])
SHO, ELB, WRI = np.array([0.18, 0.0, 0.6]), np.array([0.218, 0.0, 0.482]), np.array([0.232, -0.088, 0.41])


def add_body(b):
    b.add("pelvis", ell((0, 0.02, 0.355), (0.105, 0.09, 0.075)), FLESH, "body")
    b.add("waist", ell((0, 0.0, 0.45), (0.093, 0.085, 0.09)), FLESH, "body")
    b.add("chest", ell((0, -0.03, 0.578), (0.148, 0.125, 0.105)), FLESH, "body")
    b.add("hump", ell((0, 0.045, 0.632), (0.158, 0.128, 0.105)), FLESH, "body")
    b.add("neck", tube([(0, -0.03, 0.62), (0, -0.09, 0.66), H], [0.09, 0.07, 0.06]), FLESH, "body")
    b.add("head", ell(H, HR), FACE, "head")
    b.add("snout", ell(H + (0, -0.052, -0.045), (0.043, 0.042, 0.04)), "#4A332A", "head")
    limb(b, "thigh", [HIP, (HIP + KNEE) / 2 + (0.004, 0, 0), KNEE], [0.066, 0.06, 0.043], "body"); limb(b, "shin", [KNEE, (KNEE + ANKLE) / 2 + (0, 0.004, 0), ANKLE], [0.044, 0.039, 0.033], "body")
    limb(b, "foot", [ANKLE, ANKLE + (0.002, -0.03, -0.042), ANKLE + (0.004, -0.075, -0.056)], [0.034, 0.033, 0.0255], "body")
    limb(b, "upper", [SHO, (SHO + ELB) / 2, ELB], [0.062, 0.05, 0.04], "body")


def add_arms(b):
    limb(b, "fore", [ELB + (0, 0.004, 0.008), (ELB + WRI) / 2, WRI], [0.04, 0.036, 0.03], "arm{s}")
    p = WRI + (0.002, -0.028, -0.024); b.add("hand", ell(p, (0.03, 0.034, 0.03)), FLESH2, "arm{s}", mirror=True)


# --- the iron --------------------------------------------------------------------------------------------------------
def add_helmet(b, tree):
    """A dome with a peak between the eyes and a guard over each cheek; horns, a ridge, scrolls and bolts."""
    edge = lambda A: np.interp(np.abs(A), [0, 8, 26, 40, 50, 60, 120, 180], [-3, 9, 23, 17, -38, -50, -46, -44])
    r = HR * (1.13, 1.12, 1.1); (V, F), at = shell(H, r, (-180, 180), (-40, 88), 0.013, n=(49, 11), edge=edge)
    iron(b, "helmet", (V, F), "head")
    on = lambda a, e, l=0.0: H + np.array([math.cos(math.radians(e)) * math.sin(math.radians(a)), -math.cos(math.radians(e)) * math.cos(math.radians(a)), math.sin(math.radians(e))]) * (r + l)
    band = lambda A, E, w, nm, bone="head": iron(b, nm, outward(tube([on(a, e, 0.006) for a, e in zip(A, E)], np.interp(np.linspace(0, 1, len(A)), [0, 0.5, 1], [w * 0.7, w, w * 0.7]), seg=7, per=2)), bone, RIM)
    A = np.array([0, 8, 26, 40]); band(np.concatenate([-A[:0:-1], A]), np.concatenate([edge(A)[:0:-1], edge(A)]) + 2.5, 0.0085, "browband")
    for s in (1, -1):
        band(np.array([46, 51, 60, 80, 105]) * s, np.array([8, -34, -45, -44, -42]), 0.007, f"guard{s}")
        L = [(12, 30), (22, 50), (48, 56), (80, 44), (98, 26), (88, 14), (76, 22), (84, 30)]; Q = np.array([on(a * s, e, 0.006) for a, e in L]); b.add(f"scroll{s}", outward(tube(Q, [0.0028, 0.004, 0.0046, 0.0046, 0.0044, 0.004, 0.0034, 0.0025], seg=6, per=4)), "#4C525B", "head", fuse=False, surface="metal")       # one line that runs back and curls over the ear
        p = [np.array(q) * (s, 1, 1) for q in ((0.05, -0.17, 0.765), (0.088, -0.182, 0.805), (0.107, -0.18, 0.86), (0.101, -0.17, 0.915), (0.12, -0.165, 0.968))]
        for nm, P, R in (("horn", p, [0.0225, 0.0195, 0.0165, 0.0115, 0.0015]), ("prong", [p[1] + (0.004 * s, 0, 0.012), p[1] + (0.034 * s, -0.012, 0.042), p[1] + (0.043 * s, -0.012, 0.084)], [0.0145, 0.0105, 0.0015]), ("nub", [p[2], p[2] + (-0.02 * s, -0.012, 0.02), p[2] + (-0.026 * s, -0.012, 0.042)], [0.0105, 0.0075, 0.0015])):
            V, F = tube(P, R, seg=9, per=4); b.add(f"{nm}{s}", outward((V, F)), None, "head", tint=ramp((V[:, 2] - 0.76) / 0.18, [(0, "#6E635A"), (0.4, HORN), (1, HORN2)]), fuse=False, surface="shell")
        iron(b, f"burr{s}", ell(p[0], (0.029, 0.027, 0.019), sub=2), "head", DULL)
    iron(b, "ridge", hull([on(0, 3, 0.004), on(7, 14, 0.0), on(-7, 14, 0.0), on(0, 20, 0.021), on(0, 52, 0.036), on(9, 55, 0.0), on(-9, 55, 0.0), on(0, 78, 0.002)]), "head", RIM)
    bolts(b, "helmbolts", [(on(a, e, 0.006), on(a, e) - H) for a, e in ((17, 25), (-17, 25), (33, 27), (-33, 27), (58, -30), (-58, -30), (62, 5), (-62, 5))], "head", 0.0062)
    # the mandibles: two hooked jaws, a dark mouth between them with a row of points
    for s in (1, -1):
        P = [H + np.array(q) * (s, 1, 1) for q in ((0.035, -0.078, -0.042), (0.041, -0.108, -0.06), (0.03, -0.122, -0.086), (0.008, -0.118, -0.098))]; V, F = tube(P, [0.0165, 0.0155, 0.0115, 0.0015], seg=9, per=4)
        b.add(f"jaw{s}", outward((V, F)), None, "head", tint=ramp((H[2] - 0.035 - V[:, 2]) / 0.065, [(0, "#5A3E33"), (0.5, "#9A7A64"), (1, "#DCC8AE")]), fuse=False, surface="shell")
    b.add("maw", ell(H + (0, -0.088, -0.062), (0.022, 0.012, 0.018), sub=2), INK, "head", fuse=False)
    for i, x in enumerate((-0.012, 0.0, 0.012)):
        q = H + (x, -0.102, -0.049); b.add(f"tooth{i}", hull([q + (-0.0048, 0, 0), q + (0.0048, 0, 0), q + (0, 0.006, 0), q + (0, -0.003, -0.017)]), "#D8CDB8", "head", fuse=False)


def add_armour(b, tree):
    turn = lambda y0, k=1.0: caster(tree, lambda u, z: (np.array([math.sin(u * 5 * k) * 0.5, y0 - math.cos(u * 5 * k) * 0.5, z]), np.array([-math.sin(u * 5 * k), math.cos(u * 5 * k), 0])))
    at = turn(0.0); lay = lambda nm, O, l, m=IRON, f=0.042, sunk=0.03: iron(b, nm, cutout(at, O, l, sunk, f), "body", m)
    flip = lambda O, s: [(u * s, z) for u, z in O]
    for s in (1, -1):
        # the breast: a great plate to a side, its rim a tone paler under it; the plates at the flanks
        P = [(0.012, 0.65), (0.09, 0.668), (0.2, 0.655), (0.255, 0.6), (0.225, 0.525), (0.12, 0.498), (0.018, 0.528)]; c = np.mean(P, 0)
        lay(f"breastrim{s}", flip([tuple(c + (np.array(p) - c) * (1.09, 1.12)) for p in P], s), 0.02, RIM); lay(f"breast{s}", flip(P, s), 0.03)
        lay(f"side{s}", flip([(0.235, 0.61), (0.345, 0.6), (0.34, 0.505), (0.23, 0.5)], s), 0.017, DULL)
        q = at(*np.array(flip([(0.03, 0.55), (0.03, 0.63), (0.1, 0.65), (0.185, 0.636), (0.21, 0.555), (0.115, 0.516)], s)).T, np.full(6, 0.03)); bolts(b, f"breastbolts{s}", [(p, unit(p[0], p[1], 0)) for p in q], "body", 0.0075)
        # the skirt: a hip plate either side of the middle one
        lay(f"hip{s}", flip([(0.085, 0.415), (0.24, 0.425), (0.3, 0.4), (0.265, 0.325), (0.14, 0.33), (0.075, 0.362)], s), 0.022)
    for i, (z, w, l) in enumerate(((0.505, 0.15, 0.014), (0.465, 0.135, 0.019), (0.425, 0.12, 0.024))):                  # three pointed bands down the belly
        lay(f"band{i}", [(-w, z + 0.028), (0, z - 0.006), (w, z + 0.028), (w * 0.95, z - 0.024), (0, z - 0.058), (-w * 0.95, z - 0.024)], l, (IRON, DULL, IRON)[i])
    lay("cod", [(-0.09, 0.388), (0.09, 0.388), (0.062, 0.322), (0, 0.292), (-0.062, 0.322)], 0.028, RIM); lay("codin", [(-0.055, 0.366), (0.055, 0.366), (0.036, 0.328), (0, 0.312), (-0.036, 0.328)], 0.034, ("#6B5E4A", "#8C7C62", "#3E3428"))
    # the back: one broad plate to a point, a seam of bolts, and the high collar round the nape
    lay("backrim", [(0.628 - 0.27, 0.672), (0.628 - 0.12, 0.7), (0.628, 0.706), (0.628 + 0.12, 0.7), (0.628 + 0.27, 0.672), (0.628 + 0.25, 0.53), (0.628, 0.45), (0.628 - 0.25, 0.53)], 0.02, RIM, 0.04)
    lay("back", [(0.628 - 0.25, 0.665), (0.628 - 0.11, 0.69), (0.628, 0.695), (0.628 + 0.11, 0.69), (0.628 + 0.25, 0.662), (0.628 + 0.232, 0.545), (0.628, 0.472), (0.628 - 0.232, 0.545)], 0.031, IRON, 0.04)
    q = at(0.628 + np.array([-0.2, -0.1, 0.1, 0.2, 0]), np.array([0.545, 0.515, 0.515, 0.545, 0.495]), np.full(5, 0.031)); bolts(b, "backbolts", [(p, unit(p[0], p[1], 0)) for p in q], "body", 0.0085)
    (V, F), _ = shell((0, -0.03, 0.665), (0.142, 0.13, 0.11), (58, 302), (-22, 38), 0.016, n=(33, 6)); iron(b, "collar", (V, F), "body", DULL)
    iron(b, "collarrim", outward(tube([np.array([0, -0.03, 0.665]) + np.array([math.sin(t) * 0.112, -math.cos(t) * 0.103, 0.07]) for t in np.radians(np.linspace(58, 302, 19))], np.full(19, 0.0105), seg=8, per=2)), "body", RIM)
    for i, (u, z) in enumerate(((0.628 - 0.09, 0.69), (0.628 + 0.09, 0.69))):
        p = at(np.array([u]), np.array([z]), np.array([0.03]))[0]; spike(b, f"backspike{i}", p, unit(p[0], p[1], 0.5), 0.045, 0.015, "body")


def add_pauldrons(b):
    """Two lames to a shoulder, the upper a deep dome with three spikes, and a boss before it."""
    for s in (1, -1):
        m = np.array([s, 1, 1.0]); c = np.array([0.17, 0.008, 0.618]); r = np.array([0.112, 0.124, 0.108])
        for i, (dc, k, a, e, met) in enumerate((((0.012, 0, -0.05), 0.93, (-12, 192), (-26, 30), DULL), ((0.0, 0, 0.0), 1.0, (-22, 202), (-14, 86), IRON))):
            (V, F), at = shell(c + dc, r * k, a, e, 0.017, tilt=(0, 14, 0), n=(23, 9)); iron(b, f"pauldron{s}{i}", (V * m, F), "body", met)
            L = np.array([at(np.array([[u]]), np.array([[0.02]]))[0, 0] for u in np.linspace(0, 1, 19)]); L = c + dc + (L - c - dc) * 1.035; iron(b, f"lame{s}{i}", outward(tube(L * m, np.full(19, 0.0115), seg=8, per=2)), "body", RIM)
        o = lambda a, e: (at(np.array([[(a + 22) / 224]]), np.array([[(e + 14) / 100]]))[0, 0] - c)
        for i, (a, e) in enumerate(((62, 30), (24, 26), (104, 32), (62, 62), (142, 28))):
            q = o(a, e); spike(b, f"pspike{s}{i}", (c + q * 1.03) * m, unit(*(q / r ** 2)) * m, 0.052 if i != 3 else 0.042, 0.0165, "body")
        p = np.array([0.122, -0.128, 0.575]) * m; d = unit(0.25 * s, -1, 0.1); iron(b, f"boss{s}", lathe(p, d, [(0, -0.02), (0.033, -0.02), (0.033, 0.006), (0.025, 0.014), (0.02, 0.008), (0.013, 0.008), (0.01, 0.015), (0, 0.016)], seg=20), "body", RIM)


def plates(b, name, A, B, out, rows, bone, mirror=True, bolt=True):
    """Curved plates down a limb from A to B on the side out looks to: rows of (from, to, radius at each end, half width in degrees, metal)."""
    A, B = np.array(A, float), np.array(B, float); d = unit(*(B - A)); L = np.linalg.norm(B - A); o = np.array(out, float); o = unit(*(o - d * (o @ d))); x = np.cross(d, o)
    for i, (t0, t1, r0, r1, w, met) in enumerate(rows):
        def at(u, v):
            a = np.radians(-w + 2 * w * u); r = r0 + (r1 - r0) * v; dip = 0.12 * (1 - (2 * u - 1) ** 2) * (v - 0.3); t = t0 + (t1 - t0) * v + dip * (t1 - t0)
            return A + d * (t * L)[..., None] + (o * np.cos(a)[..., None] + x * np.sin(a)[..., None]) * r[..., None]
        iron(b, f"{name}{i}", outward(sheet(at, 15, 5, 0.014)), bone, met, mirror)
        if bolt:
            bolts(b, f"{name}bolt{i}", [(at(np.array([[u]]), np.array([[v]]))[0, 0] + o * 0.006, o) for u, v in ((0.22, 0.22), (0.78, 0.22))], bone, 0.0066, mirror)


def add_legs(b):
    out = (0.45, -1, 0.35); plates(b, "cuisse", HIP, KNEE, out, [(0.12, 0.92, 0.078, 0.06, 98, IRON)], "body")
    plates(b, "greave", KNEE, ANKLE, (0.2, -1, -0.3), [(0.16, 0.66, 0.056, 0.05, 105, IRON), (0.62, 1.05, 0.05, 0.047, 100, DULL)], "body")
    p = KNEE + (0.008, -0.036, 0.004); (V, F), _ = shell(KNEE + (0.002, 0.004, 0), (0.06, 0.066, 0.05), (-75, 95), (-48, 52), 0.014, n=(15, 9)); iron(b, "poleyn", (V, F), "body", RIM, True)
    spike(b, "kneespike", p + (0.004, -0.026, 0.008), unit(0.25, -1, 0.75), 0.052, 0.0175, "body", True)
    for i, z in enumerate((0.7, 0.42)):                                               # thorns down the back of each shin
        q = KNEE + (ANKLE - KNEE) * z + (0.004, 0.034, 0.02); spike(b, f"spur{i}", q, unit(0.15, 1, 0.45), 0.034, 0.011, "body", True, DULL, 6)
    f = ANKLE + (0.004, -0.07, -0.054)
    for i, (a, l) in enumerate(((-34, 0.06), (0, 0.07), (34, 0.06), (180, 0.05))):
        q = math.radians(a + 10); d = np.array([math.sin(q), -math.cos(q), 0]); o = f if a != 180 else ANKLE + (0, 0.012, -0.05)
        b.add(f"toe{i}", outward(tube([o - d * 0.012 + (0, 0, 0.004), o + d * l * 0.5 + (0, 0, 0.006), o + d * l * 0.85 + (0, 0, -0.002)], [0.02, 0.0185, 0.0145], seg=9, per=3)), FLESH2, "body", fuse=False, mirror=True, surface="shell")
        b.add(f"claw{i}", outward(tube([o + d * l * 0.75 + (0, 0, 0.002), o + d * l * 1.15 + (0, 0, 0.004), o + d * l * 1.5 + (0, 0, -0.018)], [0.0145, 0.0115, 0.0012], seg=8, per=3)), CLAW, "body", fuse=False, mirror=True, surface="shell")
    (V, F), _ = shell(ANKLE + (0.003, -0.035, -0.047), (0.044, 0.058, 0.043), (-95, 95), (8, 80), 0.012, n=(13, 7)); iron(b, "sabaton", (V, F), "body", IRON, True)


def add_vambraces(b):
    plates(b, "vambrace", ELB, WRI, (0.8, -0.2, 0.6), [(0.0, 0.62, 0.052, 0.05, 125, IRON), (0.56, 0.98, 0.046, 0.041, 120, RIM)], "arm{s}")
    (V, F), _ = shell(ELB + (0.002, 0.008, 0.0), (0.056, 0.056, 0.05), (10, 175), (-45, 55), 0.014, n=(15, 9)); iron(b, "couter", (V, F), "arm{s}", RIM, True)
    spike(b, "elbow", ELB + (0.03, 0.05, 0.006), unit(0.45, 0.85, 0.5), 0.06, 0.0185, "arm{s}", True)
    for i, t in enumerate((0.35, 0.7)):
        p = ELB + (WRI - ELB) * t; spike(b, f"armthorn{i}", p + unit(0.75, 0.2, 0.75) * 0.05, unit(0.6, 0.45, 0.75), 0.036, 0.012, "arm{s}", True)
    p = WRI + (0.002, -0.028, -0.024)
    for i, (x, z) in enumerate(((-0.024, 0.0), (-0.008, -0.008), (0.008, -0.01), (0.024, -0.006))):
        b.add(f"finger{i}", outward(tube([p + (x, -0.02, z + 0.006), p + (x * 1.05, -0.044, z - 0.012), p + (x, -0.036, z - 0.036)], [0.0125, 0.0115, 0.0085], seg=8, per=3)), FLESH2, "arm{s}", fuse=False, mirror=True, surface="shell")


# --- what it carries -------------------------------------------------------------------------------------------------
def add_lance(b):
    """One great cone of iron in the left hand, its flutes winding to the point, a ragged flare for a guard."""
    A = np.array([-0.226, -0.095, 0.415]); T = np.array([-0.318, -0.292, 0.018]); d = unit(*(T - A)); L = np.linalg.norm(T - A); a0, a1 = axes(d); n, seg = 30, 40
    t = np.linspace(0, 1, n); r = np.interp(t, [0, 0.03, 0.1, 0.17, 0.3, 0.55, 0.8, 1], [0.04, 0.056, 0.062, 0.057, 0.048, 0.034, 0.0185, 0.0008]); q = np.linspace(0, 2 * math.pi, seg, endpoint=False); V, C = [], []
    for i in range(n):
        w = np.cos(6 * q + 14 * t[i]); s = np.clip(w * 0.5 + 0.5, 0, 1); rr = r[i] * (0.82 + 0.22 * s); o = np.cos(q)[:, None] * a0 + np.sin(q)[:, None] * a1
        V.append(A + d * L * t[i] + o * rr[:, None]); lit = np.clip(o @ unit(0.2, -0.55, 0.75), 0, 1); C.append(ramp(np.clip(s * 0.75 + 0.3 * lit, 0, 1), [(0, "#33373F"), (0.45, "#757C85"), (1, "#D3D8DD")]))
    F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(n - 1) for j in range(seg)] + [list(range(seg))[::-1], [(n - 1) * seg + j for j in range(seg)]]
    b.add("lance", outward((np.vstack(V), F)), None, "armL", tint=np.vstack(C), fuse=False, surface="metal")
    for i in range(6):                                                                # the flare round the hand, and thorns on the shaft
        e = 2 * math.pi * i / 6 + 0.4; o = a0 * math.cos(e) + a1 * math.sin(e); s = np.cross(d, o); p = A + d * 0.03
        iron(b, f"flare{i}", hull([p + o * 0.05 + s * 0.026, p + o * 0.05 - s * 0.026, p + o * 0.062 + d * 0.07, p + o * 0.04 + d * 0.07, p + o * 0.074 - d * (0.05 + 0.02 * (i % 2)), p + o * 0.05 - d * 0.02]), "armL", (IRON, RIM)[i % 2])
    for i, (u, e) in enumerate(((0.34, 0.2), (0.46, 2.4), (0.58, 4.2))):
        o = a0 * math.cos(e) + a1 * math.sin(e); rr = np.interp(u, [0.3, 0.55, 0.8], [0.048, 0.034, 0.0185]); iron(b, f"thorn{i}", lick([A + d * L * u + o * rr * 0.6, A + d * (L * u - 0.008) + o * rr * 1.2, A + d * (L * u - 0.03) + o * (rr + 0.026)], [0.013, 0.0105, 0.001], np.cross(d, o), 0.8), "armL", RIM)


def add_shield(b):
    """The shield of shell on the right arm: two curved plates of brown carapace that meet at a ridge, crimson scrolls on
    each, an iron rim with thorns and a crowned top. It looks to the front and out."""
    C = np.array([0.318, -0.178, 0.392]); n = unit(0.56, -0.82, 0.08); x = unit(*np.cross((0, 0, 1.0), n)); z = np.cross(n, x)
    def at(u, v, l):
        u, v, l = (np.asarray(q, float) for q in (u, v, l)); return C + x * u[:, None] + z * v[:, None] + n * (l - 1.15 * u * u - 0.35 * np.abs(u) - 0.25 * v * v)[:, None]
    half = [(0.0, 0.2), (0.055, 0.176), (0.125, 0.186), (0.152, 0.06), (0.138, -0.05), (0.088, -0.155), (0.0, -0.238)]; full = half + [(-u, v) for u, v in half[-2:0:-1]]
    g = lambda O, k, dv=0.0: [(u * k, (v + 0.01) * (1 - (1 - k) * 0.75) - 0.01 + dv) for u, v in O]
    lay = lambda nm, O, l, met, sunk=0.02, f=0.05: iron(b, nm, cutout(at, O, l, sunk, f), "armR", met)
    lay("shieldrim", full, 0.0, IRON, 0.026); lay("shieldlip", g(full, 1.02), -0.012, RIM, 0.016)
    inner = g(half, 0.8); inner[0] = (0.006, 0.118); inner[-1] = (0.006, inner[-1][1])
    for s in (1, -1):
        P, F = cutout(at, [(u * s, v) for u, v in inner], 0.009, 0.02, 0.02); Q = P - C; u, v = Q @ x, Q @ z
        ring = 0.5 + 0.5 * np.sin(95 * np.hypot(u * 0.9, v + 0.23) + 3 * np.sin(14 * v)); b.add(f"carapace{s}", (P, F), None, "armR", tint=srgb(BROWN2) * (1 - ring)[:, None] + ramp(np.clip((v + 0.2) / 0.36, 0, 1), [(0, "#6A573F"), (1, "#8D7859")]) * ring[:, None], fuse=False, surface="shell")
        for i, (L, w) in enumerate((([(0.03, 0.085), (0.072, 0.1), (0.092, 0.062), (0.058, 0.022), (0.075, -0.03), (0.052, -0.07)], 0.019), ([(0.092, 0.012), (0.106, -0.03), (0.082, -0.075), (0.098, -0.05)][:3], 0.0135), ([(0.024, -0.05), (0.034, -0.105), (0.064, -0.128)], 0.0155), ([(0.022, 0.05), (0.034, 0.02), (0.022, -0.012)], 0.0125))):
            S = spline([(u * s, v, 0) for u, v in L], n=17)[:, :2]; T = np.gradient(S, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1) * (w / 2 * np.interp(np.linspace(0, 1, 17), [0, 0.3, 0.7, 1], [0.12, 1, 0.8, 0.1]))[:, None]
            b.add(f"rune{s}{i}", cutout(at, [tuple(q) for q in S + N] + [tuple(q) for q in (S - N)[::-1]], 0.0135, 0.012, 0.02), SCROLL, "armR", fuse=False, surface="shell")
    lay("crownplate", [(-0.085, 0.178), (-0.045, 0.186), (0, 0.262), (0.045, 0.186), (0.085, 0.178), (0.03, 0.1), (0, 0.055), (-0.03, 0.1)], 0.018, RIM, 0.026, 0.025)
    iron(b, "ridgebar", outward(tube([at(np.zeros(1), np.array([v]), np.array([0.008]))[0] for v in (0.06, -0.02, -0.12, -0.2)], [0.0085, 0.0075, 0.007, 0.006], seg=6, per=3)), "armR", RIM)
    for i, (u, v, du, dv, L) in enumerate(((0.13, 0.182, 0.6, 1, 0.055), (-0.13, 0.182, -0.8, 0.8, 0.055), (0.15, 0.055, 1, 0.25, 0.038), (-0.15, 0.055, -1, 0.25, 0.038), (0.132, -0.06, 1, -0.2, 0.036), (-0.132, -0.06, -1, -0.2, 0.036), (0.086, -0.155, 1, -0.7, 0.032), (-0.086, -0.155, -1, -0.7, 0.032))):
        p = at(np.array([u]), np.array([v]), np.array([-0.008]))[0]; spike(b, f"sspike{i}", p, unit(*(x * du + z * dv + n * 0.25)), L, 0.0165, "armR")
    q = [(0.127, 0.12), (0.133, 0.0), (0.108, -0.098), (0.05, -0.19)]; bolts(b, "shieldbolts", [(at(np.array([u * s]), np.array([v]), np.array([0.0]))[0], n) for u, v in q for s in (1, -1)], "armR", 0.0075)
    b.add("grip", outward(tube([WRI + (0, -0.03, -0.02), (WRI + C) / 2 + (0, 0.02, 0), C - n * 0.03], [0.024, 0.022, 0.03], seg=10, per=3)), FLESH2, "armR", fuse=False)


def add_cape(b):
    """A torn red cape from under the back plate, in deep folds, its hem in rags."""
    nu, nv = 49, 15; u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij"); rs = np.random.RandomState(9)
    e = rs.uniform(0, 1, nu); hem = np.where(np.arange(nu) % 4 == 0, 0.045 + 0.035 * e, np.where(np.arange(nu) % 4 == 2, 0.135 + 0.055 * e, 0.095 + 0.03 * e)); hem[[0, -1]] = 0.02
    a = np.radians(76 + 208 * u); wide = 0.142 + 0.135 * v ** 0.9; deep = 0.125 + 0.115 * v; fold = 1 + 0.085 * np.sin(u * 2 * math.pi * 5.5 + 0.8) * v
    G = np.stack([np.sin(a) * wide * fold, 0.045 - np.cos(a) * deep * fold, 0.585 + (hem[:, None] - 0.585) * v], -1); G[..., 1] = np.maximum(G[..., 1], 0.035 + 0.0 * v); G[..., 0] += 0.03 * v
    f = np.sin(u * 2 * math.pi * 5.5 + 0.8) * v; C = srgb("#8E1D24") + (srgb("#C2333A") - srgb("#8E1D24")) * np.clip(0.4 + 0.6 * f, 0, 1)[..., None]; C = C * (1 - 0.35 * np.clip((v - 0.75) / 0.25, 0, 1))[..., None]
    sibling("hexmagistra").grid(b, "cape", G, C, "#5E141A", "body", thick=0.013, axis=(0, 0.045))


def add_plume(b):
    P = [(0.0, -0.142, 0.768), (0.0, -0.142, 0.85), (0.012, -0.09, 0.915), (0.04, 0.01, 0.93), (0.08, 0.12, 0.905), (0.115, 0.215, 0.83), (0.14, 0.28, 0.725), (0.165, 0.315, 0.63), (0.205, 0.33, 0.58), (0.245, 0.33, 0.59)]
    R = [0.03, 0.062, 0.08, 0.088, 0.09, 0.084, 0.068, 0.045, 0.024, 0.006]
    def tone(t, k, up):
        c = ramp(np.clip(0.55 + 0.45 * np.clip(up, -1, 1) + 0.35 * (k - 0.5), 0, 1), [(0, DEEP), (0.4, "#8A1C24"), (0.72, RED), (1, RED2)]); return np.clip(c, 0, 1)
    ch.plume(b, "plume", P, R, "head", tone, [(0.02 + 0.105 * i, 7, 0.45 * i) for i in range(8)], 0.24, 0.03, lean=0.3)


def lancelier(src, out):
    k = Kit(src, coat="shell"); b = Bird(k, 0.777, (0, 0, 0.094))
    for nm, *a in (("pelvis", (0, 0.02, 0.355), (0.105, 0.09, 0.075)), ("waist", (0, 0.0, 0.45), (0.093, 0.085, 0.09)), ("chest", (0, -0.03, 0.578), (0.148, 0.125, 0.105)), ("hump", (0, 0.045, 0.632), (0.158, 0.128, 0.105))):
        b.add(nm, ell(*a), FLESH, "body")
    trunk = b.skin(0.012); k.parts.clear()
    add_body(b); whole = b.skin(0.0105)
    add_armour(b, trunk); add_helmet(b, whole); add_pauldrons(b); add_legs(b); add_cape(b); add_plume(b)
    b.build(voxel=0.0105, smooth=4, band=0.008, wband=0.03)
    add_arms(b); add_vambraces(b); add_lance(b); add_shield(b)
    ob = b.build(voxel=0.0105, smooth=4, band=0.008, wband=0.03, name="arms"); ease(ob, {"arm": 0.6})
    # the coals of its eyes, in a slit under the visor's peak
    a, h = 0.031, 0.0225; E = [so.Face(whole, H + (0.037, -0.07, 0.008), (0.4, -0.9, 0.05), s) for s in (1, -1)]
    coal = lambda g: [(x * a * g, y * h * g) for x, y in [(-1.05, -0.55), (-0.5, 0.1), (0.1, 0.62), (0.7, 1.0), (1.05, 1.1), (1.1, 0.45), (0.8, -0.35), (0.2, -0.8), (-0.5, -0.85)]]
    fire = lambda u, v: ramp(np.clip(np.hypot((u + 0.1 * a) / a, (v + 0.05 * h) / h), 0, 1), [(0, "#FFF0A0"), (0.4, "#FFC23C"), (1, "#F27A14")])
    def lay(state):
        for f, sd in zip(E, "RL"):
            b.add("socket" + sd, cutout(f.at, coal(1.32), 0.0017, 0.008, 0.02), "#160E0C", "head", fuse=False)
            so.eye(b, f, "eye" + sd, state, [(coal(1.0), fire, (1.0, 0.6, 0.15), 0.0075)], (a, h), "#2A1712" if state == "Fierce" else "#F58A1E", brow=(0.12, 0.72), line=0.4, fine=0.02)
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    lancelier(*args())
