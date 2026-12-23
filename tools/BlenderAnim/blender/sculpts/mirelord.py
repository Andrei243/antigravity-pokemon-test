# Mirelord (No. 2195 of our own, grown from Quagsire) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mirelord.py -- <the export's Mirelord.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2195-Mirelord.jpg): Quagsire settled into its bog and become its lord:
# broad and heavy, its blue gone the grey green of still water, a cream jaw and a great cream belly, Quagsire's small
# far-apart eyes over a mouth that runs from cheek to cheek; the stubs at its head's sides have grown into three long
# frilled gills a side, teal stalks fringed with dark red; moss lies over its crown, shoulders and back with bulrushes
# and grass standing in it; heavy arms hang to the knee on webbed hands; a lobed fin runs down its back, and its tail
# ends in a fin as broad as a lily's leaf.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, sheet, srgb, inside, smoothstep, unit, axes, eye_look, spline, spread, outward, sibling, args

g = sibling("glacirune")
Bird, vane, ramp, lock = g.Bird, g.vane, g.ramp, g.lock
surface_of = sibling("kirinine").surface_of
steady = sibling("tripluma").steady

SKIN, DARK, ALGAE = "#5E7F80", "#466468", "#5C7A5C"
CREAM, CREAM2, FOLD, INK, MAW = "#C8C49A", "#A9A47E", "#8A8262", "#15191A", "#5E3F3C"
MOSS, MOSS2, MOSS3 = "#6B8040", "#8CA159", "#52632F"
BLADE, BLADE2, REED, REED2 = "#7A9650", "#648044", "#6E503A", "#543C2C"
STALK, TIP, FRILL, FRILL2 = "#5E8A90", "#25494D", "#70363D", "#532830"
WEB, PAD, PAD2, FIN = "#788B70", "#4A6640", "#39512F", "#476A62"

H, HR = np.array([0, -0.055, 0.728]), np.array([0.156, 0.15, 0.104])
VOXEL, SMOOTH = 0.0098, 4


def lip(x):
    """How high the cream of the jaw reaches x from the middle: a long level lip that dips a little and turns up at its ends."""
    a = np.abs(x)
    return H[2] - 0.028 - 0.004 * np.cos(np.clip(a / 0.09, 0, 1) * math.pi) + 2.6 * np.clip(a - 0.06, 0, 0.09) ** 2


TAIL = [(0.0, 0.12, 0.215), (0.045, 0.235, 0.148), (0.13, 0.345, 0.108), (0.235, 0.42, 0.112), (0.318, 0.462, 0.175), (0.35, 0.474, 0.25)]
TAILR = [0.125, 0.1, 0.077, 0.055, 0.032, 0.01]


