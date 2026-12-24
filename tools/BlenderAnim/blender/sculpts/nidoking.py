# Nidoking (No. 34) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/nidoking.py -- <the export's Nidoking.glb> <out.glb>
# From its two pictures: a brawler of a dragon, crouched wide and leaning forward. A great pale belly in three lapped plates,
# thighs out to the sides with a pad of armour on each knee, one huge white claw a foot; round shoulders, thick forearms
# held out with claws hanging; and low between them a broad head with a long horn on its snout, a wicked open grin full of
# teeth, spikes on the crown and the cheeks and two enormous ears with torn edges, teal inside; a ringed tail curling up.
# For Nidoqueen, Tyranitar and Blastoise: Titan (a Beast that knows its hide's paint again round a carved mouth, gape),
# talon, seam, dish (an ear or a fin from an outline in the picture's pixels), rings (a ringed tail), teeth, eyes.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, blade, boxy, inside, smoothstep, unit, srgb, spline, outward, args, sibling

lx = sibling("luxio"); fr = sibling("froslass"); rh = sibling("rhydon"); ramp, eyes5, poly_mask = rh.ramp, rh.eyes5, lx.poly_mask
HIDE, HIDELT, HIDEDK, SEAM, INK = "#B57CBE", "#C994D0", "#97639F", "#6B4A5E", "#1B171C"
PALE, PALEDK = "#D3D3D6", "#A9A6AE"
TEAL, TEALDK, MOUTH, TONGUE, WHITE = "#1BA6A8", "#0D7A92", "#C84F50", "#E0857B", "#EDEEF0"
CLAW = [(0, "#B4B6BC"), (0.4, "#DADCE0"), (1, "#EEF0F2")]


# ==== for the four of them ===================================================================================================
class Titan(lx.Beast):
    """A heavy beast on two legs: it remembers how its hide is painted, to paint it afresh round a carved mouth."""
    hide = HIDE; coats = (); mouths = ()

    def paint(self, mask, colour, on=None):
        super().paint(mask, colour, on=on)
        if on is None or "skull" in on:
            self.coats = (*self.coats, (mask, colour, self.M))

    def coat(self, P):
        C = np.tile(srgb(self.hide), (len(P), 1)); was = self.M
        for mask, colour, M in self.coats:
            self.M = M; m = np.asarray(mask(self.back(P)), float)[:, None]; C = C * (1 - m) + srgb(colour) * m
        self.M = was; return C

    def gape(self, name, shape, colour):
        """A mouth cut out of the head: any closed shape."""
        V, F = shape; self.add(name, shape, colour, "head", carve=True); W = self.out(V); self.mouths = (*self.mouths, (BVHTree.FromPolygons(W.tolist(), [tuple(f) for f in F]), colour))

    def form(self, **kw):
        """Builds the body; the kit colours a voxel round a carved hollow, and here the lips take the hide's paint again."""
        ob = self.build(**kw); P = np.asarray(self.k.surfaces[self.k.name][0], float); d = np.full(len(P), 9.0); C = self.coat(P); M = C.copy()
        for tree, colour in self.mouths:
            for i in range(len(P)):
                q = tree.find_nearest(Vector(P[i]), 0.03)
                if q[0] is not None:
                    e = float((Vector(P[i]) - q[0]).length) * (1 if (Vector(P[i]) - q[0]).dot(q[1]) > 0 else -1)
                    if abs(e) < abs(d[i]):
                        d[i] = e; M[i] = srgb(colour)
        m = inside(d - 0.0035, 0.002)[:, None]; C = C * (1 - m) + M * m; data = ob.data.color_attributes["Color"].data; near = np.abs(d) < 0.02
        for l in ob.data.loops:
            if l.vertex_index < len(P) and near[l.vertex_index]:
                data[l.index].color = (*C[l.vertex_index], 1)
        return ob

    def eyes(self, p, n, half, outline, look, lid, **kw):
        """A pair in five states, p and n in the head's own frame."""
        R = self.M[0] if self.M is not None else np.eye(3); E = [(self.out(np.array(p) * (s, 1, 1)), np.array(n) * (s, 1, 1) @ R.T) for s in (1, -1)]
        eyes5(self, self.k.name, E, half, outline, look, lid, INK, rim=INK, **kw)


