# Cetatoare, the castle that walked off (Carpathia No. 10202), sculpted from nothing on the skeleton and clips of the
# game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cetatoare.py -- <the export's Cetatoare.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10202-Cetatoare.jpg) and its brief: Turnulet's one tower grown
# into a whole castle that has pulled its crag up under it and walks on it. Four legs of bare rock, a corner tower on each,
# old white plaster fallen away here and there from the stones under it, battlements between, red tiled spires at every
# height and over them all the great keep. The front wall is its face: two arched windows, lit, for eyes, the gate under
# them for a mouth, with the drawbridge for its lower jaw, let down on its chains, and a bent black beam over it for a lip.
# Ivy has climbed it from the rock. The bats and the mist round it are left out.
#
# Built in its own ways (the front wall looks to -Y, so the game's camera sees it with one side wall going away, as the
# picture does), of loose hewn and turned pieces: walls keep their corners and tiles their edges.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, slab, lathe, torus, srgb, smoothstep, unit, outward, eye_look, sibling, args

c_ = sibling("clopotel")
u_, m, mix, flat, ramp = c_.u_, c_.m, c_.mix, c_.flat, c_.m.ramp
rimmed, ball, tu = sibling("aurifer").rimmed, sibling("sarel").ball, sibling("turnulet")

PLASTER, PLASTERLT, PLASTERDK, GRIME = "#E3E0D6", "#EEECE4", "#BFBDBB", "#A7A492"
STONE, STONELT, STONEDK, JOINT = "#9F9C8C", "#BDB9A8", "#7C786A", "#59564C"
ROCK, ROCKLT, ROCKDK, ROCKDP = "#A0917F", "#B8AA95", "#7E7060", "#5A4F44"
TILE, TILELT, TILEDK, TILEDP = "#AC4A3A", "#C26049", "#8A392F", "#5C2823"
IVY, IVYLT, IVYDK, MOSS = "#4C6E36", "#6F9447", "#34512B", "#66743F"
WOOD, WOODLT, WOODDK, IRON = "#8A6140", "#A97C54", "#4E3527", "#5F4A40"
GLOW, HOT, EDGE, DARK = "#FFC24A", "#FFF0B0", "#E08A2C", "#241D1C"
SUN = unit(-0.52, -0.62, 0.66)
X, Y0, Y1 = 0.36, -0.25, 0.235                                                                       # the corner towers' places
WALL, FOOT = 0.755, 0.30                                                                               # the walls' top and their foot
NOD, JAW = 0.45, 0.5


def of(b, q=1.0):
    return lambda P: {b: np.full(len(P), q), "body": np.full(len(P), 1 - q)}


def waves(P, s, f):
    return np.sin(P[:, 0] * f + 1.7 * np.sin(P[:, 2] * f * 0.7 + s)) * np.sin(P[:, 2] * f * 1.2 + s * 2.1 + 1.3 * np.sin(P[:, 1] * f * 0.9 + s))


def plaster(P, N=None, seed=0.0, foot=None, top=None):
    """Old white plaster: greyed under what stands over it, stained and green where it meets the rock."""
    C = flat(PLASTER, len(P)); w = waves(P, seed, 21.0)
    C = mix(C, PLASTERLT, smoothstep(0.1, 0.3, w) * 0.7); C = mix(C, PLASTERDK, smoothstep(0.35, 0.55, -w) * 0.55)
    if top is not None: C = mix(C, PLASTERDK, smoothstep(0.075, 0.0, top - P[:, 2]) * 0.9)
    if foot is not None:
        h = P[:, 2] - foot + 0.03 * waves(P, seed + 3, 34.0); C = mix(C, GRIME, smoothstep(0.17, 0.07, h) * 0.9); C = mix(C, MOSS, smoothstep(0.09, 0.05, h))
    return C


def box(c, half, x=(1, 0, 0), n=(0, -1, 0)):
    x, n = unit(*x), unit(*n); z = np.cross(n, x); z = z * (1 if z[2] >= 0 else -1); c = np.array(c, float)
    return hull([c + x * a * half[0] + n * b * half[1] + z * d * half[2] for a in (1, -1) for b in (1, -1) for d in (1, -1)])


