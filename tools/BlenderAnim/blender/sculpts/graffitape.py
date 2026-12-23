# Graffitape (No. 2945 of our own, grown from Grafaiai) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/graffitape.py -- <the export's Graffitape.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2945-Graffitape.jpg) and its three views: Grafaiai grown out of its
# mask and its goggle eyes into a lean lemur of charcoal and grey on bent legs, a black band over amber slit eyes, great
# ears whose split tips have been in the paint (red on one side, violet on the other), one hand hanging and one held out
# with its palm up, ten fingers in ten colours, a curl of three paints down its front; and what a player must see first,
# a long tail painted from end to end that comes round behind its heels and ends in a brush as big as its head.
# Marks are traced from the sheet's front view in its own pixels (body_px, head_px).
# Joints: body (0, 0, 0.264), arm (0.045, 0, 0.33), tail (0, 0.04, 0.209), head (0, -0.01, 0.363), ear (0.06, 0, 0.451),
# leg (0.035, 0, 0.198).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, srgb, unit, spline, frames, smoothstep, inside, outward, sibling, args

gl, ra, so = sibling("glacirune"), sibling("raitenko"), sibling("somnarna")
Bird, ramp = gl.Bird, gl.ramp
cutout, caster = sibling("totemsight").cutout, sibling("cerberhound").caster
lick, brush = sibling("kirinine").lick, sibling("lelenui").brush
tress = sibling("majesthound").tress
eased = sibling("mephitarch").eased

DARK, DARKL, GREY, GREYL, GREYD = "#383B44", "#464A55", "#85868C", "#9A9BA1", "#6A6A72"
BAND, INNER, INK, NOSE = "#24262E", "#5E525C", "#17181E", "#5A4A55"
MAG, PUR, GRN = "#C02C9C", "#7F3FB4", "#4FAE58"
RED, ORANGE, YELLOW, GREEN, BLUE, PINK, VIOLET = "#D0343C", "#EE7426", "#EDB824", "#45B04E", "#2F78C8", "#D84AA0", "#8A3CB8"

H, HR = np.array([0.0, -0.012, 0.443]), np.array([0.0745, 0.077, 0.069])       # the skull


def body_px(X, Z):
    """x and z of a place on the sheet's front view, below the neck (its long body brought to the skeleton's)."""
    return (X - 290) * 0.00102, float(np.interp(Z, [215, 262, 430, 530], [0.372, 0.336, 0.203, 0.125]))


def head_px(X, Z):
    return (X - 300) * 0.00128, H[2] + (157 - Z) * 0.00128


def locks(b, name, rows, colour, bone, w=0.014, f=0.5, tint=None):
    """Points of fur: (root, the way it goes, its length, the way its face looks) each."""
    for i, (p, d, l, n) in enumerate(rows):
        p, d, n = np.array(p, float), unit(*d), np.array(n, float); q = w * (0.85 + 0.3 * ((i * 7) % 5) / 4)
        V, F = lick([p - d * l * 0.35, p + d * l * 0.12, p + d * l * 0.6, p + d * l], [q * 0.8, q, q * 0.62, 0.001], n, f)
        t = np.clip(((V - p) @ d) / l, 0, 1); b.add(f"{name}{i}", (V, F), None, bone, tint=ramp(t, tint or [(0, colour), (1, colour)]), fuse=False, surface="fur")


def add_body(b):
    b.add("chest", ell((0, 0.002, 0.312), (0.051, 0.04, 0.041)), DARK, "body")
    b.add("waist", ell((0, 0.004, 0.262), (0.039, 0.034, 0.05)), DARK, "body")
    b.add("hips", ell((0, 0.008, 0.212), (0.049, 0.041, 0.036)), DARK, "body")
    b.add("neck", tube([(0, 0.004, 0.335), (0, -0.002, 0.385)], [0.032, 0.033]), DARK, "body")
    b.add("cap", ell((0.049, 0.004, 0.331), (0.027, 0.029, 0.026), rot=(0, 24, 0)), GREY, "body", mirror=True)


