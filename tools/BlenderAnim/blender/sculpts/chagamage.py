# Chagamage (No. 3013 of our own, grown from Sinistcha) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/chagamage.py -- <the export's Chagamage.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/3013-Chagamage.jpg) and its three views: Sinistcha's bowl become an old
# iron kettle, rusted, studded, grown over with moss and ivy, on a root for one leg and rusty stubs for the rest; its brew
# shines out of the lifted lid, runs from the spout and burns through its side as a face; vines climb the hoop of its handle,
# and Sinistcha's whisk floats over it in a ghost's light. It hovers, as the game's own does.
# Written straight in the drawing's own pixels (px) and turned as a whole toward the front camera (Turned).
# To be imported: Turned (a Bird that turns all it is given), blot (a torn patch on any skin), round_at (places round a turned body).
# Joints: body (0, 0, 0.204), head (0, 0, 0.244), arm (0.06, -0.02, 0.244).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, lathe, slab, torus, srgb, unit, spline, frames, smoothstep, inside, outward, sibling, args

g = sibling("glacirune"); Bird, ramp = g.Bird, g.ramp
cutout = sibling("totemsight").cutout
pp = sibling("pyropaladin"); sheen, brush = pp.sheen, pp.brush
_sy = sibling("sylvanshade"); _sy.BARKDK, _sy.BARK, _sy.BARKLT = "#3C321F", "#685B3C", "#8E8058"       # its wood in this one's colours
bough, steam = _sy.bough, sibling("urngeist").lick
noise = sibling("galleonghast").noise
leaf_on = sibling("alpicorn").leaf_on
claw = sibling("kirinine").lick
states = sibling("raitenko").states
ease = sibling("aurelias").ease

IRON, IRONT = "#4C4B47", ("#2F2E2B", "#4C4B47", "#77756E")
RUST, RUSTT, RUSTDK = "#6C4529", ("#38241A", "#5E3E28", "#84593A"), "#4A3222"
MOSS, MOSSDK, MOSSLT, SOCKET = "#667634", "#465322", "#82934A", "#1E211C"
VINE, LEAFB, IVY = "#5C5338", ("#45381F", "#6F5D38", "#8C7A50"), ("#27401F", "#426A33", "#6C9450")
LIT, LITC, LITDK, STEAM = "#5CF06C", "#C8FF94", "#2FCF58", "#A8F2B2"
GLOW = (0.25, 0.7, 0.3)
K = 0.0006
TURN = math.radians(21)


def px(X, Y, y=0.0):
    return np.array([(X - 545) * K, y, 0.061 + (938 - Y) * K])


zz = lambda Y: 0.061 + (938 - Y) * K


class Turned(Bird):
    """All that is handed over is turned about the upright axis by an angle: the thing is written facing straight ahead."""
    def __init__(self, k, angle, **kw):
        super().__init__(k, **kw); c, s = math.cos(angle), math.sin(angle); self.R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])

    def out(self, V):
        return (np.asarray(V, float) @ self.R.T) * self.s + self.o

    def back(self, P):
        return ((np.asarray(P, float) - self.o) / self.s) @ self.R


# ==== the kettle ===============================================================================================================
PROF = [(0.0, 0.112), (0.062, 0.114), (0.105, 0.128), (0.137, 0.156), (0.153, 0.196), (0.158, 0.236), (0.152, 0.272), (0.133, 0.306), (0.107, 0.329), (0.098, 0.336)]


def round_at(tree, zc=0.232):
    """Places round the kettle: metres round it from its front at its widest, a height, a lift along the skin's own normal."""
    def at(u, z, l):
        P = []
        for a, h, e in zip(np.ravel(u), np.ravel(z), np.ravel(np.broadcast_to(l, np.shape(u)))):
            d = np.array([math.sin(a / 0.158), -math.cos(a / 0.158), 0]); o = np.array([0, 0, zc + (h - zc) * 0.35]); q = d * 0.4 + (0, 0, h) - (o * (1, 1, 0))
            t = tree.ray_cast(Vector(q), Vector(unit(*(np.array([0, 0, zc + (h - zc) * 0.55]) - q)))); p, n = (np.array(t[0]), np.array(t[1])) if t[0] is not None else (d * 0.15 + (0, 0, h), d); P.append(p + n * e)
        return np.array(P)
    return at


