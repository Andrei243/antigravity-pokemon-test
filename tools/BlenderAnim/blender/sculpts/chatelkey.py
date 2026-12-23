# Chatelkey (No. 2707 of our own, grown from Klefki) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/chatelkey.py -- <the export's Chatelkey.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kalos/2707-Chatelkey.jpg): Klefki grown into the warden of a castle: its
# ring a great flat hoop of pewter worked in knots and bound with brass, its head a round vault with a brass door, three
# battlements along its top, lit eyes in brass lids and a keyhole for a mouth, two small wings of wrought bronze behind,
# ten keys of silver, copper and brass on the hoop, and at its foot the castle's own great key.
# Importable: key (a whole key hung from a place: its loop, collar, shaft and bit), bar and block.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, slab, srgb, unit, spline, frames, outward, sibling, args

g_ = sibling("glacirune"); Bird, ramp = g_.Bird, g_.ramp
cutout = sibling("totemsight").cutout
stroke = sibling("dryadeon").stroke
so = sibling("somnarna"); states = sibling("raitenko").states

PEWTER = ("#8F8A7F", "#625D55", "#3A3733"); STEEL = ("#B4B6B0", "#82847F", "#4C4D4D"); BRASS = ("#BFA268", "#8B733F", "#52421E")
COPPER = ("#A67658", "#744A35", "#432B20"); SILVER = ("#AEB0AE", "#767877", "#434546"); BRONZE = ("#97855F", "#665840", "#393023"); WING = ("#AE9C78", "#7D6C4D", "#4A3F2B")
RUST, INK, LIT, EDGE = "#8D7358", "#17151A", "#FFF6D8", "#FFD98A"
LIGHT = unit(-0.3, -0.62, 0.72)
O, RO, RI = np.array([0, 0.012, 0.467]), 0.153, 0.119                     # the hoop: its middle, its outer and inner edge
V0, VR = np.array([0, -0.004, 0.452]), 0.092                              # the vault's middle and its half width


def metal(V, F, tones, seed=0, soft=False, gain=1.0):
    """Metal in three tones by how each face (soft: each point) looks at the light."""
    V = np.asarray(V); N = np.zeros_like(V); C = np.zeros_like(V); stops = [(-1, tones[2]), (-0.35, tones[2]), (0.1, tones[1]), (0.5, tones[1]), (0.92, tones[0]), (1, tones[0])]
    for f in F:
        n = sum(np.cross(V[f[i]] - V[f[0]], V[f[i + 1]] - V[f[0]]) for i in range(1, len(f) - 1))
        if soft:
            N[f] += n
        else:
            C[f] = ramp(np.array([n @ LIGHT / max(np.linalg.norm(n), 1e-12)]), stops)
    if soft:
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); C = ramp(N @ LIGHT, stops)
    return np.clip(C * gain, 0, 1)


def put(b, name, shape, tones, bone, soft=False, surface="metal", **kw):
    V, F = shape; b.add(name, (V, F), None, bone, tint=metal(V, F, tones, soft=soft), fuse=False, surface=surface, **kw)


def bar(p, d, prof, seg=12):
    """A turned bar from p along d: prof is (radius, place along it)."""
    return lathe(p, d, [(0, prof[0][1]), *prof, (0, prof[-1][1])], seg=seg)


def block(outline, o, ex, ez, thick, bevel=0.0):
    return slab(outline, o, ex, ez, thick)


def loop_(c, a, e, R, r, seg=26, rseg=8, squash=1.0):
    """A ring of round wire in the plane of a and e."""
    P = [c + a * R * math.cos(t) + e * R * squash * math.sin(t) for t in np.linspace(0, 2 * math.pi, seg, endpoint=False)]
    from sculptkit import loop
    return loop(P, r, seg=rseg, per=1)


