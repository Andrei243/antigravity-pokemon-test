# Shinobuzz (No. 2291 of our own, grown from Ninjask) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/shinobuzz.py -- <the export's Shinobuzz.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2291-Shinobuzz.jpg): Ninjask gone into the dark: a lean wasp of a
# cicada in plates of blue-black, its yellow face shrunk to a mask across two great dark eyes, long sabre feelers swept
# back, an abdomen drawn out to a sting with a few yellow slashes, and at the end of each foreleg a curved blade as long
# as its body, black on the back and gold along the edge. Its wings are glass ribbed in black: the two pairs the drawing
# has and, under them, the third and smallest that its brief and its bones give it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, boxy, slab, hull, srgb, inside, smoothstep, unit, spline, on_ell, outward, sibling, args

gu = sibling("guillotyne")
Bird, vane, tone, plate = gu.Bird, gu.vane, gu.tone, gu.plate
steady, lay_eyes, lick = gu.steady, gu.lay_eyes, gu.lick
cutout = sibling("totemsight").cutout

NAVY = ("#31344A", "#5F637E", "#191A28")                 # each plate's own tone, its light and its shade
BLACK = ("#2D2D36", "#52525F", "#15151B")
FRAME, GOLD, GOLD_DARK, YELLOW, YELLOW_DARK = "#22222B", "#D9C45A", "#9A8544", "#EBD437", "#B79A22"
GLASS, GLASS2, VEIN, FANG, INK, EYE, SHINE = "#E6E4F0", "#CFD8EA", "#2A2A38", "#8D8362", "#0E0E14", "#20222E", "#A9ACC6"

H, HR = np.array([0.0, -0.104, 0.41]), np.array([0.069, 0.066, 0.058])               # the head, a plain egg under its mask


def face_at(u, v, lift=0.0):
    """The head's surface at u round it (0 is straight ahead) and v up it, in radians."""
    u, v = np.asarray(u, float), np.asarray(v, float)
    d = np.stack([np.sin(u) * np.cos(v), -np.cos(u) * np.cos(v), np.sin(v)], -1)
    p = d / np.sqrt(((d / HR) ** 2).sum(-1, keepdims=True)); n = p / HR ** 2; n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return H + p + n * np.asarray(lift, float)[..., None]


def add_frame(b):
    b.add("thorax", tube([(0, -0.062, 0.372), (0, -0.034, 0.335), (0, -0.004, 0.292), (0, 0.012, 0.25)], [0.04, 0.05, 0.043, 0.031], seg=20), FRAME, "body")
    b.add("neck", tube([(0, -0.055, 0.375), (0, -0.09, 0.398)], [0.037, 0.034]), FRAME, "head")
    b.add("head", ell(H, HR), BLACK[0], "head")
    b.add("snout", ell(H + (0, -0.045, -0.034), (0.03, 0.03, 0.027)), BLACK[0], "head")
    b.k.paint(lambda P: 0.55 * smoothstep(0.435, 0.468, P[:, 2]), BLACK[1], on=["head"])
    b.k.paint(lambda P: 0.7 * inside(P[:, 2] - H[2] + 0.03, 0.02), BLACK[2], on=["head", "snout"])


