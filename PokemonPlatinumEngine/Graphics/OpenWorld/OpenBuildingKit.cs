using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// How a building of an open map is laid out in the kit's tiles (plan 32 · OW9; style guide, "Open world",
/// "Buildings"): the kit draws at <see cref="OpenBuildingKit.MetresPerTile"/>, its front toward +z, so a building
/// facing another way is turned a quarter turn at a time about its box's middle. Its width is along its front and its
/// depth from its front back, in whole tiles: the box's, rounded, the kit's back wall standing a tile inside its
/// footprint as it always has (so the footprint is a tile deeper than the walls). Its front wall stands on the box's
/// front and its door in the bay of the map's door nearest the front. GPU-free.
/// </summary>
internal readonly record struct OpenBuildingPlan(int Width, int Depth, int DoorBay, float Turn, Vector2 FrontMiddle, Vector2 Out, Vector2 Along)
{
    /// <summary>How far along the front from its middle the door's own middle is, metres.</summary>
    public float DoorAt { get; init; }
}

/// <summary>
/// The open world's buildings and solids (plan 32 · OW9): each building of the map is the kit's (<see cref="BuildingModels"/>,
/// <see cref="BuildingArt"/>) at <see cref="MetresPerTile"/>, seen from every side (its back wall and back fascia
/// drawn: <c>allSides</c>), on a plinth of stone down to the lowest ground under its walls; every other solid is a block
/// of cut stone. The map's art is painted into a sheet a neighbourhood (<see cref="Neighbourhood"/>) and its geometry made
/// once a map on the window's thread, a neighbourhood out of sight left out of the picture, drawn by the
/// open scenery program through the three shadow maps, its lit glass glowing after dark and the light it throws on the
/// ground added on top. Every load through <see cref="Gpu"/>, under <c>openbuilding</c>.
/// </summary>
internal sealed class OpenBuildingKit
{
    /// <summary>How many metres a tile of the kit is drawn: a storey under a pitched roof 2.6 m, a door about 1.9 m, for a grown body of 1.6 m.</summary>
    public const float MetresPerTile = 1.5f;

    /// <summary>The town a block of stone's art is painted in, and the stone it is.</summary>
    private static Tone BlockStone => BuildingArt.StepStone;

    // (a flagged monument's part names it, and is left out while the map says it doesn't stand: plan 46 · CP23)
    private sealed record Part(Mesh Mesh, Material Main, Material Depth, bool Culled = false, string? Monument = null, Vector3? Small = null, Vector3 Min = default, Vector3 Max = default, bool Detail = false, bool Casts = true, bool Seen = true, bool Low = false);

    /// <summary>How wide a neighbourhood is, metres: its buildings, blocks and monuments share a sheet and their meshes, and are left out of a picture together.</summary>
    public const float Neighbourhood = 128f;

    /// <summary>How tall a sheet may grow before a neighbourhood begins another, in texels: under what every card takes (16,384), with room for the tallest face after it.</summary>
    public const int TallestSheet = 12000;

    /// <summary>A neighbourhood's art and geometry while it is made.</summary>
    private sealed class Lot
    {
        public readonly ArtSheet Art = new();
        public readonly MeshBuilder Solid = new(), Monuments = new(), Low = new(), Detail = new(), Caster = new(), Relief = new();
        public readonly MeshBatches Walls = new();
        public readonly MeshBatches Roofs = new();
        public readonly List<(string Name, MeshBuilder Mesh, Vector3? Small)> Flagged = new();
    }
    private readonly List<Part> parts = new();
    private SceneMeshes? lights;
    private readonly List<Texture2D> sheets = new();
    private OpenMap? map;
    private (int Solids, int Buildings, int Monuments) madeOf;

    /// <summary>How far from the eye something small to be picked up is drawn (plan 47 · WD7c), in metres: a ball beyond it is a pixel or two, and costs its draws nowhere.</summary>
    public const float SmallReach = 70f;

    /// <summary>How far from the eye a neighbourhood's sills, shutters and mouldings are drawn (style guide, "Façades in relief"), and how far off they cast their shadows, metres to its box.</summary>
    public const float DetailReach = 75f, DetailShadowReach = 18f;

