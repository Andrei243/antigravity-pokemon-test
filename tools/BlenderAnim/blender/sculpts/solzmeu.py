# Solzmeu (Carpathia No. 10239, the sun-stealer: Fire / Dragon) sculpted from nothing on the skeleton and clips of the
# game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/solzmeu.py -- <the export's Solzmeu.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10239-Solzmeu.jpg) and its brief (CP-dex-6, "239"): the zmeu of
# the folk tales, a man-shaped dragon in bronze and burnished gold, broad in the shoulder and narrow in the waist, one
# hand on its hip and one hanging with its claws half shut, a horned head turned aside to its right in profile, proud
# under a sharp brow; a mane of fire that streams back from the crown and falls over the breast; plates of scale down
# throat and belly, plated shoulders, forearms and shins; its wings hung round it like a cloak, dark without and
# glowing within, their hems alight; the tail in a great loop on the ground behind; and behind the head, clear of it,
# the sun it stole: a disc, a ring round it and flames off both.
# The tale form (solzmeutale.py) runs this script and swaps the sun's colours by their values and leaves out the part
# named "sunrays": SUN, SUNRING and that name stay. Shared with the region's other legends through sibling("solzmeu"):
# Frame, tongue, caster, facet (a plate of scale laid on the built body), stroke.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, sheet, lathe, torus, srgb, inside, smoothstep, unit, spline, boxy, outward, sibling, args

g = sibling("glacirune")
ramp, Bird = g.ramp, g.Bird
kr = sibling("kirinine")
lick, surface_of = kr.lick, kr.surface_of
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes
plate = sibling("pugilord").plate

BRONZE, DEEP, LIT = "#915628", "#553015", "#B0712F"
PLATE, PLATE2, GOLD, GOLD2 = "#C58A3A", "#A5702F", "#DBA645", "#A06E2A"
HORN, GROOVE, CLAW = "#CBA254", "#7E582A", "#E0BC6E"
SUN, SUNRING = "#FFDC5A", "#FFB12A"
INK, IRIS = "#26120A", "#FFC83C"
GLOW = "#FF9A2A"
HOT = [(0, "#FFE27A"), (0.3, "#FFB534"), (0.62, "#F97418"), (1, "#E2480E")]
EMBER = [(0, "#FFB534"), (0.35, "#F97418"), (1, "#D63C0C")]
RED = [(0, "#F26A1C"), (0.5, "#E8500E"), (1, "#C6340A")]
YELLOW = [(0, "#FFF0A0"), (0.5, "#FFD452"), (1, "#FF9E26")]
FIRES = (EMBER, HOT, RED, YELLOW, EMBER, RED, HOT)


# ==== helpers ================================================================================================================
class Frame:
    """A part laid out about nought looking along -Y, then grown, turned (yaw toward +X, pitch up, roll: degrees) and set
    at c."""

    def __init__(self, c, size=1.0, yaw=0.0, pitch=0.0, roll=0.0):
        a, p, r = math.radians(yaw), math.radians(-pitch), math.radians(roll)
        Rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        Rx = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])
        Ry = np.array([[math.cos(r), 0, math.sin(r)], [0, 1, 0], [-math.sin(r), 0, math.cos(r)]])
        self.M, self.c, self.size = Rz @ Rx @ Ry, np.array(c, float), size

    def __call__(self, p):
        return np.asarray(p, float) * self.size @ self.M.T + self.c

    def way(self, d):
        return unit(*(np.asarray(d, float) @ self.M.T))

    def put(self, shape):
        return self(shape[0]), shape[1]


def tongue(b, name, pts, radii, axis, stops, bone, f=0.6, glow=GLOW, mirror=False, surface=None):
    """A lock like a tongue of fire whose colour runs along it (stops), in a light of its own."""
    V, F = lick(pts, radii, axis, f)
    L = spline(pts, per=10)
    j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1)
    b.add(name, (V, F), None, bone, tint=ramp(j / (len(L) - 1), stops), fuse=False, glow=glow, mirror=mirror, surface=surface)


def flare(p, d, L, r, side, bend=0.18, sway=0.1):
    """The line and the radii of a flame that stands on p along d: it leans to side, sways back and flicks over."""
    p, d, s = np.array(p, float), unit(*d), np.array(side, float)
    s = unit(*(s - d * (s @ d)))
    return ([p - d * r * 0.5, p + d * L * 0.25 + s * L * sway, p + d * L * 0.55 + s * L * sway * 0.3, p + d * L * 0.82 + s * L * bend * 0.45, p + d * L + s * L * bend * 1.5],
            [r * 0.8, r, r * 0.72, r * 0.38, 0.0015])


def caster(tree, yaw=0.0, c=(0, 0), reach=1.5):
    """A surface S(a, z) for facet and stroke: the body as seen by an eye that stands yaw degrees round toward +X from
    straight ahead of c (x, y): a in hundredths of a unit to that eye's right, z the height."""
    q = math.radians(yaw)
    d, r = np.array([math.sin(q), -math.cos(q), 0]), np.array([math.cos(q), math.sin(q), 0])
    o = np.array([c[0], c[1], 0.0])
    def S(a, z):
        a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float))
        out_ = np.empty(a.shape + (3,))
        for i in np.ndindex(a.shape):
            p = o + r * a[i] * 0.01 + np.array([0, 0, z[i]])
            h = tree.ray_cast(Vector(p + d * reach), Vector(-d))
            out_[i] = h[0] if h[0] is not None else p
        return out_
    return S


def facet(b, name, S, outline, colour, bone, lift=0.012, bevel=0.8, sink=0.012, surface="metal", **kw):
    """A plate of scale on the body: its outline in the caster's (a, z)."""
    b.k.add(name, plate(S, outline, lift, bevel=bevel, per=3, sink=sink), colour, bone, fuse=False, surface=surface, **kw)


