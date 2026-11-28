# Licuron sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/licuron.py -- <the export's Licuron.glb> <out.glb>
#
# Carpathia No. 10168, Licurici grown into a lantern firefly (brief CP-dex-3b, "168. Licuron"), built by licurici.py's
# firefly() with a frame of its own: the same head, glossy eyes, feathery antennae, pale wings and thin dark legs.
# From its picture: the shield is orange now, with large dark-brown patches on its top, and runs down under the head as
# an orange collar; the thorax is stouter; the abdomen ends in a great egg of a lantern glowing yellow-white, caged by
# dark-brown ribs that run from a ring at its front to a dark cap at its tip. The blue sparks the picture draws on the
# wings' edges are a drawn effect and are left out. The game has no sculptor for it: the generated insect's skeleton,
# Licurici's own.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import ell, tube, srgb, inside, smoothstep, args, sibling, outward, ring_band
from mathutils import Euler

lc = sibling("licurici")

ORANGE, PATCH = "#EE7A1E", "#3E2C22"
LANTERN = ((0.0, 0.27, 0.345), (0.132, 0.162, 0.126), -16)      # centre, radii, its tilt (degrees about x)

LICURON = dict(lc.LICURICI)
LICURON.update(
    scale=1.27,
    drop=0.066,
    head=((0.0, -0.21, 0.462), (0.083, 0.078, 0.078)),
    shield=((0.0, -0.14, 0.505), (0.142, 0.104, 0.114)),
    thorax=((0.0, -0.05, 0.44), (0.082, 0.095, 0.075)),
    abdomen=[((0.0, 0.05, 0.42), (0.072, 0.07, 0.066)), ((0.0, 0.1, 0.405), (0.068, 0.05, 0.062))],
    colours=dict(lc.LICURICI["colours"], lantern="#FFF0A6", lglow="#FFE88A", rib="#3A2A21"),
    antenna=dict(length=0.16, width=0.034),
    wings=dict(fore=(0.3, 0.088), hind=(0.24, 0.072), lift=(30, 20), sweep=(58, 72)),
)


def lantern(k, F, X, R):
    """A great egg of light caged by six dark ribs from a ring at its front to a cap at its tip."""
    C = F["colours"]
    c, r, tilt = LANTERN
    c, r = X(c), R(r)
    m = np.array(Euler((math.radians(tilt), 0, 0)).to_matrix())
    k.add("lantern", ell(c, r, rot=(tilt, 0, 0), sub=5), C["lantern"], "body", fuse=False, glow=C["lglow"],
          surface="skin")
    ribs = []
    for j in range(6):
        a = 2 * math.pi * j / 6 + math.pi / 6
        pts = []
        for t in np.linspace(-0.82, 0.9, 10):
            w = math.sqrt(max(0.0, 1 - t * t))
            q = np.array([r[0] * math.cos(a) * w, r[1] * t, r[2] * math.sin(a) * w]) * 1.03
            pts.append(c + m @ q)
        ribs.append(tube(pts, [0.0115 * F["scale"]] * len(pts), seg=10, per=4))
    V, Fc, off = [], [], 0
    for v, f in ribs:
        V.append(v); Fc.extend([[i + off for i in q] for q in f]); off += len(v)
    k.add("ribs", outward((np.vstack(V), Fc)), C["rib"], "body", fuse=False)
    # the ring where the lantern meets the abdomen, and the dark cap at its tip
    ax = m @ np.array([0, 1.0, 0])
    k.add("ringfront", ring_band(c - ax * r[1] * 0.8, ax, r[0] * 0.62 + 0.004, 0.03 * F["scale"], thick=0.014),
          C["rib"], "body", fuse=False)
    k.add("cap", ell(c + ax * r[1] * 0.93, R((0.03, 0.02, 0.03)), rot=(tilt, 0, 0)), C["rib"], "body", fuse=False)


def shield_paint(k, F, sc, sr):
    """The shield orange with its dark patches on top; its inner face round the head dark; the collar under it."""
    m = np.array(Euler((math.radians(-12), 0, 0)).to_matrix())
    def local(P):
        return ((P - sc) @ m) / sr
    def patches(P):
        q = local(P)
        d = np.minimum(np.sqrt(((np.abs(q[:, 0]) - 0.44) / 0.4) ** 2 + ((q[:, 1] - 0.12) / 0.52) ** 2),
                       np.sqrt((q[:, 0] / 0.2) ** 2 + ((q[:, 1] + 0.42) / 0.24) ** 2))
        return inside(d - 1, 0.08) * inside(0.25 - q[:, 2], 0.05)
    def inner(P):
        q = local(P)
        return inside(q[:, 1] + 0.7, 0.04) * (q[:, 2] > -0.55)
    k.paint(lambda P: np.ones(len(P)), ORANGE, on=["shield", "collar"])
    k.paint(patches, PATCH, on=["shield"])
    k.paint(inner, PATCH, on=["shield"])


def extras(k, F, X, R):
    # the orange collar under the head, where the shield runs round below it
    k.add("collar", ell(X((0.0, -0.15, 0.415)), R((0.105, 0.07, 0.05))), ORANGE, "head")


if __name__ == "__main__":
    lc.firefly(*args(), LICURON, lantern=lantern, shield_paint=shield_paint, extras=extras)
