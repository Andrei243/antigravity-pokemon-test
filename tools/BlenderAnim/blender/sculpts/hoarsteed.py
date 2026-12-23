# Hoarsteed (No. 2896 of our own, grown from Glastrier) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/hoarsteed.py -- <the export's Hoarsteed.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2896-Hoarsteed.jpg) and the side view of its three-view sheet:
# Glastrier grown into a king's charger: its mask of ice a helm of hoarfrost with two great horns that rise from the brow
# and part, spikes at the cheeks; a long mane of ice that falls to its breast, a cape of ice over its back that hangs down
# its flanks in icicles, a collar that meets in a keel, a tail of long blades, a crown of frost over each shaggy fetlock.
# Shared with its lot through sibling("hoarsteed"): Metric (places in metres for cobaltarch's Limb), `cut` (a solid whose
# every face has a tone of its own: ice, cut stone), `horn` (a faceted horn along a curve), `strake` (a ridged plate laid
# along a line on a skin), `hoof`, `frill` (a ring with a torn edge round a limb).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, unit, spline, frames, smoothstep, inside, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
Limb = sibling("cobaltarch").Limb
cutout = sibling("totemsight").cutout
tone = sibling("guillotyne").tone
so = sibling("somnarna")
ex = sibling("excavabbit")
tress = sibling("majesthound").tress
tier = sibling("huggrizzle").tier
slabbed = sibling("claysteed").slabbed
build_worn = sibling("scimitail").build_worn

COAT, COATD = "#CFD8E8", "#9FADC9"
ICE = ("#8FC4E0", "#C6E8F5", "#5D97C2")
MANE = [(0, "#5F9AC4"), (0.35, "#84BCDC"), (0.75, "#A6D6EB"), (1, "#D2EFF8")]
INK = "#101A33"


# --- shared with the lot ---------------------------------------------------------------------------------------------
class Metric:
    """cobaltarch's Sheet in metres: (y, z, x)."""
    q = 1.0

    def __call__(self, y, z, x=0.0):
        return np.array([x, y, z], float)


M = Metric()


def cut(b, name, shape, tones, bone, seed=0, vary=0.16, mirror=False, surface="shell", glow=None):
    """A solid whose every face has its own points and its own tone, a little unlike its neighbours'."""
    V, F = outward(shape); C = tone(V, F, tones); rs = np.random.RandomState(seed); A, G, D = [], [], []
    for f in F:
        o = len(A); q = V[f]; n = np.cross(q[1] - q[0], q[-1] - q[0]); n = n / max(np.linalg.norm(n), 1e-12); l = n @ unit(0.25, -0.55, 0.8)
        c = ramp(l, [(-0.8, tones[2]), (0.15, tones[0]), (0.95, tones[1])])[0] * (1 + rs.uniform(-vary, vary)); A += list(q); G.append(list(range(o, o + len(f)))); D += [c] * len(f)
    b.add(name, (np.array(A), G), None, bone, tint=np.clip(np.array(D), 0, 1), fuse=False, mirror=mirror, surface=surface, glow=glow)


def horn(b, name, pts, radii, tones, bone, seg=6, n=7, seed=0, flat=0.8, mirror=False, turn=0.3, **kw):
    """A horn of ice or stone: a few broad facets along a curve, their edges stepped so that no two rings lie alike."""
    L = spline(pts, n=n + 1); T, A, B = frames(L); R = np.interp(np.linspace(0, 1, n + 1), np.linspace(0, 1, len(radii)), radii); rs = np.random.RandomState(seed); V, F = [], []
    for i in range(n):
        for j in range(seg):
            a = 2 * math.pi * (j + 0.5 * (i % 2)) / seg + turn; r = R[i] * rs.uniform(0.93, 1.07); V.append(L[i] + T[i] * R[i] * rs.uniform(-0.2, 0.2) * (i > 0) + (A[i] * math.cos(a) + B[i] * math.sin(a) * flat) * r)
    V.append(L[-1]); t = len(V) - 1; g = lambda i, j: i * seg + j % seg
    for i in range(n - 1):
        for j in range(seg):
            F += [[g(i, j), g(i, j + 1), g(i + 1, j)], [g(i, j + 1), g(i + 1, j + 1), g(i + 1, j)]] if i % 2 == 0 else [[g(i, j), g(i + 1, j + 1), g(i + 1, j)], [g(i, j), g(i, j + 1), g(i + 1, j + 1)]]
    F += [[g(n - 1, j), g(n - 1, j + 1), t] for j in range(seg)] + [list(range(seg))[::-1]]
    cut(b, name, (np.array(V), F), tones, bone, seed=seed, mirror=mirror, **kw)


