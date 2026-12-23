# Masqueradoll (No. 2778 of our own, grown from Mimikyu) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/masqueradoll.py -- <the export's Masqueradoll.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2778-Masqueradoll.jpg): Mimikyu's rag sewn anew, larger, for a masque:
# a great hood of lavender and cream cloth, open below over nothing but dark, a goggled half mask of cream tied across it
# with a button for one eye and a spiral drawn for the other; one broad lavender ear that hangs and one thin striped one;
# a short round cape of the same two cloths over a long trailing one of patchwork, torn at its hem and open in front,
# where a shadow's claw comes out from under a ragged robe; a tail of three cloths behind. Dark thread at every seam.
# The drawing is turned round here (its near side is +X), so that the game's front camera sees the button, the hanging
# ear, the tail and the longest of the train. Its eyes are drawn on the mask: they are the five states, sewn when shut.
# The joints are Mimikyu's by 1.25: body (0, 0, 0.15), head (0, 0, 0.275), tail (0, 0.075, 0.1).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, lathe, sheet, loop, srgb, inside, smoothstep, unit, spline, outward, axes, tri, sibling, args

gl, so = sibling("glacirune"), sibling("somnarna")
Bird, ramp = gl.Bird, gl.ramp
cutout, caster = sibling("totemsight").cutout, sibling("cerberhound").caster
states, tinted = sibling("raitenko").states, sibling("raitenko").tinted

LAV, LAV_DK, CREAM, CREAM_DK, PINK, BLUE, PURPLE = "#C6B2D0", "#A892B8", "#DED7BD", "#A79A82", "#E79DAF", "#8FB4D2", "#B98FC8"
STRIPE, TAN, YELLOW, THREAD, DARK, SHADOW, SHADOW_LT = "#9C9CCB", "#CDB9AE", "#EFD58A", "#43355A", "#120B20", "#241838", "#4A3570"
BUTTON, BUTTON_DK, MASK = "#8F8FBC", "#5E5C8C", "#EAE4CC"

H, HR = np.array([0.0, -0.005, 0.372]), np.array([0.114, 0.108, 0.107])


# ---- sewing -------------------------------------------------------------------------------------------------------------
def bars(b, name, Q, N, bone, gap=0.019, long=0.0095, wide=0.0024, lift=0.003, slant=0.0, surface="cloth"):
    """Stitches in one mesh: short bars of thread across the line Q (N the way out of the cloth at each place), unlike in
    length and lean, as a hand sews them."""
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); n = max(int(s[-1] / gap), 1); Vs, Fs, at = [], [], 0
    for i in range(n):
        t = (i + 0.5) / n * s[-1]; j = min(max(int(np.searchsorted(s, t)), 1), len(Q) - 1); T = unit(*(Q[j] - Q[j - 1])); f = (t - s[j - 1]) / max(s[j] - s[j - 1], 1e-9)
        o = N[j]; c = unit(*np.cross(T, o)); a = slant + 0.22 * math.sin(i * 2.4 + len(name)); d = unit(*(c * math.cos(a) + T * math.sin(a))); e = np.cross(o, d); L = long * (1 + 0.18 * math.sin(i * 1.7 + 1))
        p = Q[j - 1] + (Q[j] - Q[j - 1]) * f + o * lift
        V, F = hull([p + d * x * L + e * y * wide * (1 - 0.35 * abs(x)) + o * z for x in (-1, 1) for y in (-1, 1) for z in (-0.005, 0.0022)] + [p + e * y * wide + o * 0.0034 for y in (-1, 1)], merge=0)
        Vs.append(V); Fs += [[q + at for q in g] for g in F]; at += len(V)
    b.add(name, (np.vstack(Vs), Fs), THREAD, bone, fuse=False, surface=surface)


