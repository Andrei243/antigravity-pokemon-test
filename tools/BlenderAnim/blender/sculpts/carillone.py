# Carillone (No. 2358 of our own, grown from Chimecho) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/carillone.py -- <the export's Carillone.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2358-Carillone.jpg): Chimecho's wind chime grown into a carillon of
# porcelain: a dome of pale blue white painted in cobalt, the small face on its front, a gold crown where the yellow
# sucker was, three bells hung one below another on a knotted red cord, and the cord's two ends grown into streamers
# that fall from under the rim round the bells to a gold tassel each.
# The joints: body (0, 0, 0.715), tail (0, 0, 0.655), arms (+-0.09, -0.04, 0.685). The bells hang on the tail, a
# streamer on each arm, its lower end eased back on to the body so that a raised arm does not throw it over the crown.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, cord, loop, srgb, inside, unit, spline, frames, outward, axes, sibling, args

gl = sibling("glacirune")
Bird, ramp, steady = gl.Bird, gl.ramp, gl.steady
lay_eyes, cutout = sibling("pincerex").lay_eyes, sibling("totemsight").cutout

WHITE, SHADE, HOLLOW, DEEP = "#D3DEF6", "#A9B7DC", "#7886B4", "#59678F"
COBALT, COBALT2 = "#3F63C4", "#5A80DC"
GOLD, GOLDLT, GOLDDK = "#E2BE3E", "#F6E27A", "#A97F28"
RED, REDDK, REDLT = "#C42F48", "#8A1D36", "#DC5264"
IRIS, IRISLT, INK, GREY = "#A034A4", "#F09AEC", "#2A1C48", "#8E9CC4"

DOME = [(0.0, 0.896), (0.045, 0.892), (0.088, 0.874), (0.123, 0.842), (0.145, 0.795), (0.152, 0.748), (0.148, 0.712), (0.142, 0.694)]


class Turned:
    """A solid of turning to draw on: a profile (radius, height) from the crown to the rim about an axis through c along
    d. at(u, h, lift): u metres round it at radius R from its front toward +X, h up the axis."""

    def __init__(self, c, d, prof, R):
        self.c, self.d, self.R = np.array(c, float), unit(*d), R
        f = np.array([0, -1.0, 0]); self.f = unit(*(f - self.d * (f @ self.d))); self.s = np.cross(self.d, self.f)
        p = spline([(r, h, 0) for r, h in prof], per=10); o = np.argsort(p[:, 1]); self.r, self.h = p[o, 0], p[o, 1]
        self.n = np.gradient(self.r, self.h)

    def at(self, u, h, lift=0.0):
        u, h = np.asarray(u, float), np.asarray(h, float); a = u / self.R
        r = np.interp(h, self.h, self.r); g = np.clip(np.interp(h, self.h, self.n), -6, 6); q = 1 / np.sqrt(1 + g * g)
        out_ = np.cos(a)[..., None] * self.f + np.sin(a)[..., None] * self.s
        return self.c + out_ * (r + lift * q)[..., None] + self.d * (h - lift * q * g)[..., None]


def stroke(pts, w, n=14):
    """The outline of a line of ink: w its width at each point, its ends round enough at this size."""
    p = spline([(x, y, 0) for x, y in pts], n=n)[:, :2]; t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True)
    w = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(w)), w)[:, None] / 2; m = np.stack([-t[:, 1], t[:, 0]], 1)
    return [tuple(q) for q in np.vstack([p + m * w, (p - m * w)[::-1]])]


def drop(x, y, w, h, n=16):
    """A teardrop, its point up."""
    P = []
    for i in range(n):
        a = -math.pi / 2 + 2 * math.pi * i / n; s = math.sin(a)
        P.append((x + w * math.cos(a) * (1 - 0.55 * max(s, 0)), y + h * s))
    return P


def ink(b, T, name, outline, bone, fine, colour=COBALT, lift=0.0035):
    b.add(name, cutout(lambda u, v, l: T.at(u, v, l), outline, lift, sunk=0.008, fine=fine), colour, bone, fuse=False, surface="shell")


