# Scrummian (No. 2766 of our own, grown from Passimian) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/scrummian.py -- <the export's Scrummian.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2766-Scrummian.jpg) and its three views: Passimian grown from a lemur
# into a great white ape, the captain of its side: shoulders twice as wide as its hips, arms as thick as its thighs with
# patches of orange and black fur, a bare chest, a dark stern face in a white beard; what a player must see first, the
# captain's band round its brow under a crest of white hair; one green berry in its hand and a second at its belt of vine.
# The shell on Passimian's head is gone into the band, as the brief has it, and its long tail into a stub.
# Joints: body (0, 0, 0.403), arm (0.092, -0.034, 0.515), tail (0, 0.045, 0.336), head (0, -0.067, 0.549), leg (0.063, 0.022, 0.302).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, unit, spline, smoothstep, inside, outward, boxy, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
lick, cutout, caster = sibling("kirinine").lick, sibling("totemsight").cutout, sibling("cerberhound").caster
so, ex, tj = sibling("somnarna"), sibling("excavabbit"), sibling("throjutsu")
petal, tier = sibling("musadon").petal, sibling("huggrizzle").tier

WHITE, WHITEL, WHITED = "#D7D3C7", "#E2DED3", "#BDB6A9"
SKIN, SKINL, SKIND, NAIL = "#6C5F59", "#80726A", "#40373A", "#8F7F75"
TAN, TAND = "#BFAD9B", "#8F7D6E"
ORANGE, ORANGED, BLACK, BLACKL = "#B8602F", "#94491F", "#3B3A38", "#4C4A47"
BERRY, BERRYL, BERRYD, VINE, VINE2, LEAF = "#4E8A34", "#74AC48", "#2F5F22", "#6E7A33", "#8A9442", "#5C8C38"
BANDT, BANDK, INK = "#C79F74", "#35302C", "#17110F"


# ==== the body =================================================================================================================
def add_trunk(b):
    b.add("hips", ell((0, 0.02, 0.3), (0.112, 0.092, 0.07)), WHITE, "body")
    b.add("waist", tube([(0, 0.012, 0.31), (0, 0.0, 0.38), (0, 0.0, 0.45)], [0.1, 0.098, 0.115], seg=24), WHITE, "body")
    b.add("chest", ell((0, -0.004, 0.5), (0.162, 0.112, 0.095), deform=boxy(2.4)), WHITE, "body")
    b.add("pec", ell((0.068, -0.066, 0.492), (0.08, 0.052, 0.058)), WHITE, "body", mirror=True)
    b.add("hump", ell((0, 0.05, 0.56), (0.15, 0.1, 0.092)), WHITE, "body")
    b.add("trap", ell((0.1, 0.018, 0.588), (0.095, 0.08, 0.058), rot=(0, 20, 0)), WHITE, "body", mirror=True)
    b.add("neck", tube([(0, 0.02, 0.57), (0, -0.06, 0.61)], [0.08, 0.074]), WHITE, "head")


def add_legs(b):
    b.add("haunch", ell((0.082, 0.012, 0.27), (0.076, 0.088, 0.085)), WHITE, "leg{s}", mirror=True)
    b.add("thigh", tube([(0.08, 0.006, 0.27), (0.104, -0.026, 0.215), (0.12, -0.044, 0.172)], [0.076, 0.073, 0.058], seg=20), WHITE, "leg{s}", mirror=True)
    b.add("shin", tube([(0.12, -0.04, 0.178), (0.127, -0.016, 0.12), (0.13, 0.008, 0.07)], [0.058, 0.057, 0.045], seg=18), WHITE, "leg{s}", mirror=True)
    tj.foot(b, (0.137, -0.01, 0.0), 0.047, 20, SKIN, NAIL, toes=4)
    A, B = np.array((0.127, -0.016, 0.12)), np.array((0.13, 0.008, 0.055))
    cuff(b, "legcuff", A, B, 0.046, 0.0535, 7, "leg{s}", 3, mirror=True)