def add_legs(b):
    b.add("thigh", tube([(0.034, 0.008, 0.2), (0.05, -0.012, 0.162), (0.061, -0.034, 0.118)], [0.036, 0.0335, 0.0245]), DARK, "leg{s}", mirror=True)
    b.add("shin", tube([(0.061, -0.034, 0.118), (0.06, -0.006, 0.082), (0.058, 0.02, 0.046), (0.058, 0.014, 0.022)], [0.0245, 0.0215, 0.0165, 0.0165]), DARK, "leg{s}", mirror=True)
    b.add("foot", ell((0.063, -0.014, 0.0135), (0.0215, 0.042, 0.0135)), GREY, "leg{s}", mirror=True)
    for i, (x, y) in enumerate(((0.044, -0.05), (0.058, -0.059), (0.072, -0.057), (0.085, -0.047))):
        b.add(f"toe{i}", ell((x, y, 0.009), (0.0085, 0.014, 0.009)), GREY, "leg{s}", mirror=True)
    b.add("heel", ell((0.059, 0.02, 0.017), (0.016, 0.017, 0.017)), GREY, "leg{s}", mirror=True)


ARMR = [(0.056, 0.002, 0.33), (0.094, 0.006, 0.279), (0.12, -0.012, 0.25), (0.148, -0.05, 0.284)]
ARML = [(-0.056, 0.002, 0.33), (-0.092, 0.012, 0.272), (-0.112, 0.004, 0.232), (-0.118, -0.028, 0.186)]


def add_arms(b):
    for P, bone, d in ((ARMR, "armR", (0.62, -0.3, 0.42)), (ARML, "armL", (-0.12, -0.25, -1))):
        b.add(bone, tube(P, [0.024, 0.0205, 0.0195, 0.0145]), DARK, bone)
        d = unit(*d); w = np.array(P[-1]); s = 1 if bone == "armR" else -1
        # the palm and its five fingers, each in a paint of its own that has run back over the knuckle
        n = unit(0.1, -0.9, 0.5) if s > 0 else unit(-0.25, -1, 0.1); a = unit(*np.cross(n, d)); c = w + d * 0.022
        M = np.stack([a, np.cross(d, a), d], 1); V, F = ell((0, 0, 0), (0.0205, 0.0115, 0.0225)); b.add("palm" + bone, (V @ M.T + c, F), GREY, bone)
        b.add("wrist" + bone, tube([w - d * 0.004, c], [0.0125, 0.0145]), GREY, bone)
        fan = ((-1.05, 0.036, RED), (-0.36, 0.046, ORANGE), (-0.06, 0.05, GREEN), (0.24, 0.047, BLUE), (0.56, 0.038, PINK)) if s > 0 else ((1.05, 0.036, RED), (0.36, 0.046, YELLOW), (0.06, 0.05, GREEN), (-0.24, 0.047, BLUE), (-0.56, 0.038, VIOLET))
        for i, (q, l, col) in enumerate(fan):
            o = unit(*(d * math.cos(q) + a * math.sin(q) + n * (0.12 if s > 0 else 0.1))); r = c + a * math.sin(q) * 0.0175 + d * (0.0115 * math.cos(q) - 0.002 * (i == 0))
            curl = np.array([0, 0, 1.0]) * 0.3 if s > 0 else n * -0.1; Q = [r, r + o * l * 0.5, r + unit(*(o + curl * 0.6)) * l]
            V, F = tube(Q, [0.0105, 0.0098, 0.0084], seg=12, per=4); t = np.clip(((V - r) @ o) / l, 0, 1); ang = np.arctan2((V - r) @ a, (V - r) @ n)
            k = smoothstep(0.02, 0.1, t - 0.13 - 0.09 * np.sin(3 * ang + i))[:, None]; C = srgb(GREY) * (1 - k) + srgb(col) * k
            tip = smoothstep(0.8, 0.95, t)[:, None] * 0.35; C = C * (1 - tip) + srgb("#FFFFFF") * tip * 0.4 + C * tip * 0.6
            b.add(f"finger{bone}{i}", outward((V, F)), None, bone, tint=C, fuse=False, surface="skin")
        # the cuff of dark fur over the wrist, a tuft at the elbow
        e = w - d * 0.002; fore = unit(*(np.array(P[-1]) - P[-2])); u, v = unit(*np.cross(fore, (0.2, 0.3, 1))), None; v = np.cross(fore, u)
        locks(b, "cuff" + bone, [(np.array(P[-1]) - fore * 0.006 + (u * math.cos(g) + v * math.sin(g)) * 0.0105, fore + (u * math.cos(g) + v * math.sin(g)) * 0.3, 0.019 + 0.006 * (j % 2), u * math.cos(g) + v * math.sin(g)) for j, g in enumerate(np.linspace(0, 2 * math.pi, 7, endpoint=False))], DARK, bone, w=0.0085)
        el = np.array(P[2]); locks(b, "elbow" + bone, [(el + np.array([0.004 * s, 0.012, -0.004]), (0.35 * s, 0.7, -0.6), 0.032, (1, 0, 0)), (el + np.array([0.002 * s, 0.013, 0.012]), (0.3 * s, 0.9, 0.05), 0.026, (1, 0, 0))], DARK, bone, w=0.011)