def strake(b, name, tree, line, wide, tones, bone, thick=0.018, n=15, mirror=False, seed=0, lift=0.004, reach=None):
    """A plate laid along a line of places on a skin, ridged down its middle, as wide as told at each place."""
    P0 = spline(line, n=n); P, N = [], []
    for p in P0:
        q = tree.find_nearest(Vector(p)); P.append(np.array(q[0])); N.append(np.array(q[1]))
    N = np.array(N); N = np.array([unit(*N[max(i - 2, 0):i + 3].mean(0)) for i in range(n)]); P = np.array(P) + N * lift; P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S = np.cross(T, N); S /= np.linalg.norm(S, axis=1, keepdims=True); w = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(wide)), wide) / 2
    prof = [(-1, -1.0), (-1, 0.25), (-0.72, 0.8), (0, 1.35), (0.72, 0.8), (1, 0.25), (1, -1.0)]
    R = np.stack([P + S * (w * x)[:, None] + N * thick * y for x, y in prof], 1); cut(b, name, ex.solid(R), tones, bone, seed=seed, vary=0.07, mirror=mirror)


def hoof(b, name, at, r, h, tones, bone, ahead=0.35, mirror=True, m=20, cleft=0.0, surface="shell"):
    """A hoof: a drum that widens to the ground and stands forward of its leg; cleft: how deep it is parted in front."""
    x, y = at; G = []; th = np.linspace(0, 2 * math.pi, m, endpoint=False)
    for z, k, f in ((1.0, 0.74, 0.0), (0.55, 0.9, 0.5), (0.12, 1.0, 0.95), (0.0, 0.97, 1.0)):
        c = 1 - cleft * np.exp(-(np.minimum(th, 2 * math.pi - th) / 0.2) ** 2); G.append(np.array([(x + r * k * math.sin(a) * q, y - r * ahead * f - r * 1.12 * k * math.cos(a) * q, h * z) for a, q in zip(th, c)]))
    V, F = ex.solid(np.array(G)); b.add(name, (V, F), None, bone, tint=tone(V, F, tones), fuse=False, mirror=mirror, surface=surface)


def frill(b, name, at, rows, tones, bone, teeth=8, up=0.03, down=0.02, seed=0, m=48, mirror=True, inner=0.75):
    """A crown of frost round a limb: at (x, y), rows of (height, radius), its upper edge in points and its lower one torn."""
    rs = np.random.RandomState(seed); th = np.linspace(0, 2 * math.pi, m, endpoint=False); q = th / (2 * math.pi) * teeth; j = q.astype(int) % teeth; f = q - q.astype(int)
    tall, pk = rs.uniform(0.45, 1.15, teeth), rs.uniform(0.3, 0.7, teeth); saw = np.where(f < pk[j], f / pk[j], (1 - f) / (1 - pk[j])) * tall[j]; low = np.abs(np.sin(q * math.pi * 0.8 + 1.0)) * rs.uniform(0.6, 1.2, teeth)[j]
    G, C = [], []; k = len(rows)
    for side in (1, 0):
        R = rows if side else rows[::-1]
        for i, (z, r) in enumerate(R):
            top = (z == rows[-1][0]); bot = (z == rows[0][0]); zz = z + (saw * up if top else 0) - (low * down if bot else 0); rr = (r + (saw * up * 0.45 if top else 0)) * (1 if side else inner)
            G.append(np.stack([at[0] + rr * np.sin(th), at[1] - rr * np.cos(th), np.broadcast_to(zz, th.shape)], 1)); g = (z - rows[0][0]) / (rows[-1][0] - rows[0][0])
            C.append(ramp(np.full(m, g) * 0.6 + 0.4 * saw * top + 0.12 * np.sin(5 * th), [(0, tones[2]), (0.4, tones[0]), (1, tones[1])]) * (1 if side else 0.7))
    R = np.array(G); N = len(R); F = [[i * m + a, i * m + (a + 1) % m, ((i + 1) % N) * m + (a + 1) % m, ((i + 1) % N) * m + a] for i in range(N) for a in range(m)]
    b.add(name, outward((R.reshape(-1, 3), F)), None, bone, tint=np.clip(np.concatenate(C), 0, 1), fuse=False, mirror=mirror, surface="shell")


