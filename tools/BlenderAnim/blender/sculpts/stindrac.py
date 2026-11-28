# Stindrac sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/stindrac.py -- <the export's Stindrac.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10242-Stindrac.jpg) and its brief (CP-dex-6, "242. Stindrac:
# the war banner"): the Dacian draco banner come alive. A bronze wolf's head howling, its jaws wide open (a dark red
# throat, a pink tongue, four white fangs), a long snout with a dark nose, a pale glowing eye under a glowering brow,
# pointed ears and a pair of grey-bronze horns swept back off the crown, jowl plates swept back behind the jaw. A neck
# of bronze armour: pale banded plates down its front and pointed scale plates down its back, a dark bronze collar
# with a round boss where it meets the cloth. Behind it the long body of woven cloth, crimson with a gold band and a
# green band along each side and a gold wavy line of embroidery down its top, bound by four bronze rings, rising from
# the collar into a hump and falling to its tail end, where torn streamers of crimson, gold and green trail back and
# down with two gold tassels. Two short crimson flaps hang from the collar's front.
#
# The skeleton is a serpent's chain: body (0, 0.34, 0.291), seg1 to seg5 rising into a hump at seg3 (0.096, 0.21,
# 0.734) and falling to seg4 (0.06, 0.04, 0.571) before the neck rises to the head (0, -0.16, 0.851); tail at the body.
# The cloth's centre line keeps to those joints, the rear half swung a little toward +X. It hovers (lowest 0.115).
# The picture's rings of sound out of the jaws are a drawn effect and are left out: the open howling mouth is the
# instrument a player sees first.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Euler
from sculptkit import (Kit, ell, boxy, tube, hull, sheet, ring_band, lathe, outward, polygon, srgb, inside, smoothstep, unit,
                       eye_look, args)

BRONZE, BRONZEDK, BRONZELT = "#9A7444", "#62462A", "#C29A5E"
PLATELINE = "#7C5C36"
HORN, HORNDK = "#A8937A", "#7A6A58"
CRIMSON, CRIMSON2, GOLD, GREEN = "#A8232E", "#8A1C26", "#D9A93A", "#4E7A3E"
THROAT, TONGUE, FANG, NOSE = "#5A1A22", "#C25A62", "#F2ECDC", "#2A1C14"
EYE, IRIS, INK = "#FFF2C0", "#E8B840", "#1E140C"

# The centre line from the tail end to the head's joint, and the bone of each stretch between two points
P = np.array([(0.115, 0.47, 0.235), (0.075, 0.39, 0.29), (0.04, 0.41, 0.44), (0.05, 0.37, 0.62),
              (0.085, 0.27, 0.725), (0.1, 0.17, 0.725), (0.085, 0.07, 0.615), (0.035, -0.035, 0.585),
              (0.0, -0.1, 0.655), (0.0, -0.14, 0.76), (0.0, -0.16, 0.845)])
R = np.array([0.045, 0.064, 0.072, 0.075, 0.076, 0.076, 0.072, 0.07, 0.072, 0.068, 0.064])
BONES = ["tail", "body", "seg1", "seg2", "seg3", "seg3", "seg4", "seg4", "seg5", "head"]
NECK = 6.6            # the collar: from here on toward the head the body is bronze
HJ = np.array([0.0, -0.16, 0.851])
HS = 1.22                              # the head grown about its joint: the wolf's head is the design's first mass
HROT = np.array(Euler((math.radians(-24), 0, math.radians(-16)), "XYZ").to_matrix())   # pitched up, turned to -X


def spline(pts, per=12):
    pts = np.array(pts, float)
    ext = np.vstack([2 * pts[0] - pts[1], pts, 2 * pts[-1] - pts[-2]])
    C, S = [], []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        for j in range(per):
            t = j / per
            C.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                            + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
            S.append(i + t)
    C.append(pts[-1]); S.append(len(pts) - 1)
    return np.array(C), np.array(S)


def transport(C):
    """A frame along a curve that does not twist: tangent, normal, binormal at each point."""
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    n = np.array([1.0, 0, 0]) - T[0] * T[0][0]; n /= np.linalg.norm(n)
    N, B = [], []
    for t in T:
        n = n - t * np.dot(n, t); n /= np.linalg.norm(n)
        N.append(n.copy()); B.append(np.cross(t, n))
    return T, np.array(N), np.array(B)


CRV, SEG = spline(P, per=10)
RAD = np.interp(SEG, np.arange(len(P)), R)
FC, FS = spline(P, per=50)
FT, FN, FB = transport(FC)
CUM = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(FC, axis=0), axis=1))])


def at(s):
    i = int(np.argmin(np.abs(FS - s)))
    return FC[i], FT[i], FN[i], FB[i], float(np.interp(s, np.arange(len(P)), R))


