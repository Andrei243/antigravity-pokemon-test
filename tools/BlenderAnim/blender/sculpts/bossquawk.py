# Bossquawk (No. 2931 of our own, grown from Squawkabilly) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/bossquawk.py -- <the export's Bossquawk.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2931-Bossquawk.jpg): the green parrot grown into the boss of its
# flock: its crest a towering pompadour that swells forward over the beak, rolls over the crown and streams off behind in
# yellow-tipped points; a heavy hooked grey beak set in a smirk; half-shut eyes; an orange ruff turned up like a coat's
# collar, its yellow points falling in a V over a pale bib; both wings folded, a bite out of the one on +X; feathered
# thighs over yellow feet with grey claws.
# Places are the sheet's side view's own pixels (px), its scale set by the export's height.
# To be imported: swell (a broad combed lock along a line, its colours from root to a ragged tip).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, on_ell, outward, sibling, args

g = sibling("glacirune"); Bird, ramp, cast = g.Bird, g.ramp, g.cast
cutout = sibling("totemsight").cutout
ph = sibling("pharaurum"); eyes5, cast_on = ph.eyes5, ph.cast_on

GREEN, GREENDK, LIME = "#6FAE3C", "#4C7D30", "#86C24A"
WING, WINGLT, PRIM, PRIMLT, TAIL = "#3F7D38", "#4F9145", "#28503A", "#376A48", "#3F7A33"
ORANGE, ORANGEDK, YELLOW = "#F27A1C", "#C9520F", "#F8B62A"
BIB, PALE = "#CFD684", "#C9D67C"
BEAK, BEAKLT, BEAKDK, CERE = "#6B645C", "#968E86", "#4A443F", "#857A69"
LEG, LEGDK, CLAW = "#DDA13C", "#B87F28", "#736A55"
CR_DARK, CR_MID, CR_GREEN, CR_TIP = "#1C2A24", "#1E4A2A", "#2C6A33", "#F0D838"
INK, WHITE = "#17191A", "#F0F0E8"
K = 0.612 / 655


def px(X, Y, x=0.0):
    return np.array([x, (X - 680) * K, (712 - Y) * K])


