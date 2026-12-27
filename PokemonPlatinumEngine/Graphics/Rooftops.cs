using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What a roof of the grid's towns carries (style guide, "Buildings", "Rooftops"): dormers and skylights lit after dark, tiles
/// put in new and tiles grown old, a weather vane, a flag over a Gym, a little lantern tower over a great hip; and on a flat
/// roof a stair hut, fans that turn, a water tank, a garden, washing in the wind, a ball court. The field's camera looks down
/// on a town, so its roofs are most of what is seen of it. The picture's alone, by a hash of the building's place, the same
/// every run; nothing of it stands higher over a pitched roof than a chimney does by more than a few rows. GPU-free.
/// </summary>
internal static class Rooftops
{
    internal enum Thing
    {
        // On a pitched roof
        Dormer, Skylight, Chimney, Vane, Aerial, Dish, Finials, Flag, Lantern, Ventilator, NewTiles, OldTiles, Moss, Icicles,
        // On a flat one
        Hut, Fan, Tank, Garden, Washing, Court, Pad, Panels, Parasol, Loft, Damp, Duct
    }

    /// <summary>
    /// A thing on a roof: its middle in texels from the building's west end, and how far down it stands, from the ridge along a
    /// pitched roof's south slope and from the building's north-west corner on a flat one.
    /// </summary>
    internal readonly record struct Placed(Thing What, float X, float Down, int Look = 0);

    /// <summary>How the people of a town keep their roofs.</summary>
    internal enum Habit { Village, City, Sea, Old, Snow, Works }

    internal const int DormerWidth = 30, DormerRows = 23, DormerDepth = 18, SkylightWidth = 22, SkylightLength = 16, PatchWidth = 56, PatchLength = 32, Patches = 5,
        LanternWidth = 26, LanternRows = 18, LanternCap = 15, CellWidth = 68, CellDepth = 58;

    private static float Rand(BuildingInfo b, int salt, int more = 0) => GroundBaker.Rand01(b.X0 + more * 7, b.Y0 + more * 3, salt);

    /// <summary>How a town keeps its roofs, by how it is built.</summary>
    internal static Habit HabitOf(BuildingInfo b, BuildingStyle s, Architecture town) => (b.Town ?? town) switch
    {
        _ when s.RoofColor.Equals(BuildingArt.MetalRoof) || b.Kind is BuildingKind.Factory or BuildingKind.Warehouse or BuildingKind.PowerPlant or BuildingKind.Galactic => Habit.Works,
        _ when s.RoofColor.Equals(BuildingArt.SnowRoof) => Habit.Snow,
        Architecture.OldTimber or Architecture.Woodland or Architecture.Heritage or Architecture.Dragonstone or Architecture.Upland or Architecture.Hisuian or Architecture.Treetop => Habit.Old,
        Architecture.City or Architecture.Brick or Architecture.Townhouse or Architecture.Metropolis or Architecture.Uptown or Architecture.Skyline or Architecture.Plaza or Architecture.Gallery
            or Architecture.Lumiose or Architecture.Dynamo or Architecture.Boulevard or Architecture.Funfair or Architecture.Riverside or Architecture.Starward => Habit.City,
        Architecture.Harbour or Architecture.Seaside or Architecture.Resort or Architecture.Portside or Architecture.Wharf or Architecture.Isle or Architecture.Islet or Architecture.Shoreline
            or Architecture.Raft or Architecture.Seaport or Architecture.Bayside or Architecture.Stilts or Architecture.Seabreeze or Architecture.Dockyard or Architecture.Storehouse => Habit.Sea,
        _ => Habit.Village
    };

    // ------------------------------------------------------------------ what stands where

    /// <summary>What a building's roof carries.</summary>
    public static List<Placed> Of(BuildingInfo b, BuildingStyle s, Architecture town, float vs)
    {
        if (b.Forecourt || b.Kind is BuildingKind.Observatory or BuildingKind.BattleTree || s.Gear.HasFlag(RoofGear.Cupola)) return new();
        var habit = HabitOf(b, s, town);
        return BuildingModels.SlopeOf(b, s, vs) is { } slope ? Pitched(b, s, town, slope, habit) : Flat(b, s, habit);
    }

    /// <summary>The ridge birds may sit on (<see cref="FieldCritters.Perched"/>): a house's or a hall's, never a snowed-under one's nor one a tower stands on.</summary>
    internal static BuildingModels.SouthSlope? RidgeOf(BuildingInfo b, BuildingStyle s, float vs) =>
        b.Annex || s.RoofColor.Equals(BuildingArt.SnowRoof) || (s.Gear & (RoofGear.Drum | RoofGear.Needle | RoofGear.Cupola)) != 0 || b.Kind == BuildingKind.Observatory ? null : BuildingModels.SlopeOf(b, s, vs);

    // What stands on a wall's front and rises over the eave, and what the style has put on the slope already
    private static List<(float From, float To)> Taken(BuildingInfo b, BuildingStyle s, BuildingModels.SouthSlope slope)
    {
        var taken = new List<(float, float)>();
        var bays = BuildingArt.BaysOf(b);
        for (int i = 0; i < bays.Length; i++)
            if (bays[i] == BuildingArt.BayKind.Door && s.Portal > 0)
                taken.Add((i * BuildingArt.Bay + BuildingArt.Bay / 2 - s.Portal / 2f, i * BuildingArt.Bay + BuildingArt.Bay / 2 + s.Portal / 2f));
        foreach (int x in b.Porch) taken.Add(((x - b.X0) * BuildingArt.Bay - 4, (x - b.X0 + 1) * BuildingArt.Bay + 4));
        if (s.Chimney && s.Roof == RoofShape.Gable) taken.Add((BuildingArt.Inset + 18, BuildingArt.Inset + 34));
        if (s.Gear.HasFlag(RoofGear.Solar)) taken.Add((slope.Middle - 21, slope.Middle + 21));
        if (s.Gear.HasFlag(RoofGear.Drum) || s.Gear.HasFlag(RoofGear.Spire) || s.Gear.HasFlag(RoofGear.Needle)) taken.Add((slope.Middle - 26, slope.Middle + 26));
        return taken;
    }