def shade(V, dark, mid, light):
    """A hewn thing's faces lit once and for all, each in one tone: V, F of flat faces with points of their own."""
    P, F = V; C = np.zeros((len(P), 3))
    for f in F:
        t = P[list(f)]; n = np.cross(t, np.roll(t, -1, 0)).sum(0); C[list(f)] = ramp(np.array([unit(*n) @ SUN]), [(-0.7, dark), (-0.1, mid), (0.45, mid), (0.8, light)])
    return C


class Castle:
    def __init__(self, k):
        self.k, self.n = k, 0; self.rs = np.random.RandomState(7)

    def add(self, V, C, share=None, **kw):
        self.n += 1; V = outward(V); C = flat(C, len(V[0])) if isinstance(C, str) else C; kw.setdefault("surface", "shell"); m.tint(self.k, f"p{self.n}", V, C, "body", share=share, **kw)

    def stone(self, V, share=None, tones=(STONEDK, STONE, STONELT)):
        V = outward(V); self.add(V, shade(V, *tones), share)

    def brick(self, c, half, n, share=None):
        """One of the stones that show where the plaster has gone, standing a hair proud."""
        n = unit(*n); x = unit(*np.cross((0, 0, 1), n)); r = self.rs.randint(3); V = box(c, half, x, n); self.stone(V, share, ((STONEDK, STONE, STONELT), (JOINT, STONEDK, STONE), (STONEDK, "#AFA488", "#C4BBA0"))[r])

    def bricks(self, on, places, size=0.03, share=None):
        """on(a, z) gives a place on a wall and its way out; places: rows of (a, z, how many, step)."""
        for a, z, cnt, step in places:
            for i in range(cnt):
                p, n = on(a + step * i, z); self.brick(p + n * 0.002, (size * self.rs.uniform(0.8, 1.1), 0.006, size * 0.5), n, share)

    def window(self, p, n, half, share=None, lit=True, frame=1.5):
        """A small arched window in a stone surround."""
        n = unit(*n); x = unit(*np.cross((0, 0, 1), n)); o = arch(half); z = np.array((0, 0, 1.0)); p = np.array(p, float)
        self.stone(slab([(a * frame, b * (1 + (frame - 1) * 0.62)) for a, b in o], p, x, z, 0.018), share); self.add(slab(o, p + n * 0.008, x, z, 0.014), GLOW if lit else DARK, share, **({"glow": GLOW} if lit else {}))

    def tower(self, cx, cy, z0, eave, tip, r, R, share=None, sides=16, courses=6, seed=0.0, merlons=9, turn=0.0, foot=True):
        """A round tower: its drum, the parapet that stands out over it on stone corbels with its dark openings, its spire."""
        ro = r * 1.17; zb = eave - 0.098
        g = np.linspace(z0, zb + 0.02, 12); V = lathe((cx, cy, 0), (0, 0, 1), [(0, z0)] + [(r * (1.04 - 0.04 * (z - z0) / (eave - z0)), z) for z in g] + [(0, zb + 0.02)], seg=sides if sides < 10 else 24); V = outward(V)
        C = plaster(V[0], None, seed, z0 + 0.0 if foot else None, zb); a = np.arctan2(V[0][:, 0] - cx, -(V[0][:, 1] - cy)); C = mix(C, PLASTERDK, smoothstep(0.75, 1.0, a) * smoothstep(3.1, 2.6, a) * 0.75); self.add(V, C, share)
        self.stone(lathe((cx, cy, 0), (0, 0, 1), [(0, zb), (r * 1.02, zb), (ro * 1.02, zb + 0.022), (ro * 1.02, zb + 0.036), (0, zb + 0.036)], seg=sides if sides < 10 else 20), share)
        V = outward(lathe((cx, cy, 0), (0, 0, 1), [(0, zb + 0.03), (ro, zb + 0.032), (ro, zb + 0.065), (ro, eave + 0.004), (0, eave + 0.006)], seg=sides if sides < 10 else 24)); self.add(V, mix(plaster(V[0], None, seed + 1), PLASTERDK, smoothstep(eave - 0.03, eave - 0.01, V[0][:, 2]) * 0.8), share)
        for i in range(merlons):
            q = turn + 2 * math.pi * (i + 0.5) / merlons; n = np.array((math.sin(q), -math.cos(q), 0)); x = (math.cos(q), math.sin(q), 0); rr = ro * (math.cos(math.pi / sides) if sides < 10 else 1)
            self.add(box(np.array((cx, cy, eave - 0.022)) + n * (rr - 0.002), (r * 0.125, 0.008, 0.021), x, n), DARK, share)
            q += math.pi / merlons; n = np.array((math.sin(q), -math.cos(q), 0)); x = (math.cos(q), math.sin(q), 0); self.stone(box(np.array((cx, cy, zb - 0.006)) + n * r * 1.04, (r * 0.13, r * 0.11, 0.02), x, n), share)
        self.spire(cx, cy, eave, tip, R, share, courses, sides if sides < 10 else 14, turn)

    def spire(self, cx, cy, z0, z1, R, share, courses=6, sides=14, turn=0.0):
        """Courses of tiles, each standing out over the one below it, flared at the eave; each tile a tone of its own."""
        z = z0 + (z1 - z0) * np.linspace(0, 1, courses + 1) ** 0.94; r = lambda t: R * (1 - (t - z0) / (z1 - z0)) * (1 + 0.1 * smoothstep(0.3, 0.0, (t - z0) / (z1 - z0))); V, F, C = [], [], []; at = 0
        for i in range(courses):
            f = math.pi / sides * (i % 2 if sides > 9 else 1); per = 1 if sides > 9 else 3; a = np.linspace(0, 2 * math.pi, sides + 1) + f + turn; ring = lambda q, zz: np.stack([cx + q * np.sin(a), cy - q * np.cos(a), np.full(len(a), zz)], 1)
            lo, hi, un = ring(r(z[i]) + 0.007, z[i] - 0.004), ring(max(r(z[i + 1]), 0.0015), z[i + 1] + 0.003), ring(r(z[i]) - 0.012, z[i] - 0.002)
            for j in range(sides):
                n = unit(math.sin(a[j] + math.pi / sides), -math.cos(a[j] + math.pi / sides), 0.55)
                for q in range(per):
                    s, e = q / per, (q + 1) / per; l0, l1, h0, h1, u0, u1 = (A[j] + (A[j + 1] - A[j]) * g for A in (lo, hi, un) for g in (s, e)); t = ramp(np.array([n @ SUN + self.rs.uniform(-0.2, 0.2)]), [(-0.45, TILEDP), (0.0, TILEDK), (0.42, TILE), (0.95, TILELT)])[0]
                    V += [l0, l1, h1, h0, u0, u1, l1, l0]; C += [t * 0.72, t * 0.72, t, t] + [srgb(TILEDP)] * 4; F += [[at, at + 1, at + 2, at + 3], [at + 4, at + 5, at + 6, at + 7]]; at += 8
        self.sheet(np.array(V), F, np.array(C), share, (cx, cy, z0 - R), True)
        self.add(lathe((cx, cy, z0), (0, 0, 1), [(0, -0.002), (R * 1.02, -0.002), (R * 0.5, 0.01), (0, 0.01)], seg=sides), TILEDP, share); self.add(ell((cx, cy, z1 + 0.006), (0.0075, 0.0075, 0.011), sub=1), TILEDP, share)

    def sheet(self, V, F, C, share, inner, tiled=False):
        """An open skin of flat pieces, its faces turned away from a place inside; tiled: every second face is a tile's underside and looks down."""
        c = np.array(inner, float); F = [f if np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) @ (np.array((0, 0, -1.0)) if tiled and i % 2 else V[f].mean(0) - c) > 0 else f[::-1] for i, f in enumerate(F)]; self.n += 1; m.tint(self.k, f"p{self.n}", (V, F), C, "body", share=share, surface="shell")

    def wall(self, a, b, z0, z1, n, seed, nu=26, nv=16):
        """A stretch of plastered wall from a to b with its battlements on a row of stone brackets."""
        a, b, n = np.array((*a, 0.0)), np.array((*b, 0.0)), unit(*n, 0.0); u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); P = a + (b - a) * u.ravel()[:, None] + np.outer(z0 + (z1 - z0) * v.ravel(), (0, 0, 1)); F = [[j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i] for j in range(nv - 1) for i in range(nu - 1)]
        C = plaster(P, None, seed, z0 - 0.02, z1 - 0.05); C = mix(C, PLASTERDK, 0.75 if n[0] > 0.5 else 0.0); self.sheet(P, F, C, None, P.mean(0) - n)
        L = np.linalg.norm(b - a); x = (b - a) / L; mid = (a + b) / 2; up = np.array((0, 0, 1.0)); self.stone(box(mid + n * 0.004 + up * (z1 - 0.026), (L / 2, 0.03, 0.026), x, n)); cnt = int(L / 0.076)
        for i in range(cnt):
            p = a + x * L * (i + 0.5) / cnt; self.stone(box(p + n * 0.014 + up * (z1 + 0.022), (L / cnt * 0.31, 0.016, 0.026), x, n)); self.stone(box(p + n * 0.012 + up * (z1 - 0.062), (L / cnt * 0.2, 0.014, 0.014), x, n))

    def ivy(self, path, size, cnt, seed, wide=0.035, share=None):
        """Ivy up a wall: path a list of (place, way out); dark below, light on top, thinning toward its end."""
        rs = np.random.RandomState(seed); P = np.array([p for p, _ in path], float); N = np.array([n for _, n in path], float); self.add(outward(tube([p + unit(*n) * 0.005 for p, n in zip(P, N)], np.linspace(0.009, 0.004, len(P)), seg=6, per=3)), IVYDK, share, surface="leaf")
        for i in range(cnt):
            t = (i / cnt) ** 1.15 * (len(P) - 1); j = min(int(t), len(P) - 2); f = t - j; n = unit(*(N[j] * (1 - f) + N[j + 1] * f)); x = unit(*np.cross((0, 0, 1), n)); w = wide * (1 - 0.55 * i / cnt); p = P[j] * (1 - f) + P[j + 1] * f + x * rs.uniform(-w, w) + np.array((0, 0, rs.uniform(-0.02, 0.02))) + n * rs.uniform(0.008, 0.016)
            q = rs.uniform(-1.0, 1.0) + math.pi * (rs.uniform() < 0.4); z = np.array((0, 0, 1.0)); ex = x * math.cos(q) + z * math.sin(q); ez = unit(*(-x * math.sin(q) + z * math.cos(q) + n * 0.35)); s = size * rs.uniform(0.75, 1.15) * (1 - 0.35 * i / cnt)
            self.add(slab([(a * s, b * s) for a, b in tu.IVY_LEAF], p - ez * s * 0.5, ex, ez, 0.005), (IVY, IVYLT, IVY, IVYDK)[rs.randint(4)], share, surface="leaf")

    def crag(self, c, r, seed, share=None, n=15, turn=(0, 0, 0), rim=0.0055, dark=0.0, floor=None):
        """A great piece of rock, cut in a few faces, its edges worn pale."""
        def look(P, N, K):
            q = np.random.RandomState(seed).uniform(-1, 1, len(K)); C = ramp(N @ SUN + 0.14 * q - dark, [(-0.8, ROCKDP), (-0.25, ROCKDK), (0.25, ROCK), (0.85, ROCKLT)]); return mix(C, MOSS, (N[:, 2] > 0.72) * (P[:, 2] > 0.36) * 0.75)
        L = ball(c, r, n, seed, turn, (0.88, 1.0)) + ([(np.array((0, 0, -1.0)), np.array((c[0], c[1], floor)))] if floor is not None else []); V, C = rimmed(L, look, srgb("#BDB09B"), rim, 0.0, 0.55); self.add(V, C, share)


