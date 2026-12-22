# Lunacolac (Carpathia No. 10240, the moon-eater: Dark / Sound) sculpted from nothing on the skeleton and clips of the
# game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/lunacolac.py -- <the export's Lunacolac.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10240-Lunacolac.jpg) and its brief (CP-dex-6, "240"): the
# varcolac that swallows the moon: a vast wolf in a slate-blue coat, half of it a mane like the night sky, near black,
# that lies back in thick locks from the crown over neck, breast and withers with stars in it; the head lifted and
# turned aside to its right in a howl, the jaws wide round a crescent of light, a bite of the moon; two small full
# moons for eyes; heavy forelegs on broad clawed paws, bent hind legs, and a full brush of a tail in an S. The hind
# quarters stand a little to its left (+X), so that both of the game's cameras see a flank. The rings of its howl are a
# drawn effect and are left out.
# The tale form (lunacolactale.py) runs this script, swaps the crescent's two colours by their values and finds the
# part "skull": MOON, CRATER and that name stay.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, blade, slab, lathe, srgb, inside, smoothstep, unit, spline, frames, spread, boxy, outward, sibling, args

z_ = sibling("solzmeu")
Frame, tongue, talon, Bird, ramp, lick = z_.Frame, z_.tongue, z_.talon, z_.Bird, z_.ramp, z_.lick
steady, lay_eyes = z_.steady, z_.lay_eyes

COAT, SHADE, PALE = "#38425F", "#232B45", "#465171"
NIGHT, DEEP, TIP = "#1C2542", "#141B33", "#293459"
MOON, CRATER, STAR = "#E9EEFA", "#AEB6CC", "#F2F5FF"
MAW, FANG, CLAW, NOSE, INK = "#0D1120", "#EDEFF5", "#8C95B2", "#0B0E18", "#0A0D18"

HEAD = Frame((-0.03, -0.53, 1.165), size=1.12, yaw=-30, pitch=20)
O = np.array([0.1, 0, 0])                                    # how far the hind quarters stand to +X


