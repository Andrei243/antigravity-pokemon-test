# Reefcolony (No. 2689 of our own, grown from Barbaracle) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/reefcolony.py -- <the export's Reefcolony.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kalos/2689-Reefcolony.jpg): Barbaracle grown into a giant of brown reef rock over
# a frame of deep blue, and its barnacles into nine scowling heads: one striped like a tulip shell on top, one gaping on each
# shoulder, a great and a small one on the breast, one on each thigh and one for each fist, whose fingers hang under it.
# Coral grows on it everywhere: orange brains, tubes of rose and violet, green weed, small white barnacles. (The drawing has a
# third small head on the breast; the brief and the Pokedex count nine, so it is left out.) Measures are shares of its height.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, lathe, sheet, srgb, smoothstep, unit, tri, args, outward, sibling

gl = sibling("glacirune"); ramp = gl.ramp
rm = sibling("regimonolith"); Golem, block, boulder, faced = rm.Golem, rm.block, rm.boulder, rm.faced
cutout = sibling("totemsight").cutout
states = sibling("raitenko").states
lick = sibling("kirinine").lick
stroke = sibling("somnarna").stroke
ease = sibling("aurelias").ease

SIZE = 0.884
ROCK, PALE, DARK = ("#A88C66", "#86694F", "#5A4238"), ("#C6B27C", "#9A805C", "#6B5344"), ("#866A54", "#6A5044", "#46332E")
TEAL, TEALROCK, MOSS = "#2C5068", ("#4A7484", "#33596E", "#203E54"), ("#7F9A74", "#5F7D66", "#40594E")
SHELL, SHELLDK, JAW, JAWDK = "#CDB48C", "#8E6E55", "#E6D3AE", "#A88B6E"
IVORY, SLATE, HOLLOW, CYAN, GLINT = "#EFDDB8", "#6A6B84", "#2B1D1E", "#5FE4E0", "#E2FFFB"
ORANGE, ORANGEDK, ROSE, CORAL, VIOLET, MAGENTA, WEED, WEEDDK = "#F2914E", "#B9502C", "#F0868A", "#EE7F76", "#A46CC8", "#DC6CB4", "#4FA07A", "#2C6E64"


