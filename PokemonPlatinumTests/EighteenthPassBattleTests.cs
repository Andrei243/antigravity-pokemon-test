using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using static PokemonPlatinumTests.Scenario;

namespace PokemonPlatinumTests;

/// <summary>The eighteenth pass over the battles, in turns and in real time (found 2027-01-02).</summary>
public class EighteenthPassBattleTests
{
    [Fact]
    public void ACatchKeepsWhereWhenAndAtWhatLevelItWasMet()
    {
        var party = new Party();
        party.Add(Mon("Starly", 10, "Tackle"));
        var bag = new Inventory();
        bag.AddItem(ItemDatabase.Get("Master Ball")!, 1);
        var battle = new BattleEngine(new BattleSetup
        {
            PlayerParty = party, Inventory = bag, Pokedex = new Pokedex(), WildPokemon = new List<Pokemon> { Mon("Bidoof", 3, "Tackle") },
            Random = Steady(), Rules = Ruleset.Platinum, Place = "Route 201"
        });
        Settle(battle);
        battle.UseBagItem("Master Ball");
        Settle(battle);
        Assert.NotNull(battle.Caught);
        Assert.Same(battle.Caught, party.Members[1]);
        Assert.Equal(("Route 201", 3, GameClock.Today), (battle.Caught!.MetLocation, battle.Caught.MetLevel, battle.Caught.MetDate));
        Assert.NotNull(battle.Caught.Ball);
    }

    [Fact]
    public void WhoeverTheKingRodeIsInThePokedexWithHim()
    {
        // Nobody else in Galar gives the steed under him: parted by the Reins of Unity it stood on the team and was "???"
        var king = Mon("Calyrex", 80, "Tackle");
        king.ChangeForm("Calyrex-Ice");
        FormChanges.MeetFused(king, 75, new Random(4));
        Assert.Equal("Glastrier", king.FusedWith?.Species.Name);
        var party = new Party();
        party.Add(Mon("Starly", 90, "Tackle"));
        var bag = new Inventory();
        bag.AddItem(ItemDatabase.Get("Master Ball")!, 1);
        var dex = new Pokedex();
        var battle = new BattleEngine(new BattleSetup
        {
            PlayerParty = party, Inventory = bag, Pokedex = dex, WildPokemon = new List<Pokemon> { king }, Random = Steady(), Rules = Ruleset.Modern, Place = "Crown Shrine"
        });
        Settle(battle);
        battle.UseBagItem("Master Ball");
        Settle(battle);
        var steed = battle.Caught!.FusedWith!;
        Assert.True(dex.IsCaught(steed.Species.DexNumber));
        Assert.Equal(("Crown Shrine", 75), (steed.MetLocation, steed.MetLevel));
        Assert.NotNull(steed.Ball);
    }
}
