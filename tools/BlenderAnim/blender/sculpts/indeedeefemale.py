# Indeedee-Female sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/indeedeefemale.py -- <the export's .glb> <out.glb>
#
# The male (indeedee.py) with changes, grown from that script's frame through sibling: the same round head, its dark
# and white, the bell of a body on short dark legs and white feet, the +X hand held forward palm up, the colours.
# What the pictures change: the curls hang at the head's sides as great lobed puffs that droop outward and curl under
# at their ends (the male's stand up and in over the crown like a ram's horns); the eyes are large, round and kind,
# brown with a big dark pupil and two glints, a dark lash line along their top; a short magenta dash over each eye's
# inner corner in place of the male's cyan mark; a small smile; the white of the lower face reaching up round the
# eyes; a great white belly over the front of the bell from under the arms to below its widest, the dark only at its
# foot and at the shoulders (the male has a white V); the -X hand raised to the chest instead of set on the hip; a
# white puff of a tail with a dark tip showing behind. Skeleton as the male's: body (0, 0, 0.2), head (0, -0.01, 0.33),
# armL/armR (+-0.05, 0, 0.3), tail (0, 0.08, 0.13), legL/legR (+-0.04, -0.01, 0.07).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, unit, eye_look, args, polygon, inside, smoothstep, sibling

d = sibling("indeedee")

DARK, WHITE, HORN, HORN_D = d.DARK, d.WHITE, d.HORN, d.HORN_D
IRIS, PUPIL, LIDLINE, INK = d.IRIS, d.PUPIL, d.LIDLINE, d.INK
BROW = "#D247C8"
H, HR = d.H, d.HR
BELL_C, BELL_R = d.BELL_C, d.BELL_R

# the curl hanging at each side: out from the head's upper side, drooping, curling under and in at its end
CURL = [(0.06, 0.004, 0.475), (0.11, 0.006, 0.478), (0.155, 0.006, 0.458), (0.184, 0.004, 0.418),
        (0.18, 0.0, 0.372), (0.152, -0.004, 0.352), (0.128, -0.006, 0.372)]
CURL_R = [0.042, 0.054, 0.056, 0.052, 0.042, 0.028, 0.012]
CURL_FILL = ((0.135, 0.006, 0.43), (0.05, 0.046, 0.046))
EYE = np.array([0.042, -0.086, 0.392])
EYE_N = unit(0.38, -0.9, -0.06)


def body(k):
    k.add("bell", ell(BELL_C, BELL_R, deform=lambda V: _bell(V)), DARK, "body")
    k.add("waist", ell((0, 0.0, 0.245), (0.06, 0.052, 0.05)), DARK, "body")
    k.add("chest", ell((0, -0.002, 0.292), (0.05, 0.043, 0.05)), DARK, "body")
    k.add("neck", tube([(0, 0.0, 0.305), (0, -0.006, 0.345)], [0.03, 0.032]), DARK, "head")
    # the tail: a white puff with a dark tip, out behind and a little to +X
    k.add("tail", ell((0.02, 0.1, 0.15), (0.034, 0.032, 0.032)), WHITE, "tail")
    k.add("tailtip", ell((0.045, 0.128, 0.142), (0.024, 0.022, 0.024)), DARK, "tail")

    # the white belly: from under the arms over the front and sides of the bell to below its widest
    def belly(P):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        low = 0.088 + 0.07 * np.clip(np.abs(x) / 0.12, 0, 1) ** 2 + 0.25 * np.clip(y, 0, 0.2)
        top = 0.288 - 0.4 * np.clip(np.abs(x) - 0.02, 0, 1)
        return inside(low - z, 0.002) * inside(z - top, 0.002) * inside(y - 0.0, 0.003)
    k.paint(belly, WHITE, on=["bell", "waist", "chest"])
    # short dark legs and white feet
    k.add("leg", tube([(0.042, 0.0, 0.085), (0.045, -0.006, 0.03)], [0.024, 0.022]), DARK, "leg{s}", mirror=True)
    k.add("foot", ell((0.046, -0.02, 0.017), (0.026, 0.036, 0.017)), WHITE, "leg{s}", mirror=True)
    k.paint(lambda P: inside(P[:, 2] - 0.034, 0.002) * inside(np.abs(P[:, 0]) - 0.09, 0.002), WHITE,
            on=["leg", "foot"])


def _bell(V):
    V = V.copy()
    z = V[:, 2]
    V[:, :2] *= (1 - 0.22 * np.clip(z, 0, 1) ** 2 + 0.04 * np.clip(-z, 0, 1))[:, None]
    V[:, 2] = np.where(z < -0.55, -0.55 + (z + 0.55) * 0.6, z)
    return V