def hit(tree, o, d):
    h = tree.ray_cast(Vector(o), Vector(unit(*d))); return (np.array(h[0]), np.array(h[1])) if h[0] is not None else (None, None)


def talon(b, name, bone, p, d, L, r, stops=CLAW, droop=(0, 0, -1), flat=1.0, sink=0.35):
    """A thick claw set in the flesh, bent a little toward droop."""
    p, d, q = np.array(p, float), unit(*d), np.array(droop, float); V, F = outward(tube([p - d * L * sink, p + d * L * 0.25 - q * L * 0.03, p + d * L * 0.65 + q * L * 0.02, p + d * L + q * L * 0.14], [r, r, r * 0.68, r * 0.08], seg=14, per=4))
    if flat != 1.0:
        w = unit(*np.cross(d, (0, 0, 1.0))); u = np.cross(w, d); V = V - np.outer(((V - p) @ u) * (1 - flat), u)
    b.add(name, (V, F), None, bone, tint=ramp(np.clip((V - p) @ d / L, 0, 1), stops), fuse=False, surface="shell")


def seam(b, tree, name, pts, bone, r=0.0032, colour=SEAM, per=8, reach=0.3):
    """A crease drawn on the hide: pts are (place, way out) pairs or places cast from the front."""
    P = spline(pts, per=per); L = [hit(tree, p + np.array([0, -reach, 0]), (0, 1, 0))[0] for p in P]; L = [p + np.array([0, -0.0016, 0]) for p in L if p is not None]; m = len(L); r = r * 1.45
    b.add(name, outward(tube(L, [r * min(1, 0.25 + 3 * min(i, m - 1 - i) / m) for i in range(m)], seg=8, per=1)), colour, bone, fuse=False)


def dish(b, name, outline, fields, q, at0, origin, right, up, ground, back, cup=0.02, thick=0.009, edge=0.0045, centre=None, bone="head", mirror=True, step=5.0):
    """An ear from its outline in a picture's pixels: at0 the pixel that lies on origin, q the size of one; hollow by cup."""
    x = unit(*right); y = np.array(up, float); y = unit(*(y - x * (y @ x))); n = np.cross(x, y); O = np.array(outline, float); c = np.array(centre) if centre is not None else O.mean(0); R = np.abs(O - c).max(0)
    def at(u, v, l):
        u, v, l = (np.ravel(a) for a in np.broadcast_arrays(u, v, l)); r = np.clip(((u - c[0]) / R[0]) ** 2 + ((v - c[1]) / R[1]) ** 2, 0, 1)
        return np.array(origin) + np.outer((u - at0[0]) * q, x) - np.outer((v - at0[1]) * q, y) + np.outer(l - cup * (1 - r), n)
    (V, F), C = fr.cushion(at, outline, ground, fields=fields, thick=thick, edge=edge, round_=10.0, step=step); m = len(V) // 2; C = np.array(C); C[m:] = srgb(back); b.add(name, (V, F), None, bone, tint=C, fuse=False, mirror=mirror, surface="skin")


def rings(b, name, pts, radii, cuts, bone="tail", hide=HIDE, light=HIDELT, dark=HIDEDK, line=SEAM, n=97, seg=30):
    """A tail turned from a line, a dark groove at each of cuts, light before it and shade behind."""
    L = spline(pts, n=n); t = np.linspace(0, 1, n); R = np.interp(t, np.linspace(0, 1, len(radii)), radii); C = np.tile(srgb(hide), (n, 1))
    for c in cuts:
        j = int(round(c * (n - 1))); R[j] *= 0.955; C[j] = srgb(line); R[j - 1] *= 1.012; C[j - 1] = srgb(light); C[j + 1] = srgb(dark) * 0.6 + srgb(hide) * 0.4
    (V, F), a = rh.turned(L, R, C, seg); C = np.repeat(C, seg, 0); b.add(name, (V, F), None, bone, tint=np.concatenate([C, C[:1], C[-1:]]), fuse=False, surface="skin")


