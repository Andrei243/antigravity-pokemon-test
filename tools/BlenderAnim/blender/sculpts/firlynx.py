# Firlynx sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/firlynx.py -- <the export's Firlynx.glb> <out.glb>
# Carpathia No. 10002, Lynkit's second stage (docs/plans/decisions/CP-dex-1-plateau.md, "2. Firlynx"). From its picture
# (docs/art/reference/gemini/carpathia/10002-Firlynx.jpg): a lanky young lynx in mid stride, high at the shoulder blades
# and the rump and drawn up at the belly, its legs bent and set one before the other; a soft green coat with bars of
# fir bark, brown and dark green, that taper to points down the flanks, the shoulders and the haunches; the head turned
# a little and as wide again with its ruff, which hangs from the cheeks in leafy locks, light over dark; almond eyes of
# amber in a cream lid; tall ears lined tan with cream hair in them, a sprig of fir and a smaller one on each; a cream
# muzzle, breast and belly; cuffs of moss over big cream paws; a short full tail with a dark end.
#
# Written to be grown from: codrulynx.py takes from here the head's own frame (Frame), the legs, the paws, the cuffs,
# the ears, the sprigs, the bars and the eyes; each works in the places and colours it is handed.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from sculptkit import Kit, ell, tube, sheet, hull, srgb, inside, smoothstep, unit, polygon, on_ell, spline, outward, sibling, args

lick = sibling("kirinine").lick
tuft = sibling("regalynx").lock
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

COAT, COAT2, CREAM, CREAM2 = "#A0BB7C", "#86A464", "#EFEBCB", "#D8D0AC"
BARK, FIR, FIR2, DARK = "#785C42", "#33562F", "#4A7540", "#2C482B"
LEAF, LEAF2, LEAF3 = "#83A95A", "#5F8644", "#3F6535"
MOSS, MOSS2 = "#6C8F40", "#86AA55"
EARIN, NOSE, INK, TAIL, TAIL2 = "#BFB08A", "#6E6A58", "#17140E", "#36301F", "#6B6442"


# ---- shapes both stages are made of --------------------------------------------------------------------------------------
def joined(shapes):
    """Several closed shapes as one loose piece."""
    V, F = [], []
    for v, f in shapes:
        o = len(V); V += list(np.asarray(v, float)); F += [[i + o for i in g] for g in f]
    return np.array(V), F


def needle(base, d, L, w, t, side):
    """A fir needle: a flat-faced spindle from base along d, widest a little short of its middle."""
    base, d = np.array(base, float), unit(*d)
    a = np.array(side, float); a = unit(*(a - d * (a @ d))); b = np.cross(d, a)
    m = base + d * L * 0.42
    return hull([base, m + a * w, m - a * w, m + b * t, m - b * t, base + d * L], merge=0)


def sprig(base, d, face, L, w, pairs=6, bend=0.0, fat=1.0):
    """
    A sprig or a bough of fir lying flat toward face: a stem from base along d with pairs of needles leaving it forward
    on both sides, each over the next, longest a third of the way up, and one at its end. L long, w half its width;
    bend: how far its end falls away from face, as a share of L. Two shapes: the under row and the upper one.
    """
    base, d = np.array(base, float), unit(*d)
    n = np.array(face, float); n = unit(*(n - d * (n @ d))); s = np.cross(n, d)
    at = lambda t: base + d * L * t - n * L * bend * t * t
    under, over = [], []
    for i in range(pairs):
        t = 0.04 + 0.72 * i / (pairs - 1)
        g = 0.62 + 0.38 * math.sin(math.pi * min(1.0, 0.25 + t * 1.05)) - 0.3 * t
        for j in (1, -1):
            q = math.radians(47 - 20 * t)
            e = unit(*(d * math.cos(q) + s * j * math.sin(q) - n * (2 * bend * t)))
            ln = w * g / math.sin(q)
            (over if i % 2 else under).append(needle(at(t) + n * w * (0.05 if i % 2 else -0.03), e, ln * 1.12, w * 0.21 * fat, w * 0.13 * fat, np.cross(n, e)))
    end = at(0.74)
    over.append(needle(end, at(1.0) - end, L * 0.3, w * 0.22 * fat, w * 0.15 * fat, s))
    under.append(tube([at(0), at(0.4), at(0.8)], [w * 0.13, w * 0.11, w * 0.06], seg=6, per=2))
    return joined(under), joined(over)


