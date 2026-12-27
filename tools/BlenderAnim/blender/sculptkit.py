# A kit for sculpting a Pokémon from nothing in Blender with no window, on the skeleton and clips of the game's own
# export of the species: parts (ellipsoids, tubes) fused by a voxel remesh, coloured by part and by painted rules,
# pieces left unfused, and patches laid over the surface (eyes, marks). Everything is vertex colours.
#
# Axes: front -Y, up +Z, the model's left -X ("L" bones), about one unit tall, standing on z = 0.
import bpy, bmesh, math, sys
import numpy as np
from mathutils import Vector, Euler
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree


def srgb(h):
    """A colour written as on screen ("#F6C427") as the linear floats Blender keeps."""
    h = h.lstrip("#")
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def inside(d, edge=0.006):
    """1 where a signed measure d is below 0, eased over an edge: a painted border one cell soft."""
    return 1 - smoothstep(-edge, edge, d)


_ICO = {}


def _ico(sub):
    if sub not in _ICO:
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
        V = np.array([v.co[:] for v in bm.verts])
        F = [[v.index for v in f.verts] for f in bm.faces]
        bm.free()
        _ICO[sub] = (V, F)
    V, F = _ICO[sub]
    return V.copy(), [list(f) for f in F]


def ell(c, r, rot=(0, 0, 0), deform=None, sub=4):
    """An ellipsoid: centre, radii, a turn in degrees (x, y, z), and a deform of the unit sphere's points."""
    V, F = _ico(sub)
    if deform is not None:
        V = deform(V)
    V = V * np.array(r)
    if any(rot):
        m = np.array(Euler([math.radians(a) for a in rot]).to_matrix())
        V = V @ m.T
    return V + np.array(c), F


def tube(pts, radii, seg=16, per=8):
    """A round tube through points, each with its radius, with rounded ends."""
    pts = np.array(pts, float)
    radii = np.array(radii, float)
    k = len(pts)
    ext = np.vstack([2 * pts[0] - pts[1], pts, 2 * pts[-1] - pts[-2]])
    P, R = [], []
    for i in range(k - 1):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        for j in range(per):
            t = j / per
            P.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                            + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
            R.append(radii[i] + (radii[i + 1] - radii[i]) * t)
    P.append(pts[-1]); R.append(radii[-1])
    P, R = np.array(P), np.array(R)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    n = np.cross(T[0], [0, 0, 1.0])
    if np.linalg.norm(n) < 1e-3:
        n = np.cross(T[0], [1.0, 0, 0])
    n /= np.linalg.norm(n)
    rings = []          # (centre, radius, n, b)
    frames = []
    for i in range(len(P)):
        n = n - T[i] * np.dot(n, T[i]); n /= np.linalg.norm(n)
        frames.append((n.copy(), np.cross(T[i], n)))
    for a in (60, 30):
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        rings.append((P[0] - T[0] * R[0] * s, R[0] * c, *frames[0]))
    for i in range(len(P)):
        rings.append((P[i], R[i], *frames[i]))
    for a in (30, 60):
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        rings.append((P[-1] + T[-1] * R[-1] * s, R[-1] * c, *frames[-1]))
    ang = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    V = []
    for c, r, nn, bb in rings:
        V.extend(c + r * (np.cos(a) * nn + np.sin(a) * bb) for a in ang)
    F = []
    for i in range(len(rings) - 1):
        for j in range(seg):
            a, b = i * seg + j, i * seg + (j + 1) % seg
            F.append([a, b, b + seg, a + seg])
    s, e = len(V), len(V) + 1
    V.append(P[0] - T[0] * R[0]); V.append(P[-1] + T[-1] * R[-1])
    last = (len(rings) - 1) * seg
    for j in range(seg):
        F.append([s, (j + 1) % seg, j])
        F.append([e, last + j, last + (j + 1) % seg])
    return np.array(V), F


def whole(P, F, least=0.02):
    """A fused surface without its crumbs: the shells of fewer points than `least` of it left out."""
    I = np.array([[f[0], v] for f in F for v in f[1:]]); lab = np.arange(len(P))
    while True:
        m = lab[I].min(1); new = lab.copy(); np.minimum.at(new, I.ravel(), np.repeat(m, 2)); new = new[new]
        if (new == lab).all(): break
        lab = new
    keep = np.bincount(lab, minlength=len(P))[lab] >= least * len(P)
    if keep.all(): return P, F
    at = np.cumsum(keep) - 1
    return P[keep], [[int(at[v]) for v in f] for f in F if keep[f[0]]]


