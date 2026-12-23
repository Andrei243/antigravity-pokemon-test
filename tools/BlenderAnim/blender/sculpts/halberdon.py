# Halberdon (No. 2900 of our own, grown from Kleavor) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/halberdon.py -- <the export's Halberdon.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2900-Halberdon.jpg) and the front and side views of its three-view
# sheet: Kleavor grown into a beetle in plate, brown as old wood: a great horn of black stone that rises from the hood of
# its head and sweeps out before it, a second on its nose, lumps of augurite over its shoulders, elbows, hips and knees,
# grey wings that hang like a cape, and in each fist a halberd: a haft of chitin with a black blade, a hook behind it and
# a long spike at each end. Its head is turned some twenty degrees to its left, so that the horn lies broad to the game's
# front camera and never stands before its eyes.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, slab, srgb, unit, spline, frames, smoothstep, inside, outward, sibling, args

ho = sibling("hoarsteed")
M, Limb, ramp, cutout, so, ex, tone, cut, horn = ho.M, ho.Limb, ho.ramp, ho.cutout, ho.so, ho.ex, ho.tone, ho.cut, ho.horn
swell = sibling("buzzcolossus").swell
ease = sibling("aurelias").ease
lump = sibling("glacipincer").lump
fist = sibling("arborsage").fist
sheetblade = sibling("cobaltarch").sheetblade

FRAME, SHELL, HOOD, FACE = "#3B2D24", ("#33261C", "#57412D", "#775C43"), ("#231A15", "#392B23", "#544133"), "#7A5B42"
SH, HD = (SHELL[1], SHELL[2], SHELL[0]), (HOOD[1], HOOD[2], HOOD[0])                     # the same as (own, lit, shade)
STONE, BLADE, STEEL = ("#2E2C29", "#4C4944", "#171614"), ("#242321", "#484642", "#111110"), ("#57504A", "#8D857C", "#35302C")
TUSK = [(0, "#6B5038"), (0.4, "#A3835F"), (1, "#C6A983")]
WING, WINGD, VEIN = "#83827A", "#66655F", "#55544D"
INK = "#120F0D"
YAW, PV = math.radians(20), np.array([0, -0.05, 0.0])


class Turned(ho.Bird):
    """The kit with a head that is written looking straight ahead and stood turned about the neck: while turned is set,
    whatever is added is turned with it."""
    turned = False

    def out(self, V):
        V = np.asarray(V, float)
        if not self.turned:
            return V
        c, s = math.cos(YAW), math.sin(YAW); P = V - PV; return np.stack([c * P[..., 0] + s * P[..., 1], c * P[..., 1] - s * P[..., 0], P[..., 2]], -1) + PV


def rocky(b, name, c, r, bone, seed, n=22, mirror=False, tones=STONE, axes=None):
    cut(b, name, hull(lump(c, r, n, seed, axes=axes, rough=0.13), merge=6.0), tones, bone, seed=seed, vary=0.12, mirror=mirror)


def studs(b, name, L, bone, mirror=True, seed=0):
    for i, (p, r) in enumerate(L):
        rocky(b, f"{name}{i}", p, (r, r, r * 1.15), bone, seed + i, n=11, mirror=mirror)


def segment(b, name, pts, radii, tones, bone, mirror=False, seg=18, n=14, squash=(1.0, 1.0), face=None, hollow=None):
    """A length of shell round a limb with hard ends: radii at even places along pts; two alike in a row make a step."""
    L = spline(pts, n=n); T, A, B = frames(L, face=face); R = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(radii)), radii); a = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    G = L[:, None] + A[:, None] * (np.cos(a)[None] * R[:, None] * squash[0])[..., None] + B[:, None] * (np.sin(a)[None] * R[:, None] * squash[1])[..., None]
    V, F = ex.solid(np.concatenate([G[:1] * 0.35 + G[:1].mean(1, keepdims=True) * 0.65, G[:1] * 0.93 + G[:1].mean(1, keepdims=True) * 0.07, G, G[-1:] * 0.93 + G[-1:].mean(1, keepdims=True) * 0.07, G[-1:] * 0.35 + G[-1:].mean(1, keepdims=True) * 0.65]))
    b.add(name, (V, F), None, bone, tint=tone(V, F, tones), fuse=False, mirror=mirror, surface="shell")


