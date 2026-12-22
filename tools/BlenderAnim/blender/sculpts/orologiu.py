# Orologiu, the clock tower (Carpathia No. 10214), sculpted from nothing on the skeleton and clips of the game's own export of
# it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/orologiu.py -- <the export's Orologiu.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10214-Orologiu.jpg, read mirrored) and its brief (CP-dex-4b, "214.
# Orologiu: a clock tower"): the old tower of a market town that got up and walked. A shingled roof with a watch's ring on
# top; a block of worn stone with a great dial let into brass, whose two hands are the brows over its eyes; under it an open
# belfry with bells, a pendulum and wheels; legs of stone bent at knees of brass and cogs, on stepped plinths; arms of rods
# and gears with long jointed fingers, one hung at its side, one raised as if to hold the moment still, a clock's hand for a
# spur on each; and the winding chain, which it drags after it.
#
# Its measures are the tower's own: x across, y back, both from the middle, and the picture's height, all in its pixels.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, slab, lathe, torus, sheet, srgb, smoothstep, unit, spline, outward, sibling, args

fr, fl = sibling("frescanta"), sibling("felinaroi")
v_, u_, m, mix, flat, noise, Face = fr.v_, fr.u_, fr.m, fr.mix, fr.flat, fr.noise, fr.Face
TOWARD, RIGHT, UP, crozier, eye_states = fr.TOWARD, fr.RIGHT, fr.UP, fl.crozier, fl.eye_states

STONE, STONELT, STONEDK, CRACK = "#908167", "#B4A386", "#655843", "#3B3226"
BRASS, BRASSLT, BRASSDK, BRASSIN = "#8D6D38", "#BE9B58", "#594322", "#41311A"
TILES, TILEDK = ("#754839", "#683D2D", "#835643", "#5E3628"), "#3E241C"
DIAL, DIALDK, INK, IRON, STEEL = "#E9DDBA", "#CFC096", "#2C2018", "#54442E", "#A39F8A"
AT = fr.Place(498, 990, 0.001264, 0.0)
U = AT.U
N1, N2, N3 = noise(4, 0.06, 0.022), noise(8, 0.035, 0.012), noise(15, 0.09, 0.03)


def w(x, y, py):
    """A place by the tower's own measures."""
    x, y, py = np.broadcast_arrays(*(np.asarray(q, float) for q in (x, y, py))); return np.stack([x * U, y * U, (990 - py) * U], -1)


def stone(P):
    a, b = N1(P[:, 0] + P[:, 1] * 0.8, P[:, 2] + P[:, 1]), N2(P[:, 0] - P[:, 1], P[:, 2] * 0.8); C = mix(flat(STONE, len(P)), STONELT, smoothstep(0.0, 0.7, a) * 0.8); C = mix(C, STONEDK, smoothstep(0.0, 0.8, -a) * 0.6); return mix(C, "#83775F", smoothstep(0.2, 0.9, b) * 0.5)


def brass(P):
    a, b = N1(P[:, 0] * 1.4 + P[:, 2], P[:, 1] - P[:, 2]), N3(P[:, 2], P[:, 0] + P[:, 1]); C = mix(flat(BRASS, len(P)), BRASSLT, smoothstep(0.05, 0.8, a) * 0.75); return mix(C, BRASSDK, smoothstep(0.1, 0.9, -a) * 0.65 + smoothstep(0.4, 1.0, b) * 0.3)


def lay(k, name, shape, tone, bone, share=None, surface="metal", glow=None):
    V, F = shape; m.tint(k, name, (V, F), tone(V) if callable(tone) else flat(tone, len(V)), bone, share=share, surface=surface)


SIDES = [(np.array([0, -1.0]), np.array([1.0, 0])), (np.array([1.0, 0]), np.array([0, 1.0])), (np.array([0, 1.0]), np.array([-1.0, 0])), (np.array([-1.0, 0]), np.array([0, -1.0]))]


class Block:
    """A squared stone from py0 (above) to py1: its middle and half its breadths at both; each side is a sheet that can be
    asked for places (u -1 to 1 across, v 0 to 1 down) to lay things on."""

    def __init__(self, k, name, top, low, tone, bone, share=None, surface="shell", n=9, chips=0.0, seed=1):
        self.k, self.name, self.top, self.low, self.bone, self.share = k, name, top, low, bone, share; u = np.linspace(-1, 1, n); r = noise(seed, 0.4, 0.17)
        for i in range(4):
            A, B = np.meshgrid(u, np.linspace(0, 1, max(4, int(n * 0.9))), indexing="ij"); P = self.side(i, A, B)
            if chips:                                                                                   # its corners are knocked about
                e = smoothstep(0.7, 1.0, np.abs(A)); P[..., :2] += ((self.mid(B) * U - P[..., :2]) * (e * chips * (0.5 + 0.5 * r(B * 3 + np.sign(A) * SIDES[i][1][0] + SIDES[i][0][0] * np.sign(A) * 2, B * 5)))[..., None])
            fr.grid(k, f"{name}side{i}", P, tone(P.reshape(-1, 3)), bone, share=share, surface=surface, out=self.side(i, np.array(0.0), np.array(0.5)) - np.append(SIDES[i][0], 0) * 40 * U)
        for t, d in ((0.0, 1), (1.0, -1)):
            P = np.stack([self.side(0, u, np.full(n, t)), self.side(2, u[::-1], np.full(n, t))], 1); fr.grid(k, f"{name}cap{int(t)}", P, tone(P.reshape(-1, 3)), bone, share=share, surface=surface, out=P.mean((0, 1)) - UP * d)

    def mid(self, v):
        a, b = np.array(self.top[0]), np.array(self.low[0]); return a + (b - a) * np.asarray(v, float)[..., None]

    def side(self, i, u, v, out=0.0):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); (c0, h0, y0), (c1, h1, y1) = self.top, self.low; H = np.array(h0, float) + (np.array(h1, float) - np.array(h0, float)) * v[..., None]; n, s = SIDES[i]
        q = self.mid(v) + n * ((H * np.abs(n)).sum(-1, keepdims=True) + out) + s * ((H * np.abs(s)).sum(-1) * u)[..., None]; return w(q[..., 0], q[..., 1], y0 + (y1 - y0) * v)

    def face(self, i, x=0.0, y=None, tag="", lift=0.0012):
        """Side i as a surface in pixels: x across from its middle, and the picture's height."""
        (c0, h0, y0), (c1, h1, y1) = self.top, self.low; h = float((np.abs(SIDES[i][1]) * np.array(h0)).sum()); return Face(self.k, lambda a, b: self.side(i, np.asarray(a) / h, (np.asarray(b) - y0) / (y1 - y0)), w(*self.top[0], (y0 + y1) / 2), self.bone, self.share, step=1.0, lift=lift, tag=self.name + tag + str(i))


