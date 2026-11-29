# Urshifu's two Gigantamax forms sculpted on the skeleton and clips of the game's own exports of them (sculptkit.py).
# This script is the Single Strike Style's, and builds it under __main__; urshifurapidstrikegmax.py builds the Rapid
# Strike Style with the same function (urshifu_gmax) and a style of its own. Its frame is urshifu.py's, copied (that
# script's function reaches no colour or pose): the same deep chest under huge shoulders, the same round thighs in a
# wide stance, and through sibling("kubfu") the same brows, muzzle, tufts and clawed feet.
#   blender --background --factory-startup --python sculpts/urshifusinglestrikegmax.py -- <Urshifu-Single-Strike-Gmax.glb> <out.glb>
#
# The design, from the references, largest mass first: (1) a great pale bear of a body, white with a blush of mauve
# on the shoulders, huge arms with olive-yellow fists, one carried up before the chest (the art's raised fist, on
# +X); (2) the fur of its robe gone to flame: great spiky crimson flares off both hips, out and down, half the body's
# width each; a long dark maroon apron of ragged fur hanging between the legs to the ground; (3) its topknot grown to a
# long streamer rising up and back to +X off the crown, maroon at the root and black at its jagged branching end;
# (4) a head under a hood of dark maroon spiky fur, the face a tan mask with white eyes under dark brows and the muzzle;
# (5) crimson lightning down the chest (a zigzag down the middle and a V from the shoulders, branching), three crimson
# claw stripes down the front of each thigh, a crimson wrap round the raised forearm, crimson beads at the root of the
# lime-yellow claws. Three wisps of red cloud round the head, the face left clear.
# Reference ratios (3D picture, the streamer left out): head 0.2 of the height (made 0.25), shoulder width / height
# 0.75, hip flare reach / height 0.5 across.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, slab, ring_band, ribbon, outward, srgb, inside, unit, tri, args, sibling,
                       max_cloud, MAX_RED)

kb = sibling("kubfu")
hit, sk = kb.hit, kb.sk

SINGLE = dict(
    body="#ECE4EA", shoulder="#D9CCDA", streak="#B21A32", flare="#D63430", flare_dark="#9C1A2C",
    apron="#7A1A3A", hood="#5E1E3C", hood_dark="#2E1222", face="#B48448", fist="#CDB24A", claw="#CDD45A",
    bead="#C8202E", wrap="#C02634", eye="#F6F2EA", brow="#2A1018",
    raised=1,              # which fist is carried up before the chest (+X: the front camera's side)
    hair="streamer", flare_kind="spikes", apron_kind="slab", toes="beads", clouds=3,
)


def segment_mask(P, a, b, w, edge=0.003):
    """Points within w of the segment a-b in x and z (a stroke of paint seen from the front)."""
    a, b = np.array(a, float), np.array(b, float)
    q = P[:, [0, 2]]
    d = b - a
    t = np.clip(((q - a) @ d) / (d @ d), 0, 1)
    dist = np.linalg.norm(q - (a + t[:, None] * d), axis=1)
    return inside(dist - w, edge)


def strokes(P, segs, w):
    m = np.zeros(len(P))
    for a, b in segs:
        m = np.maximum(m, segment_mask(P, a, b, w))
    return m


def white_eye(u, v):
    """A white eye with a small dark pupil toward the nose (u outward, v up)."""
    c = np.tile(srgb("#F6F2EA"), (len(u), 1))
    c[((u + 0.2) / 0.36) ** 2 + ((v + 0.05) / 0.42) ** 2 < 1] = kb.INK
    return c


