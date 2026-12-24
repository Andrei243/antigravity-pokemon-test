using System;
using System.Numerics;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

// The houses of the open regions, each region's own (style guide, "Rooms in the round"): their walls and what hangs on them
internal static partial class RoomInTheRound
{
    /// <summary>Whose house a room is, or null for a room that is no house or a region with no walls of its own.</summary>
    public static string? HouseOf(Map map) =>
        map.Interior == InteriorStyle.House && Is(map) && RegionDatabase.RegionOfMap(map.Name)?.Id is "Paldea" or "Galar" or "Carpathia" ? RegionDatabase.RegionOfMap(map.Name)!.Id : null;

    private static Color Rgb(int r, int g, int b) => new((byte)r, (byte)g, (byte)b, (byte)255);

    /// <summary>A house's wall, the whole of its height: seven tiles make a pattern 32 texels wide, so lengths meet without a seam.</summary>
    public static void PaintHouse(PixelCanvas c, string region)
    {
        int h = c.Height;
        for (int y = 0; y < h; y++)
            for (int x = 0; x < c.Width; x++)
            {
                int up = h - 1 - y;                 // from the floor
                c.SetRaw(x, y, region switch { "Paldea" => Paldea(x, y, up), "Galar" => Galar(x, y, up), _ => Carpathia(x, y, up) });
            }
    }

    private static bool Mottled(int x, int y) => ((x / 5 * 7 + y / 4 * 13) * 2654435761L >> 7 & 15) == 0;

    // Warm plaster over a dado of glazed tiles, a wooden rail at its top and a beam under the ceiling
    private static Color Paldea(int x, int y, int up)
    {
        if (y < 9) return y == 0 ? Rgb(150, 104, 70) : y == 8 ? Rgb(92, 60, 42) : (x / 9 + y / 3) % 5 == 0 ? Rgb(120, 80, 54) : Rgb(130, 88, 60);
        if (up < 4) return up == 3 ? Rgb(214, 128, 84) : Rgb(180, 96, 62);
        if (up < 36)
        {
            // Tiles of 16: a blue star with a yellow heart in white, a blue line round
            int tx = (x + 8) % 16 - 8, ty = (up - 4) % 16 - 8;
            int ax = Math.Abs(tx * 2 + 1) / 2, ay = Math.Abs(ty * 2 + 1) / 2;
            if (ax == 8 || ay == 8 || tx == -8 || ty == -8) return Rgb(206, 210, 214);
            if (ax + ay <= 2) return Rgb(240, 190, 70);
            if (ax + ay <= 5 || ax == ay && ax < 6) return Rgb(52, 96, 168);
            if (ax + ay >= 12) return Rgb(92, 146, 200);
            return Rgb(244, 244, 238);
        }
        if (up < 40) return up == 39 ? Rgb(170, 118, 80) : up == 36 ? Rgb(96, 62, 44) : Rgb(138, 92, 62);
        return y < 12 ? Rgb(222, 206, 180) : Mottled(x, y) ? Rgb(246, 234, 210) : Rgb(250, 240, 220);
    }