def cog(k, name, c, axis, R, teeth, thick, bone, share=None, hole=0.62, spokes=4, tone=brass, tooth=0.16, hub=0.24):
    """A toothed wheel: c its middle, R in pixels to the tips of its teeth; open between its spokes, or solid where hole is 0."""
    d = unit(*axis); a = unit(*np.cross(d, UP)) if abs(d[2]) < 0.95 else np.array([1.0, 0, 0]); b = np.cross(d, a); n = teeth * 4; th = np.linspace(0, 2 * math.pi, n, endpoint=False) + 0.1; r1 = np.where(np.arange(n) % 4 < 2, 1.0, 1 - tooth) * R; h = thick / 2; e = lambda t: np.cos(t)[:, None] * a + np.sin(t)[:, None] * b; c = np.asarray(c, float)
    V, F = [], []
    def strip(A, B):
        o = sum(len(v) for v in V); V.append(np.stack([A, np.roll(A, -1, 0), np.roll(B, -1, 0), B], 1).reshape(-1, 3)); F.extend([[o + 4 * i, o + 4 * i + 1, o + 4 * i + 2, o + 4 * i + 3] for i in range(len(A))])
    E = e(th); O = [c + (E * r1[:, None] + d * z) * U for z in (h, -h)]
    if hole:
        I = [c + (E * R * hole + d * z) * U for z in (h, -h)]; strip(I[0], O[0]); strip(O[0], O[1]); strip(O[1], I[1]); strip(I[1], I[0])
    else:
        z0 = [np.tile(c + d * z * U, (n, 1)) for z in (h, -h)]; strip(z0[0], O[0]); strip(O[0], O[1]); strip(O[1], z0[1])
    lay(k, name, outward((np.vstack(V), F)), tone, bone, share)
    if hole:
        for i in range(spokes):
            t = 2 * math.pi * i / spokes + 0.4; q = a * math.cos(t) + b * math.sin(t); s = np.cross(d, q); lay(k, f"{name}spoke{i}", hull([c + (q * x + s * y + d * z) * U for x, g in ((0, 0.09), (R * hole * 1.05, 0.075)) for y in (-g * R, g * R) for z in (-h * 0.7, h * 0.7)], merge=0), tone, bone, share)
    if hub:
        lay(k, name + "hub", lathe(c, d, [(0, (h + 0.07 * R) * U), (hub * 0.5 * R * U, (h + 0.07 * R) * U), (hub * 0.55 * R * U, (h + 0.02 * R) * U), (hub * R * U, (h + 0.02 * R) * U), (hub * R * U, -(h + 0.04 * R) * U), (0, -(h + 0.04 * R) * U)], seg=14), lambda P: brass(P) * 1.12, bone, share)


