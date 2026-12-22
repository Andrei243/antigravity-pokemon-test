# Privigale's Tale Form (plan 46 · CP12a, the nightingale singing at the Ielele's night dance): Privigale's own
# sculpt (privigale.py, untouched, run through variant()) by moonlight:
#   blender --background --factory-startup --python sculpts/privigaletale.py -- <the export's Privigale-Tale.glb> <out.glb>
#
# The brief (CP12a): violet, with glowing moonlight feathers. So: the base in another palette (privigale's own pal), its
# russet gone violet and plum, its dark bars a night indigo, its silver a pale moonlight; the silver plumes of the train
# give light, and so do the ones of its own: a crown of five moonlit feathers rising behind the crest, and a slim crescent
# of the moon that hangs over its nape. The face and the eyes are the base's. The form's export is the base's skeleton set
# 0.118 higher (the game's sculpt of the form hovers), so the whole body is raised with it (lift).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, tube, outward

t = sibling("taleform")
pv = sibling("privigale")
av, m = pv.av, pv.m

MOON, MOONDK = "#D9D2FF", "#9A8BE0"
NIGHT = dict(brown="#6B4F92", brownlt="#8A6CB4", browndk="#4C3870", cream="#EFE6FA", creamdk="#B79CCB", blush="#D9A9DC", rufflt="#F4F0FF", ruff="#C3B9EC", ruffdk="#9285CC", dot="#FFFFFF",
             rus="#7A44A8", ruslt="#9C64C6", rusdk="#532C7C", dark="#271C48", silver=MOON, silverdk=MOONDK, silverlt="#F3F0FF", spot="#6C5794", leg="#43375E", claw="#2C2342", beak="#41345C", beaklt="#63548A", mouth="#7A2C64", tongue="#D07AB0", glow="#CFC6FF")


def own(k):
    t.lift(k, 0.118)
    d = av.Dress(k, 0.0); H = m.Head(*pv.HEAD)
    L = av.look([(0, MOONDK), (0.3, MOON), (1, "#F3F0FF")], heart=[(0, MOONDK), (1, MOONDK)], shade=0.12)
    for i, (x, y, z, h) in enumerate(((0.0, 0.1, 0.2, 0.0125), (0.05, 0.12, 0.17, 0.0115), (-0.05, 0.12, 0.17, 0.0115), (0.088, 0.14, 0.12, 0.0105), (-0.088, 0.14, 0.12, 0.0105))):
        av.plume(d, f"tmoonfeather{i}", "head", [H.at(x * 0.15, 0.03, 0.05), H.at(x * 0.5, 0.075, z * 0.62), H.at(x, y, z)], h * H.s, L, H.way(1, -0.3, 0.2), pv.TRAIN, 0.01, n=8, glow=NIGHT["glow"])
    A = np.radians(np.linspace(38, 322, 17)); w = 0.0155 * np.sin(np.linspace(0, math.pi, 17)) ** 0.8 + 0.0012                  # the crescent, its horns up and back
    X, Z = np.array([0.853, 0.522, 0]), np.array([0, 0, 1.0]); c = np.array([0.05, 0.13, 0.86]); q = math.radians(-60)
    P = [c + 0.062 * (X * math.cos(a + q) + Z * math.sin(a + q)) - 0.016 * math.sin((a - A[0]) / (A[-1] - A[0]) * math.pi) * (X * math.cos(q + math.pi) + Z * math.sin(q + math.pi)) for a in A]
    k.add("tcrescent", outward(tube(P, list(w), seg=10, per=2)), "#F3F0FF", "head", fuse=False, glow="#E6E0FF", surface="shell")


if __name__ == "__main__":
    src, out = args()
    variant("privigale", "privigale", src, out, own=own, pal=NIGHT)
