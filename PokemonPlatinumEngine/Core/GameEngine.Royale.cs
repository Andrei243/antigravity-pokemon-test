using System;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Core.Diagnostics;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.UI;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// The Z-A Royale of the Lumiose era (plan 23 · Z23; <c>docs/mechanics/rulings.md</c>, "The Z-A Royale"): where the game
/// keeps its night flag, lays the night's draw on the zones' slots and scores a challenger's defeat.
/// </summary>
public partial class GameEngine
{
    /// <summary>The map, night and rank the slots were last laid for; laid again when any of them changes.</summary>
    private (Map Map, DateTime Night, int Rank)? royaleLaid;

    /// <summary>
    /// While the player is in the era: <see cref="Royale.NightFlag"/> kept equal to <see cref="GameClock.IsNight"/> (the
    /// zones' challengers are shown by it), the Royale moved on to the night it is, and the zones' slots given the night's
    /// draw. Run each frame beside the field moves, and as the player arrives, before anyone could look for them.
    /// </summary>
    private void KeepTheRoyale()
    {
        if (flow.Map == null || Here.Id != RegionDatabase.Lumiose) return;
        bool night = GameClock.IsNight;
        if (night != flow.Story.Has(Royale.NightFlag))
        {
            if (night) flow.Story.Set(Royale.NightFlag);
            else flow.Story.Unset(Royale.NightFlag);
        }
        var tonight = Royale.NightOf(GameClock.Moment);
        flow.Royale.Begin(tonight);
        // Never in the middle of a script (a challenger walking up, a promotion): the next free frame lays them
        if (ScriptRunning) return;
        var map = MapDatabase.Get(Royale.MapName);
        if (map.Name != Royale.MapName) return;
        int rank = flow.Story.Var(Royale.RankVar);
        if (royaleLaid is { } laid && laid.Map == map && laid.Night == tonight && laid.Rank == rank) return;
        LayTheRoyale(map, tonight, rank);
    }

    /// <summary>
    /// Gives each slot of the zones (a person of an overlay whose key is <c>royale_</c> and the slot's name) the night's
    /// challenger: its id, name, class and team from <c>royale.json</c> through <see cref="TrainerDatabase.Fill"/>, beaten
    /// already if the Royale says so for tonight.
    /// </summary>
    private void LayTheRoyale(Map map, DateTime night, int rank)
    {
        var table = RoyaleTable.Default;
        var drawn = Royale.Draw(night, rank, table);
        foreach (var npc in map.Everyone)
        {
            if (npc.Key is not { } key || !key.StartsWith(RoyaleSlotPrefix, StringComparison.Ordinal) || npc.TrainerData is not { } trainer) continue;
            int at = table.Slots.IndexOf(key[RoyaleSlotPrefix.Length..]);
            if (at < 0 || drawn[at] is not { } challenger) continue;
            trainer.Id = challenger.Trainer.Id;
            trainer.Name = "";
            trainer.TrainerClass = "";
            trainer.Party.Clear();
            TrainerDatabase.Fill(trainer, challenger.Trainer);
            trainer.IsDefeated = false;
            npc.HasBattled = flow.Royale.BeatenTonight(trainer.Id);
        }
        royaleLaid = (map, night, rank);
        Log.Info($"The Royale's night of {night:yyyy-MM-dd} at rank {Royale.Letter(rank)}: {string.Join(", ", drawn.Select(c => c?.Trainer.Id ?? "-"))}.");
    }

    /// <summary>What the overlay's slots are called: <c>royale_</c> and the slot's name in <c>royale.json</c>.</summary>
    public const string RoyaleSlotPrefix = "royale_";

    /// <summary>A challenger beaten: the Royale scores the win (points, the card, the ticket) and the field is told so.</summary>
    private void RoyaleWon(string id, BattleEngine? battle)
    {
        int tier = RoyaleTable.Default.ById(id)?.Tier ?? 1;
        var night = flow.Royale.Night ?? Royale.NightOf(GameClock.Moment);
        var card = Royale.CardOf(night);
        bool met = battle != null && Royale.Score(battle.Core.Log, battle.Core.Turn, card, realTime: battle.Core.IsLive);
        var win = flow.Royale.Win(flow.Story, id, tier, met);
        Log.Info($"The Royale: {id} beaten, {win.Points} points{(met ? $" and the card's {win.Bonus}" : "")}, {win.Total} in all{(win.Ticket ? ", the ticket" : "")}.");
        string line = met ? Text.Of("royale.wonWithCard", ("points", win.Points), ("bonus", win.Bonus)) : Text.Of("royale.won", ("points", win.Points));
        ShowNotification(win.Ticket ? line + " " + Text.Of("royale.ticket") : line);
    }

    /// <summary>The Royale's panel, while it is night in the era and the player stands in one of its zones (plan 23 · Z23).</summary>
    private void DrawRoyaleCorner()
    {
        if (RoyalePanelNow() is not { } panel) return;
        ModernUi.RoyaleCount(VirtualWidth, panel.Rank, panel.Points, panel.Threshold, panel.Card, panel.Ticket, realTime: BattlesHere == RegionBattles.Live);
    }

    /// <summary>What the Royale's panel shows now, or null where it isn't drawn.</summary>
    internal (int Rank, int Points, int Threshold, RoyaleCard Card, bool Ticket)? RoyalePanelNow()
    {
        if (flow.Map == null || flow.Safari.Active || !flow.Story.Has(Royale.NightFlag) || Here.Id != RegionDatabase.Lumiose) return null;
        if (flow.Map.AreaAt(flow.Player.GridX, flow.Player.GridY) is not { RoyaleZone: true }) return null;
        int rank = flow.Story.Var(Royale.RankVar);
        return (rank, flow.Story.Var(Royale.PointsVar), Royale.Threshold(rank), Royale.CardOf(flow.Royale.Night ?? Royale.NightOf(GameClock.Moment)),
            flow.Story.Var(Royale.TicketVar) != 0);
    }
}