def add_thorax(b):
    # a collar of two shields behind the head, a keeled breastplate in angles, a ladder of plates down to the waist
    plate(b, "nape", ell((0, -0.028, 0.385), (0.053, 0.044, 0.034), rot=(38, 0, 0), deform=boxy(2.6), sub=3), NAVY, "body", mirror=False)
    plate(b, "back", ell((0, 0.012, 0.345), (0.055, 0.041, 0.043), rot=(30, 0, 0), deform=boxy(2.6), sub=3), BLACK, "body", mirror=False)
    plate(b, "loin", ell((0, 0.03, 0.296), (0.043, 0.031, 0.029), rot=(30, 0, 0), deform=boxy(2.6), sub=3), NAVY, "body", mirror=False)
    pec = [(0.003, -0.1, 0.35), (0.034, -0.088, 0.362), (0.054, -0.056, 0.352), (0.05, -0.05, 0.318), (0.026, -0.07, 0.3), (0.003, -0.08, 0.296)]
    plate(b, "pec", hull([np.array(p) for p in pec] + [np.array(p) * (0.8, 1, 1) + (0.004, -0.011, (0.326 - p[2]) * 0.25) for p in pec] + [np.array(p) + (0, 0.035, 0.006) for p in pec], merge=2), NAVY, "body")
    for i, (y, z, w) in enumerate(((-0.062, 0.292, 0.038), (-0.047, 0.268, 0.034), (-0.034, 0.245, 0.031))):
        plate(b, f"belly{i}", hull([(-w, y + 0.012, z + 0.012), (w, y + 0.012, z + 0.012), (0, y - 0.013, z + 0.008), (-w * 0.92, y + 0.014, z - 0.01), (w * 0.92, y + 0.014, z - 0.01), (0, y - 0.011, z - 0.018), (0, y + 0.04, z), (w * 0.9, y + 0.045, z), (-w * 0.9, y + 0.045, z)], merge=1), (BLACK, NAVY)[i % 2], "body", mirror=False)
    plate(b, "shoulder", ell((0.056, -0.038, 0.338), (0.025, 0.029, 0.03), sub=3), NAVY, "body")
    for i, (z, y) in enumerate(((0.362, 0.034), (0.33, 0.046))):
        plate(b, f"boss{i}", ell((0.031, y, z), (0.013, 0.012, 0.0155), sub=2), NAVY, "body")


def add_abdomen(b):
    """The abdomen, lapped rings drawn out to a sting, a yellow slash over the back at each."""
    P = spline([(0, 0.012, 0.256), (0.006, 0.07, 0.257), (0.02, 0.135, 0.222), (0.036, 0.19, 0.172), (0.048, 0.228, 0.12)], n=61); nu, rings = 56, 6
    s = np.linspace(0, 1, 61); R = lambda t: 0.061 * np.interp(t, [0, 0.07, 0.2, 0.38, 0.55, 0.72, 0.86, 0.95, 1.0], [0.42, 0.7, 0.95, 1.05, 1.0, 0.8, 0.5, 0.25, 0.03])
    rows, C = [], []; Y = srgb(YELLOW) * 0.86
    for i in range(rings):
        for f, g in ((0.0, 0.94), (0.05, 1.0), (0.051, 1.004), (0.15, 1.015), (0.24, 1.02), (0.241, 1.02), (0.6, 1.02), (0.94, 1.005), (0.995, 0.94)):
            t = (i + f) / rings; q = np.array([np.interp(t, s, P[:, c]) for c in range(3)])
            d = np.array([np.interp(min(t + 0.02, 1), s, P[:, c]) - np.interp(max(t - 0.02, 0), s, P[:, c]) for c in range(3)]); d /= np.linalg.norm(d)
            x = unit(*np.cross(d, (0, 0, 1))); u = np.cross(x, d); r = R(t) * g
            for j in range(nu):
                w = 2 * math.pi * j / nu; c = math.cos(w); h = math.degrees(math.acos(max(-1, min(1, c))))
                rows.append(q + (u * c * 0.95 + x * math.sin(w)) * r)
                base = srgb(BLACK[0]) * (0.75 + 0.7 * max(c, 0)) if h < 98 else srgb(NAVY[0]) * (0.6 + 0.35 * (c + 1))
                wide = 0.05 < f < 0.241 and i > 0 and h < (66 if f < 0.1 else 48 if f < 0.2 else 24) + 8 * (i < 4)
                C.append(Y if wide else base * (0.45 if f == 0.0 else 1.0))
    m = len(rows) // nu
    F = [[i * nu + j, i * nu + (j + 1) % nu, (i + 1) * nu + (j + 1) % nu, (i + 1) * nu + j] for i in range(m - 1) for j in range(nu)]
    F += [list(range(nu))[::-1], [(m - 1) * nu + j for j in range(nu)]]
    b.add("abdomen", outward((np.array(rows), F)), None, "body", tint=np.array(C), fuse=False, surface="shell")


