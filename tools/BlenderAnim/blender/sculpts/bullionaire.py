# Bullionaire (No. 3000 of our own, grown from Gholdengo) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/bullionaire.py -- <the export's Bullionaire.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/3000-Bullionaire.jpg) and its three-view sheet: the figure rolled from coins
# has let go of them, and what was inside shows: a ghost the colour of verdigris that wears its hoard. A gown of coins linked
# like scales, parted in front over a body of mist; a helm with two lights in it; steel arms with claws; it stands on stacks
# of coins; and over its head, which a player must see first, hangs a crown built of coins.
# Drawn slender: here it is a third thicker, its helm half as large again, its crown a quarter larger, and its stacks a third lower, so that a
# face can be found at the game's size.
# For others: `Hoard` (coins in three metals, any number in one mesh: `coin` with a rim and a sunk face, `stack` a pile whose
# coins sit askew), `Helm` (a surface round a head by bearing and height, for plates, trims and the void behind them).
# Joints: body (0, 0, 0.44), arm (0.075, 0, 0.54), head (0, 0, 0.58), leg (0.045, 0, 0.32), which carry nothing.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, sheet, hull, lathe, loop, srgb, unit, spline, smoothstep, inside, axes, outward, sibling, args

ho = sibling("hoarsteed")
ramp, Bird, cutout, so, ex, tone = ho.ramp, ho.Bird, ho.cutout, ho.so, ho.ex, ho.tone
ease = sibling("aurelias").ease

#          rim, face, edge
METALS = (("#C5A453", "#997535", "#614723"), ("#949693", "#6D6F6E", "#484A49"), ("#A06F4D", "#7B4F34", "#4D3120"))
GOLD = ("#A6803B", "#D6B66C", "#624823")
STEEL = ("#5C5F60", "#92969A", "#36393A")
LINING = "#5B4426"
GHOST, PALE, DEEP = "#7CB8AA", "#A3D6CA", "#4C8276"
VOID, INK = "#0D1A1B", "#0A1213"