def stroke(b, name, S, pts, r, colour, bone, lift=0.002, surface=None):
    """A line drawn on the body: points in the caster's (a, z), radii thinning to its ends."""
    P = S(np.array([p[0] for p in pts]), np.array([p[1] for p in pts]))
    P = P + unit(*(P[0] - P[0])) * 0 if False else P
    R = [r * q for q in np.interp(np.linspace(0, 1, len(P)), [0, 0.25, 0.75, 1], [0.35, 1, 1, 0.35])]
    b.k.add(name, outward(tube(P, R, seg=7, per=3)), colour, bone, fuse=False, surface=surface)


def talon(b, name, p, d, L, r, colour, bone, down=0.35, mirror=False):
    p, d = np.array(p, float), unit(*d)
    z = np.array([0, 0, 1.0])
    b.k.add(name, outward(tube([p - d * r * 0.6, p + d * L * 0.4, p + d * L * 0.75 - z * L * down * 0.45, p + d * L * 0.95 - z * L * down], [r, r * 0.86, r * 0.5, 0.0015], seg=9, per=3)),
            colour, bone, fuse=False, mirror=mirror, surface="shell")


# ==== the body ===============================================================================================================
def add_trunk(b):
    k = b.k
    k.add("pelvis", ell((0, 0.012, 0.79), (0.122, 0.098, 0.1)), BRONZE, "body")
    k.add("waist", tube([(0, 0.01, 0.83), (0, -0.002, 0.93), (0, 0.0, 1.02)], [0.103, 0.102, 0.122]), BRONZE, "body")
    k.add("ribs", ell((0, 0.012, 1.08), (0.172, 0.122, 0.135)), BRONZE, "body")
    k.add("pec", ell((0.083, -0.078, 1.128), (0.094, 0.056, 0.066), rot=(-8, 0, 0)), LIT, "body", mirror=True)
    k.add("lat", ell((0.135, 0.03, 1.06), (0.066, 0.082, 0.125), rot=(0, 12, 0)), BRONZE, "body", mirror=True)
    k.add("trap", tube([(0.02, 0.01, 1.27), (0.12, 0.022, 1.225), (0.2, 0.012, 1.19)], [0.066, 0.06, 0.058]), BRONZE, "body", mirror=True)
    # the hollows between the muscles, and the dark that lies under the plates
    k.paint(lambda P: 0.75 * inside(np.abs(P[:, 0]) - 0.105, 0.03) * inside(P[:, 2] - 1.075, 0.012) * (P[:, 1] < -0.02) * (P[:, 2] > 0.66), DEEP, on=["waist", "ribs", "pelvis"])
    k.paint(lambda P: 0.8 * inside(np.abs(P[:, 0]) - 0.008, 0.006) * (P[:, 1] < -0.05) * (P[:, 2] > 1.06) * (P[:, 2] < 1.19), DEEP, on=["pec"])
    k.paint(lambda P: 0.7 * smoothstep(1.09, 1.062, P[:, 2]) * (P[:, 1] < -0.06), DEEP, on=["pec"])


LEGS = {"legL": dict(s=-1, hip=(-0.108, 0.0, 0.775), knee=(-0.158, -0.105, 0.505), hock=(-0.152, 0.045, 0.235), ball=(-0.17, -0.075, 0.05), out=(-0.2, -1.0)),
        "legR": dict(s=1, hip=(0.108, 0.006, 0.775), knee=(0.192, -0.055, 0.495), hock=(0.228, 0.1, 0.24), ball=(0.265, -0.005, 0.05), out=(0.42, -1.0))}


def add_legs(b):
    k = b.k
    for bone, L in LEGS.items():
        H, K, A, B = (np.array(L[n], float) for n in ("hip", "knee", "hock", "ball"))
        s, fw = L["s"], unit(*L["out"], 0); sd = np.array([-fw[1], fw[0], 0]) * s if False else np.array([fw[1], -fw[0], 0]) * -1
        z = np.array([0, 0, 1.0])
        k.add(f"thigh{bone}", tube([H, H * 0.55 + K * 0.45 + (0.012 * s, -0.012, 0), K + (0, 0.004, 0.02)], [0.104, 0.1, 0.066], seg=20), BRONZE, bone)
        k.add(f"glute{bone}", ell(H + (0, 0.045, -0.01), (0.092, 0.08, 0.1)), BRONZE, bone)
        k.add(f"calf{bone}", tube([K, K * 0.62 + A * 0.38 + (0, 0.02, 0), A], [0.064, 0.062, 0.037], seg=18), BRONZE, bone)
        k.add(f"shank{bone}", tube([A, (A + B) / 2 + (0, 0.004, 0.0), B + (0, 0.01, 0.012)], [0.041, 0.036, 0.043], seg=16), BRONZE, bone)
        k.add(f"foot{bone}", ell(B + fw * 0.012 + (0, 0, -0.008), (0.062, 0.062, 0.04)), BRONZE, bone)
        for i, a in enumerate((-30, 0, 30)):
            q = math.radians(a); d = fw * math.cos(q) + sd * math.sin(q)
            t = B + d * 0.03 + (0, 0, -0.016)
            k.add(f"toe{bone}{i}", tube([t, t + d * 0.05 + (0, 0, 0.006), t + d * 0.088 - (0, 0, 0.008)], [0.032, 0.03, 0.0235], seg=12), BRONZE, bone)
            talon(b, f"claw{bone}{i}", t + d * 0.1 + (0, 0, 0.0), d, 0.068, 0.0195, CLAW, bone, down=0.3)
        # the spur at the hock
        back = unit(*(A - B) * (1, 1, 0))
        talon(b, f"spur{bone}", A + back * 0.02 + (0, 0, 0.004), back + z * 0.55, 0.085, 0.022, GOLD, bone, down=-0.35)
        k.paint(lambda P, K=K, s=s: 0.6 * smoothstep(0.03, 0.09, (P[:, 1] - K[1])) * inside(np.abs(P[:, 0] - K[0]) - 0.12, 0.02) * (P[:, 2] < 0.74), DEEP, on=[f"thigh{bone}", f"calf{bone}", f"shank{bone}"])