def add_body(k):
    k.add("belly", ell((0, -0.015, 0.345), (0.206, 0.178, 0.196)), SKIN, "body")
    k.add("hips", ell((0, 0.025, 0.225), (0.198, 0.165, 0.118)), SKIN, "body")
    k.add("chest", ell((0, 0.0, 0.53), (0.19, 0.142, 0.135)), SKIN, "body")
    k.add("breast", ell((0.072, -0.082, 0.52), (0.095, 0.068, 0.062)), SKIN, "body", mirror=True)
    k.add("back", ell((0, 0.075, 0.45), (0.165, 0.11, 0.2)), SKIN, "body")
    k.add("tail", tube(TAIL, TAILR, seg=24), SKIN, "tail")
    # arms as heavy as legs, hung to the knee, and a webbed hand
    k.add("shoulder", ell((0.198, 0.005, 0.552), (0.088, 0.095, 0.088)), SKIN, "arm{s}", mirror=True)
    k.add("arm", tube([(0.205, 0.0, 0.55), (0.27, -0.005, 0.46), (0.303, -0.04, 0.36), (0.306, -0.092, 0.275)], [0.084, 0.082, 0.078, 0.058]), SKIN, "arm{s}", mirror=True)
    P = np.array([0.306, -0.112, 0.235])
    k.add("hand", ell(P, (0.066, 0.046, 0.056)), SKIN, "arm{s}", mirror=True)
    k.add("leg", ell((0.142, 0.0, 0.185), (0.103, 0.12, 0.112)), SKIN, "leg{s}", mirror=True)
    k.add("shin", tube([(0.146, 0.0, 0.16), (0.154, -0.006, 0.09), (0.156, -0.012, 0.062)], [0.09, 0.077, 0.07]), SKIN, "leg{s}", mirror=True)
    k.add("foot", ell((0.16, -0.05, 0.03), (0.082, 0.085, 0.033)), SKIN, "leg{s}", mirror=True)
    for i, (a, L) in enumerate(((-46, 0.08), (-14, 0.096), (18, 0.096), (50, 0.082))):
        q = math.radians(a)
        d = unit(math.sin(q) * 0.95, -0.42, -math.cos(q)); b = P + d * 0.03
        k.add(f"finger{i}", tube([b, b + d * L * 0.62, b + d * L + (0, 0.006, 0)], [0.023, 0.021, 0.0205]), SKIN, "arm{s}", mirror=True)
        e = np.array([math.sin(q), -math.cos(q), 0]); c = np.array([0.16, -0.05, 0.024])
        k.add(f"toe{i}", tube([c + e * 0.04, c + e * 0.088, c + e * 0.125 - (0, 0, 0.002)], [0.027, 0.0235, 0.0225]), SKIN, "leg{s}", mirror=True)
        if i < 3:
            w = math.radians(a + 16); d2 = unit(math.sin(w) * 0.95, -0.42, -math.cos(w)); n = unit(0, -1, 0.42); s = np.cross(d2, n)
            V, F = ell((0, 0, 0), (0.026, 0.0085, 0.036), sub=2)
            k.add(f"web{i}", outward((V @ np.stack([s, n, d2]) + P + d2 * 0.064 - (0, 0.004, 0), F)), WEB, "arm{s}", fuse=False, mirror=True, surface="skin")
            e2 = np.array([math.sin(w), -math.cos(w), 0])
            k.add(f"footweb{i}", outward(ell(c + e2 * 0.078 - (0, 0, 0.004), (0.03, 0.032, 0.013), rot=(0, 0, a + 16), sub=2)), WEB, "leg{s}", fuse=False, mirror=True, surface="skin")


def add_head(k):
    k.add("nape", ell((0, 0.03, 0.665), (0.148, 0.125, 0.14)), SKIN, "head")
    k.add("throat", ell((0, -0.045, 0.61), (0.135, 0.115, 0.07)), SKIN, "head")
    k.add("skull", ell(H, HR), SKIN, "head")
    k.add("snout", ell(H + (0, -0.062, -0.012), (0.142, 0.108, 0.062)), SKIN, "head")
    k.add("jaw", ell(H + (0, -0.042, -0.073), (0.15, 0.122, 0.064)), CREAM, "head")


