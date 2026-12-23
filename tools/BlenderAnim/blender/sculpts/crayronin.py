# Crayronin (No. 2342 of our own, grown from Crawdaunt) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/crayronin.py -- <the export's Crayronin.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2342-Crayronin.jpg): the rogue crayfish grown into a wandering
# swordsman: Crawdaunt's pincers are two long curved blades with a steel edge, carried low, a hooked thumb inside each;
# the star of its brow is a crest of red and black horns over a demon's mask; its shell is lacquered armour, black plates
# laced in red over shoulders, breast and tail; and on its back lies a shell like a straw hat, hung with weed.
# Bones: body (0, 0, 0.259), tail (0, 0.198, 0.216), arm{s} (+-0.086, -0.066, 0.302), head (0, -0.077, 0.346),
# leg{s}, hind{s}, hind{s}.001 (+-0.076, -0.044 / 0.055 / 0.132, 0.184).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, lathe, srgb, inside, smoothstep, unit, spline, axes, outward, sibling, args

an = sibling("anomalorex")
Bird, Limb, tile, fang = an.Bird, an.Limb, an.tile, an.fang

RED, RED_DARK, RED_LIGHT = "#7F303A", "#521E27", "#9A3C46"
NAVY, NAVY_LIGHT, INK = "#25293F", "#353A56", "#141524"
MASK, MASK_DARK, MASK_LIGHT, BONE = "#724D49", "#432A2B", "#8D635B", "#D2BBA2"
STRAW, STRAW_DARK, STRAW_LIGHT = "#9A8661", "#5F5038", "#B7A379"
LEG = "#69282F"
MOSS, MOSS2 = "#5C6A34", "#76823F"
STEEL, STEEL_LIGHT = "#98A2B2", "#DDE3E9"
EYE, EYE_GLOW = "#F6F58E", (0.85, 0.82, 0.25)

SPINE = Limb([(0, -0.115, 0.395), (0, -0.068, 0.358), (0, -0.012, 0.31), (0, 0.045, 0.262), (0.004, 0.1, 0.24)], [0.05, 0.078, 0.092, 0.078, 0.062], [0.066, 0.112, 0.118, 0.1, 0.084], (0, 0.6, 1))
TAIL = Limb([(0.004, 0.07, 0.25), (0.012, 0.14, 0.244), (0.035, 0.205, 0.2), (0.058, 0.238, 0.138), (0.068, 0.246, 0.09)], [0.062, 0.06, 0.052, 0.042, 0.03], [0.086, 0.08, 0.068, 0.054, 0.04], (0, 0.5, 1))


def add_body(b):
    b.add("trunk", SPINE.solid(0.0, 1.0), NAVY, "body")
    b.add("tail", TAIL.solid(0.0, 1.0), RED_DARK, "tail")
    b.add("keel", ell((0, 0.02, 0.222), (0.075, 0.1, 0.04)), RED_DARK, "body")
    b.add("neck", tube([(0, -0.085, 0.372), (0, -0.13, 0.39)], [0.06, 0.05]), INK, "head")
    # the breast: red plates that come to a point, each over the next, on wide black ones laced in red
    point = lambda d: (lambda u: d * (1 - abs(u)) - d * 0.4)
    for i, (t0, t1, a) in enumerate(((0.52, 0.8, 82), (0.34, 0.63, 84), (0.14, 0.47, 80))):
        tile(b, f"side{i}", SPINE, t0, t1, 180 - a, 180 + a, (0.004, 0.0115), NAVY, "body", rim=RED, jag=point(0.09), thick=0.008, r=0.0044, nu=21, dark=INK)
        tile(b, f"breast{i}", SPINE, t0, t1 - 0.03, 180 - a * 0.56, 180 + a * 0.56, (0.008, 0.0185), RED_LIGHT if i == 1 else RED, "body", rim=INK, jag=point(0.16), thick=0.008, r=0.0052, nu=17, dark=INK)
    for s in (1, -1):                                                               # and the skirt over the roots of the legs
        for i, (t0, t1) in enumerate(((0.8, 1.02), (0.6, 0.86))):
            tile(b, f"skirt{i}{s}", SPINE, t0, t1, 96 * s, 142 * s, (0.006, 0.018), NAVY, "body", rim=RED, thick=0.008, r=0.0042, nu=11, dark=INK)


