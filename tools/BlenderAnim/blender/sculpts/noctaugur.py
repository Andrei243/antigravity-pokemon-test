# Noctaugur (No. 2164 of our own, grown from Noctowl) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/noctaugur.py -- <the export's Noctaugur.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2164-Noctaugur.jpg): Noctowl grown into the night itself: an indigo
# owl standing tall on two feathered legs and great clawed feet, its breast an open sky of blue and violet with stars
# in it under a ragged blue mantle; amber eyes in two pale discs, each ringed by two arcs of small gold marks, a third,
# closed eye drawn in gold on its brow, two long curling tufts that begin as an ivory line at the beak; folded wings
# barred in ivory and gold, and a short tail edged with gold.
# The kit that gives a feather a colour along its length, the vane and the way a row of points is laid on a body are
# Glacirune's (glacirune.py).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, sheet, srgb, inside, smoothstep, tri, unit, spline, on_ell, polygon, outward, sibling, args

g_ = sibling("glacirune")
Bird, vane, ramp, cast = g_.Bird, g_.vane, g_.ramp, g_.cast
lock = sibling("lancerow").lock
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

INDIGO, NIGHT, BLUE, LEGS, DISC = "#22274C", "#1B2042", "#34486F", "#2C3C60", "#33466C"
IVORY, GOLD, GOLD2, STAR = "#D6D4C0", "#EBC57E", "#BE9A5C", "#93A6D6"
FOOT, CLAW, BEAK, INK, AMBER = "#B7995E", "#23243A", "#2B3460", "#12142A", "#EE9F3C"

H, HR = np.array([0, -0.035, 0.862]), np.array([0.153, 0.146, 0.138])
EYE = H + (0.069, -0.125, -0.004)                                        # the +X eye's middle, before it is laid on the face
EN = unit(0.4, -0.91, 0.04)


def add_body(b):
    b.add("breast", ell((0, -0.005, 0.605), (0.176, 0.155, 0.175), rot=(14, 0, 0)), INDIGO, "body")
    b.add("trunk", ell((0, 0.045, 0.485), (0.166, 0.152, 0.205), rot=(24, 0, 0)), INDIGO, "body")
    b.add("rump", ell((0, 0.12, 0.375), (0.115, 0.115, 0.125), rot=(30, 0, 0)), INDIGO, "body")
    b.add("neck", tube([(0, 0.0, 0.68), (0, -0.01, 0.76), H + (0, 0.01, -0.01)], [0.142, 0.138, 0.137]), INDIGO, "head")
    b.add("head", ell(H, HR), INDIGO, "head")
    b.add("disc", ell(H + (0.074, -0.093, -0.012), (0.088, 0.034, 0.094), rot=(0, 0, 24)), DISC, "head", mirror=True)
    b.add("bridge", ell(H + (0, -0.122, -0.03), (0.034, 0.028, 0.05)), DISC, "head")
    b.add("tailroot", ell((0, 0.185, 0.33), (0.075, 0.07, 0.07)), NIGHT, "tail")
    # two feathered legs, thick to the ankle
    b.add("thigh", ell((0.088, 0.055, 0.3), (0.08, 0.1, 0.12), rot=(16, 0, 0)), LEGS, "leg{s}", mirror=True)
    b.add("shin", tube([(0.086, 0.05, 0.27), (0.092, 0.045, 0.185), (0.096, 0.02, 0.11), (0.098, 0.01, 0.075)], [0.08, 0.062, 0.05, 0.05]), LEGS, "leg{s}", mirror=True)
    # the sky in its breast: blue light in the middle, violet round it, dark at its edge
    th = lambda P: np.arctan2(P[:, 0], -(P[:, 1] - 0.02))
    belly = lambda P: inside(np.hypot(th(P) / 1.05, (P[:, 2] - 0.47) / 0.17) - 1, 0.18) * (P[:, 1] < 0.03)
    b.paint(lambda P: 0.9 * belly(P), "#2D3E70", on=["breast", "trunk", "rump"])
    b.paint(lambda P: 0.85 * belly(P) * np.clip(1.25 - np.hypot((th(P) - 0.42) / 0.42, (P[:, 2] - 0.4) / 0.075), 0, 1), "#563A86", on=["breast", "trunk", "rump"])
    b.paint(lambda P: 0.8 * belly(P) * np.clip(1.2 - np.hypot((th(P) + 0.5) / 0.4, (P[:, 2] - 0.53) / 0.07), 0, 1), "#4B3A84", on=["breast", "trunk", "rump"])
    b.paint(lambda P: 0.95 * belly(P) * np.clip(1.3 - np.hypot((th(P) + 0.06 + 1.6 * (P[:, 2] - 0.49)) / 0.42, (P[:, 2] - 0.485) / 0.075), 0, 1), "#3F86BC", on=["breast", "trunk", "rump"])
    # the discs' dark rims, the paler face within
    b.paint(lambda P: 0.8 * inside(np.abs(np.hypot((np.abs(P[:, 0]) - H[0] - 0.076) / 0.093, (P[:, 2] - H[2] + 0.012) / 0.099) - 1.0) - 0.06, 0.05) * (P[:, 1] < H[1] - 0.05) * (P[:, 2] > H[2] - 0.13), NIGHT, on=["disc", "head", "neck"])


