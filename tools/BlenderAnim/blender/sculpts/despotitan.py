# Despotitan (No. 2697 of our own, grown from Tyrantrum) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/despotitan.py -- <the export's Despotitan.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kalos/2697-Despotitan.jpg): Tyrantrum an emperor: it stands upright on bent
# legs, brown and muscled, its jaws shut on a row of teeth and hung all along with spikes of rock, a crown of crags on its
# brow over an ember of an eye; the white ruff has become a mane of plumes from the crown down the whole spine, two falls
# of it before the shoulders; crags on its shoulders, forearms, thighs and knees; a thick tail that swings up behind it in
# an armour of lapping stone scales.
# For others: shingle (rows of pointed stone scales lapped along a bending body) and plumes (a mane laid on a skin).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, boxy, spline, outward, sibling, args

cr = sibling("cranialith")
Bird, ramp, steady, lay_eyes, Rocks, tone = cr.Bird, cr.ramp, cr.steady, cr.lay_eyes, cr.Rocks, cr.tone
tuft = sibling("rimeripper").tuft

HIDE, LIT, DEEP = "#694A2B", "#8A6630", "#4B3625"
STONE, STONE2 = ("#655A49", "#8B7F6B", "#40372D"), ("#5B5043", "#7C705E", "#393128")
CLAW = ("#4A423A", "#746A5E", "#2C2621")
WHITE, SHADE, GREY, CORE = "#DEDBD4", "#BDB8B1", "#918B85", "#A9A49D"
INK, EMBER, EMBER2 = "#1A120E", "#F0882C", "#C8421C"

TAIL = [(0, 0.1, 0.3), (0.012, 0.2, 0.2), (0.06, 0.31, 0.135), (0.14, 0.4, 0.17), (0.19, 0.425, 0.28), (0.19, 0.39, 0.42), (0.18, 0.365, 0.54), (0.2, 0.395, 0.63), (0.235, 0.45, 0.675)]
TAILR = [0.125, 0.104, 0.084, 0.076, 0.07, 0.057, 0.042, 0.026, 0.006]
GROW = 1.14
CURL = np.array([0.1, 0.27, 0.42])                           # the middle of the tail's curl: its scales look toward it
MANE = [(0, -0.09, 0.765), (0, -0.01, 0.77), (0, 0.075, 0.71), (0, 0.125, 0.61), (0, 0.14, 0.5), (0, 0.15, 0.4), (0, 0.18, 0.32)]


def shingle(b, line, radii, inner, rows, metal, bone, arc=118, size=1.0, name="scale", seed=5, skip=0):
    """Pointed scales of stone lapped along a body: rows of (share of its length, how many across), over arc degrees
    either side of the way to inner, each scale lifted at its point over the next row."""
    n = 200; L = spline(line, n=n); r = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(radii)), radii); g = np.random.RandomState(seed); q = 0
    for i, (t, count) in enumerate(rows):
        j = int(t * (n - 1)); T = unit(*(L[min(j + 2, n - 1)] - L[max(j - 2, 0)])); w = inner - L[j]; w = unit(*(w - T * (w @ T))); S = np.cross(T, w)
        for c in range(count):
            a = math.radians(arc * (2 * (c + 0.5) / count - 1)); o = w * math.cos(a) + S * math.sin(a); x = np.cross(o, T)
            half = r[j] * math.radians(arc) / count * 1.32 * size; long = half * g.uniform(1.75, 2.15); j_ = g.uniform(0.9, 1.1, 8); k = g.uniform(0.85, 1.12); P = []
            at = lambda u, v, h: L[j] + o * (r[j] * (1 - 0.18 * (u / half) ** 2) + h) + x * u + T * v
            thick = half * 0.52 * k
            for u, v, h in ((-0.62, -0.6, 0.1), (0.62, -0.6, 0.1), (-1, 0.1, 0.35), (1, 0.1, 0.35), (-0.6, 0.62, 0.8), (0.6, 0.62, 0.8), (0.0, 1.12, 1.05), (0.0, 0.2, 1.05), (-0.45, 0.25, 0.95), (0.4, 0.05, 0.85)):
                P.append(at(u * half * j_[int(abs(u) * 4)], v * long * j_[int(abs(v) * 5)], thick * h))
            for u, v in ((-0.6, -0.6), (0.6, -0.6), (-0.9, 0.2), (0.9, 0.2), (0, 0.95)):
                P.append(at(u * half, v * long, -0.012 + (0.35 * thick if v > 0.5 else 0)))
            V, F = hull(P, 5.0); q += 1
            b.add(f"{name}{q}", (V, F), None, bone, tint=tone(V, F, metal) * g.uniform(0.86, 1.1), fuse=False, surface="shell")


