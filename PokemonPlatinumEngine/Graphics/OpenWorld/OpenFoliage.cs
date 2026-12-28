using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// The open world's trees and grass (plan 32 · OW9; style guide, "Open world", "Trees" and "Grass"; decision 15): the
/// battle's soft pines and round trees, three shapes of each, every tree nearer the camera than
/// <see cref="TreeMeshReach"/> drawn as its mesh by a transform each (one draw a shape, <c>DrawMeshInstanced</c>, near ones
/// first) and cast into the shadow maps, and every tree beyond it, the map's and the far land's, drawn as an impostor:
/// a card the program turns to the camera, showing the one of its eight views baked once (<see cref="BakeImpostors"/>)
/// nearest the camera's side of it. The map's own impostors stand in one mesh made when the map is, and the program
/// hides those nearer than the reach. The grass's tufts (<see cref="OpenGrass"/>) of the chunks on the card are drawn
/// by a transform each within <see cref="OpenGrass.Reach"/> of the player, parting round whoever walks through them.
/// Every load through <see cref="Gpu"/>, under <c>opentree</c>.
/// </summary>
internal sealed class OpenFoliage
{
    /// <summary>Nearer the camera than this a tree is its mesh, past it its impostor, in metres (the plan's 120 m; decision 15 would bring it to 70 if the floor asks).</summary>
    public const float TreeMeshReach = 120f;

    /// <summary>The wild land's woods (<see cref="OpenWoods"/>) are their meshes only this near: they stand behind and above everything come to, and a slope of them would cost the frame what a grove does.</summary>
    public const float WoodMeshReach = 58f;

    /// <summary>A tree of size one stands this much taller than the battle's soft tree, which was made for the chibi's scale.</summary>
    public const float TreeScale = 1.5f;

    /// <summary>An impostor's view, in texels, and the atlas's views across.</summary>
    public const int ViewWidth = 128, ViewHeight = 160, Views = 8;

    /// <summary>The atlas's rows: the pines' three shapes, the round trees', then the kinds the regions grow (<see cref="OpenTreeShape"/>).</summary>
    public const int Rows = (int)OpenTreeShape.SnowPine + 1;

    private readonly Mesh[] trees = new Mesh[Rows];
    private readonly int[] treeTriangles = new int[Rows];
    private readonly Mesh[] tufts = new Mesh[OpenGrass.Looks];
    private readonly Mesh[] clutter = new Mesh[OpenClutter.Kinds];
    private readonly List<(float D, Matrix4x4 M)>[] strewn = new List<(float, Matrix4x4)>[OpenClutter.Kinds];
    private readonly Mesh[] balloons = new Mesh[OpenTreeArt.Balloons];
    private readonly List<Matrix4x4>[] aloft = { new(), new(), new(), new() };
    private Material instanced, instancedDepth, impostor, leaves, leavesDepth;
    private Texture2D sheet;
    private Texture2D atlas;
    private bool loaded, baked;

    // Each row's frame: the view's height and width in metres at size one (as the bake framed it)
    private readonly (float Height, float Width)[] frames = new (float, float)[Rows];

    // The map's trees, their feet found, and the impostors of them and of the far land
    private OpenMap? map;
    private readonly List<(Vector3 Foot, float Scale, float Yaw, int Row)> placed = new(), woods = new();
    private Mesh mapImpostors, woodImpostors, farImpostors;
    private bool mapImpostorsLoaded, woodImpostorsLoaded, farImpostorsLoaded;

    // A frame's near trees and tufts, a list of transforms a shape
    private readonly List<(float D, Matrix4x4 M)>[] near = new List<(float, Matrix4x4)>[Rows];
    private readonly List<Matrix4x4>[] grass = new List<Matrix4x4>[OpenGrass.Looks];
    private Matrix4x4[] buffer = new Matrix4x4[256];

    // What the last frame drew, for the harness
    public int NearTrees { get; private set; }
    public int NearTreeTriangles { get; private set; }
    public int FarTrees { get; private set; }
    public int Tufts { get; private set; }
    public int Clutter { get; private set; }

