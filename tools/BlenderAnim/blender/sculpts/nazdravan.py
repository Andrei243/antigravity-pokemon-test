# Nazdravan, the horse that eats embers (Carpathia No. 10249), sculpted from nothing on the skeleton and clips of the
# game's own export of it (sculptkit.py), on Murgila's horse frame (murgila.py, through sibling("murgila")):
#   blender --background --factory-startup --python sculpts/nazdravan.py -- <the export's Nazdravan.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10249-Nazdravan.jpg) and its brief: a lean,
# powerful horse of burnished bronze, running to smouldering red on the chest, the shoulders and the legs, with
# glowing ember veins over the chest; dark lower legs, dark hooves rimmed with red. Two great wings of bronze
# feathers folded at its shoulders down along its flanks, every long feather tipped in flame orange; a tall mane of
# fire from the poll down the crest of the neck, streaming back; a tail of fire. A strong old horse's head, wise
# amber eyes, a glow at the nostrils. The smoke rising from its nostrils and the sparks in the air are drawn effects
# and are left out.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, blade, slab, lumpy, srgb, inside, smoothstep, unit, polygon, eye_look,
                       outward, args, sibling)

m = sibling("murgila")
BRONZE, RED, DARK, HOOF, RIM = "#82582C", "#8E3620", "#4A2A1A", "#2E1C14", "#A8401C"
MUZZLE, NOSTRIL, VEIN, VEINCORE = "#4E3020", "#FF6A24", "#FF7A2A", "#FFC050"
FEATHER, FEATHER2, COVERT, TIP = "#5A3A1E", "#6E4A26", "#4E331C", "#FF8A2E"
ORANGE, DEEP, YELLOW = "#FF7A22", "#E8481A", "#FFD040"

# the skeleton: body (0, 0.02, 0.6), wings (+-0.1, -0.12, 0.7), head (0, -0.2, 0.72), legs (+-0.08, -0.22, 0.52),
# hinds (+-0.08, 0.24, 0.52), tail (0, 0.29, 0.69)
LEG_X, FORE_Y, HIND_Y = 0.085, -0.22, 0.24
TRUNK = dict(z=0.55, w=0.138, l=0.3, d=0.205, y=0.02)        # the back at 0.755, the belly at 0.345
C, CR = np.array([0.0, -0.385, 0.94]), np.array([0.078, 0.09, 0.084])


# --- flames, Rapidash's way (rapidash.py builds as it is read and cannot be imported): tongues that taper and flick
# with ragged edges, orange outside and a yellow heart, gathered into one glowing piece a bone and colour ------------
def _frame(d, side):
    d = np.array(d, float); d /= np.linalg.norm(d)
    s = np.array(side, float); s -= d * np.dot(s, d); s /= np.linalg.norm(s)
    return np.stack([s, np.cross(d, s), d], axis=1)


class Flames:
    def __init__(self):
        self.count, self.groups = 0, {}

    def tongue(self, base, d, length, width, side=(0, 0, 1), flick=0.35, thick=0.4, rag=0.24, root=0.5, sub=3):
        self.count += 1
        ph = 2.3 * self.count
        def shape(V):
            V = V.copy()
            t = np.clip((V[:, 2] + 1) / 2, 0, 1)
            w = (1 - t ** 1.1) ** 1.15 * (root + (1.55 - root) * np.sqrt(t))
            s = np.where(V[:, 0] >= 0, 1.0, -1.0)
            edge = 1 + rag * np.sin(2 * math.pi * 1.6 * t + ph + s * 2.1) * smoothstep(0.1, 0.35, t)
            V[:, 0] *= w * edge; V[:, 1] *= w
            V[:, 0] += flick * (2.1 * t ** 2.4 - 0.55 * np.sin(math.pi * t))
            return V
        V, F = ell((0, 0, 0), (width, width * thick, length / 2), deform=shape, sub=sub)
        fr = _frame(d, side)
        return V @ fr.T + np.array(base, float) + fr[:, 2] * length / 2, F

    def flame(self, base, d, length, width, bone, side=(0, 0, 1), flick=0.35, heart=True, color=ORANGE,
              glow="#FF7A2A"):
        width *= 1.35
        b, dd = np.array(base, float), unit(*d)
        self.groups.setdefault((bone, color, glow), []).append(self.tongue(b, dd, length, width, side, flick))
        if heart:
            ny = _frame(dd, side)[:, 1]
            for sg in (1, -1):
                self.groups.setdefault((bone, YELLOW, "#FFD860"), []).append(
                    self.tongue(b + dd * 0.004 + ny * sg * width * 0.24, dd, length * 0.6, width * 0.56, side,
                                flick * 0.5, thick=0.3, rag=0.16, root=0.2))

    def add_to(self, k, name):
        for i, ((bone, color, glow), shapes) in enumerate(self.groups.items()):
            V, F, off = [], [], 0
            for sv, sf in shapes:
                sv, sf = outward((sv, sf))
                V.append(sv); F.extend([[j + off for j in f] for f in sf]); off += len(sv)
            k.add(f"{name}{i}", (np.vstack(V), F), color, bone, fuse=False, glow=glow, surface="fur")


