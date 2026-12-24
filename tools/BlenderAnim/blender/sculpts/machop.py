# Machop sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/machop.py -- <the export's Machop.glb> <out.glb>
#
# From the 3D picture: a sturdy child of a fighter, pale blue all over. A great smooth head, more than a third of it, that
# runs forward into a broad snout thrown open in a laugh; tall red eyes set wide; three grey plates that arch from the
# brow over the back of the skull like a helmet's combs; a plain barrel of a trunk with three lines under each arm; thick
# arms ending in fists as large as its jaw; heavy bent legs on plain blunt feet; a stub of a tail. It stands on guard: the
# left foot and the left fist before, the right fist cocked at the hip.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, slab, polygon, srgb, inside, smoothstep, unit, eye_look, spline, outward, sibling, args

r, tx = sibling("riolu"), sibling("toxicroak")
put, ball, on_round, face_patch = r.put, r.ball, r.on_round, r.face_patch
trace = tx.trace
surface_of = sibling("kirinine").surface_of
steady = sibling("tripluma").steady

BLUE, BLUEDK, BLUELT = "#9DC5D3", "#7BA5B7", "#B5D9E4"
CREST, RED, REDDK, INK, RIB = "#A09C94", "#D8353B", "#7E2230", "#1C2026", "#54788E"
MOUTH, TONGUE = "#B93F4C", "#EE8C90"
VOXEL, SMOOTH = 0.0072, 4

H, HR = np.array([0, -0.022, 0.7]), np.array([0.163, 0.158, 0.168])
# each side's joints, written on +X: S E W the arm's, C the fist's middle, D the way its knuckles look
JOINTS = {1: dict(S=(0.122, 0.006, 0.478), E=(0.232, 0.06, 0.412), W=(0.268, -0.018, 0.35), C=(0.272, -0.072, 0.332), D=(0.02, -0.95, -0.3), hip=(0.075, 0.016, 0.3), knee=(0.13, -0.036, 0.18), ankle=(0.142, 0.036, 0.07), yaw=30),
          -1: dict(S=(0.122, -0.006, 0.478), E=(0.234, -0.008, 0.408), W=(0.262, -0.098, 0.41), C=(0.256, -0.158, 0.42), D=(-0.08, -1.0, 0.08), hip=(0.075, 0.0, 0.3), knee=(0.128, -0.075, 0.185), ankle=(0.134, -0.03, 0.07), yaw=20)}


def add_body(k):
    k.add("chest", ell((0, -0.004, 0.45), (0.122, 0.099, 0.11)), BLUE, "body")
    k.add("belly", ell((0, -0.002, 0.375), (0.117, 0.101, 0.12)), BLUE, "body")
    k.add("hips", ell((0, 0.01, 0.302), (0.118, 0.102, 0.07)), BLUE, "body")
    k.add("neck", tube([(0, 0.0, 0.5), (0, -0.006, 0.6)], [0.102, 0.118]), BLUE, "body")
    k.add("tail", tube([(0, 0.07, 0.3), (0.012, 0.128, 0.31), (0.026, 0.166, 0.342), (0.034, 0.182, 0.38)], [0.044, 0.034, 0.021, 0.005]), BLUE, "body")


def add_legs(k):
    for s, J in JOINTS.items():
        hip, kn, an = (np.array(J[n]) for n in ("hip", "knee", "ankle"))
        put(k, s, "thigh", ball(hip * 0.45 + kn * 0.55 + (0.002, 0.004, 0.012), (0.081, 0.087, 0.098), (1, 0, 0), hip - kn), BLUE, "leg{s}")
        put(k, s, "shin", tube([kn + (0, 0.004, 0.01), (kn + an) / 2 + (0, 0.012, 0), an, an - (0, 0.002, 0.03)], [0.066, 0.061, 0.052, 0.04]), BLUE, "leg{s}")
        # a plain foot, flat below and blunt before, a little higher at the instep
        q = math.radians(J["yaw"]); f = np.array([math.sin(q), -math.cos(q), 0]); e = np.array([math.cos(q), math.sin(q), 0]); c = np.array([an[0], an[1], 0.0])
        flat = lambda V: np.stack([V[:, 0] * (1 + 0.16 * np.clip(-V[:, 1], 0, 1)), V[:, 1], np.where(V[:, 2] < 0, V[:, 2] * 0.72, V[:, 2] * (1 - 0.2 * np.clip(-V[:, 1], 0, 1)))], -1)
        put(k, s, "foot", ball(c + f * 0.044 + (0, 0, 0.036), (0.06, 0.094, 0.048), e, (0, 0, 1), deform=flat), BLUE, "leg{s}")