    /// <summary>What of a frame's strewn things gives light under rock, with its distance from the eye (<see cref="OpenCaves.Choose"/>).</summary>
    public List<(float Distance, CaveLight Light)> Lights { get; } = new();
    public int MapTrees => placed.Count;
    public int WoodTrees => woods.Count;
    private int nearWoods;

    /// <summary>The impostors' atlas as baked, for the harness to write out and look at.</summary>
    public PixelCanvas? Atlas { get; private set; }

    public OpenFoliage()
    {
        for (int i = 0; i < Rows; i++) near[i] = new();
        for (int i = 0; i < OpenGrass.Looks; i++) grass[i] = new();
        for (int i = 0; i < OpenClutter.Kinds; i++) strewn[i] = new();
    }

    // The season the trees' and tufts' meshes and the impostors were made for (plan 46 · CP16): null, the open world's own
    private Core.Season? season;

    /// <summary>The season the trees and tufts are drawn in now (null: the open world's own, no season or spring).</summary>
    public Core.Season? Season => season;

    /// <summary>
    /// The meshes and materials, made the first time (the window's thread); and (plan 46 · CP16) the trees' and tufts'
    /// meshes made again, and the impostors baked again, when the season wanted is another's (spring is no season's).
    /// </summary>
    public void Ensure(OpenShaders shaders, Core.Season? wanted = null)
    {
        if (OpenSeasonLook.IsOwn(wanted)) wanted = null;
        if (loaded && wanted != season)
        {
            foreach (var m in trees) Gpu.Unload(m);
            foreach (var m in tufts) Gpu.Unload(m);
            foreach (var m in clutter) Gpu.Unload(m);
            foreach (var m in balloons) Gpu.Unload(m);
            season = wanted;
            MakeMeshes();
            if (baked)
            {
                Gpu.Unload(atlas);
                unsafe { Raylib.MemFree(impostor.Maps); }
                baked = false;
            }
        }
        if (loaded) return;
        season = wanted;
        // The trees' sheet: leaves, needles and bark, smooth at any size, what is cut out cut by its alpha
        sheet = OpenTreeArt.PaintSheet().ToTexture(1, "opentree");
        Raylib.GenTextureMipmaps(ref sheet);
        Raylib.SetTextureWrap(sheet, TextureWrap.Clamp);
        Raylib.SetTextureFilter(sheet, TextureFilter.Trilinear);
        MakeMeshes();
        instanced = RenderContext.MaterialFor(shaders.Instanced, SceneTextures.White);
        leaves = RenderContext.MaterialFor(shaders.Instanced, sheet);
        leavesDepth = RenderContext.MaterialFor(shaders.InstancedDepth, sheet);
        instancedDepth = RenderContext.MaterialFor(shaders.InstancedDepth, SceneTextures.White);
        loaded = true;
    }

    /// <summary>The trees' shapes and the tufts' in the season's look (the open world's own where there is none).</summary>
    private void MakeMeshes()
    {
        var look = OpenSeasonLook.For(season);
        for (int row = 0; row < Rows; row++)
        {
            var b = TreeOf(row, season);
            treeTriangles[row] = b.VertexCount / 3;
            trees[row] = b.Upload("opentree");
        }
        for (int v = 0; v < OpenGrass.Looks; v++)
        {
            var b = new MeshBuilder();
            var (root, tip) = look.TuftOf(v % OpenGrass.Variants);
            // (no flowers in a season without them: the flowered tuft is the plain one)
            OpenTreeArt.Tuft(b, 11 + v * 7, root, tip, flower: look.Flowers ? v / OpenGrass.Variants - 1 : -1);
            tufts[v] = b.Upload("opentree");
        }
        for (int k = 0; k < OpenTreeArt.Balloons; k++) balloons[k] = OpenTreeArt.Balloon(k).Upload("opentree");
        for (int k = 0; k < OpenClutter.Kinds; k++) clutter[k] = OpenTreeArt.Clutter((OpenClutterKind)k, look).Upload("opentree");
    }

    /// <summary>A tree's shape of a row, standing at the origin, in a season's look.</summary>
    private static MeshBuilder TreeOf(int row, Core.Season? season = null) =>
        OpenTreeArt.Tree((OpenTreeShape)row, season == null ? null : OpenSeasonLook.For(season));