def add_head(b):
    b.add("skull", ell(H, HR), DARK, "head")
    b.add("face", ell(H + (0, -0.03, -0.014), (0.0655, 0.05, 0.05)), GREY, "head")
    b.add("muzzle", ell(H + (0, -0.071, -0.033), (0.029, 0.027, 0.021)), GREY, "head")
    b.add("jaw", ell(H + (0, -0.052, -0.05), (0.032, 0.03, 0.017)), GREY, "head")
    grey = [(-52, 131), (-28, 117), (-12, 126), (0, 141), (12, 126), (28, 117), (52, 131), (61, 162), (50, 196), (26, 213), (0, 217), (-26, 213), (-50, 196), (-61, 162)]
    O = np.array([head_px(300 + x, z) for x, z in grey])
    def mask(P):
        d, odd = np.full(len(P), 1e9), np.zeros(len(P), bool); q = P[:, [0, 2]]
        for a, c in zip(O, np.roll(O, -1, axis=0)):
            e = c - a; t = np.clip(((q - a) @ e) / (e @ e), 0, 1); d = np.minimum(d, np.linalg.norm(q - a - t[:, None] * e, axis=1)); x = (a[1] > q[:, 1]) != (c[1] > q[:, 1])
            odd ^= x & (q[:, 0] < (c[0] - a[0]) * (q[:, 1] - a[1]) / (c[1] - a[1] + 1e-12) + a[0])
        return inside(np.where(odd, -d, d), 0.0025) * inside(P[:, 1] - H[1] + 0.022, 0.004)
    b.paint(lambda P: 1.0 * inside(np.abs(P[:, 0]) - 1, 1), DARK, on=["skull", "face"])
    b.paint(mask, GREY, on=["skull", "face", "muzzle", "jaw"])


def ear_at(s):
    """The plane of an ear, cupped, seen from ahead: u outward and v up in the drawing's pixels from the ear's root."""
    o = np.array([0.054, 0.004, H[2] + 0.006]); ex, ez = unit(0.95, 0.3, 0), unit(0, 0.1, 1); n = -np.cross(ez, ex); n = n * (1 if n[1] < 0 else -1); q = 0.00118
    def at(u, v, l):
        u, v, l = np.ravel(u) * q, np.ravel(v) * q, np.ravel(l)
        P = o + np.outer(u, ex) + np.outer(v, ez) + np.outer(l + 1.6 * (v - 0.35 * u - 0.012) ** 2 / 0.09 * 0.55, n)
        return P * np.array([s, 1, 1.0])
    return at