# --- the horse -------------------------------------------------------------------------------------------------------
TRUNK = Limb(M, [(0.335, 0.62, 0.07, 0, 0.07), (0.29, 0.62, 0.125, 0, 0.12), (0.19, 0.61, 0.165, 0, 0.166), (0.06, 0.59, 0.163, 0, 0.166), (-0.08, 0.595, 0.17, 0, 0.166), (-0.2, 0.605, 0.18, 0, 0.17), (-0.285, 0.605, 0.15, 0, 0.142), (-0.335, 0.605, 0.085, 0, 0.075)], ref=(0, 0, 1))
NECK = Limb(M, [(-0.165, 0.7, 0.145, 0, 0.115), (-0.23, 0.8, 0.12, 0, 0.092), (-0.29, 0.905, 0.095, 0, 0.074), (-0.335, 0.99, 0.078, 0, 0.064)])
FORE = Limb(M, [(-0.2, 0.6, 0.095, 0.092, 0.07), (-0.205, 0.46, 0.068, 0.1, 0.062), (-0.208, 0.35, 0.05, 0.102, 0.049), (-0.212, 0.285, 0.049, 0.102, 0.049), (-0.206, 0.2, 0.036, 0.103, 0.038), (-0.212, 0.09, 0.042, 0.104, 0.043), (-0.216, 0.06, 0.042, 0.104, 0.043)])
HIND = Limb(M, [(0.2, 0.61, 0.12, 0.088, 0.07), (0.185, 0.47, 0.088, 0.1, 0.068), (0.222, 0.36, 0.056, 0.103, 0.05), (0.252, 0.29, 0.047, 0.104, 0.044), (0.24, 0.2, 0.037, 0.104, 0.038), (0.228, 0.09, 0.042, 0.105, 0.043), (0.224, 0.06, 0.042, 0.105, 0.043)])
SKULL = Limb(M, [(-0.35, 1.025, 0.06, 0, 0.06), (-0.392, 0.992, 0.084, 0, 0.07), (-0.44, 0.94, 0.074, 0, 0.063), (-0.482, 0.888, 0.054, 0, 0.049), (-0.512, 0.848, 0.047, 0, 0.046), (-0.526, 0.828, 0.036, 0, 0.037)], ref=(0, -0.7, 0.7))


def add_body(b):
    b.add("trunk", TRUNK.shape(28), COAT, "body"); b.add("neck", NECK.shape(26), COAT, "head")
    b.add("breast", ell((0.055, -0.285, 0.6), (0.075, 0.07, 0.1)), COAT, "body", mirror=True)
    for L in (FORE, HIND):
        L.w, L.h = L.w * 1.12, L.h * 1.12
    b.add("fore", FORE.shape(22), COAT, "leg{s}", mirror=True); b.add("hind", HIND.shape(22), COAT, "hind{s}", mirror=True)
    b.add("skull", SKULL.shape(26), COAT, "head"); b.add("jaw", ell((0.03, -0.385, 0.925), (0.036, 0.062, 0.058)), COAT, "head", mirror=True)
    b.add("lip", ell((0, -0.503, 0.815), (0.037, 0.034, 0.024), rot=(40, 0, 0)), COAT, "head")
    b.paint(lambda P: 0.85 * smoothstep(0.56, 0.44, P[:, 2]) * (P[:, 2] > 0.4), COATD, on=["trunk", "breast"])
    b.paint(lambda P: 0.7 * smoothstep(0.075, 0.045, np.abs(P[:, 0])) * (P[:, 2] < 0.5), COATD, on=["fore", "hind"])
    b.paint(lambda P: 0.7 * smoothstep(0.045, 0.0, np.abs(P[:, 0])) * (P[:, 1] < -0.2), COATD, on=["neck"])
    b.paint(lambda P: 0.45 * smoothstep(0.05, 0.02, np.abs(P[:, 2] - 0.86 + 0.6 * (P[:, 1] + 0.42))) * (P[:, 1] > -0.44), COATD, on=["jaw", "skull"])


