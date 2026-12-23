# Sonarwing sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/sonarwing.py -- <the export's Sonarwing.glb> <out.glb>
#
# Noivern grown (noivern.py), from our own drawing and its three views: a dragon of dusk purple armed in near black, upright
# now on heavy bent legs, with arms of its own beside its wings. Noivern's round ears have become two horns of sound, flaring
# like trumpets and ringed with green light inside and out; its white ruff a black mantle of fur over the breast; and its
# tail ends in a third, greater trumpet, swept round to +X with its mouth to the front, which is what is new about it. Great
# bat wings stand behind the shoulders, their dark skins marked with rings of light on both faces.
# The skeleton: body (0, 0, 0.326), wingR/wingL (+-0.078, 0.022, 0.393), tail (0, 0.067, 0.237), head (0, -0.022, 0.461),
# earR/earL (+-0.045, -0.045, 0.561), legR/legL (+-0.056, 0, 0.237). It hovers in the game, as its export does (0.083 off the
# ground). There are no arm bones: the arms are the body's. The wings' clips beat wide, so each wing follows its bone in part.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, boxy, srgb, inside, smoothstep, unit, spline, frames, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
cutout = sibling("totemsight").cutout
cast_on = sibling("pharaurum").cast_on
caster = sibling("cerberhound").caster
states = sibling("raitenko").states

PURPLE, PURPLELT, PURPLEDK = "#413354", "#54436A", "#2C223B"
DARK, DARKLT, DARKDK = "#2B2837", "#3D394C", "#1B1924"
SKIN, SKINLT = "#201C2B", "#33294A"
FUR, FURLT = "#282434", "#433C56"
GREEN, GREENLT, GREENDK = "#4CF27E", "#B6FFCB", "#1F9E50"
CLAW, FANG = "#1C1A24", "#DDD6CF"
VOXEL = 0.0066


def melt(shapes):
    """Several closed shapes as one, for light that is all one material."""
    V, F, o = [], [], 0
    for v, f in shapes:
        V.append(v); F += [[i + o for i in g] for g in f]; o += len(v)
    return np.vstack(V), F


# ==== a trumpet ===================================================================================================================
class Horn:
    """A trumpet along a curve: narrow at its root, flaring to a mouth of radius R with a rolled lip, hollow a way down."""

    def __init__(self, pts, r0, R, n=40, flare=2.6):
        self.L = spline(pts, n=n); self.T, self.A, self.B = frames(self.L); self.n = n; t = np.linspace(0, 1, n)
        self.r = r0 + (R - r0) * (0.16 * t + 0.84 * t ** flare); self.R = R

    def at(self, t, a, out=0.0, inner=False):
        """A place t along it (0 the root, 1 the mouth), a round it, on its outside or on the inner wall."""
        t, a = np.broadcast_arrays(np.asarray(t, float), np.asarray(a, float)); x = np.clip(t, 0, 1) * (self.n - 1); f = lambda M: np.stack([np.interp(x, np.arange(self.n), M[:, c]) for c in range(3)], -1)
        L, T, A, B = f(self.L), f(self.T), f(self.A), f(self.B); r = np.interp(x, np.arange(self.n), self.r) - (0.1 * self.R if inner else 0) + (-out if inner else out)
        return L + (A * np.cos(a)[..., None] + B * np.sin(a)[..., None]) * r[..., None]

    def shell(self, seg=36, deep=0.5):
        """The bell itself: out along its outside, over the lip, down the inside to a floor."""
        a = np.linspace(0, 2 * math.pi, seg, endpoint=False); rows, C = [], []
        for t in np.linspace(0, 1, 20):
            rows.append(self.at(t, a)); C.append(ramp(np.sin(a * 2 + 1) * 0.35 + 0.15, [(-0.5, PURPLEDK), (0.0, PURPLE), (0.5, PURPLELT)]))
        e = self.T[-1] * self.R
        for out, up in ((0.045, 0.05), (0.03, 0.12), (-0.05, 0.12), (-0.1, 0.04)):
            rows.append(self.at(1.0, a, out * self.R) + e * up); C.append(np.tile(srgb(PURPLELT), (seg, 1)))
        for t in np.linspace(0.985, deep, 11):
            rows.append(self.at(t, a, inner=True)); C.append(np.tile(srgb("#2A2338") * (t - deep) / (1 - deep) + srgb("#0E0C14") * (1 - t) / (1 - deep), (seg, 1)))
        m = len(rows); V = np.vstack(rows + [self.at(0.0, a).mean(0)[None], rows[-1].mean(0)[None]])
        F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(m - 1) for j in range(seg)]
        F += [[m * seg, (j + 1) % seg, j] for j in range(seg)] + [[m * seg + 1, (m - 1) * seg + j, (m - 1) * seg + (j + 1) % seg] for j in range(seg)]
        return outward((V, F)), np.vstack(C + [srgb(PURPLE)[None], srgb("#0E0C14")[None]])

    def ring(self, t, w, inner, a0=0.0, a1=360.0, seg=36, lift=0.0035):
        """A band of light round it, or an arc of one."""
        full = a1 - a0 >= 359.9; a = np.radians(np.linspace(a0, a1, seg, endpoint=not full)); g = np.ones(seg) if full else np.sin(np.linspace(0.12, math.pi - 0.12, seg)) ** 0.5
        q = [self.at(t - w * g, a, 0.0005, inner), self.at(t - w * g * 0.7, a, lift, inner), self.at(t + w * g * 0.7, a, lift, inner), self.at(t + w * g, a, 0.0005, inner), self.at(t, a, -0.004, inner)]
        V = np.vstack(q); m = len(q); last = seg if full else seg - 1
        F = [[i * seg + j, i * seg + (j + 1) % seg, ((i + 1) % m) * seg + (j + 1) % seg, ((i + 1) % m) * seg + j] for i in range(m) for j in range(last)]
        if not full:
            F += [[i * seg for i in range(m)], [i * seg + seg - 1 for i in range(m)][::-1]]
        return outward((V, F))