def add_kettle(b):
    P = spline([(r, z, 0) for r, z in PROF], per=5)[:, :2]; b.add("pot", lathe((0, 0, 0), (0, 0, 1), [(max(r, 0), z) for r, z in P] + [(0, 0.336)], seg=56), IRON, "body")
    b.add("spout", tube([px(330, 650), px(272, 615), px(232, 555), px(207, 500)], [0.062, 0.05, 0.034, 0.029], seg=22), IRON, "body")
    # rust in patches, its rim dark; light on the shoulder; the foot under the seam darker
    n = lambda P: noise(P, 1.25, 0.6) * 0.8 + noise(P, 3.6, 2.0) * 0.22
    b.paint(lambda P: 0.55 * smoothstep(0.27, 0.33, P[:, 2]), IRONT[2]); b.paint(lambda P: 0.6 * smoothstep(0.17, 0.13, P[:, 2]), IRONT[0])
    b.paint(lambda P: 0.4 * smoothstep(0.1, 0.5, noise(P, 4.0, 1.0)), "#3A3936"); b.paint(lambda P: smoothstep(0.34, 0.44, n(P)), RUSTDK); b.paint(lambda P: smoothstep(0.42, 0.56, n(P)), RUST)
    b.paint(lambda P: inside(np.abs(P[:, 2] - 0.158) - 0.0022, 0.0022) * (np.hypot(P[:, 0], P[:, 1]) > 0.1), "#22211F")


def iron(b, name, shape, bone="body", tones=IRONT, rust=0.0):
    V, F = outward(shape); C = sheen(V, F, tones); q = smoothstep(0.3 - rust, 0.5 - rust, noise(V, 2.6, 2.0))[:, None]; b.add(name, (V, F), None, bone, tint=C * (1 - q) + sheen(V, F, RUSTT) * q, fuse=False, surface="metal")


def lit(b, name, shape, colour, bone="body", glow=GLOW):
    V, F = outward(shape); b.add(name, (V, F), None if callable(colour) else colour, bone, tint=colour(V) if callable(colour) else None, fuse=False, glow=glow, surface="skin")


