# Leviawhale (No. 2321 of our own, grown from Wailord) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/leviawhale.py -- <the export's Leviawhale.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2321-Leviawhale.jpg) and its three views: Wailord grown old and vast,
# deep sea blue over teal over a pale pleated throat. A long flat head crusted with barnacles, a small wise eye over the
# corner of the mouth; a ridge of webbed fins down its spine, tallest over the shoulders, with a row of scutes on either
# side of it; long fringed flippers; a great fluke that hangs; pale scars; and over its blowhole the spout that never
# quite falls, a mist with a light in it. Its back is arched as the drawing's is, but opened out, or it would be a
# hook in the game's cell, and its tail swings to its right (+X), where both of the game's cameras see it broad.
# Joints: body (0, 0, 0.219), fin (0.13, -0.204, 0.159), tail (0, 0.432, 0.239).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, lathe, srgb, inside, smoothstep, unit, spline, outward, sibling, args

g_ = sibling("glacirune")
Bird, ramp = g_.Bird, g_.ramp
steady = sibling("tripluma").steady
Along = sibling("ermilong").Along
line_on = sibling("reefcrown").line_on
lay_eyes = sibling("pincerex").lay_eyes
webbed = sibling("typhonarch").fin
m_ = sibling("megalodax")
foil, edges = m_.foil, m_.edges

BLUE, BLUE2, BLUE3, TEAL, TEAL2, TEAL3 = "#245A72", "#1A4357", "#34708A", "#43877F", "#62A396", "#7DB9A8"
PALE, PALE2, PLEAT, SCARS = "#C2DAD2", "#95B8B0", "#6F9291", "#BFD0CC"
CRUST, CRUST2, INK = "#BDB7A3", "#9F9A87", "#0F2A36"
MIST, MIST2 = "#F0FFFD", "#BDEBE6"

LINE = [(0, -0.28, 0.258), (0, -0.15, 0.284), (0, -0.02, 0.314), (0.01, 0.1, 0.335), (0.036, 0.21, 0.332), (0.078, 0.305, 0.307), (0.121, 0.378, 0.268), (0.148, 0.421, 0.235)]
RAD = [0.108, 0.13, 0.13, 0.111, 0.085, 0.059, 0.038, 0.026]
BONE = ["body"] * 5 + ["tail"] * 2
SHARE = np.cumsum([0] + [float(np.linalg.norm(np.subtract(a, b))) for a, b in zip(LINE[1:], LINE)]); SHARE = SHARE / SHARE[-1]
CURVE = spline(LINE, n=201)
MOUTH = lambda y: 0.266 + 0.022 * smoothstep(-0.52, -0.36, y) - 0.052 * smoothstep(-0.34, -0.21, y)              # the line between the jaws


def place(t):
    """A place along the back: the middle, the way it runs and the body's radius there."""
    j = int(round(np.clip(t, 0, 1) * 200)); a, z = CURVE[max(j - 1, 0)], CURVE[min(j + 1, 200)]
    return CURVE[j], unit(*(z - a)), float(np.interp(j / 200, SHARE, RAD))


