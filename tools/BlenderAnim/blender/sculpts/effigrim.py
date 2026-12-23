# Effigrim (No. 2354 of our own, grown from Banette) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/effigrim.py -- <the export's Effigrim.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2354-Effigrim.jpg): Banette's grudge grown to the size of a child: a
# hunched rag doll sewn of other dolls' cloth, charcoal, mauve, plum, wine and navy; a great round head in two halves,
# a brass button for one eye and a light burning in the socket of the other, the zipper of its mouth now steel; a second
# zipper hanging open down its breast with yellow light behind it; long torn ribbons of cloth streaming from the back of
# its head; limp grey hands, trousers let down over odd shoes, and the stuffing showing at its tears.
# The drawing is turned round here, so that the game's front camera, which sees the +X front, has the button near it.
# The joints: body (0, 0, 0.35), arms (+-0.067, 0, 0.362), head (0, -0.009, 0.412), legs (+-0.047, 0, 0.175): lower than
# the drawing's, so its legs are a quarter shorter here and its head a quarter larger; the ribbons are shared between
# head and body.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, ribbon, hull, lathe, lumpy, srgb, inside, unit, spline, outward, axes, eye_look, polygon, sibling, args

gl, ca = sibling("glacirune"), sibling("carillone")
Bird, steady, stroke, drop, share = gl.Bird, gl.steady, ca.stroke, ca.drop, ca.share
cutout, caster = sibling("totemsight").cutout, sibling("cerberhound").caster

CHAR, MAUVE, PURPLE, WINE, NAVY, PLUM = "#4A4E5A", "#806C88", "#5C5090", "#7E3850", "#40467A", "#5C4E62"
MAGENTA, TAUPE, TAUPE2, SMOKE = "#824476", "#8F8488", "#A89EA2", "#565260"
THREAD, INK, STEEL, STEELDK, BRASS, BRASSDK, STUFF = "#B4ACAE", "#1E1C26", "#C8CCD4", "#7C8290", "#D8B65C", "#7E6428", "#D8D0B2"
LIGHT, LIGHT2, EMBER = "#F2EE4A", "#FBFAB4", "#8C8A1C"

H, HR = np.array([0.0, -0.056, 0.594]), np.array([0.097, 0.092, 0.106])


def cloth_head(V):
    """A stuffed bag: fuller above, a little lumpy on its mauve side, drawn in at the neck."""
    V = V.copy(); z = V[:, 2]
    V[:, :2] *= (1 - 0.1 * np.clip(-z, 0, 1) ** 2)[:, None]
    V[:, 0] -= 0.05 * np.exp(-((z - 0.55) / 0.22) ** 2) * (V[:, 0] < -0.5)
    return V


def add_head(b):
    b.add("head", ell(H, HR, deform=cloth_head), CHAR, "head")
    b.paint(lambda P: inside(P[:, 0] + 0.021 + 0.05 * np.clip(0.56 - P[:, 2], 0, 0.1), 0.0022) * inside(0.47 - P[:, 2], 0.002), MAUVE, on=["head"])


def add_body(b):
    b.add("neck", tube([(0, -0.04, 0.51), (0, -0.01, 0.455)], [0.044, 0.047]), CHAR, "body")
    b.add("chest", ell((0, 0.003, 0.43), (0.085, 0.063, 0.056)), CHAR, "body")
    b.add("shoulder", ell((0.07, 0.004, 0.438), (0.036, 0.036, 0.034)), CHAR, "body", mirror=True)
    b.add("waist", ell((0, 0.004, 0.35), (0.07, 0.056, 0.085)), CHAR, "body")
    b.add("hips", ell((0, 0.008, 0.272), (0.076, 0.06, 0.046)), CHAR, "body")
    for s, side, top, low in ((1, "R", CHAR, PLUM), (-1, "L", NAVY, NAVY)):
        m = np.array([s, 1, 1.0]); bone = "leg" + side
        b.add("thigh" + side, tube(np.array([(0.044, 0.004, 0.262), (0.062, -0.02, 0.205)]) * m, [0.048, 0.043]), top, bone)
        b.add("trouser" + side, tube(np.array([(0.062, -0.02, 0.202), (0.079, -0.036, 0.152), (0.084, -0.012, 0.098), (0.086, 0.002, 0.056)]) * m, [0.0425, 0.039, 0.035, 0.041]), low, bone)
        b.add("shoe" + side, ell(np.array([0.09, -0.036, 0.0225]) * m, (0.036, 0.062, 0.0235), rot=(0, 0, 8 * s)), MAUVE, bone)
    # the shoes sewn of three cloths, the edge of each a crisp line across them
    z = lambda P: inside(P[:, 2] - 0.036, 0.002)
    b.paint(lambda P: z(P) * inside(P[:, 1] + 0.056, 0.002) * (P[:, 0] > 0), WINE, on=["shoe"])
    b.paint(lambda P: z(P) * inside(P[:, 1] + 0.05, 0.002) * (P[:, 0] < 0), CHAR, on=["shoe"])
    b.paint(lambda P: z(P) * inside(-0.004 - P[:, 1], 0.002) * (P[:, 0] < 0), WINE, on=["shoe"])


