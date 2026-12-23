# Umbrapard (No. 2510 of our own, grown from Liepard) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/umbrapard.py -- <the export's Umbrapard.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2510-Umbrapard.jpg) and its three views: Liepard grown long and dark, a
# violet-black cat with ears as tall as blades and a violet breast; its pink mask has turned to a blood red one that burns
# upward over pale slit eyes, its yellow rosettes to crescents of light in a line from the nape down the back; under its
# own thin tail two shadows of tails rise in great curls behind it on the +X side, one grey, one violet with a lit end.
# Measures are the drawing's height to one, brought to the skeleton by SCALE.
# Joints: body (0, 0, 0.302), tail (0, 0.218, 0.324), head (0, -0.195, 0.367), ear (0.03, -0.241, 0.459),
# leg (0.05, -0.149, 0.259), hind (0.05, 0.172, 0.259).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, srgb, inside, unit, tri, on_ell, spline, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
lay_eyes = sibling("pincerex").lay_eyes
cutout = sibling("totemsight").cutout
caster = sibling("cerberhound").caster
build_worn = sibling("scimitail").build_worn
lick = sibling("kirinine").lick
ball = sibling("riolu").ball
tress = sibling("omenblade").tress
ap = sibling("simisylvan")
line, front_of, eyes_at, CAM = ap.line, ap.front_of, ap.eyes_at, ap.CAM

BLACK, COAT, VIOLET, VIOLET2 = "#1C132B", "#35264A", "#523C6E", "#6A5188"
RED, RED2, INK, GOLD, GOLD2, EDGE, CLAW = "#9A1B2E", "#6E1226", "#120A1C", "#FFC23A", "#FFE07A", "#B8481C", "#8D86A4"
SHADE, SHADE2, MIST, LILAC, LIGHT, LIGHT2 = "#2A2036", "#45384F", "#7B7284", "#7A48B4", "#B06AF0", "#E6B4FF"
GLOW = (0.6, 0.35, 0.1)
SCALE = 0.68
H, HR = np.array([0, -0.352, 0.69]), np.array([0.098, 0.1, 0.086])


def add_body(b):
    b.add("chest", ell((0, -0.175, 0.402), (0.1, 0.128, 0.142)), COAT, "body")
    b.add("barrel", tube([(0, -0.16, 0.41), (0, -0.03, 0.402), (0, 0.1, 0.416), (0, 0.2, 0.432)], [0.122, 0.121, 0.112, 0.103], seg=24), COAT, "body")
    b.add("rump", ell((0, 0.21, 0.435), (0.094, 0.1, 0.105)), COAT, "body")
    b.add("withers", ell((0, -0.17, 0.49), (0.066, 0.09, 0.056)), COAT, "body")
    b.add("neck", tube([(0, -0.18, 0.46), (0, -0.25, 0.55), (0, -0.3, 0.63), (0, -0.325, 0.68)], [0.098, 0.08, 0.07, 0.07], seg=22), COAT, "head")
    # the forelegs: a deep shoulder, a leg a little bent at the wrist
    b.add("shoulder", ball((0.066, -0.19, 0.39), (0.052, 0.076, 0.118), (1, 0.1, 0), (0, -0.25, 1)), COAT, "leg{s}", mirror=True)
    b.add("fore", tube([(0.076, -0.195, 0.36), (0.084, -0.185, 0.25), (0.086, -0.205, 0.15), (0.088, -0.222, 0.05)], [0.06, 0.044, 0.035, 0.033], seg=18), COAT, "leg{s}", mirror=True)
    # the hind legs: a broad haunch, the knee forward, the hock back
    b.add("haunch", ball((0.062, 0.2, 0.375), (0.06, 0.1, 0.13), (1, 0, 0), (0, 0.3, 1)), COAT, "hind{s}", mirror=True)
    b.add("hindleg", tube([(0.076, 0.2, 0.34), (0.088, 0.178, 0.255), (0.092, 0.268, 0.155), (0.093, 0.26, 0.05)], [0.075, 0.052, 0.035, 0.034], seg=18), COAT, "hind{s}", mirror=True)
    for bone, x, y in (("leg{s}", 0.09, -0.24), ("hind{s}", 0.095, 0.242)):
        t = bone[0]
        b.add(f"{t}paw", ell((x, y, 0.028), (0.042, 0.052, 0.029)), COAT, bone, mirror=True)
        for i, q in enumerate((-0.9, -0.3, 0.3, 0.9)):
            p = np.array([x + q * 0.031, y - 0.043 + 0.012 * q * q, 0.022])
            b.add(f"{t}toe{i}", ell(p, (0.0145, 0.024, 0.021), sub=3), COAT, bone, mirror=True)
            b.add(f"{t}claw{i}", lick([p + (0, -0.014, 0.006), p + (0, -0.028, 0.006), p + (0, -0.038, -0.01)], [0.0068, 0.0062, 0.001], (1, 0, 0), 0.9), CLAW, bone, fuse=False, mirror=True, surface="shell")
    # its own tail: thin, down behind and up again in a hook, out to +X
    b.add("tail", tube([(0, 0.27, 0.45), (0.05, 0.36, 0.36), (0.12, 0.44, 0.245), (0.2, 0.52, 0.19), (0.28, 0.57, 0.215), (0.31, 0.585, 0.29)], [0.03, 0.026, 0.0245, 0.0245, 0.0245, 0.026], seg=16), BLACK, "tail")


