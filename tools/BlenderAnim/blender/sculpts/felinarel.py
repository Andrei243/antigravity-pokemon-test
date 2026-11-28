# Felinarel (No. 10217, Carpathia, Fire), sculpted from nothing on the skeleton and clips of the game's own export:
#   blender --background --factory-startup --python sculpts/felinarel.py -- <the export's Felinarel.glb> <out.glb>
# From the picture (docs/art/reference/gemini/carpathia/10217-Felinarel.jpg) and the brief (CP-dex-4b-towns-more.md,
# 217): a small old gas street lamp on one thin iron leg. A square glass lantern a little wider at the top than at the
# foot, its black iron corner posts and rims; inside it a dancing orange flame with a yellow heart on a small burner,
# seen through every pane, and on the front pane the flame's heart is its one glowing eye (the brief: "a tiny dancing
# flame that works as a glowing eye"; the picture draws no eye). Over the glass a flared black eave and a curved square
# dome with a finial; at the dome's two top corners cat ears of scrollwork (a dark plate framed in iron with a rusty
# spiral on it); a small iron curl on each side of the glass; under the lantern a tray and a bracket with two curls,
# then the leg, one thin iron post, ending in a small curled foot with three knobs; for a tail an iron curl that runs
# from the lantern's foot back and out to +X into a spiral.
#
# Written to be grown from (felinaroi.py imports it with sibling("felinarel")): the lantern, the ear, the spiral, the
# flame and the eye are functions of a frame (a centre, half-widths, a scale, bones).
#
# Reference ratios (picture, 790 px tall): the glass 0.34 of the height tall (built 0.34), the lantern box 0.27 of the
# height wide at its top (built 0.27); cap and finial 0.26 of the height (built 0.26); the leg showing 0.30 (0.30); an
# ear 0.20 of the height tall (built 0.20).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, hull, lathe, slab, outward, srgb, inside, smoothstep, unit, polygon,
                       eye_look, boxy, args)

# --- the line's palette (sampled from the picture) -------------------------------------------------------------------
IRON, CAPC, RUST, FILL = "#2A2625", "#232021", "#66462F", "#4E3A2C"
GLASS, GLASSWARM, STREAK = "#ECD6B6", "#F3C487", "#FFF8EC"
FLAME, FLAMEMID, FLAMECORE, BURNER = "#EE7E2A", "#FBB43C", "#FFE7A2", "#4C3020"
EYEWHITE, EYERIM, PUPIL, INK = "#FFF7DC", "#C2521E", "#5E1C08", "#7A2C0E"


def spiral(c, e1, e2, r0, r1, a0, turns, n=24, tight=False):
    """
    Points of a spiral in the plane of e1 and e2 about c, its radius from r0 to r1, from angle a0 (radians). A small
    curl is opened (inner radius at least 0.45 of the outer, a fifth of a turn less), or a thick rod wound close fills
    it in and it reads as a snail; tight keeps it as asked (the tails).
    """
    c, e1, e2 = (np.array(x, float) for x in (c, e1, e2))
    if not tight:
        r1 = max(r1, 0.45 * r0)
        turns *= 0.8
    t = np.linspace(0, 1, n)
    a = a0 + t * turns * 2 * math.pi
    r = r0 + (r1 - r0) * t
    return [c + rr * (math.cos(aa) * e1 + math.sin(aa) * e2) for rr, aa in zip(r, a)]


def wire(k, name, pts, r0, r1, col, bone):
    """An iron rod along points (loose, so it keeps its edge), r0 at its start to r1 at its end."""
    rr = np.linspace(r0, r1, len(pts))
    k.add(name, outward(tube(pts, rr, seg=12, per=5)), col, bone, fuse=False, surface="metal")


def _ring(hw, z, n=28, p=7.0, at=(0.0, 0.0)):
    """A square ring with rounded corners (a superellipse) at height z, half-width hw."""
    th = np.linspace(0, 2 * math.pi, n, endpoint=False)
    c, s = np.cos(th), np.sin(th)
    return np.stack([at[0] + hw * np.sign(c) * np.abs(c) ** (2 / p), at[1] + hw * np.sign(s) * np.abs(s) ** (2 / p),
                     np.full(n, z)], axis=1)


