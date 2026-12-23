# Eclipseon (No. 2197 of our own, grown from Umbreon) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/eclipseon.py -- <the export's Eclipseon.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/johto/2197-Eclipseon.jpg): Umbreon at the moon's own dark: a coat of night
# blue gone to charcoal down the legs, ears half as long again with one black band where the gold ones were, a great
# black mane that lies from the crown over the withers and falls to a point between the forelegs, its gold rings turned
# to eclipses, black discs in thin crescents of pale light on brow, shoulders and haunches, and a long bare tail that
# ends in a black flame with a new moon in it.
# One of the family of the eight: its frame, its head and its eyes' make are naiadeon.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, sheet, srgb, inside, smoothstep, tri, unit, frames, on_ell, spline, outward, sibling, args

n8 = sibling("naiadeon")
g = sibling("glacirune")
Bird, ramp = g.Bird, g.ramp
kir = sibling("kirinine")
lick = kir.lick
lay = sibling("pyreon").lay

COAT, SHADE, LEG, LEG2 = "#3B4A6B", "#303C57", "#41454F", "#353942"
MANE, MANE2, MANE3 = "#171B24", "#1F2530", "#2A3140"
BAND, LINING, DISC, RIM, INK, NOSE = "#161B28", "#2B2F38", "#10131C", "#F6E6C2", "#0C0F18", "#191A20"

F = n8.Frame(leg_x=0.059, fore_y=-0.105, hind_y=0.158, back=0.402, belly=0.198, girth=0.077, head=(0, -0.198, 0.556), size=1.1, stout=0.96, snout=(0.98, 0.86, 0.92))


def add_coat(k):
    f = F
    jag = lambda P, a, h: h * tri(np.arctan2(P[:, 0], P[:, 1]) * a)
    # charcoal up the legs, higher before than behind, to a torn edge
    k.paint(lambda P: inside(P[:, 2] - 0.185 - 0.35 * (P[:, 1] - f.fore_y) - jag(P, 9, 0.008), 0.004) * (P[:, 1] < 0.02), LEG, on=["leg", "paw", "shoulder"])
    k.paint(lambda P: inside(P[:, 2] - 0.178 - 0.55 * (P[:, 1] - f.hind_y) - jag(P, 9, 0.008), 0.004) * (P[:, 1] > 0.02), LEG, on=["hind", "hpaw", "thigh"])
    k.paint(lambda P: 0.6 * inside(P[:, 2] - f.belly - 0.02, 0.025) * (P[:, 1] > -0.08), SHADE, on=["middle", "chest", "rump"])
    for y in (f.fore_y - 0.074,):
        for dx in (-0.0105, 0.0115):
            k.decal((f.leg_x + 0.006 + dx, y, 0.018), (dx * 6, -1, 0.35), (0.003, 0.0135), "#23262E", eps=0.003, rings=4, segs=18, mirror=True)


# ---- the eclipses: a black disc laid on the body, and round it a crescent that gives its own light ------------------------
def eclipse(k, tree, name, c, n, half, thin, shift, bone, mirror=False, up=(0, 0, 1.0), disc=True):
    """The crescent is what lies between an oval of half sizes `half` and a smaller one (thin of it) moved by shift."""
    c, n = np.array(c, float), unit(*n)
    x = unit(*np.cross(up, n)); y = np.cross(n, x)
    if disc:
        k.decal(c, n, (half[0] * 0.97, half[1] * 0.97), DISC, up=up, eps=0.0035, rings=8, segs=48, mirror=mirror)
    m = 48; G = np.zeros((m + 1, 3, 3))
    for i in range(m + 1):
        a = 2 * math.pi * i / m; o = np.array([math.cos(a), math.sin(a)]); q = np.array([shift[0], shift[1]]) + o * thin
        for j, w in enumerate((0.0, 0.5, 1.0)):
            u, v = q + (o - q) * w
            p = c + x * u * half[0] + y * v * half[1]
            h = tree.ray_cast(Vector(p + n * 0.25), Vector(-n))
            G[i, j] = (np.array(h[0]) if h[0] is not None else p) + n * 0.0028
    G[m] = G[0]
    k.add(name, outward(sheet(lambda u, v: G, m + 1, 3, 0.0075)), RIM, bone, fuse=False, mirror=mirror, glow=RIM)


