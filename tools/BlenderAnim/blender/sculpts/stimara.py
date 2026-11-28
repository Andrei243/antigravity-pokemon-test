# Stimara (Carpathia No. 10181, Dragon/Water) sculpted on the skeleton and clips of the game's own export:
#   blender --background --factory-startup --python sculpts/stimara.py -- <the export's Stimara.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10181-Stimara.jpg): a long, slender lake serpent on four short
# bent legs set wide, deep teal-blue with silver ventral plates under the belly and up the front of a tall S-curved
# neck; a long dragon's head with a white stripe along the jaw, a dark mouth line over it, a nostril at the tip, an
# almond eye under a brow; two grey horn-buds swept back; fin ears; a mane of flowing teal fins down the back of the
# head and neck and along the spine; a tail that runs back from the haunches and rises in a curve behind, out to +X,
# ending in a broad teal fin; small fins at the elbows; pale claws. The mist drawn round it is an effect, left out.
# Grown from stimel.py (its palette's blue, the fin's way and the dark eye with its two glints) and built to be grown
# from: stimalaur.py calls lake_dragon(src, out, great=True).
# The skeleton: body (0, 0.05, 0.3), tail (0, 0.36, 0.3), neck (0, -0.24, 0.38), head (0, -0.3, 0.82), ears
# (+-0.06, -0.31, 0.9), legs (+-0.1, -0.12, 0.28), hind legs (+-0.1, 0.26, 0.28).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, blade, slab, srgb, inside, smoothstep, unit, eye_look, args, outward,
                       polygon, sibling)

st = sibling("stimel")
dr = sibling("dratini")          # the body's centre line with its belly's way (Line)

PAL = dict(
    plain=dict(blue="#2E6A80", deep="#22505F", belly="#C9D3DA", plate="#8E9CA6", fin="#5DB3B8", fin2="#3F8E96",
               jaw="#E8EEF1", horn="#7A8B95", claw="#E6EEF2", low="#4C5E76", beard="#D9ECF0", spot="#24515F"),
    great=dict(blue="#2F6E7E", deep="#22535F", belly="#C8E0E6", plate="#8AA6AE", fin="#8CDAD2", fin2="#5DB8B4",
               jaw="#E8F3F5", horn="#C6EAF2", claw="#E6F2F4", low="#7FA6BA", beard="#DCEFF3", spot="#1F4A56"),
)
INK = st.INK


def frond(k, name, pts, radii, color, bone, flat=0.42, axis=None):
    """A flowing fin of the mane: a thick tapered blade through its points, flat across `axis`; loose, crisp."""
    p = np.array(pts, float)
    if axis is None:
        d = p[-1] - p[0]
        axis = np.cross(d, (0, 0, 1.0))
        if np.linalg.norm(axis) < 1e-6:
            axis = np.array([1.0, 0, 0])
    k.add(name, outward(blade(p, radii, axis, flat)), color, bone, fuse=False, surface="scales")