def add_coat(b):
    """Black over the back, the neck and the lower legs, dusk between, violet down the breast; every edge torn."""
    ax = lambda P: np.abs(P[:, 0])
    def back(P):
        y, z = P[:, 1], P[:, 2]; edge = np.interp(y, [-0.3, -0.25, -0.2, -0.13, 0.0, 0.12, 0.22, 0.3], [0.6, 0.53, 0.45, 0.42, 0.458, 0.468, 0.455, 0.4])
        return inside(edge + 0.007 * tri(y * 9) - z, 0.006) * (y > -0.33)
    b.paint(back, BLACK, on=["chest", "barrel", "rump", "withers", "neck", "shoulder", "haunch"])
    b.paint(lambda P: inside(P[:, 2] - np.where(P[:, 1] < 0, 0.2, 0.205) - 0.03 * tri(np.arctan2(P[:, 1] - np.where(P[:, 1] < 0, -0.2, 0.25), ax(P) - 0.088) * 3 / (2 * math.pi)), 0.006), BLACK, on=["fore", "hindleg", "lpaw", "ltoe", "hpaw", "htoe"])
    def breast(P):
        y, z = P[:, 1], P[:, 2]; w = np.interp(z, [0.3, 0.34, 0.4, 0.5, 0.58, 0.64], [0.0, 0.035, 0.064, 0.066, 0.06, 0.066]) + 0.008 * tri(z * 14)
        return inside(ax(P) - w, 0.005) * inside(y - np.interp(z, [0.3, 0.45, 0.55, 0.65], [-0.19, -0.2, -0.26, -0.31]), 0.01) * (z > 0.28) * (z < 0.67)
    b.paint(breast, VIOLET, on=["chest", "neck", "shoulder", "barrel"])


def add_head(b):
    b.add("head", ell(H, HR), BLACK, "head")
    b.add("cheek", ell(H + (0.036, -0.014, -0.034), (0.054, 0.066, 0.046)), BLACK, "head", mirror=True)
    b.add("muzzle", ell(H + (0, -0.094, -0.036), (0.046, 0.052, 0.036)), VIOLET, "head")
    b.add("chin", ell(H + (0, -0.09, -0.062), (0.034, 0.044, 0.022)), VIOLET, "head")
    b.add("bridge", tube([H + (0, -0.075, 0.032), H + (0, -0.105, 0.0), H + (0, -0.132, -0.022)], [0.028, 0.024, 0.0185], seg=14), RED, "head")
    # ears like blades, hollow to the front and a little out
    P = [(0.05, -0.325, 0.742), (0.066, -0.318, 0.805), (0.076, -0.312, 0.87), (0.081, -0.306, 0.94), (0.082, -0.302, 0.995)]
    b.add("ear", blade(P, [0.046, 0.044, 0.034, 0.0185, 0.0035], (0.42, 1, 0), 0.5), BLACK, "ear{s}", mirror=True)