def box(c, hx, hy, z0, z1):
    c = np.array(c, float)
    return hull([c + (sx * hx, sy * hy, z) for sx in (-1, 1) for sy in (-1, 1) for z in (z0, z1)])


class Lantern:
    """A square lantern's frame: centre c, glass half-widths top and bot, half-height hh."""
    def __init__(self, c, top, bot, hh):
        self.c = np.array(c, float); self.top, self.bot, self.hh = top, bot, hh
        self.mid = (top + bot) / 2; self.t = (top - bot) / (top + bot)

    def w(self, z):
        """The glass's half-width at height z."""
        return self.mid * (1 + self.t * (z - self.c[2]) / self.hh)

    def face(self, side, z, x=0.0):
        """A point on a pane at height z (side: 'front', 'back', '+x', '-x') and its normal."""
        w = self.w(z); tz = self.mid * self.t / self.hh
        cx, cy = self.c[0], self.c[1]
        if side == "front":
            return np.array([cx + x, cy - w, z]), unit(0, -1, -tz)
        if side == "back":
            return np.array([cx - x, cy + w, z]), unit(0, 1, -tz)
        if side == "+x":
            return np.array([cx + w, cy + x, z]), unit(1, 0, -tz)
        return np.array([cx - w, cy - x, z]), unit(-1, 0, -tz)


def glass_shape(L):
    def f(V):
        V = boxy(9)(V).copy()
        V[:, 0] *= 1 + L.t * V[:, 2]; V[:, 1] *= 1 + L.t * V[:, 2]
        return V
    return ell(L.c, (L.mid, L.mid, L.hh), deform=f, sub=5)


FLAME_OUT = polygon([(0.0, -1.0), (0.5, -0.9), (0.84, -0.56), (0.95, -0.1), (0.82, 0.3), (0.56, 0.58), (0.25, 1.0),
                     (0.1, 0.56), (-0.08, 0.44), (-0.3, 0.74), (-0.42, 0.34), (-0.76, 0.14), (-0.93, -0.25),
                     (-0.8, -0.64), (-0.45, -0.92)])


def flame_look(u, v):
    th = np.arctan2(v, u)
    edge = np.array([FLAME_OUT(t) for t in th])
    f = np.hypot(u, v) / np.maximum(edge, 1e-6)
    c = np.tile(srgb(FLAME), (len(u), 1))
    c[f < 0.66 - 0.1 * v] = srgb(FLAMEMID)
    c[(np.hypot(u * 1.1, v + 0.35) < 0.42)] = srgb(FLAMECORE)
    return c


