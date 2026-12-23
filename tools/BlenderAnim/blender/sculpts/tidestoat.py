# Tidestoat (No. 2419 of our own, grown from Floatzel) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/tidestoat.py -- <the export's Tidestoat.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2419-Tidestoat.jpg) and its three views: Floatzel grown long and heavy,
# down on its four webbed paws, its neck straight up. Its float is one full banded ring round the neck, tipped forward on
# to the breast; its two tails end each in a propeller of three blades; pale stripes run along its back with a dark
# spot on either side (its female has the one: add_spots), sea blue lies along the edges of its cream, and a dark mask
# is round its glowering eyes.
# Floatzel's orange, its cream front and the white of its eye are kept.
# Joints: body (0, 0.04, 0.28), head (0, -0.3, 0.54), ear (0.06, -0.3, 0.66), leg (0.09, -0.2, 0.24), hind (0.09, 0.24, 0.24),
# tail (0, 0.32, 0.3). propeller is for other scripts too.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, loop, srgb, unit, on_ell, spline, frames, axes, outward, inside, sibling, args

g_ = sibling("glacirune")
Bird, ramp = g_.Bird, g_.ramp
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
build_worn = sibling("scimitail").build_worn
cutout, Skin = sibling("totemsight").cutout, sibling("raitenko").Skin
line_on = sibling("reefcrown").line_on
mark = sibling("gastromire").mark

ORANGE, ORANGE2, ORANGE3 = "#EE8538", "#CF6A28", "#F6A25C"
CREAM, CREAM2, PEACH = "#F3E6B8", "#DCC891", "#F9DDB4"
BLUE, BLUE2 = "#2C6790", "#3F82AE"
MASK, SPOT, NOSE, INK = "#5B4034", "#4B352B", "#5A332A", "#2A1714"

H, HR = np.array([0, -0.292, 0.617]), np.array([0.106, 0.106, 0.09])
RING, RX, RB, RT = np.array([0, -0.258, 0.413]), 0.132, np.array([0, -0.115, -0.082]), 0.07


def propeller(b, name, p, d, L, W, colours, bone, turn=0.0, sweep=0.16, pitch=16.0, thick=0.034):
    """Blades round the end of a tail that runs along d, fleshy and pointed, each swept back and turned to the water: colours gives a blade its two halves."""
    p, d = np.array(p, float), unit(*d); x, y = axes(d); n = len(colours)
    for i, (one, two) in enumerate(colours):
        q = math.radians(turn) + 2 * math.pi * i / n; e = unit(*(x * math.cos(q) + y * math.sin(q) + d * sweep)); s = unit(*np.cross(d, e)); f = np.cross(e, s)
        w = math.radians(pitch); s, f = s * math.cos(w) + f * math.sin(w), f * math.cos(w) - s * math.sin(w)
        T = np.linspace(0, 1, 9); half = W / 2 * np.interp(T, [0, 0.1, 0.3, 0.5, 0.7, 0.88, 1], [0.3, 0.52, 0.9, 1.0, 0.8, 0.42, 0.02]); hh = thick / 2 * np.interp(T, [0, 0.4, 1], [0.9, 1.0, 0.1])
        V, C = [], []; m = 10
        for t, a, h in zip(T, half, hh):
            c = p + e * L * t + d * L * 0.08 * math.sin(math.pi * t)
            for g in np.arange(m) * 2 * math.pi / m:
                V.append(c + s * a * math.cos(g) + f * h * math.sin(g)); C.append(srgb(one if math.cos(g) > 0.45 - 0.9 * t else two))
        V.append(p); C.append(srgb(two)); o = len(T)
        F = [[j * m + r, j * m + (r + 1) % m, (j + 1) * m + (r + 1) % m, (j + 1) * m + r] for j in range(o - 1) for r in range(m)] + [[o * m, (r + 1) % m, r] for r in range(m)] + [[(o - 1) * m + r for r in range(m)]]
        b.add(f"{name}{i}", outward((np.array(V), F)), None, bone, tint=np.array(C), fuse=False, surface="skin")


