# Cinderace's Gigantamax form sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cinderacegmax.py -- <the export's Cinderace-Gmax.glb> <out.glb>
#
# The form's skeleton is Cinderace's own scaled by 0.42 and lifted 0.6 (the game's sculptor: head 0.66 -> 0.877, arms
# 0.62 -> 0.86, legs 0.42 -> 0.776, to the digit), with no tail bone. So the rider IS cinderace.py's model, built by its
# own function through a kit that scales and lifts everything it is handed (ride(), below; inteleongmax.py rides the
# same way): the same face, eyes, crest, tufts, collar, shorts and feet, at the bones' own size. Its upright ears are
# left out: in the pictures they stream back off the head as one long white banner with feathered tips.
#
# From the two pictures, largest mass first (shares of the whole height; the picture's, then this build's):
#   1. the ball of fire it stands on: as wide as 0.75 of the height (0.75; 0.74), as tall as 0.6 of it (0.75 with its
#      flames, the rider being twice the picture's size on its bones; 0.6), glowing in bands, yellow over its upper
#      front, orange about its middle, red-orange under and behind; two great pale windows on its front (the larger
#      on the +X side, toward the front camera) and a small one and a sliver on the -X side; a crown of flame tongues
#      licking up all round its top to the rider's knees, swept back and up, and flames trailing off its +X side;
#   2. the rider standing on top (0.23; 0.4: the bones' size);
#   3. the ears streaming back and down to +X as a white banner with three feathered points (0.5 long; 0.46);
#   4. two wisps of red cloud about the head, one beside it on -X, one behind it (the kit's, on the head bone).
# Built for the back camera: a third window on the ball's far side, the red-orange back band and the crown's flames,
# which stand all round.
# Left out (drawn effects, no part of the creature): the sparks and embers flying free.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, lathe, flame, slab, on_ell, axes, outward, unit, max_cloud, MAX_RED, args, sibling)


def ride(base, function, src, out, scale, lift, own=None, skip=(), bones=None, coarse=1.0):
    """
    Builds the script `base`'s model by its own `function(src, out)` through a kit that scales every part, paint and
    patch it is handed by `scale` about the origin and lifts them by `lift`: a Gigantamax rider whose skeleton is its
    base's scaled. own(k) adds the form's own pieces, in the form's own space, just before the body is built. Parts
    named in skip are left out; bones maps a bone the form's skeleton lacks to one it has; voxel scales the base's
    voxel beyond the scale itself.
    """
    module = sibling(base)
    o = np.array([0.0, 0.0, lift])
    s = float(scale)
    remap = bones or {}

    class Rider(Kit):
        def add(self, name, shape, color, bone, fuse=True, mirror=False, glow=None, surface=None, carve=False):
            if not getattr(self, "raw", False):
                if name in skip:
                    return
                V, F = shape
                shape = (np.asarray(V, float) * s + o, F)
                bone = remap.get(bone, bone)
            Kit.add(self, name, shape, color, bone, fuse=fuse, mirror=mirror, glow=glow, surface=surface, carve=carve)

        def paint(self, mask, color, on=None):
            if not getattr(self, "raw", False):
                mask = (lambda P, m=mask: m((P - o) / s))
            Kit.paint(self, mask, color, on=on)

        def decal(self, center, normal, half, color, up=(0, 0, 1), eps=0.004, outline=None, rings=14, segs=44,
                  surface=None, mirror=False, flip=False, mirror_outline=False):
            if not getattr(self, "raw", False):
                center = np.asarray(center, float) * s + o
                half = (half[0] * s, half[1] * s)
                eps = eps * s + 0.0006            # the lifts keep their order and stay clear of the skin
            Kit.decal(self, center, normal, half, color, up=up, eps=eps, outline=outline, rings=rings, segs=segs,
                      surface=surface, mirror=mirror, flip=flip, mirror_outline=mirror_outline)

        def build(self, voxel=0.008, smooth=4, band=0.012, wband=0.07, name=None, props=None, cut=None, surface=None):
            if name is None and not getattr(self, "built", False):
                self.built = True
                if own:
                    self.raw = True
                    own(self)
                    self.raw = False
                return Kit.build(self, voxel=voxel * s * coarse, smooth=smooth, band=band * s, wband=wband * s,
                                 props=props, cut=cut, surface=surface)
            return Kit.build(self, voxel=voxel, smooth=smooth, band=band, wband=wband, name=name, props=props,
                             cut=cut, surface=surface)

    module.Kit = Rider
    getattr(module, function)(src, out)


