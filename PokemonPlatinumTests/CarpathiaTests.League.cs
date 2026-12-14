using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// Carpathia's League and the crossing (plan 46 · CP26): the palace guard counting eight badges, the Elite Four's four
/// rooms one after another and the Champion Ruxandra in the throne room, each with a team of Carpathian species and a
/// tale; the Hall of Fame, home and the parent's news; the League put back as its hall is come to; the harbour back to
/// Paldea from Pescărușa; and the Town Map that Fly into Carpathia lands on.
/// </summary>
public partial class CarpathiaTests
{
    private static readonly (string Id, string Room, string Master, PokemonType Type, string Tale, string Flag)[] Four =
    {
        ("carpathia_nopteanu", "Voioasa_PalaceNightRoom", "Costache", PokemonType.Dark, "varcolac", "FLAG_CARPATHIA_DEFEATED_NOPTEANU"),
        ("carpathia_vatafu", "Voioasa_PalaceCalusRoom", "Ion", PokemonType.Fighting, "ielele", "FLAG_CARPATHIA_DEFEATED_VATAFU"),
        ("carpathia_florescu", "Voioasa_PalaceMeadowRoom", "Rodica", PokemonType.Fairy, "sanziene", "FLAG_CARPATHIA_DEFEATED_FLORESCU"),
        ("carpathia_glodeanu", "Voioasa_PalaceMudRoom", "Dumitru", PokemonType.Ground, "uriasi", "FLAG_CARPATHIA_DEFEATED_GLODEANU"),
    };

    [Fact]
    public void TheEliteFourAndTheChampionHaveCarpathianTeamsAndTellTales()
    {
        int last = 0;
        foreach (var (id, _, _, type, tale, _) in Four)
        {
            var record = TrainerDatabase.Get(id, Region.Folder)!;
            Assert.Equal("Elite Four", record.Class);
            Assert.Equal(new[] { tale }, record.Tales);
            Assert.Equal(5, record.Party.Count);
            Assert.All(record.Party, p => Assert.True(PokemonDatabase.Get(p.Species)!.IsCarpathian, p.Species));
            var ace = PokemonDatabase.Get(record.Party[^1].Species)!;
            Assert.True(ace.PrimaryType == type || ace.SecondaryType == type, $"{ace.Name} is no {type} type");
            Assert.True(record.Party[^1].Level > last);
            last = record.Party[^1].Level;
        }
        var champion = TrainerDatabase.Get("carpathia_ruxandra", Region.Folder)!;
        Assert.Equal("Champion", champion.Class);
        Assert.Equal(new[] { "draco" }, champion.Tales);
        Assert.Equal(new[] { WinterMasks.Stag }, champion.Masks);
        Assert.Equal(6, champion.Party.Count);
        Assert.Equal("Stimalaur", champion.Party[^1].Species);
        Assert.Equal(68, champion.Party[^1].Level);
        Assert.True(champion.Party.Min(p => p.Level) > last - 1);
        Assert.All(champion.Party, p => Assert.True(PokemonDatabase.Get(p.Species)!.IsCarpathian, p.Species));
        // The masks reach the trainer a script battles (TrainerDatabase.Fill)
        var trainer = new Trainer { Id = "carpathia_ruxandra" };
        TrainerDatabase.Fill(trainer, champion);
        Assert.Equal(new[] { WinterMasks.Stag }, trainer.Masks);
    }

