# Uxinous (No. 2480 of our own, grown from Uxie) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/uxinous.py -- <the export's Uxinous.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/sinnoh/2480-Uxinous.jpg): Uxie grown: a slim pale grey child afloat, its
# great head a yellow cap whose lobes have opened and swept up and back like flames, the middle one a long crest that
# curls over at its end; a cream face with the eyes calmly shut, a red gem on the brow; a ring of light round the crest;
# and where Uxie had two tails with fins, three broad golden ribbons, each ending in a burning red gem.
# The frame of the three lake guardians grown is here: mespathos.py and azelthymos.py take it through sibling("uxinous"):
# child (the body), lobe (a swept lobe or horn, lit above and dark beneath), halo (the ring of light), stone (the cut
# gem), streamer (a tail: a ribbon that swells into a leaf), Face (places round the head) and eyes.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, unit, spline, frames, outward, inside, smoothstep, sibling, eye_look, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes
cutout = sibling("totemsight").cutout
caster = sibling("cerberhound").caster

CAM = np.array([0.52, -0.85, 0.17])                       # toward the game's front camera
LIGHT = unit(0.25, -0.45, 0.86)


# ==== the frame of the three guardians =======================================================================================
def lobe(b, name, pts, radii, tones, bone="head", axis=None, f=1.0, along=None, seg=14, n=26, mirror=False, glint=None):
    """
    A swept lobe, a lock or a horn: a tube through pts, squashed across axis by f, its colour going from tones[2] beneath
    to tones[0] above. along: colours at its tip end, ((place, colour)...), that take over from the tones as it runs out.
    """
    L = spline(pts, n=n); t = np.linspace(0, 1, n)
    R = np.interp(t, np.linspace(0, 1, len(radii)), radii)
    V, F = tube(L, R, seg=seg, per=1)
    j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1)
    if axis is not None:
        c = unit(*axis); V = V - np.outer(((V - L[j]) @ c) * (1 - f), c)
    N = V - L[j]; N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    q = N @ LIGHT
    C = ramp(q, [(-1, tones[2]), (-0.45, tones[2]), (-0.05, tones[1]), (0.55, tones[1]), (0.9, tones[0]), (1, tones[0])])
    if along:
        w = np.interp(t[j], [along[0][0], along[-1][0]], [0, 1])[:, None]
        shade = np.interp(q, [-1, -0.45, 0.0, 0.6, 1], [0.6, 0.66, 0.95, 1.0, 1.12])[:, None]
        C = C * (1 - w) + np.minimum(ramp(t[j], along) * shade, 1) * w
    b.add(name, outward((V, F)), None, bone, tint=C, fuse=False, mirror=mirror, surface="skin")


def halo(b, c, R, wide, tones, tilt=0.0, roll=0.0, thick=0.017, seg=72):
    """A flat ring of light, level but for its tilt (degrees its front hangs) and roll: tones[0] its heart, tones[1] its rims."""
    a, r = math.radians(tilt), math.radians(roll); S = [(-1, 0.25, 1), (-0.72, 0.85, 1), (-0.66, 0.9, 0), (0, 1, 0), (0.66, 0.9, 0), (0.72, 0.85, 1), (1, 0.25, 1)]
    ring = [(u, h, m) for u, h, m in S] + [(u, -h, m) for u, h, m in S[::-1]]; m = len(ring); V, C = [], []
    for i in range(seg):
        th = 2 * math.pi * i / seg
        for u, h, k in ring:
            x, y, z = (R + u * wide / 2) * math.cos(th), (R + u * wide / 2) * math.sin(th), h * thick / 2
            y, z = y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)
            x, z = x * math.cos(r) - z * math.sin(r), x * math.sin(r) + z * math.cos(r)
            V.append(np.array(c) + (x, y, z)); C.append(srgb(tones[k]))
    F = [[i * m + j, i * m + (j + 1) % m, ((i + 1) % seg) * m + (j + 1) % m, ((i + 1) % seg) * m + j] for i in range(seg) for j in range(m)]
    b.add("halo", outward((np.array(V), F)), None, "head", tint=np.array(C), fuse=False, glow=(0.9, 0.6, 0.4), surface="shell")