def add_body(b):
    k = b.k
    for i in range(7):
        k.add(f"trunk{i}", tube(spline(LINE, per=6)[6 * i:6 * i + 7], np.linspace(RAD[i], RAD[i + 1], 7), seg=28, per=1), BLUE, BONE[i])
    k.add("upperjaw", ell((0, -0.36, 0.298), (0.088, 0.175, 0.046), rot=(5, 0, 0)), BLUE, "body")
    k.add("rostrum", tube([(0, -0.5, 0.31), (0, -0.38, 0.336), (0, -0.25, 0.352), (0, -0.14, 0.372)], [0.02, 0.027, 0.034, 0.03], seg=14), BLUE, "body")
    k.add("spouthole", ell((0, -0.258, 0.372), (0.034, 0.045, 0.02), rot=(8, 0, 0)), BLUE, "body")
    k.add("lowerjaw", ell((0, -0.355, 0.232), (0.101, 0.195, 0.056), rot=(-3, 0, 0)), TEAL, "body")
    k.add("throat", ell((0, -0.23, 0.205), (0.116, 0.19, 0.078), rot=(4, 0, 0)), PALE, "body")
    k.add("brow", ell((0.096, -0.212, 0.297), (0.028, 0.05, 0.029)), TEAL, "body", mirror=True)
    k.add("shoulder", ell((0.098, -0.12, 0.226), (0.046, 0.066, 0.05)), BLUE, "body", mirror=True)
    along = Along(LINE); R = lambda t: np.interp(t, SHARE, RAD)
    trunks = [f"trunk{i}" for i in range(7)]
    wave = lambda P, s=0.0: 0.05 * np.sin(P[:, 1] * 31 + s) + 0.03 * np.sin(P[:, 1] * 67 + 2 * s)
    def high(P):                                                       # how far up the body's side: -1 the belly, 1 the back
        t, q = along(P); return q[:, 2] / R(t), t
    front = lambda P: smoothstep(-0.17, -0.2, P[:, 1])
    # teal flanks under the blue back, and the pale belly under them
    def blue(P):
        h, t = high(P)
        body = smoothstep(-0.02, 0.02, h - (0.08 + wave(P) - 0.55 * np.exp(-((P[:, 1] + 0.12) / 0.07) ** 2)))
        return body * (1 - front(P)) + inside(MOUTH(P[:, 1]) - P[:, 2], 0.003) * front(P)
    def pale(P):
        h, t = high(P)
        body = smoothstep(0.02, -0.02, h - (-0.42 + wave(P, 1.3) + 0.12 * smoothstep(0.5, 0.9, t)))
        head = inside(P[:, 2] - (0.186 + 0.046 * smoothstep(-0.5, -0.42, P[:, 1]) + 0.012 * np.sin(P[:, 1] * 60) - 0.004), 0.004) * smoothstep(-0.505, -0.485, P[:, 1])
        return body * (1 - front(P)) + head * front(P)
    every = trunks + ["upperjaw", "rostrum", "spouthole", "lowerjaw", "throat", "brow", "shoulder"]
    k.paint(lambda P: np.ones(len(P)), TEAL, on=every)
    k.paint(blue, BLUE, on=every)
    k.paint(pale, PALE, on=every)
    k.paint(lambda P: pale(P) * 0.7 * smoothstep(0.165, 0.125, P[:, 2]) * (P[:, 1] < 0.0), PALE2, on=["throat", "lowerjaw", "trunk0", "trunk1"])
    k.paint(lambda P: (1 - pale(P)) * (1 - blue(P)) * 0.6 * smoothstep(-0.12, -0.36, high(P)[0]) * (1 - front(P)), TEAL2, on=trunks)
    k.paint(lambda P: blue(P) * 0.55 * smoothstep(0.62, 0.95, high(P)[0]) * (1 - front(P)), BLUE3, on=trunks)
    # the teal lids round the eye, run back in a fold
    k.paint(lambda P: inside(np.hypot((P[:, 1] + 0.218) / 0.05, (P[:, 2] - 0.288) / 0.03) - 1, 0.07) * (np.abs(P[:, 0]) > 0.07), TEAL2, on=["brow", "trunk0", "trunk1", "upperjaw", "lowerjaw"])