EAR = [(0, 42), (28, 58), (62, 68), (84, 74), (110, 92), (104, 77), (140, 73), (116, 62), (132, 52), (106, 44), (98, 24), (84, 2), (62, -16), (36, -25), (6, -20)]


def add_ears(b):
    for s, bone in ((1, "earR"), (-1, "earL")):
        at = ear_at(s); A, B, D = (VIOLET, BLUE, "#A63CC8") if s > 0 else (RED, ORANGE, "#D83A34")
        V, F = outward(cutout(at, EAR, 0.0, 0.013, 16)); b.add("ear" + bone, (V, F), DARK, bone, fuse=False)
        c = np.array([52, 24.0]); inn = [(10, 26), (34, 40), (64, 50), (88, 52), (98, 42), (94, 24), (80, 4), (60, -9), (36, -17), (12, -12)]
        b.add("inner" + bone, outward(cutout(at, inn, 0.0035, 0.007, 14)), GREY, bone, fuse=False)
        b.add("hollow" + bone, outward(cutout(at, [(8, 22), (30, 33), (54, 38), (66, 30), (62, 12), (46, -4), (28, -10), (10, -8)], 0.0055, 0.006, 14)), INNER, bone, fuse=False)
        # the tip that has been in the paint, on both faces of it, a second colour bleeding down from it
        tip2 = [(78, 74.4), (110, 93), (104.5, 77.5), (141, 73.4), (116.6, 62), (133, 52), (107, 43.6), (100, 26), (93, 30), (95, 42), (88, 44), (86, 54), (76, 56), (74, 64), (64, 69)]
        tip = [(92, 80), (110.5, 94), (105, 78), (142, 73.8), (117, 62), (134, 52), (107.5, 43), (104, 34), (98, 42), (100, 54), (90, 56), (92, 66)]
        b.add("tipb" + bone, outward(cutout(at, tip2, 0.0055, 0.0195, 12)), B, bone, fuse=False)
        b.add("tipa" + bone, outward(cutout(at, tip, 0.0072, 0.023, 12)), A, bone, fuse=False)
        for i, (u, v, l, g) in enumerate(((8, 24, 0.04, 0.3), (10, 8, 0.044, 0.05), (8, -8, 0.036, -0.25))):
            p = at(np.array([u]), np.array([v]), np.array([0.009]))[0]; locks(b, f"wisp{bone}{i}", [(p, (s, -0.1, g), l, (0, -1, 0.1))], GREYL, bone, w=0.011, tint=[(0, GREYD), (0.5, GREY), (1, GREYL)])