WRIST = np.array([0.118, -0.138, 0.284])
SD, SE = np.array([0.0, -0.1, -1.0]) / math.hypot(0.1, 1), unit(0.93, -0.37, 0)          # down the blade, and out across it
SE = unit(*(SE - SD * (SE @ SD))); SN = np.cross(SD, SE); SN = SN * np.sign(-SN[1])


def limb(b, name, P, R, metal, bone):
    plate(b, name, tube(P, R, seg=12, per=4), metal, bone)


def add_arms(b):
    limb(b, "upper", [(0.06, -0.044, 0.335), (0.085, -0.044, 0.288), (0.1, -0.052, 0.25)], [0.0165, 0.017, 0.0145], NAVY, "leg{s}")
    plate(b, "elbow", ell((0.101, -0.056, 0.245), (0.0165, 0.0175, 0.0165), sub=2), BLACK, "leg{s}")
    limb(b, "fore", [(0.102, -0.062, 0.246), (0.11, -0.1, 0.268), WRIST - (0, -0.008, 0.004)], [0.0155, 0.0175, 0.013], NAVY, "leg{s}")
    for i, (y, z) in enumerate(((-0.078, 0.245), (-0.1, 0.257))):
        plate(b, f"spur{i}", lick([(0.106, y, z), (0.107, y - 0.004, z - 0.014), (0.107, y - 0.014, z - 0.026)], [0.008, 0.006, 0.001], (1, 0, 0), 0.8), BLACK, "leg{s}")
    at = lambda s, e, n=0.0: WRIST + SD * s + SE * e + SN * n
    plate(b, "wrist", ell(at(0.0, 0.0), (0.017, 0.0175, 0.0175), sub=2), BLACK, "leg{s}")
    # the blade: black along its back, a broad gold edge inside the curve
    L = spline([at(-0.034, -0.004), at(-0.004, 0.018), at(0.05, 0.042), at(0.112, 0.048), at(0.168, 0.03), at(0.214, -0.004)], n=17); q = np.linspace(0, 1, 17)
    w = np.interp(q, [0, 0.12, 0.35, 0.65, 0.88, 1], [0.001, 0.0165, 0.0195, 0.0165, 0.0085, 0.0006])
    plate(b, "blade", vane(L, w, w, SN, 0.021)[0], NAVY, "leg{s}")
    G = spline([at(0.022, 0.006), at(0.06, 0.02), at(0.112, 0.026), at(0.164, 0.012), at(0.212, -0.007)], n=15); q = np.linspace(0, 1, 15)
    g = np.interp(q, [0, 0.1, 0.35, 0.65, 0.9, 1], [0.006, 0.0175, 0.0155, 0.0125, 0.006, 0.0006])
    plate(b, "edge", vane(G, g, g, SN, 0.0165)[0], (GOLD, "#F2E58E", GOLD_DARK), "leg{s}")


