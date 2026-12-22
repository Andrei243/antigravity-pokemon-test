# Nazdravan, the horse that eats embers (Carpathia No. 10249), sculpted from nothing on the skeleton and clips of the
# game's own export of it (sculptkit.py), on the four steeds' frame (murgila.py, through sibling("murgila")):
#   blender --background --factory-startup --python sculpts/nazdravan.py -- <the export's Nazdravan.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10249-Nazdravan.jpg) and its brief: the hero's horse, which ate
# glowing coals and grew wings: a strong, arch-necked horse of burnished bronze going to smouldering red over breast,
# belly and legs, with the coals showing through the skin in streaks. Its mane is a fire that leaps from the crest and
# streams back in fused tongues, pale at the root and red at the points, its tail the same fire thrown up and falling.
# The wings are folded down along the flanks: a round shoulder scaled with coverts, a row of flame-edged feathers over
# it, and the long quills beneath, trailing out past the rump, fire licking along their edges to gold points. Old wise
# amber eyes, a glow in the nostrils. The smoke and the sparks in the air are drawn effects and are left out.
#
# Flames (the first sculpt's tongues of fire) stays here as it was: nazdravantale.py, zburatortale.py, hutulmaretale.py
# and stindractale.py take it, and nazdravantale.py leaves out the parts named wingbase, covert, feather and tip.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, lathe, srgb, smoothstep, unit, spline, outward, sibling, args

m = sibling("murgila")
vane = sibling("glacirune").vane
mix, ramp = m.mix, m.ramp

BRONZE, SHEEN, RED, REDD, LEG, HOOF, RIM = "#AC6635", "#D68E48", "#923524", "#6C2419", "#54291D", "#3E261D", "#F0762C"
MUZZLE, NOSTRIL, EMBER, CORE = "#4A3428", "#FF8A34", "#FF7A2C", "#FFC45C"
QUILL, QUILL2, COVERT, COVERT2, FIRE1, FIRE2 = "#5E3C26", "#4C2F20", "#9A6A3C", "#80542F", "#F9832E", "#FFC550"
ORANGE, DEEP, YELLOW = "#FF7A22", "#E8481A", "#FFD040"


# --- flames, Rapidash's way (rapidash.py builds as it is read and cannot be imported): tongues that taper and flick
# with ragged edges, orange outside and a yellow heart, gathered into one glowing piece a bone and colour ------------
def _frame(d, side):
    d = np.array(d, float); d /= np.linalg.norm(d)
    s = np.array(side, float); s -= d * np.dot(s, d); s /= np.linalg.norm(s)
    return np.stack([s, np.cross(d, s), d], axis=1)


class Flames:
    def __init__(self):
        self.count, self.groups = 0, {}

    def tongue(self, base, d, length, width, side=(0, 0, 1), flick=0.35, thick=0.4, rag=0.24, root=0.5, sub=3):
        self.count += 1
        ph = 2.3 * self.count
        def shape(V):
            V = V.copy()
            t = np.clip((V[:, 2] + 1) / 2, 0, 1)
            w = (1 - t ** 1.1) ** 1.15 * (root + (1.55 - root) * np.sqrt(t))
            s = np.where(V[:, 0] >= 0, 1.0, -1.0)
            edge = 1 + rag * np.sin(2 * math.pi * 1.6 * t + ph + s * 2.1) * smoothstep(0.1, 0.35, t)
            V[:, 0] *= w * edge; V[:, 1] *= w
            V[:, 0] += flick * (2.1 * t ** 2.4 - 0.55 * np.sin(math.pi * t))
            return V
        V, F = ell((0, 0, 0), (width, width * thick, length / 2), deform=shape, sub=sub)
        fr = _frame(d, side)
        return V @ fr.T + np.array(base, float) + fr[:, 2] * length / 2, F

    def flame(self, base, d, length, width, bone, side=(0, 0, 1), flick=0.35, heart=True, color=ORANGE,
              glow="#FF7A2A"):
        width *= 1.35
        b, dd = np.array(base, float), unit(*d)
        self.groups.setdefault((bone, color, glow), []).append(self.tongue(b, dd, length, width, side, flick))
        if heart:
            ny = _frame(dd, side)[:, 1]
            for sg in (1, -1):
                self.groups.setdefault((bone, YELLOW, "#FFD860"), []).append(
                    self.tongue(b + dd * 0.004 + ny * sg * width * 0.24, dd, length * 0.6, width * 0.56, side,
                                flick * 0.5, thick=0.3, rag=0.16, root=0.2))

    def add_to(self, k, name):
        for i, ((bone, color, glow), shapes) in enumerate(self.groups.items()):
            V, F, off = [], [], 0
            for sv, sf in shapes:
                sv, sf = outward((sv, sf))
                V.append(sv); F.extend([[j + off for j in f] for f in sf]); off += len(sv)
            k.add(f"{name}{i}", (np.vstack(V), F), color, bone, fuse=False, glow=glow, surface="fur")


