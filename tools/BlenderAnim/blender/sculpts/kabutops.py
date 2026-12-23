# Kabutops (No. 141) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/kabutops.py -- <the export's Kabutops.glb> <out.glb>
# From its two pictures: a head that is one broad half-moon of shell, its point down before the chest and its two horns
# up and back, a wedge down its middle that overhangs the wings on either side and cuts the eyes; under it a lean trunk
# plated in white over black; brown arms no longer than the hood is high, a rod of bone at each wrist and hung from it a
# scythe more than half its height; bent legs jointed like a doll's, set wide on two white claws; flaps of shell down the
# back and a long flat point of a tail. The hood is a surface written in x and height, so its edges and creases are exact.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, boxy, torus, inside, smoothstep, unit, srgb, outward, args, sibling

g = sibling("glacirune"); ramp = g.ramp
eyes5 = sibling("pharaurum").eyes5

BROWN, LIGHT, DARK, DEEP = "#A97743", "#C08F58", "#7C5531", "#5A3D2A"
WHITE, WHITEDK, BONE, BLACK, INK = "#C9C9C6", "#94949C", "#B9B9C2", "#1B191D", "#17141A"


def curve(P):
    """A smooth line through (x, y) places, as a function of x."""
    X, Y = np.array(P, float).T; D = np.gradient(Y, X)
    def f(x):
        x = np.clip(x, X[0], X[-1]); i = np.clip(np.searchsorted(X, x) - 1, 0, len(X) - 2); h = X[i + 1] - X[i]; t = (x - X[i]) / h
        return (2 * t ** 3 - 3 * t ** 2 + 1) * Y[i] + (t ** 3 - 2 * t ** 2 + t) * h * D[i] + (3 * t ** 2 - 2 * t ** 3) * Y[i + 1] + (t ** 3 - t ** 2) * h * D[i + 1]
    return f


# ---- the hood ------------------------------------------------------------------------------------------------------------------
WIDE = 0.29
LOW = curve([(0, 0.528), (0.03, 0.531), (0.07, 0.547), (0.12, 0.58), (0.18, 0.64), (0.24, 0.73), (WIDE, 0.885)])
HIGH = curve([(0, 0.812), (0.05, 0.808), (0.1, 0.794), (0.135, 0.788), (0.175, 0.812), (0.235, 0.856), (WIDE, 0.888)])
RIM = curve([(0.52, 0.004), (0.555, 0.02), (0.6, 0.043), (0.68, 0.079), (0.74, 0.106), (0.82, 0.14)])       # the crease: its x at a height
NOSE = curve([(0.5, -0.232), (0.56, -0.262), (0.63, -0.27), (0.71, -0.243), (0.78, -0.183), (0.89, -0.09)])


def front(x, z):
    """The hood's outer face: how far forward it lies at x and a height; the wings a step behind the wedge."""
    a = np.abs(x); d = a - RIM(z)
    return NOSE(z) + 2.75 * a ** 2 + 0.02 * smoothstep(-0.005, 0.009, d) + 0.05 * np.clip(d, 0, None)


