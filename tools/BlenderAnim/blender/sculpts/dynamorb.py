# Dynamorb (No. 2101 of our own, grown from Electrode) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dynamorb.py -- <the export's Dynamorb.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2101-Dynamorb.jpg): Electrode turned over again, red above and white
# below, and become a machine: a heavy band of dark steel stands proud round its middle, bolted with great slotted
# studs; the red dome is plated, its mischievous brows two thick lids of armour that fold down over a pair of glowing
# eyes in steel sockets, its grin a louvred grille over the band, vents at its sides. Two hoops of wire cross round it,
# current crawling along them.
# The ball and the way a patch is laid on it are Voltorb's (sibling("voltorb")), as Electrode's are.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, blade, lathe, loop, srgb, unit, polygon, axes, outward, sibling, args

v = sibling("voltorb")
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

RED, RED2, SEAM, WHITE = "#B8424F", "#A43946", "#74242F", "#E6E2D8"
BAND, BAND2, STUD, SLOT = "#64605D", "#4C4846", "#85817D", "#2A2624"
FRAME, LOUVRE, DARK, WIRE, SPARK, INK = "#BDB9B4", "#8A7E78", "#463634", "#8E8B87", "#FFF3A0", "#2C1C1E"

C, R = np.array([0, 0, 0.3]), 0.3
LINE = -0.08                                                          # where red meets white, under the band


def on(az, el, lift=0.0):
    """A point of the ball by its azimuth (0 the front, + toward +X) and elevation in degrees, lifted off it; and its
    normal."""
    a, e = math.radians(az), math.radians(el)
    n = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])
    return C + n * (R + lift), n


def band(k):
    z0, z1, r = -0.31 * R, 0.14 * R, R * 1.052
    k.add("band", lathe(C, (0, 0, 1), [(0, z0), (r - 0.012, z0), (r - 0.003, z0 + 0.004), (r, z0 + 0.012), (r, z1 - 0.012), (r - 0.003, z1 - 0.004), (r - 0.012, z1), (0, z1)], seg=96), BAND, "body", fuse=False, surface="metal")
    for nm, z in (("lipup", z1 - 0.007), ("liplow", z0 + 0.007)):
        k.add(nm, loop([C + (r * math.cos(t), r * math.sin(t), z) for t in np.linspace(0, 2 * math.pi, 72, endpoint=False)], 0.0062, seg=8, per=1), STUD, "body", fuse=False, surface="metal")
    zm = (z0 + z1) / 2
    for i, a in enumerate((-2, 31, 64, 104, 140, 176, -148, -112, -76)):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0])
        p = C + d * (r - 0.004) + (0, 0, zm)
        k.add(f"stud{i}", lathe(p, d, [(0, 0), (0.041, 0), (0.041, 0.007), (0.034, 0.012), (0.031, 0.029), (0.026, 0.033), (0, 0.033)], seg=22), STUD, "body", fuse=False, surface="metal")
        x = np.array([math.cos(q), math.sin(q), 0]); t = math.radians(38 + 47 * i % 90)
        s = (x * math.cos(t) + np.array([0, 0, 1.0]) * math.sin(t))
        k.add(f"slot{i}", outward(blade([p + d * 0.0325 - s * 0.0235, p + d * 0.0325, p + d * 0.0325 + s * 0.0235], [0.006, 0.006, 0.006], d, 0.35)), SLOT, "body", fuse=False, surface="metal")
    # a seam where the band is joined, riveted on both its sides
    q = math.radians(-40); d = np.array([math.sin(q), -math.cos(q), 0]); x = np.array([math.cos(q), math.sin(q), 0])
    k.add("join", outward(tube([C + d * (r + 0.001) + (0, 0, z0 + 0.01), C + d * (r + 0.001) + (0, 0, zm), C + d * (r + 0.001) + (0, 0, z1 - 0.01)], [0.0042] * 3, seg=6, per=2)), SLOT, "body", fuse=False, surface="metal")
    for i, (u, z) in enumerate([(u, z) for u in (-0.021, 0.021) for z in (z0 + 0.03, zm, z1 - 0.03)]):
        p = C + d * math.sqrt(r * r - u * u) + x * u + (0, 0, z)
        k.add(f"rivet{i}", outward(ell(p, (0.0062, 0.0062, 0.0062), sub=2)), STUD, "body", fuse=False, surface="metal")