def lotus(b, T, name, x, y, s, bone, up=1):
    """The painter's flower: a tall pointed bud ringed by an arch, a scroll to each side of it."""
    f = 0.02
    ink(b, T, name + "bud", [(q[0], y + (q[1] - y) * up) for q in drop(x, y + 0.42 * s, 0.13 * s, 0.24 * s)], bone, f)
    for g in (-1, 1):
        w = [0.17 * s, 0.17 * s, 0.13 * s, 0.05 * s]
        ink(b, T, f"{name}arch{g}", stroke([(x + g * 0.3 * s, y), (x + g * 0.37 * s, y + up * 0.42 * s), (x + g * 0.16 * s, y + up * 0.8 * s), (x, y + up * 1.06 * s)], w), bone, f)
        ink(b, T, f"{name}curl{g}", stroke([(x + g * 0.42 * s, y + up * 0.02 * s), (x + g * 0.78 * s, y + up * 0.12 * s), (x + g * 0.98 * s, y + up * 0.42 * s), (x + g * 0.72 * s, y + up * 0.56 * s),
                                          (x + g * 0.66 * s, y + up * 0.36 * s)], [0.17 * s, 0.17 * s, 0.15 * s, 0.13 * s, 0.09 * s], n=20), bone, f)


def bell(b, name, top, d, R, tall, bone, swing=0.3):
    """One bell of porcelain: top its crown, d the way up, R its lip. Its bands are colours of its own rings, the flowers
    between them laid on. A clapper hangs in it toward the front. Returns the middle of its mouth."""
    d = unit(*d); c = np.array(top, float) - d * tall
    P = [(0.0, 1.0), (0.26, 0.985), (0.5, 0.93), (0.645, 0.81), (0.72, 0.62), (0.765, 0.4), (0.83, 0.2), (0.94, 0.06), (1.0, 0.0)]
    T = Turned(c, d, [(r * R, h * tall) for r, h in P], R)
    # the wall: rings from the crown to the lip, over it and up inside, each ring's colour its own
    H = [0.999, 0.985, 0.95, 0.9, 0.862, 0.858, 0.82, 0.782, 0.778, 0.68, 0.55, 0.42, 0.3, 0.232, 0.228, 0.18, 0.142, 0.138, 0.08, 0.03, 0.0]
    C = [WHITE] * 5 + [COBALT] * 3 + [WHITE] * 6 + [COBALT] * 3 + [WHITE] * 4
    r = np.interp(np.array(H) * tall, T.h, T.r)
    rows = [(a, h * tall, col) for a, h, col in zip(r, H, C)]
    rows += [(R * 1.0, -0.03 * tall, SHADE), (R * 0.95, -0.045 * tall, SHADE), (R * 0.88, -0.02 * tall, SHADE), (R * 0.875, -0.015 * tall, HOLLOW), (R * 0.7, 0.14 * tall, HOLLOW), (R * 0.56, 0.42 * tall, DEEP), (R * 0.42, 0.7 * tall, DEEP)]
    m = 40; V, K, F = [c + d * tall], [srgb(WHITE)], []
    for a, h, col in rows:
        for q in np.linspace(0, 2 * math.pi, m, endpoint=False):
            V.append(c + d * h + a * (math.cos(q) * T.f + math.sin(q) * T.s)); K.append(srgb(col))
    V.append(c + d * tall * 0.75); K.append(srgb(DEEP)); n = len(rows)
    F += [[0, 1 + j, 1 + (j + 1) % m] for j in range(m)] + [[1 + i * m + j, 1 + i * m + m + j, 1 + i * m + m + (j + 1) % m, 1 + i * m + (j + 1) % m] for i in range(n - 1) for j in range(m)]
    F += [[len(V) - 1, 1 + (n - 1) * m + (j + 1) % m, 1 + (n - 1) * m + j] for j in range(m)]
    b.add(name, outward((np.array(V), F)), None, bone, tint=np.array(K), fuse=False, surface="shell")
    # painted: a row of hanging scallops under the upper band, a flower between each pair of dots over the lower one
    round_ = 2 * math.pi * R; e = round_ / 6
    for i in range(6):
        x = (i + 0.5) * e if i < 3 else (i - 5.5) * e
        w = round_ / 9 * 0.62
        ink(b, T, f"{name}hang{i}", stroke([(x - e * 0.42, 0.79 * tall), (x - e * 0.24, 0.66 * tall), (x, 0.62 * tall), (x + e * 0.24, 0.66 * tall), (x + e * 0.42, 0.79 * tall)], [w * 0.28] * 5, n=12), bone, 0.02)
    for i in range(3):
        x = (i - 1) * round_ / 3
        lotus(b, T, f"{name}lotus{i}", x, 0.21 * tall, 0.36 * tall, bone)
        ink(b, T, f"{name}dot{i}", drop(x + round_ / 6, 0.42 * tall, 0.07 * tall, 0.1 * tall), bone, 0.02)
    # the clapper, seen in the mouth
    k = c + T.f * R * swing + T.s * R * 0.2
    b.add(name + "rod", outward(tube([c + d * tall * 0.5, k + d * tall * 0.06], [R * 0.05, R * 0.05], seg=8, per=2)), GREY, bone, fuse=False, surface="metal")
    b.add(name + "clapper", ell(k + d * tall * 0.02, (R * 0.17,) * 3, sub=2), SHADE, bone, fuse=False, surface="metal")
    return c


