# Paianjenel sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/paianjenel.py -- <the export's Paianjenel.glb> <out.glb>
#
# Carpathia No. 10165, a small pale cave spider (brief CP-dex-3b, "165. Paianjenel"). From its picture: a round cream
# abdomen, large, with faint grey marbling down its top; a small cream cephalothorax in front of it, a cluster of dark
# eyes on its face (two larger in the middle), two little palps and fangs under it; eight long thin jointed legs, cream
# with tan knuckles at the joints, the front pairs reaching forward and the hind pairs back, knees high over the body.
# The picture hangs it from a silk thread: the thread is left out and the spider stands on its eight feet.
# The game has no sculptor for it: its export is a generated insect's skeleton (a hovering bee's). Body (0, 0, 0.388),
# head (0, -0.1, 0.428), legs (+-0.07, -0.05 / 0.05, 0.328) on leg{s} and hind{s}; the four wing bones are not used
# (their clips flap 30 to 60 degrees and would wave the middle legs): the middle legs ride with the front and hind ones.
# Paienjenis is built by this script's spider() with its own frame (sibling("paianjenel")).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, eye_look, args, axes

E = 0.0025                     # a crisp paint's edge


def on_ell(c, r, d):
    """The point of an ellipsoid (centre c, radii r) in direction d from its centre, and its outward normal."""
    c, r, d = np.array(c, float), np.array(r, float), unit(*d)
    p = c + d / math.sqrt(((d / r) ** 2).sum())
    n = (p - c) / r ** 2
    return p, n / np.linalg.norm(n)


# --- Paianjenel's frame ----------------------------------------------------------------------------------------------
PAIANJENEL = dict(
    name="Paianjenel",
    coat="shell",
    ceph=((0.0, -0.13, 0.265), (0.1, 0.1, 0.08)),
    face=((0.0, -0.19, 0.275), (0.09, 0.068, 0.078)),
    abd=((0.0, 0.105, 0.335), (0.168, 0.178, 0.165), (0, 0, 0)),
    # the four legs on +X: hip, knee, ankle, foot, bone; the lower legs slope out, never stand as columns
    legs=[((0.06, -0.17, 0.25), (0.15, -0.30, 0.44), (0.215, -0.44, 0.18), (0.235, -0.53, 0.011), "leg{s}"),
          ((0.08, -0.125, 0.255), (0.19, -0.19, 0.42), (0.265, -0.265, 0.17), (0.285, -0.30, 0.011), "leg{s}"),
          ((0.085, -0.085, 0.255), (0.20, 0.0, 0.41), (0.275, 0.115, 0.17), (0.295, 0.16, 0.011), "hind{s}"),
          ((0.066, -0.05, 0.25), (0.17, 0.14, 0.44), (0.225, 0.35, 0.18), (0.24, 0.47, 0.011), "hind{s}")],
    leg_r=(0.0165, 0.0145, 0.012, 0.0105),     # hip, knee, ankle, foot
    knuckle=0.0185,
    colours=dict(body="#EEE7D3", abd="#F0EADA", mark="#B4AEA2", mark2="#CEC8BC", leg="#E9E1CB", knuckle="#C9BB9A",
                 tip="#D8CDB2", fang="#C9BB9A", spin="#C9BB9A"),
    eye=dict(fill="#2A2420", glint="#FFFFFF", lid="#EEE7D3", ink="#2A2420", small="#3A322C", half=(0.021, 0.021),
             at=(0.46, 0.18), smalls=((0.3, 0.95, 0.46), (0.95, 0.62, 0.42), (1.05, 0.08, 0.4))),
    voxel=0.005,
)


def marbling(P, A, R):
    """Faint grey marbling down the abdomen's top: a soft chevron down the midline and streaks curving down the sides."""
    q = (P - A) / R
    top = smoothstep(-0.2, 0.25, q[:, 2])
    y = q[:, 1]
    # the midline mark: a chevron that widens toward the back, its edge waved
    w = 0.12 + 0.12 * smoothstep(-0.6, 0.4, y) + 0.05 * np.sin(y * 9)
    mid = inside(np.abs(q[:, 0]) - w, 0.06) * inside(np.abs(y) - 0.7, 0.08) * (q[:, 2] > 0.3)
    # streaks down the sides, each a curved band
    ang = np.arctan2(q[:, 0], q[:, 2])
    streak = np.zeros(len(P))
    for a0, y0 in ((0.75, -0.3), (0.8, 0.25), (1.15, -0.05)):
        d = np.minimum(np.abs(np.abs(ang) - a0 - 0.25 * (y - y0)), 9)
        streak = np.maximum(streak, inside(d - 0.08, 0.05) * inside(np.abs(y - y0) - 0.42, 0.08))
    return np.clip(mid * 1.0, 0, 1), np.clip(streak * top, 0, 1)


