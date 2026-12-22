# Felinaroi, the boulevard lamp (Carpathia No. 10218), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/felinaroi.py -- <the export's Felinaroi.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10218-Felinaroi.jpg) and its brief (CP-dex-4b, "218. Felinaroi: a
# boulevard lamp"): a street lamp of wrought iron that has learned to stand like a dancer. A great four-sided lantern for a
# head, its panes warm with the one tall flame that is all its face; a domed roof with a finial between two cat's ears of
# open ironwork; a narrow waist, two long bent legs that end in lion's paws; and for arms and tail three branches of iron
# that throw off curls as a vine throws tendrils, each arm with a small lantern hung from its last curl.
#
# The picture gives it no eyes, and none are given: its five eye states are its flame, which burns tall, sinks to an ember,
# is pinched, flares up red, or sits round and content, in the head and in both lanterns.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, slab, lathe, loop, srgb, smoothstep, unit, spline, outward, sibling, args

fr = sibling("frescanta")
v_, u_, m, mix, flat, noise = fr.v_, fr.u_, fr.m, fr.mix, fr.flat, fr.noise
TOWARD, RIGHT, UP = fr.TOWARD, fr.RIGHT, fr.UP

IRON, IRONLT, IRONDK = "#2B2927", "#55514C", "#1D1A19"
BRONZE, BRONZELT, RUST = "#4F3E36", "#7F6352", "#6E442E"
GLASS, AMBER, SHINE = "#DCC8AE", "#F4AE55", "#F3E9DA"
ORANGE, ORANGEDK, YELLOW, PALE = "#F28A2C", "#D9621C", "#FFCB4A", "#FFF0A6"
AT = fr.Place(512, 980, 0.001357, 0.0)
U = AT.U
W1, W2 = noise(2, 0.05, 0.02), noise(5, 0.07, 0.025)


def worn(P, base=BRONZE, light=BRONZELT, dark=IRON):
    """Old iron: bronze where hands and weather have rubbed it, dark in between, a touch of rust."""
    a, b = W1(P[:, 0] * 1.3 + P[:, 2], P[:, 1] + P[:, 2] * 0.7), W2(P[:, 2], P[:, 0] - P[:, 1]); C = mix(flat(base, len(P)), dark, smoothstep(0.0, 0.7, a) * 0.75); C = mix(C, light, smoothstep(0.05, 0.8, -a) * 0.6); return mix(C, RUST, smoothstep(0.35, 0.9, b) * 0.55)


def whole(bone, q=1.0):
    """The share of a branch: q of its own bone's, the rest the body's."""
    return None if q >= 1 else (lambda P: {bone: np.full(len(P), q), "body": np.full(len(P), 1 - q)})


def iron(k, name, P, R, bone, share=None, seg=10, tone=worn):
    """A round bar of iron through places, each with its thickness."""
    P = np.asarray(P, float); V, F = outward(tube(P, np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(np.atleast_1d(R))), np.atleast_1d(R)), seg=seg, per=1)); m.tint(k, name, (V, F), tone(V), bone, share=share, surface="metal")


def crozier(x, y, heading, length, hand, turn=450.0, power=2.0, n=28):
    """A curl as a smith makes it, on the picture: from (x, y) off at heading (degrees, 90 is up), winding tighter as it goes."""
    s = np.linspace(0, 1, n); a = np.radians(heading + hand * turn * s ** power); d = np.stack([np.cos(a), -np.sin(a)], 1) * length / (n - 1); return np.vstack([[x, y], [x, y] + np.cumsum((d[1:] + d[:-1]) / 2, axis=0)])


def curl(k, at, name, c, r, bone, share=None, t=0.0, seg=9, turn=450.0, power=2.0, knob=1.25, grow=1.72):
    """A curl of iron in the picture's plane at the depth t, thinning to a rolled end."""
    x, y, h, L, hand = c; Q = crozier(x, y, h, L * grow, hand, turn, power); P = at(Q[:, 0], Q[:, 1], np.full(len(Q), t)); q = np.linspace(0, 1, len(Q)); iron(k, name, P, r * U * (1.12 - 0.42 * q), bone, share, seg=seg)
    V, F = ell(P[-1], np.full(3, r * U * knob), sub=2); m.tint(k, name + "k", (V, F), worn(V), bone, share=share, surface="metal")