class Hoard:
    """Coins gathered into one mesh, each of one metal: a raised rim, a sunk face, a milled dark edge."""

    def __init__(self, b, seed=1, share=(0.62, 0.21, 0.17)):
        self.b, self.rs, self.share, self.V, self.F, self.C, self.n = b, np.random.RandomState(seed), share, [], [], [], 0

    def pick(self):
        return int(np.searchsorted(np.cumsum(self.share), self.rs.rand()))

    def _put(self, V, F, C):
        self.V.append(V); self.F += [[q + self.n for q in f] for f in F]; self.C.append(C); self.n += len(V)

    def coin(self, c, n, r, thick=0.0075, metal=None, seg=13, up=(0, 0, 1), long=1.0):
        """One coin: c the middle of its face, n the way that looks; long stretches it along up."""
        c, n = np.array(c, float), unit(*n); y = np.array(up, float) - n * (np.array(up, float) @ n); y = unit(*y) if np.linalg.norm(y) > 1e-3 else axes(n)[0]; x = np.cross(y, n); m = METALS[self.pick() if metal is None else metal]
        a = np.linspace(0, 2 * math.pi, seg, endpoint=False) + self.rs.rand(); o = x * np.cos(a)[:, None] + y * np.sin(a)[:, None] * long; g = self.rs.uniform(0.9, 1.08); rim, face, edge = (srgb(q) * g for q in m)
        R = [(1.0, -thick, edge * 0.8), (1.0, -thick * 0.15, edge), (1.0, -thick * 0.15, rim), (0.93, 0.0, rim * 1.06), (0.76, 0.0, rim), (0.7, -thick * 0.24, face * 0.72), (0.62, -thick * 0.24, face)]
        V = np.vstack([c + o * r * k + n * h for k, h, _ in R] + [(c - n * thick * 0.24)[None]]); C = np.vstack([np.tile(q, (seg, 1)) for *_, q in R] + [(face * 1.12)[None]]); F = []
        for i in (0, 2, 3, 4, 5):
            F += [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for j in range(seg)]
        F += [[6 * seg + j, 6 * seg + (j + 1) % seg, 7 * seg] for j in range(seg)] + [list(range(seg))[::-1]]
        self._put(V, F, C)

    def stack(self, x, y, z0, r, n, h, metals, lean=0.0, seg=15, jit=0.1):
        """A pile of n coins h thick from z0 up, each a little askew; metals (share of the way up, metal)..."""
        p = np.array([x, y], float); d = self.rs.uniform(-1, 1, 2) * lean
        for i in range(n):
            q = p + d * i / max(n, 1) + self.rs.uniform(-1, 1, 2) * r * jit; m = next(m for t, m in metals if (i + 0.5) / n <= t); g = self.rs.uniform(0.9, 1.08); rim, face, edge = (srgb(k) * g for k in METALS[m]); top = i == n - 1; z = z0 + i * h; k = self.rs.uniform(0.95, 1.03)
            if top:
                self.coin((*q, z + h), (0, 0, 1), r, h * 0.96, m, seg, up=(0, 1, 0)); continue
            a = np.linspace(0, 2 * math.pi, seg, endpoint=False) + self.rs.rand(); o = np.stack([np.cos(a), np.sin(a)], 1) * r * k; V, C = [], []
            for s, u, c in ((0.94, 0.0, edge * 0.55), (1.0, 0.16, edge), (1.0, 0.62, face), (1.0, 0.86, rim), (0.92, 1.0, rim * 0.9)):
                V.append(np.column_stack([q[0] + o[:, 0] * s, q[1] + o[:, 1] * s, np.full(seg, z + h * u)])); C.append(np.tile(c, (seg, 1)))
            F = [[j * seg + t, j * seg + (t + 1) % seg, (j + 1) * seg + (t + 1) % seg, (j + 1) * seg + t] for j in range(4) for t in range(seg)] + [list(range(seg))[::-1], [4 * seg + t for t in range(seg)]]
            self._put(np.vstack(V), F, np.vstack(C))

    def done(self, name, bone):
        self.b.add(name, (np.vstack(self.V), self.F), None, bone, tint=np.clip(np.vstack(self.C), 0, 1), fuse=False, surface="metal"); self.V, self.F, self.C, self.n = [], [], [], 0


def metal(b, name, shape, tones, bone, **kw):
    V, F = outward(shape); b.add(name, (V, F), None, bone, tint=tone(V, F, tones), fuse=False, surface="metal", **kw)


# ==== the stacks it stands on ===================================================================================================
def add_stacks(b):
    H = Hoard(b, 3); G, S_, U = 0, 1, 2
    for x, y, r, n, m, lean in ((-0.052, -0.03, 0.0385, 19, ((0.22, U), (0.4, S_), (1, G)), 0.012), (0.012, -0.066, 0.0385, 13, ((0.16, U), (1, G)), 0.01), (0.07, -0.012, 0.0385, 17, ((0.2, U), (0.32, G), (0.75, S_), (0.86, U), (1, S_)), 0.014), (0.0, 0.052, 0.0385, 20, ((0.3, G), (0.42, U), (1, G)), 0.012),
                                (0.108, -0.072, 0.036, 11, ((1, G),), 0.01), (-0.112, 0.008, 0.035, 7, ((0.4, G), (0.62, U), (1, S_)), 0.006), (0.132, 0.012, 0.034, 8, ((0.6, U), (1, S_)), 0.008), (-0.068, 0.062, 0.035, 10, ((0.3, S_), (1, U)), 0.008), (0.072, 0.07, 0.035, 12, ((0.5, G), (0.7, S_), (1, G)), 0.01), (-0.072, -0.088, 0.034, 4, ((0.5, U), (1, G)), 0.004)):
        H.stack(x, y, 0.0, r, n, 0.0112, m, lean)
    for p, n, m in (((0.05, -0.118, 0.0105), (0.05, -0.12, 1), U), ((-0.135, -0.062, 0.0245), (-0.35, -0.3, 1), G), ((0.158, -0.058, 0.0345), (0.75, -0.45, 0.55), G), ((-0.02, 0.112, 0.0105), (0.1, 0.1, 1), S_)):
        H.coin(p, n, 0.0325, 0.0105, m)
    H.done("stacks", "root")