def add_face(b, tree):
    at = front_of(tree, H[1] + 0.008, 0.1); z = H[2]; st = dict(fuse=False)
    # the lower face, violet from the muzzle back over the jaw
    low = [(0.0, -0.02), (0.03, -0.024), (0.05, -0.044), (0.078, -0.044), (0.102, -0.036), (0.1, -0.06), (0.08, -0.078), (0.045, -0.092), (0.0, -0.096)]
    b.add("jaw", cutout(at, [(x, z + v) for x, v in low] + [(-x, z + v) for x, v in low[-2:0:-1]], 0.0024, 0.01, 0.018), VIOLET, "head", **st)
    # the mask: from the nose over the eyes to a point by each ear, three tongues burning up from its brow
    m = [(0.0, -0.032), (0.016, -0.03), (0.024, -0.016), (0.05, -0.019), (0.074, -0.028), (0.092, -0.034), (0.09, -0.02), (0.112, -0.022), (0.104, 0.0), (0.128, 0.026), (0.1, 0.028), (0.108, 0.052), (0.078, 0.036), (0.058, 0.04), (0.062, 0.062), (0.046, 0.082), (0.044, 0.058), (0.03, 0.044), (0.018, 0.034), (0.013, 0.05), (0.019, 0.07), (0.005, 0.098), (0.004, 0.07), (0.0, 0.052)]
    b.add("mask", cutout(at, [(x, z + v) for x, v in m] + [(-x, z + v) for x, v in m[-2:0:-1]], 0.0044, 0.012, 0.016), RED, "head", **st)
    b.add("nose", cutout(at, [(0.0, z - 0.034), (0.013, z - 0.021), (0.008, z - 0.014), (-0.008, z - 0.014), (-0.013, z - 0.021)], 0.0066, 0.012, 0.012), INK, "head", **st)
    line(b, at, "mouth", [(-0.052, z - 0.062), (-0.032, z - 0.054), (-0.012, z - 0.056), (0.0, z - 0.047), (0.012, z - 0.056), (0.032, z - 0.054), (0.052, z - 0.062)], 0.0031, INK, "head", 0.0055, n=24)
    for s in (1, -1):
        line(b, at, f"fold{s}", [(s * 0.02, z + 0.002), (s * 0.03, z + 0.02), (s * 0.028, z + 0.036)], 0.003, RED2, "head", 0.0064)
        n = np.array([s * 0.4, -0.92, 0.0]); side = np.array([0.92 * s, 0.4, 0]); c = np.array([0, -0.33, 0])
        ear = caster(tree, lambda u, v, n=unit(*n), side=unit(*side), s=s: (np.array([s * np.interp(v, [0.742, 0.805, 0.87, 0.94, 0.995], [0.05, 0.066, 0.076, 0.081, 0.082]), np.interp(v, [0.742, 0.995], [-0.325, -0.302]), v]) + side * u + n * 0.12, -n))
        b.add(f"earin{s}", cutout(ear, [(0.0, 0.962), (0.012, 0.92), (0.0225, 0.86), (0.028, 0.81), (0.024, 0.782), (0.0, 0.79), (-0.02, 0.79), (-0.024, 0.815), (-0.017, 0.87), (-0.008, 0.93)], 0.003, 0.009, 0.02), VIOLET, "ear" + ("R" if s > 0 else "L"), **st)


SPINE = spline([(0, -0.315, 0.69), (0, -0.262, 0.6), (0, -0.2, 0.5), (0, -0.1, 0.44), (0, 0.02, 0.43), (0, 0.14, 0.44), (0, 0.24, 0.44)], n=200)


