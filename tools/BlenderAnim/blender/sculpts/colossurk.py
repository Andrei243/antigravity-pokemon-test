# Colossurk (No. 2623 of our own, grown from Golurk) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/colossurk.py -- <the export's Colossurk.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2623-Colossurk.jpg) and its three-view sheet: Golurk rebuilt as a colossus
# of mossy stone: a small helmet sunk between great layered shoulder plates, two yellow eyes lit in the dark of its visor, a
# breast of two slabs over a belly cracked with yellow light, forearms like drums, hands of blocks and boots with a rocket at
# each side. Golurk's seal is now two long strips of written cloth crossed over its breast, and the new thing is the
# second seal: a band of the same cloth tied round its brow like a crown, one torn end standing up, two hanging down.
# What a later lot may take: Belt (a strap drawn taut round any set of stones, with places on it for signs), trace (the
# outline of a line of even width with mitred corners) and drum (a faceted barrel).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, lathe, srgb, unit, boxy, spline, axes, outward, sibling, args

rg = sibling("regimonolith"); Golem, block = rg.Golem, rg.block
cutout = sibling("totemsight").cutout
seen = sibling("dryadeon").seen
states = sibling("raitenko").states

GREEN, GREEN2 = ("#7F8463", "#9CA283", "#565B43"), ("#6B7056", "#878C70", "#484C39")
TEAL = ("#566054", "#727C6C", "#373E37")
GREY, GREY2 = ("#646358", "#7E7D70", "#403F38"), ("#55534A", "#6C6A5F", "#36342E")
BROWN, BROWN2 = ("#8C7459", "#A78E70", "#5F4D3B"), ("#77624C", "#8F785E", "#503F31")
CLOTH, CLOTH2, RUNE = "#C6AF8A", "#A08763", "#6E573C"
GOLD, DARK, VOID = "#C29A3E", "#33322C", "#121310"
GLOW, HOT = "#FFC93A", "#FFF08A"
TONES = lambda t: (t[1], t[0], t[2])                                   # faced() takes light, middle, dark


# ==== what others may take =====================================================================================================
def trace(P, half):
    """The outline of an open line of even width with mitred corners, for cutout."""
    P = np.array(P, float); T = np.diff(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1); L = [P[0] + N[0] * half - T[0] * 0]
    R = [P[0] - N[0] * half]
    for i in range(1, len(P) - 1):
        m = N[i - 1] + N[i]; m = m / (m @ N[i]) / 1.0; L.append(P[i] + m * half); R.append(P[i] - m * half)
    L.append(P[-1] + N[-1] * half); R.append(P[-1] - N[-1] * half)
    return np.vstack([L, R[::-1]])


def drum(c, axis, rows, n=10, squash=1.0, turn=0.0, face=(0, -1.0, 0)):
    """A faceted barrel: rows are (radius, place along axis) from one end to the other; squash narrows it across face."""
    a = unit(*axis); f = np.array(face, float); f = unit(*(f - a * (f @ a))); s = np.cross(a, f); c = np.array(c, float)
    A = np.arange(n) / n * 2 * math.pi + math.radians(turn)
    return hull([c + a * h + (s * math.cos(q) + f * math.sin(q) * squash) * r for r, h in rows for q in A], merge=4)


class Belt:
    """A strap drawn taut round stones (tree): the hull of where the plane through c, square to n, meets them. at(u, v, lift):
    u metres along it from the front (toward +X first), v across it."""

    def __init__(self, tree, c, n, wide, m=120, reach=0.6, ease=0.0):
        self.c, self.n, self.w = np.array(c, float), unit(*n), wide
        f = np.array([0, -1.0, 0]); f = unit(*(f - self.n * (f @ self.n))); s = np.cross(self.n, f); s = s * np.sign(s[0]); P = []
        for q in np.linspace(0, 2 * math.pi, m, endpoint=False):
            d = f * math.cos(q) + s * math.sin(q); r = 0.02
            for v in (-0.45, 0, 0.45):
                h = tree.ray_cast(Vector(self.c + d * reach + self.n * v * wide), Vector(-d))
                if h[0] is not None:
                    r = max(r, float((np.array(h[0]) - self.c) @ d))
            P.append((r * math.sin(q), r * math.cos(q)))
        P = np.array(P); o = sorted(range(m), key=lambda i: tuple(P[i])); H = []
        for order in (o, o[::-1]):                                     # its convex hull
            L = []
            for i in order:
                while len(L) > 1 and np.cross(P[L[-1]] - P[L[-2]], P[i] - P[L[-2]]) <= 0:
                    L.pop()
                L.append(i)
            H += L[:-1]
        H = P[H]; H = np.vstack([H, H[:1]]); g = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(H, axis=0), axis=1))]); t = np.linspace(0, g[-1], 241)[:-1]; Q = np.stack([np.interp(t, g, H[:, i]) for i in (0, 1)], 1)
        k = 3; Q = sum(np.roll(Q, j, 0) for j in range(-k, k + 1)) / (2 * k + 1)
        if np.cross(Q[0], Q[1]) > 0:                                    # u runs from the front toward +X
            Q = Q[::-1]
        i = np.argmax(Q[:, 1] - np.abs(Q[:, 0]) * 3); Q = np.roll(Q, -i, 0); self.Q = np.vstack([Q, Q[:1]]); self.g = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(self.Q, axis=0), axis=1))]); self.long = self.g[-1]; self.f, self.s = f, s

    def at(self, u, v, l):
        u, v, l = np.broadcast_arrays(*(np.asarray(q, float).ravel() for q in (u, v, l))); u = np.mod(u, self.long)
        p = np.stack([np.interp(u, self.g, self.Q[:, i]) for i in (0, 1)], 1); e = 0.004; a, b = (np.stack([np.interp(np.mod(u + d, self.long), self.g, self.Q[:, i]) for i in (0, 1)], 1) for d in (-e, e))
        t = b - a; t /= np.linalg.norm(t, axis=1, keepdims=True); o = np.stack([-t[:, 1], t[:, 0]], 1); o *= np.sign((o * p).sum(1, keepdims=True)); p = p + o * l[:, None]
        return self.c + self.s * p[:, :1] + self.f * p[:, 1:] + self.n * v[:, None]

    def strip(self, b, name, u0, u1, lift, bone, seed=0, colour=CLOTH, torn=0.004, thick=0.012):
        """A length of the strap, its edges a little worn."""
        rs = np.random.RandomState(seed); n = max(int((u1 - u0) / 0.02), 3); U = np.linspace(u0, u1, n + 1); w = self.w / 2
        O = [(u, w - rs.rand() * torn) for u in U] + [(u, -w + rs.rand() * torn) for u in U[::-1]]
        V, F = cutout(self.at, O, lift, thick, 0.024); b.add(name, (V, F), None, bone, tint=cloth(V, seed), fuse=False, surface="cloth")


