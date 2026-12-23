# Mariachactus (No. 2556 of our own, grown from Maractus) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mariachactus.py -- <the export's Mariachactus.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2556-Mariachactus.jpg): a tall column of ribbed cactus on four stout
# roots of legs, green going to bare brown below; a broad green sombrero wreathed in flowers, one more on its crown; a
# small glad face under the brim; down its front the neck of a guitar, frets and pale strings between two brown rails
# from which long pale thorns stand out; and two pairs of arms, each ending in a fist round a spined maraca, the upper
# pair raised, the lower held low. The skeleton has one pair of arms: the lower pair goes with the body.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
cutout = sibling("totemsight").cutout
sg = sibling("saguarox")
ribbed, cast = sg.ribbed, sg.cast
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
ease = sibling("aurelias").ease

GREEN, LIT, GROOVE, SHADE = "#758F4C", "#8CA85A", "#4C6638", "#5F7A42"
BROWN, BROWNDK, RAIL, FRET = "#B0744A", "#80502F", "#8E5534", "#7C4A2E"
HATIN, STRING, THORN, HANDLE = "#54683A", "#EADBB2", "#E8D8AE", "#D9BE8E"
INK, MAW, TONGUE, WHITE = "#3A1E18", "#5A211C", "#E58A78", "#FFFFFF"
MAGENTA, ORANGE, PINK, YELLOW, SALMON, BLUSH = "#C2479E", "#F0802C", "#E8537E", "#F6CB48", "#F2794E", "#F79A98"

ZS = [0.085, 0.12, 0.17, 0.24, 0.33, 0.42, 0.5, 0.57, 0.625]                  # the trunk's heights, and its half widths there
RS = [0.07, 0.104, 0.108, 0.098, 0.088, 0.081, 0.077, 0.074, 0.066]
DEEP, NECK = 0.94, 0.485
HATC, TILT = np.array([0.0, 0.0, 0.62]), (-9.0, 4.5)                             # the hat's middle; its front lifted, its +X side down


class Thorns(sg.Thorns):
    def at(self, p, d, bone, L=0.024, r=0.0056):
        n = len(self.b.k.parts); super().at(p, d, bone, L, r)
        for q in self.b.k.parts[n:]:
            q["color"] = srgb(THORN)


def width(z):
    R = spline(np.stack([ZS, RS, np.zeros(len(ZS))], 1), per=8); return np.interp(z, R[:, 0], R[:, 1])


def flat(a, z):
    """How much of its ribs the trunk keeps: next to none on the face and the guitar's neck."""
    front = smoothstep(0.55, 0.95, np.abs(a)); return front


def add_trunk(b):
    k = b.k; n, seg, m = 14, 126, 40
    a = np.linspace(-math.pi, math.pi, seg, endpoint=False); h = np.abs(np.cos(n * a / 2)) ** 0.8
    z = np.linspace(ZS[0], ZS[-1], m); r = width(z)
    V = np.array([(math.sin(t) * q * (1 - 0.075 * (1 - g) * flat(t, e)), -math.cos(t) * q * DEEP * (1 - 0.075 * (1 - g) * flat(t, e)), e) for e, q in zip(z, r) for t, g in zip(a, h)])
    for nm, bone, lo, hi in (("trunk", "body", 0, NECK + 0.02), ("neck", "head", NECK - 0.02, 9)):
        w = [i for i in range(m) if lo < z[i] < hi]; i0, i1 = w[0], w[-1]; mm = i1 - i0 + 1
        F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(mm - 1) for j in range(seg)] + [list(range(seg))[::-1], [(mm - 1) * seg + j for j in range(seg)]]
        k.add(nm, outward((V[i0 * seg:(i1 + 1) * seg], F)), GREEN, bone)
    # four roots of legs
    for i, (az, bone, L) in enumerate(((38, "legR", 0.128), (-42, "legL", 0.128), (140, "legR", 0.122), (-140, "legL", 0.122))):
        o = np.array([math.sin(math.radians(az)), -math.cos(math.radians(az)), 0]); up = np.array([0, 0, 1.0])
        b.add(f"leg{i}", tube([o * 0.045 + up * 0.145, o * 0.085 + up * 0.1, o * 0.106 + up * 0.056], [0.056, 0.052, 0.046]), BROWN, bone)
        b.add(f"foot{i}", tube([o * 0.095 + up * 0.052, o * 0.122 + up * 0.034, o * (L + 0.025) + up * 0.021], [0.046, 0.033, 0.019]), BROWN, bone)