def add_fur(b):
    f = lambda a, z: (H[0] + math.sin(math.radians(a)) * HR[0] * math.sqrt(max(0, 1 - ((z) / HR[2]) ** 2)), H[1] - math.cos(math.radians(a)) * HR[1] * math.sqrt(max(0, 1 - (z / HR[2]) ** 2)), H[2] + z)
    # the crown: a few spikes that stand up and back
    for i, (x, y, L, dx, w) in enumerate(((0.0, -0.036, 0.062, 0.12, 0.024), (-0.028, -0.032, 0.04, -0.7, 0.02), (0.028, -0.026, 0.05, 0.35, 0.021), (-0.012, 0.0, 0.05, -0.15, 0.018), (0.018, 0.004, 0.044, 0.3, 0.017), (0.046, -0.006, 0.034, 0.75, 0.014), (-0.046, -0.006, 0.034, -0.8, 0.014), (0.0, 0.03, 0.038, 0.0, 0.017))):
        z = HR[2] * math.sqrt(1 - (x / HR[0]) ** 2 - ((y - H[1]) / HR[1]) ** 2); locks(b, f"crown{i}", [((x, y, H[2] + z - 0.006), (dx, 0.45, 1), L, (0, -1, 0.3))], DARK, "head", w=w, f=0.6)
    # the cheeks' ruff, down and out
    R = []
    for s in (1, -1):
        for a, z, L, dz in ((62, -0.014, 0.034, -0.15), (58, -0.032, 0.036, -0.7), (50, -0.048, 0.032, -1.3), (88, -0.02, 0.036, -0.5), (84, -0.042, 0.036, -1.2), (112, -0.032, 0.034, -0.9)):
            p = f(a * s, z); R.append((p, (math.sin(math.radians(a)) * s, -math.cos(math.radians(a)) * 0.4 + 0.12, dz), L, (0.25 * s, -1, 0.2)))
    locks(b, "cheek", R, DARK, "head", w=0.0145)
    # the ruff under the head, and the pale shoulders' points
    R = [((math.sin(a) * 0.033, 0.002 - math.cos(a) * 0.033, 0.366), (math.sin(a), -math.cos(a) * 0.8, -0.4 - 0.25 * (i % 2)), (0.034 + 0.01 * (i % 2)) * (0.72 if math.cos(a) > 0.5 else 1), (math.sin(a), -math.cos(a), 0.8)) for i, a in enumerate(np.linspace(0.26, 2 * math.pi + 0.26, 12, endpoint=False))]
    locks(b, "ruff", R, DARK, "body", w=0.0145)
    R = []
    for s in (1, -1):
        for x, y, z, d, L in ((0.066, -0.016, 0.333, (1, -0.3, -0.05), 0.026), (0.072, -0.012, 0.32, (0.8, -0.2, -0.9), 0.03), (0.07, 0.014, 0.323, (0.8, 0.4, -0.8), 0.03), (0.058, 0.026, 0.316, (0.4, 0.5, -1), 0.028)):
            R.append(((x * s, y, z), (d[0] * s, d[1], d[2]), L, (0.5 * s, -0.8 if y < 0 else 0.8, 0.3)))
    locks(b, "pale", R, GREY, "body", w=0.0185, f=0.36)

    locks(b, "hip", [((0.047 * s, 0.022, 0.214), (0.6 * s, 0.7, -0.5), 0.03, (0.6 * s, 0.4, 1)) for s in (1, -1)] + [((0.0, 0.045, 0.226), (0.0, 1, 0.1), 0.026, (0, 0, 1)), ((0.02, 0.042, 0.206), (0.5, 0.9, -0.3), 0.026, (0, 0, 1)), ((-0.02, 0.042, 0.206), (-0.5, 0.9, -0.3), 0.026, (0, 0, 1))], DARK, "body", w=0.013)
    locks(b, "knee", [((0.067 * s, -0.045, 0.11), (0.5 * s, -0.3, -1), 0.024, (0.4 * s, -1, 0)) for s in (1, -1)], DARK, "legR", w=0.011)
    for p in b.k.parts:
        if p["name"] == "knee1":
            p["bone"] = "legL"


TAIL = [(0, 0.036, 0.208), (-0.055, 0.08, 0.208), (-0.14, 0.112, 0.186), (-0.212, 0.115, 0.132), (-0.228, 0.108, 0.075), (-0.178, 0.112, 0.037), (-0.08, 0.12, 0.028), (0.025, 0.112, 0.03), (0.098, 0.086, 0.044)]
TIP = [(0.09, 0.09, 0.041), (0.125, 0.07, 0.056), (0.17, 0.046, 0.085), (0.21, 0.028, 0.13), (0.23, 0.014, 0.192)]


