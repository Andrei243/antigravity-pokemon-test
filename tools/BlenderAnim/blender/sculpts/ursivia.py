# Ursivia (Carpathia No. 10236) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/ursivia.py -- <the export's Ursivia.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10236-Ursivia.jpg) and its brief (CP-dex-6-legends-and-
# mythicals.md, 236): the spinner, the first of the three Fates. Tall and slender in a robe of white spun wool that
# wraps round her in broad spiral folds, a high cowl of folds round the neck, the skirt swelling into a bell that
# trails behind toward one side, lifted at the front over two small lavender feet with pink hooves; a lamb's long,
# young, serene lavender face with half-lidded pink eyes, a small pink nose and a mark on the brow; long drooping ears
# flung out to the sides, lavender outside and pink inside; a crown of cream curls rising from her head in curling
# horns of wool; bare slender lavender arms: in one hand (-X, as the picture) a tall twisted distaff of pale gold
# crowned with a cloud of pink wool, from the other a spindle hanging, a whorl wound with thread; one shining golden
# thread from the wool across her front, once round the robe and down to the spindle. The thread's other loops that
# float free in the air are a drawn effect, left out.
#
# Written to be grown from (ursifira.py imports it with sibling("ursivia")): the gown, the arms, the head and the eyes
# are the functions below; the calls that build Ursivia are under __main__.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, blade, lathe, outward, srgb, inside, smoothstep, tri, unit, eye_look, polygon,
                       args)

ROBE, FOLD, SKIN, SKIND = "#F5F1E3", "#DCD2BA", "#CEC8EE", "#A79FD8"
LINING, CURL, HOOF = "#F2A6BE", "#F3EEDB", "#EFA8C0"
STAFF, WOOL, WOOLD, GOLD = "#E6DAA2", "#F6CCD8", "#E8A9BE", "#F6C858"
WOOD, IRIS, PUPIL, INK = "#C49A62", "#DE86C2", "#6A2E62", "#5E4E8E"

# joints: body (0, 0, 0.68), arms (+-0.08, 0, 0.86), head (0, -0.01, 0.95), ears (+-0.055, 0, 1.07)
GC = np.array([0.0, 0.02, 0.4])             # the gown: a slender cone from the waist to a flared hem
GR = np.array([1.0, 0.92, 0.4])             # its depth against its width, and half its height
CLIP = -0.95


# --- shared by the three Fates ---------------------------------------------------------------------------------------
def on_ell(c, r, d):
    d = unit(*d)
    return np.array(c, float) + d / np.linalg.norm(d / np.array(r, float))


def profile(vz):
    """The gown's half-width at a height (vz from -1 at its foot to 1 at its top): narrow at the waist, widening
    steadily down, flaring at the hem, closed over the top."""
    h = np.clip((vz + 1) / 2, 0, 1)
    r = 0.075 + 0.15 * (1 - h) ** 1.25 + 0.05 * np.clip(1 - h / 0.14, 0, 1) ** 2
    return r * np.clip((1 - vz) / 0.4, 0, 1) ** 0.35


def bell(lift=0.1):
    """The skirt's deform: the unit ball laid onto the gown's profile, its foot cut flat, its hem lifted at the front
    by lift (of the gown's half-height) so the feet show under it."""
    def f(V):
        V = V.copy()
        rho = np.hypot(V[:, 0], V[:, 1])
        low = V[:, 2] < CLIP
        rc = math.sqrt(1 - CLIP * CLIP)
        dirn = np.where(rho[:, None] > 1e-6, V[:, :2] / np.maximum(rho, 1e-6)[:, None], 0)
        scale = np.where(low, rho / rc, 1.0)
        z = np.maximum(V[:, 2], CLIP)
        R = profile(z)
        V[:, 0] = dirn[:, 0] * R * scale
        V[:, 1] = dirn[:, 1] * R * scale
        V[:, 2] = z
        front = np.clip(-V[:, 1] / 0.25, 0, 1) ** 2 * np.clip((-V[:, 2] - 0.55) / 0.4, 0, 1)
        V[:, 2] += lift * front
        return V
    return f


def gown_radius(z, c=GC, r=GR):
    """The gown's radius (across, along) at a height."""
    vz = np.clip((z - c[2]) / r[2], CLIP, 1)
    k = profile(vz)
    return r[0] * k, r[1] * k


