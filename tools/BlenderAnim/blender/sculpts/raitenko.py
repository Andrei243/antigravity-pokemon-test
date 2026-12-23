# Raitenko (No. 2243 of our own, grown from Raikou) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/raitenko.py -- <the export's Raitenko.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2243-Raitenko.jpg): Raikou grown into a great sabre-toothed tiger
# under a thunderhead: the cloud that lay along Raikou's back now towers over its shoulders and streams away behind, slate
# violet, storm blue where it rings the face, with forks of white lightning in it; the helmet and the blue cross gone from
# the face, which is a tiger's, roaring, its eyes blank and pale, two bolts of fur standing from its brow; sabres as long
# as its head is deep; stripes broken like bolts over the whole coat, and a scrap of storm at its tail's burning end.
# The frame of the three beasts is here, for enkaiou.py and suiseiren.py: Skin (places on trunk and leg found by a ray, for
# inlays), beast_leg, beast_paw, tinted (a tube whose colour runs along it), puffs and fork.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, slab, srgb, inside, unit, spline, axes, outward, sibling, args

Bird = sibling("glacirune").Bird
cutout = sibling("totemsight").cutout
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
lick = sibling("kirinine").lick

YELLOW, AMBER, CREAM, STRIPE = "#F4CA3C", "#E2A631", "#FAEEA2", "#2C3450"
STORM, STORM2, STORM3, BLUE, BLUE2 = "#746B86", "#8A8099", "#5F5774", "#3A4F70", "#4A6786"
BOLT, FANG, CLAW, NOSE, MAW, TONGUE, INK = "#FFFBDC", "#FBF3D6", "#5B6072", "#6E4F52", "#5A2430", "#C0666E", "#1E2234"
CAM = unit(0.52, -0.85, 0.17)


# ==== the frame of the three beasts ================================================================================================
class Skin:
    """Places on the fused body found by a ray cast inward, for shapes cut to lie on it (cutout's at)."""

    def __init__(self, tree):
        self.tree = tree

    def cast(self, o, d, h, far=9.0, miss=0.3):
        """A ray that meets nothing within far is given the place miss along it, so that no corner lands on another limb."""
        q = self.tree.ray_cast(Vector(o), Vector(d), far)
        return (np.array(q[0]) if q[0] is not None else np.array(o) + np.array(d) * miss) - np.array(d) * h

    def of(self, ray):
        return lambda u, v, l: np.array([self.cast(*ray(a, c), h) for a, c, h in zip(np.ravel(u), np.ravel(v), np.ravel(l))])

    def trunk(self, z=0.46, r=0.13):
        """u: metres round from the spine toward +X; v: along it, +Y back."""
        def ray(u, v):
            a = u / r; d = np.array([math.sin(a), 0, math.cos(a)])
            return np.array([0, v, z]) + d * 0.3, -d
        return self.of(ray)

    def limb(self, x, y, r=0.06):
        """u: metres round a leg at x, y from its outer side toward the front; v: height. y may be a function of v."""
        def ray(u, v):
            a = u / r; d = np.array([math.cos(a), -math.sin(a), 0])
            return np.array([x, y(v) if callable(y) else y, v]) + d * 0.2, -d
        return lambda u, v, l: np.array([self.cast(*ray(a, c), h, 0.19, 0.14) for a, c, h in zip(np.ravel(u), np.ravel(v), np.ravel(l))])

    def front(self, x0=0.0, spread=0.0):
        """u, v: x and z, seen from ahead."""
        return self.of(lambda u, v: (np.array([u, -0.8, v]), np.array([0, 1.0, 0])))

    def side(self):
        return self.of(lambda y, z: (np.array([0.5, y, z]), np.array([-1.0, 0, 0])))


def beast_leg(b, tag, bone, colour, mass, rot, pts, radii, seg=18):
    """A leg that is none of a stilt's: a broad mass sunk in the trunk, and a bent tube that tapers to the ankle."""
    b.add(tag + "mass", ell(mass[0], mass[1], rot=rot), colour, bone, mirror=True)
    b.add(tag, tube(pts, radii, seg=seg), colour, bone, mirror=True)


