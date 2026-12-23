# Minisaur, the dwarf sauropod of the fossil island (Carpathia No. 10143), sculpted from nothing on the skeleton and clips of
# the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/minisaur.py -- <the export's Minisaur.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10143-Minisaur.jpg) and its brief (CP-dex-3-river-and-caves.md,
# 143): a young long-necked dinosaur of soft olive green. A deep barrel on four short thick legs with three grey nails to a
# foot; a neck as thick as a leg that swells into the breast, its whole front pale yellow down to the belly; a round head
# with a blunt muzzle, a pale lower jaw that ends in a smile and a big dark eye; a fern held in its mouth; a bank of moss
# over its back with grey split stones and sprigs in it; and a long heavy tail that sinks, sweeps aside and curls up high.
#
# It stands turned some 18 degrees aside, so that the length the picture shows is seen by both of the game's cameras: mid()
# puts a place of the picture on the body's own middle plane and tail() on the plane that faces the cameras.
#
# hategant.py is this animal grown (sauropod(..., big=True)): the same trunk, legs and tail at 1.3 times the size, a longer
# neck and head, and a hill of moss set with cobbles on its back. hribarde.py takes moss (Moss), fronds and stones from here.
import os, sys, math
from types import SimpleNamespace
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, smoothstep, unit, spline, spread, outward, sibling, args

m = sibling("murgila")
Bunch = sibling("cerbel").Bunch
skin_of = sibling("firlynx").skin_of
steady = sibling("tripluma").steady
mix, ramp, loft, tint, tree_of, melt, tress, Head = m.mix, m.ramp, m.loft, m.tint, m.tree_of, m.melt, m.tress, m.Head

FRONT = unit(0.52, -0.85, 0.17)
E = np.array([0.853, 0.522, 0.0])                    # across the picture, for both of the game's cameras

HIDE = dict(hide="#94A05A", low="#77854A", lit="#A6B26A", cream="#E2E097", creamd="#C2BC78", warm="#A29F66", nail="#9A9280", naild="#756E60",
            stone="#9C9484", stoned="#787062", stonel="#B8B0A0", moss="#62802F", mossl="#86A440", mossd="#42601F",
            fern="#6CA83A", fernd="#47802A", wart="#ABA783", ink="#26221A", iris="#33241C", white="#F6F2E4")