def plumes(b, tree, rows, seed=9):
    """The mane: each plume lies on the skin where it is rooted, runs down and out along it and lifts only at its point.
    A row: (place on the spine, the way it falls, how far round, how many, length, width, bone)."""
    g = np.random.RandomState(seed); n = 0
    for i, (p, way, arc, count, L, w, bone) in enumerate(rows):
        for c in range(count):
            f = (2 * (c + 0.5 * (1 + 0.0 * i)) / count - 1) if count > 1 else 0.0
            a = math.radians(arc * f + g.uniform(-3, 3)); p0 = np.array(p, float); d0 = unit(*way)
            out = np.array([0, 1.0, 0.0]) - d0 * d0[1]; out = unit(*out) if np.linalg.norm(out) > 0.05 else np.array([0, 0, 1.0]); x = np.cross(d0, out)
            ray = out * math.cos(a) + x * math.sin(a); h = tree.ray_cast(Vector(p0 + ray * 0.19), Vector(-ray))
            if h[0] is None or np.linalg.norm(np.array(h[0]) - p0) < 0.012:
                continue
            q, m = np.array(h[0]), np.array(h[1]); d = d0 + ray * 0.05 + x * math.sin(a) * 0.32; d = unit(*(d - m * (d @ m) * 0.86))
            s = g.uniform(0.78, 1.25); d = unit(*(d + x * g.uniform(-0.16, 0.16) + m * g.uniform(0.0, 0.14)))
            tuft(b, f"plume{n}", q - m * 0.007, d, L * s, w * g.uniform(0.8, 1.12), m, [(0, GREY), (0.3, SHADE), (0.62, WHITE), (1, WHITE)], bone, flick=g.uniform(0.12, 0.27), thick=0.36); n += 1