def knot(b, name, c, r, bone):
    """The cord tied in a ball: three loops of it round one another."""
    c = np.array(c, float)
    for i, n in enumerate([(0.35, -0.2, 1.0), (1.0, -0.5, 0.35), (-0.9, -0.6, 0.4)]):
        a, q = axes(n)
        b.add(f"{name}{i}", loop([c + r * 0.7 * (math.cos(t) * a + math.sin(t) * q) for t in np.linspace(0, 2 * math.pi, 10, endpoint=False)], r * 0.33, seg=8, per=2), (RED, REDDK, RED)[i], bone, fuse=False, surface="cloth")


def streamer(b, name, pts, widths, bone, turns):
    """A silk ribbon: a red strip that turns as it falls, dark where it shows its back or lies in shade."""
    L = spline(pts, n=52); m = len(L); s = np.linspace(0, 1, m); W = np.interp(s, np.linspace(0, 1, len(widths)), widths) / 2
    T, A, B = frames(L, face=(0.3, -0.95, 0.1)); w = np.radians(np.interp(s, np.linspace(0, 1, len(turns)), turns))[:, None]
    A, B = A * np.cos(w) + B * np.sin(w), B * np.cos(w) - A * np.sin(w)
    U = np.array([-1, -0.72, 0, 0.72, 1.0]); V, C = [], []
    for g in (1, -1):
        for i in range(m):
            for u in U:
                V.append(L[i] + A[i] * W[i] * u + B[i] * (W[i] * 0.22 * (1 - u * u) + g * 0.0055))
                C.append(srgb(RED) * 0.8 if g < 0 else srgb(REDLT) if abs(u) == 1 else srgb(RED) * (0.86 + 0.14 * (u >= 0)))
    o, F = m * 5, []
    for i in range(m - 1):
        for j in range(4):
            a = i * 5 + j; F += [[a, a + 1, a + 6, a + 5], [o + a, o + a + 5, o + a + 6, o + a + 1]]
        a = i * 5; F += [[a, a + 5, o + a + 5, o + a], [a + 4, o + a + 4, o + a + 9, a + 9]]
    e = (m - 1) * 5
    F += [[j, o + j, o + j + 1, j + 1] for j in range(4)] + [[e + j, e + j + 1, o + e + j + 1, o + e + j] for j in range(4)]
    b.add(name, outward((np.array(V), F)), None, bone, tint=np.array(C), fuse=False, surface="cloth")
    return L[-1], T[-1]


