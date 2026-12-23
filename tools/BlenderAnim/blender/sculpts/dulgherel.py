# Dulgherel (Carpathia No. 10188), sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dulgherel.py -- <the export's Dulgherel.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10188-Dulgherel.jpg) and its brief (CP-dex-4-folk-and-legends.md,
# 188): a small brown carpenter beetle, stood square on six jointed legs. A big round tan head with a ball of a nose and
# great dark glossy eyes under a wooden hood; two wooden jaws ground to steel, a chisel and a gouge, with a tooth on their
# inner edge; behind the hood the wing cases, a carved wooden dome with lines of grain and a rope moulding round its foot; on
# its back a heap of curled shavings with leaves and moss in it; beaded feelers, and a pencil behind one of them.
#
# Laid out on its picture by chirpet.py's Page; the hood and the wing cases are bowls of their own whose grids run with the
# grain. poartaur.py takes the block marked as his from here (the palette, on_ell, board, framed, rope, curl): it stays as it
# is, or his model changes.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, unit, inside, smoothstep, spline, srgb, args, hull, sheet, leaf, lumpy, outward, sibling

# ==== poartaur.py's: kept as it is ===============================================================================================
ROPE = "#C99560"           # the carved rope twist, paler
UNDER = "#7C5C42"          # the legs and the underside, grey-brown
CLAW = "#4E3A2C"
JAW = "#B48456"            # the jaws' wood
SHAVE = "#ECD5A8"          # pale shavings
SHAVE2 = "#D9B887"
MOSS = "#7F9C3A"


def on_ell(c, r, d):
    """The point of an ellipsoid (centre c, radii r) along the direction d from its centre, and its normal there."""
    d = unit(*d)
    c, r = np.array(c, float), np.array(r, float)
    p = c + d / math.sqrt(((d / r) ** 2).sum())
    n = (p - c) / r ** 2
    return p, n / np.linalg.norm(n)


def board(ob):
    """The game board's check: what the model's corners show turned 31.5 degrees, against the square it is framed in."""
    V = np.array([v.co[:] for v in ob.data.vertices])
    h, w, l = V[:, 2].max(), np.ptp(V[:, 0]), np.ptp(V[:, 1])
    sq = 1.3 * max(h, 0.85 * max(w, l))
    spans = []
    for sgn in (1, -1):
        a = math.radians(31.5)
        proj = V[:, 0] * math.cos(a) + sgn * V[:, 1] * math.sin(a)
        spans.append(np.ptp(proj))
    print("KIT: board: corners %.3f (0.853 w + 0.522 l) = %.2f of the square, true span %.3f = %.2f, square %.3f"
          % (0.853 * w + 0.522 * l, (0.853 * w + 0.522 * l) / sq, max(spans), max(spans) / sq, sq))


def framed(c, ex, ey, ez, r, sub=2, deform=None):
    """An ellipsoid of radii r along a right-handed frame (ex, ey, ez) about c: a loose piece wound outward."""
    V, F = ell((0, 0, 0), (1, 1, 1), sub=sub, deform=deform)
    V = V * np.array(r)
    M = np.stack([ex, ey, ez], axis=1)
    return outward((V @ M.T + np.array(c, float), F))


def rope(k, name, path, outs, colour, bone, lobe=0.034, thick=0.012, wide=0.014, step=0.017, tilt=42, lift=0.0):
    """
    A carved rope twist: slanted lobes laid along a path (points) over a surface whose outward directions are outs, each
    lobe a loose ellipsoid tilted tilt degrees across the band, so the band reads as twisted strands.
    """
    path = np.array(path, float); outs = np.array(outs, float)
    seg = np.linalg.norm(np.diff(path, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)])
    n_l = max(2, int(cum[-1] / step))
    for i in range(n_l + 1):
        s = cum[-1] * i / n_l
        j = min(np.searchsorted(cum, s, side="right") - 1, len(seg) - 1)
        f = (s - cum[j]) / seg[j]
        p = path[j] + (path[j + 1] - path[j]) * f
        n = outs[j] + (outs[j + 1] - outs[j]) * f
        t = path[j + 1] - path[j]; t /= np.linalg.norm(t)
        n = n - t * (n @ t); n /= np.linalg.norm(n)
        b = np.cross(t, n)
        a = math.cos(math.radians(tilt)) * t + math.sin(math.radians(tilt)) * b
        c = np.cross(n, a)
        k.add(f"{name}{i}", framed(p + n * (thick * 0.4 + lift), a, c, n, (lobe / 2, wide / 2, thick / 2)), colour, bone,
              fuse=False, surface="shell")


