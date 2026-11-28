# Jigglypuff-Carpathia (plan 46's Carpathian form, the doina singer), grown from Jigglypuff's script (jigglypuff.py,
# imported: its ball, ears and their lining, arms, feet and the way its face is laid) and from Igglybuff-Carpathia's
# (igglybuffcarpathia.py, imported: the line's cord, tassel, wrapped sheets, eyes and board check):
#   blender --background --factory-startup --python sculpts/jigglypuffcarpathia.py -- <Jigglypuff-Carpathia.glb> <out.glb>
# From its picture: cream wool with a soft fleece edge (the face left smooth); the ears lined dark; the curl of hair a
# twisted red-and-white cord wound into a spiral on the brow, its end running over the crown to a red-and-white
# tassel at the top on +X; a white headscarf with a red embroidered border over the back of the head behind the ears,
# knotted on the +X side under the ear with two short tails; red eyes (the line's, as the picture draws them, where
# Jigglypuff's are teal in a white ring) and a small open mouth. The ribbons of light are its song, an effect: left out.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, slab, outward, srgb, smoothstep, unit, sibling, args

j = sibling("jigglypuff")
ic = sibling("igglybuffcarpathia")

CREAM = "#F1E3C2"
LINING = "#3A3236"
RED, CORDWHITE = "#C42F38", "#F6F1E8"
SCARF, BORDER = "#FAF7F0", "#C2303A"
FOLD = "#DED6C8"
MOUTH, TONGUE = "#A8344A", "#EE8A9C"

C, R = j.C, j.R
CORD_R = 0.016                  # the cord's radius (two strands of 0.64 of it)
MOUTH_Z = -0.055


def fleece(base, amp, n=10, m=8, top=2.0):
    """A deform: the base's shape with soft lumps of wool, the face (the front above the belly's foot) left smooth for
    the eyes, the mouth and the cord, and everything above top (a height on the unit ball) smooth for what lies on
    it (a headscarf)."""
    def f(V):
        V = base(V)
        U = V / np.linalg.norm(V, axis=1, keepdims=True)
        th = np.arctan2(U[:, 1], U[:, 0]); ph = np.arccos(np.clip(U[:, 2], -1, 1))
        bump = np.abs(np.sin(n * th) * np.sin(m * ph))
        quiet = smoothstep(0.15, 0.45, -U[:, 1]) * smoothstep(-0.72, -0.5, U[:, 2])
        quiet = np.maximum(quiet, smoothstep(top - 0.2, top, U[:, 2]))
        return V * (1 + amp * bump * (1 - quiet))[:, None]
    return f


def curl_path(jm, at, radius, turns, lead, lift):
    """Jigglypuff's curl's path (copied from jigglypuff.add_curl): the lead, then wound flat into a spiral on the brow,
    counter-clockwise from its top into its middle."""
    cz = jm.C[2] + at[1] * jm.R[2]
    cs = jm.front(at[0], cz)
    n = jm.normal_at(cs)
    e1 = np.array([1.0, 0, 0]); e2 = np.cross(n, e1)
    if e2[2] < 0:
        e2 = -e2
    pts = list(lead)
    for t in np.linspace(0, 1, 30):
        a = math.pi * 0.5 + t * 2 * math.pi * turns
        r = radius * (1 - 0.8 * t)
        pts.append(jm.on_ball(cs + r * (math.cos(a) * e1 + math.sin(a) * e2), lift))
    return pts


def kerchief(tree, centre, front, bottom, lift, v0, v1, nu=73, nv=12, thick=0.006):
    """A cloth over the back of a head, as a sheet laid by rays from its middle: directions in a frame whose pole is
    straight back (+Y), each ray from the back's middle out to where front(u) or bottom(u) says the cloth ends;
    v0..v1 the share of that run it covers (the border is the run's end). Its seam points down."""
    gs = np.linspace(0, math.pi, 700)

    def dirs(g, ps):
        return np.stack([np.sin(g) * np.sin(ps), np.cos(g), np.sin(g) * np.cos(ps)], -1)

    def gmax(ps):
        D = dirs(gs, np.full_like(gs, ps))
        ok = (D[:, 1] > front(D)) & (D[:, 2] > bottom(D))
        bad = np.nonzero(~ok)[0]
        return gs[bad[0]] if len(bad) else math.pi

    def where(u, v):
        ps = math.pi + 2 * math.pi * u
        g = gmax(ps) * (v0 + (v1 - v0) * v)
        return centre, dirs(np.array(g), np.array(ps))
    return outward(ic.sheet(ic.wrapped(tree, where, lift), nu, nv, thick))