# ---- lanterns ----------------------------------------------------------------------------------------------------------------------
SIDES = [(np.array([0, -1.0, 0]), np.array([1.0, 0, 0])), (np.array([1.0, 0, 0]), np.array([0, 1.0, 0])), (np.array([0, 1.0, 0]), np.array([-1.0, 0, 0])), (np.array([-1.0, 0, 0]), np.array([0, -1.0, 0]))]


class Lantern:
    """Four panes that narrow downward in a frame of iron: c its middle at the foot of the panes, high the panes' height, top
    and low half its breadth above and below, all in pixels."""

    def __init__(self, k, tag, c, high, top, low, bone, share=None):
        self.k, self.tag, self.c, self.h, self.a, self.b, self.bone, self.share = k, tag, np.array(c, float), high, top, low, bone, share

    def half(self, v):
        return self.b + (self.a - self.b) * v

    def at(self, i, u, v, out=0.0):
        n, s = SIDES[i]; w = self.half(np.asarray(v, float)); return self.c + (n * (w + out)[..., None] + s * (np.asarray(u, float) * w)[..., None] + UP * (np.asarray(v, float) * self.h)[..., None]) * U

    def box(self, name, rows, tone=worn, bone=None):
        """A square moulding: rows of (half its breadth, height over the panes' foot)."""
        for j, ((w0, z0), (w1, z1)) in enumerate(zip(rows, rows[1:])):
            V, F = hull([self.c + np.array([x * w, y * w, z]) * U for w, z in ((w0, z0), (w1, z1)) for x in (-1, 1) for y in (-1, 1)], merge=0); m.tint(self.k, f"{self.tag}{name}{j}", (V, F), tone(V), self.bone, share=self.share, surface="metal")

    def frame(self, post, rail):
        for i in range(4):
            j = (i + 1) % 4; e = post
            V, F = hull([self.at(i, np.array(1.0), np.array(v)) * 1 + (SIDES[i][0] * a + SIDES[i][1] * b) * U for v in (-0.01, 1.01) for a, b in ((e * 0.35, e * 0.35), (-e, e * 0.35), (e * 0.35, -e), (-e, -e))], merge=0); m.tint(self.k, f"{self.tag}post{i}", (V, F), worn(V), self.bone, share=self.share, surface="metal")
            for n, v, w in (("sill", 0.0, 1.25), ("head", 1.0, 1.0)):
                g = rail * w / self.h; v0, v1 = (v, v + g) if v < 0.5 else (v - g, v); V, F = hull([self.at(i, np.array(u), np.array(q), o) for u in (-1, 1) for q in (v0, v1) for o in (e * 0.35, -e)], merge=0); m.tint(self.k, f"{self.tag}{n}{i}", (V, F), worn(V), self.bone, share=self.share, surface="metal")

    def glass(self, shine=True):
        for i in range(4):
            u, v = np.meshgrid(np.linspace(-1, 1, 11), np.linspace(0, 1, 13), indexing="ij"); d = np.hypot(u * 0.9 - FIRE[i][0], (v - 0.3) * 1.25); C = mix(flat(GLASS, u.size), AMBER, smoothstep(1.05, 0.25, d).ravel()); C = mix(C, "#B99E86", (smoothstep(0.55, 1.0, v) * 0.5 * smoothstep(0.3, 1.0, d)).ravel())
            P = self.at(i, u, v, -1.0); ix = np.arange(u.size).reshape(u.shape); F = np.stack([ix[:-1, :-1], ix[1:, :-1], ix[1:, 1:], ix[:-1, 1:]], -1).reshape(-1, 4); V = P.reshape(-1, 3)
            if (np.cross(V[F[0, 1]] - V[F[0, 0]], V[F[0, 2]] - V[F[0, 0]]) @ SIDES[i][0]) < 0:
                F = F[:, ::-1]
            m.tint(self.k, f"{self.tag}pane{i}", (V, F.tolist()), C, self.bone, share=self.share, glow="#FFC27A")
            if shine:
                for q, (a, b, w) in enumerate(((-0.98, 0.42, 0.2), (-0.98, 0.18, 0.075))):
                    self.plate(f"shine{i}{q}", i, [(a, b), (a, b + w), (a + (1 - b - w) * 0.92, 1.0), (a + (1 - b) * 0.92, 1.0)], SHINE, 0.2)

    def plate(self, name, i, pts, colour, lift, thick=1.2, glow="#FFD9A0"):
        """A flat piece on a pane, by points in its measures."""
        n, s = SIDES[i]; o = self.at(i, np.array(0.0), np.array(0.0), lift); ez = self.at(i, np.array(0.0), np.array(1.0), lift) - o; L = np.linalg.norm(ez); P = [(float((self.at(i, np.array(u), np.array(v), lift) - o) @ s), v * L) for u, v in pts]
        if len(P) > 6:
            P = spline([(a, b, 0) for a, b in P], per=3, closed=True)[:, :2]
        self.k.add(self.tag + name, slab(P, o, s, ez, thick * U), colour, self.bone, fuse=False, glow=glow)
        if self.share:
            self.k.parts[-1]["share"] = self.share

    def fire(self, state, size=1.0):
        """Its flame, on all four panes."""
        w, h, col, core, lean = STATES[state]
        for i in range(4):
            x, g = FIRE[i]; g *= size; put = lambda L, a, b, up: [(x + (p + lean * q * q) * a * g, 0.12 + up + q * b * g) for p, q in L]
            self.plate(f"fire{i}", i, put(TONGUES[state], w, h, 0), col, 1.4, glow="#FF9A40"); self.plate(f"heart{i}", i, put(HEART, w * 0.62, h * 0.56, 0.02), core, 2.6, glow="#FFD060"); self.plate(f"core{i}", i, put(HEART, w * 0.34, h * 0.3, 0.035), PALE, 3.6, glow="#FFF0A0")


