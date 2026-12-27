# Sawkendo (No. 2539 of our own, grown from Sawk) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/sawkendo.py -- <the export's Sawkendo.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2539-Sawkendo.jpg): Throjutsu's counterpart, taller and leaner: the
# karateka's blue head bald under a white band tied behind, a white gi with its sleeves torn off and navy lapels open on
# a bare breast, a black belt whose long ends stream aside, full navy trousers gathered at the ankle; and on both
# forearms, over dark wraps, great overlapping guards of skin gone hard as slate, down to the knuckles.
# Built with throjutsu.py's frame (strap, sash, ragged, foot, scowl with firm, its mouth, and its eyes).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, sheet, srgb, unit, outward, inside, boxy, spread, sibling, args

tj = sibling("throjutsu")
Bird, strap, sash, ragged, girdle = tj.Bird, tj.strap, tj.sash, tj.ragged, tj.girdle
tone = sibling("guillotyne").tone

BLUE, BLUE_LT, BLUE_DK, SHADE = "#3E80AB", "#569AC4", "#2A6690", "#0F3F62"
GI, GI_DK, NAVY, NAVY_LT = "#CCD0D3", "#A2A8B6", "#2C3F60", "#3B5479"
TROU, TROU_DK = "#38517A", "#263A5A"
BELT, BELT_LT, WRAP, WRAP_LT = "#211F1E", "#34312E", "#2A2625", "#403A36"
SLATE = ("#3F4A53", "#64717C", "#1F2F40")                    # hard skin: its tone, lit, in shade, bluer than the wraps (they part in the shiny)
NAIL, INK, WHITE = "#8CC0DE", "#0E1722", "#F5F6F2"

SC = 0.8255                                                   # his measures below, brought to the skeleton
H, HS = np.array([0.0, -0.05, 0.845]), 0.058                    # a small head on a long body
BZ = 0.514                                                    # the belt's height


def trunk(b):
    b.add("waist", ell((0, 0.004, 0.527), (0.104, 0.092, 0.104), deform=boxy(2.4)), GI, "body")
    b.add("chest", ell((0, 0.004, 0.645), (0.136, 0.101, 0.106), deform=boxy(2.3)), GI, "body")
    b.add("back", ell((0, 0.036, 0.663), (0.133, 0.077, 0.1)), GI, "body")
    b.add("yoke", ell((0, 0.034, 0.735), (0.092, 0.06, 0.066)), GI, "body")
    b.add("shoulder", ell((0.108, 0.008, 0.707), (0.054, 0.066, 0.046), rot=(0, 12, 0)), GI, "body", mirror=True)
    b.add("hips", ell((0, 0.006, 0.413), (0.105, 0.092, 0.07)), TROU, "body")


def skirt_at(a, z, lift=0.0):
    """The jacket under the belt: a turns round it from straight ahead (0 to 1 is once round), z its height."""
    q = 2 * math.pi * np.asarray(a, float); g = np.clip(BZ + 0.02 - np.asarray(z, float), 0, 1)
    return np.stack([np.sin(q) * (0.104 + 0.24 * g + lift), 0.004 - np.cos(q) * (0.096 + 0.24 * g + lift), z + 0 * q], -1)