    private static List<Placed> Pitched(BuildingInfo b, BuildingStyle s, Architecture town, BuildingModels.SouthSlope slope, Habit habit)
    {
        var found = new List<Placed>();
        var taken = Taken(b, s, slope);
        bool Clear(float x, float half) => !taken.Exists(t => x + half > t.From && x - half < t.To);
        bool tiled = !s.RoofColor.Equals(BuildingArt.SnowRoof) && !s.RoofColor.Equals(BuildingArt.MetalRoof) && !s.RoofColor.Equals(BuildingArt.ShingleRoof) && !s.RoofColor.Equals(BuildingArt.ReedRoof);
        float ridge = slope.RidgeX1 - slope.RidgeX0;
        bool great = slope.Length >= 88, lived = b.Kind is BuildingKind.House or BuildingKind.Mansion or BuildingKind.Hotel or BuildingKind.School or BuildingKind.Library or BuildingKind.Apartments
            or BuildingKind.Office or BuildingKind.Hall or BuildingKind.Shop;
        bool gym = b.Kind == BuildingKind.Gym && !b.Annex, gilded = !b.Annex && (b.Kind is BuildingKind.Shrine or BuildingKind.Chapel || lived) && (b.Town ?? town) is Architecture.OldTimber or Architecture.Heritage or Architecture.Hisuian or Architecture.Dragonstone;

        // The works' ventilators, a row of them along the ridge
        if (habit == Habit.Works)
        {
            for (float x = slope.RidgeX0 + 26; x <= slope.RidgeX1 - 20; x += 58) found.Add(new(Thing.Ventilator, x, 0));
            return found;
        }

        bool crowned = !b.Annex && s.Roof == RoofShape.Hip && Clear(slope.Middle, 4) | s.Portal > 0 && slope.Length >= 72 && (b.Kind is BuildingKind.School or BuildingKind.Mansion or BuildingKind.Hall or BuildingKind.Hotel
            or BuildingKind.Library or BuildingKind.Museum || great && lived && Rand(b, 903) < 0.7f) && !s.Gear.HasFlag(RoofGear.Drum);

        // A hearth under a hip roof: a chimney by its ridge's west end
        if (!crowned && s.Roof == RoofShape.Hip && !s.Chimney && b.Kind == BuildingKind.House && !b.Annex && habit != Habit.Old && Rand(b, 906) < 0.5f)
        {
            float x = MathF.Round(slope.RidgeX0 + 4);
            if (Clear(x + 6, 9))
            {
                found.Add(new(Thing.Chimney, x, 0));
                taken.Add((x - 2, x + 14));
            }
        }

        // Windows in the roof: dormers, a row to every four rows of a great roof, or a pair of skylights
        float wish = Rand(b, 901);
        bool dormers = lived && habit != Habit.Old && slope.Length >= 48 && !s.Gear.HasFlag(RoofGear.Eyes) && wish < (great ? 0.8f : 0.46f);
        if (dormers || lived && great)
        {
            float[] rows = slope.Length >= 128 ? new[] { MathF.Round(slope.Length * 0.46f / 8f) * 8f, slope.Length - 16f } : new[] { slope.Length - 12f };
            for (int r = 0; r < rows.Length; r++)
            {
                float down = rows[r], west = slope.West(down - 20) + DormerWidth / 2f + 6, east = slope.East(down - 20) - DormerWidth / 2f - 6;
                if (east < west) continue;
                int count = Math.Clamp((int)((east - west) / 66f) + 1, 1, 6);
                for (int i = 0; i < count; i++)
                {
                    float x = MathF.Round(count == 1 ? (west + east) / 2f : west + 8 + i * (east - west - 16) / (count - 1));
                    if (count == 1 && !Clear(x, DormerWidth / 2f + 4))
                        x = Clear(east, DormerWidth / 2f + 4) && Rand(b, 902) < 0.5f || !Clear(west, DormerWidth / 2f + 4) ? east : west;
                    if (r == rows.Length - 1 && !Clear(x, DormerWidth / 2f + 4)) continue;
                    found.Add(new(dormers ? Thing.Dormer : Thing.Skylight, x, dormers ? down : down - 8));
                }
            }
        }
        else if (tiled && habit is Habit.City or Habit.Village or Habit.Sea && b.Kind != BuildingKind.Gate && wish < 0.8f)
        {
            float down = MathF.Round(slope.Length * 0.6f), west = slope.West(down - 16) + 20, east = slope.East(down - 16) - 20;
            foreach (float x in new[] { west + (east - west) * 0.18f, west + (east - west) * 0.82f })
                if (east - west > 70 && Clear(x, SkylightWidth / 2f + 3)) found.Add(new(Thing.Skylight, MathF.Round(x), down));
        }

        // The ridge: a lantern tower over a great hip, a Gym's flag, old towns' finials, a vane or an aerial on a home
        if (crowned) found.Add(new(Thing.Lantern, MathF.Round(slope.Middle), 0));
        if (gym) found.Add(new(Thing.Flag, MathF.Round(slope.Middle + (ridge > 60 ? ridge / 2f - 10 : 0)), 0));
        else if (gilded && ridge >= 24) found.Add(new(Thing.Finials, slope.Middle, 0));
        // The Center's dish, which joins every Center to every other, and the Mart's flag
        else if (b.Kind == BuildingKind.PokemonCenter && !b.Annex) found.Add(new(Thing.Dish, MathF.Round(slope.RidgeX0 + 8), 0));
        else if (b.Kind == BuildingKind.PokeMart && !b.Annex) found.Add(new(Thing.Flag, MathF.Round(slope.RidgeX1 - 6), 0));
        else if (!crowned && b.Kind == BuildingKind.House && ridge >= 30)
        {
            float at = Rand(b, 904), x = MathF.Round(slope.RidgeX1 - 8 - at * MathF.Min(26, ridge - 24)), pick = Rand(b, 905);
            if (!s.Gear.HasFlag(RoofGear.Spire) && !s.Gear.HasFlag(RoofGear.Needle))
                if (pick < 0.3f) found.Add(new(Thing.Vane, x, 0, (int)(at * 8)));
                else if (pick < (habit == Habit.City ? 0.8f : 0.58f)) found.Add(new(habit == Habit.City && at < 0.4f ? Thing.Dish : Thing.Aerial, x, 0));
        }

        // The tiles: here and there some that were put in new, or have grown old, or moss where the roof keeps damp
        if (tiled)
            for (int row = 0; row * 48 + PatchLength <= slope.Length; row++)
                for (int col = -12; col <= 12; col++)
                {
                    float down = row * 48 + 16 * (int)(Rand(b, 908, row * 31 + col) * 2), x = slope.Middle + 4 + col * 72 + 8 * (int)(Rand(b, 909, row * 31 + col) * 4) + (row % 2) * 32;
                    if (down + PatchLength > slope.Length || x - PatchWidth / 2f < slope.West(down) + 5 || x + PatchWidth / 2f > slope.East(down) - 5) continue;
                    float pick = Rand(b, 910, row * 31 + col);
                    if (pick > 0.62f) continue;
                    bool damp = habit == Habit.Old || b.Kind == BuildingKind.Shrine;
                    found.Add(new(damp && pick < 0.36f ? Thing.Moss : pick < 0.34f ? Thing.OldTiles : Thing.NewTiles, x, down, (int)(Rand(b, 911, row * 31 + col) * Patches)));
                }
        if (habit == Habit.Snow) found.Add(new(Thing.Icicles, slope.Middle, slope.Length));
        return found;
    }

    /// <summary>The part of a flat roof things stand on: inside its parapet, and south of what the style's own gear takes at the back.</summary>
    internal static (float X0, float X1, float Z0, float Z1) Deck(BuildingInfo b, BuildingStyle s)
    {
        int x0 = BuildingArt.Inset, x1 = b.Width * BuildingArt.Bay - BuildingArt.Inset, zF = b.Depth * BuildingArt.Bay;
        int zB = b.Shallow > 0 ? Math.Max(BuildingArt.Bay, zF - b.Shallow * BuildingArt.Bay) : BuildingArt.Bay;
        const RoofGear atTheBack = RoofGear.Vents | RoofGear.Mast | RoofGear.Dish | RoofGear.Globe | RoofGear.Stack;
        // (a tower's shaft stands on the back of its ground stage: BuildingModels.Stages)
        float back = b.Kind == BuildingKind.Tower && !b.Annex ? (zF - zB) * 0.45f + MathF.Min(zF - zB - 4, s.Shaft > 96 ? s.Shaft * 0.62f : 64) / 2f + 5 : (s.Gear & atTheBack) != 0 ? 30 : 6;
        return (x0 + 7, x1 - 7, zB + back, zF - 8);
    }