def add_mantle(b, tree):
    """The hood's ragged hem in a point on the breast, and under it the blue mantle's, longer."""
    n = 0
    for z0, drop, L, w, count, span, colours, bone in ((0.6, 0.07, 0.115, 0.076, 9, 74, (BLUE, "#2E4067"), "body"), (0.635, 0.055, 0.115, 0.074, 9, 80, ("#3C527C", BLUE), "body"),
                                                       (0.69, 0.045, 0.1, 0.066, 8, 72, (INDIGO, NIGHT), "head"), (0.725, 0.035, 0.095, 0.064, 7, 72, (NIGHT, INDIGO), "head")):
        for i in range(count):
            a = -span + 2 * span * i / (count - 1)
            z = z0 + drop * (abs(a) / span) ** 1.2
            p, nr = cast(tree, a, z, 0.0)
            if p is None:
                continue
            d = unit(-a / span * 0.3, 0, -1.0); d = unit(*(d - nr * (nr @ d)))
            b.add(f"mantle{n}", lock(p - d * L * 0.25 + nr * 0.003, d + nr * 0.07, L * (1.15 - 0.3 * abs(a) / span), w, 0.026, up=nr, flick=0.08), colours[i % 2], bone, fuse=False)
            n += 1
    # the legs' feathers hang over the feet, and stand off behind the shins
    for i in range(8):
        q = 2 * math.pi * i / 8 + 0.2; o = np.array([math.sin(q), -math.cos(q), 0])
        b.add(f"cuff{i}", lock(np.array([0.098, 0.012, 0.115]) + o * 0.04, (o[0] * 0.28, o[1] * 0.28, -1), 0.085, 0.046, 0.026, up=o, flick=0.06), (LEGS, "#253356")[i % 2], "leg{s}", fuse=False, mirror=True)
    for i, (p, d, L) in enumerate((((0.096, 0.09, 0.2), (0.1, 0.5, -1), 0.09), ((0.102, 0.07, 0.15), (0.15, 0.45, -1), 0.08), ((0.075, 0.115, 0.25), (0.0, 0.5, -1), 0.1))):
        b.add(f"hock{i}", lock(p, d, L, 0.05, 0.03, up=(0, 1, 0.4), flick=0.08), LEGS, "leg{s}", fuse=False, mirror=True)


# ---- the folded wing: a shield from the shoulder down and back to its point, feathers laid on it in rows ---------------
AX, FORE = unit(0, 0.545, -0.838), unit(0, -0.838, -0.545)              # along it to its point; across it to its fore edge
LONG = 0.6
SH = np.array([0, -0.035, 0.7])


