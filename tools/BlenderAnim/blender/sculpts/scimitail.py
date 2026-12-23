# Scimitail (No. 2336 of our own, grown from Seviper) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/scimitail.py -- <the export's Scimitail.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2336-Scimitail.jpg) and its three views: Seviper grown long and black:
# a coil on the ground, gold crescents edged in red laid across it, a charcoal belly with fine gold seams and a red line
# down each side of it; the neck rises out of the coil in one great S and carries a horned, narrow head forward, its jaws
# open on two long ivory fangs, its eyes red under a brow; and the tail comes up behind, through a sheath of bronze, into
# a curved scimitar as long as the neck is high, of bright steel, with its barb.
# The skeleton is Seviper's, a twelfth larger: the coil from seg1 (0.216, 0.216, 0.073) to seg11, seg12 (0, -0.054, 0.252)
# up the neck, head (0, -0.065, 0.462), tail (0.151, 0.367, 0.315).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.kdtree import KDTree
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args

snake = sibling("ekans")
iron = sibling("ironwyrm")
Bird, vane = iron.g.Bird, iron.g.vane
cutout = sibling("totemsight").cutout
lick = sibling("kirinine").lick
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes

BLACK, SHEEN, BELLY, SEAM = "#2A2A2E", "#4B4C55", "#48484C", "#B8924A"
GOLD, RED, SPIKE = "#D3A548", "#B0303F", ("#5E5253", "#6F6263", "#4A3F41")
STEEL, STEEL2, STEEL3, BRONZE, BRASS = "#EDEEF0", "#A3A6AC", "#5C5E65", "#7A5C30", "#D0A048"
MAW, TONGUE, FANG, EYE, INK = "#5E2A38", "#A8566A", "#F0E4CC", "#F03038", "#0E0C10"

LINE = [(0.146, 0.369, 0.312), (0.172, 0.378, 0.25), (0.199, 0.33, 0.15), (0.228, 0.19, 0.072), (0.196, -0.035, 0.068),
        (0.066, -0.23, 0.068), (-0.12, -0.214, 0.068), (-0.232, -0.055, 0.069), (-0.192, 0.118, 0.07),
        (-0.034, 0.212, 0.073), (0.112, 0.146, 0.142), (0.164, 0.01, 0.17), (0.11, -0.112, 0.176), (0.0, -0.158, 0.194),
        (-0.052, -0.128, 0.275), (-0.03, -0.05, 0.38), (0.0, 0.012, 0.48), (0.0, 0.018, 0.57), (0.0, -0.036, 0.618), (0.0, -0.105, 0.605)]
RADS = [0.0245, 0.031, 0.045, 0.06, 0.067, 0.0685, 0.0685, 0.069, 0.069, 0.069, 0.067, 0.066, 0.066, 0.0665, 0.064, 0.0585, 0.055, 0.0525, 0.052, 0.05]
BONES = ["tail", "tail", "body", "seg1", "seg2", "seg3", "seg4", "seg5", "seg6", "seg7", "seg8", "seg9", "seg10", "seg11", "seg12", "seg12", "head", "head", "head"]


class Body(snake.Line):
    """The line with its belly told all the way: on the ground where it lies, ahead up the neck, down again under the
    arch; places on it are measured round from the spine and along it."""

    def __init__(self):
        super().__init__(LINE, RADS)
        w = smoothstep(12.6, 14.2, self.S)[:, None]
        D = (1 - w) * np.array([0, 0, -1.0]) + w * np.cross(np.tile([1.0, 0, 0], (len(self.T), 1)), self.T)
        t = smoothstep(2.6, 1.6, self.S)[:, None]                                  # and out to the side where the tail climbs
        D = (1 - t) * D + t * np.array([0.45, -0.85, 0.0])
        B = D - self.T * (D * self.T).sum(1, keepdims=True)
        self.bel = B / np.linalg.norm(B, axis=1, keepdims=True)
        self.r = np.interp(self.S, np.arange(len(self.P)), self.R)

    def along(self, par):
        return float(np.interp(par, self.S, self.cum))

    def at_skin(self, u, v, lift):
        """u: metres round from the spine; v: metres along the line."""
        u, v, lift = np.ravel(u), np.ravel(v), np.ravel(lift); i = np.interp(v, self.cum, np.arange(len(self.cum)))
        g = lambda A: np.stack([np.interp(i, np.arange(len(A)), A[:, j]) for j in range(3)], 1)
        c, T, N = g(self.C), g(self.T), -g(self.bel); r = np.interp(i, np.arange(len(self.r)), self.r)
        T /= np.linalg.norm(T, axis=1, keepdims=True); N -= T * (N * T).sum(1, keepdims=True); N /= np.linalg.norm(N, axis=1, keepdims=True)
        a = u / r; B = np.cross(T, N)
        return c + (N * np.cos(a)[:, None] + B * np.sin(a)[:, None]) * (r + lift)[:, None]