    private static List<Placed> Flat(BuildingInfo b, BuildingStyle s, Habit habit)
    {
        var found = new List<Placed>();
        const RoofGear crowned = RoofGear.GreatTree | RoofGear.Cooling | RoofGear.Turrets | RoofGear.Battlements | RoofGear.Pipes;
        if (s.Tiers > 0 || (s.Gear & crowned) != 0 || b.Kind is BuildingKind.Lighthouse or BuildingKind.Temple or BuildingKind.League or BuildingKind.Gate) return found;
        var (x0, x1, z0, z1) = Deck(b, s);
        float w = x1 - x0, d = z1 - z0;
        if (w < 50 || d < 34) return found;
        int across = Math.Max(1, (int)(w / CellWidth)), deep = Math.Max(1, (int)(d / CellDepth));
        bool tower = b.Kind == BuildingKind.Tower, home = b.Kind is BuildingKind.House or BuildingKind.Apartments or BuildingKind.Hotel, big = !tower && across * deep >= 6 && !b.Annex, snow = s.RoofColor.Equals(BuildingArt.SnowRoof);
        var set = snow ? new[] { Thing.Fan, Thing.Tank, Thing.Fan }
            : habit == Habit.Works ? new[] { Thing.Fan, Thing.Duct, Thing.Fan, Thing.Tank, Thing.Damp }
            : home ? new[] { Thing.Washing, Thing.Garden, Thing.Tank, Thing.Loft, Thing.Parasol, Thing.Damp, Thing.Panels }
            : b.Kind == BuildingKind.Shop || b.Kind == BuildingKind.PokeMart ? new[] { Thing.Parasol, Thing.Fan, Thing.Garden, Thing.Damp }
            : new[] { Thing.Fan, Thing.Panels, Thing.Garden, Thing.Duct, Thing.Damp, Thing.Parasol };
        var used = new HashSet<(int, int)>();
        int hut = (int)(Rand(b, 920) * across) % across, shift = (int)(Rand(b, 921) * set.Length), n = 0;
        (float X, float Z) At(float cx, float cz) => (MathF.Round(x0 + (cx + 0.5f) * w / across), MathF.Round(z0 + (cz + 0.5f) * d / deep));
        // Something a great roof has only one of takes two cells side by side, or four: a ball court over a school or a block of flats, a pad on an office's
        if (big && across >= 3 && deep >= 2 && !snow && habit != Habit.Works)
        {
            int cx = hut <= across / 2 ? across - 2 : 0, cz = deep - 2;
            var what = home || b.Kind is BuildingKind.School ? Thing.Court : Thing.Pad;
            var (ax, az) = At(cx + 0.5f, cz + 0.5f);
            found.Add(new(what, ax, az));
            for (int i = 0; i < 4; i++) used.Add((cx + i % 2, cz + i / 2));
        }
        for (int cz = 0; cz < deep; cz++)
            for (int cx = 0; cx < across; cx++)
            {
                if (used.Contains((cx, cz))) continue;
                var (x, z) = At(cx, cz);
                // The way up is at the back, on every roof with room for more than that
                if (cz == 0 && cx == hut && across * deep > 1 && !tower) { found.Add(new(Thing.Hut, x, z)); continue; }
                // The style's skylight lies in the front's east corner
                if (s.Gear.HasFlag(RoofGear.Skylight) && cz == deep - 1 && cx == across - 1) continue;
                float jx = MathF.Round((Rand(b, 922, cz * 31 + cx) - 0.5f) * MathF.Max(0, w / across - 66)), jz = MathF.Round((Rand(b, 923, cz * 31 + cx) - 0.5f) * MathF.Max(0, d / deep - 46));
                found.Add(new(set[(shift + n++) % set.Length], x + jx, z + jz, (int)(Rand(b, 924, cz * 31 + cx) * 8)));
            }
        return found;
    }

    // ------------------------------------------------------------------ building them

    /// <summary>Builds what a building's roof carries, the kit's origin the building's north-west corner at the foot of its front.</summary>
    public static void Add(KitBuilder kit, BuildingInfo b, BuildingStyle s, Architecture town, Func<Color, MeshBuilder> tilesOf)
    {
        if (kit.FineWalls != null) return;
        var slope = BuildingModels.SlopeOf(b, s, kit.VS);
        string colour = $"{s.RoofColor.R}.{s.RoofColor.G}.{s.RoofColor.B}";
        byte light = BuildingArt.WindowLight(b, s);
        foreach (var at in Of(b, s, town, kit.VS))
            if (slope is { } on) OnSlope(kit, b, s, on, at, colour, light, tilesOf);
            else OnDeck(kit, b, s, at);
    }

