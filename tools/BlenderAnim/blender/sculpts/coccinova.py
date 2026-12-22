# Coccinova (No. 2166 of our own, grown from Ledian; the male) sculpted from nothing on the skeleton and clips of the
# game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/coccinova.py -- <the export's Coccinova.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2166-Coccinova.jpg): Ledian come down to earth as a boxer: a slate
# violet head with two great blue eyes and small hooked jaws, a muscled dark trunk piped in orange, four arms in
# white boxing gloves with red cuffs held in guard, bent legs in plates with spurs at the calf and two-toed feet, and on
# its back, broad as the rest of it, a deep red dome of a shell with round spots that give a pale yellow light, as do
# the two small stars its feelers end in.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, lathe, hull, slab, boxy, srgb, inside, unit, spline, on_ell, polygon, outward, sibling, args

g_ = sibling("glacirune")
Bird, ramp = g_.Bird, g_.ramp
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

HEAD, TRUNK, ARM, PLATE, PLATE2, SEAM = "#676383", "#38344F", "#514D6D", "#444061", "#565274", "#1D1A2C"
RED, RED2, REDRIM, INNER, SPOT = "#D23B2F", "#A92C2B", "#B73029", "#17142A", "#F7FBB6"
GLOVE, GLOVE2, ORANGE, INK = "#EEF1F4", "#A9B0C0", "#E0922E", "#191C30"

H, HR = np.array([0, -0.065, 0.738]), np.array([0.121, 0.112, 0.1])


# ---- the shell --------------------------------------------------------------------------------------------------------------
TILT = math.radians(13)                                                    # its rim's plane leans, its top edge the nearer
BACK, UPWARD = np.array([0, math.cos(TILT), -math.sin(TILT)]), np.array([0, math.sin(TILT), math.cos(TILT)])
SC, SR = np.array([0, 0.132, 0.482]), np.array([0.268, 0.212, 0.292])          # its middle; its half width, depth, half height
LIP = -0.46                                                                # it wraps on past its widest, round toward the front


def dome(d, lift=0.0):
    """A point of the shell by a direction (across, back, up) from its middle, lifted off it."""
    d = np.asarray(d, float); d = d / np.linalg.norm(d, axis=-1, keepdims=True)
    n = d / SR; n = n / np.linalg.norm(n, axis=-1, keepdims=True)
    q = d * SR + n * lift
    return SC + q[..., :1] * np.array([1.0, 0, 0]) + q[..., 1:2] * BACK + q[..., 2:] * UPWARD