# ==== the ghost =================================================================================================================
def add_ghost(b):
    b.add("mist", tube([(0, 0, 0.66), (0, 0.0, 0.6), (0.0, -0.002, 0.54), (0.004, -0.012, 0.45), (0.012, -0.024, 0.37), (0.022, -0.03, 0.3), (0.03, -0.022, 0.235), (0.036, -0.02, 0.17), (0.032, -0.026, 0.115)], [0.034, 0.036, 0.05, 0.056, 0.066, 0.06, 0.04, 0.021, 0.007], seg=20), GHOST, "body")
    b.add("mistb", tube([(0.03, -0.006, 0.31), (0.05, 0.01, 0.25), (0.036, 0.03, 0.2), (0.046, 0.036, 0.15)], [0.036, 0.024, 0.014, 0.004], seg=12), GHOST, "body")
    b.add("chest", ell((0, 0.0, 0.575), (0.09, 0.044, 0.035)), GHOST, "body")
    b.add("void", ell((0, -0.012, 0.694), (0.057, 0.057, 0.071)), VOID, "head"); b.add("voidneck", ell((0, 0.0, 0.64), (0.042, 0.04, 0.035)), GHOST, "head")
    for s, q in ((1, "R"), (-1, "L")):
        b.add(f"limb{q}", tube([(0.08 * s, 0, 0.582), (0.112 * s, 0.0, 0.535), (0.139 * s, -0.004, 0.487), (0.159 * s, -0.012, 0.455)], [0.026, 0.0235, 0.021, 0.02]), GHOST, f"arm{q}")
    # folds in it, drawn down and over to one side, and the light on their edges
    f = lambda P: np.sin(150 * (P[:, 0] - 0.35 * (0.45 - P[:, 2]) * (P[:, 2] < 0.45)) + 1.2 * np.sin(14 * P[:, 2]))
    b.paint(lambda P: 0.75 * inside(-(f(P) - 0.62), 0.22) * (P[:, 2] < 0.6), DEEP, on=["mist", "mistb"]); b.paint(lambda P: 0.7 * inside(f(P) + 0.62, 0.22) * (P[:, 2] < 0.6), PALE, on=["mist", "mistb"])
    b.paint(lambda P: 0.8 * smoothstep(0.235, 0.12, P[:, 2]), PALE, on=["mist", "mistb"])


def wisp(b, name, pts, r, bone, col=(DEEP, GHOST, PALE)):
    """A curl of its mist: round at the root, waved, drawn to a point."""
    n = len(pts); V, F = outward(tube(pts, r * np.interp(np.linspace(0, 1, n), [0, 0.3, 0.7, 1], [0.6, 1, 0.62, 0.08]), seg=9, per=5)); L = spline(pts, per=8); t = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1) / (len(L) - 1.0)
    b.add(name, (V, F), None, bone, tint=ramp(t, [(0, col[0]), (0.35, col[1]), (1, col[2])]), fuse=False, surface="skin")


# ==== the gown =================================================================================================================
SLIT = 14.0                                     # the bearing of the parting, where the front camera looks into it
ZT, ZH = 0.585, 0.215


def gown(a, z, lift=0.0):
    """The gown's outside by bearing (degrees from ahead toward +X) and height, wider and longer toward +X and behind."""
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float)); t = np.clip((ZT - z) / (ZT - ZH), 0, 1.2); r = np.radians(a)
    w = np.interp(t, [0, 0.12, 0.28, 0.5, 0.75, 1, 1.2], [0.074, 0.066, 0.068, 0.092, 0.127, 0.162, 0.19]); d = np.interp(t, [0, 0.12, 0.28, 0.5, 0.75, 1, 1.2], [0.05, 0.052, 0.056, 0.075, 0.102, 0.13, 0.15])
    sweep = 0.05 * np.clip(np.sin(r - 0.25), 0, 1) ** 2 * t ** 2.2; back = 0.03 * np.clip(-np.cos(r), 0, 1) * t ** 2
    fold = 1 + 0.045 * np.sin(5 * r + 0.8) * t; x = np.sin(r) * (w * fold + sweep + lift); y = -np.cos(r) * (d * fold + back + lift); return np.stack([x, y, z], -1)


