# Juggernaw (No. 2834 of our own, grown from Drednaw) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/juggernaw.py -- <the export's Juggernaw.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2834-Juggernaw.jpg) and its three views: Drednaw grown into an ironclad:
# a dark green shell like a hull, its plates held by riveted iron straps, a ridge of rock for a keel and a wale of brown
# blocks all round it that rises in an arch over the neck; a long thick neck, a hooked beak and a heavy pale jaw hanging
# open; and from the bone over its brow the horn, a ship's ram, swept up and forward. Stones are set in its forelegs, and its
# tail curls up behind with thorns along it.
# Joints: body (0, 0, 0.302), head (0, -0.238, 0.324), tail (0, 0.281, 0.27), leg (0.165, -0.162, 0.184), hind (0.165, 0.162, 0.184).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, sheet, srgb, unit, spline, smoothstep, inside, outward, boxy, tri, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
lick = sibling("kirinine").lick
cutout = sibling("totemsight").cutout
caster = sibling("cerberhound").caster
so, ex = sibling("somnarna"), sibling("excavabbit")
noise = sibling("galleonghast").noise

SHELL, SHELLL, SHELLD = "#35543A", "#4A6E4B", "#263C2B"
SKIN, SKIND = "#50664A", "#394B36"
TAN, TAND = "#8C8069", "#665C4B"
RIM = ("#352B24", "#574639", "#7A6552")
ROCK = ("#3F3A30", "#5F5848", "#847B66")
IRON, IRONL, RIVET = "#554E44", "#6E665A", "#A49B8A"
HORN = ("#857F70", "#B3AC9A", "#D6D0C0")
JAW, JAWD = "#ADA793", "#827B69"
CLAW = ("#5A5648", "#878270", "#B2AD9A")
INK, MOUTH, TONGUE = "#1B1A17", "#43292A", "#7C5B50"

SC, SR = np.array([0, 0.035, 0.28]), np.array([0.246, 0.272, 0.278])


# ==== the shell =================================================================================================================
RIMZ = ([0, 18, 34, 52, 75, 105, 135, 160, 180], [0.448, 0.442, 0.405, 0.315, 0.25, 0.232, 0.258, 0.3, 0.315])


def dome(phi, z, lift=0.0):
    """Places on the shell: phi degrees round it from the front toward +X, z their height."""
    phi, z = np.broadcast_arrays(np.asarray(phi, float), np.asarray(z, float)); q = np.radians(phi); h = np.clip((z - SC[2]) / SR[2], -1, 1); r = np.sqrt(np.maximum(1 - h * h, 0))
    P = SC + np.stack([SR[0] * r * np.sin(q), -SR[1] * r * np.cos(q), SR[2] * h], -1); N = (P - SC) / SR ** 2; N /= np.linalg.norm(N, axis=-1, keepdims=True); return P + N * np.asarray(lift, float)[..., None]


def hull_at(b, a, lift=0.0):
    """The same shell by ribs: b degrees along it from its middle (front below nought), a degrees down from the keel toward +X."""
    b, a = np.broadcast_arrays(np.radians(np.asarray(b, float)), np.radians(np.asarray(a, float))); d = np.stack([np.cos(b) * np.sin(a), np.sin(b), np.cos(b) * np.cos(a)], -1)
    P = SC + d * SR; N = d / SR; N /= np.linalg.norm(N, axis=-1, keepdims=True); return P + N * np.asarray(lift, float)[..., None]


rim_z = lambda phi: np.interp(np.abs((np.asarray(phi, float) + 180) % 360 - 180), *RIMZ)