def teeth(b, tree, name, plane, angles, about, up, size, inset=0.007, colour=WHITE):
    """Teeth round a jaw's lip: plane(y) the height of its cut face, angles round about (0 the front, + the +X side), up 1 for
    the lower jaw's. size(a) gives (length, radius)."""
    for i, a in enumerate(angles):
        a = math.radians(a); d = np.array([math.sin(a), -math.cos(a), 0]); z = plane(about[1] - 0.1)
        for _ in range(4):
            o = np.array([about[0], about[1], z - 0.012 * up]); p, _n = hit(tree, o + d * 0.4, -d)
            if p is None:
                break
            z = plane(p[1])
        if p is None:
            continue
        L, r = size(a); q = p - d * (inset + r * 0.6); q[2] = z; u = np.array([0, 0, up]); b.add(f"{name}{i}", outward(tube([q - u * 0.006, q + u * L * 0.35, q + u * L + d * 0.002], [r, r * 0.85, r * 0.08], seg=10, per=3)), colour, "head", fuse=False, surface="shell")


def fierce(iris, pupil=INK, at=(-0.12, 0.0), r=(0.4, 0.6), glint=True, white="#F0EFEF", core=0.5):
    def look(u, v):
        c = np.tile(srgb(white), (len(u), 1)); d = np.hypot((u - at[0]) / r[0], (v - at[1]) / r[1]); c[d < 1] = srgb(iris); c[d < core] = srgb(pupil)
        if glint:
            c[np.hypot((u - at[0] - 0.12) / 0.13, (v - at[1] - 0.26) / 0.16) < 1] = 1.0
        return c
    return look


# ==== Nidoking ===============================================================================================================
HC = np.array([0, -0.165, 0.595]); HY, HZ, OPEN = HC[1] + 0.01, HC[2] - 0.062, 0.45


def add_body(b):
    A = lambda n, s, bone="body", **kw: b.add(n, s, HIDE, bone, **kw)
    A("belly", ell((0, -0.055, 0.245), (0.178, 0.172, 0.165))); A("hips", ell((0, 0.03, 0.2), (0.185, 0.155, 0.125))); A("chest", ell((0, -0.05, 0.425), (0.158, 0.142, 0.125), rot=(-8, 0, 0))); A("back", ell((0, 0.05, 0.4), (0.15, 0.125, 0.17))); A("nape", ell((0, -0.03, 0.535), (0.12, 0.125, 0.1)))
    A("thigh", ell((0.195, -0.005, 0.205), (0.1, 0.135, 0.13), rot=(10, 0, -18)), bone="leg{s}", mirror=True); A("knee", ell((0.232, -0.1, 0.205), (0.068, 0.056, 0.082), rot=(-8, 0, 14), deform=boxy(2.3)), bone="leg{s}", mirror=True)
    A("shin", tube([(0.222, -0.03, 0.15), (0.236, -0.055, 0.105), (0.242, -0.06, 0.09)], [0.09, 0.088, 0.086]), bone="leg{s}", mirror=True); A("foot", ell((0.247, -0.1, 0.045), (0.083, 0.095, 0.05), rot=(0, 0, 12), deform=boxy(2.4)), bone="leg{s}", mirror=True)
    A("shoulder", ell((0.198, -0.045, 0.505), (0.086, 0.085, 0.086)), bone="arm{s}", mirror=True)
    b.each("arm", lambda s: tube([(0.24, -0.05, 0.512), (0.3, -0.06, 0.505), (0.345, -0.1, 0.475)] if s == "R" else [(0.24, -0.06, 0.512), (0.3, -0.09, 0.51), (0.34, -0.14, 0.495)], [0.055, 0.056, 0.062]), HIDE, "arm{s}")
    b.each("fore", lambda s: tube([(0.325, -0.075, 0.505), (0.362, -0.13, 0.468), (0.378, -0.185, 0.41)] if s == "R" else [(0.325, -0.115, 0.52), (0.37, -0.18, 0.49), (0.392, -0.24, 0.44)], [0.064, 0.073, 0.062], seg=22), HIDE, "arm{s}")


def plates(P):
    """How far the belly's pale plates reach to each side, by height."""
    return np.interp(P[:, 2], [0.085, 0.11, 0.17, 0.25, 0.32, 0.345, 0.4, 0.46, 0.52, 0.56], [0.0, 0.075, 0.135, 0.158, 0.148, 0.122, 0.132, 0.128, 0.1, 0.07])


