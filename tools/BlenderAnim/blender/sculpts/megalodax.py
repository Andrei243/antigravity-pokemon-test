# Megalodax (No. 2319 of our own, grown from Sharpedo) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/megalodax.py -- <the export's Megalodax.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2319-Megalodax.jpg) and its three views: Sharpedo come back from the
# deep, twice as heavy and with a tail to drive it. Near black navy above, blood red under a torn edge; a great blunt head
# with a second row of teeth standing inside the first, along both jaws; a narrow yellow eye under a heavy brow; the
# yellow star of its snout torn into a tan scar; four gill slits; a ragged dorsal fin, ragged long fins at its breast and
# a tall ragged tail; knobs of old scars along its back and a row of cold lights down each side. The rear half swings to
# its right (+X), where both of the game's cameras see it broad.
# Joints: body (0, 0, 0.259), fin (0.105, -0.073, 0.219), tail (0, 0.22, 0.309).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, tri, unit, spline, frames, on_ell, outward, sibling, args

g_ = sibling("glacirune")
Bird, ramp = g_.Bird, g_.ramp
cutout = sibling("totemsight").cutout
steady = sibling("tripluma").steady
Along = sibling("ermilong").Along
caster = sibling("cerberhound").caster
line_on = sibling("reefcrown").line_on
lay_eyes = sibling("pincerex").lay_eyes

NAVY, NAVY2, NAVY3 = "#2A3F5C", "#1B2A41", "#385275"
RED, RED2, GUM, MAW, TONGUE = "#80303D", "#5B212B", "#A2545C", "#3A1219", "#7E3A42"
TOOTH, TOOTH2, SCAR, EYE, INK, DOT = "#F0E6CC", "#C4AF80", "#CDB27C", "#F7DD6C", "#0F1622", "#9CC4D2"

LINE = [(0, -0.16, 0.272), (0, -0.06, 0.284), (0.002, 0.035, 0.289), (0.013, 0.115, 0.292), (0.036, 0.19, 0.299), (0.068, 0.25, 0.305), (0.096, 0.294, 0.308)]
RAD = [0.129, 0.139, 0.129, 0.104, 0.073, 0.046, 0.027]
BONE = ["body", "body", "body", "body", "tail", "tail"]
SHARE = np.cumsum([0] + [float(np.linalg.norm(np.subtract(a, b))) for a, b in zip(LINE[1:], LINE)]); SHARE = SHARE / SHARE[-1]
UPPER = lambda a, r=1.0, z=0.0: np.array([0.089 * r * math.sin(a), -0.225 - 0.132 * r * math.cos(a), 0.27 + 0.02 * max(math.cos(a), 0) + z])
LOWER = lambda a, r=1.0, z=0.0: np.array([0.086 * r * math.sin(a), -0.2 - 0.116 * r * math.cos(a), 0.196 - 0.056 * max(math.cos(a), 0) + z])


def torn(y, seed=0.0):
    """The ragged edge between the red and the navy: unlike teeth, never two alike beside one another."""
    return 0.0085 * tri(y / 0.047 + seed) + 0.0065 * tri(y / 0.021 + 0.3 + seed) + 0.005 * np.sin(y * 90 + seed)