def parted(z):
    """The bearings between which the gown stands open at a height."""
    t = smoothstep(0.482, 0.25, np.asarray(z, float)); return SLIT - 3 - 37 * t, SLIT + 1 + 36 * t


def hem(a):
    """How low the gown hangs at a bearing."""
    r = math.radians(a); return ZH + 0.03 - 0.035 * max(math.sin(r - 0.2), 0) ** 2 + 0.012 * math.sin(4 * r)


def add_gown(b):
    def at(u, v):
        z = ZT - 0.005 + (0.245 - ZT) * v; lo, hi = parted(z); a = hi + 1.5 + (360 - (hi - lo) - 3) * u; return gown(a, z, -0.006)
    b.add("lining", outward(sheet(at, 61, 18, 0.007)), LINING, "body", fuse=False, surface="metal")
    H = Hoard(b, 11); z, i = ZT - 0.018, 0
    while z > ZH - 0.012:
        r = np.interp(z, [ZH, 0.4, ZT], [0.0325, 0.0275, 0.0215]); lo, hi = parted(z); open_ = z < 0.475; P = gown(np.linspace(0, 360, 181), z); per = np.linalg.norm(np.diff(P, axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(per)])
        A0, A1 = (hi + 0.5, lo - 0.5 + 360) if open_ else (SLIT, SLIT + 360); at_ = lambda a: np.interp(a % 360, np.linspace(0, 360, 181), cum) + (cum[-1] if a >= 360 else 0); s0, s1 = at_(A0), at_(A1); n = max(int(round((s1 - s0) / (r * 1.5))), 6); o = 0.5 * (i % 2)
        S = s0 + (s1 - s0) * ((np.arange(n + (0 if not open_ or i % 2 else 1)) + o) / n)
        for k in S:
            a = float(np.interp(k % cum[-1], cum, np.linspace(0, 360, 181)))
            if z < hem(a) - 0.004:
                continue
            p = gown(a, z, 0.003); h = 1e-3; du, dz = gown(a + 0.5, z) - gown(a - 0.5, z), gown(a, z - 0.004) - gown(a, z + 0.004); m = unit(*np.cross(dz, du)); m = m if m @ np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0]) > 0 else -m; down = unit(*dz); m = unit(*(m + 0.3 * -down + 0.05 * H.rs.uniform(-1, 1, 3)))      # each lifts its lower edge over the next
            H.coin(p + down * r * 0.25 + m * 0.0065, m, r * H.rs.uniform(0.95, 1.06), 0.0075, up=-down, long=1.08)
        z -= r * 0.92; i += 1
    H.done("gown", "body")


def add_mantle(b):
    """The broad collar, high behind the neck, its rims of gold, and a necklace of coins with a great one in the middle."""
    def col(u, v):
        r = 2 * math.pi * u + math.pi; back = np.clip(-np.cos(r), 0, 1); front = np.clip(np.cos(r), 0, 1); R = 0.046 + (0.058 + 0.004 * front) * v; x = np.sin(r) * R * (1.02 + 0.14 * v); y = -np.cos(r) * R * (0.74 + 0.1 * front * v) + 0.004
        return np.stack([x, y, 0.622 + 0.045 * back ** 1.3 * (0.25 + 0.75 * v) - 0.034 * v ** 1.2 * (1 - 0.75 * back) - 0.03 * front ** 2 * v], -1)
    metal(b, "collar", sheet(col, 49, 8, 0.008), STEEL, "body")
    u = np.linspace(0, 1, 40, endpoint=False)
    for nm, v, r in (("outer", 1.0, 0.0085), ("inner", 0.0, 0.0062)):
        metal(b, "rim" + nm, loop(col(u, np.full(40, v)), r, seg=8, per=1), GOLD, "body")
    yoke = lambda u, v: (col(0.24 - 0.48 * u, np.ones_like(u)) * (1 - v)[..., None] + gown(np.degrees(2 * math.pi * (0.24 - 0.48 * u) + math.pi), np.full_like(v, 0.566), 0.009) * v[..., None])
    metal(b, "yoke", sheet(yoke, 25, 5, 0.008), STEEL, "body")                 # the plate that closes the back under it
    H = Hoard(b, 21)
    for a, m in ((-68, 0), (-46, 1), (-24, 0), (24, 1), (46, 0), (68, 0)):
        q = (a / 360 + 0.5) % 1.0; p = col(np.array([q]), np.array([0.55]))[0]; H.coin(p + (0, -0.0105, 0.0155), (math.sin(math.radians(a)) * 0.6, -0.75, 0.75), 0.0175, 0.008, m)
    H.coin((0, -0.1, 0.572), (0, -1, 0.28), 0.0275, 0.011, 0); H.done("necklace", "body")