TAIL = [(0.0, 0.075, 0.8), (0.07, 0.2, 0.71), (0.22, 0.33, 0.585), (0.43, 0.42, 0.4), (0.62, 0.44, 0.2), (0.72, 0.36, 0.075), (0.62, 0.25, 0.056), (0.38, 0.235, 0.054), (0.08, 0.29, 0.054),
        (-0.25, 0.31, 0.052), (-0.52, 0.24, 0.05), (-0.67, 0.08, 0.048), (-0.62, -0.08, 0.044), (-0.47, -0.11, 0.038), (-0.38, -0.03, 0.03)]
TAILR = [0.088, 0.083, 0.075, 0.068, 0.063, 0.06, 0.058, 0.056, 0.055, 0.053, 0.051, 0.048, 0.043, 0.033, 0.014]


def add_tail(b):
    k = b.k
    k.add("tail", tube(TAIL, TAILR, seg=20, per=7), BRONZE, "tail")
    C = spline(TAIL, n=160); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(spline(TAIL, per=8), axis=0), axis=1))]); ks = np.interp(np.linspace(0, cum[-1], 160), cum[::8], np.arange(len(TAIL)))
    R = np.interp(ks, np.arange(len(TAIL)), TAILR)
    up = np.array([0, 0, 1.0])
    U = up[None] - T * T[:, 2:3]; U /= np.linalg.norm(U, axis=1, keepdims=True)
    def near(P):
        return np.concatenate([((q[:, None] - C[None]) ** 2).sum(2).argmin(1) for q in np.array_split(P, max(len(P) // 4000, 1))])
    def under(P):
        j = near(P); q = P - C[j]
        return j, (q * U[j]).sum(1) / R[j]
    # its belly in pale bands, its ridge dark
    k.paint(lambda P: (lambda j, h: inside(h + 0.25, 0.1) * (0.35 + 0.65 * (np.abs(((j / 160 * 34) % 1.0) - 0.5) < 0.38)))(*under(P)), LIT, on=["tail"])
    k.paint(lambda P: (lambda j, h: 0.85 * inside(0.62 - h, 0.12))(*under(P)), DEEP, on=["tail"])
    # fire along the ridge, and at the end
    n = 0
    for i in range(14, 158, 6):
        grow = 1.0 + 0.45 * smoothstep(120, 156, i)
        d = U[i] * 0.42 + T[i] * 1.0
        L = (0.105 + 0.03 * math.sin(n * 2.4)) * grow
        pts, rr = flare(C[i] + U[i] * (R[i] - 0.014), d, L, 0.022 * grow, U[i], bend=0.16, sway=-0.06)
        side = np.cross(T[i], U[i])
        tongue(b, f"tailfire{n}", pts, rr, side, FIRES[(n * 2) % 4], "tail", f=0.62)
        n += 1
    e, t = C[-1], T[-1]
    for j, (dx, L, st) in enumerate(((0.0, 0.19, HOT), (0.5, 0.14, EMBER), (-0.45, 0.13, RED), (0.1, 0.1, YELLOW))):
        s = np.cross(t, up)
        pts, rr = flare(e - t * 0.05 + (0, 0, 0.01), t * 0.6 + up * 0.75 + s * dx, L, 0.036 if j < 3 else 0.024, s, bend=0.15)
        tongue(b, f"tailend{j}", pts, rr, s * 0.5 + t * 0.2, st, "tail", f=0.75)


# ==== the arms: each a piece of its own, so that the hand on the hip draws no skin with it ===================================
ARMS = {"armR": dict(s=1, S=(0.232, 0.006, 1.168), E=(0.4, 0.075, 0.99), W=(0.262, -0.02, 0.888), fw=(-0.62, -0.58, -0.5), side=(-0.35, -0.3, 0.85)),
        "armL": dict(s=-1, S=(-0.232, 0.0, 1.168), E=(-0.312, 0.045, 0.955), W=(-0.33, -0.065, 0.765), fw=(0.06, -0.35, -0.93), side=(0.35, -0.9, 0.3))}


def add_arm(b, bone):
    k, A = b.k, ARMS[bone]
    s, S, E, W = A["s"], *(np.array(A[n], float) for n in ("S", "E", "W"))
    fw = unit(*A["fw"]); sd = np.array(A["side"], float); sd = unit(*(sd - fw * (sd @ fw))); pn = np.cross(fw, sd)     # along the hand, toward the thumb, off the palm
    k.add("deltoid", ell(S, (0.094, 0.092, 0.092)), BRONZE, bone)
    k.add("upper", tube([S, (S + E) / 2 + (0.012 * s, -0.012, 0.0), E], [0.066, 0.063, 0.046], seg=18), BRONZE, bone)
    k.add("fore", tube([E, E * 0.62 + W * 0.38, W], [0.048, 0.056, 0.034], seg=18), BRONZE, bone)
    H = W + fw * 0.05
    k.add("palm", ell(H, (0.03, 0.03, 0.03)), BRONZE, bone)
    k.add("palm2", tube([W, H + sd * 0.012, H + fw * 0.02 + sd * 0.018], [0.034, 0.034, 0.03]), BRONZE, bone)
    k.add("palm3", tube([W, H - sd * 0.016, H + fw * 0.016 - sd * 0.022], [0.033, 0.033, 0.029]), BRONZE, bone)
    inward = pn if pn @ np.array([-s, 0.2, 0]) > 0 else -pn                                    # the way the fingers curl: toward the body
    for i, a in enumerate((0.034, 0.012, -0.012, -0.034)):
        r = H + fw * 0.03 + sd * a
        d0 = unit(*(fw + sd * a * 5)); d1 = unit(*(d0 + inward * (0.75 if s < 0 else 0.35)))
        m = r + d0 * 0.045; e = m + d1 * 0.036
        k.add(f"finger{i}", tube([r, m, e], [0.0195, 0.0185, 0.016], seg=10), BRONZE, bone)
        c = unit(*(d1 + inward * 0.4))
        k.add(f"nail{i}", outward(tube([e, e + d1 * 0.026, e + c * 0.056], [0.0165, 0.0125, 0.0015], seg=8, per=3)), CLAW, bone, fuse=False, surface="shell")
    t = H - fw * 0.012 + sd * 0.034; d0 = unit(*(sd * 0.9 + fw * 0.55 + inward * 0.35)); m = t + d0 * 0.034
    k.add("thumb", tube([t, m, m + unit(*(d0 + fw)) * 0.024], [0.0205, 0.0185, 0.016], seg=10), BRONZE, bone)
    c = m + unit(*(d0 + fw)) * 0.026
    k.add("thumbnail", outward(tube([c, c + fw * 0.02 + d0 * 0.006, c + fw * 0.05], [0.0165, 0.0125, 0.0015], seg=8, per=3)), CLAW, bone, fuse=False, surface="shell")

    # the shoulder's plates: three lames, each over the next, the highest turned up in a collar
    d = unit(*(E - S)); o = unit(s * 0.8, -0.35, 0.5); o = unit(*(o - d * (o @ d))); q = np.cross(d, o)
    def lame(r, a0, a1, wide, thick, lip=0.0, c=S):
        def at(u, v):
            th = (u * 2 - 1) * math.radians(wide)
            drop = 0.3 * np.cos(th * 0.9) ** 2                                                    # the hem comes to a point
            la = np.radians(a0) + (np.radians(a1) - np.radians(a0)) * v * (0.72 + drop)
            rr = r * (1 + lip * (1 - v) ** 2)
            return c + (o * np.cos(th)[..., None] + q * np.sin(th)[..., None]) * (rr * np.cos(la))[..., None] + d * (rr * np.sin(la))[..., None]
        return outward(sheet(at, 19, 8, thick))
    k.add("lame2", lame(0.09, 26, 74, 100, 0.013, c=S + d * 0.03), PLATE2, bone, fuse=False, surface="metal")
    k.add("lame1", lame(0.099, 0, 52, 104, 0.014, c=S + d * 0.012), PLATE, bone, fuse=False, surface="metal")
    k.add("lame0", lame(0.108, -20, 24, 100, 0.015, lip=0.06), GOLD, bone, fuse=False, surface="metal")
    rim = [S + (o * math.cos(t) + q * math.sin(t)) * 0.108 * 1.06 * math.cos(math.radians(-20)) + d * 0.108 * 1.06 * math.sin(math.radians(-20)) for t in np.radians(np.linspace(-100, 100, 11))]
    k.add("lamerim", outward(tube(rim, [0.0105] * 11, seg=8, per=3)), GOLD2, bone, fuse=False, surface="metal")
    # the bracer: four pointed cuffs up the forearm, gold at their edges, and fire off the elbow
    d = unit(*(E - W)); L = float(np.linalg.norm(E - W)); a = unit(s * 0.75, -0.6, 0.2); a = unit(*(a - d * (a @ d))); c = np.cross(d, a)
    for i in range(4):
        t0 = 0.02 + 0.215 * i
        r0, r1 = 0.043 + 0.0068 * i, 0.054 + 0.0068 * i
        def cuff(u, v, t0=t0, r0=r0, r1=r1):
            th = 2 * math.pi * u
            tip = 0.16 * np.clip(np.cos(th), 0, 1) ** 1.6
            h = L * (t0 + (0.235 + tip) * v)
            r = r0 + (r1 - r0) * v ** 0.8
            return W + d * h[..., None] + (a * np.cos(th)[..., None] + c * np.sin(th)[..., None]) * r[..., None]
        k.add(f"cuff{i}", outward(sheet(cuff, 25, 5, 0.012)), (PLATE, PLATE2, PLATE, GOLD)[i], bone, fuse=False, surface="metal")
    out_ = unit(s * 0.8, 0.45, 0.35)
    for j, (dd, L_, st, o_) in enumerate(((out_ + (0, 0, 0.35), 0.15, HOT, 0.0), (out_ + (0, 0.2, 0.9), 0.12, EMBER, 0.012), (out_ - (0, 0, 0.35), 0.105, RED, 0.012))):
        pts, rr = flare(E + out_ * 0.03 + (0, o_, 0), dd, L_, 0.03, (0, 0, 1), bend=0.2)
        tongue(b, f"armfire{j}", pts, rr, (0.45, -0.85, 0), st, bone, f=0.6)


# ==== the wings ==============================================================================================================
WS, WE, WW = (0.1, 0.1, 1.17), (0.345, 0.215, 1.11), (0.565, 0.115, 1.42)
RAYS = [[(0.565, 0.095, 1.405), (0.625, -0.01, 1.09), (0.635, -0.065, 0.68), (0.565, -0.085, 0.19)],
        [(0.577, 0.113, 1.405), (0.72, 0.06, 1.11), (0.805, 0.045, 0.74), (0.765, 0.03, 0.34)],
        [(0.568, 0.132, 1.4), (0.69, 0.195, 1.09), (0.77, 0.27, 0.74), (0.725, 0.3, 0.42)],
        [(0.347, 0.222, 1.095), (0.45, 0.33, 0.92), (0.5, 0.4, 0.71), (0.465, 0.41, 0.5)],
        [(0.105, 0.11, 1.15), (0.135, 0.17, 1.0), (0.145, 0.19, 0.87), (0.14, 0.18, 0.74)]]
OUTER = [(0, "#2F1910"), (0.5, "#3D2012"), (0.85, "#5C2A12"), (1, "#7C3812")]
INNER = [(0, "#57290F"), (0.4, "#7A3A14"), (0.8, "#A64D15"), (1, "#C65E18")]
HEM = [(0, "#E2621A"), (0.35, "#F88A22"), (0.75, "#FFC03C"), (1, "#FFE07A")]


def add_wings(b):
    k = b.k
    R = np.stack([spline(r, n=25) for r in RAYS]); m = len(R); per = 15
    nv = per * (m - 1) + 1
    rs = np.random.RandomState(239)
    v0 = np.linspace(0, m - 1, nv); i0 = np.minimum(v0.astype(int), m - 2); g0 = v0 - i0
    end = 1 - np.array([0.15, 0.13, 0.17, 0.12])[i0] * np.sin(np.pi * g0) ** 0.7
    # the line where the hem takes fire: tongues of uneven height, three to a panel
    f3 = (g0 * 3) % 1.0; hi = rs.uniform(0.09, 0.3, 3 * (m - 1))[np.minimum((v0 * 3).astype(int), 3 * (m - 1) - 1)]
    burn = end - 0.1 - hi * (1 - np.abs(2 * f3 - 1)) ** 1.25
    def at(u, v, lo, hi_):
        j = np.round(v * (nv - 1)).astype(int)
        q = np.clip(lo[j] + (hi_[j] - lo[j]) * u, 0, 1)
        t = q * 24
        A = np.stack([np.stack([np.interp(t, np.arange(25), r[:, c]) for c in range(3)], -1) for r in R])
        i, gg = i0[j], g0[j]
        a, c = np.take_along_axis(A, i[None, ..., None], 0)[0], np.take_along_axis(A, i[None, ..., None] + 1, 0)[0]
        p = a + (c - a) * gg[..., None]
        out_ = p * (1, 1, 0) - np.array([0.12, 0.1, 0]); out_ /= np.linalg.norm(out_, axis=-1, keepdims=True)
        return p + out_ * (0.045 * np.sin(np.pi * gg) * np.clip(q * 1.6, 0, 1))[..., None]
    zero = np.zeros(nv)
    # which of the sheet's two faces looks out: asked of the surface itself
    def skin(name, lo, hi_, nu, tint, glow):
        V, F = sheet(lambda u, v: at(u, v, lo, hi_), nu, nv, 0.012)
        n = nu * nv; mid = V[:n] - V[n:]; first_out = (mid[:, 0].reshape(nu, nv)[nu // 2, nv // 4]) > 0
        u = np.repeat(np.linspace(0, 1, nu), nv)
        C = np.concatenate([tint(u, first_out), tint(u, not first_out)])
        b.add(name, outward((V, F)), None, "wing{s}", tint=C, fuse=False, mirror=True, glow=glow, surface="leather")
    skin("webdark", zero, burn, 11, lambda u, o: ramp(u, OUTER if o else INNER), None)
    skin("webfire", burn - 0.004, end, 6, lambda u, o: ramp(u, HEM), GLOW)
    # the arm and its fingers, their points gold
    arm = [np.array(p) for p in (WS, WE, WW)]
    k.add("wingupper", outward(tube([arm[0] - (0.03, 0.02, 0), (arm[0] + arm[1]) / 2 + (0, 0.012, -0.012), arm[1]], [0.042, 0.034, 0.031], seg=12)), DEEP, "wing{s}", fuse=False, mirror=True, surface="scales")
    k.add("wingfore", outward(tube([arm[1] - (0.004, 0, 0.01), (arm[1] + arm[2]) / 2 + (0.022, 0.01, -0.01), arm[2]], [0.033, 0.03, 0.034], seg=12)), DEEP, "wing{s}", fuse=False, mirror=True, surface="scales")
    k.add("wrist", outward(ell(arm[2], (0.037, 0.04, 0.045), sub=2)), PLATE2, "wing{s}", fuse=False, mirror=True, surface="scales")
    k.add("thumbclaw", outward(tube([arm[2] + (0, 0, 0.0), arm[2] + (-0.006, -0.012, 0.075), arm[2] + (-0.05, -0.03, 0.15), arm[2] + (-0.105, -0.045, 0.19)], [0.035, 0.03, 0.018, 0.0015], seg=12)), GOLD, "wing{s}", fuse=False, mirror=True,
          surface="shell")
    for j, (r0, cut) in enumerate(((0.021, 0.62), (0.018, 0.74), (0.017, 0.76), (0.016, 0.76))):
        P = R[j]; w = np.interp(np.linspace(0, 1, 25), [0, 0.6, 1], [r0, r0 * 0.75, 0.002]); c = int(cut * 24)
        k.add(f"bone{j}", outward(tube(P[:c + 1:2], w[:c + 1:2], seg=9, per=2)), PLATE2 if j else PLATE, "wing{s}", fuse=False, mirror=True, surface="shell")
        k.add(f"bonetip{j}", outward(tube(P[c - 1::2], w[c - 1::2] * 1.12, seg=9, per=2)), GOLD, "wing{s}", fuse=False, mirror=True, surface="shell")



# ==== the sun it stole =======================================================================================================
SC, SN = np.array([-0.385, 0.2, 1.42]), unit(0.42, -0.9, 0.06)


def add_sun(b):
    k = b.k
    a = unit(*np.cross((0, 0, 1.0), SN)); c = np.cross(SN, a)
    k.add("sundisc", lathe(SC, SN, [(0, -0.034), (0.06, -0.03), (0.104, -0.016), (0.118, 0.0), (0.104, 0.016), (0.06, 0.03), (0, 0.034)], seg=40), SUN, "body", fuse=False, glow=SUN, surface="shell")
    k.add("sunring", lathe(SC, SN, [(0.222, -0.013), (0.252, -0.013), (0.258, 0), (0.252, 0.013), (0.222, 0.013), (0.216, 0), (0.222, -0.013)], seg=56), SUNRING, "body", fuse=False, glow=SUNRING, surface="shell")
    Vs, Fs, n = [], [], 0
    def ray(th, r0, L, w, bend):
        e, f = math.cos(th) * a + math.sin(th) * c, -math.sin(th) * a + math.cos(th) * c
        p = SC + e * r0
        return lick([p - e * w * 0.5, p + e * L * 0.25 + f * L * 0.08 * bend, p + e * L * 0.55 - f * L * 0.05 * bend, p + e * L * 0.82 + f * L * 0.06 * bend, p + e * L + f * L * 0.26 * bend], [w * 0.9, w, w * 0.66, w * 0.32, 0.0012], SN, 0.5)
    for i in range(10):
        shapes = [ray(2 * math.pi * i / 10 + 0.12, 0.112, 0.098 if i % 2 == 0 else 0.075, 0.022, 1 if i % 2 else -1)]
        for V, F in shapes:
            Vs.append(V); Fs += [[q + n for q in f] for f in F]; n += len(V)
    for i in range(16):
        th = 2 * math.pi * i / 16
        high = 0.105 if i % 2 == 0 else 0.066
        for V, F in (ray(th, 0.248, high, 0.026 if i % 2 == 0 else 0.02, 1 if i % 4 < 2 else -1),):
            Vs.append(V); Fs += [[q + n for q in f] for f in F]; n += len(V)
    k.add("sunrays", (np.vstack(Vs), Fs), "#FF9F2C", "body", fuse=False, glow="#FF9F2C", surface="shell")


# ==== the head ===============================================================================================================
HEAD = Frame((-0.012, -0.098, 1.476), size=1.2, yaw=-36, pitch=-4)
JOINT = np.array([0, -0.04, 1.27])


def add_head(b):
    k, h = b.k, HEAD
    st = dict(fuse=False, surface="shell")
    k.add("neck", tube([(0, 0.012, 1.2), (0, -0.02, 1.3), (0.004, -0.06, 1.4), h((0, 0.02, -0.01))], [0.098, 0.076, 0.066, 0.064], seg=22), BRONZE, "head")
    def crown(V):
        V = V.copy(); t = np.clip(-V[:, 1], 0, 1); V[:, 0] *= 1 - 0.18 * t; V[:, 2] *= 1 - 0.22 * t * (V[:, 2] > 0)
        return V
    k.add("skull", h.put(ell((0, 0.0, 0.004), (0.07, 0.084, 0.067), deform=crown)), BRONZE, "head")
    def bill(V):
        V = boxy(2.7)(V)
        t = np.clip(-V[:, 1], -1, 1); V[:, 0] *= 0.86 - 0.18 * t; V[:, 2] *= 0.92 - 0.12 * t
        return V
    k.add("muzzle", h.put(ell((0, -0.112, -0.012), (0.05, 0.088, 0.034), rot=(5, 0, 0), deform=bill)), BRONZE, "head")
    k.add("nosetip", h.put(ell((0, -0.178, -0.012), (0.034, 0.024, 0.027))), BRONZE, "head")
    k.add("jaw", h.put(tube([(0, 0.0, -0.038), (0, -0.09, -0.05), (0, -0.152, -0.053)], [0.047, 0.038, 0.027])), "#A3672C", "head")
    k.add("chin", h.put(ell((0, -0.158, -0.076), (0.02, 0.022, 0.024), rot=(-20, 0, 0))), "#A3672C", "head")
    k.add("cheek", h.put(ell((0.044, -0.012, -0.03), (0.032, 0.052, 0.036))), LIT, "head")
    k.add("cheekb", h.put(ell((-0.044, -0.012, -0.03), (0.032, 0.052, 0.036))), LIT, "head")
    for s in (1, -1):
        m = np.array([s, 1, 1.0])
        T = lambda name, pts, r, col, seg=12, per=5: k.add(f"{name}{s}", outward(h.put(tube([np.array(p) * m for p in pts], r, seg=seg, per=per))), col, "head", **st)
        # the brow: a ridge that rises from the nose and leaves the head in a point
        V, F = lick([np.array(p) * m for p in ((0.018, -0.15, 0.024), (0.033, -0.1, 0.034), (0.054, -0.056, 0.05), (0.075, 0.0, 0.068), (0.096, 0.055, 0.082))], [0.011, 0.0165, 0.0195, 0.0145, 0.0015], (0.35 * s, -0.2, 1), 0.8)
        k.add(f"brow{s}", h.put((V, F)), DEEP, "head", **st)
        # the great horns, back and then up, ringed; the lesser behind the jaw; the spikes of the cheek
        P = [(0.036, -0.012, 0.052), (0.064, 0.06, 0.085), (0.095, 0.145, 0.095), (0.118, 0.212, 0.122), (0.126, 0.242, 0.18), (0.138, 0.275, 0.25)]
        R = [0.034, 0.032, 0.029, 0.0245, 0.0155, 0.0015]
        T("horn", P, R, HORN, seg=14, per=6)
        L = spline([np.array(p) * m for p in P], n=61); rr = np.interp(np.linspace(0, 1, 61), np.linspace(0, 1, 6), R)
        for i, j in enumerate((6, 13, 20, 27, 34, 41)):
            k.add(f"hornring{s}{i}", h.put(torus(L[j], L[j + 1] - L[j - 1], rr[j] + 0.0002, 0.0038, seg=16, rseg=6)), GROOVE, "head", **st)
        T("lowhorn", [(0.058, 0.012, 0.004), (0.082, 0.066, 0.006), (0.1, 0.112, 0.022), (0.108, 0.148, 0.052)], [0.02, 0.0185, 0.012, 0.0015], HORN)
        T("spike", [(0.062, 0.022, -0.032), (0.084, 0.056, -0.036), (0.096, 0.088, -0.026)], [0.0155, 0.0115, 0.0012], HORN, seg=9)
        T("spikelow", [(0.05, 0.014, -0.056), (0.066, 0.04, -0.066), (0.072, 0.066, -0.062)], [0.0125, 0.0092, 0.0012], HORN, seg=9)
        T("nostril", [(0.021, -0.185, 0.002), (0.0265, -0.172, 0.006)], [0.0062, 0.0045], INK, seg=8, per=2)
        # the mouth, along the lip and up at its corner
        T("mouth", [(0.004, -0.2, -0.037), (0.026, -0.187, -0.0385), (0.0415, -0.14, -0.034), (0.0475, -0.095, -0.031), (0.054, -0.062, -0.032), (0.066, -0.034, -0.042)], [0.003, 0.0042, 0.0046, 0.0046, 0.0042, 0.0012], INK, seg=7, per=4)
        for i, (y, z) in enumerate(((-0.155, 0.03), (-0.118, 0.037))):
            T(f"nosespine{i}", [(0.008, y, z - 0.008), (0.008, y + 0.014, z + 0.01), (0.008, y + 0.032, z + 0.018)], [0.009, 0.0065, 0.001], DEEP, seg=8, per=3)
    k.paint(lambda P: 0.55 * inside(np.abs(((P - h.c) @ h.M)[:, 0]) - 0.03, 0.012) * (((P - h.c) @ h.M)[:, 2] > 0.0) * (P[:, 2] > 1.44), DEEP, on=["skull", "muzzle", "nosetip"])


def add_mane(b):
    h = HEAD
    # its mass: from between the horns down the nape on to the shoulders
    b.k.add("manecore0", outward(h.put(ell((0, 0.085, 0.045), (0.075, 0.105, 0.085), sub=3))), "#F0641A", "head", fuse=False, glow=GLOW)
    b.k.add("manecore1", outward(ell((0.05, 0.05, 1.34), (0.1, 0.1, 0.15), rot=(-12, 0, 0), sub=3)), "#EC5A14", "head", fuse=False, glow=GLOW)
    n = 0
    back = h.way((0, 1, 0)); up = np.array([0, 0, 1.0]); side = h.way((1, 0, 0))
    def lock(p, d, L, r, st, sway=1, curl=0.2, bone="head"):
        nonlocal n
        p, d = np.array(p, float), unit(*d); u = unit(*(up - d * (up @ d)))
        w = side * (1 if (p - h.c) @ side > 0 else -1)
        pts = [p - d * r, p + d * L * 0.22 - u * L * 0.05 * sway, p + d * L * 0.48 + u * L * 0.05 * sway + w * L * 0.02, p + d * L * 0.74 - u * L * 0.02 * sway, p + d * L * 0.93 + u * L * curl * 0.35, p + d * L * 0.99 + u * L * curl]
        tongue(b, f"mane{n}", pts, [r * 0.7, r, r * 0.95, r * 0.66, r * 0.3, 0.0015], unit(*(side + d * 0.0)), st, bone, f=0.7)
        n += 1
    # the crest between the horns, thrown up and back
    for i, (x, y, z, d, L, r) in enumerate(((0.0, -0.04, 0.06, (0, 0.35, 1), 0.13, 0.026), (0.02, -0.01, 0.07, (0.12, 0.6, 1), 0.17, 0.032), (-0.02, 0.005, 0.07, (-0.15, 0.6, 1), 0.16, 0.032), (0.0, 0.05, 0.085, (0.05, 1, 0.85), 0.19, 0.038),
                                            (0.03, 0.075, 0.08, (0.12, 1, 0.55), 0.215, 0.04), (-0.03, 0.08, 0.08, (-0.14, 1, 0.55), 0.205, 0.04), (0.0, 0.115, 0.07, (0.02, 1, 0.3), 0.235, 0.043))):
        lock(h((x, y, z)), h.way(d), L, r, FIRES[(i * 3 + 1) % 7], sway=1 if i % 2 else -1)
    # the flanks of it, row under row, streaming back and falling to the shoulders
    for r_, (y0, z, a, L, r) in enumerate(((0.08, 1.505, 0.12, 0.33, 0.044), (0.075, 1.45, -0.02, 0.37, 0.048), (0.07, 1.395, -0.16, 0.38, 0.048), (0.06, 1.34, -0.36, 0.36, 0.046), (0.05, 1.285, -0.62, 0.32, 0.043))):
        for i, x in enumerate((-0.085, -0.045, 0.0, 0.045, 0.085)):
            c = np.array([h.c[0] + (0.02 + 0.012 * r_), h.c[1] + 0.02 + 0.014 * r_, z])
            p = c + back * (y0 + 0.035 * (1 - (x / 0.085) ** 2) - 0.03) + side * x
            d = back + side * x * 3.4 + up * (a + 0.12 * math.sin(n * 2.1))
            lock(p, d, L * (1 + 0.14 * math.sin(n * 1.7)) * (1.08 - 1.6 * abs(x)), r, FIRES[(n * 3 + r_) % 7], sway=1 if (i + r_) % 2 else -1, curl=0.2 + 0.08 * math.sin(n * 2.9))
    # thin bright streaks over them, on both sides
    for r_ in range(6):
        for s in (1, -1):
            z = 1.54 - 0.047 * r_
            p = np.array([h.c[0] + 0.02 + 0.01 * r_, h.c[1] + 0.03 + 0.012 * r_, z]) + back * (0.03 + 0.012 * (r_ % 2)) + side * s * (0.112 if r_ else 0.08)
            lock(p, back + side * s * 0.12 + up * (0.12 - 0.13 * r_), 0.27 + 0.05 * math.sin(r_ * 2.0 + s), 0.0195, (YELLOW, RED, HOT)[(r_ + (s > 0)) % 3], sway=1 if r_ % 2 else -1, curl=0.26)
    # the locks that fall before the shoulders on to the breast
    for i, (P, r, st) in enumerate((([(0.062, -0.03, 1.33), (0.1, -0.09, 1.27), (0.112, -0.135, 1.2), (0.088, -0.152, 1.14), (0.1, -0.158, 1.085)], 0.031, HOT), ([(0.085, -0.02, 1.32), (0.135, -0.07, 1.26), (0.155, -0.115, 1.21), (0.145, -0.135, 1.165), (0.165, -0.135, 1.12)], 0.028, EMBER),
                                    ([(-0.062, -0.03, 1.33), (-0.105, -0.085, 1.27), (-0.118, -0.13, 1.2), (-0.098, -0.15, 1.135), (-0.085, -0.158, 1.075)], 0.031, HOT), ([(-0.09, -0.02, 1.32), (-0.14, -0.065, 1.265), (-0.165, -0.105, 1.215), (-0.158, -0.13, 1.17), (-0.18, -0.125, 1.13)], 0.028, RED),
                                    ([(0.05, -0.05, 1.31), (0.075, -0.115, 1.25), (0.066, -0.14, 1.2), (0.05, -0.145, 1.16)], 0.02, YELLOW), ([(-0.05, -0.05, 1.31), (-0.078, -0.112, 1.25), (-0.075, -0.138, 1.2), (-0.055, -0.145, 1.15)], 0.02, YELLOW))):
        tongue(b, f"fall{i}", P, [r * 0.7, r, r * 0.85, r * 0.5, 0.0015][:len(P) - 1] + [0.0015], (0.3 * (1 if P[0][0] > 0 else -1), -1, 0.2), st, "body", f=0.5)


# ==== the plates of scale ====================================================================================================
def add_plates(b, tree):
    F0 = caster(tree)
    chev = lambda w, z, h_, dip: [(-w, z + h_), (0, z + h_ - dip * 0.55), (w, z + h_), (w * 0.9, z), (0, z - dip), (-w * 0.9, z)]
    # the belly: a column of chevrons, and the ribs' plates that lie toward it
    for i, z in enumerate((1.022, 0.966, 0.91, 0.854, 0.798)):
        w = (5.6, 5.4, 5.0, 4.6, 4.0)[i]
        facet(b, f"belly{i}", F0, chev(w, z, 0.052, 0.02), PLATE if i % 2 == 0 else LIT, "body", lift=0.013)
        if i < 4:
            for s in (1, -1):
                q = [(s * (w + 0.7), z + 0.052), (s * (w + 6.2 - 0.6 * i), z + 0.082), (s * (w + 6.0 - 0.6 * i), z + 0.036), (s * (w + 0.5), z - 0.001)]
                facet(b, f"rib{i}{s}", F0, q, PLATE2, "body", lift=0.01)
    facet(b, "fork", F0, [(-3.4, 0.79), (0, 0.772), (3.4, 0.79), (2.4, 0.735), (0, 0.69), (-2.4, 0.735)], PLATE2, "body", lift=0.011)
    # the throat, seen from where the head looks half the way
    for i, (z, w, y) in enumerate(((1.347, 3.7, -22), (1.3, 4.0, -17), (1.252, 4.4, -11), (1.206, 4.8, -5))):
        facet(b, f"throat{i}", caster(tree, yaw=y, c=(0, -0.02)), chev(w, z, 0.046, 0.018), PLATE if i % 2 else GOLD, "head" if z > 1.24 else "body", lift=0.011)
    # each leg: a plate down the outer thigh, a pointed cap on the knee, chevrons down the shin and over the foot
    for bone, L in LEGS.items():
        s = L["s"]; K, A, B, H = (np.array(L[n], float) for n in ("knee", "hock", "ball", "hip"))
        yaw = 26 * s if s > 0 else -16
        S = caster(tree, yaw=yaw, c=K[:2])
        facet(b, f"knee{bone}", S, [(-4.4, K[2] - 0.004), (-3.6, K[2] + 0.05), (0, K[2] + 0.112), (3.6, K[2] + 0.05), (4.4, K[2] - 0.004), (0, K[2] - 0.056)], GOLD, bone, lift=0.017)
        So = caster(tree, yaw=62 * s, c=((H + K) / 2)[:2])
        for i, z in enumerate((0.7, 0.628)):
            facet(b, f"cuisse{bone}{i}", So, [(-4.6 * s, z + 0.07), (4.6 * s, z + 0.062), (4.2 * s, z), (0.6 * s, z - 0.042), (-4.4 * s, z + 0.012)], (PLATE2, PLATE)[i], bone, lift=0.011)
        for i, t in enumerate((0.3, 0.52, 0.74)):
            c = K + (A - K) * t
            facet(b, f"shin{bone}{i}", caster(tree, yaw=yaw, c=c[:2]), chev(3.5 - 0.45 * i, c[2] - 0.012, 0.05, 0.02), (PLATE, PLATE2, PLATE)[i], bone, lift=0.011)
        for i, t in enumerate((0.3, 0.7)):
            c = A + (B - A) * t
            facet(b, f"instep{bone}{i}", caster(tree, yaw=yaw, c=c[:2]), chev(2.9 + 0.5 * i, c[2] + 0.002, 0.046, 0.017), (GOLD, PLATE)[i], bone, lift=0.01)
    # and down the back, broad ones between the wings
    Bk = caster(tree, yaw=180)
    for i, z in enumerate((1.14, 1.075, 1.01, 0.945, 0.88)):
        facet(b, f"back{i}", Bk, chev((6.2, 6.4, 5.8, 5.2, 4.8)[i], z, 0.06, 0.022), PLATE2 if i % 2 else PLATE, "body", lift=0.012)


# ==== the eyes: gold, long, cut by the slope of the brow =====================================================================
ALMOND = [(-1.0, -0.62), (-0.5, -0.06), (0.05, 0.34), (0.6, 0.68), (1.02, 0.86), (0.92, 0.1), (0.45, -0.55), (-0.1, -0.85), (-0.65, -0.9)]


def eye(u, v):
    c = np.tile(srgb("#FFE9A0"), (len(u), 1))
    c[np.hypot((u + 0.05) / 0.62, (v + 0.1) / 0.8) < 1] = srgb(IRIS)
    c[np.hypot((u + 0.05) / 0.2, (v + 0.1) / 0.66) < 1] = srgb(INK)
    c[np.hypot((u - 0.2) / 0.14, (v - 0.22) / 0.18) < 1] = (1, 1, 1)
    return c


def solzmeu(src, out):
    k = Kit(src, coat="scales")
    b = Bird(k)
    add_trunk(b)
    add_legs(b)
    add_tail(b)
    add_head(b)
    tree = surface_of(k, 0.014, 4)
    add_plates(b, tree)
    add_mane(b)
    add_wings(b)
    add_sun(b)
    b.build(voxel=0.014, smooth=4, band=0.008, wband=0.03)
    for bone in ARMS:
        add_arm(b, bone)
        b.build(voxel=0.0115, smooth=4, band=0.008, wband=0.02, name=bone.replace("arm", "limb"))
    E = []
    for s in (1, -1):
        n = HEAD.way((0.86 * s, -0.42, 0.28))
        p = HEAD((0.0525 * s, -0.056, 0.0215))
        E.append((steady(k, p, n, reach=0.003), n))
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0335, 0.0215), ALMOND, eye, "#8A5224", INK, rimwide=1.3, shut=1.0, line=0.2, rings=24, segs=72))
    k.export(out)


if __name__ == "__main__":
    solzmeu(*args())
