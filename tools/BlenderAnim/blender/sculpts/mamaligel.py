# Mamaligel sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mamaligel.py -- <the export's Mamaligel.glb> <out.glb>
#
# Carpathia's polenta (No. 10211, Ground), from its picture (docs/art/reference/gemini/carpathia/10211-Mamaligel.jpg)
# and its brief (CP-dex-4b-towns-more.md, "211. Mamaligel: a polenta block"): a round block of golden cornmeal turned
# out of its pot, its top half a smooth tall dome and its bottom half a slightly squarer, bulging drum, the two parted
# by the groove the string cut it along (the top half standing a little proud over it); a pat of butter on its crown,
# its melt spreading over the dome and running down in a few thick drips, the longest on +X; a tiny happy face low on
# the dome: two dark dot eyes with catch-lights, a small open smile with a pink tongue, pink cheeks; two little round
# feet under it. Paler gold toward its top, deeper toward its feet and in the groove.
#
# Skeleton: root, body (0, 0, 0.2), legL/legR (-+0.07, 0, 0.07). The block and butter on body, a foot on each leg.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, boxy, eye_look, outward, args

# The palette, sampled from the picture
GOLD, GOLD_LT, GOLD_DK, GROOVE = "#EBB956", "#F6CF6A", "#D69A45", "#B97B34"
BUTTER, BUTTER_LT = "#F8DF6E", "#FCEC9C"
INK, BLUSH, MOUTH, TONGUE = "#3A1B0C", "#F2A08A", "#5A2312", "#EE8C86"
WHITE = np.array([1.0, 1.0, 1.0])

TOP_C, TOP_R = np.array([0.0, 0.0, 0.205]), np.array([0.17, 0.152, 0.165])     # the dome: its top at 0.37
LOW_C, LOW_R = np.array([0.0, 0.0, 0.128]), np.array([0.176, 0.157, 0.098])    # the drum under it
SEAM_Z = 0.172
EYE_X, EYE_Z, EYE_HALF = 0.05, 0.25, (0.019, 0.022)


def dome(V):
    """The top half: a sphere whose lower part is drawn in and down into the drum, a little fuller at the shoulders."""
    V = V.copy()
    low = V[:, 2] < 0
    V[low, 0] *= 1 - 0.06 * (-V[low, 2]); V[low, 1] *= 1 - 0.06 * (-V[low, 2])
    V[:, 2] = np.where(low, V[:, 2] * 0.35, V[:, 2])
    return V


def drum(V):
    V = boxy(2.6)(V)
    V = V.copy()
    V[:, 2] = np.where(V[:, 2] > 0, V[:, 2] * 0.85, V[:, 2])
    return V


def front_point(z, x=0.0):
    """A point on the dome's front at height z and x across it, with its normal."""
    r = TOP_R
    t = (z - TOP_C[2]) / r[2]
    q = 1 - t * t - (x / r[0]) ** 2
    y = -r[1] * math.sqrt(max(q, 0.0))
    p = np.array([x, y, z])
    n = (p - TOP_C) / (r * r)
    return p, n / np.linalg.norm(n)


def on_dome(t, z, out=0.0):
    """A point on the dome at angle t (radians from the front toward +X) and height z, out past its surface."""
    q = max(1 - ((z - TOP_C[2]) / TOP_R[2]) ** 2, 0.0)
    r = math.sqrt(q)
    return np.array([math.sin(t) * (TOP_R[0] * r + out), -math.cos(t) * (TOP_R[1] * r + out), z])


def eye_open():
    ink = srgb(INK)
    def look(u, v):
        c = np.tile(ink, (len(u), 1))
        c[(u - 0.28) ** 2 + (v - 0.3) ** 2 < 0.3 ** 2] = WHITE
        c[(u + 0.3) ** 2 + (v + 0.42) ** 2 < 0.13 ** 2] = WHITE * 0.9
        return c
    return look