def urshifu_gmax(src, out_path, st):
    k = Kit(src, coat="fur")
    H = np.array([0.0, -0.085, 0.8])          # the head's middle (its bone is at 0, -0.03, 0.7)
    HR = np.array([0.13, 0.122, 0.13])
    rs = st["raised"]

    # --- (1) the trunk: a deep chest under huge shoulders, a heavy belly --------------------------------------------
    k.add("chest", ell((0, -0.015, 0.6), (0.21, 0.155, 0.135)), st["body"], "body")
    k.add("belly", ell((0, 0.0, 0.46), (0.175, 0.145, 0.14)), st["body"], "body")
    k.add("neck", ell((0, -0.04, 0.69), (0.115, 0.1, 0.07)), st["body"], "body")
    front = lambda P: inside(P[:, 1] + 0.04, 0.004)
    back = lambda P: inside(-0.04 - P[:, 1], 0.004)
    # lightning down the chest: a zigzag down the middle, a V from the shoulders, short branches; and on the back
    zig = [((0.0, 0.66), (0.03, 0.6)), ((0.03, 0.6), (-0.02, 0.55)), ((-0.02, 0.55), (0.025, 0.49)),
           ((0.025, 0.49), (0.0, 0.42))]
    vee = []
    for s in (1, -1):
        vee += [((0.17 * s, 0.7), (0.1 * s, 0.6)), ((0.1 * s, 0.6), (0.06 * s, 0.5)), ((0.06 * s, 0.5), (0.02 * s, 0.43)),
                ((0.1 * s, 0.6), (0.15 * s, 0.56)), ((0.065 * s, 0.52), (0.11 * s, 0.47))]
    k.paint(lambda P: strokes(P, zig + vee, 0.013) * front(P), st["streak"], on=["chest", "belly", "neck"])
    bk = []
    for s in (1, -1):
        bk += [((0.16 * s, 0.68), (0.07 * s, 0.56)), ((0.07 * s, 0.56), (0.05 * s, 0.46)), ((0.1 * s, 0.6), (0.15 * s, 0.55))]
    k.paint(lambda P: strokes(P, bk, 0.013) * back(P), st["streak"], on=["chest", "belly"])

    # --- huge shoulders and arms: one fist carried up before the chest, the other forward and down -----------------
    for s, bone in ((1, "armR"), (-1, "armL")):
        m = np.array([s, 1, 1.0])
        up = (s == rs)
        k.add("shoulder" + bone[-1], ell(np.array((0.21, 0.0, 0.64)) * m, (0.12, 0.12, 0.11)), st["shoulder"], bone)
        if up:
            pts, FC = [(0.21, 0.0, 0.63), (0.29, -0.08, 0.54), (0.25, -0.2, 0.6)], np.array((0.215, -0.27, 0.635))
        else:
            pts, FC = [(0.21, 0.0, 0.62), (0.275, -0.07, 0.52), (0.21, -0.2, 0.465)], np.array((0.17, -0.26, 0.45))
        k.add("arm" + bone[-1], tube([np.array(p) * m for p in pts], [0.1, 0.085, 0.068]), st["body"], bone)
        FC = FC * m
        k.add("fist" + bone[-1], ell(FC, (0.068, 0.064, 0.066)), st["fist"], bone)
        for i, dz in enumerate((0.032, 0.0, -0.032)):
            k.add(f"knuckle{bone[-1]}{i}", ell(FC + np.array([0.012 * s, -0.055, dz]), (0.032, 0.021, 0.017)),
                  st["fist"], bone)
        if up and st.get("wrap"):
            # the wrap round the raised forearm
            a, b = np.array(pts[1]) * m, np.array(pts[2]) * m
            for f in (0.45, 0.75):
                k.add(f"wrap{bone[-1]}{f}", ring_band(a + (b - a) * f, b - a, 0.077, 0.03, thick=0.012),
                      st["wrap"], bone, fuse=False)

    # --- huge round thighs in a wide stance, white shins, the claw stripes, the beads at the claws' roots ----------
    for s, bone in ((1, "legR"), (-1, "legL")):
        m = np.array([s, 1, 1.0])
        k.add("thigh" + bone[-1], ell(np.array((0.165, 0.0, 0.31)) * m, (0.145, 0.155, 0.16)), st["body"], bone)
        k.add("shin" + bone[-1], tube([np.array(p) * m for p in [(0.21, -0.02, 0.2), (0.245, -0.02, 0.1),
                                                                  (0.255, -0.02, 0.06)]], [0.088, 0.078, 0.072]),
              st["body"], bone)
        F = np.array((0.26, -0.05, 0.036)) * m
        kb.clawed_foot(k, bone, F, (0.078, 0.098, 0.04), s, st["body"], st["claw"], 0.065, 0.026, 0, tag="claw")
        if st["toes"] == "beads":
            for i, dx in enumerate((-0.7, 0.0, 0.7)):
                k.add(f"bead{bone[-1]}{i}", ell(F + np.array([dx * 0.078 * s, -0.07, 0.006]), (0.024, 0.022, 0.022)),
                      st["bead"], bone)
        else:
            k.add("cuff" + bone[-1], ring_band(np.array((0.255, -0.025, 0.085)) * m, (0, 0, 1), 0.078, 0.034,
                                               thick=0.012), st["bead"], bone, fuse=False)
        # three claw stripes down the front of the thigh, toward the side the front camera sees
        C = np.array((0.165, 0.0, 0.31)) * m
        def stripes(P, C=C, s=s):
            a = np.arctan2(P[:, 0] - C[0], -(P[:, 1] - C[1])) * s       # 0 straight ahead, up toward the outside
            z = P[:, 2]
            m_ = np.zeros(len(P))
            w = 0.16 * np.clip((z - 0.15) / 0.25, 0.3, 1.0)          # wide at the top, tapering to a point below
            for a0 in (0.0, 0.5, 1.0):
                m_ = np.maximum(m_, inside(np.abs(a - a0) - w, 0.004))
            return m_ * inside(z - 0.43, 0.004) * inside(0.15 - z, 0.004) * inside(P[:, 1] - 0.03, 0.004)
        k.paint(stripes, st["streak"], on=["thigh" + bone[-1], "shin" + bone[-1]])

        # (2) the flares of fur off the hips, out and down
        if st["flare_kind"] == "spikes":
            # a fan of broad flame-like spikes round the hip's outer side, from high and forward to low and back,
            # each from inside the hip; an inner ring of darker, shorter ones behind
            for i, a in enumerate(np.linspace(70, -75, 9)):
                r = math.radians(a)
                for j, (rear, L, W, col) in enumerate(((0.25, 0.2, 0.095, st["flare"]),
                                                       (0.85, 0.15, 0.08, st["flare_dark"]))):
                    if j and i % 2:
                        continue
                    d = np.array([math.cos(r), rear * (0.6 + 0.4 * math.cos(r)), math.sin(r)])
                    o = np.array([0.2, 0.03 + 0.03 * j, 0.33]) + 0.06 * d
                    L_ = L * (1.0 if abs(a) < 50 else 0.8) * (1.1 if i % 2 else 1.0)
                    sk.spike(k, f"flare{bone[-1]}{j}{i}", o * m, d * m, L_, W, 0.03, bone, col, mid=0.3, belly=0.8)
        else:
            # rounded lobes, a scalloped fan of water
            # radiating out from the hip in its own plane (its faces to the front and the back cameras), alternately
            # deep and bright, an inner ring of smaller ones over their roots
            for i, a in enumerate(np.linspace(-65, 75, 8)):
                r = math.radians(a)
                for j, (L, W, R0, col) in enumerate(((0.095, 0.052, 0.13, st["flare"] if i % 2 else st["flare_dark"]),
                                                     (0.06, 0.04, 0.07, st["flare_dark"] if i % 2 else st["flare"]))):
                    d = unit(math.cos(r), 0.12, math.sin(r))
                    fn = unit(0.15, -1, 0.0)
                    sd = np.cross(fn, d); sd /= np.linalg.norm(sd)
                    fn = np.cross(d, sd)
                    c = np.array([0.22, 0.03 - 0.012 * j, 0.33]) + d * R0
                    V, F_ = ell((0, 0, 0), (L, W, 0.02 + 0.004 * j), sub=3)
                    V = c + V[:, :1] * d + V[:, 1:2] * sd + V[:, 2:3] * fn
                    k.add(f"lobe{bone[-1]}{j}{i}", outward((V * m, F_)), col, bone, fuse=False)

    # --- (2) the long apron of fur hanging between the legs, its hem in points ---------------------------------------
    hem = []
    xs = np.linspace(0.12, -0.12, 9)
    for i, x in enumerate(xs):
        hem.append((x, 0.04 + (0.0 if i % 2 == 0 else 0.07)))
    jags = [(0.16, 0.39), (0.12, 0.33), (0.165, 0.26), (0.115, 0.2), (0.14, 0.13)]
    outline = ([(-0.14, 0.47), (0.0, 0.44), (0.14, 0.47)] + jags + hem + [(-x, z) for x, z in jags[::-1]])
    k.add("apron", slab(outline, (0, -0.18, 0.0), (1, 0, 0), unit(0, 0.07, 1), 0.028), st["apron"], "body",
          fuse=False)
    k.add("aprontop", ell((0, -0.125, 0.43), (0.115, 0.05, 0.06)), st["apron"], "body")
    if st["apron_kind"] == "slab":
        # ragged tatters of the robe hanging behind the waist, for the back camera
        for i, (x, L) in enumerate(((-0.1, 0.2), (-0.035, 0.24), (0.035, 0.22), (0.1, 0.19))):
            sk.spike(k, f"tatter{i}", (x, 0.11, 0.44), (x * 1.5, 0.45, -1), L, 0.06, 0.022, "body", st["apron"],
                     mid=0.3, belly=0.8)
    if st["apron_kind"] == "tails":
        # long tails of the robe flowing down the back and out to +X
        for i, (x0, path) in enumerate([(0.06, [(0.06, 0.13, 0.42), (0.12, 0.24, 0.3), (0.1, 0.3, 0.15), (0.2, 0.36, 0.06)]),
                                        (-0.06, [(-0.06, 0.13, 0.42), (-0.1, 0.24, 0.28), (-0.05, 0.3, 0.12), (0.05, 0.36, 0.04)])]):
            k.add(f"tailrobe{i}", ribbon(path, [0.11, 0.1, 0.07, 0.0], thick=0.02, face=(0.6, 0.8, 0.0)),
                  st["apron"], "body", fuse=False)

    # --- (4) the head: a tan face under a hood of dark spiky fur ---------------------------------------------------
    HEAD = ell(H, HR)
    k.add("head", HEAD, st["hood"], "head")
    # the face: a tan mask over the front of the head, below the hood's line
    def face(P):
        q = P - H
        r = np.hypot(q[:, 0] / 0.115, (q[:, 2] + 0.012) / 0.1)
        return inside(r - 1, 0.006) * inside(q[:, 1] + 0.06, 0.006)
    k.paint(face, st["face"], on=["head"])
    kb.spikes(k, H, st["crown"], st["hood_dark"], tag="crown")
    kb.spikes(k, H, [((0.1, 0.02, 0.08), (0.9, 0.35, 0.75), 0.085, 0.042, 0.019),
                     ((0.125, 0.03, 0.01), (1, 0.4, 0.15), 0.08, 0.04, 0.019),
                     ((0.075, 0.105, 0.03), (0.45, 1, 0.3), 0.085, 0.042, 0.019),
                     ((0.065, 0.115, -0.05), (0.4, 1, -0.3), 0.085, 0.042, 0.019),
                     ((0.12, 0.04, -0.065), (0.9, 0.4, -0.5), 0.075, 0.037, 0.018)], st["hood"], tag="hood",
              mirror=True)
    kb.MUZZLE = st["face"]
    MZ = H + (0, -0.118, -0.048)
    kb.muzzle_face(k, MZ, (0.06, 0.052, 0.05), MZ + (0, -0.032, 0.023), (0.021, 0.014), MZ + (0, -0.032, -0.025),
                   (0.031, 0.017))

    # --- (3) the hair: a streamer rising up and back to +X, or long hair streaming down the back --------------------
    if st["hair"] == "streamer":
        root = H + np.array([0.03, 0.075, 0.1])
        path = [root, root + (0.05, 0.11, 0.08), root + (0.13, 0.22, 0.12), root + (0.24, 0.33, 0.12)]
        k.add("streamroot", ell(root - (0, 0.01, 0.01), (0.032, 0.032, 0.028)), st["hood"], "head")
        k.add("stream", ribbon(path[:3], [0.06, 0.075, 0.07], thick=0.024, face=(0.25, -0.15, 1)), st["apron"],
              "head", fuse=False)
        k.add("streamtip", ribbon([path[2] - (0.012, 0.012, 0.0), path[3]], [0.072, 0.0], thick=0.026,
                                  face=(0.25, -0.15, 1)), st["hood_dark"], "head", fuse=False)
        sk.spike(k, "branch0", path[2] + (0.0, 0.0, 0.01), (0.35, 0.45, 0.8), 0.1, 0.034, 0.017, "head",
                 st["hood_dark"], mid=0.3)
        sk.spike(k, "branch1", path[2] + (0.04, 0.05, -0.01), (0.8, 0.5, -0.2), 0.09, 0.032, 0.016, "head",
                 st["hood_dark"], mid=0.3)
    else:
        hc = H + np.array([0.0, 0.06, 0.09])
        k.add("hair", tube([hc, hc + (0.01, 0.1, 0.0), hc + (0.03, 0.17, -0.12), hc + (0.06, 0.2, -0.3),
                            hc + (0.12, 0.24, -0.45), hc + (0.2, 0.22, -0.52)], [0.048, 0.046, 0.04, 0.032, 0.022, 0.012]),
              st["apron"], "head")
        # wavy strands of water off the shoulders, down the sides, their ends curling out
        for s, bone in ((1, "armR"), (-1, "armL")):
            m = np.array([s, 1, 1.0])
            k.add("wave" + bone[-1], tube([np.array(p) * m for p in [(0.2, 0.1, 0.66), (0.31, 0.12, 0.56),
                                                                      (0.3, 0.1, 0.42), (0.36, 0.08, 0.34),
                                                                      (0.4, 0.05, 0.38)]],
                                          [0.04, 0.036, 0.03, 0.022, 0.014]), st["flare"], bone)

    # --- the eyes: white and fierce under heavy dark brows, on the tan mask -----------------------------------------
    de = unit(0.35, -0.93, 0.05)
    E = hit(HEAD, H + (0.055, -0.5, 0.014), (0, 1, 0))
    lay = kb.brow_eyes(k, HEAD, E, de, (0.028, 0.027), 0.3, 0.45, srgb(st["face"]), st["brow"], 0.018,
                       look=white_eye, line_col=kb.INK)

    # --- the red clouds: a wisp at each side of the head, trailing up and back, and (Single Strike) one behind -----
    for s in (1, -1):
        pts = [(s * x, y, z) for x, y, z in ((0.235, -0.02, 0.83), (0.265, 0.04, 0.84), (0.27, 0.1, 0.855),
                                             (0.25, 0.15, 0.875))]
        k.add(f"cloud{'R' if s > 0 else 'L'}", max_cloud(pts, 0.05), MAX_RED, "head", fuse=False, glow=MAX_RED)
    if st["clouds"] > 2:
        pts = [(-0.14, 0.2, 0.93), (-0.08, 0.25, 0.95), (-0.02, 0.27, 0.97)]
        k.add("cloudB", max_cloud(pts, 0.045), MAX_RED, "head", fuse=False, glow=MAX_RED)

    k.build(voxel=0.008, smooth=4, band=0.005, wband=0.06)
    k.eye_states(lay)
    k.export(out_path)


SINGLE["crown"] = [((0.0, 0.0, 0.125), (0.1, 0.35, 1), 0.12, 0.048, 0.021),
                   ((-0.055, 0.03, 0.11), (-0.45, 0.45, 1), 0.1, 0.044, 0.02),
                   ((0.06, 0.02, 0.11), (0.5, 0.2, 1), 0.08, 0.04, 0.019)]


if __name__ == "__main__":
    urshifu_gmax(*args(), SINGLE)