def add_tail(b):
    """The painted tail: the paints run along it in swirls that lie one against the other."""
    L = spline(TAIL, per=20); long = np.linalg.norm(np.diff(L, axis=0), axis=1).sum(); n = int(long / 0.0031) + 1; P = spline(TAIL, n=n); seg = 46; q = np.linspace(0, 1, n)
    R = np.interp(q, [0, 0.1, 0.4, 0.85, 1], [0.018, 0.021, 0.0255, 0.0255, 0.022]); T, A, B = frames(P)
    a = np.arange(seg) * 2 * math.pi / seg; V = (P[:, None] + (A[:, None] * np.cos(a)[None, :, None] + B[:, None] * np.sin(a)[None, :, None]) * R[:, None, None]).reshape(-1, 3)
    s, g = np.repeat(q * long, seg), np.tile(a, n)
    def paints(s, g):
        """Which paint lies at a place: 0 the bare coat, then magenta, violet, green, by a phase that winds and eddies."""
        w = g + s * 27 + 1.15 * np.sin(s * 47 + 1.0 * g) + 0.55 * np.sin(s * 83 - 2 * g + 1.3); f = (w / (2 * math.pi)) % 1.0
        c = np.zeros(len(s), int); c[(f > 0.30) & (f < 0.50)] = 1; c[(f >= 0.50) & (f < 0.70)] = 2; c[(f > 0.80) & (f < 0.93)] = 3
        return c
    K = np.array([srgb(DARK), srgb(MAG), srgb(PUR), srgb(GRN)]); ds, da = long / n / 3, 2 * math.pi / seg / 3
    C = sum(K[paints(s + i * ds, g + j * da)] for i in (-1, 0, 1) for j in (-1, 0, 1)) / 9.0
    root = smoothstep(0.03, 0.065, s)[:, None]; C = srgb(DARK) * (1 - root) + C * root
    m = len(V); F = [[i * seg + j, i * seg + (j + 1) % seg, i * seg + seg + (j + 1) % seg, i * seg + seg + j] for i in range(n - 1) for j in range(seg)]
    V = np.vstack([V, P[:1], P[-1:] + T[-1:] * 0.006]); C = np.vstack([C, srgb(DARK)[None], srgb(DARK)[None]]); F += [[m, (j + 1) % seg, j] for j in range(seg)] + [[m + 1, m - seg + j, m - seg + (j + 1) % seg] for j in range(seg)]
    b.add("tail", outward((V, F)), None, "tail", tint=C, fuse=False)
    # the brush: hair still its own grey-brown at the root, violet, blue and magenta to the tip
    BRUSH = [(0, "#5C4E5C"), (0.28, "#75606E"), (0.42, "#7A3AA0"), (0.58, "#5E3AB8"), (0.76, "#8E34C0"), (1.0, "#CC40C8")]
    BLUE = [(0, "#5C4E5C"), (0.3, "#75606E"), (0.45, "#4A50B8"), (0.66, "#2E68CC"), (0.86, "#7A36C0"), (1.0, "#B23CC8")]
    PINKS = [(0, "#6A5866"), (0.25, "#806474"), (0.42, "#9A34B0"), (0.7, "#B838BC"), (1.0, "#D84CC4")]
    Lp = spline(TIP, n=60); Tp, Ap, Bp = frames(Lp, face=(0.3, -0.9, 0.3)); Rp = np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, 5), [0.02, 0.043, 0.047, 0.032, 0.006])
    tress(b, "brushcore", TIP, [0.019, 0.044, 0.05, 0.034, 0.0], [0.019, 0.042, 0.046, 0.03, 0.0], "tail", stops=BRUSH, ridges=11, face=(0.3, -0.9, 0.3), n=34, m=66, deep=0.2)
    for i in range(15):                                                           # long hairs that run the brush's length, leave it near their ends and flick
        g = 2 * math.pi * (i + 0.35 * (i % 2)) / 15; e = 0.62 + 0.4 * ((i * 7) % 15) / 15; Q = []
        for t in (0.03, 0.22, 0.45, 0.7, 1.0):
            j = min(int(t * e * 59), 59); o = Ap[j] * math.cos(g + 0.35 * t) + Bp[j] * math.sin(g + 0.35 * t); Q.append(Lp[j] + o * Rp[j] * (0.86, 0.97, 1.0, 1.06, 1.0)[int(round(t * 4))] + o * (0.026 * t ** 4) + Tp[j] * 0.02 * t ** 4)
        o = Ap[12] * math.cos(g) + Bp[12] * math.sin(g)
        tress(b, f"hair{i}", Q, [0.006, 0.0155, 0.018, 0.0125, 0.0], [0.004, 0.0065, 0.007, 0.0045, 0.0], "tail", stops=(BRUSH, BLUE, PINKS)[(i * 2) % 3], ridges=3, face=o, n=14, m=14, deep=0.16)