def add_hood(b):
    q = np.linspace(-1, 1, 101); X = np.sign(q) * np.abs(q) ** 0.9 * WIDE * 0.997; v = np.linspace(0, 1, 34); nu, nv = len(X), len(v)
    lo, hi = LOW(np.abs(X)), HIGH(np.abs(X)); Zz = lo[:, None] + (hi - lo)[:, None] * v[None]; Xx = np.repeat(X[:, None], nv, 1); Y = front(Xx, Zz)
    e = np.minimum(1, np.sin(np.pi * np.clip(v, 0, 1)) * 1.35)[None] ** 0.6 * np.ones((nu, 1)); deep = 0.012 + 0.15 * np.clip(1 - np.abs(Xx) / WIDE, 0, 1) ** 1.15
    A = np.stack([Xx, Y, Zz], -1); B = np.stack([Xx, Y + 0.008 + deep * e, Zz + 0.012 * e * (1 - 2 * v[None]) * 0], -1); N = nu * nv; I = lambda i, j: i * nv + j
    F = [[I(i, j), I(i + 1, j), I(i + 1, j + 1), I(i, j + 1)] for i in range(nu - 1) for j in range(nv - 1)]; F += [[N + p for p in f[::-1]] for f in F]
    ring = [I(i, 0) for i in range(nu)] + [I(nu - 1, j) for j in range(1, nv)] + [I(i, nv - 1) for i in range(nu - 2, -1, -1)] + [I(0, j) for j in range(nv - 2, 0, -1)]
    F += [[d, c, N + c, N + d] for c, d in zip(ring, ring[1:] + ring[:1])]
    V = np.concatenate([A.reshape(-1, 3), B.reshape(-1, 3)]); a, z = np.abs(V[:N, 0]), V[:N, 2]; d = a - RIM(z)
    C = ramp(np.clip((z - 0.53) / 0.3 + 0.12 * np.sin(z * 60 + a * 30) * (a > 0.13), 0, 1), [(0, DARK), (0.22, BROWN), (0.75, BROWN), (1, LIGHT)])
    shade = (0.5 * inside(d - 0.007, 0.008) * (d > 0))[:, None]
    C = C * (1 - shade) + srgb(DARK) * shade
    v2 = np.tile(v, nu); C2 = ramp(np.clip(v2, 0, 1), [(0, DEEP), (0.35, DARK), (0.8, BROWN), (1, BROWN)]); C = np.concatenate([C, C2])
    s = outward((V, F)); b.add("hood", s, None, "head", tint=C, fuse=False, surface="shell")
    z = np.linspace(0.541, 0.778, 24); x = RIM(z) + 0.002                    # the line under the wedge's edge
    for sd in (1, -1):
        b.add(f"crease{sd}", outward(tube(np.stack([x * sd, front(x, z) - 0.0012, z], 1), np.interp(np.linspace(0, 1, 24), [0, 0.12, 0.85, 1], [0.0012, 0.0036, 0.0036, 0.0012]), seg=6, per=1)), DEEP, "head", fuse=False)
    W = np.zeros((len(V), len(b.k.bones))); W[:, b.k.bones.index("head")] = 1; return s[0], s[1], W