# ==== what the fossils and the old mushroom share ==============================================================================
def frond(B, line, width, light, dark, face=FRONT, pairs=7, stem=0.12, r=0.0045, fat=0.5, lean=0.55, taper=0.72, thick=0.007):
    """A fern's frond in a Bunch, one blade with its leaflets cut half way in, so that the game inks its outline and not a hole
    between each two: a stalk along line, pairs of leaflets swept forward that dwindle to the tip, their hearts light and the
    seams between them dark. width: the longest leaflet; stem: how much of the stalk is bare."""
    P = spline(line, n=61); f0 = np.array(face, float); a, d = srgb(light), srgb(dark)
    at = lambda t: P[int(min(t, 0.9999) * 60)] + (P[int(min(t, 0.9999) * 60) + 1] - P[int(min(t, 0.9999) * 60)]) * (min(t, 0.9999) * 60 % 1)
    B.stalk([at(t) for t in (0, 0.25, 0.5, 0.75, 0.95)], [r, r, r * 0.85, r * 0.7, r * 0.4], dark, seg=6, per=2)
    gap = (0.97 - stem) / pairs; T, C, F = [], [], []; q = lambda p, c: (T.append(p), C.append(c), len(T) - 1)[2]
    def frame(t):
        w = unit(*(at(min(t + 0.03, 1)) - at(max(t - 0.03, 0)))); f = unit(*(f0 - w * (f0 @ w))); return w, f, np.cross(w, f)
    g = lambda i: width * (0.72 if i == 0 else 1) * (1 - taper * (max(i, 0) / pairs) ** 1.25)
    L = float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum()); N = []
    for e in (1, -1):
        def edge(i):
            t = stem + gap * i; w, f, s = frame(t); h = g(min(i, pairs - 1)) * (0.4 if 0 < i < pairs else 0.06); N.append((len(T), f)); N.append((len(T) + 1, f))
            return q(at(t), d), q(at(t) + s * e * h + w * h * lean * 0.7, d * 0.85)
        last = edge(0)
        for i in range(pairs):
            t = stem + gap * i; w, f, s = frame(t + gap * 0.5); h = g(i); o = at(t + gap * 0.45); way = unit(*(s * e + w * lean)); nx = edge(i + 1)
            M = q(o + way * h * 0.5 + f * thick * 0.5, a); A_ = q(o + way * h - w * gap * L * 0.12, (a * 2 + d) / 3); Z = q(o + way * h * 0.97 + w * gap * L * 0.3, a)
            for k_ in (M, A_, Z): N.append((k_, f))
            ring = [last[0], nx[0], nx[1], Z, A_, last[1]]
            F += [[M, u, v] if e > 0 else [M, v, u] for u, v in zip(ring, ring[1:] + ring[:1])]; last = nx
    n = len(T); T = np.array(T); nn = np.zeros_like(T)
    for i, f in N: nn[i] = f
    V = np.vstack([T, T - nn * thick]); C = np.vstack([np.array(C), np.array(C) * 0.8]); G_ = list(F) + [[v + n for v in f[::-1]] for f in F]; edges = {}
    for f in F:
        for u, v in zip(f, f[1:] + f[:1]): edges[(u, v)] = 1
    G_ += [[v, u, u + n, v + n] for u, v in edges if (v, u) not in edges]
    B.add((V, G_), C); w, f, s = frame(0.97)
    B.leaf(at(0.9), w, L * 0.07 + width * 0.22, width * 0.34, light, dark, face=f0, n=4, thick=0.006)
    return B


def sprout(B, base, d, L, light, dark, pairs=1, size=0.4, face=FRONT):
    """A sprig with pairs of round leaves and one at its end."""
    d = unit(*d); f = unit(*(np.array(face, float) - d * (np.array(face, float) @ d))); s = np.cross(d, f); base = np.array(base, float)
    B.stalk([base, base + d * L * 0.5, base + d * L * 0.95], [0.0042, 0.004, 0.003], dark, seg=6, per=2)
    for i in range(pairs):
        a = base + d * L * (0.34 + 0.38 * i / max(pairs - 1, 1))
        for e in (1, -1):
            B.leaf(a, d * 0.8 + s * e, L * size, L * size * 0.6, light, dark, face=f, n=5, fat=1.2, thick=0.006)
    B.leaf(base + d * L * 0.86, d, L * size * 1.1, L * size * 0.62, light, dark, face=f, n=5, fat=1.2, thick=0.006)


def rockbit(c, r, axes3, seed, square=4.0, rough=0.1, merge=16.0, taper=0.85, n=15):
    """A split stone with a few flat faces, and each face's colour from the way it looks: lit above, dark below."""
    V = spread(n, 0.4 + seed); V = V / (np.abs(V) ** square).sum(1, keepdims=True) ** (1 / square); rs = np.random.RandomState(seed)
    V = V * (1 - rs.uniform(0, 2 * rough, (n, 1))); g = 1 + (taper - 1) * (V[:, 2:] + 1) / 2; V = V * np.hstack([g, g, np.ones((n, 1))]) * np.array(r, float)
    return hull(V @ np.array(axes3, float) + np.array(c, float), merge=merge)


def stone_tone(shape, pal, up=(0.1, -0.25, 1.0)):
    V, F = shape; C = np.zeros((len(V), 3)); u = unit(*up)
    for f in F:
        n = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); h = float(n @ u) / (np.linalg.norm(n) + 1e-12)
        C[f] = ramp(np.array([h]), [(-0.5, pal["stoned"]), (0.15, pal["stone"]), (0.8, pal["stonel"])])[0]
    return C


