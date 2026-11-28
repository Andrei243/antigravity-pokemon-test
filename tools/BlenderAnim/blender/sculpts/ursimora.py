# Ursimora sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ursimora.py -- <the export's Ursimora.glb> <out.glb>
# Carpathia No. 10238, the third of the Fates, the cutter (Psychic / Ghost). From its picture: a tall hooded old
# creature that hovers, its robe fading into evening mist. A deep violet hood edged in silver, two long wispy pale
# ears flung out of its sides; out of its opening an old, gentle grey face with a long muzzle and a dark plum nose,
# eyes half closed in darker grey sockets, a small smile and pale whiskery fur under the chin; long pale grey hair
# falling from the hood down the chest; a deep violet scarf at the throat. A violet mantle with a silver hem over a
# violet robe open down the front on a dark grey undergown, silver bands along the opening, the hem and the cuffs of
# its wide bell sleeves, silver curls of embroidery round it; a dark sash. Pale hands: silver shears in one at the
# chest, the end of a glowing golden thread in the other. Below the hem the robe turns to mist: violet to blue-grey
# lobes that curl out and hang. The skeleton is a hovering one (root, body, head, two arms): the shears are on +X,
# where the game's front camera looks, the thread's end in the -X hand, both at chest height under the face.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, blade, hull, lathe, ring_band, srgb, inside, smoothstep, unit, eye_look,
                       polygon, outward, args)

# --- colours, sampled from the picture -----------------------------------------------------------------------------
ROBE, ROBEDEEP, UNDER, SILVER = "#6C4E96", "#4F3876", "#4E4C5A", "#D4D4E2"
FACE, MUZZLE, SOCKET, NOSE = "#ACA3B8", "#C9C1CE", "#857B93", "#46323F"
HAIR, EAR, SCARF, SASH = "#CDC8D8", "#B8ADC8", "#503672", "#3E2E58"
MIST, MISTBLUE, MISTTEAL = "#7E6AAE", "#7D8FB0", "#88A4AE"
GOLD, STEEL, INK = "#F4C44A", "#C6CAD8", "#241A2A"

# --- the frame (joints: body (0, 0, 0.921), head (0, -0.01, 1.191), arms (+-0.08, 0, 1.101); it hovers from 0.15)
HC = np.array([0.0, 0.01, 1.27])         # the hood
HR = np.array([0.142, 0.15, 0.152])
FC = np.array([0.0, -0.082, 1.245])      # the face in its opening
FR = np.array([0.082, 0.072, 0.086])
MC = np.array([0.0, -0.162, 1.218])      # the long muzzle, tipped down a little
MR = np.array([0.047, 0.058, 0.043])
HAND_R = np.array([0.125, -0.215, 0.975])   # the shears' hand
HAND_L = np.array([-0.185, -0.225, 1.06])   # the thread's hand, a little raised


def on_ell(c, r, d):
    """The point of an ellipsoid (centre c, radii r) along direction d from its centre, and its normal there."""
    d = np.array(d, float); c = np.array(c, float); r = np.array(r, float)
    p = c + d / math.sqrt(((d / r) ** 2).sum())
    n = (p - c) / r ** 2
    return p, n / np.linalg.norm(n)


def window(V):
    """The hood's front pushed in round an oval opening, where the face looks out."""
    V = V.copy()
    m = inside((V[:, 0] / 0.62) ** 2 + ((V[:, 2] + 0.06) / 0.64) ** 2 - 1, 0.25) * smoothstep(0.0, -0.45, V[:, 1])
    return V * (1 - 0.36 * m)[:, None]


def bell(V):
    """The robe: narrow at the chest, swelling to its hem."""
    V = V.copy()
    V[:, 2] = np.maximum(V[:, 2], -0.72)          # a flat hem, wide, not drawn in under the robe
    w = 1 - 0.3 * np.clip(V[:, 2], 0, 1) ** 1.3 + 0.55 * np.clip(-V[:, 2], 0, 1) ** 1.3
    V[:, 0] *= w; V[:, 1] *= w
    return V


def torus(c, axis, R, r, seg=40, rings=16):
    """A ring: a circle of radius r turned round an axis at R (a lathe of a closed circle)."""
    prof = [(R + r * math.cos(t), r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, rings + 1)]
    return lathe(c, axis, prof, seg=seg)


