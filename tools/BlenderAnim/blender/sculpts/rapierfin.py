# Rapierfin (No. 2847 of our own, grown from Barraskewda) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/rapierfin.py -- <the export's Rapierfin.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2847-Rapierfin.jpg) and its three views: Barraskewda drawn out into a
# sword: brown above and yellow below with a torn edge between them, its upper jaw a rapier's blade of bright steel, a
# quarter of its length; steel lips, a steel brow that scowls over a pale eye; behind the gills the hilt, a steel hoop
# over the nape, two upright fins on the crown and on each flank a great fan of five steel rays with torn webs; steel
# thorns down the back and belly, a small torn fin above and below before the tail, and four steel blades for a screw.
# It is laid out straight along Y and then bent (Bent): the whole fish lies some twenty degrees off straight ahead, its
# rear swung on toward +X, so that both of the game's cameras see its flank.
# For others: Bent (a Bird whose places are written along a straight line and bent as they are added), steel (metal toned
# by the way each point looks), webbed (a fan of steel rays with a torn web between them).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, sheet, lathe, srgb, inside, smoothstep, unit, spline, outward, sibling, args

gl = sibling("glacirune"); Bird, ramp, vane = gl.Bird, gl.ramp, gl.vane
ex = sibling("excavabbit"); eyes_of = ex.eyes_of
cutout = sibling("totemsight").cutout
ease, cling = sibling("aurelias").ease, sibling("prismaria").cling

BROWN, BROWNDK = "#5C5046", "#463C34"
GOLD, GOLDDK, GOLDLT = "#E6BE45", "#C08F2A", "#F2D468"
STEEL = [(-0.8, "#4C555D"), (-0.15, "#6E7982"), (0.35, "#929EA6"), (0.85, "#C2CBD0")]
WEB, WEBDK = "#8C8270", "#645A4C"
EYE, INK = "#C9CEC6", "#15171B"
Z = 0.152


class Bent(Bird):
    """Everything is written on a straight fish along Y; out lays it along a curve in the level: turn(y) is how many degrees
    off straight back its line runs at y (toward +X as it goes back), about = where it crosses the middle."""

    def __init__(self, k, turn, about=0.0):
        super().__init__(k)
        self.y = np.linspace(-0.8, 0.7, 1501); q = np.radians(turn(self.y)); d = self.y[1] - self.y[0]
        self.N = np.stack([np.cos(q), -np.sin(q)], 1); T = np.stack([np.sin(q), np.cos(q)], 1)
        self.C = np.concatenate([[[0, 0]], np.cumsum((T[:-1] + T[1:]) / 2 * d, 0)]); i = np.argmin(np.abs(self.y - about))
        self.C = self.C - self.C[i] + [0, about]

    def out(self, V):
        V = np.asarray(V, float); f = lambda A: np.stack([np.interp(V[..., 1], self.y, A[:, i]) for i in (0, 1)], -1)
        P = f(self.C) + f(self.N) * V[..., :1]
        return np.concatenate([P, V[..., 2:]], -1)

    def back(self, P):
        P = np.asarray(P, float); Q = P.reshape(-1, 3); R = np.empty_like(Q)
        for a in range(0, len(Q), 4000):
            q = Q[a:a + 4000]; j = ((q[:, None, :2] - self.C[None, ::5]) ** 2).sum(2).argmin(1) * 5; j = np.clip(j, 5, len(self.y) - 6)
            T = np.stack([-self.N[j, 1], self.N[j, 0]], 1); d = q[:, :2] - self.C[j]
            R[a:a + 4000] = np.stack([(d * self.N[j]).sum(1), self.y[j] + (d * T).sum(1), q[:, 2]], 1)
        return R.reshape(P.shape)


    def add(self, name, shape, colour, bone, tint=None, mirror=False, **kw):
        """The pair of a mirrored piece is mirrored on the straight fish, then bent with it."""
        if not mirror:
            return super().add(name, shape, colour, bone, tint=tint, **kw)
        V, F = shape
        super().add(name + "R", (V, F), colour, bone.format(s="R"), tint=tint, **kw)
        super().add(name + "L", (np.asarray(V) * np.array([-1, 1, 1]), [f[::-1] for f in F]), colour, bone.format(s="L"), tint=tint, **kw)


