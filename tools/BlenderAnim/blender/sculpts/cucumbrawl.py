# Cucumbrawl (No. 2771 of our own, grown from Pyukumuku) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cucumbrawl.py -- <the export's Cucumbrawl.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2771-Cucumbrawl.jpg) and its three views: Pyukumuku's black sea
# cucumber reared up like a boxer: its front half stands, its rear half lies behind on five pairs of stub feet; pink
# spines bristle from the crown, the back and the flanks, longer than its forebear's; a broad pink belt is buckled round
# its middle; two stub arms hold the white innards as a pair of boxing gloves either side of a shouting, thick-lipped
# mouth, and small burning pink eyes glare over them.
# Joints: body (0, 0, 0.094) alone. The drawing's body stands higher than the export's long one. Its rear swings to +X.
# Importable: Spines (curved horns laid by azimuth and height on any skin).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, torus, spline, srgb, inside, smoothstep, unit, outward, sibling, args

g_ = sibling("glacirune"); Bird, ramp = g_.Bird, g_.ramp
cutout = sibling("totemsight").cutout; so = sibling("somnarna"); states = sibling("raitenko").states; lick = sibling("kirinine").lick
q_ = sibling("dryadeon"); seen, stroke = q_.seen, q_.stroke; headband = sibling("excavabbit").headband; normals = sibling("guillotyne").normals

BLACK, SHEEN, DARK, LIP, MAW = "#2D303D", "#454C5E", "#1E202A", "#4A5062", "#1A0A14"
PINK, PINKL, PINKD, BELT, BELTL, BELTD = "#EE4F82", "#FB86AB", "#B8305F", "#E94A7C", "#F97BA2", "#B9325F"
WHITE, SHADEW, FOLD = "#E4DDD1", "#BDB2A8", "#8F8480"
VOXEL = 0.0058

TC = np.array([0, -0.116, 0])                                                                   # the standing half's axis
HIND = [(0.0, -0.08, 0.125), (0.012, 0.0, 0.122), (0.034, 0.08, 0.12), (0.056, 0.135, 0.112)]    # the lying half's


def cast(tree, o, d):
    q = tree.ray_cast(Vector(o), Vector(unit(*d))); return (np.array(q[0]), np.array(q[1])) if q[0] is not None else (None, None)


class Spines:
    """Curved horns, dark at the root and paler at the point, set where a ray meets the skin."""
    def __init__(self, b, tree, bone):
        self.b, self.tree, self.bone, self.n = b, tree, bone, 0

    def horn(self, o, d, L, r, lean=(0, 0.45, 0.2), bend=0.3):
        p, n = cast(self.tree, o, d)
        if p is None:
            return
        L = L * 1.24; w = unit(*(n + np.array(lean) * 0.25)); e = unit(*(w * 0.55 + np.array(lean) * (1 + bend)))
        P = [p - w * r * 0.8, p + w * L * 0.3, p + w * L * 0.52 + e * L * 0.16, p + w * L * 0.6 + e * L * 0.5]
        V, F = tube(P, [r * 1.1, r * 0.95, r * 0.66, r * 0.12], seg=8, per=3); t = np.clip(((V - p) @ w) / L, 0, 1); up = normals(V, F) @ unit(0.2, -0.4, 0.9)
        C = ramp(t, [(0, PINKD), (0.16, PINK), (0.7, PINK), (1, PINKL)]); s = smoothstep(0.35, 0.9, up)[:, None] * 0.55; C = C * (1 - s) + srgb(PINKL) * s
        self.b.add(f"spine{self.n}", outward((V, F)), None, self.bone, tint=C, fuse=False, surface="shell"); self.n += 1


