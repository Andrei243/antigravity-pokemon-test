# Ziggurak (No. 2805 of our own, grown from Stakataka) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ziggurak.py -- <the export's Ziggurak.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2805-Ziggurak.jpg) and its three views: Stakataka's wall grown into a
# ziggurat: a broad battered base bound in iron, an arched gate with a barred double door and a step before it, over it
# five tiers each set back from the one below, carved cornices, a small chamber and a pointed lantern on top; between one
# tier and the next a black gap out of which amber eyes look, on every side; it stands high on four piers of the same
# stone at its corners, open ground between them, each hooped with riveted iron and shod with iron toes. The eyes are
# amber as drawn, where Stakataka's are cyan.
# The export is a thin tower and its leg joints stand close together under it: the body here is as broad as the drawing's
# and each leg follows its bone in part. Everything is loose stone; a hidden core is all that is fused.
# For others: Side (one side of a square tower, places on it by its right and its height), course (a row of dressed
# stones round a tower, bonded at the corners), strapped (a riveted iron strap bent over a profile).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, slab, lathe, srgb, unit, boxy, outward, sibling, args

rg = sibling("regimonolith"); Golem, block = rg.Golem, rg.block
states = sibling("raitenko").states; ease = sibling("aurelias").ease; so = sibling("somnarna")

STONE = [("#9C9B88", "#85846F", "#525147"), ("#97968A", "#7E7D6C", "#4D4C43"), ("#A3A28F", "#8D8C78", "#57564B"), ("#908F80", "#777668", "#494840")]
DARK = ("#6A6A72", "#57575F", "#36363C")                                             # the skirt's lowest stones, blue as the iron in its shiny
CARVED = ("#B0A07A", "#9A8860", "#65593F"); CARVE = "#554A34"
IRON = ("#5C5A5A", "#454344", "#262526"); IRONLT = ("#6E6B6A", "#545152", "#2E2C2D"); RUST = ("#735240", "#5F4336", "#372720")
VOID, AMBER, HOT, SLIT = "#0C0B0C", "#F2A93A", "#F07A1E", "#2A1206"
GLOW = (0.95, 0.6, 0.2)
H = 1.136                                                                             # as tall as the export

# each tier: its foot, its head, half its width at the foot and at the head (shares of the height)
SKIRT, WALL = (0.208, 0.330, 0.312, 0.298), (0.330, 0.462, 0.272, 0.252)
TIERS = [(0.528, 0.600, 0.213, 0.202), (0.660, 0.703, 0.178, 0.172), (0.742, 0.782, 0.148, 0.143), (0.818, 0.856, 0.119, 0.114)]
CORNICES = [(0.462, 0.487, 0.266, 9), (0.600, 0.622, 0.216, 7), (0.914, 0.934, 0.0915, 4)]
SLOTS = [(0.487, 0.528, 0.192), (0.622, 0.660, 0.153), (0.703, 0.742, 0.126), (0.782, 0.818, 0.098)]
ROOM = (0.856, 0.914, 0.088, 0.083)
LEG = (0.227, 0.223, 0.0745)                                                           # its middle aside and ahead, half its width
FOOT, LIFT = 0.200, 0.300                                                              # where the tower's foot is written, and where it stands


# ==== what others may take ====================================================================================================
class Side:
    """One side of a square tower (0 the front, 1 +X, 2 the back, 3 -X): places on it by x (to the right of whoever looks
    at it), z and how far out it stands from the axis."""

    def __init__(self, i, c=(0.0, 0.0)):
        self.i = i; self.n = np.array([(0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0)][i], float); self.x = np.cross((0, 0, 1.0), self.n); self.c = np.array([*c, 0.0])

    def __call__(self, x, z, o):
        return self.c + self.x * x + self.n * o + np.array([0, 0, z])