    /// <summary>How tall a monument is, metres, that casts into the nearer two shadow maps alone: a table's, a hedge's or a bench's shadow past sixty metres is a pixel or two of the third, and they are most of its triangles.</summary>
    public const float LowMonument = 4.5f;

    private static readonly Dictionary<string, Texture2D> materials = new();

    /// <summary>One of the buildings' fine materials: a repeating texture with its smaller sizes, made the first time it is asked for and kept.</summary>
    private static Texture2D Material(string key, Func<PixelCanvas> make)
    {
        if (materials.TryGetValue(key, out var kept)) return kept;
        var texture = make().ToTexture(1, "openmaterial");
        Raylib.GenTextureMipmaps(ref texture);
        Raylib.SetTextureWrap(texture, TextureWrap.Repeat);
        Raylib.SetTextureFilter(texture, TextureFilter.Trilinear);
        Raylib.SetTextureFilter(texture, TextureFilter.Anisotropic8X);
        return materials[key] = texture;
    }

    private static Texture2D WallMaterial(WallKind kind, Color? tint) =>
        Material($"wall.{kind}.{(kind == WallKind.Painted ? tint : null)}", () => BuildingArt.FineWall(kind, tint));

    private static Texture2D RoofMaterial(Color colour) => Material($"roof.{colour}", () => BuildingArt.FineRoof(colour));

    /// <summary>How far the eye is from a part's box.</summary>
    private float Away(Part part) => Vector3.Distance(Eye, Vector3.Clamp(Eye, part.Min, part.Max));

    /// <summary>Where the camera stands this frame: set before the passes, so that what is small and far is left out of them.</summary>
    public Vector3 Eye { get; set; }

    /// <summary>The noise sheet (<see cref="OpenGroundArt"/>) the built surfaces' grain is read from: set before <see cref="Use"/>.</summary>
    public Texture2D Grain { get; set; }

    public int Buildings { get; private set; }
    public int Blocks { get; private set; }

    /// <summary>How many monuments were built (plan 46 · CP24).</summary>
    public int Monuments { get; private set; }

    /// <summary>How many of the map's trees stand in paving, each with a kerb and earth of its own.</summary>
    public int TreePits { get; private set; }

    /// <summary>The tops of the map's chimneys, in metres: where its smoke rises from (style guide, "Life in the air").</summary>
    public IReadOnlyList<Vector3> Chimneys => chimneys;
    private readonly List<Vector3> chimneys = new();
    public int Triangles { get; private set; }

    /// <summary>
    /// The kit's plan of a building over its box (GPU-free): its size in tiles, which bay its door is in (the map's
    /// door whose middle is nearest its front, −1 for none) and how it is turned and where its front's middle is.
    /// </summary>
    public static OpenBuildingPlan PlanOf(OpenBuilding b, IReadOnlyList<OpenDoor> doors)
    {
        float x0 = b.Box.Min.X / (float)OpenPos.PerMetre, z0 = b.Box.Min.Z / (float)OpenPos.PerMetre;
        float x1 = b.Box.Max.X / (float)OpenPos.PerMetre, z1 = b.Box.Max.Z / (float)OpenPos.PerMetre;
        // The front's middle, the way out of it and the way along it, left to right as seen from in front
        var (front, outward, along, turn) = b.Faces switch
        {
            Direction.Up => (new Vector2((x0 + x1) / 2, z0), new Vector2(0, -1), new Vector2(-1, 0), MathF.PI),
            Direction.Right => (new Vector2(x1, (z0 + z1) / 2), new Vector2(1, 0), new Vector2(0, -1), MathF.PI / 2),
            Direction.Left => (new Vector2(x0, (z0 + z1) / 2), new Vector2(-1, 0), new Vector2(0, 1), -MathF.PI / 2),
            _ => (new Vector2((x0 + x1) / 2, z1), new Vector2(0, 1), new Vector2(1, 0), 0f)
        };
        bool sideways = b.Faces is Direction.Left or Direction.Right;
        float width = sideways ? z1 - z0 : x1 - x0, depth = sideways ? x1 - x0 : z1 - z0;
        int w = Math.Max(2, (int)MathF.Round(width / MetresPerTile));
        int d = Math.Max(2, (int)MathF.Round(depth / MetresPerTile)) + 1;
        int bay = -1;
        float best = 3f, at = 0f;
        foreach (var door in doors)
        {
            var mid = new Vector2((door.Shape.Min.X + door.Shape.Max.X) / 2f / OpenPos.PerMetre, (door.Shape.Min.Z + door.Shape.Max.Z) / 2f / OpenPos.PerMetre);
            float off = MathF.Abs(Vector2.Dot(mid - front, outward));
            float side = Vector2.Dot(mid - front, along);
            if (off >= best || MathF.Abs(side) > w * MetresPerTile / 2f) continue;
            best = off;
            at = side;
            bay = Math.Clamp((int)MathF.Floor(side / MetresPerTile + w / 2f), 0, w - 1);
        }
        return new OpenBuildingPlan(w, d, bay, turn, front, outward, along) { DoorAt = at };
    }

