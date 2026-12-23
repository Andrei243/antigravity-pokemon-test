# Sandcitadel (No. 2770 of our own, grown from Palossand) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/sandcitadel.py -- <the export's Sandcitadel.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2770-Sandcitadel.jpg) and its three views: Palossand's castle grown
# into a citadel of three towers, a great one in the middle and one leaning out of each shoulder, over a round bailey
# with merlons of its own, a gate with a raised portcullis and windows lit violet; two sand arms, each ending in a
# child's shovel, a red one and a blue one; round its foot a moat of dark wet sand that curls up in waves. Its eyes are
# the great tower's two windows, as Palossand's are its keep's.
# Joints: body (0, 0, 0.315), arm (0.199, 0.011, 0.084): the drawn arms hang from shoulders far over that joint, so they
# follow it by a small share. Importable: crown (a flared, broken battlement on any axis), scoop (a toy shovel's blade).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, scroll, srgb, inside, smoothstep, unit, spline, axes, outward, tri, sheet, sibling, args

g_ = sibling("glacirune"); Bird, ramp = g_.Bird, g_.ramp
cutout = sibling("totemsight").cutout; so = sibling("somnarna"); states = sibling("raitenko").states; eased = sibling("mephitarch").eased
q_ = sibling("dryadeon"); seen, stroke = q_.seen, q_.stroke; boulder = sibling("terrakhan").boulder; normals = sibling("guillotyne").normals

SAND, LIT, SHADE, WET = "#BDA073", "#CDB387", "#8C6E52", "#7A5C49"
MOAT, MOATL, MOATD = "#5B4150", "#7D6071", "#3F2C38"
FRAME, GLOW, PALE, DEEP, IRON = "#71546E", "#A565F5", "#D3A2FF", "#33213E", "#5E5663"
RED, BLUE, WOOD = ("#A4473A", "#C26A58", "#6E2F29"), ("#4C7CAB", "#7BA6CC", "#33567C"), "#6B5046"
STONE, SHELL, SHELLD = ("#6E6C76", "#908E98", "#4A4852"), "#B99AAE", "#7F6278"
VOXEL = 0.0074

KEEP = [(0.12, 0.40), (0.098, 0.48), (0.088, 0.56), (0.082, 0.64), (0.0815, 0.668)]                  # the great tower: radius, height
BAILEY = [(0.232, 0.035), (0.218, 0.09), (0.202, 0.17), (0.185, 0.26), (0.171, 0.35), (0.158, 0.43), (0.152, 0.486)]
DEPTH = 0.94                                                                                          # the bailey, front to back


def sandy(V, F, base=SAND, lit=LIT, shade=SHADE):
    n = normals(np.asarray(V), F) @ unit(0.2, -0.5, 0.84)
    return ramp(n, [(-1, shade), (-0.8, "#A28760"), (-0.2, "#B0946A"), (0.25, base), (0.6, base), (1, lit)])


def ragged(V, seed, amp):
    """Sand is never smooth: a deform that wears a surface a little unevenly."""
    x, y, z = V[:, 0] * 23, V[:, 1] * 23, V[:, 2] * 23
    return amp * (np.sin(x + seed) * np.cos(1.3 * y - seed) + np.sin(1.7 * z + 0.6 * x + 2 * seed) + 0.6 * np.cos(2.3 * y + z))


def heap(profile, sy=1.0, c=(0, 0, 0), axis=(0, 0, 1), seed=0, amp=0.0035):
    V, F = lathe(c, axis, [(0, profile[0][1])] + profile + [(0, profile[-1][1])], seg=56)
    c = np.array(c, float); a = unit(*axis); r = (V - c) - np.outer((V - c) @ a, a); L = np.linalg.norm(r, axis=1, keepdims=True)
    V = V + r / np.maximum(L, 1e-6) * ragged(V, seed, amp)[:, None] * (L > 1e-6)
    V[:, 1] = c[1] + (V[:, 1] - c[1]) * sy
    return outward((V, F))