class Kit:
    def __init__(self, src=None, name=None, skeleton=None, sides=("R", "L"), coat=None):
        """
        src: the game's export of the species, whose armature and clips are kept. With none, skeleton makes the
        armature: (bone, parent or None, the joint's place) each, and name names the mesh; it has no clips.
        sides: what "{s}" is on +X and on -X (a Pokémon's left is -X; a person's "L" bones are on +X).
        """
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.render.fps = 60          # every clip of the game's a whole number of frames
        self.sides = sides
        self.coat = coat
        self.surfaces = {}
        self.parts, self.paints, self.decals = [], [], []
        if src is None:
            data = bpy.data.armatures.new("Armature")
            self.arm = bpy.data.objects.new("Armature", data)
            bpy.context.scene.collection.objects.link(self.arm)
            bpy.context.view_layer.objects.active = self.arm
            bpy.ops.object.mode_set(mode="EDIT")
            made = {}
            for bone, parent, at in skeleton:
                b = data.edit_bones.new(bone)
                b.head = at
                b.tail = (at[0], at[1], at[2] + 0.05)
                if parent:
                    b.parent = made[parent]
                made[bone] = b
            bpy.ops.object.mode_set(mode="OBJECT")
            self.name = name
            self.bones = [b.name for b in data.bones]
            return
        bpy.ops.import_scene.gltf(filepath=src)
        shapes = {b.custom_shape for o in bpy.data.objects if o.type == "ARMATURE"
                  for b in o.pose.bones if b.custom_shape}
        for o in shapes:
            bpy.data.objects.remove(o, do_unlink=True)
        self.arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
        old = [o for o in bpy.data.objects if o.type == "MESH"]
        self.name = old[0].name
        for o in old:
            bpy.data.objects.remove(o, do_unlink=True)
        # The old mesh's materials too, or a new one of the same name is given a number ("body.001")
        for m in list(bpy.data.materials):
            bpy.data.materials.remove(m)
        self.bones = [b.name for b in self.arm.data.bones]

    # --- authoring -------------------------------------------------------------------------------------------
    def add(self, name, shape, color, bone, fuse=True, mirror=False, glow=None, surface=None, carve=False):
        """
        A part. mirror: authored on +X and copied to -X; "{s}" in the bone is the kit's side name for each.
        carve: the part is cut out of the fused body (an open mouth, a socket) and its colour lines the hollow.
        """
        V, F = shape
        col = srgb(color) if isinstance(color, str) else color
        if not fuse and not carve:
            # A loose piece is drawn as it is wound: inside out, Blender itself shows nothing wrong (it draws both
            # sides of a face alike) and the game, which draws the outer side and inks the inner, shows the piece
            # dull, with no outline, or grey and see-through. Told once for the piece being built (_tell_wound)
            wrong = winding(V, F)
            if wrong:
                self.__dict__.setdefault("_wound", []).append((name, wrong))
        if not mirror:
            self.parts.append(dict(name=name, V=V, F=F, color=col, bone=bone, fuse=fuse, glow=glow, surface=surface, carve=carve))
            return
        self.parts.append(dict(name=name + "R", V=V, F=F, color=col, bone=bone.format(s=self.sides[0]), fuse=fuse, glow=glow, surface=surface, carve=carve))
        self.parts.append(dict(name=name + "L", V=V * np.array([-1, 1, 1]), F=[f[::-1] for f in F], color=col,
                               bone=bone.format(s=self.sides[1]), fuse=fuse, glow=glow, surface=surface, carve=carve))

    def paint(self, mask, color, on=None):
        """Paint over the fused body: mask(P) gives 0..1 for points P (N x 3); on: only parts whose names start so."""
        self.paints.append((mask, srgb(color) if isinstance(color, str) else color, on))

    def decal(self, center, normal, half, color, up=(0, 0, 1), eps=0.004, outline=None, rings=14, segs=44, surface=None,
              mirror=False, flip=False, mirror_outline=False):
        """
        A patch laid over the fused surface, seen along -normal: an ellipse of half sizes (a, b) about center, or
        outline(theta) times it. color(u, v) gives each point's linear colour for u, v in -1..1 (or one colour).
        mirror: also at -X, with u mirrored so that a picture keeps its inner and outer sides. mirror_outline: the
        copy at -X takes the outline mirrored too (an almond eye, a brow cut, any outline that is not the same on its
        two sides); without it the copy's outline is the first one's turned round, as the scripts written before
        the second kit session count on.
        """
        self.decals.append(dict(c=np.array(center, float), n=np.array(normal, float), half=half, color=color,
                                up=np.array(up, float), eps=eps, outline=outline, rings=rings, segs=segs, mx=False,
                                surface=surface))
        if mirror:
            m = np.array([-1, 1, 1.0])
            self.decals.append(dict(c=np.array(center, float) * m, n=np.array(normal, float) * m, half=half,
                                    color=color, up=np.array(up, float) * m, eps=eps, outline=outline, rings=rings,
                                    segs=segs, mx=True, surface=surface, mo=bool(mirror_outline)))

    # --- building --------------------------------------------------------------------------------------------
    def _fuse(self, voxel, smooth):
        V, F, off = [], [], 0
        for p in self.parts:
            if p["fuse"] and not p["carve"]:
                V.extend(p["V"].tolist()); F.extend([[i + off for i in f] for f in p["F"]]); off += len(p["V"])
        me = bpy.data.meshes.new("raw")
        me.from_pydata(V, [], F)
        ob = bpy.data.objects.new("raw", me)
        bpy.context.scene.collection.objects.link(ob)
        m = ob.modifiers.new("fuse", "REMESH")
        m.mode = "VOXEL"; m.voxel_size = voxel; m.adaptivity = 0; m.use_smooth_shade = True
        cutters = []
        for p in self.parts:
            if p["carve"]:
                cm = bpy.data.meshes.new("cutter"); cm.from_pydata(p["V"].tolist(), [], p["F"])
                co_ = bpy.data.objects.new("cutter", cm); bpy.context.scene.collection.objects.link(co_)
                b = ob.modifiers.new("carve", "BOOLEAN"); b.operation = "DIFFERENCE"; b.solver = "EXACT"; b.object = co_
                cutters.append(co_)
        if smooth:
            s = ob.modifiers.new("soften", "SMOOTH")
            s.factor = 0.5; s.iterations = smooth
        dg = bpy.context.evaluated_depsgraph_get()
        out = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        n = len(out.vertices)
        co = np.empty(n * 3, np.float32); out.vertices.foreach_get("co", co)
        faces = [list(p.vertices) for p in out.polygons]
        bpy.data.objects.remove(ob, do_unlink=True)
        for c_ in cutters:
            bpy.data.objects.remove(c_, do_unlink=True)
        return co.reshape(n, 3).astype(float), faces

    def build(self, voxel=0.008, smooth=4, band=0.012, wband=0.07, name=None, props=None, cut=None, surface=None, trim=0):
        """
        Makes a mesh object of the parts, paints and decals added since the last build, skinned to the armature, and
        forgets them, so a model may be built a piece at a time (a body, each garment). name: the object's; props:
        custom properties, which the export writes as the node's extras; cut(P): faces of the fused surface whose
        middle it gives more than a half are left out (a window in a shell of hair); surface: the name of a piece
        built before, for decals to lie on when this piece has nothing fused of its own; trim: how many rounds a cut's
        rim, stepped as the faces left out are, is drawn into a line (and the crumbs a fold of a part leaves are dropped).
        """
        self._tell_wound()
        nb = len(self.bones)
        bi = {b: i for i, b in enumerate(self.bones)}
        fused = [p for p in self.parts if p["fuse"] and not p["carve"]]
        if not fused:
            return self._loose(nb, bi, name, props, surface)
        P, F = self._fuse(voxel, smooth)
        if trim: P, F = whole(P, F)
        n = len(P)
        D = np.empty((n, len(fused)))
        for j, p in enumerate(fused):
            tree = BVHTree.FromPolygons(p["V"].tolist(), p["F"])
            D[:, j] = [tree.find_nearest(v)[3] for v in P.tolist()]
        dmin = D.min(axis=1, keepdims=True)
        near = D.argmin(axis=1)
        wc = np.clip(1 - (D - dmin) / band, 0, 1) ** 2
        C = (wc[:, :, None] * np.array([p["color"] for p in fused])[None]).sum(1) / wc.sum(1, keepdims=True)
        ww = np.clip(1 - (D - dmin) / wband, 0, 1) ** 2
        W = np.zeros((n, nb))
        for j, p in enumerate(fused):
            W[:, bi[p["bone"]]] += ww[:, j]
        # A piece's own say in its weights, for this build alone: weigh(P, W, bone index by name) gives them back changed
        weigh, self.weigh = getattr(self, "weigh", None), None
        if weigh is not None:
            W = weigh(P, W, bi)
        names = [p["name"] for p in fused]
        for mask, col, on in self.paints:
            m = np.clip(mask(P), 0, 1)
            if on:
                # By the share of the point that is those parts': by the nearest part alone the paint's edge is
                # ragged wherever two parts meet
                ok = np.array([any(nm.startswith(o) for o in on) for nm in names], float)
                m = m * ((wc * ok[None]).sum(1) / wc.sum(1))
            C = C * (1 - m[:, None]) + col[None] * m[:, None]
        # A hollow takes the colour of the part that carved it, whatever was painted there
        for p in self.parts:
            if p["carve"]:
                tree = BVHTree.FromPolygons(p["V"].tolist(), p["F"])
                dc = np.array([tree.find_nearest(v)[3] for v in P.tolist()])
                m = np.clip(1 - (dc - voxel * 0.6) / (voxel * 0.8), 0, 1)
                C = C * (1 - m[:, None]) + p["color"][None] * m[:, None]
        self.surfaces[name or self.name] = (P, F, W)
        fs = [fused[near[f[0]]]["surface"] for f in F]          # each face the surface of the part it is nearest
        if cut is not None:
            mid = np.array([P[f].mean(axis=0) for f in F])
            keep = cut(mid) <= 0.5
            F, fs = [f for f, k in zip(F, keep) if k], [s for s, k in zip(fs, keep) if k]
            used = np.unique(np.concatenate([np.array(f) for f in F]))
            remap = np.full(n, -1); remap[used] = np.arange(len(used))
            P, C, W = P[used], C[used], W[used]
            F = [[int(remap[i]) for i in f] for f in F]
            n = len(P)
            if trim:
                once = {}
                for f in F:
                    for a, b in zip(f, f[1:] + f[:1]): once[(min(a, b), max(a, b))] = once.get((min(a, b), max(a, b)), 0) + 1
                rim = np.array([e for e, k in once.items() if k == 1], int).reshape(-1, 2)
                if len(rim):
                    a = np.concatenate([rim[:, 0], rim[:, 1]]); b = np.concatenate([rim[:, 1], rim[:, 0]]); many = np.bincount(a, minlength=n); on = many > 0
                    for _ in range(trim):
                        for pull in (0.6, -0.62):
                            mean = np.stack([np.bincount(a, P[b, i], minlength=n) for i in range(3)], 1) / np.maximum(many, 1)[:, None]
                            P = np.where(on[:, None], P + pull * (mean - P), P)
        return self._finish(P, F, C, W, nb, bi, name, props, self.surfaces[name or self.name], fs)

    def _loose(self, nb, bi, name, props, surface):
        """A piece with nothing fused: its loose parts, and its decals on a piece built before."""
        return self._finish(np.zeros((0, 3)), [], np.zeros((0, 3)), np.zeros((0, nb)), nb, bi, name, props,
                            self.surfaces[surface] if surface else None, [])

    def _finish(self, P, F, C, W, nb, bi, name, props, under, fs):
        n = len(P)
        Vs, Fs, Cs, Ws, Ms = [P], [F], [C], [W], [fs]
        off = n
        glowing = []            # (first face, faces, colour) of each piece that gives its own light
        # Pieces left as they are
        for p in self.parts:
            if p["fuse"] or p["carve"]:
                continue
            k = len(p["V"])
            Vs.append(p["V"]); Fs.append([[i + off for i in f] for f in p["F"]]); Ms.append([p["surface"]] * len(p["F"]))
            if p["glow"]:
                glowing.append((sum(len(fs) for fs in Fs[:-1]), len(p["F"]), p["glow"]))
            Cs.append(np.asarray(p["color"], float) if np.ndim(p["color"]) == 2 else np.tile(p["color"], (k, 1)))      # one colour, or one a point
            if p["bone"] == "laid" and under is not None:
                # Sewn on the piece: it goes as the cloth round about each of its points does, taken smoothly, so its
                # edges stay straight where the cloth's own weights change from a point to the next
                w = np.empty((k, nb))
                for i, v in enumerate(p["V"]):
                    d = np.sqrt(((under[0] - v) ** 2).sum(1)); q = np.exp(-((d - d.min()) / 0.014) ** 2)
                    w[i] = (under[2] * q[:, None]).sum(0) / q.sum()
            elif p["bone"] == "laid":
                # (taken out of its garment to be a piece of its own, with nothing under it: the bone it was given at first)
                w = np.zeros((k, nb)); w[:, bi[p["was"]]] = 1
            elif p["bone"] == "under":
                # It lies on the piece named as the surface and goes as that does: the nearest point's own weights
                w = np.array([under[2][np.argmin(((under[0] - v) ** 2).sum(1))] for v in p["V"]])
            elif callable(p["bone"]):
                # Its own say, as a fused piece has by weigh: its points and the bones' numbers by name give the weights
                w = p["bone"](np.asarray(p["V"], float), nb, bi)
            elif isinstance(p["bone"], tuple):
                # Two bones and how far each point goes with the second: a lock that leaves the head and swings
                w = np.zeros((k, nb)); w[:, bi[p["bone"][0]]] = 1 - p["bone"][2]; w[:, bi[p["bone"][1]]] += p["bone"][2]
            else:
                w = np.zeros((k, nb)); w[:, bi[p["bone"]]] = 1
            Ws.append(w)
            off += k
        # Patches over the fused surface
        uP, uF, uW = under if under is not None else (P, F, W)
        tree = BVHTree.FromPolygons(uP.tolist(), uF) if len(uP) else None
        kd = KDTree(len(uP))
        for i, v in enumerate(uP.tolist()):
            kd.insert(v, i)
        kd.balance()
        for d in self.decals:
            nrm = d["n"] / np.linalg.norm(d["n"])
            right = np.cross(d["up"], nrm); right /= np.linalg.norm(right)
            up = np.cross(nrm, right)
            uv = [(0.0, 0.0)]
            for r in range(1, d["rings"] + 1):
                for s in range(d["segs"]):
                    th = 2 * math.pi * s / d["segs"]
                    # The copy at -X is laid in a frame whose u runs the other way: its outline mirrored is the
                    # outline asked at pi - theta
                    k = (d["outline"](math.pi - th if d.get("mo") else th) if d["outline"] else 1.0) * r / d["rings"]
                    uv.append((k * math.cos(th), k * math.sin(th)))
            uv = np.array(uv)
            pts, ok = [], []
            for u, v in uv:
                o = d["c"] + nrm * 0.35 + right * u * d["half"][0] + up * v * d["half"][1]
                hit = tree.ray_cast(Vector(o), Vector(-nrm))
                if hit[0] is None:
                    pts.append(o); ok.append(False)
                else:
                    pts.append(np.array(hit[0]) + np.array(hit[1]) * d["eps"]); ok.append(True)
            pts = np.array(pts)
            segs, rings = d["segs"], d["rings"]
            faces = []
            def idx(r, s):
                return 0 if r == 0 else 1 + (r - 1) * segs + s % segs
            for s in range(segs):
                faces.append([0, idx(1, s), idx(1, s + 1)])
                for r in range(1, rings):
                    faces.append([idx(r, s), idx(r + 1, s), idx(r + 1, s + 1), idx(r, s + 1)])
            faces = [f for f in faces if all(ok[i] for i in f)]
            if not faces:
                print("KIT: !! a decal at", d["c"].round(3).tolist(), "missed the surface and was left out")
                continue
            # Seen along -normal the faces must turn counter-clockwise
            a, b, c = pts[faces[0][0]], pts[faces[0][1]], pts[faces[0][2]]
            if np.dot(np.cross(b - a, c - a), nrm) < 0:
                faces = [f[::-1] for f in faces]
            if callable(d["color"]):
                col = d["color"](-uv[:, 0] if d["mx"] else uv[:, 0], uv[:, 1])
            else:
                col = np.tile(srgb(d["color"]) if isinstance(d["color"], str) else d["color"], (len(uv), 1))
            # Only the points a face uses: one that missed the surface is left where its ray began, far off the model
            used = sorted({i for f in faces for i in f})
            remap = {v: j for j, v in enumerate(used)}
            pts, col = pts[used], col[used]
            faces = [[remap[i] for i in f] for f in faces]
            w = np.array([uW[kd.find(p)[1]] for p in pts.tolist()])
            Vs.append(pts); Fs.append([[i + off for i in f] for f in faces]); Cs.append(col); Ws.append(w)
            Ms.append([d["surface"]] * len(faces))
            off += len(pts)

        V = np.vstack(Vs); C = np.vstack(Cs); W = np.vstack(Ws)
        F = [f for fs in Fs for f in fs]
        nm = name or self.name
        me = bpy.data.meshes.new(nm)
        me.from_pydata(V.tolist(), [], F)
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        loops = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", loops)
        attr = me.color_attributes.new("Color", "BYTE_COLOR", "CORNER")
        rgba = np.concatenate([C[loops], np.ones((len(loops), 1))], axis=1).astype(np.float32)
        attr.data.foreach_set("color", rgba.ravel())
        ob = bpy.data.objects.new(nm, me)
        for key, value in (props or {}).items():
            ob[key] = value
        bpy.context.scene.collection.objects.link(ob)
        def material(name, glow=None):
            if glow is None and name in bpy.data.materials:        # one material a surface, whatever piece wears it
                me.materials.append(bpy.data.materials[name])
                return
            mat = bpy.data.materials.new(name)
            mat.use_nodes = True
            nt = mat.node_tree
            bsdf = nt.nodes["Principled BSDF"]
            vc = nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Color"
            nt.links.new(vc.outputs["Color"], bsdf.inputs["Base Color"])
            bsdf.inputs["Roughness"].default_value = 1.0
            bsdf.inputs["Metallic"].default_value = 0.0
            if glow is not None:
                # The game lights a material as a glow once its emission is over 0.4 (ImportedModels)
                bsdf.inputs["Emission Color"].default_value = (*glow, 1)
                bsdf.inputs["Emission Strength"].default_value = 1.0
            me.materials.append(mat)
        # A material a surface, named as the game names it (fur, scales, shell, leaf...: ImportedModels.SurfaceNamed),
        # the kit's coat for a part that names none
        plain = self.coat or "body"
        faces = [s or plain for ms in Ms for s in ms]
        order = [plain] + sorted(set(faces) - {plain})
        for s in order:
            material(s)
        if len(order) > 1:
            me.polygons.foreach_set("material_index", [order.index(s) for s in faces])
        # One material a colour of light, however many pieces give it
        lights = []
        for first, count, glow in glowing:
            g = tuple(np.round(srgb(glow) if isinstance(glow, str) else glow, 5).tolist())
            if g not in lights:
                lights.append(g)
                material(f"glow{len(lights) - 1}", g)
            for f in range(first, first + count):
                me.polygons[f].material_index = len(order) + lights.index(g)
        # Skinning: a group a bone, each vertex its four strongest
        groups = [ob.vertex_groups.new(name=b) for b in self.bones]
        order = np.argsort(-W, axis=1)[:, :4]
        top = np.take_along_axis(W, order, axis=1)
        top /= top.sum(1, keepdims=True)
        for g in range(nb):
            for k in range(order.shape[1]):          # fewer than four bones in a one-body skeleton
                sel = np.nonzero((order[:, k] == g) & (top[:, k] > 0.01))[0]
                for i in sel.tolist():
                    groups[g].add([i], float(top[i, k]), "REPLACE")
        ob.parent = self.arm
        mod = ob.modifiers.new("Armature", "ARMATURE")
        mod.object = self.arm
        self.ob = ob
        self.parts, self.paints, self.decals = [], [], []
        print("KIT:", nm, len(V), "vertices,", len(F), "faces; height", round(float(V[:, 2].max()), 3),
              "width", round(float(V[:, 0].max() - V[:, 0].min()), 3), "length",
              round(float(V[:, 1].max() - V[:, 1].min()), 3), "lowest", round(float(V[:, 2].min()), 3))
        return ob

    def eye_states(self, lay, surface=None):
        """
        The eyes in the game's five states, each a piece of its own ("eyes.Open", "eyes.Shut", "eyes.Squeeze",
        "eyes.Fierce", "eyes.Smile") on the body built before: the game draws the one the pose asks for. lay(state)
        adds that state's decals (eye_look gives a colour function for each from the open eye's).
        """
        for state in EYE_STATES:
            lay(state)
            self.build(name=f"eyes.{state}", surface=surface or self.name)

    def _tell_wound(self):
        """One line for the loose pieces added since the last that are wound wrongly (add finds them)."""
        wound = self.__dict__.pop("_wound", [])
        if wound:
            names = [n for n, _ in wound]
            print(f"KIT: !! {len(wound)} loose piece{'s' if len(wound) > 1 else ''} wound wrongly"
                  f" ({', '.join(sorted({w for _, w in wound}))}): {', '.join(names[:8])}{', ...' if len(names) > 8 else ''}."
                  " The game draws such a piece dull and without its outline: turn its faces (outward(shape))")

    def export(self, out):
        self._tell_wound()
        bpy.ops.export_scene.gltf(
            filepath=out, export_format="GLB", export_yup=True,
            export_vertex_color="MATERIAL", export_all_vertex_colors=False,
            export_skins=True, export_animations=True, export_animation_mode="ACTIONS", export_force_sampling=True,
            export_draco_mesh_compression_enable=False, export_morph=False,
            export_cameras=False, export_lights=False, export_extras=True)
        print("KIT: wrote", out)
        try:
            self.board()
        except Exception as e:           # the file is written: a measure that fails must not fail the build
            print("KIT: the board was not measured:", e)

    def points(self):
        """Every point of every piece built so far, in the model's own space (N x 3): what the game will measure."""
        P = [np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices]).reshape(-1, 3)
             for o in bpy.data.objects if o.type == "MESH" and len(o.data.vertices)]
        return np.vstack(P) if P else np.zeros((0, 3))

    def board(self):
        """
        Prints how much of the game's board cell the model built so far fills (board() below has what the numbers
        are), and returns them. export() ends with it, after the file is written, so every build tells; a script may
        ask earlier, between builds, to steer.
        """
        b = board(self.points())
        if b is None:
            return None
        cut = b["across"] > 1.0 or b["up"] > 1.0
        print(f"KIT: {'!! ' if cut else ''}board across {b['across']:.2f} (0.90 at most) up {b['up']:.2f} of the cell"
              f" (width {b['width']:.3f} length {b['length']:.3f} height {b['height']:.3f},"
              f" its box's middle at x {b['middle'][0]:+.3f} y {b['middle'][1]:+.3f})"
              + (": the game's board cuts it" if cut else ": close to the cell's edge" if b["across"] > 0.9 else ""))
        return b