def beast_paw(b, tag, bone, colour, claw, at, r, toes=4, claws=1.0, fan=1.0):
    """A broad cat's paw: four round toes in an arc over the pad, a hooked claw out of each."""
    at = np.array(at, float); rx, ry, rz = r
    b.add(tag, ell(at + (0, 0.008, rz * 0.98), (rx * 0.92, ry * 0.88, rz)), colour, bone, mirror=True)
    for i in range(toes):
        q = (i - (toes - 1) / 2) / (toes / 2)
        t = at + np.array([q * rx * 0.98 * fan, -ry * (0.78 - 0.34 * q * q), rz * 0.66])
        w = rx * 1.12 / toes
        b.add(f"{tag}toe{i}", ell(t, (w * 1.08, ry * 0.4, rz * 0.68)), colour, bone, mirror=True)
        if claws:
            d = unit(q * 0.45, -1, 0); c = t + d * ry * 0.27 + (0, 0, rz * 0.12)
            b.add(f"{tag}claw{i}", lick([c - d * 0.008, c + d * 0.014 * claws + (0, 0, 0.002), c + d * 0.03 * claws - (0, 0, rz * 0.55)], np.array([0.0105, 0.0095, 0.0014]) * claws, (1, 0, 0), 0.9),
                  claw, bone, fuse=False, mirror=True, surface="shell")


def tinted(b, name, pts, radii, colour, bone, seg=14, n=60, **kw):
    """A loose tube whose colour is colour(t, a): t along it, a round it (0 to 1); crisp to a ring of its points."""
    L = spline(pts, n=n); R = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(radii)), radii)
    V, F = tube(L, R, seg=seg, per=1)
    rows = (len(V) - 2) // seg
    t = np.concatenate([np.repeat(np.clip((np.arange(rows) - 2) / (n - 1), 0, 1), seg), [0, 1]])
    a = np.concatenate([np.tile(np.arange(seg) / seg, rows), [0, 0]])
    b.add(name, outward((V, F)), None, bone, tint=colour(t, a), fuse=False, **kw)
    return L


def puffs(b, tag, bone, rows):
    """Round puffs run together into one cloud: (centre, radius, colour) each, a little flattened on one another."""
    for i, (c, r, col) in enumerate(rows):
        b.add(f"{tag}{i}", ell(c, (r, r * 1.02, r * 0.95), sub=3), col, bone)


def fork(b, tree, name, pts, w, bone, colour, inner, lift=0.004, mirror=False):
    """A line of lightning on a cloud: straight runs between sharp corners, each laid on the surface as it swells, drawn
    to a point; inner is where the rays go (a place, or a line's two ends)."""
    P = np.array(pts, float); Q = []
    for a, c in zip(P, P[1:]):
        Q += [a + (c - a) * t for t in np.linspace(0, 1, 5)[:-1]]
    Q = np.array(Q + [P[-1]]); S = []
    for q in Q:
        c = np.array(inner, float); d = unit(*(c - q)); h = tree.ray_cast(Vector(q - d * 0.4), Vector(d))
        S.append(np.array(h[0]) - d * lift if h[0] is not None else q)
    S = np.array(S); t = np.linspace(0, 1, len(S))
    b.add(name, outward(tube(S, np.maximum(w * np.interp(t, [0, 0.15, 0.6, 1], [0.35, 1, 0.85, 0.12]), 0.0015), seg=6, per=1)), colour, bone, fuse=False, glow=colour, mirror=mirror)


# ==== Raitenko's body ==============================================================================================================
def glass(b, state, places, half, outline, look, scale=0.86, lift=0.0085):
    """An open eye's own light, which a patch cannot give: a thin loose glass of the eye's colours over its patch, cut
    under the lid where the eye is fierce."""
    if state not in ("Open", "Fierce"):
        return
    P, F, _ = b.k.surfaces[b.k.name]; tree = BVHTree.FromPolygons(P.tolist(), F)
    for s, (p, n) in zip((1, -1), places):
        n = unit(*n); x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x)
        O = np.array(spline([(u, v, 0) for u, v in outline], per=3, closed=True))[:, :2]
        if state == "Fierce":
            O[:, 1] = np.minimum(O[:, 1], 0.02 + 0.5 * O[:, 0])
        mid = O.mean(0); m = len(O); ring = [mid] + [mid + (q - mid) * g * scale for g in (0.34, 0.68, 1.0) for q in O]; top = []
        for u, v in ring:
            o = p + x * u * s * half[0] + y * v * half[1]; h_ = tree.ray_cast(Vector(o + n * 0.3), Vector(-n))
            top.append((np.array(h_[0]) if h_[0] is not None else o) + n * lift)
        top = np.array(top); N = len(top); G = []
        for i in range(m):
            j = (i + 1) % m
            G += [[0, 1 + i, 1 + j]] + [[1 + g * m + i, 1 + g * m + m + i, 1 + g * m + m + j, 1 + g * m + j] for g in (0, 1)] + [[2 * m + 1 + i, N + 1 + i, N + 1 + j, 2 * m + 1 + j], [N, N + 1 + j, N + 1 + i]]
        V = np.vstack([top, [top[0] - n * 0.004], top[2 * m + 1:] - n * 0.004]); C = look(np.array(ring)[:, 0], np.array(ring)[:, 1])
        b.add(f"glass{s}", outward((V, G)), None, "head", tint=np.vstack([C, C[:1], C[2 * m + 1:]]), fuse=False, glow="#FFD070")