# ---- the body ------------------------------------------------------------------------------------------------------------------
def add_body(b):
    A = lambda n, s, c=BROWN, bone="body", **kw: b.add(n, s, c, bone, **kw)
    A("core", ell((0, -0.02, 0.53), (0.092, 0.068, 0.11), rot=(8, 0, 0)), BLACK)
    A("back", ell((0, 0.022, 0.55), (0.088, 0.062, 0.105), rot=(8, 0, 0)), DARK)
    A("groin", ell((0, -0.002, 0.43), (0.075, 0.06, 0.05)), BLACK)
    A("rump", ell((0, 0.03, 0.44), (0.072, 0.055, 0.06)), DARK)
    A("neck", tube([(0, -0.02, 0.6), (0, -0.08, 0.68)], [0.055, 0.06]), DARK, "head")
    A("skull", ell((0, -0.115, 0.68), (0.075, 0.08, 0.068)), DARK, "head")
    # the white plates: breast, belly, and the tongue that hangs before the groin
    P = lambda n, c, r, **kw: A(n, ell(c, r, sub=3, **kw), WHITE, fuse=False, surface="shell", mirror=True)
    P("pec", (0.046, -0.071, 0.566), (0.055, 0.029, 0.05), rot=(10, 10, 14), deform=boxy(2.9)); P("rib", (0.033, -0.074, 0.495), (0.041, 0.024, 0.031), rot=(4, 6, 12), deform=boxy(2.9))
    V, F = ell((0, -0.062, 0.432), (0.036, 0.026, 0.066), sub=3); t = np.clip((0.45 - V[:, 2]) / 0.07, 0, 1); V[:, 0] *= 1 - 0.85 * t ** 1.5; V[:, 1] += 0.01 * t
    A("tongue", (V, F), WHITE, fuse=False, surface="shell")
    # the legs
    L = lambda n, s, c=BROWN, **kw: A(n, s, c, "leg{s}", mirror=True, **kw)
    L("thigh", tube([(0.068, 0.012, 0.448), (0.108, -0.032, 0.408), (0.142, -0.07, 0.345), (0.158, -0.088, 0.3)], [0.048, 0.057, 0.054, 0.043], seg=20))
    L("shin", tube([(0.165, -0.088, 0.262), (0.182, -0.046, 0.205), (0.2, 0.002, 0.15), (0.205, 0.014, 0.1)], [0.026, 0.031, 0.029, 0.022], seg=16), "#8F653B")
    L("instep", tube([(0.206, 0.012, 0.07), (0.211, -0.022, 0.042)], [0.03, 0.036]))
    L("knee", ell((0.163, -0.094, 0.278), (0.031, 0.031, 0.031), sub=3), LIGHT, fuse=False, surface="shell")
    L("ankle", torus((0.206, 0.014, 0.093), (0.05, 0.1, 1), 0.0235, 0.0085, seg=28, rseg=8), BROWN, fuse=False, surface="shell")
    for i, q in enumerate((-24, 26)):
        a = math.radians(q + 6); d = np.array([math.sin(a), -math.cos(a), 0]); p = np.array([0.212, -0.03, 0.04]) + d * 0.022
        V, F = outward(tube([p - d * 0.012, p + d * 0.036 + (0, 0, 0.006), p + d * 0.074 - (0, 0, 0.006), p + d * 0.104 - (0, 0, 0.034)], [0.022, 0.0225, 0.0165, 0.002], seg=12, per=4))
        b.add(f"claw{i}", (V, F), None, "leg{s}", tint=ramp((V - p) @ d / 0.1, [(0, WHITEDK), (0.3, WHITE), (1, "#DCDCDA")]), fuse=False, mirror=True, surface="shell")
    # the arms, brown to the wrist
    M = lambda n, s, c=BROWN, **kw: A(n, s, c, "arm{s}", mirror=True, **kw)
    M("arm", tube([(0.078, 0.004, 0.605), (0.13, -0.008, 0.592), (0.172, -0.034, 0.56), (0.208, -0.062, 0.535)], [0.036, 0.038, 0.034, 0.026], seg=16))
    M("cuff", torus((0.212, -0.065, 0.534), (0.75, -0.55, -0.2), 0.0225, 0.0075, seg=26, rseg=8), LIGHT, fuse=False, surface="shell")


def scythe(b, tag, bone, J, ex):
    """A crescent of bone: written on the drawing from the joint, out along ex and up; a blunt back, a ridge, a keen inner edge."""
    q = 0.00218; ex = unit(*ex); n = unit(*np.cross(ex, (0, 0, 1.0)))
    O = [(6, 36), (17, 33), (25, 18), (34, -14), (41, -55), (40, -98), (30, -140), (13, -175), (-14, -204), (-30, -214)]
    I = [(-5, 27), (-6, 14), (-4, -6), (3, -34), (12, -64), (13, -98), (6, -132), (-5, -164), (-22, -200), (-30, -214)]
    f = lambda P: g.spline(np.array([(*p, 0) for p in P], float), n=34)[:, :2] * q
    O, I = f(O), f(I); m = len(O); t = np.linspace(0, 1, m); h = 0.0125 * np.interp(t, [0, 0.12, 0.7, 1], [0.9, 1.25, 0.85, 0.15]); V, C = [], []
    for w, k, c in ((0, 0.62, WHITEDK), (0.16, 1.0, "#DADAD8"), (0.26, 1.0, WHITE), (0.8, 0.5, WHITE), (1, 0.06, "#DADAD8"), (0.8, -0.5, WHITE), (0.26, -1.0, WHITE), (0.16, -1.0, "#DADAD8"), (0, -0.62, WHITEDK)):
        p = O + (I - O) * w; V.append(J + p[:, :1] * ex + p[:, 1:] * np.array([0, 0, 1.0]) + n * (h * k)[:, None]); C.append(np.tile(srgb(c), (m, 1)))
    V, C = np.stack(V, 1), np.stack(C, 1); r = V.shape[1]; F = [[i * r + j, i * r + (j + 1) % r, i * r + r + (j + 1) % r, i * r + r + j] for i in range(m - 1) for j in range(r)] + [list(range(r))[::-1], [(m - 1) * r + j for j in range(r)]]
    b.add("scythe" + tag, outward((V.reshape(-1, 3), F)), None, bone, tint=C.reshape(-1, 3), fuse=False, surface="metal" if 0 else "shell")


