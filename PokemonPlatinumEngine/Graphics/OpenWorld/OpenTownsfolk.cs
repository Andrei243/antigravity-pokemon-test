using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using System.Threading.Tasks;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>A species that may live in an open map's streets or come down on its squares, with its height in metres.</summary>
internal readonly record struct TownPokemon(string Species, float Height, bool Flies);

/// <summary>
/// Whoever passes by in an open region (style guide, "Open world", "Townsfolk"): people on their way from door to door
/// in the towns, alone, in twos or with a Pokémon at their heels, small Pokémon of the region going about by
/// themselves, flocks pecking on the squares that fly up as the player comes, and a wayfarer or two on each road. All
/// of it is the picture's alone, as <see cref="OpenLife"/> is: nobody of it is in the rules, the save or the hash,
/// none of it can be spoken to or walked into (they step round the player and round the map's own people), and it
/// never draws from <c>Dice</c>. Everyone has a round of a few stops joined over the navigation mesh, planned once an
/// area on a worker; where they are is a pure function of the round and the frame's clock. GPU-free.
/// </summary>
internal sealed class OpenTownsfolk
{
    /// <summary>How near the player an area is planned and shown, how many buildings make a town, and the most who pass by in one.</summary>
    public const float Reach = 220f;
    public const int TownBuildings = 6, MostInATown = 20;

    /// <summary>A region's passers-by: how many looks its towns share, so that no more rigs are held than these.</summary>
    public const int Looks = 20;

    /// <summary>How near they come to the player and to someone who stands, in metres.</summary>
    public const float ClearOfPlayer = 1.15f, ClearOfPeople = 0.85f;

    /// <summary>How near the player comes before a flock flies up, how long it is away, and how fast it goes.</summary>
    public const float Startled = 5f, Away = 26f, FlightSeconds = 4.5f;
    public const int FlockSize = 5;

    /// <summary>One who walks a round: their key, look, pace and place beside or behind the one who leads it.</summary>
    internal sealed record Walker(string Key, string Look, bool Pokemon, float Height, float Aside, float Behind);

    /// <summary>A round and those who walk it: points about half a metre apart, and the stops where they stand a while.</summary>
    internal sealed class Round
    {
        public required Vector3[] Points;
        public required float[] Along;
        public required (float At, float Seconds, float Yaw)[] Stops;
        public required float Pace;
        public required double Offset;
        public required Walker[] Walkers;
        public int Rank;

        /// <summary>Whether the points have been laid on the ground itself (<see cref="LayOnGround"/>).</summary>
        public bool Laid;
        public float Length => Along[^1];
        public double Turn => Length / Pace + Stops.Sum(s => (double)s.Seconds);
    }

    /// <summary>Two to four who have met on a square and stand talking: where, and who.</summary>
    internal sealed record Knot(Vector3 At, string Key, string[] Who, float Turned, int Rank);

    /// <summary>
    /// Someone who stays a while: on a bench (<paramref name="Seat"/>, its height in metres), behind a stall or before one, or
    /// looking up at a town's landmark. <paramref name="On"/> is the place beside them whose ground they are at.
    /// </summary>
    internal sealed record Idler(string Key, string Look, Vector3 At, float Yaw, float Seat, Vector3 On, int Rank);

    /// <summary>The most who stay in one town, and a bench's seat over the ground as <c>OpenMonumentArt</c> builds it.</summary>
    public const int MostIdlers = 44;
    public const float BenchSeat = 0.465f;

    /// <summary>What an area's plan comes to.</summary>
    internal sealed record Plans(List<Round> Rounds, List<Flock> Flocks, List<Knot> Knots, List<Idler> Idlers);

    /// <summary>A flock's place and its birds.</summary>
    internal sealed class Flock
    {
        public required Vector3 At;
        public required string Key;
        public required TownPokemon Species;
        public double FlewUp = double.NegativeInfinity;
        public float Way;
    }

    internal sealed class Folk
    {
        public required OpenArea Area;
        public required bool Town;
        public Vector3 Middle;
        public float Radius;
        public Task<Plans>? Planned;
    }

    private OpenMap? map;
    private readonly List<Folk> folks = new();
    private IReadOnlyList<TownPokemon> species = Array.Empty<TownPokemon>();

    /// <summary>How many the last frame showed, for the harness.</summary>
    public int Shown { get; private set; }

    /// <summary>The share of the streets' people about at an hour: fewest in the small hours, all by day.</summary>
    public static float About(float hour, bool falling)
    {
        hour = ((hour % 24f) + 24f) % 24f;
        float share = hour < 5f ? 0.12f : hour < 8f ? 0.12f + (hour - 5f) / 3f * 0.88f : hour < 18f ? 1f : hour < 23f ? 1f - (hour - 18f) / 5f * 0.75f : 0.2f;
        return falling ? share * 0.45f : share;
    }