def add_head(b, tree):
    at = SKULL.at(tree, 0.03)
    # the helm: one plate a side that meet along the ridge of the face, with a point beside the nostril and one on the nose
    O = [(-3, 0), (-3, 86), (6, 84), (22, 70), (40, 80), (46, 66), (74, 54), (96, 46), (112, 40), (132, 30), (122, 22), (138, 12), (122, 6), (124, 0)]
    for s in (1, -1):
        V, F = cutout(lambda u, v, l, s=s: at(np.asarray(u) * s, v, np.asarray(l) + 0.006 * np.exp(-(np.asarray(u) / 14.0) ** 2)), O, 0.013, 0.02, 9.0); b.add(f"helm{s}", (V, F), None, "head", tint=tone(V, F, ICE), fuse=False, surface="shell")
    for i, (L, R) in enumerate((([(14, 10), (30, 26), (34, 44), (22, 66), (10, 84)], (0.006, 0.0165, 0.0155, 0.011, 0.002)), ([(72, 6), (88, 24), (76, 44), (52, 62), (42, 76)], (0.003, 0.011, 0.012, 0.0095, 0.002)))):
        P = at([p[0] for p in L], [p[1] for p in L], [0.012] * 5); horn(b, f"ridge{i}", P, R, ICE, "head", seg=5, n=8, seed=i, mirror=True)
    # the spikes behind the cheek
    for i, (p, d, L, r) in enumerate((((0.052, -0.35, 1.03), (0.3, 0.62, 0.8), 0.125, 0.026), ((0.064, -0.352, 0.985), (0.5, 0.95, 0.42), 0.105, 0.024), ((0.066, -0.365, 0.945), (0.45, 1, 0.05), 0.095, 0.023))):
        p, d = np.array(p), unit(*d); horn(b, f"spike{i}", [p - d * 0.03, p + d * L * 0.4, p + d * L + (0, 0, 0.012)], (r, r * 0.8, 0.001), ICE, "head", seg=5, n=3, seed=10 + i, mirror=True)
    # the two horns: out of the brow, forward and apart, then up
    horn(b, "horn", [(0.036, -0.4, 1.035), (0.084, -0.468, 1.09), (0.13, -0.498, 1.165), (0.151, -0.486, 1.24), (0.143, -0.452, 1.315)], (0.051, 0.047, 0.039, 0.026, 0.001), ICE, "head", seg=6, n=9, seed=4, mirror=True, flat=0.85)
    horn(b, "hornroot", [(0.026, -0.385, 1.02), (0.044, -0.42, 1.047), (0.06, -0.442, 1.067)], (0.05, 0.054, 0.042), (ICE[2], ICE[0], "#4A82AE"), "head", seg=7, n=2, seed=5, mirror=True)
    # ears between the mane and the helm
    b.add("ear", outward(ell((0.05, -0.335, 1.105), (0.023, 0.014, 0.052), rot=(8, 16, 0), deform=lambda V: V * np.stack([np.where(V[:, 2] > 0, 1 - 0.8 * np.clip(V[:, 2], 0, 1) ** 1.3, 1)] * 2 + [np.ones(len(V))], 1), sub=3)), COAT, "head", fuse=False, mirror=True)
    for s in (1, -1):
        f = so.Face(tree, (0.031, -0.518, 0.848), (0.62, -0.75, 0.05), s); b.add(f"nostril{s}", cutout(f.at, so.oval(0.0085, 0.0135, n=14), 0.0015, 0.006, 0.01), "#4A5674", "head", fuse=False, surface="skin")
        L = [np.array(tree.find_nearest(Vector((x * s, y, z)))[0]) for x, y, z in ((0.004, -0.545, 0.812), (0.022, -0.53, 0.808), (0.037, -0.505, 0.812), (0.04, -0.48, 0.826))]
        b.add(f"mouth{s}", outward(tube(spline(L, n=12), np.interp(np.linspace(0, 1, 12), [0, 0.6, 1], [0.0038, 0.0038, 0.0015]), seg=6, per=1)), "#4A5674", "head", fuse=False)


