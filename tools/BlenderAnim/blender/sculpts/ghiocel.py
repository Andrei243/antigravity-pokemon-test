# Ghiocel sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ghiocel.py -- <the export's Ghiocel.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10183-Ghiocel.jpg) and brief (CP-dex-4-folk-and-
# legends.md, "183. Ghiocel: a snowdrop"): a nodding snowdrop. Its head is the flower: a white bell of five long outer
# petals hanging from a green bulb capped with snow, the two front petals parted so that a small pale face looks out
# from inside, shorter inner petals with green marks framing the face; dark brown eyes with a glint, pink cheeks, a
# little smile. The flower hangs from a green stalk that rises from the ground on its +X side and arches over to the
# bulb, snow on the arch's top. A thin green stem under the face is its body, two long slender leaves its arms, and a
# foot of little curled root leaves under each leg.
# The picture draws the leaves crossing in an X; they are carried forward and down from the shoulders here, the +X one
# a little higher, as the picture's long right leaf is.
#
# Written to be grown from (martisoara.py imports it with sibling("ghiocel")): the palette, the petal, the snowdrop,
# the eye and the face's marks are the functions below; the calls that build Ghiocel are under __main__.
#
# Skeleton: root, body (0, 0, 0.28), arm{L,R} (+-0.03, 0, 0.34), head (0, 0.02, 0.48), leg{L,R} (+-0.025, 0, 0.18).
# The flower, its face and the arch's upper half on head; the stem and the arch's foot on body; leaves on the arms;
# the stems under 0.2 and the root leaves on the legs. Export: 0.72 tall.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, srgb, inside, unit, lumpy, eye_look, args, outward

# --- the line's palette -----------------------------------------------------------------------------------------------
PETAL = "#F4F8F6"           # the petals' white, a touch of blue-green as the picture's
PETAL_GREEN = "#6E9E4A"     # the marks on the petals
STEM, STEM_DK = "#6C9A52", "#4E7A3C"
LEAF = "#76A458"
BULB = "#5E9442"
SNOW = "#EAF2F8"
FACE = "#F2EADC"
EYE_IRIS, EYE_PUPIL = srgb("#4A2E26"), srgb("#1C1210")
GLINT = np.array([1.0, 1.0, 1.0])
CHEEK = "#F2A4AC"
MOUTH = "#6A3A30"

# --- Ghiocel's frame ----------------------------------------------------------------------------------------------------
CROWN = np.array([0.0, 0.008, 0.592])        # where the petals hang from
AXIS = unit(0, -0.22, -1)                    # the bell's mouth, nodding a little to the front
FACE_C = np.array([0.0, -0.012, 0.43])
FACE_R = np.array([0.086, 0.076, 0.078])
EYE_HALF = (0.0175, 0.021)


def on_ell(c, r, d):
    """The point of an ellipsoid (centre c, radii r, unturned) along the direction d from its centre, and its normal."""
    d = unit(*d)
    c, r = np.array(c, float), np.array(r, float)
    p = c + d / math.sqrt(((d / r) ** 2).sum())
    n = (p - c) / r ** 2
    return p, n / np.linalg.norm(n)


def bell_frame(axis):
    """Two directions square to the bell's axis: f toward the front (-Y), s toward +X."""
    a = np.array(axis, float)
    f = np.array([0, -1.0, 0]) - a * (a @ np.array([0, -1.0, 0]))
    f /= np.linalg.norm(f)
    s = np.cross(a, f)
    if s[0] < 0:
        s = -s
    return f, s


