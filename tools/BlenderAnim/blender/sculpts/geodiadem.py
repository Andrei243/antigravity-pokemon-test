# Geodiadem (No. 2970 of our own, grown from Glimmora) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/geodiadem.py -- <the export's Geodiadem.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2970-Geodiadem.jpg), its places in the drawing's own pixels, its depth
# from the side view of the three-view sheet: Glimmora's closed bud has opened into a floating lotus: a bust of black rock
# with a hooked brow and four lit eyes a side, a crown of small pink crystals on it, round its waist one ring of navy
# petals that rise and a second, wider ring of violet ones that spread and fall, every tip lit pink, slabs of raw rock
# among them, and under it a root of hanging stone with violet tendrils and the splinters it sheds.
# Shared through sibling("geodiadem"): `Gem.petal` (a six-sided crystal between two places whose colour runs along it, its
# tip a lit piece of its own), `slabrock` (a rough blade of rock between two places).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, facets, srgb, unit, spline, smoothstep, outward, sibling, args

ho = sibling("hoarsteed")
Bird, ramp, cutout, so, tone, cut = ho.Bird, ho.ramp, ho.cutout, ho.so, ho.tone, ho.cut
lick, states = sibling("kirinine").lick, sibling("raitenko").states

NAVY = [(0, "#1F1B4E"), (0.4, "#2B2870"), (0.62, "#4A3594"), (0.76, "#A040B8")]
VIOLET = [(0, "#3A2660"), (0.35, "#5C3D8E"), (0.62, "#7A4FAC"), (0.76, "#C04CC0")]
CROWN = [(0, "#4E2A80"), (0.3, "#7C3A9E"), (0.6, "#C04CB0"), (0.76, "#E06CC8")]
TIP = [(0.76, "#EE4CC4"), (0.88, "#FF70D2"), (1.0, "#FFB4EA")]
ROCK, ROCK2, ROCK3 = ("#2C2B32", "#4A4952", "#18171C"), ("#33323A", "#53525B", "#1D1C21"), ("#352B31", "#574850", "#1E181C")
ROOT = ("#54307C", "#8450B4", "#341C50")
INK, DIM, LIT = "#121016", "#B84AA8", (1.0, 0.18, 0.62)
Q, TURN = 0.00087, math.radians(14)


def D(X, Y, w=0.0):
    """A place: X and Y the drawing's pixels from its middle line and its top, w how far behind the middle in pixels."""
    return np.array([X * Q, w * Q, 0.097 + (982 - Y) * Q])