def add_shell(b):
    seg = 64
    prof = [(math.cos(a), math.sin(a)) for a in np.linspace(math.pi / 2, LIP, 21)]          # (share of the rim, share of the depth)
    a, c = math.cos(LIP), math.sin(LIP)
    prof += [(a - 0.022, c - 0.055), (a - 0.055, c - 0.06), (a - 0.085, c - 0.02), (a - 0.09, c + 0.12), (0.5, 0.0), (0.0, 0.06)]
    V, F = lathe((0, 0, 0), (0, 1.0, 0), prof, seg=seg)
    r = np.hypot(V[:, 0], V[:, 2]); depth = V[:, 1]
    W = SC + (V[:, :1] * SR[0]) * np.array([1.0, 0, 0]) + (V[:, 1:2] * SR[1]) * BACK + (V[:, 2:] * SR[2]) * UPWARD
    outer = np.abs(np.hypot(r, depth) - 1) < 0.004
    C = np.where(outer[:, None], srgb(RED), srgb(INNER))
    C[~outer & (r > a - 0.075) & (depth < c)] = srgb(REDRIM)
    g = np.clip((-0.35 - V[:, 2]) / 0.5, 0, 1)[:, None] * outer[:, None]
    C = C + (srgb(RED2) - C) * g
    b.add("shell", outward((W, F)), None, "body", tint=C, fuse=False, surface="shell")
    # the seam where the two cases meet
    b.add("seam", outward(tube([dome((0, math.cos(a), math.sin(a)), 0.001) for a in np.linspace(math.pi / 2 - LIP - 0.03, LIP + 0.03 - math.pi / 2, 31)], [0.0055] * 31, seg=8, per=2)), "#5E1820", "body", fuse=False, surface="shell")
    # the spots, each a pale lamp: one over its crest, three down each flank where both cameras see them, one on each back
    def spot(name, d, r1, r2):
        d = unit(*d); x = unit(*np.cross((0, 0, 1.0), d)); y = np.cross(d, x)
        m, rows = 28, ((0.0, 0.0065), (0.45, 0.0065), (0.8, 0.0058), (0.95, 0.0042), (1.0, -0.004))
        P = [dome(d, rows[0][1])]
        for q, h in rows[1:]:
            P += [dome(d + x * math.cos(t) * q * r1 + y * math.sin(t) * q * r2, h) for t in np.linspace(0, 2 * math.pi, m, endpoint=False)]
        F = [[0, 1 + (j + 1) % m, 1 + j] for j in range(m)]
        for i in range(len(rows) - 2):
            F += [[1 + i * m + j, 1 + i * m + (j + 1) % m, 1 + (i + 1) * m + (j + 1) % m, 1 + (i + 1) * m + j] for j in range(m)]
        F.append([1 + (len(rows) - 2) * m + j for j in range(m)])
        b.add(name, outward((np.array(P), F)), SPOT, "body", fuse=False, glow=SPOT)
    spot("spotcrest", (0, 0.42, 0.9), 0.2, 0.17)
    for s, nm in ((1, "R"), (-1, "L")):
        for i, (d, r1, r2) in enumerate((((0.8 * s, 0.0, 0.6), 0.2, 0.185), ((1.0 * s, -0.04, 0.03), 0.215, 0.205), ((0.8 * s, 0.02, -0.55), 0.19, 0.175), ((0.42 * s, 0.9, 0.0), 0.2, 0.195))):
            spot(f"spot{i}{nm}", d, r1, r2)


# ---- the body ---------------------------------------------------------------------------------------------------------------
def add_body(b):
    b.add("chest", ell((0, -0.012, 0.572), (0.112, 0.082, 0.09)), TRUNK, "body")
    b.add("pec", ell((0.048, -0.055, 0.575), (0.055, 0.044, 0.05), rot=(0, -8, 0)), TRUNK, "body", mirror=True)
    b.add("waist", tube([(0, 0, 0.53), (0, -0.006, 0.45), (0, 0.0, 0.38)], [0.08, 0.08, 0.086]), TRUNK, "body")
    b.add("abs", ell((0, -0.042, 0.45), (0.068, 0.05, 0.075)), TRUNK, "body")
    b.add("hips", ell((0, 0.004, 0.36), (0.1, 0.08, 0.065)), TRUNK, "body")
    b.add("neck", tube([(0, -0.01, 0.6), (0, -0.035, 0.67), (0, -0.05, 0.71)], [0.07, 0.06, 0.06]), TRUNK, "head")
    b.add("head", ell(H, HR), HEAD, "head")
    b.add("muzzle", ell(H + (0, -0.07, -0.045), (0.066, 0.05, 0.042)), HEAD, "head")
    # small hooked jaws under the face
    b.add("jaw", tube([H + p for p in ((0.036, -0.088, -0.066), (0.047, -0.104, -0.08), (0.04, -0.113, -0.098), (0.022, -0.112, -0.102))], [0.0175, 0.0155, 0.0115, 0.005], seg=12), PLATE2, "head", fuse=False, mirror=True, surface="shell")
    k = b.k
    for i, s in enumerate((1, -1)):
        k.decal(H + (0.0165 * s, -0.115, -0.028), unit(0.15 * s, -1, 0.05), (0.0048, 0.0078), INK, up=(-0.5 * s, 0, 1), eps=0.004, rings=4, segs=18)
    # its feelers, each to a star
    A = [H + p for p in ((0.046, -0.02, 0.088), (0.06, -0.026, 0.125), (0.085, -0.04, 0.152), (0.112, -0.055, 0.158))]
    b.add("feeler", outward(tube(A, [0.0135, 0.0125, 0.0115, 0.0105], seg=10, per=5)), PLATE, "head", fuse=False, mirror=True)
    for s, nm in ((1, "R"), (-1, "L")):
        c = A[-1] * (s, 1, 1) + np.array([0.012 * s, -0.008, 0.006])
        q = [(0.043 * (1 if i % 2 == 0 else 0.52) * math.cos(t), 0.043 * (1 if i % 2 == 0 else 0.52) * math.sin(t)) for i, t in enumerate(np.radians(90 + 36 * np.arange(10) + 8 * s))]
        n = unit(0.52, -0.85, 0.1) if s > 0 else unit(0.3, -0.95, 0.1)
        ex = unit(*np.cross((0, 0, 1.0), n))
        b.add(f"star{nm}", slab(q, c, ex, np.cross(n, ex), 0.022), SPOT, "head", fuse=False, glow=SPOT)