def add_arms(b):
    for s, side, col in ((1, "R", CHAR), (-1, "L", SMOKE)):
        m = np.array([s, 1, 1.0]); bone = "arm" + side
        b.add("sleeve" + side, tube(np.array([(0.072, 0.004, 0.436), (0.122, 0.018, 0.375), (0.15, 0.014, 0.31), (0.158, -0.018, 0.255), (0.16, -0.038, 0.222)]) * m, [0.036, 0.033, 0.031, 0.031, 0.036]), col, bone)
        b.add("hand" + side, tube(np.array([(0.16, -0.045, 0.212), (0.163, -0.062, 0.182), (0.164, -0.07, 0.158)]) * m, [0.021, 0.027, 0.026]), TAUPE, bone)
        for i, (dx, dy, L) in enumerate(((-0.42, -0.5, 0.05), (-0.08, -0.42, 0.064), (0.24, -0.24, 0.062), (0.44, 0.06, 0.05))):
            d = unit(dx * 0.7, dy, -1); p = np.array([0.164 + dx * 0.036, -0.072 + dy * 0.012, 0.15])
            b.add(f"finger{side}{i}", tube(np.array([p, p + d * L * 0.6, p + d * L + (0, 0.008, -0.002)]) * m, [0.0125, 0.012, 0.0085]), TAUPE, bone)
        p = np.array([0.146, -0.07, 0.186])
        b.add("thumb" + side, tube(np.array([p, p + (-0.024, -0.02, -0.014), p + (-0.036, -0.032, -0.038)]) * m, [0.013, 0.012, 0.0085]), TAUPE, bone)


class Sewn:
    """Cloth on the doll: patches cut to the surface and rows of stitches over a seam, each found by a ray cast in."""

    def __init__(self, b, tree):
        self.b, self.tree, self.n = b, tree, 0

    def patch(self, ray, outline, colour, bone, lift=0.0028, name="patch"):
        self.n += 1
        self.b.add(f"{name}{self.n}", cutout(caster(self.tree, ray), outline, lift, sunk=0.007, fine=0.014), colour, bone, fuse=False, surface="cloth")

    def seam(self, ray, pts, bone, gap=0.02, long=0.0085, line=True, colour=THREAD, wide=0.0024, lift=0.0015):
        """A dark line along pts (places the ray takes) and pale stitches across it."""
        self.n += 1
        L = spline([(u, v, 0) for u, v in pts], per=12)[:, :2]; at = caster(self.tree, ray)
        Q = at(L[:, 0], L[:, 1], np.zeros(len(L))); out_ = np.array([-ray(u, v)[1] for u, v in L])
        if line:
            self.b.add(f"seam{self.n}", outward(tube(Q[::2], [0.0026] * len(Q[::2]), seg=5, per=1)), INK, bone, fuse=False, surface="cloth")
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); k = max(int(s[-1] / gap), 1)
        for i in range(k):
            t = (i + 0.5) / k * s[-1]; j = min(int(np.searchsorted(s, t)), len(Q) - 2)
            T = unit(*(Q[j + 1] - Q[max(j - 1, 0)])); n = out_[j]; c = unit(*np.cross(T, n)); p = Q[j] + n * lift
            V = [p + c * a * long + T * x * wide + n * z for a in (-1, 1) for x in (-1, 1) for z in (-0.004, 0.0025)]
            self.b.add(f"stitch{self.n}_{i}", hull(V, merge=0), colour, bone, fuse=False, surface="cloth")