class Gem(Bird):
    """The kit with the whole flower turned a little toward the front camera."""

    def out(self, V):
        V = np.asarray(V, float); c, s = math.cos(TURN), math.sin(TURN); return np.stack([c * V[..., 0] - s * V[..., 1], c * V[..., 1] + s * V[..., 0], V[..., 2]], -1)

    def back(self, V):
        V = np.asarray(V, float); c, s = math.cos(TURN), math.sin(TURN); return np.stack([c * V[..., 0] + s * V[..., 1], c * V[..., 1] - s * V[..., 0], V[..., 2]], -1)

    def petal(self, name, a, z, w, stops, bone="body", thick=0.42, seed=0, wide=0.52, lit=0.76, face=None, glow=True, tip=None, sharp=0.62):
        """A crystal from a to z, w wide: six long faces, each flat and of its own light, dark at the root, its tip lit."""
        a, z = np.array(a, float), np.array(z, float); L = np.linalg.norm(z - a); d = (z - a) / L; rs = np.random.RandomState(seed)
        n = np.array(face if face is not None else (a * (0, 0, 0) + (0, 0, 1.0)), float); n = n - d * (n @ d); n = unit(*n) if np.linalg.norm(n) > 0.05 else unit(*np.cross(d, (1, 0.1, 0))); x = np.cross(d, n)
        J = [(1, 0), (0.42, 1), (-0.36, 1), (-1, 0), (-0.42, -1), (0.36, -1)]; J = [(u + rs.uniform(-0.08, 0.08), v) for u, v in J]
        wd = lambda s: np.interp(s, [0, 0.2, wide, 0.8, 1], [0.5, 0.82, 1.0, sharp, 0.0]); P = lambda s, j: a + d * L * s + (x * J[j][0] + n * J[j][1] * thick) * w * wd(s) * (1 if s < 1 else 0)
        light = unit(0.3, -0.5, 0.81)
        for part, S in (("", [0, 0.2, 0.36, wide, 0.66, lit]), ("tip", [lit, 0.8, 0.88, 1.0])):
            V, F, C = [], [], []
            for j in range(6):
                j1 = (j + 1) % 6; m = np.cross(P(0.4, j1) - P(0.4, j), d); m = unit(*m); m = m * np.sign(m @ (P(0.4, j) + P(0.4, j1) - 2 * (a + d * L * 0.4))); g = 0.72 + 0.62 * np.clip(m @ light * 0.5 + 0.5, 0, 1) + rs.uniform(-0.05, 0.05)
                for s0, s1 in zip(S, S[1:]):
                    q = [P(s0, j), P(s0, j1)] + ([P(s1, j1), P(s1, j)] if s1 < 1 else [P(1.0, 0)]); o = len(V); V += q; F.append(list(range(o, o + len(q))))
                    c = ramp(np.array([s0, s0] + [s1] * (len(q) - 2)), (tip or TIP) if part else stops); C += list(np.clip(c * (g if not part else 0.86 + 0.22 * (g - 0.72) / 0.62), 0, 1))
            for s, r in ((S[0], 1), (S[-1], 0)):
                if s < 1:
                    o = len(V); V += [P(s, j) for j in range(6)]; F.append(list(range(o, o + 6))[::-1 if r else 1]); C += list(ramp(np.full(6, s), (tip or TIP) if part else stops) * 0.8)
            V, F = np.array(V), F; mid = V.mean(0); G = []
            for f in F:                                                       # each face looks away from the crystal's own middle
                k = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); G.append(f if k @ (V[f].mean(0) - mid) >= 0 else f[::-1])
            self.add(name + part, (V, G), None, bone, tint=np.array(C), fuse=False, surface="shell", glow=LIT if part and glow else None)


def slabrock(b, name, a, z, w, tones, bone="body", seed=0, thick=0.4, face=(0, 0, 1.0), point=0.12, vary=0.1):
    """A rough blade of rock from a to z: a jagged outline, split along its middle."""
    a, z = np.array(a, float), np.array(z, float); L = np.linalg.norm(z - a); d = (z - a) / L; n = np.array(face, float); n = n - d * (n @ d); n = unit(*n) if np.linalg.norm(n) > 0.05 else unit(*np.cross(d, (1, 0.1, 0))); x = np.cross(d, n); rs = np.random.RandomState(seed); P = []
    for s, h in ((0.0, 0.62), (0.3, 0.95), (0.62, 0.92), (0.86, 0.5), (1.0, point)):
        for u in (-1, 1):
            j = rs.uniform(0.82, 1.12); P.append(a + d * L * (s + rs.uniform(-0.05, 0.05) * (s > 0)) + x * w * h * u * j)
        P.append(a + d * L * s + n * w * thick * h * rs.uniform(0.8, 1.15) + x * w * 0.25 * rs.uniform(-1, 1)); P.append(a + d * L * s - n * w * thick * h * rs.uniform(0.7, 1.0))
    cut(b, name, hull(P, merge=4), tones, bone, seed=seed, vary=vary)


# --- the flower --------------------------------------------------------------------------------------------------------------
WAIST = 552                                                                       # the height the petals leave the body at