    /// <summary>The map's buildings and blocks made and put on the card (once a map; the window's thread, which the roofs' shared textures need).</summary>
    public void Use(OpenMap? next, RenderContext context, OpenShaders shaders)
    {
        // Made again when the map is another or has had solids laid on it since (a tool's)
        var made = (next?.Solids.Count ?? 0, next?.Buildings.Count ?? 0, next?.Monuments.Count ?? 0);
        if (ReferenceEquals(next, map) && made == madeOf) return;
        Unload();
        chimneys.Clear();
        map = next;
        madeOf = made;
        if (next == null) return;
        var ground = next.Ground;
        // A neighbourhood's lot, and another beside it once its sheet is full
        var lots = new List<Lot>();
        var open = new Dictionary<(int, int), Lot>();
        Lot LotOf(OpenBox box)
        {
            var key = ((int)MathF.Floor((box.Min.X + box.Max.X) / 2f / OpenPos.PerMetre / Neighbourhood), (int)MathF.Floor((box.Min.Z + box.Max.Z) / 2f / OpenPos.PerMetre / Neighbourhood));
            if (open.TryGetValue(key, out var lot) && lot.Art.Height < TallestSheet) return lot;
            open[key] = lot = new Lot();
            lots.Add(lot);
            return lot;
        }
        var pools = new MeshBatches();
        var buildingBoxes = new HashSet<OpenBox>();
        Buildings = Blocks = Monuments = 0;

        foreach (var b in next.Buildings)
        {
            buildingBoxes.Add(b.Box);
            var plan = PlanOf(b, next.Doors);
            // Seeds of the art go by where the building stands, so two buildings of a town are never painted alike
            int sx = b.Box.Min.X / OpenPos.PerMetre, sz = b.Box.Min.Z / OpenPos.PerMetre;
            // A tower stands as tall as its box (the field's camera bounds its stages; an open map's is on the ground)
            bool tower = b.Kind is BuildingKind.Tower or BuildingKind.Lighthouse;
            float boxHeight = (b.Box.Max.Y - b.Box.Min.Y) / (float)OpenPos.PerMetre;
            var info = new BuildingInfo
            {
                X0 = sx, Y0 = sz, X1 = sx + plan.Width - 1, Y1 = sz + plan.Depth - 1, Kind = b.Kind, Town = b.Town,
                Storeys = b.Storeys, Sign = b.Sign, TownsRoof = true,
                Height = tower ? boxHeight / MetresPerTile : 0, TallestRows = tower ? 2400 : 0
            };
            if (plan.DoorBay >= 0) info.Doors.Add((sx + plan.DoorBay, "open"));
            var style = BuildingArt.StyleOf(info, b.Town);
            if (b.Storeys > 0) style = style with { Storeys = b.Storeys };
            style = HouseColours.Of(style, next.Region, b.Kind, b.Town, sx, sz);
            // A tall tower's shaft is most of its footprint and has more stages, or it is a needle on a wide plinth
            if (tower && boxHeight > 20 && style.Shaft <= 96)
                style = style with { Shaft = Math.Max(97, (int)(plan.Width * BuildingArt.Bay * 0.6f)), StageCount = Math.Max(style.StageCount, 4), StackedWindows = true };

            // The ground at the front's middle, just outside it, and the lowest under the walls
            var (baseY, lowest) = FootingOf(ground, b, plan);

            var lot = LotOf(b.Box);
            // A Pokémon Center, a Gym and a stadium are modelled whole (style guide, "Open world", "Centers, Gyms and stadiums")
            if (OpenMonumentArt.IsCivic(b))
            {
                var shapes = new KitBuilder(lot.Art, 1f);
                float across = plan.Along.X != 0 ? b.Box.Max.X - b.Box.Min.X : b.Box.Max.Z - b.Box.Min.Z, back = plan.Along.X != 0 ? b.Box.Max.Z - b.Box.Min.Z : b.Box.Max.X - b.Box.Min.X;
                back /= OpenPos.PerMetre;
                var middle = plan.FrontMiddle - plan.Out * back / 2f;
                var stands = Matrix4x4.CreateRotationY(plan.Turn) * Matrix4x4.CreateTranslation(middle.X, baseY, middle.Y);
                MeshBatches faces = new(), tiles = new(), pool = new();
                var built = OpenMonumentArt.BuildCivic(b, plan, shapes, across / OpenPos.PerMetre, back, b.Box.Max.Y / (float)OpenPos.PerMetre - baseY, baseY - lowest,
                    (wall, tint) => faces.For(WallMaterial(wall, tint)), colour => tiles.For(RoofMaterial(colour)), pool.For(SceneTextures.LightPool, MeshPass.Light));
                lot.Monuments.Append(built, stands);
                foreach (var (tex, pass, _, builder) in faces.All) lot.Roofs.For(tex, pass).Append(builder, stands);
                foreach (var (tex, pass, _, builder) in tiles.All) lot.Roofs.For(tex, pass).Append(builder, stands);
                foreach (var (tex, pass, _, builder) in pool.All) pools.For(tex, pass).Append(builder, stands);
                Buildings++;
                continue;
            }
            MeshBatches own = new(), walls = new();
            // (painted plaster is one white material for every house, its colour its vertices': a street of ten colours is one draw)
            var painted = new Dictionary<Color, MeshBuilder>();
            var kit = new KitBuilder(lot.Art, 1f)
            {
                FineWalls = (wall, tint) => wall == WallKind.Painted && tint is { } own
                    ? painted.TryGetValue(own, out var kept) ? kept : painted[own] = new MeshBuilder()
                    : walls.For(WallMaterial(wall, tint))
            };
            var lit = new MeshBatches();
            var targets = new BuildingTargets
            {
                RoofTiles = color => own.For(RoofMaterial(color)),
                PublicLight = lit.For(SceneTextures.LightPool, MeshPass.Light),
                HomeLight = lit.For(SceneTextures.LightPool, MeshPass.HomeLight)
            };
            BuildingModels.Add(kit, info, style, targets, 0f, allSides: true);
            // A plinth of cut stone from the lowest ground under the walls up to the floor
            float drop = (baseY - lowest) / MetresPerTile * GroundBaker.ArtTile;
            if (drop > 1f)
                kit.Block("open.plinth", BlockStone, BuildingArt.Inset, plan.Width * BuildingArt.Bay - BuildingArt.Inset,
                    BuildingArt.Bay, plan.Depth * BuildingArt.Bay, -drop - 2f, 0f);

            // The kit's tiles to the world's metres: from the footprint's own corner, scaled, turned and stood on the front's middle
            var toWorld = Matrix4x4.CreateTranslation(-sx - plan.Width / 2f, 0, -sz - plan.Depth)
                * Matrix4x4.CreateScale(MetresPerTile)
                * Matrix4x4.CreateRotationY(plan.Turn)
                * Matrix4x4.CreateTranslation(plan.FrontMiddle.X, baseY, plan.FrontMiddle.Y);
            // (a façade in relief casts its shadow by a plain mesh of its own)
            lot.Relief.Append(kit.Solid, toWorld);
            lot.Relief.Append(kit.Flat, toWorld);
            lot.Caster.Append(kit.Caster, toWorld);
            foreach (var (tex, pass, _, builder) in walls.All) lot.Walls.For(tex, pass).Append(builder, toWorld);
            foreach (var (tint, faces) in painted)
            {
                var plaster = new MeshBuilder();
                plaster.AppendRecolored(faces, c => new Color(c.R * tint.R / 255, c.G * tint.G / 255, c.B * tint.B / 255, (int)c.A));
                lot.Walls.For(WallMaterial(WallKind.Painted, Color.White)).Append(plaster, toWorld);
            }
            lot.Detail.Append(kit.Detail, toWorld);
            foreach (var mark in kit.Marks) chimneys.Add(Vector3.Transform(mark, toWorld));
            foreach (var (tex, pass, _, builder) in own.All) lot.Roofs.For(tex, pass).Append(builder, toWorld);
            foreach (var (tex, pass, _, builder) in lit.All) pools.For(tex, pass).Append(builder, toWorld);
            Buildings++;
        }

        // Every other solid: a block of cut stone over its box
        foreach (var box in next.Solids)
        {
            if (buildingBoxes.Contains(box)) continue;
            // (a solid inside a monument's box is the monument's collision: the monument is drawn in its place)
            if (HeldByAMonument(next, box)) continue;
            var lot = LotOf(box);
            var kit = new KitBuilder(lot.Art, 1f);
            float w = (box.Max.X - box.Min.X) / (float)OpenPos.PerMetre, d = (box.Max.Z - box.Min.Z) / (float)OpenPos.PerMetre;
            float h = (box.Max.Y - box.Min.Y) / (float)OpenPos.PerMetre;
            float t = GroundBaker.ArtTile / MetresPerTile;
            kit.Block("open.block", BlockStone, 0, w * t, 0, d * t, 0, h * t);
            var toWorld = Matrix4x4.CreateScale(MetresPerTile)
                * Matrix4x4.CreateTranslation(box.Min.X / (float)OpenPos.PerMetre, box.Min.Y / (float)OpenPos.PerMetre, box.Min.Z / (float)OpenPos.PerMetre);
            lot.Solid.Append(kit.Solid, toWorld);
            Blocks++;
        }

        // The monuments (plan 46 · CP24): pieces of our own over their boxes, stood on the ground at their middle (asked no
        // higher than a metre and a half over the box's bottom, and never the top of a solid of its own: FootOf)
        // (into a mesh of their own, drawn with its back faces culled: round shafts and drums seen edge on show their far
        // side's slivers through the near side's silhouette otherwise, as dark dashes)
        // (a monument that changes with the story is a mesh of its own, drawn only while it stands: plan 46 · CP23)
        foreach (var m in next.Monuments)
        {
            var lot = LotOf(m.Box);
            var kit = new KitBuilder(lot.Art, 1f);
            float foot = FootOf(next, m, ground);
            var into = (m.Box.Max.Y - m.Box.Min.Y) / (float)OpenPos.PerMetre <= LowMonument ? lot.Low : lot.Monuments;
            if (m.Flagged)
            {
                into = new MeshBuilder();
                Vector3? small = m.Kind == OpenMonumentKind.ItemBall
                    ? new Vector3((m.Box.Min.X + m.Box.Max.X) / 2f / OpenPos.PerMetre, foot, (m.Box.Min.Z + m.Box.Max.Z) / 2f / OpenPos.PerMetre) : null;
                lot.Flagged.Add((m.Name, into, small));
            }
            OpenMonumentArt.Build(m, kit, into, foot);
            // The light a lantern or a hearth of the caves throws on the floor round it (plan 46 · CP22)
            if (OpenMonumentArt.FloorLight(m.Kind) is > 0f and var glow && !m.Flagged)
            {
                float mx = (m.Box.Min.X + m.Box.Max.X) / 2f / OpenPos.PerMetre, mz = (m.Box.Min.Z + m.Box.Max.Z) / 2f / OpenPos.PerMetre;
                Vector3 P(float x, float z) => new(mx + x * glow, foot + 0.05f, mz + z * glow);
                pools.For(SceneTextures.LampGlow, MeshPass.Light).Quad(P(-1, 1), P(1, 1), P(1, -1), P(-1, -1), new(0, 1), new(1, 1), new(1, 0), new(0, 0), new Color((byte)105, (byte)105, (byte)105, (byte)255), Vector3.UnitY);
            }
            Monuments++;
        }

        // The trees that stand in paving have a place in it: a kerb, earth and a few flowers (2026-12-27; style guide, "Squares")
        TreePits = 0;
        foreach (var t in next.Trees)
        {
            double tx = t.X / (double)OpenPos.PerMetre, tz = t.Z / (double)OpenPos.PerMetre;
            double top = t.Y is { } ty ? ty / (double)OpenPos.PerMetre + 3 : 2000, bottom = t.Y is { } by ? by / (double)OpenPos.PerMetre - 3 : -2000;
            // (Galar's towns are laid in setts, which are its rock's cover)
            var under = ground.CoverUnder(tx, tz, top, bottom);
            if (under != OpenCover.Paving && !(under is OpenCover.Rock or OpenCover.RockDark && next.Region == "Galar") || ground.Footing(tx, tz, top, bottom) is not { } at) continue;
            // (a pine on a crag's side stands on the same cover, and had a kerb hung out in the air beside it)
            bool Level(double dx, double dz) => ground.Footing(tx + dx, tz + dz, top, bottom) is { } by1 && Math.Abs(by1.Y - at.Y) < 0.35;
            if (!Level(0.9, 0) || !Level(-0.9, 0) || !Level(0, 0.9) || !Level(0, -0.9)) continue;
            var lot = LotOf(new OpenBox("a tree's place", new OpenPos(t.X - 700, 0, t.Z - 700), new OpenPos(t.X + 700, 1000, t.Z + 700)));
            OpenMonumentArt.BuildTreePit(new KitBuilder(lot.Art, 1f), lot.Low, new Vector3((float)tx, (float)at.Y, (float)tz), t.Scale, (int)(Core.SplitMix.Mix(77u, (uint)t.X, (uint)t.Z) % 997u));
            TreePits++;
        }

        var fs = context.Shaders;
        Triangles = 0;
        foreach (var lot in lots)
        {
            if (lot.Solid.VertexCount > 0 || lot.Relief.VertexCount > 0 || lot.Monuments.VertexCount > 0 || lot.Low.VertexCount > 0 || lot.Flagged.Count > 0)
            {
                foreach (var mesh in lot.Flagged.Select(f => f.Mesh).Append(lot.Solid).Append(lot.Monuments).Append(lot.Low).Append(lot.Detail).Append(lot.Relief).Append(lot.Caster)) mesh.ScaleUVs(1f / ArtSheet.Width, 1f / lot.Art.Height);
                var sheet = lot.Art.ToCanvas().ToTexture(1, "openbuilding");
                Raylib.SetTextureWrap(sheet, TextureWrap.Clamp);
                // (blended between its texels: a face's edge texels are repeated once round it, so nothing bleeds)
                Raylib.SetTextureFilter(sheet, TextureFilter.Bilinear);
                sheets.Add(sheet);
                Add(lot.Solid, sheet, shaders, fs);
                Add(lot.Relief, sheet, shaders, fs, casts: false);
                Add(lot.Caster, sheet, shaders, fs, seen: false);
                Add(lot.Detail, sheet, shaders, fs, detail: true);
                Add(lot.Monuments, sheet, shaders, fs, culled: true);
                Add(lot.Low, sheet, shaders, fs, culled: true, low: true);
                foreach (var (name, mesh, small) in lot.Flagged) Add(mesh, sheet, shaders, fs, culled: true, monument: name, small: small);
            }
            foreach (var (tex, _, _, builder) in lot.Roofs.All) Add(builder, tex, shaders, fs);
            foreach (var (tex, _, _, builder) in lot.Walls.All) Add(builder, tex, shaders, fs, casts: false);
        }
        if (HasAny(pools))
        {
            lights = new SceneMeshes();
            foreach (var (tex, pass, _, builder) in pools.All)
                if (builder.VertexCount > 0) lights.Add(builder.Upload("openbuilding"), tex, pass, null, fs);
        }
    }