def states(b, lay):
    """The eyes' five states (the kit's eye_states) built by the bird's own build, so that a glass keeps its colours."""
    k, plain = b.k, b.k.build
    def coloured(**kw):
        k.build = plain; ob = b.build(**kw); k.build = coloured
        return ob
    k.build = coloured; k.eye_states(lay); k.build = plain


def foreline(z):
    return np.interp(z, [0.06, 0.14, 0.25, 0.36], [-0.205, -0.192, -0.168, -0.185])


def hindline(z):
    return np.interp(z, [0.06, 0.15, 0.22, 0.3], [0.24, 0.252, 0.2, 0.172])


def add_body(b):
    b.add("chest", ell((0, -0.165, 0.45), (0.146, 0.14, 0.158)), YELLOW, "body")
    b.add("middle", ell((0, 0.03, 0.452), (0.126, 0.2, 0.134)), YELLOW, "body")
    b.add("rump", ell((0, 0.185, 0.458), (0.13, 0.118, 0.134)), YELLOW, "body")
    b.add("withers", ell((0, -0.12, 0.535), (0.115, 0.14, 0.078)), YELLOW, "body")
    b.add("neck", tube([(0, -0.17, 0.5), (0, -0.25, 0.555), (0, -0.3, 0.59)], [0.13, 0.115, 0.1]), YELLOW, "head")
    beast_leg(b, "fore", "leg{s}", YELLOW, ((0.112, -0.175, 0.4), (0.074, 0.1, 0.152)), (6, 0, 0),
              [(0.118, -0.185, 0.36), (0.128, -0.166, 0.25), (0.133, -0.19, 0.14), (0.134, -0.204, 0.062)], [0.078, 0.067, 0.056, 0.057])
    beast_leg(b, "hind", "hind{s}", YELLOW, ((0.106, 0.186, 0.368), (0.077, 0.118, 0.152)), (-12, 0, 0),
              [(0.112, 0.158, 0.3), (0.12, 0.198, 0.22), (0.126, 0.254, 0.152), (0.127, 0.24, 0.06)], [0.076, 0.058, 0.044, 0.048])
    beast_paw(b, "paw", "leg{s}", YELLOW, CLAW, (0.137, -0.228, 0.0), (0.073, 0.082, 0.045), claws=1.15)
    beast_paw(b, "hpaw", "hind{s}", YELLOW, CLAW, (0.13, 0.212, 0.0), (0.063, 0.072, 0.039))
    for i, (x, y, z, d, L) in enumerate(((0.128, -0.115, 0.27, (0.1, 0.8, -0.5), 0.07), (0.132, -0.115, 0.225, (0.1, 0.8, -0.6), 0.06))):
        d = unit(*d); p = np.array((x, y, z))
        b.add(f"elbow{i}", lick([p - d * 0.02, p + d * L * 0.4, p + d * L], [0.02, 0.018, 0.0015], (1, 0, 0), 0.6), YELLOW, "leg{s}", fuse=False, mirror=True)
    # cream down the breast, under the belly and inside the legs
    b.paint(lambda P: inside(np.hypot(P[:, 0] / 0.09, (P[:, 2] - 0.42) / 0.17) - 1, 0.06) * inside(P[:, 1] + 0.2, 0.02), CREAM, on=["chest", "neck"])
    b.paint(lambda P: inside(P[:, 2] - 0.345 - 0.012 * np.abs(np.sin(60 * P[:, 1])), 0.006) * inside(np.abs(P[:, 0]) - 0.1, 0.012), CREAM, on=["middle", "chest", "rump"])
    b.paint(lambda P: inside(np.abs(P[:, 0]) - 0.107, 0.007) * inside(P[:, 2] - 0.36, 0.02) * inside(0.075 - P[:, 2], 0.012), CREAM, on=["fore", "hind"])


def jagged(line, half, teeth=1.0):
    """The outline of a stripe broken like a bolt: line its corners, half its half width at each; it steps at the corners."""
    P = np.array(line, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1)
    h = np.array(half, float)[:, None]
    return [tuple(p) for p in P + N * h] + [tuple(p) for p in (P - N * h)[::-1]]