def add_body(b):
    k = b.k
    for i in range(6):
        C = spline(LINE, per=6)[6 * i:6 * i + 7]
        V, F = tube(C, np.linspace(RAD[i], RAD[i + 1], 7), seg=28, per=1)
        k.add(f"trunk{i}", (V, F), NAVY, BONE[i])
    k.add("skull", ell((0, -0.2, 0.334), (0.108, 0.155, 0.076), rot=(6, 0, 0)), NAVY, "body")
    k.add("snout", ell((0, -0.312, 0.324), (0.077, 0.088, 0.05), rot=(10, 0, 0)), NAVY, "body")
    k.add("cheek", ell((0.076, -0.145, 0.232), (0.052, 0.075, 0.082)), RED, "body", mirror=True)
    A = np.radians(np.linspace(-92, 92, 11))
    k.add("upperlip", tube([UPPER(a) for a in A], [0.025] * 11, seg=16, per=4), RED, "body")
    k.add("lowerjaw", tube([LOWER(a) for a in A], [0.031, 0.027] + [0.0235] * 7 + [0.027, 0.031], seg=16, per=4), RED, "body")
    k.add("throat", ell((0, -0.175, 0.158), (0.096, 0.13, 0.044), rot=(13, 0, 0)), RED, "body")
    k.add("brow", tube([(0.052, -0.322, 0.338), (0.084, -0.276, 0.352), (0.106, -0.215, 0.369), (0.108, -0.155, 0.366)], [0.011, 0.0175, 0.0195, 0.012], seg=14), NAVY, "body", mirror=True)
    k.add("ridge", tube([(0, -0.14, 0.396), (0.002, 0.03, 0.402), (0.013, 0.115, 0.384), (0.036, 0.19, 0.358)], [0.022, 0.028, 0.02, 0.012], seg=14), NAVY, "body")
    k.add("maw", ell((0, -0.21, 0.236), (0.088, 0.1, 0.054), rot=(6, 0, 0)), MAW, "body", fuse=False, surface="skin")
    k.add("tongue", ell((0, -0.215, 0.194), (0.046, 0.076, 0.024), rot=(16, 0, 0)), TONGUE, "body", fuse=False, surface="skin")
    along = Along(LINE); R = lambda t: np.interp(t, SHARE, RAD)
    trunks = [f"trunk{i}" for i in range(6)]
    # the torn edge: under the eye to the gills, then down behind them and low along the belly to the tail
    def edge(P):
        y = P[:, 1]
        head = 0.296 - 0.03 * smoothstep(-0.29, -0.37, y) + 0.02 * smoothstep(-0.2, -0.13, y)
        t, q = along(P)
        belly = P[:, 2] - q[:, 2] - R(t) * (0.62 - 0.24 * smoothstep(0.45, 0.95, t))                     # so far below the body's own middle
        g = smoothstep(-0.115, -0.05, y)
        return head * (1 - g) + belly * g + torn(y, 0.0) * (1 + 0.4 * g)
    red = lambda P: inside(P[:, 2] - edge(P), 0.0028)
    k.paint(red, RED)
    k.paint(lambda P: 1 - red(P), NAVY, on=trunks + ["skull", "snout", "cheek", "brow", "ridge", "upperlip"])
    k.paint(lambda P: red(P) * 0.85 * smoothstep(0.178, 0.135, P[:, 2]), RED2)
    k.paint(lambda P: (1 - red(P)) * 0.6 * smoothstep(0.37, 0.42, P[:, 2]), NAVY3, on=trunks + ["skull", "snout", "ridge", "brow"])
    k.paint(lambda P: (1 - red(P)) * 0.7 * smoothstep(0.03, -0.09, P[:, 2] - edge(P) - 0.03) * (P[:, 1] > -0.05), NAVY2, on=trunks)
    # the gums, inside the two lips
    k.paint(lambda P: inside(np.hypot(P[:, 0] / 0.083, (P[:, 1] + 0.22) / 0.127) - 1, 0.05) * (P[:, 2] > 0.15) * (P[:, 2] < 0.274) * (P[:, 1] < -0.2), GUM, on=["upperlip", "lowerjaw", "throat", "cheek"])


def add_teeth(b):
    """Two rows along each jaw: the first on the lip, long and uneven, the second standing inside it, between its teeth."""
    def tooth(name, p, d, L, r, colour):
        p, d = np.array(p, float), unit(*d)
        b.add(name, outward(tube([p - d * 0.014, p + d * L * 0.35, p + d * L], [r, r * 0.8, 0.001], seg=7, per=2)), colour, "body", fuse=False, surface="shell")
    first = (-84, -65, -46, -28, -10, 10, 28, 46, 65, 84)
    for row, (J, sgn, z, _, m) in (("u", (UPPER, -1, -0.016, 1.0, 0.0)), ("l", (LOWER, 1, 0.02, 1.0, 1.0))):
        for i, a in enumerate(first):
            q = math.radians(a + (4 if row == "l" and a < 0 else -4 if row == "l" else 0)); L = (0.036 + 0.008 * math.sin(i * 2.6 + m)) * (0.75 + 0.25 * math.cos(q))
            tooth(f"{row}first{i}", J(q, 1.03, z), (0.16 * math.sin(q), -0.2 * math.cos(q), sgn), L, 0.0118, TOOTH)
        for i, a in enumerate((-56, -37, -19, 0, 19, 37, 56)):
            q = math.radians(a); L = (0.036 + 0.005 * math.sin(i * 2.1 + m)) * (0.75 + 0.25 * math.cos(q))
            tooth(f"{row}second{i}", J(q, 0.8 if row == "l" else 0.76, z + (0.022 if row == "l" else -0.008)), (-0.12 * math.sin(q), 0.1 * math.cos(q), sgn), L, 0.0105, TOOTH2)