    /// <summary>Whether a part is a flagged monument the map says doesn't stand as the story is, or something small too far off to be seen.</summary>
    private bool Absent(Part part) => part.Small is { } at && Vector3.DistanceSquared(at, Eye) > SmallReach * SmallReach
        || part.Detail && Away(part) > DetailReach
        || part.Monument != null && map != null && map.AbsentMonuments.Contains(part.Monument);

    /// <summary>
    /// The height a monument stands at: the ground under its middle, asked no higher than a metre and a half over its box's
    /// bottom. Where that is the top of a solid the monument holds (a bench's, a hedge's or a low wall's own collision,
    /// which had lifted the piece onto itself), the land under it is asked instead.
    /// </summary>
    internal static float FootOf(OpenMap map, OpenMonument m, OpenGround ground)
    {
        float mx = (m.Box.Min.X + m.Box.Max.X) / 2f / OpenPos.PerMetre, mz = (m.Box.Min.Z + m.Box.Max.Z) / 2f / OpenPos.PerMetre;
        double low = m.Box.Min.Y / (double)OpenPos.PerMetre;
        if (ground.Footing(mx, mz, low + 1.5, low - 4) is not { } f) return (float)low;
        // (nor on a neighbour's, where the two were laid over one another: a wall in Postwick stood on the wall beside it. What is
        // described as standing up there, its own box beginning at that top, is left there)
        bool onItself = false;
        foreach (var s in map.Solids)
            onItself |= Math.Abs(s.Max.Y / (double)OpenPos.PerMetre - f.Y) < 0.01
                && (m.Holds(s) || s.Max.Y - m.Box.Min.Y > 300 && s.Min.X / (double)OpenPos.PerMetre <= mx && mx <= s.Max.X / (double)OpenPos.PerMetre
                    && s.Min.Z / (double)OpenPos.PerMetre <= mz && mz <= s.Max.Z / (double)OpenPos.PerMetre && HeldByAMonument(map, s));
        if (!onItself) return (float)f.Y;
        return ground.Footing(mx, mz, low + 1.5, low - 4, boxes: false) is { } land ? (float)land.Y : (float)low;
    }

