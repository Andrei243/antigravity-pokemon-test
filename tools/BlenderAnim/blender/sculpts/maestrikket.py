# Maestrikket (No. 2402 of our own, grown from Kricketune) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/maestrikket.py -- <the export's Maestrikket.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2402-Maestrikket.jpg): Kricketune grown into a tall virtuoso in
# armour: a violin of a breastplate, crimson with its two sound holes and a silver keel, a violin's scroll and pegs over
# a mantis of a head with great grey eyes, the moustache a conductor's sweep of crimson edged with silver, a tail-coat
# of long wing-cases, legs of steel, a long steel blade in one hand and a strung bow in the other.
# Slim as a fencer (mended 2026-12-27): a waist a tenth of its height across, shins a twenty-fifth, the hips over half way
# up, a head no wider than its chest, and the bow held out to its side clear of the coat.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, ribbon, srgb, inside, smoothstep, unit, boxy, spline, outward, polygon, sheet, eye_look, sibling, args

g = sibling("glacirune"); Bird, ramp, vane, steady = g.Bird, g.ramp, g.vane, g.steady
cutout = sibling("totemsight").cutout
Limb = sibling("anomalorex").Limb
tone = sibling("guillotyne").tone
Board = sibling("dambarel").Board
ease_wings = sibling("ocellwing").ease_wings

CRIM = ("#7E1C2E", "#AE3C4F", "#4C101D")
STEEL = ("#84868F", "#CBCED6", "#4E505A")
IRON = ("#35323A", "#5C5862", "#201E25")
PLUM = ("#75494F", "#94686C", "#4C2E34")
BLACK, HOLE = ("#201D24", "#322E38", "#161419"), "#150F14"


def laid(b, name, shape, metal, bone, mirror=False, surface="metal"):
    V, F = outward(shape); b.add(name, (V, F), None, bone, tint=tone(V, F, metal), fuse=False, mirror=mirror, surface=surface)


def faceted(b, name, shape, colour, bone, **kw):
    """A loose piece whose every face is one flat colour, colour(the face's own points) a linear colour."""
    V, F = shape; P, G, C = [], [], []
    for f in F:
        G.append(list(range(len(P), len(P) + len(f)))); P += [V[i] for i in f]; C += [colour(f)] * len(f)
    b.add(name, (np.array(P), G), None, bone, tint=np.array(C), fuse=False, **kw)


def on(limb, k=200.0):
    """The limb's surface for cutouts: u in degrees round from its front, v along it in k-ths."""
    return lambda u, v, l: limb.at(u, np.asarray(v) / k, l)


TORSO = Limb([(0, 0.004, 0.562), (0, 0.0, 0.64), (0, -0.004, 0.716), (0, -0.002, 0.792), (0, 0.004, 0.862)], [0.043, 0.036, 0.046, 0.059, 0.054, 0.03], [0.052, 0.04, 0.05, 0.076, 0.074, 0.034], (0, -1, 0))
F_HOLE = [(0.9, 5.2), (0.2, 6.0), (-0.8, 5.6), (-1.05, 4.6), (-0.35, 4.1), (0.05, 4.7), (0.35, 3.8), (0.1, 1.6), (-0.4, 0), (-0.9, -2.0), (-1.0, -4.2), (-0.35, -5.6), (0.7, -5.9), (1.15, -4.9), (0.6, -4.2), (0.05, -4.7), (-0.2, -3.9), (0.15, -1.8), (0.6, 0), (1.05, 2.0), (1.2, 4.0)]