def seam(k, name, pts, r=0.0038, colour=SEAM):
    k.add(name, outward(tube([on(a, e, 0.0008)[0] for a, e in pts], [r * 0.6] + [r] * (len(pts) - 2) + [r * 0.6], seg=7, per=6)), colour, "body", fuse=False, surface="metal")


def vent(k, az, el, half, shape, slats, up=(0, 0, 1.0), frame=1.24):
    """A louvred opening let into the dome: a pale steel frame, the dark behind it and slats across."""
    p, n = on(az, el)
    o = polygon(shape)
    k.decal(p, n, (half[0] * frame + 0.002, half[1] * frame + 0.002), INK, up=up, eps=0.0016, outline=polygon(np.array(shape) * 1.1), rings=6, segs=96, surface="metal")
    k.decal(p, n, (half[0] * frame, half[1] * frame), FRAME, up=up, eps=0.003, outline=o, rings=6, segs=96, surface="metal")
    k.decal(p, n, half, DARK, up=up, eps=0.0044, outline=o, rings=6, segs=96, surface="metal")
    u = unit(*(np.array(up) - n * (n @ np.array(up)))); x = np.cross(u, n)
    for i, t in enumerate(np.linspace(-1, 1, slats + 2)[1:-1]):
        e = [abs(a[0] + (b[0] - a[0]) * (t - a[1]) / (b[1] - a[1])) for a, b in zip(shape, shape[1:] + shape[:1]) if (a[1] - t) * (b[1] - t) <= 0 and a[1] != b[1]]
        w = min(e) * half[0] * 0.9
        L = [p + u * t * half[1] + x * w * s for s in (-1, 0, 1)]
        L = [C + unit(*(q - C)) * (R + 0.004) for q in L]
        k.add(f"slat{az}{i}", outward(tube(L, [half[1] * 0.62 / (slats + 1)] * 3, seg=8, per=5)), LOUVRE, "body", fuse=False, surface="metal")


TRAP = [(-1, -1), (1, -1), (0.66, 0.92), (-0.66, 0.92)]


def dome(k):
    """The red plates: the brows, the seams between them, the grille of a mouth and the vents."""
    vent(k, 0, 15.8, (0.062, 0.03), TRAP, 3)
    for s in (1, -1):
        vent(k, 70 * s, 15.2, (0.05, 0.022), TRAP, 3)
        vent(k, 45 * s, 14.2, (0.0135, 0.02), [(-1, -1), (1, -1), (0.8, 0.8), (-0.8, 0.8)], 2, frame=1.36)
        vent(k, 128 * s, 15.2, (0.05, 0.022), TRAP, 3)
        # the lozenge of steel over each brow
        p, n = on(16 * s, 53)
        u = on(12 * s, 59)[0] - on(19 * s, 47)[0]
        lz = [(-0.75, -0.65), (0, -1), (0.75, -0.65), (0.75, 0.65), (0, 1), (-0.75, 0.65)]
        k.decal(p, n, (0.0165, 0.036), FRAME, up=u, eps=0.003, outline=polygon(lz), rings=6, segs=72, surface="metal")
        k.decal(p, n, (0.0085, 0.024), DARK, up=u, eps=0.0045, outline=polygon(lz), rings=6, segs=72, surface="metal")
        # the brow: a thick lid folded out of the dome, low at the nose and turned up there
        B = [on(a * s, e, h)[0] for a, e, h in ((53, 36.5, -0.012), (43, 40, 0.004), (31, 36.5, 0.008), (20, 30, 0.009), (11.5, 25.5, 0.006), (7.5, 28.5, 0.002), (8, 36, -0.01))]
        k.add(f"brow{s}", outward(blade(B, [0.008, 0.021, 0.0255, 0.0265, 0.021, 0.0145, 0.005], on(26 * s, 36)[1], 0.75)), RED2, "body", fuse=False, surface="metal")
        seam(k, f"seamcrown{s}", ((2 * s, 84), (24 * s, 70), (34 * s, 58), (42 * s, 45)))
        seam(k, f"seamcheek{s}", ((16 * s, 21), (20 * s, 15), (24 * s, 9)))
        seam(k, f"seamside{s}", ((51 * s, 36), (57 * s, 26), (56 * s, 9)))
    seam(k, "seamback", ((180, 84), (180, 50), (180, 9)))
    for s in (1, -1):
        seam(k, f"seamrear{s}", ((97 * s, 9), (100 * s, 35), (120 * s, 66), (178 * s, 84)))