# ---- the fins ------------------------------------------------------------------------------------------------------------------
def foil(b, name, bone, lead, trail, thick, o, ex, ez, tones=(NAVY, NAVY2), mirror=False, across=7, surface="scales", ribs=0):
    """
    A fin as thick as flesh: its leading edge and its ragged trailing one, as many points on each, in the plane of ex and
    ez through o; round and thickest behind the leading edge, thin at the trailing one.
    """
    A, B = np.array(lead, float), np.array(trail, float); m = len(A)
    ex = unit(*ex); ez = np.array(ez, float); ez = unit(*(ez - ex * (ez @ ex))); n = np.cross(ex, ez); o = np.array(o, float)
    v = 1 - np.cos(np.linspace(0, 1, across) * math.pi / 2)
    prof = np.interp(v, [0, 0.08, 0.3, 1], [0, 0.72, 1.0, 0.22]) * thick / 2
    chord = np.linalg.norm(B - A, axis=1); big = np.clip(chord / chord.max(), 0.12, 1) ** 0.6
    P = A[:, None] + (B - A)[:, None] * v[None, :, None]
    W = o + P[..., :1] * ex + P[..., 1:] * ez
    h = prof[None, :, None] * big[:, None, None] * n
    if ribs:
        h = h * (1 + 0.45 * np.sin(np.linspace(0, ribs * math.pi, m))[:, None, None] ** 2 * (v[None, :, None] > 0.3))
    V = np.vstack([(W + h).reshape(-1, 3), (W - h).reshape(-1, 3)]); s = m * across
    g = lambda i, j: i * across + j
    F = []
    for i in range(m - 1):
        for j in range(across - 1):
            F += [[g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1)], [s + g(i, j), s + g(i, j + 1), s + g(i + 1, j + 1), s + g(i + 1, j)]]
        for j in (0, across - 1):
            q = [g(i, j), s + g(i, j), s + g(i + 1, j), g(i + 1, j)]; F.append(q if j == 0 else q[::-1])
    for i in (0, m - 1):
        for j in range(across - 1):
            q = [g(i, j), g(i, j + 1), s + g(i, j + 1), s + g(i, j)]; F.append(q if i == 0 else q[::-1])
    t = np.tile(np.tile(v, m), 2)
    c0, c1 = srgb(tones[0]), srgb(tones[1]); e = np.clip((t - 0.35) / 0.65, 0, 1)[:, None]
    b.add(name, outward((V, F)), None, bone, tint=c0 * (1 - e) + c1 * e, fuse=False, mirror=mirror, surface=surface)


def edges(lead, trail, m, bite, teeth, seed=0.0):
    """A fin's two edges at m stations, the trailing one torn: teeth unlike notches, bite deep, that lean to the tip."""
    A, B = spline([(*p, 0) for p in lead], n=m)[:, :2], spline([(*p, 0) for p in trail], n=m)[:, :2]
    t = np.linspace(0, 1, m); saw = (t * teeth + seed) % 1.0
    deep = 0.55 + 0.45 * np.sin(np.floor(t * teeth + seed) * 2.7 + 1.1)
    cut = bite * saw * deep * np.interp(t, [0, 0.12, 0.85, 1], [0, 1, 0.8, 0])
    d = A - B; d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)
    return A, B + d * np.minimum(cut, 0.5 * np.linalg.norm(A - B, axis=1))[:, None]


