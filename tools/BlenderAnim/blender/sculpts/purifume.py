# Purifume (No. 5110 of our own, grown from Weezing-Galar) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/purifume.py -- <the export's Purifume.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/5110-Purifume.jpg): three pocked balls of slag in a heap, the third
# risen between the two, each in a black top hat, with a glare of pale green light and a long moustache of mist curled at
# both ends; brick chimney pots stand out of them and breathe a great cloud of clean green mist behind the topmost hat;
# a small fourth ball hangs beneath and lets out the last of the fumes.
# Everything is placed as the front camera sees the drawing: cam(X, Y, depth) takes its pixels.
# To be shared: `tophat` (a silk hat on any axis), `pot` (a brick chimney pot), `billows` (puffs fused into one lit cloud,
# their folds painted), `Ball` (a face's places on a ball by the direction it looks and its roll).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, torus, lathe, srgb, unit, spline, frames, smoothstep, inside, outward, axes, sibling, args

ho = sibling("hoarsteed")
ramp, Bird, cutout, so, ex, tone = ho.ramp, ho.Bird, ho.cutout, ho.so, ho.ex, ho.tone
states = sibling("raitenko").states

SLAG, SLAGD, SLAGL = "#545158", "#2F2D34", "#6F6B75"
HAT = ("#29292C", "#505056", "#141416")
BRICK, BRICK2, MORTAR = "#94594A", "#A66B58", "#472A24"
MIST = ((0, "#7FC8A4"), (0.35, "#A5DDB5"), (0.7, "#CFEDBE"), (1, "#E4F5C4"))
GLOW = (0.2, 0.48, 0.25)
LIT, HEART = "#CDFB8E", "#F6FFC4"
Q = 0.00113
RIGHT, AWAY = unit(0.853, 0.522, 0), unit(-0.522, 0.853, 0)
UP = np.array([0, 0, 1.0])


def cam(X, Y, depth=0.0):
    """A place of the drawing as the front camera sees it: its pixels, and how far behind the heap's middle."""
    return RIGHT * (X - 512) * Q + AWAY * depth + UP * (0.905 - (Y - 150) * Q)


class Ball:
    """A ball with a face: yaw the way it looks in degrees round from the front toward +X, roll how it leans to the viewer's right."""

    def __init__(self, tag, c, r, yaw, roll, bone):
        self.tag, self.c, self.r, self.bone = tag, np.array(c, float), r, bone; y, q = math.radians(yaw), math.radians(roll)
        self.f = np.array([math.sin(y), -math.cos(y), 0]); s = np.array([math.cos(y), math.sin(y), 0]); self.s, self.u = s * math.cos(q) - UP * math.sin(q), UP * math.cos(q) + s * math.sin(q)

    def way(self, az, el):
        a, e = np.radians(az), np.radians(el); return self.f * math.cos(a) * math.cos(e) + self.s * math.sin(a) * math.cos(e) + self.u * math.sin(e)

    def flat(self, u, v, l=0.0):
        """A place told in shares of the radius across and up the face, brought back on to the ball, and past its edge let go forward."""
        u, v, l = (np.asarray(q, float) for q in np.broadcast_arrays(u, v, l)); d = np.sqrt(np.maximum(1 - u * u - v * v, 0.16))
        P = self.c + (self.s * u[..., None] + self.u * v[..., None] + self.f * d[..., None]) * self.r; n = P - self.c; return P + n / np.linalg.norm(n, axis=-1, keepdims=True) * l[..., None]


class Spot:
    """A place for an eye on a ball, u outward and v up of it."""

    def __init__(self, ball, az, el, side):
        n = ball.way(az, el); self.n = n; self.p = ball.c + n * ball.r; x = unit(*(ball.s - n * (ball.s @ n))); self.y = np.cross(n, x) * np.sign(np.cross(n, x) @ ball.u); self.x = x * side; self.c, self.r = ball.c, ball.r

    def at(self, u, v, l):
        q = self.p - self.c + self.x * np.ravel(u)[:, None] + self.y * np.ravel(v)[:, None]; return self.c + q / np.linalg.norm(q, axis=1, keepdims=True) * (self.r + np.ravel(np.broadcast_to(l, np.shape(u))))[:, None]