def add_legs(b):
    """Four legs hung short and bent under it: it hovers."""
    for nm, P, r in (("fl", [(0.03, -0.018, 0.246), (0.066, -0.052, 0.22), (0.064, -0.02, 0.182), (0.066, -0.034, 0.142)], 1.25), ("hl", [(0.032, 0.022, 0.25), (0.084, 0.05, 0.226), (0.082, 0.082, 0.182), (0.084, 0.09, 0.142)], 0.95)):
        P = [np.array(p) for p in P]
        limb(b, nm + "a", [P[0], (P[0] + P[1]) / 2 + (0.004, -0.002, 0.003), P[1]], [0.019 * r, 0.021 * r, 0.014 * r], NAVY, "leg{s}")
        plate(b, nm + "k", ell(P[1], (0.0145 * r, 0.0145 * r, 0.0145 * r), sub=2), BLACK, "leg{s}")
        limb(b, nm + "b", [P[1], (P[1] + P[2]) / 2, P[2]], [0.0125 * r, 0.013 * r, 0.0098 * r], BLACK, "leg{s}")
        limb(b, nm + "c", [P[2], (P[2] + P[3]) / 2, P[3]], [0.0102 * r, 0.0108 * r, 0.0092 * r], NAVY, "leg{s}")
        plate(b, nm + "spur", lick([P[3] + (0, 0.004, 0.024), P[3] + (0.002, 0.018, 0.022), P[3] + (0.003, 0.03, 0.03)], [0.0085, 0.006, 0.001], (1, 0, 0), 0.8), BLACK, "leg{s}")
        for i, a in enumerate((-24, 24)):
            t = math.radians(a); d = np.array([math.sin(t) + 0.12, -math.cos(t), 0])
            b.add(f"{nm}claw{i}", lick([P[3] - (0, 0, 0.002), P[3] + d * 0.011 - (0, 0, 0.014), P[3] + d * 0.012 - (0, 0, 0.034)], [0.0105, 0.009, 0.001], (d[1], -d[0], 0), 0.85), "#4A453E", "leg{s}", fuse=False, mirror=True, surface="shell")
    # two gold slashes on each thigh
    for i, t in enumerate((0.42, 0.68)):
        c = np.array([0.03, -0.018, 0.246]) * (1 - t) + np.array([0.066, -0.052, 0.22]) * t + unit(0.62, -0.62, 0.45) * 0.0235
        b.add(f"slash{i}", outward(slab([(-0.012, 0.004), (0.0, 0.0045), (0.013, -0.001), (0.0, -0.0035), (-0.012, -0.002)], c, (0.5, -0.1, -0.7), (0.5, 0.2, 0.5), 0.006)), GOLD, "leg{s}", fuse=False, mirror=True)


def wing(b, nm, bone, o, d, L, W, veins):
    """A long wing of pale glass: a black leading edge, thick at its root, and black ribs that branch toward the rim."""
    o, d = np.array(o, float), unit(*d); n = np.array([0.14, -1.0, 0.2]); n = unit(*(n - d * (n @ d))); e = np.cross(n, d); e = e * np.sign(e[2] + 1e-6)
    t = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, 34)); w = W * np.clip(np.sin(np.pi * np.clip(t, 0, 1) ** 1.55), 0, 1) ** 0.6 + 0.006 * (1 - t); up, dn = 0.72 * w, 1.28 * w
    O = lambda g, a0=0.0: [(L * (a0 + x * (1 - 2 * a0)), u * g) for x, u in zip(t, up)] + [(L * (a0 + x * (1 - 2 * a0)), -v * g) for x, v in list(zip(t, dn))[::-1][1:-1]]
    b.add(nm, outward(slab(O(1.0), o, d, e, 0.0075)), VEIN, bone, fuse=False, mirror=True)
    V, F = outward(slab(O(0.93, 0.012), o, d, e, 0.0105))
    k = np.clip((V - o) @ d / L, 0, 1)[:, None]; h = np.clip((V - o) @ e / W * 0.5 + 0.5, 0, 1)[:, None]
    b.add(nm + "in", (V, F), None, bone, tint=srgb(GLASS2) * (1 - k) + srgb(GLASS) * k + 0.05 * h, fuse=False, mirror=True, surface="skin")
    at = lambda s, g: o + d * L * s + e * (np.interp(s, t, up if g > 0 else dn) * g)
    def rib(name, q, r0, r1, thick=0.0145):
        P = spline([at(*x) for x in q], n=9); r = np.linspace(r0, r1, 9)[:, None]; T = np.gradient(P, axis=0); A = np.cross(n, T); A /= np.linalg.norm(A, axis=1, keepdims=True)
        V = np.concatenate([np.stack([p + a * g + n * thick / 2, p - a * g + n * thick / 2, p - a * g - n * thick / 2, p + a * g - n * thick / 2]) for p, a, g in zip(P, A, r)])
        F = [[j * 4 + c, j * 4 + (c + 1) % 4, j * 4 + 4 + (c + 1) % 4, j * 4 + 4 + c] for j in range(8) for c in range(4)] + [[3, 2, 1, 0], [32, 33, 34, 35]]
        b.add(name, outward((V, F)), VEIN, bone, fuse=False, mirror=True)
    rib(nm + "lead", [(0.0, 0.0), (0.12, 0.72), (0.45, 0.95), (0.8, 0.97), (0.96, 0.9)], 0.0095, 0.0026, 0.02)
    for i, q in enumerate(veins):
        rib(f"{nm}rib{i}", q, 0.0027, 0.0017)