# ==== trunk and legs =========================================================================================================
def add_body(b):
    k = b.k
    k.add("chest", ell((0, -0.22, 0.69), (0.17, 0.22, 0.2)), COAT, "body")
    k.add("middle", ell((0.045, 0.07, 0.675), (0.142, 0.27, 0.152), rot=(-4, 0, -14)), COAT, "body")
    k.add("rump", ell((0.1, 0.33, 0.68), (0.15, 0.17, 0.158)), COAT, "body")
    k.paint(lambda P: 0.85 * smoothstep(0.6, 0.53, P[:, 2]) * (P[:, 1] > -0.2), SHADE, on=["middle", "chest", "rump"])
    # the forelegs: the right (-X) a step ahead
    for s, bone, dy, dx in ((1, "legR", 0.035, 0.0), (-1, "legL", -0.085, -0.012)):
        X = lambda x, y, z: (s * x + dx, y + dy * smoothstep(0.62, 0.15, z), z)
        k.add(f"shoulder{bone}", ell(X(0.15, -0.265, 0.58), (0.088, 0.125, 0.185), rot=(8, 0, 0)), COAT, bone)
        k.add(f"arm{bone}", tube([X(0.165, -0.265, 0.54), X(0.18, -0.225, 0.385), X(0.182, -0.262, 0.235), X(0.184, -0.262, 0.125), X(0.186, -0.285, 0.07)], [0.09, 0.075, 0.06, 0.054, 0.056], seg=18), COAT, bone)
        add_paw(b, bone, np.array(X(0.188, -0.315, 0.0)), -8 * s if s < 0 else 10, 1.0)
        # the fur that hangs behind the elbow
        for i, (y, z, L) in enumerate(((-0.17, 0.46, 0.15), (-0.165, 0.385, 0.13), (-0.185, 0.31, 0.11))):
            fur(b, X(0.178 + 0.012 * (i % 2), y, z), (0.2 * s, 1, 0.2), (0.05 * s, 0.45, -1), L, 0.034, (SHADE, COAT, PALE), bone, flick=0.24)
    for s, bone, dy in ((1, "hindR", 0.03), (-1, "hindL", -0.07)):
        X = lambda x, y, z: tuple(O + (s * x, y + dy * smoothstep(0.5, 0.1, z), z))
        k.add(f"thigh{bone}", ell(X(0.105, 0.33, 0.585), (0.1, 0.155, 0.19), rot=(-14, 0, 0)), COAT, bone)
        k.add(f"knee{bone}", ell(X(0.135, 0.235, 0.45), (0.072, 0.085, 0.09)), COAT, bone)
        k.add(f"shin{bone}", tube([X(0.135, 0.265, 0.47), X(0.145, 0.36, 0.34), X(0.15, 0.455, 0.255)], [0.083, 0.063, 0.05], seg=18), COAT, bone)
        k.add(f"hock{bone}", tube([X(0.15, 0.458, 0.262), X(0.152, 0.43, 0.15), X(0.155, 0.405, 0.07)], [0.049, 0.045, 0.05], seg=16), COAT, bone)
        add_paw(b, bone, np.array(X(0.157, 0.365, 0.0)), 6 * s, 0.94)
        for i, (x, y, z, L) in enumerate(((0.115, 0.445, 0.52, 0.17), (0.145, 0.43, 0.44, 0.15), (0.15, 0.45, 0.355, 0.12), (0.15, 0.485, 0.27, 0.1))):
            fur(b, X(x, y, z), (0.3 * s, 1, 0.1), (0.05 * s, 0.35, -1), L, 0.036, (SHADE, COAT, PALE), bone, flick=0.26)
    # the lines of the muscles: shoulder, elbow, haunch
    tree = z_.surface_of(k, 0.0145, 4)
    def line(s, pts, r, on):
        L = []
        for y, z, _ in spline([(*p, 0) for p in pts], n=30):
            hit = tree.ray_cast(Vector((s * 1.0, y, z)), Vector((-s, 0, 0)))[0]
            L.append(hit if hit is not None else (9, 9, 9))
        L = np.array(L); w = r * np.interp(np.linspace(0, 1, 30), [0, 0.3, 0.8, 1], [0.2, 1, 1, 0.2])
        k.paint(lambda P: 0.8 * inside(np.min(np.linalg.norm(P[:, None] - L[None], axis=2) - w[None], axis=1), 0.013), SHADE, on=on)
    for s, dy in ((1, 0.035), (-1, -0.085)):
        line(s, [(-0.13 + dy * 0.3, 0.66), (-0.145 + dy * 0.4, 0.56), (-0.165 + dy * 0.6, 0.47), (-0.2 + dy, 0.4)], 0.012, None)
    for s, dy in ((1, 0.03), (-1, -0.07)):
        line(s, [(0.2 + dy * 0.3, 0.74), (0.165 + dy * 0.4, 0.64), (0.15 + dy * 0.6, 0.54), (0.17 + dy, 0.44)], 0.013, None)
        line(s, [(0.33 + dy, 0.62), (0.36 + dy, 0.53), (0.35 + dy, 0.45), (0.32 + dy, 0.4)], 0.009, None)
    # tufts that break the coat where it turns: the flank and the stifle
    for i, (p, n, d, L) in enumerate((((0.05, 0.04, 0.53), (0, 0, -1), (0, 0.8, -0.5), 0.12), ((0.04, -0.06, 0.52), (0, 0, -1), (0, 0.7, -0.6), 0.12), ((0.06, 0.14, 0.545), (0, 0, -1), (0, 0.8, -0.4), 0.11))):
        fur(b, p, n, d, L, 0.036, (SHADE, COAT, PALE), "body", flick=0.2, sunk=0.8)