def add_legs(b):
    """Full trousers, blown out over the knee and gathered at the ankle; broad bare feet."""
    b.add("thigh", tube([(0.064, 0.006, 0.405), (0.102, -0.014, 0.296), (0.121, -0.012, 0.212), (0.126, 0.0, 0.144)], [0.071, 0.079, 0.081, 0.064]), TROU, "leg{s}", mirror=True)
    b.add("sag", ell((0.133, -0.018, 0.187), (0.073, 0.076, 0.058)), TROU, "leg{s}", mirror=True)
    b.add("cuff", tube([(0.127, 0.002, 0.14), (0.13, 0.004, 0.092)], [0.056, 0.052]), TROU_DK, "leg{s}", mirror=True)
    b.add("shin", tube([(0.13, 0.004, 0.1), (0.132, 0.004, 0.056)], [0.043, 0.042]), BLUE, "leg{s}", mirror=True)
    # the folds of the cloth, drawn as darker creases across the blown knee
    def crease(P, c, d, w, l):
        x = np.stack([np.abs(P[:, 0]) - c[0], P[:, 2] - c[1]], 1); d = np.array(d) / np.hypot(*d)
        t = x @ d; n = x @ np.array([-d[1], d[0]]) + 6 * t * t
        return inside(np.abs(n) - w * np.clip(1 - (t / l) ** 2, 0, 1), 0.004) * inside(np.abs(t) - l, 0.004)
    for c, d in (((0.082, 0.264), (1, 0.55)), ((0.138, 0.298), (1, 0.7)), ((0.11, 0.174), (1, 0.12)), ((0.08, 0.35), (1, 0.8))):
        b.paint(lambda P, c=c, d=d: 0.75 * crease(P, c, d, 0.0055, 0.045), TROU_DK, on=["thigh", "sag"])
    b.paint(lambda P: inside(P[:, 2] - 0.138, 0.004) * inside(0.093 - P[:, 2], 0.003), TROU_DK, on=["thigh", "sag", "cuff"])
    b.paint(lambda P: inside(P[:, 2] - 0.093, 0.003), BLUE, on=["cuff", "shin"])
    tj.foot(b, (0.138, -0.004, 0.0), 0.059, 16, BLUE, NAIL, toes=3)


E, W, C = np.array((0.2, 0.012, 0.547)), np.array((0.216, -0.024, 0.441)), np.array((0.218, -0.038, 0.391))