def steel(b, name, shape, bone, mirror=False, gain=1.0, way=(0.2, -0.35, 0.92), **kw):
    """A loose piece of steel, light where it looks up and dark beneath."""
    V, F = shape; N = np.zeros_like(V)
    for f in F:
        N[f] += np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    b.add(name, (V, F), None, bone, tint=np.clip(ramp(N @ unit(*way), STEEL) * gain, 0, 1), fuse=False, mirror=mirror, surface="metal", **kw)


def rod(b, name, pts, radii, bone, mirror=False, seg=8, per=4, gain=1.0):
    steel(b, name, outward(tube(pts, radii, seg=seg, per=per)), bone, mirror, gain)


def webbed(b, name, rays, r, bone, cut=0.3, mirror=False, thick=0.007, n=6, sub=9):
    """A fan: rays each a line of places from its root to its spike, steel, and the web between, bitten back from tip to tip."""
    R = [spline(q, n=13) for q in rays]; m = len(R)
    def at(u, v):
        x = np.clip(v, 0, 1) * (m - 1); i = np.minimum(x.astype(int), m - 2); g = x - i
        q = (0.04 + u * 0.92 * (1 - cut * np.sin(np.pi * np.clip(g, 0, 1)) ** 0.7 * (0.8 + 0.4 * ((i * 7) % 3 == 0)))) * 12
        A = np.stack([np.stack([np.interp(q, np.arange(13), L[:, c]) for c in range(3)], -1) for L in R])
        a = np.take_along_axis(A, i[None, ..., None], 0)[0]; c = np.take_along_axis(A, i[None, ..., None] + 1, 0)[0]
        return a + (c - a) * g[..., None] + np.array([0, 0.0015, 0]) * np.sin(np.pi * g)[..., None]
    nv = n * (m - 1) + 1; V, F = outward(sheet(lambda u, v: at(u, 0.002 + 0.996 * v), sub, nv, thick))
    u, v = (x.ravel() for x in np.meshgrid(np.linspace(0, 1, sub), np.linspace(0, 1, nv), indexing="ij")); g = np.abs((v * (m - 1)) % 1.0 - 0.5) * 2
    C = ramp(np.clip(u * 0.8 + 0.25 * (1 - g), 0, 1), [(0, WEBDK), (0.6, WEB), (1, "#A69C88")])
    b.add(name + "web", (V, F), None, bone, tint=np.vstack([C, C]), fuse=False, mirror=mirror, surface="skin")
    for i, L in enumerate(R):
        w = r[i] if np.ndim(r) else r
        rod(b, f"{name}ray{i}", L[::2], w * np.array([1.0, 1.0, 0.95, 0.85, 0.68, 0.45, 0.08]), bone, mirror, seg=7, per=2)


# ==== the fish, straight along Y ==============================================================================================
MID = lambda y: Z + np.interp(y, [-0.36, -0.2, -0.02, 0.15, 0.34], [-0.022, -0.006, 0.006, 0.004, -0.008])      # its back a little arched


