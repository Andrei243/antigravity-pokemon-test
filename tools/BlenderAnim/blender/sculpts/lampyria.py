# Lampyria (No. 2314 of our own, grown from Illumise) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/lampyria.py -- <the export's Lampyria.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2314-Lampyria.jpg) and its three views: Illumise grown into a lady of
# the summer night. Her short dress has become a gown of wing-cases, violet running to indigo, two long ones falling
# from the shoulders and a skirt of petals under them; a round violet head with great golden eyes, two feelers that
# rise in an arch and end in a lit curl, four pale wings, thin dark arms and legs. Under the back of the gown hangs her
# light, and from it a trail of motes drifts out behind her to her right (+X), where both of the game's cameras see it.
# The drawing has her adrift; her export stands, and so does she, on her toes.
# Joints: body (0, 0, 0.299), head (0, -0.01, 0.391), ear (0.03, -0.02, 0.529), arm (0.05, -0.01, 0.31), which is her elbow,
# wing (0.04, 0.04, 0.345), leg (0.04, 0, 0.092).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, slab, sheet, srgb, inside, smoothstep, tri, unit, spline, on_ell, ribbon, polygon, outward, sibling, args

g_ = sibling("glacirune")
Bird, ramp = g_.Bird, g_.ramp
cutout = sibling("totemsight").cutout
steady = sibling("tripluma").steady
lock = sibling("lancerow").lock

HEAD, HEAD2, COLLAR, BODICE, LIMB, LIMB2 = "#7550B0", "#5F3F98", "#7C58B6", "#3F2E82", "#3C2860", "#51387A"
CASE = [(0, "#6A3AA0"), (0.35, "#54309A"), (0.7, "#3A2C8A"), (1, "#2C2A78")]
UNDER = [(0, "#40307E"), (0.55, "#45408F"), (0.85, "#6058A8"), (1, "#7F72BE")]
LINING, SHEEN, SPOT = "#33225A", "#7F86DC", "#C9C2EA"
WING, VEIN = "#E6DFF2", "#9C8CC2"
GLOW, GLOW2, CREAM = "#FFF3A6", "#FFE98A", "#FFFBD6"
GOLD, INK = "#F7BE3C", "#2A1038"
G = (0.6, 0.55, 0.3)

HC, HR = np.array([0, -0.016, 0.5]), np.array([0.079, 0.07, 0.067])
LOOSE = dict(fuse=False, surface="shell")