def build_worn(b, names, stiff=(), **kw):
    """The bird's build, after which the loose pieces whose names begin so bend with the skin they lie on: each of their
    points takes the weights of the fused point nearest it. On one bone each, marks laid on a body that bends sink into it. stiff: names of
    pieces that keep their shape, each moved whole by the mean of its places (a mark that lies where two coils touch)."""
    k = b.k; loose = [p for p in k.parts if not p["fuse"] and not p["carve"]]
    ob = b.build(**kw); P, _, W = k.surfaces[kw.get("name") or k.name]; at = len(P)
    kd = KDTree(at)
    for i, v in enumerate(P.tolist()):
        kd.insert(v, i)
    kd.balance(); whole = {}
    for p in loose:
        m = len(p["V"])
        if p["name"].startswith(tuple(names)):
            near = np.array([W[kd.find(v)[1]] for v in p["V"].tolist()]); near = near / near.sum(1, keepdims=True)
            if p["name"].startswith(tuple(stiff) or ("?",)):
                key = p["name"].replace("gold", "edge"); near[:] = whole.setdefault(key, near.mean(0))      # a mark and its edge alike
            for i in range(m):
                w = near[i]; o = np.argsort(-w, kind="stable")[:4]
                for g in ob.vertex_groups:
                    g.remove([at + i])
                for g in o.tolist():
                    if w[g] > 0.01:
                        ob.vertex_groups[g].add([at + i], float(w[g]), "REPLACE")
        at += m
    return ob


def add_body(b, line):
    line.tubes(b, BONES, BLACK)
    def face(P):
        j, s, d = line.place(P); return line.S[j], s, d
    def sheen(P):
        S, s, d = face(P); return 0.8 * smoothstep(0.86, 0.97, -d) * smoothstep(2.6, 3.4, S)
    b.paint(sheen, SHEEN, on=["seg"])
    # the belly, the red line down each side of it, its fine gold seams where the neck shows them
    b.paint(lambda P: (lambda S, s, d: inside(0.6 - d, 0.06) * smoothstep(2.6, 2.75, S))(*face(P)), BELLY, on=["seg"])
    s0, s1 = line.along(2.72), line.along(18.75); v = np.linspace(s0, s1, 210); r = np.interp(v, line.cum, line.r)
    for sg in (1, -1):
        mid = sg * r * (math.pi - 0.93 + 0.035 * np.sin(v * 55) + 0.02 * np.sin(v * 131)); G = []
        for du, lift in ((-0.0048, -0.004), (-0.003, 0.0026), (0.003, 0.0026), (0.0048, -0.004)):
            G.append(line.at_skin(mid + du, v, np.full(len(v), lift)))
        V = np.stack(G, 1).reshape(-1, 3); m = len(v)
        F = [[i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j] for i in range(m - 1) for j in range(4)] + [[3, 2, 1, 0], [m * 4 - 4 + j for j in range(4)]]
        half_ = line.along(12.0); q = int(np.searchsorted(v, half_))                     # hung from the neck above, from the coil below
        for nm, a, c in (("low", 0, q + 1), ("high", q, m)):
            W = V[a * 4:c * 4]; e = c - a
            seg = np.array([min(int(np.interp(x, line.cum, line.S)), len(BONES) - 1) for x in v[a:c]]); at = 0
            while at < e - 1:                                                             # a length to a bone
                to = at + 1
                while to < e - 1 and seg[to] == seg[at]:
                    to += 1
                X = W[at * 4:(to + 1) * 4]; g = to + 1 - at
                b.add(f"rail{nm}{sg}{at}", outward((X, [[i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j] for i in range(g - 1) for j in range(4)] + [[3, 2, 1, 0], [g * 4 - 4 + j for j in range(4)]])), RED, BONES[seg[at]], fuse=False)
                at = to
    for i, s in enumerate(np.arange(line.along(12.3), line.along(18.7), 0.044)):
        par = float(np.interp(s, line.cum, line.S)); r = float(np.interp(s, line.cum, line.r)); t = np.linspace(-1, 1, 9)
        o = [(r * (math.pi + 0.84 * a), s - 0.011 * (1 - a * a) + 0.0021) for a in t] + [(r * (math.pi + 0.84 * a), s - 0.011 * (1 - a * a) - 0.0021) for a in t[::-1]]
        b.add(f"seam{i}", cutout(line.at_skin, o, 0.0017, 0.005, 0.02), SEAM, BONES[int(par)], fuse=False)


