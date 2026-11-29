# The Gigantamax Hatterene sculpted from nothing on the skeleton and clips of the game's own export of the form
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/hatterenegmax.py -- <the export's Hatterene-Gmax.glb> <out.glb>
# Grown from hatterene.py (its face, its eyes and their five states, the line's way of making the gown's white claws),
# copied where the form's body differs (the base's hood, hat and tress are not this form's).
#
# The design, from the two pictures (they overrule the old C# sculptor, whose "blades sweeping up round her" and blue
# hat are not in them): a hunched witch of hair, seen in profile. Largest masses first, as shares of the height:
#   1. the gown, a great bulb like an onion leaning forward at its top (0.46 of the height tall, 0.37 wide), dark
#      maroon at its neck fading through pink to white low down, white flame-like curls up its sides;
#   2. the hood, a round dark plum cowl (0.43 tall, 0.41 wide) bent forward over the gown, its opening facing forward
#      and down, a small pale blue face looking out of it with a pink blush;
#   3. the hair, two thick dark ropes out of the hood's back: one (+X, the arm) runs back and down and ends in a long
#      pale blue sickle reaching nearly to the ground behind her; the other (-X) loops down beside the gown and ends in
#      a short pale blue hook curling up in front of her chest;
#   4. under the gown a white hem, a dark band at the ankle and a fringe of grey claws splayed on the ground, longest
#      behind;
#   5. a long thin dark spike hanging forward and down from under the chin, in front of the gown;
#   6. the kit's red clouds behind the hood's crown.
# The skeleton: body (0, 0, 0.5), head (0, -0.01, 0.58), armR (0.08, -0.01, 0.67): the same as the base's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, blade, slab, hull, srgb, inside, smoothstep, unit, eye_look, polygon, on_ell,
                       spline, max_cloud, MAX_RED, args)

# sampled from the pictures
HOOD, RIM, HAIR = "#6A5A66", "#3A3040", "#4E4352"        # the bell's outside, its dark inside, the ropes
FACE, BLUSH, INKH = "#BEC4DC", "#D496AA", "#1C1824"
SICKLE, SICKLETIP = "#C4D8EE", "#E6EEF8"
MAROON, COLLAR, PINK, PALE, WHITE = "#9D6F7B", "#643F4A", "#EABDC9", "#F2D7DE", "#ECE8EE"
BAND, FRINGE, FRINGETIP = "#7E5A66", "#9E9498", "#D8D2D6"
MARK = "#E58AA6"

# --- the frame ---------------------------------------------------------------------------------------------------
HC = np.array([0.0, -0.06, 0.8])          # the hood, bent forward over the gown
HR = np.array([0.245, 0.235, 0.235])      # a bell wider than the gown
TILT = 30                                 # the hood's opening turned down by this
FC = np.array([0.0, -0.16, 0.715])        # the face inside its opening, under the brim
FR = np.array([0.133, 0.093, 0.144])
OPEN_X, OPEN_Z, OPEN_DZ, DEPTH = 0.86, 0.78, -0.12, 0.62    # the opening's oval and how deep it goes, unit sphere
GC = np.array([0.0, 0.03, 0.37])          # the gown's bulb
GR = np.array([0.185, 0.175, 0.235])


def window(V):
    """The hood's front pushed in round an oval opening, where the face looks out (the base's, lower and wider)."""
    V = V.copy()
    m = inside((V[:, 0] / OPEN_X) ** 2 + ((V[:, 2] - OPEN_DZ) / OPEN_Z) ** 2 - 1, 0.12)
    m = m * smoothstep(0.0, -0.35, V[:, 1])
    V = V * (1 - DEPTH * m)[:, None]
    # the bell's top drawn forward over the opening, so its brim overhangs the brow
    V[:, 1] -= 0.38 * np.clip(V[:, 2] + 0.05, 0, 1) ** 1.2 * np.clip(-V[:, 1], 0, 1) ** 2 * (1 - m)
    return V


def onion(V):
    """The bulb: drawn in to a neck on top, full below its middle, narrowing to the hem."""
    V = V.copy()
    z = V[:, 2]
    w = 1 - 0.62 * np.clip(z, 0, 1) ** 1.7 + 0.08 * np.clip(-z, 0, 1) - 0.32 * np.clip(-z - 0.45, 0, 1) ** 1.2
    V[:, 0] *= w; V[:, 1] *= w
    return V