def cloth(V, seed=0):
    m = 0.5 + 0.5 * np.sin(V[:, 0] * 60 + V[:, 2] * 47 + V[:, 1] * 38 + seed * 1.7); m = (m ** 3 * 0.35)[:, None]
    return srgb(CLOTH) * (1 - m) + srgb(CLOTH2) * m


SIGNS = [[[(-0.6, 1), (-0.6, -1)], [(-0.6, 1), (0.6, 0.2), (-0.6, -0.4)]], [[(-0.6, 1), (0.6, -1)], [(0.6, 1), (0.0, 0.0)]], [[(-0.7, -1), (0, 1), (0.7, -1)]], [[(-0.6, -1), (-0.6, 1), (0.6, -1), (0.6, 1)]],
         [[(-0.6, 0.6), (0.6, 0.6)], [(-0.6, -0.2), (0.6, -0.2)]], [[(0.6, 1), (-0.6, 0.3), (0.6, -0.3), (-0.6, -1)]], [[(0, 1), (0, -1)], [(-0.6, 0.4), (0.6, 0.9)]]]


def signs(b, name, at, places, size, lift, bone, turn=False):
    """Written signs, a few and bold, each a short dark stroke or two on the cloth."""
    for i, (u, v, j) in enumerate(places):
        for q, S in enumerate(SIGNS[j % len(SIGNS)]):
            O = trace([((u + y * size, v - x * size) if turn else (u + x * size, v + y * size)) for x, y in S], size * 0.21)
            b.add(f"{name}{i}_{q}", cutout(at, O, lift, 0.005, 0.03), RUNE, bone, fuse=False, surface="cloth")


