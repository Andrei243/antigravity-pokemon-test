# Serpel sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/serpel.py -- <the export's Serpel.glb> <out.glb>
# Carpathia No. 10170, the dice snake (CP-dex-3b-river-and-caves-more.md, 170). From its picture: a slim olive-green
# snake lying in broad open loops, its neck rising in an S out of the loop to a narrow head held level; dark squares
# (the dice snake's checks) in staggered rows down its whole back and on the crown; a pale cream-yellow belly showing
# up the front of the neck and along the underside of the loops; a round dark eye with a round pupil and a white glint,
# no brow; a closed mouth over a pale lower jaw; a dark forked tongue flicking down from the snout. And what the brief
# does not say: fins of pale cyan, as if of water: two pointed fins on the back of the head, a low frill down the back
# of the neck and over the top of the rear loop, a small fin at the tail's end. The picture's splash and droplets at the
# tail are drawn effects and are left out.
# The export has no sculptor in the game: a generated serpent on body and tail (-0.149, 0.186, 0.094), seg1
# (-0.124, -0.123, 0.09), seg2 (0.205, -0.032, 0.087), seg3 (0.082, -0.18, 0.318) up the neck, head (0, -0.22, 0.437).
# The body is laid as ekans.py's (its Line and belly, imported) through that chain: the tail leaving at the body's
# joint behind on the left and curling back to the right, the loop round the left, the front and the right, the neck
# rising from the loop's right side over its open middle. Written to be grown from (serpoaica.py imports it with
# sibling("serpel")): the checks, the fins, the eyes and the tongue are functions taking their sizes.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, slab, outward, srgb, inside, smoothstep, unit, eye_look, args, sibling

ek = sibling("ekans")

# --- the line's palette (sampled from the pictures) ------------------------------------------------------------------
OLIVE = "#7C8A3E"          # the coat
CHECK = "#2C3219"          # the dark squares
BELLY = "#DCD69A"          # the pale belly, the lower jaw
FIN = "#A6D2CC"            # the fins of water
FIN_DARK = "#6EA8A6"
TONGUE = "#4A3A40"
IRIS = srgb("#55533F")
INK = srgb("#14160E")


# --- where a point lies round the line --------------------------------------------------------------------------------
def around(line, Q):
    """For points Q: the nearest sample, the arc length, the signed angle from the top (positive toward the side to
    the line's right) and the line's radius there."""
    j = line.near(Q)
    rad = Q - line.C[j]
    t = (rad * line.T[j]).sum(1)
    rad = rad - line.T[j] * t[:, None]
    rad /= np.linalg.norm(rad, axis=1, keepdims=True) + 1e-9
    b = line.bel[j]
    side = np.cross(line.T[j], b)
    a = np.arctan2((rad * side).sum(1), -(rad * b).sum(1))
    r = np.interp(line.S[j], np.arange(len(line.P)), line.R)
    return j, line.cum[j] + t, a, r


def checks(line, s0, s1, every, size, rows=(-0.8, 0.0, 0.8), phases=(0.0, 0.5, 0.0)):
    """The dice snake's squares: rows down the back at angles from the top, staggered along the arc length, each a
    soft rounded square `size` across."""
    def mask(Q):
        j, s, a, r = around(line, Q)
        m = np.zeros(len(Q))
        for row, ph in zip(rows, phases):
            f = s / every - ph
            ds = (f - np.round(f)) * every
            da = (a - row) * r
            d = (np.abs(ds) ** 4 + np.abs(da) ** 4) ** 0.25 - size / 2
            m = np.maximum(m, inside(d, 0.002))
        return m * (line.S[j] > s0) * (line.S[j] < s1)
    return mask


# --- the fins of water: solid pointed plates, leaned toward +X so the front camera sees their faces -----------------
def frill(k, line, s0, s1, step, height, bone_of, colour, thick, lean=0.75, name="frill"):
    """A frill of overlapping pointed fins along the line's back between its parameters s0 and s1."""
    i = 0
    for s in np.arange(s0, s1, step):
        p, T, r = line.at(s)
        j = int(np.argmin(np.abs(line.S - s)))
        b = line.bel[j]
        side = np.cross(T, b)
        if side[0] < 0:
            side = -side
        out = unit(*(-b + lean * side))
        h = height * (0.75 + 0.25 * math.sin(i * 2.1))
        outline = [(-0.6 * h, -0.25 * h), (0.55 * h, -0.25 * h), (0.25 * h, 0.35 * h), (-0.05 * h, 1.0 * h),
                   (-0.35 * h, 0.55 * h)]
        k.add(f"{name}{i}", slab(outline, p + out * r * 0.7, -T, out, thick), colour if i % 3 else FIN_DARK,
              bone_of(s), fuse=False)
        i += 1