def add_body(b):
    k = b.k
    k.add("chest", ell((0, -0.17, 0.272), (0.128, 0.142, 0.15)), ORANGE, "body")
    k.add("waist", ell((0, 0.03, 0.292), (0.106, 0.21, 0.104), rot=(4, 0, 0)), ORANGE, "body")
    k.add("hips", ell((0, 0.2, 0.292), (0.118, 0.142, 0.122)), ORANGE, "body")
    k.add("neck", tube([(0, -0.2, 0.33), (0, -0.245, 0.45), (0, -0.265, 0.57)], [0.1, 0.082, 0.084], seg=24), ORANGE, "head")
    k.add("head", ell(H, HR), ORANGE, "head")
    k.add("snout", ell((0, -0.372, 0.602), (0.064, 0.054, 0.042)), ORANGE, "head")
    k.add("jowl", ell((0.052, -0.335, 0.583), (0.05, 0.055, 0.04)), CREAM, "head", mirror=True)
    k.add("ear", ell((0.09, -0.268, 0.68), (0.031, 0.018, 0.033), rot=(0, 24, -24)), ORANGE, "ear{s}", mirror=True)
    # the forelegs stand wide under the ring, the hind ones bend back to the hock
    k.add("shoulder", ell((0.094, -0.182, 0.235), (0.056, 0.084, 0.105), rot=(8, 0, 0)), ORANGE, "leg{s}", mirror=True)
    k.add("foreleg", tube([(0.107, -0.178, 0.2), (0.12, -0.16, 0.128), (0.121, -0.185, 0.066), (0.122, -0.205, 0.034)], [0.056, 0.045, 0.036, 0.032]), ORANGE, "leg{s}", mirror=True)
    k.add("thigh", ell((0.09, 0.225, 0.218), (0.062, 0.1, 0.118), rot=(-14, 0, 0)), ORANGE, "hind{s}", mirror=True)
    k.add("shank", tube([(0.108, 0.205, 0.168), (0.114, 0.268, 0.108), (0.116, 0.25, 0.06), (0.118, 0.225, 0.034)], [0.056, 0.04, 0.033, 0.031]), ORANGE, "hind{s}", mirror=True)
    for tag, bone, c in (("fore", "leg{s}", np.array([0.124, -0.218, 0.0])), ("back", "hind{s}", np.array([0.12, 0.208, 0.0]))):
        k.add(tag + "paw", ell(c + (0, -0.008, 0.021), (0.043, 0.046, 0.021)), ORANGE, bone, mirror=True)
        for i, a in enumerate((-38, -10, 16, 44)):
            d = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0])
            k.add(f"{tag}toe{i}", tube([c + d * 0.02 + (0, 0, 0.024), c + d * 0.058 + (0, 0, 0.019), c + d * 0.077 + (0, 0, 0.0125)], [0.015, 0.0145, 0.0115], seg=10, per=4), ORANGE, bone, mirror=True)
    # the tails: one lifted, one low, both swung to its right
    for i, (P, R) in enumerate(TAILS):
        k.add(f"tail{i}", tube(P, R, seg=18), ORANGE, "tail")


TAILS = [([(0.02, 0.27, 0.32), (0.075, 0.37, 0.312), (0.15, 0.455, 0.342), (0.205, 0.515, 0.405), (0.228, 0.565, 0.462)], [0.062, 0.044, 0.036, 0.031, 0.025]),
         ([(0.0, 0.27, 0.275), (0.01, 0.37, 0.232), (0.045, 0.45, 0.178), (0.082, 0.525, 0.166), (0.105, 0.595, 0.19)], [0.062, 0.044, 0.035, 0.03, 0.025])]