    /// <summary>
    /// The frame's passers-by into <paramref name="into"/>: those of the areas within <see cref="Reach"/> of the player.
    /// <paramref name="standing"/> is where the map's own people stand, <paramref name="ground"/> the height of the ground
    /// at a place near a height, <paramref name="wait"/> whether an area's plan is waited for (a tool's fixed clock).
    /// </summary>
    public void Gather(OpenMap of, Vector3 player, IReadOnlyList<Vector3> standing, double time, float hour, bool falling, bool people,
        Func<IReadOnlyList<TownPokemon>> pokemon, Func<float, float, float, float?> ground, bool wait, List<OpenFigure> into)
    {
        if (!ReferenceEquals(map, of)) Begin(of, pokemon());
        Shown = 0;
        float about = About(hour, falling);
        bool laidOne = false;
        foreach (var folk in folks)
        {
            if (Vector2.Distance(new Vector2(folk.Middle.X, folk.Middle.Z), new Vector2(player.X, player.Z)) > folk.Radius + Reach) continue;
            if (folk.Planned == null)
            {
                var known = species;
                folk.Planned = Task.Run(() => Plan(of, folk, known));
                if (wait) folk.Planned.Wait();
            }
            if (!folk.Planned.IsCompletedSuccessfully) continue;
            var (rounds, flocks, knots, idlers) = folk.Planned.Result;
            foreach (var round in rounds)
            {
                bool person = !round.Walkers[0].Pokemon;
                if (person && (!people || round.Rank >= MathF.Ceiling(about * rounds.Count))) continue;
                // (a round a frame: it asks the ground some hundreds of times)
                if (!round.Laid && !laidOne) { LayOnGround(round, ground); laidOne = true; }
                foreach (var w in round.Walkers)
                {
                    var (at, yaw, way) = Where(round, w, time);
                    if (Vector3.DistanceSquared(at, player) > Reach * Reach) continue;
                    {
                        // (the side they pass the player on is kept until they are by, however the player moves meanwhile)
                        float side = asides.GetValueOrDefault(w.Key);
                        at = GoRound(at, way, player, ClearOfPlayer, ref side);
                        asides[w.Key] = side;
                    }
                    foreach (var p in standing) if (MathF.Abs(p.X - at.X) < 3f && MathF.Abs(p.Z - at.Z) < 3f) { float side = 0f; at = GoRound(at, way, p, ClearOfPeople, ref side); }
                    if (Vector3.DistanceSquared(at, player) < 60f * 60f) at.Y = Underfoot(at, way, ground);
                    into.Add(new OpenFigure(w.Pokemon ? OpenFigureKind.Pokemon : OpenFigureKind.Person, w.Key, w.Look, at, yaw, Height: w.Height) { Passing = true });
                    Shown++;
                }
            }
            if (people)
                foreach (var knot in knots)
                {
                    if (knot.Rank >= MathF.Ceiling(about * knots.Count) || Vector3.DistanceSquared(knot.At, player) > Reach * Reach) continue;
                    for (int i = 0; i < knot.Who.Length; i++)
                    {
                        // Round a middle of their own, each turned to it, a head's breadth from an even ring
                        float a = knot.Turned + i * MathF.Tau / knot.Who.Length + (SplitMix.Fnv(knot.Key + i) % 100u) / 100f * 0.4f, far = 0.55f + 0.12f * knot.Who.Length;
                        var at = Clear(knot.At + new Vector3(MathF.Sin(a) * far, 0, MathF.Cos(a) * far), player, ClearOfPlayer);
                        if (ground(at.X, at.Z, at.Y) is { } y) at.Y = y;
                        into.Add(new OpenFigure(OpenFigureKind.Person, $"{knot.Key}/{i}", knot.Who[i], at, MathF.Atan2(knot.At.X - at.X, knot.At.Z - at.Z)) { Passing = true });
                        Shown++;
                    }
                }
            if (people)
                foreach (var who in idlers)
                {
                    if (who.Rank >= MathF.Ceiling(about * idlers.Count) || Vector3.DistanceSquared(who.At, player) > Reach * Reach) continue;
                    bool sits = who.Seat > 0f;
                    // (one of the map's own people may stand there: the place is theirs)
                    if (standing.Any(p => Vector3.DistanceSquared(p, who.At) < (sits ? 0.8f : 1.5f))) continue;
                    var at = sits ? who.At : Clear(who.At, player, ClearOfPlayer);
                    if (ground(who.On.X, who.On.Z, who.On.Y) is { } y) at.Y = y;
                    into.Add(new OpenFigure(OpenFigureKind.Person, who.Key, who.Look, at, who.Yaw) { Passing = true, Posed = sits ? Overworld.Stance.Sit : null, Seat = who.Seat });
                    Shown++;
                }
            if (about > 0.5f) foreach (var flock in flocks) Birds(flock, player, time, into);
        }
    }

    /// <summary>
    /// A round's points put at the ground's own height, each looked for from the one before. The navigation mesh's way goes
    /// straight from corner to corner, up to a metre under or over a flight of deep steps, and a walker on it was drawn now
    /// on the way and now on the step that came within reach.
    /// </summary>
    internal static void LayOnGround(Round r, Func<float, float, float, float?> ground)
    {
        float y = r.Points[0].Y;
        for (int i = 0; i < r.Points.Length; i++)
        {
            var p = r.Points[i];
            if ((ground(p.X, p.Z, y) ?? ground(p.X, p.Z, p.Y)) is { } on) y = on; else y = p.Y;
            r.Points[i] = p with { Y = y };
        }
        r.Laid = true;
    }

    /// <summary>
    /// The ground a walker is drawn on: the mean of it over a pace of their way, so that a flight of deep steps is gone up
    /// and down as a slope and not half a metre in a frame.
    /// </summary>
    private static float Underfoot(Vector3 at, float way, Func<float, float, float, float?> ground)
    {
        float sum = 0f;
        int count = 0;
        for (int i = -2; i <= 2; i++)
            if (ground(at.X + MathF.Sin(way) * 0.3f * i, at.Z + MathF.Cos(way) * 0.3f * i, at.Y) is { } y) { sum += y; count++; }
        return count > 0 ? sum / count : at.Y;
    }