def stand(n, turn=0.0):
    """The three ways (rows) of a thing that stands along n, turned about it."""
    n = unit(*n); a = np.cross((0, 0, 1.0), n); a = unit(*a) if np.linalg.norm(a) > 1e-3 else np.array([1.0, 0, 0]); b = np.cross(n, a); t = math.radians(turn)
    return np.array([a * math.cos(t) + b * math.sin(t), b * math.cos(t) - a * math.sin(t), n])


class Moss:
    """A bank of moss: cushions set on a skin and run into one, lit on their crowns and dark in the seams and at the hem."""

    def __init__(self, seed=1):
        self.rs, self.c, self.r, self.n = np.random.RandomState(seed), [], [], []

    def put(self, p, n, r, sink=0.35):
        n = unit(*n); self.c.append(np.array(p, float) + n * r * (0.5 - sink)); self.r.append(r); self.n.append(n); return self

    def shape(self, k, voxel=0.006, smooth=2, flat=0.62, core=()):
        S = list(core)
        for c, r, n in zip(self.c, self.r, self.n):
            A = stand(n); V, F = ell((0, 0, 0), (r, r, r * flat), sub=2); S.append((V @ A + c, F))
        return melt(k, S, voxel, smooth)

    def tone(self, V, F, pal, light=(0.15, -0.2, 1.0), blot=0.42):
        c, r, n = np.array(self.c), np.array(self.r), np.array(self.n); C = np.empty((len(V), 3)); u = unit(*light)
        N = np.zeros_like(V); T = np.array([f[:3] for f in F]); q = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
        for i in range(3): np.add.at(N, T[:, i], q)
        N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-15; h = N @ u
        for a in range(0, len(V), 4000):
            v = V[a:a + 4000]; d = np.linalg.norm(v[:, None] - c[None], axis=2) - r[None]; o = np.sort(d, axis=1)
            seam = 1 - smoothstep(0.0, 0.3, (o[:, 1] - o[:, 0]) / r.mean()) if len(c) > 1 else np.zeros(len(v))
            K = np.tile(srgb(pal["moss"]), (len(v), 1)); g = h[a:a + 4000]; i = d.argmin(1); own_ = np.sin(i * 2.4) * 0.5 + 0.5
            K = mix(K, pal["mossl"], smoothstep(0.5, 0.85, g + 0.25 * own_) * (1 - seam) * (0.35 + 0.65 * own_))
            K = mix(K, pal["mossd"], np.maximum(smoothstep(0.1, -0.35, g), seam * blot))
            C[a:a + 4000] = K
        return C

    def lay(self, k, name, pal, bone="body", voxel=0.006, smooth=2, flat=0.62, share=None, core=(), **kw):
        V, F = self.shape(k, voxel, smooth, flat, core)
        tint(k, name, (V, F), self.tone(V, F, pal, **kw), bone, share=share, surface="leaf")
        return V, F


def met(tree, o, d):
    h = tree.ray_cast(Vector(np.array(o, float)), Vector(unit(*d)))
    return (None, None) if h[0] is None else (np.array(h[0]), np.array(h[1]))


def inked(k, tree, name, pts, look, r, colour, bone, taper=0.35, f=0.6, share=None):
    """A drawn line on a skin: the places are met looking along -look, the line half sunk in it."""
    Q = [met(tree, np.array(p, float) + unit(*look) * 0.4, -unit(*look)) for p in spline(pts, per=6)]
    Q = [(p, n) for p, n in Q if p is not None]
    if len(Q) < 4:
        print("MS: a line missed", name); return
    P = np.array([p for p, _ in Q]); q = np.linspace(0, 1, len(P)); R = r * np.minimum(1, taper + 2.2 * np.minimum(q, 1 - q))
    k.add(name, tress(P[::1], R, look, f, seg=6, per=2)[0], colour, bone, fuse=False)
    if share:
        k.parts[-1]["share"] = share


def warts(k, tree, name, places, look, colour, bone):
    """Low round warts on a skin: (place, half size) each."""
    S = []
    for p, r in places:
        q, n = met(tree, np.array(p, float) + unit(*look) * 0.4, -unit(*look))
        if q is not None:
            V, F = ell((0, 0, 0), (r, r * 0.86, r * 0.5), sub=2); S.append((V @ stand(n) + q, F))
    if S:
        k.add(name, outward(m.join(S)), colour, bone, fuse=False, surface="scales")


