# Regimonolith (No. 2377 of our own, grown from Regirock) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/regimonolith.py -- <the export's Regimonolith.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2377-Regimonolith.jpg): Regirock risen into a standing giant of brown
# boulders: two standing stones on its shoulders bear a long lintel over a face that is one flat stone, and on that stone
# Regirock's dots have become a ring of eight lit ones joined by a line. A dark boulder on each shoulder, two slabs for a
# breast, banded stones down the belly, forearms plated with heavy overlapping stones, fists of blocks, bent legs with a
# dark stone at each knee, and feet of two and three blocks. Every stone is a loose hull over a dark fused frame.
# The frame of the three golems is here: regiglacier.py and regiferrum.py take Golem (stones whose faces each have a tone
# of their own), boulder, block, ring_on, and lamps (the lit dots, which are the eyes) through sibling("regimonolith").
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Euler, Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, lathe, loop, srgb, unit, spread, boxy, sibling, args

Bird = sibling("glacirune").Bird
line_on = sibling("reefcrown").line_on
LIGHT = unit(0.15, -0.22, 0.95)


# ==== the frame of the three golems ==========================================================================================
def turned(P, rot):
    return np.asarray(P, float) @ np.array(Euler([math.radians(a) for a in rot]).to_matrix()).T


def block(c, half, rot=(0, 0, 0), seed=0, cham=0.27, jit=0.05, taper=(0.0, 0.0), merge=16.0):
    """A quarried stone: a box with its edges cut back and its corners moved by chance, its top wider or narrower (taper)."""
    rs = np.random.RandomState(seed); P = []
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            for z in (-1, 0, 1):
                n = abs(x) + abs(y) + abs(z)
                if n:
                    P.append(np.array([x, y, z], float) * (1 - cham * (n - 1) / 2) * (1 + jit * rs.randn(3)))
    P = np.array(P); P[:, :2] *= 1 + np.array(taper)[None] * P[:, 2:]
    return hull(turned(P * np.array(half), rot) + np.array(c), merge=merge)


def boulder(c, half, rot=(0, 0, 0), seed=0, n=22, square=2.6, jit=0.09, merge=9.0):
    """A field stone: points spread over a squared ball, each moved a little, and the flat faces between them."""
    rs = np.random.RandomState(seed)
    P = boxy(square)(spread(n, seed * 1.3)) * (1 + jit * rs.randn(n, 1))
    return hull(turned(P * np.array(half), rot) + np.array(c), merge=merge)


def faced(V, F, tones, seed=0, wild=0.05, at=(0.5, -0.36)):
    """A tone a face: light where it looks up and forward, dark where it looks down or away, each a little by chance."""
    V = np.asarray(V); C = np.zeros((len(V), 3)); rs = np.random.RandomState(seed + 7)
    for f in F:
        n = sum(np.cross(V[f[i]] - V[f[0]], V[f[i + 1]] - V[f[0]]) for i in range(1, len(f) - 1)); n = n / max(np.linalg.norm(n), 1e-12)
        l = n @ LIGHT
        C[f] = srgb(tones[0] if l > at[0] else tones[1] if l > at[1] else tones[2]) * (1 + wild * rs.randn())
    return np.clip(C, 0, 1)


class Golem(Bird):
    def stone(self, name, shape, tones, bone, seed=0, surface=None, **kw):
        V, F = shape
        self.add(name, (V, F), None, bone, tint=faced(V, F, tones, seed, **kw), fuse=False, surface=surface)
        return BVHTree.FromPolygons(np.asarray(V).tolist(), F)

    def pair(self, name, make, tones, bone, seed=0, **kw):
        """A stone each side, alike but not the same: make(s, seed) gives it for the side s."""
        return [self.stone(f"{name}{'R' if s > 0 else 'L'}", make(s, seed + (s < 0) * 50), tones, bone.format(s="R" if s > 0 else "L"), seed + (s < 0) * 50, **kw) for s in (1, -1)]


