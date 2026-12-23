# Jarlkatt (No. 2863 of our own, grown from Perrserker) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/jarlkatt.py -- <the export's Jarlkatt.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2863-Jarlkatt.jpg) and its three views: Perrserker, whose helmet was its
# own hardened hair, grown into a jarl: a great dark brown beast on two bent legs under a cloak of shaggy fur that is its
# largest mass, a riveted iron helm with a nose-guard and spectacles and two horns, white eyes glowering under its band, its
# beard in three braids bound with silver, cream claws, and what a player must see first, the round iron shield on one
# forearm (on +X, where the game's front camera looks; the drawing has it on the near arm too).
# `shield` (a round boss-and-rim shield about any axis), `helm_at` and `loose_weights` (loose pieces shared between bones by
# place) are of use to others.
# Joints: body (0, 0, 0.336), arm (0.143, 0, 0.392), head (0, -0.044, 0.493), leg (0.077, 0, 0.202), tail (0, 0.11, 0.28).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, lathe, torus, srgb, unit, axes, frames, inside, smoothstep, outward, spline, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
ex = sibling("excavabbit")
cutout = sibling("totemsight").cutout
ph = sibling("pharaurum")
tier = sibling("huggrizzle").tier
tress = sibling("majesthound").tress
ridged = sibling("alpicorn").ridged
lick = sibling("kirinine").lick
eased = sibling("mephitarch").eased
noise = sibling("borealosaur").noise

COAT, COAT2, COATD = "#40312A", "#51402F", "#2C211C"                      # the body's dark brown
PAW, BELLY, NOSE = "#66503D", "#644C39", "#4A3631"
CLOAK = ("#2F231A", "#56412F", "#6B533D")                                  # a furrow, the fur, a lit lock
BEARD, BEARDL, BEARDD, GREY = "#573F2C", "#6F563F", "#33261C", "#8F8C88"
IRON, STEEL, BAND = ("#1E2024", "#3B3D3F", "#6C6F71"), ("#232527", "#47494B", "#7F8385"), ("#17181A", "#303234", "#606467")
SILVER = ("#3F4347", "#7D8286", "#BABFC3")
CLAW, HORN, INK, WHITE = ("#8D7E5E", "#D9CCA9", "#F1E8CF"), ("#33291F", "#5E5247", "#8D8071"), "#17110E", "#F6F3E8"
H, HR = np.array([0.0, -0.098, 0.612]), np.array([0.077, 0.078, 0.08])     # the head under the helm


def lit(b, name, shape, tones, bone, mirror=False, surface="metal", worn=0.0):
    V, F = outward(shape); C = ex.lit(V, F, tones)
    if worn:
        C = C * (1 + worn * noise(V, 1.3, 2.0))[:, None]
    b.add(name, (V, F), None, bone, tint=np.clip(C, 0, 1), fuse=False, mirror=mirror, surface=surface)


def stud(b, name, p, n, r, tones, bone, mirror=False):
    lit(b, name, lathe(p, n, [(0, -r * 0.4), (r, -r * 0.4), (r * 0.94, r * 0.25), (r * 0.6, r * 0.68), (0, r * 0.85)], seg=10), tones, bone, mirror)


# ==== the body ===============================================================================================================
def add_trunk(b):
    b.add("belly", ell((0, -0.004, 0.295), (0.14, 0.13, 0.142)), COAT, "body")
    b.add("chest", ell((0, 0.006, 0.43), (0.162, 0.122, 0.118)), COAT, "body")
    b.add("hump", ell((0, 0.05, 0.5), (0.13, 0.1, 0.1)), COAT, "body")


def add_belly(b, tree):
    at = ph.cast_on(tree, (0, -1, 0.05), (0, 0, 1), (0, -0.1, 0.3)); rs = np.random.RandomState(5); O = []
    P = np.array([(-0.03, 0.108), (0.03, 0.108), (0.078, 0.088), (0.1, 0.04), (0.1, -0.012), (0.074, -0.058), (0.036, -0.094), (0.0, -0.118), (-0.036, -0.094), (-0.074, -0.058), (-0.1, -0.012), (-0.1, 0.04), (-0.078, 0.088)])
    for i, (p, q) in enumerate(zip(P, np.roll(P, -1, 0))):                       # each side ends in a point of fur that lies down over the dark
        O.append(tuple(p)); m = (p + q) / 2; o = m / np.linalg.norm(m)
        if 2 <= i <= 10:
            O.append(tuple(p * 0.45 + q * 0.55 + o * 0.003 + np.array([0, -0.013 - 0.006 * rs.rand()])))
    V, F = cutout(at, O, 0.0035, 0.008, 0.02); z = V[:, 2]
    b.add("bib", (V, F), None, "body", tint=ramp(z, [(0.18, "#54402F"), (0.27, BELLY), (0.37, "#745A44"), (0.41, "#6B523E")]) * (1 + 0.07 * np.sin(V[:, 0] * 160 + 9 * np.sin(z * 40)))[:, None], fuse=False, surface="fur")


