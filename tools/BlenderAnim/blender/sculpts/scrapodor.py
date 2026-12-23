# Scrapodor (ours, No. 2569, from Garbodor) sculpted on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/scrapodor.py -- <the export's Scrapodor.glb> <out.glb>
# From its drawing: Garbodor's heap hammered into a hulk of scrap: a hunched barrel of a body in bent, riveted, rusting
# plates over a dark frame, a low helmet with a visor in which two green eyes burn, great shoulder guards, one arm ending in
# a digger's yellow scoop and the other in a steel claw, short plated legs with old tyres at one foot; out of its hump a
# crown of pipes of every size, some still smoking; bottle caps, hoses and green slime over it all. Kept of Garbodor: the
# hump, the unlike arms, the pipes, the round spots of colour (its bottle caps now).
# The scoop is on +X, where the front camera sees it (the drawing has it on the other side).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, lathe, sheet, slab, torus, srgb, inside, smoothstep, unit, boxy, spline, outward, axes, sibling, args

ph = sibling("pharaurum"); Bird, ramp, cutout, tone, cast_on, eyes5, tress, pg = ph.Bird, ph.ramp, ph.cutout, ph.tone, ph.cast_on, ph.eyes5, ph.tress, ph.pg
normals = sibling("atlascross").normals
slabbox = sibling("dotakuron").slabbox

FRAME = "#332E2B"
STEEL, OLD, PALE = ("#515450", "#7C807A", "#2B2A28"), ("#43413E", "#63625E", "#242220"), ("#6B6F6B", "#9A9E98", "#3E3E3C")
RUST, RUST2 = ("#774229", "#985A38", "#412418"), "#5E3222"
SCOOP = ("#A8732A", "#D29E48", "#643E1A")
GREEN, SLIME = "#8CFF30", "#74C832"
CAPS = {"p": "#7A5AB0", "o": "#C8582E", "g": "#3E9A5E", "t": "#4A90A0", "r": "#B83848", "s": "#9AA2A4"}


def patchy(V, F, metal, rust, seed, rusty=RUST):
    """Old metal in three tones, eaten by rust in patches of its own places; rust 0 to 1."""
    s = seed * 1.7; q = np.sin(V[:, 0] * 33 + s) + np.sin(V[:, 2] * 29 + V[:, 1] * 21 + 2 * s) + 0.7 * np.sin(V[:, 1] * 41 - V[:, 2] * 37 + 3 * s) + 0.35 * np.sin(V[:, 0] * 120 + V[:, 2] * 95)
    r = smoothstep(1.5 - 2.2 * rust, 1.75 - 2.2 * rust, q)[:, None]
    return tone(V, F, metal) * (1 - r) + tone(V, F, rusty) * r


def scrap(b, name, shape, bone, metal=STEEL, rust=0.35, seed=0, mirror=False):
    V, F = outward(shape); b.add(name, (V, F), None, bone, tint=patchy(V, F, metal, rust, seed), fuse=False, mirror=mirror, surface="metal")


def studs(b, name, places, bone, r=0.0068, colour=PALE):
    V, F = [], []
    for p, n in places:
        v, f = lathe(p, n, [(0, -0.004), (r, -0.004), (r * 0.95, r * 0.35), (r * 0.55, r * 0.75), (0, r * 0.85)], seg=8); F += [[i + len(V) for i in q] for q in f]; V += v.tolist()
    V, F = outward((np.array(V), F)); b.add(name, (V, F), None, bone, tint=tone(V, F, colour), fuse=False, surface="metal")


S = pg.around([0.18, 0.26, 0.36, 0.47, 0.58, 0.68, 0.77, 0.84, 0.88], [0.13, 0.195, 0.235, 0.24, 0.25, 0.255, 0.22, 0.15, 0.08], [0.11, 0.165, 0.2, 0.2, 0.205, 0.215, 0.19, 0.14, 0.08], cy=0.035)


def on_s(a, z, h=0.0):
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float))
    return S(a, z) + pg.outer(S, a, z) * np.broadcast_to(h, a.shape)[..., None]


class Limb:
    """A stretch of an arm or a leg to hang plates on: at(u, v, lift), u degrees round it from the side it shows, v along it."""

    def __init__(self, A, B, r0, r1, out):
        self.A, B = np.array(A, float), np.array(B, float); self.L = np.linalg.norm(B - self.A); self.d = unit(*(B - self.A)); o = np.array(out, float)
        self.o = unit(*(o - self.d * (o @ self.d))); self.x = np.cross(self.d, self.o); self.r0, self.r1 = r0, r1

    def at(self, u, v, h):
        a = np.radians(np.ravel(u)); v = np.ravel(v); r = self.r0 + (self.r1 - self.r0) * v + np.ravel(np.broadcast_to(h, a.shape))
        return self.A + self.d * (v * self.L)[:, None] + (self.o * np.cos(a)[:, None] + self.x * np.sin(a)[:, None]) * r[:, None]

    def plate(self, b, name, u0, u1, v0, v1, bone, lift=0.012, metal=STEEL, rust=0.35, seed=0, skew=0.06, rivets=True):
        rs = np.random.RandomState(seed); j = lambda: rs.uniform(-skew, skew); m = (u0 + u1) / 2
        O = [(u0, v0 + j()), (m, v0 + j()), (u1, v0 + j()), (u1 + j() * 90, v1 + j()), (m, v1 + j()), (u0, v1 + j())]
        g = lambda u, v, h: self.at(np.ravel(u) * 100, v, h)
        scrap(b, name, cutout(g, [(u / 100, v) for u, v in O], lift, 0.022, 0.22), bone, metal, rust, seed)
        if rivets:
            P = [(u0 + (u1 - u0) * f, v0 + (v1 - v0) * w) for f in (0.14, 0.86) for w in (0.2, 0.8)]
            studs(b, name + "s", [(self.at([u], [v], [lift])[0], self.at([u], [v], [lift + 0.02])[0] - self.at([u], [v], [lift])[0]) for u, v in P], bone, 0.0058)