def hoops(k):
    """Two hoops of wire that cross before and behind it, turned so that both the front and the back camera see the cross."""
    y = math.radians(31.5)
    across, deep = np.array([math.cos(y), math.sin(y), 0]), unit(math.sin(y), -math.cos(y), -0.3)
    sparks = []
    for h, s in enumerate((1, -1)):
        a = math.radians(24)
        L = across * math.cos(a) * s + np.array([0, 0, 1.0]) * math.sin(a)
        A, B = R * 1.225, R * 1.2
        at = lambda t: C + (0, 0, -0.006) + L * A * math.cos(t) + deep * B * math.sin(t)
        k.add(f"hoop{h}", loop([at(t) for t in np.linspace(0, 2 * math.pi, 64, endpoint=False)], 0.0102, seg=10, per=1), WIRE, "body", fuse=False, surface="metal")
        rs = np.random.RandomState(4 + h)
        for i, (t0, t1) in enumerate(((-0.55, 0.42), (0.95, 1.75), (2.7, 3.65), (4.25, 5.1))):
            P = []
            m = 8
            for j, t in enumerate(np.linspace(t0, t1, m)):
                p = at(t); T = unit(*(at(t + 0.01) - p)); o = unit(*(p - C)); b = np.cross(T, o)
                g = (1 if j % 2 else -1) * rs.uniform(0.016, 0.03) * (0 if j in (0, m - 1) else 1)
                P.append(p + (b * 0.75 + o * 0.45) * g + o * 0.008 + T * rs.uniform(-0.006, 0.006))
            for j in range(m - 1):                                             # a jagged line: straight from corner to corner
                w = (0.0045, 0.0068)
                sparks.append(tube([P[j], (P[j] + P[j + 1]) / 2, P[j + 1]], [w[j > 0], 0.0068, w[j < m - 2]], seg=6, per=1))
    V, F, o = [], [], 0
    for a, f in sparks:
        a, f = outward((a, f))
        V.append(a); F += [[i + o for i in q] for q in f]; o += len(a)
    k.add("current", (np.vstack(V), F), SPARK, "body", fuse=False, glow=SPARK)


# ---- the eyes: lamps in steel sockets, cut by the brow --------------------------------------------------------------
EAZ, EEL, HALF = 28, 25, (0.056, 0.047)
LID = [(-1.0, -0.12), (-0.4, 0.14), (0.25, 0.46), (0.9, 0.8), (1.0, 0.1), (0.76, -0.62), (0.2, -0.98), (-0.42, -0.86), (-0.86, -0.52)]


def lamp(u, w):
    r = np.hypot((u - 0.02) / 0.98, (w + 0.12) / 0.9)
    c = np.tile(srgb("#E4F06C"), (len(u), 1))
    c[r < 0.72] = srgb("#F4FA9E")
    c[r < 0.44] = srgb("#FFFFEA")
    return c


def dynamorb(src, out):
    k = Kit(src, coat="shell")
    v.ball(k, C, R, RED, WHITE, LINE)
    band(k)
    dome(k)
    hoops(k)
    places = [on(EAZ * s, EEL) for s in (1, -1)]
    for s, (p, n) in zip((1, -1), places):                                   # the socket, that stays whatever the eye does
        o = polygon([(s * a, b) for a, b in LID][::s])
        k.decal(p, n, (HALF[0] * 1.36, HALF[1] * 1.4), INK, eps=0.002, outline=o, rings=8, segs=72)
        k.decal(p, n, (HALF[0] * 1.25, HALF[1] * 1.28), FRAME, eps=0.0034, outline=o, rings=8, segs=72, surface="metal")
    k.build(voxel=0.0078, smooth=3)
    E = [(steady(k, p, n, reach=0.003), n) for p, n in places]
    k.eye_states(lambda state: lay_eyes(k, state, E, HALF, LID, lamp, "#8F8A86", INK, rimwide=1.08, lift=0.002, shut=1.0, cut=True))
    k.export(out)


if __name__ == "__main__":
    dynamorb(*args())