def add_paw(b, bone, c, turn, size):
    k, q = b.k, math.radians(turn)
    fw, sd = np.array([math.sin(q), -math.cos(q), 0]), np.array([math.cos(q), math.sin(q), 0])
    k.add(f"paw{bone}", ell(c + (0, 0, 0.05 * size), (0.078 * size, 0.085 * size, 0.052 * size), rot=(0, 0, turn)), COAT, bone)
    for i, t in enumerate((-1.5, -0.5, 0.5, 1.5)):
        a = c + sd * t * 0.043 * size + fw * (0.074 - 0.012 * t * t) * size + (0, 0, 0.036 * size)
        k.add(f"toe{bone}{i}", ell(a, (0.0245 * size, 0.046 * size, 0.037 * size), rot=(0, 0, turn)), COAT, bone)
        talon(b, f"claw{bone}{i}", a + fw * 0.032 * size - (0, 0, 0.004), fw + sd * t * 0.08, 0.055 * size, 0.0145 * size, CLAW, bone, down=0.42)


# ==== fur ====================================================================================================================
COUNT = [0]


def fur(b, p, n, d, L, r, tones, bone, flick=0.12, f=0.55, sway=0.0, sunk=0.55):
    """A thick lock lying on a mass whose outward way at p is n: its root sunk and dark, its last quarter lifting clear
    and paler. Gives the place on its back where a star may sit."""
    p, n = np.array(p, float), unit(*n); d = np.array(d, float); d = unit(*(d - n * (n @ d) * 0.92)); s = np.cross(n, d)
    P = [p - d * L * 0.2 - n * r * sunk, p + d * L * 0.15 + n * r * 0.1 + s * L * sway * 0.5, p + d * L * 0.45 + n * r * 0.14 + s * L * sway, p + d * L * 0.74 + n * L * flick * 0.35 + s * L * sway * 0.4, p + d * L + n * L * flick - s * L * sway * 0.6]
    tongue(b, f"fur{COUNT[0]}", P, [r * 0.8, r, r * 0.84, r * 0.46, 0.0012], n, [(0, tones[0]), (0.45, tones[1]), (1, tones[2])], bone, f=f, glow=None)
    COUNT[0] += 1
    return p + d * L * 0.4 + n * (r * (f + 0.14) + 0.002)


def star(b, name, p, n, r, bone):
    """A star with four points, flat on the lock it sits on."""
    n = unit(*n); u = unit(*(np.array([0, 0.2, 1.0]) - n * (n @ (0, 0.2, 1.0)))); w = np.cross(n, u)
    pts = [p + n * r * 0.45, p - n * r * 0.45]
    V = [p + u * r, p + (u + w) * r * 0.3, p + w * r * 0.75, p + (w - u) * r * 0.3, p - u * r, p - (u + w) * r * 0.3, p - w * r * 0.75, p + (u - w) * r * 0.3]
    V = np.array(V + pts); F = [[i, (i + 1) % 8, 8] for i in range(8)] + [[(i + 1) % 8, i, 9] for i in range(8)]
    b.k.add(name, outward((V, F)), STAR, bone, fuse=False, glow=STAR)


# the masses of the mane: middle, radii, the bone that carries them, how many locks, their length and thickness
MASSES = [("crest", (0.03, -0.375, 1.2), (0.135, 0.15, 0.135), "head", 26, 0.24, 0.05), ("nape", (0.02, -0.26, 1.1), (0.185, 0.2, 0.19), "body", 44, 0.27, 0.054), ("ruff", (-0.005, -0.375, 0.9), (0.225, 0.215, 0.255), "body", 62, 0.26, 0.054),
          ("withers", (0.015, -0.12, 0.92), (0.2, 0.22, 0.17), "body", 40, 0.26, 0.054), ("bib", (-0.005, -0.42, 0.66), (0.155, 0.13, 0.17), "body", 34, 0.23, 0.05)]