def spider(src, out, F, pattern=None, extras=None):
    """A cave spider on the generated insect skeleton: F is its frame (PAIANJENEL or Paienjenis's)."""
    C = F["colours"]
    k = Kit(src, coat=F["coat"])
    cc, cr = F["ceph"]
    fc, fr = F["face"]
    ac, ar, arot = F["abd"]
    ac, ar = np.array(ac), np.array(ar)
    # ---- the abdomen, the waist and the cephalothorax, the face in front of it on the head bone
    k.add("abdomen", ell(ac, ar, rot=arot, sub=5), C["abd"], "body")
    k.add("waist", tube([(0, cc[1] + 0.05, cc[2] + 0.01), (0, ac[1] - ar[1] * 0.7, ac[2] - 0.02)], [0.04, 0.05]),
          C["body"], "body")
    k.add("ceph", ell(cc, cr), C["body"], "body")
    k.add("face", ell(fc, fr), C["body"], "head")
    # fangs and palps under the face
    for s in (1, -1):
        k.add(f"fang{'R' if s > 0 else 'L'}", ell((0.022 * s, fc[1] - fr[1] * 0.55, fc[2] - fr[2] * 0.72),
                                                  (0.019, 0.02, 0.026), rot=(15, 0, 0)), C["fang"], "head")
    palp = [(0.045, fc[1] - 0.02, fc[2] - 0.02), (0.06, fc[1] - 0.075, fc[2] - 0.03),
            (0.055, fc[1] - 0.1, fc[2] - 0.085)]
    k.add("palp", tube(palp, [0.013, 0.012, 0.0115]), C["leg"], "head", mirror=True)
    k.add("palptip", ell(palp[-1], (0.016, 0.016, 0.014)), C["knuckle"], "head", mirror=True)
    # spinnerets: a small nub under the abdomen's back, for the back camera
    sp, sn = on_ell(ac, ar, (0, 0.8, -0.45))
    k.add("spinner", ell(sp - sn * 0.008, (0.03, 0.028, 0.024)), C["spin"], "body")
    # ---- eight legs: femur, knuckle, tibia, knuckle, foot
    r0, r1, r2, r3 = F["leg_r"]
    for i, (hip, knee, ankle, ft, bone) in enumerate(F["legs"]):
        hip, knee, ankle, ft = (np.array(p, float) for p in (hip, knee, ankle, ft))
        mid = knee + (ankle - knee) * 0.5 + np.array([0, 0, 0.0])
        k.add(f"leg{i}a", tube([hip, hip + (knee - hip) * 0.5 + (0, 0, 0.02), knee], [r0, r0 * 0.95, r1]),
              C["leg"], bone, mirror=True)
        k.add(f"leg{i}k", ell(knee, (F["knuckle"],) * 3), C["knuckle"], bone, mirror=True)
        k.add(f"leg{i}b", tube([knee, mid, ankle], [r1, r1 * 0.95, r2]), C["leg"], bone, mirror=True)
        k.add(f"leg{i}j", ell(ankle, (r2 * 1.35,) * 3), C["knuckle"], bone, mirror=True)
        k.add(f"leg{i}c", tube([ankle, ankle + (ft - ankle) * 0.55, ft], [r2, r2 * 0.92, r3]), C["tip"], bone,
              mirror=True)
    # ---- the abdomen's marks
    if pattern:
        pattern(k, F)
    else:
        def mid(P):
            return marbling(P, ac, ar)[0]
        def streaks(P):
            return marbling(P, ac, ar)[1]
        k.paint(streaks, C["mark2"], on=["abdomen"])
        k.paint(mid, C["mark"], on=["abdomen"])
    if extras:
        extras(k, F)
    # ---- the small eyes, round the two big ones, never blink
    E_ = F["eye"]
    for s in (1, -1):
        for j, (dx, dz, rr) in enumerate(E_["smalls"]):
            p, n = on_ell(fc, fr, (dx * s, -1, dz))
            k.decal(p, n, (E_["half"][0] * rr, E_["half"][0] * rr), small_eye(E_), eps=0.0025, rings=10, segs=36)
    k.build(voxel=F["voxel"], smooth=3, band=0.006, wband=0.05)
    board(k)

    lid, ink = srgb(E_["lid"]), srgb(E_["ink"])
    look_open = big_eye(E_)

    def lay(state):
        for s in (1, -1):
            p, n = on_ell(fc, fr, (E_["at"][0] * s, -1, E_["at"][1]))
            look = eye_look(state, look_open, lid, ink, line=0.16)
            lk = look if s > 0 else (lambda f: (lambda u, v: f(-u, v)))(look)
            k.decal(p, n, E_["half"], lk, eps=0.003, rings=20, segs=56)
    k.eye_states(lay)
    k.export(out)


def big_eye(E_):
    def look(u, v):
        c = np.tile(srgb(E_["fill"]), (len(u), 1))
        if "ring" in E_:
            c[u * u + v * v > 0.82 ** 2] = srgb(E_["ring"])
        if "pupil" in E_:
            c[u * u + v * v < 0.36 ** 2] = srgb(E_["pupil"])
        c[((u + 0.28) / 0.26) ** 2 + ((v - 0.3) / 0.26) ** 2 < 1] = srgb(E_["glint"])
        return c
    return look


def small_eye(E_):
    def look(u, v):
        c = np.tile(srgb(E_["small"]), (len(u), 1))
        c[((u + 0.2) / 0.38) ** 2 + ((v - 0.3) / 0.38) ** 2 < 1] = srgb(E_.get("smallglint", "#8C8478"))
        return c
    return look


def board(k):
    V = np.array([v.co[:] for v in k.ob.data.vertices])
    h, w, l = V[:, 2].max(), np.ptp(V[:, 0]), np.ptp(V[:, 1])
    sq = 1.3 * max(h, 0.85 * max(w, l))
    out_ = []
    for a in (31.5, -31.5):
        a = math.radians(a)
        out_.append(np.ptp(V[:, 0] * math.cos(a) + V[:, 1] * math.sin(a)))
    print("KIT: board: four-corner sum %.3f, true span %.3f, square %.3f (sum/square %.2f, span/square %.2f)"
          % (0.853 * w + 0.522 * l, max(out_), sq, (0.853 * w + 0.522 * l) / sq, max(out_) / sq))


if __name__ == "__main__":
    spider(*args(), PAIANJENEL)