EAR = {s: Horn([(0.03 * s, -0.018, 0.63), (0.045 * s, -0.008, 0.672), (0.068 * s, -0.02, 0.708), (0.094 * s, -0.062, 0.722)], 0.0215, 0.056) for s in (1, -1)}
TAIL = [(0.0, 0.05, 0.262), (0.02, 0.13, 0.196), (0.075, 0.215, 0.156), (0.155, 0.255, 0.158), (0.215, 0.236, 0.198)]
BELL = Horn([(0.2, 0.243, 0.186), (0.228, 0.224, 0.214), (0.252, 0.19, 0.246), (0.274, 0.132, 0.272)], 0.031, 0.084)


def add_horns(b):
    for s, bone in ((1, "earR"), (-1, "earL")):
        h = EAR[s]; S, C = h.shell(); b.add(f"horn{s}", S, None, bone, tint=C, fuse=False)
        b.add(f"hornlight{s}", melt([h.ring(t, w, True) for t, w in ((0.945, 0.0105), (0.83, 0.0125), (0.67, 0.017))] + [h.ring(t, 0.013, False) for t in (0.9, 0.8, 0.7, 0.6, 0.5)]), GREEN, bone, fuse=False, glow=GREEN)
    S, C = BELL.shell(seg=44); b.add("bell", S, None, "tail", tint=C, fuse=False)
    e = ell(BELL.at(0.62, np.linspace(0, 6.28, 12), inner=True).mean(0), (0.024, 0.024, 0.024), sub=2)
    b.add("belllight", melt([BELL.ring(t, w, True, seg=44) for t, w in ((0.945, 0.0085), (0.835, 0.0105), (0.69, 0.014))] + [outward(e)] + [BELL.ring(t, 0.012, False, seg=40) for t in (0.86, 0.72)]), GREEN, "tail", fuse=False, glow=GREEN)


def add_tail(b):
    """The tail: purple above and plated dark beneath, a crest of short spines along it."""
    n, seg = 34, 20; L = spline(TAIL, n=n); t = np.linspace(0, 1, n); R = np.interp(t, [0, 0.25, 0.6, 1], [0.062, 0.05, 0.037, 0.031]); T, A, B = frames(L, face=(0, 0, 1.0)); an = np.linspace(0, 2 * math.pi, seg, endpoint=False); V, C = [], []
    for i in range(n):
        u = np.sin(an) * np.sign(B[i][2]); step = (t[i] * 13) % 1.0; under = u < -0.3; r = R[i] * (1 + under * 0.05 * (step - 0.3))
        V.append(L[i] + (np.outer(np.cos(an), A[i]) + np.outer(np.sin(an), B[i])) * r[:, None]); c = ramp(u, [(-0.32, PURPLEDK), (0.2, PURPLE), (1, PURPLELT)]); c[under] = srgb(DARKLT if step > 0.3 else DARKDK); C.append(c)
    V = np.vstack(V + [L[:1], L[-1:]]); F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(n - 1) for j in range(seg)]
    F += [[n * seg, (j + 1) % seg, j] for j in range(seg)] + [[n * seg + 1, (n - 1) * seg + j, (n - 1) * seg + (j + 1) % seg] for j in range(seg)]
    b.add("tail", outward((V, F)), None, "tail", tint=np.vstack(C + [srgb(PURPLE)[None]] * 2), fuse=False)
    for i in range(8):
        j = int(2 + i * 3.6); up = B[j] * np.sign(B[j][2]); jag(b, f"tailspine{i}", L[j] + up * R[j] * 0.8, T[j] * 0.95 + up * 0.55, 0.05 - 0.002 * i, 0.017, up, "tail")


