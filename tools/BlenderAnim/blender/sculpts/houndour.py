# Houndour sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/houndour.py -- <the export's Houndour.glb> <out.glb>
# Houndoom's cub (houndoom.py's helpers), held to the games' own 3D picture: a stocky dark pup, thick in the neck and the legs, its
# great head turned a little aside: a cap of white bone over the brow with a dark socket each side, that cuts two sullen eyes
# flat, a short broad orange muzzle turned down in a pout with one fang out, pointed ears laid out and back; an orange breast
# and belly, two broad ribs of bone over each side of the back, one thick ring above each round paw and a cone of a tail.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, srgb, inside, smoothstep, unit, spline, outward, sibling, args

hd = sibling("houndoom"); Beast, ramp, so, ex = hd.Beast, hd.ramp, hd.so, hd.ex
COAT, COATDK, COATLT = "#4C5047", "#33362F", "#62665B"
ORANGE, ORANGEDK, ORANGELT, INK, WHITE = "#EF7E2A", "#B9500F", "#FA9C42", "#171517", "#EEF0F2"
BONE = "#DEE2E6"

FORE = {"R": (0.07, -0.085, 0.0), "L": (0.07, -0.125, 0.0)}
HIND = {"R": (0.072, 0.165, 0.0), "L": (0.072, 0.115, 0.0)}
H, HR = np.array([0, -0.158, 0.462]), np.array([0.089, 0.095, 0.086])


class Pup(Beast):
    """Its head set LOW lower than it is drawn, so that it sits in the thick of its neck."""
    LOW = np.array([0, 0.004, -0.027])

    def out(self, V):
        return super().out(V) + self.LOW * (self.M is not None)

    def back(self, V):
        return super().back(np.asarray(V, float) - self.LOW * (self.M is not None))


def add_body(b):
    b.add("chest", ell((0, -0.07, 0.255), (0.09, 0.105, 0.103), rot=(14, 0, 0)), COAT, "body")
    b.add("trunk", ell((0, 0.04, 0.256), (0.08, 0.135, 0.083), rot=(4, 0, 0)), COAT, "body")
    b.add("rump", ell((0, 0.125, 0.25), (0.08, 0.075, 0.083)), COAT, "body")
    b.add("neck", tube([(0, -0.07, 0.29), (0, -0.108, 0.362), (0, -0.138, 0.425)], [0.096, 0.083, 0.076]), COAT, "head")
    b.each("shoulder", lambda s: ell((0.06, -0.082, 0.225), (0.046, 0.058, 0.08), rot=(8, 0, 0)), COAT, "leg{s}")
    hd.leg(b, "fore", "leg{s}", lambda s: [(0.064, -0.085, 0.2), (0.068, FORE[s][1] + 0.01, 0.13), (0.07, FORE[s][1] + 0.008, 0.07), (0.07, FORE[s][1] + 0.004, 0.04)], [0.046, 0.0385, 0.0345, 0.034], COAT)
    b.each("thigh", lambda s: ell((0.06, 0.125 + 0.2 * (HIND[s][1] - 0.13), 0.215), (0.046, 0.066, 0.08), rot=(-16, 0, 0)), COAT, "hind{s}")
    hd.leg(b, "hind", "hind{s}", lambda s: [(0.066, 0.13, 0.18), (0.07, HIND[s][1] + 0.004, 0.13), (0.072, HIND[s][1] + 0.014, 0.085), (0.072, HIND[s][1] + 0.006, 0.04)], [0.048, 0.037, 0.0325, 0.033], COAT)
    hd.hound_paw(b, "forepaw", FORE, 0.044, "leg{s}", COAT); hd.hound_paw(b, "hindpaw", HIND, 0.041, "hind{s}", COAT)
    hd.ring_cuff(b, "forecuff", lambda s: ((0.07, FORE[s][1] + 0.005, 0.079), (0, 0.04, 1)), 0.0465, 0.037, "leg{s}", rings=1); hd.ring_cuff(b, "hindcuff", lambda s: ((0.072, HIND[s][1] + 0.01, 0.079), (0, 0.04, 1)), 0.045, 0.036, "hind{s}", rings=1)
    b.paint(lambda P: 0.45 * smoothstep(0.24, 0.36, P[:, 2]) * (P[:, 2] < 0.5), COATLT); b.paint(lambda P: 0.45 * smoothstep(0.14, 0.04, P[:, 2]), COATDK)
    b.paint(lambda P: inside(np.abs(P[:, 0]) - np.interp(P[:, 2], [0.13, 0.165, 0.2, 0.24, 0.285], [0.03, 0.052, 0.05, 0.034, 0.0]), 0.0045) * inside(P[:, 1] + 0.12, 0.004) * smoothstep(0.128, 0.14, P[:, 2]) * (P[:, 2] < 0.3), ORANGE, on=["chest", "neck"])
    b.paint(lambda P: inside(P[:, 2] - 0.202, 0.004) * inside(np.abs(P[:, 0]) - 0.062, 0.003) * inside(np.abs(P[:, 1] - 0.045) - 0.06, 0.004), ORANGE, on=["chest", "trunk", "rump"])
    b.add("tail", outward(tube([(0, 0.155, 0.285), (0.022, 0.21, 0.305), (0.06, 0.29, 0.338)], [0.04, 0.0265, 0.001], seg=16, per=6)), COAT, "tail", fuse=False)


