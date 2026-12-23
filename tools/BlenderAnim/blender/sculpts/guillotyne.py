# Guillotyne (No. 2212 of our own, grown from Scizor) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/guillotyne.py -- <the export's Guillotyne.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2212-Guillotyne.jpg): Scizor's red mantis drawn out taller and leaner,
# a suit of red plates over a grey iron frame. The round pincers have become shears as long as its legs, hung from a
# wheel at each wrist: a red jaw with a toothed steel edge and a bare steel blade against it. Three red horns crown the
# small sharp head and a steel sickle stands on its brow; four long wings of grey glass, a great banded abdomen carried
# behind, and bent legs on black claws.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, boxy, sheet, hull, slab, lathe, loop, torus, srgb, inside, smoothstep, unit, spline, outward, on_ell, axes, sibling, args

gl = sibling("glacirune")
Bird, vane = gl.Bird, gl.vane
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
lick, normals = sibling("kirinine").lick, sibling("atlascross").normals

RED = ("#A93230", "#C9544E", "#66191F")                    # each metal's own tone, its light and its shade
GREY = ("#5F6E78", "#93A3AC", "#36424C")
STEEL = ("#A2ACB5", "#CDD7DD", "#6E7984")
FRAME, INK, CLAW, PALE = "#434F59", "#16181C", "#2B3038", "#E4F0F2"
GLASS, VEIN, EDGE = "#C3CCD3", "#8794A0", "#5F6C78"

H, HR = np.array([0.0, -0.088, 0.768]), np.array([0.07, 0.084, 0.062])


def tone(V, F, metal):
    n = normals(V, F) @ unit(0.25, -0.55, 0.8)
    a, b = smoothstep(0.45, 0.95, n)[:, None] * 0.5, (1 - smoothstep(-0.8, 0.1, n))[:, None] * 0.85
    c = srgb(metal[0]) * (1 - a) + srgb(metal[1]) * a
    return c * (1 - b) + srgb(metal[2]) * b


def plate(b, name, shape, metal, bone, mirror=True):
    V, F = outward(shape)
    b.add(name, (V, F), None, bone, tint=tone(V, F, metal), fuse=False, mirror=mirror, surface="metal")


def add_frame(b):
    """The iron frame under the plates, one piece, with the red head on it."""
    b.add("spine", tube([(0, 0.01, 0.41), (0, 0.008, 0.48), (0, 0.0, 0.56), (0, 0.0, 0.64)], [0.05, 0.037, 0.055, 0.062], seg=20), FRAME, "body")
    b.add("neck", tube([(0, -0.008, 0.65), (0, -0.03, 0.7), (0, -0.062, 0.745)], [0.042, 0.032, 0.033]), FRAME, "head")
    b.add("arm", tube([(0.06, -0.012, 0.635), (0.118, -0.014, 0.632), (0.158, 0.0, 0.575), (0.19, 0.004, 0.52), (0.2, -0.05, 0.47), (0.205, -0.1, 0.43)], [0.036, 0.034, 0.026, 0.026, 0.024, 0.024]), FRAME, "arm{s}", mirror=True)
    b.add("leg", tube([(0.045, 0.012, 0.42), (0.085, -0.02, 0.355), (0.112, -0.05, 0.285), (0.122, 0.0, 0.232), (0.126, 0.028, 0.2), (0.13, 0.012, 0.12), (0.132, -0.004, 0.055)],
                      [0.036, 0.034, 0.03, 0.028, 0.03, 0.027, 0.028]), FRAME, "leg{s}", mirror=True)
    def skull(V):
        V = V.copy(); f = np.clip(-V[:, 1], 0, 1)
        V[:, 0] *= 1 - 0.32 * f ** 1.5; V[:, 2] -= 0.28 * f ** 2; return V
    b.add("head", ell(H, HR, deform=skull), RED[0], "head")
    b.add("snout", tube([H + (0, -0.05, -0.012), H + (0, -0.092, -0.03), H + (0, -0.106, -0.05)], [0.04, 0.027, 0.0145]), RED[0], "head")
    b.add("cheek", ell(H + (0.045, -0.03, -0.028), (0.026, 0.045, 0.026)), RED[0], "head", mirror=True)
    b.add("brow", tube([H + (0.066, -0.016, 0.03), H + (0.046, -0.06, 0.029), H + (0.018, -0.088, 0.004)], [0.0125, 0.0145, 0.0105]), RED[0], "head", mirror=True)
    b.k.paint(lambda P: 0.7 * smoothstep(0.785, 0.835, P[:, 2]), RED[1], on=["head", "brow"])
    b.k.paint(lambda P: 0.85 * inside(P[:, 2] - H[2] + 0.048, 0.006), RED[2], on=["cheek", "snout"])


