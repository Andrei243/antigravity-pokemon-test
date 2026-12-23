# Inspectoose (No. 2735 of our own, grown from Gumshoos) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/inspectoose.py -- <the export's Inspectoose.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/alola/2735-Inspectoose.jpg) and the side view of its three-view sheet, whose
# own pixels its places are written in: Gumshoos grown into a detective. A long brown mongoose standing up, the yellow
# helmet of hair become a cap of its own fur with a dark brim, the cream fur of its breast grown into a trench coat's
# collar turned up behind its neck, a pale ring round one eye like a lens, a chin of stubble under a thin frown; dark
# forearms, haunches and feet, one hand to its chin in thought, a long tail with a dark band curling up behind.
# Everything is measured in the model's own height. `wrapped` (a solid closed round both ways: a collar, a ruff) and
# `on_skin` (a line laid on a fused surface) are used by the other scripts of its lot through sibling("inspectoose").
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, unit, spline, smoothstep, inside, outward, tri, sheet, sibling, args

cb = sibling("cobaltarch")
Bird, ramp, cutout, lick, so = cb.Bird, cb.ramp, cb.cutout, cb.lick, cb.so
Sheet, Limb = cb.Sheet, cb.Limb
eyes_of = sibling("excavabbit").eyes_of
tinted = sibling("raitenko").tinted
tips = sibling("remedino").tips

COAT, COATL, SHADE, DARK, DARK2 = "#6F5A44", "#7D674F", "#58472F", "#38302A", "#2B2521"
BELLY, CREAM, CREAML, CREAMSH = "#867158", "#D2C4A6", "#DDD1B8", "#A08F72"
RING, NOSE, CLAW, INK, WHITE = "#E6DFA0", "#5E4034", "#5C534A", "#1B1613", "#F1EDE2"
Q = 1 / 636
S = Sheet(745, 715, Q)


# --- shared with the lot ---------------------------------------------------------------------------------------------
def wrapped(G):
    """Rings of points (n x m x 3), the last ring joined to the first: a collar, a ruff, a wreath."""
    n, m = G.shape[:2]
    return outward((G.reshape(-1, 3), [[i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j] for i in range(n) for j in range(m)]))


def on_skin(b, name, tree, pts, radii, colour, bone, n=16, lift=0.0, surface="skin", **kw):
    """A fine line (a mouth, a crease) through places brought down to the nearest skin."""
    P = []
    for p in spline(pts, n=n):
        q = tree.find_nearest(Vector(p)); P.append(np.array(q[0]) + np.array(q[1]) * lift)
    b.add(name, outward(tube(P, np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(radii)), radii), seg=6, per=1)), colour, bone, fuse=False, surface=surface, **kw)


# --- the creature ----------------------------------------------------------------------------------------------------
TRUNK = Limb(S, [(736, 592, 50, 0, 92), (737, 566, 76, 0, 106), (738, 530, 85, 0, 110), (740, 480, 85, 0, 107), (742, 420, 80, 0, 98), (743, 360, 74, 0, 92), (744, 312, 68, 0, 88), (747, 270, 58, 0, 72), (752, 232, 50, 0, 60)])
H = np.array([0, -0.036, 0.884])


