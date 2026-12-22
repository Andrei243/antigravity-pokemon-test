# Smoglom (No. 2110 of our own, grown from Weezing) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/smoglom.py -- <the export's Smoglom.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2110-Smoglom.jpg): Weezing burnt to cinder. A third and smallest
# ball has joined the two, and where each has grown onto the great one the rock is split by a jagged seam of fire that
# runs out in cracks over both; the bumps have become lumps of clinker, the vents craters that smoke. The great ball
# keeps the bored scowl, its glowing eyes half shut under two slabs of rock; the middle one has a single eye, the
# smallest a pair turned out to its own side.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, lathe, polygon, unit, axes, srgb, inside, spread, spline, outward, sibling, args

ki = sibling("kirinine")
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

ROCK, LIGHT, PALE, DARK, PIT = "#524B5A", "#675E70", "#7A6F84", "#3F3946", "#2B252F"
BROW, INK, MOUTH, TONGUE = "#6A6073", "#1D181F", "#33222A", "#9A5140"
FIRE, FLARE, EMBER = "#F0480F", "#FFB02E", "#C2531F"
SMOKE, SMOKE2, SMOKE3 = "#5F4867", "#776782", "#93879C"

BIG, RB = np.array([-0.1, 0.0, 0.332]), 0.236
MID, RM = np.array([0.2, 0.05, 0.452]), 0.137
LOW, RL = np.array([0.19, -0.01, 0.196]), 0.112
VOXEL, SMOOTH = 0.0064, 3


def turned(yaw, pitch):
    """A direction: yaw degrees from the front toward +X, pitch up."""
    a, b = math.radians(yaw), math.radians(pitch)
    return np.array([math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b)])


FACE = turned(2, 0)


def ball(k, tag, bone, C, R, n, seed, keep):
    """A ball of clinker: low lumps run together all over it, larger below, none on the ground of its face."""
    rs = np.random.RandomState(seed)
    k.add(tag, ell(C, (R, R, R), sub=5), ROCK, bone)
    for i, d in enumerate(spread(n, turn=seed)):
        d = unit(*(d + rs.uniform(-0.12, 0.12, 3)))
        if any(d @ f > c for f, c in keep):
            continue
        low = d[2] < -0.1
        s = R * rs.uniform(0.2, 0.3) * (1.22 if low else 1.0) * (0.75 if d[1] > 0.45 else 1.0)
        k.add(f"{tag}lump{i}", ell(C + d * (R - s * (0.52 if low else 0.68)), (s, s, s), sub=3), ROCK, bone)
    # paler mottles above, a darker underside
    k.paint(lambda P: 0.75 * inside(P[:, 2] - (C[2] - 0.42 * R) + 0.03 * np.sin(P[:, 0] * 38 + P[:, 1] * 29), 0.05) * (np.linalg.norm(P - C, axis=1) < R * 1.25), DARK, on=[tag])
    for i in range(7):
        d = unit(rs.uniform(-1, 1), rs.uniform(-1, 0.8), rs.uniform(0.1, 1.0)); c = C + d * R * 1.02; r = R * rs.uniform(0.1, 0.19)
        a, b = axes(d); e = rs.uniform(0.55, 0.9)
        k.paint(lambda P, c=c, a=a, b=b, r=r, e=e: inside(np.hypot((P - c) @ a, (P - c) @ b / e) + np.abs((P - c) @ np.cross(a, b)) * 0.6 - r, 0.007), LIGHT if i % 3 else PALE, on=[tag])


def pit(k, tag, bone, C, R, d, r):
    """A crater sunk in the rock: a raised lip about a dark floor."""
    d = unit(*d); a, b = axes(d); c = C + d * R * 0.985
    k.add(tag, tube([c + (a * math.cos(t) + b * math.sin(t)) * r for t in np.linspace(0, 2 * math.pi, 15)], [r * 0.36] * 15, seg=8, per=2), ROCK, bone)
    k.paint(lambda P: inside(np.linalg.norm(P - c - np.outer((P - c) @ d, d), axis=1) - r * 0.8, 0.003) * (np.linalg.norm(P - c, axis=1) < r * 1.6), PIT)