def add_mouth_of_it(b):
    """The rim, the brew that stands in it with its bubbles, the lid lifted off it, the spout's lip and what runs from it."""
    iron(b, "rim", lathe((0, 0, 0), (0, 0, 1), [(0.09, 0.326), (0.108, 0.326), (0.113, 0.334), (0.113, 0.346), (0.106, 0.354), (0.095, 0.354), (0.09, 0.348), (0.09, 0.326)], seg=48))
    lit(b, "brew", lathe((0, 0, 0), (0, 0, 1), [(0, 0.33), (0.094, 0.33), (0.094, 0.35), (0.06, 0.357), (0, 0.36)], seg=36), lambda V: ramp(np.hypot(V[:, 0], V[:, 1]) / 0.094, [(0, LITC), (0.6, "#7DF47C"), (1, LITDK)]))
    for i, (x, y, r) in enumerate(((-0.055, -0.052, 0.015), (-0.02, -0.072, 0.012), (-0.03, -0.045, 0.018), (0.012, -0.066, 0.014), (0.045, -0.063, 0.011), (-0.075, -0.02, 0.012), (0.0, -0.045, 0.012))):
        lit(b, f"bubble{i}", ell((x, y, 0.354), (r, r, r * 0.85), sub=2), lambda V: ramp((V[:, 2] - V[:, 2].min()) / np.ptp(V[:, 2]), [(0, LITDK), (0.5, LIT), (0.9, "#E8FFC8")]))
    d = unit(0.27, -0.03, 1); c = np.array([0.012, 0.022, 0.386]); iron(b, "lid", lathe(c, d, [(0, -0.008), (0.088, -0.008), (0.094, -0.003), (0.094, 0.006), (0.087, 0.0095), (0.074, 0.0095), (0.071, 0.013), (0.045, 0.02), (0, 0.023)], seg=44), "head", rust=0.05)
    iron(b, "knobneck", lathe(c + d * 0.018, d, [(0, 0), (0.02, 0), (0.013, 0.008), (0.012, 0.02), (0, 0.02)], seg=18), "head"); iron(b, "knob", ell(c + d * 0.048, (0.0185, 0.0185, 0.017), sub=3), "head")
    o, w = px(203, 491), unit(-0.42, 0, 1); iron(b, "lip", torus(o, w, 0.0285, 0.0085, seg=26, rseg=9), rust=0.0); lit(b, "spoutbrew", lathe(o, w, [(0, -0.01), (0.026, -0.01), (0.026, 0.001), (0, 0.004)], seg=20), LIT)
    e = unit(-0.5, -0.86, 0); p = o + e * 0.03 + (0, 0, 0.0)
    for i, (t, L, r) in enumerate(((0.0, 0.088, 0.0072), (0.95, 0.05, 0.0062), (-0.8, 0.036, 0.0058))):
        a = np.array([math.cos(t) * e[0] - math.sin(t) * e[1], math.sin(t) * e[0] + math.cos(t) * e[1], 0]); q = o + a * 0.031; lit(b, f"run{i}", tube([o + a * 0.017 + (0, 0, 0.004), q + (0, 0, 0.009), q + a * 0.009 - (0, 0, 0.008), q + a * 0.008 - (0, 0, L * 0.6), q + a * 0.008 - (0, 0, L)], [r, r * 1.05, r, r * 0.8, r * 1.25], seg=9, per=4), lambda V: ramp((o[2] - V[:, 2]) / 0.08, [(0, LITC), (0.4, LIT), (1, LITDK)]))


HOOP = [(362, 482), (338, 400), (318, 318), (330, 222), (400, 140), (500, 104), (590, 104), (680, 138), (745, 215), (760, 310), (748, 390), (733, 465)]