def torso_plate(b, name, O, lift, metal=STEEL, rust=0.35, seed=0, rivets=(), bone="body"):
    scrap(b, name, cutout(on_s, O, lift, 0.03, 9.0), bone, metal, rust, seed)
    if len(rivets):
        studs(b, name + "s", [(on_s(a, z, lift), pg.outer(S, a, z)) for a, z in rivets], bone)


def add_torso(b):
    zs = np.linspace(0.345, 0.63, 7)                                            # its ends are rounded by their own radius
    b.add("barrel", ph.loft([((0, 0.035, z), (1, 0, 0), (0, -1, 0), float(S(90, z)[0]) - 0.008, float(0.035 - S(0, z)[1]) - 0.008) for z in zs], seg=28, per=3, n=2.0), FRAME, "body")
    b.add("hump", ell((0, 0.035, 0.74), (0.2, 0.17, 0.105)), FRAME, "body")
    b.add("neck", tube([(0, -0.08, 0.66), (0, -0.2, 0.665)], [0.1, 0.075]), FRAME, "head")
    b.add("thigh", tube([(0.115, 0.02, 0.26), (0.155, -0.01, 0.17), (0.17, 0.0, 0.08)], [0.082, 0.066, 0.06]), FRAME, "leg{s}", mirror=True)
    b.add("sock", tube([(0.255, 0.03, 0.63), (0.31, 0.02, 0.59)], [0.1, 0.085]), FRAME, "body", mirror=True)
    # the breast: two great bent plates, smaller ones under them, a rusted door and a grille
    torso_plate(b, "pecR", [(3, 0.60), (6, 0.485), (32, 0.455), (62, 0.50), (66, 0.60), (40, 0.635)], 0.03, STEEL, 0.36, 1, [(8, 0.58), (12, 0.50), (56, 0.52), (58, 0.60), (34, 0.475)])
    torso_plate(b, "pecL", [(-3, 0.60), (-5, 0.478), (-34, 0.45), (-62, 0.505), (-66, 0.60), (-40, 0.635)], 0.03, STEEL, 0.3, 4, [(-8, 0.58), (-10, 0.495), (-56, 0.525), (-58, 0.60), (-34, 0.47)])
    torso_plate(b, "ribL", [(-2, 0.475), (-3, 0.40), (-26, 0.37), (-48, 0.40), (-50, 0.475)], 0.017, PALE, 0.2, 7, [(-8, 0.42), (-44, 0.42)])
    torso_plate(b, "ribR", [(1, 0.48), (2, 0.405), (26, 0.38), (54, 0.41), (55, 0.48)], 0.018, RUST, 0.1, 9, [(8, 0.42), (48, 0.425)])
    torso_plate(b, "door", [(-36, 0.415), (-30, 0.245), (-4, 0.225), (0, 0.40), (-16, 0.375)], 0.031, RUST, 0.0, 12, [(-30, 0.37), (-26, 0.27), (-8, 0.25), (-6, 0.37)])
    torso_plate(b, "grillback", [(2, 0.40), (4, 0.25), (34, 0.25), (38, 0.39)], 0.008, ("#2A2826", "#34322F", "#1C1A19"), 0.0, 3)
    for i in range(5):
        for s in (1, -1):
            a = 7 + i * 6.2; O = [(a - 1.1, 0.258), (a + 1.1, 0.258), (min(max(a + s * 9, 5), 37) + 1.1, 0.385), (min(max(a + s * 9, 5), 37) - 1.1, 0.385)]
            b.add(f"wire{i}{s}", cutout(on_s, O, 0.0125 + 0.002 * s, 0.01, 12.0), "#6E6C68", "body", fuse=False, surface="metal")
    torso_plate(b, "hipR", [(40, 0.40), (38, 0.25), (72, 0.24), (76, 0.39)], 0.017, STEEL, 0.42, 15, [(45, 0.27), (68, 0.27), (45, 0.37)])
    torso_plate(b, "hipL", [(-42, 0.37), (-38, 0.24), (-72, 0.24), (-78, 0.38)], 0.017, STEEL, 0.38, 18, [(-45, 0.27), (-68, 0.27)])
    torso_plate(b, "groin", [(-26, 0.245), (-14, 0.185), (14, 0.185), (26, 0.245)], 0.024, OLD, 0.3, 20, [(-16, 0.225), (16, 0.225), (0, 0.2)])
    for i, (a0, a1, m, r) in enumerate(((80, 128, STEEL, 0.5), (132, 176, RUST, 0.1), (180, 226, STEEL, 0.35), (230, 280, OLD, 0.5))):
        torso_plate(b, f"seat{i}", [(a0, 0.255), (a0 + 4, 0.185), (a1 - 4, 0.18), (a1, 0.255)], 0.014 + 0.006 * (i % 2), m, r, i + 24, [(a0 + 8, 0.232), (a1 - 8, 0.232)])
    # the flanks and the back, plate over plate
    n = 0
    for z0, z1, A in ((0.235, 0.40, (80, 122, 164, 206, 246, 282)), (0.37, 0.52, (58, 92, 134, 178, 224, 264, 302)), (0.49, 0.645, (70, 112, 160, 206, 250, 290))):
        for i, (a0, a1) in enumerate(zip(A, A[1:])):
            rs = np.random.RandomState(n + 30); j = lambda k: rs.uniform(-k, k)
            O = [(a0 + 1 + j(3), z0 + j(0.018)), (a1 - 1 + j(3), z0 + j(0.018)), (a1 - 1 + j(4), z1 + j(0.018)), ((a0 + a1) / 2, z1 + j(0.02)), (a0 + 1 + j(4), z1 + j(0.018))]
            torso_plate(b, f"back{n}", O, 0.012 + 0.009 * (n % 3), (STEEL, OLD, RUST, STEEL, PALE)[n % 5], (0.4, 0.3, 0.0, 0.5, 0.25)[n % 5], n + 30, [(a0 + 6, z0 + 0.03), (a1 - 6, z0 + 0.03), (a0 + 6, z1 - 0.03), (a1 - 6, z1 - 0.03)]); n += 1
    # the hump: long bent sheets over the back of the neck and the shoulders
    for i, (a0, a1, z0, z1, m, r) in enumerate(((40, 84, 0.655, 0.85, STEEL, 0.42), (86, 134, 0.64, 0.855, RUST, 0.0), (137, 178, 0.645, 0.86, STEEL, 0.45), (182, 226, 0.64, 0.86, OLD, 0.4), (229, 273, 0.645, 0.855, STEEL, 0.3), (276, 320, 0.655, 0.85, RUST, 0.05), (-38, 38, 0.735, 0.862, STEEL, 0.36))):
        O = [(a0, z0), ((a0 + a1) / 2, z0 - 0.012), (a1, z0), (a1, z1), (a0, z1)]
        torso_plate(b, f"hump{i}", O, 0.016 + 0.007 * (i % 2), m, r, i + 50, [(a0 + 6, z0 + 0.02), (a1 - 6, z0 + 0.02), (a0 + 6, z1 - 0.05), (a1 - 6, z1 - 0.05)])
    scrap(b, "lid", lathe((0, 0.035, 0.85), (0, 0, 1), [(0, 0), (0.15, 0), (0.13, 0.026), (0.07, 0.042), (0, 0.046)], seg=20), "body", STEEL, 0.4, 61)
    # shoulder guards: three bent straps each, one over the other
    for s in (1, -1):
        c = np.array([0.255 * s, 0.03, 0.62])
        def dome(u, v, h, c=c, s=s):
            a, e = np.radians(np.ravel(u) * 100), np.radians(np.ravel(v) * 100); d = np.stack([s * np.cos(e) * np.cos(a), -np.cos(e) * np.sin(a), np.sin(e)], -1)
            return c + d * (np.array([0.13, 0.145, 0.13]) + np.ravel(np.broadcast_to(h, a.shape))[:, None])
        for i, (e0, e1, w, h, m, r) in enumerate(((-0.12, 0.34, 0.95, 0.018, STEEL, 0.45), (0.28, 0.72, 1.05, 0.03, RUST, 0.0), (0.66, 1.2, 1.15, 0.018, STEEL, 0.4))):
            if s < 0:
                m, r = ((OLD, 0.35), (STEEL, 0.25), (RUST, 0.05))[i]
            O = [(-w, e0), (-w * 0.5, e0 - 0.04), (w * 0.5, e0 - 0.04), (w, e0), (w * 0.94, e1), (-w * 0.94, e1)]
            scrap(b, f"guard{s}{i}", cutout(dome, O, h, 0.03, 0.22), "body", m, r, 70 + i + 5 * (s < 0))
            studs(b, f"guards{s}{i}", [(dome([u], [e0 + 0.07], [h])[0], dome([u], [e0 + 0.07], [h + 0.02])[0] - dome([u], [e0 + 0.07], [h])[0]) for u in (-0.75, -0.3, 0.3, 0.75)], "body")