def fist(k, s, name, c, d, back, size, colour, bone):
    """A closed fist at c: its knuckles look along d, the back of the hand toward back; four fingers folded down over the
    front and a thumb laid across them."""
    c, d = np.array(c, float), unit(*d); x = unit(*np.cross(d, back)); z = np.cross(x, d)
    at = lambda a, b, e: c + (x * a + d * b + z * e) * size
    put(k, s, name, ball(at(0, -0.12, 0.02), (size * 1.02, size * 0.86, size * 0.8), x, z), colour, bone)
    for i, t in enumerate((-0.75, -0.25, 0.25, 0.75)):
        g = 1.0 - 0.13 * abs(t) ** 2
        P = [at(t * 0.98, 0.1, 0.6 * g), at(t, 0.62 * g, 0.55 * g), at(t, 0.84 * g, 0.08), at(t * 0.98, 0.68 * g, -0.42 * g), at(t * 0.95, 0.2, -0.56 * g)]
        put(k, s, f"{name}finger{i}", outward(tube(P, [size * q for q in (0.2, 0.275, 0.285, 0.265, 0.2)], seg=14, per=5)), colour, bone, fuse=False)
    P = [at(-0.95, -0.2, -0.05), at(-1.02, 0.4, -0.24), at(-0.62, 0.93, -0.38), at(-0.05, 0.98, -0.42)]
    put(k, s, f"{name}thumb", outward(tube(P, [size * q for q in (0.27, 0.28, 0.255, 0.22)], seg=14, per=5)), colour, bone, fuse=False)


def add_arms(k):
    for s, J in JOINTS.items():
        S, E, W, C = (np.array(J[n]) for n in "SEWC")
        put(k, s, "shoulder", ball(S + (0.012, 0, 0.0), (0.066, 0.066, 0.064), (1, 0, 0), (0, 0, 1)), BLUE, "arm{s}")
        put(k, s, "arm", tube([S, S * 0.55 + E * 0.45 + (0.004, 0, 0.008), E, E * 0.5 + W * 0.5 + (0.006, 0, 0), W], [0.06, 0.06, 0.052, 0.058, 0.05]), BLUE, "arm{s}")
        fist(k, s, "fist", C, J["D"], unit(0.72, 0.0, 0.7), 0.081, BLUE, "arm{s}")


# a crest plate from the brow back over the skull, in its own plane: (back, up) from the skull's middle
PLATE = [(-0.108, 0.108), (-0.108, 0.152), (-0.09, 0.2), (-0.058, 0.24), (-0.012, 0.268), (0.036, 0.272), (0.082, 0.252), (0.122, 0.213), (0.146, 0.165), (0.152, 0.118), (0.14, 0.076), (0.08, 0.06), (0.0, 0.06), (-0.07, 0.075)]


def crest(name, k, x, lean, big, back):
    """One plate: thick at its root, bevelled to a rim, standing at x and leaning out by lean."""
    P = spline([(a, b, 0) for a, b in PLATE], closed=True, per=3)[:, :2]; m = len(P); c = np.array([0.02, 0.12])
    a = math.radians(lean); up, out = np.array([math.sin(a), 0, math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)]); y = np.array([0, 1.0, 0])
    O = H + (x, back, 0)
    rings = [(c + (P - c) * q, h) for q, h in ((0.45, 0.0145), (0.9, 0.0115), (1.0, 0.0045))]
    V = [O + y * p[0] * big + up * p[1] * big + out * h * g for g in (1, -1) for q, h in rings[::g] for p in q]
    n = len(V) // m; F = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(n - 1) for j in range(m)] + [list(range(m))[::-1], [(n - 1) * m + j for j in range(m)]]
    k.add(name, outward((np.array(V), F)), CREST, "head", fuse=False, surface="shell")