def dressed(side, x0, x1, z0, z1, o0, o1, deep=0.05, cut=0.0075, gap=0.0022):
    """A dressed stone of a wall that leans in (o0 out at its foot, o1 at its head), its front edges bevelled."""
    f = lambda z: o0 + (o1 - o0) * (z - z0) / (z1 - z0); P = []
    a, b, c, d = x0 + gap, x1 - gap, z0 + gap, z1 - gap; q = min(cut, (b - a) * 0.3, (d - c) * 0.3)
    for x in (a + q, b - q):
        P += [side(x, z, f(z)) for z in (c + q, d - q)]
    for x in (a, b):
        P += [side(x, z, f(z) - q) for z in (c, d)] + [side(x, z, f(z) - deep) for z in (c, d)]
    return hull(P, merge=4)


def course(b, tag, z0, z1, o0, o1, long, bone, seed, c=(0, 0), tones=STONE, hole=None, deep=0.05, rough=0.004, cut=0.0075, faces=(0, 1, 2, 3)):
    """A row of stones round a square tower, the corners owned by turns; hole: (side, half its width) left open in one."""
    g = np.random.RandomState(seed)
    for i in faces:
        s = Side(i, c); own = (i + seed) % 2 == 0; e = (o0 + o1) / 2 - (0 if own else deep * 0.96); cuts = [-e]; x = -e + long * g.uniform(0.55, 1.25)
        while x < e - long * 0.5:
            cuts.append(x); x += long * g.uniform(0.75, 1.35)
        cuts.append(e)
        if hole and hole[0] == i:
            w = hole[1]; cuts = [q for q in cuts if abs(q) > w + long * 0.3] + [-w, w]; cuts.sort()
        for j, (x0, x1) in enumerate(zip(cuts, cuts[1:])):
            if hole and hole[0] == i and abs(x0 + x1) < 1e-6:
                continue
            p = g.uniform(-rough, rough); t = tones[g.randint(len(tones))] if isinstance(tones, list) else tones
            lean = o1 - o0 if own else o1 - o0
            b.stone(f"{tag}{i}{j}", dressed(s, x0, x1, z0, z1, o0 + p, o0 + p + lean, deep, cut), t, bone, seed * 31 + i * 7 + j, wild=0.05)


def rivet(b, name, p, n, r, bone, tones=IRONLT):
    V, F = lathe(np.array(p, float) - np.array(n) * 0.002, n, [(0, 0), (r, 0), (r * 0.72, r * 0.62), (0, r * 0.8)], seg=7)
    b.stone(name, (V, F), tones, bone, 1)


def strapped(b, tag, side, x, prof, wide, thick, bone="body", rust=(), seed=0, rivets=None):
    """An iron strap bent over a profile (outward, height) at x on a side, a plate to each length, with its rivets."""
    for j, ((o0, z0), (o1, z1)) in enumerate(zip(prof, prof[1:])):
        d = np.array([o1 - o0, z1 - z0]); L = np.linalg.norm(d); d /= L; m = np.array([d[1], -d[0]]); P = []
        for t in (-0.12 * thick / L, 1 + 0.12 * thick / L):
            for w, h_ in ((1.0, 0.0), (1.0, 0.62), (0.8, 1.0)):
                for sg in (1, -1):
                    q = np.array([o0, z0]) + d * L * t + m * thick * h_; P.append(side(x + sg * wide * w, q[1], q[0]))
        b.stone(f"{tag}s{j}", hull(P, merge=3), RUST if j in rust else IRON, bone, seed + j, wild=0.07)
        n = max(int(round(L / 0.062)), 1) if rivets is None else rivets
        for i in range(n):
            q = np.array([o0, z0]) + d * L * (i + 0.5) / n + m * thick; rivet(b, f"{tag}r{j}{i}", side(x, q[1], q[0]), side.n * m[0] + np.array([0, 0, m[1]]), wide * 0.36, bone)


def frustum(z0, z1, a, c, at=(0, 0)):
    return hull([(at[0] + sx * w, at[1] + sy * w, z) for w, z in ((a, z0), (c, z1)) for sx in (1, -1) for sy in (1, -1)])


# ==== the tower ===============================================================================================================
def rows(b, tag, tier, n, long, seed, **kw):
    z0, z1, a, c = (q * H for q in tier)
    for i in range(n):
        f = lambda t: a + (c - a) * t; course(b, f"{tag}{i}", z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n, f(i / n), f((i + 1) / n), long, "body", seed + i, **kw)