def bar(k, name, a, b, ra, rb, bone, share=None, tone=brass, face=TOWARD, sq=1.0):
    """A square-cut rod of metal with its edges taken off, from a to b, half its breadth ra and rb in pixels."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit(*(b - a)); s = unit(*np.cross(d, face)); f = np.cross(s, d); Q = [p + (s * x + f * y * sq) * r * U for p, r in ((a, ra), (b, rb)) for x, y in ((1, 0.55), (0.55, 1), (-0.55, 1), (-1, 0.55), (-1, -0.55), (-0.55, -1), (0.55, -1), (1, -0.55))]; lay(k, name, hull(Q, merge=0), tone, bone, share)


def ball(k, name, c, r, bone, share=None, tone=brass, sub=2):
    lay(k, name, ell(c, np.full(3, r * U), sub=sub), tone, bone, share)


def curls(F, name, L, r, colour, turn=430, power=1.9):
    """Curls worked in relief on a Face: each (x, y, heading, length, hand)."""
    for i, (x, y, h, n, hand) in enumerate(L):
        Q = crozier(x, y, h, n, hand, turn, power, n=22); F.line(f"{name}{i}", Q, r * U, colour, lift=0.0006, raw=True, ends=0.7, seg=7)


# ---- the tower ----------------------------------------------------------------------------------------------------------------------
HAT = lambda P: {"head": np.full(len(P), 0.36), "body": np.full(len(P), 0.64)}
EAVE = fr.around([(140, 15), (188, 50), (238, 97), (286, 156)])


def add_roof(k):
    lay(k, "roofcore", hull([w(x * h, y * h, p) for h, p in ((EAVE(142.0) - 5, 148), (EAVE(286.0) - 7, 290)) for x in (-1, 1) for y in (-1, 1)], merge=0), TILEDK, "head", HAT, "shell")
    Block(k, "eaves", ((0, 0), (150, 150), 284), ((0, 0), (136, 134), 304), stone, "head", HAT, n=5)
    rows = np.array([286, 268, 250, 232, 214, 196, 179, 163, 149], float); r = np.random.RandomState(5)
    for j, p in enumerate(rows):
        h, q = float(EAVE(p)), max(p - 27, 139); g = float(EAVE(q)); n = max(1, int(round(h * 2 / 40)))
        for i, (o, s) in enumerate(SIDES):
            edges = (np.arange(n + 1) / n * 2 - 1) if j % 2 == 0 or n < 2 else np.concatenate([[-1], (np.arange(n) + 0.5) / n * 2 - 1, [1]])
            for t, (a, b) in enumerate(zip(edges, edges[1:])):
                e = 0.012; d = r.uniform(-2.5, 2.5); P = []
                for f, z, half, up in ((a + e, p + d, h, 7.5), (b - e, p + d, h, 7.5), (a + e, q, g, 1.5), (b - e, q, g, 1.5)):
                    for l in (up, up - 6):
                        c = o * (half + l) + s * f * (half + max(l, 0) * 0.9); P.append(w(c[0], c[1], z - max(l, 0) * 0.35))
                lay(k, f"tile{j}{i}{t}", hull(P, merge=0), TILES[r.randint(4)], "head", HAT, "shell")
    lay(k, "cap", hull([w(x * h, y * h, p) for h, p in ((27, 146), (29, 138), (21, 128)) for x in (-1, 1) for y in (-1, 1)], merge=0), brass, "head", HAT)
    lay(k, "stem", lathe(w(0, 0, 130), UP, [(q * U, h * U) for q, h in ((0, 0), (19, 0), (19, 5), (12, 9), (10, 17), (17, 21), (17, 27), (12, 31), (12, 38), (0, 38))], seg=20), brass, "head", HAT)
    a = np.linspace(0, 2 * math.pi, 40, endpoint=False); lob = 1 + 0.07 * np.cos(a * 10); f = np.linspace(0, math.pi, 13); G = w(0, 0, 80)[None, None] + np.stack([np.sin(f)[None] * np.cos(a)[:, None] * lob[:, None], np.sin(f)[None] * np.sin(a)[:, None] * lob[:, None], np.cos(f)[None] * 0.72 * np.ones((40, 1))], -1) * 19 * U; fr.grid(k, "crown", G, brass(G.reshape(-1, 3)), "head", HAT, "metal", out=w(0, 0, 80), closed=True)
    lay(k, "ring", torus(w(0, 0, 66), TOWARD, 41 * U, 7.5 * U, seg=44, rseg=10), brass, "head", HAT)


def hands_at(k, a, b, bone="body"):
    """The dial's two hands, up from level by a and b degrees: the brows."""
    y = -128.5
    for tag, s, g, L in (("hour", -1, a, 60), ("minute", 1, b, 74)):
        t = math.radians(g); e = (math.cos(t) * s, 0, math.sin(t)); f = (-math.sin(t) * s, 0, math.cos(t)); O = [(-12, -4), (L * 0.44, -4.2), (L * 0.5, -11.5), (L * 0.62, -10.5), (L, 0), (L * 0.62, 10.5), (L * 0.5, 11.5), (L * 0.44, 4.2), (-12, 4)]; k.add(tag, slab([(x * U, z * U) for x, z in O], w(0, y, 408), e, f, 6 * U), "#6A4C26", bone, fuse=False, surface="metal")
    k.add("pin", lathe(w(0, y + 3, 408), (0, -1, 0), [(0, 12 * U), (5 * U, 12 * U), (6 * U, 9 * U), (11 * U, 9 * U), (13 * U, 6 * U), (13 * U, -2 * U), (0, -2 * U)], seg=18), BRASS, bone, fuse=False, surface="metal")