def add_marks(b, tree):
    """The pale front, and the curl of three paints down it."""
    n = unit(0.16, -1, 0.0); front = caster(tree, lambda u, v: (np.array([u, 0, v]) + n * 0.3, -n)); bp = lambda X, Z: body_px(X, Z)
    g = lambda P, c=(288, 330), k=1.06: [bp(c[0] + (x - c[0]) * k, c[1] + 12 + (z - c[1]) * k) for x, z in P]
    S = 0.00095
    def line(name, P, w, col, lift):
        b.add(name, cutout(front, brush(g(P), [q * S * 1.2 for q in w], n=26), lift, 0.004, 0.012), col, "body", fuse=False, surface="skin")
    line("green", [(318, 276), (315, 298), (306, 318), (294, 336), (284, 352), (284, 366), (293, 374), (303, 370), (303, 361), (297, 359)], [9, 15, 16, 14, 12, 12, 10, 7, 5, 2], GRN, 0.0028)
    line("violet", [(295, 306), (285, 328), (271, 340), (265, 354), (271, 370), (283, 383), (297, 387), (309, 379), (312, 365), (305, 355), (297, 354), (293, 361)], [6, 15, 17, 16, 15, 13, 10, 9, 8, 7, 5, 2], PUR, 0.004)
    line("violet2", [(283, 262), (290, 276), (295, 296), (294, 309)], [4, 8, 8, 5], PUR, 0.0052)
    line("magenta", [(273, 290), (266, 296), (259, 288), (261, 276), (272, 271), (284, 279), (288, 296), (283, 314), (270, 328), (256, 341), (250, 356), (253, 371)], [7, 9, 10, 11, 12, 14, 15, 16, 15, 13, 10, 4], MAG, 0.0064)
    line("green2", [(258, 380), (264, 394), (273, 410)], [8, 10, 4], GRN, 0.0028)
    for i, (x, z, r, c) in enumerate(((320, 262, 4.2, GRN), (249, 318, 4.2, MAG), (246, 335, 3.4, MAG), (252, 260, 3.8, MAG), (311, 401, 4.6, GRN), (292, 402, 3.0, PUR))):
        u, v = g([(x, z)])[0]; b.add(f"drop{i}", cutout(front, so.oval(r * S * 1.2, r * S * 1.5, (u, v), n=14), 0.0034, 0.004, 0.012), c, "body", fuse=False, surface="skin")


def add_face(b, tree):
    front = caster(tree, lambda u, v: (np.array([u, -0.4, v]), np.array([0, 1.0, 0])))
    half = [(0, 150), (12, 148), (26, 137), (42, 138), (53, 149), (54, 166), (45, 180), (32, 184), (18, 178), (8, 170), (0, 168)]
    O = [head_px(300 + x, z) for x, z in half] + [head_px(300 - x, z) for x, z in half[-2:0:-1]]
    b.add("band", cutout(front, O, 0.0032, 0.006, 0.009), BAND, "head", fuse=False, surface="fur")
    N = np.array([0, -0.4, H[2] - 0.0265]); q = tree.ray_cast(Vector(N), Vector((0, 1, 0))); N = np.array(q[0])
    V, F = ell(N + (0, -0.0005, 0), (0.0125, 0.0075, 0.008), deform=lambda V: np.stack([V[:, 0] * (1 + 0.45 * V[:, 2]), V[:, 1], V[:, 2]], 1), sub=3); b.add("nose", (V, F), NOSE, "head", fuse=False, surface="skin")
    M = [(-24, 192), (-17, 198), (-8, 200), (0, 196), (8, 200), (17, 198), (24, 192)]
    b.add("mouth", cutout(front, so.stroke([head_px(300 + x, z) for x, z in M], 0.0042), 0.0024, 0.005, 0.008), INK, "head", fuse=False, surface="skin")