def sewn(b, name, at, pts, bone, per=8, **kw):
    """Stitches along a line of places on a surface at(u, v, lift)."""
    L = spline([(u, v, 0) for u, v in pts], per=per)[:, :2]; z = np.zeros(len(L)); Q = at(L[:, 0], L[:, 1], z); O = at(L[:, 0], L[:, 1], z + 0.01) - Q
    bars(b, name, Q, O / np.linalg.norm(O, axis=1, keepdims=True), bone, **kw)


def on_head(u, v, l, big=0.0):
    """The hood's own round: u metres round it from the front toward +X, v up from its middle."""
    a, e = np.ravel(u) / 0.111, np.ravel(v) / 0.107; d = np.stack([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)], 1); R = HR + big
    p = d / np.sqrt(((d / R) ** 2).sum(1))[:, None]; n = p / R ** 2; n /= np.linalg.norm(n, axis=1, keepdims=True); return H + p + n * np.ravel(np.broadcast_to(l, len(p)))[:, None]


# ---- the hood -----------------------------------------------------------------------------------------------------------
SEAM = lambda z: 0.008 - 0.35 * np.clip(z - 0.40, 0, 0.1)


def add_hood(b):
    def bag(V):
        V = V.copy(); z = V[:, 2]; V[:, :2] *= (1 + 0.05 * np.exp(-((z + 0.45) / 0.3) ** 2))[:, None]; V[:, 2] = np.where(z < -0.8, -0.8 + (z + 0.8) * 0.5, z); return V
    b.add("hood", ell(H, HR, deform=bag), CREAM, "head")
    b.add("neck", tube([(0, 0.018, 0.272), (0, 0.006, 0.225)], [0.046, 0.066]), SHADOW, "body")
    b.add("chin", ell((0.0, -0.052, 0.287), (0.08, 0.05, 0.024)), CREAM, "head")
    b.k.add("opening", ell((0.0, -0.1, 0.341), (0.086, 0.078, 0.05)), DARK, "head", carve=True)
    # the hood's edge rolled over all round the opening, lapped under the chin
    rim = [(0.095, -0.05, 0.37), (0.098, -0.056, 0.328), (0.076, -0.08, 0.295), (0.036, -0.1, 0.279), (-0.014, -0.106, 0.272)]
    b.add("rimR", tube(rim, [0.01, 0.0135, 0.015, 0.015, 0.009], seg=12), CREAM, "head")
    b.add("rimL", tube([(-0.095, -0.05, 0.37), (-0.098, -0.056, 0.328), (-0.078, -0.078, 0.295), (-0.04, -0.096, 0.28), (0.0, -0.094, 0.268)], [0.01, 0.0125, 0.014, 0.0135, 0.008], seg=12), LAV, "head")
    b.paint(lambda P: inside(P[:, 0], 0.0018), LAV, on=["chin"])
    b.paint(lambda P: inside(SEAM(P[:, 2]) - P[:, 0], 0.0018) * inside(0.366 - P[:, 2], 0.0018) * inside(P[:, 1] - 0.045, 0.0018), LAV, on=["hood"])
    inner = lambda P: inside(np.linalg.norm((P - (0, -0.1, 0.341)) / (0.086, 0.078, 0.05), axis=1) - 1.04, 0.012)
    b.paint(inner, DARK, on=["hood", "chin", "neck"])