# ==== a head ====================================================================================================================
class Head:
    """A barnacle with a face: a fluted shell whose edge comes down in a scowl over two lit eyes, a fluted jaw with a
    broken rim, dark between. c its middle, f the way it looks, s its radius; gape opens it."""
    all = []

    def __init__(self, c, f, s, bone, up=(0, 0, 1.0), gape=0.0, stripes=None, flutes=9, tones=(SHELL, SHELLDK, JAW, JAWDK)):
        self.c, self.f, self.s, self.bone = np.array(c, float), unit(*f), s, bone; u = np.array(up, float); self.u = unit(*(u - self.f * (u @ self.f))); self.x = np.cross(self.u, self.f) * -1
        self.gape, self.stripes, self.flutes, self.tones = gape, stripes, flutes, tones; self.name = f"h{len(Head.all)}"; Head.all.append(self)

    def at(self, a, e, r):
        """a, e: degrees round from the front and up; r in radii."""
        a, e = np.radians(a), np.radians(e); return self.c + self.s * np.asarray(r)[..., None] * ((np.sin(a) * np.cos(e))[..., None] * self.x + (np.cos(a) * np.cos(e))[..., None] * self.f + np.sin(e)[..., None] * self.u)

    def build(self, b):
        b.add(self.name + "core", ell(self.c, (self.s * 0.84,) * 3, sub=3), HOLLOW, self.bone)
        na = 61; a = np.linspace(-180, 180, na); g = self.gape; A = np.abs(a)
        low = np.interp(A, [0, 10, 24, 50, 78, 110, 180], [-12 + g * 0.9, -5 + g * 0.9, 11 + g * 0.6, 27 + g * 0.4, 6, -22, -40]); v = np.linspace(0.025, 1, 9)
        E = 90 - (90 - low)[:, None] * v[None]; fl = 0.5 + 0.5 * np.cos(np.radians(a * self.flutes))[:, None]
        R = 1.0 + 0.055 * fl * np.sin(math.pi * v[None] * 0.8) + (0.2 * np.exp(-(a / 16) ** 2)[:, None] + 0.07 * np.exp(-((A - 40) / 24) ** 2)[:, None]) * v[None] ** 3
        self.shell(b, "lid", self.at(np.repeat(a[:, None], 9, 1), E, R), fl, v, self.tones[0], self.tones[1], a)
        rim = np.interp(A, [0, 40, 80, 120, 180], [-34 - g, -28 - g * 0.8, -8 - g * 0.2, -4, -4]) + 9 * tri(a / 26.0) * (A < 95); E = -90 + (rim + 90)[:, None] * v[None]; fl = 0.5 + 0.5 * np.cos(np.radians(a * 360 / 26.0 + 180))[:, None]
        R = 0.97 + 0.06 * fl * v[None] + 0.1 * v[None] ** 2 * (A < 100)[:, None]
        self.shell(b, "jaw", self.at(np.repeat(a[:, None], 9, 1), E, R), fl, v, self.tones[2], self.tones[3], a)

    def shell(self, b, nm, G, fl, v, light, dark, a):
        n, m = G.shape[:2]; V, F = sheet(lambda p, q: G, n, m, 0.11 * self.s); t = np.clip(0.25 + 0.75 * fl ** 0.8, 0, 1)[..., None]; w = np.broadcast_to(v[None, :, None], (n, m, 1))
        C = srgb(dark) * (1 - t) + srgb(light) * t; C = np.broadcast_to(C, (n, m, 3)) * (1 - 0.28 * (1 - w))
        if self.stripes and nm == "lid":
            q = (np.cos(np.radians(a * self.flutes)) < -0.1)[:, None, None]; C = np.where(q, srgb(self.stripes), C)
        d = lambda P: np.linalg.norm(P - self.c, axis=1).mean(); k = n * m; I = np.tile(srgb(HOLLOW), (k, 1)); O = C.reshape(-1, 3)
        b.add(self.name + nm, outward((V, F)), None, self.bone, tint=np.vstack([O, I] if d(V[:k]) > d(V[k:]) else [I, O]), fuse=False, surface="shell")

    def eye(self, b, state):
        g = self.gape; at = lambda u, w, l: self.at(np.asarray(u, float), np.asarray(w, float), 0.875 + np.asarray(l, float))
        for s in (1, -1):
            m = lambda P: [(s * (31 + x), y + g * 0.35) for x, y in P]; put = lambda nm, P, l, c, glow=None: b.add(f"{self.name}{nm}{s}", cutout(at, m(P), l, 0.05, 9), c, self.bone, fuse=False, glow=glow)
            if state in ("Open", "Fierce"):
                O = [(-17, -5), (-12, 1.5), (0, 8), (12, 15), (17, 13), (15, 2), (8, -8), (-2, -12), (-12, -10)] if state == "Open" else [(-17, -8), (-8, -3), (4, 3), (16, 9), (14, 0), (6, -8), (-4, -11), (-13, -11)]
                put("iris", O, 0.03, CYAN, CYAN); put("pupil", [(3.6 * math.cos(q) - 1, 6.0 * math.sin(q) - 2.5) for q in np.linspace(0, 2 * math.pi, 9)[:-1]], 0.055, "#123A48"); put("glint", [(5, 1), (9, 5), (10, 1), (7, -2)], 0.055, GLINT, GLINT)
            else:
                L = {"Shut": [[(-16, -2), (0, -8), (16, 0)]], "Smile": [[(-16, -8), (0, 2), (16, -4)]], "Squeeze": [[(-14, -2), (2, 3), (15, 11)], [(-14, -3), (2, -6), (15, -10)]]}[state]
                for i, P in enumerate(L):
                    put(f"line{i}", stroke(P, 5.0), 0.04, CYAN, CYAN)


