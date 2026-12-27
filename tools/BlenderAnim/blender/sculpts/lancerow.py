# Lancerow (No. 2022 of our own, grown from Fearow) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/lancerow.py -- <the export's Lancerow.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2022-Lancerow.jpg): Fearow stood up tall, its coat dulled to dun:
# a long thick neck in ragged feathers over a cream breast, a small glowering head behind a knobbed ring of shell from
# which a lance of a beak runs out half as long as the bird is tall, a crimson crest swept back over the head into three
# long plumes, great wings half open and hanging, tan at the arm, their long feathers near black and crossed by one pale
# bar, a dark fan of a tail, feathered thighs over long bare shanks and big clawed feet. Its back is laid with rows of
# feathers like tiles, dark at their roots. The cut eyes and the feet are Spearow's (spearow.py).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, smoothstep, ell, tube, blade, slab, loop, torus, ribbon, srgb, inside, tri, unit, axes, on_ell, spline, outward, sibling, args

sp = sibling("spearow_first")

TAN, LIGHT, BACK, CREAM = "#A98F64", "#C2AA84", "#85704C", "#E6DCB6"
DARK, DARK2, BAR = "#3A342B", "#2F2A23", "#DDD2AC"
RED, RED_DARK, BONE, SHELL = "#B42C44", "#8E2036", "#E0D2B6", "#D3C19C"
LEG, CLAW, INK = "#A68F79", "#7C6A58", "#1E1612"

H, HR = np.array([0, -0.165, 0.982]), np.array([0.082, 0.1, 0.078])
BEAK = unit(0, -0.9, -0.4)


def lock(base, d, length, w, t, up=(0, 0, 1.0), flick=0.12):
    """A soft feather point: a flat tapering tongue shaded smooth, its point flicked up by flick of its length."""
    base = np.array(base, float); d = unit(*d)
    a = np.cross(d, up); a /= np.linalg.norm(a)
    b = np.cross(a, d)
    if np.dot(b, up) < 0:
        b = -b
    V, m = [base - d * t * 0.6], 8
    for f, g in ((0.0, 0.75), (0.25, 1.0), (0.55, 0.8), (0.8, 0.42)):
        c = base + d * length * f + b * length * flick * f * f
        V += [c + a * w / 2 * g * math.cos(q) + b * t / 2 * g * math.sin(q) for q in np.linspace(0, 2 * math.pi, m, endpoint=False)]
    V.append(base + d * length + b * length * flick)
    F = [[0, 1 + (j + 1) % m, 1 + j] for j in range(m)]
    for i in range(3):
        F += [[1 + i * m + j, 1 + i * m + (j + 1) % m, 1 + (i + 1) * m + (j + 1) % m, 1 + (i + 1) * m + j] for j in range(m)]
    F += [[1 + 3 * m + j, 1 + 3 * m + (j + 1) % m, len(V) - 1] for j in range(m)]
    return outward((np.array(V), F))


def skin(k, names, axis):
    """How far the body reaches: skin(th, z) is the place on the named parts' outside at the height z, th round from the back."""
    trees = [BVHTree.FromPolygons(np.asarray(p["V"]).tolist(), p["F"]) for p in k.parts if p["name"] in names]
    def at(th, z):
        d = np.array([math.sin(th), math.cos(th), 0.0]); c = np.array([axis[0], axis[1], z])
        far = [h[3] for h in (t.ray_cast(Vector(c + d * 0.6), Vector(-d)) for t in trees) if h[0] is not None]
        return c + d * (0.6 - min(far) if far else 0.02), d
    return at