def add_marks(b, tree):
    k = b.k
    land = lambda o, d: (lambda h: (np.array(h[0]), np.array(h[1])) if h[0] is not None else None)(tree.ray_cast(Vector(o), Vector(d)))
    # the pleats of the throat, from the chin back under the flippers
    for i, (a, y0, y1) in enumerate(((0, -0.5, 0.1), (17, -0.5, 0.11), (33, -0.5, 0.11), (48, -0.49, 0.1), (62, -0.47, 0.06), (75, -0.45, -0.18))):
        q = math.radians(a)
        for s in ((1,) if a == 0 else (1, -1)):
            d = np.array([-math.sin(q) * s, 0, math.cos(q)])
            P = [np.array([0, y, 0.235 + 0.02 * smoothstep(-0.2, 0.1, y)]) - d * 0.12 for y in np.linspace(y0, y1, 6)]
            line_on(k, tree, f"pleat{i}{s}", P, d, 0.0042, PLEAT, "body", lift=0.0006)
    # the line of the mouth, dark, dipping under the eye
    for s in (1, -1):
        Y = np.linspace(-0.525, -0.232, 9)
        line_on(k, tree, f"mouth{s}", [(0.3 * s, y, MOUTH(y)) for y in Y[1:]], (-s, 0, 0), 0.0052, INK, "body", lift=0.001)
        line_on(k, tree, f"mouthfront{s}", [(x * s, -0.7, MOUTH(-0.52)) for x in (-0.004, 0.02, 0.045, 0.066)], (0, 1, 0), 0.0052, INK, "body", lift=0.001)
        for j, (dy, dz) in enumerate(((0.0, 0.034), (0.006, -0.03))):                                # the folds over the eye and under it
            line_on(k, tree, f"fold{j}{s}", [(0.35 * s, -0.25 + dy, 0.282 + dz * 0.45), (0.35 * s, -0.222 + dy, 0.286 + dz), (0.35 * s, -0.182 + dy, 0.28 + dz * 0.55)], (-s, 0.12, 0), 0.0036, BLUE2, "body", lift=0.001)
        # scars: a great cross on the shoulder, claw marks along the flank and the back
        for j, (P, w) in enumerate(((((-0.105, 0.36), (-0.06, 0.332), (-0.012, 0.292)), 0.0056), (((-0.02, 0.362), (-0.052, 0.326), (-0.1, 0.302)), 0.0056), (((-0.055, 0.302), (-0.03, 0.318), (0.004, 0.318)), 0.0042),
                                    (((0.07, 0.31), (0.058, 0.28), (0.056, 0.25)), 0.0042), (((0.1, 0.32), (0.088, 0.285), (0.088, 0.262)), 0.004), (((0.13, 0.4), (0.155, 0.375), (0.172, 0.345)), 0.0048), (((0.172, 0.402), (0.192, 0.376), (0.2, 0.35)), 0.0044), (((-0.17, 0.35), (-0.15, 0.338), (-0.135, 0.342)), 0.0036))):
            line_on(k, tree, f"scar{j}{s}", [(0.4 * s, y, z) for y, z in P], (-s, 0, 0), w * 0.78, SCARS, "body" if P[0][0] < 0.2 else "tail", lift=0.0012)
    # barnacles: cups of pale crust in clusters on the snout, the lip and the chin
    rs = np.random.RandomState(2321); n = 0
    def cup(p, nr, r, bone="body", mirror=False):
        nonlocal n
        V, F = lathe(np.array(p) - nr * r * 0.3, nr, [(0, 0), (r, 0), (r * 0.92, r * 0.55), (r * 0.62, r * 0.98), (r * 0.44, r * 0.96), (r * 0.36, r * 0.7), (0, r * 0.66)], seg=9)
        h = (V - (np.array(p) - nr * r * 0.3)) @ nr / r; e = np.linalg.norm(V - np.array(p) - np.outer((V - np.array(p)) @ nr, nr), axis=1) / r
        t = np.where((e < 0.4) & (h > 0.5), 0.0, 0.35 + 0.65 * np.clip(h, 0, 1))[:, None]
        b.add(f"barnacle{n}", (V, F), None, bone, tint=srgb(CRUST2) * (1 - t) + srgb(CRUST) * t, fuse=False, mirror=mirror, surface="shell"); n += 1
    for (cx, cy, cz), d, m, sx, sy, r0 in (((0.045, -0.46, 0.5), (0, 0, -1), 8, 0.03, 0.045, 0.0165), ((-0.045, -0.45, 0.5), (0, 0, -1), 7, 0.028, 0.05, 0.0165), ((0.055, -0.36, 0.5), (0, 0, -1), 3, 0.02, 0.035, 0.012), ((-0.055, -0.35, 0.5), (0, 0, -1), 3, 0.02, 0.035, 0.012)):
        for i in range(m):
            q = 2.4 * i; g = math.sqrt((i + 0.4) / m); h = land((cx + sx * g * math.cos(q), cy + sy * g * math.sin(q), cz), d)
            if h is not None:
                cup(h[0], h[1], r0 * (1.0 - 0.45 * g) * rs.uniform(0.85, 1.15))
    for s in (1, -1):
        for y, z, r in ((-0.478, 0.222, 0.0175), (-0.452, 0.24, 0.0125), (-0.495, 0.244, 0.0115), (-0.456, 0.205, 0.0135), (-0.43, 0.224, 0.01), (-0.5, 0.206, 0.012), (-0.375, 0.245, 0.0165), (-0.35, 0.255, 0.0105), (-0.392, 0.262, 0.0095)):
            h = land((0.4 * s, y + rs.uniform(-0.006, 0.006), z + rs.uniform(-0.004, 0.004)), (-s, 0, 0))
            if h is not None:
                cup(h[0], h[1], r)
    for x, z, r in ((0.0, 0.222, 0.016), (0.03, 0.212, 0.0125), (-0.028, 0.236, 0.0125), (0.04, 0.24, 0.011), (-0.045, 0.21, 0.0105)):
        h = land((x, -0.9, z), (0, 1, 0))
        if h is not None:
            cup(h[0], h[1], r)
    return cup


