# Calyrex's Ice Rider sculpted on the skeleton and clips of the game's own export of the form (sculptkit.py):
#   blender --background --factory-startup --python sculpts/calyrexice.py -- <the export's Calyrex-Ice.glb> <out.glb>
#
# A rider: the form's skeleton is Glastrier's to the digit and has no bone for Calyrex, so the horse IS glastrier.py's
# model, built by its own function, and Calyrex sits on its back, built by calyrex.py's own function through a seat
# that scales, leans and lifts everything it is handed and puts it on the horse's body bone (riding(), below). The
# rider is a mesh of its own beside the horse's (its own finer voxel: it is drawn at 0.68 of its size), and the eyes'
# five states lay both pairs, the horse's on the horse and the king's on the king, cast on the two surfaces together.
# Neither script is touched: glastrier.py and calyrex.py build as ever. calyrexshadow.py rides Spectrier the same way.
#
# From the two pictures, largest mass first (shares of the form's height; the pictures', then this build's):
#   1. Glastrier whole (the pictures rear it; the skeleton stands it, and it stands);
#   2. Calyrex's bulb over the horse's back, 0.3 of the height across (0.34 in both pictures, against the trunk's
#      length 0.7 of it; 0.37 here) and lighter, a clear teal, than the base's dark green;
#   3. a fan of long feathers spreading back from the king's waist over the horse's back, its skirt of leaves become
#      a cape: pale lavender white, their tips deep blue, as long as the bulb is wide (0.35 of the height; 0.3 here),
#      raised in a V so both cameras see their faces;
#   4. the reins, one dark blue cord from each corner of the horse's mouth along its neck to the king's hands;
#   5. the king's thin pale legs astride, down the horse's flanks to points (in place of the base's hanging legs).
# Kept of the base to the digit: the face, the eyes and their five states, the cap, the four sepals, the collar of
# beads, the body and arms. Left out: the base's skirt of leaves (the cape is it) and its legs.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, tube, slab, unit, srgb, args, sibling

# sibling("glastrier_first") and sibling("calyrex_first") are the two scripts run (inside riding())

BULB_RIDING = "#2A8A76"                 # the riding forms' bulb, a clear teal (the base's is "#215E4C")
FEATHER, FEATHER_TIP = "#E8E6F2", "#2C3C9C"
REIN = "#22309E"
PALE = "#EDEBE4"

HIPS = np.array([0.0, 0.0, 0.415])        # calyrex.py's hips, the seat's pivot
WAIST = np.array([0.0, 0.025, 0.47])      # where its skirt grew, the cape's root
HAND = np.array([0.078, -0.093, 0.478])   # its right hand (the left is the mirror)


def rot_x(deg):
    a = math.radians(deg)
    return np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])


def leaf_outline(L, W, n=12, tip=0.35):
    t = np.linspace(0, 1, n)
    w = W * np.sin(np.pi * np.clip(t * 0.92 + 0.04, 0, 1)) ** 0.7 * (1 - tip * t)
    return [(L * a, b) for a, b in zip(t, w)] + [(L * a, -b) for a, b in zip(t[::-1][1:-1], w[::-1][1:-1])]


def riding(horse, horse_fn, src, out, scale, seat, lean, own, recolor=None, skip=("leaf", "leg"), coarse=1.3):
    """
    Builds the script `horse`'s model by its own function, and on its first build, after the horse's body, the
    rider calyrex.py by its own function through a seat: every part, paint and patch of the rider scaled by `scale`,
    leaned forward by `lean` degrees about its hips, its hips put at `seat`, on the horse's body bone, its colours
    swapped by `recolor`, the parts whose names begin with one of `skip` left out. own(seat, host, T) adds the
    form's own pieces (T maps the rider's space to the form's) just before the rider is built. The rider is a mesh
    of its own ("rider"); the eyes' states lay the horse's and the rider's eyes together.
    """
    hm = sibling(horse)
    rm = sibling("calyrex_first")
    s = float(scale)
    R = rot_x(lean)
    M = R * s
    o = np.array(seat, float) - M @ HIPS
    Minv = np.linalg.inv(M)
    table = {a.upper(): b for a, b in (recolor or {}).items()}

    def T(p):
        return M @ np.asarray(p, float) + o

    class Seat:
        """What calyrex.py takes for its Kit: forwards everything to the horse's kit, moved onto the seat."""
        def __init__(self, host):
            self.host, self.built, self.lay = host, False, None

        def __call__(self, *a, **kw):        # calyrex.py's Kit(src, coat=...)
            return self

        def add(self, name, shape, color, bone, fuse=True, mirror=False, glow=None, surface=None, carve=False):
            if any(name.startswith(x) for x in skip):
                return
            V, F = shape
            V = np.asarray(V, float) @ M.T + o
            if isinstance(color, str):
                color = table.get(color.upper(), color)
            Kit.add(self.host, name, (V, F), color, "body", fuse=fuse, mirror=mirror, glow=glow, surface=surface,
                    carve=carve)

        def paint(self, mask, color, on=None):
            Kit.paint(self.host, lambda P, m=mask: m((P - o) @ Minv.T), color, on=on)

        def decal(self, center, normal, half, color, up=(0, 0, 1), eps=0.004, outline=None, rings=14, segs=44,
                  surface=None, mirror=False, flip=False, mirror_outline=False):
            Kit.decal(self.host, T(center), R @ np.asarray(normal, float), (half[0] * s, half[1] * s), color,
                      up=R @ np.asarray(up, float), eps=eps * s + 0.0006, outline=outline, rings=rings, segs=segs,
                      surface=surface, mirror=mirror, flip=flip, mirror_outline=mirror_outline)

        def build(self, voxel=0.008, smooth=4, band=0.012, wband=0.07, name=None, props=None, cut=None, surface=None):
            if self.built:
                return None
            self.built = True
            if own:
                own(self, self.host, T)
            return Kit.build(self.host, voxel=voxel * s * coarse, smooth=smooth, band=band * s, wband=wband * s,
                             name="rider")

        def eye_states(self, lay, surface=None):
            self.lay = lay

        def export(self, out_):
            pass

    class Ridden(Kit):
        def build(self, voxel=0.008, smooth=4, band=0.012, wband=0.07, name=None, props=None, cut=None, surface=None):
            if name is not None or getattr(self, "seat", None) is not None:
                return Kit.build(self, voxel=voxel, smooth=smooth, band=band, wband=wband, name=name, props=props,
                                 cut=cut, surface=surface)
            ob = Kit.build(self, voxel=voxel, smooth=smooth, band=band, wband=wband, props=props, cut=cut,
                           surface=surface)
            self.seat = Seat(self)
            rm.Kit = self.seat
            rm.calyrex(src, out)
            return ob

        def eye_states(self, lay, surface=None):
            # The two pairs are cast on the horse's surface and the rider's together, each finding its own
            P1, F1, W1 = self.surfaces[self.name]
            P2, F2, W2 = self.surfaces["rider"]
            n = len(P1)
            self.surfaces["horse+rider"] = (np.vstack([P1, P2]), list(F1) + [[i + n for i in f] for f in F2],
                                            np.vstack([W1, W2]))
            rider_lay = self.seat.lay

            def both(state):
                lay(state)
                rider_lay(state)
            Kit.eye_states(self, both, surface="horse+rider")

    hm.Kit = Ridden
    getattr(hm, horse_fn)(src, out)