# ==== the animal ===============================================================================================================
U, G, PX0, YAW = 0.001275, 845, 495, 18.0
_a = math.radians(-YAW)
ROT = np.array([[math.cos(_a), -math.sin(_a), 0], [math.sin(_a), math.cos(_a), 0], [0, 0, 1.0]])
SHOWN = float(E @ ROT @ (0, 1.0, 0))                          # how much of the body's length both cameras see


def body(x, u, z):
    """A place on the body: x out to its side, u back along it, z up."""
    return ROT @ np.array([x, u, z], float)


def mid(px, py, x=0.0):
    return body(x, (px - PX0) * U / SHOWN, (G - py) * U)


TAILROOT = 668
def tail(px, py, near=0.0):
    return mid(TAILROOT, py) + E * (px - TAILROOT) * U * 0.92 + np.array([0.522, -0.853, 0]) * near


TRUNK = ((-0.25, 0.315, 0.105, 0.115, 0.095), (-0.17, 0.31, 0.158, 0.16, 0.12), (-0.05, 0.31, 0.172, 0.172, 0.125),
         (0.08, 0.315, 0.174, 0.168, 0.122), (0.2, 0.32, 0.155, 0.142, 0.112), (0.29, 0.315, 0.118, 0.115, 0.095), (0.35, 0.3, 0.078, 0.082, 0.07))
TAIL = ((615, 596, 76), (695, 633, 71), (757, 667, 58), (818, 679, 47), (868, 650, 40), (889, 590, 35), (872, 516, 31), (836, 454, 27), (824, 402, 23), (844, 364, 18), (884, 346, 9))
NECK = ((384, 668, 74, 78), (374, 634, 104, 104), (360, 585, 106, 108), (328, 520, 80, 82), (311, 440, 67, 68), (311, 365, 58, 59), (320, 300, 54, 54), (322, 250, 44, 46))
NECKBIG = ((384, 668, 74, 78), (374, 634, 104, 104), (360, 585, 106, 108), (322, 520, 82, 84), (290, 440, 68, 68), (272, 360, 58, 58), (256, 290, 52, 53), (240, 228, 44, 48))
LEGS = (("fore", "leg", -0.16, (0.034, -0.006)), ("hind", "hind", 0.165, (-0.012, 0.03)))         # each foot's step ahead: the -X one's, the +X one's


def add_trunk(k, pal):
    k.add("trunk", loft([(body(0, u, z), w, lo, hi) for u, z, w, lo, hi in TRUNK], (0, 0, 1), sq=2.2, seg=30, side=body(1, 0, 0)), pal["hide"], "body")
    P = np.array([tail(px, py) if px > TAILROOT else mid(px, py) for px, py, _ in TAIL])
    k.add("tail", tube(P, [r * U for _, _, r in TAIL], seg=20, per=6), pal["hide"], "tail")
    k.add("tailroot", tube(P[:3] + (0, 0, 0.004), [r * U * 1.0 for _, _, r in TAIL[:3]], seg=20, per=6), pal["hide"], "body")
    for tag, bone, u, step in LEGS:
        for s, b, ahead in ((1, "R", step[1]), (-1, "L", step[0])):
            f = lambda d, x, z: body(s * x, u - ahead * max(0, 1 - z / 0.24) + d, z)
            hind = tag == "hind"
            rows = [(f(0.012 if hind else 0.0, 0.112, 0.36), 0.05, 0.066, 0.07), (f(0.012 if hind else 0, 0.124, 0.29), 0.076, 0.1, 0.104), (f(0.0, 0.132, 0.215), 0.077, 0.096, 0.092),
                    (f(-0.012 if hind else 0.008, 0.137, 0.14), 0.069, 0.076, 0.074), (f(0.0, 0.14, 0.08), 0.068, 0.073, 0.07), (f(0.0, 0.142, 0.035), 0.075, 0.082, 0.072), (f(-0.002, 0.142, 0.006), 0.077, 0.086, 0.072)]
            V, F = loft(rows, body(0, 1, 0), per=5, seg=24, sq=2.25, side=body(1, 0, 0)); V[:, 2] = np.maximum(V[:, 2], 0.0)
            k.add(f"{tag}{b}", (V, F), pal["hide"], bone + b)
            for j, a in enumerate((-46, 0, 46)):
                a = math.radians(a + s * 7); w = body(math.sin(a), -math.cos(a), 0); c = f(-0.004, 0.142, 0) + w * (0.081 - 0.008 * abs(math.sin(a))) + (0, 0, 0.004)
                V, F = ell((0, 0, 0), (0.023, 0.017, 0.043), sub=2, deform=lambda V: V * np.stack([1 - 0.35 * np.clip(V[:, 2], 0, 1), 1 - 0.2 * np.clip(V[:, 2], 0, 1), np.ones(len(V))], 1))
                V = V @ np.array([np.cross(w, (0, 0, 1.0)), w, (0, 0, 1.0)]); V = V - w * (V[:, 2:] * 0.2); V = V + c; V[:, 2] = np.maximum(V[:, 2], 0)
                C = ramp(V[:, 2] / 0.045, [(0, pal["naild"]), (0.45, pal["nail"]), (1, pal["nail"])])
                tint(k, f"nail{tag}{b}{j}", outward((V, F)), C, bone + b, surface="shell")