# ==== the trunk ============================================================================================================
def add_trunk(b):
    """Its dark frame, and the stones hung on it; gives every breast stone's faces as one tree."""
    b.add("core", ell((0, 0.01, 0.66), (0.135, 0.11, 0.12), deform=boxy(2.6)), DARK, "body")
    b.add("abdomen", ell((0, 0.004, 0.53), (0.118, 0.098, 0.105), deform=boxy(2.5)), GREY[0], "body")
    b.add("pelvis", ell((0, 0.005, 0.41), (0.11, 0.085, 0.06), deform=boxy(2.6)), DARK, "body")
    b.add("throat", tube([(0, 0.0, 0.72), (0, -0.012, 0.8)], [0.07, 0.06]), VOID, "head")
    S = []
    def st(name, shape, tones, seed, bone="body", keep=True):
        b.stone(name, shape, TONES(tones), bone, seed, wild=0.03)
        if keep:
            S.append(shape)
    for s in (1, -1):
        q = "R" if s > 0 else "L"; m = lambda P: hull([(x * s, y, z) for x, y, z in P], merge=5)
        # a slab of the breast: broad above, cut to a corner below
        st(f"pec{q}", m([(0.006, -0.12, 0.70), (0.05, -0.142, 0.725), (0.15, -0.105, 0.735), (0.168, -0.06, 0.70), (0.165, -0.07, 0.625), (0.105, -0.122, 0.59), (0.03, -0.142, 0.605), (0.006, -0.13, 0.63), (0.01, -0.02, 0.72), (0.15, 0.0, 0.73), (0.16, 0.0, 0.62), (0.01, -0.02, 0.60), (0.06, -0.15, 0.69), (0.115, -0.138, 0.69), (0.105, -0.142, 0.635), (0.045, -0.152, 0.64)]), GREEN, 1 if s > 0 else 2)
        st(f"scap{q}", m([(0.008, 0.115, 0.735), (0.13, 0.095, 0.74), (0.165, 0.05, 0.70), (0.155, 0.06, 0.62), (0.09, 0.115, 0.575), (0.008, 0.125, 0.56), (0.008, 0.145, 0.70), (0.09, 0.138, 0.70), (0.08, 0.138, 0.61), (0.008, 0.0, 0.73), (0.14, 0.0, 0.73), (0.14, 0.0, 0.6), (0.008, 0.0, 0.57)]), GREEN, 3 if s > 0 else 4)
        # the gorget, two leaning slabs either side of the chin
        st(f"gorget{q}", m([(0.034, -0.142, 0.735), (0.045, -0.128, 0.785), (0.105, -0.085, 0.815), (0.125, -0.05, 0.80), (0.128, -0.07, 0.735), (0.075, -0.13, 0.715), (0.05, -0.095, 0.78), (0.105, -0.045, 0.81), (0.05, -0.07, 0.72), (0.12, -0.03, 0.73)]), GREEN, 5 if s > 0 else 6, keep=False)
        st(f"trap{q}", m([(0.003, 0.118, 0.72), (0.003, 0.1, 0.825), (0.07, 0.082, 0.828), (0.115, 0.045, 0.82), (0.13, 0.0, 0.8), (0.14, 0.02, 0.73), (0.07, 0.122, 0.72), (0.003, 0.045, 0.82), (0.1, -0.01, 0.8), (0.003, 0.04, 0.73)]), GREEN2, 7 if s > 0 else 8, keep=False)
        # the hip's brown girdle, high at the side, falling to the front
        st(f"hip{q}", m([(0.0, -0.112, 0.475), (0.05, -0.112, 0.47), (0.12, -0.075, 0.487), (0.145, -0.02, 0.487), (0.145, -0.02, 0.445), (0.12, -0.075, 0.44), (0.05, -0.108, 0.40), (0.0, -0.108, 0.385), (0.0, -0.05, 0.475), (0.12, 0.04, 0.487), (0.12, 0.04, 0.445), (0.0, -0.05, 0.38)]), BROWN, 9 if s > 0 else 10, keep=False)
        st(f"seat{q}", m([(0.0, 0.112, 0.485), (0.1, 0.09, 0.487), (0.146, 0.02, 0.487), (0.146, 0.0, 0.45), (0.12, 0.09, 0.437), (0.0, 0.116, 0.43), (0, 0.02, 0.48), (0.1, -0.01, 0.48), (0, 0.02, 0.43)]), BROWN, 11 if s > 0 else 12, keep=False)
        # rocks of the flank
        st(f"flank{q}", block((0.105 * s, -0.045, 0.545), (0.032, 0.05, 0.045), (0, 8 * s, -28 * s), 13 + s), GREY, 14 + s)
        st(f"loin{q}", block((0.09 * s, 0.065, 0.525), (0.045, 0.04, 0.045), (0, 0, 30 * s), 17 + s), GREY2, 18 + s, keep=False)
    st("cod", hull([(-0.03, -0.128, 0.44), (0.03, -0.128, 0.44), (0.038, -0.12, 0.41), (0.03, -0.125, 0.335), (-0.03, -0.125, 0.335), (-0.038, -0.12, 0.41), (0.02, -0.142, 0.425), (-0.02, -0.142, 0.425), (0.022, -0.142, 0.35), (-0.022, -0.142, 0.35), (-0.03, -0.05, 0.43), (0.03, -0.05, 0.43), (-0.02, -0.05, 0.34), (0.02, -0.05, 0.34)]), GREEN, 20, keep=False)
    st("rear", hull([(-0.075, 0.125, 0.445), (0.075, 0.125, 0.445), (0.095, 0.115, 0.415), (0.045, 0.12, 0.35), (-0.045, 0.12, 0.35), (-0.095, 0.115, 0.415), (0.06, 0.137, 0.43), (-0.06, 0.137, 0.43), (0.035, 0.135, 0.365), (-0.035, 0.135, 0.365), (0.06, 0.05, 0.44), (-0.06, 0.05, 0.44), (0.03, 0.05, 0.36), (-0.03, 0.05, 0.36)]), GREEN, 21, keep=False)
    V, F = [], []
    for v, f in S:
        F += [[i + len(V) for i in q] for q in f]; V += np.asarray(v).tolist()
    # the taut strap also goes round the belly
    v, f = ell((0, 0.004, 0.53), (0.118, 0.098, 0.105), deform=boxy(2.5), sub=3); F += [[i + len(V) for i in q] for q in f]; V += v.tolist()
    return BVHTree.FromPolygons(V, F)


def add_cracks(b, belly):
    """The yellow light under its breast: a molten heart and the seams that run from it."""
    at = seen(belly, (0, -0.1, 0.53), (0, -1, 0)); g = dict(fuse=False, glow=GLOW, surface="shell")
    b.add("heart", cutout(at, [(-0.034, 0.066), (0.034, 0.066), (0.036, 0.035), (0.02, 0.016), (0.0, 0.01), (-0.022, 0.018), (-0.038, 0.036)], 0.0035, 0.008, 0.02), HOT, "body", fuse=False, glow=HOT, surface="shell")
    for i, (P, w) in enumerate((([(0.0, 0.02), (0.0, -0.012)], 0.0062), ([(0.0, -0.012), (-0.028, -0.024), (-0.03, -0.052)], 0.0046), ([(0.0, -0.012), (0.03, -0.022), (0.034, -0.05)], 0.0046), ([(-0.028, -0.024), (-0.06, -0.006), (-0.074, -0.02)], 0.004), ([(0.03, -0.022), (0.058, -0.004), (0.076, -0.018)], 0.004), ([(-0.03, 0.03), (-0.06, 0.022), (-0.06, -0.006)], 0.0044), ([(0.032, 0.03), (0.058, 0.026), (0.058, -0.004)], 0.0044), ([(0.034, -0.05), (0.05, -0.058)], 0.0034), ([(-0.03, -0.052), (-0.046, -0.06)], 0.0034))):
        b.add(f"seam{i}", cutout(at, trace(P, w), 0.003, 0.007, 0.02), GLOW, "body", **g)