TRUNK = Limb(M, [(-0.0, 0.345, 0.055, 0, 0.055), (-0.005, 0.4, 0.085, 0, 0.105), (-0.03, 0.48, 0.082, 0, 0.1), (-0.05, 0.56, 0.093, 0, 0.112), (-0.06, 0.65, 0.115, 0, 0.142), (-0.035, 0.735, 0.13, 0, 0.155), (0.01, 0.79, 0.105, 0, 0.125), (0.015, 0.83, 0.06, 0, 0.07)])


def add_head(b):
    """Written looking straight ahead; gives the skin its eyes and marks are laid on."""
    b.add("face", ell((0, -0.2, 0.785), (0.078, 0.08, 0.078)), FACE, "head"); b.add("snout", ell((0, -0.25, 0.76), (0.056, 0.05, 0.05)), FACE, "head")
    b.add("jaw", ell((0, -0.222, 0.715), (0.056, 0.058, 0.034)), "#5E4634", "head"); b.add("nape", ell((0, -0.1, 0.8), (0.085, 0.1, 0.085)), FRAME, "head")
    return b.skin(0.0085)


def dress_head(b, tree):
    # the hood: a dome of dark shell over the head that comes down to a point behind each cheek
    swell(b, "hood", (0, -0.112, 0.845), (0.098, 0.108, 0.082), HOOD, "head", rot=(14, 0, 0), sq=2.3, sub=4)
    for s in (1, -1):
        O = [(0.085 * s, -0.17, 0.85), (0.105 * s, -0.09, 0.86), (0.112 * s, -0.045, 0.79), (0.1 * s, -0.095, 0.71), (0.09 * s, -0.15, 0.735), (0.086 * s, -0.172, 0.79)]; m = np.array([-0.026 * s, 0.012, 0])
        cut(b, f"flap{s}", hull([np.array(p) for p in O] + [np.array(p) + m for p in O] + [np.array(p) * 0.72 + np.mean(O, 0) * 0.28 + (0.012 * s, 0, 0) for p in O], merge=8), HD, "head", seed=2, vary=0.05)
    # the great horn, up out of the hood and out before the head; a second on the nose, with a barb
    horn(b, "horn", [(0, -0.085, 0.86), (0, -0.115, 0.935), (0, -0.19, 0.99), (0, -0.285, 1.02), (0, -0.39, 1.018), (0, -0.485, 0.985)], (0.092, 0.08, 0.06, 0.046, 0.028, 0.001), STONE, "head", seg=8, n=12, seed=5, flat=0.8)
    for i, (p, r) in enumerate((((0.058, -0.085, 0.925), 0.02), ((-0.058, -0.085, 0.92), 0.018), ((0.0, -0.1, 1.0), 0.019), ((0.048, -0.15, 0.93), 0.014))):
        rocky(b, f"knob{i}", p, (r, r, r), "head", 40 + i, n=11)
    horn(b, "nasal", [(0, -0.25, 0.79), (0, -0.305, 0.795), (0, -0.365, 0.82), (0, -0.41, 0.862), (0, -0.432, 0.918)], (0.047, 0.04, 0.029, 0.019, 0.001), STONE, "head", seg=7, n=9, seed=9)
    horn(b, "barb", [(0, -0.375, 0.835), (0, -0.372, 0.87), (0, -0.382, 0.9)], (0.014, 0.0105, 0.001), STONE, "head", seg=5, n=3, seed=3)
    for s in (1, -1):
        # a heavy brow that slopes to the nose, a cheek, and a tusk that curls in under it
        P = [np.array(p) * (s, 1, 1) for p in ((0.022, -0.29, 0.798), (0.044, -0.278, 0.812), (0.068, -0.244, 0.829), (0.086, -0.194, 0.838))]
        V, F = outward(tube(P, [0.011, 0.018, 0.018, 0.009], seg=9, per=4)); b.add(f"brow{s}", (V, F), None, "head", tint=tone(V, F, ("#5A4231", "#8A6A4E", "#33261D")), fuse=False, surface="shell")
        V, F = tube(spline([np.array(p) * (s, 1, 1) for p in ((0.062, -0.232, 0.752), (0.082, -0.262, 0.738), (0.083, -0.29, 0.705), (0.064, -0.308, 0.676), (0.036, -0.316, 0.668))], n=16), np.interp(np.linspace(0, 1, 16), [0, 0.3, 0.6, 1], [0.021, 0.0185, 0.0135, 0.0012]), seg=9, per=1)
        b.add(f"tusk{s}", outward((V, F)), None, "head", tint=ramp(np.repeat(np.linspace(0, 1, 20), 9)[:len(V)] if len(V) <= 180 else np.append(np.repeat(np.linspace(0, 1, 20), 9), [0, 1])[:len(V)], TUSK), fuse=False, surface="shell")
        for i, (x, L) in enumerate(((0.012, 0.022), (0.031, 0.03))):
            p = np.array([x * s, -0.284 + 4 * x * x, 0.738]); b.add(f"tooth{i}{s}", hull([p + (0.0085, 0, 0.006), p - (0.0085, 0, -0.006), p + (0, -0.008, 0.004), p + (0, 0.01, 0.004), p - (0, 0.002, L)]), "#CDB591", "head", fuse=False, surface="shell")
    f = so.Face(tree, (0, -0.285, 0.732), (0, -1, -0.12), 1); b.add("mouth", cutout(f.at, [(-0.04, 0.012), (0, 0.017), (0.04, 0.012), (0.034, -0.012), (0, -0.017), (-0.034, -0.012)], 0.0022, 0.008, 0.012), "#1E1512", "head", fuse=False, surface="skin")