def lantern(k, L, bone, s, ears=None, crown=False, flames=("front", "back", "+x", "-x"), wirer=0.0095,
            eave=1.3, dome=1.0, tray=True, side_curls=True):
    """
    The whole lamp head on its frame L: the glass (fused, for the flames and the eye), its corner posts and rims, the
    tray under it, the eave, the dome, the finial; ears: a bone name with "{s}" for the scrollwork ears; crown: a row
    of iron points round the eave (Felinaroi's).
    """
    c, top, bot, hh = L.c, L.top, L.bot, L.hh
    def ring(hw, z, p=7.0):
        return _ring(hw, z, p=p, at=(c[0], c[1]))
    zt, zb = c[2] + hh, c[2] - hh
    k.add("glass", glass_shape(L), GLASS, bone, surface="plastic")
    # a warm glow low in the glass, round the flame
    def warm(P):
        inbox = inside(np.maximum(np.abs(P[:, 0] - c[0]), np.abs(P[:, 1] - c[1])) - top * 1.15, 0.003) \
            * inside(P[:, 2] - zt, 0.003) * inside(zb - P[:, 2], 0.003)
        return inbox * smoothstep(c[2] + 0.7 * hh, c[2] - 0.5 * hh, P[:, 2])
    k.paint(warm, GLASSWARM)
    # the iron frame: four corner posts, a rim over and under the glass
    p = 0.0068 * s
    for sx in (-1, 1):
        for sy in (-1, 1):
            pts = []
            for z, w in ((zb - 0.004 * s, L.w(zb)), (zt + 0.004 * s, L.w(zt))):
                for dx in (-p, p):
                    for dy in (-p, p):
                        pts.append(c + (sx * w + dx, sy * w + dy, z - c[2]))
            k.add(f"post{sx}{sy}", hull(pts), IRON, bone, fuse=False, surface="metal")
    k.add("rimtop", hull(np.vstack([ring(top + 0.008 * s, zt - 0.006 * s, p=12), ring(top + 0.008 * s, zt + 0.007 * s, p=12)])),
          IRON, bone, fuse=False, surface="metal")
    k.add("rimbot", hull(np.vstack([ring(bot + 0.008 * s, zb + 0.006 * s, p=12), ring(bot + 0.008 * s, zb - 0.01 * s, p=12)])),
          IRON, bone, fuse=False, surface="metal")
    if tray:
        k.add("tray", hull(np.vstack([ring(bot + 0.004 * s, zb - 0.01 * s, p=10), ring(0.4 * bot, zb - 0.032 * s, p=10)])),
              IRON, bone, fuse=False, surface="metal")
    # the eave, flared, and the curved square dome over it
    ez = zt + 0.007 * s
    k.add("eave", hull(np.vstack([ring(top + 0.006 * s, ez, p=12), ring(top * eave, ez + 0.004 * s, p=12),
                                  ring(top * eave, ez + 0.011 * s, p=12), ring(top * 1.06, ez + 0.02 * s, p=12)])),
          RUST if crown else IRON, bone, fuse=False, surface="metal")
    d0, dh = ez + 0.018 * s, 0.085 * s * dome
    rings = []
    for q in np.linspace(0, 0.97, 8):
        rings.append(ring(top * 1.08 * math.cos(q * math.pi / 2) ** 0.75, d0 + dh * q, p=6))
    rings.append(np.array([c + (0, 0, d0 + dh - c[2])]))
    k.add("dome", hull(np.vstack(rings)), CAPC, bone, fuse=False, surface="metal")
    fz = d0 + dh - 0.004 * s
    k.add("finial", lathe(c + (0, 0, fz - c[2]), (0, 0, 1),
                          [(0, 0), (0.016 * s, 0.002 * s), (0.011 * s, 0.01 * s), (0.015 * s, 0.022 * s),
                           (0.013 * s, 0.032 * s), (0.006 * s, 0.045 * s), (0, 0.056 * s)], seg=24),
          IRON, bone, fuse=False, surface="metal")
    top_of = fz + 0.056 * s
    if crown:
        # iron points standing up round the eave, three to a side and one at each corner
        for i in range(16):
            a = 2 * math.pi * i / 16
            cc, ss = math.cos(a), math.sin(a)
            hw = top * eave * 0.98
            px = hw * np.sign(cc) * abs(cc) ** (2 / 12); py = hw * np.sign(ss) * abs(ss) ** (2 / 12)
            o = c + (px, py, ez + 0.011 * s - c[2])
            out = unit(px, py, 0); tg = unit(-py, px, 0)
            ht = (0.04 if i % 4 == 2 else 0.028) * s
            k.add(f"point{i}", hull([o + tg * 0.013 * s, o - tg * 0.013 * s, o + tg * 0.013 * s - out * 0.009 * s,
                                     o - tg * 0.013 * s - out * 0.009 * s, o + (0, 0, ht) - out * 0.004 * s]),
                  IRON, bone, fuse=False, surface="metal")
    if ears:
        for sx in (1, -1):
            ear(k, L, sx, ears.format(s="R" if sx > 0 else "L"), s, d0, wirer)
    if side_curls:
        for sx in (1, -1):
            # a C-curl out of each side at the front corner, in the plane facing the front
            w = L.w(c[2] - 0.01 * s)
            base = c + (sx * (w + 0.004 * s), -w * 0.75, -0.01 * s)
            pts = [base] + spiral(base + (sx * 0.026 * s, 0, 0.0), (-sx, 0, 0), (0, 0, 1), 0.024 * s, 0.006 * s,
                                  -math.pi * 0.05 if sx > 0 else math.pi * 1.05, 1.15 * sx, n=16)[1:]
            wire(k, f"curl{sx}", pts, wirer, 0.8 * wirer, RUST, bone)
    # the flame seen through each pane, on its burner
    for side in flames:
        fc, fn = L.face(side, c[2] - 0.14 * hh)
        k.decal(fc, fn, (0.47 * L.mid, 0.68 * hh), flame_look, up=(0, 0, 1), eps=0.0018 * s, outline=FLAME_OUT,
                rings=22, segs=72, surface="plastic")
        bc, bn = L.face(side, c[2] - 0.8 * hh)
        k.decal(bc, bn, (0.2 * L.mid, 0.1 * hh), BURNER, eps=0.0026 * s,
                outline=polygon([(-1, -1), (1, -1), (1, 0.7), (0.8, 1), (-0.8, 1), (-1, 0.7)]), rings=8, segs=48,
                surface="plastic")
    return top_of