def neck_at(rows):
    P = spline([mid(px, py) for px, py, *_ in rows], per=10); R = spline([(a * U, b * U, 0) for _, _, a, b in rows], per=10)
    return P, R


def add_neck(k, pal, rows):
    k.add("neck", loft([(mid(px, py), b * U, a * U, a * U) for px, py, a, b in rows], body(0, 1, 0), per=6, seg=26, side=body(1, 0, 0)), pal["hide"], "head")
    k.add("neckroot", loft([(mid(px, py), b * U, a * U, a * U) for px, py, a, b in rows[:4]], body(0, 1, 0), per=6, seg=26, side=body(1, 0, 0)), pal["hide"], "body")


def blob(H, c, r, deform=None):
    return H.put(ell(c, r, sub=4, deform=deform))


def add_head(k, H, pal, big):
    c = pal["hide"]
    if not big:
        k.add("headc", blob(H, (0, 0.02, 0.02), (0.88, 1.0, 0.92)), c, "head")
        k.add("heads", blob(H, (0, -0.86, -0.22), (0.66, 0.74, 0.55)), c, "head")
        k.add("headj", blob(H, (0, -0.5, -0.48), (0.7, 0.86, 0.44)), c, "head")
        k.add("nape", blob(H, (0, 0.5, -0.5), (0.58, 0.5, 0.72)), c, "head")
        for s in (1, -1):
            k.add(f"headb{s}", blob(H, (0.52 * s, -0.36, 0.34), (0.34, 0.42, 0.36)), c, "head")
    else:
        k.add("headc", blob(H, (0, 0.05, 0.02), (0.76, 0.86, 0.76)), c, "head")
        k.add("heads", blob(H, (0, -1.0, -0.2), (0.6, 0.76, 0.48)), c, "head")
        k.add("headj", blob(H, (0, -0.58, -0.44), (0.66, 1.02, 0.42)), c, "head")
        k.add("nape", blob(H, (0, 0.5, -0.5), (0.55, 0.42, 0.66)), c, "head")
        for s in (1, -1):
            k.add(f"headb{s}", blob(H, (0.47 * s, -0.42, 0.34), (0.32, 0.48, 0.3)), c, "head")


def lip(q, big):
    """The mouth's height on the head, by how far forward: level under the snout, rising to the corner of the smile."""
    ys = (-1.8, -1.3, -0.9, -0.5, -0.16, 0.06) if not big else (-2.0, -1.5, -1.0, -0.6, -0.28, -0.04)
    zs = (-0.4, -0.38, -0.33, -0.36, -0.28, -0.04) if not big else (-0.5, -0.47, -0.4, -0.42, -0.32, -0.08)
    return np.interp(q, ys, zs)