BROAD = (((0.04, 0.1), (0.35, 0.42), (0.7, 0.5), (0.97, 0.25)), ((0.05, 0.0), (0.4, 0.02), (0.72, -0.12), (0.93, -0.5)), ((0.06, -0.15), (0.35, -0.38), (0.6, -0.62), (0.74, -0.95)), ((0.06, -0.3), (0.25, -0.6), (0.42, -0.95)),
         ((0.45, 0.45), (0.5, 0.02)), ((0.66, 0.5), (0.7, -0.1)), ((0.58, -0.04), (0.66, -0.4), (0.84, -0.82)), ((0.36, 0.0), (0.42, -0.45)), ((0.8, 0.44), (0.82, -0.25)))
SHORT = (((0.05, 0.08), (0.45, 0.3), (0.94, 0.15)), ((0.06, -0.05), (0.4, -0.25), (0.8, -0.75)), ((0.06, -0.25), (0.28, -0.6), (0.48, -0.95)), ((0.55, 0.3), (0.62, -0.5)))


def add_wings(b):
    wing(b, "wingA", "wing{s}", (0.03, 0.024, 0.372), (0.64, 0.3, 0.72), 0.272, 0.05, BROAD)
    wing(b, "wingB", "wing{s}.001", (0.032, 0.034, 0.342), (0.9, 0.38, 0.13), 0.205, 0.04, SHORT + (((0.72, 0.27), (0.78, -0.3)),))
    wing(b, "wingC", "wing{s}.002", (0.03, 0.044, 0.312), (0.86, 0.4, -0.42), 0.138, 0.031, SHORT[:3])


MASK_EYE = (math.radians(47), math.radians(5))


def add_mask(b):
    """The yellow mask: narrow over the bridge of the nose, broad round each eye, swept up to a point behind it."""
    half = [(0.0, 0.14), (0.24, 0.17), (0.5, 0.4), (0.8, 0.56), (1.12, 0.58), (1.42, 0.5), (1.62, 0.28), (1.52, -0.05), (1.3, -0.33), (0.95, -0.49), (0.6, -0.44), (0.32, -0.27), (0.12, -0.25), (0.0, -0.25)]
    O = half + [(-u, v) for u, v in half[-2:0:-1]]
    V, F = cutout(face_at, O, 0.0055, sunk=0.012, fine=0.12)
    n = gu.normals(V, F)[:, 2:]
    b.add("mask", (V, F), None, "head", tint=srgb(YELLOW) * (0.94 + 0.12 * n) * (1 - 0.3 * np.clip(-n, 0, 1)), fuse=False, surface="shell")
    b.add("maskfold", tube([face_at(u, v, 0.0055) for u, v in ((-0.42, 0.13), (-0.2, 0.0), (0, -0.05), (0.2, 0.0), (0.42, 0.13))], [0.002, 0.0036, 0.0042, 0.0036, 0.002], seg=8, per=4), YELLOW_DARK, "head", fuse=False)
    # its points, thrown up and back off the temples
    p = face_at(1.36, 0.42, 0.0)
    b.add("maskpoint", lick([p + (-0.008, -0.012, -0.022), p + (0.003, 0.004, 0.002), p + (0.013, 0.012, 0.022), p + (0.016, 0.014, 0.046)], [0.017, 0.016, 0.0105, 0.001], (1, -0.2, 0), 0.5), YELLOW, "head", fuse=False, mirror=True, surface="shell")