def add_torso(b):
    k = b.k; at = on(TORSO)
    laid(b, "frame", TORSO.solid(0, 1, 26, 30), IRON, "body")
    for back in (0, 180):
        o = lambda O: [(back + u, v) for u, v in O]
        side = [(9, 92), (32, 88), (58, 100), (66, 118), (58, 134), (66, 152), (56, 172), (34, 177), (10, 170)]
        for s in (1, -1):
            laid(b, f"breast{back}{s}", cutout(at, o([(s * u, v) for u, v in side]), 0.011, 0.02, 9.0), CRIM, "body")
            f = [(s * (37 + 9.2 * u), 134 + 5.2 * v) for u, v in F_HOLE]
            k.add(f"fhole{back}{s}", cutout(at, o(f), 0.0132, 0.008, 6.0), HOLE, "body", fuse=False, surface="shell")
            laid(b, f"rib{back}{s}", cutout(at, o([(s * 12, 62), (s * 40, 74), (s * 60, 60), (s * 50, 40), (s * 26, 30), (s * 10, 40)]), 0.008, 0.016, 9.0), CRIM, "body")
        keel = [(0, 84), (6, 98), (4, 150), (17, 184), (30, 194), (0, 188), (-30, 194), (-17, 184), (-4, 150), (-6, 98)]
        laid(b, f"keel{back}", cutout(at, o(keel), 0.0165, 0.024, 9.0), STEEL if back == 0 else IRON, "body")
        for i, (z, w, h) in enumerate(((78, 21, 13), (52, 17, 13), (28, 14, 13))):
            laid(b, f"scute{back}{i}", cutout(at, o([(0, z + h), (w, z + h * 0.55), (w, z - h * 0.4), (0, z - h), (-w, z - h * 0.4), (-w, z + h * 0.55)]), 0.013, 0.02, 9.0), IRON, "body")
    # the belt: silver, then crimson, each a point before the hips
    for i, (z, metal) in enumerate(((16, STEEL), (4, CRIM))):
        O = [(-78, z + 14), (-40, z + 5), (0, z - 7), (40, z + 5), (78, z + 14), (78, z + 3), (40, z - 7), (0, z - 20), (-40, z - 7), (-78, z + 3)]
        laid(b, f"belt{i}", cutout(at, O, 0.0165 + 0.002 * i, 0.024, 9.0), metal, "body")
    laid(b, "seat", ell((0, 0.004, 0.557), (0.053, 0.046, 0.046), sub=3), IRON, "body")
    # its cricket's belly, ringed, hung behind
    L = spline([(0, 0.03, 0.575), (0, 0.08, 0.51), (0, 0.11, 0.42), (0, 0.12, 0.325)], n=64); t = np.linspace(0, 1, 64)
    r = np.interp(t, [0, 0.25, 0.6, 0.85, 1], [0.045, 0.064, 0.054, 0.03, 0.006]) * (1 - 0.075 * (1 - np.abs(np.sin(t * math.pi * 6.5)) ** 0.35))
    V, F = tube(L, r, seg=20, per=1); n = (len(V) - 2) // 20; q = np.concatenate([np.repeat(np.clip((np.arange(n) - 2) / 63, 0, 1), 20), [0, 1]])
    c = tone(V, F, PLUM) * (0.55 + 0.45 * np.abs(np.sin(q * math.pi * 6.5)) ** 0.4)[:, None]
    b.add("belly", outward((V, F)), None, "body", tint=c, fuse=False, surface="shell")
    # the small arms between, their hands at its waist
    for i, (P, R) in enumerate((([(0.045, 0.0, 0.735), (0.1, -0.004, 0.702)], [0.012, 0.0105]), ([(0.1, -0.004, 0.702), (0.112, -0.014, 0.682), (0.07, -0.036, 0.655)], [0.013, 0.012, 0.008]))):
        laid(b, f"small{i}", tube(P, R, seg=9, per=3), PLUM, "body", mirror=True, surface="shell")
    # the high collar
    def collar(u, v):
        a = math.radians(38) + math.radians(284) * u; r = 0.036 + 0.014 * v
        return np.stack([r * np.sin(a), 0.004 - r * 0.95 * np.cos(a), 0.855 + 0.044 * v + 0.01 * v * np.cos(a)], -1)
    laid(b, "collar", sheet(collar, 25, 4, 0.009), CRIM, "body")
    u = np.linspace(0, 1, 25); laid(b, "collaredge", tube(collar(u, np.ones(25)), [0.0068] * 25, seg=7, per=1), STEEL, "body")
    for s in (1, -1):
        e = 0.0 if s > 0 else 1.0
        laid(b, f"lapel{s}", tube(collar(np.full(5, e), np.linspace(1, -0.3, 5)), [0.0068, 0.009, 0.0105, 0.009, 0.004], seg=7, per=2), STEEL, "body")


HC, EC = np.array([0, -0.018, 0.93]), np.array([0.062, -0.034, 0.942])
SLIM, ABOUT = 0.86, np.array([0, -0.02, 1.064])                                             # the head as it is laid below, drawn in to a slim body's
headed = lambda P: ABOUT + (np.asarray(P, float) - ABOUT) * SLIM