def swell(P, N, half, thick, stops, tipcut=0.0, comb=0.16, m=9):
    """A broad combed lock along P, its outer face turned to N (one a point): half its half width and thick its thickness at
    each point; stops its colours from root to tip, their edges drawn out into points by tipcut; comb darkens its two
    furrows. Gives the shape and its points' colours."""
    P, N = np.array(P, float), np.array(N, float); n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = N - T * (N * T).sum(1, keepdims=True); N /= np.linalg.norm(N, axis=1, keepdims=True); A = np.cross(T, N)
    u = np.linspace(-1, 1, m); crown = np.sqrt(np.clip(1 - u ** 2, 0, 1)) * 0.75 + 0.25 * np.cos(u * math.pi * 1.5) ** 2 * (np.abs(u) < 0.98)
    half, thick = np.asarray(half, float)[:, None, None], np.asarray(thick, float)[:, None, None]
    top = P[:, None] + A[:, None] * half * u[None, :, None] + N[:, None] * thick * crown[None, :, None]
    low = P[:, None] + A[:, None] * half * u[None, 1:-1, None] - N[:, None] * thick * 0.55 * np.sqrt(1 - u[1:-1] ** 2)[None, :, None]
    V = np.concatenate([top, low[:, ::-1]], 1); c = V.shape[1]; V = V.reshape(-1, 3)
    F = [[i * c + j, i * c + (j + 1) % c, i * c + c + (j + 1) % c, i * c + c + j] for i in range(n - 1) for j in range(c)] + [list(range(c))[::-1], [n * c - c + j for j in range(c)]]
    U = np.concatenate([u, u[1:-1][::-1]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); s = np.repeat(s / s[-1], c); U = np.tile(U, n)
    C = ramp(s + tipcut * (0.5 - np.abs(np.abs(U) - 0.45) * 2.0) * -1.0, stops)
    C = C * (1 - comb * np.exp(-((np.abs(U) - 0.36) / 0.13) ** 2) * (s < 0.93))[:, None]
    return outward((V, F)), C


# ==== the body ===============================================================================================================
HC, HR = px(655, 262), np.array([0.072, 0.066, 0.06])


def add_body(b):
    b.add("trunk", ell(px(662, 478), (0.112, 0.114, 0.118), rot=(10, 0, 0)), GREEN, "body")
    b.add("chest", ell(px(640, 420), (0.1, 0.092, 0.085)), GREEN, "body")
    b.add("rump", ell(px(722, 560), (0.07, 0.058, 0.05), rot=(-30, 0, 0)), GREEN, "body")
    b.add("neck", tube([px(655, 390), px(652, 330), HC], [0.076, 0.07, 0.066]), GREEN, "head")
    b.add("head", ell(HC, HR), GREEN, "head")
    b.add("brow", ell(px(612, 236, 0.034), (0.03, 0.026, 0.017), rot=(0, -8, 0)), GREEN, "head", mirror=True)
    # great feathered thighs, a stub of shank under them
    b.add("thigh", ell(px(672, 560, 0.057), (0.051, 0.058, 0.06), rot=(8, 0, 0)), GREEN, "leg{s}", mirror=True)
    b.add("ham", tube([px(680, 580, 0.06), px(692, 612, 0.063)], [0.04, 0.027]), GREEN, "leg{s}", mirror=True)
    b.paint(lambda P: 0.75 * smoothstep(0.19, 0.12, P[:, 2]), GREENDK, on=["trunk", "rump", "thigh", "ham"])
    b.paint(lambda P: 0.6 * smoothstep(0.02, 0.075, P[:, 1]) * inside(P[:, 2] - 0.33, 0.02), GREENDK, on=["trunk", "chest", "rump"])
    b.paint(lambda P: 0.55 * inside(np.hypot((P[:, 0]) / 0.075, (P[:, 2] - 0.21) / 0.075) - 1, 0.3) * (P[:, 1] < 0), LIME, on=["trunk", "chest"])


def add_bib(b, tree):
    """The pale bib under the ruff, its hem in three points."""
    def at(a, z, l):
        P = []
        for q, w, h in zip(np.ravel(a), np.ravel(z), np.ravel(np.broadcast_to(l, np.shape(a)))):
            p, n = cast(tree, q * 1000, w, -0.02); P.append(p + n * h)
        return np.array(P)
    O = [(-56, 0.32), (56, 0.32), (58, 0.285), (47, 0.262), (42, 0.272), (34, 0.232), (26, 0.243), (17, 0.212), (10, 0.216), (0, 0.178), (-10, 0.216), (-17, 0.212), (-26, 0.243), (-34, 0.232), (-42, 0.272), (-47, 0.262), (-58, 0.285)]
    b.add("bib", cutout(at, [(a / 1000, z) for a, z in O], 0.0035, 0.006, 0.016), BIB, "body", fuse=False)


# ==== the pompadour ==========================================================================================================
OUT = [(588, 238), (556, 200), (541, 155), (547, 108), (574, 76), (622, 64), (690, 84), (752, 122), (806, 152), (840, 158)]
IN = [(600, 238), (618, 226), (640, 214), (662, 214), (684, 222), (708, 240), (738, 252), (776, 244), (812, 216), (840, 170)]
WIDE = [0.034, 0.058, 0.077, 0.088, 0.093, 0.094, 0.09, 0.078, 0.056, 0.022]
SWING = [0, 0, 0.0, 0.002, 0.006, 0.014, 0.026, 0.042, 0.06, 0.074]                     # toward +X as it streams back


class Crest:
    """The pompadour's mass: a place on it a degrees round (0 its front and top, 90 its +X side, 180 beneath) and s along."""

    def __init__(self):
        S = np.linspace(0, 1, 91); o, i = (spline([(*p, 0) for p in L], n=91)[:, :2] for L in (OUT, IN)); t = np.linspace(0, 1, 10)
        m = (o + i) / 2; self.s = S; self.A = np.stack([np.interp(S, t, SWING), (m[:, 0] - 680) * K, (712 - m[:, 1]) * K], 1)
        h = (o - i) / 2; self.H = np.stack([np.zeros(91), h[:, 0] * K, -h[:, 1] * K], 1); self.W = np.interp(S, t, WIDE)

    def at(self, a, s, out=0.0):
        a, s = np.broadcast_arrays(np.radians(np.asarray(a, float)), np.asarray(s, float)); f = lambda Q: np.stack([np.interp(s, self.s, Q[:, j]) for j in range(3)], -1)
        H, w = f(self.H), np.interp(s, self.s, self.W); X = np.array([1.0, 0, 0]); h = np.maximum(np.linalg.norm(H, axis=-1), 1e-4)
        n = H / h[..., None] ** 2 * np.cos(a)[..., None] + X * (np.sin(a) / w)[..., None]; n /= np.linalg.norm(n, axis=-1, keepdims=True)
        return f(self.A) + H * np.cos(a)[..., None] + X * (w * np.sin(a))[..., None] + n * np.asarray(out, float)[..., None], n


def add_crest(b):
    c = Crest(); rs = np.random.RandomState(7)
    A, S = np.meshgrid(np.linspace(0, 360, 28, endpoint=False), np.linspace(0, 0.86, 20), indexing="ij"); P, _ = c.at(A, S, -0.008 - 0.05 * np.clip(S - 0.5, 0, 1)); n, m = A.shape
    V = np.vstack([P.reshape(-1, 3), P[:, 0].mean(0)[None], P[:, -1].mean(0)[None]]); F = [[i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + j + 1, i * m + j + 1] for i in range(n) for j in range(m - 1)]
    F += [[n * m, ((i + 1) % n) * m, i * m] for i in range(n)] + [[n * m + 1, i * m + m - 1, ((i + 1) % n) * m + m - 1] for i in range(n)]
    b.add("crestcore", outward((V, F)), CR_DARK, "head", fuse=False, surface="fur")
    def lock(i, a, da, s0, s1, w, off, flick, yellow=0.74, side=0.0):
        t = np.linspace(0, 1, 20); q = s0 + (s1 - s0) * t; Q, N = c.at(a + da * t, np.minimum(q, 0.985), off + 0.004 * t + flick * np.clip((t - 0.62) / 0.38, 0, 1) ** 2)
        T = np.gradient(Q, axis=0); e = T[14] / np.linalg.norm(T[14]); Q = Q + e * np.clip((t - 0.7) / 0.3, 0, 1)[:, None] ** 2 * flick * 0.9
        h = w * np.interp(t, [0, 0.18, 0.5, 0.75, 0.9, 1], [0.42, 0.8, 1.0, 0.82, 0.45, 0.02])
        mid = CR_GREEN if i % 3 else "#377A3A"
        shp, C = swell(Q, N, h, h * 0.36 + 0.0008, [(0, CR_DARK), (0.2, CR_DARK), (0.42, CR_MID), (0.55, mid), (yellow - 0.02, mid), (yellow + 0.02, CR_TIP), (2, CR_TIP)], tipcut=0.13)
        b.add(f"lock{i}", shp, None, "head", tint=C, fuse=False, surface="fur")
    i = 0
    # the ones within, which fill its end
    for a in np.arange(20, 380, 60.0):
        lock(i, a, 8.0, 0.35, 1.0, 0.04, -0.026, 0.012, 1.4); i += 1
    # the long ones that stream off behind, right round the mass
    for a in np.arange(0, 360, 24.0):
        low = abs(a - 180) < 70
        lock(i, a, rs.uniform(-10, 10), 0.03, rs.uniform(0.84, 0.93) if low else rs.uniform(0.86, 1.0), 0.03, 0.001 + 0.002 * (i % 2), 0.034 + 0.016 * rs.rand(), 0.8); i += 1
    # those that end over the front, the top and the sides, their yellow points standing off it
    for a, s1, w, f in ((0, 0.55, 0.031, 0.014), (30, 0.46, 0.029, 0.013), (-30, 0.49, 0.029, 0.014), (58, 0.58, 0.028, 0.016), (-58, 0.56, 0.028, 0.018), (12, 0.76, 0.029, 0.02), (-16, 0.7, 0.029, 0.02),
                        (40, 0.76, 0.026, 0.03), (-42, 0.78, 0.026, 0.03), (80, 0.42, 0.025, 0.024), (-80, 0.42, 0.025, 0.024), (76, 0.68, 0.026, 0.026), (-76, 0.7, 0.026, 0.026), (104, 0.6, 0.024, 0.022), (-104, 0.6, 0.024, 0.022)):
        lock(i, a, rs.uniform(-6, 6), 0.0, s1, w, 0.0065 + 0.002 * (i % 3), f, 0.76); i += 1


# ==== the ruff ===============================================================================================================
def add_ruff(b, tree):
    """A coat's collar: turned up round the back of the neck in tall points, its other half falling over the breast in a V."""
    def up(a, v, l):
        a, v, l = np.asarray(a, float) * 1000, np.asarray(v, float) * 10, np.asarray(l, float); q = np.radians(a); f = np.clip(v, 0, 1.3) ** 0.85; back = smoothstep(60, 150, np.abs(a))
        rx, ry = 0.08 + 0.066 * f + l, 0.074 + (0.03 + 0.02 * back) * f + l
        return np.stack([rx * np.sin(q), -0.022 - ry * np.cos(q) + 0.014 * back, 0.338 - 0.012 * smoothstep(80, 30, np.abs(a)) + (0.078 + 0.012 * back) * v], -1)
    def down(a, v, l):
        P = []
        for q, w, h in zip(np.ravel(a) * 1000, np.ravel(v) * 10, np.ravel(np.broadcast_to(l, np.shape(a)))):
            z = 0.346 - 0.1 * w; e = np.array([math.sin(math.radians(q)), -math.cos(math.radians(q)), 0]); p, n = cast(tree, q, min(z, 0.33), -0.02)
            r = max((p - (0, -0.02, 0)) @ e, 0.088 + 0.034 * abs(math.sin(math.radians(q))) * min(w * 2.2, 1)) + 0.004 + 0.022 * w * (0.35 + 0.65 * smoothstep(30, 90, abs((q + 180) % 360 - 180)))
            P.append(np.array([0, -0.02, z]) + e * (r + h))
        return np.array(P)
    def points(rows):
        """Teeth: (from, to, valley's height, point's height, lean of the point toward the back)."""
        O = []
        for a0, a1, v0, v1, lean in rows:
            m = (a0 + a1) / 2 + lean * (a1 - a0); O += [(a0, v0), (a0 + (m - a0) * 0.55, v0 + (v1 - v0) * 0.66), (m, v1), (m + (a1 - m) * 0.5, v0 + (v1 - v0) * 0.6)]
        return O + [(rows[-1][1], rows[-1][2])]
    def two(name, at, O, base, lift, thick, inset, da):
        sc = lambda P: [(a / 1000, v / 10) for a, v in P]
        b.add(name + "rim", cutout(at, sc(O + base), lift, thick, 0.022), YELLOW, "body", fuse=False, surface="fur")
        lo = base[0][1]; In = [(a, lo + (v - lo) * inset) for a, v in O]
        V, F = cutout(at, sc(In + base), lift + 0.0026, thick + 0.0052, 0.022); z = V[:, 2]; q = (z - z.min()) / np.ptp(z)
        b.add(name, (V, F), None, "body", tint=ramp(q if name == "collar" else 1 - q, [(0, ORANGEDK), (0.45, ORANGE), (1, "#FF9430")]), fuse=False, surface="fur")
    for s in (1, -1):                                              # each side of the collar is a piece, so that the two part behind only by a seam
        R = [(34, 56, 0.35, 0.72, 0.2), (56, 78, 0.5, 0.95, 0.22), (78, 100, 0.6, 1.08, 0.22), (100, 122, 0.66, 1.2, 0.2), (122, 143, 0.68, 1.12, 0.12), (143, 163, 0.66, 1.08, 0.1), (163, 180, 0.66, 1.04, 0.0)]
        two("collar" if s > 0 else "collar_", up, [(s * a, v) for a, v in points(R)], [(s * 180, 0.0), (s * 28, 0.0)], 0.0, 0.007, 0.84, 0)
    D = [(0, 26, 0.7, 0.96, -0.5), (26, 45, 0.52, 0.76, -0.2), (45, 66, 0.38, 0.58, 0.0), (66, 90, 0.27, 0.44, 0.05), (90, 116, 0.24, 0.42, 0.1), (116, 140, 0.24, 0.4, 0.1), (140, 162, 0.24, 0.44, 0.0), (162, 180, 0.24, 0.4, 0.0)]
    for s in (1, -1):
        O = [(s * a, v) for a, v in points(D)][2:]
        two("yoke" if s > 0 else "yoke_", down, O, [(s * 180, 0.0), (0, 0.0)] if s > 0 else [(s * 180, 0.0), (0, 0.0)], 0.004, 0.008, 0.84, 0)


# ==== the wings and the tail =================================================================================================
WC, WR = px(668, 452), np.array([0.056, 0.083, 0.098])


def wing_at(u, v, l):
    """The folded wing's outer face, u and v the side view's pixels a thousandth each."""
    X, Y = np.asarray(u, float) * 1000, np.asarray(v, float) * 1000; y, z = (X - 680) * K, (712 - Y) * K
    q = ((y - WC[1]) / WR[1]) ** 2 + ((z - WC[2]) / WR[2]) ** 2; d = np.clip((X - 660) / 220, 0, 1) * np.clip((Y - 440) / 160, 0, 1)
    s_ = np.clip(np.maximum((X - 655) / 80, (Y - 455) / 60), 0, 1); low = 0.062 + 0.052 * s_ * s_ * (3 - 2 * s_) + 0.042 * d + 0.006
    x = np.maximum(0.082 + 0.078 * np.sqrt(np.clip(1 - q * 0.97, 0, 1)), low)
    return np.stack([x + np.asarray(l, float), y, z], -1)


COVERT = [(600, 385), (622, 370), (650, 362), (690, 364), (722, 378), (742, 402), (757, 432), (757, 470), (752, 492), (741, 503), (728, 502), (712, 492), (719, 512), (718, 522), (702, 521), (680, 512), (662, 503), (670, 516), (673, 530), (668, 534),
          (648, 530), (622, 513), (602, 488), (588, 460), (584, 432), (588, 408)]
BITE = [(754, 416), (720, 408), (704, 420), (714, 436), (676, 445), (670, 462), (703, 468), (706, 485), (738, 491), (754, 482)]     # out of the +X wing's hind edge
PRIMS = [([(640, 520), (700, 540), (760, 566), (818, 588), (868, 606), (882, 607), (880, 602), (868, 592), (800, 545), (730, 500), (660, 500)], 0.0), ([(660, 505), (720, 512), (790, 552), (845, 567), (842, 558), (820, 528), (788, 505), (752, 492), (700, 484)], 0.003)]


def add_wings(b):
    sc = lambda P: [(x / 1000, y / 1000) for x, y in P]
    for s in (1, -1):
        sd, m = ("R", 1) if s > 0 else ("L", -1); at = lambda u, v, l, m=m: wing_at(u, v, l) * np.array([m, 1, 1.0])
        i = COVERT.index((757, 432)); O = COVERT[:i] + BITE + COVERT[i + 2:] if s > 0 else COVERT
        V, F = ell(WC + (0.03, -0.004, 0), (0.079, 0.072, 0.09), sub=3); b.add(f"wingcore{sd}", (V * (m, 1, 1), F if s > 0 else [f[::-1] for f in F]), WING, f"wing{sd}", fuse=False, surface="fur") if s < 0 else None
        V, F = cutout(at, sc(O), 0.007, 0.022, 0.011); t = (712 - V[:, 2] / K - 370) / 160
        b.add(f"covert{sd}", (V, F), None, f"wing{sd}", tint=ramp(t + 0.12 * np.sin(V[:, 1] * 60), [(0, WINGLT), (0.5, WING), (1, "#37723A")]), fuse=False, surface="fur")
        for j, (P, off) in enumerate(PRIMS):
            V, F = cutout(at, sc(P), -0.002 + off, 0.012, 0.014); b.add(f"prim{sd}{j}", (V, F), None, f"wing{sd}", tint=ramp((V[:, 1] - 0.0) / 0.19, [(0, PRIM), (1, PRIMLT if j else PRIM)]), fuse=False, surface="fur")
        for j, L in enumerate(([(700, 545), (760, 562), (830, 590), (868, 602)], [(716, 520), (770, 545), (820, 565)], [(752, 478), (790, 520), (826, 560)])):
            P = spline([(*p, 0) for p in L], n=14)[:, :2] / 1000; w = 0.0013 * np.sin(np.linspace(0.15, math.pi - 0.05, 14)); O_ = [(x, y - e) for (x, y), e in zip(P, w)] + [(x, y + e) for (x, y), e in list(zip(P, w))[::-1]]
            b.add(f"shaft{sd}{j}", cutout(at, O_, 0.0035 if j else 0.001, 0.005, 0.02), "#17322A", f"wing{sd}", fuse=False, surface="fur")
        if s > 0:                                                  # two flicks of shade on the covert, as drawn
            for j, L in enumerate(([(622, 470), (634, 482), (652, 478)], [(640, 466), (654, 476), (672, 470)])):
                P = spline([(*p, 0) for p in L], n=10)[:, :2] / 1000; w = 0.0016 * np.sin(np.linspace(0.1, math.pi - 0.1, 10)); O_ = [(x, y - e) for (x, y), e in zip(P, w)] + [(x, y + e) for (x, y), e in list(zip(P, w))[::-1]]
                b.add(f"fleck{j}", cutout(at, O_, 0.009, 0.004, 0.02), "#285A2C", f"wing{sd}", fuse=False, surface="fur")


def add_tail(b):
    for i, (x0, x1, L, c) in enumerate(((-0.03, -0.05, 0.155, "#356B2E"), (0.034, 0.075, 0.15, "#356B2E"), (-0.008, -0.012, 0.18, TAIL), (0.014, 0.034, 0.175, "#478738"))):
        p = px(742, 585, x0) - (0, 0.012, 0); d = unit((x1 - x0) * 5, 0.78, -0.55); t = np.linspace(0, 1, 14); P = p + d * (L * t)[:, None] + np.array([0, 0, 0.02]) * (t ** 2)[:, None]
        h = 0.023 * np.interp(t, [0, 0.3, 0.7, 0.9, 1], [0.7, 1, 1.0, 0.65, 0.05]); shp, C = swell(P, np.tile(unit(0.25, 0.5, 0.8), (14, 1)), h, h * 0.3, [(0, "#2C5A28"), (0.5, c), (1, c)], comb=0.1, m=7)
        b.add(f"tail{i}", shp, None, "tail", tint=C, fuse=False, surface="fur")


# ==== the head and the feet ==================================================================================================
def add_beak(b):
    P = [px(596, 266), px(566, 264), px(540, 282), px(531, 310), px(543, 338)]
    V, F = tube(P, [0.042, 0.0385, 0.0265, 0.0145, 0.002], seg=20, per=6); L = spline(P, per=10); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); n = V - L[j]; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6); V = V * (0.92, 1, 1)
    lit = np.exp(-((n @ unit(0.55, -0.55, 0.6) - 0.96) / 0.09) ** 2); C = ramp(j / (len(L) - 1), [(0, BEAK), (0.7, BEAK), (1, BEAKDK)]); C = C + (srgb(BEAKLT) - C) * 0.75 * lit[:, None] * (j > 6)[:, None] * (j < 32)[:, None]
    b.add("beak", outward((V, F)), None, "head", tint=C, fuse=False, surface="shell")
    # the bare skin over its root, with its two nostrils
    c = px(577, 249); b.add("cere", ell(c, (0.037, 0.0165, 0.0225), rot=(-32, 0, 0)), CERE, "head", fuse=False, surface="skin")
    for s in (1, -1):
        b.add(f"nostril{s}", ell(c + (0.018 * s, -0.0125, 0.0085), (0.0042, 0.003, 0.0032)), "#3A332C", "head", fuse=False, surface="skin")
    b.add("lowbeak", ell(px(576, 311), (0.031, 0.03, 0.0195), rot=(-14, 0, 0)), BEAKDK, "head", fuse=False, surface="shell")
    # the smirk: the mouth's dark line, drawn up at the cheek
    for s in (1, -1):
        Q = spline([px(543, 312, 0.012 * s), px(556, 303, 0.026 * s), px(574, 305, 0.0325 * s), px(590, 298, 0.0405 * s), px(601, 288, 0.0475 * s)], n=16)
        b.add(f"smirk{s}", outward(tube(Q, np.interp(np.linspace(0, 1, 16), [0, 0.5, 0.9, 1], [0.0022, 0.0032, 0.0034, 0.0012]), seg=8, per=1)), INK, "head", fuse=False)
        b.add(f"corner{s}", ell(px(596, 283, 0.041 * s), (0.0095, 0.0095, 0.0085)), BEAK, "head", fuse=False, surface="shell")