FIRE = [(0.16, 1.0), (-0.1, 0.82), (0.16, 1.0), (-0.1, 0.82)]
FLAME = [(0, 0), (0.5, 0.03), (0.88, 0.15), (1.0, 0.3), (0.95, 0.46), (0.82, 0.38), (0.78, 0.52), (0.52, 0.66), (0.3, 0.8), (0.34, 1.0), (-0.06, 0.9), (-0.36, 0.74), (-0.26, 0.58), (-0.42, 0.45), (-0.55, 0.47), (-0.64, 0.62), (-0.78, 0.44), (-0.95, 0.3), (-0.9, 0.14), (-0.5, 0.03)]
EMBER = [(0, 0), (0.6, 0.05), (0.95, 0.3), (0.85, 0.65), (0.4, 0.9), (0.05, 1.0), (-0.4, 0.85), (-0.85, 0.6), (-0.95, 0.3), (-0.6, 0.05)]
WILD = [(0, 0), (0.55, 0.03), (0.92, 0.14), (1.0, 0.34), (1.12, 0.66), (0.76, 0.52), (0.62, 0.62), (0.6, 0.95), (0.3, 0.72), (0.06, 1.08), (-0.18, 0.72), (-0.52, 0.98), (-0.56, 0.62), (-0.76, 0.5), (-1.1, 0.7), (-1.0, 0.32), (-0.9, 0.14), (-0.5, 0.03)]
HEART = [(0, 0), (0.55, 0.06), (0.95, 0.24), (0.9, 0.48), (0.5, 0.68), (0.2, 1.0), (-0.1, 0.72), (-0.42, 0.62), (-0.85, 0.44), (-0.95, 0.22), (-0.55, 0.06)]
TONGUES = {"Open": FLAME, "Shut": EMBER, "Squeeze": FLAME, "Fierce": WILD, "Smile": EMBER}
STATES = {"Open": (0.52, 0.74, ORANGE, YELLOW, 0.0), "Shut": (0.36, 0.2, ORANGEDK, ORANGE, 0.0), "Squeeze": (0.3, 0.6, ORANGE, YELLOW, 0.55), "Fierce": (0.72, 0.78, "#E8481E", "#FFA030", 0.0), "Smile": (0.6, 0.46, ORANGE, YELLOW, 0.0)}