def crown(b, name, c, axis, r, h, teeth, bone, seed=0, turn=0.0, low=None, wide=0.54):
    """
    A battlement: a flared ring standing on c along axis, r its outer radius and h its height to the merlons' tops, the
    merlons unlike and a little broken, its well dark. low: the height of the ring without them.
    """
    rs = np.random.RandomState(seed); a = unit(*axis); X, Y = axes(a); c = np.array(c, float); low = low or h * 0.62; per = 6; n = teeth * per
    T = np.linspace(0, 2 * math.pi, n, endpoint=False) + turn; H = np.empty(n); G = rs.uniform(0.86, 1.12, teeth)
    R = []
    for f, z in ((0.80, -0.16), (0.93, -0.02), (1.0, 0.10), (1.0, 0.5)):
        R.append([c + (X * math.cos(t) + Y * math.sin(t)) * r * f + a * h * z for t in T])
    top = []
    for i, t in enumerate(T):
        k, m = divmod(i, per); up = m in (1, 2, 3, 4); z = low + (h * G[k] - low) * (1.0 if up else 0.0) + (rs.uniform(-0.05, 0.03) * h if up else 0)
        s = {0: -0.4, 1: -0.62, 2: -0.25, 3: 0.25, 4: 0.62, 5: 0.4}[m]                                   # a merlon's flanks stand upright
        w = turn + 2 * math.pi * (k + 0.5) / teeth + s * wide * 2 * math.pi / teeth * (1.0 if up else 1.55)
        H[i] = z; top.append(X * math.cos(w) + Y * math.sin(w))
    top = np.array(top)
    R += [c + top * r * 1.0 + a * (H * 0.93)[:, None], c + top * r * 0.965 + a * H[:, None], c + top * r * 0.75 + a * H[:, None], c + top * r * 0.7 + a * (H * 0.9)[:, None], c + top * r * 0.68 + a * h * 0.3]
    R = np.array([np.asarray(q) for q in R]); m = len(R); V = np.vstack([R.reshape(-1, 3), (c - a * h * 0.16)[None], (c + a * h * 0.3)[None]])
    F = [[i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j] for i in range(m - 1) for j in range(n)]
    F += [[m * n, (j + 1) % n, j] for j in range(n)] + [[m * n + 1, m * n - n + j, m * n - n + (j + 1) % n] for j in range(n)]
    V, F = outward((V, F)); C = sandy(V, F); C[m * n - 2 * n:] = srgb(WET); C[m * n - n:m * n] = srgb("#4B382F"); C[-1] = srgb("#4B382F"); C[:n] = srgb(SHADE)
    V = np.array([V[i] for f in F for i in f]); C = np.array([C[i] for f in F for i in f]); G, at = [], 0       # hard edges: every face its own points
    for f in F:
        G.append(list(range(at, at + len(f)))); at += len(f)
    b.add(name, (V, G), None, bone, tint=C, fuse=False)


def arched(w, h, k=0.42, n=7, sill=0.0):
    """A pointed window's outline, its middle at nought, w and h its half sizes."""
    P = [(-w, -h), (w, -h), (w, h * (1 - 2 * k) + sill)]
    for i in range(1, n):
        t = i / n; P.append((w * (1 - t ** 1.9), h * (1 - 2 * k) + 2 * k * h * t))
    P.append((0, h * 1.02)); return P + [(-x, y) for x, y in P[2:-1][::-1]]


def panes(u, v, w, h):
    """The light in a window: palest low in the middle."""
    t = np.clip(np.hypot(u / w, (v + 0.35 * h) / (1.25 * h)), 0, 1); return ramp(t, [(0, PALE), (0.45, "#BC83FC"), (1, GLOW)])


