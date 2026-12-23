# Bouffalanx (No. 2626 of our own, grown from Bouffalant) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/bouffalanx.py -- <the export's Bouffalanx.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2626-Bouffalanx.jpg) and its three-view sheet: Bouffalant grown to a
# mountain: the afro is now a mane, the new thing, that swallows its head, its neck and its shoulders, runs down its back in
# points and hangs under its chin to its knees; a scowling face looks out of it between two long ears; grey horns sweep out,
# down and up again on either side; a bare brown hide caked with dried mud, dark shag over cloven hooves.
# The mane is a mesh of its own, at a coarser grain; its fore part goes with the head, its hind part with the body.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spread, spline, tri, frames, boxy, outward, sibling, args

gl = sibling("glacirune"); Bird, ramp = gl.Bird, gl.ramp
lick = sibling("kirinine").lick
steady, lay_eyes = sibling("tripluma").steady, sibling("pincerex").lay_eyes
painted = sibling("dryadeon").painted

HIDE, HIDELT, HIDEDK, MUD = "#745D48", "#887056", "#4B3A2B", "#524234"
FACE, FACELT, MUZZLE, MUZZLELT = "#6F5742", "#866B53", "#574D44", "#726860"
MANE, MANELT, MANEDK = "#44332A", "#574338", "#2A1F18"
HORN, HORNLT, HORNDK = "#605B52", "#7F7A70", "#3A3630"
HOOF, HOOFDK, EARIN, INK = "#594B3E", "#3A3027", "#70503F", "#140D0A"

FC = np.array([0, -0.452, 0.405])                                       # the middle of the face


# ==== the body =============================================================================================================
def add_body(b):
    b.add("barrel", ell((0, 0.05, 0.378), (0.158, 0.25, 0.165), deform=boxy(2.2)), HIDE, "body")
    b.add("withers", ell((0, -0.13, 0.42), (0.155, 0.16, 0.17)), HIDE, "body")
    b.add("rump", ell((0, 0.2, 0.392), (0.142, 0.115, 0.135)), HIDE, "body")
    b.add("sheath", ell((0, 0.13, 0.222), (0.035, 0.05, 0.03)), HIDE, "body")
    # fore legs: a heavy shoulder, a short bent shin, shag, a cloven hoof
    b.add("shoulder", ell((0.118, -0.18, 0.325), (0.076, 0.1, 0.135), rot=(6, 0, 0)), HIDE, "leg{s}", mirror=True)
    b.add("fore", tube([(0.124, -0.185, 0.27), (0.13, -0.208, 0.19), (0.132, -0.192, 0.12), (0.133, -0.196, 0.075)], [0.071, 0.056, 0.05, 0.05]), HIDE, "leg{s}", mirror=True)
    b.add("shag", tube([(0.132, -0.193, 0.15), (0.133, -0.193, 0.112), (0.133, -0.197, 0.075)], [0.051, 0.062, 0.062]), MANE, "leg{s}", mirror=True)
    # hind legs: a great thigh, a hock thrown back
    b.add("thigh", ell((0.112, 0.19, 0.335), (0.082, 0.112, 0.145), rot=(-10, 0, 0)), HIDE, "hind{s}", mirror=True)
    b.add("stifle", ell((0.122, 0.135, 0.265), (0.056, 0.062, 0.072)), HIDE, "hind{s}", mirror=True)
    b.add("hock", tube([(0.122, 0.185, 0.27), (0.126, 0.255, 0.19), (0.128, 0.253, 0.13), (0.129, 0.238, 0.072)], [0.066, 0.046, 0.041, 0.043]), HIDE, "hind{s}", mirror=True)
    b.add("hshag", tube([(0.129, 0.24, 0.105), (0.129, 0.236, 0.07)], [0.044, 0.05]), MANE, "hind{s}", mirror=True)
    for tag, bone, x, y, r in (("f", "leg{s}", 0.133, -0.203, 1.0), ("h", "hind{s}", 0.129, 0.228, 0.88)):
        for i, o in enumerate((-1, 1)):
            V, F = ell((x + o * 0.0265 * r, y - 0.012 * r, 0.03), (0.0285 * r, 0.056 * r, 0.036), rot=(0, 0, -7 * o), sub=3, deform=lambda V: np.stack([V[:, 0] * (1 - 0.16 * V[:, 2]), V[:, 1] * (1 - 0.2 * V[:, 2]) - 0.12 * np.clip(-V[:, 2], 0, 1), np.clip(V[:, 2], -0.82, 1)], 1))
            b.add(f"hoof{tag}{i}", outward((V, F)), None, bone, tint=ramp(V[:, 2] / 0.06, [(0, HOOFDK), (0.25, HOOF), (0.7, HOOF), (1, HOOFDK)]), fuse=False, mirror=True, surface="shell")

    b.paint(lambda P: 0.45 * smoothstep(0.46, 0.56, P[:, 2]), HIDELT, on=["barrel", "rump", "thigh"])
    b.paint(lambda P: 0.6 * smoothstep(0.3, 0.215, P[:, 2]) * inside(np.abs(P[:, 0]) - 0.105, 0.03), HIDEDK, on=["barrel", "thigh", "withers", "sheath", "stifle", "shoulder"])
    b.paint(lambda P: inside(P[:, 2] - 0.158 + 0.012 * tri(np.arctan2(P[:, 0] - np.sign(P[:, 0]) * 0.13, P[:, 1] + 0.19) * 1.4), 0.004) * (P[:, 1] < 0), MANE, on=["fore", "shag"])
    b.paint(lambda P: 0.55 * smoothstep(0.35, 0.95, np.sin(np.arctan2(P[:, 0] - np.sign(P[:, 0]) * 0.13, P[:, 1] - np.where(P[:, 1] < 0, -0.193, 0.238)) * 11 + P[:, 2] * 30)) * inside(P[:, 2] - 0.145, 0.02), MANEDK, on=["shag", "hshag"])
    # cakes of dried mud on the back, the ribs and the thighs
    def mud(P):
        x, y, z = P.T; q = np.sin(31 * y + 5 * z + 1.3) + np.sin(37 * z - 17 * y + 9 * x) + 0.8 * np.sin(63 * y + 41 * z + 2) + 0.55 * np.sin(97 * z - 71 * y + 30 * x)
        return smoothstep(1.02, 1.22, q + 0.9 * np.exp(-((y - 0.12) ** 2 + (z - 0.53) ** 2) / 0.008) + 0.5 * np.exp(-((y - 0.2) ** 2 + (z - 0.3) ** 2) / 0.02)) * (z > 0.17) * 0.85
    b.paint(mud, MUD, on=["barrel", "rump", "thigh", "hock", "stifle", "shoulder", "fore", "withers"])