def add_arms(b):
    """Bare arms, wraps from the elbow to the wrist, a fist, and the guards."""
    b.add("delt", ell((0.162, 0.004, 0.687), (0.056, 0.066, 0.068), rot=(0, 20, 0)), BLUE, "arm{s}", mirror=True)
    b.add("upper", tube([(0.17, 0.006, 0.667), (0.188, 0.008, 0.607), E], [0.057, 0.0555, 0.043]), BLUE, "arm{s}", mirror=True)
    b.add("fore", tube([E, E * 0.5 + W * 0.5, W], [0.045, 0.053, 0.041]), WRAP, "arm{s}", mirror=True)
    d = unit(*(C - W)); o = unit(1, -0.12, 0.1); o = unit(*(o - d * (o @ d))); x = np.cross(d, o)     # x: toward the front
    x = x if x[1] < 0 else -x
    b.add("fist", ell(C, (0.043, 0.05, 0.041)), BLUE, "arm{s}", mirror=True)
    for i, t in enumerate((-0.78, -0.26, 0.26, 0.78)):                          # four fingers rolled in, across the front of the fist
        p = C + x * t * 0.046 + d * 0.026 - o * 0.012
        b.add(f"finger{i}", outward(tube([p + o * 0.022, p - o * 0.004 + d * 0.006, p - o * 0.026 - d * 0.004], [0.0145, 0.0155, 0.0135], seg=10, per=4)), BLUE if i % 2 else "#387DAC", "arm{s}", fuse=False, mirror=True)
    b.add("thumb", outward(tube([C + x * 0.044 - o * 0.006 - d * 0.016, C + x * 0.05 - o * 0.03 + d * 0.004, C + x * 0.018 - o * 0.047 + d * 0.014], [0.017, 0.0165, 0.0145], seg=10, per=4)), BLUE_LT, "arm{s}", fuse=False, mirror=True)
    # the wraps: slanting turns of dark cloth round the forearm
    ax = unit(*(W - E)); u0 = unit(*(o - ax * (o @ ax))); w0 = np.cross(ax, u0); Ln = np.linalg.norm(W - E)
    for i, t in enumerate((0.06, 0.24, 0.42, 0.6, 0.78, 0.95)):
        r = np.interp(t, [0, 0.5, 1], [0.047, 0.0545, 0.043]); c = E + ax * t * Ln; lean = 0.24 * (1 if i % 2 else -1)
        def ring(u, v, c=c, r=r, lean=lean):
            q = 2 * math.pi * u; rr = r + 0.0035 * np.sin(np.pi * v); a = np.cos(q)[..., None] * u0 + np.sin(q)[..., None] * w0
            return c + a * rr[..., None] + ax * ((v - 0.5) * 0.023 + lean * r * np.sin(q + 0.5))[..., None]
        b.add(f"wrap{i}", outward(sheet(ring, 37, 4, 0.006)), WRAP_LT if i % 2 else WRAP, "arm{s}", fuse=False, mirror=True, surface="cloth")
    # the guards: three broad plates one over another down the outer side, the first rising to a peak past the elbow, and
    # a fourth over the back of the hand that ends in knuckles of the same slate
    up = -ax; rs = np.random.RandomState(2539)
    def guard(name, t, half, r, high, lift, tip=0.0, sides=7):
        c = E + ax * t * Ln; P = []; j = rs.uniform(0.9, 1.1, sides)
        for i in range(sides):
            g = 2 * math.pi * (i + 0.25) / sides; u, v = math.cos(g) * j[i], math.sin(g) * j[i]
            if v > 0.5:
                v += tip * (1.0 if u < 0.2 else 0.45)
            for q, h in ((1.0, -0.014), (1.0, 0.012 + lift), (0.7, 0.026 + lift)):
                a = u * q * half; n = u0 * math.cos(a) + w0 * math.sin(a); P.append(c + n * (r + h) + up * v * q * high)
        V, F = hull(P, 8.0); b.add(name, (V, F), None, "arm{s}", tint=tone(V, F, SLATE), fuse=False, mirror=True, surface="shell")
    guard("guardC", 0.98, 1.2, 0.044, 0.034, 0.0)
    guard("guardB", 0.58, 1.22, 0.052, 0.038, 0.006)
    guard("guardA", 0.1, 1.15, 0.05, 0.045, 0.014, tip=0.75)
    P = [C + n * r_ + d * z for n, r_, z in ((unit(*(o + x * 1.1)), 0.059, -0.032), (unit(*(o - x * 1.1)), 0.059, -0.032), (o, 0.062, -0.036), (o, 0.069, 0.004), (unit(*(o + x * 1.2)), 0.064, 0.01), (unit(*(o - x * 1.2)), 0.064, 0.01), (o, 0.056, 0.028))] + [C + o * 0.02 + x * t - d * 0.02 for t in (0.03, -0.03)]
    V, F = hull(P, 7.0); b.add("guardD", (V, F), None, "arm{s}", tint=tone(V, F, SLATE), fuse=False, mirror=True, surface="shell")

    for i, t in enumerate((-0.8, -0.27, 0.27, 0.8)):
        p = C + x * t * 0.05 + d * (0.03 - 0.006 * abs(t)) + o * (0.046 - 0.01 * t * t)
        V, F = hull(p + spread(16, 0.4 * i) * 0.0185, 12.0); b.add(f"knuckle{i}", (V, F), None, "arm{s}", tint=tone(V, F, SLATE), fuse=False, mirror=True, surface="shell")


def add_head(b):
    s = HS; P = lambda x, y, z: H + np.array([x, y, z]) * s
    b.add("neck", tube([(0, 0.014, 0.7), (0, -0.002, 0.755), (0, -0.026, 0.813)], [0.068, 0.06, 0.05]), BLUE, "head")
    b.add("crown", ell(P(0, 0.06, 0.36), (0.97 * s, 1.1 * s, 0.93 * s), deform=boxy(2.4)), BLUE, "head")
    tj.scowl(b, H, s, BLUE, BLUE_LT, SHADE, jaw=0.88)
    b.add("ear", ell(P(0.99, 0.12, -0.06), (0.13 * s, 0.23 * s, 0.32 * s), rot=(-15, 0, 20), sub=3), BLUE_LT, "head", mirror=True)