def around(c, r=1.0, tilt=0.0):
    """Rays in toward an upright axis through c (x, y): u metres round it at radius r from straight ahead to +X, v up."""
    def ray(u, v):
        a = u / r; d = np.array([math.sin(a), -math.cos(a), 0.0]); return np.array([c[0], c[1], v]) + d * 0.25, -d
    return ray


def near(c, r, far=0.075):
    """The same about a limb, the ray begun close to it so that it cannot land on another."""
    def ray(u, v):
        a = u / r; x, y = c(v); d = np.array([math.sin(a), -math.cos(a), 0.0]); return np.array([x, y, v]) + d * far, -d
    return ray


def box(x, y, w, h, turn=0.0, skew=0.0):
    c, s = math.cos(turn), math.sin(turn)
    return [(x + a * c - e * s, y + a * s + e * c) for a, e in ((-w, -h), (w, -h + skew), (w * 0.94, h), (-w, h * 0.92))]


def face(b, sew):
    hd = around((0, H[1]), 0.095)
    # the two halves' seam from the brow over the crown and down behind, the neck's, the forehead's and the cheek's patches
    def over(u, v):                                                          # u: degrees from straight ahead over the crown
        a = math.radians(u); d = np.array([0, -math.cos(a), math.sin(a)]); return np.array([v, H[1], H[2]]) + d * 0.3, -d
    sew.seam(over, [(18, -0.021), (60, -0.021), (100, -0.021), (150, -0.021), (190, -0.022)], "head", gap=0.026)
    sew.seam(hd, [(-0.0215, 0.549), (-0.026, 0.525), (-0.028, 0.505)], "head", gap=0.02)
    sew.patch(hd, [(0.048, 0.668), (0.075, 0.678), (0.118, 0.655), (0.128, 0.622), (0.098, 0.612), (0.064, 0.628)], PURPLE, "head")
    sew.seam(hd, [(0.043, 0.664), (0.06, 0.626), (0.098, 0.608), (0.13, 0.618)], "head", line=False, gap=0.024)
    sew.patch(hd, [(0.105, 0.578), (0.15, 0.59), (0.196, 0.578), (0.19, 0.53), (0.15, 0.512), (0.112, 0.53)], WINE, "head")
    sew.seam(hd, [(0.196, 0.58), (0.15, 0.592), (0.104, 0.579), (0.111, 0.53)], "head", line=False, gap=0.026)
    # the mouth: a dark tape, steel teeth set from both its lips, and the pull hanging at its -X end
    mz = lambda u: 0.5475 - 0.1 * max(u - 0.03, 0) ** 1.0 * 0.25 + 0.1 * u + 0.3 * u * u
    X = np.linspace(-0.072, 0.082, 24)
    sew.patch(hd, [(x, mz(x) + 0.0145) for x in X] + [(x, mz(x) - 0.0145) for x in X[::-1]], INK, "head", lift=0.0025, name="tape")
    for i, x in enumerate(np.linspace(-0.066, 0.076, 15)):
        y = mz(x) + (0.0042 if i % 2 else -0.0042); w, h = 0.0036, 0.0068
        sew.patch(hd, [(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h)], STEEL, "head", lift=0.0055, name="tooth")
    p, n = place(sew, hd, -0.079, mz(-0.079))
    pull(b, "mouthpull", p + n * 0.006, n, 0.05, 0.013, "head")
    # the button that is its +X eye: a brass disc with a rim, four holes and a cross of thread
    p, n = place(sew, hd, 0.049, 0.603); n = unit(n[0], n[1], 0.06)
    b.add("button", lathe(p, n, [(0, -0.004), (0.0295, -0.004), (0.0305, 0.004), (0.028, 0.0085), (0.0245, 0.0085), (0.0225, 0.005), (0, 0.005)], seg=28), BRASS, "head", fuse=False, surface="plastic")
    b.add("buttonrim", lathe(p, n, [(0.0245, 0.0095), (0.0225, 0.0095), (0.0215, 0.004), (0.0245, 0.004), (0.0245, 0.0095)], seg=28), BRASSDK, "head", fuse=False, surface="plastic")
    a, c = axes(n)
    for g in (1, -1):
        d = unit(*(a + c * g)); e = np.cross(n, d)
        b.add(f"cross{g}", hull([p + d * x * 0.0135 + e * y * 0.0034 + n * z for x in (-1, 1) for y in (-1, 1) for z in (0.003, 0.0095 + 0.001 * g)], merge=0), INK, "head", fuse=False, surface="cloth")