def zig(u0, v0, u1, v1, w, amp=0.014, steps=4, flip=1):
    """A stripe from (u0, v0) to its point at (u1, v1), knocked aside at each step."""
    t = np.linspace(0, 1, steps + 1); a, c = np.array((u0, v0)), np.array((u1, v1)); d = (c - a) / np.linalg.norm(c - a); n = np.array((-d[1], d[0]))
    L = [a + (c - a) * q + n * amp * flip * ((-1) ** i) * (0 < i < steps) for i, q in enumerate(t)]
    return jagged(L, [w * g for g in np.interp(t, [0, 0.25, 0.7, 1], [0.55, 1.0, 0.75, 0.04])])


def add_stripes(b, tree):
    st = dict(fuse=False, mirror=True); S = Skin(tree)
    at = S.trunk()
    for i, (v0, u0, v1, u1, w, f) in enumerate(((-0.035, 0.05, -0.052, 0.245, 0.017, 1), (0.02, 0.012, 0.012, 0.3, 0.0195, 1), (0.076, 0.012, 0.066, 0.265, 0.0195, 1), (0.132, 0.012, 0.128, 0.2, 0.0185, 1),
                                               (0.186, 0.012, 0.2, 0.17, 0.0165, 1), (0.236, 0.012, 0.262, 0.13, 0.0145, 1))):
        b.add(f"stripe{i}", cutout(at, zig(u0, v0, u1, v1, w, amp=0.017, steps=5, flip=f), 0.0045, 0.012, 0.022), STRIPE, "body", **st)
    # shoulder and foreleg; thigh and shank: seen round the limb, u from its outer side toward the front
    for tag, bone, ax, line, rows in (
            ("fs", "leg{s}", 0.06, foreline, ((-0.03, 0.47, 0.0, 0.33, 0.0165, 1, 4), (0.034, 0.43, 0.052, 0.3, 0.0145, -1, 4), (-0.06, 0.29, 0.03, 0.225, 0.0135, 1, 3), (-0.05, 0.225, 0.045, 0.165, 0.0125, -1, 3), (0.078, 0.35, 0.09, 0.24, 0.0115, 1, 3))),
            ("hs", "hind{s}", 0.06, hindline, ((-0.045, 0.45, 0.0, 0.31, 0.016, 1, 4), (0.03, 0.42, 0.055, 0.29, 0.014, -1, 4), (-0.085, 0.36, -0.04, 0.25, 0.0135, 1, 3), (-0.05, 0.225, 0.045, 0.2, 0.012, 1, 3), (-0.05, 0.168, 0.04, 0.142, 0.0115, -1, 3)))):
        at = S.limb(ax, line, 0.075)
        for i, (u0, z0, u1, z1, w, f, n) in enumerate(rows):
            b.add(f"{tag}{i}", cutout(at, zig(u0, z0, u1, z1, w, amp=0.012, steps=n, flip=f), 0.0045, 0.012, 0.02), STRIPE, bone, **st)
    at = S.front()                                                       # two on the breast
    for i, (x0, z0, x1, z1, w) in enumerate(((0.092, 0.49, 0.06, 0.4, 0.0125), (0.1, 0.43, 0.075, 0.355, 0.011))):
        b.add(f"breast{i}", cutout(at, zig(x0, z0, x1, z1, w, amp=0.01, steps=3), 0.0045, 0.012, 0.02), STRIPE, "body", **st)


def add_tail(b):
    P = [(0.0, 0.27, 0.5), (0.035, 0.345, 0.41), (0.09, 0.392, 0.29), (0.165, 0.4, 0.21), (0.24, 0.378, 0.205), (0.285, 0.35, 0.265)]
    def rings(t, a):
        q = (t * 7.2 + 0.1 * np.abs(((a * 3) % 1) - 0.5)) % 1.0
        C = np.where(((q > 0.6) & (t < 0.9))[:, None], srgb(STRIPE)[None], srgb(YELLOW)[None])
        return C
    L = tinted(b, "tail", P, [0.042, 0.033, 0.029, 0.0275, 0.027, 0.026], rings, "tail", n=80)
    # its end a bolt: a pale hooked blade with splinters of fur at its root
    o, f = L[-1], CAM; s = unit(*np.cross((0, 0, 1.0), f)); z = np.array([0, 0, 1.0])
    out = [(-0.03, -0.03), (0.026, -0.04), (0.066, -0.012), (0.038, 0.012), (0.058, 0.045), (0.024, 0.045), (0.022, 0.095), (0.012, 0.15), (-0.014, 0.1), (-0.05, 0.075), (-0.028, 0.045), (-0.06, 0.02), (-0.03, 0.0)]
    b.add("tailbolt", slab(out, o + f * 0.004, s, z, 0.034), YELLOW, "tail", fuse=False)
    b.add("taillight", slab([(0.018, 0.0), (0.03, 0.036), (0.012, 0.055), (0.012, 0.14), (-0.008, 0.095), (-0.026, 0.066), (-0.008, 0.045)], o + f * 0.005, s, z, 0.042), CREAM, "tail", fuse=False)
    # the scrap of storm standing on it
    c = o + s * 0.008 + z * 0.215
    b.add("scrap", outward(tube([o + z * 0.128 + s * 0.008, o + z * 0.158 + s * 0.02, c, c + z * 0.042 + s * 0.012, c + z * 0.092 - s * 0.03], [0.004, 0.016, 0.034, 0.024, 0.002], seg=12, per=5)), STORM, "tail", fuse=False)
    for i, (x, h, r) in enumerate(((-0.022, -0.012, 0.027), (0.026, 0.004, 0.027), (0.004, 0.02, 0.03))):
        b.add(f"scrapuff{i}", ell(c + s * x + z * h + f * 0.006 * (i - 1), (r, r, r), sub=2), (STORM2, STORM, STORM2)[i], "tail", fuse=False)
    for g in (1, -1):
        b.add(f"scrapbolt{g}", outward(tube([c + f * 0.031 * g + s * x + z * h for x, h in ((0.02, 0.04), (0.0, 0.012), (0.016, 0.002), (0.002, -0.045))], [0.003, 0.006, 0.006, 0.002], seg=6, per=1)), BOLT, "tail", fuse=False, glow=BOLT)


