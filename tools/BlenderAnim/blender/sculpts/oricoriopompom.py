# Oricorio's Pom-Pom Style, and the shared build of its other two styles (oricoriopau.py, oricoriosensu.py call
# style() here through sibling), grown from oricorio.py on each form's own export (sculptkit.py):
#   blender --background --factory-startup --python sculpts/oricoriopompom.py -- <the export's Oricorio-Pom-Pom.glb> <out.glb>
#
# A style is the Baile Style's bird with changes: its body, neck, head, bill's shape, eyes' place and its long thin
# legs are oricorio.py's own (its frame, body, bill shape and legs used through sibling, untouched); what a style
# changes is its colours, its wings, its tail, what it wears on its head and round its waist, and its look.
# From the pictures:
#   Pom-Pom: pale lemon yellow; wings that end in two great pom-poms of yellow over yellow-green (the design's
#     largest masses, each wider than the body); a short white ruff round the hips; a yellow V on the chest; a tuft of
#     yellow-green fluff on each side of the head behind the eye and a small one on the crown; a wide-open round dark
#     eye; a pink bill; a yellow-green pom-pom round one ankle. No tail shows.
#   Pa'u: pink; a great skirt of cream grass from the waist nearly to the feet under a ruff of paler pink scallops; a
#     crown of cream petals standing behind a band of pale pink fluff over the brow; sleepy dark eyes under a drooping
#     pink lid; wings that end in fans of cream feathers with pink roots, held before the chest.
#   Sensu: lilac; a crown of thin lilac feathers fanned round the top of the head, each ending in a mint paddle, over a
#     pale lilac bun; eyes nearly shut under a heavy lid; a longer hooked pink bill; wings that end in folding fans
#     (lilac at the root, a pale lilac scalloped band, a mint rim); a long tail ending in the same fan.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import (Kit, ell, tube, slab, leaf, outward, axes, srgb, inside, unit, eye_look, args, sibling,
                       on_ell, spread, lathe)

o = sibling("oricorio")

INK, GLINT = srgb("#16141C"), np.array([1.0, 1.0, 1.0])
LEGC, CLAW = "#F2A6B0", "#C47A86"

STYLES = {
    "Pom-Pom": dict(main="#F6EEA6", bill="#F09CAE", pom="#EAE23A", pomlow="#B4CC34", ruff="#F6F4E8",
                    vmark="#E6D022", tuft="#D4DC46", iris="#1E1C22"),
    "Pau": dict(main="#EE7896", bill="#E8707E", ruff="#F6B6C6", grass="#F2EAD4", grass2="#E6D9BC",
                petal="#F4ECDC", band="#F8BCCC", feather="#F4EEE2", featherroot="#F4A8BC", iris="#2A2228"),
    "Sensu": dict(main="#9E9AE2", bill="#F0A2B2", pale="#E6D2F2", mint="#A6E8E0", bun="#E2CCF0",
                  dark="#5E5A9E", iris="#2A2632"),
}


# --- shared ---------------------------------------------------------------------------------------------------------
def body_at(F, d, lift=0.0):
    c, r, rot = F.BODY
    return on_ell(c, r, d, lift)


def head_at(F, d, lift=0.0):
    return on_ell(F.H, F.HR, d, lift)


def bill(k, F, colour, longer=1.0):
    c, r, tilt = F.BILL
    c = np.array(c, float) + np.array([0, -(longer - 1) * r[1] * 0.9, -(longer - 1) * 0.004])
    r = (r[0], r[1] * longer, r[2])
    k.add("bill", ell(c, r, rot=(tilt + 6 * (longer - 1) * 10, 0, 0), deform=o.g.hooked), colour, "head", fuse=False,
          surface="shell")


def wing_arm(k, F, tip, colour, r0=0.016, r1=0.012):
    root = F.WING["root"]
    mid = (root + tip) / 2 + np.array([0.008, 0, 0.006])
    k.add("arm", tube([root, mid, tip], [r0, (r0 + r1) / 2, r1]), colour, "wing{s}", mirror=True)


