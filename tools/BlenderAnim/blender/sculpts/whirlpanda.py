# Whirlpanda (No. 2327 of our own, grown from Spinda) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/whirlpanda.py -- <the export's Whirlpanda.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2327-Whirlpanda.jpg) and its three views: Spinda grown into a drunken
# master: a stout cream panda blotched in orange, its spiral eyes in orange patches and its long ears drawn up into two
# round curls, licking its lips with a lopsided smile. It stands on its guard, one paw up and open at the shoulder, the
# other hanging before the belly, a dark red sash knotted at the waist with two torn ends, and at its hip on a cord a
# great gourd.
# Joints: body (0, 0, 0.275), arm (0.067, -0.011, 0.3), head (0, -0.011, 0.35), ear (0.056, 0, 0.512), leg (0.056, 0, 0.15).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, lathe, srgb, inside, smoothstep, unit, spline, on_ell, outward, cord, eye_look, sibling, args

Bird = sibling("glacirune").Bird
cutout = sibling("totemsight").cutout
lock = sibling("bovarch").strand
lick = sibling("kirinine").lick
steady = sibling("tripluma").steady
spiral_look = sibling("poliwag").spiral_look

CREAM, SHADE, SPOT, PATCH = "#F1DFBD", "#D6BC98", "#DF7045", "#E5976E"
CURL, SPIRAL, NOSE, TONGUE, INK = "#A8452A", "#6E2A1C", "#B8664A", "#E8806A", "#5A2A20"
SASH, SASH2, SASH3 = "#A23B38", "#7E2A2C", "#BC4E47"
GOURD, GOURD2, ROPE, CLAW, PAD = "#B98A5C", "#8E6540", "#BFA37C", "#6E4038", "#E39C82"

HC, HR = np.array([0, -0.022, 0.5]), np.array([0.114, 0.103, 0.098])                  # the head
FC, FR = HC + (0, -0.045, -0.018), np.array([0.095, 0.075, 0.075])                    # the flat of the face
WAIST = 0.203


def cast(tree, o, d):
    q = tree.ray_cast(Vector(o), Vector(unit(*d)))
    return (np.array(q[0]), np.array(q[1])) if q[0] is not None else (None, None)


# the guard: +X hangs its paw before the belly, -X holds one up and open
ARMS = {"R": [(0.098, 0.0, 0.392), (0.168, 0.008, 0.346), (0.183, -0.058, 0.3), (0.135, -0.122, 0.288)],
        "L": [(-0.098, 0.0, 0.392), (-0.168, 0.0, 0.33), (-0.196, -0.052, 0.303), (-0.2, -0.088, 0.352)]}