    private readonly Dictionary<string, float> asides = new();

    /// <summary>
    /// A walker's place as they go round someone in their way: to the side they pass on already, by a swell that comes and
    /// goes over twice the distance kept. (Pushed straight away from them, a walker who met them head on swung round
    /// them in a frame or two.)
    /// </summary>
    internal static Vector3 GoRound(Vector3 at, float yaw, Vector3 from, float reach, ref float side)
    {
        if (MathF.Abs(at.Y - from.Y) > 2f) { side = 0f; return at; }
        float sin = MathF.Sin(yaw), cos = MathF.Cos(yaw), dx = at.X - from.X, dz = at.Z - from.Z;
        float along = (dx * sin + dz * cos) / (2.4f * reach), aside = dx * cos - dz * sin;
        if (along * along >= 1f) { side = 0f; return at; }
        if (side == 0f) side = aside < -0.15f * reach ? -1f : 1f;
        if (aside * side >= reach) return at;
        float swell = (1f - along * along) * (1f - along * along);
        float move = (side * reach - aside) * swell;
        return new Vector3(at.X + cos * move, at.Y, at.Z - sin * move);
    }

    /// <summary>A place kept at least so far from another along the ground.</summary>
    private static Vector3 Clear(Vector3 at, Vector3 from, float reach)
    {
        var d = new Vector2(at.X - from.X, at.Z - from.Z);
        float l = d.Length();
        if (l >= reach || MathF.Abs(at.Y - from.Y) > 2f) return at;
        if (l < 1e-3f) { d = new Vector2(1, 0); l = 1f; }
        return new Vector3(from.X + d.X / l * reach, at.Y, from.Z + d.Y / l * reach);
    }

    // ------------------------------------------------------------------ where they are

    /// <summary>Where a walker of a round is at a time, the way they face (radians, nought south) and the way the round goes there, which a stop doesn't turn.</summary>
    internal static (Vector3 At, float Yaw, float Way) Where(Round r, Walker w, double time)
    {
        double t = (time + r.Offset) % r.Turn;
        if (t < 0) t += r.Turn;
        // The way walked and the stops stood at so far
        float walked = 0f, from = 0f;
        (float At, float Seconds, float Yaw)? stood = null;
        foreach (var stop in r.Stops)
        {
            double leg = (stop.At - from) / r.Pace;
            if (t < leg) { walked = from + (float)t * r.Pace; goto On; }
            t -= leg;
            from = walked = stop.At;
            if (t < stop.Seconds) { stood = stop; goto On; }
            t -= stop.Seconds;
        }
        walked = from + (float)t * r.Pace;
    On:
        float s = walked - w.Behind;
        var here = Point(r, s);
        var ahead = Point(r, s + 0.6f) - Point(r, s - 0.6f);
        float yaw = ahead.X * ahead.X + ahead.Z * ahead.Z > 1e-6f ? MathF.Atan2(ahead.X, ahead.Z) : 0f;
        float way = yaw;
        if (w.Aside != 0f) here += new Vector3(MathF.Cos(yaw), 0, -MathF.Sin(yaw)) * w.Aside;
        // Standing, they turn to what they came to see; two together turn half to one another
        if (stood is { } at) yaw = w.Aside != 0f ? at.Yaw + MathF.Sign(w.Aside) * -1.35f : r.Walkers.Length > 1 && !r.Walkers[1].Pokemon ? at.Yaw + 1.35f * MathF.Sign(r.Walkers[1].Aside) : at.Yaw;
        return (here, yaw, way);
    }

    /// <summary>A place along a round, its corners rounded off.</summary>
    private static Vector3 Point(Round r, float s) => (At(r, s - 0.45f) + At(r, s) * 2f + At(r, s + 0.45f)) / 4f;

    private static Vector3 At(Round r, float s)
    {
        float length = r.Length;
        s %= length;
        if (s < 0) s += length;
        int i = Array.BinarySearch(r.Along, s);
        if (i < 0) i = ~i - 1;
        i = Math.Clamp(i, 0, r.Points.Length - 2);
        float span = r.Along[i + 1] - r.Along[i];
        return Vector3.Lerp(r.Points[i], r.Points[i + 1], span > 1e-5f ? (s - r.Along[i]) / span : 0f);
    }