def add_seals(b, tree):
    """The first seal: two strips of written cloth crossed over the breast and the back."""
    c = (0, 0.0, 0.625)
    for i, (n, lift) in enumerate((((-0.52, 0, 1), 0.0065), ((0.52, 0, 1), 0.0125))):
        B = Belt(tree, c, n, 0.047); B.strip(b, f"seal{i}", 0, B.long - 0.0015, lift, "body", seed=i + 2)
        L = B.long; P = [(-0.155 + 0.031 * j if i else 0.155 - 0.031 * j, 0, 3 * j + i) for j in range(11) if not (i == 0 and 4 <= j <= 6)]
        signs(b, f"sign{i}", B.at, P, 0.0098, lift + 0.0022, "body")
        signs(b, f"back{i}", B.at, [(L / 2 - 0.12 + 0.04 * j, 0, 2 * j + i) for j in range(7) if not (i == 0 and j == 3)], 0.0105, lift + 0.0022, "body")


# ==== the head =============================================================================================================
HD = np.array([0, -0.022, 0.0])


def add_head(b):
    b.add("skull", ell((0, -0.012, 0.832), (0.076, 0.076, 0.068), deform=boxy(2.8)), VOID, "head")
    st = lambda n, P, t, s: b.stone(n, hull([np.array(p) + HD for p in P], merge=5), TONES(t), "head", s, wild=0.03)
    A = np.arange(12) / 12 * 2 * math.pi
    st("dome", [(r * math.cos(a), r * math.sin(a) + 0.01, z) for r, z in ((0.09, 0.852), (0.0905, 0.875), (0.079, 0.907), (0.05, 0.93), (0.018, 0.938)) for a in A], GREEN, 30)
    st("nape", [(x, y, z) for x, y in ((-0.075, 0.06), (0.075, 0.06), (0.06, 0.09), (-0.06, 0.09), (-0.085, 0.0), (0.085, 0.0)) for z in (0.77, 0.86)], GREEN2, 31)
    # the visor's brow, a lip over the eyes; a cheek plate each side, the guard before the mouth
    st("brow", [(-0.082, -0.05, 0.872), (0.082, -0.05, 0.872), (0.055, -0.09, 0.872), (-0.055, -0.09, 0.872), (-0.08, -0.05, 0.853), (0.08, -0.05, 0.853), (0.045, -0.094, 0.847), (-0.045, -0.094, 0.847), (0.05, -0.03, 0.87), (-0.05, -0.03, 0.87)], GREEN, 32)
    for s in (1, -1):
        st(f"jowl{s}", [(x * s, y, z) for x, y, z in ((0.05, -0.085, 0.812), (0.086, -0.045, 0.825), (0.088, 0.0, 0.84), (0.086, 0.0, 0.765), (0.08, -0.05, 0.755), (0.046, -0.085, 0.755), (0.05, -0.05, 0.81), (0.07, 0.0, 0.76))], TEAL, 33 + s)
    st("guard", [(-0.022, -0.1, 0.812), (0.022, -0.1, 0.812), (0.032, -0.105, 0.765), (0.028, -0.095, 0.735), (-0.028, -0.095, 0.735), (-0.032, -0.105, 0.765), (-0.018, -0.07, 0.81), (0.018, -0.07, 0.81), (0.02, -0.06, 0.74), (-0.02, -0.06, 0.74)], TEAL, 36)


