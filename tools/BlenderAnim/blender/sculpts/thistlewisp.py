# Thistlewisp (No. 2830 of our own, grown from Eldegoss) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/thistlewisp.py -- <the export's Thistlewisp.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2830-Thistlewisp.jpg) and its three views: Eldegoss's ball of cotton gone
# to thistledown and lifted off the ground: a great shaggy white ball with long feathered spokes standing out of it all
# round, a brown seed at the end of each; low in front of it a small green face, a ruff of leaves, a bud of a body, two wings
# of long green leaves held out and down, and a few roots with their leaves trailing where legs would be. It hovers.
# Joints: body (0, 0, 0.533), head (0, -0.15, 0.413), wing (0.06, -0.12, 0.383).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, unit, spline, spread, smoothstep, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp, vane = gl.Bird, gl.ramp, gl.vane
lick = sibling("kirinine").lick
cutout = sibling("totemsight").cutout
caster = sibling("cerberhound").caster
so, ex, va = sibling("somnarna"), sibling("excavabbit"), sibling("voltarantula")
Fur = sibling("dambarel").Fur

FACE, FACEL = "#64963F", "#86B258"
LEAF, LEAFL, LEAFD = "#5B8E3C", "#84AE4F", "#3D6832"
DEEP, DEEPL, DEEPD = "#437247", "#6A9668", "#2F5537"
ROOT, ROOTL = "#4F7E48", "#86AC74"
DOWN, DOWNL, DOWND, PLUME = "#D9D7CF", "#E6E5E0", "#B4B0A4", "#CBC3A8"
SEED, INK = ("#2E2018", "#55402C", "#86694A"), "#2A1C12"

BC, BR = np.array([0, 0.025, 0.668]), np.array([0.23, 0.194, 0.213])
FC, FR = np.array([0, -0.158, 0.508]), np.array([0.075, 0.062, 0.066])


# ==== the small green figure ======================================================================================================
def leaf(b, name, pts, wide, bone, tones, face, thick=0.012, tilt=0.0, mirror=False, point=0.55):
    """A leaf along a curve, ridged down its middle, dark at the root and the edges, light toward the tip."""
    L = spline(pts, n=11); t = np.linspace(0, 1, 11); w = wide / 2 * np.interp(t, [0, 0.12, point, 0.85, 1], [0.5, 0.78, 1, 0.5, 0.02])
    shp, f, g, side = vane(L, w, w, face, thick, tilt); C = ramp(np.clip(0.16 + 0.8 * f - 0.3 * np.abs(g), 0, 1), [(0, tones[0]), (0.45, tones[1]), (1, tones[2])])
    b.add(name, shp, None, bone, tint=C, fuse=False, surface="leaf", mirror=mirror)


def round_(a, r, z, c=(0, -0.112)):
    q = math.radians(a); return np.array([c[0] + r * math.sin(q), c[1] - r * 0.94 * math.cos(q), z])


def add_figure(b):
    b.add("face", ell(FC, FR, deform=lambda V: V * np.stack([1 + 0.06 * np.clip(-V[:, 2], 0, 1), np.ones(len(V)), np.ones(len(V))], 1)), FACE, "head")
    b.add("neck", tube([(0, -0.13, 0.46), (0, -0.118, 0.425)], [0.036, 0.042]), FACE, "body")
    b.add("bud", ell((0, -0.112, 0.366), (0.066, 0.063, 0.082)), DEEP, "body")
    b.add("stump", ell((0.02, -0.112, 0.286), (0.015, 0.015, 0.028), sub=3), DEEP, "body", mirror=True)
    b.paint(lambda P: 0.5 * smoothstep(0.35, 0.29, P[:, 2]), DEEPD, on=["bud", "stump"])