def place(sew, ray, u, v):
    o, d = ray(u, v); h = sew.tree.ray_cast(Vector(o), Vector(d)); return np.array(h[0]), np.array(h[1])


def pull(b, name, p, n, L, w, bone):
    """A zipper's slider and the plate that hangs from it."""
    n = unit(n[0], n[1], 0); s = np.cross((0, 0, 1.0), n); z = np.array([0, 0, 1.0])
    def plate(nm, x0, x1, z0, z1, t0, t1, col):
        b.add(name + nm, hull([p + s * x + z * q + n * t for x in (x0, x1) for q in (z0, z1) for t in (t0, t1)]), col, bone, fuse=False, surface="metal")
    plate("slider", -w * 0.85, w * 0.85, -L * 0.2, L * 0.16, -0.003, 0.009, STEELDK)
    b.add(name + "plate", hull([p + s * x + z * q + n * t for x, q in ((-w * 0.6, -L * 0.1), (w * 0.6, -L * 0.1), (w, -L * 0.8), (w * 0.7, -L), (-w * 0.7, -L), (-w, -L * 0.8)) for t in (0.0085, 0.016)]), STEEL, bone, fuse=False, surface="metal")
    b.add(name + "hole", hull([p + s * x + z * q + n * 0.0166 for x, q in ((-w * 0.4, -L * 0.62), (w * 0.4, -L * 0.62), (w * 0.4, -L * 0.86), (-w * 0.4, -L * 0.86))] + [p - z * L * 0.74 + n * 0.012]), INK, bone, fuse=False, surface="metal")


def breast(b, sew):
    """The second zipper: open from the collar to the waist, light standing in it."""
    tr = around((0, 0.0), 0.08); top, low = 0.468, 0.302; mid = (top + low) / 2
    def lens(w, z0, z1, n=15, x0=0.0):
        t = np.linspace(0, 1, n); q = z0 + (z1 - z0) * t; h = w * np.sin(np.pi * t ** 0.86) ** 0.8
        return [(x0 + a, z) for a, z in zip(h, q)] + [(x0 - a, z) for a, z in zip(h[-2:0:-1], q[-2:0:-1])]
    c = lambda name, O, col, lift, glow=None: b.add(name, cutout(caster(sew.tree, tr), O, lift, sunk=0.007, fine=0.014), col, "body", fuse=False, glow=glow, surface="cloth")
    c("chesttape", lens(0.0445, low - 0.006, top + 0.004), INK, 0.003)
    c("chestlight", lens(0.033, low + 0.004, top - 0.008), LIGHT, 0.0052, glow=LIGHT)
    w = [(-0.004, 0.45), (0.007, 0.43), (-0.002, 0.408), (0.009, 0.385), (-0.004, 0.36), (0.004, 0.335), (0, 0.318)]
    c("chestdepth", stroke(w, [0.004, 0.014, 0.018, 0.02, 0.017, 0.012, 0.004], n=22), EMBER, 0.0068)
    c("chestflare", stroke([(-0.019, 0.418), (-0.015, 0.395), (-0.02, 0.37), (-0.013, 0.348)], [0.003, 0.0085, 0.0085, 0.003], n=12), LIGHT2, 0.0072, glow=LIGHT2)
    c("chestflare2", stroke([(0.02, 0.405), (0.0225, 0.385), (0.018, 0.362)], [0.003, 0.0075, 0.003], n=10), LIGHT2, 0.0072, glow=LIGHT2)
    E = np.array(lens(0.037, low + 0.004, top - 0.006, n=26))
    for s, side in ((1, E[1:25]), (-1, E[26:])):
        for i in range(1, len(side) - 1, 2):
            p = side[i]; t = side[i + 1] - side[i - 1]; t = t / np.linalg.norm(t); n = np.array([-t[1], t[0]])
            c(f"chesttooth{s}{i}", [tuple(p + t * x * 0.0036 + n * y * 0.0085) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], STEEL, 0.0085)
    p, n = place(sew, tr, 0, top + 0.002)
    b.add("cheststop", hull([p + (x, 0, z) + n * t for x in (-0.011, 0.011) for z in (-0.008, 0.008) for t in (-0.004, 0.0095)]), STEELDK, "body", fuse=False, surface="metal")
    p, n = place(sew, tr, 0, low + 0.004)
    pull(b, "chestpull", p + n * 0.006, n, 0.054, 0.014, "body")