def add_crown(b):
    """The second seal: a band round its brow, its upper edge torn, one end standing over the forehead, two let down past
    the cheeks to the shoulders."""
    R, z0 = 0.0955, 0.884
    def at(u, v, l):
        u, v, l = np.broadcast_arrays(*(np.asarray(q, float).ravel() for q in (u, v, l))); a = u / R; r = R + l + 0.12 * np.maximum(v, 0)
        return np.stack([r * np.sin(a), HD[1] + 0.008 - r * np.cos(a), z0 + v + 0.006 * np.cos(a) + 0.004 * np.sin(a)], -1)
    full = math.pi * R - 0.0008; rs = np.random.RandomState(4)
    top = [(u, 0.0245 + rs.uniform(-0.003, 0.006)) for u in np.linspace(full, -full, 30)]
    for i, d in ((4, 0.018), (5, 0.021), (6, -0.006), (12, -0.008), (16, 0.004), (22, 0.012), (23, 0.017), (24, 0.013), (29, 0.0), (0, 0.0), (1, 0.014), (2, 0.017)):
        top[i] = (top[i][0], 0.0245 + d)
    O = [(u, -0.0245 + rs.uniform(-0.002, 0.002)) for u in np.linspace(-full, full, 30)] + top
    V, F = cutout(at, O, 0.006, 0.011, 0.02); b.add("crown", (V, F), None, "head", tint=cloth(V, 5), fuse=False, surface="cloth")
    signs(b, "crownsign", at, [(0.036, 0, 2), (0.07, 0, 0), (0.104, 0.0, 5), (0.142, 0, 3), (-0.062, 0, 1), (-0.1, 0, 4), (-0.14, 0, 5), (0.19, 0, 6), (0.235, 0, 2), (-0.19, 0, 0), (-0.235, 0, 3)], 0.0118, 0.0084, "head")
    # the standing end
    O = [(-0.034, -0.031), (0.01, -0.033), (0.011, 0.03), (0.009, 0.074), (0.004, 0.066), (-0.002, 0.086), (-0.011, 0.074), (-0.018, 0.096), (-0.031, 0.08), (-0.035, 0.03)]
    V, F = cutout(at, O, 0.0165, 0.012, 0.02); b.add("spire", (V, F), None, "head", tint=cloth(V, 9), fuse=False, surface="cloth")
    signs(b, "spiresign", at, [(-0.012, 0.055, 5), (-0.012, 0.022, 4), (-0.012, -0.012, 3)], 0.0125, 0.019, "head")
    # a fold turned over at the side
    V, F = cutout(at, [(0.062, 0.03), (0.105, 0.035), (0.107, 0.008), (0.094, 0.012), (0.086, -0.006), (0.072, 0.004)], 0.014, 0.01, 0.02); b.add("fold", (V, F), None, "head", tint=cloth(V, 12) * 0.86, fuse=False, surface="cloth")
    # the two ends let down
    for s in (1, -1):
        P = spline([(0.08 * s, -0.05, 0.868), (0.092 * s, -0.058, 0.825), (0.107 * s, -0.09, 0.775), (0.118 * s, -0.128, 0.728), (0.116 * s, -0.152, 0.668)], n=25)
        T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); f = unit(0.55 * s, -0.8, 0.25); N = f - T * (T @ f)[:, None]; N /= np.linalg.norm(N, axis=1, keepdims=True); X = np.cross(N, T); X *= np.sign(X[12, 0]); g = np.linspace(0, 1, 25)
        def fall(u, v, l, P=P, N=N, X=X, g=g):
            u, v, l = np.broadcast_arrays(*(np.asarray(q, float).ravel() for q in (u, v, l))); I = lambda A: np.stack([np.interp(v, g, A[:, i]) for i in range(3)], 1)
            return I(P) + I(X) * (u + 0.004 * np.sin(v * 9))[:, None] + I(N) * l[:, None]
        w = 0.02; O = [(-w * 0.8, 0), (w * 0.8, 0), (w, 0.3), (w, 0.62), (w * 1.05, 0.93), (w * 0.4, 0.9), (w * 0.15, 1.0), (-w * 0.35, 0.93), (-w * 0.7, 0.97), (-w * 1.05, 0.86), (-w, 0.5)]
        V, F = cutout(fall, O, 0.006, 0.011, 0.12); b.add(f"end{s}", (V, F), None, "body" if False else "head", tint=cloth(V, 14 + s), fuse=False, surface="cloth")
        for i, v in enumerate((0.36, 0.52, 0.68, 0.82)):
            for q, S in enumerate(SIGNS[(i * 2 + (s > 0)) % 7]):
                Q = trace([(x * 0.0098, v - y * 0.0098 / 0.24) for x, y in S], 0.0021) if False else np.array(trace([(x * 0.0098, -y * 0.0098) for x, y in S], 0.0021)) * (1, 1 / 0.24) + (0, v)
                b.add(f"endsign{s}{i}{q}", cutout(fall, Q, 0.0082, 0.005, 0.12), RUNE, "head", fuse=False, surface="cloth")


# ==== the shoulders, arms and legs =========================================================================================
def gold(b, name, tree, c, d, P, bone, half=0.0045, up=(0, 0, 1.0), colour=GOLD):
    b.add(name, cutout(seen(tree, c, d, up), trace(P, half), 0.0025, 0.007, 0.03), colour, bone, fuse=False, surface="metal")


def add_chips(b, tree):
    """A few old cracks in the stone of its breast."""
    for i, (y, d, P, w) in enumerate(((-0.1, -1, [(0.072, 0.712), (0.082, 0.694), (0.074, 0.68), (0.088, 0.662)], 0.0021), (-0.1, -1, [(-0.118, 0.69), (-0.106, 0.672), (-0.114, 0.655)], 0.0021), (0.1, 1, [(0.05, 0.71), (0.06, 0.69), (0.048, 0.672)], 0.0021), (0.1, 1, [(-0.085, 0.615), (-0.07, 0.6), (-0.076, 0.585)], 0.0021))):
        b.add(f"chip{i}", cutout(seen(tree, (0, y, 0), (0, d, 0)), trace([(-x * d, z) for x, z in P], w), 0.0012, 0.004, 0.03), "#3E4232", "body", fuse=False, surface="shell")


