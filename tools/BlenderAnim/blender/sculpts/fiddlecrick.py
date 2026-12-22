# Fiddlecrick, the fiddler of the fields (Carpathia No. 10016), sculpted from nothing on the skeleton and clips of the
# game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/fiddlecrick.py -- <the export's Fiddlecrick.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10016-Fiddlecrick.jpg) and its brief (CP-dex-1-plateau.md, 16): a
# lanky green cricket on two long bent legs in the middle of a tune: an orange fiddle under its chin, held out on one
# thin arm with an open hand, a long bow across it in two hands of the other side; a long head turned over the fiddle,
# laughing, with great pale eyes; a ragged straw hat on the back of it and two feelers that arch over the hat and hang
# behind; a yellow belly ringed with lines, bent back into a pointed tail; and the brief's own thing, wing cases
# cut and varnished like the two halves of a fiddle's back, an f-hole in each. Its picture's fiddle has neither neck
# nor strings: here it has both, the neck lying in the open hand.
#
# It is laid out as the picture is: x across the picture, -y toward whoever looks at it (T turns that to the game's front
# camera).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, lathe, scroll, srgb, smoothstep, tri, unit, spline, outward, sibling, args

ie = sibling("iepurel")
lu, mix, loft, tint, Turn, Frame = ie.lu, ie.mix, ie.loft, ie.tint, ie.Turn, ie.Frame

GREEN, GREEND, GREENL, BELLY, BELLYD, RING = "#82BA3C", "#558A36", "#A2D056", "#D3D546", "#A2A83C", "#7E8A34"
VARNISH, VARNISHL, VARNISHD, EBONY, PALE = "#C45A1C", "#E88A2E", "#6E2A14", "#2A1712", "#F0E6CC"
CASE, CASED, EDGE = "#B4581E", "#7C3216", "#E09A3E"
STRAW, STRAWD, STRAWL, BAND = "#DDB95C", "#A97F3C", "#F0D68A", "#7E5528"
BOW, BOWD, HAIR = "#80401F", "#4E2412", "#F1E9D6"
SCLERA, PUPIL, INK, MOUTH, TONGUE, FEELER = "#EDEBAE", "#2C1614", "#2E3A1A", "#5A2A2A", "#E07A74", "#7FAE4A"

# Skeleton: body (0, 0, 0.42), arms (+-0.06, -0.03, 0.6), head (0, -0.02, 0.64), legs (+-0.06, 0.02, 0.3).
VOXEL, SMOOTH = 0.0046, 4
T = Turn(31.5)
ARM = 0.4                                                                              # how much of an arm's swing is the arm's own
SPINE = [(0.022, 0.0, 0.665), (0.03, 0.0, 0.6), (0.026, 0.0, 0.52), (0.006, 0.004, 0.435), (-0.034, 0.03, 0.36), (-0.088, 0.07, 0.3), (-0.142, 0.105, 0.265)]
WIDE = (0.036, 0.05, 0.06, 0.06, 0.05, 0.035, 0.013)
FIDDLE, OUTWAY, FACE = np.array([-0.118, -0.115, 0.602]), unit(-0.9, -0.24, -0.37), unit(-0.22, -0.72, 0.62)
BOWA, BOWB = np.array([-0.292, -0.155, 0.765]), np.array([0.138, -0.15, 0.462])
bow = lambda t: BOWA + (BOWB - BOWA) * t


def held(side):
    return lambda V: {f"arm{side}": np.full(len(V), ARM), "body": np.full(len(V), 1 - ARM)}


def played(V):
    """The fiddle goes half with the chin on it and half with the breast under it."""
    return {"head": np.full(len(V), 0.5), "body": np.full(len(V), 0.5)}


def rod(k, name, pts, r, colour, bone, seg=14, per=6, **kw):
    k.add(name, tube(T.pts(pts), r, seg=seg, per=per), colour, bone, **kw)


def spines(k, tag, a, b, r, way, colour, bone, at=(0.35, 0.55, 0.75, 0.92), size=0.024):
    """The barbs down the back of a cricket's shin."""
    a, b = np.array(a, float), np.array(b, float); d = unit(*(b - a)); w = unit(*way)
    for i, t in enumerate(at):
        p = a + (b - a) * t + w * r * 0.5; e = p + (w * 0.8 + d * 0.8) * size
        k.add(f"barb{tag}{i}", tube(T.pts([p, (p + e) / 2, e]), [r * 0.62, r * 0.42, 0.0018], seg=8, per=2), colour, bone)


