using System;
using System.Collections.Generic;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Story;

/// <summary>
/// The noon that does not end (plan 46 · CP25, the chapters' II-1; docs/mechanics/rulings.md, "The endless noon"): from
/// Carpathia's fourth badge, once the player stands on the plateau, until Team Zenith's Stilling machine is broken (II-2),
/// the sun stands over the plateau's areas and nowhere else. There the hour <b>is</b> noon: the look, the wild Pokémon,
/// the evolutions, the balls and the scripts that ask for night have it so. Everything is worked out from the story's
/// flags whenever it is asked. GPU-free.
/// </summary>
public static class EndlessNoon
{
    /// <summary>The scene the game starts itself on the plateau's open ground (<c>phone.txt</c>), and the flag it sets, by which the noon holds.</summary>
    public const string Script = "CarpathiaEndlessNoon", Flag = "FLAG_CARPATHIA_ENDLESS_NOON";

    /// <summary>What ends it: the machine broken on the keep's roof.</summary>
    public const string EndedBy = "FLAG_CARPATHIA_STRONGHOLD_DONE";

    /// <summary>Set as the machine breaks and cleared by the terrace's own arrival: the evening owed, which runs over the plateau as the player comes out.</summary>
    public const string Owed = "FLAG_CARPATHIA_EVENING_OWED";

    /// <summary>The room the machine stands in, and the flag its last ring sets as it cracks.</summary>
    public const string Roof = "CetateaCorbului_KeepRoof", MachineBroken = "FLAG_CARPATHIA_MACHINE_BROKEN";

    /// <summary>The badges it takes (the chapters' Act II), and the hour the sun stands at.</summary>
    public const int Badges = 4;
    public const float Hour = 12f;

    /// <summary>The plateau's areas: Ochișoara, the road east, Chipeana, the terrace of the stone faces and the castle.</summary>
    public static readonly IReadOnlySet<string> Areas = new HashSet<string>(StringComparer.Ordinal)
        { "ochisoara", "carpathia_route_9", "chipeana", "platoul_chipurilor", "cetatea_corbului" };

    // ...and the rooms behind their doors, by how their maps' names begin
    private static readonly string[] Rooms = { "Ochisoara_", "Chipeana_", "CetateaCorbului_" };

    /// <summary>Whether a place (an open map's area by its key, a room by its map's name) is the plateau's.</summary>
    public static bool OnThePlateau(string place) => Areas.Contains(place) || Array.Exists(Rooms, r => place.StartsWith(r, StringComparison.Ordinal));

    /// <summary>Whether the sun stands still over a place now.</summary>
    public static bool Holds(StoryState story, string place) => story.Has(Flag) && !story.Has(EndedBy) && OnThePlateau(place);

    /// <summary>Whether the scene that begins it is due where the player stands: on the plateau's open ground with the badges, and never seen.</summary>
    public static bool Due(StoryState story, string area) =>
        !story.Has(Flag) && !story.Has(EndedBy) && story.BadgeCount(RegionDatabase.Carpathia) >= Badges && Areas.Contains(area);

    /// <summary>The time of day at a place: noon's while it holds, the clock's otherwise.</summary>
    public static TimeOfDay TimeAt(StoryState story, string place) => Holds(story, place) ? GameClock.ForHour((int)Hour) : GameClock.Now;
}