# ---- the fire ----------------------------------------------------------------------------------------------------------------------
class Fire:
    """Tongues of flame run into one body of fire, each drawn whole to its point; its colours go by how far along its tongue
    a place is, paler down the tongue's middle. One glowing piece."""

    def __init__(self):
        self.tongues = []

    def tongue(self, pts, radii, t0=0.0, t1=1.0):
        self.tongues.append((spline(pts, n=26), np.interp(np.linspace(0, 1, 26), np.linspace(0, 1, len(radii)), radii), t0, t1))

    def lick(self, base, d, L, r, bend, up, curl=0.12, side=0.0, t0=0.0):
        """A tongue from base along d: it bows by bend and flicks up at its point."""
        base, d = np.array(base, float), unit(*d); up = np.array(up, float); up = unit(*(up - d * (up @ d))); w = np.cross(d, up)
        P = [base + d * L * q + up * L * (bend * math.sin(2 * math.pi * q * 0.95) + curl * q ** 3) + w * L * side * q * q for q in np.linspace(0, 1, 9)]
        self.tongue(P, [r * g for g in (0.8, 1, 1.02, 0.95, 0.8, 0.62, 0.42, 0.22, 0.04)], t0)

    def shape(self, k, axis, f=0.62, voxel=0.0105):
        S = [m.tress(P[::2], r[::2], axis, f, seg=12, per=3)[0] for P, r, _, _ in self.tongues]
        whole = [m.tress(P[8::2], r[8::2] + 0.0012, axis, f, seg=10, per=2)[0] for P, r, _, _ in self.tongues]
        return m.join([m.melt(k, S, voxel, 3)] + whole)

    def colours(self, V, stops):
        near, T, H = np.full(len(V), 9e9), np.zeros(len(V)), np.zeros(len(V))
        for P, r, t0, t1 in self.tongues:
            D = np.linalg.norm(V[:, None] - P[None], axis=2); j = D.argmin(1); d = D[np.arange(len(V)), j]
            q = d / (r[j] + 0.006); b = q < near
            near[b] = q[b]; T[b] = (t0 + (t1 - t0) * j / 25)[b]
        return ramp(T, stops)


BLAZE = [(0, "#FFDC82"), (0.14, "#FFC04E"), (0.3, "#FF9434"), (0.54, "#F56A26"), (0.8, "#DF481E"), (1, "#C2361A")]


def streaks(fire, V, C, axis):
    """Paler and deeper streams that run with the tongues, so the fire has threads in it and not one flat tone."""
    best, S = np.full(len(V), 9e9), np.zeros(len(V))
    for i, (P, r, _, _) in enumerate(fire.tongues):
        D = np.linalg.norm(V[:, None] - P[None], axis=2); j = D.argmin(1); d = D[np.arange(len(V)), j]; q = d / (r[j] + 0.006); b = q < best
        T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); A = np.cross(T, np.array(axis, float)); A /= np.maximum(np.linalg.norm(A, axis=1, keepdims=True), 1e-6)
        s = ((V - P[j]) * A[j]).sum(1) / (r[j] + 0.004)
        best[b] = q[b]; S[b] = (np.cos(5.2 * (s + 0.12 * np.sin(j * 0.55 + i))) * smoothstep(0.02, 0.2, j / 25))[b]
    C = mix(C, "#FFD66E", smoothstep(0.35, 0.8, S) * 0.62)
    return mix(C, "#D9431C", smoothstep(-0.35, -0.85, S) * 0.5)