def add_legs(b):
    b.add("thigh", ell((0.096, 0.002, 0.185), (0.08, 0.092, 0.1)), COAT, "leg{s}", mirror=True)
    b.add("shin", tube([(0.112, -0.012, 0.13), (0.12, 0.004, 0.085), (0.12, 0.0, 0.05)], [0.064, 0.056, 0.05]), COAT, "leg{s}", mirror=True)
    b.add("foot", ell((0.124, -0.042, 0.034), (0.06, 0.08, 0.036), deform=lambda V: np.stack([V[:, 0], V[:, 1], np.maximum(V[:, 2], -0.93)], 1)), PAW, "leg{s}", mirror=True)
    for j, (x, y) in enumerate(((0.086, -0.108), (0.126, -0.122), (0.164, -0.104))):
        b.add(f"toe{j}", ell((x, y, 0.028), (0.025, 0.028, 0.0265)), PAW, "leg{s}", mirror=True)
        V, F = lick([(x, y - 0.012, 0.038), (x + (x - 0.125) * 0.12, y - 0.034, 0.03), (x + (x - 0.125) * 0.18, y - 0.051, 0.004)], [0.012, 0.0105, 0.0012], (1, 0, 0), 0.8); lit(b, f"toeclaw{j}", (V, F), CLAW, "leg{s}", True, "shell")
    b.paint(lambda P: inside(P[:, 2] - 0.066 - 0.012 * np.abs(np.sin(np.arctan2(P[:, 1] + 0.01, np.abs(P[:, 0]) - 0.12) * 4)), 0.003), PAW, on=["shin", "foot"])
    b.paint(lambda P: 0.7 * smoothstep(0.15, 0.09, P[:, 2]) * smoothstep(0.06, 0.08, P[:, 2]), COATD, on=["thigh", "shin"])


def add_tail(b):
    P = [(0.01, 0.12, 0.23), (0.04, 0.185, 0.165), (0.075, 0.225, 0.135), (0.115, 0.235, 0.15), (0.14, 0.225, 0.19)]
    b.add("tail", tube(P, [0.036, 0.036, 0.04, 0.036, 0.018]), COAT, "tail")
    for i, (p, d) in enumerate((((0.1, 0.25, 0.14), (0.5, 0.3, 0.55)), ((0.13, 0.22, 0.17), (0.35, -0.1, 0.9)), ((0.085, 0.24, 0.115), (0.7, 0.35, 0.1)), ((0.12, 0.245, 0.17), (0.1, 0.35, 0.8)))):
        p, d = np.array(p), unit(*d); V, F = lick([p - d * 0.02, p + d * 0.02, p + d * 0.045, p + d * 0.066], [0.024, 0.026, 0.017, 0.0015], (0.3, 0.8, 0.3), 0.6)
        b.add(f"brush{i}", (V, F), None, "tail", tint=ex.lit(V, F, (COATD, COAT, COAT2)), fuse=False, surface="fur")


# ==== the head =================================================================================================================
def add_skull(b):
    b.add("skull", ell(H, HR), "#563F2E", "head")
    b.add("nape", ell((0, -0.005, 0.625), (0.1, 0.085, 0.055)), CLOAK[1], "body")
    b.add("neck", tube([(0, -0.06, 0.575), (0, -0.02, 0.52), (0, 0.01, 0.46)], [0.07, 0.09, 0.11]), COAT, "body")
    b.add("muzzle", ell(H + (0, -0.068, -0.042), (0.044, 0.04, 0.029)), "#6E5239", "head")
    b.add("jowl", ell(H + (0.034, -0.05, -0.052), (0.034, 0.036, 0.027)), "#6E5239", "head", mirror=True)
    b.add("chin", ell(H + (0, -0.05, -0.076), (0.034, 0.034, 0.022)), BEARD, "head")
    b.paint(lambda P: inside(np.hypot((np.abs(P[:, 0]) - 0.036) / 0.036, (P[:, 2] - H[2] - 0.0) / 0.026) - 1, 0.12) * (P[:, 1] < -0.12), "#2E211A", on=["skull"])


def helm_at(a, t, l=0.0):
    """The helm's dome: a degrees round from the front toward +X, t from its rim (0) to its crown (1)."""
    a, t = np.broadcast_arrays(np.radians(np.asarray(a, float)), np.asarray(t, float)); q = t * math.pi / 2; r = np.cos(q) ** 0.86
    x, y, z = 0.0875 * r, 0.092 * r, 0.088 * np.sin(q); c = np.stack([x * np.sin(a), -y * np.cos(a), z], -1); n = np.stack([np.sin(a) * np.cos(q) / 0.0875, -np.cos(a) * np.cos(q) / 0.092, np.sin(q) / 0.088], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True); P = c + n * np.asarray(l)[..., None]; tilt = math.radians(5)                 # its brow a little lifted for the camera
    return np.array([0, H[1] + 0.003, H[2] + 0.036]) + P @ np.array([[1, 0, 0], [0, math.cos(tilt), math.sin(tilt)], [0, -math.sin(tilt), math.cos(tilt)]])


