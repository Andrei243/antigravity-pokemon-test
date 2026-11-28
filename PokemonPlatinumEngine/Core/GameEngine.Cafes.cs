using System;
using System.Linq;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// The cafés and the travelling folk (plan 43 · LF9; <c>docs/scripts.md</c>, "The cafés and the travelling folk"): the
/// cards a script's <c>cafe</c> stamps and shows, and what the storyteller's tale is told from. The rest is the script
/// language's and the rules' (<see cref="CafeCards"/>, <see cref="TravellingFolk"/>).
/// </summary>
public partial class GameEngine
{
    /// <summary>A café's card over the field (a script's <c>cafe card</c>); a game with no window shows nothing and goes on.</summary>
    internal void OpenCafeCard(string cafe)
    {
        if (IsHeadless || CafeDatabase.Get(cafe) == null) return;
        flow.CafeCardScreen.Open(cafe, flow.CafeCards.Of(cafe));
        flow.State = GameState.CafeCard;
    }

    private void UpdateCafeCard()
    {
        flow.CafeCardScreen.Update();
        if (!flow.CafeCardScreen.IsActive) flow.State = GameState.Overworld;
    }

    /// <summary>
    /// The café of orders (a script's <c>cafe orders</c>; plan 42 · PS10): a shift behind the counter, the team's Pokémon
    /// among its customers. What it ends with is the script's answer: the tips of a shift worked through, or −1.
    /// </summary>
    internal void OpenCafeOrders(string id)
    {
        if (CafeDatabase.Get(id) is not { } cafe)
        {
            flow.ScriptAnswer = -1;
            return;
        }
        var team = flow.Party.Members.Where(p => !p.IsEgg).Select(p => (p.DisplayName, p.LookName)).ToList();
        if (!IsHeadless)
            foreach (var (_, species) in team) PokemonSprites.Request(species);
        var shift = new CafeOrders((uint)Dice.New().Next(), cafe, team.Count, Settings.TimingAssist);
        flow.CafeOrdersScreen.Open(cafe, shift, team);
        flow.ScriptAnswer = -1;
        flow.State = GameState.CafeOrders;
    }

    private void UpdateCafeOrders(float dt)
    {
        var screen = flow.CafeOrdersScreen;
        // A screen closed between frames (by a tool or the pointer) is taken up as one closed by its own update
        screen.Update(dt);
        if (screen.IsActive) return;
        flow.ScriptAnswer = screen.Outcome;
        flow.State = GameState.Overworld;
    }

    /// <summary>What the storyteller tells of: the counters, the Badges of every region, the Halls of Fame entered and the medals.</summary>
    internal TaleFacts TaleFactsNow()
    {
        var counts = flow.Statistics;
        return new TaleFacts
        {
            Badges = RegionDatabase.All.Sum(r => flow.Story.BadgeCount(r.Id)),
            Champions = RegionDatabase.All.Count(r => flow.Story.IsRegionComplete(r.Id)),
            Steps = counts.Get(Statistics.StepsFoot) + counts.Get(Statistics.StepsSurf) + counts.Get(Statistics.StepsCycle) + counts.Get(Statistics.StepsDive),
            TrainersBeaten = counts.Get(Statistics.TrainerWon),
            Caught = counts.Get(Statistics.Catches),
            Medals = flow.Medals.Count
        };
    }

    internal sealed partial class Driver
    {
        /// <summary>The cafés' cards and the card shown (plan 43 · LF9).</summary>
        public CafeCards CafeCards => game.flow.CafeCards;
        public UI.CafeCardScreen CafeCardScreen => game.flow.CafeCardScreen;
        /// <summary>The café of orders (plan 42 · PS10): its screen, and the counter opened as a script's <c>cafe orders</c> does.</summary>
        public UI.CafeOrdersScreen CafeOrdersScreen => game.flow.CafeOrdersScreen;
        public void OpenCafeOrders(string cafe) => game.OpenCafeOrders(cafe);
    }
}