def add_mane(b, tree):
    face = lambda s: (0.9 * s, -0.25, 0.25)
    b.add("crest", outward(tube([(0, -0.36, 1.06), (0, -0.3, 1.04), (0, -0.225, 0.95), (0, -0.15, 0.85), (0, -0.09, 0.765)], [0.05, 0.068, 0.07, 0.062, 0.035], seg=14, per=4)), "#6FA8CC", "head", fuse=False, surface="hair")
    n = 0
    # three rows a side, the lowest first: (root's y, z), the way it falls (dy, dz), its length, its width
    for row, (x0, off, R) in enumerate(((0.05, 0.0, ((-0.3, 1.02, 0.02, 0.33, 0.075), (-0.245, 0.96, 0.03, 0.36, 0.085), (-0.19, 0.9, 0.05, 0.33, 0.085), (-0.14, 0.835, 0.075, 0.25, 0.075))),
                                       (0.035, 0.02, ((-0.33, 1.05, 0.05, 0.27, 0.07), (-0.27, 1.01, 0.085, 0.31, 0.08), (-0.21, 0.94, 0.11, 0.28, 0.08), (-0.155, 0.87, 0.12, 0.23, 0.07))),
                                       (0.018, 0.036, ((-0.34, 1.075, 0.12, 0.18, 0.065), (-0.275, 1.045, 0.15, 0.2, 0.075), (-0.215, 0.97, 0.16, 0.19, 0.07), (-0.16, 0.9, 0.15, 0.16, 0.065))))):
        for i, (y, z, dy, L, w) in enumerate(R):
            for s in (1, -1):
                P = []; k = (1.0 if s > 0 else 0.9) * (1 + 0.06 * math.sin(3 * i + row))
                for t in np.linspace(0, 1, 5):
                    yy, zz = y + dy * t ** 1.5 - 0.02 * math.sin(math.pi * t), z - L * k * t; h = tree.ray_cast(Vector((0.4 * s, yy, zz)), Vector((-s, 0, 0))); x = abs(h[0][0]) if h[0] is not None and h[0][0] * s > 0 else 0.03
                    P.append((s * (max(x, x0 * (1 + t)) + off * (0.5 + 0.5 * t) + 0.012 + (0.022 * (t - 0.6) if t > 0.6 else 0)), yy, zz))
                tress(b, f"mane{n}", P, [w * 0.3, w * 0.5, w * 0.48, w * 0.3, 0], [w * 0.17, w * 0.2, w * 0.18, w * 0.12, 0], "head", stops=MANE, ridges=3, face=face(s), n=12, m=12, seed=n * 1.7, deep=0.2, tone=(1.0, 0.93, 1.07)[(i + row) % 3]); n += 1
    # the points that break its outline behind, and the shock over the poll
    for i, (p, d, L, w) in enumerate((((0, -0.31, 1.09), (0.22, 0.85, 0.5), 0.2, 0.062), ((0.0, -0.33, 1.1), (-0.12, 0.6, 0.9), 0.15, 0.052), ((0.015, -0.28, 1.075), (0.3, 1, 0.12), 0.22, 0.066), ((0, -0.24, 1.0), (-0.1, 1, 0.05), 0.2, 0.066),
                                       ((0, -0.21, 0.95), (0.2, 1, -0.12), 0.185, 0.064), ((0, -0.18, 0.89), (-0.12, 1, -0.2), 0.17, 0.06), ((0, -0.15, 0.835), (0.12, 1, -0.3), 0.15, 0.055), ((0.01, -0.36, 1.095), (0.25, 0.2, 1), 0.1, 0.045))):
        p, d = np.array(p), unit(*d); P = [p - d * 0.03, p + d * L * 0.35 + (0, 0, 0.012), p + d * L * 0.7 + (0, 0, 0.006), p + d * L - (0, 0, 0.004)]
        tress(b, f"point{i}", P if i in (1, 7) else [q + np.array([0, 0.004, 0]) for q in P], [w * 0.42, w * 0.5, w * 0.32, 0], [w * 0.26, w * 0.26, w * 0.16, 0], "head", stops=MANE, ridges=3, face=(0.75, -0.35, 0.5), n=10, m=12, seed=i * 2.1, deep=0.2, tone=(1.02, 0.94)[i % 2])
    for i, (y, z, dy, L, w) in enumerate(((-0.29, 1.05, 0.75, 0.27, 0.085), (-0.235, 0.985, 0.7, 0.27, 0.09), (-0.185, 0.915, 0.6, 0.25, 0.09), (-0.14, 0.845, 0.55, 0.2, 0.08))):      # down the back of the neck, a pair and one between
        for s in (1, -1, 0):
            p = np.array([0.04 * s, y + 0.045 + (0.022 if s == 0 else 0), z + (0.03 if s == 0 else 0)]); d = unit(0.16 * s, dy, -1)
            tress(b, f"back{i}{s}", [p - d * 0.03, p + d * L * 0.35 + (0, 0.014, 0), p + d * L * 0.72 + (0, 0.012, 0), p + d * L + (0, 0.03, 0)], [w * 0.42, w * 0.55, w * 0.38, 0], [w * 0.2, w * 0.22, w * 0.14, 0], "head", stops=MANE, ridges=3, face=(0.35 * s, 0.9, 0.3), n=10, m=12, seed=i * 1.3 + s, deep=0.22, tone=(1.0, 0.92, 1.05)[s])