def add_piping(b):
    """The orange lines of the trunk: a collar to a point, a wedge under each breast, one on each hip."""
    k = b.k
    q = lambda P, s: polygon([(x * s, y) for x, y in P][::s])
    for s in (1, -1):
        k.decal((0.048 * s, -0.09, 0.632), unit(0.3 * s, -1, 0.35), (0.062, 0.034), ORANGE, eps=0.004, outline=q([(1.0, 0.95), (0.62, 0.95), (-0.35, -0.12), (-0.78, -0.3), (-0.78, -1.0), (0.0, -0.42)], s), rings=8, segs=80)
        k.decal((0.0752 * s, -0.09, 0.5042), unit(0.75 * s, -1, 0), (0.032, 0.034), ORANGE, eps=0.004, outline=q([(1.0, 0.95), (-0.9, 0.55), (0.1, -0.2), (0.85, -1.0)], s), rings=8, segs=80)
        k.decal((0.05 * s, -0.09, 0.4), unit(0.55 * s, -1, -0.05), (0.034, 0.05), ORANGE, eps=0.004, outline=q([(0.95, 1.0), (0.2, 0.7), (-0.1, 0.0), (-0.75, -1.0), (0.35, -0.55), (0.9, 0.1)], s), rings=8, segs=80)
    # the lines between the muscles
    for i, L in enumerate((((0, 0.54), (0, 0.5), (0, 0.45), (0, 0.395)), ((-0.05, 0.524), (-0.02, 0.518), (0.02, 0.518), (0.05, 0.524)), ((-0.05, 0.452), (0.0, 0.446), (0.05, 0.452)))):
        L = spline([(x, 0, z) for x, z in L], n=12)
        for j in range(11):
            a, c = L[j], L[j + 1]; d = c - a
            k.decal(((a[0] + c[0]) / 2, -0.09, (a[2] + c[2]) / 2), unit(6 * a[0], -1, 0), (0.0032, np.linalg.norm(d) * 0.62), SEAM, up=unit(*d), eps=0.003, rings=2, segs=10)