def add_body(b):
    P = [(-0.17, 0.068, 0.076), (-0.08, 0.072, 0.080), (0.0, 0.070, 0.077), (0.1, 0.058, 0.062), (0.2, 0.040, 0.043), (0.29, 0.022, 0.024), (0.335, 0.014, 0.015)]
    lf = sibling("gulpereel").loft; row = lambda y, w, h, dz=0.0: ((0, y, float(MID(y)) + dz), (1, 0, 0), (0, 0, 1), w, h)
    b.add("trunk", lf([row(*p) for p in P[:5]], seg=26, per=5, n=2.1), BROWN, "body")
    b.add("stalk", lf([row(*p) for p in P[3:]], seg=22, per=5, n=2.1), BROWN, "tail")
    # the head: a long flat-browed wedge down to the lips, a deep yellow jaw under it
    b.add("skull", lf([row(-0.36, 0.024, 0.018, 0.010), row(-0.31, 0.040, 0.034, 0.012), row(-0.25, 0.060, 0.056, 0.010), row(-0.19, 0.071, 0.076, 0.004), row(-0.14, 0.072, 0.080)], seg=26, per=5, n=2.3), BROWN, "head")
    b.add("jaw", lf([row(-0.352, 0.022, 0.012, -0.024), row(-0.30, 0.036, 0.020, -0.034), row(-0.24, 0.052, 0.032, -0.042), row(-0.18, 0.060, 0.044, -0.036)], seg=22, per=5), GOLD, "head")
    b.add("cheek", ell((0.042, -0.250, Z - 0.018), (0.024, 0.055, 0.034)), GOLD, "head", mirror=True)
    rs = np.random.RandomState(4); ys = -0.13 + np.cumsum(rs.uniform(0.009, 0.030, 40)); ys = ys[ys < 0.36]; zz = np.where(np.arange(len(ys)) % 2, 1, -1) * rs.uniform(0.35, 1.3, len(ys)) * np.interp(ys, [-0.13, 0.1, 0.3], [0.0145, 0.0115, 0.003])
    top = lambda y: MID(y) + np.interp(y, [-0.13, -0.06, 0.06, 0.2, 0.33], [-0.018, 0.012, 0.004, 0.000, 0.002]) + np.interp(y, ys, zz)
    b.paint(lambda P: inside(P[:, 2] - top(P[:, 1]), 0.0022) * inside(-0.135 - P[:, 1], 0.002), GOLD)
    b.paint(lambda P: inside(P[:, 2] - (MID(P[:, 1]) - np.interp(P[:, 1], [-0.1, 0.1, 0.3], [0.046, 0.034, 0.010])), 0.012) * inside(-0.13 - P[:, 1], 0.004) * 0.85, GOLDDK)
    # the face: yellow from the lips to the gill under a line that runs just below the eye, torn at its back
    fy = np.array([-0.36, -0.30, -0.27, -0.225, -0.213, -0.203, -0.192, -0.182, -0.172, -0.16]); fz = np.array([-0.012, -0.010, -0.014, -0.012, -0.022, -0.008, -0.026, -0.010, -0.024, -0.010])
    b.paint(lambda P: inside(P[:, 2] - (Z + np.interp(P[:, 1], fy, fz)), 0.002) * inside(P[:, 1] + 0.186, 0.002), GOLD)
    b.paint(lambda P: inside(P[:, 2] - (Z - 0.058), 0.012) * inside(P[:, 1] + 0.158, 0.004) * 0.7, GOLDDK)
    b.paint(lambda P: inside(np.abs(P[:, 1] + 0.160) - 0.0255, 0.002), BROWNDK)
    # a lit streak along the back
    b.paint(lambda P: inside(np.abs(P[:, 2] - MID(P[:, 1]) - np.interp(P[:, 1], [-0.1, 0.25], [0.062, 0.026])) - 0.004, 0.004) * inside(np.abs(P[:, 1] - 0.05) - 0.16, 0.02) * 0.45, "#85776A")


class Hide:
    """Places on the built skin: a degrees round from the back toward +X at y, lifted off it."""

    def __init__(self, tree):
        self.t = tree

    def __call__(self, a, y, lift=0.0, z=None):
        q = math.radians(a); d = np.array([math.sin(q), 0, math.cos(q)]); o = np.array([0, y, float(MID(y)) if z is None else z]); h = self.t.ray_cast(Vector(o + d * 0.4), Vector(-d))
        return (np.array(h[0]) if h[0] is not None else o) + d * lift


