using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Core.Autoplay;

/// <summary>
/// The bot on an <see cref="Autoplay.Itinerary"/> (plan 16 · T13): while legs are left, the field's free frames go to
/// the current leg instead of the bot's own goals. The way to a leg's tile is searched with no bound but a count of
/// tiles (<see cref="Policy.Route"/>), across maps by their warps (<see cref="Itinerary.NextMap"/>), followed a step
/// at a time and searched again whenever the player is off it or stands still against something; armed triggers
/// that are not the leg's are kept off where another way exists. Scenes, battles and questions on the way are played
/// as the bot plays them anywhere.
/// </summary>
internal sealed partial class Autoplayer
{
    /// <summary>How long a leg may take in the free field before it counts as failed (a leg of training excepted).</summary>
    public const float LegSeconds = 150f;

    /// <summary>The way through the story the bot is following; null for its own goals.</summary>
    public Itinerary? Itinerary { get; set; }

    /// <summary>The lead's share of its HP under which a trainer goes to the nurse.</summary>
    public const float TrainHealShare = 0.45f;

    private List<Direction>? route;
    private List<(int X, int Y)>? routeTiles;
    private string routeMap = "";
    private int routeLeg = -1;
    private float stillSeconds;
    private (string Map, int X, int Y) lastTile;
    private int reroutes;
    private float legClock;
    private bool trainToSecond;
    private bool healing;
    private int healingLevel = -1;
    private readonly Dictionary<(string, string), string?> nextMaps = new();
    private readonly Dictionary<(string Room, int Leg), Warp> exitChoice = new();
    private bool detoured;
    // Free (plan 30 · FM9): the last step of a leg is a glide that lands a few frames after it is steered, so the leg is
    // judged once the body is counted off the tile it set out from (or after a second)
    private (int X, int Y)? takenFrom;
    private float takenWait;

    /// <summary>The team as it stands, a line each: the species and the level.</summary>
    public IEnumerable<string> Team => game.Party.Members.Select(p => $"{p.Species.Name} {p.Level} ({p.CurrentHP}/{p.MaxHP} HP)");

    private ActionFrame Follow(Itinerary it, float dt)
    {
        var map = game.Map;
        var player = game.Player;
        var leg = it.Current!;
        openVia = null;
        if (routeLeg != it.Index)
        {
            routeLeg = it.Index;
            legClock = 0f;
            Forget();
            healing = false;
        }

        // A leg whose thing was done: over once what it started is over, or tried again if nothing started
        if (it.Taken && takenFrom is { } from && player.MovesFreely(map) && (player.GridX, player.GridY) == from && takenWait < 1f)
        {
            takenWait += dt;
            return ActionFrame.None;
        }
        takenFrom = null;
        takenWait = 0f;
        if (it.Taken)
        {
            it.Taken = false;
            if (leg.Kind == LegKind.Train) Forget();
            else if ((it.SawScript || leg.Kind is LegKind.Enter or LegKind.Reach) && (leg.Until == null || leg.Until(game.Story))) { Next(it); return ActionFrame.None; }
            else if (Failed(it, it.SawScript ? "what it was for didn't come" : "nothing started")) return ActionFrame.None;
        }

        legClock += dt;
        if (leg.Kind != LegKind.Train && legClock > LegSeconds)
        {
            legClock = 0f;
            Forget();
            if (Failed(it, "out of time")) return ActionFrame.None;
        }

        switch (leg.Kind)
        {
            case LegKind.Enter:
                if (map.Name == leg.Map) { Next(it); return ActionFrame.None; }
                return Elsewhere(it, leg.Map);
            case LegKind.Reach:
                if (map.Name == leg.Map && player.GridX == leg.X && player.GridY == leg.Y) { Next(it); return ActionFrame.None; }
                // (onto a warp panel the last step taken is the leg done: the panel carries the player off it before it is stood on)
                return Toward(it, leg.Map, (x, y) => x == leg.X && y == leg.Y, leg.X, leg.Y, null,
                    onLastStep: map.Name == leg.Map && WarpPanels.IsPanel(map, leg.X, leg.Y) ? () => it.Taken = true : null);
            case LegKind.Trigger:
                return ToTrigger(it, leg);
            case LegKind.Talk:
            {
                if (map.Name != leg.Map) return Elsewhere(it, leg.Map);
                var who = map.NPCs.FirstOrDefault(n => n.Key == leg.What && (leg.Place == null || (n.ScriptFile ?? map.ScriptFileAt(n.GridX, n.GridY)) == leg.Place));
                if (who == null) return Failed(it, "nobody of that key here") ? ActionFrame.None : ActionFrame.None;
                return ToSpeak(it, who);
            }
            case LegKind.Heal:
                return ToNurse(it, leg.Map);
            case LegKind.Train:
                return Train(it, leg);
            case LegKind.OpenTrigger or LegKind.OpenTalk or LegKind.OpenReach:
                // A leg of an open map, from a room: out by the room's ways to it (plan 33 · GL6)
                return Elsewhere(it, leg.Map);
        }
        return ActionFrame.None;
    }