def cape(seat, T, n=4, length=(0.3, 0.33, 0.31, 0.26), spread=(10, 28, 48, 70), drop=(18, 14, 12, 14), dihedral=30,
         width=0.058):
    """The cape: long feathers fanning back from the king's waist over the horse's back, each side a V rising
    outward, pale with deep blue tips and fringe (a blue plate with a thicker pale one over all but its tip)."""
    root0 = T(WAIST)
    for side, sd in ((1, "R"), (-1, "L")):
        for i in range(n):
            az, el = math.radians(spread[i]), math.radians(drop[i])
            d = unit(side * math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), -math.sin(el))
            across = np.cross((0, 0, 1.0), d)
            across /= np.linalg.norm(across)
            if across[0] * side < 0:
                across = -across
            ez = across * math.cos(math.radians(dihedral)) + np.array([0, 0, 1.0]) * math.sin(math.radians(dihedral))
            ez /= np.linalg.norm(ez)
            ez = ez - d * (ez @ d)
            ez /= np.linalg.norm(ez)
            root = root0 + d * 0.01 + np.array([side * 0.012, 0, 0.004 * i])
            L = length[i]
            Kit.add(seat.host, f"feather{i}{sd}", slab(leaf_outline(L, width, tip=0.45), root, d, ez, 0.014),
                    FEATHER_TIP, "body", fuse=False, surface="hair")
            Kit.add(seat.host, f"featherpale{i}{sd}", slab(leaf_outline(L * 0.74, width * 0.8, tip=0.2), root, d, ez,
                                                          0.022), FEATHER, "body", fuse=False, surface="hair")


def legs_astride(seat, T, path, r0=0.018, r1=0.016):
    """The king's thin pale legs astride, down the horse's flanks to points (path for the +X leg, in the form's
    space; the -X one is its mirror)."""
    radii = list(np.linspace(r0, r1, len(path)))
    for side, sd in ((1, "R"), (-1, "L")):
        P = [T(HIPS + np.array([0.026 * side, 0.0, 0.0]))] + \
            [np.array(p, float) * np.array([side, 1, 1.0]) for p in path[1:]]
        Kit.add(seat.host, f"thigh{sd}", tube(P, radii, seg=14), PALE, "body", surface="skin")


def reins(seat, T, bit, along, bone="head", r=0.016):
    """A dark blue cord from each corner of the horse's mouth (bit, for +X) through `along` to the king's hand."""
    for side, sd in ((1, "R"), (-1, "L")):
        m = np.array([side, 1, 1.0])
        hand = T(HAND * m)
        P = [np.array(bit, float) * m] + [np.array(p, float) * m for p in along] + [hand]
        Kit.add(seat.host, f"rein{sd}", tube(P, [r] * len(P), seg=12), REIN, bone, fuse=False, surface="leather")


def own_ice(seat, host, T):
    cape(seat, T)
    legs_astride(seat, T, [None, (0.1, -0.005, 0.632), (0.158, -0.01, 0.55), (0.163, -0.02, 0.45),
                           (0.152, -0.025, 0.372)])
    reins(seat, T, (0.05, -0.515, 0.548), [(0.095, -0.43, 0.565), (0.118, -0.31, 0.6), (0.122, -0.19, 0.64),
                                            (0.085, -0.1, 0.69)])


def calyrexice(src, out):
    riding("glastrier", "glastrier", src, out, 0.68, (0.0, 0.035, 0.68), 0.0, own_ice,
           recolor={"#215E4C": BULB_RIDING})


if __name__ == "__main__":
    calyrexice(*args())
