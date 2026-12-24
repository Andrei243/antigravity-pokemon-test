using System;
using System.IO;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.OpenWorld;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>The undergrowth, the balloons and the rooms one stands in (style guide, "Undergrowth", "Balloons", "Rooms in the round").</summary>
public class OpenClutterTests
{
    private static BakedChunk[] Chunks(string region, int most)
    {
        string baked = Path.Combine(OpenRegions.FolderOf(RegionDatabase.Get(region)!)!, "baked");
        return Directory.GetFiles(Path.Combine(baked, "0")).OrderBy(f => f, StringComparer.Ordinal)
            .Where((_, i) => i % 9 == 0).Take(most).Select(f => { using var s = File.OpenRead(f); return BakedChunk.Read(s); }).Where(c => c.Level == 0).ToArray();
    }

    [Theory]
    [InlineData("Paldea")]
    [InlineData("Galar")]
    public void TheUndergrowthIsTheSameEveryTimeAndStandsOnItsOwnGround(string region)
    {
        var chunks = Chunks(region, 40);
        Assert.NotEmpty(chunks);
        int all = 0;
        foreach (var chunk in chunks)
        {
            var pieces = OpenClutter.Of(chunk);
            Assert.Equal(pieces, OpenClutter.Of(chunk));
            all += pieces.Count;
            Assert.True(pieces.Count < 2500, $"{pieces.Count} pieces on one chunk");
            // What a chunk paved or trodden all over holds is nothing
            if (chunk.Covers.All(c => c is OpenCover.Paving or OpenCover.Path or OpenCover.CaveFloor)) Assert.Empty(pieces);
            Assert.All(pieces, p => Assert.InRange(p.Scale, 0.3f, 2.6f));
        }
        Assert.True(all > 50, $"only {all}");
    }

    [Fact]
    public void EveryKindHasAMeshOfItsOwnThatIsWhole()
    {
        foreach (var kind in Enum.GetValues<OpenClutterKind>())
        {
            var mesh = OpenTreeArt.Clutter(kind, OpenSeasonLook.Default);
            Assert.InRange(mesh.VertexCount / 3, 20, 400);
            Assert.All(mesh.Vertices, v => Assert.True(float.IsFinite(v.X + v.Y + v.Z) && v.Length() < 4f, $"{kind}: {v}"));
        }
        for (int i = 0; i < OpenTreeArt.Balloons; i++) Assert.All(OpenTreeArt.Balloon(i).Vertices, v => Assert.InRange(v.Y, 0f, 17.5f));
    }

    [Fact]
    public void OnlyTheOpenRegionsRoomsAreStoodIn()
    {
        Assert.True(RoomInTheRound.Is(MapDatabase.Get("CaboPoco_PlayersHouse_1F")));
        Assert.True(RoomInTheRound.Is(MapDatabase.Get("Postwick_PlayersHouse_1F")));
        Assert.False(RoomInTheRound.Is(MapDatabase.Get("PlayerHouse")));
        Assert.Equal(MapScene.IndoorPitchDeg, MapScene.PitchOf(MapDatabase.Get("PlayerHouse")));
        Assert.Equal("Paldea", RoomInTheRound.HouseOf(MapDatabase.Get("CaboPoco_PlayersHouse_1F")));
        Assert.Null(RoomInTheRound.HouseOf(MapDatabase.Get("PlayerHouse")));
    }

    [Fact]
    public void TheCameraStaysUnderTheCeilingAndBetweenTheWallsWhereverThePlayerStands()
    {
        foreach (string name in new[] { "CaboPoco_PlayersHouse_1F", "Mesagoza_AcademyHall", "Postwick_HopsHouse", "VatraNucului_FishermansHut" })
        {
            var map = MapDatabase.Get(name);
            var frame = RoomFrame.Of(map);
            float ceiling = RoomInTheRound.WallHeight / 32f * MapScene.VerticalScaleOf(map);
            float west = frame.Center.X - frame.Width / 2f, east = frame.Center.X + frame.Width / 2f;
            for (int y = 0; y < map.Height; y++)
                for (int x = (int)west; x < east; x++)
                {
                    var (at, target) = RoomInTheRound.Camera(frame, x + 0.5f, y + 0.5f, 0f);
                    Assert.InRange(at.Y, 1.5f, ceiling - 0.1f);
                    Assert.InRange(at.X, west + 0.3f, east - 0.3f);
                    Assert.True(at.Z > target.Z + 2f);
                }
        }
    }
}