def add_clock(k):
    B = Block(k, "upper", ((0, 0), (122, 114), 296), ((0, 0), (122, 114), 524), stone, "body", n=15, chips=0.035, seed=3); Block(k, "string", ((0, 0), (122, 114), 524), ((0, 0), (113, 106), 538), lambda P: stone(P) * 0.8, "body", n=7)
    F = B.face(0); S = [(-108, 302), (108, 302), (108, 518), (-108, 518)]; sq = lambda h, n=14: [(x, y + 410) for x, y in [(-h + 2 * h * i / n, -h) for i in range(n)] + [(h, -h + 2 * h * i / n) for i in range(n)] + [(h - 2 * h * i / n, h) for i in range(n)] + [(-h, h - 2 * h * i / n) for i in range(n)]]
    F.patch("plate", sq(107), lambda Q: brass(w(Q[:, 0], 0, Q[:, 1])) * 0.62, 0.0015, centre=(0, 410), rings=3, surface="metal"); F.band("frame", sq(104), 4.5, BRASSLT, 0.0045, per=1, raw=True, closed=True, surface="metal")
    for sx in (1, -1):                                                                                      # curls in the four corners, and a scalloped edge round the dial
        for sy in (1, -1):
            for i, (x, y, h, n, hand, r) in enumerate(((101, 46, 94, 92, 1, 4.6), (46, 101, -4, 46, -1, 3.8))):
                Q = crozier(x, -y, h, n, hand, 420, 1.9, n=20); F.line(f"curl{sx}{sy}{i}", np.stack([Q[:, 0] * sx, 410 + Q[:, 1] * sy], 1), r * U, BRASSLT, lift=0.0025, raw=True, ends=0.7, seg=7)
    lay(k, "bezel", lathe(w(0, -113, 408), (0, -1, 0), [(q * U, h * U) for q, h in ((86, 2), (86, 15), (91, 19), (98, 18), (103, 11), (103, 0), (86, 0), (86, 2))][:-1] + [(86 * U, 0)], seg=64), brass, "body")
    k.add("dial", lathe(w(0, -100, 408), (0, -1, 0), [(0, 23 * U), (92 * U, 23 * U), (92 * U, 0), (0, 0)], seg=64), DIAL, "body", surface="shell")
    D = Face(k, lambda a, b: w(np.asarray(a), -123.4, 408 + np.asarray(b)), w(0, 0, 408), "body", step=1.0, lift=0.0009, tag="dial")
    D.line("minutes", [(math.cos(t) * 79, math.sin(t) * 79) for t in np.linspace(0, 2 * math.pi, 60, endpoint=False)], 0.9 * U, BRASSDK, closed=True, per=1, raw=True)
    for i in range(60):
        t = 2 * math.pi * i / 60; big = i % 5 == 0; e = np.array([math.cos(t), math.sin(t)]); D.band(f"tick{i}", [e * (65 if big else 74), e * 81], 3.1 if big else 1.0, "#7C6236" if big else "#A18A5C", per=1, raw=True, across=2, surface="metal")
    for i in (1, 2, 3):                                                                                     # its other three sides: brass doors in relief, a great wheel let into the one behind
        F = B.face(i); h = 88 if i != 2 else 98; T = lambda Q: brass(w(Q[:, 0], Q[:, 1] * 0.3, Q[:, 1])) * 0.62
        for sx in (1, -1):
            for j, (y0, y1) in enumerate(((318, 408), (416, 508))):
                x0, x1 = sorted((4 * sx, h * sx)); O = [(x0 + (x1 - x0) * a, y0 + (y1 - y0) * b) for a, b in ((0, 0), (0.5, 0), (1, 0), (1, 0.5), (1, 1), (0.5, 1), (0, 1), (0, 0.5))]; F.patch(f"door{sx}{j}", O, T, 0.002, rings=2, surface="metal"); F.line(f"rim{sx}{j}", O, 3.2 * U, BRASS, closed=True, per=1, raw=True, seg=6)
                sy = 1 if j else -1; c = (y0 + y1) / 2; Q = crozier(x0 + 20 if sx > 0 else x1 - 20, c + 32, 90 - 12 * sx, 138, -sx, 430, 1.9, n=24); Q[:, 1] = c + (Q[:, 1] - c) * -sy; F.line(f"sweep{sx}{j}", Q, 4.4 * U, BRASSLT, lift=0.002, raw=True, ends=0.7, seg=7)
                Q = crozier(x1 - 20 if sx > 0 else x0 + 20, c - 34, 270 - 12 * sx, 84, -sx, 430, 1.9, n=20); Q[:, 1] = c + (Q[:, 1] - c) * -sy; F.line(f"sweep_{sx}{j}", Q, 3.6 * U, BRASSLT, lift=0.002, raw=True, ends=0.7, seg=7)
        if i == 2:
            cog(k, "backwheel", w(0, 122, 412), (0, 1, 0), 78, 20, 12, "body", hole=0.68, spokes=6); cog(k, "backwheel_", w(-52, 128, 478), (0, 1, 0), 36, 12, 10, "body", hole=0.55)
        if i != 2:
            s = 1 if i == 1 else -1; lay(k, f"socket{i}", torus(w(122 * s, 0, 418), (1, 0, 0), 46 * U, 7 * U, seg=32, rseg=8), brass, "body"); lay(k, f"socketin{i}", lathe(w(121 * s, 0, 418), (s, 0, 0), [(0, 5 * U), (42 * U, 5 * U), (42 * U, 0), (0, 0)], seg=24), BRASSIN, "body")
    for sx in (1, -1):                                                                                      # brackets under the eaves
        for sy in (1, -1):
            lay(k, f"corbel{sx}{sy}", hull([w(sx * x, sy * y, p) for x, y, p in ((138, 130, 300), (138, 104, 300), (112, 130, 300), (112, 104, 300), (132, 124, 326), (132, 102, 326), (112, 124, 326), (112, 102, 326), (123, 115, 350), (118, 106, 350))], merge=0), stone, "body", surface="shell")
    for i, L in ((0, [(-116, 380), (-119, 410), (-112, 430), (-117, 470)]), (0, [(114, 330), (118, 356), (113, 380)]), (1, [(-101, 440), (-94, 470), (-104, 500), (-96, 522)]), (1, [(98, 320), (104, 350), (96, 372)]), (3, [(-100, 420), (-94, 460), (-102, 500)]), (2, [(104, 340), (110, 380), (103, 420)])):
        B.face(i, tag=f"c{L[0][1]}").line("crack", L, 1.9 * U, CRACK, per=2, surface="shell")


def bell(k, name, c, r, h):
    """A bell on its hook: c the middle of its mouth."""
    lay(k, name, lathe(c, UP, [(q * r * U, z * h * U) for q, z in ((0, 0.12), (0.8, 0.1), (0.92, 0.0), (1.0, 0.02), (0.96, 0.14), (0.74, 0.3), (0.62, 0.55), (0.55, 0.8), (0.34, 0.97), (0, 1.0))], seg=24), brass, "body"); ball(k, name + "tongue", c - UP * h * 0.04 * U, r * 0.24, "body", tone=lambda P: flat(BRASSDK, len(P)))
    lay(k, name + "loop", torus(c + UP * h * 1.1 * U, TOWARD, r * 0.2 * U, r * 0.075 * U, seg=12, rseg=6), BRASSDK, "body"); lay(k, name + "wire", tube([c + UP * h * 1.2 * U, c + UP * (h * 1.2 + 26) * U], [2.2 * U] * 2, seg=6, per=1), BRASSDK, "body")


