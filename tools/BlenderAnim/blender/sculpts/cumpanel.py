# Cumpanel (No. 10233, Carpathia, Water/Normal), sculpted from nothing on the skeleton and clips of the game's own export:
#   blender --background --factory-startup --python sculpts/cumpanel.py -- <the export's Cumpanel.glb> <out.glb>
#
# From the picture (docs/art/reference/gemini/carpathia/10233-Cumpanel.jpg) and the brief (CP-dex-4b-towns-more.md,
# "233. Cumpanel: a well-sweep"): a village well on four stumpy legs of old grey wood with roots splaying at their feet;
# its body a round wall of rounded mossy stones in four staggered courses under a rim of flat cap stones, and in the
# dark of its mouth two cat-like teal eyes. Over it, on two wooden posts with braces, a little gabled roof of wooden
# shingles in rows. Beside it at the back on the +X side the forked post of the well-sweep, rooted in the ground, and
# balanced in its fork the long wooden pole: its short end toward +X weighed down by a mossy stone tied on, its long
# end rising high toward -X with a rope hanging from it and a wooden bucket with two iron hoops and a handle on the
# rope: the bucket that dips and lifts like a head on a neck (the pole, rope, bucket and stone on the head bone,
# which turns at the fork).
#
# The eyes: the game's camera is ten degrees up, so eyes on a level dark floor below the rim are not seen; the dark of
# the mouth is a fused mound rising toward the back to a little over the rim, the eyes on its forward slope. The posts
# stand at the roof's ends (+-X) a little back, out of the line from the front cameras to the eyes. Dropped as drawn
# effects: the drips and the fern sprigs.
#
# Skeleton: root, body (0, 0, 0.35), head (0.24, 0.1, 1.02), legL/legR (-+0.17, -0.15, 0.14), hindL/hindR (-+0.17, 0.15,
# 0.14). The well, its roof and the forked post on body; the sweep on head; a stump on each leg bone.
#
# Reference ratios (picture): the well 0.42 of the height across (built 0.43), its wall 0.32 of the height tall (built
# 0.31); the legs showing 0.13 of the height (built 0.13); the pole's long arm 0.54 of the height across (built 0.55);
# the bucket 0.08 of the height across (built 0.12, larger for the game's size); the roof 0.31 of the height across
# (built 0.41, over the larger well).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, slab, lathe, ring_band, outward, srgb, inside, unit, boxy, eye_look, args

STONES = ["#9A9E90", "#8C9184", "#A4A799", "#939888"]
GROUT = "#55594F"
MOSS, MOSS_DK = "#7E9C4C", "#5F7E3A"
DARK = "#11171C"
STUMP, STUMP_DK = "#7E7660", "#655E4B"
WOOD, WOOD_DK = "#7C6248", "#634C36"
SHINGLE, SHINGLE2 = "#7B6852", "#6B5945"
ROPE = "#B99E72"
HOOP = "#6F7276"
WATER = "#2A4756"
EYE, EYE_RIM, PUPIL = "#8FF0DC", "#3E9C8E", "#0C1E1E"

WELL_R, WELL_Z0, WELL_Z1 = 0.25, 0.17, 0.555
COURSES = 4
EYE_X, EYE_P, EYE_N = 0.072, (0.0, -0.035, 0.598), unit(0, -0.72, 0.69)
EYE_HALF = (0.043, 0.036)


