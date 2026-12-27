# Perfumelle (No. 2683 of our own, grown from Aromatisse) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/perfumelle.py -- <the export's Perfumelle.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kalos/2683-Perfumelle.jpg): a tall rose-red bird at court. Its white curls have
# become a powdered wig of three tiers with pink feathers pinned in it and rolls of curls at its cheeks; a pale mask runs into
# a long curved beak; a violet ruff with a bib; two wings folded before the breast; a great round bustle of feathers behind,
# and a train of lilac plumes sweeping the ground. Measures are shares of its height.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, sheet, srgb, inside, smoothstep, unit, spline, scroll, args, outward, sibling

gl = sibling("glacirune"); Bird, ramp, vane = gl.Bird, gl.ramp, gl.vane
cutout = sibling("totemsight").cutout
ph = sibling("pharaurum"); eyes5, cast_on, tinted_tube = ph.eyes5, ph.cast_on, ph.tinted_tube
petal = sibling("sporepugil").petal
stroke = sibling("somnarna").stroke
reweigh = sibling("nimbolga").reweigh

SIZE = 0.63
WIG, WIGSH, WIGLINE = "#F9ECF3", "#E2B2CD", "#C07FA8"
ROSE, ROSELT, ROSEDK, WINE = "#CB5788", "#E886B0", "#A83772", "#83245A"
BODY, BODYLO, BODYDK = "#C2406E", "#A62A5A", "#9A2246"            # its own feathers are crimson, redder than the wings' rose, the bustle more purple: the shiny parts them
TAILDK, TAIL, TAILMD, TAILLT = "#802A68", "#A63A84", "#CC62A4", "#EE9CCA"
MASK, BEAK, BEAKTIP = "#FAD3DF", "#F8C2B8", "#E8A096"
VIOLET, VIOLETLT, VIOLETDK = "#6E4A9C", "#8C68BC", "#4D3278"
LILAC, LILACLT, PINK = "#A884D2", "#CDA2E0", "#EFA0C6"; PLUME, PLUMELT = "#7468C8", "#9488E0"      # the train's violet, bluer than the ruff's
INK, IRIS, SHADOW = "#2A1026", "#8E2C66", "#B23C78"
HC, HR = np.array([0, -0.046, 0.642]), np.array([0.082, 0.078, 0.074])


def low(P):
    """How far down the body a place is: crimson at the breast, deeper toward the thighs."""
    return smoothstep(0.42, 0.24, np.atleast_2d(P)[:, 2])


# ==== the body ==================================================================================================================
def add_body(b):
    b.add("trunk", tube([(0, -0.03, 0.51), (0, -0.064, 0.44), (0, -0.06, 0.36), (0, -0.034, 0.282), (0, -0.008, 0.214)], [0.064, 0.085, 0.084, 0.072, 0.056]), BODY, "body")      # a long breast and belly that run down into the thighs
    b.add("rump", ell((0, 0.075, 0.375), (0.08, 0.075, 0.075)), BODY, "body")
    b.add("neck", tube([(0, -0.03, 0.5), (0, -0.04, 0.57), (0, -0.045, 0.62)], [0.056, 0.05, 0.05]), BODY, "head")
    b.add("head", ell(HC, HR), BODY, "head")
    b.add("brow", ell((0, -0.085, 0.655), (0.066, 0.044, 0.044)), BODY, "head")
    b.add("thigh", tube([(0.05, 0.005, 0.29), (0.054, 0.004, 0.215), (0.054, 0.004, 0.178)], [0.058, 0.047, 0.028]), BODY, "body", mirror=True)
    b.add("bustle", ell(BC, BR * 0.86), TAIL, "body")
    b.paint(low, BODYLO, on=["trunk", "thigh", "rump"]); b.paint(lambda P: 0.9 * inside(np.abs(P[:, 2] - 0.256) - 0.014, 0.016) * inside(P[:, 1], 0.05), BODYDK, on=["trunk", "thigh"])
    # the mask: from the brow down to under the eyes, its corners at the temples
    def mask(P):
        x = np.abs(P[:, 0]); low = 0.612 + 0.5 * np.clip(x - 0.03, 0, 1) ** 1.2
        return inside(low - P[:, 2], 0.0025) * inside(P[:, 1] + 0.056 - 0.1 * np.clip(P[:, 2] - 0.62, 0, 0.06), 0.003)
    b.paint(mask, MASK, on=["head", "brow", "neck"])


