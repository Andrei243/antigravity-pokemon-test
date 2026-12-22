# Pyreon (No. 2136 of our own, grown from Flareon) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pyreon.py -- <the export's Pyreon.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2136-Pyreon.jpg): Flareon grown to its full fire: its coat a deeper
# rust that runs to soot at the feet, its ears half as long again, the pompadour a sweep of amber hair that streams away
# behind it, the mane so full that the head sits in it, cream at its heart and amber at its hem, with small flames
# standing on it wherever a lock ends, and a tail as tall as the beast that is one great tongue of fire.
# One of the family of the eight: its frame, its head and its eyes' make are naiadeon.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, on_ell, spread, spline, outward, sibling, args

n8 = sibling("naiadeon")
kir = sibling("kirinine")
lick = kir.lick

COAT, SHADE, SOOT, LINING = "#DB6A2C", "#B4481F", "#35261F", "#7E3419"
CREAM, CREAM2, AMBER, HEM = "#FBE8B4", "#F6D592", "#F0B25C", "#E08B42"
HAIR, HAIR2 = "#F49A3E", "#E4742C"
FIRE = ("#B23F1E", "#DC6428", "#F18A33", "#FAB04C")
FLAME, HEART, BROW, INK = "#F46A22", "#FFE27A", "#F8BE62", "#2A120B"

F = n8.Frame(leg_x=0.064, fore_y=-0.1, hind_y=0.148, back=0.395, belly=0.193, girth=0.088, head=(0, -0.195, 0.535), size=1.06, stout=0.98, snout=(1.0, 0.94, 0.95))
CAM = unit(0.52, -0.85, 0.1)


def blaze(k, name, at, size, bone, lean=0.12, mirror=False, face=CAM):
    """A small flame of its own light, flicked to one side, its pale heart showing on both its faces."""
    at = np.array(at, float); s = unit(*np.cross((0, 0, 1.0), face)); z = np.array([0, 0, 1.0])
    P = [at - z * size * 0.12, at + z * size * 0.14, at + s * size * 0.07 + z * size * 0.42, at - s * size * 0.05 + z * size * 0.7, at + s * size * lean + z * size]
    k.add(name, lick(P, [size * 0.12, size * 0.23, size * 0.17, size * 0.085, 0.0015], face, 0.6), FLAME, bone, fuse=False, glow=FLAME, mirror=mirror)
    for g in (1, -1):
        q = at + unit(*face) * size * 0.085 * g
        k.add(f"{name}heart{g}", lick([q - z * size * 0.05, q + z * size * 0.1, q + s * size * 0.035 + z * size * 0.3, q - s * size * 0.0 + z * size * 0.55], [size * 0.07, size * 0.145, size * 0.095, 0.0012], face, 0.55), HEART, bone, fuse=False,
              glow=HEART, mirror=mirror)


def lay(k, name, p, n, d, L, w, colour, bone, flick=0.12, f=0.5, sway=0.05, mirror=False, sunk=0.45):
    """A lock lying on a mass: its root sunk, its last quarter lifting clear."""
    p, n = np.array(p, float), unit(*n); d = np.array(d, float); d = unit(*(d - n * (n @ d))); s = np.cross(n, d)
    P = [p - d * L * 0.2 - n * w * sunk, p + d * L * 0.2 + n * w * 0.12, p + d * L * 0.52 + n * w * 0.12 + s * L * sway, p + d * L * 0.8 + n * L * flick * 0.42 + s * L * sway * 0.6, p + d * L + n * L * flick - s * L * sway]
    k.add(name, lick(P, [w * 0.72, w, w * 0.95, w * 0.55, 0.002], n, f), colour, bone, fuse=False, mirror=mirror)


# ---- the ruff ---------------------------------------------------------------------------------------------------------------
RC, RR = np.array([0, -0.125, 0.4]), np.array([0.158, 0.13, 0.122])


