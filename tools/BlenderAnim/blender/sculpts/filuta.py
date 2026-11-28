# Filuta sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/filuta.py -- <the export's Filuta.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10224-Filuta.jpg) and brief (CP-dex-4b-towns-more.md,
# "224. Filuta: a loose page"), Psychic: one loose yellowed page of an old book of tales, billowing on the air like a
# little ghost. Its upper half is the head, a rounded page with a little inked face (two black eyes with a glint and a
# lash of brow over each, a tiny smile, pink blush); its lower half swells wider, its lower-left corner sweeping down and
# curling up to a point, its right side blown out into a long flap that curls back at its tip. A thin red rule and a
# green vine with little red and purple flowers run round its edge, its edges browned with age, a few lines of brown
# handwriting under the face. Its back (the page's verso) has its own border and lines of writing and no face.
# The first of its line (Filuta, Carturel): the paper, the border and the writing are here, and carturel.py takes them
# through sibling("filuta").
# Picture ratios (760 x 530 px): width / height 1.43 (built 1.5); the head's width / the whole width 0.51 (0.5); eye /
# head width 0.075 (0.11, larger for the game).
#
# Skeleton: root, body (0, 0, 0.349), pageL (-0.2, 0, 0.139), pageR (0.2, 0, 0.519). The page's middle on body, its
# curled lower-left corner on pageL, its right flap on pageR. It hovers: lowest 0.07.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.kdtree import KDTree
from sculptkit import Kit, sheet, srgb, inside, unit, smoothstep, eye_look, args

# --- the line's palette, sampled from the picture ----------------------------------------------------------------------
PAPER, PAPER_DK, AGED = "#EAD5A4", "#D8BC86", "#C49A62"
RULE, VINE, FLOWER_RED, FLOWER_PURPLE = "#C0584C", "#6E9450", "#D0504C", "#8E5AAE"
WRITING = "#806A58"
INK, BLUSH = "#1E1A18", "#EAA092"

# --- the frame: the page's middle surface as a function of (s across, -1..1; t up, 0..1) -------------------------------
Z_FOOT, HEIGHT = 0.1, 0.48
HALF = 0.205


def bump(t, c, w):
    return np.exp(-((t - c) / w) ** 2)


def mid(s, t):
    """The page's middle surface: wider below on the left, a flap out to the right, curled at both."""
    s, t = np.asarray(s, float), np.asarray(t, float)
    right = HALF + 0.2 * bump(t, 0.45, 0.17)
    left = HALF + 0.17 * bump(t, 0.08, 0.2)
    x = np.where(s >= 0, s * right, s * left)
    z = Z_FOOT + HEIGHT * t
    # the head's top rounded down at its corners
    z = z - 0.05 * (np.abs(x) / HALF) ** 4 * smoothstep(0.7, 1.0, t)
    eL = np.clip((-x - HALF) / 0.17, 0, None)
    eR = np.clip((x - HALF) / 0.21, 0, None)
    z = z - 0.085 * eL ** 1.4 + 0.08 * eL ** 4 + 0.02 * eR - 0.035 * eR ** 3
    # the page billows: a soft wave across, a lean back at its top, the corner curled forward, the flap blown back
    y = (0.034 * np.sin(math.pi * (x + 0.1) / 0.26) * smoothstep(0.0, 0.5, 1 - t) + 0.03 * (t - 0.5)
         - 0.075 * eL ** 2 + 0.06 * eR ** 2 + 0.03 * eR ** 4)
    # the top +X corner turned down toward the front, a dog-ear
    ear = np.clip(x / HALF + (t - 0.8) / 0.2 - 1.25, 0, None)
    y = y - 0.12 * ear ** 1.5
    z = z - 0.03 * ear ** 1.5
    return np.stack([x, y, z], -1)


def edge_distance(s, t):
    """How far a point of the page lies from its nearest edge, in metres along it (near enough)."""
    right = HALF + 0.2 * bump(t, 0.45, 0.17)
    left = HALF + 0.17 * bump(t, 0.08, 0.2)
    side = (1 - np.abs(s)) * np.where(s >= 0, right, left)
    return np.minimum(side, np.minimum(t, 1 - t) * HEIGHT * 0.95)