def shield(u, v, off=0.0):
    """The wing's surface: u from the shoulder to the point, v from its hind edge (-1) to its fore edge (1)."""
    w = np.interp(u, [0, 0.05, 0.14, 0.3, 0.45, 0.62, 0.8, 0.93, 1.0], [0.05, 0.085, 0.118, 0.138, 0.134, 0.112, 0.078, 0.044, 0.02])
    mid = np.interp(u, [0, 0.15, 0.35, 0.6, 1.0], [0.0, 0.004, 0.008, 0.0, -0.022])              # its middle line bows toward the fore edge
    x = np.interp(u, [0, 0.12, 0.3, 0.5, 0.75, 1.0], [0.143, 0.195, 0.222, 0.219, 0.198, 0.172])
    x = x - 0.062 * np.abs(v) ** 2.4 * np.interp(u, [0, 0.5, 1], [0.8, 1, 0.35]) + off
    return SH + AX * (u * LONG)[..., None] + FORE * (mid + v * w)[..., None] + np.array([1.0, 0, 0]) * x[..., None]


COUNT = [0]


def quill(b, v0, dv, u0, u1, off, colour, tip=0.3, nu=13, thick=0.009, rise=0.004):
    """A feather lying on the shield, its end rounded over the last tip of it; colour(u, s) by its place on the wing."""
    t = np.concatenate([np.linspace(0, 1 - tip, nu - 5, endpoint=False), 1 - tip * np.cos(np.linspace(0, math.pi / 2, 5)) * 0.999])
    wide = np.where(t < 1 - tip, 1.0, np.sqrt(np.clip(1 - ((t - 1 + tip) / tip) ** 2, 0, 1)) * 0.93 + 0.07)
    s = np.linspace(-1, 1, 5)
    U = u0 + (u1 - u0) * np.repeat(t[:, None], 5, 1); S = np.repeat(s[None], len(t), 0)
    for a, z, _ in colour.bars:                              # a pair of stations at each edge of a bar, so that it stays crisp
        for e in (a, z):
            if u0 < e < u1 - 0.004:
                t = np.concatenate([t, [(e - 0.0008 - u0) / (u1 - u0), (e + 0.0008 - u0) / (u1 - u0)]])
    t = np.sort(t); wide = np.where(t < 1 - tip, 1.0, np.sqrt(np.clip(1 - ((t - 1 + tip) / tip) ** 2, 0, 1)) * 0.93 + 0.07)
    U = u0 + (u1 - u0) * np.repeat(t[:, None], 5, 1); S = np.repeat(s[None], len(t), 0)
    P = shield(U, v0 + S * dv * wide[:, None], off + rise * t[:, None] - 0.0035 * S ** 2)
    V, F = sheet(lambda u, v: P, len(t), 5, thick)
    C = colour(U.ravel(), S.ravel())
    b.add(f"quill{COUNT[0]}", outward((V, F)), None, "wing{s}", tint=np.vstack([C, C]), fuse=False, mirror=True)
    COUNT[0] += 1


def barred(base, bars, shade=0.12):
    """A feather's colours: base, crossed by bars (from u, to u, colour), one side of its shaft a little darker."""
    def f(u, s):
        c = np.tile(srgb(base), (len(u), 1)) * (1 - shade * (s > 0.2) + 0.1 * (np.abs(s) < 0.1))[:, None]
        for a, z, col in bars:
            c[(u > a) & (u < z)] = srgb(col)
        return c
    f.bars = bars
    return f