    private void Next(Itinerary it, bool givenUp = false)
    {
        it.Advance(givenUp);
        (givenUp ? Report.LegsGivenUp : Report.Legs).Add(givenUp ? (it.GivenUp[^1]) : it.Done[^1]);
        Forget();
        engine.Steering = null;
    }

    // A try of the leg failed: true when the leg is given up for it
    private bool Failed(Itinerary it, string why)
    {
        Forget();
        engine.Steering = null;
        if (++it.Tries < Itinerary.MostTries) return false;
        Report.LegsGivenUp.Add($"{it.Current} ({why})");
        it.Advance(givenUp: true);
        return true;
    }

    private void Forget()
    {
        route = null;
        routeTiles = null;
        reroutes = 0;
        stillSeconds = 0f;
    }

    private ActionFrame ToTrigger(Itinerary it, Leg leg)
    {
        var map = game.Map;
        if (map.Name != leg.Map) return Elsewhere(it, leg.Map);
        var trigger = map.Triggers.FirstOrDefault(t => t.Script == leg.What && (leg.Place == null || t.ScriptFile == leg.Place));
        if (trigger == null)
            return Failed(it, "no such trigger") ? ActionFrame.None : ActionFrame.None;
        if (!Armed(trigger))
        {
            // Already played, by the way the story went: nothing to step onto
            Next(it);
            return ActionFrame.None;
        }
        var player = game.Player;
        if (trigger.Covers(player.GridX, player.GridY))
        {
            // Standing on it with nothing started: off and on again
            return Toward(it, leg.Map, (x, y) => !trigger.Covers(x, y), player.GridX, player.GridY, null);
        }
        return Toward(it, leg.Map, trigger.Covers, trigger.X + trigger.Width / 2, trigger.Y + trigger.Depth / 2, trigger, onLastStep: () => it.Taken = true);
    }

    private bool Armed(StepTrigger t) => t.Variable == null || game.Story.Var(t.Variable) == t.Value;

    // To a tile beside someone (or across a counter from them), then turned to them and spoken to
    private ActionFrame ToSpeak(Itinerary it, NPC who)
    {
        var map = game.Map;
        var player = game.Player;
        var stands = StandsFor(map, who);
        if (stands.TryGetValue((player.GridX, player.GridY), out var face))
        {
            Forget();
            if (player.Facing != face)
            {
                engine.Steering = (face, false);
                return ActionFrame.None;
            }
            engine.Steering = null;
            it.Taken = true;
            it.SawScript = false;
            game.Interact();
            return ActionFrame.None;
        }
        return Toward(it, map.Name, (x, y) => stands.ContainsKey((x, y)), who.GridX, who.GridY, null);
    }

    private static Dictionary<(int X, int Y), Direction> StandsFor(Map map, NPC who)
    {
        var stands = new Dictionary<(int X, int Y), Direction>();
        foreach (var way in new[] { Direction.Down, Direction.Up, Direction.Left, Direction.Right })
        {
            var (dx, dy) = FieldMovement.Delta(way);
            stands.TryAdd((who.GridX - dx, who.GridY - dy), way);
            if (map.IsCounter(who.GridX - dx, who.GridY - dy)) stands.TryAdd((who.GridX - 2 * dx, who.GridY - 2 * dy), way);
        }
        return stands;
    }