RED = ("#FFB3AE", "#FB6E70", "#EF3A44", "#C41C34")


def stone(b, name, c, d, face, L, w, bone, tones=RED, depth=0.36, blunt=0.0):
    """A cut gem: a long diamond with its point along d, a table on its face and on its back, every facet its own tone."""
    c, d = np.array(c, float), unit(*d); n = np.array(face, float); n = unit(*(n - d * (n @ d))); s = np.cross(d, n)
    at = lambda a, e, h: c + d * a * L / 2 + s * e * w / 2 + n * h * w * depth
    O = [(1, 0), (0.1, 1), (-0.1, 1), (-1 + blunt, 0), (-0.1, -1), (0.1, -1)]
    P = [at(a, e, 0) for a, e in O] + [at(a * 0.5, e * 0.52, g) for a, e in O for g in (1, -1)]
    V, F = hull(P, merge=1); Q, G, C = [], [], []; key = unit(*(s * 0.5 + d * -0.55 + n * 0.65))
    for q in F:
        nr = unit(*np.cross(V[q[1]] - V[q[0]], V[q[2]] - V[q[0]])); m = nr if nr @ n >= 0 else nr - 2 * (nr @ n) * n
        table = abs(nr @ n) > 0.93; g = m @ key
        tone = tones[1] if table else tones[0] if g > 0.78 else tones[2] if g > 0.2 else tones[3]
        G.append(list(range(len(Q), len(Q) + len(q)))); Q += [V[i] for i in q]; C += [srgb(tone)] * len(q)
    b.add(name, (np.array(Q), G), None, bone, tint=np.array(C), fuse=False, glow=(0.8, 0.05, 0.08), surface="shell")


def streamer(b, name, pts, wide, thick, stops, bone, face=CAM, twist=None, dark=0.72, n=64, rim=None):
    """
    A tail: a ribbon along pts, wide and thick at each point (its section rounds as the two come together), its colour
    running along it by stops, its other face darker. twist: degrees it turns about its line. rim: a colour for its edges.
    """
    L = spline(pts, n=n); t = np.linspace(0, 1, n); g = lambda q: np.interp(t, np.linspace(0, 1, len(q)), q)
    T, A, B = frames(L, face=face)
    if twist is not None:
        w = np.radians(g(twist))[:, None]; A, B = A * np.cos(w) + B * np.sin(w), B * np.cos(w) - A * np.sin(w)
    W, H = np.maximum(g(wide) / 2, 5e-4), np.maximum(g(thick) / 2, 5e-4)
    m = 12; an = 2 * math.pi * np.arange(m) / m; cu, sv = np.cos(an), np.sin(an)
    V = np.concatenate([L[i] + np.outer(np.sign(cu) * np.abs(cu) ** 0.8 * W[i], A[i]) + np.outer(sv * H[i], B[i]) for i in range(n)])
    base = np.repeat(ramp(t, stops), m, axis=0)
    nz = np.repeat(B, m, axis=0) * np.tile(sv, n)[:, None] + np.repeat(A, m, axis=0) * (np.tile(cu, n) * 0.35)[:, None]
    lit = np.clip(nz @ unit(0.2, -0.75, 0.62) * 1.6 + 0.35, 0, 1)
    C = base * (dark + (1 - dark) * lit)[:, None]
    if rim is not None:
        e = np.tile(np.abs(cu) > 0.95, n); C[e] = srgb(rim)
    F = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(n - 1) for j in range(m)]
    F += [list(range(m))[::-1], [(n - 1) * m + j for j in range(m)]]
    b.add(name, outward((V, F)), None, bone, tint=C, fuse=False, surface="skin")
    return L, T, A, B