def slim_head(k):
    """Everything laid on the head made SLIM of its size, and what is painted there with it."""
    for p in k.parts:
        if p["bone"] == "head":
            p["V"] = headed(p["V"])
    k.paints = [((lambda P, m=mask: m(ABOUT + (P - ABOUT) / SLIM)), colour, on) for mask, colour, on in k.paints]


def add_head(b):
    k = b.k
    k.add("neck", tube([(0, 0.004, 0.8), (0, -0.004, 0.89)], [0.031, 0.029]), IRON[0], "head")
    k.add("head", ell(HC, (0.062, 0.06, 0.052)), PLUM[0], "head")
    k.add("snout", tube([(0, -0.05, 0.92), (0, -0.074, 0.888), (0, -0.076, 0.856)], [0.036, 0.029, 0.013]), PLUM[0], "head")
    k.add("orb", ell(EC, (0.04, 0.043, 0.049), rot=(0, 14, 0)), PLUM[0], "head", mirror=True)
    k.paint(lambda P: inside(np.abs(P[:, 0]) - 0.011 - 0.25 * np.clip(P[:, 2] - 0.93, 0, 1), 0.004) * (P[:, 1] < -0.02) * (P[:, 2] > 0.875), PLUM[1], on=["head", "snout"])
    for s in (1, -1):
        laid(b, f"mandible{s}", tube([(0.024 * s, -0.076, 0.868), (0.026 * s, -0.086, 0.848), (0.009 * s, -0.09, 0.832)], [0.011, 0.0098, 0.003], seg=8, per=3), ("#D5D3D8", "#F4F3F6", "#8C8A94"), "head", surface="shell")
    # the conductor's moustache: crimson above, silver along its lower edge, each end rolled up
    L = [(0.008, -0.096, 0.893), (0.045, -0.108, 0.882), (0.092, -0.104, 0.866), (0.147, -0.088, 0.866), (0.193, -0.072, 0.892), (0.202, -0.066, 0.932), (0.18, -0.064, 0.957), (0.153, -0.066, 0.948), (0.149, -0.068, 0.925), (0.163, -0.07, 0.916)]
    f, along, across, side = vane(spline(L, n=54), *[np.interp(np.linspace(0, 1, 54), [0, 0.12, 0.45, 0.75, 0.95, 1], w) for w in ((0.008, 0.0185, 0.0185, 0.0125, 0.008, 0.002),) * 2], unit(0.3, -0.92, 0.25), 0.026)
    laid(b, "moustache", f, CRIM, "head", mirror=True)
    S = spline(L, n=54); T, A = np.gradient(S, axis=0), None; T /= np.linalg.norm(T, axis=1, keepdims=True); D = np.cross(T, unit(0.3, -0.92, 0.25)); D *= -np.sign(D[10, 2])
    w = np.interp(np.linspace(0, 1, 54), [0, 0.12, 0.45, 0.75, 0.95, 1], [0.006, 0.0175, 0.0175, 0.012, 0.008, 0.002])
    laid(b, "moustacheedge", tube(S + D * w[:, None] * 0.86, np.maximum(w * 0.46, 0.002), seg=7, per=1), STEEL, "head", mirror=True)
    # the violin's neck over its crown: crimson, a black board down its front, four pegs, the scroll
    N = [(0, 0.012, 0.955), (0, 0.036, 1.0), (0, 0.044, 1.045), (0, 0.03, 1.085)]
    laid(b, "viol", tube(N, [0.029, 0.021, 0.0185, 0.018], seg=12, per=5), CRIM, "head")
    laid(b, "board", ribbon([np.array(p) + (0, -o, 0.004) for p, o in zip(N, (0.031, 0.022, 0.0195, 0.0175))], [0.034, 0.025, 0.021, 0.018], 0.007, face=(0, -1, 0.3)), BLACK, "head")
    a = np.linspace(0, 2 * math.pi * 1.55, 34); r = 0.0375 * (1 - 0.72 * a / a[-1])
    laid(b, "volute", ribbon(np.stack([0 * a, 0.004 + r * np.cos(a) * 1.0 - 0.008, 1.098 + r * np.sin(a)], 1), 0.046, 0.015, per=1), CRIM, "head")
    laid(b, "volutehub", tube([(-0.029, -0.004, 1.098), (0.029, -0.004, 1.098)], [0.0115, 0.0115], seg=12, per=1), CRIM, "head")
    for i, (z, y) in enumerate(((1.018, 0.038), (1.056, 0.042))):
        for s in (1, -1):
            laid(b, f"peg{i}{s}", tube([(0, y, z), (0.036 * s, y, z + 0.003), (0.045 * s, y, z + 0.004)], [0.0062, 0.0062, 0.0062], seg=7, per=2), IRON, "head")
            laid(b, f"pegknob{i}{s}", ell((0.052 * s, y, z + 0.004), (0.0135, 0.0095, 0.0125), sub=2), IRON, "head")
    for i, P in enumerate(([(0.024, -0.058, 0.965), (0.036, -0.075, 1.0), (0.06, -0.08, 1.045)], [(0.034, -0.045, 0.972), (0.058, -0.05, 1.0), (0.088, -0.05, 1.022)])):
        laid(b, f"feeler{i}", tube(P, [0.0075, 0.006, 0.0018], seg=6, per=4), PLUM, "head", mirror=True, surface="shell")