    private ActionFrame ToNurse(Itinerary it, string center)
    {
        var map = game.Map;
        if (map.Name != center) return Elsewhere(it, center);
        var nurse = map.NPCs.FirstOrDefault(n => n.IsHealingNurse);
        if (nurse == null) return Failed(it, "no nurse") ? ActionFrame.None : ActionFrame.None;
        return ToSpeak(it, nurse);
    }

    // To and fro over a stretch until the lead is of the level, to the nurse whenever it is low
    private ActionFrame Train(Itinerary it, Leg leg)
    {
        var team = game.Party.Members.Where(p => !p.IsEgg).ToList();
        var lead = team.FirstOrDefault(p => !p.IsFainted) ?? team.FirstOrDefault();
        if (lead == null) return Failed(it, "no team") ? ActionFrame.None : ActionFrame.None;
        if (lead.Level >= leg.Level)
        {
            Next(it);
            return ActionFrame.None;
        }
        bool low = team.Any(p => p.IsFainted) || lead.CurrentHP < lead.MaxHP * TrainHealShare;
        if (low && leg.Center != null)
        {
            if (!healing) Forget();
            healing = true;
        }
        if (healing)
        {
            if (!low && game.Map.Name == leg.Center)
            {
                healing = false;
                Forget();
            }
            else return leg.Center != null ? ToNurse(it, leg.Center) : ActionFrame.None;
        }
        var player = game.Player;
        if (game.Map.Name == leg.Map)
        {
            if (player.GridX == leg.X && player.GridY == leg.Y && !trainToSecond) { trainToSecond = true; Forget(); }
            else if (player.GridX == leg.X2 && player.GridY == leg.Y2 && trainToSecond) { trainToSecond = false; Forget(); }
        }
        int tx = trainToSecond ? leg.X2 : leg.X, ty = trainToSecond ? leg.Y2 : leg.Y;
        if (healingLevel != lead.Level) { healingLevel = lead.Level; it.Tries = 0; }
        return Toward(it, leg.Map, (x, y) => x == tx && y == ty, tx, ty, null);
    }

    // Toward another map, aimed at where on it the current leg is going (a trigger, a person, the nurse), so that of a
    // cave's two ways out the one on the right side is taken
    private ActionFrame Elsewhere(Itinerary it, string targetMap)
    {
        var leg = it.Current!;
        var there = MapDatabase.Get(targetMap);
        (int X, int Y) aim = (0, 0);
        if (leg.Kind is LegKind.Heal || leg.Kind == LegKind.Train && targetMap == leg.Center)
        {
            if (there.Everyone.FirstOrDefault(n => n.IsHealingNurse) is { } nurse) aim = (nurse.GridX, nurse.GridY);
        }
        else if (leg.Kind == LegKind.Trigger && there.Triggers.FirstOrDefault(t => t.Script == leg.What && (leg.Place == null || t.ScriptFile == leg.Place)) is { } t)
            aim = (t.X, t.Y);
        else if (leg.Kind == LegKind.Talk && there.Everyone.FirstOrDefault(n => n.Key == leg.What
                     && (leg.Place == null || (n.ScriptFile ?? there.ScriptFileAt(n.GridX, n.GridY)) == leg.Place)) is { } who)
            aim = (who.GridX, who.GridY);
        else if (leg.Kind is LegKind.Reach or LegKind.Train)
            aim = (leg.X, leg.Y);
        return Toward(it, targetMap, (_, _) => false, aim.X, aim.Y, null);
    }

    /// <summary>
    /// A grid map by its name for the way across maps, or null for an open map's name (plan 33 · GL6): the map database
    /// answers a name it doesn't know with the map of Sinnoh, whose warps would lay a way through another region.
    /// </summary>
    private Map? GridMap(string name) => engine.OpenMapNamed(name) != null ? null : MapDatabase.Get(name);

    /// <summary>
    /// The first map on the way from a grid room out to an open map by the rooms' own ways (plan 33 · GL6: a room of
    /// Motostoke to a room of Turffield is a walk across the open map between their doors), or null where none leads out.
    /// </summary>
    private string? OpenMapOutOf(string from)
    {
        var cameFrom = new Dictionary<string, string> { [from] = from };
        var queue = new Queue<string>();
        queue.Enqueue(from);
        while (queue.Count > 0)
        {
            string here = queue.Dequeue();
            if (GridMap(here) is not { } map) continue;
            foreach (var warp in map.Warps)
            {
                string there = warp.TargetMap;
                if (warp.Shut || string.IsNullOrEmpty(there) || cameFrom.ContainsKey(there)) continue;
                cameFrom[there] = here;
                if (engine.OpenMapNamed(there) != null)
                {
                    while (cameFrom[there] != from) there = cameFrom[there];
                    return there;
                }
                queue.Enqueue(there);
            }
        }
        return null;
    }