def head_fins(k, base, scale, colour, bone="head", points=3):
    """Two pointed fins on the back of the head, leaning up, back and out (mirrored)."""
    if points == 3:
        outline = [(-0.03, 0.0), (-0.024, 0.04), (-0.005, 0.026), (0.008, 0.07), (0.02, 0.03), (0.04, 0.05),
                   (0.045, 0.0)]
    else:
        outline = [(-0.035, 0.0), (-0.03, 0.05), (-0.01, 0.03), (0.0, 0.085), (0.016, 0.042), (0.03, 0.105),
                   (0.042, 0.048), (0.062, 0.075), (0.065, 0.0)]
    outline = [(a * scale, b * scale) for a, b in outline]
    ex = unit(0.0, 1.0, 0.25)
    ez = unit(0.55, 0.25, 1.0)
    k.add("headfin", slab(outline, base, ex, ez, 0.012 * scale / 1.0), colour, bone, fuse=False, mirror=True)


def tail_fin(k, line, s, size, colour, bone, thick):
    """A small fan at the tail's end, in a plane leaned toward +X."""
    p, T, r = line.at(s)
    up = unit(0.6, 0.0, 1.0)
    outline = [(0.0, -0.3 * size), (0.6 * size, -0.6 * size), (0.45 * size, -0.1 * size), (1.0 * size, 0.1 * size),
               (0.45 * size, 0.25 * size), (0.65 * size, 0.7 * size), (0.0, 0.35 * size)]
    k.add("tailfin", slab(outline, p - T * 0.01 + up * 0.3 * size, -T, up, thick), colour, bone, fuse=False)


# --- the eyes: round, dark, a round pupil and a white glint ------------------------------------------------------------
def round_eye(iris=IRIS, ink=INK, pupil=0.42, rim=0.86):
    def look(u, v):
        c = np.tile(iris, (len(u), 1))
        c[u * u + v * v > rim * rim] = ink
        c[(u / pupil) ** 2 + (v / pupil) ** 2 < 1] = ink
        c[((u + 0.36) / 0.17) ** 2 + ((v - 0.36) / 0.17) ** 2 < 1] = (1.0, 1.0, 1.0)
        return c
    return look


def lay_round_eyes(k, E, de, half, lid, ink=INK):
    look = round_eye()
    lid = srgb(lid) if isinstance(lid, str) else lid
    def lay(state):
        k.decal(E, de, half, eye_look(state, look, lid, ink, line=0.18), eps=0.004 * half[0] / 0.02, rings=20, segs=56,
                mirror=True)
    return lay


def forked_tongue(k, base, d, length, radius, colour, bone="head"):
    """A dark forked tongue from base along d, splitting into two prongs at two thirds of its length."""
    d = unit(*d)
    mid = np.array(base, float) + d * length * 0.6
    k.add("tongue", outward(tube([base, (np.array(base) + mid) / 2, mid], [radius, radius, radius * 0.9], seg=12)),
          colour, bone, fuse=False)
    for s, sd in ((1, "R"), (-1, "L")):
        tip = mid + d * length * 0.4 + np.array([0.35 * length * s, 0, 0]) * 0.5
        k.add(f"prong{sd}", outward(tube([mid, (mid + tip) / 2, tip], [radius * 0.9, radius * 0.75, radius * 0.5],
                                         seg=10)), colour, bone, fuse=False)


# --- Serpel ------------------------------------------------------------------------------------------------------------
LINE = [(0.2, 0.37, 0.024), (0.1, 0.41, 0.028), (-0.02, 0.38, 0.034), (-0.12, 0.29, 0.042), (-0.17, 0.17, 0.047),
        (-0.205, 0.04, 0.051), (-0.17, -0.09, 0.052), (-0.07, -0.19, 0.052), (0.07, -0.21, 0.052),
        (0.19, -0.14, 0.052), (0.24, -0.03, 0.05), (0.21, 0.07, 0.062), (0.15, 0.06, 0.135), (0.105, 0.0, 0.225), (0.09, -0.075, 0.315),
        (0.065, -0.145, 0.385), (0.03, -0.2, 0.432), (0.0, -0.235, 0.458)]