def child(b, N, S, skin, fat=1.0, hands=None, spread_=0.3, swing=(0.0, 0.1), step=0.05):
    """
    The slim floating body, its neck's foot at height N and S long to its toes: a pear of a trunk, two legs run out to
    points and trailing back by swing, arms held a little out and forward, three soft fingers on each hand.
    """
    P = lambda x, y, z: (x * S, y * S, N + z * S)
    b.add("neck", tube([P(0, 0, 0.09), P(0, 0.0, -0.03)], [0.078 * S, 0.074 * S]), skin, "body")
    b.add("trunk", tube([P(0, 0, -0.06), P(0, -0.004, -0.15), P(0, -0.012, -0.28), P(0, -0.004, -0.41), P(0, 0.01, -0.47)],
                        [0.085 * S * fat, 0.118 * S * fat, 0.15 * S * fat, 0.158 * S * fat, 0.14 * S * fat], seg=24), skin, "body")
    for s in (1, -1):
        x, y = swing; w = step * s
        b.add(f"leg{'R' if s > 0 else 'L'}", tube([P(0.082 * s * fat, 0.0, -0.44), P(0.088 * s * fat + x * 0.2, -0.012 + w, -0.58), P(0.078 * s * fat + x * 0.5, 0.02 + y * 0.35 + w, -0.74), P(0.068 * s * fat + x * 0.8, 0.05 + y * 0.8 + w, -0.88), P(0.066 * s * fat + x, 0.05 + y * 1.1 + w, -0.965)],
                                                  [0.104 * S * fat, 0.092 * S * fat, 0.062 * S * fat, 0.044 * S * fat, 0.02 * S], seg=18), skin, "body")
    e = spread_
    b.add("arm", tube([P(0.085, 0, -0.105), P(0.1 + e * 0.35, -0.03, -0.2), P(0.1 + e * 0.75, -0.075, -0.33), P(0.1 + e, -0.115, -0.43)], [0.05 * S, 0.044 * S, 0.037 * S, 0.034 * S], seg=16), skin, "arm{s}", mirror=True)
    h = np.array(P(0.1 + e * 1.02, -0.12, -0.44)); hands = hands or skin
    for i, (a, l) in enumerate(((-0.1, 0.075), (0.28, 0.095), (0.7, 0.085))):
        d = unit(a + 0.12, -0.3, -1.0)
        b.add(f"finger{i}", tube([h + np.array([(a - 0.28) * 0.045 * S, 0, 0]), h + np.array([(a - 0.28) * 0.06 * S, 0, 0]) + d * l * 0.6 * S, h + np.array([(a - 0.28) * 0.06 * S, 0, 0]) + d * l * S], [0.021 * S, 0.018 * S, 0.008 * S], seg=9, per=4), hands, "arm{s}", mirror=True, fuse=False, surface="skin")


class Face:
    """Places on the head by angle from the front toward +X (degrees) and height: for what is laid on it, before and after it is built."""

    def __init__(self, tree, c):
        self.tree, self.c = tree, np.array(c, float)
        self.at = caster(tree, self.ray)

    def ray(self, a, z):
        q = math.radians(a); d = np.array([-math.sin(q), math.cos(q), 0.0])
        return np.array([self.c[0], self.c[1], z]) - d * 0.32, d

    def spot(self, a, z, pitch=0.0):
        """The skin there and the way it is seen from: level and outward, tipped up by pitch."""
        o, d = self.ray(a, z); p = np.array(self.tree.ray_cast(Vector(o), Vector(d))[0])
        return p, unit(-d[0], -d[1], pitch)


def eye_places(k, face, a, z, pitch=0.05):
    out_ = []
    for s in (1, -1):
        p, n = face.spot(a * s, z, pitch); out_.append((steady(k, p, n, reach=0.0022), n))
    return out_


# ==== Uxinous ================================================================================================================
SKIN, SKINDK = "#D3DBE0", "#A9AEBE"
GOLD, GOLDLT, GOLDDK = "#F0C540", "#F9DE78", "#BE8630"
CREAM, CREAMDK, INK = "#F5E8B4", "#D9C27E", "#3A2430"
C = np.array([0, -0.012, 0.772])