    /// <summary>
    /// The eight views of each shape into the atlas, once (outside any texture mode): each shape lit from above and a
    /// little toward the camera, framed whole, as the gate's prototype baked them. The field's world program draws them.
    /// </summary>
    public void BakeImpostors(RenderContext context, OpenShaders shaders)
    {
        if (baked) return;
        var fs = context.Shaders;
        var target = Gpu.Target(ViewWidth, ViewHeight, "opentree");
        var canvas = new PixelCanvas(ViewWidth * Views, ViewHeight * Rows);
        for (int row = 0; row < Rows; row++)
        {
            var batches = new MeshBatches();
            batches.For(sheet).Append(TreeOf(row, season), Matrix4x4.Identity);
            float top = 0, half = 0;
            foreach (var (_, _, _, b) in batches.All)
            {
                var (min, max) = b.Bounds();
                top = MathF.Max(top, max.Y);
                half = MathF.Max(half, MathF.Max(MathF.Max(-min.X, max.X), MathF.Max(-min.Z, max.Z)));
            }
            var meshes = SceneMeshes.Upload(batches, fs);
            float frameH = MathF.Max(top * 1.06f, half * 2.1f * ViewHeight / ViewWidth);
            frames[row] = (frameH, frameH * ViewWidth / ViewHeight);
            for (int k = 0; k < Views; k++)
            {
                float a = k * MathF.PI / 4f;
                var look = new Vector3(0, frameH / 2f, 0);
                var camera = new Camera3D(look + new Vector3(MathF.Sin(a), 0.14f, MathF.Cos(a)) * 40f, look, Vector3.UnitY, frameH, CameraProjection.Orthographic);
                var light = new SceneLighting(Vector3.Normalize(new Vector3(MathF.Sin(a) * 0.35f, 1f, MathF.Cos(a) * 0.35f)),
                    new Vector3(0.3f, 0.3f, 0.28f), new Vector3(0.72f, 0.74f, 0.76f), new Vector3(0.6f, 0.6f, 0.58f));
                Raylib.BeginTextureMode(context.Shadows.Target);
                Raylib.ClearBackground(Color.White);
                Raylib.EndTextureMode();
                Raylib.BeginTextureMode(target);
                Raylib.ClearBackground(new Color(0, 0, 0, 0));
                Rlgl.SetClipPlanes(1.0, 100.0);
                Raylib.BeginMode3D(camera);
                fs.SetStudio();
                fs.SetLighting(Matrix4x4.Identity, light, camera.Position, 1f);
                fs.SetCharacterStyle(shadowStrength: 0f, rimStrength: 0f);
                fs.SetWorldRamp(ArtLook.BattleRamp);
                fs.SetGlow(0f, 0f, Vector3.Zero);
                fs.SetUpright(0f, 0f);
                context.BindShadowMap();
                Rlgl.DisableBackfaceCulling();
                meshes.Draw();
                Rlgl.EnableBackfaceCulling();
                Raylib.EndMode3D();
                Raylib.EndTextureMode();
                context.UnbindShadowMap();
                Rlgl.SetClipPlanes(0.01, 1000.0);
                var image = Raylib.LoadImageFromTexture(target.Texture);
                Raylib.ImageFlipVertical(ref image);
                var frame = PixelCanvas.FromImage(image);
                Raylib.UnloadImage(image);
                canvas.Blit(frame, k * ViewWidth, row * ViewHeight);
            }
            meshes.Unload();
        }
        Gpu.Unload(target);
        atlas = canvas.ToTexture(1, "opentree");
        Raylib.SetTextureWrap(atlas, TextureWrap.Clamp);
        Raylib.GenTextureMipmaps(ref atlas);
        Raylib.SetTextureFilter(atlas, TextureFilter.Trilinear);
        impostor = RenderContext.MaterialFor(shaders.Impostor, atlas);
        Atlas = canvas;
        baked = true;
    }