def add_blade(b):
    # one thick kite of steel from inside the lips to its point, its edges ground, the light on its upper face
    A, T = np.array([0, -0.31, Z - 0.012]), np.array([0, -0.625, Z - 0.076]); d = unit(*(T - A)); up = unit(*np.cross((1, 0, 0), d)) * -1; up = up * np.sign(up[2]); s = np.array([1.0, 0, 0])
    L = np.linalg.norm(T - A); rows = [(0, 0.0235, 0.0165), (0.10, 0.0225, 0.0155), (0.55, 0.0175, 0.0125), (0.84, 0.0115, 0.0085), (1.0, 0.0005, 0.0005)]; V, F, C = [], [], []
    col = {"up": "#C6CFD4", "down": "#76828B", "flat": "#9DA8AF", "edge": "#E2E8EA"}
    for (t0, h0, w0), (t1, h1, w1) in zip(rows, rows[1:]):
        p0, p1 = A + d * L * t0, A + d * L * t1; ring = lambda p, h, w: [p + up * h, p + s * w + up * h * 0.16, p + s * w - up * h * 0.16, p - up * h, p - s * w - up * h * 0.16, p - s * w + up * h * 0.16]
        a, c = ring(p0, h0, w0), ring(p1, h1, w1)
        for i in range(6):
            j = (i + 1) % 6; n = len(V); V += [a[i], a[j], c[j], c[i]]; F.append([n, n + 1, n + 2, n + 3]); k = col[("up", "flat", "down", "down", "flat", "up")[i]]
            e = col["edge"]; C += [srgb(e if i == 0 or (i == 5 and False) else k), srgb(k), srgb(k), srgb(e if i == 0 else k)]
    n = len(V); V += ring(A, rows[0][1], rows[0][2]); F.append([n + i for i in range(6)][::-1]); C += [srgb(col["down"])] * 6
    shp = outward((np.array(V), F)); b.add("blade", shp, None, "head", tint=np.array(C), fuse=False, surface="metal")
    # a groove down each face, as a rapier's has
    for g in (1, -1):
        P = [A + d * L * t + s * g * (w + 0.0004) + up * 0.0006 for t, w in ((0.12, 0.0153), (0.4, 0.0136), (0.7, 0.0104))]
        b.add(f"groove{g}", outward(tube(P, [0.0028, 0.0030, 0.0008], seg=6, per=3)), "#69757D", "head", fuse=False, surface="metal")


def add_face(b, H):
    # the lips: one steel roll from the nose's end down along the mouth to a round corner under the eye; a thinner one below
    for g, nm in ((1, "R"), (-1, "L")):
        lip = [(0, -0.369, Z + 0.004), (0.018 * g, -0.366, Z - 0.001), (0.034 * g, -0.335, Z - 0.009), (0.050 * g, -0.295, Z - 0.019), (0.064 * g, -0.258, Z - 0.030), (0.069 * g, -0.243, Z - 0.036)]
        rod(b, "lip" + nm, lip, [0.0125, 0.0118, 0.0092, 0.0082, 0.0090, 0.0112], "head", seg=10)
        low = [(0, -0.366, Z - 0.034), (0.016 * g, -0.362, Z - 0.032), (0.034 * g, -0.325, Z - 0.031), (0.052 * g, -0.275, Z - 0.036)]
        rod(b, "lower" + nm, low, [0.0075, 0.0075, 0.0068, 0.004], "head", seg=8, gain=0.92)
        b.add("nose" + nm, outward(ell((0.0165 * g, -0.352, Z + 0.016), (0.0105, 0.018, 0.0085), rot=(-12, 0, 12 * g), sub=2)), "#98A3AA", "head", fuse=False, surface="metal")
    # the brow: a heavy steel plate that starts at the snout, hangs low over the eye's front and rises back to a corner
    f = np.linspace(0, 1, 15); B = np.array([H(a, y, 0.004) for a, y in zip(np.interp(f, [0, 0.35, 0.7, 1], [58, 53, 50, 58]), np.interp(f, [0, 1], [-0.318, -0.196]))])
    V, F = tube(B, 0.0150 * np.interp(f, [0, 0.15, 0.45, 0.85, 1], [0.35, 0.8, 1.05, 0.9, 0.35]), seg=12, per=1); c = B[7]; n = unit(0.72, 0, 0.62)
    j = ((V[:, None] - B[None]) ** 2).sum(2).argmin(1); V = V - np.outer(((V - B[j]) @ n) * 0.42, n)
    steel(b, "brow", outward((V, F)), "head", mirror=True)
    # the gill's edge, a steel seam from the brow's corner down round the cheek
    rod(b, "gill", [H(a, y, 0.0045) for a, y in ((62, -0.200), (76, -0.190), (92, -0.183), (110, -0.184), (128, -0.194), (146, -0.212))], [0.006, 0.0068, 0.007, 0.007, 0.006, 0.003], "head", mirror=True, seg=8, per=3, gain=0.75)