def petal(k, name, crown, axis, az, spread, length, width, thick, colour, bone, cup=0.4, flare=0.15, mark=None,
          mark_at=0.62, mark_len=0.22, tip=None):
    """
    A snowdrop's petal from the crown, round the bell's axis at az degrees (0 the front, 90 toward +X), spread degrees
    out from the axis: narrow at its root, broad and oval, with a rounded point; wrapped round the bell across its
    width by cup (of its half width) and flared out at its tip by flare (of its length). A loose piece. mark: a green
    lens across it at mark_at of its length (thicker than the petal, so that it shows on both faces); tip: a green tip.
    """
    A = unit(*axis)
    f, s = bell_frame(A)
    r = math.cos(math.radians(az)) * f + math.sin(math.radians(az)) * s
    sp = math.radians(spread)
    dd = math.cos(sp) * A + math.sin(sp) * r
    nn = r - dd * (r @ dd); nn /= np.linalg.norm(nn)
    e = np.cross(nn, dd)
    M = np.stack([dd, e, nn], axis=1)

    def shape(L, W, T, t0=0.0, t1=1.0):
        def f_(V):
            V = V.copy()
            t = (V[:, 0] + 1) / 2
            w = np.clip(np.sqrt(np.clip(t, 0, 1)) * (1 - np.clip(t, 0, 1) ** 2.6) * 1.75, 0.18, None)
            V[:, 1] *= w
            return V
        V, F = ell((0, 0, 0), (1, 1, 1), deform=f_, sub=3)
        t = (V[:, 0] + 1) / 2
        V = V * np.array([L / 2, W, T])
        V[:, 0] += L / 2
        y = V[:, 1] / W
        V[:, 2] += -cup * W * y * y + flare * length * t * t
        return V, F

    V, F = shape(length, width, thick)
    k.add(name, outward((V @ M.T + crown, F)), colour, bone, fuse=False, surface="leaf")
    for (at, ln, wf, key, tag) in ((mark_at, mark_len, 0.78, mark, "mark"), (0.9, 0.16, 0.42, tip, "tip")):
        if key is None:
            continue
        # A lens on the petal's own midline, a little thicker than it
        x0 = at * length
        tt = at
        wloc = width * max(0.18, math.sqrt(tt) * (1 - tt ** 2.6) * 1.75) * wf
        V2, F2 = ell((0, 0, 0), (ln * length / 2, wloc, thick * 1.35), sub=3)
        y = V2[:, 1] / max(wloc, 1e-6)
        V2[:, 0] += x0
        t2 = V2[:, 0] / length
        V2[:, 2] += -cup * width * (V2[:, 1] / width) ** 2 + flare * length * t2 * t2
        k.add(name + tag, outward((V2 @ M.T + crown, F2)), key, bone, fuse=False,
              surface="leaf")


def snowdrop(k, prefix, crown, axis, scale, bone, face=False, snow=True, bulb=True):
    """
    A snowdrop: five outer petals and three inner ones hanging from a crown round a bell's axis, a green bulb over the
    crown and a cap of snow on it. face: the two front petals parted, the inner ones framing the face's sides.
    """
    s = scale
    # With a face: seven, the front pair parted at +-44 so that the face shows between them, the back closed
    outer = (180, 130, -130, 84, -84, 44, -44) if face else (180, 108, -108, 36, -36)
    for i, az in enumerate(outer):
        front = face and abs(az) < 60
        back = abs(az) > 120
        petal(k, f"{prefix}petal{i}", crown, axis, az, 36 if front else 31,
              (0.19 if front else 0.24 if back else 0.215) * s,
              (0.05 if front else 0.072) * s, 0.0125 * s, PETAL, bone, cup=0.45, flare=0.07,
              mark=None if front else PETAL_GREEN, mark_at=0.74, mark_len=0.12)
    inner = (96, -96, 155, -155) if face else (0, 72, -72, 144, -144)
    for i, az in enumerate(inner):
        petal(k, f"{prefix}inner{i}", crown - np.array(axis) * 0.02 * s, axis, az, 20, 0.15 * s, 0.05 * s,
              0.0115 * s, PETAL, bone, cup=0.5, flare=0.22, mark=PETAL_GREEN, mark_at=0.78, mark_len=0.2)
    A = unit(*axis)
    if bulb:
        k.add(f"{prefix}bulb", ell(crown - A * 0.034 * s, (0.034 * s, 0.034 * s, 0.038 * s), sub=3), BULB, bone,
              fuse=False, surface="leaf")
    if snow:
        k.add(f"{prefix}snow", outward(ell(crown - A * 0.004 * s, (0.062 * s, 0.06 * s, 0.034 * s),
                                           deform=lumpy(5, 2, 0.16), sub=3)), SNOW, bone, fuse=False,
              surface="plastic")
        k.add(f"{prefix}snowtop", outward(ell(crown - A * 0.072 * s, (0.028 * s, 0.026 * s, 0.014 * s),
                                              deform=lumpy(4, 2, 0.12), sub=3)), SNOW, bone, fuse=False,
              surface="plastic")


