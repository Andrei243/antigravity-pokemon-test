# Regalynx (No. 2053 of our own, grown from Persian) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/regalynx.py -- <the export's Regalynx.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2053-Regalynx.jpg): Persian's sleek cream cat grown into a royal lynx:
# its legs run to gold at the paws, a great mane of rosy white fur stands round its neck and falls over its chest in
# locks, its rounded ears have become a lynx's, tall and tufted to dark points, and the jewel on its brow is a crown, a
# band of old gold round the head with three red gems in its three spires. Long gold tufts hang from the cheeks, two gold
# strokes mark each one, the rose eyes are calm where Persian's scowl, and the curled tail opens in a full gold brush. The
# frame of trunk and legs is Persian's (persian.py), set on this export's joints.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, hull, slab, loop, srgb, inside, smoothstep, unit, polygon, eye_look, on_ell, spline, outward, args

CREAM, GOLD, AMBER, SHADE = "#F3EBCC", "#E8BE6A", "#D9A04E", "#D9A452"
MANE, MANE_DARK = "#F4DEDD", "#E0BEC2"
LINING, TIP, TUFTIN = "#D79C96", "#7A5030", "#FBF6EA"
METAL, GEM, GEM_LIGHT = "#B4925A", "#D3214A", "#F27A92"
NOSE, INK = "#D07C74", "#3A2420"

H, HR = np.array([0, -0.238, 0.532]), np.array([0.112, 0.1, 0.095])         # the head
LEG_X, FORE_Y, HIND_Y = 0.064, -0.157, 0.168


def lock(base, d, length, w, t, up=(0, 0, 1.0), flick=0.12):
    """A lock of fur: a flat tapering tongue, widest near its root, its point flicked up by flick of its length."""
    base = np.array(base, float); d = unit(*d)
    a = np.cross(d, up); a /= np.linalg.norm(a)
    b = np.cross(a, d)
    if np.dot(b, up) < 0:
        b = -b
    V, m = [base - d * t * 0.6], 8
    for f, g in ((0.0, 0.7), (0.22, 1.0), (0.5, 0.82), (0.76, 0.46)):
        c = base + d * length * f + b * length * flick * f * f
        V += [c + a * w / 2 * g * math.cos(q) + b * t / 2 * g * math.sin(q) for q in np.linspace(0, 2 * math.pi, m, endpoint=False)]
    V.append(base + d * length + b * length * flick)
    F = [[0, 1 + (j + 1) % m, 1 + j] for j in range(m)]
    for i in range(3):
        F += [[1 + i * m + j, 1 + i * m + (j + 1) % m, 1 + (i + 1) * m + (j + 1) % m, 1 + (i + 1) * m + j] for j in range(m)]
    F += [[1 + 3 * m + j, 1 + 3 * m + (j + 1) % m, len(V) - 1] for j in range(m)]
    return outward((np.array(V), F))


def add_body(k):
    # a deep chest, a long middle drawn up at the belly, a rounded rump
    k.add("chest", ell((0, -0.125, 0.335), (0.09, 0.108, 0.108)), CREAM, "body")
    k.add("middle", ell((0, 0.03, 0.354), (0.083, 0.17, 0.09)), CREAM, "body")
    k.add("rump", ell((0, 0.145, 0.342), (0.092, 0.108, 0.1)), CREAM, "body")
    k.add("shoulder", ell((LEG_X - 0.004, FORE_Y + 0.012, 0.265), (0.053, 0.066, 0.098)), CREAM, "leg{s}", mirror=True)
    k.add("leg", tube([(LEG_X, FORE_Y, 0.26), (LEG_X + 0.002, FORE_Y - 0.002, 0.145), (LEG_X + 0.003, FORE_Y - 0.01, 0.04)], [0.047, 0.037, 0.033]), CREAM, "leg{s}",
          mirror=True)
    k.add("thigh", ell((LEG_X - 0.004, HIND_Y + 0.004, 0.262), (0.061, 0.086, 0.11)), CREAM, "hind{s}", mirror=True)
    k.add("hind", tube([(LEG_X + 0.002, HIND_Y + 0.012, 0.24), (LEG_X + 0.004, HIND_Y + 0.056, 0.145), (LEG_X + 0.004, HIND_Y + 0.044, 0.08), (LEG_X + 0.004, HIND_Y + 0.028, 0.036)],
                       [0.05, 0.036, 0.032, 0.032]), CREAM, "hind{s}", mirror=True)
    for nm, bone, y in (("paw", "leg{s}", FORE_Y - 0.03), ("hpaw", "hind{s}", HIND_Y + 0.006)):
        k.add(nm, ell((LEG_X + 0.004, y, 0.024), (0.038, 0.046, 0.026)), CREAM, bone, mirror=True)
        for i, dx in enumerate((-0.021, 0.0, 0.021)):
            k.add(f"{nm}toe{i}", ell((LEG_X + 0.004 + dx, y - 0.034 + 9 * dx * dx, 0.02), (0.0135, 0.02, 0.019)), CREAM, bone, mirror=True)
    # gold up the legs, deepest at the paws
    k.paint(lambda P: 1 - smoothstep(0.1, 0.245, P[:, 2]), GOLD, on=["leg", "paw", "hind", "hpaw", "shoulder", "thigh"])
    k.paint(lambda P: 0.8 * (1 - smoothstep(0.02, 0.13, P[:, 2])), AMBER, on=["leg", "paw", "hind", "hpaw"])