def add_body(k):
    k.add("trunk", T.put(loft([((x, y, z), w, w * 0.95, w * 0.95) for (x, y, z), w in zip(SPINE, WIDE)], (0, 1, 0), seg=30)), GREEN, "body")
    k.add("neck", tube(T.pts([(0.026, 0.0, 0.62), (0.012, -0.004, 0.67), (-0.008, -0.006, 0.715)]), [0.04, 0.034, 0.036]), GREEN, "head")
    # the legs: long fat thighs, thin barbed shins, feet of two joints with claws; the near one planted ahead
    k.add("thighL", T.put(loft([((-0.048, 0.0, 0.448), 0.027, 0.03, 0.03), ((-0.074, -0.018, 0.4), 0.04, 0.045, 0.045), ((-0.105, -0.036, 0.33), 0.036, 0.04, 0.04), ((-0.132, -0.05, 0.27), 0.0235, 0.026, 0.026)], (0, 1, 0))), GREEN, "legL")
    rod(k, "shinL", [(-0.136, -0.05, 0.262), (-0.166, -0.05, 0.175), (-0.196, -0.052, 0.055)], [0.0145, 0.0125, 0.0115], GREEN, "legL")
    spines(k, "L", (-0.134, -0.05, 0.262), (-0.196, -0.052, 0.055), 0.013, (-1, 0.1, 0.1), GREEND, "legL")
    foot(k, "L", (-0.196, -0.052, 0.045), (-0.19, -0.13, 0.013), "legL")
    k.add("thighR", T.put(loft([((0.052, 0.0, 0.44), 0.026, 0.03, 0.03), ((0.08, -0.01, 0.392), 0.04, 0.045, 0.045), ((0.112, -0.02, 0.325), 0.036, 0.04, 0.04), ((0.143, -0.026, 0.262), 0.0235, 0.026, 0.026)], (0, 1, 0))), GREEN, "legR")
    rod(k, "shinR", [(0.143, -0.026, 0.25), (0.112, 0.0, 0.17), (0.066, 0.03, 0.05)], [0.0145, 0.0125, 0.0115], GREEN, "legR")
    spines(k, "R", (0.145, -0.026, 0.257), (0.066, 0.03, 0.05), 0.013, (-0.9, 0.5, 0.2), GREEND, "legR")
    foot(k, "R", (0.066, 0.03, 0.04), (0.15, -0.005, 0.013), "legR")
    # the arm that holds the fiddle, its open hand under the neck
    rod(k, "upperL", [(-0.03, -0.012, 0.6), (-0.082, -0.03, 0.55), (-0.122, -0.055, 0.492)], [0.019, 0.0165, 0.015], GREEN, "armL")
    rod(k, "lowerL", [(-0.122, -0.055, 0.492), (-0.18, -0.1, 0.484), (-0.246, -0.142, 0.497)], [0.014, 0.0145, 0.0105], GREEN, "armL")
    spines(k, "A", (-0.122, -0.055, 0.49), (-0.24, -0.142, 0.495), 0.012, (0, 0.1, -1), GREEND, "armL", at=(0.05, 0.25, 0.45), size=0.017)
    hand(k, "L", (-0.263, -0.152, 0.508), (-0.35, -0.15, 0.95), (0.85, 0.0, 0.3), 0.0165, "armL", curl=0.45)
    # the two that draw the bow
    rod(k, "upperR", [(0.05, -0.008, 0.625), (0.105, -0.02, 0.61), (0.162, -0.045, 0.585)], [0.019, 0.0165, 0.015], GREEN, "armR")
    a = bow(0.755); rod(k, "lowerR", [(0.162, -0.045, 0.585), (0.11, -0.098, 0.572), a + (0.024, 0.014, 0.02)], [0.014, 0.0145, 0.0105], GREEN, "armR")
    spines(k, "B", (0.162, -0.045, 0.583), (0.06, -0.135, 0.56), 0.012, (0, 0.1, -1), GREEND, "armR", at=(0.05, 0.25, 0.45), size=0.017)
    b = bow(0.87); rod(k, "upperM", [(0.062, -0.006, 0.55), (0.1, -0.02, 0.522), (0.145, -0.045, 0.488)], [0.017, 0.015, 0.014], GREEN, "armR")
    rod(k, "lowerM", [(0.145, -0.045, 0.488), (0.125, -0.095, 0.487), b + (0.018, 0.016, 0.004)], [0.013, 0.0135, 0.01], GREEN, "armR")
    d = unit(*(BOWB - BOWA))
    for tag, p, f in (("U", a, (-0.55, -0.5, -0.5)), ("M", b, (-0.75, -0.55, 0.1))):
        grip(k, tag, p, d, f, 0.0185, "armR")