def tophat(b, name, c, d, r, h, bone, side, tones=HAT, brim=1.72, m=44):
    """A silk hat: c the brim's middle, d the way it stands, r the crown's radius at its foot, h its height; the brim curls up on
    either hand (side) and dips before and behind."""
    d = unit(*d); x = unit(*(np.array(side, float) - d * (np.array(side, float) @ d))); y = np.cross(d, x); a = np.linspace(0, 2 * math.pi, m, endpoint=False); t = h * 0.022 + 0.006
    prof = [(0.0, -t), (brim * 0.7, -t), (brim * 0.96, -t * 0.7), (brim, 0.0), (brim * 0.97, t * 0.8), (brim * 0.7, t * 0.55), (1.02, t * 0.8), (1.0, h * 0.02), (0.965, h * 0.25), (0.985, h * 0.255), (0.985, h * 0.262), (0.975, h * 0.5), (1.03, h * 0.75), (1.13, h * 0.97), (1.11, h), (1.05, h * 1.005), (0.0, h * 1.0)]
    G = []
    for k, z in prof:
        curl = 0.36 * r * np.clip((k - 1.0) / (brim - 1.0), 0, 1) ** 1.7 * np.cos(a) ** 2 - 0.1 * r * np.clip((k - 1.0) / (brim - 1.0), 0, 1) * np.sin(a) ** 2
        G.append(c + (x * np.cos(a)[:, None] + y * np.sin(a)[:, None] * (0.94 if k > 1.2 else 1.0)) * max(k, 0.002) * r + d * (z + curl)[:, None])
    V, F = ex.solid(np.array(G)); C = tone(V, F, tones); z = np.append(np.repeat([p[1] for p in prof], m), [0, h]); k = np.append(np.repeat([p[0] for p in prof], m), [0, 0]); A = np.append(np.tile(a, len(prof)), [0, 0])
    band = (z > 0.0) & (z < h * 0.258) & (k < 1.05); C[band] = C[band] * 0.45                                              # the ribbon
    w = x * np.cos(A)[:, None] + y * np.sin(A)[:, None]; g = np.exp(-(((w @ unit(0.1, -0.95, 0.2)) - 0.93) / 0.035) ** 2) * (z > h * 0.27) * (z < h * 0.99) * 0.55; C = C * (1 - g[:, None]) + srgb("#77777F") * g[:, None]    # silk
    b.add(name, (V, F), None, bone, tint=C, fuse=False, surface="cloth")


def pot(b, name, p, d, r, L, bone, rows=5, m=30, seed=0):
    """A chimney pot of bricks: from p along d, r its radius, with a wider rim and a dark bore."""
    d = unit(*d); x, y = axes(d); a = np.linspace(0, 2 * math.pi, m, endpoint=False); rs = np.random.RandomState(seed); G, C = [], []; tone_ = rs.uniform(0, 1, (rows + 2, 6))
    def ring(k, z, col):
        G.append(p + (x * np.cos(a)[:, None] + y * np.sin(a)[:, None]) * r * k + d * z); C.append(np.broadcast_to(col, (m, 3)))
    n = 5
    for i in range(rows):
        z0, z1 = L * 0.84 * i / rows, L * 0.84 * (i + 1) / rows; j = np.arange(m) + (i % 2) * 2; brick = j // n % 6; seam = (j % n == 0)[:, None]; k = 1.12 - 0.16 * (i / rows)
        c = srgb(BRICK) * (1 - tone_[i, brick][:, None]) + srgb(BRICK2) * tone_[i, brick][:, None]; c = np.where(seam, srgb(MORTAR), c)
        ring(k * 0.95, z0, srgb(MORTAR)); ring(k, z0 + (z1 - z0) * 0.2, c); ring(k * 0.99, z1 - (z1 - z0) * 0.06, c)
    for k, z, c in ((1.0, 0.845, MORTAR), (1.22, 0.86, BRICK), (1.26, 0.92, BRICK2), (1.22, 1.0, BRICK2), (0.86, 1.0, BRICK), (0.84, 0.9, "#1B1214")):
        ring(k, L * z, srgb(c))
    V, F = ex.solid(np.array(G)); C = np.vstack(C + [srgb(BRICK)[None], srgb("#1B1214")[None]]); C = C * (0.7 + 0.35 * ex.lit(V, F, ("#606060", "#C0C0C0", "#FFFFFF")).mean(1))[:, None]
    b.add(name, (V, F), None, bone, tint=np.clip(C, 0, 1), fuse=False, surface="shell"); return p + d * L