def key(b, name, p, d, L, tones, bone="body", bow=0.0, wire=0.0056, r=0.0062, bits=((0.0, 0.3, 1.0), (0.42, 0.62, 0.72), (0.74, 1.0, 1.0)), side=1, deep=0.026, front=(0, -1.0, 0), turn=62.0, lead=0.018):
    """
    A key hanging from p along d, L long: a ring through p that stands across the hoop (turned by turn degrees from the
    key's own plane), a collar, its shaft, and at its end a bit of teeth on one side (from, to and depth of each).
    """
    d = unit(*d); f = np.array(front, float); f = unit(*(f - d * (f @ d))); s = np.cross(f, d) * side; w = math.radians(turn); e = s * math.cos(w) + f * math.sin(w)
    R = 0.0215; c = p + d * (lead - R + 0.0)
    put(b, name + "ring", loop_(c, d, e, R, wire), tones, bone, soft=True)
    q = c + d * (R + 0.001)
    put(b, name + "neck", bar(q, d, [(r * 1.25, -0.004), (r * 1.9, 0.002), (r * 1.9, 0.008), (r * 1.1, 0.011), (r * 1.1, 0.014), (r * 1.6, 0.0165), (r * 1.6, 0.0215), (r, 0.024), (r, L), (r * 1.35, L + 0.001), (r * 1.35, L + 0.007), (r * 0.7, L + 0.010)], seg=10), tones, bone, soft=True)
    z = L - 0.04; h = 0.036
    P = [(0, 0)]
    for a, c_, g in bits:
        P += [(a * h, deep * 0.36), (a * h, deep * g), (c_ * h, deep * g), (c_ * h, deep * 0.36)]
    O_ = [P[0]] + P[1:] + [(h, 0)]; O_ = [q_ for i, q_ in enumerate(O_) if i == 0 or np.linalg.norm(np.subtract(q_, O_[i - 1])) > 1e-6]
    put(b, name + "bit", slab([(x, y + r * 0.3) for x, y in O_], q + d * z, d, s, r * 1.55), tones, bone)


def add_hoop(b):
    """The hoop: a flat band with a sunk face worked in a knot of two strands, bound in four places."""
    t = 0.0135; n = 96; prof = [(RI, -t), (RI, t), (RO, t), (RO, -t), (RO - 0.0055, -t - 0.0015), (RO - 0.0075, -t + 0.003), (RI + 0.0075, -t + 0.003), (RI + 0.0055, -t - 0.0015)]
    V, F = outward(lathe(O, (0, 1.0, 0), [*prof, prof[0]], seg=n)); C = metal(V, F, PEWTER, soft=False)
    r = np.hypot(V[:, 0] - O[0], V[:, 2] - O[2]); C[(V[:, 1] < O[1] - t + 0.004) & (r > RI + 0.007) & (r < RO - 0.007)] = srgb("#4A4640")
    b.add("hoop", (V, F), None, "body", tint=C, fuse=False, surface="metal")
    m = (RO + RI) / 2; A = 0.0062; k = 13
    for i in range(2):
        for a0, a1 in ((-82, -7), (-173, -98), (7, 78), (102, 173)):
            a = np.radians(np.linspace(a0, a1, 40)); ph = k * a * 2 + i * math.pi
            P = [O + np.array([(m + A * math.sin(p)) * math.cos(q), -t + 0.0015 - 0.0012 * math.cos(p * 1.0), (m + A * math.sin(p)) * math.sin(q)]) for p, q in zip(ph, a)]
            put(b, f"knot{i}{a0}", outward(tube(P, [0.0031] * 40, seg=6, per=1)), ("#9F998C", "#7C776C", "#514D46"), "body", soft=True)
    def binding(a, half, tones, trim, r=0.007):
        a = math.radians(a); d = np.array([math.cos(a), 0, math.sin(a)]); s = np.array([-math.sin(a), 0, math.cos(a)]); c = O + d * m
        g = (RO - RI) / 2 + 0.0055; h = t + 0.0065
        put(b, f"bind{a:.2f}", hull([c + d * x * g * q + s * z * half + np.array([0, y * h * p, 0]) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1) for q, p in ((1, 0.72), (0.8, 1))]), tones, "body")
        for z in (-1, 1):
            P = [c + s * z * half + d * x * (g + 0.001) + np.array([0, y * (h + 0.001), 0]) for x, y in ((-1, -0.7), (-0.8, -1), (0.8, -1), (1, -0.7), (1, 0.7), (0.8, 1), (-0.8, 1), (-1, 0.7))]
            from sculptkit import loop
            put(b, f"trim{a:.2f}{z}", loop(P, r * 0.72, seg=8, per=1), trim, "body", soft=True)
        return c + np.array([0, -h, 0]), d, s
    c, d, s = binding(90, 0.021, BRONZE, BRASS)
    star = [(math.cos(q) * R, math.sin(q) * R) for i in range(8) for q, R in ((math.pi / 4 * i, (0.0145, 0.0125)[i % 2]), (math.pi / 4 * (i + 0.5), 0.0058))]
    put(b, "star", slab(star, c, s, d, 0.004), BRASS, "body")
    for a in (0, 180):
        c, d, s = binding(a, 0.0125, PEWTER, PEWTER, r=0.0055); put(b, f"stud{a}", slab([(x * 0.0105, y * 0.0105) for x, y in ((1, 0), (0.28, 0.28), (0, 1), (-0.28, 0.28), (-1, 0), (-0.28, -0.28), (0, -1), (0.28, -0.28))], c, s, d, 0.004), SILVER, "body")


