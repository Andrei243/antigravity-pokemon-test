# Gallade (No. 475) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/gallade.py -- <the export's Gallade.glb> <out.glb>
# From its two pictures: a swordsman on guard. A helmet of green hair whose fringe crosses one side of the face, a red eye
# under its edge, a long white point at each cheek, and over it all a tall blue fin; a wasp's waist with a green breast
# that ends in a point, a red blade before it and one behind; hips that are one white disc; legs that go out thin from
# under it, bend, and widen into great bell-shaped feet; and at each elbow a sword, longer than the arm, that carries on
# past the three-fingered hand. The one on its right is raised beside its head, the other held low across it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, blade, hull, inside, smoothstep, unit, srgb, spline, outward, args, sibling

gd = sibling("gardevoir"); g = gd.g; ramp = gd.ramp; cloth = gd.cloth; eyes5 = gd.eyes5; ease = sibling("aurelias").ease
GREEN, GREENLT, GREENDK = "#2E9A60", "#45B076", "#1F7348"
WHITE, WHITEDK, FACE, INK = gd.WHITE, gd.WHITEDK, gd.FACE, gd.INK
BLUE, BLUEDK, RED, REDDK = "#6DAFCB", "#4F8DAB", "#D83F5C", "#B02E4A"

HC, HR = np.array([0, -0.012, 0.742]), 0.104
EDGE = gd.rows([(-180, -50), (-110, -50), (-70, -52), (-40, -54), (-20, -52), (-6, -42), (6, -27), (18, -11), (30, 0), (48, 7), (66, 8), (84, 2), (100, -18), (130, -44), (180, -50)])


def ball(a, e, r=1.0):
    e = np.radians(e); return HC + np.stack([np.sin(a) * np.cos(e) * r, -np.cos(a) * np.cos(e) * r * 1.04, np.sin(e) * r * 1.0], -1) * HR


def add_head(b):
    A = lambda n, s, c=FACE, **kw: b.add(n, s, c, "head", **kw)
    A("skull", ell(HC + (0, -0.004, -0.01), (0.089, 0.091, 0.086)))
    A("chin", ell(HC + (0, -0.038, -0.055), (0.05, 0.045, 0.03)))
    def cap(u, v):
        a = -math.pi + 2 * math.pi * u; e = 89.0 - (89.0 - EDGE(a)) * v; return ball(a, e, 1.0 + 0.04 * np.exp(-((np.degrees(a) + 14) / 30) ** 2) * v)
    def shade(u, v):
        e = 89.0 - (89.0 - EDGE(-math.pi + 2 * math.pi * u)) * v; return ramp(np.clip((e + 60) / 150, 0, 1), [(0, GREENDK), (0.3, GREEN), (0.75, GREENLT), (1, GREENLT)])
    cloth(b, "hair", cap, 121, 34, 0.011, shade, lambda u, v: np.tile(srgb(GREENDK), (len(u), 1)), "head", surface="hair")
    # the white points at the cheeks: a long one straight out, a short one under it
    for s, tag in ((1, "R"), (-1, "L")):
        k = 1.0 if s > 0 else 0.86; p = HC + np.array([0.075 * s, -0.03, -0.012]); d = unit(s, -0.1, 0.13)
        P = [p + (0, 0.024, 0.034), p + (0, -0.018, 0.034), p + (0, 0.026, -0.038), p + (0, -0.02, -0.036), p + (0.05 * s, 0.014, 0.03), p + (0.05 * s, -0.018, 0.028), p + (0.05 * s, 0.012, -0.012), p + (0.05 * s, -0.018, -0.012), p + d * 0.152 * k]
        A("spike" + tag, hull(P, merge=5), FACE, fuse=False, surface="shell")
        A("spur" + tag, hull([p + (0.0, 0.016, -0.004), p + (0.0, -0.018, -0.004), p + (0.04 * s, 0.01, -0.006), p + (0.04 * s, -0.016, -0.006), p + (0.0, 0.01, -0.048), p + (0.0, -0.018, -0.046), p + (0.068 * s * k, -0.012, -0.052)], merge=5), FACE, fuse=False, surface="shell")
    # the fin: a tall quarter of a disc that runs from the brow over the crown to the nape, turned a little to the front
    f, up = unit(-0.56, -0.83, 0), np.array([0, 0, 1.0]); n = np.cross(f, up); t = np.linspace(0, 1, 80)
    a = np.radians(8 + 205 * t); inner = np.stack([np.cos(a), np.sin(a)], 1) * HR * 0.9; R = HR * np.interp(t, [0, 0.12, 0.26, 0.38, 0.47, 0.51, 0.54, 0.75, 1], [1.02, 1.26, 1.72, 2.14, 2.42, 2.5, 1.3, 1.2, 1.04]); outer = np.stack([np.cos(a), np.sin(a)], 1) * R[:, None]
    V, C = [], []
    for w, h, c in ((0, 0.011, BLUEDK), (0.5, 0.0085, BLUE), (1, 0.0028, "#8CC4DA"), (1, -0.0028, "#8CC4DA"), (0.5, -0.0085, BLUE), (0, -0.011, BLUEDK)):
        q = inner + (outer - inner) * w; V.append(HC + q[:, :1] * f + q[:, 1:] * up + n * h); C.append(np.tile(srgb(c), (80, 1)))
    V, C = np.stack(V, 1), np.stack(C, 1); F = [[i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j] for i in range(79) for j in range(6)] + [[5, 4, 3, 2, 1, 0], [79 * 6 + j for j in range(6)]]
    b.add("fin", outward((V.reshape(-1, 3), F)), None, "head", tint=C.reshape(-1, 3), fuse=False, surface="shell")