def billows(b, name, puffs, bone, voxel=0.0125, smooth=5, tubes=(), stops=MIST, low=None, fold=0.55, dim=1.0):
    """Puffs (centre, radius) and tapering wisps (points, radii) fused into one lit cloud, blue-green beneath and yellow above,
    each fold between two puffs drawn in a deeper tone."""
    k = b.k; kept, k.parts = k.parts, []
    for i, (c, r) in enumerate(puffs):
        k.add(f"m{i}", ell(c, (r * (1 + 0.08 * math.sin(2.4 * i)), r * (1 + 0.08 * math.sin(1.3 * i + 1)), r * (0.96 + 0.08 * math.sin(3.1 * i))), sub=3), "#FFFFFF", bone)
    for i, (P, R) in enumerate(tubes):
        k.add(f"t{i}", tube(P, R, seg=12, per=5), "#FFFFFF", bone)
    P, F = k._fuse(voxel, smooth); k.parts = kept; P, F = outward((P, F)); C0, R0 = np.array([p[0] for p in puffs]), np.array([p[1] for p in puffs])
    N = ex.lit(P, F, ("#000000", "#808080", "#FFFFFF"), way=(0.1, -0.35, 0.93)).mean(1); D = np.linalg.norm(P[:, None] - C0[None], axis=2) / R0[None] - 1; q = np.sort(D * R0[None], 1); i = D.argmin(1)
    z = (P[:, 2] - low[0]) / (low[1] - low[0]) if low else (P[:, 2] - P[:, 2].min()) / np.ptp(P[:, 2]); own = (P[:, 2] - C0[i, 2]) / R0[i]
    C = ramp(np.clip(0.4 * z + 0.34 * own + 0.36, 0, 1), list(stops)); g = fold * inside(q[:, 1] - q[:, 0] - 0.0035, 0.007) * (D.min(1) < 0.12) if len(puffs) > 1 else 0 * z
    C = C * (1 - g[:, None]) + srgb("#5FAE8C") * g[:, None]; C = C * dim * (0.84 + 0.2 * smoothstep(0.05, 0.6, N))[:, None]
    b.add(name, (P, F), None, bone, tint=np.clip(C, 0, 1), fuse=False, glow=GLOW, surface="skin")


# half of a moustache in shares of the ball's radius: from under the nose out, down, up again and round into its curl; and its thickness there
WHISK = [(-0.06, 0.02), (0.06, 0.07), (0.2, 0.075), (0.36, -0.03), (0.54, -0.17), (0.74, -0.22), (0.92, -0.13), (0.985, 0.05), (0.93, 0.2), (0.81, 0.245), (0.725, 0.175), (0.745, 0.085), (0.81, 0.085)]
THICK = [0.05, 0.1, 0.125, 0.128, 0.118, 0.1, 0.082, 0.07, 0.06, 0.05, 0.041, 0.032, 0.012]


