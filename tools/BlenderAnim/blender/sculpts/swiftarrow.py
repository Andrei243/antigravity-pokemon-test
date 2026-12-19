# Swiftarrow (No. 2277, Normal/Flying, from Swellow at level 130 after a hundred critical hits) sculpted on the
# skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/swiftarrow.py -- <the export's Swiftarrow.glb> <out.glb>
#
# The design (plan 03 · D14, Hoenn's batch: "longer and narrower, the red of its breast running to a point and up
# into its crest, longer wings, and tail streamers twice as long, each ending in fletching of navy, red and white"),
# grown from swellow.py and taillow.py (their frame, body, wings, face, beak, legs and narrow fierce eyes): a slimmer
# body, the red bib drawn down into a long point on the belly, the crest of three swept feathers red, the primaries
# longer and lower, and the two streamers drawn out half as long again as Swellow's, each ending in an arrow's
# fletching: three vanes round the shaft, navy, red and white. The build is laid on Swellow's frame and scaled as it
# is written to Swiftarrow's skeleton (0.92 across, 1.1 along, 1.05 up).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, inside, unit, sibling, args

sw = sibling("swellow")
t = sw.t
SCALE = np.array([0.92, 1.1, 1.05])


def frame():
    F = sw.frame()
    F.BODY = ((0, 0.01, 0.255), (0.1, 0.155, 0.16), (-22, 0, 0))
    F.PRIMARY = ((0.075, 0.16, 0.2), (0.04, 0.56, 0.06), 0.08, 0.032)
    F.PRONG = (np.array([0.13, 0.66, 0.66]), 0.04, 0.03)
    # the red bib drawn down to a long point on the belly
    F.REDMASK = [(0.0, 0.52), (0.028, 0.5), (0.05, 0.47), (0.07, 0.45), (0.085, 0.42), (0.11, 0.39),
                 (0.14, 0.33), (0.13, 0.26), (0.08, 0.17), (0.0, 0.07)]
    return F


def crest(k, F):
    """Swellow's three swept feathers, red, the middle one longest."""
    back = F.H + np.array([0, F.HR[1] * 0.7, F.HR[2] * 0.35])
    for i, (x, dz, ln) in enumerate(((0.0, 0.06, 0.16), (0.03, 0.01, 0.12), (-0.03, 0.01, 0.12))):
        tip = back + np.array([x * 2.4, ln, dz - 0.02])
        k.add(f"crest{i}", t.spike(back + np.array([x, -0.05, 0.02]), tip, 0.05, 0.03,
                                   side=(1, 0, 0.3 * np.sign(x))), t.RED, "head", fuse=False)


def streamers(k, F):
    """Two long navy shafts, each ending in a fletching of three vanes: navy, red and white."""
    m = np.array([-1, 1, 1.0])
    tip, w, th = F.PRONG
    for s, side in ((1, "R"), (-1, "L")):
        b = F.TAILBASE * (m if s < 0 else 1)
        e = tip * (m if s < 0 else 1)
        d = unit(*(e - b))
        k.add(f"shaft{side}", t.spike(b, e, w * 0.7, th, at=0.5), t.NAVY, "tail", fuse=False)
        a = np.cross(d, (0, 0, 1.0)); a /= np.linalg.norm(a); up = np.cross(a, d)
        for j, (ang, col) in enumerate(((90, t.NAVY), (210, t.RED), (330, t.WHITE))):
            r = math.radians(ang + (0 if s > 0 else 0))
            out = math.cos(r) * a * s + math.sin(r) * up
            root = e - d * 0.11
            vane_tip = e - d * 0.02 + out * 0.045
            k.add(f"vane{side}{j}", t.spike(root + out * 0.006, vane_tip, 0.07, 0.012, side=d, at=0.45), col, "tail",
                  fuse=False)


def swiftarrow(src, out):
    F = frame()
    plain = Kit

    class Scaled(plain):
        def export(self, out):
            import bpy
            from mathutils import Vector
            for o in bpy.data.objects:
                if o.type == "MESH":
                    mw, mi = o.matrix_world, o.matrix_world.inverted()
                    for v in o.data.vertices:
                        w = mw @ v.co
                        v.co = mi @ Vector((w.x * SCALE[0], w.y * SCALE[1], w.z * SCALE[2]))
            return plain.export(self, out)

    k = Scaled(src, coat="fur")
    t.body(k, F)
    t.wings(k, F)
    t.face(k, F)
    sw.chevron(k, F)
    t.beak(k, F)
    crest(k, F)
    streamers(k, F)
    t.legs(k, F, foot=sw.LEGRED, claw=sw.CLAW)
    k.build(voxel=F.VOXEL)
    LID = srgb(t.NAVY)
    k.eye_states(t.eyes(k, F, open_look=sw.eye_open(F, LID)))
    k.export(out)


if __name__ == "__main__":
    swiftarrow(*args())