def add_legs(b):
    for i in range(9):
        a = 2 * math.pi * i / 9; o = np.array([math.sin(a), -math.cos(a), 0])
        petal(b, f"cuff{i}", np.array((0.054, 0.004, 0.222)) + o * 0.032, (o[0] * 0.25, o[1] * 0.25, -1), o, 0.075, 0.04, [(0, BODYLO), (0.45, BODYLO), (1, BODYDK if i % 2 else BODYLO)], "body", curl=0.12, mirror=True)
    b.add("shank", outward(tube([(0.054, 0.004, 0.21), (0.056, 0.014, 0.12), (0.056, 0.004, 0.028)], [0.017, 0.0155, 0.018], seg=12, per=5)), WINE, "body", fuse=False, mirror=True, surface="scales")
    for i, (a, L) in enumerate(((-34, 0.085), (0, 0.1), (34, 0.085), (180, 0.05))):
        d = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0]); o = np.array([0.056, 0.004, 0.026])
        b.add(f"toe{i}", outward(tube([o, o + d * L * 0.5 - (0, 0, 0.004), o + d * L * 0.85 - (0, 0, 0.012), o + d * L - (0, 0, 0.02)], [0.0165, 0.0135, 0.0115, 0.004], seg=10, per=3)), WINE, "body", fuse=False, mirror=True, surface="scales")


def seat(tree, c, d):
    """The skin met by a ray that comes from outside toward c against d: the place and its normal."""
    d = unit(*d); h = tree.ray_cast(Vector(np.array(c, float) + d * 0.5), Vector(-d)); return np.array(h[0]), np.array(h[1])


def add_belly(b, tree):
    """Its belly's down in two lapped coats, each a sheet laid close on the skin with only its hem cut into a few broad
    uneven tips, shaded where the coat above it ends; the thighs' cuffs are the third."""
    rs = np.random.RandomState(83); wide = 128.0; tip = [(0.0, 0.0), (0.17, 0.4), (0.36, 0.82), (0.5, 1.0), (0.66, 0.8), (0.84, 0.38)]
    for r, (top, hem, out, stops) in enumerate(((0.42, 0.28, 0.0, ((0.24, BODYLO), (0.29, BODYLO), (0.325, BODYDK), (0.4, BODYDK))), (0.46, 0.372, 0.0055, ((0.32, BODY), (0.45, BODY))))):
        H, a = [], -wide
        while a < wide:                                                    # each tip as wide and as long as chance has it, leaning its own way
            w, L, k = rs.uniform(28, 41), rs.uniform(0.032, 0.056), rs.uniform(0.75, 1.3); H += [(a + w * t ** k, hem - L * h) for t, h in tip]; a += w
        A, Z = np.array(H).T; T = np.linspace(0, 1, 8); G = np.zeros((len(A), len(T), 3))
        for i in range(len(A)):
            d = np.array([math.sin(math.radians(A[i])), -math.cos(math.radians(A[i])), 0])
            for j, t in enumerate(T):
                G[i, j] = seat(tree, (0, -0.04, top + (Z[i] - top) * t), d)[0] + d * (0.0025 + out + 0.008 * t ** 2)
        V, F = outward(sheet(lambda u, v: G, len(A), len(T), 0.009)); b.add(f"coat{r}", (V, F), None, "body", tint=ramp(np.asarray(V)[:, 2], stops), fuse=False, surface="leaf")


def add_plumage(b, tree):
    # the violet ruff, three rounds of feathers standing out from the neck, and the bib under it
    for r, (z, n, L, w, up, tone) in enumerate(((0.505, 15, 0.085, 0.056, -0.55, (VIOLETDK, VIOLET)), (0.525, 14, 0.088, 0.055, -0.08, (VIOLET, VIOLETLT)), (0.542, 13, 0.07, 0.048, 0.35, (VIOLETDK, VIOLET)))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (r % 2)) / n; o = np.array([math.sin(a), -math.cos(a), 0]); p = np.array([0, -0.035, z]) + o * (0.044, 0.046, 0)
            petal(b, f"ruff{r}_{i}", p, o + (0, 0, up), (0, 0, 1.0) - o * 0.2, L * (1 + 0.1 * math.sin(i * 2.3 + r)), w, [(0, tone[0]), (0.5, tone[0]), (1, tone[1])], "body", curl=-0.12, thick=0.014, shape=(0.6, 0.95, 1, 0.7, 0.04))
    for r, (z, xs, L) in enumerate(((0.415, (0.0,), 0.085), (0.445, (-0.026, 0.026), 0.085), (0.478, (-0.042, 0.0, 0.042), 0.085))):
        for i, x in enumerate(xs):
            p, m = seat(tree, (x, -0.03, z), (0, -1, 0.1)); petal(b, f"bib{r}{i}", p + m * (0.01 + 0.004 * r) + (0, 0, 0.03), (x * 0.8, -0.05, -1), m, L, 0.05, [(0, VIOLET), (0.55, VIOLET if r % 2 else VIOLETDK), (1, VIOLETLT)], "body", curl=0.06, thick=0.014)