def add_mane(k):
    F = Fire()
    N = spline([(-0.034, -0.45, 1.06), (-0.022, -0.385, 1.085), (-0.008, -0.315, 1.045), (0, -0.255, 0.965), (0, -0.2, 0.87), (0, -0.13, 0.79), (0, -0.06, 0.755)], n=101)      # the crest
    # (where on the crest; which way it leaps; length; breadth; bow; how far it is flung to a side)
    for i, (q, d, L, r, b, s, c) in enumerate(((0.03, (0.05, 0.7, 1), 0.17, 0.036, 0.09, 0.1, 0.12), (0.1, (0.18, 1, 0.75), 0.27, 0.046, 0.1, -0.1, 0.22), (0.19, (0.3, 1, 0.42), 0.4, 0.054, -0.085, 0.1, 0.1), (0.27, (0.36, 1, 0.3), 0.5, 0.058, 0.08, 0.0, 0.2),
                                               (0.37, (0.42, 1, 0.12), 0.46, 0.058, -0.08, 0.08, 0.16), (0.46, (0.4, 1, 0.04), 0.5, 0.058, 0.085, -0.05, 0.12), (0.56, (0.36, 1, -0.04), 0.4, 0.054, -0.08, 0.06, 0.18), (0.67, (0.32, 1, -0.02), 0.37, 0.05, 0.085, 0.0, 0.1),
                                               (0.79, (0.26, 1, -0.02), 0.25, 0.042, -0.07, 0.05, 0.2), (0.92, (0.15, 1, 0.02), 0.17, 0.03, 0.07, 0.0, 0.12),
                                               (0.16, (-0.15, 1, 0.6), 0.27, 0.046, 0.09, 0.0, 0.2), (0.32, (-0.2, 1, 0.3), 0.38, 0.052, -0.08, 0.05, 0.12), (0.5, (-0.18, 1, 0.05), 0.35, 0.05, 0.08, 0.0, 0.16), (0.7, (-0.14, 1, 0.0), 0.26, 0.042, -0.07, 0.0, 0.14))):
        F.lick(N[int(q * 100)] - unit(*d) * r * 0.8, d, L, r, b, (0, -0.2, 1), curl=c, side=s)
    # and short ones licking at the neck on either side, and before the ears
    for s in (1, -1):
        for q, L, b, z in ((0.22, 0.24, -0.08, 0.3), (0.38, 0.29, 0.08, 0.02), (0.55, 0.28, -0.07, -0.08), (0.73, 0.21, 0.07, -0.1)) if s > 0 else ((0.28, 0.27, 0.08, 0.2), (0.47, 0.3, -0.08, -0.05), (0.65, 0.24, 0.07, -0.08), (0.82, 0.16, -0.06, -0.06)):
            F.lick(N[int(q * 100)] + (0.024 * s, 0.012, -0.012), (0.3 * s, 1, z), L, 0.041, b, (0.3 * s, -0.2, 1), curl=0.16, t0=0.08)
    V, Fc = F.shape(k, (1, 0, 0), 0.66)
    m.tint(k, "mane", (V, Fc), streaks(F, V, F.colours(V, BLAZE), (1, 0, 0)), "head", glow="#FF8A2A", surface="hair")