def add_shell(b):
    m = 64; ph = np.arange(m) * 360 / m; z0 = rim_z(ph); R = []
    for t, l in ((0.0, -0.035), (0.0, 0.0), (0.12, 0), (0.28, 0), (0.45, 0), (0.62, 0), (0.77, 0), (0.88, 0), (0.955, 0), (0.992, 0)):
        R.append(dome(ph, z0 + (SC[2] + SR[2] - z0) * t, np.full(m, l)))
    V, F = ex.solid(np.array(R)); d = (V - SC) / SR; a = np.degrees(np.arctan2(np.abs(d[:, 0]), d[:, 2])); C = ramp(d[:, 2] + 0.18 * noise(V, 0.5), [(-0.1, SHELLD), (0.35, SHELL), (0.75, SHELL), (1.05, SHELLL)])
    b.add("shell", (V, F), None, "body", tint=C, fuse=False, surface="shell")


def strap(b, name, P, N, w, thick=0.0085, studs=0.034, mirror=True):
    """An iron strap lying on the shell along places P with their normals N, its rivets down the middle of it."""
    P, N = np.array(P), np.array(N); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S = np.cross(T, N); S /= np.linalg.norm(S, axis=1, keepdims=True)
    prof = [(-1, -0.6), (-1, 0.75), (-0.82, 1.0), (0.82, 1.0), (1, 0.75), (1, -0.6)]; R = np.stack([P + S * w / 2 * x + N * thick * y for x, y in prof], 1); V, F = ex.solid(R)
    b.add(name, (V, F), None, "body", tint=ramp(np.append(np.tile([0, 0.3, 1, 1, 0.3, 0], len(P)), [0, 0]), [(0, "#38332C"), (0.4, IRON), (1, IRONL)]), fuse=False, mirror=mirror, surface="metal")
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = max(int(s[-1] / studs), 1)
    for i in range(n):
        q = (i + 0.5) / n * s[-1]; p, m = (np.array([np.interp(q, s, X[:, j]) for j in range(3)]) for X in (P, N)); V, F = ell((0, 0, 0), (0.0072, 0.0072, 0.0052), sub=1); x = unit(*np.cross(m, (0.1, 1, 0.2))); y = np.cross(m, x)
        b.add(f"{name}rivet{i}", (V @ np.stack([x, y, m]) + p + m * thick, F), RIVET, "body", fuse=False, mirror=mirror, surface="metal")


def add_straps(b):
    n_ = lambda P: ((P - SC) / SR ** 2) / np.linalg.norm((P - SC) / SR ** 2, axis=1, keepdims=True)
    for i, (y, top) in enumerate(((-27, 33), (6, 31), (38, 34))):                                    # the ribs, from under the wale up to the long strap
        A = np.linspace(top, 104, 40); P = hull_at(y + 3 * np.sin(np.radians(A * 2)), A); ph = np.degrees(np.arctan2(P[:, 0], -(P[:, 1] - SC[1]))); P = P[P[:, 2] > rim_z(ph) - 0.004][::3]; strap(b, f"rib{i}", P, n_(P), 0.0265)
    P = hull_at(np.linspace(-29, 62, 24), np.interp(np.linspace(0, 1, 24), [0, 0.35, 0.6, 1], [33, 30, 31, 42])); strap(b, "long", P, n_(P), 0.025)
    P = hull_at(np.linspace(-29, -50, 9), np.linspace(33, 16, 9)); P = P[P[:, 2] > 0.44]; strap(b, "bow", P, n_(P), 0.025, studs=0.03)


def block(b, name, O, tones, bone, mirror=False, seed=0, surface="shell"):
    V, F = hull(O); b.add(name, (V, F), None, bone, tint=ex.lit(V, F, tones, way=(0.2, -0.3, 0.93)), fuse=False, mirror=mirror, surface=surface)