def moustache(b, ball, v0, grow=1.0, stops=((0, "#A9DDB6"), (0.4, "#B9E4B6"), (1, "#DDF2BE"))):
    for s in (1, -1):
        W = np.array(WHISK) * grow; L = ball.flat(W[:, 0] * s, W[:, 1] + v0, 0.0); L = spline(L, n=56); t = np.linspace(0, 1, 56); R = np.interp(t, np.linspace(0, 1, len(THICK)), THICK) * ball.r * grow
        L = L + (L - ball.c) / np.linalg.norm(L - ball.c, axis=1, keepdims=True) * (R * 0.55)[:, None]
        T, A, B = frames(L, face=ball.f); m = 14; a = np.linspace(0, 2 * math.pi, m, endpoint=False); V, F = ex.solid(L[:, None] + A[:, None] * (np.cos(a)[None] * R[:, None])[..., None] + B[:, None] * (np.sin(a)[None] * R[:, None] * 0.8)[..., None])
        N = np.vstack([(A[:, None] * np.cos(a)[None, :, None] + B[:, None] * np.sin(a)[None, :, None]).reshape(-1, 3), ball.f[None], ball.f[None]]); l = N @ unit(*(ball.u + ball.f * 0.45)); C = ramp(np.append(np.repeat(t, m), [0, 1]), list(stops))
        C = C * np.interp(l, [-0.75, -0.45, -0.2, 0.3, 0.8], [0.4, 0.5, 0.86, 1.0, 1.06])[:, None]; b.add(f"{ball.tag}whisk{s}", (V, F), None, ball.bone, tint=np.clip(C, 0, 1), fuse=False, glow=GLOW, surface="hair")


L_ = Ball("left", cam(376, 662, -0.01), 0.166, 2, -14, "body")
R_ = Ball("right", cam(686, 630, 0.0), 0.155, 44, 14, "small")
T_ = Ball("top", cam(520, 470, 0.045), 0.16, 40, 1, "third")
BALLS = (L_, R_, T_)
LOW = (cam(548, 742, 0.02), 0.078)


def pocks(b, ball, spots):
    """Craters: a rim fused on the ball and a dark floor in it."""
    for i, (az, el, r) in enumerate(spots):
        n = ball.way(az, el); p = ball.c + n * ball.r; b.add(f"{ball.tag}rim{i}", torus(p + n * r * 0.02, n, r, r * 0.33, seg=20, rseg=8), SLAG, ball.bone)
        b.paint(lambda P, p=p, n=n, r=r: 0.8 * inside(np.abs(np.linalg.norm(P - p, axis=1) - r * 1.08) - r * 0.2, 0.004) * ((P - p) @ (UP - n * n[2]) > -r * 0.4), SLAGL, on=[ball.tag])
        b.paint(lambda P, p=p, n=n, r=r: inside(np.linalg.norm(P - p, axis=1) - r * 0.8, 0.005), "#28262D", on=[ball.tag])