def painted(k):
    trunk = ["trunk", "neck", "leg", "foot"]
    def gully(P):
        a = np.arctan2(P[:, 0], -P[:, 1] / DEEP); return np.abs(np.cos(7 * a)) + 2 * (1 - flat(a, 0))
    k.paint(lambda P: 0.75 * smoothstep(0.8, 1.0, np.minimum(gully(P), 1)) * inside(0.1 - P[:, 2], 0.02), LIT, on=trunk[:2])
    k.paint(lambda P: 0.95 * (1 - smoothstep(0.14, 0.42, gully(P))) * inside(0.1 - P[:, 2], 0.02), GROOVE, on=trunk[:2])
    # the brown that climbs from the roots, higher at the flanks and behind, its edge in tongues
    def bare(P):
        a = np.arctan2(P[:, 0], -P[:, 1]); q = 0.5 + 0.5 * np.sin(3 * a + 0.6)
        e = 0.165 + 0.05 * smoothstep(0.5, 1.3, np.abs(a)) + 0.035 * q * np.sin(7 * a + 1.2) + 0.02 * np.sin(13 * a)
        return inside(P[:, 2] - e, 0.0035)
    k.paint(bare, BROWN, on=trunk)
    k.paint(lambda P: 0.7 * bare(P) * (1 - smoothstep(0.14, 0.42, gully(P))) * inside(0.115 - P[:, 2], 0.02), BROWNDK, on=trunk[:2])
    # a green patch on each knee
    for az in (38, -42, 140, -140):
        o = np.array([math.sin(math.radians(az)), -math.cos(math.radians(az))]); s = np.array([-o[1], o[0]])
        k.paint(lambda P, o=o, s=s: inside(np.hypot((P[:, :2] @ s) / 0.034, (P[:, 2] - 0.112) / 0.036) - 1 + 0.1 * np.sin(200 * P[:, 2]), 0.09) * (P[:, :2] @ o > 0.06), LIT, on=["leg", "foot", "trunk"])


def on_trunk(tree, u, v, lift):
    P = []
    for a, z, h in zip(np.ravel(u), np.ravel(v), np.ravel(lift)):
        q = a / 0.08; d = np.array([math.sin(q), -math.cos(q), 0.0]); p, _ = cast(tree, d * 0.5 + (0, 0, z), -d)
        P.append((p if p is not None else d * 0.08 + (0, 0, z)) + d * h)
    return np.array(P)


def add_guitar(b, tree, th):
    """The neck of a guitar down its front: two rails, frets, five strings on a bridge, and thorns out of the rails."""
    at = lambda u, v, l: on_trunk(tree, u, v, l)
    rail = lambda z: 0.05 + 0.012 * (0.47 - z) / 0.28
    for s in (1, -1):
        Z = np.linspace(0.478, 0.17, 12); w = 0.0068 + 0.0016 * np.sin(np.arange(12) * 2.1)
        O = [(s * rail(z) - q, z) for z, q in zip(Z, w)] + [(s * rail(z) + q, z) for z, q in zip(Z[::-1], w[::-1])]
        b.add(f"rail{s}", cutout(at, O, 0.0045, 0.011, 0.02), RAIL, "body", fuse=False)
        for i, z in enumerate(np.linspace(0.468, 0.185, 9)):
            p = at([s * rail(z)], [z], [0.003])[0]; q = s * rail(z) / 0.08
            th.at(p, (math.sin(q) + s * 0.75, -0.62, 0.12 * math.sin(i * 2)), "body", 0.047 - 0.006 * (i % 3 == 1), 0.0092)
    for i, z in enumerate(np.linspace(0.455, 0.232, 6)):
        w = rail(z) - 0.004
        b.add(f"fret{i}", cutout(at, [(-w, z - 0.0042), (w, z - 0.0042), (w, z + 0.0042), (-w, z + 0.0042)], 0.0052, 0.011, 0.02), FRET, "body", fuse=False)
    b.add("bridge", cutout(at, [(-0.036, 0.2), (0.036, 0.2), (0.031, 0.183), (0.016, 0.175), (-0.016, 0.175), (-0.031, 0.183)], 0.0085, 0.014, 0.02), "#5E3521", "body", fuse=False)
    for i in range(4):
        x = (i - 1.5) * 0.0165; L = at([x * 0.8, x * 0.9, x, x * 1.05, x * 1.05], [0.476, 0.4, 0.3, 0.215, 0.186], [0.007, 0.0105, 0.012, 0.0115, 0.0095])
        b.add(f"string{i}", outward(tube(L, [0.0027] * 5, seg=6, per=3)), STRING, "body", fuse=False)


