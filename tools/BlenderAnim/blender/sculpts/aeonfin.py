# Aeonfin (No. 2369 of our own, grown from Relicanth) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/aeonfin.py -- <the export's Aeonfin.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2369-Aeonfin.jpg) and its three views: Relicanth come up onto the land:
# the bony plate that was its head is a helm of stone now, angular plates with dark seams between them that step back in
# rows from the snout, a heavy one over a half-shut eye, the greatest on the cheek, the gill and the jaw, and a thin-lipped
# slit of a red mouth a little open; pointed scutes of the same stone lapped down its back; its lobed fins grown into four
# short thick limbs that end in webbed, splayed hands; brown scales in broken rows over slate skin; and on each flank, where
# Relicanth's red mark was, an ammonite's coil, the mark of its age. Its torn fins stand on its back, over its tail and
# round the tail's lobe as the old fish's did.
# The joints: body (0, 0, 0.305), tail (0, 0.22, 0.305), fins (+-0.084, -0.066, 0.242), hind fins (+-0.073, 0.132, 0.221): the
# limbs hang on the fins. Places are in the sheet's side view, in its pixels (PX: 1.3 mm each).
# Importable: loft (a solid through elliptical sections), plate (an angular plate of armour with a lit upper edge let down on
# any surface), Round, Globe and Facet (places round a body's long axis, round a head's middle, and on the flat that a few
# points of the skin lie nearest, for plate and cutout), fan (a torn webbed fin or hand over its rays).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, volume, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
steady, lay_eyes, cutout = sibling("tripluma").steady, sibling("pincerex").lay_eyes, sibling("totemsight").cutout

STONE, STONE2, EDGE, CRACK, SOCKET = "#787365", "#858071", "#A8A28E", "#3F3A32", "#68645A"               # the plates, their lit edge, the seams and the skin round the eye
BROWN, BROWN2, BROWN_EDGE, SLATE = "#796A57", "#887863", "#9B8B74", "#394A4E"
FIN, FIN2, FIN3, HAND, WEB, WEB2, COIL = "#4F4C41", "#706B5A", "#847E6B", "#7B6D59", "#897B65", "#978974", "#C3AE86"
RED, RED2, MAW, INK, EYE_ = "#8A3420", "#A04428", "#561E15", "#1E1A17", "#E9DFBC"


def Y(x):
    return (x - 676) * 0.0013


def Zz(y):
    return (582 - y) * 0.0013


# ==== pieces ===================================================================================================================
def loft(rows, seg=24, per=4, n=2.3):
    """A solid through sections across y: (y, middle height, half width, half height) each, the ends rounded shut."""
    M = np.array(rows, float); k = len(M); t = np.linspace(0, k - 1, (k - 1) * per + 1); ext = np.vstack([2 * M[0] - M[1], M, 2 * M[-1] - M[-2]]); R = []
    for q in t:
        i = min(int(q), k - 2); f = q - i; p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        R.append(0.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3))
    R = np.array(R); s0, s1 = np.sign(R[1, 0] - R[0, 0]), np.sign(R[-1, 0] - R[-2, 0]); A, B = R[0], R[-1]
    cap = lambda r, s, g: np.array([r[0] + s * min(r[2], r[3]) * 0.6 * math.sin(math.radians(g)), r[1], r[2] * math.cos(math.radians(g)), r[3] * math.cos(math.radians(g))])
    R = [cap(A, -s0, 72), cap(A, -s0, 40)] + list(R) + [cap(B, s1, 40), cap(B, s1, 72)]
    th = np.linspace(0, 2 * math.pi, seg, endpoint=False); c, s = np.cos(th), np.sin(th); e = (np.abs(c) ** n + np.abs(s) ** n) ** (1 / n)
    V = np.vstack([np.stack([c / e * r[2], np.full(seg, r[0]), r[1] + s / e * r[3]], 1) for r in R]); m = len(R)
    F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(m - 1) for j in range(seg)]
    return outward((V, F + [list(range(seg))[::-1], [(m - 1) * seg + j for j in range(seg)]]))


class Round:
    """Places round a body's long axis, found on its skin by a ray: u metres round from the ridge of the back (at a radius
    of 0.13) toward +X, v along it, +Y back; axis gives the height of the middle at each v."""

    def __init__(self, tree, axis=lambda y: 0.3, r=0.13, pitch=0.0):
        self.tree, self.axis, self.r, self.pitch = tree, axis, r, pitch

    def __call__(self, u, v, l):
        P = []
        for a, y, h in zip(np.ravel(u), np.ravel(v), np.broadcast_to(l, np.shape(np.ravel(u))) if np.ndim(l) == 0 else np.ravel(l)):
            q = a / self.r; d = np.array([math.sin(q), 0, math.cos(q)]); d = unit(*(d + np.array([0, self.pitch, 0])))
            o = np.array([0, y, self.axis(y)]); hit = self.tree.ray_cast(Vector(o + d * 0.45), Vector(-d))
            P.append((np.array(hit[0]) if hit[0] is not None else o) + d * h)
        return np.array(P)