def vent(k, tag, bone, C, R, d, r, h, path, w, bone2=None):
    """A chimney of rock along d with embers in its throat, and the smoke that climbs from it: path in units of its own
    height from the mouth, w the smoke's radii along it."""
    d = unit(*d); base = C + d * R * 0.93; top = C + d * (R + h)
    H = np.linalg.norm(top - base)
    k.add(tag + "foot", tube([base - d * 0.01, base + d * H * 0.5], [r * 1.75, r * 1.0], seg=18, per=4), ROCK, bone)
    k.add(tag, lathe(base, d, [(0, 0), (r * 2.05, -H * 0.12), (r * 1.6, H * 0.3), (r * 1.34, H * 0.62), (r * 1.2, H * 0.97), (r * 1.02, H * 1.06), (r * 0.8, H), (r * 0.66, H * 0.6), (0, H * 0.6)], seg=22), ROCK, bone, fuse=False, surface="shell")
    k.add(tag + "ember", lathe(base + d * H * 0.62, d, [(0, 0), (r * 0.72, 0), (r * 0.72, H * 0.08), (0, H * 0.08)], seg=18), EMBER, bone, fuse=False, glow=EMBER)
    PLUMES.append((tag, bone, d, H, top, path, w))


PLUMES = []


def billow(k, tag, bone, d, H, top, path, w):
    """The smoke of a vent: a curl of it, swollen into puffs on alternate sides and paling as it thins to a wisp."""
    P = np.array([top - d * H * 0.25] + [top + np.array(p) for p in path]); L = spline(P, per=8); W = np.interp(np.linspace(0, 1, len(L)), np.linspace(0, 1, len(w)), w)
    tone = lambda t: SMOKE if t < 0.4 else SMOKE2 if t < 0.72 else SMOKE3
    for i in range(6):
        a, b = len(L) * i // 6, min(len(L) * (i + 1) // 6 + 1, len(L))
        k.add(f"{tag}curl{i}", tube(L[a:b], np.maximum(W[a:b] * 0.78, 0.0062), seg=12, per=1), tone((i + 0.5) / 6), bone)
    s, puffs = 0.0, []
    cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))])
    while s < cum[-1]:
        i = int(np.argmin(np.abs(cum - s))); q = float(W[i])
        if s / cum[-1] < 0.8:
            puffs.append((i, q, s / cum[-1]))
        s += max(q * 1.05, 0.006)
    T = np.gradient(L, axis=0)
    for n, (i, q, t) in enumerate(puffs):
        o = unit(*np.cross(T[i], (0.3, -1, 0.1))) * (-1) ** n
        k.add(f"{tag}puff{n}", ell(L[i] + o * q * 0.55 + np.array([0, -0.2, 0]) * q * (n % 3 - 1), (q * 0.95,) * 3, sub=3), tone(t), bone)


