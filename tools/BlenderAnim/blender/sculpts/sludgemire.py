# Sludgemire (No. 2089 of our own, grown from Muk) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/sludgemire.py -- <the export's Sludgemire.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2089-Sludgemire.jpg): Muk's low heap has thickened to tar and stood
# up: a hunched giant that rises out of its own black pool, its great back plated with crusted lumps of purple, two arms
# as thick as its head reaching down before it with hands that melt and drip, and a face hung low in front of the
# shoulders: burning yellow eyes under a scowl, and a maw full of stones for teeth. In the skirt of tar round its foot
# lie the old things it has swallowed: a beast's skull, a cage of ribs, bones and broken rock.
# The skeleton is Muk's, taller. The body is laid out a quarter larger than its export and brought down to it by SIZE just
# before it is built, which puts the shoulders on the arms' joints.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, polygon, eye_look, on_ell, spread, outward, sibling, args

g = sibling("grimer_first")
kin = sibling("kirinine")
steady = sibling("tripluma").steady

TAR, TAR2, CRUST, CRUST2, BUBBLE, GLOSS, GLINT = "#2E2936", "#26212D", "#54416A", "#46365A", "#544569", "#5F5775", "#B9B1CE"
BONE, BONE2, ROCK, ROCK2, TOOTH, MAW, INK = "#DCD0AC", "#B5A680", "#94836C", "#776855", "#CDBB92", "#0E0A12", "#0C0910"
FIRE, EMBER = "#FFDE45", "#F59A1E"
g.PURPLE = TAR                          # the line's makes colour by the module's own name

HC = np.array([0.0, -0.205, 0.52])      # the head
AXIS = np.array([0.0, 0.02, 0.0])
VOXEL, SMOOTH = 0.0086, 4
SIZE = 0.8


def add_body(k):
    g.puddle(k, "puddle", (0, 0.03, 0.028), 0.365, 0.335, 0.042, "body", n=8, amp=0.075, phase=0.314)
    k.add("skirt", ell((0, 0.03, 0.09), (0.285, 0.27, 0.11)), TAR, "body")
    k.add("skirt2", ell((0, 0.02, 0.19), (0.222, 0.21, 0.14)), TAR, "body")
    k.add("torso", ell((0, 0.02, 0.35), (0.19, 0.175, 0.19)), TAR, "body")
    k.add("belly", ell((0.0, -0.09, 0.275), (0.145, 0.11, 0.12)), TAR, "body")
    k.add("chest", ell((0, -0.02, 0.48), (0.222, 0.165, 0.145)), TAR, "body")
    k.add("hump", ell((0, 0.045, 0.57), (0.205, 0.175, 0.148)), TAR, "body")
    k.add("shoulder", ell((0.185, -0.015, 0.525), (0.095, 0.1, 0.1)), TAR, "body", mirror=True)
    for i, (x, y, z, r) in enumerate(((0.26, -0.05, 0.075, 0.075), (-0.25, -0.1, 0.07, 0.08), (0.22, 0.17, 0.085, 0.085), (-0.18, 0.2, 0.08, 0.085), (0.02, 0.26, 0.085, 0.08))):
        k.add(f"lump{i}", ell((x, y, z), (r, r, r * 0.75)), TAR, "body")
    k.add("lap", ell((0.03, -0.2, 0.04), (0.2, 0.12, 0.045)), TAR, "body")
    # sheets of tar that have run down its sides
    for i, (a, z0, r0, z1, r1, w) in enumerate(((62, 0.42, 0.175, 0.2, 0.225, 0.026), (118, 0.44, 0.178, 0.24, 0.205, 0.022), (92, 0.36, 0.175, 0.14, 0.255, 0.024), (-5, 0.36, 0.182, 0.17, 0.235, 0.024), (185, 0.38, 0.182, 0.17, 0.235, 0.024))):
        q = math.radians(a); e = np.array([math.cos(q), math.sin(q), 0])
        k.add(f"run{i}", tube([AXIS + e * r0 + (0, 0, z0), AXIS + e * (r0 + r1) / 2 + (0, 0, (z0 + z1) / 2), AXIS + e * r1 + (0, 0, z1)], [w * 0.7, w * 0.8, w * 1.2]), TAR, "body")