def add_trunk(b):
    # two chest plates cut to angles, grey between and under them, a ladder of iron chevrons to the red hips
    pec = [(0.008, -0.058, 0.655), (0.05, -0.062, 0.665), (0.088, -0.034, 0.65), (0.09, -0.03, 0.6), (0.06, -0.056, 0.568), (0.016, -0.064, 0.592)]
    plate(b, "pec", hull([np.array(p) for p in pec] + [np.array(p) * (0.86, 1, 1) + (0.008, -0.017, (0.615 - p[2]) * 0.25) for p in pec] + [np.array(p) + (0, 0.045, 0) for p in pec], merge=2), RED, "body")
    plate(b, "gorget", hull([(0, -0.07, 0.67), (0.014, -0.066, 0.655), (-0.014, -0.066, 0.655), (0.01, -0.076, 0.6), (-0.01, -0.076, 0.6), (0.026, -0.066, 0.565), (-0.026, -0.066, 0.565), (0, -0.074, 0.545), (0, -0.03, 0.66), (0, -0.03, 0.55)], merge=2), GREY, "body", mirror=False)
    plate(b, "back", ell((0, 0.032, 0.615), (0.07, 0.04, 0.06), deform=boxy(3), sub=3), RED, "body", mirror=False)
    plate(b, "collar", ell((0.05, 0.012, 0.668), (0.045, 0.04, 0.024), rot=(0, 28, 0), deform=boxy(3), sub=3), RED, "body")
    plate(b, "rib", ell((0.055, 0.0, 0.566), (0.032, 0.05, 0.032), rot=(0, 20, 0), sub=3), GREY, "body")
    for i, (z, w) in enumerate(((0.53, 0.034), (0.496, 0.029), (0.464, 0.025))):
        plate(b, f"link{i}", hull([(-w, -0.034, z + 0.014), (w, -0.034, z + 0.014), (0, -0.054, z + 0.006), (-w * 0.9, -0.034, z - 0.006), (w * 0.9, -0.034, z - 0.006), (0, -0.056, z - 0.019), (0, 0.0, z)], merge=1), GREY, "body", mirror=False)
        plate(b, f"side{i}", ell((0.036, -0.006, z - 0.004), (0.02, 0.038, 0.0165), rot=(0, -10, 0), sub=2), RED, "body")
    plate(b, "hips", hull([(-0.07, -0.01, 0.44), (0.07, -0.01, 0.44), (-0.056, -0.045, 0.432), (0.056, -0.045, 0.432), (0, -0.06, 0.425), (0, -0.052, 0.335), (0.016, -0.04, 0.345), (-0.016, -0.04, 0.345), (-0.055, 0.045, 0.43), (0.055, 0.045, 0.43), (0, 0.03, 0.35), (0, -0.045, 0.452)], merge=2), RED, "body", mirror=False)


def add_abdomen(b):
    """The great abdomen behind: seven rings that lap over one another, iron above and below, red along each flank."""
    A, B = np.array([0.0, 0.052, 0.44]), np.array([0.03, 0.335, 0.275]); L = np.linalg.norm(B - A); d = (B - A) / L
    x = unit(*np.cross(d, (0, 0, 1))); u = np.cross(x, d); nu, rings = 48, 7
    R = lambda t: 0.112 * np.interp(t, [0, 0.08, 0.2, 0.38, 0.55, 0.72, 0.86, 0.95, 1.0], [0.38, 0.62, 0.86, 1.0, 0.98, 0.83, 0.56, 0.3, 0.05])
    rows, C = [], []
    grey, red, dark = srgb(GREY[0]), srgb(RED[0]), srgb(GREY[2])
    for i in range(rings):
        for f, g in ((0.0, 0.955), (0.12, 1.0), (0.4, 1.025), (0.7, 1.03), (0.94, 1.015), (0.995, 0.95)):
            t = (i + f) / rings; r = R(t) * g
            for j in range(nu):
                w = 2 * math.pi * j / nu; c, s = math.cos(w), math.sin(w)                       # w 0 is up
                rows.append(A + d * L * t + (u * c * 1.05 + x * s) * r)
                h = math.degrees(math.acos(max(-1, min(1, c))))
                k = min(1.0, max(0.0, 0.5 + 0.55 * (n_up := c * 0.8 + 0.25)))
                flank = 40 + 9 * (i % 2) < h < 104 + 13 * f and i < rings - 1 or i == rings - 1
                base = red if flank else grey if h < 90 else dark * 0.6 + grey * 0.4
                C.append(base * (0.62 + 0.5 * k) * (0.5 if f in (0.0,) else 1.0))
    m = len(rows) // nu
    F = [[i * nu + j, i * nu + (j + 1) % nu, (i + 1) * nu + (j + 1) % nu, (i + 1) * nu + j] for i in range(m - 1) for j in range(nu)]
    F += [list(range(nu))[::-1], [(m - 1) * nu + j for j in range(nu)]]
    b.add("abdomen", outward((np.array(rows), F)), None, "body", tint=np.array(C), fuse=False, surface="metal")