def ring_on(tree, c, R, n, turn=90.0, spread_=0.02, extra=()):
    """n places round a ring on whatever a ray from the front meets, each with the way the ground there faces."""
    out = []
    for i in range(n):
        a = math.radians(turn + 360.0 * i / n); out.append((c[0] + R * math.cos(a), c[1] + R * math.sin(a), 1.0))
    out += [(c[0] + x, c[1] + z, q) for x, z, q in extra]
    def hit(x, z):
        h = tree.ray_cast(Vector((x, -1.0, z)), Vector((0, 1, 0)))
        return np.array(h[0])
    S = []
    for x, z, q in out:
        a, b, d, e = hit(x - spread_, z), hit(x + spread_, z), hit(x, z - spread_), hit(x, z + spread_)
        nr = np.cross(b - a, e - d); nr = nr / np.linalg.norm(nr); nr = nr if nr[1] < 0 else -nr
        S.append((hit(x, z), nr, q))
    return S


def lamps(k, state, spots, r, lit, heart, dim, hot, bone, low):
    """
    The lit dots, which are the eyes, as loose glasses in the five states: open they shine round a pale heart; shut they
    are dark glass; squeezed they shrink to points; fierce they swell and burn deeper; and to smile the lower half of the
    ring (below the height low) stays lit and the rest goes out.
    """
    glow = lambda c: tuple(np.maximum(srgb(c), (0.46, 0, 0)))
    for i, (p, n, q) in enumerate(spots):
        R = r * q; on = state in ("Open", "Fierce", "Squeeze") or (state == "Smile" and p[2] < low)
        if state == "Squeeze":
            R *= 0.55
        elif state == "Fierce":
            R *= 1.16
        elif state == "Smile" and on:
            R *= 1.1
        h = 0.45 if on else 0.2
        dome = [(0, -0.3 * r), (R, -0.3 * r), (R, 0.12 * R), (R * 0.82, h * 0.72 * R), (R * 0.45, h * R), (0, h * 1.08 * R)]
        c = (hot if state == "Fierce" else lit) if on else dim
        k.add(f"lamp{i}", lathe(p, n, dome, seg=18), c, bone, fuse=False, glow=glow(c) if on else None, surface="shell")
        if on and state != "Squeeze":
            e = 0.5 * R
            k.add(f"heart{i}", lathe(p + n * h * 1.0 * R, n, [(0, -0.1 * R), (e, -0.1 * R), (e * 0.7, 0.14 * R), (0, 0.18 * R)], seg=14), heart, bone, fuse=False, glow=glow(heart), surface="shell")


# ==== Regimonolith ===========================================================================================================
BROWN = ("#A48C67", "#80694F", "#4E4338")
LINT = ("#9C8D70", "#7B6C56", "#463E36")
DARK = ("#786552", "#5E5045", "#3B342F")
SLATE = ("#6E675A", "#565146", "#38352F")
RUST = ("#8C735A", "#6F5A47", "#443A32")
CORE, CRACK = "#2A231E", "#332A24"
AMBER, HEART, DIM, HOT, LINE = "#FFA62E", "#FFE39A", "#6A4420", "#FF7A14", "#7A431A"

GROW = 1.12                    # the stones of the limbs close up on one another
FACE, FACE_R, DOT = (0.0, 0.742), 0.071, 0.0195


def add_core(b):
    b.add("trunk", ell((0, 0.005, 0.565), (0.17, 0.095, 0.15), deform=boxy(2.6)), CORE, "body")
    b.add("waist", ell((0, 0.0, 0.41), (0.13, 0.09, 0.11)), CORE, "body")
    b.add("neck", ell((0, 0.01, 0.71), (0.105, 0.05, 0.1)), CORE, "body")
    for s, q in ((1, "R"), (-1, "L")):
        b.add(f"arm{q}", tube([(0.2 * s, 0, 0.62), (0.262 * s, 0.0, 0.52), (0.318 * s, -0.025, 0.4), (0.33 * s, -0.05, 0.25)], [0.05, 0.05, 0.055, 0.05]), CORE, f"arm{q}")
        b.add(f"leg{q}", tube([(0.085 * s, 0, 0.33), (0.13 * s, -0.012, 0.21), (0.145 * s, 0.005, 0.065)], [0.055, 0.05, 0.05]), CORE, f"leg{q}")