def add_trunk(b):
    b.add("trunk", TRUNK.shape(28), FRAME, "body"); b.add("neck", tube([(0, -0.02, 0.76), (0, -0.075, 0.785), (0, -0.12, 0.8)], [0.095, 0.082, 0.07]), FRAME, "body")
    # the breast, two broad plates; the belly's three pairs of ridges; the pelvis
    swell(b, "pec", (0.077, -0.122, 0.668), (0.084, 0.058, 0.074), SHELL, "body", rot=(-14, 0, 20), sq=3.8, mirror=True, sub=4)
    swell(b, "side", (0.105, -0.055, 0.592), (0.05, 0.078, 0.062), SHELL, "body", rot=(0, 14, 0), sq=2.6, mirror=True)
    for i, (z, w, y, h) in enumerate(((0.583, 0.05, -0.118, 0.034), (0.534, 0.047, -0.108, 0.032), (0.487, 0.044, -0.096, 0.03))):
        swell(b, f"abs{i}", (0.037, y, z), (w, 0.044, h), SHELL, "body", rot=(8, 20, 16), sq=3.4, mirror=True)
    swell(b, "pelvis", (0, -0.03, 0.4), (0.076, 0.082, 0.066), SHELL, "body", rot=(8, 0, 0), sq=2.4, sub=4); swell(b, "loin", (0.07, -0.015, 0.45), (0.05, 0.078, 0.032), SHELL, "body", rot=(0, 26, 0), sq=2.5, mirror=True)
    swell(b, "rump", (0.045, 0.06, 0.4), (0.052, 0.045, 0.062), SHELL, "body", sq=2.4, mirror=True); swell(b, "backplate", (0, 0.06, 0.6), (0.1, 0.05, 0.12), SHELL, "body", rot=(8, 0, 0), sq=2.5)
    # the shell over its shoulders: a broad hump with a rolled rim behind, where the wings come out
    # its lower edge a hard line that dips to a point in the middle
    from sculptkit import boxy
    for nm, g, low, t in (("hump", 1.0, -0.46, SH), ("humprim", 0.965, -0.6, ("#33261D", "#4E3A2A", "#221811"))):
        V, F = ell((0, 0, 0), (1, 1, 1), sub=4, deform=boxy(2.5)); V[:, 2] = np.maximum(V[:, 2], low - 0.3 * (1 - np.abs(V[:, 0])) ** 1.5 * (V[:, 1] > -0.2)); V = V * np.array((0.158, 0.122, 0.104)) * g
        q = math.radians(-20); V = np.stack([V[:, 0], V[:, 1] * math.cos(q) - V[:, 2] * math.sin(q), V[:, 1] * math.sin(q) + V[:, 2] * math.cos(q)], 1) + (0, 0.03, 0.812); V, F = outward((V, F)); b.add(nm, (V, F), None, "body", tint=tone(V, F, t), fuse=False, surface="shell")
    studs(b, "humpstud", [((0.03, 0.085, 0.905), 0.023), ((0.118, 0.07, 0.862), 0.026), ((0.062, 0.143, 0.83), 0.024), ((-0.05, 0.12, 0.87), 0.025), ((-0.125, 0.05, 0.868), 0.021), ((-0.09, 0.15, 0.79), 0.022), ((0.128, 0.115, 0.79), 0.019)], "body", mirror=False, seed=60)
    studs(b, "sidestud", [((0.146, -0.085, 0.62), 0.019), ((0.13, -0.11, 0.578), 0.015), ((0.147, -0.07, 0.565), 0.017), ((0.112, -0.165, 0.71), 0.016)], "body", seed=70)
    # the boulders on its shoulders
    rocky(b, "pauldron", (0.196, -0.03, 0.742), (0.068, 0.083, 0.08), "body", 11, n=46, mirror=True)
    for i, d in enumerate(((0.55, -0.75, 0.2), (0.75, -0.45, 0.55), (0.9, -0.3, -0.1), (0.35, -0.8, -0.35), (0.6, 0.1, 0.8), (0.3, -0.65, 0.7), (0.9, 0.35, 0.25), (0.65, -0.65, -0.5), (0.45, 0.8, 0.3), (0.6, 0.75, -0.2))):
        d = unit(*d); r = (0.024, 0.02, 0.026, 0.02, 0.023, 0.019, 0.024, 0.017, 0.024, 0.02)[i]; rocky(b, f"bump{i}", np.array([0.196, -0.03, 0.742]) + d * (0.066, 0.081, 0.077), (r, r, r), "body", 20 + i, n=12, mirror=True, tones=("#383632", "#59554F", "#1C1B19"))