def add_ruff(k):
    k.add("ruff", ell(RC, RR, rot=(14, 0, 0)), AMBER, "body")
    k.add("bib", ell((0, -0.175, 0.33), (0.105, 0.075, 0.12)), CREAM2, "body")
    k.add("collar", ell((0, -0.1, 0.475), (0.125, 0.105, 0.065)), CREAM2, "body")
    rs = np.random.RandomState(2136)
    n = 0
    # rows from the hem up, each over the one below; every lock leaves the neck and falls
    for r, (el, count, L, w) in enumerate(((-40, 15, 0.145, 0.029), (-15, 17, 0.15, 0.031), (10, 17, 0.15, 0.031), (34, 16, 0.14, 0.03), (56, 12, 0.12, 0.028))):
        for i in range(count):
            a = 2 * math.pi * (i + 0.5 * (r % 2) + rs.uniform(-0.12, 0.12)) / count                  # from straight ahead
            e = math.radians(el)
            front = math.cos(a)
            if r == 0 and front < -0.2:                                                              # there is only back under it there
                continue
            d = np.array([math.sin(a) * math.cos(e), -front * math.cos(e), math.sin(e)])
            p, nr = on_ell(RC, RR, d)
            if r == 4 and front > 0.4:
                continue
            t = np.array([math.sin(a) * 0.55, -front * 0.12 + 0.45 * (front < 0), -1.0])
            deep = r * 0.8 + 1.4 * max(front, 0) + rs.uniform(-0.5, 0.5)
            c = HEM if deep < 0.6 else AMBER if deep < 2.0 else CREAM2 if deep < 3.2 else CREAM
            lay(k, f"ruff{n}", p, nr, t, L * rs.uniform(0.9, 1.15), w, c, "body", flick=0.26 if r < 3 else 0.2, sway=rs.uniform(-0.1, 0.1))
            n += 1
    # the bib: cream, to a point between the forelegs
    for i, (x, z, L, c) in enumerate(((0.0, 0.25, 0.115, AMBER), (0.04, 0.262, 0.1, AMBER), (0.075, 0.285, 0.095, HEM), (0.026, 0.315, 0.12, CREAM2), (0.066, 0.335, 0.115, CREAM2), (0.0, 0.365, 0.125, CREAM), (0.046, 0.395, 0.12, CREAM), (0.09, 0.4, 0.115, CREAM2))):
        y = -0.175 - 0.076 * math.sqrt(max(1 - (x / 0.115) ** 2 - ((z - 0.33) / 0.15) ** 2, 0.02))
        for s in ((1, -1) if x else (1,)):
            lay(k, f"bib{i}{s}", (x * s, y, z), (x * s * 6, -1, 0.05), (0.1 * s * (x > 0.05) - 0.1 * s * (z < 0.3), 0.1, -1), L, 0.036, c, "body", flick=0.1, sway=0.05 * s)
    # the flames that stand on it, where the locks end: at the sides, on the breast and behind
    for i, (a, z, s, l) in enumerate(((66, 0.445, 0.145, 0.2), (98, 0.42, 0.125, 0.16), (80, 0.335, 0.1, 0.16))):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), (z - RC[2]) / 0.13])
        p, nr = on_ell(RC, RR, d)
        blaze(k, f"blaze{i}", p + nr * (0.03 if i < 2 else 0.045), s, "body", lean=l, mirror=True)
    for i, (x, y, z, s, l) in enumerate(((0.06, -0.282, 0.3, 0.1, -0.14), (-0.058, -0.285, 0.285, 0.11, 0.14), (0.07, 0.0, 0.475, 0.1, 0.18), (-0.07, 0.0, 0.47, 0.1, -0.18), (-0.0, 0.022, 0.44, 0.085, 0.14))):
        blaze(k, f"spark{i}", (x, y, z), s, "body", lean=l)


# ---- the tail: a tongue of fire, laid out in a plane that runs back and out to its right ---------------------------------------
B, Z, O = unit(0.6, 0.8, 0), np.array([0, 0, 1.0]), np.array([0.0, 0.17, 0.0])
N = np.cross(B, Z)


def tail_at(b, z, o=0.0):
    return O + B * b + Z * z + N * o


SPINE = [(0.0, 0.29), (0.095, 0.325), (0.185, 0.415), (0.21, 0.525), (0.205, 0.615), (0.25, 0.68), (0.275, 0.735), (0.255, 0.79)]
WIDE = [0.04, 0.09, 0.156, 0.156, 0.108, 0.062, 0.03, 0.004]