def add_wings(b):
    # the hand's long feathers, crossed by gold, ivory and gold
    m = 9
    for i in range(m):
        v = -0.9 + 1.8 * i / (m - 1)
        e = 1.0 - 0.34 * ((v + 0.9) / 1.8) ** 1.5
        quill(b, v, 0.165, 0.34, e, 0.002 + 0.0015 * (i % 2), barred(("#232A54", "#1C2246")[i % 2], ((0.655, 0.675, GOLD2), (0.735, 0.765, IVORY), (0.84, 0.862, GOLD2))), tip=0.2, nu=15)
    m = 8
    for i in range(m):
        v = -0.88 + 1.76 * i / (m - 1)
        quill(b, v, 0.18, 0.26, 0.605 - 0.03 * v, 0.0085 + 0.0015 * (i % 2), barred(("#2C355F", "#252D55")[i % 2], ((0.5, 0.518, GOLD), (0.518, 0.7, IVORY)), shade=0.08), tip=0.2, nu=13)
    m = 7
    for i in range(m):
        v = -0.86 + 1.72 * i / (m - 1)
        quill(b, v, 0.2, 0.14, 0.455 - 0.02 * v, 0.015 + 0.0015 * (i % 2), barred(("#33406B", "#2B365F")[i % 2], ((0.325, 0.37, IVORY),)), tip=0.24, nu=13)
    # the shoulder: smooth, crossed by a thin bar of each
    nu, nv = 17, 33
    row = np.sort(np.concatenate([0.004 + np.linspace(0, 1, 9) ** 1.2 * 0.316] + [[m + d for d in (-0.0103, -0.0087, 0.0087, 0.0103)] for m in (0.165, 0.238)]))
    u, v = np.meshgrid(row, np.linspace(-1, 1, nv), indexing="ij")
    P = shield(u, v * 1.02, 0.0215 - 0.008 * (u / 0.32) ** 3)
    V, F = sheet(lambda a, c: P, nu, nv, 0.014)
    C = np.tile(srgb(NIGHT), (nu * nv, 1)); uu, vv = u.ravel(), v.ravel()
    C[(np.abs(uu - 0.165) < 0.0095) & (vv < 0.5)] = srgb(IVORY)
    C[(np.abs(uu - 0.238) < 0.0095) & (vv < 0.72) & (vv > -0.95)] = srgb(GOLD)
    b.add("shoulder", outward((V, F)), None, "wing{s}", tint=np.vstack([C, C]), fuse=False, mirror=True)
    # what fills the wing behind its feathers
    b.add("wingcore", ell(SH + AX * 0.2 + np.array([0.154, 0, 0]), (0.046, 0.115, 0.165), rot=(33, 0, 0)), NIGHT, "wing{s}", mirror=True)
    for i, (a, c, r) in enumerate(((0.075, -0.3, 0.0065), (0.11, 0.45, 0.0075), (0.13, -0.7, 0.006), (0.2, 0.75, 0.0065), (0.205, -0.15, 0.006), (0.285, 0.2, 0.0065), (0.42, -0.4, 0.0055), (0.4, 0.55, 0.0055))):
        p = shield(np.array(a), np.array(c), 0.0245 - 0.002 * (a > 0.3))
        b.add(f"wingstar{i}", outward(ell(p, (0.004, r, r), sub=2)), STAR, "wing{s}", fuse=False, mirror=True)


def add_tail(b):
    d0, e = unit(0.16, 0.62, -0.78), unit(1, -0.12, 0.12)
    for i in range(7):
        q = math.radians(-33 + 11 * i); d = unit(*(d0 * math.cos(q) + e * math.sin(q)))
        o = np.array([0.005, 0.175, 0.345]); L = 0.33 - 0.012 * abs(i - 3)
        t = np.unique(np.concatenate([np.linspace(0, 0.85, 12), [0.5635, 0.5665, 0.6435, 0.6465, 0.8835, 0.8865, 0.9, 0.94, 0.975, 1.0]]))
        w = 0.041 * np.interp(t, [0, 0.4, 0.8, 0.9, 0.96, 1], [0.6, 0.85, 1, 0.92, 0.66, 0.12])
        shp, f, g, s = vane([o + d * L * x + np.array([0, 0.0, 0.03]) * x * x + np.array([0, 0.004, 0]) * (i % 2) for x in t], w, w, (0.1, 0.78, 0.62), 0.016)
        C = np.tile(srgb(("#1D2450", "#253066")[i % 2]), (len(f), 1)) * (1 - 0.12 * (g > 0.5))[:, None]
        C[(f > 0.565) & (f < 0.645)] = srgb(GOLD2); C[f > 0.885] = srgb(GOLD2)
        b.add(f"tail{i}", shp, None, "tail", tint=C, fuse=False)