def scarf_front(D):
    """Over the crown between the ears (a band the front camera sees across the top of the head), behind the ears'
    roots, and forward down the +X side of the face to the knot at the cheek, clear of the eye."""
    return (-0.05 - 0.32 * np.clip(1 - np.abs(D[..., 0]) / 0.42, 0, 1)
            - 0.42 * np.clip((D[..., 0] - 0.55) / 0.3, 0, 1) ** 1.5)


def scarf_bottom(D):
    """Level with the middle of the head at the sides, dropping to the knot on +X and to a point at the back."""
    # (the hem falls steadily toward +X, so every run from the back's middle reaches the knot's corner)
    return (0.02 - 0.85 * np.clip(D[..., 0], 0, 1)
            - 0.36 * np.clip(D[..., 1] - 0.7, 0, 1) / 0.3 * (1 - np.clip(np.abs(D[..., 0]) / 0.5, 0, 1)))


def kerchief_point(tree, front, bottom, ps, share, lift):
    """The point of the kerchief's frame (as kerchief() lays it) at angle ps round its back middle and share of the
    run to its edge, lifted off the body; and whether that run ends at the hem (bottom) rather than the front edge."""
    gs = np.linspace(0, math.pi, 700)
    D = np.stack([np.sin(gs) * np.sin(ps), np.cos(gs), np.sin(gs) * np.cos(ps)], -1)
    ok = (D[:, 1] > front(D)) & (D[:, 2] > bottom(D))
    bad = np.nonzero(~ok)[0]
    i = bad[0] if len(bad) else len(gs) - 1
    hem = bool(D[i, 2] <= bottom(D[i]) + 1e-9)
    g = gs[i] * share
    d = np.array([math.sin(g) * math.sin(ps), math.cos(g), math.sin(g) * math.cos(ps)])
    return ic.cast(tree, C, d) + d * lift, hem


def add_scarf(k, tree):
    f, b = scarf_front, scarf_bottom
    # White, a thin red line of the folk border, white, and the red edge
    for nm, v0, v1, col, nv, l, t in (("scarf", 0.012, 0.75, SCARF, 11, 0.003, 0.005),
                                      ("scarfline", 0.75, 0.785, BORDER, 3, 0.0032, 0.0056),
                                      ("scarfgap", 0.785, 0.84, SCARF, 3, 0.003, 0.005),
                                      ("scarfborder", 0.84, 1.0, BORDER, 4, 0.0034, 0.0062)):
        k.add(nm, kerchief(tree, C, f, b, l, v0, v1, nv=nv, thick=t), col, "body", fuse=False, surface="cloth")
    # A row of small red diamonds along the hem, inside the thin line
    nd = 0
    for ps in np.linspace(math.pi * 0.25, math.pi * 1.75, 17):
        if not kerchief_point(tree, f, b, ps, 1.0, 0)[1]:
            continue
        pts = []
        for dps, ds in ((0.085, 0), (-0.085, 0), (0, 0.055), (0, -0.055)):
            for off in (0.005, 0.0092):
                pts.append(kerchief_point(tree, f, b, ps + dps, 0.67 + ds, off)[0])
        k.add(f"scarfdiamond{nd}", hull(pts), BORDER, "body", fuse=False, surface="cloth")
        nd += 1
    # One soft fold from the crown down through the back's middle to the point
    fold = [kerchief_point(tree, f, b, 0.0, s, 0.0075)[0] for s in np.linspace(0.72, 0.06, 9)]
    fold += [kerchief_point(tree, f, b, math.pi, s, 0.0075)[0] for s in np.linspace(0.06, 0.62, 7)]
    k.add("scarffold", outward(tube(fold, [0.0045] * len(fold), seg=10, per=3)), FOLD, "body", fuse=False,
          surface="cloth")
    # The knot at the +X cheek in front of the arm, and its two short tails hanging; their faces turned to the
    # front camera
    d = unit(0.78, -0.48, -0.4)
    knot = ic.cast(tree, C, d) + d * 0.012
    k.add("scarfknot", outward(ell(knot, (0.018, 0.019, 0.018), sub=3)), SCARF, "body", fuse=False, surface="cloth")
    ex, ez = unit(0.85, 0.52, 0), (0, 0, 1.0)
    n = np.cross(ex, ez)
    if n @ np.array([0.52, -0.85, 0]) < 0:
        n = -n
    o = knot + np.array([0.0, 0, -0.01])
    for i, outline in enumerate(([(-0.018, 0), (0.004, 0), (-0.004, -0.05), (-0.03, -0.046)],
                                 [(-0.002, 0), (0.02, 0), (0.034, -0.044), (0.01, -0.052)])):
        # Each a white tail on a red one a little larger behind it: the border round its edge
        big = np.array(outline) * 1.22 + np.array([0, 0.004])
        k.add(f"scarftail{i}r", slab(big, o + n * (0.006 + 0.002 * i), ex, ez, 0.005), BORDER, "body", fuse=False,
              surface="cloth")
        k.add(f"scarftail{i}w", slab(outline, o + n * (0.009 + 0.002 * i), ex, ez, 0.005), SCARF, "body", fuse=False,
              surface="cloth")