def pipe(b, name, base, d, L, r, bone="body", kind=0, seed=0, rust=0.6, bend=None):
    """A length of old pipe, open at its end: 0 plain, 1 with a flange, 2 of two widths; bend turns its end that way."""
    base, d = np.array(base, float), unit(*d)
    if bend is not None:
        e = unit(*bend); P = [base, base + d * L * 0.6, base + d * L * 0.86 + e * L * 0.05, base + d * L * 0.98 + e * L * 0.24]
        scrap(b, name, tube(P, [r] * 4, seg=12, per=5), bone, OLD, rust, seed); q, f = P[-1], unit(*(P[-1] - P[-2]))
        scrap(b, name + "f", lathe(q - f * r * 0.4, f, [(0, 0), (r * 1.28, 0), (r * 1.28, r * 1.15), (r * 0.85, r * 1.2), (r * 0.8, r * 0.7), (0, r * 0.7)], seg=14), bone, STEEL, rust * 0.8, seed + 1); end, f2 = q + f * r * 0.78, f
        b.add(name + "bore", lathe(q + f * r * 0.3, f, [(0, 0), (r * 0.8, 0), (r * 0.8, r * 0.02), (0, r * 0.02)], seg=14), "#141210", bone, fuse=False, surface="metal"); return q + f * r, f
    rows = {0: [(r, 0), (r, L), (r * 0.78, L), (r * 0.74, L - r * 0.9)], 1: [(r, 0), (r, L - r * 1.3), (r * 1.36, L - r * 1.25), (r * 1.36, L), (r * 0.9, L), (r * 0.86, L - r)], 2: [(r * 1.25, 0), (r * 1.25, L * 0.42), (r * 0.98, L * 0.44), (r * 0.98, L * 0.7), (r * 1.2, L * 0.71), (r * 1.2, L), (r * 0.92, L), (r * 0.88, L - r)]}[kind]
    P = [(0, 0)]
    for (r0, h0), (r1, h1) in zip(rows, rows[1:]):
        m = max(int(abs(h1 - h0) / 0.02), 1); P += [(r0 + (r1 - r0) * i / m, h0 + (h1 - h0) * i / m) for i in range(m)]
    P += [rows[-1], (0, rows[-1][1])]
    scrap(b, name, lathe(base, d, P, seg=14), bone, OLD if kind != 2 else STEEL, rust, seed)
    b.add(name + "bore", lathe(base, d, [(0, rows[-1][1]), (rows[-1][0], rows[-1][1] + 0.001), (0, rows[-1][1] + 0.004)], seg=14), "#141210", bone, fuse=False, surface="metal")
    return base + d * L, d