def jag(b, name, p, d, L, w, face, bone, flat=0.34, tones=(FUR, FURLT), mirror=False, bend=0.0):
    """A lock of the black fur: broad and flat, combed to a point, a paler ridge down its back."""
    p, d, f = np.array(p, float), unit(*d), np.array(face, float); f = unit(*(f - d * (f @ d))); s = np.cross(d, f); V = []
    for t, g in ((-0.12, 0.7), (0.22, 1.0), (0.6, 0.66)):
        c = p + d * L * t - f * bend * L * t * t; V += [c - s * w * g, c + f * w * g * flat, c + s * w * g, c - f * w * g * flat]
    V.append(p + d * L - f * bend * L); V = np.array(V); F = [[3, 2, 1, 0]] + [[i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j] for i in range(2) for j in range(4)] + [[8 + j, 8 + (j + 1) % 4, 12] for j in range(4)]
    k = np.array([0.1, 0.85, 0.1, 0.0] * 3 + [0.55])
    b.add(name, outward((V, F)), None, bone, tint=ramp(k, [(0, tones[0]), (1, tones[1])]), fuse=False, mirror=mirror, surface="fur")


# ==== the body ====================================================================================================================
SHOULDER, ELBOW, WRIST = np.array([0.112, -0.004, 0.442]), np.array([0.158, 0.016, 0.348]), np.array([0.166, -0.052, 0.274])


def add_body(b):
    b.add("chest", ell((0, -0.012, 0.42), (0.098, 0.074, 0.082), rot=(-10, 0, 0)), PURPLE, "body")
    b.add("pecs", ell((0.045, -0.052, 0.432), (0.056, 0.042, 0.048), rot=(0, 0, 14)), PURPLE, "body", mirror=True)
    b.add("waist", ell((0, -0.002, 0.33), (0.069, 0.056, 0.075)), PURPLE, "body")
    b.add("hips", ell((0, 0.01, 0.262), (0.082, 0.064, 0.056)), PURPLE, "body")
    b.add("neck", tube([(0, 0.006, 0.47), (0, -0.002, 0.53), (0, -0.022, 0.592)], [0.058, 0.046, 0.044]), PURPLE, "head")
    # the legs: great thighs, bent knees, long feet
    b.add("thigh", tube([(0.06, 0.008, 0.272), (0.086, -0.034, 0.226), (0.094, -0.05, 0.196)], [0.064, 0.058, 0.044]), PURPLE, "leg{s}", mirror=True)
    b.add("shin", tube([(0.094, -0.05, 0.196), (0.1, 0.0, 0.17), (0.103, 0.022, 0.155)], [0.042, 0.032, 0.026]), PURPLE, "leg{s}", mirror=True)
    b.add("foot", tube([(0.103, 0.024, 0.156), (0.107, -0.01, 0.147), (0.111, -0.034, 0.133)], [0.026, 0.028, 0.025]), PURPLE, "leg{s}", mirror=True)
    bare = b.skin(VOXEL, 3)                                    # the trunk alone, for the marks that lie on it: cast past an arm they would land on it
    # the arms, the body's own
    b.add("deltoid", ell(SHOULDER, (0.044, 0.05, 0.052)), PURPLE, "body", mirror=True)
    b.add("upperarm", tube([SHOULDER, SHOULDER * 0.45 + ELBOW * 0.55 + (0.008, 0, 0), ELBOW], [0.038, 0.036, 0.027]), PURPLE, "body", mirror=True)
    b.add("forearm", tube([ELBOW, ELBOW * 0.6 + WRIST * 0.4 + (0.006, 0, 0), WRIST], [0.028, 0.033, 0.021]), PURPLE, "body", mirror=True)
    b.add("palm", ell(WRIST + (0.0, -0.018, -0.014), (0.021, 0.028, 0.024)), PURPLE, "body", mirror=True)
    x, y, z = (lambda P: np.abs(P[:, 0])), (lambda P: P[:, 1]), (lambda P: P[:, 2])
    # the plated front from the throat to the fork, dark, its scutes drawn as dark lines that sag
    wide = lambda P: np.interp(z(P), [0.2, 0.25, 0.32, 0.38, 0.42, 0.47, 0.53, 0.59], [0.012, 0.03, 0.043, 0.05, 0.062, 0.045, 0.029, 0.024])
    front = lambda P: inside(x(P) - wide(P), 0.0045) * (y(P) < 0.0)
    b.paint(front, DARK, on=["chest", "pecs", "waist", "hips", "neck"])
    sag = lambda P: (z(P) + 0.4 * x(P)) / 0.034
    b.paint(lambda P: front(P) * inside(np.abs(sag(P) - np.round(sag(P))) - 0.085, 0.07), DARKDK, on=["chest", "waist", "hips", "neck"])
    b.paint(lambda P: front(P) * inside(np.abs(sag(P) - np.round(sag(P)) - 0.2) - 0.05, 0.1) * 0.7, DARKLT, on=["chest", "waist", "hips", "neck"])
    b.paint(lambda P: inside(P[:, 2] - 0.137, 0.012) * 0.5, PURPLEDK, on=["foot"])
    return bare


# ==== the head ====================================================================================================================
HC = np.array([0.0, -0.055, 0.618])


