# Deceivore (No. 2303 of our own, Steel/Fairy) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/deceivore.py -- <the export's Deceivore.glb> <out.glb>
#
# From its own drawing: a slight horned lady, sly and smiling, in a strapless yellow gown parted over a dark pleated skirt, a dark-
# hemmed overskirt falling from the point of her waist and a train of petals that curl up at their tips; and out of the back of her
# head, longer than she is tall, a steel jaw gaping with rows of teeth, two great horns curling up from its root (her own feature).
# Places are the front view's pixels (S, z of a height Y). The jaw runs back and out to +X, broad to both of the game's cameras.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, sheet, srgb, inside, unit, spline, smoothstep, outward, volume, sibling, args
Bird, ramp = sibling("glacirune").Bird, sibling("glacirune").ramp
loft = sibling("gulpereel").loft
eyes5 = sibling("pharaurum").eyes5
cutout = sibling("totemsight").cutout

SKIN, SKIN2 = "#DDD6A2", "#B9AF78"
GOLD, GOLD2, GOLD3, LINING = "#D6B23E", "#B28C2A", "#E6C960", "#8A6820"
DARK, DARK2, DARK3 = "#3D464A", "#2B3236", "#556166"
STEEL, STEEL2, TOOTH, INK = "#767A86", "#5C606C", "#C6CAD0", "#1D1A20"
S = 0.00107
Z = lambda Y: (706 - Y) * S


def tinted_sheet(b, name, at, nu, nv, thick, colour, bone, inner, mid=(0, 0.03)):
    """A thick cloth coloured a point: colour(u, v) outside, inner(u, v) within."""
    V, F = sheet(at, nu, nv, thick); u, v = (q.ravel() for q in np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij")); n = nu * nv
    far = np.hypot(V[:, 0] - mid[0], V[:, 1] - mid[1]); a = far[:n].sum() > far[n:].sum()
    C = np.vstack([colour(u, v), inner(u, v)] if a else [inner(u, v), colour(u, v)])
    b.add(name, outward((V, F)), None, bone, tint=np.clip(C, 0, 1), fuse=False, surface="cloth")


def add_figure(b):
    H = np.array([0.0, -0.006, Z(340)]); b.add("skull", ell(H, (0.063, 0.06, 0.055)), SKIN, "head")
    b.add("cheek", ell(H + (0, -0.02, -0.021), (0.047, 0.041, 0.034)), SKIN, "head")
    b.add("noseb", ell(H + (0, -0.0605, -0.0165), (0.0075, 0.0065, 0.006), sub=3), SKIN, "head")
    b.add("neck", tube([(0, 0.004, Z(384)), (0, 0.004, Z(415))], [0.0148, 0.0155], seg=16), SKIN, "body")
    V, F = tube([(0, 0.003, Z(414)), (0, -0.002, Z(430)), (0, 0.0, Z(452)), (0, 0.004, Z(476))], [0.022, 0.028, 0.0265, 0.036], seg=22); b.add("bodice", (V * (1.16, 0.95, 1), F), GOLD, "body")
    b.paint(lambda P: inside((Z(424) + 0.012 * np.abs(np.sin(np.clip(np.abs(np.arctan2(P[:, 0], -P[:, 1])) * 2.0 + 0.0, 0, math.pi)))) - P[:, 2], 0.002), SKIN, on=["bodice"])
    b.add("arm", tube([(0.026, 0.004, Z(412)), (0.046, 0.0, Z(432)), (0.068, -0.012, Z(458)), (0.09, -0.03, Z(474))], [0.0135, 0.0125, 0.0115, 0.0108], seg=14), SKIN, "arm{s}", mirror=True)
    b.add("hand", ell((0.098, -0.036, Z(478)), (0.0135, 0.0125, 0.0095)), DARK, "arm{s}", mirror=True)
    for i, d in enumerate(((1, -0.25, 0.05), (0.75, -0.75, -0.25), (0.2, -0.9, -0.45))):
        d = unit(*d); p = np.array([0.1, -0.038, Z(478)]); b.add(f"finger{i}", outward(tube([p, p + d * 0.018, p + d * 0.031], [0.0068, 0.006, 0.0012], seg=8, per=3)), DARK, "arm{s}", fuse=False, mirror=True)
    # The ears: a long point and a short one under it
    for i, (p, m, q, r) in enumerate((((0.054, 0.002, Z(346)), (0.085, 0.006, Z(338)), (0.12, 0.014, Z(316)), 0.0135), ((0.054, -0.001, Z(354)), (0.076, 0.002, Z(355)), (0.096, 0.008, Z(350)), 0.0105))):
        V, F = tube([p, m, q], [r, r * 0.95, 0.0012], seg=12, per=6); L = spline([p, m, q], n=60); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); V = V.copy(); V[:, 1] = L[j][:, 1] + (V[:, 1] - L[j][:, 1]) * 0.45
        b.add(f"ear{i}", outward((V, F)), None, "head", tint=ramp(j / 59, [(0, SKIN), (0.7, SKIN), (1, "#EDE7BE")]), fuse=False, mirror=True)
    return H