# --- a folded wing: a covert plate and long feathers lying back along the flank, flame orange at their tips --------
def wing(k, side):
    root = np.array([0.112 * side, -0.14, 0.74])
    a = unit(0.06 * side, 1, -0.2)                  # back along the flank, a little down and out
    b = unit(-0.17 * side, 0, 1.0)                 # "up" in the wing's plane: its lower edge stands out off the flank
    n = np.cross(a, b); n /= np.linalg.norm(n)
    if n[0] * side < 0:
        n = -n
    bone = f"wing{'R' if side > 0 else 'L'}"
    nm = "R" if side > 0 else "L"
    # the folded wing's whole outline: broad at the shoulder, its leading edge rising over the back, tapering back
    # to a point past the rump
    whole = [(-0.04, 0.02), (0.02, 0.11), (0.14, 0.145), (0.28, 0.105), (0.45, 0.025), (0.62, -0.06), (0.75, -0.125),
             (0.6, -0.17), (0.42, -0.19), (0.22, -0.19), (0.06, -0.15), (-0.03, -0.08)]
    k.add("wingbase" + nm, slab(whole, root + n * 0.02, a, b, 0.03), FEATHER2, bone, fuse=False, surface="hair")
    # the coverts over its front, darker
    cov = [(-0.02, 0.03), (0.04, 0.105), (0.14, 0.13), (0.26, 0.095), (0.33, 0.01), (0.27, -0.065), (0.1, -0.08),
           (0.0, -0.045)]
    k.add("covert" + nm, slab(cov, root + n * 0.066, a, b, 0.024), COVERT, bone, fuse=False, surface="hair")
    # long primaries lying back to the tip, staggered so every flame-orange tip shows along the trailing edge
    for i in range(5):
        s0 = 0.12 + 0.07 * i
        L = 0.6 - 0.065 * i
        w = 0.09
        ang = math.radians(-4 - 2.0 * i)
        da = (math.cos(ang), math.sin(ang))
        dp = (-da[1], da[0])
        base = (s0, -0.135 + 0.022 * i)
        out = [(base[0] + dp[0] * w * 0.5, base[1] + dp[1] * w * 0.5),
               (base[0] + da[0] * L * 0.75 + dp[0] * w * 0.55, base[1] + da[1] * L * 0.75 + dp[1] * w * 0.55),
               (base[0] + da[0] * L, base[1] + da[1] * L),
               (base[0] + da[0] * L * 0.75 - dp[0] * w * 0.45, base[1] + da[1] * L * 0.75 - dp[1] * w * 0.45),
               (base[0] - dp[0] * w * 0.45, base[1] - dp[1] * w * 0.45)]
        lift = n * (0.04 + 0.0045 * i)
        k.add(f"feather{i}{nm}", slab(out, root + lift, a, b, 0.026), FEATHER if i % 2 else FEATHER2, bone,
              fuse=False, surface="hair")
        tip = [(base[0] + da[0] * L * 0.74 + dp[0] * w * 0.58, base[1] + da[1] * L * 0.74 + dp[1] * w * 0.58),
               (base[0] + da[0] * L * 0.78 + dp[0] * w * 0.56, base[1] + da[1] * L * 0.78 + dp[1] * w * 0.56),
               (base[0] + da[0] * (L + 0.006), base[1] + da[1] * (L + 0.006)),
               (base[0] + da[0] * L * 0.78 - dp[0] * w * 0.48, base[1] + da[1] * L * 0.78 - dp[1] * w * 0.48),
               (base[0] + da[0] * L * 0.74 - dp[0] * w * 0.48, base[1] + da[1] * L * 0.74 - dp[1] * w * 0.48)]
        k.add(f"tip{i}{nm}", slab(tip, root + lift, a, b, 0.032), TIP, bone, fuse=False, glow="#FF7A22",
              surface="hair")