class Globe:
    """Places round a head's middle c: u degrees round from straight ahead toward +X, v degrees up, on its skin by a ray."""

    def __init__(self, tree, c):
        self.tree, self.c = tree, np.array(c, float)

    def __call__(self, u, v, l):
        P = []
        for a, e, h in zip(np.radians(np.ravel(u)), np.radians(np.ravel(v)), np.broadcast_to(l, np.shape(np.ravel(u))) if np.ndim(l) == 0 else np.ravel(l)):
            d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); hit = self.tree.ray_cast(Vector(self.c + d * 0.4), Vector(-d)); P.append(np.array(hit[0]) + d * h)
        return np.array(P)


class Facet:
    """Places on the flat nearest a few points of the skin (P), let down on the skin along that flat's own normal, which
    looks away from c: u across, v up and back. A place the skin doesn't reach takes the depth of those beside it."""

    def __init__(self, tree, P, c):
        P = np.array(P, float); self.tree, self.m = tree, P.mean(0); n = np.linalg.svd(P - self.m)[2][2]; self.n = n if n @ (self.m - np.array(c)) > 0 else -n
        up = np.array([0, 1.0, 0.7]); up -= self.n * (up @ self.n); self.v = up / np.linalg.norm(up); self.u = np.cross(self.v, self.n); self.O = [((p - self.m) @ self.u, (p - self.m) @ self.v) for p in P]

    def __call__(self, u, v, l):
        u, v = np.ravel(u), np.ravel(v); o = self.m + np.outer(u, self.u) + np.outer(v, self.v); D = np.full(len(u), np.nan)
        for i, p in enumerate(o):
            hit = self.tree.ray_cast(Vector(p + self.n * 0.08), Vector(-self.n), 0.106)
            if hit[0] is not None:
                D[i] = (np.array(hit[0]) - p) @ self.n
        k = np.where(~np.isnan(D))[0]; D = np.interp(np.arange(len(D)), k, D[k]) if len(k) else np.zeros(len(D))
        return o + (D + np.ravel(l))[:, None] * self.n


def plate(b, name, at, O, lift, colour, bone, mirror=False, tip=0.0, sunk=0.016, flat=0.7, bevel=0.0085, edge=EDGE, tone=1.0, soft=0.14, mids=2, lip=0.0):
    """
    A plate of armour: at(u, v, lift) the surface it lies on, O its outline, whose corners are barely blunted. Its wall rises
    dark out of the seam, a bevel runs round it, lit where it looks up and shaded where it looks down, and its face is
    drawn flat by the share flat. tip is how much higher its far end (+v) stands, as a shingle's,
    lip how far the wall that looks up is stone and no seam (the lower lip's, which lies on the jaw's own rim).
    """
    p = [np.array(q, float) for q in O]; k = len(p); C = [(q + (a - q) * soft, q + (c - q) * soft) for a, q, c in zip(p[-1:] + p[:-1], p, p[1:] + p[:1])]; R = []
    for i in range(k):
        a, c = C[i][1], C[(i + 1) % k][0]; R += [C[i][0], a] + [a + (c - a) * j / (mids + 1) for j in range(1, mids + 1)]
    R = np.array(R); n = len(R); c = R.mean(0); lo, span = R[:, 1].min(), max(np.ptp(R[:, 1]), 1e-6)
    rise = lambda g, h: at((c + (R - c) * g)[:, 0], (c + (R - c) * g)[:, 1], h + tip * ((c + (R - c) * g)[:, 1] - lo) / span)
    foot, wall = at(R[:, 0], R[:, 1], -sunk), rise(1.0, lift * 0.62); g = max(1 - bevel / np.linalg.norm(wall - wall.mean(0), axis=1).mean(), 0.55); top, inn, mid = rise(g, lift), rise(g * 0.5, lift), rise(0.0, lift).mean(0)[None]
    m = top.mean(0); N = np.linalg.svd(top - m)[2][2]; N = N if N @ (m - foot.mean(0)) > 0 else -N; down = lambda Q: ((Q - m) @ N)[:, None] * N * flat
    wall, top, inn, mid = wall - down(top), top - down(top), inn - down(inn), mid - down(mid)
    w = smoothstep(-0.2, 0.6, (lambda d: d[:, 2] / np.linalg.norm(d, axis=1))(wall - wall.mean(0)))[:, None]; base, lit, dark = srgb(colour)[None] * tone, srgb(edge)[None] * tone, srgb(CRACK)[None]
    V = np.vstack([foot, wall, wall, top, top, inn, mid]); one = np.ones((n, 1))
    L = w * lip; T = np.vstack([dark * (1 - L) + srgb(STONE2)[None] * L, base * (0.5 + 0.45 * L), base * 0.62 * (1 - w) + lit * w, base * 0.92 * (1 - w) + (base + lit) / 2 * w, base * (0.9 + 0.12 * w), base * one, base]); F = []
    for r in (0, 2, 4):
        F += [[r * n + j, r * n + (j + 1) % n, (r + 1) * n + (j + 1) % n, (r + 1) * n + j] for j in range(n)]
    F += [[5 * n + j, 5 * n + (j + 1) % n, 6 * n] for j in range(n)] + [list(range(n))[::-1]]
    b.add(name, (V, F if volume(V, F) > 0 else [f[::-1] for f in F]), None, bone, tint=np.clip(T, 0, 1), fuse=False, mirror=mirror, surface="shell")