def window(b, name, tree, p, n, w, h, bone="body"):
    """A lit window: a dark reveal, its light set in it."""
    at = seen(tree, p, n); n = unit(*n); x = unit(*np.cross((0, 0, 1), n)); y = np.cross(n, x); fine = w * 0.7
    b.add(name + "f", cutout(at, arched(w * 1.3, h * 1.14), 0.0035, 0.008, fine), FRAME, bone, fuse=False)
    V, F = cutout(at, arched(w, h * 0.93), 0.0062, 0.006, fine); q = V - np.array(p)
    b.add(name + "g", (V, F), None, bone, tint=panes(q @ x, q @ y, w, h), fuse=False, glow=GLOW)


def round_(profile, deg, z, sy=1.0, c=(0, 0)):
    """A place on a tower at deg round from the front (toward +X) and height z, and its way out."""
    a = math.radians(deg); r = np.interp(z, [p[1] for p in profile], [p[0] for p in profile]); return np.array([c[0] + r * math.sin(a), c[1] - r * math.cos(a) * sy, z]), unit(math.sin(a), -math.cos(a), 0.12)


def scoop(b, name, p, d, face, w, L, tones, bone, seed=0):
    """A toy shovel's blade from its neck p along d, its hollow toward face: a dished plate with a raised rim, its tip broken."""
    d = unit(*d); f = np.array(face, float); f = unit(*(f - d * (f @ d))); s = np.cross(d, f); rs = np.random.RandomState(seed); nu, nv = 15, 12; nick = 0.07 * tri(np.linspace(0, 3.2, nu)) + rs.uniform(-0.03, 0.03, nu)
    def at(u, v):
        x = 2 * u - 1; W = w / 2 * (0.62 + 0.38 * smoothstep(0, 0.22, v)) * (1 - 0.13 * smoothstep(0.6, 1, v)); y = v * L * (1 - nick[:, None] * smoothstep(0.75, 1, v)) - 0.02 * L * (1 - x * x) * (1 - v)
        z = 0.2 * w * np.abs(x) ** 2.6 + 0.1 * w * (1 - smoothstep(0, 0.2, v)) - 0.05 * w
        return np.array(p) + s * (x * W)[..., None] + d * y[..., None] + f * z[..., None]
    V, F = sheet(at, nu, nv, 0.0115); V, F = outward((V, F)); n = len(V) // 2; u, v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv), indexing="ij")
    e = np.tile(np.maximum(np.abs(u) ** 6, 1 - smoothstep(0, 0.16, v)).ravel(), 2); C = ramp(e, [(0, tones[0]), (0.45, tones[0]), (1, tones[1])])
    g = np.tile((np.sin(9 * u + 4 * v + seed) + np.sin(13 * v - 5 * u + 2 * seed) + 2.6 * (v - 0.75)).ravel(), 2); q = smoothstep(0.7, 1.0, g)[:, None] * 0.75; C = C * (1 - q) + srgb("#94734F") * q
    b.add(name, (V, F), None, bone, tint=C, fuse=False, surface="plastic")
    b.add(name + "neck", tube([np.array(p) - d * 0.03 + f * 0.004, np.array(p) + d * 0.012 + f * 0.003, np.array(p) + d * L * 0.34 + f * 0.0], [0.0135, 0.0135, 0.006], seg=10, per=3), tones[1], bone, fuse=False, surface="plastic")


def grip(b, name, p, d, face, tones, bone):
    """The other end of the shovel: a shaft of wood and a handle like a D, broad to face."""
    d = unit(*d); f = np.array(face, float); f = unit(*(f - d * (f @ d))); s = np.cross(d, f); p = np.array(p, float); q = p + d * 0.052
    b.add(name + "shaft", tube([p - d * 0.03, q], [0.0095, 0.009], seg=9), WOOD, bone, fuse=False, surface="leather")
    P = [q, q + d * 0.02 - s * 0.012, q + d * 0.046 - s * 0.031, q + d * 0.056 - s * 0.024, q + d * 0.056 + s * 0.024, q + d * 0.046 + s * 0.031, q + d * 0.02 + s * 0.012]
    n = len(P); V, F = [], []
    from sculptkit import loop
    b.add(name + "d", loop(P, 0.0098, seg=8, per=4), tones[0], bone, fuse=False, surface="plastic")