def sickle(k, name, root, ex, ez, length, width, colour, bone):
    """A pale blue sickle of hair: a crescent plate along ez from root, its belly toward ex, thick 0.032."""
    n = 18
    t = np.linspace(0, 1, n)
    belly = 0.3 * length * np.sin(np.pi * t) ** 1.1
    # swelling out of the rope to its full breadth a third of the way down, then drawn to a point
    half = width * 0.5 * np.sin(np.pi * np.clip(0.25 + t * 0.9, 0, 0.5)) ** 0.7 * (1 - t) ** 0.55 / 0.8 ** 0.55
    half = np.minimum(half, width * 0.5)
    outline = [(belly[i] + half[i], t[i] * length) for i in range(n)] + \
              [(belly[i] - half[i], t[i] * length) for i in range(n - 2, 0, -1)]
    k.add(name, slab(outline, root, ex, ez, 0.034), colour, bone, fuse=False, surface="hair")


def hatterene_gmax(src, out_path):
    k = Kit(src, coat="fur")

    # --- 1. the gown's bulb, leaning forward at its top; the collar at its neck --------------------------------------
    k.add("gown", ell(GC, GR, rot=(10, 0, 0), deform=onion, sub=5), PINK, "body")
    k.add("collar", ell((0.0, -0.04, 0.6), (0.1, 0.095, 0.06), rot=(14, 0, 0)), COLLAR, "body")
    k.add("hem", ell((0.0, 0.05, 0.13), (0.125, 0.12, 0.07)), WHITE, "body")
    k.add("band", ell((0.0, 0.055, 0.075), (0.108, 0.105, 0.04)), BAND, "body")
    # the gown's colours by height: maroon at the neck, pink, pale, white low down
    k.paint(lambda P: smoothstep(0.36, 0.52, P[:, 2]), MAROON, on=["gown"])
    k.paint(lambda P: smoothstep(0.3, 0.2, P[:, 2]), PALE, on=["gown"])
    k.paint(lambda P: smoothstep(0.22, 0.15, P[:, 2]), WHITE, on=["gown", "hem"])
    k.paint(lambda P: inside(P[:, 2] - 0.105, 0.003), BAND, on=["hem", "band"])

    # white flame-like curls up each side of the bulb (the base's claws, larger, three to a side)
    def curls(P):
        x, y, z = P[:, 0], P[:, 1] - GC[1], P[:, 2]
        ang = np.arctan2(np.abs(x), -y)                       # 0 at the front, pi behind, both sides alike
        a = ang * 0.18
        m = np.zeros(len(P))
        for (ca, cz, r) in ((0.2, 0.34, 0.055), (0.29, 0.27, 0.05), (0.38, 0.33, 0.045)):
            outer = np.hypot(a - ca, (z - cz) / 1.25) - r
            inner = np.hypot(a - (ca + 0.028), (z - cz - 0.03) / 1.25) - r * 0.9
            m = np.maximum(m, inside(outer, 0.003) * (1 - inside(inner, 0.003)))
        return m * inside(z - 0.46) * inside(0.2 - z)
    k.paint(curls, WHITE, on=["gown"])

    # --- 4. the fringe of grey claws splayed on the ground, longest behind ---------------------------------------------
    for i in range(11):
        a = 2 * math.pi * i / 11 + 0.3
        sx, sy = math.sin(a), -math.cos(a)                    # sy > 0 is behind
        reach = 0.18 + 0.07 * max(sy, 0) ** 1.5
        c = np.array([0.0, 0.055, 0.0])
        pts = [c + (0.085 * sx, 0.085 * sy, 0.06), c + (0.15 * sx, 0.15 * sy, 0.022),
               c + (reach * sx, reach * sy, 0.016), c + ((reach + 0.04) * sx, (reach + 0.04) * sy, 0.03)]
        k.add(f"fringe{i}", tube(pts, [0.032, 0.026, 0.019, 0.015]), FRINGE, "body")
    k.paint(lambda P: inside(np.hypot(P[:, 0], P[:, 1] - 0.055) * -1 + 0.17, 0.01) * inside(P[:, 2] - 0.05),
            FRINGETIP, on=["fringe"])

    # --- 2. the hood, its face, its rim ------------------------------------------------------------------------------
    k.add("hood", ell(HC, HR, rot=(TILT, 0, 0), deform=window, sub=5), HOOD, "head")
    k.add("face", ell(FC, FR, rot=(TILT * 0.6, 0, 0)), FACE, "head", surface="skin")
    # the bell's inside, dark: what the opening pushed in, in the hood's own (untilted) axes
    def hollow(P):
        q = P - HC
        ca, sa = math.cos(math.radians(TILT)), math.sin(math.radians(TILT))
        y = q[:, 1] * ca + q[:, 2] * sa; z = -q[:, 1] * sa + q[:, 2] * ca
        Q = np.stack([q[:, 0] / HR[0], y / HR[1], z / HR[2]], axis=1)
        return inside(np.linalg.norm(Q, axis=1) - 0.9, 0.04) * (y < 0.02)
    k.paint(hollow, RIM, on=["hood"])

    # --- 3. the hair: two thick ropes out of the hood's back, each swelling into a broad pale-blue blade, its face
    #        turned to the two board cameras (the plane's normal along (0.85, -0.52))
    # +X, the arm: back and down to a great sickle sweeping down behind her
    rope = [(0.1, 0.06, 0.86), (0.19, 0.18, 0.83), (0.25, 0.29, 0.74), (0.25, 0.34, 0.62)]
    k.add("ropeR", tube(rope, [0.045, 0.042, 0.04, 0.042]), HAIR, "armR")
    sickle(k, "sickleR", np.array([0.25, 0.34, 0.66]), unit(0.52, 0.85, 0.0), unit(0.05, -0.12, -1), 0.5, 0.125,
           SICKLE, "armR")
    # -X: down beside the gown, round under to its front, and a broad hook curling up before the chest
    loop_ = [(-0.1, 0.07, 0.84), (-0.24, 0.16, 0.72), (-0.29, 0.08, 0.52), (-0.25, -0.06, 0.38),
             (-0.17, -0.14, 0.36)]
    k.add("ropeL", tube(loop_, [0.045, 0.042, 0.04, 0.04, 0.042]), HAIR, "body")
    sickle(k, "sickleL", np.array([-0.17, -0.15, 0.34]), unit(-0.52, -0.85, 0), unit(0.1, -0.25, 1), 0.24, 0.12,
           SICKLE, "body")

    # --- 5. the long dark spike hanging forward from under the chin -----------------------------------------------------
    r0, r1 = np.array([0.07, -0.13, 0.55]), np.array([0.15, -0.42, 0.08])
    d = r1 - r0
    side = unit(*np.cross(d, (0, 0, 1)))
    k.add("spike", hull([r0 + side * 0.03, r0 - side * 0.03, r0 + (0, 0.025, 0.015), r0 + (0, -0.025, -0.008),
                         r0 + d * 0.5 + side * 0.018, r0 + d * 0.5 - side * 0.018, r0 + d * 0.5 + (0, 0, 0.014), r1]),
          HAIR, "body", fuse=False, surface="hair")

    # --- 6. the red clouds behind the hood's crown ----------------------------------------------------------------------
    #        two wisps in open air behind and above the hood, a puff's width clear of it, under its top
    #        beside the bell's back, out past its outline from both cameras: one off its -X shoulder, one off its +X
    for i, path in enumerate(([(-0.35, 0.0, 0.97), (-0.39, 0.05, 0.94), (-0.4, 0.1, 0.9), (-0.38, 0.14, 0.87),
                               (-0.35, 0.17, 0.85)],
                              [(0.33, 0.0, 0.97), (0.37, 0.05, 0.94), (0.38, 0.11, 0.9), (0.36, 0.16, 0.87)])):
        k.add(f"cloud{i}", max_cloud(path, 0.043), MAX_RED, "head", fuse=False, glow=MAX_RED)

    # --- the face's marks: a blush on each cheek, a small pink mark over each eye, a tiny mouth ------------------------
    for sx in (1, -1):
        bp, bn = on_ell(FC, FR, (0.55 * sx, -0.8, -0.35))
        k.decal(bp, bn, (0.032, 0.021), BLUSH, eps=0.002, rings=8, segs=32)
        mp, mn = on_ell(FC, FR, (0.36 * sx, -0.75, 0.6))
        k.decal(mp, mn, (0.016, 0.013), MARK, eps=0.002, rings=8, segs=32)
    I, L = srgb(INKH), srgb(FACE)
    def mouth(u, v):
        c = np.tile(L, (len(u), 1))
        c[(np.abs(v) < 0.4) & (np.abs(u) < 0.8)] = I
        return c
    mp, mn = on_ell(FC, FR, (0, -1, -0.5))
    k.decal(mp, mn, (0.016, 0.0072), mouth, eps=0.002, rings=8, segs=40)

    k.build(voxel=0.0078, smooth=4, band=0.007, wband=0.05)

    # --- the eyes: the base's narrow black almonds, outer corners raised, a white glint ---------------------------------
    K, W = srgb("#141018"), srgb("#FFFFFF")
    def eye(u, v):
        c = np.tile(L, (len(u), 1))
        vv = v - 0.22 * u
        c[np.abs(vv) < 0.82 * np.clip(1 - u * u, 0, 1) ** 0.6] = K
        c[((u + 0.15) / 0.22) ** 2 + ((vv - 0.2) / 0.3) ** 2 < 1] = W
        return c
    ep, en = on_ell(FC, FR, (0.42, -0.88, 0.12))
    def lay(state):
        k.decal(ep, en, (0.042, 0.029), eye_look(state, eye, L, I, line=0.16), eps=0.0018, rings=20, segs=56,
                mirror=True)

    k.eye_states(lay)
    k.export(out_path)


if __name__ == "__main__":
    hatterene_gmax(*args())