class PageMap:
    """The page's parameters for any point near it: the nearest sample of its middle surface, and which face it is on."""
    def __init__(self, n=(241, 161)):
        S, T = np.meshgrid(np.linspace(-1, 1, n[0]), np.linspace(0, 1, n[1]), indexing="ij")
        self.S, self.T = S.ravel(), T.ravel()
        self.P = mid(self.S, self.T)
        e = 1e-3
        du = mid(self.S + e, self.T) - mid(self.S - e, self.T)
        dv = mid(self.S, self.T + e) - mid(self.S, self.T - e)
        N = np.cross(du, dv)
        self.N = N / np.linalg.norm(N, axis=1, keepdims=True)
        self.kd = KDTree(len(self.P))
        for i, p in enumerate(self.P.tolist()):
            self.kd.insert(p, i)
        self.kd.balance()

    def __call__(self, P):
        idx = np.array([self.kd.find(p)[1] for p in P.tolist()])
        front = ((P - self.P[idx]) * self.N[idx]).sum(1) > 0
        return self.S[idx], self.T[idx], front


def page_sheet(s0, s1, thick, nu=40, nv=60):
    """A piece of the page between two values of s, thick across its middle surface."""
    return sheet(lambda u, v: mid(s0 + (s1 - s0) * (0.0 + 1.0 * u), v), nu, nv, thick)


def border(k, pm, s_of, inset=1.0, scale=1.0, faces=(True, False), z_cut=None):
    """The painted border: browned edges, a thin red rule, a wavy green vine with red and purple flowers on it."""
    cache = {}
    def params(P):
        key = len(P)
        if key not in cache:
            cache[key] = pm(P)
        return cache[key]
    def aged(P):
        s, t, f = params(P)
        return inside(edge_distance(s, t) - 0.011 * scale, 0.006 * scale) * 0.85
    def rule(P):
        s, t, f = params(P)
        return inside(np.abs(edge_distance(s, t) - 0.022 * scale) - 0.0035 * scale, 0.0018 * scale)
    def vine(P):
        s, t, f = params(P)
        d = edge_distance(s, t)
        along = s_of(s, t)
        wav = 0.004 * scale * np.sin(along * 2 * math.pi / (0.05 * scale))
        return inside(np.abs(d - 0.036 * scale - wav) - 0.003 * scale, 0.0015 * scale)
    def flowers(colour_index):
        def mask(P):
            s, t, f = params(P)
            d = edge_distance(s, t)
            along = s_of(s, t) / (0.075 * scale)
            n = np.floor(along)
            frac = along - n
            pick = (n.astype(int) % 2) == colour_index
            return inside(np.hypot((frac - 0.5) * 0.075 * scale, d - 0.036 * scale) - 0.0085 * scale, 0.002 * scale) * pick
        return mask
    k.paint(aged, AGED)
    k.paint(rule, RULE)
    k.paint(vine, VINE)
    k.paint(flowers(0), FLOWER_RED)
    k.paint(flowers(1), FLOWER_PURPLE)


def page_path(s, t):
    """A running length round the page's edge (used to space the border's flowers): its perimeter, roughly."""
    a = np.arctan2((t - 0.5) * HEIGHT, s * HALF)
    return (a + math.pi) * 0.33


def writing(k, pm, lines, x_half, words_seed, front_only=False):
    """Lines of brown handwriting: a thin stroke a line, broken into words."""
    rs = np.random.RandomState(words_seed)
    phase = rs.uniform(0, 6, len(lines))
    def mask(P):
        s, t, f = pm(P)
        x = mid(s, t)[:, 0]
        m = np.zeros(len(P))
        for i, tl in enumerate(lines):
            line = inside(np.abs(t - tl) * HEIGHT - 0.0028, 0.0014)
            word = (np.sin(x * 55 + phase[i]) + 0.35 * np.sin(x * 23 + 2 * phase[i]) > -0.55)
            m = np.maximum(m, line * word * inside(np.abs(x - 0.01 * i) - x_half, 0.004))
        if front_only:
            m = m * f
        return m
    k.paint(mask, WRITING)