def tiles(k, name, at, z, length, count, arc, bone, root, colour, tip, turn=0.0, lift=(0.002, 0.021), thick=0.0045, valley=0.66, nu=9, nv=8, mirror=False):
    """
    A row of feathers laid like tiles on a skin: one closed sheet from the height z down, `arc` degrees round the back,
    its lower edge cut into `count` round points that stand a little off, dark at the roots and pale at the tips.
    """
    m = count * (nu - 1) + 1
    u = np.linspace(-1, 1, m); f = np.linspace(0, count, m); q = 2 * np.abs(f - np.floor(f) - 0.5); q[-1] = 1.0            # 1 between two feathers, 0 on a shaft
    L = length * (valley + (1 - valley) * (1 - q ** 1.9)) * (1 - 0.25 * u ** 4)
    v = np.linspace(0, 1, nv)
    P, N = np.zeros((m, nv, 3)), np.zeros((m, nv, 3))
    for i in range(m):
        th = math.radians(turn + arc / 2 * u[i])
        for j in range(nv):
            p, d = at(th, z - L[i] * v[j])
            P[i, j], N[i, j] = p + d * (lift[0] + (lift[1] - lift[0]) * v[j] ** 1.3 + 0.004 * (1 - q[i] ** 2) * v[j]), d
    h = thick * np.interp(v, [0, 0.7, 1], [1.0, 1.0, 0.45])[None, :, None]
    V = np.vstack([(P + N * h).reshape(-1, 3), (P - N * h).reshape(-1, 3)]); o = m * nv; g = lambda i, j: i * nv + j; F = []
    for i in range(m - 1):
        for j in range(nv - 1):
            F += [[g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1)], [o + g(i, j), o + g(i, j + 1), o + g(i + 1, j + 1), o + g(i + 1, j)]]
        F += [[g(i, 0), o + g(i, 0), o + g(i + 1, 0), g(i + 1, 0)], [g(i, nv - 1), g(i + 1, nv - 1), o + g(i + 1, nv - 1), o + g(i, nv - 1)]]
    for j in range(nv - 1):
        F += [[g(0, j), g(0, j + 1), o + g(0, j + 1), o + g(0, j)], [g(m - 1, j), o + g(m - 1, j), o + g(m - 1, j + 1), g(m - 1, j + 1)]]
    w = np.tile(v, m); e = np.repeat(q, nv)
    c0, c1, c2 = srgb(root), srgb(colour), srgb(tip)
    a, b = smoothstep(0.3, 0.62, w)[:, None], smoothstep(0.72, 0.95, w)[:, None]
    C = (c0 * (1 - a) + c1 * a) * (1 - b) + c2 * b
    dark = (0.75 * smoothstep(0.8, 1.0, e) * smoothstep(0.35, 0.6, w))[:, None]
    C = C * (1 - dark) + c0 * dark
    k.add(name, outward((V, F)), np.vstack([C, C]), bone, fuse=False, mirror=mirror)


# --- the wings: each a hanging fan in one upright plane, swept so that its face looks half out, half ahead ---------------
SHOULDER = np.array([0.115, -0.05, 0.64])
EX, EZ = unit(0.86, 0.5, 0), np.array([0, 0, 1.0])
WRIST = (0.24, 0.185)                      # in the wing's plane: out from the shoulder, and up


def quill(root, ang, length, w, f0=0.0, f1=1.0, seg=7):
    """A long feather in the wing's plane from root, ang degrees out from straight down, its end rounded to a point;
    f0 and f1 cut a piece of it across (the bar)."""
    a = math.radians(ang)
    d, s = np.array([math.sin(a), -math.cos(a)]), np.array([math.cos(a), math.sin(a)])
    half = lambda f: w / 2 * (0.72 + 0.28 * min(f / 0.35, 1.0)) * (1.0 if f < 0.72 else math.sqrt(max(1 - ((f - 0.72) / 0.28) ** 2, 0)) * 0.94 + 0.06)
    fs = np.unique(np.concatenate([[f0, f1], [f for f in (0.35, 0.72, 0.82, 0.9, 0.96) if f0 < f < f1]]))
    r = np.array(root)
    return [tuple(r + d * length * f + s * half(f)) for f in fs] + [tuple(r + d * length * f - s * half(f)) for f in fs[::-1]]