BC, BR = np.array([0, 0.225, 0.4]), np.array([0.128, 0.13, 0.15])


def add_bustle(b):
    """Broad feathers that spring from where it meets the back, fall over it and end in tips of their own, the small light ones on top."""
    pole = unit(0, -0.6, 0.8); x = np.array([1.0, 0, 0]); y = np.cross(pole, x); rs = np.random.RandomState(2683)
    for r, (t, n, L, w, tone, out) in enumerate(((100, 9, 0.18, 0.125, (TAILDK, TAIL, TAIL), 0.22), (74, 9, 0.18, 0.12, (TAILDK, TAIL, TAILMD), 0.32), (47, 8, 0.15, 0.108, (TAIL, TAILMD, TAILMD), 0.34), (22, 6, 0.115, 0.088, (TAILMD, TAILLT, TAILLT), 0.3))):
        for i in range(n):                                              # no two alike, or they are a flower: each a little off its place, longer or shorter, all of them hanging
            a = 2 * math.pi * (i + 0.5 * (r % 2) + rs.uniform(-0.16, 0.16)) / n; t_ = t + rs.uniform(-7, 7); f = lambda q: pole * math.cos(math.radians(q)) + (x * math.cos(a) + y * math.sin(a)) * math.sin(math.radians(q))
            u, v = f(t_), f(t_ + 24); p, q = BC + BR * u * 0.93, BC + BR * v * 0.93; m = unit(*(unit(*(u / BR)) + unit(*(v / BR)))); d = unit(*(unit(*(q - p)) + m * out + np.array([0, 0.06, -0.22])))
            petal(b, f"round{r}_{i}", p - m * 0.012, d, m, L * rs.uniform(0.86, 1.16), w * rs.uniform(0.92, 1.08), [(0, tone[0]), (0.35, tone[0]), (0.6, tone[1]), (1, tone[2])], "body", curl=-0.22, thick=0.018, shape=(0.62, 0.92, 1.0, 0.95, 0.72, 0.16), sway=rs.uniform(-0.09, 0.09))


def add_train(b):
    for i, (x, bend, up, L, w, c) in enumerate(((0.0, 0.0, 0.012, 1.0, 0.075, (PLUMELT, LILAC, LILACLT)), (-0.05, -0.05, 0.016, 0.95, 0.07, (LILAC, LILACLT, PINK)), (0.05, 0.07, 0.016, 1.03, 0.07, (LILAC, LILACLT, PINK)), (-0.085, -0.09, 0.03, 0.86, 0.062, (PLUME, PLUMELT, LILAC)),
                                                    (0.09, 0.14, 0.03, 0.98, 0.066, (PLUME, PLUMELT, LILAC)), (0.02, 0.05, 0.075, 0.9, 0.066, (PLUME, PLUMELT, LILAC)), (-0.03, -0.02, 0.09, 0.78, 0.062, (LILAC, LILACLT, PINK)), (0.075, 0.13, 0.1, 0.82, 0.062, (LILAC, LILACLT, PINK)), (-0.06, -0.06, 0.11, 0.62, 0.055, (PLUME, PLUMELT, LILAC)), (0.03, 0.08, 0.15, 0.62, 0.055, (PLUME, LILAC, LILACLT)))):
        P = [(x * 0.6, 0.19, 0.31), (x * 0.95, 0.205 + 0.05 * L, 0.2 + up * 0.55), (x * 1.15 + bend * 0.35, 0.225 + 0.13 * L, 0.075 + up * 0.8), (x * 1.3 + bend * 0.7, 0.23 + 0.22 * L, 0.022 + up), (x * 1.4 + bend * 1.05, 0.235 + 0.305 * L, 0.034 + up)]
        line = spline(P, n=24); t = np.linspace(0, 1, 24); h = w / 2 * np.interp(t, [0, 0.15, 0.45, 0.75, 0.87, 0.95, 1], [0.45, 0.7, 0.9, 1.0, 0.8, 0.42, 0.03])
        nick = 1 - 0.3 * np.exp(-((t - 0.62) / 0.018) ** 2) - 0.25 * np.exp(-((t - 0.8) / 0.018) ** 2)
        (V, F), s, u, f = vane(line, h * nick, h, (0.1, 0.55, 0.85), 0.016)
        C = ramp(s, [(0, c[0]), (0.45, c[1]), (0.9, c[2]), (1, c[2])]) * (1 - 0.18 * (u > 0.5) + 0.1 * (np.abs(u) < 0.2))[:, None]
        b.add(f"train{i}", (V, F), None, "body", tint=np.clip(C, 0, 1), fuse=False, surface="leaf")


