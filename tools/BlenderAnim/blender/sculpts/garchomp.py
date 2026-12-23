# Garchomp (No. 445) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/garchomp.py -- <the export's Garchomp.glb> <out.glb>
# From its two pictures: Gabite (gabite.py, whose helpers it takes) grown lean. Broad shoulders over a waist half as wide,
# great bent legs set far apart; a head flung open on red, a yellow star on the brow, a stalk to each side with a lobe like
# an engine across its end; the red of the throat spread to the armpits, a yellow shield at the waist; arms bent up and out
# with one white claw and under each forearm a scythe of fin that hangs to the knee; a sickle on the back and a shark's tail.
# garchomp(src, out, notch=True): the male's back fin is bitten out behind (garchompf.py builds hers whole).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, inside, smoothstep, unit, spline, outward, srgb, args, sibling

G = sibling("gabite")
g, ramp, loft, fin, claw, ringed, share, both, over = G.g, G.ramp, G.loft, G.fin, G.claw, G.ringed, G.share, G.both, G.over
eyes5 = sibling("pharaurum").eyes5
cast_on = sibling("pharaurum").cast_on
cutout = sibling("totemsight").cutout
Place, follow = sibling("dialga").Place, sibling("dialga").follow

NAVY, NAVYLT, NAVYDK, LINE = "#5D5783", "#726C9C", "#453F63", "#28253C"
RED, REDDK, YELLOW, YELLOWDK = "#E5503C", "#B93A2D", "#F6C81C", "#E09A12"
MOUTH, MOUTHDK, TONGUE = "#A83C40", "#6E2028", "#D37873"
INK, IRIS = "#1C1F2E", "#F5D92C"

HC = np.array([0.0, -0.075, 0.985])
YAW, PITCH, OPEN = -24, 6, 37
TAIL = [(0.0, 0.07, 0.4), (0.035, 0.24, 0.27), (0.095, 0.385, 0.195), (0.175, 0.515, 0.19), (0.24, 0.6, 0.22), (0.275, 0.64, 0.245)]
#            hip, knee, ankle, the foot's place and turn
LEGS = {1: [(0.105, 0.02, 0.475), (0.236, -0.055, 0.315), (0.212, 0.055, 0.15), (0.226, 0.03, 20)],
        -1: [(-0.105, 0.0, 0.475), (-0.24, -0.12, 0.31), (-0.232, -0.01, 0.15), (-0.246, -0.035, -20)]}
#            shoulder, elbow, wrist, claw's middle and point, the fin's point
ARMS = {1: [(0.155, 0.005, 0.745), (0.262, -0.01, 0.605), (0.398, 0.045, 0.655), (0.462, 0.052, 0.612), (0.482, 0.045, 0.5), (0.36, 0.06, 0.205)],
        -1: [(-0.155, 0.005, 0.745), (-0.262, 0.015, 0.61), (-0.4, -0.14, 0.655), (-0.455, -0.205, 0.61), (-0.462, -0.225, 0.5), (-0.385, 0.03, 0.215)]}