def add_handle(b):
    P = [px(X, Y, 0.0) for X, Y in HOOP]; L = spline(P, n=80); V, F = tube(P, [0.0155] * len(P), seg=14, per=6); iron(b, "hoop", (V, F), rust=0.08)
    for s, X, Y in ((-1, 362, 484), (1, 735, 474)):
        c = px(X, Y); iron(b, f"lug{s}", hull([c + (x, y, z) for y in (-0.021, 0.021) for x, z in ((-0.02, -0.035), (0.02, -0.035), (-0.023, 0.0), (0.023, 0.0), (-0.012, 0.024), (0.012, 0.024))])); iron(b, f"bolt{s}", lathe(c + (0, -0.018, 0), (0, -1, 0), [(0, 0), (0.0125, 0), (0.0125, 0.009), (0.0, 0.012)], seg=12), tones=RUSTT)
    # two vines climb it, and what leaves they still have
    T, A, B = frames(L); n = 0
    for v, (t0, t1, turns, ph) in enumerate(((0.05, 0.9, 6.0, 0.3), (0.2, 0.99, 4.4, 2.6))):
        t = np.linspace(t0, t1, 52); j = (t * 79).astype(int); a = ph + turns * 2 * math.pi * (t - t0) / (t1 - t0) + 0.5 * np.sin(t * 31 + v); r = 0.02 + 0.007 * np.clip(np.sin(t * 23 + 2 * v), 0, 1); Q = L[j] + A[j] * (np.cos(a) * r)[:, None] + B[j] * (np.sin(a) * r)[:, None]
        V, F = tube(Q[::2], [0.0058] * 26, seg=7, per=2); b.add(f"vine{v}", outward((V, F)), None, "body", tint=np.clip(srgb(VINE) * (0.85 + 0.5 * np.clip(noise(V, 6), -1, 1))[:, None], 0, 1), fuse=False, surface="leaf")
    for i, (t, s, L_, dx, dz) in enumerate(((0.1, -1, 0.05, -0.3, -1), (0.2, -1, 0.045, 0.7, 0.2), (0.27, 1, 0.045, 0.8, -0.5), (0.34, -1, 0.055, -1, -0.1), (0.43, -1, 0.045, -0.3, 1), (0.46, 1, 0.058, 0.25, -1), (0.6, 1, 0.05, 0.2, -1), (0.7, -1, 0.06, 0.95, 0.4), (0.8, -1, 0.055, 1, -0.1), (0.86, 1, 0.045, -0.5, -0.9))):
        p = L[int(t * 79)] + np.array([0, -0.006, 0]); d = unit(dx, -0.25, dz); f = unit(0.25, -1, 0.3); f = unit(*(f - d * (f @ d))); s_ = np.cross(d, f) * L_ * (0.22 if i % 2 else -0.22); W = np.array([0.0022, 0.0028, 0.0125, 0.0165, 0.0135, 0.0065, 0.0008]) * L_ / 0.05
        (V, F), q, u, k = g.vane(spline([p, p + d * L_ * 0.4 + s_ * 0.5 + f * 0.003, p + d * L_ * 0.85 + s_ * 0.8 + f * 0.006, p + d * L_ * 1.35 + s_ * 0.3 - f * 0.006], n=7), W, W * (1, 1, 0.8, 1.05, 0.75, 1, 1), f, 0.006)
        b.add(f"dry{i}", (V, F), None, "body", tint=ramp(q, [(0, LEAFB[0]), (0.5, LEAFB[1]), (1, LEAFB[2])]) * np.where(u < -0.5, 0.75, 1.0)[:, None], fuse=False, surface="leaf")


def add_legs(b):
    # the root: a stump that parts into toes
    c = px(392, 850, -0.062) * (1, 1, 1); b.add("stump", outward(tube([c + (0.012, 0.012, 0.03), c, c + (-0.006, -0.008, -0.022)], [0.034, 0.03, 0.029], seg=12, per=3)), "#5E5338", "body", fuse=False, surface="leaf")
    for i, (a, L, r) in enumerate(((-118, 0.095, 0.0125), (-72, 0.085, 0.0135), (-30, 0.07, 0.0135), (12, 0.062, 0.012), (55, 0.055, 0.0115), (150, 0.05, 0.012))):
        w = math.radians(a); d = np.array([math.sin(w), -math.cos(w), 0]); e = np.array([-d[1], d[0], 0]) * (0.012 if i % 2 else -0.012); z0 = 0.078
        bough(b, f"toe{i}", [c + d * 0.008 - (0, 0, 0.004), c * (1, 1, 0) + d * 0.034 + (0, 0, 0.093), c * (1, 1, 0) + d * L * 0.7 + e + (0, 0, z0 + 0.004), c * (1, 1, 0) + d * L + (0, 0, z0 - 0.004)], [r * 1.5, r * 1.15, r * 0.9, r * 0.55], "body", seed=i + 3, n=14, seg=8)
    # the rusty stubs, each splayed, pegs through the near one
    for i, (X, y, dx, dy) in enumerate(((672, -0.062, 0.55, -0.34), (455, 0.075, -0.32, 0.6), (650, 0.072, 0.4, 0.55))):
        p = px(X, 838, y); q = np.array([p[0] + dx * 0.05, p[1] + dy * 0.05, 0.069]); d = unit(*(q - p)); L = np.linalg.norm(q - p); iron(b, f"stub{i}", lathe(p, d, [(0, -0.012), (0.026, -0.012), (0.0255, L * 0.45), (0.0215, L * 0.5), (0.0195, L - 0.002), (0.016, L - 0.004), (0, L - 0.004)], seg=16), tones=RUSTT)
        if i == 0:
            for j, (t, e, l) in enumerate(((0.4, unit(0.9, -0.35, 0.45), 0.06), (0.62, unit(-0.8, -0.5, 0.05), 0.044))):
                iron(b, f"peg{j}", tube([p + d * L * t, p + d * L * t + e * l], [0.0095, 0.0085], seg=8, per=2), tones=RUSTT)


