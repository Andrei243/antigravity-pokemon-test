# Coloanel sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/coloanel.py -- <the export's Coloanel.glb> <out.glb>
#
# The design (Carpathia No. 10197, the Bead Pokémon; picture 10197-Coloanel.jpg): two stacked faceted beads of polished
# golden-brown metal, the upper one a little wider and carrying the face, the lower one the body, and two stubby
# pyramid feet. The face: two round glowing eyes (a dark bronze rim, pale cyan, a bright core) under heavy faceted
# brows that slope a little toward the middle, a ridge down the middle of the face between them, and a down-pointing
# wedge of a muzzle under the eyes.
#
# Every bead is a loose hull of stacked rings of points (flat facets, hard edges, as the picture's gem-cut beads); the
# eyes lie on two thin fused plates standing just proud of the head's two front facets.
#
# The line's frame (Coloanfinit grows from it through sibling): the palette, ring() and bead(), the head's rings
# (HEAD), face() which lays the brows, the muzzle and the eye plates on a head and returns the eye-laying function.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, srgb, unit, eye_look, boxy, hull, args

GOLD = "#B98B4E"           # the picture's polished golden brown, sampled
SHADE = "#8F6634"          # the shaded facets: brows and muzzle
RIM, EYEGLOW, CORE = "#5A3D20", "#9FE7EE", "#F4FADC"


def ring(z, r, n, rot, c=(0.0, 0.0), jit=0.0, seed=0, back_only=True):
    """n points round a ring of radius r at height z about c, the first at rot degrees from +X toward +Y (the front is
    -Y, at -90). jit roughens the angles and radii of the points behind the face (|angle - front| > 100 degrees), so
    the back's facets differ from the front's."""
    rs = np.random.RandomState(seed)
    pts = []
    for i in range(n):
        a = math.radians(rot + 360.0 * i / n)
        rr = r
        if jit:
            off = abs(((math.degrees(a) + 90 + 180) % 360) - 180)
            if not back_only or off > 100:
                a += math.radians(rs.uniform(-1, 1) * jit * 40)
                rr = r * (1 + rs.uniform(-1, 1) * jit * 0.25)
        pts.append((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a), z))
    return pts


def bead(rings, c=(0.0, 0.0), tilt=0.0, pivot=None, jit=0.0, seed=0):
    """A faceted bead: the hull of its rings (z, r, n, rot), tilted by tilt degrees about the Y axis through pivot."""
    pts = []
    for i, (z, r, n, rot) in enumerate(rings):
        pts += ring(z, r, n, rot, c, jit, seed * 31 + i)
    P = np.array(pts)
    if tilt:
        p = np.array(pivot if pivot is not None else (c[0], c[1], P[:, 2].mean()))
        t = math.radians(tilt)
        m = np.array([[math.cos(t), 0, math.sin(t)], [0, 1, 0], [-math.sin(t), 0, math.cos(t)]])
        P = (P - p) @ m.T + p
    return hull(P)


# The head's rings about its belt (dz, r, n, rot): a narrow neck, a lower ring turned half a step (triangle facets),
# the belt at the eyes' foot with a corner at the front, the upper ring at the same angles (so the two front facets
# that carry the eyes are flat), and the flat hexagonal top.
HEAD = [(-0.110, 0.112, 6, 0.0), (-0.050, 0.176, 8, -67.5), (0.0, 0.226, 8, -90.0), (0.130, 0.200, 8, -90.0),
        (0.214, 0.118, 6, 0.0)]
BELT, UPPER = 2, 3


def head_rings(zb, s):
    return [(zb + dz * s, r * s, n, rot) for dz, r, n, rot in HEAD]


def facet_point(rings, c, t, s_):
    """A point on the head's +X front facet (between the belt's front corner and the next, from the belt up to the
    upper ring): t across from the middle ridge (0) to the facet's outer edge (1), s_ up the facet."""
    zb, rb = rings[BELT][0], rings[BELT][1]
    zu, ru = rings[UPPER][0], rings[UPPER][1]
    a0, a1 = math.radians(-90.0), math.radians(-45.0)
    def at(r, z, a):
        return np.array([c[0] + r * math.cos(a), c[1] + r * math.sin(a), z])
    lo = at(rb, zb, a0) + (at(rb, zb, a1) - at(rb, zb, a0)) * t
    hi = at(ru, zu, a0) + (at(ru, zu, a1) - at(ru, zu, a0)) * t
    return lo + (hi - lo) * s_


def facet_frame(rings, c):
    """The +X front facet's outward normal, its direction up the facet and across it."""
    p00, p10 = facet_point(rings, c, 0, 0), facet_point(rings, c, 1, 0)
    p01 = facet_point(rings, c, 0, 1)
    across = unit(*(p10 - p00)); upd = unit(*(p01 - p00))
    n = np.cross(across, upd); n /= np.linalg.norm(n)
    if n[1] > 0:
        n = -n
    return n, upd, across