def add_legs(b):
    b.add("leg", tube([(0.085, 0.0, 0.43), (0.12, -0.035, 0.34), (0.142, -0.052, 0.255), (0.15, -0.02, 0.17), (0.156, -0.012, 0.075)], [0.062, 0.062, 0.05, 0.046, 0.045]), FRAME, "leg{s}", mirror=True)
    b.add("foot", ell((0.16, -0.045, 0.034), (0.052, 0.085, 0.034)), SHELL[1], "leg{s}", mirror=True)
    swell(b, "thigh", (0.12, -0.03, 0.352), (0.068, 0.078, 0.108), SHELL, "leg{s}", rot=(12, -14, 0), sq=2.5, mirror=True, sub=4); swell(b, "thighlow", (0.142, -0.066, 0.293), (0.062, 0.058, 0.042), SHELL, "leg{s}", rot=(10, -14, 0), sq=2.6, mirror=True)
    rocky(b, "knee", (0.152, -0.102, 0.243), (0.047, 0.04, 0.05), "leg{s}", 15, n=30, mirror=True)
    for i, d in enumerate(((0.3, -0.9, 0.3), (-0.4, -0.85, -0.1), (0.65, -0.7, -0.35), (0.1, -0.85, -0.6))):
        rocky(b, f"kneebump{i}", np.array([0.152, -0.102, 0.243]) + unit(*d) * (0.045, 0.038, 0.047), (0.014,) * 3, "leg{s}", 80 + i, n=11, mirror=True, tones=("#383632", "#59554F", "#1C1B19"))
    for i, (z0, z1, r0, r1) in enumerate(((0.235, 0.145, 0.056, 0.066), (0.165, 0.1, 0.053, 0.063), (0.12, 0.052, 0.05, 0.061))):          # three lapped plates to the ankle, each flared over the next
        c = lambda z: np.array([0.152 + 0.04 * (0.2 - z), -0.018 - 0.12 * max(z - 0.15, 0), z]); segment(b, f"shin{i}", [c(z0), c((z0 + z1) / 2) - (0, 0.004, 0), c(z1) - (0, 0.006, 0)], (r0, (r0 + r1) / 2, r1), SH, "leg{s}", mirror=True, n=6, seg=20)
    for i, (x, y, L, q) in enumerate(((-0.036, -0.1, 0.05, -0.35), (0.004, -0.122, 0.056, 0.0), (0.044, -0.1, 0.05, 0.4))):
        t = np.array([0.16 + x, y, 0.026]); d = unit(q, -1, 0); b.add(f"toe{i}", ell(t, (0.022, 0.034, 0.025)), SHELL[1], "leg{s}", mirror=True)
        horn(b, f"claw{i}", [t + d * 0.012 + (0, 0, 0.006), t + d * (0.012 + L * 0.55) + (0, 0, 0.004), t + d * (0.012 + L) - (0, 0, 0.021)], (0.0185, 0.0145, 0.001), STEEL, "leg{s}", seg=6, n=4, seed=i, mirror=True)
    studs(b, "thighstud", [((0.186, -0.03, 0.4), 0.024), ((0.192, -0.035, 0.352), 0.022), ((0.178, -0.075, 0.375), 0.015), ((0.196, -0.05, 0.31), 0.017), ((0.178, 0.02, 0.36), 0.019)], "leg{s}", seed=90)


