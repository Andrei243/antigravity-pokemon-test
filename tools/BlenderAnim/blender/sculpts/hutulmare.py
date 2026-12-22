# Hutulmare (Huțulmare, Carpathia No. 10128), sculpted from nothing on the skeleton and clips of the game's own export of
# it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/hutulmare.py -- <the export's Hutulmare.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10128-Hutulmare.jpg) and its brief: Hutulet grown into the mountain
# pack horse. The foal's frame (sibling("hutulet")) by a table of its own: a deep bay body on four strong legs, barred
# above the fetlock and feathered in black over the hooves; a high neck under a long black mane that falls in heavy locks
# to the shoulder, a forelock over the brow, a quiet dark eye, a grey muzzle; a tail to the ground. On its back a wooden
# saddle with its horn over a woven caparison edged in black, red and white, a rolled rug behind it, and on each side a
# chest of planks bound with buckled straps; a woven breast collar and crupper hung with tassels, a stirrup, a girth.
#
# Everything it carries is on the body bone. Its Tale Form is built from it (hutulmaretale.py): hutulmare(..., tone={one of
# the colours' names in hutulet.py: another}) changes its colours, and its locks are named forelock*, mane* and tail*.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, slab, srgb, inside, smoothstep, unit, spline, outward, sibling, args

hl = sibling("hutulet")
hz, lu, m, Fur, loft, mix, build, tint = hl.hz, hl.lu, hl.m, hl.Fur, hl.loft, hl.mix, hl.build, hl.tint
COAT, COATD, COATL, MANE, MANEL, MANED, LEG = "#7A4229", "#582E21", "#935635", hl.MANE, hl.MANEL, hl.MANED, hl.LEG
WOOD, WOODL, WOODD, STRAP, STRAPL, METAL, METALD = "#75543A", "#8B6747", "#4C3626", "#6E422C", "#8A5839", "#85898F", "#4C4F55"
RED, WHITE, BLACK = hl.RED, "#EADCCB", "#25201F"


class Mare(hl.Foal):
    YAW, VOXEL = -19, 0.0126
    TRUNK = ((-0.36, 0.53, 0.1, 0.12, 0.115), (-0.29, 0.52, 0.15, 0.18, 0.155), (-0.15, 0.505, 0.175, 0.205, 0.168), (0.02, 0.5, 0.18, 0.2, 0.165), (0.17, 0.505, 0.178, 0.185, 0.172), (0.3, 0.52, 0.15, 0.16, 0.155), (0.375, 0.53, 0.095, 0.11, 0.11))
    NECK = (((0, -0.2, 0.57), 0.125, 0.14, 0.16), ((0, -0.29, 0.68), 0.102, 0.12, 0.135), ((0, -0.345, 0.775), 0.088, 0.098, 0.11), ((0, -0.37, 0.83), 0.08, 0.085, 0.09))
    FORE = (((0.12, -0.215, 0.4), 0.075, 0.105, 0.1), ((0.128, -0.215, 0.29), 0.064, 0.074, 0.072), ((0.13, -0.222, 0.21), 0.054, 0.058, 0.054), ((0.13, -0.212, 0.14), 0.043, 0.044, 0.047), ((0.13, -0.204, 0.09), 0.049, 0.048, 0.056), ((0.13, -0.222, 0.052), 0.05, 0.053, 0.05))
    HIND = (((0.112, 0.25, 0.42), 0.085, 0.13, 0.125), ((0.126, 0.222, 0.29), 0.068, 0.082, 0.085), ((0.13, 0.262, 0.2), 0.051, 0.052, 0.063), ((0.13, 0.262, 0.135), 0.043, 0.045, 0.048), ((0.13, 0.258, 0.09), 0.049, 0.049, 0.057), ((0.13, 0.238, 0.052), 0.05, 0.054, 0.05))
    STEP = dict(foreR=-0.014, foreL=0.014, hindR=0.022, hindL=-0.03)
    HOOFR, HOOFH = 0.057, 0.058
    HEAD, SIZE, HYAW, HPITCH = (-0.002, -0.405, 0.838), 0.104, -4, 0
    FACE = (((0, 0.0, 0.03), 0.82, 0.84, 0.86), ((0, -0.46, -0.4), 0.72, 0.64, 0.78), ((0, -0.98, -0.94), 0.53, 0.48, 0.55), ((0, -1.32, -1.34), 0.48, 0.42, 0.45), ((0, -1.48, -1.54), 0.41, 0.34, 0.36))
    CHEEK = ((0.36, -0.12, -0.52), (0.36, 0.52, 0.5))