def add_body(k):
    k.add("trunk", tube([TC + (0, 0.0, 0.135), TC + (0, 0, 0.22), TC + (0, 0.0, 0.31), TC + (0, 0, 0.385)], [0.118, 0.115, 0.113, 0.112], seg=28), BLACK, "body")
    k.add("breast", ell((0, -0.1, 0.13), (0.124, 0.122, 0.105)), BLACK, "body")
    k.add("hind", tube(HIND, [0.11, 0.113, 0.11, 0.094], seg=28), BLACK, "body")
    k.add("belly", ell((0.02, 0.02, 0.07), (0.115, 0.2, 0.05)), BLACK, "body")
    # its feet: a great pair in front and four behind it
    for i, (y, x, r) in enumerate(((-0.13, 0.112, 0.037), (-0.045, 0.108, 0.026), (0.035, 0.105, 0.025), (0.11, 0.096, 0.024), (0.175, 0.068, 0.022))):
        cx = np.interp(y, [p[1] for p in HIND], [p[0] for p in HIND])
        for s in (1, -1):
            k.add(f"leg{i}{s}", ell((cx + s * x, y, r * 1.05), (r, r * 1.05, r * 1.05)), BLACK, "body"); k.add(f"roll{i}{s}", ell((cx + s * (x - 0.008), y, r * 2.0), (r * 1.22, r * 1.25, r * 0.62)), BLACK, "body")
    # shoulders and arms
    for s in (1, -1):
        k.add(f"arm{s}", tube([(0.092 * s, -0.112, 0.335), (0.138 * s, -0.116, 0.292), (0.15 * s, -0.142, 0.252), (0.152 * s, -0.185, 0.256)], [0.036, 0.036, 0.034, 0.031], seg=16), BLACK, "body")
    # the mouth: thick lips pushed out, open
    c = np.array([0, -0.222, 0.372]); d = unit(0, -1, -0.03)
    k.add("snout", ell(c + (0, 0.022, 0), (0.05, 0.03, 0.05)), BLACK, "body")
    k.add("lips", torus(c - d * 0.004, d, 0.031, 0.0145, seg=28, rseg=10), LIP, "body")
    k.add("maw", ell(c, (0.0235, 0.034, 0.027)), MAW, "body", carve=True)
    k.paint(lambda P: inside(np.hypot(P[:, 0], P[:, 2] - c[2]) - 0.0245, 0.003) * (P[:, 1] < -0.15) * inside(c[1] - 0.008 - P[:, 1], 0.004), MAW)
    for s in (1, -1):                                                                                  # brows
        k.add(f"brow{s}", tube([(0.016 * s, -0.224, 0.424), (0.036 * s, -0.219, 0.437), (0.058 * s, -0.198, 0.448)], [0.009, 0.0125, 0.007], seg=12), BLACK, "body")
    for i, (x, z, r) in enumerate(((0.03, 0.142, 0.013), (0.052, 0.112, 0.011), (-0.026, 0.118, 0.012), (0.012, 0.09, 0.011), (-0.055, 0.146, 0.012), (0.078, 0.138, 0.0105), (-0.06, 0.1, 0.01))):    # beads of wet on its breast
        y = -0.1 - 0.122 * math.sqrt(max(1 - (x / 0.124) ** 2 - ((z - 0.13) / 0.105) ** 2, 0)); k.add(f"bead{i}", ell((x, y, z), (r, r * 0.8, r * 1.5)), "#4B5367", "body")
    k.paint(lambda P: 0.8 * smoothstep(0.43, 0.5, P[:, 2] - 0.25 * (P[:, 0] - 0.0)) * inside(P[:, 1] + 0.1, 0.06), SHEEN, on=["trunk"])
    k.paint(lambda P: 0.55 * smoothstep(0.185, 0.225, P[:, 2]) * inside(-P[:, 1] - 0.0, 0.03), SHEEN, on=["hind"])
    k.paint(lambda P: 0.7 * inside(P[:, 2] - 0.05, 0.03), DARK, on=["belly", "hind", "breast"])


def add_spines(b, tree):
    S = Spines(b, tree, "body")
    for az, z, L, r in ((62, 0.475, 0.118, 0.0165), (100, 0.478, 0.062, 0.0115), (32, 0.482, 0.04, 0.0095), (140, 0.485, 0.084, 0.013), (178, 0.474, 0.055, 0.011),
                        (88, 0.415, 0.05, 0.0105), (118, 0.43, 0.098, 0.0135), (155, 0.42, 0.085, 0.013), (72, 0.374, 0.03, 0.009), (102, 0.372, 0.066, 0.011), (130, 0.368, 0.092, 0.0135), (170, 0.36, 0.07, 0.012),
                        (112, 0.318, 0.055, 0.0105), (145, 0.312, 0.08, 0.0125), (128, 0.268, 0.05, 0.0105), (165, 0.302, 0.05, 0.010), (48, 0.452, 0.026, 0.0075), (22, 0.468, 0.022, 0.007)):
        for s in (1, -1):
            if s < 0 and az > 172:
                continue
            t = math.radians(az * s + (4 * math.sin(7 * az + s))); d = np.array([math.sin(t), -math.cos(t), 0]); h = z + 0.006 * math.sin(3 * az + 2 * s)
            up = np.clip((h - 0.40) / 0.1, 0, 1); o = TC + d * 0.4 * (1 - 0.35 * up) + (0, 0, h + 0.42 * up)
            S.horn(o, TC + (0, 0, h - 0.085 * up) - o, L * (1 + 0.1 * math.sin(5 * az + 3 * s)), r, (0, 0.55, 0.32) if az > 80 else (0.1 * s, 0.25, 0.5))
    n = 60; Q = np.array([[np.interp(t, np.linspace(0, 1, 4), [p[i] for p in HIND]) for i in range(3)] for t in np.linspace(0, 1, n)])
    for y, phi, L, r in ((0.03, 14, 0.052, 0.0105), (0.025, 52, 0.05, 0.011), (0.075, 32, 0.075, 0.0125), (0.07, 78, 0.034, 0.0095), (0.125, 12, 0.08, 0.0125), (0.125, 56, 0.062, 0.0115), (0.172, 34, 0.078, 0.012), (0.165, 80, 0.042, 0.0095),
                        (0.0, 92, 0.028, 0.009), (-0.05, 74, 0.034, 0.0095), (0.1, 100, 0.028, 0.0085), (0.2, 62, 0.055, 0.0105), (0.21, 12, 0.062, 0.011), (-0.02, 34, 0.04, 0.0095)):
        for s in (1, -1):
            c = np.array([np.interp(y, Q[:, 1], Q[:, i]) for i in range(3)]); a = math.radians(phi * s + 3 * math.sin(40 * y + s)); d = np.array([math.sin(a), 0.55 * smoothstep(0.13, 0.22, y), math.cos(a)])
            S.horn(c + unit(*d) * 0.4, -d, L * (1 + 0.1 * math.sin(9 * y + 2 * s)), r, (0, 0.6, 0.18))