def add_rim(b):
    """The wale: blocks end to end round the shell's edge, over the neck in an arch."""
    P = [dome(p, rim_z(p)) for p in np.linspace(0, 360, 721)]; P = np.array(P); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); rs = np.random.RandomState(3); n = 23; e = (np.arange(n + 1) + 0.5) / n * s[-1]; e[1:-1] += rs.uniform(-0.007, 0.007, n - 1)
    at = lambda q: np.array([np.interp(q % s[-1], s, P[:, j]) for j in range(3)])
    for i in range(n):
        O = []
        for q, g in ((e[i] + 0.003, 0.82), (e[i] + 0.011, 1.0), (e[i + 1] - 0.011, 1.0), (e[i + 1] - 0.003, 0.82)):
            p = at(q); t = unit(*(at(q + 0.004) - at(q - 0.004))); o = (p - SC) / SR ** 2; o = unit(*(o - t * (o @ t))); u = np.cross(o, t); u = u * (1 if u[2] > 0 else -1); h = rs.uniform(0.94, 1.08)
            O += [p + o * a * g + u * c * g * h for a, c in ((-0.014, 0.026), (0.018, 0.0225), (0.027, 0.006), (0.026, -0.018), (0.012, -0.0265), (-0.014, -0.024))]
        block(b, f"rim{i}", O, RIM, "body")


def rock(b, name, p, n, way, l, w, h, seed, tones=ROCK, bone="body", mirror=False, peak=0.0):
    """A split of rock lying on a place: way its length, h how far it stands, its crest leaning by peak of its length."""
    rs = np.random.RandomState(seed); p, n = np.array(p, float), unit(*n); t = np.array(way, float); t = unit(*(t - n * (t @ n))); s = np.cross(n, t); O = []
    for a, c in ((-1, -0.35), (-1, 0.4), (-0.45, 1), (0.4, 0.95), (1, 0.35), (1, -0.4), (0.5, -1), (-0.4, -0.95)):
        a, c = a * rs.uniform(0.86, 1.1), c * rs.uniform(0.86, 1.1); O.append(p + t * a * l / 2 + s * c * w / 2 - n * 0.012)
        O.append(p + t * (a * 0.72 + peak) * l / 2 + s * c * 0.72 * w / 2 + n * h * rs.uniform(0.72, 1.0) * (1 + 0.35 * a * np.sign(peak + 1e-9) * (peak != 0)))
    block(b, name, O, tones, bone, mirror=mirror)


def add_keel(b):
    for i, (y, l, w, h, pk) in enumerate(((-31, 0.13, 0.088, 0.05, 0.25), (-7, 0.12, 0.074, 0.03, 0.15), (14, 0.13, 0.084, 0.04, 0.2), (36, 0.12, 0.074, 0.032, 0.15), (57, 0.1, 0.06, 0.026, 0.15))):
        P = hull_at([y - 1, y + 1], [3 * (-1) ** i] * 2); p = P.mean(0); n = (p - SC) / SR ** 2; rock(b, f"keel{i}", p, n, unit(*(P[1] - P[0])) + np.array([0.18 * (-1) ** i, 0, 0]), l, w, h, 40 + i, peak=pk)
    # the second ridge, half way down each flank, drawn out to a point before
    for i, (y, a, l, w, h) in enumerate(((-24, 52, 0.125, 0.046, 0.026), (-1, 47, 0.12, 0.062, 0.034), (23, 48, 0.12, 0.054, 0.03), (45, 55, 0.1, 0.046, 0.024))):
        P = hull_at([y - 2, y + 2], [a + (1.6 if i == 0 else 0), a]); p = P.mean(0); rock(b, f"side{i}", p, (p - SC) / SR ** 2, P[1] - P[0], l, w, h, 60 + i, mirror=True, peak=0.1)


# ==== the body, the legs and the tail ==============================================================================================
FEET = (("leg", "leg{s}", -0.165, -0.03, ((0.14, -0.15, 0.235), (0.186, -0.176, 0.17), (0.2, -0.182, 0.1), (0.206, -0.19, 0.07)), (0.084, 0.077, 0.068, 0.066)),
        ("hind", "hind{s}", 0.165, 0.0, ((0.135, 0.15, 0.22), (0.176, 0.178, 0.155), (0.188, 0.196, 0.1), (0.194, 0.188, 0.066)), (0.082, 0.074, 0.062, 0.061)))


