using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// After the Hall of Fame (plan 46 · CP27, its third sitting): Carpathia's festival days on plan 40's engine, and CP13's
/// owed gift: the New Year's mask dances leave a mask at the Gift Runners' desk each year, the first of the four the bag
/// lacks, in the order the dancers go (the bear leads), and a Star Piece once the bag has all four.
/// </summary>
public partial class CarpathiaTests
{
    [Fact]
    public void TheMaskDancesGiveTheFirstMaskTheBagLacksAndThenAStarPiece()
    {
        var host = new HeadlessScriptHost { Region = RegionDatabase.Carpathia };
        string[] order = { "Bear Mask", "Goat Mask", "Horse Mask", "Stag Mask" };
        foreach (string mask in order.Append("Star Piece"))
        {
            var before = order.Append("Star Piece").ToDictionary(n => n, n => host.Bag.GetQuantity(ItemDatabase.Get(n)!));
            var runner = new ScriptRunner(ScriptLibrary.Default, host);
            runner.Start(ScriptLibrary.Default.Find("FestivalMaskDances", "gifts")!, null);
            runner.RunToEnd();
            Assert.Empty(host.Problems);
            foreach (var (name, count) in before)
                Assert.Equal(count + (name == mask ? 1 : 0), host.Bag.GetQuantity(ItemDatabase.Get(name)!));
        }
        // The dances' gift comes with the festival, as every festival's does
        Assert.Contains(GiftBox.All, g => g.When.Festival == "mask_dances" && g.Script == "FestivalMaskDances");
    }
}