# ==== what grows on it =========================================================================================================
def blot(c, rx, rz, seed, n=22, deep=0.3):
    """A torn patch's outline about c."""
    rs = np.random.RandomState(seed); t = np.linspace(0, 2 * math.pi, n, endpoint=False); r = 1 + deep * (np.where(np.arange(n) % 2, 0.5, -0.5) * rs.uniform(0.3, 1.3, n)) + 0.16 * np.sin(2 * t + seed) + 0.1 * np.sin(3 * t + 2 * seed)
    return [(c[0] + rx * q * math.cos(a), c[1] + rz * q * math.sin(a)) for a, q in zip(t, r)]


def add_growth(b, tree):
    at = round_at(tree); u = lambda X: (X - 600) * K                                                # u: metres round from the face's middle
    for i, (c, rx, rz, sd) in enumerate((((-0.092, 0.324), 0.034, 0.018, 1), ((0.098, 0.316), 0.052, 0.022, 2), ((0.158, 0.285), 0.028, 0.03, 12), ((-0.118, 0.182), 0.036, 0.04, 3), ((0.142, 0.165), 0.032, 0.036, 4), ((-0.05, 0.138), 0.045, 0.016, 5), ((0.075, 0.136), 0.036, 0.013, 6), ((0.21, 0.25), 0.03, 0.05, 7), ((0.42, 0.215), 0.06, 0.06, 8), ((-0.2, 0.3), 0.04, 0.022, 9), ((0.31, 0.3), 0.06, 0.02, 10), ((0.48, 0.145), 0.05, 0.02, 11))):
        V, F = cutout(at, blot(c, rx, rz, sd), 0.0055, 0.01, 0.016); m = smoothstep(-0.4, 0.5, noise(V, 5.0, sd))[:, None]; b.add(f"moss{i}", (V, F), None, "body", tint=srgb(MOSSDK) * (1 - m) + srgb(MOSS if i % 3 else MOSSLT) * m, fuse=False, surface="leaf")

    rs = np.random.RandomState(5); n = 0
    for (a, z, w, h, count, size) in ((-0.112, 0.196, 0.034, 0.028, 7, 0.036), (0.175, 0.225, 0.032, 0.052, 9, 0.038), (0.165, 0.302, 0.03, 0.012, 4, 0.036), (0.42, 0.225, 0.06, 0.058, 13, 0.042), (-0.205, 0.262, 0.03, 0.03, 4, 0.036)):
        for j in range(count):
            q = 2.4 * j; r = math.sqrt((j + 0.5) / count); p = at([a + w * r * math.cos(q)], [z + h * r * math.sin(q)], [0.004])[0]; d = np.array([rs.uniform(-0.6, 0.6), rs.uniform(-0.6, 0.6), -1.0 + 0.5 * (j % 3 == 0)])
            leaf_on(b, f"ivy{n}", tree, p, d, size * rs.uniform(0.85, 1.15), size * 0.82, 0.006 + 0.003 * (j % 3), IVY, "body", curl=0.012, n=6, thick=0.005, tone=rs.uniform(0.85, 1.15)); n += 1
    # studs in two staggered rows about the shoulder
    for r, (z, off) in enumerate(((0.306, 0.0), (0.287, 0.5))):
        for j in range(20):
            a = (-0.12 + 0.0262 * (j + off)) if j < 10 else (0.27 + 0.03 * (j - 10 + off)); p = at([a], [z], [0.0])[0]; iron(b, f"stud{r}{j}", ell(p, (0.0072,) * 3, sub=1))
    # twigs that cling to the spout
    for i, P in enumerate(([(262, 470, -0.03), (250, 510, -0.04), (262, 560, -0.052), (240, 610, -0.05), (232, 660, -0.03)], [(248, 520, -0.042), (290, 540, -0.056), (330, 590, -0.07)], [(255, 575, -0.052), (222, 580, -0.04), (190, 572, -0.03)], [(285, 460, 0.0), (262, 500, 0.02), (270, 560, 0.044), (250, 640, 0.045)], [(238, 612, -0.05), (268, 660, -0.062), (262, 712, -0.05)])):
        Q = [px(*p) for p in P]; b.add(f"twig{i}", outward(tube(Q, [0.0035] + [0.0058] * (len(Q) - 2) + [0.0025], seg=7, per=4)), VINE, "body", fuse=False, surface="leaf")