GATE = 0.112                                                                         # half the gate's width with its frame


def add_tower(b):
    b.add("core", ell((0, 0, 0.42 * H), (0.12, 0.12, 0.16), deform=boxy(6), sub=3), VOID, "body")
    dark = lambda name, sh: b.add(name, sh, VOID, "body", fuse=False, surface="shell")
    dark("mortar0", frustum(0.215 * H, 0.33 * H, 0.300 * H, 0.288 * H)); dark("mortar1", frustum(0.32 * H, 0.47 * H, 0.263 * H, 0.243 * H))
    for i, (z0, z1, w) in enumerate(SLOTS):
        dark(f"slot{i}", frustum((z0 - 0.02) * H, (z1 + 0.02) * H, w * H, w * H))
    for i, (z0, z1, a, c) in enumerate(TIERS + [ROOM]):
        dark(f"heart{i}", frustum(z0 * H, z1 * H, (a - 0.012) * H, (c - 0.012) * H))
    # the underside, and the ledge of each tier
    b.stone("under", frustum(0.196 * H, 0.216 * H, 0.27 * H, 0.296 * H), DARK, "body", 4)
    b.stone("ledge0", frustum(0.320 * H, 0.333 * H, 0.296 * H, 0.290 * H), STONE[3], "body", 5)
    rows(b, "skirt", (0.208, 0.249, 0.315, 0.3095), 1, 0.15, 10, tones=DARK, hole=(0, GATE + 0.012), cut=0.011)
    rows(b, "skirtb", (0.249, 0.330, 0.3085, 0.298), 2, 0.135, 11, hole=(0, GATE + 0.012), cut=0.010)
    rows(b, "wall", WALL, 4, 0.115, 21, hole=(0, GATE * 0.9))
    for i, (t, n, L) in enumerate(((TIERS[0], 2, 0.115), (TIERS[1], 1, 0.115), (TIERS[2], 1, 0.105), (TIERS[3], 1, 0.09))):
        rows(b, f"tier{i}", t, n, L, 40 + 5 * i, rough=0.006, cut=0.009)
        b.stone(f"roof{i}", frustum((t[1] - 0.012) * H, (t[1] - 0.001) * H, (t[3] - 0.012) * H, (t[3] - 0.014) * H), STONE[1], "body", 60 + i)
    rows(b, "room", ROOM, 2, 0.07, 70, cut=0.006, rough=0.002)
    for i, (z0, z1, w, n) in enumerate(CORNICES):
        z0, z1, w = z0 * H, z1 * H, w * H; m = (z1 - z0)
        b.stone(f"cornice{i}", frustum(z0, z0 + m * 0.74, w - 0.008, w - 0.003), CARVED, "body", 80 + i, wild=0.02)
        b.stone(f"corniceb{i}", frustum(z0 + m * 0.7, z1, w + 0.004, w + 0.004), CARVED, "body", 83 + i, wild=0.02)
        for f in range(4):                                                            # its frieze: a row of hanging scallops
            s = Side(f); r = (w - 0.012) / n
            for j in range(n):
                x = (2 * j + 1 - n) * r; P = [(x + r * 0.7 * math.cos(q), z0 + m * 0.66 - m * 0.5 * math.sin(q)) for q in np.linspace(0, math.pi, 7)]
                b.add(f"scallop{i}{f}{j}", hull([s(u, v, w - 0.0045 + o) for u, v in P for o in (-0.006, 0.0025)]), CARVE, "body", fuse=False, surface="shell")
    # the lantern: a waisted plinth, four little posts under a pyramid
    for i, (z0, z1, a, c) in enumerate(((0.934, 0.945, 0.074, 0.062), (0.945, 0.958, 0.061, 0.045), (0.958, 0.974, 0.0445, 0.0365), (0.974, 0.980, 0.0395, 0.038), (0.980, 1.002, 0.0305, 0.0285), (1.002, 1.008, 0.0355, 0.0365), (1.008, 1.05, 0.036, 0.0008))):
        b.stone(f"lantern{i}", frustum(z0 * H, z1 * H, a * H, c * H), CARVED, "body", 90 + i, wild=0.015)
    for f in range(4):
        s = Side(f); w = 0.0302 * H
        b.add(f"lanternpane{f}", hull([s(x, z, w + o) for x, z in ((-0.012, 0.981 * H), (0.012, 0.981 * H), (-0.012, 0.992 * H), (0.012, 0.992 * H), (0, 0.999 * H)) for o in (-0.012, 0.001)]), CARVE, "body", fuse=False)