def arch(half, n=9):
    a, b = half; r = b - a; return [(-a, -b), (a, -b)] + [(a * math.cos(t), r + a * 1.1 * math.sin(t)) for t in np.linspace(0, math.pi, n)]


def add_legs(c):
    for s in (1, -1):
        for bone, y, t in (("legR" if s > 0 else "legL", Y0, 1), ("hindR" if s > 0 else "hindL", Y1, 0)):
            x = X * s; full, half = of(bone, 0.92), of(bone, 0.45); q = 10 * s + t
            for i, (dx, dy, z, r, n, w, lean) in enumerate(((0.0, 0.0, 0.40, (0.128, 0.122, 0.135), 13, half, 0), (0.004, -0.004, 0.225, (0.103, 0.1, 0.215), 11, full, 0), (0.018, -0.01, 0.105, (0.122, 0.12, 0.118), 11, full, 0),      # crown, shank and foot
                                                            (0.062, -0.035, 0.29, (0.056, 0.066, 0.19), 9, half, 7), (-0.055, -0.048, 0.25, (0.058, 0.062, 0.2), 9, full, -5), (0.03, 0.058, 0.25, (0.082, 0.06, 0.2), 9, full, 4))):      # and the ribs that run down it
                c.crag((x + dx * s, y + dy, z), r, 100 + 100 * i + q, w, n, (0, lean * s, 25 * i), floor=0.0)
            for i in (-1, 0, 1):                                                                            # its toes
                g = 0.12 * s + i * 0.66; p = np.array((x + 0.02 * s + 0.112 * math.sin(g), y - 0.012 - 0.12 * math.cos(g), 0.042)); c.crag(p, (0.046, 0.062, 0.052), 700 + q * 5 + i, full, 14, (0, 0, math.degrees(g)), 0.004, dark=-0.12, floor=0.0)
    for i, (x, y, z, r) in enumerate(((0.0, -0.125, 0.285, (0.27, 0.12, 0.06)), (0.02, 0.12, 0.29, (0.28, 0.12, 0.07)), (-0.1, 0.0, 0.26, (0.17, 0.16, 0.085)), (0.12, 0.02, 0.255, (0.16, 0.16, 0.085)))):      # the crag's own underside, between them
        c.crag((x, y, z), r, 800 + i, None, 15, dark=0.12)


