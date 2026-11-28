# Licurici sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/licurici.py -- <the export's Licurici.glb> <out.glb>
#
# Carpathia No. 10167, a little firefly (brief CP-dex-3b, "167. Licurici"). From its picture: a round dark-brown head
# with two big glossy brown eyes and two small mandibles; behind and over it a broad rounded shield (the pronotum),
# dark brown with a thick orange rim round its front edge that frames the face; two feathery dark-brown antennae rising
# from the head's top through the shield; a slim dark-brown thorax and segmented abdomen behind, slanting down to a
# soft yellow-green bulb of three swollen segments that glows; two pairs of pale, see-through grey wings raised up and
# back; six thin dark legs hanging under the body. It hovers, as the game's export does (lowest 0.076).
# The game has no sculptor for it: the generated insect's skeleton (a bee's): body (0, 0, 0.388), head (0, -0.1, 0.428),
# antennae on ear{s} (+-0.028, -0.264, 0.542), forewings on wing{s} (+-0.07, -0.02, 0.468), hindwings on wing{s}.001
# (+-0.07, 0.05, 0.468), front legs on leg{s}, hind legs on hind{s}, the middle pair on body.
# Licuron is built by this script's firefly() with a frame of its own (sibling("licurici")).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, slab, hull, srgb, inside, smoothstep, unit, eye_look, args, outward

E = 0.003
PIVOT = np.array([0.0, 0.0, 0.42])           # the frame is drawn small and grown about this point


def on_ell(c, r, d):
    c, r, d = np.array(c, float), np.array(r, float), unit(*d)
    p = c + d / math.sqrt(((d / r) ** 2).sum())
    n = (p - c) / r ** 2
    return p, n / np.linalg.norm(n)


def join(*shapes):
    """Several shapes as one piece (one primitive, one material for a glow)."""
    V, F, off = [], [], 0
    for v, f in shapes:
        V.append(v); F.extend([[i + off for i in q] for q in f]); off += len(v)
    return np.vstack(V), F


# --- Licurici's frame (before growing by SCALE about PIVOT) ------------------------------------------------------------
LICURICI = dict(
    scale=1.28,
    drop=0.085,
    coat="shell",
    head=((0.0, -0.2, 0.46), (0.083, 0.078, 0.078)),
    shield=((0.0, -0.135, 0.5), (0.138, 0.1, 0.11)),
    thorax=((0.0, -0.04, 0.44), (0.072, 0.09, 0.068)),
    abdomen=[((0.0, 0.05, 0.415), (0.068, 0.07, 0.062)), ((0.0, 0.11, 0.395), (0.064, 0.06, 0.058))],
    colours=dict(head="#4C3B31", body="#463529", seg="#2E221B", shield="#3F2F26", rim="#F27A1C", mand="#5E4A3E",
                 leg="#3D2E25", wing="#DADADF", antenna="#43342B", lantern="#D8F28C", lglow="#CBEA72"),
    eye=dict(fill="#3E271C", pupil="#160E0A", glint="#FFFFFF", lid="#4C3B31", ink="#D8B892",
             half=(0.034, 0.036), at=(0.5, -1, 0.06)),
    wings=dict(fore=(0.3, 0.085), hind=(0.24, 0.07), lift=(30, 20), sweep=(56, 70)),
    antenna=dict(length=0.15, width=0.028),
)


def lantern_licurici(k, F, X, R):
    """Three swollen yellow-green segments, slanting down behind, one glowing piece."""
    C = F["colours"]
    parts = []
    for i, (y, z, r) in enumerate(((0.17, 0.38, 0.084), (0.23, 0.36, 0.092), (0.29, 0.342, 0.08), (0.335, 0.326, 0.056))):
        parts.append(ell(X((0, y, z)), R((r, 0.046 if i < 3 else 0.042, r * 0.92)), rot=(-14, 0, 0), sub=4))
    k.add("lantern", outward(join(*parts)), C["lantern"], "body", fuse=False, glow=C["lglow"], surface="skin")