def add_cape(b, tree):
    T = TRUNK.at(tree, 0.1)
    def over(s, h):
        def S(u, d):
            u, d = np.broadcast_arrays(np.asarray(u, float), np.asarray(d, float)); return T(np.ravel(d) * s, 6 + 72 * np.ravel(u), np.full(u.size, h)).reshape(*u.shape, 3)
        return S
    for s in (1, -1):
        tier(b, f"icicles{s}", over(s, 0.012), 8, lambda u: 0 * u + 30.0, lambda u: 134 + 20 * np.sin(u * 17 + 0.6) - 14 * (u > 0.85), "body", (ICE[2], ICE[0], ICE[1]), deep=0.62, bump=0.009, thick=0.024, rise=0.006, per=8, nv=9, seed=5 if s > 0 else 8, sharp=1.2, sway=0.0, tilt=0, surface="shell", mix=0.3)
        tier(b, f"sheet{s}", over(s, 0.024), 12, lambda u: 0 * u - 2.0, lambda u: 80 + 10 * np.sin(u * 13), "body", (ICE[2], "#9ACDE5", "#C9EAF5"), deep=0.5, bump=0.006, thick=0.02, rise=0.006, per=6, nv=7, seed=2 if s > 0 else 3, sharp=1.5, sway=0.0, tilt=0, surface="shell", mix=0.4)
    # slabs of ice down the spine, each over the next
    for i, (v0, v1) in enumerate(((2, 27), (20, 44), (37, 61), (54, 75))):
        def place(p, t, v0=v0, v1=v1, i=i):
            p, t = np.ravel(np.asarray(p, float)), np.ravel(np.asarray(t, float)); a = (2 * p - 1) * (44 + 5 * (i % 2)); v = v0 + (v1 - v0) * t - 7 * (1 - t) * np.abs(np.sin(p * math.pi * 3 + i)); h = 0.026 + 0.016 * (1 - t)
            P = T(a, v, h); N = P - T(a, v, h - 0.01); return P, N / np.linalg.norm(N, axis=1, keepdims=True)
        slabbed(b, f"slab{i}", place, ("#93C8E2", "#BFE4F2", ICE[2]), "body", nu=17, nv=7, thick=0.024, soft=0.14)
    # the collar: from the withers round to a keel on the breast, and the long icicle under it
    strake(b, "collar", tree, [(0.05, -0.07, 0.79), (0.125, -0.13, 0.76), (0.15, -0.21, 0.69), (0.125, -0.29, 0.635), (0.06, -0.345, 0.59), (-0.004, -0.36, 0.565)], (0.01, 0.06, 0.075, 0.075, 0.085, 0.1), ("#7DB4D5", "#A9D7EC", "#4F86B3"), "body", thick=0.02, mirror=True, seed=3, lift=0.012)
    for i, (x, y, z, L, r) in enumerate(((0, -0.372, 0.55, 0.17, 0.034), (0.05, -0.352, 0.57, 0.09, 0.02), (0.092, -0.325, 0.6, 0.105, 0.021), (0.128, -0.28, 0.61, 0.08, 0.02), (0.15, -0.225, 0.64, 0.1, 0.021))):
        p = np.array([x, y, z]); horn(b, f"drop{i}", [p + (0, 0, 0.03), p - (0, 0.004, L * 0.4), p - (0, -0.004, L)], (r, r * 0.72, 0.001), ICE, "body", seg=5, n=4, seed=20 + i, mirror=x > 0)