    // Where on a map between the way on toward the target map starts: the first warp of it that leads to the map after it
    private (int X, int Y)? OnwardDoor(string between, string targetMap)
    {
        if (Itinerary.NextMap(between, targetMap, GridMap) is not { } after) return null;
        return MapDatabase.Get(between).Warps.FirstOrDefault(w => w.TargetMap == after && !w.Shut) is { } door ? (door.SourceX, door.SourceY) : null;
    }

    // No way on this map to the goal: a way off it whose map leads back onto it nearer the goal (a cave or a gate between)
    private bool Detour(Map map, int px, int py, int tx, int ty, out Func<int, int, bool> goal, out (int X, int Y) aim)
    {
        int now = Math.Abs(tx - px) + Math.Abs(ty - py);
        var doors = new HashSet<(int X, int Y)>();
        aim = (px, py);
        int best = int.MaxValue;
        foreach (var warp in map.Warps)
        {
            if (warp.Shut || warp.TargetMap == map.Name || string.IsNullOrEmpty(warp.TargetMap)) continue;
            var other = MapDatabase.Get(warp.TargetMap);
            if (other == map) continue;
            int back = other.Warps.Where(w => w.TargetMap == map.Name && !w.Shut)
                .Select(w => Math.Abs(w.TargetX - tx) + Math.Abs(w.TargetY - ty)).DefaultIfEmpty(int.MaxValue).Min();
            if (back >= now - 4) continue;
            doors.Add((warp.SourceX, warp.SourceY));
            int d = Math.Abs(warp.SourceX - px) + Math.Abs(warp.SourceY - py);
            if (d < best) { best = d; aim = (warp.SourceX, warp.SourceY); }
        }
        goal = (x, y) => doors.Contains((x, y));
        return doors.Count > 0;
    }