def nearest(Q):
    return np.concatenate([((Q[a:a + 2500, None, :] - FC[None]) ** 2).sum(2).argmin(1) for a in range(0, len(Q), 2500)])


def body(k):
    for i, bone in enumerate(BONES):
        sel = (SEG >= i - 0.2) & (SEG <= i + 1.2)
        cloth = i + 1 <= NECK + 0.3
        k.add(("cloth" if cloth else "neck") + f"{i:02d}", tube(CRV[sel][::2], RAD[sel][::2], seg=24, per=5),
              CRIMSON if cloth else BRONZE, bone, surface=None if cloth else "metal")

    def cloth_bands(Q):
        j = nearest(Q)
        rad = Q - FC[j]
        a = np.degrees(np.arctan2((rad * FB[j]).sum(1), (rad * FN[j]).sum(1)))          # 0 along N, round to 180
        cloth = (FS[j] < NECK - 0.15) & (FS[j] > 0.15)
        side = np.minimum(np.abs(a - 90), np.abs(a + 90))                                 # 0 on each side
        gold = inside(side - 13, 2.5)
        green = inside(np.abs(side - 22) - 6, 2.5) * (np.abs(a) < 90)
        wave = 22 * np.sin(CUM[j] / 0.05)
        top = inside(np.abs(a - wave) - 9, 2.5)
        return np.clip(gold + top, 0, 1) * cloth, green * cloth
    k.paint(lambda Q: cloth_bands(Q)[0], GOLD, on=["cloth"])
    k.paint(lambda Q: cloth_bands(Q)[1], GREEN, on=["cloth"])
    # a darker crimson on the cloth's underside, so its folds read
    def under(Q):
        j = nearest(Q)
        rad = Q - FC[j]
        a = np.degrees(np.arctan2((rad * FB[j]).sum(1), (rad * FN[j]).sum(1)))
        return inside(140 - np.abs(a), 4) * (FS[j] < NECK - 0.15)
    k.paint(under, CRIMSON2, on=["cloth"])

    # The neck's front: pale bronze plates banded by dark lines; the back stays bronze under its scale plates
    def plates(Q):
        j = nearest(Q)
        rad = Q - FC[j]
        f = np.array([0, -1.0, 0])[None] - FT[j] * (-FT[j][:, 1:2])
        f /= np.linalg.norm(f, axis=1, keepdims=True)
        cosf = (rad * f).sum(1) / (np.linalg.norm(rad, axis=1) + 1e-9)
        neck = (FS[j] > NECK + 0.35) & (FS[j] < 9.7)
        return inside(0.25 - cosf, 0.05) * neck, inside(0.25 - cosf, 0.05) * neck * \
            inside(np.abs(((CUM[j] / 0.05) % 1) - 0.5) - 0.42, 0.02)
    k.paint(lambda Q: plates(Q)[0], BRONZELT, on=["neck"])
    k.paint(lambda Q: plates(Q)[1], PLATELINE, on=["neck"])

    # Pointed scale plates down the back of the neck, laid back and down, overlapping
    for j, s in enumerate(np.linspace(9.55, 7.3, 7)):
        c, t, n, b, r = at(s)
        back = np.array([0, 1.0, 0]) - t * t[1]; back /= np.linalg.norm(back)
        sideways = np.cross(t, back)
        base = []
        for ang in np.linspace(-70, 70, 6):
            a = math.radians(ang)
            d = back * math.cos(a) + sideways * math.sin(a)
            base.append(c + d * (r - 0.012))
            base.append(c + d * (r + 0.008) + t * 0.012)
        tip = c + back * (r + 0.034) - t * 0.05
        k.add(f"scale{j}", hull(base + [tip]), BRONZEDK, BONES[int(s)], fuse=False,
              surface="metal")

    # The collar where the cloth meets the plates, a round boss on its +X front
    c, t, n, b, r = at(NECK)
    k.add("collar", ring_band(c, t, r + 0.01, 0.05, thick=0.018), BRONZEDK, "seg4", fuse=False, surface="metal")
    side = unit(0.8, -0.6, 0.0); side = side - t * (side @ t); side /= np.linalg.norm(side)
    k.add("boss", lathe(c + side * (r + 0.014), side, [(0, 0), (0.03, 0), (0.03, 0.008), (0.018, 0.018), (0, 0.02)],
                        seg=28), BRONZELT, "seg4", fuse=False, surface="metal")
    k.add("bossring", lathe(c + side * (r + 0.016), side, [(0, 0), (0.036, 0), (0.036, 0.006), (0, 0.006)], seg=28),
          BRONZEDK, "seg4", fuse=False, surface="metal")

    # Four bronze rings binding the cloth
    for j, s in enumerate((5.4, 4.2, 3.0, 1.6)):
        c, t, n, b, r = at(s)
        k.add(f"ring{j}", ring_band(c, t, r + 0.006, 0.032, thick=0.014), BRONZE, BONES[int(s)], fuse=False,
              surface="metal")


