# Sirenyss (No. 2368, Water/Fairy, from Gorebyss at level 150 holding a Deep Sea Scale) sculpted on the skeleton and
# clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/sirenyss.py -- <the export's Sirenyss.glb> <out.glb>
#
# The design (plan 03 · D14, Hoenn's batch: "longer, ribbon fins along its whole length, the snout finer and the
# tail's fan doubled"), grown from gorebyss.py, run through variant() and untouched: its pink body, its snout, its
# streamer and its eyes, the whole drawn out longer; along its back a ribbon fin of lilac edged in sky blue flowing
# from behind the head to the tail, rippling, and under it a shorter sky-blue ribbon; a frilled fan of a fin on each
# cheek behind the eye; the chest fins, the streamer's end and the tail turned sky blue; and the one disc at the
# tail's end become two fans splayed in a V. The midline ribbons lean 40 degrees to +X so their faces show to both
# cameras.
# The skeleton is Gorebyss's grown by about 1.15 (body (0.06, 0.368, 0.207), head (0, -0.046, 0.417)): the build is
# made in Gorebyss's frame and scaled as it is written, 1.15 across and up and 1.22 along, so it is longer.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, sheet, slab, ell, unit, outward, smoothstep

g = sibling("gorebyss")
dr = sibling("dratini")

LILAC, LILAC_DEEP, SKY, SKY_DEEP = "#C4A0EA", "#A27ED8", "#8CCAF0", "#5E9ED8"
RECOLOR = {g.LAV: SKY, g.LAVDARK: SKY_DEEP}
SCALE = np.array([1.15, 1.22, 1.15])


def ribbon_fin(line, s0, s1, side_sign, width, waves, lean_x=0.64):
    """A rippling fin along the line between its parameters s0 and s1, on its back (side_sign 1) or belly (-1)."""
    i0 = int(np.argmin(np.abs(line.S - s0))); i1 = int(np.argmin(np.abs(line.S - s1)))
    idx = np.linspace(i0, i1, 48).astype(int)
    C, T, Bel = line.C[idx], line.T[idx], line.bel[idx]
    R = np.interp(line.S[idx], np.arange(len(line.P)), line.R)
    X = np.array([1.0, 0, 0])
    Up = np.array([0, 0, 1.0]) - T * T[:, 2:3]
    Up /= np.linalg.norm(Up, axis=1, keepdims=True)
    D = Up * side_sign * math.cos(math.radians(40)) + X * math.sin(math.radians(40))
    D = D - T * (D * T).sum(1, keepdims=True); D /= np.linalg.norm(D, axis=1, keepdims=True)
    Nn = np.cross(T, D)

    def at(u, v):
        ui = np.clip((u * (len(idx) - 1)).round().astype(int), 0, len(idx) - 1)
        uu = 0.015 + 0.97 * u
        env = np.sin(math.pi * uu) ** 0.7                       # nothing at its two ends
        w = width * (0.25 + 0.75 * env) * (1 + 0.18 * np.sin(uu * waves * 2 * math.pi))
        r = R[ui] * 0.7 + v * (R[ui] * 0.3 + w)
        ripple = 0.01 * np.sin(uu * waves * 2 * math.pi + v * 2.5) * v
        return C[ui] + D[ui] * r[..., None] + Nn[ui] * ripple[..., None]
    return at


def fan(root, d, up, length, half, notch=0.3):
    """A fan of a fin from root along d, opening to half width, its edge scalloped."""
    pts = [(0.0, 0.0)]
    for a in np.linspace(-1, 1, 41):
        rr = length * (1 - notch * 0.22 * math.sin(a * 2.5 * math.pi) ** 2 - 0.15 * a * a)
        pts.append((rr, a * half * (0.4 + 0.6 * rr / length)))
    d = unit(*d); up = np.array(up, float); up = up - d * (up @ d)
    return slab(pts, root, d, up, 0.014)


def own(k):
    line = dr.Line(g.LINE, g.RADS)
    # the back's ribbon: lilac, edged in sky blue, from behind the head nearly to the tail's end
    k.add("ribbonedge", outward(sheet(ribbon_fin(line, 1.2, 8.3, 1, 0.085, 4.5), 48, 8, 0.008)), SKY, "body",
          fuse=False, surface="skin")
    k.add("ribbon", outward(sheet(ribbon_fin(line, 1.25, 8.2, 1, 0.064, 4.5), 48, 8, 0.012)), LILAC, "body",
          fuse=False, surface="skin")
    # the belly's: shorter, sky blue edged in its deeper blue
    k.add("bellyedge", outward(sheet(ribbon_fin(line, 2.0, 6.6, -1, 0.06, 3.0), 40, 8, 0.008)), SKY_DEEP, "body",
          fuse=False, surface="skin")
    k.add("bellyribbon", outward(sheet(ribbon_fin(line, 2.05, 6.5, -1, 0.044, 3.0), 40, 8, 0.012)), SKY, "body",
          fuse=False, surface="skin")
    # the cheek frills: a lilac fan behind each eye, opening outward, back and up, its face toward the cameras
    for s in (1, -1):
        root = g.HC + np.array([s * 0.055, 0.03, 0.01])
        d = (s * 0.8, 0.55, 0.3)
        k.add("frill" + ("R" if s > 0 else "L"), fan(root, d, (s * -0.2, 0.3, 1.0), 0.11, 0.065), LILAC, "head",
              fuse=False, surface="skin")
        k.add("frillrim" + ("R" if s > 0 else "L"), fan(root + unit(*d) * -0.004, d, (s * -0.2, 0.3, 1.0), 0.122, 0.075),
              LILAC_DEEP, "head", fuse=False, surface="skin")
    # the tail's fan, doubled: two splayed in a V, sky blue with a lilac heart
    p, t, rad = line.at(0.0)
    for j, (a, col, ln) in enumerate(((40, SKY, 0.14), (-20, SKY, 0.13))):
        ra = math.radians(a)
        d = unit(0.45 + 0.4 * math.sin(ra), 0.55, 0.8 * math.cos(ra))
        root = p + np.array([0, 0.0, -0.01])
        up = unit(0.82, -0.57, 0) if j == 0 else unit(-0.82, 0.57, 0)
        k.add(f"tailfan{j}", fan(root, d, np.cross(d, up), ln, 0.085, 0.5), col, "tail", fuse=False, surface="skin")
        k.add(f"tailfanin{j}", outward(ell(root + d * 0.028, (0.014, 0.014, 0.024))), LILAC_DEEP, "tail", fuse=False,
              surface="skin")

    plain = type(k).export

    def export(out):
        import bpy
        from mathutils import Vector
        for o in bpy.data.objects:
            if o.type == "MESH":
                m, mi = o.matrix_world, o.matrix_world.inverted()
                for v in o.data.vertices:
                    w = m @ v.co
                    v.co = mi @ Vector((w.x * SCALE[0], w.y * SCALE[1], w.z * SCALE[2]))
        return plain(k, out)
    k.export = export


if __name__ == "__main__":
    src, out = args()
    variant("gorebyss", "gorebyss", src, out, recolor=RECOLOR, skip=("disc",), own=own)
