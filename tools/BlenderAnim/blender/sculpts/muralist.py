# Muralist (No. 2235 of our own, grown from Smeargle) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/muralist.py -- <the export's Muralist.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2235-Muralist.jpg): Smeargle grown up into a painter: a tall buff
# hound with a long pale muzzle and a sidelong eye, its beret no longer its own fur but a deep red one with a stalk; its
# coat grown out from the collar to the hips into a shaggy off-white smock with rolled sleeves, flecked all over with red,
# blue, yellow and green; dark stockings over broad paws; and the tail thick as an arm, swung out to the side and up,
# bound in pale rings under a brush as big as its head that is dipped in blue and violet.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, lathe, torus, srgb, inside, smoothstep, tri, unit, spline, frames, on_ell, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp, cast = gl.Bird, gl.ramp, gl.cast
cutout = sibling("totemsight").cutout
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
lick, lay = sibling("kirinine").lick, sibling("pyreon").lay


BUFF, BUFF2, PALE = "#E4CFA8", "#CFB78E", "#F0E8D0"
SMOCK, SMOCK2, SMOCK3 = "#D6D1C4", "#C9C3B4", "#DEDACE"
BERET, BERET2, SOCK, NOSE, INK = "#7E3238", "#662830", "#5E564D", "#51443C", "#2B2522"
PAINTS = ("#C23A3C", "#2F67AE", "#E8C22E", "#3C9150")
BRISTLE, FERRULE = "#5F554B", "#CFC2A4"

H, HR = np.array([0, -0.025, 0.682]), np.array([0.087, 0.092, 0.086])


