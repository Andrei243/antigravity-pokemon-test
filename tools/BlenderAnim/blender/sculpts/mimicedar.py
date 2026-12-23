# Mimicedar (No. 2185 of our own, grown from Sudowoodo) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mimicedar.py -- <the export's Mimicedar.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2185-Mimicedar.jpg): Sudowoodo's lie come true: a great old trunk
# whose bark is cracked in long ridges over a belt of bare stone, a scowl under a heavy brow and a beard of split bark,
# two thick legs that spread into roots, two boughs for arms, one raised and one held low, and where the green balls
# were three crowns of real leaves, one on its head and one on each bough.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, srgb, unit, axes, frames, spline, spread, volume, outward, sibling, args

Bird = sibling("glacirune").Bird
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

CRACK, BARK, BARK2, BARK3 = "#3A2D21", "#7C6549", "#6C573F", "#8B7356"
ROCK, ROCK2, ROCK3 = "#7D786F", "#6B665E", "#8D887E"
LEAF0, LEAF1, LEAF2, LEAF3 = "#1D3D1B", "#2E5F27", "#417834", "#5C9640"
WHITE, INK, LID = "#EDE6D2", "#1E1712", "#6C573F"
VOXEL = 0.0098


def log(k, name, pts, radii, count, bone, twist=0.4, seed=0, fat=0.37, mirror=False, colours=(BARK, BARK2, BARK3)):
    """A limb of old wood: a dark core seen in the cracks between the ridges that run along it, each wandering a little."""
    rs = np.random.RandomState(seed)
    k.add(name + "core", tube(pts, [r * 0.87 for r in radii], seg=20), CRACK, bone, mirror=mirror)
    L = spline(pts, n=25); R = np.interp(np.linspace(0, 1, 25), np.linspace(0, 1, len(radii)), radii)
    T, A, B = frames(L)
    for i in range(count):
        a0 = 2 * math.pi * i / count + rs.uniform(-0.08, 0.08); f, h = rs.uniform(1.5, 3), rs.uniform(0, 6)
        t = np.linspace(0, 1, 25); a = a0 + twist * t + 0.16 * np.sin(f * t * 4 + h)
        rr = R * fat * (2 * math.pi / count) / 0.9 * (0.9 + 0.18 * np.sin(t * 9 + h))
        P = L + (R * 0.9)[:, None] * (np.cos(a)[:, None] * A + np.sin(a)[:, None] * B)
        k.add(f"{name}ridge{i}", tube(P[::3], np.maximum(rr[::3], 0.0135), seg=10, per=3), colours[(i * 2 + i // 3) % len(colours)], bone, mirror=mirror)


# ---- the trunk, seen as an oval that changes up its height -----------------------------------------------------------------
Z_ = [0.4, 0.52, 0.64, 0.76, 0.86, 0.93]
RX_ = [0.132, 0.136, 0.13, 0.126, 0.118, 0.126]
RY_ = [0.112, 0.116, 0.112, 0.11, 0.102, 0.106]


def trunk(a, z, lift=0.0):
    """The trunk's surface a degrees round from the front toward +X, at a height; and its outward direction."""
    q = math.radians(a); rx, ry = np.interp(z, Z_, RX_) + lift, np.interp(z, Z_, RY_) + lift
    return np.array([rx * math.sin(q), -ry * math.cos(q), z]), unit(math.sin(q) / rx, -math.cos(q) / ry, 0)


def add_trunk(k):
    # a dark heart, in two bones' shares
    for nm, z0, z1, bone in (("heart", 0.4, 0.69, "body"), ("skull", 0.66, 0.93, "head")):
        zs = np.linspace(z0, z1, 6)
        V, F = tube([(0, 0, z) for z in zs], [1.0] * 6, seg=28)
        rz = np.clip(V[:, 2], z0, z1)
        V[:, 0] *= np.interp(rz, Z_, RX_) * 0.93; V[:, 1] *= np.interp(rz, Z_, RY_) * 0.93; V[:, 2] = np.clip(V[:, 2], z0 - 0.02, z1 + 0.02)
        k.add(nm, outward((V, F)), CRACK, bone)
    rs = np.random.RandomState(2185)
    n = 18
    for i in range(n):
        a0 = 360 * (i + 0.5) / n; front = abs((a0 + 180) % 360 - 180)
        h, f = rs.uniform(0, 6), rs.uniform(1.2, 2.2)
        c = (BARK, BARK2, BARK3, BARK)[(i * 3) % 4]
        for part, z0, z1, bone in (("low", 0.42, 0.7, "body"), ("high", 0.68, 0.945, "head")):
            if part == "high" and front < 52:                       # the face is its own
                continue
            P = [trunk(a0 + 5 * math.sin(f * z * 12 + h), z, -0.004)[0] for z in np.linspace(z0, z1, 7)]
            r = 0.0186 * (1 + 0.2 * np.sin(np.arange(7) * 1.7 + h))
            k.add(f"ridge{part}{i}", tube(P, r, seg=10, per=3), c, bone)
    # what carries the crown: branches that part at the trunk's head
    for i, (a, up, r) in enumerate(((-62, 0.085, 0.03), (-24, 0.075, 0.026), (18, 0.09, 0.03), (58, 0.085, 0.031), (100, 0.07, 0.03), (145, 0.07, 0.03), (190, 0.07, 0.03), (240, 0.07, 0.03), (-90, 0.07, 0.028))):
        p, d = trunk(a, 0.89, -0.02)
        k.add(f"branch{i}", tube([p - (0, 0, 0.05), p + (0, 0, 0.015), p + d * 0.035 + (0, 0, up * 0.75), p + d * 0.075 + (0, 0, up * 1.25)], [r * 0.9, r, r * 0.8, r * 0.6]), (BARK, BARK3)[i % 2], "head")


def add_face(k):
    face = ell((0, -0.03, 0.825), (0.112, 0.082, 0.075))
    k.add("face", face, BARK2, "head")
    k.add("temple", ell((0.098, -0.035, 0.83), (0.032, 0.05, 0.085)), BARK, "head", mirror=True)
    k.add("nose", tube([(0, -0.098, 0.872), (0, -0.118, 0.835), (0, -0.128, 0.803)], [0.017, 0.021, 0.028]), BARK, "head")
    # the brow: two heavy ridges that come down to the nose
    k.add("brow", tube([(0.008, -0.122, 0.853), (0.045, -0.12, 0.869), (0.085, -0.098, 0.892), (0.118, -0.06, 0.9)], [0.019, 0.0225, 0.0215, 0.015]), BARK3, "head", mirror=True)
    k.add("frown", tube([(0.022, -0.106, 0.885), (0.055, -0.1, 0.905), (0.088, -0.08, 0.92)], [0.013, 0.016, 0.012]), BARK, "head", mirror=True)
    k.add("cheek", ell((0.07, -0.088, 0.787), (0.038, 0.026, 0.02), rot=(0, 10, 0)), BARK, "head", mirror=True)


def plate(k, name, a, z1, z0, w, lift, colour, bone, lean=0.0, jag=0.5, t=0.03):
    """A slab of split bark on the trunk: a broken point at its top, long and narrowing below, standing lift off it."""
    P = []
    mid = (z0 + z1) / 2
    for u, z in ((-0.8, z1 - 0.012), (jag * 2 - 1, z1 + 0.012), (0.85, z1 - 0.02), (1.0, mid + (z1 - mid) * 0.3), (0.6, z0 + (mid - z0) * 0.35), (lean, z0), (-0.62, z0 + (mid - z0) * 0.4), (-1.0, mid + (z1 - mid) * 0.15)):
        q = a + math.degrees(u * w / 2 / 0.125)
        p, d = trunk(q, z, 0.0); f, _ = trunk(a, z, 0.0)
        P += [p - d * 0.03, p + d * lift * 0.6, f + (p - f) * 0.6 + (0, 0, (mid - z) * 0.1) + d * (lift + t * 0.35)]
    k.add(name, hull(P, merge=6), colour, bone, fuse=False)


def add_plates(k):
    # the beard: five splinters side by side, their broken tops under the eyes
    for i, (a, top, low, w, lift, c, j) in enumerate(((-54, 0.812, 0.7, 0.05, 0.022, BARK2, 0.2), (-31, 0.778, 0.64, 0.058, 0.036, BARK, 0.7), (-9, 0.768, 0.585, 0.052, 0.045, BARK3, 0.35), (12, 0.776, 0.6, 0.05, 0.046, BARK2, 0.65), (33, 0.782, 0.63, 0.056, 0.036, BARK3, 0.3), (56, 0.818, 0.69, 0.05, 0.022, BARK, 0.8))):
        plate(k, f"beard{i}", a, top, low, w, lift, c, "head", jag=j)
    # and the cracked bark of the breast under it, down to a point between the stones
    for i, (a, top, low, w, lift, c, j) in enumerate(((-40, 0.655, 0.53, 0.066, 0.017, BARK3, 0.6), (-16, 0.62, 0.47, 0.06, 0.024, BARK2, 0.3), (8, 0.61, 0.425, 0.062, 0.027, BARK, 0.6), (30, 0.625, 0.5, 0.054, 0.02, BARK3, 0.4), (54, 0.66, 0.56, 0.05, 0.012, BARK2, 0.5))):
        plate(k, f"breast{i}", a, top, low, w, lift, c, "body", jag=j)


def boulder(k, name, c, n, r, colour, seed, bone="body"):
    """A block of stone: flat faces and hard edges, its broad side out along n."""
    rs = np.random.RandomState(seed)
    n = unit(*n); x, y = axes(n)
    P = []
    m = 6
    for z, g in ((-0.6, 0.95), (0.25, 1.0), (0.62, 0.66)):
        a0 = rs.uniform(0, 1)
        for j in range(m):
            q = 2 * math.pi * (j + (a0 if z < 0 else 0.3 * a0)) / m
            e = g * rs.uniform(0.86, 1.1)
            P.append(np.array(c) + (x * math.cos(q) * e + y * math.sin(q) * e * 0.95 + n * z * rs.uniform(0.85, 1.12)) * r)
    k.add(name, hull(P, merge=9), colour, bone, fuse=False, surface="shell")


def add_belt(k):
    """The stone the tree stands on: a belt of blocks, low between the legs and high at the flanks and the back."""
    k.add("pelvis", ell((0, 0.0, 0.4), (0.142, 0.12, 0.085)), ROCK2, "body")
    n = 0
    S = [(0, 0.352, 0.07, -0.02), (-24, 0.395, 0.066, 0.01), (25, 0.4, 0.068, 0.012), (-48, 0.44, 0.072, 0.012), (50, 0.452, 0.076, 0.014), (-74, 0.5, 0.074, 0.01), (76, 0.515, 0.08, 0.012),
         (-88, 0.395, 0.07, 0.022), (90, 0.4, 0.074, 0.022), (100, 0.59, 0.062, 0.004), (-102, 0.575, 0.06, 0.004), (112, 0.475, 0.076, 0.014), (-114, 0.47, 0.074, 0.014), (118, 0.385, 0.066, 0.018), (-120, 0.38, 0.066, 0.018),
         (142, 0.55, 0.07, 0.006), (-144, 0.54, 0.07, 0.006), (146, 0.44, 0.076, 0.016), (-150, 0.43, 0.074, 0.016), (178, 0.5, 0.082, 0.01), (180, 0.385, 0.07, 0.01)]
    for a, z, r, lift in S:
        p, d = trunk(a, z, lift - 0.012)
        boulder(k, f"stone{n}", p, (d[0], d[1], -0.25 if z < 0.42 else 0.12), r, (ROCK, ROCK2, ROCK3)[(n * 2 + n // 4) % 3], 40 + n)
        n += 1


def add_limbs(k):
    # the legs, and the roots each spreads into
    log(k, "leg", [(0.098, 0.0, 0.415), (0.134, -0.006, 0.3), (0.166, -0.012, 0.19), (0.18, -0.014, 0.08)], [0.082, 0.086, 0.074, 0.088], 9, "leg{s}", twist=0.35, seed=5, mirror=True)
    b0 = np.array([0.18, -0.014, 0.0])
    for i, (a, L, r) in enumerate(((-62, 0.15, 0.036), (-22, 0.2, 0.043), (14, 0.205, 0.044), (56, 0.2, 0.04), (100, 0.2, 0.036), (150, 0.165, 0.036), (205, 0.14, 0.034), (255, 0.12, 0.032))):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); s = np.array([d[1], -d[0], 0]) * (0.02 if i % 2 else -0.02)
        P = [b0 + d * 0.045 + (0, 0, 0.13), b0 + d * 0.078 + (0, 0, 0.068), b0 + d * (0.06 + L * 0.42) + s + (0, 0, 0.036), b0 + d * (0.05 + L * 0.72) - s * 0.4 + (0, 0, 0.021), b0 + d * (0.05 + L) + s * 0.6 + (0, 0, 0.0095)]
        k.add(f"root{i}", tube(P, [r * 0.85, r, r * 0.8, r * 0.5, 0.0085], seg=12), (BARK, BARK3, BARK2)[i % 3], "leg{s}", mirror=True)
    for i, (x, y, z, n, w, c) in enumerate(((0.112, -0.09, 0.372, (0.1, -1, 0.1), 0.042, BARK3), (0.185, -0.075, 0.352, (0.7, -0.8, 0.1), 0.038, BARK2), (0.205, -0.075, 0.232, (0.6, -0.9, 0), 0.036, BARK), (0.118, -0.082, 0.205, (-0.4, -1, 0), 0.034, BARK2), (0.12, 0.085, 0.34, (0.1, 1, 0.1), 0.042, BARK), (0.19, 0.07, 0.25, (0.6, 0.8, 0), 0.036, BARK3))):
        n = unit(*n); s = unit(*np.cross((0, 0, 1.0), n)); u = np.cross(n, s); p = np.array([x, y, z])
        P = [p + s * a * w * g + u * b * w * 1.7 * g + n * h * w for a, b in ((-0.8, 0.7), (0.1, 1.0), (0.9, 0.55), (0.8, -0.5), (0.0, -1.1), (-0.9, -0.4)) for g, h in ((1, -0.6), (0.95, 0.12), (0.6, 0.34))]
        k.add(f"legplate{i}", hull(P, merge=6), c, "leg{s}", fuse=False, mirror=True)
    # the boughs: the right raised, the left held low
    log(k, "boughR", [(0.07, 0.0, 0.63), (0.17, -0.008, 0.675), (0.27, -0.02, 0.735), (0.35, -0.028, 0.815)], [0.056, 0.05, 0.043, 0.038], 7, "armR", twist=1.4, seed=11)
    log(k, "boughL", [(-0.07, 0.0, 0.62), (-0.17, -0.012, 0.588), (-0.255, -0.035, 0.548), (-0.335, -0.055, 0.575)], [0.056, 0.05, 0.043, 0.037], 7, "armL", twist=-1.4, seed=12)
    for tag, o, ends in (("R", (0.33, -0.028, 0.828), ((0.37, -0.055, 0.92), (0.44, -0.035, 0.89), (0.45, -0.05, 0.82), (0.36, 0.0, 0.91))), ("L", (-0.33, -0.054, 0.573), ((-0.35, -0.08, 0.665), (-0.42, -0.085, 0.62), (-0.43, -0.075, 0.555), (-0.36, -0.02, 0.64)))):
        for i, e in enumerate(ends):
            o_, e = np.array(o), np.array(e)
            k.add(f"twig{tag}{i}", tube([o_ - (e - o_) * 0.12, (o_ + e) / 2 + (0, -0.01, -0.006), e], [0.03, 0.022, 0.015], seg=12), (BARK, BARK3)[i % 2], "arm" + tag)


def crown(b, name, c, r, bone, count, seed, size=0.074, open_=None):
    """
    A crown of real leaves: a dark mass, and rosettes of pointed leaves all over it, lighter toward the sky. open_: the
    direction it is hollowed from, where its branches go in.
    """
    c, r = np.array(c, float), np.array(r, float)
    rs = np.random.RandomState(seed)
    o = None if open_ is None else unit(*open_)
    def shape(D):
        """The mass along directions: lumps, and drawn in where the branches come."""
        th = np.arctan2(D[:, 1], D[:, 0])
        g = 1 + 0.045 * np.sin(3 * th + seed) * np.sqrt(np.clip(1 - D[:, 2] ** 2, 0, 1)) + 0.04 * np.sin(5 * D[:, 2] + 2 * th + seed)
        if o is not None:
            g = g * (1 - 0.42 * np.clip((D @ o - 0.45) / 0.55, 0, 1) ** 0.7)
        return D * g[:, None]
    b.add(name + "mass", outward(ell(c, r * 0.9, deform=shape, sub=3)), LEAF0, bone, fuse=False, surface="leaf")
    D = spread(count, turn=seed); S = shape(D)
    Vs, Fs, Cs, at = [], [], [], 0
    lo, mid, hi, top = (srgb(q) for q in (LEAF0, LEAF1, LEAF2, LEAF3))
    for d, s in zip(D, S):
        n = unit(*(d / r)); p = c + s * r * 0.93
        x, y = axes(n)
        light = np.clip(0.5 + 0.5 * n[2] + rs.uniform(-0.16, 0.16), 0, 1)
        if o is not None and d @ o > 0.5:
            light *= 0.35
        a0 = rs.uniform(0, 6.3); m = 6
        for j in range(m):
            q = a0 + 2 * math.pi * j / m + rs.uniform(-0.2, 0.2)
            w = x * math.cos(q) + y * math.sin(q)
            w = unit(*(w * 1.0 + n * rs.uniform(0.16, 0.46) - np.array([0, 0, 0.25])))     # out, up from the mass, and hanging a little
            v = unit(*np.cross(w, n)); u = np.cross(v, w)
            L, W = size * rs.uniform(0.85, 1.15), size * 0.34
            V = np.array([p, p + w * L * 0.45 + v * W, p + w * L * 0.45 - v * W, p + w * L - u * L * 0.06, p + w * L * 0.45 + u * W * 0.5, p + w * L * 0.45 - u * W * 0.35])
            F = [[0, 1, 4], [1, 3, 4], [3, 2, 4], [2, 0, 4], [1, 0, 5], [3, 1, 5], [2, 3, 5], [0, 2, 5]]
            if volume(V, F) < 0:
                F = [f[::-1] for f in F]
            h = np.clip(light + rs.uniform(-0.1, 0.1), 0, 1)
            col = np.stack([np.interp(h, [0, 0.35, 0.7, 1], [lo[e], mid[e], hi[e], top[e]]) for e in range(3)])
            Vs.append(V); Fs += [[i + at for i in f] for f in F]; at += 6
            Cs.append(np.outer([0.62, 1, 1, 1.12, 1.0, 0.7], col))
    b.add(name, (np.vstack(Vs), Fs), None, bone, tint=np.clip(np.vstack(Cs), 0, 1), fuse=False, surface="leaf")


def add_crowns(b):
    crown(b, "crown", (0.0, 0.012, 1.0), (0.212, 0.178, 0.128), "head", 82, 3, open_=(0, -0.55, -1))
    crown(b, "crownR", (0.458, -0.035, 0.905), (0.158, 0.15, 0.162), "armR", 64, 5, open_=(-0.75, -0.15, -1))
    crown(b, "crownL", (-0.435, -0.06, 0.645), (0.145, 0.138, 0.148), "armL", 58, 8, open_=(1, -0.2, -0.45))


def eye(u, v):
    """A small round pupil, turned inward, in a yellowed white."""
    c = np.tile(srgb(WHITE), (len(u), 1))
    r = np.hypot((u + 0.18) / 0.44, (v + 0.02) / 0.6)
    c[r < 1] = srgb(INK)
    c[np.hypot((u + 0.3) / 0.15, (v - 0.2) / 0.2) < 1] = (1, 1, 1)
    return c


ALMOND = [(-1.0, -0.35), (-0.5, 0.05), (0.1, 0.38), (0.65, 0.62), (1.0, 0.4), (0.85, -0.3), (0.4, -0.82), (-0.15, -0.95), (-0.68, -0.8)]


def mimicedar(src, out):
    kit = Kit(src, coat="leaf")
    b = Bird(kit)
    add_trunk(kit)
    add_face(kit)
    add_limbs(kit)
    add_belt(kit)
    add_plates(kit)
    add_crowns(b)
    b.build(voxel=VOXEL, smooth=3, band=0.007, wband=0.03)
    n = unit(0.3, -1, 0.02); p = np.array([0.054, -0.112, 0.826])
    E = [(steady(kit, p * (s, 1, 1), n * (s, 1, 1), reach=0.0024), n * (s, 1, 1)) for s in (1, -1)]
    kit.eye_states(lambda st: lay_eyes(kit, st, E, (0.0345, 0.0265), ALMOND, eye, LID, INK, rimwide=1.2, shut=1.0, line=0.2, rings=24, segs=72))
    kit.export(out)


if __name__ == "__main__":
    mimicedar(*args())