def cuff(b, name, A, B, r0, r1, teeth, bone, seed, mirror=False, tones=("#CBC6BA", WHITE, WHITEL)):
    """A hem of the coat's own fur round a limb from A to B, its points short and close to it."""
    A, B = np.array(A, float), np.array(B, float); d = unit(*(B - A)); x = unit(*np.cross(d, (0, 1.0, 0.1))); y = np.cross(d, x)
    def S(u, s):
        u, s = np.broadcast_arrays(np.asarray(u, float), np.asarray(s, float)); q = 2 * math.pi * u; r = r0 + (r1 - r0) * np.minimum(s * 1.8, 1)
        return A + (B - A) * s[..., None] + (x * np.cos(q)[..., None] + y * np.sin(q)[..., None]) * r[..., None]
    tier(b, name, S, teeth, lambda u: 0 * u, lambda u: 1 + 0 * u, bone, tones, deep=0.4, bump=0.004, thick=0.01, rise=0.002, per=6, nv=6, seed=seed, closed=True, mirror=mirror)


def add_chest(b, tree):
    """The bare breast and belly, tan, with the fur hanging over its top in points; the creases of its muscle."""
    at = caster(tree, lambda u, v: (np.array([u * 1.5, -0.5, v]), unit(-u * 1.35, 1, 0)))
    half = [(0.02, 0.52), (0.036, 0.548), (0.062, 0.536), (0.075, 0.562), (0.1, 0.542), (0.116, 0.515), (0.108, 0.486), (0.112, 0.462), (0.096, 0.448), (0.098, 0.42), (0.086, 0.405), (0.088, 0.37), (0.08, 0.335), (0.03, 0.325)]
    b.add("breast", cutout(at, [(0, 0.505)] + half + [(0, 0.32)] + [(-u, v) for u, v in half[::-1]], 0.003, 0.012, 0.028), TAN, "body", fuse=False, surface="skin")
    for i, (P, w) in enumerate((([(0.004, 0.452), (0.04, 0.443), (0.08, 0.455), (0.104, 0.482)], 0.0075), ([(-0.004, 0.452), (-0.04, 0.443), (-0.08, 0.455), (-0.104, 0.482)], 0.0075), ([(0, 0.5), (0.001, 0.47), (0, 0.44)], 0.006), ([(0, 0.43), (0.001, 0.39), (0, 0.35)], 0.0055),
                                ([(0.012, 0.408), (0.036, 0.404), (0.056, 0.41)], 0.005), ([(-0.012, 0.408), (-0.036, 0.404), (-0.056, 0.41)], 0.005), ([(0.012, 0.376), (0.034, 0.372), (0.052, 0.377)], 0.005), ([(-0.012, 0.376), (-0.034, 0.372), (-0.052, 0.377)], 0.005))):
        b.add(f"crease{i}", cutout(at, so.stroke(P, w), 0.0055, 0.008, 0.012), TAND, "body", fuse=False, surface="skin")


def back_at(tree):
    """Places on the shoulders and back seen from above behind: u across in -1..1, s down it in 0..1."""
    def S(u, s):
        u, s = np.broadcast_arrays(np.asarray(u, float), np.asarray(s, float)); P = []
        for a, t in zip(u.ravel(), s.ravel()):
            q = np.radians(62 - 74 * t); o = np.array([a * 0.165, 0.0, 0.62 - 0.2 * t]); d = np.array([a * 0.25, math.cos(q), math.sin(q)]); d /= np.linalg.norm(d)
            h = tree.ray_cast(Vector(o * (1, 1, 0.92) + d * 0.4), Vector(-d)); P.append(np.array(h[0] if h[0] is not None else tree.find_nearest(Vector(o + d * 0.1))[0]))
        return np.array(P).reshape(*u.shape, 3)
    return S


# ==== the head ===================================================================================================================
H, HR = np.array([0, -0.104, 0.637]), np.array([0.082, 0.086, 0.09])