def add_colours(k):
    head = ["skull", "snout", "jaw", "nape", "throat"]
    trunk = ["belly", "hips", "chest", "breast"]
    # the cream of its front: the jaw, two lobes of a breast and the great belly, one below the other
    def front(P):
        x, z = np.abs(P[:, 0]), P[:, 2]
        half = np.interp(z, [0.17, 0.2, 0.25, 0.32, 0.4, 0.455, 0.5, 0.56, 0.6, 0.64], [0.05, 0.1, 0.143, 0.162, 0.152, 0.13, 0.142, 0.13, 0.108, 0.112])
        return inside(x - half - 0.005 * np.sin(z * 70), 0.01) * (P[:, 1] < -0.03) * inside(0.168 - z, 0.01)
    k.paint(lambda P: front(P) * (P[:, 2] < 0.655), CREAM, on=trunk + ["throat", "jaw"])
    k.paint(lambda P: inside(P[:, 2] - lip(P[:, 0]), 0.0025) * inside(P[:, 1] + 0.082 - 0.25 * (P[:, 2] - 0.68), 0.006) * (P[:, 2] > 0.6), CREAM, on=head)
    k.paint(lambda P: inside(lip(P[:, 0]) - P[:, 2], 0.0025) * (P[:, 1] < -0.02), SKIN, on=head)
    k.paint(lambda P: inside(-0.082 - P[:, 1] + 0.25 * (P[:, 2] - 0.68), 0.006) * (P[:, 2] > 0.57), SKIN, on=head)
    k.paint(lambda P: 0.6 * smoothstep(0.32, 0.18, P[:, 2]) * front(P), CREAM2, on=trunk)
    k.paint(lambda P: 0.65 * inside(np.abs(P[:, 2] - 0.612 + 0.5 * np.clip(np.abs(P[:, 0]) - 0.05, 0, 1)) - 0.012, 0.012) * (P[:, 1] < -0.06) * inside(np.abs(P[:, 0]) - 0.115, 0.01), CREAM2, on=["throat", "jaw", "chest"])
    # cream under the tail, its edge scalloped
    L = spline(TAIL, per=40); R = np.interp(np.linspace(0, 1, len(L)), np.linspace(0, 1, len(TAILR)), TAILR)
    def under(P):
        i = np.argmin(((P[:, None] - L[None]) ** 2).sum(2), axis=1)
        return inside(P[:, 2] - L[i, 2] + R[i] * (0.3 + 0.13 * np.sin(i * 0.2375)), 0.009) * (P[:, 1] > 0.19)
    k.paint(under, CREAM, on=["tail"])
    # a bloom of green on the arms, the thighs and the flanks, and the back a shade darker
    blooms = [((0.35, -0.02, 0.42), 0.055), ((0.33, -0.09, 0.3), 0.04), ((0.2, -0.09, 0.14), 0.06), ((-0.21, -0.08, 0.16), 0.065), ((-0.35, -0.02, 0.35), 0.055), ((0.19, 0.1, 0.33), 0.07), ((-0.18, 0.12, 0.3), 0.075), ((0.1, 0.31, 0.2), 0.05)]
    def bloom(P):
        w = 0.013 * (np.sin(P[:, 0] * 62 + P[:, 2] * 45) + np.sin(P[:, 2] * 80 - P[:, 1] * 50))
        return inside(np.min([np.linalg.norm(P - c, axis=1) - r for c, r in blooms], axis=0) + w, 0.012)
    k.paint(lambda P: 0.75 * bloom(P), ALGAE, on=["arm", "leg", "shin", "belly", "hips", "back", "tail", "hand"])
    k.paint(lambda P: 0.45 * smoothstep(0.02, 0.14, P[:, 1]) * (P[:, 2] > 0.1), DARK, on=["back", "nape", "hips", "chest", "belly", "shoulder"])
    k.paint(lambda P: 0.5 * smoothstep(0.1, 0.02, P[:, 2]), DARK, on=["foot", "shin", "toe"])


def on_front(tree, x, z, y=-1.0):
    h = tree.ray_cast(Vector((x, y, z)), Vector((0, 1, 0)))
    return np.array(h[0]), np.array(h[1])


def add_lines(k, tree):
    """The long mouth laid along the lip, its shadow, the nostrils, and the folds of the throat and the breast."""
    L = []
    for t in np.radians(np.linspace(-68, 68, 23)):
        d = np.array([math.sin(t), -math.cos(t), 0]); x = 0.148 * math.sin(t)
        L.append(np.array(tree.ray_cast(Vector((H[0], H[1] + 0.02, float(lip(x)))) + Vector(d) * 0.5, Vector(-d))[0]))
    k.add("mouth", tube(L, [0.002, 0.0045] + [0.0056] * 19 + [0.0045, 0.002], seg=8, per=3), INK, "head", fuse=False)
    for s in (1, -1):
        p, n = on_front(tree, 0.03 * s, H[2] + 0.012)
        k.decal(p, unit(0.2 * s, -1, 0.35), (0.0058, 0.0085), INK, up=(0.6 * s, 0, 1), eps=0.0035, rings=4, segs=20)
    for nm, r, pts in (("fold0", 0.0062, ((-0.112, 0.468), (-0.094, 0.461), (-0.06, 0.459), (-0.02, 0.472), (0, 0.48), (0.02, 0.472), (0.06, 0.459), (0.094, 0.461), (0.112, 0.468))),
                       ("fold1", 0.0045, ((-0.105, 0.6), (-0.06, 0.584), (0, 0.579), (0.06, 0.584), (0.105, 0.6)))):
        Q = [on_front(tree, x, z)[0] for x, z in pts]
        k.add(nm, tube(Q, [0.0015] + [r] * (len(Q) - 2) + [0.0015], seg=7, per=4), FOLD, "body" if nm == "fold0" else "head", fuse=False)