FACE = V0 + (0, -0.0665, 0)                                               # the door's middle, its face a shallow dome
def door(u, v, l):
    u, v = np.ravel(u), np.ravel(v); return FACE + np.stack([u, -0.012 * (1 - (u * u + v * v) / 0.062 ** 2) - np.ravel(np.broadcast_to(l, u.shape)), v], -1)


def add_vault(b):
    k, bone = b.k, "head"; d = np.array([0, -1.0, 0])
    k.add("core", ell(V0 + (0, 0.01, 0), (0.06, 0.03, 0.06)), "#5A5C5D", bone)
    # the drum: steel, a step and a groove round it
    prof = [(0.07, -0.06), (0.083, -0.056), (0.0895, -0.046), (0.0895, -0.014), (0.0865, -0.0115), (0.0865, -0.0075), (0.0925, -0.004), (0.0925, 0.036), (0.0895, 0.0415), (0.0865, 0.0435), (0.0855, 0.055), (0.079, 0.06), (0.03, 0.06)]
    V, F = bar(V0, d, prof, seg=48); C = metal(V, F, STEEL, soft=True)
    q = np.sin(41 * V[:, 0] + 19 * V[:, 1]) + np.sin(53 * V[:, 2] - 31 * V[:, 0] + 1.3) + np.sin(67 * V[:, 1] + 47 * V[:, 2]); w = np.clip((q - 0.9) / 0.5, 0, 1)[:, None] * 0.5
    b.add("drum", (V, F), None, bone, tint=C * (1 - w) + srgb(RUST) * w * 1.0, fuse=False, surface="metal")
    # the door's brass frame, its rivets, its hinges and lock
    put(b, "frame", lathe(V0, d, [(0.059, 0.055), (0.0795, 0.055), (0.0795, 0.0655), (0.076, 0.0715), (0.0655, 0.0725), (0.061, 0.0685), (0.059, 0.055)], seg=48), BRASS, bone, soft=True)
    for i in range(8):
        a = math.pi / 4 * (i + 0.5); p = V0 + (0.0705 * math.cos(a), -0.0718, 0.0705 * math.sin(a)); put(b, f"rivet{i}", outward(ell(p, (0.0042, 0.003, 0.0042), sub=1)), BRASS, bone, soft=True)
    for s in (1, -1):
        for z in ((0.02, -0.02) if s > 0 else (0.0,)):
            put(b, f"hinge{s}{z}", hull([V0 + (s * x, y, z + h) for x, y in ((0.07, -0.0745), (0.086, -0.068), (0.088, -0.05), (0.07, -0.05)) for h in ((-0.0095, 0.0095) if s > 0 else (-0.02, 0.02))]), BRASS, bone)
        put(b, f"knob{s}", bar(V0 + (s * 0.084, 0.012, 0.0), (s, 0, 0), [(0.0215, 0), (0.0215, 0.011), (0.0185, 0.0145), (0.0145, 0.0145), (0.0145, 0.021), (0.0115, 0.025)], seg=18), BRASS, bone, soft=True)
    # the door itself
    n = 40; U = [(0.0, 0.0)] + [(r * math.cos(t), r * math.sin(t)) for r in np.linspace(0.0125, 0.0625, 5) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]; U = np.array(U)
    P = door(U[:, 0], U[:, 1], 0.0); F = [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)] + [[1 + j * n + i, 1 + j * n + n + i, 1 + j * n + n + (i + 1) % n, 1 + j * n + (i + 1) % n] for j in range(4) for i in range(n)]
    m = len(P); F = F + [[m + q_ for q_ in f[::-1]] for f in F] + [[m - n + i, 2 * m - n + i, 2 * m - n + (i + 1) % n, m - n + (i + 1) % n] for i in range(n)]
    P2 = np.vstack([P, P + (0, 0.02, 0)]); q = np.sin(73 * U[:, 0] + 2) + np.sin(61 * U[:, 1] + 40 * U[:, 0]) + np.sin(-52 * U[:, 0] + 83 * U[:, 1]); w = np.clip((q - 1.0) / 0.6, 0, 1)[:, None] * 0.28
    lit = np.interp(U[:, 1] - 0.5 * U[:, 0], [-0.08, 0.08], [0.0, 1.0])[:, None]; C = srgb("#74766F") * (1 - lit) + srgb("#A9ABA2") * lit; C = C * (1 - w) + srgb(RUST) * w
    b.add("door", outward((P2, F)), None, bone, tint=np.vstack([C, C]), fuse=False, surface="metal")
    # its brass: a crest on the brow, two scrolls at the chin, the brows, and the keyhole
    crest = [(0, -0.002), (0.0075, 0.014), (0.0155, 0.022), (0.0245, 0.0245), (0.0305, 0.0305), (0.0225, 0.0325), (0.0155, 0.0295), (0.0195, 0.0365), (0.0115, 0.034), (0.0055, 0.03), (0, 0.0395)]
    crest = crest + [(-x, y) for x, y in crest[-2:0:-1]]
    at = lambda u, v, l: door(u, np.asarray(v) + 0.016, l)
    b.add("crest", cutout(at, crest, 0.0032, 0.007, 0.012), BRASS[1], bone, fuse=False, surface="metal")
    b.add("crestheart", cutout(at, [(0, 0.006), (0.0062, 0.0185), (0, 0.0315), (-0.0062, 0.0185)], 0.0048, 0.006, 0.012), BRASS[0], bone, fuse=False, surface="metal")
    for i, (L_, w_) in enumerate((([(0.0185, -0.0525), (0.0335, -0.043), (0.0435, -0.029), (0.0455, -0.015), (0.038, -0.0125), (0.0355, -0.0195), (0.0405, -0.0215)], 0.0036), ([(0.0335, -0.043), (0.0255, -0.0385), (0.0245, -0.0305), (0.031, -0.0295)], 0.003))):
        b.add(f"scroll{i}", cutout(door, stroke(L_, w_), 0.003, 0.006, 0.008), BRASS[1], bone, fuse=False, mirror=True, surface="metal")
    hole = [(0.0095 * math.cos(a), -0.0235 + 0.0095 * math.sin(a)) for a in np.radians(np.linspace(-58, 238, 16))] + [(-0.0088, -0.0465), (0.0088, -0.0465)]
    b.add("plate", cutout(door, [(x * 1.28, (y + 0.033) * 1.16 - 0.033) for x, y in hole], 0.0024, 0.006, 0.01), "#6D6F70", bone, fuse=False, surface="metal")
    b.add("keyhole", cutout(door, hole, 0.0038, 0.006, 0.01), INK, bone, fuse=False, surface="skin")
    # the battlements along its top
    for i, (a, w, h, r) in enumerate(((0, 0.0185, 0.034, 0.088), (35, 0.0145, 0.026, 0.086), (-35, 0.0145, 0.026, 0.086))):
        q = math.radians(a); u = np.array([math.sin(q), 0, math.cos(q)]); s = np.array([math.cos(q), 0, -math.sin(q)]); y = np.array([0, 1.0, 0]); c = V0 + u * r + (0, -0.05, 0)
        box = lambda c_, x0, x1, z0, z1, g: hull([c_ + s * x + u * z + y * v for x in (x0, x1) for z in (z0, z1) for v in (-g, g)])
        put(b, f"tower{i}", box(c, -w * 0.82, w * 0.82, -0.014, h * 0.68, w * 0.66), PEWTER, bone); put(b, f"towertop{i}", box(c, -w, w, h * 0.6, h * 0.82, w * 0.82), PEWTER, bone)
        for j in (-1, 0, 1):
            put(b, f"merlon{i}{j}", box(c, w * (j * 0.72 - 0.26), w * (j * 0.72 + 0.26), h * 0.8, h * 1.08, w * 0.82), PEWTER, bone)
        put(b, f"slit{i}", slab([(-w * 0.2, 0.0), (w * 0.2, 0.0), (w * 0.2, h * 0.3), (0, h * 0.44), (-w * 0.2, h * 0.3)], c + y * (-w * 0.66) , s, u, 0.003), ("#2B2826",) * 3, bone)
    for a in (18, -18):                                                  # the low wall between them
        q = math.radians(a); u = np.array([math.sin(q), 0, math.cos(q)]); s = np.array([math.cos(q), 0, -math.sin(q)]); c = V0 + u * 0.086 + (0, -0.05, 0)
        for j in (-0.5, 0.5):
            put(b, f"wall{a}{j}", hull([c + s * (x + j * 0.0125) + u * z + np.array([0, v, 0]) for x in (-0.0042, 0.0042) for z in (-0.01, 0.013) for v in (-0.007, 0.007)]), PEWTER, bone)
        put(b, f"walk{a}", hull([c + s * x + u * z + np.array([0, v, 0]) for x in (-0.011, 0.011) for z in (-0.01, 0.007) for v in (-0.007, 0.007)]), PEWTER, bone)
    # its back: a plate with four rivets and a keyhole of its own
    e = V0 + (0, 0.0605, 0)
    put(b, "back", bar(e - (0, 0.006, 0), (0, 1.0, 0), [(0.066, 0), (0.066, 0.0075), (0.063, 0.01)], seg=40), STEEL, bone, soft=True)
    for i in range(4):
        a = math.pi / 4 + math.pi / 2 * i; put(b, f"backrivet{i}", outward(ell(e + (0.047 * math.cos(a), 0.0045, 0.047 * math.sin(a)), (0.0058, 0.0034, 0.0058), sub=2)), STEEL, bone, soft=True)
    b.add("backhole", slab([(x, y + 0.033) for x, y in hole], e + (0, 0.0042, 0), (-1, 0, 0), (0, 0, 1), 0.003), INK, bone, fuse=False, surface="skin")