def add_arms(k):
    for s, bone in ((1, "armR"), (-1, "armL")):
        m = np.array([s, 1, 1.0]); t = bone[-1]
        k.add(f"arm{t}", tube([np.array(p) * m for p in ((0.2, -0.03, 0.52), (0.28, -0.05, 0.43), (0.294, -0.112, 0.348), (0.268, -0.196, 0.286))], [0.082, 0.078, 0.077, 0.07]), TAR, bone)
        P = np.array([0.252, -0.238, 0.243])
        k.add(f"palm{t}", ell(P * m, (0.068, 0.062, 0.06)), TAR, bone)
        for i, (dx, dy, dz, L, r) in enumerate(((0.3, -0.52, -0.72, 0.125, 0.025), (0.04, -0.66, -0.72, 0.14, 0.0265), (-0.24, -0.58, -0.76, 0.132, 0.025), (-0.6, -0.62, -0.42, 0.088, 0.024))):
            d = unit(dx, dy, dz)
            b = P + d * 0.035
            q = b + d * L * 0.55 + (0, -0.012, 0.012)
            e = b + d * L + (0, 0.012, -0.012)
            k.add(f"finger{t}{i}", tube([b * m, q * m, e * m], [r * 1.12, r, r * 0.86]), TAR, bone)
            # the tar running off it, some of it as far as the pool
            low = (0.03, 0.055, 0.02, 0.05)[i] if s > 0 else (0.05, 0.02, 0.045, 0.03)[i]
            z1 = max(e[2] - low - 0.03, 0.03)
            k.add(f"drop{t}{i}", outward(tube([e * m, (e + (0, 0.001, (z1 - e[2]) * 0.55)) * m, np.array([e[0], e[1] + 0.002, z1]) * m], [r * 0.6, 0.0085, 0.0125], seg=10, per=4)), TAR2, bone, fuse=False)
        for i, (p, L) in enumerate((((0.302, -0.115, 0.275), 0.085), ((0.312, -0.06, 0.345), 0.075), ((0.262, -0.18, 0.24), 0.055))):
            g.drip(k, f"armdrip{t}{i}", np.array(p) * m, L, 0.0165, bone, colour=TAR)