def add_helm(b):
    A = np.linspace(0, 360, 49)[:-1]; T = np.linspace(0, 1, 12)[:-1]; m = len(A); at = helm_at
    G = np.stack([at(A, np.full(m, t), np.zeros(m)) for t in T]); V = np.vstack([G.reshape(-1, 3), at(0, 1.0)[None], at(0, 0.0)[None] * [0, 0, 1] + [0, H[1], -0.004]])
    F = [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for i in range(len(T) - 1) for j in range(m)]; k = len(T) * m
    F += [[k - m + j, k - m + (j + 1) % m, k] for j in range(m)] + [[(j + 1) % m, j, k + 1] for j in range(m)]
    lit(b, "helm", (V, F), IRON, "head", worn=0.16)
    def strip(name, a0, t0, a1, t1, w, l, tones):                                     # a strap over the dome, along it
        n = 17; q = np.linspace(0, 1, n); C = at(a0 + (a1 - a0) * q, t0 + (t1 - t0) * q, np.zeros(n)); return C
    # the ridge from brow to nape and the two straps from horn to crown, one band each
    for nm, a, w in (("ridge", 0, 0.0135), ("cross", 90, 0.0105)):
        t = np.linspace(0, 1, 13); P = np.vstack([at(a, t, 0.0), at(a + 180, t[::-1][1:], 0.0)]); Q = np.vstack([at(a, t, 0.007), at(a + 180, t[::-1][1:], 0.007)]) if nm == "ridge" else np.vstack([at(a, t, 0.0045), at(a + 180, t[::-1][1:], 0.0045)])
        s = np.array([1.0, 0, 0]) if nm == "ridge" else np.array([0, 1.0, 0]); R = np.stack([P - s * w * 1.05, Q - s * w, Q + (Q - P) * 0.25, Q + s * w, P + s * w * 1.05], 1); lit(b, nm, ex.solid(R), BAND, "head")
    for i, t in enumerate((0.3, 0.52, 0.74, 0.95)):
        stud(b, f"ridgestud{i}", at(0, t, 0.0085), at(0, t, 1.0) - at(0, t, 0.0), 0.0062, STEEL, "head")
    n = 64; a = np.linspace(0, 360, n + 1)[:-1]; X = [(-0.12, -0.002), (-0.12, 0.0075), (-0.08, 0.0095), (0.14, 0.0095), (0.18, 0.0075), (0.18, -0.002)]; k = len(X)      # the brow's band
    def low(a, t, l):
        return at(a, np.maximum(t, 0), l) - np.array([0, 0, 1.0]) * (np.maximum(-t, 0) * 0.088 * 1.35)[..., None]
    V = np.stack([low(a, np.full(n, t), np.full(n, l)) for t, l in X], 1).reshape(-1, 3); F = [[i * k + j, i * k + (j + 1) % k, (i + 1) % n * k + (j + 1) % k, (i + 1) % n * k + j] for i in range(n) for j in range(k)]
    lit(b, "browband", (V, F), BAND, "head", worn=0.1)
    for i, q in enumerate((24, 46, 68, 114, 140, 166)):
        p = low(np.array([q]), np.array([0.03]), np.array([0.0095]))[0]; stud(b, f"bandstud{i}", p, p - low(np.array([q]), np.array([0.03]), np.array([0.0]))[0], 0.0062, STEEL, "head", mirror=True)


def add_mask(b, tree):
    """The nose-guard and the spectacles under the band."""
    at = ph.cast_on(tree, (0, -1, 0.02), (0, 0, 1), (0, -0.17, H[2]))
    z0 = 0.036
    lit(b, "noseguard", cutout(at, [(-0.0125, z0), (0.0125, z0), (0.0112, -0.014), (0, -0.027), (-0.0112, -0.014)], 0.0065, 0.016, 0.012), BAND, "head")
    lit(b, "noseplate", cutout(at, [(-0.0078, z0 - 0.002), (0.0078, z0 - 0.002), (0.0068, -0.0115), (0, -0.0195), (-0.0068, -0.0115)], 0.0092, 0.006, 0.012), STEEL, "head"); p = at([0.0], [0.02], 0.0097)[0]; stud(b, "nosestud", p, (0, -1, 0.1), 0.0056, STEEL, "head")
    for s, nm in ((1, "R"), (-1, "L")):
        n = unit(0.62 * s, -1, 0.0); c = ph.cast_on(tree, n, (0, 0, 1), H + np.array([0.036 * s, -0.05, 0]))
        O = [(0.05, 0.034), (0.048, -0.004), (0.02, -0.04), (-0.022, -0.029), (-0.03, -0.0165), (-0.006, -0.0195), (0.014, -0.0265), (0.034, -0.001), (0.036, 0.034)]
        lit(b, "specs" + nm, cutout(c, [(u * s, v) for u, v in O], 0.0085, 0.012, 0.012), IRON, "head", worn=0.1)


