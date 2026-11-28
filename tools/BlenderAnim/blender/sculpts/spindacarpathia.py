# Spinda-Carpathia (plan 46 · Nos. 268, 11327), the hora dancer, copied from Spinda's own script (sculptkit.py):
#   blender --background --factory-startup --python sculpts/spindacarpathia.py -- <the export's Spinda-Carpathia.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/11327-Carpathian-Spinda.jpg) and its brief (CP-dex-5-forms.md,
# "268. Carpathian Spinda: the hora dancer"): Spinda's own wobbly teddy body, head, ears, spiral eyes and pose (spinda.py's
# frame and every shape kept), cream all over, arms too; its red spots are cross-stitch motifs, red diamonds round a
# black heart, each in another place (a large one on the forehead, one on each cheek, two lighter on the -X cheek);
# the ears' red tips are embroidered bands, red, black and red, over the spirals; a red ribbon tied round each ear's
# root with two short ends; a red sash round the waist knotted on the +X front with two ends hanging; a row of red
# zigzag stitching across the belly under it; a closed smile in place of the open one. "Mid-twirl" is the rest pose.
# The base's function takes nothing that reaches these, so it is copied here and changed (spinda.py is not touched).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, slab, srgb, inside, unit, boxy, tri, eye_look, args, sibling

pw = sibling("poliwag")
on_ell = sibling("shroomish").on_ell
sibling("spinda")              # the base whose frame this keeps (its numbers are copied below)

CREAM, RED, INK, LIP = "#F2E4C8", "#D62A2E", "#1A1414", "#3A2024"
H = np.array([0.0, -0.015, 0.36])
HR = np.array([0.158, 0.13, 0.134])
FACE_C, FACE_R = H + (0, -0.06, -0.02), (0.13, 0.08, 0.1)
EAR_LEN, EAR_W, EAR_T = 0.205, 0.062, 0.031
VOXEL = 0.0055


def ear_frame(s, tilt):
    t = math.radians(tilt)
    base = np.array([0.062 * s, 0.0, 0.44])
    d = np.array([math.sin(t) * s, 0.06, math.cos(t)])
    d /= np.linalg.norm(d)
    f = np.array([0.0, -1.0, 0.0]); f -= d * (f @ d); f /= np.linalg.norm(f)
    return base, d, f


def motif(p, n, R, up=(0, 0, 1.0)):
    """A cross-stitch motif as two masks round p on the surface of normal n: a red diamond ring and its black heart."""
    n = np.array(n, float); n /= np.linalg.norm(n)
    u = np.cross(np.array(up, float), n); u /= np.linalg.norm(u)
    v = np.cross(n, u)
    def l1(P):
        Q = P - p
        return (np.abs(Q @ u) + np.abs(Q @ v)) / R, np.abs(Q @ n)
    def ring(P):
        d, h = l1(P)
        return inside(d - 1.0, 0.004 / R) * inside(0.58 - d, 0.004 / R) * (h < 0.05)
    def heart(P):
        d, h = l1(P)
        return inside(d - 0.38, 0.004 / R) * (h < 0.05)
    return ring, heart


def stitched_band(t0, t1, b, d):
    return lambda P: inside(t0 - (P - b) @ d, 0.003) * inside((P - b) @ d - t1, 0.003)