def add_body(b):
    b.add("trunk", ell((0, 0.02, 0.255), (0.19, 0.235, 0.14), deform=boxy(2.2)), SKIN, "body")
    b.add("breast", ell((0, -0.15, 0.25), (0.13, 0.1, 0.105)), SKIN, "body")
    b.add("neck", tube([(0, -0.12, 0.335), (0, -0.2, 0.325), (0, -0.285, 0.318)], [0.118, 0.105, 0.088], seg=24), SKIN, "head")
    for nm, bone, y, dy, P, R in FEET:
        b.add(nm, tube(P, R, seg=20), SKIN, bone, mirror=True); f = P[-1]
        b.add(nm + "foot", ell((f[0] + 0.004, f[1] - 0.03, 0.036), (0.072, 0.074, 0.036), deform=boxy(2.4)), SKIN, bone, mirror=True)
        for i, x in enumerate((-0.05, -0.018, 0.018, 0.05)):
            b.add(f"{nm}toe{i}", ell((f[0] + 0.004 + x, f[1] - 0.085 + abs(x) * 0.45, 0.028), (0.0205, 0.03, 0.026), sub=3), SKIN, bone, mirror=True)
    T = [(0.0, 0.2, 0.245), (0.018, 0.29, 0.2), (0.058, 0.365, 0.178), (0.108, 0.405, 0.205), (0.132, 0.405, 0.265), (0.13, 0.385, 0.325), (0.124, 0.372, 0.375)]
    b.add("tail", tube(T, [0.085, 0.066, 0.052, 0.042, 0.033, 0.022, 0.004], seg=18), SKIN, "tail")
    # the pale plastron, its plates scored; the pale underside of neck and tail
    b.paint(lambda P: inside(P[:, 2] - 0.185 - 0.02 * np.cos(P[:, 1] * 14), 0.004) * inside(np.abs(P[:, 1]) - 0.24, 0.01), TAN, on=["trunk", "breast"])
    b.paint(lambda P: inside(P[:, 2] - np.interp(P[:, 1], [-0.3, -0.24, -0.14, -0.08], [0.31, 0.3, 0.25, 0.2]) - 0.006 * np.sin(P[:, 1] * 130), 0.004) * inside(P[:, 1] + 0.06, 0.01) * inside(np.abs(P[:, 0]) - 0.115, 0.01), TAN, on=["neck", "breast"])
    b.paint(lambda P: 0.7 * (inside(np.abs(tri(P[:, 1] * 9.0 + 0.25)) - 0.09, 0.05) + inside(np.abs(P[:, 0]) - 0.0035, 0.004)) * inside(P[:, 2] - 0.18, 0.004) * inside(np.abs(P[:, 1]) - 0.22, 0.01), TAND, on=["trunk", "breast"])
    b.paint(lambda P: 0.55 * inside(np.abs(tri((P[:, 1] + 0.35 * P[:, 2]) * 17)) - 0.1, 0.08) * inside(P[:, 1] + 0.16, 0.01) * inside(P[:, 2] - 0.3, 0.02), TAND, on=["neck"])
    L = spline(T, n=70)
    def under(P):
        i = ((P[:, None] - L[None]) ** 2).sum(2).argmin(1); t = np.gradient(L, axis=0)[i]; t /= np.linalg.norm(t, axis=1, keepdims=True); c = np.array([0.03, 0.27, 0.34]); u = c - L[i]; u -= t * (u * t).sum(1, keepdims=True); u /= np.linalg.norm(u, axis=1, keepdims=True); return inside(((P - L[i]) * u).sum(1) + 0.012, 0.004) * (P[:, 1] > 0.22)
    b.paint(under, TAN, on=["tail"])
    b.paint(lambda P: 0.4 * smoothstep(0.35, 0.8, noise(P, 0.55)), SKIND, on=["neck", "leg", "hind", "tail", "trunk"])
    b.paint(lambda P: 0.55 * sum(inside(np.abs(P[:, 2] - z - 0.05 * (np.abs(P[:, 0]) - 0.19) - 0.05 * np.sin(P[:, 1] * 22)) - 0.002, 0.004) for z in (0.075, 0.09)), SKIND, on=["leg", "hind"])