def add_petals(b):
    def put(kind, i, X, Y, w, half, stops=None, dip=0, r=86):
        z = D(X, Y, w); h = np.array([X, w * 1.15]); h = h / max(np.linalg.norm(h), 1e-6) * r; a = D(h[0], WAIST - dip, h[1] * 0.85); f = (0, 0, 1.0) if abs(Y - WAIST) < 230 else (-X, -w * 1.0, 60)
        if stops is None:
            slabrock(b, f"{kind}{i}", a, z, half * 1.25 * Q, ROCK3 if i % 2 else ROCK, seed=40 + i, face=f)
        else:
            b.petal(f"{kind}{i}", a, z, half * 1.32 * Q, stops, seed=i, face=f)
    # the first ring, navy, that rises round the bust
    for i, (X, Y, w, h) in enumerate(((-52, 392, -206, 46), (74, 378, -198, 46), (-158, 372, -172, 43), (172, 336, -142, 44), (-222, 360, -140, 40), (236, 290, -84, 42), (-244, 284, -78, 42), (128, 222, 96, 44), (-168, 218, 88, 44), (-20, 236, 176, 46), (190, 330, 176, 42), (-196, 330, 176, 42), (84, 372, 236, 44), (-70, 376, 236, 44))):
        put("navy", i, X, Y, w, h, NAVY, dip=-24)
    # the second, violet, wider, that spreads and falls
    for i, (X, Y, w, h) in enumerate(((-150, 712, -186, 50), (86, 726, -200, 50), (232, 606, -184, 46), (-262, 720, -92, 44), (204, 716, -84, 42), (-392, 652, -36, 50), (362, 656, -44, 50), (-418, 430, 0, 50), (424, 430, 0, 50), (-332, 222, 66, 56), (376, 214, 66, 58), (-250, 640, 170, 46), (250, 640, 170, 46), (-90, 712, 190, 48), (96, 706, 196, 48), (-300, 440, 186, 46), (300, 440, 186, 46))):
        put("violet", i, X, Y, w, h, NAVY if i in (0, 1, 2) else VIOLET, dip=0)
    # raw rock between them
    for i, (X, Y, w, h) in enumerate(((-326, 322, -26, 46), (-304, 468, -140, 48), (-228, 214, 112, 50), (242, 186, 104, 56), (318, 332, -26, 48), (276, 462, -148, 50), (-268, 300, 170, 50), (282, 320, 170, 50), (0, 300, 214, 50))):
        put("rock", i, X, Y, w, h, dip=6)


def add_bust(b):
    HEADC, R = D(0, 268, -26), np.array((120, 104, 82)) * Q
    b.add("skull", ell(HEADC, R, deform=facets(22, 0.55, 5, keep_front=0.25, depth=(0.86, 1.0))), "#26252C", "head"); b.add("chest", ell(D(0, 450, 0), np.array((118, 100, 140)) * Q), "#212026", "body"); b.add("rootcore", ell(D(0, 660, 0), np.array((96, 80, 130)) * Q), "#212026", "body")
    return HEADC, R


