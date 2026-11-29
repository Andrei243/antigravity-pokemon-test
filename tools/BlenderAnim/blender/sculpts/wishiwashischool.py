# Wishiwashi (School Form) sculpted on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/wishiwashischool.py -- <the export's Wishiwashi-School.glb> <out.glb>
# Another body than the Solo Form's (wishiwashi.py, whose way of making an eye, a white rimmed disc with a round
# pupil, it follows): a great fish made of hundreds of Wishiwashi. From the references, largest mass first: a huge
# round head, half the body, its front gaping in a great open mouth (dark inside and set with the cyan lights of the
# fish's eyes, its rims ragged blue lobes, the lower jaw heavy); a body tapering back from it, mid blue in front and
# navy to near black toward the tail, rows of glowing cyan dots along its seams and two dark fish drawn on each flank;
# the tail breaking up into a few dark fish with cyan eyes; a big blue dorsal behind the head; two small fish standing
# on the crown; a long pale-blue fish of a pectoral fin along each lower flank, pointing back; small splayed fins
# under the chin; a small fierce eye high on each side of the head, a white ragged brow over it.
# Joints: body (0, 0, 0.235), tail (0, 0.31, 0.235). It hovers, some 0.47 tall.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, slab, hull, srgb, inside, unit, eye_look, polygon, on_ell, tri, smoothstep,
                       args)

BLUE, PALE, NAVY, DEEP, MASK = "#3068C8", "#5C94E4", "#1C2C66", "#141A36", "#182456"
CYAN, WHITE, INK, PUPIL = "#62E2F6", "#F4F6F8", "#141A30", "#141A30"

HEAD_C, HEAD_R = np.array([0.0, -0.08, 0.32]), np.array([0.165, 0.165, 0.15])
JAW_C, JAW_R = np.array([0.0, -0.1, 0.19]), np.array([0.15, 0.15, 0.085])
MID_C, MID_R = np.array([0.0, 0.08, 0.3]), np.array([0.145, 0.16, 0.14])
REAR_C, REAR_R = np.array([0.0, 0.24, 0.29]), np.array([0.09, 0.12, 0.095])
MOUTH_C = np.array([0.0, -0.255, 0.255])


def frame(d):
    """A fish's own axes: y along d (where it swims), x to its side, z up; right-handed."""
    y = unit(*d)
    x = np.cross(y, (0, 0, 1.0))
    if np.linalg.norm(x) < 1e-3:
        x = np.array([1.0, 0, 0])
    x /= np.linalg.norm(x)
    return x, y, np.cross(x, y)


def fish(k, name, c, d, L, col, bone, eye=True, roll=0.0):
    """One Wishiwashi of the school: a deep oval body L long swimming along d, a forked tail, a cyan eye."""
    x, y, z = frame(d)
    if roll:
        cr, sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))
        x, z = x * cr + z * sr, z * cr - x * sr
    V, F = ell((0, 0, 0), (0.17 * L, 0.5 * L, 0.26 * L), sub=3)
    V = np.array(c, float) + V[:, :1] * x + V[:, 1:2] * y + V[:, 2:] * z
    k.add(name, (V, F), col, bone, fuse=False, surface="scales")
    tail = [(0.0, 0.06), (-0.22, 0.24), (-0.3, 0.2), (-0.2, 0.0), (-0.3, -0.2), (-0.22, -0.24), (0.0, -0.06)]
    k.add(name + "fin", slab([(a * L, b * L) for a, b in tail], np.array(c) - y * 0.42 * L, y, z, 0.1 * L), col, bone,
          fuse=False, surface="scales")
    if eye:
        for s in (1, -1):
            p = np.array(c) + y * 0.28 * L + x * s * 0.13 * L + z * 0.06 * L
            dots.append((p, 0.06 * L, bone))


dots = []            # (where, radius, bone) of every cyan light: joined into one glowing piece a bone at the end


def lay_dots(k):
    by = {}
    for p, r, bone in dots:
        V, F = ell(p, (r, r, r), sub=2)
        Vs, Fs = by.setdefault(bone, ([], []))
        off = sum(len(v) for v in Vs)
        Vs.append(V); Fs.extend([[i + off for i in f] for f in F])
    for bone, (Vs, Fs) in by.items():
        k.add("lights" + bone, (np.vstack(Vs), Fs), CYAN, bone, fuse=False, glow=CYAN, surface="scales")