def add_belt(b, tree):
    headband(b, "belt", tree, TC, 0.243, 0.074, BELT, BELTD, "body", lift=0.013, n=72, slope=-0.032)
    # its buckle, a plate broader than the belt, and the stitches either side
    at = seen(tree, (0, -0.225, 0.211), (0, -1, 0)); w, h, r = 0.056, 0.043, 0.012; O = []
    for cx, cy, a0 in ((w - r, h - r, 0), (-w + r, h - r, 90), (-w + r, -h + r, 180), (w - r, -h + r, 270)):
        O += [(cx + r * math.cos(math.radians(a0 + t)), cy + r * math.sin(math.radians(a0 + t))) for t in (0, 30, 60, 90)]
    b.add("bucklerim", cutout(at, O, 0.0205, 0.018, 0.02), BELTD, "body", fuse=False, surface="leather")
    V, F = cutout(at, [(x * 0.92, y * 0.9) for x, y in O], 0.0255, 0.01, 0.014); u = (V[:, 0] / w + (V[:, 2] - 0.211) / h) * 0.5
    b.add("buckle", (V, F), None, "body", tint=ramp(u, [(-0.7, "#DB4274"), (0.1, BELT), (0.45, BELTL), (0.8, BELTL)]), fuse=False, surface="leather")
    rs = np.random.RandomState(4)
    for i in range(30):                                                    # the weave: short dark nicks all the way round
        t = math.radians(38 + 284 * (i + 0.5) / 30); d = np.array([math.sin(t), -math.cos(t), 0]); z = 0.243 - 0.032 * math.cos(t) + rs.uniform(-0.014, 0.014)
        q = seen(tree, TC + d * 0.11 + (0, 0, z), d); l = rs.uniform(0.008, 0.013); b.add(f"nick{i}", cutout(q, stroke([(-0.002, -l), (0.002, 0), (-0.001, l)], 0.0021), 0.0168, 0.004, 0.02), BELTD, "body", fuse=False, surface="leather")


def add_feet(b):
    for i, (y, x, r) in enumerate(((-0.13, 0.112, 0.037), (-0.045, 0.108, 0.026), (0.035, 0.105, 0.025), (0.11, 0.096, 0.024), (0.175, 0.068, 0.022))):
        cx = np.interp(y, [p[1] for p in HIND], [p[0] for p in HIND])
        for s in (1, -1):
            c = np.array([cx + s * x, y, 0]); f = unit(0.62 * s, -0.78, 0) if i == 0 else unit(s, -0.35, 0); q = np.array([-f[1], f[0], 0]); n = 4 if i == 0 else 3
            for j in range(n):
                a = (j - (n - 1) / 2) * (0.52 if i == 0 else 0.62); p = c + (f * math.cos(a) + q * math.sin(a)) * r * 1.0
                b.add(f"toe{i}{s}{j}", outward(ell(p + (0, 0, r * 0.26), (r * 0.32, r * 0.32, r * 0.27), sub=2)), PINK, "body", fuse=False, surface="shell")
            for j, (u, z, w) in enumerate(((0.0, 1.0, 0.36), (-0.42, 1.55, 0.2), (0.3, 1.62, 0.17)) if i == 0 else ((0.0, 1.05, 0.36),)):
                m = c + f * r * math.sqrt(max(1.03 - (z - 1.05) ** 2, 0.2)) * 0.98 + q * r * u * 0.7 + (0, 0, r * z); V, F = ell((0, 0, 0), (r * w, r * 0.12, r * w * 0.85), sub=2); M = np.stack([q, f, (0, 0, 1)], 1)
                b.add(f"pad{i}{s}{j}", outward((V @ M.T + m, F)), PINK if j == 0 else PINKD, "body", fuse=False, surface="shell")


