# The female Krakannon: the male's script (krakannon.py, untouched) with a smaller head: the head, its crust, brows, gills
# and frill, the barrel and its bands, the eyes and the smoke, all SMALL of his about a place in the neck, which narrows
# under them; the skirt and the eight arms are his. (His script's frill= is left at 1: the frill goes with the head.)
# His parts are laid by his own functions and drawn in afterwards, each paint of his asked at the place it was written
# for. Nothing else differs.
#   blender --background --factory-startup --python sculpts/krakannonf.py -- <the export's Krakannon+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import smoothstep, unit, sibling, args

kr = sibling("krakannon")
SMALL = 0.8                                  # her head, of his
C = np.array([0.0, -0.01, 0.43])             # the place it is drawn in to
Kit = kr.Kit


def small(P):
    return C + (np.asarray(P, float) - C) * SMALL


def neck(P):
    """The neck is his at its foot and SMALL where it meets the head."""
    P = np.asarray(P, float)
    return C + (P - C) * (1 - (1 - SMALL) * smoothstep(0.34, 0.5, P[:, 2]))[:, None]


def his(P):
    """Where a point of her head or neck was on him."""
    Q = P.copy()
    for _ in range(12):
        Q = C + (P - C) / (1 - (1 - SMALL) * smoothstep(0.34, 0.5, Q[:, 2]))[:, None]
    return Q


class Small(Kit):
    def build(self, *a, **kw):
        nm = kw.get("name")
        if nm is None:
            for p in self.parts:
                if p["name"] == "neck":
                    p["V"] = neck(p["V"])
                elif p["name"] != "skirt" and p["bone"] == "body":
                    p["V"] = small(p["V"])
            self.paints = [(m if on == ["skirt"] else (lambda P, m=m: m(his(P))), c, on) for m, c, on in self.paints]
        elif nm == "smoke":
            for p in self.parts:
                p["V"] = small(p["V"])
        return Kit.build(self, *a, **kw)


def add_eyes(k):
    # his eyes (krakannon.py's add_eyes), at their place on her head
    n = unit(0.56, -0.82, 0.08); p = small((0.087, -0.142, 0.612))
    E = [(kr.steady(k, p * (s, 1, 1), n * (s, 1, 1), reach=0.0028), n * (s, 1, 1)) for s in (1, -1)]
    k.eye_states(lambda st: kr.lay_eyes(k, st, E, (0.042 * SMALL, 0.031 * SMALL), kr.EYE, kr.eye, kr.RED, kr.INK, rimwide=1.3, rings=24, segs=72))


if __name__ == "__main__":
    kr.Kit, kr.add_eyes = Small, add_eyes
    kr.krakannon(*args())