T_ = [0, 0.12, 0.3, 0.5, 0.7, 0.88, 1.0]
WIDE, FORE, HIND = [0.0285, 0.056, 0.088, 0.117, 0.143, 0.168, 0.186], [0.0265, 0.044, 0.055, 0.061, 0.067, 0.076, 0.088], [0.0265, 0.056, 0.098, 0.134, 0.17, 0.208, 0.24]


def gown(a, t, lift=0.0, petals=0.0):
    """A place on the gown: a from the front round to +X (radians), t from the waist to the ground; petals curls its hem up."""
    a, t = np.asarray(a, float), np.asarray(t, float); w, f, h = (np.interp(t, T_, q) for q in (WIDE, FORE, HIND))
    c, s = np.cos(a), np.sin(a); d = np.where(c > 0, f, h); g = t ** 3
    wave = np.abs(np.cos(a * 3.5)); r = 1 + 0.045 * np.cos(a * 7) * t ** 1.5 + petals * 0.27 * g * wave ** 4
    z = Z(456) * (1 - t) + 0.007 + petals * 0.056 * smoothstep(0.8, 1.0, t) ** 1.4 * wave ** 9 - 0.004 * t
    return np.stack([s * (w + lift) * r, -c * (d + lift) * r + 0.004, z + 0 * a], -1)


def add_gown(b):
    fold = lambda a, t: 0.9 + 0.13 * np.cos(a * 7) * t
    # The dark skirt within: narrow pleats, its hem in long points
    A = lambda u: (u * 2 - 1) * 1.55
    def under(u, v):
        a = A(u); tooth = np.abs(((u * 11) % 1.0) * 2 - 1); p = gown(a, v * (0.99 - 0.1 * tooth), -0.013); r = 1 + 0.05 * v * np.cos(u * 11 * 2 * math.pi)
        p[..., 0] *= r; p[..., 1] *= r; return p
    tinted_sheet(b, "under", under, 111, 14, 0.007, lambda u, v: srgb(DARK) * (0.86 + 0.36 * np.cos(u * 11 * 2 * math.pi) * (0.3 + 0.7 * v))[:, None], "body", lambda u, v: np.tile(srgb(DARK2), (len(u), 1)))
    # The gown, parted in front from a point at the waist to a span at the ground
    part = lambda t: 0.06 + 0.86 * smoothstep(0.0, 0.95, t) ** 0.85
    def over(u, v):
        o = part(v); return gown(o + u * (2 * math.pi - 2 * o), v, 0.0, 1.0)
    ang = lambda u, v: part(v) + u * (2 * math.pi - 2 * part(v))
    tinted_sheet(b, "gown", over, 141, 26, 0.0085, lambda u, v: (srgb(GOLD) + (srgb(GOLD3) - srgb(GOLD)) * smoothstep(0.75, 1.0, v)[:, None] * 0.6) * fold(ang(u, v), v)[:, None], "body", lambda u, v: np.tile(srgb(LINING), (len(u), 1)))
    # The overskirt, from the point of the waist down and back, its hem dark and thrown out a little
    low = lambda u: 0.03 + 0.57 * np.sin(np.clip(u, 0, 1) * math.pi) ** 0.62
    B = lambda u: 0.05 + u * (2 * math.pi - 0.1)
    def second(u, v):
        return gown(B(u), v * low(u), 0.0015 + 0.007 * smoothstep(0, 0.2, v) + 0.012 * v ** 4)
    tinted_sheet(b, "second", second, 81, 12, 0.007, lambda u, v: srgb(GOLD) * (0.98 + 0.07 * np.cos(B(u) * 7) * v)[:, None], "body", lambda u, v: np.tile(srgb(GOLD2), (len(u), 1)))
    def hem(u, v):
        t = low(u); return gown(B(u), t - 0.004 + (v - 0.35) * 0.085 * np.sin(np.clip(u, 0.02, 0.98) * math.pi) ** 0.5, 0.0205 + 0.004 * v)
    tinted_sheet(b, "hem", hem, 81, 5, 0.011, lambda u, v: np.tile(srgb(DARK), (len(u), 1)), "body", lambda u, v: np.tile(srgb(DARK2), (len(u), 1)))