    private static bool HeldByAMonument(OpenMap map, OpenBox box)
    {
        foreach (var m in map.Monuments) if (m.Holds(box)) return true;
        return false;
    }

    private static bool HasAny(MeshBatches batches)
    {
        foreach (var (_, _, _, b) in batches.All) if (b.VertexCount > 0) return true;
        return false;
    }

    private void Add(MeshBuilder builder, Texture2D texture, OpenShaders shaders, FieldShaders fs, bool culled = false, string? monument = null, Vector3? small = null, bool detail = false, bool casts = true, bool seen = true, bool low = false)
    {
        if (builder.VertexCount == 0) return;
        var mesh = builder.Upload("openbuilding");
        var bounds = Raylib.GetMeshBoundingBox(mesh);
        var main = RenderContext.MaterialFor(shaders.Scenery, texture);
        // (the noise sheet its grain is read from, as the program's second texture)
        Raylib.SetMaterialTexture(ref main, MaterialMapIndex.Metalness, Grain);
        parts.Add(new Part(mesh, main, RenderContext.MaterialFor(fs.Depth, texture), culled, monument, small, bounds.Min, bounds.Max, detail, casts, seen, low));
        if (seen) Triangles += mesh.TriangleCount;
    }

    /// <summary>
    /// The height a building's floor is drawn at (the ground before its front's middle) and the lowest land under its
    /// walls, down to which its plinth goes. The land alone is asked under the walls: asked with what stands on it, a
    /// corner answered with the building's own box's top, so one whose front stands uphill had no plinth and hung in the
    /// air (Brumari's log houses, found 2026-12-26); and a crate or a bench before the front never lifts the floor.
    /// </summary>
    internal static (float Floor, float Lowest) FootingOf(OpenGround ground, OpenBuilding b, OpenBuildingPlan plan)
    {
        var front = plan.FrontMiddle + plan.Out * 0.6f;
        float bottom = b.Box.Min.Y / (float)OpenPos.PerMetre;
        float floor = HeightAt(ground, front, b, boxes: true) is { } placed && placed < bottom + 1.5f ? placed : HeightAt(ground, front, b, boxes: false) ?? bottom;
        float lowest = floor;
        foreach (var corner in Corners(b)) if (HeightAt(ground, corner, b, boxes: false) is { } y) lowest = MathF.Min(lowest, y);
        return (floor, lowest);
    }