    private void Birds(Flock f, Vector3 player, double time, List<OpenFigure> into)
    {
        double since = time - f.FlewUp;
        if (since < 0) { f.FlewUp = double.NegativeInfinity; since = double.PositiveInfinity; }
        if (since > Away && Vector3.DistanceSquared(player, f.At) < Startled * Startled)
        {
            f.FlewUp = time;
            f.Way = MathF.Atan2(f.At.X - player.X, f.At.Z - player.Z);
            since = 0;
        }
        for (int i = 0; i < FlockSize; i++)
        {
            uint h = SplitMix.Mix(SplitMix.Fnv(f.Key), (uint)i, 3u);
            float U(int shift) => ((h >> shift) & 0xFF) / 255f;
            // On the ground: a few hops about its own spot, then a while pecking
            double beat = time / (2.2 + U(0) * 1.6) + U(8) * 9;
            long hop = (long)Math.Floor(beat);
            Vector3 Spot(long n)
            {
                uint k = SplitMix.Mix(h, (uint)n, 11u);
                float a = (k & 0xFFFF) / 65536f * MathF.Tau, d = 0.5f + ((k >> 16) & 0xFF) / 255f * 1.7f;
                return f.At + new Vector3(MathF.Sin(a) * d, 0, MathF.Cos(a) * d);
            }
            var was = Spot(hop - 1); var now = Spot(hop);
            float go = Math.Clamp((float)(beat - hop) * 4f, 0f, 1f);
            var at = Vector3.Lerp(was, now, go);
            at.Y += MathF.Abs(MathF.Sin(go * MathF.PI * 3f)) * 0.08f * (go < 1f ? 1f : 0f);
            float yaw = MathF.Atan2(now.X - was.X, now.Z - was.Z);
            if (since < Away)
            {
                double u = since - U(16) * 0.45;                                       // no two rise together
                double back = since - (Away - FlightSeconds);
                if (u > FlightSeconds && back < 0) continue;
                float way = f.Way + (U(24) - 0.5f) * 0.9f;
                float t = back >= 0 ? (float)(FlightSeconds - back) : (float)Math.Max(u, 0);
                float speed = 3.2f * t + 0.9f * t * t;
                at += new Vector3(MathF.Sin(way) * speed, 1.9f * t + 0.55f * t * t + MathF.Sin(t * 9f + U(4) * 6f) * 0.12f * MathF.Min(t, 1f), MathF.Cos(way) * speed);
                if (t > 0f) yaw = back >= 0 ? way + MathF.PI : way;
            }
            into.Add(new OpenFigure(OpenFigureKind.Pokemon, $"{f.Key}/{i}", f.Species.Species, at, yaw, Height: f.Species.Height) { Passing = true });
            Shown++;
        }
    }

    // ------------------------------------------------------------------ planning

    private void Begin(OpenMap of, IReadOnlyList<TownPokemon> known)
    {
        map = of;
        species = known;
        folks.Clear();
        var built = of.Buildings.GroupBy(b => of.AreaAt(MiddleOf(b))?.Key).Where(g => g.Key != null).ToDictionary(g => g.Key!, g => g.Count());
        foreach (var area in of.Areas)
        {
            // (nobody strolls through a mine or an ice cave: whoever is there is one of the place's own)
            if (area.Polygon.Count < 3 || OpenLook.CaveAirOf(area.Light) != null) continue;
            float x0 = area.Polygon.Min(p => p.X) / 1000f, x1 = area.Polygon.Max(p => p.X) / 1000f, z0 = area.Polygon.Min(p => p.Z) / 1000f, z1 = area.Polygon.Max(p => p.Z) / 1000f;
            folks.Add(new Folk
            {
                Area = area, Town = built.GetValueOrDefault(area.Key) >= TownBuildings,
                Middle = new Vector3((x0 + x1) / 2f, 0, (z0 + z1) / 2f), Radius = MathF.Sqrt((x1 - x0) * (x1 - x0) + (z1 - z0) * (z1 - z0)) / 2f
            });
        }
    }

    private static OpenPos MiddleOf(OpenBuilding b) => new((b.Box.Min.X + b.Box.Max.X) / 2, b.Box.Min.Y + 500, (b.Box.Min.Z + b.Box.Max.Z) / 2);

    /// <summary>The place before a building's front, and the way someone standing there faces it.</summary>
    private static (OpenPos At, float Yaw) Before(OpenBuilding b, float aside)
    {
        const int Off = 2100;
        int x = (b.Box.Min.X + b.Box.Max.X) / 2, z = (b.Box.Min.Z + b.Box.Max.Z) / 2, y = b.Box.Min.Y + 300;
        int wide = (int)((b.Box.Max.X - b.Box.Min.X) * 0.35f * aside), deep = (int)((b.Box.Max.Z - b.Box.Min.Z) * 0.35f * aside);
        return b.Faces switch
        {
            PokemonPlatinumEngine.Data.Direction.Up => (new OpenPos(x + wide, y, b.Box.Min.Z - Off), 0f),
            PokemonPlatinumEngine.Data.Direction.Left => (new OpenPos(b.Box.Min.X - Off, y, z + deep), MathF.PI / 2f),
            PokemonPlatinumEngine.Data.Direction.Right => (new OpenPos(b.Box.Max.X + Off, y, z + deep), -MathF.PI / 2f),
            _ => (new OpenPos(x + wide, y, b.Box.Max.Z + Off), MathF.PI)
        };
    }