def add_wings(b):
    """Each wing bent at the elbow, its fingers of feather laid on the ruff, its long feathers hanging from the arm."""
    S, E, W = np.array([0.082, -0.005, 0.478]), np.array([0.164, 0.004, 0.41]), np.array([0.066, -0.152, 0.46])
    b.add("upper", tube([S, (S + E) / 2 + (0.012, 0, 0.012), E], [0.043, 0.038, 0.03]), ROSE, "arm{s}", mirror=True)
    b.add("fore", tube([E, (E + W) / 2 + (0.02, -0.018, 0), W], [0.03, 0.025, 0.018]), ROSE, "arm{s}", mirror=True)
    L = spline([S + (0, 0.02, 0), (S + E) / 2 + (0.02, 0.01, 0.01), E + (0.006, -0.006, 0), E + (W - E) * 0.36 + (0.016, -0.008, 0)], n=30)      # they end short of the hand: the body shows between
    face = lambda q: unit(math.cos(math.radians(48 - 74 * q)), math.sin(math.radians(48 - 74 * q)), 0.18)
    for i in range(8):                                                             # the long feathers, wine to lilac
        q = i / 7; p = L[int(q * 29)]; f = face(q)
        petal(b, f"long{i}", p - f * 0.006, (0.12 - 0.05 * q, 0.35 - 0.5 * q, -1), f, 0.275 - 0.1 * q ** 1.5, 0.062, [(0, ROSEDK), (0.5, ROSEDK), (0.62, ROSE), (0.74, LILACLT), (1, LILAC)], "arm{s}", curl=0.05, thick=0.014, mirror=True, shape=(0.6, 0.95, 1, 0.75, 0.04))
    for i in range(8):
        q = i / 7; p = L[int(q * 29)]; f = face(q)
        petal(b, f"mid{i}", p + f * 0.012 + (0, 0, 0.004), (0.14, 0.3 - 0.5 * q, -1), f, 0.175 - 0.055 * q, 0.056, [(0, ROSE), (0.55, ROSEDK), (1, ROSE)], "arm{s}", curl=0.05, thick=0.014, mirror=True, shape=(0.6, 0.95, 1, 0.8, 0.05))
    for i in range(7):
        q = i / 6; p = L[int(q * 29)]; f = face(q)
        petal(b, f"small{i}", p + f * 0.026 + (0, 0, 0.018), (0.15, 0.25 - 0.5 * q, -1), f, 0.105 - 0.025 * q, 0.054, [(0, ROSE), (0.5, ROSELT), (1, ROSELT)], "arm{s}", curl=0.03, thick=0.014, mirror=True, shape=(0.7, 1, 1, 0.8, 0.05))
    for i, (dz, l) in enumerate(((0.012, 0.075), (-0.004, 0.08), (-0.02, 0.066))):
        petal(b, f"finger{i}", W + (0.008, 0.004, dz * 0.4), (-0.85, -0.22, 0.15 + dz * 14), (0.1, -1, 0.2), l, 0.03, [(0, ROSE), (1, ROSELT)], "arm{s}", curl=0.05, thick=0.017, mirror=True)