def add_mane(k):
    # one full mass round the neck and down the chest, long locks laid over it that fall, sway and part at their tips
    C, R = np.array([0, -0.165, 0.42]), np.array([0.124, 0.11, 0.142])
    k.add("mane", ell(C, R), MANE, "body")
    k.add("ruff", ell((0, -0.14, 0.515), (0.112, 0.084, 0.088)), MANE, "head")
    k.add("bib", ell((0, -0.218, 0.35), (0.082, 0.066, 0.105)), MANE, "body")
    rs = np.random.RandomState(2053)
    n = 0
    # (height of the direction from the mass's middle, how many round, length, width, how far out the lock leans)
    for row, (up, count, L, w, lean) in enumerate(((0.95, 9, 0.17, 0.078, 0.5), (0.35, 11, 0.175, 0.076, 0.38), (-0.12, 11, 0.16, 0.072, 0.26), (-0.6, 10, 0.12, 0.066, 0.1))):
        for i in range(count):
            a = 2 * math.pi * (i + 0.5 * (row % 2) + rs.uniform(-0.18, 0.18)) / count
            size, sway, tone = 1 + rs.uniform(-0.18, 0.2), rs.uniform(-0.28, 0.28), rs.rand()
            if row == 3 and math.cos(a) < 0.1:                    # under the back there is only trunk
                continue
            p, nrm = on_ell(C, R, (math.sin(a), -math.cos(a), up))
            flat = np.array([nrm[0], nrm[1], 0]); flat /= max(np.linalg.norm(flat), 1e-6)
            round_ = np.array([-flat[1], flat[0], 0])
            d = unit(*(np.array([0, 0.25 if math.cos(a) < 0 else 0.0, -1.0]) + flat * lean + round_ * sway))
            k.add(f"mane{n}", lock(p - nrm * 0.022, d, L * size, w, 0.044, up=nrm, flick=0.12 + 0.12 * (row < 3) * abs(math.sin(a))), MANE if tone > 0.28 else MANE_DARK,
                  "head" if row == 0 else "body", fuse=False)
            n += 1
    for i, (x, z, L, w) in enumerate(((0.0, 0.325, 0.12, 0.07), (0.04, 0.345, 0.105, 0.062), (-0.042, 0.35, 0.115, 0.062))):
        k.add(f"bib{i}", lock((x, -0.268, z), (x * 2.5, 0.25, -1), L, w, 0.042, up=(x * 4, -1, 0), flick=0.1), MANE if i else MANE_DARK, "body", fuse=False)
    # the nape, and tufts flicking out at the sides of the neck under the ears
    for i, (x, y, z, d, L) in enumerate(((0.0, -0.075, 0.575, (0.05, 0.75, -1), 0.13), (0.06, -0.085, 0.56, (0.35, 0.6, -1), 0.13), (-0.058, -0.085, 0.565, (-0.3, 0.6, -1), 0.125),
                                         (0.03, -0.055, 0.5, (0.12, 0.7, -1), 0.12), (-0.035, -0.055, 0.495, (-0.15, 0.7, -1), 0.125))):
        k.add(f"nape{i}", lock((x, y, z), d, L, 0.08, 0.044, up=(x * 6, 1, 0.5), flick=0.16), MANE if i % 2 == 0 else MANE_DARK, "head", fuse=False)
    for i, (b, d, L) in enumerate((((0.09, -0.15, 0.565), (0.72, 0.3, -0.75), 0.115), ((0.105, -0.145, 0.5), (0.72, 0.25, -0.85), 0.12), ((0.112, -0.15, 0.43), (0.62, 0.15, -1), 0.12))):
        k.add(f"flick{i}", lock(b, d, L, 0.076, 0.04, up=(1, 0, 0.6), flick=0.2), MANE, "head" if i < 2 else "body", fuse=False, mirror=True)