    private static Plans Plan(OpenMap map, Folk folk, IReadOnlyList<TownPokemon> species)
    {
        var rounds = new List<Round>();
        var flocks = new List<Flock>();
        var knots = new List<Knot>();
        var idlers = new List<Idler>();
        if (map.Land?.Nav is not { } mesh) return new Plans(rounds, flocks, knots, idlers);
        var inTheWay = InTheWay(map, folk);
        var d = new SplitMix(SplitMix.Fnv(map.Name + "/" + folk.Area.Key));
        var stops = new List<(OpenPos At, float Yaw)>();
        int buildings = 0;
        foreach (var b in map.Buildings)
        {
            if (map.AreaAt(MiddleOf(b))?.Key != folk.Area.Key) continue;
            buildings++;
            stops.Add(Before(b, d.Range(-1f, 1f)));
        }
        foreach (var m in map.Markers)
            if (folk.Area.Contains(m.Pos) && OpenLook.CaveAirOf(map.AreaAt(m.Pos)?.Light) == null) stops.Add((m.Pos, (float)OpenYaw.Radians(m.Yaw)));
        stops = stops.Where(s => mesh.Nearest(s.At, 2.0) is { } on && !mesh.Polygons[on.Polygon].Swim).Select(s => (mesh.Nearest(s.At, 2.0)!.Value.Point, s.Yaw)).ToList();
        stops = stops.Where(s => !Blocked(inTheWay, new Vector3((float)s.At.MetresX, 0, (float)s.At.MetresZ), 0.3f)).ToList();
        if (stops.Count < 3) return new Plans(rounds, flocks, knots, idlers);
        var grounded = species.Where(s => !s.Flies && s.Height <= 1f).ToList();
        var flying = species.Where(s => s.Flies && s.Height <= 0.7f).ToList();
        int walkers = folk.Town ? Math.Clamp(4 + buildings * 2 / 5, 6, MostInATown) : 2;
        int strays = grounded.Count == 0 ? 0 : folk.Town ? Math.Clamp(buildings / 7, 2, 5) : 0;
        float longest = folk.Town ? 90f : 260f;
        int first = d.Int(Looks);
        for (int n = 0; n < walkers + strays; n++)
        {
            bool stray = n >= walkers;
            // Three stops apart from one another but not across the whole land
            var chosen = new List<(OpenPos At, float Yaw)> { stops[d.Int(stops.Count)] };
            for (int tries = 0; tries < 30 && chosen.Count < 3; tries++)
            {
                var next = stops[d.Int(stops.Count)];
                double far = Math.Sqrt(chosen[^1].At.GroundDistanceSquared(next.At)) / 1000.0;
                if (far > (stray ? 6 : 12) && far < (stray ? 35 : longest) && chosen.All(c => c.At.GroundDistanceSquared(next.At) > 25_000_000L)) chosen.Add(next);
            }
            if (chosen.Count < 2) continue;
            string key = $"passer:{folk.Area.Key}:{n}";
            int number = (int)(SplitMix.Fnv(map.Region) % 5000u) * 100 + (first + n) % Looks;
            string look = Passersby.Name(number);
            var style = stray ? null : Passersby.Of(look);
            float pace = stray ? d.Range(0.9f, 1.4f) : style!.Build switch { BodyBuild.Child => d.Pick(1.5f, 3.4f), BodyBuild.GrownElder => 0.95f, BodyBuild.Teen => d.Range(1.35f, 1.6f), _ => d.Range(1.2f, 1.5f) };
            var party = new List<Walker>();
            if (stray)
            {
                var own = grounded[d.Int(grounded.Count)];
                party.Add(new Walker(key, own.Species, true, own.Height, 0f, 0f));
            }
            else
            {
                party.Add(new Walker(key, look, false, 0f, 0f, 0f));
                float with = d.Float();
                if (with < 0.24f) party.Add(new Walker(key + "b", Passersby.Name(number / 100 * 100 + (first + n + 7) % Looks), false, 0f, d.Pick(-0.85f, 0.85f), 0f));
                else if (with < 0.55f && grounded.Count > 0)
                {
                    var own = grounded[d.Int(grounded.Count)];
                    party.Add(new Walker(key + "p", own.Species, true, own.Height, 0f, 1.0f + own.Height * 0.8f));
                }
            }
            if (Join(mesh, inTheWay, chosen, d, pace, party.ToArray(), stray) is { } round) { round.Rank = rounds.Count; rounds.Add(round); }
        }
        // A flock on a square, a few steps off someone's way
        if (flying.Count > 0)
            for (int n = 0; n < (folk.Town ? 2 : 1); n++)
            {
                var at = stops[d.Int(stops.Count)].At;
                for (int tries = 0; tries < 12; tries++)
                {
                    float a = d.Range(0f, MathF.Tau), far = d.Range(4f, 11f);
                    var spot = at.Plus((int)(MathF.Sin(a) * far * 1000f), 0, (int)(MathF.Cos(a) * far * 1000f));
                    if (!Open(mesh, spot, 2.4f, out float y)) continue;
                    flocks.Add(new Flock { At = new Vector3(spot.X / 1000f, y, spot.Z / 1000f), Key = $"flock:{folk.Area.Key}:{n}", Species = flying[d.Int(flying.Count)] });
                    break;
                }
            }
        // Those who have met and stand talking, off the way itself
        if (folk.Town)
            for (int n = 0; n < Math.Clamp(buildings / 9, 1, 4); n++)
            {
                var at = stops[d.Int(stops.Count)].At;
                for (int tries = 0; tries < 16; tries++)
                {
                    float a = d.Range(0f, MathF.Tau), far = d.Range(3.5f, 10f);
                    var spot = at.Plus((int)(MathF.Sin(a) * far * 1000f), 0, (int)(MathF.Cos(a) * far * 1000f));
                    if (!Open(mesh, spot, 1.6f, out float y)) continue;
                    var place = new Vector3(spot.X / 1000f, y, spot.Z / 1000f);
                    if (Blocked(inTheWay, place, 1.5f) || knots.Any(k => Vector3.DistanceSquared(k.At, place) < 64f)) continue;
                    int region = (int)(SplitMix.Fnv(map.Region) % 5000u) * 100, who = d.Int(Looks);
                    knots.Add(new Knot(place, $"knot:{folk.Area.Key}:{n}", Enumerable.Range(0, d.Pick(2, 2, 3, 4)).Select(i => Passersby.Name(region + (who + i * 3) % Looks)).ToArray(), d.Range(0f, MathF.Tau), knots.Count));
                    break;
                }
            }
        if (folk.Town) Stay(map, folk, mesh, inTheWay, d, idlers);
        return new Plans(rounds, flocks, knots, idlers);
    }