def add_body(k):
    k.add("hips", ell((0, 0.045, 0.335), (0.132, 0.125, 0.115)), HIDE, "body")
    k.add("trunk", ell((0, 0.0, 0.44), (0.125, 0.105, 0.13), rot=(12, 0, 0)), HIDE, "body")
    k.add("breast", ell((0, -0.02, 0.55), (0.158, 0.112, 0.095), rot=(12, 0, 0)), HIDE, "body")
    k.add("pec", ell((0.056, -0.096, 0.553), (0.062, 0.042, 0.046), rot=(12, 0, 16)), HIDE, "body", mirror=True)
    for i, (z, y, r) in enumerate(((0.485, -0.092, 0.036), (0.435, -0.097, 0.034), (0.385, -0.092, 0.033))):
        k.add(f"abs{i}", ell((0.036, y, z), (0.038, 0.022, 0.026)), HIDE, "body", mirror=True)
    k.add("neck", tube([(0, -0.02, 0.6), (0, -0.075, 0.665), (0, -0.14, 0.695)], [0.108, 0.092, 0.08]), HIDE, "body")
    k.add("tail", tube(TAIL, TAILR), HIDE, "tail")
    k.add("mane", tube(MANE, [0.066, 0.098, 0.124, 0.124, 0.11, 0.084, 0.036]), CORE, "body")
    k.add("maneside", ell((0.065, 0.03, 0.69), (0.075, 0.075, 0.09)), CORE, "body", mirror=True)
    k.add("thigh", ell((0.137, 0.005, 0.292), (0.083, 0.112, 0.125), rot=(-24, 0, 8)), HIDE, "leg{s}", mirror=True)
    k.add("shin", tube([(0.17, -0.062, 0.222), (0.182, -0.028, 0.165), (0.183, 0.03, 0.11), (0.183, 0.018, 0.06)], [0.063, 0.056, 0.045, 0.047]), HIDE, "leg{s}", mirror=True)
    k.add("foot", ell((0.187, -0.022, 0.036), (0.062, 0.084, 0.036), deform=boxy(2.4)), HIDE, "leg{s}", mirror=True)
    for i, (dx, dy) in enumerate(((-0.044, 0.01), (0.0, 0.0), (0.044, 0.012))):
        k.add(f"toe{i}", tube([(0.187 + dx * 0.8, -0.07 + dy, 0.04), (0.188 + dx * 1.2, -0.122 + dy, 0.028)], [0.03, 0.0255]), HIDE, "leg{s}", mirror=True)
    # the head: a square crocodile's skull, the jaws shut
    k.add("skull", ell((0, -0.17, 0.722), (0.084, 0.088, 0.066)), HIDE, "head")
    k.add("muzzle", ell((0, -0.262, 0.694), (0.067, 0.09, 0.05), rot=(6, 0, 0), deform=boxy(2.7)), HIDE, "head")
    k.add("nose", ell((0.024, -0.318, 0.716), (0.03, 0.03, 0.028)), HIDE, "head", mirror=True)
    for i, (y, z) in enumerate(((-0.285, 0.732), (-0.258, 0.741))):
        k.add(f"ridge{i}", ell((0.026, y, z), (0.02, 0.0155, 0.0135)), DEEP, "head", mirror=True)
    k.add("lip", tube([(0.03, -0.345, 0.678), (0.062, -0.315, 0.676), (0.07, -0.25, 0.68)], [0.012, 0.0135, 0.011]), HIDE, "head", mirror=True)
    k.add("jaw", ell((0, -0.242, 0.632), (0.075, 0.106, 0.04), rot=(4, 0, 0), deform=boxy(2.9)), HIDE, "head")
    k.add("hinge", ell((0.062, -0.165, 0.668), (0.034, 0.05, 0.046)), HIDE, "head", mirror=True)
    k.add("lid", ell((0.05, -0.226, 0.752), (0.034, 0.05, 0.02), rot=(16, 18, -24)), HIDE, "head", mirror=True)


def paints(k):
    front = lambda P: inside(np.abs(P[:, 0]) - 0.09 + 0.12 * np.clip(0.44 - P[:, 2], 0, 0.2), 0.03) * inside(P[:, 1] + 0.055, 0.02) * inside(0.27 - P[:, 2], 0.03) * inside(P[:, 2] - 0.64, 0.02)
    k.paint(lambda P: 0.75 * front(P), LIT, on=["hips", "trunk", "breast", "pec", "abs", "neck"])
    k.paint(lambda P: 0.7 * inside(P[:, 2] - 0.655, 0.01) * inside(P[:, 1] + 0.12, 0.01), LIT, on=["jaw"])
    # the clefts of its muscles
    seam = lambda P: np.maximum.reduce([inside(np.abs(P[:, 2] - z - s * np.abs(P[:, 0])) - 0.0032, 0.003) * inside(np.abs(P[:, 0]) - x, 0.01) for z, s, x in ((0.505, 0.18, 0.125), (0.46, 0.05, 0.065), (0.41, 0.05, 0.062), (0.36, 0.1, 0.055))] + [inside(np.abs(P[:, 0]) - 0.0032, 0.003) * inside(0.355 - P[:, 2], 0.01) * inside(P[:, 2] - 0.6, 0.01)])
    k.paint(lambda P: 0.62 * seam(P) * inside(P[:, 1] + 0.05, 0.01), DEEP, on=["hips", "trunk", "breast", "pec", "abs"])
    k.paint(lambda P: 0.6 * smoothstep(0.16, 0.05, P[:, 2]), DEEP, on=["shin", "foot", "toe"])
    k.paint(lambda P: 0.45 * smoothstep(-0.02, 0.06, P[:, 1]), DEEP, on=["trunk", "breast", "hips"])
    L = spline(TAIL, n=80)
    def under(P):
        i = ((P[:, None] - L[None]) ** 2).sum(2).argmin(1); o = P - L[i]; w = CURL - L[i]; w = w / np.linalg.norm(w, axis=1, keepdims=True)
        return inside(-0.03 - (o * w).sum(1), 0.012)
    k.paint(under, STONE[2], on=["tail"])


