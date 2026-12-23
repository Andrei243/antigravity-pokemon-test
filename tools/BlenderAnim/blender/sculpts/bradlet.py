# Bradlet, a fir sapling (Carpathia No. 10076), sculpted from nothing on the skeleton and clips of the game's own export of
# it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/bradlet.py -- <the export's Bradlet.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10076-Bradlet.jpg) and its brief (CP-dex-2-mountains, "76. Bradlet: a
# fir sapling"): a little fir out for a walk. Four falls of drooping boughs, each slope hollow and flaring to its hem, the hem
# cut into long uneven points that lean; between the third and the last a dark hollow with two amber eyes in it, wary; under
# them the stub of a trunk on two short sawn-off legs in mid stride; a cone hangs behind on a twig, where a tail would be.
#
# tier (one fall of boughs, its hem cut into points) and saw (a sawn-off end) are for whoever needs them.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, srgb, smoothstep, unit, spline, outward, sibling, args

c_ = sibling("clopotel"); br = sibling("bradonor")
v_, u_, m, mix, flat = c_.v_, c_.u_, c_.m, c_.mix, c_.flat
TOWARD, RIGHT, UP, Place, around = c_.TOWARD, c_.RIGHT, c_.UP, c_.Place, c_.around

FIR, FIRLT, FIRDK, FIRDP = "#42694A", "#679467", "#294533", "#1E3125"
HOLLOW, HOLLOWLT, INK = "#1A271C", "#2B3D2B", "#0C130D"
BARK, BARKLT, BARKDK, GRAIN, GRAINDK = "#7A5C46", "#957358", "#4F3929", "#BD9870", "#6E4F38"
CONE, CONELT, CONEDK = "#7B5440", "#A87A5A", "#3A2219"
IRIS, IRISLT, PUPIL = "#F0A95E", "#FFD08C", "#22331F"
AT = Place(510, 902, 0.001042)


# ==== boughs =======================================================================================================================
def tier(U, z, rows, cut, tip, teeth, seed, tones=(FIRLT, FIR, FIRDK, FIRDP), flick=10.0, lean=0.35, thick=11.0, nv=13, per=8, top=None, brim=None, under=None, uneven=0.35):
    """A fall of boughs round the upright axis. rows: (height on the picture, radius) of its slope, in pixels; z(py) gives the
    height on the model. Its hem runs at cut between the points and at tip on them, each a number or a function of the angle
    (0 to the front, degrees). top: where it begins, a function of the angle too, so that it can be open before a face. brim:
    where the hem of the fall above ends: under it lies its shadow. Returns the shape and its colours."""
    rs = np.random.RandomState(seed); fn = lambda v: v if callable(v) else (lambda a: np.full(np.shape(a), float(v)))
    cut, tip, top = fn(cut), fn(tip), fn(rows[0][0] if top is None else top); R = around(rows); w = 1 + uneven * rs.uniform(-1, 1, teeth); e = np.concatenate([[0], np.cumsum(w) / w.sum()]) * 360 + rs.uniform(0, 20)
    A, hem, hi, sh = [], [], [], []
    for i in range(teeth):
        x = np.linspace(-1, 1, per, endpoint=False); c = lean * rs.choice([-1, 1]) * rs.uniform(0.5, 1.2); up = np.where(x < c, (x + 1) / (c + 1), (1 - x) / (1 - c)); mid = (e[i] + e[i + 1]) / 2; a = mid + x * (e[i + 1] - e[i]) / 2
        g = rs.uniform(0.62, 1.12) * (0.7 + 0.3 * w[i]); L = cut(a) + (tip(a) - cut(a)) * g * up ** 1.15; A.append(a); hem.append(L); hi.append(up); sh.append(np.full(per, c * 9.0 * g))
    A, hem, hi, sh = map(np.concatenate, (A, hem, hi, sh)); n = len(A); q = np.linspace(0, 1, nv) ** 0.9; T = top(A)
    Y = T[:, None] + (hem - T)[:, None] * q[None]; Q = smoothstep(0.35, 1.0, q)[None]; TH = np.radians(A[:, None] + sh[:, None] * Q ** 2)
    r = R(Y) + (flick * hi[:, None] ** 1.5 * Q ** 2 + (hi[:, None] - 0.5) * 9 * smoothstep(0.2, 0.9, q)[None])
    P = np.stack([r * U * np.sin(TH), -r * U * np.cos(TH), z(Y)], -1); X = np.concatenate([P[-1:], P, P[:1]]); N = np.cross(np.gradient(X, axis=1), np.gradient(X, axis=0))[1:-1]; N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
    o = np.stack([np.sin(TH), -np.cos(TH), 0 * TH], -1); N *= np.where((N * o).sum(-1, keepdims=True).mean() < 0, -1, 1)
    I = P - N * (thick * U * (0.25 + 0.75 * (1 - q[None, :, None]) ** 0.5))
    lt, base, dk, dp = map(srgb, tones); C = np.tile(base, (n * nv, 1)); f = np.ravel
    C = mix(C, dk, f(smoothstep(0.42, 0.0, hi)[:, None] * smoothstep(0.35, 0.8, q)[None]) * 0.75)                                      # between two points
    C = mix(C, lt, f(smoothstep(0.55, 1.0, hi)[:, None] * smoothstep(0.55, 0.95, q)[None]) * 0.35)
    if brim is not None:
        C = mix(C, dk, f(smoothstep(34, 14, Y - fn(brim)(A)[:, None] - 16 * np.sin(np.radians(A * teeth * 0.55 + seed * 40))[:, None])) * 0.9)
    S, K = br.shell(P, I, C.reshape(n, nv, 3), np.tile(dp, (n, nv, 1)), closed=True); return S, K