def frond(base, d, face, L, w, teeth=5, bend=0.0, rib=0.16, sweep=0.2):
    """
    A bough of fir as one broad piece, for a mantle of them: a raised rib from base along d and on either side of it
    teeth broad needles swept forward, each a ridge of its own down to a point, so that its edge is a saw and its face
    plain. L long, w half its width, bend: how far its end falls away from face, as a share of L.
    """
    base, d = np.array(base, float), unit(*d)
    n = np.array(face, float); n = unit(*(n - d * (n @ d))); s = np.cross(n, d)
    at = lambda t: base + d * L * t - n * L * bend * t * t
    P = []
    ts = np.linspace(0.0, 0.84, teeth + 1)
    for i in range(teeth):
        a, b = ts[i], ts[i + 1]; m = (a + b) / 2
        g = w * (0.7 + 0.42 * math.sin(math.pi * min(1, 0.22 + m * 0.95)) - 0.42 * m)
        for j in (1, -1):
            h = w * rib * (1 if j > 0 else 0.86)
            q = [at(a - 0.03) + n * h * 0.8, at(b) + n * h, at(a - 0.03) - n * h * 0.4, at(b) - n * h * 0.4]
            e = at(min(b + sweep, 1.02)) + s * j * g
            mid = at(m + sweep * 0.62) + s * j * g * 0.62
            P.append(hull(q + [mid + n * h * 0.55, at(a + sweep * 0.25) + s * j * g * 0.5, e], merge=2))
    P.append(hull([at(0.76) + s * w * 0.17, at(0.76) - s * w * 0.17, at(0.78) + n * w * rib, at(0.76) - n * w * 0.05, at(1.08)], merge=0))
    return joined(P)


def lock(p, d, L, w, n, flick=0.08, f=0.5, sink=0.16, shape=(0.62, 1.0, 0.92, 0.55)):
    """A lock of fur or a long leaf: its root sunk at p, along d, w half its width, flat toward n, its point leaving
    the mass (n) by flick of its length."""
    p, d, n = np.array(p, float), unit(*d), np.array(n, float); n = unit(*(n - d * (n @ d)))
    P = [p - d * L * sink - n * w * 0.35, p + d * L * 0.2 + n * w * 0.1, p + d * L * 0.5 + n * w * 0.12, p + d * L * 0.78 + n * L * flick * 0.4, p + d * L + n * L * flick]
    return lick(P, [w * g for g in shape] + [0.002], n, f)


class Frame:
    """A part of the body drawn in measures of its own (x across toward the model's right, y back, z up) about its middle,
    made g times as large, turned by yaw toward +X, pitched up and rolled (degrees), and set at c on bone."""

    def __init__(self, k, c, g, yaw=0.0, pitch=0.0, roll=0.0, bone="head"):
        a, b, e = math.radians(yaw), math.radians(-pitch), math.radians(roll)
        Rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        Rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
        Ry = np.array([[math.cos(e), 0, math.sin(e)], [0, 1, 0], [-math.sin(e), 0, math.cos(e)]])
        self.k, self.c, self.g, self.M, self.bone = k, np.array(c, float), g, Rz @ Rx @ Ry, bone

    def at(self, p):
        return np.array(p, float) * self.g @ self.M.T + self.c

    def way(self, d):
        return unit(*(self.M @ np.array(d, float)))

    def back(self, P):
        """Places of the model in the part's own measures."""
        return (P - self.c) @ self.M / self.g

    def add(self, name, shape, colour, both=False, bone=None, **kw):
        """both: also turned over for the other side; {s} in bone is the side's."""
        for s in ((1, -1) if both else (1,)):
            V, F = shape
            V = np.asarray(V, float)
            if s < 0:
                V, F = V * (-1, 1, 1), [list(f)[::-1] for f in F]
            self.k.add(name + (("R" if s > 0 else "L") if both else ""), (V * self.g @ self.M.T + self.c, F), colour,
                       (bone or self.bone).format(s="R" if s > 0 else "L"), **kw)

    def patch(self, c, n, half, colour, up=(0, 0, 1), both=False, outline=None, eps=0.003, rings=5, segs=32):
        for s in ((1, -1) if both else (1,)):
            m = np.array([s, 1, 1.0])
            o = None if outline is None else polygon([(s * u, v) for u, v in outline][::s])
            self.k.decal(self.at(np.array(c) * m), self.way(np.array(n) * m), (half[0] * self.g, half[1] * self.g), colour, up=self.way(np.array(up) * m), eps=eps, rings=rings, segs=segs, outline=o)


def skin_of(k, voxel, smooth):
    """The very surface the fused parts added so far will have once built, for the bars to be laid on."""
    P, F = k._fuse(voxel, smooth)
    return BVHTree.FromPolygons(P.tolist(), F)


