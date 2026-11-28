using System;
using System.Numerics;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// Carpathia's roof gear (plan 46 · CP17; style guide, the Plateau's row and "Kinds of building"): the plateau's roofs'
/// eyes on both slopes of a gable, the wooden church's belfry and needle spire over its west end, and the painted
/// church's drum tower on its ridge. Measured in texels as the rest of the kit; no GPU calls.
/// </summary>
internal static partial class BuildingModels
{
    /// <summary>How high the wooden church's belfry tower rises over its ridge, its open belfry's rows and its needle's, in rows.</summary>
    public const int BelfryRise = 40, BelfryRows = 16, NeedleRows = 150, PinnacleRows = 24;

    /// <summary>How high the painted church's drum rises over its ridge, and its cap, in rows.</summary>
    public const int DrumRise = 40, DrumCap = 60, DrumSize = 46;

    /// <summary>The castle's corner towers: how wide, how far over its walls' top they stand and how tall their caps are, in texels and rows.</summary>
    public const int CastleTowerSize = 56, CastleTowerRise = 76, CastleTowerCap = 64;

    /// <summary>
    /// The plateau's roofs' eyes: on the south slope one to every two bays a third of the way up and one fewer between them
    /// two thirds up, and the same on the north slope where the roof is seen from every side. Each a face of the art
    /// (<see cref="BuildingArt.PaintRoofEye"/>) laid just above the tiles, so its slit's glass glows as a window's does.
    /// </summary>
    private static void RoofEyes(KitBuilder kit, BuildingStyle s, float rx0, float rx1, Pitch p, (float Y, float Z) south, (float Y, float Z) north,
        float ridgeY, float zMid, float half, int eave, Vector3 southN, Vector3 northN, bool allSides)
    {
        var art = kit.Face($"roofeye.{s.RoofColor.R}.{s.RoofColor.G}.{s.RoofColor.B}", BuildingArt.EyeWidth, BuildingArt.EyeRows, c => BuildingArt.PaintRoofEye(c, s.RoofColor));
        int lower = Math.Max(1, (int)((rx1 - rx0) / BuildingArt.Bay) / 2);
        const float w = BuildingArt.EyeWidth / 2f;

        void Slope((float Y, float Z) foot, float length, Vector3 normal, bool fromNorth)
        {
            Vector3 On(float x, float t) => kit.At(x, foot.Y + (ridgeY - foot.Y) * t + 0.8f, foot.Z + (zMid - foot.Z) * t);
            float dt = BuildingArt.EyeRows / length;
            foreach (var (count, t, offset) in new[] { (lower, 0.3f, 0.5f), (lower - 1, 0.62f, 1f) })
                for (int i = 0; i < count; i++)
                {
                    float x = rx0 + (i + offset) * (rx1 - rx0) / lower;
                    if (fromNorth) kit.Quad(On(x + w, t), On(x - w, t), On(x - w, t + dt), On(x + w, t + dt), art, normal);
                    else kit.Quad(On(x - w, t), On(x + w, t), On(x + w, t + dt), On(x - w, t + dt), art, normal);
                }
        }

        Slope(south, p.Slope, southN, false);
        if (allSides) Slope(north, p.Slope * (half + BackEave) / p.Run, northN, true);
    }

    /// <summary>
    /// The wooden church's tower over its west end: a shaft of logs from inside the roof to over the ridge, an open belfry
    /// a little wider over that, and a needle spire of shingles with a small pinnacle at each corner of its foot.
    /// </summary>
    private static void Belfry(KitBuilder kit, BuildingStyle s, BuildingTargets targets, int x0, float zMid, int h, float ridgeY)
    {
        const int size = 30;
        float bx0 = x0 + 10, cx = bx0 + size / 2f;
        float y = ridgeY + BelfryRise;
        Stage(kit, s with { Window = WindowKind.Slit, Band = false }, "belfry.shaft", bx0, bx0 + size, zMid - size / 2f, zMid + size / 2f, h - 5, y);
        // The open belfry, four texels wider each way
        const int open = size + 8;
        var face = kit.Face($"belfry.open.{open}", open, BelfryRows, BuildingArt.PaintBelfry);
        kit.Box(cx - open / 2f, cx + open / 2f, zMid - open / 2f, zMid + open / 2f, y, y + BelfryRows, south: face, west: face, east: face, north: face);
        y += BelfryRows;
        var tiles = targets.RoofTiles(s.RoofColor);
        // The needle's foot as wide as the belfry, its four pinnacles standing just outside its corners
        Cap(kit, tiles, cx, zMid, open - 4, open - 4, y, NeedleRows);
        foreach (float dx in new[] { -1f, 1f })
            foreach (float dz in new[] { -1f, 1f })
                Cap(kit, tiles, cx + dx * (open / 2f - 1), zMid + dz * (open / 2f - 1), 12, 12, y, PinnacleRows);
    }

    /// <summary>The painted church's drum: a tower of its fresco on the middle of the ridge, arched windows round it, under a pointed cap of shingles.</summary>
    private static void DrumTower(KitBuilder kit, BuildingStyle s, BuildingTargets targets, float cx, float zMid, int h, float ridgeY)
    {
        const int size = DrumSize;
        float top = ridgeY + DrumRise;
        Stage(kit, s with { Band = false, Window = WindowKind.Arched }, "drum", cx - size / 2f, cx + size / 2f, zMid - size / 2f, zMid + size / 2f, h - 5, top);
        Cap(kit, targets.RoofTiles(s.RoofColor), cx, zMid, size + 10, size + 10, top, DrumCap);
    }
}