def add_ears(b):
    # the broad one hangs at +X, limp, its point turned out
    P = [(0.052, 0.006, 0.44), (0.088, 0.01, 0.497), (0.128, 0.008, 0.502), (0.166, 0.002, 0.452), (0.19, -0.004, 0.392), (0.206, -0.008, 0.342), (0.226, -0.01, 0.3)]
    R = [0.047, 0.046, 0.045, 0.044, 0.038, 0.026, 0.009]
    V, F = tube(P, R, seg=22, per=5); L = spline(P, per=16); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); a = unit(0.12, 1, 0.1)
    V = V - np.outer(((V - L[j]) @ a) * 0.38, a); C = ramp(np.clip((V[:, 0] - L[j, 0]) * -14 + (V[:, 2] - L[j, 2]) * 10 + 0.55, 0, 1), [(0, LAV_DK), (0.45, LAV), (1, "#D2C0DA")])
    b.add("earbroad", outward((V, F)), None, "head", tint=C, fuse=False, surface="cloth")
    # the striped one, stiff as a horn, curling over and down at -X
    Q = [(-0.05, 0.0, 0.448), (-0.078, 0.002, 0.497), (-0.112, 0.002, 0.517), (-0.142, -0.002, 0.49), (-0.158, -0.008, 0.43), (-0.17, -0.012, 0.362)]
    def bands(t, a):
        n = np.floor(t * 9.5 + 0.35); c = np.where((n % 2 == 1)[:, None], srgb(STRIPE), srgb(CREAM)); return c * (1 - 0.14 * (np.cos(a * 2 * math.pi) < -0.3))[:, None]
    tinted(b, "earstriped", Q, [0.041, 0.038, 0.034, 0.029, 0.021, 0.006], bands, "head", seg=18, n=58, surface="cloth")
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons(b.k.parts[-2]["V"].tolist(), b.k.parts[-2]["F"])
    f = so.Face(tree, (0.166, -0.03, 0.448), (0.25, -1, 0.05), up=(-0.35, 0, 1))
    b.add("earpatch", cutout(f.at, [(-0.027, -0.027), (0.021, -0.029), (0.027, 0.02), (-0.006, 0.03), (-0.023, 0.024)], 0.0035, 0.009, 0.012), TAN, "head", fuse=False, surface="cloth")
    sewn(b, "earpatchsew", f.at, [(-0.027, -0.027), (-0.002, -0.029), (0.021, -0.029), (0.025, -0.004), (0.027, 0.02), (0.01, 0.026), (-0.006, 0.03), (-0.023, 0.024), (-0.026, -0.002), (-0.027, -0.026)], "head", gap=0.018, long=0.0075, per=4)


MASK_HALF = [(0.0, 0.016), (0.016, 0.024), (0.034, 0.035), (0.056, 0.036), (0.082, 0.04), (0.104, 0.056), (0.111, 0.034), (0.11, 0.008), (0.1, -0.018), (0.083, -0.036), (0.058, -0.045), (0.034, -0.04), (0.014, -0.022), (0.0, -0.013)]
MASK_AT = lambda u, v, l: on_head(u, np.asarray(v) + 0.0135, np.asarray(l) + 0.0045, big=0.004)
EYE_U, EYE_V = 0.052, -0.0035