def add_iron(b):
    e = lambda t, z: (t[2] + (t[3] - t[2]) * (z - t[0]) / (t[1] - t[0])) * H
    for f in range(4):
        s = Side(f)
        for j, sg in enumerate((1, -1)):
            x = sg * 0.155 * H
            # a buttress over the skirt that leans back onto the wall, and from it a strap up over the tier above
            strapped(b, f"but{f}{j}", s, x * 1.03, [(0.3145 * H, 0.203 * H), (0.300 * H, 0.322 * H), (0.266 * H, 0.362 * H)], 0.033, 0.026, rust=((1,) if (f + j) % 2 else ()), seed=100 + f * 9 + j)
            strapped(b, f"strap{f}{j}", s, x, [(e(WALL, 0.345), 0.345 * H), (e(WALL, 0.46) + 0.002, 0.462 * H), (0.268 * H, 0.468 * H), (0.268 * H, 0.489 * H)], 0.0215, 0.0125, seed=130 + f * 9 + j, rivets=2 if j else 1)
            strapped(b, f"mid{f}{j}", s, sg * 0.0865 * H, [(0.2125 * H, 0.500 * H), (0.202 * H, 0.612 * H)], 0.019, 0.0125, rust=((0,) if (f * 2 + j) % 3 == 0 else ()), seed=160 + f * 9 + j, rivets=3)
            strapped(b, f"high{f}{j}", s, sg * 0.079 * H, [(0.1475 * H + 0.0125, 0.700 * H), (0.143 * H + 0.012, 0.789 * H)], 0.0165, 0.010, seed=190 + f * 9 + j, rivets=2)
            strapped(b, f"top{f}{j}", s, sg * 0.056 * H, [(0.119 * H + 0.002, 0.790 * H), (0.1135 * H + 0.002, 0.868 * H)], 0.0145, 0.010, seed=220 + f * 9 + j, rivets=2)
        # a belt of iron round the second tier
        z = 0.562 * H; o = e(TIERS[0], 0.562) + 0.004
        b.stone(f"belt{f}", hull([s(x, z + dz, o + q) for x in (-o - 0.004, o + 0.004) for dz in (-0.0125, 0.0125) for q in (-0.01, 0.0055)]), RUST if f == 1 else IRON, "body", 240 + f)