def board(k):
    """The game's board check: the four-corner sum and the true span at its camera's angle, against the square."""
    V = np.array([v.co[:] for v in k.ob.data.vertices])
    h = V[:, 2].max(); w = np.ptp(V[:, 0]); l = np.ptp(V[:, 1])
    sq = 1.3 * max(h, 0.85 * max(w, l))
    a = math.radians(31.5)
    span = max(np.ptp(V[:, 0] * math.cos(a) + V[:, 1] * math.sin(a)), np.ptp(V[:, 0] * math.cos(a) - V[:, 1] * math.sin(a)))
    print(f"KIT: board: square {sq:.3f}; sum {0.853 * w + 0.522 * l:.3f} ({(0.853 * w + 0.522 * l) / sq:.2f});"
          f" true span {span:.3f} ({span / sq:.2f})")


def ursimora(src, out):
    k = Kit(src, coat="cloth")

    # --- the hood, its opening edged in silver, curls of silver on its back
    k.add("hood", ell(HC, HR, deform=window, sub=5), ROBE, "head")
    def rim(P):
        Q = (P - HC) / HR
        e = (Q[:, 0] / 0.62) ** 2 + ((Q[:, 2] + 0.06) / 0.64) ** 2
        return inside(e - 1.42, 0.04) * (1 - inside(e - 1.02, 0.04)) * inside(Q[:, 1] + 0.15, 0.06) * inside(-Q[:, 2] - 0.98)
    k.paint(rim, SILVER, on=["hood"])
    def hoodcurls(P):
        m = np.zeros(len(P))
        # two open curls of different sizes, off the middle, so the hood's back is no face from behind
        for d_, r0, turn in (((0.3, 0.85, 0.42), 0.034, 0.6), ((-0.62, 0.55, -0.2), 0.022, 2.6)):
            p, _ = on_ell(HC, HR, unit(*d_))
            off = P - p
            dd = np.linalg.norm(off, axis=1)
            gap = np.cos(np.arctan2(off[:, 2], off[:, 0] * np.sign(d_[0])) - turn) > 0.55
            m = np.maximum(m, inside(np.abs(dd - r0) - 0.0065, 0.003) * inside(dd - r0 * 1.8) * (~gap))
        return m
    k.paint(hoodcurls, SILVER, on=["hood"])

    # --- the face: grey, a long muzzle tipped down, paler, a dark plum nose; pale whiskery fur under the chin
    k.add("face", ell(FC, FR), FACE, "head", surface="fur")
    k.add("muzzle", ell(MC, MR, rot=(12, 0, 0)), MUZZLE, "head", surface="fur")
    k.paint(lambda P: inside(np.linalg.norm((P - MC) / (MR * 1.05), axis=1) - 1, 0.004) * (P[:, 1] < FC[1] - 0.03),
            MUZZLE, on=["muzzle", "face"])
    for i, (x, y, z, r) in enumerate(((0.0, -0.13, 1.175, 0.034), (0.04, -0.115, 1.18, 0.028), (-0.04, -0.115, 1.18, 0.028),
                                      (0.0, -0.12, 1.15, 0.026))):
        k.add(f"chin{i}", ell((x, y, z), (r * 1.1, r, r * 1.2)), HAIR, "head", surface="fur")
    k.add("nose", ell(MC + (0, -0.057, -0.011), (0.026, 0.02, 0.021)), NOSE, "head", fuse=False, surface="skin")

    # --- the ears: long wispy blades flung out of the hood's sides and back a little, pale lilac-grey
    for s, nm in ((1, "R"), (-1, "L")):
        # broad soft ears out of slits in the hood's sides, flaring up and out, their tips frayed into wisps
        pts = [(0.1 * s, 0.03, 1.35), (0.16 * s, 0.05, 1.385), (0.21 * s, 0.075, 1.405), (0.245 * s, 0.095, 1.405)]
        k.add("ear" + nm, blade(pts, [0.046, 0.05, 0.034, 0.01], unit(0, 1, -0.15), 0.38), EAR, "head",
              surface="fur")
        for j, (dz, dx) in enumerate(((0.0, 0.0), (-0.03, -0.02))):
            b0 = np.array(((0.22 + dx) * s, 0.08, 1.39 + dz))
            k.add(f"wisp{nm}{j}", blade([b0, b0 + (0.045 * s, 0.02, -0.03), b0 + (0.07 * s, 0.035, -0.08)],
                                        [0.02, 0.015, 0.006], unit(0, 1, 0.0), 0.55), EAR, "head", surface="fur")

    # --- the scarf at the throat, the mantle with its silver hem, the robe and its mist
    k.add("scarf", ell((0, -0.035, 1.125), (0.118, 0.105, 0.052)), SCARF, "body")
    k.add("mantle", ell((0, 0.012, 1.055), (0.215, 0.16, 0.112)), ROBE, "body")
    k.add("robe", ell((0, 0.02, 0.7), (0.212, 0.182, 0.43), deform=bell), ROBE, "body")
    k.add("skirt", ell((0, 0.03, 0.34), (0.285, 0.255, 0.1)), MIST, "body")
    # the mist's tongues: many, short and flowing out round the hem, swirling sideways, as fog at the robe's foot
    for i in range(15):
        a = 2 * math.pi * i / 15 + 0.3
        cx, cy = math.sin(a), -math.cos(a)
        curl = 0.05 * math.sin(3 * a + 1)
        R0 = 0.22 + 0.025 * math.sin(5 * a)
        pts = [(R0 * cx, 0.03 + R0 * 0.9 * cy, 0.34), ((R0 + 0.06) * cx + curl * cy, 0.03 + (R0 + 0.055) * 0.9 * cy - curl * cx, 0.27),
               ((R0 + 0.11) * cx - curl * cy, 0.03 + (R0 + 0.1) * 0.9 * cy + curl * cx, 0.225),
               ((R0 + 0.14) * cx + 1.6 * curl * cy, 0.03 + (R0 + 0.13) * 0.9 * cy - 1.6 * curl * cx, 0.2)]
        k.add(f"mist{i}", tube(pts, [0.062, 0.048, 0.03, 0.012]), MIST, "body")
    # the robe's front open on the dark undergown, silver bands along the opening, a dark sash
    def ang(P):
        return np.arctan2(P[:, 0], -(P[:, 1] - 0.02))
    def opening(P, extra):
        z = P[:, 2]
        wa = 0.22 + 0.42 * smoothstep(1.02, 0.48, z) + extra
        return inside(np.abs(ang(P)) - wa, 0.004) * inside(z - 1.0) * inside(0.47 - z) * (P[:, 1] < 0.0)
    k.paint(lambda P: opening(P, 0.13), SILVER, on=["robe", "mantle", "skirt"])
    k.paint(lambda P: opening(P, 0.0), UNDER, on=["robe", "mantle", "skirt"])
    k.paint(lambda P: opening(P, 0.0) * inside(np.abs(P[:, 2] - 0.86) - 0.022, 0.003), SASH, on=["robe"])
    # the mantle's silver hem round the shoulders, the robe's silver hem, the mist below it
    def mantlehem(P):
        z = P[:, 2]; rr = np.hypot(P[:, 0] / 0.215, (P[:, 1] - 0.012) / 0.16)
        return inside(np.abs(z - 0.985) - 0.014, 0.003) * inside(0.86 - rr, 0.02) * (1 - opening(P, 0.13))
    k.paint(mantlehem, SILVER, on=["mantle", "robe"])
    k.paint(lambda P: inside(np.abs(P[:, 2] - 0.49) - 0.017, 0.003), SILVER, on=["robe", "skirt"])
    def mist(P):
        return smoothstep(0.475, 0.455, P[:, 2])
    k.paint(mist, MIST, on=["robe", "skirt", "mist"])
    k.paint(lambda P: smoothstep(0.38, 0.27, P[:, 2]), MISTBLUE, on=["skirt", "mist"])
    k.paint(lambda P: smoothstep(0.24, 0.18, P[:, 2]) * (np.sin(ang(P) * 5) > 0.2), MISTTEAL, on=["mist"])
    # silver curls of embroidery round the robe's sides and back, and on the mantle
    def curls(P):
        m = np.zeros(len(P))
        for a0, z0, r0, turn in ((1.35, 0.74, 0.036, 0.0), (-1.35, 0.74, 0.036, 3.1), (2.3, 0.62, 0.04, 1.6),
                                 (-2.3, 0.62, 0.04, 1.5), (3.14, 0.8, 0.04, 2.4), (2.2, 1.04, 0.032, 0.8),
                                 (-2.2, 1.04, 0.032, 2.3)):
            rad = 0.2 if z0 > 0.9 else 0.22
            dx, dz = (ang(P) - a0) * rad, P[:, 2] - z0
            dd = np.hypot(dx, dz)
            gap = np.cos(np.arctan2(dz, dx) - turn) > 0.55        # an open curl, not a ring
            m = np.maximum(m, inside(np.abs(dd - r0) - 0.007, 0.003) * inside(dd - r0 * 1.6) * (~gap)
                           * inside(np.abs(P[:, 2] - z0) - 0.06))
        return m * (1 - opening(P, 0.13))
    k.paint(curls, SILVER, on=["robe", "mantle"])

    # --- the arms: wide bell sleeves, a silver cuff, a dark lining, pale hands at the chest
    for nm, s, bone, shoulder, elbow, wrist, hand in (
            ("R", 1, "armR", (0.1, 0.0, 1.075), (0.215, -0.04, 0.975), (0.15, -0.16, 0.955), HAND_R),
            ("L", -1, "armL", (-0.1, 0.0, 1.075), (-0.23, -0.05, 0.99), (-0.2, -0.165, 1.03), HAND_L)):
        k.add("upper" + nm, tube([shoulder, elbow], [0.06, 0.058]), ROBE, bone)
        k.add("sleeve" + nm, tube([elbow, wrist], [0.06, 0.088]), ROBE, bone)
        # the sleeve's long point hanging under the forearm
        mid = (np.array(elbow) + np.array(wrist)) / 2
        k.add("drape" + nm, tube([mid + (0.0, 0.0, -0.03), mid + (0.03 * s, 0.03, -0.14), mid + (0.05 * s, 0.05, -0.27)],
                                 [0.06, 0.045, 0.012]), ROBE, bone)
        dw = unit(*(np.array(wrist) - np.array(elbow)))
        k.add("lining" + nm, ell(np.array(wrist) + dw * 0.01, (0.07, 0.07, 0.07)), ROBEDEEP, bone)
        k.add("cuff" + nm, ring_band(np.array(wrist) - dw * 0.012, dw, 0.088, 0.03, thick=0.012), SILVER, bone,
              fuse=False, surface="cloth")
        k.add("hand" + nm, ell(hand, (0.038, 0.044, 0.034)), FACE, bone, surface="fur")
        k.add("thumb" + nm, ell(np.array(hand) + (-0.025 * s, -0.018, 0.022), (0.016, 0.018, 0.016)), FACE, bone,
              surface="fur")
        k.add("wristskin" + nm, tube([wrist, hand], [0.03, 0.03]), FACE, bone, surface="fur")
    # the sleeves' silver band along their lower edge
    k.paint(lambda P: inside(np.abs(P[:, 2] - 0.865) - 0.012, 0.003) * (np.abs(P[:, 0]) > 0.17) * (P[:, 1] < 0.08),
            SILVER, on=["drape"])

    # --- the long pale hair falling from the hood down the chest, two locks a side, loose
    for s, nm in ((1, "R"), (-1, "L")):
        for j, (x0, y0, x1, ln) in enumerate(((0.072, -0.07, 0.098, 0.92), (0.1, -0.04, 0.13, 0.96))):
            pts = [(x0 * s, y0, 1.2), (x1 * s, y0 - 0.025, 1.11), ((x1 + 0.008) * s, y0 - 0.04, 1.02),
                   ((x1 + 0.004) * s, y0 - 0.035, ln)]
            k.add(f"hair{nm}{j}", outward(tube(pts, [0.022, 0.024, 0.02, 0.008])), HAIR, "head", fuse=False,
                  surface="fur")

    # --- the shears in the +X hand: two silver blades opened a little, in a plane turned to the front camera,
    #     two rings for the grip, a rivet; the golden thread from them to the -X hand
    cam = unit(0.52, -0.85, 0.2)
    piv = HAND_R + np.array((-0.025, -0.045, 0.02))
    across = unit(*np.cross(cam, (0, 0, 1)))        # in the plane, toward -X and front
    upp = np.cross(across, cam)
    for j, tilt in enumerate((0.32, -0.04)):
        d = unit(*(across * math.cos(tilt) + upp * math.sin(tilt)))
        side = np.cross(cam, d)
        L = 0.16
        pts = [piv - d * 0.012 + side * 0.016 + cam * 0.009, piv - d * 0.012 + side * 0.016 - cam * 0.009,
               piv - d * 0.012 - side * 0.014 + cam * 0.009, piv - d * 0.012 - side * 0.014 - cam * 0.009,
               piv + d * L * 0.6 + side * 0.011 + cam * 0.006, piv + d * L * 0.6 + side * 0.011 - cam * 0.006,
               piv + d * L * 0.6 - side * 0.006 + cam * 0.006, piv + d * L * 0.6 - side * 0.006 - cam * 0.006,
               piv + d * L]
        k.add(f"shear{j}", hull(pts), STEEL, "armR", fuse=False, surface="metal")
        # the grip ring behind the pivot, on the hand's side
        rc = piv - d * 0.05 + side * (0.012 if j == 0 else -0.012)
        k.add(f"grip{j}", torus(rc, cam, 0.03, 0.0115, seg=32, rings=12), STEEL, "armR", fuse=False, surface="metal")
    k.add("rivet", ell(piv + cam * 0.012, (0.012, 0.012, 0.012), sub=2), "#8E92A2", "armR", fuse=False,
          surface="metal")
    tip = piv + across * 0.15
    thread = [tip + (0, -0.01, -0.01), (0.03, -0.285, 0.9), (-0.08, -0.28, 0.875), (-0.16, -0.27, 0.95),
              HAND_L + (0.0, -0.035, -0.01), HAND_L + (-0.01, -0.05, -0.07), HAND_L + (-0.02, -0.06, -0.13)]
    k.add("thread", outward(tube(thread, [0.016] * 6 + [0.01])), GOLD, "body", fuse=False, glow=GOLD, surface="cloth")

    # --- in every state: the darker grey sockets round the eyes, running back toward the hood; a small smile
    dE = unit(0.43, -0.8, 0.36)
    E, nE = on_ell(FC, FR, dE)
    for side in (1, -1):
        k.decal(E * (side, 1, 1) + (0.004 * side, 0.004, 0.002), nE * (side, 1, 1), (0.04, 0.03), SOCKET, eps=0.0012,
                rings=10, segs=40)
    Ms, Mi = srgb(MUZZLE), srgb(INK)
    def smile(u, v):
        c = np.tile(Ms, (len(u), 1))
        c[(np.abs(v - (0.55 * u * u - 0.25)) < 0.22) & (np.abs(u) < 0.95)] = Mi
        return c
    k.decal((0.0, -0.205, 1.183), unit(0, -0.75, -0.66), (0.03, 0.013), smile, eps=0.0018, rings=8, segs=40)

    k.build(voxel=0.0105, smooth=4, band=0.008, wband=0.08)
    board(k)

    # --- the eyes: half shut in darker grey sockets, a dark iris under a heavy lid, a small glint
    Lid, Ink, Iris, W = srgb(SOCKET), srgb(INK), srgb("#3B2C47"), srgb("#F4F0FA")
    def eye(u, v):
        c = np.tile(Lid, (len(u), 1))
        edge = 0.16 - 0.16 * u * u - 0.06 * u
        c[v < edge] = Iris
        c[(np.abs(v - edge) < 0.17) & (np.abs(u) < 0.96)] = Ink
        c[((u - 0.28) / 0.22) ** 2 + ((v + 0.25) / 0.2) ** 2 < 1] = W
        return c
    almond = polygon([(math.cos(t), 0.72 * math.sin(t) * (1.0 if math.sin(t) > 0 else 0.92))
                      for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)])

    def lay(state):
        f = eye_look(state, eye, Lid, Ink, line=0.16)
        for side in (1, -1):
            col = f if side == 1 else (lambda a, b, g=f: g(-a, b))
            k.decal(E * (side, 1, 1) + (0, 0, 0.001 * side), nE * (side, 1, 1), (0.026, 0.02), col, eps=0.0018,
                    outline=almond, rings=20, segs=56)
    k.eye_states(lay)
    k.export(out)


if __name__ == "__main__":
    ursimora(*args())