def add_horns(b):
    P = [(0.07, -0.094, 0.66), (0.105, -0.092, 0.668), (0.137, -0.088, 0.686), (0.151, -0.084, 0.72), (0.142, -0.082, 0.752), (0.128, -0.082, 0.772)]
    ridged(b, "horn", P, [0.03, 0.0285, 0.0255, 0.0195, 0.0115, 0.002], 7, HORN, ("#33291F", "#4A3F35", "#5E5247"), "head", seed=3, n=56, m=13, deep=0.09, mirror=True)
    d = unit(*(np.array(P[1]) - P[0])); lit(b, "cuff", lathe(np.array(P[0]) + d * 0.006, d, [(0, 0), (0.0355, 0), (0.0365, 0.005), (0.034, 0.015), (0.032, 0.0165), (0, 0.0165)], seg=22), BAND, "head", True)


HAIR = [(0, BEARDD), (0.2, BEARD), (0.6, "#614934"), (1, BEARDL)]
DARKHAIR = [(0, BEARDD), (0.35, "#523B28"), (1, BEARD)]


def plait(b, name, P, r, tail, turns=None, face=(0, -1, 0.1)):
    """A true plait of three strands along P, r half its breadth, and the tuft it ends in; grey hairs drawn through it."""
    L = spline(P, n=60); T, X, Y = frames(L, face=face); t = np.linspace(0, 1, 60); ln = np.linalg.norm(np.diff(L, axis=0), axis=1).sum(); n = turns or ln / (r * 3.6)
    for i in range(3):
        f = 2 * math.pi * (n * t + i / 3); Q = L + X * (r * 0.56 * np.sin(f))[:, None] + Y * (r * 0.36 * np.sin(2 * f))[:, None]
        Tq = np.gradient(Q, axis=0); Tq /= np.linalg.norm(Tq, axis=1, keepdims=True); N = Y - Tq * (Y * Tq).sum(1, keepdims=True); N /= np.linalg.norm(N, axis=1, keepdims=True); S_ = np.cross(Tq, N); a = np.linspace(0, 2 * math.pi, 12, endpoint=False)
        V, F = ex.solid(Q[:, None] + S_[:, None] * (np.cos(a) * r * 0.5)[None, :, None] + N[:, None] * (np.sin(a) * r * 0.42)[None, :, None]); C = ex.lit(V, F, (BEARDD, BEARD, BEARDL))
        q = np.append(np.tile(np.cos(a), 60), [0, 0]); z = np.append(np.tile(np.sin(a), 60), [0, 0]); C = C * (0.62 + 0.42 * smoothstep(1.0, 0.45, np.abs(q)))[:, None]; g = 0.6 * (np.abs(q - 0.3 + 0.2 * i) < 0.2)[:, None]
        b.add(f"{name}{i}", (V, F), None, "head", tint=np.clip(C * (1 - g) + srgb(GREY) * g, 0, 1), fuse=False, surface="hair")
    e, d = L[-1], T[-1]
    for i, (x, l) in enumerate(((-0.45, 0.8), (0.45, 0.85), (0.0, 1.0))):
        q = e + d * r * 0.7; w = r * (1.05 if i == 2 else 0.8); tress(b, f"{name}tuft{i}", [q, q + d * r * tail * 0.4 * l + X[-1] * r * x * 0.9, q + d * r * tail * 0.75 * l + X[-1] * r * x * 0.9, q + d * r * tail * l + X[-1] * r * x * 0.3], [w * 0.6, w, w * 0.75, 0], [r * 0.4, r * 0.62, r * 0.45, 0], "head", stops=HAIR, ridges=3, face=face, n=11, m=12, seed=i)