def flap(P, half, thick, across):
    """A soft flap (an ear) along a curve: across the way it is wide, thick through, its section an oval."""
    P = spline(P, per=5); m = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    w = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(half)), half); V = []
    for i in range(m):
        a = np.array(across, float); a = unit(*(a - T[i] * (a @ T[i]))); n = np.cross(T[i], a)
        V += [P[i] + a * w[i] * math.cos(q) + n * thick * min(1, w[i] / 0.02) * math.sin(q) for q in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
    F = [[i * 14 + j, i * 14 + (j + 1) % 14, i * 14 + 14 + (j + 1) % 14, i * 14 + 14 + j] for i in range(m - 1) for j in range(14)]
    return outward((np.array(V), F + [list(range(14))[::-1], [m * 14 - 14 + j for j in range(14)]]))


def add_body(b):
    b.add("belly", ell((0, -0.008, 0.335), (0.138, 0.118, 0.128)), SMOCK, "body")
    b.add("chest", ell((0, 0.0, 0.478), (0.112, 0.093, 0.1)), SMOCK, "body")
    b.add("yoke", ell((0, 0.0, 0.545), (0.098, 0.08, 0.05)), SMOCK, "body")
    b.add("skirt", ell((0, -0.004, 0.285), (0.135, 0.116, 0.072)), SMOCK, "body")
    # legs: full thighs under the hem, dark stockings bent at the hock, broad three-toed paws
    b.add("thigh", ell((0.08, 0.0, 0.21), (0.074, 0.086, 0.094)), BUFF, "leg{s}", mirror=True)
    b.add("shin", tube([(0.086, -0.004, 0.165), (0.092, 0.024, 0.108), (0.094, 0.006, 0.05)], [0.048, 0.041, 0.043]), BUFF, "leg{s}", mirror=True)
    b.add("paw", ell((0.098, -0.036, 0.031), (0.05, 0.072, 0.032)), BUFF, "leg{s}", mirror=True)
    for i, dx in enumerate((-0.029, 0.0, 0.029)):
        b.add(f"toe{i}", ell((0.1 + dx, -0.09 + 8 * dx * dx, 0.027), (0.0195, 0.027, 0.0265)), BUFF, "leg{s}", mirror=True)
    def sock(P):
        a = np.arctan2(P[:, 1] - 0.01, np.abs(P[:, 0]) - 0.092) / (2 * math.pi)
        top, low = 0.148 + 0.0085 * tri(7 * a), 0.06 + 0.007 * tri(8 * a + 0.3)
        return inside(P[:, 2] - top, 0.003) * inside(low - P[:, 2], 0.003) * (P[:, 1] > -0.05)
    b.paint(sock, SOCK, on=["thigh", "shin", "paw"])


ARMS = {"L": [(-0.1, 0.0, 0.505), (-0.158, 0.012, 0.42), (-0.205, -0.05, 0.4), (-0.226, -0.112, 0.442)],
        "R": [(0.1, 0.0, 0.505), (0.162, 0.014, 0.415), (0.198, -0.052, 0.378), (0.176, -0.135, 0.37)]}


def add_arms(b):
    for n, P in ARMS.items():
        s = 1 if n == "R" else -1; P = [np.array(p) for p in P]; bone = "arm" + n
        b.add("sleeve" + n, tube([P[0], (P[0] + P[1]) / 2 + (0.012 * s, 0, 0.004), P[1]], [0.05, 0.057, 0.054]), SMOCK, bone)
        d = unit(*(P[2] - P[1]))
        for i, (t, r) in enumerate(((0.006, 0.0475), (0.03, 0.0445))):                    # the rolled cuff
            b.add(f"cuff{i}{n}", torus(P[1] + d * t, d, r - 0.005, 0.0165, seg=24, rseg=10), (SMOCK, SMOCK2)[i], bone, fuse=False)
        b.add("fore" + n, tube([P[1], P[2], P[3]], [0.041, 0.04, 0.031]), BUFF, bone)
        e = unit(*(P[3] - P[2]))
        up = np.array([0, 0, 1.0]); side = unit(*np.cross(up, e)); nrm = np.cross(e, side)
        C = P[3] + e * 0.026
        b.add("palm" + n, ell(C, (0.036, 0.036, 0.032)), BUFF, bone)
        curl = 1.0 if n == "L" else -1.0                                                  # one hand open and lifted, the other let down
        for i, x in enumerate((-0.024, 0.0, 0.024)):
            f = unit(*(e + nrm * 0.15 * curl)); q = C + side * x + e * 0.02
            b.add(f"finger{i}{n}", tube([q, q + f * 0.028, q + f * 0.046 + nrm * 0.018 * curl], [0.0165, 0.0155, 0.014]), BUFF, bone)
            g = unit(*(f + nrm * 0.9 * curl)); o = q + f * 0.048 + nrm * 0.024 * curl
            b.add(f"nail{i}{n}", lick([o, o + g * 0.01, o + g * 0.019], [0.0085, 0.007, 0.001], side, 0.9), SOCK, bone, fuse=False, surface="shell")
        t = -s
        b.add("thumb" + n, tube([C + side * 0.022 * (1 if side[0] * s < 0 else -1), C + side * 0.043 * (1 if side[0] * s < 0 else -1) + e * 0.012 + nrm * 0.012], [0.016, 0.0145]), BUFF, bone)
        for i in range(2):                                                                  # fur off the elbow
            o = P[2] + np.array([0.012 * s, 0.018, -0.02]) + e * 0.016 * (i - 0.6)
            b.add(f"elbow{i}{n}", lick([o, o + (0.006 * s, 0.014, -0.02), o + (0.008 * s, 0.034, -0.034)], [0.016, 0.0125, 0.0012], (1, 0, 0), 0.7), BUFF, bone, fuse=False)


def add_head(b):
    b.add("neck", tube([(0, 0.0, 0.55), (0, -0.012, 0.64)], [0.066, 0.064]), BUFF, "head")
    b.add("head", ell(H, HR), BUFF, "head")
    b.add("muzzle", tube([(0, -0.085, 0.662), (0, -0.142, 0.65), (0, -0.182, 0.649)], [0.056, 0.0455, 0.037], seg=18), BUFF, "head")
    b.add("jaw", tube([(0, -0.06, 0.63), (0, -0.12, 0.623), (0, -0.158, 0.628)], [0.048, 0.037, 0.027]), PALE, "head")
    b.add("cheek", ell((0.044, -0.07, 0.648), (0.042, 0.045, 0.038)), PALE, "head", mirror=True)
    def pale(P):                                                                            # the muzzle's sides, the cheeks and the chin
        line = np.interp(P[:, 1], [-0.2, -0.14, -0.09, -0.04, 0.0], [0.668, 0.668, 0.672, 0.662, 0.6])
        return inside(P[:, 2] - line, 0.004) * (P[:, 1] < 0.0) * (P[:, 2] > 0.58)
    b.paint(pale, PALE, on=["head", "muzzle", "cheek", "jaw"])
    b.add("nose", ell((0, -0.213, 0.668), (0.0215, 0.0145, 0.0155), sub=3), NOSE, "head", fuse=False, surface="shell")
    b.add("ear", flap([(0.07, -0.012, 0.742), (0.1, -0.012, 0.722), (0.12, -0.014, 0.664), (0.12, -0.022, 0.6), (0.114, -0.028, 0.565)], [0.028, 0.042, 0.047, 0.043, 0.006], 0.0145, (0.12, 1, 0)), BUFF, "ear{s}", fuse=False, mirror=True)
    # the beret: a full crown slouching back and to the right over its band, a stalk on top
    T = np.array(outward(ell((0, 0, 0), (1, 1, 1)))[0]); F = ell((0, 0, 0), (1, 1, 1))[1]
    V = T.copy(); V[:, 2] = np.where(V[:, 2] < 0, V[:, 2] * 0.62, V[:, 2])
    V = V * (0.137, 0.136, 0.072)
    V[:, 2] += -0.16 * np.clip(V[:, 0], 0, 1) - 0.12 * np.clip(V[:, 1], 0, 1) + 0.05 * np.clip(-V[:, 1], 0, 1)
    b.add("beret", outward((V + np.array([0.014, 0.006, 0.785]), F)), BERET, "head", fuse=False, surface="cloth")
    b.add("beretband", lathe((0.0, -0.014, 0.735), unit(0.05, 0.05, 1), [(0, 0), (0.0865, 0.0), (0.094, 0.006), (0.096, 0.026), (0.08, 0.036), (0, 0.036)], seg=40), BERET2, "head", fuse=False, surface="cloth")
    b.add("stalk", outward(tube([(0.01, 0.006, 0.835), (0.014, 0.004, 0.856), (0.024, -0.002, 0.872), (0.038, -0.008, 0.872)], [0.0115, 0.0098, 0.0105, 0.0095], seg=10, per=4)), BERET2, "head", fuse=False, surface="cloth")


def add_coat(b, tree):
    """The smock's fur: a ruff over the collar with its point on the breast, a ragged hem, and a few tufts between."""
    k = b.k; rs = np.random.RandomState(2235); n = 0
    def tuft(a, z, L, w, c, flick=0.12, dx=0.0):
        nonlocal n
        p, m = cast(tree, a, z, 0.0)
        if p is None:
            return
        lay(k, f"fur{n}", p, m, (dx + rs.uniform(-0.12, 0.12), 0, -1), L * rs.uniform(0.88, 1.14), w, c, "body", flick=flick, f=0.5, sway=rs.uniform(-0.07, 0.07)); n += 1
    for z, m, L, w, turn in ((0.485, 9, 0.085, 0.0185, 0), (0.515, 20, 0.088, 0.0185, 9), (0.545, 20, 0.085, 0.018, 0), (0.572, 17, 0.07, 0.017, 10)):
        for i in range(m):
            a = 360 * i / m + turn if z > 0.5 else -60 + 120 * i / (m - 1)
            zz = z - 0.03 * max(math.cos(math.radians(a)), 0) ** 3 * (z < 0.57)
            tuft(a, zz, L, w, (SMOCK, SMOCK3, SMOCK2)[(i * 2 + int(z * 100)) % 3], 0.14)
    for r, (z, m, L) in enumerate(((0.315, 18, 0.085), (0.285, 23, 0.092), (0.255, 23, 0.08))):
        for i in range(m):
            a = 360 * (i + 0.5 * (r % 2)) / m
            tuft(a, z - 0.012 * max(math.cos(math.radians(a)), 0) ** 4, L, 0.019, (SMOCK, SMOCK2, SMOCK3)[(i + r) % 3], 0.2 if r else 0.12)
    for a, z in ((-78, 0.42), (80, 0.415), (140, 0.43), (-135, 0.4), (180, 0.39), (-100, 0.35), (102, 0.345), (155, 0.345), (-160, 0.47), (32, 0.355), (-28, 0.35)):
        tuft(a, z, 0.07, 0.0145, SMOCK2, 0.1)


def add_flecks(b, tree):
    """The paint on the smock: large flecks and a few small ones, each cut to its own blot and laid on the cloth."""
    rs = np.random.RandomState(22351); n = 0
    def wall(u, v, l, at):
        out = []
        for x, z, h in zip(np.ravel(u), np.ravel(v), np.ravel(l)):
            p, m = cast(at, math.degrees(x / 0.12), z, 0.0)
            out.append((p if p is not None else np.array([0, 0, z])) + (m if m is not None else 0) * h)
        return np.array(out)
    def blot(a, z, r, c):
        nonlocal n
        m = 11; tilt = rs.uniform(-0.9, 0.9); long = rs.uniform(1.2, 2.5)
        q = [(r * (1 + 0.24 * math.sin(3 * t + n) + rs.uniform(-0.14, 0.14)) * f for f in (math.cos(t) / long ** 0.5, math.sin(t) * long ** 0.5)) for t in np.linspace(0, 2 * math.pi, m, endpoint=False)]
        q = [(x * math.cos(tilt) - y * math.sin(tilt), x * math.sin(tilt) + y * math.cos(tilt)) for x, y in q]
        u0 = math.radians(a) * 0.12
        b.add(f"fleck{n}", cutout(lambda u, v, l: wall(u, v, l, tree), [(u0 + x, z + y) for x, y in q], 0.0042, 0.008, 0.02), PAINTS[c], "body", fuse=False, surface="cloth"); n += 1
    big = [(-30, 0.415, 0), (-40, 0.375, 1), (12, 0.455, 1), (44, 0.335, 2), (58, 0.4, 0), (-8, 0.375, 2), (22, 0.38, 3), (-62, 0.335, 3), (-14, 0.315, 0), (30, 0.29, 0), (8, 0.325, 1), (78, 0.345, 3), (-86, 0.4, 2),
           (112, 0.45, 1), (130, 0.36, 0), (152, 0.44, 2), (172, 0.35, 1), (196, 0.45, 3), (214, 0.375, 0), (238, 0.44, 1), (250, 0.345, 2), (180, 0.4, 0)]
    for i, (a, z, c) in enumerate(big):
        blot(a, z, (0.0175, 0.0115, 0.0145)[i % 3], c)
        if i % 2 == 0:                                                                     # a drop thrown off beside it
            blot(a + 11, z + 0.02 * (-1) ** (i // 2), 0.0062, c)
    for i, (a, z) in enumerate(((-20, 0.44), (30, 0.42), (-50, 0.41), (0, 0.415), (52, 0.37), (-30, 0.335), (16, 0.35), (66, 0.31), (140, 0.4), (164, 0.4), (205, 0.41), (228, 0.4), (186, 0.47), (120, 0.4))):
        blot(a, z, 0.0072, (i * 3 + 1) % 4)
    # dabs caught in the long fur of the ruff and the hem, which the cloth's own would lie under
    for i, (a, z, r) in enumerate(((-24, 0.5, 0.0115), (18, 0.535, 0.012), (40, 0.5, 0.01), (-52, 0.525, 0.01), (150, 0.5, 0.0125), (205, 0.52, 0.012), (-36, 0.245, 0.0125), (6, 0.225, 0.0115), (38, 0.25, 0.0125), (140, 0.24, 0.0125), (182, 0.23, 0.0115), (222, 0.245, 0.0125))):
        p, m = cast(tree, a, z, 0.0)
        if p is None:
            continue
        V, F = lathe((0, 0, 0), (0, 0, 1), [(0, -0.012), (r, -0.012), (r * 0.92, 0.0), (r * 0.6, 0.0025), (0, 0.003)], seg=9)
        x = unit(*np.cross((0, 0, 1.0), m)); y = np.cross(m, x)
        b.add(f"dabfur{i}", outward((p + m * (0.017 if z > 0.4 else 0.0245) + (V * (0.85, 1.35, 1)) @ np.stack([x, y, m]), F)), PAINTS[(i * 3 + 2) % 4], "body", fuse=False, surface="cloth")
    # and on each sleeve, seen from its outer side
    st = b.sleeves
    def off(s):
        def at(u, v, l):
            out = []
            for y, z, h in zip(np.ravel(u), np.ravel(v), np.ravel(l)):
                d = unit(-1.0 * s, 0.35, -0.25); o = np.array([0.135 * s, y, z]) - d * 0.3
                q = st.ray_cast(Vector(o), Vector(d))
                out.append(np.array(q[0]) + np.array(q[1]) * h if q[0] is not None else o + d * 0.25)
            return np.array(out)
        return at
    for s, nm in ((1, "R"), (-1, "L")):
        for i, (y, z, r, c) in enumerate(((-0.02, 0.5, 0.0125, 1), (0.012, 0.478, 0.0105, 2), (-0.022, 0.46, 0.0125, 0), (0.018, 0.44, 0.0105, 3))):
            b.add(f"dab{i}{nm}", cutout(off(s), [(y + r * math.cos(t) * (1 + 0.2 * math.sin(3 * t + i)), z + 1.25 * r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 10, endpoint=False)], 0.0045, 0.008, 0.02), PAINTS[(c + (s < 0)) % 4], "arm" + nm, fuse=False, surface="cloth")


TAIL = [(0.0, 0.075, 0.305), (0.035, 0.15, 0.245), (0.115, 0.205, 0.205), (0.212, 0.215, 0.232), (0.277, 0.195, 0.32), (0.292, 0.175, 0.42), (0.282, 0.16, 0.51)]


def add_tail(b):
    L = spline(TAIL, n=61); r = np.interp(np.linspace(0, 1, 61), [0, 0.25, 0.6, 1], [0.05, 0.046, 0.042, 0.033])
    f = np.linspace(0, 1, 61)
    # the stock: buff, then dark, two pale rings, dark; its colours change at crisp lines
    t = list(f); cuts = (0.74, 0.80, 0.86, 0.90, 0.955)
    for c in cuts:
        t += [c - 0.0012, c + 0.0012]
    t = np.sort(np.array(t)); Q = np.stack([np.interp(t, f, L[:, i]) for i in range(3)], 1)
    V, F = tube(Q, np.interp(t, f, r), seg=20, per=1)
    at = np.concatenate([np.repeat(np.concatenate([[0, 0], t, [1, 1]]), 20), [0, 1]])
    C = np.zeros((len(V), 3))
    for lo, hi, c in ((-1, cuts[0], BUFF), (cuts[0], cuts[1], BRISTLE), (cuts[1], cuts[2], FERRULE), (cuts[2], cuts[3], BRISTLE), (cuts[3], cuts[4], FERRULE), (cuts[4], 2, BRISTLE)):
        C[(at > lo) & (at <= hi)] = srgb(c)
    b.add("tail", outward((V, F)), None, "tail", tint=C, fuse=False)
    b.add("tailroot", ell((0.006, 0.09, 0.29), (0.056, 0.05, 0.052)), BUFF, "tail")
    for i, (j, o) in enumerate(((13, (0.02, 0.05, 0.02)), (18, (0.0, 0.04, -0.03)), (23, (0.0, 0.02, -0.04)), (44, (0.04, 0.02, -0.02)))):
        p, d = L[j], unit(*(L[j + 1] - L[j])); u = unit(*o); p = p + u * r[j] * 0.72
        b.add(f"tailfur{i}", lick([p, p + d * 0.022 + u * 0.012, p + d * 0.046 + u * 0.02], [0.018, 0.014, 0.0012], np.cross(d, u), 0.6), BUFF2, "tail", fuse=False)
    # the brush: a full belly of dark bristle drawn to a point that curls over, the wet paint running down it
    P = [L[-1] - (0, 0, 0.004), (0.279, 0.156, 0.548), (0.272, 0.15, 0.6), (0.275, 0.144, 0.655), (0.302, 0.134, 0.71), (0.35, 0.118, 0.742), (0.402, 0.1, 0.735)]
    S = spline(P, n=61); R = np.interp(f, np.linspace(0, 1, 13), spline([(0, 0, q) for q in (0.032, 0.056, 0.07, 0.072, 0.06, 0.036, 0.003)], n=13)[:, 2])
    seg = 40
    V, F = tube(S, R, seg=seg, per=1)
    at = np.concatenate([np.repeat(np.concatenate([[0, 0], f, [1, 1]]), seg), [0, 1]])
    ang = np.concatenate([np.tile(np.arange(seg), 65) * 2 * math.pi / seg, [0, 0]])
    V[:, :] += 0.0
    edge = 0.4 + 0.075 * np.sin(3 * ang + 0.6) + 0.07 * np.abs(np.sin(5.5 * ang + 1.1)) - 0.05
    wet = ramp(np.clip((at - edge) / (1 - edge), 0, 1), [(0, "#3FA3CF"), (0.16, "#3F8FD6"), (0.34, "#4F5FCB"), (0.56, "#7A45C4"), (0.8, "#A04BC6"), (1, "#C45BD0")])
    streak = 0.5 + 0.5 * np.sin(7 * ang + 9 * at)
    wet = wet * (0.86 + 0.24 * streak)[:, None]
    dry = np.tile(srgb(BRISTLE), (len(V), 1)) * (0.88 + 0.22 * np.abs(np.sin(10 * ang)))[:, None]
    b.add("brush", outward((V, F)), None, "tail", tint=np.where((at > edge)[:, None], wet, dry), fuse=False)
    face = unit(0.52, -0.85, 0.1); s = unit(*np.cross((0, 0, 1.0), face))
    for i, (o, d, Ln, w, c) in enumerate((((0.055, 0.6), (0.35, 1.0), 0.1, 0.02, "#4F6FD0"), ((0.05, 0.63), (0.75, 0.8), 0.085, 0.018, "#8A48C6"), ((-0.05, 0.63), (-0.2, 1.0), 0.105, 0.02, "#3F9BD2"), ((0.0, 0.7), (0.3, 1.0), 0.075, 0.018, "#6D4BC8"),
                                              ((-0.03, 0.525), (-0.75, 0.75), 0.052, 0.015, BRISTLE), ((0.035, 0.525), (0.75, 0.7), 0.052, 0.015, BRISTLE), ((-0.045, 0.565), (-0.4, 1.0), 0.06, 0.016, BRISTLE))):
        c0 = np.array([0.274, 0.148, 0]) + s * o[0] + np.array([0, 0, o[1]]); dd = unit(*(s * d[0] + np.array([0, 0, d[1]]))); q = np.cross(face, dd)
        b.add(f"bristle{i}", lick([c0, c0 + dd * Ln * 0.45, c0 + dd * Ln * 0.8 + q * Ln * 0.05, c0 + dd * Ln + q * Ln * 0.16], [w, w * 0.95, w * 0.55, 0.0012], face, 0.75), c, "tail", fuse=False)


EYE = [(-1.0, -0.12), (-0.62, 0.42), (0.0, 0.66), (0.6, 0.62), (1.0, 0.26), (0.86, -0.36), (0.45, -0.82), (-0.1, -0.95), (-0.65, -0.68)]
EYE = [tuple(p[:2]) for p in spline([(*p, 0) for p in EYE], closed=True, n=40)]


def look(u, v):
    C = np.tile(srgb("#FBFAF5"), (len(u), 1)); r = np.hypot((u + 0.14) / 0.56, (v + 0.08) / 0.8)
    C[r < 1] = srgb("#6A6450"); C[r < 0.62] = srgb(INK)
    C[np.hypot((u + 0.3) / 0.15, (v - 0.2) / 0.17) < 1] = (1, 1, 1)
    return C


def muralist(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b)
    tree = b.skin(0.008)
    for n in "RL":                                                                         # the sleeves alone, for their dabs of paint
        P = [np.array(p) for p in ARMS[n]]; s = 1 if n == "R" else -1
        b.add("_" + n, tube([P[0], (P[0] + P[1]) / 2 + (0.012 * s, 0, 0.004), P[1]], [0.05, 0.057, 0.054]), SMOCK, "arm" + n)
    keep, k.parts = k.parts, [p for p in k.parts if p["name"].startswith("_")]
    b.sleeves = b.skin(0.008); k.parts = [p for p in keep if not p["name"].startswith("_")]
    add_coat(b, tree); add_flecks(b, tree)
    add_arms(b); add_head(b); add_tail(b)
    # the smile: a dark line from under the nose back along each lip, and the brows
    for s in (1, -1):
        b.add(f"smile{s}", outward(tube([(0.004 * s, -0.206, 0.634), (0.024 * s, -0.186, 0.63), (0.039 * s, -0.145, 0.634), (0.05 * s, -0.112, 0.645), (0.058 * s, -0.1, 0.658)], [0.0042, 0.005, 0.005, 0.005, 0.003], seg=8, per=4)), NOSE, "head", fuse=False)
        b.add(f"brow{s}", lick([(0.024 * s, -0.106, 0.731), (0.043 * s, -0.099, 0.739), (0.063 * s, -0.082, 0.734)], [0.0062, 0.0088, 0.003], (0.3 * s, -1, 0), 0.7), SOCK, "head", fuse=False)
    b.build(voxel=0.0078, smooth=4, band=0.005, wband=0.026)
    n = unit(0.56, -0.82, 0.08); p = on_ell(H, HR, (0.57, -0.79, 0.16))[0]
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0026), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.027, 0.0285), EYE, look, BUFF, INK, rimwide=1.17, shut=1.0, line=0.17, rings=24, segs=72))
    k.export(out)


if __name__ == "__main__":
    muralist(*args())