def add_arms(b):
    for s, q in ((1, "R"), (-1, "L")):
        A = f"arm{q}"; m = np.array([s, 1, 1.0]); d = unit(0.55, -0.05, -0.83)
        # a cap of steel over the shoulder, and the sleeve: three falls of coins
        o = np.array([0.098, 0.0, 0.59]); V, F = ell(o * m, (0.041, 0.04, 0.034), rot=(0, 28 * s, 0), sub=3); metal(b, "cap" + q, (V, F), STEEL, A)
        e1, e2 = axes(d); ring = [o + d * 0.012 + (e1 * math.cos(t) + e2 * math.sin(t)) * 0.0425 for t in np.linspace(0, 2 * math.pi, 18, endpoint=False)]; metal(b, "caprim" + q, loop(np.array(ring) * m, 0.0062, seg=7, per=1), GOLD, A)
        H = Hoard(b, 31 + (s > 0))
        for j, (l, R, n) in enumerate(((0.024, 0.041, 9), (0.044, 0.049, 10), (0.064, 0.057, 11))):
            for i in range(n):
                t = 2 * math.pi * (i + 0.5 * (j % 2)) / n; w = e1 * math.cos(t) + e2 * math.sin(t); c = o + d * l + w * R
                if c[0] < 0.066:                                          # none within the gown
                    continue
                H.coin(c * m, unit(*(w - d * 0.02 + np.array([0, 0, 0.35]))) * m, 0.0195, 0.0075, up=-d * m, long=1.1)
        H.done("sleeve" + q, A)
        # the forearm: a vambrace of steel edged in gold
        el, wr = np.array([0.153, -0.01, 0.462]), np.array([0.222, -0.04, 0.382]); f = unit(*(wr - el)); L = np.linalg.norm(wr - el); V, F = lathe(el * m, f * m, [(0, -0.012), (0.021, -0.012), (0.0285, -0.004), (0.0265, L * 0.4), (0.019, L * 0.92), (0.0205, L), (0, L)], seg=12); metal(b, "vambrace" + q, (V, F), STEEL, A)
        x, y = axes(f)
        for nm, l, r in (("a", -0.004, 0.0285), ("b", L * 0.98, 0.0215)):
            metal(b, f"cuff{nm}{q}", loop(np.array([el + f * l + (x * math.cos(t) + y * math.sin(t)) * r for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)]) * m, 0.0055, seg=7, per=1), GOLD, A)
        for g in (0.6, -0.6):                                              # two ribs of gold down it
            w = unit(0.55, -0.75, 0.3); w = unit(*(w - f * (w @ f))); v = np.cross(f, w); w = w * math.cos(g) + v * math.sin(g); metal(b, f"rib{q}{g}", tube(np.array([el + f * L * k + w * r for k, r in ((0.02, 0.0285), (0.4, 0.0268), (0.9, 0.0195))]) * m, [0.0042, 0.0042, 0.0036], seg=6, per=2), GOLD, A)
        # the hand: a palm of plates and five hooked fingers, gold at the knuckles and the claws
        side = unit(0.62, 0.72, 0.1); side = unit(*(side - f * (side @ f))); up = np.cross(f, side); h = lambda a, u, l: (wr + side * a + up * u + f * l) * m
        metal(b, "palm" + q, hull([h(a, u, l) for a, u, l in ((-0.014, -0.011, 0.0), (0.014, -0.011, 0.0), (-0.014, 0.011, 0.0), (0.014, 0.011, 0.0), (-0.024, -0.01, 0.034), (0.024, -0.01, 0.034), (-0.024, 0.01, 0.034), (0.024, 0.01, 0.034), (0.0, 0.014, 0.02), (-0.018, 0.0, 0.044), (0.018, 0.0, 0.044))]), STEEL, A)
        for i, (a, fan, k) in enumerate(((-0.0215, -0.42, 0.94), (-0.0075, -0.12, 1.06), (0.0075, 0.14, 1.04), (0.0215, 0.44, 0.9))):
            r0 = wr + side * a + f * 0.036; v = unit(*(f + side * fan)); r1 = r0 + v * 0.036 * k + up * 0.009; w = unit(*(v - up * 0.75)); r2 = r1 + w * 0.03 * k; tip = r2 + unit(*(v - up * 1.9)) * 0.04 * k
            metal(b, f"fing{q}{i}", tube(np.array([r0, r1, r2]) * m, [0.0088, 0.0078, 0.0072], seg=7, per=1), STEEL, A); metal(b, f"knuck{q}{i}", ell(r0 * m, (0.0112, 0.0112, 0.0112), sub=1), GOLD, A); metal(b, f"joint{q}{i}", ell(r1 * m, (0.0098, 0.0098, 0.0098), sub=1), GOLD, A)
            metal(b, f"claw{q}{i}", tube(np.array([r2 - w * 0.006, r2 + (tip - r2) * 0.45 + w * 0.006, tip]) * m, [0.0088, 0.0064, 0.0008], seg=7, per=2), GOLD, A)
        r0 = wr - side * 0.022 + f * 0.012; v = unit(*(f * 0.75 - side * 0.7 - up * 0.35)); r1 = r0 + v * 0.03; metal(b, "thumb" + q, tube(np.array([r0, r1]) * m, [0.009, 0.0078], seg=7, per=1), STEEL, A); metal(b, "thumbc" + q, tube(np.array([r1 - v * 0.004, r1 + unit(*(f - up * 0.6)) * 0.018, r1 + unit(*(f - up * 0.9 + side * 0.3)) * 0.042]) * m, [0.009, 0.0068, 0.0008], seg=7, per=2), GOLD, A)