def add_feet(b):
    A = np.array([0.098, 0.0, 0.05])
    b.add("ankle", outward(tube([A + (0, 0.008, 0.05), A, A - (0, 0.012, 0.012)], [0.032, 0.034, 0.03], seg=12)), FOOT, "leg{s}", fuse=False, mirror=True, surface="scales")
    for i, (a, L) in enumerate(((-34, 0.095), (-2, 0.108), (32, 0.095), (176, 0.06))):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0])
        P = [A + d * 0.01 - (0, 0, 0.012), A + d * (0.01 + L * 0.5) - (0, 0, 0.014), A + d * (0.01 + L) - (0, 0, 0.0235)]
        b.add(f"toe{i}", outward(tube(P, [0.029, 0.0265, 0.0235], seg=12, per=4)), FOOT, "leg{s}", fuse=False, mirror=True, surface="scales")
        for j, f in enumerate((0.45, 0.72, 0.98)[:2 if i == 3 else 3]):                  # the scutes across each toe
            p = A + d * (0.01 + L * f) - (0, 0, 0.0145 + 0.007 * f)
            s = np.array([-d[1], d[0], 0])
            b.add(f"scute{i}{j}", outward(tube([p + s * x + (0, 0, z) for x, z in ((-0.02, 0.013), (0, 0.0265), (0.02, 0.013))], [0.005, 0.0075, 0.005], seg=6, per=3)), "#D3B676", "leg{s}", fuse=False, mirror=True, surface="scales")
        c = P[2] + d * 0.016 + (0, 0, 0.004)
        b.add(f"claw{i}", outward(tube([c, c + d * 0.026 + (0, 0, 0.002), c + d * 0.048 - (0, 0, 0.026)], [0.0165, 0.0125, 0.002], seg=8, per=4)), CLAW, "leg{s}", fuse=False, mirror=True, surface="shell")