def bar(root, ang, length, w, deep=0.036):
    """Where the wing's one pale bar crosses a feather: the feather's two edges cut by the bar's line, so that the bar
    runs on from feather to feather without a step."""
    a = math.radians(ang)
    d, s, r = np.array([math.sin(a), -math.cos(a)]), np.array([math.cos(a), math.sin(a)]), np.array(root)
    line = lambda x: np.interp(x, [-0.1, 0.0, 0.24, 0.42], [-0.21, -0.17, -0.068, -0.13])
    def cross(side, drop):
        f = np.linspace(0, length, 400)
        q = r + d * f[:, None] + s * side * w / 2
        return tuple(q[np.argmin(np.abs(q[:, 1] - line(q[:, 0]) + drop))])
    return [cross(-1, 0), cross(1, 0), cross(1, deep), cross(-1, deep)]


def wing(k):
    n = np.cross(EX, EZ)
    def plate(name, outline, colour, thick, off=0.0):
        k.add(name, slab(outline, SHOULDER + n * off, EX, EZ, thick), colour, "wing{s}", fuse=False, mirror=True)
    W = np.array(WRIST)
    # (root, angle out from straight down, length, where the bar crosses it)
    feathers = [(W * 0.18 + (0, -0.02), -4, 0.23), (W * 0.36 + (0, -0.02), -3, 0.27), (W * 0.54 + (0, -0.02), -1, 0.32),
                (W * 0.72 + (0, -0.02), 0, 0.39), (W * 0.88 + (0, -0.015), 2, 0.46), (W + (-0.004, -0.01), 4.5, 0.53),
                (W + (0.012, -0.005), 7.5, 0.58), (W + (0.024, -0.005), 11, 0.58), (W + (0.034, -0.01), 15, 0.53)]
    for i, (r0, ang, L) in enumerate(feathers):
        off = 0.004 if i % 2 else -0.004
        plate(f"quill{i}", quill(r0, ang, L, 0.066), DARK if i % 2 else DARK2, 0.02, off)
        plate(f"bar{i}", bar(r0, ang, L, 0.0665), BAR, 0.026, off)
    # the coverts: tan points over the roots of the long feathers, a longer row and a shorter one over it
    for i, f in enumerate(np.linspace(0.05, 1.06, 9)):
        plate(f"covert{i}", quill(W * f + (0.0, -0.02), -3 + 12 * f ** 2, 0.17 + 0.06 * f, 0.066), BACK if i % 2 else TAN, 0.034,
              0.003 if i % 2 else -0.003)
    for i, f in enumerate(np.linspace(0.05, 1.04, 8)):
        plate(f"lesser{i}", quill(W * f + (0.0, -0.012), -3 + 10 * f ** 2, 0.105 + 0.03 * f, 0.07), TAN if i % 2 else LIGHT, 0.05,
              0.003 if i % 2 else -0.003)
    # the arm: a thick rounded leading edge from the breast up to the wrist, grown out of the body
    at = lambda a, b: SHOULDER + EX * a + EZ * b
    k.add("arm", tube([at(-0.05, -0.05), at(0.05, 0.0), at(0.15, 0.09), at(0.225, 0.175), at(0.255, 0.178), at(0.272, 0.13)],
                      [0.06, 0.05, 0.041, 0.036, 0.032, 0.026]), TAN, "wing{s}", mirror=True)