def add_beard(b):
    c = H
    # the cheeks' fur from the helm's temples down over the shoulders, the moustache over it, the beard's root under the mouth
    for i, (x, y, z, dx, dy, dz, L, w) in enumerate(((0.078, -0.022, -0.014, 0.034, -0.012, -0.07, 0.098, 0.05), (0.07, -0.042, -0.03, 0.018, -0.016, -0.09, 0.115, 0.05), (0.058, -0.06, -0.03, 0.01, -0.012, -0.095, 0.11, 0.046), (0.076, -0.006, -0.004, 0.05, 0.01, -0.06, 0.1, 0.052), (0.044, -0.066, -0.05, 0.006, -0.014, -0.08, 0.085, 0.036))):
        p = c + np.array([x, y, z]); d = unit(dx, dy, dz)
        tress(b, f"cheek{i}", [p, p + d * L * 0.35 + (0.008, -0.004, 0), p + d * L * 0.7 + (0.006, -0.004, 0), p + d * L + (0.012, 0, 0)], [w * 0.42, w * 0.5, w * 0.36, 0], [0.017, 0.017, 0.012, 0], "head", stops=HAIR if i % 2 == 0 else DARKHAIR, ridges=4, face=(0.55, -0.8, 0.1), n=16, m=18, seed=i, mirror=True)
    for i, (P, w) in enumerate((([(0.006, -0.108, -0.04), (0.028, -0.104, -0.05), (0.05, -0.09, -0.068), (0.062, -0.078, -0.096)], 0.017), ([(0.004, -0.104, -0.049), (0.02, -0.1, -0.062), (0.034, -0.092, -0.08), (0.04, -0.086, -0.1)], 0.013))):
        tress(b, f"moustache{i}", [c + np.array(p) for p in P], [w * 0.6, w, w * 0.85, 0], [0.012, 0.0135, 0.01, 0], "head", stops=[(0, "#654B35"), (0.5, "#735941"), (1, BEARDL)], ridges=3, face=(0.25, -1, 0.15), n=14, m=14, seed=i + 2, mirror=True)
    b.add("nose", outward(ell(c + (0, -0.106, -0.0325), (0.0165, 0.011, 0.0105), deform=lambda V: V * np.stack([1 + 0.35 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1), sub=3)), NOSE, "head", fuse=False, surface="skin")
    b.add("frown", outward(tube([c + (-0.021, -0.0885, -0.0745), c + (-0.01, -0.095, -0.067), c + (0, -0.0965, -0.0655), c + (0.01, -0.095, -0.067), c + (0.021, -0.0885, -0.0745)], [0.002, 0.0034, 0.0036, 0.0034, 0.002], seg=7, per=3)), INK, "head", fuse=False)
    # the three braids: a broad one from the chin, a slim one from each cheek, bound in silver
    tress(b, "root", [c + (0, -0.07, -0.074), c + (0, -0.09, -0.098), c + (0, -0.096, -0.13), c + (0, -0.094, -0.158)], [0.026, 0.033, 0.03, 0.02], [0.018, 0.024, 0.024, 0.018], "head", stops=HAIR, ridges=5, n=16, m=24, seed=4)
    for nm, P, r, tw in (("mid", [(0, -0.194, 0.492), (0, -0.201, 0.43), (0, -0.197, 0.374), (0, -0.19, 0.345)], 0.03, 2.9), ("sideR", [(0.06, -0.163, 0.535), (0.066, -0.17, 0.48), (0.067, -0.164, 0.425), (0.065, -0.158, 0.405)], 0.0185, 3.1), ("sideL", [(-0.06, -0.163, 0.535), (-0.066, -0.17, 0.48), (-0.067, -0.164, 0.425), (-0.065, -0.158, 0.405)], 0.0185, 3.1)):
        plait(b, "braid" + nm, P, r, tw)
        e, d = np.array(P[-1]), unit(*(np.array(P[-1]) - P[-2])); R = r * 0.82
        lit(b, "ring" + nm, lathe(e - d * r * 0.5, d, [(0, 0), (R, 0), (R * 1.12, r * 0.12), (R * 1.12, r * 0.28), (R * 0.95, r * 0.36), (R * 0.95, r * 0.95), (R * 1.12, r * 1.03), (R * 1.12, r * 1.19), (R, r * 1.31), (0, r * 1.31)], seg=20), SILVER, "head")


# ==== the cloak ================================================================================================================
CZ = [0.05, 0.12, 0.2, 0.3, 0.4, 0.48, 0.55, 0.605, 0.64, 0.665]
CX = [0.186, 0.202, 0.216, 0.231, 0.244, 0.243, 0.225, 0.182, 0.13, 0.07]
CY = [0.172, 0.175, 0.175, 0.175, 0.175, 0.172, 0.16, 0.135, 0.1, 0.055]


def cloak(u, s):
    """The cloak's own surface: u from its edge on +X round the back to the other, s its fall from the nape (0) to the ground (1)."""
    a = np.radians(40 + 280 * np.asarray(u, float)); z = 0.665 - 0.615 * np.asarray(s, float); rx, ry = np.interp(z, CZ, CX), np.interp(z, CZ, CY)
    q = 1 / np.sqrt((np.sin(a) / rx) ** 2 + (np.cos(a) / ry) ** 2); y0 = 0.034 - 0.05 * smoothstep(0.5, 0.66, z)
    return np.stack([q * np.sin(a), y0 - q * np.cos(a), z], -1)


def hem(u):
    """How far down it falls, by place: short over the arms, long behind."""
    d = np.abs(np.asarray(u, float) - 0.5) * 280; return np.interp(d, [0, 40, 64, 86, 110, 140], [0.955, 0.93, 0.8, 0.6, 0.46, 0.31])


def add_cloak(b):
    n, m = 49, 16; U, T = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing="ij"); Q = cloak(U, 0.02 + (hem(U) * 0.9 - 0.02) * T); c = np.array([0, 0.03, 0]); I = Q - (Q - c) * [0.07, 0.07, 0]
    V = np.vstack([Q.reshape(-1, 3), I.reshape(-1, 3)]); g = lambda i, j: i * m + j; k = n * m; F = []
    for i in range(n - 1):
        for j in range(m - 1):
            F += [[g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1)], [k + g(i, j + 1), k + g(i + 1, j + 1), k + g(i + 1, j), k + g(i, j)]]
        F += [[g(i, m - 1), g(i + 1, m - 1), k + g(i + 1, m - 1), k + g(i, m - 1)], [g(i + 1, 0), g(i, 0), k + g(i, 0), k + g(i + 1, 0)]]
    for j in range(m - 1):
        F += [[g(0, j), g(0, j + 1), k + g(0, j + 1), k + g(0, j)], [g(n - 1, j + 1), g(n - 1, j), k + g(n - 1, j), k + g(n - 1, j + 1)]]
    b.add("lining", outward((V, F)), CLOAK[0], "body", fuse=False, surface="fur")
    row = lambda f: (lambda u: np.maximum(hem(u) * f, 0.05))
    for i, (t0, t1, teeth, deep, rise) in enumerate(((0.66, 1.0, 12, 0.36, 0.004), (0.46, 0.8, 11, 0.38, 0.014), (0.28, 0.61, 11, 0.38, 0.018), (0.12, 0.43, 10, 0.4, 0.02), (0.0, 0.26, 9, 0.4, 0.018))):
        tier(b, f"fall{i}", cloak, teeth, row(t0), row(t1), "body", CLOAK, deep=deep, bump=0.013, thick=0.02, rise=rise, per=7, nv=8, seed=11 + 7 * i, jitter=0.38, sway=0.55, tilt=-1, mix=0.4)
    # locks that break its outline on the shoulders and round the nape
    rs = np.random.RandomState(9); COATS = [[(0, CLOAK[0]), (0.3, CLOAK[1]), (1, "#644D38")], [(0, CLOAK[1]), (0.5, "#64503B"), (1, CLOAK[2])]]
    for i, (u, s, L, w) in enumerate(((0.07, 0.17, 0.12, 0.055), (0.16, 0.14, 0.12, 0.055), (0.25, 0.16, 0.12, 0.055), (0.36, 0.11, 0.12, 0.056), (0.5, 0.09, 0.12, 0.056), (0.64, 0.11, 0.12, 0.056), (0.75, 0.16, 0.12, 0.055), (0.84, 0.14, 0.12, 0.055), (0.93, 0.17, 0.12, 0.055),
                                      (0.1, 0.3, 0.12, 0.052), (0.2, 0.34, 0.13, 0.054), (0.8, 0.34, 0.13, 0.054), (0.9, 0.3, 0.12, 0.052), (0.0, 0.2, 0.12, 0.05), (1.0, 0.2, 0.12, 0.05), (0.4, 0.34, 0.15, 0.06), (0.58, 0.42, 0.15, 0.06), (0.47, 0.62, 0.15, 0.058), (0.33, 0.58, 0.14, 0.056), (0.67, 0.64, 0.14, 0.056), (0.3, 0.24, 0.13, 0.055), (0.7, 0.24, 0.13, 0.055))):
        k = L / 0.615; P = np.array([cloak(np.array(u + 0.02 * math.sin(i * 2) * t), np.array(s + k * t)) for t in (0, 0.35, 0.7, 1.0)]); o = unit(P[1][0], P[1][1] - 0.03, 0.25)
        P = P + o * np.array([0.0, 0.026, 0.034, 0.044])[:, None]; tress(b, f"lock{i}", P, [w * 0.35, w * 0.5, w * 0.36, 0], [0.012, 0.015, 0.011, 0], "body", stops=COATS[i % 2], ridges=4, face=o, n=12, m=14, seed=i * 1.3)