def gilt(x, z):
    """How much of the face's gold a place on it has."""
    return smoothstep(-0.02, 0.035, z - H[2] + 0.35 * np.clip(np.abs(x) - 0.05, 0, 0.1))


def add_head(k):
    def shape(V):
        V = V.copy(); V[:, 0] *= 1 - 0.14 * np.clip(-V[:, 2], 0, 1) ** 1.5
        return V
    k.add("head", ell(H, HR, deform=shape), CREAM, "head")
    k.add("cheek", ell(H + (0.05, -0.045, -0.036), (0.054, 0.05, 0.046)), CREAM, "head", mirror=True)
    k.add("muzzle", ell(H + (0, -0.088, -0.037), (0.043, 0.038, 0.032)), CREAM, "head")
    k.add("bridge", tube([H + (0, -0.082, 0.03), H + (0, -0.113, -0.018)], [0.026, 0.02]), CREAM, "head")
    # gold over the brow and back over the crown, fading down the cheeks
    k.paint(lambda P: gilt(P[:, 0], P[:, 2]), GOLD, on=["head", "cheek", "bridge"])
    # the cheeks' long tufts, hanging in front of the mane
    for i, (b, d, L, w, c) in enumerate((((0.083, -0.268, 0.545), (0.3, -0.12, -1), 0.145, 0.058, GOLD), ((0.09, -0.24, 0.55), (0.55, 0.05, -1), 0.12, 0.056, AMBER))):
        k.add(f"tuft{i}", lock(b, d, L, w, 0.034, up=(0.8, -0.6, 0.0), flick=0.1), c, "head", fuse=False, mirror=True)

    # the ears: tall and pointed, gold paling into rose within, dark at the tip with a wisp parting from it
    E = [np.array(p) for p in ((0.056, -0.215, 0.585), (0.078, -0.21, 0.655), (0.097, -0.202, 0.705), (0.109, -0.191, 0.738))]
    k.add("ear", outward(blade(E, [0.045, 0.038, 0.02, 0.008], (0.15, 1, 0), 0.42)), GOLD, "ear{s}", fuse=False, mirror=True)
    k.add("earroot", ell((0.056, -0.215, 0.6), (0.044, 0.028, 0.03)), GOLD, "ear{s}", mirror=True)
    k.add("earin", outward(blade([p + (-0.001, -0.0135, 0.004) for p in E[:3]], [0.029, 0.024, 0.006], (0.15, 1, 0), 0.32)), LINING, "ear{s}", fuse=False, mirror=True)
    k.add("eartuft", lock((0.044, -0.236, 0.6), (0.42, -0.02, 1), 0.075, 0.036, 0.016, up=(0, -1, 0), flick=0.05), TUFTIN, "ear{s}", fuse=False, mirror=True)
    for i, (b, d, L) in enumerate(((E[3] - (0.004, 0, 0.02), (0.2, 0.15, 1), 0.06), (E[2] + (0.006, 0, 0.012), (0.62, 0.15, 1), 0.042))):
        k.add(f"eartip{i}", lock(b, d, L, 0.026, 0.02, up=(-1, 0, 0.2), flick=-0.1 if i else 0.12), TIP, "ear{s}", fuse=False, mirror=True)


def jewel(c, n, up, w, h, deep):
    """A cut stone, taller than wide, pointed above and below: a ring of corners and a smaller table before it."""
    side = np.cross(up, n)
    ring = [(0, 1), (0.8, 0.42), (0.8, -0.42), (0, -1), (-0.8, -0.42), (-0.8, 0.42)]
    return hull([c + side * w * a + up * h * b for a, b in ring] + [c + side * w * a * 0.45 + up * h * b * 0.45 + n * deep for a, b in ring] + [c - n * deep * 0.5])