def add_balls(b):
    for q in BALLS:
        b.add(q.tag, ell(q.c, (q.r,) * 3, sub=5), SLAG, q.bone)
    b.add("core", ell(cam(526, 590, 0.05), (0.085, 0.085, 0.095)), SLAGD, "body")
    c, r = LOW; b.add("low", ell(c, (r,) * 3), "#46434B", "body"); m = unit(*(RIGHT * 0.1 - AWAY * 0.62 - UP * 0.75)); p = c + m * r
    b.add("lowrim", torus(p - m * 0.004, m, 0.036, 0.0105, seg=24, rseg=10), "#46434B", "body"); b.paint(lambda P: inside(np.linalg.norm(P - p, axis=1) - 0.032, 0.006), "#1D1B21", on=["low"])
    pocks(b, L_, ((38, 42, 0.031), (62, 14, 0.019), (66, -14, 0.022), (34, -46, 0.026), (-14, -52, 0.026), (8, -60, 0.014), (-78, 8, 0.027), (-120, 30, 0.032), (-140, -20, 0.036), (160, 20, 0.026), (175, -25, 0.03), (-165, 50, 0.022), (110, -35, 0.028)))
    pocks(b, R_, ((-58, 30, 0.024), (-66, 2, 0.013), (-54, -34, 0.026), (-20, -50, 0.015), (14, -46, 0.027), (64, -22, 0.026), (100, 14, 0.031), (128, -26, 0.03), (150, 30, 0.028), (178, -4, 0.032), (-120, -20, 0.027), (-150, 26, 0.024)))
    pocks(b, T_, ((-54, 36, 0.032), (-34, 40, 0.014), (-66, 4, 0.014), (-60, -16, 0.02), (-88, 14, 0.028), (82, 10, 0.027), (110, 34, 0.018), (140, 6, 0.032), (170, 30, 0.022), (-170, -14, 0.036), (-130, 22, 0.027), (155, -34, 0.022)))
    rs = np.random.RandomState(110)
    for q in BALLS:                                                            # knobs that break the outline
        for i, d in enumerate(((-100, -44), (-70, -62), (95, -52), (60, -66), (130, 52), (-120, 58), (170, -58), (92, 40), (-95, 44), (0, -80))):
            n = q.way(*d); s = rs.uniform(0.02, 0.031); b.add(f"{q.tag}knob{i}", ell(q.c + n * (q.r - 0.004), (s, s, s * 0.8), sub=3), SLAG, q.bone)
    on = ["left", "right", "top"]
    def own(P):
        D = np.stack([np.linalg.norm(P - q.c, axis=1) - q.r for q in BALLS], 1); i = D.argmin(1); C = np.array([q.c for q in BALLS])[i]; r = np.array([q.r for q in BALLS])[i]; return (P - C) / r[:, None]
    b.paint(lambda P: 0.75 * smoothstep(-0.25, -0.8, own(P) @ unit(0.2, -0.45, 0.87)), SLAGD, on=on); b.paint(lambda P: 0.6 * smoothstep(0.45, 0.9, own(P) @ unit(0.3, -0.6, 0.74)), SLAGL, on=on)


def add_faces(b):
    for q, el, v0, g in ((L_, 9, -0.13, 1.06), (R_, 9, -0.12, 1.06), (T_, 17, 0.02, 1.0)):
        moustache(b, q, v0, g)
        for s in (1, -1):                                                      # the brows: ridges of slag that run down to the nose
            P = [q.flat(s * u, v + math.sin(math.radians(el)), 0.004) for u, v in ((0.07, 0.06), (0.18, 0.15), (0.34, 0.235), (0.5, 0.255), (0.6, 0.2))]
            V, F = outward(tube(P, np.array([0.03, 0.072, 0.08, 0.06, 0.02]) * q.r, seg=10, per=5)); b.add(f"{q.tag}brow{s}", (V, F), None, q.bone, tint=tone(V, F, ("#403D44", "#5E5A64", "#262429")), fuse=False, surface="shell")
        b.add(f"{q.tag}mouth", cutout(lambda u, v, l, q=q: q.flat(np.ravel(u) + 0.03, np.ravel(v) + v0 - 0.3, np.ravel(np.broadcast_to(l, np.shape(u)))), so.stroke([(-0.13, -0.05), (-0.05, 0.02), (0.05, 0.02), (0.13, -0.05)], 0.055), 0.003, 0.008, 0.06), "#1D1B21", q.bone, fuse=False, surface="skin")


def add_hats(b):
    tophat(b, "hattop", cam(526, 337, 0.045), UP + RIGHT * 0.03, 0.079, 0.166, "third", RIGHT)
    d = unit(*(UP * 0.93 - RIGHT * 0.36)); tophat(b, "hatleft", L_.c + unit(*(UP * 0.8 - RIGHT * 0.52)) * L_.r * 0.92, d, 0.067, 0.142, "body", RIGHT)
    d = unit(*(UP * 0.93 + RIGHT * 0.36 + AWAY * 0.05)); tophat(b, "hatright", R_.c + unit(*(UP * 0.84 + RIGHT * 0.5)) * R_.r * 0.93, d, 0.065, 0.138, "small", RIGHT)