# ==== the arms and the shield ====================================================================================================
def shield(b, name, c, n, R, bone, dome=0.16):
    """A round iron shield: a bowed face, a rolled rim with rivets, a ring and a boss, the grain of the hammer on it."""
    n = unit(*n); c = np.array(c, float); x, y = axes(n); q = np.linspace(0, 1, 8)
    lit(b, name, lathe(c, n, [(0, -0.012), (R * 0.96, -0.026)] + [(R * 0.96 * (1 - t), -0.004 + R * dome * (1 - (1 - t) ** 2) * 0.55) for t in q[:-1]] + [(0, -0.004 + R * dome * 0.55)], seg=36), STEEL, bone, worn=0.2)
    lit(b, name + "rim", lathe(c, n, [(R * 0.84, 0.0), (R * 0.85, 0.012), (R * 0.93, 0.0135), (R * 1.0, 0.007), (R * 1.02, -0.008), (R * 0.99, -0.026), (R * 0.84, -0.022), (R * 0.84, 0.0)], seg=36), BAND, bone)
    h = R * dome * 0.55; lit(b, name + "ring", lathe(c, n, [(R * 0.2, h - 0.006), (R * 0.22, h + 0.006), (R * 0.34, h + 0.0045), (R * 0.37, h - 0.001), (R * 0.36, h - 0.01), (R * 0.2, h - 0.01), (R * 0.2, h - 0.006)], seg=32), BAND, bone)
    lit(b, name + "boss", lathe(c, n, [(0, h - 0.01), (R * 0.215, h - 0.006), (R * 0.205, h + R * 0.06), (R * 0.15, h + R * 0.13), (R * 0.07, h + R * 0.165), (0, h + R * 0.17)], seg=24), STEEL, bone)
    for i in range(12):
        a = 2 * math.pi * (i + 0.5) / 12; stud(b, f"{name}stud{i}", c + (x * math.cos(a) + y * math.sin(a)) * R * 0.925 + n * 0.0125, n, 0.0066, STEEL, bone)
    for i in range(6):
        a = 2 * math.pi * i / 6; stud(b, f"{name}pin{i}", c + (x * math.cos(a) + y * math.sin(a)) * R * 0.285 + n * (h + 0.005), n, 0.0045, STEEL, bone)
    face = lambda u, v, l: np.array([c + x * a + y * e + n * (-0.004 + h * (1 - (a * a + e * e) / (R * 0.96) ** 2) + g) for a, e, g in zip(np.ravel(u), np.ravel(v), np.ravel(l))])
    br = sibling("lelenui").brush
    for i, L in enumerate(([(-0.5, 0.45), (-0.36, 0.3), (-0.3, 0.12)], [(0.35, 0.6), (0.42, 0.42), (0.6, 0.3)], [(0.45, -0.25), (0.6, -0.42), (0.62, -0.52)], [(-0.2, -0.45), (-0.34, -0.6)], [(-0.62, -0.1), (-0.5, -0.24), (-0.52, -0.36)])):
        b.add(f"{name}dent{i}", cutout(face, br([(u * R, v * R) for u, v in L], 0.0036, 9), 0.0012, 0.004, 0.03), BAND[0], bone, fuse=False, surface="metal")