def add_tail(b):
    E = [(0.86, 1.0), (0.7, 0.88), (0.54, 0.73), (0.38, 0.57), (0.22, 0.41), (0.05, 0.25)]
    for i, (t0, t1) in enumerate(E):
        tile(b, f"ring{i}", TAIL, t0, t1, -122, 122, (0.003, 0.0135), NAVY if i % 2 else NAVY_LIGHT, "tail", rim=RED, jag=lambda u: 0.035 * (1 - abs(u)) - 0.012, thick=0.009, r=0.0052, nu=23, dark=INK)
        for s in (1, -1):                                                            # the soft barbs under each ring
            p, q = TAIL.at([138 * s, 138 * s], [t1 - 0.03] * 2, [-0.004, 0.05]); fang(b, f"under{i}{s}", p, (q - p) + (0, 0, -0.02), 0.032, 0.0115, RED_DARK, "tail", hook=0.0, n=5)
    o = TAIL.P[-1]
    for i, (dx, dy, dz, L, w, c) in enumerate(((0, 0.42, -1, 0.092, 0.029, NAVY), (0.62, 0.42, -0.85, 0.098, 0.031, RED), (-0.62, 0.42, -0.85, 0.098, 0.031, RED), (1.15, 0.5, -0.42, 0.092, 0.027, RED_DARK), (-1.15, 0.5, -0.42, 0.092, 0.027, RED_DARK))):
        fluke(b, f"fluke{i}", o + np.array([dx * 0.018, 0.004 - 0.004 * (i > 0), 0.012]), (dx, dy, dz), L, w, (0.1, 1, 0.45), c)


def fluke(b, name, p, d, L, w, face, colour):
    """A blade of the tail's fan: broad and square at its end, a rib down it."""
    d = unit(*d); f = np.array(face, float); f = unit(*(f - d * (f @ d))); s = np.cross(d, f); t = np.array([0, 0.25, 0.6, 0.86, 0.97, 1.0]); g = w * np.array([0.42, 0.72, 1.0, 1.0, 0.78, 0.42]); h = 0.009 * np.array([1.2, 1.1, 1, 0.8, 0.5, 0.25])
    V = np.concatenate([[p + d * L * a + s * x * k + f * y * q for x, y in ((-1, 0.3), (0, 1.1), (1, 0.3), (1, -0.3), (0, -1.0), (-1, -0.3))] for a, k, q in zip(t, g, h)])
    F = [[i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j] for i in range(5) for j in range(6)] + [list(range(6))[::-1], [30 + j for j in range(6)]]
    c = np.tile([0.85, 1.25, 0.85, 0.8, 1.1, 0.8], 6) * np.repeat(np.interp(t, [0, 0.4, 1], [0.7, 1, 1.05]), 6)
    b.add(name, outward((V, F)), None, "tail", tint=np.clip(srgb(colour) * c[:, None], 0, 1), fuse=False, surface="shell")


# ---- the hat ---------------------------------------------------------------------------------------------------------------------------
HAT, HAX, HATS = np.array([0.0, 0.078, 0.404]), unit(0, 0.25, 1), 1.17
HA, HB = np.array([1.0, 0, 0]), np.cross(HAX, (1.0, 0, 0))


def hat_at(a, r, h):
    r, h = r * HATS, h * HATS                                                          # a round from the front toward +X
    return HAT + HA * r * np.sin(a) - HB * r * np.cos(a) + HAX * h