def leaf_blade(pts, radii, normal, f=0.32):
    """A long slender leaf: a tube through points, tapering to a point, flattened across its face's normal."""
    return outward(blade(pts, radii, normal, f))


def dark_eye():
    """The line's eye: a dark brown iris, a darker pupil, a white glint up toward the outer corner."""
    def look(u, v):
        c = np.tile(EYE_IRIS, (len(u), 1))
        c[((u + 0.02) / 0.6) ** 2 + ((v + 0.06) / 0.64) ** 2 < 1] = EYE_PUPIL
        c[((u - 0.2) / 0.3) ** 2 + ((v - 0.34) / 0.28) ** 2 < 1] = GLINT
        return c
    return look


def smile_look(colour, ground):
    """A little smile: an arc curving up, in a patch of the face's colour."""
    ink, g = srgb(colour), srgb(ground)
    def look(u, v):
        c = np.tile(g, (len(u), 1))
        c[np.abs(v - (0.62 * u * u - 0.25)) < 0.36] = ink
        return c
    return look


def face_marks(k, fc, fr, cheek=0.62, smile=(0.014, 0.008), open_mouth=False):
    """Pink cheeks under the eyes and the smile, all in every eye state (before build)."""
    for sx in (1, -1):
        p, n = on_ell(fc, fr, (sx * 0.62, -0.75, -0.26))
        k.decal(p, n, (0.016 * fr[0] / 0.08, 0.01 * fr[0] / 0.08), CHEEK, eps=0.0022, rings=8, segs=36)
    p, n = on_ell(fc, fr, (0.0, -1, -0.36))
    if open_mouth:
        k.decal(p, n, (smile[0], smile[1]), open_mouth, eps=0.0022, rings=14, segs=48)
    else:
        k.decal(p, n, smile, smile_look(MOUTH, FACE), eps=0.0022, rings=12, segs=48)


def lay_eyes(k, fc, fr, half, spread=0.4, lift=0.04, lid=FACE):
    look = dark_eye()
    def eyes(state):
        for sx in (1, -1):
            p, n = on_ell(fc, fr, (sx * spread, -0.92, lift))
            f = eye_look(state, look, srgb(lid), EYE_PUPIL, line=0.17)
            lk = f if sx > 0 else (lambda g: (lambda u, v: g(-u, v)))(f)
            k.decal(p, n, half, lk, eps=0.0022, rings=20, segs=56)
    k.eye_states(eyes)


def board(ob):
    V = np.array([v.co[:] for v in ob.data.vertices])
    h, w, l = V[:, 2].max(), np.ptp(V[:, 0]), np.ptp(V[:, 1])
    sq = 1.3 * max(h, 0.85 * max(w, l))
    best = 0
    for deg in (31.5, -31.5, 148.5, -148.5):
        a = math.radians(deg)
        best = max(best, np.ptp(V[:, 0] * math.cos(a) + V[:, 1] * math.sin(a)))
    print("KIT: board: corners %.3f (0.853 w + 0.522 l), shows %.3f, in a square of %.3f: %.2f and %.2f of it"
          % (0.853 * w + 0.522 * l, best, sq, (0.853 * w + 0.522 * l) / sq, best / sq))