def fume(b, name, p, d, L, w, tones, seed=0):
    """A short curl of fumes held to a pipe's mouth."""
    p, d = np.array(p, float), unit(*d); x = unit(0.85, 0.52, 0); P = [p - d * 0.008, p + d * L * 0.3 + x * L * 0.1, p + d * L * 0.62 - x * L * 0.12, p + d * L + x * L * 0.16]
    V, F = outward(tube(P, [w * 0.55, w, w * 0.8, w * 0.12], seg=9, per=4)); t = np.clip((V - p) @ d / L, 0, 1); b.add(name, (V, F), None, "body", tint=ramp(t, [(0, tones[0]), (0.55, tones[1]), (1, tones[2])]), fuse=False, glow=(0.3, 0.45, 0.3))


def add_crown(b):
    """The crown of pipes, out of the hump in a fan, the tallest at its middle."""
    e = {}
    for i, (p, d, L, r, kind, bend, rust) in enumerate((((0.05, 0.03, 0.85), (0.06, 0.05, 1), 0.185, 0.034, 2, None, 0.62), ((-0.105, 0.03, 0.81), (-0.22, 0.05, 1), 0.165, 0.033, 1, None, 0.55), ((-0.045, 0.1, 0.84), (-0.1, 0.25, 1), 0.16, 0.019, 0, (-1, 0.1, 0.4), 0.7), ((0.12, 0.07, 0.82), (0.34, 0.12, 1), 0.185, 0.024, 0, (0.8, -0.1, 0.8), 0.75), ((0.185, 0.05, 0.765), (0.55, 0.05, 1), 0.18, 0.022, 0, (1, -0.2, 0.1), 0.2), ((-0.185, 0.04, 0.755), (-0.62, 0.0, 1), 0.13, 0.024, 0, None, 0.7), ((0.0, 0.15, 0.80), (0.05, 0.75, 1), 0.12, 0.026, 1, None, 0.6), ((0.1, 0.16, 0.77), (0.35, 0.95, 0.9), 0.1, 0.021, 0, None, 0.65), ((-0.1, 0.16, 0.76), (-0.4, 0.95, 0.9), 0.1, 0.023, 0, None, 0.5), ((0.055, -0.1, 0.8), (0.1, -0.5, 1), 0.075, 0.021, 0, None, 0.4))):
        e[i] = pipe(b, f"pipe{i}", p, d, L * 1.12, r * 1.16, kind=kind, seed=i + 90, bend=bend, rust=rust)
    e["r"] = pipe(b, "pipeR", (0.325, 0.02, 0.7), (0.5, 0.0, 1), 0.105, 0.024, seed=101, rust=0.6)
    e["l"] = pipe(b, "pipeL", (-0.33, 0.05, 0.69), (-0.9, 0.3, 0.5), 0.07, 0.019, seed=102, rust=0.5)
    fume(b, "fumeA", e[0][0], (0.85, 0.35, 0.5), 0.085, 0.036, ("#7CC832", "#9A5CB4", "#B07CC4"))
    fume(b, "fumeB", e["r"][0], (0.75, 0.1, 0.65), 0.095, 0.021, ("#7CC832", "#8ED84A", "#A8E070"))
    fume(b, "fumeC", e[5][0], (-0.7, 0.1, 0.6), 0.085, 0.022, ("#8A4EA8", "#9A5CB4", "#B07CC4"))


HC = np.array([0, -0.235, 0.672])