def curl(c, e1, e2, R, width, thick, turns=1.5, shrink=0.6, start=0.0):
    """A wood shaving: a flat ribbon rolled in a spiral in the plane of e1 and e2 about c, as wide as width across."""
    e1 = np.array(e1, float); e1 /= np.linalg.norm(e1)
    e2 = np.array(e2, float); e2 = e2 - e1 * (e2 @ e1); e2 /= np.linalg.norm(e2)
    ax = np.cross(e1, e2)
    c = np.array(c, float)
    def at(u, v):
        th = start + u * turns * 2 * math.pi
        r = R * (1 - shrink * u)
        w = width * (1 - 0.35 * u) * (v - 0.5)
        return (c + r[..., None] * (np.cos(th)[..., None] * e1 + np.sin(th)[..., None] * e2) + w[..., None] * ax)
    return outward(sheet(at, 72, 4, thick))


# ==== his own ====================================================================================================================
ch = sibling("chirpet")
Page, Frame, mix, tint, build, tone, curve, line_far, within, R_, B_ = ch.Page, ch.Frame, ch.mix, ch.tint, ch.build, ch.tone, ch.curve, ch.line_far, ch.within, ch.R_, ch.B_

WOOD, WOODL, WOODD, GRAIN, HOLLOW = "#A8652F", "#CB8A49", "#824621", "#5E3117", "#4A2C1A"
TAN, TANL, TAND, NOSE = "#A07B4F", "#C29D6C", "#735436", "#A98255"
LIMB, LIMBL, LIMBD, NAIL = "#9A7854", "#BB9A70", "#6B4F36", "#4E3828"
BLADE, BLADEL, BLADED, STEEL, STEELL = "#A98153", "#CBA473", "#76563A", "#A5A7AC", "#DADCDF"
CURL, CURLD, CURLIN, LEAFC, LEAFD, MOSSC, INK = "#EBCFA2", "#C79E6C", "#A97F55", "#6E9B3E", "#4C7430", "#6F9436", "#1E1310"
SLOPE = 1.2


def shell(k, name, at, nu, nv, thick, colour, under, bone, share=None, surface="shell"):
    """A bent plate with a colour for either face: at(u, v) its middle, colour(u, v) the outer face's, under the inner's."""
    V, F = sheet(at, nu, nv, thick); u, v = (q.ravel() for q in np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij")); n = len(u); mid = V.mean(0); c = colour(u, v); d = under(u, v) if callable(under) else tone(under, n)
    first = np.linalg.norm(V[:n] - mid, axis=1).sum() > np.linalg.norm(V[n:] - mid, axis=1).sum(); tint(k, name, outward((V, F)), np.vstack([c, d] if first else [d, c]), bone, share=share, surface=surface)


class Bowl:
    """A dome over a level axis of the picture: rows (px, py, half its width, up, down), front to back."""

    def __init__(self, g, rows):
        self.g = g; self.R = spline([r[:3] for r in rows], n=121); self.Q = spline([(r[3], r[4], 0) for r in rows], n=121); self.s = np.linspace(0, 1, 121); a = unit(*(R_ + B_ * SLOPE)); n = np.cross((0, 0, 1.0), a); self.S = n if n @ -B_ > 0 else -n

    def at(self, s, h, grow=0.0):
        """h: degrees from the crown down the near side (the far side's are negative); grow: pixels off the bowl."""
        x, y, w, up, dn = (np.interp(s, self.s, q) for q in (*self.R.T, self.Q[:, 0], self.Q[:, 1])); a = np.radians(h); c = np.cos(a); g = self.g
        P = (R_ * (x - g.cx)[..., None] + B_ * (SLOPE * (x - 495))[..., None]) + np.stack([0 * x, 0 * x, g.floor - y], -1)
        return (P + self.S * ((w + grow) * np.sin(a))[..., None] + np.stack([0 * x, 0 * x, np.where(c > 0, up + grow, dn + grow) * c], -1)) * g.U


def grain(u, h, seed, n, lo, hi, long=(0.12, 0.3), thick=1.0):
    """Short dark strokes along the wood: how much of one a place has. u along the bowl, h degrees round it."""
    q = np.random.default_rng(seed); m = np.zeros(len(u))
    for i in range(n):
        h0 = lo + (hi - lo) * (i + q.uniform(0.2, 0.8)) / n; u0, L, b = q.uniform(0.12, 0.88), q.uniform(*long), q.uniform(-3, 3); t = np.clip(np.abs(u - u0) / L, 0, 1); m = np.maximum(m, inside(np.abs(h - h0 - b * ((u - u0) / L) ** 2) - thick * 1.5 * (1 - t ** 2), thick) * (t < 1))
    return m


def shaving(g, name, x, y, d, R, turns, start, wide, shrink=0.62, face=(0.55, -0.8, 0.15), flip=1, nu=40):
    """A curl of wood: a ribbon rolled in a spiral about the picture's (x, y), its open side turned to face (right, away, up)."""
    ax = unit(*(R_ * face[0] + B_ * face[1] + np.array((0, 0, face[2])))); e1 = unit(*np.cross((0, 0, 1.0), ax)); e2 = np.cross(ax, e1); c = g.at(x, y, d); U = g.U
    def at(u, v):
        th = np.radians(start) + flip * u * turns * 2 * math.pi; r = R * U * (1 - shrink * u ** 0.8); w = wide * U * (1 - 0.35 * u) * np.minimum(1, 0.35 + u * 7) * (v - 0.5) + 0.12 * wide * U * np.sin(u * 5 + x)
        return c + (r * np.cos(th))[..., None] * e1 + (r * np.sin(th))[..., None] * e2 + w[..., None] * ax
    def out(u, v):
        c = mix(tone(CURL, len(u)), CURLD, 0.75 * inside(np.abs(v - 0.34 - 0.05 * np.sin(u * 9)) - 0.02, 0.09) * (u > 0.08)); c = mix(c, CURLD, 0.6 * smoothstep(0.55, 1.0, u)); return mix(c, CURLIN, inside(np.minimum(u, 1 - u) - 0.03, 0.02))
    V, F = sheet(at, nu, 5, 6.5 * U); u, v = (q.ravel() for q in np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, 5), indexing="ij")); n = len(u); far = lambda P: np.linalg.norm(np.cross(P - c, ax), axis=1).sum(); a, b = out(u, v), mix(tone(CURLIN, n), CURLD, 0.3 * (1 - u))
    tint(g.k, name, outward((V, F)), np.vstack([a, b] if far(V[:n]) > far(V[n:]) else [b, a]), "body", surface="leaf")