def add_tail(b):
    P = [(0, 0.285, 0.475), (0.012, 0.32, 0.46), (0.028, 0.345, 0.405), (0.038, 0.348, 0.345)]
    b.add("tail", outward(tube(P, [0.027, 0.0215, 0.0175, 0.017], seg=12)), HIDE, "tail", fuse=False)
    e = np.array(P[-1])
    for i, (dx, dy, L) in enumerate(((0, 0, 0.13), (0.026, 0.004, 0.108), (-0.026, 0.002, 0.108), (0.004, 0.024, 0.1), (0.002, -0.024, 0.104))):
        b.add(f"brush{i}", lick([e + (0, 0, 0.022), e + (dx * 0.8, dy * 0.8, -L * 0.25), e + (dx * 1.1, dy * 1.1, -L * 0.62), e + (dx * 0.5, dy * 0.5 + 0.006, -L)], [0.013, 0.025, 0.019, 0.001], (0.4, 0.9, 0), 0.72), ("#3A2B22", MANE, MANE, "#3A2B22", MANE)[i], "tail", fuse=False)


# ==== the face =============================================================================================================
def add_face(b):
    f = lambda x, y, z: FC + np.array([x, y, z])
    b.add("skull", ell(f(0, 0.05, 0.02), (0.083, 0.085, 0.078)), FACE, "head")
    b.add("long", tube([f(0, 0.0, 0.028), f(0, -0.05, -0.018), f(0, -0.088, -0.058)], [0.067, 0.058, 0.05]), FACE, "head")
    b.add("cheek", ell(f(0.05, 0.03, -0.028), (0.036, 0.062, 0.052)), FACE, "head", mirror=True)
    b.add("nosepad", ell(f(0, -0.108, -0.06), (0.061, 0.032, 0.036), rot=(-24, 0, 0), deform=boxy(2.5)), MUZZLE, "head")
    b.add("chin", ell(f(0, -0.078, -0.096), (0.047, 0.043, 0.025)), FACE, "head")
    b.add("brow", tube([f(0.079, -0.012, 0.058), f(0.056, -0.043, 0.053), f(0.024, -0.057, 0.03)], [0.0155, 0.0185, 0.0135]), FACELT, "head", mirror=True)
    b.paint(lambda P: 0.6 * inside(np.abs(P[:, 0]) - 0.024, 0.012) * (P[:, 1] < FC[1] - 0.03) * (P[:, 2] > FC[2] - 0.03), FACELT, on=["long", "skull"])
    b.paint(lambda P: 0.7 * inside(FC[2] - 0.04 - P[:, 2], 0.008) * (P[:, 1] < FC[1] - 0.105), MUZZLELT, on=["nosepad"])
    # the hard mouth, turned down at its ends
    def lips(P):
        z = P[:, 2] - (FC[2] - 0.0885 - 6.0 * P[:, 0] ** 2); return inside(np.abs(z) - 0.0045, 0.002) * (np.abs(P[:, 0]) < 0.053) * (P[:, 1] < FC[1] - 0.05)
    b.paint(lips, INK, on=["nosepad", "chin", "long"])
    b.add("nostril", outward(ell(f(0.0315, -0.1335, -0.055), (0.0125, 0.0075, 0.0145), rot=(-20, 30, 22), sub=2)), INK, "head", fuse=False, mirror=True)
    # ears, long and level under the horns
    L = [f(0.072, 0.024, 0.036), f(0.112, -0.012, 0.03), f(0.152, -0.034, 0.008), f(0.184, -0.04, -0.018)]
    P = spline(L, n=17); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); face = unit(0.15, -0.92, -0.32); N = face - T * (T @ face)[:, None]; N /= np.linalg.norm(N, axis=1, keepdims=True); S_ = np.cross(N, T); W = np.interp(np.linspace(0, 1, 17), [0, 0.25, 0.55, 0.85, 1], [0.017, 0.031, 0.032, 0.015, 0.001])
    def at(u, v):
        i = np.rint(v * 16).astype(int); a = 2 * u - 1
        return P[i] + S_[i] * (a * W[i])[..., None] - N[i] * (0.55 * W[i] * (1 - a * a))[..., None]
    c1, c2, c3 = srgb(FACE), srgb(EARIN), srgb(HIDEDK)
    inner = lambda u, v: np.where((np.abs(2 * u - 1) < 0.7)[:, None] & (v < 0.86)[:, None], c2 * (1 - 0.35 * (np.abs(2 * u - 1) < 0.25))[:, None], c1)
    probe = np.cross(at(np.array([[1.0]]), np.array([[0.5]])) - at(np.array([[0.0]]), np.array([[0.5]])), at(np.array([[0.5]]), np.array([[0.6]])) - at(np.array([[0.5]]), np.array([[0.4]])))[0, 0]
    fr, bk = (inner, lambda u, v: np.tile(c3, (len(u), 1))); fr, bk = (fr, bk) if probe @ N[8] > 0 else (bk, fr)
    painted(b, "ear", at, 13, 17, 0.011, fr, bk, "head", mirror=True, surface="fur")