def add_eclipses(k, tree):
    f = F
    c, n = on_ell(f.H, f.HR, (0.0, -0.74, 0.66))
    eclipse(k, tree, "brow", c, n, (0.03, 0.037), 0.77, (0.14, 0.1), "head")
    eclipse(k, tree, "shoulder", (f.leg_x + 0.05, f.fore_y + 0.022, f.belly + 0.05), (1, 0.05, 0.12), (0.0345, 0.05), 0.79, (0.125, 0.1), "leg{s}", mirror=True)
    eclipse(k, tree, "haunch", (f.leg_x + 0.06, f.hind_y + 0.01, f.belly + 0.075), (1, 0.1, 0.12), (0.0365, 0.052), 0.79, (0.125, 0.1), "hind{s}", mirror=True)


# ---- the ears -------------------------------------------------------------------------------------------------------------
def cup(line, wide, face, depth, thick, a=0.0, z=1.0, narrow=1.0, lift=0.0, nv=9, n=31):
    """An ear's blade along line (zenitheon.py's way): wide its half width along it, its edges come forward by depth."""
    P = spline(line, n=61); T, A, B = frames(P, face=face)
    W = np.interp(np.linspace(0, 1, 61), np.linspace(0, 1, len(wide)), wide)
    t = np.linspace(a, z, n); s = np.linspace(-1, 1, nv); q = t * 60; j = np.arange(61)
    at = lambda M: np.stack([np.interp(q, j, M[:, c]) for c in range(3)], -1)
    C, S, N, w = at(P), at(A), at(B), np.interp(q, j, W)
    end = np.sqrt(np.clip(np.minimum((t - a) / 0.05, (z - t) / 0.06) if narrow < 1 else np.ones(n), 0.02, 1))
    G = C[:, None] + S[:, None] * (s[None, :, None] * (w * narrow * end)[:, None, None]) + N[:, None] * ((w[:, None] * depth * (s[None] * narrow) ** 2) + lift)[..., None]
    return outward(sheet(lambda u, v: G, n, nv, thick)), np.tile(np.repeat(t, nv), 2)


def add_ears(b):
    at = F.at
    E = [at(0.05, 0.006, 0.05), at(0.064, 0.01, 0.112), at(0.082, 0.016, 0.176), at(0.098, 0.022, 0.238), at(0.105, 0.026, 0.296)]
    W = np.array([0.036, 0.0435, 0.047, 0.0465, 0.043, 0.036, 0.027, 0.0145, 0.0006]) * F.size
    face = (0.42, -1, 0.05)
    stops = lambda c: [(0, c), (0.6, c), (0.606, BAND), (0.735, BAND), (0.741, c), (1, c)]
    shp, t = cup(E, W, face, 0.55, 0.0105)
    b.add("ear", shp, None, "ear{s}", tint=ramp(t, stops(COAT)), fuse=False, mirror=True)
    shp, t = cup(E, W, face, 0.55, 0.005, a=0.06, z=0.93, narrow=0.68, lift=0.0075)
    b.add("earin", shp, None, "ear{s}", tint=ramp(t, stops(LINING)), fuse=False, mirror=True)
    b.add("earroot", ell(at(0.053, 0.01, 0.055), (0.038, 0.028, 0.03), rot=(0, 20, 0)), COAT, "ear{s}", mirror=True)
    P = spline(E, n=61); T, A, B = frames(P, face=face)
    for i, (j, o, L) in enumerate(((3, 0.55, 0.075), (4, 0.15, 0.085), (3, -0.35, 0.06))):
        w = 0.042; p = P[j] + A[j] * o * w + B[j] * 0.014; d = unit(*(T[j] - A[j] * o * 0.25))
        b.add(f"eartuft{i}", lick([p - d * L * 0.2, p + d * L * 0.25, p + d * L * 0.62, p + d * L], [0.012, 0.0145, 0.009, 0.001], B[j], 0.4), COAT, "ear{s}", fuse=False, mirror=True)
    # a torn lock standing off the outer root of each
    for i, (d, L) in enumerate((((1, 0.1, 0.25), 0.05), ((1, 0.15, -0.35), 0.045))):
        p = at(0.082, 0.004, 0.052 - 0.02 * i); d = unit(*d)
        b.add(f"earlock{i}", lick([p - d * L * 0.4, p + d * L * 0.3, p + d * L], [0.015, 0.012, 0.001], (0.2, -1, 0.1), 0.55), COAT, "ear{s}", fuse=False, mirror=True)


# ---- the mane -------------------------------------------------------------------------------------------------------------
MC, MR = np.array([0, -0.088, 0.432]), np.array([0.122, 0.108, 0.108])


