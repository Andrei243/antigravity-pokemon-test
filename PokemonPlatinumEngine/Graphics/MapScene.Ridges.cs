using System;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

// The broken edges of rock (style guide, "Livelier land", "Mountains"): a tile some of whose cells are gone is laid in runs of
// cells, those that stand at its own height and those that show the ground beside it, with a face wherever one meets the other.
internal sealed partial class MapScene
{
    private const float CellSize = 1f / Ridges.Cells;

    // A tile with cells gone, laid run by run; false where it is whole and laid as every other is
    private bool AddBroken(MeshBuilder b, int tx, int ty, float top)
    {
        var cut = Ridges.CutOf(Map, tx, ty);
        if (!cut.Any) return false;
        float tilesW = ground.Width, tilesH = ground.Height;
        for (int row = 0; row < Ridges.Cells; row++)
            for (int column = 0; column < Ridges.Cells;)
            {
                int kind = KindOf(cut, column, row), end = column + 1;
                while (end < Ridges.Cells && KindOf(cut, end, row) == kind) end++;
                float x0 = column * CellSize, x1 = end * CellSize, z0 = row * CellSize, z1 = z0 + CellSize;
                float At(float x, float z) => kind < 0 ? top : cut.Ground(kind, x, z);
                float u0 = (tx + x0 - ground.X) / tilesW, u1 = (tx + x1 - ground.X) / tilesW, v0 = (ty + z0 - ground.Y) / tilesH, v1 = (ty + z1 - ground.Y) / tilesH;
                b.Quad(new(tx + x0, At(x0, z1), ty + z1), new(tx + x1, At(x1, z1), ty + z1), new(tx + x1, At(x1, z0), ty + z0), new(tx + x0, At(x0, z0), ty + z0),
                    new(u0, v1), new(u1, v1), new(u1, v0), new(u0, v0), Color.White, Up);
                column = end;
            }
        return true;
    }

    // What a cell of a tile is: one that stands (-1), or the ground of a side
    private static int KindOf(in Ridges.Cut cut, int column, int row) => cut.Has(column, row) ? cut.Side(column, row) : -1;

    /// <summary>
    /// The faces along one side of a tile where it or the tile beyond has cells gone there:
    /// cell by cell, from what stands on this side down to what shows on the other. False where both are whole along it.
    /// </summary>
    private bool BrokenFaces(MeshBuilder face, int tx, int ty, int dx, int dy, float topA, float topB, float lowA, float lowB, float wide)
    {
        var own = Ridges.CutOf(Map, tx, ty);
        var other = Ridges.CutOf(Map, tx + dx, ty + dy);
        if (!own.Any && !other.Any) return false;
        const int last = Ridges.Cells - 1;
        // (along the side, from the west or the north)
        int Mine(int i) => dy != 0 ? KindOf(own, i, dy == 1 ? last : 0) : dx == 1 ? KindOf(own, last, i) : KindOf(own, 0, i);
        int Theirs(int i) => dy != 0 ? KindOf(other, i, dy == 1 ? 0 : last) : dx == 1 ? KindOf(other, 0, i) : KindOf(other, last, i);
        float Top(int kind, float at) => kind < 0 ? topA + (topB - topA) * at : dy != 0 ? own.Ground(kind, at, dy == 1 ? 1f : 0f) : own.Ground(kind, dx == 1 ? 1f : 0f, at);
        float Low(int kind, float at) => kind < 0 ? lowA + (lowB - lowA) * at : dy != 0 ? other.Ground(kind, at, dy == 1 ? 0f : 1f) : other.Ground(kind, dx == 1 ? 0f : 1f, at);
        for (int i = 0; i < Ridges.Cells;)
        {
            int mine = Mine(i), theirs = Theirs(i), end = i + 1;
            while (end < Ridges.Cells && Mine(end) == mine && Theirs(end) == theirs) end++;
            float a = i * CellSize, b = end * CellSize;
            Side(face, tx, ty, dx, dy, dy == 1 || dx == 1 ? Ridges.Cells : 0, i, end, Top(mine, a), Top(mine, b), Low(theirs, a), Low(theirs, b), wide);
            i = end;
        }
        return true;
    }

    // The faces within a broken tile: between a cell and a lower one beside it, whether the higher stands or shows higher ground than
    // the other does (a corner over a step: with only the standing cells' faces the sky's green showed through)
    private void InnerFaces(MeshBuilder face, int tx, int ty, float top, float wide)
    {
        var cut = Ridges.CutOf(Map, tx, ty);
        if (!cut.Any) return;
        // (those that look north are never seen, but the sun is: without them its light came through a broken corner in stripes)
        foreach (var (dx, dy) in Ways)
            for (int line = 0; line < Ridges.Cells - 1; line++)
                for (int i = 0; i < Ridges.Cells;)
                {
                    // The cell on this side of the line and the one beyond it, going the way the face looks
                    int Here(int n) => dy == 1 ? KindOf(cut, n, line) : dy == -1 ? KindOf(cut, n, line + 1) : dx == 1 ? KindOf(cut, line, n) : KindOf(cut, line + 1, n);
                    int Beyond(int n) => dy == 1 ? KindOf(cut, n, line + 1) : dy == -1 ? KindOf(cut, n, line) : dx == 1 ? KindOf(cut, line + 1, n) : KindOf(cut, line, n);
                    int here = Here(i), beyond = Beyond(i), end = i + 1;
                    while (end < Ridges.Cells && Here(end) == here && Beyond(end) == beyond) end++;
                    if (here != beyond)
                    {
                        float at = (line + 1) * CellSize, a = i * CellSize, b = end * CellSize;
                        float Height(int kind, float along) => kind < 0 ? top : dy != 0 ? cut.Ground(kind, along, at) : cut.Ground(kind, at, along);
                        Side(face, tx, ty, dx, dy, line + 1, i, end, Height(here, a), Height(here, b), Height(beyond, a), Height(beyond, b), wide);
                    }
                    i = end;
                }
    }

    private static readonly (int X, int Y)[] Ways = { (0, 1), (1, 0), (-1, 0), (0, -1) };

    // One upright piece on a line of cells of a tile, from one cell to another along it: its tops and its feet at the two ends
    private void Side(MeshBuilder face, int tx, int ty, int dx, int dy, int line, int from, int to, float topA, float topB, float lowA, float lowB, float wide)
    {
        if (topA - lowA < 0.02f && topB - lowB < 0.02f) return;
        float a = from * CellSize, b = to * CellSize, at = line * CellSize, length = b - a;
        if (dy == 1) Face(face, new(tx + a, 0, ty + at), topA, lowA, new(tx + b, 0, ty + at), topB, lowB, South, tx + a, wide, length);
        else if (dy == -1) Face(face, new(tx + b, 0, ty + at), topB, lowB, new(tx + a, 0, ty + at), topA, lowA, -South, tx + a, wide, length);
        else if (dx == 1) Face(face, new(tx + at, 0, ty + b), topB, lowB, new(tx + at, 0, ty + a), topA, lowA, Vector3.UnitX, ty + a, wide, length);
        else Face(face, new(tx + at, 0, ty + a), topA, lowA, new(tx + at, 0, ty + b), topB, lowB, -Vector3.UnitX, ty + a, wide, length);
    }
}