def add_leaves(b):
    # the bud's own leaves, two rows of them lapped, then the ruff round the neck with one long leaf before the breast
    for tag, turn, n, z0, z1, r0, r1, w, tones in (("low", 30, 6, 0.41, 0.302, 0.055, 0.052, 0.082, (DEEPD, DEEP, DEEPL)), ("high", 0, 6, 0.442, 0.335, 0.042, 0.071, 0.078, (DEEPD, DEEP, LEAF))):
        for i in range(n):
            a = turn + i * 360 / n; q = math.radians(a); m = (z0 + z1) / 2
            leaf(b, f"{tag}{i}", [round_(a, r0, z0), round_(a, max(r0, r1) + 0.014, m + 0.012), round_(a, r1 + 0.016, z1 + 0.02), round_(a, r1 + 0.012, z1)], w, "body", tones, (math.sin(q), -math.cos(q), 0.1), 0.014, point=0.45)
    for i, (a, l, dz, w) in enumerate(((0, 0.05, -0.105, 0.062), (42, 0.076, -0.05, 0.054), (-42, 0.076, -0.05, 0.054), (82, 0.086, -0.018, 0.05), (-82, 0.086, -0.018, 0.05), (124, 0.082, -0.02, 0.05), (-124, 0.082, -0.02, 0.05), (180, 0.08, -0.03, 0.052))):
        q = math.radians(a); p = round_(a, 0.026, 0.458)
        leaf(b, f"ruff{i}", [p, round_(a, 0.026 + l * 0.5, 0.458 - 0.008 + dz * 0.12), round_(a, 0.026 + l * 0.85, 0.458 + dz * 0.55), round_(a, 0.026 + l, 0.458 + dz)], w, "body", (LEAFD, LEAF, LEAFL), (math.sin(q) * 0.7, -math.cos(q) * 0.7, 0.75), 0.013, point=0.42)


def add_face(b, tree):
    at = caster(tree, lambda u, v: (np.array([u, -0.5, v]), np.array([0, 1.0, 0])))
    b.add("nose", ell((0, FC[1] - 0.0625, 0.497), (0.0055, 0.004, 0.004), sub=2), INK, "head", fuse=False)
    b.add("smile", cutout(at, so.stroke([(-0.0165, 0.4845), (-0.008, 0.478), (0, 0.4765), (0.008, 0.478), (0.0165, 0.4845)], 0.0052), 0.002, 0.006, 0.006), INK, "head", fuse=False)
    for s in (1, -1):
        f = so.Face(tree, (0.05, -0.198, 0.484), (0.6, -0.8, -0.05), s); b.add(f"cheek{s}", cutout(f.at, so.oval(0.0125, 0.0075, n=18), 0.002, 0.005, 0.008), FACEL, "head", fuse=False)


# ==== the wings ====================================================================================================================
def wing_at(X, Y, off=0.0):
    """A place of the drawing's right wing, in its pixels, on a plane that looks ahead and runs a little back."""
    x = (X - 500) * 0.00102; return np.array([x, -0.112 + 0.2 * (x - 0.05) - off, 0.44 + (555 - Y) * 0.00102])


def add_wings(b):
    n = unit(0.2, -1, 0); k = 0
    def feather(root, mid, tip, w, tones, off, thick=0.012):
        nonlocal k; leaf(b, f"quill{k}", [wing_at(*root, off), wing_at(*mid, off), wing_at(*tip, off)], w * 0.00102, "wing{s}", tones, n, thick, tilt=7, mirror=True, point=0.58); k += 1
    back, mid, lit = (DEEPD, DEEP, DEEPL), (LEAFD, LEAF, LEAF), (LEAF, LEAFL, LEAFL)
    b.add("arm", tube([wing_at(540, 552), wing_at(620, 566), wing_at(700, 590), wing_at(745, 618)], [0.024, 0.023, 0.018, 0.009], seg=12), LEAF, "wing{s}", fuse=False, mirror=True, surface="leaf")
    # the long leaves of the hand, spread; the shorter ones along the arm
    for i, (r, m, t, w) in enumerate((((720, 600), (835, 712), (922, 846), 52), ((716, 596), (845, 690), (934, 803), 54), ((700, 600), (775, 700), (836, 820), 50), ((672, 595), (735, 685), (780, 775), 48), ((640, 588), (690, 668), (722, 738), 46), ((610, 580), (648, 650), (672, 706), 44), ((582, 570), (608, 632), (624, 676), 42))):
        feather(r, m, t, w, back, -0.004 + 0.0035 * (i % 3))
    for sg in (1, -1):
        for i, (r, m, t, w) in enumerate((((715, 604), (760, 660), (792, 716), 40), ((684, 598), (722, 650), (746, 692), 38), ((654, 590), (686, 636), (706, 668), 36), ((624, 582), (650, 622), (666, 652), 36), ((594, 572), (612, 610), (626, 638), 36))):
            feather(r, m, t, w, mid, sg * (0.013 + 0.002 * (i % 2)), 0.01)
        feather((690, 588), (820, 662), (930, 764), 50, lit, sg * 0.0165, 0.012)
        for i, (r, m, t, w) in enumerate((((560, 552), (590, 578), (612, 606), 38), ((592, 556), (628, 582), (652, 612), 38), ((628, 562), (668, 590), (694, 624), 38), ((664, 572), (706, 602), (738, 640), 38))):
            feather(r, m, t, w, lit, sg * (0.021 + 0.002 * (i % 2)), 0.01)