    /// <summary>
    /// A step toward a goal on <paramref name="targetMap"/>: on another map, toward the warp that leads on to it; on
    /// it, along the route to the nearest tile <paramref name="goal"/> accepts, kept and searched again as needed.
    /// </summary>
    private ActionFrame Toward(Itinerary it, string targetMap, Func<int, int, bool> goal, int tx, int ty, StepTrigger? mine, Action? onLastStep = null)
    {
        var map = game.Map;
        var player = game.Player;
        int px = player.GridX, py = player.GridY;

        if (map.Name != targetMap)
        {
            if (!nextMaps.TryGetValue((map.Name, targetMap), out string? next))
            {
                next = Itinerary.NextMap(map.Name, targetMap, GridMap);
                // No way through the rooms: out to an open map the room's ways lead to, whose doors lead on (plan 33 · GL6)
                next ??= OpenMapOutOf(map.Name);
                nextMaps[(map.Name, targetMap)] = next;
            }
            if (next == null) return Failed(it, $"no way from {map.Name} to {targetMap}") ? ActionFrame.None : ActionFrame.None;
            var ways = map.Warps.Where(w => w.TargetMap == next && !w.Shut && (w.SourceX, w.SourceY) != (px, py)).ToList();
            if (ways.Count == 0) return Failed(it, $"no way to {next}") ? ActionFrame.None : ActionFrame.None;
            // Of several ways to the next map, the one that comes out nearest where the leg is going; on the way through a
            // map between (plan 23 · Z4: Victory Road, whose two mouths both open on the map of Kalos, one on Route 21 and
            // one on the League's terrace), the one that comes out nearest the way on from it; or else the nearest
            (int X, int Y)? onward = next == targetMap ? ((tx, ty) != (0, 0) ? (tx, ty) : null) : OnwardDoor(next, targetMap);
            // Out to an open map (plan 33 · GL6): by the way whose door there stands nearest where the leg goes on to
            if (engine.OpenMapNamed(next) is { } open && OpenGoalOf(it.Current!, open) is { } goalThere)
            {
                // (the way whose door's marker has a way over the open ground to the goal first, else the nearest; chosen
                // once a leg, since a way over the open ground is a search of the whole navigation mesh)
                if (!exitChoice.TryGetValue((map.Name, it.Index), out var byDoor) || !ways.Contains(byDoor))
                {
                    var grants = OpenWorld.OpenGrants.Of(game.Story, Data.RegionDatabase.RegionOfMap(open.Name)?.Id);
                    byDoor = ways.OrderBy(w => open.DoorBackFrom(map.Name, w.SourceX, w.SourceY) is { } d && open.Marker(d.Out) is { } m
                            ? (Policy.Route(open, m.Pos, goalThere, grants) != null ? 0 : 1) : 2)
                        .ThenBy(w => open.DoorBackFrom(map.Name, w.SourceX, w.SourceY) is { } d && open.Marker(d.Out) is { } m
                            ? m.Pos.GroundDistanceSquared(goalThere) : long.MaxValue).First();
                    exitChoice[(map.Name, it.Index)] = byDoor;
                }
                onward = null;
                ways = new List<Warp> { byDoor };
            }
            var aim = onward is { } o
                ? ways.OrderBy(w => Math.Abs(w.TargetX - o.X) + Math.Abs(w.TargetY - o.Y)).First()
                : ways.OrderBy(w => Math.Abs(w.SourceX - px) + Math.Abs(w.SourceY - py)).First();
            var doors = ways.Where(w => w.TargetX == aim.TargetX && w.TargetY == aim.TargetY || Math.Abs(w.SourceX - aim.SourceX) + Math.Abs(w.SourceY - aim.SourceY) <= 2)
                .Select(w => (w.SourceX, w.SourceY)).ToHashSet();
            goal = (x, y) => doors.Contains((x, y));
            (tx, ty) = (aim.SourceX, aim.SourceY);
            mine = null;
            onLastStep = null;
        }

        // Standing still against something, or off the route: searched again
        var here = (map.Name, px, py);
        if (here == lastTile) stillSeconds += 1f / 60f;
        else { stillSeconds = 0f; lastTile = here; }
        int at = routeTiles == null || routeMap != map.Name ? -1 : routeTiles.IndexOf((px, py));
        if (at < 0 || at >= route!.Count || stillSeconds > 1.5f)
        {
            if (stillSeconds > 1.5f && ++reroutes > 6)
            {
                stillSeconds = 0f;
                return Failed(it, $"stuck at {map.Name} {px},{py}") ? ActionFrame.None : ActionFrame.None;
            }
            stillSeconds = 0f;
            detoured = false;
            if (!Plan(map, px, py, goal, tx, ty, mine)
                && !(detoured = Detour(map, px, py, tx, ty, out var through, out var door) && Plan(map, px, py, through, door.X, door.Y, null)))
            {
                // In Wulfric's hall a way that isn't there is turned into being: off a hub and back onto it turns its
                // turntable a quarter (plan 23, Kalos's Gyms), as a player who has lost the thread of the itinerary would
                if (map.Puzzle is SnowbelleTurntables tables && TurnATable(map, tables, px, py)) return ActionFrame.None;
                // and so is one in Viola's web or Korrina's rink: onto a knot or a lever, or off it to come back on
                if (map.Puzzle is SantaluneWeb or ShalourRails && StepOnAToggle(map, px, py)) return ActionFrame.None;
                return Failed(it, $"no route on {map.Name} from {px},{py} toward {tx},{ty}") ? ActionFrame.None : ActionFrame.None;
            }
            at = 0;
            if (route!.Count == 0) return ActionFrame.None;
        }

        var way = route![at];
        if (at == route.Count - 1 && player.Facing == way && !detoured && onLastStep != null)
        {
            onLastStep();
            if (player.MovesFreely(map)) takenFrom = (px, py);
        }
        Walk(way, player.HasRunningShoes);
        return ActionFrame.None;
    }