def add_body(b):
    A = lambda n, s, c=NAVY, bone="body", **kw: b.add(n, s, c, bone, **kw)
    A("chest", ell((0, -0.005, 0.7), (0.142, 0.096, 0.1), rot=(8, 0, 0)))
    A("waist", tube([(0, 0.0, 0.42), (0, 0.0, 0.52), (0, -0.002, 0.6), (0, -0.004, 0.68)], [0.128, 0.088, 0.09, 0.115], seg=28))
    A("hips", ell((0, 0.02, 0.415), (0.142, 0.13, 0.115)))
    A("neck", tube([(0, 0.01, 0.73), (0, -0.01, 0.83), (0, -0.045, 0.93)], [0.102, 0.08, 0.077], seg=24), bone="head")
    A("yoke", ell((0.118, 0.008, 0.752), (0.075, 0.062, 0.055), rot=(0, 22, 0)), mirror=True)
    A("tail", tube(TAIL, [0.135, 0.123, 0.094, 0.063, 0.036, 0.022], seg=24), bone="tail")
    for s, (H, K, N, (x, y, w)) in LEGS.items():
        t = "R" if s > 0 else "L"; H, K, N = np.array(H), np.array(K), np.array(N); q = math.radians(w); d = np.array([math.sin(q), -math.cos(q), 0]); o = np.array([x, y, 0])
        A("thigh" + t, tube([H, (H + K) / 2 + (0.018 * s, 0.0, 0.015), K], [0.118, 0.122, 0.079], seg=24), bone="leg" + t)
        A("shin" + t, tube([K, K * 0.45 + N * 0.55 + (0, 0.006, 0), N, o + (0, 0, 0.06)], [0.076, 0.06, 0.044, 0.05], seg=20), bone="leg" + t)
        V, F = ell((0, 0, 0), (0.072, 0.098, 0.047)); V[:, 2] = np.maximum(V[:, 2], -0.038); m = np.array([[math.cos(q), math.sin(q), 0], [-math.sin(q), math.cos(q), 0], [0, 0, 1]])
        A("foot" + t, (V @ m + o + d * 0.055 + (0, 0, 0.04), F), bone="leg" + t)


TRUNK = ["chest", "waist", "hips", "neck", "yoke"]


def paint_body(b):
    yc = lambda z: np.interp(z, [0.4, 0.6, 0.74, 0.83, 0.93], [0.0, 0.0, 0.0, -0.01, -0.045])
    ang = lambda P: np.arctan2(P[:, 0], -(P[:, 1] - yc(P[:, 2])))
    b.paint(lambda P: 0.5 * smoothstep(0.02, 0.12, P[:, 1] - 0.3 * np.clip(P[:, 2] - 0.5, 0, 1)), NAVYDK)
    b.paint(lambda P: 0.5 * inside(P[:, 2] - 0.24, 0.08), NAVYDK, on=["tail", "hips"])
    b.paint(lambda P: 0.55 * np.exp(-((np.abs(P[:, 0]) - 0.21) / 0.07) ** 2 - ((P[:, 2] - 0.4) / 0.09) ** 2) * (P[:, 1] < -0.03), NAVYLT, on=["thigh"])
    # the throat's red: narrow at the waist, spread at the breast to a point in each armpit, all the front of the neck
    reach = lambda z: np.interp(z, [0.5, 0.56, 0.62, 0.665, 0.7, 0.735, 0.78, 0.84, 0.95], [0.98, 0.98, 1.05, 1.62, 1.5, 1.2, 0.95, 0.88, 0.95])
    red = lambda P: inside((np.abs(ang(P)) - reach(P[:, 2])) * 0.1, 0.0065) * inside(0.5 - P[:, 2], 0.004) * inside(P[:, 2] - 0.965, 0.004)
    b.paint(red, RED, on=TRUNK); b.paint(lambda P: 0.4 * red(P) * (smoothstep(0.85, 0.92, P[:, 2]) + 0.7 * smoothstep(0.62, 0.54, P[:, 2])), REDDK, on=TRUNK)


SHIELD = [(-0.077, 0.47), (-0.0715, 0.503), (-0.056, 0.532), (-0.03, 0.547), (0, 0.552), (0.03, 0.547), (0.056, 0.532), (0.0715, 0.503), (0.077, 0.47), (0.04, 0.44), (0, 0.405), (-0.04, 0.44)]


def add_shield(b, tree):
    at = cast_on(tree, (0, -1, 0.0)); s = cutout(at, SHIELD, 0.0035, 0.008, 0.02); z = s[0][:, 2]
    b.add("shield", s, None, "body", tint=ramp((z - 0.41) / 0.14, [(0, YELLOWDK), (0.4, YELLOW), (1, "#F8D436")]), fuse=False, surface="scales")
    P = [np.array(at(np.array([x]), np.array([y]), 0.0005)[0]) for x, y in [(-0.083, 0.44), (-0.056, 0.42), (-0.028, 0.396), (0, 0.37), (0.028, 0.396), (0.056, 0.42), (0.083, 0.44)]]
    b.add("vee", outward(tube(P, [0.001, 0.0044, 0.0044, 0.0044, 0.0044, 0.0044, 0.001], seg=6, per=2)), LINE, "body", fuse=False)