def ribbon(path, w0, w1, twist, thick=0.013):
    C, _ = spline(path, per=10)
    T, N, B = transport(C)
    L = len(C)
    def at_(u, v):
        i = np.clip((v * (L - 1)).round().astype(int), 0, L - 1)
        ang = twist[0] + (twist[1] - twist[0]) * v
        side = N[i] * np.cos(ang)[..., None] + B[i] * np.sin(ang)[..., None]
        w = w0 + (w1 - w0) * v ** 1.3
        return C[i] + side * ((0.015 + 0.97 * u - 0.5) * w)[..., None]
    return outward(sheet(at_, 5, L, thick))


def streamers(k):
    c, t, n, b, r = at(0.05)
    root = c - t * 0.01
    out = [  # (direction of fall, sideways reach, length, colour, end width)
        ((0.55, 0.7, -0.45), 0.03, 0.32, CRIMSON, 0.02),
        ((0.95, 0.3, -0.3), -0.02, 0.28, GOLD, 0.018),
        ((0.1, 0.75, -0.65), 0.04, 0.3, CRIMSON2, 0.02),
        ((0.85, 0.05, -0.5), 0.0, 0.24, GREEN, 0.018),
        ((-0.55, 0.7, -0.45), 0.02, 0.26, GOLD, 0.018),
        ((-0.15, 0.55, -0.8), -0.03, 0.3, CRIMSON, 0.02),
    ]
    ends = []
    for j, (d, reach, L, col, wend) in enumerate(out):
        d = unit(*d)
        sw = np.cross(d, (0, 0, 1.0)); sw /= np.linalg.norm(sw)
        start = root + sw * (j - 2.5) * 0.012
        mid = start + d * L * 0.45 + sw * reach + (0, 0, 0.03)
        late = start + d * L * 0.8 - sw * reach * 0.6
        end = start + d * L + (0, 0, 0.02 + 0.015 * (j % 2))
        end[2] = max(end[2], 0.13)
        late[2] = max(late[2], 0.15)
        k.add(f"streamer{j}", ribbon([start, mid, late, end], 0.064, wend, (1.2 + 0.25 * j, 2.0 + 0.25 * j)),
              col, "tail", fuse=False)
        ends.append(end)
    # (the picture's tassels and the two flaps under the collar were tried and read as feet and legs: left out)


def H(p):
    """The head is laid out level and facing -Y about its joint, then pitched up and turned toward -X."""
    return HJ + HS * (np.asarray(p, float) @ HROT.T)