def add_gills(b):
    """Three frilled gills a side: a stalk that bows up and out, a dark red web along it, and barbs on both its edges."""
    G = (([(0.128, 0.03, 0.775), (0.182, 0.045, 0.808), (0.236, 0.058, 0.866), (0.272, 0.066, 0.935)], 0.022, 9, 0.058),
         ([(0.14, 0.032, 0.725), (0.202, 0.05, 0.728), (0.268, 0.064, 0.758), (0.332, 0.07, 0.808)], 0.022, 10, 0.058),
         ([(0.13, 0.03, 0.675), (0.184, 0.044, 0.65), (0.238, 0.054, 0.638), (0.292, 0.058, 0.642)], 0.019, 8, 0.05))
    face = np.array(unit(0.42, -0.9, 0.12))
    n = 0
    for i, (pts, r, count, long) in enumerate(G):
        P = spline(pts, n=41); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        t = np.linspace(0, 1, 41)
        R = r * np.interp(t, [0, 0.25, 0.7, 1], [1.15, 0.85, 0.6, 0.35])
        b.add(f"stalk{i}", outward(tube(P[:30:5], R[:30:5], seg=10, per=3)), STALK, "head", fuse=False, mirror=True)
        b.add(f"stalkend{i}", outward(tube(P[24::4], R[24::4] * 1.04, seg=10, per=3)), TIP, "head", fuse=False, mirror=True)
        # the web behind the stalk
        w = 0.026 * np.sin(np.pi * np.clip(t * 0.93 + 0.06, 0, 1)) ** 0.6
        shp, a, c, s = vane(P[4:] - face * 0.004, w[4:], w[4:], face, 0.013)
        b.add(f"web{i}", shp, None, "head", tint=ramp(a, [(0, FRILL2), (0.55, FRILL2), (0.75, TIP), (1, TIP)]), fuse=False, mirror=True)
        for j in range(count):
            q = 0.14 + 0.86 * j / (count - 1); m = int(round(q * 40)); m0 = min(m, 38)
            for sg in ((1, -1) if j < count - 1 else (0,)):
                o = np.cross(face, T[m0]) * sg
                d = unit(*(T[m0] * (0.62 if sg else 1) + o))
                L = long * (0.72 + 0.4 * math.sin(math.pi * min(q * 0.9 + 0.08, 1))) * (1.0 if sg else 0.8)
                col = (FRILL if (j + (sg > 0)) % 2 else FRILL2) if q < 0.62 else ("#2F585C" if j % 2 else TIP)
                b.add(f"barb{n}", lock(P[m] + o * w[m] * 0.35 + face * 0.002 * (j % 2), d, L, 0.0225, 0.0125, up=face, flick=0.06), col, "head", fuse=False, mirror=True)
                n += 1


