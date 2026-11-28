# Poartaur sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/poartaur.py -- <the export's Poartaur.glb> <out.glb>
#
# Grown from dulgherel.py (sibling("dulgherel")): the line's polished brown wood, its pale rope twist of slanted lobes,
# its curled shavings with moss among them, its glossy dark eyes; the beetle itself still hangs under the beam.
# From the picture (10189-Poartaur.jpg) and its brief (CP-dex-4-folk-and-legends.md, 189): a living carved gate of
# Maramures, the masses largest first: two massive oak pillars for legs, flaring at their feet into roots with grey
# claws, carved with a band of zigzags, a sun and the tree of life and wound with a rope twist and ivy; a squared beam
# across them for shoulders, its ends showing the log's rings, the rope twist along its front and back over a band of
# carved triangles; at its middle the face, a carved sun of wavy rays round a disc with a calm face; a little shingled
# roof over it for a head; curls of shavings, moss and two antler-like branches on the beam's top.
# The picture shows what the brief does not: under the beam behind the sun hangs the beetle's body with four jointed
# legs and chisel claws (Dulgherel carried on in its evolution). Kept, on `body`, short so it never reads as legs on the
# ground. The picture's sprouting twigs at the pillars' sides are kept short; grass round the feet is scenery.
# Skeleton: body (0, 0, 0.86), head (0, 0, 0.9), legs (+-0.36, 0, 0.76). The export stands 1.154 tall.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, srgb, unit, inside, eye_look, polygon, lumpy, boxy, tri, args, hull, slab,
                       leaf, outward, sibling)

du = sibling("dulgherel")
WOOD = "#9E6638"           # the oak, the line's shell wood a little paler
CARVE = "#6A3F22"          # the carved lines
ENDS = "#C69660"           # the beam's cut ends
RINGS = "#8C5A32"
SUNC = "#C99052"           # the sun's disc, golden wood
RAYS = "#B47A42"
GABLE = "#B57D48"
SHINGLE = "#7A4C2E"
SHINGLE2 = "#653C24"
IVY = "#5E9A3A"
IVYD = "#3F7A2A"
CLAWG = "#8E8F8A"
UNDER, ROPE, SHAVE, SHAVE2, MOSS, CLAW = du.UNDER, du.ROPE, du.SHAVE, du.SHAVE2, du.MOSS, du.CLAW
INK = srgb("#3A2414")
SCLERA, IRIS, PUPIL = srgb("#F0DBA2"), srgb("#4A2C16"), srgb("#1A0F08")

# --- Poartaur's frame -------------------------------------------------------------------------------------------------
PX = 0.34                    # the pillars' middles
PW, PD = 0.112, 0.102        # their half width and half depth
BEAM_C = np.array([0.0, 0.0, 0.855])
BEAM_R = np.array([0.5, 0.115, 0.108])
DISC_C = np.array([0.0, -0.16, 0.825])
DISC_R = np.array([0.148, 0.062, 0.148])


def pillar_uv(P, s):
    """Across the face of a pillar a point lies on (front, back or side), and whether it is on the pillar's post."""
    dx, dy = P[:, 0] - PX * s, P[:, 1]
    side = np.abs(dx) / PW > np.abs(dy) / PD
    u = np.where(side, dy, dx)
    post = inside(np.maximum(np.abs(dx) - PW * 1.25, np.abs(dy) - PD * 1.25), 0.004)
    return u, post


def carvings(P, s):
    """The pillar's carved motifs, a mask: the band of zigzags, a sun, the tree of life."""
    u, post = pillar_uv(P, s)
    z = P[:, 2]
    zig = inside(np.abs(z - (0.685 + 0.016 * tri(u / 0.05))) - 0.007, 0.002)
    lines = inside(np.abs(z - 0.66) - 0.005, 0.002) + inside(np.abs(z - 0.712) - 0.005, 0.002)
    band = np.clip(zig + lines, 0, 1) * inside(np.abs(z - 0.686) - 0.032, 0.002)
    zc = 0.555
    rho = np.hypot(u, z - zc); th = np.arctan2(z - zc, u)
    sun = (inside(np.abs(rho - 0.064) - 0.007, 0.002) + inside(rho - 0.026, 0.002)
           + inside(np.abs(rho - 0.045) - 0.011, 0.002) * inside(-tri(th * 12 / (2 * math.pi)) - 0.1, 0.05))
    zt = 0.3
    re = np.hypot(u / 0.078, (z - zt) / 0.115)
    tree = (inside(np.abs(re - 1) - 0.08, 0.01) + inside(np.abs(u) - 0.008, 0.002) * inside(np.abs(z - zt + 0.01) - 0.085, 0.002)
            + inside(np.abs(np.abs(u) - (z - zt + 0.02) * 0.75) - 0.007, 0.002) * inside(np.abs(z - zt - 0.03) - 0.05, 0.002)
            * inside(np.abs(u) - 0.06, 0.002))
    return np.clip(band + sun + tree, 0, 1) * post