def tassel(b, name, p, d, L, bone):
    """A gold tassel: a knot, a collar of cobalt, and four tongues of brocade that flare, cobalt at their ends."""
    p, d = np.array(p, float), unit(*d); a, q = axes(d)
    b.add(name + "ball", ell(p + d * L * 0.06, (L * 0.15,) * 3, sub=2), GOLD, bone, fuse=False, surface="metal")
    b.add(name + "tie", loop([p + d * L * 0.2 + L * 0.12 * (math.cos(t) * a + math.sin(t) * q) for t in np.linspace(0, 2 * math.pi, 8, endpoint=False)], L * 0.055, seg=6, per=2), COBALT, bone, fuse=False, surface="cloth")
    for i in range(5):
        t = 2 * math.pi * i / 5 + 0.3; r = math.cos(t) * a + math.sin(t) * q; s = np.cross(d, r)
        rows = [(0.2, 0.05, 0.1, GOLD), (0.5, 0.15, 0.17, GOLDLT), (0.69, 0.22, 0.2, GOLD), (0.695, 0.222, 0.2, COBALT), (0.86, 0.28, 0.22, COBALT), (0.865, 0.282, 0.22, GOLDLT), (1.0, 0.33, 0.2, GOLDLT)]
        V, C = [], []
        for h, o, w, col in rows:
            m = p + d * L * h + r * L * o
            V += [m - s * L * w + r * 0.004, m + s * L * w + r * 0.004, m + s * L * w - r * 0.005, m - s * L * w - r * 0.005]; C += [srgb(col)] * 2 + [srgb(GOLDDK)] * 2
        n = len(rows)
        F = [[j * 4 + g, j * 4 + (g + 1) % 4, j * 4 + 4 + (g + 1) % 4, j * 4 + 4 + g] for j in range(n - 1) for g in range(4)] + [[3, 2, 1, 0], [n * 4 - 4 + g for g in range(4)]]
        b.add(f"{name}tongue{i}", outward((np.array(V), F)), None, bone, tint=np.array(C), fuse=False, surface="cloth")


def crown(b, T):
    """The yellow band grown into a crown: a rim, and five tall fleurons joined at their feet, pierced with dark drops."""
    z0, tall, r0, r1 = 0.874, 0.132, 0.084, 0.114
    def at(u, v, l):
        u, v, l = (np.asarray(q, float) for q in (u, v, l)); r = r0 + (r1 - r0) * v ** 1.5 + l
        return np.stack([r * np.sin(u), -r * np.cos(u), z0 + tall * v], -1)
    HALF = [(0.63, 0.0), (0.63, 0.2), (0.52, 0.25), (0.42, 0.34), (0.47, 0.47), (0.36, 0.56), (0.21, 0.47), (0.12, 0.57), (0.2, 0.7), (0.13, 0.84), (0.0, 1.0)]
    SMOOTH = [HALF[0]] + [(max(q[0], 0.0), q[1]) for q in spline([(u, v, 0) for u, v in HALF[1:]], n=22)]
    for i in range(5):
        a = 2 * math.pi * i / 5 + 0.12
        O = [(a + u, v) for u, v in SMOOTH] + [(a - u, v) for u, v in SMOOTH[-2::-1]]
        b.add(f"crown{i}", cutout(at, O, 0.006, sunk=0.013, fine=0.16), GOLD, "body", fuse=False, surface="metal")
        for g, col in ((1, GOLDDK), (-1, GOLDDK)):
            for u, v, w, h in ((0, 0.33, 0.1, 0.11), (0, 0.73, 0.055, 0.1)):
                f = (lambda x, y, l: at(x, y, l)) if g > 0 else (lambda x, y, l: at(x, y, -0.007 - l))
                b.add(f"pierce{i}{g}{v}", cutout(f, drop(a + u, v, w, h, n=10), 0.0085 if g > 0 else 0.0025, sunk=0.005, fine=0.2), col, "body", fuse=False, surface="metal")
    ring = [(0.086 * math.sin(t), -0.086 * math.cos(t), z0 + 0.012) for t in np.linspace(0, 2 * math.pi, 20, endpoint=False)]
    b.add("crownrim", loop(ring, 0.0115, seg=8, per=2), GOLDLT, "body", fuse=False, surface="metal")


