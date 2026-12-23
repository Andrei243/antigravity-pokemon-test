# Wugsextet (No. 2961 of our own, grown from Wugtrio) sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/wugsextet.py -- <the export's Wugsextet.glb> <out.glb>
#
# From its drawing: Wugtrio's three red garden eels become six, a tall ring of three behind and a low ring of three before (the new
# feature: the second ring): each a thick S of an eel with a dark fin down its back and a row of pale spots along either flank, a
# round head with a wide yellow bill whose lips run back in a smile under a pale round eye; two of them gape. They come up
# through a heap of dark wet mud on a skirt of sand, the Ground of its types. Each eel's middle line is traced in the drawing's
# pixels and set in an upright plane that looks where its face does, through its own head joint. The faces, which the drawing has in
# profile, are turned some way to the front camera; heads and eyes are larger than drawn, since there are twelve eyes to be seen.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, srgb, inside, unit, smoothstep, spline, outward, sibling, args
_gl = sibling("glacirune")
Bird, ramp = _gl.Bird, _gl.ramp
cutout = sibling("totemsight").cutout
Limb = sibling("anomalorex").Limb
so = sibling("somnarna")
caster = sibling("cerberhound").caster
states = sibling("raitenko").states
cling = sibling("prismaria").cling

RED, REDDK, REDLT, FIN, FINDK = "#C94A35", "#A23A2B", "#DB6A50", "#8E3225", "#742619"
YEL, YELDK, MAW, TONGUE, SPOT = "#E9B838", "#C28E24", "#5C201E", "#B4504A", "#EBCDA6"
MUD, MUDDK, MUDLT, SAND, SANDDK = "#5A4737", "#3D2F25", "#75604A", "#806A4D", "#65523B"
EYE, PUPIL, INK = "#F3EBDD", "#33201C", "#1C1413"
K, FOOT = 0.00107, 702
VOXEL = 0.0073
L, R = unit(-0.43, -0.9, 0), unit(0.965, -0.26, 0)

# (its bone, where its line passes at the bone's height, the way it looks, the line in the drawing's pixels from the mud up to the neck, the head's
# middle, how wide it gapes)
EELS = [
    ("head", (-0.032, 0.062), L, [(350, 545), (347, 470), (350, 400), (354, 345), (367, 295), (388, 248), (404, 200), (407, 155), (398, 118), (376, 97)], (350, 102), 0.9),
    ("headL", (-0.172, 0.064), L, [(262, 545), (243, 480), (239, 430), (246, 385), (260, 340), (271, 300), (273, 258), (262, 222), (240, 203)], (212, 206), 0.0),
    ("headR", (0.142, 0.086), R, [(535, 545), (518, 480), (508, 430), (494, 385), (481, 340), (475, 295), (477, 250), (487, 215), (508, 195)], (537, 194), 0.0),
    ("head4", (-0.196, -0.066), L, [(238, 640), (222, 590), (212, 545), (214, 500), (227, 455), (236, 415), (230, 380), (207, 361)], (178, 371), 0.75),
    ("head5", (0.068, -0.112), L, [(428, 650), (432, 600), (442, 555), (463, 515), (485, 475), (497, 435), (492, 402), (470, 385)], (442, 394), 0.0),
    ("head6", (0.256, -0.056), R, [(572, 630), (590, 585), (610, 545), (613, 500), (603, 455), (592, 415), (591, 375), (608, 347)], (638, 350), 0.0),
]
JOINT = {"head": 0.496, "headL": 0.384, "headR": 0.4, "head4": 0.272, "head5": 0.24, "head6": 0.32}
HEAD = np.array([0.058, 0.0475, 0.05])                                             # a head's half length, half width, half height


class Eel:
    def __init__(self, i, bone, at, look, line, head, gape):
        self.i, self.bone, self.F, self.gape = i, bone, look, gape
        self.S = np.cross(look, (0, 0, 1.0)); self.S = self.S if self.S @ np.array([0.522, -0.853, 0]) > 0 else -self.S      # its flank the camera sees
        sg = -1 if look is L else 1; X, Y = np.array(line, float).T; Z = (FOOT - Y) * K; x0 = np.interp(JOINT[bone], Z, X)
        put = lambda x, y: np.array([*at, 0.0]) + look * sg * (x - x0) * K + np.array([0, 0, (FOOT - y) * K])
        self.H = put(*head) + look * 0.006; self.P = [put(x, y) for x, y in line] + [self.H]
        r = np.interp(np.linspace(0, 1, len(self.P)), [0, 0.3, 0.7, 1], [0.0475, 0.0465, 0.0425, 0.041])
        self.limb = Limb(self.P, r, r * 0.98, self.S)
        t = np.arange(90) / 89.0; self.split = float(np.interp(JOINT[bone], self.limb.P[:, 2][:60], t[:60]))
        self.U = np.array([0, 0, 1.0]); q = math.radians(-7); self.D = look * math.cos(q) + self.U * math.sin(q); self.V = np.cross(np.cross(self.D, self.U), self.D)
        self.back = 90.0 if (self.limb.at(90, 0.5) - self.limb.P[45]) @ look < 0 else -90.0

    def h(self, f, s, u):
        """A place about the head: forward, to the camera's flank, up."""
        return self.H + self.D * f + self.S * s + self.V * u


