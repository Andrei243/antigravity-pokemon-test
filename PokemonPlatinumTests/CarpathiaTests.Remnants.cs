using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// After the Hall of Fame (plan 46 · CP27, its third sitting; the chapters' A-5): the Stillers' remnants. A few of them in
/// ordinary clothes at the markets of Ochișoara and Pescărușa, shown by the region's Hall of Fame and saying nothing, and
/// their old brochures in the bins of three Carpathian rooms. Not a story: no scene, no flag of their own.
/// </summary>
public partial class CarpathiaTests
{
    private static readonly string[] Remnants = { "remnant_clocks", "remnant_stall", "remnant_quay" };
    private static readonly string[] BrochureRooms = { "Ochisoara_Clockmaker", "Ochisoara_PokemonCenter", "Voioasa_PokemonCenter" };

    [Fact]
    public void TheStillersRemnantsStandAtTheMarketsOnlyAfterTheHallOfFameAndSayNothing()
    {
        var map = Open.Value;
        foreach (string key in Remnants)
        {
            var person = map.People.Single(p => p.Key == key);
            Assert.Equal("CarpathiaHallOfFame", person.ShownBy);
            Assert.Null(person.HiddenBy);
            Assert.NotEqual("stiller", person.Look);
            Assert.NotNull(person.Script);

            // Spoken to: narration alone, nobody speaking, nothing changed but the scene's lines
            var host = new HeadlessScriptHost { Region = RegionDatabase.Carpathia, OpenMap = map };
            var runner = new ScriptRunner(ScriptLibrary.Default, host);
            runner.Start(ScriptLibrary.Default.Find(person.Script!, person.Place)!, null);
            runner.RunToEnd();
            Assert.Empty(host.Problems);
            Assert.NotEmpty(host.Transcript);
            Assert.All(host.Transcript, t => Assert.Null(t.Speaker));
            Assert.Contains(host.Transcript, t => t.Text.Contains("no hands") || t.Text.Contains("hands taken off"));
            Assert.Empty(host.Story.Snapshot().Flags);
            Assert.Empty(host.Story.ScenesSeen);
        }
    }

    [Fact]
    public void TheBinsHoldTheOldBrochuresOnceTheStoryIsOver()
    {
        foreach (string room in BrochureRooms)
        {
            var map = GameDataFiles.Load<MapFile>(Path.Combine("maps", room + ".json")).ToMap();
            var bin = map.Props.Single(p => p.Type == PropType.TrashCan);
            Assert.True(map.IsSolid(bin.X, bin.Y), $"{room}'s bin stands on open floor");
            Assert.Equal("StillerBrochures", map.TileScripts[(bin.X, bin.Y)]);
            Assert.True(map.IsWalkable(bin.X, bin.Y + 1), $"{room}'s bin can't be come to from the south");

            foreach (bool champion in new[] { false, true })
            {
                var host = new HeadlessScriptHost { Region = RegionDatabase.Carpathia, Map = map };
                if (champion) host.Story.Set("CarpathiaHallOfFame");
                var runner = new ScriptRunner(ScriptLibrary.Default, host);
                runner.Start(ScriptLibrary.Default.Find("StillerBrochures", room)!, null);
                runner.RunToEnd();
                Assert.Empty(host.Problems);
                Assert.Equal(champion, host.Transcript.Any(t => t.Text.Contains("sunburst")));
            }
        }
    }
}
