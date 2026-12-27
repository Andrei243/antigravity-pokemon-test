# Bascurage (No. 2550 of our own, grown from Basculin) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/bascurage.py -- <the export's Bascurage.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2550-Bascurage.jpg): the bass grown old and furious: a deep dark green
# body, navy beneath, a shovel of a lower jaw thrust out under a row of crooked teeth, an orange eye glaring from beneath
# a slab of brow, the red stripe torn into crossed scars on its flanks, ragged fins; and what a player must see first,
# the tall jagged fin along its back, turned a little to the side, as Basculin's crest is, so that both cameras see it. It is
# written as a straight fish and bent as it is laid (Swimmer): behind the shoulders it sweeps round to +X, so that from the
# front and from behind alike the long stem of the tail and its broad forked fin stand clear of the body.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, unit, spline, outward, inside, smoothstep, boxy, sibling, args

gl = sibling("glacirune")
Bird, ramp, steady, lay_eyes = gl.Bird, gl.ramp, gl.steady, gl.lay_eyes
rk = sibling("raitenko"); glass, states = rk.glass, rk.states
cutout, caster = sibling("totemsight").cutout, sibling("cerberhound").caster
build_worn = sibling("scimitail").build_worn
ty = sibling("typhonarch"); fin = ty.fin

GREEN, GREEN_LT, GREEN_DK, NAVY, NAVY_DK = "#2F4A38", "#3E5D48", "#203529", "#1A2B35", "#111E27"
WEB = ("#18303A", "#1D4040", "#23504C", "#2B5F58")           # a fin from its root to its edge, on a teal of its own
SCAR, SCAR_DK = "#A02C4C", "#3C1026"
TOOTH, MOUTH, GUM = "#D8CDAB", "#1C0E16", "#5A2438"
INK, EYE, EYE_LT = "#120A08", "#F0761A", "#FFD24A"
ty.RIB = "#39594A"
BEND, LONG, TURN = 0.02, 0.32, math.radians(66)               # where the back begins to sweep round, over what length, how far


class Swimmer(Bird):
    """The kit in a straight fish's own measures: whatever lies behind BEND is carried round an arc toward +X."""

    def out(self, V):
        V = np.array(V, float).reshape(-1, 3); r = LONG / TURN; a = np.clip((V[:, 1] - BEND) / r, 0, TURN); past = np.maximum(V[:, 1] - BEND - LONG, 0)
        x, y = r * (1 - np.cos(a)) + V[:, 0] * np.cos(a) + past * np.sin(a), BEND + r * np.sin(a) - V[:, 0] * np.sin(a) + past * np.cos(a)
        return np.where((V[:, 1] > BEND)[:, None], np.stack([x, y, V[:, 2]], 1), V)

    def back(self, P):
        P = np.array(P, float).reshape(-1, 3); r = LONG / TURN; dx, dy = r - P[:, 0], P[:, 1] - BEND; a = np.clip(np.arctan2(dy, dx), 0, TURN); c, s = np.cos(a), np.sin(a)
        ox, oy = r * (1 - c), BEND + r * s; u, v = P[:, 0] - ox, P[:, 1] - oy
        return np.where((P[:, 1] > BEND)[:, None], np.stack([u * c - v * s, BEND + a * r + np.where(a >= TURN - 1e-9, u * s + v * c, 0), P[:, 2]], 1), P)

    def add(self, name, shape, colour, bone, mirror=False, **kw):
        if not mirror or np.asarray(shape[0])[:, 1].max() <= BEND:
            return super().add(name, shape, colour, bone, mirror=mirror, **kw)
        V, F = np.asarray(shape[0], float), shape[1]                # a pair behind the bend: each side laid for itself
        super().add(name + "R", (V, F), colour, bone.format(s="R"), **kw); super().add(name + "L", (V * (-1, 1, 1), [f[::-1] for f in F]), colour, bone.format(s="L"), **kw)


