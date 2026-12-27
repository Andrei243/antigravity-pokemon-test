# Glacirune (No. 2144 of our own, grown from Articuno) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/glacirune.py -- <the export's Glacirune.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2144-Glacirune.jpg): Articuno grown tall and pale: a mint and ice
# blue bird on a long neck and long bare legs, with a shaggy white breast, a narrow ice blue eye under a feathered brow, a
# small slate beak rimed at its point, three long blades of clear ice swept back off its crown, great wings half open, white at the arm, with a
# cluster of crystals standing at each wrist, and behind it, where Articuno's ribbon was, a veil of aurora that springs
# narrow from the rump and billows out wide to its right and down, violet and indigo with green light along its folds, its
# hem in lobes and one corner curled up in a hook, some stars in it.
# The frame of the three birds is here: fulguris.py and pyrevant.py take it through sibling("glacirune"): Bird (a kit
# whose measures are this bird's, set on another skeleton), vane (a feather whose colour runs along it), the wing, the
# coat, the leg, the beak, the brow and the eye.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
from sculptkit import Kit, ell, tube, hull, sheet, srgb, inside, smoothstep, unit, frames, spline, on_ell, outward, sibling, args

sp = sibling("spearow_first")                       # the bare foot
lock = sibling("lancerow").lock               # a short feather point
shard = sibling("aurorelle").shard
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes


# ==== the frame of the three birds ===========================================================================================
def ramp(t, stops):
    """Colours along t: stops is [(t, colour)...]; gives N x 3 linear colours."""
    t = np.atleast_1d(np.asarray(t, float)); T = [s[0] for s in stops]; C = np.array([srgb(s[1]) for s in stops])
    return np.stack([np.interp(t, T, C[:, i]) for i in range(3)], -1)


class Bird:
    """The kit seen in this bird's own measures: every place is turned into the model's by a scale and a shift, and a loose
    piece may carry a colour for each of its points (tint), which the kit itself cannot give."""

    def __init__(self, k, scale=1.0, shift=(0, 0, 0)):
        self.k, self.s, self.o = k, scale, np.array(shift, float)

    def out(self, V):
        return np.asarray(V, float) * self.s + self.o

    def back(self, P):
        return (np.asarray(P, float) - self.o) / self.s

    def add(self, name, shape, colour, bone, tint=None, **kw):
        V, F = shape
        if tint is not None:
            colour = tint.mean(0)
        self.k.add(name, (self.out(V), F), colour, bone, **kw)
        if tint is not None:
            for p in self.k.parts[-(2 if kw.get("mirror") else 1):]:
                p["tint"] = tint

    def paint(self, mask, colour, on=None):
        self.k.paint(lambda P: mask(self.back(P)), colour, on=on)

    def skin(self, voxel, smooth=4):
        """The fused body as it will be, in this bird's measures, for feathers to be laid on."""
        P, F = self.k._fuse(voxel * self.s, smooth)
        return BVHTree.FromPolygons(self.back(P).tolist(), F)

    def grow(self, about, big, keep=()):
        """Everything laid on the head so far made larger about a place (a small head on a long neck is lost at the game's
        size), but the parts whose names begin so; gives the grown place of any place on the head, and shrunk the other way."""
        c = np.array(about, float)
        for p in self.k.parts:
            if p["bone"] in ("head", "jaw") and not p["name"].startswith(tuple(keep)):
                p["V"] = self.out(c + (self.back(p["V"]) - c) * big)
        return lambda q: c + (np.asarray(q, float) - c) * big

    def build(self, voxel=0.0085, **kw):
        k = self.k; parts = [p for p in k.parts if not p["fuse"] and not p["carve"]]; fused = any(p["fuse"] for p in k.parts)
        ob = k.build(voxel=voxel * self.s, **kw)
        at = len(k.surfaces[kw.get("name") or k.name][0]) if fused else 0
        loops = np.empty(len(ob.data.loops), np.int32); ob.data.loops.foreach_get("vertex_index", loops)
        colour = np.full((len(ob.data.vertices), 3), -1.0)
        for p in parts:
            if "tint" in p:
                colour[at:at + len(p["V"])] = p["tint"]
            at += len(p["V"])
        data = ob.data.color_attributes["Color"].data
        for i in np.nonzero(colour[loops][:, 0] >= 0)[0].tolist():
            data[i].color = (*colour[loops[i]], 1.0)
        return ob


def vane(line, left, right, face, thick, tilt=0.0):
    """
    A feather, a plume, a streamer: a thin blade along line with a ridge down each face, left and right its half widths
    at each point, face the way its broad side looks, tilt degrees it is turned about its own line. Returns the shape
    and, for each of its points, where along it (0 to 1), where across (-1 to 1) and on which face (1 front, -1 back).
    """
    P = np.array(line, float); m = len(P)
    T, A, B = frames(P, face=face)
    if tilt:
        w = math.radians(tilt); A, B = A * math.cos(w) + B * math.sin(w), B * math.cos(w) - A * math.sin(w)
    l, r = np.maximum(left, 6e-4)[:, None], np.maximum(right, 6e-4)[:, None]
    w = np.minimum(1.0, (l + r) / max(float((l + r).max()) * 0.5, 1e-6)); h, e = thick / 2 * w, thick * 0.2 * w
    c = P + A * (r - l) / 2
    V = np.stack([P - A * l + B * e, c + B * h, P + A * r + B * e, P + A * r - B * e, c - B * h, P - A * l - B * e], 1).reshape(-1, 3)
    F = [[i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j] for i in range(m - 1) for j in range(6)]
    F += [[5, 4, 3, 2, 1, 0], [m * 6 - 6 + j for j in range(6)]]
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); s /= s[-1]
    return outward((V, F)), np.repeat(s, 6), np.tile([-1.0, 0, 1, 1, 0, -1], m), np.tile([1.0, 1, 1, -1, -1, -1], m)