def add_eel(b, e):
    n = e.i; g = e.gape; t = np.linspace(0, 1, 40); k = max(int(e.split * 39), 4)
    r = np.interp(t, np.arange(90) / 89.0, e.limb.rn); C = e.limb.at(0, t) * 0 + np.stack([np.interp(t, np.arange(90) / 89.0, e.limb.P[:, c]) for c in range(3)], 1)
    o = max(int((C[:, 2] < 0.092).sum()) - 1, 0); b.add(f"trunk{n}", tube(C[o:k + 1], r[o:k + 1], seg=20, per=2), RED, "body"); b.add(f"neck{n}", tube(C[k:], r[k:], seg=20, per=2), RED, e.bone)
    V, F = ell((0, 0, 0), HEAD, sub=4); M = np.stack([e.D, e.S, e.V], 1); taper = 1 - 0.2 * np.clip(V[:, 0] / HEAD[0], 0, 1) ** 1.5
    V[:, 1] *= taper; V[:, 2] *= taper; b.add(f"skull{n}", outward((V @ M.T + e.H, F)), RED, e.bone); b.add(f"cheek{n}", outward(((lambda W: (W[0] @ M.T + e.h(0.022, 0, -0.018), W[1]))(ell((0, 0, 0), (0.038, 0.038, 0.024), sub=3)))), RED, e.bone)

    # The bill: a broad flat upper half with its nostrils, a lower one let down where it gapes, and the lips that run back under the eye
    def bill(name, pts, wide, high, lift, tone):
        L_ = Limb(pts, high, wide, e.V, n=40); V, F = L_.solid(nt=18, na=22); z = (V - e.H) @ e.V; b.add(f"{name}{n}", (V, F), None, e.bone, tint=ramp(z - lift, tone), fuse=False, surface="shell")
    dr = 0.021 * g; bill("upper", [e.h(0.02, 0, -0.006 + dr * 0.3), e.h(0.05, 0, -0.005 + dr * 0.35), e.h(0.078, 0, -0.009 + dr * 0.5), e.h(0.096, 0, -0.0135 + dr * 0.6), e.h(0.102, 0, -0.0155 + dr * 0.6)], [0.03, 0.0345, 0.0325, 0.022, 0.003], [0.013, 0.0145, 0.0115, 0.0085, 0.002], -0.012, [(-0.012, YELDK), (0.0, YEL), (0.02, "#F2CB55")])
    bill("lower", [e.h(0.018, 0, -0.021), e.h(0.048, 0, -0.0245 - dr * 0.55), e.h(0.075, 0, -0.027 - dr * 0.95), e.h(0.09, 0, -0.0275 - dr * 1.1), e.h(0.095, 0, -0.027 - dr * 1.1)], [0.03, 0.033, 0.028, 0.0175, 0.003], [0.0085, 0.0085, 0.0075, 0.006, 0.002], -0.03, [(-0.02, YELDK), (0.004, YEL)])
    bill("maw", [e.h(0.014, 0, -0.016), e.h(0.05, 0, -0.0165 - dr * 0.05), e.h(0.074, 0, -0.018 - dr * 0.15), e.h(0.084, 0, -0.019 - dr * 0.2)], [0.028, 0.0315, 0.026, 0.004], np.array([0.006, 0.0062, 0.0056, 0.002]) * (1 + g * 1.3), 0.0, [(-1, MAW), (1, MAW)])
    if g:
        bill("tongue", [e.h(0.02, 0, -0.024), e.h(0.05, 0, -0.026 - dr * 0.2), e.h(0.07, 0, -0.03 - dr * 0.45)], [0.012, 0.0165, 0.004], [0.005, 0.006, 0.002], 0.0, [(-1, TONGUE), (1, TONGUE)])
    for s in (1, -1):
        b.add(f"nostril{n}{s}", ell(e.h(0.074, 0.0125 * s, 0.0025 + dr * 0.5), (0.0036, 0.0036, 0.0036), sub=2), "#6B4A12", e.bone, fuse=False)