def add_brow(b):
    for s in (1, -1):                                                                        # the ridge that scowls over each eye
        L = [(0.012, -0.079, 0.93), (0.036, -0.082, 0.955), (0.066, -0.07, 0.977), (0.09, -0.045, 0.99)]
        laid(b, f"brow{s}", tube([np.array(p) * (s, 1, 1) for p in L], [0.0085, 0.0125, 0.0115, 0.003], seg=8, per=4), PLUM, "head", surface="shell")


def add_eyes(k):
    n = unit(0.62, -0.77, 0.12); m = np.array([-1, 1, 1.0])
    outline = [(-1, -0.2), (-0.86, 0.28), (0.5, 0.94), (0.85, 0.6), (1, 0.05), (0.82, -0.62), (0.4, -0.95), (-0.2, -0.98), (-0.72, -0.7)]
    places = [(steady(k, headed((EC + n * 0.043) * q), n * q, reach=0.0024), n * q) for q in (np.ones(3), m)]
    def look(u, v):
        t = np.clip(0.42 - 0.62 * v - 0.2 * u, 0, 1)[:, None]; c = srgb("#3C3842") * (1 - t) + srgb("#A5A1B2") * t
        cell = np.hypot((u * 5.5 + 0.5 * (np.floor(v * 5.5) % 2)) % 1 - 0.5, (v * 5.5) % 1 - 0.5); c = c * np.where(cell > 0.44, 0.78, 1.0)[:, None]
        c[np.hypot((u + 0.12) / 0.25, (v - 0.26) / 0.2) < 1] = (1, 1, 1)
        return c
    def lay(state):
        for s, (p, d) in zip((1, -1), places):
            f = eye_look(state, look, srgb(PLUM[0]), srgb(HOLE) if state == "Fierce" else srgb("#E4C9C9"), line=0.15)
            o = polygon([(s * u, v) for u, v in outline][::s]) if state in ("Open", "Fierce") else None
            if o:
                k.decal(p, d, (0.0435 * SLIM, 0.0525 * SLIM), HOLE, up=(0.24 * s, 0, 1), eps=0.0028, rings=8, segs=72, outline=o)
            k.decal(p, d, (0.038 * SLIM, 0.0465 * SLIM), f if s > 0 else (lambda u, v: f(-u, v)), up=(0.24 * s, 0, 1), eps=0.0046, rings=44, segs=128, outline=o)
    k.eye_states(lay)