def ink_eye():
    ci = srgb(INK)
    def look(u, v):
        c = np.tile(ci, (len(u), 1))
        c[((u - 0.15) / 0.36) ** 2 + ((v - 0.32) / 0.3) ** 2 < 1] = (1, 1, 1)
        c[((u + 0.2) / 0.16) ** 2 + ((v + 0.38) / 0.14) ** 2 < 1] = (0.55, 0.55, 0.55)
        return c
    return look


def s_at(x, t):
    """The s across the page at which its middle surface stands at x (on the head, where neither edge is drawn out)."""
    right = HALF + 0.2 * bump(t, 0.45, 0.17)
    left = HALF + 0.17 * bump(t, 0.08, 0.2)
    return x / right if x >= 0 else x / left


def on_page(x, t):
    s = s_at(x, t)
    p = mid(s, t)
    e = 1e-3
    n = np.cross(mid(s + e, t) - mid(s - e, t), mid(s, t + e) - mid(s, t - e))
    return p, n / np.linalg.norm(n)


def add_face(k, thick):
    """Brows, blush and the smile, laid before the build (in every eye state)."""
    cp = srgb(PAPER)
    for sgn in (1, -1):
        p, n = on_page(0.066 * sgn, 0.735)
        k.decal(p + n * thick / 2, n, (0.026, 0.011), lambda u, v: np.where(
            (np.abs(v - (0.1 - 0.9 * u * u)) < 0.3)[:, None] & (np.abs(u) < 0.95)[:, None], srgb(INK), cp),
            eps=0.0025, rings=8, segs=40)
        p, n = on_page(0.105 * sgn, 0.55)
        k.decal(p + n * thick / 2, n, (0.024, 0.013), BLUSH, eps=0.0025, rings=6, segs=32)
    p, n = on_page(0.0, 0.565)
    def smile(u, v):
        c = np.tile(cp, (len(u), 1))
        c[(np.abs(v - (-0.25 + 0.9 * u * u)) < 0.3) & (np.abs(u) < 0.9)] = srgb(INK)
        return c
    k.decal(p + n * thick / 2, n, (0.02, 0.011), smile, eps=0.0025, rings=8, segs=40)


def lay_eyes(k, state, thick):
    look = eye_look(state, ink_eye(), srgb(PAPER), srgb(INK), line=0.18)
    for sgn in (1, -1):
        p, n = on_page(0.064 * sgn, 0.655)
        f = look if sgn > 0 else (lambda g: (lambda u, v: g(-u, v)))(look)
        k.decal(p + n * thick / 2, n, (0.024, 0.031), f, eps=0.0025, rings=20, segs=56)


def board(ob):
    V = np.array([v.co[:] for v in ob.data.vertices])
    h, w, l = V[:, 2].max(), np.ptp(V[:, 0]), np.ptp(V[:, 1])
    a = math.radians(31.5)
    proj = V[:, 0] * math.cos(a) + V[:, 1] * math.sin(a)
    sq = 1.3 * max(h, 0.85 * max(w, l))
    print("KIT: board: corners %.3f (0.853 w + 0.522 l), shows %.3f, in a square of %.3f (%.2f, %.2f)"
          % (0.853 * w + 0.522 * l, np.ptp(proj), sq, (0.853 * w + 0.522 * l) / sq, np.ptp(proj) / sq))


THICK = 0.017


def filuta(src, dest):
    k = Kit(src, coat="cloth")
    pm = PageMap()
    k.add("pagemid", page_sheet(-0.62, 0.62, THICK, 50, 60), PAPER, "body", surface="cloth")
    k.add("pageL", page_sheet(-1.0, -0.55, THICK, 30, 60), PAPER, "pageL", surface="cloth")
    k.add("pageR", page_sheet(0.55, 1.0, THICK, 30, 60), PAPER, "pageR", surface="cloth")
    # a soft shade of age over the paper, darker toward its lower half
    k.paint(lambda P: smoothstep(0.5, 0.0, pm(P)[1]) * 0.45, PAPER_DK)
    border(k, pm, page_path)
    writing(k, pm, [0.4, 0.33, 0.26, 0.19, 0.12], 0.16, 224)
    add_face(k, THICK)
    k.build(voxel=0.0036, smooth=3, band=0.004, wband=0.04)
    board(k.ob)
    k.eye_states(lambda s: lay_eyes(k, s, THICK))
    k.export(dest)


if __name__ == "__main__":
    filuta(*args())