def saw(p, d, r, long_, seed=0, bark=(BARK, BARKDK), grain=(GRAIN, GRAINDK), seg=26):
    """A sawn-off end: a stub of wood along d from p, its bark round it and the rings of its years on its face."""
    d = unit(*d); V, F = lathe(p, d, [(0, long_), (r * 0.34, long_), (r * 0.5, long_), (r * 0.72, long_), (r * 0.84, long_), (r * 0.95, long_ * 0.93), (r * 0.98, long_ * 0.6), (r * 0.92, 0.0), (0, 0.0)], seg=seg)
    q = (V - p) @ d; e = np.linalg.norm(V - p - q[:, None] * d, axis=1); face = q > long_ * 0.97; C = np.where(face[:, None], srgb(grain[0]), srgb(bark[0])); C = mix(C, grain[1], face * np.maximum((np.abs(e - r * 0.5) < r * 0.06) * 0.9, (e < r * 0.1) * 0.9)); return outward((V, F)), C


# ==== Bradlet ======================================================================================================================
def add_boughs(k):
    U = AT.U; z = lambda y: (AT.floor - np.asarray(y, float)) * U
    first = [(121, 3), (128, 11), (160, 27), (200, 44), (250, 70), (300, 100), (335, 122), (380, 148)]
    second = [(286, 76), (340, 106), (400, 140), (440, 169), (480, 195), (530, 222)]
    third = [(410, 108), (470, 139), (540, 181), (590, 218), (630, 246), (680, 272)]
    last = [(540, 150), (620, 194), (680, 232), (715, 260), (750, 282), (800, 302)]
    d = lambda a, c: np.abs((a - c + 180) % 360 - 180)
    lift = lambda a: 44 * smoothstep(48, 18, d(a, FACE))                                                                  # the hem over the eyes draws up
    open_ = lambda a: 560 + (np.sqrt(np.clip(1 - (d(a, FACE) / 47) ** 2, 0, 1)) * 116 + 24 * (np.abs(((np.asarray(a) - FACE) / 13.0) % 1 - 0.5) - 0.25)) * smoothstep(50, 44, d(a, FACE))               # and the last fall is open before them
    side = lambda P: (lambda q: {"armR": q * (P[:, 0] > 0), "armL": q * (P[:, 0] < 0), "body": 1 - q})(0.34 * smoothstep(0.08, 0.26, np.abs(P[:, 0])) * smoothstep(0.32, 0.2, P[:, 2]))
    for i, (rows, cut, tip, n, seed, kw) in enumerate(((first, 312, 376, 11, 5, {}), (second, 436, 510, 14, 8, dict(brim=360)), (third, lambda a: 588 - lift(a), lambda a: 652 - lift(a) * 0.8, 16, 21, dict(brim=492)), (last, 702, 772, 17, 13, dict(brim=lambda a: 640 - lift(a), top=open_)))):
        S, C = tier(U, z, rows, cut, tip, n, seed, flick=(8, 11, 13, 16)[i], **kw); m.tint(k, f"fall{i}", S, C, "body", share=side if i == 3 else None, surface="leaf")