HALF = (0.0215, 0.019)
EYE = [(-1.0, -0.62), (-0.86, 0.05), (-0.45, 0.66), (0.1, 0.96), (0.62, 0.84), (0.98, 0.36), (0.94, -0.22), (0.6, -0.7), (0.05, -0.95), (-0.55, -0.92)]


def graffitape(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); trunk = b.skin(0.0055)
    add_legs(b); add_arms(b); add_head(b)
    F_ = np.array([body_px(x, z) for x, z in ((240, 246), (244, 268), (258, 300), (264, 335), (252, 372), (250, 398), (258, 428), (258, 460), (266, 486), (279, 458), (290, 470), (301, 458), (314, 486), (322, 460), (322, 428), (330, 398), (328, 372), (316, 335), (322, 300), (336, 268), (340, 246), (290, 236))])
    def front(P):
        q = P[:, [0, 2]]; d, odd = np.full(len(q), 1e9), np.zeros(len(q), bool)
        for a, c in zip(F_, np.roll(F_, -1, axis=0)):
            e = c - a; t = np.clip(((q - a) @ e) / (e @ e), 0, 1); d = np.minimum(d, np.linalg.norm(q - a - t[:, None] * e, axis=1)); x = (a[1] > q[:, 1]) != (c[1] > q[:, 1])
            odd ^= x & (q[:, 0] < (c[0] - a[0]) * (q[:, 1] - a[1]) / (c[1] - a[1] + 1e-12) + a[0])
        return inside(np.where(odd, -d, d), 0.0025) * inside(P[:, 1] + 0.006, 0.006)
    b.paint(front, GREY, on=["chest", "waist", "hips", "thigh", "cap"])
    b.paint(lambda P: inside(P[:, 2] - 0.05 - 0.008 * np.sin(np.arctan2(P[:, 1], P[:, 0] % 0.06) * 6), 0.003), GREY, on=["shin", "heel"])
    tree = b.skin(0.0045)
    add_marks(b, trunk); add_face(b, tree); add_ears(b); add_fur(b); add_tail(b)
    ob = b.build(voxel=0.0044, smooth=3, band=0.005, wband=0.024)
    eased(ob, "tail", "body", 0.45); eased(ob, "earR", "head", 0.5); eased(ob, "earL", "head", 0.5)
    P, F, _ = k.surfaces[k.name]; skin = BVHTree.FromPolygons(P.tolist(), F); a, h = HALF
    x, z = head_px(328, 161); E = [(so.Face(skin, (x, -0.075, z), (0.42, -1, 0.05), s), "RL"[s < 0]) for s in (1, -1)]
    def lay(state):
        for f, s in E:
            big = lambda O, q: [(u * a * q, v * h * q) for u, v in O]; c = (-a * 0.06, h * 0.02)
            white = lambda u, v: ramp(np.clip(v / h * 0.5 + 0.5, 0, 1), [(0, "#F2D89C"), (0.55, "#EDBE80"), (1, "#C8604E")])
            iris = lambda u, v: ramp(np.clip(v / h * 0.6 + 0.5, 0, 1), [(0, "#E8D24A"), (0.4, "#E89A2C"), (1, "#C0402C")])
            so.eye(b, f, "eye" + s, state, [(big(EYE, 1.2), INK, None, 0.0036), (big(EYE, 1.0), white, None, 0.005), (so.oval(a * 0.58, h * 0.7, c, n=20), INK, None, 0.0064), (so.oval(a * 0.48, h * 0.6, c, n=20), iris, None, 0.0078),
                                            (so.oval(a * 0.17, h * 0.5, c, n=14), INK, None, 0.0092), (so.oval(a * 0.17, h * 0.19, (c[0] - a * 0.2 * (1 if s == "R" else -1), h * 0.34), n=10), "#FFFFFF", None, 0.0106)], (a, h), INK if state in ("Open", "Fierce") else "#C9A46A", brow=(0.3, 0.5), line=0.26, fine=0.006)
    ra.states(b, lay)
    k.export(out)


if __name__ == "__main__":
    graffitape(*args())