def add_body(b):
    b.add("trunk", TRUNK.shape(30), COAT, "body")
    b.add("shoulder", ell((0.108, 0.0, 0.612), (0.06, 0.075, 0.072)), COAT, "body", mirror=True)
    # haunches fused into the hips, bent, on long flat feet
    b.add("thigh", ell((0.105, -0.004, 0.225), (0.092, 0.116, 0.142), rot=(8, 8, 0)), DARK, "leg{s}", mirror=True)
    b.add("shin", tube([(0.125, 0.0, 0.17), (0.135, 0.03, 0.1), (0.136, 0.02, 0.05)], [0.074, 0.056, 0.05]), DARK, "leg{s}", mirror=True)
    b.add("foot", ell((0.142, -0.042, 0.03), (0.058, 0.094, 0.031)), DARK, "leg{s}", mirror=True)
    for i, x in enumerate((-0.036, 0.0, 0.036)):
        b.add(f"toe{i}", ell((0.145 + x * 1.05, -0.122 + 7 * x * x, 0.025), (0.0225, 0.04, 0.025)), DARK, "leg{s}", mirror=True)
        p = np.array([0.145 + x * 1.1, -0.152 + 7 * x * x, 0.022]); d = unit(x * 4, -1, -0.25)
        b.add(f"toenail{i}", lick([p - d * 0.012, p + d * 0.014, p + d * 0.034 - (0, 0, 0.008)], [0.0125, 0.0115, 0.002], (1, 0, 0), 0.8), CLAW, "leg{s}", fuse=False, mirror=True, surface="shell")
    # the neck and the head: a round skull, full cheeks, a short blunt muzzle
    b.add("neck", tube([(0, -0.002, 0.68), (0, -0.016, 0.78), (0, -0.026, 0.86)], [0.094, 0.09, 0.09]), COAT, "head")
    b.add("skull", ell(H, (0.118, 0.13, 0.112)), COAT, "head")
    b.add("cheek", ell((0.058, -0.088, 0.846), (0.066, 0.074, 0.062)), COAT, "head", mirror=True)
    b.add("muzzle", tube([(0, -0.12, 0.856), (0, -0.172, 0.848), (0, -0.2, 0.842)], [0.07, 0.056, 0.043]), COAT, "head")
    b.add("chin", ell((0, -0.142, 0.812), (0.052, 0.054, 0.03)), COAT, "head")
    # a pale belly, a dark point on the breast, a dark stripe from the crown down the back
    def belly(P):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]; w = np.interp(z, [0.13, 0.17, 0.25, 0.36, 0.48, 0.56, 0.62], [0.03, 0.07, 0.1, 0.102, 0.088, 0.074, 0.06])
        return inside(np.abs(x) - w - 0.004 * tri(z / 0.045), 0.006) * (y < -0.02) * inside(z - 0.63, 0.02)
    b.paint(belly, BELLY, on=["trunk"])
    b.paint(lambda P: inside(np.abs(P[:, 0]) - 0.86 * (P[:, 2] - 0.405), 0.006) * (P[:, 1] < -0.02) * inside(P[:, 2] - 0.63, 0.02), DARK, on=["trunk", "shoulder"])
    b.paint(lambda P: inside(np.abs(P[:, 0]) - np.interp(P[:, 2], [0.2, 0.42, 0.62, 0.95], [0.0, 0.036, 0.055, 0.06]) - 0.004 * tri(P[:, 2] / 0.05), 0.007) * smoothstep(0.02, 0.06, P[:, 1]), DARK, on=["trunk", "neck", "skull"])
    b.paint(lambda P: 0.45 * smoothstep(0.24, 0.16, P[:, 2]), SHADE, on=["trunk"])
    # stubble: the jaw a tone darker, its edge broken
    def stubble(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; top = np.interp(y, [-0.2, -0.13, -0.05, 0.0], [0.816, 0.819, 0.838, 0.875])
        return inside(z - top - 0.006 * tri((x + y) / 0.017), 0.004) * smoothstep(0.02, 0.0, y)
    b.paint(lambda P: 0.75 * stubble(P), "#44372A", on=["cheek", "chin", "muzzle", "skull", "neck"])


def add_collar(b):
    """The fur of its breast as a coat's collar: it stands up and out behind the neck, folds over and falls to a point in
    front. One solid closed round, its section a thick fold."""
    n, seed = 168, np.random.RandomState(2735); a = np.linspace(0, 360, n, endpoint=False); A = np.minimum(a, 360 - a); q = np.radians(a)
    f = lambda T: np.interp(A, *zip(*T))
    top = f([(0, 0.606), (12, 0.64), (32, 0.688), (60, 0.735), (95, 0.795), (125, 0.858), (150, 0.88), (180, 0.872)])
    low = f([(0, 0.468), (12, 0.505), (30, 0.55), (55, 0.585), (90, 0.592), (130, 0.594), (180, 0.6)])
    rt = f([(0, 0.13), (12, 0.14), (32, 0.158), (60, 0.17), (95, 0.172), (125, 0.182), (150, 0.19), (180, 0.186)])
    rl = f([(0, 0.142), (12, 0.146), (30, 0.156), (55, 0.176), (90, 0.186), (130, 0.17), (180, 0.146)])
    rn = f([(0, 0.098), (30, 0.1), (90, 0.1), (180, 0.102)])
    # points of fur at the hem and at the edge above, of uneven length
    saw = lambda k, s: np.interp((a / 360 * k + s) % 1.0, [0, 0.62, 1.0], [0.0, 1.0, 0.0]) * np.repeat(seed.uniform(0.5, 1.25, k), 1)[(np.floor(a / 360 * k + s).astype(int)) % k]
    low = low - 0.026 * saw(15, 0.3) * np.interp(A, [0, 14, 30], [0.2, 0.4, 1]); rl = rl + 0.012 * saw(15, 0.3); top = top + 0.014 * saw(13, 0.1) * np.interp(A, [0, 20, 60], [0.2, 0.7, 1])
    fold = np.cos(q * 6 + 1.6 * np.sin(q * 2 + 0.6)) * np.interp(A, [0, 25, 60], [0.2, 0.8, 1])
    SEC = [(0.0, 0.0, 0), (0.1, 0.75, 0), (0.26, 1.0, 0), (0.42, 0.45, 0), (0.52, 0.1, 0), (0.66, 0.5, 0), (0.82, 0.75, 0), (0.94, 0.55, 0), (1.0, 0.0, 0), (0.98, -0.35, 1), (0.88, -0.75, 1), (0.62, -1.0, 1), (0.25, -1.0, 1), (0.02, -0.9, 1)]   # (height, how far out of its middle, inside)
    G, C = np.zeros((n, len(SEC), 3)), np.zeros((n, len(SEC), 3)); way = np.stack([np.sin(q), -np.cos(q), 0 * q], 1)
    for j, (h, o, inner) in enumerate(SEC):
        z = low + (top - low) * h
        if inner:
            r = rn + (rt - 0.012 - rn) * smoothstep(0.1, 1.0, np.full(n, h)) + 0.0 * a
        else:
            r = rl + (rt - rl) * h + o * 0.022 + 0.0065 * fold * math.sin(math.pi * min(h, 0.95)) ** 0.5
        G[:, j] = way * r[:, None] + np.stack([0 * z, 0.006 + 0 * z, z], 1)
        k = np.clip(0.72 + 0.22 * fold + 0.3 * (h - 0.5) - 0.38 * math.exp(-((h - 0.5) / 0.09) ** 2) * np.interp(A, [40, 80], [0, 1]), 0, 1)[:, None]
        C[:, j] = (srgb(CREAMSH) * (1 - k) + srgb(CREAM) * k) if not inner else srgb(CREAMSH) * (0.55 + 0.4 * h)
        if not inner and h > 0.8:
            C[:, j] = srgb(CREAML)
    b.add("collar", wrapped(G), None, "body", tint=C.reshape(-1, 3), fuse=False)


def add_cap(b):
    """The brow's fur grown into a brim, dark, on a cap of the lighter coat."""
    def at(u, v):
        a = np.radians((u - 0.5) * 2 * 88); s, c = np.sin(a), np.cos(a)
        r0x, r0y, rx, ry = 0.112, 0.112, 0.142, 0.246
        x = s * (r0x + (rx - r0x) * v); y = H[1] - np.maximum(c, 0) ** (0.9 + 0.35 * v) * (r0y + (ry - r0y) * v)
        z = 0.945 + 0.012 * c ** 2 - 0.018 * v * c ** 2 - 0.032 * np.abs(s) ** 2.4 * (0.5 + 0.5 * v) + 0.016 * (1 - (2 * v - 1) ** 2) + 0.05 * (x + 0.0) * v
        return np.stack([x, y, z], -1)
    V, F = sheet(at, 41, 9, 0.019); k = (V[:, 2] > np.concatenate([V[len(V) // 2:, 2], V[:len(V) // 2, 2]])); v = np.tile(np.tile(np.linspace(0, 1, 9), 41), 2)
    C = np.where(k[:, None], ramp(v, [(0, DARK), (0.8, DARK), (1, "#4A4037")]), srgb(DARK2)[None])
    b.add("brim", outward((V, F)), None, "head", tint=C, fuse=False)
    # the cap's own fur over the brim's root, combed forward from the crown, its edge broken into points
    nu, nv = 81, 11; rs = np.random.RandomState(27); teeth = rs.uniform(0.5, 1.2, 14)
    def dome(u, v):
        a = (u - 0.5) * 2 * 122; p = (a / 244 + 0.5) * 13; saw = np.interp(p % 1.0, [0, 0.55, 1], [0, 1, 0]) * teeth[np.floor(p).astype(int)]
        low = np.interp(np.abs(a), [0, 60, 95, 122], [37, 35, 38, 52]) - 9 * saw; e = np.radians(89 + (low - 89) * v); q = np.radians(a)
        r = 1.035 + 0.012 * np.cos(np.radians(a) * 9 + 1.5 * v) * np.sin(math.pi * v) + 0.03 * smoothstep(0.75, 1.0, v)
        return H + np.stack([np.sin(q) * np.cos(e) * 0.12 * r, -np.cos(q) * np.cos(e) * 0.133 * r, np.sin(e) * 0.113 * r], -1)
    V, F = sheet(dome, nu, nv, 0.012); v = np.tile(np.tile(np.linspace(0, 1, nv), nu), 2); g = np.tile(np.repeat(np.linspace(0, 1, nu), nv), 2)
    b.add("cap", outward((V, F)), None, "head", tint=ramp(v, [(0, COAT), (0.45, COATL), (1, COATL)]) * (1 + 0.05 * np.cos(np.radians((g - 0.5) * 244) * 9 + 1.5 * v))[:, None], fuse=False)


def add_head(b, tree):
    # small round ears close to the skull, dark within
    for s in (1, -1):
        c, n = np.array([0.112 * s, 0.028, 0.93]), unit(0.72 * s, -0.68, 0.05)
        b.add(f"ear{s}", outward(ell(c, (0.021, 0.043, 0.05), rot=(-10, 0, -47 * s), sub=3)), COAT, "head", fuse=False)
        b.add(f"earin{s}", outward(ell(c + n * 0.0125 + (0, 0, -0.004), (0.014, 0.029, 0.034), rot=(-10, 0, -47 * s), sub=3)), "#3A2D23", "head", fuse=False)
        for j, (dx, L) in enumerate(((-0.012, 0.04), (0.012, 0.034))):
            t = np.cross((0, 0, 1.0), n); p = c + n * 0.026 + t * dx - (0, 0, 0.034); b.add(f"eartuft{s}{j}", lick([p, p + (0, 0, L * 0.5) + n * 0.003, p + (0, 0, L)], [0.009, 0.0085, 0.001], n, 0.6), COATL, "head", fuse=False)
        # the cheek's fur breaks the outline; a frown
        tips(b, f"cheekfur{s}", [(np.array(tree.find_nearest(Vector((x * s, y, z)))[0]), np.array(tree.find_nearest(Vector((x * s, y, z)))[1]), (0.5 * s, 0.8, -0.65), l) for x, y, z, l in ((0.124, -0.045, 0.862, 0.036), (0.12, -0.05, 0.834, 0.038), (0.105, -0.06, 0.806, 0.036))], "#4A3C2E", "head", w=0.024, off=0.35)
        on_skin(b, f"frown{s}", tree, [(0, -0.24, 0.828), (0.02 * s, -0.22, 0.8285), (0.044 * s, -0.19, 0.823), (0.064 * s, -0.17, 0.811)], [0.0052, 0.0058, 0.0055, 0.002], INK, "head", lift=0.0005)
    b.add("nose", ell((0, -0.24, 0.858), (0.031, 0.021, 0.02), deform=lambda V: V * np.stack([1 + 0.3 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1), sub=3), NOSE, "head", fuse=False, surface="skin")
    # the lens: a pale ring round the eye the front camera sees, a drop of it running down behind
    at = so.Face(tree, EYE_P, EYE_N, 1).at; R0, R1 = 0.0415, 0.0585; t = np.radians(np.linspace(118, 118 + 338, 44))
    O = [(R1 * math.cos(q), R1 * 0.98 * math.sin(q)) for q in t] + [(R0 * math.cos(q), R0 * 0.96 * math.sin(q)) for q in t[::-1]]
    b.add("ring", cutout(at, O, 0.0055, 0.012, 0.012), RING, "head", fuse=False)
    b.add("ringdrop", cutout(at, [(0.03, -0.046), (0.052, -0.03), (0.056, -0.05), (0.052, -0.074), (0.044, -0.058)], 0.0058, 0.012, 0.012), RING, "head", fuse=False)


TAIL = [(690, 578, 0), (632, 612, 14), (560, 622, 50), (500, 590, 96), (476, 524, 122), (462, 462, 134), (440, 404, 146)]


def add_tail(b):
    P = [S(*p) for p in TAIL]
    def bands(t, a):
        e = 0.012 * tri(a * 7); d = smoothstep(0.62, 0.628, t + e) * smoothstep(0.765, 0.757, t + e); C = ramp(t, [(0, COAT), (0.5, COATL), (1, COATL)]); under = (0.75 + 0.25 * np.cos((a - 0.25) * 2 * math.pi))[:, None]
        return (C * (1 - d[:, None]) + srgb(DARK) * d[:, None]) * under
    L = tinted(b, "tail", P, np.array([40, 46, 47, 45, 38, 25, 2]) * Q, bands, "tail", seg=20, n=70)
    T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); R = np.interp(np.linspace(0, 1, 70), np.linspace(0, 1, 7), np.array([40, 46, 47, 45, 38, 25, 2]) * Q)
    for i, (j, w, l) in enumerate(((22, (0.1, 0.2, -1), 0.05), (32, (0.2, 0.6, -0.8), 0.05), (41, (0.3, 1, -0.2), 0.052), (56, (0.3, 1, 0), 0.045), (53, (-0.3, -1, 0.1), 0.045), (62, (-0.4, -1, 0), 0.036))):
        n = np.array(w, float); n = unit(*(n - T[j] * (n @ T[j]))); tips(b, f"tailfur{i}", [(L[j] + n * R[j] * 0.97, n, T[j], l * 0.85)], DARK if 43 < j < 54 else COATL, "tail", w=0.024, off=0.28)


def hand(b, tag, bone, c, d, up, s, curl=0.35):
    """A paw of four long claws: c its middle, d the way the fingers point, up its back."""
    d = unit(*d); up = np.array(up, float); up = unit(*(up - d * (up @ d))); x = np.cross(d, up)
    b.add(f"{tag}palm", ell(c, (0.04, 0.04, 0.036), sub=3), DARK, bone)
    for i, q in enumerate((-1.0, -0.33, 0.33, 1.0)):
        p = np.array(c) + x * q * 0.03 + d * (0.026 - 0.007 * q * q); e = unit(*(d + x * q * 0.18 - up * 0.1)); L = 0.078 - 0.012 * abs(q)
        b.add(f"{tag}finger{i}", ell(p, (0.0165, 0.0165, 0.0165), sub=3), DARK, bone)
        b.add(f"{tag}claw{i}", lick([p, p + e * L * 0.4 + up * 0.004, p + e * L * 0.78 - up * L * curl * 0.35, p + e * L - up * L * curl], [0.0135, 0.0138, 0.0098, 0.0015], x, 0.85), CLAW, bone, fuse=False, surface="shell")


def add_arms(b):
    # +X hangs across the belly; -X is bent up, its hand under the chin, clear of the collar's point
    for tag, bone, P, c, d, up in (("near", "armR", [(0.135, 0.004, 0.622), (0.186, 0.0, 0.52), (0.19, -0.05, 0.43), (0.162, -0.122, 0.366)], (0.152, -0.148, 0.34), (-0.18, -0.5, -0.86), (0.35, -0.8, 0.4)),
                                  ("far", "armL", [(-0.135, 0.004, 0.622), (-0.19, -0.018, 0.52), (-0.212, -0.09, 0.448), (-0.206, -0.168, 0.5)], (-0.2, -0.192, 0.538), (0.35, -0.12, 0.92), (-0.45, -0.85, 0.15))):
        b.add(tag + "arm", tube(P, [0.056, 0.053, 0.047, 0.038]), COAT, bone); hand(b, tag, bone, c, d, up, 1)
        E, W = np.array(P[2]), np.array(P[3]); f = unit(*(W - E)); far = tag == "far"
        b.paint(lambda X, E=E, f=f, far=far: inside((0.004 if far else -0.03) - (X - E) @ f + 0.006 * tri(np.arctan2(X[:, 0] - E[0], X[:, 1] - E[1]) * 1.2), 0.004) * ((X[:, 2] > 0.4) if far else (X[:, 2] < 0.5)), DARK, on=[tag])
        g = unit(0.5 if not far else -0.4, 0.9, -0.3) if not far else unit(-0.2, 0.3, -1)
        tips(b, tag + "elbow", [(np.array(P[2]) * 0.6 + np.array(P[1]) * 0.4 + g * 0.045 + np.array([o, 0, 0]), g, unit(0, 0.5, -1), l) for o, l in ((-0.013, 0.036), (0.014, 0.04))], COAT, bone, w=0.028, off=0.3)


EYE_P, EYE_N = (0.058, -0.15, 0.886), (0.52, -0.85, 0.06)
LID = [(-1.0, -0.2), (-0.5, 0.06), (0.1, 0.3), (0.7, 0.44), (1.05, 0.34), (0.92, -0.3), (0.4, -0.86), (-0.25, -0.88), (-0.75, -0.55)]


def inspectoose(src, out):
    k = Kit(src, coat="fur"); b = Bird(k, 0.544)
    add_body(b); tree = b.skin(0.0095)
    add_collar(b); add_cap(b); add_head(b, tree); add_tail(b)
    b.build(voxel=0.0095, smooth=4, band=0.004, wband=0.03)
    eyes_of(b, tree, EYE_P, EYE_N, (0.034, 0.0255), LID, [(None, WHITE, None), (so.oval(0.46, 0.8, (-0.06, -0.08), n=18), "#5A4230", None), (so.oval(0.22, 0.4, (-0.06, -0.08), n=14), "#15100D", None), (so.oval(0.13, 0.16, (0.1, 0.12), n=10), "#FFFFFF", None)],
            INK, brow=(-0.1, 0.34), line=0.34, rim=1.22)
    add_arms(b)
    b.build(voxel=0.0095, smooth=4, band=0.004, wband=0.03, name="arms")
    k.export(out)


if __name__ == "__main__":
    inspectoose(*args())