def mamaligel(src, dest):
    k = Kit(src, coat="shell")
    k.add("top", ell(TOP_C, TOP_R, deform=dome, sub=5), GOLD, "body")
    k.add("low", ell(LOW_C, LOW_R, deform=drum, sub=5), GOLD, "body")
    # the groove the string cut: a set-back band, so the dome stands a little proud over the drum
    k.add("foot", ell((0.07, -0.012, 0.042), (0.048, 0.054, 0.04)), GOLD_DK, "leg{s}", mirror=True)

    # the butter's melt over the dome, as fused lobes: a puddle and drips running down, the longest on +X
    k.add("melt", ell((0.008, -0.006, 0.35), (0.1, 0.088, 0.03), rot=(0, 0, 20)), BUTTER, "body")
    for i, (a, ln, w) in enumerate([(55, 0.078, 0.027), (-30, 0.036, 0.024), (150, 0.052, 0.025),
                                    (245, 0.04, 0.024), (95, 0.03, 0.022)]):
        t = math.radians(a)
        pts = [on_dome(t, z, 0.35 * w) for z in np.linspace(0.338, 0.338 - ln, 5)]
        rad = [w * 0.9, w * 0.8, w * 0.75, w * 0.8, w * 0.95]           # thickest where it gathers at its end
        k.add(f"drip{i}", tube(pts, rad), BUTTER, "body")
    # the pat itself, loose so that its edges stay
    k.add("pat", outward(ell((0.0, 0.0, 0.385), (0.058, 0.046, 0.032), rot=(0, 0, 14), deform=boxy(5), sub=4)),
          BUTTER_LT, "body", fuse=False, surface="skin")

    # colour: paler toward the top, deeper low down, the groove dark; drips kept butter
    k.paint(lambda P: smoothstep(0.24, 0.34, P[:, 2]) * 0.8, GOLD_LT, on=["top"])
    k.paint(lambda P: smoothstep(0.12, 0.03, P[:, 2]) * 0.7, GOLD_DK, on=["low", "top"])
    k.paint(lambda P: inside(np.abs(P[:, 2] - SEAM_Z) - 0.0042, 0.0025) * inside(0.1 - P[:, 2] + 0.0 * P[:, 0]),
            GROOVE, on=["top", "low"])

    # the face: a small open smile with a tongue, pink cheeks (in every eye state)
    p, n = front_point(0.222)
    m_ink, m_tg, gold = srgb(MOUTH), srgb(TONGUE), srgb(GOLD)
    def mouth(u, v):
        c = np.tile(gold, (len(u), 1))
        inside_ = (v < 0.45) & ((u / 1.0) ** 2 + ((v - 0.45) / 1.35) ** 2 < 1)
        c[inside_] = m_ink
        c[inside_ & ((u / 0.62) ** 2 + ((v + 0.62) / 0.5) ** 2 < 1)] = m_tg
        return c
    k.decal(p, n, (0.019, 0.016), mouth, eps=0.0022, rings=16, segs=56)
    for s in (1, -1):
        p, n = front_point(0.232, s * 0.092)
        k.decal(p, n, (0.022, 0.014), BLUSH, eps=0.002, rings=8, segs=40)

    k.build(voxel=0.0042, smooth=4, band=0.006, wband=0.05)
    board(k)

    look = eye_open()
    lid = srgb(GOLD)
    def lay(state):
        for s in (1, -1):
            p, n = front_point(EYE_Z, s * EYE_X)
            f = eye_look(state, look, lid, srgb(INK), line=0.18)
            if s < 0:
                f = (lambda g: (lambda u, v: g(-u, v)))(f)
            k.decal(p, n, EYE_HALF, f, eps=0.0022, rings=20, segs=56)
    k.eye_states(lay)
    k.export(dest)


def board(k):
    V = np.array([v.co[:] for v in k.ob.data.vertices])
    a = math.radians(31.5)
    proj = V[:, 0] * math.cos(a) + V[:, 1] * math.sin(a)
    h, w, l = V[:, 2].max(), np.ptp(V[:, 0]), np.ptp(V[:, 1])
    sq = 1.3 * max(h, 0.85 * max(w, l))
    print("KIT: board: shows %.3f in a square of %.3f (%.2f); four corners %.3f (%.2f)"
          % (np.ptp(proj), sq, np.ptp(proj) / sq, 0.853 * w + 0.522 * l, (0.853 * w + 0.522 * l) / sq))


if __name__ == "__main__":
    mamaligel(*args())