def add_head(k):
    k.add("head", ell(HC, (0.128, 0.115, 0.125)), TAR, "body")
    k.add("jaw", ell(HC + (0, -0.03, -0.115), (0.115, 0.095, 0.08)), TAR, "body")
    k.add("nape", ell(HC + (0, 0.07, 0.045), (0.15, 0.115, 0.115)), TAR, "body")
    k.add("snout", ell(HC + (0, -0.098, 0.018), (0.056, 0.036, 0.036)), TAR, "body")
    for s in (1, -1):                                        # the scowl: a thick fold from the bridge out over each eye
        k.add(f"brow{s}", tube([HC + p for p in ((0.01 * s, -0.12, 0.046), (0.055 * s, -0.116, 0.073), (0.1 * s, -0.062, 0.076))], [0.023, 0.029, 0.024]), TAR, "body")
        k.add(f"socket{s}", ell(HC + (0.063 * s, -0.076, 0.03), (0.062, 0.049, 0.05)), TAR, "body")
        k.add(f"cheek{s}", tube([HC + p for p in ((0.1 * s, -0.075, 0.01), (0.11 * s, -0.085, -0.055), (0.09 * s, -0.1, -0.125))], [0.028, 0.027, 0.03]), TAR, "body")
    k.add("maw", ell(HC + (0, -0.118, -0.068), (0.078, 0.075, 0.058)), MAW, "body", carve=True)
    k.paint(lambda P: inside(np.linalg.norm((P - HC - (0, -0.09, -0.068)) / (0.084, 0.062, 0.062), axis=1) - 1, 0.05), MAW, on=["head", "jaw", "snout"])
    for s in (1, -1):
        k.add(f"nostril{s}", outward(ell(HC + (0.02 * s, -0.132, 0.022), (0.0085, 0.006, 0.0115), rot=(0, 25 * s, 0), sub=2)), INK, "body", fuse=False)
    # its teeth: broken stones, large and few
    def tooth(name, base, d, L, r, seed):
        rs = np.random.RandomState(seed)
        base, d = np.array(base, float), unit(*d)
        a = unit(*np.cross(d, (0, 1, 0.1))); b = np.cross(d, a)
        ring = lambda f, q: [base + d * L * f + (a * math.cos(t) + b * math.sin(t) * 0.8) * r * q * rs.uniform(0.85, 1.1) for t in np.linspace(0, 2 * math.pi, 6, endpoint=False)]
        k.add(name, hull(ring(-0.25, 0.8) + ring(0.15, 1.0) + ring(0.6, 0.62) + [base + d * L], merge=6), TOOTH, "body", fuse=False, surface="shell")
    for i, (x, y, z, d, L, r) in enumerate(((0.036, -0.142, -0.02, (0.05, -0.1, -1), 0.05, 0.0165), (-0.036, -0.142, -0.02, (-0.05, -0.1, -1), 0.052, 0.0165), (0.07, -0.122, -0.026, (0.1, -0.1, -1), 0.036, 0.0125), (-0.07, -0.122, -0.026, (-0.1, -0.1, -1), 0.036, 0.0125),
                                            (0.066, -0.13, -0.122, (0.15, -0.15, 1), 0.062, 0.02), (-0.066, -0.13, -0.122, (-0.15, -0.15, 1), 0.06, 0.02), (0.023, -0.144, -0.13, (0.05, -0.1, 1), 0.033, 0.0145), (-0.022, -0.144, -0.13, (-0.08, -0.1, 1), 0.036, 0.015),
                                            (0.092, -0.102, -0.082, (-0.1, -0.3, 1), 0.034, 0.0135), (-0.092, -0.102, -0.082, (0.1, -0.3, 1), 0.034, 0.0135))):
        tooth(f"tooth{i}", HC + (x, y, z), d, L, r, 60 + i)
    # strings of tar across the maw and off the chin
    for i, (x, y, z0, z1, r) in enumerate(((-0.052, -0.146, -0.012, -0.125, 0.0075), (0.054, -0.142, -0.012, -0.12, 0.0068))):
        k.add(f"string{i}", outward(tube([HC + (x, y, z0), HC + (x * 1.04, y - 0.006, (z0 + z1) / 2), HC + (x, y + 0.006, z1)], [r * 1.5, r * 0.8, r * 1.4], seg=10, per=5)), TAR, "body", fuse=False)
    for i, (x, y, L) in enumerate(((-0.03, -0.12, 0.1), (0.045, -0.115, 0.075), (0.085, -0.075, 0.05), (-0.085, -0.075, 0.055))):
        k.add(f"chin{i}", outward(tube([HC + (x, y, -0.165), HC + (x, y - 0.002, -0.18 - L * 0.55), HC + (x, y, -0.18 - L)], [0.02, 0.0095, 0.0145], seg=10, per=5)), TAR, "body", fuse=False)