def add_stones(b, tree):
    """Claws, the stones set in the legs, and the thorns down the tail."""
    for nm, bone, y, dy, P, R in FEET:
        f = P[-1]
        for i, x in enumerate((-0.05, -0.018, 0.018, 0.05)):
            p = np.array([f[0] + 0.004 + x, f[1] - 0.102 + abs(x) * 0.45, 0.034]); d = unit(x * 5, -1, -0.12); V, F = lick([p - d * 0.012, p + d * 0.014 + (0, 0, 0.003), p + d * 0.034 - (0, 0, 0.004), p + d * 0.05 - (0, 0, 0.013)], [0.0165, 0.0175, 0.012, 0.002], (1, 0, 0), 0.9)
            b.add(f"{nm}claw{i}", (V, F), None, bone, tint=ex.lit(V, F, CLAW), fuse=False, mirror=True, surface="shell")
    S = {"leg": ((-4, 0.2, 0.05), (22, 0.21, 0.036), (-24, 0.172, 0.04), (9, 0.158, 0.046), (38, 0.168, 0.036), (-8, 0.122, 0.04), (24, 0.118, 0.042), (-34, 0.13, 0.03), (50, 0.125, 0.03), (6, 0.088, 0.03), (62, 0.2, 0.028), (8, 0.24, 0.026)), "hind": ((58, 0.165, 0.044), (32, 0.17, 0.032), (80, 0.135, 0.034), (46, 0.125, 0.03), (84, 0.185, 0.028), (62, 0.205, 0.026))}
    j = 0
    for nm, bone, y, dy, P, R in FEET:
        L = np.array(P)
        for a, z, r in S[nm]:
            c = np.array([np.interp(-z, -L[:, 2], L[:, 0]), np.interp(-z, -L[:, 2], L[:, 1]), z]); q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); h = tree.ray_cast(Vector(c + d * 0.2), Vector(-d))
            if h[0] is not None:
                rs = np.random.RandomState(500 + j); p, n = np.array(h[0]), unit(*(np.array(h[1]) + d * 0.6)); u = unit(*np.cross((0, 0, 1.0), n)); v = np.cross(n, u); w = np.linspace(0, 2 * math.pi, 6, endpoint=False) + rs.uniform(-0.22, 0.22, 6) + rs.uniform(0, 1)
                e = rs.uniform(0.78, 1.1); O = [p + (u * math.cos(g) / e + v * math.sin(g) * e) * r * 0.62 * k - n * 0.008 + n * hh for g in w for k, hh in ((1.0, 0.0), (0.98, 0.0115), (0.66, 0.0185))]; block(b, f"stone{j}", O, ROCK, bone, mirror=True)
            j += 1
    T = spline([(0.0, 0.2, 0.245), (0.018, 0.29, 0.2), (0.058, 0.365, 0.178), (0.108, 0.405, 0.205), (0.132, 0.405, 0.265), (0.13, 0.385, 0.325), (0.124, 0.372, 0.375)], n=100); c0 = np.array([0.03, 0.27, 0.34])
    for i, k in enumerate((28, 37, 46, 55, 64, 73, 82, 90)):
        t = unit(*(T[k + 2] - T[k - 2])); u = c0 - T[k]; u = unit(*(u - t * (u @ t))); s = np.cross(t, u); g = np.interp(k, [25, 60, 92], [1.0, 0.92, 0.62])
        for j2, (a, sz) in enumerate(((0, 1.0), (62, 0.72), (-62, 0.72))):
            if j2 and i % 2:
                continue
            q = math.radians(a); d = u * math.cos(q) + s * math.sin(q); h = tree.ray_cast(Vector(T[k] + d * 0.12), Vector(-d)); p = np.array(h[0]) if h[0] is not None else T[k]; e = unit(*(d + t * 0.45)); w = 0.0165 * g * sz
            V, F = hull([p - d * 0.008 + (t * x * 1.25 + np.cross(t, d) * y) * w for x, y in ((1, 0), (0.2, 0.85), (-1, 0.35), (-1, -0.35), (0.2, -0.85))] + [p + e * 0.044 * g * sz]); b.add(f"thorn{i}{j2}", (V, F), None, "tail", tint=ex.lit(V, F, ROCK), fuse=False, surface="shell")