def add_head(b):
    b.look((0, -0.12, 0.4), yaw=-16, pitch=2, size=1.06)
    b.add("skull", ell(H, HR), COAT, "head")
    b.add("cheek", ell(H + (0.03, -0.03, -0.035), (0.056, 0.065, 0.047)), COAT, "head", mirror=True)
    b.add("cap", ell(H + (0, -0.026, 0.024), (0.0865, 0.082, 0.073)), COAT, "head")
    b.add("muzzle", tube([(0, -0.205, 0.442), (0, -0.257, 0.44), (0, -0.294, 0.441)], [0.06, 0.052, 0.037]), ORANGE, "head")
    b.add("chin", tube([(0, -0.205, 0.41), (0, -0.248, 0.402), (0, -0.273, 0.409)], [0.053, 0.043, 0.027]), ORANGE, "head")
    # the ears: smooth cones laid flat, dark in the cup, that go into the skull
    E = spline([(0.045, -0.12, 0.497), (0.08, -0.095, 0.53), (0.106, -0.07, 0.556), (0.13, -0.043, 0.585)], n=60); V, F = tube(E, np.interp(np.linspace(0, 1, 60), [0, 0.3, 0.7, 0.95, 1], [0.049, 0.046, 0.0275, 0.0065, 0.002]), seg=32, per=1)
    f = unit(0.5, -0.8, 0.1); at = np.argmin(((V[:, None] - E[None]) ** 2).sum(2), 1); d = V - E[at]; up = d @ f; w = np.linalg.norm(d - np.outer(up, f), axis=1); r = np.linalg.norm(d, axis=1) + 1e-9
    cup = (1 - smoothstep(0.72, 0.86, w / r)) * (up > 0) * (1 - smoothstep(0.86, 0.96, at / 59.0)); V = V - np.outer(up * 0.62 + np.maximum(up, 0) * cup * 0.3, f)
    b.add("ear", outward((V, F)), COAT, "head", mirror=True, fuse=False, surface="fur", tint=np.outer(1 - cup, srgb(COAT)[:3]) + np.outer(cup, srgb("#22241F")[:3]))
    muz = lambda P: inside(P[:, 1] + 0.2325 - 0.32 * np.clip(0.44 - P[:, 2], 0, 0.06) + 0.9 * np.clip(P[:, 2] - 0.452, 0, 1), 0.0035)
    b.paint(lambda P: (P[:, 1] < -0.12) * (P[:, 2] > 0.33) * (1 - muz(P)), COAT, on=["muzzle", "chin", "cheek"]); b.paint(lambda P: muz(P) * (P[:, 2] > 0.35), ORANGE)
    b.paint(lambda P: 0.7 * muz(P) * (P[:, 2] > 0.35) * smoothstep(0.44, 0.475, P[:, 2]), ORANGELT)
    # the cap of bone: from the bridge of the nose back over the brow, a dark socket in each side of it
    def cap(P):
        y, z, x = P[:, 1] - H[1], P[:, 2] - H[2], np.abs(P[:, 0]); low = np.interp(x, [0.0, 0.02, 0.045, 0.09], [-0.006, 0.008, 0.013, 0.016])
        return inside(low - z, 0.0035) * inside(y - 0.012 + 0.25 * np.clip(0.07 - z, 0, 1), 0.0035) * (1 - muz(P))
    b.paint(cap, BONE); d = unit(0.66, -0.36, 0.66)
    b.paint(lambda P: cap(P) * inside(np.hypot((np.abs(P[:, 0]) - 0.055) / 0.021, (P[:, 1] - H[1] + 0.045 - 0.55 * (np.abs(P[:, 0]) - 0.055)) / 0.029) - 1, 0.19), COAT)
    b.add("nose", ell((0, -0.3235, 0.461), (0.021, 0.017, 0.0165)), INK, "head", fuse=False, surface="skin")
    b.ahead()