def add_head(k):
    k.add("head", ell(H, HR), BLUE, "head")
    k.add("cheeks", ell((0, -0.055, 0.628), (0.15, 0.13, 0.082)), BLUE, "head")
    k.add("snout", ell((0, -0.142, 0.648), (0.11, 0.085, 0.052), rot=(10, 0, 0)), BLUE, "head")
    k.add("jaw", ell((0, -0.112, 0.572), (0.105, 0.09, 0.045), rot=(12, 0, 0)), BLUE, "head")
    crest("crest0", k, 0.0, 0, 1.0, 0.0)
    crest("crest1", k, 0.056, 13, 0.93, 0.008)
    crest("crest2", k, -0.056, -13, 0.93, 0.008)


def shades(k):
    k.paint(lambda P: 0.3 * smoothstep(0.045, 0.12, P[:, 1]) * (P[:, 2] > 0.12), BLUEDK)
    k.paint(lambda P: 0.55 * np.exp(-(P[:, 0] / 0.07) ** 2 - ((P[:, 2] - 0.4) / 0.1) ** 2) * (P[:, 1] < -0.03), BLUELT, on=["chest", "belly", "hips"])
    k.paint(lambda P: 0.45 * np.exp(-((P[:, 2] - 0.515) / 0.028) ** 2) * (np.abs(P[:, 0]) < 0.13), BLUEDK, on=["chest", "neck"])


def add_marks(k, tree):
    # the laugh: from cheek to cheek under the snout, dark round it, the tongue filling its floor
    grin = [(-0.98, 0.655), (-0.7, 0.628), (-0.42, 0.622), (-0.15, 0.618), (0.15, 0.618), (0.42, 0.622), (0.7, 0.628), (0.98, 0.655), (0.9, 0.612), (0.68, 0.578), (0.36, 0.557), (0, 0.55), (-0.36, 0.557), (-0.68, 0.578), (-0.9, 0.612)]
    M, MR = np.array([0, -0.06, 0.6]), np.array([0.15, 0.17, 0.4])
    lips = lambda q, dz=0.0: [(a * q, 0.598 + (z - 0.598) * q + dz) for a, z in grin]
    face_patch(k, M, MR, (0, 0.592), lips(1.05), REDDK, 0.0035, n=(0, -1, -0.12), rings=16, segs=160)
    face_patch(k, M, MR, (0, 0.592), lips(0.95), MOUTH, 0.0055, n=(0, -1, -0.12), rings=16, segs=160)
    tong = [(-0.72, 0.59), (-0.4, 0.603), (0, 0.598), (0.4, 0.603), (0.72, 0.59), (0.55, 0.572), (0.3, 0.561), (0, 0.557), (-0.3, 0.561), (-0.55, 0.572)]
    face_patch(k, M, MR, (0.012, 0.583), tong, TONGUE, 0.0075, n=(0, -1, -0.12), rings=12, segs=120)
    # nostrils, two short strokes that lean together; three lines under each arm
    line = lambda name, L, R, bone: k.add(name, outward(tube(L, np.interp(np.linspace(0, 1, len(L)), np.linspace(0, 1, len(R)), R), seg=8, per=2)), RIB, bone, fuse=False)
    for s in (1, -1):
        line(f"nostril{s}", trace(tree, M, [(0.1 * s, 0.679), (0.16 * s, 0.692), (0.21 * s, 0.699)], 0.0005, 6), [0.0022, 0.0052, 0.0022], "head")
        for i, (z, a0, a1) in enumerate(((0.437, 0.62, 1.3), (0.413, 0.66, 1.25), (0.389, 0.7, 1.18))):
            line(f"rib{s}{i}", trace(tree, np.array([0, 0, 0.4]), [(a0 * s, z + 0.004), ((a0 + a1) / 2 * s, z - 0.004), (a1 * s, z + 0.008)], 0.0005, 9), [0.0015, 0.0052, 0.0018], "body")