# ==== the helm =================================================================================================================
class Helm:
    """A surface round a head: bearing in degrees from ahead toward +X, height in metres; it closes over the crown and hangs
    straight, a little flared, below the middle."""
    C, R = np.array([0, -0.006, 0.7]), np.array([0.0695, 0.0755, 0.078])

    def __call__(self, a, z, lift=0.0):
        a, z, lift = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float), np.asarray(lift, float)); t = (z - self.C[2]) / self.R[2]; k = np.where(t > 0, np.sqrt(np.clip(1 - np.clip(t, 0, 0.9999) ** 2, 0, 1)), 1 - 0.05 * np.clip(-t, 0, 1.2)); r = np.radians(a)
        return np.stack([self.C[0] + np.sin(r) * (self.R[0] * k + lift), self.C[1] - np.cos(r) * (self.R[1] * k + lift), z + lift * np.clip(t, 0, 1) * 0.9], -1)

    def at(self, u, v, l):
        return self(np.ravel(u), np.ravel(v) / 1000.0, np.ravel(np.broadcast_to(l, np.shape(u))))


W = Helm()
#          the edge of the opening, from the nose out over an eye, round it and down the cheek's front (degrees, millimetres)
EDGE = [(6.5, 662), (7.5, 688), (13, 709), (24, 719), (36, 717), (46.5, 706), (49, 690), (44, 676), (33, 667), (25, 655), (23, 634), (24, 610)]