# --- shapes the first batches needed (each written first inside a species' script) ---------------------------------

def blade(pts, radii, axis, f):
    """
    A tube squashed along an axis about its own line by f (0 flat, 1 round): a horn, a prong, a fin. Squashing a part
    about its whole middle instead pushes its far end off its line.
    """
    V, F = tube(pts, radii)
    a = np.array(axis, float); a /= np.linalg.norm(a)
    p = np.array(pts, float)
    line = np.vstack([p[i] + (p[i + 1] - p[i]) * t for i in range(len(p) - 1) for t in np.linspace(0, 1, 40)])
    near = line[np.argmin(((V[:, None, :] - line[None]) ** 2).sum(2), axis=1)]
    d = (V - near) @ a
    return V - np.outer(d * (1 - f), a), F


def sheet(at, nu, nv, thick):
    """A thick sheet (a collar, a cape): at(u, v) gives the middle surface's points for u, v in 0..1 (arrays nu x nv)."""
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij")
    P = at(u, v)
    du = np.gradient(P, axis=0); dv = np.gradient(P, axis=1)
    N = np.cross(du, dv); N /= np.linalg.norm(N, axis=2, keepdims=True)
    A, B = (P + N * thick / 2).reshape(-1, 3), (P - N * thick / 2).reshape(-1, 3)
    V = np.vstack([A, B]); o = len(A)
    def i(a, b):
        return a * nv + b
    F = []
    for a in range(nu - 1):
        for b in range(nv - 1):
            F.append([i(a, b), i(a + 1, b), i(a + 1, b + 1), i(a, b + 1)])
            F.append([o + i(a, b), o + i(a, b + 1), o + i(a + 1, b + 1), o + i(a + 1, b)])
    for a in range(nu - 1):
        for b in (0, nv - 1):
            q = [i(a, b), i(a + 1, b), o + i(a + 1, b), o + i(a, b)]
            F.append(q if b else q[::-1])
    for b in range(nv - 1):
        for a in (0, nu - 1):
            q = [i(a, b), i(a, b + 1), o + i(a, b + 1), o + i(a, b)]
            F.append(q[::-1] if a else q)
    return V, F