def add_ridge(b):
    """The ridge of fins: webbed, its spines swept back, tallest over the shoulders and falling to the tail; scutes beside it."""
    k = b.k
    lean = np.array([0.34, 0, 0.94])
    rays, at = [], []
    for t, h in ((0.17, 0.028), (0.225, 0.052), (0.285, 0.078), (0.345, 0.17), (0.405, 0.152), (0.465, 0.14), (0.525, 0.126), (0.59, 0.112), (0.655, 0.096), (0.72, 0.08), (0.785, 0.063), (0.85, 0.047), (0.91, 0.032)):
        c, T, r = place(t); u = unit(*(np.array([0, 0, 1.0]) - T * T[2])); x = unit(*np.cross(T, u)); x = x if x[0] > 0 else -x
        d = unit(*(u * lean[2] + x * lean[0])); o = c + unit(*(u + x * 0.12)) * (r - 0.012)
        rays.append([o, o + d * h * 0.45 + T * h * 0.1, o + d * h * 0.8 + T * h * 0.36, o + d * h * 1.0 + T * h * 0.78]); at.append(t)
    webbed(k, "ridgeA", "body", rays[:9], cut=0.4, tones=(TEAL, TEAL, TEAL2, TEAL3), thick=0.013, rib=0.0115)
    webbed(k, "ridgeB", "tail", rays[8:], cut=0.4, tones=(TEAL, TEAL, TEAL2, TEAL3), thick=0.0125, rib=0.0098)
    for p in k.parts:
        if p["name"].startswith("ridge") and "rib" in p["name"]:
            p["color"] = srgb(BLUE2)
    for s in (1, -1):
        for i, t in enumerate(np.linspace(0.16, 0.9, 14)):
            c, T, r = place(t); u = unit(*(np.array([0, 0, 1.0]) - T * T[2])); x = unit(*np.cross(T, u)); x = x if x[0] > 0 else -x
            q = math.radians(27 + 4 * math.sin(i * 2.2)) * s; d = u * math.cos(q) + x * math.sin(q); w = unit(*np.cross(T, d)); g = (0.036 + 0.006 * math.sin(i * 1.7)) * np.interp(t, [0.16, 0.35, 0.9], [0.65, 1.0, 0.5]); p = c + d * (r - 0.006)
            k.add(f"scute{s}{i}", hull([p - T * g * 0.8, p + w * g * 0.42, p - w * g * 0.42, p + T * g * 0.5 + w * g * 0.25, p + T * g * 0.5 - w * g * 0.25, p + d * g * 0.55 + T * g * 0.05, p + d * g * 0.72 + T * g * 0.95]), TEAL if i % 2 else TEAL2, BONE[min(int(np.searchsorted(SHARE, t)) - 1, 6)], fuse=False, surface="scales")