def hide(pal, H, neck, big, K):
    """The skin: green above, darker toward the feet and lighter on the back, the pale front, belly and jaw."""
    NP, NR = neck; end = 0.06 if not big else -0.04
    TP = np.array([tail(px, py) if px > TAILROOT else mid(px, py) for px, py, _ in spline([(*t,) for t in TAIL], per=8)]); TR = spline([(*t,) for t in TAIL], per=8)[:, 2] * U
    fwd = body(0, -1, 0); NT = np.gradient(NP, axis=0); NT /= np.linalg.norm(NT, axis=1, keepdims=True)
    def f(P, C):
        P = P / K; z = P[:, 2]
        C = mix(C, pal["low"], smoothstep(0.17, 0.02, z) * 0.55)
        Q = (P @ ROT)                                                                  # x out, u back, z
        C = mix(C, pal["lit"], smoothstep(0.38, 0.44, z) * smoothstep(-0.3, -0.18, Q[:, 1]) * 0.5)
        C = mix(C, pal["low"], np.exp(-((np.abs(Q[:, 0]) - 0.075) / 0.03) ** 2) * smoothstep(0.2, 0.12, z) * 0.6)      # inside the legs
        # the belly between the legs
        # the front of the neck, down into the breast
        d = ((P[:, None] - NP[None]) ** 2).sum(2); i = d.argmin(1); o = P - NP[i]; o = o - NT[i] * (o * NT[i]).sum(1, keepdims=True); a = (o @ fwd) / np.maximum(np.linalg.norm(o * (1, 1, 0.3), axis=1), 1e-6)
        h = H.back(P); y, zz = h[:, 1], h[:, 2]
        low = np.interp(z, (0.2, 0.3, 0.4, 0.5, 0.8), (0.6, 0.42, 0.24, 0.12, 0.1))
        neckp = smoothstep(low - 0.06, low + 0.06, a) * smoothstep(-0.12, -0.17, Q[:, 1]) * smoothstep(-0.5, -0.62, zz + 0.0 * y)
        neckp *= smoothstep(0.15, 0.17, z)
        jaw = smoothstep(0.03, -0.03, zz - lip(y, big)) * smoothstep(end + 0.03, end - 0.05, y + 0.35 * np.maximum(-zz - 0.45, 0)) * (zz > -1.2)
        c = np.maximum(neckp, jaw)
        shade = np.maximum(smoothstep(-0.78, -0.95, zz) * smoothstep(-1.45, -1.05, zz) * (y < 0.4) * (1 - jaw), smoothstep(0.27, 0.13, z))      # under the chin, under the belly
        C = mix(C, np.where(shade[:, None] > 0, srgb(pal["cream"]) * (1 - shade[:, None] * 0.75) + srgb(pal["creamd"]) * shade[:, None] * 0.75, srgb(pal["cream"])), c)
        # under the tail
        d = ((P[:, None] - TP[None]) ** 2).sum(2); i = d.argmin(1); o = (P - TP[i]) / TR[i][:, None]; near = np.sqrt(d.min(1)) < TR[i] * 1.35
        T = np.gradient(TP, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); dn = np.cross(np.array([0.522, -0.853, 0]), T); dn *= np.where(dn[:1, 2:] > 0, -1, 1)
        under = (o * dn[i]).sum(1)
        C = mix(C, pal["warm"], smoothstep(0.5, 0.66, under) * near * smoothstep(0.27, 0.32, Q[:, 1]) * smoothstep(0.95, 0.75, i / len(TP)))
        return pal["more"](P, C) if "more" in pal else C                               # what a Tale Form lays on the hide
    return f