    /// <summary>The highest ground facing up at a point near a building, no higher than its box's top; the land's alone with <paramref name="boxes"/> false.</summary>
    private static float? HeightAt(OpenGround ground, Vector2 at, OpenBuilding b, bool boxes) =>
        ground.Footing(at.X, at.Y, b.Box.Max.Y / (double)OpenPos.PerMetre, b.Box.Min.Y / (double)OpenPos.PerMetre - 8, boxes: boxes) is { } f ? (float)f.Y : null;

    /// <summary>A box's four corners on the ground and its middle, a hair inside it.</summary>
    private static IEnumerable<Vector2> Corners(OpenBuilding b)
    {
        float x0 = b.Box.Min.X / (float)OpenPos.PerMetre + 0.1f, z0 = b.Box.Min.Z / (float)OpenPos.PerMetre + 0.1f;
        float x1 = b.Box.Max.X / (float)OpenPos.PerMetre - 0.1f, z1 = b.Box.Max.Z / (float)OpenPos.PerMetre - 0.1f;
        yield return new(x0, z0);
        yield return new(x1, z0);
        yield return new(x0, z1);
        yield return new(x1, z1);
        yield return new((x0 + x1) / 2, (z0 + z1) / 2);
    }

    /// <summary>What the buildings' triangles are, for a tool: each kind of part, all of it and what is within a hundred metres of the eye.</summary>
    internal string Census()
    {
        var kinds = new SortedDictionary<string, (long All, long Near)>(StringComparer.Ordinal);
        foreach (var part in parts)
        {
            string kind = part.Detail ? "detail" : part.Low ? "low monuments" : part.Culled ? "monuments" : !part.Seen ? "casters" : !part.Casts ? "walls" : "solids and roofs";
            var (all, near) = kinds.TryGetValue(kind, out var had) ? had : (0L, 0L);
            kinds[kind] = (all + part.Mesh.TriangleCount, near + (Away(part) < 100f ? part.Mesh.TriangleCount : 0));
        }
        return string.Join(", ", System.Linq.Enumerable.Select(kinds, k => $"{k.Key} {k.Value.All} ({k.Value.Near} near)"));
    }