def add_shoulders(b):
    for s in (1, -1):
        q = "R" if s > 0 else "L"; m = lambda P: hull([(x * s, y, z) for x, y, z in P], merge=5); bd = "body"
        b.stone(f"lame{q}", m([(0.2, -0.125, 0.70), (0.29, -0.115, 0.715), (0.355, -0.07, 0.68), (0.372, -0.07, 0.615), (0.33, -0.112, 0.598), (0.25, -0.12, 0.60), (0.2, 0.125, 0.70), (0.29, 0.115, 0.715), (0.355, 0.07, 0.68), (0.372, 0.07, 0.615), (0.33, 0.112, 0.598), (0.25, 0.12, 0.60)]), TONES(GREEN2), bd, 41 + s, wild=0.03)
        T = b.stone(f"guard{q}", m([(0.165, -0.13, 0.70), (0.17, -0.12, 0.80), (0.2, -0.085, 0.845), (0.27, -0.09, 0.832), (0.335, -0.09, 0.79), (0.372, -0.09, 0.71), (0.36, -0.115, 0.685), (0.25, -0.145, 0.672), (0.2, -0.145, 0.69), (0.29, -0.14, 0.77), (0.2, -0.143, 0.78),
                                           (0.165, 0.13, 0.70), (0.17, 0.12, 0.80), (0.2, 0.085, 0.845), (0.27, 0.09, 0.832), (0.335, 0.09, 0.79), (0.372, 0.09, 0.71), (0.36, 0.115, 0.685), (0.25, 0.145, 0.672), (0.2, 0.145, 0.69), (0.29, 0.14, 0.77), (0.2, 0.143, 0.78)]), TONES(GREEN), bd, 43 + s, wild=0.03)
        b.stone(f"fin{q}", m([(0.125, -0.09, 0.73), (0.122, -0.10, 0.84), (0.128, -0.06, 0.888), (0.128, 0.06, 0.888), (0.122, 0.10, 0.84), (0.125, 0.09, 0.73), (0.178, -0.105, 0.72), (0.178, -0.115, 0.845), (0.166, -0.065, 0.893), (0.166, 0.065, 0.893), (0.178, 0.115, 0.845), (0.178, 0.105, 0.72)]), TONES(("#878A72", "#A3A68F", "#5C5F4C")), bd, 45 + s, wild=0.03)
        for w, d in (("f", unit(0.35 * s, -0.9, 0.25)), ("b", unit(0.35 * s, 0.9, 0.25))):
            c = np.array([0.268 * s, -0.12 if w == "f" else 0.12, 0.745]); f = 1 if (w == "f") == (s > 0) else -1          # f: which way is outward on what is seen
            gold(b, f"inlay{q}{w}", T, c, d, [(x * f, z) for x, z in ((0.072, 0.046), (0.026, 0.0), (-0.006, 0.014), (-0.028, 0.036))], bd)
            gold(b, f"inlay{q}{w}2", T, c, d, [(x * f, z) for x, z in ((-0.018, -0.012), (0.002, -0.03), (-0.002, -0.052), (-0.048, -0.04))], bd)


def finger(b, name, P, r, bone, tones, seed, s):
    """A finger of blocks, one to a joint."""
    for i, (a, c) in enumerate(zip(P, P[1:])):
        a, c = np.array(a, float), np.array(c, float); L = np.linalg.norm(c - a); g = r * (1 - 0.06 * i); d = (c - a) / L
        b.stone(f"{name}{i}", drum(a, d, [(g * 0.86, -0.004), (g * 1.04, L * 0.2), (g * 1.04, L * 0.72), (g * 0.8, L * 0.97)], n=6, turn=30), TONES(tones[min(i, len(tones) - 1)]), bone, seed + i, wild=0.03)


def add_arms(b):
    for s in (1, -1):
        q = "R" if s > 0 else "L"; a = f"arm{q}"; m = np.array([s, 1, 1.0]); o = 0 if s > 0 else 30
        st = lambda n, sh, t, k: b.stone(f"{n}{q}", sh, TONES(t), a, k + o, wild=0.03)
        st("upper", drum((0.222 * s, 0.0, 0.525), (0.12 * s, 0.0, -1) if False else (-0.12 * s, 0, 1), [(0.052, 0), (0.062, 0.02), (0.066, 0.075), (0.06, 0.13)], n=9), BROWN, 50)
        st("elbow", drum((0.24 * s, -0.004, 0.50), (0, 0, 1), [(0.042, -0.03), (0.05, 0.0), (0.045, 0.045)], n=8), GREY2, 51)
        c = np.array([0.262 * s, -0.022, 0.0]); ax = (0.06 * s, -0.12, -1.0)
        T = st("cuff", drum(c + (0, 0.008, 0.522), ax, [(0.08, 0), (0.096, 0.014), (0.099, 0.05), (0.097, 0.074)], n=11), GREEN, 52)
        st("ring", drum(c + (0, 0.0, 0.452), ax, [(0.0925, 0), (0.0925, 0.02)], n=22), ("#B08A3C", "#CDA653", "#7A5E2A"), 53)
        st("band", drum(c + (0.0025 * s, -0.004, 0.436), ax, [(0.094, 0), (0.104, 0.014), (0.105, 0.062), (0.095, 0.078)], n=11), GREY, 54)
        # the fin that stands up out of the cuff's outer side
        st("crest", hull([np.array(p) * m for p in ((0.31, -0.07, 0.455), (0.31, 0.05, 0.455), (0.366, -0.05, 0.47), (0.366, 0.035, 0.47), (0.374, -0.045, 0.545), (0.374, 0.03, 0.545), (0.36, -0.03, 0.612), (0.36, 0.015, 0.612), (0.33, -0.035, 0.618), (0.33, 0.02, 0.618), (0.32, -0.06, 0.53), (0.32, 0.045, 0.53))], merge=5), GREEN, 55)
        # the hand: a wrist, its broad back of green stone, blocks for fingers
        st("wrist", drum((0.268 * s, -0.045, 0.372), (0.05 * s, -0.1, -1), [(0.052, 0), (0.055, 0.05)], n=8), BROWN2, 56)
        H = st("back", hull([np.array(p) * m for p in ((0.29, -0.1, 0.335), (0.29, 0.02, 0.338), (0.318, -0.085, 0.33), (0.318, 0.008, 0.333), (0.336, -0.095, 0.26), (0.336, 0.02, 0.262), (0.31, -0.11, 0.235), (0.31, 0.034, 0.237), (0.275, -0.1, 0.24), (0.275, 0.025, 0.24), (0.27, -0.09, 0.33), (0.27, 0.01, 0.33))], merge=5), GREEN, 57)
        st("palm", hull([np.array(p) * m for p in ((0.24, -0.09, 0.33), (0.24, 0.01, 0.33), (0.3, -0.09, 0.33), (0.3, 0.01, 0.33), (0.235, -0.1, 0.25), (0.235, 0.02, 0.25), (0.3, -0.1, 0.24), (0.3, 0.025, 0.24))], merge=5), BROWN2, 58)
        gold(b, f"handmark{q}", H, np.array([0.33 * s, -0.038, 0.297]), (s, 0, 0.35), [(-0.032, 0.026), (-0.032, -0.008), (-0.016, -0.024), (0.016, -0.024), (0.032, -0.008), (0.032, 0.026)], a, half=0.005)
        for i, y in enumerate((-0.094, -0.057, -0.02, 0.015)):
            L = (0.95, 1.05, 1.0, 0.88)[i]
            finger(b, f"finger{q}{i}", [np.array(p) * m for p in ((0.313, y, 0.25), (0.316, y - 0.003, 0.25 - 0.044 * L), (0.299, y - 0.005, 0.25 - 0.085 * L), (0.27, y - 0.005, 0.25 - 0.107 * L))], 0.0215, a, (GREEN, BROWN2, BROWN2), 60 + i * 3 + o, s)
        finger(b, f"thumb{q}", [np.array(p) * m for p in ((0.255, -0.095, 0.3), (0.232, -0.13, 0.268), (0.228, -0.138, 0.225), (0.236, -0.13, 0.19))], 0.0235, a, (GREEN, BROWN2, BROWN2), 74 + o, s)