def add_wings(b):
    """Two small wings of wrought bronze: a frame, its veins and scrolls, open between them."""
    o = V0 + np.array([0.06, 0.066, 0.02]); ex, ez = unit(0.93, 0.34, 0.0), np.array([0, 0, 1.0]); n = np.cross(ex, ez)
    def fan(tag, P, veins, curls, z=0.0):
        L = spline([(*p, 0) for p in P], closed=True, n=56)[:, :2]; c = o + n * z
        T = lambda q, r, m: outward(tube([c + ex * x + ez * y for x, y in q], r, seg=6, per=m))
        from sculptkit import loop
        put(b, f"rim{tag}", loop([c + ex * x + ez * y for x, y in L], 0.0086, seg=8, per=1), WING, "head", soft=True, mirror=True)
        for i, q in enumerate(veins):
            put(b, f"vein{tag}{i}", T(q, np.linspace(0.0086, 0.0068, len(q)), 4), WING, "head", soft=True, mirror=True)
        for i, (x, y, r, a, turn) in enumerate(curls):
            t = np.linspace(0, 1, 18); an = math.radians(a) + turn * 2 * math.pi * 0.92 * t; rr = r * (1 - 0.6 * t)
            put(b, f"curl{tag}{i}", T([(x + rr[j] * math.cos(an[j]), y + rr[j] * math.sin(an[j])) for j in range(18)], np.linspace(0.0062, 0.0074, 18), 1), WING, "head", soft=True, mirror=True)
    fan("up", [(-0.012, -0.012), (0.035, 0.05), (0.095, 0.108), (0.162, 0.143), (0.186, 0.143), (0.178, 0.105), (0.15, 0.062), (0.1, 0.022), (0.04, -0.012)], [[(0.0, -0.004), (0.06, 0.034), (0.12, 0.066), (0.165, 0.118)], [(0.0, -0.004), (0.05, 0.008), (0.112, 0.034)]], [(0.08, 0.066, 0.023, -60, 1), (0.132, 0.107, 0.024, -60, 1)])
    fan("low", [(0.0, -0.012), (0.05, -0.016), (0.108, -0.028), (0.132, -0.052), (0.112, -0.074), (0.07, -0.068), (0.025, -0.036)], [[(0.0, -0.014), (0.06, -0.038), (0.118, -0.056)]], [], z=0.006)
    # the two keys that are stuck through its sides, their bows out between the wings
    for s in (1, -1):
        p = V0 + (0.07 * s, 0.05, 0.02); d = unit(s, 0.2, 0.24)
        put(b, f"pin{s}", bar(p, d, [(0.0062, 0), (0.0062, 0.088), (0.0095, 0.09), (0.0095, 0.097), (0.0062, 0.099)], seg=10), BRASS, "head", soft=True)
        c = p + d * 0.115; e = unit(*np.cross((0, 1.0, 0), d))
        for q in (1, -1):
            put(b, f"pinbow{s}{q}", loop_(c + e * 0.0115 * q + d * 0.004, d, e, 0.0125, 0.0052, seg=18, rseg=7), BRASS, "head", soft=True)


