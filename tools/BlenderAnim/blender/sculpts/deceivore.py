# Deceivore (No. 2303, Steel/Fairy, from Mawile at level 130 holding an Iron Ball) sculpted on the skeleton and clips
# of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/deceivore.py -- <the export's Deceivore.glb> <out.glb>
#
# The design (plan 03 · D14, Hoenn's batch: "taller, a longer dress striped black down its front, its great jaw longer
# with steel fangs along its edge and two curved horns at the jaw's root"), grown from mawile.py and run through its
# own functions (its head, its pleated skirt, its arms and hands, its strands and its eyes): the whole drawn up taller,
# a black stripe running down the front of the dress from waist to hem, the great jaw drawn out a little longer behind
# the head, its fangs grown and turned steel, and two curved horns of steel standing up from the jaw's root and sweeping
# back over it. The build is Mawile's, laid on Mawile's frame and scaled as it is written to Deceivore's skeleton
# (1.03 across and along, 1.1 up).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, tube, ribbon, hull, unit, args, sibling, outward

STEEL, STEEL_DARK, STRIPE = "#B9C3CE", "#7F8A98", "#3A3A42"
SCALE = np.array([1.03, 1.03, 1.1])
LONGER = 0.04                        # what the jaw is drawn out along its way


def deceivore(src, out):
    m = sibling("mawile")
    m.TEETH = STEEL
    ROOT, D, LAT = m.ROOT, m.D, m.LAT
    plain = Kit

    class Deceive(plain):
        def add(self, name, shape, color, bone, **kw):
            if bone == "maw" and not getattr(self, "mine", False):
                V, F = shape
                along = np.clip((V - ROOT) @ D, 0, None)
                V = V + np.outer(along * LONGER, D)
                if name.startswith(("tooth", "fang")):          # the fangs grown, steel, about their roots
                    base = V[:4].mean(axis=0)
                    V = base + (V - base) * 1.5
                shape = (V, F)
            return plain.add(self, name, shape, color, bone, **kw)

        def build(self, *a, **kw):
            if not getattr(self, "laid", False):
                self.laid = True
                self.mine = True
                own(self)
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

    def own(k):
        # the black stripe down the front of the dress, waist to hem, following its flare
        prof = [(0.045, 0.3), (0.06, 0.25), (0.078, 0.18), (0.1, 0.1), (0.126, 0.012)]
        zs = np.linspace(0.285, 0.04, 9)
        rs = np.interp(zs, [p[1] for p in prof][::-1], [p[0] for p in prof][::-1])
        low = np.clip((0.2 - zs) / 0.19, 0, 1)
        rs = rs * (1 + 0.06 * low) + 0.004
        pts = [(0.0, -r, z) for r, z in zip(rs, zs)]
        k.add("stripe", outward(ribbon(pts, list(0.03 + 0.06 * (0.3 - zs)), thick=0.008, face=(0, -1, 0.35))),
              STRIPE, "body", fuse=False, surface="skin")
        # two curved horns of steel from the jaw's root, standing up and sweeping back over the jaw
        for s, side in ((1, "R"), (-1, "L")):
            base = ROOT + LAT * 0.05 * s + np.array([0, 0, 0.05])
            pts = [base, base + np.array([0, 0, 0.08]) + LAT * 0.03 * s,
                   base + np.array([0, 0, 0.13]) + D * 0.06 + LAT * 0.04 * s,
                   base + np.array([0, 0, 0.14]) + D * 0.15 + LAT * 0.04 * s]
            k.add("horn" + side, outward(tube(pts, [0.034, 0.027, 0.018, 0.005])), STEEL, "maw", fuse=False,
                  surface="shell")
            k.add("hornbase" + side, outward(tube(pts[:2], [0.038, 0.033])), STEEL_DARK, "maw", fuse=False,
                  surface="shell")

    m.Kit = Deceive
    m.mawile(src, out)


if __name__ == "__main__":
    deceivore(*args())