def add_tail(k):
    B, Z = unit(0.6, 0.8, 0), np.array([0, 0, 1.0]); N = np.cross(B, Z); O = np.array([0, 0.32, 0])
    S = spline([(b, z, 0) for b, z in ((-0.03, 0.7), (0.045, 0.775), (0.13, 0.8), (0.215, 0.745), (0.25, 0.64), (0.235, 0.53), (0.21, 0.43), (0.235, 0.335), (0.31, 0.29))], n=61)[:, :2]
    T = np.gradient(S, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); M = np.stack([T[:, 1], -T[:, 0]], 1)
    W = np.interp(np.linspace(0, 1, 61), [0, 0.12, 0.38, 0.62, 0.85, 1], [0.012, 0.05, 0.092, 0.075, 0.05, 0.03])
    F = Fire(); at = lambda p, o=0.0: O + B * p[0] + Z * p[1] + N * o
    #  (across the stream, toward a camera, from, to, how far its point leaves the stream, breadth)
    for i, (o, l, a, e, out_, r) in enumerate(((0.8, 0.0, 0, 9, 0.12, 0.034), (0.85, 0.02, 1, 16, 0.135, 0.04), (0.9, -0.015, 3, 23, 0.12, 0.042), (0.7, 0.022, 2, 31, 0.13, 0.046), (0.9, 0.0, 9, 38, 0.105, 0.04), (0.6, -0.02, 14, 46, 0.1, 0.038), (0.1, -0.03, 0, 44, 0.03, 0.05), (0.0, 0.03, 0, 50, 0.05, 0.05),
                                               (0.35, 0.0, 3, 55, 0.08, 0.046), (-0.3, 0.0, 0, 59, 0.06, 0.042), (-0.75, 0.018, 3, 24, -0.075, 0.036), (-0.8, -0.018, 6, 35, -0.08, 0.036), (-0.6, 0.0, 10, 47, -0.07, 0.036))):
        J = np.linspace(a, e, 7).astype(int); g = np.sign(out_)
        P = [S[j] + M[j] * W[j] * o * min(1, 0.25 + n / 3) + M[j] * 0.008 * math.sin(n * 1.9 + i) for n, j in enumerate(J)]
        d = T[e] + M[e] * 0.62 * g; d = d / np.linalg.norm(d); q = P[-1]; u = np.array([-d[1], d[0]]); u = u if u @ M[e] * g > 0 else -u
        P += [q + d * abs(out_) * 0.6 + u * 0.002, q + d * abs(out_) * 1.1 + u * abs(out_) * 0.42]
        F.tongue([at(p, l * min(n / 2, 1)) for n, p in enumerate(P)], [r * h for h in (0.45, 0.85, 1, 1.02, 0.95, 0.8, 0.6, 0.32, 0.04)])
    V, Fc = F.shape(k, N, 0.62)
    C = F.colours(V, [(0, "#FFD67A"), (0.16, "#FFB94C"), (0.34, "#FF9034"), (0.6, "#F46726"), (0.84, "#DD471E"), (1, "#C2361A")])
    m.tint(k, "tail", (V, Fc), streaks(F, V, C, N), "tail", glow="#FF8A2A", surface="hair")


# ---- the wings, folded -------------------------------------------------------------------------------------------------------------
ROOT = np.array([0.178, -0.125, 0.7])
AX, OUT = unit(0.135, 0.86, -0.48), unit(0.9, -0.05, 0.38)                       # where the quills run, and what the wing's face looks at
UP = np.cross(OUT, AX); UP = UP / np.linalg.norm(UP); UP = UP if UP[2] > 0 else -UP
OUT = np.cross(AX, UP); OUT = OUT if OUT[0] > 0 else -OUT


def on(p, q, off=0.0):
    """A place on the folded wing: p back along the quills, q toward its upper edge, bowed round the horse's side."""
    return ROOT + AX * p + UP * q + OUT * (off + 0.02 * smoothstep(-0.02, 0.2, p) - 1.35 * q * q - 0.35 * np.maximum(-0.02 - p, 0))


POINT = ((0, 0.5, 0.5), (0.1, 0.8, 0.8), (0.3, 1, 1), (0.62, 1, 0.98), (0.78, 0.86, 0.82), (0.9, 0.5, 0.46), (0.97, 0.18, 0.16), (1, 0.02, 0.02))
SCALE = ((0, 0.6, 0.6), (0.2, 0.92, 0.92), (0.5, 1, 1), (0.72, 0.92, 0.92), (0.88, 0.62, 0.62), (0.97, 0.26, 0.26), (1, 0.03, 0.03))


def feather(k, name, p, q, ang, L, w, off, shape, base, lit, heart, lift=0.0, thick=0.014, bow=0.0, tilt=-9):
    """One feather: from (p, q) on the wing, ang degrees up from the quills' line. lit and heart: where along its edges and
    along its shaft the fire begins."""
    a = math.radians(ang); d, u = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    t = np.unique(np.concatenate([[s[0] for s in shape], [lit - 0.004, lit + 0.03, heart - 0.004, heart + 0.03]])); t = t[(t >= 0) & (t <= 1)]
    P = [on(*(np.array([p, q]) + d * L * f + u * L * bow * (f - f * f)), off + lift * f) for f in t]
    l, r = (np.interp(t, [s[0] for s in shape], [s[j] for s in shape]) * w / 2 for j in (1, 2))
    shp, f, g, side = vane(P, l, r, OUT, thick, tilt)
    C = ramp(f, [(0, base[1]), (0.5, base[0]), (1, base[0])]) * (1 + 0.16 * (g > 0.5) - 0.1 * (g < -0.5))[:, None]
    fire = ramp(np.clip((f - lit) / max(1 - lit, 1e-3), 0, 1), [(0, "#E2602A"), (0.35, FIRE1), (0.75, "#FFA840"), (1, FIRE2)])
    C = np.where(((np.abs(g) > 0.5) & (f > lit) | (f > heart))[:, None], fire, C)
    m.tint(k, name, shp, C, "wing{s}", mirror=True, surface="hair")