def add_horns(b):
    """Out of the mane's sides, a little down, and round to the sky: ringed and cracked near the root, smooth at the point."""
    P = spline([(0.085, -0.355, 0.478), (0.155, -0.395, 0.452), (0.228, -0.432, 0.428), (0.292, -0.445, 0.448), (0.323, -0.436, 0.522), (0.313, -0.42, 0.602), (0.288, -0.412, 0.668)], n=61)
    t = np.linspace(0, 1, 61); R = np.interp(t, [0, 0.12, 0.4, 0.62, 0.82, 0.95, 1], [0.047, 0.053, 0.049, 0.04, 0.0245, 0.009, 0.0012]); R = R * (1 + 0.02 * np.sin(t * 70 + 1.5 * np.sin(t * 9)) * (t < 0.65))
    V, F = tube(P, R, seg=18, per=1); j = ((V[:, None] - P[None]) ** 2).sum(2).argmin(1); q = t[j]; o = V - P[j]; o /= np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9)
    C = ramp(q, [(0, HORNDK), (0.12, HORN), (0.7, HORN), (1, HORNDK)]); up = smoothstep(0.1, 0.95, o @ unit(0.1, -0.35, 0.9))[:, None] * 0.6; C = C * (1 - up) + srgb(HORNLT) * up
    C *= (1 - 0.22 * smoothstep(0.55, 0.95, np.sin(o @ unit(0.4, 0.3, 0.8) * 7 + q * 26 + 2 * np.sin(q * 41))) * (q < 0.72))[:, None]
    b.add("horn", outward((V, F)), None, "head", tint=C, fuse=False, mirror=True, surface="shell")