def add_walls(c):
    F, B = Y0 - 0.02, Y1 + 0.02; W = X + 0.01
    c.wall((-X, F), (X, F), FOOT, WALL, (0, -1), 0.3, 40, 22); c.wall((W, Y0), (W, Y1), FOOT, WALL - 0.03, (1, 0), 1.7); c.wall((X, B), (-X, B), FOOT, WALL - 0.03, (0, 1), 2.9); c.wall((-W, Y1), (-W, Y0), FOOT, WALL - 0.03, (-1, 0), 4.1)
    c.stone(box((0, 0, WALL - 0.075), (X, 0.21, 0.03)))
    for (x, y, z0, e, tip, r, R, sd) in ((-X, Y0, 0.47, 0.86, 1.075, 0.083, 0.122, 1.0), (X, Y0, 0.47, 0.93, 1.165, 0.092, 0.135, 2.0), (X, Y1, 0.47, 0.845, 1.045, 0.08, 0.118, 3.0), (-X, Y1, 0.47, 0.90, 1.12, 0.078, 0.115, 4.0)):
        c.tower(x, y, z0, e, tip, r, R, seed=sd)
        for g in ((-0.05, 1.5, 3.1) if y < 0 else (1.55, 3.1, -1.6)):
            n = np.array((math.sin(g), -math.cos(g), 0)); c.window(np.array((x, y, e - 0.165)) + n * r * 1.0, n, (0.017, 0.032))
    on = lambda x, y, r: (lambda a, z: (np.array((x + r * math.sin(a), y - r * math.cos(a), z)), np.array((math.sin(a), -math.cos(a), 0))))
    c.bricks(on(X, Y0, 0.093), ((-0.55, 0.70, 2, 0.62), (-0.3, 0.674, 1, 0.6), (0.5, 0.60, 2, 0.6), (0.2, 0.574, 2, 0.62), (0.9, 0.79, 1, 0), (-0.75, 0.555, 1, 0))); c.bricks(on(-X, Y0, 0.084), ((-0.3, 0.60, 2, 0.64), (0.0, 0.574, 2, 0.64), (0.6, 0.72, 1, 0), (-0.8, 0.69, 1, 0)))
    c.bricks(on(X, Y1, 0.081), ((1.2, 0.60, 2, 0.62), (0.9, 0.574, 2, 0.62), (1.7, 0.70, 1, 0)))
    front = lambda x, z: (np.array((x, F, z)), np.array((0, -1.0, 0))); c.bricks(front, ((-0.205, 0.535, 1, 0), (-0.215, 0.508, 1, 0), (0.17, 0.415, 1, 0.07), (0.205, 0.388, 1, 0), (0.0, 0.672, 1, 0), (0.165, 0.69, 1, 0)), 0.027)
    side = lambda y, z: (np.array((W, y, z)), np.array((1.0, 0, 0))); c.bricks(side, ((-0.08, 0.50, 2, 0.066), (-0.05, 0.472, 2, 0.066), (0.05, 0.62, 1, 0)), 0.03)
    for y in (-0.055, 0.025, 0.105): c.window((W, y, 0.60), (1, 0, 0), (0.014, 0.03), None, False, 1.4)
    for x in (-0.14, 0.0, 0.14): c.window((x, B, 0.58), (0, 1, 0), (0.024, 0.045))
    # the little turret that hangs out over the gate, between its eyes
    V = outward(lathe((0, F + 0.012, 0), (0, 0, 1), [(0, 0.625), (0.014, 0.63), (0.04, 0.665), (0.062, 0.71), (0.07, 0.745), (0, 0.745)], seg=12)); c.stone(V); c.tower(0, F + 0.012, 0.735, 0.845, 0.955, 0.066, 0.1, courses=4, seed=5.0, merlons=8, foot=False)