def foot(k, tag, a, b, bone):
    """The heel's joint, a long toe along the ground and three claws."""
    a, b = np.array(a), np.array(b); d = unit(*((b - a) * (1, 1, 0))); s = np.array([-d[1], d[0], 0])
    k.add(f"footL{tag}", tube(T.pts([a + (0, 0, 0.006), a + (0, 0, -0.022), a + (b - a) * 0.5 + (0, 0, -0.006), b]), [0.013, 0.0155, 0.0135, 0.0155], seg=12), GREEN, bone)
    for i, e in enumerate((-1, 0, 1)):
        q = unit(*(d + s * e * 0.62)); k.add(f"claw{tag}{i}", tube(T.pts([b, b + q * 0.026 + (0, 0, 0.005), b + q * 0.05 + (0, 0, -0.004)]), [0.0115, 0.0098, 0.0045], seg=10, per=4), GREEN, bone)


def hand(k, tag, c, f, up, r, bone, curl=0.3):
    """An open hand: a small palm, three long fingers fanned and bent a little toward up, a thumb."""
    c, f = np.array(c, float), unit(*f); up = np.array(up, float); up = unit(*(up - f * (up @ f))); s = np.cross(f, up)
    k.add(f"palm{tag}", T.put(ell(c, (r, r * 0.85, r))), GREEN, bone)
    for i, a in enumerate((-42, 0, 42)):
        a = math.radians(a); d = f * math.cos(a) + s * math.sin(a)
        rod(k, f"finger{tag}{i}", [c + d * r * 0.4, c + d * r * 1.7, c + d * r * 2.5 + up * r * curl, c + d * r * 3.1 + up * r * curl * 2.6], [r * 0.5, r * 0.45, r * 0.42, r * 0.34], GREEN, bone, seg=10, per=4)
    d = unit(*(up + f * 0.35)); rod(k, f"thumb{tag}", [c + d * r * 0.3, c + d * r * 1.4, c + d * r * 2.0 + f * r * 0.5], [r * 0.5, r * 0.46, r * 0.36], GREEN, bone, seg=10, per=4)


def grip(k, tag, p, d, f, r, bone):
    """A hand closed on the bow at p: the bow runs along d, the hand comes at it the way f."""
    f = np.array(f, float); f = unit(*(f - d * (f @ d))); n = np.cross(d, f); n = n if n[1] < 0 else -n; c = p - f * r * 1.0
    k.add(f"palm{tag}", T.put(ell(c, (r, r * 0.9, r * 0.95))), GREEN, bone)
    for i, x in enumerate((-1.05, 0.0, 1.05)):
        o = p + d * r * x; h = r * 1.0; rod(k, f"grip{tag}{i}", [c + d * r * x * 0.6 + n * r * 0.4, o + n * h, o + f * h + n * h * 0.4, o + f * h * 0.75 - n * h * 0.6], [r * 0.38, r * 0.4, r * 0.38, r * 0.32], GREEN, bone, seg=10, per=4)


# ==== the fiddle ============================================================================================================
BOUTS = [(0.0, 0.0), (0.012, 0.42), (0.075, 0.82), (0.17, 0.96), (0.27, 0.9), (0.345, 0.74), (0.375, 0.7), (0.4, 0.55), (0.5, 0.46), (0.6, 0.55), (0.625, 0.68), (0.66, 0.66), (0.75, 0.72), (0.86, 0.74), (0.95, 0.6), (0.99, 0.3), (1.0, 0.0)]