def add_head(b):
    """The helmet, loose steel round a dark face in a mesh of its own where the eyes lie."""
    b.add("face", ell(HC + (0, 0.0, 0), (0.092, 0.088, 0.095), deform=boxy(3.2)), "#1C1D18", "head", surface="metal")
    def h_at(u, v, h):                                       # the helmet: u hundreds of degrees round from the front, v height
        a = np.radians(np.ravel(u) * 100); z = np.ravel(v); t = np.clip(z / 0.112, -1, 1); r = (1 - np.abs(t) ** 2.6) ** (1 / 2.6); h = np.ravel(np.broadcast_to(h, a.shape)); c, s = np.cos(a), np.sin(a); e = (np.abs(c) ** 2.8 + np.abs(s) ** 2.8) ** (-1 / 2.8)
        return HC + np.stack([(0.1 * r + h) * s * e, -(0.098 * r + h) * c * e, z + h * t], -1)
    for i, (O, l, m, r) in enumerate((([(-1.12, 0.036), (-0.45, 0.034), (0.45, 0.034), (1.12, 0.036), (1.05, 0.108), (0.0, 0.108), (-1.05, 0.108)], 0.012, STEEL, 0.4), ([(1.06, -0.085), (1.8, -0.07), (2.54, -0.085), (2.6, 0.108), (1.8, 0.11), (1.0, 0.108)], 0.009, OLD, 0.4), ([(0.62, -0.09), (1.16, -0.08), (1.18, 0.04), (0.78, 0.036)], 0.016, STEEL, 0.5), ([(-0.62, -0.09), (-1.16, -0.08), (-1.18, 0.04), (-0.78, 0.036)], 0.016, STEEL, 0.4))):
        scrap(b, f"helm{i}", cutout(h_at, O, l, 0.02, 0.16), "head", m, r, 110 + i)
    scrap(b, "topcap", ell(HC + (0, 0.008, 0.088), (0.082, 0.08, 0.034), deform=boxy(2.8), sub=3), "head", OLD, 0.45, 118)
    scrap(b, "ridge", hull([HC + np.array(q) for q in ((-0.03, -0.09, 0.075), (0.012, -0.095, 0.078), (-0.03, -0.06, 0.128), (0.014, -0.06, 0.13), (-0.028, 0.06, 0.126), (0.014, 0.06, 0.126), (-0.03, 0.08, 0.07), (0.014, 0.08, 0.07))]), "head", RUST, 0.0, 119)
    # the visor's frame, and a bar between the eyes and at each side
    scrap(b, "visor", tube([h_at([u], [0.045], [0.02])[0] for u in np.linspace(-0.95, 0.95, 11)], [0.0105] * 11, seg=8, per=3), "head", ("#4A4E58", "#7C828E", "#2A2C32"), 0.0, 120)
    for i, u in enumerate((-0.0,)):
        scrap(b, f"bar{i}", tube([h_at([u], [z], [0.014])[0] for z in (0.045, 0.01, -0.035)], [0.0075] * 3, seg=7, per=3), "head", ("#4A4E58", "#7C828E", "#2A2C32"), 0.0, 121)
    # the jaw: a broken plate like a row of blunt teeth, with a mouth of scrap
    scrap(b, "jaw", cutout(h_at, [(-0.8, -0.03), (-0.55, -0.022), (-0.42, -0.044), (-0.24, -0.036), (-0.12, -0.052), (0.1, -0.05), (0.24, -0.032), (0.4, -0.044), (0.56, -0.02), (0.8, -0.03), (0.72, -0.1), (0.3, -0.108), (-0.3, -0.108), (-0.72, -0.1)], 0.026, 0.02, 0.12), "head", RUST, 0.05, 123)
    scrap(b, "chin", cutout(h_at, [(-0.4, -0.07), (0.36, -0.066), (0.4, -0.088), (0.1, -0.082), (0.05, -0.1), (-0.36, -0.1)], 0.036, 0.014, 0.12), "head", STEEL, 0.3, 125)
    b.build(name="face", voxel=0.007, smooth=3)
    n = unit(0.12, -1, 0.0)
    return [(HC + (0.044 * s, -0.085, 0.004), n * (s, 1, 1)) for s in (1, -1)]


def box(c, d, w, hd, hw, ht):
    """A chamfered block: middle, the way it runs, the way its broad side looks, and its half sizes along each."""
    d = unit(*d); w = np.array(w, float); w = unit(*(w - d * (w @ d))); return slabbox(np.array(c, float), d, np.cross(d, w), w, hd, hw, ht)


def add_scoop(b, at, bone):
    """The digger's scoop: a curved back, two cheeks, four teeth, hung from two lugs at a place."""
    x, o = unit(0.99, 0.1, 0), np.array(at, float); q = math.radians(16); f0 = np.cross((0, 0, 1.0), -x); f0 = f0 if f0[1] < 0 else -f0      # square to the front, its teeth swung forward
    n, up = f0 * math.cos(q) + np.array([0, 0, math.sin(q)]), np.array([0, 0, math.cos(q)]) - f0 * math.sin(q)
    prof = spline([(-0.075, -0.012, 0), (0.0, 0.012, 0), (0.07, -0.02, 0), (0.105, -0.095, 0), (0.085, -0.175, 0), (0.02, -0.232, 0)], n=17)[:, :2]; W = 0.125
    P = lambda u, f, h: o + x * u + n * f + up * h
    V, F = outward(sheet(lambda u, v: (lambda i: o + x * ((v - 0.5) * 2 * W)[..., None] + n * np.interp(i, np.arange(17), prof[:, 0])[..., None] + up * np.interp(i, np.arange(17), prof[:, 1])[..., None])(u * 16), 25, 17, 0.017))
    z = (V - o)[:, 2]; s = (V - o) @ x; drip = smoothstep(-0.012, 0.012, -z - 0.088 + 0.03 * np.sin(s * 48) + 0.018 * np.sin(s * 95 + 1))[:, None]; top = smoothstep(-0.012, 0.008, -0.03 + z + 0.02 * np.sin(s * 60 + 2))[:, None] * 0.7
    c = tone(V, F, SCOOP) * (1 - drip) + tone(V, F, ("#7A4A2A", "#9A6438", "#442818")) * drip; c = c * (1 - top) + srgb("#8A5428") * top
    b.add("scoop", (V, F), None, bone, tint=c, fuse=False, surface="metal")
    for s in (1, -1):
        O = [tuple(q) for q in prof] + [(-0.05, -0.18), (-0.082, -0.09)]
        V, F = outward(slab(O, o + x * s * W, n, up, 0.017)); b.add(f"cheek{s}", (V, F), None, bone, tint=patchy(V, F, SCOOP, 0.4, 7 + s, ("#7A4A2A", "#9A6438", "#442818")), fuse=False, surface="metal")
        scrap(b, f"lug{s}", hull([P(s * 0.045 + e, f, h) for e in (-0.011, 0.011) for f, h in ((-0.045, 0.0), (0.045, 0.0), (0.032, 0.03), (0.0, 0.048), (-0.032, 0.032))]), bone, SCOOP, 0.3, 9)
        studs(b, f"pin{s}", [(P(s * 0.057, 0.0, 0.028), x * s)], bone, 0.013)
    b.add("dark", hull([P(u, f, h) for u in (-W, W) for f, h in ((-0.045, -0.012), (0.01, -0.01), (0.06, -0.05), (0.07, -0.1), (0.05, -0.16), (0.015, -0.21), (-0.02, -0.16), (-0.05, -0.08))]), "#3A2A1C", bone, fuse=False, surface="metal")
    for i, u in enumerate((-0.098, -0.033, 0.033, 0.098)):
        scrap(b, f"tooth{i}", hull([P(u + a * 0.021, f, h) for a in (1, -1) for f, h in ((0.055, -0.2), (0.015, -0.212))] + [P(u + a * 0.014, -0.03, -0.285) for a in (1, -1)] + [P(u + a * 0.021, 0.024, -0.252) for a in (1, -1)]), bone, OLD, 0.35, 20 + i)