def crescent(b, line, i, mid, half, s, w, bow, bone):
    """A gold crescent with its red edge, lying across the back from point to point."""
    t = np.linspace(-1, 1, 13)
    def shape(U, W, k):
        c = bow * (1 - t ** 2) + s; q = W * np.clip(1 - np.abs(t) ** 2.0, 0, 1) ** 0.75
        return [(mid + U * a, x + y) for a, x, y in zip(t, c, q)] + [(mid + U * a, x - y * 0.55) for a, x, y in zip(t[1:-1][::-1], c[1:-1][::-1], q[1:-1][::-1])]
    b.add(f"edge{i}", cutout(line.at_skin, shape(half + 0.013, w + 0.0062, 0), 0.0024, 0.006, 0.026), RED, bone, fuse=False)
    b.add(f"gold{i}", cutout(line.at_skin, shape(half, w, 1), 0.006, 0.008, 0.022), GOLD, bone, fuse=False)


def add_marks(b, line):
    n = 0
    bone = lambda par: BONES[min(int(par), len(BONES) - 1)]
    for par in (0.85, 1.42):
        s = line.along(par); r = float(np.interp(s, line.cum, line.r))
        for m in (0.35, math.pi + 0.35):
            crescent(b, line, n, m * r, r * 0.95, s, 0.0075, 0.012, bone(par)); n += 1
    s0, s1 = line.along(2.95), line.along(13.0); count = 25
    for i in range(count):
        s = s0 + (s1 - s0) * i / (count - 1); par = float(np.interp(s, line.cum, line.S)); r = float(np.interp(s, line.cum, line.r))
        side = -1 if par < 14 else 1                                                 # out of the ring, a little, from the top
        crescent(b, line, n, 0.32 * r * side, r * (1.12 + 0.16 * (-1) ** i), s, 0.0125 * r / 0.066, 0.016, bone(par)); n += 1
    s0, s1 = line.along(13.6), line.along(18.6); count = 11
    for i in range(count):
        s = s0 + (s1 - s0) * i / (count - 1); par = float(np.interp(s, line.cum, line.S)); r = float(np.interp(s, line.cum, line.r))
        for sd in (1, -1):
            crescent(b, line, n, 1.02 * r * sd, r * 0.6, s + 0.012 * sd, 0.0088, 0.017, bone(par)); n += 1


def spike(rock, name, p, d, L, r, bone, flat=0.7, up=(0, 0, 1.0)):
    """A thorn of horn, four-sided."""
    p, d = np.array(p, float), unit(*d); x = np.cross(d, up); x = unit(*x) if np.linalg.norm(x) > 1e-3 else np.array([1.0, 0, 0]); y = np.cross(d, x)
    pts = [p - d * L * 0.15 + x * r * a * flat + y * r * c for a, c in ((1, 0), (0, 1), (-1, 0), (0, -1))]
    pts += [p + d * L * 0.5 + y * L * 0.03 + x * r * 0.62 * a * flat + y * r * 0.62 * c for a, c in ((1, 0), (0, 1), (-1, 0), (0, -1))] + [p + d * L]
    rock(name, pts, SPIKE, bone, merge=3, wild=0.06)


def add_spines(b, line, rock):
    for i, par in enumerate((14.35, 14.95, 15.55, 16.15, 16.8, 17.5, 18.15)):
        s = line.along(par); q = line.at_skin([0.0, 0.0, 0.0], [s, s - 0.004, s + 0.004], [-0.006, 0.02, 0.02])
        n = unit(*(q[1] - q[0])); t = unit(*(q[2] - q[1]))
        spike(rock, f"spine{i}", q[0], n * 0.75 - t * 0.8, (0.05, 0.06, 0.068, 0.074, 0.074, 0.068, 0.06)[i], 0.0215, BONES[int(par)], flat=0.6, up=np.cross(n, t) + (0.001, 0, 0))