def add_head(b):
    from sculptkit import lathe
    prof = [(r, z) for r, z in spline([(r, z, 0) for r, z in DOME], per=6)[:, :2]] + [(0.134, 0.683), (0.124, 0.689), (0.117, 0.712), (0.1, 0.74), (0.0, 0.752)]
    b.add("dome", lathe((0, 0, 0), (0, 0, 1), prof, seg=72), WHITE, "body", surface="shell")
    b.add("lip", loop([(0.1335 * math.sin(t), -0.1335 * math.cos(t), 0.6935) for t in np.linspace(0, 2 * math.pi, 30, endpoint=False)], 0.0105, seg=10, per=2), SHADE, "body", fuse=False, surface="shell")
    for g in (-1, 1):
        ink(b, Turned((0, 0, 0), (0, 0, 1), DOME, 0.15), f"facecurl{g}", stroke([(g * 0.15, 0.7135), (g * 0.112, 0.7135), (g * 0.093, 0.727), (g * 0.103, 0.744), (g * 0.118, 0.737)], [0.015, 0.015, 0.014, 0.011, 0.007], n=16), "body", 0.02)
    b.paint(lambda P: inside(np.hypot(P[:, 0], P[:, 1]) - 0.129, 0.002) * inside(P[:, 2] - 0.757, 0.002), HOLLOW)
    T = Turned((0, 0, 0), (0, 0, 1), DOME, 0.15)
    e = 2 * math.pi * 0.15
    for i in range(3):                                                        # three great flowers on the rim, the front left to the face
        x = (i + 1) * e / 4 - (e if i > 1 else 0)
        lotus(b, T, f"great{i}", x, 0.712, 0.082, "body")
    ink(b, T, "rimline", [(x, 0.708 + d) for d, X in ((0.011, np.linspace(0.13, e - 0.13, 90)), (-0.002, np.linspace(e - 0.13, 0.13, 90))) for x in X], "body", 0.03)
    for i in range(4):                                                        # from the crown: a point hung over the brow and three more
        x = i * e / 4 - (e if i > 2 else 0)
        for g in (-1, 1):
            ink(b, T, f"brow{i}{g}", stroke([(x + g * 0.1, 0.874), (x + g * 0.082, 0.846), (x + g * 0.046, 0.851), (x + g * 0.025, 0.834), (x, 0.822 if i else 0.818)], [0.013, 0.015, 0.015, 0.013, 0.009], n=16), "body", 0.02)
        ink(b, T, f"browdrop{i}", drop(x, 0.857, 0.013, 0.017), "body", 0.02, colour=COBALT2)
    # small brows of cobalt over the eyes, and the mouth
    for g in (-1, 1):
        ink(b, T, f"eyebrow{g}", stroke([(g * 0.04, 0.803), (g * 0.056, 0.811), (g * 0.074, 0.808)], [0.008, 0.012, 0.006], n=8), "body", 0.02)
        ink(b, T, f"mouth{g}", stroke([(0, 0.727), (g * 0.01, 0.7215), (g * 0.02, 0.724), (g * 0.027, 0.7305)], [0.0065, 0.007, 0.0065, 0.004], n=10), "body", 0.02, colour="#53609A", lift=0.003)


ALMOND = [(-1.0, -0.12), (-0.86, 0.2), (-0.62, 0.5), (-0.3, 0.75), (0.05, 0.9), (0.4, 0.9), (0.72, 0.76), (1.05, 0.62), (0.98, 0.25), (0.93, -0.1), (0.8, -0.45), (0.55, -0.74), (0.2, -0.9), (-0.2, -0.88), (-0.55, -0.7), (-0.83, -0.42)]


def look(u, v):
    c = np.tile(srgb(IRIS), (len(u), 1))
    c[v > 0.34] = srgb(INK)
    c[(u / 0.62) ** 2 + ((v + 0.42) / 0.36) ** 2 < 1] = srgb(IRISLT)
    c[((u + 0.02) / 0.24) ** 2 + ((v - 0.02) / 0.42) ** 2 < 1] = srgb(INK)
    c[((u - 0.32) / 0.2) ** 2 + ((v - 0.36) / 0.22) ** 2 < 1] = srgb("#FFFFFF")
    return c


