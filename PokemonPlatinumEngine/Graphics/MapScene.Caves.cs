using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>What stands in a cave (style guide, "Caves", "What stands in a cave"): cards of its kind's sheet, and the light of those that glow.</summary>
internal sealed partial class MapScene
{
    /// <summary>What stands on the open country's rock and lies on the lawn under the trees (style guide, "Livelier land", "Crags and the edges of woods").</summary>
    private void AddCrags(MeshBatches batches)
    {
        var bare = batches.For(SceneTextures.CragThingsIn(Land), MeshPass.Ground);
        bool winter = Season == Core.Season.Winter;
        // (nothing stands where a prop does)
        var taken = new HashSet<(int, int)>();
        foreach (var prop in Map.Props)
            if (prop.X < content.Right && prop.Y < content.Bottom && prop.X + prop.Width > content.X && prop.Y + prop.Depth > content.Y)
                for (int y = prop.Y - 1; y <= prop.Y + prop.Depth; y++)
                    for (int x = prop.X - 1; x <= prop.X + prop.Width; x++) taken.Add((x, y));
        var own = winter || !Ridges.On(Map) ? null : Heights.Of(RegionId);
        var heights = own == null ? null : batches.For(SceneTextures.HeightThings, MeshPass.Ground);
        for (int ty = content.Y; ty < content.Bottom; ty++)
            for (int tx = content.X; tx < content.Right; tx++)
            {
                if (taken.Contains((tx, ty)) || MapStructures.IsBuildingTile(Map, tx, ty)) continue;
                // A thing of the region's own on its heights, in place of what grows there
                if (heights != null && Heights.On(Map, own!, tx, ty) is { } high)
                {
                    float left = (int)high.Thing / (float)Heights.Cells, right = ((int)high.Thing + 1) / (float)Heights.Cells, at = Y(tx + 0.5f, ty + 0.5f), up = Heights.CellTall / 32f * VS, wide = Heights.Cell / 32f;
                    if (high.Mirrored) (left, right) = (right, left);
                    heights.Quad(new(high.X, at, high.Z), new(high.X + wide, at, high.Z), new(high.X + wide, at + up, high.Z), new(high.X, at + up, high.Z),
                        new(left, 1), new(right, 1), new(right, 0), new(left, 0), Color.White, Vector3.Normalize(new Vector3(0, 0.8f, 0.6f)));
                    if (Heights.LightOf(high.Thing) is not null)
                    {
                        float reach = 1.3f, x = high.X + wide / 2f, z = high.Z + 0.35f;
                        batches.For(SceneTextures.LampGlow, MeshPass.Light).Quad(new(x - reach, at + 0.03f, z + reach), new(x + reach, at + 0.03f, z + reach), new(x + reach, at + 0.03f, z - reach), new(x - reach, at + 0.03f, z - reach),
                            new(0, 1), new(1, 1), new(1, 0), new(0, 0), new Color(110, 110, 110, 255), Up);
                    }
                    continue;
                }
                bool snowed = winter || Lying(tx, ty);
                var things = snowed ? batches.For(SceneTextures.SnowThingsIn(Land), MeshPass.Ground) : bare;
                if ((Crags.OnRock(Map, tx, ty, snowed) ?? (snowed || Map.AreaAt(tx, ty)?.Snowbound == true ? null : Crags.UnderTrees(Map, tx, ty))) is not { } it) continue;
                float u0 = (int)it.Thing / (float)Crags.Cells, u1 = ((int)it.Thing + 1) / (float)Crags.Cells, foot = Y(tx + 0.5f, ty + 0.5f), tall = Crags.CellTall / (float)Crags.Cell * VS;
                if (it.Mirrored) (u0, u1) = (u1, u0);
                things.Quad(new(it.X, foot, it.Z), new(it.X + 1f, foot, it.Z), new(it.X + 1f, foot + tall, it.Z), new(it.X, foot + tall, it.Z),
                    new(u0, 1), new(u1, 1), new(u1, 0), new(u0, 0), Color.White, Vector3.Normalize(new Vector3(0, 0.8f, 0.6f)));
            }
    }

    private void AddCaveThings(MeshBatches batches)
    {
        if (Map.CaveLook != CaveLook.Rock) return;
        var kind = CaveKinds.Of(Map);
        var things = batches.For(SceneTextures.CaveThings(kind), MeshPass.Ground);
        var light = batches.For(SceneTextures.SoftGlow, MeshPass.Light);
        var glow = CaveKinds.GlowOf(kind);
        for (int ty = content.Y; ty < content.Bottom; ty++)
            for (int tx = content.X; tx < content.Right; tx++)
            {
                if (CaveKinds.On(Map, kind, tx, ty) is not { } it) continue;
                float u0 = (int)it.Thing / (float)CaveArt.Cells, u1 = ((int)it.Thing + 1) / (float)CaveArt.Cells, foot = Y(tx + 0.5f, ty + 0.5f), tall = CaveArt.CellTall / (float)CaveArt.Cell * VS;
                if (it.Mirrored) (u0, u1) = (u1, u0);
                var normal = Vector3.Normalize(new Vector3(0, 0.8f, 0.6f));
                things.Quad(new(it.X, foot, it.Z), new(it.X + 1f, foot, it.Z), new(it.X + 1f, foot + tall, it.Z), new(it.X, foot + tall, it.Z),
                    new(u0, 1), new(u1, 1), new(u1, 0), new(u0, 0), Color.White, normal);
                // (ice's small shards throw none: on so pale a floor it burned out)
                if (!it.Glows || kind == CaveKind.Ice && it.Thing == CaveKinds.Thing.Shards) continue;
                // A round pool of its light on what it stands on
                float reach = it.Thing switch { CaveKinds.Thing.Torch => 2.6f, CaveKinds.Thing.Cluster => 1.8f, _ => 1f }, at = it.Thing == CaveKinds.Thing.Torch ? it.Z + 0.7f : it.Z;
                float x = it.X + 0.5f, y = foot + 0.02f;
                var tint = it.Thing == CaveKinds.Thing.Torch ? new Color(255, 160, 78, 96) : new Color(glow.R, glow.G, glow.B, (byte)((it.Thing == CaveKinds.Thing.Cluster ? 120 : 70) * (kind == CaveKind.Ice ? 1 : 2) / 2));
                light.Quad(new(x - reach, y, at + reach), new(x + reach, y, at + reach), new(x + reach, y, at - reach), new(x - reach, y, at - reach),
                    new(0, 1), new(1, 1), new(1, 0), new(0, 0), tint, Up);
            }
    }
}