# ---- the head: about nought looking along -Y, then tipped down and set on the neck --------------------------------------
HC, TIP = np.array([0.0, -0.172, 0.583]), math.radians(13)
TURN = np.array([[1, 0, 0], [0, math.cos(TIP), -math.sin(TIP)], [0, math.sin(TIP), math.cos(TIP)]])


def h(p):
    return HC + TURN @ np.array(p, float)


def hp(shape):
    return np.asarray(shape[0], float) @ TURN.T + HC, shape[1]


def unhead(P):
    return (P - HC) @ TURN


def add_head(b, rock):
    st = dict(bone="head")
    def wedge(V):
        V = V.copy(); f = np.clip(-V[:, 1], 0, 1); V[:, 0] *= 1 - 0.22 * f; V[:, 2] *= 1 - 0.1 * f; return V
    b.add("skull", hp(ell((0, 0.022, 0.008), (0.068, 0.088, 0.047), deform=wedge)), BLACK, **st)
    b.add("snout", hp(ell((0, -0.078, 0.002), (0.0455, 0.077, 0.0315), deform=wedge)), BLACK, **st)
    b.add("nose", hp(ell((0.0195, -0.136, 0.015), (0.0165, 0.018, 0.0145))), BLACK, mirror=True, **st)
    b.add("ridge", hp(tube([(0, -0.12, 0.022), (0, -0.05, 0.036), (0, 0.03, 0.05)], [0.012, 0.016, 0.02])), BLACK, **st)
    b.add("brow", hp(tube([(0.021, -0.096, 0.026), (0.047, -0.055, 0.0385), (0.064, 0.0, 0.0425), (0.062, 0.045, 0.036)], [0.0095, 0.0135, 0.013, 0.008])), BLACK, mirror=True, **st)
    b.add("cheek", hp(ell((0.05, 0.026, -0.022), (0.031, 0.05, 0.034))), BLACK, mirror=True, **st)
    # the jaw let down from its hinge, the mouth's flesh between
    b.add("jaw", hp(tube([(0, 0.035, -0.042), (0, -0.035, -0.084), (0, -0.098, -0.108)], [0.046, 0.0365, 0.027])), BLACK, **st)
    b.add("jawside", hp(tube([(0.04, 0.03, -0.045), (0.032, -0.04, -0.075), (0.02, -0.105, -0.096)], [0.021, 0.017, 0.013])), BLACK, mirror=True, **st)
    b.add("maw", hp(ell((0, -0.004, -0.043), (0.042, 0.058, 0.034), rot=(18, 0, 0))), MAW, **st)
    def flesh(P):
        q = unhead(P); x, y, z = q.T
        over = -0.012 - 0.1 * np.clip(y + 0.03, 0, 1); under = -0.052 + 0.5 * (y + 0.035)                      # the palate, and the floor of the jaw
        return inside(z - over, 0.003) * inside(under - z, 0.003) * inside(np.abs(x) - 0.043 - 0.12 * np.clip(y + 0.12, 0, 0.1), 0.003) * inside(y - 0.03, 0.004) * inside(-0.128 - y, 0.004)
    b.paint(flesh, MAW, on=["snout", "jaw", "jawside", "maw", "skull"])
    b.paint(lambda P: (lambda q: inside(-0.006 - 0.35 * np.clip(-0.045 - q[:, 2], 0, 1) - q[:, 1], 0.003))(unhead(P)), BLACK, on=["cheek", "skull", "jaw", "maw"])    # behind the mouth's corner
    b.add("tongue", outward(hp(tube([(0, 0.0, -0.055), (0, -0.045, -0.066), (0, -0.082, -0.08), (0, -0.105, -0.081)], [0.016, 0.0175, 0.014, 0.005], seg=12, per=4))), TONGUE, fuse=False, **st)
    for nm, P, R in (("fang", [(0.0275, -0.118, -0.012), (0.0285, -0.129, -0.04), (0.027, -0.127, -0.07), (0.024, -0.112, -0.099)], [0.0112, 0.0095, 0.0065, 0.0012]), ("lowfang", [(0.02, -0.108, -0.092), (0.0215, -0.115, -0.072), (0.02, -0.108, -0.052)], [0.0072, 0.0055, 0.001]),
                     ("tooth", [(0.0375, -0.078, -0.016), (0.038, -0.083, -0.03), (0.037, -0.079, -0.043)], [0.006, 0.0045, 0.001])):
        b.add(nm, outward(hp(tube(P, R, seg=10, per=4))), FANG, fuse=False, mirror=True, surface="shell", **st)
    # hard plates over the brow and down the snout, so the head has edges
    scute = ("#34343A", "#3E3E45", "#2F2F35")
    for s in (1, -1):
        m = np.array([s, 1, 1.0])
        for i, P in enumerate(([(0.018, -0.1, 0.03), (0.045, -0.066, 0.045), (0.028, -0.055, 0.053), (0.071, -0.022, 0.051), (0.05, 0.0, 0.0655), (0.082, 0.03, 0.05), (0.066, 0.042, 0.056), (0.04, -0.06, 0.028), (0.066, 0.0, 0.034)],
                               [(0.012, 0.0, 0.055), (0.043, 0.004, 0.056), (0.012, 0.05, 0.06), (0.042, 0.052, 0.053), (0.026, 0.025, 0.066), (0.026, 0.03, 0.04)],
                               [(0.07, 0.0, -0.006), (0.078, 0.034, 0.008), (0.083, 0.03, -0.016), (0.074, 0.012, -0.034), (0.074, 0.055, -0.022), (0.055, 0.03, -0.01)])):
            rock(f"plate{i}{s}", [h(np.array(p) * m) for p in P], scute, "head", merge=4, wild=0.08)
    for i, (y, z, w) in enumerate(((-0.118, 0.031, 0.012), (-0.082, 0.039, 0.0145), (-0.045, 0.048, 0.016))):
        rock(f"scute{i}", [h(p) for p in ((w, y, z - 0.004), (-w, y, z - 0.004), (0, y - 0.02, z - 0.002), (0, y + 0.02, z + 0.008), (w * 0.8, y + 0.016, z), (-w * 0.8, y + 0.016, z), (0, y, z - 0.015))], scute, "head", merge=4, wild=0.08)
    # horns: a great pair laid back from the crown, and lesser ones down the cheek
    k = 0
    for p, d, L, r in (((0.04, 0.05, 0.046), (0.3, 1, 0.42), 0.112, 0.019), ((0.062, 0.05, 0.018), (0.62, 1, 0.12), 0.098, 0.0175), ((0.064, 0.04, -0.018), (0.8, 0.85, -0.3), 0.078, 0.0155), ((0.05, 0.036, -0.05), (0.62, 0.7, -0.75), 0.055, 0.0135),
                       ((0.056, 0.0, 0.055), (0.32, 0.75, 0.9), 0.055, 0.013), ((0.022, 0.03, 0.058), (0.1, 0.8, 0.8), 0.045, 0.012)):
        for s in (1, -1):
            m = np.array([s, 1, 1.0]); spike(rock, f"horn{k}", h(np.array(p) * m), TURN @ unit(*(np.array(d) * m)), L, r, "head"); k += 1