def add_fins(b):
    k = b.k
    # the dorsal, turned and leaned a little to +X
    A, B = edges([(-0.115, 0.0), (-0.06, 0.066), (-0.018, 0.145), (0.032, 0.212), (0.102, 0.27)], [(0.125, 0.0), (0.103, 0.048), (0.092, 0.12), (0.092, 0.194), (0.104, 0.268)], 38, 0.038, 5.4, 0.2)
    foil(b, "dorsal", "body", A, B, 0.038, (0.0, 0.0, 0.396), (0.5, 0.86, -0.06), (0.2, 0.0, 1.0))
    # the tail: a tall upper lobe and a lesser lower one
    o, ex = np.array([0.082, 0.274, 0.307]), (0.72, 0.69, 0)
    A, B = edges([(-0.012, 0.012), (0.03, 0.055), (0.066, 0.135), (0.106, 0.212), (0.168, 0.28)], [(0.05, -0.012), (0.08, 0.034), (0.11, 0.096), (0.134, 0.17), (0.17, 0.278)], 36, 0.034, 6.3, 0.35)
    foil(b, "tailtop", "tail", A, B, 0.034, o, ex, (0, 0, 1.0))
    A, B = edges([(-0.012, -0.012), (0.03, -0.045), (0.062, -0.09), (0.1, -0.138), (0.152, -0.18)], [(0.05, 0.012), (0.072, -0.03), (0.092, -0.07), (0.116, -0.115), (0.154, -0.178)], 28, 0.028, 4.4, 0.5)
    foil(b, "taillow", "tail", A, B, 0.03, o, ex, (0, 0, 1.0))
    # the great fins of the breast: out, back and down
    span, chord = unit(0.64, 0.5, -0.56), (-0.2, 0.72, 0.62)
    A, B = edges([(0.0, -0.068), (0.09, -0.056), (0.18, -0.018), (0.25, 0.035), (0.292, 0.082)], [(0.0, 0.062), (0.08, 0.07), (0.16, 0.082), (0.23, 0.088), (0.292, 0.086)], 36, 0.036, 6.2, 0.15)
    foil(b, "breastfin", "fin{s}", A, B, 0.036, (0.082, -0.075, 0.208), span, chord, mirror=True)
    # lesser fins: a pair low behind, one over the tail and one under it
    A, B = edges([(0, -0.03), (0.04, -0.02), (0.085, 0.01), (0.112, 0.042)], [(0, 0.028), (0.035, 0.034), (0.075, 0.042), (0.112, 0.045)], 22, 0.018, 3.3)
    foil(b, "hipfin", "body", A, B, 0.02, (0.056, 0.1, 0.23), unit(0.72, 0.45, -0.52), (-0.2, 0.72, 0.62), mirror=True)
    A, B = edges([(-0.03, 0), (0.0, 0.03), (0.035, 0.062)], [(0.035, 0), (0.03, 0.025), (0.037, 0.061)], 18, 0.012, 2.4)
    foil(b, "smallfin", "tail", A, B, 0.018, (0.032, 0.172, 0.364), (0.5, 0.86, 0), (0.2, 0, 1.0))
    foil(b, "underfin", "tail", A, B, 0.018, (0.045, 0.2, 0.24), (0.5, 0.86, 0), (0.1, 0, -1.0), tones=(RED2, RED2))