def add_body(b):
    P = [(0, -0.17, 0.248), (0, -0.11, 0.252), (0, -0.02, 0.25), (0, 0.08, 0.25), (0, 0.165, 0.256), (0, 0.23, 0.264), (0, 0.285, 0.272), (0, 0.32, 0.279)]
    V, F = tube(P, [0.092, 0.118, 0.13, 0.12, 0.087, 0.055, 0.035, 0.026], seg=28); V[:, 0] *= 0.86
    b.add("trunk", (V, F), GREEN, "body")
    V, F = tube(P[5:], [0.052, 0.035, 0.027], seg=20); V[:, 0] *= 0.86
    b.add("stalk", (V, F), GREEN, "tail")
    b.add("hump", ell((0, 0.0, 0.32), (0.072, 0.12, 0.066)), GREEN, "body")
    # the head: a dome that falls to a blunt snout, the gill's cover standing off the flank behind the cheek
    b.add("dome", ell((0, -0.13, 0.268), (0.098, 0.105, 0.085), deform=boxy(2.3)), GREEN, "head")
    b.add("snout", ell((0, -0.2, 0.246), (0.084, 0.062, 0.043), deform=boxy(2.4)), GREEN, "head")
    b.add("gill", ell((0.062, -0.095, 0.222), (0.057, 0.066, 0.092), rot=(12, 0, 0)), GREEN, "head", mirror=True)
    b.add("cheek", ell((0.074, -0.16, 0.2), (0.037, 0.05, 0.042)), GREEN, "head", mirror=True)
    # the brow, two slabs that come down to the nose; the nostrils' swelling
    b.add("brow", tube([(0.112, -0.118, 0.303), (0.09, -0.182, 0.292), (0.042, -0.234, 0.262), (0.018, -0.246, 0.25)], [0.016, 0.025, 0.021, 0.013]), GREEN_LT, "head", mirror=True)
    b.add("nostrils", ell((0.02, -0.255, 0.242), (0.0155, 0.013, 0.0125), sub=3), GREEN_LT, "head", mirror=True)
    # the lower jaw, a shovel thrust out past the snout
    b.add("jaw", ell((0, -0.198, 0.128), (0.106, 0.098, 0.048), deform=boxy(2.9)), GREEN_LT, "head")
    b.add("chin", ell((0, -0.232, 0.108), (0.08, 0.062, 0.043), deform=boxy(2.4)), GREEN_LT, "head")
    b.add("throat", ell((0, -0.1, 0.15), (0.092, 0.09, 0.056)), GREEN, "head")
    b.add("maw", ell((0, -0.186, 0.19), (0.089, 0.076, 0.036), deform=boxy(2.4)), MOUTH, "head")
    b.add("lip", tube([low(q, 1.0, -0.004) for q in np.radians(np.linspace(-98, 98, 13))], [0.0135] * 13), GREEN_LT, "head")
    b.add("uplip", tube([up(q, 1.0, 0.006) for q in np.radians(np.linspace(-98, 98, 13))], [0.013] * 13), GREEN, "head")
    b.add("corner", tube([(0.098, -0.15, 0.206), (0.108, -0.118, 0.182), (0.1, -0.1, 0.15)], [0.013, 0.0165, 0.012]), GREEN_LT, "head", mirror=True)


def low(q, r=1.0, dz=0.0):
    """The lower lip: q round from its middle toward +X."""
    return np.array([0.1 * math.sin(q) * r, -0.192 - 0.092 * math.cos(q) * r, 0.174 - 0.006 * (1 - math.cos(q)) + dz])


def up(q, r=1.0, dz=0.0):
    return np.array([0.094 * math.sin(q) * r, -0.186 - 0.068 * math.cos(q) * r, 0.223 - 0.02 * (1 - math.cos(q)) + dz])


def add_teeth(b):
    """Few and crooked, two tusks standing up out of the lower lip before the snout."""
    def tooth(name, p, d, L, r, lean=(0, 0, 0)):
        d = unit(*d); p = np.array(p, float); e = np.array(lean, float) * L
        b.add(name, outward(tube([p - d * 0.008, p + d * L * 0.35 + e * 0.1, p + d * L * 0.75 + e * 0.5, p + d * L + e], [r, r * 0.96, r * 0.55, r * 0.08], seg=8, per=2)), TOOTH, "head", fuse=False, surface="shell")
    for i, (q, L, r) in enumerate(((-62, 0.024, 0.0085), (-36, 0.054, 0.0135), (-14, 0.026, 0.009), (8, 0.022, 0.0085), (33, 0.05, 0.013), (56, 0.026, 0.009), (76, 0.022, 0.0085), (-82, 0.02, 0.008))):
        a = math.radians(q); tooth(f"low{i}", low(a, 0.985, 0.004), (0.16 * math.sin(a), -0.22 * math.cos(a), 1), L, r, (0.0, 0.16, 0))
    for i, (q, L, r) in enumerate(((-72, 0.027, 0.01), (-50, 0.032, 0.0105), (-22, 0.031, 0.01), (-4, 0.026, 0.0095), (14, 0.033, 0.0105), (46, 0.034, 0.0108), (66, 0.027, 0.01), (86, 0.021, 0.009))):
        a = math.radians(q); tooth(f"up{i}", up(a, 0.99, -0.002), (0.08 * math.sin(a), -0.1 * math.cos(a), -1), L, r)