def ear(k, L, sx, bone, s, z0, wirer):
    """A cat ear of scrollwork at a top corner of the dome: a dark plate in an iron frame, a rusty spiral on it."""
    O = L.c + (sx * L.top * 0.74, 0.0, z0 - L.c[2] + 0.012 * s)
    tilt = math.radians(12)
    ex2 = np.array([sx, 0.0, 0.0])                                # +a runs outward on both sides
    ez = unit(sx * math.sin(tilt), 0, math.cos(tilt))             # the ear leans a little outward
    pl = [(a * s, b * s) for a, b in [(-0.036, 0.0), (0.04, 0.0), (0.042, 0.03), (0.035, 0.07), (0.016, 0.112),
                                       (0.004, 0.126), (-0.008, 0.108), (-0.022, 0.07), (-0.033, 0.032)]]
    def at(a, b):
        return O + a * ex2 + b * ez
    k.add(f"earplate{sx}", slab(pl, O, ex2, ez, 0.007 * s), FILL, bone, fuse=False, surface="metal")
    edge = [at(pl[1][0], pl[1][1] + 0.004 * s)] + [at(a, b) for a, b in pl[2:]] + [at(pl[0][0], pl[0][1] + 0.01 * s)]
    wire(k, f"earedge{sx}", edge, wirer, 0.85 * wirer, IRON, bone)
    sp = spiral(at(0.004 * s * sx, 0.05 * s), ex2, ez, 0.026 * s, 0.006 * s, -math.pi / 2, -1.2 if sx > 0 else 1.2,
                n=18)
    wire(k, f"earcurl{sx}", sp, 0.8 * wirer, 0.65 * wirer, RUST, bone)


def eye(k, L, state, s):
    """The flame's heart on the front pane as one glowing eye with a cat's slit, in the game's five states."""
    ec, en = L.face("front", L.c[2] - 0.2 * L.hh - 0.012 * s)
    half = (0.026 * s, 0.028 * s)
    def opened(u, v):
        r = np.hypot(u, v)
        c = np.tile(srgb(EYEWHITE), (len(u), 1))
        c[r > 0.8] = srgb(EYERIM)
        return c
    look = eye_look(state, opened, srgb(FLAMEMID), srgb(INK), line=0.17)
    k.decal(ec, en, half, look, up=(0, 0, 1), eps=0.0034 * s, rings=20, segs=56, surface="plastic")
    if state in ("Open", "Fierce"):
        dz = -0.006 * s if state == "Fierce" else 0.0
        hv = 0.012 * s if state == "Fierce" else 0.0175 * s
        pc, pn = L.face("front", ec[2] + dz)
        k.decal(pc, pn, (0.0062 * s, hv), PUPIL, up=(0, 0, 1), eps=0.0048 * s, rings=8, segs=40, surface="plastic")