def lancerow(src, out):
    k = Kit(src, coat="fur")

    # --- the body: upright, the breast forward, the long neck thick with feathers ------------------------------------------
    k.add("body", ell((0, 0.03, 0.48), (0.118, 0.13, 0.19), rot=(-20, 0, 0)), TAN, "body")
    k.add("breast", ell((0, -0.05, 0.56), (0.112, 0.112, 0.14), rot=(-10, 0, 0)), TAN, "body")
    k.add("belly", ell((0, -0.034, 0.495), (0.115, 0.118, 0.17), rot=(-14, 0, 0)), TAN, "body")
    k.add("back", ell((0, 0.05, 0.6), (0.105, 0.085, 0.11)), TAN, "body")
    k.add("neck", tube([(0, -0.03, 0.62), (0, -0.07, 0.725), (0, -0.092, 0.82), (0, -0.115, 0.9), (0, -0.14, 0.96)], [0.1, 0.08, 0.068, 0.066, 0.068]), LIGHT, "head")
    k.add("head", ell(H, HR), LIGHT, "head")

    # brown down the back of the neck, cream on the breast under a ragged hem of the neck's feathers
    k.paint(lambda P: inside((-P[:, 1] - 0.062 - 0.27 * np.clip(P[:, 2] - 0.72, 0, 0.28)) + 0.012 * tri(P[:, 2] * 16), 0.006) * (P[:, 2] > 0.6),
            BACK, on=["neck", "head"])
    def cream(P):
        th = np.arctan2(P[:, 0], -(P[:, 1] - 0.03))
        top = 0.625 - 0.03 * np.abs(tri(th * 2.4)) - 0.05 * np.abs(th)
        side = 1.0 - 0.9 * np.clip((0.46 - P[:, 2]) / 0.2, 0, 1) + 0.06 * tri(P[:, 2] * 20)
        return inside(P[:, 2] - top, 0.004) * inside(np.abs(th) - side, 0.012) * (P[:, 2] > 0.33)
    k.paint(cream, CREAM, on=["body", "breast", "belly", "neck"])
    n = 0
    for z, R, L, w, count, colour in ((0.665, 0.1, 0.11, 0.062, 11, LIGHT), (0.765, 0.08, 0.105, 0.058, 8, LIGHT)):
        for i in range(count):
            th = (i - (count - 1) / 2) * (2 * math.pi / count)
            d0 = np.array([math.sin(th), -math.cos(th), 0])
            c = np.array([0, -0.045 - 0.4 * (z - 0.665), z])
            back = abs(th) > 1.5
            k.add(f"hem{n}", lock(c + d0 * R * 0.93, (d0[0] * 0.35, d0[1] * 0.35, -1), L, w, 0.026, up=d0), BACK if back else colour,
                  "body" if z < 0.7 else "head", fuse=False)
            n += 1
    # the shag of the nape, standing out behind
    for i, (x, z, y) in enumerate(((0.032, 0.985, -0.092), (-0.032, 0.965, -0.09), (0.0, 0.935, -0.07), (0.045, 0.9, -0.07), (-0.045, 0.875, -0.062), (0.01, 0.85, -0.04),
                                   (0.045, 0.805, -0.04), (-0.045, 0.785, -0.036), (0.0, 0.755, -0.004), (0.05, 0.715, -0.01), (-0.05, 0.7, -0.008))):
        k.add(f"shag{i}", lock((x, y, z), (x * 5, 0.5, -1.0), 0.115, 0.078, 0.032, up=(x * 5, 1, 0.4), flick=0.16), BACK, "head", fuse=False)
    # the back, in five rows of feathers laid one over another like tiles, from the hem of the neck to the root of the tail
    at = skin(k, ("body", "breast", "belly", "back", "neck"), (0, 0.0))
    for i, (z, L, count, arc) in enumerate(((0.4, 0.125, 5, 150), (0.47, 0.13, 6, 176), (0.54, 0.13, 5, 170), (0.61, 0.13, 6, 176), (0.7, 0.15, 5, 170))):
        tiles(k, f"back{i}", at, z, L, count, arc, "body", BACK, TAN, LIGHT)
    def slope(th, z):                                   # from the neck out to the shoulders without a ledge
        (a, d), (b, _), (p, _) = at(th, 0.785), at(th, 0.635), at(th, z)
        t = (0.785 - z) / 0.15; q = a * (1 - t) + b * t
        return (p if (p - q) @ d > 0 else np.array([q[0], q[1], z])), d
    tiles(k, "cape", slope, 0.785, 0.15, 5, 190, "body", BACK, BACK, TAN, lift=(0.0, 0.026))

    # --- the lance: a knobbed ring of shell where it leaves the face, and the long straight beak ---------------------------
    B = H + BEAK * 0.088
    a, b = axes(BEAK)
    m = 36
    knob = [0.0165 + 0.0085 * abs(math.sin(4 * t)) ** 0.7 for t in np.linspace(0, 2 * math.pi, m, endpoint=False)]
    k.add("groove", torus(B, BEAK, 0.051, 0.0195, seg=36), "#8F7B5E", "head", fuse=False, surface="shell")
    k.add("ring", loop([B + 0.051 * (math.cos(t) * a + math.sin(t) * b) for t in np.linspace(0, 2 * math.pi, m, endpoint=False)], knob,
                       seg=12, per=2), SHELL, "head", fuse=False, surface="shell")
    k.add("lance", tube([B - BEAK * 0.03, B + BEAK * 0.03, B + BEAK * 0.23, B + BEAK * 0.45, B + BEAK * 0.64], [0.042, 0.038, 0.027, 0.0155, 0.002],
                        seg=20), BONE, "head", fuse=False, surface="shell")
    # the line where its two halves meet, along both sides
    k.add("seam", blade([B + BEAK * 0.03 + (0, 0, -0.012), B + BEAK * 0.23 + (0, 0, -0.008), B + BEAK * 0.41 + (0, 0, -0.004)], [0.0388, 0.0278, 0.0188],
                        np.cross(BEAK, (1, 0, 0)), 0.12), "#8F7B5E", "head", fuse=False, surface="shell")

    # --- the crest: a swept mass over the crown, running out into three long plumes ----------------------------------------
    # long thick locks laid side by side from the ring back over the crown, gathering behind it
    k.paint(lambda P: inside(H[2] + 0.034 - 0.12 * (P[:, 1] - H[1]) - P[:, 2], 0.003), RED, on=["head"])
    face = (0.52, -0.8, 0.3)
    root = H + np.array([0.03, 0.13, 0.118])
    for i, (x, z, rr) in enumerate(((0.0, 0.0, 0.043), (0.036, -0.012, 0.038), (-0.036, -0.012, 0.038), (0.062, -0.034, 0.03), (-0.062, -0.034, 0.03))):
        k.add(f"crest{i}", tube([H + (x * 0.7, -0.088, 0.034 + z * 0.6), H + (x, -0.04, 0.094 + z), H + (x * 0.92 + 0.006, 0.05, 0.122 + z),
                                 root + (x * 0.5, 0.0, z * 0.6 - 0.006), root + (x * 0.2 + 0.03, 0.055, 0.004 + z * 0.4)], [0.012, rr, rr, rr * 0.75, 0.008], seg=14, per=6),
              RED if i in (0, 3, 4) else RED_DARK, "head", fuse=False)
    k.add("forelock", lock(H + (0.012, -0.03, 0.125), (0.2, 1.0, 0.42), 0.12, 0.045, 0.03, up=(0, -0.4, 1))
, RED, "head", fuse=False)
    for i, (pts, wd) in enumerate((([(0, 0, 0), (0.07, 0.11, 0.02), (0.15, 0.2, 0.0), (0.235, 0.27, 0.045), (0.32, 0.315, 0.135)],
                                    [0.05, 0.04, 0.03, 0.085, 0.0]),
                                   ([(0, 0, -0.01), (0.045, 0.13, -0.015), (0.1, 0.24, -0.065), (0.185, 0.33, -0.06), (0.275, 0.4, 0.015)],
                                    [0.05, 0.04, 0.03, 0.085, 0.0]),
                                   ([(0, 0, -0.02), (0.035, 0.12, -0.05), (0.09, 0.2, -0.13), (0.17, 0.26, -0.165), (0.27, 0.32, -0.125)],
                                    [0.045, 0.036, 0.028, 0.08, 0.0]))):
        P = [root + p for p in np.array(pts)]
        fine = spline(P, n=33)
        W = np.interp(np.linspace(0, 1, 33), np.linspace(0, 1, len(wd)), wd)
        # the vane's edge is notched like a torn feather's
        for j in (24, 28):
            W[j] *= 0.6
        k.add(f"plume{i}", ribbon(fine, W, thick=0.02, face=face, per=2), RED if i != 1 else RED_DARK, "head", fuse=False)
        k.add(f"stem{i}", tube(P[:4], [0.024, 0.018, 0.013, 0.004], seg=10), RED if i != 1 else RED_DARK, "head", fuse=False)

    wing(k)

    # --- the tail: a dark fan, down and back and to the right ----------------------------------------------------------------
    k.add("tailroot", ell((0.01, 0.11, 0.4), (0.07, 0.07, 0.07)), TAN, "tail")
    for i, q in enumerate((-22, -11, 0, 11, 22)):
        d = unit(0.42, 0.72, -0.62)
        side = unit(*np.cross(d, unit(-0.45, 0.75, 0.5)))
        ez = d * math.cos(math.radians(q)) + side * math.sin(math.radians(q))
        ex = np.cross(ez, np.cross(d, side))
        o = np.array([0.02, 0.16, 0.4]) + np.cross(d, side) * (0.004 if i % 2 else -0.004)
        L = 0.31 - 0.02 * abs(i - 2)
        k.add(f"tail{i}", slab([(p[0], -p[1]) for p in quill((0, 0), 0, L, 0.075)], o, ex, ez, 0.02), DARK if i % 2 else DARK2, "tail", fuse=False)

    # --- the legs: thighs in two rows of feathers with a ragged cuff, long bare shanks, big clawed feet ----------------------------
    k.add("thigh", ell((0.08, -0.005, 0.375), (0.064, 0.08, 0.1)), TAN, "leg{s}", mirror=True)
    k.add("knee", ell((0.086, 0.0, 0.29), (0.041, 0.048, 0.055)), TAN, "leg{s}", mirror=True)
    round_ = skin(k, ("thighR", "kneeR"), (0.083, -0.002))
    tiles(k, "thighlow", round_, 0.315, 0.1, 7, 359, "leg{s}", BACK, TAN, LIGHT, lift=(0.003, 0.012), valley=0.55, mirror=True)
    tiles(k, "thightop", round_, 0.405, 0.125, 5, 270, "leg{s}", TAN, TAN, LIGHT, turn=75, lift=(0.0, 0.016), valley=0.55, mirror=True)
    for side in ((1, "R"), (-1, "L")):
        sp.foot(k, side, (0.088, 0.004, 0.27), (0.102, -0.03, 0.072), 0.08, LEG, CLAW, r=0.0215)

    # --- the eyes: white and narrow, glowering out from under the crest behind the ring -----------------------------------------
    look = sp.bird_eye(srgb("#F4F2EA"), srgb("#17100D"))
    de = unit(0.84, -0.5, 0.22)
    E, _ = on_ell(H, HR, de)
    def eyes(state):
        if state in ("Open", "Fierce"):                  # the dark line round the eye goes with the eye, not with the lid
            brow = (lambda u: 0.34 + 0.45 * u) if state == "Open" else (lambda u: 0.14 + 0.45 * u)
            k.decal(E, de, (0.036, 0.027), INK, eps=0.003, rings=8, segs=48, mirror=True, mirror_outline=True, outline=sp.eye_outline(brow, 1))
        sp.lay_eyes(k, state, E, de, (0.031, 0.0225), look, lambda u: 0.22 + 0.5 * u, lambda u: 0.03 + 0.5 * u,
 srgb(LIGHT), srgb(INK))

    k.build(voxel=0.0075, band=0.008)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    lancerow(*args())