def paint_body(b):
    under = lambda P: P[:, 2] - np.interp(P[:, 1], [-0.3, -0.2, 0.0, 0.15, 0.27, 0.34], [0.112, 0.125, 0.19, 0.215, 0.254, 0.262])
    b.paint(lambda P: 0.95 * smoothstep(0.022, -0.03, under(P) + 0.008 * np.sin(P[:, 1] * 60) + 0.006 * np.sin(P[:, 0] * 70)), NAVY, on=["trunk", "stalk", "throat", "gill"])
    b.paint(lambda P: 0.8 * smoothstep(0.112, 0.085, P[:, 2]), NAVY, on=["jaw", "chin"])
    b.paint(lambda P: 0.75 * smoothstep(0.3, 0.37, P[:, 2] + 0.12 * np.clip(P[:, 1], 0, 1)) * inside(P[:, 1] - 0.24, 0.05), GREEN_LT, on=["trunk", "hump", "dome"])
    # the dark line behind the gill's cover, and the furrows of the brow
    def behind(P):
        x = np.abs(P[:, 0]); d = np.sqrt(((P[:, 1] + 0.095) / 0.073) ** 2 + ((P[:, 2] - 0.222) / 0.098) ** 2)
        return inside(np.abs(d - 1.03) - 0.055, 0.05) * (P[:, 1] > -0.1) * (x > 0.05)
    b.paint(behind, NAVY_DK, on=["trunk", "gill", "dome", "hump", "throat"])
    b.paint(lambda P: 0.8 * inside(np.abs(np.abs(P[:, 0]) - 0.009 - 0.16 * np.clip(P[:, 2] - 0.26, 0, 1)) - 0.0035, 0.005) * inside(0.258 - P[:, 2], 0.006) * inside(P[:, 2] - 0.316, 0.008) * (P[:, 1] < -0.15), GREEN_DK, on=["dome", "snout", "brow"])
    # the hollow the eye glares from, and creases down the jaw
    b.paint(lambda P: 0.95 * inside(np.sqrt(((P[:, 1] + 0.172) / 0.045) ** 2 + ((P[:, 2] - 0.253) / 0.032) ** 2) - 1, 0.12) * (np.abs(P[:, 0]) > 0.045), NAVY_DK, on=["dome", "snout", "cheek", "gill", "brow"])
    b.paint(lambda P: 0.6 * inside(np.abs(np.sin(np.arctan2(P[:, 0], -(P[:, 1] + 0.17)) * 5.5)) - 0.12, 0.1) * inside(P[:, 2] - 0.166, 0.012) * inside(0.105 - P[:, 2], 0.012) * (P[:, 1] < -0.17), GREEN_DK, on=["jaw", "chin"])
    b.paint(lambda P: 1.0 * inside(np.abs(P[:, 2] - 0.2) - 0.0185 + 0.05 * np.abs(P[:, 0]), 0.004) * inside(np.hypot(P[:, 0] / 0.093, (P[:, 1] + 0.186) / 0.071) - 1, 0.05), MOUTH, on=["maw"])