# ==== the thunderhead ==============================================================================================================
def add_cloud(k):
    b = Bird(k)
    T = [((0.0, -0.115, 0.895), 0.105, STORM2), ((0.075, -0.03, 0.865), 0.09, STORM), ((-0.08, -0.05, 0.875), 0.09, STORM), ((0.09, -0.175, 0.85), 0.085, STORM), ((-0.09, -0.18, 0.86), 0.085, STORM2),
         ((0.16, -0.12, 0.765), 0.085, STORM2), ((-0.16, -0.12, 0.775), 0.085, STORM), ((0.14, 0.0, 0.74), 0.095, STORM3), ((-0.14, 0.0, 0.75), 0.095, STORM2), ((0.0, 0.06, 0.79), 0.1, STORM2),
         ((0.0, -0.06, 0.72), 0.16, STORM), ((0.075, 0.09, 0.685), 0.085, STORM), ((-0.08, 0.085, 0.69), 0.08, STORM3), ((0.0, 0.11, 0.625), 0.07, STORM3), ((0.13, -0.03, 0.64), 0.075, STORM), ((-0.13, -0.03, 0.645), 0.075, STORM)]
    # smaller billows crowding over them, on the sides the two cameras see
    T += [((0.07, -0.19, 0.935), 0.055, STORM2), ((-0.06, -0.2, 0.93), 0.055, STORM), ((0.105, -0.085, 0.925), 0.055, STORM2), ((-0.1, -0.09, 0.93), 0.055, STORM2), ((0.205, -0.07, 0.815), 0.055, STORM2), ((0.215, -0.15, 0.745), 0.055, STORM),
          ((-0.21, -0.075, 0.82), 0.055, STORM2), ((-0.215, -0.15, 0.74), 0.055, STORM2), ((0.21, -0.04, 0.715), 0.055, STORM2), ((-0.205, -0.03, 0.7), 0.055, STORM), ((0.05, 0.06, 0.885), 0.06, STORM2), ((-0.05, 0.07, 0.865), 0.06, STORM),
          ((0.1, 0.075, 0.8), 0.06, STORM), ((-0.11, 0.075, 0.8), 0.06, STORM2), ((0.0, 0.145, 0.745), 0.06, STORM2), ((-0.06, 0.15, 0.68), 0.05, STORM), ((0.1, 0.17, 0.77), 0.05, STORM2), ((0.16, 0.2, 0.685), 0.042, STORM), ((0.17, 0.235, 0.78), 0.04, STORM2), ((0.235, 0.285, 0.8), 0.034, STORM2), ((0.19, 0.285, 0.825), 0.027, STORM), ((0.13, 0.2, 0.67), 0.045, STORM2), ((-0.095, 0.2, 0.775), 0.04, STORM2)]
    puffs(b, "storm", "body", T)
    # the arms of it that stream away behind, out to one side where they are seen
    b.add("armA", tube([(0.05, 0.06, 0.74), (0.105, 0.155, 0.72), (0.17, 0.235, 0.74), (0.225, 0.29, 0.79), (0.232, 0.315, 0.85), (0.19, 0.325, 0.885), (0.15, 0.32, 0.875)], [0.075, 0.062, 0.046, 0.03, 0.02, 0.012, 0.0075], seg=14), STORM2, "body")
    b.add("armB", tube([(0.09, 0.14, 0.69), (0.15, 0.21, 0.65), (0.215, 0.27, 0.665), (0.255, 0.285, 0.71)], [0.05, 0.034, 0.018, 0.0075], seg=12), STORM, "body")
    b.add("armC", tube([(-0.05, 0.1, 0.74), (-0.09, 0.185, 0.76), (-0.12, 0.24, 0.81), (-0.1, 0.262, 0.86)], [0.065, 0.042, 0.021, 0.0075], seg=12), STORM, "body")
    b.add("armD", tube([(0.05, 0.12, 0.6), (0.09, 0.19, 0.605), (0.14, 0.225, 0.635)], [0.04, 0.024, 0.0075], seg=12), STORM3, "body")
    # storm blue where it rings the face, down to the throat
    ring = [((0.0, -0.235, 0.795), 0.082, BLUE2), ((0.085, -0.235, 0.755), 0.072, BLUE), ((-0.085, -0.235, 0.76), 0.072, BLUE2), ((0.142, -0.225, 0.675), 0.07, BLUE2), ((-0.142, -0.225, 0.68), 0.07, BLUE),
            ((0.15, -0.205, 0.59), 0.066, BLUE), ((-0.15, -0.205, 0.59), 0.066, BLUE2), ((0.115, -0.215, 0.515), 0.058, BLUE2), ((-0.115, -0.215, 0.515), 0.058, BLUE), ((0.05, -0.245, 0.475), 0.055, BLUE), ((-0.05, -0.245, 0.475), 0.055, BLUE),
            ((0.0, -0.18, 0.66), 0.15, BLUE)]
    ring += [((0.05, -0.29, 0.8), 0.05, BLUE), ((-0.05, -0.29, 0.805), 0.05, BLUE), ((0.13, -0.28, 0.725), 0.046, BLUE2), ((-0.13, -0.28, 0.73), 0.046, BLUE), ((0.175, -0.255, 0.63), 0.044, BLUE2), ((-0.175, -0.255, 0.635), 0.044, BLUE2), ((0.155, -0.25, 0.545), 0.042, BLUE), ((-0.155, -0.25, 0.545), 0.042, BLUE2)]
    puffs(b, "ring", "head", ring)
    # the folds between one billow and the next drawn in a deeper tone
    def folds(rows, wide):
        C, R = np.array([r[0] for r in rows]), np.array([r[1] for r in rows])
        def mask(P):
            D = np.sort(np.linalg.norm(P[:, None] - C[None], axis=2) - R[None], axis=1)
            return 0.85 * inside(D[:, 1] - D[:, 0] - wide, wide * 1.3)
        return mask
    b.paint(folds(T, 0.0075), "#4E4763", on=["storm"]); b.paint(folds(ring, 0.0065), "#283A56", on=["ring"])
    tree = b.skin(0.0105, smooth=2)
    c = (0.0, -0.08, 0.7)
    F = [("a", [(0.05, -0.12, 1.0), (0.09, -0.2, 0.93), (0.055, -0.24, 0.89), (0.1, -0.28, 0.82), (0.07, -0.31, 0.76)], 0.0125), ("a2", [(0.055, -0.24, 0.89), (-0.01, -0.27, 0.86), (0.0, -0.3, 0.8)], 0.0085),
         ("b", [(0.17, 0.06, 0.86), (0.2, -0.03, 0.8), (0.25, -0.08, 0.81), (0.22, -0.15, 0.72), (0.23, -0.22, 0.7), (0.2, -0.28, 0.63)], 0.013), ("b2", [(0.25, -0.08, 0.81), (0.2, -0.14, 0.88), (0.17, -0.19, 0.9)], 0.008), ("b3", [(0.22, -0.15, 0.72), (0.25, -0.12, 0.65), (0.23, -0.18, 0.6)], 0.008),
         ("c", [(-0.05, -0.15, 0.99), (-0.11, -0.22, 0.91), (-0.08, -0.26, 0.86), (-0.14, -0.28, 0.78)], 0.0115), ("d", [(-0.2, -0.02, 0.85), (-0.25, -0.1, 0.78), (-0.21, -0.14, 0.73), (-0.24, -0.22, 0.65)], 0.0115),
         ("e", [(0.06, 0.1, 0.95), (0.02, 0.17, 0.86), (0.07, 0.19, 0.83), (0.03, 0.22, 0.74)], 0.013), ("e2", [(0.02, 0.17, 0.86), (-0.05, 0.18, 0.84), (-0.09, 0.17, 0.77)], 0.0095), ("f", [(-0.1, 0.05, 0.96), (-0.14, 0.12, 0.87), (-0.1, 0.16, 0.82)], 0.0095)]
    for n, P, w in F:
        fork(b, tree, "bolt" + n, P, w, "head" if n == "a2" else "body", BOLT, c)
    fork(b, tree, "boltarm", [(0.12, 0.12, 0.8), (0.17, 0.17, 0.76), (0.16, 0.2, 0.79), (0.22, 0.26, 0.8)], 0.0085, "body", BOLT, (0.15, 0.24, 0.72))
    b.build(voxel=0.0095, smooth=2, band=0.012, wband=0.09, name="cloud")