# how wide a long feather is along its length: (share of the length, left half, right half)
ROUND = ((0, 0.5, 0.5), (0.16, 0.78, 0.78), (0.4, 1, 1), (0.66, 1, 0.96), (0.8, 0.84, 0.8), (0.9, 0.56, 0.54), (0.97, 0.24, 0.22), (1, 0.02, 0.02))


class Wing:
    """
    A wing half open and hanging, in one upright plane that looks half out and half ahead: an arm that rises from the
    shoulder to the wrist and every feather hung from it. Places in it are (out, up) from the shoulder.
    """
    EX, EZ = unit(0.87, 0.49, 0), np.array([0, 0, 1.0])
    ARM = [(-0.05, -0.05), (0.05, -0.005), (0.14, 0.055), (0.215, 0.14), (0.262, 0.205), (0.292, 0.188)]

    def __init__(self, bird, root, grow=1.0):
        self.b, self.o, self.g = bird, np.array(root, float), grow
        self.n = np.cross(self.EX, self.EZ)                                            # toward the front
        self.line = spline([(*p, 0) for p in self.ARM], n=61)[:, :2]
        self.count = 0

    def at(self, a, z, off=0.0):
        return self.o + (self.EX * a + self.EZ * z) * self.g + self.n * off

    def on(self, t):
        """A place along the arm, 0 at the shoulder and 1 at the wrist."""
        return self.line[int(round(8 + t * 40))]

    def feather(self, root, ang, length, width, colour, shape=ROUND, off=0.0, thick=0.017, bow=0.08, tilt=9.0, glow=None, nick=1.0):
        """One feather: ang degrees out from straight down; colour(along, across, face) gives its points' colours."""
        a = math.radians(ang); d, s = np.array([math.sin(a), -math.cos(a)]), np.array([math.cos(a), math.sin(a)])
        t = np.array([q[0] for q in shape])
        L = [np.array(root) + d * length * f + s * length * bow * (f - f * f * 1.35) for f in t]
        shp, f, g, side = vane([self.at(*p, off) for p in L], np.array([q[1] for q in shape]) * width / 2 * self.g, np.array([q[2] for q in shape]) * width / 2 * self.g, self.n, thick, tilt)
        self.b.add(f"quill{self.count}", shp, None, "wing{s}", tint=colour(f, g, side), fuse=False, mirror=True, glow=glow)
        self.count += 1

    def quills(self, colour, shape=ROUND, long=0.57, width=0.073, far=40.0, near=-4.0, primaries=9, secondaries=7, **kw):
        """The long feathers: from the shoulder out along the arm, and the fan of the hand from the wrist."""
        for i in range(secondaries):
            t = i / secondaries
            r = self.on(0.06 + 0.92 * t)
            self.feather(r + (0, -0.015), near + 6 * t, long * (0.5 + 0.33 * t ** 1.2), width, colour, shape, off=-0.006 + 0.001 * i, **kw)
        for i in range(primaries):
            t = i / (primaries - 1)
            r = self.on(1.0) + np.array([0.004 + 0.034 * t, -0.012 - 0.005 * t])
            self.feather(r, near + 8 + (far - near - 8) * t ** 1.15, long * (0.86 + 0.16 * math.sin(math.pi * (0.12 + 0.72 * t))), width * (1 - 0.1 * t), colour, shape, off=0.001 + 0.0015 * i, **kw)

    def coverts(self, reach, width, colour, count, off, shape=ROUND, far=27.0, near=-6.0, drop=0.0, tilt=9.0, faces=(1, -1), **kw):
        """A row of short feathers over the roots of the long ones, on both faces of the wing; reach: (at the shoulder, at the hand)."""
        for sg in faces:
            for i in range(count):
                t = i / (count - 1); q = min(t / 0.78, 1.0)
                r = self.on(0.02 + q * 0.98) + np.array([0.034, -0.004]) * max(t - 0.78, 0) / 0.22 + (0, -drop)
                self.feather(r, near + (far - near) * t ** 1.5, reach[0] + (reach[1] - reach[0]) * t, width, lambda f, g, s, sg=sg: colour(f, g, np.full_like(s, sg)), shape, off=(off + 0.001 * (i % 2)) * sg, tilt=tilt, **kw)

    def arm(self, colour, radii=(0.062, 0.05, 0.04, 0.036, 0.034, 0.022), names=("arm",)):
        self.b.add(names[0], tube([self.at(*p) for p in self.ARM], [r * self.g for r in radii]), colour, "wing{s}", mirror=True)


def cast(tree, a, z, y0=0.0):
    """The body's surface a degrees round from the front toward +X at a height: its place and its outward normal."""
    d = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0])
    h = tree.ray_cast(Vector(np.array([0, y0, z]) + d * 0.6), Vector(-d))
    return (None, None) if h[0] is None else (np.array(h[0]), np.array(h[1]))


def coat(b, tree, name, rows, colour, bone, flick=0.16):
    """Rows of feather points lying down the body, each over the next: a row is (height, the axis's y there, from and to
    in degrees round from the front, how many, length, width); colour(degrees, height, row, place in it)."""
    n = 0
    for r, (z, y0, a0, a1, count, L, w) in enumerate(rows):
        for i in range(count):
            a = a0 + (a1 - a0) * (i + 0.5 * (r % 2)) / max(count - 0.5, 1)
            wob = 0.012 * math.sin(i * 2.3 + r * 1.7)
            p, nr = cast(tree, a, z + wob, y0)
            if p is None:
                continue
            d = np.array([0, 0, -1.0]) - nr * -nr[2]; d = unit(*d)
            b.add(f"{name}{n}", lock(p - d * L * 0.22 + nr * 0.004, d + nr * 0.09, L * (1 + 0.1 * math.sin(i * 1.9 + r)), w, 0.024, up=nr, flick=flick), colour(a, z, r, i), bone, fuse=False)
            n += 1