def arms(k):
    # -X: raised to the chest, the hand turned up before the collar
    k.add("armL", tube([(-0.048, 0.0, 0.302), (-0.086, -0.02, 0.262), (-0.05, -0.068, 0.276)], [0.016, 0.015, 0.014]),
          DARK, "armL")
    k.add("handL", ell((-0.036, -0.078, 0.29), (0.02, 0.016, 0.024), rot=(10, -20, -20)), WHITE, "armL")
    for i, (dx, dz) in enumerate(((-0.008, 0.02), (0.006, 0.022))):
        k.add(f"fingerL{i}", ell((-0.036 + dx, -0.08, 0.29 + dz), (0.007, 0.007, 0.011)), WHITE, "armL")
    # +X: held forward, palm up, showing the way (as the male's)
    k.add("armR", tube([(0.048, 0.0, 0.302), (0.092, -0.035, 0.262), (0.098, -0.095, 0.268)], [0.016, 0.015, 0.014]),
          DARK, "armR")
    k.add("handR", ell((0.1, -0.118, 0.272), (0.023, 0.027, 0.012), rot=(0, -12, 10)), WHITE, "armR")
    for i, (dx, dy) in enumerate(((-0.012, -0.022), (0.006, -0.026), (0.022, -0.012))):
        k.add(f"finger{i}", ell((0.1 + dx, -0.118 + dy, 0.276), (0.008, 0.012, 0.007)), WHITE, "armR")

    def wrists(P):
        return (inside(np.linalg.norm(P - (-0.045, -0.07, 0.278), axis=1) - 0.02, 0.002)
                + inside(np.linalg.norm(P - (0.099, -0.104, 0.27), axis=1) - 0.022, 0.002))
    k.paint(wrists, WHITE, on=["arm", "hand", "finger"])


def head(k):
    def bob(V):
        V = V.copy()
        V[:, 0] *= 1 + 0.06 * np.clip(-V[:, 2], 0, 1)
        return V
    k.add("head", ell(H, HR, deform=bob), DARK, "head")
    k.add("curl", tube(CURL, CURL_R, seg=18), HORN, "head", mirror=True)
    k.add("curlfill", ell(*CURL_FILL), HORN, "head", mirror=True)
    # the puffs that make each curl lobed, like a cloud of hair, not a horn
    for i, (c, r) in enumerate((((0.108, 0.004, 0.492), 0.05), ((0.168, 0.004, 0.462), 0.052),
                                ((0.196, 0.0, 0.405), 0.046), ((0.165, -0.004, 0.352), 0.036))):
        k.add(f"curlpuff{i}", ell(c, (r, r * 0.92, r)), HORN, "head", mirror=True)
    # (no ribs, as the male's horns have: the curls are soft puffs of hair)

    # the white lower face, up round the eyes, the dark coming down to a point between them
    def face(P):
        top = 0.432 - 0.06 * np.exp(-(P[:, 0] / 0.016) ** 2)
        return (inside(P[:, 2] - top, 0.0015) * inside(np.abs(P[:, 0]) - 0.078, 0.002)
                * inside(P[:, 1] + 0.035, 0.003) * smoothstep(0.32, 0.33, P[:, 2]))
    k.paint(face, WHITE, on=["head"])
    # a magenta dash over each eye's inner corner
    for s in (1, -1):
        p, n = d.on_head(s * 0.03, 0.437)
        k.decal(p, n, (0.009, 0.006), BROW, eps=0.0016, rings=6, segs=24,
                outline=polygon([(a * s, b) for a, b in ((-1, -0.8), (1, -0.5), (1, 0.8), (-1, 0.5))]))
    # a small smile
    ci, cw = srgb(INK), srgb(WHITE)

    def mouth(u, v):
        c = np.tile(cw, (len(u), 1))
        c[np.abs(v - (-0.25 + 0.75 * u * u)) < 0.3] = ci
        return c
    p, n = d.on_head(0.0, 0.352)
    k.decal(p, n, (0.012, 0.007), mouth, eps=0.0016, rings=8, segs=36)


def eye_open():
    ci, cp, cl, cw = srgb(IRIS), srgb(PUPIL), srgb(LIDLINE), srgb(WHITE)
    def look(u, v):
        c = np.tile(ci, (len(u), 1))
        c[np.hypot(u / 0.5, (v + 0.02) / 0.56) < 1] = cp
        c[np.hypot((u - 0.24) / 0.2, (v - 0.26) / 0.2) < 1] = cw
        c[np.hypot((u + 0.2) / 0.1, (v + 0.3) / 0.1) < 1] = cw
        c[u * u + v * v > 0.9 ** 2] = cl
        c[(v > 0.62 - 0.1 * u * u) & (u * u + v * v > 0.7 ** 2)] = cl
        return c
    return look


def eyes(k, state):
    look = eye_look(state, eye_open(), srgb(WHITE), srgb(LIDLINE), line=0.16)
    m = np.array([-1, 1, 1.0])
    k.decal(EYE, EYE_N, (0.029, 0.033), look, eps=0.0016, rings=20, segs=56)
    k.decal(EYE * m, EYE_N * m, (0.029, 0.033), lambda u, v: look(-u, v), eps=0.0016, rings=20, segs=56)


def indeedee_female(src, dest):
    k = Kit(src, coat="fur")
    body(k)
    arms(k)
    head(k)
    k.build(voxel=0.0045, band=0.004, wband=0.035)
    k.eye_states(lambda state: eyes(k, state))
    k.export(dest)


if __name__ == "__main__":
    indeedee_female(*args())
