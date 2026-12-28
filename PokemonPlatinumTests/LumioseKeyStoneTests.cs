using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// Hotel Z's Key Stone (the user, 2026-12-27; plan 49, "LB5 as built"): a game begun in the Lumiose era is given one as
/// the welcome ends, a game welcomed before that as it next comes into the lobby, and a bag that holds one nothing.
/// </summary>
public class LumioseKeyStoneTests
{
    private static readonly Held<Func<string, Map>> Rooms = new(MapDatabase.Fresh);
    private static readonly ItemData Stone = ItemDatabase.Get(BattleCore.KeyStoneItem)!;

    private static HeadlessScriptHost Enter(StoryState story, Inventory bag, bool hurry = false)
    {
        var host = new HeadlessScriptHost(story, new Party(), bag) { Map = Rooms.Value("LumioseZA_HotelZ"), Region = RegionDatabase.Lumiose };
        var library = ScriptLibrary.Default;
        var runner = new ScriptRunner(library, host) { Impatient = hurry };
        runner.Start(library.Find("OnEnter", "LumioseZA_HotelZ")!, null);
        runner.RunToEnd();
        Assert.Empty(host.Problems);
        return host;
    }

    private static StoryState Begun(int welcomed = 0)
    {
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        story.SetVar("VAR_ZA_STORY", welcomed);
        return story;
    }

    [Theory]
    [InlineData(false)]
    [InlineData(true)]
    public void TheWelcomeEndsWithAKeyStone(bool hurry)
    {
        var (story, bag) = (Begun(), new Inventory());
        Enter(story, bag, hurry);
        Assert.Equal(1, story.Var("VAR_ZA_STORY"));
        Assert.Equal(1, bag.GetQuantity(Stone));
        // ...and none the next time
        Assert.Empty(Enter(story, bag).Transcript);
        Assert.Equal(1, bag.GetQuantity(Stone));
    }

    [Fact]
    public void AChampionWhoCarriesOneIsGivenNothing()
    {
        var (story, bag) = (Begun(), new Inventory());
        bag.AddItem(Stone, 1);
        var host = Enter(story, bag);
        Assert.Equal(1, bag.GetQuantity(Stone));
        Assert.DoesNotContain(host.Transcript, l => l.Text.Contains("Key Stone", StringComparison.Ordinal));
        Assert.Equal(1, story.Var("VAR_ZA_STORY"));
    }

    [Theory]
    [InlineData(1)]
    [InlineData(3)]
    [InlineData(5)]
    public void AGameWelcomedBeforeIsGivenOneAsItComesIn(int chapter)
    {
        var (story, bag) = (Begun(welcomed: chapter), new Inventory());
        Enter(story, bag);
        Assert.Equal(1, bag.GetQuantity(Stone));
        Assert.Equal(chapter, story.Var("VAR_ZA_STORY"));
        Assert.Empty(Enter(story, bag).Transcript);
        Assert.Equal(1, bag.GetQuantity(Stone));
    }
}