def add_head(k, at):
    """The lantern it looks out of, its roof, finial, crests, corner horns, and the two ears."""
    c = at(520, 345, 0); L = Lantern(k, "head", c, 142, 77, 49, "head"); L.glass(); L.frame(8, 9)
    L.box("cornice", [(78, 140), (84, 146), (92, 158), (92, 165)]); L.box("foot", [(50, 1), (54, -5), (54, -10), (40, -18)])
    dark = lambda P: mix(flat("#262321", len(P)), IRONLT, smoothstep(0.1, 0.9, W1(P[:, 0] * 2, P[:, 2])) * 0.4)
    z, w = np.linspace(-4, 66, 22), fr.around([(-4, 83), (10, 81), (24, 75), (38, 63), (52, 43), (61, 20), (66, 1)]); a = np.linspace(0, 2 * math.pi, 56, endpoint=False); x, y = (np.sign(q) * np.abs(q) ** (2 / 3.4) for q in (np.cos(a), np.sin(a))); P = at(520, 180, 0) + np.stack([x[:, None] * w(z), y[:, None] * w(z), np.tile(z, (56, 1))], -1) * U; fr.grid(k, "dome", P, dark(P.reshape(-1, 3)), "head", surface="metal", out=at(520, 190, 0), closed=True)
    for i in range(4):                                                                                                # ribs down the dome's four edges
        a = math.radians(45 + 90 * i); P = [at(520, 180 - z, 0) + np.array([math.cos(a), math.sin(a), 0]) * w * 1.17 * U for z, w in ((-2, 83), (10, 81), (24, 74), (38, 62), (51, 45), (60, 23))]; iron(k, f"rib{i}", spline(P, per=4), 3.6 * U, "head", seg=7)
    V, F = lathe(at(520, 124, 0), UP, [(q * U, h * U) for q, h in ((0, -4), (22, -4), (22, 3), (12, 8), (10, 18), (19, 22), (19, 28), (12, 31), (15, 40), (13, 49), (5, 60), (0, 65))], seg=20); m.tint(k, "finial", (V, F), worn(V), "head", surface="metal")
    top = 345 - 165
    for i in range(4):
        n, s = SIDES[i]; o = c + (n * 88 + UP * 165) * U; put = lambda Q, off=0.0: o + s * (Q[:, :1] * U) + UP * (-Q[:, 1:] * U) + n * off * U
        for g in (1, -1):                                                                                             # a crest over each pane: two curls that meet under a palmette
            Q = crozier(-84, 0, 28, 126, -1, 420, 3.4); Q = Q * (1, 0.95) + (0, -3); Q[:, 0] *= g; P = put(Q); iron(k, f"crest{i}{g}", P, np.array([5.5, 6.5, 5.5]) * U, "head", seg=8); V, F = ell(P[-1], np.full(3, 8 * U), sub=2); m.tint(k, f"crestk{i}{g}", (V, F), worn(V), "head", surface="metal")
        for g, h, w in ((-0.8, 34, 6), (0, 52, 8.5), (0.8, 34, 6)):
            iron(k, f"palm{i}{g}", put(np.array([(g * 6, -4.0), (g * 16, -h * 0.55), (g * 26, -h)])), np.array([w * 0.8, w, 1.2]) * U, "head", seg=8)
        d = unit(*(n + s)); q = c + (n + s) * 90 * U + UP * 162 * U; iron(k, f"horn{i}", spline([q - d * 4 * U, q + (d * 9 + UP * 9) * U, q + (d * 15 + UP * 21) * U, q + (d * 27 + UP * 33) * U], per=4), np.array([10, 9, 6.5, 1.5]) * U, "head", seg=9)
    for tag, s, x0 in (("L", -1, 447), ("R", 1, 585)):                                                                      # ears of open ironwork
        e = lambda L: [(x0 + s * a, b, 12 * s) for a, b in L]; outer = spline(at.line(e([(18, 176), (26, 150), (26, 122), (15, 78)])), per=5); inner = spline(at.line(e([(15, 78), (-8, 92), (-28, 112), (-42, 134)])), per=5)
        iron(k, "ear" + tag, outer, np.array([8, 8.5, 8, 6.5]) * U, "head"); iron(k, "ear_" + tag, inner, np.array([6.5, 8, 8.5, 8]) * U, "head"); V, F = ell(outer[-1], np.full(3, 7.5 * U), sub=2); m.tint(k, "eartip" + tag, (V, F), worn(V), "head", surface="metal")
        curl(k, at, "earcurl" + tag, (x0 + s * 18, 142, 90 + s * 18, 74, s), 5.2, "head", t=12 * s, turn=400); curl(k, at, "earcurl_" + tag, (x0 + s * 20, 152, 90 + s * 60, 40, s * -1), 4.6, "head", t=12 * s, turn=330)
    for tag, x, y, s, t in (("a", 434, 296, -1, -40), ("c", 602, 296, 1, 26)):                       # three tendrils on a post
        for j, (h, L_, hand, dy) in enumerate(((66, 44, -1, 0), (-40, 38, 1, 6))):
            curl(k, at, f"side{tag}{j}", (x, y + dy, 90 + s * (h - 90) * -1 if s < 0 else h, L_, hand * s), 5.2, "head", t=t, turn=400)
    V, F = lathe(at(512, 402, 0), UP, [(q * U, h * U) for q, h in ((0, 0), (17, 0), (17, 6), (13, 10), (11, 24), (15, 34), (22, 41), (0, 41))], seg=20); m.tint(k, "neck", (V, F), worn(V), "head", surface="metal")
    for s in (1, -1):
        for j, (t, x) in enumerate(((14, 14), (-14, 8))):
            curl(k, at, f"neckcurl{s}{j}", (512 + s * x, 376, 90 - 70 * s, 40, -s), 4.6, "head", t=t, turn=360)
    return L