def add_fins(b, cup):
    # the flippers: a thick blue arm, a teal fringe torn into streamers
    span, chord = unit(0.6, 0.52, -0.52), (-0.25, 0.66, 0.68)
    o = np.array([0.108, -0.135, 0.212])
    A, B = edges([(0.0, -0.052), (0.08, -0.06), (0.165, -0.04), (0.245, -0.002), (0.305, 0.05)], [(0.0, 0.05), (0.07, 0.078), (0.15, 0.1), (0.235, 0.098), (0.306, 0.056)], 40, 0.056, 5.2, 0.1)
    foil(b, "flipper", "fin{s}", A, B, 0.042, o, span, chord, tones=(BLUE, TEAL2), mirror=True, across=9, ribs=6)
    n = np.cross(span, unit(*(np.array(chord) - span * (np.array(chord) @ span))))
    n = n if n[0] > 0 else -n
    ez = unit(*(np.array(chord) - span * (np.array(chord) @ span)))
    for u, v, r in ((0.095, -0.028, 0.0175), (0.12, -0.012, 0.0135), (0.115, -0.038, 0.0115), (0.14, -0.026, 0.012), (0.075, -0.012, 0.0105), (0.165, -0.008, 0.009), (0.25, 0.022, 0.0115), (0.266, 0.034, 0.008)):
        cup(o + span * u + ez * v + n * 0.0185, n, r, "fin{s}", True)
    A, B = edges([(0, -0.024), (0.05, -0.022), (0.1, 0.0), (0.135, 0.03)], [(0, 0.024), (0.045, 0.04), (0.095, 0.045), (0.135, 0.033)], 24, 0.024, 3.4)
    foil(b, "hipfin", "body", A, B, 0.022, (0.075, 0.14, 0.275), unit(0.72, 0.62, -0.32), (-0.2, 0.5, 0.8), tones=(BLUE, TEAL2), mirror=True, ribs=3)
    # the fluke: two long lobes hung from the end of the tail, their faces turned to both cameras
    e = np.array(LINE[-1]) + (0.0, -0.01, 0.012); out = unit(0.853, 0.522, 0)
    for nm, span, chord, L in (("flukeA", out * 0.62 + np.array([0, 0, -0.78]), out * -0.78 + np.array([0, 0, -0.62]), 0.93), ("flukeB", out * -0.42 + np.array([0, 0, -0.9]), out * 0.9 + np.array([0, 0, -0.42]), 0.8)):
        A, B = edges([(-0.012, -0.022), (0.06, -0.046), (0.14, -0.05), (0.205, -0.022), (0.242, 0.022)], [(-0.012, 0.024), (0.055, 0.06), (0.125, 0.076), (0.195, 0.066), (0.243, 0.028)], 38, 0.036, 5.2, 0.3)
        foil(b, nm, "tail", A * L, B * L, 0.03, e + out * (0.006 if nm == "flukeA" else -0.004) + np.array([0.52, -0.85, 0]) * (0.004 if nm == "flukeA" else -0.004), span, chord, tones=(BLUE, TEAL2), across=9, ribs=6)