def add_gate(b):
    s = Side(0); o = 0.312 * H; base = 0.226 * H; top = 0.372 * H; w = 0.072                     # the door's half width, where its arch springs
    arch = lambda r, a: (r * math.cos(a), top + r * math.sin(a)); A = np.linspace(0, math.pi, 9)
    for j, (z0, z1) in enumerate(((0.209, 0.30), (0.30, 0.385), (0.385, 0.456))):               # the masonry it is set in
        b.stone(f"portal{j}", dressed(s, -GATE - 0.013, GATE + 0.013, z0 * H, z1 * H, o - 0.016, o - 0.016, 0.09, 0.007), STONE[j % 2], "body", 245 + j)
    b.add("gatevoid", hull([s(x, z, q) for x, z in [(-w, base), (w, base)] + [arch(w, a) for a in A] for q in (o - 0.06, o - 0.012)]), VOID, "body", fuse=False, surface="shell")
    for j in range(5):                                                                 # its bars and hinges, the dark between them wide
        x = (j - 2) * w / 2.4; z1 = top + math.sqrt(max(w * w - x * x, 0)) - 0.003; r = 0.0043 if j != 2 else 0.0075
        b.stone(f"bar{j}", hull([s(x + dx, z, o - 0.012 + q) for dx in (-r, r) for z in (base, z1) for q in (-0.006, 0.007)]), IRONLT, "body", 250 + j)
    for j, z in enumerate((base + 0.022, top - 0.026, top + 0.022)):
        h = w if z < top else math.sqrt(w * w - (z - top) ** 2)
        b.stone(f"hinge{j}", hull([s(x, z + dz, o - 0.012 + q) for x in (-h, h) for dz in (-0.0105, 0.0105) for q in (-0.004, 0.0135)]), IRON if j else RUST, "body", 260 + j)
        for i in (-2, -1, 1, 2):
            rivet(b, f"hr{j}{i}", s(i * h * 0.36, z, o + 0.0015), s.n, 0.0062, "body")
    R0, R1 = w - 0.002, w + 0.037                                                      # the arch's stones of iron, its jambs, its keystone
    for j in range(8):
        a0, a1 = math.pi * (j + 0.04) / 8, math.pi * (j + 0.96) / 8
        P = [s(*arch(r, a), q) for r, qs in ((R0, (o - 0.03, o + 0.012)), ((R0 + R1) / 2, (o + 0.024,)), (R1, (o - 0.03, o + 0.012))) for a in (a0, (a0 + a1) / 2, a1) for q in qs]
        b.stone(f"vous{j}", hull(P, merge=5), IRON if j % 2 else ("#66625F", "#4D4A49", "#2B2929"), "body", 270 + j)
    for sg in (1, -1):
        for j, (z0, z1) in enumerate(((base - 0.004, base + 0.024), (base + 0.026, top - 0.024), (top - 0.022, top - 0.001))):
            g = 0.0045 if j != 1 else 0.0; x0, x1 = sorted((sg * (R0 - g), sg * (R1 + g)))
            b.stone(f"jamb{sg}{j}", dressed(s, x0, x1, z0, z1, o + 0.017 + g, o + 0.017 + g, 0.05, 0.006, 0.0005), IRON if j == 1 else IRONLT, "body", 280 + j)
    b.stone("keystone", hull([s(x, z, q) for x, z in ((-0.021, top + R1 + 0.016), (0.021, top + R1 + 0.016), (-0.014, top + R0 - 0.004), (0.014, top + R0 - 0.004)) for q in (o - 0.03, o + 0.032)]), IRONLT, "body", 290)
    rivet(b, "keyboss", s(0, top + (R0 + R1) / 2 + 0.008, o + 0.032), s.n, 0.0125, "body", ("#8A867E", "#6E6A64", "#3A3735"))
    for j, (x0, x1) in enumerate(((-0.15, -0.045), (-0.045, 0.062), (0.062, 0.15))):          # the step
        b.stone(f"step{j}", dressed(s, x0, x1, 0.197 * H, 0.2235 * H, o + 0.072 + 0.004 * (j % 2), o + 0.068 + 0.004 * (j % 2), 0.12, 0.008), STONE[2 if j == 1 else 0], "body", 300 + j)