def add_head(b):
    P = lambda x, y, z: H + np.array([x, y, z])
    b.add("skull", ell(H, HR), WHITE, "head")
    b.add("mask", ell(P(0, -0.03, -0.012), (0.072, 0.066, 0.05), deform=boxy(2.4)), SKIN, "head")
    b.add("muzzle", ell(P(0, -0.056, -0.052), (0.056, 0.054, 0.036), deform=boxy(2.3)), SKIN, "head")
    b.add("lip", tube([P(-0.034, -0.094, -0.07), P(0, -0.108, -0.066), P(0.034, -0.094, -0.07)], [0.011, 0.0145, 0.011]), SKINL, "head")
    b.add("brow", tube([P(0.068, -0.052, 0.024), P(0.04, -0.09, 0.026), P(0.008, -0.099, 0.01)], [0.012, 0.0155, 0.0135]), SKINL, "head", mirror=True)
    b.add("nose", tube([P(0, -0.09, 0.006), P(0, -0.105, -0.014), P(0, -0.112, -0.026)], [0.013, 0.016, 0.018]), SKINL, "head")
    b.add("nostril", ell(P(0.019, -0.103, -0.029), (0.016, 0.015, 0.012), sub=3), SKINL, "head", mirror=True)
    for s in (1, -1):
        n = unit(0.8 * s, -0.6, 0.05); x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x); c = P(0.092 * s, 0.004, 0.0); a = np.linspace(0, 2 * math.pi, 22, endpoint=False)
        R = np.array([[c + x * math.cos(q) * 0.024 * k + y * math.sin(q) * 0.031 * k + n * h for q in a] for k, h in ((0.1, -0.02), (0.8, -0.016), (1.0, 0.0), (0.95, 0.01), (0.72, 0.01), (0.55, 0.0), (0.02, -0.002))]); V, F = ex.solid(R)
        b.add(f"ear{s}", (V, F), None, "head", tint=ramp(np.append(np.repeat([0, 0, 0.3, 0.5, 0.5, 1, 1], 22), [0, 1]), [(0, SKIN), (0.5, SKINL), (1, "#554842")]), fuse=False, surface="skin")


def ruff_at(u, s):
    """Places round the face, from its edge outward over the cheeks and the jaw: u from ear to ear under the chin."""
    u, s = np.broadcast_arrays(np.asarray(u, float), np.asarray(s, float)); a = np.radians(np.interp(u, [0, 0.5, 1], [-104, -180, -256]) + 90 + 90); e = np.radians(s)
    f = unit(0, -1, -0.1); y = unit(0, -0.1, 1); x = np.array([1.0, 0, 0]); q = a - math.pi / 2; d = f * np.cos(e)[..., None] + (x * np.cos(q)[..., None] + y * np.sin(q)[..., None]) * np.sin(e)[..., None]
    c = H + (0, -0.016, -0.02); R = np.array([0.088, 0.086, 0.094]); return c + d / np.sqrt(((d / R) ** 2).sum(-1, keepdims=True))