def add_wings(b):
    """Two stiff grey wings that hang from under the hump to its shins, veined from root to tip."""
    o, d, face = np.array([0.045, 0.118, 0.775]), unit(0.3, 0.1, -1), unit(0.25, 1, 0.12); n = unit(*(face - d * (face @ d))); e = np.cross(n, d); e = e * np.sign(e[0]); Lg, W = 0.62, 0.2
    t = np.array([0, 0.08, 0.25, 0.5, 0.72, 0.88, 0.96, 1]); up, dn = W * np.array([0.12, 0.2, 0.3, 0.42, 0.44, 0.33, 0.18, 0.0]), W * np.array([0.12, 0.2, 0.32, 0.5, 0.56, 0.43, 0.22, 0.0])
    q = np.linspace(0, 1, 16); fu, fd = np.interp(q, t, up), np.interp(q, t, dn); O = lambda g, a: [(Lg * (a + x * (1 - 1.6 * a)), u * g) for x, u in zip(q, fu)] + [(Lg * (a + x * (1 - 1.6 * a)), -v * g) for x, v in list(zip(q, fd))[::-1][1:-1]]
    bow = lambda V: V + n * (0.045 * np.sin(np.clip((V - o) @ d / Lg, 0, 1) * math.pi) - 0.35 * ((V - o) @ e) ** 2 / W)[:, None]
    V, F = slab(O(1, 0), o, d, e, 0.014); b.add("wingrim", outward((bow(V), F)), VEIN, "wing{s}", fuse=False, mirror=True, surface="skin")
    V, F = slab(O(0.9, 0.012), o, d, e, 0.02); V = bow(V); k = (V - o) @ d / Lg; b.add("wing", outward((V, F)), None, "wing{s}", tint=ramp(k + 0.08 * np.sin(((V - o) @ e) * 90), [(0, WINGD), (0.35, WING), (1, "#9B9A92")]), fuse=False, mirror=True, surface="skin")
    for i, P in enumerate(([(0.03, 0.0), (0.3, 0.25), (0.6, 0.32), (0.92, 0.2)], [(0.03, 0.0), (0.35, 0.03), (0.65, 0.02), (0.96, 0.0)], [(0.03, 0.0), (0.3, -0.22), (0.6, -0.34), (0.9, -0.26)], [(0.35, 0.03), (0.5, -0.12), (0.78, -0.18)], [(0.32, 0.25), (0.5, 0.18), (0.8, 0.13)])):
        L = bow(spline([o + d * Lg * a + e * W * c for a, c in P], n=12)); T = np.gradient(L, axis=0); s = np.cross(n, T); s /= np.linalg.norm(s, axis=1, keepdims=True); r = np.linspace(0.0042, 0.002, 12)[:, None]; z = n * 0.0118
        V = np.concatenate([np.stack([p + a * g + z, p - a * g + z, p - a * g - z, p + a * g - z]) for p, a, g in zip(L, s, r)]); F = [[j * 4 + c, j * 4 + (c + 1) % 4, j * 4 + 4 + (c + 1) % 4, j * 4 + 4 + c] for j in range(11) for c in range(4)] + [[3, 2, 1, 0], [44, 45, 46, 47]]
        b.add(f"wingvein{i}", outward((V, F)), VEIN, "wing{s}", fuse=False, mirror=True, surface="skin")


# --- the arms and what they hold -----------------------------------------------------------------------------------------
HAND, D = np.array([0.292, -0.07, 0.392]), unit(0.24, -0.6, -0.76)
E = unit(*(np.array([0.36, 0.74, -0.55]) - D * (np.array([0.36, 0.74, -0.55]) @ D))); U = 0.00101                      # the blade's way out of the haft; the size of the sheet's own pixel here
HEAD = HAND + D * 0.262                                                                                      # the haft's fore end