D = unit(0.74, 0.67, 0); SIDE = np.cross((0, 0, 1.0), D); ROOT = np.array([0.006, 0.012, 0.0])


def jp(a, Y, c=0.0):
    """A place in the jaw's upright plane: a pixels out from the head's middle, Y the view's height, c metres across."""
    return ROOT + D * a * S * 1.04 + SIDE * c + np.array([0, 0, Z(Y)])


def add_jaw(b):
    for nm, L, up, flip in (("top", [(-24, 304, 0.034, 0.012), (16, 286, 0.052, 0.024), (66, 252, 0.056, 0.031), (124, 212, 0.049, 0.026), (210, 146, 0.049, 0.024), (272, 104, 0.047, 0.0225), (300, 96, 0.038, 0.019)], 1, 1),
                            ("low", [(10, 318, 0.034, 0.014), (54, 343, 0.047, 0.026), (112, 370, 0.047, 0.0245), (200, 404, 0.048, 0.0235), (270, 430, 0.047, 0.0225), (302, 436, 0.038, 0.018)], -1, -1)):
        C = np.array([jp(a, Y) for a, Y, *_ in L]); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.cross(T, SIDE); N *= np.sign(N[:, 2:3]) * up
        rows = [(c, SIDE, n, w, h) for c, n, (*_, w, h) in zip(C, N, L)]; V, F = loft(rows, seg=28, per=5, n=4.2)
        P = spline(C, n=90); T2 = np.gradient(P, axis=0); T2 /= np.linalg.norm(T2, axis=1, keepdims=True); j = np.concatenate([((V[i:i + 500, None] - P[None]) ** 2).sum(2).argmin(1) for i in range(0, len(V), 500)]); s = j / 89
        N2 = np.stack([np.interp(np.linspace(0, 1, 90), np.linspace(0, 1, len(N)), N[:, i]) for i in range(3)], 1); q = V - P[j]; o = (q * N2[j]).sum(1); c = q @ SIDE
        # Dark at its root, the steel beginning in a slant; its outer face the lighter; its inner face dark
        e = 0.33 + 0.9 * np.clip(o, -0.03, 0.03) * 1.4 + 0.02 * np.cos(c * 60); m = smoothstep(-0.012, 0.012, s - e)[:, None]
        tone = (0.86 + 0.22 * smoothstep(-0.02, 0.022, o))[:, None]; C3 = (srgb(DARK) * (1 - m) + (srgb(STEEL) * (1 - 0.3 * (np.abs(c) > 0.036)[:, None])) * m) * tone
        b.add("jaw" + nm, (V, F), None, "maw", tint=np.clip(C3, 0, 1), fuse=False, surface="metal")
        # The dark palate, a hair proud of the inner face, and the teeth round its edge
        R = [(jp(a, Y) - n * h * 0.97, SIDE, n, max(w - 0.0115, 0.012), 0.004) for (a, Y, w, h), n in list(zip(L, N))[1:]]; R[-1] = (R[-1][0] - T[-1] * 0.006, *R[-1][1:])
        V, F = loft(R, seg=20, per=4, n=4); b.add("palate" + nm, (V, F), DARK2, "maw", fuse=False, surface="skin")
        Vs, Fs, n0 = [], [], 0
        w = np.interp(np.linspace(0, 1, 90), np.linspace(0, 1, len(L)), [r[2] for r in L]); hh = np.interp(np.linspace(0, 1, 90), np.linspace(0, 1, len(L)), [r[3] for r in L])
        spots = [(i, g * (w[i] - 0.009)) for g in (1, -1) for i in np.linspace(30 if up > 0 else 24, 85, 10).astype(int)] + [(89, 0.013), (89, -0.013)]
        for i, c in spots:
            big = (0.72 + 0.4 * math.sin(math.pi * min(i / 80, 1)) ** 0.6); p = P[i] + SIDE * c - N2[i] * (hh[i] - 0.007) + (T2[i] * 0.006 if i == 89 else 0); d = unit(*(-N2[i] + T2[i] * 0.02 + SIDE * c * 1.2))
            V, F = tube([p, p + d * 0.021 * big, p + d * 0.043 * big], np.array([0.0086, 0.0068, 0.0008]) * big, seg=7, per=2); Vs.append(V); Fs += [[k + n0 for k in f] for f in F]; n0 += len(V)
        b.add("teeth" + nm, outward((np.vstack(Vs), Fs)), TOOTH, "maw", fuse=False, surface="shell")
    # The hinge that joins them behind the head
    V, F = loft([(jp(18, 306), SIDE, (0, 0, 1.0), 0.042, 0.022), (jp(46, 304), SIDE, (0, 0, 1.0), 0.041, 0.04), (jp(74, 303), SIDE, (0, 0, 1.0), 0.036, 0.03)], seg=22, per=5, n=3); b.add("hinge", (V, F), DARK2, "maw", fuse=False, surface="metal")