def add_body(k):
    k.add("belly", ell((0, -0.012, 0.235), (0.136, 0.122, 0.118)), CREAM, "body")
    k.add("chest", ell((0, 0.004, 0.348), (0.118, 0.1, 0.094)), CREAM, "body")
    k.add("seat", ell((0, 0.03, 0.17), (0.122, 0.1, 0.082)), CREAM, "body")
    k.add("head", ell(HC, HR, deform=lambda V: V / (np.abs(V) ** 2.2).sum(1, keepdims=True) ** (1 / 2.2)), CREAM, "head")
    k.add("face", ell(FC, FR), CREAM, "head")
    k.add("jowl", ell(HC + (0.05, -0.03, -0.045), (0.058, 0.062, 0.05)), CREAM, "head", mirror=True)
    k.add("muzzle", ell(HC + (0, -0.106, -0.036), (0.043, 0.032, 0.03)), CREAM, "head")
    for s, a in ((1, "R"), (-1, "L")):
        x = 0.088 if s > 0 else 0.08
        k.add("thigh" + a, ell((x * s, -0.004, 0.13), (0.07, 0.078, 0.082)), CREAM, "leg" + a)
        k.add("shin" + a, tube([(x * 1.08 * s, -0.008, 0.11), (x * 1.18 * s, -0.012, 0.052)], [0.062, 0.05]), CREAM, "leg" + a)
        k.add("foot" + a, ell((x * 1.24 * s, -0.036, 0.029), (0.053, 0.068, 0.03)), CREAM, "leg" + a)
        for i, dx in enumerate((-0.031, 0.0, 0.031)):
            t = np.array([x * 1.24 * s + dx, -0.09 + 8 * dx * dx, 0.024])
            k.add(f"toe{a}{i}", ell(t, (0.0185, 0.021, 0.021), sub=3), CREAM, "leg" + a)
            k.add(f"toeclaw{a}{i}", lick([t + (0, -0.008, 0.003), t + (0, -0.02, 0.001), t + (0, -0.034, -0.012)], [0.009, 0.0092, 0.0015], (1, 0, 0), 0.9), CLAW, "leg" + a, fuse=False, surface="shell")
        P = ARMS[a]
        k.add("arm" + a, tube(P, [0.06, 0.054, 0.049, 0.043]), CREAM, "arm" + a)
    # the hanging paw: a broad back, fingers down; the raised one: an open palm to the front
    c = np.array(ARMS["R"][-1]) + (-0.018, -0.02, -0.014)
    k.add("pawR", ell(c, (0.045, 0.036, 0.042)), CREAM, "armR")
    for i, dx in enumerate((-0.03, -0.004, 0.022)):
        t = c + np.array([dx, -0.013 - 0.004 * (i == 1), -0.036 - 0.004 * (i == 1)])
        k.add(f"fingerR{i}", ell(t, (0.0165, 0.0185, 0.021), sub=3), CREAM, "armR")
        k.add(f"clawR{i}", lick([t + (0, -0.006, -0.01), t + (0, -0.01, -0.022), t + (0, -0.008, -0.036)], [0.009, 0.009, 0.0015], (1, 0, 0), 0.9), CLAW, "armR", fuse=False, surface="shell")
    c = np.array(ARMS["L"][-1]) + (0.0, -0.004, 0.032)
    k.add("pawL", ell(c, (0.046, 0.032, 0.044)), CREAM, "armL")
    for i, (dx, dz) in enumerate(((-0.036, 0.03), (-0.0125, 0.042), (0.0125, 0.042), (0.036, 0.03))):
        t = c + np.array([dx, -0.006, dz])
        k.add(f"fingerL{i}", ell(t, (0.0148, 0.0165, 0.0175), sub=3), CREAM, "armL")
        k.add(f"padL{i}", ell(t + (0, -0.0145, -0.001), (0.0082, 0.005, 0.0095), sub=2), PAD, "armL", fuse=False)
        k.add(f"clawL{i}", lick([t + (0, -0.002, 0.009), t + (0, -0.004, 0.019), t + (0, -0.012, 0.03)], [0.0085, 0.0085, 0.0015], (1, 0, 0), 0.9), CLAW, "armL", fuse=False, surface="shell")
    k.add("palmL", ell(c + (0.0, -0.0275, -0.006), (0.0245, 0.0068, 0.0175), sub=3), PAD, "armL", fuse=False)
    k.add("tail", ell((0, 0.142, 0.178), (0.034, 0.034, 0.034), sub=3), CREAM, "body")
    k.paint(lambda P: 0.55 * inside(P[:, 2] - 0.05, 0.03), SHADE, on=["shin", "foot"])