    private static void OnSlope(KitBuilder kit, BuildingInfo b, BuildingStyle s, BuildingModels.SouthSlope on, Placed at, string colour, byte light, Func<Color, MeshBuilder> tilesOf)
    {
        float x = at.X, y = on.Y(at.Down), z = on.Z(at.Down);
        float run = on.EaveZ - on.RidgeZ, rise = (on.RidgeY - on.EaveY) * kit.VS;
        var normal = Vector3.Normalize(new Vector3(0, run, rise));
        // Art lying on the slope from one distance below its ridge to another
        void Lie(Art art, float x0, float x1, float from, float to, float lift = 0.7f) =>
            kit.Quad(kit.At(x0, on.Y(to) + lift, on.Z(to)), kit.At(x1, on.Y(to) + lift, on.Z(to)), kit.At(x1, on.Y(from) + lift, on.Z(from)), kit.At(x0, on.Y(from) + lift, on.Z(from)), art, normal);
        switch (at.What)
        {
            case Thing.Dormer: Dormer(kit, s, x, y - 1.5f, z, colour, light); break;
            case Thing.Skylight:
                Lie(kit.Face($"roof.skylight.{light}", SkylightWidth, SkylightLength, c => PaintSkylight(c, light)), x - SkylightWidth / 2f, x + SkylightWidth / 2f, at.Down - SkylightLength, at.Down);
                break;
            case Thing.NewTiles or Thing.OldTiles or Thing.Moss:
                Lie(kit.Face($"roof.patch.{at.What}.{at.Look}.{colour}", PatchWidth, PatchLength, c => PaintPatch(c, at.What, at.Look, s.RoofColor)), x - PatchWidth / 2f, x + PatchWidth / 2f, at.Down, at.Down + PatchLength, 0.35f);
                break;
            case Thing.Chimney: BuildingModels.Chimney(kit, x, on.RidgeZ + 5, s.WallHeight, on.RidgeY); break;
            case Thing.Vane: kit.Sprite(kit.Frames("roof.vane", 21, 27, 8, 1.4f, PaintVane), x, on.RidgeZ + 1, on.RidgeY + 1); break;
            case Thing.Aerial: kit.Sprite(kit.Face("roof.aerial", 23, 25, PaintAerial), x, on.RidgeZ + 1, on.RidgeY + 1); break;
            case Thing.Dish: kit.Sprite(kit.Face("roof.dish", 24, 26, PaintDish), x, on.RidgeZ + 8, on.Y(8)); break;
            case Thing.Finials:
                foreach (int side in new[] { -1, 1 })
                    kit.Sprite(kit.Face($"roof.finial.{side}", 15, 15, c => PaintFinial(c, side)), side < 0 ? on.RidgeX0 + 6 : on.RidgeX1 - 6, on.RidgeZ + 2.2f, on.RidgeY);
                break;
            case Thing.Flag: kit.Sprite(kit.Frames($"roof.flag.{colour}.{(s.RoofColor.Equals(BuildingArt.SnowRoof) ? s.Accent.R * 7 + s.Accent.G : 0)}", 27, 37, 4, 6f, (c, f) => PaintFlag(c, f, s.RoofColor.Equals(BuildingArt.SnowRoof) ? s.Accent : s.RoofColor)), x + 9, on.RidgeZ + 1, on.RidgeY + 1); break;
            case Thing.Ventilator: kit.Sprite(kit.Frames("roof.ventilator", 16, 19, 3, 9f, PaintVentilator), x, on.RidgeZ + 2.2f, on.RidgeY - 1); break;
            case Thing.Lantern:
                {
                    // A little tower of glass astride the ridge, under a cap of the roof's own tiles, that burns after dark
                    const float half = LanternWidth / 2f;
                    float foot = on.RidgeY - 4, top = on.RidgeY + LanternRows - 4;
                    var face = kit.Face($"roof.lantern.{light}", LanternWidth, LanternRows, c => PaintLantern(c, light));
                    kit.Box(x - half, x + half, on.RidgeZ - half, on.RidgeZ + half, foot, top, south: face, west: face, east: face);
                    kit.Block("roof.lantern.sill", BuildingArt.StepStone, x - half - 2, x + half + 2, on.RidgeZ - half - 2, on.RidgeZ + half + 2, foot - 3, foot + 1);
                    BuildingModels.Cap(kit, tilesOf(s.RoofColor), x, on.RidgeZ, LanternWidth + 8, LanternWidth + 8, top - 1, LanternCap);
                    kit.Sprite(kit.Face("roof.lantern.ball", 6, 9, PaintBall), x, on.RidgeZ + 0.5f, top + LanternCap - 3);
                    break;
                }
            case Thing.Icicles:
                {
                    int width = (int)(on.X1 - on.X0);
                    // (in lengths of the art's own, the last cut short)
                    for (int from = 0; from < width; from += 64)
                    {
                        int wide = Math.Min(64, width - from);
                        kit.Card(on.X0 + from, on.X0 + from + wide, on.EaveZ + 0.4f, on.EaveY - 3 - 10, on.EaveY - 3, kit.Face($"roof.icicles.{wide}", wide, 10, PaintIcicles));
                    }
                    break;
                }
        }
    }

    // A dormer: a gabled front with its window, standing on the slope, and a small roof of two slopes behind it
    private static void Dormer(KitBuilder kit, BuildingStyle s, float x, float y, float z, string colour, byte light)
    {
        const float half = DormerWidth / 2f;
        const int eaves = 12, roof = 17;
        var front = kit.Face($"roof.dormer.{colour}.{light}", DormerWidth, DormerRows, c => PaintDormer(c, s.RoofColor, light));
        kit.Quad(kit.At(x - half, y, z), kit.At(x + half, y, z), kit.At(x + half, y + DormerRows, z), kit.At(x - half, y + DormerRows, z), front, KitBuilder.FrontNormal);
        var art = kit.Face($"roof.dormer.slope.{colour}", DormerDepth, roof, c => PaintDormerSlope(c, s.RoofColor));
        float low = y + eaves - 1, high = y + DormerRows - 1, zN = z - DormerDepth, zS = z + 1.5f, tall = (high - low) * kit.VS;
        var west = Vector3.Normalize(new Vector3(-tall, half, 0));
        kit.Quad(kit.At(x - half, low, zN), kit.At(x - half, low, zS), kit.At(x, high, zS), kit.At(x, high, zN), art, west);
        kit.Quad(kit.At(x + half, low, zS), kit.At(x + half, low, zN), kit.At(x, high, zN), kit.At(x, high, zS), art, west with { X = -west.X });
    }

    /// <summary>What stands on the slab at the top of a skyscraper (<see cref="BuildingModels.Stages"/>): two fans, and the hut its lift ends in.</summary>
    internal static void Crown(KitBuilder kit, float cx, float cz, float width, float depth, float y)
    {
        if (kit.FineWalls != null || width < 40 || depth < 24) return;
        float west = cx - width / 2f + 4;
        FanAt(kit, west + 12, cz + depth / 2f - 14, y);
        if (depth >= 50) FanAt(kit, west + 12, cz + depth / 2f - 40, y);
        kit.Block("roof.lift", Slab, cx + width / 2f - 25, cx + width / 2f - 4, cz - depth / 2f + 4, cz - depth / 2f + 24, y, y + 15);
    }

    private static void FanAt(KitBuilder kit, float fx, float fz, float y)
    {
        var top = kit.Frames("roof.fan", 24, 20, 4, 11f, PaintFan);
        var face = kit.Face("roof.fan.front", 24, 11, c => BuildingArt.PaintVent(c, top: false));
        var side = kit.Face("roof.fan.side", 20, 11, c => BuildingArt.PaintVent(c, top: false));
        kit.Box(fx - 12, fx + 12, fz - 10, fz + 10, y, y + 11, top, face, side, side);
    }