def add_heads(b):
    S, Q = (SHELL, SHELLDK, JAW, JAWDK), ("#C2A684", "#846450", "#DAC5A2", "#9C8067"); Head.all.clear()
    top = Head((0, -0.085, 0.845), (0, -1, -0.04), 0.112, "head", stripes=SLATE, flutes=11, tones=(IVORY, "#B79F86", IVORY, JAWDK)); top.build(b)
    # the tulip of plates that stands behind the top one's face, broken open above
    a = np.linspace(-180, 180, 73); v = np.linspace(0, 1, 8); A = np.radians(a)[:, None]; tall = 1.0 + 0.09 * tri(a / 60.0) + 0.05 * np.sin(np.radians(a * 5 + 40)); fl = np.abs(np.cos(np.radians(a * 6)))[:, None] ** 0.6
    R = np.interp(v, [0, 0.25, 0.6, 1], [0.118, 0.13, 0.113, 0.062])[None] * (0.93 + 0.09 * fl); Z = 0.79 + (tall[:, None] * 0.212) * v[None]
    G = np.stack([R * np.sin(A), -0.03 - R * 0.95 * np.cos(A) * np.where(np.cos(A) > 0, 0.72, 1.0), Z], -1); V, F = sheet(lambda p, q: G, 73, 8, 0.016); q = (np.cos(np.radians(a * 12 + 60)) < -0.25)[:, None, None]
    C = np.where(q, srgb(SLATE), srgb(IVORY) * (0.72 + 0.28 * fl[..., None])); C = np.broadcast_to(C, (73, 8, 3)).reshape(-1, 3); I = np.tile(srgb("#6A4F44"), (73 * 8, 1)); d = lambda P: np.hypot(P[:, 0], P[:, 1] + 0.03).mean()
    b.add("tulip", outward((V, F)), None, "head", tint=np.vstack([C, I] if d(V[:584]) > d(V[584:]) else [I, C]), fuse=False, surface="shell"); b.add("tulipin", ell((0, -0.02, 0.9), (0.075, 0.07, 0.05), sub=3), "#5A4038", "head")
    for s, m in ((1, "R"), (-1, "L")):
        Head((0.292 * s, -0.045, 0.742), (0.78 * s, -0.62, 0.1), 0.083, "body", gape=22, tones=S).build(b)
        Head((0.205 * s, -0.148, 0.355), (0.42 * s, -0.9, 0.0), 0.05, "leg" + m, tones=Q).build(b)
        Head((0.392 * s, -0.12, 0.318), (0.16 * s, -0.95, -0.3), 0.083, "arm" + m, up=(0.25 * s, -0.2, 1), tones=S).build(b)
    Head((-0.07, -0.205, 0.628), (0.02, -1, -0.02), 0.085, "body", tones=S).build(b)
    Head((0.098, -0.185, 0.592), (0.3, -0.95, 0.0), 0.053, "body", stripes="#8E7664", tones=Q).build(b)


# ==== the rock ==================================================================================================================
def add_frame(b):
    b.add("core", ell((0, 0.015, 0.6), (0.2, 0.145, 0.18)), TEAL, "body"); b.add("hips", ell((0, 0.0, 0.4), (0.135, 0.105, 0.09)), TEAL, "body"); b.add("nape", tube([(0, 0, 0.72), (0, -0.03, 0.8)], [0.1, 0.09]), TEAL, "body")
    b.add("upper", tube([(0.2, 0.0, 0.66), (0.288, 0.005, 0.57), (0.33, -0.01, 0.49)], [0.085, 0.074, 0.07]), TEAL, "arm{s}", mirror=True); b.add("lower", tube([(0.33, -0.01, 0.49), (0.36, -0.05, 0.4), (0.382, -0.085, 0.33)], [0.075, 0.08, 0.062]), TEAL, "arm{s}", mirror=True)
    b.add("thigh", tube([(0.1, 0.0, 0.4), (0.168, -0.02, 0.3), (0.185, -0.02, 0.2)], [0.105, 0.098, 0.085]), TEAL, "leg{s}", mirror=True); b.add("shin", tube([(0.185, -0.015, 0.2), (0.198, 0.0, 0.11), (0.2, -0.005, 0.07)], [0.085, 0.082, 0.07]), TEAL, "leg{s}", mirror=True)


