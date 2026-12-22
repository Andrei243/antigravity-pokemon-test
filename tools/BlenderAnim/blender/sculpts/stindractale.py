# Stindrac's Tale Form (plan 46 · CP12b, the Draco's war banner): Stindrac's own sculpt (stindrac.py, untouched, run
# through variant()) rising to war:
#   blender --background --factory-startup --python sculpts/stindractale.py -- <the export's Stindrac-Tale.glb> <out.glb>
#
# The brief (CP12b): a crest of bronze spear points behind its howling head, flags streaming from its loops, a tongue
# of flame out of its jaws. So: five spears fanned back off the crown, leaf-bladed, in bronze and gold; a flame that
# leaps off its tongue through the gape, white at its heart; three flags hemmed in gold that stream from the top of the
# hump (crimson), from its outer side (gold) and from under the deep fold (green); and its bronze and crimson a shade
# brighter, the plates and hoops that carry a colour to each point among them. The face and eyes are the base's to the
# digit (its KIT: eyes.* lines). The form's export is the base's skeleton set 0.006 higher (the game's sculpt of the form
# hovers), so the whole body is raised with it (lift).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, args, sibling, hull, lathe, tube, outward, srgb, unit

t = sibling("taleform")
st = sibling("stindrac")
nz = sibling("nazdravan")
m = nz.m

WARBRONZE, WARGOLD, WARRED, WARGREEN, SHAFT = "#C08A48", "#EDBE4E", "#CC222C", "#3E8A4E", "#5A3A24"
BRIGHTER = {st.BRONZE: "#B07C44", st.WOODLT: "#D6A65A", st.CARVED: "#7E5430", "#866547": "#AE7E46", "#9C7850": "#C6954F",
            "#70503A": "#94653A", st.CRIMSON: "#BE2630", st.WINE: "#8E2230", st.GOLD: "#E2B044"}
FLAME = [(0, "#FFF6D0"), (0.2, "#FFE487"), (0.45, "#FFB636"), (0.75, "#F8741E"), (1, "#DE4416")]


def brighter(k):
    """The base's colours a shade up, on plain parts and on those with a colour to each point (where a fold's shade may
    have darkened it: any row that is an old colour times a share)."""
    table = [(srgb(a), srgb(b)) for a, b in BRIGHTER.items()]
    def new(C):
        out_ = C.copy(); done = np.zeros(len(C), bool)
        for a, b in table:
            f = (C @ a) / (a @ a)
            hit = ~done & (np.abs(C - f[:, None] * a).max(1) < 0.0025) & (f > 0.7) & (f < 1.03)
            out_[hit] = f[hit, None] * b; done |= hit
        return out_
    for p in k.parts:
        p["color"] = new(np.asarray(p["color"], float)[None])[0]
        if p.get("tint") is not None:
            p["tint"] = new(np.asarray(p["tint"], float))


def own_tints(k):
    """The base lays its pieces' point colours on from a list it took before own() ran: this form's own are laid here, as
    the body is made."""
    finish = k._finish
    def laid(P, *rest):
        parts = [p for p in k.parts if not p["fuse"] and not p["carve"]]
        ob = finish(P, *rest); me = ob.data; at = len(P)
        loops = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", loops)
        data = me.color_attributes["Color"].data
        C = np.empty(len(loops) * 4, np.float32); data.foreach_get("color", C); C = C.reshape(-1, 4)
        for p in parts:
            n = len(p["V"])
            if p.get("tint") is not None:
                q = (loops >= at) & (loops < at + n); C[q, :3] = np.clip(p["tint"], 0, 1)[loops[q] - at]
            at += n
        data.foreach_set("color", C.ravel()); del k._finish
        return ob
    k._finish = laid


def no_hollows(shape):
    """A fused shape without the bubbles its parts shut in between them: every shell that is inside out is left out."""
    V, F = shape; root = list(range(len(V)))
    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]; i = root[i]
        return i
    for f in F:
        for a in f[1:]:
            root[find(a)] = find(f[0])
    of = [find(f[0]) for f in F]; vol = {}
    for f, s in zip(F, of):
        vol[s] = vol.get(s, 0.0) + sum(float(np.dot(V[f[0]], np.cross(V[f[i]], V[f[i + 1]]))) for i in range(1, len(f) - 1))
    F = [f for f, s in zip(F, of) if vol[s] > 0]
    used = sorted({i for f in F for i in f}); new = {v: j for j, v in enumerate(used)}
    return V[used], [[new[i] for i in f] for f in F]