    /// <summary>
    /// The map's trees, made once a map (the window's thread): each tree's foot found on the ground the capsule
    /// collides with (the highest ground facing up, or the ground nearest a tree's own height), the impostors of all of
    /// them in one mesh, and the far land's trees (<paramref name="far"/>) in another.
    /// </summary>
    public void Use(OpenMap? next, IReadOnlyList<OpenFarTree>? far)
    {
        if (ReferenceEquals(next, map)) return;
        ForgetMap();
        map = next;
        if (next == null) return;
        var ground = next.Ground;
        foreach (var t in next.Trees)
        {
            double x = t.X / (double)OpenPos.PerMetre, z = t.Z / (double)OpenPos.PerMetre;
            var foot = t.Y is { } y
                ? ground.Footing(x, z, y / (double)OpenPos.PerMetre + 3, y / (double)OpenPos.PerMetre - 3)
                : ground.Footing(x, z, 2000, -2000);
            if (foot is not { } f) continue;
            int row = (int)OpenWoodland.Of(next.Name, (float)x, (float)z, t.Kind == OpenTreeKind.Pine, t.Variant, t.Scale, CoverAt(ground, x, f.Y, z));
            // A little into the ground, so no tree stands over a dip of the triangle it is on
            placed.Add((new Vector3((float)x, (float)f.Y - 0.05f, (float)z), t.Scale * TreeScale, t.Yaw / (float)OpenYaw.Turn * MathF.Tau, row));
        }
        if (placed.Count > 0)
        {
            mapImpostors = ImpostorMesh(placed.ConvertAll(p => (p.Foot, p.Scale, p.Row)));
            mapImpostorsLoaded = true;
        }
        foreach (var t in next.Land?.Woods ?? Array.Empty<OpenWildTree>())
        {
            var at = new Vector3(t.X, t.Y, t.Z) / OpenPos.PerMetre;
            int row = (int)OpenWoodland.Of(next.Name, at.X, at.Z, t.Kind == OpenTreeKind.Pine, t.Variant, 1f, CoverAt(ground, at.X, at.Y, at.Z));
            woods.Add((at, t.Scale / 1000f * TreeScale, t.Yaw / (float)OpenYaw.Turn * MathF.Tau, row));
        }
        if (woods.Count > 0)
        {
            woodImpostors = ImpostorMesh(woods.ConvertAll(p => (p.Foot, p.Scale, p.Row)));
            woodImpostorsLoaded = true;
        }
        if (far is { Count: > 0 })
        {
            farImpostors = ImpostorMesh(new List<OpenFarTree>(far).ConvertAll(t => (t.Foot, t.Scale * TreeScale,
                (int)OpenWoodland.Of(next.Name, t.Foot.X, t.Foot.Z, t.Row < OpenTree.Variants, t.Row % OpenTree.Variants, 1f, null))));
            farImpostorsLoaded = true;
        }
    }

    private static OpenCover? CoverAt(OpenGround ground, double x, double y, double z) =>
        ground.CoverUnder(x, z, y + 0.6, y - 0.6);

    /// <summary>The impostors of some trees as one mesh: each a card of two triangles on its foot, its size and row in its normal.</summary>
    private Mesh ImpostorMesh(List<(Vector3 Foot, float Scale, int Row)> list)
    {
        var v = new OpenVertices(list.Count * 6);
        Vector2[] corners = { new(0, 0), new(1, 0), new(1, 1), new(0, 0), new(1, 1), new(0, 1) };
        foreach (var (foot, scale, row) in list)
        {
            var (h, w) = frames[row];
            var size = new Vector3(w * scale, h * scale, row);
            foreach (var c in corners) v.Add(foot, size, c, Color.White);
        }
        var mesh = v.Pack();
        Gpu.Upload(ref mesh, "opentree");
        return mesh;
    }