# ---- the head in its own measures: y back, z up about HC ---------------------------------------------------------------------
UPPER = [(-0.232, 0.014, -0.076, -0.058, -0.036, 2.0), (-0.218, 0.042, -0.07, -0.035, 0.03, 2.3), (-0.185, 0.06, -0.052, -0.012, 0.072, 2.4), (-0.12, 0.077, -0.04, 0.0, 0.086, 2.4), (-0.04, 0.09, -0.044, 0.005, 0.085, 2.3), (0.03, 0.09, -0.075, 0.0, 0.074, 2.1), (0.085, 0.05, -0.05, 0.0, 0.045, 2.0)]
JAW = [(-0.19, 0.014, -0.008, 0.0, 0.01, 2.0), (-0.172, 0.04, -0.018, 0.0, 0.014, 2.3), (-0.11, 0.06, -0.026, 0.0, 0.016, 2.5), (-0.04, 0.07, -0.032, 0.0, 0.018, 2.4), (0.02, 0.062, -0.03, 0.0, 0.016, 2.2)]
HINGE = np.array([0, -0.02, -0.075])


def hang(V, deg=OPEN):
    """A place on the jaw, written shut and level from its hinge, let down."""
    V = np.array(V, float); a = math.radians(deg); y, z = V[..., 1], V[..., 2]
    return np.stack([V[..., 0], y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)], -1) + HINGE


def add_head(b):
    h = Place(b, HC, yaw=YAW, pitch=PITCH); loc = lambda P: (P - HC) @ h.M
    h.add("upper", loft(UPPER), NAVY)
    V, F = loft(JAW); h.add("lower", (hang(V), F), RED, bone="jaw")
    h.add("cheek", ell((0.062, -0.0, -0.045), (0.034, 0.06, 0.055)), NAVY, both=True)
    h.add("brow", tube([(0.052, -0.185, 0.022), (0.077, -0.125, 0.043), (0.092, -0.06, 0.055)], [0.011, 0.017, 0.015]), NAVY, both=True)
    h.add("stalk", tube([(0.05, -0.02, 0.05), (0.12, -0.005, 0.066), (0.19, 0.012, 0.062)], [0.056, 0.043, 0.036]), NAVY, both=True)
    lobe = np.array([(0.198, -0.1, 0.092), (0.206, -0.04, 0.078), (0.214, 0.04, 0.05), (0.218, 0.115, 0.012)])
    h.add("lobe", tube(lobe, [0.036, 0.056, 0.056, 0.034], seg=22, per=6), NAVY, both=True)
    b.paint(lambda P: 0.55 * smoothstep(0.03, 0.09, loc(P)[:, 2]), NAVYLT, on=["upper", "lobe", "stalk"])
    # the roof of the mouth, and the red kept off the head
    b.paint(lambda P: inside(loc(P)[:, 2] - np.interp(loc(P)[:, 1], [-0.2, -0.12, -0.03], [-0.045, -0.032, -0.034]), 0.004) * inside(np.abs(loc(P)[:, 0]) - np.interp(loc(P)[:, 1], [-0.21, -0.17, -0.1, 0], [0.018, 0.043, 0.06, 0.066]), 0.004) * (loc(P)[:, 1] < -0.02) * (loc(P)[:, 1] > -0.206), MOUTHDK, on=["upper"])
    # the gullet, the floor of the mouth and the tongue
    h.add("gullet", ell((0, -0.068, -0.082), (0.0585, 0.062, 0.05), rot=(18, 0, 0), sub=3), MOUTHDK, fuse=False, surface="skin")
    V, F = ell((0, -0.085, 0.0125), (0.052, 0.082, 0.007), sub=3); h.add("floor", outward((hang(V), F)), MOUTH, bone="jaw", fuse=False, surface="skin")
    V, F = ell((0, -0.085, 0.02), (0.034, 0.068, 0.0095), sub=3); h.add("tongue", outward((hang(V), F)), TONGUE, bone="jaw", fuse=False, surface="skin")
    def tooth(n, p, d, L, r, bone):
        p, d = np.array(p, float), unit(*d); sh, c = claw([p - d * 0.01, p + d * L * 0.5, p + d * L], r, seg=9); h.add(n, sh, None, bone=bone, tint=c, both=False, fuse=False, surface="shell")
    for s in (1, -1):
        for i, (y, x, L) in enumerate(((-0.198, 0.036, 0.034), (-0.152, 0.057, 0.04), (-0.108, 0.069, 0.034))):
            tooth(f"up{i}{s}", (x * s, y, np.interp(y, [-0.2, -0.12, -0.03], [-0.056, -0.04, -0.038])), (0.1 * s, -0.1, -1), L, 0.0115, "head")
        for i, (y, x, L) in enumerate(((-0.168, 0.027, 0.032), (-0.125, 0.047, 0.036), (-0.08, 0.056, 0.03))):
            p = hang((x * s, y, 0.008)); q = hang((x * s * 1.08, y, 0.1)); tooth(f"low{i}{s}", p, q - p, L, 0.0108, "jaw")
    return h, loc