def add_belfry(k):
    X, Y = 113, 106
    for sx in (1, -1):
        for sy in (1, -1):
            Block(k, f"pier{sx}{sy}", ((sx * (X - 21), sy * (Y - 21)), (21, 21), 536), ((sx * (X - 21), sy * (Y - 21)), (21, 21), 686), stone, "body", n=7, chips=0.05, seed=20 + sx + 2 * sy)
    k.add("core", hull([w(x * 60, y * 52, p) for x in (-1, 1) for y in (-1, 1) for p in (530, 690)], merge=0), "#3A3226", "body", fuse=False, surface="shell")
    for i, (o, s) in enumerate(SIDES):                                                                          # over each side an arch, edged with brass
        h, d = (X - 42, Y) if i % 2 == 0 else (Y - 42, X); g = lambda x, y, p: w(o[0] * y + s[0] * x, o[1] * y + s[1] * x, p); a = np.linspace(math.pi, 0, 19); up = 44 if i % 2 == 0 else 52; A = [(math.cos(t) * h, 596 - math.sin(t) * up) for t in a]
        P = np.array([[g(x, d - 2, 534), g(x, d - 2, p)] for x, p in A]); fr.grid(k, f"spandrel{i}", P, stone(P.reshape(-1, 3)), "body", surface="shell", out=g(0, 0, 560)); P = np.array([[g(x, d - 2, p), g(x, d - 20, p)] for x, p in A]); fr.grid(k, f"soffit{i}", P, stone(P.reshape(-1, 3)) * 0.6, "body", surface="shell", out=g(0, d - 10, 480))
        E = [(-h, 684), (-h, 640)] + A + [(h, 640), (h, 684)]; lay(k, f"archtrim{i}", outward(tube([g(x * 0.98, d + 0.5, p + 3) for x, p in E], [6 * U] * len(E), seg=8, per=1)), brass, "body")
    for i, (x, y, p, r) in enumerate(((-46, -86, 634, 23), (44, -84, 626, 22), (90, 0, 634, 23), (-90, 0, 634, 23), (-40, 84, 634, 23), (42, 84, 626, 22))):
        bell(k, f"bell{i}", w(x, y, p), r, 46)
    for sy in (-1, 1):
        lay(k, f"rod{sy}", tube([w(0, sy * 92, 545), w(0, sy * 92, 625)], [3.4 * U] * 2, seg=8, per=1), STEEL, "body"); lay(k, f"bob{sy}", lathe(w(0, sy * 92, 646), (0, sy, 0), [(0, 9 * U), (15 * U, 8 * U), (17 * U, 6 * U), (21 * U, 6 * U), (24 * U, 8 * U), (28 * U, 5 * U), (29 * U, 0), (28 * U, -6 * U), (0, -6 * U)], seg=30), lambda P: mix(flat(STEEL, len(P)), "#E1DEC8", smoothstep(-0.2, 0.8, N1(P[:, 0] * 2, P[:, 2] * 2)) * 0.8), "body"); lay(k, f"bobtip{sy}", ell(w(0, sy * 92, 680), np.array([5, 5, 9]) * U, sub=2), BRASSDK, "body")
        cog(k, f"works{sy}a", w(-52, sy * 72, 668), (0, 1, 0), 34, 14, 8, "body", hole=0.6); cog(k, f"works{sy}b", w(50, sy * 70, 662), (0, 1, 0), 32, 14, 8, "body", hole=0.6)
    L = Block(k, "ledge", ((0, 0), (124, 117), 684), ((0, 0), (129, 122), 703), stone, "body", n=11, chips=0.03, seed=9); Block(k, "ledgebrass", ((0, 0), (124, 117), 703), ((0, 0), (120, 113), 712), brass, "body", surface="metal", n=7)
    L.face(0).line("crack", [(-60, 686), (-48, 692), (-52, 700)], 1.8 * U, CRACK, per=2); L.face(1).line("crack", [(20, 686), (34, 694), (30, 701)], 1.8 * U, CRACK, per=2)
    Block(k, "hips", ((0, 4), (108, 78), 710), ((0, 4), (62, 52), 752), lambda P: stone(P) * 0.72, "body", n=7)
    for sy in (-1, 1):                                                                                      # a brass apron between the legs
        O = [(-92, 712), (-74, 716), (-62, 734), (-56, 760), (-38, 778), (38, 778), (56, 760), (62, 734), (74, 716), (92, 712)]; lay(k, f"apron{sy}", slab([(x * U, (990 - p) * U) for x, p in O], w(0, sy * 96, 990), (1, 0, 0), (0, 0, 1), 14 * U), brass, "body")
        A = Face(k, lambda a, b, sy=sy: w(np.asarray(a), sy * 103.4, np.asarray(b)), w(0, 0, 740), "body", step=1.0, lift=0.0008, tag=f"apron{sy}")
        for sx in (1, -1):
            A.patch(f"panel{sx}", [(sx * x, y) for x, y in ((5, 720), (62, 720), (50, 742), (44, 760), (34, 770), (5, 770))], BRASSDK, surface="metal")
            for j, c in enumerate(((13, 766, 78, 104, -1), (16, 758, 30, 66, 1))):
                Q = crozier(*c, 420, 1.9, n=18); A.line(f"curl{sx}{j}", np.stack([Q[:, 0] * sx, Q[:, 1]], 1), 3.2 * U, BRASSLT, lift=0.001, raw=True, ends=0.7)