ARM = {1: [(0.175, 0.0, 0.468), (0.222, -0.022, 0.392), (0.235, -0.052, 0.318), (0.227, -0.095, 0.262)], -1: [(-0.175, 0.0, 0.468), (-0.226, -0.018, 0.392), (-0.248, -0.045, 0.312), (-0.247, -0.09, 0.248)]}
PAWS = {1: (0.221, -0.122, 0.228), -1: (-0.247, -0.112, 0.208)}


def add_nape(b):
    for i, a in enumerate((-64, -34, -8, 18, 44, 70)):                      # the fur that comes out from under the helm over the cloak's collar
        q = math.radians(a); o = unit(math.sin(q), math.cos(q), 0.35); p = np.array([0.08 * math.sin(q), 0.0 + 0.068 * math.cos(q), 0.655]); d = np.array([math.sin(q), math.cos(q), 0]); L = 0.125 + 0.02 * math.sin(i * 2.4)
        tress(b, f"nape{i}", [p - (0, 0, -0.012), p + d * L * 0.36 + (0, 0, -0.004), p + d * L * 0.7 + (0, 0, -0.03), p + d * L * 0.92 + (0.006, 0, -0.07)], [0.028, 0.037, 0.028, 0], [0.012, 0.015, 0.012, 0], "body", stops=[(0, CLOAK[1]), (0.5, "#634C38"), (1, CLOAK[2])], ridges=4, face=o, n=12, m=14, seed=i * 1.9)