# ==== the arms and the maracas ===============================================================================================
def coat(b, name, shape, H, bone, under=None):
    """A ribbed limb in its greens, bare brown along its underside."""
    V, F = shape; C = sg.tinted(H, top=GREEN, low=GROOVE, lit=LIT)
    if under is not None:
        t = under(V)[:, None]; C = C * (1 - t) + (srgb(BROWN) * (0.7 + 0.3 * smoothstep(0.3, 0.8, H))[:, None]) * t
    b.add(name, (V, F), None, bone, tint=C, fuse=False)


def add_maraca(b, th, tag, bone, fist, d, r):
    """A spined gourd of cactus on a short neck out of a fist, the end of its handle showing below."""
    f, d = np.array(fist, float), unit(*d); c = f + d * (0.036 + r * 1.12)
    (V, F), H, limb = ribbed([f + d * 0.012, f + d * 0.03, c - d * r * 0.62, c - d * r * 0.1, c + d * r * 0.42, c + d * r * 0.72], [0.014, 0.0155, r * 0.66, r * 0.98, r * 0.86, r * 0.6], 10, 0.075, 50, per=4)
    low = lambda P: inside((P - f) @ d - 0.05, 0.012) * 0.75
    coat(b, "gourd" + tag, (V, F), H, bone, low)
    x = unit(*np.cross(d, (0.2, 1, 0.1))); y = np.cross(d, x)
    for j, (e, m, ph) in enumerate(((-28, 5, 0.3), (12, 6, 0.0), (50, 4, 0.5), (88, 1, 0))):
        for i in range(m):
            q = 2 * math.pi * (i + ph) / m; n = (x * math.cos(q) + y * math.sin(q)) * math.cos(math.radians(e)) + d * math.sin(math.radians(e))
            th.at(c + n * r * 0.97, n, bone, 0.02, 0.006)
    b.add("grip" + tag, outward(tube([f - d * 0.018, f - d * 0.044, f - d * 0.06], [0.0125, 0.0135, 0.0095], seg=10, per=3)), HANDLE, bone, fuse=False, surface="shell")


