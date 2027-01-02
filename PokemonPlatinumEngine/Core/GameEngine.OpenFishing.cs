using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// A rod cast in an open map (plan 32's water zones; rulings, "Fishing in the open maps"): the grid's own cast
/// (<see cref="FishingAttempt"/>: its stages, its bite's moment, the timing assist, its words) with the line on the
/// water ahead of the way the player faces (<see cref="OpenFishing.Cast"/>) and the fish out of that water's own table
/// (<see cref="OpenFishing.Hook"/>). While the rod is out the field goes on round the player and nothing wild acts.
/// </summary>
public partial class GameEngine
{
    // How the player holds the rod, and how long the "!" of a bite has stood over them
    private Stance openFishingStance = Stance.Fish;
    private float? openBiteAge;

    /// <summary>The player's stance while a rod is out in an open map (the picture's).</summary>
    private Stance OpenFishingStance => openFishingStance;

    /// <summary>How long the "!" of a bite has stood over the player, or null while nothing bites (the picture's).</summary>
    private float? OpenBiteAge => flow.Fishing != null ? openBiteAge : null;

    /// <summary>A rod used in an open map: cast onto the water ahead, or a notice of why it can't be.</summary>
    private void CastInTheOpen(OpenField field, FishingRod rod)
    {
        var body = field.Player.Body;
        string? why = body.Stance switch
        {
            OpenStance.Standing => null,
            OpenStance.Swimming => Text.Of("engine.rodAfloat"),
            _ => Text.Of("engine.noWater")
        };
        var cast = why == null ? OpenFishing.Cast(field.Map, field.Player.Pos, field.Player.Yaw) : null;
        if (cast == null)
        {
            ShowNotification(why ?? Text.Of("engine.noWater"));
            AudioManager.PlaySound("error");
            return;
        }
        // Fished on foot: whoever rides gets off first
        GetOffTheMount();
        GetOffTheBike();
        openFishingStance = Stance.Fish;
        openBiteAge = null;
        flow.Fishing = new FishingAttempt(rod, OpenFishing.Hook(cast.Zone, rod, field.Wild, WildLead.Of(flow.Party), fieldRandom), fieldRandom);
        field.Wild.StandDown();
        AudioManager.PlaySound("fish_cast");
    }

    /// <summary>A rod's cast plays out in an open map, as <see cref="UpdateFishing"/> plays it on the grid.</summary>
    private void UpdateOpenFishing(OpenField field, float dt)
    {
        // The people go on about their day; nothing wild comes out, senses or meets anyone
        field.WildMayAct = false;
        field.Run(dt, _ => OpenInput.None, _ => false);
        var cast = flow.Fishing!;
        var before = cast.Stage;
        cast.Assist = Settings.TimingAssist;
        cast.Update(dt, InputManager.IsActionPressed(GameAction.Confirm) || FishingPress);
        FishingPress = false;
        openBiteAge = cast.Stage == FishingStage.Hooked ? (openBiteAge ?? 0f) + dt : null;
        if (cast.Stage != FishingStage.Done)
            openFishingStance = cast.Stage is FishingStage.Hooked or FishingStage.Landed ? Stance.Tug : Stance.Fish;
        if (cast.Stage != before)
        {
            if (cast.Stage == FishingStage.Hooked) AudioManager.PlaySound("fish_bite");
            if (cast.Says)
            {
                if (cast.Stage == FishingStage.Landed) AudioManager.PlaySound("fish_reel");
                flow.Dialogue.ShowDialogue("", new[] { cast.Message });
                flow.State = GameState.Dialogue;
                cast.Read();
                return;
            }
        }
        if (cast.Stage != FishingStage.Done) return;
        flow.Fishing = null;
        // The rod away, or what it hooked fought, and nothing is upon the player the moment after
        field.Wild.Calm();
        hookRolls = KeepTheChain(cast.Caught);
        if (cast.Caught is { } fish && flow.Party.HasUsablePokemon)
        {
            flow.Hooked = true;
            flow.FieldEncounter = true;
            wildSurprised = false;
            var wild = MakeWild(fish, null);
            string place = field.Map.AreaAt(field.Player.Pos)?.Key ?? field.Map.Name;
            MeetWildPokemon(wild, BattleKind.Normal, nuzlockeCatch: Nuzlocke.Meet(flow.Run, flow.RunState, place, wild, flow.Pokedex));
        }
        hookRolls = 0;
    }

    internal sealed partial class Driver
    {
        /// <summary>Where the player's line would lie now in an open map, or null where there is no water to fish ahead.</summary>
        public OpenCast? OpenCastHere => game.flow.Open is { } open ? OpenFishing.Cast(open.Map, open.Player.Pos, open.Player.Yaw) : null;
    }
}