def add_legs(b):
    st = dict(fuse=False, mirror=True, surface="shell")
    HIP, KNEE, ANK = np.array([0.069, 0.0, 0.34]), np.array([0.132, -0.055, 0.236]), np.array([0.146, 0.012, 0.085])
    b.add("thigh", tube([HIP, (HIP + KNEE) / 2 + (0.008, -0.004, 0.006), KNEE], [0.07, 0.068, 0.052]), TRUNK, "leg{s}", mirror=True)
    b.add("shin", tube([KNEE, (KNEE + ANK) / 2, ANK, ANK - (0, 0.012, 0.035)], [0.05, 0.045, 0.038, 0.036]), TRUNK, "leg{s}", mirror=True)
    # the knee's plate, the greave and the spurs behind it
    f = unit(0.25, -1, 0.1); x = unit(*np.cross((0, 0, 1.0), f)); u = np.cross(f, x); K = KNEE + f * 0.034 + (0, 0, 0.002)
    P = [(0.0, 1.05), (0.85, 0.62), (0.95, -0.25), (0.45, -1.0), (-0.45, -1.0), (-0.95, -0.25), (-0.85, 0.62)]
    b.add("knee", hull([K + x * a * 0.045 + u * c * 0.055 - f * 0.03 for a, c in P] + [K + x * a * 0.04 + u * c * 0.05 for a, c in P] + [K + x * a * 0.022 + u * c * 0.03 + f * 0.019 for a, c in P], merge=6), PLATE2, "leg{s}", **st)
    d = unit(*(KNEE - ANK))
    b.add("greave", lathe(ANK, d, [(0, -0.008), (0.046, -0.008), (0.052, 0.0), (0.05, 0.016), (0.055, 0.05), (0.06, 0.085), (0.057, 0.112), (0.046, 0.122), (0, 0.122)], seg=26), PLATE, "leg{s}", **st)
    for i, t in enumerate((0.045, 0.092)):
        p = ANK + d * t + (0.004, 0.044, 0)
        b.add(f"spur{i}", outward(blade([p, p + (0.0, 0.026, 0.004), p + (0, 0.05, 0.026)], [0.017, 0.0125, 0.002], (1, 0, 0), 0.7)), PLATE2, "leg{s}", **st)
    # the foot: a heel, a domed instep and two great toes
    B = np.array([0.148, -0.01, 0.0]); q = math.radians(12); fw, sd = np.array([math.sin(q), -math.cos(q), 0]), np.array([math.cos(q), math.sin(q), 0])
    b.add("heel", outward(ell(B + (0, 0.026, 0.04), (0.047, 0.046, 0.04), deform=boxy(2.6), sub=3)), PLATE, "leg{s}", **st)
    b.add("instep", outward(ell(B + fw * 0.03 + (0, 0, 0.044), (0.05, 0.05, 0.04), rot=(12, 0, 12), deform=boxy(2.4), sub=3)), PLATE2, "leg{s}", **st)
    for i, s in enumerate((-1, 1)):
        b.add(f"toe{i}", outward(ell(B + fw * 0.083 + sd * s * 0.0275 + (0, 0, 0.0265), (0.0285, 0.043, 0.0265), rot=(0, 0, 12 + 7 * s), deform=boxy(2.6), sub=3)), PLATE, "leg{s}", **st)


def glove(b, name, bone, W, d, up, size=1.0, inward=1.0):
    """A boxing glove: the red cuff at the wrist, the round mitt, the thumb folded over it, one crease."""
    d = unit(*d); up = np.array(up, float); up = unit(*(up - d * (up @ d))); x = np.cross(d, up)              # x: toward the model's middle on +X
    x = x if x[0] < 0 else -x
    W = np.array(W, float); r = 0.066 * size
    st = dict(fuse=False, mirror=True)
    b.add(f"{name}cuff", lathe(W, d, [(0, -0.026), (0.047, -0.026), (0.0515, -0.02), (0.0535, 0.016), (0.0475, 0.024), (0, 0.024)], seg=30), RED, bone, surface="cloth", **st)
    b.add(f"{name}band", lathe(W, d, [(0, 0.014), (0.0565, 0.014), (0.0565, 0.026), (0, 0.026)], seg=30), RED2, bone, surface="cloth", **st)
    c = W + d * (0.024 + r * 0.82)
    M = np.stack([x, up, d])
    def egg(V):
        V = boxy(2.35)(V); t = (V[:, 2] + 1) / 2
        V[:, 0] *= 0.8 + 0.24 * t; V[:, 1] *= 0.8 + 0.24 * t
        return V
    V, F = ell((0, 0, 0), (r, r * 0.98, r * 1.08), deform=egg, sub=4)
    C = srgb(GLOVE) + (srgb(GLOVE2) - srgb(GLOVE)) * np.clip((-(V @ M)[:, 2] / r - 0.35) / 0.35, 0, 1)[:, None]
    b.add(f"{name}mitt", outward((V @ M + c, F)), None, bone, tint=C, surface="leather", **st)
    T = [c + x * r * 0.72 + up * r * 0.5 - d * r * 0.72, c + x * r * 1.02 + up * r * 0.62 - d * r * 0.1, c + x * r * 0.86 + up * r * 0.55 + d * r * 0.5]
    b.add(f"{name}thumb", outward(tube(T, [r * 0.34, r * 0.38, r * 0.31], seg=14, per=5)), GLOVE, bone, surface="leather", **st)
    L = [c + (x * a + up * h + d * z) * r for a, h, z in ((0.85, 0.02, 0.62), (0.72, -0.12, 0.86), (0.35, -0.24, 1.06), (-0.05, -0.2, 1.12))]
    b.add(f"{name}crease", outward(tube(L, [0.002, 0.0042, 0.0042, 0.002], seg=6, per=4)), GLOVE2, bone, **st)