def add_arms(b):
    """Both arms in a mesh of their own, so that no skin is dragged between them and the barrel."""
    # +X: a short arm of pistons to the scoop
    A, E, W = np.array([0.30, 0.015, 0.60]), np.array([0.365, -0.02, 0.485]), np.array([0.40, -0.075, 0.385])
    b.add("armR", tube([A, E, W, W + (0.004, -0.02, -0.05)], [0.075, 0.06, 0.055, 0.03]), FRAME, "armR")
    u = Limb(A, E, 0.072, 0.066, (1, -0.75, 0.2)); u.plate(b, "upR", -78, 80, 0.1, 0.98, "armR", 0.016, STEEL, 0.45, 131)
    f = Limb(E + (0.004, -0.004, -0.012), W + (0.004, -0.014, -0.03), 0.066, 0.07, (0.7, -1, 0.2)); f.plate(b, "foreR", -96, 60, 0.02, 0.62, "armR", 0.022, STEEL, 0.32, 133); f.plate(b, "foreR2", -60, 100, 0.5, 1.02, "armR", 0.03, RUST, 0.0, 135); f.plate(b, "foreR3", 100, 230, 0.05, 0.95, "armR", 0.014, OLD, 0.5, 136)
    b.add("elbowR", outward(torus(E + (0.05, -0.05, -0.005), (0.7, -0.7, 0.1), 0.022, 0.011, seg=16, rseg=7)), "#6A6864", "armR", fuse=False, surface="metal")
    add_scoop(b, (0.425, -0.1, 0.335), "armR")
    # -X: a longer one, its hand a claw of three jointed fingers
    A, E, W = np.array([-0.30, 0.015, 0.60]), np.array([-0.375, 0.0, 0.47]), np.array([-0.385, -0.075, 0.325])
    b.add("armL", tube([A, E, W, W + (0.0, -0.012, -0.03)], [0.075, 0.058, 0.056, 0.045]), FRAME, "armL")
    u = Limb(A, E, 0.072, 0.064, (-1, -0.75, 0.2)); u.plate(b, "upL", -80, 78, 0.1, 0.95, "armL", 0.016, RUST, 0.0, 141)
    f = Limb(E + (0, 0, -0.01), W, 0.064, 0.068, (-0.4, -1, 0.15)); f.plate(b, "foreL", -80, 92, 0.05, 0.5, "armL", 0.024, STEEL, 0.4, 143); f.plate(b, "foreL2", -100, 80, 0.56, 1.0, "armL", 0.022, STEEL, 0.3, 145); f.plate(b, "foreL3", 95, 235, 0.05, 0.95, "armL", 0.014, OLD, 0.5, 146)
    b.add("elbowL", outward(torus(E + (-0.045, -0.045, 0.0), (-0.7, -0.7, 0.1), 0.022, 0.011, seg=16, rseg=7)), "#6A6864", "armL", fuse=False, surface="metal")
    H = W + np.array([0.0, -0.02, -0.055]); scrap(b, "palmL", box(H, (0, -0.15, -1), (-0.3, -1, 0), 0.036, 0.05, 0.034), "armL", RUST, 0.0, 147)
    for i, (dx, dy, ax, L) in enumerate(((-0.042, -0.022, -0.55, 1.0), (0.004, -0.034, 0.02, 1.08), (0.045, -0.018, 0.55, 0.92))):
        p = H + (dx, dy, -0.03); d1, d2 = unit(ax * 0.7, -0.55, -1), unit(-ax * 0.55, 0.0, -1); w = (ax * 0.4, -1, 0.3)
        q = p + d1 * 0.062 * L; b.add(f"knuckle{i}", ell(p, (0.018, 0.018, 0.018), sub=2), "#5A5652", "armL", fuse=False, surface="metal")
        scrap(b, f"fingA{i}", box(p + d1 * 0.036 * L, d1, w, 0.034 * L, 0.0175, 0.0155), "armL", PALE, 0.3, 150 + i)
        b.add(f"joint{i}", ell(q + d1 * 0.004, (0.0165, 0.0165, 0.0165), sub=2), "#3A3632", "armL", fuse=False, surface="metal")
        e = q + d2 * 0.008; V, F = hull([e + d2 * h + np.cross(d2, unit(*w)) * a * k + unit(*w) * c * k for h, k in ((0.0, 0.0165), (0.045 * L, 0.0155)) for a in (1, -1) for c in (1, -1)] + [e + d2 * 0.088 * L + unit(*w) * -0.004])
        scrap(b, f"fingB{i}", (V, F), "armL", STEEL, 0.35, 155 + i)
    # hoses that loop from the elbows, slime, caps
    for i, (P, c, bn) in enumerate((([(0.41, 0.03, 0.55), (0.475, 0.0, 0.53), (0.475, -0.03, 0.45), (0.44, -0.05, 0.42)], "#4A5A2C", "armR"), ([(-0.41, 0.04, 0.55), (-0.475, 0.02, 0.52), (-0.47, -0.02, 0.43), (-0.44, -0.05, 0.4)], "#4A5A2C", "armL"), ([(-0.38, 0.06, 0.42), (-0.44, 0.07, 0.38), (-0.45, 0.02, 0.32), (-0.42, -0.04, 0.32)], "#8A3A44", "armL"))):
        b.add(f"hose{i}", outward(tube(P, [0.0105] * 4, seg=8, per=5)), c, bn, fuse=False, surface="skin")
    b.build(name="arms", voxel=0.012, smooth=3, wband=0.02)