def add_scars(b, tree):
    """The stripe of its forebear torn into two long scars, two more slashed across them, on either flank."""
    def slash(pts, w, seed):
        L = spline([(x, y, 0.0) for x, y in pts], n=15)[:, :2]; t = np.linspace(0, 1, 15); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1); rs = np.random.RandomState(seed)
        W = w * np.interp(t, [0, 0.22, 0.6, 1], [0.0, 1.0, 0.75, 0.0]); a, c = (W * np.where(np.arange(15) % 2 == q, 1.0, 0.55) * rs.uniform(0.85, 1.15, 15) for q in (0, 1))
        return np.vstack([L + N * (a + 0.4)[:, None], (L - N * (c + 0.4)[:, None])[::-1]])
    LINES = [([(425, 462), (520, 470), (620, 452), (745, 418)], 13, 1), ([(430, 556), (530, 556), (625, 535), (735, 500)], 13, 2), ([(505, 392), (530, 460), (545, 530), (545, 625)], 11, 3), ([(608, 375), (632, 440), (645, 510), (642, 600)], 11, 4)]   # a clean cross-hatch: they meet at right angles and never in one point
    S = 0.00098
    for s, side in ((1, "R"), (-1, "L")):
        at = caster(tree, lambda u, v, s=s: (np.array([0.35 * s, 0.035 + (u - 570) * S, 0.262 - (v - 510) * S]), unit(-1.0 * s, 0, -0.12)))
        for i, (pts, w, sd) in enumerate(LINES):
            b.add(f"scaredge{i}{side}", cutout(at, slash(pts, w * 1.5, sd), 0.0026 + 0.0004 * i, sunk=0.007, fine=17), SCAR_DK, "body", fuse=False, surface="scales")
            b.add(f"scar{i}{side}", cutout(at, slash(pts, w, sd), 0.0052 + 0.0004 * i, sunk=0.007, fine=17), SCAR, "body", fuse=False, surface="scales")


def add_fins(b, tree):
    top = lambda x, y: np.array(tree.ray_cast(Vector((x, y, 0.8)), Vector((0, 0, -1)))[0]) - (0, 0, 0.012)
    e, u = unit(0.6, 0.8, 0), np.array([0, 0, 1.0]); web = lambda name, bone, R, **kw: fin(b, name, bone, R, tones=WEB, **kw)
    # the great fin: rays that rise from the nape to a peak and fall away behind, swept back, all in one plane turned to both cameras
    R = []
    for t, h, back in ((-0.112, 0.062, 0.03), (-0.088, 0.125, 0.052), (-0.052, 0.168, 0.075), (-0.012, 0.245, 0.125), (0.03, 0.206, 0.12), (0.068, 0.15, 0.105), (0.1, 0.09, 0.08), (0.124, 0.045, 0.055)):
        p = b.out(top(t * 0.42 * (t < 0), t * 0.9 + 0.01))[0]; R.append(b.back([p, p + u * h * 0.5 + e * back * 0.32, p + u * h + e * back]))
    web("dorsal", "body", R, cut=0.28, thick=0.0115, rib=0.0092)
    p = [top(0, 0.2 + 0.021 * i) for i in range(3)]; f = np.array([0, 1.0, 0])
    web("dorsal2", "tail", [[p[0], p[0] + u * 0.036 + f * 0.018, p[0] + u * 0.08 + f * 0.052], [p[1], p[1] + u * 0.022 + f * 0.024, p[1] + u * 0.048 + f * 0.062], [p[2], p[2] + u * 0.008 + f * 0.02, p[2] + u * 0.016 + f * 0.046]], cut=0.3, thick=0.01, rib=0.0078)
    # the tail: two broad lobes, a deep fork between them, their webs whole but for a torn edge
    o = np.array([0.0, 0.312, 0.279]); Q = []
    for up0, a, L in ((0.022, 63, 0.21), (0.016, 48, 0.15), (0.01, 31, 0.11), (0.004, 11, 0.064), (-0.004, -13, 0.062), (-0.01, -35, 0.108), (-0.016, -52, 0.154), (-0.022, -66, 0.208)):
        q = math.radians(a); d = f * math.cos(q) + u * math.sin(q); n = f * math.sin(q) - u * math.cos(q); g = np.sign(a) * 0.09 * L; p0 = o + u * up0; Q.append([p0, p0 + d * L * 0.5 + n * g, p0 + d * L])
    web("tailfin", "tail", Q, cut=0.13, thick=0.012, rib=0.0105)
    # the pectorals: long torn paddles, out, back and down behind the jaw
    r = np.array([0.094, -0.072, 0.158]); g, h = unit(0.76, 0.54, -0.31), unit(-0.1, 0.62, 0.78)
    P = [[r - h * 0.012, r + g * 0.09 - h * 0.022, r + g * 0.205 - h * 0.012], [r, r + g * 0.09 + h * 0.012, r + g * 0.175 + h * 0.035], [r + h * 0.012, r + g * 0.075 + h * 0.045, r + g * 0.14 + h * 0.08], [r + h * 0.022, r + g * 0.05 + h * 0.06, r + g * 0.09 + h * 0.105]]
    for s, side in ((1, "R"), (-1, "L")):                             # (laid where they stand, before the bend; the far one a little folded)
        web(f"pec{side}", "body", [b.back((r + (np.array(q) - r) * (1 if s > 0 else (0.5, 1.15, 1.1))) * (s, 1, 1)) for q in P], cut=0.22, thick=0.0125, rib=0.0095)
    # smaller ones beneath: a pair at the throat, a pair at the belly, one before the tail
    for name, r, g, h, L, bone in (("pelvic", (0.05, -0.03, 0.128), (0.35, 0.35, -0.87), (0.1, 0.9, 0.4), 0.076, "body"), ("belly", (0.045, 0.13, 0.158), (0.5, 0.7, -0.5), (0.1, 0.5, 0.86), 0.12, "body")):
        r, g, h = np.array(r), unit(*g), unit(*h)
        web(name, bone, [[r - h * 0.008, r + g * L * 0.5 - h * 0.012, r + g * L], [r + h * 0.006, r + g * L * 0.42 + h * 0.018, r + g * L * 0.8 + h * 0.036], [r + h * 0.018, r + g * L * 0.26 + h * 0.035, r + g * L * 0.46 + h * 0.062]], cut=0.3, thick=0.01, rib=0.0075, mirror=True)
    r = np.array([0.0, 0.208, 0.215]); w = unit(0, 0.66, -0.75); h = unit(0, 0.75, 0.66)
    web("anal", "tail", [[r, r + w * 0.045, r + w * 0.098], [r + h * 0.02, r + w * 0.037 + h * 0.03, r + w * 0.076 + h * 0.048], [r + h * 0.04, r + w * 0.02 + h * 0.052, r + w * 0.04 + h * 0.076]], cut=0.3, thick=0.01, rib=0.0075)