def add_mouth(b):
    tree = b.skin(0.007, 3); L = []
    for x, z in ((0.004, -0.062), (0.014, -0.0625), (0.024, -0.06)):
        h = tree.ray_cast(Vector(HC + (x, -0.4, z)), Vector((0, 1, 0))); L.append(np.array(h[0]) - (0, 0.001, 0))
    b.add("mouth", outward(tube(L, [0.0006, 0.0022, 0.0006], seg=6, per=5)), "#6E5560", "head", fuse=False)


FEET = {1: [(0.07, 0.0, 0.355), (0.128, -0.004, 0.315), (0.196, -0.012, 0.268), (0.232, 0.0, 0.17), (0.262, 0.014, 0.055)], -1: [(-0.07, 0.0, 0.355), (-0.128, -0.03, 0.315), (-0.198, -0.068, 0.268), (-0.25, -0.072, 0.17), (-0.292, -0.078, 0.055)]}


def add_body(b):
    A = lambda n, s, c=WHITE, bone="body", **kw: b.add(n, s, c, bone, **kw)
    A("disc", ell((0, 0.0, 0.402), (0.128, 0.108, 0.064)))
    A("waist", tube([(0, 0, 0.43), (0, 0, 0.485), (0, 0, 0.55), (0, 0, 0.6)], [0.05, 0.03, 0.035, 0.044], seg=20))
    A("breast", ell((0, 0.0, 0.592), (0.062, 0.046, 0.052)), GREEN)
    A("neck", tube([(0, 0, 0.6), (0, -0.006, 0.68)], [0.0225, 0.0205]), GREEN, "head")
    b.paint(lambda P: inside(np.abs(P[:, 0]) - 0.052 * np.clip((P[:, 2] - 0.462) / 0.1, 0, 1), 0.003) * (P[:, 2] > 0.455) * (P[:, 2] < 0.665), GREEN, on=["waist", "breast"])
    for name, s, k in (("bladef", -1, 1.0), ("bladeb", 1, 0.86)):
        O = [(0, 0.05), (0.05, 0.053), (0.098, 0.055), (0.09, 0.016), (0.07, -0.018), (0.044, -0.045), (0.016, -0.062), (0, -0.05)]
        P = [(sx * 0.0145 * w, s * (0.02 + a * k), 0.566 + c * k) for a, c in O for sx, w in ((1, 1 if a < 0.05 else 0.3), (-1, 1 if a < 0.05 else 0.3))]
        V, F = hull(P, merge=6); A(name, (V, F), None, tint=ramp(np.clip((V[:, 2] - 0.5) / 0.12, 0, 1), [(0, REDDK), (0.4, RED), (1, RED)]), fuse=False, surface="shell")
    for s, tag in ((1, "R"), (-1, "L")):
        P = np.array(FEET[s])
        V, F = tube(P, [0.0205, 0.0205, 0.029, 0.047, 0.07], seg=26); V[:, 2] = np.where(V[:, 2] < 0.03, np.maximum(V[:, 2] * 0.35 + 0.0195, 0.0), V[:, 2])
        A("leg" + tag, (V, F), bone="leg" + tag)


def add_feet(b):
    """The two dark clefts that make three toes of each bell."""
    tree = b.skin(0.008, 3)
    for s, tag in ((1, "R"), (-1, "L")):
        c = np.array(FEET[s])
        for i, q in enumerate((-0.42, 0.42)):
            L = []
            for z in np.linspace(0.2, 0.022, 10):
                m = np.array([np.interp(-z, -c[:, 2], c[:, 0]), np.interp(-z, -c[:, 2], c[:, 1]), z]); d = unit(0.3 * s + q * (0.5 + 1.1 * (0.2 - z) / 0.18), -1, 0); h = tree.ray_cast(Vector(m + d * 0.3), Vector(-d)); L.append(np.array(h[0]) + d * 0.0005)
            b.add(f"cleft{tag}{i}", outward(tube(L, [0.0006, 0.0022] + [0.003] * 7 + [0.002], seg=6, per=2)), "#747C88", "leg" + tag, fuse=False)