def body(k):
    k.add("head", ell(HEAD_C, HEAD_R), BLUE, "body")
    k.add("jaw", ell(JAW_C, JAW_R), BLUE, "body")
    k.add("mid", ell(MID_C, MID_R), BLUE, "body")
    k.add("rear", ell(REAR_C, REAR_R), BLUE, "tail")
    k.add("stalk", tube([(0, 0.3, 0.29), (0.01, 0.37, 0.29)], [0.075, 0.05]), DEEP, "tail")
    # Mid blue in front, navy to near black toward the tail
    k.paint(lambda P: smoothstep(0.1, 0.26, P[:, 1]), NAVY)
    k.paint(lambda P: smoothstep(0.26, 0.34, P[:, 1]), DEEP)
    # The dark band round the mouth, its upper edge in scallops
    k.paint(lambda P: inside(P[:, 2] - (0.355 + 0.018 * tri(P[:, 0] / 0.07)), 0.002)
            * inside(P[:, 1] - (-0.19 - 0.25 * (P[:, 2] - 0.25) ** 2 * 4), 0.002) * (P[:, 2] > 0.12), MASK)
    # The great open mouth
    k.add("mouth", ell(MOUTH_C, (0.118, 0.1, 0.062)), DEEP, "body", carve=True)


def lips(k):
    """The mouth's ragged rims: blue lobes (fish) along the upper rim hanging down, along the lower rim standing up."""
    for i, x in enumerate((-0.085, -0.03, 0.03, 0.085)):
        b = MOUTH_C + np.array([x, 0.03 + 0.06 * abs(x), 0.052 - 0.12 * x * x])
        k.add(f"lipup{i}", ell(b + (0, 0.006, 0), (0.021, 0.018, 0.023), rot=(-20, 0, 0)), BLUE, "body", fuse=False, surface="scales")
    for i, x in enumerate((-0.095, -0.048, 0.0, 0.048, 0.095)):
        b = MOUTH_C + np.array([x, 0.03 + 0.06 * abs(x), -0.05 + 0.15 * x * x])
        k.add(f"liplow{i}", ell(b + (0, 0.006, 0), (0.023, 0.019, 0.026), rot=(20, 0, 0)), BLUE, "body", fuse=False, surface="scales")


def fins(k):
    # The big dorsal behind the head, its trailing edge scalloped, bent 45 degrees toward +X
    yaw = math.radians(45)
    ex = (math.sin(yaw), math.cos(yaw), 0.0)
    dorsal = [(-0.08, -0.01), (-0.05, 0.05), (-0.01, 0.1), (0.02, 0.105), (0.03, 0.085), (0.05, 0.075),
              (0.06, 0.05), (0.085, 0.04), (0.1, 0.0)]
    k.add("dorsal", slab(dorsal, (0.0, 0.0, 0.42), ex, (0, 0, 1), 0.024), BLUE, "body", fuse=False, surface="scales")
    # Two small fish standing on the crown, heads up and forward
    for i, s in enumerate((1, -1)):
        # (heads down in the crown, their forked tails standing up)
        fish(k, f"crown{i}", (s * 0.065, -0.125, 0.455), (s * -0.25, 0.3, -1), 0.11, BLUE, "body", eye=False)
    # A long pale-blue fish of a pectoral fin along each lower flank, pointing back and a little down
    for s, nm in ((1, "R"), (-1, "L")):
        fish(k, "pectoral" + nm, (s * 0.15, 0.05, 0.17), (s * -0.25, -1, 0.12), 0.24, PALE, "body", eye=False,
             roll=-s * 35)
        for t in (0.25, -0.05, -0.32):
            dots.append((np.array([s * (0.15 + 0.035 * t + 0.035), 0.05 - t * 0.12, 0.17 + 0.03 - t * 0.02]), 0.0085,
                         "body"))
    # Small splayed fins under the chin, three points each
    for s, nm in ((1, "R"), (-1, "L")):
        o = np.array([s * 0.075, -0.13, 0.11])
        star = [(0.0, 0.02), (-0.03, -0.035), (-0.012, -0.022), (0.0, -0.05), (0.012, -0.022), (0.03, -0.035)]
        k.add("chinfin" + nm, slab(star, o, unit(s * 1, -0.3, 0), unit(0, -0.4, -1), 0.016), BLUE, "body", fuse=False,
              surface="scales")


def flank(k):
    """The rows of cyan lights along the seams, the two dark fish drawn on each flank."""
    for y, rx, rz, cz, n in ((-0.02, 0.165, 0.158, 0.305, 7), (0.14, 0.138, 0.132, 0.3, 6)):
        for s in (1, -1):
            for t in np.linspace(-0.7, 0.85, n):
                d = (s * math.sqrt(max(0, 1 - t * t)), 0.0, t)
                p, nrm = on_ell((0, y, cz), (rx, 0.05, rz), d)
                dots.append((p + nrm * 0.003, 0.0095, "body"))
    CB, CN = srgb(BLUE), srgb(NAVY)
    def drawn(u, v):
        col = np.tile(CB, (len(u), 1))
        for vc in (0.42, -0.42):
            m = (((u + 0.12) / 0.62) ** 2 + ((v - vc) / 0.3) ** 2 < 1) | (
                (u > 0.4) & (u < 0.85) & (np.abs(v - vc) < 0.08 + 0.4 * (u - 0.4)))
            col[m] = CN
        return col
    p, n = on_ell(MID_C, MID_R, (1, 0.25, 0.15))
    k.decal(p, n, (0.06, 0.07), drawn, eps=0.002, rings=16, segs=56, mirror=True)