def add_spots(b, tree, trunk):
    """The blotches: each an uneven round laid on the hide about a place, seen from the way it faces."""
    def blot(c, n, r, tall, seed, on):
        nonlocal count
        c, n = np.array(c, float), unit(*n); x = unit(*np.cross((0, 0, 1), n)); y = np.cross(n, x); t = trunk if on == trunk_ else tree
        def at(u, v, l):
            q_ = []
            for a, e, h in zip(np.ravel(u), np.ravel(v), np.ravel(l)):
                p, nr = cast(t, c + x * a + y * e + n * 0.12, -n); q_.append(p + n * h if p is not None else c + x * a + y * e - n * 0.02)
            return np.array(q_)
        O = [(q * math.cos(a), q * tall * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 34, endpoint=False) for q in [r * (1 + 0.13 * math.sin(2 * a + seed) + 0.08 * math.sin(3 * a + 2.3 * seed) + 0.03 * math.sin(5 * a + seed))]]
        name = on[-1] if isinstance(on, list) else on
        b.add(f"spot{count}", cutout(at, O, 0.0026, 0.008, 0.011), SPOT, "head" if name in ("head", "muzzle") else ("body" if on == trunk_ else ("arm" if name.startswith("arm") else "leg") + name[-1]), fuse=False); count += 1
    count, trunk_ = 0, ["belly", "chest", "seat"]
    # the great one round the +X ear, over the crown
    blot((0.086, -0.02, 0.576), (0.6, -0.35, 0.72), 0.044, 0.9, 1.0, ["head"])
    for c, n, r, t, s in (((0.035, -0.115, 0.558), (0.3, -0.9, 0.4), 0.0125, 0.75, 1.5), ((-0.035, -0.115, 0.558), (-0.3, -0.9, 0.4), 0.0125, 0.75, 0.3), ((0.088, -0.075, 0.452), (0.75, -0.65, 0), 0.0155, 1.15, 0.6), ((-0.088, -0.075, 0.452), (-0.75, -0.65, 0), 0.014, 1.2, 2.0)):
        blot(c, n, r, t, s, ["head", "face", "jowl", "muzzle"])
    for c, n, r, t, s in (((0.115, -0.076, 0.262), (0.8, -0.6, 0), 0.036, 0.95, 2.4), ((-0.115, -0.06, 0.262), (-0.8, -0.6, 0), 0.032, 1.35, 0.4), ((-0.088, -0.085, 0.322), (-0.6, -0.8, 0), 0.0145, 1.3, 1.0), ((-0.055, 0.1, 0.345), (-0.3, 1, 0), 0.03, 1.2, 0.8), ((0.045, 0.1, 0.302), (0.3, 1, 0), 0.034, 1.2, 1.9), ((0.05, 0.095, 0.372), (0.3, 1, 0), 0.013, 1.2, 0.2), ((-0.02, 0.11, 0.28), (0, 1, 0), 0.0125, 1.1, 3.0)):
        blot(c, n, r, t, s, trunk_)
    for a, L in (("R", (((0.15, -0.02, 0.41), (0.6, -0.4, 0.7), 0.031, 0.8, 0.5), ((0.205, -0.03, 0.365), (0.9, -0.4, 0.2), 0.014, 0.9, 1.0), ((0.187, -0.09, 0.335), (0.5, -0.6, 0.65), 0.027, 0.75, 1.7), ((0.21, -0.085, 0.28), (0.8, -0.6, -0.2), 0.015, 0.9, 0.2))),
                 ("L", (((-0.14, -0.03, 0.42), (-0.5, -0.5, 0.7), 0.026, 0.7, 0.9), ((-0.235, -0.06, 0.3), (-0.85, -0.5, 0), 0.029, 1.25, 1.4), ((-0.195, -0.105, 0.278), (-0.2, -0.9, -0.3), 0.0135, 1.1, 0.5), ((-0.2, 0.04, 0.34), (-0.6, 0.8, 0), 0.024, 1.2, 2.0)))):
        for q in L:
            blot(*q, ["arm" + a])
    for a, L in (("R", (((0.135, -0.05, 0.125), (0.75, -0.65, 0), 0.03, 1.1, 0.8), ((0.158, -0.03, 0.082), (0.95, -0.3, 0), 0.0145, 1.2, 0.2), ((0.105, 0.075, 0.13), (0.4, 0.9, 0), 0.022, 1.2, 1.5))),
                 ("L", (((-0.13, -0.045, 0.128), (-0.75, -0.65, 0), 0.031, 1.3, 1.9), ((-0.095, -0.075, 0.1), (-0.3, -0.95, 0), 0.0125, 1.2, 0.7), ((-0.05, -0.08, 0.17), (-0.3, -0.95, 0), 0.014, 1.3, 0.7)))):
        for q in L:
            blot(*q, ["thigh" + a, "shin" + a])