def add_pots(b):
    """The row of pots, front and back; gives the mouth of each."""
    M = {}
    for i, (nm, q, d, a, r, L) in enumerate((("tl", T_, RIGHT * -0.86 + UP * 0.6 + AWAY * 0.12, RIGHT * -0.55 + UP * 0.9 + AWAY * 0.15, 0.03, 0.115), ("tr", T_, RIGHT * 0.86 + UP * 0.55 + AWAY * 0.25, RIGHT * 0.52 + UP * 0.9 + AWAY * 0.2, 0.026, 0.1),
                                            ("rf", R_, RIGHT * -0.32 + UP * 0.68 - AWAY * 0.66, RIGHT * -0.1 + UP * 1.0 - AWAY * 0.3, 0.0265, 0.074), ("rb", R_, RIGHT * 0.25 + UP * 0.55 + AWAY * 0.75, RIGHT * 0.15 + UP * 0.8 + AWAY * 0.55, 0.028, 0.1),
                                            ("lb", L_, RIGHT * -0.66 + UP * 0.42 + AWAY * 0.66, RIGHT * -0.55 + UP * 0.8 + AWAY * 0.4, 0.028, 0.115), ("lm", L_, RIGHT * 0.2 + UP * 0.72 + AWAY * 0.66, RIGHT * -0.05 + UP * 1.0 + AWAY * 0.3, 0.025, 0.1),
                                            ("rk", R_, RIGHT * -0.3 - UP * 0.15 + AWAY * 0.95, RIGHT * -0.2 - UP * 0.12 + AWAY * 1.0, 0.024, 0.07))):
        d = unit(*d); M[nm] = pot(b, "pot" + nm, q.c + d * q.r * 0.86, a, r, L, q.bone, seed=i)
    return M