# ---- the citadel ----------------------------------------------------------------------------------------------------
TOWER = {}                                                                         # side: (foot, axis, length, r0, r1)
for s_, n_ in ((1, "R"), (-1, "L")):
    TOWER[n_] = (np.array([0.148 * s_, 0.004, 0.375]), unit(0.3 * s_, -0.05, 1), 0.196, 0.083, 0.062)
ARM = {"R": [(0.15, 0.005, 0.40), (0.212, -0.012, 0.355), (0.258, -0.03, 0.29), (0.262, -0.052, 0.212)], "L": [(-0.15, 0.005, 0.40), (-0.212, -0.012, 0.35), (-0.268, -0.034, 0.29), (-0.29, -0.058, 0.215)]}


def add_body(k):
    k.add("bailey", heap(BAILEY, DEPTH, seed=1), SAND, "body")
    k.add("foot", ell((0, 0, 0.055), (0.262, 0.226, 0.05)), SAND, "body")
    k.add("keep", heap(KEEP, 1.0, seed=2, amp=0.002), SAND, "body")
    k.add("keepfoot", ell((0, 0, 0.475), (0.125, 0.12, 0.07)), SAND, "body")
    k.add("spall", ell((0.07, 0.04, 0.52), (0.05, 0.05, 0.06)), SAND, "body")
    for s, side in ((1, "R"), (-1, "L")):
        o, a, L, r0, r1 = TOWER[side]
        k.add("turret" + side, heap([(r0, 0.0), (r0 * 0.9, L * 0.4), (r1, L)], 1.0, o, a, seed=5 + s, amp=0.002), SAND, "body")
        k.add("shoulder" + side, ell(np.array([0.17 * s, 0.002, 0.355]), (0.085, 0.084, 0.082)), SAND, "body")
        P = ARM[side]; bone = "arm" + side
        k.add("arm" + side, tube(P[:3], [0.067, 0.058, 0.057], seg=20), SAND, bone)
        d = unit(*(np.array(P[3]) - P[2])); k.add("fore" + side, heap([(0.052, -0.05), (0.06, 0.0), (0.0625, 0.05), (0.06, 0.098)], 1.0, P[2], d, seed=8 + s, amp=0.0025), SAND, bone)
    # the gate, cut deep into the front
    O = arched(0.077, 0.118, 0.27, 9); c = np.array([0, 0, 0.178]); P = [c + (x, y, z) for x, z in O for y in (-0.32, -0.075)]
    k.add("gate", hull(P, merge=1), DEEP, "body", carve=True)
    def gate(P):
        x, z = P[:, 0] / 0.083, (P[:, 2] - 0.178) / 0.124
        r = np.interp(P[:, 2], [p[1] for p in BAILEY], [p[0] for p in BAILEY]); front = -DEPTH * np.sqrt(np.clip(r * r - P[:, 0] ** 2, 0, None))
        return inside(np.maximum(np.abs(x) - np.sqrt(np.clip(1 - np.clip((z - 0.36) / 0.64, 0, 1) ** 2, 0, 1)), np.abs(z) - 1), 0.03) * (P[:, 1] < -0.06) * inside(front + 0.008 - P[:, 1], 0.005) * inside(0.068 - P[:, 2], 0.003)
    k.paint(gate, DEEP)
    k.paint(lambda P: 0.62 * inside(P[:, 2] - 0.085 - 0.02 * np.sin(9 * np.arctan2(P[:, 0], -P[:, 1])), 0.05), WET, on=["bailey", "foot"])
    k.paint(lambda P: 0.45 * inside(P[:, 2] - 0.3 + 0.16 * np.abs(np.sin(2.1 * np.arctan2(P[:, 0], -P[:, 1]) + 0.4)), 0.09), "#A1845C", on=["bailey"])
    k.paint(lambda P: 0.55 * smoothstep(0.55, 1.3, np.sin(31 * P[:, 0] + 2) + np.sin(27 * P[:, 2] + 13 * P[:, 0]) * np.cos(24 * P[:, 1])), SHADE)
    k.paint(lambda P: 0.55 * smoothstep(0.6, 1.4, np.sin(26 * P[:, 0] + 5) - np.sin(29 * P[:, 2] - 11 * P[:, 0]) * np.cos(21 * P[:, 1] + 1)), LIT)