    // Sprigged paper over tall panels of dark oak, a plate rail between them and a cornice
    private static Color Galar(int x, int y, int up)
    {
        if (y < 7) return y == 0 ? Rgb(250, 246, 236) : y == 6 ? Rgb(196, 188, 170) : Rgb(236, 230, 216);
        if (up < 5) return up == 4 ? Rgb(120, 78, 54) : Rgb(74, 46, 36);
        if (up < 46)
        {
            int px = x % 16, py = up - 5;
            if (px is 0) return Rgb(136, 90, 62);
            if (px is 15) return Rgb(66, 42, 34);
            bool inset = px >= 3 && px <= 12 && py >= 4 && py <= 36;
            return inset ? px == 3 || py == 36 ? Rgb(66, 42, 34) : px == 12 || py == 4 ? Rgb(136, 90, 62) : Rgb(112, 72, 52) : Rgb(102, 66, 48);
        }
        if (up < 51) return up == 50 ? Rgb(150, 102, 70) : up == 46 ? Rgb(60, 38, 32) : Rgb(116, 76, 54);
        int row = (y - 7) / 16, mx = (x + row % 2 * 16) % 32 - 16, my = (y - 7) % 16 - 8;
        if (y == 7) return Rgb(136, 158, 134);
        if (mx * mx + my * my <= 5) return Rgb(236, 206, 190);
        if (mx * mx + my * my <= 1 + 9 && my >= 0) return Rgb(218, 160, 150);
        if (mx is 3 or 4 && my is 4 or 5 || mx is -5 or -4 && my is 4 or 3 || mx == 0 && my is > 3 and < 7) return Rgb(104, 136, 104);
        return Rgb(168, 190, 160);
    }

    // Whitewash with a woven band at the height of the eye, a blue foot as the villages paint it, and log ends under the ceiling
    private static Color Carpathia(int x, int y, int up)
    {
        if (y < 11)
        {
            int px = x % 16 - 8;
            return y == 0 ? Rgb(150, 106, 72) : y == 10 ? Rgb(84, 56, 40) : px * px + (y - 5) * (y - 5) < 16 ? px * px + (y - 5) * (y - 5) < 4 ? Rgb(176, 128, 86) : Rgb(154, 108, 72) : Rgb(110, 74, 52);
        }
        if (up < 3) return Rgb(70, 86, 120);
        if (up < 20) return up == 19 ? Rgb(136, 162, 200) : Rgb(96, 128, 178);
        if (up >= 50 && up < 66)
        {
            // Cross-stitch: diamonds in red on linen between two black lines
            int v = up - 58, u = x % 16 - 8, d = Math.Abs(u * 2 + 1) / 2 + Math.Abs(v * 2 + 1) / 2;
            if (up is 50 or 65) return Rgb(44, 34, 40);
            if (up is 51 or 64) return Rgb(186, 44, 48);
            return d <= 1 ? Rgb(44, 34, 40) : d is 3 or 4 or 7 ? Rgb(196, 48, 50) : Rgb(244, 236, 220);
        }
        return y < 14 ? Rgb(216, 212, 202) : Mottled(x, y) ? Rgb(238, 235, 226) : Rgb(246, 243, 235);
    }

    /// <summary>What hangs along a house's two side walls, over the height of its furniture: a piece every three tiles or so.</summary>
    public static void HangOnTheWalls(KitBuilder kit, string region, int left, int right, int back, int westEnd, int eastEnd)
    {
        for (int side = 0; side < 2; side++)
        {
            int end = side == 0 ? westEnd : eastEnd, n = 0;
            for (int z = back + 44; z + 40 < end; z += 88, n++)
            {
                int kind = (n + side) % 3;
                var art = kit.Face($"hang.{region}.{kind}", 40, 40, c => PaintHanging(c, region, kind));
                float x = side == 0 ? left + 0.6f : right - 0.6f;
                const int foot = 56;
                if (side == 0) kit.Quad(kit.At(x, foot, z + 40), kit.At(x, foot, z), kit.At(x, foot + 40, z), kit.At(x, foot + 40, z + 40), art, Vector3.UnitX, kit.Flat);
                else kit.Quad(kit.At(x, foot, z), kit.At(x, foot, z + 40), kit.At(x, foot + 40, z + 40), kit.At(x, foot + 40, z), art, -Vector3.UnitX, kit.Flat);
            }
        }
    }