def add_gloves(k):
    """The innards, one fist to an arm: a cuff, a great puffed mitt and its thumb over the top; a mesh of their own."""
    for s in (1, -1):
        c = np.array([0.15 * s, -0.232, 0.302]); m = np.array([s, 1, 1.0])
        k.add(f"mitt{s}", ell(c, (0.063, 0.061, 0.063), rot=(-12, 0, 0)), WHITE, "body", surface="skin")
        k.add(f"palm{s}", ell(c + (0.004 * s, 0.018, -0.03), (0.053, 0.05, 0.044)), WHITE, "body", surface="skin")
        k.add(f"thumb{s}", tube([c + np.array((-0.036, 0.02, -0.014)) * m, c + np.array((-0.041, -0.006, 0.014)) * m, c + np.array((-0.03, -0.036, 0.018)) * m], [0.026, 0.0325, 0.031], seg=14), WHITE, "body", surface="skin")
        k.add(f"cuff{s}", torus((0.151 * s, -0.182, 0.256), unit(0, -1, 0.35), 0.031, 0.0155, seg=24, rseg=10), WHITE, "body", surface="skin")
        q = lambda P, c=c, s=s: (P - c) * np.array([s, 1, 1.0])
        on = [f"mitt{s}", f"palm{s}", f"thumb{s}", f"cuff{s}"]
        k.paint(lambda P, q=q: 0.75 * inside(q(P)[:, 2] + 0.026, 0.024), SHADEW, on=on)
        def cleft(P, q=q):
            Q = q(P); a = np.min([np.linalg.norm(Q - np.array(t), axis=1) for t in spline([(-0.036, 0.02, -0.014), (-0.041, -0.006, 0.014), (-0.03, -0.036, 0.018)], n=12)], axis=0) - 0.0305
            e = (np.linalg.norm(Q / (0.063, 0.061, 0.063), axis=1) - 1) * 0.062; return 0.9 * inside(np.abs(a - e) - 0.0035, 0.004)
        k.paint(cleft, FOLD, on=on)
        k.paint(lambda P, q=q: 0.8 * inside(np.abs(q(P)[:, 2] + 0.034 - 0.35 * q(P)[:, 1]) - 0.0035, 0.004) * inside(q(P)[:, 1] + 0.012, 0.012), FOLD, on=on)
    k.build(voxel=0.0068, smooth=5, band=0.006, wband=0.03, name="gloves")


def cucumbrawl(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(k)
    whole = b.skin(VOXEL, 4); held = k.parts; k.parts = [p for p in held if not p["name"].startswith("arm")]; tree = b.skin(VOXEL, 4); k.parts = held
    add_spines(b, whole); add_belt(b, tree); add_feet(b)
    b.build(voxel=VOXEL, smooth=4, band=0.005, wband=0.03)
    body = k.surfaces[k.name]; add_gloves(k); k.surfaces[k.name] = body
    P, F, _ = body; tree = BVHTree.FromPolygons(P.tolist(), F); half = (0.0205, 0.0165)
    O = [(math.cos(a) * half[0], min(math.sin(a) * half[1], (0.42 + 0.42 * math.cos(a)) * half[1])) for a in np.linspace(0, 2 * math.pi, 36, endpoint=False)]
    def big(g):
        return [(x * g, y * g) for x, y in O]
    def iris(u, v):
        r = np.hypot(u / half[0], v / half[1]); C = ramp(r, [(0, "#FFC2D8"), (0.35, "#FF86B2"), (0.7, "#F74E8C"), (1, "#D22F6C")]); return C
    glint = [(0.2 * half[0] * math.cos(a) - 0.004, 0.24 * half[1] * math.sin(a) + 0.002) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
    def lay(state):
        for s in (1, -1):
            f = so.Face(tree, (0.044, -0.2, 0.4215), unit(0.42, -0.9, 0.12), s)
            so.eye(b, f, f"eye{s}", state, [(big(1.3), DARK, None, 0.003), (big(1.0), iris, "#F74E8C", 0.005), (glint, "#FFFFFF", None, 0.0065)], half, INKLINE if state in ("Shut", "Squeeze", "Smile") else DARK, brow=(0.25, 0.75), bone="body", line=0.34, fine=0.008, width=0.95)
    states(b, lay)
    k.export(out)


INKLINE = "#F4699A"

if __name__ == "__main__":
    cucumbrawl(*args())