def wing_outline(L, W, n=24):
    t = np.linspace(0, 1, n)
    w = W * np.sqrt(np.clip(1 - ((t - 0.5) / 0.5) ** 2, 0, 1)) * (0.6 + 0.4 * t)
    a = 0.004 + t * L
    return np.vstack([np.stack([a, np.maximum(w, 0.003)], 1), np.stack([a, -np.maximum(w, 0.003)], 1)[::-1]])


def wing_axes(sweep, lift, twist):
    sw, li = math.radians(sweep), math.radians(lift)
    ex = np.array([math.cos(li) * math.cos(sw), math.cos(li) * math.sin(sw), math.sin(li)])
    ez = np.array([0.0, 1.0, math.tan(math.radians(twist))])
    ez = ez - ex * np.dot(ez, ex)
    return ex, ez / np.linalg.norm(ez)


def feather(base, d, length, width, teeth=6):
    """A feathery antenna: a flat plate with a toothed edge either side of its shaft, its face to the front."""
    d = unit(*d)
    side = np.array([1.0, 0, 0]) - d * d[0]
    side /= np.linalg.norm(side)
    out = []
    n = teeth * 2
    for i in range(n + 1):
        t = i / n
        w = width * math.sin(math.pi * min(1, t * 1.15)) * (1.0 if i % 2 == 0 else 0.45) + 0.006
        out.append((t * length, w))
    pts = out + [(t, -w) for t, w in out[::-1]]
    return slab(pts, base, d, side, 0.011)