# ==== the wig ===================================================================================================================
PUFFS = [((0, -0.058, 0.728), (0.074, 0.054, 0.056)), ((0.056, -0.04, 0.722), (0.05, 0.052, 0.05)), ((-0.056, -0.04, 0.722), (0.05, 0.052, 0.05)), ((0, 0.03, 0.68), (0.098, 0.075, 0.085)),
         ((0.008, -0.01, 0.806), (0.076, 0.072, 0.06)), ((0.068, 0.006, 0.796), (0.056, 0.066, 0.058)), ((-0.066, 0.004, 0.79), (0.056, 0.064, 0.056)), ((0, 0.07, 0.765), (0.094, 0.062, 0.078)),
         ((-0.004, 0.056, 0.912), (0.07, 0.078, 0.082)), ((0.058, 0.066, 0.898), (0.054, 0.068, 0.068)), ((-0.06, 0.066, 0.894), (0.054, 0.068, 0.066)), ((0, 0.108, 0.886), (0.078, 0.06, 0.078))]


def add_wig(b):
    for i, (c, r) in enumerate(PUFFS):
        b.add(f"puff{i}", ell(c, r, sub=3), WIG, "head")
    C, R = np.array([p[0] for p in PUFFS]), np.array([p[1] for p in PUFFS]); far = lambda P: (np.linalg.norm((P[:, None] - C[None]) / R[None], axis=2) - 1) * R.mean(1)[None]
    def under(P):
        i = far(P).argmin(1); return 0.9 * smoothstep(0.35, -0.7, (P[:, 2] - C[i, 2]) / R[i, 2])
    def cleft(P):
        D = np.sort(far(P), axis=1); return 0.8 * inside(D[:, 1] - D[:, 0] - 0.004, 0.007)
    b.paint(under, WIGSH, on=["puff"]); b.paint(cleft, WIGLINE, on=["puff"])
    # three rolls of curls at each cheek, a spiral on each end
    for s in (1, -1):
        for i, (y, z, r) in enumerate(((-0.012, 0.672, 0.034), (0.0, 0.625, 0.031), (0.012, 0.583, 0.027))):
            for j, dy in enumerate((0.0, 0.05)):
                c = np.array([s * (0.092 - 0.006 * i - 0.012 * j), y + dy, z - 0.006 * j]); V, F = ell(c, (r * 0.95, r, r * 0.92), sub=3)
                b.add(f"curl{s}{i}{j}", (V, F), None, "head", tint=ramp((V[:, 2] - z) / r, [(-1, WIGSH), (-0.1, WIG), (1, WIG)]), fuse=False, surface="hair")
                if j == 0:
                    n = unit(s * 0.92, -0.38, 0.06); b.add(f"spiral{s}{i}", outward(scroll(c + n * r * 0.86, n, (0, 0.3, 1), r * 0.12, r * 0.62, 1.35, (0.0028, 0.0042), hand=s)), WIGLINE, "head", fuse=False)



def add_pins(b, tree):
    """Little pink feathers with a blossom at their root, pinned where the tiers meet, and a scroll on each topmost curl."""
    for s in (1, -1):
        p, n = seat(tree, (0, 0.05, 0.9), (s * 0.8, -0.6, 0)); b.add(f"scroll{s}", outward(scroll(p + n * 0.001, n, (0, 0, 1), 0.005, 0.03, 1.4, (0.0035, 0.0055), hand=s)), WIGLINE, "head", fuse=False)
    for i, (d, z, y0, turn, g) in enumerate((((0.8, -0.6, 0), 0.735, 0.0, 20, 1.0), ((1, -0.15, 0), 0.848, 0.02, 25, 1.05), ((-1, -0.35, 0), 0.755, 0.0, -20, 0.9), ((-0.95, -0.4, 0), 0.858, 0.03, -25, 1.0), ((-0.5, 0.85, 0), 0.83, 0.04, 30, 1.0))):
        p, n = seat(tree, (0, y0, z), d); up = np.array([0, 0, 1.0]); s = unit(*np.cross(up, n)); q = unit(*(n * 0.75 + s * (0.5 if turn > 0 else -0.5) + up * 0.15))
        for j, (a, l) in enumerate(((0.75, 0.075), (0.1, 0.085), (-0.6, 0.06))):
            petal(b, f"pin{i}{j}", p, unit(*(q * math.cos(a) + up * math.sin(a))), n * 0.3 - s * np.sign(turn) * 0.8 + (0, 0, 0.01), l * g, 0.034, [(0, "#E07AA6"), (0.4, "#F2A3C2"), (1, "#F9C3D6")], "head", curl=0.1, thick=0.012)
        for j in range(3):
            a = 2.1 * j; b.add(f"bud{i}{j}", ell(p + n * 0.008 + (s * math.cos(a) + up * math.sin(a)) * 0.0115, (0.0125,) * 3, sub=2), "#E77FA9", "head", fuse=False)