def share(b, ob, parts, names, bones):
    """Loose pieces whose names begin so hung on several bones after the build: bones, a share (of places) by name."""
    at = len(b.k.surfaces[b.k.name][0])
    for p in parts:
        n = len(p["V"])
        if p["name"].startswith(names):
            G = {g: np.round(f(p["V"]), 3) for g, f in bones.items()}
            for g in ob.vertex_groups:
                g.remove(list(range(at, at + n)))
            for g, w in G.items():
                for i in range(n):
                    if w[i] > 0.01:
                        ob.vertex_groups[g].add([at + i], float(w[i]), "REPLACE")
        at += n


def carillone(src, out):
    b = Bird(Kit(src, coat="shell"))
    add_head(b)
    crown(b, None)
    # the bells, each tipped so that its mouth and its clapper show, the cord and a knot between them
    TOPS = [((0, 0, 0.632), (0.03, 0.2, 1), 0.096, 0.148), ((0.012, -0.012, 0.44), (-0.16, 0.26, 1), 0.081, 0.122), ((0.03, -0.014, 0.285), (0.12, 0.3, 1), 0.069, 0.103)]
    last = np.array([0, 0, 0.745])
    for i, (top, d, R, tall) in enumerate(TOPS):
        top = np.array(top)
        for j, s in enumerate(cord([last, (last + top) / 2, top], 0.0125, strands=2, turns=2.0 if i else 3.0, seg=6, per=4)):
            b.add(f"cord{i}{j}", s, (RED, REDDK)[j], "tail", fuse=False, surface="cloth")
        knot(b, f"knot{i}", top + unit(*d) * 0.017, 0.03 - 0.003 * i, "tail")
        last = bell(b, f"bell{i}", top, d, R, tall, "tail") + unit(*d) * tall * 0.4
    # the streamers
    A = [(0.105, -0.015, 0.735), (0.11, -0.02, 0.665), (0.17, -0.03, 0.59), (0.27, -0.03, 0.51), (0.285, -0.02, 0.42), (0.21, 0.0, 0.345), (0.225, 0.0, 0.27), (0.2, -0.02, 0.212), (0.145, -0.045, 0.185), (0.108, -0.06, 0.192)]
    B = [(-0.105, -0.015, 0.735), (-0.112, -0.02, 0.66), (-0.175, -0.03, 0.57), (-0.225, -0.03, 0.47), (-0.175, -0.01, 0.375), (-0.15, 0.005, 0.305), (-0.205, 0.0, 0.245), (-0.215, -0.02, 0.21)]
    p, d = streamer(b, "silkR", A, [0.036, 0.042, 0.05, 0.056, 0.054, 0.052, 0.052, 0.046, 0.034, 0.022], "armR", [0, 10, 25, 5, -30, 10, 30, 0, 0, 0])
    tassel(b, "tasselR", p, unit(-0.45, -0.1, -1), 0.082, "armR")
    p, d = streamer(b, "silkL", B, [0.036, 0.042, 0.052, 0.056, 0.052, 0.05, 0.034, 0.022], "armL", [0, -10, -25, 5, 30, -10, 0, 0])
    tassel(b, "tasselL", p, unit(-0.3, -0.1, -1), 0.082, "armL")
    parts = [dict(q) for q in b.k.parts if not q["fuse"]]
    ob = b.build(voxel=0.0058, smooth=3)
    low = lambda P: 0.42 * np.clip((0.68 - P[:, 2]) / 0.3, 0, 1)
    for s in "RL":
        share(b, ob, parts, ("silk" + s, "tassel" + s), {"arm" + s: lambda P: 1 - low(P), "body": low})
    T = Turned((0, 0, 0), (0, 0, 1), DOME, 0.15); E = []
    for s in (1, -1):
        u = np.array([s * 0.057]); h = np.array([0.765]); p = T.at(u, h)[0]; n = T.at(u, h, 0.01)[0] - p
        n = unit(n[0] * 0.8, n[1], n[2]); E.append((steady(b.k, p, n, reach=0.0024), n))
    b.k.eye_states(lambda st: lay_eyes(b.k, st, E, (0.0285, 0.0255), ALMOND, look, WHITE, INK, rimwide=1.2, line=0.24))
    b.k.export(out)


if __name__ == "__main__":
    carillone(*args())