# the eye: tall, its inner side near upright and drawn to a corner below, its outer side round
TALL = [tuple(p[:2]) for p in spline([(-0.62, -1.0, 0), (0.12, -0.92, 0), (0.78, -0.58, 0), (0.98, 0.0, 0), (0.78, 0.58, 0), (0.3, 0.96, 0), (-0.28, 1.0, 0), (-0.74, 0.62, 0), (-0.86, 0.0, 0)], closed=True, per=5)]


def eye(u, v):
    c = np.tile(srgb("#F4F6F6"), (len(u), 1))
    q = np.hypot((u - 0.14) / 0.74, (v - 0.03) / 0.88)
    for d, col, e in ((q - 1, REDDK, 0.05), (q - 0.88, RED, 0.05), (np.hypot((u - 0.12) / 0.23, (v - 0.06) / 0.44) - 1, INK, 0.1), (np.hypot((u + 0.06) / 0.13, (v - 0.42) / 0.14) - 1, "#FFFFFF", 0.14)):
        m = inside(d, e)[:, None]
        c = c * (1 - m) + srgb(col) * m
    return c


def browcut(O, a=0.2, b=0.5):
    """An eye's outline cut along the brow's line v = a + b u, which must pass over its middle: a glare whose rim goes with it."""
    P = np.array(O, float); d = P[:, 1] - a - b * P[:, 0]; Q = []
    for i in range(len(P)):
        j = (i + 1) % len(P)
        if d[i] <= 0:
            Q.append(tuple(P[i]))
        if (d[i] <= 0) != (d[j] <= 0):
            Q.append(tuple(P[i] + (P[j] - P[i]) * d[i] / (d[i] - d[j])))
    return Q


def lay_look(k, state, places, half, outline, look, lid, rim=0.0055, line=0.13, cut=(0.2, 0.5), up=(0, 0, 1.0), closed=INK):
    """A pair of eyes in one of the five states: places the right one's (point, normal) and the left one's; rim the width of
    the dark line round an open eye; a glare is the open eye cut by its brow, the line there heavier."""
    shown = state in ("Open", "Fierce"); O = outline if state != "Fierce" else browcut(outline, *cut)
    f = look if shown else eye_look(state, look, srgb(lid), srgb(closed), line=line)
    for s, (p, n) in zip((1, -1), places):
        o = polygon([(s * u, v) for u, v in O][::s])
        if shown:
            R = O if state == "Open" else browcut(outline, cut[0] + 2.4 * rim / half[1], cut[1]); g = np.array([1 + rim / half[0], 1 + rim / half[1]])
            k.decal(p, n, (half[0] * g[0], half[1] * g[1]), INK, up=up, eps=0.004, rings=8, segs=128, outline=polygon([(s * u, v if state == "Open" else v / (g[1] if v > cut[0] + cut[1] * u else 1)) for u, v in R][::s]))
        if not shown:                                                                   # shut, the line has an oval of its own, or the lids' corners cut it short
            k.decal(p, n, (half[0], max(half[1], 0.72 * half[0])), f if s > 0 else (lambda u, v: f(-u, v)), up=up, eps=0.0062, rings=40, segs=104)
            continue
        k.decal(p, n, half, f if s > 0 else (lambda u, v: f(-u, v)), up=up, eps=0.0062, rings=20, segs=104, outline=o)


def machop(src, out):
    k = Kit(src, coat="skin")
    add_body(k)
    add_legs(k)
    add_head(k)
    skin = surface_of(k, VOXEL, SMOOTH)          # before the arms, or the lines under them are cast on them
    add_arms(k)
    add_marks(k, skin)
    shades(k)
    k.build(voxel=VOXEL, smooth=SMOOTH, band=0.008, wband=0.026)
    E = []
    for s in (1, -1):
        p = on_round(H, HR, 0.62, 0.732, side=s); n = unit(0.6 * s, -0.8, 0.05)
        E.append((steady(k, p, n, reach=0.0024), n))
    k.eye_states(lambda state: lay_look(k, state, E, (0.048, 0.066), TALL, eye, BLUE))
    k.export(out)


if __name__ == "__main__":
    machop(*args())