def add_horns(b):
    """Each begins as a leaf of dark over the brow, sweeps out and forward, and curls up to its point."""
    P = [(0.046, -0.051, Z(326)), (0.04, -0.042, Z(302)), (0.03, -0.02, Z(278)), (0.05, -0.028, Z(262)), (0.092, -0.058, Z(262)), (0.132, -0.084, Z(240)), (0.142, -0.092, Z(200)), (0.126, -0.088, Z(162)), (0.106, -0.082, Z(134))]
    R = [0.0012, 0.0155, 0.025, 0.0245, 0.0235, 0.0215, 0.0165, 0.0095, 0.0008]
    V, F = tube(P, R, seg=16, per=6); L = spline(P, n=120); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); up = (V[:, 2] - L[j][:, 2]) / 0.022
    b.add("horn", outward((V, F)), None, "head", tint=np.clip((ramp(j / 119, [(0, DARK), (0.7, DARK), (1, DARK3)])) * (0.92 + 0.22 * np.clip(up, -1, 1))[:, None], 0, 1), fuse=False, mirror=True, surface="shell")


def add_smile(b, tree, H):
    def at(u, v, l):
        P = []
        for x, z, h in zip(np.ravel(u), np.ravel(v), np.ravel(l)):
            q = tree.ray_cast((x, -0.4, z), (0, 1.0, 0)); P.append(np.array(q[0]) + np.array(q[1]) * h)
        return np.array(P)
    z = H[2] - 0.0325; T = np.linspace(-1, 1, 11); c = lambda t: z + 0.0095 * np.abs(t) ** 1.8 + 0.0025 * t
    W = lambda t: 0.0019 * (1 - t * t) + 0.0004
    b.add("smile", cutout(at, [(0.019 * t, c(t) + W(t)) for t in T] + [(0.019 * t, c(t) - W(t)) for t in T[::-1]], 0.0018, 0.005, 0.006), INK, "head", fuse=False)
    for s in (1, -1):
        b.add(f"dot{s}", cutout(at, [(s * x, H[2] + q) for x, q in ((0.014, 0.0175), (0.0185, 0.0165), (0.0235, 0.021), (0.0265, 0.0285), (0.0225, 0.0285), (0.017, 0.024))], 0.0018, 0.005, 0.006), DARK, "head", fuse=False)


ALMOND = [(-1.06, -0.4), (-0.7, 0.2), (-0.1, 0.62), (0.45, 0.84), (1.0, 0.94), (0.92, 0.3), (0.7, -0.5), (0.1, -0.94), (-0.6, -0.86)]


def look(u, v):
    """A sly eye: a large iris of plum grey, darker above, a slit and a glint."""
    u, v = np.asarray(u, float), np.asarray(v, float); c = np.tile(srgb("#E9E6DC"), (len(u), 1)); r = np.hypot((u + 0.04) / 0.86, v / 1.12); m = r < 1
    c[m] = ramp((v[m] + 1) / 2, [(0, "#8F7C86"), (0.5, "#66525E"), (1, "#3A2D36")]); c[np.hypot((u + 0.06) / 0.2, v / 0.62) < 1] = srgb(INK); c[np.hypot(u + 0.26, v - 0.34) < 0.2] = srgb("#FFFFFF")
    return c


def deceivore(src, out):
    k = Kit(src, coat="skin"); b = Bird(k)
    H = add_figure(b); tree = b.skin(0.0042, 4); add_smile(b, tree, H); add_gown(b); add_jaw(b); add_horns(b)
    b.build(voxel=0.0042, smooth=7, band=0.004, wband=0.025)
    n = unit(0.42, -0.9, 0.04)
    eyes5(b, k.name, [((0.031 * s, -0.05, H[2] - 0.002), n * (s, 1, 1)) for s in (1, -1)], (0.02, 0.0175), ALMOND, look, SKIN, INK, rim=INK, rimwide=1.2, cut=(0.3, 0.42))
    k.export(out)


if __name__ == "__main__":
    deceivore(*args())