def add_crust(k, tree, arms):
    """The plates of its back, bubbles, and the gloss of wet tar, laid on the surface the body will have; arms: only
    what lies on the arms, which are added later so that nothing meant for the body is caught by a hand before it."""
    def meet(o, d):
        h = tree.ray_cast(Vector(o), Vector(unit(*d)))
        return (np.array(h[0]), np.array(h[1])) if h[0] is not None else (None, None)
    rs = np.random.RandomState(2089)
    c = np.array([0, 0.03, 0.5])
    n = 0
    for d in spread(150, turn=0.9):
        if arms or d[2] < 0.0 or (d[1] < 0.02 and d[2] < 0.8) or (d[2] < 0.35 and d[1] < 0.55):
            continue
        p, nr = meet(c + d * 0.6, -d)
        if p is None:
            continue
        s = rs.uniform(0.021, 0.034) * (1.2 if abs(d[0]) < 0.25 else 1.0) * (0.75 + 0.35 * d[2])
        a = unit(*np.cross(nr, (0.3, 0.2, 1))); b = np.cross(nr, a)
        ring = [(a * math.cos(t) * 1.1 + b * math.sin(t)) * s * rs.uniform(0.82, 1.12) for t in np.linspace(0, 2 * math.pi, 7, endpoint=False) + rs.uniform(0, 1)]
        k.add(f"plate{n}", hull([p + q - nr * s * 0.4 for q in ring] + [p + q * 0.95 + nr * s * 0.2 for q in ring] + [p + q * 0.55 + nr * s * 0.62 for q in ring], merge=8), (CRUST, CRUST2)[n % 2], "body", fuse=False, surface="shell")
        n += 1
    def bubble(name, o, d, r, bone="body"):
        p, nr = meet(o, d)
        if p is None:
            return
        k.add(name, outward(ell(p + nr * r * 0.12, (r, r, r), sub=2)), BUBBLE, bone, fuse=False)
        q = unit(*(nr + (0.35, -0.25, 0.75)))
        k.add(name + "g", outward(ell(p + nr * r * 0.12 + q * r * 0.86, (r * 0.3, r * 0.3, r * 0.22), sub=1)), GLINT, bone, fuse=False)
    for i, (a, z, r) in enumerate(((-62, 0.19, 0.017), (-112, 0.2, 0.021), (-125, 0.13, 0.026), (-20, 0.21, 0.02), (12, 0.14, 0.024), (55, 0.16, 0.028), (80, 0.3, 0.026), (100, 0.22, 0.031), (122, 0.33, 0.02), (150, 0.17, 0.026), (178, 0.24, 0.018), (70, 0.38, 0.018), (-160, 0.12, 0.022), (-45, 0.075, 0.022), (105, 0.09, 0.026))):
        if arms:
            break
        q = math.radians(a); e = np.array([math.cos(q), math.sin(q), 0])
        bubble(f"bubble{i}", AXIS + e * 0.6 + (0, 0, z), -e, r)
    for s, bone in ((1, "armR"), (-1, "armL")) if arms else ():
        for i, (y, z, r) in enumerate(((-0.1, 0.4, 0.021), (-0.14, 0.375, 0.027), (-0.165, 0.345, 0.02), (-0.03, 0.46, 0.019))):
            bubble(f"armbubble{bone[-1]}{i}", (0.6 * s, y - 0.12, z + 0.08), (-s, 0.4, -0.27), r, bone)
    # wet light: long pale strokes over the brow, the shoulders and the arms
    def stroke(name, pts, w, bone="body"):
        L = []
        for o, d in pts:
            p, nr = meet(o, d)
            if p is not None:
                L.append(p + nr * 0.001)
        if len(L) > 2:
            k.add(name, outward(tube(L, [0.0015] + [w] * (len(L) - 2) + [0.0015], seg=8, per=4)), GLOSS, bone, fuse=False)
    if arms:
        for s in (1, -1):
            stroke(f"glossarm{s}", [(((0.335 - 0.25 * abs(z - 0.37)) * s, -0.5, z), (-0.08 * s, 1, 0)) for z in (0.44, 0.41, 0.375, 0.34, 0.315)], 0.0068, "armR" if s > 0 else "armL")
        return
    for i, (a0, a1, z) in enumerate(((-75, -38, 0.055), (-140, -112, 0.05), (62, 95, 0.055))):
        stroke(f"glosspool{i}", [(AXIS + np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0]) * 0.8 + (0, 0, 0.3), (-math.cos(math.radians(a)), -math.sin(math.radians(a)), -0.52)) for a in np.linspace(a0, a1, 6)], 0.0062)