def add_tail(k):
    S = spline([(b, z, 0) for b, z in SPINE], n=81)[:, :2]
    W = np.interp(np.linspace(0, 1, 81), np.linspace(0, 1, 8), WIDE)
    T = np.gradient(S, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    M = np.stack([T[:, 1], -T[:, 0]], 1)                                          # to the outside: away from the body
    V, Fc = tube([tail_at(*p) for p in SPINE], WIDE, seg=24, per=8)
    V = V - np.outer(((V - O) @ N) * (1 - 0.58), N)
    k.add("tail", (V, Fc), FIRE[1], "tail")
    k.add("tailroot", ell((0, 0.165, 0.29), (0.055, 0.05, 0.05)), COAT, "tail")
    # amber at its heart, rust at its foot and edges
    def share(P):
        q = np.stack([(P - O) @ B, P[:, 2]], 1)
        j = np.concatenate([((q[a:a + 4000, None, :] - S[None]) ** 2).sum(2).argmin(1) for a in range(0, len(q), 4000)])
        return j, ((q - S[j]) * M[j]).sum(1) / W[j]
    def glow(P):
        j, o = share(P)
        return inside(np.abs(o + 0.12) - 0.42, 0.22) * smoothstep(14, 30, j) * smoothstep(70, 46, j)
    k.paint(glow, FIRE[2], on=["tail"])
    k.paint(lambda P: (lambda j, o: smoothstep(26, 8, j) * 0.8 + 0.7 * smoothstep(0.45, 0.85, o) * smoothstep(60, 40, j))(*share(P)), FIRE[0], on=["tail"])
    # locks along it on both its faces: they follow the spine and part from it outward, palest at the heart
    n = 0
    rs = np.random.RandomState(77)
    for face in (1, -1):
        for o, tone, starts, w in ((-0.62, 1, (6, 20, 34), 0.033), (0.62, 0, (4, 17, 30, 44), 0.034), (-0.25, 2, (10, 26, 42), 0.033), (0.25, 2, (8, 23, 38), 0.034), (0.0, 3, (16, 34), 0.031)):
            for j0 in starts:
                J = np.minimum([j0, j0 + 9, j0 + 18, j0 + 26], 80)
                curl = np.sign(o) if o else (1 if n % 2 else -1)
                P = [tail_at(*(S[j] + M[j] * W[j] * o * g), face * W[j] * 0.58 * math.sqrt(max(1 - (o * g) ** 2, 0.05)) * 0.99) for j, g in zip(J, (0.9, 1.0, 1.08, 1.2))]
                j = J[-1]; L = 0.1 * rs.uniform(0.85, 1.25)
                d = T[j] + M[j] * curl * 0.45; d = d / np.linalg.norm(d); m = np.array([d[1], -d[0]]) * curl
                q = S[j] + M[j] * W[j] * o * 1.2
                off = face * W[j] * 0.45 * math.sqrt(max(1 - min(o * 1.2, 0.98) ** 2, 0.05))
                P += [tail_at(*(q + d * L * 0.55 + m * L * 0.08), off), tail_at(*(q + d * L - m * L * 0.16), off * 0.8)]
                k.add(f"fire{n}", lick(P, [w * 0.35, w * 0.85, w, w * 0.8, w * 0.45, 0.002], N, 0.62), FIRE[tone if j0 > 9 or tone < 2 else 1], "tail", fuse=False)
                n += 1
    # and the tongues that break its outline
    for i, (j, side, L, w, tone, lean) in enumerate(((14, 1, 0.1, 0.034, 0, 0.75), (26, 1, 0.11, 0.036, 0, 0.6), (38, 1, 0.115, 0.036, 1, 0.45), (50, 1, 0.1, 0.032, 1, 0.4), (62, 1, 0.075, 0.024, 1, 0.5), (24, -1, 0.1, 0.034, 1, 0.55), (36, -1, 0.115, 0.036, 1, 0.42), (48, -1, 0.105, 0.032, 2, 0.4), (58, -1, 0.08, 0.026, 1, 0.45))):
        b = S[j] + M[j] * W[j] * side * 0.72
        d = T[j] + M[j] * side * lean; d = d / np.linalg.norm(d); m = np.array([-d[1], d[0]]) * side
        P = [b - d * L * 0.2, b + d * L * 0.25, b + d * L * 0.6 - m * L * 0.04, b + d * L * 0.88 + m * L * 0.1, b + d * L * 1.02 + m * L * 0.26]
        k.add(f"tongue{i}", lick([tail_at(*p) for p in P], [w * 0.7, w, w * 0.8, w * 0.42, 0.002], N, 0.9), FIRE[tone], "tail", fuse=False)


# ---- the head -----------------------------------------------------------------------------------------------------------------
def add_face(k):
    f, s = F, F.size
    at = f.at
    # tall ears, dark within, a wisp at the root of each
    E = [at(0.056, 0.0, 0.058), at(0.084, 0.006, 0.122), at(0.113, 0.014, 0.195), at(0.132, 0.02, 0.272)]
    face = (0.32, -1, 0.12)
    k.add("ear", lick(E, [0.042, 0.043, 0.027, 0.002], face, 0.36), COAT, "ear{s}", fuse=False, mirror=True)
    k.add("earroot", ell(at(0.058, 0.004, 0.064), (0.038, 0.026, 0.03)), COAT, "ear{s}", mirror=True)
    k.add("earin", lick([p + np.array((0.003, -0.0125, 0.0)) for p in (at(0.066, -0.004, 0.072), E[1], E[2], at(0.126, 0.018, 0.245))], [0.02, 0.0285, 0.0165, 0.002], face, 0.3), LINING, "ear{s}", fuse=False, mirror=True)
    for i, (d, L) in enumerate((((-0.05, -0.1, 1), 0.06), ((0.35, -0.1, 1), 0.055))):
        p = at(0.06 + 0.014 * i, -0.032, 0.054)
        k.add(f"earwisp{i}", lick([p, p + unit(*d) * L * 0.5, p + unit(*d) * L], [0.012, 0.0105, 0.0015], (0.3, -1, 0), 0.55), COAT, "ear{s}", fuse=False, mirror=True)
    # the hair: a sweep up off the brow and back between the ears, streaming away in one long parted tress
    k.add("hairmass", ell(at(0, -0.018, 0.078), (0.056 * s, 0.075 * s, 0.045 * s), rot=(-12, 0, 0)), HAIR, "head")
    for i, (x, x1, w, c) in enumerate(((0.0, 0.0, 0.026, HAIR), (0.02, 0.026, 0.025, HAIR2), (-0.02, -0.028, 0.025, HAIR), (0.038, 0.05, 0.023, HAIR), (-0.038, -0.052, 0.023, HAIR2))):
        P = [at(x * 0.45, -0.107 + 3 * x * x, 0.034 + 0.5 * abs(x)), at(x, -0.098, 0.074), at(x1, -0.052, 0.118 - 8 * x * x), at(x1 * 1.05, 0.015, 0.122 - 8 * x * x), at(x1, 0.075, 0.102 - 8 * x * x), at(x1 * 1.2, 0.125, 0.118 - 8 * x * x)]
        k.add(f"hair{i}", lick(P, [0.004, w * 0.85 * s, w * s, w * s, w * 0.7 * s, 0.002], (0, -0.5, 1), 0.8), c, "head", fuse=False)
    T = [at(0.0, 0.0, 0.09), at(0.008, 0.09, 0.106), at(0.03, 0.17, 0.088), at(0.07, 0.245, 0.075), at(0.11, 0.305, 0.105), at(0.15, 0.35, 0.158)]
    k.add("tress", lick(T, [0.036, 0.042, 0.045, 0.042, 0.028, 0.002], (0.8, -0.5, 0.1), 0.4), HAIR, "head", fuse=False)
    k.add("tress2", lick([p + np.array((-0.006, 0.0, -0.026)) for p in T[:3]] + [at(0.058, 0.235, 0.03), at(0.1, 0.3, 0.03)], [0.03, 0.034, 0.034, 0.022, 0.002], (0.8, -0.5, 0.1), 0.45), HAIR2, "head", fuse=False)
    k.add("tress3", lick([p + np.array((0.006, -0.004, 0.022)) for p in T[1:4]] + [at(0.094, 0.29, 0.135)], [0.012, 0.018, 0.017, 0.002], (0.8, -0.5, 0.1), 0.6), "#FBB45C", "head", fuse=False)
    # the cheeks' points
    for i, (z, d, L) in enumerate(((-0.012, (0.8, 0.7, -0.05), 0.075), (-0.044, (0.75, 0.65, -0.4), 0.08))):
        p = at(0.074, -0.018, z); d = unit(*d)
        k.add(f"cheekpt{i}", lick([p - d * 0.01, p + d * L * 0.4, p + d * L], [0.026, 0.022, 0.0015], (0.6, -0.9, 0.1), 0.6), COAT, "head", fuse=False, mirror=True)
    k.add("nose", ell(at(0, -0.156, -0.025), (0.0185 * s, 0.0115 * s, 0.0135 * s), sub=3), "#2B1D18", "head", fuse=False, surface="skin")
    # two amber spots for brows
    c, n = on_ell(f.H, f.HR, (0.42, -0.74, 0.5))
    k.decal(c, n, (0.0185 * s, 0.0088 * s), BROW, up=(-0.55, 0, 1), eps=0.0035, rings=6, segs=30, mirror=True)
    n8.add_mouth(k, f, INK, wide=0.036, smile=0.6)


def pyreon(src, out):
    k = Kit(src, coat="fur")
    n8.add_trunk(k, F, COAT)
    n8.add_paws(k, F, COAT, "#1C1310")
    n8.add_head(k, F, COAT)
    legs = ["leg", "paw", "hind", "hpaw", "shoulder", "thigh"]
    k.paint(lambda P: smoothstep(0.155, 0.07, P[:, 2]), SOOT, on=legs)
    k.paint(lambda P: 0.55 * inside(P[:, 2] - F.belly - 0.015, 0.025) * (P[:, 2] > 0.18), SHADE, on=["middle", "chest", "rump"])
    add_ruff(k)
    add_tail(k)
    add_face(k)
    k.build(voxel=0.0074, smooth=4, band=0.006, wband=0.04)
    n8.family_eyes(k, F, n8.iris("#F6B02E", "#B05A14", "#3A1408", "#FFDC7E", slit=0.27), COAT, INK, half=(0.035, 0.0265))
    k.export(out)


if __name__ == "__main__":
    pyreon(*args())
