# Mantyke sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mantyke.py -- <the export's Mantyke.glb> <out.glb>
#
# From the references: a round little ray, pale beneath, with a bright blue cape over its head and back that runs out
# along both wings without a break; two thick feelers that rise from its brow, swell to round ends and curl back; great
# round black eyes, a white round in each and two lashes under it; an open, happy mouth; a curved line on either side;
# and on its back a face of its own, two red spots over a smile. Its wings are short, thick at the front and droop.
# It is banked a little and its nose is up, so that the front camera sees its face and its belly and the back camera its
# cape. Ray (the body and its wings as one mass with its own middle surface) is mantine.py's too.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args

fi = sibling("finneon")
Swim, pad, ramp, cutout, eyes_of, so = fi.Swim, fi.pad, fi.ramp, fi.cutout, fi.eyes_of, fi.so

BLUE, BLUE2, BLUE3, PALE, PALE2, PALE3, INK, MAW, TONGUE, RED = "#12AEEE", "#35C9FB", "#0A8ED6", "#B4D3EA", "#D6ECF8", "#98BCDC", "#10141C", "#7E3036", "#E2706E", "#EE5A3C"


class Ray:
    """A ray's body and wings: plan is rows of (x, leading edge y, trailing edge y, middle's height z, half thickness) from the
    body out to the tip, on the +X side, and how much higher the leading edge stands than the trailing one, where it does;
    the wings are one mass with the body and know which of their faces a place is on."""

    def __init__(self, plan, front=0.38, thin=0.55):
        self.p = np.array([tuple(r) + (0.0,) * (6 - len(r)) for r in plan], float); self.front, self.thin = front, thin; self.x = spline([(i, *0 * r[:2]) for i, r in enumerate(self.p)], per=6)[:, 0]
        self.q = np.stack([spline([(i, r[c], 0) for i, r in enumerate(self.p)], per=6)[:, 1] for c in range(6)], 1)

    def at(self, x, c):
        return np.interp(np.abs(x), self.q[:, 0], self.q[:, c])

    def lead(self, x): return self.at(x, 1)
    def trail(self, x): return self.at(x, 2)

    def mid(self, x, y=None):
        """The middle surface's height at a place."""
        if y is None:
            return self.at(x, 3)
        return self.at(x, 3) + self.at(x, 5) * (0.5 - np.clip((y - self.lead(x)) / np.maximum(self.trail(x) - self.lead(x), 1e-6), 0, 1))

    def wing(self, seg=30):
        V = []; a = np.linspace(0, 2 * math.pi, seg, endpoint=False)
        for x, l, t, z, h, e in self.q:                                         # a section round at the front and thin behind
            u = 0.5 - 0.5 * np.cos(a); y = l + (t - l) * u; s = np.sin(a) * h * (1 - self.thin * smoothstep(self.front, 1.0, u))
            V.append(np.stack([np.full(seg, x), y, z + e * (0.5 - u) + s], 1))
        n = len(V); F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(n - 1) for j in range(seg)] + [list(range(seg))[::-1], [(n - 1) * seg + j for j in range(seg)]]
        return outward((np.vstack(V), F))


C = np.array([0, 0, 0.13])
RAY = Ray([(0.03, -0.1, 0.12, 0.166, 0.056), (0.09, -0.09, 0.118, 0.164, 0.053), (0.15, -0.066, 0.112, 0.147, 0.045), (0.205, -0.033, 0.106, 0.125, 0.0365), (0.255, 0.004, 0.096, 0.103, 0.0275), (0.29, 0.032, 0.09, 0.086, 0.023), (0.309, 0.052, 0.078, 0.076, 0.012)])
BODY, R = np.array([0, 0.0, 0.13]), np.array([0.138, 0.14, 0.103])
HEM = ([0, 0.022, 0.05, 0.078, 0.105, 0.135, 0.17, 0.22, 0.262, 0.272, 0.285, 0.32], [0.176, 0.182, 0.2015, 0.203, 0.189, 0.165, 0.143, 0.117, 0.093, 0.07, 0.0, 0.0])


def feelers(b, root, pts, radii, colours, bone="head"):
    """A pair of thick round feelers as loose masses, lit along their upper side."""
    L = np.array([root] + pts, float); V, F = outward(tube(L, radii, seg=20, per=7)); q = spline(L, n=60); j = ((V[:, None] - q[None]) ** 2).sum(2).argmin(1); r = np.interp(j / 59, np.linspace(0, 1, len(radii)), radii)
    light = np.clip(((V - q[j]) / r[:, None]) @ unit(-0.25, -0.75, 0.6), -1, 1)
    b.add("feeler", (V, F), None, bone, tint=ramp(light, [(-0.8, colours[0]), (0.1, colours[1]), (0.9, colours[2])]), fuse=False, mirror=True, surface="skin")


def mark(b, name, f, outline, colour, bone="body", lift=0.0024, fine=0.012):
    b.add(name, cutout(f.at, outline, lift, 0.006, fine), colour, bone, fuse=False, surface="skin")


def fin_weights(b, start, end, head=(-0.02, -0.08), tail=(0.1, 0.16)):
    """Weights for a ray: its wings swing at their roots, its brow and face go with the head."""
    def weigh(P, W, bi):
        q = b.back(P); a = np.abs(q[:, 0]); f = smoothstep(start, end, a); h = smoothstep(head[0], head[1], q[:, 1]) * (1 - f); t = smoothstep(tail[0], tail[1], q[:, 1]) * (1 - f) * 0.5 if tail else 0 * a; W[:] = 0
        W[:, bi["finR"]], W[:, bi["finL"]], W[:, bi["head"]], W[:, bi["tail"]] = f * (q[:, 0] > 0), f * (q[:, 0] <= 0), h, t; W[:, bi["body"]] = 1 - f - h - t
        return W
    return weigh