def add_fur(b, tree):
    white = (WHITED, WHITE, WHITEL)
    tier(b, "beardlow", ruff_at, 8, lambda u: 58 + 0 * u, lambda u: 114 - 4 * np.sin(np.pi * u), "head", white, deep=0.4, bump=0.007, thick=0.02, rise=0.03, per=9, nv=7, seed=4, sway=0.6, jitter=0.45)
    tier(b, "beard", ruff_at, 7, lambda u: 47 + 3 * np.sin(np.pi * u), lambda u: 88 + 0 * u, "head", white, deep=0.42, bump=0.007, thick=0.018, rise=0.024, per=9, nv=7, seed=7, sway=0.6, jitter=0.45)
    at = caster(tree, lambda u, v: (np.array([u * 1.3, -0.5, v]), unit(-u * 1.2, 1, 0)))
    tier(b, "bib", lambda u, s: at(np.ravel(u) * 0.24 - 0.12, np.ravel(s), np.zeros(np.size(u))).reshape(*np.shape(u), 3), 6, lambda u: 0.585 + 0 * u, lambda u: 0.488 + 0.075 * np.abs(2 * u - 1) ** 1.2, "body", white, deep=0.4, bump=0.007, thick=0.014, rise=0.008, per=8, nv=7, seed=3, sway=0.4)
    # the crest: broad locks that rise out of the band and are swept back, two of them black
    rs = np.random.RandomState(3)
    for i, (x, y, l, w, up, col) in enumerate(((0.0, -0.07, 0.115, 0.034, 0.9, 1), (0.036, -0.066, 0.108, 0.032, 0.85, 0), (-0.036, -0.066, 0.108, 0.032, 0.85, 1), (0.062, -0.045, 0.1, 0.03, 0.7, 1), (-0.062, -0.045, 0.1, 0.03, 0.7, 0), (0.018, -0.03, 0.12, 0.036, 0.85, 1), (-0.02, -0.03, 0.12, 0.036, 0.8, 0),
                                                (0.05, -0.01, 0.11, 0.034, 0.6, 0), (-0.05, -0.01, 0.11, 0.034, 0.6, 1), (0.0, 0.01, 0.125, 0.038, 0.6, 1), (0.066, 0.02, 0.1, 0.03, 0.35, 1), (-0.066, 0.02, 0.1, 0.03, 0.35, 0), (0.025, 0.045, 0.11, 0.035, 0.3, 0), (-0.028, 0.045, 0.11, 0.035, 0.3, 1))):
        p = H + np.array([x, y + 0.01, 0.066 - 0.6 * abs(x) * 0.3 - max(y, 0) * 0.5]); o = unit(x * 5, -0.1, 1); d = unit(x * 2.2, 0.75, up)
        b.add(f"crest{i}", lick([p - o * 0.02, p + o * 0.028 + d * l * 0.12, p + o * 0.032 + d * l * 0.5, p + o * 0.018 + d * l * 0.8 + (0, 0.01, 0), p + o * 0.012 + d * l * 1.02 + (0, 0.03, 0.004)], [w * 0.8, w, w * 0.85, w * 0.5, 0.0015], o, 0.55), WHITEL if col else WHITE, "head", fuse=False)
    for i, (x, w) in enumerate(((0.054, 0.0125), (-0.05, 0.0125), (0.084, 0.009))):
        s = 1 if x > 0 else -1; p = H + np.array([x, -0.06 + (0.05 if abs(x) > 0.07 else 0), 0.062 - abs(x) * 0.12])
        b.add(f"dark{i}", lick([p + (0, -0.018, 0.012), p + (0.006 * s, -0.01, 0.045), p + (0.01 * s, 0.02, 0.068), p + (0.016 * s, 0.056, 0.082)], [w * 0.7, w, w * 0.8, 0.0012], (s * 0.3, -0.7, 0.7), 0.5), BLACK, "head", fuse=False)
    # the mane down the back of the neck and over the shoulders, to a point between them
    S = back_at(tree)
    tier(b, "mane", lambda u, s: S(u * 2 - 1, s), 9, lambda u: 0.12 + 0 * u, lambda u: 0.98 - 0.5 * np.abs(2 * u - 1) ** 1.2, "body", white, deep=0.26, bump=0.006, thick=0.022, rise=0.006, per=8, nv=9, seed=12, sway=0.3, jitter=0.35)
    tier(b, "nape", lambda u, s: S(u * 1.3 - 0.65, s), 7, lambda u: -0.02 + 0 * u, lambda u: 0.5 - 0.2 * np.abs(2 * u - 1) ** 1.3, "body", white, deep=0.3, bump=0.008, thick=0.022, rise=0.012, per=8, nv=8, seed=5, sway=0.6, jitter=0.4)