# ==== the head =====================================================================================================================
def add_head(b):
    b.add("skull", ell((0, -0.315, 0.345), (0.088, 0.095, 0.066), deform=boxy(2.3)), SKIN, "head")
    b.add("snout", ell((0, -0.4, 0.325), (0.066, 0.068, 0.046), deform=boxy(2.2)), SKIN, "head")
    b.add("beak", tube([(0, -0.42, 0.33), (0, -0.462, 0.306), (0, -0.47, 0.278)], [0.04, 0.026, 0.006], seg=16), SKIN, "head")
    b.add("cheek", ell((0.072, -0.285, 0.31), (0.03, 0.05, 0.052)), SKIN, "head", mirror=True)
    b.add("maw", ell((0, -0.335, 0.268), (0.061, 0.095, 0.028)), MOUTH, "head")
    b.add("jaw", tube([(0, -0.265, 0.245), (0, -0.34, 0.215), (0, -0.4, 0.2)], [0.07, 0.064, 0.05], seg=20), JAW, "head")
    b.add("gum", tube([(0.082, -0.265, 0.275), (0.076, -0.33, 0.248), (0.058, -0.395, 0.228), (0.022, -0.44, 0.222), (0, -0.447, 0.222)], [0.03, 0.025, 0.02, 0.018, 0.019], seg=14), JAW, "head", mirror=True)
    b.add("hinge", ell((0.082, -0.255, 0.272), (0.028, 0.036, 0.034)), JAW, "head", mirror=True)
    b.paint(lambda P: inside(((P[:, 0] / 0.062) ** 2 + ((P[:, 1] + 0.345) / 0.083) ** 2 - 1) * 0.05, 0.004) * inside(np.abs(P[:, 2] - 0.262) - 0.04, 0.004), MOUTH, on=["jaw", "gum", "maw"])
    b.paint(lambda P: inside(0.286 - P[:, 2], 0.003) * inside(P[:, 1] + 0.24, 0.01), SKIN, on=["maw", "skull", "snout", "cheek"])
    b.paint(lambda P: 0.55 * smoothstep(0.3, 0.75, noise(P, 0.6, 2.0)), JAWD, on=["jaw", "gum", "hinge"])
    b.paint(lambda P: 0.65 * inside(P[:, 2] - 0.29, 0.006) * inside(P[:, 1] + 0.4, 0.01), SKIND, on=["snout", "beak"])


def add_mouth(b):
    b.add("tongue", ell((0, -0.352, 0.243), (0.042, 0.07, 0.017), rot=(10, 0, 0), sub=3), TONGUE, "head", fuse=False, surface="skin")
    for i, (x, y, z, d, l, r) in enumerate(((0.052, -0.418, 0.294, (0.05, -0.1, -1), 0.024, 0.0125), (0.034, -0.437, 0.234, (0.1, -0.25, 1), 0.022, 0.0135), (0.066, -0.392, 0.245, (0.15, -0.1, 1), 0.017, 0.0125))):
        p, d = np.array([x, y, z]), unit(*d); u = unit(*np.cross(d, (0.2, 1, 0))); v = np.cross(d, u); V, F = hull([p - d * 0.012 + (u * math.cos(a) + v * math.sin(a)) * r for a in np.linspace(0, 2 * math.pi, 5, endpoint=False)] + [p + d * l]); b.add(f"tooth{i}", (V, F), "#D3CCB8", "head", fuse=False, mirror=True, surface="shell")
    for s in (1, -1):
        b.add(f"nostril{s}", ell((0.031 * s, -0.4585, 0.334), (0.0085, 0.006, 0.0055), sub=2), INK, "head", fuse=False)