def add_feet(b):
    for s in (1, -1):
        sd = "R" if s > 0 else "L"; a0 = 9 * s; ank = px(696, 668, 0.065 * s)
        A = lambda n, shp, c, C=None: b.add(f"{n}{sd}", outward(shp), c, f"leg{sd}", tint=C, fuse=False, surface="scales")
        A("shank", tube([px(694, 610, 0.063 * s), px(698, 640, 0.064 * s), ank + (0, -0.002, -0.004)], [0.0185, 0.017, 0.019], seg=14, per=4), LEG)
        for j, z in enumerate((634, 645)):
            A(f"ring{j}", tube([px(698, z, 0.064 * s), px(698, z + 3, 0.064 * s)], [0.0176, 0.0176], seg=14, per=1), LEGDK)
        for j, (t, L) in enumerate(((-30, 0.084), (2, 0.093), (34, 0.084), (180, 0.05))):
            q = math.radians(t + a0); d = np.array([math.sin(q), -math.cos(q), 0]); g_ = 0.0175
            P = [ank + (0, 0, -0.01), ank + d * L * 0.36 + (0, 0, -0.016), (ank + d * L * 0.68) * (1, 1, 0) + (0, 0, g_), (ank + d * L * 0.9) * (1, 1, 0) + (0, 0, g_ * 0.93)]
            A(f"toe{j}", tube(P, [0.018, 0.0162, 0.0158, 0.0162], seg=12, per=4), LEG)
            e = (ank + d * L * 0.98) * (1, 1, 0) + (0, 0, 0.0165)
            A(f"claw{j}", tube([e, e + d * 0.013 + (0, 0, -0.002), e + d * 0.024 + (0, 0, -0.0135)], [0.0105, 0.0085, 0.0018], seg=9, per=4), CLAW)
        for j in range(7):                                             # the feathers' ragged end over the shank
            a = 2 * math.pi * j / 7 + 0.2; o = np.array([math.sin(a), -math.cos(a), 0]); p = px(692, 606, 0.063 * s) + o * 0.02
            t = np.linspace(0, 1, 8); shp, C = swell(p + (o * 0.1 + np.array([0, 0, -1.0])) * (0.034 * t)[:, None] + (0, 0, 0.008), np.tile(o, (8, 1)), 0.0135 * np.interp(t, [0, 0.4, 1], [0.8, 1, 0.03]), 0.004 * (1 - 0.7 * t), [(0, GREENDK), (1, "#5A8F34")], comb=0, m=5)
            b.add(f"cuff{sd}{j}", shp, None, f"leg{sd}", tint=C, fuse=False, surface="fur")