def add_marks(b, tree):
    k = b.k
    # the star of its snout, torn into a scar
    c, n = np.array([0.03, -0.292, 0.372]), unit(0.34, -0.42, 0.84)
    x = unit(*np.cross((0, 1.0, 0), n)); x = x if x[0] > 0 else -x; y = np.cross(n, x); y = y if y[1] > 0 else -y
    at = caster(tree, lambda u, v: (c + x * u + y * v + n * 0.12, -n))
    O = [(-0.006, 0.02), (-0.013, 0.036), (0.0, 0.05), (0.01, 0.07), (0.008, 0.045), (0.014, 0.022), (0.034, 0.024), (0.044, 0.017), (0.057, 0.017), (0.045, 0.008), (0.036, 0.0), (0.017, -0.007),
         (0.022, -0.024), (0.017, -0.034), (0.022, -0.054), (0.009, -0.04), (0.006, -0.03), (-0.003, -0.016), (-0.02, -0.022), (-0.034, -0.02), (-0.058, -0.034), (-0.044, -0.014), (-0.028, -0.004), (-0.017, 0.006), (-0.036, 0.022), (-0.018, 0.018)]
    k.add("scar", cutout(at, np.array(O) * 1.12, 0.0022, sunk=0.007, fine=0.012), SCAR, "body", fuse=False, surface="skin")
    # gill slits, the last the longest
    for i, (y0, z1, z0) in enumerate(((-0.098, 0.348, 0.262), (-0.074, 0.352, 0.248), (-0.049, 0.352, 0.236), (-0.024, 0.348, 0.23))):
        for s in (1, -1):
            line_on(k, tree, f"gill{i}{s}", [(0.2 * s, y0 + 0.004, z1), (0.2 * s, y0 + 0.017, (z0 + z1) / 2 + 0.01), (0.2 * s, y0 + 0.008, z0)], (-s, 0, 0), 0.0056, INK, "body", lift=0.001)
    # creases under the eye, a nostril
    for s in (1, -1):
        line_on(k, tree, f"nostril{s}", [(0.052 * s, -0.45, 0.302), (0.058 * s, -0.45, 0.308), (0.064 * s, -0.45, 0.305)], unit(-0.5 * s, 0.86, 0), 0.0045, INK, "body", lift=0.001)
        line_on(k, tree, f"crease{s}", [(0.3 * s, -0.252, 0.298), (0.3 * s, -0.222, 0.3), (0.3 * s, -0.198, 0.312)], unit(-1.0 * s, 0.35, 0), 0.0034, NAVY2, "body", lift=0.001)
    # a row of cold lights down each side, and knobs of old scars over it
    C = spline(LINE, n=201); T, _, _ = frames(C); R = np.interp(np.linspace(0, 1, 201), SHARE, RAD)
    def side(t, up, s):
        j = int(round(t * 200)); x = unit(*np.cross(T[j], (0, 0, 1.0))) * s; u = np.array([0, 0, 1.0]); q = math.radians(up)
        d = x * math.cos(q) + u * math.sin(q); p = C[j]
        h = tree.ray_cast(Vector(p + d * 0.3), Vector(-d))
        return (np.array(h[0]) if h[0] is not None else p + d * R[j]), d, T[j]
    bone = lambda t: BONE[min(int(np.searchsorted(SHARE, t)) - 1, 5)]
    for s in (1, -1):
        for i, t in enumerate(np.linspace(0.3, 0.93, 13)):
            p, d, _ = side(t, 26 - 8 * t, s); r = 0.0056 - 0.0014 * t + 0.0008 * math.sin(i * 2.3)
            k.add(f"dot{s}{i}", outward(ell(p, (r, r, r), sub=2)), DOT, bone(t), fuse=False, glow=DOT)
        for i, (t, up, g) in enumerate(((0.12, 62, 0.9), (0.3, 50, 1.15), (0.42, 58, 0.95), (0.53, 46, 1.1), (0.66, 55, 0.9), (0.78, 48, 0.85))):
            p, d, tt = side(t, up, s); w = unit(*np.cross(tt, d)); g *= 0.03
            k.add(f"knob{s}{i}", hull([p - tt * g * 1.0 - d * 0.004, p + w * g * 0.42 - d * 0.004, p - w * g * 0.42 - d * 0.004, p + tt * g * 0.6 - d * 0.004, p + d * g * 0.5 + tt * g * 0.15 + w * g * 0.1, p + d * g * 0.72 + tt * g * 0.95]), NAVY3 if i % 2 else NAVY, bone(t), fuse=False, surface="scales")
    for i, (y, z) in enumerate(((-0.19, 0.398), (-0.145, 0.404))):
        p = np.array([0, y, z]); g = 0.03 + 0.006 * i
        k.add(f"crown{i}", hull([p + (0, -g, -0.008), p + (g * 0.35, 0, -0.008), p + (-g * 0.35, 0, -0.008), p + (0, g * 0.6, -0.008), p + (0.006, g * 0.9, g * 0.7)]), NAVY, "body", fuse=False, surface="scales")


# the eye: u outward (back), v up; its top is the brow, sloping down to the snout
SLIT = [(-1.0, -0.38), (-0.6, 0.0), (0.1, 0.42), (0.8, 0.78), (1.02, 0.6), (0.94, 0.0), (0.62, -0.55), (0.1, -0.85), (-0.5, -0.78)]


def look(u, v):
    C = ramp(np.clip(0.5 - 0.55 * v, 0, 1), [(0, "#D9A632"), (0.45, EYE), (1, "#FFF3B4")])
    C[np.hypot((u + 0.02) / 0.17, (v + 0.16) / 0.6) < 1] = srgb(INK)
    return C


def megalodax(src, out):
    k = Kit(src, coat="scales")
    b = Bird(k)
    add_body(b)
    tree = b.skin(0.0062)
    add_teeth(b)
    add_fins(b)
    add_marks(b, tree)
    b.build(voxel=0.0062, smooth=9, band=0.006, wband=0.05)
    n = unit(0.72, -0.69, 0.02)
    P, F, _ = k.surfaces[k.name]
    p = np.array([0.094, -0.262, 0.323])
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0022), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0275, 0.0225), SLIT, look, NAVY, INK if state in ("Open", "Fierce") else "#93AED0", rimwide=1.32, shut=1.05, line=0.17, rings=30, segs=110))
    k.export(out)


if __name__ == "__main__":
    megalodax(*args())