def beak(b, H, tint, lower, size=1.0):
    """The hooked beak: tint(t) colours it from its root to its point; the lower half shows a sliver under it."""
    P = [H + np.array(p) * size for p in ((0, -0.066, -0.006), (0, -0.115, 0.0), (0, -0.16, -0.018), (0, -0.186, -0.055), (0, -0.184, -0.09))]
    V, F = tube(P, np.array([0.042, 0.036, 0.0255, 0.0125, 0.002]) * size, seg=16, per=5)
    V = V * (0.86, 1, 1)
    L = spline(P, per=8); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1)
    b.add("beak", outward((V, F)), None, "head", tint=tint(j / (len(L) - 1)), fuse=False, surface="shell")
    V, F = tube([H + np.array(p) * size for p in ((0, -0.06, -0.034), (0, -0.108, -0.04), (0, -0.146, -0.052))], np.array([0.028, 0.02, 0.006]) * size, seg=12, per=4)
    b.add("lowbeak", outward((V * (0.86, 1, 1), F)), lower, "head", fuse=False, surface="shell")


def legs(b, coatc, legc, clawc, hip=(0.064, 0.05, 0.53), knee=(0.074, 0.105, 0.365), foot=(0.088, 0.03, 0.232), r=0.0225, toes=0.082, thigh=0.072, cuff=7):
    """A feathered thigh ending in a ragged cuff, a short bare shank, a foot that hangs with its toes let down."""
    hip, knee, foot = (np.array(p, float) for p in (hip, knee, foot))
    b.add("thigh", ell(hip, (thigh, thigh * 1.25, thigh * 1.5)), coatc[0], "leg{s}", mirror=True)
    b.add("ham", tube([hip + (0, 0, 0.0), (hip + knee) / 2 + (0.002, 0.006, 0), knee], [thigh * 0.95, thigh * 0.78, thigh * 0.5]), coatc[0], "leg{s}", mirror=True)
    for i in range(cuff):
        a = 2 * math.pi * i / cuff + 0.3; o = np.array([math.sin(a), -math.cos(a), 0])
        b.add(f"cuff{i}", lock(knee + o * thigh * 0.4 + (0, 0, 0.03), (o[0] * 0.3, o[1] * 0.3 - 0.1, -1), 0.082, 0.042, 0.024, up=o), coatc[i % len(coatc)], "leg{s}", fuse=False, mirror=True)
    b.add("shank", outward(tube([knee, (knee + foot) / 2 + (0, 0.008, 0), foot + (0, 0, 0.006)], [r * 1.15, r, r * 1.02], seg=12, per=4)), legc, "leg{s}", fuse=False, mirror=True, surface="scales")
    for i, a in enumerate((-32, 0, 32, 180)):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); L = toes * (0.62 if a == 180 else 1.0)
        P = [foot, foot + d * L * 0.42 + (0, 0, 0.002), foot + d * L * 0.8 - (0, 0, L * 0.2), foot + d * L * 0.96 - (0, 0, L * 0.42)]
        b.add(f"toe{i}", outward(tube(P, [r * 0.98, r * 0.86, r * 0.74, r * 0.6], seg=10, per=3)), legc, "leg{s}", fuse=False, mirror=True, surface="scales")
        b.add(f"claw{i}", outward(tube([P[3] + (0, 0, 0.004), P[3] + d * L * 0.1 - (0, 0, L * 0.18), P[3] + d * L * 0.04 - (0, 0, L * 0.4)], [r * 0.6, r * 0.46, 0.002], seg=8, per=3)), clawc, "leg{s}", fuse=False, mirror=True, surface="shell")


ALMOND = [(-1.0, -0.78), (-0.55, -0.12), (0.0, 0.34), (0.55, 0.66), (1.0, 0.8), (0.94, 0.12), (0.5, -0.52), (-0.05, -0.86), (-0.6, -0.96)]


def lens(b, p, n, side, half, glow, lift=0.0085):
    """A thin loose glass laid over an open eye that gives its own light (a patch cannot)."""
    P, F, _ = b.k.surfaces[b.k.name]; tree = BVHTree.FromPolygons(P.tolist(), F)
    n = unit(*n); x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x)
    ring = [(0.0, 0.0)] + [(q * u * side, q * v) for q in (0.5, 0.92) for u, v in ALMOND]
    m = len(ALMOND); top = []
    for u, v in ring:
        h = tree.ray_cast(Vector(p + n * 0.3 + x * u * half[0] + y * v * half[1]), Vector(-n))
        top.append(np.array(h[0]) + n * lift if h[0] is not None else p + x * u * half[0] + y * v * half[1])
    V = np.array(top + [q - n * 0.006 for q in top]); N = len(top); F = []
    for i in range(m):
        j = (i + 1) % m
        F += [[0, 1 + i, 1 + j], [1 + i, 1 + m + i, 1 + m + j, 1 + j], [N, N + 1 + j, N + 1 + i], [N + 1 + i, N + 1 + j, N + 1 + m + j, N + 1 + m + i], [1 + m + i, N + 1 + m + i, N + 1 + m + j, 1 + m + j]]
    b.k.add(f"lens{side}", outward((V, F)), glow, "head", fuse=False, glow=glow)