def add_head(b):
    # the face: one stone with a broad flat front, a hand's breadth before the standing stones
    P = []
    for x, z in ((-0.112, 0.7), (-0.098, 0.8), (-0.062, 0.85), (0.045, 0.856), (0.1, 0.815), (0.116, 0.71), (0.09, 0.64), (0.02, 0.618), (-0.07, 0.625)):
        P += [((x * 0.88), -0.158, 0.74 + (z - 0.74) * 0.88), (x, -0.13, z), (x * 0.96, 0.03, 0.74 + (z - 0.74) * 0.95)]
    face = b.stone("face", hull(P, merge=6), ("#A2906F", "#8A7758", "#54483B"), "head", 3, wild=0.03, at=(0.62, 0.0))
    b.stone("nape", boulder((0.0, 0.085, 0.725), (0.125, 0.075, 0.1), seed=5), RUST, "head", 5)
    b.pair("post", lambda s, q: block((0.142 * s, 0.028, 0.735), (0.044, 0.066, 0.13), rot=(0, 4 * s, 5 * s), seed=q, taper=(-0.1, -0.08), cham=0.36), BROWN, "body", 11)
    b.pair("wedge", lambda s, q: block((0.15 * s, -0.062, 0.675), (0.036, 0.036, 0.062), rot=(8, 10 * s, 20 * s), seed=q, taper=(-0.45, -0.3)), BROWN, "body", 14)
    lint = b.stone("lintel", block((0.004, 0.02, 0.886), (0.236, 0.084, 0.052), rot=(0, -2.2, 0), seed=21, cham=0.2, jit=0.045, merge=9), LINT, "body", 21, at=(0.6, -0.1))
    b.stone("lintelend", block((0.21, 0.052, 0.884), (0.05, 0.07, 0.042), rot=(0, -4, -8), seed=23, cham=0.26), RUST, "body", 23)
    return face, lint


def add_trunk(b):
    T = {}
    b.pair("shoulder", lambda s, q: boulder((0.272 * s, -0.005, 0.678), (0.113, 0.122, 0.116), rot=(0, 14 * s, 18 * s), seed=q, n=20, square=2.8, merge=13), DARK, "body", 31)
    T["pec"] = b.pair("pec", lambda s, q: block((0.1 * s, -0.088, 0.575), (0.099, 0.072, 0.077), rot=(4, 5 * s, 11 * s), seed=q, cham=0.28, taper=(0.06, 0)), BROWN, "body", 41)
    b.pair("rib", lambda s, q: block((0.143 * s, -0.04, 0.462), (0.054, 0.076, 0.056), rot=(0, 16 * s, 24 * s), seed=q), RUST, "body", 43)
    T["abd"] = [b.stone("belly", block((-0.004, -0.092, 0.48), (0.088, 0.054, 0.041), seed=45, cham=0.3), BROWN, "body", 45)]
    b.stone("navel", block((0.004, -0.09, 0.411), (0.088, 0.057, 0.05), rot=(6, 0, 0), seed=46, cham=0.4, taper=(0.18, 0)), SLATE, "body", 46)
    b.pair("flank", lambda s, q: block((0.111 * s, -0.035, 0.396), (0.044, 0.074, 0.046), rot=(0, 10 * s, 20 * s), seed=q), RUST, "body", 47)
    b.pair("hip", lambda s, q: block((0.08 * s, -0.045, 0.352), (0.082, 0.072, 0.033), rot=(0, -20 * s, 10 * s), seed=q), RUST, "body", 48)
    b.stone("pelvis", block((0.0, -0.056, 0.307), (0.058, 0.055, 0.052), seed=49, taper=(0.36, 0.2), cham=0.36), BROWN, "body", 49)
    # behind: great slabs across the shoulders, smaller down to the hips
    b.pair("scapula", lambda s, q: block((0.1 * s, 0.086, 0.638), (0.107, 0.066, 0.075), rot=(-8, 6 * s, -8 * s), seed=q), BROWN, "body", 51)
    b.pair("lat", lambda s, q: block((0.094 * s, 0.082, 0.506), (0.098, 0.064, 0.071), rot=(4, -6 * s, -10 * s), seed=q), RUST, "body", 53)
    b.pair("loin", lambda s, q: block((0.072 * s, 0.066, 0.413), (0.072, 0.058, 0.046), seed=q), BROWN, "body", 55)
    b.stone("sacrum", block((0, 0.055, 0.337), (0.132, 0.066, 0.058), seed=57, taper=(0.24, 0)), RUST, "body", 57)
    return T