def head(k):
    n0 = len(k.parts)
    k.add("skull", ell((0, -0.07, 0.055), (0.072, 0.088, 0.066), deform=boxy(2.4)), BRONZE, "head", surface="metal")
    k.add("snout", ell((0, -0.175, 0.047), (0.055, 0.085, 0.039), rot=(4, 0, 0), deform=boxy(2.5)), BRONZE, "head", surface="metal")
    k.add("cheek", ell((0.032, -0.07, 0.02), (0.04, 0.06, 0.04)), BRONZE, "head", mirror=True, surface="metal")
    k.add("jaw", ell((0, -0.143, -0.046), (0.048, 0.08, 0.024), rot=(38, 0, 0)), BRONZEDK, "head", surface="metal")
    k.add("maw", ell((0, -0.125, -0.006), (0.044, 0.076, 0.038), rot=(16, 0, 0)), THROAT, "head")
    k.add("tongue", ell((0, -0.15, -0.03), (0.03, 0.06, 0.013), rot=(34, 0, 0)), TONGUE, "head")
    k.add("nose", ell((0, -0.252, 0.06), (0.024, 0.012, 0.014)), NOSE, "head")
    # the fangs: two from the upper jaw's front, two up from the lower
    for s in (1, -1):
        a = np.array([0.03 * s, -0.222, 0.018])
        k.add(f"fang{s}", hull([a + (0.009, 0, 0.004), a - (0.009, 0, -0.004), a + (0, 0.009, 0.004),
                                 a - (0, 0.007, -0.004), a + (0.002 * s, -0.004, -0.04)]), FANG, "head", fuse=False,
              surface="shell")
        b = np.array([0.026 * s, -0.2, -0.065])
        k.add(f"lowfang{s}", hull([b + (0.008, 0, -0.004), b - (0.008, 0, 0.004), b + (0, 0.008, -0.004),
                                    b - (0, 0.006, 0.004), b + (0.001 * s, -0.006, 0.034)]), FANG, "head",
              fuse=False, surface="shell")
    # ears: pointed, laid back over the skull
    for s in (1, -1):
        e = np.array([0.048 * s, -0.035, 0.105])
        k.add(f"ear{s}", hull([e + (0.022 * s, 0.01, 0), e - (0.016 * s, -0.01, 0), e + (0, 0.034, -0.012),
                                e + (0, -0.018, 0), e + (0.012 * s, 0.03, 0.095)]), BRONZEDK, "head", fuse=False,
              surface="metal")
    # horns: grey bronze, swept back and up off the crown
    for s in (1, -1):
        pts = [(0.034 * s, -0.03, 0.098), (0.056 * s, 0.02, 0.14), (0.07 * s, 0.085, 0.165), (0.07 * s, 0.15, 0.15),
               (0.06 * s, 0.19, 0.12)]
        k.add(f"horn{s}", outward(tube(pts, [0.024, 0.021, 0.017, 0.012, 0.006], seg=18)), HORN, "head",
              fuse=False, surface="shell")
    # jowl plates swept back behind the jaw
    for s in (1, -1):
        j0 = np.array([0.058 * s, -0.06, -0.005])
        k.add(f"jowl{s}", hull([j0 + (0, 0.01, 0.03), j0 + (0, -0.02, 0.0), j0 + (-0.016 * s, 0, -0.01),
                                 j0 + (0.006 * s, 0.07, 0.01), j0 + (0.004 * s, 0.09, -0.03)]), BRONZEDK, "head",
              fuse=False, surface="metal")
    # the neck runs into the back of the skull
    k.add("nape", ell((0, -0.02, 0.02), (0.066, 0.06, 0.06)), BRONZE, "head", surface="metal")
    for p in k.parts[n0:]:
        p["V"] = H(p["V"])

    # a brow above each eye, a dark ring of an ornament on each cheek, painted in the head's own frame
    inv = HROT
    def local(Q):
        return (Q - HJ) @ inv / HS
    def brow(Q):
        L = local(Q)
        x, y, z = np.abs(L[:, 0]), L[:, 1], L[:, 2]
        line = 0.098 + 0.35 * (y + 0.1)
        return inside(np.abs(z - line) - 0.009, 0.003) * inside(np.abs(y + 0.105) - 0.045, 0.004) * (x > 0.025) \
            * (x < 0.075)
    k.paint(brow, BRONZEDK, on=["skull", "snout", "cheek"])


DE = unit(0.74, -0.42, 0.38)          # the +X eye's normal, in the head's own frame
EC = np.array([0.0, -0.105, 0.072])
BA, BB = 0.32, 0.5                     # the glower: the top edge sloping down toward the nose


def eye_open(u, v):
    c = np.tile(srgb(EYE), (len(u), 1))
    r = np.hypot(u, v)
    c[r < 0.62] = srgb(IRIS)
    c[((u + 0.05) / 0.22) ** 2 + (v / 0.42) ** 2 < 1] = srgb(INK)
    c[((u - 0.28) / 0.18) ** 2 + ((v - 0.3) / 0.16) ** 2 < 1] = srgb("#FFFFFF")
    c[r > 0.86] = srgb(INK)
    return c


def outline(sign):
    """An ellipse cut by a line sloping down toward the nose (nose at -u on +X, at +u on -X)."""
    def r(th):
        s = math.sin(th) - BB * sign * math.cos(th)
        return min(1.0, (BA + 0.12) / s) if s > 1e-6 else 1.0
    return r


def eyes(k, state):
    look = eye_look(state, eye_open, srgb(BRONZEDK), srgb(INK), line=0.18)
    for s in (1, -1):
        m = np.array([s, 1, 1.0])
        d = (DE * m) @ HROT.T
        # on the skull's surface: from the skull's centre along the eye's direction
        c, r = np.array([0, -0.07, 0.055]), np.array([0.07, 0.088, 0.066])
        dl = DE * m
        t = 1.0 / math.sqrt(((dl / r) ** 2).sum())
        e = H(c + dl * t * 0.97)
        fn = look if s > 0 else (lambda u, v, f=look: f(-u, v))
        k.decal(e, d, (0.028 * HS, 0.022 * HS), fn, eps=0.004, rings=20, segs=56, outline=outline(1 if s > 0 else -1),
                up=(0, 0, 1))


def stindrac(src, out_path):
    k = Kit(src, coat="cloth")
    body(k)
    streamers(k)
    head(k)
    k.build(voxel=0.0065, smooth=4, band=0.004, wband=0.06)
    k.eye_states(lambda state: eyes(k, state))
    k.export(out_path)


if __name__ == "__main__":
    stindrac(*args())