LAMP = Lantern((0, 0, 0.356), 0.085, 0.066, 0.106)


def body(k):
    L = LAMP
    lantern(k, L, "body", 1.0, ears="ear{s}")
    # the bracket under the tray: a short post with a curl either side
    for sx in (1, -1):
        pts = spiral((sx * 0.026, -0.004, 0.205), (sx, 0, 0), (0, 0, 1), 0.018, 0.005, math.pi * 0.95 if sx > 0 else
                     math.pi * 0.05, -1.1 * sx, n=16)
        pts = [np.array((sx * 0.006, -0.004, 0.222))] + pts[1:]
        wire(k, f"bracket{sx}", pts, 0.0085, 0.007, RUST, "body")
    # the leg: one thin iron post, tapering, a little forward at its foot
    k.add("leg", tube([(0, 0, 0.3), (0, -0.002, 0.225), (0.002, -0.008, 0.17), (0.006, -0.014, 0.1),
                       (0.008, -0.018, 0.045)], [0.024, 0.017, 0.0135, 0.0115, 0.0125]), IRON, "legR",
          surface="metal")
    # the foot: a small curled foot with three knobs
    k.add("foot", ell((0.008, -0.024, 0.017), (0.027, 0.035, 0.017)), IRON, "legR", surface="metal")
    for i, dx in enumerate((-0.016, 0.0, 0.016)):
        k.add(f"toe{i}", ell((0.008 + dx, -0.05 + 0.006 * abs(dx) / 0.016, 0.011), (0.011, 0.012, 0.011)), IRON,
              "legR", surface="metal")
    for sx in (1, -1):
        pts = spiral((0.008 + sx * 0.03, -0.022, 0.034), (sx, 0, 0), (0, 0, 1), 0.016, 0.004,
                     math.pi if sx > 0 else 0.0, -1.0 * sx, n=14)
        pts = [np.array((0.008 + sx * 0.012, -0.022, 0.04))] + pts
        wire(k, f"footcurl{sx}", pts, 0.0085, 0.006, RUST, "legR")
    # the tail: from the lantern's foot back and out to +X, into a spiral facing the cameras
    d = unit(math.sin(math.radians(35)), math.cos(math.radians(35)), 0)
    C = np.array((0, 0.05, 0.262)) + d * 0.105
    sp = spiral(C, d, (0, 0, 1), 0.056, 0.012, -math.pi / 2, 1.35, n=34, tight=True)
    stem = [np.array((0, 0.035, 0.24)), np.array((0, 0.05, 0.226)) + d * 0.04]
    wire(k, "tail", stem + sp, 0.012, 0.0085, IRON, "tail")
    # a curl leaf where the tail leaves the lantern
    wire(k, "tailcurl", spiral(np.array((0, 0.05, 0.238)) + d * 0.03 + (0, 0, 0.02), d, (0, 0, 1), 0.016, 0.004,
                              math.pi * 1.4, -1.0, n=14), 0.0085, 0.006, RUST, "tail")
    # streaks of light on the glass, high on the front pane's -X side and on the +X pane
    streak = polygon([(-1, -0.55), (-0.45, -1), (1, 0.55), (0.45, 1)])
    for side, x in (("front", -0.04), ("+x", 0.035)):
        pc, pn = L.face(side, L.c[2] + 0.055, x)
        k.decal(pc, pn, (0.016, 0.032), STREAK, eps=0.0022, outline=streak, rings=8, segs=48, surface="plastic")


def felinarel(src, out):
    k = Kit(src, coat="metal")
    body(k)
    k.build(voxel=0.0045, smooth=3, band=0.005, wband=0.03)
    k.eye_states(lambda st: eye(k, LAMP, st, 1.0))
    k.export(out)


if __name__ == "__main__":
    felinarel(*args())