def well(k):
    def drum(V):
        """The unit sphere squared into an upright drum with soft edges."""
        r = np.hypot(V[:, 0], V[:, 1])
        s = (r ** 8 + np.abs(V[:, 2]) ** 8) ** (1 / 8)
        return V / np.maximum(s, 1e-6)[:, None]
    k.add("wallcore", ell((0, 0, (WELL_Z0 + WELL_Z1) / 2), (WELL_R - 0.008, WELL_R - 0.008, (WELL_Z1 - WELL_Z0) / 2),
                          deform=drum), GROUT, "body")
    k.add("wallfloor", ell((0, 0, WELL_Z0 + 0.03), (WELL_R + 0.01, WELL_R + 0.01, 0.04)), GROUT, "body")
    rs = np.random.RandomState(233)
    ch = (WELL_Z1 - WELL_Z0) / COURSES
    n = 10
    for r in range(COURSES):
        z = WELL_Z0 + (r + 0.5) * ch
        for i in range(n):
            a = (i + 0.5 * (r % 2) + rs.uniform(-0.08, 0.08)) / n * 2 * math.pi
            d = np.array([math.sin(a), -math.cos(a), 0])
            c = d * (WELL_R + 0.0) + np.array([0, 0, z + rs.uniform(-0.004, 0.004)])
            k.add(f"stone{r}_{i}", ell(c, (0.067 * rs.uniform(0.9, 1.05), 0.042, ch * 0.42), rot=(0, 0, math.degrees(a)),
                                       deform=boxy(3)), STONES[rs.randint(4)], "body")
    # the rim of flat cap stones
    for i in range(9):
        a = (i + 0.3) / 9 * 2 * math.pi
        d = np.array([math.sin(a), -math.cos(a), 0])
        k.add(f"stonecap{i}", ell(d * (WELL_R - 0.02) + np.array([0, 0, WELL_Z1 + 0.012]),
                                  (0.082, 0.06, 0.03), rot=(0, 0, math.degrees(a)), deform=boxy(3)),
              STONES[(i * 3) % 4], "body")
    # the dark of the mouth, rising toward the back to a little over the rim
    k.add("mouthdark", ell((0, 0.04, WELL_Z1 - 0.005), (0.195, 0.17, 0.085), rot=(18, 0, 0)), DARK, "body")


def stump(k, bone, x, y):
    s = 1 if x > 0 else -1
    top = np.array([x, y, 0.24])
    foot = np.array([x * 1.14, y * 1.14, 0.115])
    k.add(f"stump{bone}", tube([top, (top + foot) / 2, foot], [0.07, 0.072, 0.085], seg=18), STUMP, bone)
    for j, ang in enumerate((-50, 30, 110)):
        a = math.atan2(y, x) + math.radians(ang)
        d = np.array([math.cos(a), math.sin(a), 0])
        k.add(f"stumproot{bone}{j}", tube([foot + d * 0.03 + (0, 0, 0.03), foot + d * 0.11 + (0, 0, -0.07)],
                                          [0.036, 0.022], seg=12), STUMP_DK, bone)


def roof(k):
    ridge_z, eave_z, ry, half_y, half_x = 0.94, 0.79, 0.03, 0.25, 0.29
    for s in (1, -1):
        x = s * 0.205
        k.add(f"roofpost{s}", outward(tube([(x, ry, WELL_Z1 - 0.02), (x * 1.0, ry, ridge_z - 0.03)],
                                           [0.028, 0.026], seg=12)), WOOD, "body", fuse=False, surface="leather")
        for b in (1, -1):
            k.add(f"brace{s}{b}", outward(tube([(x, ry, 0.74), (x, ry + b * 0.12, eave_z + 0.06)], [0.017, 0.016],
                                               seg=10)), WOOD, "body", fuse=False, surface="leather")
    k.add("ridgebeam", box([0, ry, ridge_z - 0.03], (half_x - 0.01, 0.022, 0.022)), WOOD_DK, "body", fuse=False,
          surface="leather")
    rows = 4
    for side in (-1, 1):
        top = np.array([0, ry, ridge_z])
        eave = np.array([0, ry + side * half_y, eave_z])
        dn = eave - top; L = np.linalg.norm(dn); dn /= L
        ex = np.array([1.0, 0, 0])
        for r in range(rows):
            o = top + dn * (r * L / rows) + np.cross(ex, dn) * 0.0 * side
            lift = np.cross(dn, ex) if side < 0 else np.cross(ex, dn)
            lift = lift * (1 if lift[2] > 0 else -1)
            o = o + lift * (0.012 * (rows - r))
            tabs = 8
            pts = [(-half_x, -0.01)]
            for t in range(tabs):
                x0 = -half_x + (t / tabs) * 2 * half_x
                x1 = -half_x + ((t + 1) / tabs) * 2 * half_x
                pts += [(x0 + 0.006, L / rows + 0.035), (x1 - 0.006, L / rows + 0.035 + (0.012 if t % 2 else 0)),
                        (x1 - 0.003, L / rows + 0.012)]
            pts += [(half_x, -0.01)]
            k.add(f"shingle{side}{r}", slab(pts, o, ex, dn, 0.02), SHINGLE if (r + (side > 0)) % 2 else SHINGLE2,
                  "body", fuse=False, surface="leather")
    k.add("ridgecap", hull([(sx * (half_x + 0.01), ry + sy * 0.03, ridge_z + 0.02 + (0.03 if sy == 0 else 0))
                            for sx in (-1, 1) for sy in (-1, 0, 1)]), WOOD_DK, "body", fuse=False, surface="leather")