def leaf(base, d, length, width, thick=0.014):
    """
    A flat pointed piece from base along d (a leaf, a feather, a plate), its face turned to the sky's side of d.
    Its frame is left-handed, so its faces are wound inside out, and they are left so: turned over here, every model
    that fuses a leaf would be built to other bytes (Infernape's was tried). A loose leaf is outward(leaf(...)).
    """
    d = np.array(d, float); d /= np.linalg.norm(d)
    side = np.cross(d, (0, 0, 1.0))
    if np.linalg.norm(side) < 1e-3:
        side = np.array([1.0, 0, 0])
    side /= np.linalg.norm(side)
    face = np.cross(side, d)
    def shape(V):
        V = V.copy()
        t = (V[:, 2] + 1) / 2
        w = np.sqrt(np.clip(t, 0, 1)) * (1 - t ** 1.6) * 1.6
        V[:, 0] *= w; V[:, 1] *= w
        return V
    V, F = ell((0, 0, 0), (width, thick, length / 2), deform=shape, sub=2)
    return V @ np.stack([side, face, d], axis=1).T + np.array(base, float) + d * length / 2, F


def lumpy(n, m, amp):
    """A deform that raises n by m bumps on a sphere: a tree's crown, a bush, a cloud of fur."""
    def f(V):
        th = np.arctan2(V[:, 1], V[:, 0]); ph = np.arccos(np.clip(V[:, 2], -1, 1))
        return V * (1 + amp * np.abs(np.sin(n * th) * np.sin(m * ph)))[:, None]
    return f


def polygon(pts):
    """A decal's outline from a polygon in u, v, star-shaped about the middle: a patch with corners and points."""
    pts = np.array(pts, float)
    def r(th):
        d = np.array([math.cos(th), math.sin(th)])
        best = 9.0
        for a, b in zip(pts, np.roll(pts, -1, axis=0)):
            e = b - a
            m = np.array([[d[0], -e[0]], [d[1], -e[1]]])
            if abs(np.linalg.det(m)) < 1e-9:
                continue
            t, s = np.linalg.solve(m, a)
            if t > 0 and -1e-6 <= s <= 1 + 1e-6:
                best = min(best, t)
        return best
    return r


EYE_STATES = ("Open", "Shut", "Squeeze", "Fierce", "Smile")