def add_mask(b):
    O = spline([(u, v, 0) for u, v in MASK_HALF + [(-u, v) for u, v in MASK_HALF[-2:0:-1]]], per=3, closed=True)[:, :2]
    b.add("mask", cutout(MASK_AT, [tuple(q) for q in O], 0.008, 0.015, 0.014), MASK, "head", fuse=False, surface="cloth")
    T = np.roll(O, -1, 0) - np.roll(O, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([T[:, 1], -T[:, 0]], 1); N *= np.sign((N * (O - O.mean(0))).sum())
    b.add("maskedge", cutout(MASK_AT, [tuple(q) for q in O + N * 0.0034], 0.0045, 0.012, 0.014), CREAM_DK, "head", fuse=False, surface="cloth")
    lift = lambda u, v, l: MASK_AT(u, v, np.asarray(l) + 0.008)
    for s in (1, -1):                                                    # the smile sewn under each eye
        sewn(b, f"masksew{s}", lift, [(s * u, v) for u, v in ((0.018, -0.016), (0.03, -0.029), (0.052, -0.0355), (0.076, -0.029), (0.095, -0.012))], "head", gap=0.0145, long=0.006, wide=0.0021, lift=0.0005)
        b.add(f"maskline{s}", outward(tube(lift([s * x for x in (0.014, 0.03, 0.052, 0.076, 0.099)], [-0.011, -0.029, -0.0355, -0.029, -0.006], 0.0006), [0.0013] * 5, seg=5, per=4)), THREAD, "head", fuse=False, surface="cloth")


def hood_seams(b, tree):
    ray = lambda a, x: (np.array([x, H[1], H[2]]) + np.array([0, -math.cos(a), math.sin(a)]) * 0.3, -np.array([0, -math.cos(a), math.sin(a)]))
    over = caster(tree, ray); d = math.radians
    sewn(b, "crown", over, [(d(44), 0.002), (d(62), -0.012), (d(84), -0.018), (d(104), -0.01), (d(116), 0.004)], "head", gap=0.024, long=0.0105, wide=0.0028, per=8)
    rnd = caster(tree, lambda u, v: (np.array([math.sin(u / 0.1), -math.cos(u / 0.1), 0]) * 0.3 + (0, H[1], v), -np.array([math.sin(u / 0.1), -math.cos(u / 0.1), 0])))
    sewn(b, "cheek", rnd, [(0.1, 0.366), (0.135, 0.367), (0.17, 0.366), (0.198, 0.368)], "head", gap=0.0175, long=0.011, wide=0.0028)
    # a pink piece let in behind, high on the broad ear's side
    O = [(0.215, 0.458), (0.27, 0.462), (0.3, 0.42), (0.292, 0.366), (0.222, 0.37)]
    b.add("backpiece", cutout(rnd, O, 0.0028, 0.008, 0.013), PINK, "head", fuse=False, surface="cloth")
    sewn(b, "backpiecesew", rnd, [(0.272, 0.462), (0.302, 0.42), (0.293, 0.366), (0.255, 0.367), (0.222, 0.37), (0.217, 0.42)], "head", gap=0.021, long=0.0105, wide=0.0027, per=5)
    # each ear sewn on
    for nm, c, dr, r in (("rootR", (0.063, 0.007, 0.456), (0.5, 0.05, 0.85), 0.05), ("rootL", (-0.06, 0.001, 0.464), (-0.5, 0.03, 0.85), 0.042)):
        a, e = axes(unit(*dr)); t = np.linspace(0, 2 * math.pi, 30); f = np.array([1.0, 0.72 if nm == "rootR" else 1.0]); N = np.outer(np.cos(t), a) + np.outer(np.sin(t), e)
        q = np.array(c) + N * r * (1 - 0.3 * np.abs(N[:, 1:2]) * (nm == "rootR")); bars(b, nm, q, N, "head", gap=0.024, long=0.0095, wide=0.0026, lift=0.001)


# ---- the capes ----------------------------------------------------------------------------------------------------------
def short_cape(a, t):
    """a: degrees from the front toward +X, t: from the neck to the hem."""
    a = np.radians(a); r = 0.056 + 0.082 * np.sin(np.clip(t, 0, 1.05) * 1.45) ** 0.9 + 0.003 * np.sin(a * 5) * t; z = 0.281 - 0.012 * (1 - t) ** 2 * (0.5 + 0.5 * np.cos(a)) - 0.022 * t - 0.097 * t ** 2.2 + 0.006 * np.cos(a * 2 + 0.4) * t
    return np.stack([r * np.sin(a) * 1.04, -r * np.cos(a) * 0.93 + 0.004 + 0.014 * (1 - t) ** 2, z], -1)


def train(a, t):
    """The patchwork: a cone of cloth that spreads and trails out behind to the +X side, in soft folds."""
    d = (np.asarray(a) - 128 + 180) % 360 - 180; q = np.radians(a); far = 0.158 + 0.115 * np.exp(-(d / 46.0) ** 2) + 0.012 * np.exp(-((np.asarray(a) - 320) / 25.0) ** 2)
    r = 0.098 + (far - 0.098) * np.clip(t, 0, 1.2) ** 1.3; r = r * (1 + 0.035 * np.sin(q * 9 + 0.5) * t); z = 0.196 - 0.186 * t
    return np.stack([r * np.sin(q), -r * np.cos(q) * 0.94 + 0.006, np.maximum(z, 0.006)], -1)


def robe(a, t):
    q = np.radians(a); r = 0.098 + 0.02 * t + 0.003 * np.sin(q * 11) * t; return np.stack([r * np.sin(q), -r * np.cos(q) * 0.95 + 0.003, 0.2 - 0.17 * t], -1)


def panel(b, name, f, a0, a1, t0, t1, colour, bone="body", teeth=0, deep=0.12, seed=0, thick=0.0075, lean=(0, 0), nu=13, nv=9, fold=0.12):
    """A piece of cloth on the surface f between two angles and two heights (each a number or, for a slant, a pair); teeth:
    its lower edge torn. Darker in its folds and toward the hem's turn."""
    pr = lambda v: v if isinstance(v, tuple) else (v, v); T0, T1 = pr(t0), pr(t1); nu = max(nu, teeth * 6 + 1); G = {}
    def at(u, v):
        saw = 0
        if teeth:
            w = u * teeth + 0.3 * seed; k = np.floor(w); saw = np.abs((w - k) * 2 - 1) * deep * (0.6 + 0.4 * np.sin(k * 2.3 + seed)); saw = saw * np.sin(np.clip(v, 0, 1) * math.pi / 2) ** 3
        top = T0[0] + (T0[1] - T0[0]) * u; low = T1[0] + (T1[1] - T1[0]) * u; t = top + (low - top) * v - saw
        a = a0 + (a1 - a0) * u + (lean[0] + (lean[1] - lean[0]) * u) * v; G["a"], G["t"] = a, t; return f(a, t)
    V, F = sheet(at, nu, nv, thick); s = 1 - fold * (0.5 - 0.5 * np.sin(np.radians(G["a"]) * 9 + 0.5)) * np.clip(G["t"] * 1.4, 0, 1); C = srgb(colour)[None] * s.reshape(-1, 1); m = len(C)
    c = f(np.array(0.5 * (a0 + a1)), np.array(0.0)); outer = np.linalg.norm(V[:m, :2], axis=1).mean() >= np.linalg.norm(V[m:, :2], axis=1).mean()
    dark = np.tile(srgb("#6E5A80"), (m, 1)); b.add(name, outward((V, F)), None, bone, tint=np.vstack([C, dark] if outer else [dark, C]), fuse=False, surface="cloth")


def seam_on(b, name, f, pts, bone="body", **kw):
    L = spline([(a, t, 0) for a, t in pts], per=8)[:, :2]; Q = f(L[:, 0], L[:, 1]); A, B = f(L[:, 0] + 2, L[:, 1]) - Q, f(L[:, 0], L[:, 1] + 0.02) - Q; N = np.cross(B, A); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    N *= np.sign((N * (Q - (0, 0, 0.13)))[:, :2].sum(1) + 1e-9)[:, None]; bars(b, name, Q + N * 0.003, N, bone, **kw)


# (from, to, [(top, bottom, colour)...], teeth): degrees from the front toward +X, all the way round to the other side
COLUMNS = [(30, 58, [(0, 0.46, PINK), (0.46, 1.0, BLUE)], 2), (58, 84, [(0, 0.3, BLUE), (0.3, 0.6, "zig"), (0.6, 0.98, PURPLE)], 3), (84, 110, [(0, 0.24, YELLOW), (0.24, 0.7, BLUE), (0.7, 1.05, PINK)], 1),
           (110, 142, [(0, 0.46, PURPLE), (0.46, 1.02, LAV)], 3), (142, 176, [(0, 0.62, BLUE), (0.62, 1.0, CREAM)], 3), (176, 208, [(0, 0.36, PINK), (0.36, 1.0, BLUE)], 2),
           (208, 240, [(0, 0.55, LAV), (0.55, 0.98, PINK)], 3), (240, 270, [(0, 0.32, BLUE), (0.32, 0.62, "zig"), (0.62, 1.0, PURPLE)], 3), (270, 300, [(0, 0.5, CREAM), (0.5, 0.98, BLUE)], 2), (300, 330, [(0, 0.4, PINK), (0.4, 1.0, BLUE)], 2)]


def add_capes(b):
    # the short one, cream at +X, lavender at -X and behind, a pink piece sewn into each
    panel(b, "capecream", short_cape, 6, 128, 0, 1, CREAM, nu=25, fold=0.05); panel(b, "capelav", short_cape, 162, 366, 0, 1.01, LAV, nu=37, fold=0.05)
    panel(b, "capepink", short_cape, 127, 163, 0, 0.55, PINK, nu=9, fold=0.04); panel(b, "capecream2", short_cape, 127, 163, 0.55, 1, CREAM, nu=9, fold=0.04)
    up = lambda a, t: short_cape(a, t) * (1.03, 1.03, 1) + (0, 0, 0.003)
    panel(b, "capepatch", up, 66, 96, (0.1, 0.1), (0.72, 0.5), PINK, nu=9, fold=0.03)
    seam_on(b, "capepatchsew", up, [(66, 0.12), (66, 0.45), (68, 0.7), (82, 0.61), (95, 0.5), (96, 0.14)], gap=0.0185, long=0.009)
    seam_on(b, "capefront", short_cape, [(6, 0.12), (6, 0.5), (6, 1.0)], gap=0.0215, long=0.0125, wide=0.003, slant=0.25)
    seam_on(b, "capeback0", short_cape, [(162, 0.1), (162, 1)], gap=0.022, long=0.0105, wide=0.0026); seam_on(b, "capeback1", short_cape, [(128, 0.1), (128, 1)], gap=0.022, long=0.0105, wide=0.0026); seam_on(b, "capeback2", short_cape, [(129, 0.55), (145, 0.55), (161, 0.55)], gap=0.02)
    seam_on(b, "capehem", short_cape, [(a, 0.965) for a in range(8, 367, 14)], gap=0.0225, long=0.0095, wide=0.0027)
    # the train of patches
    for i, (a0, a1, rows, teeth) in enumerate(COLUMNS):
        for j, (t0, t1, col) in enumerate(rows):
            last = j == len(rows) - 1; k = 0.03 * math.sin(i * 2.1 + j)
            top, low = (t0, t0) if j == 0 else (t0 + k0, t0 - k0), (t1, t1) if last else (t1 + k, t1 - k); k0 = k
            if col == "zig":
                panel(b, f"patch{i}{j}", train, a0, a1, top, low, PURPLE, nu=9)
                mid = (t0 + t1) / 2; w = t1 - t0
                for nm, c, off in (("y", YELLOW, 0.0), ("p", PINK, 0.3)):
                    def z(u, v, off=off):
                        t = mid + (off - 0.12) * w + 0.17 * w * tri(u * 3) + (v - 0.5) * 0.24 * w; return train(a0 + (a1 - a0) * (0.03 + 0.94 * u), t) * (1.012, 1.012, 1) + (0, 0, 0.002)
                    b.add(f"zig{nm}{i}", outward(sheet(z, 25, 3, 0.007)), c, "body", fuse=False, surface="cloth")
            else:
                panel(b, f"patch{i}{j}", train, a0, a1, top, low, col, teeth=teeth if last else 0, deep=0.2, seed=i)
            if j:
                seam_on(b, f"rowsew{i}{j}", train, [(a0 + 2, top[0]), ((a0 + a1) / 2, sum(top) / 2), (a1 - 2, top[1])], gap=0.0215, long=0.0095, wide=0.0026)
        if i:
            seam_on(b, f"colsew{i}", train, [(a0, 0.05), (a0, 0.45), (a0, 0.84)], gap=0.025, long=0.0105, wide=0.0027)
    # the robe under them, torn off short, its two cloths laced together
    panel(b, "robelav", robe, -7, 44, 0, (0.72, 0.86), LAV, teeth=5, deep=0.24, seed=1, nv=11, fold=0.22); panel(b, "robecream", robe, -40, -9, 0, (0.8, 0.62), CREAM, teeth=3, deep=0.26, seed=2, nv=11, fold=0.2)
    seam_on(b, "robesew", robe, [(-8, 0.1), (-8, 0.35), (-7, 0.62)], gap=0.0185, long=0.0125, wide=0.0028, slant=0.2)
    up = lambda u, v, l: robe(np.ravel(u), np.ravel(v)) * (1.03, 1.03, 1) + np.outer(np.ravel(l), (0.3, -0.95, 0))
    for i, O in enumerate(([(20, 0.42), (25, 0.38), (28, 0.46), (24, 0.56), (20.5, 0.53)], [(31, 0.52), (35, 0.51), (36, 0.58), (32, 0.62)])):
        P = [(a, t) for a, t in O]; V, F = cutout(up, P, 0.004, 0.006, 3.0); b.add(f"hole{i}", (V, F), DARK, "body", fuse=False, surface="cloth")


def add_shadow(b):
    """What wears it: dark under the cloth, and one long hand on the ground before it."""
    b.add("dark", tube([(0, 0.01, 0.24), (0, 0.012, 0.13), (0, 0.016, 0.055)], [0.062, 0.078, 0.066]), SHADOW, "body")
    b.add("arm", tube([(-0.012, -0.05, 0.12), (-0.018, -0.1, 0.086), (-0.014, -0.128, 0.052), (-0.016, -0.148, 0.033)], [0.034, 0.025, 0.02, 0.023]), SHADOW, "body")
    for i, (a, L) in enumerate(((64, 0.078), (24, 0.092), (-10, 0.094), (-44, 0.084))):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); o = np.array([-0.016, -0.146, 0.03]) + d * 0.012
        b.add(f"finger{i}", tube([o, o + d * L * 0.42 + (0, 0, 0.013), o + d * L * 0.76 + (0, 0, -0.004), o + d * L + (0, 0, -0.024)], [0.0135, 0.0115, 0.0085, 0.0035]), SHADOW, "body")
    b.paint(lambda P: 0.8 * inside(P[:, 1] + 0.085, 0.05) * smoothstep(0.02, 0.05, P[:, 2]) * inside(P[:, 2] - 0.09, 0.03), SHADOW_LT, on=["arm", "finger"])


