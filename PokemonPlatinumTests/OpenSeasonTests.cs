using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using OpenWorldBake;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.OpenWorld;
using Raylib_cs;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// Plan 46 · CP16, seasons in the open world (style guide, "Seasons in the open world"): the looks' numbers, nothing
/// of a region without seasons moved, the baker's season covers and the reader's, and the zones' rows by season. On the
/// seasons lab (tools/OpenWorldBake/worlds/carpathia_seasons) and the open test world. GPU-free.
/// </summary>
public class OpenSeasonTests
{
    static string World(string name) => Path.Combine(Repository.Root, "tools", "OpenWorldBake", "worlds", name);

    static readonly Held<RegionDescription> seasonsLab = new(() => RegionDescription.Read(World("carpathia_seasons")));
    static readonly Held<SortedDictionary<string, byte[]>> seasonsBake = new(() => RegionBake.Files(seasonsLab.Value));

    static (int, int, int) Rgb(Color c) => (c.R, c.G, c.B);

    [Fact]
    public void NoSeasonAndSpringAreTheOpenWorldsOwnLook()
    {
        Assert.Same(OpenSeasonLook.Default, OpenSeasonLook.For(null));
        Assert.Same(OpenSeasonLook.Default, OpenSeasonLook.For(Season.Spring));
        Assert.True(OpenSeasonLook.IsOwn(null));
        Assert.True(OpenSeasonLook.IsOwn(Season.Spring));
        Assert.False(OpenSeasonLook.IsOwn(Season.Winter));
        // The ground's colours with no season are the table's to the last number, and so are spring's
        var plain = OpenGroundArt.Palette();
        foreach (var season in new Season?[] { null, Season.Spring })
        {
            var p = OpenGroundArt.Palette(season);
            Assert.Equal(plain.Base, p.Base);
            Assert.Equal(plain.Patch, p.Patch);
            Assert.Equal(plain.Dark, p.Dark);
            Assert.Equal(plain.Light, p.Light);
        }
        foreach (var cover in OpenCoverArt.Order) Assert.Equal(OpenCoverArt.ColoursOf(cover), OpenSeasonLook.Default.ColoursOf(cover));
        for (int v = 0; v < OpenGrass.Variants; v++) Assert.Equal(OpenGrass.ColoursOf(v), OpenSeasonLook.Default.TuftOf(v));
        // and the trees built in the own look are the trees built with none
        for (int v = 0; v < 3; v++)
        {
            Assert.Equal(OpenTreeArt.Broadleaf(v).Vertices, OpenTreeArt.Broadleaf(v, OpenSeasonLook.Default).Vertices);
            Assert.Equal(OpenTreeArt.Pine(v).Vertices, OpenTreeArt.Pine(v, OpenSeasonLook.Default).Vertices);
        }
        Assert.Equal((44, 96, 40), Rgb(OpenSeasonLook.Default.BroadDark.A));
        Assert.Equal((98, 154, 90), Rgb(OpenSeasonLook.Default.PineLight.B));
    }

    [Fact]
    public void TheSeasonsAreTheStyleGuidesNumbers()
    {
        Assert.Equal((86, 176, 84), Rgb(OpenSeasonLook.Summer.ColoursOf(OpenCover.Grass).Base));
        Assert.Equal((124, 160, 98), Rgb(OpenSeasonLook.Summer.ColoursOf(OpenCover.Highland).Base));
        Assert.Equal((176, 170, 92), Rgb(OpenSeasonLook.Autumn.ColoursOf(OpenCover.Grass).Base));
        Assert.Equal((168, 138, 86), Rgb(OpenSeasonLook.Autumn.ColoursOf(OpenCover.Highland).Base));
        Assert.Equal((146, 156, 146), Rgb(OpenSeasonLook.Winter.ColoursOf(OpenCover.Grass).Base));
        Assert.Equal((88, 98, 90), Rgb(OpenSeasonLook.Winter.ColoursOf(OpenCover.GrassDeep).Dark));
        Assert.Equal((140, 120, 58), Rgb(OpenSeasonLook.Autumn.TuftOf(0).Root));
        Assert.Equal((198, 204, 206), Rgb(OpenSeasonLook.Winter.TuftOf(0).Tip));
        Assert.Equal((150, 60, 30), Rgb(OpenSeasonLook.Autumn.BroadDark.A));
        Assert.Equal((244, 184, 72), Rgb(OpenSeasonLook.Autumn.BroadLight.B));
        Assert.Equal((214, 224, 236), Rgb(OpenSeasonLook.Winter.PineLight.A));
        Assert.True(OpenSeasonLook.Summer.Flowers);
        Assert.False(OpenSeasonLook.Autumn.Flowers);
        Assert.False(OpenSeasonLook.Winter.Flowers);
    }