def add_band(b, tree):
    """The white band round the brow, its knot behind the +X temple and two ends blown aside."""
    s = HS; P = lambda x, y, z: H + np.array([x, y, z]) * s
    girdle(b, "band", tree, H[:2], H[2] + 0.66 * s, 0.033, "#DCDFEA", "#E6E9E6", bone="head", lift=0.007, sunk=0.03, edge=0.09, slope=0.012)
    K = P(0.62, 0.98, 0.6)
    b.add("bandknot", outward(ell(K, (0.017, 0.015, 0.019), sub=3)), "#ECEEEA", "head", fuse=False, surface="cloth")
    sash(b, "bandend0", [K, K + (0.03, 0.018, 0.004), K + (0.056, 0.022, -0.026), K + (0.062, 0.03, -0.07), K + (0.08, 0.036, -0.098)], [0.018, 0.026, 0.031, 0.034, 0.036], "#DCDFEA", "#ECEEEA", bone="head", face=(0.35, -0.9, 0.25), thick=0.011, edge=0.1, shut=False, twist=(0, 25, 10, -15, 0), torn=0.2)
    sash(b, "bandend1", [K, K + (-0.05, 0.03, -0.012), K + (-0.115, 0.028, -0.04), K + (-0.165, 0.012, -0.028), K + (-0.21, 0.004, -0.05)], [0.018, 0.026, 0.031, 0.034, 0.038], "#DCDFEA", "#ECEEEA", bone="head", face=(0.2, -0.9, 0.35), thick=0.011, edge=0.1, shut=False, twist=(0, 10, -20, 15, 0), torn=0.25)


def add_cloth(b, tree):
    for i, (a0, a1, sd) in enumerate(((-0.215, 0.215, 3), (0.245, 0.755, 8))):
        ragged(b, f"skirt{i}", lambda u, v: skirt_at(u, BZ + 0.022 - 0.146 * v), 5 + 2 * i, 0.09, [(0, GI), (0.75, GI), (1, GI_DK)], "body", seed=sd, nu=61, nv=7, thick=0.012, a=(a0, a1))
    # the navy lapels, from the belt up round the neck and down again to be tucked under
    L = [(-0.014, -0.2, 0.505), (-0.004, -0.2, 0.555), (0.026, -0.18, 0.63), (0.058, -0.14, 0.7), (0.078, -0.05, 0.767), (0.058, 0.05, 0.797), (0, 0.075, 0.803), (-0.058, 0.05, 0.797), (-0.078, -0.05, 0.767), (-0.06, -0.14, 0.7), (-0.034, -0.18, 0.63), (-0.012, -0.2, 0.571)]
    strap(b, "lapel", tree, L, 0.036, NAVY_LT, NAVY, edge=0.12, lift=0.0085)
    for i, (x0, x1) in enumerate(((-0.004, 0.026), (-0.016, -0.04))):
        b.add(f"lapelend{i}", outward(sheet(lambda u, v, x0=x0, x1=x1: skirt_at(np.arcsin(np.clip((x0 + (x1 - x0) * v + (u - 0.5) * 0.036) / 0.118, -1, 1)) / (2 * math.pi), BZ - 0.121 * v, 0.006 + 0.003 * (x1 < 0)), 5, 9, 0.012)), NAVY, "body", fuse=False, surface="cloth")
    def hole(u, v):
        q = math.radians(-35) + math.radians(250) * u; r = 0.071 + 0.01 * v
        return np.stack([0.122 + 0.01 + 0.038 * v + 0.022 * np.sin(q) * v, 0.006 - 0.98 * r * np.cos(q), 0.68 + 1.06 * r * np.sin(q) - 0.008 * v], -1)
    ragged(b, "armhole", hole, 7, 0.62, [(0, GI), (0.6, GI), (1, GI_DK)], "body", seed=4, nu=71, nv=5, thick=0.011, mirror=True)


