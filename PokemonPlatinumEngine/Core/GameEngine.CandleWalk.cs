using System;
using System.Collections.Generic;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.UI;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// Ecaterina's candle walk in the field (plan 46 · CP25; the rules are <see cref="CandleWalk"/>'s): the halls' dark kept to
/// the flame, the dead floated to where the player's steps have brought them, a step told to the candle, and the little
/// candle in the corner.
/// </summary>
public partial class GameEngine
{
    // The dead on their way to the tile a step has brought them to
    private readonly Dictionary<NPC, NpcWalk> deadWalks = new();

    /// <summary>The halls as the flame has them, each frame of the field in them.</summary>
    private void KeepTheCandle(float dt)
    {
        var map = flow.Map;
        if (map.Name != CandleWalk.MapName)
        {
            candleMap = null;
            return;
        }
        var story = flow.Story;
        bool lit = story.Has(CandleWalk.CarriedFlag);

        // The dark is the halls' own and Flash doesn't lift it; the altar's candles do, spreading from the player
        float target = lit ? 24f : CandleWalk.ReachOf(story.Var(CandleWalk.FlameVar));
        map.FlashLifts = false;
        if (candleMap != map) map.DarkReach = target;
        else
        {
            float step = (lit ? 12f : 4f) * dt;
            map.DarkReach = map.DarkReach < target ? MathF.Min(target, map.DarkReach + step) : MathF.Max(target, map.DarkReach - step);
        }
        candleMap = map;
        map.IsDark = !lit || map.DarkReach < target;

        bool empty = CandleWalk.IsEmpty(story);
        int steps = story.Var(CandleWalk.StepsVar);
        foreach (var dead in CandleWalk.TheDead)
        {
            if (map.FindPerson(dead.Id) is not { } npc) continue;
            npc.Forced = !empty;
            if (deadWalks.TryGetValue(npc, out var walk))
            {
                walk.Update(dt);
                if (walk.IsDone) deadWalks.Remove(npc);
            }
            var (x, y) = dead.At(steps);
            int dx = x - npc.GridX, dy = y - npc.GridY;
            if (dx == 0 && dy == 0) continue;
            walk?.Finish();
            deadWalks.Remove(npc);
            if (Math.Abs(dx) + Math.Abs(dy) == 1 && !empty)
                deadWalks[npc] = new NpcWalk(npc, new[] { dx > 0 ? Direction.Right : dx < 0 ? Direction.Left : dy > 0 ? Direction.Down : Direction.Up }, DeadPace);
            else (npc.GridX, npc.GridY) = (x, y);
        }
    }

    /// <summary>Tiles a second the dead float: a little over a walk's, so they are where a step has them before the next.</summary>
    private const float DeadPace = 6f;

    // The halls the player is in, so that the light is at the flame's reach as they are come into and eases from there on
    private Map? candleMap;

    /// <summary>A step in the halls with the candle in hand; true when the flame went out and the halls' script has the field.</summary>
    private bool CandleStep()
    {
        if (flow.Map.Name != CandleWalk.MapName || flow.Story.Var(CandleWalk.FlameVar) <= 0 || flow.Story.Has(CandleWalk.CarriedFlag)) return false;
        switch (CandleWalk.Step(flow.Story, flow.Player.GridX, flow.Player.GridY, flow.Player.IsRunning))
        {
            case CandleWalk.Outcome.Relit:
                AudioManager.PlaySound("use_ember");
                break;
            case CandleWalk.Outcome.Breathed:
                AudioManager.PlaySound("substitute_out");
                break;
            case CandleWalk.Outcome.Out:
                AudioManager.PlaySound("substitute_out");
                return StartScript(CandleWalk.OutScript, file: CandleWalk.MapName);
        }
        return false;
    }

    /// <summary>The candle in the corner, while there is one in hand.</summary>
    private void DrawTheCandle()
    {
        int flame = flow.Story.Var(CandleWalk.FlameVar);
        if (flow.Map.Name != CandleWalk.MapName || flame <= 0) return;
        ModernUi.CandleInHand(VirtualHeight, flame / (float)CandleWalk.Full, (float)world.Life.Now);
    }
}