def box(c, X, half, bevel=0.12):
    """A block with its edges taken off, half its three half sizes along the rows of X."""
    P = []; e = min(half) * bevel * 2
    for a in (1, -1):
        for b in (1, -1):
            for d in (1, -1):
                for i in range(3):
                    v = np.array(half, float) - e; v[i] += e; P.append(np.array(c, float) + (np.array((a, b, d)) * v) @ X)
    return hull(P, merge=1)


def chest(k, name, c, X, half, seed):
    """A chest of planks: X its axes (out from the horse, along it, up). Straps over the lid with their buckles, a clasp, iron
    studs. In pieces that stay crisp."""
    rs = np.random.RandomState(seed); x, y, z = X; hx, hy, hz_ = half; c = np.array(c, float); S, C = [], []
    def put(shape, colour):
        S.append(shape); C.append(np.tile(srgb(colour) * rs.uniform(0.86, 1.1), (len(shape[0]), 1)))
    put(box(c, X, (hx * 0.96, hy * 0.97, hz_ * 0.97)), WOODD); n = 4; h = hz_ * 1.5 / n
    for i in range(n):                                       # the walls
        w = c + z * (-hz_ + h * (i + 0.5)); put(box(w + x * (hx - 0.004), X, (0.009, hy, h * 0.47)), (WOOD, WOODL)[i % 2])
        for s in (1, -1):
            put(box(w + y * s * (hy - 0.004), X, (hx * 0.92, 0.009, h * 0.47)), (WOODL, WOOD)[i % 2])
    L = hz_ * 0.25                                           # the lid
    for i in range(3):
        put(box(c + z * (hz_ - L * 0.2) + x * hx * (2 / 3 * (i - 1)), X, (hx * 0.33, hy * 1.05, 0.011)), (WOOD, WOODL, WOOD)[i])
    put(box(c + z * (hz_ - L) + x * (hx + 0.001), X, (0.011, hy * 1.05, L * 0.86)), WOODL)
    for s in (1, -1):
        put(box(c + z * (hz_ - L) + y * s * (hy + 0.001), X, (hx, 0.011, L * 0.86)), WOOD)
    tint(k, name, m.join(S), np.vstack(C), "body", surface="skin")
    S, C = [], []; f = c + x * (hx + 0.0125)
    for s in (1, -1):                                        # two straps, each with its buckle and its loose end
        o = y * s * hy * 0.5
        put(box(f + o + z * (hz_ * 0.02), X, (0.0045, 0.0125, hz_ * 1.02)), STRAP); put(box(c + o + z * (hz_ + 0.009), X, (hx * 1.06, 0.0125, 0.0045)), STRAPL); put(box(f + o - z * hz_ * 0.12 + x * 0.006, X, (0.004, 0.0105, hz_ * 0.36)), STRAPL)
    tint(k, name + "strap", m.join(S), np.vstack(C), "body", surface="leather")
    S, C = [], []
    for s in (1, -1):
        o = f + y * s * hy * 0.5 + z * hz_ * 0.2 + x * 0.008; q = [o + y * a * 0.0185 + z * b * 0.0165 for a, b in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
        for i in range(4):
            put(outward(tube([q[i], q[(i + 1) % 4]], [0.0042, 0.0042], seg=6, per=2)), METAL)
        put(outward(tube([o + y * 0.0, o - y * 0.02], [0.003, 0.003], seg=6, per=2)), METALD)
        for a in (0.82, -0.86):
            put(ell(f + y * s * hy * 0.92 + z * hz_ * a - x * 0.002, (0.0055,) * 3, sub=1), METALD)
    p = f + z * hz_ * 0.42; put(hull([p + y * a * 0.02 + z * b * 0.026 + x * d for a, b in ((-1, 0.5), (-0.6, 1), (0.6, 1), (1, 0.5), (0.35, -0.7), (-0.35, -0.7)) for d in (-0.003, 0.006)], merge=1), METALD); put(ell(p + x * 0.008 + z * 0.006, (0.004, 0.006, 0.008), sub=2), METAL)
    tint(k, name + "iron", m.join(S), np.vstack(C), "body", surface="metal")


def caparison(wide, long):
    """Its colours by how far a place lies from the edge: black, red, a white zigzag on red, black, red, black within."""
    def f(a, b):
        e1, e2 = np.minimum(a, wide - a), long - np.abs(b); e = np.minimum(e1, e2); t = np.where(e1 < e2, np.abs(b), a); c = np.tile(srgb(BLACK), (len(a), 1)); red = srgb(RED)
        c = mix(c, red, ((e > 0.013) & (e < 0.066)) * 1.0); z = np.abs((t / 0.027) % 1 - 0.5) * 2
        c = mix(c, WHITE, (np.abs(e - 0.03 - 0.018 * z) < 0.0055) * 1.0); c = mix(c, WHITE, (np.abs(e - 0.0215) < 0.0028) * 1.0); return mix(c, WHITE, (np.abs(e - 0.0565) < 0.0028) * 1.0)
    return f


def lozenges(half, step=0.056):
    """A woven strip: black edges, red ground, white lozenges with a dot, teeth along both sides."""
    def f(a, v):
        c = np.tile(srgb(RED), (len(a), 1)); u = np.abs((a / step) % 1 - 0.5) * step; w = np.abs(v); d = u * 1.1 + w
        c = mix(c, WHITE, (np.abs(d - 0.0165) < 0.0036) * 1.0); c = mix(c, WHITE, (d < 0.0045) * 1.0); c = mix(c, WHITE, ((np.abs(w - half * 0.72 + 0.15 * (u - step * 0.35)) < 0.0026) & (u > step * 0.27)) * 1.0)
        return mix(c, BLACK, (w > half * 0.86) * 1.0)
    return f


def hutulmare(src, out, tone=None, coarse=1.0):
    tone = tone or {}; col = lambda h: tone.get(h, h); hues = dict(base=col(MANE), light=col(MANEL), dark=col(MANED))
    hl.RED = RED_ = col(hl.RED); global RED; RED = RED_; hl.HOOF, hl.HOOFD, hl.COAT = col("#4C3E3B"), col("#2C2422"), COAT; hl.MANED = "#121113"
    k = Kit(src, coat="fur"); b = hl.Pony(k, Mare); T, F, S = b.T, b.F, b.S; g = F.g; W = lambda *d: F.way(d)
    b.body(); b.head()
    F.add("muzzle", ell((0, -1.42, -1.42), (0.46, 0.36, 0.42)), hl.MUZZLE); F.add("nosewing", ell((0.24, -1.62, -1.32), (0.2, 0.16, 0.2)), hl.MUZZLE, both=True); F.add("chin", ell((0, -1.28, -1.78), (0.32, 0.32, 0.17), rot=(20, 0, 0)), hl.MUZZLE)
    TAIL = [T(0, 0.36, 0.61), T(0.0, 0.42, 0.635), T(0.01, 0.465, 0.56), T(0.015, 0.478, 0.43), T(0.02, 0.472, 0.29), T(0.03, 0.48, 0.18), T(0.045, 0.5, 0.1)]
    TR = [0.036, 0.054, 0.068, 0.072, 0.066, 0.046, 0.01]
    k.add("tail", tube(TAIL, TR, seg=18), col(MANE), "tail")
    F.add("manecap", ell((0, 0.2, 0.32), (0.86, 0.8, 0.74)), col(MANE))
    k.add("manecrest", loft([(T(0, -0.375, 0.905), 0.055, 0.05, 0.05), (T(0, -0.31, 0.865), 0.062, 0.055, 0.055), (T(0, -0.23, 0.785), 0.062, 0.055, 0.055), (T(0, -0.16, 0.7), 0.05, 0.045, 0.045), (T(0, -0.12, 0.655), 0.03, 0.03, 0.03)], (0, 0, 1), side=tuple(T.way(1, 0, 0))), col(MANE), "body")
    fur = Fur(k, Mare.VOXEL, 4, 9)

    # the forelock
    for i, (p, d, L, w, fl) in enumerate((((-0.6, -0.1, 0.92), (-0.75, -0.75, -0.7), 1.5, 0.25, 0.22), ((-0.68, -0.2, 0.72), (-0.35, -0.6, -1), 1.6, 0.25, 0.1), ((-0.35, -0.35, 0.95), (-0.25, -0.8, -1), 1.75, 0.26, 0.08), ((0.62, -0.15, 0.84), (0.3, -0.8, -0.9), 0.95, 0.22, 0.12),
                                          ((0.42, -0.3, 0.92), (0.16, -0.85, -1), 1.35, 0.25, 0.1), ((-0.05, -0.38, 0.98), (-0.08, -0.85, -1), 1.65, 0.26, 0.06), ((0.2, -0.36, 0.98), (0.06, -0.85, -1), 1.75, 0.22, 0.05))):
        hl.hair(k, fur, f"forelock{i}", F.at(p), W(*d), L * g, w * g, "head", flick=fl, lift=0.42 + 0.05 * (i % 3), free=0.3, f=0.4, at=0.36, **hues)
    for i, (p, d, L, w) in enumerate((((0.0, 0.25, 1.0), (0.2, 0.8, 0.5), 0.8, 0.2), ((0.35, 0.35, 0.9), (0.4, 0.8, 0.3), 0.75, 0.2), ((-0.35, 0.3, 0.9), (-0.4, 0.7, 0.4), 0.7, 0.2))):
        hl.hair(k, fur, f"manetop{i}", F.at(p), W(*d), L * g, w * g, "head", flick=0.08, lift=0.3, free=0.4, f=0.4, at=0.3, much=0.5, shape=(0.4, 1.0, 0.95, 0.6, 0.0), **hues)
    # the mane: long locks over both sides of the neck, longer toward the shoulder
    for s in (1, -1):
        for i, (p, d, L, w) in enumerate((((0.06, -0.395, 0.86), (0.35, -0.12, -1), 0.3, 0.036), ((0.062, -0.365, 0.88), (0.45, 0.02, -1), 0.35, 0.04), ((0.06, -0.325, 0.87), (0.45, 0.08, -1), 0.38, 0.042), ((0.06, -0.28, 0.84), (0.45, 0.14, -1), 0.37, 0.042), ((0.06, -0.24, 0.8), (0.45, 0.2, -1), 0.33, 0.042), ((0.055, -0.2, 0.75), (0.5, 0.26, -1), 0.27, 0.038), ((0.045, -0.155, 0.7), (0.55, 0.4, -1), 0.2, 0.033),
                                          ((0.085, -0.375, 0.8), (0.25, -0.2, -1), 0.3, 0.034), ((0.09, -0.335, 0.78), (0.3, -0.08, -1), 0.33, 0.036), ((0.09, -0.28, 0.75), (0.3, 0.02, -1), 0.31, 0.036),
                                          ((0.02, -0.33, 0.915), (0.3, 1, 0.05), 0.12, 0.028), ((0.02, -0.25, 0.84), (0.3, 1, -0.3), 0.13, 0.028), ((0.02, -0.18, 0.755), (0.3, 1, -0.5), 0.11, 0.026))):
            hl.hair(k, fur, f"mane{s}{i}", T(p[0] * s, p[1], p[2]), T.way(d[0] * s, d[1], d[2]), L * (0.92 if s < 0 and i % 2 else 1), w, "body", flick=0.07 if i < 10 else 0.05, lift=0.35 + 0.1 * (i % 2), free=0.35, f=0.4, at=0.4, much=0.65, share=(lambda P: (lambda e: {"head": e, "body": 1 - e})(0.6 * smoothstep(0.66, 0.86, P[:, 2]))) if i in (0, 1, 7) else None, **hues)
    hl.tresses(k, T, "tail", TAIL, TR, ((0.02, 0.5, 0, 0.042, 0.2), (0.02, 0.6, 65, 0.044, 0.15), (0.02, 0.58, -65, 0.044, 0.15), (0.05, 0.6, 180, 0.036, 0.1), (0.2, 0.82, 20, 0.044, 0.2), (0.22, 0.9, 90, 0.044, 0.15), (0.22, 0.86, -85, 0.044, 0.2), (0.3, 0.82, 170, 0.042, 0.2), (0.42, 1.0, 45, 0.042, 0.15), (0.42, 1.0, 130, 0.04, 0.1), (0.42, 0.98, -50, 0.042, 0.25), (0.45, 0.94, -140, 0.036, 0.25)), "tail", **hues)
    for s in (1, -1):
        b.ear(s, (0.46, 0.08, 0.72), (0.24, 0.02, 1), 1.02, 0.29, COAT, COATD, wide=(0.6, 0.9, 1.0, 0.92, 0.74, 0.5), blunt=0.78)

    # feathers over the hooves
    circle = lambda q, z, r: [q + np.array([math.sin(t) * r, math.cos(t) * r * 1.06, z - q[2]]) for t in np.linspace(0.0, 2 * math.pi, 13)]
    for nm, (q, bone, s) in b.feet.items():
        fur.tier(f"feather{nm}", circle(q + (0, 0.004, 0), 0.128, 0.056), (0, 0, -1), 8, 0.055, 0.022, "#332B29", bone, lift=0.001, flick=0.18, wild=0.45, thick=0.004); fur.tier(f"feather2{nm}", circle(q, 0.1, 0.06), (0, 0, -1), 9, 0.055, 0.018, LEG, bone, lift=0.002, flick=0.32, wild=0.4, thick=0.004)

        L = hl.rows(T, S.FORE if nm[0] == "f" else S.HIND, s, S.STEP[nm]); Z = np.array([r[0] for r in L])[::-1]                        # the bars, open behind
        for i, (h, r, a) in enumerate(((0.258, 0.0078, 100), (0.231, 0.009, 112), (0.202, 0.009, 104), (0.174, 0.0078, 92))):
            c = np.array([np.interp(h, Z[:, 2], Z[:, j]) for j in range(3)]); th = np.radians(np.linspace(-a, a, 9) + 14 * s * (1 if i % 2 else -1))
            hz.crease(k, fur.tree, f"bar{nm}{i}", [c + T.way(math.sin(t), -math.cos(t), 0) * 0.085 + (0, 0, 0.018 * (1 - math.cos(t)) * (0.6 if i % 2 else 0.35)) for t in th], r, "#33241E", bone, out=-0.0028, n=15)

    # ==== what it carries ====
    wide, long = 0.318, 0.335
    at = hl.drape(k, T, fur.tree, "caparison", -0.155, 0.163, 0.5, long, caparison(wide, long), off=0.011, thick=0.007, nu=40, nv=81, lead=lambda t: -0.022 * t)
    for s in (1, -1):
        hl.tassels(k, f"hem{s}", [at(a, s * 0.985, 0.0) for a in np.linspace(0.05, 0.96, 10)], 0.042, 0.0085, (WHITE,), bead="#B9A894")
    # the breast collar, its tassels black, white and red; the crupper; the girth
    w = 0.034; C_ = [T(x, y, z) for x, y, z in ((0.125, -0.14, 0.64), (0.17, -0.225, 0.575), (0.14, -0.33, 0.49), (0.06, -0.4, 0.445), (0, -0.42, 0.435), (-0.06, -0.4, 0.445), (-0.14, -0.33, 0.49), (-0.17, -0.225, 0.575), (-0.125, -0.14, 0.64))]
    low = hl.band(k, T, fur.tree, "collar", C_, w, lozenges(w), off=0.008, thick=0.007, n=100, nv=13)
    hl.tassels(k, "collart", [low(t) for t in (0.14, 0.22, 0.3, 0.37, 0.435, 0.5, 0.565, 0.63, 0.7, 0.78, 0.86)], 0.062, 0.0115, (BLACK, WHITE, BLACK, BLACK, BLACK, "#B03028", BLACK, BLACK, BLACK, WHITE, BLACK), bead=WHITE)
    for s in (1, -1):
        low = hl.band(k, T, fur.tree, f"crupper{s}", [T(0.17 * s, 0.13, 0.555), T(0.17 * s, 0.23, 0.565), T(0.14 * s, 0.32, 0.57), T(0.08 * s, 0.38, 0.575)], 0.024, lozenges(0.024, 0.04), off=0.007, thick=0.006, n=46, nv=13)
        hl.tassels(k, f"cruppert{s}", [low(t) for t in (0.32, 0.48, 0.64, 0.8)], 0.045, 0.0092, (WHITE,), bead="#B9A894")
    hl.band(k, T, fur.tree, "girth", [T(x, y, z) for x, y, z in ((0.17, -0.06, 0.4), (0.12, -0.07, 0.33), (0, -0.08, 0.295), (-0.12, -0.07, 0.33), (-0.17, -0.06, 0.4))], 0.017, lambda a, v: mix(np.tile(srgb(STRAP), (len(a), 1)), STRAPL, 0.6 * (np.abs(v) > 0.013)), off=0.005, n=36, nv=7)
    # the saddle: a wooden fork with its horn, a pad behind, a rug rolled up and strapped
    y0 = -0.115; top = 0.735
    arch = [T(x, y0 + 0.02 * abs(x) / 0.12, z) for x, z in ((0.135, 0.655), (0.115, 0.7), (0.06, top + 0.008), (0, top + 0.022), (-0.06, top + 0.008), (-0.115, 0.7), (-0.135, 0.655))]
    k.add("fork", outward(tube(arch, [0.02, 0.025, 0.029, 0.034, 0.029, 0.025, 0.02], seg=14, per=5)), WOOD, "body", fuse=False, surface="skin")
    k.add("horn", outward(tube([T(0, y0, top + 0.02), T(0, y0 - 0.004, top + 0.05), T(0, y0 - 0.008, top + 0.075), T(0, y0 - 0.01, top + 0.09)], [0.03, 0.021, 0.021, 0.028], seg=16, per=4)), WOODL, "body", fuse=False, surface="skin")
    k.add("horntop", outward(m.lathe(T(0, y0 - 0.01, top + 0.08), (0, 0, 1), [(0, -0.004), (0.03, -0.002), (0.042, 0.008), (0.042, 0.018), (0.034, 0.024), (0, 0.025)], seg=24)), WOODL, "body", fuse=False, surface="skin")
    k.add("seat", outward(loft([(T(0, y, z), w_, 0.03, h) for y, z, w_, h in ((-0.09, 0.7, 0.085, 0.022), (-0.04, 0.692, 0.1, 0.02), (0.02, 0.692, 0.1, 0.022), (0.05, 0.7, 0.085, 0.024))], (0, 0, 1), side=tuple(T.way(1, 0, 0)))), STRAP, "body", fuse=False, surface="leather")
    R = 0.042; P = [T(x, 0.085, 0.714 - 0.5 * x * x) for x in np.linspace(-0.14, 0.14, 41)]; V, Q = outward(tube(P, [R] * 41, seg=20, per=1)); x = np.abs(T.back(V)[:, 0]); c = np.tile(srgb(RED), (len(V), 1)); ang = np.arctan2(V[:, 2] - 0.722, T.back(V)[:, 1] - 0.085)
    c = mix(c, BLACK, ((x > 0.058) & (x < 0.075) | (x > 0.128)) * 1.0); c = mix(c, WHITE, ((x > 0.079) & (x < 0.124) & (np.abs(x - 0.1015) < 0.004 + 0.016 * np.abs((ang * 1.6) % 1 - 0.5) * 2) & (np.abs(x - 0.1015) > 0.016 * np.abs((ang * 1.6) % 1 - 0.5) * 2 - 0.003)) * 1.0); c = mix(c, WHITE, ((np.abs(x - 0.081) < 0.003) | (np.abs(x - 0.122) < 0.003)) * 1.0)
    tint(k, "rug", (V, Q), c, "body", surface="cloth")
    for i, x in enumerate((0.04, -0.04)):
        k.add(f"rugstrap{i}", outward(tube([T(x, 0.085 + (R + 0.003) * math.cos(a), 0.7215 + (R + 0.003) * math.sin(a)) for a in np.linspace(-0.4, math.pi + 0.4, 15)], [0.0065] * 15, seg=7, per=1)), STRAP, "body", fuse=False, surface="leather")
    # the chests, hung on straps from the fork; the far one rides higher, as the load has shifted
    for s in (1, -1):
        r = math.radians(7 * s); xo, yo, zo = T.way(s * math.cos(r), 0, 0 + 0.0), T.way(0, 1, 0), np.array([0, 0, 1.0]); xo = unit(*(xo * math.cos(r) + zo * abs(math.sin(r)) * 1.0)); zz = unit(*(zo - xo * (zo @ xo)))
        X = np.stack([xo, yo * (1 if np.linalg.det(np.stack([xo, yo, zz])) > 0 else -1), zz]); c = T(0.248 * s, 0.035, 0.575 if s > 0 else 0.6)
        chest(k, f"chest{s}", c, X, (0.052, 0.118, 0.079), 7 + s)
        for i, y in enumerate((-0.035, 0.1)):
            q = c + zz * 0.088 + yo * (y - 0.035); hang = [T(0.03 * s, y * 0.8, 0.705), T(0.11 * s, y, 0.7), q + zz * 0.012 - xo * 0.02, q + xo * 0.03]
            k.add(f"hang{s}{i}", slabbed(hang, 0.0125, 0.005, yo), STRAP, "body", fuse=False, surface="leather")
        # the stirrup under the hem
        p, n_ = at(0.36, s * 0.98, 0.012); k.add(f"stirrupstrap{s}", slabbed([p + (0, 0, 0.03), p + n_ * 0.006 - (0, 0, 0.02), p + n_ * 0.008 - (0, 0, 0.065)], 0.0115, 0.0045, yo), STRAP, "body", fuse=False, surface="leather")
        o = p + n_ * 0.009 - (0, 0, 0.062); ring_ = [o + yo * a * 0.034 - (0, 0, z) for a, z in ((0, 0.0), (0.5, 0.012), (0.85, 0.04), (1, 0.072), (0.6, 0.078), (0, 0.079), (-0.6, 0.078), (-1, 0.072), (-0.85, 0.04), (-0.5, 0.012), (0, 0.0))]
        k.add(f"stirrup{s}", outward(tube(ring_, [0.0062] * 11, seg=8, per=3)), METAL, "body", fuse=False, surface="metal")

    # the face's lines
    for s in (1, -1):
        for nm, L, r, c in (("nostril", ((0.17, -1.3), (0.27, -1.2), (0.36, -1.28), (0.34, -1.42)), 0.062, hl.NOSTRIL), ("smile", ((0.0, -1.68), (0.18, -1.66), (0.31, -1.58), (0.38, -1.44)), 0.03, hl.NOSTRIL), ("crease", ((0.5, -1.22), (0.55, -1.12), (0.54, -1.0)), 0.022, COATD), ("lidfold", ((0.62, 0.3), (0.72, 0.34), (0.79, 0.26)), 0.026, COATD)):
            P = []
            for x, z in spline([(p, q, 0) for p, q in L], n=13)[:, :2]:
                h = fur.tree.ray_cast(Vector(F.at((x * s, -2.6, z))), Vector(F.way((0, 1, 0))))
                if h[0] is not None:
                    P.append(np.array(h[0]) + np.array(h[1]) * 0.004 * g)
            k.add(f"{nm}{s}", tube(P, np.maximum(np.sin(np.linspace(0.3, math.pi - 0.3, len(P))), 0.3) ** 0.6 * r * g, seg=7, per=1), c, "head", fuse=False)

    dark_ = srgb(col(MANE))
    def skin(P, C):
        q, t = F.back(P), T.back(P); x, y, z = np.abs(t[:, 0]), t[:, 1], t[:, 2]; A = np.array(C)
        dark = np.abs(A - dark_).max(1) < 0.02; hd = inside(np.linalg.norm(q - (0, -0.62, -0.62), axis=1) - 1.62, 0.05) * smoothstep(0.7, 0.72, z + 0.45 * (-y - 0.33) * (y < -0.33)); hd = np.maximum(hd, smoothstep(-0.44, -0.47, y) * smoothstep(0.58, 0.6, z)); body = (1 - hd) * ~dark; keep = A.copy()
        A = np.tile(srgb(COAT), (len(P), 1))
        A = mix(A, COATD, body * 0.75 * smoothstep(0.38, 0.29, z) * smoothstep(0.165, 0.12, x)); A = mix(A, COATL, body * 0.45 * smoothstep(0.52, 0.6, z) * smoothstep(0.08, 0.13, x))

        A = mix(A, hl.DUN, body * inside(x - 0.022, 0.01) * smoothstep(0.62, 0.64, z)); A = mix(A, hl.DUN, 0.85 * body * inside(np.abs(y - 0.25 - 0.1 * (0.66 - z)) - 0.012, 0.008) * smoothstep(0.54, 0.6, z))


        A = mix(A, LEG, body * smoothstep(0.128, 0.116, z))
        A = mix(A, hl.MUZZLE, hd * smoothstep(-1.12, -1.22, q[:, 1] * 0.5 + q[:, 2] * 0.55 - 0.02 + 0.1 * np.abs(q[:, 0]))); A = mix(A, hl.MUZZLED, hd * 0.55 * smoothstep(-1.62, -1.82, q[:, 2]))
        A = mix(A, COATD, hd * 0.55 * inside(np.linalg.norm((np.abs(q) - (0.62, 0.95, 0.72)) / (0.2, 0.5, 0.16), axis=1) - 1, 0.6) * (q[:, 1] < 0) * (q[:, 2] < 0))
        return np.where(dark[:, None], keep, A)
    build(k, skin, voxel=Mare.VOXEL * coarse, smooth=4, band=0.009, wband=0.045)
    K_, W_ = srgb(hl.EYE), srgb(hl.GLINT)
    def look(u, v):
        c = np.tile(srgb("#3A221A"), (len(u), 1)); c[np.hypot(u + 0.02, v - 0.1) < 0.62] = K_; c[v > 0.62 - 0.25 * u * u] = K_; c[np.hypot((u + 0.22) / 0.24, (v - 0.34) / 0.26) < 1] = W_; c[np.hypot((u - 0.3) / 0.12, (v + 0.3) / 0.12) < 1] = W_
        return c
    LID = [(-1.15, -0.35), (-0.8, 0.25), (-0.25, 0.85), (0.35, 0.95), (0.85, 0.5), (1.08, -0.1), (0.75, -0.62), (0.15, -0.88), (-0.6, -0.78)]
    lu.eyes(k, F, (0.68, -0.56, -0.06), (0.84, -0.56, 0.06), (0.225, 0.2), LID, look, COAT, hl.EYE, rim="#1E1210", rimwide=1.24, line=0.2, lift=0.0065, shut=1.12)
    k.export(out)


def slabbed(pts, w, t, across):
    """A strap through places: half its width across, t its half thickness."""
    P = spline(pts, n=17); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True); a = np.array(across, float); V, F = [], []
    for i in range(17):
        x = unit(*(a - D[i] * (a @ D[i]))); n = np.cross(D[i], x); V += [P[i] + x * w + n * t, P[i] - x * w + n * t, P[i] - x * w - n * t, P[i] + x * w - n * t]
    F = [[4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j] for i in range(16) for j in range(4)] + [[3, 2, 1, 0], [64, 65, 66, 67]]
    return outward((np.array(V), F))


if __name__ == "__main__":
    hutulmare(*args())