def add_keys(b):
    m = RI + 0.012
    rows = ((196, SILVER, 0.098, 1.0, -1), (213, COPPER, 0.112, 0.96, -1), (229, SILVER, 0.122, 0.92, 1), (241, BRASS, 0.126, 0.94, 1), (252.5, COPPER, 0.122, 0.9, -1), (287.5, SILVER, 0.124, 0.9, 1), (299, BRASS, 0.126, 0.94, 1), (312, SILVER, 0.122, 0.92, -1), (328, COPPER, 0.112, 0.96, 1), (345, BRASS, 0.1, 1.0, -1))
    for i, (a, tones, L, lean, side) in enumerate(rows):
        q = math.radians(a); o = np.array([math.cos(q), 0, math.sin(q)]); d = unit(o[0] * (0.62 + 0.35 * abs(o[0])), 0, min(o[2], -0.2) - 0.4)
        key(b, f"key{i}", O + o * (RO - 0.010) + np.array([0, -0.002 * (i % 2), 0]), d, L, tones, side=side, r=0.0066, wire=0.0056, deep=0.027, turn=58 if a < 270 else -58, lead=0.0265)


def add_great_key(b):
    """The castle's key: a trefoil bow on a link of the hoop, a banded shaft, a square bit cut like a wall with a cross in it."""
    top = O + np.array([0, 0, -RO + 0.016]); d = np.array([0, 0, -1.0]); f = np.array([0, -1.0, 0]); x = np.array([1.0, 0, 0]); T = BRONZE; o = O[1]
    put(b, "link", loop_(np.array([0, o, 0.316]), d, unit(0.55, -0.83, 0), 0.0275, 0.0072, squash=0.8), SILVER, "body", soft=True)
    c = np.array([0, o, 0.252])
    from sculptkit import loop
    for s in (1, -1):
        P = [c + (s * 0.004, 0, 0.026), c + (s * 0.024, 0, 0.034), c + (s * 0.043, 0, 0.022), c + (s * 0.046, 0, 0.0), c + (s * 0.033, 0, -0.018), c + (s * 0.014, 0, -0.022), c + (s * 0.0125, 0, -0.006), c + (s * 0.006, 0, 0.008)]
        put(b, f"bow{s}", loop(P, 0.0098, seg=10, per=4), T, "body", soft=True)
        put(b, f"bowrim{s}", loop([c + ((q - c)[0] , -0.0075, (q - c)[2]) for q in P], 0.0042, seg=7, per=4), WING, "body", soft=True)
        put(b, f"bud{s}", outward(ell(c + (s * 0.05, 0, 0.026), (0.0085, 0.009, 0.0085), sub=2)), T, "body", soft=True)
    put(b, "eyelet", loop_(c + (0, 0, 0.042), x, d, 0.0135, 0.0072, seg=18), T, "body", soft=True)
    put(b, "shaft", bar(c + (0, 0, -0.02), d, [(0.0135, 0), (0.0225, 0.004), (0.0245, 0.012), (0.019, 0.02), (0.0145, 0.026), (0.02, 0.029), (0.02, 0.036), (0.0145, 0.039), (0.0155, 0.062), (0.0205, 0.065), (0.0205, 0.073), (0.0135, 0.077), (0.0135, 0.147), (0.0185, 0.15), (0.0185, 0.158), (0.0125, 0.161), (0.0125, 0.166), (0.006, 0.1725)], seg=16), T, "body", soft=True)
    z = 0.09; w, h = 0.068, 0.066; e = 0.0115
    P = [(0, 0), (0.0, h * 0.86), (0.014, h * 0.86), (0.014, h), (0.027, h), (0.027, h * 0.86), (0.041, h * 0.86), (0.041, h), (w, h), (w, h * 0.76), (w - e, h * 0.76), (w - e, h * 0.6), (w, h * 0.6), (w, h * 0.4), (w - e, h * 0.4), (w - e, h * 0.24), (w, h * 0.24), (w, 0), (0.041, 0), (0.041, h * 0.14), (0.027, h * 0.14), (0.027, 0), (0.014, 0), (0.014, h * 0.0)]
    P = P[:-2]
    q = np.array([0.009, o, z - 0.0]); put(b, "bit", slab(P, q, x, (0, 0, 1), 0.019), T, "body")
    cx, cz = 0.033, h * 0.5; a, g = 0.0165, 0.0056
    cross = [(cx + u, cz + v) for u, v in ((-g, -a), (g, -a), (g, -g), (a, -g), (a, g), (g, g), (g, a), (-g, a), (-g, g), (-a, g), (-a, -g), (-g, -g))]
    put(b, "crossrim", slab([(cx + (u - cx) * 1.0 + np.sign(u - cx) * 0.0042, cz + (v - cz) * 1.0 + np.sign(v - cz) * 0.0042) for u, v in cross], q, x, (0, 0, 1), 0.0222), WING, "body")
    b.add("cross", slab(cross, q, x, (0, 0, 1), 0.0246), "#1E1B19", "body", fuse=False, surface="skin")