def box(c, half):
    c = np.array(c, float)
    return outward(hull([c + np.array([sx * half[0], sy * half[1], sz * half[2]])
                         for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]))


def sweep_post(k):
    base, top = np.array([0.29, 0.14, 0.0]), np.array([0.245, 0.1, 0.95])
    k.add("post", outward(tube([base + (0, 0, 0.05), (base + top) / 2, top], [0.048, 0.042, 0.038], seg=16)), WOOD,
          "body", fuse=False, surface="leather")
    for b in (-1, 1):
        k.add(f"prong{b}", outward(tube([top - (0, 0, 0.01), top + (0.005, b * 0.05, 0.075), top + (0.0, b * 0.055, 0.13)],
                                        [0.034, 0.028, 0.022], seg=12)), WOOD, "body", fuse=False, surface="leather")
    for j, ang in enumerate((0, 130, 240)):
        a = math.radians(ang)
        d = np.array([math.cos(a), math.sin(a), 0])
        k.add(f"postroot{j}", outward(tube([base + (0, 0, 0.07), base + d * 0.1 + (0, 0, 0.025)], [0.04, 0.022],
                                           seg=10)), WOOD_DK, "body", fuse=False, surface="leather")


def sweep(k):
    piv = np.array([0.24, 0.1, 1.02])
    far = np.array([-0.48, 0.0, 1.31])
    d = piv - far
    near = piv + d * (0.22 / d[0])
    mid = (far + piv) / 2 + np.array([0, 0, 0.02])
    k.add("pole", outward(tube([near, piv, mid, far], [0.028, 0.027, 0.025, 0.022], seg=14)), WOOD, "head",
          fuse=False, surface="leather")
    k.add("pin", outward(tube([piv - (0, 0.075, 0), piv + (0, 0.075, 0)], [0.014, 0.014], seg=10)), WOOD_DK, "head",
          fuse=False, surface="leather")
    # the counterweight: a mossy stone tied to the short end
    k.add("weight", ell(near + (0.03, 0, -0.085), (0.082, 0.072, 0.11), rot=(0, 15, 0), deform=boxy(2.6)), STONES[1],
          "head")
    k.add("weighttie", ring_band(near + (0.0, 0, -0.01), (0.25, 0, 1), 0.05, 0.03, thick=0.012), ROPE, "head",
          fuse=False, surface="cloth")
    # the rope, the bucket on it
    rx = far + np.array([0.025, 0, -0.01])
    bt = 1.02
    k.add("rope", outward(tube([rx, rx + (0, 0, -0.12), rx + (0, 0, -(rx[2] - bt - 0.075))], [0.02, 0.02, 0.019],
                               seg=10)), ROPE, "head", fuse=False, surface="cloth")
    k.add("knot", ell(rx + (0, 0, -0.02), (0.03, 0.03, 0.03), sub=2), ROPE, "head", fuse=False, surface="cloth")
    bc = np.array([rx[0], rx[1], bt])
    k.add("bucket", lathe(bc, (0, 0, 1), [(0, -0.14), (0.068, -0.14), (0.08, 0.0), (0.064, 0.0), (0.055, -0.03),
                                         (0, -0.03)], seg=32), WOOD, "head", fuse=False, surface="leather")
    k.add("bucketwater", lathe(bc + (0, 0, -0.036), (0, 0, 1), [(0, -0.004), (0.062, -0.004), (0.062, 0.004),
                                                                (0, 0.004)], seg=28), WATER, "head", fuse=False,
          surface="plastic")
    for z, r in ((-0.115, 0.07), (-0.03, 0.078)):
        k.add(f"hoop{z}", ring_band(bc + (0, 0, z), (0, 0, 1), r + 0.004, 0.018, thick=0.008), HOOP, "head",
              fuse=False, surface="metal")
    th = np.linspace(0, math.pi, 9)
    hp = [bc + np.array([0.078 * math.cos(t), 0, 0.075 * math.sin(t) - 0.005]) for t in th]
    k.add("handle", outward(tube(hp, [0.013] * len(hp), seg=10)), HOOP, "head", fuse=False, surface="metal")
    # stave lines down the bucket's sides
    for j in range(8):
        a = j / 8 * 2 * math.pi + 0.2
        dd = np.array([math.cos(a), math.sin(a), 0])
        p0 = bc + dd * 0.0745 + (0, 0, -0.06)
        k.add(f"stave{j}", box_r(p0, dd, (0.004, 0.006, 0.028)), WOOD_DK, "head", fuse=False, surface="leather")