def add_arms(b, th):
    for s, a in ((1, "R"), (-1, "L")):
        m = lambda L: [np.array(p) * (s, 1, 1) for p in L]
        # the upper pair: out, down and up again, the maraca shaken beside the brim
        P = m([(0.055, -0.004, 0.418), (0.11, -0.026, 0.378), (0.163, -0.05, 0.342), (0.21, -0.066, 0.362), (0.221, -0.074, 0.408)])
        (V, F), H, limb = ribbed(P, [0.034, 0.036, 0.0365, 0.036, 0.034], 8, 0.09, 48, face=(0, -1, 0))
        coat(b, "arm" + a, (V, F), H, "arm" + a, lambda Q: inside(Q[:, 2] - (0.334 + 0.14 * np.abs(np.abs(Q[:, 0]) - 0.165) + 0.004 * np.sin(90 * Q[:, 0])), 0.004) * 0.95)
        th.along(limb, ((0.3, 0), (0.42, 1), (0.42, 5), (0.55, 7), (0.62, 3), (0.7, 5), (0.8, 1), (0.85, 4), (0.9, 7), (0.5, 4), (0.75, 7)), "arm" + a, 8, 0.0, 0.019)
        f = np.array([0.2215 * s, -0.082, 0.42])
        b.add("fist" + a, ell(f, (0.034, 0.033, 0.032), sub=3), SHADE, "arm" + a, fuse=False)
        b.add("curl" + a, outward(tube([f + (-0.026 * s, -0.014, -0.012), f + (-0.012 * s, -0.031, 0.004), f + (0.014 * s, -0.03, 0.012), f + (0.029 * s, -0.012, 0.006)], [0.012, 0.0145, 0.0145, 0.01], seg=10, per=3)), GREEN, "arm" + a, fuse=False)
        add_maraca(b, th, "up" + a, "arm" + a, f, (0.14 * s, -0.06, 1) if s > 0 else (-0.05, -0.05, 1), 0.049)
        # the lower pair, held low and wide
        P = m([(0.065, -0.004, 0.302), (0.115, -0.03, 0.262), (0.158, -0.055, 0.214), (0.19, -0.07, 0.193)])
        (V, F), H, limb = ribbed(P, [0.031, 0.034, 0.033, 0.03], 8, 0.09, 48, face=(0, -1, 0))
        coat(b, "low" + a, (V, F), H, "body", lambda Q: inside(Q[:, 2] - (0.315 - 0.86 * (np.abs(Q[:, 0]) - 0.035) + 0.004 * np.sin(80 * Q[:, 0])), 0.004) * 0.95)
        th.along(limb, ((0.35, 0), (0.45, 1), (0.5, 6), (0.6, 7), (0.7, 1), (0.75, 4), (0.85, 0), (0.9, 6)), "body", 8, 0.0, 0.018)
        f = np.array([0.196 * s, -0.08, 0.192])
        b.add("lowfist" + a, ell(f, (0.032, 0.031, 0.029), sub=3), SHADE, "body", fuse=False)
        b.add("lowcurl" + a, outward(tube([f + (-0.02 * s, -0.018, 0.016), f + (0.0, -0.031, 0.004), f + (0.012 * s, -0.024, -0.017)], [0.012, 0.014, 0.0105], seg=10, per=3)), GREEN, "body", fuse=False)
        add_maraca(b, th, "low" + a, "body", f, (0.62 * s, -0.18, 0.76), 0.046)


# ==== the sombrero ===========================================================================================================
def hat_at(P):
    """A place on the hat, built level about its middle, set on the head: its front lifted, its +X side a little down."""
    a, c = (math.radians(t) for t in TILT); P = np.asarray(P, float); x, y, z = P[..., 0], P[..., 1], P[..., 2]
    y, z = y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)
    x, z = x * math.cos(c) + z * math.sin(c), z * math.cos(c) - x * math.sin(c)
    return np.stack([x, y, z], -1) + HATC


def bloom(b, name, c, n, r, col, heart, m=8, pale=None, layers=2):
    """A flower of the desert: rounds of pointed petals, darker at their feet, about a knob of stamens."""
    c, n = np.array(c, float), unit(*n); x = unit(*np.cross((0.1, 0.2, 1), n)); y = np.cross(n, x)
    V, F, C = [], [], []; dark, lit = srgb(col) * 0.72, srgb(pale or col) * (1.0 if pale else 1.12)
    for q in range(layers):
        L, up = r * (1.0 - 0.26 * q), 0.2 + 0.42 * q
        for i in range(m):
            t = 2 * math.pi * (i + 0.5 * q) / m; o = x * math.cos(t) + y * math.sin(t); s = np.cross(n, o); d = unit(*(o + n * up)); f = np.cross(s, d) * -1
            f = f if f @ n > 0 else -f; w = L * 3.7 / m; k = len(V)
            g = c + n * r * (0.05 + 0.06 * q)
            V += [g + d * L * 0.08, g + d * L * 0.64 + s * w * 0.6, g + d * L * 0.6 + f * L * (0.09 + 0.02 * (i % 2)), g + d * L * 0.64 - s * w * 0.6, g + d * L + f * L * 0.1, g + d * L * 0.6 - f * L * 0.07]
            C += [dark, srgb(col), lit, srgb(col), lit, dark]
            T = [[0, 1, 2], [0, 2, 3], [1, 4, 2], [2, 4, 3], [0, 5, 1], [0, 3, 5], [1, 5, 4], [3, 4, 5]]
            S = outward((np.array(V[k:]), T)); F += [[k + j for j in t_] for t_ in S[1]]
    b.add(name, (np.array(V), F), None, "head", tint=np.clip(np.array(C), 0, 1), fuse=False)
    Q, G = ell((0, 0, 0), (r * 0.24, r * 0.24, r * 0.2), sub=2); b.add(name + "h", outward((c + n * r * 0.24 + Q[:, :1] * x + Q[:, 1:2] * y + Q[:, 2:] * n, G)), heart, "head", fuse=False)