def eyes(b, H, HR, look, lid, rim, line=None, de=(0.62, -0.77, 0.1), half=(0.037, 0.0285), shut=1.0, glow=None):
    """The three birds' eye: an almond that rises from the beak outward, dark-rimmed, under the brow; call it once the
    body is built. line: the colour of a closed eye's stroke, the rim's unless told; glow: the open eye gives light."""
    k = b.k; n = unit(*de); p = b.out(on_ell(H, HR, n)[0])
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0024), n * (s, 1, 1)) for s in (1, -1)]
    h = (half[0] * b.s, half[1] * b.s)
    def lay(state):
        lay_eyes(k, state, E, h, ALMOND, look, lid, rim if state in ("Open", "Fierce") else line or rim, rimwide=1.3, shut=shut, line=0.2, rings=24, segs=72)
        if glow and state == "Open":
            for s, (p, n) in zip((1, -1), E):
                lens(b, p, n, s, h, glow)
    k.eye_states(lay)


def brow(b, H, HR, colour, tip=0.02):
    """The pointed feather that stands over each eye from the beak's root out past the cheek."""
    P = [H + np.array(p) for p in ((0.022, -0.088, 0.008), (0.047, -0.079, 0.032), (0.074, -0.05, 0.05), (0.094, -0.008, 0.066), (0.106, 0.03 + tip * 0.3, 0.072 + tip))]
    V, F = tube(P, [0.011, 0.0185, 0.0205, 0.0145, 0.002], seg=10, per=4)
    b.add("brow", outward((V, F)), colour, "head", fuse=False, mirror=True)


# ==== Glacirune ==============================================================================================================
MINT, MINT2, BLUE, PALE, WHITE = "#84D3D3", "#A2E2DE", "#7FB4D4", "#C2E9EF", "#E4F6F9"
SLATE, SLATE2, RIME = "#6E8198", "#53657E", "#C4E6F0"
LEG, CLAW, INK, IRIS = "#3E6590", "#BFE2EC", "#24446A", "#4FA8D8"
ICE = ("#8CCBE6", "#5E9FD0", "#C9ECF6", "#76B6DC")
VIOLET, INDIGO, TEAL, GREEN = "#69419B", "#34406F", "#2F8C97", "#57F29C"

H, HR = np.array([0, -0.1, 1.115]), np.array([0.081, 0.095, 0.081])
NAPE, BIG = H + (0, 0.03, -0.045), 1.05                       # the head is grown from the top of the neck


def add_body(b):
    b.add("breast", ell((0, -0.035, 0.75), (0.108, 0.11, 0.135), rot=(-10, 0, 0)), PALE, "body")
    b.add("trunk", ell((0, 0.025, 0.645), (0.103, 0.115, 0.15), rot=(-24, 0, 0)), MINT, "body")
    b.add("rump", ell((0, 0.09, 0.56), (0.08, 0.085, 0.085)), MINT, "tail")
    b.add("neck", tube([(0, -0.02, 0.8), (0, -0.004, 0.885), (0, -0.016, 0.965), (0, -0.052, 1.045), H + (0, 0.02, 0.0)], [0.088, 0.061, 0.05, 0.049, 0.06]), MINT2, "head")
    b.add("head", ell(H, HR), MINT, "head")
    b.add("cheek", ell(H + (0.036, -0.03, -0.028), (0.046, 0.058, 0.046)), MINT2, "head", mirror=True)
    b.paint(lambda P: 0.7 * smoothstep(0.02, 0.1, P[:, 1]) * (P[:, 2] > 0.6), MINT, on=["neck", "breast"])
    b.paint(lambda P: 0.8 * inside(P[:, 1] - 0.04, 0.05) * inside(np.abs(P[:, 2] - 0.6) - 0.05, 0.05), BLUE, on=["trunk"])
    # the shade the eye lies in, drawn back from the beak
    shrunk = lambda P: NAPE + (P - NAPE) / BIG
    b.paint(lambda P: (lambda P: 0.75 * inside(np.hypot((P[:, 1] - H[1] + 0.055) / 0.055, (P[:, 2] - H[2] - 0.004 + 0.3 * (P[:, 1] - H[1] + 0.05)) / 0.03) - 1, 0.25) * (np.abs(P[:, 0]) > 0.02))(shrunk(P)), "#7DB9D8", on=["head", "cheek"])


def add_coat(b, tree):
    front = lambda a, z, r, i: (WHITE, "#CFE9F2")[(i + r) % 2] if abs(a) < 62 and z < 0.87 else (PALE, "#A9DCE6")[(i + r) % 2] if z < 0.87 else (MINT2, "#8FD9DA")[(i + r) % 2]
    coat(b, tree, "bib", [(0.725, 0, -70, 70, 6, 0.14, 0.07), (0.785, 0, -85, 85, 8, 0.135, 0.066), (0.84, 0, -95, 95, 8, 0.12, 0.058)], front, "body")
    coat(b, tree, "throat", [(0.9, -0.01, -110, 110, 6, 0.11, 0.054)], front, "head", flick=0.1)
    coat(b, tree, "back", [(0.62, 0.05, 125, 235, 5, 0.14, 0.074), (0.7, 0.03, 115, 245, 6, 0.14, 0.074), (0.78, 0.0, 115, 245, 6, 0.13, 0.066), (0.85, -0.01, 120, 240, 5, 0.11, 0.056)], lambda a, z, r, i: ("#6FBFCB", "#98DFDC", MINT)[(i + 2 * r) % 3], "body", flick=0.2)
    coat(b, tree, "nape", [(0.925, -0.01, 130, 230, 4, 0.12, 0.052)], lambda a, z, r, i: ("#7CC9D1", "#98DFDC")[(i + r) % 2], "head", flick=0.2)
    # the shock of points behind the head, standing off it
    for i, (x, y, z, d, L, w) in enumerate(((0.03, 0.07, 0.045, (0.25, 1, 0.35), 0.1, 0.044), (-0.03, 0.07, 0.04, (-0.25, 1, 0.3), 0.1, 0.044), (0.055, 0.055, 0.005, (0.55, 1, 0.05), 0.105, 0.044), (-0.055, 0.055, 0.0, (-0.55, 1, 0.05), 0.105, 0.044),
                                            (0.0, 0.085, 0.0, (0.05, 1, -0.1), 0.11, 0.046), (0.045, 0.06, -0.045, (0.45, 1, -0.45), 0.1, 0.042), (-0.045, 0.06, -0.045, (-0.45, 1, -0.45), 0.1, 0.042), (0.0, 0.075, -0.055, (0, 1, -0.6), 0.1, 0.044))):
        b.add(f"shock{i}", lock(H + (x, y, z), d, L, w, 0.024, up=(0, 0.2, 1), flick=0.14), (MINT, "#8CCBD9")[i % 2], "head", fuse=False)
    for i, (y, z, d, L) in enumerate(((-0.012, 0.012, (0.62, 1, 0.22), 0.082), (-0.02, -0.018, (0.62, 1, -0.1), 0.088), (-0.03, -0.046, (0.5, 1, -0.45), 0.078))):
        b.add(f"cheekpt{i}", lock(H + (0.07 - 0.008 * i, y, z), d, L, 0.034, 0.02, up=(1, 0, 0.3), flick=0.12), WHITE if i else PALE, "head", fuse=False, mirror=True)