def add_trunk(k, at):
    row = lambda x, y, w, f, b, t=0: (at(x, y, t), w * U, f * U, b * U)
    R = [row(512, 396, 12, 11, 11), row(511, 410, 24, 17, 17), row(509, 424, 34, 23, 22), row(508, 444, 34, 25, 21), row(507, 468, 27, 21, 17), row(506, 490, 22, 17, 14), row(508, 512, 26, 19, 17), row(511, 540, 37, 23, 24), row(512, 566, 42, 25, 27), row(512, 588, 34, 23, 23), row(512, 602, 17, 14, 14)]
    k.add("trunk", m.loft([(p, w, b, f) for p, w, f, b in R], TOWARD, per=5, seg=28, sq=2.3, side=RIGHT), IRON, "body", surface="metal")


LEGS = {"legL": [(484, 578, -14, 20), (478, 620, -8, 18.5), (479, 668, 2, 16), (488, 712, 10, 13.5), (494, 748, 8, 13.5), (491, 790, 0, 11), (481, 842, -6, 9.5), (472, 892, -8, 9.5)],
        "legR": [(538, 578, 14, 21), (548, 620, 22, 19.5), (560, 668, 30, 17), (576, 712, 36, 14.5), (588, 748, 34, 14), (597, 790, 24, 11.5), (610, 842, 14, 10), (619, 894, 8, 10)]}
FEET = {"legL": ((472, 892, -8), (-0.80, 0.60)), "legR": ((619, 894, 8), (0.16, 0.987))}


def add_legs(k, at):
    """Long bent legs, a knob at the knee; paws like a lion's under an old table, a curl for a heel."""
    for bone, L in LEGS.items():
        k.add("shank" + bone, tube([at(*p[:3]) for p in L], [p[3] * U for p in L], seg=16, per=5), IRON, bone, surface="metal")
        j = L[4]; k.add("knee" + bone, ell(at(j[0] + 3, j[1] - 2, j[2] - 3), np.array([14, 14, 18]) * U, sub=3), BRONZE, bone, surface="metal")
        (x, y, t), (dx, dt) = FEET[bone]; o = np.array(at(x, y, t)); f = RIGHT * dx + TOWARD * dt; s = np.cross(f, UP); p = lambda a, b, h: o * (1, 1, 0) + (f * a + s * b) * U + UP * h * U
        S = [tube([o + UP * 10 * U, o - UP * 2 * U, p(16, 0, 60), p(38, 0, 36), p(58, 0, 20)], np.array([10, 12, 15.5, 18, 17]) * U, seg=14, per=5), tube([p(56, -14, 18), p(56, 14, 18)], np.array([15, 15]) * U, seg=12, per=3)]
        for b in (-19, 0, 19):
            S.append(ell(p(72 - abs(b) * 0.35, b, 14), np.array([12.5, 12.5, 13.5]) * U, sub=3))
        S.append(tube([o - UP * 6 * U, p(-10, 0, 56), p(-16, 0, 30), p(-15, 0, 9), p(-24, 0, 7.5)], np.array([9, 9.5, 7, 7.5, 6.5]) * U, seg=10, per=4))
        P, F = m.melt(k, S, 0.0052, 2); m.tint(k, "paw" + bone, (P, F), worn(P), bone, surface="metal")
        for i, b in enumerate((-19, 0, 19)):
            a = 80 - abs(b) * 0.35; iron(k, f"claw{bone}{i}", spline([p(a - 3, b, 17), p(a + 8, b * 1.06, 13), p(a + 12, b * 1.08, 2.5)], per=3), np.array([5.8, 5, 1.0]) * U, bone, seg=8, tone=lambda V: flat("#A28A76", len(V)))
        for i, (a, e) in enumerate(((0.0, 1), (math.pi / 2, 1), (-math.pi / 2, 1), (math.pi, 1.2))):                       # a ruff of curls at the ankle
            w = f * math.cos(a) + s * math.sin(a); q = crozier(0, 0, 80, 72 * e, -1, 400, 1.7, n=20); V = o + w * ((q[:, :1] + 8) * U) + UP * ((-q[:, 1:] - 12) * U); iron(k, f"ruff{bone}{i}", V, np.array([6.5, 5.5, 4.6]) * U, bone, seg=8); V, F = ell(V[-1], np.full(3, 6.8 * U), sub=2); m.tint(k, f"ruffk{bone}{i}", (V, F), worn(V), bone, surface="metal")