    private static void PaintHanging(PixelCanvas c, string region, int kind)
    {
        for (int y = 0; y < 40; y++)
            for (int x = 0; x < 40; x++) c.SetRaw(x, y, new Color(0, 0, 0, 0));
        void Disc(float cx, float cy, float r, Color col) { for (int y = 0; y < 40; y++) for (int x = 0; x < 40; x++) if ((x - cx) * (x - cx) + (y - cy) * (y - cy) <= r * r) c.SetRaw(x, y, col); }
        if (kind == 0)
        {
            // Three plates, each region's glaze
            var rim = region switch { "Paldea" => Rgb(52, 96, 168), "Galar" => Rgb(150, 60, 64), _ => Rgb(40, 110, 84) };
            var heart = region switch { "Paldea" => Rgb(240, 180, 60), "Galar" => Rgb(60, 80, 130), _ => Rgb(196, 90, 40) };
            foreach (var (px, py, r) in new[] { (20f, 11f, 10f), (9.5f, 29f, 9f), (30.5f, 29f, 9f) })
            {
                Disc(px + 0.7f, py + 1f, r, Rgb(120, 96, 80)); Disc(px, py, r, rim); Disc(px, py, r - 2f, Rgb(246, 242, 230)); Disc(px, py, r - 4.5f, rim); Disc(px, py, r - 6f, heart);
            }
            return;
        }
        if (kind == 1)
        {
            // A cloth on a rod: a shawl, a tartan, a woven rug
            c.Rect(1, 1, 38, 2, Rgb(110, 74, 50));
            for (int y = 3; y < 38; y++)
                for (int x = 4; x < 36; x++)
                {
                    if (y >= 35 && x % 3 == 0) continue;
                    c.SetRaw(x, y, region switch
                    {
                        "Galar" => x % 11 < 4 && y % 11 < 4 ? Rgb(40, 52, 74) : x % 11 < 4 || y % 11 < 4 ? Rgb(96, 58, 70) : x % 11 == 7 || y % 11 == 7 ? Rgb(236, 206, 110) : Rgb(156, 52, 54),
                        "Paldea" => y % 9 < 2 ? Rgb(244, 232, 200) : y % 18 < 9 ? Rgb(214, 92, 58) : Rgb(232, 160, 62),
                        _ => Math.Abs(x - 20) + Math.Abs(y - 19) is var d && d < 5 ? Rgb(244, 226, 180) : d % 8 < 3 ? Rgb(34, 30, 40) : y < 7 || y > 31 ? Rgb(40, 100, 74) : Rgb(176, 38, 44)
                    });
                }
            return;
        }
        // A picture of the region in a wide frame
        c.Rect(0, 4, 40, 32, Rgb(98, 64, 44)); c.Rect(1, 5, 38, 30, Rgb(160, 112, 72)); c.Rect(4, 8, 32, 24, Rgb(150, 202, 236));
        for (int x = 4; x < 36; x++)
        {
            float t = (x - 4) / 31f;
            int far = (int)(region switch { "Paldea" => 9 + 4 * MathF.Sin(t * 7f), "Galar" => 8 + 3 * MathF.Sin(t * 5f + 1f), _ => 5 + 12 * MathF.Abs(MathF.Sin(t * 6.5f + 0.4f)) });
            int near = (int)(6 + 3 * MathF.Sin(t * 4f + 2f));
            for (int y = 31; y > 31 - far - 4 && y >= 8; y--) c.SetRaw(x, y, region == "Paldea" ? Rgb(206, 160, 104) : region == "Galar" ? Rgb(110, 160, 100) : 31 - y > 12 ? Rgb(244, 246, 250) : Rgb(112, 124, 150));
            for (int y = 31; y > 31 - near; y--) c.SetRaw(x, y, region == "Paldea" ? Rgb(126, 160, 78) : Rgb(74, 128, 74));
        }
        Disc(29f, 13f, 2.6f, Rgb(255, 238, 170));
        c.Rect(12, 21, 6, 5, Rgb(250, 244, 230)); c.Rect(11, 19, 8, 2, region == "Galar" ? Rgb(70, 74, 100) : Rgb(196, 78, 52));
    }
}