def add_band(b, tree):
    """The captain's band: a strip of cloth right round the brow, tan with a camouflage of black, knotted behind."""
    c, z0, high, n, m = np.array([0, H[1] + 0.004, 0]), H[2] + 0.052, 0.046, 200, 9; R = []
    A = 2 * math.pi * np.arange(n) / n; D = np.stack([np.sin(A), -np.cos(A), 0 * A], 1); Z = z0 - 0.006 * np.cos(A)
    for d, z in zip(D, Z):
        r = 0.05
        for t in (-0.45, -0.2, 0, 0.2, 0.45):
            q = tree.ray_cast(Vector(c + d * 0.5 + np.array([0, 0, z + t * high])), Vector(-d)); r = max(r, float((np.array(q[0]) - c) @ d) if q[0] is not None else 0)
        R.append(r)
    R = np.array(R)
    for _ in range(8):
        R = np.maximum((np.roll(R, 1) + 2 * R + np.roll(R, -1)) / 4, R - 0.001)
    v = np.linspace(-1, 1, m); top = np.array([[c + d * (r + 0.0085 * (1 - 0.35 * abs(q) ** 4)) + np.array([0, 0, z + q * high / 2]) for q in v] for d, z, r in zip(D, Z, R)]); low = np.array([[c + d * (r - 0.012) + np.array([0, 0, z + q * high / 2]) for q in v[::-1]] for d, z, r in zip(D, Z, R)])
    G = np.concatenate([top, low], 1); k = 2 * m; F = [[i * k + j, i * k + (j + 1) % k, ((i + 1) % n) * k + (j + 1) % k, ((i + 1) % n) * k + j] for i in range(n) for j in range(k)]
    a = np.degrees(A); a = np.where(a > 180, a - 360, a)[:, None]; q = v[None]
    # a chevron over the brow, and slanting blots that thin toward the back
    w = np.minimum.reduce([np.abs(np.abs(a) - 15 - 13 * q) - 6.5 - 2.5 * q, np.abs(np.abs(a) - 41 + 12 * q) - 7 - 2 * q, np.abs(np.abs(a) - 66 - 12 * q) - 7 + 2.5 * np.cos(5 * q), np.abs(np.abs(a) - 96 + 12 * q) - 8, np.abs(np.abs(a) - 128 - 10 * q) - 8, np.abs(np.abs(a) - 160 + 10 * q) - 7, 5 * (1.02 - np.abs(q)) - 0.4 + 0 * a])
    t = smoothstep(-1.6, 1.6, w); C = srgb(BANDK) * (1 - t[..., None]) + srgb(BANDT) * t[..., None]; C = np.concatenate([C, np.tile(srgb(BANDK), (n, m, 1))], 1)
    b.add("band", outward((G.reshape(-1, 3), F)), None, "head", tint=C.reshape(-1, 3), fuse=False, surface="cloth")
    K = c + np.array([0.012, R[n // 2] + 0.01, z0 + 0.004])
    b.add("knot", outward(ell(K, (0.018, 0.013, 0.017), sub=3)), BANDT, "head", fuse=False, surface="cloth")
    for i, (P, w_) in enumerate((([(0, 0, 0), (0.022, 0.014, -0.014), (0.04, 0.028, -0.04), (0.052, 0.05, -0.066)], [0.018, 0.028, 0.034, 0.038]), ([(0, 0, 0), (-0.014, 0.014, -0.02), (-0.02, 0.03, -0.048), (-0.014, 0.054, -0.076)], [0.018, 0.027, 0.032, 0.036]))):
        tj.sash(b, f"bandend{i}", [K + np.array(p) for p in P], w_, BANDK, BANDT, bone="head", face=(0.2, 1, 0.1), thick=0.01, edge=0.2)


def add_face(b, tree):
    at = caster(tree, lambda u, v: (np.array([u * 1.3, -0.5, v]), unit(-u * 0.9, 1, 0))); z = H[2]
    b.add("mouth", cutout(at, so.stroke([(-0.044, z - 0.066), (-0.024, z - 0.056), (0, z - 0.053), (0.024, z - 0.056), (0.044, z - 0.066)], 0.0075), 0.003, 0.008, 0.008), INK, "head", fuse=False, surface="skin")
    for s in (1, -1):
        b.add(f"hole{s}", cutout(at, so.oval(0.0072, 0.0052, (0.0135 * s, z - 0.031), n=12), 0.0028, 0.007, 0.007), INK, "head", fuse=False, surface="skin")
        b.add(f"fold{s}", cutout(at, so.stroke([(s * 0.026, z - 0.022), (s * 0.038, z - 0.034), (s * 0.044, z - 0.048)], 0.0045), 0.0026, 0.007, 0.008), SKIND, "head", fuse=False, surface="skin")


# ==== the belt and the berries =========================================================================================================
def berry(b, name, c, r, bone, seed=0, tilt=(0.3, -0.4, 1)):
    """A green berry with a knobbled skin, parted by three deep seams."""
    V, F = ell((0, 0, 0), (1, 1, 1), sub=4); rs = np.random.RandomState(seed); K = rs.normal(size=(60, 3)); K /= np.linalg.norm(K, axis=1, keepdims=True)
    y = unit(*tilt); x = unit(*np.cross(y, (0.2, 1, 0))); w = np.cross(x, y); L = np.stack([V @ x, V @ y, V @ w], 1); a = np.arctan2(L[:, 0], L[:, 2]) + 0.35 * L[:, 1]
    d = np.sort(np.arccos(np.clip(V @ K.T, -1, 1)), axis=1); knob = np.clip(1 - (d[:, 0] / 0.24) ** 2, 0, 1); seam = np.exp(-((np.abs(((a / (2 * math.pi / 3) + 0.5) % 1) - 0.5) * (2 * math.pi / 3) * np.sqrt(np.clip(1 - L[:, 1] ** 2, 0, 1))) / 0.075) ** 2)
    P = V * (0.95 + 0.06 * knob - 0.12 * seam)[:, None] * np.array([1, 1, 1.04]); t = np.clip(0.42 + 0.35 * knob + 0.25 * V[:, 2] - 0.7 * seam, 0, 1)
    b.add(name, outward((P * r + np.array(c, float), F)), None, bone, tint=ramp(t, [(0, BERRYD), (0.5, BERRY), (1, BERRYL)]), fuse=False, surface="shell")


def add_belt(b, tree):
    """Four vines wound on one another round the waist, leaves on them, a berry at its +X hip."""
    n = 46; A = 2 * math.pi * np.arange(n) / n; Zb = 0.325; R = []
    for a in A:
        d = np.array([math.sin(a), -math.cos(a), 0]); q = tree.ray_cast(Vector(d * 0.5 + np.array([0, 0.01, Zb])), Vector(-d)); R.append(float((np.array(q[0]) - (0, 0.01, 0)) @ d))
    R = np.array(R); R = (np.roll(R, 1) + R + np.roll(R, -1)) / 3; Vs, Fs, Cs, o = [], [], [], 0
    from sculptkit import loop
    for i in range(5):
        ph = 2 * math.pi * i / 5; w = (3 if i % 2 else -4) * A + ph; r = R + 0.008 + 0.008 * np.cos(w); z = Zb + 0.017 * np.sin(w) + 0.008 * np.sin(2 * A + i)
        V, F = loop([(math.sin(a) * q, 0.01 - math.cos(a) * q, h) for a, q, h in zip(A, r, z)], 0.0088, seg=7, per=2); Vs.append(V); Fs += [[j + o for j in f] for f in F]; o += len(V); Cs.append(np.tile(srgb(VINE if i % 2 else VINE2), (len(V), 1)) * (0.8 + 0.25 * np.clip((V[:, 2] - Zb) / 0.02, -1, 1))[:, None])
    b.add("belt", (np.vstack(Vs), Fs), None, "body", tint=np.clip(np.vstack(Cs), 0, 1), fuse=False, surface="leaf")
    rs = np.random.RandomState(6)
    for i, (a, up) in enumerate(((-88, 1), (-70, -1), (-58, 1), (-38, -1), (-16, 1), (2, -1), (22, 1), (84, 1), (98, -1), (130, 1), (150, -1), (172, 1), (196, -1), (216, 1), (238, -1), (252, 1))):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); r = np.interp(a % 360, np.degrees(A), R); p = d * (r + 0.012) + np.array([0, 0.01, Zb + 0.014 * up])
        petal(b, f"beltleaf{i}", p, d * 0.45 + np.array([math.cos(q), math.sin(q), 0]) * rs.uniform(-0.6, 0.6) + np.array([0, 0, up * 1.0]), d + np.array([0, 0, 0.3]), rs.uniform(0.042, 0.054), 0.024, [(0, "#3F6A28"), (0.5, LEAF), (1, "#7FAE50")], "body", curl=0.15, thick=0.009)
    q = math.radians(50); berry(b, "beltberry", (math.sin(q) * 0.15, 0.01 - math.cos(q) * 0.142, Zb + 0.004), 0.054, "body", 4)


# ==== the arms, a mesh of their own =====================================================================================================
S_, E_, W_ = np.array((0.186, -0.004, 0.55)), np.array((0.265, 0.008, 0.405)), np.array((0.282, -0.062, 0.25))


def limb_at(tree, A, B, s, out=(1, 0.0, 0.0), reach=0.14):
    """Places round a limb: u in degrees from its outer side toward the front, v from 0 at A to 100 at B; s its side."""
    m = np.array([s, 1, 1.0]); A, B = A * m, B * m; d = unit(*(B - A)); o = np.array(out, float) * m; o = unit(*(o - d * (o @ d))); x = np.cross(d, o); x = x if x[1] < 0 else -x
    def ray(u, v):
        q = o * math.cos(math.radians(u)) + x * math.sin(math.radians(u)); return A + (B - A) * v / 100 + q * reach, -q
    return caster(tree, ray)


def jagged(c, a, h, n, deep, seed, down=0.35, top=0.3):
    """A torn patch's outline: n points round c, a and h its half width and height, its lower points the longer."""
    rs = np.random.RandomState(seed); O = []
    for i in range(2 * n):
        t = 2 * math.pi * (i + rs.uniform(-0.25, 0.25)) / (2 * n); lo = max(-math.cos(t), 0); g = (1 + down * lo * rs.uniform(0.3, 1)) if i % 2 else 1 - deep * (top + (1 - top) * lo) * rs.uniform(0.7, 1)
        O.append((c[0] + a * g * math.sin(t), c[1] - h * g * math.cos(t)))
    return O


def add_arms(b):
    b.add("delt", ell((0.188, 0.0, 0.552), (0.09, 0.096, 0.086), rot=(0, 20, 0)), WHITE, "arm{s}", mirror=True)
    b.add("upper", tube([S_, (S_ + E_) / 2 + (0.006, -0.004, 0.004), E_], [0.076, 0.085, 0.066], seg=22), WHITE, "arm{s}", mirror=True)
    b.add("fore", tube([E_, E_ * 0.62 + W_ * 0.38 + (0.012, 0, 0), E_ * 0.2 + W_ * 0.8, W_], [0.066, 0.083, 0.064, 0.05], seg=22), WHITE, "arm{s}", mirror=True)
    Ball = np.array((-0.224, -0.13, 0.198))
    tj.hand(b, "R", "armR", W_ + (0, -0.004, -0.018), (-0.08, -0.22, -1), (-0.95, -0.1, 0.05), 0.1, SKIN, NAIL, curl=0.62)
    tj.hand(b, "L", "armL", W_ * (-1, 1, 1) + (0, -0.004, -0.018), (0.12, -0.3, -1), (0.8, -0.62, 0.15), 0.1, SKIN, NAIL, curl=0.68)
    tree = b.skin(0.0078, 4)
    berry(b, "berry", Ball, 0.06, "armL", 9, (0.5, -0.3, 1))
    for s, side in ((1, "R"), (-1, "L")):
        bone = "arm" + side; m = np.array([s, 1, 1.0]); kw = dict(fuse=False)
        up, fo = limb_at(tree, S_ + (0, 0, 0.02), E_, s), limb_at(tree, E_, W_, s)
        b.add(f"shoulder{side}", cutout(up, jagged((8, 22), 72, 40, 11, 0.3, 21, 0.3), 0.003, 0.012, 14), ORANGE, bone, **kw)
        b.add(f"shoulderk{side}", cutout(up, jagged((-14, 36), 46, 28, 9, 0.42, 5, 0.45), 0.006, 0.012, 14), BLACK, bone, **kw)
        b.add(f"fore{side}", cutout(fo, jagged((-4, 42), 62, 46, 10, 0.34, 8, 0.25, 0.8), 0.003, 0.012, 14), ORANGE, bone, **kw)
        b.add(f"forek{side}", cutout(fo, jagged((-8, 46), 38, 30, 8, 0.4, 14, 0.3, 0.8), 0.006, 0.012, 14), BLACK, bone, **kw)
        w = lambda P, w_: [(q[0], q[1]) for q in so.stroke(P, w_)]
        if s > 0:
            b.add("stripe0", cutout(up, w([(-60, 74), (-20, 70), (30, 78), (72, 92)], 9), 0.003, 0.01, 9), ORANGE, bone, **kw)
            b.add("stripe1", cutout(up, w([(-62, 88), (-24, 84), (16, 92), (42, 101)], 8), 0.003, 0.01, 9), BLACK, bone, **kw)
        d = unit(*(W_ - E_)) * m; base = (W_ + (0, -0.004, -0.018)) * m
        cuff(b, f"cuff{side}", (E_ * 0.2 + W_ * 0.8) * m, base + d * 0.016, 0.048, 0.058, 7, bone, 6)
    # the wraps on its +X wrist: three turns of cloth, orange and black, each a little aslant
    from sculptkit import torus
    d = unit(*(W_ - E_))
    for i, (t, r, col, lean) in enumerate(((0.6, 0.076, ORANGE, 0.1), (0.7, 0.0725, BLACK, -0.12), (0.79, 0.068, ORANGED, 0.08), (0.65, 0.0768, BLACKL, 0.32))):
        c = E_ + (W_ - E_) * t + (0.006 * (1 - t), 0, 0); ax = unit(*(d + np.array([0, lean, lean * 0.4]))); V, F = torus(c, ax, r, 0.0115 if i < 3 else 0.008, seg=34, rseg=8)
        h = (V - c) @ ax; V = V + ax * (h * 0.55)[:, None]; b.add(f"wrap{i}", (V, F), col, "armR", fuse=False, surface="cloth")


STERN = [(-1.0, -0.34), (-0.5, 0.04), (0.05, 0.34), (0.6, 0.6), (1.0, 0.58), (1.02, -0.02), (0.66, -0.66), (0.05, -0.9), (-0.6, -0.8)]


def scrummian(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_trunk(b); trunk = b.skin(0.0078)
    add_legs(b); add_head(b); tree = b.skin(0.0078)
    b.add("tailstub", tube([(0, 0.07, 0.3), (0.012, 0.13, 0.288), (0.024, 0.175, 0.27)], [0.028, 0.036, 0.024]), WHITE, "tail")
    for i, (dx, dz) in enumerate(((0, 0), (0.02, 0.008), (-0.018, 0.004))):
        b.add(f"tailtip{i}", lick([(0.016 + dx * 0.4, 0.14, 0.284 + dz), (0.022 + dx, 0.18, 0.272 + dz), (0.028 + dx * 1.4, 0.206, 0.252 + dz), (0.03 + dx * 1.8, 0.222, 0.232 + dz)], [0.022, 0.024, 0.016, 0.0015], (0, 0, 1), 0.7), WHITEL if i else WHITE, "tail", fuse=False)
    add_chest(b, trunk); add_fur(b, trunk); add_band(b, tree); add_face(b, tree); add_belt(b, trunk)
    big = b.grow((0, -0.06, 0.57), 1.13); tree = b.skin(0.0092)
    b.build(voxel=0.0092, smooth=4, band=0.005, wband=0.035)
    ex.eyes_of(b, tree, big(H + (0.036, -0.09, 0.002)), (0.34, -0.93, 0.04), (0.0265, 0.021), STERN,
               [(None, "#EFE9DC", None), (so.oval(0.42, 0.66, (-0.12, -0.02), n=16), "#1D1513", None), (so.oval(0.13, 0.18, (0.02, 0.16), n=10), "#FFFFFF", None)], INK,
               brow=(0.0, 0.55), line=0.32, fine=0.008, rim=1.24, lashes=([(-1.3, -0.4), (-0.55, 0.12), (0.05, 0.44), (0.6, 0.7), (1.15, 0.74)], 0.008))
    add_arms(b)
    b.build(voxel=0.0098, smooth=4, band=0.005, wband=0.03, name="arms")
    k.export(out)


if __name__ == "__main__":
    scrummian(*args())