# the shears: hung from the wrist's wheel, forward, down and a little out; their flat turned to the front
WRIST = np.array([0.208, -0.108, 0.425])
SD = unit(0.2, -0.46, -0.86)
SN = np.array([0.32, -0.9, 0.2]); SN = unit(*(SN - SD * (SN @ SD)))
SE = np.cross(SD, SN); SE = SE * np.sign(SE[0])                                       # across the shears, outward


def add_arms(b):
    plate(b, "shoulder", ell((0.122, -0.012, 0.64), (0.047, 0.05, 0.05), sub=3), RED, "arm{s}")
    plate(b, "upper", tube([(0.135, -0.01, 0.615), (0.16, 0.0, 0.572), (0.182, 0.003, 0.535)], [0.035, 0.0335, 0.028], seg=12, per=4), RED, "arm{s}")
    plate(b, "epaulet", hull([(0.15, -0.04, 0.63), (0.17, -0.012, 0.635), (0.158, 0.03, 0.628), (0.186, -0.01, 0.59), (0.168, -0.04, 0.6), (0.172, 0.028, 0.6), (0.14, 0.0, 0.61)], merge=2), GREY, "arm{s}")
    plate(b, "fore", tube([(0.193, 0.004, 0.515), (0.202, -0.045, 0.475), (0.207, -0.085, 0.443)], [0.031, 0.034, 0.028], seg=12, per=4), RED, "arm{s}")
    plate(b, "elbow", lick([(0.192, 0.0, 0.5), (0.2, 0.028, 0.54), (0.205, 0.04, 0.6)], [0.027, 0.023, 0.0015], (1, 0, 0), 0.7), GREY, "arm{s}")
    at = lambda s, e, n=0.0: WRIST + SD * s + SE * e + SN * n
    # the wheel
    plate(b, "wheel", lathe(WRIST - SN * 0.03, SN, [(0, 0), (0.044, 0), (0.05, 0.008), (0.05, 0.05), (0.043, 0.058), (0.03, 0.058), (0.03, 0.053), (0.018, 0.053), (0.018, 0.066), (0, 0.068)], seg=24), GREY, "arm{s}")
    # the red jaw outside, bowed, its inner edge toothed with steel
    L = [at(0.0, 0.014), at(0.06, 0.043), at(0.13, 0.062), at(0.2, 0.063), at(0.265, 0.045), at(0.325, 0.008)]
    J = spline(L, n=13); w = np.interp(np.linspace(0, 1, 13), [0, 0.2, 0.5, 0.8, 1], [0.024, 0.027, 0.025, 0.0175, 0.001])
    plate(b, "jaw", vane(J, w, w, SN, 0.034)[0], RED, "arm{s}")
    T = np.gradient(J, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    I = np.cross(T, SN); I = I * np.sign((I @ -SE))[:, None]
    for i, j in enumerate((2, 3.3, 4.6, 5.9, 7.2, 8.5, 9.7)):
        q = np.array([np.interp(j, np.arange(13), J[:, c]) for c in range(3)]); ti, ii = T[int(j)], I[int(j)]; wi = np.interp(j, np.arange(13), w); g = 1 - 0.06 * i
        o = q + ii * wi * 0.72
        plate(b, f"tooth{i}", hull([o - ti * 0.0165 * g, o + ti * 0.0165 * g, o + ii * 0.03 * g + ti * 0.008, o + SN * 0.0095, o - SN * 0.0095], merge=1), STEEL, "arm{s}")
    # the steel blade against it, straight in the back and full in the belly, brighter along its edge
    L = [at(0.0, -0.012), at(0.09, -0.03), at(0.19, -0.038), at(0.28, -0.027), at(0.345, -0.004)]
    K = spline(L, n=13); wl = np.interp(np.linspace(0, 1, 13), [0, 0.25, 0.6, 0.85, 1], [0.017, 0.021, 0.025, 0.018, 0.0008]); wr = wl * 0.8
    shp, f, g, face = vane(K, wl, wr, SN, 0.026)
    V, F = shp; c = tone(V, F, STEEL); e = (((V - WRIST) @ SE) > np.repeat((K - WRIST) @ SE, 6))[:, None]
    b.add("blade", (V, F), None, "arm{s}", tint=np.where(e, srgb("#D9E2E7"), c), fuse=False, mirror=True, surface="metal")


def add_legs(b):
    plate(b, "thigh", tube([(0.07, 0.0, 0.41), (0.094, -0.022, 0.352), (0.112, -0.046, 0.295)], [0.043, 0.049, 0.034], seg=14, per=4), RED, "leg{s}")
    plate(b, "knee", hull([(0.115, -0.098, 0.272), (0.09, -0.07, 0.31), (0.14, -0.07, 0.31), (0.115, -0.086, 0.325), (0.088, -0.06, 0.262), (0.142, -0.06, 0.262), (0.115, -0.076, 0.232), (0.115, -0.03, 0.28)], merge=1), GREY, "leg{s}")
    plate(b, "hock", tube([(0.118, -0.026, 0.254), (0.124, 0.012, 0.222)], [0.031, 0.034], seg=12, per=3), RED, "leg{s}")
    plate(b, "spur", lick([(0.126, 0.03, 0.2), (0.128, 0.058, 0.228), (0.129, 0.07, 0.268)], [0.026, 0.021, 0.0015], (1, 0, 0), 0.75), RED, "leg{s}")
    plate(b, "shin", tube([(0.127, 0.025, 0.2), (0.13, 0.01, 0.14), (0.132, 0.0, 0.08)], [0.036, 0.0405, 0.032], seg=14, per=4), RED, "leg{s}")
    plate(b, "greave", tube([(0.146, 0.022, 0.18), (0.152, 0.018, 0.14), (0.15, 0.012, 0.1)], [0.016, 0.0225, 0.015], seg=10, per=3), GREY, "leg{s}")
    plate(b, "ankle", ell((0.132, -0.006, 0.055), (0.036, 0.038, 0.032), sub=3), GREY, "leg{s}")
    for i, (a, L) in enumerate(((-20, 1.0), (24, 1.0), (170, 0.72))):
        t = math.radians(a); d = np.array([math.sin(t), -math.cos(t), 0.0]); o = np.array([0.132, -0.006, 0.04])
        plate(b, f"toe{i}", tube([o + d * 0.012, o + d * 0.046 * L + (0, 0, -0.004), o + d * 0.072 * L + (0, 0, -0.012)], [0.024, 0.0235, 0.0205], seg=10, per=3), RED, "leg{s}")
        b.add(f"claw{i}", lick([o + d * 0.068 * L + (0, 0, -0.008), o + d * 0.1 * L + (0, 0, -0.006), o + d * 0.13 * L + (0, 0, -0.036)], [0.0205, 0.0165, 0.0012], (math.cos(t), math.sin(t), 0), 0.8), CLAW, "leg{s}", fuse=False, mirror=True, surface="shell")


def add_crown(b):
    # three horns that sweep up and back from the crown, and the steel sickle on the brow
    plate(b, "hornM", lick([H + (0, 0.0, 0.035), H + (0, 0.035, 0.095), H + (0, 0.05, 0.14), H + (0, 0.05, 0.195)], [0.033, 0.0285, 0.02, 0.0015], (1, 0, 0), 0.8), RED, "head", mirror=False)
    plate(b, "hornS", lick([H + (0.034, 0.0, 0.025), H + (0.066, 0.028, 0.07), H + (0.094, 0.04, 0.115), H + (0.106, 0.036, 0.172)], [0.033, 0.029, 0.0205, 0.0015], (0.3, 1, 0), 0.75), RED, "head")
    P = spline([H + (0.0, -0.066, 0.03), H + (-0.014, -0.098, 0.062), H + (-0.026, -0.112, 0.112), H + (-0.02, -0.09, 0.172)], n=11)
    w = np.interp(np.linspace(0, 1, 11), [0, 0.3, 0.65, 1], [0.021, 0.0215, 0.0165, 0.0008])
    plate(b, "sickle", vane(P, w, w, unit(0.85, -0.45, 0.1), 0.028)[0], STEEL, "head", mirror=False)
    plate(b, "socket", ell(H + (0, -0.062, 0.036), (0.022, 0.026, 0.017), sub=3), GREY, "head", mirror=False)
    plate(b, "fang", lick([H + (0.04, -0.058, -0.047), H + (0.053, -0.09, -0.054), H + (0.047, -0.11, -0.076), H + (0.033, -0.112, -0.102)], [0.017, 0.0165, 0.013, 0.0012], (0, 0.5, 1), 0.9), STEEL, "head")


def add_wings(b):
    """Two pairs of long wings of grey glass in a mirrored V, a dark leading edge and a fan of veins on each."""
    for nm, o, d, L, W in (("wingU", (0.03, 0.045, 0.64), unit(0.62, 0.36, 0.69), 0.385, 0.06), ("wingD", (0.03, 0.048, 0.6), unit(0.86, 0.42, -0.24), 0.31, 0.049)):
        o = np.array(o); n = np.array([0.22, -1.0, 0.12]); n = unit(*(n - d * (n @ d))); e = np.cross(n, d); e = e * np.sign(e[2] + 1e-6)
        t = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, 30)); w = W * np.clip(np.sin(np.pi * np.clip(t, 0, 1) ** 1.35), 0, 1) ** 0.62 + 0.007 * (1 - t); up = 0.8 * w; dn = 1.2 * w
        O = lambda g, a0=0.0: [(L * (a0 + x * (1 - 2 * a0)), u * g) for x, u in zip(t, up)] + [(L * (a0 + x * (1 - 2 * a0)), -v * g) for x, v in list(zip(t, dn))[::-1][1:-1]]
        b.add(nm, outward(slab(O(1.0), o, d, e, 0.009)), EDGE, "wing{s}", fuse=False, mirror=True)
        b.add(nm + "in", outward(slab(O(0.84, 0.022), o, d, e, 0.0125)), GLASS, "wing{s}", fuse=False, mirror=True)
        for i, (s0, s1, e1) in enumerate(((0.06, 0.8, 0.62), (0.08, 0.92, 0.05), (0.3, 0.74, -0.62), (0.12, 0.44, -0.74))):
            q = [(s0, 0.1 if i == 0 else 0.0), ((s0 + s1) / 2, e1 * 0.5), (s1, e1)]
            P = [o + d * L * s + e * (np.interp(s, t, up if h > 0 else dn) * h) for s, h in q]
            P = spline(P, n=8); h = np.full(8, 0.0034); Tn = np.gradient(P, axis=0); A = np.cross(n, Tn); A /= np.linalg.norm(A, axis=1, keepdims=True)
            V = np.concatenate([np.stack([p + a * 0.0032 + n * 0.0082, p - a * 0.0032 + n * 0.0082, p - a * 0.0032 - n * 0.0082, p + a * 0.0032 - n * 0.0082]) for p, a in zip(P, A)])
            F = [[j * 4 + c, j * 4 + (c + 1) % 4, j * 4 + 4 + (c + 1) % 4, j * 4 + 4 + c] for j in range(7) for c in range(4)] + [[3, 2, 1, 0], [28, 29, 30, 31]]
            b.add(f"{nm}vein{i}", outward((V, F)), VEIN, "wing{s}", fuse=False, mirror=True)