def add_wings(k):
    n = 0
    # the long quills, the third the longest, each stepped under the one above it
    for i, (p, q, a, L, w) in enumerate(((0.03, 0.095, 1.5, 0.56, 0.085), (0.035, 0.07, -1.0, 0.66, 0.088), (0.035, 0.04, -3.0, 0.72, 0.09), (0.03, 0.01, -5.5, 0.69, 0.09), (0.02, -0.02, -8.5, 0.63, 0.09), (0.01, -0.045, -12.0, 0.555, 0.09), (0.0, -0.065, -16.0, 0.475, 0.088), (-0.01, -0.08, -21.0, 0.395, 0.085))):
        feather(k, f"feather{n}", p, q, a, L, w, 0.004 - 0.0035 * i, POINT, (QUILL, QUILL2)[:: 1 if i % 2 else -1], 0.5 + 0.03 * (i % 3), 0.84, bow=0.03); n += 1
    # the shorter ones over them, fire at every edge
    for i, (p, q, a, L, w) in enumerate(((0.0, 0.1, 2.5, 0.335, 0.078), (0.0, 0.072, 0.0, 0.365, 0.08), (0.0, 0.042, -3.0, 0.375, 0.08), (-0.005, 0.01, -6.5, 0.365, 0.08), (-0.01, -0.022, -11.0, 0.335, 0.08), (-0.02, -0.05, -17.0, 0.295, 0.078), (-0.03, -0.072, -25.0, 0.245, 0.075))):
        feather(k, f"feather{n}", p, q, a, L, w, 0.028 - 0.002 * i, POINT, ("#7A502E", "#65412A") if i % 2 else ("#6C4629", "#573725"), 0.6, 0.8, lift=0.006); n += 1
    # the shoulder: a round mass, scaled with coverts
    V, F = ell((0, 0, 0), (1, 1, 1), sub=3)
    P = np.array([on(0.045 + 0.115 * v[0], 0.012 + 0.112 * v[1], 0.012 + 0.036 * v[2]) for v in V]); hot = V @ unit(-0.7, 0.5, 0.5)
    m.tint(k, "wingbase", outward((P, F)), ramp(hot, [(-0.6, "#6E4628"), (0.2, "#96653A"), (0.9, SHEEN)]), "wing{s}", mirror=True)
    # its fore edge, a round arm from the withers over the wrist and down
    P = [on(*p) for p in ((0.17, 0.125, 0.0), (0.08, 0.128, 0.012), (-0.01, 0.112, 0.022), (-0.058, 0.066, 0.026), (-0.068, 0.012, 0.026), (-0.05, -0.04, 0.022), (-0.012, -0.08, 0.014), (0.03, -0.1, 0.004))]
    shp, t, a = m.tress(P, [0.008, 0.021, 0.03, 0.033, 0.032, 0.028, 0.021, 0.006], None, 1.0, seg=16, per=6)
    m.tint(k, "wingbasearm", shp, ramp(t, [(0, "#8A5C34"), (0.35, SHEEN), (0.6, "#A97440"), (1, "#7A4E2C")]), "wing{s}", mirror=True)
    c = 0
    for r, (p0, cnt, L, w, off) in enumerate(((0.105, 7, 0.125, 0.052, 0.043), (0.06, 6, 0.115, 0.052, 0.05), (0.02, 6, 0.1, 0.047, 0.052), (-0.012, 4, 0.085, 0.045, 0.05))):
        for i in range(cnt):
            v = -1 + 2 * (i + 0.5 * (r % 2)) / (cnt - 0.5); q = 0.006 + (0.094, 0.086, 0.076, 0.06)[r] * v
            feather(k, f"covert{c}", p0 - 0.045 * v * v, q, 10 * v - 4, L, w, off - 0.026 * v * v, SCALE, (COVERT, "#74492A") if (i + r) % 2 else ("#BC8248", "#8E5C33"), 0.84 if r == 0 else 2, 0.9 if r == 0 else 2, thick=0.012, tilt=-5); c += 1