def add_legs(b):
    lx, ly, w = (q * H for q in LEG); z1 = 0.222 * H; band = (0.094 * H, 0.134 * H)
    for sx, sy, bone in ((1, -1, "legR"), (-1, -1, "legL"), (1, 1, "hindR"), (-1, 1, "hindL")):
        c = (sx * lx, sy * ly); t = bone; n = 400 + 20 * (sx + 1) + 7 * (sy + 1)
        b.add("in" + t, frustum(0.006, z1, w - 0.012, w - 0.014, c), VOID, bone, fuse=False, surface="shell")
        for j in range(2):
            course(b, f"{t}up{j}", band[1] - 0.004 + (z1 - band[1] + 0.004) * j / 2, band[1] - 0.004 + (z1 - band[1] + 0.004) * (j + 1) / 2, w * 0.96, w * 0.95, 0.115, bone, n + j, c=c, deep=0.045, cut=0.009, rough=0.003)
        course(b, f"{t}foot", 0.0, band[0] + 0.004, w * 1.07, w * 0.98, 0.135, bone, n + 3, c=c, deep=0.05, cut=0.012, rough=0.004)
        b.stone("hoop" + t, frustum(band[0], band[1], w + 0.012, w + 0.012, c), IRON, bone, n)
        for f in range(4):
            s = Side(f, c); outer = {0: sy < 0, 2: sy > 0, 1: sx > 0, 3: sx < 0}[f]
            for i in range(3):
                rivet(b, f"lr{t}{f}{i}", s((i - 1) * w * 0.64, sum(band) / 2, w + 0.012), s.n, 0.0115, bone, IRONLT if (f + i + n) % 4 else RUST)
            if outer:
                for i, x in enumerate((-0.52, 0.42)):                                       # iron toes under the hoop
                    x = x * w; h_ = band[0] * (0.98 if i else 0.86); q = w * 1.03
                    P = [s(x + a, z, o) for a, z, o in ((-0.026, 0.0, q - 0.03), (0.026, 0.0, q - 0.03), (-0.026, 0.0, q + 0.026), (0.026, 0.0, q + 0.026), (-0.02, h_ * 0.7, q + 0.02), (0.02, h_ * 0.7, q + 0.02), (-0.018, h_, q - 0.004), (0.018, h_, q - 0.004), (-0.02, h_, q - 0.03), (0.02, h_, q - 0.03))]
                    b.stone(f"toe{t}{f}{i}", hull(P, merge=4), RUST if (7 * i + 3 * f + n) % 9 == 0 else IRON, bone, n + i)


CRACKS = [(0, 0.2, 0.44, WALL), (0, -0.21, 0.41, WALL), (1, 0.05, 0.43, WALL), (1, -0.19, 0.30, SKIRT), (0, 0.27, 0.29, SKIRT), (2, 0.1, 0.42, WALL), (3, -0.1, 0.43, WALL), (2, -0.24, 0.29, SKIRT), (3, 0.24, 0.29, SKIRT), (0, 0.07, 0.59, TIERS[0]), (1, -0.05, 0.685, TIERS[1]), (0, -0.06, 0.69, TIERS[1])]


def add_cracks(b):
    g = np.random.RandomState(12)
    for i, (f, x, z, t) in enumerate(CRACKS):
        s = Side(f); p = np.array([x * H, z * H]); d = -1 if i % 2 else 1
        for j in range(3):
            q = p + np.array([d * g.uniform(0.004, 0.013), -g.uniform(0.013, 0.02)]); d = -d; r0, r1 = 0.0028 - 0.0006 * j, 0.0022 - 0.0007 * j; o = lambda v: (t[2] + (t[3] - t[2]) * (v / H - t[0]) / (t[1] - t[0])) * H + 0.0045
            b.add(f"crack{i}{j}", hull([s(a[0] + e * r, a[1], o(a[1]) + k) for a, r in ((p, r0), (q, r1)) for e in (1, -1) for k in (-0.012, 0.0008)]), "#3B3A36", "body", fuse=False); p = q


# ==== the eyes ================================================================================================================
# on each side, by slot: (x as a share of the slot's half width, size, how round)
WATCH = {0: [[(-0.735, 0.98, 0), (0.0, 1.05, 0), (0.735, 0.98, 0)], [(-0.5, 1.1, 0), (0.52, 0.98, 0)], [(0.0, 1.12, 0)], [(0.0, 1.0, 0)]],
         1: [[(-0.735, 0.98, 0), (0.0, 0.95, 1), (0.735, 0.98, 0)], [(-0.53, 0.95, 0), (0.47, 1.1, 0)], [(0.0, 1.1, 0)], [(0.02, 1.0, 0)]]}
WATCH[2], WATCH[3] = WATCH[1], WATCH[0]
ALMOND = [(-1.0, -0.42), (-0.5, 0.1), (0.05, 0.46), (0.6, 0.78), (1.0, 1.0), (0.98, 0.35), (0.7, -0.38), (0.15, -0.86), (-0.5, -0.82)]