# ==== its face =================================================================================================================
TOP = [(430, 565), (440, 598), (462, 612), (456, 640), (488, 668), (508, 692), (522, 666), (540, 702), (576, 712), (590, 684), (612, 707), (628, 688), (645, 713), (668, 701), (690, 670), (701, 691), (720, 660), (737, 640), (730, 616), (749, 600), (752, 568)]
LOW = [(766, 566), (770, 600), (752, 628), (760, 652), (738, 690), (724, 712), (714, 702), (692, 740), (668, 724), (645, 750), (622, 730), (606, 756), (584, 732), (566, 752), (540, 728), (514, 732), (500, 706), (476, 696), (468, 670), (442, 652), (438, 622), (423, 594)]
AL = [(-1.0, -0.72), (-0.55, 0.0), (0.0, 0.5), (0.5, 0.78), (0.95, 0.62), (1.05, 0.1), (0.75, -0.55), (0.2, -0.95), (-0.45, -1.0)]


def add_face(b, tree):
    at = round_at(tree); q = lambda P: [((X - 599) * K * 1.06, zz(Y) + 0.004) for X, Y in P]
    b.add("grindark", cutout(at, [(u * 1.0, z - 0.0055 - 0.0055 * (1 - abs(u) / 0.115)) for u, z in q(LOW[1:-1][::-1])] + [(u, z + 0.003) for u, z in q(TOP[1:-1][::-1])], 0.0022, 0.007, 0.014), SOCKET, "body", fuse=False, surface="metal")
    lit(b, "grin", cutout(at, q(TOP) + [(u, z - 0.0055 * (1 - abs(u) / 0.115)) for u, z in q(LOW)], 0.0062, 0.008, 0.013), lambda V: ramp(np.clip((V[:, 2] - zz(745)) / (170 * K), 0, 1), [(0, LITC), (0.25, "#98FA84"), (0.55, LIT), (1, LITDK)]))
    sm = spline([(*p, 0) for p in AL], per=4, closed=True)[:, :2]
    for s in (1, -1):
        cu, cz = 0.052 * s, 0.262; b.add(f"socket{s}", cutout(at, [(cu + s * a * 0.0365, cz + c * 0.0265) for a, c in sm], 0.0025, 0.008, 0.014), SOCKET, "body", fuse=False, surface="metal")
        # the brow: a roll of iron that comes down to the nose
        B = at([cu + s * a for a in (-0.04, -0.026, -0.004, 0.02, 0.04)], [cz + c for c in (-0.012, 0.006, 0.0235, 0.0315, 0.026)], [0.004, 0.009, 0.011, 0.009, 0.0]); iron(b, f"brow{s}", tube(B, [0.007, 0.0125, 0.0135, 0.011, 0.004], seg=10, per=4))

    for i, P in enumerate(([(0.055, 0.322), (0.063, 0.302), (0.05, 0.293), (0.062, 0.279)], [(-0.066, 0.17), (-0.052, 0.156), (-0.058, 0.142)], [(0.27, 0.27), (0.285, 0.25), (0.275, 0.236), (0.3, 0.215)])):
        b.add(f"crack{i}", cutout(at, brush(P, 0.0034, (0.3, 1, 0.8, 0.1), 11), 0.0024, 0.006, 0.012), "#201C19", "body", fuse=False, surface="metal")