def add_mane(b):
    k = b.k; rs = np.random.RandomState(240)
    for name, c, r, bone, *_ in MASSES:
        k.add(name, ell(c, r), NIGHT, bone)
    stars, n_ = [], 0
    for m, (name, c, r, bone, count, L0, w0) in enumerate(MASSES):
        c, r = np.array(c), np.array(r)
        for q, u in enumerate(spread(count, turn=m)):
            p = c + u * r; n = unit(*(u / r))
            if any(j != m and (((p - np.array(M[1])) / np.array(M[2])) ** 2).sum() < 0.86 for j, M in enumerate(MASSES)):
                continue
            h = (p - HEAD.c) @ HEAD.M                                                  # as the head sees it: no lock in its face
            if h[1] < 0.03 and h[2] > -0.24 and abs(h[0]) < 0.2 or (name == "withers" and n[2] < -0.35) or (name == "bib" and n[1] > 0.3):
                continue
            top, front = max(n[2], 0.0), max(-n[1], 0.0)
            d = np.array([n[0] * 0.3, 0.62 + 0.75 * top - 0.55 * front, -1 + 1.15 * top])
            if name == "crest":
                d = np.array([n[0] * 0.45 + 0.1, 1.0, -0.5 + 0.8 * top])
            if name == "bib":
                d = np.array([-n[0] * 0.4, 0.2, -1.0])
            L = L0 * 1.22 * rs.uniform(0.82, 1.2); w = w0 * rs.uniform(0.88, 1.08)
            tone = [(DEEP, NIGHT, TIP), (DEEP, NIGHT, "#26305A"), (DEEP, "#18203B", NIGHT)][q % 3]
            a = fur(b, p, n, d, L, w, tone, bone, flick=0.13 + 0.06 * rs.rand(), f=0.6, sway=rs.uniform(-0.05, 0.05))
            if name != "bib" or n[1] < -0.3:
                stars.append((a, n, bone))
    # a few long ones that stand off the crown, and the hem over the back and the shoulders
    for i, (p, d, L, w) in enumerate((((-0.01, -0.44, 1.325), (-0.05, 0.8, 0.55), 0.17, 0.042), ((0.05, -0.41, 1.33), (0.1, 1, 0.5), 0.21, 0.048), ((0.02, -0.35, 1.335), (0.0, 1, 0.42), 0.25, 0.052), ((0.08, -0.31, 1.29), (0.2, 1, 0.28), 0.25, 0.052),
                                      ((-0.04, -0.29, 1.3), (-0.15, 1, 0.25), 0.24, 0.052), ((0.03, -0.18, 1.27), (0.02, 1, 0.05), 0.26, 0.054), ((0.02, -0.08, 1.17), (0.05, 1, -0.12), 0.26, 0.054), ((0.03, 0.0, 1.06), (0.05, 1, -0.25), 0.25, 0.052), ((0.04, 0.06, 0.96), (0.05, 1, -0.4), 0.23, 0.05))):
        n = unit(0.05, 0.25, 1)
        stars.append((fur(b, p, n, d, L, w, (DEEP, NIGHT, TIP), "head" if i < 5 else "body", flick=0.16, f=0.7), n, "head" if i < 5 else "body"))
    order = rs.permutation(len(stars))
    near = []
    for i in order:                                                                        # stars well apart, on the side a camera sees
        p, n, bone = stars[i]
        if all(np.linalg.norm(p - q) > 0.145 for q in near) and len(near) < 26:
            star(b, f"star{len(near)}", p, n, 0.0215 if len(near) % 3 == 0 else 0.015, bone); near.append(p)


TAIL = [(0.1, 0.45, 0.75), (0.155, 0.565, 0.66), (0.25, 0.645, 0.52), (0.37, 0.68, 0.44), (0.5, 0.67, 0.475), (0.575, 0.655, 0.61), (0.585, 0.66, 0.76), (0.625, 0.68, 0.9)]
TAILR = [0.07, 0.092, 0.112, 0.122, 0.118, 0.1, 0.066, 0.016]