# the open eye, a half moon under a heavy lid: u outward, v up
MOON = [(-1.0, 0.3), (-0.93, -0.12), (-0.68, -0.6), (-0.25, -0.92), (0.25, -0.95), (0.7, -0.68), (0.95, -0.2), (1.0, 0.42), (0.4, 0.42), (-0.3, 0.38)]


def look(u, v):
    c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot((u + 0.2) / 0.4, (v + 0.06) / 0.52) < 1] = srgb(INK); c[np.hypot((u + 0.05) / 0.15, (v - 0.16) / 0.15) < 1] = (1, 1, 1)
    c[v > 0.2 + 0.04 * u] = srgb(INK); return c


def bossquawk(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); tree = b.skin(0.0055)
    add_bib(b, tree); add_crest(b); add_ruff(b, tree); add_wings(b); add_tail(b); add_beak(b); add_feet(b)
    n = unit(0.74, -0.66, 0.1); p = np.array(cast_on(tree, n, o=px(613, 262, 0.055))([0.0], [0.0], [0.0])[0])
    x = unit(*np.cross((0, 0, 1.0), n))
    for s in (1, -1):
        k.decal((p + (0, 0, -0.011)) * (s, 1, 1), n * (s, 1, 1), (0.033, 0.0255), PALE, eps=0.0018, rings=12, segs=56)
    b.build(voxel=0.0058, smooth=4, band=0.006, wband=0.035)
    eyes5(b, k.name, [(p * (s, 1, 1), n * (s, 1, 1)) for s in (1, -1)], (0.0255, 0.0205), MOON, look, GREEN, INK, rim=INK, rimwide=1.2, cut=(0.14, 0.36), lw=0.22)
    k.export(out)


if __name__ == "__main__":
    bossquawk(*args())