def add_fins(b):
    # the back's fin: four lobes in one ridge, leaning to the right so that both cameras see its side
    lean = unit(0.5, 0.85, 0.18)
    b.add("finroot", tube([(0.004, 0.145, 0.62), (0.006, 0.172, 0.5), (0.008, 0.182, 0.4), (0.008, 0.18, 0.31)], [0.016, 0.026, 0.026, 0.016]), FIN, "body")
    for i, (y, z, r) in enumerate(((0.165, 0.6, 0.058), (0.18, 0.5, 0.066), (0.188, 0.4, 0.06), (0.186, 0.315, 0.048))):
        c = np.array([0.0, y, z]) + lean * r * 0.72
        side = unit(*np.cross(lean, (0, 0, 1.0))); up = np.cross(side, lean)
        V, F = ell((0, 0, 0), (0.0205, r * 1.05, r * 0.8), sub=3)
        b.add(f"fin{i}", (V @ np.stack([side, lean, up]) + c, F), FIN, "body")
    # the tail's: a leaf of a fin that stands round its end, veined, in the tail's own plane
    B = unit(0.62, 0.78, 0); Z = np.array([0, 0, 1.0]); N = np.cross(B, Z)
    o = np.array([0.235, 0.418, 0.0])
    line = [o + B * u + Z * z for u, z in ((-0.12, 0.085), (-0.02, 0.085), (0.09, 0.118), (0.17, 0.19), (0.2, 0.275), (0.196, 0.345))]
    P = spline(line, n=49); t = np.linspace(0, 1, 49)
    out_ = 0.082 * np.interp(t, [0, 0.12, 0.35, 0.6, 0.82, 0.94, 1], [0.1, 0.55, 0.96, 1, 0.8, 0.45, 0.05])
    in_ = 0.105 * np.interp(t, [0, 0.12, 0.35, 0.6, 0.82, 0.94, 1], [0.1, 0.7, 1, 1, 0.8, 0.45, 0.05])
    edge = 1 + 0.045 * np.sin(t * 26)
    shp, a, c, s = vane(P, out_ * edge, in_ * edge, N, 0.026)
    C = ramp(np.clip(np.abs(c), 0, 1), [(0, "#5C7A4C"), (1, PAD)])
    b.add("pad", shp, None, "tail", tint=C, fuse=False, surface="leaf")
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S = np.cross(T, N)
    n = 0
    for m in (8, 15, 22, 29, 36):
        for sg in (1, -1):
            w = min(out_[m], in_[m]) * 0.8
            q = [P[m] + S[m] * sg * w * f + T[m] * w * 0.55 * f + N * 0.0 for f in (0.12, 0.45, 0.78, 0.98)]
            for f in (1, -1):
                h = [0.0125, 0.0105, 0.007, 0.004]
                b.add(f"vein{n}", outward(tube([p + N * f * e for p, e in zip(q, h)], [0.0052, 0.005, 0.0042, 0.002], seg=6, per=2)), PAD2, "tail", fuse=False, surface="leaf")
                n += 1