def add_roots(b):
    for i, (x, y, P, side) in enumerate(((0.02, -0.12, ((0.03, 0.235), (0.012, 0.19), (0.036, 0.135)), 1), (-0.02, -0.12, ((-0.036, 0.24), (-0.046, 0.195), (-0.036, 0.15)), -1), (0.028, -0.106, ((0.066, 0.245), (0.082, 0.215), (0.112, 0.178)), 1), (0.004, -0.1, ((0.01, 0.23), (0.05, 0.18), (0.078, 0.125)), 1), (-0.012, -0.095, ((-0.024, 0.225), (-0.006, 0.17), (-0.016, 0.118)), -1))):
        L = [np.array([x, y, 0.292])] + [np.array([a, y + 0.012 * (j + 1), z]) for j, (a, z) in enumerate(P)]; L = np.array(L); C = spline(L, n=30)
        V, F = tube(C[:27], np.linspace(0.0088, 0.0062, 27), seg=8, per=1); b.add(f"root{i}", outward((V, F)), None, "body", tint=ramp((0.29 - V[:, 2]) / 0.15, [(0, DEEP), (1, ROOTL)]), fuse=False, surface="leaf")
        for j, (at, l) in enumerate(((11, 0.042), (18, 0.046), (25, 0.058))):
            d = unit(*(C[at + 2] - C[at - 2])); s = side * (1 if j % 2 else -1); o = np.array([s, 0, 0]) if j < 2 else np.zeros(3); e = unit(*(d + o * 0.75)); p = C[at]
            leaf(b, f"rootleaf{i}{j}", [p, p + e * l * 0.5 + o * 0.004, p + e * l + (0, 0, -0.004)], 0.0235, "body", (ROOT, ROOT, ROOTL), (0.3, -1, 0.1), 0.009)


# ==== the thistledown ===============================================================================================================
AX = unit(0, -1, -0.62)


def add_down(b):
    b.add("ball", ell(BC, BR), DOWN, "body")
    b.add("lobe", ell((0, -0.122, 0.625), (0.122, 0.1, 0.085)), DOWN, "body")
    b.add("cap", ell((0, -0.147, 0.532), (0.079, 0.063, 0.057), sub=3), DOWN, "head", fuse=False, surface="fur")                  # the crown under the fringe goes with the face when it nods
    b.add("locks", ell((0.075, -0.115, 0.53), (0.036, 0.045, 0.066)), DOWN, "body", mirror=True)
    b.paint(lambda P: 0.75 * smoothstep(0.66, 0.46, P[:, 2]), DOWND, on=["ball", "locks"])


def add_fluff(b, tree, face):
    """The down itself: a few broad soft points lying close over the ball, all of them streaming away from the face."""
    rs = np.random.RandomState(5); rows = []; tone = lambda z, h: ramp([z], [(0.46, DOWND), (0.6, "#C8C5BA"), (0.7, DOWN), (0.86, DOWNL)])[0] * h
    for d in spread(84):
        q = tree.find_nearest(Vector(BC + d * BR * 1.06)); p, n = np.array(q[0]), np.array(q[1])
        if abs(p[0]) < 0.085 and p[1] < -0.09 and p[2] < 0.585:
            continue
        w = d - AX * (d @ AX); w = unit(*w) if np.linalg.norm(w) > 0.05 else np.array([0, 0, 1.0]); way = w * (0.35 + 0.65 * max(d @ AX, 0)) - AX * 0.62 + rs.uniform(-0.28, 0.28, 3)
        rows.append((p - n * 0.013, n, way, tone(p[2], rs.uniform(0.98, 1.03)), rs.choice([0.85, 1.0, 1.15, 1.3])))
    va.fur(b, "fluff", rows, "body", 0.085, 0.046, 1, lift=(0.1, 0.26))
    # the fringe falls over the forehead and down beside the cheeks, longest at the sides
    top, side = Fur(b, face), Fur(b, tree); soft = [(0, "#D6D1BE"), (1, "#E6E2D3")]
    for i, (x, l, w) in enumerate(((-0.066, 0.046, 0.034), (0.066, 0.046, 0.034), (-0.045, 0.036, 0.034), (0.046, 0.034, 0.034), (-0.022, 0.036, 0.034), (0.024, 0.038, 0.034), (0.002, 0.044, 0.036))):
        top.tuft("fringe", (x, -0.19, 0.572 - 3.6 * x * x), (x * 2.0 + (0.12 if i % 2 else -0.1), -0.3, -1), l, w, soft, "head", flick=0.012, thick=0.34, sink=0.006, stem=0.7)
    for i, (x, z, l) in enumerate(((0.082, 0.57, 0.075), (0.1, 0.55, 0.08), (0.092, 0.578, 0.05))):
        for s in (1, -1):
            side.tuft("sidelock", (x * s, -0.19, z), (0.25 * s, -0.25, -1), l, 0.044, soft, "body", flick=0.02, thick=0.4, sink=0.008, stem=0.7)