def add_tail(b):
    C = spline([(0.0, 0.31, 0.735), (0.012, 0.385, 0.715), (0.035, 0.425, 0.6), (0.065, 0.43, 0.44), (0.1, 0.455, 0.28), (0.125, 0.5, 0.13)], n=40); f = (0.62, 0.72, 0.25)
    tress(b, "tail", C[::6].tolist() + [C[-1]], [0.035, 0.06, 0.078, 0.078, 0.066, 0.05, 0.03, 0], [0.032, 0.045, 0.05, 0.048, 0.04, 0.03, 0.02, 0], "tail", stops=MANE, ridges=4, face=f, n=22, m=18, seed=1, deep=0.2)
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    for i, (t, side, L, w) in enumerate(((0.05, -0.5, 0.16, 0.05), (0.1, 0.7, 0.2, 0.06), (0.16, -0.9, 0.2, 0.06), (0.24, 0.9, 0.22, 0.062), (0.32, -0.9, 0.22, 0.062), (0.42, 0.95, 0.23, 0.064), (0.5, -0.8, 0.22, 0.06), (0.6, 0.85, 0.22, 0.058), (0.68, -0.7, 0.18, 0.05))):
        j = int(t * 39); p, d = C[j], T[j]; o = unit(*np.cross(np.array(f), d)); o = o * np.sign(o[1] + 0.3 * o[0]); q = d + o * side * 0.42 + np.array([0, 0.12, 0]); q = unit(*q); n = np.array(f) * 0.035
        tress(b, f"tail{i}", [p + n * 0.6, p + n + q * L * 0.4, p + n * 0.8 + q * L * 0.75 + o * side * 0.012, p + n * 0.5 + q * L + o * side * 0.03], [w * 0.4, w * 0.5, w * 0.34, 0], [w * 0.24, w * 0.24, w * 0.16, 0], "tail", stops=MANE, ridges=3, face=f, n=10, m=12, seed=3 * i, deep=0.2, tone=(1.04, 0.92)[i % 2])


def add_feet(b):
    for tag, y, bone, sd in (("fore", -0.214, "leg{s}", 3), ("hind", 0.226, "hind{s}", 7)):
        hoof(b, tag + "hoof", (0.105, y - 0.008), 0.056, 0.075, ICE, bone, ahead=0.38)
        def S(u, s, y=y):
            a = 2 * math.pi * np.asarray(u, float); r = 0.047 + 0.026 * np.clip(np.asarray(s, float), 0, 1) ** 0.8; return np.stack(np.broadcast_arrays(0.105 + r * np.sin(a), y - r * np.cos(a) - 0.012 * np.asarray(s), 0.135 - 0.105 * np.asarray(s)), -1)
        tier(b, tag + "fet", S, 10, lambda u: 0 * u, lambda u: 0 * u + 0.95, bone, (COATD, "#C4CFE2", "#E2E9F3"), deep=0.4, bump=0.008, thick=0.012, rise=0.006, per=5, nv=6, seed=sd, closed=True, tilt=0, mirror=True, mix=0.4)
        frill(b, tag + "frost", (0.104, y), [(0.115, 0.063), (0.135, 0.07), (0.155, 0.066)], ICE, bone, teeth=8, up=0.04, down=0.016, seed=sd)


def hoarsteed(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); tree = b.skin(0.0095)
    add_head(b, tree); add_mane(b, tree); add_cape(b, tree); add_tail(b); add_feet(b)
    def weigh(P, W, bi):                                                      # the neck follows the head more and more on its way up
        a, c = np.array([0, -0.14, 0.68]), np.array([0, -0.32, 0.97]); h = W[:, bi["head"]] * (1 - smoothstep(0.1, 0.6, (P - a) @ (c - a) / ((c - a) @ (c - a)))); W[:, bi["head"]] -= h; W[:, bi["body"]] += h; return W
    k.weigh = weigh
    build_worn(b, ["mane", "back"], voxel=0.0095, smooth=4, band=0.006, wband=0.05)
    almond = [(-1.0, -0.62), (-0.55, 0.12), (0.05, 0.52), (0.6, 0.62), (1.0, 0.42), (0.75, -0.3), (0.15, -0.72), (-0.5, -0.85)]
    ex.eyes_of(b, tree, (0.066, -0.428, 0.975), (0.86, -0.5, 0.1), (0.044, 0.03), almond,
               [(None, "#0C1230", None), (so.oval(0.42, 0.62, (0.02, -0.12), n=18), "#1B2C66", None), (so.oval(0.17, 0.24, (0.12, 0.16), n=12), "#FFFFFF", None)], INK, brow=(0.1, 0.45), line=0.34, rim=1.2, base=0.0145)
    k.export(out)


if __name__ == "__main__":
    hoarsteed(*args())