def plate(c, n, up, r, thick=0.006, proud=0.0011):
    """A thin round fused plate on the plane through c with normal n, its front just proud of it: the ground an eye's
    patch is cast on where the bead under it is loose."""
    n = np.array(n, float); up = np.array(up, float)
    right = np.cross(up, n); right /= np.linalg.norm(right); up = np.cross(n, right)
    V, F = ell((0, 0, 0), (r, r, thick), deform=boxy(2.0))
    M = np.stack([right, up, n], axis=1)
    return V @ M.T + np.array(c, float) + n * (proud - thick), F


def eye_open(u, v):
    r = np.sqrt(u * u + v * v)
    c = np.tile(srgb(EYEGLOW), (len(u), 1))
    c[r < 0.42] = srgb(CORE)
    c[r > 0.78] = srgb(RIM)
    return c


def face(k, rings, c, bone, eye_half, s=1.0):
    """Lays the eye plates (fused), the brows and the muzzle (loose hulls) on a head of these rings, and returns
    lay(state), which lays the eyes for a state."""
    n, upd, across = facet_frame(rings, c)
    at = facet_point(rings, c, 0.52, 0.42)
    k.add("eyeplate", plate(at, n, upd, eye_half * 1.16), GOLD, bone, mirror=True)
    # The brow: a faceted ridge over the eye, its inner end a little lower (a calm, faintly stern look)
    b0 = facet_point(rings, c, 0.12, 0.86) - upd * 0.010 * s
    b1 = facet_point(rings, c, 0.92, 0.94)
    brow = []
    for p in (b0, b1):
        for dv in (-0.011 * s, 0.011 * s):
            brow.append(p + upd * dv - n * 0.004)
        brow.append(p + n * 0.013 * s - upd * 0.002)
    k.add("brow", hull(brow), SHADE, bone, fuse=False, mirror=True)
    # The muzzle: a small down-pointing wedge under the eyes, its root on the belt, its point on the facet below
    zb, rb = rings[BELT][0], rings[BELT][1]
    tl = facet_point(rings, c, 0.58, 0.02)
    tr = tl * np.array([-1, 1, 1]) + np.array([2 * c[0], 0, 0])
    tip = np.array([c[0], c[1] - rb * 0.86, zb - 0.068 * s])
    apex = np.array([c[0], c[1] - rb - 0.016 * s, zb - 0.014 * s])
    back = np.array([c[0], c[1] - rb * 0.80, zb - 0.008 * s])
    k.add("muzzle", hull([tl - n * 0.002, tr - n * 0.002, tip, apex, back, tl + upd * 0.008 - n * 0.006,
                          tr + upd * 0.008 - n * 0.006]), SHADE, bone, fuse=False)

    def lay(state):
        k.decal(at, n, (eye_half, eye_half), eye_look(state, eye_open, srgb(GOLD), srgb(RIM), line=0.16),
                up=upd, eps=0.002, rings=20, segs=56, mirror=True)
    return lay


def foot(x, y, half, h, s=1.0):
    """A stubby pyramid foot: a square root inside the bead, a smaller square on the ground."""
    pts = []
    for dx in (-1, 1):
        for dy in (-1, 1):
            pts.append((x + dx * half, y + dy * half, h))
            pts.append((x + dx * half * 0.45 + 0.004 * s, y + dy * half * 0.45 - 0.006 * s, 0.0))
    return hull(pts)


def coloanel(src, out):
    k = Kit(src, coat="metal")
    # The body bead: widest a little below its middle, narrowing to its top where the head sits on it
    body = [(0.042, 0.118, 6, 10.0), (0.108, 0.186, 8, -67.5), (0.222, 0.212, 8, -90.0), (0.300, 0.172, 7, -72.0),
            (0.350, 0.112, 6, 30.0)]
    k.add("bodybead", bead(body, jit=0.25, seed=3), GOLD, "body", fuse=False, surface="metal")
    # The head bead, a tenth wider than the body, its belt at the eyes' foot
    hr = head_rings(0.452, 1.0)
    k.add("headbead", bead(hr, jit=0.25, seed=7), GOLD, "head", fuse=False, surface="metal")
    lay = face(k, hr, (0.0, 0.0), "head", 0.046)
    k.add("foot", foot(0.074, -0.014, 0.036, 0.07), SHADE, "leg{s}", fuse=False, mirror=True, surface="metal")

    ob = k.build(voxel=0.0025, smooth=2)
    ob.data.polygons.foreach_set("use_smooth", [False] * len(ob.data.polygons))
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    coloanel(*args())
