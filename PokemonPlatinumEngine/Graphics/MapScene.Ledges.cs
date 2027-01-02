using System;
using System.Numerics;
using PokemonPlatinumEngine.Overworld;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

// Ledges (style guide, "Livelier land", "Banks and ledges"): a low bank that swells and wanders along its run and comes up out
// of the ground at its ends. Its top is the ground itself, raised: the lawn's patches, a cave's floor and a season's snow run
// on over it.
internal sealed partial class MapScene
{
    private static bool IsLedge(TileType type) => type is TileType.LedgeDown or TileType.LedgeLeft or TileType.LedgeRight;

    // What stands beside a run's end: more of the same ledge or something solid holds it at its height, open ground lets it run out
    private bool Holds(int x, int y, TileType type) => !Map.InBounds(x, y) || Map.GetGroundTile(x, y) == type || Map.IsSolid(x, y) && !IsLedge(Map.GetGroundTile(x, y));

    private void AddBanks(MeshBuilder lawn, MeshBatches batches)
    {
        float plain = 0.375f * VS;
        CaveKind? kind = Map.IsCave && Map.CaveLook == CaveLook.Rock ? CaveKinds.Of(Map) : null;
        var ownFace = batches.For(kind is { } hewn ? SceneTextures.CaveLedge(hewn) : Map.IsCave ? SceneTextures.RockLedgeFace : SceneTextures.LedgeFaceIn(Palette, Land));
        var ownTufts = Map.IsCave ? null : batches.For(SceneTextures.LawnTuftIn(Palette), MeshPass.Ground);
        float wide = Map.IsCave ? 1f : Turf.FaceTiles;
        const int n = Turf.Lengths;
        float tilesW = ground.Width, tilesH = ground.Height;
        Vector2 Uv(Vector3 p) => new((p.X - ground.X) / tilesW, (p.Z - ground.Y) / tilesH);
        void Top(Vector3 a, Vector3 b, Vector3 c, Vector3 d, Vector3 normal) => lawn.Quad(a, b, c, d, Uv(a), Uv(b), Uv(c), Uv(d), Color.White, normal);

        for (int ty = content.Y; ty < content.Bottom; ty++)
            for (int tx = content.X; tx < content.Right; tx++)
            {
                var type = Map.GetGroundTile(tx, ty);
                if (!IsLedge(type)) continue;
                bool snowed = !Map.IsCave && Lying(tx, ty);
                var face = snowed ? batches.For(SceneTextures.LedgeFaceIn(SeasonPalette.Winter, Land)) : ownFace;
                var tufts = snowed ? batches.For(SceneTextures.LawnTuftIn(SeasonPalette.Winter), MeshPass.Ground) : ownTufts;
                bool side = type != TileType.LedgeDown;
                // Measured along the run (eastward, or southward for one hopped to a side) and across it, from the side one comes from
                int along = side ? ty : tx, line = side ? tx : ty;
                bool first = side ? Holds(tx, ty - 1, type) : Holds(tx - 1, ty, type), last = side ? Holds(tx, ty + 1, type) : Holds(tx + 1, ty, type);
                float g = Y(tx + 0.5f, ty + 0.5f);
                Vector3 At(float run, float across, float height) => !side ? new(tx + run, g + height, ty + across)
                    : new(type == TileType.LedgeLeft ? tx + 1 - across : tx + across, g + height, ty + run);
                var forward = !side ? South : type == TileType.LedgeLeft ? -Vector3.UnitX : Vector3.UnitX;
                var slope = Vector3.Normalize(Up - forward * 0.7f);

                (float Run, float Back, float Crest, float Front, float Height) Border(int i)
                {
                    int b = along * n + i;
                    float share = MathF.Min(first ? 1f : Turf.Taper(i), last ? 1f : Turf.Taper(n - i)), front = 0.62f + Turf.Wander(b, line);
                    return (i / (float)n, 0.12f + Turf.Wander(b, line + 1000), MathF.Min(0.36f, front - 0.16f), front, plain * share * Turf.Swell(b, line));
                }
                for (int i = 0; i < n; i++)
                {
                    var (p, q) = (Border(i), Border(i + 1));
                    Top(At(p.Run, p.Back, 0f), At(q.Run, q.Back, 0f), At(q.Run, q.Crest, q.Height), At(p.Run, p.Crest, p.Height), slope);
                    Top(At(p.Run, p.Crest, p.Height), At(q.Run, q.Crest, q.Height), At(q.Run, q.Front, q.Height), At(p.Run, p.Front, p.Height), Up);
                    float u0 = (along + p.Run) / wide, u1 = (along + q.Run) / wide;
                    face.Quad(At(p.Run, p.Front + 0.02f, 0f), At(q.Run, q.Front + 0.02f, 0f), At(q.Run, q.Front, q.Height), At(p.Run, p.Front, p.Height),
                        new(u0, 1f), new(u1, 1f), new(u1, 1f - MathF.Min(1f, q.Height / plain)), new(u0, 1f - MathF.Min(1f, p.Height / plain)), Color.White, forward);
                }
                // The end of a run that something holds, where the camera sees it: its profile in the face's own earth
                void End(int i, Vector3 normal)
                {
                    var e = Border(i);
                    face.Quad(At(e.Run, e.Crest, 0f), At(e.Run, e.Front, 0f), At(e.Run, e.Front, e.Height), At(e.Run, e.Crest, e.Height),
                        new(0f, 1f), new(0.3f / wide, 1f), new(0.3f / wide, 0f), new(0f, 0f), Color.White, normal);
                }
                bool Runs(int x, int y) => Map.InBounds(x, y) && Map.GetGroundTile(x, y) == type;
                if (last && !(side ? Runs(tx, ty + 1) : Runs(tx + 1, ty))) End(n, side ? South : Vector3.UnitX);
                if (first && !side && !Runs(tx - 1, ty)) End(0, -Vector3.UnitX);

                // Grass stands along the brink here and there
                if (tufts == null) continue;
                for (int k = 0; k < 2; k++)
                {
                    if (Rand(tx, ty, 1513 + k) > 0.42f) continue;
                    var e = Border(2 + (int)(Rand(tx, ty, 1515 + k) * (n - 3)));
                    var foot = At(e.Run, e.Front - 0.05f, e.Height);
                    TreeModels.Card(tufts, foot.X - 0.2f, foot.Z, 0.4f, 0.3f * VS, 0f, 1f, foot.Y - 0.01f);
                }
            }
    }
}
