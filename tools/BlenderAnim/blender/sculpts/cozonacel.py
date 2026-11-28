# Cozonacel sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cozonacel.py -- <the export's Cozonacel.glb> <out.glb>
#
# The design, from its picture (docs/art/reference/gemini/carpathia/10204-Cozonacel.jpg) and brief (CP-dex-4-folk-and-
# legends.md, "204. Cozonacel: a sweet bread"): a plump end of a loaf of cozonac, a rounded box whose golden-brown
# crust domes over the top and swells a little at its shoulders, a wavy darker seam along each side where the crust
# split in the oven, darker toward the foot, sugar dusted over the top. Its cut front is pale cream crumb in a thin rim
# of crust, a broad swirl of dark cocoa and walnut winding in from the rim one and a half turns round its face: two
# shiny dark eyes, a small open smile, pink cheeks. Two little rounded arms of crust at its sides held down against it,
# two stubby feet. The crumbs on the ground in the picture are scenery and are left out.
#
# Skeleton: root, body (0, 0, 0.22), arms (-+0.15, -0.02, 0.22), legs (-+0.08, 0, 0.08). The loaf on body, an arm on
# each arm, a foot on each leg. Height 0.39, as the export.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, eye_look, boxy, polygon, args

CRUST, CRUST_DK, CRUST_LT, ARM = "#C4823C", "#9C5E28", "#DA9C50", "#D8A050"
CRUMB, COCOA, COCOA_DK, SUGAR = "#F6E8C2", "#7A4A2C", "#4A2A1A", "#F6F0E4"
EYE, EYE_INK, WHITE = "#2A1810", "#1E120C", "#FFFFFF"
MOUTH, TONGUE, CHEEK = "#6A2418", "#E8848A", "#F2A2A0"

LOAF_C, LOAF_H = np.array([0.0, 0.0, 0.2]), np.array([0.15, 0.112, 0.16])
DOME_C, DOME_R = np.array([0.0, 0.004, 0.31]), np.array([0.158, 0.116, 0.075])
FRONT_Y = LOAF_C[1] - LOAF_H[1]
SWIRL_C = np.array([-0.004, 0.198])
EYE_X, EYE_Z, EYE_HALF = 0.033, 0.205, (0.0135, 0.016)
VOXEL = 0.0036
SWIRL_A, SWIRL_B, SWIRL_T0, SWIRL_TURNS, SWIRL_W = 0.07, 0.0068, -1.05, 1.5, 0.0118


def swirl(P):
    """How far a point of the cut front lies inside the cocoa band (below nought inside), and how far from its middle
    line as a share of the band's half width."""
    x, z = P[:, 0] - SWIRL_C[0], P[:, 2] - SWIRL_C[1]
    rho, phi = np.hypot(x, z), np.arctan2(z, x)
    best = np.full(len(P), 9.0)
    share = np.full(len(P), 9.0)
    t1 = SWIRL_T0 + SWIRL_TURNS * 2 * math.pi
    for kk in range(-1, 4):
        th = phi + 2 * math.pi * kk
        ok = (th >= SWIRL_T0) & (th <= t1)
        r = SWIRL_A + SWIRL_B * (th - SWIRL_T0)
        w = SWIRL_W * np.clip(0.45 + (th - SWIRL_T0) / 1.4, 0, 1)
        d = np.where(ok, np.abs(rho - r) - w, 9.0)
        better = d < best
        best = np.where(better, d, best)
        share = np.where(better, np.abs(rho - r) / np.maximum(w, 1e-4), share)
    # the inner end rounded off
    tip = np.array([SWIRL_A * math.cos(SWIRL_T0), SWIRL_A * math.sin(SWIRL_T0)])
    dt = np.hypot(x - tip[0], z - tip[1]) - SWIRL_W * 0.6
    return np.minimum(best, dt), share


def cut_front(P):
    return inside(P[:, 1] - (FRONT_Y + 0.0055), 0.0015)


def shiny_eye(u, v):
    c = np.tile(srgb(EYE), (len(u), 1))
    c[((u - 0.28) / 0.32) ** 2 + ((v - 0.34) / 0.3) ** 2 < 1] = srgb(WHITE)
    c[((u + 0.22) / 0.14) ** 2 + ((v + 0.38) / 0.13) ** 2 < 1] = srgb(WHITE)
    return c