def add_ears(b):
    """The ears: a thick round of orange fur wound into a curl, the line of the curl dark between its turns."""
    for s, a in ((1, "R"), (-1, "L")):
        c = HC + np.array([0.089 * s, 0.002, 0.104]); n = unit(0.16 * s, -1, 0.1); x = unit(*np.cross((0, 0, 1), n)); y = np.cross(n, x)
        V, F = ell((0, 0, 0), (1, 1, 1), sub=4)
        b.add("ear" + a, (c + (V[:, :1] * x + V[:, 1:2] * y) * 0.042 + V[:, 2:] * n * 0.021, F), SPOT, "ear" + a)
        t = np.linspace(0, 1, 34); th = 0.6 + 2 * math.pi * 1.7 * t; r = 0.0035 + 0.0295 * t
        P = [c + (x * math.cos(q) * s + y * math.sin(q)) * g + n * (0.0215 * math.sqrt(max(1 - (g / 0.0425) ** 2, 0.0)) - 0.0005) for q, g in zip(th, r)]
        b.add("earcurl" + a, outward(tube(P, np.interp(t, [0, 0.1, 0.9, 1], [0.0025, 0.0036, 0.0036, 0.0015]), seg=8, per=1)), CURL, "ear" + a, fuse=False)
        for i, (g, L) in enumerate(((100, 0.024), (62, 0.022))):          # the tuft where the curl ends
            d = x * math.cos(math.radians(g)) * s + y * math.sin(math.radians(g)); w = unit(*(d * 0.6 + (np.cross(n, d) * s) * 0.9))
            p = c + d * 0.036
            b.add(f"eartuft{a}{i}", lick([p - w * 0.012, p + w * 0.004, p + w * L * 0.55, p + w * L], [0.011, 0.0125, 0.008, 0.001], n, 0.8), SPOT, "ear" + a, fuse=False)