def add_hat(b):
    """A shell like a hat of straw: three skirts of stalks, each over the next, a cord round each, its brim broken."""
    seg = 90; a = np.linspace(0, 2 * math.pi, seg, endpoint=False); rs = np.random.RandomState(42)
    stalk = 0.78 + 0.34 * rs.rand(seg); stalk[::7] *= 0.62
    brim = 1 + 0.018 * np.sin(5 * a + 1) - 0.055 * (rs.rand(seg) > 0.86) - 0.02 * rs.rand(seg)
    rows = [(0.0, 0.0385, STRAW_DARK, 0.6), (0.1, 0.018, STRAW_DARK, 0.6), (0.172, -0.012, STRAW_DARK, 0.7), (0.181, -0.008, STRAW, 0.9), (0.18, 0.0, STRAW, 1.0), (0.15, 0.0175, STRAW, 1.0), (0.121, 0.0345, STRAW, 0.8), (0.12, 0.035, STRAW_DARK, 0.7),
            (0.1275, 0.037, STRAW_LIGHT, 0.9), (0.127, 0.0425, STRAW, 1.02), (0.098, 0.061, STRAW, 1.0), (0.067, 0.0785, STRAW, 0.8), (0.066, 0.079, STRAW_DARK, 0.7), (0.0735, 0.081, STRAW_LIGHT, 0.9), (0.073, 0.0865, STRAW, 1.04), (0.036, 0.1085, STRAW, 1.0), (0.008, 0.124, STRAW_LIGHT, 0.95), (0.0, 0.126, STRAW, 0.9)]
    V, C, F, ring = [], [], [], []
    for i, (r, h, c, g) in enumerate(rows):
        if r == 0:
            ring.append([len(V)]); V.append(hat_at(0, 0, h)); C.append(srgb(c) * g); continue
        k = brim if i in (2, 3, 4) else 1 + (brim - 1) * 0.35 * (i in (8, 9, 13, 14))
        ring.append(list(range(len(V), len(V) + seg))); V += [hat_at(q, r * w, h) for q, w in zip(a, np.broadcast_to(k, seg))]
        st = np.roll(stalk, 13 * (i // 6)); C += [srgb(c) * g * (w if i > 2 else 0.8) for w in st]
    for p, q in zip(ring, ring[1:]):
        for j in range(seg):
            n = (j + 1) % seg
            F.append([p[0], q[n], q[j]] if len(p) == 1 else [p[j], p[n], q[0]] if len(q) == 1 else [p[j], p[n], q[n], q[j]])
    b.add("hat", outward((np.array(V), F)), None, "body", tint=np.clip(np.array(C), 0, 1), fuse=False, surface="leaf")
    for i, (r, h) in enumerate(((0.1785, 0.0), (0.1255, 0.042), (0.0715, 0.086))):
        L = [hat_at(q, r * (1 if i else 1 + 0.018 * math.sin(5 * q + 1) - 0.014), h) for q in np.linspace(0, 2 * math.pi, 41)]
        b.add(f"cord{i}", outward(tube(L, [0.0052] * 41, seg=6, per=1)), STRAW_LIGHT, "body", fuse=False, surface="leaf")
    # weed: a mat of it on the crown's far side, and rags of it that hang from the brim
    for i, (q, r, h, w) in enumerate(((60, 0.1, 0.066, 0.034), (150, 0.09, 0.07, 0.042), (172, 0.135, 0.032, 0.03), (205, 0.15, 0.022, 0.028), (-70, 0.14, 0.03, 0.026), (95, 0.155, 0.02, 0.03))):
        p = hat_at(math.radians(q), r, h); n = unit(*(HAX + (p - HAT) * 3.2)); x, y = axes(n); u, F_ = ell((0, 0, 0), (1, 1, 1), sub=2); th = np.arctan2(u[:, 1], u[:, 0])
        g = (1 + 0.3 * np.sin(3 * th + q) + 0.18 * np.sin(7 * th + 2 * q))[:, None]
        b.add(f"mat{i}", outward((p + (u * (w, w * 0.8, 0.0062) * np.concatenate([g, g, np.ones_like(g)], 1)) @ np.stack([x, y, n]), F_)), (MOSS, MOSS2)[i % 2], "body", fuse=False, surface="leaf")
    for i, (q, L) in enumerate(((28, 0.05), (52, 0.085), (68, 0.055), (92, 0.1), (104, 0.065), (128, 0.09), (150, 0.06), (176, 0.085), (200, 0.055), (222, 0.095), (238, 0.06), (262, 0.085), (284, 0.055), (308, 0.08), (326, 0.05))):
        q = math.radians(q); p = hat_at(q, 0.176, 0.001); o = unit(*(hat_at(q, 1, 0) - hat_at(q, 0, 0))) * (1, 1, 0); t = np.array([-o[1], o[0], 0]); wv = 0.009 * (-1) ** i
        P = np.array([p - o * 0.02 + (0, 0, 0.011), p + o * 0.006 + (0, 0, 0.002), p + o * 0.007 + t * wv + (0, 0, -L * 0.4), p + o * 0.004 - t * wv * 0.7 + (0, 0, -L * 0.75), p + o * 0.005 + t * wv * 0.5 + (0, 0, -L)])
        R = Limb(P, [0.004, 0.0058, 0.0052, 0.0044, 0.0012], [0.012, 0.0145, 0.0105, 0.0085, 0.0015], o + (0, 0, 0.3), n=30)
        b.add(f"weed{i}", R.solid(nt=11, na=8), (MOSS, MOSS2)[(i // 2) % 2], "body", fuse=False, surface="leaf")


# ---- the head: a demon's mask under a crest of horns -----------------------------------------------------------------------------------------
H = np.array([0.0, -0.172, 0.39])


def add_head(b):
    b.add("skull", ell(H + (0, 0.014, 0.006), (0.066, 0.068, 0.055)), MASK, "head")
    b.add("muzzle", ell(H + (0, -0.044, -0.016), (0.043, 0.034, 0.03)), MASK, "head")
    b.add("cheek", ell(H + (0.043, 0.004, -0.017), (0.031, 0.044, 0.034)), MASK, "head", mirror=True)
    b.add("chin", ell(H + (0, -0.03, -0.05), (0.036, 0.034, 0.018)), MASK_DARK, "head")
    b.add("socket", ell(H + (0.04, -0.038, 0.012), (0.026, 0.02, 0.019)), MASK_DARK, "head", mirror=True)
    st = dict(fuse=False, surface="shell")
    # the brow: a visor of two slabs that meet in a beak over the nose and stand out over the eyes
    for s in (1, -1):
        P = [H + np.array(q) * (s, 1, 1) for q in ((-0.002, -0.098, 0.016), (-0.002, -0.088, 0.004), (-0.002, -0.06, 0.05), (0.03, -0.068, 0.028), (0.064, -0.028, 0.038), (0.062, -0.032, 0.029), (0.068, 0.002, 0.036), (0.056, -0.012, 0.058), (0.03, -0.045, 0.056), (-0.002, -0.05, 0.012), (0.05, 0.0, 0.03))]
        V, F = hull(P, merge=6); C = np.zeros((len(V), 3))
        for f in F:
            n = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); n /= np.linalg.norm(n) + 1e-12; C[f] = srgb(MASK_LIGHT) * (0.72 + 0.32 * max(n[2], 0))
        b.add(f"visor{s}", (V, F), None, "head", tint=np.clip(C, 0, 1), **st)
        for i, (x, y, z, L, r) in enumerate(((0.011, -0.075, -0.026, 0.026, 0.0075), (0.028, -0.064, -0.026, 0.032, 0.0085))):         # the mask's broken teeth
            fang(b, f"tooth{s}{i}", H + (x * s, y, z), (0.1 * s, -0.25, -1), L, r, BONE, "head", hook=0.0)
        fang(b, f"tusk{s}", H + (0.018 * s, -0.062, -0.056), (0.1 * s, -0.3, 1), 0.021, 0.0068, BONE, "head", hook=0.0)
        M = Limb([H + np.array(q) * (s, 1, 1) for q in ((0.046, -0.028, -0.036), (0.066, -0.062, -0.05), (0.06, -0.094, -0.066), (0.036, -0.108, -0.074), (0.014, -0.108, -0.066))], [0.019, 0.0205, 0.0165, 0.0105, 0.0015], [0.0165, 0.018, 0.0145, 0.0095, 0.0015], (s, -0.4, 0), n=40)
        V, F = M.solid(nt=18, na=12); k = np.concatenate([np.repeat(np.linspace(0, 1, 18), 12), [0, 1]])[:, None]
        b.add(f"mandible{s}", (V, F), None, "head", tint=srgb(MASK) * (1 - k) + srgb(MASK_LIGHT) * k, **st)
        Q = spline([H + np.array(q) * (s, 1, 1) for q in ((0.03, -0.068, -0.012), (0.052, -0.09, -0.02), (0.078, -0.085, -0.008), (0.1, -0.066, -0.014))], n=14)
        b.add(f"whisker{s}", outward(tube(Q, np.interp(np.linspace(0, 1, 14), [0, 1], [0.0062, 0.0026]), seg=8, per=1)), MASK_LIGHT, "head", **st)
        for i, (y, z) in enumerate(((-0.014, -0.012), (0.006, -0.008), (-0.004, -0.026), (0.018, -0.022))):                 # the pits of its cheeks
            c = H + np.array([0.043, 0.004, -0.017]); d = unit(1, (y - 0.004) / 0.044 * 0.8, (z + 0.017) / 0.034 * 0.8); p = c + d / math.sqrt(((d / np.array([0.031, 0.044, 0.034])) ** 2).sum())
            b.add(f"pit{s}{i}", outward(((p * (s, 1, 1)) + ell((0, 0, 0), (0.0026, 0.0055, 0.004), sub=2)[0], ell((0, 0, 0), (1, 1, 1), sub=2)[1])), MASK_DARK, "head", fuse=False)
    # the crest: a fan of horns, black at their ends and red at their roots, with red flames between
    b.add("crestroot", ell(H + (0, 0.004, 0.056), (0.058, 0.036, 0.024)), RED, "head")
    k_ = 0
    for a, L, w, tone, back in ((0, 0.168, 0.0225, 0, 0.36), (21, 0.145, 0.018, 0, 0.42), (-21, 0.136, 0.018, 0, 0.42), (43, 0.13, 0.018, 0, 0.36), (-43, 0.122, 0.018, 0, 0.36), (68, 0.078, 0.015, 0, 0.3), (-68, 0.074, 0.015, 0, 0.3),
                                (10, 0.112, 0.0175, 1, 0.2), (-11, 0.106, 0.0175, 1, 0.2), (32, 0.092, 0.0165, 1, 0.2), (-32, 0.088, 0.0165, 1, 0.2), (56, 0.066, 0.0145, 1, 0.15), (-56, 0.063, 0.0145, 1, 0.15)):
        q = math.radians(a); d = np.array([math.sin(q), 0, math.cos(q)]); z = np.array([0, 0, 1.0]); y = np.array([0, 1.0, 0])
        o = H + np.array([0.046 * math.sin(q), 0.004 - 0.012 * tone, 0.05 + 0.014 * math.cos(q)])
        turn = d * 0.55 + z * 0.45 if abs(a) > 20 else d
        P = [o - d * 0.012, o + d * L * 0.3 + y * L * back * 0.1, o + d * L * 0.62 + y * L * back * 0.38, o + d * L * 0.62 + unit(*turn) * L * 0.4 + y * L * back]
        N = Limb(P, [w * 0.62, w * 0.72, w * 0.46, 0.0012], [w * 0.95, w * 1.12, w * 0.72, 0.0012], (0, -1, 0.2), n=40)
        V, F = N.solid(nt=16, na=10); t = np.concatenate([np.repeat(np.linspace(0, 1, 16), 10), [0, 1]])[:, None]; g = smoothstep(0.24, 0.42, t)
        b.add(f"horn{k_}", (V, F), None, "head", tint=srgb(RED) * (1 - g) + srgb(NAVY) * g if tone == 0 else srgb(RED_DARK) * (1 - t) + srgb(RED_LIGHT) * t, **st); k_ += 1


# ---- the legs --------------------------------------------------------------------------------------------------------------------------------------
def add_legs(b):
    st = dict(fuse=False, mirror=True, surface="shell")
    for i, (bone, y0, y1, x1, g) in enumerate((("leg{s}", -0.035, -0.09, 0.182, 0.9), ("hind{s}", 0.035, 0.05, 0.202, 0.87), ("hind{s}.001", 0.09, 0.158, 0.178, 0.84))):
        A, K, J, T = np.array([0.062, y0, 0.215]), np.array([x1 * 0.83, y0 * 0.35 + y1 * 0.65, 0.228]), np.array([x1, y1, 0.098]), np.array([x1 * 1.03, y1 * 1.12, 0.0])
        b.add(f"hip{i}", ell(A + (0.012, 0, 0), (0.036, 0.034, 0.032)), RED_DARK, bone, mirror=True)
        for nm, p, q, r0, r1, c in (("a", A, K, 0.0235, 0.026, LEG), ("b", K, J, 0.0245, 0.0205, LEG), ("c", J, T, 0.0195, 0.003, RED_DARK)):
            d = q - p; h = np.linalg.norm(d); rows = [(0, -0.03), (r0 * 0.7, -0.03), (r0 * g, 0.08), (r0 * 0.88 * g, 0.4), (r1 * 0.95 * g, 0.8), (r1 * 1.12 * g, 0.93), (r1 * 0.8 * g, 1.0), (0, 1.0)] if nm != "c" else [(0, -0.05), (r0 * 0.8, -0.04), (r0 * 1.05 * g, 0.12), (r0 * 0.74 * g, 0.5), (r0 * 0.4 * g, 0.8), (0, 1.0)]
            V, F = lathe(p, d, [(r, t * h) for r, t in rows], seg=12); k = np.clip((V - p) @ (d / h) / h, 0, 1)[:, None]
            tip = srgb(NAVY) if nm == "c" else srgb(c) * 0.72
            b.add(f"leg{i}{nm}", (V, F), None, bone, tint=srgb(LEG) * (1 - k ** 2) + tip * k ** 2, **st)
        for nm, p in (("k", K), ("j", J)):
            b.add(f"joint{i}{nm}", ell(p, (0.0235 * g, 0.0235 * g, 0.022 * g) if nm == "k" else (0.0195 * g,) * 3, sub=2), NAVY, bone, **st)
        fang(b, f"spur{i}", J + (T - J) * 0.45, (T - J) + np.array([0.0, -0.035, 0.012]), 0.045, 0.0085, NAVY, bone, side=(0, -1, 0), hook=0.12, mirror=True)


# ---- the arms and their blades ------------------------------------------------------------------------------------------------------------------------
def add_arms(b):
    S, E = np.array([0.112, -0.052, 0.348]), np.array([0.162, -0.075, 0.268])
    b.add("ball", ell(S, (0.05, 0.05, 0.046)), NAVY, "arm{s}", mirror=True)
    up = Limb([S + (-0.022, 0.012, 0.036), (S + E) / 2 + (0.012, 0.004, 0.012), E], [0.042, 0.044, 0.032], [0.052, 0.05, 0.034], (1, -0.25, 0.45), n=50)
    b.add("upper", up.solid(0.1, 1.0), RED_DARK, "arm{s}", mirror=True)
    for i, (t0, t1, a, l0, l1) in enumerate(((0.42, 0.9, 116, 0.003, 0.016), (0.2, 0.64, 118, 0.003, 0.021), (-0.02, 0.4, 120, -0.004, 0.027))):
        tile(b, f"pauldron{i}", up, t0, t1, -a, a, (l0, l1), (RED, NAVY, NAVY_LIGHT)[i], "arm{s}", rim=RED_LIGHT if i else RED, jag=lambda u: 0.05 * (1 - abs(u)) - 0.02, thick=0.009, r=0.0055, nu=21, mirror=True, dark=INK)
    b.add("elbow", ell(E, (0.034, 0.034, 0.033)), "#3A3A48", "arm{s}", mirror=True)
    # the blade: u along it from the elbow, v across it (its edge outward), its broad face up and to the front
    n = unit(0.3, -0.62, 0.72); d = np.array([0.13, -0.72, -0.68]); d = unit(*(d - n * (d @ n))); e = np.cross(d, n); e = e if e[0] > 0 else -e
    LEN = 0.398; u = np.concatenate([np.linspace(0, 0.44, 12), np.linspace(0.47, 0.96, 17), [0.985, 1.0]]); m = len(u); K = lambda x, y: np.interp(u, x, y)
    v0 = K([0, 0.05, 0.16, 0.32, 0.42, 0.47, 0.7, 0.9, 1], [-0.024, -0.036, -0.053, -0.052, -0.034, -0.026, -0.0265, -0.029, -0.0345])      # inner side
    v1 = K([0, 0.05, 0.16, 0.32, 0.42, 0.55, 0.7, 0.85, 0.95, 1], [0.024, 0.034, 0.047, 0.05, 0.049, 0.047, 0.036, 0.013, -0.014, -0.033])  # its edge
    v0 = v0 + np.where((u > 0.45) & (u < 0.9), 0.0052 * (np.arange(m) % 2), 0)
    ht = K([0, 0.08, 0.2, 0.34, 0.45, 0.7, 1], [0.028, 0.036, 0.04, 0.031, 0.0165, 0.012, 0.004])
    w = v1 - v0; vr = v0 + w * K([0, 0.2, 0.36, 0.44, 0.5, 0.9, 1], [0.75, 0.6, 0.52, 0.3, 0.17, 0.2, 0.3]) + 0.004 * np.sin(u * 70) * (u < 0.42)        # where red gives way to black
    vs = v1 - w * K([0, 0.33, 0.38, 0.5, 0.85, 1], [0.004, 0.004, 0.16, 0.36, 0.46, 0.5])                                                   # and black to steel
    cols = [(v0, 0.22, RED_DARK), ((v0 + vr) / 2, 0.86, RED), (vr, 1.0, RED), (vr, 1.0, NAVY), ((vr + vs) / 2, 0.92, NAVY_LIGHT), (vs, 0.62, NAVY), (vs, 0.62, STEEL), (v1, 0.05, STEEL_LIGHT)]
    under = [(v1, -0.05, STEEL_LIGHT), (vs, -0.5, STEEL), (vs, -0.5, NAVY), ((v0 + vs) / 2, -0.85, NAVY), (v0, -0.22, RED_DARK)]
    G, C = [], []
    for v, h, c in cols + under:
        G.append(E[None] + d * (u * LEN)[:, None] + e * v[:, None] + n * (ht * h)[:, None]); col = np.tile(srgb(c), (m, 1))
        if c in (STEEL, STEEL_LIGHT):
            col = np.where((u < 0.36)[:, None], srgb(NAVY)[None], col); col = col * np.interp(u, [0.6, 0.63, 0.69, 0.72], [1.0, 0.84, 0.84, 1.0])[:, None]
        C.append(col)
    q = len(G); V = np.stack(G, 1).reshape(-1, 3); C = np.stack(C, 1).reshape(-1, 3)
    F = [[i * q + j, i * q + (j + 1) % q, i * q + q + (j + 1) % q, i * q + q + j] for i in range(m - 1) for j in range(q) if j not in (2, 5, 9)] + [list(range(q))[::-1], [(m - 1) * q + j for j in range(q)]]
    F += [[i * q + j, i * q + j + 1, i * q + q + j + 1, i * q + q + j] for i in range(m - 1) for j in (2, 5, 9)]                             # the colour's seams, closed though they have no width
    b.add("blade", outward((V, F)), None, "arm{s}", tint=np.clip(C, 0, 1), fuse=False, mirror=True, surface="metal")
    at = lambda x, y, z=0.0: E + d * x * LEN + e * y + n * z
    for i, (x, y, L) in enumerate(((0.1, 0.038, 0.03), (0.18, 0.045, 0.036), (0.27, 0.047, 0.032), (0.34, 0.046, 0.024))):                    # thorns along its back
        fang(b, f"thorn{i}", at(x, y, 0.006), e * 1.0 - d * 0.55 + n * 0.25, L, 0.012, NAVY, "arm{s}", side=-d, hook=0.15, mirror=True, n=5)
    for i, (x, y) in enumerate(((0.14, -0.02), (0.22, -0.034), (0.26, -0.006))):
        b.add(f"boss{i}", outward((at(x, y, 0.036 - 0.03 * max(x - 0.2, 0)) + ell((0, 0, 0), (0.0085, 0.0085, 0.006), sub=2)[0], ell((0, 0, 0), (1, 1, 1), sub=2)[1])), RED_LIGHT, "arm{s}", fuse=False, mirror=True, surface="shell")
    # the thumb: a hooked claw on the inner side, black, its inside red and toothed
    P = [at(0.24, -0.03), at(0.33, -0.066, 0.004), at(0.45, -0.088, 0.004), at(0.57, -0.082, 0.002), at(0.665, -0.058, 0.0)]
    M = Limb(P, [0.026, 0.0275, 0.0225, 0.015, 0.0015], [0.022, 0.023, 0.018, 0.0125, 0.0015], -e, n=50)
    V, F = M.solid(nt=20, na=14); a = np.concatenate([np.tile(np.linspace(0, 360, 14, endpoint=False), 20), [0, 0]]); k = (np.abs(((a + 180) % 360) - 180) > 115)[:, None]
    b.add("thumb", (V, F), None, "arm{s}", tint=np.where(k, srgb(RED)[None], srgb(NAVY)[None]), fuse=False, mirror=True, surface="shell")
    for i, t in enumerate((0.42, 0.56, 0.7)):
        p, r = M.at([180, 180], [t, t], [-0.003, 0.05]); fang(b, f"thumbtooth{i}", p, r - p, 0.014, 0.0075, RED_LIGHT, "arm{s}", hook=0.0, mirror=True, n=5)


def crayronin(src, out):
    k = Kit(src, coat="shell"); b = Bird(k)
    add_body(b); add_tail(b); add_hat(b); add_head(b); add_legs(b)
    b.build(voxel=0.0055, smooth=3, band=0.005, wband=0.03)
    add_arms(b)
    b.build(voxel=0.0055, smooth=3, band=0.005, wband=0.03, name="arms")

    P, F, _ = k.surfaces[k.name]; T = BVHTree.FromPolygons(P.tolist(), F); X = {}
    for s in (1, -1):
        n = unit(0.72 * s, -1, 0.08); o = H + np.array([0.0435 * s, -0.045, 0.0115]); X[s] = (np.array(T.ray_cast(Vector(o + n * 0.2), Vector(-n))[0]), n)
    RX, RY = 0.0212, 0.016
    def eyes(state):
        for s in (1, -1):
            p, n = X[s]; x = unit(*np.cross((0, 0, 1.0), n)) * s; y = unit(*np.cross(n, x)) * s; st = dict(fuse=False)
            def lens(half, cut, lift, fat):
                V, F = ell((0, 0, 0), (half[0], half[1], half[1] * fat), sub=3); V[:, 1] = np.minimum(V[:, 1], cut[0] * half[1] + cut[1] * V[:, 0])
                return outward((p + n * lift + V @ np.stack([x, y, n]), F))
            if state in ("Open", "Fierce"):
                cut = (0.5, 0.32) if state == "Open" else (0.12, 0.55)
                b.add(f"rim{s}", lens((RX * 1.28, RY * 1.36), (cut[0] + 0.12, cut[1]), 0.0, 0.3), INK, "head", **st)
                b.add(f"eye{s}", lens((RX, RY), cut, 0.0035, 0.38), EYE, "head", glow=EYE_GLOW, **st)
                if state == "Fierce":
                    L = [p + x * u * RX + y * ((cut[0] + 0.24) * RY + cut[1] * u * RX) + n * (0.0095 - 0.006 * u * u) for u in np.linspace(-1.2, 1.2, 7)]
                    b.add(f"lid{s}", outward(tube(L, [0.002, 0.0042, 0.005, 0.005, 0.005, 0.0042, 0.002], seg=8, per=2)), MASK_LIGHT, "head", surface="shell", **st)
            else:
                b.add(f"rim{s}", lens((RX * 1.28, RY * 1.36), (0.62, 0.32), 0.0, 0.3), INK, "head", **st)
                f = {"Shut": lambda u: -0.12 - 0.4 * (1 - u * u) + 0.1 * u, "Smile": lambda u: -0.35 + 0.62 * (1 - u * u) + 0.1 * u}.get(state); U = np.linspace(-0.95, 0.95, 9)
                for j, R in enumerate([[(u, f(u)) for u in U]] if f else [[(-0.95, -0.1), (0, 0.2), (0.95, 0.5)], [(-0.95, -0.1), (0, -0.38), (0.95, -0.62)]]):
                    L = [p + x * u * RX + y * v * RY + n * (0.0068 - 0.0028 * u * u) for u, v in R]
                    b.add(f"line{s}{j}", outward(tube(L, np.interp(np.linspace(0, 1, len(L)), [0, 0.3, 0.7, 1], [0.0014, 0.0036, 0.0036, 0.0014]), seg=8, per=2)), EYE, "head", glow=EYE_GLOW, **st)
    plain = k.build
    def coloured(**kw):
        k.build = plain; ob = b.build(**kw); k.build = coloured
        return ob
    k.build = coloured; k.eye_states(eyes); k.build = plain
    k.export(out)


if __name__ == "__main__":
    crayronin(*args())