def add_star(b, h, tree):
    """The star, bent over the brow's edge: one long arm down the snout, two aside, two back over the crown."""
    n = h.way((0, -0.62, 0.78)); at = cast_on(tree, n, up=tuple(h.way((0, 0.78, 0.62))), o=h.at((0, -0.185, 0.06)), far=0.2)
    O = [(0, -0.088), (0.0165, -0.026), (0.052, -0.022), (0.027, 0.008), (0.036, 0.05), (0, 0.029), (-0.036, 0.05), (-0.027, 0.008), (-0.052, -0.022), (-0.0165, -0.026)]
    s = cutout(at, O, 0.004, 0.009, 0.012); v = (s[0] - h.at((0, -0.185, 0.06))) @ h.way((0, 0.78, 0.62))
    b.add("star", s, None, "head", tint=ramp((v + 0.08) / 0.12, [(0, YELLOWDK), (0.5, "#F4BE18"), (1, YELLOW)]), fuse=False, surface="shell")


def add_lines(b, h, tree):
    for i, z in enumerate((0.8, 0.832, 0.864)):
        ringed(b, tree, f"neck{i}", (0, np.interp(z, [0.73, 0.83, 0.93], [0.01, -0.01, -0.045]), z), (0, -0.25, 1), 66, 262, 0.0033, "head", ref=(0, -1, 0), n=25)
    L = spline(TAIL, n=101)
    for i, j in enumerate((62, 69, 76)):
        ringed(b, tree, f"tail{i}", L[j], L[j + 2] - L[j - 2], -178, 178, 0.0036, "tail", n=31)
    for s, (H, K, N, (x, y, w)) in LEGS.items():
        for i, q in enumerate((0.12, 0.42, 0.72)):
            p = np.array(N) + (np.array((x, y, 0.06)) - N) * (q - 0.3); ringed(b, tree, f"shin{i}{s}", p, (0.05 * s, 0.25, 1), -178, 178, 0.0034, "legR" if s > 0 else "legL", ref=(0, 1, 0), n=25)
    for s in (1, -1):
        for i, y in enumerate((-0.035, 0.055)):
            ringed(b, tree, f"lobe{i}{s}", h.at((0.21 * s, y, 0.078 - 0.36 * (y + 0.04))), h.way((0.05 * s, 1, -0.4)), -120, 120, 0.0032, "head", ref=tuple(h.way((s, 0, 0.3))), n=21, far=0.1)