def add_arms(b):
    for s, q in ((1, "R"), (-1, "L")):
        arm = f"arm{q}"; o = 0 if s > 0 else 50
        def put(name, c, half, rot, tones, seed, **kw):
            b.stone(name + q, block((c[0] * s, c[1], c[2]), np.array(half) * GROW, rot=(rot[0], rot[1] * s, rot[2] * s), seed=seed + o, **kw), tones, arm, seed + o)
        put("upper", (0.247, -0.02, 0.527), (0.062, 0.07, 0.064), (0, -18, 10), BROWN, 61, cham=0.3)
        put("upperb", (0.298, 0.03, 0.53), (0.046, 0.06, 0.05), (0, -18, 0), DARK, 62)
        # the forearm: three heavy plates down its outer side, each over the next, and two stones within
        put("spur", (0.352, -0.012, 0.468), (0.052, 0.075, 0.066), (0, -14, 8), BROWN, 63, taper=(-0.3, -0.25), cham=0.3)
        put("plate", (0.366, -0.03, 0.392), (0.056, 0.086, 0.043), (4, -12, 6), RUST, 64, cham=0.32)
        put("cuff", (0.367, -0.046, 0.322), (0.058, 0.088, 0.036), (6, -10, 4), SLATE, 65, cham=0.32)
        put("inner", (0.286, -0.03, 0.424), (0.044, 0.068, 0.058), (0, -10, 0), RUST, 66)
        put("innerb", (0.297, -0.046, 0.33), (0.046, 0.072, 0.052), (4, -8, 0), BROWN, 67)
        # the fist: a block of a hand, four knuckles rolled under it and a thumb of two stones across the front
        put("hand", (0.332, -0.065, 0.236), (0.073, 0.07, 0.056), (4, -6, 4), BROWN, 68, cham=0.36)
        for i in range(4):
            x = 0.387 - 0.036 * i
            put(f"knuckle{i}", (x, -0.108 - 0.008 * math.sin(i), 0.178 + 0.004 * (i % 2)), (0.0205, 0.031, 0.034), (12, 0, 0), RUST if i % 2 else BROWN, 70 + i, cham=0.36, jit=0.04)
            put(f"finger{i}", (x, -0.055, 0.162), (0.02, 0.04, 0.026), (0, 0, 0), RUST, 75 + i, cham=0.36, jit=0.04)
        put("thumb", (0.27, -0.112, 0.232), (0.024, 0.03, 0.04), (16, 16, 0), BROWN, 80, jit=0.04)
        put("thumbtip", (0.279, -0.139, 0.182), (0.021, 0.024, 0.029), (24, -20, 0), RUST, 81, jit=0.04)