def eye_look(state, open_look, lid, ink, line=0.14):
    """
    An eye's colour function (u outward, v up, each -1..1) in one of the game's states, from the open eye's: shut is
    the lid with a line curving down, a smile the lid with a line curving up, a squeeze two lines meeting at the
    inner corner, fierce the open eye with the lid slanting down over it toward the inner corner. lid and ink are
    linear colours.
    """
    def look(u, v):
        if state == "Open":
            return open_look(u, v)
        if state == "Fierce":
            c = open_look(u, v)
            edge = 0.2 + 0.5 * u
            c[v > edge] = lid
            c[np.abs(v - edge) < line] = ink
            return c
        c = np.tile(lid, (len(u), 1))
        wide = np.abs(u) < 0.82
        if state == "Shut":
            c[wide & (np.abs(v - (-0.05 - 0.3 * (1 - u * u))) < line)] = ink
        elif state == "Smile":
            c[wide & (np.abs(v - (-0.25 + 0.42 * (1 - u * u))) < line)] = ink
        else:
            c[wide & (np.abs(np.abs(v) - 0.42 * (u + 0.82) / 1.64) < line)] = ink
        return c
    return look


def facets(n, amount, seed, keep_front=None, depth=(0.9, 1.02)):
    """
    A deform that cuts a sphere into a rough stone: n flat faces (planes at random turns), mixed with the round by
    amount. keep_front leaves the faces whose normals point at the front (-Y) out, so a face there stays smooth.
    The remesh rounds weak facets off: depth of 0.7 to 0.93 and sub=4 keep them.
    """
    rs = np.random.RandomState(seed)
    N = rs.normal(size=(n, 3)); N /= np.linalg.norm(N, axis=1, keepdims=True)
    if keep_front is not None:
        N = N[N[:, 1] > -keep_front]
    d = depth[0] + (depth[1] - depth[0]) * rs.rand(len(N))
    def f(V):
        proj = (V @ N.T) / d[None]
        r = np.minimum(1 / np.maximum(proj.max(1), 0.6), 1.08)
        return V * (1 - amount + amount * r)[:, None]
    return f


def boxy(n):
    """A deform that squares a sphere up: 2 leaves it round, more makes it a rounded box."""
    def f(V):
        return V / (np.abs(V) ** n).sum(1, keepdims=True) ** (1 / n)
    return f


def tri(t):
    """A triangle wave of period 1 between -1 and 1."""
    return 2 * np.abs(2 * (t - np.floor(t + 0.5))) - 1


def unit(x, y, z):
    d = np.array([x, y, z], float)
    return d / np.linalg.norm(d)


def args():
    a = sys.argv[sys.argv.index("--") + 1:]
    return a[0], a[1]


# --- the kit session's (plan 48): what every batch's scripts had come to copy from one another ---------------------
# Every shape here that is a closed piece ends by asking its own signed volume and turning its faces if they came out
# inside out, so it is wound outward whatever frame it was handed and under add(mirror=True).

def volume(V, F):
    """The signed volume a closed piece's faces enclose: below nought, the piece is wound inside out."""
    V = np.asarray(V, float)
    if len(V) == 0 or len(F) == 0:
        return 0.0
    V = V - V.mean(axis=0)
    a, b, c = [], [], []
    for f in F:
        for i in range(1, len(f) - 1):
            a.append(f[0]); b.append(f[i]); c.append(f[i + 1])
    return float((V[a] * np.cross(V[b], V[c])).sum() / 6)


def winding(V, F):
    """
    What is wrong with the way a loose piece's faces are wound, or None. The points are welded by their places first
    (a hard-edged plate keeps its rim's points twice), then each closed shell is asked its signed volume. A piece
    that is open somewhere (a single sheet of faces) can't be told and is passed.
    """
    V = np.asarray(V, float)
    if len(V) == 0 or len(F) == 0:
        return None
    _, ids = np.unique(np.round(V / 1e-6).astype(np.int64), axis=0, return_inverse=True)
    ids = np.asarray(ids).ravel()
    shell = list(range(int(ids.max()) + 1))
    def find(i):
        while shell[i] != i:
            shell[i] = shell[shell[i]]
            i = shell[i]
        return i
    edges, faces = {}, []
    for f in F:
        g = [int(ids[i]) for i in f]
        g = [g[i] for i in range(len(g)) if g[i] != g[i - 1]]
        if len(g) < 3:
            continue
        faces.append((f, g[0]))
        for p, q in zip(g, g[1:] + g[:1]):
            edges[(p, q)] = edges.get((p, q), 0) + 1
            shell[find(p)] = find(q)
    # Per shell: is it closed (every edge walked once each way), and are its faces wound alike
    opened, mixed = set(), set()
    for (p, q), n in edges.items():
        back = edges.get((q, p), 0)
        if n == 2 and back == 0:
            mixed.add(find(p))           # two faces walk the edge the same way: one of them is turned over
        elif n != 1 or back != 1:
            opened.add(find(p))
    if mixed - opened:
        return "faces against each other"
    middle = V.mean(axis=0)
    sums = {}
    for f, first in faces:
        s = find(first)
        if s in opened or s in mixed:
            continue
        P = V[f] - middle
        sums[s] = sums.get(s, 0.0) + sum(float(np.dot(P[0], np.cross(P[i], P[i + 1]))) for i in range(1, len(f) - 1))
    bad = [s for s, v in sums.items() if v < -1e-12]
    if not bad:
        return None
    return "inside out" if len(bad) == len(sums) else "a part inside out"


def outward(shape):
    """A closed shape with its faces turned outward, whichever way they came."""
    V, F = shape
    return (V, [f[::-1] for f in F]) if volume(V, F) < 0 else (V, F)


def axes(d):
    """Two directions square to d and to each other, right-handed with it (a, b, d): a frame round an axis."""
    d = np.array(d, float); d /= np.linalg.norm(d)
    a = np.cross(d, (0, 0, 1.0))
    if np.linalg.norm(a) < 1e-3:
        a = np.array([1.0, 0, 0])
    a /= np.linalg.norm(a)
    return a, np.cross(d, a)


