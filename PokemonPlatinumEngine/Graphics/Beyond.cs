using System;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The land past a map's edge (style guide, "Livelier land", "Past the edge"): the sea goes on, a wood goes on, rock goes on into a
/// wood, where the picture had ended in one flat green. Sixteen tiles of it on every side, drawn as chunks of their own; nobody
/// walks there and nothing of it is in the map. GPU-free and the same every time.
/// </summary>
internal static class Beyond
{
    /// <summary>How far the land goes on past the edge, in tiles: past what the camera sees from any tile that is walked.</summary>
    public const int Rim = 16;

    /// <summary>Whether a map's land goes on past its edge: the open country of a streamed map, never a cave, a room, the void or the sea floor.</summary>
    public static bool GoesOn(Map map) => map.IsStreamed && !map.IsIndoors && !map.IsCave && !map.IsVoid && !map.IsUnderwater && !Summit.Is(map);

    /// <summary>The tile of the map nearest to one past its edge.</summary>
    public static (int X, int Y) Nearest(Map map, int x, int y) => (Math.Clamp(x, 0, map.Width - 1), Math.Clamp(y, 0, map.Height - 1));

    /// <summary>What lies at a tile past the edge, by the tile of the map nearest to it.</summary>
    public static TileType TypeAt(Map map, int x, int y)
    {
        var (cx, cy) = Nearest(map, x, y);
        int off = Math.Max(Math.Abs(x - cx), Math.Abs(y - cy));
        // (where the one ground gives way to the wood it does so raggedly)
        float ragged = SoftCanvas.Noise(x / 2.7f, y / 2.7f, 1601) * 2.6f;
        var edge = map.GetGroundTile(cx, cy);
        return edge switch
        {
            TileType.Water or TileType.Path or TileType.Paving or TileType.Sand or TileType.Ice or TileType.Planks or TileType.Walkway => edge,
            TileType.Rock or TileType.Snow or TileType.Marsh => off <= 1f + ragged ? edge : TileType.Tree,
            TileType.Grass or TileType.TallGrass or TileType.FlowerGrass or TileType.LedgeDown or TileType.LedgeLeft or TileType.LedgeRight => off <= ragged - 0.4f ? TileType.Grass : TileType.Tree,
            _ => TileType.Tree
        };
    }
}