def add_rock(b):
    st, pr = b.stone, b.pair; n = 0
    for c, h, rot, tones, kind in (((0, 0.03, 0.735), (0.2, 0.15, 0.085), (0, 0, 0), ROCK, 26), ((0.0, 0.11, 0.65), (0.2, 0.085, 0.15), (8, 0, 0), DARK, 30), ((-0.105, -0.125, 0.675), (0.115, 0.07, 0.075), (-8, 6, 0), PALE, 20), ((0.105, -0.125, 0.675), (0.115, 0.07, 0.075), (-8, -6, 0), ROCK, 20),
                                   ((-0.1, -0.125, 0.575), (0.105, 0.072, 0.062), (6, 0, 0), PALE, 20), ((0.1, -0.125, 0.575), (0.105, 0.072, 0.062), (6, 0, 0), PALE, 20), ((0, -0.115, 0.49), (0.135, 0.062, 0.045), (0, 0, 0), ROCK, 20), ((0.01, -0.105, 0.428), (0.115, 0.055, 0.04), (0, 0, 0), DARK, 18), ((0, 0.1, 0.51), (0.165, 0.07, 0.075), (0, 0, 0), ROCK, 22), ((0, -0.09, 0.375), (0.07, 0.052, 0.045), (0, 0, 0), TEALROCK, 16)):
        st(f"rock{n}", boulder(c, h, rot, seed=11 + n, n=kind), tones, "body", seed=n); n += 1
    for c, h, rot, tones in (((-0.1, 0.13, 0.72), (0.1, 0.06, 0.075), (0, 0, 0), ROCK), ((0.1, 0.135, 0.7), (0.105, 0.06, 0.08), (0, 0, 0), ROCK), ((0.0, 0.155, 0.6), (0.11, 0.055, 0.075), (0, 0, 0), ROCK), ((0.0, 0.1, 0.42), (0.1, 0.045, 0.045), (0, 0, 0), TEALROCK)):
        st(f"rock{n}", boulder(c, h, rot, seed=11 + n, n=20), tones, "body", seed=n); n += 1
    pr("calf", lambda s, q: boulder((0.2 * s, 0.062, 0.12), (0.06, 0.04, 0.065), (0, 0, 0), seed=q, n=18), TEALROCK, "leg{s}", 90); pr("ham", lambda s, q: boulder((0.175 * s, 0.07, 0.28), (0.066, 0.045, 0.075), (0, 0, 0), seed=q, n=18), TEALROCK, "leg{s}", 92); pr("arch", lambda s, q: boulder((0.31 * s, 0.05, 0.575), (0.05, 0.05, 0.065), (0, 16 * s, 0), seed=q, n=18), TEALROCK, "arm{s}", 94); pr("flank", lambda s, q: boulder((0.335 * s, -0.055, 0.53), (0.042, 0.045, 0.04), (0, 16 * s, 0), seed=q, n=16), TEALROCK, "arm{s}", 96)
    pr("shoulder", lambda s, q: boulder((0.268 * s, -0.005, 0.655), (0.1, 0.108, 0.082), (0, 10 * s, 0), seed=q, n=24), ROCK, "body", 31)
    pr("shoulderlow", lambda s, q: boulder((0.29 * s, -0.02, 0.6), (0.082, 0.09, 0.04), (0, 8 * s, 0), seed=q, n=20), MOSS, "body", 33)
    pr("elbow", lambda s, q: boulder((0.352 * s, 0.035, 0.505), (0.052, 0.055, 0.045), (0, 0, 0), seed=q, n=16), PALE, "arm{s}", 35)
    pr("fore", lambda s, q: boulder((0.372 * s, -0.045, 0.44), (0.082, 0.092, 0.092), (-14, 10 * s, 0), seed=q, n=26), ROCK, "arm{s}", 38)
    pr("wrist", lambda s, q: boulder((0.402 * s, -0.03, 0.37), (0.064, 0.075, 0.05), (0, 0, 0), seed=q, n=18), MOSS, "arm{s}", 42)
    pr("thighrock", lambda s, q: boulder((0.176 * s, -0.04, 0.318), (0.108, 0.098, 0.108), (0, -10 * s, 0), seed=q, n=24), ROCK, "leg{s}", 45)
    pr("knee", lambda s, q: boulder((0.186 * s, -0.104, 0.218), (0.058, 0.044, 0.056), (0, 0, 0), seed=q, n=18), PALE, "leg{s}", 47)
    pr("shinrock", lambda s, q: boulder((0.2 * s, -0.032, 0.125), (0.1, 0.082, 0.08), (0, 0, 0), seed=q, n=22), ROCK, "leg{s}", 51)
    pr("sole", lambda s, q: boulder((0.204 * s, -0.02, 0.05), (0.092, 0.092, 0.05), (0, 0, 0), seed=q, n=20), DARK, "leg{s}", 54)
    for i, (dx, r) in enumerate(((-0.06, 0.034), (0.002, 0.04), (0.066, 0.034))):
        pr(f"toe{i}", lambda s, q, dx=dx, r=r: boulder(((0.206 + dx) * s, -0.118 + 5 * dx * dx, r * 0.86), (r, r * 1.12, r * 0.9), (0, 0, 0), seed=q, n=16), DARK, "leg{s}", 60 + i)
    # the fists: three fingers of two stones under the shell, a thumb on the inner side
    for i, (dx, dy) in enumerate(((-0.036, -0.012), (0.008, -0.022), (0.05, -0.008))):
        pr(f"finger{i}", lambda s, q, dx=dx, dy=dy: boulder(((0.395 + dx) * s, -0.158 + dy, 0.246), (0.0235, 0.026, 0.034), (14, 0, 0), seed=q, n=14), DARK, "arm{s}", 70 + i); pr(f"tip{i}", lambda s, q, dx=dx, dy=dy: hull(np.array([((0.395 + dx) * s + x, -0.158 + dy + y, z) for x, y, z in ((-0.015, -0.016, 0.232), (0.015, -0.016, 0.232), (0.017, 0.018, 0.23), (-0.017, 0.018, 0.23), (-0.0175, 0.0, 0.212), (0.0175, 0.0, 0.212), (-0.007, 0.01, 0.182), (0.007, 0.01, 0.182))]), merge=8), ROCK, "arm{s}", 75 + i)
    pr("thumb", lambda s, q: boulder((0.31 * s, -0.115, 0.28), (0.026, 0.03, 0.042), (0, 14 * s, 0), seed=q, n=14), DARK, "arm{s}", 80); pr("thumbtip", lambda s, q: boulder((0.304 * s, -0.128, 0.226), (0.02, 0.023, 0.032), (0, -8 * s, 0), seed=q, n=14), ROCK, "arm{s}", 82)


