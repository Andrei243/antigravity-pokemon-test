# Oinkologne-Female sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/oinkolognefemale.py -- <the export's .glb> <out.glb>
#
# The male (oinkologne.py) in other colours with a few parts of its own, built by the kit's variant(): the male's own
# script runs untouched on a kit that swaps its colours, leaves out its tail's tuft, its brows and its ears, and adds
# this form's. What the pictures change: the barrel is a dark chocolate brown and the head, neck and chest a warm
# reddish brown (lighter than the body, where the male's front is darker); the snout disc and the hooves salmon pink;
# a rosy eyeshadow over each heavy lid, in place of the male's dark brow; the ears smaller and standing out more, less
# flopped over the brow, with a yellow band over the crown between them; the mouth open in a smile under the snout,
# with a pink tongue; a second small yellow mark over each eye's outer corner; and the tail's end a fan of four strands
# tipped with salmon pink (the male's ends in a big tuft). The joints, as the male's: body (0, 0.02, 0.3), head (0,
# -0.16, 0.35), ears (+-0.07, -0.19, 0.44), legs (+-0.09, -0.12, 0.2), hind legs (+-0.09, 0.14, 0.2), tail (0, 0.23,
# 0.36).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import ell, tube, srgb, inside, unit, outward, args, sibling, variant

o = sibling("oinkologne")
L = o.L

BODY, FRONT, SNOUT, HOOF = "#4C3432", "#985446", "#EE8C8C", "#EC8A90"
LID, YELLOW, MOUTH, TONGUE, TIP = "#C46E78", o.YELLOW, "#4A1E26", "#E8788E", "#F08C9A"
HC, HR = o.HC, o.HR


class _Pen:
    """Takes a sculptor's parts and keeps nothing: to know where the male's tail ends."""
    def add(self, *a, **kw):
        pass


TAIL_END = L.curl_tail(_Pen(), (0.0, 0.285, 0.44), 0.04, (0.42, 0.9, 0.0), 0.0115, BODY, turns=0.85)


def own(k):
    # rosy eyeshadow where the male has a dark brow
    az, ez = 0.72, 0.47
    bp, bn = L.on_ball(HC, HR, az - 0.05, ez + 0.042)
    k.add("lid", ell(bp - bn * 0.02, (0.042, 0.026, 0.012), rot=(0, -14, -math.degrees(az))), LID, "head", mirror=True)
    # the ears: smaller, standing out and only a little flopped
    L.flop_ear(k, (0.068, -0.155, 0.566), (0.13, -0.215, 0.575), (0.18, -0.265, 0.535), (0.046, 0.05, 0.013),
               FRONT, FRONT, (0.6, 0.1, 1.0), "ear{s}", drop=0.008)
    # the yellow band over the crown between the ears
    k.paint(lambda P: inside(np.abs(P[:, 1] - (HC[1] + 0.03)) - 0.022, 0.003) * inside(HC[2] + 0.1 - P[:, 2], 0.003)
            * inside(np.abs(P[:, 0]) - 0.1, 0.003), YELLOW, on=["head"])
    # the open smile under the snout, a pink tongue in it
    jc, jr = np.array(HC) + (0, -0.02, -0.06), np.array((0.1, 0.09, 0.07))
    p, n = L.on_ball(jc, jr, 0.0, 0.384)
    cm, ct = srgb(MOUTH), srgb(TONGUE)

    def mouth(u, v):
        c = np.tile(cm, (len(u), 1))
        c[((u) / 0.62) ** 2 + ((v + 0.75) / 0.55) ** 2 < 1] = ct
        return c
    k.decal(p, n, (0.04, 0.022), mouth, eps=0.0022, rings=12, segs=48,
            outline=lambda th: 1.0 if math.sin(th) < 0 else max(0.25, 1.0 - 0.75 * math.sin(th)))
    # a second small yellow mark over each eye's outer corner
    for s in (1, -1):
        q, qn = L.on_ball(HC, HR, s * (az + 0.2), ez + 0.03)
        k.decal(q, qn, (0.014, 0.017), YELLOW, eps=0.0018, rings=8, segs=32)
    # the tail's end: a fan of four strands, salmon at their tips
    end = np.array(TAIL_END)
    for i, (a, l) in enumerate(((-0.5, 0.075), (-0.15, 0.09), (0.2, 0.088), (0.55, 0.072))):
        d = unit(0.42 * 0.5 + 0.3 * math.sin(a), 0.9 * 0.5 + 0.55 * math.sin(a), 0.75 * math.cos(a) + 0.2)
        mid = end + d * l * 0.55
        k.add(f"strand{i}", outward(tube([end - d * 0.01, mid], [0.011, 0.0105], seg=12)), BODY, "tail", fuse=False,
              surface="fur")
        k.add(f"strandtip{i}", outward(tube([mid - d * 0.006, end + d * l], [0.0108, 0.009], seg=12)), TIP, "tail",
              fuse=False, surface="fur")


def oinkologne_female(src, out):
    variant("oinkologne", "oinkologne", src, out,
            recolor={o.BODY: BODY, o.FRONT: FRONT, o.SNOUT: SNOUT, o.HOOF: HOOF},
            skip=("tuft", "brow", "ear*"), own=own)


if __name__ == "__main__":
    oinkologne_female(*args())