# ---- legs, arms, chain ----------------------------------------------------------------------------------------------------------------
def add_leg(k, bone, hip, knee, foot):
    """Thigh and shin of stone, the knee a brass drum between two cogs, the foot a stepped plinth."""
    (hx, hy), (kx, ky), (fx, fy) = hip, knee, foot
    T = Block(k, "thigh" + bone, ((hx, hy), (40, 44), 712), ((kx, ky + 5), (43, 42), 806), stone, bone, n=9, chips=0.07, seed=hx + 200); Block(k, "thighlow" + bone, ((kx, ky + 5), (43, 42), 806), ((kx, ky + 16), (36, 30), 838), lambda P: stone(P) * 0.85, bone, n=7, chips=0.06, seed=31)
    Block(k, "shintop" + bone, ((kx, ky + 12), (33, 30), 826), ((fx, fy), (42, 38), 862), stone, bone, n=7, chips=0.05, seed=33); S = Block(k, "shin" + bone, ((fx, fy), (42, 38), 862), ((fx, fy), (37, 34), 932), stone, bone, n=9, chips=0.06, seed=hx + 240)
    c = w(kx, ky - 24, 826); lay(k, "drum" + bone, lathe(c - np.array([19, 0, 0]) * U, (1, 0, 0), [(q * U, h * U) for q, h in ((0, 0), (31, 0), (37, 3), (37, 35), (31, 38), (0, 38))], seg=32), brass, bone)
    for sx in (1, -1):
        cog(k, f"kneecog{bone}{sx}", c + np.array([sx * 36, 6, 0]) * U, (sx, 0, 0), 37, 15, 18, bone, hole=0, hub=0.42, tooth=0.18); lay(k, f"axle{bone}{sx}", lathe(c + np.array([sx * 36, 6, 0]) * U, (sx, 0, 0), [(0, 14 * U), (8 * U, 14 * U), (9 * U, 0), (0, 0)], seg=12), BRASSLT, bone)
    lay(k, "cup" + bone, hull([w(kx + x, ky - 10 + y, p) for x, y, p in ((-34, -46, 850), (34, -46, 850), (-34, 20, 850), (34, 20, 850), (-38, -48, 866), (38, -48, 866), (-38, 18, 866), (38, 18, 866), (-26, -38, 878), (26, -38, 878), (-26, 10, 878), (26, 10, 878))], merge=0), brass, bone)
    F = S.face(0, tag="in"); F.patch("inlay", [(-19, 868), (19, 868), (17, 928), (-17, 928)], lambda Q: brass(w(Q[:, 0], 0, Q[:, 1])), 0.002, rings=3, surface="metal"); F.line("inlayrim", [(-20, 867), (20, 867), (18, 929), (-18, 929)], 2.6 * U, BRASSDK, closed=True, per=1, raw=True)
    T.face(1 if hx > 0 else 3).disc("boss", (4, 748), 24, BRASSDK, 0.002, n=22, surface="metal"); T.face(1 if hx > 0 else 3).line("bossrim", [(4 + math.cos(t) * 23, 748 + math.sin(t) * 23) for t in np.linspace(0, 2 * math.pi, 22, endpoint=False)], 3.6 * U, BRASS, lift=0.002, closed=True, per=1, raw=True); T.face(1 if hx > 0 else 3).disc("bosspin", (4, 748), 11, BRASSLT, 0.004, n=16, surface="metal")
    T.face(0).line("crack", [(-30, 742), (-14, 754), (-4, 772), (12, 776), (26, 790)], 1.9 * U, CRACK, per=2, surface="shell"); S.face(1).line("crack", [(-20, 866), (-10, 884), (-18, 902), (-6, 924)], 1.9 * U, CRACK, per=2, surface="shell"); S.face(2).line("crack", [(16, 868), (4, 890), (12, 922)], 1.9 * U, CRACK, per=2, surface="shell")
    for j, (h0, p0, h1, p1) in enumerate(((42, 928, 42, 937), (43, 937, 59, 962), (63, 962, 63, 990))):
        Block(k, f"plinth{bone}{j}", ((fx, fy), (h0, h0 * 0.96), p0), ((fx, fy), (h1, h1 * 0.96), p1), lambda P: mix(stone(P), "#7C7A70", np.full(len(P), 0.45)), bone, n=7, chips=0.03 if j == 2 else 0, seed=41 + j)