    /// <summary>Whether a monument is one that people stop to look at.</summary>
    private static bool Admired(OpenMonumentKind kind) => kind is OpenMonumentKind.Fountain or OpenMonumentKind.StationClock or OpenMonumentKind.TriumphalArch or >= OpenMonumentKind.BellTower and <= OpenMonumentKind.Headframe or OpenMonumentKind.LongPool or OpenMonumentKind.PosterColumn;

    /// <summary>
    /// Those who stay (2026-12-27): on the benches, one or two together; a seller behind each stall and now and then someone
    /// choosing before it; and one or two before the town's landmarks and fountains. No children sit alone, and the benches are
    /// shared among a few of the town's looks, whose sitting impostors the atlas has room for.
    /// </summary>
    private static void Stay(OpenMap map, Folk folk, OpenNavMesh mesh, List<(float X0, float Z0, float X1, float Z1)> inTheWay, SplitMix d, List<Idler> into)
    {
        int region = (int)(SplitMix.Fnv(map.Region) % 5000u) * 100, first = d.Int(Looks);
        var grown = Enumerable.Range(0, Looks).Select(i => Passersby.Name(region + (first + i) % Looks)).Where(l => Passersby.Of(l)!.Build != BodyBuild.Child).ToList();
        if (grown.Count < 2) return;
        var sitters = grown.Take(6).ToList();
        var found = new List<(Vector3 At, float Yaw, float Seat, Vector3 On, string Look, int Kind)>();
        foreach (var m in map.Monuments)
        {
            bool bench = m.Kind == OpenMonumentKind.Bench, stall = m.Kind == OpenMonumentKind.MarketStall, admired = Admired(m.Kind), terrace = m.Kind == OpenMonumentKind.CafeTerrace;
            if (!bench && !stall && !admired && !terrace || m.Flagged) continue;
            var middle = new OpenPos((m.Box.Min.X + m.Box.Max.X) / 2, m.Box.Min.Y + 300, (m.Box.Min.Z + m.Box.Max.Z) / 2);
            if (!OpenPolygons.Holds(folk.Area.Polygon, middle.X, middle.Z)) continue;
            bool sideways = m.Faces is PokemonPlatinumEngine.Data.Direction.Left or PokemonPlatinumEngine.Data.Direction.Right;
            float wide = (sideways ? m.Box.Max.Z - m.Box.Min.Z : m.Box.Max.X - m.Box.Min.X) / 1000f, deep = (sideways ? m.Box.Max.X - m.Box.Min.X : m.Box.Max.Z - m.Box.Min.Z) / 1000f;
            float turn = m.Faces switch { PokemonPlatinumEngine.Data.Direction.Up => MathF.PI, PokemonPlatinumEngine.Data.Direction.Right => MathF.PI / 2f, PokemonPlatinumEngine.Data.Direction.Left => -MathF.PI / 2f, _ => 0f };
            float cos = MathF.Cos(turn), sin = MathF.Sin(turn), x = middle.X / 1000f, z = middle.Z / 1000f, y = m.Box.Min.Y / 1000f;
            // A place of the thing's own: across it, and out from its front
            Vector3 At(float across, float ahead) => new(x + across * cos + ahead * sin, y, z - across * sin + ahead * cos);
            string Anyone() => Passersby.Name(region + d.Int(Looks));
            if (bench)
            {
                float who = d.Float();
                // (the walked ground begins a body's width off the bench's box)
                var feet = At(0f, deep / 2f + 0.85f);
                if (who > 0.6f || !Open(mesh, new OpenPos((int)(feet.X * 1000f), middle.Y, (int)(feet.Z * 1000f)), 0.2f, out float land)) continue;
                // (a box may begin under the ground its bench stands on)
                y = land;
                int one = d.Int(sitters.Count);
                bool two = who < 0.26f && wide >= 1.7f;
                float side = two ? 0.42f : d.Range(-0.35f, 0.35f);
                found.Add((At(side, -0.06f), turn, BenchSeat, At(side, 0.9f), sitters[one], 0));
                if (two) found.Add((At(-side, -0.06f), turn, BenchSeat, At(-side, 0.9f), sitters[(one + 1 + d.Int(sitters.Count - 1)) % sitters.Count], 0));
            }
            else if (terrace)
            {
                // A café: two in three of its tables taken, by one, two or three who look at one another
                var before = At(0f, deep / 2f + 0.85f);
                if (Open(mesh, new OpenPos((int)(before.X * 1000f), middle.Y, (int)(before.Z * 1000f)), 0.2f, out float land)) y = land;
                foreach (var (at, chairs) in OpenMonumentArt.Tables(wide, deep))
                {
                    if (d.Float() > 0.66f) continue;
                    int seated = Math.Min(chairs.Length, d.Pick(1, 2, 2, 3)), one = d.Int(sitters.Count);
                    for (int c = 0; c < seated; c++)
                    {
                        float a = chairs[c], out_ = OpenMonumentArt.ChairOut + 0.02f;
                        found.Add((At(at.X + MathF.Sin(a) * out_, at.Y + MathF.Cos(a) * out_), turn + a + MathF.PI, BenchSeat, At(at.X + MathF.Sin(a) * 1.1f, at.Y + MathF.Cos(a) * 1.1f), sitters[(one + c) % sitters.Count], 0));
                    }
                }
            }
            else if (stall)
            {
                float hd = MathF.Min(deep / 2f, 1.3f) - 0.1f;
                var front = At(0f, deep / 2f + 0.85f);
                if (Open(mesh, new OpenPos((int)(front.X * 1000f), middle.Y, (int)(front.Z * 1000f)), 0.2f, out float land)) y = land;
                found.Add((At(d.Range(-0.4f, 0.4f), -hd - 0.05f), turn, 0f, At(0f, -hd - 0.05f), grown[d.Int(grown.Count)], 1));
                if (d.Float() < 0.6f)
                {
                    float across = d.Range(-0.3f, 0.3f) * wide;
                    var before = At(across, hd + 0.55f);
                    if (Open(mesh, new OpenPos((int)(before.X * 1000f), middle.Y, (int)(before.Z * 1000f)), 0.25f, out _)) found.Add((before, turn + MathF.PI + d.Range(-0.3f, 0.3f), 0f, before, Anyone(), 2));
                }
            }
            else
                for (int n = 0, wanted = d.Pick(1, 1, 2); n < 14 && wanted > 0; n++)
                {
                    float a = d.Range(0f, MathF.Tau), far = d.Range(1.7f, 4f);
                    var way = new Vector2(MathF.Sin(a), MathF.Cos(a));
                    // (from the box's own edge out, along the way)
                    float edge = MathF.Min((m.Box.Max.X - m.Box.Min.X) / 2000f / MathF.Max(1e-3f, MathF.Abs(way.X)), (m.Box.Max.Z - m.Box.Min.Z) / 2000f / MathF.Max(1e-3f, MathF.Abs(way.Y)));
                    var place = new Vector3(x + way.X * (edge + far), y, z + way.Y * (edge + far));
                    if (!Open(mesh, new OpenPos((int)(place.X * 1000f), middle.Y, (int)(place.Z * 1000f)), 0.4f, out float on) || Blocked(inTheWay, place, 0.5f)) continue;
                    if (found.Any(f => Vector3.DistanceSquared(f.At, place) < 1.4f)) continue;
                    found.Add((place with { Y = on }, a + MathF.PI, 0f, place with { Y = on }, Anyone(), 3));
                    wanted--;
                }
        }
        // Who goes home last is by chance, but every kind of them has its share where the town has more than are shown
        var order = found.Select((f, i) => (f, i, By: SplitMix.Fnv($"{folk.Area.Key}:{i}"))).OrderBy(e => e.By).Take(MostIdlers).ToList();
        foreach (var (f, i, _) in order) into.Add(new Idler($"stays:{folk.Area.Key}:{i}", f.Look, f.At, f.Yaw, f.Seat, f.On, into.Count));
    }

