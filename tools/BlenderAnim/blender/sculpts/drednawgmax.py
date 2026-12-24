# Gigantamax Drednaw sculpted from nothing on the skeleton and clips of the game's own export of the form
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/drednawgmax.py -- <Drednaw-Gmax.glb> <out.glb>
#
# Drednaw's colours, claws, spikes and way of making the eye cut by its brow (sibling("drednaw_first"), sibling("chewtle")),
# on a body of the form's own: the two pictures stand it up. The masses largest first: a great rounded trunk, its
# front a cream-ochre plastron grooved down its length; on its back a mountain of a shell, rocks of rust brown and
# dark red with orange edges, rising over the head into a hood that juts forward to a horn; the head under the hood,
# wide and slate blue, with a long snout, a small fierce pink eye and a pink line at the mouth; two huge teal legs
# fused into the trunk, short and thick, on wide feet with three great white claws each; thick teal arms held forward
# and down, ringed near the hand; brown spikes with yellow tips on the arms, the thighs and the short tail. The red
# clouds trail off the horn's tip and over the shell's top.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, hull, ring_band, srgb, inside, unit, boxy, spread, sibling, args, max_cloud,
                       MAX_RED)

dn = sibling("drednaw_first")
ch = dn.ch
TEAL, DARKTEAL, CLAW, INK, GUM = dn.TEAL, dn.DARKTEAL, dn.CLAW, dn.INK, dn.GUM
BELLY, GROOVE = "#F2C27A", "#C98A3C"
SLATE = "#46557A"
RUST, DEEPRUST, ORANGE = "#B8481C", "#7E2C12", "#E2832E"
SPIKE, SPIKETIP = "#9C6A2A", "#E8B43A"
PINK, PINKLIGHT = "#EE4C8C", "#FFB0D0"

BODY = ((0, 0.03, 0.5), (0.32, 0.26, 0.31))
HC = np.array([0.0, -0.19, 0.8])         # the head's block
HR = np.array([0.215, 0.2, 0.115])
VOXEL = 0.0085


def rock(c, r, seed, jag=0.18):
    """A rock of the shell: the hull of points jittered over an ellipsoid, flat-faced and hard-edged."""
    rs = np.random.RandomState(seed)
    D = spread(16, turn=seed)
    P = np.array(c, float) + D * np.array(r, float) * (1 - jag + 2 * jag * rs.rand(16))[:, None]
    return hull(P)


def trunk(k):
    k.add("body", ell(*BODY), TEAL, "body", surface="skin")
    def plate(P):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        return inside((x / 0.275) ** 2 + ((z - 0.47) / 0.27) ** 2 - 1, 0.012) * inside(y + 0.02, 0.01)
    k.paint(plate, BELLY, on=["body"])
    def grooves(P):
        x, z = P[:, 0], P[:, 2]
        g = sum(inside(np.abs(x - x0 - 0.04 * (z - 0.47)) - 0.006, 0.003) for x0 in (-0.155, -0.052, 0.052, 0.155))
        return np.clip(g, 0, 1) * inside(np.abs(z - 0.45) - 0.17, 0.02)
    k.paint(lambda P: grooves(P) * plate(P), GROOVE, on=["body"])


def head(k):
    k.add("neck", ell((0, -0.08, 0.72), (0.19, 0.15, 0.11)), SLATE, "head", surface="skin")
    k.add("head", ell(HC, HR, deform=boxy(2.4)), SLATE, "head", surface="skin")
    k.add("snout", ell((0, -0.33, 0.775), (0.15, 0.11, 0.085), deform=boxy(2.4)), SLATE, "head", surface="skin")
    # the mouth: a dark line round the snout's front, a pink lip under it
    front = lambda P: inside(P[:, 1] + 0.24, 0.006) * inside(np.abs(P[:, 0]) - 0.2, 0.006)
    k.paint(lambda P: inside(np.abs(P[:, 2] - 0.74 + 0.08 * (P[:, 1] + 0.42)) - 0.009, 0.0025) * front(P), PINK,
            on=["snout", "head"])
    k.paint(lambda P: inside(np.abs(P[:, 2] - 0.755 + 0.08 * (P[:, 1] + 0.42)) - 0.004, 0.0022) * front(P), INK,
            on=["snout", "head"])


