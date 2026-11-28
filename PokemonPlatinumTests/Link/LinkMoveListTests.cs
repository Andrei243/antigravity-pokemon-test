using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Battle.Sim.Link;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumTests.Link;

/// <summary>
/// A link screen runs no rules, so a move list the battle changes (Transform, Imposter, Mimic, Sketch, and the list
/// given back as the Pokémon leaves the field) has to come with the room's question: two players, each side in turn,
/// the screen's moves and PP held to the room's at every menu, and the copied moves chosen through the screen.
/// </summary>
public class LinkMoveListTests
{
    private static RecordedPokemon Mon(string species, string? ability, params string[] moves)
    {
        var p = new Pokemon(PokemonDatabase.Get(species), 50, new BattleRandom((uint)species.Length));
        p.Moves.Clear();
        foreach (var move in moves) p.Moves.Add(MoveDatabase.Create(move));
        if (ability != null) p.AbilityName = ability;
        p.HeldItem = null;
        return RecordedPokemon.Of(p);
    }

    /// <summary>Two players at their screens; <see cref="Mine"/> is the one whose first Pokémon copies, on either side of the room.</summary>
    private sealed class Table
    {
        public readonly LinkServer Server;
        public readonly BattleEngine Mine, Theirs;
        private readonly Place place;

        public Table(RecordedPokemon copier, BattleSide side)
        {
            var mine = new LinkPlayer("Lucas", new List<RecordedPokemon> { copier, Mon("Chansey", "Natural Cure", "Splash", "Harden") });
            var theirs = new LinkPlayer("Dawn", new List<RecordedPokemon>
                { Mon("Jolteon", "Volt Absorb", "Splash", "Harden", "Growl", "Tail Whip"), Mon("Blissey", "Natural Cure", "Splash") });
            var a = side == BattleSide.Player ? mine : theirs;
            var b = side == BattleSide.Player ? theirs : mine;
            LoopbackLink linkA = new(), linkB = new();
            var room = LinkRoom.Default with { Picks = 2 };
            Server = new LinkServer(LinkSetup.Bring(room, a, b), 5, linkA.Server, linkB.Server);
            var clientA = new LinkClient(a.Name, a.Team, linkA.Player, new BroughtInOrder()) { AnswersByItself = false };
            var clientB = new LinkClient(b.Name, b.Team, linkB.Player, new BroughtInOrder()) { AnswersByItself = false };
            for (int i = 0; i < 4; i++)
            {
                clientA.Pump();
                clientB.Pump();
                Server.Pump();
            }
            var faceA = BattleEngine.ForLink(clientA);
            var faceB = BattleEngine.ForLink(clientB);
            (Mine, Theirs) = side == BattleSide.Player ? (faceA, faceB) : (faceB, faceA);
            place = new Place(side, 0);
            ToTheMenus();
        }

        private static bool AtItsMenu(BattleEngine face) => face.LinkClient!.Asked != null && face.HUD.MenuState == BattleMenuState.Main;

        public void ToTheMenus()
        {
            for (int i = 0; i < 20_000; i++)
            {
                foreach (var face in new[] { Mine, Theirs })
                {
                    face.Update(0.05f);
                    if (face.IsWaitingForConfirm && !face.IsLearningMove) face.ConfirmMessage();
                }
                Server.Pump();
                if (AtItsMenu(Mine) && AtItsMenu(Theirs)) return;
            }
            throw new InvalidOperationException($"The menus never opened: {Mine.HUD.MenuState} '{Mine.CurrentMessage}', {Theirs.HUD.MenuState}");
        }

        public Pokemon Shown => Mine.PlayerSlots[0].Pokemon!;

        private static string[] List(Pokemon p) => p.Moves.Select(m => $"{m.Name} {m.CurrentPP}/{m.MaxPP}").ToArray();

        /// <summary>The screen's Pokémon knows what the room's does, PP and all; answers with the list.</summary>
        public string[] MovesAgree()
        {
            Assert.Equal(List(Server.Core!.At(place).Pokemon!), List(Shown));
            return Shown.Moves.Select(m => m.Name).ToArray();
        }

        /// <summary>A turn: this player's move by name through the screen's own menus, the other's by position.</summary>
        public void Use(string move, int theirs = 0)
        {
            int index = Shown.Moves.FindIndex(m => m.Name == move);
            Assert.True(index >= 0, $"{move} isn't on the screen's list: {string.Join(", ", Shown.Moves.Select(m => m.Name))}");
            Mine.SelectMainMenuOption(0);
            Mine.SelectMove(index);
            TheirTurn(theirs);
        }

        public void SwitchTo(int member)
        {
            Mine.SelectMainMenuOption(2);
            Mine.SelectSwitch(member);
            TheirTurn(0);
        }

        private void TheirTurn(int move)
        {
            Theirs.SelectMainMenuOption(0);
            Theirs.SelectMove(move);
            Server.Pump();
            Assert.Empty(Mine.LinkClient!.Refusals);
            Assert.Empty(Theirs.LinkClient!.Refusals);
            ToTheMenus();
        }
    }

    [Theory]
    [InlineData(BattleSide.Player)]
    [InlineData(BattleSide.Enemy)]
    public void ATransformedPokemonsScreenHoldsTheCopiedMoves(BattleSide side)
    {
        var table = new Table(Mon("Ditto", "Limber", "Transform"), side);
        Assert.Equal(new[] { "Transform" }, table.MovesAgree());
        table.Use("Transform");
        Assert.Equal(new[] { "Splash", "Harden", "Growl", "Tail Whip" }, table.MovesAgree());
        // The last of them, which no list of one could reach, is taken by the room and spends its PP on both
        table.Use("Tail Whip");
        table.MovesAgree();
        Assert.Equal(4, table.Shown.Moves[3].CurrentPP);
        // Leaving the field gives its own list back, on the bench and as it comes in again
        table.SwitchTo(1);
        Assert.Equal(new[] { "Transform" }, table.Mine.SwitchParty.Members[0].Moves.Select(m => m.Name));
        table.SwitchTo(0);
        Assert.Equal(new[] { "Transform" }, table.MovesAgree());
    }

    [Theory]
    [InlineData(BattleSide.Player)]
    [InlineData(BattleSide.Enemy)]
    public void AnImpostersScreenHoldsTheCopiedMovesFromTheFirstMenu(BattleSide side)
    {
        var table = new Table(Mon("Ditto", "Imposter", "Transform"), side);
        Assert.Equal(new[] { "Splash", "Harden", "Growl", "Tail Whip" }, table.MovesAgree());
        table.Use("Growl");
        table.MovesAgree();
    }

    [Theory]
    [InlineData(BattleSide.Player, "Mimic")]
    [InlineData(BattleSide.Enemy, "Mimic")]
    [InlineData(BattleSide.Player, "Sketch")]
    [InlineData(BattleSide.Enemy, "Sketch")]
    public void ACopiedMoveTakesItsPlaceOnTheScreen(BattleSide side, string copying)
    {
        // Slower than the Jolteon across, whose Harden is therefore its last move as the copy is made
        var table = new Table(Mon("Snorlax", "Thick Fat", copying, "Splash"), side);
        table.Use(copying, theirs: 1);
        Assert.Equal(new[] { "Harden", "Splash" }, table.MovesAgree());
        table.Use("Harden");
        table.MovesAgree();
        table.SwitchTo(1);
        table.SwitchTo(0);
        // Mimic's is lent until it leaves; Sketch's is for good
        Assert.Equal(new[] { copying == "Mimic" ? "Mimic" : "Harden", "Splash" }, table.MovesAgree());
    }
}