def add_moons(b, tree):
    """A line of crescents down each side of the spine, small at the nape, full over the shoulder, small at the rump."""
    T = np.gradient(SPINE, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); U = np.array([np.cross(t, (1.0, 0, 0)) for t in T]); U *= np.sign(U[:, 2:3] + 1e-9)
    for i, (j, r, lean) in enumerate(((22, 0.021, 48), (45, 0.026, 46), (68, 0.031, 42), (92, 0.036, 41), (115, 0.038, 41), (137, 0.034, 41), (156, 0.03, 41), (173, 0.025, 40), (188, 0.021, 38))):
        q = math.radians(lean)
        for s in (1, -1):
            n = U[j] * math.cos(q) + np.array([s, 0, 0]) * math.sin(q); w = np.cross(T[j], n) * 1.0; w = w if w @ U[j] > 0 else -w              # w: up toward the spine
            at = caster(tree, lambda u, v, j=j, n=n, w=w: (SPINE[j] + T[j] * u + w * v + n * 0.26, -n))
            def moon(k_):
                a = np.radians(np.linspace(62, 318, 21)); o = [(r * k_ * math.cos(t), r * k_ * math.sin(t)) for t in a]; g = r * 0.8 / k_ ** 0.7; c = 0.4 * r
                e = [(c + g * math.cos(t), g * math.sin(t)) for t in np.radians(np.linspace(292, 88, 15))]; return [(x - 0.1 * r, y) for x, y in o + e]
            f = lambda u, v, l, at=at, g=0.35: at(np.asarray(u) * math.cos(g) + np.asarray(v) * math.sin(g), np.asarray(v) * math.cos(g) - np.asarray(u) * math.sin(g), l)
            b.add(f"moonedge{i}{s}", cutout(f, moon(1.17), 0.0022, 0.009, 0.014), EDGE, "body", fuse=False, glow=EDGE)
            b.add(f"moon{i}{s}", cutout(f, moon(0.98), 0.0048, 0.009, 0.014), GOLD, "body", fuse=False, glow=GLOW)


# ---- the shadow tails --------------------------------------------------------------------------------------------------------------
D, Z = unit(0.64, 0.77, 0), np.array([0, 0, 1.0])
SIDE = np.cross(D, Z)


def shade(b, name, pts, radii, stops, bone="tail", n=44, seg=12, flat=0.8, part=None, **kw):
    """A tail of shadow in the plane that runs back and out: a thick strand whose colour thins along it."""
    L = spline(pts, n=n); t = np.linspace(0, 1, n); R = np.interp(t, np.linspace(0, 1, len(radii)), radii)
    if part is not None:
        g = (t >= part[0] - 1e-9) & (t <= part[1] + 1e-9); L, t, R = L[g], t[g], R[g]
    V, F = tube(L, R, seg=seg, per=1); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1); V = V - np.outer(((V - L[j]) @ SIDE) * (1 - flat), SIDE)
    T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); up = np.cross(SIDE, T); u = ((V - L[j]) * up[j]).sum(1) / np.maximum(R[j], 1e-3)
    C = ramp(t[j], stops) * (1 + 0.34 * np.clip(u, -1, 1) * np.sin(6 * t[j] + 2.2 * u))[:, None]
    b.add(name, outward((V, F)), None, bone, tint=np.clip(C, 0, 1), fuse=False, surface="skin", **kw)
    return L, R, T