def add_claws(b):
    for s, t in ((1, "R"), (-1, "L")):
        talon(b, "toe" + t, "leg" + t, (0.256 * s, -0.178, 0.034), (0.2 * s, -1, -0.04), 0.092, 0.046, flat=0.8)
        e = np.array([0.38, -0.195, 0.392]) if s > 0 else np.array([-0.396, -0.252, 0.422])
        for i, (p, d) in enumerate((((-0.035, -0.022, 0.0), (-0.35, -0.6, -1)), ((0.012, -0.036, -0.006), (0.0, -0.7, -1)), ((0.046, 0.006, 0.004), (0.3, -0.35, -1)))):
            talon(b, f"claw{t}{i}", "arm" + t, e + np.array(p) * (s, 1, 1) + (0, 0, -0.018), np.array(d) * (s, 1, 1), 0.056, 0.0205, droop=(0, 0.6, 0))


EAR = [(210, 206), (222, 172), (236, 142), (246, 122), (253, 104), (261, 122), (286, 108), (317, 99), (311, 124), (324, 146), (315, 160), (311, 188), (294, 208), (268, 224), (243, 228)]
EARIN = [(219, 206), (229, 180), (246, 152), (268, 135), (292, 130), (308, 139), (313, 158), (305, 182), (288, 203), (264, 219), (244, 224)]
EARDK = [(221, 206), (233, 178), (250, 156), (266, 147), (279, 150), (284, 166), (277, 188), (260, 206), (240, 218)]


def add_head(b):
    A = lambda n, s, c=HIDE, **kw: b.add(n, s, c, "head", **kw)
    b.look((0, -0.1, 0.56), yaw=-7, pitch=7, size=1.12)
    A("skull", ell(HC, (0.115, 0.118, 0.094), deform=boxy(2.2))); A("snout", tube([HC + (0, -0.05, -0.008), HC + (0, -0.12, -0.022), HC + (0, -0.182, -0.042)], [0.098, 0.082, 0.055], seg=22))
    A("jaw", tube([HC + (0, -0.02, -0.09), HC + (0, -0.09, -0.126), HC + (0, -0.15, -0.158)], [0.094, 0.08, 0.054], seg=22)); A("cheek", ell(HC + (0.075, 0.0, -0.05), (0.05, 0.08, 0.062)), mirror=True)
    A("brow", tube([HC + (0.028, -0.118, 0.042), HC + (0.07, -0.096, 0.062), HC + (0.11, -0.04, 0.082)], [0.014, 0.021, 0.014]), mirror=True)
    A("horn", tube([HC + (0, -0.085, 0.022), HC + (0, -0.15, 0.054), HC + (0, -0.215, 0.088), HC + (0, -0.292, 0.112)], [0.058, 0.046, 0.0295, 0.004], seg=20))
    for i, (p, d, L, r) in enumerate((((0, -0.035, 0.07), (0, -0.12, 1), 0.125, 0.03), ((0, 0.045, 0.06), (0, 0.22, 1), 0.13, 0.028))):
        o, d = HC + p, unit(*d); A(f"crown{i}", tube([o, o + d * L * 0.5, o + d * L], [r, r * 0.55, 0.0035]))
    for i, (p, d, L, r) in enumerate((((0.09, 0.035, -0.012), (0.75, 0.62, 0.3), 0.105, 0.032), ((0.085, 0.03, -0.062), (0.72, 0.66, -0.2), 0.09, 0.03))):
        o, d = HC + p, unit(*d); A(f"barb{i}", blade([o, o + d * L * 0.5, o + d * L], [r, r * 0.6, 0.003], (0.5, -0.8, 0), 0.6), mirror=True)
    w = 0.135; f, h = 0.27, HY; W = [(s * w, h + 0.004, HZ + z) for s in (1, -1) for z in (0.006, -0.006)] + [(s * w, h - f, HZ + z) for s in (1, -1) for z in (0.004, -f * OPEN)]
    b.gape("gape", hull(W), MOUTH)
    dish(b, "ear", EAR, [(EARIN, TEAL), (EARDK, TEALDK)], 0.00198, (229, 214), HC + (0.066, 0.008, 0.046), (0.86, 0.5, -0.12), (0.12, 0.16, 1), HIDELT, HIDE, cup=0.024, centre=(268, 170))
    b.ahead()