def add_legs(b):
    for s, q in ((1, "R"), (-1, "L")):
        leg = f"leg{q}"; o = 0 if s > 0 else 50
        def put(name, c, half, rot, tones, seed, **kw):
            b.stone(name + q, block((c[0] * s, c[1], c[2]), np.array(half) * GROW, rot=(rot[0], rot[1] * s, rot[2] * s), seed=seed + o, **kw), tones, leg, seed + o)
        put("thigh", (0.121, -0.03, 0.265), (0.07, 0.078, 0.084), (-8, -16, 10), BROWN, 83, taper=(0.14, 0.1))
        put("ham", (0.142, 0.042, 0.248), (0.05, 0.048, 0.066), (6, -12, 0), DARK, 84)
        put("knee", (0.146, -0.094, 0.186), (0.039, 0.03, 0.036), (0, 0, 14), SLATE, 85, cham=0.44)
        put("shin", (0.151, -0.012, 0.118), (0.069, 0.074, 0.06), (0, 0, 8), BROWN, 86, cham=0.32, taper=(-0.08, -0.08))
        put("calf", (0.158, 0.05, 0.112), (0.05, 0.04, 0.054), (0, 0, 0), RUST, 87)
        put("heel", (0.156, 0.048, 0.037), (0.055, 0.046, 0.031), (0, 0, 0), DARK, 88)
        for i, (x, w) in enumerate(((0.198, 0.034), (0.137, 0.039))):
            put(f"toe{i}", (x, -0.066 - 0.012 * i, 0.039), (w, 0.062, 0.034), (0, 0, 6 - 6 * i), RUST if i else BROWN, 89 + i, cham=0.3, taper=(-0.1, -0.16), jit=0.03)


def add_cracks(b, face, lint, T):
    k = b.k; f = (0, 1, 0)
    for i, P in enumerate(([(0.06, -1, 0.816), (0.052, -1, 0.80), (0.066, -1, 0.783)], [(-0.02, -1, 0.632), (-0.012, -1, 0.652), (-0.024, -1, 0.664)], [(0.058, -1, 0.638), (0.066, -1, 0.665), (0.088, -1, 0.68)])):
        line_on(k, face, f"crackf{i}", [(x, -0.4, z) for x, _, z in P], f, 0.0036, CRACK, "head")
    for i, P in enumerate(([(-0.16, 0.9), (-0.1, 0.89), (-0.03, 0.902), (0.03, 0.914)], [(0.12, 0.93), (0.108, 0.9), (0.122, 0.878), (0.112, 0.85)], [(-0.12, 0.855), (-0.07, 0.862), (-0.03, 0.858)])):
        line_on(k, lint, f"crackl{i}", [(x, -0.4, z) for x, z in P], f, 0.0042, CRACK, "body")
    for j, (s, tr) in enumerate(zip((1, -1), T["pec"])):
        for i, P in enumerate(([(0.035, 0.585), (0.08, 0.6), (0.13, 0.62)], [(0.06, 0.55), (0.1, 0.562), (0.135, 0.585)]) if s > 0 else ([(0.085, 0.632), (0.078, 0.612), (0.09, 0.59)], [(0.04, 0.545), (0.085, 0.56), (0.135, 0.585)])):
            line_on(k, tr, f"crackp{j}{i}", [(x * s, -0.4, z) for x, z in P], f, 0.0038, CRACK, "body")


def regimonolith(src, out):
    k = Kit(src, coat="shell"); b = Golem(k)
    add_core(b)
    face, lint = add_head(b)
    T = add_trunk(b)
    add_arms(b); add_legs(b)
    add_cracks(b, face, lint, T)
    spots = ring_on(face, FACE, FACE_R, 8)
    b.add("ringline", loop([p + n * 0.001 for p, n, _ in spots], 0.0052, seg=8, per=5), LINE, "head", fuse=False)
    for i, (p, n, q) in enumerate(spots):
        b.add(f"rim{i}", lathe(p, n, [(0, -0.008), (DOT * 1.32, -0.008), (DOT * 1.26, 0.0045), (0, 0.0045)], seg=18), LINE, "head", fuse=False)
    b.build(voxel=0.011, band=0.004, wband=0.03)
    spots = [(p + n * 0.0045, n, q) for p, n, q in spots]
    k.eye_states(lambda state: lamps(k, state, spots, DOT, AMBER, HEART, DIM, HOT, "head", FACE[1] + 0.015))
    k.export(out)


if __name__ == "__main__":
    regimonolith(*args())