def cluster(b, name, o, items, bone, size=1.0, mirror=True):
    """Crystals grown from one place: (direction, length, half width, colour)."""
    for i, (off, d, L, w, c) in enumerate(items):
        shard(b, f"{name}{i}", np.array(o) + np.array(off) * size, d, (0.5, -0.85, 0.2), L * size, w * size, w * size * 0.8, ICE[c], bone, mirror=mirror)


def add_wings(b):
    w = Wing(b, (0.098, 0.0, 0.8))
    w.arm("#D6EEF4")
    for i, (t, L) in enumerate(((0.3, 0.09), (0.5, 0.1), (0.68, 0.1), (0.86, 0.09))):       # down along the arm's upper edge
        for sg in (1, -1):
            q = w.at(*w.on(t)) + np.array([0, 0, 0.03]) + w.n * 0.024 * sg
            b.add(f"armtuft{i}{sg}", lock(q, w.EX * -0.25 + np.array([0, 0, -1]) + w.n * 0.2 * sg, L, 0.056, 0.022, up=w.n * sg), (WHITE, "#BFE1ED")[i % 2], "wing{s}", fuse=False, mirror=True)
    def long(f, g, s):
        C = ramp(f, [(0, "#7CC6D2"), (0.35, "#8FD8D8"), (0.62, "#A9DDE9"), (0.82, "#CDEFF5"), (1, "#F0FCFD")])
        C *= (1 - 0.16 * (g > 0.5) * (f < 0.9) - 0.1 * (g == 0) * (f < 0.8))[:, None]
        return C
    def mid(f, g, s):
        return ramp(f, [(0, "#6FA8CB"), (0.45, "#83CFD3"), (0.8, "#A4E3DF"), (1, "#D6F5F4")]) * (1 - 0.14 * (g > 0.5))[:, None]
    def small(f, g, s):
        return ramp(f, [(0, "#CFEDF3"), (0.6, "#C4E8EF"), (1, "#EDFAFB")]) * (1 - 0.1 * (g > 0.5))[:, None]
    w.quills(long)
    w.coverts((0.17, 0.32), 0.07, mid, 11, 0.012)
    w.coverts((0.095, 0.17), 0.066, small, 10, 0.021, thick=0.02)
    o = w.at(0.27, 0.215)
    e, z = w.EX, w.EZ
    cluster(b, "ice", o, [((0, 0, -0.01), e * 0.12 + z, 0.17, 0.034, 0), (e * 0.012, e * 0.62 + z, 0.15, 0.029, 1), (-e * 0.012, -e * 0.34 + z, 0.115, 0.026, 3), (e * 0.02, e * 1.0 + z * 0.35, 0.115, 0.024, 2),
                           ((0.0, 0.02, 0.0), -e * 0.2 + z + np.array([0, 0.5, 0]), 0.1, 0.024, 1), ((0.01, -0.02, -0.005), e * 0.35 + z * 0.8 + w.n * 0.7, 0.09, 0.022, 2)], "wing{s}")
    cluster(b, "backice", (0.055, 0.075, 0.82), [((0, 0, 0), (0.45, 0.55, 1), 0.105, 0.023, 1), ((0.012, 0.01, -0.01), (0.9, 0.75, 0.6), 0.08, 0.02, 2), ((-0.01, 0.0, 0), (0.1, 0.55, 1), 0.075, 0.019, 0)], "body")


def add_crest(b):
    """Three long blades of clear ice, each sinking, swelling and flicking up at its point."""
    face = (0.5, -0.82, 0.25)
    for i, (P, wd) in enumerate((([(-0.012, -0.03, 0.062), (-0.036, 0.02, 0.105), (-0.066, 0.085, 0.148), (-0.074, 0.132, 0.21), (-0.052, 0.155, 0.275)], 0.031),
                                 ([(0.012, -0.03, 0.066), (0.04, 0.03, 0.116), (0.098, 0.115, 0.148), (0.168, 0.19, 0.2), (0.198, 0.228, 0.295)], 0.037),
                                 ([(0.034, -0.015, 0.05), (0.082, 0.05, 0.078), (0.165, 0.13, 0.078), (0.245, 0.2, 0.1), (0.298, 0.235, 0.158)], 0.034))):
        L = spline([H + np.array(p) for p in P], n=21); t = np.linspace(0, 1, 21)
        w = wd * np.interp(t, [0, 0.12, 0.35, 0.62, 0.82, 0.94, 1], [0.42, 0.5, 0.78, 1, 0.8, 0.36, 0.02])
        right = w.copy(); right[14] *= 0.62; right[17] *= 0.55                          # torn along one edge
        shp, f, g, s = vane(L, w, right, face, 0.026)
        C = ramp(f, [(0, "#5E9FCE"), (0.3, "#8AC6E2"), (0.6, "#A9DBEC"), (0.85, "#D4F1F7"), (1, "#F2FCFE")])
        C *= (1 - 0.2 * (g > 0.5) - 0.0 * s)[:, None]
        C[np.abs(f - 0.55 - 0.05 * g) < 0.027] = srgb("#EAF9FD")                        # one glint, aslant
        b.add(f"crest{i}", shp, None, "head", tint=C, fuse=False, surface="shell")