def nazdravan(src, out):
    k = Kit(src, coat="fur")
    m.trunk(k, TRUNK, BRONZE, RED, BRONZE)
    m.legs(k, LEG_X, FORE_Y, HIND_Y, 0.5, RED, r=(0.078, 0.057, 0.045, 0.048), shoulder=(0.08, 0.105, 0.18),
           thigh=(0.092, 0.135, 0.19))
    m.hooves(k, LEG_X, FORE_Y, HIND_Y, 0.05, 0.06, HOOF)
    # bronze over the back, red on the chest and the belly's foot, dark lower legs
    k.paint(lambda P: inside(P[:, 2] - 0.5, 0.06), RED, on=["barrel", "rump", "thigh"])
    k.paint(lambda P: inside(P[:, 2] - 0.2, 0.05), DARK, on=["fore", "hind"])
    k.paint(lambda P: inside(0.66 - P[:, 2], 0.05), BRONZE, on=["shoulder", "chest"])

    # --- the neck up to a strong old horse's head ----------------------------------------------------------------
    k.add("neck", tube([(0, -0.17, 0.64), (0, -0.27, 0.76), (0, -0.34, 0.86), (0, -0.375, 0.92)],
                       [0.12, 0.1, 0.085, 0.076]), BRONZE, "head")
    k.paint(lambda P: inside(P[:, 1] + 0.27 + 0.3 * (P[:, 2] - 0.62), 0.02) * inside(P[:, 2] - 0.86, 0.03), RED,
            on=["neck", "chest"])
    k.add("cranium", ell(C, CR), BRONZE, "head")
    k.add("face", ell((0, -0.445, 0.855), (0.066, 0.066, 0.125), rot=(-33, 0, 0)), BRONZE, "head")
    MZ = np.array([0.0, -0.5, 0.77])
    k.add("muzzle", ell(MZ, (0.058, 0.062, 0.06), rot=(-33, 0, 0)), MUZZLE, "head")
    k.add("jowl", ell((0, -0.4, 0.86), (0.07, 0.075, 0.07)), BRONZE, "head")
    m.ear(k, (0.034, -0.37, 1.005), (0.055, -0.345, 1.09), 0.03, BRONZE, flat=0.45)
    # a glow at the nostrils, as if it had just eaten coals, and a mouth
    m.nostrils(k, MZ + np.array([0.03, -0.052, -0.004]), unit(0.45, -0.85, -0.15), NOSTRIL, half=(0.009, 0.007))
    k.decal(MZ + np.array([0.036, -0.02, -0.048]), unit(0.6, -0.6, -0.5), (0.026, 0.0045), "#2A160E", eps=0.003,
            rings=3, segs=20, mirror=True)

    # --- ember veins over the chest and the shoulders ------------------------------------------------------------
    def chest_veins(w):
        lines = [[(0.01, 0.68), (0.035, 0.63), (0.015, 0.59), (0.04, 0.53)], [(0.035, 0.63), (0.085, 0.61)],
                 [(-0.03, 0.65), (-0.07, 0.6), (-0.055, 0.56)], [(-0.07, 0.6), (-0.11, 0.59)],
                 [(0.1, 0.57), (0.11, 0.51)], [(-0.02, 0.53), (-0.04, 0.48)]]
        def mask(P):
            q = P[:, [0, 2]]
            best = np.full(len(P), 9.0)
            for ln in lines:
                for a_, b_ in zip(ln[:-1], ln[1:]):
                    a_, b_ = np.array(a_), np.array(b_)
                    e = b_ - a_
                    t = np.clip(((q - a_) @ e) / (e @ e), 0, 1)
                    best = np.minimum(best, np.linalg.norm(q - (a_ + t[:, None] * e), axis=1))
            return inside(best - w, 0.003) * inside(P[:, 1] + 0.26, 0.02)
        return mask
    k.paint(chest_veins(0.0075), VEIN, on=["chest", "shoulder", "barrel"])
    k.paint(chest_veins(0.003), VEINCORE, on=["chest", "shoulder", "barrel"])
    sides = [[(-0.22, 0.64), (-0.2, 0.58), (-0.225, 0.53), (-0.205, 0.47)], [(-0.15, 0.62), (-0.13, 0.56), (-0.15, 0.5)],
             [(0.12, 0.5), (0.14, 0.46), (0.13, 0.42)], [(-0.22, 0.4), (-0.21, 0.33), (-0.225, 0.27)]]
    for sd in (1, -1):
        m.cracks(k, sides, sd, 0.008, VEIN, VEINCORE, ztop=0.25, on=["chest", "shoulder", "barrel", "fore"])

    # --- the wings folded down along the flanks -------------------------------------------------------------------
    wing(k, 1)
    wing(k, -1)

    # --- the mane and the tail of fire ------------------------------------------------------------------------------
    fl = Flames()
    for x, d, L, w in ((0.0, (0, 0.5, 1), 0.2, 0.06), (0.015, (0.35, 0.6, 1), 0.15, 0.045),
                       (-0.015, (-0.35, 0.6, 1), 0.15, 0.045)):
        fl.flame((x, -0.36, 1.0), d, L, w, "head", side=(0, 1, 0), flick=0.25)
    for i, t in enumerate(np.linspace(0, 1, 7)):
        p = np.array([0, -0.34, 0.99]) * (1 - t) + np.array([0, -0.11, 0.78]) * t
        fl.flame(p, (0, 1, 0.75 - 0.35 * t), 0.3 - 0.06 * t, 0.06 - 0.012 * t, "head" if t < 0.6 else "body",
                 side=(0, 0, 1) if t > 0.3 else (0, 1, 0), flick=0.3)
        for sx in (1, -1):
            fl.flame(p + np.array([0.02 * sx, 0.005, -0.02]), (sx * 0.5, 1, 0.45), 0.15 - 0.03 * t, 0.038,
                     "head" if t < 0.6 else "body", side=(0, 0, 1), flick=0.3, heart=False,
                     color=DEEP if i % 2 else ORANGE, glow="#FF5A22" if i % 2 else "#FF7A2A")
    for d, L, w in (((0.15, 1, 0.25), 0.36, 0.08), ((0.35, 1, -0.2), 0.32, 0.07), ((0.05, 0.8, -0.6), 0.3, 0.065),
                    ((-0.15, 1, 0.05), 0.28, 0.06), ((0.4, 0.9, 0.4), 0.24, 0.055)):
        fl.flame((0, 0.3, 0.7), d, L, w, "tail", side=(0, 0, 1), flick=0.4)
    fl.flame((0, 0.31, 0.71), (0.2, 1, 0.1), 0.38, 0.08, "tail", side=(0, 0, 1), flick=0.35, heart=False, color=DEEP,
             glow="#FF5A22")
    fl.add_to(k, "flame")

    k.build(voxel=0.0075, smooth=4, band=0.01)

    # --- the eyes: wise and old, amber under a heavy bronze lid ----------------------------------------------------
    look = m.dusk_eye(BRONZE, "#3A2012", iris="#F2A23A", irisd="#B05A18", pupil="#2A1408", white="#F6E2C8")
    de = unit(0.8, -0.5, 0.25)
    E = m.on_ell(np.array([0, -0.41, 0.905]), (0.074, 0.082, 0.078), de)
    def eyes(state):
        k.decal(E, de, (0.039, 0.031), eye_look(state, look, srgb(BRONZE), srgb("#3A2012"), line=0.16),
                up=unit(0, 0.3, 1), eps=0.0045, rings=20, segs=56, mirror=True)
    k.eye_states(eyes)
    k.export(out)


if __name__ == "__main__":
    nazdravan(*args())