def add_hall(c):
    """The hall behind the front wall, under a ridged roof, and the keep that rises out of it, with a stair turret at its back."""
    y0, y1, z0, z1 = -0.19, 0.05, 0.795, 0.905; rs = c.rs
    c.add(box((0, (y0 + y1) / 2, 0.77), (0.235, 0.1, 0.045)), PLASTERDK); ym = (y0 + y1) / 2
    for s in (-1, 1):                                                                                      # its roof: tiles in courses, both ways down
        V, F, C = [], [], []; at = 0; n = unit(0, s * (z1 - z0), (y1 - y0) / 2)
        for i in range(5):
            a, b = i / 5, (i + 1) / 5; ya, yb = ym + s * (y1 - y0) / 2 * (1 - a) + s * 0.008, ym + s * (y1 - y0) / 2 * (1 - b); za, zb = z0 + (z1 - z0) * a, z0 + (z1 - z0) * b + 0.004
            for j in range(-1, 11):
                x0, x1 = np.clip(-0.26 + 0.052 * (np.array((j, j + 1)) + 0.5 * (i % 2)), -0.26, 0.26)
                if x1 - x0 < 0.004: continue
                t = ramp(np.array([n @ SUN + rs.uniform(-0.2, 0.2)]), [(-0.45, TILEDP), (0.0, TILEDK), (0.42, TILE), (0.95, TILELT)])[0]; V += [(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb), (x0, ya, za), (x1, ya, za), (x1, ya - s * 0.01, za - 0.008), (x0, ya - s * 0.01, za - 0.008)]; C += [t * 0.72, t * 0.72, t, t] + [srgb(TILEDP)] * 4; F += [[at, at + 1, at + 2, at + 3], [at + 4, at + 5, at + 6, at + 7]]; at += 8
        c.sheet(np.array(V), F, np.array(C), None, (0, ym, z0 - 0.3), True)
    for s in (-1, 1): c.add(hull([(s * 0.235, y0 + 0.01, z0), (s * 0.235, y1 - 0.01, z0), (s * 0.235, ym, z1 - 0.012), (s * 0.225, y0 + 0.01, z0), (s * 0.225, y1 - 0.01, z0), (s * 0.225, ym, z1 - 0.012)]), PLASTER)
    k = of("head", NOD); x, y, r = 0.055, 0.075, 0.152; c.tower(x, y, 0.72, 1.15, 1.42, r, 0.212, k, sides=8, courses=7, seed=6.0, merlons=16, turn=math.pi / 8, foot=False)
    for g in (0, math.pi / 2, math.pi, -math.pi / 2):
        n = np.array((math.sin(g), -math.cos(g), 0)); c.window(np.array((x, y, 0.985)) + n * r * 0.925, n, (0.024, 0.045), k)
    on = lambda a, z: (np.array((x, y, z)) + np.array((math.sin(a), -math.cos(a), 0)) * 0.151, np.array((math.sin(a), -math.cos(a), 0))); c.bricks(on, ((-0.42, 0.90, 1, 0), (0.36, 0.875, 1, 0), (1.2, 0.93, 1, 0), (1.9, 0.90, 1, 0)), 0.03, k)
    c.tower(x + 0.16, y + 0.1, 0.74, 1.215, 1.355, 0.044, 0.068, k, courses=4, seed=7.0, merlons=6, foot=False); c.tower(-0.155, 0.135, 0.72, 1.02, 1.215, 0.062, 0.092, None, courses=5, seed=8.0, merlons=7, foot=False); c.window((-0.155, 0.135 - 0.062, 0.86), (0, -1, 0), (0.013, 0.027))