def add_rocks(b):
    # the collar: upright slabs shoulder to shoulder, lower before the face
    for i, (az, r, top, w) in enumerate(((-6, 128, 356, 50), (30, 130, 352, 52), (-40, 128, 350, 48), (62, 132, 318, 48), (-70, 130, 310, 48), (98, 130, 262, 50), (-104, 130, 262, 50), (136, 122, 276, 52), (-140, 122, 276, 52), (180, 118, 262, 56))):
        a = math.radians(az); o = np.array([math.sin(a), -math.cos(a) * 0.9]); P, _ = ell(D(o[0] * r * 0.92, (top + 560) / 2, o[1] * r * 0.92), np.array((w * 1.25, 46, (560 - top) / 2 * 1.12)) * Q, rot=(0, (i * 37 % 13) - 6, az), deform=facets(13, 1.0, 70 + i, depth=(0.72, 0.98)), sub=3)
        cut(b, f"collar{i}", hull(P, merge=7), ROCK2 if i % 3 else ROCK, "body", seed=70 + i, vary=0.09)
    # the hooked brow between the eyes, a ridge over each side, stones at the temples
    F = lambda x, y, w: D(x, y, w); f = -26 - 100
    cut(b, "beak", hull([F(-34, 236, f + 10), (F(34, 236, f + 10)), F(-22, 262, f - 12), F(22, 262, f - 12), F(-10, 300, f - 16), F(10, 300, f - 16), F(0, 330, f - 6), F(0, 262, f - 24), F(-20, 250, f + 40), F(20, 250, f + 40)]), ROCK2, "head", seed=1, vary=0.08)
    cut(b, "ridge", hull([F(22, 244, f + 6), F(30, 262, f - 4), F(70, 256, f + 16), F(104, 258, f + 60), (F(98, 238, f + 62)), F(60, 236, f + 24), F(60, 246, f + 60)]), ROCK2, "head", seed=2, vary=0.08, mirror=True)
    cut(b, "temple", hull([F(106, 262, f + 66), F(118, 300, f + 80), F(104, 340, f + 66), F(120, 280, f + 130), F(116, 330, f + 130), F(90, 300, f + 120), F(98, 340, f + 50)]), ROCK, "head", seed=3, vary=0.08, mirror=True)
    # the root: stone that hangs in long splinters, boulders at its shoulders
    for i, (X, w, top, tip, h) in enumerate(((-30, -40, 610, 866, 44), (60, -50, 600, 832, 44), (12, 20, 620, 918, 40), (-92, -34, 600, 794, 46), (112, -20, 600, 850, 38), (-60, 50, 600, 850, 44), (72, 56, 600, 870, 42), (-150, 0, 588, 752, 48), (156, 6, 588, 748, 50), (-110, 80, 590, 770, 46), (118, 84, 590, 776, 46), (0, 100, 590, 800, 48), (-6, -96, 590, 742, 40))):
        slabrock(b, f"hang{i}", D(X * 1.02, top, w * 1.02), D(X * 0.72, tip, w * 0.7), h * Q, (ROCK, ROCK2, ROCK3)[i % 3], seed=100 + i, face=(X + 0.1, w + 0.1, 0), point=0.1, thick=0.7)
    for i, (X, Y, w, L, h) in enumerate(((-34, 868, -20, 104, 22), (46, 896, -8, 46, 17), (4, 920, 12, 62, 14))):
        slabrock(b, f"shard{i}", D(X, Y, w), D(X + (26, 10, 8)[i], Y + L, w), h * Q, ROCK2, seed=120 + i, point=0.1, thick=0.75)
    # violet tendrils that have grown through it
    for i, (P, r) in enumerate((([(-118, 720, -46), (-128, 770, -52), (-140, 810, -50), (-160, 844, -48)], 11), ([(-116, 730, -44), (-110, 800, -54), (-96, 850, -54), (-88, 904, -50)], 13), ([(-108, 760, -46), (-90, 810, -56), (-72, 852, -56)], 9), ([(118, 690, -52), (128, 760, -62), (146, 830, -60), (112, 912, -56)], 13), ([(124, 740, -54), (156, 780, -60), (186, 812, -56)], 10), ([(136, 790, -58), (158, 830, -58), (160, 860, -56)], 8),
                                ([(-40, 690, -92), (-22, 740, -98), (-8, 790, -92)], 10), ([(62, 690, -88), (58, 760, -92), (44, 822, -84)], 11), ([(-90, 700, 84), (-106, 780, 90), (-96, 860, 84)], 12), ([(92, 700, 86), (110, 770, 92), (128, 840, 86)], 12), ([(6, 700, 110), (-10, 780, 112), (10, 850, 100)], 11))):
        V, F = lick([D(*p) for p in P], r * Q * np.interp(np.linspace(0, 1, len(P)), [0, 0.4, 1], [1.1, 1, 0.12]), (0.3, 1, 0), 0.7); b.add(f"tendril{i}", (V, F), None, "body", tint=tone(V, F, ROOT), fuse=False, surface="shell")