def blade(g, name, top, low, depth, thick, steel, bone="head"):
    """A jaw between its upper and its lower edge (points of the picture, root to tip): flat behind, a ridge down its near face."""
    n = 40; T, L = curve(top, n) if len(top) < 5 else line(top, n), curve(low, n); d = depth(np.linspace(0, 1, n)); f = np.linspace(0, 1, n); w = thick * (1 - 0.72 * f ** 2.2); V = []
    for i in range(n):
        M = T[i] * 0.42 + L[i] * 0.58
        V += [g.at(*T[i], d[i] - w[i] * 0.35), g.at(*M, d[i] - w[i]), g.at(*L[i], d[i] - w[i] * 0.35), g.at(*L[i], d[i] + w[i] * 0.6), g.at(*T[i], d[i] + w[i] * 0.6)]
    V = np.array(V); m = 5; ring = lambda i: [i * m + j for j in range(m)]; P, F, C = [], [], []                 # faces of their own, so the edges stay sharp
    def quad(q, k):
        i = len(P); P.extend(V[j] for j in q); C.extend([k] * len(q)); F.append(list(range(i, i + len(q))))
    for i in range(n - 1):
        for j in range(m):
            quad([ring(i)[j], ring(i)[(j + 1) % m], ring(i + 1)[(j + 1) % m], ring(i + 1)[j]], j)
    quad(ring(0)[::-1], 3); quad(ring(n - 1), 3); P = np.array(P); C = np.array(C); x, y, _ = g.on(P)
    c = np.where((C == 0)[:, None], srgb(BLADEL), np.where((C == 1)[:, None], srgb(BLADE), srgb(BLADED))); s = steel(x, y); c = mix(c, np.where((C == 0)[:, None], srgb(STEELL), np.where((C == 1)[:, None], srgb(STEEL), srgb("#7F8288"))), s); c = mix(c, INK, inside(np.abs(s - 0.5) - 0.28, 0.1))
    tint(g.k, name, outward((P, F)), c, bone, surface="metal", share=lambda Q: {bone: np.ones(len(Q))})


def line(L, n):
    """Straight from point to point, evenly."""
    L = np.array(L, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); t = np.linspace(0, s[-1], n)
    for q in s[1:-1]:
        t[np.abs(t - q).argmin()] = q
    return np.stack([np.interp(t, s, L[:, j]) for j in (0, 1)], 1)