def add_mane(b, tree):
    rows = []
    for p, way, arc, count, L, w, bone in (
            ((0, -0.125, 0.745), (0, 1, 0.6), 70, 5, 0.12, 0.054, "head"),
            ((0, -0.085, 0.745), (0, 1, 0.45), 88, 7, 0.14, 0.056, "head"),
            ((0, -0.04, 0.745), (0, 1, 0.3), 96, 7, 0.17, 0.06, "body"),
            ((0, 0.0, 0.735), (0, 1, 0.02), 104, 8, 0.18, 0.062, "body"),
            ((0, 0.035, 0.71), (0, 0.9, -0.45), 106, 8, 0.185, 0.064, "body"),
            ((0, 0.07, 0.665), (0, 0.7, -0.8), 102, 8, 0.185, 0.064, "body"),
            ((0, 0.1, 0.61), (0, 0.5, -1), 96, 7, 0.185, 0.064, "body"),
            ((0, 0.12, 0.55), (0, 0.4, -1), 90, 7, 0.18, 0.062, "body"),
            ((0, 0.128, 0.495), (0, 0.35, -1), 82, 6, 0.18, 0.06, "body"),
            ((0, 0.135, 0.445), (0, 0.4, -1), 72, 5, 0.17, 0.058, "body"),
            ((0, 0.14, 0.395), (0, 0.6, -1), 58, 4, 0.16, 0.054, "body")):
        rows.append((p, way, arc, count, L, w, bone))
    plumes(b, tree, rows)
    # the two falls before the shoulders
    st = [(0, GREY), (0.2, SHADE), (0.5, WHITE), (1, WHITE)]
    for i, (p, d, L, w) in enumerate((((0.082, -0.075, 0.72), (0.34, -0.12, -1), 0.17, 0.05), ((0.1, -0.045, 0.725), (0.42, -0.1, -1), 0.19, 0.056), ((0.088, -0.09, 0.66), (0.1, -0.2, -1), 0.15, 0.046), ((0.108, -0.06, 0.65), (0.2, -0.22, -1), 0.175, 0.05), ((0.12, -0.025, 0.71), (0.6, 0.1, -0.9), 0.18, 0.056))):
        tuft(b, f"fall{i}", p, d, L, w, (0.7, -0.7, 0.1), st, "body", flick=0.08, thick=0.42, mirror=True)