def fiddle(k, name, c, along, face, length, width, deep, bone, share):
    """A fiddle: its middle c, its neck running along, its table looking face. Every part goes with share."""
    X = unit(*along); N = np.array(face, float); N = unit(*(N - X * (N @ X))); Y = np.cross(N, X)
    at = lambda u, v, h=0.0: T(*(c + X * (u - 0.5) * length + Y * v * width / 2 + N * h * length))
    def add(tag, shape, colour, surface="shell"):
        k.add(name + tag, outward(shape), colour, bone, fuse=False, surface=surface); k.parts[-1]["share"] = share
    half = np.array(BOUTS); L = np.vstack([half, (half * (1, -1))[-2:0:-1]]); L = np.concatenate([L[i] + (np.roll(L, -1, 0)[i] - L[i]) * t for i in range(len(L)) for t in (0, 0.5)]).reshape(-1, 2); q = len(L); mid = np.array([0.5, 0])
    e = deep / length / 2; rings = [(s, h, col) for s, h, col in ((0.08, 0.5, 0), (0.35, 0.46, 0), (0.6, 0.34, 1), (0.8, 0.17, 2), (0.91, 0.07, 3), (0.95, 0.05, 4), (1.0, 0.03, 5), (1.0, -0.02, 6), (0.955, -0.04, 7))]; dome = 0.085
    shrink = lambda s: mid + (L - mid) * (1 - (1 - s) * np.array([1.0, 1.0]))
    tones = [srgb(VARNISHL), mix(srgb(VARNISHL)[None], VARNISH, np.array([0.35]))[0], srgb(VARNISH), srgb(VARNISH) * 0.86, srgb(VARNISHD), srgb(EDGE), srgb(VARNISHD), srgb(VARNISHD) * 1.15]
    V, C, F = [], [], []; rows = rings + [(s, -h, col) for s, h, col in rings[::-1]]
    for i, (s, h, col) in enumerate(rows):
        up = 1 if i < len(rings) else -1; z = up * (e + abs(h) * dome * (1 if h * up > 0 else -0.35)); V += [at(u, v, z) for u, v in shrink(s)]; C += [tones[col]] * q
    n = len(rows); V += [at(0.5, 0, e + 0.5 * dome), at(0.5, 0, -e - 0.5 * dome)]; C += [tones[0]] * 2
    F = [[i * q + j, i * q + (j + 1) % q, (i + 1) * q + (j + 1) % q, (i + 1) * q + j] for i in range(n - 1) for j in range(q)] + [[n * q, (j + 1) % q, j] for j in range(q)] + [[n * q + 1, (n - 1) * q + j, (n - 1) * q + (j + 1) % q] for j in range(q)]
    tint(k, name, outward((np.array(V), F)), np.array(C), bone, share=share, surface="shell")
    top = lambda v, u=0.5: e + dome * float(np.interp(max(abs(v) / 0.62, abs(u - 0.5) / 0.5), [0, 0.35, 0.6, 0.8, 1], [0.5, 0.46, 0.34, 0.17, 0.05]))
    # the f-holes, the bridge, the tailpiece, the neck with its board, pegs and scroll, the strings
    for s in (1, -1):
        P = [(0.36, 0.27), (0.375, 0.34), (0.405, 0.33), (0.43, 0.27), (0.5, 0.3), (0.57, 0.33), (0.595, 0.27), (0.625, 0.265), (0.64, 0.33)]; P = [(u, v * 0.92 + 0.02) for u, v in P]
        add(f"f{s}", tube([at(u, v * s, top(v, u) + 0.004) for u, v in P], [0.007 * length, 0.016 * length, 0.013 * length, 0.013 * length, 0.016 * length, 0.013 * length, 0.013 * length, 0.016 * length, 0.007 * length], seg=7, per=3), EBONY)
    b = 0.485; add("bridge", hull([at(b + dx, y, h) for dx in (-0.012, 0.012) for y, h in ((-0.2, top(0.2)), (0.2, top(0.2)), (-0.15, top(0) + 0.06), (0.15, top(0) + 0.06))], merge=0), PALE)
    add("tail", hull([at(u, y, h) for u, w, z in ((0.03, 0.06, 0.03), (0.33, 0.13, 0.055)) for y in (-w, w) for h in (e + z + 0.02, e + z + 0.045)], merge=0), EBONY)
    add("neck", tube([at(0.96, 0, e * 0.4), at(1.16, 0, e * 0.9), at(1.36, 0, e * 0.6)], [0.046 * length, 0.038 * length, 0.034 * length], seg=12, per=4), VARNISHD)
    add("board", hull([at(u, y, h) for u, w, z in ((0.68, 0.1, 0.075), (1.36, 0.075, 0.03)) for y in (-w, w) for h in (e + z, e + z + 0.026)], merge=0), EBONY)
    p = at(1.42, 0, -0.045); add("scroll", scroll(p, T.way(*Y), T.way(*(N * 1.0 - X * 0.4)), 0.062 * length, 0.012 * length, 1.4, (0.036 * length, 0.022 * length), hand=1), VARNISH)
    add("eye", ell(p, (0.03 * length,) * 3, sub=2), VARNISHD)
    for i, u in enumerate((1.37, 1.43)):
        for s in (1, -1):
            add(f"peg{i}{s}", tube([at(u, 0, 0.0), at(u, 0.24 * s, 0.0), at(u, 0.3 * s, 0.0)], [0.012 * length, 0.012 * length, 0.024 * length], seg=8, per=2), EBONY)
    for i, y in enumerate((-0.09, 0.0, 0.09)):
        add(f"string{i}", tube([at(0.3, y * 0.9, e + 0.105), at(b, y, top(0) + 0.066), at(1.37, y * 0.7, e + 0.06)], [0.0042 * length] * 3, seg=5, per=2), PALE, "metal")
    return at