def add_blades(b):
    for s, tag, ex in ((1, "R", (0.86, 0.5, 0)), (-1, "L", (-0.97, -0.24, 0))):
        W, J = np.array([0.214 * s, -0.066, 0.533]), np.array([0.318 * s, -0.125, 0.592])
        b.add("rod" + tag, outward(tube([W, W + (0.05 * s, -0.036, 0.006), J + (-0.02 * s, 0.01, -0.012), J + (0.006 * s, 0, 0.03)], [0.0165, 0.0135, 0.0125, 0.0125], seg=12, per=5)), BONE, "arm" + tag, fuse=False, surface="shell")
        scythe(b, tag, "arm" + tag, J, ex)


def add_back(b):
    """The flaps of shell down the spine, each lying over the next, and the tail."""
    def flap(name, p, d, L, w, t, bone="body", st=((0, DEEP), (0.4, DARK), (1, BROWN))):
        p, d = np.array(p, float), unit(*d); up = unit(*(np.array([-0.35, 0.2, 1.0]) - d * (np.array([-0.35, 0.2, 1.0]) @ d)))
        V, F = blade([p - d * L * 0.14, p + d * L * 0.18, p + d * L * 0.5, p + d * L * 0.8, p + d * L], np.array([0.8, 1, 0.86, 0.45, 0.02]) * w, up, t)
        b.add(name, outward((V, F)), None, bone, tint=ramp((V - p) @ d / L, st), fuse=False, surface="shell")
    for i, (y, z, d, L, w) in enumerate(((0.045, 0.632, (0.1, 1, 0.12), 0.13, 0.034), (0.065, 0.572, (0.3, 1, -0.26), 0.19, 0.045), (0.068, 0.522, (0.32, 1, -0.44), 0.2, 0.045), (0.062, 0.474, (0.34, 1, -0.62), 0.19, 0.042))):
        flap(f"flap{i}", (0, y, z), d, L, w, 0.42)
    flap("tail", (0, 0.045, 0.43), (0.62, 0.95, -0.68), 0.44, 0.052, 0.5)


EYE = [(-1.02, -0.86), (-0.45, -0.3), (0.1, 0.3), (0.6, 0.9), (0.86, 0.98), (0.92, 0.3), (0.78, -0.4), (0.2, -0.72), (-0.4, -0.86)]


def look(u, v):
    c = np.tile(srgb("#ECEBEA"), (len(u), 1)); d = np.hypot((u - 0.2) / 0.3, (v + 0.12) / 0.4)
    c[d < 1] = srgb("#17131A"); c[np.hypot((u - 0.13) / 0.1, (v - 0.04) / 0.13) < 1] = 1.0
    return c


def kabutops(src, out):
    k = Kit(src, coat="shell"); b = g.Bird(k)
    add_body(b); hood = add_hood(b); add_blades(b); add_back(b)
    b.build(voxel=0.0078, smooth=3, band=0.005, wband=0.03); k.surfaces["hood"] = hood
    x, z = 0.0735, 0.618; p = np.array([x, float(front(np.array([x]), np.array([z]))[0]), z]); n = unit(0.42, -1, -0.12)
    eyes5(b, "hood", [(p * (s, 1, 1), n * (s, 1, 1)) for s in (1, -1)], (0.037, 0.036), EYE, look, BROWN, INK, rim=INK, rimwide=1.13, cut=(0.12, 0.72), shut=0.9, lw=0.2)
    k.export(out)


if __name__ == "__main__":
    kabutops(*args())
