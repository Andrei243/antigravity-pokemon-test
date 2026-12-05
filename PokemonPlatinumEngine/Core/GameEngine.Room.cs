using System;
using PokemonPlatinumEngine.Core.Diagnostics;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Core;

/// <summary>Where a Pokémon the player came by went (<see cref="GameEngine.TakeIn"/>).</summary>
internal enum Kept { OnTheTeam, InABox, Aside }

/// <summary>
/// Room for a Pokémon (found 2026-12-05; <c>docs/mechanics/rulings.md</c>, "No room for a Pokémon"). The PC's
/// <see cref="PcBoxes.Store"/> answers null with every box full, and a giver that didn't read the answer dropped the
/// Pokémon: caught, registered in the Pokédex, told "was transferred to the box", and nowhere. Two rules now, by who
/// decided:
/// <list type="bullet">
/// <item>Where the player chose and the source still holds it, the choice is refused before anything is spent: a ball
/// in a battle (the rules' own refusal, as the original's battle bag), a ball thrown in the field, a picnic's Eggs.</item>
/// <item>Where the game gave it, or the source has let it go already (a script's gift, a revived Fossil, a den's or the
/// Bug-Catching Contest's catch, a reclaimed Pokémon, Pal Park's six, a trade), it is taken in by <see cref="TakeIn"/>,
/// which never drops one: with no place on the team or in a box it is held aside (<see cref="GameFlow.HeldAside"/>,
/// saved, the player's own) and put into a box by itself as soon as one has a place.</item>
/// </list>
/// Ending a script at a gift it can't place was the other way, and is not taken: one in three of the scripts that give
/// a Pokémon have set a flag, hidden someone or taken payment by then.
/// </summary>
public partial class GameEngine
{
    /// <summary>How many more Pokémon the team and the boxes hold between them.</summary>
    internal int RoomLeft => Math.Max(0, flow.Party.Limit - flow.Party.Count) + flow.Boxes.Free;

    /// <summary>
    /// A Pokémon the player comes by: onto the team, into a box once the team is full (or at once, for one that may
    /// not travel with the team: <paramref name="boxOnly"/>), or held aside with a word on the toast where neither has
    /// a place. It is never dropped.
    /// </summary>
    internal Kept TakeIn(Pokemon pokemon, bool boxOnly = false)
    {
        if (!boxOnly && flow.Party.Add(pokemon)) return Kept.OnTheTeam;
        if (flow.Boxes.Store(pokemon) != null) return Kept.InABox;
        flow.HeldAside.Add(pokemon);
        Log.Warn($"The team and every box are full: {pokemon.Species.Name} is held aside until a box has a place ({flow.HeldAside.Count} held).");
        ShowNotification(Text.Of("engine.heldAside.kept", ("name", pokemon.DisplayName)));
        return Kept.Aside;
    }

    /// <summary>
    /// Called every frame: whoever is held aside goes into a box as soon as one has a place, in the order they came,
    /// with one word on the toast. In the field only and with nothing under way, as a save by hand is; into a box and
    /// never onto the team (a run's gift of another type must not travel with it). With nobody held it does nothing.
    /// </summary>
    private void KeepTheHeldAside()
    {
        if (flow.HeldAside.Count == 0 || flow.Boxes.Free <= 0 || !CanSaveNow) return;
        int moved = 0;
        string first = flow.HeldAside[0].DisplayName;
        while (flow.HeldAside.Count > 0 && flow.Boxes.Store(flow.HeldAside[0]) != null)
        {
            flow.HeldAside.RemoveAt(0);
            moved++;
        }
        if (moved == 0) return;
        GiveIds();
        ShowNotification(moved == 1 ? Text.Of("engine.heldAside.boxed", ("name", first)) : Text.Of("engine.heldAside.boxedMany", ("n", moved)));
    }
}