def fan(b, name, bone, rays, normal, tones=(FIN, FIN2, FIN3), thick=0.012, rib=0.0075, bite=0.26, deep=5, mirror=False, ribs=FIN2, jag=0.0):
    """A webbed fin, or a hand: the skin between rays (a root, a bend, a tip each), torn back between their tips, its hem frayed by jag."""
    R = [spline(r, n=deep) for r in rays]; m = len(R); n = 6; U = np.linspace(0, m - 1, (m - 1) * n + 1); G = []
    for u in U:
        i = min(int(u), m - 2); f = u - i; cut = 1 - bite * math.sin(math.pi * f) ** 0.75 * (0.8 + 0.35 * math.sin(i * 2.6 + len(name))) - jag * (int(round(f * n)) % 2)
        q = (R[i] + (R[i + 1] - R[i]) * f); t = np.linspace(0, cut * 0.97, deep) * (deep - 1); G.append(np.stack([np.interp(t, np.arange(deep), q[:, a]) for a in range(3)], 1))
    G = np.array(G); v = np.linspace(0, 1, deep); h = (thick / 2 * (1 - 0.6 * v))[None, :, None] * np.asarray(normal, float)[None, None]
    V = np.vstack([(G + h).reshape(-1, 3), (G - h).reshape(-1, 3)]); M = len(U); s = M * deep; g = lambda i, j: i * deep + j; F = []
    for i in range(M - 1):
        for j in range(deep - 1):
            F += [[g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1)], [s + g(i, j), s + g(i, j + 1), s + g(i + 1, j + 1), s + g(i + 1, j)]]
        for j in (0, deep - 1):
            q = [g(i, j), s + g(i, j), s + g(i + 1, j), g(i + 1, j)]; F.append(q if j == 0 else q[::-1])
    for i in (0, M - 1):
        for j in range(deep - 1):
            q = [g(i, j), g(i, j + 1), s + g(i, j + 1), s + g(i, j)]; F.append(q if i == 0 else q[::-1])
    b.add(name, outward((V, F)), None, bone, tint=ramp(np.tile(np.tile(v, M), 2), [(0, tones[0]), (0.5, tones[1]), (1, tones[2])]), fuse=False, mirror=mirror, surface="skin")
    for i, r in enumerate(R):
        b.add(f"{name}ray{i}", outward(tube(r, np.interp(np.linspace(0, 1, deep), [0, 0.6, 1], [rib, rib * 0.85, rib * 0.18]), seg=6, per=2)), ribs, bone, fuse=False, mirror=mirror, surface="skin")


# ==== the body =================================================================================================================
BODY = [(560, 371, 100, 106), (640, 371, 100, 113), (700, 378, 94, 108), (760, 376, 79, 90), (805, 368, 62, 70), (850, 366, 49, 56), (900, 366, 40, 49), (945, 365, 24, 32), (962, 365, 12, 16)]
AXIS = lambda y: float(np.interp(y, [Y(560), Y(700), Y(805), Y(962)], [Zz(372), Zz(376), Zz(368), Zz(365)]))
SCALE = [(-0.44, -0.5), (0.4, -0.52), (0.56, -0.06), (0.36, 0.38), (-0.04, 0.56), (-0.4, 0.36), (-0.55, -0.02)]                # a scale's outline, its point to +v