def add_mist(b, M):
    Y = lambda y: 330 - (330 - y) * 0.72
    P = [(M["tl"] + UP * 0.012, 0.021)] + [(cam(X, Y(y), d), r * Q) for X, y, d, r in ((338, 318, 0.08, 34), (358, 268, 0.12, 45), (420, 222, 0.16, 57), (474, 232, 0.2, 43), (510, 190, 0.22, 44), (556, 172, 0.23, 46), (608, 166, 0.22, 50), (664, 142, 0.2, 63), (700, 196, 0.18, 45), (640, 214, 0.2, 44), (698, 252, 0.17, 43), (672, 292, 0.15, 33), (708, 308, 0.14, 38), (686, 338, 0.12, 28))] + [(M["tr"] + UP * 0.012, 0.019)]
    billows(b, "mista", P, "third", voxel=0.0135)
    P = [(M["lb"] + UP * 0.01, 0.022)] + [(cam(X, y, d), r * Q) for X, y, d, r in ((186, 524, 0.12, 34), (172, 474, 0.12, 40), (196, 428, 0.12, 34), (232, 398, 0.12, 34), (266, 392, 0.12, 32))]
    billows(b, "mistb", P, "body", tubes=[([cam(262, 384, 0.12), cam(262, 352, 0.12), cam(276, 326, 0.12), cam(298, 318, 0.12)], [0.026, 0.02, 0.0125, 0.003])], voxel=0.0125)
    o = M["rf"]; e = lambda x, z, d: o + RIGHT * x + UP * z + AWAY * d
    billows(b, "mistc", [(e(0, 0.008, 0), 0.016), (e(0.012, 0.03, 0), 0.02), (e(0.05, 0.05, 0.02), 0.0225), (e(0.082, 0.088, 0.05), 0.025), (e(0.098, 0.132, 0.08), 0.0245), (e(0.128, 0.165, 0.1), 0.02)], "small", tubes=[([o, e(0.012, 0.03, 0), e(0.05, 0.05, 0.02), e(0.09, 0.1, 0.06), e(0.102, 0.14, 0.09), e(0.135, 0.17, 0.1), e(0.168, 0.182, 0.1), e(0.19, 0.2, 0.1)], [0.012, 0.014, 0.018, 0.019, 0.017, 0.014, 0.01, 0.003])], voxel=0.0095, smooth=3)
    o = M["rb"]; billows(b, "mistd", [(o + UP * 0.012, 0.022), (o + UP * 0.055 + AWAY * 0.01, 0.034), (o + UP * 0.105 + AWAY * 0.008 + RIGHT * 0.012, 0.028), (o + UP * 0.147 + AWAY * 0.018, 0.021)], "small", tubes=[([o + UP * 0.14, o + UP * 0.18 + AWAY * 0.024 + RIGHT * 0.012, o + UP * 0.21 + AWAY * 0.02 + RIGHT * 0.03], [0.018, 0.011, 0.002])], voxel=0.011)
    o = M["lm"]; billows(b, "miste", [(o + UP * 0.012, 0.02), (o + UP * 0.045 - RIGHT * 0.008, 0.029), (o + UP * 0.088 - RIGHT * 0.012, 0.026), (o + UP * 0.12 - RIGHT * 0.002, 0.017)], "body", voxel=0.011)
    # the last of the fumes, from the small one beneath
    G = ((0, "#7FA878"), (0.5, "#93BB86"), (1, "#A9CC95")); e = lambda X, y: cam(X, y, -0.05)
    billows(b, "fumes", [(e(534, 806), 0.017), (e(516, 826), 0.021), (e(486, 838), 0.024), (e(452, 834), 0.03), (e(430, 842), 0.021), (e(468, 846), 0.021)], "body", tubes=[([cam(540, 782, 0.0), e(538, 804), e(514, 828), e(480, 840)], [0.013, 0.015, 0.018, 0.02])], voxel=0.0095, smooth=3, stops=G)
    billows(b, "fumeb", [(e(572, 812), 0.018), (e(592, 832), 0.022), (e(583, 848), 0.017)], "body", tubes=[([cam(556, 784, 0.0), e(572, 810), e(592, 834), e(580, 852), e(556, 864), e(538, 865)], [0.012, 0.0155, 0.019, 0.015, 0.0095, 0.002])], voxel=0.0095, smooth=3, stops=G)


def purifume(src, out):
    k = Kit(src, coat="shell"); b = Bird(k)
    add_balls(b); add_faces(b); add_hats(b); add_mist(b, add_pots(b))
    b.build(voxel=0.0078, smooth=4, band=0.006, wband=0.014)
    O = [(-1.05, 0.0), (-0.4, 0.28), (0.3, 0.52), (1.0, 0.62), (0.98, 0.0), (0.66, -0.62), (0.08, -0.9), (-0.5, -0.74), (-0.92, -0.34)]
    E = [(q, Spot(q, 17.5 * s + az, el, s), s) for q, az, el in ((L_, -2, 9), (R_, -2, 9), (T_, -3, 18)) for s in (1, -1)]
    look = lambda u, v: ramp(np.hypot(u, v + 0.004), [(0, HEART), (0.012, "#E9FFAE"), (0.028, LIT)])
    def lay(state):
        for q, f, s in E:
            h = (q.r * 0.215, q.r * 0.2); big = lambda g: [(u * h[0] * g, v * h[1] * g) for u, v in O]
            so.eye(b, f, f"{q.tag}eye{s}", state, [(big(1.24), "#1B1A1F", None, 0.003), (big(1.0), look, GLOW, 0.0062)], h, LIT if state not in ("Open", "Fierce") else "#1B1A1F", brow=(0.0, 0.42), bone=q.bone, line=0.34, fine=0.013)
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    purifume(*args())