def box_r(c, out, half):
    out = np.array(out, float)
    side = np.cross((0, 0, 1.0), out)
    pts = []
    for a in (-1, 1):
        for b in (-1, 1):
            for z in (-1, 1):
                pts.append(np.array(c) + out * a * half[0] + side * b * half[1] + np.array([0, 0, z * half[2]]))
    return hull(pts)


def moss_mask(points, zmin=0.0):
    pts = np.array(points, float)
    def m(P):
        out_ = np.zeros(len(P))
        for p in pts:
            r = p[3]
            d = np.linalg.norm((P - p[:3]) * np.array([1, 1, 1.5]), axis=1) - r
            out_ = np.maximum(out_, inside(d, 0.008))
        return out_ * (P[:, 2] > zmin)
    return m


def eye_open(u, v):
    c = np.tile(srgb(EYE), (len(u), 1))
    r = u * u + v * v
    c[r > 0.8] = srgb(EYE_RIM)
    c[((u + 0.02) / 0.2) ** 2 + (v / 0.78) ** 2 < 1] = srgb(PUPIL)
    c[((u + 0.36) / 0.15) ** 2 + ((v - 0.35) / 0.15) ** 2 < 1] = srgb("#FFFFFF")
    return c


def cumpanel(src, dest):
    k = Kit(src, coat="shell")
    well(k)
    for bone, x, y in (("legR", 0.17, -0.15), ("legL", -0.17, -0.15), ("hindR", 0.17, 0.15), ("hindL", -0.17, 0.15)):
        stump(k, bone, x, y)
    rs = np.random.RandomState(10233)
    blots = []
    for _ in range(14):
        a = rs.uniform(0, 2 * math.pi)
        z = rs.uniform(WELL_Z0 + 0.03, WELL_Z1 + 0.02)
        blots.append((math.sin(a) * (WELL_R + 0.04), -math.cos(a) * (WELL_R + 0.04), z, rs.uniform(0.045, 0.075)))
    blots += [(0.2, -0.12, 0.2, 0.05), (-0.2, 0.14, 0.15, 0.05), (0.19, 0.17, 0.12, 0.04)]
    k.paint(moss_mask(blots), MOSS, on=["stone", "stump"])
    k.paint(moss_mask([(b[0] * 1.02, b[1] * 1.02, b[2] - 0.012, b[3] * 0.45) for b in blots[::2]]), MOSS_DK,
            on=["stone", "stump"])
    k.paint(moss_mask([(0.56, 0.16, 0.86, 0.05), (0.5, 0.06, 0.78, 0.04)]), MOSS, on=["weight"])
    roof(k)
    sweep_post(k)
    sweep(k)
    k.build(voxel=0.0075, smooth=3)
    board(k.ob)
    def eyes(state):
        for s in (1, -1):
            f = eye_look(state, eye_open, srgb(DARK), srgb(EYE_RIM), line=0.18)
            lk = f if s > 0 else (lambda g: (lambda u, v: g(-u, v)))(f)
            k.decal((s * EYE_X + 0.0007 * s, EYE_P[1], EYE_P[2]), EYE_N * np.array([1, 1, 1]) + np.array([s * 0.18, 0, 0]),
                    EYE_HALF, lk, eps=0.003, rings=20, segs=56)
    k.eye_states(eyes)
    k.export(dest)


def board(ob):
    V = np.array([v.co[:] for v in ob.data.vertices])
    h, w, l = V[:, 2].max(), np.ptp(V[:, 0]), np.ptp(V[:, 1])
    a = math.radians(31.5)
    proj = V[:, 0] * math.cos(a) + V[:, 1] * math.sin(a)
    sq = 1.3 * max(h, 0.85 * max(w, l))
    print("KIT: board: corners %.3f (0.853 w + 0.522 l) = %.2f of the square, shows %.3f = %.2f, in a square of %.3f"
          % (0.853 * w + 0.522 * l, (0.853 * w + 0.522 * l) / sq, np.ptp(proj), np.ptp(proj) / sq, sq))


if __name__ == "__main__":
    cumpanel(*args())
