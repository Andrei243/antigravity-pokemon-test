# Tobel sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/tobel.py -- <the export's Tobel.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10222-Tobel.jpg) and brief (CP-dex-4b-towns-more.md,
# "222. Tobel: a small drum"), Sound: a small round folk drum that is the whole creature, wider than it is tall. A taut
# cream goatskin on top, domed a little, held by a pale beige hoop, a second hoop round its foot; its shell blue with a
# broad red zigzag all round. Two round eyes look out of the blue band on its front (white, a dark iris, a glint). Two
# thin tan drumstick arms spring from its sides, arc out and up and over, and end in round knobs with a knot behind
# each, resting on the skin; two thin stick legs, a little bent, on small round feet.
# Drawn tilted in mid-hop: built level, both feet down. The first of its line (Tobel, Tobosar): the palette and the way
# the eyes, the zigzag and the skin are made are here, and tobosar.py takes them through sibling("tobel").
# Picture ratios (440 px drum): drum height / width 0.55 (0.55); arms' span / drum width 1.36 (1.36); knob / drum width
# 0.16 (0.2, a quarter larger for the game); eye / drum width 0.11 (0.15).
#
# Skeleton: root, body (0, 0, 0.32), arms (+-0.22, 0, 0.32), legs (+-0.07, 0, 0.2). The drum on body, each drumstick arm
# with its knob on its arm, each stick leg and foot on its leg.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, srgb, inside, unit, tri, eye_look, args

# --- the line's palette, sampled from the picture ----------------------------------------------------------------------
BLUE, BLUE_DK = "#4E7CC8", "#3A62A8"
RED = "#D24A44"
SKIN, SKIN_LT = "#F0E6C6", "#FBF6E6"
HOOP = "#D8BE94"
STICK, STICK_DK = "#D6B88E", "#B8986C"
WHITE, IRIS, PUPIL, RIM = "#FAF8F2", "#3A2E30", "#140E10", "#2A2224"

# --- the frame --------------------------------------------------------------------------------------------------------
Z0, Z1, R = 0.205, 0.415, 0.226     # the shell's foot, top and radius
EYE_X, EYE_Z, EYE_HALF = 0.08, 0.33, (0.034, 0.034)


def drum_shape(n=8.0):
    """A deform making the unit sphere into a squat cylinder with softly rounded edges (x^2 + y^2 + |z|^n = 1)."""
    def f(V):
        r2 = V[:, 0] ** 2 + V[:, 1] ** 2
        az = np.abs(V[:, 2])
        lo, hi = np.zeros(len(V)), np.full(len(V), 2.0)
        for _ in range(40):
            t = (lo + hi) / 2
            big = t * t * r2 + (t * az) ** n > 1
            hi = np.where(big, t, hi); lo = np.where(big, lo, t)
        return V * lo[:, None]
    return f


def shell(k, c, r, half, color, bone, name="shell"):
    k.add(name, ell(c, (r, r, half), deform=drum_shape(), sub=5), color, bone, surface="leather")


def zigzag_mask(c, r, z0, z1, peaks, width, keep_clear=()):
    """The broad zigzag round a drum's shell between two heights (c its axis' foot), clear of the eyes' discs."""
    zc, amp = (z0 + z1) / 2, (z1 - z0) / 2 - width
    def mask(P):
        th = np.arctan2(P[:, 0] - c[0], -(P[:, 1] - c[1]))
        line = zc + amp * tri(th * peaks / (2 * math.pi) + 0.5)
        m = inside(np.abs(P[:, 2] - line) - width, 0.003) * inside(np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]) - r * 1.5, 0.01)
        for e, er in keep_clear:
            m = m * (1 - inside(np.linalg.norm(P - np.array(e), axis=1) - er, 0.003))
        return m
    return mask


def hoop(k, c, r, z, h, bone, name, color=HOOP):
    """A pale wooden hoop round the drum's edge: a ring a little proud of the shell, with a square-ish section."""
    k.add(name, lathe((c[0], c[1], z), (0, 0, 1), [(r - 0.012, -h / 2), (r + 0.012, -h / 2), (r + 0.015, -h / 2 + 0.006),
                                                  (r + 0.015, h / 2 - 0.006), (r + 0.012, h / 2), (r - 0.012, h / 2)],
                  seg=72), color, bone, fuse=False, surface="shell")


def round_eye():
    cw, ci, cp, cr = srgb(WHITE), srgb(IRIS), srgb(PUPIL), srgb(RIM)
    def look(u, v):
        c = np.tile(cw, (len(u), 1))
        c[((u + 0.08) / 0.5) ** 2 + ((v + 0.05) / 0.52) ** 2 < 1] = ci
        c[((u + 0.08) / 0.27) ** 2 + ((v + 0.05) / 0.28) ** 2 < 1] = cp
        c[((u - 0.06) / 0.16) ** 2 + ((v - 0.2) / 0.16) ** 2 < 1] = (1, 1, 1)
        c[u * u + v * v > 0.76] = cr
        return c
    return look