    [Fact]
    public void ASeasonChangesTheGreensAloneAndWintersFrostIsNoWhiterThanSnow()
    {
        static int Sum(Color c) => c.R + c.G + c.B;
        foreach (var season in new[] { Season.Summer, Season.Autumn, Season.Winter })
        {
            var look = OpenSeasonLook.For(season);
            foreach (var cover in OpenCoverArt.Order)
                if (!OpenSeasonLook.GreenCovers.Contains(cover)) Assert.Equal(OpenCoverArt.ColoursOf(cover), look.ColoursOf(cover));
                else Assert.NotEqual(OpenCoverArt.ColoursOf(cover), look.ColoursOf(cover));
        }
        var snow = OpenCoverArt.ColoursOf(OpenCover.Snow);
        foreach (var cover in OpenSeasonLook.GreenCovers)
        {
            var frost = OpenSeasonLook.Winter.ColoursOf(cover);
            Assert.True(Sum(frost.Base) < Sum(snow.Base), $"winter's {cover} is whiter than the snow");
            Assert.True(Sum(frost.Patch) < Sum(snow.Patch), $"winter's {cover} patches are whiter than the snow's");
        }
    }

    [Fact]
    public void ARegionWithoutSeasonsBakesNoSeasonAndItsIndexSaysNothingOfThem()
    {
        var lab = RegionDescription.Read(OpenWorldBakeTests.LabFolder);
        Assert.Null(lab.World.Seasons);
        var files = RegionBake.Files(lab, only: (x, z) => x == 0 && z == 0);
        Assert.DoesNotContain(files.Keys, k => k.StartsWith("seasons/", StringComparison.Ordinal));
        string index = Encoding.UTF8.GetString(files["index.json"]);
        Assert.DoesNotContain("seasons", index);
    }

    [Fact]
    public void ASeasonsCoversMoveNoVertexAndWinterSnowsTheRidge()
    {
        var description = seasonsLab.Value;
        var files = seasonsBake.Value;
        var index = System.Text.Json.JsonSerializer.Deserialize<BakedIndexFile>(files["index.json"], PokemonPlatinumEngine.Data.GameDataFiles.Json)!;
        Assert.NotNull(index.Seasons);
        Assert.Equal(new[] { "autumn", "winter" }, index.Seasons!.Keys);
        Assert.NotEmpty(index.Seasons["winter"]);
        // Winter changes more chunks than autumn's snow on the crest alone
        Assert.True(index.Seasons["winter"].Count > index.Seasons["autumn"].Count);
        int snowier = 0;
        foreach (var name in files.Keys.Where(k => k.StartsWith("seasons/winter/", StringComparison.Ordinal)))
        {
            var parts = name.Split('/');
            int level = int.Parse(parts[2]);
            var xz = Path.GetFileNameWithoutExtension(parts[3]).Split('_').Select(int.Parse).ToArray();
            using var stream = new MemoryStream(files[BakedChunk.FileName(xz[0], xz[1], level)]);
            var chunk = BakedChunk.Read(stream);
            using var covers = new MemoryStream(files[name]);
            var winter = BakedSeasonCovers.Read(covers, chunk);
            Assert.Equal(chunk.VertexCount, winter.Length);
            Assert.NotEqual(chunk.Covers, winter);
            for (int v = 0; v < winter.Length; v++)
            {
                if (winter[v] == chunk.Covers[v]) continue;
                // What winter changes it changes to snow, from the grasses, the highland and the edge of a path a painted snowfield wanders over
                Assert.Equal(OpenCover.Snow, winter[v]);
                Assert.Contains(chunk.Covers[v], new[] { OpenCover.Grass, OpenCover.GrassLight, OpenCover.GrassDeep, OpenCover.Highland, OpenCover.Path });
                snowier++;
            }
            // and the chunk with winter's covers is the same chunk to every place, triangle and water level
            var withWinter = BakedSeasonCovers.With(chunk, winter);
            Assert.Same(chunk.Positions, withWinter.Positions);
            Assert.Same(chunk.Indices, withWinter.Indices);
        }
        Assert.True(snowier > 1000, $"winter snowed {snowier} vertices");
        // The year's chunks are the same bytes as a bake of the same descriptions with no seasons at all
        var year = RegionBake.Chunk(description.Land(), description.World, 0, -2);
        for (int level = 0; level < year.Length; level++) Assert.Equal(files[BakedChunk.FileName(0, -2, level)], year[level].Bytes());
    }