def add_mouth(b, tree):
    """The pout: one dark line round the muzzle, low at its corners, a fang over it."""
    L = []
    for x, z in ((0.058, 0.4), (0.05, 0.412), (0.032, 0.421), (0.013, 0.42), (0.0, 0.416), (-0.013, 0.42), (-0.032, 0.421), (-0.05, 0.412), (-0.058, 0.4)):
        d = unit(x * 1.3, -0.06, 0); h = tree.ray_cast((d[0] * 0.3, -0.215 + d[1] * 0.3, z), tuple(-d)); L.append(np.array(h[0]) + np.array(h[1]) * 0.0005)
    b.add("mouth", outward(tube(L, [0.001, 0.0034, 0.0038, 0.0036, 0.0034, 0.0036, 0.0038, 0.0034, 0.001], seg=8, per=4)), "#4A2210", "head", fuse=False, surface="skin")
    for i in (1, 7):
        p = np.array(L[i]); o = unit(p[0], p[1] + 0.215, 0); b.add(f"fang{i}", outward(tube([p + o * 0.0015 + (0, 0, 0.003), p + o * 0.004 - (0, 0, 0.008), p + o * 0.004 - (0, 0, 0.0195)], [0.0085, 0.007, 0.0008], seg=10, per=3)), WHITE, "head", fuse=False, surface="shell")


EYE = [(-1.0, -0.62), (-0.35, 0.1), (0.3, 0.55), (1.0, 0.92), (0.8, 0.1), (0.35, -0.72), (-0.1, -0.95), (-0.6, -0.86)]


def houndour(src, out):
    k = Kit(src, coat="fur"); b = Pup(k)
    add_body(b); add_head(b); tree = b.skin(0.0056)
    hd.ribs(b, tree, (0.006, 0.088), 0.0245, 90, lean=0.026, axis=0.255)
    b.again(); add_mouth(b, b.skin(0.0056)); b.ahead()
    b.build(voxel=0.0056, smooth=4, band=0.005, wband=0.03)
    b.again(); tree = b.skin_of(); d = unit(0.72, -0.69, 0); h = tree.ray_cast(tuple(np.array([0, -0.158, 0.462]) + d * 0.4), tuple(-d))
    hd.hound_eyes(b, tree, h[0], unit(*(np.array(h[1]) * 0.6 + d * 0.4)), (0.03, 0.021), EYE, [(None, WHITE), (so.oval(0.3, 0.42, (-0.05, 0.02), n=18), INK), (so.oval(0.1, 0.13, (-0.12, 0.16), n=10), "#FFFFFF")], (-0.08, 0.55), rim=1.12, thin=1.15); b.ahead()
    k.export(out)


if __name__ == "__main__":
    houndour(*args())