def seam(k, tree, tag, A, RA, B, RBB, seed, forks):
    """The split where two balls have grown together: a jagged line of fire round it, cracks out over both, a paler
    heart within the widest."""
    rs = np.random.RandomState(seed)
    d = unit(*(B - A)); L = np.linalg.norm(B - A)
    t = (L * L + RA * RA - RBB * RBB) / (2 * L); r = math.sqrt(RA * RA - t * t); M = A + d * t
    x, y = axes(d)
    def onto(p, lift):
        q, n, _, _ = tree.find_nearest(Vector(p))
        return np.array(q) + np.array(n) * lift
    n = 46
    ring, wide = [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        o = x * math.cos(a) + y * math.sin(a)
        p = onto(M + o * (r + 0.03) + d * rs.uniform(-0.013, 0.013), 0.007)
        ring.append(p); wide.append(rs.uniform(0.0095, 0.0165))
    def closed(R, lift):
        P = [p + unit(*(p - M)) * lift for p in ring]
        return tube(P + [P[0]], R + [R[0]], seg=8, per=3)
    k.add(tag, outward(closed(wide, 0.0)), FIRE, "body", fuse=False, glow=FIRE)
    k.add(tag + "heart", outward(closed([w * 0.5 for w in wide], 0.0075)), FLARE, "body", fuse=False, glow=FLARE)
    for i in range(forks):
        j = int(n * (i + rs.uniform(0.1, 0.9)) / forks) % n
        s = 1 if i % 2 else -1
        p = ring[j]; C, RR = (B, RBB) if s > 0 else (A, RA)
        o = unit(*(p - M)); g = unit(*np.cross(d, o)) * rs.choice([-1, 1])
        l = RR * rs.uniform(0.42, 0.68) * (1.0 if s < 0 else 1.15)
        P = [p]
        for q in (0.35, 0.68, 1.0):
            P.append(onto(P[0] + (d * s + g * rs.uniform(-0.1, 0.9)) * l * q * 0.75 + o * l * 0.1 + g * rs.uniform(-0.012, 0.012), 0.002))
        P = [P[0]] + [onto(q, 0.0025) for q in spline(P, n=10)[1:]]
        k.add(f"{tag}crack{i}", outward(tube(P, np.interp(np.linspace(0, 1, 10), [0, 0.33, 0.67, 1], [0.0115, 0.0092, 0.0064, 0.0016]), seg=7, per=1)), FIRE, "body", fuse=False, glow=FIRE)
        if i % 2 == 0:
            e = P[3] + unit(*(P[6] - P[3] - 1.3 * g * np.linalg.norm(P[6] - P[3]))) * l * 0.3
            k.add(f"{tag}fork{i}", outward(tube([P[3], (P[3] + onto(e, 0.002)) / 2 + o * 0.002, onto(e, 0.002)], [0.0075, 0.0055, 0.0014], seg=7, per=3)), FIRE, "body", fuse=False, glow=FIRE)


def slab_brow(k, tag, bone, C, R, f, up, w, h, t, tilt, seed):
    """A brow of split rock over an eye: a rough slab lying on the ball at f, tilted, its lower edge flat."""
    rs = np.random.RandomState(seed)
    f = unit(*f); x = unit(*np.cross(up, f)); y = np.cross(f, x)
    q = math.radians(tilt); x, y = x * math.cos(q) + y * math.sin(q), y * math.cos(q) - x * math.sin(q)
    P = []
    for a, b in ((-1, -0.75), (-0.5, -1), (0.45, -1), (1, -0.7), (0.92, 0.35), (0.45, 0.95), (-0.4, 1.0), (-0.95, 0.45)):
        j = rs.uniform(0.92, 1.08)
        for g, dd in ((1.0, 0.0), (1.0, 0.55), (0.76, 1.0)):
            p = x * a * w * g * j + y * b * h * (g if b > 0 else (1 + g) / 2) * j
            sag = R - math.sqrt(max(R * R - p @ p, 0))
            P.append(C + f * (R * 0.98 - sag + t * dd) + p)
    k.add(tag, hull(P, merge=7), BROW, bone, fuse=False, surface="shell")
    # a crack across its face
    s = rs.uniform(-0.2, 0.3)
    L = [C + f * (R * 0.98 + t * 0.97) + x * w * a + y * h * b for a, b in ((s, 0.8), (s + 0.12, 0.2), (s - 0.04, -0.2), (s + 0.1, -0.85))]
    k.add(tag + "crack", outward(tube(L, [0.0015, 0.003, 0.003, 0.0015], seg=6, per=2)), DARK, bone, fuse=False)


# ---- the eyes: coals half hidden by their brows ------------------------------------------------------------------------
HALF = [(1.0, 0.34), (0.5, 0.5), (0.0, 0.56), (-0.5, 0.5), (-1.0, 0.3)] + [(math.cos(a), 0.95 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 13)[1:-1]]
ROUND = [(math.cos(a), math.sin(a) * (1 if a > math.pi else 0.74)) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]


def coal(u, v):
    r = np.hypot(u / 0.95, (v + 0.18) / 0.82)[:, None]
    hot, mid, rim = srgb("#FFE978"), srgb("#FFB52E"), srgb("#F2711A")
    a = np.clip((r - 0.3) / 0.25, 0, 1); b = np.clip((r - 0.62) / 0.2, 0, 1)
    return (hot * (1 - a) + mid * a) * (1 - b) + rim * b


def at(C, R, f, x, z):
    """A place on a ball x to the right of and z above its face f, and the ball's normal there."""
    f = unit(*f); r = unit(*np.cross((0, 0, 1.0), f)); u = np.cross(f, r)
    p = f * math.sqrt(R * R - x * x - z * z) + r * x + u * z
    return C + p, p / R


EYE_B = [at(BIG, RB, FACE, s * 0.079, 0.036) for s in (1, -1)]
EYE_M = at(MID, RM, turned(17, 2), 0.0, 0.0)
FACE_L = turned(30, 4)
EYE_L = [at(LOW, RL, FACE_L, s * 0.041, 0.006) for s in (1, -1)]


def add_face(k):
    x = unit(*np.cross((0, 0, 1.0), FACE))
    # a flat of smoother rock for the features, sockets sunk in shadow round the eyes
    for i, (p, n) in enumerate(EYE_B):
        k.paint(lambda P, p=p: inside((np.hypot((P - p) @ x / 1.25, P[:, 2] - p[2] + 0.004) - 0.041), 0.012) * ((P - BIG) @ FACE > 0.1), PIT, on=["big"])
        s = 1 - 2 * i
        q, f = at(BIG, RB, FACE, s * 0.082, 0.077)
        slab_brow(k, f"brow{i}", "body", BIG, RB, f, (0, 0, 1), 0.0635, 0.031, 0.042, (4, 7)[i] * -s, 11 + i)
        q, f = at(BIG, RB, FACE, s * 0.08, -0.012)
        k.add(f"bag{i}", tube([at(BIG, RB, FACE, s * a, b)[0] for a, b in ((0.036, 0.012), (0.058, -0.008), (0.084, -0.012), (0.112, 0.004))], [0.006, 0.0125, 0.0125, 0.006], seg=10, per=4), ROCK, "body")
    # the mouth: a slack, crooked opening between two swollen lips
    M = lambda a, b, h=0.0: (lambda q: q[0] + q[1] * h)(at(BIG, RB, FACE, a, b - 0.063))
    k.add("lipup", tube([M(a, b) for a, b in ((-0.083, -0.012), (-0.07, 0.018), (-0.04, 0.03), (-0.012, 0.024), (0.02, 0.034), (0.052, 0.02), (0.073, -0.018), (0.076, -0.03))], [0.008, 0.013, 0.0155, 0.0145, 0.0165, 0.0155, 0.012, 0.007], seg=12, per=4), LIGHT, "body")
    k.add("liplow", tube([M(a, b) for a, b in ((-0.062, -0.026), (-0.03, -0.041), (0.01, -0.045), (0.045, -0.044), (0.07, -0.036))], [0.008, 0.014, 0.0155, 0.014, 0.007], seg=12, per=4), LIGHT, "body")
    gap = polygon([(-1.0, 0.1), (-0.62, 0.75), (-0.2, 0.5), (0.25, 0.85), (0.7, 0.45), (1.0, -0.5), (0.6, -0.85), (0.0, -0.95), (-0.6, -0.6)])
    p, n = at(BIG, RB, FACE, 0.002, -0.071)
    k.decal(p, n, (0.062, 0.027), MOUTH, eps=0.006, outline=gap, rings=12, segs=60)
    p, n = at(BIG, RB, FACE, 0.02, -0.079)
    k.decal(p, n, (0.034, 0.0095), TONGUE, eps=0.0085, outline=polygon([(-1, -0.7), (-0.6, 0.5), (0, 0.85), (0.6, 0.6), (1, -0.5), (0.4, -1), (-0.4, -1)]), rings=6, segs=40)
    # the lesser faces
    p, f = at(MID, RM, turned(17, 2), 0.0, 0.037)
    slab_brow(k, "browm", "small", MID, RM, f, (0, 0, 1), 0.042, 0.018, 0.026, 6, 21)
    k.paint(lambda P: inside(np.linalg.norm(P - EYE_M[0], axis=1) - 0.04, 0.01), PIT, on=["mid"])
    for i, s in enumerate((1, -1)):
        p, f = at(LOW, RL, FACE_L, s * 0.041, 0.029)
        slab_brow(k, f"browl{i}", "body", LOW, RL, f, (0, 0, 1), 0.028, 0.0135, 0.02, 17 * s, 31 + i)
        k.paint(lambda P, p=EYE_L[i][0]: inside(np.linalg.norm(P - p, axis=1) - 0.027, 0.008), PIT, on=["low"])


def smoglom(src, out):
    k = Kit(src, coat="shell")
    to = lambda a, b: unit(*(b - a))
    ball(k, "big", "body", BIG, RB, 60, 3, [(unit(*(FACE + (0, 0, -0.02))), 0.8), (to(BIG, MID), 0.88), (to(BIG, LOW), 0.9), ((0, 0, 1), 0.93)])
    ball(k, "mid", "small", MID, RM, 42, 5, [(turned(17, 8), 0.86), (to(MID, BIG), 0.7), ((0, 0, 1), 0.9)])
    ball(k, "low", "body", LOW, RL, 40, 8, [(FACE_L, 0.84), (to(LOW, BIG), 0.7)])
    for i, (d, r) in enumerate((((0.1, 0.95, 0.35), 0.03), ((-0.55, 0.83, -0.05), 0.036), ((0.1, 0.9, -0.42), 0.034), ((-0.35, 0.8, 0.5), 0.015), ((-0.18, 0.98, -0.12), 0.0135), ((-0.95, 0.22, 0.2), 0.026), ((0.42, -0.82, -0.36), 0.016), ((-0.8, 0.3, -0.5), 0.02))):
        pit(k, f"bigpit{i}", "body", BIG, RB, d, r)
    for i, (d, r) in enumerate((((0.25, 0.95, 0.1), 0.022), ((-0.1, 0.8, 0.6), 0.013), ((0.8, 0.5, -0.3), 0.018), ((0.6, -0.55, -0.55), 0.014), ((-0.05, 0.9, -0.42), 0.014))):
        pit(k, f"midpit{i}", "small", MID, RM, d, r)
    for i, (d, r) in enumerate((((0.1, 0.98, 0.1), 0.017), ((0.7, 0.7, -0.1), 0.013), ((0.02, -0.86, -0.42), 0.0165))):
        pit(k, f"lowpit{i}", "body", LOW, RL, d, r)
    add_face(k)
    vent(k, "ventA", "body", BIG, RB, (-0.42, -0.2, 0.9), 0.044, 0.034, [(-0.022, 0, 0.03), (-0.012, 0.004, 0.066), (0.03, 0.008, 0.093), (0.078, 0.01, 0.098), (0.118, 0.012, 0.08), (0.158, 0.014, 0.092), (0.196, 0.016, 0.115)], [0.03, 0.039, 0.036, 0.042, 0.036, 0.026, 0.015, 0.002])
    vent(k, "ventB", "body", BIG, RB, (0.36, 0.62, 0.72), 0.029, 0.022, [(-0.008, 0, 0.024), (0.012, 0, 0.05), (0.002, 0, 0.074), (0.022, 0, 0.1)], [0.019, 0.025, 0.021, 0.013, 0.002])
    vent(k, "ventC", "small", MID, RM, (0.02, -0.1, 1.0), 0.029, 0.022, [(-0.004, 0, 0.018), (0.024, 0, 0.042), (0.016, 0, 0.066), (0.0, 0, 0.082), (0.026, 0, 0.102)], [0.018, 0.022, 0.025, 0.018, 0.012, 0.002])
    vent(k, "ventD", "small", MID, RM, (0.86, -0.3, 0.42), 0.022, 0.016, [(0.012, 0, 0.018), (0.016, 0, 0.042), (0.004, 0, 0.06), (0.016, 0, 0.084)], [0.013, 0.0175, 0.016, 0.01, 0.002])
    vent(k, "ventE", "body", LOW, RL, (0.72, 0.0, 0.7), 0.021, 0.015, [(0.008, 0, 0.018), (0.026, 0, 0.036), (0.018, 0, 0.056), (0.034, 0, 0.076)], [0.013, 0.0175, 0.0165, 0.01, 0.002])
    tree = ki.surface_of(k, VOXEL, SMOOTH)
    seam(k, tree, "seamM", BIG, RB, MID, RM, 5, 11)
    seam(k, tree, "seamL", BIG, RB, LOW, RL, 9, 9)
    k.build(voxel=VOXEL, smooth=SMOOTH, band=0.006, wband=0.03)
    E = [(steady(k, p, n, reach=0.0022), n) for p, n in EYE_B]
    m = (steady(k, *EYE_M, reach=0.0022), EYE_M[1])
    L = [(steady(k, p, n, reach=0.0022), n) for p, n in EYE_L]
    for p in PLUMES:
        billow(k, *p)
    k.build(voxel=0.0052, smooth=3, band=0.02, wband=0.03, name="Smoke")
    def lay(state):
        INK = globals()["INK"] if state in ("Open", "Fierce") else "#D8671F"           # shut, the coals show through the slit
        lay_eyes(k, state, E, (0.047, 0.031), HALF, coal, ROCK, INK, rimwide=1.2, shut=1.16, cut=True, line=0.17)
        lay_eyes(k, state, [m], (0.0255, 0.0255), ROUND, coal, ROCK, INK, rimwide=1.24, shut=1.2, cut=True, line=0.2)
        lay_eyes(k, state, L, (0.0175, 0.0165), ROUND, coal, ROCK, INK, rimwide=1.28, shut=1.24, cut=True, line=0.22)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    smoglom(*args())