def add_moss(b, tree):
    """Moss in heaps: over the crown with drips on the brow, on both shoulders, down the back, on an arm and the tail."""
    rs = np.random.RandomState(2195)
    n = 0
    def heap(at, way, spread_, count, r, bone, flat=0.62):
        nonlocal n
        o, w = np.array(at, float), unit(*way); x, y = axes(w)
        for i in range(count):
            q = 2.399963 * i; f = math.sqrt((i + 0.3) / count)
            p = o + x * math.cos(q) * spread_[0] * f + y * math.sin(q) * spread_[1] * f
            h = tree.ray_cast(Vector(p + w * 0.3), Vector(-w))
            if h[0] is None or np.linalg.norm(np.array(h[0]) - o) > max(spread_) * 1.9:
                continue
            nr = np.array(h[1]); e = r * rs.uniform(0.75, 1.2) * (1.12 - 0.4 * f)
            b.add(f"moss{n}", ell(np.array(h[0]) + nr * e * (flat - 0.62), (e, e, e), sub=2), MOSS, bone, surface="leaf")
            n += 1
    heap((0, 0.0, 0.83), (0, 0.08, 1), (0.135, 0.128), 46, 0.034, "head", flat=0.72)
    k_b = lambda pts, r, bone: [heap(p, w, (0.001, 0.001), 1, r * s, bone) for (p, w), s in zip(pts, (1, 0.85, 0.7, 0.6))]
    for x, dz in ((-0.055, 0.05), (0.02, 0.018), (0.082, 0.045), (-0.108, 0.02), (0.125, 0.02)):                       # what hangs down on the brow
        for f, r in ((0, 0.024), (0.35, 0.0205), (0.7, 0.017), (1.0, 0.0145)):
            heap((x, -0.13, 0.815 - dz * f), (x * 1.2, -1, 0.75), (0.02, 0.02), 1, r, "head")
    # over the nape and down either side of the back's fin
    heap((0.06, 0.15, 0.7), (0.3, 1, 0.35), (0.075, 0.07), 14, 0.028, "head")
    heap((-0.1, 0.12, 0.64), (-0.5, 1, 0.25), (0.06, 0.075), 12, 0.027, "head")
    heap((0.075, 0.18, 0.46), (0.3, 1, 0.1), (0.04, 0.085), 12, 0.025, "body")
    heap((-0.08, 0.18, 0.38), (-0.3, 1, 0), (0.045, 0.06), 9, 0.025, "body")
    heap((0.03, 0.22, 0.25), (0.15, 1, 0.75), (0.07, 0.055), 12, 0.026, "tail")
    # the shoulders, the upper arms and the tail's back
    for s, bone in ((1, "armR"), (-1, "armL")):
        heap((0.225 * s, 0.01, 0.62), (0.62 * s, 0.05, 1), (0.085, 0.07) if s > 0 else (0.06, 0.06), 16 if s > 0 else 10, 0.029, bone)
        heap((0.27 * s, -0.06, 0.52), (0.8 * s, -0.9, 0.35), (0.03, 0.035), 5 if s > 0 else 3, 0.023, bone)
        heap((0.37 * s, -0.03, 0.385 if s > 0 else 0.42), (1 * s, -0.35, 0.05), (0.032, 0.05), 7, 0.022, bone)
    heap((0.15, 0.36, 0.2), (0.0, 0.1, 1), (0.05, 0.035), 8, 0.021, "tail")
    def lumps(P):
        q = P * 34
        return np.sin(q[:, 0] + 1.3 * np.sin(q[:, 2] * 0.7)) + np.sin(q[:, 1] * 1.1 + 2.0 + 0.8 * np.sin(q[:, 0] * 0.6)) + np.sin(q[:, 2] * 1.2 + 0.5)
    b.paint(lambda P: 0.8 * smoothstep(0.3, 1.4, lumps(P)), MOSS2)
    b.paint(lambda P: 0.75 * smoothstep(-0.6, -1.7, lumps(P)), MOSS3)