def add_arm(b, s):
    """s: 1 the arm that holds the bow, -1 the sword's."""
    bone = "armR" if s > 0 else "armL"; m = np.array([s, 1, 1.0])
    sh, el, ha = np.array((0.092, -0.002, 0.8)), np.array((0.168, -0.014, 0.705)) if s > 0 else np.array((0.154, -0.018, 0.688)), np.array((0.306, -0.075, 0.59) if s > 0 else (0.244, -0.085, 0.545))
    put = lambda name, shape, metal, **kw: laid(b, name + str(s), (shape[0] * m, shape[1]), metal, bone, **kw)
    put("upper", tube([sh, el], [0.0185, 0.0155], seg=10, per=4), PLUM)
    put("sleeve", ell(sh + (0.013, -0.002, -0.014), (0.031, 0.033, 0.044), rot=(0, -28, 0), sub=3), CRIM)
    put("pad", hull([sh + np.array(p) for p in ((-0.026, -0.026, 0.044), (-0.026, 0.026, 0.044), (0.008, -0.034, 0.046), (0.008, 0.034, 0.046), (0.058, -0.02, 0.024), (0.058, 0.02, 0.024), (0.054, -0.024, -0.008),
                                                    (0.054, 0.024, -0.008), (0.012, -0.045, 0.004), (0.012, 0.045, 0.004), (-0.03, -0.036, 0.016), (-0.03, 0.036, 0.016))]), IRON)
    put("elbow", ell(el, (0.019, 0.019, 0.019), sub=2), IRON)
    d = unit(*(ha - el)); f = Limb([el - d * 0.03 + (0.004, 0.006, 0), el + d * 0.02, el + (ha - el) * 0.55, ha - d * 0.012], [0.009, 0.0275, 0.0205, 0.0155, 0.0195], [0.01, 0.0275, 0.021, 0.015, 0.02], (0.4, -0.9, 0.2))
    put("greave", f.solid(0, 1, 18, 16), STEEL if s > 0 else CRIM)
    if s < 0:
        put("cuff", cutout(on(f), [(-179, 118), (-90, 104), (0, 122), (90, 104), (179, 118), (179, 199), (-179, 199)], 0.0045, 0.012, 20.0), STEEL)
    else:
        put("stripe", cutout(on(f), [(40, 30), (75, 50), (80, 150), (60, 190), (42, 150), (36, 60)], 0.0035, 0.01, 20.0), CRIM)
    put("palm", ell(ha + d * 0.012, (0.021, 0.021, 0.024), sub=2), PLUM, surface="shell")
    for i in range(3):
        q = ha + d * (0.004 + 0.015 * i); put(f"finger{i}", tube([q + (0.02, -0.006, 0), q + (0.008, -0.03, -0.004), q + (-0.016, -0.026, -0.006)], [0.0088, 0.0092, 0.0075], seg=7, per=3), PLUM, surface="shell")
    return ha * m


def add_blade(b, hand):
    face = unit(0.42, -0.9, 0.12); root, tip = hand + (0.004, -0.004, 0.012), hand + (-0.21, -0.03, -0.43)
    L = [root + (tip - root) * t for t in (0, 0.05, 0.13, 0.2, 0.45, 0.68, 0.82, 0.93, 1)]
    w = np.array([0.011, 0.018, 0.0235, 0.0215, 0.022, 0.025, 0.022, 0.013, 0.001])
    shape, t, c, side = vane(L, w * 1.05, w * 0.95, face, 0.032)
    faceted(b, "blade", shape, lambda f: srgb("#C6CAD4" if c[f].mean() < -0.1 else "#767A88" if c[f].mean() > 0.1 else "#5B5E6B"), "armL", surface="metal")
    laid(b, "hilt", hull([hand + np.array(p) for p in ((-0.036, 0.0, 0.006), (0.03, 0.0, 0.034), (0.0, -0.028, 0.022), (-0.004, 0.024, 0.02), (-0.05, -0.006, -0.06), (0.012, -0.002, -0.03), (-0.02, -0.03, -0.03), (-0.022, 0.018, -0.03))]), CRIM, "armL")


BOW = 2                                                                                    # how far it is stood up, in degrees