def add_head(b):
    b.add("skull", ell(HC, (0.054, 0.062, 0.047)), PURPLE, "head")
    b.add("muzzle", tube([HC + (0, -0.035, -0.006), HC + (0, -0.08, -0.015), HC + (0, -0.112, -0.021)], [0.041, 0.031, 0.0245]), PURPLE, "head")
    b.add("nose", ell(HC + (0, -0.123, -0.013), (0.0265, 0.02, 0.0185), deform=boxy(3)), PURPLE, "head")
    b.add("nares", ell(HC + (0.016, -0.124, 0.004), (0.0125, 0.017, 0.0105)), PURPLELT, "head", mirror=True)
    b.add("jaw", tube([HC + (0, -0.01, -0.038), HC + (0, -0.06, -0.047), HC + (0, -0.11, -0.05)], [0.034, 0.029, 0.0235]), PURPLEDK, "head")
    b.add("jowl", ell(HC + (0.034, -0.02, -0.028), (0.023, 0.032, 0.022)), PURPLE, "head", mirror=True)
    b.add("brow", tube([HC + (0.014, -0.082, 0.014), HC + (0.034, -0.062, 0.031), HC + (0.053, -0.03, 0.036)], [0.014, 0.0185, 0.014]), PURPLELT, "head", mirror=True)
    b.add("bridge", tube([HC + (0, -0.05, 0.034), HC + (0, -0.085, 0.012), HC + (0, -0.108, 0.002)], [0.02, 0.017, 0.013]), PURPLELT, "head")


def add_face(b, tree):
    for s in (1, -1):
        # a hard brow over each eye, falling to the bridge of the nose
        P = [HC + (0, -0.006, 0.0085) + np.array(p) * (s * 1.07, 1, 1) for p in ((0.008, -0.108, 0.006), (0.01, -0.094, 0.024), (0.03, -0.074, 0.04), (0.058, -0.034, 0.054), (0.068, -0.016, 0.052), (0.06, -0.036, 0.036), (0.041, -0.07, 0.0215), (0.02, -0.096, 0.006), (0.03, -0.04, 0.05))]
        V, F = hull(P, merge=4); b.add(f"browplate{s}", (V, F), None, "head", tint=ramp((V[:, 2] - HC[2]) / 0.05, [(0.1, PURPLEDK), (0.6, PURPLE), (1, PURPLELT)]), fuse=False)
    side = lambda s: cast_on(tree, unit(s, -0.18, -0.05), o=(0.04 * s, HC[1], HC[2]))
    for s in (1, -1):
        # the mouth: a long line that curls at the cheek; u runs to the viewer's right, forward for the +X side is -u... so its sign goes by s
        at = side(s); P = spline([(-s * (0.112), -0.029, 0), (-s * 0.085, -0.034, 0), (-s * 0.06, -0.029, 0), (-s * 0.038, -0.033, 0), (-s * 0.016, -0.03, 0), (s * 0.004, -0.034, 0)], n=17)[:, :2]
        T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1); w = 0.0036 * np.sin(np.linspace(0.35, math.pi - 0.2, 17))[:, None] ** 0.6
        b.add(f"mouth{s}", cutout(at, np.vstack([P + N * w, (P - N * w)[::-1]]), 0.0024, 0.006, 0.008), DARKDK, "head", fuse=False)
        for i, (u, L, r) in enumerate(((0.096, 0.024, 0.0066), (0.072, 0.017, 0.0055), (0.05, 0.014, 0.005))):
            p = at([-s * u], [-0.027], [0.0015])[0]; b.add(f"fang{s}{i}", hull([p + (0, r, 0.003), p - (0, r, -0.003), p + (s * r * 0.8, 0, 0.002), p - (s * r * 0.8, 0, -0.002), p + (0.002 * s, -0.002, -L)], merge=1), FANG, "head", fuse=False, surface="shell")
        b.add(f"nostril{s}", cutout(cast_on(tree, unit(0.62 * s, -0.75, 0.2), o=HC + (0.017 * s, -0.132, 0.002)), [(-0.0062, -0.0022), (0.0, -0.0045), (0.0062, 0.0015), (0.003, 0.0042), (-0.0045, 0.0025)], 0.0022, 0.005, 0.006), DARKDK, "head", fuse=False)
        # a tall ear behind the cheek, a short horn before the trumpet, spurs at the jaw
        for nm, p, d, L, w, tn in (("ear", (0.05, -0.012, 0.018), (0.85, 0.62, 0.5), 0.085, 0.0205, (PURPLEDK, PURPLELT)), ("crownhorn", (0.026, -0.034, 0.036), (0.24, 0.1, 1), 0.05, 0.0165, (PURPLE, PURPLELT)), ("spur", (0.05, 0.0, -0.014), (0.85, 0.75, 0.05), 0.062, 0.016, (PURPLEDK, PURPLELT)), ("spur2", (0.045, -0.006, -0.036), (0.75, 0.75, -0.3), 0.052, 0.0145, (PURPLEDK, PURPLELT)), ("chinspur", (0.018, -0.1, -0.066), (0.15, 0.25, -1), 0.024, 0.009, (PURPLEDK, PURPLELT)), ("browspike", (0.045, -0.04, 0.042), (0.6, 0.35, 0.8), 0.036, 0.0125, (PURPLE, PURPLELT))):
            q = HC + np.array(p) * (s, 1, 1); jag(b, f"{nm}{s}", q, (d[0] * s, d[1], d[2]), L, w, (0.5 * s, -0.8, 0.35), "head", flat=0.5, tones=tn, bend=-0.08)
    # the mane: down the crown and the back of the neck to the shoulders
    for i, (y, z, d, L, w) in enumerate(((-0.055, 0.666, (0, 0.2, 1), 0.055, 0.0165), (-0.03, 0.668, (0, 0.6, 1), 0.065, 0.02), (-0.002, 0.66, (0, 1, 0.75), 0.066, 0.023), (0.012, 0.636, (0, 1, 0.42), 0.068, 0.025), (0.021, 0.606, (0, 1, 0.15), 0.068, 0.026), (0.03, 0.574, (0, 1, -0.05), 0.068, 0.027), (0.038, 0.54, (0, 1, -0.2), 0.066, 0.028), (0.046, 0.504, (0, 1, -0.4), 0.064, 0.028))):
        jag(b, f"mane{i}", (0, y, z), d, L, w, (0, -d[2], d[1]), "head" if i < 6 else "body", flat=0.6, bend=0.12)
        if i > 1:
            for s in (1, -1):
                jag(b, f"maneside{i}{s}", (0.021 * s, y - 0.008, z - 0.012), (d[0] + 0.5 * s, d[1], d[2] - 0.12), L * 0.78, w * 0.82, (0.7 * s, 0.1, 0.7), "head" if i < 6 else "body", flat=0.5, bend=0.1)