def spear(k, name, root, d, L, w, colour, flat):
    """A spear: a dark shaft, a gold socket, a leaf of a blade with a ridge down each face, broad side to flat."""
    d = unit(*d); n = np.array(flat, float); n = unit(*(n - d * (n @ d))); s = np.cross(d, n)
    k.add(name + "shaft", outward(tube([root - d * 0.03, root + d * L * 0.3, root + d * L * 0.52], [0.0125, 0.012, 0.011], seg=9, per=2)), SHAFT, "head", fuse=False, surface="metal")
    k.add(name + "socket", lathe(root + d * L * 0.36, d, [(0, 0), (0.0195, 0.003), (0.0195, 0.014), (0.0145, 0.018), (0.0165, 0.03), (0.0145, 0.055), (0, 0.055)], seg=12), WARGOLD if colour == WARBRONZE else WARBRONZE, "head", fuse=False, surface="metal")
    B, e = root + d * L * 0.46, L * 0.54
    V = [B + s * w * x + d * e * y + n * h for x, y, h in ((0.3, 0, 0), (-0.3, 0, 0), (0, 0, 0.011), (0, 0, -0.011), (1, 0.36, 0), (-1, 0.36, 0), (0, 0.36, 0.015), (0, 0.36, -0.015), (0.62, 0.68, 0), (-0.62, 0.68, 0), (0, 0.68, 0.01), (0, 0.68, -0.01), (0, 1, 0))]
    k.add(name + "blade", hull(V), colour, "head", fuse=False, surface="metal")


def own(k):
    t.lift(k, 0.006)
    brighter(k)
    own_tints(k)
    b = st.Bird(k)
    way = lambda d: unit(*(np.asarray(d, float) @ st.HROT.T))
    # the crest of spears, fanned from the crown to the nape in the head's own frame (laid level, facing -Y), each a little
    # to one side of the next
    for i, (a, L) in enumerate(((-4, 0.2), (17, 0.26), (37, 0.285), (57, 0.26), (77, 0.195))):
        q = math.radians(a); x = 0.014 if i % 2 else -0.014
        spear(k, f"tspear{i}", st.H((x, 0.012 + 0.012 * i, 0.098 - 0.005 * i)), way((x * 5, math.sin(q), math.cos(q))), L * st.HS, 0.031 * st.HS, WARGOLD if i % 2 else WARBRONZE, way((1, 0, 0)))
    # the flame: off the tongue's own tip and out along the middle of the gape
    T = t.points(k, "tongue"); L = (T - st.HJ) @ st.HROT; tip = T[L[:, 1] < L[:, 1].min() + 0.02].mean(0)
    ahead, up = way((0, -1, 0.3)), way((0, 0.3, 1))
    F = nz.Fire(); base = tip - ahead * 0.07 + up * 0.02
    for d, L, r, bend, curl, s in (((0, 0), 0.31, 0.034, 0.05, 0.16, 0.0), ((0.05, 0.22), 0.235, 0.028, -0.05, 0.2, 0.05), ((-0.05, -0.2), 0.24, 0.028, 0.06, 0.1, -0.05), ((0.03, 0.02), 0.2, 0.028, -0.03, 0.2, 0.03), ((0.1, 0.42), 0.16, 0.022, 0.04, 0.24, 0.0), ((-0.08, -0.4), 0.15, 0.02, -0.04, 0.16, 0.0)):
        F.lick(base, ahead + up * d[1] + way((1, 0, 0)) * d[0], L * st.HS, r * st.HS, bend, up, curl=curl, side=s)
    V, Fc = no_hollows(F.shape(k, way((1, 0, 0)), 0.75, voxel=0.0075))
    m.tint(k, "tfire", (V, Fc), F.colours(V, FLAME), "head", glow="#FFA030", surface="hair")
    # the flags
    for i, (path, w, bone, c, seed) in enumerate(((((0.262, 0.945, -0.19), (0.34, 1.01, -0.21), (0.435, 0.985, -0.23), (0.53, 1.025, -0.25), (0.625, 0.985, -0.26)), 0.048, "seg3", WARRED, 2),
                                                  (((0.355, 0.835, -0.22), (0.44, 0.868, -0.24), (0.525, 0.828, -0.25), (0.6, 0.848, -0.26), (0.665, 0.808, -0.27)), 0.04, "seg3", WARGOLD, 4),
                                                  (((-0.105, 0.39, 0.035), (-0.085, 0.315, 0.05), (-0.02, 0.255, 0.05), (0.02, 0.18, 0.03), (0.09, 0.125, 0.0)), 0.046, "seg5", WARGREEN, 7))):
        st.streamer(b, f"tflag{i}", path, w, bone, c, "#F2C64C" if c != WARGOLD else WARRED, 2, turn=(0.0, 0.4), root=0.9, seed=seed)
        V = k.parts[-1]["V"]                                                  # the notch of its swallow's tail, level with the row before
        V[[-11, -4]] = V[[-25, -18]] + (V[[-25, -18]] - V[[-39, -32]]) * 0.05


if __name__ == "__main__":
    src, out = args()
    variant("stindrac", "stindrac", src, out, own=own)