# ==== the mane =============================================================================================================
AC, AR = np.array([0, -0.292, 0.572]), np.array([0.212, 0.186, 0.186])       # the afro
BC, BR = np.array([0, -0.33, 0.325]), np.array([0.158, 0.125, 0.12])          # the beard


def add_mane(b):
    """The mane as curls run together: a dome over the head, a mantle over the shoulders and a beard, their clefts dark."""
    K, seed = [], np.random.RandomState(8)
    b.add("afro", ell(AC, AR * 0.93), MANE, "head"); b.add("mantle", ell((0, -0.1, 0.515), (0.178, 0.185, 0.18), rot=(-14, 0, 0)), MANE, "body"); b.add("beard", ell(BC, BR * 0.93), MANE, "head")
    b.add("ruff", ell((0, -0.24, 0.415), (0.19, 0.14, 0.17)), MANE, "head")
    def curl(c, r):
        K.append((np.array(c), r)); i = len(K); b.add(f"curl{i}", ell(c, (r, r, r * 0.95), sub=2), MANE, "head" if c[1] < -0.2 else "body")
    clear = lambda p: not (abs(p[0]) < 0.115 and p[1] < -0.36 and p[2] < 0.5)          # the face looks out
    for d in spread(84, 0.4):
        d = unit(*(d + seed.normal(size=3) * 0.13)); r = 0.05 * seed.choice([0.6, 0.8, 1.05, 1.45]); p = AC + d * (AR * 0.98 - r * 0.38)
        if d[2] > -0.62 and p[1] < -0.1 and clear(p):
            curl(p, r)
    for d in spread(54, 1.1):
        d = unit(*(d + seed.normal(size=3) * 0.13)); r = 0.042 * seed.choice([0.65, 0.9, 1.3]); p = BC + d * (BR * 0.98 - r * 0.38)
        if p[1] < -0.2 and p[2] < 0.42 and not (abs(p[0]) < 0.105 and p[1] < -0.36 and p[2] > 0.33):
            curl(p, r)
    for d in spread(76, 2.0):
        d = unit(*(d + seed.normal(size=3) * 0.13)); r = 0.048 * seed.choice([0.65, 0.9, 1.35]); p = np.array([0, -0.1, 0.515]) + d * (np.array([0.18, 0.188, 0.183]) - r * 0.38)
        if p[1] > -0.2 and p[1] < 0.03 and p[2] > 0.36 + 0.55 * max(p[1] + 0.12, 0):
            curl(p, r)
    # a forelock comes down between the eyes
    for c, r in (((0, -0.462, 0.508), 0.044), ((0.044, -0.452, 0.515), 0.038), ((-0.044, -0.452, 0.515), 0.038), ((0.004, -0.5, 0.482), 0.036), ((0.0, -0.519, 0.458), 0.023), ((0.028, -0.503, 0.478), 0.024), ((-0.026, -0.503, 0.476), 0.024), ((0.082, -0.43, 0.51), 0.04), ((-0.082, -0.43, 0.51), 0.04)):
        curl(c, r)
    Q, Rr = np.array([c for c, _ in K]), np.array([r for _, r in K])
    def folds(P):
        D = np.sort(np.linalg.norm(P[:, None] - Q[None], axis=2) - Rr[None], axis=1); return smoothstep(0.011, 0.001, D[:, 1] - D[:, 0]) * smoothstep(0.03, 0.01, D[:, 0])
    b.paint(lambda P: 0.55 * folds(P), MANEDK)
    b.paint(lambda P: 0.6 * smoothstep(0.55, 0.74, P[:, 2]) * (1 - folds(P)), MANELT)
    b.paint(lambda P: 0.8 * smoothstep(0.42, 0.27, P[:, 2]), MANEDK)
    b.paint(lambda P: 0.6 * smoothstep(0.09, 0.03, np.linalg.norm((P - (FC + (0, 0.03, 0.03))) / (1.15, 1, 1), axis=1) - 0.045), MANEDK)
    # the points it ends in: over the back and the shoulders, and under the breast
    n = 0
    def lock(p, d, L, w, up, colour, bone):
        nonlocal n
        p, d, up = np.array(p, float), unit(*d), np.array(up, float); up = unit(*(up - d * (up @ d)))
        V, F = lick([p - up * w * 0.5, p + d * L * 0.32 + up * w * 0.1, p + d * L * 0.7 + up * w * 0.05, p + d * L + up * w * 0.12], [w * 0.8, w, w * 0.62, 0.0015], up, 0.5)
        b.add(f"lock{n}", (V, F), None, bone, tint=ramp(np.clip((V - p) @ d / L, 0, 1), [(0, MANE), (0.5, colour), (1, colour)]), fuse=False, surface="fur"); n += 1
    for a in np.linspace(-122, 122, 23):
        q = math.radians(a); x, u = math.sin(q), math.cos(q); y = 0.045 - 0.19 * (1 - u) * 0.62; z = 0.42 + 0.135 * u - (0.03 if abs(a) > 90 else 0)
        lock((0.163 * x, y - 0.02, z), (0.1 * x, 1.0 * max(u, 0) + 0.55, -0.34 - 0.75 * abs(x)), 0.118 + 0.022 * math.sin(a * 0.4), 0.043, (x, 0.25, u + 0.25), "#3A2B22", "body")
    for i, (x, y, L) in enumerate(((0, -0.35, 0.085), (0.052, -0.36, 0.075), (-0.052, -0.36, 0.072), (0.1, -0.33, 0.07), (-0.1, -0.33, 0.074), (0.028, -0.29, 0.075), (-0.03, -0.29, 0.07), (0.13, -0.27, 0.065), (-0.13, -0.27, 0.065), (0.08, -0.24, 0.07), (-0.08, -0.24, 0.07))):
        lock((x, y, 0.235 + 0.5 * abs(x) ** 1.4), (x * 1.2, 0.12, -1), L, 0.036, (x * 2, -1, 0), MANEDK, "head")


