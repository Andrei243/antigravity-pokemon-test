# Pikachu-Libre sculpted from nothing on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pikachulibre.py -- <the export's Pikachu-Libre.glb> <out.glb>
#
# The design, from the drawing (the form has no 3D picture): the costumed Pikachu of pikachucosplay.py (its body, face and
# black heart of a tail) as a masked wrestler. Largest first: an orange mask over the head down to under the eyes, the
# ears and the muzzle bare, a white heart on its +X brow and a white bolt rising from between the eyes on its -X brow;
# the eye holes rimmed in pale grey edged in black, the eyes narrowed under them; a black top over the chest and the
# shoulders; a red belt with a Poke Ball on its front; orange tights with a white zigzag down the +X thigh; black boots;
# a small open mouth.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import sibling, args, on_ell, inside, polygon, srgb, unit

p = sibling("pikachucosplay")

MASK, WHITE, SUIT, BELT, RIM, RIM_EDGE = "#F4922A", "#FAFAFA", "#26242C", "#D8402E", "#D2D2D8", "#2A2830"
CRIM, CEDGE, CK, CW, CR = srgb(RIM), srgb(RIM_EDGE), srgb("#1E1E26"), srgb("#FFFFFF"), srgb(BELT)
CMASK = srgb(MASK)


def narrowed(u, v):
    """The base's eye under the mask's rim: its top cut on a line falling toward the inner corner."""
    c = p.black_eye(u, v)
    c[v > 0.45 + 0.6 * u] = CMASK
    return c


def rim(u, v):
    c = np.tile(CRIM, (len(u), 1))
    c[u * u + v * v > 0.8 ** 2] = CEDGE
    return c


def ball(u, v):
    r2 = u * u + v * v
    c = np.tile(CW, (len(u), 1))
    c[v > 0] = CR
    c[np.abs(v) < 0.16] = CK
    c[r2 < 0.36 ** 2] = CK
    c[r2 < 0.22 ** 2] = CW
    return c


BAR = polygon([(-1, -1), (1, -1), (1, 1), (-1, 1)])


def bars(k, pts, half, normal):
    """A white zigzag laid as one straight patch a stroke (crisp edges where a painted line is ragged)."""
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = np.array(a, float), np.array(b, float)
        m = (a + b) / 2
        n = normal(m); n = n / np.linalg.norm(n)
        along = b - a
        k.decal(m, n, (half, np.linalg.norm(along) / 2 + half * 0.8), WHITE, up=along, eps=0.003, outline=BAR,
                rings=6, segs=40)


def clothes(k):
    z = lambda P: P[:, 2]
    E = p.on_head(p.DE)
    # The mask over the head to under the eyes
    in_head = lambda P: inside((((P - p.H) / p.HR) ** 2).sum(1) - 1.06, 0.01)
    k.paint(lambda P: inside(E[2] - 0.04 - z(P), 0.0025) * in_head(P), MASK)
    # The white bolt rising from between the eyes on the -X brow, the white heart on the +X brow
    pts = [p.on_head(d, 0.0) for d in ((0.0, -1, 0.2), (-0.15, -0.96, 0.42), (-0.06, -0.96, 0.48), (-0.24, -0.86, 0.7))]
    bars(k, pts, 0.009, lambda q: p.head_normal(q))
    d = unit(0.33, -0.72, 0.62)
    k.decal(p.on_head(d), p.head_normal(p.on_head(d)), (0.028, 0.026), WHITE, eps=0.003, rings=10, segs=64,
            outline=polygon(p.heart(40) * np.array([1, 1.0]) + np.array([0, 0.15])))
    # The eye holes' rims
    k.decal(E, p.DE, (0.032, 0.036), rim, eps=0.003, rings=12, segs=56, mirror=True)
    # The suit: a black top, a red belt with a Poke Ball, orange tights, black boots
    out_head = lambda P: 1 - inside((((P - p.H) / p.HR) ** 2).sum(1) - 1.02, 0.004)
    off_paw = lambda P: 1 - inside(np.linalg.norm(np.column_stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]]) - p.PAW, axis=1)
                                   - 0.034, 0.003)
    k.paint(lambda P: inside(0.215 - z(P), 0.003) * inside(z(P) - 0.36, 0.003) * out_head(P) * off_paw(P) * inside(np.abs(P[:, 0]) - 0.105, 0.003), SUIT)
    k.paint(lambda P: inside(0.165 - z(P), 0.0025) * inside(z(P) - 0.215, 0.0025), BELT, on=["body"])
    k.paint(lambda P: inside(z(P) - 0.165, 0.0025), MASK, on=["body", "thigh", "foot", "tailroot"])
    k.paint(lambda P: inside(z(P) - 0.045, 0.003), SUIT, on=["foot"])
    c, n = p.body_at(0, 0.19)
    k.decal(c, n, (0.028, 0.028), ball, eps=0.003, rings=14, segs=56)
    TC, TR = np.array([0.064, -0.004, 0.075]), np.array([0.05, 0.055, 0.056])
    zz = [on_ell(TC, TR, dd)[0] for dd in ((0.45, -1, 0.75), (0.75, -1, 0.25), (0.45, -1, 0.05), (0.85, -1, -0.45))]
    bars(k, zz, 0.0075, lambda q: (q - TC) / TR ** 2)


def dress(P):
    P.mouth = "small"
    P.stripes = False             # the suit covers the back
    P.eye = narrowed
    P.eye_half = (0.025, 0.029)
    P.lid = CMASK
    P.clothes = clothes


if __name__ == "__main__":
    src, out = args()
    p.pikachu(src, out, dress)