def eyes(b, tree):
    at = round_at(tree); sm = [tuple(p) for p in spline([(*p, 0) for p in AL], per=4, closed=True)[:, :2]]; clip, stroke = sibling("somnarna").clip, sibling("somnarna").stroke
    def lay(state):
        for s in (1, -1):
            cu, cz = 0.052 * s, 0.2605; w, h = 0.0315, 0.0215; m = lambda O: [(cu + s * a * w, cz + c * h) for a, c in O]
            if state in ("Open", "Fierce"):
                O = clip(sm, 0.12, 0.62) if state == "Fierce" else sm; ctr = at([cu], [cz - 0.003], [0.0])[0]
                lit(b, f"eye{s}", cutout(at, m(O), 0.0068, 0.006, 0.008), lambda V, c=ctr: ramp(np.linalg.norm((V - c) / (1, 1, 0.75), axis=1) / 0.03, [(0, "#F0FFD0"), (0.3, LITC), (0.65, "#7DF880"), (1, LITDK)]))
            else:
                P = {"Shut": [[(-0.95, -0.35), (-0.4, -0.5), (0.2, -0.35), (0.95, 0.1)]], "Smile": [[(-0.95, -0.5), (-0.4, 0.1), (0.2, 0.3), (0.95, -0.2)]], "Squeeze": [[(-0.85, -0.2), (0.0, 0.15), (0.9, 0.6)], [(-0.85, -0.2), (0.0, -0.45), (0.9, -0.75)]]}[state]
                for i, L in enumerate(P):
                    lit(b, f"lid{s}{i}", cutout(at, stroke([(cu + s * a * w, cz + c * h) for a, c in L], 0.0085), 0.0066, 0.006, 0.01), LITDK)
    states(b, lay)