EYE = {s: (HC + np.array([0.036 * s, -0.056, 0.007]), unit(0.7 * s, -0.7, 0.08)) for s in (1, -1)}


def lay(b, tree, state):
    for s in (1, -1):
        p, n = EYE[s]; at = cast_on(tree, n, o=p); put = lambda name, O, c, lift, g=None: b.add(f"{name}{s}", cutout(at, [(u * s, v) for u, v in O], lift, 0.004, 0.0052), c, "head", fuse=False, glow=g)
        shown = state in ("Open", "Fierce"); O = [(-0.0235, -0.0085), (-0.011, -0.0125), (0.007, -0.011), (0.0205, 0.001), (0.0245, 0.013), (0.012, 0.0125), (-0.006, 0.004)]
        if state == "Fierce":
            O = [(u, min(v, 0.0015 + 0.42 * u)) for u, v in O]
        if shown:
            put("rim", [(u * 1.27 + 0.001, v * 1.42) for u, v in O], "#14111C", 0.0026); put("eye", O, GREEN, 0.0052, GREEN)
            c = (0.003, -0.0015) if state == "Open" else (0.004, -0.0045); put("spark", [(c[0] + 0.0056 * math.cos(a), c[1] + 0.0056 * math.sin(a) * (1 if state == "Open" else 0.7)) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)], "#EAFFF0", 0.0072, "#EAFFF0")
        else:
            put("lid", [(u * 1.22, v * 1.36) for u, v in O], PURPLEDK, 0.0026)
            L = {"Shut": [[(-0.023, -0.002), (0.0, -0.009), (0.024, 0.006)]], "Smile": [[(-0.023, -0.01), (0.001, 0.006), (0.024, 0.001)]], "Squeeze": [[(0.023, 0.014), (0.004, 0.002), (-0.021, -0.005)], [(0.023, -0.009), (0.004, -0.008), (-0.021, -0.008)]]}[state]
            for j, q in enumerate(L):
                P = spline([(*c, 0.0) for c in q], n=11)[:, :2]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1); w = 0.0036 * np.sin(np.linspace(0.3, math.pi - 0.3, 11))[:, None] ** 0.6
                put(f"line{j}", np.vstack([P + N * w, (P - N * w)[::-1]]), GREEN, 0.005, GREEN)


# ==== what the body wears =========================================================================================================
def claw(b, name, p, d, L, r, bone, hook=(0, 0, -1), mirror=True):
    p, d, h = np.array(p, float), unit(*d), np.array(hook, float); P = [p + d * L * t + h * L * 0.35 * t * t for t in (-0.15, 0.25, 0.6, 1.0)]
    V, F = tube(P, [r, r * 0.95, r * 0.62, 0.001], seg=8, per=3); b.add(name, outward((V, F)), None, bone, tint=ramp((V - p) @ d / L, [(0, CLAW), (0.5, "#2E2B3A"), (1, "#4A4659")]), fuse=False, mirror=mirror, surface="shell")


