using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// The people and Pokémon who pass by in an open map (style guide, "Open world", "Townsfolk"), handed what they need of
/// the game and added to the frame's figures. The picture's alone: a headless game never asks for them.
/// </summary>
public partial class GameEngine
{
    private readonly OpenTownsfolk townsfolk = new();
    private readonly List<Vector3> openStanding = new();

    private void GatherTownsfolk(OpenField field, Vector3 player)
    {
        if (IsHeadless || NoTownsfolk) return;
        openStanding.Clear();
        foreach (var f in openFigures) if (f.Kind == OpenFigureKind.Person || f.Height > 0.8f) openStanding.Add(f.Feet);
        var ground = field.Map.Ground;
        townsfolk.Gather(field.Map, player, openStanding, FrameClock.Now, world.HeldHour ?? GameClock.Hour, OpenWeatherFx.CountOf(OpenWeatherHere(field)) > 0,
            // (a passer-by is made from the people's files in a moment; sculpted by the kit, each would take seconds)
            CharacterModels.ComesFromAFile(Passersby.Name(1)), () => TownPokemonOf(field.Map),
            (x, z, y) => ground.Footing(x, z, y + 0.6, y - 0.6, walkableOnly: true) is { } on ? (float)on.Y : null, FrameClock.Fixed != null, openFigures);
    }

    /// <summary>Whether a tool wants the streets empty (a shot of the land alone, a run compared with one from before them).</summary>
    internal bool NoTownsfolk { get; set; }

    /// <summary>The small Pokémon of an open map's own zones on land, which live in its towns too: no legendary, none taller than a metre.</summary>
    private static List<TownPokemon> TownPokemonOf(OpenMap map)
    {
        var found = new List<TownPokemon>();
        foreach (string name in map.Zones.Where(z => !z.Water).SelectMany(z => z.Slots).Select(s => s.Species).Distinct().OrderBy(n => n, StringComparer.Ordinal))
        {
            var species = PokemonDatabase.Get(name) ?? PokemonDatabase.SpeciesOfForm(name);
            if (species == null || species.Legendary || species.Mythical) continue;
            float tall = HeightOf(name);
            if (tall is > 1f or < 0.2f) continue;
            bool Has(PokemonType t) => species.PrimaryType == t || species.SecondaryType == t;
            if (Has(PokemonType.Ghost) || Has(PokemonType.Poison) || Has(PokemonType.Water) || Has(PokemonType.Bug)) continue;
            found.Add(new TownPokemon(name, tall, Has(PokemonType.Flying)));
        }
        // A handful, spread over the region's: each is a model to hold
        static List<TownPokemon> Some(List<TownPokemon> all, int most) => all.Count <= most ? all : Enumerable.Range(0, most).Select(i => all[i * all.Count / most]).ToList();
        return Some(found.Where(p => !p.Flies).ToList(), 7).Concat(Some(found.Where(p => p.Flies && p.Height <= 0.7f).ToList(), 3)).ToList();
    }
}