def add_head(b):
    b.add("skull", ell(C, (0.117, 0.107, 0.102)), GOLD, "head")
    b.add("jaw", ell(C + (0, -0.012, -0.05), (0.09, 0.084, 0.066)), GOLD, "head")
    b.add("nape", ell(C + (0, 0.04, 0.01), (0.112, 0.09, 0.095)), GOLD, "head")
    b.paint(lambda P: 0.75 * smoothstep(C[2] - 0.03, C[2] - 0.09, P[:, 2]) * smoothstep(-0.03, 0.03, P[:, 1]), GOLDDK, on=["skull", "jaw", "nape"])
    b.paint(lambda P: inside(np.abs(np.degrees(np.arctan2(P[:, 0], C[1] - P[:, 1]))) - np.interp(P[:, 2], [C[2] - 0.12, C[2] - 0.08, C[2] - 0.05], [44, 50, 54]), 2.5) * inside(P[:, 2] - C[2] + 0.045, 0.003) * inside(P[:, 1] - 0.0, 0.004), CREAM, on=["skull", "jaw", "nape"])


def add_face(b, f):
    z = C[2]
    # the cream face: a heart whose dip is under the brow's gem
    H = [(0, 0.026), (9, 0.047), (22, 0.064), (36, 0.063), (50, 0.046), (60, 0.018), (62, -0.018), (54, -0.052), (38, -0.08), (18, -0.093)]
    O = [(a, z + h) for a, h in H] + [(0, z - 0.096)] + [(-a, z + h) for a, h in H[:0:-1]]
    sc = 0.0018                                            # a degree in the height's own measure, so the pieces are even
    at = lambda u, v, l: f.at(np.asarray(u) / sc, v, l)
    b.add("mask", cutout(at, [(a * sc, h) for a, h in O], 0.0022, 0.008, 0.012), CREAM, "head", fuse=False, surface="skin")
    m = [(-0.011, 0.0), (0.0, -0.0025), (0.011, 0.0)]
    b.add("mouth", outward(tube(at(np.array([p[0] for p in m]), np.array([z - 0.061 + p[1] for p in m]), np.full(3, 0.003)), [0.0014, 0.0032, 0.0014], seg=6, per=4)), "#8A5A3C", "head", fuse=False)


def add_cap(b):
    T = (GOLDLT, GOLD, GOLDDK); z = C[2]
    # the crest: broad on the brow, up and back in one curve, its end curled over
    lobe(b, "crest", [(0, -0.052, z + 0.05), (0, -0.06, z + 0.115), (0.004, -0.022, z + 0.2), (0.022, 0.06, z + 0.275), (0.052, 0.14, z + 0.318), (0.09, 0.2, z + 0.324), (0.11, 0.232, z + 0.308)],
         [0.05, 0.05, 0.036, 0.027, 0.022, 0.0215, 0.013], T, n=40)
    side = lambda name, p, r, ax, f: lobe(b, name, p, r, T, axis=ax, f=f, mirror=True)
    side("sweep", [(0.052, -0.05, z - 0.02), (0.108, -0.024, z + 0.018), (0.156, 0.052, z + 0.052), (0.19, 0.12, z + 0.112), (0.186, 0.146, z + 0.19), (0.158, 0.138, z + 0.25)], [0.05, 0.062, 0.062, 0.05, 0.03, 0.004], (0.8, -0.6, 0.0), 0.62)
    side("inner", [(0.03, -0.045, z + 0.062), (0.066, -0.012, z + 0.1), (0.104, 0.04, z + 0.13), (0.124, 0.074, z + 0.176), (0.122, 0.08, z + 0.222)], [0.04, 0.042, 0.032, 0.02, 0.003], (0.7, -0.5, 0.4), 0.7)
    side("under", [(0.06, 0.02, z - 0.045), (0.11, 0.07, z - 0.03), (0.152, 0.125, z - 0.004), (0.18, 0.172, z + 0.05), (0.18, 0.19, z + 0.1)], [0.05, 0.05, 0.042, 0.026, 0.003], (0.8, -0.6, 0.0), 0.65)