def shell(k):
    """The shell's rocks behind and over the shoulders, and the hood over the head with its horn."""
    for i, (c, r, col) in enumerate((((0, 0.2, 0.92), (0.29, 0.18, 0.2), RUST),
                                     ((0, 0.27, 0.68), (0.36, 0.13, 0.22), DEEPRUST),
                                     ((0, 0.26, 0.44), (0.3, 0.1, 0.17), RUST),
                                     ((0.27, 0.14, 0.78), (0.12, 0.13, 0.2), ORANGE),
                                     ((-0.27, 0.14, 0.78), (0.12, 0.13, 0.2), ORANGE),
                                     ((0.31, 0.2, 0.55), (0.09, 0.11, 0.15), RUST),
                                     ((-0.31, 0.2, 0.55), (0.09, 0.11, 0.15), RUST),
                                     ((0.0, 0.08, 1.02), (0.16, 0.13, 0.08), DEEPRUST))):
        k.add(f"rock{i}", rock(c, r, 11 + i), col, "body", fuse=False, surface="shell")
    hood = [(0.2, -0.2, 0.875), (-0.2, -0.2, 0.875), (0.13, -0.3, 0.885), (-0.13, -0.3, 0.885),
            (0.24, -0.05, 0.9), (-0.24, -0.05, 0.9), (0.17, -0.12, 0.99), (-0.17, -0.12, 0.99),
            (0.22, 0.08, 1.0), (-0.22, 0.08, 1.0), (0.0, -0.05, 1.05), (0.24, 0.08, 0.86), (-0.24, 0.08, 0.86)]
    k.add("hood", hull(hood), ORANGE, "head", fuse=False, surface="shell")
    horn = [(0.07, -0.22, 0.93), (-0.07, -0.22, 0.93), (0.0, -0.16, 1.03), (0.0, -0.28, 0.895),
            (0.03, -0.38, 0.95), (-0.03, -0.38, 0.95), (0.0, -0.49, 0.99)]
    k.add("horn", hull(horn), ORANGE, "head", fuse=False, surface="shell")


def spike(k, name, base, d, length, bone, w=0.034):
    """A brown spike with a yellow point: two solid hulls."""
    d = unit(*d)
    base = np.array(base, float)
    k.add(name, ch.spike(base, d, length * 0.6, w, w * 0.7), SPIKE, bone, fuse=False, surface="shell")
    k.add(name + "tip", ch.spike(base + d * length * 0.42, d, length * 0.58, w * 0.62, w * 0.45), SPIKETIP, bone,
          fuse=False, surface="shell")


def arms(k):
    for s in (1, -1):
        m = np.array([s, 1, 1.0])
        bone = f"arm{'R' if s > 0 else 'L'}"
        sh, el, wr = np.array([0.27, -0.05, 0.62]), np.array([0.36, -0.13, 0.52]), np.array([0.36, -0.25, 0.44])
        k.add("arm" + bone[-1], tube([sh * m, el * m, wr * m], [0.085, 0.08, 0.072]), TEAL, bone, surface="skin")
        hand = np.array([0.36, -0.3, 0.43])
        k.add("hand" + bone[-1], ell(hand * m, (0.074, 0.078, 0.072)), TEAL, bone, surface="skin")
        for j, t in enumerate((0.55, 0.8)):
            c = (el + (wr - el) * t) * m
            k.add(f"armring{bone[-1]}{j}", ring_band(c, (wr - el) * m, 0.077 - 0.004 * j, 0.012), DARKTEAL, bone,
                  fuse=False, surface="skin")
        k.add(f"fingers{bone[-1]}", ell((hand + (0, -0.06, -0.01)) * m, (0.05, 0.03, 0.035)), PINK if s < 0 else TEAL,
              bone, fuse=False, surface="skin")
        spike(k, f"armspike{bone[-1]}0", (0.4 * s, -0.08, 0.57), (0.7 * s, 0.2, 0.7), 0.17, bone, w=0.05)
        spike(k, f"armspike{bone[-1]}1", (0.41 * s, -0.17, 0.51), (0.8 * s, 0.1, 0.55), 0.13, bone, w=0.042)