def lake_dragon(src, out, great=False):
    c = PAL["great" if great else "plain"]
    g = 1.12 if great else 1.0                 # fins, horns and mane grow
    k = Kit(src, coat="scales")

    # --- the body's line: from the tail's end round the rise behind, along the low back, up the S of the neck ---
    TAIL = [(0.1, 0.71, 0.77), (0.15, 0.8, 0.64), (0.17, 0.82, 0.49), (0.13, 0.74, 0.35), (0.06, 0.6, 0.28),
            (0.0, 0.43, 0.29)]
    BODY = [(0.0, 0.43, 0.29), (0.0, 0.27, 0.305), (0.0, 0.05, 0.3), (0.0, -0.15, 0.325), (0.0, -0.24, 0.37)]
    NECK = [(0.0, -0.24, 0.37), (0.0, -0.31, 0.47), (0.0, -0.315, 0.6), (0.0, -0.295, 0.72), (0.0, -0.3, 0.8)]
    LINE = TAIL + BODY[1:] + NECK[1:]
    RADS = [0.03, 0.042, 0.054, 0.066, 0.078, 0.088, 0.1, 0.107, 0.112, 0.104, 0.092, 0.08, 0.074, 0.07]
    line = dr.Line(LINE, RADS, rise=(0.4, 0.52))
    crv, seg = dr.spline(np.array(LINE, float), per=14)
    rad = np.interp(seg, np.arange(len(LINE)), RADS)
    BONES = ["tail", "tail", "tail", "tail", "tail", "body", "body", "body", "neck", "neck", "neck", "neck", "head"]
    for i, bone in enumerate(BONES):
        sel = (seg >= i - 0.15) & (seg <= i + 1.15)
        k.add(f"seg{i}", tube(crv[sel][::2], rad[sel][::2], seg=20, per=5), c["blue"], bone)
    # the haunches and shoulders fused into the flanks
    k.add("haunch", ell((0.07, 0.27, 0.29), (0.07, 0.1, 0.09)), c["blue"], "hind{s}", mirror=True)
    k.add("shoulder", ell((0.07, -0.13, 0.31), (0.065, 0.085, 0.085)), c["blue"], "leg{s}", mirror=True)

    # --- the head: a long skull, a tapering snout, the brow over the eye ---
    HC = np.array([0.0, -0.335, 0.875])
    k.add("skull", ell(HC, (0.074, 0.092, 0.068)), c["blue"], "head")
    def taper(V):
        V = V.copy(); t = np.clip((-V[:, 1] + 1) / 2, 0, 1)          # 0 at the back, 1 at the nose
        V[:, 0] *= 1 - 0.3 * t; V[:, 2] *= 1 - 0.25 * t
        return V
    k.add("snout", ell(HC + (0, -0.105, -0.018), (0.054, 0.1, 0.047), deform=taper), c["blue"], "head")
    k.add("brow", ell(HC + (0.042, -0.035, 0.028), (0.03, 0.05, 0.022)), c["blue"], "head", mirror=True)
    k.add("cheek", ell(HC + (0.045, -0.01, -0.03), (0.035, 0.06, 0.035)), c["blue"], "head", mirror=True)

    # The silver underside and the front of the neck, crossed by the plates' lines
    def under(P):
        j, s, d = line.place(P)
        z = line.C[j, 2]
        w = np.clip((z - 0.4) / 0.12, 0, 1)
        width = 0.15 + (0.05 - 0.15) * w
        keep = (line.S[j] > 3.4) * inside(P[:, 2] - 0.82, 0.01)
        return inside(width - d, 0.005) * keep
    k.paint(under, c["belly"], on=["seg"])
    def plates(P):
        j, s, d = line.place(P)
        f = np.abs((s / 0.045) % 1 - 0.5)
        return under(P) * inside(0.43 - f, 0.02) * (line.S[j] > 2.2)
    k.paint(plates, c["plate"], on=["seg"])
    # the white jaw along the snout's lower side and the cheek
    def jaw(P):
        Q = P - HC
        return inside(Q[:, 2] + 0.012 - 0.12 * np.clip(-Q[:, 1] - 0.02, 0, 1), 0.005) * inside(Q[:, 1] + 0.0, 0.01) \
            * inside(np.linalg.norm(Q, axis=1) - 0.25, 0.01)
    k.paint(jaw, c["jaw"], on=["snout", "skull", "cheek"])

    # --- the legs: short, bent, set wider than the body, webbed feet with pale claws ---
    for nm, bone, top, knee, ankle, foot in (
            ("fore", "leg{s}", (0.085, -0.13, 0.27), (0.15, -0.115, 0.16), (0.165, -0.15, 0.06), (0.17, -0.19, 0.03)),
            ("hind", "hind{s}", (0.085, 0.27, 0.27), (0.155, 0.22, 0.17), (0.165, 0.27, 0.06), (0.17, 0.23, 0.03))):
        k.add(nm + "leg", tube([top, knee, ankle], [0.072, 0.058, 0.05]), c["blue"], bone, mirror=True)
        k.add(nm + "foot", ell(foot, (0.056, 0.074, 0.032)), c["blue"], bone, mirror=True)
        for i, a in enumerate((-28, 0, 28)):
            r = math.radians(a)
            d = unit(math.sin(r) * 0.6, -0.9, -0.25)
            root = np.array(foot) + np.array([0.035 * math.sin(r), -0.055, -0.004])
            k.add(f"{nm}claw{i}", outward(blade([root, root + d * 0.025, root + d * 0.042], [0.013, 0.01, 0.008],
                                                (0, 0, 1), 0.75)), c["claw"], bone, fuse=False, mirror=True,
                  surface="shell")
        # a small fin at the elbow or the hock, trailing back
        kp = np.array(knee)
        frond(k, nm + "legfin", [kp + (0.04, 0.01, 0.0), kp + (0.05, 0.05 * g, -0.02), kp + (0.055, 0.09 * g, -0.045)],
              [0.028 * g, 0.025 * g, 0.011], c["fin"], bone.format(s="R"), axis=(1, 0, 0.2))
        frond(k, nm + "legfinL", [kp * (-1, 1, 1) + (-0.04, 0.01, 0.0), kp * (-1, 1, 1) + (-0.05, 0.05 * g, -0.02),
                                  kp * (-1, 1, 1) + (-0.055, 0.09 * g, -0.045)], [0.028 * g, 0.025 * g, 0.011], c["fin"],
              bone.format(s="L"), axis=(-1, 0, 0.2))

    # --- the horns: grey buds swept back over the crown (a crown of ice-blue tines on the great one) ---
    if not great:
        for s in (1, -1):
            b = HC + (0.03 * s, 0.01, 0.055)
            k.add(f"horn{s}", outward(tube([b, b + (0.012 * s, 0.05, 0.045), b + (0.02 * s, 0.11, 0.07)],
                                           [0.024, 0.016, 0.009])), c["horn"], "head", fuse=False, surface="shell")
    # --- the fin ears, out from the sides of the head and swept back ---
    ex = unit(0.75, 0.55, 0.36); ez = unit(-0.2, 0.25, 0.95)
    st.fin(k, "ear", HC + (0.06, 0.02, 0.025), ex, ez, 0.12 * g, c["fin"], "ear{s}", 0.02, mirror=True)

    # --- the mane: flowing fins down the back of the head and the neck, lifting clear at their tips ---
    for i, t in enumerate(np.linspace(0.0, 1.0, 7)):
        s_ = 12.0 - 2.6 * t                   # along the line, the head's end first
        p, T, r = line.at(s_)
        back = np.array([0, 1.0, 0]) - T * T[1]; back /= np.linalg.norm(back)
        lean = 0.35 if i % 2 == 0 else -0.25
        root = p + back * r * 0.55
        d = unit(lean, 0.75, -0.25 - 0.3 * t)
        L = (0.17 - 0.03 * t) * g
        frond(k, f"mane{i}", [root, root + d * L * 0.5 + (0, 0, 0.02), root + d * L + (0, 0.02, -0.03)],
              [0.045 * g, 0.05 * g, 0.014], c["fin"] if i % 2 == 0 else c["fin2"], "head" if t < 0.3 else "neck",
              flat=0.32)
    # along the spine and the tail's top, each leaning some 35 degrees out to +X
    for i, s_ in enumerate((7.6, 7.0, 6.3, 5.6, 4.6, 3.6, 2.6)):
        p, T, r = line.at(s_)
        up = np.array([0, 0, 1.0]) - T * T[2]
        if np.linalg.norm(up) < 1e-3:
            up = np.array([0, 1.0, 0])
        up /= np.linalg.norm(up)
        if s_ < 4.0:                          # on the rising tail the fins stand off its back (+Y) side
            up = np.array([0, 1.0, 0.0]) - T * T[1]; up /= np.linalg.norm(up)
        side = np.array([1.0, 0, 0])
        d = unit(*(up * 0.62 + side * 0.42 - T * 0.66))      # lying back toward the tail, out to +X
        root = p + up * r * 0.6
        L = (0.17 + 0.03 * (i % 2)) * g * (0.85 if s_ < 4 else 1.0)
        frond(k, f"dorsal{i}", [root, root + d * L * 0.5 + up * 0.02, root + d * L - T * 0.02],
              [0.05 * g, 0.056 * g, 0.014], c["fin"] if i % 2 == 0 else c["fin2"], "body" if s_ > 4.9 else "tail",
              flat=0.3, axis=np.cross(d, T))
    # the tail's fin: a broad fan of four blades from its tip, its face out to +X and back
    tip, T, r = line.at(0.12)
    for i, (dd, L) in enumerate([(unit(0.3, -0.2, 0.93), 0.21), (unit(0.5, 0.35, 0.8), 0.23),
                                 (unit(0.45, 0.85, 0.25), 0.17), (unit(0.2, 0.3, -0.93), 0.1),
                                 (unit(*(-T + np.array([0.25, 0.2, 0.0]))), 0.15)]):
        frond(k, f"tailfin{i}", [tip, tip + dd * L * g * 0.5 + (0, 0, 0.01), tip + dd * L * g],
              [0.07 * g, 0.068 * g, 0.016], c["fin"] if i % 2 == 0 else c["fin2"], "tail", flat=0.3,
              axis=np.cross(dd, unit(0.3, 1, 0)))

    if great:
        great_parts(k, c, HC, line)

    # --- the face: a nostril at the tip, a dark mouth line over the white jaw ---
    for s in (1, -1):
        k.decal(HC + (0.02 * s, -0.196, 0.0), unit(0.3 * s, -0.8, 0.5), (0.008, 0.006), INK, eps=0.004, rings=4,
                segs=24)
        k.decal(HC + (0.043 * s, -0.12, -0.026), unit(s, -0.15, -0.1), (0.07, 0.0042), c["deep"], eps=0.004,
                rings=3, segs=36, up=(0, 0, 1))
    # --- the eyes: almonds under the brow, the line's dark eye with its two glints ---
    look = st.shy_eye(low=c["low"])
    PTS = [(-1.0, -0.05), (-0.55, 0.42), (0.15, 0.7), (0.8, 0.5), (1.0, 0.05), (0.7, -0.45), (0.1, -0.62),
           (-0.6, -0.42)]
    OUT, OUT_L = polygon(PTS), polygon([(-a, b) for a, b in PTS])
    de = unit(0.8, -0.48, 0.36)
    E = HC + (0.0, -0.04, 0.012) + de * np.array([0.066, 0.08, 0.06])
    m = np.array([-1, 1, 1.0])
    lid, ink = srgb(c["blue"]), srgb(INK)
    def eyes(state):
        lk = eye_look(state, look, lid, ink, line=0.18)
        k.decal(E, de, (0.03, 0.021), lk, outline=OUT, eps=0.0045, rings=20, segs=56)
        k.decal(E * m, de * m, (0.03, 0.021), lambda u, v, f=lk: f(-u, v), outline=OUT_L, eps=0.0045, rings=20,
                segs=56)

    k.build(voxel=0.008, smooth=4, band=0.008)
    k.eye_states(eyes)
    k.export(out)