def add_paint(b):
    k = b.k
    ax = lambda P: np.abs(P[:, 0]); y = lambda P: P[:, 1]; z = lambda P: P[:, 2]
    trunk, face = ["chest", "waist", "hips", "shoulder", "thigh"], ["head", "snout", "jowl", "neck"]
    # the cream front: under the belly, up the breast and the throat to the lower face
    zb = lambda P: np.interp(y(P), [-0.33, -0.27, -0.2, -0.11, 0.0, 0.1, 0.14, 0.17], [0.5, 0.33, 0.215, 0.178, 0.222, 0.246, 0.2, 0.02])
    k.paint(lambda P: inside(z(P) - zb(P), 0.004) * inside(ax(P) - 0.105, 0.004), CREAM, on=["chest", "waist", "hips"])
    k.paint(lambda P: 0.6 * np.clip((0.165 - z(P)) / 0.05, 0, 1) * inside(z(P) - zb(P) + 0.01, 0.004), CREAM2, on=["chest", "waist"])
    k.paint(lambda P: inside(y(P) + 0.262, 0.0035) * inside(ax(P) - 0.058, 0.0035) * inside(z(P) - 0.56, 0.004), CREAM, on=["neck", "chest"])
    top = lambda P: np.interp(ax(P), [0, 0.016, 0.034, 0.06, 0.09, 0.12], [0.598, 0.606, 0.612, 0.596, 0.606, 0.59])
    k.paint(lambda P: inside(z(P) - top(P), 0.0035) * inside(y(P) + 0.262 + 0.35 * np.maximum(0.575 - z(P), 0), 0.0035) * inside(0.53 - z(P), 0.004), CREAM, on=face)
    k.paint(lambda P: 0.75 * inside(np.abs(z(P) - 0.541) - 0.009, 0.007) * inside(y(P) + 0.29, 0.01) * inside(ax(P) - 0.06, 0.01), CREAM2, on=["neck", "jowl", "snout", "head"])      # the shade of the jaw
    # each tail pale at its end, a pale lick running down it
    for i, (P0, R) in enumerate(TAILS):
        L = spline(P0, n=60); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        def pale(P, L=L, T=T, i=i):
            j = ((P[:, None] - L[None]) ** 2).sum(2).argmin(1); t = j / 59.0; q = P - L[j]; side = q[:, 0] * 0.75 - q[:, 1] * 0.45 + q[:, 2] * 0.3
            return np.clip((t - 0.68 + side * 9.0) / 0.03, 0, 1) * (P[:, 1] > 0.33) * (np.linalg.norm(q, axis=1) < 0.06) * (t > 0.3)
        k.paint(pale, CREAM, on=[f"tail{i}"])


def add_marks(b, tree):
    k = b.k; side = Skin(tree).side()
    def blue(name, pts, bone, colour=BLUE):
        b.add(name, cutout(side, [((X - 452) / 1000, (735 - Y) / 1000) for X, Y in pts], 0.0028, sunk=0.008, fine=0.018), colour, bone, fuse=False, mirror=True, surface="fur")
    blue("blue_neck", [(247, 178), (222, 205), (192, 250), (200, 258), (226, 246), (243, 236)], "head")
    # along the edge of the belly's cream, and up the back of the foreleg: cast at the trunk's middle and at the leg's
    flank, limb = Skin(tree).trunk(z=0.29, r=0.1), Skin(tree).limb(0.12, lambda v: float(np.interp(v, [0.06, 0.13, 0.2], [-0.183, -0.16, -0.178])), r=0.045)
    b.add("blue_belly", cutout(flank, [(0.186, 0.045), (0.19, -0.02), (0.198, -0.085), (0.219, -0.09), (0.212, -0.05), (0.2, 0.0)], 0.0028, sunk=0.008, fine=0.014), BLUE, "body", fuse=False, mirror=True, surface="fur")
    b.add("blue_leg", cutout(limb, [(-0.058, 0.165), (-0.03, 0.158), (-0.004, 0.128), (0.0, 0.095), (-0.014, 0.066), (-0.034, 0.078), (-0.052, 0.112)], 0.0028, sunk=0.008, fine=0.012), BLUE, "leg{s}", fuse=False, mirror=True, surface="fur")
    for s in (1, -1):
        for i, (P, w) in enumerate(((((0.03, -0.055), (0.032, 0.0), (0.034, 0.09), (0.028, 0.18), (0.012, 0.26)), 0.0125), (((0.086, -0.045), (0.077, 0.0), (0.07, 0.09), (0.07, 0.17), (0.055, 0.25)), 0.0135))):
            line_on(k, tree, f"stripe{i}{s}", [(x * s, y, 0.38) for x, y in P], (-0.35 * i * s, 0, -1), w, CREAM, "body", lift=-0.0002)