ARML = [(480, 418, -20), (462, 456, -18), (424, 486, -16), (390, 493, -14), (356, 480, -12), (323, 454, -11), (296, 438, -10), (263, 432, -9), (233, 446, -8), (219, 477, -8), (227, 503, -8), (250, 515, -8), (272, 503, -8), (274, 483, -8), (260, 473, -8), (250, 484, -8)]
ARMR = [(540, 418, 20), (566, 454, 20), (607, 474, 20), (647, 467, 20), (683, 440, 20), (710, 400, 19), (731, 356, 18), (761, 317, 17), (800, 302, 16), (834, 314, 15), (852, 347, 15), (842, 378, 15), (818, 390, 15), (797, 377, 15), (799, 357, 15), (816, 352, 15), (820, 364, 15)]
LEAVESL = [(424, 484, 172, 62, -1, 7), (353, 476, 112, 132, -1, 8), (308, 440, 122, 108, -1, 7.5), (341, 472, 178, 70, 1, 7), (309, 445, 196, 40, 1, 6), (388, 495, 198, 134, 1, 8), (242, 436, 165, 40, -1, 6), (221, 458, 205, 40, -1, 6)]
LEAVESR = [(630, 468, 4, 64, 1, 7), (690, 428, 82, 118, 1, 8), (715, 385, 95, 100, 1, 7.5), (739, 330, 82, 52, 1, 6.5), (724, 372, 38, 76, -1, 7), (707, 412, 28, 76, -1, 7), (655, 470, -2, 112, -1, 8), (818, 302, 12, 50, 1, 6.5)]
TAIL = [(530, 545, -34), (545, 585, -46), (562, 622, -52), (597, 670, -54), (647, 704, -54), (700, 717, -52), (747, 698, -50), (777, 660, -50), (783, 620, -50), (767, 584, -50), (727, 571, -50), (693, 587, -50), (681, 620, -50), (698, 648, -50), (726, 649, -50), (738, 630, -50), (726, 613, -50), (715, 623, -50)]
LEAVEST = [(600, 668, -10, 104, 1, 7), (668, 710, 12, 62, 1, 6.5), (744, 698, 72, 46, 1, 6), (780, 634, 122, 34, 1, 5.5), (757, 581, 205, 32, 1, 5.5)]