def add_hilt(b, H):
    # the guard: a steel bow round the flank that the fan springs from, and the hoop over the nape that stands clear of it
    rod(b, "guard", [H(a, y, l) for a, y, l in ((40, -0.140, 0.004), (62, -0.152, 0.008), (88, -0.156, 0.010), (114, -0.154, 0.008), (142, -0.150, 0.002))], [0.0085, 0.0125, 0.0140, 0.0120, 0.0060], "fin{s}", True, seg=10, per=4)
    hoop = [H(a, y, l) for a, y, l in ((-60, -0.146, 0.004), (-45, -0.132, 0.026), (-24, -0.120, 0.038), (0, -0.116, 0.042), (24, -0.120, 0.038), (45, -0.132, 0.026), (60, -0.146, 0.004))]
    rod(b, "hoop", hoop, [0.0095, 0.0088, 0.0082, 0.0080, 0.0082, 0.0088, 0.0095], "body", seg=9, per=4)
    # the fans, five rays each, spread from over the back to under the belly and flared out from the flank
    for g, s in ((1, "R"), (-1, "L")):
        rays = []
        for a, y0, dy, up, out_ in ((66, -0.150, 0.098, 0.082, 0.062), (78, -0.152, 0.122, 0.040, 0.070), (90, -0.153, 0.130, 0.006, 0.070), (102, -0.152, 0.126, -0.026, 0.064), (116, -0.150, 0.108, -0.058, 0.052)):
            p = H(a, y0, 0.008); e = p + np.array([out_, dy, up]); m = p + np.array([out_ * 0.46, dy * 0.42, up * 0.34]); m2 = p + np.array([out_ * 0.80, dy * 0.76, up * 0.68]); rays.append([q * (g, 1, 1) for q in (p, m, m2, e)])
        webbed(b, "fan" + s, rays if g > 0 else rays, [0.0085, 0.0078, 0.0076, 0.0076, 0.0085], "fin" + s, cut=0.30)
        # the lower pair under them, a long steel leading ray and its web
        o = [H(a, y, 0.0) * (g, 1, 1) for a, y in ((134, -0.128), (142, -0.105), (148, -0.085))]
        webbed(b, "vent" + s, [[p, p + np.array([0.024 * g, 0.050, -0.018]) * f_, p + np.array([0.040 * g, 0.108, -0.030]) * f_] for p, f_ in zip(o, (1.0, 0.72, 0.42))], [0.0085, 0.005, 0.004], "fin" + s, cut=0.24)
    # the two fins that stand on the crown inside the hoop, spread like a crest so that each shows its face
    for g, s in ((1, "R"), (-1, "L")):
        rays = []
        for a, y, dy, up, out_ in ((30, -0.185, 0.088, 0.092, 0.038), (28, -0.160, 0.076, 0.062, 0.030), (26, -0.137, 0.056, 0.036, 0.022)):
            p = H(a, y, 0.0); rays.append([q * (g, 1, 1) for q in (p, p + np.array([out_ * 0.3, dy * 0.36, up * 0.46]), p + np.array([out_, dy, up]))])
        webbed(b, "crest" + s, rays, [0.0088, 0.0066, 0.0052], "body", cut=0.22)


def thorn(b, name, p, L, r, bone, down=False):
    g = -1 if down else 1; p = np.array(p, float) - (0, 0, 0.004 * g)
    steel(b, name, hull([p + (r * 0.55, 0, 0), p - (r * 0.55, 0, 0), p + (0, -r, 0), p + (0, r * 1.2, 0), p + (r * 0.28, L * 0.34, L * 0.5 * g), p + (-r * 0.28, L * 0.34, L * 0.5 * g), p + (0, L * 1.05, L * g)]), bone, way=(0.2, -0.35, 0.92 * g))


def add_thorns(b, H):
    for i, (y, L) in enumerate(((-0.075, 0.046), (-0.035, 0.044), (0.003, 0.036), (0.038, 0.030), (0.070, 0.024), (0.098, 0.019))):
        thorn(b, f"thorn{i}", H(0, y), L, L * 0.36, "body")
    for i, (y, L) in enumerate(((0.268, 0.020), (0.290, 0.017), (0.310, 0.014))):
        thorn(b, f"tailthorn{i}", H(0, y), L, L * 0.4, "tail"); thorn(b, f"tailbarb{i}", H(180, y), L * 0.9, L * 0.4, "tail", True)
    for i, (y, L) in enumerate(((0.000, 0.028), (0.032, 0.026), (0.062, 0.022), (0.090, 0.018))):
        thorn(b, f"barb{i}", H(180, y), L, L * 0.4, "body", True)
    # the small torn fins above and below before the tail, leant to +X so that neither is seen as an edge
    for up, nm in ((1, "dorsal"), (-1, "anal")):
        rays = []
        for y, dy, h in ((0.185, 0.066, 0.052), (0.206, 0.058, 0.036), (0.226, 0.046, 0.020)):
            p = H(0 if up > 0 else 180, y); rays.append([p, p + np.array([0.012, dy * 0.45, h * 0.62 * up]), p + np.array([0.028, dy, h * up])])
        webbed(b, nm, rays, [0.0072, 0.005, 0.004], "tail", cut=0.25)