    /// <summary>
    /// The frame's near trees (within <see cref="TreeMeshReach"/> of the eye, nearest first, a list a shape) and tufts
    /// (within <see cref="OpenGrass.Reach"/> of the player's feet, from the chunks on the card at level 0).
    /// </summary>
    /// <param name="cleared">Where no undergrowth is drawn (round a battle on the land, plan 50 · IP2), or null for everywhere it grows.</param>
    public void Prepare(Vector3 eye, Vector3 feet, IEnumerable<OpenChunkMeshes> chunks, Func<Vector3, bool>? cleared = null)
    {
        foreach (var list in near) list.Clear();
        foreach (var list in grass) list.Clear();
        NearTrees = 0;
        NearTreeTriangles = 0;
        foreach (var (foot, scale, yaw, row) in placed)
        {
            float d = Vector2.Distance(new Vector2(foot.X, foot.Z), new Vector2(eye.X, eye.Z));
            if (d >= TreeMeshReach) continue;
            near[row].Add((d, Matrix4x4.CreateScale(scale) * Matrix4x4.CreateRotationY(yaw) * Matrix4x4.CreateTranslation(foot)));
            NearTrees++;
            NearTreeTriangles += treeTriangles[row];
        }
        nearWoods = 0;
        foreach (var (foot, scale, yaw, row) in woods)
        {
            float d = Vector2.Distance(new Vector2(foot.X, foot.Z), new Vector2(eye.X, eye.Z));
            if (d >= WoodMeshReach) continue;
            near[row].Add((d, Matrix4x4.CreateScale(scale) * Matrix4x4.CreateRotationY(yaw) * Matrix4x4.CreateTranslation(foot)));
            nearWoods++;
            NearTreeTriangles += treeTriangles[row];
        }
        NearTrees += nearWoods;
        foreach (var list in near) list.Sort((a, b) => a.D.CompareTo(b.D));
        Tufts = 0;
        Clutter = 0;
        foreach (var list in strewn) list.Clear();
        Lights.Clear();
        foreach (var chunk in chunks)
        {
            if (chunk.Level == 0 && chunk.Clutter.Count > 0)
            {
                float ex = Math.Clamp(eye.X, chunk.Min.X, chunk.Max.X), ez = Math.Clamp(eye.Z, chunk.Min.Z, chunk.Max.Z);
                if (Vector2.Distance(new Vector2(ex, ez), new Vector2(eye.X, eye.Z)) < OpenClutter.Reach)
                    foreach (var p in chunk.Clutter)
                    {
                        float d = Vector2.Distance(new Vector2(p.At.X, p.At.Z), new Vector2(eye.X, eye.Z)), shown = OpenClutter.Shown(d) * OpenClutter.Aside(p, eye, feet);
                        if (shown <= 0.05f || cleared != null && cleared(p.At)) continue;
                        strewn[(int)p.Kind].Add((d, Matrix4x4.CreateScale(p.Scale * shown) * Matrix4x4.CreateRotationY(p.Yaw) * Matrix4x4.CreateTranslation(p.At)));
                        Clutter++;
                        if (d < OpenCaves.LightsWithin && p.Kind >= OpenClutterKind.BlueCrystals && OpenCaves.LightOf(p.Kind) is { } glow)
                            Lights.Add((d, new CaveLight(p.At + new Vector3(0, glow.Over * p.Scale, 0), glow.Colour * (0.55f + 0.35f * p.Scale), glow.Reach * (0.6f + 0.4f * p.Scale))));
                    }
            }
            if (chunk.Level != 0 || chunk.Tufts.Count == 0) continue;
            float cx = Math.Clamp(feet.X, chunk.Min.X, chunk.Max.X), cz = Math.Clamp(feet.Z, chunk.Min.Z, chunk.Max.Z);
            if (Vector2.Distance(new Vector2(cx, cz), new Vector2(feet.X, feet.Z)) >= OpenGrass.Reach) continue;
            foreach (var t in chunk.Tufts)
            {
                float d = Vector2.Distance(new Vector2(t.At.X, t.At.Z), new Vector2(feet.X, feet.Z));
                float shown = OpenGrass.Shown(d);
                if (shown <= 0.02f) continue;
                grass[t.Variant].Add(Matrix4x4.CreateScale(t.Scale * shown) * Matrix4x4.CreateRotationY(t.Yaw) * Matrix4x4.CreateTranslation(t.At));
                Tufts++;
            }
        }
    }

    /// <summary>How wide a square of the sky one balloon has to itself, how far off they are seen, and the wind they ride (metres, and metres a second).</summary>
    public const float BalloonSquare = 210f, BalloonReach = 620f, BalloonWind = 1.6f;