def add_gate(b, tree):
    # its light at the back, the portcullis half raised, one leaf of iron bars standing open, the ring of stones round it
    O = arched(0.074, 0.112, 0.27, 9); y = -0.112
    b.add("floor", hull([(e * 0.075, q, z) for e in (-1, 1) for q in (-0.225, -0.1) for z in (0.045, 0.069 if q > -0.2 else 0.058)], merge=1), "#9C7F5B", "body", fuse=False)
    S = hull([(x, y + d, 0.178 + z) for x, z in O for d in (0.0, 0.012)], merge=1); t = np.clip((S[0][:, 2] - 0.07) / 0.23, 0, 1)
    b.add("hall", S, None, "body", tint=ramp(t, [(0, "#8E50D6"), (0.5, "#7440B4"), (1, "#4B2A78")]), fuse=False, glow=(0.18, 0.06, 0.46))
    for i, (x, z) in enumerate(((0.012, 0.215), (0.034, 0.198), (0.055, 0.222))):
        b.add(f"port{i}", hull([(x + e * 0.0058, -0.135 + f * 0.006, h) for e in (-1, 1) for f in (-1, 1) for h in (0.3, z)] + [(x, -0.135, z - 0.018)], merge=1), IRON, "body", fuse=False, surface="metal")
    d = unit(0.62, -0.79, 0); o = np.array([-0.071, -0.118, 0.0])
    for i in range(4):
        p = o + d * 0.017 * i; h = (0.235, 0.262, 0.274, 0.28)[i]
        b.add(f"leaf{i}", hull([p + d * e * 0.0052 + np.array([d[1], -d[0], 0]) * f * 0.005 + (0, 0, z) for e in (-1, 1) for f in (-1, 1) for z in (0.066, h)], merge=1), IRON, "body", fuse=False, surface="metal")
    for i, z in enumerate((0.082, 0.235)):
        b.add(f"rail{i}", hull([o + d * q + np.array([d[1], -d[0], 0]) * f * 0.006 + (0, 0, z + g * 0.007) for q in (-0.004, 0.056) for f in (-1, 1) for g in (-1, 1)], merge=1), IRON, "body", fuse=False, surface="metal")
    at = seen(tree, (0, -0.19, 0.178), (0, -1, 0)); L = np.array(spline([(-0.087, -0.112, 0), (-0.088, -0.05, 0), (-0.086, 0.02, 0), (-0.066, 0.088, 0), (0, 0.128, 0), (0.066, 0.088, 0), (0.086, 0.02, 0), (0.088, -0.05, 0), (0.087, -0.112, 0)], n=14))[:, :2]
    rs = np.random.RandomState(3)
    def wall(u, v):                                                          # the bailey's front, worked out, since the gate's own rays go through
        z = 0.178 + v; r = np.interp(z, [p[1] for p in BAILEY], [p[0] for p in BAILEY]); return -DEPTH * math.sqrt(max(r * r - u * u, 0))
    for i, (p, q) in enumerate(zip(L, L[1:])):
        m = (p + q) / 2; t = unit(*(q - p), 0)[:2]; n = np.array([-t[1], t[0]]); h = np.linalg.norm(q - p) / 2 * 0.93; w = 0.0135 * rs.uniform(0.92, 1.12); P = []
        for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            g = m + t * h * e + n * w * f; P += [(g[0], wall(*g) + 0.02, 0.178 + g[1]), (g[0], wall(*g) - 0.006, 0.178 + g[1])]; g = m + t * h * e * 0.8 + n * w * f * 0.7; P.append((g[0], wall(*g) - 0.0135, 0.178 + g[1]))
        S = hull(P, merge=4); b.add(f"vouss{i}", S, None, "body", tint=sandy(*S) * rs.uniform(0.9, 1.04), fuse=False)