def add_lips(b, e, tree):
    """The yellow line of the smile over the cheek, and the pale spots and the fin along the whole eel."""
    n = e.i
    for s in (1, -1):
        Q = []
        for f, u in ((0.047, -0.0165), (0.03, -0.0175), (0.012, -0.0165), (-0.004, -0.0105), (-0.014, -0.0025)):
            o = e.h(f, 0, u); h = tree.ray_cast(tuple(o + e.S * s * 0.06), tuple(-e.S * s)); Q.append((np.array(h[0]) if h[0] is not None else o + e.S * s * 0.04) + e.S * s * 0.0012)
        b.add(f"lip{n}{s}", outward(tube(Q, [0.0088, 0.0082, 0.0072, 0.006, 0.0042], seg=10, per=5)), YEL, e.bone, fuse=False, surface="shell")
    r0 = 0.045; at = lambda sd: (lambda u, v, l: e.limb.at(e.back * 0.27 if sd > 0 else 180 - e.back * 0.27, v, l) * 0 + e.limb.at((e.back * 0.27 if sd > 0 else 180 - e.back * 0.27) + np.degrees(np.asarray(u) / r0), v, l))
    long = float(np.linalg.norm(np.diff(e.limb.P, axis=0), axis=1).sum()); rs = np.random.RandomState(20 + n)
    for sd in (1, -1):
        d = 0.075 if n < 3 else 0.09; j = 0
        while d < long * 0.86:
            big = (1.0, 0.62, 0.82)[j % 3] * rs.uniform(0.92, 1.08); h = 0.0135 * big; w = 0.0064 * (0.7 + 0.3 * big)
            O = [(w * math.cos(q), (d + h * math.sin(q)) / long) for q in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
            P, F = cutout(at(sd), O, 0.0034, 0.0075, 0.02); b.add(f"spot{n}{sd}{j}", (P, F), SPOT, "body", fuse=False); d += h * 2 + 0.0115; j += 1
    m = 44; t = np.linspace(0.05, 0.905, m); base, top = e.limb.at(e.back, t, -0.006), e.limb.at(e.back, t, 0.017 * np.interp(t, [0.05, 0.15, 0.8, 0.905], [0.7, 1, 1, 0.05]) + 0.0005 * np.sin(np.arange(m) * 1.7))
    w = e.S * 0.0072; V = np.stack([base + w, top + w * 0.42, top - w * 0.42, base - w], 1).reshape(-1, 3); F = [[i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j] for i in range(m - 1) for j in range(4)] + [[3, 2, 1, 0], [m * 4 - 4 + j for j in range(4)]]
    C = np.tile(np.array([srgb(FINDK), srgb(FIN), srgb(FIN), srgb(FINDK)]), (m, 1)); b.add(f"fin{n}", outward((V, F)), None, "body", tint=C, fuse=False)


def add_mound(b, E):
    """The heap of wet mud on its skirt of sand, a mesh of its own on the ground."""
    rs = np.random.RandomState(5); B = [((0.0, 0.015, 0.03), (0.2, 0.145, 0.125)), ((-0.02, 0.05, 0.1), (0.1, 0.075, 0.115))]
    for i in range(24):
        a = 2 * math.pi * i / 24 * 2.0 + rs.uniform(-0.2, 0.2); q = 0.92 if i < 12 else 0.6; z = 0.05 if i < 12 else 0.115
        B.append(((0.205 * q * math.cos(a), 0.01 + 0.15 * q * math.sin(a), z + rs.uniform(-0.012, 0.015)), np.array([0.05, 0.043, 0.036]) * rs.uniform(0.75, 1.2)))
    for e in E:                                                             # thrown up in a torn ring about each eel's foot
        o = e.P[0]
        for j in range(7):
            a = 2 * math.pi * j / 7 + e.i; z = max(o[2] + rs.uniform(-0.012, 0.026), 0.04); B.append(((o[0] + 0.05 * math.cos(a), o[1] + 0.047 * math.sin(a), z), np.array([0.026, 0.023, 0.032]) * rs.uniform(0.85, 1.2)))
        B.append(((o[0] * 0.96, o[1] * 0.96, 0.0), (0.098, 0.09, o[2] * 1.02)))
    flat = lambda q: (np.maximum(q[0], (-9, -9, 0.001)), q[1])
    for i, (c, r) in enumerate(B):
        b.add(f"mud{i}", flat(ell(c, r, rot=(0, 0, rs.uniform(-40, 40)), sub=3)), MUD, "root")
    for i in range(11):
        a = 2 * math.pi * (i + rs.uniform(-0.2, 0.2)) / 11; b.add(f"sand{i}", flat(ell((0.022 + 0.222 * math.cos(a), -0.01 + 0.17 * math.sin(a), 0.017), (rs.uniform(0.062, 0.088), rs.uniform(0.055, 0.075), rs.uniform(0.028, 0.044)), rot=(0, 0, math.degrees(a)), sub=3)), SAND, "root")
    b.add("sandbed", flat(ell((0.022, -0.01, 0.012), (0.255, 0.195, 0.034), sub=4)), SAND, "root")
    n1 = lambda P, f, s: np.sin(P[:, 0] * f + s) * np.sin(P[:, 1] * f * 1.13 + 2 * s) + np.sin(P[:, 2] * f * 1.4 + P[:, 0] * f * 0.6 + s)
    D = [(np.array(c), np.array(r)) for c, r in B[2:] if r[2] < 0.06]
    def cleft(P):
        d = np.sort(np.stack([(np.sqrt((((P - c) / r) ** 2).sum(1)) - 1) * r.min() for c, r in D], 1), axis=1); return inside(d[:, 1] - d[:, 0] - 0.004, 0.004) * inside(d[:, 0] - 0.012, 0.004)
    b.paint(lambda P: 0.8 * cleft(P) * (P[:, 2] > 0.03), MUDDK, on=["mud"]); b.paint(lambda P: 0.55 * smoothstep(0.7, 1.35, n1(P, 60, 1.0)), MUDLT, on=["mud"])
    b.paint(lambda P: 0.7 * smoothstep(0.35, 1.0, n1(P, 95, 2.2)), SANDDK, on=["sand"]); b.paint(lambda P: 0.6 * smoothstep(0.02, 0.004, P[:, 2]), SANDDK, on=["sand"])
    b.build(voxel=0.0104, smooth=3, band=0.007, name="mound")


def wugsextet(src, out):
    k = Kit(src, coat="scales"); b = Bird(k); E = [Eel(i, *q) for i, q in enumerate(EELS)]
    for e in E:
        add_eel(b, e)
    tree = b.skin(VOXEL)
    for e in E:
        # one eel's own skin, so that no ray meets its neighbour: paler along its throat side, darker by the mud
        add_lips(b, e, tree)
    b.paint(lambda P: 0.55 * smoothstep(0.3, 0.14, P[:, 2]), REDDK)
    for e in E:
        o = e.H; b.paint(lambda P, o=o, e=e: 0.6 * inside(np.linalg.norm(P - o - e.V * 0.052 - e.D * 0.004, axis=1) - 0.018, 0.012), REDLT)
    loose = [p for p in k.parts if not p["fuse"]]; ob = b.build(voxel=VOXEL, smooth=4, band=0.006, wband=0.055); cling(b, ob, loose, ("spot", "fin"))
    P, F, _ = k.surfaces[k.name]; T = BVHTree.FromPolygons(P.tolist(), F); places = []
    for e in E:
        for s in (1, -1):
            d = unit(*(e.D * 0.52 + e.S * 0.8 * s + e.V * 0.36)); h = T.ray_cast(tuple(e.H + d * 0.075), tuple(-d)); p = np.array(h[0]); f = so.Face(T, p, d, 1)
            f.x = unit(*(-e.D + d * (e.D @ d))); f.y = np.cross(f.n, f.x); f.y = f.y if f.y[2] > 0 else -f.y
            f.at = caster(T, lambda u, v, f=f: (f.p + f.x * u + f.y * v + f.n * 0.02, -f.n)); places.append((e, s, f))
    r = 0.0148; ring = lambda q, c=(0, 0): so.oval(q, q, c, n=20)
    def lay(state):
        for e, s, f in places:
            layers = [(ring(r * 1.2), INK, None, 0.0022), (ring(r), EYE, None, 0.0036), (ring(r * 0.66, (r * -0.16, -r * 0.05)), PUPIL, None, 0.005), (ring(r * 0.22, (r * -0.02, r * 0.26)), "#FFFFFF", None, 0.0062)]
            so.eye(b, f, f"eye{e.i}{s}", state, layers, (r, r), INK, brow=(0.3, -0.5), bone=e.bone, line=0.42, fine=0.012, width=1.0)
    states(b, lay)
    add_mound(b, E)
    k.export(out)


if __name__ == "__main__":
    wugsextet(*args())