def spoke(b, name, d, l, seed):
    """A spoke of thistledown: a pale stalk feathered all round with hairs that point outward, a seed at its end."""
    d = unit(*d); p = BC + d / math.sqrt(((d / BR) ** 2).sum()); x = unit(*np.cross(d, (0.3, 0.2, 1.0))); y = np.cross(d, x); rs = np.random.RandomState(seed); c = srgb(PLUME)
    V, F = tube([p - d * 0.01, p + d * l * 0.3, p + d * l * 0.7, p + d * l], [0.0125, 0.013, 0.009, 0.0045], seg=9, per=3); b.add(name, outward((V, F)), PLUME, "body", fuse=False, surface="fur")
    H = []
    for i in range(30):
        t = (i + 0.5) / 30; a = i * 2.4; o = x * math.cos(a) + y * math.sin(a); H.append((p + d * l * t * 0.86 + o * 0.008 * (1 - 0.6 * t), o, d, c * (0.86 if i % 3 else 1.05), 1.1 - 0.45 * t))
    va.fur(b, name + "hair", H, "body", 0.036, 0.0052, seed, lift=(0.34, 0.5))
    e = p + d * (l + 0.012); L = [e - d * 0.02, e - d * 0.005, e + d * 0.01, e + d * 0.024]; V, F = tube(L, [0.0045, 0.0108, 0.01, 0.0035], seg=9, per=3); b.add(name + "seed", outward((V, F)), None, "body", tint=ex.lit(V, F, SEED), fuse=False, surface="shell")


SPOKES = ((-0.36, -0.2, 1.0, 0.1), (0.3, -0.3, 1.0, 0.115), (0.86, 0.05, 0.95, 0.11), (1.0, -0.22, 0.42, 0.11), (1.0, 0.25, 0.0, 0.105), (1.0, -0.2, -0.38, 0.105), (0.78, 0.3, -0.72, 0.1), (-0.85, 0.12, 0.85, 0.115), (-1.0, -0.22, 0.26, 0.11), (-1.0, 0.3, -0.1, 0.1), (-1.0, -0.12, -0.46, 0.105), (-0.72, 0.35, -0.78, 0.095),
          (-0.5, -1.0, 0.36, 0.095), (0.56, -1.0, 0.4, 0.095), (0.0, 0.7, 1.0, 0.11), (0.42, 1.0, 0.2, 0.095), (-0.5, 1.0, 0.36, 0.1), (0.05, 1.0, -0.35, 0.09))


OVAL = [(1.0, 0.0), (0.8, 0.62), (0.3, 0.96), (-0.35, 0.94), (-0.85, 0.52), (-1.0, -0.08), (-0.75, -0.7), (0, -1.0), (0.74, -0.7)]


def thistlewisp(src, out):
    k = Kit(src, coat="leaf"); b = Bird(k)
    add_figure(b); tree = b.skin(0.0062)
    add_leaves(b); add_face(b, tree); add_wings(b); add_roots(b)
    b.build(voxel=0.0062, smooth=4, band=0.005, wband=0.03)
    ex.eyes_of(b, tree, (0.0345, -0.213, 0.514), (0.42, -0.91, 0.06), (0.0162, 0.0196), OVAL,
               [(None, "#3A2414", None), (so.oval(0.62, 0.42, (0.0, -0.46), n=16), "#7A5230", None), (so.oval(0.34, 0.3, (0.18, 0.42), n=12), "#FFFFFF", None)], INK,
               brow=(0.25, 0.5), line=0.26, fine=0.008, rim=1.14)
    add_down(b); add_fluff(b, b.skin(0.013), tree)
    for i, (x, y, z, l) in enumerate(SPOKES):
        spoke(b, f"spoke{i}", (x, y, z), l * 1.12, i)
    b.build(voxel=0.013, smooth=4, band=0.008, wband=0.03, name="down")
    k.export(out)


if __name__ == "__main__":
    thistlewisp(*args())