    [Fact]
    public void TheRulesReaderReadsTheSeasonsCoversAndLetsThemGoWithIt()
    {
        string dir = Path.Combine(Path.GetTempPath(), "openseasons-" + Guid.NewGuid().ToString("N"));
        try
        {
            RegionBake.Write(dir, seasonsBake.Value);
            var region = BakedRegion.Open(dir);
            var (x, z) = (region.Index.Seasons!["winter"][0][0], region.Index.Seasons["winter"][0][1]);
            var year = region.Chunk(x, z, 0)!;
            region.Season = Season.Winter;
            var winter = region.Chunk(x, z, 0)!;
            Assert.NotEqual(year.Covers, winter.Covers);
            Assert.Equal(year.Positions, winter.Positions);
            Assert.True(winter.Covers.Count(c => c == OpenCover.Snow) > year.Covers.Count(c => c == OpenCover.Snow));
            // Spring has no covers of its own here: the year's
            region.Season = Season.Spring;
            Assert.Equal(year.Covers, region.Chunk(x, z, 0)!.Covers);
            region.Season = null;
            Assert.Equal(year.Covers, region.Chunk(x, z, 0)!.Covers);
            // The stream's way to the same covers
            Assert.Equal(winter.Covers, BakedSeasonCovers.Apply(dir, year, Season.Winter).Covers);
            Assert.Same(year, BakedSeasonCovers.Apply(dir, year, null));
        }
        finally
        {
            if (Directory.Exists(dir)) Directory.Delete(dir, recursive: true);
        }
    }

    [Fact]
    public void ACoversFileOfAnotherChunkOrVertexCountIsRefused()
    {
        var chunk = BakedChunk.Read(new MemoryStream(seasonsBake.Value[BakedChunk.FileName(0, -2, 0)]));
        var other = BakedSeasonCovers.Bytes(1, -2, 0, chunk.Covers);
        Assert.Throws<InvalidDataException>(() => BakedSeasonCovers.Read(new MemoryStream(other), chunk));
        var shorter = BakedSeasonCovers.Bytes(0, -2, 0, chunk.Covers[..^1]);
        Assert.Throws<InvalidDataException>(() => BakedSeasonCovers.Read(new MemoryStream(shorter), chunk));
        Assert.Equal("seasons/winter/1/-2_3.covers", BakedSeasonCovers.FileName(Season.Winter, -2, 3, 1));
    }

    [Fact]
    public void AZonesRowsGoByTheSeasonAndARowNamingNoneIsMetInEvery()
    {
        var any = new OpenSlot("Seedot", 3, 5, 20);
        var winter = new OpenSlot("Snorunt", 3, 5, 20) { Seasons = new[] { Season.Winter } };
        var spring = new OpenSlot("Deerling", 3, 5, 20) { Seasons = new[] { Season.Spring, Season.Summer } };
        foreach (var season in new Season?[] { null, Season.Spring, Season.Summer, Season.Autumn, Season.Winter })
        {
            Assert.True(OpenWildField.InSeason(any, season));
            Assert.Equal(season == Season.Winter, OpenWildField.InSeason(winter, season));
            // (no season, a region without seasons, reads as spring)
            Assert.Equal(season is null or Season.Spring or Season.Summer, OpenWildField.InSeason(spring, season));
        }
        // The seasons lab's meadow reads them from its file
        var map = OpenPlaceFiles.LoadRegion(World("carpathia_seasons"), withLand: false).Single();
        var zone = map.Zones.Single(z => z.Name == "meadow");
        Assert.Null(zone.Slots.Single(s => s.Species == "Seedot").Seasons);
        Assert.Equal(new[] { Season.Winter }, zone.Slots.Single(s => s.Species == "Cubchoo").Seasons);
    }
}