def add_tail(b):
    P = [(0.045, 0.085, 0.115), (0.105, 0.115, 0.1), (0.152, 0.135, 0.122), (0.166, 0.142, 0.17), (0.18, 0.142, 0.218), (0.215, 0.135, 0.243), (0.254, 0.126, 0.24)]
    def cloths(t, a):
        c = np.where((t < 0.34)[:, None], srgb(BLUE), np.where((t < 0.74)[:, None], srgb(CREAM), srgb(LAV))); return c * (0.86 + 0.14 * np.cos((a - 0.1) * 2 * math.pi))[:, None]
    L = tinted(b, "tail", P, [0.02, 0.022, 0.025, 0.029, 0.033, 0.036, 0.035], cloths, "tail", seg=18, n=48, surface="cloth"); T = np.gradient(L, axis=0)
    for i, t in enumerate((0.34, 0.74)):
        j = int(round(t * 47)); a, e = axes(unit(*T[j])); w = np.linspace(0, 2 * math.pi, 26); N = np.outer(np.cos(w), a) + np.outer(np.sin(w), e); r = np.interp(t, np.linspace(0, 1, 7), [0.02, 0.022, 0.025, 0.029, 0.033, 0.036, 0.035])
        bars(b, f"tailsew{i}", L[j] + N * r, N, "tail", gap=0.0185, long=0.0095, wide=0.0026, lift=0.0005)