# ==== the horse ======================================================================================================================
ROWS = ((-0.355, 0.605, 0.07, 0.1, 0.11), (-0.315, 0.6, 0.106, 0.15, 0.145), (-0.225, 0.59, 0.128, 0.18, 0.165), (-0.11, 0.585, 0.136, 0.178, 0.175), (0.03, 0.575, 0.14, 0.158, 0.165),
        (0.15, 0.585, 0.136, 0.14, 0.168), (0.25, 0.6, 0.134, 0.135, 0.165), (0.325, 0.61, 0.114, 0.132, 0.144), (0.363, 0.615, 0.086, 0.104, 0.108))
SX = 0.088
HEAD = m.Head((-0.02, -0.372, 1.03), 45, 24, 1.03)
EYE, NRM, HALF = m.EYE, m.NRM, (0.042, 0.033)


def add_body(k):
    m.trunk(k, ROWS)
    k.add("withers", ell((0, -0.13, 0.715), (0.06, 0.13, 0.05)), BRONZE, "body")
    k.add("croup", ell((0, 0.275, 0.615), (0.118, 0.105, 0.142)), BRONZE, "body")
    fore, hind = m.grown(m.FORE, 1.2, 1.14), m.grown(m.HIND, 1.18, 1.12)
    for s, b in ((1, "R"), (-1, "L")):
        k.add(f"blade{b}", ell((s * 0.086, -0.2, 0.595), (0.056, 0.092, 0.17), rot=(-18, s * 5, 0)), BRONZE, f"leg{b}")
        k.add(f"breast{b}", ell((s * 0.056, -0.32, 0.55), (0.066, 0.066, 0.095)), RED, "body")
        k.add(f"haunch{b}", ell((s * 0.08, 0.235, 0.59), (0.068, 0.13, 0.15), rot=(16, s * 4, 0)), BRONZE, f"hind{b}")
    for s, b, fy, hy in ((1, "R", -0.2, 0.2), (-1, "L", -0.285, 0.315)):
        m.shank(k, f"fore{b}", s, (-0.205, 0.5), (fy, 0.0), 0.24, 0.18, -1, SX * 0.96, SX * 1.05, fore, f"leg{b}", RED)
        m.shank(k, f"hind{b}", s, (0.205, 0.5), (hy, 0.0), 0.232, 0.212, 1, SX * 0.96, SX * 1.08, hind, f"hind{b}", RED)
        for nm, bone, x, y in ((f"hoof{b}", f"leg{b}", s * SX * 1.05, fy), (f"hhoof{b}", f"hind{b}", s * SX * 1.08, hy)):
            m.hoof(k, nm, (x, y, 0), 0.047, 0.058, HOOF, bone)
            V, F = lathe((0, 0, 0), (0, 0, 1), [(0, 0), (0.0505, 0), (0.0505, 0.0075), (0.046, 0.0105), (0, 0.0105)], seg=30)          # coals under its rim
            k.add(nm + "rim", (V * (1, 1.1, 1) + (x, y - 0.012, 0), F), RIM, bone, fuse=False, glow=RIM)
            for i, a in enumerate((-145, -100, 100, 145, 180)):                                                              # a fringe over the hoof
                q = math.radians(a); o = np.array([math.sin(q), -math.cos(q), 0]); p = np.array([x, y + 0.012, 0.088])
                k.add(f"{nm}tuft{i}", m.tress([p + o * 0.022, p + o * 0.036 - (0, 0, 0.012), p + o * 0.047 - (0, 0, 0.034), p + o * 0.055 - (0, 0, 0.05)], [0.012, 0.016, 0.0115, 0.002], o, 0.45, seg=8, per=3)[0], "#7A3E28", bone, fuse=False)


def skin(P, C):
    x, y, z = P.T
    C = np.tile(srgb(BRONZE), (len(P), 1))
    C = mix(C, SHEEN, smoothstep(0.68, 0.76, z) * smoothstep(-0.05, 0.12, y) * 0.8)
    C = mix(C, RED, smoothstep(0.62, 0.5, z - 0.1 * np.abs(x)))
    C = mix(C, RED, smoothstep(-0.27, -0.33, y + 0.35 * (z - 0.6) + 0.35 * np.abs(x)) * smoothstep(0.92, 0.84, z) * 0.95)                      # breast and throat
    C = mix(C, REDD, smoothstep(0.5, 0.42, z) * 0.75); C = mix(C, LEG, smoothstep(0.32, 0.16, z))
    C = mix(C, "#83472C", smoothstep(0.105, 0.075, z))
    q = (P - HEAD.o) @ HEAD.M / HEAD.s
    f = smoothstep(0.02, -0.03, q[:, 1]) * smoothstep(-0.13, -0.1, q[:, 2]) * (np.abs(q[:, 0]) < 0.12) * (z > 0.7)
    C = mix(C, BRONZE, f); C = mix(C, SHEEN, f * smoothstep(0.022, 0.045, q[:, 2]) * smoothstep(-0.25, -0.16, q[:, 1]) * 0.75)
    C = mix(C, "#8A5230", f * smoothstep(-0.03, -0.075, q[:, 2]) * 0.8)
    return mix(C, MUZZLE, f * smoothstep(-0.195, -0.255, q[:, 1]))