def strip(tree, C, D, H, thick=0.008, lift=0.0015, far=0.4, across=4, out=False):
    """A thin loose piece on the skin, crisp at any size: from each place C inside the body the skin is asked for along D,
    and the strip is H to either side of it there. out: the skin is the first met from C itself, for a limb that curls
    back on itself."""
    n = len(C); hit = lambda o, d: tree.ray_cast(Vector(o if out else o + d * far), Vector(d if out else -d))[0]
    P0 = np.array([hit(c, d) or c for c, d in zip(C, D)])
    T = np.gradient(P0, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    G = np.zeros((n, across, 3))
    for i in range(n):
        s = np.cross(T[i], D[i]); s /= np.linalg.norm(s)
        for j, w in enumerate(np.linspace(-1, 1, across)):
            q = hit(C[i] + s * H[i] * w, D[i])
            G[i, j] = (np.array(q) if q is not None else P0[i] + s * H[i] * w) + D[i] * lift
    return outward(sheet(lambda u, v: G, n, across, thick))


def bar(tree, places, half, zc, per=5, **kw):
    """
    A bar of the coat's pattern: places are (y, a), a the degrees round the trunk from straight up toward the side (below
    nought, the other side) as seen from its axis at height zc; half its half width at each.
    """
    n = (len(places) - 1) * per + 1; t = np.linspace(0, len(places) - 1, n)
    S = spline([(y, a / 100, 0) for y, a in places], per=per); A = np.radians(S[:, 1] * 100)
    H = np.maximum(np.interp(t, np.arange(len(places)), half), 0.0008)
    return strip(tree, np.stack([np.zeros(n), S[:, 0], np.full(n, zc)], 1), np.stack([np.sin(A), np.zeros(n), np.cos(A)], 1), H, **kw)


def hoop(tree, places, half, axis, per=5, **kw):
    """A bar round a limb: places are (z, a), a the degrees round the limb from the front toward the right; axis(z) the
    limb's middle there."""
    n = (len(places) - 1) * per + 1; t = np.linspace(0, len(places) - 1, n)
    S = spline([(z, a / 100, 0) for z, a in places], per=per); A = np.radians(S[:, 1] * 100)
    H = np.maximum(np.interp(t, np.arange(len(places)), half), 0.0008)
    return strip(tree, np.array([axis(z) for z in S[:, 0]]), np.stack([np.sin(A), -np.cos(A), np.zeros(n)], 1), H, **kw)


def follow(k, build, names):
    """Runs build (which calls k.build), then hangs the loose pieces whose names begin so on the bones of the skin beneath
    them, point by point, where the kit gives a loose piece one bone: a bar that crosses a joint bends with it."""
    loose = [(p["name"], len(p["V"])) for p in k.parts if not p["fuse"] and not p["carve"]]
    ob = build()
    P, _, W = k.surfaces[k.name]
    kd = KDTree(len(P))
    for i, v in enumerate(P.tolist()):
        kd.insert(v, i)
    kd.balance()
    at = len(P)
    for name, n in loose:
        if name.startswith(names):
            for i in range(at, at + n):
                w = W[kd.find(ob.data.vertices[i].co)[1]]; top = np.argsort(-w)[:4]; s = w[top].sum()
                for g in ob.vertex_groups:
                    g.remove([i])
                for b in top:
                    if w[b] / s > 0.01:
                        ob.vertex_groups[int(b)].add([i], float(w[b] / s), "REPLACE")
        at += n
    return ob


# ---- limbs ---------------------------------------------------------------------------------------------------------------
def paw(k, tag, c, w, l, h, colour, line, bone, yaw=0.0, claws=None):
    """A cat's paw set on the ground at c (its middle, under the wrist): a deep pad and four round toes parted by dark
    creases, w wide, l long, h high; claws: their colour."""
    a = math.radians(yaw); fw, sd = np.array([math.sin(a), -math.cos(a), 0]), np.array([math.cos(a), math.sin(a), 0])
    c = np.array(c, float)
    k.add(f"paw{tag}", ell(c + (0, 0, h * 0.52), (w * 0.46, l * 0.44, h * 0.5), rot=(0, 0, yaw)), colour, bone)
    for i, t in enumerate((-0.36, -0.125, 0.125, 0.36)):
        q = c + sd * t * w + fw * l * (0.36 - 0.55 * t * t) + (0, 0, h * (0.42 - 0.2 * abs(t)))
        k.add(f"pawtoe{tag}{i}", ell(q, (w * 0.155, l * 0.215, h * 0.41), rot=(0, 0, yaw - 25 * t)), colour, bone)
        if claws:
            b = q + fw * l * 0.15 - (0, 0, h * 0.02)
            k.add(f"claw{tag}{i}", lick([b, b + fw * l * 0.1 - (0, 0, h * 0.05), b + fw * l * 0.155 - (0, 0, h * 0.34)], [w * 0.062, w * 0.05, 0.002], sd, 0.8), claws, bone, fuse=False, surface="shell")
    # the creases between the toes
    for i, t in enumerate((-0.243, 0.0, 0.243)):
        q0, q1 = (c + sd * t * w + fw * l * (f - 0.5 * t * t) for f in (0.2, 0.57))
        k.add(f"crease{tag}{i}", tube([q0 + (0, 0, h * 0.84), (q0 + q1) / 2 + fw * l * 0.055 + (0, 0, h * 0.74), q1 + (0, 0, h * 0.3)], [w * 0.012, w * 0.021, w * 0.014], seg=6, per=3), line, bone, fuse=False)


def cuff(k, tag, c, r, bone, colours, n=11, L=0.03, seed=1, flare=1.0, axis=(0, 0, 1.0), wide=0.75):
    """A cuff of moss round a wrist at c: a soft ring and two rows of short tufts lying down over the paw, the longest
    behind."""
    rs = np.random.RandomState(seed); c = np.array(c, float); up = unit(*axis)
    k.add(f"cuff{tag}", ell(c, (r * 1.16, r * 1.18, r * 0.72)), colours[0], bone, surface="leaf")
    for row, (h, g, out_, ln) in enumerate(((0.42, 0.9, 0.42, 0.95), (-0.02, 1.0, 0.62, 1.0))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * row + rs.uniform(-0.2, 0.2)) / n
            o = np.array([math.sin(a), -math.cos(a), 0]); behind = (1 + o[1]) / 2
            q = L * ln * (0.8 + 0.35 * rs.rand() + 0.45 * behind * flare)
            k.add(f"tuft{tag}{row}{i}", tuft(c + o * r * g + up * r * (h + rs.uniform(-0.1, 0.1)), o * (out_ + 0.3 * behind * flare) - up + np.cross(up, o) * rs.uniform(-0.25, 0.25), q, r * wide, r * 0.42, up=o + up * 0.5, flick=0.14), colours[(i + row) % len(colours)], bone, fuse=False, surface="leaf")


# ---- the head --------------------------------------------------------------------------------------------------------------
def ear(F, root, d, L, w, colours, tip=0.62, cup=0.34):
    """An ear as a cupped leaf with a straight inner edge and a fuller outer one: coat behind, tan within, dark at its
    point, three locks of pale hair from its inner edge. In the head's own measures, both sides."""
    coat, dark, lining, hair, hair2 = colours
    root, d = np.array(root, float), unit(*d)
    face = np.array([0.24, -1.0, 0.0]); face = unit(*(face - d * (face @ d))); ac = np.cross(d, face); ac = ac if ac[0] > 0 else -ac
    out_ = lambda t: w * (1.05 - t) ** 0.72 * (1 + 0.32 * np.sin(np.pi * np.clip(t, 0, 1)) - 0.05)
    in_ = lambda t: w * 0.92 * (1.03 - t) ** 0.95
    def leaf(t0, t1, g, off):
        def at(u, v):
            t = t0 + (t1 - t0) * u; x = 2 * v - 1
            a = np.where(x > 0, x * out_(t), x * in_(t)) * g
            return root + d * (L * t)[..., None] + ac * a[..., None] + face * (cup * w * (1.03 - t) ** 0.8 * ((a / (w * 1.1)) ** 2 * 1.6 - 0.5) * 1.0 + off)[..., None]
        return at
    F.add("ear", outward(sheet(leaf(-0.12, tip + 0.03, 1, 0), 9, 9, 0.1)), coat, both=True, bone="ear{s}", fuse=False)
    F.add("earend", outward(sheet(leaf(tip, 0.995, 1.07, 0), 7, 9, 0.135)), dark, both=True, bone="ear{s}", fuse=False)
    F.add("earin", outward(sheet(leaf(0.02, 0.86, 0.76, 0.05), 9, 7, 0.05)), lining, both=True, bone="ear{s}", fuse=False)
    for i, (t, a, L2, q) in enumerate(((0.1, -0.62, 0.4, 0.5), (0.2, -0.6, 0.44, 0.34), (0.31, -0.55, 0.42, 0.2))):
        p = root + d * L * t + ac * a * in_(t) + face * 0.09
        F.add(f"earhair{i}", lock(p, d + ac * q, L * L2, w * 0.2, face, flick=0.02, f=0.5), hair if i != 1 else hair2, both=True, bone="ear{s}", fuse=False)
    return root + d * L * 0.96, d, ac, face


def smooth(corners, per=5):
    """An outline through corners, rounded but for its first (the inner corner) and the one marked by a third number."""
    P = [c[:2] for c in corners]; j = next(i for i, c in enumerate(corners) if len(c) > 2)
    return [tuple(p[:2]) for part in (P[:j + 1], P[j:] + P[:1]) for p in spline([(*q, 0) for q in part], per=per)[:-1]]


ALMOND = smooth([(-1.0, -0.52), (-0.62, 0.16), (-0.1, 0.62), (0.45, 0.78), (1.14, 0.7, 1), (0.93, 0.0), (0.5, -0.6), (-0.08, -0.84), (-0.6, -0.78)])


def iris(top, bottom, pupil, slit, glint=(-0.2, 0.26, 0.2), heart=None):
    """An open eye (u outward, v up): the iris from dark above to bright below, an upright pupil, one glint."""
    T, B, P = srgb(top), srgb(bottom), srgb(pupil)
    def look(u, v):
        f = np.clip((0.45 - v) / 0.95, 0, 1)[:, None]
        c = T * (1 - f) + B * f
        c[np.hypot((u - 0.02) / slit[0], (v + 0.04) / slit[1]) < 1] = P
        c[np.hypot(u - glint[0], (v - glint[1]) * 0.8) < glint[2]] = (0.97, 0.97, 0.94)
        return c
    return look


# ---- Firlynx ---------------------------------------------------------------------------------------------------------------
# Skeleton: body (0, 0.04, 0.38), head (0, -0.208, 0.493), ears (+-0.055, -0.245, 0.607), forelegs (+-0.075, -0.17, 0.3),
# hind legs (+-0.075, 0.2, 0.3), tail (0, 0.265, 0.424).
VOXEL = 0.0068
ZC = 0.4


def add_body(k):
    k.add("chest", ell((0, -0.14, 0.385), (0.083, 0.115, 0.118), rot=(14, 0, 0)), COAT, "body")
    k.add("middle", tube([(0, -0.1, 0.4), (0, 0.02, 0.408), (0, 0.13, 0.413)], [0.088, 0.074, 0.08]), COAT, "body")
    k.add("belly", ell((0, 0.005, 0.372), (0.074, 0.17, 0.088), rot=(-3, 0, 0)), COAT, "body")
    k.add("rump", ell((0, 0.175, 0.41), (0.08, 0.098, 0.096), rot=(-10, 0, 0)), COAT, "body")
    k.add("blade", ell((0.04, -0.145, 0.476), (0.036, 0.066, 0.056), rot=(16, 0, 0)), COAT, "body", mirror=True)
    k.add("neck", tube([(0, -0.14, 0.43), (0, -0.205, 0.5), (0.004, -0.255, 0.57)], [0.086, 0.07, 0.066]), COAT, "head")
    # the legs, one before the other: the near foreleg planted under the shoulder, the far one a step ahead, the near
    # hind leg trailing, the far one under the belly
    for s, side, dy, el in ((1, "R", 0.012, 0.0), (-1, "L", -0.075, -0.022)):
        m = np.array([s, 1, 1.0]); x = 0.079
        E, W = np.array([x + 0.012, -0.128 + el, 0.262]), np.array([x + 0.008, -0.162 + dy, 0.115])
        k.add(f"shoulder{side}", ell(np.array([x - 0.002, -0.162 + el * 0.4, 0.355]) * m, (0.045, 0.07, 0.094), rot=(-14, 0, 0)), COAT, f"leg{side}")
        k.add(f"foreleg{side}", tube([np.array([x, -0.165, 0.33]) * m, E * m, (E + W) / 2 * m + (0, 0.004, 0), W * m, (W + (0, -0.006, -0.05)) * m], [0.052, 0.045, 0.04, 0.034, 0.035]), COAT, f"leg{side}")
        paw(k, f"f{side}", (W + (0.001, -0.032, -0.115)) * m, 0.112, 0.138, 0.062, CREAM, "#8E8468", f"leg{side}", yaw=5 * s)
        cuff(k, f"f{side}", (W + (0, -0.007, -0.05)) * m, 0.043, f"leg{side}", (MOSS, MOSS2, MOSS), seed=3 + s, L=0.034)
    for s, side, dy in ((1, "R", 0.062), (-1, "L", -0.045)):
        m = np.array([s, 1, 1.0]); x = 0.077
        N, Hk, A = np.array([x + 0.014, 0.142 + dy * 0.5, 0.262]), np.array([x + 0.01, 0.246 + dy, 0.172]), np.array([x + 0.008, 0.222 + dy, 0.085])
        k.add(f"thigh{side}", ell(np.array([x - 0.006, 0.183 + dy * 0.22, 0.355]) * m, (0.05, 0.082, 0.108), rot=(-16 if s > 0 else -4, 0, 0)), COAT, f"hind{side}")
        k.add(f"hindleg{side}", tube([np.array([x, 0.178 + dy * 0.2, 0.33]) * m, N * m + (0, 0.018, 0), (N + Hk) / 2 * m + (0, 0.004, -0.002), Hk * m, A * m, (A + (0, -0.006, -0.035)) * m], [0.06, 0.055, 0.041, 0.034, 0.031, 0.034]), COAT, f"hind{side}")
        paw(k, f"h{side}", (A + (0.001, -0.031, -0.085)) * m, 0.108, 0.134, 0.06, CREAM, "#8E8468", f"hind{side}", yaw=4 * s)
        cuff(k, f"h{side}", (A + (0, -0.006, -0.022)) * m, 0.041, f"hind{side}", (MOSS, MOSS2, MOSS), seed=7 + s, L=0.034)
        # a tuft at the hock
        k.add(f"hock{side}", lock((Hk + (0, 0.024, 0.012)) * m, (0, 0.55, -1), 0.05, 0.016, (0, 1, 0.4), flick=0.12), COAT, f"hind{side}", fuse=False)
    # cream under the trunk and inside the thighs
    k.paint(lambda P: inside(P[:, 2] - 0.318 - 0.009 * np.sin(P[:, 1] * 95), 0.005) * inside(np.abs(P[:, 0]) - 0.08, 0.008), CREAM, on=["middle", "chest", "rump", "belly"])


def add_breast(k):
    # the breast and throat: cream from the chin to between the legs, its edge in points of fur
    def bib(P):
        x, z = np.abs(P[:, 0]), P[:, 2]
        w = np.interp(z, [0.27, 0.32, 0.4, 0.48, 0.56, 0.62], [0.03, 0.05, 0.068, 0.06, 0.05, 0.05])
        w = w - 0.013 * np.abs(((z * 26) % 1) * 2 - 1)
        return inside(x - w, 0.007) * inside(P[:, 1] + 0.165 + 0.05 * (z > 0.5), 0.01)
    k.paint(bib, CREAM, on=["chest", "neck", "blade", "shoulder"])
    for i, (x, y, z, dx, L, w, c) in enumerate(((0.0, -0.262, 0.43, 0.0, 0.1, 0.03, CREAM), (0.036, -0.252, 0.455, 0.18, 0.095, 0.026, CREAM), (-0.036, -0.252, 0.455, -0.18, 0.095, 0.026, CREAM), (0.02, -0.25, 0.375, 0.06, 0.095, 0.027, CREAM2),
                                                (-0.022, -0.248, 0.37, -0.06, 0.09, 0.027, CREAM), (0.054, -0.226, 0.4, 0.2, 0.08, 0.022, CREAM), (-0.054, -0.226, 0.4, -0.2, 0.08, 0.022, CREAM2), (0.0, -0.228, 0.32, 0.0, 0.075, 0.024, CREAM))):
        k.add(f"bib{i}", lock((x, y, z), (dx, 0.18, -1), L, w, (x * 5, -1, 0.1), flick=0.1, f=0.5), c, "body", fuse=False)
    # hair behind the elbows and at the flank
    for s, side, el in ((1, "R", 0.0), (-1, "L", -0.022)):
        for i, (dy, z, L) in enumerate(((0.045, 0.3, 0.06), (0.036, 0.268, 0.056))):
            k.add(f"elbow{side}{i}", lock((0.094 * s, -0.128 + el + dy, z), (0.1 * s, 0.4, -1), L, 0.017, (s, 0.6, 0), flick=0.1), COAT if i else COAT2, f"leg{side}", fuse=False)


def add_tail(k):
    T = [(0, 0.235, 0.445), (0.03, 0.31, 0.452), (0.075, 0.37, 0.43), (0.115, 0.415, 0.418)]
    k.add("tail", tube(T, [0.036, 0.035, 0.039, 0.036]), COAT, "tail")
    d = unit(0.55, 0.83, 0.0)
    k.paint(lambda P: smoothstep(0.315, 0.345, P[:, 1] * 0.85 + P[:, 0] * 0.52), TAIL2, on=["tail"])
    k.paint(lambda P: smoothstep(0.385, 0.4, P[:, 1] * 0.85 + P[:, 0] * 0.52), TAIL, on=["tail"])
    sd = unit(0.83, -0.55, 0)
    e = np.array(T[-1])
    for i, (a, b, back, L, w, c) in enumerate(((0.0, 0.03, 0.045, 0.1, 0.024, TAIL), (0.03, 0.014, 0.05, 0.1, 0.024, TAIL), (-0.03, 0.014, 0.05, 0.1, 0.024, TAIL), (0.012, 0.004, 0.0, 0.082, 0.03, TAIL), (0.03, -0.014, 0.05, 0.09, 0.023, TAIL),
                                               (-0.03, -0.014, 0.05, 0.09, 0.023, TAIL), (0.0, 0.032, 0.1, 0.075, 0.022, TAIL2), (0.02, -0.03, 0.07, 0.075, 0.022, CREAM2), (-0.018, -0.031, 0.07, 0.08, 0.022, CREAM2), (0.0, -0.036, 0.11, 0.07, 0.024, CREAM))):
        n = sd * a * 20 + np.array([0, 0, b * 20])
        k.add(f"tailhair{i}", lock(e + sd * a + (0, 0, b) - d * back, d + sd * a * 2 + np.array([0, 0, b * 2]), L, w, n, flick=0.06, f=0.7), c, "tail", fuse=False)


# the bars down one side: (brown or dark, the places (y, degrees round from the top), the half widths)
def bars(s):
    w = lambda m, a=0.25, b=0.05: [m * a, m, m * 0.92, m * b]
    L = [(BARK, [(0.238, 24), (0.226, 48), (0.232, 76), (0.226, 94)], w(0.0105)), (BARK, [(0.165, 6), (0.188, 34), (0.18, 62), (0.198, 88)], w(0.0125, 0.5)),
         (DARK, [(0.12, 14), (0.138, 36), (0.13, 56), (0.142, 76)], w(0.0105)), (DARK, [(0.115, 74), (0.1, 92), (0.112, 112)], [0.001, 0.0085, 0.0006]),
         (BARK, [(0.055, 6), (0.075, 36), (0.052, 66), (0.062, 98)], w(0.0135, 0.5)), (BARK, [(-0.004, 12), (0.02, 38), (0.004, 64), (0.012, 86)], w(0.0115)),
         (DARK, [(-0.028, 62), (-0.02, 80), (-0.034, 102)], [0.001, 0.0085, 0.0006]), (BARK, [(-0.062, 8), (-0.05, 36), (-0.075, 62), (-0.07, 90)], w(0.0125, 0.5)),
         (BARK, [(-0.115, 22), (-0.112, 48), (-0.135, 74), (-0.182, 96)], w(0.0125)), (BARK, [(-0.098, 82), (-0.128, 100), (-0.182, 118)], [0.001, 0.0115, 0.0006]),
         (BARK, [(-0.115, 112), (-0.142, 122), (-0.176, 132)], [0.001, 0.009, 0.0006]),
         # the haunch
         (BARK, [(0.262, 82), (0.226, 100), (0.182, 114)], [0.001, 0.0115, 0.0006]), (BARK, [(0.262, 104), (0.234, 116), (0.2, 128)], [0.001, 0.0105, 0.0006]), (DARK, [(0.172, 92), (0.166, 106), (0.148, 118)], [0.001, 0.0085, 0.0006])]
    return [(c, [(y, a * s) for y, a in P], h) for c, P, h in L]


def add_bars(k):
    tree = skin_of(k, VOXEL, 4)
    for s, side in ((1, "R"), (-1, "L")):
        for i, (c, P, h) in enumerate(bars(s)):
            k.add(f"bar{side}{i}", bar(tree, P, h, ZC), c, "body", fuse=False)
    # one down the nape
    k.add("barnape", bar(tree, [(-0.2, 0), (-0.15, 4), (-0.1, -3), (-0.05, 0)], [0.002, 0.009, 0.0085, 0.001], ZC), BARK, "body", fuse=False)


def head_frame(k):
    return Frame(k, (0.012, -0.29, 0.622), 0.114, yaw=15, pitch=2)


def add_head(k, F):
    F.add("head", ell((0, 0, 0), (0.98, 0.96, 0.93)), COAT)
    F.add("cheek", ell((0.5, -0.3, -0.34), (0.5, 0.52, 0.44)), COAT, both=True)
    F.add("bridge", tube([(0, -0.7, 0.34), (0, -0.98, 0.04), (0, -1.14, -0.2)], [0.27, 0.225, 0.2]), COAT)
    F.add("muzzle", ell((0.165, -0.99, -0.4), (0.27, 0.29, 0.22)), CREAM, both=True)
    F.add("chin", ell((0, -0.88, -0.62), (0.25, 0.26, 0.17)), CREAM)
    # cream lips running back along the jaw
    def lips(P):
        q = F.back(P); x = np.abs(q[:, 0])
        top = np.interp(x, [0.0, 0.16, 0.34, 0.5, 0.62, 0.78, 0.86], [-0.3, -0.2, -0.24, -0.42, -0.36, -0.46, -0.8])
        return inside((q[:, 2] - top) * F.g, 0.0025) * inside(x - 0.8, 0.04) * (q[:, 1] < -0.1) * (q[:, 2] > -1.1)
    k.paint(lips, CREAM, on=["head", "cheek", "muzzle", "chin", "bridge"])
    F.add("nose", outward(ell((0, -1.32, -0.185), (0.155, 0.1, 0.105), sub=3, deform=lambda V: V * np.stack([1 + 0.4 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1))), NOSE, fuse=False, surface="skin")
    # the mouth: a stroke down from the nose and a line each way, its corners low
    F.add("lipline", outward(tube([(0, -1.3, -0.28), (0, -1.285, -0.42)], [0.018, 0.02], seg=6, per=3)), INK, fuse=False)
    F.add("mouth", outward(tube([(0.0, -1.283, -0.43), (0.11, -1.262, -0.5), (0.24, -1.17, -0.535), (0.33, -1.05, -0.55)], [0.022, 0.023, 0.02, 0.008], seg=6, per=4)), INK, both=True, fuse=False)

    # the marks: strokes of bark over the brow, a green spot over each eye, two strokes back over the cheek
    F.patch((0, -0.62, 0.72), (0, -0.75, 0.75), (0.085, 0.24), BARK, up=(0, 0.7, 0.7), outline=[(-0.7, 1), (0.6, 1), (1, 0.4), (0.25, -1), (-0.6, 0.1)])
    F.patch((0.21, -0.62, 0.7), (0.2, -0.75, 0.75), (0.065, 0.19), BARK, up=(-0.2, 0.7, 0.7), both=True, outline=[(-0.8, 1), (0.7, 1), (0.8, 0.2), (-0.5, -1), (-0.9, 0.1)])
    F.patch((0.15, -0.86, 0.46), (0.15, -0.9, 0.42), (0.045, 0.1), BARK, up=(0.3, 0.3, 1), both=True)
    F.patch((0.36, -0.86, 0.41), (0.33, -0.9, 0.42), (0.082, 0.115), FIR2, up=(-0.12, 0.3, 1), both=True)
    F.patch((0.8, -0.5, 0.1), (0.85, -0.55, 0.05), (0.19, 0.055), BARK, up=(0.1, 0.1, 1), both=True, outline=[(-1, 0.2), (0, 1), (1, 0.2), (0.9, -1), (0.1, -0.4), (-0.6, -0.4)])
    F.patch((0.75, -0.58, -0.16), (0.8, -0.65, -0.1), (0.2, 0.055), BARK, up=(-0.15, -0.1, 1), both=True, outline=[(-1, 0.0), (0, 1), (1, -0.2), (0.9, -1.2), (0.1, -0.3), (-0.6, -0.5)])

    # the ears and their sprigs
    tip, d, ac, face = ear(F, (0.52, 0.1, 0.72), (0.36, 0.08, 1), 1.42, 0.46, (COAT, FIR, EARIN, CREAM, CREAM2))
    for i, (o, way, L, w) in enumerate((((0.0, 0, -0.06), d + ac * 0.42, 1.0, 0.235), ((-0.07, 0.03, -0.14), d - ac * 0.24, 0.72, 0.175))):
        a, b = sprig(tip + np.array(o), way, face, L, w, pairs=7, bend=0.04, fat=1.75)
        F.add(f"sprig{i}a", a, FIR, both=True, bone="ear{s}", fuse=False, surface="leaf")
        F.add(f"sprig{i}b", b, FIR2, both=True, bone="ear{s}", fuse=False, surface="leaf")
    # a tuft between the ears
    for i, (x, dx, L) in enumerate(((-0.1, -0.3, 0.3), (0.06, 0.1, 0.36), (0.2, 0.5, 0.28))):
        F.add(f"crown{i}", lock((x, 0.02, 0.88), (dx, 0.75, 0.62), L, 0.1, (0, -0.4, 1), flick=0.1), BARK if i == 1 else COAT, fuse=False)


# the ruff's locks, light in front over dark behind: root, way, length, half width, tone (the head's measures)
RUFF = [((0.9, 0.02, 0.36), (1, 0.12, -0.12), 0.5, 0.15, COAT), ((0.93, -0.12, 0.14), (1, 0.1, -0.3), 0.58, 0.165, COAT), ((0.92, -0.2, -0.08), (0.95, 0.08, -0.55), 0.62, 0.17, LEAF), ((0.86, -0.26, -0.32), (0.66, 0.05, -0.85), 0.62, 0.17, LEAF),
        ((0.74, -0.34, -0.5), (0.42, 0.02, -1), 0.6, 0.165, LEAF), ((0.58, -0.42, -0.64), (0.2, 0.02, -1), 0.52, 0.15, LEAF),
        ((0.95, 0.12, 0.02), (1, 0.18, -0.45), 0.68, 0.17, LEAF2), ((0.92, 0.06, -0.26), (0.75, 0.12, -0.85), 0.72, 0.175, LEAF2), ((0.82, -0.04, -0.5), (0.48, 0.05, -1), 0.8, 0.175, LEAF2), ((0.66, -0.14, -0.66), (0.24, 0.03, -1), 0.82, 0.17, LEAF2), ((0.48, -0.24, -0.72), (0.02, 0.04, -1), 0.6, 0.15, LEAF2),
        ((0.9, 0.28, -0.12), (0.85, 0.3, -0.65), 0.7, 0.17, LEAF3), ((0.84, 0.22, -0.42), (0.55, 0.25, -1), 0.86, 0.18, LEAF3), ((0.7, 0.1, -0.62), (0.32, 0.12, -1), 1.02, 0.18, LEAF3), ((0.52, -0.02, -0.72), (0.12, 0.06, -1), 0.94, 0.165, LEAF3), ((0.76, 0.42, -0.3), (0.45, 0.45, -1), 0.7, 0.17, LEAF2)]


def add_ruff(F):
    F.add("puff", ell((0.72, 0.06, -0.34), (0.3, 0.32, 0.42)), LEAF2, both=True, surface="leaf")
    for i, (p, d, L, w, c) in enumerate(RUFF):
        n = unit(p[0] * 0.75, -0.85 if p[1] < 0.2 else 0.5, 0.25)
        F.add(f"ruff{i}", lock(p, d, L, w, n, flick=0.05, f=0.42, shape=(0.5, 0.95, 1.0, 0.62)), c, both=True, fuse=False, surface="leaf")


def firlynx(src, out):
    k = Kit(src, coat="fur")
    add_body(k)
    add_breast(k)
    add_tail(k)
    F = head_frame(k)
    add_head(k, F)
    add_ruff(F)
    # the cream of the lids, under the eyes in all their states
    E = [(np.array([0.43 * s, -0.86, 0.07]), np.array([0.44 * s, -0.9, 0.08])) for s in (1, -1)]
    half = (0.285, 0.265)
    F.patch(E[0][0], E[0][1], (half[0] * 1.5, half[1] * 1.55), CREAM, both=True, outline=ALMOND, eps=0.002, rings=12, segs=64)
    add_bars(k)
    follow(k, lambda: k.build(voxel=VOXEL, smooth=4, band=0.006, wband=0.045), ("bar",))
    up = F.way((0, 0, 1))
    places = [(steady(k, F.at(c), F.way(n), up, reach=0.0025), F.way(n)) for c, n in E]
    look = iris("#7A3A12", "#F0A040", "#2A1206", (0.27, 0.52))
    k.eye_states(lambda state: lay_eyes(k, state, places, (half[0] * F.g, half[1] * F.g), ALMOND, look, CREAM, INK, up=up, rimwide=1.26, line=0.17, lift=0.001))
    k.export(out)


if __name__ == "__main__":
    firlynx(*args())