def add_face(b):
    # the beak: short, dark, hooked, out of a tuft of paler feathers
    P = [H + p for p in ((0, -0.128, 0.0), (0, -0.166, -0.016), (0, -0.182, -0.052), (0, -0.168, -0.09))]
    V, F = tube(P, [0.024, 0.0255, 0.0185, 0.002], seg=14, per=5)
    L = spline(P, per=8); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1) / (len(L) - 1)
    b.add("beak", outward((V * (0.95, 1, 1), F)), None, "head", tint=ramp(j, [(0, "#48568A"), (0.5, BEAK), (1, "#161A36")]), fuse=False, surface="shell")
    for i, (x, z, dx, L) in enumerate(((0.02, -0.03, 0.35, 0.062), (0.03, -0.018, 0.75, 0.062), (0.014, 0.012, 0.25, 0.05))):
        b.add(f"beard{i}", lock(H + (x, -0.142 + 0.2 * x, z), (dx, -0.12, -1), L, 0.034, 0.02, up=(0.2, -1, 0), flick=0.05), ("#4E648F", "#40557F")[i % 2], "head", fuse=False, mirror=True)
    # the tufts: an ivory line from the beak over the eye, opening into a long barred plume whose point curls over
    P = [H + p for p in ((0.016, -0.166, -0.006), (0.044, -0.158, 0.036), (0.08, -0.132, 0.076), (0.12, -0.092, 0.122), (0.168, -0.055, 0.168), (0.218, -0.028, 0.205), (0.262, -0.01, 0.216), (0.298, 0.0, 0.196))]
    line = spline(P, n=33); t = np.linspace(0, 1, 33)
    lo = 0.045 * np.interp(t, [0, 0.12, 0.3, 0.5, 0.7, 0.88, 1], [0.12, 0.22, 0.3, 0.52, 0.44, 0.2, 0.02])
    hi = 0.045 * np.interp(t, [0, 0.12, 0.3, 0.45, 0.62, 0.8, 0.92, 1], [0.12, 0.24, 0.5, 1.0, 0.9, 0.44, 0.2, 0.02])
    shp, f, g, s = vane(line, hi, lo, (0.12, -0.9, 0.42), 0.024)
    def plume(f, g):
        C = ramp(f, [(0, "#43568A"), (0.45, "#3C4E80"), (0.75, "#2D3866"), (1, "#141830")])
        low = g > 0.5
        C[low & (f < 0.62)] = srgb(IVORY); C[(g == 0) & (f < 0.3)] = srgb(IVORY)
        return C
    # (whichever edge came out lowest is the ivory one)
    z = shp[0][:, 2]; m = (f > 0.4) & (f < 0.5)
    sign = 1 if z[m & (g > 0.5)].mean() < z[m & (g < -0.5)].mean() else -1
    b.add("tuft", shp, None, "head", tint=plume(f, g * sign), fuse=False, mirror=True)
    for i, (at, L, w, up) in enumerate(((11, 0.1, 0.044, 0.75), (15, 0.125, 0.046, 0.55), (20, 0.11, 0.036, 0.4), (17, 0.085, 0.034, -0.35), (22, 0.07, 0.026, -0.3))):
        T = unit(*(line[at + 1] - line[at - 1])); o = unit(*np.cross((0.12, -0.9, 0.42), T)); o = o if o[2] > 0 else -o
        b.add(f"barb{i}", lock(line[at] + (0, 0.004, 0), T + o * up, L, w, 0.02, up=(0.12, -0.9, 0.42), flick=0.02), ("#38497A", "#2F3D6B")[i % 2], "head", fuse=False, mirror=True)
    for i, (at, side) in enumerate(((13, 0.45), (17, 0.5), (21, 0.4))):                                  # gold strokes along it
        T = unit(*(line[at + 1] - line[at - 1])); o = unit(*np.cross((0.12, -0.9, 0.42), T)); o = o if o[2] > 0 else -o
        c = line[at] + o * hi[at] * side + unit(0.12, -0.9, 0.42) * 0.0125
        b.add(f"stroke{i}", outward(tube([c - T * 0.018, c, c + T * 0.018 + o * 0.006], [0.002, 0.0042, 0.002], seg=6, per=3)), GOLD, "head", fuse=False, mirror=True)