def add_mane(k):
    k.add("mane", ell(MC, MR, rot=(20, 0, 0)), MANE, "body")
    k.add("manebib", ell((0, -0.158, 0.345), (0.09, 0.066, 0.115)), MANE, "body")
    k.add("manetop", ell((0, -0.115, 0.505), (0.098, 0.085, 0.06)), MANE, "head")
    k.add("manenape", ell((0, -0.105, 0.55), (0.08, 0.062, 0.07), rot=(25, 0, 0)), MANE, "head")
    rs = np.random.RandomState(2197)
    tone = lambda i: (MANE, MANE2, MANE, MANE3)[i % 4]
    n = 0
    # over the withers and round the sides: long locks that lie back and down, each tip flicking clear
    for r, (z, L, w, A) in enumerate(((0.4, 0.118, 0.034, (52, 90, 126, 160)), (0.45, 0.155, 0.038, (48, 80, 112, 146)), (0.503, 0.145, 0.036, (64, 98, 132, 164)), (0.545, 0.125, 0.034, (84, 118, 152)), (0.59, 0.12, 0.031, (128, 162)))):
        for a0 in A:
            for s in (1, -1):
                a = math.radians(a0 + rs.uniform(-5, 5)); d = np.array([math.sin(a) * s, -math.cos(a), 0])
                h = min(max((z - MC[2]) / 0.125, -0.92), 0.78 if r == 4 else 0.92); e = math.sqrt(1 - h * h)
                p = np.array([MC[0], MC[1] + 0.18 * (z - MC[2]) * -1, 0]) + d * np.array([MR[0], MR[1], 0]) * max(e, 0.62) * 1.0 + (0, 0, z)
                nr = unit(*(d * 1.0 + (0, 0, 0.75 * h)))
                back = -math.cos(a)                                                      # 1 straight behind
                t = np.array([d[0] * 0.35, 0.35 + 0.75 * max(back, 0), -0.8 + 0.35 * r * 0.4])
                lay(k, f"mane{n}", p - nr * 0.008, nr, t, L * rs.uniform(0.92, 1.12), w, tone(n + r), "head" if r >= 3 else "body", flick=0.3, sway=0.08 * s, f=0.55)
                n += 1
    # the breast: it falls to a point between the forelegs
    for i, (x, z, L, w, c) in enumerate(((0.0, 0.302, 0.135, 0.036, MANE2), (0.036, 0.315, 0.115, 0.034, MANE), (0.072, 0.335, 0.11, 0.033, MANE3), (0.102, 0.36, 0.11, 0.032, MANE2),
                                         (0.018, 0.375, 0.13, 0.037, MANE), (0.056, 0.395, 0.125, 0.036, MANE2), (0.094, 0.42, 0.12, 0.034, MANE), (0.0, 0.44, 0.12, 0.036, MANE3), (0.044, 0.452, 0.115, 0.035, MANE), (0.084, 0.475, 0.11, 0.033, MANE2))):
        y = -0.158 - 0.07 * math.sqrt(max(1 - (x / 0.115) ** 2 - ((z - 0.36) / 0.17) ** 2, 0.03))
        for s in ((1, -1) if x else (1,)):
            lay(k, f"bib{i}{s}", (x * s, y, z), (x * s * 7, -1, 0.05), (x * s * 2.2, 0.12, -1), L, w, c, "body", flick=0.12, sway=0.06 * s, f=0.55)


# ---- the tail: a bare cord that sinks behind it and a black flame that stands at its end, turned to its right ---------------
B, Z = unit(0.6, 0.8, 0), np.array([0, 0, 1.0])
N = np.cross(B, Z)
O = np.array([0.0, 0.2, 0.0])