def add_legs(b):
    for s in (1, -1):
        q = "R" if s > 0 else "L"; g = f"leg{q}"; o = 0 if s > 0 else 30; X = 0.132
        st = lambda n, P, t, k: b.stone(f"{n}{q}", P if isinstance(P, tuple) else hull([(x * s, y, z) for x, y, z in P], merge=5), TONES(t), g, k + o, wild=0.03)
        st("thigh", [(0.042, -0.07, 0.41), (0.075, -0.09, 0.425), (0.14, -0.075, 0.43), (0.168, -0.02, 0.42), (0.172, -0.03, 0.34), (0.16, -0.065, 0.285), (0.105, -0.095, 0.275), (0.06, -0.075, 0.29), (0.048, -0.07, 0.35), (0.11, -0.107, 0.36), (0.05, 0.07, 0.41), (0.14, 0.075, 0.42), (0.165, 0.03, 0.34), (0.15, 0.06, 0.285), (0.07, 0.06, 0.29), (0.1, 0.09, 0.36)], GREEN, 80)
        st("shank", drum((0.125 * s, 0.002, 0.33), (0.0, 0, -1), [(0.045, 0), (0.05, 0.05), (0.05, 0.12)], n=8), BROWN2, 81)
        K = st("knee", [(0.1, -0.085, 0.305), (0.142, -0.085, 0.305), (0.156, -0.09, 0.225), (0.088, -0.09, 0.225), (0.106, -0.112, 0.292), (0.138, -0.112, 0.292), (0.15, -0.12, 0.225), (0.094, -0.12, 0.225), (0.1, -0.03, 0.29), (0.14, -0.03, 0.29), (0.09, -0.03, 0.22), (0.15, -0.03, 0.22)], BROWN, 82)
        gold(b, f"kneemark{q}", K, np.array([0.122 * s, -0.115, 0.255]), (0, -1, 0.15), [(-0.018, -0.026), (-0.014, 0.022), (0.014, 0.022), (0.018, -0.026)], g, half=0.0036)
        # the boot: its collar, its flaring shaft, the arch and the capped toe
        st("collar", drum((X * s, -0.006, 0.243), (0, 0, -1), [(0.08, 0), (0.093, 0.012), (0.093, 0.032), (0.081, 0.044)], n=10, turn=18), GREEN, 83)
        st("shaft", [(X + math.cos(a) * r, -0.004 + math.sin(a) * r * f, z) for r, f, z in ((0.074, 1.0, 0.205), (0.084, 1.02, 0.12), (0.094, 1.1, 0.045), (0.094, 1.1, 0.004)) for a in np.arange(12) / 12 * 2 * math.pi], GREEN2, 84)
        st("heel", [(X + x, y, z) for x, y, z in ((-0.085, 0.03, 0.055), (0.085, 0.03, 0.055), (0.06, 0.113, 0.05), (-0.06, 0.113, 0.05), (-0.09, 0.02, 0.001), (0.09, 0.02, 0.001), (0.065, 0.123, 0.001), (-0.065, 0.123, 0.001))], GREY2, 85)
        st("toe2", [(X + x, y, z) for x, y, z in ((-0.078, -0.06, 0.075), (0.078, -0.06, 0.075), (0.05, -0.125, 0.068), (-0.05, -0.125, 0.068), (-0.088, -0.06, 0.001), (0.088, -0.06, 0.001), (0.066, -0.145, 0.001), (-0.066, -0.145, 0.001), (0.06, 0.0, 0.08), (-0.06, 0.0, 0.08))], GREY2, 86)
        st("toe", [(X + x, y, z) for x, y, z in ((-0.045, -0.105, 0.075), (0.045, -0.105, 0.075), (0.036, -0.158, 0.05), (-0.036, -0.158, 0.05), (-0.058, -0.11, 0.0), (0.058, -0.11, 0.0), (0.045, -0.182, 0.0), (-0.045, -0.182, 0.0), (0.042, -0.176, 0.022), (-0.042, -0.176, 0.022), (-0.058, -0.11, 0.05), (0.058, -0.11, 0.05))], GREEN, 87)
        for w in (1, -1):                                              # the arch comes down either side of the toe from one bar
            st(f"arch{w}", [(X + x * w, y, z) for x, y, z in ((-0.004, -0.09, 0.125), (0.02, -0.092, 0.125), (0.088, -0.066, 0.05), (0.098, -0.05, 0.001), (0.07, -0.085, 0.001), (0.056, -0.104, 0.05), (-0.004, -0.113, 0.088), (-0.004, -0.114, 0.125), (0.018, -0.114, 0.125), (0.075, -0.092, 0.06))], BROWN, 88 + w)
        st("bar", [(X + x, y, z) for x, y, z in ((-0.018, -0.085, 0.205), (0.018, -0.085, 0.205), (0.018, -0.1, 0.2), (-0.018, -0.1, 0.2), (0.021, -0.115, 0.1), (-0.021, -0.115, 0.1), (0.021, -0.08, 0.1), (-0.021, -0.08, 0.1))], BROWN, 91)
        # the rocket at its outer side: a stone ring, a bronze throat, an ember in it
        c, d = np.array([(X + 0.078) * s, 0.03, 0.105]), np.array([s, 0.12, 0.0])
        V, F = lathe(c, d, [(0, -0.01), (0.05, -0.01), (0.05, 0.022), (0.046, 0.03), (0.035, 0.03), (0.032, 0.012), (0, 0.012)], seg=16); r = np.linalg.norm(np.cross(V - c, unit(*d)), axis=1)
        b.add(f"rocket{q}", outward((V, F)), None, g, tint=np.where((r > 0.034)[:, None], srgb(GREY[1]), srgb(DARK)), fuse=False, surface="shell")
        b.add(f"throat{q}", outward(lathe(c + unit(*d) * 0.01, d, [(0, 0), (0.0275, 0), (0.0275, 0.008), (0.019, 0.012), (0, 0.012)], seg=14)), "#A06A30", g, fuse=False, surface="metal")
        b.add(f"ember{q}", outward(lathe(c + unit(*d) * 0.019, d, [(0, 0), (0.0145, 0), (0.0145, 0.005), (0, 0.007)], seg=12)), GLOW, g, fuse=False, glow=GLOW)