def add_plants(b):
    """Bulrushes and blades of grass in two stands on the crown, sprigs in the moss behind."""
    P0, F0, _ = b.k.surfaces["moss"]; heaps = BVHTree.FromPolygons(P0.tolist(), F0)
    def reed(name, p, d, L, bone="head", r=0.0205, size=0.082):
        p, d = np.array(p, float), unit(*d); e = p + d * L
        b.add(name + "stem", outward(tube([p, p + d * L * 0.5 + (0.004, 0, 0), e, e + d * (size + 0.045)], [0.0098, 0.0092, 0.0085, 0.003], seg=8, per=3)), BLADE2, bone, fuse=False, surface="leaf")
        b.add(name, outward(tube([e, e + d * size * 0.5, e + d * size], [r * 0.86, r, r * 0.86], seg=12, per=3)), REED, bone, fuse=False)
    def blade(name, p, d, L, w=0.03, bone="head", flick=0.25, up=(0.5, -0.86, 0.1), c=0):
        b.add(name, lock(p, d, L, w, 0.014, up=up, flick=flick * 0.3), (BLADE, BLADE2)[c % 2], bone, fuse=False, surface="leaf")
    reed("rush0", (0.082, 0.02, 0.84), (0.22, 0.05, 1), 0.115)
    reed("rush1", (0.1, 0.035, 0.835), (0.5, 0.1, 1), 0.07, size=0.07)
    reed("rush2", (-0.07, 0.02, 0.845), (0.06, 0.05, 1), 0.082, size=0.074)
    reed("rush3", (-0.09, 0.03, 0.838), (-0.3, 0.05, 1), 0.05, size=0.062)
    for i, (x, y, d, L) in enumerate(((0.062, 0.012, (-0.12, 0, 1), 0.165), (0.108, 0.015, (0.62, 0, 1), 0.15), (0.09, 0.045, (0.32, 0.2, 1), 0.15), (0.015, 0.03, (-0.05, 0.1, 1), 0.1), (-0.055, 0.03, (0.35, 0.1, 1), 0.13), (-0.105, 0.02, (-0.62, 0, 1), 0.115), (-0.085, 0.045, (-0.15, 0.1, 1), 0.115))):
        blade(f"grass{i}", (x, y, 0.838), d, L, c=i)
    # sprigs: a few round leaves from one place
    for i, (p, n, bone, L) in enumerate((((0.03, -0.085, 0.845), (0.15, -0.6, 1), "head", 0.05), ((-0.045, -0.05, 0.86), (-0.2, -0.3, 1), "head", 0.045), ((0.27, 0.02, 0.63), (0.7, 0.1, 1), "armR", 0.05), ((-0.25, 0.02, 0.63), (-0.7, 0.2, 1), "armL", 0.045),
                                         ((0.09, 0.2, 0.7), (0.4, 1, 0.6), "head", 0.05), ((-0.09, 0.225, 0.4), (-0.3, 1, 0.5), "body", 0.045), ((0.05, 0.255, 0.27), (0.2, 0.8, 1), "tail", 0.055), ((0.17, 0.375, 0.205), (0.1, 0.3, 1), "tail", 0.045))):
        n = unit(*n); x, y = axes(n); p = np.array(heaps.find_nearest(Vector(p))[0])
        for j in range(5):
            q = 2 * math.pi * j / 5 + i; o = x * math.cos(q) + y * math.sin(q)
            b.add(f"sprig{i}{j}", lock(p - n * 0.006, n * (0.85 if j else 1.6) + o, L, 0.026, 0.0125, up=n, flick=0.1), (BLADE, BLADE2)[j % 2], bone, fuse=False, surface="leaf")
    # and long grass behind the right shoulder
    for i, (d, L) in enumerate((((0.5, 0.75, 1), 0.15), ((0.8, 0.6, 0.75), 0.13), ((0.25, 0.9, 0.9), 0.12))):
        blade(f"backgrass{i}", np.array(heaps.find_nearest(Vector((0.115, 0.15, 0.7)))[0]) - unit(*d) * 0.012, d, L, bone="head", c=i)


def eye(u, v):
    """Quagsire's: a black bead with a glint."""
    c = np.tile(srgb(INK), (len(u), 1))
    c[np.hypot((u + 0.18) / 0.27, (v - 0.36) / 0.27) < 1] = (1, 1, 1)
    return c


def mirelord(src, out):
    kit = Kit(src, coat="scales")
    b = Bird(kit)
    b.decal = kit.decal
    add_body(b)
    add_head(b)
    add_fins(b)
    add_colours(b)
    tree = surface_of(kit, VOXEL, SMOOTH)
    add_lines(b, tree)
    add_gills(b)
    b.build(voxel=VOXEL, smooth=SMOOTH, band=0.006, wband=0.026)
    n = unit(0.52, -0.84, 0.14)
    p = np.array([0.098, -0.17, H[2] + 0.034])
    h = tree.ray_cast(Vector(p + n * 0.3), Vector(-n)); p = np.array(h[0])
    E = [(steady(kit, p * (s, 1, 1), n * (s, 1, 1), reach=0.0024), n * (s, 1, 1)) for s in (1, -1)]
    add_moss(b, tree)
    b.build(voxel=0.0105, smooth=2, band=0.01, wband=0.03, name="moss")
    add_plants(b)
    b.build(name="plants")
    def lay(state):
        f = eye_look(state, eye, srgb(SKIN), srgb(INK), line=0.2)
        for s, (q, m) in zip((1, -1), E):
            kit.decal(q, m, (0.021, 0.0235) if state in ("Open", "Fierce") else (0.0275, 0.0255), f if s > 0 else (lambda u, v: f(-u, v)), eps=0.005, rings=24, segs=72)
    kit.eye_states(lay)
    kit.export(out)


if __name__ == "__main__":
    mirelord(*args())