def add_legs(b):
    for s in (1, -1):
        bn = "legR" if s > 0 else "legL"; m = np.array([s, 1, 1.0]); q = 160 if s > 0 else 180
        t = Limb(np.array([0.125, 0.0, 0.27]) * m, np.array([0.16, -0.01, 0.165]) * m, 0.08, 0.072, (0.45 * s, -1, 0.3)); t.plate(b, f"thigh{s}", -92, 92, 0.05, 0.92, bn, 0.016, STEEL if s > 0 else OLD, 0.45, q)
        t.plate(b, f"thighb{s}", 100, 260, 0.1, 0.9, bn, 0.012, OLD, 0.5, q + 1, rivets=False)
        scrap(b, f"kneecap{s}", box(np.array([0.182, -0.082, 0.165]) * m, (0, -0.12, 1), (0.35 * s, -1, 0.1), 0.036, 0.05, 0.022), bn, RUST if s < 0 else STEEL, 0.1 if s < 0 else 0.4, q + 3)
        l = Limb(np.array([0.17, 0.0, 0.145]) * m, np.array([0.178, -0.005, 0.03]) * m, 0.066, 0.086, (0.4 * s, -1, 0.1)); l.plate(b, f"shin{s}", -86, 90, 0.0, 0.9, bn, 0.018, STEEL, 0.36, q + 5); l.plate(b, f"calf{s}", 96, 266, 0.0, 0.9, bn, 0.014, STEEL, 0.55, q + 6, rivets=False)
        scrap(b, f"sole{s}", box(np.array([0.182, -0.03, 0.024]) * m, (0.15 * s, -1, 0), (0, 0, 1), 0.105, 0.075, 0.024), bn, OLD, 0.4, q + 7)
        for i, dx in enumerate((-0.05, 0.0, 0.05)):
            c = np.array([0.198 + dx, -0.135 + 0.35 * abs(dx), 0.032]) * m; scrap(b, f"toe{s}{i}", hull([c + np.array(p) for p in ((-0.022, 0.03, -0.031), (0.022, 0.03, -0.031), (-0.022, 0.03, 0.03), (0.022, 0.03, 0.03), (-0.021, -0.028, -0.031), (0.021, -0.028, -0.031), (-0.019, -0.03, -0.006), (0.019, -0.03, -0.006), (-0.019, -0.006, 0.022), (0.019, -0.006, 0.022))]), bn, RUST if (i + (s > 0)) % 2 else STEEL, 0.25, q + 8 + i)
    # two old tyres at the -X foot: one it stands on, one against the shin
    for i, (c, d, R, r) in enumerate((((-0.285, -0.055, 0.036), (0.05, 0.05, 1), 0.056, 0.034), ((-0.27, 0.085, 0.076), (-0.75, 0.55, 0.28), 0.05, 0.03))):
        V, F = outward(torus(c, d, R, r, seg=30, rseg=10)); o = V - np.array(c); du = unit(*d); h = o @ du; rad = np.linalg.norm(o - h[:, None] * du, axis=1); a1, a2 = axes(d); an = np.arctan2(o @ a2, o @ a1)
        tread = (rad > R + r * 0.45) & (np.sin(an * 15) > 0); b.add(f"tyre{i}", (V, F), None, "legL", tint=np.where(tread[:, None], srgb("#1C1B19"), srgb("#3A3834")), fuse=False, surface="leather")
        b.add(f"hub{i}", lathe(c, d, [(0, -0.012), (R - r * 0.5, -0.012), (R - r * 0.5, 0.012), (0, 0.012)], seg=16), "#141312", "legL", fuse=False, surface="metal")