    private static void OnDeck(KitBuilder kit, BuildingInfo b, BuildingStyle s, Placed at)
    {
        float x = at.X, z = at.Down, y = s.WallHeight - 5;
        void Lie(Art art, float lift = 0.35f) => kit.Quad(kit.At(x - art.Width / 2f, y + lift, z + art.Height / 2f), kit.At(x + art.Width / 2f, y + lift, z + art.Height / 2f),
            kit.At(x + art.Width / 2f, y + lift, z - art.Height / 2f), kit.At(x - art.Width / 2f, y + lift, z - art.Height / 2f), art, Vector3.UnitY);
        void Fan(float fx, float fz) => FanAt(kit, fx, fz, y);
        switch (at.What)
        {
            case Thing.Hut:
                {
                    var wall = BuildingArt.TrimOf(s.Wall);
                    kit.Box(x - 21, x + 21, z - 14, z + 14, y, y + 28, south: kit.Face($"roof.hut.{wall.Base.R}.{wall.Base.G}.{wall.Base.B}", 42, 28, c => PaintHut(c, wall)),
                        west: kit.Face($"roof.hut.side.{wall.Base.R}.{wall.Base.G}.{wall.Base.B}", 28, 28, c => Pix.Raised(c, 0, 0, 28, 28, wall)),
                        east: kit.Face($"roof.hut.side.{wall.Base.R}.{wall.Base.G}.{wall.Base.B}", 28, 28, c => Pix.Raised(c, 0, 0, 28, 28, wall)));
                    kit.Block("roof.hut.slab", s.RoofColor.Equals(BuildingArt.SnowRoof) ? Tone.Of(226, 234, 246) : Slab, x - 24, x + 24, z - 17, z + 18, y + 28, y + 31);
                    // Boards to walk on from its door
                    if (z + 14 + 30 < Deck(b, s).Z1) { z += 14 + 15; Lie(kit.Face("roof.boards", 20, 30, PaintBoards)); }
                    break;
                }
            case Thing.Fan:
                Fan(x - (at.Look % 2 == 0 ? 15 : 0), z);
                if (at.Look % 2 == 0) Fan(x + 15, z);
                break;
            case Thing.Duct:
                {
                    kit.Block("roof.duct", Steel, x - 30, x + 18, z - 5, z + 5, y + 4, y + 13);
                    kit.Block("roof.duct.foot", Steel, x - 24, x - 20, z - 4, z + 4, y, y + 4);
                    kit.Block("roof.duct.foot", Steel, x + 8, x + 12, z - 4, z + 4, y, y + 4);
                    Fan(x + 24, z);
                    break;
                }
            case Thing.Tank: kit.Sprite(kit.Face($"roof.tank.{at.Look % 2}", 36, 47, c => PaintTank(c, at.Look % 2 == 0)), x, z + 12, y); break;
            case Thing.Garden:
                Lie(kit.Face($"roof.garden.{at.Look % 3}", 60, 40, c => PaintGarden(c, at.Look % 3)));
                kit.Sprite(kit.Face("roof.shrub", 20, 21, PaintShrub), x - 17, z - 2, y);
                kit.Sprite(kit.Face("roof.shrub", 20, 21, PaintShrub), x + (at.Look % 2 == 0 ? 18 : 3), z - 6, y);
                break;
            case Thing.Washing: kit.Sprite(kit.Frames($"roof.washing.{at.Look % 3}", 62, 37, 4, 4f, (c, f) => PaintWashing(c, f, at.Look % 3)), x, z + 4, y); break;
            case Thing.Court: Lie(kit.Face("roof.court", 128, 88, PaintCourt)); break;
            case Thing.Pad: Lie(kit.Face("roof.pad", 84, 84, PaintPad)); break;
            case Thing.Panels:
                for (int i = 0; i < 2; i++)
                {
                    float pz = z - 6 + i * 22;
                    var art = kit.Face("roof.panels", 56, 20, BuildingArt.PaintSolar);
                    // (tilted to the south on a low frame)
                    kit.Quad(kit.At(x - 28, y + 1, pz + 8), kit.At(x + 28, y + 1, pz + 8), kit.At(x + 28, y + 8, pz - 7), kit.At(x - 28, y + 8, pz - 7), art, Vector3.Normalize(new Vector3(0, 1f, 0.7f)));
                }
                break;
            case Thing.Parasol:
                Lie(kit.Face("roof.terrace", 60, 40, PaintTerrace));
                kit.Sprite(kit.Face($"roof.parasol.{at.Look % 4}", 32, 34, c => PaintParasol(c, at.Look % 4)), x - 13, z + 2, y);
                kit.Sprite(kit.Face($"roof.parasol.{(at.Look + 1) % 4}", 32, 34, c => PaintParasol(c, (at.Look + 1) % 4)), x + 14, z + 9, y);
                break;
            case Thing.Loft: kit.Sprite(kit.Face("roof.loft", 34, 35, PaintLoft), x, z + 8, y); break;
            case Thing.Damp: Lie(kit.Face($"roof.damp.{at.Look % 3}", 56, 34, c => PaintDamp(c, at.Look % 3))); break;
        }
    }