def patches(b, sew):
    tr = around((0, 0.0), 0.08)
    # the breast: mauve over the +X shoulder, mauve and purple at the waist, wine on the other side of the zipper
    sew.patch(tr, [(0.058, 0.47), (0.052, 0.415), (0.098, 0.4), (0.135, 0.42), (0.14, 0.462), (0.1, 0.478)], MAUVE, "body")
    sew.seam(tr, [(0.042, 0.395), (0.09, 0.386), (0.15, 0.392), (0.2, 0.386), (0.25, 0.392)], "body", gap=0.022)
    sew.patch(tr, [(0.05, 0.378), (0.1, 0.372), (0.14, 0.374), (0.142, 0.346), (0.09, 0.332), (0.05, 0.35)], MAUVE, "body")
    sew.patch(tr, box(0.092, 0.322, 0.031, 0.027, -0.08), PURPLE, "body", lift=0.0045)
    sew.patch(tr, [(-0.05, 0.47), (-0.112, 0.466), (-0.108, 0.41), (-0.058, 0.372), (-0.049, 0.4)], WINE, "body")
    sew.seam(tr, [(-0.114, 0.465), (-0.11, 0.41), (-0.058, 0.368)], "body", gap=0.022, line=False)
    sew.seam(tr, [(x, 0.288 - 0.9 * abs(math.sin(x * 12.5)) * 0.008) for x in np.linspace(-0.25, 0.25, 25)], "body", gap=0.03)
    # the back: a seam down it, a wine piece, a mauve and a purple one
    sew.seam(tr, [(0.236, 0.455), (0.24, 0.4), (0.232, 0.35), (0.238, 0.3)], "body", gap=0.026)
    sew.patch(tr, box(0.29, 0.42, 0.036, 0.034, 0.06), WINE, "body"); sew.patch(tr, box(0.19, 0.36, 0.034, 0.024, -0.05), MAUVE, "body"); sew.patch(tr, box(0.17, 0.318, 0.026, 0.02, 0.05), PURPLE, "body", lift=0.0045)
    sew.seam(around((0, -0.024), 0.047), [(x, 0.489 + 0.003 * math.sin(x * 60)) for x in np.linspace(-0.145, 0.145, 25)], "body", gap=0.024)
    # the legs
    R, L = near(lambda z: (np.interp(z, [0.05, 0.1, 0.15, 0.2, 0.25], [0.086, 0.084, 0.079, 0.062, 0.05]), np.interp(z, [0.05, 0.1, 0.15, 0.2, 0.25], [0.002, -0.012, -0.036, -0.02, 0.0])), 0.04), None
    l = near(lambda z: (-np.interp(z, [0.05, 0.1, 0.15, 0.2, 0.25], [0.086, 0.084, 0.079, 0.062, 0.05]), np.interp(z, [0.05, 0.1, 0.15, 0.2, 0.25], [0.002, -0.012, -0.036, -0.02, 0.0])), 0.04)
    sew.seam(R, [(x, 0.204 + 0.004 * math.sin(x * 40)) for x in np.linspace(-0.05, 0.12, 14)], "legR", gap=0.022)
    sew.patch(R, box(0.016, 0.151, 0.025, 0.024, 0.12), MAGENTA, "legR"); sew.patch(R, box(0.1, 0.12, 0.02, 0.022, -0.1), PURPLE, "legR")
    sew.patch(l, box(-0.012, 0.203, 0.02, 0.021, 0.16), WINE, "legL"); sew.patch(l, box(0.004, 0.14, 0.024, 0.023, -0.1), PURPLE, "legL"); sew.patch(l, box(-0.11, 0.17, 0.02, 0.022, 0.1), WINE, "legL")
    # stuffing at the tears
    for i, (p, bone, r) in enumerate((((0.112, -0.034, 0.083), "legR", 0.0165), ((-0.115, -0.052, 0.12), "legL", 0.014))):
        for j, o in enumerate(((0, 0, 0), (0.007, -0.006, 0.01), (-0.004, -0.007, -0.009))):
            b.add(f"stuff{i}{j}", ell(np.array(p) + o, (r * (1 - 0.2 * j),) * 3, deform=lumpy(4, 3, 0.16), sub=2), STUFF, bone, fuse=False, surface="fur")