# ==== the head =====================================================================================================================
HC, HS = np.array([0.0, -0.34, 0.614]), 0.117


def h(x, y, z):
    return HC + np.array([x, y, z]) * HS


def hp(shape):
    return np.asarray(shape[0]) * HS + HC, shape[1]


def add_head(b):
    A = lambda n, s, c, **kw: b.add(n, hp(s), c, "head", **kw)
    A("skull", ell((0, 0, 0.05), (0.98, 0.98, 0.86)), YELLOW)
    A("cheek", ell((0.56, -0.16, -0.3), (0.5, 0.52, 0.58)), YELLOW, mirror=True)
    A("snout", tube([(0, -0.55, 0.06), (0, -1.0, 0.0), (0, -1.3, -0.08)], [0.52, 0.46, 0.4], seg=18), YELLOW)
    A("pad", ell((0.25, -1.3, -0.25), (0.31, 0.34, 0.25)), CREAM, mirror=True)
    A("browf", tube([(0.16, -0.98, 0.34), (0.5, -0.86, 0.52), (0.86, -0.46, 0.7)], [0.13, 0.18, 0.12], seg=12), CREAM, mirror=True)
    A("jaw", tube([(0, -0.2, -0.86), (0, -0.72, -1.14), (0, -1.08, -1.24)], [0.5, 0.39, 0.33], seg=16), CREAM)
    A("jowl", tube([(0.52, -0.25, -0.45), (0.42, -0.5, -0.86), (0.28, -0.85, -1.08)], [0.33, 0.24, 0.2], seg=12), CREAM, mirror=True)
    kw = dict(fuse=False, surface="shell")
    A("nose", hull([(-0.24, -1.6, 0.13), (0.24, -1.6, 0.13), (0, -1.76, -0.14), (-0.15, -1.45, 0.24), (0.15, -1.45, 0.24), (-0.2, -1.72, 0.04), (0.2, -1.72, 0.04), (0, -1.4, -0.1)], merge=1), NOSE, **kw)
    A("maw", ell((0, -0.82, -0.66), (0.44, 0.56, 0.42), rot=(20, 0, 0), sub=3), MAW, fuse=False)
    A("tongue", ell((0, -0.98, -0.92), (0.24, 0.42, 0.1), rot=(14, 0, 0), sub=3), TONGUE, fuse=False)
    # the sabres, and the smaller teeth
    t = [((0.33, -1.42, -0.3), 1.24, 0.128, 1), ((0.13, -1.55, -0.38), 0.2, 0.06, 1), ((0.25, -1.12, -0.99), 0.44, 0.085, -1), ((0.1, -1.24, -1.0), 0.2, 0.055, -1), ((0.38, -0.95, -0.44), 0.22, 0.065, 1)]
    for i, (p, L, r, w) in enumerate(t):
        p = np.array(p); y = 0.16 if i == 0 else 0.03
        A(f"tooth{i}", lick([p + (0, 0, 0.14 * w), p - (0, 0.05 * (i == 0), L * 0.35 * w), p + (0.02, y * 0.3, -L * 0.72 * w), p + (0.03, y, -L * w)], [r, r, r * 0.68, 0.006], (1, 0, 0), 0.92), FANG, mirror=True, **kw)
    # the ruff of its cheeks: broken points of fur, cream over yellow, thrown back and down
    for i, (x, y, z, d, L, w, c) in enumerate(((0.8, 0.0, 0.32, (1, 0.35, 0.42), 0.52, 0.17, YELLOW), (0.9, 0.0, 0.02, (1, 0.4, 0.02), 0.62, 0.2, CREAM), (0.9, -0.05, -0.28, (1, 0.35, -0.3), 0.64, 0.2, YELLOW), (0.82, -0.1, -0.56, (0.9, 0.3, -0.62), 0.66, 0.2, CREAM),
                                               (0.62, -0.2, -0.8, (0.6, 0.2, -1), 0.6, 0.18, CREAM), (0.42, -0.35, -1.0, (0.3, 0.15, -1), 0.5, 0.15, CREAM))):
        p, d = np.array((x, y, z)), unit(*d)
        p, L, w = p - d * 0.12, L * 1.3, w * 1.35
        A(f"ruff{i}", lick([p - d * 0.2, p + d * L * 0.3, p + d * L * 0.68 + (0, 0, 0.03), p + d * L], [w * 1.1, w, w * 0.55, 0.008], (0.25, -1, 0.1), 0.5), c, fuse=False, mirror=True)
    for i, (x, L) in enumerate(((0.0, 0.34), (0.16, 0.26))):              # the beard
        A(f"beard{i}", lick([(x, -1.06, -1.4), (x * 1.1, -1.05, -1.52), (x * 1.3, -1.0, -1.4 - L)], [0.14, 0.12, 0.008], (0, 1, 0), 0.6), CREAM, fuse=False, mirror=i > 0)
    A("ear", hull([(0.58, 0.16, 0.6), (0.96, 0.24, 0.42), (0.78, 0.5, 0.5), (1.0, 0.24, 1.24), (0.7, 0.05, 0.78), (1.02, 0.16, 0.8)], merge=1), YELLOW, fuse=False, mirror=True)
    # two bolts of fur struck up from its brows
    for s in (1, -1):
        O = [(0.1, 0.5), (0.3, 0.86), (0.16, 0.9), (0.46, 1.32), (0.3, 1.34), (0.66, 2.02), (0.56, 1.38), (0.78, 1.42), (0.6, 0.98), (0.82, 0.98), (0.62, 0.52)]
        A(f"brand{s}", slab([(s * x, z - 0.5) for x, z in O], (0, -0.66, 0.42), (1, 0, 0), unit(0, 0.42, 1), 0.17), YELLOW, fuse=False)
        A(f"brandin{s}", slab([(s * x, z - 0.5) for x, z in ((0.28, 0.62), (0.4, 0.88), (0.33, 0.93), (0.52, 1.24), (0.44, 1.3), (0.6, 1.66), (0.52, 1.22), (0.64, 1.22), (0.5, 0.86), (0.62, 0.8), (0.5, 0.56))], (0, -0.68, 0.42), (1, 0, 0), unit(0, 0.42, 1), 0.2), CREAM, fuse=False)