def poartaur(src, out):
    k = Kit(src, coat="shell")
    # --- the pillars: square posts of oak on the legs, flaring into roots with grey claws -----------------------------
    for s, side in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        k.add(f"post{side}", ell((PX * s, 0, 0.43), (PW, PD, 0.37), deform=boxy(7)), WOOD, f"leg{side}")
        k.add(f"flare{side}", ell((PX * s, 0, 0.13), (0.16, 0.148, 0.11), deform=lumpy(4, 2, 0.12)), WOOD, f"leg{side}")
        for j, ang in enumerate((-150, -105, -60, -15, 40, 100, 150, 215)):
            a = math.radians(ang)
            d = np.array([math.cos(a), math.sin(a), 0])
            root0 = np.array([PX * s, 0, 0.13]) + d * 0.08
            root1 = np.array([PX * s, 0, 0.0]) + d * 0.19 + np.array([0, 0, 0.04])
            k.add(f"root{side}{j}", tube([root0, (root0 + root1) / 2 + np.array([0, 0, 0.01]), root1],
                                         [0.058, 0.048, 0.034]), WOOD, f"leg{side}")
            if ang < 0 or ang > 180:         # claws on the roots that face the front and the sides
                tip = root1 + d * 0.06 + np.array([0, 0, -0.03])
                b = root1 - d * 0.005
                pr = np.cross(d, (0, 0, 1))
                k.add(f"claw{side}{j}", hull([b + pr * 0.022 + np.array([0, 0, 0.02]), b - pr * 0.022 + np.array([0, 0, 0.02]),
                                              b + pr * 0.02 - np.array([0, 0, 0.02]), b - pr * 0.02 - np.array([0, 0, 0.02]),
                                              tip]), CLAWG, f"leg{side}", fuse=False, surface="shell")
        k.paint(lambda P, s=s: carvings(P, s) * inside(P[:, 2] - 0.74, 0.004) * inside(0.18 - P[:, 2], 0.004), CARVE,
                on=[f"post{side}"])
        # The rope twist wound down the post, one and a quarter turns
        t = np.linspace(0, 1, 40)
        th = math.radians(200 if s > 0 else -20) + s * t * 2.5 * math.pi
        r = np.hypot(PW, PD) * 0.96
        path = np.stack([PX * s + r * np.cos(th) * 0.98, r * np.sin(th) * 0.92, 0.72 - t * 0.5], axis=1)
        sq = np.stack([np.cos(th), np.sin(th), np.zeros_like(th)], axis=1)
        # The post is square: the rope's points pulled onto its faces
        dx, dy = path[:, 0] - PX * s, path[:, 1]
        f = 1 / np.maximum(np.abs(dx) / PW, np.abs(dy) / PD)
        path = np.stack([PX * s + dx * f, dy * f, path[:, 2]], axis=1)
        du.rope(k, f"wind{side}", path, sq, ROPE, f"leg{side}", lobe=0.072, thick=0.026, wide=0.03, step=0.034, tilt=42)
        # Ivy: a vine up the post's outer and front faces, broad leaves along it
        vt = np.linspace(0, 1, 9)
        vth = math.radians(-30 if s > 0 else 210) - s * vt * 1.6 * math.pi
        vine = np.stack([PX * s + (PW + 0.014) * 1.25 * np.cos(vth), (PD + 0.014) * 1.25 * np.sin(vth), 0.73 - vt * 0.48],
                        axis=1)
        dx, dy = vine[:, 0] - PX * s, vine[:, 1]
        f = (1 / np.maximum(np.abs(dx) / PW, np.abs(dy) / PD)) * 1.12
        vine = np.stack([PX * s + dx * f, dy * f, vine[:, 2]], axis=1)
        k.add(f"vine{side}", outward(tube(vine, [0.016] * len(vine))), IVYD, f"leg{side}", fuse=False, surface="leaf")
        for i in range(1, len(vine), 1):
            o = np.array([vine[i, 0] - PX * s, vine[i, 1], 0]); o /= np.linalg.norm(o)
            d = o * 0.55 + np.array([0, 0, 1.0 if i % 2 else -1.0])
            k.add(f"ivy{side}{i}", outward(leaf(vine[i] - o * 0.006, d, 0.1, 0.05, 0.014)),
                  IVY if i % 2 else IVYD, f"leg{side}", fuse=False, surface="leaf")
        # A short twig sprouting from the post's outer side
        b0 = np.array([(PX + PW - 0.01) * s, 0.02, 0.5])
        k.add(f"twig{side}", outward(tube([b0, b0 + np.array([0.07 * s, 0, 0.06]), b0 + np.array([0.1 * s, 0.01, 0.15])],
                                          [0.026, 0.02, 0.016])), WOOD, f"leg{side}", fuse=False, surface="shell")
        k.add(f"twigb{side}", outward(tube([b0 + np.array([0.06 * s, 0, 0.05]), b0 + np.array([0.12 * s, -0.01, 0.07])],
                                           [0.018, 0.014])), WOOD, f"leg{side}", fuse=False, surface="shell")

    # --- the beam across the shoulders, the beetle's body hanging under it -----------------------------------------------
    k.add("beam", ell(BEAM_C, BEAM_R, deform=boxy(7)), WOOD, "body")
    k.add("belly", ell((0, 0.03, 0.69), (0.13, 0.12, 0.085)), UNDER, "body")
    for s, side in ((1, "R"), (-1, "L")):
        for j, (y0, dy) in enumerate(((-0.02, -0.05), (0.08, 0.04))):
            hip = np.array([0.07 * s, y0, 0.66])
            knee = np.array([0.15 * s, y0 + dy, 0.6])
            foot = np.array([0.13 * s, y0 + dy * 1.4, 0.5])
            k.add(f"hang{side}{j}", tube([hip, knee, foot], [0.026, 0.023, 0.02]), UNDER, "body")
            d = unit(0.0, dy, -1.0)
            k.add(f"hclaw{side}{j}", hull([foot + np.array([0.018, 0, 0.01]), foot + np.array([-0.018, 0, 0.01]),
                                           foot + np.array([0, 0.016, 0.012]), foot + np.array([0, -0.016, 0.012]),
                                           foot + d * 0.055]), du.JAW, "body", fuse=False, surface="shell")
    # The log's cut ends: pale end grain with rings
    def ends(P):
        return inside(0.47 - np.abs(P[:, 0]), 0.004)
    def rings(P):
        r = np.hypot(P[:, 1] / BEAM_R[1], (P[:, 2] - BEAM_C[2] - 0.01) / BEAM_R[2])
        return ends(P) * inside(np.abs(np.sin(r * 11.0)) - 0.28, 0.04) * inside(r - 0.95, 0.02)
    k.paint(ends, ENDS, on=["beam"])
    k.paint(rings, RINGS, on=["beam"])
    # The band of carved triangles under the rope, front and back, and a carved line along the beam's foot
    def triangles(P):
        x, z = P[:, 0], P[:, 2]
        tri_m = inside(z - (0.797 + 0.022 * (tri(x / 0.07) + 1) / 2), 0.002) * inside(0.79 - z, 0.002)
        line = inside(np.abs(z - 0.779) - 0.005, 0.002)
        return np.clip(tri_m + line, 0, 1) * inside(np.abs(x) - 0.45, 0.004) * inside(0.08 - np.abs(P[:, 1]), 0.004)
    k.paint(triangles, CARVE, on=["beam"])
    for sgn, nm in ((-1, "ropef"), (1, "ropeb")):
        xs = np.linspace(-0.45, 0.45, 30)
        path = np.stack([xs, np.full_like(xs, sgn * (BEAM_R[1] - 0.004)), np.full_like(xs, 0.865)], axis=1)
        outs = np.tile([0, sgn, 0.0], (len(xs), 1))
        du.rope(k, nm, path, outs, ROPE, "body", lobe=0.07, thick=0.024, wide=0.032, step=0.034, tilt=42)

    # --- the beam's top: curls of shavings, moss, two antler-like branches -----------------------------------------------
    for s, side in ((1, "R"), (-1, "L")):
        for i, (x, y, e1, e2, R, st, col) in enumerate(((0.2, -0.03, (0, 1, 0.2), (0, 0, 1), 0.058, 0.4, SHAVE),
                                                        (0.31, 0.04, (0.3, 1, 0), (0, 0.2, 1), 0.052, 2.2, SHAVE2),
                                                        (0.42, -0.02, (1, 0.2, 0), (0, 0, 1), 0.05, 4.0, SHAVE))):
            k.add(f"curl{side}{i}", du.curl((x * s, y, 0.965 + R * 0.75), e1, e2, R, 0.06, 0.02, turns=1.4, shrink=0.6,
                                            start=st), col, "body", fuse=False, surface="leaf")
        for i, (x, y, r) in enumerate(((0.25, 0.02, 0.05), (0.37, -0.04, 0.042), (0.16, 0.05, 0.04))):
            k.add(f"moss{side}{i}", outward(ell((x * s, y, 0.962), (r * 1.4, r * 1.2, r * 0.55), deform=lumpy(4, 3, 0.25),
                                                sub=3)), MOSS, "body", fuse=False, surface="leaf")
        b0 = np.array([0.4 * s, 0.03, 0.94])
        k.add(f"branch{side}", outward(tube([b0, b0 + np.array([0.04 * s, 0.0, 0.08]), b0 + np.array([0.05 * s, 0.01, 0.16])],
                                            [0.026, 0.021, 0.016])), WOOD, "body", fuse=False, surface="shell")
        k.add(f"fork{side}", outward(tube([b0 + np.array([0.04 * s, 0, 0.07]), b0 + np.array([0.1 * s, 0.0, 0.12])],
                                          [0.019, 0.014])), WOOD, "body", fuse=False, surface="shell")
        k.add(f"forkb{side}", outward(tube([b0 + np.array([0.03 * s, 0.0, 0.05]), b0 + np.array([-0.02 * s, 0.01, 0.12])],
                                           [0.018, 0.013])), WOOD, "body", fuse=False, surface="shell")

    # --- the head: a little shingled roof over the beam's middle, the carved sun with its face before it ------------------
    gable = []
    for y in (-0.12, 0.12):
        for x, z in ((-0.13, 0.95), (0.13, 0.95), (0.13, 1.0), (-0.13, 1.0), (0.0, 1.1)):
            gable.append((x, y, z))
    k.add("gable", hull(gable), GABLE, "head", fuse=False, surface="shell")
    # Three rows of shingles a side, each row a plate lapping over the one below
    for s in (1, -1):
        ang = math.radians(38)
        ex = np.array([0, 1.0, 0])
        ez = np.array([-s * math.cos(ang), 0, math.sin(ang)])         # up the slope toward the ridge
        n = np.cross(ex, ez)
        for r in range(3):
            lo = 0.0 + r * 0.06
            origin = np.array([0.175 * s, 0, 0.958]) + ez * lo + n * (0.012 * s * 0 + 0.0) + np.array([0, 0, 0.02 + 0.006 * r])
            outline = [(-0.165, 0.0), (0.165, 0.0), (0.165, 0.085), (-0.165, 0.085)]
            # notched lower edge: the shingles' ends
            notched = [(-0.165, 0.085), (-0.165, 0.0)]
            for q in range(8):
                a0 = -0.165 + q * 0.04125
                notched += [(a0 + 0.006, -0.012), (a0 + 0.035, -0.012), (a0 + 0.04125, 0.0)]
            notched += [(0.165, 0.085)]
            k.add(f"shingle{s}{r}", slab(notched, origin, ex, ez, 0.022), SHINGLE if r % 2 == 0 else SHINGLE2, "head",
                  fuse=False, surface="shell")
    k.add("ridge", hull([(-0.0, y, z) for y in (-0.15, 0.15) for z in (1.112, 1.135)]
                        + [(x, y, 1.11) for x in (-0.03, 0.03) for y in (-0.15, 0.15)]), SHINGLE2, "head", fuse=False,
          surface="shell")
    # The sun: a domed disc fused for the face's patches, wavy rays round it as one thick star
    k.add("disc", ell(DISC_C, DISC_R, deform=boxy(2.6)), SUNC, "head")
    k.add("nose", ell(DISC_C + np.array([0, -0.058, -0.008]), (0.019, 0.019, 0.04)), SUNC, "head")
    k.add("cheek", ell(DISC_C + np.array([0.062, -0.036, -0.036]), (0.036, 0.024, 0.03)), SUNC, "head", mirror=True)
    star = []
    NR = 16
    for i in range(NR * 4):
        a = 2 * math.pi * i / (NR * 4)
        ph = (i % 4)
        rr = (0.14, 0.2, 0.245, 0.2)[ph]
        a2 = a + 0.06 * math.sin(a * NR)          # a wave in every ray
        star.append((rr * math.cos(a2), rr * math.sin(a2)))
    k.add("rays", slab(star, DISC_C + np.array([0, 0.012, 0]), (1, 0, 0), (0, 0, 1), 0.034), RAYS, "head", fuse=False,
          surface="shell")
    # The disc's carved rim and a swirl on each cheek
    def rim(P):
        r = np.hypot(P[:, 0] - DISC_C[0], P[:, 2] - DISC_C[2])
        return inside(np.abs(r - 0.134) - 0.007, 0.002) * inside(P[:, 1] + 0.14, 0.004)
    k.paint(rim, CARVE, on=["disc"])
    def swirl(P):
        u = np.abs(P[:, 0]) - 0.088; v = P[:, 2] - (DISC_C[2] - 0.05)
        r = np.hypot(u, v)
        return inside(np.abs(r - 0.018) - 0.0045, 0.002) * inside(-v - 0.0, 0.003) * inside(P[:, 1] + 0.17, 0.004)
    k.paint(swirl, ENDS, on=["disc", "cheek"])
    # The calm mouth, a carved smile
    mp, mn = du.on_ell(DISC_C, DISC_R, (0, -1, -0.42))
    CB = srgb(SUNC)
    def mouth(u, v):
        c = np.tile(CB, (len(u), 1))
        c[(np.abs(v - (0.35 - 0.6 * (1 - u * u))) < 0.22) & (np.abs(u) < 0.85)] = INK
        return c
    k.decal(mp, mn, (0.046, 0.019), mouth, eps=0.004, rings=8, segs=44)
    k.build(voxel=0.009, smooth=4, band=0.012, wband=0.06)
    du.board(k.ob)

    PTS = [(-1, 0.0), (-0.55, -0.62), (0.2, -0.78), (0.8, -0.45), (1, 0.05), (0.6, 0.6), (-0.1, 0.72), (-0.7, 0.45)]
    def open_look(u, v):
        c = np.tile(SCLERA, (len(u), 1))
        c[((u - 0.02) / 0.5) ** 2 + ((v + 0.02) / 0.72) ** 2 < 1] = IRIS
        c[((u - 0.02) / 0.3) ** 2 + ((v + 0.04) / 0.45) ** 2 < 1] = PUPIL
        c[((u - 0.18) / 0.15) ** 2 + ((v - 0.26) / 0.2) ** 2 < 1] = (1, 1, 1)
        rr = (u / 1.0) ** 2 + (v / 0.78) ** 2
        c[rr > 0.84] = INK
        return c
    def eyes(state):
        p, nrm = du.on_ell(DISC_C, DISC_R, (0.46, -1, 0.26))
        look = eye_look(state, open_look, srgb(SUNC), INK, line=0.18)
        k.decal(p, nrm, (0.05, 0.035), look, eps=0.004, outline=polygon(PTS), rings=20, segs=56)
        m = np.array([-1, 1, 1.0])
        k.decal(p * m, nrm * m, (0.05, 0.035), lambda u, v, look=look: look(-u, v), eps=0.004,
                outline=polygon([(-a, b) for a, b in PTS]), rings=20, segs=56)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    poartaur(*args())