# ---- the scimitar: drawn in pixels of the drawing, in a plane both of the game's cameras see broad -------------------------
PX, FOOT = 0.00084, np.array([0.142, 0.366, 0.327])
EX, EZ, EN = unit(0.853, 0.522, 0), np.array([0, 0, 1.0]), unit(0.522, -0.853, 0)


def bp(x, y, off=0.0):
    return FOOT + EX * (x - 782) * PX + EZ * (540 - y) * PX + EN * off


def add_blade(b):
    st = dict(fuse=False, surface="metal")
    rows = [(806, 470, 30), (830, 432, 43), (850, 385, 42), (857, 335, 42.5), (855, 285, 42), (842, 235, 39), (817, 190, 33.5), (783, 152, 25), (742, 123, 15), (706, 106, 6.5), (680, 97, 0.5)]
    L = spline([bp(x, y) for x, y, _ in rows], n=41); q = np.linspace(0, 1, 41); w = np.interp(q, np.linspace(0, 1, 11), [r[2] for r in rows]) * PX
    shp, f, g, s = vane(L, w, w, EN, 0.034)
    # inner half in shade, a bright bevel along the outer edge
    c = np.where((g == 0)[:, None], srgb("#9A9DA4"), srgb("#84878E")) * (0.62 + 0.38 * smoothstep(0.0, 0.35, f))[:, None]
    b.add("blade", shp, None, "tail", tint=c, **st)
    T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); A = np.cross(EN, T); A *= np.sign(A[8] @ EX)
    e = w * np.interp(q, [0, 0.1, 1], [0.2, 0.5, 0.5]); shp, f, g, s = vane(L + A * (w - e + 0.0008)[:, None], e, e, EN, 0.0275)
    b.add("bevel", shp, None, "tail", tint=np.tile(srgb(STEEL), (len(f), 1)) * (0.8 + 0.2 * smoothstep(0.0, 0.25, f))[:, None], **st)
    # the barb on its outer side, the tang of dark steel, a red line up it
    for nm, P, R, col in (("barb", [bp(850, 430), bp(848, 455), bp(842, 472), bp(832, 490)], [0.013, 0.0145, 0.01, 0.001], "#B4B7BD"), ("tang", [bp(783, 548), bp(787, 512), bp(803, 474), bp(826, 434), bp(840, 395)], [0.02, 0.026, 0.028, 0.02, 0.002], STEEL3)):
        b.add(nm, outward(lick(P, R, EN, 0.62)), col, "tail", **st)
    for sg in (1, -1):
        b.add(f"blood{sg}", outward(lick([bp(782, 520, 0.0165 * sg), bp(790, 487, 0.018 * sg), bp(812, 445, 0.0165 * sg), bp(832, 402, 0.0165 * sg), bp(842, 372, 0.016 * sg)], [0.003, 0.0052, 0.005, 0.0036, 0.0008], EN, 0.6)), RED, "tail", fuse=False)
    # the bronze sheath it stands in: a collar, its body, and the long lip that runs up the inner side to a point
    b.add("sheath", outward(tube([bp(800, 602), bp(782, 566), bp(772, 530)], [0.0335, 0.036, 0.0285], seg=16, per=5)), BRONZE, "tail", **st)
    b.add("lip", outward(lick([bp(772, 562), bp(750, 520), bp(738, 478), bp(731, 425)], [0.03, 0.026, 0.016, 0.001], EN, 0.8)), BRONZE, "tail", **st)
    b.add("lipedge", outward(lick([bp(784, 545, 0.012), bp(766, 512, 0.013), bp(748, 474, 0.009), bp(731, 420)], [0.0062, 0.0074, 0.006, 0.001], EN, 0.9)), BRASS, "tail", **st)
    b.add("lipback", outward(lick([bp(784, 545, -0.012), bp(766, 512, -0.013), bp(748, 474, -0.009), bp(731, 421)], [0.0062, 0.0074, 0.006, 0.001], EN, 0.9)), BRASS, "tail", **st)
    ax = unit(*(bp(782, 566) - bp(800, 602)))
    from sculptkit import torus
    b.add("collar", torus(bp(803, 606), ax, 0.032, 0.0072, seg=28, rseg=8), BRASS, "tail", **st)