def add_mist(b):
    """The spout: one soft climbing cloud, white at its heart, and a few drops that hang about it."""
    across, face = unit(0.853, 0.522, 0), unit(0.52, -0.85, 0)                          # drawn in the plane both cameras see
    at = lambda u, z, f=0.0: np.array([0, -0.256, 0.0]) + across * u + face * f + np.array([0, 0, z])
    V, F = [], []                                                                       # a narrow column that opens into a small bank of cloud, all one piece
    for sh in [outward(tube([at(0.0, 0.372), at(0.008, 0.405), at(0.004, 0.44), at(-0.006, 0.475)], [0.0155, 0.0165, 0.021, 0.026], seg=14))] + [ell(at(u, z, f), (r, r * 0.8, r * 0.94), sub=3) for u, z, f, r in (
            (-0.014, 0.492, 0.0, 0.032), (0.022, 0.505, 0.005, 0.03), (0.0, 0.53, -0.004, 0.036), (0.045, 0.53, -0.004, 0.024), (-0.036, 0.522, 0.004, 0.021), (0.024, 0.558, 0.002, 0.025), (0.066, 0.549, 0.0, 0.0145))]:
        F += [[i + len(V) for i in f] for f in sh[1]]; V += sh[0].tolist()
    V = np.array(V); t = np.clip((V[:, 2] - 0.4) / 0.17, 0, 1)
    b.add("mist", (V, F), None, "body", tint=ramp(t, [(0, "#FFFFFF"), (0.5, MIST), (1, "#CDEFEB")]), fuse=False, glow=(0.6, 0.7, 0.68), surface="skin")
    for i, (x, y, z, r) in enumerate(((0.068, -0.216, 0.45, 0.0075), (-0.052, -0.288, 0.525, 0.0075), (0.05, -0.226, 0.582, 0.0065))):
        b.k.add(f"drop{i}", outward(ell((x, y, z), (r, r, r), sub=2)), MIST, "body", fuse=False, glow=(0.6, 0.7, 0.68), surface="skin")


# the eye: u toward the tail, v up; heavy lidded, its corners drawn out
LID = [(-1.08, -0.16), (-0.6, 0.26), (0.0, 0.46), (0.6, 0.38), (1.12, -0.06), (0.6, -0.52), (0.0, -0.74), (-0.6, -0.58)]


def look(u, v):
    r = np.hypot((u + 0.05) / 0.74, v / 0.74)
    C = np.tile(srgb("#E6F2EA"), (len(u), 1))
    C[r < 1] = srgb("#2F7F8C"); C[r < 0.62] = srgb(INK)
    C[np.hypot((u + 0.26) / 0.17, (v - 0.26) / 0.17) < 1] = srgb("#FFFFFF")
    return C


def bend(b, kinds, **kw):
    """
    Builds the body so that its tail bends: the tail bone's joint lies at the root of the fluke, so its share of the body
    grows smoothly over the last third, and every loose piece whose name begins as one of kinds takes, at each of its
    points, the weights of the skin under it (the ridge would part in two at a hard border between the bones).
    """
    k = b.k; along = Along(LINE)
    def weigh(P, W, bones):
        both = W[:, bones["body"]] + W[:, bones["tail"]]; s = smoothstep(0.6, 0.97, along(P)[0])
        W[:, bones["tail"]] = both * s; W[:, bones["body"]] = both * (1 - s)
        return W
    k.weigh = weigh
    loose = [(p["name"], p["V"].copy()) for p in k.parts if not p["fuse"]]
    ob = b.build(**kw)
    P, _, W = k.surfaces[k.name]; at = len(P); body, tail = k.bones.index("body"), k.bones.index("tail")
    share = W[:, tail] / np.maximum(W[:, tail] + W[:, body], 1e-9)
    gb, gt = ob.vertex_groups["body"], ob.vertex_groups["tail"]
    for name, V in loose:
        if name.startswith(kinds):
            for i, v in enumerate(V):
                s = float(share[((P - v) ** 2).sum(1).argmin()])
                gb.add([at + i], 1 - s, "REPLACE"); gt.add([at + i], s, "REPLACE")
        at += len(V)


def leviawhale(src, out):
    k = Kit(src, coat="skin")
    b = Bird(k)
    add_body(b)
    tree = b.skin(0.0075, smooth=8)
    cup = add_marks(b, tree)
    add_ridge(b)
    add_fins(b, cup)
    add_mist(b)
    bend(b, ("ridge", "scute", "scar", "pleat"), voxel=0.0075, smooth=8, band=0.007, wband=0.06)
    n = unit(0.86, -0.5, 0.1); p = np.array([0.112, -0.226, 0.287])
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0024), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.03, 0.029), LID, look, TEAL2, INK, rimwide=1.24, shut=0.95, line=0.16, rings=30, segs=100))
    k.export(out)


if __name__ == "__main__":
    leviawhale(*args())
