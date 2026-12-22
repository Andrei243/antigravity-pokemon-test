# Streakoon (No. 2264, Normal/Ground, from Linoone at level 130 while it knows Dig) sculpted on the skeleton and
# clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/streakoon.py -- <the export's Streakoon.glb> <out.glb>
#
# The design (plan 03 · D14, Hoenn's batch: "lower and longer, the brown of a burrower, straight tan bands along its
# back, a black mask on a tan face, a banded tail, broad digging claws on its forefeet and a blunt snout"), grown
# from linoone.py and run through its own functions (its body, legs, spikes, tail and eyes): the cream turned the
# brown of turned earth, Linoone's arrows and stripes taken off and in their place two straight tan bands down the
# back from the crown to the tail's root; the head tan with a black mask through the eyes; the long tail ringed
# tan and brown; the pointed muzzle become a blunt one with a broad nose; on each forefoot three broad flat claws
# for digging, pale, standing forward. The build is Linoone's, laid on Linoone's frame and scaled as it is written to
# Streakoon's skeleton (1.08 across, 1.12 along, 0.92 up: lower and longer).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, hull, srgb, inside, unit, args, sibling

EARTH, TAN, MASK, CLAW = "#8A6A50", "#E0C89E", "#2A2422", "#EDE6DA"
SCALE = np.array([1.08, 1.12, 0.92])
SKIP = ("snout", "nose", "clawleg")


def streakoon(src, out):
    m = sibling("linoone")
    m.CREAM = EARTH
    m.BROWN = MASK                        # the eyes' lids lie in the mask
    HC, HR = m.HC, m.HR
    plain = Kit

    class Streak(plain):
        def add(self, name, shape, color, bone, **kw):
            if not getattr(self, "mine", False) and any(name.startswith(s) for s in SKIP):
                return
            return plain.add(self, name, shape, color, bone, **kw)

        def paint(self, mask, color, on=None):
            if not getattr(self, "mine", False):
                return                    # Linoone's stripes and arrows are not Streakoon's
            return plain.paint(self, mask, color, on=on)

        def build(self, *a, **kw):
            if not getattr(self, "laid", False):
                self.laid = True
                self.mine = True
                own(self, m)
                self.mine = False
            return plain.build(self, *a, **kw)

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

    def own(k, m):
        # the blunt snout and its broad nose
        k.add("snout", ell(HC + (0, -0.07, -0.014), (0.045, 0.052, 0.037)), TAN, "head")
        k.add("nose", ell(HC + (0, -0.121, -0.004), (0.024, 0.015, 0.017)), MASK, "head", fuse=False, surface="skin")
        # the broad digging claws on the forefeet: three flat pale blades each, standing forward
        for s, side in ((1, "R"), (-1, "L")):
            x, y = m.LX * s, m.FY
            for i, dx in enumerate((-0.019, 0.0, 0.019)):
                a = np.array([x + 0.002 * s + dx, y - 0.045, 0.02])
                d = unit(dx * 1.5, -1, -0.35)
                side_ = np.array([1.0, 0, 0])
                up = np.cross(d, side_)
                pts = [a + side_ * w + up * t for w in (-0.012, 0.012) for t in (-0.007, 0.007)]
                pts += [a + d * 0.045 + side_ * w * 0.5 + up * t * 0.6 for w in (-0.012, 0.012) for t in (-0.007, 0.007)]
                pts.append(a + d * 0.058)
                k.add(f"dig{side}{i}", hull(pts), CLAW, "leg" + side, fuse=False, surface="shell")

        # the head tan, then the black mask through the eyes from the muzzle back
        k.paint(lambda P: np.ones(len(P)), TAN, on=["head", "neck", "snout", "tuft", "cheek"])

        def mask(P):
            d = (P - HC) / HR
            mid = 0.18 + 0.1 * d[:, 1]
            return (inside(np.abs(d[:, 2] - mid) - 0.3, 0.04) * (np.abs(d[:, 0]) > 0.3) * (d[:, 1] > -1.2)
                    * (d[:, 1] < 0.75) * inside(np.linalg.norm(d, axis=1) - 2.0, 0.05))
        k.paint(mask, MASK)

        # two straight tan bands down the back, crown to the tail's root
        def bands(P):
            y = P[:, 1]
            run = (y > -0.29) & (y < 0.25)
            return inside(np.abs(np.abs(P[:, 0]) - 0.03) - 0.012, 0.003) * (P[:, 2] > 0.17) * run
        k.paint(bands, TAN, on=["body", "neck", "head"])

        # the tail ringed tan and brown
        TB, TD = m.TB, m.TD

        def rings(P):
            s = (P - TB) @ TD
            return ((s > 0.03) & (np.abs(((s / 0.05) % 1) - 0.5) < 0.25)).astype(float)
        k.paint(rings, TAN, on=["tail"])

    m.Kit = Streak
    m.linoone(src, out)


if __name__ == "__main__":
    streakoon(*args())