def add_walls(b, tree):
    crown(b, "crown", (0, 0, 0.664), (0, 0, 1), 0.108, 0.126, 6, "body", seed=4, turn=0.35)
    for side in "RL":
        o, a, L, r0, r1 = TOWER[side]; crown(b, "crown" + side, o + a * L, a, 0.082, 0.094, 6, "body", seed=9 + (side == "L"), turn=0.7)
        p = o + a * L * 0.62; n = unit(0.46 if side == "R" else -0.46, -0.88, 0.05)
        window(b, "tw" + side, tree, p + n * r1, n, 0.0155, 0.032)
    # the bailey's own merlons, round the great tower's foot
    m = 13
    for i in range(m):
        t = 2 * math.pi * (i + 0.5) / m; o = np.array([math.sin(t), -math.cos(t) * DEPTH, 0]); s = np.array([math.cos(t), math.sin(t) * DEPTH, 0]); h = 0.036 + 0.006 * math.sin(5 * i)
        P = [o * r + s * e * w + (0, 0, z) for r, w, z in ((0.124, 0.019, 0.47), (0.157, 0.0225, 0.47), (0.153, 0.0205, 0.48 + h), (0.128, 0.018, 0.48 + h)) for e in (-1, 1)] + [o * 0.1535 + s * e * 0.0205 + (0, 0, 0.472 + h * 0.9) for e in (-1, 1)]
        S = hull(P, merge=2); b.add(f"merlon{i}", S, None, "body", tint=sandy(*S), fuse=False)
    # its windows, three over the gate and one low on each side
    for i, (deg, z, w, h) in enumerate(((0, 0.385, 0.026, 0.05), (32, 0.378, 0.0235, 0.046), (-32, 0.378, 0.0235, 0.046), (45, 0.215, 0.0215, 0.044), (-45, 0.215, 0.0215, 0.044))):
        p, n = round_(BAILEY, deg, z, DEPTH); window(b, f"win{i}", tree, p, n, w, h)