def add_fins(b, notch=True):
    ex = unit(0.6, 0.8, 0); o = np.array([0.0, 0.035, 0]); at = lambda r, z: o + ex * r + (0, 0, z)
    lead = [(0.0, 0.84), (0.05, 0.925), (0.13, 0.985), (0.25, 1.015), (0.395, 0.985)]
    lead = [at(*p) for p in lead]; S = spline(lead, n=9)
    trail = [at(0.085, 0.55), at(0.15, 0.625), at(0.2, 0.7), at(0.235, 0.755), at(0.26, 0.79), at(0.285, 0.83), at(0.31, 0.87), at(0.345, 0.92), at(0.395, 0.985)]
    if notch:
        trail = [at(0.085, 0.55), at(0.15, 0.625), at(0.205, 0.69), at(0.275, 0.752), at(0.205, 0.812), at(0.29, 0.832), at(0.31, 0.87), at(0.345, 0.92), at(0.395, 0.985)]
    (V, F), u, w = fin(S.tolist(), trail, 0.052, per=3); b.add("dorsal", (V, F), None, "body", tint=ramp(w, [(0, NAVYLT), (0.25, NAVY), (1, "#4F4972")]), fuse=False, surface="scales")
    # the shark's tail: a long lobe up, a shorter one down, both in the plane of the tail's own way
    p = np.array(TAIL[-1]); e = unit(0.62, 0.78, 0); k = lambda r, z: p + e * r + (0, 0, z)
    for n, A, B in (("up", [(-0.05, 0.004), (0.0, 0.07), (0.05, 0.16), (0.12, 0.25)], [(0.05, -0.004), (0.065, 0.05), (0.085, 0.13), (0.12, 0.25)]), ("low", [(-0.05, 0.0), (-0.015, -0.05), (0.03, -0.12), (0.095, -0.2)], [(0.055, 0.0), (0.055, -0.05), (0.066, -0.11), (0.095, -0.2)])):
        (V, F), u, w = fin(spline([k(*q) for q in A], n=7).tolist(), spline([k(*q) for q in B], n=7).tolist(), 0.044, per=2)
        b.add("fluke" + n, (V, F), None, "tail", tint=ramp(w, [(0, NAVYLT), (0.3, NAVY), (1, "#4F4972")]), fuse=False, surface="scales")


def add_claws(b, tree):
    for s, (H, K, N, (x, y, w)) in LEGS.items():
        t = "R" if s > 0 else "L"; q0 = math.radians(w); o = np.array([x, y, 0]) + np.array([math.sin(q0), -math.cos(q0), 0]) * 0.055
        for i, a in enumerate((-30, 0, 30)):
            q = math.radians(w + a); d = np.array([math.sin(q), -math.cos(q), 0]); p = o + d * (0.083 if a else 0.093)
            sh, c = claw([p + (0, 0, 0.04) - d * 0.02, p + d * 0.02 + (0, 0, 0.043), p + d * 0.055 + (0, 0, 0.03), p + d * 0.09 + (0, 0, 0.004)], 0.0225)
            b.add(f"toe{t}{i}", sh, None, "leg" + t, tint=c, fuse=False, surface="shell")
        for i, (f, v, L) in enumerate(((0.24, (0.35, -0.5, 0.8), 0.1), (0.62, (0.55, -0.45, 0.7), 0.105))):          # two spikes on the thigh
            c0 = np.array(H) + (np.array(K) - H) * f; d = unit(0.72 * s, -0.62, 0.42); r = tree.ray_cast(Vector(c0), Vector(d), 0.3)
            p = np.array(r[0]); v = over(unit(*v), s); sh, c = claw([p - d * 0.012 - v * 0.03, p + d * 0.004, p + v * L * 0.5 + d * 0.014, p + v * L], 0.0245); b.add(f"spike{t}{i}", sh, None, "leg" + t, tint=c, fuse=False, surface="shell")