# the veil hangs in a plane that both of the game's cameras see broad: out to the right and back, and up
RIGHT, TOWARD = unit(0.85, 0.52, 0), unit(0.52, -0.85, 0)
# its edge, from the rump round its lobes and the hooked corner, and the folds that run down it, the first and the last along
# its own two sides: places on the drawing, across and down
EDGE = [(40, 118), (80, 138), (130, 162), (190, 181), (250, 190), (320, 188), (380, 168), (440, 135), (500, 97), (560, 65), (620, 50), (672, 56), (716, 86), (748, 136), (790, 180), (807, 232), (797, 284),
        (836, 326), (860, 382), (860, 434), (840, 476), (802, 510), (767, 535), (749, 564), (752, 590), (772, 601), (791, 591), (804, 566),
        (806, 606), (780, 641), (740, 657), (700, 657), (656, 640), (620, 606), (580, 601), (546, 614), (530, 648), (500, 672), (450, 682), (396, 670), (350, 640), (320, 612), (290, 606), (250, 610),
        (218, 590), (196, 548), (186, 500), (160, 470), (146, 425), (134, 370), (118, 310), (96, 250), (68, 200)]
FOLDS = ([(40, 118), (130, 162), (250, 190), (380, 168), (500, 97), (620, 50), (716, 86)],
         [(52, 140), (130, 180), (210, 212), (310, 238), (390, 235), (470, 195), (560, 142), (640, 124), (720, 150), (775, 215), (797, 284)],
         [(56, 155), (170, 205), (260, 282), (350, 315), (430, 322), (540, 305), (650, 288), (740, 304), (800, 360), (830, 440), (802, 510)],
         [(60, 170), (150, 220), (230, 295), (290, 385), (380, 440), (460, 432), (560, 425), (616, 490), (610, 560), (620, 606)],
         [(63, 185), (140, 240), (200, 330), (235, 430), (262, 530), (320, 612)],
         [(68, 200), (118, 310), (146, 425), (186, 500)])
STARS = ((150, 230, 6), (300, 208, 6), (330, 262, 8), (455, 150, 7), (598, 98, 8), (690, 180, 6), (590, 205, 9), (760, 250, 6), (470, 270, 6), (690, 330, 8), (790, 400, 6), (735, 480, 9), (815, 465, 6),
         (690, 610, 7), (560, 360, 6), (400, 380, 7), (180, 330, 6), (220, 480, 8), (240, 570, 6), (310, 460, 6), (490, 520, 9), (420, 575, 6), (470, 640, 7), (555, 560, 6))


def laid(Q):
    """The drawing's places set in the veil's plane, out and up: its length as drawn, its breadth drawn in by a fifth, and
    turned down so that it trails."""
    d = np.atleast_2d(np.asarray(Q, float)) - (54, 158); a, c = d @ (0.912, 0.412), d @ (0.412, -0.912)
    ex, ez = np.array([0.842, -0.54]), np.array([0.54, 0.842])
    return np.array([0.016, 0.58]) + a[:, None] * 0.00084 * ex + c[:, None] * 0.00066 * ez


def far_from(P, L, side=False):
    """How far each of P lies from the line L; and, with side, whether it is on the line's right as it runs."""
    a, s = L[:-1], L[1:] - L[:-1]; d = P[:, None] - a[None]
    t = np.clip((d * s).sum(-1) / np.maximum((s * s).sum(-1), 1e-12), 0, 1); D = np.sqrt(((d - t[..., None] * s) ** 2).sum(-1)); i = D.argmin(1); r = np.arange(len(P))
    return (D[r, i], s[i, 0] * d[r, i, 1] - s[i, 1] * d[r, i, 0] < 0) if side else D[r, i]


def veil_fields(P):
    """For places in the plane: how far out from the rump they lie (0..1), and where between the folds (0 the top side, 5 the
    under one; a whole number on a fold)."""
    D, R = (np.stack(x, 1) for x in zip(*(far_from(P, spline([(*q, 0) for q in laid(L)], per=10)[:, :2], True) for L in FOLDS)))
    j = D.argmin(1); r = np.arange(len(P)); under = R[r, j]; o = np.clip(np.where(under, j + 1, j - 1), 0, len(FOLDS) - 1)
    g = j + (o - j) * D[r, j] / np.maximum(D[r, j] + D[r, o], 1e-9)
    return np.clip(np.hypot(*(P - laid([(54, 158)])).T) / 0.72, 0, 1), np.where(D[r, j] < 1e-3, j, g)


def veil_place(P):
    """Those places in the air: the veil springs back from the rump, rides one slow wave, and swells between its folds."""
    q, g = veil_fields(P); s = g % 1.0; way = np.clip(P[:, 0] + 0.03, 0, 1)
    deep = (np.sin(np.pi * s ** 0.8) - 0.55) * 0.05 * smoothstep(0.05, 0.6, q) - 0.045 * np.sin(5.2 * q - 0.4) * smoothstep(0.05, 0.5, q)
    return np.array([0, 0.11, 0]) + RIGHT * P[:, :1] + np.array([0, 0.1, 0]) * (1 - np.exp(-way / 0.1))[:, None] + np.array([0, 0, 1.0]) * P[:, 1:] + TOWARD * deep[:, None]