def add_hand(k, tag, W, fw, side, size, curl, thumb, bone, share):
    """A hand of brass: a plate for a back, fingers of three rods with a ball at every joint. The hand's own numbers are
    ursivia's."""
    fw = unit(*fw); sd = np.array(side, float); sd = unit(*(sd - fw * (sd @ fw))); pn = np.cross(fw, sd); W = np.array(W, float); s = size * U; H = W + fw * s * 0.2
    lay(k, tag + "palm", hull([W + (fw * a + sd * b + pn * c) * s for a, b, c in ((-0.02, 0.13, 0.05), (-0.02, -0.13, 0.05), (-0.02, 0.13, -0.05), (-0.02, -0.13, -0.05), (0.2, 0.22, 0.06), (0.2, -0.2, 0.06), (0.2, 0.22, -0.07), (0.2, -0.2, -0.07), (0.4, 0.2, 0.05), (0.38, -0.2, 0.05), (0.4, 0.2, -0.06), (0.38, -0.2, -0.06))], merge=0), brass, bone, share); lay(k, tag + "back", hull([W + (fw * a + sd * b + pn * c) * s for a, b in ((0.04, 0.1), (0.04, -0.1), (0.33, 0.15), (0.33, -0.14)) for c in (-0.06, -0.105)], merge=0), BRASSDK, bone, share)
    for i, c in enumerate(curl):
        x = (0.165, 0.055, -0.055, -0.16)[i]; L = s * (0.56, 0.62, 0.58, 0.46)[i]; d = unit(*(fw + sd * x * 1.9)); p = W + fw * s * 0.4 + sd * s * x; a = 0.0; r = size * 0.062
        for j, g in enumerate(c):
            a += math.radians(g); e = d * math.cos(a) + pn * math.sin(a); q = p + e * L * (0.4, 0.33, 0.27)[j]; ball(k, f"{tag}j{i}{j}", p, r * (1.16 - 0.08 * j), bone, share, tone=lambda P: brass(P) * 0.75, sub=1); bar(k, f"{tag}f{i}{j}", p + (q - p) * 0.12, q, r * (0.98 - 0.08 * j), r * (0.86, 0.78, 0.34)[j], bone, share, face=pn); p = q
    q = W + fw * s * 0.12 + sd * s * 0.17; d = unit(*(fw * 0.55 + sd * thumb[0] * 1.5 + pn * thumb[1])); e = unit(*(fw * 1.1 + sd * thumb[0] * 0.2 + pn * thumb[1] * 1.4)); r = size * 0.07; ball(k, tag + "t0", q, r * 1.7, bone, share); bar(k, tag + "t1", q, q + d * s * 0.24, r, r * 0.9, bone, share, face=pn); ball(k, tag + "t2", q + d * s * 0.24, r * 1.05, bone, share, sub=1, tone=lambda P: brass(P) * 0.75); bar(k, tag + "t3", q + d * s * 0.25, q + (d * 0.25 + e * 0.25) * s, r * 0.95, r * 0.35, bone, share, face=pn)


def add_arm(k, bone, S, E, W, hand):
    """An arm of rods and wheels from the shoulder S by the elbow E to the wrist W, places of the picture."""
    s = 1 if bone == "armR" else -1; q = lambda P: {bone: np.full(len(P), 0.55), "body": np.full(len(P), 0.45)}; s0, e0, w0 = (np.array(AT(*p)) for p in (S, E, W)); a = unit(*(e0 - s0)); f = unit(*(w0 - e0)); T = TOWARD
    lay(k, "axle" + bone, tube([w(112 * s, 0, 418), s0], [19 * U, 17 * U], seg=12, per=2), BRASSDK, bone, q)
    def at(u, v):                                                                                               # the pauldron: a bent plate over the shoulder
        t = np.radians(-28 + 226 * u); r = 43 * U; o = np.cos(t) * s; return s0 + np.stack([o * r * 0.98, (v - 0.5) * 78 * U * (1 - 0.12 * np.abs(np.cos(t))), np.sin(t) * r], -1)
    lay(k, "pauldron" + bone, outward(sheet(at, 26, 5, 9 * U)), brass, bone, q)
    for g in (0.03, 0.97):
        lay(k, f"pauldrim{bone}{g}", outward(tube(at(np.linspace(0, 1, 24), np.full(24, g)) , [6.5 * U] * 24, seg=7, per=1)), brass, bone, q)
    cog(k, "shouldercog" + bone, s0 + T * 26 * U - UP * 6 * U + RIGHT * s * 4 * U, T, 29, 16, 13, bone, q, hole=0, hub=0.5)
    n = unit(*np.cross(a, T)); bar(k, "upper" + bone, s0 + a * 16 * U, e0 - a * 8 * U, 19, 15.5, bone, q); bar(k, "upperstrip" + bone, s0 + a * 34 * U + T * 15 * U, e0 - a * 30 * U + T * 12 * U, 8.5, 7, bone, q, tone=lambda P: flat(BRASSLT, len(P))); lay(k, "piston" + bone, tube([s0 + a * 30 * U - n * 22 * U, e0 - a * 18 * U - n * 19 * U], [5.5 * U] * 2, seg=8, per=1), STEEL, bone, q); lay(k, "collar" + bone, lathe(s0 + a * 34 * U, a, [(0, 0), (24 * U, 0), (24 * U, 11 * U), (0, 11 * U)], seg=8), brass, bone, q)
    cog(k, "elbowcog" + bone, e0 - T * 15 * U + (RIGHT * s * 11 - UP * 3) * U, T, 45, 18, 12, bone, q, hole=0.66, spokes=4); lay(k, "elbow" + bone, lathe(e0 - T * 12 * U, T, [(r * U, h * U) for r, h in ((0, 0), (25, 0), (27, 4), (27, 24), (24, 29), (17, 30), (15, 27), (10, 27), (9, 33), (0, 33))], seg=26), brass, bone, q)
    g = unit(*np.cross(f, T)); L = np.linalg.norm(w0 - e0); p = lambda x, y, z=0.0: e0 + f * L * x + (g * y + T * z) * U
    for y in (1, -1):
        lay(k, f"fore{bone}{y}", outward(m.loft([(p(x, y * o, 1), 8.5 * U, 15 * U * d, 15 * U * d) for x, o, d in ((0.1, 9, 1.0), (0.3, 17, 1.15), (0.6, 14, 1.0), (0.98, 11, 0.85))], T, per=4, seg=12, sq=3, side=g)), brass, bone, q)
    lay(k, "bone" + bone, tube([p(0.1, 0), p(0.95, 0)], [8 * U, 7 * U], seg=8, per=1), BRASSIN, bone, q)
    for i in range(5):
        lay(k, f"worm{bone}{i}", lathe(p(0.42 + i * 0.1, 0, 5), f, [(0, 0), (10 * U, 0), (11 * U, 3 * U), (10 * U, 6 * U), (0, 6 * U)], seg=10), BRASSLT, bone, q)
    cog(k, "forecog" + bone, p(0.24, 0, 14), T, 17, 9, 7, bone, q, hole=0, hub=0.4)
    lay(k, "cuff" + bone, lathe(w0 - f * 12 * U, f, [(r * U, h * U) for r, h in ((0, 0), (22, 0), (26, 3), (26, 15), (23, 19), (0, 19))], seg=20), brass, bone, q)
    o, d = (np.array(AT(*q_)) for q_ in hand["spur"]); L2 = np.linalg.norm(d - o) / U; d = unit(*(d - o)); n = unit(*np.cross(d, T)); lay(k, "spur" + bone, slab([(b * U, c * U) for b, c in ((-6, -6), (L2 * 0.5, -6.5), (L2 * 0.56, -17), (L2 * 0.68, -15), (L2, 0), (L2 * 0.68, 15), (L2 * 0.56, 17), (L2 * 0.5, 6.5), (-6, 6))], o, d, n, 9 * U), brass, bone, q); lay(k, "spurpin" + bone, lathe(o - T * 7 * U, T, [(0, 0), (12 * U, 0), (12 * U, 14 * U), (5 * U, 14 * U), (4 * U, 17 * U), (0, 17 * U)], seg=16), brass, bone, q)
    add_hand(k, "hand" + bone, w0 + f * 8 * U, hand["fw"], hand["side"], hand["size"], hand["curl"], hand["thumb"], bone, q)


