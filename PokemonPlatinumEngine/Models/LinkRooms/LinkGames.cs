using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Models.LinkRooms;

/// <summary>The two games of the link rooms.</summary>
public enum LinkGame { Rope, Berries }

/// <summary>One of the three players of ours beside the player: their name (<c>rides.player.&lt;name&gt;</c>), the Pokémon of theirs that skips and how well they play, 0 to 1.</summary>
public sealed record LinkPlayer(string Name, string Jumper, float Knack);

/// <summary>A link room: its id in the scripts (<c>ride rope "joyful"</c>, the words <c>rides.room.&lt;id&gt;</c>) and its three players.</summary>
public sealed record LinkRoom(string Id, IReadOnlyList<LinkPlayer> Players);

/// <summary>
/// The link rooms' games, played alone (plan 42 · PS9; ours, rulings "The link rooms' games, played alone"): the two
/// rooms with their players, the teams of a game, the bands of a score that win berries and the keys the bests are kept
/// under. The berries themselves are handed over by each room's own script. GPU-free.
/// </summary>
public static class LinkGames
{
    /// <summary>The screen is told a game and its room by <c>link:&lt;game&gt;:&lt;room&gt;</c>.</summary>
    public const string Prefix = "link:";

    /// <summary>The species that races for berries: the player's own, or one the counter lends.</summary>
    public const string Racer = "Dodrio";

    public static readonly IReadOnlyList<LinkRoom> Rooms = new[]
    {
        new LinkRoom("joyful", new[] { new LinkPlayer("dot", "Marill", 0.82f), new LinkPlayer("finn", "Pikachu", 0.88f), new LinkPlayer("bea", "Snubbull", 0.93f) }),
        new LinkRoom("mossdeep", new[] { new LinkPlayer("practiser", "Spoink", 0.82f), new LinkPlayer("marlo", "Plusle", 0.88f), new LinkPlayer("tess", "Skitty", 0.93f) }),
        // The stall of falling berries at Kitakami's Festival of Masks (plan 34 · PD10): the berry race alone is asked there
        new LinkRoom("kitakami", new[] { new LinkPlayer("emi", "Pachirisu", 0.80f), new LinkPlayer("jun", "Poochyena", 0.86f), new LinkPlayer("rokuro", "Shiftry", 0.92f) })
    };

    public static LinkRoom? Room(string id) => Rooms.FirstOrDefault(r => r.Id == id);

    /// <summary>The scores from which a game wins its first, second and third prize of berries.</summary>
    public static IReadOnlyList<int> BandsOf(LinkGame game) => game == LinkGame.Rope ? RopeBands : BerryBands;

    private static readonly int[] RopeBands = { 200, 500, 1000 };
    private static readonly int[] BerryBands = { 300, 500, 660 };

    /// <summary>The prize a score wins: 0 none, 1 to 3.</summary>
    public static int TierOf(LinkGame game, int score) => BandsOf(game).Count(band => score >= band);

    /// <summary>The key a game's best score and games are kept under in <see cref="Rides.RideRecords"/>, whichever room it was played in.</summary>
    public static string KeyOf(LinkGame game) => game == LinkGame.Rope ? "link:rope" : "link:berries";

    /// <summary>The key of the most turns cleared in one run of the skipping game.</summary>
    public const string TurnsKey = "link:rope:turns";

    public static string CounterOf(LinkGame game, string room) => Prefix + (game == LinkGame.Rope ? "rope" : "berries") + ":" + room;

    public static bool TryRead(string counter, out LinkGame game, out LinkRoom room)
    {
        game = LinkGame.Rope;
        room = Rooms[0];
        var parts = counter.Split(':');
        if (parts.Length != 3 || parts[0] + ":" != Prefix || parts[1] is not ("rope" or "berries") || Room(parts[2]) is not { } found) return false;
        game = parts[1] == "rope" ? LinkGame.Rope : LinkGame.Berries;
        room = found;
        return true;
    }

    private static Athlete AthleteOf(string species) =>
        PokemonDatabase.Get(species) is { } data ? Athlete.Of(data) : new Athlete(species, new AthleteStats(3, 3, 3, 3, 3));

    /// <summary>
    /// The four of a game: the player with <paramref name="mine"/> and the room's three, who skip with their own Pokémon
    /// and race for berries on a Dodrio each.
    /// </summary>
    public static IReadOnlyList<AthlonTeam> Teams(LinkGame game, LinkRoom room, Athlete mine)
    {
        var teams = new List<AthlonTeam> { new("", true, new[] { mine }, 0.85f) };
        foreach (var player in room.Players)
            teams.Add(new AthlonTeam(player.Name, false, new[] { AthleteOf(game == LinkGame.Rope ? player.Jumper : Racer) }, player.Knack));
        return teams;
    }

    /// <summary>The counter's Dodrio, lent to a player whose team has none able.</summary>
    public static Athlete CounterDodrio() => AthleteOf(Racer);
}