def add_head_parts(b):
    plate(b, "crest", hull([H + p for p in np.array([(0, -0.052, 0.036), (0.022, -0.036, 0.047), (-0.022, -0.036, 0.047), (0, -0.022, 0.0615), (0.017, 0.012, 0.058), (-0.017, 0.012, 0.058), (0, 0, 0.04)])], merge=1), BLACK, "head", mirror=False)
    plate(b, "lip", hull([H + p for p in np.array([(0, -0.079, -0.03), (0.018, -0.072, -0.026), (-0.018, -0.072, -0.026), (0.012, -0.071, -0.054), (-0.012, -0.071, -0.054), (0, -0.078, -0.047), (0, -0.05, -0.04)])], merge=1), BLACK, "head", mirror=False)
    b.add("fang", lick([H + (0.024, -0.052, -0.038), H + (0.032, -0.066, -0.053), H + (0.027, -0.075, -0.069), H + (0.014, -0.078, -0.08)], [0.011, 0.0105, 0.0075, 0.001], (0, 0.6, 0.6), 0.85), FANG, "head", fuse=False, mirror=True, surface="shell")
    # the feelers: two sabres that rise from the brow, sweep back and flick up at their ends
    P = spline([H + p for p in np.array([(0.021, -0.034, 0.045), (0.026, -0.036, 0.086), (0.038, -0.01, 0.12), (0.058, 0.032, 0.134), (0.075, 0.066, 0.146), (0.083, 0.082, 0.176)])], n=15)
    w = np.interp(np.linspace(0, 1, 15), [0, 0.25, 0.6, 0.85, 1], [0.0072, 0.0092, 0.0125, 0.009, 0.0006])
    plate(b, "feeler", vane(P, w, w, (0.35, -0.6, 0.6), 0.0155)[0], NAVY, "head")


def shinobuzz(src, out):
    k = Kit(src, coat="shell")
    b = Bird(k)
    add_frame(b)
    add_thorax(b)
    add_abdomen(b)
    add_arms(b)
    add_legs(b)
    add_wings(b)
    add_mask(b)
    add_head_parts(b)
    b.build(voxel=0.0044, smooth=3, band=0.005, wband=0.02)

    CE, CS, CK, CR = srgb(EYE), srgb(SHINE), srgb(INK), srgb("#4A4E68")
    def look(u, v):
        c = np.tile(CE, (len(u), 1))
        c[(np.hypot(u, v) > 0.62) & (v < -0.1)] = CR
        c[np.hypot((u + 0.2) / 0.34, (v - 0.4) / 0.27) < 1] = CS
        c[np.hypot((u + 0.26) / 0.13, (v - 0.45) / 0.1) < 1] = srgb("#E8EAF4")
        return c
    OUT = [(-0.92, -0.45), (-0.8, 0.12), (-0.35, 0.62), (0.2, 0.9), (0.72, 0.86), (1.0, 0.42), (0.95, -0.2), (0.6, -0.72), (0.05, -0.95), (-0.55, -0.86)]
    OUT = [tuple(q) for q in spline([(*q, 0) for q in OUT], closed=True, n=36)[:, :2]]
    u, v = MASK_EYE; d = np.array([math.sin(u) * math.cos(v), -math.cos(u) * math.cos(v), math.sin(v)]); p, n0 = on_ell(H, HR, d); E = []
    for s in (1, -1):
        n = n0 * (s, 1, 1); E.append((steady(k, p * (s, 1, 1), n, reach=0.0018), n))
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0265, 0.0245), OUT, look, YELLOW, INK, rimwide=1.14, shut=1.0, line=0.16, rings=26, segs=88, lift=0.0045))
    k.export(out)


if __name__ == "__main__":
    shinobuzz(*args())