def round_gown(z, ang, lift=0.0, c=GC, r=GR):
    """A point on the gown at a height and an angle (0 at the front, turning toward +X)."""
    rx, ry = gown_radius(z, c, r)
    return np.array([math.sin(ang) * (rx + lift), c[1] - math.cos(ang) * (ry + lift), z])


def spiral(z0, z1, a0, a1, n=14, lift=0.0, c=GC, r=GR):
    return [round_gown(z0 + (z1 - z0) * t, a0 + (a1 - a0) * t, lift, c, r) for t in np.linspace(0, 1, n)]


def arm(k, side, shoulder, elbow, hand, skin, r0=0.03, r1=0.024):
    """A slender bare arm on arm{R,L}, a small hand at its end."""
    b = "armR" if side > 0 else "armL"
    k.add(f"upper{b}", tube([shoulder, elbow], [r0, r0 * 0.88]), skin, b)
    k.add(f"fore{b}", tube([elbow, hand], [r0 * 0.88, r1]), skin, b)
    k.add(f"hand{b}", ell(np.array(hand) + (0, -0.006, -0.01), (0.03, 0.032, 0.034)), skin, b)
    return b


def almond(iris, pupil, lid, top=0.42, tilt=0.12):
    """A serene almond eye: a lid line over its top, the iris filling it, a dark pupil and a white glint."""
    I, P, L, W = srgb(iris), srgb(pupil), srgb(lid), np.array([1.0, 1.0, 1.0])
    K = srgb(INK)

    def look(u, v):
        c = np.tile(I, (len(u), 1))
        c[np.hypot(u + 0.05, (v + 0.05) / 1.1) < 0.45] = P
        c[((u - 0.2) / 0.2) ** 2 + ((v - 0.2) / 0.18) ** 2 < 1] = W
        edge = top + tilt * u - 0.1 * u * u
        c[v > edge] = K
        c[v > edge + 0.2] = L
        c[np.hypot(u, v) > 0.9] = K
        return c
    return look


# --- Ursivia ----------------------------------------------------------------------------------------------------------
HC = np.array([0.0, -0.035, 1.055])
HR = np.array([0.074, 0.082, 0.088])