def add_mouth(b, tree):
    """What is in the mouth and on the snout, on the head as it sees itself straight ahead."""
    b.add("tongue", ell(HC + (0, -0.075, -0.108), (0.052, 0.088, 0.02), rot=(27, 0, 0), sub=3), TONGUE, "head", fuse=False, surface="skin")
    low = lambda y: HZ - (HY - y) * OPEN; high = lambda y: HZ + 0.004
    teeth(b, tree, "low", low, (-60, -46, -32, -18, 18, 32, 46, 60), (0, HC[1] - 0.06), 1, lambda a: (0.03, 0.0095)); teeth(b, tree, "high", high, (-78, -20, 20, 78), (0, HC[1] - 0.06), -1, lambda a: (0.044, 0.0125) if abs(a) > 1 else (0.034, 0.0105))
    for s in (1, -1):
        p, n = hit(tree, HC + (0.024 * s, -0.5, -0.022), (0, 1, 0)); b.add(f"nostril{s}", ell(p, (0.0085, 0.006, 0.0055), rot=(0, 25 * s, 0), sub=2), INK, "head", fuse=False)


EYE = [(-1.0, -0.5), (-0.6, -0.2), (0.1, 0.3), (0.95, 1.0), (1.0, 0.2), (0.7, -0.5), (0.1, -0.86), (-0.55, -0.85)]


def head_tree(b):
    P, F = b.k._fuse(0.009, 4)
    return BVHTree.FromPolygons(b.back(P).tolist(), F)


def nidoking(src, out):
    k = Kit(src, coat="skin"); b = Titan(k); add_body(b); add_claws(b); add_head(b)
    b.paint(lambda P: 0.5 * smoothstep(0.2, 0.02, P[:, 2]), HIDEDK); b.paint(lambda P: 0.45 * smoothstep(0.45, 0.72, P[:, 2]), HIDELT)
    pale = lambda P: inside(np.abs(P[:, 0]) - plates(P), 0.0065) * (P[:, 1] < np.interp(P[:, 2], [0.4, 0.5], [0.02, -0.06])) * (P[:, 2] > 0.085)
    on = ["belly", "hips", "chest", "back", "nape"]; b.paint(pale, PALE, on=on); b.paint(lambda P: 0.6 * pale(P) * smoothstep(0.2, 0.09, P[:, 2]), PALEDK, on=on)
    tree = rh.only(b, ("belly", "hips", "chest", "back"))
    seam(b, tree, "seam0", [(-0.147, 0, 0.318), (-0.07, 0, 0.302), (0, 0, 0.282), (0.07, 0, 0.302), (0.147, 0, 0.318)], "body"); seam(b, tree, "seam1", [(-0.128, 0, 0.362), (-0.06, 0, 0.358), (0, 0, 0.336), (0.06, 0, 0.358), (0.128, 0, 0.362)], "body")
    for i, (y, z, d, L, r) in enumerate(((0.13, 0.52, (0, 0.75, 0.75), 0.15, 0.055), (0.165, 0.41, (0, 0.9, 0.5), 0.15, 0.06), (0.17, 0.3, (0, 0.95, 0.35), 0.115, 0.052))):
        o, d = np.array([0, y, z]), unit(*d); b.add(f"spine{i}", blade([o - d * 0.03, o + d * L * 0.45, o + d * L], [r, r * 0.62, 0.003], (1, 0, 0), 0.42), HIDE, "body")
    rings(b, "tail", [(0, 0.05, 0.225), (0.06, 0.2, 0.185), (0.165, 0.315, 0.175), (0.245, 0.36, 0.255), (0.282, 0.36, 0.38), (0.285, 0.345, 0.5), (0.27, 0.33, 0.6)], [0.14, 0.13, 0.1, 0.082, 0.063, 0.042, 0.009], (0.44, 0.54, 0.64, 0.74, 0.84, 0.93))
    b.again(); add_mouth(b, head_tree(b)); b.ahead()
    b.form(voxel=0.0085, smooth=4, band=0.006, wband=0.035)
    b.again(); b.eyes(HC + (0.082, -0.098, 0.022), unit(0.78, -0.8, 0.12), (0.031, 0.022), EYE, fierce(INK, r=(0.27, 0.5), at=(-0.12, -0.12), core=0.0), "#BB83C3", cut=(0.1, 0.55), shut=1.0, lw=0.22, rimwide=1.16)
    k.export(out)


if __name__ == "__main__":
    nidoking(*args())