def great_parts(k, c, HC, line):
    """Stimalaur's own: a crown of pale ice-blue horns, a long beard of mist, two short barbels, dark spots."""
    # the crown: tines rising and sweeping back from the crown, the middle ones longest
    for s in (1, -1):
        for j, (dx, dy, up, back, L) in enumerate([(0.026, 0.0, 0.85, 0.55, 0.2), (0.045, 0.04, 0.7, 0.75, 0.17),
                                                   (0.012, -0.03, 0.95, 0.3, 0.16), (0.055, 0.075, 0.45, 0.9, 0.13)]):
            b = HC + (dx * s, dy, 0.05)
            d = unit(0.25 * s, back, up)
            k.add(f"tine{s}{j}", outward(tube([b, b + d * L * 0.55 + (0.01 * s, 0, 0.01), b + d * L + (0, 0.02, 0.0)],
                                              [0.022, 0.015, 0.009])), c["horn"], "head", fuse=False, surface="shell",
                  glow=None)
    # the beard of mist: separate tapering locks hanging from the chin and the jaw, the longest in the middle
    for i, (x, y, L) in enumerate([(0.0, -0.4, 0.17), (0.03, -0.37, 0.15), (-0.03, -0.37, 0.15), (0.05, -0.33, 0.12),
                                   (-0.05, -0.33, 0.12), (0.02, -0.44, 0.12), (-0.02, -0.44, 0.12)]):
        b = np.array([x, y, HC[2] - 0.045])
        d = unit(x * 2, -0.25, -1)
        k.add(f"beard{i}", outward(tube([b, b + d * L * 0.5 + (x * 0.4, 0, 0), b + d * L + (x * 0.6, 0.02, 0)],
                                        [0.022, 0.016, 0.01])), c["beard"], "head", fuse=False, surface="hair")
    # the barbels: short thick whiskers from the snout's sides, curving back and down
    for s in (1, -1):
        b = HC + (0.04 * s, -0.16, -0.02)
        k.add(f"barbel{s}", outward(tube([b, b + (0.05 * s, 0.02, -0.02), b + (0.08 * s, 0.08, -0.06)],
                                         [0.012, 0.011, 0.009])), c["beard"], "head", fuse=False, surface="hair")
    # dark spots along the back and the tail
    def spots(P):
        j, s, d = line.place(P)
        f = (s / 0.07) % 1
        lane = np.abs(d + 0.55)
        return inside(np.hypot((f - 0.5) * 0.07, (lane - 0.0) * 0.06) - 0.013, 0.004) * (line.S[j] > 2.0) \
            * (line.S[j] < 9.5)
    k.paint(spots, c["spot"], on=["seg"])


if __name__ == "__main__":
    lake_dragon(*args())