def add_helm(b):
    dome = lambda u, v: W(180 + 360 * u, 0.7772 - (0.7772 - 0.716) * (0.02 + 0.98 * v) ** 1.6)
    metal(b, "dome", sheet(dome, 41, 9, 0.008), STEEL, "head")
    nape = lambda u, v: W(56 + 248 * u, 0.722 + (0.644 - 0.722) * v, 0.0005 + 0.022 * np.clip(v - 0.62, 0, 1) ** 1.5 * np.clip(np.sin((u) * math.pi), 0, 1) * 4)
    metal(b, "nape", sheet(nape, 33, 8, 0.008), STEEL, "head")
    O = [(q, z) for q, z in EDGE]; brow = [(-u, z) for u, z in O[:7]][::-1] + O[:7]
    brow = [(-60, 690), (-60, 724)] + [(a, 724) for a in np.linspace(-50, 50, 9)] + [(60, 724), (60, 690)] + [(u, z) for u, z in O[:7]][::-1] + [(0, 652)] + [(-u, z) for u, z in O[:7]]
    V, F = cutout(W.at, brow, 0.0042, 0.008, 9.0); metal(b, "brow", (V, F), STEEL, "head")
    for s in (1, -1):
        G = [(60 * s, 722), (60 * s, 640), (48 * s, 618), (32 * s, 604)] + [(u * s, z) for u, z in O[6:]][::-1]
        V, F = cutout(W.at, G, 0.0042, 0.008, 9.0); metal(b, f"cheek{s}", (V, F), STEEL, "head")
        P = np.array(O + [(32, 603.5), (47, 617), (59, 639)], float); L = W(P[:, 0] * s, P[:, 1] / 1000, 0.0055); metal(b, f"trim{s}", tube(L, [0.0052] * len(L), seg=7, per=3), GOLD, "head")
        # the brow's flame of gold over each eye
        V, F = cutout(W.at, [(q * s, z) for q, z in ((9, 712), (24, 724), (31, 744), (36, 725), (48, 712), (36, 721), (24, 722))], 0.0072, 0.006, 9.0); metal(b, f"flame{s}", (V, F), GOLD, "head")
    V, F = cutout(W.at, [(-6.5, 654), (6.5, 654), (7.5, 700), (6, 735), (0, 742), (-6, 735), (-7.5, 700)], 0.0078, 0.006, 9.0); metal(b, "nasal", (V, F), GOLD, "head")
    band = [np.array([0, W.C[1] - (W.R[1] + 0.0045) * math.sin(-t), W.C[2] + (W.R[2] + 0.0045) * math.cos(t)]) for t in np.radians(np.linspace(-62, 88, 15))]
    metal(b, "crest", hull_strip(band, 0.0095), GOLD, "head")


def hull_strip(P, w):
    """A strap of rounded section over a helm's middle."""
    V, F = tube(P, [w] * len(P), seg=8, per=1); c = np.array([0, W.C[1], W.C[2]]); d = V - c; r = np.linalg.norm(d[:, 1:], axis=1, keepdims=True); base = np.array([np.linalg.norm((np.array(P)[:, 1:] - c[1:]), axis=1).mean()]); k = base + (r - base) * 0.42; V = V.copy(); V[:, 1:] = c[1:] + d[:, 1:] / r * k; return V, F