def eye(pal, big):
    I, K, W = srgb(pal["iris"]), srgb(pal["ink"]), srgb(pal["white"])
    def look(u, v):
        c = np.tile(I, (len(u), 1))
        c[((u + 0.12) / 0.62) ** 2 + ((v - 0.12) / 0.66) ** 2 < 1] = K
        c[((u + 0.2) / 0.84) ** 2 + (v / 1.1) ** 2 > 1] = W                                   # the white shows behind it
        c[((u + 0.3) / 0.27) ** 2 + ((v - 0.4) / 0.27) ** 2 < 1] = srgb("#FFFFFF")
        c[((u - 0.16) / 0.13) ** 2 + ((v + 0.42) / 0.12) ** 2 < 1] = srgb("#8A7462")
        c[u * u + v * v > 0.9 ** 2] = K                                                                  # its own dark rim
        return c
    return look


def on_back(tree, u, a, z0=0.3):
    """The skin over the back: u along the body, a degrees round from the ridge, + toward +X."""
    a = math.radians(a); d = body(math.sin(a), 0, math.cos(a)); p, n = met(tree, body(0, u, z0), d)
    return p, n


def young_back(k, tree, pal):
    """The bank of moss over the back, ragged at its hem, its stones and sprigs."""
    M = Moss(4); rs = np.random.RandomState(5)
    for u in np.linspace(-0.13, 0.31, 15):
        hem = 50 + 22 * math.sin(u * 33 + 0.4) - 40 * max(0, u - 0.2) / 0.11 - 26 * max(0, -0.05 - u) / 0.08
        hem2 = 52 + 20 * math.sin(u * 29 + 2.2) - 40 * max(0, u - 0.2) / 0.11 - 26 * max(0, -0.05 - u) / 0.08
        for a in np.arange(-hem2, hem + 1, 11.0):
            q = on_back(tree, u + rs.uniform(-0.012, 0.012), a + rs.uniform(-3, 3))
            if q[0] is not None:
                M.put(*q, rs.uniform(0.021, 0.034) * (0.8 if min(abs(a - hem), abs(a + hem2)) < 9 else 1.1))
    M.lay(k, "moss", pal)
    for j, (u, a, r, up, turn) in enumerate(((0.045, 4, (0.062, 0.05, 0.062), 0.026, 20), (-0.062, 14, (0.042, 0.036, 0.05), 0.02, -25), (0.165, 10, (0.05, 0.04, 0.045), 0.02, 40), (0.08, 44, (0.044, 0.036, 0.034), 0.016, 5),
                                      (0.245, 18, (0.036, 0.03, 0.036), 0.014, 60), (-0.03, -34, (0.045, 0.036, 0.042), 0.018, 10), (0.13, -38, (0.05, 0.04, 0.042), 0.018, -20), (-0.02, 58, (0.03, 0.024, 0.02), 0.004, 0), (0.17, 50, (0.028, 0.024, 0.022), 0.01, 30))):
        p, n = on_back(tree, u, a); n = unit(*(n * 0.6 + (0, 0, 0.6))); s = rockbit(p + n * up, r, stand(n, turn), 11 + j, taper=0.6)
        tint(k, f"stone{j}", s, stone_tone(s, pal), "body", surface="shell")
    B = Bunch()
    for u, a, d, L in ((-0.1, 26, (-0.5, -0.4, 1.0), 0.06), (0.0, 6, (-0.25, 0.1, 1.0), 0.075), (0.115, 2, (0.35, 0.25, 1.0), 0.085), (0.205, 28, (0.3, 0.2, 1.0), 0.06), (0.06, -30, (-0.5, 0.1, 1.0), 0.07), (0.285, 6, (0.4, 0.4, 0.9), 0.055)):
        p, n = on_back(tree, u, a); sprout(B, p + n * 0.012, d, L, pal["fern"], pal["fernd"], size=0.55)
    B.put(k, "sprigs", "body")