def add_head(b, tree, rocks):
    k = b.k
    # the crown: two tall crags over the brow, lesser ones round them, two blades swept back at each side
    for p, d, L, r, fl in (((0.024, -0.215, 0.768), (0.1, 0.1, 1), 0.098, 0.03, 0.8), ((0.052, -0.185, 0.77), (0.45, 0.3, 1), 0.07, 0.026, 0.8), ((0.0, -0.245, 0.765), (0, -0.15, 1), 0.046, 0.022, 0.9),
                           ((0.07, -0.145, 0.762), (0.85, 0.75, 0.75), 0.085, 0.028, 0.7), ((0.078, -0.13, 0.732), (1, 0.85, 0.3), 0.09, 0.027, 0.7), ((0.02, -0.16, 0.782), (0.15, 0.6, 1), 0.066, 0.028, 0.9)):
        rocks.spike(p, d, L, r, STONE, "head", sides=5, flat=fl, across=(1, 0, 0), mirror=p[0] > 0, blunt=0.12, name="crag")
    # the brows: a jagged shelf of rock that slopes to the nose
    for s in (1, -1):
        P = [np.array(q) * (s, 1, 1) for q in ((0.02, -0.29, 0.734), (0.024, -0.262, 0.758), (0.055, -0.252, 0.77), (0.097, -0.2, 0.786), (0.106, -0.175, 0.782), (0.084, -0.17, 0.768), (0.092, -0.21, 0.757), (0.056, -0.275, 0.735), (0.03, -0.24, 0.752))]
        rocks.put("brow", P, STONE, "head", merge=4.0)
    cast = lambda o, d: np.array(tree.ray_cast(Vector(o), Vector(unit(*d)))[0])
    # the mouth's line and the teeth over it
    P = [cast((x, -0.7, z), (0, 1, 0)) for x, z in ((0, 0.663), (0.03, 0.66), (0.052, 0.662))] + [cast((0.4, y, z), (-1, 0, 0)) for y, z in ((-0.27, 0.665), (-0.225, 0.668), (-0.185, 0.677))]
    for s in (1, -1):
        k.add(f"mouth{s}", outward(tube([p * (s, 1, 1) for p in P], [0.008, 0.008, 0.008, 0.008, 0.0075, 0.004], seg=7, per=3)), INK, "head", fuse=False)
    for i, (t, L, r) in enumerate(((1.0, 0.024, 0.0095), (2.2, 0.044, 0.0155), (3.0, 0.026, 0.0105), (3.5, 0.03, 0.0105), (4.0, 0.026, 0.01), (4.45, 0.022, 0.009))):
        q = P[int(t)] + (P[min(int(t) + 1, 5)] - P[int(t)]) * (t % 1)
        rocks.spike(q + (0, 0, 0.012), (0.12, -0.05, -1), L, r, ("#A79B86", "#CFC5B2", "#756B5B"), "head", mirror=True, blunt=0.1, name="tooth")
    k.decal((0.028, -0.346, 0.712), unit(0.6, -1, 0.35), (0.0105, 0.0065), INK, eps=0.003, mirror=True, rings=6, segs=24)
    # the row of rock along its jaw: a beard of crags at the chin, spikes back to the cheeks
    for p, d, L, r in (((0.0, -0.335, 0.625), (0, -0.25, -1), 0.05, 0.022), ((0.032, -0.33, 0.625), (0.15, -0.3, -1), 0.082, 0.026), ((0.06, -0.295, 0.622), (0.3, -0.1, -1), 0.066, 0.0215), ((0.066, -0.252, 0.62), (0.35, 0, -1), 0.05, 0.018), ((0.068, -0.215, 0.622), (0.4, 0.05, -1), 0.05, 0.019),
                       ((0.075, -0.17, 0.638), (0.75, 0.2, -0.85), 0.055, 0.02), ((0.088, -0.145, 0.662), (1, 0.45, -0.35), 0.062, 0.0205), ((0.088, -0.135, 0.692), (1, 0.6, 0.05), 0.058, 0.019)):
        rocks.spike(p, d, L, r, CLAW, "head", sides=6, mirror=p[0] > 0, blunt=0.1, name="jawspike")