def veil_colour(P):
    q, g = veil_fields(P); s = g % 1.0; mix = lambda a, c, t: a + (c - a) * t[:, None]
    n1, n2 = 0.5 + 0.5 * np.sin(13 * q + 2.9 * g + 0.4), 0.5 + 0.5 * np.sin(9 * q - 2.1 * g + 5.2)         # violet, and teal, in long clouds
    C = mix(np.broadcast_to(srgb(INDIGO), (len(P), 3)), srgb(VIOLET), smoothstep(0.25, 0.65, n1))
    C = mix(C, srgb(TEAL), 0.6 * smoothstep(0.5, 0.95, n2))
    C = C * (1 + 0.22 * np.sin(np.pi * s) - 0.38 * smoothstep(0.08, 0.4, q) * np.exp(-s / 0.13))[:, None]                              # each swell lit, and dark under the fold over it
    # a band of light along each fold: ended sharp by the fold, let out in rays above it
    light = np.zeros(len(P))
    for j, hi, ph in ((1, 1.08, 0.0), (2, 1.05, 1.9), (3, 1.05, 3.4), (4, 1.05, 5.1)):
        d = g - j; w = 0.14 + 0.21 * (0.5 + 0.5 * np.sin(21 * q + ph)) ** 2
        light = np.maximum(light, np.where(d < 0, np.exp(-(d / w) ** 2), 0) * smoothstep(0.1, 0.3, q) * smoothstep(hi, hi - 0.25, q) * (1.1 + 0.25 * np.sin(9 * q + ph)))
    return np.clip(mix(C, srgb(GREEN), np.clip(light, 0, 1) * 0.95), 0, 1)


def apart(E, gap):
    """The places of a line about a gap apart, from its first."""
    keep = [0]
    for i in range(1, len(E)):
        if np.hypot(*(E[i] - E[keep[-1]])) > gap * 0.8:
            keep.append(i)
    return E[keep]


def add_veil(b):
    """The veil of aurora: the drawn edge filled with points, a row just within it and one down each fold, so that both are
    clean lines; set in the air, and given a thickness."""
    gap = 0.0072; E = apart(spline([(*q, 0) for q in laid(EDGE)], closed=True, per=14)[:, :2], gap)
    if np.hypot(*(E[-1] - E[0])) < gap * 0.5:
        E = E[:-1]
    n = len(E); A, B = E, np.roll(E, -1, 0)
    if (A[:, 0] * B[:, 1] - B[:, 0] * A[:, 1]).sum() < 0:
        E = E[::-1]; A, B = E, np.roll(E, -1, 0)
    ring = np.vstack([E, E[:1]]); way = np.roll(E, -1, 0) - np.roll(E, 1, 0); way /= np.linalg.norm(way, axis=1, keepdims=True)
    I = E + np.stack([-way[:, 1], way[:, 0]], 1) * gap * 0.8; rows = [E, I[far_from(I, ring) > gap * 0.7]]; ties = []
    for L in FOLDS[1:-1]:
        L = apart(spline([(*q, 0) for q in laid(L)], per=14)[:, :2], gap); way = np.gradient(L, axis=0); way /= np.linalg.norm(way, axis=1, keepdims=True)
        for M in (L, L + np.stack([-way[:, 1], way[:, 0]], 1) * gap * 0.7):                                   # and a row close over the fold
            at = sum(map(len, rows)); ok = (far_from(M, ring) > gap * 1.5) & (np.hypot(*(M[:, None] - np.vstack(rows)[None]).transpose(2, 0, 1)).min(1) > gap * 0.6)
            num = at + np.cumsum(ok) - 1; ties += [(int(num[i]), int(num[i + 1])) for i in range(len(M) - 1) if ok[i] and ok[i + 1]]; rows.append(M[ok])
    lo, hi = E.min(0), E.max(0); I, J = np.meshgrid(np.arange(int((hi[0] - lo[0]) / gap) + 2), np.arange(int((hi[1] - lo[1]) / (gap * 0.866)) + 2), indexing="ij")
    G = np.stack([lo[0] + (I + 0.5 * (J % 2)) * gap, lo[1] + J * gap * 0.866], -1).reshape(-1, 2)
    over = (A[None, :, 1] > G[:, None, 1]) != (B[None, :, 1] > G[:, None, 1]); dy = np.where(B[:, 1] == A[:, 1], 1e-12, B[:, 1] - A[:, 1])
    within = (over & (G[:, None, 0] < A[None, :, 0] + (G[:, None, 1] - A[None, :, 1]) / dy[None] * (B[:, 0] - A[:, 0])[None])).sum(1) % 2 == 1
    G = G[within & (far_from(G, ring) > gap * 1.4)]; near = np.vstack(rows[2:])
    G = G[np.hypot(*(G[:, None] - near[None]).transpose(2, 0, 1)).min(1) > gap * 0.62]
    P = np.vstack(rows + [G]); V, _, F = delaunay_2d_cdt([Vector(p) for p in P], ties, [list(range(n))], 1, 1e-6)[:3]
    P = np.array([v[:] for v in V]); F = [list(f) for f in F]; m = len(P)
    W = veil_place(P); T = np.array(F); N = np.zeros_like(W); f = np.cross(W[T[:, 1]] - W[T[:, 0]], W[T[:, 2]] - W[T[:, 0]])
    for i in range(3):
        np.add.at(N, T[:, i], f)
    N /= np.linalg.norm(N, axis=1, keepdims=True); C = veil_colour(P)
    C[:n] = C[:n] * 0.6 + srgb("#8FE9CF") * 0.4                                                              # its edge drawn in light
    F = F + [[m + q for q in t[::-1]] for t in F] + [[(i + 1) % n, i, m + i, m + (i + 1) % n] for i in range(n)]
    b.add("veil", outward((np.vstack([W + N * 0.0055, W - N * 0.0055]), F)), None, "tail", tint=np.vstack([C, C]), fuse=False, glow=(0.03, 0.14, 0.46))
    # some stars in it, on both its faces
    Q = laid([q[:2] for q in STARS]); O = veil_place(Q); X, Z = veil_place(Q + (0.004, 0)) - O, veil_place(Q + (0, 0.004)) - O
    for i, (_, _, r) in enumerate(STARS):
        p, x, z = O[i], unit(*X[i]), unit(*Z[i]); q, r = unit(*np.cross(x, z)) * 0.0125, r * 0.00095
        b.add(f"star{i}", hull([p + q, p - q, p + x * r, p - x * r, p + z * r * 1.35, p - z * r * 1.35], merge=0), "#EFFFFB", "tail", fuse=False, glow="#EFFFFB")