def ghiocel(src, dest):
    k = Kit(src, coat="leaf")

    # The face inside the bell, fused, with the stem under it
    k.add("face", ell(FACE_C, FACE_R), FACE, "head", surface="skin")
    k.add("stem", tube([(0, 0.004, 0.17), (0, 0.0, 0.27), (0, -0.006, 0.37)], [0.021, 0.02, 0.019]), STEM, "body")
    for sx in (1, -1):
        k.add(f"shin{'R' if sx > 0 else 'L'}", tube([(sx * 0.008, 0.004, 0.21), (sx * 0.011, 0.0, 0.1),
                                                     (sx * 0.016, -0.004, 0.022)], [0.016, 0.017, 0.019]),
              STEM, f"leg{'R' if sx > 0 else 'L'}")
    # The arching stalk: up from the ground on +X, behind the flower, over to the bulb
    k.add("arch", tube([(0.02, 0.012, 0.06), (0.06, 0.03, 0.2), (0.1, 0.045, 0.36)], [0.016, 0.016, 0.016]), STEM,
          "body")
    k.add("archtop", tube([(0.1, 0.045, 0.36), (0.125, 0.05, 0.5), (0.118, 0.045, 0.62), (0.08, 0.034, 0.684),
                           (0.035, 0.022, 0.676), (0.012, 0.014, 0.64)], [0.016, 0.016, 0.016, 0.016, 0.015, 0.015]),
          STEM, "head")
    k.paint(lambda P: inside(np.linalg.norm((P - FACE_C) / FACE_R, axis=1) - 1.02, 0.004), FACE, on=["face"])

    # The flower
    snowdrop(k, "", CROWN, AXIS, 1.12, "head", face=True)
    # Snow on the arch's top
    k.add("archsnow", outward(ell((0.075, 0.034, 0.7), (0.042, 0.026, 0.016), deform=lumpy(4, 2, 0.14), sub=3)), SNOW,
          "head", fuse=False, surface="plastic")

    # The arms: two long slender leaves, forward and down, the +X one a little higher
    k.add("leafR", leaf_blade([(0.026, -0.004, 0.345), (0.09, -0.04, 0.37), (0.16, -0.07, 0.35), (0.215, -0.08, 0.29)],
                              [0.016, 0.03, 0.024, 0.006], (0.0, 1, 0.35)), LEAF, "armR", fuse=False)
    k.add("leafL", leaf_blade([(-0.026, -0.004, 0.335), (-0.085, -0.045, 0.31), (-0.145, -0.075, 0.24),
                               (-0.18, -0.075, 0.15)], [0.016, 0.03, 0.024, 0.006], (0.0, 1, 0.25)), LEAF, "armL",
          fuse=False)

    # The feet: little curled root leaves round each leg's foot
    for sx in (1, -1):
        b = f"leg{'R' if sx > 0 else 'L'}"
        base = np.array([sx * 0.018, -0.004, 0.02])
        for j, (ang, ln) in enumerate(((sx * 20, 0.075), (sx * 75, 0.065), (sx * 140, 0.06))):
            d = np.array([math.sin(math.radians(ang)), -math.cos(math.radians(ang)), 0])
            pts = [base, base + d * ln * 0.5 + (0, 0, 0.002), base + d * ln + (0, 0, 0.018)]
            k.add(f"root{b}{j}", leaf_blade(pts, [0.016, 0.017, 0.005], (0, 0, 1), f=0.45), STEM_DK, b, fuse=False)

    face_marks(k, FACE_C, FACE_R)
    k.build(voxel=0.0038, smooth=3, band=0.004, wband=0.03)
    board(k.ob)
    lay_eyes(k, FACE_C, FACE_R, EYE_HALF)
    k.export(dest)


if __name__ == "__main__":
    ghiocel(*args())