def hull(points, merge=3.0):
    """
    Points made into a solid with flat faces and hard edges: their convex hull, faces within merge degrees of one
    plane made one, each face with points of its own (so it is shaded flat in the game with no more said). A plate of
    rock or armour, a blade, a claw, a gem, a box: a loose piece (fused, the remesh rounds it off).
    """
    bm = bmesh.new()
    for v in np.asarray(points, float).tolist():
        bm.verts.new(v)
    h = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    spare = [g for g in h["geom_interior"] + h["geom_unused"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.delete(bm, geom=list(dict.fromkeys(spare)), context="VERTS")
    if merge:
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(merge), verts=bm.verts[:], edges=bm.edges[:])
    bm.verts.index_update()
    P = np.array([v.co[:] for v in bm.verts])
    faces = [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    V, F = [], []
    for f in faces:
        F.append(list(range(len(V), len(V) + len(f))))
        V.extend(P[f])
    return outward((np.array(V), F))


def earclip(p):
    """A polygon's triangles (indices into p, an N x 2 outline walked counter-clockwise; it may be concave)."""
    idx = list(range(len(p)))
    tris = []
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    guard = 0
    while len(idx) > 3 and guard < 100000:
        guard += 1
        m = len(idx)
        cut = False
        for i in range(m):
            a, b, c = idx[i - 1], idx[i], idx[(i + 1) % m]
            if cross(p[a], p[b], p[c]) <= 1e-12:
                continue
            ok = True
            for j in idx:
                if j in (a, b, c):
                    continue
                q = p[j]
                if cross(p[a], p[b], q) >= 0 and cross(p[b], p[c], q) >= 0 and cross(p[c], p[a], q) >= 0:
                    ok = False
                    break
            if ok:
                tris.append((a, b, c)); idx.pop(i); cut = True
                break
        if not cut:
            tris.append((idx[-1], idx[0], idx[1])); idx.pop(0)
    tris.append(tuple(idx))
    return tris


def slab(outline, origin, ex, ez, thick):
    """
    A flat plate with hard edges: an outline of (a, b) points (any polygon that doesn't cross itself, walked either
    way) in the plane through origin of ex and ez, thick across it. A wing, a fin, a bolt, a diamond, a heart: a loose
    piece. It is stiff: nothing can be laid on it after it is bent (a sheet is for that).
    """
    ex = np.array(ex, float); ex /= np.linalg.norm(ex)
    ez = np.array(ez, float); ez = ez - ex * (ez @ ex); ez /= np.linalg.norm(ez)
    n = np.cross(ex, ez)
    p = np.array(outline, float)
    if (p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum() < 0:
        p = p[::-1]
    W = np.array(origin, float) + p[:, :1] * ex + p[:, 1:] * ez
    m = len(p)
    front, back = W + n * thick / 2, W - n * thick / 2
    F = []
    for a, b, c in earclip(p):
        F.append([a, b, c]); F.append([m + c, m + b, m + a])
    rim = []
    for i in range(m):
        j = (i + 1) % m
        rim.extend([front[i], back[i], back[j], front[j]])
        F.append([2 * m + 4 * i + q for q in range(4)])
    return outward((np.vstack([front, back, np.array(rim)]), F))


def ring_band(c, axis, radius, length, thick=0.006, nu=73):
    """
    A loose band round a limb, a tail or a body (a stripe that keeps its edges at any size, where paint steps):
    centred on c, length long along axis, radius its middle's distance from the axis, a number or a function of v
    (0..1 along the band) for a part that tapers. Its seam is turned to the back. Set the radius some 0.004 over the
    part's own.
    """
    a = np.array(axis, float); a /= np.linalg.norm(a)
    ref = np.array([0, 0, 1.0]) if abs(a[2]) < 0.9 else np.array([0, 1.0, 0])
    e1 = np.cross(a, ref); e1 /= np.linalg.norm(e1)
    e2 = np.cross(a, e1)
    behind = np.array([0, 1.0, 0]) - a * a[1]
    phase = math.atan2(np.dot(behind, e2), np.dot(behind, e1)) if np.linalg.norm(behind) > 1e-6 else 0.0
    c = np.array(c, float)
    def at(u, v):
        th = phase + 2 * math.pi * u
        r = radius(v) if callable(radius) else np.full_like(v, float(radius))
        off = (v - 0.5) * length
        return (c[None, None, :] + a[None, None, :] * off[..., None]
                + r[..., None] * (np.cos(th)[..., None] * e1[None, None, :] + np.sin(th)[..., None] * e2[None, None, :]))
    return outward(sheet(at, nu, 3, thick))


def lathe(c, d, profile, seg=40):
    """
    A closed solid of turning with the edges its profile has: profile is (radius, distance along d from c) from the
    axis round to the axis again (a radius of nought is a point on the axis). A barrel with its bore, a drum, a
    stone's base, a screw's head: a loose piece.
    """
    a, b = axes(d)
    d = np.array(d, float); d /= np.linalg.norm(d)
    c = np.array(c, float)
    V, rows = [], []
    ang = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    for r, s in profile:
        if r < 1e-9:
            rows.append([len(V)]); V.append(c + d * s)
        else:
            rows.append(list(range(len(V), len(V) + seg)))
            V.extend(c + d * s + r * (math.cos(t) * a + math.sin(t) * b) for t in ang)
    F = []
    for r0, r1 in zip(rows, rows[1:]):
        for j in range(seg):
            if len(r0) == 1 and len(r1) == 1:
                continue
            if len(r0) == 1:
                F.append([r0[0], r1[(j + 1) % seg], r1[j]])
            elif len(r1) == 1:
                F.append([r0[j], r0[(j + 1) % seg], r1[0]])
            else:
                F.append([r0[j], r0[(j + 1) % seg], r1[(j + 1) % seg], r1[j]])
    return outward((np.array(V), F))


_SIBLINGS = None


def share_siblings():
    """
    From here on this build reads each sibling once and hands the same module out again. Read afresh at every asking,
    which is what a sibling is without this, a long line of borrowers (Mega Lucario's thirty-one) is read thousands of
    times over: 6.5 GB and over a minute for what then takes six seconds. A script asks for it only when nothing it
    borrows, however far down, writes into a sibling from outside (`ty.RIB = ...`), which everyone would then see;
    whoever adds it to a script proves the file built is the one built without.
    """
    global _SIBLINGS
    if _SIBLINGS is None: _SIBLINGS = {}


def sibling(name):
    """
    Another sculpt's script as a module ("unown" is sculpts/unown.py), for a form or an evolution that is built by
    the same functions: `u = sibling("unown"); u.unown(src, out, UNOWN_B)`. The script asked for must do its own
    building under `if __name__ == "__main__":`, or it builds itself as it is read.
    """
    if _SIBLINGS is not None and name in _SIBLINGS: return _SIBLINGS[name]
    import importlib.util, os
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sculpts", name + ".py")
    spec = importlib.util.spec_from_file_location("sculpt_" + name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if _SIBLINGS is not None: _SIBLINGS[name] = module
    return module


# --- the second kit session's (plan 48, 2026-11-28): what Carpathia's scripts and the regions' before them each wrote
# again. A new script uses these and writes none of its own; the scripts written before keep theirs.

def board(V):
    """
    How much of the game's board cell a model fills, from its points in the kit's space (N x 3; front -Y, up +Z), as
    the game itself frames a model file (ImportedModels.FromAsset, PokemonStudio.Strip as the harness's `dex` calls
    it): the model is scaled to a height of 1 from its lowest point to its highest, its bounding box's middle is put
    on the cell's middle line (not the model's origin), the cell is 1.3 times the larger of that height and 0.85
    times the larger of its width and length, and it is looked at 10 degrees from above, turned 0.55 radians for the
    front board and 2.6 for the back one. The two cameras stand nearly opposite one another, so both see the same
    diagonal of the footprint: what counts across is the reach along (cos a, sin a) in x and y from the box's middle.
    Returns across and up (the farthest reach sideways and up or down as shares of the half cell: over 1 the board
    cuts the model), the width, length and height, and the box's middle in x and y. None for no points. Held against
    the board's own pixels for Carpathia's 25 forms: across is what is drawn to within the outline's width (0.02 to
    0.03 more is drawn), so 0.9 is the most to build to; up is the rest pose's, and the idle pose draws a standing
    model 0.03 and a hovering one up to 0.13 higher, which a sculptor can do little about (a model as tall as it is
    wide is 0.76 up, more the deeper it is).
    """
    V = np.asarray(V, float).reshape(-1, 3)
    if len(V) == 0:
        return None
    lo, hi = V.min(axis=0), V.max(axis=0)
    width, length, height = (hi - lo).tolist()
    h = height if height > 1e-6 else max(width, length)
    if h <= 1e-6:
        return None
    mid = (lo + hi) / 2
    x, z, y = (V[:, 0] - mid[0]) / h, -(V[:, 1] - mid[1]) / h, (V[:, 2] - lo[2]) / h      # the game's x, z and y
    top = float(y.max())
    half = 0.65 * max(top, 0.85 * max(width, length) / h)
    pitch = math.radians(10.0)
    across = up = 0.0
    for yaw in (-0.55, 2.6):
        c, s = math.cos(yaw), math.sin(yaw)
        sx, sz = x * c + z * s, -x * s + z * c
        sy = (y - 0.5 * top) * math.cos(pitch) - sz * math.sin(pitch)
        across = max(across, float(np.abs(sx).max()) / half)
        up = max(up, float(np.abs(sy).max()) / half)
    return dict(across=across, up=up, width=width, length=length, height=height, middle=(float(mid[0]), float(mid[1])))


def on_ell(c, r, d, lift=0.0):
    """
    The point of an ellipsoid (centre c, radii r, unturned) along the direction d from its centre, and its outward
    normal there: where a part sits on a body, where a decal is laid and along what. lift moves the point out along
    the normal (a loose piece laid on a fused one stands some 0.004 off it).
    """
    d = unit(*d)
    c, r = np.array(c, float), np.array(r, float)
    p = c + d / math.sqrt(((d / r) ** 2).sum())
    n = (p - c) / r ** 2
    n = n / np.linalg.norm(n)
    return (p + n * lift, n) if lift else (p, n)


def spread(n, turn=0.0):
    """n directions spread evenly over the sphere (N x 3, from the top down): where puffs, studs or tufts go."""
    i = np.arange(n) + 0.5
    z = 1 - 2 * i / n
    th = math.pi * (3 - math.sqrt(5)) * i + turn
    r = np.sqrt(np.clip(1 - z * z, 0, 1))
    return np.stack([r * np.cos(th), r * np.sin(th), z], axis=1)


def spline(pts, per=8, closed=False, n=None):
    """
    Points along the smooth curve through pts (the curve tube() draws): per to a span, the last point included; a
    closed curve comes round to its first point without repeating it. n: that many points evenly by length instead.
    """
    pts = np.array(pts, float)
    k = len(pts)
    if closed:
        ext = np.vstack([pts[-1], pts, pts[0], pts[1]])
        spans = k
    else:
        ext = np.vstack([2 * pts[0] - pts[1], pts, 2 * pts[-1] - pts[-2]])
        spans = k - 1
    P = []
    for i in range(spans):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        for j in range(per):
            t = j / per
            P.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                            + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    if not closed:
        P.append(pts[-1])
    P = np.array(P)
    if n is None:
        return P
    Q = np.vstack([P, P[:1]]) if closed else P
    cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    s = np.linspace(0, cum[-1], n, endpoint=not closed)
    return np.stack([np.interp(s, cum, Q[:, i]) for i in range(3)], axis=1)


def frames(P, closed=False, face=None):
    """
    A frame at each point of a curve that does not twist along it: tangents T, sides A and faces B (N x 3 each, right-
    handed: A x B = T). face: a direction each B is turned toward as nearly as the curve lets it (a ribbon's flat
    side toward a camera); with none the frame is carried along from the first point. A closed curve's frames meet
    at the seam.
    """
    P = np.array(P, float)
    m = len(P)
    if closed:
        T = np.roll(P, -1, axis=0) - np.roll(P, 1, axis=0)
    else:
        T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    A, B = np.empty_like(P), np.empty_like(P)
    if face is not None:
        f = np.array(face, float); f /= np.linalg.norm(f)
        last = None
        for i in range(m):
            a = np.cross(f, T[i])
            if np.linalg.norm(a) < 1e-3:
                a = last if last is not None else axes(T[i])[0]
            a = a - T[i] * np.dot(a, T[i]); a /= np.linalg.norm(a)
            A[i], B[i] = a, np.cross(T[i], a)
            last = a
        return T, A, B
    a = axes(T[0])[0]
    for i in range(m):
        a = a - T[i] * np.dot(a, T[i]); a /= np.linalg.norm(a)
        A[i] = a
    if closed and m > 2:
        # What the frame has turned by on its way round is shared out evenly, so the seam shows no step
        a = A[-1] - T[0] * np.dot(A[-1], T[0]); a /= np.linalg.norm(a)
        b0 = np.cross(T[0], A[0])
        off = math.atan2(np.dot(a, b0), np.dot(a, A[0]))
        for i in range(m):
            w = -off * i / m
            A[i] = A[i] * math.cos(w) + np.cross(T[i], A[i]) * math.sin(w)
    for i in range(m):
        B[i] = np.cross(T[i], A[i])
    return T, A, B


def _along(values, m, closed=False):
    """A value given once or at each of a curve's points, at each of m stations along it."""
    v = np.atleast_1d(np.array(values, float))
    if len(v) == 1:
        return np.full(m, float(v[0]))
    if closed:
        v = np.concatenate([v, v[:1]])
        return np.interp(np.linspace(0, len(v) - 1, m, endpoint=False), np.arange(len(v)), v)
    return np.interp(np.linspace(0, len(v) - 1, m), np.arange(len(v)), v)


def loop(pts, radius, seg=12, per=8):
    """
    A closed round tube through points: a ring that follows a surface (a rim round a face, a collar, a hoop on a
    dish), a bangle, a link. radius: one number, or one at each point. A loose piece, or fused.
    """
    P = spline(pts, per=per, closed=True)
    m = len(P)
    R = _along(radius, m, closed=True)
    T, A, B = frames(P, closed=True)
    ang = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    V = np.array([P[i] + R[i] * (math.cos(t) * A[i] + math.sin(t) * B[i]) for i in range(m) for t in ang])
    F = [[i * seg + j, i * seg + (j + 1) % seg, ((i + 1) % m) * seg + (j + 1) % seg, ((i + 1) % m) * seg + j]
         for i in range(m) for j in range(seg)]
    return outward((V, F))


def torus(c, d, R, r, seg=48, rseg=12):
    """A ring: its middle circle R from the axis d through c, its tube r thick (a rolled lip, a ring, a tyre)."""
    a, b = axes(d)
    c = np.array(c, float)
    return loop([c + R * (math.cos(t) * a + math.sin(t) * b) for t in np.linspace(0, 2 * math.pi, seg, endpoint=False)],
                r, seg=rseg, per=1)


def ribbon(pts, widths, thick=0.008, face=None, twist=None, per=8):
    """
    A flat strip with hard edges along the smooth curve through pts: a ribbon, a streamer, a strap, a plume, a tongue
    of cloth. widths: its width at each point (one number for an even strip; nought at an end makes a point).
    face: the direction its flat side is turned toward all along (the front camera's, (0.52, -0.85, 0.17), shows it
    broad to both boards); with none it is carried along the curve without twisting. twist: degrees it is turned
    about its own line at each point (a curl, a flutter), on top of that. A loose piece; thick 0.008 at least.
    """
    P = spline(pts, per=per)
    m = len(P)
    Wd = np.maximum(_along(widths, m), 2e-4)
    T, A, B = frames(P, face=face)
    if twist is not None:
        for i, w in enumerate(np.radians(_along(twist, m))):
            A[i], B[i] = A[i] * math.cos(w) + B[i] * math.sin(w), B[i] * math.cos(w) - A[i] * math.sin(w)
    h = thick / 2
    lt, rt = P - A * (Wd / 2)[:, None] + B * h, P + A * (Wd / 2)[:, None] + B * h
    lb, rb = lt - B * thick, rt - B * thick
    V, F = [], []
    def quad(a, b, c, d):
        F.append(list(range(len(V), len(V) + 4))); V.extend([a, b, c, d])
    for i in range(m - 1):
        quad(lt[i], rt[i], rt[i + 1], lt[i + 1])            # the face
        quad(rb[i], lb[i], lb[i + 1], rb[i + 1])            # the back
        quad(rt[i], rb[i], rb[i + 1], rt[i + 1])            # the two edges
        quad(lb[i], lt[i], lt[i + 1], lb[i + 1])
    quad(rt[0], lt[0], lb[0], rb[0])                        # the two ends
    quad(lt[-1], rt[-1], rb[-1], lb[-1])
    return outward((np.array(V), F))


def cord(pts, radius, strands=2, turns=6.0, seg=8, per=8):
    """
    A twisted cord along the smooth curve through pts: strands tubes wound round one another, turns whole turns from
    end to end. Returns one shape a strand, since each takes its own colour (a red and white cord: add each under
    its own name); three strands read as a braid at the game's size. radius: the cord's own (half its thickness),
    one number or one at each point. Loose pieces; a cord under 0.012 in radius is lost in the game.
    """
    P = spline(pts, per=per)
    m = len(P)
    cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    k = max(int(round(turns * 10)), 8) + 1
    s = np.linspace(0, cum[-1], k)
    Q = np.stack([np.interp(s, cum, P[:, i]) for i in range(3)], axis=1)
    R = np.interp(s, cum, _along(radius, m))
    T, A, B = frames(Q)
    out = []
    for j in range(strands):
        ph = 2 * math.pi * (turns * s / cum[-1] + j / strands)
        line = Q + (R * 0.5)[:, None] * (np.cos(ph)[:, None] * A + np.sin(ph)[:, None] * B)
        out.append(tube(line, R * 0.58, seg=seg, per=2))
    return out


def scroll(c, normal, up, r0, r1, turns, radius, hand=1):
    """
    A flat spiral of tube in the plane square to normal: an iron curl, a fern's crozier, a carved spiral standing
    proud, a snail's line. It starts r0 from c toward up and winds out to r1 over turns (hand: 1 or -1, which way).
    radius: the tube's, a number or (at its heart, at its end). Leave daylight between the turns: (r1 - r0) / turns
    at least three times the tube's radius, or the game fills the spiral in.
    """
    n = np.array(normal, float); n /= np.linalg.norm(n)
    u = np.array(up, float); u = u - n * np.dot(u, n); u /= np.linalg.norm(u)
    w = np.cross(n, u) * hand
    k = max(int(turns * 14), 6) + 1
    t = np.linspace(0, 1, k)
    th = 2 * math.pi * turns * t
    r = r0 + (r1 - r0) * t
    c = np.array(c, float)
    P = c + r[:, None] * (np.cos(th)[:, None] * u + np.sin(th)[:, None] * w)
    rad = np.atleast_1d(np.array(radius, float))
    R = np.full(k, rad[0]) if len(rad) == 1 else rad[0] + (rad[1] - rad[0]) * t
    return tube(P, R, seg=10, per=2)


def flame(base, d, length, width, thick=0.02, lean=0.3, face=(0.52, -0.85, 0.17), n=9):
    """
    A tongue of flame as a flat pointed plate: from base along d, length long and width at its widest (a third of the
    way up), its tip flicked aside by lean of its length (below nought, the other way). face: the direction its flat
    side looks (the front camera's by default: a flame edge-on is a line). A loose piece, with glow=; a smaller one
    of a paler colour laid 0.004 nearer the camera is its heart.
    """
    d = np.array(d, float); d /= np.linalg.norm(d)
    f = np.array(face, float); f = f - d * np.dot(f, d)
    if np.linalg.norm(f) < 1e-6:
        f = axes(d)[0]
    f /= np.linalg.norm(f)
    side = np.cross(d, f)
    t = np.linspace(0, 1, n)
    half = (width / 2) * np.sin(np.pi * t ** 0.62) ** 0.9
    mid = lean * length * t ** 2.2
    outline = [(mid[i] + half[i], t[i] * length) for i in range(n)] + [(mid[i] - half[i], t[i] * length) for i in range(n - 2, 0, -1)]
    return slab(outline, base, side, d, thick)


MAX_RED = "#C81E48"


def max_cloud(pts, size, tail=0.5, seg=12):
    """
    A wisp of Gigantamax cloud along the smooth curve through pts: a chain of round puffs run together, the first
    (at pts[0]) the largest, size in radius, and the last tail of it. One loose piece: add it with fuse=False, the
    colour MAX_RED and glow=MAX_RED, on the bone of the part it hangs about. Bold or lost: the pictures draw them
    thin, and at the game's size a wisp wants a size of 0.04 to 0.055 of the model's height and five to eight puffs
    (a path 6 to 10 sizes long). It trails in the open air beside or behind a part, a puff's width clear of it, and
    never lies on the body or across the face (it then reads as a collar). Keep it inside the body's footprint and
    under its highest point, or it sets the board's cell and the body is drawn smaller for it.
    """
    P = spline(pts, per=8)
    cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    L = float(cum[-1])
    mids, s = [], 0.0
    while s <= L:
        mids.append(s)
        s += 1.8 * size * (1 - (1 - tail) * s / L)
    mids = np.array(mids)
    if len(mids) > 1:
        mids *= L / mids[-1]
    rads = size * (1 - (1 - tail) * mids / L)
    t = np.linspace(0, L, 8 * (len(mids) - 1) + 1 if len(mids) > 1 else 2)
    R = np.sqrt(np.maximum(rads[None, :] ** 2 - (t[:, None] - mids[None, :]) ** 2, 0)).max(axis=1)
    R = np.maximum(R, 0.4 * size * (1 - (1 - tail) * t / L))
    Q = np.stack([np.interp(t, cum, P[:, i]) for i in range(3)], axis=1)
    return tube(Q, R, seg=seg, per=1)


def max_clouds(c, R, size, n=3, sweep=80.0, axis=(0, 0, 1), turn=0.0, arc=360.0, rise=0.3, tail=0.5):
    """
    The wisps of Gigantamax cloud that circle a head, a horn or a tail's tip: n of them evenly round the axis through
    c, each an arc R out that sweeps sweep degrees, climbs rise of R along the axis and wavers a little, its largest
    puff leading. Angles are in degrees about the axis; about an upright one, 0 is +X and 90 is +Y (behind a model
    that faces -Y). The wisps begin at turn, turn + arc / n, ... (arc 360: evenly all round) and each runs back from
    its beginning by sweep, so together they lie from turn - sweep to turn + arc (n - 1) / n. Returns a list of
    max_cloud shapes (add each loose, MAX_RED, glowing). Three about a head is the pictures' usual, R at 1.6 to 2 of
    the head's own radius, and with n=3, arc=270, turn=35 the face (at 270) is left clear.
    """
    w = np.array(axis, float); w /= np.linalg.norm(w)
    u, v = axes(w)[:2]
    c = np.array(c, float)
    out = []
    for i in range(n):
        a0 = math.radians(turn + (360.0 if arc >= 360 else arc) * i / n)
        f = np.linspace(0, 1, 9)
        a = a0 - math.radians(sweep) * f
        r = R * (1 + 0.07 * np.sin(2 * math.pi * 1.5 * f))
        pts = c + r[:, None] * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * v) + (R * rise * (0.5 - f))[:, None] * w
        out.append(max_cloud(pts, size, tail=tail))
    return out


def variant(base, function, src, out, recolor=None, skip=(), own=None, args=(), **kwargs):
    """
    A form that is its base in other colours, with parts left out and parts of its own (a season's coat, a flower's
    colour, a memory disc, a cream and its sweet): builds the script `base`'s model by its own `function(src, out,
    *args, **kwargs)` through a kit that swaps colours. The base's script is not touched and builds as ever.
    function=None: the base has no build function (it builds as it is read, or in the lines under its
    `if __name__ == "__main__":`), and is run whole as it stands, on the src and out of this run's own command line.
    recolor: {old: new}, both as the base writes its colours ("#E8A0B4"): every part, glow, paint and patch of an old
    colour takes the new one, and a patch whose colour is worked out point by point has each point of an old colour
    swapped (an eye's iris, a band of a painted patch). skip: names of the base's parts to leave out (a name ending
    in * leaves out every part whose name begins so; a mirrored part goes by the name it was added under). own(k):
    adds the form's own parts, in the base's space and on its bones, just before the body is built. With no recolor,
    skip or own it builds the base itself, to the byte.
    """
    plain = Kit
    lin = lambda c: srgb(c) if isinstance(c, str) else np.array(c, float)
    table = [(lin(a), b) for a, b in (recolor or {}).items()]

    def swap(color):
        if color is None:
            return None
        c = lin(color)
        for a, b in table:
            if np.abs(c - a).max() < 2e-3:
                return b if isinstance(color, str) and isinstance(b, str) else lin(b)
        return color

    def swap_all(C):
        C = np.array(C, float)
        if C.ndim != 2 or not table:
            return C
        new = C.copy()
        for a, b in table:
            new[np.abs(C[:, :3] - a).max(axis=1) < 2e-3, :3] = lin(b)
        return new

    def left_out(name):
        return any(name == s or (s.endswith("*") and name.startswith(s[:-1])) for s in skip)

    class Variant(plain):
        def add(self, name, shape, color, bone, fuse=True, mirror=False, glow=None, surface=None, carve=False):
            if getattr(self, "raw", False):
                return plain.add(self, name, shape, color, bone, fuse=fuse, mirror=mirror, glow=glow, surface=surface, carve=carve)
            if left_out(name):
                return
            plain.add(self, name, shape, swap(color), bone, fuse=fuse, mirror=mirror, glow=swap(glow), surface=surface, carve=carve)

        def paint(self, mask, color, on=None):
            plain.paint(self, mask, color if getattr(self, "raw", False) else swap(color), on=on)

        def decal(self, center, normal, half, color, **kw):
            if not getattr(self, "raw", False):
                color = (lambda u, v, f=color: swap_all(f(u, v))) if callable(color) else swap(color)
            plain.decal(self, center, normal, half, color, **kw)

        def build(self, *a, **kw):
            if kw.get("name") is None and len(a) < 5 and not getattr(self, "laid", False):
                self.laid = True
                if own:
                    self.raw = True
                    own(self)
                    self.raw = False
            return plain.build(self, *a, **kw)

    if function is not None:
        module = sibling(base)
        module.Kit = Variant
        return getattr(module, function)(src, out, *args, **kwargs)
    # The base run whole as the script it is: it takes its Kit from this module as it is read
    import os, runpy, sys
    me = sys.modules[__name__]
    me.Kit = Variant
    try:
        runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sculpts", base + ".py"), run_name="__main__")
    finally:
        me.Kit = plain