RADS = [0.013, 0.023, 0.032, 0.04, 0.046, 0.05, 0.051, 0.051, 0.051, 0.051, 0.05, 0.049, 0.047, 0.045, 0.043,
        0.042, 0.041, 0.041]
BONES = ["tail", "tail", "tail", "tail", "body", "seg1", "seg1", "seg1", "seg2", "seg2", "seg2", "seg2", "seg2", "seg3",
         "seg3", "seg3", "head"]
HC = np.array([0.0, -0.315, 0.482])          # the head's middle
HS = 1.38


def bone_at(bones):
    return lambda s: bones[min(max(int(s), 0), len(bones) - 1)]


def serpel_head(k, hc, hs):
    """A narrow oval head, a little narrower at the snout, the lower jaw pale."""
    def hp(p):
        return hc + np.array(p, float) * hs
    def snout(V):
        V = V.copy()
        t = np.clip(-V[:, 1], 0, 1)
        V[:, 0] *= 1 - 0.3 * t
        V[:, 2] *= 1 - 0.18 * t
        return V
    k.add("skull", ell(hp((0, -0.005, 0.004)), np.array((0.05, 0.078, 0.036)) * hs, deform=snout), OLIVE, "head")
    k.add("jaws", ell(hp((0, 0.03, -0.006)), np.array((0.054, 0.05, 0.04)) * hs), OLIVE, "head")
    k.add("chin", ell(hp((0, -0.012, -0.02)), np.array((0.042, 0.07, 0.022)) * hs, deform=snout), BELLY, "head")
    lip = hp((0, 0, -0.008))[2]
    k.paint(lambda P: inside(P[:, 2] - lip, 0.0018) * inside(np.linalg.norm(P - hc, axis=1) - 0.1 * hs, 0.004)
            * (P[:, 1] < hc[1] + 0.05 * hs), BELLY, on=["skull", "jaws", "chin"])
    # dark spots on the crown, as the back's checks
    def crown(P):
        q = (P - hc) / hs
        m = np.zeros(len(P))
        for x, y in ((0.0, 0.03), (0.024, 0.0), (-0.024, 0.0), (0.0, -0.03), (0.03, 0.045), (-0.03, 0.045)):
            d = (np.abs(q[:, 0] - x) ** 4 + np.abs(q[:, 1] - y) ** 4) ** 0.25 - 0.0085
            m = np.maximum(m, inside(d, 0.0015))
        return m * (q[:, 2] > 0.016)
    k.paint(crown, CHECK, on=["skull", "jaws"])
    return hp


def serpel(src, out):
    k = Kit(src, coat="scales")
    line = ek.Line(LINE, RADS, rise=(0.1, 0.2))
    line.tubes(k, BONES, OLIVE)
    k.add("nape", tube([LINE[-2], LINE[-1], HC + (0, 0.045, -0.005)], [0.041, 0.041, 0.041]), OLIVE, "head")
    hp = serpel_head(k, HC, HS)

    n = len(LINE) - 1
    k.paint(ek.belly(line, 0.6, n - 0.6, width=0.45, edge=0.004), BELLY, on=["seg", "nape"])
    k.paint(checks(line, 0.4, n - 0.3, 0.062, 0.024), CHECK, on=["seg", "nape"])

    # the fins of water
    head_fins(k, hp((0.028, 0.03, 0.02)), 0.95, FIN)
    frill(k, line, 12.2, 16.0, 0.26, 0.05, bone_at(BONES), FIN, 0.013)       # down the back of the neck
    frill(k, line, 3.0, 5.2, 0.28, 0.042, bone_at(BONES), FIN, 0.013, name="rear")  # over the rear loop
    tail_fin(k, line, 0.15, 0.07, FIN, "tail", 0.012)

    forked_tongue(k, hp((0, -0.075, -0.01)), (0, -0.55, -1.0), 0.05, 0.0088, TONGUE)

    E = hp((0.034, -0.025, 0.012))
    lay = lay_round_eyes(k, E, unit(0.8, -0.5, 0.32), (0.019, 0.019), OLIVE)
    k.build(voxel=0.0055, smooth=4, band=0.006, wband=0.05)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    serpel(*args())