    /// <summary>
    /// A step of a route (plan 30 · FM9): by the grid's steering where the place is walked a tile at a time, and in a free
    /// region by the stick, aimed from the body's centre at the centre of the next tile, so the bot walks as a player with
    /// a stick does and the grid's hand-offs (a ledge, a door) are pushed into as theirs are.
    /// </summary>
    private void Walk(Direction way, bool run)
    {
        var player = game.Player;
        if (!player.MovesFreely(game.Map))
        {
            engine.Steering = (way, run);
            return;
        }
        var (dx, dy) = FieldMovement.Delta(way);
        var aim = new System.Numerics.Vector2(FreeMovement.CentreOf(player.GridX + dx) - player.SubX, FreeMovement.CentreOf(player.GridY + dy) - player.SubY);
        engine.Steering = null;
        engine.Stick = (aim == System.Numerics.Vector2.Zero ? new System.Numerics.Vector2(dx, dy) : System.Numerics.Vector2.Normalize(aim), run);
    }

    /// <summary>
    /// A step that turns one of Wulfric's turntables: from a hub onto any arm it has now, or from an arm back onto its hub
    /// (which turns it). False where neither is to hand. A few turns bring every arm round, so a way the bot needs comes.
    /// </summary>
    private bool TurnATable(Map map, SnowbelleTurntables tables, int px, int py)
    {
        var player = game.Player;
        var walker = new Walker(player.Mode, player.HeightOn(map));
        bool onHub = SnowbelleTurntables.HubAt(px, py) >= 0;
        foreach (var way in new[] { Direction.Up, Direction.Right, Direction.Down, Direction.Left })
        {
            var (dx, dy) = FieldMovement.Delta(way);
            bool hubThere = SnowbelleTurntables.HubAt(px + dx, py + dy) >= 0;
            if (onHub == hubThere || !SnowbelleTurntables.Covers(px + dx, py + dy)) continue;
            if (!FieldMovement.Step(map, px, py, way, walker).Moves) continue;
            Forget();
            Walk(way, false);
            return true;
        }
        return false;
    }

    /// <summary>
    /// A step that shakes Viola's web or throws Korrina's points (plan 23, Kalos's Gyms): onto a knot or a lever beside the
    /// player, or off the one stood on (so that the next try steps back onto it). False where neither is to hand.
    /// </summary>
    private bool StepOnAToggle(Map map, int px, int py)
    {
        static bool Toggle(Map map, int x, int y) =>
            map.Puzzle is SantaluneWeb ? SantaluneWeb.IsKnot(x, y) : ShalourRails.IsLever(x, y);
        var player = game.Player;
        var walker = new Walker(player.Mode, player.HeightOn(map));
        bool onOne = Toggle(map, px, py);
        foreach (var way in new[] { Direction.Up, Direction.Right, Direction.Down, Direction.Left })
        {
            var (dx, dy) = FieldMovement.Delta(way);
            if (onOne == Toggle(map, px + dx, py + dy)) continue;
            var step = FieldMovement.Step(map, px, py, way, walker);
            if (!step.Moves || step.Kind != StepKind.Walk) continue;
            Forget();
            Walk(way, false);
            return true;
        }
        return false;
    }

    private bool Plan(Map map, int x, int y, Func<int, int, bool> goal, int tx, int ty, StepTrigger? mine)
    {
        var player = game.Player;
        var walker = new Walker(player.Mode, player.HeightOn(map), false, player.FastGear, player.Moves, false, player.Bike);
        var armed = map.Triggers.Where(t => t != mine && Armed(t) && t.X + t.Width > Math.Min(x, tx) - 200 && t.X < Math.Max(x, tx) + 200
            && t.Y + t.Depth > Math.Min(y, ty) - 200 && t.Y < Math.Max(y, ty) + 200).ToList();
        bool Avoid(int ax, int ay)
        {
            foreach (var t in armed) if (t.Covers(ax, ay)) return true;
            return false;
        }
        var steps = Policy.Route(map, x, y, walker, goal, tx, ty, Avoid) ?? Policy.Route(map, x, y, walker, goal, tx, ty);
        if (steps == null) return false;
        route = steps;
        routeMap = map.Name;
        routeTiles = new List<(int X, int Y)>(steps.Count) { (x, y) };
        float h = walker.Height;
        var mode = walker.Mode;
        int cx = x, cy = y;
        foreach (var step in steps.Take(steps.Count - 1))
        {
            var s = FieldMovement.Step(map, cx, cy, step, walker with { Height = h, Mode = mode });
            (cx, cy, h, mode) = (s.X, s.Y, s.Height, s.Mode);
            routeTiles.Add((cx, cy));
        }
        return true;
    }
}