def add_spots(b, tree, sides=(1, -1)):
    """The dark spot on either flank of its back; its female has only one."""
    for s in sides:
        mark(b, tree, f"backspot{s}", (0.115 * s, 0.135, 0.352), (0.86 * s, 0, 0.5), 0.0285, "body", SPOT, squash=0.74, lift=0.003)


def add_ring(b):
    # one full ring, its bands crisp from station to station
    m, seg = 120, 22; th = np.arange(m) * 2 * math.pi / m
    P = np.array([RING + np.array([RX * math.sin(t), 0, 0]) - RB * math.cos(t) for t in th])                 # from the nape round by its right
    R = RT * (1 + 0.07 * (1 - np.cos(th)) / 2)
    V, F = loop(P, R, seg=seg, per=1)
    a = np.degrees(np.minimum(th, 2 * math.pi - th)); cream = (a < 24) | ((a > 78) & (a < 122))
    C = np.where(cream[:, None], srgb(PEACH), srgb(ORANGE)); C = np.repeat(C, seg, 0)
    c = np.repeat(P, seg, 0); up = (V - c) / np.repeat(R, seg)[:, None]
    C *= (1 - 0.16 * np.clip(-up[:, 2], 0, 1))[:, None]
    A = np.repeat(a, seg)                                                              # a long gleam on each shoulder of it
    gleam = (np.abs((up @ unit(0, 0.55, 0.83)) - 0.9) < 0.085) & (((A > 34) & (A < 66)) | ((A > 128) & (A < 160)))
    C[gleam] = C[gleam] * 0.35 + 0.65 * srgb("#FFE9CF")
    b.add("float", (V, F), None, "body", tint=C, fuse=False, surface="plastic")


def add_tails(b):
    tops = [((CREAM, ORANGE), (BLUE, BLUE2), (ORANGE3, ORANGE)), ((CREAM, ORANGE), (ORANGE3, ORANGE), (BLUE, BLUE2))]
    for i, (P, R) in enumerate(TAILS):
        L = spline(P, n=30); d = unit(*(L[-1] - L[-4])); e = L[-1]
        b.k.add(f"hub{i}", tube([e - d * 0.02, e + d * 0.018, e + d * 0.052], [0.026, 0.024, 0.009], seg=14), CREAM, "tail", fuse=False, surface="fur")
        propeller(b, f"propeller{i}_", e + d * 0.012, unit(-0.16, 0.95, 0.2), 0.152, 0.088, tops[i], "tail", turn=(80, 20)[i])     # faced to where it is seen from, before and behind
        # two small blue fins before the end of each
        for j, s in enumerate((1, -1)):
            c = L[21 - 3 * j]; t = unit(*(L[23 - 3 * j] - L[19 - 3 * j])); n = unit(*np.cross(t, (0.55, -0.83, 0.1))) * s
            b.k.add(f"finlet{i}{j}", finlet(c + n * 0.016, unit(*(n * 0.8 + t)), unit(0.52, -0.85, 0.17), 0.07, 0.04), BLUE, "tail", fuse=False, surface="skin")


def finlet(p, d, face, L, W, thick=0.018):
    """A small fin: a flat pointed plate from p along d."""
    f = unit(*(np.array(face) - d * (np.array(face) @ d)))
    return outward(g_.vane([p - d * L * 0.12, p + d * L * 0.3, p + d * L * 0.65, p + d * L], np.array([0.6, 1.0, 0.62, 0.03]) * W / 2, np.array([0.6, 1.0, 0.62, 0.03]) * W / 2, f, thick)[0])