def add_crown(k):
    # the band, round the head over the brows and behind the ears
    P = [on_ell(H, HR, (math.sin(a), -math.cos(a), 0.68 - 0.1 * math.cos(a) * (math.cos(a) < 0) + 0.02 * math.cos(3 * a)), lift=0.004)[0] for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
    k.add("band", loop(P, 0.0095, seg=10, per=3), METAL, "head", fuse=False, surface="metal")
    # three spires on it, each holding a stone, and a small thorn between each two
    def spire(tag, a, w, h, stone):
        p, n = on_ell(H, HR, (math.sin(a), -math.cos(a), 0.68), lift=0.007)
        n = unit(n[0], n[1], 0.18)
        up = unit(*(np.array([0, 0, 1.0]) - n * n[2])); side = np.cross(up, n)
        half = [(1.0, -0.12), (1.0, 0.2), (0.78, 0.42), (0.98, 0.7), (0.5, 0.6), (0.2, 0.78), (0, 1.0)]
        k.add(f"spire{tag}", slab([(x * w, z * h) for x, z in half] + [(-x * w, z * h) for x, z in half[-2::-1]], p, side, up, 0.014), METAL, "head", fuse=False, surface="metal")
        if stone:
            c = p + n * 0.007 + up * h * 0.3
            k.add(f"gem{tag}", jewel(c, n, up, stone[0], stone[1], 0.011), GEM, "head", fuse=False, glow=None, surface="shell")
            k.add(f"glint{tag}", jewel(c + n * 0.0105 + up * stone[1] * 0.14 - side * stone[0] * 0.1, n, up, stone[0] * 0.24, stone[1] * 0.22, 0.002), GEM_LIGHT, "head", fuse=False, surface="shell")
    spire("M", 0.0, 0.032, 0.078, (0.0185, 0.03))
    spire("R", 0.62, 0.025, 0.056, (0.0145, 0.021)); spire("L", -0.62, 0.025, 0.056, (0.0145, 0.021))


def add_tail(k):
    B, S = unit(0.62, 0.78, 0), np.array([0, 0, 1.0])            # its plane: back and out to the right
    at = lambda b, z: np.array([0.0, 0.225, 0.0]) + B * b + S * z
    P = [at(0.0, 0.36), at(0.06, 0.315), at(0.125, 0.29), at(0.185, 0.315), at(0.205, 0.38), at(0.185, 0.45), at(0.165, 0.51)]
    k.add("tail", tube(P, [0.036, 0.026, 0.023, 0.022, 0.022, 0.024, 0.03]), CREAM, "tail")
    k.paint(lambda Q: smoothstep(0.38, 0.5, Q[:, 2]) * (Q[:, 1] > 0.2), GOLD, on=["tail"])
    # the brush: a full mass that rises, turns over and comes down to a point behind, cream along its outer side and gold within
    face = np.cross(B, S)
    line = [(0.165, 0.485), (0.16, 0.555), (0.182, 0.618), (0.24, 0.632), (0.294, 0.592), (0.304, 0.535), (0.325, 0.495)]
    k.add("brush", outward(blade([at(*p) for p in line], [0.032, 0.062, 0.076, 0.072, 0.058, 0.038, 0.014], face, 0.72)), GOLD, "tail")
    def pale(Q):
        b, z = (Q - np.array([0, 0.225, 0])) @ B, Q[:, 2]
        # how far outside the curl's own middle line, and fading along it
        return smoothstep(-0.012, 0.022, np.hypot(b - 0.225, (z - 0.565) * 0.95) - 0.075) * (1 - smoothstep(0.2, 0.265, b)) * (Q[:, 2] > 0.47)
    k.paint(pale, CREAM, on=["brush"])
    k.paint(lambda Q: smoothstep(0.235, 0.3, (Q - np.array([0, 0.225, 0])) @ B) * (Q[:, 2] > 0.45), AMBER, on=["brush"])
    # its hair: long locks lying along the outside of the curl, each point lifting a little clear of the next, and three
    # together at its end
    Q = spline([(b, z, 0.0) for b, z in line], n=41)[:, :2]
    T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = np.stack([-T[:, 1], T[:, 0]], 1)                                   # out of the curl
    W = np.interp(np.linspace(0, 1, 41), np.linspace(0, 1, 7), [0.032, 0.062, 0.076, 0.072, 0.058, 0.038, 0.014])
    LOCKS = [(j, 0.6, 0.2, L, w, c) for j, L, w, c in ((1, 0.12, 0.06, CREAM), (8, 0.135, 0.075, CREAM), (14, 0.14, 0.08, CREAM), (20, 0.135, 0.08, GOLD), (26, 0.13, 0.078, GOLD), (31, 0.125, 0.07, AMBER))]
    LOCKS += [(4, -0.62, -0.16, 0.085, 0.05, CREAM), (30, -0.5, -0.1, 0.1, 0.06, AMBER), (36, 0.1, 0.05, 0.115, 0.07, AMBER)]
    for i, (j, side, lean, L, w, c) in enumerate(LOCKS):
        q = Q[j] + N[j] * W[j] * side
        d, n = T[j] + N[j] * lean, N[j] * (1 if side > 0 else -1)
        P = [q, q + d * L * 0.4, q + d * L * 0.75 - n * L * 0.05, q + d * L - n * L * 0.06]          # bending over with the curl
        k.add(f"wisp{i}", outward(blade([at(*p) for p in P], [w * 0.4, w * 0.5, w * 0.3, 0.002], face, 0.85)), c, "tail", fuse=False)


def regalynx(src, out):
    k = Kit(src, coat="fur")
    add_body(k)
    add_mane(k)
    add_head(k)
    add_crown(k)
    add_tail(k)

    # --- the face: a small rose nose, a quiet mouth, two spots over the brows and two strokes on each cheek -------------------------
    k.add("nose", ell(H + (0, -0.127, -0.021), (0.013, 0.009, 0.0085), deform=lambda V: V * np.stack([1 + 0.45 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1)), NOSE, "head", fuse=False,
          surface="skin")
    k.decal(H + (0, -0.12, -0.04), (0, -1, -0.15), (0.0032, 0.011), INK, eps=0.003, rings=5, segs=24)
    k.decal(H + (0.013, -0.118, -0.052), unit(0.3, -1, -0.35), (0.0155, 0.0036), INK, up=(-0.28, 0, 1), eps=0.003, rings=5, segs=32, mirror=True)
    for (x, z, a, b, t) in ((0.082, -0.022, 0.017, 0.0052, 0.25), (0.078, -0.041, 0.014, 0.005, 0.45)):
        n = unit(0.72, -0.72, -0.15)
        k.decal(H + (x, -0.07, z), n, (a, b), SHADE, up=(-t * 0.7, -t * 0.7, 1), eps=0.003, rings=5, segs=32, mirror=True)
    k.decal(H + (0.021, -0.09, 0.043), unit(0.2, -1, 0.45), (0.0062, 0.009), SHADE, up=(0.35, 0, 1), eps=0.003, rings=5, segs=28, mirror=True)

    k.build(voxel=0.0062, smooth=4, band=0.006, wband=0.05)

    # --- the eyes: almonds lifted at their outer corners, rose, with a tall dark pupil ------------------------------------------------
    CI, CW, CR, CD, CP = srgb(INK), srgb("#FBE9E6"), srgb("#D4566A"), srgb("#8E2A40"), srgb("#3A0E1C")
    ALMOND = [(-1.0, -0.42), (-0.55, 0.32), (0.0, 0.66), (0.5, 0.78), (1.0, 0.72), (0.88, 0.12), (0.45, -0.52), (-0.1, -0.78), (-0.6, -0.72)]
    de = unit(0.45, -0.88, 0.06)
    E, _ = on_ell(H, HR, de)
    def eye(u, v):
        c = np.tile(CW, (len(u), 1))
        c[np.hypot((u - 0.02) / 0.6, (v - 0.02) / 0.8) < 1] = CD
        c[np.hypot((u - 0.02) / 0.46, (v + 0.04) / 0.66) < 1] = CR
        c[np.hypot((u - 0.02) / 0.17, (v - 0.02) / 0.6) < 1] = CP
        c[np.hypot((u + 0.2) / 0.15, (v - 0.32) / 0.2) < 1] = (1, 1, 1)
        return c
    LID = srgb("#EFD598")
    def lidded(look, half):
        """The look with its lids in the face's own gold and cream, which run into one another behind the eye."""
        def f(u, v):
            c = look(u, v)
            lid = np.abs(c - LID).max(axis=1) < 1e-6
            g = gilt(E[0] + u * half[0] * 0.88, E[2] + v * half[1])[:, None]
            return np.where(lid[:, None], srgb(CREAM) * (1 - g) + srgb(GOLD) * g, c)
        return f
    def eyes(state):
        shown = state in ("Open", "Fierce")
        half = (0.0275, 0.0198) if shown else (0.032, 0.024)
        if shown:
            k.decal(E, de, (0.0335, 0.0265), CI, eps=0.0035, rings=8, segs=56, outline=polygon(ALMOND), mirror=True, mirror_outline=True)
        k.decal(E + (0, 0, -0.0012 if shown else 0), de, half, lidded(eye_look(state, eye, LID, CI, line=0.18), half), eps=0.0055, rings=20, segs=56,
                outline=polygon(ALMOND), mirror=True, mirror_outline=True)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    regalynx(*args())