def spindacarpathia(src, out):
    k = Kit(src, coat="fur")

    # ---- the head: wide and round, a flattened face part for the patches (as Spinda)
    k.add("head", ell(H, HR, deform=boxy(2.2)), CREAM, "head")
    k.add("face", ell(FACE_C, FACE_R), CREAM, "head")

    # ---- the ears: thick rounded paddles in a V; their tips embroidered in bands; a red ribbon round each root
    EARS = {}
    for s, side, tilt in ((1, "R", 30), (-1, "L", 16)):
        base, d, f = ear_frame(s, tilt)
        c = base + d * EAR_LEN * 0.48
        rot = (math.degrees(math.asin(-d[1])), tilt * s, 0)
        k.add(f"ear{side}", ell(c, (EAR_W, EAR_T, EAR_LEN * 0.5), rot=rot), CREAM, f"ear{side}")
        EARS[s] = (base, d, f, rot)
        L = EAR_LEN
        k.paint(stitched_band(L * 0.68, L * 0.78, base, d), RED, on=[f"ear{side}"])
        k.paint(stitched_band(L * 0.8, L * 0.85, base, d), INK, on=[f"ear{side}"])
        k.paint(stitched_band(L * 0.87, L * 1.2, base, d), RED, on=[f"ear{side}"])
        # the ribbon: a band round the root standing proud of it, a knot on the outer edge and two short ends
        rc = base + d * EAR_LEN * 0.25
        k.add(f"tie{side}", ell(rc, (EAR_W * 0.86 + 0.008, EAR_T + 0.01, 0.015), rot=rot), RED, f"ear{side}")
        across = np.cross(d, f); across *= np.sign(across[0]) * s          # toward the ear's outer edge
        knot = rc + across * (EAR_W * 0.88) - f * 0.004
        k.add(f"knot{side}", ell(knot, (0.017, 0.015, 0.017)), RED, f"ear{side}")
        for j, (ang, ln) in enumerate(((-35, 0.072), (-70, 0.058))):
            a = math.radians(ang)
            dirn = unit(*(across * math.cos(a) + np.array([0, 0, 1.0]) * math.sin(a)))
            face = unit(*(-f + across * 0.3))
            ez = np.cross(face, dirn)
            k.add(f"tail{side}{j}", slab([(0.0, -0.014), (ln, -0.017), (ln - 0.012, 0.0), (ln, 0.017), (0.0, 0.014)],
                                         knot, dirn, ez, 0.012), RED, f"ear{side}", fuse=False, surface="cloth")

    # ---- the body: a round pear under the head; short legs, cream feet (Spinda's), cream all over
    def pear(V):
        V = V.copy()
        s = 1 + 0.08 * np.clip(-V[:, 2], 0, 1) - 0.12 * np.clip(V[:, 2], 0, 1)
        V[:, 0] *= s; V[:, 1] *= s
        return V
    k.add("body", ell((0, 0.0, 0.16), (0.1, 0.09, 0.112), deform=pear), CREAM, "body")
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        k.add(f"thigh{side}", ell(np.array((0.058, 0.0, 0.09)) * m, (0.05, 0.055, 0.058)), CREAM, f"leg{side}")
        k.add(f"foot{side}", ell(np.array((0.062, -0.018, 0.028)) * m, (0.044, 0.058, 0.03)), CREAM, f"leg{side}")

    # the sash: a red band standing a little proud round the waist, knotted on the +X front, two ends hanging
    k.add("sash", ell((0, 0.0, 0.158), (0.107, 0.097, 0.024)), RED, "body")
    k.paint(lambda P: inside(P[:, 2] - 0.178, 0.003) * inside(0.138 - P[:, 2], 0.003), RED, on=["body", "sash"])
    SK = np.array([0.072, -0.074, 0.156])
    k.add("sashknot", ell(SK, (0.024, 0.02, 0.022)), RED, "body")
    out_ = unit(0.75, -0.65, 0)
    for j, (dirn, ln) in enumerate(((unit(0.55, -0.45, -0.7), 0.085), (unit(0.8, -0.1, -0.6), 0.07))):
        ez = np.cross(out_, dirn)
        k.add(f"sashend{j}", slab([(0.0, -0.016), (ln, -0.02), (ln - 0.014, 0.0), (ln, 0.02), (0.0, 0.016)],
                                  SK + dirn * 0.012, dirn, ez, 0.012), RED, "body", fuse=False, surface="cloth")

    # a row of zigzag stitching across the belly under the sash, red
    def zig(P):
        th = np.arctan2(P[:, 0], -P[:, 1])
        zc = 0.112 + 0.008 * tri(th * 7 / math.pi)
        return inside(np.abs(P[:, 2] - zc) - 0.0055, 0.002) * (np.abs(th) < 1.1)
    k.paint(zig, RED, on=["body"])

    # ---- the arms: cream paddles, forward and a little down (Spinda's)
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        pts = np.array([(0.065, -0.012, 0.24), (0.105, -0.06, 0.205), (0.12, -0.1, 0.17)]) * m
        k.add(f"arm{side}", blade(pts, [0.036, 0.032, 0.03], (0, 0, 1), 0.62), CREAM, f"arm{side}")

    # ---- the embroidered motifs in place of the spots: each its own size and place
    for d_, R in (((0.12, -0.55, 0.8), 0.056), ((0.72, -0.62, -0.32), 0.034), ((-0.74, -0.6, -0.3), 0.03), ((-0.45, 0.75, 0.45), 0.05), ((0.6, 0.7, -0.1), 0.036)):
        p, n = on_ell(H, HR, d_)
        ring, heart = motif(p, n, R)
        k.paint(lambda P, g=ring: g(P) * (P[:, 2] > 0.25), RED, on=["head", "face"])
        k.paint(lambda P, g=heart: g(P) * (P[:, 2] > 0.25), INK, on=["head", "face"])

    # ---- the ears' spirals, black on the cream of their fronts (Spinda's)
    for s in (1, -1):
        base, d, f, _ = EARS[s]
        c = base + d * EAR_LEN * 0.42
        k.decal(c, f, (0.046, 0.046), pw.spiral_look(1.5, 0.22, s, start=0.08, end=0.86, ground=CREAM, ink=INK),
                up=tuple(d), eps=0.004, rings=40, segs=140)

    # ---- the nose and a closed smile
    NC, nn = on_ell(FACE_C, FACE_R, (0, -1, -0.22))
    k.decal(NC, nn, (0.015, 0.011), INK, eps=0.0065, rings=8, segs=32)
    MC, mn = on_ell(FACE_C, FACE_R, (0, -1, -0.6))
    CC_, CL = srgb(CREAM), srgb(LIP)
    def smile(u, v):
        c = np.tile(CC_, (len(u), 1))
        vc = -0.35 + 0.75 * u * u
        c[(np.abs(v - vc) < 0.24) & (np.abs(u) < 0.86)] = CL
        return c
    k.decal(MC, mn, (0.05, 0.03), smile, eps=0.004, rings=12, segs=56)

    k.build(voxel=VOXEL, smooth=4, band=0.004)

    # ---- the spiral eyes, both on cream now (Spinda's own spirals)
    CC, CK = srgb(CREAM), srgb(INK)
    ER, en_r = on_ell(FACE_C, FACE_R, (0.6, -0.8, 0.12))
    EL, en_l = on_ell(FACE_C, FACE_R, (-0.6, -0.8, 0.12))
    spiral = pw.spiral_look(1.6, 0.22, 1, start=0.08, end=0.88, ground=CREAM, ink=INK)
    def lay(state):
        fine = state == "Open"
        rr, ss = (40, 140) if fine else (20, 56)
        k.decal(ER, en_r, (0.046, 0.046), eye_look(state, spiral, CC, CK, line=0.2), eps=0.004, rings=rr, segs=ss)
        look_l = eye_look(state, spiral, CC, CK, line=0.2)
        k.decal(EL, en_l, (0.046, 0.046), lambda u, v, f=look_l: f(-u, v), eps=0.004, rings=rr, segs=ss)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    spindacarpathia(*args())