def add_finds(b, tree):
    """What was pressed into the sand: shells, curled ones and pebbles."""
    def place(deg, z):
        p, n = round_(BAILEY, deg, z, DEPTH); q = seen(tree, p, n); return q([0], [0], [0.0])[0], n, q
    for i, (deg, z, r) in enumerate(((52, 0.11, 0.02), (-54, 0.115, 0.02), (152, 0.42, 0.021), (-160, 0.19, 0.024), (118, 0.18, 0.02))):    # scallops
        p, n, at = place(deg, z); O = [(0.35 * r * s, -r * 0.95) for s in (-1, 1)] + [(r * 1.12 * math.cos(t) * (1 - 0.07 * (j % 2)), r * 1.05 * math.sin(t) * (1 - 0.07 * (j % 2)) + 0.05 * r) for j, t in enumerate(np.linspace(-0.25, math.pi + 0.25, 13))]
        b.add(f"scallop{i}", cutout(at, O, 0.0075, 0.012, r * 0.8), SHELL, "body", fuse=False, surface="shell")
        for j, t in enumerate((-0.85, -0.42, 0, 0.42, 0.85)):
            b.add(f"rib{i}{j}", cutout(at, stroke([(0.1 * r * math.sin(t), -0.6 * r), (0.9 * r * math.sin(t), 0.12 * r + 0.62 * r * math.cos(t))], r * 0.085), 0.0098, 0.004, r), SHELLD, "body", fuse=False, surface="shell")
    for i, (deg, z, r) in enumerate(((60, 0.415, 0.021), (-47, 0.312, 0.019), (178, 0.405, 0.024), (150, 0.13, 0.035))):                    # curled ones
        p, n, _ = place(deg, z); b.add(f"curl{i}", scroll(p + n * 0.002, n, (0.3, 0, 1), r * 0.1, r, 2.1, (r * 0.13, r * 0.24)), LIT, "body", fuse=False, surface="shell")
    rs = np.random.RandomState(12)
    for i, (deg, z, w) in enumerate(((66, 0.14, 0.013), (-68, 0.135, 0.014), (30, 0.085, 0.015), (-34, 0.08, 0.012), (-150, 0.4, 0.024), (-162, 0.355, 0.012), (165, 0.29, 0.03), (-118, 0.2, 0.017), (100, 0.3, 0.013), (130, 0.28, 0.012), (-176, 0.09, 0.018))):
        p, n, _ = place(deg, z); boulder(b, f"pebble{i}", p, n, (rs.uniform(-1, 1), 0, 1), w * 1.2, w * 0.85, w * 0.5, STONE, "body", seed=i)
    for s in (1,):                                                            # three on the +X shoulder, as the drawing has
        for j, (x, z, w) in enumerate(((0.012, 0.405, 0.013), (0.032, 0.401, 0.010), (0.052, 0.407, 0.012))):
            at = seen(tree, (s * (0.155 + x), -0.06, z), (0.25 * s, -1, 0.25)); boulder(b, f"knuckle{s}{j}", at([0], [0], [0])[0], (0.25 * s, -1, 0.2), (0, 0, 1), w, w * 1.15, w * 0.55, STONE, "body", seed=j + 3 * s + 9)
    # cracks
    for i, (p, n, L) in enumerate((((0.075, -0.18, 0.44), (0.45, -0.88, 0.1), [(0, 0.03), (0.006, 0.016), (-0.004, 0.004), (0.006, -0.012), (0.0, -0.024)]), ((-0.13, -0.17, 0.31), (-0.6, -0.8, 0.1), [(0.012, 0.026), (0.002, 0.012), (0.008, -0.004), (-0.004, -0.02)]))):
        b.add(f"crack{i}", cutout(seen(tree, p, n), stroke(L, 0.0024), 0.0022, 0.005, 0.01), WET, "body", fuse=False)


def add_shovels(b):
    cam = (0.45, -0.88, 0.15)
    for side, tones, w, L in (("R", BLUE, 0.098, 0.118), ("L", RED, 0.095, 0.112)):
        P = ARM[side]; s = 1 if side == "R" else -1; e = np.array(P[3]); d0 = unit(*(e - P[2])); end = np.array(P[2]) + d0 * 0.096
        b.add("stump" + side, lathe(end - d0 * 0.004, d0, [(0, 0), (0.054, 0), (0.05, 0.0065), (0.02, 0.008), (0, 0.008)], seg=20), SHADE, "arm" + side, fuse=False)
        d = unit(0.02 * s, -0.22, -1) if side == "R" else unit(-0.2, -0.2, -1)
        scoop(b, "blade" + side, end + d * 0.022, d, (0.35, -0.9, 0.3) if side == "R" else (0.12, -0.95, 0.3), w, L, tones, "arm" + side, seed=2 + s)
        q = np.array(P[2]) + unit(1 * s, -0.35, 0.5) * 0.045 + (0, 0, 0.01); grip(b, "grip" + side, q, (0.42 * s, -0.12, 1), cam, tones, "arm" + side)