def add_relics(k, tree):
    def seat(a, z):
        q = math.radians(a); e = np.array([math.cos(q), math.sin(q), 0])
        h = tree.ray_cast(Vector(AXIS + e * 0.7 + (0, 0, z)), Vector(-e))
        n = unit(*(np.array(h[1]) + e * 0.3))
        return np.array(h[0]), n
    def frame(n, roll):
        """Along the surface at roll degrees from level, across it, and out."""
        a = unit(*np.cross((0, 0, 1.0), n)); b = np.cross(n, a)
        r = math.radians(roll)
        return np.stack([a * math.cos(r) + b * math.sin(r), b * math.cos(r) - a * math.sin(r), n])
    def put(name, shape, p, M, colour, surface="shell"):
        k.add(name, outward((np.asarray(shape[0]) @ M + p, shape[1])), colour, "body", fuse=False, surface=surface)
    # the skull, low on the right of its front: a long-muzzled beast's, half sunk, jawless, looking down to the left
    p, n = seat(-77, 0.118)
    M = frame(n, 24) * np.array([[1], [1], [1.0]])
    S = 1.12
    put("skull", ell((0.035 * S, 0.006, 0.008), np.array((0.05, 0.043, 0.038)) * S, sub=3), p, M, BONE)
    put("snoutbone", tube(np.array([(0.01, -0.002, 0.012), (-0.035, -0.012, 0.015), (-0.075, -0.018, 0.01)]) * S, np.array([0.036, 0.028, 0.023]) * S, seg=14, per=4), p, M, BONE)
    put("cheekbone", tube(np.array([(-0.02, -0.02, 0.034), (0.015, -0.026, 0.044), (0.052, -0.016, 0.036)]) * S, np.array([0.008, 0.0105, 0.008]) * S, seg=8, per=4), p, M, BONE2)
    put("socket", ell(np.array((0.0, 0.008, 0.037)) * S, np.array((0.0205, 0.019, 0.014)) * S, sub=3), p, M, INK)
    put("nosehole", ell(np.array((-0.084, -0.008, 0.024)) * S, np.array((0.011, 0.009, 0.009)) * S, sub=2), p, M, INK)
    for i, (x, L) in enumerate(((-0.08, 0.03), (-0.056, 0.016), (-0.036, 0.016), (-0.016, 0.015))):
        put(f"fang{i}", tube(np.array([(x, -0.028, 0.02), (x - 0.002, -0.028 - L, 0.02)]) * S, np.array([0.0075, 0.002]) * S, seg=8, per=3), p, M, BONE)
    # the ribs, in the belly under its chin
    p, n = seat(-72, 0.262)
    M = frame(n, -7)
    put("spine", tube([(-0.05, 0.03, 0.004), (0.0, 0.036, 0.008), (0.05, 0.03, 0.004)], [0.0085, 0.0095, 0.0085], seg=8, per=5), p, M, BONE)
    for i in range(5):
        x = -0.042 + 0.021 * i
        L = (0.062, 0.076, 0.08, 0.07, 0.054)[i]
        put(f"rib{i}", tube([(x, 0.034, 0.004), (x + 0.012, 0.012, 0.016), (x + 0.012, -L * 0.55, 0.014), (x - 0.004, -L, 0.0)], [0.0065, 0.0075, 0.0072, 0.003], seg=8, per=4), p, M, BONE)
        put(f"knuckle{i}", ell((x, 0.044, 0.008), (0.006, 0.0085, 0.006), sub=1), p, M, BONE2)
    # long bones, standing out of the tar at a slant
    for i, (a, z, roll, L) in enumerate(((-108, 0.16, -50, 0.066), (18, 0.155, 62, 0.08), (48, 0.09, 12, 0.075), (118, 0.165, 118, 0.09), (78, 0.13, 50, 0.07), (152, 0.12, 60, 0.08), (-146, 0.16, 125, 0.085))):
        p, n = seat(a, z)
        M = frame(n, roll)
        put(f"bone{i}", tube([(-L / 2, 0, 0.007), (0, 0.002, 0.009), (L / 2, 0, 0.007)], [0.0105, 0.0085, 0.0105], seg=8, per=3), p, M, BONE)
        for j, (x, y) in enumerate(((-1, 1), (-1, -1), (1, 1), (1, -1))):
            put(f"bone{i}end{j}", ell((x * (L / 2 + 0.004), y * 0.0095, 0.009), (0.0125, 0.0115, 0.0115), sub=2), p, M, BONE)
    # broken rock
    rs = np.random.RandomState(89)
    for i, (a, z, s) in enumerate(((-124, 0.1, 0.046), (-138, 0.06, 0.022), (-102, 0.055, 0.03), (-10, 0.105, 0.044), (32, 0.07, 0.028), (62, 0.085, 0.034), (96, 0.1, 0.03), (135, 0.085, 0.05), (172, 0.095, 0.036), (-168, 0.07, 0.024), (-66, 0.045, 0.018))):
        p, n = seat(a, z)
        q = (spread(13, turn=i) + rs.normal(size=(13, 3)) * 0.2) * s * (1.1, 0.95, 0.85)
        k.add(f"rock{i}", hull(q @ frame(n, rs.uniform(-40, 40)) + p + n * s * 0.12, merge=14), ROCK if i % 3 else ROCK2, "body", fuse=False, surface="shell")