def add_chain(k):
    drag = lambda P: (lambda t: {"body": 1 - t, "root": t})(smoothstep(720, 880, AT.back(P)[1])); L = [(586, 668, 46), (606, 676, 72), (622, 688, 92), (634, 722, 100), (642, 776, 100), (656, 838, 96), (688, 900, 88), (740, 946, 80), (792, 958, 56), (806, 938, 22), (760, 920, 0), (690, 922, -14), (620, 930, -30), (560, 906, -44), (530, 850, -40), (522, 790, -30), (520, 740, -24)]
    P = AT.line(L); v_.chain(k, AT, "chain", None, 27, 4.4, IRON, "body", share=drag, points=spline(P, n=121))


EYEX, EYEY, EYEH = 36.0, 417.0, (14.0, 23.0)
BROWS = {"Open": (34, 34), "Shut": (16, 16), "Squeeze": (28, 28), "Fierce": (25, 25), "Smile": (52, 52)}


def orologiu(src, dest):
    k = Kit(src, coat="shell"); add_roof(k); add_clock(k); add_belfry(k); add_leg(k, "legL", (-78, 6), (-104, -34), (-116, -42)); add_leg(k, "legR", (78, 6), (88, -14), (94, -4))
    add_arm(k, "armL", (352, 424, -66), (262, 556, -40), (190, 446, -14), dict(fw=RIGHT * -0.34 + UP * 0.94, side=RIGHT * 0.9 + UP * 0.3 + TOWARD * 0.2, size=126, curl=((26, 34, 28), (40, 40, 30), (14, 26, 26), (4, 18, 22)), thumb=(0.75, 0.5), spur=((172, 474, -6), (190, 604, -2))))
    add_arm(k, "armR", (642, 424, 84), (742, 556, 92), (728, 688, 100), dict(fw=-UP + RIGHT * -0.1 + TOWARD * 0.12, side=RIGHT * -0.8 + TOWARD * 0.55, size=128, curl=((14, 22, 18), (12, 24, 18), (14, 24, 20), (18, 26, 22)), thumb=(0.8, 0.45), spur=((754, 664, 104), (826, 540, 100))))
    add_chain(k); u_.build(k, None, voxel=0.0065, smooth=1, band=0.006, wband=0.03)
    ink, lid = srgb(INK), srgb(DIAL)
    def look(state):
        def f(u, v):
            C = np.tile(ink, (len(u), 1)); C[np.hypot((u + 0.2) / 0.26, (v + 0.02) / 0.2) < 1] = srgb("#FFF6DC")
            return C
        return f
    def lay_(state):
        hands_at(k, *BROWS[state]); D = Face(k, lambda a, b: w(np.asarray(a), -123.4, 408 + np.asarray(b)), w(0, 0, 408), "body", step=1.0, tag="lid", lift=0.001)
        for s in (1, -1):
            if state in ("Open", "Fierce"):
                c = w(EYEX * s, -123, EYEY); k.decal(m.steady(k, c, (0, -1, 0), (0, 0, 1), reach=0.0026), (0, -1, 0), np.array(EYEH) * U, look(state), eps=0.0028, rings=20, segs=60)
            else:
                Q = {"Shut": [(-17, 4), (-8, 11), (0, 13), (8, 11), (17, 4)], "Smile": [(-18, 12), (-9, -1), (0, -5), (9, -1), (18, 12)], "Squeeze": [(16, -8), (-14, 4), (16, 16)]}[state]
                for a in ([Q] if state != "Squeeze" else [Q[:2], Q[1:]]):
                    D.line(f"{s}{a[0]}", [(EYEX * s + x * s, EYEY - 408 + y) for x, y in a], 4.6 * U, INK, per=4 if state != "Squeeze" else 2, lift=0.001, surface="shell")
    eye_states(k, lay_); k.export(dest)


if __name__ == "__main__":
    orologiu(*args())
