# Calyrex, Ice Rider: Glastrier as glastrier.py sculpts it, carrying Calyrex as calyrex.py sculpts it, drawn down to
# its size on the steed's back and holding a blue rein; seat() is the Shadow Rider's too.
#   blender --background --factory-startup --python sculpts/calyrexice.py -- <the export's Calyrex-Ice.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import ell, tube, outward, srgb, args, sibling

LOOSE = ("nose", "leg")


class Seated(Exception):
    pass


class Seat:
    """Stands where a Bird stands for calyrex.py: every piece it is handed goes to the steed's own, smaller and moved."""
    def __init__(s, b, move, back, bone): s.b, s.move, s.back, s.bone = b, move, back, bone

    def add(s, n, shape, colour, bone, **kw):
        if n.startswith("leg"): return
        s.b.add("rider" + n, (s.move(np.array(shape[0])), shape[1]), colour, s.bone, **kw)

    def paint(s, f, colour, on=None): s.b.paint(lambda P: f(s.back(P)), colour, on=["rider" + n for n in on])

    def build(s, **kw): raise Seated()


def seat(k, b, spot, size, bone="body"):
    """Calyrex on the steed's back: its seat at spot, its size a share of its own; gives back the way its points go."""
    c = sibling("calyrex"); o = np.array(c.at(280, 372, 0.0)); spot = np.array(spot); move = lambda P: (np.array(P) - o) * size + spot; back = lambda P: (P - spot) / size + o; kit, bird, old = c.Kit, c.g, k.bird
    c.Kit, c.g = (lambda *a, **kw: k), type("G", (), {"Bird": staticmethod(lambda k_: Seat(b, move, back, bone))})
    try: c.calyrex(None, None)
    except Seated: pass
    finally: c.Kit, c.g, k.bird = kit, bird, old
    q = c.Q * size
    for i, (x, y, z, d) in enumerate(((272, 281, 0.0, c.N * 0.97 + c.E * 0.05), (249, 283, 0.0, c.N * 0.45 - c.E * 0.9))):         # its eyes, small enough to be pieces of their own
        d = d / np.linalg.norm(d); m = move(c.at(280, 284, 0.0)) + d * 30.5 * q; b.add(f"ridereye{i}", outward(ell(m, (10 * q, 10 * q, 8 * q), sub=3)), "#FAFAF6", bone, fuse=False); b.add(f"riderpupil{i}", outward(ell(m + d * 5 * q, (6.5 * q, 6.5 * q, 6 * q), sub=3)), "#2C50A8", bone, fuse=False)
    return move


def reins(b, T, L, bone="head", col="#1E3CB0", r=4.5):
    for s in (1, -1): b.add(f"rein{s}", outward(T([(x, y, d * s) for x, y, d in L], [r] * len(L), 12)), col, bone, fuse=False, surface="leather")


def ice(k, b, T, J):
    g = sibling("glastrier"); seat(k, b, g.at(300, 236, 0.0), 0.50)
    for s in (1, -1): J(f"riderleg{s}", T([(302, 246, 0.05 * s), (298, 272, 0.112 * s), (290, 312, 0.128 * s), (286, 330, 0.128 * s)], [8, 8, 7, 5], 18), "body", "#FAF8F4", "fur")
    reins(b, T, [(150, 226, 0.052), (190, 246, 0.092), (236, 250, 0.112), (276, 232, 0.070), (290, 224, 0.02)])


if __name__ == "__main__":
    sibling("glastrier").glastrier(*args(), own=ice)