def dulgherel(src, out):
    k = Kit(src, coat="shell"); U = 0.00053; g = Page(k, U, 495, 846); at = g.at; ax = lambda x: SLOPE * (x - 495); V = 5.4 * U; up = (0, 0, 1.0)
    side = -unit(*np.cross(up, unit(*(R_ + B_ * SLOPE))))
    # ---- the underside, the head with its nose
    F = Frame(k, at(400, 562, ax(400) - 6), 112 * U, yaw=-12, pitch=0); q = g.on(F.at((0, -1.0, 0))[None]); print("LOOKS", np.round([v[0] for v in q]), k.bones)
    g.barrel("belly", [(470, 590, ax(470), 80, 74, 60), (530, 594, ax(530), 128, 92, 70), (610, 592, ax(610), 146, 98, 70), (690, 588, ax(690), 134, 88, 70), (750, 580, ax(750), 88, 64, 50)], LIMB, "body", side=side)
    F.add("head", ell((0, 0, 0), (1.04, 1.0, 1.04), sub=5), TAN); F.add("nose", ell((0, -0.98, -0.20), (0.44, 0.40, 0.42)), NOSE); F.add("cheekR", ell((0.56, -0.70, -0.56), (0.38, 0.36, 0.32)), TAN); F.add("cheekL", ell((-0.56, -0.70, -0.56), (0.38, 0.36, 0.32)), TAN)
    # ---- the hood and the wing cases
    H = Bowl(g, [(424, 566, 118, 122, 104), (452, 566, 142, 158, 108), (490, 568, 160, 190, 106), (530, 570, 166, 204, 100), (566, 572, 160, 200, 92)]); lay = lambda B, far: (lambda u, v: B.at(u, far * (2 * v - 1)))
    def hood(u, v):
        h = 112 * (2 * v - 1); c = mix(tone(WOOD, len(u)), WOODD, 0.8 * smoothstep(52, 104, np.abs(h))); c = mix(c, WOODL, 0.9 * inside(np.hypot((h - 26) / 17, (u - 0.5) / 0.3) - 1, 0.6)); c = mix(c, WOODL, 0.7 * inside(np.hypot((h + 34) / 14, (u - 0.5) / 0.3) - 1, 0.6)); c = mix(c, GRAIN, 0.85 * grain(u, h, 5, 15, -100, 100, (0.22, 0.45), 1.35)); return mix(mix(c, WOODD, inside(u - 0.13, 0.03)), GRAIN, np.maximum(inside(np.abs(u - 0.14) - 0.012, 0.016), inside(np.minimum(1 - u, 1 - np.abs(2 * v - 1)) - 0.03, 0.02)))
    shell(k, "hood", lay(H, 112), 34, 70, 9 * U, hood, HOLLOW, "body")
    W = Bowl(g, [(548, 570, 140, 170, 52), (588, 570, 172, 206, 56), (640, 570, 186, 216, 58), (694, 570, 182, 211, 57), (744, 571, 166, 199, 55), (780, 573, 134, 166, 50), (804, 579, 90, 112, 40), (817, 588, 16, 20, 8)])
    BAND = 74
    def case(u, v):
        h = 106 * (2 * v - 1); a = np.abs(h); c = mix(tone(WOOD, len(u)), WOODD, 0.75 * smoothstep(60, 104, a)); c = mix(c, WOODL, 0.8 * inside(np.hypot((h - 36) / 15, (u - 0.46) / 0.3) - 1, 0.6)); c = mix(c, WOODL, 0.7 * inside(np.hypot((h + 36) / 15, (u - 0.46) / 0.3) - 1, 0.6))
        c = mix(c, GRAIN, 0.85 * np.maximum(grain(u, h, 3, 9, 12, 60, (0.14, 0.30), 1.15), grain(u, h, 4, 9, -60, -12, (0.14, 0.30), 1.15)) * smoothstep(0.86, 0.7, u)); c = mix(c, GRAIN, 0.8 * np.maximum(grain(u, h, 8, 3, 90, 102, (0.15, 0.3), 0.8), grain(u, h, 9, 3, -102, -90, (0.15, 0.3), 0.8))); c = mix(c, GRAIN, inside(a - 1.6, 1.4)); c = mix(c, GRAIN, 0.95 * inside(np.abs(a - BAND) - 9.5, 2)); return mix(c, GRAIN, inside(1 - np.abs(2 * v - 1) - 0.018, 0.012))
    shell(k, "case", lay(W, 106), 44, 92, 9 * U, case, HOLLOW, "body")
    # ---- the rope moulding: fat strands laid aslant, one over the next, along the foot of the wing cases and round their end
    for tag, z in (("R", 1), ("L", -1)):
        s = np.linspace(0.05, 0.985, 200); P = W.at(s, np.full(200, BAND * z * 1.0), 5.0); O = W.at(s, np.full(200, BAND * z * 1.0), 60.0) - P; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = 13
        for i in range(n):
            t = L[-1] * (i + 0.5) / n; p = np.array([np.interp(t, L, P[:, j]) for j in range(3)]); a = np.array([np.interp(t + 8 * U, L, P[:, j]) for j in range(3)]) - np.array([np.interp(t - 8 * U, L, P[:, j]) for j in range(3)]); a /= np.linalg.norm(a); o = np.array([np.interp(t, L, O[:, j]) for j in range(3)]); o -= a * (o @ a); o /= np.linalg.norm(o); b = np.cross(o, a); b *= np.sign(b[2]); r = math.radians(46)
            e = a * math.cos(r) - b * math.sin(r); c = np.cross(o, e); M, Q = framed(p, e, c, o, (36 * U, 14.5 * U, 13 * U), sub=3, deform=None); m = (M - p) @ c / U; m = m * np.sign(c[2]); q = np.linalg.norm(((M - p) @ np.stack([e / 36, c / 14.5], 1)) / U, axis=1)
            tint(k, f"strand{tag}{i}", (M, Q), mix(mix(mix(tone(ROPE, len(M)), WOODL, 0.8 * smoothstep(0, 9, m)), WOOD, 0.8 * smoothstep(2, -8, m)), GRAIN, 0.8 * smoothstep(0.86, 1.0, q)), "body")
    # ---- the heap on his back
    top = lambda x: ax(x)
    for i, (x, y, r, ry) in enumerate(((568, 374, 58, 34), (632, 362, 68, 38), (692, 380, 60, 36))):
        S, Q = ell(at(x, y, top(x)), (r * U, r * 1.1 * U, ry * U), deform=lumpy(5, 4, 0.12), sub=3); f = np.sin(S @ np.array((900.0, 300, 700)) * 0.9) * np.sin(S @ np.array((-500.0, 800, 600)) * 0.8); tint(k, f"heap{i}", outward((S, Q)), mix(tone(CURLIN, len(S)), CURLD, smoothstep(0.1, 0.6, f)), "body", surface="leaf")
    for i, (x, y, d, R, turns, start, wide, face, flip) in enumerate((
            (556, 300, -46, 47, 1.35, 60, 50, (0.45, -0.85, 0.10), 1), (610, 340, -78, 41, 1.30, 30, 40, (0.35, -0.9, 0.15), -1), (694, 344, -84, 55, 1.45, 120, 50, (0.60, -0.75, 0.1), 1), (562, 252, 20, 35, 1.10, 200, 38, (0.3, -0.9, 0.2), -1),
            (630, 262, 14, 38, 1.25, 320, 40, (0.4, -0.85, 0.2), 1), (762, 376, -128, 39, 1.15, 90, 42, (0.55, -0.8, 0.1), -1), (802, 416, -140, 22, 0.95, 250, 30, (0.4, -0.9, 0.1), 1), (520, 330, -10, 32, 0.95, 150, 34, (0.2, -0.95, 0.1), -1), (650, 330, 90, 46, 1.3, 40, 46, (0.5, 0.8, 0.2), 1), (692, 368, 70, 42, 1.3, 200, 44, (0.2, 0.9, 0.2), -1), (590, 318, 80, 40, 1.2, 100, 42, (-0.2, 0.9, 0.2), 1))):
        shaving(g, f"curl{i}", x, y + 5, top(x) + d, R * 1.1, turns, start, wide * 1.35, face=face, flip=flip)
    for i, (P, w, d) in enumerate((([(648, 312), (690, 292), (722, 262), (724, 232), (700, 217), (681, 222)], 20, 10), ([(500, 340), (476, 334), (462, 312), (464, 290)], 16, -12))):         # two that stand
        E = np.array([at(x, y, top(P[0][0]) + d) for x, y in curve(P, 24)]); T = np.gradient(E, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); X = unit(*(-B_ * 0.8 + R_ * 0.35 + np.array((0, 0, 0.45)))); X = np.cross(T, np.cross(X, T)); X /= np.linalg.norm(X, axis=1, keepdims=True); N = np.cross(T, X)
        side_ = unit(*(B_ * 0.55 + R_ * 0.5 + np.array((0, 0, 0.3)))); f = lambda u, v, E=E, w=w: np.stack([np.interp(u, np.linspace(0, 1, 24), E[:, j]) for j in range(3)], -1) + side_ * ((v - 0.5) * 2 * w * U * (0.75 + 0.35 * np.sin(np.pi * u)))[..., None]
        shell(k, f"strip{i}", f, 26, 5, 5 * U, lambda u, v: mix(tone(CURL, len(u)), CURLD, 0.7 * inside(np.abs(v - 0.4) - 0.03, 0.1)), lambda u, v: mix(tone(CURL, len(u)), CURLD, 0.7 * inside(np.abs(v - 0.6) - 0.03, 0.1)), "body", surface="leaf")
    for i, (x, y, d, w, z, L) in enumerate(((512, 318, -20, -0.55, 0.85, 62), (714, 336, -44, 0.75, 0.65, 62), (622, 366, -104, 0.35, -0.95, 66), (652, 306, 90, 0.5, 0.8, 58), (560, 330, 100, -0.5, 0.7, 56))):
        q = at(x, y, top(x) + d); e = unit(*(R_ * w + np.array((0, 0, z)))); b = unit(*np.cross(e, B_)); b = unit(*(b + B_ * 0.35 * (1 if d < 50 else -1))); M, Q = sheet(lambda u, v: q + (e * L * U) * u[..., None] + b * ((2 * v - 1) * 0.30 * L * U * np.sin(np.pi * np.clip(u, 0.02, 0.985)) ** 0.8 * (1.25 - 0.5 * u))[..., None] - B_ * (0.12 * L * U * (np.abs(2 * v - 1) - 1) * np.sin(np.pi * u))[..., None], 14, 9, 5 * U); s = (M - q) @ b / U; tint(k, f"leaf{i}", outward((M, Q)), mix(mix(tone(LEAFC, len(M)), LEAFD, 0.6 * (s > 0)), LEAFD, inside(np.abs(s) - 1.5, 1.5)), "body", surface="leaf")
    for i, (B, s, h, r) in enumerate(((H, 0.85, 12, 24), (W, 0.16, 24, 25), (W, 0.42, 26, 30), (W, 0.62, 30, 26), (W, 0.74, 16, 24), (H, 0.8, -14, 24), (W, 0.22, -26, 28), (W, 0.46, -28, 26), (W, 0.66, -26, 27))):
        q = np.random.default_rng(i + 3)
        for j in range(3):
            t = 2.1 * j + i; a, c = s + 0.09 * math.cos(t) * r / 26, h + 8.5 * math.sin(t) * r / 26; p = B.at(np.array(a), np.array(c), 3.0); n = unit(*(B.at(np.array(a), np.array(c), 60.0) - p)); e = unit(*np.cross(n, (0.3, 0.9, 0.2))); r_ = r * q.uniform(0.62, 0.9); S, Q = framed(p, e, np.cross(n, e), n, (r_ * 1.15 * U, r_ * U, r_ * 0.6 * U), sub=2, deform=lumpy(4, 3, 0.3)); z = (S - p) @ n / (r_ * 0.6 * U)
            tint(k, f"moss{i}{j}", (S, Q), mix(tone(MOSSC, len(S)), LEAFD, 0.85 * smoothstep(0.55, 0.0, z)), "body", surface="leaf")
    # ---- the jaws: a chisel and a gouge
    nod = lambda P: {"head": np.ones(len(P))}; D_ = np.arange(-420, 120, 1.0)
    def skin_at(x, y):                                                           # how deep the head's surface lies under a point of the picture
        h = F.back(np.array([at(x, y, d) for d in D_])); return min(D_[i[0]] for i in (np.nonzero((((h - c) / r) ** 2).sum(1) < 1)[0] for c, r in (((0, 0, 0), (1.04, 1.0, 1.04)), ((0.56, -0.70, -0.56), (0.38, 0.36, 0.32)), ((-0.56, -0.70, -0.56), (0.38, 0.36, 0.32)))) if len(i))
    blade(g, "chisel", [(440, 608), (390, 616), (362, 640), (330, 654), (311, 646), (313, 668), (255, 690), (207, 699)], [(446, 640), (428, 676), (378, 710), (310, 728), (252, 717), (207, 702)], lambda f: skin_at(425, 622) + 26 - 92 * f, 27, lambda x, y: inside(np.maximum(690 + (x - 255) * 0.13 - y, (x - 320) + (y - 702) * 0.5), 3))
    blade(g, "gouge", [(318, 566), (276, 564), (228, 580), (166, 630), (148, 701)], [(318, 606), (268, 610), (252, 642), (229, 626), (170, 668), (146, 703)], lambda f: skin_at(308, 588) + 22 - 118 * f, 25, lambda x, y: inside(x - 172 + (y - 650) * 0.12, 3))
    for tag, P, d in (("R", [(376, 616, 9), (366, 632, 9), (350, 642, 7), (342, 640, 1.5)], skin_at(384, 616) + 4), ("L", [(312, 604, 8), (300, 624, 8), (302, 640, 6), (306, 646, 1.5)], skin_at(318, 600) + 4)):
        g.rod(f"palp{tag}", [(x, y, d, r) for x, y, r in P], LIMB, "head", seg=9, per=5, soft=2, share=nod)
    # ---- the feelers, beaded, and the pencil behind one
    for tag, P, d, m in (("R", [(404, 486), (392, 398), (375, 352), (358, 322), (336, 302)], -34, skin_at(404, 488) + 4), ("L", [(336, 472), (298, 400), (276, 378), (246, 356), (196, 340)], -30, skin_at(338, 474) + 4)):
        for i in range(4):
            a, b = np.array(P[i], float), np.array(P[i + 1], float); r = (9.5, 11, 11.5, 12)[i]; g.rod(f"bead{tag}{i}", [(*a, m + d * i / 4, r * 0.62), (*(a + (b - a) * 0.7), m + d * (i + 0.6) / 4, r), (*(a + (b - a) * 0.97), m + d * (i + 0.95) / 4, r * 0.8)], lambda j, V_: mix(tone(LIMB, len(V_)), LIMBD, 0.7 * smoothstep(0.4, 0.0, j)), "head", seg=11, per=4, soft=1, share=nod)
    a, b = skin_at(338, 474) - 22, skin_at(404, 488) + 16; g.rod("pencil", [(x, y, a + (b - a) * (x - 312) / 80, r) for x, y, r in ((252, 464, 1.5), (274, 451, 11), (276, 450, 11.5), (350, 409, 11.5), (351, 408.5, 12.5), (360, 403.5, 12.5), (361, 403, 11.5), (371, 397, 10))], lambda j, V_: mix(mix(mix(mix(mix(tone(INK, len(V_)), "#E3C190", smoothstep(0.35, 0.42, j)), "#B8702F", smoothstep(1.4, 1.6, j)), WOODD, 0.7 * inside(np.abs(j - 2.5) - 0.42, 0.05) * (np.abs((V_[:, 2] / U) % 11 - 5) < 1.4)), STEELL, smoothstep(3.4, 3.6, j)), "#CE8C7E", smoothstep(5.4, 5.6, j)), "head", seg=8, per=4, soft=0, share=nod)
    # ---- the six legs
    def leg(tag, bone, P, d, toes, thorns):
        hs = lambda Q: {bone: np.full(len(Q), 0.85), "body": np.full(len(Q), 0.15)}; h, n, a, f = (np.array(p, float) for p in P); z = np.array(d, float); lit = lambda c0: (lambda j, V_: mix(mix(tone(c0, len(V_)), LIMBL, 0.8 * inside(np.abs(j - 1) - 0.6, 0.3) * smoothstep(0.0, 0.7, ((V_ - V_.mean(0)) @ -R_) / (9 * U)) * ((V_ - V_.mean(0)) @ B_ < 0)), LIMBD, 0.9 * inside(np.minimum(j, 2 - j) - 0.14, 0.08)))
        L = lambda p, q, t: tuple(p + (q - p) * t); T = lambda i, t: z[i] + (z[i + 1] - z[i]) * t
        g.rod(f"thigh{tag}", [(*L(h, n, 0.0), T(0, 0), 20), (*L(h, n, 0.5), T(0, 0.5), 27), (*L(h, n, 1.0), T(0, 1), 19)], lit(LIMB), "body", seg=14, per=6, share=hs); g.rod(f"shin{tag}", [(*L(n, a, -0.04), T(1, -0.04), 18), (*L(n, a, 0.6), T(1, 0.6), 23), (*L(n, a, 1.0), T(1, 1), 19)], lit(LIMB), "body", seg=14, per=6, share=hs)
        g.rod(f"foot{tag}", [(*L(a, f, -0.2), T(2, 0), 14), (*L(a, f, 0.5), T(2, 0.5), 18), (*f, T(2, 1), 13)], LIMBD, "body", seg=12, per=5, share=hs)
        for i, (q, e) in enumerate(toes):
            m = (f + q) / 2; g.rod(f"toe{tag}{i}", [(*f, z[3], 11), (m[0], m[1] - 5, z[3] + e / 2, 10), (*q, z[3] + e, 1.5)], lambda j, V_: mix(tone(LIMB, len(V_)), NAIL, smoothstep(0.9, 1.2, j)), "body", seg=9, per=5, soft=2, share=hs)
        for i, t in enumerate((0.5, 0.86)):
            p = np.array(L(n, a, t)); w = np.array(thorns, float); q = p + w * 16; g.rod(f"thorn{tag}{i}", [(*q, T(1, t), 11), (*(q + w * 14 + (a - n) * 0.14), T(1, t), 1.5)], LIMBD, "body", seg=7, per=3, soft=0, share=hs)
    leg("fR", "legR", [(530, 640), (562, 690), (528, 796), (520, 818)], (-118, -168, -182, -190), (((494, 842), -16), ((532, 846), -26)), (1, 0.1)); leg("mR", "midR", [(596, 662), (674, 656), (712, 798), (720, 820)], (-50, -108, -118, -122), (((744, 845), -26), ((764, 840), 2)), (-1, 0.2)); leg("hR", "hindR", [(712, 654), (782, 644), (832, 794), (846, 820)], (70, 34, 26, 22), (((862, 846), -26), ((886, 840), 6)), (1, -0.1))
    leg("fL", "legL", [(404, 660), (344, 676), (318, 796), (300, 820)], (-24, -36, -58, -66), (((262, 838), -4), ((284, 846), -26)), (-1, 0.1)); leg("mL", "midL", [(496, 660), (440, 676), (420, 796), (404, 820)], (96, 122, 134, 128), (((372, 838), 6), ((394, 846), -20)), (1, 0.2)); leg("hL", "hindL", [(640, 654), (602, 668), (596, 796), (586, 822)], (262, 306, 330, 328), (((556, 840), 8), ((580, 846), -18)), (1, 0.1))

    def skin(P, C0):
        x, y, d = g.on(P); c = np.array(C0); h = F.back(P); hd = np.linalg.norm(h - (0, -0.2, -0.05), axis=1) < 1.36; bel = ~hd
        c = mix(c, TANL, 0.7 * hd * inside(np.linalg.norm((h - (-0.12, -0.72, 0.74)) / (0.36, 0.4, 0.2), axis=1) - 1, 0.5)); c = mix(c, TAND, 0.75 * hd * smoothstep(-0.35, -0.95, h[:, 2])); n_ = (h - (0, -0.98, -0.20)) / (0.44, 0.40, 0.42); r = np.linalg.norm(n_, axis=1); c = mix(c, TANL, 0.9 * inside(np.linalg.norm((n_ - (-0.42, -0.62, 0.58)) / (0.3, 0.5, 0.36), axis=1) - 1, 0.5)); c = mix(c, TAND, 0.9 * hd * inside(np.abs(r - 1.05) - 0.03, 0.06))
        for s in (1, -1):
            c = mix(c, TANL, 0.85 * hd * inside(np.abs(np.linalg.norm((h - (0.68 * s, -0.74, 0.16)) / (1, 1, 1.05), axis=1) - 0.42) - 0.05, 0.05) * (h[:, 1] < 0))
        c = mix(c, LIMBD, 0.7 * bel * smoothstep(640, 690, y)); return mix(c, LIMBD, 0.9 * bel * inside(np.abs((x - 0.5 * (y - 640) + 24) % 48 - 24) - 1.5, 2.4) * (d < ax(x)))
    def weigh(P, W_, bone):
        h = F.back(P); w = np.maximum(W_[:, bone["head"]] / W_.sum(1), inside(np.linalg.norm(h - (0, -0.2, -0.05), axis=1) - 1.15, 0.2)); X = np.zeros_like(W_); X[:, bone["head"]] = w; X[:, bone["body"]] = 1 - w; return X
    k.weigh = weigh; build(k, skin, voxel=V, smooth=3, band=0.002, wband=0.02); sibling("radaskon").crisp(k); board(k.ob)
    ROUND = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
    def look(u, v):
        c = mix(tone("#2E191A", len(u)), "#6A4436", 0.9 * smoothstep(-0.15, -0.95, v)); c = mix(c, INK, inside(np.hypot(u, v - 0.12) - 0.55, 0.2)); c[np.hypot((u + 0.30) / 0.27, (v - 0.42) / 0.30) < 1] = srgb("#F2F5FA"); c[np.hypot((u - 0.44) / 0.17, (v + 0.52) / 0.15) < 1] = srgb("#C9D2E0"); return c
    ch.eyes(k, F, (0.68, -0.72, 0.16), (0.68, -0.72, 0.14), (0.355, 0.375), ROUND, look, TAN, INK, rim=INK, lift=0.0022, line=0.15, rimwide=1.10, shut=1.0, rings=16, segs=48); k.export(out)


if __name__ == "__main__":
    dulgherel(*args())