# ---- the eyes, sewn and drawn on the mask --------------------------------------------------------------------------------
def spiral(r0, r1, turns, w, n=40):
    t = np.linspace(0, 1, n); a = 2 * math.pi * turns * t + 0.6; r = r0 + (r1 - r0) * t; h = w / 2 * np.interp(t, [0, 0.1, 0.9, 1], [0.5, 1, 1, 0.4])
    return [((q + g) * math.cos(x), (q + g) * math.sin(x)) for q, g, x in zip(r, h, a)] + [((q - g) * math.cos(x), (q - g) * math.sin(x)) for q, g, x in zip(r[::-1], h[::-1], a[::-1])]


def eyes(b, state):
    base = 0.0083
    for s, side in ((1, "R"), (-1, "L")):
        at = lambda u, v, l, s=s: MASK_AT(s * (EYE_U + np.asarray(u)), EYE_V + np.asarray(v), np.asarray(l) + base)
        put = lambda nm, O, col, lift, fine=0.007: b.add(nm + side, cutout(at, O, lift, 0.005, fine), col, "head", fuse=False, surface="cloth")
        if state in ("Open", "Fierce"):
            if s > 0:                                                    # the button
                c = at([0.0], [0.0], 0.0)[0]; n = unit(*(at([0.0], [0.0], 0.01)[0] - c)); r = 0.0232
                b.add("button", lathe(c, n, [(0, -0.004), (r, -0.004), (r * 1.03, 0.003), (r * 0.95, 0.0075), (r * 0.8, 0.0075), (r * 0.74, 0.0045), (0, 0.0045)], seg=26), BUTTON, "head", fuse=False, surface="plastic")
                b.add("buttonrim", lathe(c, n, [(r * 1.12, -0.002), (r * 1.12, 0.0015), (r * 0.98, 0.0032), (r * 0.98, -0.002), (r * 1.12, -0.002)], seg=26), BUTTON_DK, "head", fuse=False, surface="plastic")
                x, y = axes(n)
                for g in (1, -1):
                    d = unit(*(x + y * g)); e = np.cross(n, d); b.add(f"cross{g}", hull([c + d * p * 0.0118 + e * q * 0.0029 + n * z for p in (-1, 1) for q in (-1, 1) for z in (0.003, 0.0078 + 0.0008 * g)], merge=0), THREAD, "head", fuse=False, surface="cloth")
            else:
                put("spiral", spiral(0.0028, 0.0205, 2.35, 0.0048), THREAD, 0.0022)
            if state == "Fierce":                                        # a brow sewn low toward the nose, the cloth drawn down behind it
                put("lid", [(-0.036, 0.0005), (0.03, 0.019), (0.027, 0.0275), (0.0, 0.03), (-0.026, 0.022)], MASK, 0.0105); put("brow", so.stroke([(-0.036, 0.001), (0, 0.0115), (0.036, 0.0215)], 0.0085), THREAD, 0.013)
        else:
            line = {"Shut": [(-0.023, 0.004), (-0.012, -0.005), (0, -0.008), (0.012, -0.005), (0.023, 0.004)], "Smile": [(-0.023, -0.008), (-0.012, 0.004), (0, 0.008), (0.012, 0.004), (0.023, -0.008)]}
            if state == "Squeeze":
                put("sq0", so.stroke([(0.02, 0.0165), (0, 0.0085), (-0.021, 0.0)], 0.0075), THREAD, 0.0026); put("sq1", so.stroke([(0.02, -0.0165), (0, -0.0085), (-0.021, 0.0)], 0.0075), THREAD, 0.0032)
            else:
                put("lash", so.stroke(line[state], 0.0062), THREAD, 0.0026); sewn(b, "lashsew" + side, at, line[state], "head", gap=0.0125, long=0.0075, wide=0.0022, lift=0.002)


def masqueradoll(src, out):
    b = Bird(Kit(src, coat="cloth"))
    add_hood(b); add_shadow(b)
    tree = b.skin(0.0052, 4)
    add_ears(b); add_mask(b); hood_seams(b, tree); add_capes(b); add_tail(b)
    b.build(voxel=0.0052, smooth=4, band=0.004, wband=0.03)
    states(b, lambda s: eyes(b, s))
    b.k.export(out)


if __name__ == "__main__":
    masqueradoll(*args())