def add_cord(k, jm=j, at=(0.0, 0.5), radius=0.078, turns=1.25, knot=(0.085, 0.035), tassel_d=(0.8, 0.25, 0.45),
             tassel_len=0.085, rc=CORD_R, lead=None):
    """The curl as a twisted red-and-white cord, its lead from a tassel on the crown (none with tassel_len None, and
    then lead, if given, is the lead's points as shares of the ball: (x, y, z) taken onto it)."""
    top = jm.C[2] + jm.R[2]
    lift = rc * 0.6
    K = jm.on_ball((knot[0], knot[1], top), lift + 0.004)
    if lead is None:
        lead = [K, jm.on_ball((knot[0] * 0.5, -0.02, top), lift), jm.on_ball((0.01, -0.07, top), lift)]
    else:
        lead = [jm.on_ball(q, lift) for q in lead]
    pts = curl_path(jm, at, radius, turns, lead, lift)
    ic.cord(k, "cord", pts, rc, "body", (RED, CORDWHITE), taper=(1.0, 0.75))
    if tassel_len:
        ic.tassel(k, "tassel", K, tassel_d, tassel_len, 0.014, "body", (RED, CORDWHITE), n=6, spread=0.3)


def open_mouth(color):
    cc = srgb(color)

    def look(u, v):
        c = np.tile(cc, (len(u), 1))
        top = 0.55 - 0.25 * np.abs(np.sin(u * math.pi))
        m = (np.hypot(u / 0.95, (v - 0.2) / 1.2) < 1) & (v < top)
        c[m] = srgb(MOUTH)
        c[m & (np.hypot(u / 0.55, (v + 0.65) / 0.42) < 1)] = srgb(TONGUE)
        return c
    return look


if __name__ == "__main__":
    src, out = args()
    k = Kit(src, coat="fur")
    smooth = ell(C, R, deform=j.roundish, sub=5)
    tree = ic.caster(smooth)
    k.add("body", ell(C, R, deform=fleece(j.roundish, 0.018, top=-0.55), sub=5), CREAM, "body")
    j.add_ears(k, lining=LINING, color=CREAM)
    j.add_arms(k, color=CREAM)
    j.add_feet(k, color=CREAM)
    add_scarf(k, tree)
    add_cord(k)
    j.add_mouth(k, z=MOUTH_Z, half=(0.034, 0.028), look=open_mouth(CREAM))
    ob = k.build(voxel=0.0055, band=0.008)
    ic.board(ob, "Jigglypuff-Carpathia")
    k.eye_states(lambda s: j.lay_eyes(k, s, look=ic.ig.eye, lid=CREAM))
    k.export(out)