def drumstick(k, side, s, pts, knob, knob_r, bone, r=0.013):
    """A thin arm ending in a drumstick's round knob, a little knot just behind the knob."""
    pts = [np.array(p, float) * (s, 1, 1) for p in pts]
    kn = np.array(knob, float) * (s, 1, 1)
    k.add(f"arm{side}", tube(pts + [kn], [r] * (len(pts) + 1)), STICK, bone, surface="shell")
    d = unit(*(kn - pts[-1]))
    k.add(f"knot{side}", ell(kn - d * knob_r * 0.95, (r * 2.0, r * 2.0, r * 2.0)), STICK_DK, bone, surface="shell")
    k.add(f"knob{side}", ell(kn, (knob_r, knob_r, knob_r * 0.95)), STICK, bone, surface="shell")


def stick_leg(k, side, s, top, knee, ankle, foot, foot_r, bone, r=(0.018, 0.015)):
    q = np.array([s, 1, 1.0])
    k.add(f"leg{side}", tube([np.array(top) * q, np.array(knee) * q, np.array(ankle) * q], [r[0], (r[0] + r[1]) / 2, r[1]]),
          STICK, bone, surface="shell")
    k.add(f"foot{side}", ell(np.array(foot) * q, foot_r), STICK, bone, surface="shell")


def lay_eyes(k, state, eye_x=EYE_X, eye_z=EYE_Z, half=EYE_HALF, r=R, cy=0.0, lid=BLUE):
    look = eye_look(state, round_eye(), srgb(lid), srgb(RIM), line=0.17)
    for s in (1, -1):
        x = eye_x * s
        y = cy - math.sqrt(max(r * r - x * x, 0))
        f = look if s > 0 else (lambda g: (lambda u, v: g(-u, v)))(look)
        k.decal((x, y, eye_z), unit(x / r, (y - cy) / r, 0.0), half, f, eps=0.003, rings=20, segs=56)


def board(ob):
    V = np.array([v.co[:] for v in ob.data.vertices])
    h, w, l = V[:, 2].max(), np.ptp(V[:, 0]), np.ptp(V[:, 1])
    a = math.radians(31.5)
    proj = V[:, 0] * math.cos(a) + V[:, 1] * math.sin(a)
    sq = 1.3 * max(h, 0.85 * max(w, l))
    print("KIT: board: corners %.3f (0.853 w + 0.522 l), shows %.3f, in a square of %.3f (%.2f, %.2f)"
          % (0.853 * w + 0.522 * l, np.ptp(proj), sq, (0.853 * w + 0.522 * l) / sq, np.ptp(proj) / sq))


def tobel(src, dest):
    k = Kit(src, coat="leather")
    c = (0, 0, (Z0 + Z1) / 2)
    shell(k, c, R, (Z1 - Z0) / 2, BLUE, "body")
    # the goatskin, domed a little over the top hoop
    k.add("skin", ell((0, 0, Z1 + 0.004), (R - 0.012, R - 0.012, 0.024)), SKIN, "body", surface="leather")
    k.paint(lambda P: inside(np.hypot((P[:, 0] + 0.06) / 0.11, (P[:, 1] - 0.03) / 0.04) - 1, 0.15) * inside(Z1 - P[:, 2], 0.004),
            SKIN_LT, on=["skin"])
    eyes = [((EYE_X * s, -math.sqrt(R * R - EYE_X ** 2), EYE_Z), 0.045) for s in (1, -1)]
    k.paint(zigzag_mask((0, 0), R, Z0 + 0.028, Z1 - 0.028, 8, 0.024, eyes), RED, on=["shell"])
    # the blue a shade darker at the foot of the band, for its roundness
    k.paint(lambda P: inside(P[:, 2] - (Z0 + 0.04), 0.02) * 0.5, BLUE_DK, on=["shell"])
    hoop(k, (0, 0), R, Z1 - 0.008, 0.034, "body", "hooptop")
    hoop(k, (0, 0), R, Z0 + 0.014, 0.034, "body", "hoopfoot")
    for side, s in (("R", 1), ("L", -1)):
        drumstick(k, side, s, [(0.2, 0.0, 0.29), (0.285, -0.01, 0.315), (0.315, -0.02, 0.4), (0.28, -0.04, 0.5),
                               (0.19, -0.06, 0.535)], (0.115, -0.07, 0.48), 0.046, f"arm{side}")
        stick_leg(k, side, s, (0.07, 0.0, 0.22), (0.095, -0.025, 0.115), (0.08, -0.005, 0.04), (0.082, -0.03, 0.024),
                  (0.03, 0.042, 0.024), f"leg{side}")
    k.build(voxel=0.0047, smooth=3, band=0.004, wband=0.03)
    board(k.ob)
    k.eye_states(lambda s: lay_eyes(k, s))
    k.export(dest)


if __name__ == "__main__":
    tobel(*args())