FACE = 8.0                                                      # which way it looks, in degrees from the front toward the camera
EYES, EYE = ((404, 632), (497, 634)), (24, 35)


def add_trunk(k):
    U = AT.U; at = AT
    k.add("heart", lathe((0, 0, 0), UP, [(0, 0.2), (0.13, 0.215), (0.185, 0.26), (0.17, 0.33), (0.12, 0.46), (0.06, 0.6), (0, 0.68)], seg=32), HOLLOW, "body", surface="leaf")
    k.add("trunk", m.loft([(at(506, 690, 0), 0.082, 0.078, 0.078), (at(506, 745, 0), 0.082, 0.078, 0.078), (at(506, 790, 0), 0.086, 0.08, 0.08)], TOWARD, side=RIGHT, seg=26, sq=2.3), BARK, "body", surface="leaf")
    for b, L, r in (("legL", [(474, 770, 10), (440, 818, 34), (408, 850, 58)], (50, 43, 38)), ("legR", [(548, 770, -8), (566, 822, -14), (576, 866, -14)], (48, 44, 40))):
        P = at.line(L); k.add("shin" + b, tube(P, np.array(r) * U, seg=18, per=6), BARK, b, surface="leaf"); d = unit(*(P[-1] - P[-2])); r0 = r[-1] * U
        S, C = saw(P[-1] + d * r0 * 0.35, d, r0 * 0.93, r0 * 0.75); low = S[0][:, 2].min(); S = (S[0] - (0, 0, low * (low < 0.0)), S[1]); m.tint(k, "end" + b, S, C, b, surface="leaf")


def add_cone(k):
    U = AT.U; at = AT; P = spline(at.line([(610, 700, -56), (640, 736, -58), (676, 744, -58), (692, 764, -58)]), n=12); u_.cord_of(k, "twig", P, 6 * U, BARKDK, "tail", seg=7, surface="leaf", ends=1)
    o, dn = np.array(at(692, 760, -58)), unit(*(-UP + RIGHT * 0.16)); L, r = 122 * U, 49 * U; X = unit(*np.cross(dn, TOWARD)); Y = np.cross(dn, X); S, C = [], []
    prof = around([(0, 0.5), (0.12, 0.84), (0.34, 1.0), (0.6, 0.94), (0.82, 0.68), (1, 0.28)]); V, F = lathe(o, dn, [(prof(t) * r * 0.86, t * L) for t in np.linspace(0, 1, 9)], seg=16); S.append(outward((V, F))); C.append(flat(CONEDK, len(V)))
    for i, t in enumerate(np.linspace(0.02, 0.8, 5)):
        n = (5, 6, 7, 6, 5)[i]; w = prof(t + 0.1) * r
        for j in range(n):
            a = 2 * math.pi * (j + 0.5 * (i % 2)) / n; e = X * math.cos(a) + Y * math.sin(a); s = np.cross(dn, e); c = o + dn * t * L; h = L * 0.26; b = w * math.sin(math.pi / n) * 1.04
            Q = [c + e * w * 0.72 - s * b * 0.5, c + e * w * 0.72 + s * b * 0.5, c + dn * h * 0.55 + e * w * 1.06 + s * b * 1.02, c + dn * h * 1.02 + e * w * 1.12 + s * b * 0.45, c + dn * h * 1.02 + e * w * 1.12 - s * b * 0.45, c + dn * h * 0.55 + e * w * 1.06 - s * b * 1.02, c + dn * h * 0.62 + e * w * 1.2, c + dn * h * 0.6 + e * w * 0.6]
            f = [[0, 1, 6], [1, 2, 6], [2, 3, 6], [3, 4, 6], [4, 5, 6], [5, 0, 6], [1, 0, 7], [2, 1, 7], [3, 2, 7], [4, 3, 7], [5, 4, 7], [0, 5, 7]]; S.append(outward((np.array(Q), f))); C.append(np.stack([srgb(q) for q in (CONEDK, CONEDK, CONE, CONELT, CONELT, CONE, CONE, CONEDK)]))
    m.tint(k, "cone", m.join(S), np.vstack(C), "tail", surface="leaf")