EYES, HALF = ((-0.158, 0.583), (0.158, 0.583)), (0.057, 0.073)


def add_gate(c):
    F = Y0 - 0.02; z = np.array((0, 0, 1.0)); x = np.array((1.0, 0, 0)); n = np.array((0, -1.0, 0)); p = np.array((0, F, 0.362)); a, b = 0.082, 0.086
    c.add(slab(arch((a, b), 15), p + n * 0.004, x, z, 0.012), DARK); c.add(slab([(-a, -b), (-a * 0.1, -b), (-a * 0.1, b * 0.94), (-a * 0.55, b * 0.8), (-a, b * 0.1)], p + n * 0.007, x, z, 0.012), WOODDK)
    for i in range(9):                                                                                     # its stones, round the arch and down the sides
        t = math.pi * (i + 0.5) / 9; q = p + x * math.cos(t) * a * 1.16 + z * (b - a + math.sin(t) * a * 1.24); c.stone(box(q + n * 0.012, (0.0165, 0.014, 0.0145), (math.sin(t), 0, -math.cos(t)), n))
    for s in (1, -1):
        for i in range(3): c.stone(box(p + x * s * a * 1.17 + z * (-b + 0.018 + 0.036 * i) + n * 0.012, (0.0165, 0.014, 0.0165), x, n))
    P = [np.array((s * 0.225, F - 0.016, 0.372)) for s in (-1,)] + [np.array((q, F - 0.03, 0.418 + 0.058 * (1 - (q / 0.2) ** 2))) for q in (-0.19, -0.1, 0, 0.1, 0.19)] + [np.array((0.225, F - 0.016, 0.372))]
    V = tube(P, np.array([0.006, 0.0165, 0.02, 0.021, 0.02, 0.0165, 0.006]), seg=8, per=4); c.add(V, mix(flat(WOODDK, len(V[0])), "#6B4B37", smoothstep(-0.2, 0.7, (V[0][:, 2] - 0.418 - 0.058 * (1 - (V[0][:, 0] / 0.2) ** 2)) / 0.02)), surface="shell")
    # the bridge: its jaw
    j = of("jaw", JAW); h0, h1 = np.array((0, F - 0.004, 0.277)), np.array((0, F - 0.232, 0.243)); d = h1 - h0; dn = unit(*np.cross(x, d)); dn = dn * np.sign(dn[2])
    for i in range(6):
        c.add(box((h0 + h1) / 2 + x * (i - 2.5) * 0.037, (0.0172, np.linalg.norm(d) / 2 * (1 + 0.012 * (i % 2)), 0.011), x, unit(*d)), (WOOD, WOODLT, WOOD, "#7B5638", WOODLT, WOOD)[i], j)
    for f in (0.24, 0.9): c.add(box(h0 + d * f + dn * 0.01, (0.112, 0.012, 0.007), x, unit(*d)), WOODDK, j)
    for s in (1, -1):
        A, B = np.array((s * 0.125, F - 0.034, 0.444)), h1 - d * 0.1 + x * s * 0.1 + dn * 0.014; L = B - A; cnt = 8; w = unit(*L); u = unit(*np.cross(w, x))
        for i in range(cnt):
            t = (i + 0.5) / cnt; q = A + L * t; e = u if i % 2 else unit(*np.cross(w, u)); V, G = torus((0, 0, 0), (0, 0, 1), 0.0105, 0.0042, seg=10, rseg=5); V = q + np.outer(V[:, 0] * 1.75, w) + np.outer(V[:, 1], np.cross(w, e)) + np.outer(V[:, 2], e); c.add((V, G), IRON, of("jaw", JAW * t), surface="metal")
    for ex, ez in EYES:                                                                                      # the deep stone frames of its eyes
        q = np.array((ex, F, ez)); c.stone(slab([(u * 1.36, v * 1.24 + 0.002) for u, v in arch(HALF, 13)], q + n * 0.002, x, z, 0.03)); c.add(slab([(u * 1.08, v * 1.05) for u, v in arch(HALF, 13)], q + n * 0.0135, x, z, 0.009), DARK); c.stone(box(q + n * 0.02 - z * HALF[1] * 1.14, (HALF[0] * 1.55, 0.022, 0.011), x, n), None, (STONEDK, STONE, "#CFCBB8"))