def mantyke(src, out):
    k = Kit(src, coat="skin"); b = Swim(k, C, yaw=14, pitch=-9, roll=-6)
    def belly(V):
        V = V.copy(); f = np.clip(-V[:, 1], 0, 1); V[:, 2] *= np.where(V[:, 2] < 0, 1 - 0.14 * f, 1.0); V[:, 0] *= 1 - 0.1 * np.clip(V[:, 1], 0, 1) ** 2
        return V
    b.add("body", ell(BODY, R, deform=belly), PALE, "body"); b.add("wing", RAY.wing(), PALE, "fin{s}", mirror=True)
    # the cape's hem: over the eyes and along the wings in front, low over the rump behind
    over = lambda P: P[:, 2] - np.interp(np.abs(P[:, 0]), *HEM) + 0.085 * smoothstep(-0.01, 0.1, P[:, 1]) * smoothstep(0.2, 0.11, np.abs(P[:, 0]))
    b.paint(lambda P: 0.85 * smoothstep(0.07, 0.17, P[:, 2]), PALE2); b.paint(lambda P: 0.7 * smoothstep(0.09, 0.03, P[:, 2]), PALE3)
    b.paint(lambda P: inside(-over(P), 0.0045), BLUE)
    b.paint(lambda P: 0.8 * inside(-over(P), 0.0045) * smoothstep(0.008, 0.03, over(P)) * smoothstep(0.03, -0.06, P[:, 1]), BLUE2)
    b.paint(lambda P: 0.7 * inside(-over(P), 0.0045) * smoothstep(0.05, 0.13, P[:, 1]), BLUE3)
    tree = b.skin(0.0052, 6)
    feelers(b, (0.045, -0.042, 0.205), [(0.047, -0.036, 0.262), (0.056, -0.008, 0.318), (0.074, 0.038, 0.356), (0.094, 0.082, 0.374)], [0.0185, 0.0205, 0.024, 0.0285, 0.0295], (BLUE3, BLUE, BLUE2))
    # the mouth, wide open: its rim, its dark, its tongue
    f = so.Face(tree, (0, -0.13, 0.126), (0, -1, -0.12)); M = [tuple(p[:2]) for p in spline([(-0.0335, 0.0165, 0), (-0.017, 0.0125, 0), (0, 0.0115, 0), (0.017, 0.0135, 0), (0.0335, 0.0195, 0)], per=4)]
    M += [tuple(p[:2]) for p in spline([(0.0325, 0.003, 0), (0.0235, -0.0125, 0), (0.007, -0.0205, 0), (-0.0105, -0.0185, 0), (-0.0245, -0.0075, 0), (-0.0315, 0.006, 0)], per=4)]
    mark(b, "mouth", f, [(u * 1.09, (v - 0.001) * 1.12 + 0.001) for u, v in M], INK, "head", 0.002); mark(b, "maw", f, M, MAW, "head", 0.0036)
    mark(b, "tongue", f, [(u * 0.97, v * 0.97 - 0.0003) for u, v in so.clip(M, 0.0035, 0.06)], TONGUE, "head", 0.0052)
    for s in (1, -1):
        f = so.Face(tree, (0.128, -0.035, 0.088), (1, -0.4, -0.25), s); mark(b, f"line{s}", f, so.stroke([(-0.022, -0.012), (-0.004, -0.0095), (0.011, 0.001), (0.0155, 0.016)], 0.0075), "#2C4456")
        f = so.Face(tree, (0.042, 0.052, 0.225), (0.16, 0.3, 1), s, up=(0, -1, 0)); mark(b, f"spot{s}", f, so.oval(0.0165, 0.0165), RED)
    f = so.Face(tree, (0, 0.09, 0.2), (0, 0.55, 1), up=(0, -1, 0.3)); mark(b, "smile", f, so.stroke([(-0.044, 0.012), (-0.024, -0.007), (0, -0.0125), (0.024, -0.007), (0.044, 0.012)], 0.0095), "#0B4F86")
    shape, u = pad((0, 0.12, 0.112), (0, 0.185, 0.1), 0.017, 0.01, (0, 0, 1), most=0.45); b.add("tail", shape, None, "tail", tint=ramp(u, [(0, PALE), (1, PALE3)]), fuse=False, surface="skin")
    place, n = (0.066, -0.1, 0.156), (0.52, -0.84, 0.16)
    for s in (1, -1):                                                        # its lashes stay whatever the eye does
        f = so.Face(tree, place, n, s)
        for i, a in enumerate((-86, -46)):
            q = [(math.radians(a + d) , r) for d, r in ((-7, 0.8), (-5, 1.42), (5, 1.42), (7, 0.8))]
            mark(b, f"lash{s}{i}", f, [(math.cos(t) * r * 0.0315, math.sin(t) * r * 0.0315) for t, r in q], INK, "head", 0.002)
    k.weigh = fin_weights(b, 0.09, 0.17); fi.build_worn(b, ("line", "spot", "smile", "mouth", "maw", "tongue", "lash"), voxel=0.0052, smooth=6, band=0.004)
    eyes_of(b, tree, place, n, (0.0315, 0.0315), so.oval(1, 1), [(None, INK, None), (so.oval(0.42, 0.44, (0.0, 0.02)), "#FFFFFF", None)], INK, brow=(0.34, 0.45), line=0.24, fine=0.014, rim=1.0)
    k.export(out)


if __name__ == "__main__":
    mantyke(*args())