def ursivia(src, out_path):
    k = Kit(src, coat="cloth")

    # --- the robe: a bell to the floor trailing toward +X behind, a narrow bodice, broad shoulders under a cowl --
    k.add("gown", ell(GC, GR, deform=bell(0.2), sub=5), ROBE, "body", surface="cloth")
    k.add("train", ell((0.13, 0.16, 0.05), (0.2, 0.2, 0.05), rot=(0, 0, 35)), ROBE, "body", surface="cloth")
    k.add("bodice", ell((0, 0.0, 0.8), (0.095, 0.075, 0.14)), ROBE, "body", surface="cloth")
    k.add("shoulders", ell((0, 0.0, 0.885), (0.12, 0.075, 0.05)), ROBE, "body", surface="cloth")
    for i in range(10):
        a = 2 * math.pi * i / 10
        k.add(f"cowl{i}", ell((0.085 * math.sin(a), 0.0 - 0.07 * math.cos(a), 0.94 - 0.012 * math.cos(a)),
                              (0.045, 0.045, 0.038)), ROBE, "body", surface="cloth")
    # broad spiral folds wrapping down and round her, each its own pitch, and a wrap across the chest
    for i, (z0, z1, a0, a1, rr) in enumerate(((0.7, 0.08, -0.6, 2.4, 0.032), (0.62, 0.05, 1.2, 4.6, 0.03),
                                              (0.5, 0.06, 3.4, 6.0, 0.028), (0.86, 0.6, 0.9, -1.0, 0.026))):
        pts = spiral(z0, z1, a0, a1, lift=-0.004) if i < 3 else [(0.1, -0.04, 0.88), (0.05, -0.08, 0.8),
                                                                  (-0.03, -0.085, 0.72), (-0.09, -0.06, 0.64)]
        k.add(f"fold{i}", tube(pts, [rr * 0.7] + [rr] * (len(pts) - 2) + [rr * 0.8]), FOLD, "body", surface="cloth")

    # --- two small feet under the lifted hem, pink hooves -----------------------------------------------------------
    for s in (1, -1):
        k.add(f"foot{'R' if s > 0 else 'L'}", ell((0.05 * s, -0.19, 0.035), (0.028, 0.04, 0.035)), SKIN, "root")
        k.add(f"hoof{'R' if s > 0 else 'L'}", outward(ell((0.05 * s, -0.222, 0.018), (0.024, 0.024, 0.019))), HOOF,
              "root", fuse=False, surface="shell")

    # --- the bare arms: the distaff's hand at the chest on -X, the spindle's lower and forward on +X -------------
    arm(k, -1, (-0.1, 0.0, 0.875), (-0.21, -0.02, 0.75), (-0.29, -0.12, 0.82), SKIN)
    arm(k, 1, (0.1, 0.0, 0.875), (0.2, -0.03, 0.73), (0.27, -0.14, 0.66), SKIN)

    # --- the head: a lamb's long serene face, a pink nose, a mark on the brow -----------------------------------
    k.add("neck", tube([(0, 0.0, 0.9), (0, -0.02, 0.99)], [0.036, 0.034]), SKIN, "head")
    k.add("head", ell(HC, HR), SKIN, "head")
    k.add("muzzle", ell(HC + (0, -0.06, -0.05), (0.048, 0.056, 0.052), rot=(18, 0, 0)), SKIN, "head")
    k.add("nose", outward(ell(HC + (0, -0.112, -0.064), (0.012, 0.008, 0.008))), LINING, "head", fuse=False,
          surface="skin")
    # the cream hair behind the crown and the curls rising from it like horns of wool
    k.add("hair", ell(HC + (0, 0.035, 0.045), (0.088, 0.08, 0.075)), CURL, "head", surface="hair")
    k.add("bun", ell(HC + (0, 0.085, 0.02), (0.07, 0.05, 0.065)), CURL, "head", surface="hair")
    # four thick curls, each hooking over at its tip: a short one in the middle, two rising and curling out, one
    # curling back over the crown
    CURLS = [([(0, -0.055, 1.11), (0, -0.065, 1.165), (0.012, -0.06, 1.2), (0.028, -0.05, 1.19)], 0.034),
             ([(0.04, -0.03, 1.12), (0.06, -0.035, 1.19), (0.09, -0.03, 1.22), (0.112, -0.02, 1.195)], 0.034),
             ([(-0.04, -0.03, 1.12), (-0.06, -0.035, 1.19), (-0.09, -0.03, 1.22), (-0.112, -0.02, 1.195)], 0.034),
             ([(0.0, 0.03, 1.13), (0.0, 0.05, 1.18), (0.0, 0.085, 1.19), (0.0, 0.1, 1.16)], 0.036)]
    for i, (pts, r) in enumerate(CURLS):
        k.add(f"curl{i}", tube(pts, [r, r * 0.9, r * 0.72, r * 0.5]), CURL, "head", surface="hair")
    # the long drooping ears, flung out to the sides, lavender outside, pink inside
    for s in (1, -1):
        pts = [np.array(p) * (s, 1, 1) for p in ((0.06, -0.01, 1.1), (0.14, -0.035, 1.075), (0.215, -0.05, 1.0),
                                                 (0.235, -0.055, 0.94))]
        radii = [0.035, 0.06, 0.05, 0.02]
        b = "earR" if s > 0 else "earL"
        k.add(f"ear{b}", blade(pts, radii, unit(0.1 * s, -1, 0.35), 0.34), SKIN, b, surface="fur")
        def lin(P, s=s, pts=pts):
            q = P - np.array([0.0, 0, 0])
            m = (q[:, 0] * s > 0.1) * (q[:, 2] > 0.9) * (q[:, 2] < 1.11)
            # the front face: in front of the ear's middle plane
            mid = pts[1] + (pts[2] - pts[1]) * np.clip((P[:, 0] * s - 0.14) / 0.075, 0, 1)[:, None]
            return m * inside(P[:, 1] - mid[:, 1] + 0.004, 0.003) * inside(np.linalg.norm(P - mid, axis=1) - 0.042, 0.006)
        k.paint(lin, LINING, on=[f"ear{b}"])
    # the mark on the brow, the mouth
    mp = on_ell(HC, HR, (0, -0.7, 0.72))
    k.decal(mp, unit(0, -0.7, 0.72), (0.011, 0.011), LINING, eps=0.002, rings=8, segs=32)
    CK, CS = srgb(INK), srgb(SKIN)
    def mouth(u, v):
        c = np.tile(CS, (len(u), 1))
        c[np.abs(v - 0.3 * u * u + 0.05) < 0.3] = CK
        return c
    k.decal(HC + (0, -0.104, -0.092), unit(0, -0.75, -0.65), (0.016, 0.006), mouth, eps=0.002, rings=8, segs=40)

    # --- the distaff: a tall twisted staff of pale gold, a cloud of pink wool at its top -------------------------
    foot, top = np.array([-0.33, -0.08, 0.02]), np.array([-0.3, -0.13, 1.08])
    k.add("staff", outward(tube([foot, (foot + top) / 2, top], [0.017, 0.017, 0.016])), STAFF, "armL", fuse=False,
          surface="shell")
    for i in range(7):                               # the twist: a spiral ridge up the staff
        t0 = i / 7
        p = [foot + (top - foot) * (t0 + j / 7 / 6) + 0.017 * np.array([math.cos(j * 1.0 + i * 6.0), math.sin(j * 1.0 + i * 6.0), 0])
             for j in range(7)]
        k.add(f"twist{i}", outward(tube(p, [0.008] * 7)), "#D2C27E", "armL", fuse=False, surface="shell")
    k.add("tip", outward(lathe(top + (0, 0, 0.07), unit(0.02, -0.04, 1), [(0, 0), (0.018, 0.0), (0.012, 0.06), (0, 0.13)])),
          STAFF, "armL", fuse=False, surface="shell")
    wc = top + np.array([0.0, 0.0, -0.01])
    for i, (d, r) in enumerate((((0, 0, 0), 0.07), ((0.04, -0.02, 0.05), 0.05), ((-0.045, 0.01, 0.04), 0.052),
                                ((0.0, 0.03, -0.06), 0.055), ((0.03, -0.035, -0.04), 0.045), ((-0.02, -0.04, 0.07), 0.042),
                                ((-0.045, 0.0, -0.05), 0.045), ((0.01, 0.0, 0.1), 0.035))):
        k.add(f"wool{i}", ell(wc + np.array(d), (r, r * 0.95, r * 1.05)), WOOL if i % 3 else WOOLD, "armL",
              surface="fur")

    # --- the spindle hanging from the other hand: a rod, a whorl wound with thread ---------------------------------
    hand = np.array([0.27, -0.15, 0.645])
    k.add("rod", outward(tube([hand + (0, 0, 0.07), hand + (0, 0, -0.08), hand + (0, 0, -0.24)], [0.011, 0.011, 0.007])),
          WOOD, "armR", fuse=False, surface="shell")
    k.add("cop", lathe(hand + (0, 0, -0.17), (0, 0, 1), [(0, -0.03), (0.022, -0.026), (0.042, 0.0), (0.038, 0.035),
                                                        (0.016, 0.07), (0, 0.075)], seg=32), GOLD, "armR",
          fuse=False, surface="cloth", glow=GOLD)
    k.add("whorl", lathe(hand + (0, 0, -0.205), (0, 0, 1), [(0, -0.008), (0.036, -0.006), (0.036, 0.006), (0, 0.008)],
                         seg=32), WOOD, "armR", fuse=False, surface="shell")

    # --- the golden thread: from the wool across her front, once round the robe and down to the spindle ------------
    path = [wc + (0.04, -0.04, -0.04), (-0.22, -0.13, 0.9), (-0.12, -0.14, 0.78)]
    path += spiral(0.74, 0.46, -0.75, -2 * math.pi + 0.55, n=14, lift=0.02)
    path += [hand + (-0.02, 0.0, -0.13)]
    k.add("thread", outward(tube(path, [0.012] * len(path), seg=10)), GOLD, "body", fuse=False, surface="cloth", glow=GOLD)

    k.build(voxel=0.0072, smooth=4, band=0.006, wband=0.05)

    # --- the eyes: half-lidded, pink, serene ----------------------------------------------------------------------
    de = unit(0.5, -0.82, 0.12)
    E = on_ell(HC, HR, de)
    look = almond(IRIS, PUPIL, SKIN)

    def eyes(state):
        f = eye_look(state, look, srgb(SKIN), srgb(INK), line=0.16)
        k.decal(E, de, (0.024, 0.017), f, up=(0, 0, 1), eps=0.0022, rings=20, segs=56, mirror=True)
    k.eye_states(eyes)
    k.export(out_path)


if __name__ == "__main__":
    ursivia(*args())