def bascurage(src, out):
    k = Kit(src, coat="scales")
    b = Swimmer(k)
    add_body(b); paint_body(b); add_teeth(b)
    for s in (1, -1):
        k.decal((0.021 * s, -0.268, 0.241), unit(0.35 * s, -0.9, 0.25), (0.0062, 0.0042), NAVY_DK, up=(0.5 * s, 0, 1), eps=0.0034, rings=6, segs=24)
    tree = b.skin(0.0062, 4)
    add_scars(b, tree); add_fins(b, tree)
    build_worn(b, ("scar", "dorsalw", "dorsalr"), voxel=0.0062, smooth=4, band=0.007, wband=0.05)

    CE, CL, CK = srgb(EYE), srgb(EYE_LT), srgb(INK)
    def look(u, v):
        r = np.hypot(u, v); w = np.clip((0.95 - r) / 0.7, 0, 1)[:, None]; c = CE * (1 - w) + CL * w

        return c
    OUT = [(-1.0, -0.42), (-0.5, -0.02), (0.05, 0.36), (0.6, 0.74), (0.95, 0.72), (1.02, 0.15), (0.75, -0.55), (0.2, -0.92), (-0.4, -0.9), (-0.85, -0.7)]
    E = []
    for s in (1, -1):
        n = unit(0.66 * s, -0.74, 0.12); E.append((steady(k, (0.083 * s, -0.188, 0.2535), n, reach=0.0024), n))
    def lay(state):
        lay_eyes(k, state, E, (0.031, 0.026), OUT, look, "#4A6B54", INK if state in ("Open", "Fierce") else "#0A1014", rimwide=1.18, shut=1.0, line=0.24, rings=24, segs=80, lift=-0.0006)
        glass(b, state, E, (0.031, 0.026), OUT, look, scale=0.9, lift=0.007)
        if state in ("Open", "Fierce"):                              # the slit of the pupil, before the light
            for s, (p, n) in zip((1, -1), E):
                x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x); V, F = ell((0, 0, 0), (0.0048, 0.0118 if state == "Open" else 0.0095, 0.003), sub=2)
                b.add(f"slit{s}", outward((V @ np.stack([x, y, n], 1).T + p + n * 0.0082 - x * s * 0.002 - y * (0.0055 if state == "Open" else 0.009), F)), INK, "head", fuse=False)
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    bascurage(*args())