def add_ram(b):
    """The cap of bone over the crown and brow, broken at its edge, and the ram that grows out of it."""
    b.add("cap", ell((0, -0.31, 0.388), (0.084, 0.098, 0.034), deform=boxy(2.4)), HORN[1], "head")
    b.add("root", tube([(0, -0.35, 0.385), (0, -0.405, 0.378), (0, -0.44, 0.362)], [0.05, 0.05, 0.036], seg=18), HORN[1], "head")
    b.add("brow", tube([(0.034, -0.43, 0.366), (0.066, -0.392, 0.38), (0.087, -0.34, 0.386), (0.09, -0.29, 0.38)], [0.017, 0.0205, 0.0205, 0.017], seg=12), HORN[1], "head", mirror=True)
    for i, (x, y, z, r) in enumerate(((0.074, -0.26, 0.372, 0.024), (0.044, -0.222, 0.384, 0.026), (0.0, -0.212, 0.39, 0.028), (0.09, -0.3, 0.366, 0.019))):
        b.add(f"chip{i}", ell((x, y, z), (r, r * 1.1, r * 0.72), sub=3), HORN[1], "head", mirror=x > 0)
    b.paint(lambda P: 0.75 * smoothstep(0.1, 0.55, noise(P, 0.75, 1.0)), HORN[0]); b.paint(lambda P: 0.5 * smoothstep(0.395, 0.42, P[:, 2]), HORN[2])


def add_horn(b):
    L = spline([(0, -0.392, 0.37), (0, -0.43, 0.42), (0, -0.468, 0.468), (0, -0.492, 0.522), (0, -0.492, 0.585)], n=26); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); m = 11; t = np.linspace(0, 1, 26); a = np.linspace(0, 2 * math.pi, m, endpoint=False) + 0.2; rs = np.random.RandomState(9)
    X = np.array([1.0, 0, 0]); Y = np.cross(T, X); g = 1 + 0.07 * rs.uniform(-1, 1, m)[None] * np.interp(t, [0, 0.7, 1], [1, 0.8, 0])[:, None] + 0.025 * np.sin(t[:, None] * 26 + a[None] * 2); w = np.interp(t, [0, 0.12, 0.45, 0.8, 1], [0.054, 0.054, 0.041, 0.0195, 0.0015])[:, None] * g
    V, F = ex.solid(L[:, None] + (X * np.cos(a)[None, :, None] * 0.92 + Y[:, None] * np.sin(a)[None, :, None]) * w[..., None]); C = ex.lit(V, F, HORN, way=(0.45, -0.35, 0.8)); k = 0.35 * smoothstep(0.3, 0.8, noise(V, 0.7))[:, None] * np.append(1 - t.repeat(m), [1, 0])[:, None]; C = C * (1 - k) + srgb(HORN[0]) * k
    b.add("horn", (V, F), None, "head", tint=C, fuse=False, surface="shell")


GLARE = [(-1.0, -0.42), (-0.5, -0.02), (0.05, 0.3), (0.6, 0.5), (1.0, 0.46), (0.94, -0.1), (0.55, -0.64), (0, -0.84), (-0.62, -0.78)]


def juggernaw(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(b); add_head(b); tree = b.skin(0.0078)
    add_shell(b); add_straps(b); add_rim(b); add_keel(b); add_stones(b, tree); add_mouth(b)
    b.build(voxel=0.0078, smooth=4, band=0.005, wband=0.04)
    ex.eyes_of(b, tree, (0.077, -0.383, 0.346), (0.68, -0.72, 0.1), (0.0215, 0.0175), GLARE,
               [(None, "#E2DDCB", None), (so.oval(0.4, 0.62, (-0.12, -0.16), n=18), "#8A5A22", None), (so.oval(0.2, 0.42, (-0.12, -0.16), n=14), "#17120C", None)], INK,
               brow=(-0.1, 0.5), line=0.34, fine=0.009, rim=1.2, base=0.0)
    add_ram(b); add_horn(b); b.build(voxel=0.0066, smooth=2, band=0.005, wband=0.03, name="ram")
    k.export(out)


if __name__ == "__main__":
    juggernaw(*args())