def firefly(src, out, F, lantern=lantern_licurici, shield_paint=None, extras=None):
    C = F["colours"]
    SC = F["scale"]
    X = lambda p: PIVOT + SC * (np.array(p, float) - PIVOT) - np.array([0, 0, F.get("drop", 0.0)])
    R = lambda r: SC * np.array(r, float)
    k = Kit(src, coat=F["coat"])
    hc, hr = X(F["head"][0]), R(F["head"][1])
    sc, sr = X(F["shield"][0]), R(F["shield"][1])
    # ---- the head, the shield over it, the thorax and the abdomen's segments
    k.add("head", ell(hc, hr, sub=5), C["head"], "head")
    k.add("shield", ell(sc, sr, rot=(-12, 0, 0), sub=5), C["shield"], "head")
    k.add("thorax", ell(X(F["thorax"][0]), R(F["thorax"][1])), C["body"], "body")
    for i, (c, r) in enumerate(F["abdomen"]):
        k.add(f"abd{i}", ell(X(c), R(r), rot=(-10, 0, 0)), C["body"], "body")
    # mandibles: two little hooks under the face
    for s in (1, -1):
        p = hc + np.array([0.028 * s * SC, -hr[1] * 0.82, -hr[2] * 0.72])
        k.add(f"mand{'R' if s > 0 else 'L'}", tube([p, p + np.array([0.004 * s, -0.01, -0.012]) * SC,
                                                     p + np.array([-0.006 * s, -0.012, -0.02]) * SC],
                                                    [0.012 * SC, 0.011 * SC, 0.0095 * SC]), C["mand"], "head")
    # the shield's orange rim: its front edge round the face
    def rim(P):
        q = (P - sc) / sr
        return inside(q[:, 1] + 0.16, 0.03) * inside(-0.62 - q[:, 1], 0.03) * (q[:, 2] > -0.6)
    if shield_paint:
        shield_paint(k, F, sc, sr)
    else:
        k.paint(rim, C["rim"], on=["shield"])
    # the abdomen's segment lines
    def segs(P):
        y = (P[:, 1] - X((0, 0.0, 0))[1]) / SC
        return inside(np.abs(np.abs(((y - 0.02) / 0.045) % 1 - 0.5) - 0.5) - 0.09, 0.03) * (y > 0.0) * (y < 0.14)
    k.paint(segs, C["seg"], on=["abd", "thorax"])
    # ---- the lantern
    lantern(k, F, X, R)
    # ---- the antennae: feathery, from the head's top up through the shield's front
    A = F["antenna"]
    base = hc + np.array([0.03, -0.035, 0.065]) * SC
    k.add("antenna", feather(base, (0.32, -0.42, 0.85), A["length"] * SC, A["width"] * SC), C["antenna"], "ear{s}",
          fuse=False, mirror=True)
    # ---- the wings: two pale pairs raised in a V and swept back
    W = F["wings"]
    for name, bone, (L, Wd), lift, sweep, at, twist in (
            ("wingF", "wing{s}", W["fore"], W["lift"][0], W["sweep"][0], (0.045, -0.06, 0.505), 30),
            ("wingH", "wing{s}.001", W["hind"], W["lift"][1], W["sweep"][1], (0.05, -0.02, 0.49), -10)):
        ex, ez = wing_axes(sweep, lift, twist)
        k.add(name, slab(wing_outline(L * SC, Wd * SC), X(at), ex, ez, 0.012), C["wing"], bone, fuse=False,
              mirror=True, surface="skin")
    # ---- six thin legs hanging under the body, bent at the knee, a small hook of a foot
    for i, (bone, hip, knee, ft) in enumerate((
            ("leg{s}", (0.04, -0.085, 0.4), (0.078, -0.165, 0.34), (0.066, -0.205, 0.25)),
            ("body", (0.045, -0.04, 0.395), (0.095, -0.075, 0.32), (0.08, -0.04, 0.235)),
            ("hind{s}", (0.045, 0.0, 0.39), (0.095, 0.065, 0.33), (0.082, 0.125, 0.245)))):
        hip, knee, ft = X(hip), X(knee), X(ft)
        k.add(f"leg{i}", tube([hip, knee, ft], [0.0125 * SC, 0.011 * SC, 0.0095 * SC]), C["leg"], bone, mirror=True)
        k.add(f"foot{i}", ell(ft + np.array([0, -0.006, -0.004]) * SC, R((0.013, 0.016, 0.01))), C["leg"], bone,
              mirror=True)
    if extras:
        extras(k, F, X, R)
    k.build(voxel=0.005, smooth=3, band=0.006, wband=0.05)
    board(k)

    Ey = F["eye"]
    lid, ink = srgb(Ey["lid"]), srgb(Ey["ink"])

    def eye_open(u, v):
        c = np.tile(srgb(Ey["fill"]), (len(u), 1))
        c[u * u + v * v < 0.56 ** 2] = srgb(Ey["pupil"])
        c[((u + 0.3) / 0.3) ** 2 + ((v - 0.34) / 0.3) ** 2 < 1] = srgb(Ey["glint"])
        c[((u - 0.32) / 0.13) ** 2 + ((v + 0.36) / 0.13) ** 2 < 1] = srgb(Ey["glint"])
        return c

    def lay(state):
        for s in (1, -1):
            d = np.array(Ey["at"], float) * (s, 1, 1)
            p, n = on_ell(hc, hr, d)
            look = eye_look(state, eye_open, lid, ink, line=0.16)
            lk = look if s > 0 else (lambda f: (lambda u, v: f(-u, v)))(look)
            k.decal(p, n, (Ey["half"][0] * SC, Ey["half"][1] * SC), lk, eps=0.003, rings=20, segs=56)
    k.eye_states(lay)
    k.export(out)


def board(k):
    V = np.array([v.co[:] for v in k.ob.data.vertices])
    h, w, l = V[:, 2].max(), np.ptp(V[:, 0]), np.ptp(V[:, 1])
    sq = 1.3 * max(h, 0.85 * max(w, l))
    span = max(np.ptp(V[:, 0] * math.cos(a) + V[:, 1] * math.sin(a)) for a in (math.radians(31.5), math.radians(-31.5)))
    print("KIT: board: four-corner sum %.3f, true span %.3f, square %.3f (sum/square %.2f, span/square %.2f)"
          % (0.853 * w + 0.522 * l, span, sq, (0.853 * w + 0.522 * l) / sq, span / sq))


if __name__ == "__main__":
    firefly(*args(), LICURICI)