def add_wear(b, tree, bare):
    front = caster(bare, lambda u, v: (np.array([u, -0.4, v]), np.array([0, 1.0, 0])))
    # the green streaks of the breast and the flank
    marks = []
    for s in (1, -1):
        for Q, w in (([(0.052, 0.452), (0.073, 0.43), (0.069, 0.405), (0.04, 0.388)], 0.0062), ([(0.06, 0.387), (0.055, 0.364), (0.041, 0.343)], 0.005)):
            P = spline([(x * s, z, 0) for x, z in Q], n=15)[:, :2]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1); h = w * np.sin(np.linspace(0.05, math.pi - 0.05, 15))[:, None]
            marks.append(cutout(front, np.vstack([P + N * h, (P - N * h)[::-1]]), 0.0045, 0.008, 0.009))
        # and the bolts down the outer side of the forearms
        m = (ELBOW * 0.55 + WRIST * 0.45) * (s, 1, 1); d = unit(*((ELBOW - WRIST) * (s, 1, 1))); e = unit(0.86 * s, -0.5, 0.1); e = unit(*(e - d * (e @ d))); f = np.cross(d, e)
        def ray(u, v, m=m, d=d, e=e, f=f):                      # from close by, round the arm's own line, so that none misses it
            q = e * math.cos(u / 0.03) + f * math.sin(u / 0.03); return m + d * v + q * 0.055, -q
        at = caster(tree, ray)
        for Q in ([(-0.012, 0.034), (0.01, 0.02), (0.012, 0.012), (-0.004, 0.02), (-0.016, 0.026)], [(-0.016, 0.012), (0.008, -0.002), (0.013, -0.016), (-0.002, -0.004), (-0.018, 0.002)], [(-0.017, -0.01), (0.002, -0.02), (0.006, -0.032), (-0.006, -0.024), (-0.018, -0.02)]):
            marks.append(cutout(at, [(u * s, v) for u, v in Q], 0.0045, 0.008, 0.009))
    b.add("marks", melt(marks), GREEN, "body", fuse=False, glow=GREEN)
    # dark plates: shoulders and thighs, each with two lines of scale across it
    for s in (1, -1):
        for nm, o, n, O, bone in (("pauldron", SHOULDER * (s, 1, 1) + (0, 0, 0.004), (0.8 * s, -0.5, 0.35), [(-0.036, 0.02), (-0.012, 0.042), (0.022, 0.034), (0.036, 0.008), (0.022, -0.02), (0.006, -0.012), (-0.008, -0.034), (-0.03, -0.014)], "body"),
                                  ("cuisse", (0.092 * s, -0.04, 0.236), (0.7 * s, -0.72, 0.1), [(-0.022, 0.032), (0.016, 0.036), (0.034, 0.02), (0.03, -0.012), (0.004, -0.044), (-0.024, -0.02)], "leg" + ("R" if s > 0 else "L"))):
            at = cast_on(tree, unit(*n), o=o); b.add(f"{nm}{s}", cutout(at, [(u * s, v) for u, v in O], 0.0045, 0.01, 0.012), DARK, bone, fuse=False, surface="scales")
            for j, (v, w) in enumerate(((0.012, 0.024), (-0.008, 0.022)) if nm == "cuisse" else ((0.016, 0.022), (-0.002, 0.02))):
                Q = [(-w, v + 0.006), (0.004, v - 0.008), (w, v + 0.005), (w, v + 0.0085), (0.004, v - 0.004), (-w, v + 0.0095)]
                b.add(f"{nm}line{s}{j}", cutout(at, [(u * s, q) for u, q in Q], 0.0062, 0.005, 0.012), DARKLT, bone, fuse=False)
    # the mantle of fur: over both shoulders and meeting in a point on the breast
    rs = np.random.RandomState(3)
    for r, (z0, L, w, m) in enumerate(((0.496, 0.074, 0.026, 11), (0.512, 0.06, 0.023, 10))):
        for i in range(m):
            for s in (1, -1):
                a = (i + (0.5 if r else 0.0)) / (m - 1) * math.pi if r == 0 else (i + 0.5) / m * math.pi; d = np.array([math.sin(a) * s, -math.cos(a), 0.0])
                if i == 0 and r == 0 and s < 0 or i == m - 1 and r == 0 and s < 0:
                    continue
                drop = 0.052 * math.exp(-(a / 0.62) ** 2) - 0.016 * math.sin(a); c = np.array([0, 0.002, z0 - drop]); p = c + d * np.array([0.068, 0.06, 0]) * (0.97 if r else 1.04)
                lie = unit(*(d * (0.45 if a < 0.8 else 0.95) + (-0.25 * s * (a < 0.9) * (a > 0.01), 0, -0.95 if a < 0.9 else -0.6)))
                jag(b, f"mantle{r}{i}{s}", p, lie, L * rs.uniform(0.85, 1.15), w, d + (0, 0, 0.45), "body", flat=0.5, bend=0.1)
    b.add("collar", outward(ell((0, 0.002, 0.494), (0.075, 0.066, 0.03), sub=3)), FUR, "body", fuse=False, surface="fur")
    # fur at the elbows and the heels
    for i, (p, d, L, w, bone) in enumerate(((ELBOW + (0.012, 0.012, 0.012), (0.55, 0.75, 0.3), 0.05, 0.016, "body"), (ELBOW + (0.012, 0.016, -0.012), (0.55, 0.85, -0.1), 0.046, 0.015, "body"), (ELBOW * 0.5 + WRIST * 0.5 + (0.014, 0.022, 0.004), (0.5, 0.8, -0.2), 0.04, 0.013, "body"), ((0.106, 0.034, 0.172), (0.15, 0.95, 0.5), 0.04, 0.012, "leg{s}"), ((0.106, 0.04, 0.158), (0.1, 1, 0.1), 0.034, 0.011, "leg{s}"))):
        jag(b, f"tuft{i}", p, d, L, w, (0.8, -0.2, 0.5), bone, flat=0.5, mirror=True)
    # hands and feet
    for j, (dx, dy, dz) in enumerate(((-0.017, -0.012, -0.002), (-0.004, -0.02, -0.006), (0.011, -0.018, -0.006))):
        o = WRIST + (dx, -0.026 + dy * 0.5, -0.02 + dz); b.add(f"finger{j}", outward(tube([o, o + (dx * 0.3, -0.014, -0.016), o + (dx * 0.3, -0.012, -0.034)], [0.0105, 0.01, 0.0088], seg=10, per=3)), PURPLE, "body", fuse=False, mirror=True)
        claw(b, f"clawhand{j}", o + (dx * 0.3, -0.012, -0.036), (0, 0.1, -1), 0.03, 0.0082, "body", hook=(0, 0.9, 0))
    o = WRIST + (-0.02, -0.01, -0.012); b.add("thumb", outward(tube([o, o + (-0.012, -0.012, -0.012), o + (-0.012, -0.018, -0.026)], [0.01, 0.0095, 0.008], seg=10, per=3)), PURPLE, "body", fuse=False, mirror=True); claw(b, "clawthumb", o + (-0.012, -0.018, -0.027), (0, -0.1, -1), 0.023, 0.0072, "body", hook=(0, 0.6, 0))
    for j, (dx, a) in enumerate(((-0.021, -16), (0.0, 0), (0.021, 16))):
        d = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), -0.62]) * 0.88; o = np.array([0.111 + dx, -0.033, 0.132]); b.add(f"toe{j}", outward(tube([o, o + d * 0.022 + (0, 0, 0.004), o + d * 0.036 - (0, 0, 0.002)], [0.0165, 0.016, 0.0125], seg=10, per=3)), PURPLE, "leg{s}", fuse=False, mirror=True)
        claw(b, f"clawtoe{j}", o + d * 0.042, d + (0, 0, -0.15), 0.032, 0.0098, "leg{s}", hook=(0, 0, -0.8))
    claw(b, "clawheel", (0.105, 0.036, 0.149), (0, 1, -0.5), 0.028, 0.0085, "leg{s}", hook=(0, 0, -0.8))