def guillotyne(src, out):
    k = Kit(src, coat="metal")
    b = Bird(k)
    add_frame(b)
    add_trunk(b)
    add_abdomen(b)
    add_arms(b)
    add_legs(b)
    add_crown(b)
    add_wings(b)
    b.build(voxel=0.0068, smooth=4, band=0.006, wband=0.03)

    CW, CK, CB = srgb(PALE), srgb(INK), srgb("#A8C4CC")
    def look(u, v):
        c = np.tile(CW, (len(u), 1))
        c[v < -0.42] = CB
        c[np.hypot((u + 0.22) / 0.26, (v + 0.06) / 0.46) < 1] = CK
        return c
    EYE = [(-1.0, -0.62), (-0.4, -0.08), (0.25, 0.4), (1.0, 0.86), (0.92, 0.1), (0.55, -0.55), (-0.1, -0.86), (-0.65, -0.86)]
    n0 = unit(0.74, -0.66, 0.05); E = []
    for s in (1, -1):
        n = n0 * (s, 1, 1); E.append((steady(k, H + (0.047 * s, -0.052, 0.0), n, reach=0.0022), n))
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.031, 0.0255), EYE, look, RED[0], INK if state in ("Open", "Fierce") else "#3A0C12", rimwide=1.24, shut=1.0, line=0.18, rings=20, segs=72, lift=-0.0018))
    k.export(out)


if __name__ == "__main__":
    guillotyne(*args())
