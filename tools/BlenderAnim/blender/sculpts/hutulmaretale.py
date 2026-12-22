# Hutulmare's Tale Form (plan 46 · CP12a, the hero's steed fed on embers): Hutulmare's own sculpt (hutulmare.py, run
# through variant()) as the steed of the tale:
#   blender --background --factory-startup --python sculpts/hutulmaretale.py -- <the export's Hutulmare-Tale.glb> <out.glb>
#
# The brief (CP12a, CP12b): a mane and tail of gold fire, a crest of flame plumes down the neck and one over the brow,
# golden hooves, a white star on the brow, the caparison gone to gold. So: every lock of the mane and the tail burns gold
# from an ember root to a white-gold end, and glows; the forelock is left off, so that the brow shows its white star, with
# a plume of flame standing over it; tongues of flame stand up all along the crest of the neck and off the tail; the hooves
# are gilt and feathered in flame's own colour, and the red of the caparison, the collar and the crupper is a pale gold
# cloth. The face, the eyes and the load are the base's. The form's export has the species' skeleton unchanged.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, unit, srgb, smoothstep

t = sibling("taleform")
nz = sibling("nazdravan")
hl = sibling("hutulet")
hm = sibling("hutulmare")
Turn, Frame, S = hl.Turn, hl.Frame, hm.Mare

FIRE, EMBER, WHITEHOT, GLOW, STAR = "#F0A92A", "#D9661C", "#FFE48C", "#F0A030", "#FAF6EC"
TONE = {hl.MANE: "#E79A26", hl.MANEL: "#FFDF80", hl.MANED: "#DE7420", "#4C3E3B": "#DDB044", "#2C2422": "#A87A24", hl.RED: "#C9962E"}
SKIP = ("forelock*",)      # the forelock, so that the brow's star shows


def own(k):
    T = Turn(S.YAW); F = Frame(k, T(*S.HEAD), S.SIZE, yaw=S.HYAW + S.YAW, pitch=S.HPITCH)
    for p in k.parts:                                        # the hair burns: ember at its roots, white-gold where light ran
        if p["name"].startswith(("mane", "tail")) and p.get("tint") is not None:
            p["glow"] = GLOW
    for p in k.parts:                                        # and the feathers over the hooves take its colour
        if p["name"].startswith("feather"):
            p["color"] = srgb("#B8731F" if p["name"].startswith("feather2") else "#8A4E20")
    k.add("tstar", t.star(F.at((0, -1.04, 0.0)), F.way((0, -1, 0.62)), 0.04, points=4, depth=0.36, thick=0.009), STAR, "head", fuse=False, surface="skin")
    fl = nz.Flames()
    def flame(p, d, L, w, bone, colour=FIRE, flick=0.15):
        fl.flame(p, d, L, w, bone, side=tuple(T.way(0.55, 1, 0)), flick=flick, color=colour, glow=GLOW)
    flame(F.at((0, -0.5, 0.72)), T.way(0.05, 0.1, 1), 0.21, 0.044, "head"); flame(F.at((0.24, -0.4, 0.72)), T.way(0.35, 0.05, 1), 0.13, 0.03, "head", EMBER, 0.2); flame(F.at((-0.24, -0.4, 0.72)), T.way(-0.35, 0.05, 1), 0.13, 0.03, "head", EMBER, -0.2)
    for i, (y, z, L) in enumerate(((-0.35, 0.93, 0.19), (-0.3, 0.9, 0.2), (-0.255, 0.86, 0.19), (-0.21, 0.81, 0.17), (-0.17, 0.755, 0.13))):       # up the crest of the neck, leaning back
        s = 1 if i % 2 else -1; flame(T(0.012 * s, y, z - 0.02), T.way(0.18 * s, 0.75, 0.75), L, 0.042, "head" if i < 2 else "body", (FIRE, EMBER)[i % 2], 0.22 * s)
    for i, (x, y, z, dx, L) in enumerate(((0.0, 0.47, 0.6, 0.0, 0.13), (0.03, 0.53, 0.45, 0.3, 0.14), (-0.02, 0.53, 0.3, -0.2, 0.12))):                 # and off the tail
        flame(T(x, y, z), T.way(dx, 0.75, 0.35), L, 0.036, "tail", (FIRE, EMBER)[i % 2], 0.2)
    fl.add_to(k, "tfire")


if __name__ == "__main__":
    src, out = args()
    variant("hutulmare", "hutulmare", src, out, skip=SKIP, own=own, tone=TONE, coarse=1.16)