    [Fact]
    public void TheGuardCountsEightBadgesAndTheLeagueRunsToTheHallOfFameAndHome()
    {
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        story.SetVar("VAR_CARPATHIA_STORY", 9);
        var badges = Region.BadgeNames.ToList();
        foreach (string b in badges.Take(7)) story.GiveBadge(RegionDatabase.Carpathia, b);

        // Seven badges: turned back, the door stays shut
        Play(CoastHost(story, null), "voioasa", "PalaceGuard");
        Assert.False(story.Has("FLAG_CARPATHIA_PALACE_OPEN"));
        story.GiveBadge(RegionDatabase.Carpathia, badges[7]);
        Play(CoastHost(story, null), "voioasa", "PalaceGuard");
        Assert.True(story.Has("FLAG_CARPATHIA_PALACE_OPEN"));
        Assert.Contains(Open.Value.Doors, d => d.Room == "Voioasa_PalaceHall" && d.OpenedBy == "FLAG_CARPATHIA_PALACE_OPEN");

        // The four, one after another; no word of Lupescu before the ridge
        foreach (var (_, room, master, _, _, flag) in Four)
        {
            var host = CoastHost(story, room);
            host.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 70, new Random(0)));
            var who = host.Map!.Everyone.Single(n => n.Script == master);
            Play(host, room, master, who.Id);
            Assert.True(story.Has(flag));
            Assert.DoesNotContain(host.Transcript, l => l.Text.Contains("Lupescu"));
            Assert.Contains(host.Map.Warps, w => w.From == flag);
        }
        var throne = CoastHost(story, "Voioasa_PalaceThroneRoom");
        throne.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 70, new Random(0)));
        Play(throne, "Voioasa_PalaceThroneRoom", "Ruxandra", "ruxandra_throne");
        Assert.True(story.Has("FLAG_CARPATHIA_DEFEATED_RUXANDRA"));

        // The Hall of Fame: Carpathia's story ended, the League put back, home and the parent's news
        var hall = CoastHost(story, "Voioasa_PalaceHallOfFame");
        hall.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 70, new Random(0)));
        hall.MapNamed = name => Rooms.Value(name);
        Play(hall, "Voioasa_PalaceHallOfFame", "OnEnter");
        Assert.True(story.Has("CarpathiaHallOfFame"));
        Assert.False(story.Has("FLAG_CARPATHIA_DEFEATED_RUXANDRA"));
        Assert.True(story.Has("FLAG_CARPATHIA_HOME_LINE_DUE"));
        // (the observatory at dawn is shown with nobody in it: the two cups alone)
        Assert.Contains("warp PlaiulSoarelui_Observatory 7 9", hall.Log);
        Assert.False(story.Has("FLAG_CARPATHIA_ILIE_AT_STALL"));
        Assert.Equal(0, story.Var("VAR_CARPATHIA_DAWN"));
        var home = CoastHost(story, "VatraNucului_PlayersHouse_1F");
        Play(home, "VatraNucului_PlayersHouse_1F", "OnEnter");
        Assert.Contains(home.Transcript, l => l.Text.Contains("sun and one of the moon"));
        Assert.True(story.Has("FLAG_CARPATHIA_HOME_AFTER_LEAGUE"));
        Assert.False(story.Has("FLAG_CARPATHIA_HOME_LINE_DUE"));

        // A second challenge: the hall puts the League back, and after the ridge the four speak of the professor
        story.Set("FLAG_CARPATHIA_DEFEATED_NOPTEANU");
        Play(CoastHost(story, "Voioasa_PalaceHall"), "Voioasa_PalaceHall", "OnEnter");
        Assert.False(story.Has("FLAG_CARPATHIA_DEFEATED_NOPTEANU"));
        story.SetVar("VAR_CARPATHIA_RIDGE", 7);
        var again = CoastHost(story, Four[0].Room);
        again.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 70, new Random(0)));
        Play(again, Four[0].Room, Four[0].Master, again.Map!.Everyone.Single(n => n.Script == Four[0].Master).Id);
        Assert.Contains(again.Transcript, l => l.Text.Contains("Lupescu taught"));
    }

    [Fact]
    public void ThePalaceRoomsLeadOnOneWayAndNeverBack()
    {
        string[] order = { "Voioasa_PalaceHall", "Voioasa_PalaceNightRoom", "Voioasa_PalaceCalusRoom", "Voioasa_PalaceMeadowRoom", "Voioasa_PalaceMudRoom", "Voioasa_PalaceThroneRoom", "Voioasa_PalaceHallOfFame" };
        foreach (string name in order) Assert.Contains(name, Region.Maps);
        for (int i = 1; i < order.Length - 1; i++)
        {
            var room = Rooms.Value(order[i]);
            var ways = room.Warps.Select(w => w.TargetMap).ToList();
            Assert.Equal(new[] { order[i + 1] }, ways);
            var arrival = Rooms.Value(order[i - 1]).Warps.Single(w => w.TargetMap == order[i]);
            Assert.True(room.IsWalkable(arrival.TargetX, arrival.TargetY), $"{order[i]}'s arrival is blocked");
        }
    }

    [Fact]
    public void PescarusasHarbourSailsBackToPaldeaAfterCarpathiasHallOfFame()
    {
        // Carpathia is still the chain's last region with no way on
        Assert.Null(RegionDatabase.LinkFrom(RegionDatabase.Carpathia));
        var harbour = RegionDatabase.HarbourLinkOf(RegionDatabase.Carpathia)!;
        Assert.Equal(RegionDatabase.Paldea, harbour.To);
        Assert.Equal("Pescarusa_PokemonCenter", harbour.DepartureMap);
        var port = Rooms.Value(harbour.DepartureMap!);
        var sailor = port.Everyone.Single(n => n.IsTransportAttendant);
        Assert.Equal("CarpathiaHallOfFame", sailor.ShownBy);

        var story = new StoryState();
        story.Set("PaldeaEntered");
        story.Set("CarpathiaEntered");
        Assert.Empty(RegionDatabase.LinksFrom(Region, story));
        story.CompleteRegion(RegionDatabase.Carpathia);
        var ways = RegionDatabase.LinksFrom(Region, story);
        Assert.Contains(ways, w => w.To == RegionDatabase.Paldea);
        Assert.Equal(TravelCheck.Ready, RegionDatabase.CheckTravel(ways[0], story));
        // A return to Paldea lands on its harbour; Paldea's own harbour sails on to Carpathia and back as before
        Assert.Equal(RegionDatabase.Get(RegionDatabase.Paldea)!.HarbourSpot, RegionDatabase.LandingOf(RegionDatabase.Get(RegionDatabase.Paldea)!, story));
    }

    [Fact]
    public void CarpathiasTownMapIsTheBakesGridAndFlyLandsOnEachTownsMarker()
    {
        var open = Open.Value;
        var map = RegionMap.Of(RegionDatabase.Carpathia)!;
        Assert.NotNull(map);
        Assert.Equal("Carpathia", map.Map);
        var (_, _, columns, rows) = PokemonPlatinumEngine.Graphics.RegionMapArt.OpenBoundsOf(open.Land!);
        Assert.Equal((columns, rows), (map.Columns, map.Rows));
        var spawns = SpawnLocations.In(RegionDatabase.Carpathia);
        Assert.Equal(spawns.Count, map.FlySpots.Count);
        foreach (var spot in map.FlySpots)
        {
            var town = spawns.Single(s => s.Id == spot.Spawn);
            var marker = open.Marker(spot.Marker!);
            Assert.NotNull(marker);
            Assert.Equal(town.Area, open.AreaAt(marker!.Pos)?.Key);
            Assert.Contains(PokemonPlatinumEngine.Graphics.RegionMapArt.OpenCellOf(open.Land!, marker.Pos), spot.Cells);
            var landing = GameEngine.FlyLandingIn(open, map, town.Id);
            Assert.Equal(marker, landing!.Value.Marker);
        }
        // Fly between regions reaches no open region yet (Crossing.CanFly asks for a grid overworld): Paldea's and
        // Carpathia's tabs are owed to the session that teaches CrossTo to land on an open map's marker
        var entered = new StoryState();
        entered.Set("CarpathiaEntered");
        Assert.True(Crossing.HasEntered(Region, entered, Array.Empty<string>()));
        Assert.False(Crossing.CanFly(RegionDatabase.Get(RegionDatabase.Paldea)!, Region, entered, Array.Empty<string>()));
    }
}