# ---- the gown ----------------------------------------------------------------------------------------------------------------
def petal(b, name, turn, z0, r0, L, w, flare, tones, mirror=True, bow=2.0, wrap=0.9, curl=0.0, thick=0.0085, sheen=(), spots=(), top=0.3, y0=0.004):
    """
    One wing-case of the gown: it hangs from z0 at r0 from the body's middle, L long and w to each side of its line at its
    broadest, turned turn degrees from straight ahead toward +X, standing off by flare at its hem and wrapped round the
    body; dark within. sheen: thin pale lines down it; spots: pale drops on it, both (across, down, size).
    """
    a = math.radians(turn); d, s = np.array([math.sin(a), -math.cos(a), 0]), np.array([math.cos(a), math.sin(a), 0])
    wide = lambda t: w * np.interp(t, np.linspace(0, 1, 121), [max(0.05, (top + (1 - top) * math.sin(math.pi / 2 * min(q / 0.62, 1)) ** 1.1) * math.sqrt(max(0.0, 1 - max(0.0, (q - 0.6) / 0.4) ** 2.3))) for q in np.linspace(0, 1, 121)])
    def at(u, t, lift):
        u, t = np.asarray(u, float), np.asarray(t, float); q = wide(t)
        r = r0 + flare * t ** bow ** 0.5 + curl * np.clip((t - 0.7) / 0.3, 0, 1) ** 2 - wrap * w * u * u * np.sqrt(np.clip(q / w, 0, 1)) * 0.75 + lift
        return np.array([0, y0, z0]) + r[..., None] * d + (u * q)[..., None] * s - (L * t + 0.25 * lift)[..., None] * np.array([0, 0, 1.0])
    nu, nt = 17, 9
    down = lambda p: 0.004 + 0.9945 * np.sin(p * math.pi / 2)                       # its rows closer toward the rounded end
    V, F = sheet(lambda p, q: at(2 * q - 1, down(p), np.zeros_like(p)), nu, nt, thick)
    half = nu * nt; t = np.repeat(down(np.linspace(0, 1, nu)), nt); u = np.tile(np.linspace(-1, 1, nt), nu)
    out = ramp(np.clip(t + 0.1 * np.abs(u), 0, 1), tones); inn = np.tile(srgb(LINING), (half, 1)) * (0.8 + 0.5 * t[:, None])
    first = ((V[:half] - V[half:]) @ d).mean() > 0
    V, F = outward((V, F))
    b.add(name, (V, F), None, "body", tint=np.vstack([out, inn] if first else [inn, out]), mirror=mirror, **LOOSE)
    k = b.k
    for i, (u0, t0, u1, t1, h) in enumerate(sheen):
        S = np.stack([np.linspace(u0, u1, 9) + 0.06 * np.sin(np.linspace(0, math.pi, 9)), np.linspace(t0, t1, 9)], 1)
        e = h * np.sin(np.pi * np.linspace(0.08, 0.95, 9)) ** 0.6
        V, F = cutout(at, np.vstack([S + np.stack([e, 0 * e], 1), (S - np.stack([e, 0 * e], 1))[::-1]]), thick / 2 + 0.0016, sunk=0.004, fine=0.2)
        k.add(f"{name}sheen{i}", (V, F), SHEEN, "body", mirror=mirror, **LOOSE)
    for i, (u0, t0, h) in enumerate(spots):
        O = [(u0 + h / w * math.cos(q), t0 + 1.5 * h / L * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
        k.add(f"{name}spot{i}", cutout(at, O, thick / 2 + 0.003, sunk=0.006, fine=0.3), SPOT, "body", mirror=mirror, **LOOSE)


def add_gown(b):
    # the skirt beneath: longer, bluer, its hems paling and turned out
    for i, (turn, L, w, fl) in enumerate(((14, 0.235, 0.03, 0.05), (52, 0.262, 0.046, 0.085), (96, 0.262, 0.046, 0.105), (140, 0.25, 0.046, 0.115))):
        petal(b, f"under{i}", turn, 0.372, 0.026, L, w, fl, UNDER, curl=0.022 if i else 0.01, wrap=0.6, spots=((0.1, 0.9, 0.0036), (-0.3, 0.84, 0.0028)) if i else ())
    # the wing-cases over it: a pair before, a pair behind, and the two long ones from the shoulders, thrown wide
    petal(b, "front", 34, 0.378, 0.032, 0.235, 0.06, 0.074, CASE, wrap=0.85, sheen=((0.1, 0.08, 0.32, 0.72, 0.055), (-0.28, 0.2, -0.3, 0.68, 0.045)), spots=((0.42, 0.86, 0.0075), (0.05, 0.9, 0.005), (-0.3, 0.86, 0.0042)))
    petal(b, "rear", 148, 0.39, 0.03, 0.225, 0.054, 0.092, CASE, wrap=0.8, sheen=((-0.1, 0.1, -0.2, 0.7, 0.055),), spots=((0.0, 0.88, 0.0068), (0.42, 0.8, 0.0045)))
    petal(b, "case", 100, 0.408, 0.044, 0.272, 0.05, 0.15, CASE, wrap=0.8, bow=1.3, sheen=((0.1, 0.12, 0.15, 0.72, 0.06),), spots=((0.3, 0.82, 0.0068), (-0.1, 0.9, 0.005), (0.0, 0.74, 0.0034)))


# ---- the body, the head -------------------------------------------------------------------------------------------------------
def add_body(b):
    k = b.k
    k.add("bodice", tube([(0, 0.002, 0.412), (0, 0.002, 0.38), (0, 0.004, 0.345)], [0.047, 0.04, 0.036], seg=20), BODICE, "body")
    k.add("collar", ell((0, -0.001, 0.42), (0.051, 0.047, 0.03)), COLLAR, "body")
    k.add("neck", tube([(0, -0.004, 0.42), (0, -0.01, 0.455)], [0.032, 0.034], seg=14), HEAD, "head")
    k.add("head", ell(HC, HR), HEAD, "head")
    k.add("chin", ell(HC + (0, -0.028, -0.026), (0.052, 0.042, 0.038)), HEAD, "head")
    # the collar's soft hem, run to points over the bodice
    n = 0
    for r, (up, m, L) in enumerate(((0.35, 12, 0.036), (-0.25, 14, 0.036))):
        for i in range(m):
            a = 2 * math.pi * (i + 0.5 * r) / m; fr = max(0.0, math.cos(a)) ** 4
            p, nr = on_ell((0, -0.001, 0.422), (0.051, 0.047, 0.03), (math.sin(a), -math.cos(a), up))
            k.add(f"hem{n}", lock(p - nr * 0.008, unit(nr[0], nr[1], 0) * 0.42 + (0, 0, -1), L * (1 + 0.45 * fr), 0.03, 0.018, up=nr, flick=0.14), (COLLAR, HEAD, "#8461BE")[(i + r) % 3], "body", fuse=False, surface="fur"); n += 1
    # the light under the back of the gown, in its dark ringed cup
    P = [(0.0, 0.03, 0.27), (0.006, 0.05, 0.215), (0.016, 0.068, 0.165)]
    k.add("tail", outward(tube(P, [0.034, 0.045, 0.048], seg=18, per=5)), "#4B3768", "body", **LOOSE)
    V, F = outward(ell((0.027, 0.084, 0.118), (0.055, 0.055, 0.062), rot=(18, 10, 0), sub=4))
    t = np.clip((0.165 - V[:, 2]) / 0.1, 0, 1)
    b.add("light", (V, F), None, "body", tint=ramp(t, [(0, "#E8C66A"), (0.3, GLOW2), (0.65, GLOW), (1, CREAM)]), glow=G, **LOOSE)


def add_limbs(b):
    k = b.k
    # the arms: from the shoulder to the elbow the body's, the forearm on the arm's own joint
    k.add("shoulder", lock((0.043, -0.008, 0.42), (0.72, -0.1, -0.8), 0.082, 0.056, 0.036, up=(0.7, -0.35, 0.6), flick=0.03), "#6E48A8", "body", mirror=True, **LOOSE)
    k.add("upperarm", outward(tube([(0.05, -0.008, 0.402), (0.069, -0.016, 0.355), (0.077, -0.022, 0.31)], [0.0125, 0.0125, 0.0115], seg=10, per=4)), LIMB, "body", mirror=True, **LOOSE)
    k.add("elbow", outward(ell((0.077, -0.022, 0.309), (0.0125, 0.0125, 0.0125), sub=2)), LIMB2, "arm{s}", mirror=True, **LOOSE)
    k.add("forearm", outward(tube([(0.077, -0.022, 0.31), (0.096, -0.05, 0.276), (0.12, -0.076, 0.247)], [0.0115, 0.0125, 0.0095], seg=10, per=4)), LIMB, "arm{s}", mirror=True, **LOOSE)
    for i, d in enumerate(((0.9, -0.4, 0.1), (0.75, -0.7, -0.35), (0.35, -0.8, -0.5))):
        p = np.array([0.119, -0.075, 0.248]); d = unit(*d)
        k.add(f"finger{i}", outward(tube([p, p + d * 0.018, p + d * (0.036 if i < 2 else 0.027) + (0, 0, 0.002)], [0.0095, 0.0078, 0.0028], seg=8, per=3)), LIMB, "arm{s}", mirror=True, **LOOSE)
    # the legs: thin, jointed at the hem, on pointed toes
    k.add("leg", outward(tube([(0.034, -0.01, 0.17), (0.038, -0.014, 0.115), (0.041, -0.008, 0.066), (0.042, -0.01, 0.04)], [0.0165, 0.0155, 0.0135, 0.0125], seg=12, per=4)), LIMB, "leg{s}", mirror=True, **LOOSE)
    k.add("foot", outward(tube([(0.042, -0.002, 0.052), (0.0425, -0.018, 0.034), (0.043, -0.042, 0.017), (0.043, -0.062, 0.0085)], [0.0135, 0.0185, 0.0145, 0.0065], seg=12, per=4)), LIMB2, "leg{s}", mirror=True, **LOOSE)


def add_feelers(b):
    y = lambda t: -0.03 + 0.012 * t
    S = spline([(0.022, y(0), 0.556), (0.034, y(0.3), 0.612), (0.054, y(0.7), 0.668), (0.084, y(1), 0.713), (0.12, y(1.2), 0.728), (0.155, y(1.2), 0.71), (0.17, y(1.2), 0.672)], per=6)
    s = np.linspace(0, 1, len(S)); V, F = tube(S, np.interp(s, [0, 0.3, 1], [0.0115, 0.0092, 0.0086]), seg=12, per=1)
    at = np.concatenate([[0, 0], s, [1, 1]]); at = np.concatenate([np.repeat(at, 12), [0, 1]])
    b.add("feeler", outward((V, F)), None, "ear{s}", tint=ramp(at, [(0, HEAD2), (0.6, "#6E4A9E"), (0.82, "#9474B4"), (1, "#EBD9B4")]), mirror=True, **LOOSE)
    # the curl: on from the arch's end, inward to its heart
    c = np.array([0.123, y(1.2), 0.671]); th = np.linspace(0, 1, 30)
    q = 0.02 - 2 * math.pi * 1.42 * th; r = 0.047 * (1 - th) + 0.0105 * th
    C = c + np.stack([r * np.cos(q), 0 * r, r * np.sin(q)], 1)
    V, F = tube(C, np.interp(th, [0, 0.12, 0.8, 1], [0.0104, 0.0108, 0.0097, 0.0087]), seg=12, per=1)
    at = np.concatenate([[0, 0], th, [1, 1]]); at = np.concatenate([np.repeat(at, 12), [0, 1]])
    b.add("curl", outward((V, F)), None, "ear{s}", tint=ramp(at, [(0, "#EBD9B4"), (0.12, GLOW), (0.6, GLOW), (1, CREAM)]), glow=G, mirror=True, **LOOSE)


# ---- the wings: along the wing (1 is its tip) and up from its line --------------------------------------------------------------
UPPER = [(0, 0.02), (0.16, 0.07), (0.38, 0.125), (0.62, 0.145), (0.84, 0.115), (0.97, 0.045), (1.0, -0.02), (0.92, -0.09), (0.74, -0.145), (0.5, -0.16), (0.27, -0.125), (0.1, -0.065), (0, -0.03)]
LOWER = [(0, 0.03), (0.2, 0.1), (0.5, 0.16), (0.78, 0.14), (0.96, 0.05), (1.0, -0.03), (0.86, -0.13), (0.58, -0.17), (0.28, -0.13), (0.09, -0.06), (0, -0.03)]
VEINS = {"wingU": [[(0.04, 0.0), (0.4, 0.04), (0.92, 0.02)], [(0.2, 0.02), (0.45, -0.04), (0.8, -0.1)], [(0.12, -0.02), (0.3, -0.07), (0.52, -0.135)], [(0.44, 0.045), (0.6, 0.08), (0.8, 0.09)]],
         "wingD": [[(0.05, 0.0), (0.4, 0.02), (0.9, 0.0)], [(0.2, 0.01), (0.42, -0.06), (0.66, -0.13)], [(0.35, 0.03), (0.55, 0.08), (0.76, 0.1)]]}


def add_wings(b):
    k = b.k
    for name, outline, L, root, ex, up in (("wingU", UPPER, 0.285, (0.024, 0.052, 0.412), unit(0.82, 0.3, 0.5), (-0.5, -0.1, 0.85)), ("wingD", LOWER, 0.175, (0.028, 0.058, 0.392), unit(0.88, 0.46, 0.06), (0, -0.16, 1.0))):
        ez = np.array(up, float); ez = unit(*(ez - ex * (ez @ ex))); n = np.cross(ex, ez); o = np.array(root, float)
        at = lambda u, v, lift: o + np.outer(np.atleast_1d(u) * L, ex) + np.outer(np.atleast_1d(v) * L, ez) + np.outer(np.atleast_1d(lift), n)
        q = spline([(x, y, 0) for x, y in outline], per=4, closed=True)[:, :2]
        c = q.mean(0); inner = c + (q - c) * (0.94, 0.89)
        k.add(name + "rim", outward(cutout(at, q, 0.004, sunk=0.008, fine=0.4)), VEIN, "wing{s}", fuse=False, mirror=True, surface="leaf")
        V, F = cutout(at, inner, 0.0052, sunk=0.0104, fine=0.12)
        u, v = (V - o) @ ex / L, (V - o) @ ez / L
        C = ramp(np.clip(u, 0, 1), [(0, "#C9B8E6"), (0.35, WING), (0.7, "#F1ECF8"), (1, "#E2D6F2")])
        C = C + (srgb("#D3F0E4") - C) * (0.5 * np.exp(-((u - 0.55) / 0.16) ** 2 - ((v + 0.06) / 0.05) ** 2))[:, None]        # a sheen of green, as mother of pearl has
        b.add(name, (V, F), None, "wing{s}", tint=C, fuse=False, mirror=True, surface="leaf")
        for i, P in enumerate(VEINS[name]):
            S = spline([(x, y, 0) for x, y in P], n=10)[:, :2]; T = np.gradient(S, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1)
            h = (0.0022 / L) * np.linspace(1.3, 0.6, 10)[:, None]
            k.add(f"{name}vein{i}", slab(np.vstack([S + N * h, (S - N * h)[::-1]]) * L, o, ex, ez, 0.0128), VEIN, "wing{s}", fuse=False, mirror=True, surface="leaf")


# ---- the trail of light ----------------------------------------------------------------------------------------------------------
TRAIL = [(0.045, 0.115, 0.082), (0.092, 0.145, 0.048), (0.146, 0.158, 0.062), (0.186, 0.172, 0.112), (0.222, 0.196, 0.15), (0.268, 0.222, 0.152)]


def add_trail(b):
    k = b.k
    face = unit(0.52, -0.85, 0.17)
    S = spline(TRAIL, n=60)
    k.add("trail", ribbon(TRAIL, [0.03, 0.034, 0.03, 0.022, 0.014, 0.0], thick=0.009, face=face), "#FFF0B4", "body", glow=G, **LOOSE)
    x = unit(*np.cross((0, 0, 1.0), face)); z = np.cross(face, x)
    # its motes: most and largest by her light, fewer and smaller along the way; some are stars of four points
    for i, (t, off, r, star) in enumerate(((0.04, 0.034, 0.0125, 0), (0.12, -0.03, 0.0105, 0), (0.17, 0.042, 0.021, 1), (0.25, 0.026, 0.0095, 0), (0.31, -0.031, 0.0115, 0), (0.38, 0.036, 0.0105, 0), (0.45, -0.032, 0.02, 1),
                                           (0.52, 0.034, 0.0095, 0), (0.6, -0.029, 0.0095, 0), (0.68, 0.034, 0.019, 1), (0.77, -0.026, 0.0085, 0), (0.86, 0.024, 0.0085, 0), (0.97, -0.02, 0.0075, 0), (1.0, 0.014, 0.0165, 1))):
        j = min(int(t * 59), 58); T = unit(*(S[j + 1] - S[j])); N = unit(*np.cross(face, T)); p = S[j] + N * off + face * 0.004
        if star:
            O = [((r if q % 2 == 0 else r * 0.3) * math.cos(q * math.pi / 4), (r * 1.25 if q % 2 == 0 else r * 0.3) * math.sin(q * math.pi / 4)) for q in range(8)]
            k.add(f"mote{i}", slab(O, p, x, z, 0.0085), CREAM, "body", glow=G, **LOOSE)
        else:
            k.add(f"mote{i}", outward(ell(p, (r, r, r), sub=2)), (GLOW2, GLOW)[i % 2], "body", glow=G, **LOOSE)


# u outward, v up: a great almond, its outer corner lifted, cut a little flat by the lash above
ALMOND = [(math.cos(t) * 1.0, math.sin(t) * (0.86 if math.sin(t) > 0 else 1.0) + 0.16 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]


def look(u, v):
    """Gold, deep at the top and pale below, with one large glint."""
    t = np.clip(0.5 - 0.6 * v, 0, 1)
    C = ramp(t, [(0, "#A85E1C"), (0.3, "#E59A28"), (0.6, GOLD), (1, "#FFE98C")])
    C[np.hypot(u, v - 0.1 * u) > 0.9] = srgb("#8A4A1E")
    C[np.hypot((u + 0.2) / 0.27, (v - 0.36) / 0.25) < 1] = srgb("#FFFFFF")
    C[np.hypot((u - 0.34) / 0.12, (v + 0.34) / 0.12) < 1] = srgb("#FFF7D8")
    return C


def lampyria(src, out):
    k = Kit(src, coat="skin")
    b = Bird(k)
    add_body(b)
    add_limbs(b)
    add_gown(b)
    add_feelers(b)
    add_wings(b)
    add_trail(b)
    for s in (1, -1):                                              # three small marks on the brow, two on each cheek
        for x, z, r in ((0.02, 0.553, 0.0055), (0.034, 0.548, 0.0038)) + (((0.0, 0.55, 0.0068),) if s > 0 else ()):
            p = np.array([x * s, -0.05, z]); p, n = on_ell(HC, HR, p - HC); k.decal(p, n, (r, r * 1.2), HEAD2, eps=0.003, rings=4, segs=20)
        for dx, dz, r in ((0.79, -0.42, 0.0045), (0.86, -0.3, 0.0034)):
            p, n = on_ell(HC, HR, (dx * s, -0.52, dz)); k.decal(p, n, (r, r), "#A98AD6", eps=0.003, rings=4, segs=18)
    b.build(voxel=0.0045, smooth=4, band=0.004, wband=0.025)
    p, _ = on_ell(HC, HR, unit(0.56, -0.83, 0.02)); n = unit(0.56, -0.83, 0.02)
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.002), n * (s, 1, 1)) for s in (1, -1)]
    lay = sibling("pincerex").lay_eyes
    def eyes(state):
        if state in ("Open", "Fierce"):                             # the lash: heavy over the eye, drawn out to a point, nothing under it
            for s, (q, m) in zip((1, -1), E):
                O = [(s * (1.09 * u + (0.42 * math.exp(-((t - 0.62) / 0.2) ** 2))), 1.09 * w + 0.15 * max(math.sin(t), -0.3) + 0.2 * math.exp(-((t - 0.62) / 0.2) ** 2)) for t, (u, w) in zip(np.linspace(0, 2 * math.pi, 40, endpoint=False), ALMOND)][::s]
                k.decal(q, m, (0.03, 0.031), INK, eps=0.003, rings=8, segs=110, outline=polygon(O))
        lay(k, state, E, (0.03, 0.031), ALMOND, look, HEAD, INK, rimwide=0.95, shut=1.0, line=0.16, rings=36, segs=110, lift=0.001)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    lampyria(*args())