    /// <summary>What stands about an area that the mesh knows nothing of (a flower bed, a bench, a tree's trunk), as boxes on the ground in metres.</summary>
    private static List<(float X0, float Z0, float X1, float Z1)> InTheWay(OpenMap map, Folk folk)
    {
        var boxes = new List<(float, float, float, float)>();
        foreach (var m in map.Monuments)
        {
            var b = m.Box;
            // (what is walked under or over is no hindrance, nor is anything as large as a building: the mesh has those)
            if (m.Kind is OpenMonumentKind.Rosette or OpenMonumentKind.Festoon or OpenMonumentKind.TriumphalArch or OpenMonumentKind.Arcade or OpenMonumentKind.WashingLine or OpenMonumentKind.LanternLine or OpenMonumentKind.Gatehouse
                or OpenMonumentKind.Jetty or OpenMonumentKind.CarvedGate or OpenMonumentKind.DojoGate or OpenMonumentKind.TunnelMouth or OpenMonumentKind.TerariumDome or OpenMonumentKind.BattleCourt) continue;
            if (b.Max.X - b.Min.X > 14_000 || b.Max.Z - b.Min.Z > 14_000 || !folk.Area.Contains(new OpenPos((b.Min.X + b.Max.X) / 2, Math.Clamp((b.Min.Y + b.Max.Y) / 2, folk.Area.MinY, folk.Area.MaxY - 1), (b.Min.Z + b.Max.Z) / 2))) continue;
            boxes.Add((b.Min.X / 1000f, b.Min.Z / 1000f, b.Max.X / 1000f, b.Max.Z / 1000f));
        }
        foreach (var t in map.Trees)
            if (OpenPolygons.Holds(folk.Area.Polygon, t.X, t.Z)) boxes.Add((t.X / 1000f - 0.35f, t.Z / 1000f - 0.35f, t.X / 1000f + 0.35f, t.Z / 1000f + 0.35f));
        return boxes;
    }

    private static bool Blocked(List<(float X0, float Z0, float X1, float Z1)> boxes, Vector3 at, float clear)
    {
        foreach (var b in boxes) if (at.X > b.X0 - clear && at.X < b.X1 + clear && at.Z > b.Z0 - clear && at.Z < b.Z1 + clear) return true;
        return false;
    }

    /// <summary>A place put out of whatever it stands in, by the nearest side.</summary>
    private static Vector3 PutOut(List<(float X0, float Z0, float X1, float Z1)> boxes, Vector3 at, float clear)
    {
        foreach (var b in boxes)
        {
            float w = at.X - (b.X0 - clear), e = b.X1 + clear - at.X, n = at.Z - (b.Z0 - clear), s = b.Z1 + clear - at.Z;
            if (w <= 0 || e <= 0 || n <= 0 || s <= 0) continue;
            float least = MathF.Min(MathF.Min(w, e), MathF.Min(n, s));
            if (least == w) at.X -= w; else if (least == e) at.X += e; else if (least == n) at.Z -= n; else at.Z += s;
        }
        return at;
    }