def add_bow(b, hand):
    x, y, z = hand + (0.012, -0.03, -0.012)
    up = [(x, y, z), (x + 0.024, y, z + 0.055), (x + 0.082, y + 0.004, z + 0.135), (x + 0.11, y + 0.006, z + 0.23), (x + 0.092, y + 0.008, z + 0.325), (x + 0.108, y + 0.01, z + 0.395)]
    low = [(x, y, z), (x - 0.014, y, z - 0.055), (x - 0.03, y - 0.004, z - 0.12), (x - 0.09, y - 0.006, z - 0.2), (x - 0.165, y - 0.006, z - 0.25), (x - 0.196, y - 0.008, z - 0.305)]
    face = unit(0.12, -0.99, 0.08); c, q = math.cos(math.radians(BOW)), math.sin(math.radians(BOW))        # broad to both cameras, stood up beside it
    up, low = ([(x + (a - x) * c - (e - z) * q, d, z + (e - z) * c + (a - x) * q) for a, d, e in P] for P in (up, low))
    for i, P in enumerate((up, low)):
        L = spline(P, n=40); w = np.interp(np.linspace(0, 1, 40), [0, 0.14, 0.24, 0.6, 0.86, 1], [0.0125, 0.0135, 0.0245, 0.021, 0.0135, 0.002])
        shape, t, c, side = vane(L, w, w, face, 0.034)
        sg = -1 if i else 1
        faceted(b, f"bow{i}", shape, lambda f: srgb(IRON[0] if t[f].mean() < 0.14 else STEEL[0] if t[f].mean() < 0.24 or t[f].mean() > 0.84 else CRIM[0] if c[f].mean() * sg < 0 else CRIM[2]), "armR", surface="metal")
        T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); D = np.cross(T, face); D *= np.sign(D[20, 0])
        laid(b, f"bowedge{i}", tube(L[9:35] - D[9:35] * w[9:35, None] * 0.95, np.full(26, 0.0072), seg=7, per=1), STEEL, "armR")
        laid(b, f"nock{i}", tube([L[32], L[34]], [0.0165, 0.0165], seg=9, per=2), STEEL, "armR")
    a, e = np.array(spline(up, n=40)[33]), np.array(spline(low, n=40)[33])
    laid(b, "string", tube([a + (-0.008, 0, 0), e + (-0.008, 0, 0)], [0.0058, 0.0058], seg=6, per=2), ("#77747F", "#A5A2AE", "#4C4954"), "armR")


def add_coat(b, k):
    for i, (th, y0, reach, L) in enumerate(((74, 0.0, 0.215, 0.46), (138, 0.01, 0.2, 0.485))):
        h = math.radians(th); r, w = np.array([math.sin(h), -math.cos(h), 0]), np.array([-math.cos(h), -math.sin(h), 0])
        P = [r * a + (0, y0, 0.65 - L * c) for a, c in ((0.036, -0.02), (0.078, 0.13), (0.13, 0.37), (reach * 0.9, 0.7), (reach, 1.0))]
        p = Board(P, [w] * 3, [0.026, 0.056, 0.074, 0.067, 0.032], 0.013, lambda u: 1 - 0.09 * u * u, n=60)
        shape, u, v, edge = p.solid(17, 26)
        V, F = shape; b.add(f"case{i}", shape, None, "wing{s}", tint=tone(V, F, CRIM), fuse=False, mirror=True, surface="shell")
        out_, in_ = lambda a, c, l: p.at(a, c, l), lambda a, c, l: p.at(a, c, l, low=True)
        O = [(-0.52, 0.08), (0.62, 0.08), (0.66, 0.5), (0.6, 0.8), (0.25, 0.9), (-0.25, 0.9), (-0.5, 0.78), (-0.35, 0.45)] if i else [(-0.62, 0.1), (0.1, 0.06), (0.25, 0.3), (0.3, 0.6), (0.2, 0.86), (-0.3, 0.88), (-0.62, 0.7)]
        laid(b, f"casedark{i}", cutout(out_, O, 0.0035, 0.009, 0.14), IRON, "wing{s}", mirror=True, surface="shell")
        laid(b, f"caselining{i}", cutout(in_, [(-0.84, 0.03), (0.86, 0.03), (0.86, 0.6), (0.78, 0.86), (0.3, 0.945), (-0.3, 0.945), (-0.78, 0.86), (-0.84, 0.6)], 0.0035, 0.009, 0.14), BLACK, "wing{s}", mirror=True, surface="shell")
        t = np.linspace(0.0, 0.97, 26); e = p.at(np.full(26, 0.985), t * (1 - 0.09), np.full(26, -0.0065))
        laid(b, f"casetrim{i}", tube(e, np.interp(t, [0, 0.1, 0.8, 1], [0.0075, 0.0085, 0.0065, 0.004]), seg=8, per=1), STEEL, "wing{s}", mirror=True)
        if i == 0:
            for f, nm in ((out_, "band"), (in_, "bandin")):
                laid(b, nm, cutout(f, [(0.98, 0.0), (0.98, 0.5), (0.97, 0.84), (0.74, 0.8), (0.6, 0.5), (0.5, 0.25), (0.35, 0.0)], 0.0048, 0.009, 0.14), STEEL, "wing{s}", mirror=True)
        q = p.at(0.2, 0.06, 0.004); laid(b, f"stud{i}", ell(q, (0.0105,) * 3, sub=2), STEEL, "wing{s}", mirror=True)