# ==== what grows on it ==========================================================================================================
class Garden:
    """Coral set on the stones: every growth stands where a ray from outside meets them, along the way the stone faces."""

    def __init__(self, b):
        self.b = b; V, F, n = [], [], 0
        for p in b.k.parts:
            q = b.back(p["V"]); V.append(q); F += [[i + n for i in f] for f in p["F"]]; n += len(q)
        self.tree = BVHTree.FromPolygons(np.vstack(V).tolist(), F); self.n = 0

    def seat(self, c, d, up=0.0):
        d = unit(*d); h = self.tree.ray_cast(Vector(np.array(c, float) + d * 0.4), Vector(-d))
        if h[0] is None:
            h = self.tree.find_nearest(Vector(np.array(c, float)))
        n = unit(*(np.array(h[1]) * 0.55 + d * 0.45 + np.array([0, 0, up]))); self.n += 1; return np.array(h[0]), n, *self.axes(n)

    @staticmethod
    def axes(n):
        x = np.cross((0, 0, 1.0), n); x = unit(*x) if np.linalg.norm(x) > 0.05 else np.array([1.0, 0, 0]); return x, np.cross(n, x)

    def brain(self, c, d, r, bone, tones=(ORANGE, ORANGEDK)):
        p, n, x, y = self.seat(c, d); M = np.stack([x, y, n], 1); V, F = ell((0, 0, 0), (1, 1, 1)); w = np.sin(8.5 * V[:, 0] + 2.6 * np.sin(5 * V[:, 1] + self.n)) * np.sin(8.5 * V[:, 1] + 2.6 * np.sin(5 * V[:, 0] + 2 * V[:, 2])) + 0.5 * np.sin(9 * V[:, 2] + 3 * np.sin(4 * V[:, 0]))
        q = np.exp(-(w / 0.2) ** 2); P = V * (1.0 - 0.06 * q)[:, None] * (r, r * 0.94, r * 0.72); C = srgb(tones[0]) * (1 - q[:, None]) + srgb(tones[1]) * q[:, None]; C = C * (0.72 + 0.28 * smoothstep(-0.4, 0.6, V[:, 2]))[:, None]
        self.b.add(f"brain{self.n}", outward((P @ M.T + p + n * r * 0.2, F)), None, bone, tint=C, fuse=False, surface="skin")

    def tubes(self, c, d, L, r, colour, bone, count=4, wide=0.5, up=0.4):
        p, n, x, y = self.seat(c, d, up)
        for i in range(count):
            a = 2 * math.pi * i / count + self.n; o = (x * math.cos(a) + y * math.sin(a)) * (0 if count == 1 else 1); e = unit(*(n + o * wide)); l = L * (1.0, 0.72, 0.86, 0.6, 0.8)[i % 5]
            V, F = lathe(p + o * r * 1.15 - n * r * 0.4, e, [(0, 0), (r * 0.8, 0), (r * 0.86, l * 0.5), (r * 1.08, l), (r * 0.74, l * 1.01), (r * 0.62, l * 0.86), (0, l * 0.84)], seg=10); t = np.clip((V - p) @ e / l, 0, 1); deep = np.linalg.norm(np.cross(V - p - o * r * 1.15, e), axis=1) < r * 0.7
            C = ramp(t, [(0, colour), (1, colour)]) * (0.62 + 0.46 * t)[:, None]; C[deep & (t > 0.3)] *= 0.35; self.b.add(f"tube{self.n}_{i}", (V, F), None, bone, tint=np.clip(C, 0, 1), fuse=False, surface="skin")

    def weed(self, c, d, L, bone, count=4, r=0.0095):
        p, n, x, y = self.seat(c, d, 0.9)
        for i in range(count):
            q = (i - (count - 1) / 2) / max(count / 2, 1); e = unit(*(n + x * q * 0.8)); l = L * (1 - 0.35 * abs(q)); o = p + x * q * r * 2.6 - n * 0.006; s = x * (0.13 if i % 2 else -0.13) * l
            V, F = lick([o, o + e * l * 0.35 + s, o + e * l * 0.7 - s * 0.8, o + e * l + s], [r, r * 1.15, r, r * 0.45], y, 0.6); self.b.add(f"weed{self.n}_{i}", (V, F), None, bone, tint=ramp(np.clip((V - p) @ e / l, 0, 1), [(0, WEEDDK), (0.6, WEED), (1, "#7CC494")]), fuse=False, surface="leaf")

    def crust(self, c, d, r, bone, colour=CORAL):
        p, n, x, y = self.seat(c, d); rs = np.random.RandomState(self.n)
        for i in range(7):
            a = 2.4 * i; o = (x * math.cos(a) + y * math.sin(a)) * r * 0.36 * math.sqrt(i); V, F = ell(p + o, np.array([1, 1, 1]) * r * (0.42 - 0.025 * i), sub=2); self.b.add(f"crust{self.n}_{i}", outward((V, F)), None, bone, tint=np.tile(srgb(colour) * (1.0 - 0.16 * (i % 3)), (len(V), 1)), fuse=False, surface="skin")

    def cups(self, c, d, r, bone, count=3):
        for i in range(count):
            a = 2.2 * i + self.n; x, y = self.axes(unit(*d)); p, n, _, _ = self.seat(np.array(c, float) + (x * math.cos(a) + y * math.sin(a)) * r * 1.5 * (0 if count == 1 else 1), d); q = r * (1, 0.8, 0.66, 0.74)[i % 4]
            self.b.add(f"cup{self.n}", lathe(p - n * q * 0.3, n, [(0, 0), (q, 0), (q * 0.62, q * 1.15), (q * 0.36, q * 1.15), (0, q * 0.7)], seg=9), "#C4AEA2", bone, fuse=False, surface="shell"); self.b.add(f"cupin{self.n}", outward(ell(p + n * q * 0.72, (q * 0.36,) * 3, sub=1)), "#8C7870", bone, fuse=False)