def add_tail(k):
    at = lambda b, z, o=0.0: O + B * b + Z * z + N * o
    k.add("tail", tube([(0, 0.17, 0.352), (0.006, 0.222, 0.338), at(0.07, 0.268), at(0.118, 0.19), at(0.175, 0.142), at(0.235, 0.14)], [0.034, 0.0265, 0.0215, 0.0195, 0.019, 0.019]), COAT, "tail")
    k.add("tuft", ell(at(0.268, 0.235), (0.045, 0.03, 0.082), rot=(0, 0, 53)), MANE, "tail")
    C = [(0.215, 0.146), (0.262, 0.158), (0.292, 0.225), (0.28, 0.305), (0.298, 0.37), (0.334, 0.418)]
    k.add("tuftheart", lick([at(*p) for p in C], [0.02, 0.046, 0.064, 0.05, 0.026, 0.002], N, 0.62), MANE, "tail")
    for i, (P, w, c) in enumerate((
            ([(0.225, 0.15), (0.236, 0.21), (0.232, 0.275), (0.222, 0.335)], 0.027, MANE), ([(0.25, 0.22), (0.256, 0.285), (0.262, 0.335), (0.252, 0.392)], 0.026, MANE2),
            ([(0.25, 0.145), (0.305, 0.165), (0.342, 0.215), (0.372, 0.29)], 0.029, MANE2), ([(0.29, 0.205), (0.326, 0.262), (0.335, 0.312), (0.362, 0.362)], 0.027, MANE),
            ([(0.215, 0.14), (0.268, 0.128), (0.322, 0.138), (0.382, 0.186)], 0.0245, MANE), ([(0.27, 0.26), (0.292, 0.33), (0.303, 0.375), (0.336, 0.425)], 0.022, MANE3))):
        for sg in (1, -1):
            k.add(f"flame{i}{sg}", lick([at(*p, sg * 0.014) for p in P], [w * 0.6, w, w * 0.75, 0.0015], N, 0.6), c, "tail", fuse=False)
    # the new moon in it, on both its faces
    for sg in (1, -1):
        m = []
        for q in np.linspace(-150, 40, 15):
            a = math.radians(q); m.append(at(0.286 + 0.03 * math.cos(a), 0.226 + 0.034 * math.sin(a), sg * 0.0425))
        w = 0.0098 * np.sin(np.pi * np.linspace(0.03, 0.97, 15)) ** 0.8
        G = np.array(m); T = np.gradient(G, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S = np.cross(T, N)
        k.add(f"moon{sg}", outward(sheet(lambda u, v: np.stack([G - S * w[:, None], G, G + S * w[:, None]], 1), 15, 3, 0.008)), RIM, "tail", fuse=False, glow=RIM)


def add_face(k):
    f, s, at = F, F.size, F.at
    for i, (z, d, L) in enumerate(((-0.02, (0.8, 0.62, -0.1), 0.075), (-0.05, (0.72, 0.55, -0.42), 0.075))):
        p = at(0.074, -0.016, z); d = unit(*d)
        k.add(f"cheekpt{i}", lick([p - d * 0.012, p + d * L * 0.4, p + d * L], [0.026, 0.021, 0.0013], (0.6, -0.9, 0.1), 0.6), COAT, "head", fuse=False, mirror=True)
    k.add("nose", ell(at(0, -0.156, -0.023), (0.0165 * s, 0.0105 * s, 0.0115 * s), sub=3), NOSE, "head", fuse=False, surface="skin")
    n8.add_mouth(k, f, INK, wide=0.03, smile=0.15)


def look(u, v):
    """Its eye: pale amber, warmer under the lid, a dark upright pupil and one glint."""
    c = ramp(np.clip((v + 0.9) / 1.7, 0, 1), [(0, "#FFE9C0"), (0.5, "#F9CE8C"), (1, "#DE9A52")])
    c[np.hypot((u + 0.02) / 0.17, (v - 0.02) / 0.72) < 1] = srgb("#1A1210")
    c[np.hypot((u + 0.3) / 0.17, (v - 0.3) / 0.2) < 1] = (1, 1, 1)
    return c


ALMOND = [tuple(p[:2]) for p in spline([(-1.0, -0.62, 0), (-0.55, 0.12, 0), (0.0, 0.56, 0), (0.55, 0.82, 0), (1.08, 0.86, 0), (0.95, 0.15, 0), (0.5, -0.5, 0), (-0.05, -0.8, 0), (-0.6, -0.86, 0)], closed=True, n=40)]


def eclipseon(src, out):
    kit = Kit(src, coat="fur")
    b = Bird(kit); b.decal = kit.decal
    n8.add_trunk(b, F, COAT)
    b.add("loin", ell((0, 0.055, 0.36), (0.056, 0.13, 0.044)), COAT, "body")
    b.add("croup", ell((0, 0.12, 0.36), (0.06, 0.09, 0.046)), COAT, "body")
    n8.add_paws(b, F, LEG, LEG2, claws=False)
    n8.add_head(b, F, COAT)
    add_coat(b)
    add_mane(b)
    add_ears(b)
    add_tail(b)
    add_face(b)
    voxel, smooth = 0.0068, 4
    add_eclipses(b, kir.surface_of(kit, voxel, smooth))
    b.build(voxel=voxel, smooth=smooth, band=0.005, wband=0.04)
    n8.family_eyes(kit, F, look, COAT, INK, half=(0.039, 0.0295), d=(0.6, -0.79, 0.06), outline=ALMOND, rimwide=1.2)
    kit.export(out)


if __name__ == "__main__":
    eclipseon(*args())