def legs(k):
    FOOT = (0.15, 0.17, 0.075)
    for s in (1, -1):
        m = np.array([s, 1, 1.0])
        bone = f"leg{'R' if s > 0 else 'L'}"
        k.add("thigh" + bone[-1], ell(np.array([0.2, 0.0, 0.27]) * m, (0.17, 0.18, 0.17)), TEAL, bone, surface="skin")
        st = np.array([0, -0.07 if s < 0 else 0.05, 0])      # a stride: the left foot forward, the right back
        k.add("shin" + bone[-1], tube([np.array([0.21, -0.02, 0.2]) * m, np.array([0.22, -0.05, 0.09]) * m + st],
                                      [0.13, 0.12]), TEAL, bone, surface="skin")
        foot = np.array([0.22, -0.09, 0.07]) + st * m
        k.add("foot" + bone[-1], ell(foot * m, FOOT, deform=boxy(2.3)), TEAL, bone, surface="skin")
        k.add(f"footring{bone[-1]}", ring_band((foot + (0, 0, 0.0)) * m, (0, 0, 1), lambda v: 0.142 + 0 * v, 0.012),
              DARKTEAL, bone, fuse=False, surface="skin")
        for j, (b, d) in enumerate((((0.36, 0.02, 0.32), (0.8, 0.1, 0.6)), ((0.35, 0.1, 0.22), (0.85, 0.3, 0.4)),
                                    ((0.31, -0.12, 0.33), (0.6, -0.4, 0.7)))):
            spike(k, f"legspike{bone[-1]}{j}", np.array(b) * m, (d[0] * s, d[1], d[2]), 0.18 - 0.025 * j, bone, w=0.05)
        for i in range(3):
            dx = (-1 + i) * 0.62 * FOOT[0]
            base = foot * m + (dx, -FOOT[1] * 0.78, -FOOT[2] * 0.25)
            k.add(f"claw{bone[-1]}{i}", ch.spike(base, (dx * 2, -1, -0.45), 0.42 * FOOT[1] * 1.25, 0.28 * FOOT[0] * 1.25,
                                                 0.24 * FOOT[2] * 1.25 + 0.003), CLAW, bone, fuse=False, surface="shell")


def tail(k):
    T = [(0.05, 0.24, 0.3), (0.2, 0.4, 0.18), (0.4, 0.56, 0.08)]
    k.add("tail", tube(T, [0.11, 0.075, 0.035]), TEAL, "body", surface="skin")
    for i, t in enumerate((0.3, 0.65)):
        p = np.array(T[0]) + (np.array(T[2]) - np.array(T[0])) * t
        rr = 0.1 + (0.035 - 0.1) * t
        spike(k, f"tailspike{i}", p + (0, 0, rr * 0.7), (0.3, 0.5, 1), 0.15 - 0.04 * t, "body", w=0.045)


def clouds(k):
    for i, pts in enumerate(([(-0.05, -0.44, 1.03), (-0.13, -0.41, 1.05), (-0.2, -0.35, 1.055), (-0.26, -0.28, 1.035)],
                             [(0.31, 0.03, 1.02), (0.37, 0.1, 1.035), (0.39, 0.18, 1.0), (0.36, 0.25, 0.96)])):
        k.add(f"cloud{i}", max_cloud(pts, 0.05), MAX_RED, "head", fuse=False, glow=MAX_RED)


def eye_open(u, v):
    c = np.tile(srgb(PINK), (len(u), 1))
    c[np.hypot(u + 0.05, v + 0.08) < 0.32] = srgb("#2A1022")
    c[np.hypot(u - 0.12, v - 0.12) < 0.16] = srgb(PINKLIGHT)
    c[np.hypot(u, v) > 0.86] = srgb(INK)
    return c


def drednawgmax(src, out):
    k = Kit(src, coat="shell")
    trunk(k)
    head(k)
    shell(k)
    arms(k)
    legs(k)
    tail(k)
    clouds(k)
    k.build(voxel=VOXEL, smooth=4, band=0.006)
    E = ch.on_ell(HC, HR * 1.04, 0.125, 0.835)
    de = unit(*(ch.normal_at(HC, HR, E) + np.array((0, -0.6, 0.05))))
    cut = lambda u: 0.25 + 0.35 * u
    k.eye_states(lambda s: ch.lay_eyes(k, s, E, de, (0.036, 0.028), eye_open, SLATE, cut, line=0.22, eps=0.003))
    k.export(out)


if __name__ == "__main__":
    drednawgmax(*args())