def eyes(k, F, open_look, lid, size=None):
    LID = srgb(lid)
    E = o.on_head(F, F.EYEDIR)
    m = np.array([-1, 1, 1.0])
    half = size or F.EYE
    def lay(state):
        look = eye_look(state, open_look, LID, INK, line=0.17)
        kw = dict(eps=0.003, rings=20, segs=56)
        k.decal(E, F.EYEDIR, half, look, **kw)
        k.decal(E * m, F.EYEDIR * m, half, lambda u, v: look(-u, v), **kw)
    return lay


def lidded(iris, lid, edge0, slope):
    """A dark eye under a lid of the body's colour whose edge is v = edge0 + slope * u (u outward)."""
    IR, LD = srgb(iris), srgb(lid)
    def look(u, v):
        r = np.hypot(u, v)
        c = np.tile(IR, (len(u), 1))
        c[np.hypot(u + 0.3, v + 0.1) < 0.16] = GLINT
        c[r > 0.84] = INK
        edge = edge0 + slope * u
        c[v > edge] = LD
        c[np.abs(v - edge) < 0.15] = INK
        return c
    return look


def fan(k, F, end, d, face, bone, name, rings, spread_deg=110, mirror=True):
    """
    A folding fan as stacked flat sectors from end, opening along d, its flat face turned toward face (on +X; the
    mirrored twin faces the mirrored way): rings is [(radius, colour, thickness, scallop)], largest first and
    thinnest, so each smaller one shows on both faces.
    """
    d = unit(*d); side = np.cross(unit(*face), d); side /= np.linalg.norm(side)
    a0, a1 = math.radians(-spread_deg / 2), math.radians(spread_deg / 2)
    for i, (R, col, th, scal) in enumerate(rings):
        n = 24
        out_ = [(0.0, 0.0)]
        for j in range(n + 1):
            a = a0 + (a1 - a0) * j / n
            rr = R * (1 + scal * abs(math.sin(math.pi * 5 * j / n)))
            out_.append((rr * math.cos(a), rr * math.sin(a)))
        k.add(f"{name}{i}", slab(out_, end, d, side, th), col, bone, fuse=False, mirror=mirror)


# --- Pom-Pom ------------------------------------------------------------------------------------------------------
def pompom_parts(k, F, C):
    # the cheek tufts behind the eyes and a small tuft on the crown, fused fluff
    for d, rr in (((0.78, 0.42, 0.34), 0.019), ((0.6, 0.6, 0.56), 0.016), ((0.86, 0.48, 0.04), 0.015)):
        p, n = head_at(F, d)
        k.add("tuft", ell(p + n * 0.004, (rr, rr, rr)), C["tuft"], "head", mirror=True)
    p, n = head_at(F, (0, 0.2, 1))
    k.add("crown", ell(p + n * 0.004, (0.014, 0.012, 0.014)), C["tuft"], "head")
    for x in (-0.012, 0.012):
        k.add("crownleaf", outward(leaf(p + (x, 0, -0.004), unit(x * 14, 0.25, 1), 0.03, 0.009, 0.009)),
              C["tuft"], "head", fuse=False)
    # the white ruff round the hips: a ring of fused puffs
    c, r, rot = F.BODY
    for i in range(12):
        a = 2 * math.pi * i / 12
        q = np.array([c[0] + 0.044 * math.sin(a), c[1] - 0.05 * math.cos(a), 0.102 + 0.004 * (i % 2)])
        k.add("ruff", ell(q, (0.019, 0.019, 0.016)), C["ruff"], "body")
    # the pom-poms on the wings' ends, held forward and down before the body
    P = np.array([0.088, -0.055, 0.128])
    wing_arm(k, F, P - np.array([0.03, -0.012, -0.012]), C["main"])
    R = 0.036
    k.add("pom", ell(P, (R, R, R)), C["pom"], "wing{s}", mirror=True)
    for j, dd in enumerate(spread(20, 0.4)):
        q = P + dd * R * 0.95
        rr = 0.021 + 0.004 * ((j * 7) % 3) / 2
        k.add("pom", ell(q, (rr, rr, rr)), C["pom"], "wing{s}", mirror=True)
    k.paint(lambda X: inside(X[:, 2] - (P[2] - 0.012 + 0.006 * np.sin(np.arctan2(X[:, 1] - P[1], np.abs(X[:, 0]) - P[0]) * 4)),
                             0.003), C["pomlow"], on=["pom"])
    # the pom-pom round the right ankle
    A = np.array([F.LEGX * 1.04, F.LEGY - 0.006, 0.035])
    for j, dd in enumerate(spread(12, 0.2)):
        q = A + dd * np.array([0.012, 0.012, 0.009])
        k.add("anklepom", ell(q, (0.0115, 0.0115, 0.0105)), C["pom"] if dd[2] > -0.2 else C["pomlow"], "legR",
              fuse=False)
    # the yellow V on the chest
    c0, n0 = body_at(F, (0, -1, 0.35))
    V = srgb(C["vmark"]); M = srgb(C["main"])
    def vlook(u, v):
        col = np.tile(M, (len(u), 1))
        arm = np.abs(v - (np.abs(u) * 1.1 - 0.55))
        col[(arm < 0.3) & (np.abs(u) < 0.86)] = V
        return col
    k.decal(c0, n0, (0.032, 0.026), vlook, eps=0.0025, rings=14, segs=48)