def add_arms(b):
    for s, nm in ((1, "R"), (-1, "L")):
        A, p, bone = ARM[s], np.array(PAWS[s]), "arm" + nm
        b.add("arm" + nm, tube(A, [0.074, 0.072, 0.067, 0.057], seg=20), COAT, bone)
        b.add("palm" + nm, ell(p, (0.055, 0.052, 0.047)), PAW, bone)
        for j, (dx, dy, dz) in enumerate(((0.034, -0.016, -0.012), (0.012, -0.034, -0.016), (-0.014, -0.034, -0.014))):               # fingers curled over, a claw to each
            k = p + np.array([dx * s, dy, dz]); f = k + np.array([0.006 * s * (1 - j), -0.012, -0.02]); b.add(f"finger{nm}{j}", tube([p + (k - p) * 0.4, k, f], [0.022, 0.0215, 0.018], seg=12), PAW, bone)
            V, F = lick([f + (0, -0.004, 0.0), f + (0.002 * s * (1 - j), -0.015, -0.02), f + (-0.004 * s, -0.012, -0.05)], [0.0135, 0.0118, 0.0012], (1, 0, 0), 0.8); lit(b, f"claw{nm}{j}", (V, F), CLAW, bone, surface="shell")
        k = p + np.array([-0.04 * s, -0.012, 0.008]); f = k + np.array([-0.012 * s, -0.018, -0.012]); b.add("thumb" + nm, tube([p, k, f], [0.024, 0.02, 0.017], seg=12), PAW, bone)
        V, F = lick([f, f + (-0.006 * s, -0.018, -0.014), f + (0.002 * s, -0.022, -0.04)], [0.0125, 0.011, 0.0012], (1, 0, 0), 0.8); lit(b, "thumbclaw" + nm, (V, F), CLAW, bone, surface="shell")
        w, d = np.array(A[-1]), unit(*(np.array(A[-1]) - A[-2])); x, y = axes(d)
        b.paint(lambda P, w=w, d=d, x=x, y=y, s=s: inside((w - P) @ d - 0.0 - 0.014 * np.abs(np.sin(3.5 * np.arctan2((P - w) @ x, (P - w) @ y))), 0.003) * (P[:, 0] * s > 0.1), PAW, on=["arm" + nm])
        b.paint(lambda P, w=w, d=d, s=s: 0.65 * inside(np.abs((w - P) @ d - 0.028) - 0.012, 0.012) * (P[:, 0] * s > 0.1), COATD, on=["arm" + nm])
    n = unit(0.86, -0.5, 0.06); c = np.array(ARM[1][2]) + (0.0, -0.022, -0.02) + n * 0.074; shield(b, "shield", c, n, 0.123, "armR")
    lit(b, "strap", torus(np.array(ARM[1][2]) + (0, -0.012, -0.018), unit(*(np.array(ARM[1][3]) - ARM[1][2])), 0.059, 0.008, seg=24, rseg=8), BAND, "armR")


def loose_weights(ob, parts, fused, pick, w, a="head", c="body"):
    """Gives the loose pieces whose names pick takes a share w(place) of bone a and the rest of bone c: parts the names and
    sizes of the loose pieces in their order, fused how many points the fused body has before them."""
    A, B, at = ob.vertex_groups[a], ob.vertex_groups[c], fused
    for name, n in parts:
        if pick(name):
            for i in range(at, at + n):
                q = float(np.clip(w(ob.data.vertices[i].co), 0, 1)); A.add([i], q, "REPLACE"); B.add([i], 1 - q, "REPLACE")
        at += n


def jarlkatt(src, dst):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_trunk(b); trunk = b.skin(0.009, 4); add_skull(b); face = b.skin(0.0066, 4)
    add_legs(b); add_tail(b); add_belly(b, trunk); add_helm(b); add_mask(b, face); add_horns(b); add_beard(b); add_cloak(b); add_nape(b)
    grown = b.grow((0, -0.06, 0.555), 1.13, keep=("braid", "ring", "root"))
    loose = [(p["name"], len(p["V"])) for p in k.parts if not p["fuse"]]
    ob = b.build(voxel=0.0092, smooth=4, band=0.006, wband=0.04)
    P, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F)
    loose_weights(ob, loose, len(P), lambda n: n.startswith(("braid", "ring")), lambda q: (q[2] - 0.38) / 0.15)                   # the braids hang from his chin and lie on his belly
    n = unit(0.42, -1, 0.02); q = tree.ray_cast(tuple(grown(H + np.array([0.0365, 0, 0.004])) + n * 0.3), tuple(-n))
    ex.eyes_of(b, tree, tuple(q[0]), tuple(n), (0.0245, 0.0165), [(-1.0, -0.42), (-0.45, -0.95), (0.25, -0.95), (0.85, -0.35), (1.0, 0.55), (0.4, 0.78), (-0.4, 0.42)], [(None, lambda u, v: ramp(v, [(-1, "#D8D2BC"), (0.0, WHITE), (1, "#FFFFFF")]), None)], INK, brow=(0.05, 0.5), line=0.3, fine=0.008, rim=1.28, shut="#C9B498")
    add_arms(b); arms = b.build(name="arms", voxel=0.009, smooth=4, band=0.006, wband=0.03)
    for bone in ("armL", "armR"):
        eased(arms, bone, "body", 0.6)
    for o in [ob] + [q for q in bpy.data.objects if q.name.startswith("eyes.")]:                # his nod by seven tenths, or the helm hides his eyes
        eased(o, "head", "body", 0.7)
    k.export(dst)


if __name__ == "__main__":
    jarlkatt(*args())