def add_crags(b, tree, rocks):
    k = b.k
    for z, c in ((0.505, 0.042), (0.448, 0.034)):                                                  # the breast's two stones
        rocks.slab((0.0, -0.16, z), (0, 0, 1), 0.024, c, 0.016, STONE, "body", sides=6, tip=0.5, name="breast")
    # thighs: scales pointing up and back over the outer side; a great cap on each knee; scales down the shin
    for p, a, c in (((0.215, 0.05, 0.37), 0.027, 0.05), ((0.225, 0.075, 0.31), 0.027, 0.047), ((0.225, 0.01, 0.34), 0.026, 0.042), ((0.226, 0.03, 0.275), 0.025, 0.04), ((0.2, 0.095, 0.255), 0.022, 0.034)):
        rocks.slab(p, (0.05, 0.42, 1), a, c, 0.02, STONE, "leg{s}", sides=6, tip=0.6, tilt=0.42, mirror=True, name="thighscale")
    rocks.slab((0.18, -0.16, 0.222), (0.05, 0, 1), 0.043, 0.05, 0.026, STONE2, "leg{s}", sides=6, tip=0.45, tilt=0.3, mirror=True, jag=0.08, name="knee")
    rocks.slab((0.235, -0.09, 0.225), (0.05, 0.1, 1), 0.026, 0.036, 0.018, STONE2, "leg{s}", sides=6, tip=0.5, tilt=0.4, mirror=True, name="kneeside")
    for p, a in (((0.19, -0.12, 0.15), 0.026), ((0.225, -0.06, 0.14), 0.022), ((0.2, -0.07, 0.105), 0.02)):
        rocks.slab(p, (0, 0, 1), a, a * 1.2, 0.012, STONE2, "leg{s}", mirror=True, tip=0.3, name="shin")
    for i, dx in enumerate((-0.044, 0.0, 0.044)):
        x = 0.188 + dx * 1.25; y = -0.138 + (0.012 if i != 1 else 0)
        rocks.spike((x, y, 0.03), (dx * 3, -1, -0.38), 0.05, 0.022, CLAW, "leg{s}", sides=6, mirror=True, blunt=0.08, name="claw")
    shingle(b, TAIL, TAILR, CURL, [(0.1, 5), (0.165, 5), (0.23, 6), (0.295, 5), (0.36, 6), (0.415, 5), (0.465, 6), (0.515, 5), (0.565, 6), (0.615, 5), (0.665, 5), (0.71, 5), (0.755, 4), (0.8, 4), (0.845, 4), (0.885, 3)], STONE, "tail", size=1.12)
    rocks.spike(TAIL[-2], np.array(TAIL[-1]) - np.array(TAIL[-2]), 0.11, 0.029, STONE, "tail", sides=6, blunt=0.05, name="tailtip")