def add_tail(b):
    k = b.k
    k.add("tail", tube(TAIL, TAILR, seg=20), NIGHT, "tail")
    C = spline(TAIL, n=81); T, A, B = frames(C)
    R = np.interp(np.linspace(0, 1, 81), np.linspace(0, 1, len(TAILR)), TAILR)
    rs = np.random.RandomState(77); n_ = 0
    for r_, i in enumerate((3, 10, 17, 24, 31, 38, 45, 52, 59, 66)):
        m = 6 if i < 55 else 5
        for j in range(m):
            a = 2 * math.pi * (j + 0.5 * (r_ % 2)) / m
            o = A[i] * math.cos(a) + B[i] * math.sin(a)
            L = 0.28 * (1.0 if i < 44 else 0.74) * rs.uniform(0.85, 1.2)
            q = min(i + int(L / 1.25 * 80), 80)                                          # aimed at the tail's own surface further on
            tip = C[q] + (A[q] * math.cos(a) + B[q] * math.sin(a)) * (R[q] + 0.012); p = C[i] + o * R[i] * 0.93
            tone = [(DEEP, NIGHT, TIP), (DEEP, NIGHT, "#26305A"), (DEEP, "#18203B", NIGHT)][(j + r_) % 3]
            s = fur(b, p, o, tip - p, L, 0.05 if i < 55 else 0.038, tone, "tail", flick=0.07 + 0.08 * rs.rand(), f=0.6)
            if (j * 3 + r_ * 5) % 11 == 0:
                star(b, f"tailstar{n_}", s, o, 0.0205 if n_ % 2 else 0.015, "tail"); n_ += 1
    # the points of the brush: three at its end, and two that leave it at the bends
    e, t = C[-1], T[-1]
    for i, (p, d, L, w) in enumerate(((C[70], T[74] + A[70] * 0.15, 0.24, 0.05), (C[66], T[70] - A[66] * 0.35, 0.21, 0.045), (C[72], T[76] + B[72] * 0.2, 0.2, 0.04))):
        tongue(b, f"brush{i}", [p, p + unit(*d) * L * 0.4, p + unit(*d) * L * 0.75 + (0.01, 0, 0), p + unit(*d) * L * 1.08 + (0.045, 0.01, 0.0)], [w, w * 0.95, w * 0.55, 0.0015], (0.5, -0.85, 0), [(0, NIGHT), (1, TIP)], "tail", f=0.7, glow=None)