def add_crown(b, HEADC):
    rs = np.random.RandomState(2970); g = lambda az, r, y: D(math.sin(az) * r * 1.04, y, -26 - math.cos(az) * r * 0.92)
    big = {0: 116, 2: 178, 4: 152, 7: 160, 10: 146, 13: 164, 16: 150, 18: 172}                                   # the tall ones; the tallest over the brow
    for i in range(20):
        az = 2 * math.pi * i / 20 - 0.06; top = big.get(i, 192 + 9 * (i % 3)); h = 24 if i == 0 else 17 if i in big else 13; lean = 1.02 + 0.12 * (i % 2)
        b.petal(f"crown{i}", g(az, 104, 252), g(az + rs.uniform(-0.06, 0.06), 112 * lean, top), h * 1.45 * Q, CROWN, bone="head", seed=200 + i, thick=0.8, wide=0.36, sharp=0.4, lit=0.66, face=(math.sin(az), -math.cos(az), 0.0))
    for i in range(17):                                                        # and a lower row before it, short and leaning out
        az = 2 * math.pi * (i + 0.5) / 17; b.petal(f"bud{i}", g(az, 104, 256), g(az, 131, 212 - 10 * (i % 2)), 13 * Q, CROWN, bone="head", seed=230 + i, thick=0.8, wide=0.36, sharp=0.4, face=(0, 0, 1.0), glow=False, tip=[(0.76, "#C450B4"), (1.0, "#D870C8")])


EYES = ((41, 316, 22, 14.5), (40, 281, 17, 11.5), (80, 283, 15, 10.5), (82, 313, 12, 8.5))


def add_eyes(b, tree, HEADC, R):
    leaf = lambda a, h: [(-a, -0.55 * h), (-0.35 * a, 0.42 * h), (0.25 * a, 0.95 * h), (a, 0.62 * h), (0.42 * a, -0.36 * h), (-0.2 * a, -0.95 * h)]
    F = []
    for i, (X, Y, a, h) in enumerate(EYES):
        q = D(X, Y, 0); y = HEADC[1] - R[1] * math.sqrt(max(1 - ((q[0] - HEADC[0]) / R[0]) ** 2 - ((q[2] - HEADC[2]) / R[2]) ** 2, 0.05)); p = np.array([q[0], y, q[2]]); n = unit(*((p - HEADC) / R ** 2)); n = unit(n[0] * 0.8, n[1], n[2] * 0.5)
        F += [(so.Face(tree, p, n, s), f"{i}{'R' if s > 0 else 'L'}", a * Q, h * Q) for s in (1, -1)]
    look = lambda a, h: (lambda u, v: ramp(np.hypot(u / a, v / h), [(0, "#FFC8F0"), (0.45, "#FF86DC"), (1.0, "#F04CC8")]))
    def lay(state):
        for f, nm, a, h in F:
            so.eye(b, f, "eye" + nm, state, [(leaf(a * 1.32, h * 1.36), INK, None, 0.002), (leaf(a, h), look(a, h), LIT, 0.0042)], (a, h), INK if state in ("Open", "Fierce") else DIM, brow=(0.3, 0.75), bone="head", line=0.42, fine=0.012, surface="shell")
    states(b, lay)


def ease(ob):
    """The head and its crown go only in part with the head's bone, whose joint lies low before the bust."""
    a, z = ob.vertex_groups["head"], ob.vertex_groups["body"]
    for v in ob.data.vertices:
        w = {g.group: g.weight for g in v.groups}; q = w.get(a.index, 0.0)
        if q > 0:
            a.add([v.index], q * 0.45, "REPLACE"); z.add([v.index], w.get(z.index, 0.0) + q * 0.55, "REPLACE")


def geodiadem(src, dst):
    import bpy
    k = Kit(src, coat="shell"); b = Gem(k); V = 0.0085
    HEADC, R = add_bust(b); tree = b.skin(V, 2); add_petals(b); add_rocks(b); add_crown(b, HEADC)
    b.build(voxel=V, smooth=2, band=0.006, wband=0.02); add_eyes(b, tree, HEADC, R)
    for o in bpy.data.objects:
        if o.type == "MESH":
            ease(o)
    k.export(dst)


if __name__ == "__main__":
    geodiadem(*args())