def scale(c, w, h, k=0, s=1):
    """A scale's outline about c, w by h, no two quite alike (k its number), s -1 for the other side's."""
    return [(c[0] + s * w * u * (1 + 0.13 * math.sin(2.3 * k + 4.1 * i)), c[1] + h * v * (1 + 0.13 * math.sin(1.7 * k + 2.9 * i))) for i, (u, v) in enumerate(SCALE)]


def add_body(b):
    k = 0.0013
    b.add("trunk", loft([(Y(x), Zz(z), w * k, h * k) for x, z, w, h in BODY[:6]]), SLATE, "body"); b.paint(lambda P: inside(P[:, 1] - Y(606), 0.004), "#4A463C", on=["trunk"])                    # what shows in the head's seams is the head's
    b.add("stalk", loft([(Y(x), Zz(z), w * k, h * k) for x, z, w, h in BODY[4:]]), SLATE, "tail")


LIMBS = (("arm", "fin{s}", ((0.09, -0.062, 0.212), (0.06, 0.07, 0.07)), [(0.09, -0.06, 0.205), (0.136, -0.052, 0.15), (0.151, -0.07, 0.095), (0.157, -0.088, 0.05)], [0.064, 0.0605, 0.053, 0.048]),
         ("leg", "hindFin{s}", ((0.08, 0.128, 0.205), (0.055, 0.064, 0.066)), [(0.08, 0.13, 0.198), (0.126, 0.15, 0.146), (0.14, 0.134, 0.092), (0.147, 0.114, 0.05)], [0.059, 0.0555, 0.049, 0.045]))


def add_limbs(b):
    for tag, bone, mass, P, R in LIMBS:
        b.add(tag + "mass", ell(*mass), SLATE, bone, mirror=True)
        b.add(tag, tube(P, R, seg=20), SLATE, bone, mirror=True)
        foot = np.array(P[-1]) * (1, 1, 0); turn = 28 if tag == "arm" else 38
        rays = []
        for i, a in enumerate((-66, -34, 0, 34, 66)):                     # the splayed hand: five fingers and the web between
            q = math.radians(a + turn); d = np.array([math.sin(q), -math.cos(q), 0]); L = (0.09, 0.106, 0.114, 0.108, 0.09)[i] * (1 if tag == "arm" else 0.93)
            o = foot + d * 0.014 + (0, 0, 0.044)
            rays.append([o, foot + d * L * 0.58 + (0, 0, 0.027), foot + d * L + (0, 0, 0.004)])
        fan(b, tag + "hand", bone, rays, (0, 0, 1.0), tones=(HAND, WEB, WEB2), thick=0.012, rib=0.0155, bite=0.2, mirror=True, ribs=HAND)
        b.add(tag + "palm", ell(foot + (0.004, -0.008, 0.036), (0.047, 0.049, 0.03)), HAND, bone, mirror=True)
    # brown from the elbow down; its edge lies under the scales of add_scales
    b.paint(lambda P: inside(P[:, 2] - 0.132 - 0.012 * np.sin(38 * P[:, 1] + 3), 0.004), BROWN, on=["arm", "leg"])


def add_scales(b, tree):
    """The limbs' scales: brown ones strewn on the slate of the shoulder, a whole ring of them where the brown begins, so
    that its edge is theirs, and a few paler ones on the shin."""
    for tag, bone, _, P, R in LIMBS:
        L = spline(P, n=60); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); long = np.linalg.norm(np.diff(L, axis=0), axis=1).sum()

        def at(u, v, l):                                                    # u metres round the limb from its front, v metres down it
            Q = []
            for a, t, h in zip(np.ravel(u), np.ravel(v), np.broadcast_to(l, np.shape(np.ravel(u))) if np.ndim(l) == 0 else np.ravel(l)):
                i = int(np.clip(t / long * 59, 0, 59)); f = np.array([0.72, -0.7, 0.1]); f = unit(*(f - T[i] * (f @ T[i]))); s = np.cross(T[i], f); q = a / 0.055
                d = f * math.cos(q) + s * math.sin(q); hit = tree.ray_cast(Vector(L[i] + d * 0.1), Vector(-d)); Q.append((np.array(hit[0]) if hit[0] is not None else L[i] + d * 0.05) + d * h)
            return np.array(Q)
        n = 0; ring = lambda deg: math.radians(deg) * 0.055
        for v, w, h, lift, row in ((0.043, 0.046, 0.044, 0.0065, ((-18, BROWN2), (56, BROWN), (-94, BROWN)) + (((-146, BROWN2),) if tag == "leg" else ())), (0.088, 0.057, 0.054, 0.0068, ((-68, BROWN), (4, BROWN2), (76, BROWN), (148, BROWN2), (220, BROWN))),
                                   (0.13, 0.046, 0.044, 0.005, ((36, BROWN2), (128, BROWN2), (-50, BROWN2))),
                                   (0.172, 0.042, 0.04, 0.0045, ((80, BROWN2), (-8, BROWN2), (-96, BROWN2)))):
            for deg, c in row:
                plate(b, f"{tag}scale{n}", at, scale((ring(deg), v + 0.006 * math.sin(n * 2.1)), w, h, n + (4 if tag == "leg" else 0)), lift, c, bone, mirror=True, flat=0.45, bevel=0.0075, edge=BROWN_EDGE, mids=1); n += 1


