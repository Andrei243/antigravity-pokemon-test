# The female Rhydon: the male's script (rhydon.py, untouched) through the kit's variant(), with a smaller horn: the
# same tan drill ringed by its dark slanting grooves, from the same root on the snout and pointing the same way,
# about three quarters as long and a little thinner (as rhyhornf.py does for Rhyhorn). Nothing else differs.
# His drill() and band() are written in his script against its own kit, so they are restated here as he wrote them.
#   blender --background --factory-startup --python sculpts/rhydonf.py -- <the export's Rhydon+f.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, tube, unit, args

DRILL, GROOVE = "#CDBFA6", "#5E5446"
BASE, TIP, R0 = np.array([0, -0.29, 0.72]), np.array([0, -0.46, 0.83]), 0.056     # his drill's call
LONG, THIN = 0.76, 0.9         # her horn's length and thickness, of his


def band(c, a, r, half, wall, seg=32):
    """His band (rhydon.py): a thin open ring about c, its axis a, its faces wound outward."""
    a = unit(*a)
    e1 = unit(*np.cross(a, (0, 0, 1.0) if abs(a[2]) < 0.9 else (1.0, 0, 0)))
    e2 = np.cross(a, e1)
    ang = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    rad = np.cos(ang)[:, None] * e1 + np.sin(ang)[:, None] * e2
    rings = [c - a * half + rad * r, c + a * half + rad * r, c + a * half + rad * (r - wall), c - a * half + rad * (r - wall)]
    V = np.vstack(rings)
    F = []
    for i in range(4):
        j = (i + 1) % 4
        for s in range(seg):
            t = (s + 1) % seg
            F.append([i * seg + s, i * seg + t, j * seg + t, j * seg + s])
    p = V[F[0]]
    nrm = np.cross(p[1] - p[0], p[2] - p[0])
    if nrm @ (p.mean(0) - c - a * (a @ (p.mean(0) - c))) < 0:
        F = [f[::-1] for f in F]
    return V, F


def horn(k):
    # his drill(), on her shorter, thinner horn
    base, r0 = BASE, R0 * THIN
    tip = BASE + (TIP - BASE) * LONG
    ax = tip - base; L = np.linalg.norm(ax); a = ax / L
    k.add("horn", tube([base - a * L * 0.12, base + a * L * 0.45, tip], [r0, r0 * 0.6, 0.004], seg=24, per=8), DRILL,
          "head", fuse=False, surface="shell")
    side = unit(*np.cross(a, (1.0, 0, 0)))
    for g in range(4):
        t = 0.08 + 0.7 * g / 4
        r = np.interp(t, [-0.12, 0.45, 1.0], [r0, r0 * 0.6, 0.004]) + 0.002
        c = base + a * L * t
        tilt = unit(*(a + side * 0.45))
        k.add(f"groove{g}", band(c, tilt, r, 0.0035, 0.004), GROOVE, "head", fuse=False, surface="shell")


variant("rhydon", None, *args(), skip=("horn", "groove*"), own=horn)
