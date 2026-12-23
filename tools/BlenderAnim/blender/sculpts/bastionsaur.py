# Bastionsaur (No. 2411 of our own, grown from Bastiodon) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/bastionsaur.py -- <the export's Bastionsaur.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2411-Bastionsaur.jpg): Bastiodon's wall of a face grown into a
# castle's gate: three curved plates of dark iron in a rusted frame with a row of merlons along its top, a short horn in
# a brass collar at each side, and under its arch a hooked beak, a jaw of stone and two pale scowling eyes; behind it a
# broad brown beast with a rampart round a hill of rocks on its back, tall teeth of stone down its spine, iron on its
# thick legs, and a spiked tail that rises into a hammer of stone.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, sheet, srgb, inside, smoothstep, unit, boxy, spline, outward, sibling, args

g = sibling("glacirune"); Bird, ramp, steady, lay_eyes = g.Bird, g.ramp, g.steady, g.lay_eyes
cutout = sibling("totemsight").cutout
tone, normals = sibling("guillotyne").tone, sibling("atlascross").normals
Skin = sibling("raitenko").Skin
Rocks = sibling("cranialith").Rocks

HIDE, HIDE2, JAW, BEAK = "#6A5747", "#46392E", "#7E6B59", "#6F5F52"
ROCK = ("#7C6E5F", "#A09181", "#4C4238")
IRON = ("#4E4E50", "#7B7C7F", "#2F2F33")
PALE = ("#656667", "#929495", "#404043")
RUST = ("#79624C", "#A08160", "#4A3A2D")
WORN = ("#6B645B", "#978C7D", "#443F39")
TEETH = ("#565452", "#83807C", "#35332F")
IVORY = ("#A39C90", "#D5CFC3", "#69635A")
INK, EYE = "#171310", "#F6D3A0"


def iron(b, name, shape, metal, bone, rust=0.5, mirror=False, back=None):
    """A loose piece of old metal: lit in three tones, with rust in patches of its own places; back: another metal for its far side."""
    V, F = outward(shape); n = np.sin(V[:, 0] * 61 + 1.7) * np.sin(V[:, 2] * 53 + V[:, 1] * 23) + 0.5 * np.sin(V[:, 1] * 97 + V[:, 0] * 31)
    r = (rust * smoothstep(0.35, 0.95, n))[:, None]
    c = tone(V, F, metal) * (1 - r) + tone(V, F, RUST) * r
    if back:
        c = np.where((normals(V, F)[:, 1] > 0.6)[:, None], tone(V, F, back), c)
    b.add(name, (V, F), None, bone, tint=c, fuse=False, mirror=mirror, surface="metal")