EYE = HC + (0.064, -0.122, 0.03)
LID = [(1.0, 0.62), (0.5, 0.42), (0.0, 0.14), (-0.5, -0.16), (-0.95, -0.42), (-0.7, -0.8), (-0.2, -0.95), (0.35, -0.9), (0.8, -0.5)]


def eye(u, v):
    c = np.tile(srgb(FIRE), (len(u), 1))
    c[np.hypot(u / 0.96, (v + 0.1) / 0.82) > 0.86] = srgb(EMBER)
    c[np.hypot((u + 0.12) / 0.17, (v + 0.32) / 0.24) < 1] = srgb("#5A2408")
    return c


def sludgemire(src, out):
    k = Kit(src, coat="scales")
    add_body(k)
    add_head(k)
    k.paint(lambda P: smoothstep(0.5, 0.66, P[:, 2] + 0.35 * np.clip(P[:, 1], -0.2, 0.2)) * (P[:, 1] > -0.13) * 0.75, CRUST2, on=["hump", "chest", "shoulder", "nape"])
    tree = kin.surface_of(k, VOXEL, SMOOTH)
    add_crust(k, tree, False)
    add_relics(k, tree)
    add_arms(k)
    add_crust(k, kin.surface_of(k, VOXEL, SMOOTH), True)
    for p in k.parts:
        p["V"] = np.asarray(p["V"]) * SIZE
    k.paints = [((lambda P, m=m: m(P / SIZE)), c, on) for m, c, on in k.paints]
    k.build(voxel=VOXEL * SIZE, smooth=SMOOTH, band=0.008 * SIZE, wband=0.026 * SIZE)          # narrow: the hands hang close before the skirt, and must not drag it along
    de = unit(0.4, -0.9, 0.12)
    E = [steady(k, EYE * SIZE * (s, 1, 1), de * (s, 1, 1)) for s in (1, -1)]
    CI, CL = srgb(INK), srgb("#A79DBE")
    def eyes(state):
        shown = state in ("Open", "Fierce")
        for s, p in zip((1, -1), E):
            o = polygon([(s * u, v) for u, v in (LID if s > 0 else LID[::-1])])
            n = de * (s, 1, 1)
            if shown:
                k.decal(p, n, (0.038, 0.0345), CI, eps=0.003, rings=8, segs=56, outline=o)
            look = eye_look(state, eye, srgb(TAR), CI if shown else CL, line=0.17)
            k.decal(p - (0, 0, 0 if shown else 0.0065), n, (0.0312, 0.028) if shown else (0.0336, 0.024), look if s > 0 else (lambda u, v, f=look: f(-u, v)), eps=0.0046, rings=30, segs=96, outline=o if shown else None)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    sludgemire(*args())