def add_garden(b):
    g = Garden(b); F, B = (0, -1, 0.15), (0, 1, 0.1)
    g.brain((-0.145, 0, 0.735), (-0.25, -1, 0.35), 0.05, "body"); g.brain((-0.095, 0, 0.465), (-0.2, -1, 0.1), 0.043, "body"); g.brain((0.375, -0.03, 0.455), (0.75, -0.75, 0.15), 0.052, "armR"); g.brain((-0.2, 0, 0.115), (-0.35, -1, 0.3), 0.042, "legL"); g.brain((0.12, 0, 0.75), (0.25, 1, 0.5), 0.045, "body"); g.brain((-0.095, 0, 0.665), B, 0.05, "body", (MAGENTA, "#7E4AA0")); g.brain((0.02, 0, 0.5), B, 0.032, "body")
    g.tubes((0.09, 0, 0.71), (0.1, -1, 0.5), 0.075, 0.0145, VIOLET, "body", 3); g.tubes((0.205, 0, 0.64), (0.35, -1, 0.25), 0.085, 0.0165, ROSE, "body", 4); g.tubes((0.12, 0, 0.475), (0.35, -1, 0.3), 0.075, 0.0155, MAGENTA, "body", 4)
    g.tubes((0.4, 0.0, 0.485), (0.6, 0.1, 1), 0.115, 0.0185, VIOLET, "armR", 4, 0.4); g.tubes((-0.385, -0.03, 0.485), (-0.4, -0.5, 1), 0.095, 0.0175, ROSE, "armL", 4, 0.5); g.tubes((0.235, 0, 0.12), (0.5, -1, 0.3), 0.075, 0.0155, VIOLET, "legR", 4); g.tubes((-0.24, 0.02, 0.1), (-1, 0.4, 0.3), 0.06, 0.014, VIOLET, "legL", 3)
    g.tubes((-0.33, 0, 0.6), (-1, -0.35, 0.1), 0.05, 0.0135, VIOLET, "body", 3, 0.7, 0.1); g.tubes((0.345, 0, 0.62), (1, -0.1, 0.1), 0.055, 0.0135, ORANGE, "body", 3, 0.7, 0.1); g.tubes((0.075, 0.03, 0.8), (0.4, 0.2, 1), 0.075, 0.014, MAGENTA, "body", 3)
    g.tubes((0.0, 0, 0.7), B, 0.075, 0.0165, VIOLET, "body", 4); g.tubes((0.13, 0, 0.6), B, 0.06, 0.018, ORANGE, "body", 5, 0.7); g.tubes((-0.2, 0, 0.09), B, 0.06, 0.0145, MAGENTA, "legL", 3); g.tubes((0.2, 0, 0.09), B, 0.06, 0.0145, VIOLET, "legR", 3)
    g.weed((-0.165, 0.02, 0.79), (-0.5, -0.1, 1), 0.125, "body", 5, 0.0115); g.weed((0.175, 0.03, 0.79), (0.5, 0.0, 1), 0.15, "body", 5, 0.0125); g.weed((0.045, 0, 0.44), F, 0.075, "body", 4); g.weed((-0.16, 0, 0.47), (-0.7, -1, 0.2), 0.08, "body", 3); g.weed((0.435, -0.03, 0.41), (1, -0.4, 0.2), 0.08, "armR", 4); g.weed((-0.43, -0.03, 0.42), (-1, -0.4, 0.2), 0.07, "armL", 3)
    g.weed((0.165, 0, 0.13), F, 0.085, "legR", 4); g.weed((-0.165, 0, 0.13), F, 0.09, "legL", 4); g.weed((-0.05, 0, 0.59), B, 0.075, "body", 4); g.weed((0.16, 0, 0.7), B, 0.08, "body", 4)
    g.crust((0.215, 0, 0.7), (0.3, -1, 0.3), 0.052, "body"); g.crust((-0.24, 0, 0.67), (-0.3, -1, 0.2), 0.048, "body"); g.crust((0.095, 0, 0.44), (0.3, -1, 0.1), 0.04, "body"); g.crust((-0.375, 0, 0.49), (-0.3, -0.8, 0.8), 0.042, "armL"); g.crust((0.225, 0, 0.085), (0.4, -1, 0.3), 0.042, "legR"); g.crust((0.1, 0, 0.48), B, 0.045, "body"); g.crust((-0.235, 0, 0.075), (-0.8, -0.6, 0.2), 0.036, "legL")
    for c, d, r, bone, n in (((0.075, 0, 0.775), (0.3, -1, 0.7), 0.021, "body", 4), ((-0.08, 0, 0.775), (-0.3, -1, 0.7), 0.017, "body", 3), ((0.27, 0, 0.6), (0.4, -1, 0.1), 0.0145, "body", 4), ((-0.27, 0, 0.6), (-0.4, -1, 0.1), 0.0145, "body", 4), ((-0.35, 0, 0.42), (-0.2, -1, 0.2), 0.0135, "armL", 3), ((0.13, 0, 0.35), F, 0.0135, "legR", 3), ((-0.14, 0, 0.3), F, 0.0135, "legL", 3),
                             ((0.0, 0, 0.77), (0, 1, 0.5), 0.024, "body", 4), ((0.12, 0, 0.53), B, 0.02, "body", 4), ((0.4, 0.02, 0.42), (0.7, 0.8, 0), 0.017, "armR", 3), ((-0.4, 0.02, 0.42), (-0.7, 0.8, 0), 0.017, "armL", 3), ((0.0, 0, 0.65), F, 0.013, "body", 2)):
        g.cups(c, d, r, bone, n)


def reefcolony(src, out):
    k = Kit(src, coat="shell"); b = Golem(k, SIZE)
    add_frame(b); add_rock(b); add_garden(b); add_heads(b)
    ob = b.build(voxel=0.0165, smooth=3, band=0.004, wband=0.03); ease(ob, {"arm": 0.55})
    def lay(state):
        for h in Head.all:
            h.eye(b, state)
    states(b, lay)
    import bpy
    for o in bpy.data.objects:                                                     # the fists' eyes follow their eased arms
        if o.type == "MESH" and o.name.startswith("eyes."):
            ease(o, {"arm": 0.55})
    k.export(out)


if __name__ == "__main__":
    reefcolony(*args())