# ==== the head ===============================================================================================================
def add_head(b):
    k, h = b.k, HEAD
    k.add("skull", h.put(ell((0, 0.0, 0.0), (0.105, 0.118, 0.098))), COAT, "head")
    k.add("neck", tube([h((0, 0.03, -0.02)), (0.0, -0.4, 1.06), (0, -0.33, 0.92)], [0.1, 0.13, 0.15]), NIGHT, "head")
    def bill(V):
        V = boxy(2.4)(V); t = np.clip(-V[:, 1], -1, 1)
        V[:, 0] *= 0.86 - 0.16 * t; V[:, 2] *= 0.94 - 0.1 * t
        return V
    k.add("muzzle", h.put(ell((0, -0.155, -0.004), (0.06, 0.125, 0.044), rot=(3, 0, 0), deform=bill)), COAT, "head")
    k.add("muzzletip", h.put(ell((0, -0.252, 0.0), (0.043, 0.032, 0.036))), COAT, "head")
    k.add("cheek", h.put(ell((0.06, -0.01, -0.052), (0.046, 0.075, 0.056))), COAT, "head")
    k.add("cheekb", h.put(ell((-0.06, -0.01, -0.052), (0.046, 0.075, 0.056))), COAT, "head")
    # the lower jaw, dropped wide
    G_ = math.radians(51)
    J = lambda t, up=0.0: np.array([0, 0.0, -0.068]) + unit(0, -math.cos(G_), -math.sin(G_)) * t + unit(0, -math.sin(G_), math.cos(G_)) * up
    k.add("jaw", h.put(tube([J(0.0), J(0.09, -0.004), J(0.18), J(0.246, 0.008)], [0.062, 0.05, 0.04, 0.032])), COAT, "jaw")
    # the dark of the mouth: a wedge between the jaws, set back
    k.add("maw", outward(h.put(ell((0, -0.04, -0.082), (0.054, 0.058, 0.066), rot=(24, 0, 0), sub=3))), MAW, "head", fuse=False, surface="skin")
    k.add("mawdeep", outward(h.put(ell((0, -0.115, -0.115), (0.012, 0.085, 0.08), rot=(24, 0, 0), sub=3))), MAW, "head", fuse=False, surface="skin")
    k.add("palate", outward(h.put(ell((0, -0.165, -0.034), (0.043, 0.1, 0.018), rot=(3, 0, 0), sub=3))), MAW, "head", fuse=False, surface="skin")
    k.add("gum", outward(h.put(tube([J(0.05, 0.036), J(0.14, 0.026), J(0.215, 0.018)], [0.034, 0.022, 0.014], seg=12))), MAW, "jaw", fuse=False, surface="skin")
    st = dict(fuse=False, surface="shell")
    k.add("nose", outward(h.put(ell((0, -0.285, 0.018), (0.034, 0.025, 0.028), rot=(-10, 0, 0), sub=3))), NOSE, "head", **st)
    for s in (1, -1):
        cone = lambda name, p, d, L, r, bone: k.add(name, outward(h.put(tube([np.array(p) - np.array(d) * r, np.array(p) + np.array(d) * L * 0.45, np.array(p) + np.array(d) * L + (0, 0.004, 0)], [r, r * 0.72, 0.0012], seg=9, per=3))), FANG, bone, **st)
        cone(f"fang{s}", (0.034 * s, -0.243, -0.036), unit(0.04 * s, -0.08, -1), 0.056, 0.014, "head")
        ju = unit(0.05 * s, -math.sin(G_) - 0.05, math.cos(G_))
        p = J(0.236, 0.034); p[0] = 0.026 * s; cone(f"lowfang{s}", p, ju, 0.05, 0.013, "jaw")
        # the brow, heavy over the eye
        V, F = lick([np.array(p) * (s, 1, 1) for p in ((0.034, -0.138, 0.036), (0.058, -0.104, 0.054), (0.084, -0.062, 0.066), (0.106, -0.012, 0.072))], [0.012, 0.0195, 0.02, 0.004], (0.3 * s, -0.2, 1), 0.75)
        k.add(f"brow{s}", h.put((V, F)), SHADE, "head", fuse=False)
        # the ears, laid out and back, their hollows dark
        bone = "earR" if s > 0 else "earL"
        E = [np.array(p) * (s, 1, 1) for p in ((0.062, 0.03, 0.062), (0.1, 0.055, 0.115), (0.135, 0.085, 0.17), (0.152, 0.112, 0.222))]
        k.add(f"ear{s}", outward(h.put(blade(E, [0.05, 0.056, 0.036, 0.002], (0.5 * s, -0.8, 0.1), 0.42))), COAT, bone, fuse=False)
        k.add(f"earin{s}", h.put(lick([p + np.array([0.008 * s, -0.0165, 0.0]) for p in E[:3]] + [E[3] * 0.55 + E[2] * 0.45 + (0.006 * s, -0.013, 0)], [0.028, 0.038, 0.022, 0.0015], (0.5 * s, -0.8, 0.1), 0.35)), "#141A2E", bone, fuse=False)
        # the ruff of the cheek, coat over mane
        for i, (p, d, L, r) in enumerate((((0.092, 0.03, -0.012), (0.35, 1, -0.25), 0.13, 0.034), ((0.095, 0.012, -0.055), (0.3, 0.85, -0.75), 0.135, 0.036), ((0.082, -0.005, -0.098), (0.2, 0.55, -1), 0.125, 0.034), ((0.058, -0.02, -0.125), (0.1, 0.35, -1), 0.1, 0.03))):
            fur(b, h(np.array(p) * (s, 1, 1)), h.way((s, -0.1, -0.1)), h.way(np.array(d) * (s, 1, 1)), L * h.size, r * h.size, (COAT, COAT, PALE), "head", flick=0.1, f=0.5)
    k.paint(lambda P: 0.5 * inside(-0.03 - ((P - h.c) @ h.M / h.size)[:, 2], 0.02) * 0, SHADE)
    # the crescent it holds in its teeth, broad side to the cheeks, its horns forward
    c, R1, R2, D = np.array([0, -0.181, -0.14]), 0.095, 0.074, 0.039                      # two circles, the inner one D nearer the lips
    x = (D * D + R1 * R1 - R2 * R2) / (2 * D); t1, t2 = math.acos(-x / R1), math.acos(-(x - D) / R2)      # from the throat's side
    ring = [(R1 * math.cos(a), R1 * math.sin(a)) for a in np.linspace(t1, -t1, 27)] + [(R2 * math.cos(a) - D, R2 * math.sin(a)) for a in np.linspace(-t2, t2, 23)[1:-1]]
    q = math.radians(10)                                                                  # it lies along the middle of the gape
    V, F = slab(ring, c, (0, math.cos(q), math.sin(q)), (0, -math.sin(q), math.cos(q)), 0.06)
    ahead = -((V - c) @ np.array([0, math.cos(q), math.sin(q)]))
    V = V * np.stack([1 - 0.9 * np.clip(ahead / 0.068, 0, 1) ** 1.3, np.ones(len(V)), np.ones(len(V))], 1)      # and thins to its horns
    k.add("moon", outward(h.put((V, F))), MOON, "head", fuse=False, glow=MOON, surface="shell")
    R = (R1 + R2 - D) / 2
    for i, (a, off, r) in enumerate(((10, 0.004, 0.0135), (-30, 0.002, 0.0105), (46, 0.004, 0.009), (-8, -0.014, 0.0075))):
        q = math.radians(a)
        for s in (1, -1):
            p = c + np.array([0, (R + off) * math.cos(q), (R + off) * math.sin(q)]) + np.array([s * 0.0298, 0, 0])
            k.add(f"crater{i}{s}", lathe(h(p), h.way((s, 0, 0)), [(0, -0.004), (r * h.size, -0.004), (r * h.size * 0.9, 0.0035), (0, 0.0035)], seg=14), CRATER, "head", fuse=False, glow=CRATER, surface="shell")