# ==== the wings ===================================================================================================================
ROOT, EX, EZ = np.array([0.058, 0.05, 0.44]), unit(0.93, 0.36, 0.0), unit(-0.02, 0.1, 1)
EN = unit(*np.cross(EX, EZ))                    # toward the front
SX, SY = 0.00065, 0.00088


def wp(x, y, lift=0.0):
    """A place of the drawing's nearer wing (its pixels) on the wing's own plane, bellied a little back."""
    x, y = np.asarray(x, float), np.asarray(y, float); a, c = (560 - x) * SX, (470 - y) * SY
    return ROOT + np.multiply.outer(a, EX) + np.multiply.outer(c, EZ) + np.multiply.outer(np.asarray(lift, float) - 0.024 * np.sin(np.clip(a / 0.32, 0, 1) * math.pi), EN)


HAND = (486, 176)
FINGERS = [[HAND, (380, 192), (268, 214), (130, 312), (70, 420), (28, 506)], [HAND, (420, 228), (330, 296), (214, 420), (188, 530)], [HAND, (440, 260), (388, 372), (358, 500), (362, 592)]]
EDGE = [(560, 455), (500, 440), (440, 392), (452, 300), (486, 170), (380, 184), (268, 206), (130, 304), (68, 416), (24, 510), (60, 462), (112, 436), (156, 448), (180, 486), (190, 536), (214, 512), (264, 496), (318, 516), (348, 556), (364, 598), (392, 566), (440, 560), (486, 592), (520, 646), (548, 610), (566, 540)]
RINGS = [((236, 322), 78), ((334, 388), 92), ((446, 492), 64)]