def add_moat(k):
    """Wet dark sand round its foot, a mesh of its own: a pool with a lobed rim, streams running round in it and five of
    them rising into waves that curl over."""
    RX, RY = 0.352, 0.272
    def rim(a):
        return 1 + 0.05 * np.sin(3 * a + 0.6) + 0.035 * np.sin(5 * a + 2.2) + 0.02 * np.sin(9 * a)
    def pool(V):
        a = np.arctan2(V[:, 0], -V[:, 1]); r = rim(a); V = V.copy(); V[:, 0] *= r; V[:, 1] *= r; V[:, 2] = np.maximum(V[:, 2], -0.4); return V
    k.add("pool", ell((0, 0, 0.018), (RX, RY, 0.045), deform=pool), MOAT, "body")
    for i, (t, way, big) in enumerate(((0.5, 1, 0.92), (-0.85, -1, 1.0), (1.9, 1, 0.75), (3.45, -1, 1.05), (4.55, 1, 0.85))):
        q = lambda e, r, z: (RX * r * math.sin(t + e * way), -RY * r * math.cos(t + e * way), z)
        P = [q(-1.05, 0.8, 0.02), q(-0.7, 0.8, 0.034), q(-0.36, 0.8, 0.05), q(-0.08, 0.82, 0.074 * big), q(0.1, 0.85, 0.104 * big), q(0.25, 0.9, 0.116 * big), q(0.36, 0.95, 0.1 * big), q(0.33, 0.97, 0.077 * big)]
        k.add(f"wave{i}", tube(P, [0.016, 0.027, 0.036, 0.042 * big, 0.033 * big, 0.021 * big, 0.014, 0.011], seg=14), MOAT, "body")
        P = [q(-0.5, 0.95, 0.018), q(-0.1, 0.99, 0.03), q(0.35, 0.96, 0.034), q(0.75, 0.92, 0.02)]
        k.add(f"swell{i}", tube(P, [0.01, 0.02, 0.019, 0.01], seg=12), MOAT, "body")
    def flow(P):
        a = np.arctan2(P[:, 0], -P[:, 1]); r = np.hypot(P[:, 0] / RX, P[:, 1] / RY); return np.sin(22 * r + 4 * a + 1.3 * np.sin(3 * a) + 34 * P[:, 2])
    k.paint(lambda P: 0.85 * smoothstep(0.62, 0.86, flow(P)), MOATL)
    k.paint(lambda P: 0.8 * smoothstep(0.55, 0.9, -flow(P)), MOATD)
    k.paint(lambda P: 0.6 * inside(P[:, 2] - 0.012, 0.008), MOATD)
    k.build(voxel=0.0105, smooth=2, name="moat")


def sandcitadel(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(k)
    tree = b.skin(VOXEL, 3)
    add_gate(b, tree); add_walls(b, tree); add_finds(b, tree); add_shovels(b)
    ob = b.build(voxel=VOXEL, smooth=3, band=0.008, wband=0.05)
    for s in "LR":
        eased(ob, "arm" + s, "body", 0.2)
    body = k.surfaces[k.name]; add_moat(k); k.surfaces[k.name] = body
    # its eyes: the great tower's two windows
    from mathutils.bvhtree import BVHTree
    P, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F); half = (0.0255, 0.042); p, n = round_(KEEP, 29, 0.602); n = unit(n[0], n[1], 0.06)
    O = [(x, y) for x, y in arched(half[0], half[1] * 0.95)]; R = [(x, y) for x, y in arched(half[0] * 1.24, half[1] * 1.1)]
    def lay(state):
        for s, side in ((1, "R"), (-1, "L")):
            f = so.Face(tree, p, n, s)
            so.eye(b, f, "eye" + side, state, [(R, FRAME, None, 0.0032), (O, lambda u, v: panes(u, v, *half), GLOW, 0.0062)], half, "#4A3350", brow=(0.5, 0.5), bone="body", line=0.17, fine=0.014, width=0.98)
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    sandcitadel(*args())