def add_crown(b):
    """The crown that hangs over it: a studded band, two rounds of coins leaning out, a peak of them in front, mist within."""
    c = np.array([0.0, -0.006, 0.0]); z0 = 0.793; R0 = 0.0685
    V, F = lathe(c + (0, 0, z0), (0, 0, 1), [(R0 - 0.007, 0.0), (R0 + 0.001, -0.002), (R0 + 0.0065, 0.0), (R0 + 0.0065, 0.004), (R0 + 0.002, 0.0065), (R0 + 0.0045, 0.022), (R0 + 0.0095, 0.0245), (R0 + 0.01, 0.0295), (R0 - 0.004, 0.0295), (R0 - 0.007, 0.0)], seg=36); metal(b, "band", (V, F), GOLD, "head")
    b.add("crownmist", lathe(c + (0, 0, z0), (0, 0, 1), [(0, 0.012), (R0 - 0.005, 0.01), (R0 - 0.004, 0.024), (0.045, 0.05), (0, 0.058)], seg=20), GHOST, "head", fuse=False, surface="skin")
    for i in range(12):
        t = 2 * math.pi * (i + 0.5) / 12; n = np.array([math.sin(t), -math.cos(t), 0]); metal(b, f"stud{i}", ell(c + (0, 0, z0 + 0.0145) + n * (R0 + 0.004), (0.0046, 0.0046, 0.0046), sub=1), ("#7A5826", "#C79A40", "#553C18"), "head")
    H = Hoard(b, 41, (0.62, 0.38, 0.0))
    for j, (z, R, r, n, tilt) in enumerate(((0.831, 0.0715, 0.0195, 12, 0.16), (0.853, 0.0775, 0.0188, 12, 0.2))):
        for i in range(n):
            t = 2 * math.pi * (i + 0.5 * j) / n; o = np.array([math.sin(t), -math.cos(t), 0]); high = 0.006 * math.cos(3 * t) if j else 0
            H.coin(c + o * (R + 0.003 * (j == 0)) + (0, 0, z + high), unit(*(o - (0, 0, tilt))), r, 0.0085, up=(0, 0, 1))
    for t, z, r, m in ((18, 0.868, 0.0205, 0), (18, 0.898, 0.022, 0), (-16, 0.879, 0.018, 1), (52, 0.879, 0.018, 1), (102, 0.879, 0.018, 0), (-62, 0.879, 0.018, 0), (150, 0.879, 0.018, 0), (-118, 0.879, 0.018, 0), (194, 0.881, 0.019, 1)):
        q = math.radians(t); o = np.array([math.sin(q), -math.cos(q), 0]); H.coin(c + o * (0.082 + 0.006 * (z > 0.89)) + (0, 0, z), unit(*(o - (0, 0, 0.2))), r, 0.0085, m)
    H.done("coins", "head")
    for i, (P, r) in enumerate((([(0.004, 0.0, 0.835), (0.014, 0.004, 0.868), (-0.004, 0.004, 0.9), (0.012, 0.0, 0.938)], 0.0235), ([(0.034, 0.014, 0.835), (0.044, 0.016, 0.868), (0.032, 0.012, 0.905)], 0.0165), ([(-0.03, 0.006, 0.835), (-0.044, 0.01, 0.862), (-0.034, 0.008, 0.9)], 0.0165), ([(-0.006, 0.03, 0.835), (0.006, 0.036, 0.872), (-0.008, 0.03, 0.915)], 0.018))):
        wisp(b, f"fire{i}", P, r, "head")


def bullionaire(src, out):
    k = Kit(src, coat="metal"); b = Bird(k)
    add_ghost(b); tree = b.skin(0.0065)
    add_stacks(b); add_gown(b); add_mantle(b); add_arms(b); add_helm(b); add_crown(b)
    def weigh(P, W_, bi):                                                 # the mist's end stays with the stacks
        t = smoothstep(0.33, 0.2, P[:, 2]); m = W_[:, bi["body"]] * t; W_[:, bi["body"]] -= m; W_[:, bi["root"]] += m; return W_
    k.weigh = weigh
    b.build(voxel=0.0072, smooth=4, band=0.006, wband=0.04)
    look = lambda u, v: ramp(np.hypot(u, v), [(0, "#FFFFFF"), (0.42, "#DFFFFB"), (0.75, "#74EAE4"), (1, "#36B7B8")])
    p, n = np.array([0.0255, -0.057, 0.691]), unit(0.42, -0.9, 0.0); round_ = [(-1.0, 0.0), (-0.72, 0.62), (0.0, 0.92), (0.74, 0.72), (1.0, 0.08), (0.7, -0.66), (0.0, -0.92), (-0.7, -0.66)]
    from mathutils.bvhtree import BVHTree
    P, F, _ = k.surfaces[k.name]; skin = BVHTree.FromPolygons(P.tolist(), F)
    ex.eyes_of(b, skin, p, n, (0.0215, 0.0192), round_, [(None, look, (0.4, 0.95, 0.92))], "#123A3C", brow=(0.2, 0.42), line=0.3, rim=1.2, shut="#5FD8D2")
    for o in k.arm.children:
        if o.type == "MESH":
            ease(o, {"arm": 0.62})
    k.export(out)


if __name__ == "__main__":
    bullionaire(*args())