def add_arms(b):
    for i, (S, E, W, d, r) in enumerate((((0.108, 0.0, 0.605), (0.198, 0.022, 0.52), (0.226, -0.1, 0.532), (-0.1, -1, 0.14), 0.041), ((0.094, -0.005, 0.51), (0.19, 0.02, 0.437), (0.21, -0.095, 0.393), (-0.13, -1, -0.12), 0.036))):
        S, E, W = (np.array(p) for p in (S, E, W)); bone = f"arm{{s}}{i}"
        b.add(f"deltoid{i}", ell(S + (0.012, -0.004, -0.004), (r * 1.3, r * 1.3, r * 1.38)), ARM, bone, mirror=True)
        b.add(f"upper{i}", tube([S, (S + E) / 2 + (0.01, -0.004, 0.006), E], [r * 1.05, r * 1.08, r * 0.86]), ARM, bone, mirror=True)
        b.add(f"fore{i}", tube([E, (E + W) / 2 + (0.006, 0, -0.004), W], [r * 0.9, r * 1.04, r * 0.82]), ARM, bone, mirror=True)
        glove(b, f"glove{i}", bone, W + unit(*d) * 0.012, d, (0, 0, 1), size=1.05 if i == 0 else 1.02)


ROUND = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]


def look(u, v):
    """A great wet eye: dark above, clear blue below, a wide glint and a small one."""
    r = np.hypot(u, v)
    t = np.clip((v + 0.85) / 1.5, 0, 1)
    c = ramp(t, [(0, "#8CCBE6"), (0.35, "#6BB0D6"), (0.62, "#467EA8"), (1, "#2F4F74")])
    c[np.hypot(u / 0.5, (v - 0.02) / 0.52) < 1] = srgb("#223B5C")
    low = (np.hypot(u / 0.72, (v + 0.12) / 0.74) < 1) & (np.hypot(u / 0.72, (v - 0.22) / 0.74) > 1)
    c[low & (v < 0)] = srgb("#A7DDF0")
    c[r > 0.92] = srgb("#27405F")
    c[np.hypot((u + 0.24) / 0.3, (v - 0.42) / 0.3) < 1] = (1, 1, 1)
    c[np.hypot((u - 0.36) / 0.13, (v - 0.52) / 0.13) < 1] = (1, 1, 1)
    return c


def coccinova(src, out):
    k = Kit(src, coat="shell")
    b = Bird(k)
    add_shell(b)
    add_body(b)
    add_legs(b)
    add_piping(b)
    add_arms(b)
    b.build(voxel=0.0078, smooth=4, band=0.008, wband=0.02)
    n = unit(0.7, -0.76, 0.1)
    p, _ = on_ell(H + (0, 0, 0.006), HR, n)
    E = [(steady(k, p * (s, 1, 1), n * (s, 1, 1), up=(-0.16 * s, 0, 1), reach=0.0026), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0475, 0.0585), ROUND, look, HEAD, INK, rimwide=1.12, shut=1.0, line=0.13, rings=30, segs=80))
    k.export(out)


if __name__ == "__main__":
    coccinova(*args())