def sauropod(src, out, big=False, pal=None):
    K = 1.3 if big else 1.0; pal = dict(HIDE, **(pal or {}))
    k = Kit(src, coat="scales")
    add_trunk(k, pal)
    rows = NECKBIG if big else NECK
    add_neck(k, pal, rows)
    H = Head(mid(206, 208) if big else mid(283, 232), 4 if big else 2, YAW + 9, 0.098 if big else 0.112)
    H.back = lambda P: (P - H.o) @ H.M / H.s
    add_head(k, H, pal, big)
    T = skin_of(k, 0.009, 3)
    if big:
        sibling("hategant").old_back(k, T, H, pal, SimpleNamespace(**globals()))
    else:
        young_back(k, T, pal)
        B = Bunch(); a = H.at(0.3, -1.36, -0.5)
        frond(B, [a + H.way(-0.2, 0.6, 0.02) * 0.05, a, a + np.array([-0.036, -0.034, -0.03]), a + np.array([-0.054, -0.05, -0.105]), a + np.array([-0.056, -0.05, -0.2])], 0.06, pal["fern"], pal["fernd"], pairs=6, stem=0.26, r=0.007, fat=0.42)
        B.stalk([a + H.way(0.3, 0.5, 0) * 0.02, a + H.way(0.9, 0.55, -0.25) * 0.05, a + H.way(0.75, 0.6, -1.2) * 0.075], [0.007, 0.0075, 0.008], pal["fernd"], seg=7)
        B.put(k, "fern", "head")
    # what is drawn on the skin
    ys = np.linspace(-1.42, -0.02, 9) if not big else np.linspace(-1.6, -0.1, 9)
    for s in (1, -1):
        side = H.way(s, -0.16, 0.05)
        inked(k, T, f"lip{s}", [H.at(0.3 * s, y, lip(y, big)) for y in ys], side, 0.0058, pal["ink"], "head")
        q, n = met(T, H.at(*((0.3 * s, -2.4, -0.02) if not big else (0.26 * s, -2.6, -0.02))), H.way(0, 1, -0.06))
        if q is not None:
            V, F = ell((0, 0, 0), (0.0088, 0.006, 0.004), sub=2); k.add(f"nose{s}", (V @ stand(n, 35 * s) + q, F), pal["ink"], "head", fuse=False)
        warts(k, T, f"cheek{s}", [(H.at(0.5 * s, *p), r * 0.112) for p, r in (((0.42, 0.06), 0.13), ((0.62, -0.1), 0.075), ((0.36, -0.16), 0.075))], side, pal["wart"], "head")
    for s, b in ((1, "R"), (-1, "L")):
        w = body(s, 0, 0.1)
        warts(k, T, f"wart{b}", [(body(0.1 * s, -0.17 + u, z), r) for u, z, r in ((0, 0.275, 0.021), (0.036, 0.283, 0.0105), (0.004, 0.311, 0.0105), (0.036, 0.256, 0.009), (-0.03, 0.302, 0.009))], w, pal["wart"], "leg" + b)
        warts(k, T, f"wartk{b}", [(body(0.1 * s, -0.095 + u, z), r) for u, z, r in ((0, 0.13, 0.011), (0.01, 0.105, 0.0085))], body(s, 0.8, 0), pal["wart"], "leg" + b)
    if K != 1.0:
        for p in k.parts:
            p["V"] = np.asarray(p["V"], float) * K
    def belly(P):                                                                      # pale under the trunk, between the legs
        Q = (P / K) @ ROT
        return smoothstep(0.232, 0.222, Q[:, 2] + 0.3 * np.maximum(np.abs(Q[:, 1]) - 0.12, 0))
    k.paint(belly, pal["cream"], on=["trunk"])
    m.build(k, skin=hide(pal, H, neck_at(rows), big, K), voxel=(0.0086 if big else 0.0076) * K, smooth=4, band=0.008 * K, wband=0.055 * K)
    place, normal, half = ((0.72, -0.4, 0.24), (0.86, -0.42, 0.2), (0.0345, 0.0385)) if not big else ((0.62, -0.5, 0.2), (0.86, -0.42, 0.14), (0.029, 0.029))
    H2 = Head(H.o * K, 0, 0, H.s * K); H2.M = H.M
    H2.eyes(k, place, normal, (half[0] * K, half[1] * K), eye(pal, big), srgb(pal["hide"]), srgb(pal["ink"]), line=0.17, rings=28, segs=90, lift=0.004 * K)
    k.export(out)


if __name__ == "__main__":
    sauropod(*args())