def add_face(b, tree):
    k = b.k
    n = unit(0, -1, 0.25); c = HC + (0, -0.137, -0.017)
    b.add("nose", ell(c, (0.019, 0.0095, 0.0115), rot=(-12, 0, 0), sub=3, deform=lambda V: V * np.stack([1 + 0.35 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1)), NOSE, "head", fuse=False, surface="skin")
    # the smile, higher on +X, where the tongue comes out over the lip
    def line(name, L, R):
        P = []
        for q in spline([HC + np.array(p) for p in L], n=17):
            d = unit(q[0] * 3, -1, -0.1); h, nr = cast(tree, q + np.array(d) * 0.1, -np.array(d)); P.append(q if h is None else h + nr * 0.001)
        b.add(name, outward(tube(P, np.interp(np.linspace(0, 1, 17), np.linspace(0, 1, len(R)), R), seg=8, per=2)), INK, "head", fuse=False)
        return P
    line("smile", ((-0.047, -0.115, -0.052), (-0.024, -0.13, -0.058), (0, -0.132, -0.05), (0.028, -0.13, -0.056), (0.052, -0.11, -0.04)), (0.002, 0.0042, 0.0042, 0.0042, 0.002))
    line("philtrum", ((0, -0.135, -0.028), (0, -0.135, -0.04), (0, -0.135, -0.05)), (0.0032, 0.0032, 0.0032))
    p, nr = cast(tree, HC + (0.047, -0.25, -0.04), (0, 1, 0))
    b.add("tongue", lick([p + (-0.013, 0.003, -0.013), p + (-0.002, -0.004, -0.007), p + (0.009, -0.003, 0.005), p + (0.0125, 0.0, 0.017)], [0.009, 0.0125, 0.0115, 0.005], nr, 0.7), TONGUE, "head", fuse=False, surface="skin")


def add_fur(b, tree):
    n = 0
    def tuft(o, d, way, L, r, bone, flick=0.25, colour=CREAM):
        nonlocal n
        p, nr = cast(tree, o, d)
        if p is not None:
            lock(b, f"tuft{n}", p - nr * r * 0.35, nr, way, L, r, colour, bone, flick=flick, f=0.65)
        n += 1
    for s in (1, -1):
        for z, L, w in ((0.488, 0.04, -0.25), (0.462, 0.046, -0.5), (0.435, 0.042, -0.8)):                       # the cheeks
            tuft((0.4 * s, 0.008, z), (-s, 0, 0), (s * 0.4, 0.75, w), L, 0.0155, "head", 0.5)
        tuft((0.4 * s, 0.01, 0.4), (-s, 0, -0.1), (0.3 * s, 0.5, 0.9), 0.036, 0.013, "arm" + ("R" if s > 0 else "L"), 0.4)
        a = "R" if s > 0 else "L"
        for i, (dy, z) in enumerate(((0.012, 0.15), (0.03, 0.122), (0.0, 0.112), (0.022, 0.09))):                                     # the thighs
            tuft((0.4 * s, dy, z), (-s, 0, 0), (0.2 * s, 0.6, -0.8), 0.046, 0.0155, "leg" + a, 0.36)
    for i, (o, d, way, L) in enumerate((((0.3, 0.02, 0.35), (-1, 0, -0.1), (0.4, 0.6, -0.6), 0.048), ((0.3, 0.0, 0.325), (-1, 0, 0), (0.4, 0.6, -0.8), 0.05), ((0.3, -0.03, 0.295), (-1, 0, 0.1), (0.2, 0.7, -0.9), 0.046), ((0.17, 0.3, 0.34), (0, -1, 0), (0.3, 0.5, -0.8), 0.042))):
        tuft(o, d, way, L, 0.016, "armR", 0.35)
    for i, (o, d, way, L) in enumerate((((-0.4, -0.005, 0.315), (1, 0, 0), (-0.3, 0.7, -0.6), 0.046), ((-0.4, -0.025, 0.285), (1, 0, 0.1), (-0.3, 0.7, -0.8), 0.044), ((-0.18, -0.03, 0.1), (0, 0, 1), (-0.1, 0.7, -0.6), 0.042), ((-0.17, 0.3, 0.33), (0, -1, 0), (-0.3, 0.5, -0.8), 0.042))):
        tuft(o, d, way, L, 0.0155, "armL", 0.35)
    # a cowlick on the crown, and a tuft on the breast
    for i, (x, y, w, L) in enumerate(((0.004, -0.062, (0.7, -0.5, 0.2), 0.05), (-0.018, -0.055, (-0.6, -0.5, 0.2), 0.046), (0.016, -0.03, (0.8, 0.1, 0.3), 0.05), (-0.014, -0.022, (-0.6, 0.5, 0.3), 0.05), (0.004, -0.01, (0.3, 0.8, 0.3), 0.048))):
        tuft((x, y, 0.8), (0, 0, -1), w, L, 0.0165, "head", 0.32)
    for x, z, L in ((0.012, 0.366, 0.036), (-0.008, 0.35, 0.04), (0.006, 0.33, 0.036)):
        tuft((x, -0.4, z), (0, 1, 0), (x * 12, 0, -1), L, 0.012, "body", 0.35, "#EAD6B4")
    for i in range(7):                                         # the tail's fluff
        a = 2 * math.pi * i / 7; o = np.array([math.cos(a), 0.55, math.sin(a)])
        lock(b, f"tailfluff{i}", np.array([0, 0.142, 0.178]) + unit(*o) * 0.026, o, (math.cos(a) * 0.5, 1, math.sin(a) * 0.5 + 0.1), 0.032, 0.0145, CREAM, "body", flick=0.2)


def add_sash(b, tree):
    """The sash, wound flush with three folds; its knot a little to -X, two torn ends let down from it."""
    n = 72; prof = ((-0.0285, -0.004), (-0.025, 0.0075), (-0.016, 0.0105), (-0.0105, 0.0065), (-0.004, 0.0112), (0.006, 0.0105), (0.0105, 0.006), (0.0165, 0.0105), (0.024, 0.0072), (0.0275, -0.004)); m = len(prof)
    V, C, S = [], [], []
    for i in range(n):
        a = 2 * math.pi * i / n; d = np.array([math.sin(a), -math.cos(a), 0]); z0 = WAIST - 0.007 * math.cos(a) + 0.004 * math.sin(2 * a + 1)
        rr = [0.5 - np.linalg.norm(cast(tree, d * 0.5 + (0, 0, z0 + dz), -d)[0] - d * 0.5 - (0, 0, z0 + dz)) for dz, _ in prof]
        r = max(rr)
        for j, (dz, o) in enumerate(prof):
            V.append(d * (r * 0.75 + rr[j] * 0.25 + o + 0.002 * math.sin(3 * a + j)) + (0, 0, z0 + dz)); C.append(srgb(SASH2 if j in (0, 3, 6, 9) else (SASH3 if j in (4, 7) else SASH)))
        S.append(d * r + (0, 0, z0))
    F = [[i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j] for i in range(n) for j in range(m)]
    b.add("sash", outward((np.array(V), F)), None, "body", tint=np.array(C), fuse=False, surface="cloth")
    c = np.array([-0.022, S[0][1] - 0.012, WAIST - 0.012])
    b.add("knot", ell(c, (0.027, 0.018, 0.025), rot=(0, 18, 0), sub=3), SASH, "body", fuse=False, surface="cloth")
    b.add("knotband", lick([c + (0.018, 0.0, 0.025), c + (0.008, -0.013, 0.01), c + (-0.006, -0.014, -0.012), c + (-0.012, -0.003, -0.026)], [0.008, 0.0125, 0.0125, 0.008], (0, 1, 0), 0.6), SASH3, "body", fuse=False, surface="cloth")
    for i, (L, W, x0, lean, rag) in enumerate(((0.09, 0.034, -0.012, -0.012, ((0.0, 0.86), (0.22, 1.0), (0.4, 0.84), (0.62, 0.97), (0.8, 0.8), (1.0, 0.9))), (0.135, 0.04, 0.012, 0.03, ((0.0, 0.88), (0.2, 0.97), (0.36, 0.85), (0.55, 1.06), (0.72, 0.86), (1.0, 0.95))))):
        def at(u, v, l, x0=x0, lean=lean, L=L):              # u across, v down
            t = np.asarray(v) / L; u = np.asarray(u)
            return np.stack([c[0] + x0 + u + lean * t, c[1] - 0.008 - 0.012 * np.sin(np.clip(t, 0, 1) * 2.2) + 0.006 * np.sin(u * 160 + i) - 0.1 * u * 0.2 - np.asarray(l), c[2] - 0.005 - np.asarray(v)], -1)
        O = [(-0.32 * W, 0.0), (0.32 * W, 0.0)] + [(W * (0.5 + 0.1 * q) if q > 0 else 0, L * q) for q in (0.35, 0.7)] + [(W * (0.6 - 1.2 * p), L * q) for p, q in rag] + [(-W * (0.5 + 0.1 * q), L * q) for q in (0.7, 0.35)]
        b.add(f"end{i}", cutout(at, O, 0.006 + 0.004 * i, 0.0125, 0.02), (SASH, SASH3)[i], "body", fuse=False, surface="cloth")
        b.add(f"fold{i}", cutout(at, [(-0.03 * W, L * 0.08), (0.05 * W, L * 0.08), (0.12 * W, L * 0.62), (0.02 * W, L * 0.66)], 0.0075 + 0.004 * i, 0.006, 0.02), SASH2, "body", fuse=False, surface="cloth")
    return S


def add_gourd(b, S):
    """The gourd at the hip: two bulbs and a spout, a glaze of light on each, slung by a cord round its waist."""
    c = np.array([0.196, -0.072, 0.142]); d = unit(-0.36, -0.2, 0.9)
    prof = [(0, -0.052), (0.02, -0.0505), (0.039, -0.038), (0.051, -0.014), (0.0525, 0.004), (0.046, 0.025), (0.033, 0.042), (0.0255, 0.051), (0.0275, 0.061), (0.0345, 0.074), (0.036, 0.087), (0.031, 0.102), (0.02, 0.115), (0.0135, 0.126), (0.012, 0.14), (0.0145, 0.147), (0.0145, 0.152), (0.0085, 0.153), (0.008, 0.145), (0, 0.144)]
    P = spline([(r, s, 0) for r, s in prof], per=2)[:, :2]; P[:, 0] = np.maximum(P[:, 0], 0); P[0, 0] = P[-1, 0] = 0
    V, F = lathe(c, d, [tuple(p) for p in P], seg=32)
    s = (V - c) @ d; q = np.linalg.norm(V - c - np.outer(s, d), axis=1)
    N = (V - c - np.outer(s, d)) / np.maximum(q, 1e-6)[:, None]
    t = np.clip(0.55 - 0.5 * (N @ unit(0.2, -0.6, 0.75)), 0, 1)[:, None] * 0.75
    C = srgb(GOURD) * (1 - t) + srgb(GOURD2) * t; C[(s > 0.143) & (q < 0.0095)] = srgb("#3A2618")
    b.add("gourd", (V, F), None, "body", tint=C, fuse=False, surface="shell")
    for i, (a, r, z) in enumerate(((0.0, 0.0515, 0.012), (0.0, 0.035, 0.09))):
        n = unit(*(np.array(unit(-0.1, -0.75, 0.65)) - d * (np.array(unit(-0.1, -0.75, 0.65)) @ d))); V, F = ell((0, 0, 0), (0.0135 - 0.005 * i, 0.0135 - 0.005 * i, 0.0095 - 0.003 * i), sub=2); V = V - np.outer(V @ n, n) * 0.7
        b.add(f"glaze{i}", (c + d * z + n * r + V, F), "#E2BC92", "body", fuse=False, surface="shell")
    x = unit(*np.cross(d, (0, 1, 0))); y = np.cross(d, x)
    for j, (z, r) in enumerate(((0.0465, 0.0345), (0.0555, 0.0325))):
        L = [c + d * (z + 0.003 * math.sin(2 * t)) + (x * math.cos(t) + y * math.sin(t)) * r for t in np.linspace(0, 2 * math.pi, 25)]
        for i, sh in enumerate(cord(L, 0.0078, strands=2, turns=9, seg=6, per=2)):
            b.add(f"cord{j}{i}", outward(sh), (ROPE, "#9A7F5A")[i], "body", fuse=False)
    w = c + d * 0.05; front = unit(-0.55, -0.8, 0.0)
    # to the sash, and two knotted ends
    a = np.array(S[int(72 * 62 / 360)]) + unit(0.8, -0.5, 0) * 0.01
    for i, sh in enumerate(cord([a, (a + w) / 2 + (0.0, -0.012, -0.004), w - front * -0.03], 0.0075, strands=2, turns=3, seg=6)):
        b.add(f"sling{i}", outward(sh), (ROPE, "#9A7F5A")[i], "body", fuse=False)
    k0 = w + front * 0.041
    b.add("cordknot", ell(k0, (0.0135, 0.0115, 0.0125), sub=2), ROPE, "body", fuse=False)
    for j, (dx, L) in enumerate(((-0.02, 0.062), (0.0, 0.08))):
        e = k0 + (dx, -0.006, -L)
        for i, sh in enumerate(cord([k0, k0 + (dx * 0.7, -0.008, -L * 0.45), e], 0.0066, strands=2, turns=4, seg=6)):
            b.add(f"cordend{j}{i}", outward(sh), (ROPE, "#9A7F5A")[i], "body", fuse=False)
        b.add(f"tassel{j}", lathe(e + (0, 0, 0.006), (0, 0, -1), [(0, 0), (0.0085, 0.002), (0.009, 0.007), (0.0065, 0.009), (0.0115, 0.024), (0, 0.022)], seg=10), ROPE, "body", fuse=False)


def whirlpanda(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(k)
    # the trunk alone, for what is wound round it: the arms, the paws and the tail stand before it
    whole = k.parts; k.parts = [p for p in whole if p["name"].startswith(("belly", "chest", "seat", "thigh"))]
    trunk = b.skin(0.0066); k.parts = whole
    tree = b.skin(0.0066)

    add_sash_at = add_sash(b, trunk)
    add_gourd(b, add_sash_at)
    add_ears(b); add_face(b, tree); add_fur(b, tree); add_spots(b, tree, trunk)
    # the patches round the eyes stay whatever the eyes do
    n = unit(0.5, -0.86, 0.08); p, nr = on_ell(FC, FR, (0.52, -0.82, 0.3))
    k.decal(p, n, (0.031, 0.036), PATCH, up=(-0.25, 0, 1), eps=0.003, rings=12, segs=64, mirror=True)

    # the arms are a mesh of their own, or the hanging paw drags a web of the belly up with it
    arms = [p for p in k.parts if p["fuse"] and p["name"].startswith(("arm", "paw", "finger"))]
    k.parts = [p for p in k.parts if not any(p is q for q in arms)]
    b.build(voxel=0.0068, smooth=6, band=0.005, wband=0.035)
    look = spiral_look(1.75, 0.235, 1, start=0.06, end=0.86, ground=PATCH, ink=SPIRAL)
    up = (-0.25, 0, 1)
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), (up[0] * s, 0, 1), reach=0.0022), n * (s, 1, 1)) for s in (1, -1)]
    def lay(state):
        f = eye_look(state, look, srgb(PATCH), srgb(SPIRAL), line=0.17)
        fine = state in ("Open", "Fierce")
        for s, (q, m) in zip((1, -1), E):
            k.decal(q, m, (0.0255, 0.0265), f if s > 0 else (lambda u, v: f(-u, v)), up=(up[0] * s, 0, 1), eps=0.0058, rings=40 if fine else 30, segs=140 if fine else 96)
    k.eye_states(lay)
    k.parts = arms
    k.build(voxel=0.0068, smooth=6, name="arms")
    k.export(out)


if __name__ == "__main__":
    whirlpanda(*args())