# --- the form's own pieces --------------------------------------------------------------------------------------------
S, LIFT = 0.42, 0.6
WHITE = "#F6F4F0"
YELLOW, ORANGE, EMBER = "#FFCB36", "#FA962A", "#EC5E26"
FLAME_O, FLAME_Y, PALE = "#F77426", "#FFC23A", "#FFF6CC"

BALL_C = np.array([0.0, 0.0, 0.302])
BALL_R = np.array([0.302, 0.302, 0.302])      # a round ball, its top under the rider's soles (0.602)
AXIS = unit(0.15, -0.7, 0.7)                     # the yellow heart of it faces the front and the sky


def band(t0, t1, grow=1.0):
    """A band of the ball between two angles from its axis (degrees): a closed solid of turning, stretched to the
    ball's radii."""
    ts = np.radians(np.linspace(t0, t1, 18))
    prof = [(0.0, math.cos(ts[0]))] + [(math.sin(t) * grow, math.cos(t) * grow) for t in ts] + [(0.0, math.cos(ts[-1]))]
    if t0 <= 0:
        prof = prof[1:]
    if t1 >= 180:
        prof = prof[:-1]
    V, F = lathe((0, 0, 0), AXIS, prof, seg=56)
    return outward((V * BALL_R + BALL_C, F))


def window(d, half_angle, squash, grow=1.012, axis_up=(0, 0, 1)):
    """A pale window lying on the ball: a cap of it about the direction d, its outline squashed across to an oval."""
    d = unit(*d)
    V, F = lathe((0, 0, 0), d, [(0.0, 1.0)] + [(math.sin(t), math.cos(t)) for t in
                                                 np.radians(np.linspace(4, half_angle, 7))]
                 + [(0.0, math.cos(math.radians(half_angle)))], seg=40)
    up = np.array(axis_up, float); up = up - d * (up @ d); up /= np.linalg.norm(up)
    side = np.cross(up, d)
    a = V @ d; u = V @ side; w = V @ up
    rim = np.hypot(u, w) > 1e-6                       # the points off the axis go back onto the sphere
    V = np.outer(a, d) + np.outer(u * squash, side) + np.outer(w, up)
    V[rim] /= np.linalg.norm(V[rim], axis=1, keepdims=True)
    V = V * grow
    return outward((V * BALL_R + BALL_C, F))


def fire(k):
    """The ball of fire: three glowing bands, the windows, the crown of flames and the flames trailing off +X."""
    for name, t0, t1, col, g in (("ballheart", 0, 62, YELLOW, 1.006), ("ballmid", 58, 112, ORANGE, 1.003),
                                 ("ballback", 108, 180, EMBER, 1.0)):
        k.add(name, band(t0, t1, g), col, "body", fuse=False, glow=col, surface="skin")
    for i, (d, ang, sq) in enumerate((((0.3, -0.82, 0.45), 21, 0.72), ((-0.5, -0.82, 0.2), 10, 0.62),
                                      ((-0.93, -0.33, 0.08), 7, 0.4), ((-0.25, 0.85, 0.35), 16, 0.72))):
        k.add(f"window{i}", window(d, ang, sq, grow=1.016 + 0.002 * i), PALE, "body", fuse=False, glow=PALE,
              surface="skin")
    # The fire licks up over the ball's top and streams back and up toward +X, the way the ears stream: tongues laid
    # close along the upper surface (their flat side on the ball), longest at the back top, short at the front edge;
    # none below the ball's middle, whose lower half stays a clean round of its bands
    stream = unit(0.6, 0.45, 0.65)
    tongues = []
    for ring, (el, n, phase) in enumerate(((28, 12, 0.0), (48, 10, 0.5), (66, 7, 0.25), (80, 4, 0.0))):
        for i in range(n):
            th = 2 * math.pi * (i + phase) / n
            if el < 40 and math.sin(th) < -0.2:              # the low front stays clear, its windows showing
                continue
            e = math.radians(el + 6 * ((i * 7) % 3 - 1))
            root, nrm = on_ell(BALL_C, BALL_R, (math.cos(th) * math.cos(e), math.sin(th) * math.cos(e), math.sin(e)))
            t = stream - nrm * (stream @ nrm)
            d = unit(*(t + nrm * 0.35)) if np.linalg.norm(t) > 0.15 else unit(*(nrm + stream * 0.5))
            w = 0.5 + 0.5 * float(unit(*root - BALL_C) @ stream)      # 1 at the back top, 0 at the front low
            L = 0.06 + 0.17 * w ** 1.5 + 0.02 * (i % 2)
            W = 0.09 + 0.05 * w
            col = (FLAME_Y, FLAME_O, EMBER)[(i + ring) % 3] if w > 0.35 else FLAME_O
            tongues.append((root - nrm * 0.012, d, L, W, 0.3 if i % 2 else -0.3, col, nrm))
    # the wake: a few long tongues off the +X side and the back, up and away toward +X
    for j, (th, el, L) in enumerate(((10, 30, 0.26), (40, 26, 0.24), (70, 34, 0.22), (-20, 34, 0.18))):
        t_, e = math.radians(th), math.radians(el)
        root, nrm = on_ell(BALL_C, BALL_R, (math.cos(t_) * math.cos(e), math.sin(t_) * math.cos(e), math.sin(e)))
        d = unit(*(stream + nrm * 0.45))
        tongues.append((root - nrm * 0.015, d, L, 0.11, -0.35 if j % 2 else 0.35, FLAME_O if j % 2 else EMBER, nrm))
    for i, (root, d, L, W, lean, col, nrm) in enumerate(tongues):
        k.add(f"flame{i}", flame(root, d, L, W, thick=0.03, lean=lean, face=tuple(nrm * 0.7 + unit(0.52, -0.85, 0.17) * 0.3)),
              col, "body", fuse=False, glow=col, surface="skin")
        if root[1] < -0.05 and L > 0.16:                         # a paler heart on the long ones facing the front
            k.add(f"flameheart{i}", flame(root + nrm * 0.016, d, L * 0.6, W * 0.5, thick=0.012, lean=lean,
                                          face=tuple(nrm * 0.7 + unit(0.52, -0.85, 0.17) * 0.3)),
                  FLAME_Y, "body", fuse=False, glow=FLAME_Y, surface="skin")