def add_litter(b, tree):
    """Bottle caps, slime and hoses over the barrel."""
    def spot(a, z, y0=0.035):
        d = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0]); p = on_s(a, z, 0.0); return p, pg.outer(S, a, z)
    for i, (a, z, c, l) in enumerate(((50, 0.575, "o", 0.033), (38, 0.55, "g", 0.033), (44, 0.505, "p", 0.033), (-46, 0.575, "p", 0.033), (14, 0.445, "s", 0.021), (-30, 0.42, "t", 0.02), (196, 0.6, "r", 0.03), (180, 0.585, "t", 0.03), (168, 0.545, "p", 0.03), (158, 0.51, "o", 0.03))):
        p, n = spot(a, z); p = p + n * l; x, y = axes(n); r = 0.0215
        O = [((r + (0.0028 if k % 2 else -0.001)) * math.cos(k * math.pi / 13), (r + (0.0028 if k % 2 else -0.001)) * math.sin(k * math.pi / 13)) for k in range(26)]
        b.add(f"cap{i}", slab(O, p + n * 0.002, x, y, 0.012), CAPS[c], "body", fuse=False, surface="metal"); b.add(f"capt{i}", lathe(p, n, [(0, 0), (r * 0.8, 0), (r * 0.74, 0.0125), (0, 0.0135)], seg=16), tuple(np.clip(srgb(CAPS[c]) * 1.45, 0, 1)) if False else CAPS[c], "body", fuse=False, surface="metal")
    for i, (a, z, w, L, l) in enumerate(((26, 0.585, 4.2, 0.095, 0.033), (49, 0.462, 5.5, 0.06, 0.021), (-20, 0.605, 3.6, 0.09, 0.033), (-42, 0.462, 4.5, 0.06, 0.02), (188, 0.48, 6, 0.075, 0.033))):
        O = [(a - w, z), (a - w * 0.6, z + 0.012), (a + w * 0.3, z + 0.014), (a + w, z + 0.004), (a + w * 1.05, z - L * 0.3), (a + w * 0.85, z - L * 0.5), (a + w * 0.62, z - L * 0.4), (a + w * 0.45, z - L * 0.85), (a + w * 0.1, z - L), (a - w * 0.25, z - L * 0.8), (a - w * 0.35, z - L * 0.5), (a - w * 0.6, z - L * 0.62), (a - w * 0.95, z - L * 0.4)]
        b.add(f"slime{i}", cutout(on_s, O, l, 0.008, 7.0), SLIME, "body", fuse=False, glow=(0.17, 0.52, 0.04))
    for i, (P, c, r) in enumerate((([(-0.30, -0.06, 0.74), (-0.345, -0.08, 0.775), (-0.37, -0.075, 0.81)], "#8A3A5C", 0.015), ([(-0.33, -0.02, 0.70), (-0.385, -0.02, 0.705), (-0.41, -0.02, 0.73)], "#4C6A34", 0.0115), ([(0.02, 0.22, 0.80), (0.07, 0.27, 0.79), (0.12, 0.27, 0.73), (0.15, 0.235, 0.68)], "#4A5A2C", 0.0115), ([(-0.05, 0.2, 0.82), (-0.13, 0.24, 0.81), (-0.18, 0.22, 0.74)], "#8A3A2C", 0.0105), ([(-0.13, -0.17, 0.235), (0.0, -0.205, 0.215), (0.14, -0.17, 0.24)], "#5C8A34", 0.0095), ([(0.16, 0.2, 0.42), (0.24, 0.2, 0.37), (0.22, 0.16, 0.3)], "#4A5A2C", 0.0105), ([(-0.16, 0.2, 0.41), (-0.24, 0.2, 0.36), (-0.22, 0.16, 0.29)], "#8A3A2C", 0.0105))):
        b.add(f"cable{i}", outward(tube(P, [r] * len(P), seg=8, per=5)), c, "body", fuse=False, surface="skin")


def ease_arms(ob, share):
    """The clips swing the arms about joints well under these shoulders: a whole arm follows its bone in a share."""
    body = ob.vertex_groups["body"]; arms = {g.index: g for g in ob.vertex_groups if g.name.startswith("arm")}
    for v in ob.data.vertices:
        w = {q.group: q.weight for q in v.groups}; mine = [i for i in w if i in arms and w[i] > 0]
        if mine:
            body.add([v.index], w.get(body.index, 0.0) + sum(w[i] for i in mine) * (1 - share), "REPLACE")
            for i in mine:
                arms[i].add([v.index], w[i] * share, "REPLACE")


def scrapodor(src, out):
    k = Kit(src, coat="metal"); b = Bird(k)
    add_torso(b); add_crown(b); add_legs(b); add_litter(b, None)
    b.build(voxel=0.0135, smooth=3, band=0.006, wband=0.03)
    add_arms(b); ease_arms(k.ob, 0.62)
    places = add_head(b)
    O = [(-1.0, -0.62), (-0.55, 0.0), (0.1, 0.5), (0.75, 0.86), (1.0, 0.7), (0.92, 0.05), (0.5, -0.55), (-0.1, -0.82), (-0.7, -0.86)]
    eyes5(b, "face", places, (0.0335, 0.027), O, lambda u, v: np.tile(srgb("#5CB024"), (len(u), 1)), "#1C1D18", "#8CE83C", glass=lambda u, v: ramp(np.hypot(u, v * 1.2), [(0, "#D8FF9A"), (0.4, "#A6FF4A"), (1, "#7CE828")]), glow="#8CFF30", cut=(0.2, 0.62), shut=1.0, lw=0.2, gin=0.98, gfine=0.5)
    k.export(out)


if __name__ == "__main__":
    scrapodor(*args())