def add_hide(b, tree):
    """The scutes of the back, the plates of the belly, the bare flank with its coil, the scales in broken rows."""
    at = Round(tree, AXIS); W = math.radians(1) * 0.13
    shape = [(-0.46, -0.5), (0.46, -0.5), (0.53, -0.05), (0.4, 0.3), (0.0, 0.55), (-0.4, 0.3), (-0.53, -0.05)]
    # the back: a ridge of pointed scutes and a row down each side, each lapped over the one behind it
    for deg, w, L, xs in ((0, 0.098, 0.1, (634, 686, 737, 785)), (37, 0.088, 0.096, (648, 700, 750, 794))):
        for i, x in enumerate(xs):
            g = 1 - 0.05 * i
            for s in ((1,) if deg == 0 else (1, -1)):
                O = [(deg * W * s + u * w * g * (1 if s > 0 else -1), Y(x) + v * L * g) for u, v in shape]
                plate(b, f"back{deg}_{i}{s}", at, O, 0.0095, (STONE2, STONE)[(i + deg // 33) % 2], "body", tip=0.012, flat=0.35)
    for i, x in enumerate((612, 662, 711, 758)):
        plate(b, f"belly{i}", at, [(180 * W + u * 0.17, Y(x) + v * 0.085) for u, v in shape], 0.007, STONE, "body", tip=0.006, tone=0.8, flat=0.0, edge=STONE2, mids=4)
    # the flank's bare patch of brown hide, its edge broken, and the coil on it
    c = (82 * W, Y(720)); P = []
    for i in range(22):
        a = 2 * math.pi * i / 22; r = 1 + 0.1 * math.sin(i * 2.4) + 0.06 * math.sin(i * 5.1); P.append((c[0] + 0.08 * r * math.cos(a), c[1] + 0.084 * r * math.sin(a)))
    for s in (1, -1):
        b.add(f"flank{s}", cutout(at, [(u * s, v) for u, v in P], 0.0035, 0.012, 0.03), BROWN2, "body", fuse=False)
        coil(b, f"coil{s}", at, (c[0] * s, c[1]), 0.066, s)
    # brown scales on the slate: before the patch and under it, then in rows down the tail with the slate left between them
    n = 0
    for x, w, h, row in ((652, 0.054, 0.052, (78, 108)), (694, 0.05, 0.05, (126,)), (740, 0.05, 0.05, (128,)), (786, 0.082, 0.066, (64, 98, 132)), (826, 0.096, 0.066, (20, 56, 92, 128, 162)), (882, 0.122, 0.064, (32, 82, 132)), (922, 0.14, 0.052, (58, 118))):
        for i, deg in enumerate(row):
            for s in (1, -1):
                plate(b, f"scale{n}{s}", at, scale((deg * W * s, Y(x) + 0.005 * math.sin(n * 1.9)), w, h, n + 11, s), 0.0085, (BROWN, BROWN2)[(i + n) % 2], "tail" if x > 805 else "body", tip=0.004, flat=0.4, bevel=0.0075, edge=BROWN_EDGE, mids=1)
            n += 1


def coil(b, name, at, c, R, s):
    """An ammonite: one plain band that winds out from its heart, swelling, to a blunt mouth."""
    T = np.linspace(0, 1, 84); turns = 2.2; a = 2 * math.pi * turns * T + 0.6; r = R * (0.1 + 0.9 * T ** 0.95); w = R * (0.06 + 0.075 * T) * np.minimum(1, (1 - T) / 0.03 + 0.25)
    P = [(c[0] + s * (r_ + w_) * math.cos(q), c[1] + (r_ + w_) * math.sin(q)) for r_, w_, q in zip(r, w, a)]
    I = [(c[0] + s * (r_ - w_) * math.cos(q), c[1] + (r_ - w_) * math.sin(q)) for r_, w_, q in zip(r, w, a)]
    b.add(name, cutout(at, P + I[::-1], 0.0072, 0.008, 0.02), COIL, "body", fuse=False)


# ==== the head =================================================================================================================
UPPER = [(606, 378, 104, 78), (560, 372, 108, 72), (515, 365, 105, 60), (482, 367, 93, 47), (456, 376, 76, 31), (438, 383, 54, 20)]
LOWER = [(603, 434, 98, 44), (560, 440, 104, 35), (520, 442, 104, 27), (490, 440, 95, 24), (462, 439, 80, 20), (444, 434, 54, 14)]
MIDDLE = (0, Y(540), Zz(380))


def add_head(b):
    k = 0.0013
    b.add("skull", loft([(Y(x), Zz(z), w * k, h * k) for x, z, w, h in UPPER], n=2.5), "#4A463C", "body")
    b.add("jaw", loft([(Y(x), Zz(z), w * k, h * k) for x, z, w, h in LOWER], n=2.5), "#4A463C", "body")
    b.add("maw", ell((0, Y(512), Zz(417)), (0.084, 0.056, 0.02)), RED, "body")
    b.add("tongue", ell((0, Y(484), Zz(421)), (0.062, 0.036, 0.007)), RED2, "body", fuse=False)

    def red(P):                                                             # the roof and the floor of the mouth, well inside its lips
        y, z = P[:, 1] / 0.0013 + 676, 582 - P[:, 2] / 0.0013; w = np.interp(y, [438, 456, 482, 515], [38, 54, 64, 68]) * 0.0013
        return inside(np.abs(P[:, 0]) - w, 0.0015) * inside(np.interp(y, [446, 456, 482], [405, 408, 412]) - z, 1.5) * inside(z - 422, 1.5) * inside(450 - y, 3) * inside(y - 520, 4)
    b.paint(lambda P: inside(Zz(438) - P[:, 2], 0.0018), STONE2, on=["jaw"])                                                              # its lower lip, a rim of stone
    b.paint(red, RED); b.paint(lambda P: smoothstep(Zz(420), Zz(409), P[:, 2]), MAW, on=["maw"])


def add_face(b, tree):
    """The plates its face is split into, in rows that step back from the snout; the brow, the cheek, the gill and the jaw."""
    cast = lambda o, d: np.array(tree.ray_cast(Vector(o), Vector(d))[0]); k = 0.0013; face = Globe(tree, MIDDLE)
    pick = {"S": lambda x, z: cast((0.4, Y(x), Zz(z)), (-1, 0, 0)), "U": lambda w, x: cast((w * k, Y(x), 0.9), (0, 0, -1)), "F": lambda w, z: cast((w * k, -0.8, Zz(z)), (0, 1, 0)),
            "D": lambda w, x: cast((w * k, Y(x), 0), (0, 0, 1)), "G": lambda a, e: face([a], [e], 0.0)[0]}                          # a place of the skin by the side view, from above, from before, from below, by its bearing

    def lay(name, O, lift, colour, both=True, grow=0.0035, **kw):
        P = [pick[c](*q) for c, *q in O]
        for s in ((1, -1) if both else (1,)):
            f = Facet(tree, [p * (s, 1, 1) for p in P], MIDDLE); Q = np.array(f.O); Q *= 1 + grow / np.linalg.norm(Q, axis=1).mean(); plate(b, f"{name}{s}", f, Q, lift, colour, "body", **kw)
    # down the middle: the nose, the forehead, the crown, the chin
    lay("nose", [("F", -33, 402), ("F", -41, 380), ("U", -39, 457), ("U", -12, 466), ("U", 17, 462), ("U", 42, 459), ("F", 43, 381), ("F", 34, 402), ("F", 3, 399)], 0.010, STONE2, False, flat=0.3)
    lay("forehead", [("U", -35, 463), ("U", -45, 480), ("U", -38, 508), ("U", -5, 519), ("U", 32, 511), ("U", 43, 484), ("U", 38, 464), ("U", 16, 468), ("U", -12, 472)], 0.013, STONE, False, tip=0.004)
    lay("crown", [("U", -33, 514), ("U", -5, 525), ("U", 30, 517), ("U", 43, 524), ("U", 38, 548), ("U", 47, 574), ("U", 20, 588), ("U", -8, 580), ("U", -34, 589), ("U", -47, 572), ("U", -40, 547), ("U", -46, 522)], 0.017, STONE2, False, tip=0.007)
    lay("chin", [("F", -35, 425), ("F", -46, 433), ("D", -36, 470), ("D", 34, 472), ("F", 47, 433), ("F", 37, 425), ("F", 3, 427)], 0.009, STONE, False, flat=0.3, lip=1.0)
    # and at each side
    lay("lip", [("G", 20, 4), ("G", 25, 1), ("G", 33, -4), ("G", 38, -8.8), ("G", 54, -9.2), ("G", 55, -15.5), ("G", 37, -14), ("G", 20, -11.3)], 0.0095, STONE, grow=0.0015, flat=0.2)
    lay("droop", [("G", 57, -9.2), ("G", 71, -8.5), ("G", 85, -14), ("G", 103, -26), ("G", 101, -33), ("G", 88, -31), ("G", 74, -21), ("G", 57, -14.8)], 0.0125, STONE2, flat=0.3)
    lay("temple", [("U", 48, 467), ("U", 63, 470), ("U", 80, 486), ("U", 86, 509), ("U", 71, 516), ("U", 47, 510), ("U", 49, 485)], 0.012, STONE2, tip=0.004)
    lay("side", [("U", 51, 518), ("U", 72, 523), ("U", 90, 516), ("U", 98, 541), ("U", 93, 568), ("U", 75, 582), ("U", 53, 575), ("U", 45, 549)], 0.0155, STONE, tip=0.008)
    lay("brow", [("G", 18, 1), ("G", 22, 13), ("G", 40, 22), ("G", 55, 21), ("G", 57, 8), ("G", 35, 0)], 0.0235, STONE2, flat=0.6, sunk=0.03, tone=1.05)
    lay("browend", [("G", 50, 8), ("G", 53, 22), ("G", 66, 23), ("G", 84, 29), ("G", 106, 25), ("G", 97, 14), ("G", 77, 10.5)], 0.027, STONE2, flat=0.6, sunk=0.03)
    lay("cheek", [("G", 80, 7), ("G", 94, 9), ("G", 110, 14), ("G", 119, -2), ("G", 112, -22), ("G", 100, -21), ("G", 88, -12), ("G", 77, -6)], 0.0145, STONE)
    lay("gill", [("S", 549, 352), ("S", 575, 336), ("S", 595, 337), ("S", 617, 360), ("S", 611, 392), ("S", 594, 418), ("S", 582, 438), ("S", 556, 434), ("S", 567, 408), ("S", 573, 380)], 0.021, STONE2, tip=0.004, sunk=0.03)
    lay("jawside", [("S", 459, 426), ("S", 480, 424), ("S", 500, 429), ("S", 518, 445), ("S", 531, 450), ("S", 527, 463), ("S", 498, 463), ("S", 470, 456)], 0.0105, STONE2, lip=1.0)
    lay("throat", [("S", 541, 434), ("S", 560, 440), ("S", 583, 444), ("S", 592, 456), ("S", 565, 466), ("S", 538, 462)], 0.0115, STONE)
    for s in (1, -1):
        b.add(f"nostril{s}", ell(face([15 * s], [6], 0.012)[0], (0.0075, 0.005, 0.004), sub=2), CRACK, "body", fuse=False)


# ==== the fins =================================================================================================================
def plane(o, yaw, lean=0.0):
    """A midline fin's plane turned yaw degrees toward +X about its root o: gives places by (back, up) in the sheet's pixels."""
    t = math.radians(yaw); f = np.array([math.sin(t), math.cos(t), 0]); o = np.array(o, float); n = np.array([math.cos(t), -math.sin(t), 0])
    return (lambda x, y: o + f * x * 0.0013 + np.array([0, 0, 1.0]) * y * 0.0013 + n * y * lean), n


def add_fins(b):
    # the sail on its back
    at, n = plane((0, Y(660), Zz(285)), 24)
    fan(b, "sail", "body", [[at(-42, 0), at(-14, 42), at(28, 84)], [at(-22, 0), at(8, 52), at(48, 108)], [at(4, 0), at(30, 46), at(62, 88)], [at(30, 0), at(48, 34), at(72, 62)], [at(56, -2), at(66, 18), at(80, 34)]], n, thick=0.018, rib=0.0115, bite=0.24, jag=0.07)
    # the lobed fin behind it, its fleshy stem slate
    at, n = plane((0, Y(790), Zz(318)), 34)
    b.add("lobe", tube([at(-8, -10), at(28, 20), at(56, 34)], [0.027, 0.022, 0.013], seg=12), SLATE, "body")
    fan(b, "lobefin", "body", [[at(22, 26), at(48, 56), at(84, 76)], [at(36, 28), at(66, 48), at(106, 62)], [at(42, 24), at(74, 32), at(108, 38)], [at(34, 14), at(62, 14), at(92, 10)]], n, thick=0.013, rib=0.009, jag=0.07)
    # and the one under the tail's root
    at, n = plane((0, Y(800), Zz(428)), 34)
    b.add("vent", tube([at(-6, 10), at(18, -10), at(40, -22)], [0.026, 0.02, 0.012], seg=12), SLATE, "body")
    fan(b, "ventfin", "body", [[at(26, -8), at(54, -14), at(86, -14)], [at(28, -16), at(56, -32), at(88, -42)], [at(20, -22), at(40, -44), at(64, -60)], [at(8, -20), at(18, -38), at(32, -52)]], n, thick=0.013, rib=0.009, jag=0.07)
    # the tail: a torn fan above and below the lobe, which runs out to a point between them
    at, n = plane((0, Y(905), Zz(366)), 30)
    up = [[at(-26, 34), at(6, 70), at(34, 96)], [at(-6, 32), at(30, 66), at(70, 102)], [at(14, 28), at(48, 54), at(82, 72)], [at(32, 18), at(66, 36), at(92, 44)], [at(44, 6), at(72, 14), at(102, 14)]]
    fan(b, "tailup", "tail", up, n, thick=0.015, rib=0.0105, bite=0.26, jag=0.07)
    low = [[at(44, 4), at(72, 4), at(100, 0)], [at(32, -16), at(60, -32), at(84, -42)], [at(12, -26), at(42, -56), at(74, -86)], [at(-8, -32), at(16, -62), at(42, -92)], [at(-28, -34), at(-8, -56), at(10, -70)]]
    fan(b, "taillow", "tail", low, n, thick=0.015, rib=0.0105, bite=0.26, jag=0.07)
    # a small pair under the gills
    for s in (1, -1):
        o = np.array([0.075 * s, Y(556), Zz(472)]); d = lambda x, y, z: o + np.array([x * s, y, z])
        fan(b, f"chinfin{s}", "body", [[d(0, 0.02, 0.01), d(0.03, 0.025, -0.02), d(0.055, 0.02, -0.036)], [d(0, 0, 0.005), d(0.028, 0, -0.032), d(0.05, -0.012, -0.062)], [d(-0.005, -0.018, 0.005), d(0.012, -0.025, -0.03), d(0.022, -0.042, -0.055)]], unit(0.8 * s, 0.1, 0.55), thick=0.011, rib=0.008)


def steadied(b, share=0.5, **kw):
    """Builds the body with the forelimbs following their bones only in part: a fin's clips fling it 40 degrees out, a leg
    that bears weight may lift by half of that. Skin and loose pieces alike."""
    k = b.k
    def weigh(P, W, bones):
        for f in ("finL", "finR"):
            W[:, bones["body"]] += W[:, bones[f]] * (1 - share); W[:, bones[f]] *= share
        return W
    k.weigh = weigh; loose = [(p["bone"], len(p["V"])) for p in k.parts if not p["fuse"]]
    ob = b.build(**kw); at = len(k.surfaces[k.name][0])
    for bone, n in loose:
        if bone in ("finL", "finR"):
            i = list(range(at, at + n)); ob.vertex_groups[bone].add(i, share, "REPLACE"); ob.vertex_groups["body"].add(i, 1 - share, "REPLACE")
        at += n


OUT = [(-1.0, -0.36), (-0.6, 0.08), (0.0, 0.28), (0.6, 0.36), (1.0, 0.18), (0.95, -0.22), (0.55, -0.62), (0.0, -0.8), (-0.6, -0.72)]


def look(u, v):
    C = np.tile(srgb(EYE_), (len(u), 1)); C[v < -0.5] = srgb("#B9B096")
    C[np.hypot((u + 0.1) / 0.34, (v + 0.12) / 0.58) < 1] = srgb(INK)
    return C


def aeonfin(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(b); add_head(b)
    G = []; eye = lambda P: np.linalg.norm((np.abs(P[:, :1]) * (1, 0, 0) + P * (0, 1, 1) - EYE) / (0.05, 0.05, 0.034), axis=1)
    tree = b.skin(0.006); EYE = Globe(tree, MIDDLE)([52], [2.5], 0.0)[0]          # the trunk's and the head's own skin, before the limbs
    b.paint(lambda P: inside(eye(P) - 1, 0.1), SOCKET, on=["skull"])
    add_limbs(b); add_scales(b, b.skin(0.006)); add_hide(b, tree); add_face(b, tree); add_fins(b)
    steadied(b, voxel=0.0066, smooth=4, band=0.005, wband=0.04)
    for s in (1, -1):
        n = unit(0.7 * s, -0.7, 0.1); G.append((steady(k, EYE * (s, 1, 1), n, reach=0.0022), n))

    def lay(state):
        lay_eyes(k, state, G, (0.0315, 0.0245), OUT, look, "#6A675D", INK, rimwide=1.26, shut=1.05, line=0.2 if state == "Squeeze" else 0.24, lift=0.002)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    aeonfin(*args())