def add_arms(b):
    for s, P in ARMS.items():
        t = "R" if s > 0 else "L"; S, E, W, C, D, T = [np.array(p, float) for p in P]; f = unit(*(W - E)); A = "arm" + t
        b.add("arm" + t, tube([S * (0.6, 1, 1), S, (S + E) / 2 + (0.008 * s, 0, 0.008), E], [0.05, 0.06, 0.047, 0.041], seg=18), NAVY, A)
        b.add("fore" + t, tube([E, (E + W) / 2, W], [0.043, 0.041, 0.036], seg=18), NAVY, A)
        sh, c = claw([W - f * 0.012 + (0, 0, 0.0), W + f * 0.042 + (0, 0, 0.008), C, D], 0.0385, flat=0.75, across=(0.4 * s, 1, 0)); b.add("claw" + t, sh, None, A, tint=c, fuse=False, surface="shell")
        dn = np.array([0, 0, -0.022]); X = W - f * 0.012 + dn; Y = E + f * 0.012 + dn
        lead = spline([X, X + (T - X) * 0.36 + f * 0.032, X + (T - X) * 0.72 + f * 0.026, T], n=9); trail = spline([Y, Y + (T - Y) * 0.4 + f * 0.012, Y + (T - Y) * 0.75 + f * 0.006, T + (0, 0, 0.002)], n=9)
        (V, F), u, w = fin(lead.tolist(), trail.tolist(), 0.036, per=2); b.add("scythe" + t, (V, F), None, A, tint=ramp(w * 0.6 + u * 0.4, [(0, NAVYLT), (0.3, NAVY), (1, "#4F4972")]), fuse=False, surface="scales")
        for i, q in enumerate((0.32, 0.68)):
            p = S + (E - S) * q + np.array([0.034 * s, -0.012, 0.022]); d = unit(0.62 * s, -0.12, 0.78); sh, c = claw([p - d * 0.02, p + d * 0.03, p + d * 0.082], 0.0235, seg=10); b.add(f"barb{t}{i}", sh, None, A, tint=c, fuse=False, surface="shell")


EYE = [(-1.0, -0.42), (-0.5, 0.2), (0.0, 0.6), (0.5, 0.92), (0.95, 1.0), (1.0, 0.45), (0.8, -0.2), (0.3, -0.7), (-0.4, -0.82)]


def look(u, v):
    c = np.tile(srgb(INK), (len(u), 1)); d = np.hypot((u + 0.05) / 0.52, (v - 0.02) / 0.72)
    c[d < 1] = srgb(IRIS); c[np.hypot((u + 0.06) / 0.17, (v - 0.06) / 0.5) < 1] = srgb("#0D0F16")
    return c


def garchomp(src, out, notch=True):
    k = Kit(src, coat="scales"); b = g.Bird(k)
    add_body(b); paint_body(b); h, loc = add_head(b); tree = b.skin(0.009, 4)
    add_shield(b, tree); add_star(b, h, tree); add_lines(b, h, tree); add_fins(b, notch); add_claws(b, tree)
    ob = follow(k, lambda: b.build(voxel=0.0093, smooth=4, band=0.006, wband=0.032), ("shield", "vee", "spike", "shin", "neck", "tail")); share(ob, "jaw", "head", 0.25)
    P = [h.at((0.075 * s, -0.128, 0.016)) for s in (1, -1)]; N = [h.way((0.88 * s, -0.55, 0.05)) for s in (1, -1)]
    eyes5(b, k.name, list(zip(P, N)), (0.045, 0.028), EYE, look, NAVY, INK, rim=INK, rimwide=1.14, cut=(0.14, 0.6), shut=0.95, lw=0.2)
    add_arms(b); ob = b.build(voxel=0.0086, smooth=4, band=0.006, wband=0.03, name="arms"); share(ob, "armR", "body", 0.75); share(ob, "armL", "body", 0.75)
    k.export(out)


if __name__ == "__main__":
    garchomp(*args())
