# Golett-Carpathia (plan 48, for plan 46) on the skeleton and clips of the game's own export of the form:
#   blender --background --factory-startup --python sculpts/golettcarpathia.py -- <the export's Golett-Carpathia.glb> <out.glb>
#
# Grown from Golett's script (sibling("golett")): its frame, its barrel of a body, its faceted head with the band of
# glyph eyes, its arms and faceted fists, its stub legs and rock feet, its crossed straps and the seal on the chest, all
# called as they are or copied where a colour or a part changes.
# The form, from its picture and brief ("264. Carpathian Golett: the little giant"): the same stocky golem made by the
# giants of the tales out of rough grey mountain stone instead of clay. Every part is grey stone; green moss grows in
# its seams (painted lines and patches on the body, the arms and the legs, and loose cushions of moss on the head, the
# fists and the feet); the straps are weathered olive-brown leather; the seal is a grey stone square with a round
# Dacian spiral carved in pale gold in place of Golett's square one; the eyes glow pale gold in a darker grey band.
# Kept from the base as they are: arms(), legs(), the strap, ell_point(), glyph_eyes() and the frame's constants.
# Copied and changed: body() (moss seams; the round spiral on the seal) and head() (the band dark grey, a moss cushion).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, unit, inside, args, boxy, hull, lumpy, lathe, outward, sibling

go = sibling("golett")

# --- colours, sampled from the picture (Golurk-Carpathia grows from these) --------------------------------------------
STONE, ROCK, ROCKSHADE = "#979993", "#A8AAA4", "#868983"
MOSS, MOSSDARK = "#6CA737", "#4E862C"
STRAP = "#6E6450"
SEAL, SPIRAL = "#AEAFA9", "#E6CF8E"
GLOW, SLOT, BAND = "#F4E5A4", "#3A3C39", "#62655F"


def recolour(mod):
    """The base's colour globals set to the form's, read by its functions as they are called."""
    mod.DEEP, mod.PATCH, mod.ROCK, mod.ROCKSHADE = STONE, MOSS, ROCK, ROCKSHADE
    mod.STRAP, mod.SEAL, mod.SPIRAL, mod.GLOW, mod.SLOT = STRAP, SEAL, SPIRAL, GLOW, SLOT