def add_bow(k):
    share = held("R"); d = unit(*(BOWB - BOWA)); n = unit(*(np.array([-d[2], 0, d[0]]) * (1 if d[0] > 0 else -1)))               # the stick's side away from the hair, up in the picture
    def add(name, shape, colour, surface="leaf"):
        k.add(name, outward(shape), colour, "armR", fuse=False, surface=surface); k.parts[-1]["share"] = share
    arch = lambda t, o: T(*(bow(t) + n * o)); s = 0.009
    add("stick", tube([arch(-0.01, s + 0.004), arch(0.06, s + 0.007), arch(0.45, s + 0.0), arch(0.9, s + 0.004), arch(1.02, s + 0.004)], [0.006, 0.0066, 0.0072, 0.0082, 0.0082], seg=10, per=6), BOW)
    add("tip", hull([arch(t, o) + T.way(0, 1, 0) * y for t, o in ((-0.045, 0.03), (-0.03, 0.036), (0.0, 0.021), (0.018, 0.012), (0.012, -0.008), (-0.008, -0.008)) for y in (-0.005, 0.005)], merge=0), BOWD)
    add("frog", hull([arch(t, o) + T.way(0, 1, 0) * y for t, o in ((0.905, 0.008), (0.975, 0.008), (0.97, -0.017), (0.91, -0.014)) for y in (-0.0065, 0.0065)], merge=0), EBONY)
    add("screw", tube([arch(1.015, s + 0.004), arch(1.045, s + 0.004)], [0.0088, 0.0088], seg=10, per=2), EDGE, "metal")
    V = [arch(t, o) + T.way(0, 1, 0) * y for t in (0.0, 0.94) for o, y in ((-0.0085, -0.0045), (-0.0085, 0.0045), (-0.005, 0.0045), (-0.005, -0.0045))]; add("hair", hull(V, merge=0), HAIR, "cloth")


def add_cases(k):
    """The wing cases, each a half of a fiddle's back: a waisted blade, its edge bound in gold and dark, an f-hole in it; and
    the green wings that show under them."""
    prof = ((0, 0.42), (0.06, 0.66), (0.17, 0.82), (0.29, 0.74), (0.38, 0.6), (0.46, 0.62), (0.56, 0.86), (0.7, 1.0), (0.84, 0.92), (0.94, 0.62), (1.0, 0.14))
    for s, side, P, n in ((-1, "L", [(-0.022, 0.05, 0.618), (-0.07, 0.085, 0.53), (-0.135, 0.108, 0.425), (-0.2, 0.112, 0.322)], (0.35, -0.9, 0.2)), (1, "R", [(0.05, 0.05, 0.612), (0.07, 0.09, 0.52), (0.072, 0.13, 0.41), (0.05, 0.158, 0.305)], (-0.45, -0.88, 0.1))):
        W = 0.108; at = ie.ear(k, f"case{side}", T.pts(P), W, T.way(*n), "body", (CASE, CASED, CASED, CASED), tip=2.0, lined=(0.02, 1.2), line=0.9, cup=0.34, thick=0.12, prof=prof, nu=40, nv=17)
        for j, (e, r, c) in enumerate(((0.985, 0.0038, EDGE), (0.86, 0.0022, VARNISHD))):
            U = np.linspace(0.02, 0.985, 34); L = [at(u, -e, 0.001, True) for u in U] + [at(0.997, 0, 0.001, True)] + [at(u, e, 0.001, True) for u in U[::-1]]
            k.add(f"bind{side}{j}", tube(L, [r] * len(L), seg=6, per=1), c, "body", fuse=False, surface="shell")
        q = 1 if side == "R" else -1; Q = [(0.43, 0.06), (0.405, 0.24), (0.43, 0.42), (0.475, 0.36), (0.525, 0.16), (0.58, 0.06), (0.635, -0.04), (0.69, -0.22), (0.735, -0.28), (0.76, -0.12), (0.735, 0.04)]
        for h, b in (("", True), ("in", False)):
            k.add(f"hole{side}{h}", tube([at(u, v * q, 0.0012, b) for u, v in Q], [0.0046, 0.0034, 0.0036, 0.004, 0.0042, 0.0046, 0.0042, 0.004, 0.0036, 0.0034, 0.0046], seg=7, per=3), EBONY, "body", fuse=False, surface="shell")
    for s, side, P in ((-1, "L", [(-0.01, 0.052, 0.58), (-0.06, 0.085, 0.45), (-0.12, 0.112, 0.34), (-0.182, 0.13, 0.245)]), (1, "R", [(0.03, 0.055, 0.58), (0.03, 0.1, 0.45), (0.0, 0.14, 0.34), (-0.05, 0.16, 0.25)])):
        ie.ear(k, f"wing{side}", T.pts(P), 0.07, T.way(0.1 * -s, -0.95, 0.2), "body", (GREEND, GREENL, GREEND, GREEND), tip=2.0, lined=(0.02, 1.2), line=0.8, cup=0.2, thick=0.08, prof=((0, 0.4), (0.3, 0.9), (0.6, 1.0), (0.85, 0.7), (1, 0.05)), nu=24, nv=11)