def add_tail(b):
    # pale feathers fall over the veil's root
    for i, (x, d, L, w) in enumerate(((0.0, (0.1, 0.62, -1), 0.24, 0.056), (0.035, (0.5, 0.66, -0.9), 0.27, 0.054), (-0.035, (-0.22, 0.55, -1), 0.22, 0.054), (0.055, (0.95, 0.72, -0.62), 0.29, 0.05), (-0.055, (-0.45, 0.42, -1), 0.18, 0.05), (0.03, (0.75, 0.75, -0.25), 0.24, 0.046))):
        d = unit(*d); o = np.array([x, 0.125, 0.585 - 0.03 * (i % 2)])
        t = np.array([q[0] for q in ROUND])
        P = [o + d * L * f - np.array([0, 0, 0.1]) * L * f * f for f in t]
        shp, f, g, s = vane(P, np.array([q[1] for q in ROUND]) * w / 2, np.array([q[2] for q in ROUND]) * w / 2, (0.35, 0.85, 0.45), 0.016)
        b.add(f"tailquill{i}", shp, None, "tail", tint=ramp(f, [(0, "#7CC6D2"), (0.5, "#9EDDE4"), (1, "#EAFAFC")]) * (1 - 0.14 * (g > 0.5))[:, None], fuse=False)
    # and three streamers of ice, thin at the root, broad before their curled points
    for i, (P, wd) in enumerate((([(0.04, 0.15, 0.575), (0.16, 0.28, 0.555), (0.29, 0.36, 0.57), (0.4, 0.42, 0.615), (0.485, 0.47, 0.61), (0.5, 0.475, 0.575)], 0.022),
                                 ([(0.02, 0.14, 0.55), (0.045, 0.2, 0.43), (0.115, 0.215, 0.33), (0.165, 0.2, 0.24), (0.23, 0.235, 0.17), (0.27, 0.25, 0.18)], 0.017),
                                 ([(-0.03, 0.13, 0.55), (-0.075, 0.185, 0.42), (-0.095, 0.2, 0.31), (-0.075, 0.185, 0.225), (-0.105, 0.17, 0.165), (-0.14, 0.16, 0.17)], 0.02))):
        L = spline(P, n=25); t = np.linspace(0, 1, 25)
        w = wd * np.interp(t, [0, 0.2, 0.5, 0.78, 0.94, 1], [0.62, 0.6, 0.72, 1, 0.45, 0.03])
        shp, f, g, s = vane(L, w, w, (0.5, -0.84, 0.2), 0.016)
        b.add(f"streamer{i}", shp, None, "tail", tint=ramp(f, [(0, "#8FD4DC"), (0.5, "#8CC8E4"), (0.8, "#A9DDF0"), (1, "#E8FAFD")]) * (1 - 0.16 * (g > 0.5))[:, None], fuse=False, surface="shell")


def look(u, v):
    """Ice blue, a slit of a pupil, a glint."""
    r = np.hypot((u + 0.05) / 0.9, (v + 0.1) / 0.85)
    C = ramp(np.clip(r, 0, 1), [(0, "#7FD0F2"), (0.45, IRIS), (0.8, "#E9F8FC"), (1, "#F6FDFF")])
    C[np.hypot((u + 0.05) / 0.17, (v + 0.08) / 0.5) < 1] = srgb("#142A44")
    C[np.hypot((u + 0.26) / 0.13, (v - 0.14) / 0.17) < 1] = (1, 1, 1)
    return C


def glacirune(src, out):
    k = Kit(src, coat="fur")
    b = Bird(k)
    add_body(b)
    legs(b, (MINT, MINT2, "#8CCBD9"), LEG, CLAW, hip=(0.062, 0.045, 0.53), knee=(0.074, 0.096, 0.392), foot=(0.09, 0.03, 0.166), r=0.0215, toes=0.088, thigh=0.071)
    add_coat(b, b.skin(0.0085))
    add_wings(b)
    add_crest(b)
    beak(b, H + (0, -0.05, -0.006), lambda t: ramp(t, [(0, SLATE), (0.5, SLATE2), (0.7, "#6E8CA8"), (0.86, RIME), (1, "#E6F6FA")]), SLATE2, size=0.67)
    brow(b, H, HR, MINT2)
    add_veil(b)
    add_tail(b)
    grown = b.grow(NAPE, BIG, keep=("neck", "throat", "nape"))
    b.build(band=0.008, wband=0.05)
    eyes(b, grown(H), HR * BIG, look, "#7DB9D8", INK, half=(0.042, 0.031))
    k.export(out)


if __name__ == "__main__":
    glacirune(*args())