# ==== what floats over it ======================================================================================================
def add_ghost(b):
    c, d = px(630, 292, -0.03), unit(-0.3, 0, 1); f = unit(0.2, -1, 0.05); f = unit(*(f - d * (f @ d))); x = np.cross(f, d); k = 0.98; P = lambda u, v, h=0.0: c + (x * u + d * v) * k + f * h; ang = np.linspace(0, 2 * math.pi, 14, endpoint=False)
    S = lambda n, u, v, w0, w1, L, col: b.add(n, outward(claw([P(u, v), P(u * 1.2 + 0.0, v + L * 0.5), P(u * 1.42, v + L)], [w0, w1, 0.0016], f, 0.9)), col, "head", fuse=False, surface="leaf")
    b.add("whiskcore", outward(tube([P(0, -0.018), P(0, 0.0), P(0, 0.024)], [0.0135 * k, 0.018 * k, 0.026 * k], seg=14, per=4)), "#A28C54", "head", fuse=False, surface="leaf")
    for i in range(17):                                                                             # the split tines, all round
        a = 2 * math.pi * i / 17; u, h = math.cos(a), math.sin(a); r0, r1 = 0.0135 * k, 0.034 * k; q = lambda r, v: c + d * v * k + (x * u + f * h) * r
        b.add(f"tine{i}", outward(tube([q(r0, -0.014), q(r0 * 1.7, 0.012), q(r1, 0.034 + 0.008 * (i % 2)), q(r1 * 1.03, 0.054 + 0.01 * (i % 3))], [0.0066, 0.0088, 0.0078, 0.0034], seg=7, per=3)), ("#8F7B48", "#B8A468", "#CDBB7E")[i % 3], "head", fuse=False, surface="leaf")
    b.add("cord", outward(torus(P(0, -0.018), d, 0.0165 * k, 0.0042 * k, seg=20, rseg=8)), "#4A3E26", "head", fuse=False); iron(b, "stick", lathe(P(0, -0.018), -d, [(0, 0), (0.0145 * k, 0), (0.0165 * k, 0.03 * k), (0.012 * k, 0.034 * k), (0, 0.03 * k)], seg=14), "head", tones=("#6E5C34", "#A08A54", "#C4B07A"))
    for s in (1, -1):
        for h in (1, -1):
            lit(b, f"wisp{s}{h}", ell(P(0.0125 * s, 0.017) + f * 0.0325 * h, (0.0068, 0.0045, 0.0078), sub=2), LITC, "head")
    O = [(-0.028, -0.05), (0.026, -0.052), (0.031, -0.02), (0.045, 0.015), (0.054, 0.05), (0.047, 0.075), (0.026, 0.074), (0.008, 0.083), (-0.012, 0.074), (-0.034, 0.08), (-0.052, 0.062), (-0.047, 0.02), (-0.032, -0.012)]; O = [(u * k, v * k) for u, v in spline([(*p, 0) for p in O], per=4, closed=True)[:, :2]]
    lit(b, "halo", slab(O, c, x, d, 0.008), STEAM, "head", (0.4, 0.75, 0.45))
    st = [(0, "#7DF08C"), (0.4, STEAM), (1, "#C6F8CC")]; gl = (0.4, 0.75, 0.45)
    steam(b, "steamL", [px(440, 440, -0.05), px(402, 405, -0.045), px(392, 345, -0.035), px(425, 308, -0.03), px(470, 306, -0.03), px(500, 268, -0.03)], [0.012, 0.02, 0.0215, 0.0185, 0.013, 0.0014], st, face=(0.2, -1, 0.1), glow=gl, n=26); steam(b, "steamL2", [px(402, 380, -0.045), px(382, 352, -0.045), px(386, 315, -0.04), px(412, 288, -0.036)], [0.012, 0.0145, 0.011, 0.0012], st, face=(0.2, -1, 0.1), glow=gl)
    steam(b, "steamR", [px(622, 440, -0.075), px(662, 405, -0.092), px(712, 402, -0.1), px(768, 418, -0.09), px(815, 400, -0.07), px(818, 350, -0.055), px(775, 325, -0.05), px(735, 335, -0.05)], [0.014, 0.02, 0.0205, 0.021, 0.0205, 0.017, 0.012, 0.0014], st, face=(0.2, -1, 0.1), glow=gl, n=32); steam(b, "steamR2", [px(790, 408, -0.08), px(832, 390, -0.066), px(838, 350, -0.055), px(822, 318, -0.05)], [0.011, 0.013, 0.01, 0.0012], st, face=(0.2, -1, 0.1), glow=gl)


def chagamage(src, out):
    k = Kit(src, coat="metal"); b = Turned(k, TURN); add_kettle(b); tree = b.skin(0.0042); pot = sibling("abyssaurus").only(b, ("pot",), 0.0042)
    add_mouth_of_it(b); add_handle(b); add_legs(b); add_growth(b, pot); add_face(b, pot); add_ghost(b); parts = [(p["name"], len(p["V"])) for p in k.parts if not p["fuse"]]
    ob = b.build(voxel=0.0042, smooth=4, band=0.004, wband=0.03); at = len(k.surfaces[k.name][0]); G = {q.name: q for q in ob.vertex_groups}
    for n, m in parts:                                                       # the lid rocks on the rim by a part of the nod, the whisk by more
        q = 0.3 if n.startswith(("lid", "knob")) else 0.6 if n.startswith(("whisk", "tine", "cord", "stick", "wisp", "halo")) else None
        if q:
            G["head"].add(list(range(at, at + m)), q, "REPLACE"); G["body"].add(list(range(at, at + m)), 1 - q, "REPLACE")
        at += m
    eyes(b, pot)
    k.export(out)


if __name__ == "__main__":
    chagamage(*args())