# ==== the head ===============================================================================================================
def head_frame(k):
    return Frame(k, T(-0.024, -0.02, 0.758), 0.076, yaw=9, pitch=2, roll=-4)


def add_head(k, F):
    F.add("skull", ell((0, 0.06, 0.28), (0.9, 0.84, 0.84)), GREEN)
    F.add("face", loft([((0, 0.0, 0.3), 0.86, 0.72, 0.7), ((0, -0.1, -0.2), 0.78, 0.68, 0.62), ((0, -0.16, -0.62), 0.6, 0.56, 0.5), ((0, -0.18, -0.95), 0.36, 0.38, 0.34)], (0, 1, 0)), GREEN)
    F.add("cheek", ell((0.5, -0.42, -0.3), (0.26, 0.26, 0.24)), GREEN, both=True)
    F.add("feel", tube([(0.26, -0.44, -1.0), (0.3, -0.56, -1.18), (0.22, -0.64, -1.34)], [0.085, 0.075, 0.03], seg=10), GREEN, both=True)
    F.add("stalk", ell((0.3, -0.52, 0.86), (0.13, 0.13, 0.12)), GREEN, both=True)


def laugh(u, v):
    """An open mouth: dark, a tongue on its floor, a line round it."""
    c = np.tile(srgb(MOUTH), (len(u), 1)); c[np.hypot((u - 0.05) / 0.62, (v + 0.95) / 0.95) < 1] = srgb(TONGUE)
    c[(v > 0.86) | (v < -0.84) | (np.abs(u) > 0.94)] = srgb(INK)
    return c


def eye(u, v):
    c = np.tile(srgb(SCLERA), (len(u), 1)); e = np.hypot((u + 0.14) / 0.56, (v + 0.02) / 0.62); r = np.hypot(u, v)
    c = c * (1 - 0.22 * smoothstep(0.3, 0.95, v))[:, None]
    c[e < 1] = srgb(PUPIL); c[(e < 0.86) & (v < -0.12)] = srgb("#54302A")
    c[np.hypot((u + 0.32) / 0.2, (v - 0.26) / 0.22) < 1] = (0.98, 0.98, 0.98); c[np.hypot((u - 0.08) / 0.1, (v + 0.3) / 0.11) < 1] = (0.82, 0.78, 0.74)
    return c