def ears(k):
    """The ears streaming back off the head toward +X as one white banner, three feathered points at its end."""
    f = unit(0.52, -0.85, 0.17)
    shape = [(0.0, 0.035), (0.25, 0.07), (0.5, 0.092), (0.72, 0.1), (0.86, 0.088), (0.98, 0.062), (0.89, 0.044),
             (1.0, 0.004), (0.9, -0.012), (0.96, -0.05), (0.83, -0.042), (0.7, -0.052), (0.5, -0.046), (0.25, -0.03),
             (0.0, -0.032)]
    for name, root, tip, scale, back in (("banner", (0.024, 0.006, 0.942), (0.38, 0.15, 0.68), 1.0, 0.0),
                                         ("bannerlow", (-0.02, 0.014, 0.945), (0.34, 0.2, 0.72), 0.86, 0.022)):
        root = np.array(root, float); tip = np.array(tip, float)
        d = tip - root
        L = float(np.linalg.norm(d)); d /= L
        ez = np.cross(f, d); ez /= np.linalg.norm(ez)
        if ez[2] < 0:
            ez = -ez
        nrm = np.cross(d, ez)
        out_ = [(t * L, (y * scale - 0.18 * t * t) * L) for t, y in shape]
        k.add(name, slab(out_, root + nrm * back * (1 if nrm[1] > 0 else -1), d, ez, 0.03), WHITE, "head",
              fuse=False, surface="fur")


def clouds(k):
    """Two wisps, none level with the face (the head's middle at 0, -0.006, 0.913, 0.042 in radius; level with it
    they read as earmuffs): one behind and above the head on the -X side, off the banner's, under the crest's top
    (1.026); one low beside the rider's legs over the ball's back, also on -X."""
    size = 0.041
    for name, pts in (("cloudhigh", [(-0.02, 0.13, 0.975), (-0.08, 0.17, 0.972), (-0.14, 0.17, 0.965),
                                     (-0.19, 0.13, 0.955)]),
                      ("cloudlow", [(-0.12, 0.18, 0.75), (-0.17, 0.14, 0.74), (-0.21, 0.08, 0.73),
                                    (-0.22, 0.02, 0.72)])):
        k.add(name, max_cloud(pts, size), MAX_RED, "head", fuse=False, glow=MAX_RED)


def own(k):
    fire(k)
    ears(k)
    clouds(k)


def cinderacegmax(src, out):
    ride("cinderace", "cinderace", src, out, S, LIFT, own=own, skip=("ear", "earroot"), bones={"tail": "body"},
         coarse=1.15)


if __name__ == "__main__":
    cinderacegmax(*args())