def add_legs(b):
    kn, an = np.array((0.086, -0.028, 0.322)), np.array((0.11, 0.012, 0.075)); st = dict(mirror=True)
    th = Limb([(0.034, 0.0, 0.57), (0.054, -0.008, 0.48), (0.074, -0.02, 0.38), kn], [0.031, 0.034, 0.027, 0.0205], [0.031, 0.033, 0.026, 0.02], (0.35, -0.94, 0))
    laid(b, "thigh", th.solid(0, 1, 16, 16), CRIM, "leg{s}", **st)
    laid(b, "thighdark", cutout(on(th), [(-95, 5), (-42, 10), (-30, 100), (-55, 175), (-95, 180)], 0.0035, 0.01, 18.0), IRON, "leg{s}", **st)
    sh = Limb([kn + (0, 0, 0.01), kn + (0.006, 0.008, -0.06), (0.104, 0.006, 0.16), an], [0.0205, 0.0265, 0.0195, 0.0155, 0.021], [0.0205, 0.025, 0.019, 0.015, 0.0205], (0.35, -0.94, 0))
    laid(b, "shin", sh.solid(0, 1, 20, 16), STEEL, "leg{s}", **st)
    laid(b, "knee", hull([kn + 0.78 * np.array(p) for p in ((0, -0.05, 0.05), (0.036, -0.022, 0.038), (-0.03, -0.028, 0.038), (0.034, -0.02, -0.02), (-0.03, -0.028, -0.02), (0.002, -0.054, 0.0), (0.003, -0.036, -0.058), (0, 0.0, 0.03), (0, 0.0, -0.02))]), STEEL, "leg{s}", **st)
    laid(b, "kneespike", tube([kn + (-0.02, -0.02, 0.006), kn + (-0.048, -0.032, 0.014)], [0.011, 0.002], seg=7, per=2), STEEL, "leg{s}", **st)
    for i, (t, l) in enumerate(((0.26, 0.05), (0.42, 0.045), (0.57, 0.036))):
        p = sh.at(170, t, -0.008); laid(b, f"barb{i}", tube([p, p + np.array((0.004, 0.6, -0.8)) * l], [0.0105, 0.002], seg=7, per=2), IRON, "leg{s}", **st)
    laid(b, "ankle", ell(an + (0, -0.002, -0.018), (0.022, 0.023, 0.024), sub=2), IRON, "leg{s}", **st)
    for i, (dx, dy, L) in enumerate(((0.55, -1, 0.092), (-0.42, -1, 0.092), (0.12, 1, 0.062))):
        d = unit(dx, dy, 0); o = an + (0, -0.002, -0.028)
        laid(b, f"toe{i}", tube([o, o + d * L * 0.45 + (0, 0, 0.0), o + d * L * 0.75 + (0, 0, -0.018)], [0.0185, 0.017, 0.0135], seg=9, per=3), STEEL if i == 2 else PLUM, "leg{s}", **st)
        laid(b, f"claw{i}", tube([o + d * L * 0.68 + (0, 0, -0.012), o + d * L * 1.0 + (0, 0, -0.024), o + d * L * 1.2 + (0, 0, -0.043)], [0.0148, 0.0112, 0.002], seg=8, per=3), STEEL, "leg{s}", **st)


def maestrikket(src, dest):
    k = Kit(src, coat="shell"); b = Bird(k)
    add_head(b); add_torso(b); add_legs(b); add_coat(b, k)
    add_blade(b, add_arm(b, -1)); add_bow(b, add_arm(b, 1))
    add_brow(b); slim_head(k); b.build(voxel=0.0052, smooth=3, band=0.006)
    ease_wings(k, 0.4)                                                                        # a coat, not wings: the clips beat them wide
    add_eyes(k)
    k.export(dest)


if __name__ == "__main__":
    maestrikket(*args())