def add_hat(k, F):
    """A ragged straw hat on the back of the head: plaited rings, a frayed brim, a brown band."""
    H = Frame(k, F.at((0.06, 0.24, 0.93)), F.g, yaw=6, pitch=14, roll=17); rng = np.random.default_rng(5); q = 84; a = np.linspace(0, 2 * math.pi, q, endpoint=False)
    fray = np.convolve(np.tile(rng.uniform(-0.09, 0.06, q), 3), [0.2, 0.6, 0.2], "same")[q:2 * q]
    for c, w, d in ((0.5, 0.13, 0.24), (2.7, 0.12, 0.2), (4.35, 0.14, 0.26), (5.6, 0.11, 0.18)):
        fray -= d * np.exp(-(((a - c + math.pi) % (2 * math.pi) - math.pi) / w) ** 2)
    rows = [(0.0, 0.80), (0.3, 0.82), (0.58, 0.79), (0.72, 0.7), (0.79, 0.5), (0.83, 0.32), (0.85, 0.14), (0.88, 0.05), (1.04, 0.0), (1.22, -0.02), (1.4, -0.03), (1.58, -0.03), (1.75, -0.01), (1.9, 0.03)]
    V, C, R = [], [], []
    low = [(r, z - 0.045) for r, z in rows[::-1]]
    for i, (r, z) in enumerate(rows + low):
        m = float(np.clip((r - 0.95) / 0.95, 0, 1)); rr = r + fray * m ** 3 * 1.2; sag = -0.2 * m ** 1.5 * np.cos(2 * a) - 0.05 * m * np.cos(5 * a + 1)
        V.append(np.stack([np.cos(a) * rr, np.sin(a) * rr, z + sag], 1)); j = np.arange(q); w = ((j // 2 + i) % 2 == 0)
        c = np.where(w[:, None], srgb(STRAW), srgb(STRAWD) * 0.35 + srgb(STRAW) * 0.65); c = c * rng.uniform(0.94, 1.05, (q, 1))
        if m > 0.9:
            c = np.where((j % 3 == 0)[:, None], srgb(STRAWL), srgb(STRAWD))
        if i >= len(rows):
            c = c * 0.72
        C.append(c)
    n = len(V); F2 = [[i * q + j, i * q + (j + 1) % q, (i + 1) * q + (j + 1) % q, (i + 1) * q + j] for i in range(n - 1) for j in range(q)]
    V = np.vstack(V); V = V * H.g @ H.M.T + H.c; tint(k, "hat", outward((V, F2)), np.clip(np.vstack(C), 0, 1), "head", surface="cloth")
    H.add("hatband", lathe((0, 0, 0.09), (0, 0, 1), [(0.7, 0), (0.885, 0), (0.86, 0.2), (0.7, 0.2)], seg=44), BAND, fuse=False, surface="cloth")
    for i, (g, r, l) in enumerate(((0.55, 1.75, 0.3), (0.35, 1.8, 0.24), (2.75, 1.78, 0.28), (4.3, 1.72, 0.3), (4.5, 1.76, 0.22), (5.7, 1.78, 0.26), (1.6, 1.8, 0.24))):
        d = np.array([math.cos(g), math.sin(g), 0]); z = -0.2 * math.cos(2 * g); H.add(f"straw{i}", tube([d * r + (0, 0, z), d * (r + l * 0.6) + (0, 0, z + 0.04), d * (r + l) + (0.05, 0, z - 0.05)], [0.022, 0.02, 0.01], seg=5, per=3), STRAWL, fuse=False, surface="cloth")


def skin(tree):
    L = spline(SPINE, n=101); W = np.interp(np.linspace(0, 1, 101), np.linspace(0, 1, 7), WIDE); D = np.gradient(L, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True)
    A = np.array([1.0, 0, 0]) - D * D[:, :1]; A /= np.linalg.norm(A, axis=1, keepdims=True); B = np.cross(A, D); B *= np.where(B[:, 1:2] > 0, -1, 1)
    def colour(P, C):
        q = T.back(P); j = np.argmin(((q[:, None] - L[None]) ** 2).sum(2), axis=1); e = q - L[j]; a, b, g = (e * A[j]).sum(1) / W[j], (e * B[j]).sum(1) / W[j], np.linalg.norm(e, axis=1) / W[j]
        m = smoothstep(0.05, -0.05, np.abs(a - 0.2) - 0.7) * smoothstep(-0.05, 0.05, b) * smoothstep(1.2, 1.12, g) * (q[:, 2] < 0.675)
        C = mix(C, BELLY, m); C = mix(C, BELLYD, m * smoothstep(0.25, 0.8, a) * 0.5)
        return mix(C, GREEND, 0.3 * smoothstep(0.2, 0.9, q[:, 1] / 0.06) * (1 - m))
    return colour


def rings(k, tree):
    """The lines across the belly, laid on the skin."""
    P = spline(SPINE, n=101); W = np.interp(np.linspace(0, 1, 101), np.linspace(0, 1, 7), WIDE)
    for i, t in enumerate(np.linspace(0.07, 0.93, 11)):
        j = int(t * 100); c, w = P[j], W[j]; d = unit(*(P[min(100, j + 2)] - P[max(0, j - 2)])); s = unit(*(np.array([1, 0, 0]) - d * d[0])); f = np.cross(s, d); f = f if f[1] < 0 else -f; L = []
        for a in np.linspace(-0.62, 1.0, 11):
            o = s * math.sin(a) + f * math.cos(a) - d * 0.0; h = tree.ray_cast(Vector(T(*(c + d * w * 0.16 * math.cos(a * 1.4) + o * 0.16))), Vector(-T.way(*o)))
            if h[0] is not None and np.linalg.norm(np.array(h[0]) - T(*c)) < w * 1.35:
                L.append(np.array(h[0]))
        if len(L) > 5:
            k.add(f"ring{i}", tube(L, [0.0012] + [0.0026] * (len(L) - 2) + [0.0012], seg=5, per=2), RING, "body", fuse=False)


def bend(P, W, bi):
    """The arms go with the body for the most part, or they would leave the fiddle; a thigh's top stays at the hip."""
    W = W.copy(); b = bi["body"]; z = P[:, 2]
    for s in "RL":
        a = bi[f"arm{s}"]; W[:, b] += W[:, a] * (1 - ARM); W[:, a] *= ARM
        l = bi[f"leg{s}"]; m = smoothstep(0.45, 0.33, z); W[:, b] += W[:, l] * (1 - m); W[:, l] *= m
    return W


def fiddlecrick(src, out):
    k = Kit(src, coat="skin")
    add_body(k)
    F = head_frame(k)
    add_head(k, F)
    tree = ie.Fur(k, VOXEL, SMOOTH, 3).tree
    rings(k, tree)
    V, C = ie.strip(tree, F, [(-0.56, -0.2), (-0.33, -0.35), (0, -0.4), (0.33, -0.35), (0.56, -0.2)], [(-0.58, -0.26), (-0.4, -0.7), (0, -0.9), (0.4, -0.7), (0.58, -0.26)], laugh, n=49, m=19, lift=0.03)
    tint(k, "laugh", V, C, "head")
    for s in (1, -1):
        F.add(f"dimple{s}", tube([(F.back(ie.cast(tree, F, x * s, z, 0.0)[None])[0]) for x, z in ((0.5, -0.12), (0.6, -0.16), (0.66, -0.26))], [0.014, 0.026, 0.012], seg=6, per=4), INK, fuse=False)
        F.add(f"lid{s}", tube([(F.back(ie.cast(tree, F, x * s, z, 0.006)[None])[0]) for x, z in ((0.16, 0.82), (0.36, 0.89), (0.58, 0.83), (0.74, 0.65))], [0.02, 0.04, 0.04, 0.015], seg=7, per=4), GREEND, fuse=False)
    # the feelers: up through the brim, over the hat and down behind
    for i, (r, P) in enumerate(((-0.3, [(-0.05, -0.03, 0.88), (0.0, 0.0, 0.935), (0.07, 0.03, 0.93), (0.13, 0.07, 0.85), (0.165, 0.1, 0.77), (0.215, 0.12, 0.735)]), (0.3, [(0.035, -0.045, 0.865), (0.09, -0.03, 0.918), (0.165, 0.0, 0.915), (0.225, 0.03, 0.835), (0.262, 0.05, 0.745), (0.315, 0.07, 0.7)]))):
        rod(k, f"feeler{i}", [T.back(F.at((r, -0.52, 0.84))[None])[0], *P], [0.0085, 0.0078, 0.0072, 0.0066, 0.0058, 0.0048, 0.0028], FEELER, "head", seg=8, per=7, fuse=False)
    fiddle(k, "fiddle", FIDDLE, OUTWAY, FACE, 0.235, 0.135, 0.034, "head", played)
    add_bow(k)
    add_cases(k)
    add_hat(k, F)
    k.weigh = bend
    ie.build(k, skin(tree), voxel=VOXEL, smooth=SMOOTH, band=0.004, wband=0.02)
    lu.eyes(k, F, (0.48, -0.62, 0.3), (0.5, -0.84, 0.12), (0.41, 0.49), ie.ROUND, eye, GREEN, INK, rim=INK, rimwide=1.1, line=0.13, lift=0.0044)
    k.export(out)


if __name__ == "__main__":
    fiddlecrick(*args())