def lay_eyes(k):
    O = np.array(arch(HALF, 15)); O = np.vstack([np.linspace(a, b, 8)[:-1] for a, b in zip(O, np.roll(O, -1, 0))]); F = Y0 - 0.02 - 0.0195

    def pane(u, v):
        r = np.hypot(u * 0.95, (v + 0.12) * 0.8); C = ramp(r, [(0, HOT), (0.3, HOT), (0.72, GLOW), (1.05, EDGE)]); return mix(C, EDGE, (np.abs(u) < 0.055) * 0.75)

    def lay(state):
        shut = state in ("Shut", "Squeeze", "Smile"); f = eye_look(state, pane, srgb("#7A563C"), srgb(DARK), line=0.17)
        for i, (x, z) in enumerate(EYES):
            s = 1 if x > 0 else -1; o = O.copy()
            if state == "Fierce":                                                                       # the light burns under a slanting shutter
                o[:, 1] = np.minimum(o[:, 1], (0.2 + 0.5 * o[:, 0] * s / HALF[0]) * HALF[1])
            c = o.mean(0); R = 24; V = np.vstack([c + (o - c) * (q / R) for q in range(1, R + 1)] + [c]); n = len(o); G = [[(q - 1) * n + a, (q - 1) * n + (a + 1) % n, q * n + (a + 1) % n, q * n + a] for q in range(1, R) for a in range(n)] + [[R * n, (a + 1) % n, a] for a in range(n)]
            P = np.stack([x + V[:, 0], np.full(len(V), F), z + V[:, 1]], 1); G = [g if np.cross(P[g[1]] - P[g[0]], P[g[2]] - P[g[0]])[1] < 0 else g[::-1] for g in G]; u, v = V[:, 0] * s / HALF[0], V[:, 1] / HALF[1]; C = pane(u, v) if not shut else f(u, v)
            m.tint(k, f"eye{i}", (P, G), C, "body", surface="shell", **({} if shut else {"glow": GLOW}))
    c_.eye_states(k, lay)