def add_branches(k, at):
    out = []
    for tag, bone, L, leaves, r, s in (("armL", "armL", ARML, LEAVESL, [14, 14, 13.5, 13, 12.5, 12, 11.5, 11, 11, 11, 11, 10.5, 9.5, 8.5, 7.5, 6.5], 0.5), ("armR", "armR", ARMR, LEAVESR, [14, 14, 13.5, 13, 12.5, 12, 11.5, 11, 11, 11, 11, 11, 10.5, 9.5, 8.5, 7.5, 6.5], 0.5), ("tail", "tail", TAIL, LEAVEST, [15, 15, 14.5, 14, 13.5, 13, 12.5, 12, 12, 12, 11.5, 11, 10.5, 10, 9.5, 8.5, 7.5, 6.5], 1.0)):
        q = whole(bone, s); P = spline(at.line(L), per=6); iron(k, tag, P, np.array(r) * U, bone, q, seg=12); V, F = ell(P[-1], np.full(3, 9.5 * U), sub=2); m.tint(k, tag + "knob", (V, F), worn(V), bone, share=q, surface="metal")
        A = np.array(L, float)
        for i, (x, y, h, n, hand, w) in enumerate(leaves):
            t = A[np.argmin(np.hypot(A[:, 0] - x, A[:, 1] - y)), 2]; curl(k, at, f"{tag}leaf{i}", (x, y, h, n, hand), w, bone, q, t=t)
        out.append(q)
    for tag, bone, q, x, y, t, g in (("lampL", "armL", out[0], 251, 663, -8, 1.0), ("lampR", "armR", out[1], 823, 538, 15, 1.04)):
        c = at(x, y, t); L = Lantern(k, tag, c, 80 * g, 36 * g, 25 * g, bone, q); L.glass(shine=False); L.frame(6, 7); L.box("roof", [(38 * g, 78 * g), (46 * g, 86 * g), (46 * g, 92 * g), (33 * g, 101 * g), (24 * g, 113 * g), (12 * g, 121 * g), (12 * g, 127 * g)]); L.box("base", [(28 * g, 1), (28 * g, -7), (19 * g, -14), (13 * g, -22), (8, -30)])
        V, F = ell(c - UP * 37 * U, np.full(3, 7.5 * U), sub=2); m.tint(k, tag + "drop", (V, F), worn(V), bone, share=q, surface="metal")
        for j, (dz, w, h, d) in enumerate(((146 * g, 9, 18, RIGHT), (131 * g, 7.5, 9, TOWARD))):
            a = np.linspace(0, 2 * math.pi, 20, endpoint=False); o = c + UP * dz * U; V, F = loop([o + (d * math.cos(b) * w * (1.0 if j else 1.1) + UP * math.sin(b) * h) * U for b in a], 4.4 * U, seg=8, per=1); m.tint(k, f"{tag}link{j}", (V, F), worn(V), bone, share=q, surface="metal")
        yield L


def add_ornament(k, at, tree):
    """The curls laid on its breast and hips, before and behind."""
    for back in (False, True):
        g = "b" if back else ""
        for i, (x, y, h, L, hand, r) in enumerate(((507, 476, 97, 84, 1, 4.2), (507, 498, 128, 40, 1, 3.4), (507, 496, 262, 104, -1, 4.2), (507, 528, 240, 40, -1, 3.2))):
            for s in (1, -1):
                Q = crozier(x, y, h, L * 1.6, hand, 440, 2.0, n=26); Q[:, 0] = 508 + (Q[:, 0] - 508) * s
                v_.drawn(k, tree, at, f"trace{g}{i}{s}", [tuple(q) for q in Q], [r, r, r * 0.8], BRONZELT, "body", back=back, per=2, far=200, seg=7)
    for s in (1, -1):
        X = lambda x: 510 + (x - 510) * -s; f = lambda h: h if s < 0 else 180 - h
        for j, (x, y, h, L, hand, w, t) in enumerate(((494, 410, 184, 104, -1, 6.5, 16), (456, 413, 196, 44, 1, 5, 16), (496, 598, 138, 106, -1, 6, 20), (464, 562, 205, 48, 1, 5, 14))):
            curl(k, at, f"wing{s}{j}", (X(x), y, f(h), L, hand * -s), w, "body", t=t)


def felinaroi(src, out):
    k = Kit(src, coat="metal"); at = AT; add_trunk(k, at); add_legs(k, at); tree = m.tree_of(k._fuse(0.0062, 3)); add_ornament(k, at, tree); lamps = [add_head(k, at)] + list(add_branches(k, at))
    def skin(P, C):
        px, py, t = at.back(P); C = mix(C, IRONLT, smoothstep(0.1, 0.9, W1(P[:, 0], P[:, 2] * 0.4)) * 0.5); return mix(C, worn(P), smoothstep(690, 800, py) * 0.85 + smoothstep(0.3, 0.9, W2(px * 0.004, P[:, 2] * 0.35)) * 0.35)
    u_.build(k, skin, voxel=0.0062, smooth=3, band=0.008, wband=0.03)
    def lay(state):
        for i, L in enumerate(lamps):
            L.fire(state, 1.0 if i == 0 else 1.04)
    eye_states(k, lay); k.export(out)


def eye_states(k, lay):
    """The kit's five states for eyes that are loose pieces, some of them hung on two bones."""
    from sculptkit import EYE_STATES
    for s in EYE_STATES:
        lay(s); u_.build(k, None, name=f"eyes.{s}", surface=k.name)


if __name__ == "__main__":
    felinaroi(*args())