def add_shadows(b):
    o = np.array([0.0, 0.262, 0.455]); at = lambda s, z, q=0.0: o + D * s + Z * (z - 0.455) + SIDE * q
    A = [at(0.0, 0.455), at(0.07, 0.41, 0.006), at(0.15, 0.4, 0.012), at(0.205, 0.45, 0.014), at(0.18, 0.54, 0.012), at(0.11, 0.6, 0.01), at(0.03, 0.655, 0.008), at(0.0, 0.74, 0.006), at(0.05, 0.808, 0.006), at(0.125, 0.808, 0.008), at(0.165, 0.76, 0.01)]
    B = [at(0.02, 0.43, -0.012), at(0.1, 0.355, -0.016), at(0.2, 0.33, -0.018), at(0.3, 0.37, -0.018), at(0.33, 0.46, -0.016), at(0.285, 0.545, -0.014), at(0.255, 0.63, -0.012), at(0.3, 0.7, -0.01), at(0.375, 0.7, -0.01), at(0.415, 0.645, -0.01)]
    a = shade(b, "shadow", A, [0.02, 0.026, 0.03, 0.032, 0.033, 0.034, 0.038, 0.042, 0.043, 0.042, 0.039], [(0, BLACK), (0.14, SHADE2), (0.3, MIST), (0.45, SHADE2), (0.62, SHADE), (0.86, SHADE), (1, SHADE2)])
    v = [(0, BLACK), (0.2, SHADE), (0.45, SHADE2), (0.6, "#4B3268"), (0.74, LILAC), (0.84, LIGHT), (1, LIGHT2)]; R = [0.024, 0.029, 0.032, 0.034, 0.036, 0.038, 0.041, 0.044, 0.045, 0.045]
    c = shade(b, "echo", B, R, v, part=(0, 0.72)); shade(b, "echolight", B, R, v, part=(0.72 - 1.0 / 43, 1), glow=(0.45, 0.3, 0.7))
    # the wisps that part from them
    def wisp(name, pts, w, cols, **kw):
        V, F = lick(spline(pts, n=7), np.array([0.5, 0.85, 1.0, 0.9, 0.62, 0.32, 0.03]) * w, SIDE, 0.7); q = V @ D * 0 + ((V[:, None] - spline(pts, n=30)[None]) ** 2).sum(2).argmin(1) / 29
        b.add(name, (V, F), None, "tail", tint=ramp(q, [(0, cols[0]), (0.5, cols[1]), (1, cols[2])]), fuse=False, surface="skin", **kw)
    # each leaves along its curl's outer side, keeps close by it, and parts at its end
    for tag, (P, W, T), rows in (("a", a, ((0.13, 0.36, -1, 0.022, (SHADE2, MIST, MIST)), (0.7, 0.92, 1, 0.022, (SHADE, SHADE, SHADE2)), (0.52, 0.72, 1, 0.019, (SHADE, SHADE2, SHADE2)))),
                                 ("b", c, ((0.34, 0.56, -1, 0.022, (SHADE2, SHADE2, MIST)), (0.2, 0.4, -1, 0.018, (SHADE, SHADE2, SHADE2))))):
        m = len(P) - 1
        for i, (t0, t1, s, w, cols) in enumerate(rows):
            Q = []
            for f, off in ((0, 0.62), (0.3, 0.98), (0.62, 1.28), (0.86, 1.75), (1.0, 2.35)):
                j = int((t0 + (t1 - t0) * f) * m); up = np.cross(SIDE, T[j]) * s; Q.append(P[j] + up * W[j] * off)
            wisp(f"wisp{tag}{i}", Q, w, cols)
    Q = [at(0.262, 0.655, -0.012), at(0.272, 0.72, -0.012), at(0.33, 0.765, -0.012), at(0.4, 0.772, -0.012), at(0.452, 0.745, -0.012)]
    wisp("flare", Q, 0.023, ("#5F3F8A", LILAC, LIGHT), glow=(0.45, 0.3, 0.7))


EYE = [(-1.0, -0.5), (-0.6, 0.0), (-0.05, 0.36), (0.5, 0.66), (1.0, 0.92), (0.95, 0.3), (0.7, -0.3), (0.2, -0.72), (-0.45, -0.8)]


def look(u, v):
    r = np.hypot(u, v); c = np.tile(srgb("#FBF6FF"), (len(u), 1)); c[r > 0.7] = srgb("#D9C6EE")
    c[np.hypot((u + 0.02) / 0.17, (v + 0.05) / 0.62) < 1] = srgb("#2A1238")
    return c


def umbrapard(src, out):
    k = Kit(src, coat="fur"); b = Bird(k, SCALE)
    add_body(b)
    trunk = b.skin(0.008); add_moons(b, trunk)
    add_head(b); add_face(b, b.skin(0.008)); add_coat(b); add_shadows(b)

    build_worn(b, ("moon",), voxel=0.008, smooth=4, band=0.005, wband=0.03)
    E = eyes_at(b, 0.047, H[2] + 0.008, 27)
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.0325 * SCALE, 0.0285 * SCALE), EYE, look, RED, INK, rimwide=1.26, line=0.24, lift=0.0032, rings=30, segs=96))
    k.export(out)


if __name__ == "__main__":
    umbrapard(*args())