def add_screw(b):
    # the screw: four leaves of steel round the tail's end, each with a ridge and two bars of light across it
    o = np.array([0, 0.338, float(MID(0.338))]); D = np.array([0, 1.0, 0])
    b.add("hub", outward(lathe(o - D * 0.018, D, [(0, 0), (0.0165, 0.0), (0.020, 0.012), (0.017, 0.028), (0.010, 0.046), (0, 0.054)], seg=16)), GOLDDK, "tail", fuse=False)
    for i in range(4):
        q = math.radians(38 + 90 * i + (8 if i % 2 else -4)); e = np.array([math.cos(q), 0.30, math.sin(q)]); e = unit(*e); s = unit(*np.cross(D, e)); face = unit(*(D * -0.86 + s * 0.5)); L = 0.140 if i in (0, 1) else 0.128
        P = [o + e * L * t + D * (0.010 + 0.030 * t * t) for t in np.linspace(0.04, 1, 13)]; w = 0.0265 * np.interp(np.linspace(0, 1, 13), [0, 0.12, 0.45, 0.75, 0.92, 1], [0.28, 0.55, 1.0, 0.8, 0.36, 0.02])
        shp, t, g, sd = vane(P, w, w, face, 0.017); C = ramp(np.clip(0.42 + 0.34 * g * np.where(sd > 0, 1, -1), 0, 1), [(0, "#6C7780"), (0.45, "#98A3AB"), (1, "#C6CED3")])
        bar = (np.abs(t - 0.52) < 0.045) | (np.abs(t - 0.68) < 0.025); C = np.where(bar[:, None], srgb("#DCE2E5"), C)
        b.add(f"blade{i}", shp, None, "tail", tint=C, fuse=False, surface="metal")


EYEO = [(-1.0, -0.12), (-0.62, 0.10), (0.0, 0.42), (0.6, 0.70), (0.98, 0.42), (0.92, -0.25), (0.55, -0.80), (0.0, -0.98), (-0.62, -0.72)]


def rapierfin(src, out):
    k = Kit(src, coat="scales"); b = Bent(k, lambda y: 13 + 17 * smoothstep(-0.25, 0.30, y), 0.03)
    add_body(b)
    tree = b.skin(0.0052, 3); H = Hide(tree)
    add_blade(b); add_face(b, H); add_hilt(b, H); add_thorns(b, H); add_screw(b)
    # the head and the tail each turn about their own joint: the skin passes over to them close by it, or the body kinks
    def weigh(P, W, bi):
        y = b.back(P)[:, 1]; M = np.zeros_like(W); h = 1 - smoothstep(-0.235, -0.165, y); t = smoothstep(0.255, 0.345, y); M[:, bi["head"]] = h; M[:, bi["tail"]] = t; M[:, bi["body"]] = 1 - h - t; return M
    k.weigh = weigh; loose = [dict(p) for p in k.parts if not p["fuse"]]
    ob = b.build(voxel=0.0052, smooth=3, band=0.0035, wband=0.045)
    ease(ob, {"fin": 0.4}); cling(b, ob, loose, ("tailthorn", "tailbarb", "dorsal", "anal", "crest", "thorn", "barb"))
    disc = lambda r, c=(0, 0), n=16: [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    p = H(76, -0.262); n = unit(0.80, -0.50, 0.24)
    white = lambda u, v: ramp(np.hypot(u + 0.1, v + 0.15), [(0.3, "#E4E7E0"), (0.75, EYE), (1.0, "#9BA39F")])
    eyes_of(b, tree, p, n, (0.0225, 0.0195), EYEO, [(None, white, None), (disc(0.50, (-0.12, -0.16)), INK, None), (disc(0.17, (-0.30, 0.02), 9), "#FFFFFF", None)], INK, brow=(0.05, 0.55), line=0.32, fine=0.009, rim=1.24)
    k.export(out)


if __name__ == "__main__":
    rapierfin(*args())
