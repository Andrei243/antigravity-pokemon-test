# Inteleon's Gigantamax form sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/inteleongmax.py -- <the export's Inteleon-Gmax.glb> <out.glb>
#
# The form's skeleton is Inteleon's own scaled by 0.32 and lifted 0.84 (the game's sculptor: head 0.72 -> 1.07, legs
# 0.5 -> 1.0, tail 0.47 -> 0.99, to the digit), so the rider is inteleon.py's model built by its own function through
# cinderacegmax.py's riding kit (sibling): the same face, hood, crest, suit, coat-tails, arms and legs, at the bones'
# own size. Its long tail is left out: in the pictures the tail IS the tower, and a short stub of it runs down into the
# disc it stands on.
#
# From the two pictures, largest mass first (shares of the height; the picture's, then this build's):
#   1. the tower of water it stands on, its tail: a long light blue shaft (0.93 of the height; 0.73), 0.06 of the
#      height across (0.07), darker blue-violet over its upper third;
#   2. the coil of tail it rises from on the ground, a loop 0.46 of the height across (0.45), its end curling out;
#   3. the dark blue fin winding up round the shaft three times, broad and wavy, lobed where it bulges out;
#   4. the dark whirl of a disc at its top (0.24 across; 0.25), terraced in rings;
#   5. the rider on top (the picture lies it prone, sniping; the skeleton stands it, and it stands);
#   6. three wisps of red cloud circling the shaft just under the disc (the kit's, on the body bone, as the game's
#      sculptor hangs its clouds).
# A tall form: it fills its cell by its height (1.15 tall against 0.5 wide). The fin and the coil read from both
# cameras alike. The water is not made to glow: the pictures shade it as a body, and only fire and light glow.
# Left out: the splashes and drops in the air.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import tube, lathe, torus, ribbon, max_clouds, MAX_RED, unit, args, sibling

c = sibling("cinderacegmax")
S, LIFT = 0.32, 0.84
WATER, DEEP, FIN, DISC, DISC_L = "#7CC8E4", "#33428F", "#2E46A8", "#323F8A", "#5566B8"
TOP = 0.836                                      # the disc's top, under the rider's soles (0.846)


def tower(k):
    k.add("shaft", tube([(0, 0.005, 0.05), (0, 0.004, 0.3), (0, 0.002, 0.58), (0, 0, 0.8)],
                        [0.043, 0.041, 0.039, 0.036]), WATER, "body", fuse=False, surface="skin")
    k.add("shafttop", tube([(0, 0.002, 0.56), (0, 0.001, 0.68), (0, 0, 0.8)], [0.0415, 0.0405, 0.0385]), DEEP, "body",
          fuse=False, surface="skin")
    # the coil on the ground, out from the shaft's foot round once and a half, its end curling out
    th = np.radians(np.linspace(250, 250 - 520, 30))
    rr = np.linspace(0.05, 0.29, 30) * (1 + 0.04 * np.sin(np.linspace(0, 6, 30)))
    pts = [(math.cos(a) * q, math.sin(a) * q * 0.92 + 0.01, 0.031) for i, (a, q) in
           enumerate(zip(th, rr))]
    end = np.array(pts[-1]); d = unit(*(end - np.array(pts[-3])))
    pts += [tuple(end + d * 0.05 + (0.0, 0.0, 0.01)), tuple(end + d * 0.085 + (0.02, 0.0, 0.03))]
    k.add("coil", tube(pts, list(np.linspace(0.03, 0.019, len(pts))), seg=18, per=4), WATER, "body", fuse=False,
          surface="skin")
    # the fin: a broad wavy strip winding up round the shaft three times, lobed where it bulges, its face tilted out
    n = 70
    t = np.linspace(0, 1, n)
    ang = 2 * math.pi * 3.1 * t + 0.6
    lobes = 0.055 + 0.028 * np.abs(np.sin(2 * math.pi * 7.3 * t + 0.4)) + 0.01 * np.sin(2 * math.pi * 2.1 * t)
    rad = 0.04 + lobes * 0.45
    pts = np.stack([np.cos(ang) * rad, np.sin(ang) * rad, 0.07 + 0.72 * t], axis=1)
    k.add("fin", ribbon(pts, lobes, thick=0.03, face=(0, 0, 1), twist=-35, per=2), FIN, "body", fuse=False,
          surface="skin")


def disc(k):
    k.add("disc", lathe((0, 0, TOP - 0.04), (0, 0, 1),
                        [(0.0, -0.06), (0.04, -0.05), (0.09, -0.012), (0.128, 0.018), (0.138, 0.034), (0.128, 0.044),
                         (0.1, 0.038), (0.0, 0.04)], seg=56), DISC, "body", fuse=False, surface="skin")
    for i, (rr, h) in enumerate(((0.112, 0.041), (0.068, 0.042))):
        k.add(f"discring{i}", torus((0, 0, TOP - 0.04 + h), (0, 0, 1), rr, 0.013, seg=48), DISC_L, "body",
              fuse=False, surface="skin")
    # the rider's own tail, a short stub down into the disc behind its feet
    k.add("tailstub", tube([(0, 0.017, 0.99), (0, 0.04, 0.95), (0, 0.055, 0.88), (0, 0.05, TOP - 0.01)],
                           [0.017, 0.017, 0.018, 0.02]), "#5CC2EA", "tail", fuse=False, surface="scales")


def clouds(k):
    for i, sh in enumerate(max_clouds((0.0, 0.0, 0.68), 0.13, 0.05, n=3, arc=360, turn=30, rise=0.35)):
        k.add(f"cloud{i}", sh, MAX_RED, "body", fuse=False, glow=MAX_RED)


def own(k):
    tower(k)
    disc(k)
    clouds(k)


def inteleongmax(src, out):
    c.ride("inteleon", "inteleon", src, out, S, LIFT, own=own, skip=("tail",), coarse=1.15)


if __name__ == "__main__":
    inteleongmax(*args())