def add_wings(b):
    at = lambda u, v, l: wp(u, v, l)
    V, F = cutout(at, EDGE, 0.0045, 0.009, 34.0); a = (V - ROOT) @ EX / SX; c = 470 - (V - ROOT) @ EZ / SY; x = 560 - a
    t = np.clip(1 - np.hypot(x - 500, c - 420) / 260, 0, 1); b.add("wing", (V, F), None, "wing{s}", tint=ramp(t, [(0, SKIN), (1, SKINLT)]), fuse=False, mirror=True, surface="leather")
    # rings of light, thicker than the skin so that they show on both its faces: a bold one round an open heart and two thin
    L = []
    for (cx, cy), r in RINGS:
        for g, w, a0, a1 in ((0.34, 0.085, 0, 360), (0.66, 0.05, 0, 360), (0.98, 0.045, 20, 335)):
            full = a1 - a0 == 360; n = 34; A = np.radians(np.linspace(a0, a1, n, endpoint=not full)); q = np.ones(n) if full else np.sin(np.linspace(0.1, math.pi - 0.1, n)) ** 0.5; rows = []
            for k, l in ((1, 0.0075), (1, -0.0075), (-1, -0.0075), (-1, 0.0075)):
                R = r * (g + k * w * q); rows.append(wp(cx + R * np.cos(A), cy + R * 0.96 * np.sin(A), np.full(n, l)))
            m = n if full else n - 1; G = [[i * n + j, i * n + (j + 1) % n, ((i + 1) % 4) * n + (j + 1) % n, ((i + 1) % 4) * n + j] for i in range(4) for j in range(m)] + ([] if full else [[0, n, 2 * n, 3 * n], [4 * n - 1, 3 * n - 1, 2 * n - 1, n - 1]])
            L.append(outward((np.vstack(rows), G)))
    b.add("rings", melt(L), GREEN, "wing{s}", fuse=False, mirror=True, glow=GREEN)
    # the arm of the wing and its fingers, standing proud of the skin on both faces
    arm = [wp(*p) for p in ((600, 470), (500, 436), (438, 396), (452, 300), (484, 186))]
    limb(b, "wingarm", arm, [0.03, 0.028, 0.0265, 0.021, 0.0195])
    for i, Q in enumerate(FINGERS):
        limb(b, f"wingfinger{i}", [wp(*p) for p in Q], [0.0125, 0.0105, 0.0088, 0.0072, 0.0058]); e, f = wp(*Q[-1]), wp(*Q[-2]); claw(b, f"wingtip{i}", e, unit(*(e - f)), 0.034, 0.0075, "wing{s}", hook=-EX * 0.4)
    p = wp(*HAND); b.add("wingpalm", outward(ell(p, (0.024, 0.022, 0.024), sub=3)), PURPLE, "wing{s}", fuse=False, mirror=True)
    for i, (d, L_) in enumerate(((-EX * 0.9 + EZ * 0.75, 0.034), (-EX * 1.0 + EZ * 0.05, 0.026))):
        d = unit(*(d + EN * 0.35)); limb(b, f"wingthumb{i}", [p, p + d * L_ * 0.7, p + d * L_ * 1.25 - EZ * 0.006], [0.0135, 0.012, 0.0095]); claw(b, f"wingclaw{i}", p + d * L_ * 1.25 - EZ * 0.007, unit(*(d - EZ * 0.5)), 0.036, 0.0095, "wing{s}", hook=-EZ * 1.2)


def limb(b, name, P, R):
    R = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(R)), R); V, F = tube(P, R, seg=12, per=5); L = spline(P, per=5); near = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); up = (V - L[near]) @ unit(0.2, -0.5, 0.85) / max(R)
    b.add(name, outward((V, F)), None, "wing{s}", tint=ramp(up, [(-0.8, PURPLEDK), (0.1, PURPLE), (0.8, PURPLELT)]), fuse=False, mirror=True)


def ease(ob, shares):
    """Each wing, trumpet and the tail follow their bones in part and the body (a trumpet, the head) for the rest, a whole
    part alike, so none bends: with the head's own nod a trumpet's full turn brought it down over the eyes."""
    g = {q.index: q.name for q in ob.vertex_groups}; body = ob.vertex_groups["body"]
    for v in ob.data.vertices:
        for q in list(v.groups):
            s = next((s for k, s in shares.items() if g[q.group].startswith(k)), None)
            if s is not None and q.weight > 0:
                w = q.weight; ob.vertex_groups[g[q.group]].add([v.index], w * s, "REPLACE"); (ob.vertex_groups["head"] if g[q.group].startswith("ear") else body).add([v.index], w * (1 - s), "ADD")


def sonarwing(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    bare = add_body(b); add_head(b); tree = b.skin(VOXEL, 3)
    add_face(b, tree); add_wear(b, tree, bare); add_horns(b); add_tail(b); add_wings(b)
    ob = b.build(voxel=VOXEL, smooth=3, band=0.007, wband=0.03)
    ease(ob, {"wing": 0.42, "tail": 0.6, "ear": 0.25})
    states(b, lambda s: lay(b, tree, s))
    k.export(out)


if __name__ == "__main__":
    sonarwing(*args())