    /// <summary>Whether the ground all round a place is open and about level, and its height.</summary>
    private static bool Open(OpenNavMesh mesh, OpenPos at, float reach, out float y)
    {
        y = 0f;
        if (mesh.PolygonAt(at) is not { } on || mesh.Polygons[on].Swim) return false;
        double here = mesh.FeetIn(mesh.Polygons[on], at.MetresX, at.MetresZ);
        y = (float)here;
        for (int k = 0; k < 8; k++)
        {
            float a = k * MathF.PI / 4f;
            var p = at.Plus((int)(MathF.Sin(a) * reach * 1000f), 0, (int)(MathF.Cos(a) * reach * 1000f));
            if (mesh.PolygonAt(p) is not { } q || mesh.Polygons[q].Swim || Math.Abs(mesh.FeetIn(mesh.Polygons[q], p.MetresX, p.MetresZ) - here) > 0.12) return false;
        }
        return true;
    }

    /// <summary>The stops joined into a round over the mesh, kept a little to the right of the way where there is room; null where they don't join.</summary>
    private static Round? Join(OpenNavMesh mesh, List<(float X0, float Z0, float X1, float Z1)> inTheWay, List<(OpenPos At, float Yaw)> stops, SplitMix d, float pace, Walker[] party, bool stray)
    {
        var points = new List<Vector3>();
        var ends = new List<(int Point, float Seconds, float Yaw)>();
        float lane = d.Range(0.35f, 1.1f);
        for (int i = 0; i < stops.Count; i++)
        {
            var (from, _) = stops[i];
            var (to, yaw) = stops[(i + 1) % stops.Count];
            if (NavPath.Find(mesh, from, to, OpenNavFlags.Walk) is not { } path || path.Length > 420) return null;
            var c = path.Corners;
            for (int k = 0; k + 1 < c.Count; k++)
            {
                var a = new Vector3((float)c[k].MetresX, (float)c[k].MetresY, (float)c[k].MetresZ);
                var b = new Vector3((float)c[k + 1].MetresX, (float)c[k + 1].MetresY, (float)c[k + 1].MetresZ);
                float length = Vector2.Distance(new Vector2(a.X, a.Z), new Vector2(b.X, b.Z));
                int steps = Math.Max(1, (int)MathF.Ceiling(length / 0.5f));
                var way = length > 1e-4f ? (b - a) / length : Vector3.UnitZ;
                var right = new Vector3(-way.Z, 0, way.X);
                for (int j = k == 0 && points.Count > 0 ? 1 : 0; j < steps; j++)
                {
                    var p = Vector3.Lerp(a, b, j / (float)steps);
                    if (mesh.PolygonAt(OpenPos.FromMetres(p.X, p.Y, p.Z)) is { } under) p.Y = (float)mesh.FeetIn(mesh.Polygons[under], p.X, p.Z);
                    // The first and the last metre come to the stop itself
                    float ease = Math.Clamp(MathF.Min(k == 0 ? j * 0.5f : 9f, k + 2 == c.Count ? length - j * 0.5f : 9f) / 1.5f, 0f, 1f);
                    foreach (float share in new[] { 1f, 0.6f, 0.3f })
                    {
                        var aside = p + right * (lane * share * ease);
                        if (mesh.PolygonAt(OpenPos.FromMetres(aside.X, aside.Y, aside.Z)) is not { } q || mesh.Polygons[q].Swim) continue;
                        aside.Y = (float)mesh.FeetIn(mesh.Polygons[q], aside.X, aside.Z);
                        if (MathF.Abs(aside.Y - p.Y) > 0.4f) continue;
                        p = aside;
                        break;
                    }
                    points.Add(p);
                }
            }
            points.Add(new Vector3((float)to.MetresX, (float)to.MetresY, (float)to.MetresZ));
            ends.Add((points.Count - 1, stray ? d.Range(4f, 14f) : pace > 3f ? d.Range(1.5f, 4f) : d.Range(5f, 18f), yaw));
        }
        // The lanes of one leg and the next meet in a jump of a step at most: smoothed as the way is
        // (and round whatever stands in the way, the bend eased in along the way before it)
        for (int pass = 0; pass < 9; pass++)
        {
            for (int i = 1; i + 1 < points.Count; i++) points[i] = (points[i - 1] + points[i] * 2f + points[i + 1]) / 4f;
            for (int i = 1; i + 1 < points.Count; i++) points[i] = PutOut(inTheWay, points[i], 0.45f);
        }
        var along = new float[points.Count];
        for (int i = 1; i < points.Count; i++) along[i] = along[i - 1] + Vector2.Distance(new Vector2(points[i].X, points[i].Z), new Vector2(points[i - 1].X, points[i - 1].Z));
        if (along[^1] < 12f) return null;
        var round = new Round { Points = points.ToArray(), Along = along, Stops = ends.Select(e => (along[e.Point], e.Seconds, e.Yaw)).ToArray(), Pace = pace, Offset = 0, Walkers = party };
        return new Round { Points = round.Points, Along = along, Stops = round.Stops, Pace = pace, Offset = d.Float() * round.Turn, Walkers = party };
    }
}