def add_arms(b):
    k = b.k
    k.add("shoulder", ell((0.17, -0.015, 0.565), (0.064, 0.066, 0.066)), HIDE, "arm{s}", mirror=True)
    k.add("arm", tube([(0.182, -0.012, 0.55), (0.214, 0.018, 0.47), (0.228, 0.0, 0.43), (0.225, -0.075, 0.39), (0.216, -0.112, 0.37)], [0.056, 0.05, 0.043, 0.041, 0.032]), HIDE, "arm{s}", mirror=True)
    k.add("palm", ell((0.212, -0.132, 0.354), (0.037, 0.034, 0.028)), HIDE, "arm{s}", mirror=True)
    tips = []
    for i, (dx, dy) in enumerate(((-0.033, 0.004), (0.002, -0.006), (0.036, 0.004))):
        a, c = np.array((0.212 + dx, -0.148 + dy, 0.342)), np.array((0.212 + dx * 1.35, -0.168 + dy, 0.302)); tips.append((a, c, dx))
        k.add(f"finger{i}", tube([a, c], [0.0155, 0.0135]), HIDE, "arm{s}", mirror=True)
    k.add("thumb", tube([(0.188, -0.112, 0.358), (0.163, -0.135, 0.328)], [0.0155, 0.0135]), HIDE, "arm{s}", mirror=True)
    tree = b.skin(0.0072, 3); r = Rocks(b, tree, 8)
    for a, c, dx in tips:
        r.spike(c + (0, -0.004, -0.006), (dx * 2, -0.25, -1), 0.042, 0.014, CLAW, "arm{s}", mirror=True, blunt=0.08, name="nail")
    r.spike((0.162, -0.137, 0.322), (-0.1, -0.35, -1), 0.034, 0.013, CLAW, "arm{s}", mirror=True, blunt=0.08, name="nail")
    # the shoulder's crag: a cap of boulders and three great spikes
    r.boulder((0.215, -0.025, 0.592), (0.046, 0.06, 0.05), STONE, "arm{s}", n=26, rough=0.1)
    q = b.k.parts.pop(); V = q["V"]; F = q["F"]; b.add("cap", (V, F), None, "arm{s}", tint=q["tint"], fuse=False, mirror=True, surface="shell")
    for p, d, L, w in (((0.21, 0.0, 0.62), (0.42, 0.35, 1), 0.125, 0.034), ((0.2, -0.05, 0.622), (0.25, -0.25, 1), 0.09, 0.028), ((0.225, 0.035, 0.605), (0.75, 0.8, 0.75), 0.1, 0.03), ((0.25, -0.015, 0.59), (1, 0.05, 0.55), 0.06, 0.025), ((0.24, 0.03, 0.565), (0.9, 0.8, -0.05), 0.06, 0.024)):
        r.spike(p, d, L, w, STONE, "arm{s}", sides=5, flat=0.8, mirror=True, blunt=0.08, name="shoulderspike")
    for p, a in (((0.245, -0.075, 0.57), 0.022), ((0.235, -0.075, 0.6), 0.02), ((0.255, -0.03, 0.545), 0.02)):
        r.slab(p, (0, -0.2, -1), a, a * 1.3, 0.012, STONE2, "arm{s}", mirror=True, tip=0.3, name="shoulderslab")
    for p, a, c in (((0.27, 0.03, 0.44), 0.024, 0.042), ((0.265, -0.005, 0.415), 0.024, 0.04), ((0.262, -0.045, 0.39), 0.022, 0.036), ((0.25, 0.045, 0.4), 0.021, 0.036), ((0.245, -0.09, 0.355), 0.019, 0.028)):
        r.slab(p, (0.28, 0.9, 0.75), a, c, 0.019, STONE, "arm{s}", sides=6, tip=0.65, tilt=0.55, mirror=True, name="armscale")


EYE = [(-1.0, -0.3), (-0.4, 0.05), (1.0, 0.62), (1.0, -0.05), (0.7, -0.6), (0.1, -0.85), (-0.6, -0.72)]


def look(u, v):
    r = np.hypot(u + 0.05, v + 0.12); c = np.tile(srgb(EMBER2), (len(u), 1)); c[r < 0.62] = srgb(EMBER); c[np.hypot((u + 0.05) / 0.16, (v + 0.12) / 0.46) < 1] = srgb(INK)
    c[np.hypot(u - 0.28, v - 0.08) < 0.13] = srgb("#FFE9B8")
    return c


def despotitan(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(k); paints(k)
    tree = b.skin(0.0087, 3); rocks = Rocks(b, tree)
    add_head(b, tree, rocks)
    big = b.grow((0, -0.09, 0.69), GROW)                      # the head a seventh larger, eyes, nostrils and all
    for d in k.decals:
        d["c"] = big(d["c"]); d["half"] = tuple(GROW * h for h in d["half"])
    tree = rocks.tree = b.skin(0.0087, 3)
    add_crags(b, tree, rocks); add_mane(b, tree)
    b.build(voxel=0.0087, smooth=3, band=0.008)
    N = [unit(0.74 * s, -0.68, 0.06) for s in (1, -1)]
    E = [(steady(k, big((0.074 * s, -0.232, 0.732)), n, reach=0.0024), n) for s, n in zip((1, -1), N)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.031, 0.0275), EYE, look, HIDE, INK, rimwide=1.32, shut=0.98, line=0.17, rings=30, segs=72))
    add_arms(b)
    b.build(voxel=0.0087, smooth=3, name="arms")
    k.export(out)


if __name__ == "__main__":
    despotitan(*args())