def pompom_eye(C):
    IR = srgb(C["iris"]); M = srgb(C["main"]); T = srgb(C["tuft"])
    def look(u, v):
        r = np.hypot(u, v)
        c = np.tile(IR, (len(u), 1))
        c[np.hypot(u + 0.28, v - 0.3) < 0.22] = GLINT
        c[r > 0.9] = M
        return c
    return look


# --- Pa'u ---------------------------------------------------------------------------------------------------------
def feather(k, base, d, face, length, width, colour, root, bone, name, mirror=True):
    """A broad rounded feather as a flat plate from base along d, its face toward face; its root a thicker plate of
    another colour, so the root shows on both faces."""
    d = unit(*d); side = np.cross(unit(*face), d); side /= np.linalg.norm(side)
    L, W = length, width
    half = [(0.0, W * 0.35), (L * 0.3, W * 0.85), (L * 0.65, W), (L * 0.88, W * 0.75), (L, W * 0.2)]
    outl = half + [(x, -h) for x, h in half[::-1]]
    k.add(name, slab(outl, base, d, side, 0.007), colour, bone, fuse=False, mirror=mirror)
    if root:
        cut = L * 0.38
        inner = [(0.0, W * 0.38), (cut * 0.8, W * 0.8), (cut, W * 0.82)]
        inner = inner + [(x, -h) for x, h in inner[::-1]]
        k.add(name + "root", slab(inner, base, d, side, 0.011), root, bone, fuse=False, mirror=mirror)


def spray(k, tip, d, face, n, spread_deg, length, width, colour, root, bone, name):
    """n feathers fanned from tip about d in the plane square to face."""
    d = unit(*d); f = unit(*face); s = np.cross(f, d); s /= np.linalg.norm(s)
    for j in range(n):
        a = math.radians(-spread_deg / 2 + spread_deg * j / max(n - 1, 1))
        dj = d * math.cos(a) + s * math.sin(a)
        feather(k, tip, dj, face, length * (1 - 0.1 * abs(a) / math.radians(spread_deg / 2 + 1)), width, colour, root,
                bone, f"{name}{j}_")