# ---- the eyes -------------------------------------------------------------------------------------------------------------------
CUT = [(-1.0, -0.62), (-0.5, -0.1), (0.05, 0.34), (0.6, 0.68), (1.0, 0.78), (0.96, 0.1), (0.62, -0.55), (0.05, -0.9), (-0.55, -0.95)]


def look(u, v):
    c = np.tile(srgb(EYE), (len(u), 1)) * (1 - 0.35 * smoothstep(0.1, -0.9, v))[:, None]
    c[((u - 0.1) / 0.15) ** 2 + ((v + 0.2) / 0.62) ** 2 < 1] = srgb(INK)
    c[((u + 0.3) / 0.15) ** 2 + ((v + 0.02) / 0.15) ** 2 < 1] = srgb("#FFD0C8")
    return c


def add_eyes(b):
    k = b.k; n = TURN @ unit(0.8, -0.58, 0.12); p = h((0.0555, -0.047, 0.0165))
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.002), n * (s, 1, 1)) for s in (1, -1)]
    def lay(state):
        lay_eyes(k, state, E, (0.0265, 0.0195), CUT, look, BLACK if state in ("Open", "Fierce") else "#33333A", INK if state in ("Open", "Fierce") else "#E0404A", rimwide=1.24, shut=1.0, line=0.24, rings=32, segs=104)
    k.eye_states(lay)


def scimitail(src, out):
    k = Kit(src, coat="scales"); b = Bird(k); line = Body(); rock = iron.Rocks(k)
    add_body(b, line)
    add_head(b, rock)
    add_marks(b, line)
    add_spines(b, line, rock)
    add_blade(b)
    build_worn(b, ("edge", "gold", "rail", "seam", "spine"), stiff=("edge", "gold", "spine"), voxel=0.0072, smooth=4, band=0.005, wband=0.045)
    add_eyes(b)
    k.export(out)


if __name__ == "__main__":
    scimitail(*args())