def add_tails(b):
    S = [(0, "#CDA040"), (0.35, "#E4B843"), (0.7, "#F2D455"), (0.92, "#F8EC9C"), (1, "#F8EC9C")]
    def tail(key, bone, pts, wide, twist, L, w, gd=None):
        P, T, A, B = streamer(b, "tail" + key, pts, wide, [0.022, 0.016, 0.014, 0.014, 0.014, 0.014], S, bone, twist=twist, dark=0.6)
        d = unit(*(T[-1] if gd is None else gd)); stone(b, "gem" + key, P[-1] + d * L * 0.27, d, CAM, L, w, bone)
    tail("R", "tailR", [(0.02, 0.02, 0.5), (0.085, 0.085, 0.452), (0.185, 0.165, 0.37), (0.236, 0.155, 0.272), (0.205, 0.075, 0.2), (0.15, 0.02, 0.178)], [0.03, 0.044, 0.056, 0.062, 0.066, 0.052], [0, 10, 25, 10, -20, -20], 0.125, 0.072, (-0.75, -0.42, -0.42))
    tail("L", "tailL", [(-0.02, 0.02, 0.49), (0.03, 0.115, 0.4), (0.04, 0.125, 0.3), (-0.03, 0.04, 0.262), (-0.115, -0.035, 0.315), (-0.18, -0.07, 0.345), (-0.222, -0.075, 0.282)], [0.03, 0.044, 0.05, 0.05, 0.05, 0.052, 0.046], [0, 20, 0, -40, -25, 0, 10], 0.118, 0.068, (-0.1, 0.0, -1))
    tail("M", "tailM", [(0, 0.03, 0.49), (-0.045, 0.13, 0.41), (-0.1, 0.17, 0.32), (-0.1, 0.12, 0.236), (-0.052, 0.045, 0.216), (-0.028, 0.0, 0.196)], [0.03, 0.04, 0.046, 0.046, 0.046, 0.042], [0, -15, 0, 20, 10, 0], 0.106, 0.062, (0.16, -0.15, -1))


SLIT = [(-1, 0.36), (-0.55, -0.1), (0, -0.24), (0.5, -0.12), (0.8, 0.12), (1.0, 0.42)]


def shut_look(state):
    """Always shut: the line under a calm lid, thick in its middle, flicked up at the lash; the other states bend it."""
    Y = {"Open": SLIT, "Shut": SLIT, "Fierce": [(-1, -0.5), (-0.4, -0.3), (0.2, 0.02), (0.7, 0.3), (1, 0.55)], "Smile": [(-1, -0.4), (-0.5, 0.12), (0, 0.3), (0.5, 0.12), (1, -0.4)], "Squeeze": [(-1, 0.02), (1, 0.02)]}[state]
    q = spline([(*p, 0) for p in Y], n=60) if len(Y) > 2 else np.array([(-1, 0.02, 0), (1, 0.02, 0)])
    def look(u, v):
        c = np.tile(srgb(CREAM), (len(u), 1)); w = 0.86
        y = np.interp(u, q[:, 0] * w, q[:, 1]); t = np.clip(np.abs(u) / w, 0, 1); h = 0.22 * (1 - 0.72 * t ** 3)
        d = np.abs(v - y)
        if state == "Squeeze":
            d = np.abs(np.abs(v) - 0.36 * (u + w) / (2 * w)); h = 0.17
        c[(d < h) & (np.abs(u) < w)] = srgb(INK)
        return c
    return look


def uxinous(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_head(b)
    f = Face(b.skin(0.0055), C)
    add_face(b, f); add_cap(b)
    p, n = f.spot(0, C[2] + 0.07)
    stone(b, "browgem", p + n * 0.026 + (0, 0, 0.004), (0, 0.25, 1), (0.12, -1, 0.3), 0.07, 0.04, "head", depth=0.4)
    child(b, 0.668, 0.302, SKIN, fat=1.06, swing=(0.14, 0.2))
    b.paint(lambda P: 0.55 * smoothstep(0.012, 0.045, P[:, 1]) * inside(P[:, 2] - 0.66), SKINDK, on=["trunk", "leg", "neck"])
    add_tails(b)
    halo(b, (0, 0.03, 0.962), 0.246, 0.056, ("#FFF0B4", "#FF9A66"), tilt=3)
    b.build(voxel=0.0055, smooth=4, band=0.005, wband=0.035)
    E = eye_places(k, f, 31, C[2] - 0.004)
    def lay(st):
        look = shut_look(st)
        for s, (p, n) in zip((1, -1), E):
            k.decal(p, n, (0.04, 0.026), look if s > 0 else (lambda u, v: look(-u, v)), eps=0.0062, rings=36, segs=112)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    uxinous(*args())