def add_face(b, tree):
    k = b.k
    wrap = Skin(tree).of(lambda u, v: (lambda d: (np.array([0, -0.272, v]) + d * 0.32, -d))(np.array([math.sin(u / 0.1), -math.cos(u / 0.1), 0])))
    lay = lambda name, pts, c, colour, lift, g=1.0: b.add(name, cutout(wrap, [(c[0] + u * g, c[1] + v * g) for u, v in pts], lift, sunk=0.006, fine=0.012), colour, "head", fuse=False, mirror=True, surface="fur")
    E = (EYE[0], EYE[1])
    lay("mask", [(-0.029, 0.002), (-0.031, -0.014), (-0.017, -0.026), (-0.012, -0.043), (0.0, -0.028), (0.004, -0.021), (0.02, -0.021), (0.043, -0.02), (0.03, -0.009), (0.041, 0.0), (0.028, 0.006), (0.031, 0.02), (0.008, 0.02), (-0.014, 0.013)], E, MASK, 0.0016, 1.14)
    lay("brow", [(-0.031, 0.007), (-0.029, 0.022), (-0.012, 0.034), (0.008, 0.035), (0.016, 0.025), (-0.01, 0.0175)], E, PEACH, 0.0021, 1.1)
    k.add("nose", ell((0, -0.424, 0.618), (0.0235, 0.0145, 0.0155), deform=lambda V: V * np.stack([1 + 0.18 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1), sub=3), NOSE, "head", fuse=False, surface="skin")
    # the smile: down from the nose, out along the lip and up at its ends
    for s in (1, -1):
        P = []
        for x, z in ((0.0, 0.5815), (0.016, 0.5755), (0.034, 0.575), (0.05, 0.5805), (0.06, 0.59)):
            h = tree.ray_cast(Vector((x * s, -0.7, z)), Vector((0, 1, 0))); P.append(np.array(h[0]) + (0, -0.0012, 0))
        k.add(f"smile{s}", tube(P, [0.0036, 0.0038, 0.0038, 0.0036, 0.0026], seg=6, per=3), INK, "head", fuse=False)
    k.add("earin", ell((0.0945, -0.284, 0.68), (0.019, 0.007, 0.021), rot=(0, 24, -24), sub=3), ORANGE2, "ear{s}", fuse=False, mirror=True, surface="fur")


EYE = (0.054, 0.632)                                                        # round the head, and its height


def add_eyes(b):
    k = b.k; places = []; a = EYE[0] / 0.1
    P, F, _ = k.surfaces[k.name]
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons(P.tolist(), F)
    for s in (1, -1):
        d = np.array([math.sin(a) * s, -math.cos(a), 0]); h = tree.ray_cast(Vector(np.array([0, -0.272, EYE[1]]) + d * 0.3), Vector(-d))
        m = unit(d[0], d[1], 0.05); places.append((steady(k, np.array(h[0]), m, reach=0.0026), m))
    dark, brown, white = srgb("#1E1110"), srgb("#6B3B26"), np.array([1.0, 1.0, 1.0])
    def look(u, v):
        c = np.tile(srgb("#FBF4E6"), (len(u), 1))
        c[((u + 0.06) / 0.76) ** 2 + (v / 1.02) ** 2 < 1] = dark
        c[((u + 0.06) / 0.5) ** 2 + ((v + 0.5) / 0.32) ** 2 < 1] = brown
        c[((u + 0.24) / 0.3) ** 2 + ((v - 0.22) / 0.27) ** 2 < 1] = white
        return c
    cut = lambda g, r: [(u, min(v, g + r * u)) for u, v in [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 32, endpoint=False)]]
    def lay(state):
        shown = state in ("Open", "Fierce")
        lay_eyes(k, "Open" if shown else state, places, (0.0235, 0.0235), cut(0.3, 0.5) if state == "Fierce" else cut(0.62, 0.34), look, MASK, INK if shown else "#F5DDB0", rimwide=1.16, line=0.2, lift=0.0032)
    k.eye_states(lay)


def tidestoat(src, out, spots=(1, -1)):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); add_paint(b); tree = b.skin(0.0066, smooth=4)
    add_marks(b, tree); add_spots(b, tree, spots); add_face(b, tree); add_ring(b); add_tails(b)
    build_worn(b, ("blue", "stripe", "backspot"), voxel=0.0066, smooth=4, band=0.005)
    add_eyes(b)
    k.export(out)


if __name__ == "__main__":
    tidestoat(*args())