def eased(P, W, bi):
    """The mane's weights: the head's before the neck, the body's behind it."""
    m = smoothstep(-0.13, -0.37, P[:, 1]); W = np.zeros_like(W); W[:, bi["head"]] = m; W[:, bi["body"]] = 1 - m
    return W


EYE = [(-1.02, -0.42), (-0.4, 0.05), (0.3, 0.42), (0.95, 0.68), (1.02, 0.12), (0.62, -0.55), (0.0, -0.84), (-0.62, -0.8)]


def look(u, v):
    C = np.tile(srgb("#E6D8C0"), (len(u), 1)); C[np.hypot((u + 0.05) / 0.52, (v + 0.16) / 0.68) < 1] = srgb("#6A3F1E"); C[np.hypot((u + 0.05) / 0.3, (v + 0.16) / 0.44) < 1] = srgb(INK)
    C[np.hypot((u - 0.16) / 0.15, (v - 0.12) / 0.17) < 1] = 1.0
    return C


def bouffalanx(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); add_tail(b); add_face(b); add_horns(b)
    b.build(voxel=0.0092, smooth=4, band=0.006, wband=0.05)
    n = unit(0.6, -0.79, 0.14); p = FC + (0.055, -0.03, 0.028)
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.003), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0315, 0.0245), EYE, look, FACE, INK, rimwide=1.3, shut=1.0, line=0.26, rings=20, segs=72))
    add_mane(b); k.weigh = eased; b.build(voxel=0.0125, smooth=5, band=0.008, wband=0.1, name="mane")
    k.export(out)


if __name__ == "__main__":
    bouffalanx(*args())