def add_ivy(c):
    F = Y0 - 0.02; on = lambda x, y, r: (lambda a, z: (np.array((x + r * math.sin(a), y - r * math.cos(a), z)), np.array((math.sin(a), -math.cos(a), 0))))
    R, L, B = on(X, Y0, 0.095), on(-X, Y0, 0.086), on(X, Y1, 0.083); fr = lambda x, z: (np.array((x, F, z)), np.array((0, -1.0, 0))); k = of("head", NOD); K = on(0.055, 0.075, 0.151)
    c.ivy([R(-0.35, 0.47), R(-0.1, 0.55), R(0.25, 0.63), R(0.1, 0.70), R(0.45, 0.78)], 0.05, 26, 1, 0.055); c.ivy([L(-0.35, 0.47), L(-0.1, 0.54), L(-0.45, 0.62), L(-0.1, 0.70)], 0.046, 20, 2, 0.05); c.ivy([R(1.0, 0.45), R(1.3, 0.53), R(1.1, 0.62)], 0.046, 14, 3, 0.05)
    c.ivy([fr(0.245, 0.33), fr(0.235, 0.40), fr(0.245, 0.47), fr(0.255, 0.54)], 0.046, 20, 4, 0.045); c.ivy([fr(-0.225 - 0.03, 0.33), fr(-0.215 - 0.03, 0.40), fr(-0.225 - 0.03, 0.46)], 0.044, 13, 5, 0.035); c.ivy([B(1.5, 0.46), B(1.8, 0.54), B(1.5, 0.62), B(1.7, 0.69)], 0.044, 16, 6, 0.05)
    c.ivy([K(0.62, 0.80), K(0.5, 0.87), K(0.72, 0.94), K(0.55, 1.0)], 0.044, 17, 7, 0.045, k); c.ivy([fr(0.255, 0.735), fr(0.235, 0.70), fr(0.245, 0.655)], 0.04, 9, 8, 0.03); c.ivy([(np.array((X + 0.01, 0.03, 0.34)), (1, 0, 0)), (np.array((X + 0.01, 0.0, 0.42)), (1, 0, 0)), (np.array((X + 0.01, 0.03, 0.5)), (1, 0, 0))], 0.046, 13, 9, 0.05); c.ivy([(np.array((0.05, Y1 + 0.022, 0.34)), (0, 1, 0)), (np.array((0.0, Y1 + 0.022, 0.44)), (0, 1, 0)), (np.array((0.05, Y1 + 0.022, 0.54)), (0, 1, 0)), (np.array((0.02, Y1 + 0.022, 0.64)), (0, 1, 0))], 0.048, 20, 10, 0.06)


def cetatoare(src, out):
    k = Kit(src, coat="shell"); c = Castle(k)
    add_legs(c); add_walls(c); add_hall(c); add_gate(c); add_ivy(c)
    u_.build(k, None, voxel=0.02, smooth=1)
    lay_eyes(k); k.export(out)


if __name__ == "__main__":
    cetatoare(*args())