# ==== the eyes =============================================================================================================
OPEN = [(-1.0, -0.55), (-0.85, 0.12), (0.2, 0.62), (1.0, 0.9), (0.95, -0.1), (0.5, -0.8), (-0.5, -0.95)]
FIERCE = [(-1.0, -0.75), (-0.85, -0.35), (1.05, 0.85), (0.95, -0.15), (0.45, -0.85), (-0.5, -1.0)]


def lay_eyes(b, state):
    """Two lit panes in the dark of the visor; shut they are bars of the same light."""
    for s in (1, -1):
        c = HD + np.array([0.0365 * s, -0.0815, 0.829]); n = unit(0.3 * s, -1, 0.05); x = unit(*np.cross((0, 0, 1.0), n)) * s; y = np.array([0, 0, 1.0]); W, H = 0.0245, 0.0175
        def pane(name, O, sc, depth, colour, glow=None):
            P = [c + x * u * W * sc + y * v * H * sc + n * e for u, v in O for e in (depth, depth + 0.004)]; b.add(f"{name}{s}", hull(P, merge=1), colour, "head", fuse=False, glow=glow)
        def line(name, P, r=0.0033):
            b.add(f"{name}{s}", outward(tube([c + x * u * W + y * v * H + n * 0.0105 for u, v in P], [r] * len(P), seg=7, per=4)), GLOW, "head", fuse=False, glow=GLOW)
        if state in ("Open", "Fierce"):
            O = OPEN if state == "Open" else FIERCE
            pane("halo", O, 1.3, 0.001, "#6E6420"); pane("eye", O, 1.0, 0.0055, "#F2D92C", "#F2D92C"); pane("heart", [(u * 0.55, v * 0.55 - 0.05) for u, v in O], 1.0, 0.0085, HOT, HOT)
        elif state == "Shut":
            line("shut", [(-0.9, 0.05), (0, -0.3), (0.9, 0.05)])
        elif state == "Smile":
            line("smile", [(-0.9, -0.35), (0, 0.4), (0.9, -0.35)])
        else:
            line("sq", [(0.9, 0.65), (-0.8, 0.0), (0.9, -0.65)], 0.003)


def colossurk(src, out):
    k = Kit(src, coat="shell"); b = Golem(k)
    tree = add_trunk(b); belly = b.skin(0.0085); add_cracks(b, belly); add_seals(b, tree); add_chips(b, tree)
    add_head(b); add_crown(b); add_shoulders(b); add_arms(b); add_legs(b)
    # it stands wide: the arms flare out below the shoulder, the boots are set apart
    for p in k.parts:
        s = 1 if p["bone"].endswith("R") else -1
        if p["bone"].startswith("arm"):
            p["V"][:, 0] += s * 0.042 * np.clip((0.64 - p["V"][:, 2]) / 0.2, 0, 1)
        elif p["bone"].startswith("leg"):
            p["V"][:, 0] += s * 0.026 * np.clip((0.42 - p["V"][:, 2]) / 0.2, 0, 1)
    b.build(voxel=0.0095, smooth=4, band=0.005, wband=0.05)
    states(b, lambda state: lay_eyes(b, state))
    k.export(out)


if __name__ == "__main__":
    colossurk(*args())