def add_hat(b, th):
    n, seg = 12, 108; a = np.linspace(0, 2 * math.pi, seg, endpoint=False); h = np.abs(np.cos(n * a / 2)) ** 0.7
    prof = [(0.004, 0.118), (0.02, 0.1165), (0.036, 0.109), (0.05, 0.095), (0.0575, 0.075), (0.061, 0.05), (0.066, 0.03), (0.08, 0.018), (0.11, 0.014), (0.15, 0.02), (0.185, 0.031), (0.206, 0.036), (0.215, 0.031), (0.216, 0.02)]
    under = [(0.208, 0.004), (0.18, -0.011), (0.125, -0.021), (0.07, -0.024), (0.03, -0.024)]
    V, C = [], []
    for i, (r, z) in enumerate(prof + under):
        top = i < len(prof); rib = 0.075 if z > 0.028 and r < 0.07 else 0.02 if top else 0.012; o = np.clip((r - 0.1) / 0.11, 0, 1)
        w = r * (1 - rib * (1 - h)) * (1 + 0.025 * o * np.sin(3 * a + 0.7)); zz = z + 0.009 * o * np.sin(2 * a + 2.2)
        V.append(hat_at(np.stack([np.sin(a) * w, -np.cos(a) * w, zz], -1)))
        t = smoothstep(0.3, 0.8, h)[:, None] if top and r < 0.09 else np.full((seg, 1), 0.85)
        C.append(srgb(GROOVE) * (1 - t) + srgb(GREEN) * t if top else np.tile(srgb(HATIN), (seg, 1)))
    k = len(V); V = np.concatenate(V); F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(k - 1) for j in range(seg)] + [list(range(seg))[::-1], [(k - 1) * seg + j for j in range(seg)]]
    b.add("hat", outward((V, F)), None, "head", tint=np.concatenate(C), fuse=False)
    up = hat_at((0, 0, 1)) - HATC
    # spines under the brim and round the crown
    for i in range(16):
        q = 2.4 * i; r = 0.115 + 0.075 * ((i * 0.618) % 1); th.at(hat_at((math.sin(q) * r, -math.cos(q) * r, -0.011 + 0.1 * max(r - 0.12, 0))), -up + 0.4 * (hat_at((math.sin(q), -math.cos(q), 0)) - HATC), "head", 0.016, 0.0045)
    for i, (q, z, r) in enumerate(((0.4, 0.06, 0.06), (1.3, 0.085, 0.054), (2.3, 0.05, 0.061), (3.2, 0.085, 0.054), (4.1, 0.055, 0.061), (5.1, 0.085, 0.054), (5.8, 0.05, 0.061), (0.9, 0.1, 0.044), (4.6, 0.102, 0.043), (2.8, 0.102, 0.043))):
        th.at(hat_at((math.sin(q) * r, -math.cos(q) * r, z)), hat_at((math.sin(q), -math.cos(q), 0.5)) - HATC, "head", 0.021, 0.0056)
    # the wreath
    W = [(MAGENTA, YELLOW, 0.055, "#DE7FC4"), (ORANGE, "#B8501C", 0.046, None), (PINK, YELLOW, 0.039, None), (BLUSH, YELLOW, 0.037, None), (SALMON, YELLOW, 0.055, "#FA9A70"), (YELLOW, "#E88A2C", 0.05, None), (YELLOW, ORANGE, 0.033, None)]
    ang = 14.0
    for i in range(22):
        col, heart, r, pale = W[(i * 1 + (i // 7) * 2) % 7]
        q = math.radians(ang + r * 0.5 / 0.2 * 57.3); ang += r * 1.62 / 0.2 * 57.3
        if ang > 14 + 366:
            break
        o = np.array([math.sin(q), -math.cos(q), 0]); c = hat_at(o * 0.2 + (0, 0, 0.034 + 0.009 * math.sin(2 * q + 2.2)))
        bloom(b, f"bloom{i}", c, (hat_at(o * 1.0 + (0, 0, 0.62)) - HATC), r, col, heart, m=9 if r > 0.045 else 8 if r > 0.034 else 6, pale=pale)
    bloom(b, "top", hat_at((0, 0, 0.114)), up, 0.04, SALMON, YELLOW, m=8, pale="#FA9A70")


# ==== the face ===============================================================================================================
def look(u, v):
    C = np.tile(srgb(INK), (len(u), 1)); r = np.hypot(u, v)
    C[(v < -0.35) & (r < 0.86)] = srgb("#6A3A2A")
    C[np.hypot((u + 0.12) / 0.34, (v - 0.42) / 0.3) < 1] = srgb(WHITE)
    return C


def add_face(b, tree):
    at = lambda u, v, l: on_trunk(tree, u, v, l)
    M = spline([(-0.038, 0.522, 0), (-0.02, 0.5235, 0), (0, 0.519, 0), (0.02, 0.5235, 0), (0.038, 0.522, 0), (0.031, 0.5, 0), (0.014, 0.486, 0), (-0.014, 0.486, 0), (-0.031, 0.5, 0)], per=3, closed=True)[:, :2]
    c = M.mean(0); M = c + (M - c) * (0.86, 0.9) - (0, 0.003)
    b.add("lips", cutout(at, c + (M - c) * (1.13, 1.17), 0.0022, 0.009, 0.012), INK, "head", fuse=False)
    b.add("mouth", cutout(at, M, 0.0036, 0.009, 0.012), MAW, "head", fuse=False)
    T = (0, -0.0025) + (0.86, 1) * spline([(-0.021, 0.495, 0), (-0.008, 0.504, 0), (0.004, 0.501, 0), (0.016, 0.504, 0), (0.022, 0.495, 0), (0.012, 0.4885, 0), (-0.012, 0.4885, 0)], per=3, closed=True)[:, :2]
    b.add("tongue", cutout(at, T, 0.0052, 0.009, 0.012), TONGUE, "head", fuse=False)


def mariachactus(src, out):
    k = Kit(src, coat="leaf"); b = Bird(k); th = Thorns(b)
    add_trunk(b); tree = b.skin(0.0072, 3); painted(k)
    add_guitar(b, tree, th); add_face(b, tree); add_arms(b, th); add_hat(b, th)
    for q, z in ((62, 0.44), (-62, 0.45), (75, 0.35), (-78, 0.36), (100, 0.41), (-104, 0.4), (128, 0.46), (-128, 0.44), (152, 0.37), (-154, 0.4), (180, 0.44), (180, 0.31), (120, 0.3), (-122, 0.31), (70, 0.52), (-72, 0.53), (118, 0.53), (-120, 0.54), (165, 0.53), (68, 0.25), (-70, 0.25), (105, 0.22), (-105, 0.22), (150, 0.24), (-150, 0.23), (58, 0.19), (-60, 0.19)):
        t = math.radians(q); d = np.array([math.sin(t), -math.cos(t), 0]); p, n = cast(tree, d * 0.4 + (0, 0, z), -d); th.at(p, d + (0, 0, 0.25), "body" if z < NECK else "head", 0.021, 0.0056)
    b.build(voxel=0.0072, smooth=3, band=0.005, wband=0.045)
    ease(k.ob, {"arm": 0.55})
    t = 0.5; n = unit(math.sin(t), -math.cos(t), 0.0); p, _ = cast(tree, n * 0.4 + (0, 0, 0.5535), -n)
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0026), n * (s, 1, 1)) for s in (1, -1)]
    O = [(math.cos(q), math.sin(q)) for q in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0222, 0.0262), O, look, "#87A257", INK, rimwide=0.96, shut=1.05, line=0.2, rings=20, segs=60))
    k.export(out)


if __name__ == "__main__":
    mariachactus(*args())