    /// <summary>
    /// The balloons over the land by day in fair weather (style guide, "Open world", "Balloons"): three squares of the sky
    /// in five have one, drifting with the wind and rising and sinking a little, a pure function of the time and the place.
    /// </summary>
    public void Fly(Vector3 eye, float ground, double time, bool fair)
    {
        foreach (var list in aloft) list.Clear();
        if (!fair) return;
        double drift = time * BalloonWind;
        int across = (int)MathF.Ceiling(BalloonReach / BalloonSquare);
        int cx = (int)Math.Floor((eye.X - drift) / BalloonSquare), cz = (int)MathF.Floor(eye.Z / BalloonSquare);
        for (int z = cz - across; z <= cz + across; z++)
            for (int x = cx - across; x <= cx + across; x++)
            {
                uint h = Core.SplitMix.Mix(0x510e527fu, (uint)x, (uint)z);
                if (h % 5 >= 3) continue;
                float fx = ((h >> 4) & 0xFF) / 255f, fz = ((h >> 12) & 0xFF) / 255f, fy = ((h >> 20) & 0xFF) / 255f;
                var at = new Vector3((float)((x + 0.15 + 0.7 * fx) * BalloonSquare + drift), 0f, (z + 0.15f + 0.7f * fz) * BalloonSquare);
                float d = Vector2.Distance(new Vector2(at.X, at.Z), new Vector2(eye.X, eye.Z));
                if (d > BalloonReach || d < 45f) continue;
                at.Y = ground + 44f + 46f * fy + 3f * (float)Math.Sin(time * 0.21 + fx * 6.28);
                aloft[(int)(h >> 28) % OpenTreeArt.Balloons].Add(Matrix4x4.CreateScale(1.45f * MathF.Min(1f, (BalloonReach - d) / 90f)) * Matrix4x4.CreateRotationY(fx * 6.28f + (float)(time * 0.03)) * Matrix4x4.CreateTranslation(at));
            }
    }

    private static readonly OpenClutterKind[] shading = { OpenClutterKind.Bush, OpenClutterKind.FlowerBush, OpenClutterKind.GorseBush, OpenClutterKind.SnowBush, OpenClutterKind.Log, OpenClutterKind.Agave, OpenClutterKind.Cactus, OpenClutterKind.BarrelCactus, OpenClutterKind.Bones, OpenClutterKind.BerryBush, OpenClutterKind.FirSapling, OpenClutterKind.Stump, OpenClutterKind.Driftwood, OpenClutterKind.SandRocks };

    /// <summary>The near trees into a shadow map, those whose box <paramref name="casts"/> says can cast into it.</summary>
    public int DrawDepth(Func<Vector3, Vector3, bool> casts)
    {
        int triangles = 0;
        Rlgl.DisableBackfaceCulling();
        for (int row = 0; row < Rows; row++)
        {
            int n = 0;
            foreach (var (_, m) in near[row])
            {
                var at = m.Translation;
                if (!casts(at - new Vector3(4, 0, 4), at + new Vector3(4, 13, 4))) continue;
                Put(ref n, m);
            }
            if (n == 0) continue;
            Raylib.DrawMeshInstanced(trees[row], leavesDepth, buffer, n);
            triangles += n * treeTriangles[row];
        }
        // The undergrowth near the eye throws its shade too, but for what is small or hangs on a face
        foreach (var kind in shading)
        {
            int n = 0;
            foreach (var (d, m) in strewn[(int)kind])
                if (d < 34f && casts(m.Translation - new Vector3(1.5f), m.Translation + new Vector3(1.5f))) Put(ref n, m);
            if (n == 0) continue;
            Raylib.DrawMeshInstanced(clutter[(int)kind], leavesDepth, buffer, n);
            triangles += n * clutter[(int)kind].TriangleCount;
        }
        Rlgl.EnableBackfaceCulling();
        return triangles;
    }