class Plate:
    """The door as a place for an eye: u outward and v up of (x, z), on the side s."""

    def __init__(self, x, z, s, turn=0.0):
        self.p, self.x, self.y = door(np.array([x * s]), np.array([z]), 0.0)[0], np.array([s, 0, 0.0]), np.array([0, 0, 1.0])
        self.at = lambda u, v, l: door(s * (x + np.asarray(u)), z + np.asarray(v), l)


EYE = [(-1.0, -0.42), (-0.62, 0.2), (-0.1, 0.5), (0.42, 0.55), (0.78, 0.72), (1.22, 1.12), (1.02, 0.4), (0.8, -0.22), (0.35, -0.62), (-0.2, -0.72), (-0.65, -0.62)]


def lay_eyes(b, state):
    h = (0.0208, 0.0168); g = lambda q, k_: [(u * h[0] * k_, v * h[1] * k_) for u, v in q]
    smooth = lambda q: [tuple(p) for p in np.vstack([spline([(*x, 0) for x in q], closed=True, n=44)[:, :2]])]
    own, out_ = smooth(g(EYE, 1.0)), smooth([(u * 1.17 + 0.0004, v * 1.3 + 0.0005) for u, v in g(EYE, 1.0)])
    lit = lambda u, v: ramp(np.hypot(u / h[0], (v + 0.0005) / h[1]), [(0, "#FFFFFF"), (0.45, "#FFFCEE"), (0.8, EDGE), (1.2, "#F2B654")])
    for s in (1, -1):
        f = Plate(0.0285, 0.0055, s, 0)
        L = [(out_, BRASS[2], None, 0.003), (own, lit, (0.5, 0.42, 0.3), 0.0044)]
        so.eye(b, f, f"eye{'R' if s > 0 else 'L'}", state, L, h, BRASS[2] if state in ("Open", "Fierce") else "#6B4E1E", brow=(0.35, 0.5), line=0.3, fine=0.007)
        b.add(f"brow{s}", cutout(f.at, stroke([(-0.0145, 0.0155), (-0.004, 0.0185), (0.0075, 0.018)] if state != "Fierce" else [(-0.0155, 0.0105), (-0.004, 0.0155), (0.0085, 0.0205)], 0.0029), 0.003, 0.006, 0.008), BRASS[1], "head", fuse=False, surface="metal")


def chatelkey(src, out):
    k = Kit(src, coat="metal"); b = Bird(k)
    add_hoop(b); add_vault(b); add_wings(b); add_keys(b); add_great_key(b)
    b.build(voxel=0.008, smooth=2, band=0.004, wband=0.03)
    states(b, lambda st: lay_eyes(b, st))
    k.export(out)


if __name__ == "__main__":
    chatelkey(*args())