ALMOND = [(-1.0, -0.42), (-0.55, 0.22), (0.0, 0.62), (0.55, 0.72), (1.0, 0.62), (0.75, -0.2), (0.4, -0.72), (-0.1, -0.9), (-0.6, -0.78)]


def eye(u, v):
    """A small full moon in a dark lid."""
    c = np.tile(srgb("#0A0E1B"), (len(u), 1))
    x, y = (u - 0.02) * 0.0495, (v + 0.08) * 0.0345
    c[np.hypot(x, y) < 0.0262] = srgb("#FBFCFF")
    for a, b_, r in ((0.008, 0.007, 0.0058), (-0.007, -0.009, 0.005)):
        c[np.hypot(x - a, y - b_) < r] = srgb("#C6CFE4")
    return c


def lunacolac(src, out):
    COUNT[0] = 0
    k = Kit(src, coat="fur")
    b = Bird(k)
    add_body(b)
    add_mane(b)
    add_tail(b)
    add_head(b)
    b.build(voxel=0.0145, smooth=4, band=0.008, wband=0.04)
    E = []
    for s in (1, -1):
        n = HEAD.way((0.84 * s, -0.5, 0.22))
        E.append((steady(k, HEAD((0.075 * s, -0.085, 0.034)), n, reach=0.003), n))
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0495, 0.0345), ALMOND, eye, SHADE, "#0A0E1B" if state in ("Open", "Fierce") else "#D5DCEE", rimwide=1.08, shut=0.9, line=0.18, rings=30, segs=80))
    k.export(out)


if __name__ == "__main__":
    lunacolac(*args())