def sleeves(b, tree):
    """The patches, the cuffs' stitches and the stuffing of the arms, on the arms' own mesh."""
    sew = Sewn(b, tree)
    c = lambda s: (lambda z: (s * np.interp(z, [0.222, 0.255, 0.31, 0.375, 0.436], [0.16, 0.158, 0.15, 0.122, 0.072]), np.interp(z, [0.222, 0.255, 0.31, 0.375, 0.436], [-0.038, -0.018, 0.014, 0.018, 0.004])))
    for s, side in ((1, "R"), (-1, "L")):
        ray, bone = near(c(s), 0.032, 0.07), "arm" + side; f = lambda O, s=s: [(x * s, y) for x, y in O]
        sew.patch(ray, f(box(0.028, 0.372, 0.026, 0.024, 0.1)), MAUVE if s > 0 else PURPLE, bone)
        sew.patch(ray, f(box(0.02, 0.284, 0.019, 0.021, -0.08)), PURPLE if s > 0 else WINE, bone)
        sew.patch(ray, f(box(0.076, 0.325, 0.02, 0.022, 0.1)), WINE if s > 0 else NAVY, bone)
        if s > 0:
            sew.seam(ray, [(x, 0.404 + 0.1 * x) for x in np.linspace(0.0, 0.075, 8)], bone, gap=0.02)
        sew.seam(ray, [(x, 0.2175 + 0.002 * math.sin(x * 90)) for x in np.linspace(-0.09, 0.09, 19)], bone, gap=0.022, long=0.011)
        p = np.array([0.183, -0.024, 0.262]) if s > 0 else np.array([-0.176, -0.044, 0.252])
        for j, o in enumerate(((0, 0, 0), (0.004 * s, -0.008, 0.01), (0.002 * s, -0.007, -0.01))):
            b.add(f"tear{side}{j}", ell(p + o, (0.0145 * (1 - 0.18 * j),) * 3, deform=lumpy(4, 3, 0.16), sub=2), STUFF, bone, fuse=False, surface="fur")


def ribbons(b):
    """Torn strips of cloth sewn to the back of the head, streaming back and out and down, each split at its end."""
    S = [((0.066, 0.012, 0.648), (0.15, 0.05, 0.64), (0.215, 0.075, 0.56), (0.25, 0.085, 0.47), (0.292, 0.07, 0.42), 0.029, MAUVE), ((0.078, 0.014, 0.622), (0.15, 0.07, 0.575), (0.185, 0.1, 0.46), (0.232, 0.1, 0.35), (0.236, 0.085, 0.27), 0.031, TAUPE),
         ((0.074, 0.022, 0.596), (0.12, 0.09, 0.53), (0.142, 0.115, 0.4), (0.178, 0.11, 0.28), (0.172, 0.1, 0.17), 0.031, TAUPE2), ((0.048, 0.04, 0.652), (0.115, 0.11, 0.6), (0.155, 0.14, 0.5), (0.2, 0.135, 0.41), (0.262, 0.12, 0.33), 0.028, SMOKE),
         ((0.036, 0.044, 0.62), (0.07, 0.115, 0.52), (0.078, 0.13, 0.38), (0.11, 0.125, 0.25), (0.1, 0.115, 0.14), 0.03, SMOKE), ((0.008, 0.05, 0.64), (0.026, 0.118, 0.55), (0.02, 0.135, 0.42), (0.05, 0.13, 0.3), (0.036, 0.12, 0.2), 0.03, TAUPE),
         ((-0.022, 0.046, 0.63), (-0.026, 0.115, 0.52), (-0.036, 0.13, 0.38), (-0.022, 0.125, 0.26), (-0.046, 0.115, 0.15), 0.029, TAUPE2), ((-0.052, 0.036, 0.63), (-0.085, 0.09, 0.53), (-0.092, 0.11, 0.4), (-0.122, 0.105, 0.29), (-0.112, 0.095, 0.2), 0.029, SMOKE),
         ((-0.075, 0.016, 0.62), (-0.12, 0.05, 0.545), (-0.134, 0.07, 0.44), (-0.172, 0.065, 0.36), (-0.17, 0.05, 0.27), 0.028, TAUPE), ((-0.08, 0.0, 0.602), (-0.12, 0.016, 0.545), (-0.146, 0.03, 0.47), (-0.196, 0.025, 0.41), (-0.2, 0.012, 0.335), 0.026, MAUVE)]
    cam = (0.5, -0.86, 0.1)
    for i, (*pts, w, col) in enumerate(S):
        pts = [tuple(np.array(pts[0]) * 0.6 + H * 0.4)] + pts[1:]; L = spline(pts, n=26); L[:, 0] += 0.007 * np.sin(np.linspace(0, 9, 26) + i) * np.linspace(0, 1, 26)
        f = unit(cam[0] + 0.25 * math.sin(i * 2.1), cam[1], cam[2])
        b.add(f"rag{i}", ribbon(L[:21], [w * 0.75, w, w * 1.05, w, w * 1.05, w * 1.1], thick=0.0085, face=f, per=1), col, "head", fuse=False, surface="cloth")
        T = unit(*(L[21] - L[19])); s = unit(*np.cross(f, T))
        for g, far in ((1, 25), (-1, 23 - i % 2)):
            q = L[19:far + 1] + s * g * w * 0.26 + s * g * np.linspace(0, 0.008, far - 18)[:, None]
            b.add(f"ragend{i}{g}", ribbon(q, [w * 0.55, w * 0.5, w * 0.36, 0.001], thick=0.0083, face=f, per=1), col, "head", fuse=False, surface="cloth")