def pau_parts(k, F, C):
    c, r, rot = F.BODY
    # the skirt of grass, the design's largest mass: a bell from the waist nearly to the feet, its surface thick
    # blades of two creams, their points the hem
    k.add("skirt", lathe((0, c[1], 0), (0, 0, 1),
                         [(0, 0.118), (0.046, 0.118), (0.068, 0.098), (0.09, 0.064), (0.104, 0.036), (0.098, 0.03),
                          (0.064, 0.056), (0.034, 0.084), (0, 0.09)], seg=48), C["grass2"], "body", fuse=False)
    for i in range(28):
        a = 2 * math.pi * (i + 0.5) / 28
        dirx = np.array([math.sin(a), -math.cos(a), 0.0])
        base = np.array([0, c[1], 0.116]) + dirx * 0.05
        tipp = np.array([0, c[1], 0.018 + 0.006 * (i % 2)]) + dirx * (0.118 - 0.006 * (i % 3))
        dd = tipp - base
        k.add(f"grass{i:02d}", outward(leaf(base, dd, np.linalg.norm(dd), 0.022, 0.008)),
              C["grass"] if i % 2 == 0 else C["grass2"], "body", fuse=False)
    # the ruff of pale pink scallops round the waist, over the skirt's roots
    for i in range(14):
        a = 2 * math.pi * i / 14
        q = np.array([c[0] + 0.047 * math.sin(a), c[1] - 0.054 * math.cos(a), 0.119])
        k.add("ruff", ell(q, (0.017, 0.017, 0.012)), C["ruff"], "body")
    # the crown: a band of pale pink fluff over the brow and round the head, a fan of broad cream petals behind it
    for i in range(11):
        a = math.radians(-150 + 300 * i / 10)
        p, n = head_at(F, (math.sin(a), -math.cos(a), 0.62))
        k.add("band", ell(p, (0.014, 0.014, 0.012)), C["band"], "head")
    for i in range(11):
        a = math.radians(-78 + 156 * i / 10)
        base = F.H + np.array([0.026 * math.sin(a), 0.012, 0.03])
        dd = unit(math.sin(a) * 1.1, 0.3, math.cos(a))
        feather(k, base, dd, (0.0, -1.0, 0.35), 0.058 - 0.012 * abs(math.sin(a)), 0.013, C["petal"], None, "head",
                f"petal{i:02d}", mirror=False)
    # the wings: pink arms held before the chest, each ending in a spray of four cream feathers with pink roots,
    # their faces to the front camera
    tip = np.array([0.05, -0.066, 0.142])
    wing_arm(k, F, tip, C["main"], 0.018, 0.014)
    spray(k, tip, (0.8, -0.3, -0.25), (0.35, -0.9, 0.2), 4, 70, 0.056, 0.011, C["feather"], C["featherroot"],
          "wing{s}", "feather")


# --- Sensu --------------------------------------------------------------------------------------------------------
SENSU_DROP = 0.03           # the body, neck, head and wings set this much lower than the base's: short legs under it


def sensu_frame(F):
    """The base's frame gathered low, as the pictures carry the Sensu Style: everything above the legs lowered, the
    body a little deeper, so the legs that show are about a fifth of the height."""
    dz = np.array([0, 0, -SENSU_DROP])
    c, r, rot = F.BODY
    F.BODY = (tuple(np.array(c) + dz), (0.047, 0.055, 0.054), rot)
    pts, radii = F.NECK
    F.NECK = ([tuple(np.array(p) + dz) for p in pts], radii)
    F.H = F.H + dz
    c, r, tilt = F.BILL
    F.BILL = (tuple(np.array(c) + dz), r, tilt)
    F.WING = dict(F.WING, root=F.WING["root"] + dz)
    return F