def add_marks(b):
    k = b.k
    # the rings of gold round each eye, two arcs open toward the beak
    x = unit(*np.cross((0, 0, 1.0), EN)); y = np.cross(EN, x)
    for R, count, a0, a1, r0, r1 in ((0.0555, 11, -118, 62, 0.0062, 0.0062), (0.0765, 12, -112, 68, 0.0098, 0.0076)):
        for i in range(count):
            a = math.radians(a0 + (a1 - a0) * i / (count - 1)); r = r0 + (r1 - r0) * i / (count - 1)
            p = EYE + (x * math.cos(a) + y * math.sin(a)) * R * np.array([1, 1, 1.04])
            up = x * math.cos(a) + y * math.sin(a)
            k.decal(p, EN, (r * 0.82, r * 1.12), GOLD, up=up, eps=0.005, rings=4, segs=18, mirror=True)
    # the third eye, closed, on its brow, with its rays
    c, n = on_ell(H, HR, (0, -0.8, 0.62))
    up = unit(*(np.array([0, 0, 1.0]) - n * n[2])); s = np.cross(up, n)
    AL = [(u, 0.95 * (1 - abs(u) ** 1.7)) for u in np.linspace(-1, 1, 15)] + [(u, -0.72 * (1 - abs(u) ** 1.7)) for u in np.linspace(1, -1, 15)[1:-1]]
    k.decal(c, n, (0.054, 0.03), GOLD, up=up, eps=0.0045, outline=polygon(AL), rings=8, segs=96)
    def lid(u, v):                                                                       # the lid drawn down over it, a dark line where it meets the lower one
        C = np.tile(srgb("#D3CFB6"), (len(u), 1))
        C[v < -0.12 - 0.62 * (1 - np.abs(u) ** 1.8)] = srgb(GOLD2)
        C[np.abs(v + 0.12 + 0.62 * (1 - np.abs(u) ** 1.8)) < 0.2] = srgb(NIGHT)
        return C
    k.decal(c, n, (0.044, 0.0225), lid, up=up, eps=0.0058, outline=polygon(AL), rings=20, segs=96)
    for i, (a, d, L) in enumerate(((90, 0.047, 0.0125), (52, 0.05, 0.009), (128, 0.05, 0.009), (24, 0.056, 0.0075), (156, 0.056, 0.0075), (-90, 0.041, 0.0115), (-48, 0.046, 0.0085), (-132, 0.046, 0.0085))):
        q = math.radians(a); o = s * math.cos(q) + up * math.sin(q)
        k.decal(c + o * d, n, (0.0055, L), GOLD, up=o, eps=0.0045, rings=4, segs=20)
    # stars over the hood and the back, and brighter ones in the breast
    rs = np.random.RandomState(2164)
    for i in range(46):
        z = rs.uniform(0.4, 0.98); a = 180 + rs.uniform(-1, 1) * (85 if z > 0.76 else 36); q = math.radians(a)
        d = np.array([math.sin(q), -math.cos(q), 0]); r = rs.choice([0.0052, 0.0068, 0.0085], p=[0.45, 0.35, 0.2])
        k.decal(np.array([0, 0.03, z]) + d * 0.1, d + np.array([0, 0, 0.9 if z > 0.93 else 0.0]), (r, r), STAR, eps=0.0035, rings=2, segs=10)
    for a, z, r in ((-24, 0.5, 0.007), (-10, 0.43, 0.0085), (8, 0.52, 0.0065), (20, 0.455, 0.0095), (32, 0.51, 0.0065), (2, 0.385, 0.0065), (38, 0.42, 0.007), (-34, 0.44, 0.0065), (14, 0.405, 0.006), (-14, 0.545, 0.006)):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0])
        k.decal(np.array([0, 0.02, z]) + d * 0.1, d, (r, r), "#E9F2FF", eps=0.0035, rings=3, segs=14)


CUT = [(-0.98, 0.1), (-0.5, 0.42), (0.1, 0.72), (0.55, 0.88), (0.86, 0.6), (1.0, 0.1), (0.94, -0.36), (0.7, -0.74), (0.3, -0.96), (-0.15, -0.98), (-0.58, -0.8), (-0.87, -0.4)]


def look(u, v):
    r = np.hypot(u, v)
    c = ramp(np.clip(r, 0, 1), [(0, "#F7B94E"), (0.55, AMBER), (0.8, "#D97F2C"), (1, "#8A4A20")])

    low = np.hypot(u / 0.8, (v + 0.45) / 0.42) < 1
    c[low] = c[low] * 0.45 + srgb("#FFDD84") * 0.55
    c[np.hypot(u + 0.02, v - 0.05) < 0.5] = srgb("#171320")
    c[np.hypot((u + 0.24) / 0.2, (v - 0.27) / 0.2) < 1] = (1, 1, 1)
    return c


def noctaugur(src, out):
    k = Kit(src, coat="fur")
    b = Bird(k)
    add_body(b)
    tree = b.skin(0.0098)
    add_mantle(b, tree)
    add_wings(b)
    add_tail(b)
    add_feet(b)
    add_face(b)
    add_marks(b)
    b.build(voxel=0.0098, smooth=4, band=0.01, wband=0.05)
    E = [(steady(k, EYE * (s, 1, 1), EN * (s, 1, 1), reach=0.0026), EN * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0385, 0.0385), CUT, look, DISC, INK if state in ("Open", "Fierce") else "#D9C08A", rimwide=1.17, shut=1.0, line=0.17, rings=24, segs=72))
    k.export(out)


if __name__ == "__main__":
    noctaugur(*args())