def tail(k):
    """The tail breaking up into a few dark fish."""
    for i, (c, d, L) in enumerate((((0.04, 0.38, 0.3), (-0.2, -1, 0.1), 0.14),
                                   ((0.1, 0.44, 0.355), (-0.4, -1, -0.1), 0.11),
                                   ((-0.04, 0.44, 0.25), (0.3, -1, 0.15), 0.11),
                                   ((0.1, 0.42, 0.2), (-0.3, -1, 0.3), 0.1))):
        fish(k, f"tailfish{i}", c, d, L, DEEP, "tail")


EYE_D = unit(0.6, -0.68, 0.42)
CW, CC, CK, CP = srgb(WHITE), srgb(CYAN), srgb(INK), srgb(PUPIL)


def eye_open(u, v):
    """A white eye, a round cyan iris low and forward, a dark pupil, a dark rim."""
    c = np.tile(CW, (len(u), 1))
    c[np.hypot((u + 0.15) / 0.55, (v + 0.08) / 0.62) < 1] = CC
    c[np.hypot((u + 0.15) / 0.24, (v + 0.08) / 0.28) < 1] = CP
    c[np.hypot(u - 0.18, v - 0.35) < 0.14] = (1, 1, 1)
    c[np.hypot(u, v) > 0.84] = CK
    return c


def socket(k):
    """The dark socket round each eye and the white ragged brow over it, in every state."""
    p, n = on_ell(HEAD_C, HEAD_R, EYE_D)
    k.decal(p, n, (0.05, 0.046), MASK, eps=0.002, rings=12, segs=48, mirror=True)
    brow = polygon([(-0.95, -0.2), (-0.6, 0.35), (-0.45, 0.05), (-0.15, 0.6), (0.05, 0.2), (0.35, 0.85), (0.5, 0.3),
                    (0.95, 0.5), (0.8, -0.1), (0.2, -0.35), (-0.4, -0.35)])
    q, m = on_ell(HEAD_C, HEAD_R, unit(*(EYE_D + np.array([-0.05, 0.05, 0.38]))))
    k.decal(q, m, (0.06, 0.04), WHITE, eps=0.004, outline=brow, rings=12, segs=72, mirror=True, mirror_outline=True)


def eyes(k, state):
    p, n = on_ell(HEAD_C, HEAD_R, EYE_D)
    k.decal(p, n, (0.03, 0.03), eye_look(state, eye_open, CW, CK, line=0.16), eps=0.005, rings=20, segs=56,
            mirror=True)


def inside_mouth(k):
    """The lights of the fish's eyes deep in the mouth: one patch cast into the hollow from the front."""
    CD = srgb(DEEP)
    def look(u, v):
        col = np.tile(CD, (len(u), 1))
        for a, b in ((-0.55, 0.3), (0.0, 0.45), (0.55, 0.3), (-0.3, -0.2), (0.3, -0.2), (0.0, -0.5), (-0.75, -0.35),
                     (0.75, -0.35)):
            col[np.hypot(u - a, (v - b) * 1.6) < 0.11] = CC
        return col
    k.decal(MOUTH_C + (0, -0.06, 0), (0, -1, 0), (0.1, 0.05), look, eps=0.002, rings=24, segs=96)


YAW = -15.0         # the whole fish turned, head toward -X, so both boards see its +X flank and it fills its cell


class Turned(Kit):
    """A kit that turns everything it is given about the upright axis through the body's joint by YAW."""
    def _m(self):
        a = math.radians(YAW)
        return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.0]])

    def add(self, *a, **kw):
        n = len(self.parts)
        Kit.add(self, *a, **kw)
        for p in self.parts[n:]:
            p["V"] = np.asarray(p["V"], float) @ self._m().T

    def decal(self, *a, **kw):
        n = len(self.decals)
        Kit.decal(self, *a, **kw)
        for d in self.decals[n:]:
            for key in ("c", "n", "up"):
                d[key] = d[key] @ self._m().T

    def paint(self, mask, color, on=None):
        m = self._m()
        Kit.paint(self, lambda P, f=mask: f(P @ m), color, on=on)


def wishiwashi_school(src, out):
    k = Turned(src, coat="scales")
    dots.clear()
    body(k)
    lips(k)
    fins(k)
    flank(k)
    tail(k)
    lay_dots(k)
    socket(k)
    inside_mouth(k)
    k.build(voxel=0.005, smooth=4, band=0.006, wband=0.05)
    k.eye_states(lambda state: eyes(k, state))
    k.export(out)


if __name__ == "__main__":
    wishiwashi_school(*args())