def seams(centre, radius, lines, width, front=None):
    """
    A paint mask of moss in a stone's seams: lines given as (s, z) points, s the arc round the upright axis through
    centre (x, y) at radius (nought at the front, -Y; plus toward +X), each line width across.
    """
    cx, cy = centre
    segs = [(np.array(a, float), np.array(b, float)) for pl in lines for a, b in zip(pl, pl[1:])]
    def mask(P):
        th = np.arctan2(P[:, 0] - cx, -(P[:, 1] - cy))
        q = np.stack([th * radius, P[:, 2]], 1)
        m = np.zeros(len(P))
        for a, b in segs:
            t = np.clip(((q - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
            d = np.linalg.norm(q - (a + t[:, None] * (b - a)), axis=1)
            m = np.maximum(m, inside(d - width / 2, 0.002))
        return m
    return mask


def moss_cap(k, name, c, r, bone, seed=3, mirror=False):
    """A loose cushion of moss lying on a stone: a flat lumpy ball."""
    k.add(name, outward(ell(c, r, rot=(0, 0, seed * 37 % 90), deform=lumpy(3 + seed % 3, 2, 0.22), sub=3)), MOSS,
          bone, fuse=False, mirror=mirror, surface="leaf")


def round_spiral(k, name, centre, normal, up, turn, r0, r1, turns, lift, radius, bone, colour=SPIRAL):
    """A raised round spiral (a carved Dacian spiral) on a flat face: a tube winding out from r0 to r1."""
    nz = unit(*normal)
    ex = np.cross(np.array(up, float), nz); ex /= np.linalg.norm(ex)
    ey = np.cross(nz, ex)
    a = math.radians(turn)
    ex, ey = ex * math.cos(a) + ey * math.sin(a), -ex * math.sin(a) + ey * math.cos(a)
    th = np.linspace(0, 2 * math.pi * turns, int(28 * turns) + 2)
    rr = r0 + (r1 - r0) * th / th[-1]
    pts = [np.array(centre) + ex * (r * math.cos(t)) + ey * (r * math.sin(t)) + nz * lift for r, t in zip(rr, th)]
    k.add(name, outward(tube(pts, [radius] * len(pts), seg=10, per=3)), colour, bone, fuse=False, surface="shell")


# the moss's seams over the barrel, in (arc, height): the front's are kept clear of the seal and the straps' middle
BODY_SEAMS = [[(-0.2, 0.33), (-0.14, 0.3), (-0.09, 0.32), (-0.05, 0.37)],
              [(0.07, 0.115), (0.12, 0.15), (0.18, 0.14), (0.24, 0.18)],
              [(-0.27, 0.16), (-0.2, 0.13), (-0.13, 0.11)],
              [(0.16, 0.33), (0.21, 0.29), (0.27, 0.31)],
              [(0.31, 0.34), (0.37, 0.28), (0.45, 0.3)], [(-0.3, 0.26), (-0.37, 0.2), (-0.46, 0.22)],
              [(0.33, 0.1), (0.4, 0.15), (0.47, 0.13)], [(-0.33, 0.36), (-0.4, 0.32)],
              [(0.0, 0.38), (0.05, 0.36), (0.1, 0.385)]]


def body(k):
    """Golett's body() with the form's moss and a round spiral on the seal."""
    k.add("body", ell(go.BODY_C, go.BODY_R), STONE, "body")
    blots = [((0.13, -0.05, 0.13), (0.05, 0.05, 0.04)), ((-0.12, -0.07, 0.11), (0.045, 0.045, 0.04)),
             ((0.1, 0.09, 0.32), (0.06, 0.05, 0.05)), ((-0.14, 0.04, 0.3), (0.045, 0.05, 0.05)),
             ((0.0, 0.1, 0.12), (0.07, 0.05, 0.05)), ((-0.06, -0.1, 0.36), (0.04, 0.04, 0.03)),
             ((0.0, -0.03, 0.39), (0.07, 0.07, 0.025))]
    def patches(P):
        m = np.zeros(len(P))
        for c, r in blots:
            q = (P - np.array(c)) / np.array(r)
            m = np.maximum(m, inside(np.sqrt((q ** 2).sum(1)) - 1, 0.08))
        return m
    k.paint(patches, MOSS, on=["body"])
    k.paint(seams((0, 0), 0.15, BODY_SEAMS, 0.011), MOSS, on=["body"])
    for s in (1, -1):
        go.strap(k, f"strap{'R' if s > 0 else 'L'}", go.BODY_C, go.BODY_R,
                 (math.cos(math.radians(38)), 0, s * math.sin(math.radians(38))), 0.034, "body")
    # the seal: Golett's grey square plate turned on its face, a round spiral of pale gold carved on it
    n = (0, -1, 0.06)
    p = go.ell_point(go.BODY_C, go.BODY_R, unit(*n)) + np.array([0, -0.012, 0])
    half, turn = 0.058, 24
    nz = unit(*n)
    ex = np.cross(np.array([0, 0, 1.0]), nz); ex /= np.linalg.norm(ex)
    ey = np.cross(nz, ex)
    a = math.radians(turn)
    ex, ey = ex * math.cos(a) + ey * math.sin(a), -ex * math.sin(a) + ey * math.cos(a)
    pts = []
    for sa in (-1, 1):
        for sb in (-1, 1):
            for t, h in ((-0.012, half * 0.9), (0.0, half), (0.009, half * 0.92)):
                pts.append(p + ex * sa * h + ey * sb * h + nz * t)
    k.add("seal", hull(pts), SEAL, "body", fuse=False, surface="shell")
    round_spiral(k, "sealspiral", p, n, (0, 0, 1), 200, 0.004, 0.043, 1.8, 0.0105, 0.0064, "body")


def head(k):
    """Golett's faceted head in grey stone; the band for the eyes darker grey; a cushion of moss on its top."""
    c = go.HEAD_C
    pts = []
    for z, hx, hyf, hyb in ((0.375, 0.07, 0.065, 0.06), (0.405, 0.088, 0.078, 0.07), (0.455, 0.086, 0.076, 0.074),
                            (0.488, 0.068, 0.05, 0.066)):
        for sx in (-1, 1):
            pts += [(sx * hx, c[1] - hyf, z), (sx * hx * 1.08, c[1], z), (sx * hx, c[1] + hyb, z),
                    (sx * hx * 0.55, c[1] - hyf * 1.03, z), (sx * hx * 0.55, c[1] + hyb * 1.03, z)]
    pts.append((-0.015, c[1] + 0.035, 0.512))
    k.add("head", hull(pts), ROCK, "head", fuse=False, surface="shell")
    k.add("band", ell((0, go.FACE_Y + 0.0075, go.EYE_Z), (0.072, 0.0075, 0.034), deform=boxy(5)), BAND, "head")
    k.add("neck", ell((0, 0.0, 0.37), (0.06, 0.055, 0.03)), STONE, "body")
    moss_cap(k, "headmoss", (0.03, 0.012, 0.487), (0.05, 0.05, 0.013), "head", seed=5)
    moss_cap(k, "headmossback", (-0.035, 0.045, 0.476), (0.035, 0.03, 0.012), "head", seed=7)


def mosses(k):
    """Moss on the arms and legs (painted) and cushions of it on the fists and feet (loose)."""
    def limbs(P):
        ax = np.abs(P[:, 0])
        m = inside(np.linalg.norm(np.stack([ax - 0.13, P[:, 1] + 0.005, P[:, 2] - 0.305], 1), axis=1) - 0.032, 0.003)
        m = np.maximum(m, inside(np.linalg.norm(np.stack([ax - 0.08, P[:, 1] + 0.02, P[:, 2] - 0.12], 1), axis=1) - 0.03, 0.003))
        return m
    k.paint(limbs, MOSS, on=["arm", "leg"])
    F, Ft = go.FIST, go.FOOT
    moss_cap(k, "fistmoss", (F[0] + 0.012, F[1] + 0.01, F[2] + 0.07), (0.05, 0.048, 0.014), "arm{s}", seed=2, mirror=True)
    moss_cap(k, "footmoss", (Ft[0] + 0.01, Ft[1] + 0.012, Ft[2] + 0.04), (0.04, 0.042, 0.011), "leg{s}", seed=4, mirror=True)


def build(k):
    recolour(go)
    body(k)
    head(k)
    go.arms(k)
    go.legs(k)
    mosses(k)
    k.build(voxel=go.VOXEL, smooth=4, band=0.006)
    k.eye_states(lambda state: go.glyph_eyes(k, state, (-go.EYE_X, go.EYE_X), go.EYE_Z, go.EYE_HALF, go.FACE_Y,
                                             ((0.0, 0.3, 0.58), (-0.32, 0.3, 0.58)), lid=BAND, glow=GLOW, slot=SLOT))


if __name__ == "__main__":
    src, dst = args()
    k = Kit(src, coat="shell")
    build(k)
    k.export(dst)