def add_arms(b):
    """A thin upper arm, and from the elbow a sword: its point out behind, its other end the hand."""
    for tag, sh, el, tip, hand, n in (("L", (-0.05, 0.0, 0.612), (-0.24, -0.126, 0.65), (-0.61, 0.0, 0.485), (-0.115, -0.175, 0.725), (-0.1, -0.5, 0.86)), ("R", (0.05, 0.0, 0.612), (0.148, -0.114, 0.507), (0.035, -0.112, 0.476), (0.4, -0.135, 0.572), (0.1, -0.35, 0.93))):
        sh, el, tip, hand = (np.array(p, float) for p in (sh, el, tip, hand)); s = 1 if tag == "R" else -1
        b.add("up" + tag, outward(tube([sh, (sh + el) / 2 + (0, 0.004, 0.004), el], [0.021, 0.0175, 0.0195], seg=14)), GREEN, "arm" + tag, fuse=False, surface="skin")
        b.add("cap" + tag, ell(sh + (-0.006 * s, 0, 0.002), (0.027, 0.027, 0.026), sub=3), GREEN, "arm" + tag, fuse=False, surface="skin")
        d = unit(*(hand - tip)); m = unit(*(np.array(n) - d * (np.array(n) @ d))); w = np.cross(m, d); L = np.linalg.norm(hand - tip); sag = -0.03 * L
        P = np.array([tip + d * L * q + m * sag * 4 * q * (1 - q) for q in np.linspace(0, 1, 9)]); q = np.linspace(0, 1, 9); R = np.interp(q, [0, 0.15, 0.4, 0.7, 0.9, 1], [0.002, 0.018, 0.034, 0.041, 0.038, 0.03]) * (1 if tag == "L" else 0.92)
        V, F = blade(P, R, w, 0.72); t = ((V - P[0]) @ d) / L
        b.add("sword" + tag, outward((V, F)), None, "arm" + tag, tint=ramp(np.clip(0.5 + ((V - P[0] - np.outer((V - P[0]) @ d, d)) @ m - sag * 4 * t * (1 - t)) / 0.09, 0, 1), [(0, GREENDK), (0.5, GREEN), (1, GREENLT)]), fuse=False, surface="skin")
        for i, k in enumerate((-1, 0, 1)):
            f = unit(*(d + m * k * 0.16 - w * 0.05)); p = hand + m * k * 0.0205 - d * 0.02
            b.add(f"finger{tag}{i}", outward(blade([p, p + f * 0.04, p + f * (0.082 if k == 0 else 0.07)], [0.0155, 0.0145, 0.0015], w, 0.8)), GREENLT if k == 0 else GREEN, "arm" + tag, fuse=False, surface="skin")


EYE = [tuple(p[:2]) for p in spline(np.array([(-1.0, -0.35, 0), (-0.75, 0.25, 0), (-0.2, 0.7, 0), (0.4, 0.95, 0), (0.88, 0.7, 0), (1.0, 0.0, 0), (0.78, -0.65, 0), (0.25, -0.98, 0), (-0.4, -0.95, 0), (-0.82, -0.75, 0)], float), per=4, closed=True)]


def look(u, v):
    c = np.tile(srgb("#EDEFF2"), (len(u), 1)); d = np.hypot((u + 0.02) / 0.54, (v + 0.02) / 0.86)
    c[d < 1] = srgb("#7A1830"); c[d < 0.87] = srgb("#D93A58"); c[np.hypot((u + 0.02) / 0.2, (v + 0.02) / 0.4) < 1] = srgb("#160E14"); c[np.hypot((u - 0.12) / 0.17, (v - 0.38) / 0.2) < 1] = 1.0
    return c


def gallade(src, out):
    k = Kit(src, coat="skin"); b = g.Bird(k)
    add_body(b); add_feet(b); add_head(b); add_mouth(b); add_arms(b)
    ob = b.build(voxel=0.0078, smooth=3, band=0.004, wband=0.025); ease(ob, {"arm": 0.8})
    p, n = HC + (0.041, -0.081, -0.021), unit(0.42, -1, -0.06)
    eyes5(b, k.name, [(p * (s, 1, 1), n * (s, 1, 1)) for s in (1, -1)], (0.034, 0.034), EYE, look, FACE, INK, rim=INK, rimwide=1.12, cut=(0.14, 0.5), shut=0.95, lw=0.16)
    k.export(out)


if __name__ == "__main__":
    gallade(*args())