def add_arms(b):
    bn = "arm{s}"
    b.add("arm", tube([(0.165, -0.02, 0.725), (0.205, -0.015, 0.645), (0.232, 0.005, 0.582), (0.265, -0.028, 0.5), (0.285, -0.056, 0.42)], [0.05, 0.05, 0.043, 0.046, 0.034]), FRAME, bn, mirror=True)
    swell(b, "biceps", (0.21, -0.018, 0.645), (0.056, 0.06, 0.062), SHELL, bn, rot=(0, -18, 0), sq=2.4, mirror=True)
    segment(b, "forearm", [(0.232, 0.008, 0.6), (0.25, -0.01, 0.54), (0.27, -0.035, 0.475), (0.284, -0.056, 0.425)], (0.036, 0.061, 0.066, 0.062, 0.055, 0.053, 0.058), SH, bn, mirror=True, squash=(1.0, 0.95), n=16)
    rocky(b, "elbow", (0.278, 0.03, 0.588), (0.032, 0.036, 0.06), bn, 31, n=22, mirror=True); studs(b, "armstud", [((0.306, -0.005, 0.535), 0.024), ((0.29, -0.056, 0.55), 0.015), ((0.322, -0.035, 0.49), 0.017), ((0.31, 0.02, 0.485), 0.014)], bn, seed=100)
    # the fist closed round the haft, a stone on each knuckle
    for s, sd in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1]); fist(b, sd, "arm" + sd, HAND * m, D * m, unit(0.75 * s, -0.55, 0.1), 0.0195, SHELL[1], None)
    # the haft: lengths of chitin between raised rings
    a, z = HAND - D * 0.27, HEAD
    for i, (t0, t1, r) in enumerate(((0, 0.13, 0.026), (0.13, 0.62, 0.019), (0.62, 0.74, 0.024), (0.74, 0.86, 0.021), (0.86, 1.0, 0.029))):
        P = [a + (z - a) * t for t in (t0 - 0.004, (t0 + t1) / 2, t1 + 0.004)]; segment(b, f"haft{i}", P, (r * 1.18, r, r, r * 1.18), SH, bn, mirror=True, seg=12, n=7)
    side = np.cross(D, E)
    def spear(nm, p, d, L, w):
        p, d = np.array(p), unit(*d); cut(b, nm, hull([p + E * w * 0.55, p - E * w * 0.55, p + side * w * 0.4, p - side * w * 0.4, p + d * L * 0.3 + E * w, p + d * L * 0.3 - E * w, p + d * L * 0.3 + side * w * 0.55, p + d * L * 0.3 - side * w * 0.55, p + d * L]), STEEL, bn, seed=1, vary=0.05, mirror=True)
    spear("spike", z - D * 0.01, D, 0.215, 0.031); spear("butt", a + D * 0.01, -D, 0.135, 0.029)
    # the blade and the hook behind it: traced from the sheet, in pixels along the haft (from its fore end) and out from it
    blade = [(-150, -14), (-137, 40), (-150, 76), (-200, 106), (-300, 132), (-228, 168), (-186, 178), (-140, 190), (-96, 182), (-48, 186), (-8, 168), (30, 160), (84, 118), (152, 74), (96, 82), (42, 84), (18, 56), (-4, 20), (-20, -14)]
    hook = [(-22, 12), (-16, -26), (-26, -84), (-52, -112), (-76, -222), (-88, -140), (-94, -98), (-120, -60), (-96, -20), (-90, 12)]
    for nm, O, th in (("blade", blade, 0.021), ("hook", hook, 0.02)):
        at = sheetblade(lambda u, v: HEAD + D * u * U + E * v * U, side, O, th, 0.0035, 34); V, F = cutout(at, O, 1.0, 2.0, 62.0); cut(b, nm, (V, F), BLADE, bn, seed=7, vary=0.14, mirror=True)


def halberdon(src, out):
    k = Kit(src, coat="shell"); b = Turned(k)
    tree = add_head(b)
    for p in k.parts:                                                                # the bare head is stood turned once its skin has been taken
        b.turned = True; p["V"] = b.out(p["V"])
    dress_head(b, tree); b.turned = False
    add_trunk(b); add_legs(b); add_wings(b)
    b.build(voxel=0.0085, smooth=4, band=0.006, wband=0.045)
    b.turned = True
    almond = [(-1.05, -0.5), (-0.5, -0.22), (0.05, 0.1), (0.6, 0.42), (1.0, 0.6), (0.95, 0.0), (0.5, -0.66), (-0.05, -0.88), (-0.6, -0.84)]
    ex.eyes_of(b, tree, (0.056, -0.262, 0.79), (0.72, -0.69, 0.05), (0.0335, 0.031), almond,
               [(None, "#F1ECE2", None), (so.oval(0.4, 0.55, (0.05, -0.22), n=18), "#15110F", None), (so.oval(0.13, 0.15, (0.1, -0.1), n=12), "#FFFFFF", None)], INK, brow=(-0.12, 0.6), line=0.36, rim=1.2)
    b.turned = False; add_arms(b)
    ease(b.build(voxel=0.0095, smooth=4, band=0.006, wband=0.04, name="arms"), {"arm": 0.5})
    k.export(out)


if __name__ == "__main__":
    halberdon(*args())