    /// <summary>The buildings into a shadow map (from either side, as the shadow pass draws everything), what stands low left out of the <paramref name="far"/> one.</summary>
    public int DrawDepth(Func<Vector3, Vector3, bool>? casts = null, bool fine = true, bool far = false)
    {
        int triangles = 0;
        foreach (var part in parts)
        {
            if (!part.Casts || far && part.Low || Absent(part) || part.Detail && (!fine || Away(part) > DetailShadowReach) || casts != null && !casts(part.Min, part.Max)) continue;
            Raylib.DrawMesh(part.Mesh, part.Depth, Matrix4x4.Identity);
            triangles += part.Mesh.TriangleCount;
        }
        return triangles;
    }

    /// <summary>
    /// The buildings in the scene's pass (the scenery's uniforms set), from either side: the kit's faces are made to be
    /// seen from the south and above, and an orbiting camera sees under an eave and behind a gable's verge too.
    /// </summary>
    public void Draw(Func<Vector3, Vector3, bool>? sees = null)
    {
        if (parts.Count == 0) return;
        Rlgl.DrawRenderBatchActive();
        Rlgl.DisableBackfaceCulling();
        foreach (var part in parts)
        {
            if (!part.Seen || part.Culled || Absent(part) || sees != null && !sees(part.Min, part.Max)) continue;
            Raylib.DrawMesh(part.Mesh, part.Main, Matrix4x4.Identity);
            FrameProfiler.Count(part.Mesh.TriangleCount);
        }
        Rlgl.EnableBackfaceCulling();
        foreach (var part in parts)
        {
            if (!part.Culled || Absent(part) || sees != null && !sees(part.Min, part.Max)) continue;
            Raylib.DrawMesh(part.Mesh, part.Main, Matrix4x4.Identity);
            FrameProfiler.Count(part.Mesh.TriangleCount);
        }
    }

    /// <summary>The light the buildings' lamps and windows throw on the ground after dark, added on top.</summary>
    public void DrawLights(LightRig rig) => lights?.DrawLights(rig.LampGlow, rig.HomeGlow, rig.GlowColor);

    public unsafe void Unload()
    {
        foreach (var part in parts)
        {
            Gpu.Unload(part.Mesh);
            Raylib.MemFree(part.Main.Maps);
            Raylib.MemFree(part.Depth.Maps);
        }
        parts.Clear();
        lights?.Unload();
        lights = null;
        foreach (var sheet in sheets) Gpu.Unload(sheet);
        sheets.Clear();
        map = null;
        Buildings = Blocks = Triangles = 0;
    }
}