    // ------------------------------------------------------------------ the art

    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);
    private static readonly Tone Steel = Tone.Of(166, 178, 196), Iron = Tone.Of(98, 106, 122), Wood = Tone.Of(168, 120, 78), Dark = Tone.Of(112, 78, 56), Leaf = Tone.Of(82, 156, 82),
        Lawn = Tone.Of(112, 186, 92), Gold = Tone.Of(206, 168, 84), Slab = Tone.Of(196, 200, 210), White = Tone.Of(236, 232, 224), Deckwood = Tone.Of(186, 142, 96), Copper = Tone.Of(110, 164, 150);

    internal static void PaintDormer(PixelCanvas c, Color roof, byte light)
    {
        int w = c.Width, h = c.Height, mid = w / 2;
        var tile = Tone.Of(PixelCanvas.Shadow(roof, 0.12f));
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                // Under the gable's two boards: they fall 11 rows over half its width
                float edge = MathF.Abs(x + 0.5f - mid) * 11f / mid;
                if (y < 11 ? y < edge - 0.5f : x < 3 || x >= w - 3) continue;
                bool board = y < 12 && y < edge + 3.2f;
                c.SetRaw(x, y, board ? (y < edge + 1f ? tile.Light : tile.Base) : y == 12 || y < 12 && y < edge + 4.4f ? White.Dark : x == 3 && y > 11 ? White.Light : x == w - 4 && y > 11 ? White.Dark : White.Base);
            }
        // The window, its sill under it
        c.Rect(mid - 7, 8, 14, 13, White.Light);
        BuildingArt.Glass(c, mid - 6, 9, 12, 10, light);
        c.VLine(mid, 9, 10, White.Light); c.VLine(mid - 1, 9, 10, White.Light);
        c.HLine(mid - 8, 20, 16, White.Dark); c.HLine(mid - 8, 19, 16, White.Light);
        c.HLine(3, h - 1, w - 6, tile.Deep); c.HLine(3, h - 2, w - 6, White.Dark);
    }

    internal static void PaintDormerSlope(PixelCanvas c, Color roof)
    {
        if (roof.Equals(BuildingArt.SnowRoof)) { var sheet = BuildingArt.RoofTiles(roof); for (int y = 0; y < c.Height; y++) for (int x = 0; x < c.Width; x++) c.SetRaw(x, y, sheet.Get(x + 8, y + 8)); return; }
        var t = Tone.Of(roof);
        for (int y = 0; y < c.Height; y++) for (int x = 0; x < c.Width; x++) c.SetRaw(x, y, y == 0 ? t.Light : BuildingArt.TileTexel(x, y - 1 + 8, t, t.Deep));
    }

    internal static void PaintSkylight(PixelCanvas c, byte light)
    {
        Pix.Raised(c, 0, 0, c.Width, c.Height, Iron);
        BuildingArt.Glass(c, 2, 2, 8, c.Height - 5, light);
        BuildingArt.Glass(c, 12, 2, 8, c.Height - 5, light);
    }

    /// <summary>A stretch of a roof's own tiles in another shade, whole tiles in the roof's own rows, so that nothing of it shows a seam.</summary>
    internal static void PaintPatch(PixelCanvas c, Thing what, int look, Color roof)
    {
        var joint = Tone.Of(roof).Deep;
        var t = what switch
        {
            Thing.NewTiles => Tone.Of(PixelCanvas.Light1(roof, 0.2f)),
            Thing.OldTiles => Tone.Of(PixelCanvas.Shadow(roof, 0.13f)),
            _ => Tone.Of(PixelCanvas.Mix(roof, Rgb(92, 134, 82), 0.56f))
        };
        for (int y = 0; y < c.Height; y++)
            for (int x = 0; x < c.Width; x++)
            {
                int row = y / 8, tile = (x + row % 2 * 4) / 8;
                // (the art's middle is a tile's edge in the even rows, as the roof's middle is: its width is seven tiles)
                float dx = (tile + 0.5f - row % 2 * 0.5f - c.Width / 16f) / (c.Width / 16f), dy = (row + 0.5f - c.Height / 16f) / (c.Height / 16f);
                bool whole = (tile * 8 - row % 2 * 4) >= 0 && (tile * 8 - row % 2 * 4) + 8 <= c.Width;
                if (!whole || dx * dx * 0.9f + dy * dy * 0.7f + GroundBaker.Rand01(tile, row, 930 + look) * 0.75f > 1f) continue;
                c.SetRaw(x, y, BuildingArt.TileTexel(x, y, t, what == Thing.Moss ? t.Deep : joint));
            }
    }

    // A bird on an arrow, seen from the side, half turned and end on
    private static readonly string[][] VaneArt =
    {
        new[] { "............XX...", "...........XXXX..", "X..........XXXXX.", "XX........XXXX...", ".XXX....XXXXXX...", ".XXXXXXXXXXXXX...", "..XXXXXXXXXXX....", "....XXXXXXXX.....", "........X........", ".X............X..", "XXXXXXXXXXXXXXXXX", ".X............X.." },
        new[] { "........XX.......", ".......XXXX......", "....X..XXXXX.....", "....XX.XXXX......", ".....XXXXXX......", ".....XXXXXX......", "......XXXXX......", ".......XXX.......", "........X........", "....X......X.....", "...XXXXXXXXXX....", "....X......X....." },
        new[] { "........X........", ".......XXX.......", ".......XXX.......", ".......XXX.......", "......XXXXX......", "......XXXXX......", ".......XXX.......", ".......XXX.......", "........X........", ".......XXX.......", ".......XXX.......", "........X........" }
    };

    internal static void PaintVane(PixelCanvas c, int frame)
    {
        int mid = c.Width / 2, h = c.Height;
        c.VLine(mid, 13, h - 13, Iron.Base); c.VLine(mid + 1, 13, h - 13, Iron.Dark);
        c.HLine(mid - 5, 19, 12, Iron.Base); c.Rect(mid - 6, 18, 2, 3, Iron.Light); c.Rect(mid + 6, 18, 2, 3, Iron.Light);
        // How it stands through its eight frames: to one side for most of them, then round and back
        var (art, back) = (frame % 8) switch { 2 or 7 => (1, false), 5 => (2, false), 6 => (1, true), _ => (0, false) };
        var rows = VaneArt[art];
        for (int y = 0; y < rows.Length; y++)
            for (int i = 0; i < rows[y].Length; i++)
            {
                if (rows[y][i] != 'X') continue;
                bool top = y == 0 || rows[y - 1][i] != 'X';
                c.SetRaw(mid + (back ? 8 - i : i - 8), 1 + y, y < 9 ? (top ? Copper.Light : y > 5 ? Copper.Dark : Copper.Base) : Iron.Light);
            }
        Pix.Outline(c);
    }

    internal static void PaintAerial(PixelCanvas c)
    {
        int mid = c.Width / 2;
        c.VLine(mid, 2, c.Height - 2, Iron.Base); c.VLine(mid + 1, 2, c.Height - 2, Iron.Dark);
        c.HLine(2, 5, c.Width - 4, Iron.Base); c.HLine(2, 6, c.Width - 4, Iron.Dark);
        for (int i = 0; i < 6; i++) c.VLine(2 + i * 4 - (i == 5 ? 2 : 0), 2 + i % 2, 8 - i % 2 * 2, Iron.Light);
        c.HLine(mid - 4, 13, 10, Iron.Base);
    }

    /// <summary>A dish turned up to the south-east: a pale rim, the bowl darker toward its upper left where it is deepest, and the arm that holds what it listens with.</summary>
    internal static void PaintDish(PixelCanvas c)
    {
        c.Rect(9, 17, 3, 9, Iron.Base); c.VLine(11, 17, 9, Iron.Dark); c.Rect(6, 23, 9, 3, Iron.Base); c.HLine(6, 25, 9, Iron.Dark);
        for (int y = 0; y < 20; y++)
            for (int x = 0; x < 20; x++)
            {
                float dx = (x + 0.5f - 10.5f) / 9.2f, dy = (y + 0.5f - 10f) / 8.8f, r = dx * dx + dy * dy, deep = (x - 8) * (x - 8) + (y - 7) * (y - 7);
                if (r > 1f) continue;
                c.SetRaw(x, y, r > 0.76f ? (dx + dy > 0.3f ? Steel.Dark : Steel.Light) : deep < 18 ? Iron.Light : deep < 60 ? Steel.Dark : Steel.Base);
            }
        for (int i = 0; i < 8; i++) c.Rect(8 + i, 7 + i, 2, 1, Iron.Dark);
        c.Rect(14, 13, 4, 4, Iron.Base); c.Rect(14, 13, 4, 1, Iron.Light);
        Pix.Outline(c);
    }

    /// <summary>The end of an old roof's ridge: a gilded tile that curls up and in, as a fish's tail does.</summary>
    internal static void PaintFinial(PixelCanvas c, int side)
    {
        void At(int x, int y, int w, int h, Color col) => c.Rect(side < 0 ? x : c.Width - x - w, y, w, h, col);
        At(2, 9, 11, 5, Gold.Base); At(2, 12, 11, 2, Gold.Dark); At(1, 5, 5, 6, Gold.Base); At(2, 2, 4, 4, Gold.Base); At(5, 1, 4, 2, Gold.Base); At(4, 3, 2, 5, Gold.Light);
        At(7, 9, 4, 1, Gold.Light);
        Pix.Outline(c);
    }

    internal static void PaintFlag(PixelCanvas c, int frame, Color colour)
    {
        var t = Tone.Of(colour);
        c.Rect(2, 3, 2, c.Height - 3, Steel.Base); c.VLine(3, 3, c.Height - 3, Steel.Dark); c.Rect(1, 1, 4, 3, Gold.Base);
        for (int x = 0; x < 21; x++)
        {
            int wave = (int)MathF.Round(MathF.Sin((x / 21f * 1.5f - frame / 4f) * MathF.Tau) * MathF.Min(1.6f, x * 0.16f));
            bool dip = MathF.Cos((x / 21f * 1.5f - frame / 4f) * MathF.Tau) < -0.2f && x > 3;
            for (int y = 0; y < 14; y++)
            {
                bool band = y is >= 5 and <= 8;
                c.SetRaw(4 + x, 5 + y + wave, band ? (dip ? White.Dark : White.Base) : dip ? t.Dark : y == 0 ? t.Light : t.Base);
            }
        }
        Pix.Outline(c);
    }

    internal static void PaintLantern(PixelCanvas c, byte light)
    {
        Pix.Raised(c, 0, 0, c.Width, c.Height, White);
        for (int i = 0; i < 3; i++) BuildingArt.Glass(c, 2 + i * 8, 3, 6, c.Height - 6, light);
    }

    internal static void PaintBall(PixelCanvas c)
    {
        c.Rect(2, 0, 2, 9, Gold.Base); c.Rect(1, 3, 4, 4, Gold.Base); c.Rect(1, 3, 2, 2, Gold.Light); c.HLine(1, 6, 4, Gold.Dark);
    }

    internal static void PaintVentilator(PixelCanvas c, int frame)
    {
        c.Rect(5, 13, 6, 6, Steel.Base); c.VLine(10, 13, 6, Steel.Dark); c.VLine(5, 13, 6, Steel.Light);
        for (int y = 1; y < 14; y++)
        {
            float r = MathF.Sqrt(MathF.Max(0, 1 - (y - 7.5f) * (y - 7.5f) / 44f)) * 6.6f;
            for (int x = 0; x < 16; x++)
                if (MathF.Abs(x + 0.5f - 8f) <= r) c.SetRaw(x, y, ((x + frame * 2) % 6) switch { 0 or 1 => Steel.Light, 2 or 3 => Steel.Base, _ => Steel.Dark });
        }
        c.HLine(5, 1, 6, Steel.Light); c.HLine(4, 13, 8, Steel.Dark);
        Pix.Outline(c);
    }

    internal static void PaintIcicles(PixelCanvas c)
    {
        Color pale = Rgb(236, 244, 252), blue = Rgb(176, 206, 238);
        c.HLine(0, 0, c.Width, pale);
        for (int i = 0; i * 5 + 3 <= c.Width; i++)
        {
            int length = 3 + (int)(GroundBaker.Rand01(i, 0, 941) * 7);
            if (GroundBaker.Rand01(i, 0, 942) < 0.2f) continue;
            for (int y = 1; y < Math.Min(length, c.Height); y++) { int wide = y < length * 0.45f ? 3 : 2; for (int x = 0; x < wide; x++) c.SetRaw(i * 5 + x, y, x == wide - 1 ? blue : pale); }
        }
    }

    // ---- on a flat roof

    internal static void PaintFan(PixelCanvas c, int frame)
    {
        Pix.Raised(c, 0, 0, c.Width, c.Height, Steel);
        float cx = c.Width / 2f, cy = c.Height / 2f;
        for (int y = 1; y < c.Height - 1; y++)
            for (int x = 1; x < c.Width - 1; x++)
            {
                float dx = x + 0.5f - cx, dy = y + 0.5f - cy, r = MathF.Sqrt(dx * dx + dy * dy);
                if (r > 8.4f) continue;
                float a = (MathF.Atan2(dy, dx) / MathF.Tau * 4f + frame / 4f + 8f) % 1f;
                c.SetRaw(x, y, r > 7.3f ? Steel.Dark : r < 2.2f ? Iron.Light : a < 0.5f ? Iron.Base : Iron.Dark);
            }
    }

    internal static void PaintHut(PixelCanvas c, Tone wall)
    {
        Pix.Raised(c, 0, 0, c.Width, c.Height, wall);
        c.Rect(0, 0, c.Width, 3, wall.Dark);
        c.Rect(8, 7, 14, 21, Iron.Dark); Pix.Raised(c, 9, 8, 12, 20, Tone.Of(94, 132, 148)); c.Rect(18, 17, 2, 3, Gold.Base);
        c.Rect(27, 9, 10, 10, White.Base); BuildingArt.Glass(c, 28, 10, 8, 8, ArtSheet.PublicLight);
        c.HLine(26, 19, 12, wall.Light); c.HLine(26, 20, 12, wall.Dark);
    }

    internal static void PaintBoards(PixelCanvas c)
    {
        for (int y = 0; y + 5 <= c.Height; y += 6) Pix.Raised(c, 0, y, c.Width, 5, Deckwood);
    }

    internal static void PaintTank(PixelCanvas c, bool wood)
    {
        int w = c.Width;
        foreach (int x in new[] { 5, 16, w - 8 }) { c.Rect(x, 32, 3, 15, Iron.Base); c.VLine(x + 2, 32, 15, Iron.Dark); }
        c.HLine(5, 39, w - 10, Iron.Dark); c.HLine(5, 40, w - 10, Iron.Base);
        c.Rect(3, 31, w - 6, 3, Iron.Base); c.HLine(3, 33, w - 6, Iron.Dark);
        var t = wood ? Wood : Steel;
        c.Rect(4, 10, w - 8, 21, t.Base); c.Rect(4, 10, 5, 21, t.Light); c.Rect(w - 10, 10, 6, 21, t.Dark);
        if (wood) for (int x = 9; x < w - 10; x += 5) c.VLine(x, 10, 21, t.Dark);
        foreach (int y in new[] { 14, 25 }) { c.HLine(4, y, w - 8, Iron.Base); c.HLine(4, y + 1, w - 8, Iron.Dark); }
        var cap = wood ? Dark : Tone.Of(132, 146, 170);
        for (int y = 0; y < 9; y++) { int half = 3 + y * (w / 2 - 3) / 8; c.Rect(w / 2 - half, 1 + y, half * 2, 1, cap.Base); c.Rect(w / 2 - half, 1 + y, Math.Max(2, half / 2), 1, cap.Light); c.Rect(w / 2 + half - half / 2, 1 + y, half / 2, 1, cap.Dark); }
        Pix.Outline(c);
    }

    private static readonly Color[] Blooms = { Rgb(232, 84, 88), Rgb(250, 208, 84), Rgb(236, 128, 184), Rgb(248, 246, 238), Rgb(142, 116, 222) };

    internal static void PaintGarden(PixelCanvas c, int look)
    {
        int w = c.Width, h = c.Height;
        Pix.Raised(c, 0, 0, w, h, Wood);
        c.Rect(2, 2, w - 4, h - 4, Lawn.Base);
        c.HLine(2, 2, w - 4, Lawn.Dark); c.HLine(2, 3, w - 4, Lawn.Dark);
        // A bed of flowers along the front, two by two, and stones across the lawn
        c.Rect(4, h - 12, w - 8, 8, Tone.Of(140, 100, 72).Base); c.HLine(4, h - 12, w - 8, Tone.Of(140, 100, 72).Dark);
        for (int i = 0; i * 6 + 9 < w - 4; i++) { c.Rect(5 + i * 6, h - 11, 5, 6, Leaf.Base); c.Rect(6 + i * 6, h - 10 + i % 2, 3, 3, Blooms[(i / 2 + look) % Blooms.Length]); }
        for (int i = 0; i < 4; i++) Pix.Raised(c, 23 + i * 9, 13 + i % 2 * 3, 7, 5, Slab);
        for (int i = 0; i < 4; i++) c.Rect(5 + i * 5, 20 + i * 7 % 6, 3, 1, Lawn.Light);
    }

    internal static void PaintShrub(PixelCanvas c)
    {
        Pix.Disc(c, 2, 1, 16, Leaf.Dark); Pix.Disc(c, 2, 1, 14, Leaf.Base); Pix.Disc(c, 4, 2, 7, Leaf.Light);
        c.Rect(8, 16, 4, 4, Dark.Base);
        Pix.Outline(c);
    }

    internal static void PaintWashing(PixelCanvas c, int frame, int look)
    {
        int w = c.Width, h = c.Height;
        foreach (int x in new[] { 2, w - 5 }) { c.Rect(x, 2, 3, h - 2, Iron.Base); c.VLine(x + 2, 2, h - 2, Iron.Dark); c.Rect(x - 1, 4, 5, 2, Iron.Dark); }
        c.HLine(4, 5, w - 9, White.Dark);
        Color[] cloth = { Rgb(244, 242, 236), Rgb(112, 160, 218), Rgb(232, 110, 96), Rgb(250, 212, 112), Rgb(156, 200, 142), Rgb(214, 156, 206) };
        int at = 7;
        for (int i = 0; at < w - 14; i++)
        {
            var t = Tone.Of(cloth[(i * 2 + look * 3) % cloth.Length]);
            int wide = 7 + (i + look) % 3 * 2, long_ = 13 + (i * 5 + look) % 3 * 5;
            if (at + wide > w - 7) break;
            for (int y = 0; y < long_; y++)
            {
                // It swings out more the lower it hangs, each cloth a little after the one before it
                int swing = (int)MathF.Round(MathF.Sin((frame / 4f - i * 0.17f) * MathF.Tau) * y / long_ * 1.8f);
                for (int x = 0; x < wide; x++) c.SetRaw(at + x + swing, 6 + y, x == 0 ? t.Light : x >= wide - 2 || y == long_ - 1 ? t.Dark : t.Base);
            }
            at += wide + 3;
        }
        Pix.Outline(c);
    }

    internal static void PaintCourt(PixelCanvas c)
    {
        int w = c.Width, h = c.Height;
        var outer = Tone.Of(86, 150, 132); var inner = Tone.Of(196, 104, 84);
        c.Rect(0, 0, w, h, outer.Base); c.HLine(0, 0, w, outer.Dark); c.HLine(0, h - 1, w, outer.Light);
        var line = Rgb(222, 220, 218);
        c.Rect(10, 10, w - 20, h - 20, line); c.Rect(12, 12, w - 24, h - 24, inner.Base);
        c.Rect(w / 2 - 1, 12, 2, h - 24, line);
        Ring(c, w / 2f, h / 2f, 13f, 2f, line);
        foreach (int side in new[] { 0, 1 })
        {
            int x = side == 0 ? 12 : w - 12 - 20;
            c.Rect(x, h / 2 - 13, 20, 26, line); c.Rect(x + (side == 0 ? 0 : 2), h / 2 - 11, 18, 22, outer.Base);
        }
    }

    private static void Ring(PixelCanvas c, float cx, float cy, float r, float thick, Color col)
    {
        for (int y = 0; y < c.Height; y++)
            for (int x = 0; x < c.Width; x++)
            {
                float d = MathF.Sqrt((x + 0.5f - cx) * (x + 0.5f - cx) + (y + 0.5f - cy) * (y + 0.5f - cy));
                if (d <= r && d > r - thick) c.SetRaw(x, y, col);
            }
    }

    internal static void PaintPad(PixelCanvas c)
    {
        int w = c.Width, h = c.Height;
        var t = Tone.Of(108, 118, 140); var paint = Rgb(206, 206, 214);
        Pix.Raised(c, 0, 0, w, h, t);
        Ring(c, w / 2f, h / 2f, 34f, 4f, Rgb(222, 178, 78));
        foreach (int x in new[] { w / 2 - 14, w / 2 + 8 }) c.Rect(x, h / 2 - 17, 6, 34, paint);
        c.Rect(w / 2 - 14, h / 2 - 3, 28, 6, paint);
        // A lamp at each corner
        foreach (int x in new[] { 5, w - 10 }) foreach (int y in new[] { 5, h - 10 }) { c.Rect(x, y, 5, 5, Rgb(255, 236, 160)); Pix.Lit(c, x, y, 5, 5, ArtSheet.PublicLight); }
    }

    internal static void PaintTerrace(PixelCanvas c)
    {
        for (int y = 0; y < c.Height; y += 5) c.Rect(0, y, c.Width, 5, y / 5 % 2 == 0 ? Deckwood.Base : PixelCanvas.Shadow(Deckwood.Base, 0.08f));
        for (int y = 4; y < c.Height; y += 5) c.HLine(0, y, c.Width, Deckwood.Dark);
    }

    internal static void PaintParasol(PixelCanvas c, int look)
    {
        int w = c.Width, mid = w / 2;
        var t = Tone.Of(new[] { Rgb(226, 88, 80), Rgb(74, 138, 214), Rgb(226, 160, 74), Rgb(86, 170, 132) }[look % 4]);
        c.Rect(mid - 1, 14, 2, 20, Iron.Base);
        c.Rect(mid - 7, 25, 14, 3, White.Base); c.HLine(mid - 7, 27, 14, White.Dark);
        foreach (int x in new[] { 3, w - 8 }) { c.Rect(x, 26, 5, 2, Wood.Base); c.Rect(x, 28, 1, 5, Wood.Dark); c.Rect(x + 4, 28, 1, 5, Wood.Dark); c.Rect(x == 3 ? x : x + 4, 21, 1, 6, Wood.Base); }
        for (int y = 0; y < 15; y++)
        {
            int half = (int)MathF.Round(MathF.Sqrt(MathF.Max(0, 1 - (14 - y) * (14 - y) / 200f)) * 14f);
            for (int x = -half; x < half; x++)
            {
                int gore = (int)MathF.Floor((x / (float)Math.Max(1, half) + 1f) * 2.999f);
                c.SetRaw(mid + x, 1 + y, gore % 2 == 0 ? (y > 11 ? t.Dark : gore == 0 ? t.Light : t.Base) : y > 11 ? White.Dark : White.Base);
            }
        }
        Pix.Outline(c);
    }

    internal static void PaintLoft(PixelCanvas c)
    {
        int w = c.Width;
        foreach (int x in new[] { 5, w - 8 }) { c.Rect(x, 26, 3, 9, Dark.Base); }
        c.Rect(3, 11, w - 6, 16, Wood.Base); c.Rect(3, 11, 2, 16, Wood.Light); c.Rect(w - 6, 11, 3, 16, Wood.Dark); c.HLine(3, 26, w - 6, Wood.Dark);
        for (int i = 0; i < 3; i++) { c.Rect(6 + i * 8, 15, 6, 7, Dark.Dark); c.HLine(6 + i * 8, 22, 6, Wood.Light); }
        // Two that live there
        c.Rect(8, 18, 4, 4, Rgb(214, 218, 228)); c.Rect(9, 16, 2, 2, Rgb(150, 160, 184)); c.Rect(24, 18, 4, 4, Rgb(214, 218, 228)); c.Rect(25, 16, 2, 2, Rgb(150, 160, 184));
        var tile = Tone.Of(196, 92, 72);
        for (int y = 0; y < 11; y++) { int half = 5 + y * (w / 2 - 6) / 10; c.Rect(w / 2 - half, 1 + y, half * 2, 1, y % 4 == 3 ? tile.Dark : tile.Base); }
        c.HLine(w / 2 - 5, 1, 10, tile.Light);
        Pix.Outline(c);
    }

    /// <summary>Where the rain stands on a flat roof after everything else has dried: two flat shades of the roof's own grey.</summary>
    internal static void PaintDamp(PixelCanvas c, int look)
    {
        Color rim = Rgb(156, 162, 180), wet = Rgb(140, 150, 176);
        for (int y = 0; y < c.Height; y += 2)
            for (int x = 0; x < c.Width; x += 2)
            {
                float dx = (x + 1 - c.Width / 2f) / (c.Width / 2f), dy = (y + 1 - c.Height / 2f) / (c.Height / 2f);
                float far = MathF.Sqrt(dx * dx + dy * dy) + (SoftCanvas.Noise(x / 11f + look * 9f, y / 9f, 951) - 0.5f) * 0.7f;
                if (far < 0.86f) c.Rect(x, y, 2, 2, far < 0.6f ? wet : rim);
            }
    }
}