def nazdravan(src, out):
    k = Kit(src, coat="fur")
    H = HEAD
    add_body(k)
    k.add("neck", m.loft([((0, -0.165, 0.635), 0.112, 0.185, 0.115), ((0, -0.265, 0.785), 0.086, 0.13, 0.095), ((-0.006, -0.335, 0.925), 0.069, 0.092, 0.076), ((-0.018, -0.37, 1.015), 0.057, 0.066, 0.05)], (0, 1, 0.45)), BRONZE, "head")
    m.horse_head(k, H, BRONZE)
    m.nose_and_mouth(k, H, "#26140F")
    for s in (1, -1):
        k.decal(H.at(s * 0.0475, -0.302, 0.013), H.way(0.8 * s, -0.6, 0.15), (0.0058, 0.0075), NOSTRIL, up=H.way(0, 0.25, 1), eps=0.0045, rings=4, segs=24)
    tree = m.tree_of(k._fuse(0.0085, 4))
    # the coals within: streaks that show through the breast, the shoulder and the belly, and by the mouth
    #  on the breast (x, z), on the flanks (y, degrees round from the ridge), and how broad
    for i, (at_front, L, w) in enumerate(((1, [(0.024, 0.72), (0.036, 0.685), (0.028, 0.645), (0.038, 0.61)], 0.0062), (1, [(0.07, 0.655), (0.06, 0.62), (0.074, 0.585), (0.066, 0.55)], 0.0072), (1, [(0.026, 0.56), (0.036, 0.53), (0.029, 0.495)], 0.0062),
                                          (1, [(0.07, 0.515), (0.079, 0.488), (0.071, 0.46)], 0.0055), (0, [(-0.215, 84), (-0.235, 95), (-0.218, 106), (-0.238, 118)], 0.0085), (0, [(-0.165, 98), (-0.182, 110), (-0.17, 122)], 0.0075), (0, [(-0.12, 122), (-0.085, 128), (-0.05, 124)], 0.0075),
                                          (0, [(0.02, 124), (0.06, 129), (0.1, 125)], 0.0075))):
        for s in (1, -1):
            if s < 0 and i in (2, 5):
                continue
            Q = [(s * a + 0.012 * (s < 0), b + 0.018 * (s < 0)) if at_front else (a, s * b) for a, b in L]; e = [w * g for g in ((0.1, 1, 0.75, 0.05) if len(L) == 4 else (0.1, 1, 0.05))]
            for nm, g, c, th in (("coal", 1, EMBER, 0.009), ("coalheart", 0.42, CORE, 0.013)):
                m.bolt(k, tree, f"{nm}{i}{s}", Q, [q * g for q in e], c, "body", thick=th, glow=c, cut=4, front=bool(at_front))
    m.horse_ear(k, H, (0.036, -0.004, 0.04), (0.014, 0.004, 0.118), 0.027, BRONZE, "#5A3222")
    m.brow(k, H, tree, EYE, NRM, ((-1.15, 0.42), (-0.4, 0.92), (0.4, 1.16), (1.1, 0.85)), HALF, (0.005, 0.012, 0.011, 0.002), "#6E4024")
    add_wings(k)
    add_mane(k)
    add_tail(k)
    m.build(k, skin=skin, voxel=0.009, smooth=4, band=0.01, wband=0.055)
    H.eyes(k, EYE, NRM, HALF, m.heavy_eye(white="#F3CD94", iris="#FF9A2E", irisd="#B4501A", pupil="#2A120A", lid="#2E1810", shadow="#B0713E"), srgb("#A5683A"), srgb("#2A150E"), outline=m.LID)
    k.export(out)


if __name__ == "__main__":
    nazdravan(*args())