SOCKET = [(math.cos(t) * (1 - 0.12 * math.sin(t)), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 20, endpoint=False)]


def look(u, v):
    r = np.sqrt((u * 1.0) ** 2 + (v * 1.0) ** 2); c = np.tile(srgb("#2C2432"), (len(u), 1))
    c[(u + 0.1) ** 2 + (v / 1.15 + 0.02) ** 2 < 0.34] = srgb("#4A4418")
    c[(u + 0.1) ** 2 + (v / 1.15 + 0.02) ** 2 < 0.2] = srgb(LIGHT)
    return c


def effigrim(src, out):
    b = Bird(Kit(src, coat="cloth"))
    add_head(b); add_body(b)
    tree = b.skin(0.0055, 3); sew = Sewn(b, tree)
    face(b, sew); breast(b, sew); patches(b, sew); ribbons(b)
    parts = [dict(q) for q in b.k.parts if not q["fuse"]]
    ob = b.build(voxel=0.0055, smooth=3, band=0.004, wband=0.03)
    up = lambda P: 0.22 + 0.78 * np.clip((P[:, 2] - 0.36) / 0.2, 0, 1)
    share(b, ob, parts, ("rag",), {"head": up, "body": lambda P: 1 - up(P)})
    add_arms(b)
    arms = b.skin(0.0055, 3); sleeves(b, arms)
    b.build(voxel=0.0055, smooth=3, band=0.004, name="arms")
    p, n = place(sew, around((0, H[1]), 0.095), -0.047, 0.602); p = steady(b.k, p, n, reach=0.0024); half = (0.021, 0.0285)
    x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x)
    def lay(state):
        f = eye_look(state, look, srgb(MAUVE), srgb(INK), line=0.17); shown = state in ("Open", "Fierce")
        if shown:
            b.k.decal(p, n, (half[0] * 1.22, half[1] * 1.18), "#5E4A66", eps=0.0035, rings=10, segs=64, outline=polygon(SOCKET))
        b.k.decal(p, n, half if shown else (half[0] * 1.15, half[1] * 0.95), lambda u, v: f(-u, v), eps=0.0055, rings=40, segs=128, outline=polygon(SOCKET) if shown else None)
        if shown:
            c = p + x * 0.0021 - y * (0.0008 if state == "Open" else 0.006); r = (0.0088, 0.0105 if state == "Open" else 0.007)
            m = [c + x * r[0] * math.cos(t) + y * r[1] * math.sin(t) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
            b.k.add("ember", hull([q + n * h for q in m for h in (0.002, 0.0068)] + [c + n * 0.0085]), LIGHT2, "head", fuse=False, glow=LIGHT2)
    b.k.eye_states(lay)
    b.k.export(out)


if __name__ == "__main__":
    effigrim(*args())