def look(u, v):
    """Amber, a tall dark pupil toward the middle of the face, one bold glint."""
    C = mix(flat(IRIS, len(u)), IRISLT, smoothstep(0.1, -0.8, v)); C[np.hypot(u / 0.97, v / 0.97) > 0.92] = srgb("#A56A30"); C[np.hypot((u - 0.1) / 0.42, (v - 0.02) / 0.78) < 1] = srgb(PUPIL); C[np.hypot((u + 0.1) / 0.24, (v - 0.4) / 0.22) < 1] = (1, 1, 1); return C


def bradlet(src, out):
    k = Kit(src, coat="leaf"); at = AT; U = at.U; half = lambda P: {"head": np.full(len(P), 0.5), "body": np.full(len(P), 0.5)}
    add_trunk(k); add_boughs(k); add_cone(k)
    a = math.radians(FACE); f = np.array([math.sin(a), -math.cos(a), 0]); V, F = ell((0, 0, 0), (1, 1, 1), sub=4); s = np.array([math.cos(a), math.sin(a), 0]); c = np.array([0, 0, (at.floor - 634) * U]) + f * 0.085
    V = c + V[:, :1] * s * 0.17 + V[:, 1:2] * f * 0.112 + V[:, 2:] * UP * 0.105; px, py, _ = at.back(V); m.tint(k, "face", outward((V, F)), mix(flat(HOLLOW, len(V)), HOLLOWLT, smoothstep(70, 10, np.hypot((px - 452) * 0.8, py - 676))), "head", share=half, surface="leaf"); tree = m.tree_of((V, F))
    c_.brush(k, tree, at, "frown", [(437, 668), (449, 662), (462, 669)], (1.5, 3.6, 1.5), INK, "head", share=half); c_.brush(k, tree, at, "nose", [(445, 648), (451, 652), (458, 648)], (1.5, 3.2, 1.5), INK, "head", share=half)
    def skin(P, C):
        px, py, t = at.back(P); wood = smoothstep(0.245, 0.225, P[:, 2]); g = np.sin(px * 0.16 + 1.4 * np.sin(py * 0.035) + t * 0.12); B = mix(flat(BARK, len(P)), BARKLT, smoothstep(0.2, 1, g) * 0.7); B = mix(B, BARKDK, smoothstep(-0.55, -0.95, g) * 0.95 + smoothstep(752, 730, py) * 0.6); return C * (1 - wood[:, None]) + B * wood[:, None]
    u_.build(k, skin, voxel=0.0075, smooth=3, band=0.01, wband=0.03)
    c_.round_eyes(k, tree, at, EYES, EYE, look, "#3C5539", INK, "head", line=0.15, rim="#0C130D", wide=1.14, share=half)
    k.export(out)


if __name__ == "__main__":
    bradlet(*args())