def add_belt(b, tree):
    girdle(b, "belt", tree, (0, 0.004), BZ, 0.045, BELT_LT, BELT, lift=0.011, edge=0.1, least=lambda d: 1 / math.hypot(d[0] / 0.12, d[1] / 0.112))
    K = np.array([-0.006, -0.118, BZ]); w = 0.059; f = (0.12, -1, 0.1)
    b.add("knot", outward(ell(K + (0, 0.004, 0), (0.5 * w, 0.38 * w, 0.46 * w), sub=3)), BELT, "body", fuse=False, surface="cloth")
    sash(b, "folda", [K + np.array(q) * w for q in ((-0.62, 0.1, 0.42), (-0.3, -0.36, 0.3), (0.12, -0.46, 0.0), (0.42, -0.24, -0.4), (0.5, 0.1, -0.62))], [0.55 * w, 0.7 * w, 0.7 * w, 0.55 * w, 0.4 * w], BELT_LT, BELT, face=f, shut=False, n=16, edge=0.1)
    # the long ends: one blown aside across the -X thigh, one down past the +X knee
    sash(b, "end0", [K + (-0.012, -0.004, -0.014), K + (-0.042, -0.024, -0.11), K + (-0.088, -0.042, -0.22), K + (-0.155, -0.054, -0.31), K + (-0.195, -0.05, -0.412)], [0.03, 0.037, 0.041, 0.046, 0.05], BELT_LT, BELT, face=(0.1, -1, 0.25), thick=0.013, edge=0.1, shut=False, twist=(0, 0, 12, 20, 0), torn=0.35)
    sash(b, "end1", [K + (0.012, -0.004, -0.014), K + (0.04, -0.022, -0.1), K + (0.052, -0.038, -0.226), K + (0.058, -0.054, -0.336), K + (0.104, -0.07, -0.43)], [0.03, 0.037, 0.041, 0.046, 0.05], BELT_LT, BELT, face=(0.2, -1, 0.15), thick=0.013, edge=0.1, shut=False, twist=(0, 0, -8, 10, 0), torn=-0.35)


def sawkendo(src, out):
    k = Kit(src, coat="skin")
    b = Bird(k, SC)
    trunk(b); tree = b.skin(0.0084, 6); add_legs(b); add_head(b)
    # the bare breast: two slabs of muscle, the line between them and the belly's under them
    on = ["chest", "waist", "shoulder"]
    b.paint(lambda P: inside(np.abs(P[:, 0]) - np.interp(P[:, 2], [0.575, 0.655, 0.735], [0.01, 0.05, 0.082]), 0.004) * inside(0.573 - P[:, 2], 0.004) * (P[:, 1] < 0.0) * (P[:, 2] < 0.76), BLUE)
    b.paint(lambda P: 0.8 * inside(np.abs(P[:, 0]) - 0.0045, 0.005) * inside(P[:, 2] - 0.705, 0.01) * inside(0.579 - P[:, 2], 0.004) * (P[:, 1] < -0.05), BLUE_DK, on=on)
    b.paint(lambda P: 0.8 * inside(np.abs(P[:, 2] - 0.637 + 1.2 * (np.abs(P[:, 0]) - 0.022) ** 2 * 10) - 0.0045, 0.005) * inside(np.abs(P[:, 0]) - 0.034, 0.004) * (P[:, 1] < -0.05), BLUE_DK, on=on)
    head = b.skin(0.0074, 3)
    tj.firm(b, head, H, HS, "#122438", BLUE_DK, mouth=((-0.46, -0.74), (-0.36, -0.68), (-0.16, -0.645), (0.0, -0.64), (0.16, -0.645), (0.36, -0.68), (0.46, -0.74)), wide=0.048)
    add_band(b, head); add_cloth(b, tree); add_belt(b, tree)
    b.build(voxel=0.0074, smooth=3, band=0.007, wband=0.035)
    tj.brute_eyes(b, H * SC, HS * SC, WHITE, "#7F8B96", INK, "#36759F", big=1.1)
    add_arms(b)
    # where the wraps begin and end, crisp
    ax = unit(*(W - E)); al = lambda P: (P * (np.where(P[:, :1] > 0, 1, -1) * (1, 0, 0) + (0, 1, 1)) - E) @ ax
    b.paint(lambda P: inside(al(P) - 0.002, 0.003), BLUE, on=["upper", "fore", "delt"])
    b.paint(lambda P: inside(0.002 - al(P), 0.003) * inside(al(P) - 0.104, 0.003), WRAP, on=["upper", "fore"])
    b.build(voxel=0.0084, smooth=3, band=0.006, name="arms")
    k.export(out)


if __name__ == "__main__":
    sawkendo(*args())