def add_eyes(b, state):
    a, h = 0.0235, 0.0165; n = 0

    def put(name, s, x, z, o, sg, O, big, colour, glow, lift, thick=0.005):
        q = [(x + sg * u * a * big, z + v * h * big) for u, v in O]; nonlocal n
        b.add(f"{name}{n}", slab(q, s(0, 0, o + lift), s.x, (0, 0, 1.0), thick), colour, "body", fuse=False, glow=glow, surface="shell"); n += 1

    def watch(s, x, z, o, big, rnd):
        for sg in (1, -1):
            X = x + sg * 0.0325 * big; O = [(u, v) for u, v in so.oval(0.86, 1.05, n=14)] if rnd else ALMOND
            if state in ("Open", "Fierce"):
                O = so.clip(O, 0.1, 0.62) if state == "Fierce" else O
                put("lit", s, X, z, o, sg, O, big, HOT if state == "Fierce" else AMBER, GLOW, 0.004)
                P = [(0.16 * u, 0.62 * v - 0.05) for u, v in so.oval(1, 1, n=8)]; put("slit", s, X, z, o, sg, so.clip(P, 0.05, 0.62) if state == "Fierce" else P, big, SLIT, None, 0.0065)
            else:
                L = {"Shut": [[(-0.95, 0.12), (0.0, -0.42), (0.95, 0.12)]], "Smile": [[(-0.95, -0.35), (0.0, 0.42), (0.95, -0.35)]], "Squeeze": [[(0.85, 0.62), (0.0, 0.3), (-0.8, 0.0)], [(0.85, -0.62), (0.0, -0.3), (-0.8, 0.0)]]}[state]
                for k_, l in enumerate(L):
                    put("line", s, X, z, o, sg, so.stroke(l, 0.5), big, AMBER, GLOW, 0.004 + 0.0006 * k_)
    for f in range(4):
        s = Side(f)
        for (z0, z1, w), row in zip(SLOTS, WATCH[f]):
            for x, big, rnd in row:
                watch(s, x * w * H, (z0 + z1) / 2 * H + 0.001, w * H, big, rnd)
        watch(s, 0.0, 0.8825 * H, ROOM[2] * H + 0.0075, 0.92, 0)


def add_windows(b):
    """The chamber's window, a black slot in a frame of stone on each side."""
    for f in range(4):
        s = Side(f); o = 0.0865 * H; w, h_ = 0.055, 0.021; z = 0.8825 * H
        b.add(f"window{f}", hull([s(x, z + v, q) for x in (-w, w) for v in (-h_, h_) for q in (o - 0.03, o + 0.006)]), VOID, "body", fuse=False, surface="shell")
        for i, (x0, x1, z0, z1) in enumerate(((-w - 0.012, w + 0.012, z + h_ - 0.001, z + h_ + 0.011), (-w - 0.012, -w + 0.001, z - h_, z + h_), (w - 0.001, w + 0.012, z - h_, z + h_))):
            b.stone(f"frame{f}{i}", dressed(s, x0, x1, z0, z1, o + 0.013, o + 0.013, 0.03, 0.003, 0.0), STONE[2], "body", 320 + i)


class Broad(Golem):
    """Everything laid a tenth wider than it is written, and its heights told anew: what is written under the tower's foot is
    drawn tall and what is over it a little lower, so that it stands on high piers and is as tall as it was."""

    def out(self, V):
        V = np.array(V, float) * (1.1, 1.1, 1.0); V[:, 2] = np.interp(V[:, 2], [0, FOOT * H, 1.05 * H], [0, LIFT * H, 1.05 * H]); return V


def ziggurak(src, out):
    k = Kit(src, coat="shell"); b = Broad(k)
    add_tower(b); add_windows(b); add_iron(b); add_gate(b); add_cracks(b); add_legs(b)
    ob = b.build(voxel=0.016, smooth=1, band=0.004, wband=0.02)
    ease(ob, {"leg": 0.38, "hind": 0.38})
    states(b, lambda state: add_eyes(b, state))
    k.export(out)


if __name__ == "__main__":
    ziggurak(*args())