def cozonacel(src, dest):
    k = Kit(src, coat="shell")
    rs = np.random.RandomState(204)

    # The loaf, its domed top crust, stubby feet and little arms held down at its sides
    k.add("loaf", ell(LOAF_C, LOAF_H, deform=boxy(5)), CRUST, "body")
    k.add("dome", ell(DOME_C, DOME_R, deform=boxy(3)), CRUST, "body")
    for s in (1, -1):
        nm = "R" if s > 0 else "L"
        k.add("foot" + nm, ell((s * 0.078, -0.012, 0.04), (0.044, 0.048, 0.042)), CRUST, "leg" + nm)
        k.add("arm" + nm, tube([(s * 0.14, -0.015, 0.215), (s * 0.165, -0.025, 0.18), (s * 0.168, -0.035, 0.145)],
                               [0.032, 0.03, 0.026]), ARM, "arm" + nm)

    # The crust: darker toward its foot, glazed lighter on its shoulders, a wavy seam along each side
    k.paint(lambda P: smoothstep(0.11, 0.05, P[:, 2]), CRUST_DK, on=["loaf", "dome", "foot"])
    k.paint(lambda P: smoothstep(0.25, 0.33, P[:, 2]) * 0.8, CRUST_LT, on=["loaf", "dome"])
    k.paint(lambda P: inside(np.abs(P[:, 2] - (0.272 + 0.008 * np.sin(P[:, 1] * 55))) - 0.0045, 0.002)
            * (np.abs(P[:, 0]) > 0.125) * (P[:, 1] > FRONT_Y + 0.02), CRUST_DK, on=["loaf", "dome"])
    # The loaf's back, its other end: crust baked darker in patches, a glaze across it, the seam carried round
    for c, r in (((0.06, 0.12, 0.14), 0.04), ((-0.07, 0.12, 0.22), 0.035), ((0.02, 0.12, 0.08), 0.03)):
        c = np.array(c, float)
        k.paint(lambda P, c=c, r=r: inside(np.linalg.norm((P - c) * [1, 0.5, 1.3], axis=1) - r, 0.015) * 0.7,
                CRUST_DK, on=["loaf"])
    k.paint(lambda P: inside(np.abs(P[:, 2] - (0.272 + 0.008 * np.sin(P[:, 0] * 55))) - 0.0045, 0.002)
            * (P[:, 1] > 0.1), CRUST_DK, on=["loaf", "dome"])
    # Sugar dusted over the top: a pale wash and grains
    k.paint(lambda P: smoothstep(0.35, 0.38, P[:, 2]) * 0.55 * (P[:, 1] > FRONT_Y + 0.02), SUGAR, on=["dome"])
    for i in range(36):
        c = np.array([rs.uniform(-0.13, 0.13), rs.uniform(-0.09, 0.1), 0.0])
        k.paint(lambda P, c=c: inside(np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]) - 0.006, 0.0018)
                * (P[:, 2] > 0.345), SUGAR, on=["dome"])

    # The cut front: crumb in a thin rim of crust, the cocoa swirl winding in round the face
    k.paint(lambda P: cut_front(P).astype(float), CRUMB, on=["loaf", "dome"])
    k.paint(lambda P: inside(swirl(P)[0], 0.0016) * cut_front(P), COCOA_DK, on=["loaf", "dome"])
    k.paint(lambda P: inside(swirl(P)[1] - 0.55, 0.12) * inside(swirl(P)[0], 0.0016) * cut_front(P), COCOA,
            on=["loaf", "dome"])
    # walnut bits along the band
    for i in range(14):
        th = SWIRL_T0 + 0.6 + i * 0.62
        r = SWIRL_A + SWIRL_B * (th - SWIRL_T0) + rs.uniform(-0.004, 0.004)
        c = np.array([SWIRL_C[0] + r * math.cos(th), SWIRL_C[1] + r * math.sin(th)])
        k.paint(lambda P, c=c: inside(np.hypot(P[:, 0] - c[0], P[:, 2] - c[1]) - 0.0045, 0.0015) * cut_front(P),
                COCOA_DK, on=["loaf", "dome"])

    # The mouth and cheeks, in every state
    def mouth(u, v):
        c = np.tile(srgb(MOUTH), (len(u), 1))
        c[(u / 0.6) ** 2 + ((v + 0.75) / 0.55) ** 2 < 1] = srgb(TONGUE)
        return c
    k.decal((0.0, FRONT_Y, 0.181), (0, -1, 0), (0.0115, 0.0085), mouth, eps=0.0018, rings=10, segs=40,
            outline=polygon([(-1, 0.55), (-0.8, -0.2), (-0.45, -0.75), (0, -0.95), (0.45, -0.75), (0.8, -0.2), (1, 0.55),
                             (0.5, 0.7), (-0.5, 0.7)]))
    for s in (1, -1):
        k.decal((s * 0.047, FRONT_Y, 0.185), (0, -1, 0), (0.011, 0.007), CHEEK, eps=0.0016, rings=8, segs=36)

    k.build(voxel=VOXEL, smooth=4, band=0.005, wband=0.05)
    board(k.ob)

    def eyes(state):
        for s in (1, -1):
            f = eye_look(state, shiny_eye, srgb(CRUMB), srgb(EYE_INK), line=0.18)
            lk = f if s > 0 else (lambda g: (lambda u, v: g(-u, v)))(f)
            k.decal((s * EYE_X + 0.001, FRONT_Y, EYE_Z), (0, -1, 0), EYE_HALF, lk, eps=0.0024, rings=20, segs=56)
    k.eye_states(eyes)
    k.export(dest)


def board(ob):
    V = np.array([v.co[:] for v in ob.data.vertices])
    h, w, l = V[:, 2].max(), np.ptp(V[:, 0]), np.ptp(V[:, 1])
    a = math.radians(31.5)
    proj = V[:, 0] * math.cos(a) + V[:, 1] * math.sin(a)
    sq = 1.3 * max(h, 0.85 * max(w, l))
    print("KIT: board: corners %.3f (0.853 w + 0.522 l), shows %.3f, in a square of %.3f (%.2f, %.2f of it)"
          % (0.853 * w + 0.522 * l, np.ptp(proj), sq, (0.853 * w + 0.522 * l) / sq, np.ptp(proj) / sq))


if __name__ == "__main__":
    cozonacel(*args())