def face_stripes(b, tree):
    at = Skin(tree).of(lambda u, v: (h(u * 0.55, -3.2, v * 0.9 - 0.0) + 0 * HC, unit(*(h(u, 0.0, v) - h(u * 0.55, -3.2, v * 0.9)))))
    st = dict(fuse=False, mirror=True)
    rows = [zig(0.9, 0.06, 0.74, -0.52, 0.052, amp=0.06, steps=4), zig(1.02, 0.48, 0.96, -0.2, 0.052, amp=0.06, steps=4, flip=1), zig(0.72, -0.24, 0.42, -0.02, 0.034, amp=0.02, steps=2), zig(0.74, -0.42, 0.42, -0.2, 0.032, amp=0.02, steps=2)]
    for i, O in enumerate(rows):
        b.add(f"facestripe{i}", cutout(at, O, 0.0035, 0.012, 0.1), STRIPE, "head", **st)
    b.add("brow", cutout(at, [(0.0, 0.42), (0.13, 0.68), (0.13, 0.9), (0.0, 0.66), (-0.13, 0.9), (-0.13, 0.68)], 0.0035, 0.012, 0.1), STRIPE, "head", fuse=False)


EYE = [(-1.0, -0.72), (-0.5, -0.12), (0.1, 0.36), (0.6, 0.68), (1.0, 0.86), (0.98, 0.15), (0.62, -0.55), (0.05, -0.9), (-0.55, -0.98)]


def look(u, v):
    r = np.hypot((u + 0.05) / 0.95, (v + 0.12) / 0.9)
    C = np.tile(srgb("#F7E9A0"), (len(u), 1)); C[r < 0.72] = srgb("#FFFDF0")
    return C


def raitenko(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_cloud(k)
    add_body(b); add_head(b)
    tree = b.skin(0.0088)
    add_stripes(b, tree); face_stripes(b, tree); add_tail(b)
    b.build(voxel=0.0088, smooth=4, band=0.005, wband=0.05)
    E = []
    for s in (1, -1):
        n = unit(0.46 * s, -0.88, 0.12); p = h(0.5 * s, -0.9, 0.24)
        E.append((steady(k, p, n, reach=0.0025), n))
    def lay(state):
        lay_eyes(k, state, E, (0.031, 0.0235), EYE, look, YELLOW, INK, rimwide=1.3, shut=1.0, line=0.2 if state == "Squeeze" else 0.3)
        glass(b, state, E, (0.031, 0.0235), EYE, look)
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    raitenko(*args())