    /// <summary>The near trees and the tufts, in the scene's pass (the scenery's uniforms set): opaque, so the near first saves shading.</summary>
    public void Draw()
    {
        // Leaves are cards seen from both sides
        Rlgl.DisableBackfaceCulling();
        for (int row = 0; row < Rows; row++)
        {
            int n = 0;
            foreach (var (_, m) in near[row]) Put(ref n, m);
            if (n == 0) continue;
            Raylib.DrawMeshInstanced(trees[row], leaves, buffer, n);
            FrameProfiler.Count(n * treeTriangles[row]);
        }
        for (int k = 0; k < aloft.Length; k++)
        {
            int n = 0;
            foreach (var m in aloft[k]) Put(ref n, m);
            if (n == 0) continue;
            Raylib.DrawMeshInstanced(balloons[k], leaves, buffer, n);
            FrameProfiler.Count(n * balloons[k].TriangleCount);
        }
        for (int k = 0; k < OpenClutter.Kinds; k++)
        {
            int n = 0;
            foreach (var (_, m) in strewn[k]) Put(ref n, m);
            if (n == 0) continue;
            Raylib.DrawMeshInstanced(clutter[k], leaves, buffer, n);
            FrameProfiler.Count(n * clutter[k].TriangleCount);
        }
        for (int v = 0; v < OpenGrass.Looks; v++)
        {
            int n = 0;
            foreach (var m in grass[v]) Put(ref n, m);
            if (n == 0) continue;
            Raylib.DrawMeshInstanced(tufts[v], instanced, buffer, n);
            FrameProfiler.Count(n * tufts[v].TriangleCount);
        }
        Rlgl.EnableBackfaceCulling();
    }

    /// <summary>The far trees' impostors: the map's beyond the reach, and the far land's, every one (the impostor program's uniforms set).</summary>
    public void DrawImpostors(OpenShaders shaders, Vector3 eye)
    {
        FarTrees = 0;
        if (!baked) return;
        if (mapImpostorsLoaded)
        {
            shaders.SetImpostors(eye, TreeMeshReach, Views, Rows);
            Raylib.DrawMesh(mapImpostors, impostor, Matrix4x4.Identity);
            FarTrees += Math.Max(0, placed.Count - (NearTrees - nearWoods));
        }
        if (woodImpostorsLoaded)
        {
            shaders.SetImpostors(eye, WoodMeshReach, Views, Rows);
            Raylib.DrawMesh(woodImpostors, impostor, Matrix4x4.Identity);
            FarTrees += Math.Max(0, woods.Count - nearWoods);
        }
        if (farImpostorsLoaded)
        {
            shaders.SetImpostors(eye, 0f, Views, Rows);
            Raylib.DrawMesh(farImpostors, impostor, Matrix4x4.Identity);
            FarTrees += farImpostors.VertexCount / 6;
        }
    }

    // A transform into the buffer raylib takes them from (transposed, as raylib's own matrices are laid out)
    private void Put(ref int n, Matrix4x4 m)
    {
        if (n == buffer.Length) Array.Resize(ref buffer, buffer.Length * 2);
        buffer[n++] = Matrix4x4.Transpose(m);
    }

    private void ForgetMap()
    {
        if (mapImpostorsLoaded) Gpu.Unload(mapImpostors);
        if (woodImpostorsLoaded) Gpu.Unload(woodImpostors);
        if (farImpostorsLoaded) Gpu.Unload(farImpostors);
        mapImpostorsLoaded = woodImpostorsLoaded = farImpostorsLoaded = false;
        placed.Clear();
        woods.Clear();
        map = null;
    }

    public unsafe void Unload()
    {
        ForgetMap();
        if (loaded)
        {
            foreach (var m in trees) Gpu.Unload(m);
            foreach (var m in tufts) Gpu.Unload(m);
            foreach (var m in clutter) Gpu.Unload(m);
            foreach (var m in balloons) Gpu.Unload(m);
            Raylib.MemFree(instanced.Maps);
            Raylib.MemFree(instancedDepth.Maps);
            Raylib.MemFree(leaves.Maps);
            Raylib.MemFree(leavesDepth.Maps);
            Gpu.Unload(sheet);
        }
        if (baked)
        {
            Gpu.Unload(atlas);
            Raylib.MemFree(impostor.Maps);
        }
        loaded = baked = false;
    }
}