# ---- the gate -------------------------------------------------------------------------------------------------------
YS = -0.262
def gate(x, z, lift):
    """The gate's curved face: x across, z up, its sides swept back."""
    x, z, lift = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float), np.asarray(lift, float))
    n = np.stack([1.5 * x, -np.ones_like(x), 0 * x], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return np.stack([x, YS + 0.75 * x * x - 0.02 * (z - 0.45) / 0.25, z], -1) + n * lift[..., None]


top = lambda x: 0.705 - 0.85 * x * x
SIDE = [(0.292, None), (0.276, 0.525), (0.246, 0.485), (0.246, 0.395), (0.272, 0.355), (0.232, 0.205), (0.118, 0.268), (0.108, 0.352), (0.09, 0.405), (0.045, 0.43)]


def both(half):
    return half + [(-x, z) for x, z in half[::-1] if x != 0]


def add_gate(b, k):
    arch = [(x, top(x)) for x in (0.0, 0.07, 0.14, 0.21, 0.292)]
    O = both(arch + [(x, z) for x, z in SIDE if z] + [(0, 0.43)])
    iron(b, "frame", cutout(gate, O, 0.014, 0.05, 0.05), RUST, "head", 0.0, back=IRON)
    for i in range(-3, 4):                                                                   # its merlons, broad and few
        x = i * 0.0885; w = 0.026
        T = [(x - w, top(x) - 0.03), (x + w, top(x) - 0.03), (x + w * 1.04, top(x + w) + 0.05), (x - w * 1.04, top(x - w) + 0.05)]
        iron(b, f"merlon{i}", cutout(gate, T, 0.021, 0.064, 0.05), WORN, "head", 0.75)
    # three plates set in the frame: the middle one paler and wider at its top, a stepped edge at the head of the others
    mid = [(0.0, top(0) - 0.026), (0.05, top(0.05) - 0.026), (0.103, top(0.103) - 0.026), (0.066, 0.46), (0.05, 0.442), (0.0, 0.452)]
    iron(b, "mid", cutout(gate, both(mid), 0.026, 0.03, 0.045), ("#5C5D5E", "#87898A", "#3B3B3E"), "head", 0.18)
    for s in (1, -1):
        P = [(0.12, top(0.12) - 0.03), (0.152, top(0.152) - 0.03), (0.152, top(0.152) - 0.052), (0.182, top(0.182) - 0.052), (0.182, top(0.182) - 0.03), (0.212, top(0.212) - 0.03), (0.212, top(0.212) - 0.052), (0.24, top(0.24) - 0.052), (0.24, top(0.24) - 0.03), (0.266, top(0.266) - 0.032),
             (0.252, 0.535), (0.222, 0.5), (0.222, 0.385), (0.246, 0.345), (0.219, 0.238), (0.133, 0.284), (0.124, 0.365), (0.083, 0.448)]
        iron(b, f"wing{s}", cutout(gate, [(s * x, z) for x, z in P], 0.022, 0.026, 0.045), IRON, "head", 0.22)
        for i, (x, z) in enumerate(((0.108, 0.6), (0.092, 0.5), (0.232, 0.62), (0.205, 0.27))):
            iron(b, f"rivet{i}{s}", ell(gate(s * x, z, 0.022), (0.0085,) * 3, sub=1), RUST, "head", 0)
        for i, (x0, z0, x1, z1) in enumerate(((0.165, 0.555, 0.185, 0.5), (0.2, 0.43, 0.178, 0.385))):   # old scars
            iron(b, f"scar{i}{s}", cutout(gate, [(s * x0 - 0.003, z0), (s * x0 + 0.003, z0), (s * (x0 + x1) / 2 + 0.005, (z0 + z1) / 2), (s * x1, z1), (s * (x0 + x1) / 2 - 0.004, (z0 + z1) / 2)], 0.0236, 0.006, 0.05), (IRON[2],) * 3, "head", 0)
        # a horn at each side in its collar of brass
        c = gate(s * 0.25, 0.44, 0.0); d = unit(s * 0.96, -0.28, 0.02)
        iron(b, f"collar{s}", tube([c - d * 0.02, c + d * 0.034], [0.037, 0.034], seg=14, per=2), ("#8A6A44", "#C29A62", "#574027"), "head", 0)
        H = [c + d * 0.02, c + d * 0.055 + (0, -0.004, 0.0), c + d * 0.09 + (0, -0.006, 0.014), c + d * 0.112 + (0, -0.006, 0.042)]
        iron(b, f"horn{s}", tube(H, [0.03, 0.0275, 0.018, 0.0025], seg=12, per=5), IVORY, "head", 0)


# ---- the beast ------------------------------------------------------------------------------------------------------
TAIL = [(0, 0.3, 0.39), (0.028, 0.43, 0.325), (0.095, 0.53, 0.287), (0.185, 0.59, 0.32), (0.226, 0.61, 0.41), (0.23, 0.612, 0.5)]
LEGS = (("leg", -0.035, "leg{s}"), ("hind", 0.315, "hind{s}"))


def add_body(k):
    k.add("trunk", ell((0, 0.14, 0.395), (0.212, 0.275, 0.2)), HIDE, "body")
    k.add("breast", ell((0, -0.03, 0.37), (0.185, 0.15, 0.17)), HIDE, "body")
    k.add("tail", tube(TAIL, [0.13, 0.092, 0.068, 0.054, 0.046, 0.044]), HIDE, "tail")
    for n, y, bone in LEGS:
        k.add(n + "top", ell((0.186, y + 0.008, 0.305), (0.092, 0.112, 0.128)), HIDE, bone, mirror=True)
        k.add(n, tube([(0.2, y + 0.01, 0.24), (0.212, y - 0.006, 0.14), (0.212, y - 0.012, 0.075)], [0.084, 0.076, 0.074]), HIDE, bone, mirror=True)
        k.add(n + "foot", ell((0.213, y - 0.03, 0.045), (0.083, 0.092, 0.046), deform=boxy(2.5)), HIDE, bone, mirror=True)
    # the head under the arch: a broad skull, cheeks, a beak hooked over a jaw of stone
    k.add("skull", ell((0, -0.225, 0.375), (0.13, 0.12, 0.095)), HIDE, "head")
    k.add("neck", ell((0, -0.13, 0.37), (0.15, 0.12, 0.125)), HIDE, "head")
    k.add("socket", ell((0.074, -0.292, 0.387), (0.044, 0.044, 0.042)), HIDE, "head", mirror=True)
    k.add("beak", tube([(0, -0.3, 0.41), (0, -0.362, 0.392), (0, -0.4, 0.34), (0, -0.408, 0.272)], [0.05, 0.05, 0.042, 0.013]), BEAK, "head")
    k.add("beakside", ell((0.03, -0.335, 0.335), (0.036, 0.055, 0.045)), BEAK, "head", mirror=True)
    k.add("jaw", ell((0, -0.285, 0.248), (0.108, 0.1, 0.05), deform=boxy(2.8), rot=(8, 0, 0)), JAW, "head")
    k.add("chin", ell((0, -0.362, 0.213), (0.046, 0.04, 0.045)), JAW, "head")


def paints(k):
    k.paint(lambda P: 0.6 * smoothstep(0.3, 0.2, P[:, 2]) * (np.abs(P[:, 0]) < 0.2), HIDE2, on=["trunk", "breast"])
    k.paint(lambda P: 0.45 * smoothstep(0.16, 0.05, P[:, 2]), HIDE2, on=["leg", "hind"])
    k.paint(lambda P: inside(np.linalg.norm((np.abs(P) * (1, 0, 0) + P * (0, 1, 1) - np.array([0.078, -0.31, 0.383])) / np.array([0.05, 0.06, 0.036]), axis=1) - 1, 0.08), "#2C241D", on=["skull", "socket"])


def add_face(b, tree, rocks):
    k = b.k; cast = lambda x, z: np.array(tree.ray_cast(Vector((x, -0.9, z)), Vector((0, 1, 0)))[0])
    for s in (1, -1):                                                                        # the iron brow that scowls over each eye
        P = [np.array(q) * (s, 1, 1) for q in ((0.004, -0.415, 0.405), (0.004, -0.38, 0.442), (0.04, -0.372, 0.438), (0.118, -0.318, 0.462), (0.134, -0.29, 0.452), (0.118, -0.33, 0.436), (0.04, -0.385, 0.408), (0.06, -0.28, 0.45), (0.0, -0.33, 0.44))]
        V, F = hull(P, 4.0); b.add(f"brow{s}", (V, F), None, "head", tint=tone(V, F, PALE), fuse=False, surface="metal")
        L = [cast(x * s, z) + (0, -0.002, 0) for x, z in ((0.004, 0.268), (0.03, 0.286), (0.058, 0.292), (0.085, 0.298), (0.106, 0.312))]
        k.add(f"mouth{s}", outward(tube(L, [0.008, 0.0085, 0.0085, 0.0075, 0.004], seg=7, per=3)), INK, "head", fuse=False)
    for i, (x, z, d, L, r) in enumerate(((0.052, 0.278, (0.05, -0.2, 1), 0.052, 0.0175), (0.09, 0.288, (0.2, -0.15, 1), 0.044, 0.0155))):
        rocks.spike(cast(x, z) + (0, 0.004, 0), d, L, r, ("#B9AE9D", "#E0D8CA", "#7C7263"), "head", mirror=True, blunt=0.12, name="fang")
    k.decal((0.021, -0.4, 0.365), unit(0.5, -1, 0.15), (0.009, 0.0135), INK, eps=0.003, mirror=True, rings=6, segs=24)
    for p, a, c in (((0.0, -0.42, 0.215), 0.03, 0.028), ((0.1, -0.3, 0.24), 0.027, 0.028)):
        rocks.slab(p, (0, -0.2, 1), a, c, 0.009, ROCK, "head", mirror=p[0] > 0, name="jawstone")


def add_hill(b, tree, rocks):
    parts = b.k.parts; b.k.parts = [p for p in parts if p["name"] in ("trunk", "breast")]
    trunk = Rocks(b, b.skin(0.0085, 3), 6); b.k.parts = parts                               # the trunk alone, for what hangs behind the thighs
    down = lambda x, y: np.array(tree.ray_cast(Vector((x, y, 1.2)), Vector((0, 0, -1)))[0])
    # the hill of rocks, heaped to the middle
    for x, y, r, h in ((0.062, -0.015, 0.078, 0.052), (0.0, 0.055, 0.086, 0.082), (0.09, 0.09, 0.08, 0.07), (0.056, 0.165, 0.086, 0.092), (0.092, 0.225, 0.076, 0.062), (0.045, 0.285, 0.074, 0.058), (0.0, 0.345, 0.06, 0.04)):
        rocks.slab(down(x, y), (0.15, 1, 0), r, r, h, ROCK, "body", sides=7, mirror=x > 0, jag=0.14, sink=0.03, name="hill")
    for x, y, z, r in ((0.0, 0.5, 0.5, 0.062), (0.095, 0.5, 0.47, 0.06), (0.05, 0.5, 0.4, 0.052), (0.15, 0.42, 0.42, 0.05)):   # and down over its rump
        trunk.slab((x, y, z), (0, 0.3, -1), r, r * 1.1, 0.034, ROCK, "body", sides=7, mirror=x > 0, tilt=0.3, name="rump")
    # the teeth of its spine, a row between two lower ones
    for x, y, L, r, d in ((0.0, 0.0, 0.13, 0.044, (0, 0.05, 1)), (0.0, 0.105, 0.185, 0.056, (0, 0.18, 1)), (0.0, 0.225, 0.155, 0.05, (0, 0.3, 1)), (0.0, 0.33, 0.115, 0.042, (0, 0.55, 1)), (0.088, 0.045, 0.1, 0.036, (0.3, 0.05, 1)), (0.098, 0.165, 0.115, 0.038, (0.35, 0.2, 1)), (0.085, 0.28, 0.085, 0.033, (0.35, 0.45, 1))):
        o = down(x, y) + (0, 0, 0.03 + 0.03 * (x == 0) * (y < 0.3)); rocks.spike(o, d, L * 0.95, r * 1.28, TEETH, "body", sides=6, flat=0.78, across=(0, 1, 0) if x == 0 else None, mirror=x > 0, blunt=0.34, name="tooth")
    # the rampart round it, one wall a side, with its own merlons
    def wall(y, z, lift):
        y, z, lift = np.broadcast_arrays(np.asarray(y, float), np.asarray(z, float), np.asarray(lift, float))
        q = (y - 0.115) / 0.275; x = 0.196 * np.sqrt(np.clip(1 - q * q * 0.72, 0.02, 1)) - 0.16 * (z - 0.5)
        return np.stack([x + lift, y - 0.0 * lift, z], -1)
    base = lambda y: 0.545 - 1.5 * (y - 0.08) ** 2; O = []
    ys = np.linspace(-0.12, 0.36, 15)
    for i, y in enumerate(ys[:-1]):
        h = 0.056 + (0.036 if i % 2 == 0 else 0); O += [(y, base(y) + h), (ys[i + 1] - 0.0005, base(ys[i + 1]) + h)]
    O += [(y, base(y) - 0.012) for y in ys[::-1]]
    iron(b, "rampart", cutout(wall, O, 0.017, 0.034, 0.06), IRON, "body", 0.6, mirror=True)
    # a skirt of flat rocks hung under it
    for i, y in enumerate(np.linspace(-0.105, 0.33, 6)):
        trunk.slab((0.3, y, base(y) - 0.05), (0.1, 0, -1), 0.05, 0.064, 0.034, ROCK, "body", sides=6, tilt=0.55, mirror=True, jag=0.08, name="skirt")
    # iron under its belly
    for i, y in enumerate((0.03, 0.13, 0.23)):
        q = tree.ray_cast(Vector((0, y, -0.2)), Vector((0, 0, 1)))[0]; rocks.slab(q, (0, 1, 0), 0.115, 0.05, 0.012, IRON, "body", sides=8, jag=0.03, name="belly")


def strap(c, r, z, high, a0, a1, drop=0.0, thick=0.014, flare=0.004):
    """A band of metal bent round a leg at c (x, y) from a0 to a1 degrees (0 its outer side, 90 its front), hanging
    lower by drop at its middle than at its ends."""
    def at(u, v):
        a = np.radians(a0 + (a1 - a0) * u); q = r + flare * (2 * v - 1) ** 2
        return np.stack([c[0] + q * np.cos(a), c[1] - q * 1.04 * np.sin(a), z + high * (v - 0.5) - drop * (1 - np.abs(2 * u - 1))], -1)
    return outward(sheet(at, 27, 5, thick))


def add_greaves(b, tree, rocks):
    k = b.k; skin = Skin(tree)
    for n, y, bone in LEGS:
        front = n == "leg"
        up = skin.of(lambda u, v, y=y: (np.array([0.62, y + u * 0.9, v]), unit(-1, -0.16 * u, 0)))
        # the great plate over the thigh, a pointed one under it on the forelegs, a tall greave round the shin
        P = [(-0.055, 0.44), (0.03, 0.45), (0.09, 0.405), (0.1, 0.32), (0.07, 0.255), (0.0, 0.222), (-0.066, 0.25), (-0.1, 0.32), (-0.095, 0.4)]
        iron(b, n + "plate", cutout(up, P, 0.019, 0.03, 0.03), IRON, bone, 0.15, mirror=True)
        if front:
            iron(b, n + "chevron", strap((0.206, y), 0.1, 0.24, 0.05, -48, 122, drop=0.036, flare=0.0), IRON, bone, 0.35, mirror=True)
        if not front:
            rocks.slab((0.3, y - 0.05, 0.205), (0, 0, 1), 0.044, 0.036, 0.028, IRON, bone, mirror=True, name="kneecap")
        iron(b, n + "greave", strap((0.212, y - 0.006), 0.087, 0.134, 0.112, -112, 228, flare=0.005), IRON, bone, 0.4, mirror=True)
        iron(b, n + "rim", strap((0.212, y - 0.006), 0.0945, 0.1, 0.028, -116, 232, flare=0.0), RUST, bone, 0, mirror=True)
        for i, a in enumerate((8, 90)):
            t = math.radians(a); iron(b, f"{n}bolt{i}", ell((0.212 + 0.094 * math.cos(t), y - 0.006 - 0.098 * math.sin(t), 0.16), (0.0095,) * 3, sub=1), RUST, bone, 0, mirror=True)
        for i, (u, v, L, r) in enumerate(((0.012, 0.4, 0.07, 0.026), (-0.035, 0.33, 0.034, 0.02), (0.05, 0.325, 0.034, 0.02))):
            rocks.spike(up(u, v, 0.012)[0], (0.8, 0, 0.75 if i == 0 else 0.25), L if front else L * 0.75, r, TEETH, bone, sides=5, mirror=True, blunt=0.15, name="stud")
        for i, dx in enumerate((-0.05, 0.0, 0.05)):
            x, w = 0.213 + dx, y - 0.1 + (0.016 if dx else 0)
            k.add(f"{n}claw{i}", outward(tube([(x, w, 0.05), (x + dx * 0.12, w - 0.03, 0.044), (x + dx * 0.16, w - 0.045, 0.014)], [0.0275, 0.0245, 0.009], seg=9, per=3)), "#8F877A", bone, fuse=False, mirror=True, surface="shell")


def add_tail(b, rocks):
    L = spline(TAIL, n=60); C = np.array([0.09, 0.42, 0.6])
    for i, n in enumerate((18, 26, 34, 42, 50)):
        w = unit(*(C - L[n])); T = unit(*(L[n + 1] - L[n - 1])); w = unit(*(w - T * (w @ T))); S = np.cross(T, w); z = 1 - 0.055 * i
        for j, a in enumerate((0.0, 62.0, -62.0, 122.0, -122.0)):                                    # a ring of plates, a thorn on each of the upper three
            d = w * math.cos(math.radians(a)) + S * math.sin(math.radians(a)); r = (0.1 - 0.0085 * i)
            rocks.slab(L[n] + d * 0.15, T, 0.05 * z * r / 0.075, 0.034 * z, 0.018, TEETH if j < 3 else ROCK, "tail", sides=6, jag=0.06, name="ring")
            if j < 3:
                rocks.spike(rocks.tree.find_nearest(Vector(L[n] + d * 0.15))[0] + Vector(d * 0.01), d + T * 0.35, 0.062 * z if j == 0 else 0.046 * z, 0.0235 * z, TEETH, "tail", sides=5, blunt=0.1, name="thorn")
    # the hammer: two blocks of stone bound with rusted straps
    e = L[-1] + (0, 0, 0.055); a, u = unit(0.88, 0.47, 0.13), None; n = unit(*np.cross(a, (0, 0, 1.0))); u = np.cross(n, a)
    box = lambda x0, x1, r0, r1, rot=0.0: [e + a * x + n * r * math.cos(t) * 1.0 + u * r * math.sin(t) for x, r in ((x0, r0), (x1, r1)) for t in np.linspace(0.39 + rot, 6.67 + rot, 8, endpoint=False)]
    rocks.put("haft", box(-0.05, 0.05, 0.046, 0.046), IRON, "tail", merge=3.0)
    for s in (1, -1):
        rocks.put("head", [p + rocks.rng.uniform(-0.005, 0.005, 3) for p in box(s * 0.045, s * 0.1, 0.064, 0.069) + box(s * 0.1, s * 0.122, 0.069, 0.05)], TEETH, "tail", merge=5.0)
        rocks.put("strap", box(s * 0.05, s * 0.073, 0.0735, 0.0735), RUST, "tail", merge=3.0)
    rocks.spike(e + u * 0.03, u, 0.068, 0.029, TEETH, "tail", blunt=0.12)


def bastionsaur(src, dest):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(k); paints(k)
    tree = b.skin(0.0086, 3); rocks = Rocks(b, tree, 4)
    add_gate(b, k); add_face(b, tree, rocks); add_hill(b, tree, rocks); add_greaves(b, tree, rocks); add_tail(b, rocks)
    b.build(voxel=0.0086, smooth=3)
    eyes = [(steady(k, np.array((0.082 * s, -0.335, 0.39)), unit(0.4 * s, -0.91, 0.05), reach=0.0024), unit(0.4 * s, -0.91, 0.05)) for s in (1, -1)]
    cut = [(-1.0, -0.3), (-0.4, 0.05), (1.0, 0.72), (1.0, 0.0), (0.7, -0.62), (0.1, -0.82), (-0.6, -0.72)]
    def look(u, v):
        c = np.tile(srgb(EYE), (len(u), 1)); c[np.hypot((u + 0.15) / 0.25, (v + 0.15) / 0.46) < 1] = srgb("#7A3A16"); c[np.hypot((u + 0.15) / 0.13, (v + 0.15) / 0.3) < 1] = srgb(INK); return c
    k.eye_states(lambda state: lay_eyes(k, state, eyes, (0.031, 0.027), cut, look, "#2C241D", INK if state in ("Open", "Fierce") else "#E3B988", rimwide=1.18, line=0.17))
    k.export(dest)


if __name__ == "__main__":
    bastionsaur(*args())