def sensu_parts(k, F, C):
    dz = np.array([0, 0, -SENSU_DROP])
    # the bun at the back of the crown, and five long thin feathers fanned wide round it, each a mint paddle
    p, n = head_at(F, (0, 0.45, 0.9))
    k.add("bun", ell(p + n * 0.006, (0.021, 0.019, 0.019)), C["bun"], "head")
    for i in range(5):
        a = math.radians(-84 + 168 * i / 4)
        d = unit(math.sin(a) * 1.15, 0.28, math.cos(a) + 0.12)
        base = F.H + np.array([0, 0.012, 0.03]) + d * 0.01
        ln = 0.094 - 0.012 * abs(math.sin(a))
        side = np.cross((0.0, -0.95, 0.3), d); side /= np.linalg.norm(side)
        stem = [(0.0, 0.0048), (ln * 0.74, 0.0048), (ln * 0.74, -0.0048), (0.0, -0.0048)]
        k.add(f"plume{i}", slab(stem, base, d, side, 0.009), C["main"], "head", fuse=False)
        pad = [(ln * 0.68, 0.006), (ln * 0.8, 0.013), (ln, 0.013), (ln * 1.04, 0.0), (ln, -0.013),
               (ln * 0.8, -0.013), (ln * 0.68, -0.006)]
        k.add(f"plumetip{i}", slab(pad, base, d, side, 0.0105), C["mint"], "head", fuse=False)
    # the wings, the design's signature: short lilac arms beside the body, each ending in a wide folding fan held up
    # beside it (about as wide as the body is tall), its face to the front camera; mint rim and pale band bold
    tip = np.array([0.062, -0.03, 0.13]) + dz
    wing_arm(k, F, tip, C["main"], 0.019, 0.016)
    fan(k, F, tip, (0.78, -0.1, 0.62), (0.45, -0.88, 0.15), "wing{s}", "fan",
        [(0.1, C["mint"], 0.006, 0.0), (0.08, C["pale"], 0.009, 0.07), (0.05, C["main"], 0.012, 0.0)],
        spread_deg=124)
    # the long tail out behind, swept toward +X, ending in a third fan as large, its face to the back camera
    root = np.array([0.0, 0.05, 0.13]) + dz
    end = root + np.array([0.05, 0.07, 0.02])
    k.add("tail", tube([root, (root + end) / 2 + (0, 0, 0.008), end], [0.02, 0.016, 0.012]), C["main"], "body")
    fan(k, F, end, (0.45, 0.45, 0.77), (-0.45, 0.85, 0.25), "body", "tailfan",
        [(0.094, C["mint"], 0.006, 0.0), (0.074, C["pale"], 0.009, 0.07), (0.046, C["main"], 0.012, 0.0)],
        spread_deg=110, mirror=False)
    # the belly's hem of pale lilac over mint, as the pictures layer it under the body
    low = F.BODY[0][2] - F.BODY[1][2]
    k.paint(lambda X: inside(X[:, 2] - (low + 0.026), 0.003), C["pale"], on=["body"])
    k.paint(lambda X: inside(X[:, 2] - (low + 0.012), 0.003), C["mint"], on=["body"])




PARTS = {"Pom-Pom": pompom_parts, "Pau": pau_parts, "Sensu": sensu_parts}


def style(src, out_path, name):
    C = STYLES[name]
    F = o.frame()
    if name == "Sensu":
        F = sensu_frame(F)
    k = Kit(src, coat="fur")
    o.body(k, F, C["main"])
    bill(k, F, C["bill"], longer=1.35 if name == "Sensu" else 1.0)
    PARTS[name](k, F, C)
    o.legs(k, F, foot=LEGC, claw=CLAW)
    k.build(voxel=F.VOXEL, band=0.004, wband=0.03)
    if name == "Pom-Pom":
        k.eye_states(eyes(k, F, pompom_eye(C), C["main"], size=(0.018, 0.018)))
    elif name == "Pau":
        k.eye_states(eyes(k, F, lidded(C["iris"], C["main"], 0.3, -0.18), C["main"]))
    else:
        k.eye_states(eyes(k, F, lidded(C["iris"], C["main"], 0.02, -0.12), C["main"]))
    k.export(out_path)


if __name__ == "__main__":
    style(*args(), "Pom-Pom")