# ==== the face ==================================================================================================================
def add_face(b, tree):
    shp, C = tinted_tube([(0, -0.095, 0.634), (0, -0.134, 0.637), (0, -0.168, 0.627), (0, -0.19, 0.604), (0, -0.195, 0.579)], [0.034, 0.028, 0.022, 0.0135, 0.003], [(0, BEAK), (0.7, BEAK), (1, BEAKTIP)], seg=16)      # short, and hooked at its end
    b.add("beak", shp, None, "head", tint=C, fuse=False, surface="shell")
    F = cast_on(tree, (0.0, -1, 0))
    def lay(name, pts, colour, lift=0.0025):
        for s in (1, -1):
            G = cast_on(tree, (s * 0.5, -0.86, 0.05), o=(s * 0.043, -0.1, 0.652)); b.add(f"{name}{s}", cutout(G, [(s * u, v) for u, v in pts], lift, 0.005, 0.012), colour, "head", fuse=False)
    lay("lid", [(-0.03, 0.006), (-0.012, 0.028), (0.012, 0.032), (0.034, 0.022), (0.03, 0.008), (0.0, 0.014)], SHADOW)
    for i, (u, v, a) in enumerate(((0.026, 0.012, 0.35), (0.031, 0.008, 0.02), (0.019, 0.017, 0.75))):
        lay(f"lash{i}", [(u - 0.006, v + 0.004), (u + 0.021 * math.cos(a), v + 0.021 * math.sin(a) + 0.004), (u + 0.001, v - 0.004)], INK, 0.006)
    b.add("nostril", ell((0.0165, -0.14, 0.647), (0.004, 0.009, 0.0035), sub=2), BEAKTIP, "head", fuse=False, mirror=True)


ALMOND = [(-1.0, -0.62), (-0.6, 0.1), (0.03, 0.5), (0.6, 0.62), (1.05, 0.55), (0.9, -0.1), (0.5, -0.66), (0.04, -0.9), (-0.55, -0.9)]


def look(u, v):
    C = np.tile(srgb("#F6E4EC"), (len(u), 1)); r = np.hypot((u - 0.05) / 0.62, (v + 0.12) / 0.86)
    C[r < 1] = srgb(IRIS); C[r < 0.55] = srgb(INK); C[np.hypot((u + 0.16) / 0.17, (v - 0.18) / 0.22) < 1] = srgb("#FFF6FA")
    C[(v - 0.45 - 0.16 * u) > -0.12] = srgb(INK)
    return C


def perfumelle(src, out):
    k = Kit(src, coat="fur"); b = Bird(k, SIZE)
    add_body(b); tree = b.skin(0.0085)
    add_face(b, tree); add_plumage(b, tree); add_belly(b, tree); add_bustle(b); add_train(b); add_legs(b); add_wings(b)
    parts = [dict(p) for p in k.parts]
    ob = b.build(voxel=0.0095, smooth=3, band=0.004, wband=0.03)
    P, F, _ = k.surfaces[k.name]; t = BVHTree.FromPolygons(P.tolist(), F); places = []
    for s in (1, -1):
        n = unit(s * 0.5, -0.86, 0.05); o = b.out((s * 0.043, -0.1, 0.65)); h = t.ray_cast(Vector(o + n * 0.2), Vector(-n)); places.append((np.array(h[0]), n))
    eyes5(Bird(k), k.name, places, (0.0315 * SIZE, 0.0225 * SIZE), ALMOND, look, MASK, INK, rim=INK, rimwide=1.2, cut=(0.12, 0.5), lift=-0.001, lw=0.18)
    add_wig(b); wig = b.skin(0.011); add_pins(b, wig)
    b.build(voxel=0.011, smooth=4, band=0.006, wband=0.03, name="wig")
    k.export(out)


if __name__ == "__main__":
    perfumelle(*args())
