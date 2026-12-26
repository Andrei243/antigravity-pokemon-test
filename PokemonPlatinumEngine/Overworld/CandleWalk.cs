using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumEngine.Overworld;

/// <summary>
/// Ecaterina Umbrescu's trial (plan 46 · CP25; docs/mechanics/rulings.md, "The candle walk"): a candle carried through
/// the castle's dark halls to the altar at their far end, past the dead who come to blow it out. Everything goes by the
/// player's own steps: a step burns the flame down, more at a run; the dead each float to and fro along a line of their
/// own, a tile to every step the player takes, and one that comes beside the candle takes a breath's worth of it, after
/// which the halls are empty for a few steps; and beside one of the iron candle-trees the flame is whole again and nothing
/// breathes on it. All it remembers is the story's variables, so a game saved in the halls is taken up as it stood.
/// No drawing, input or chance.
/// </summary>
public static class CandleWalk
{
    /// <summary>The halls' map, and its script the game starts when the flame is out.</summary>
    public const string MapName = "CetateaCorbului_Halls", OutScript = "BlownOut";

    /// <summary>What is left of the flame (0: no candle in hand), the steps taken with it, and the step the halls are empty until.</summary>
    public const string FlameVar = "VAR_CARPATHIA_CANDLE", StepsVar = "VAR_CARPATHIA_CANDLE_STEPS", EmptyVar = "VAR_CARPATHIA_CANDLE_EMPTY";

    /// <summary>Set as the candle is put on the altar; the halls are lit from then on.</summary>
    public const string CarriedFlag = "FLAG_CARPATHIA_CANDLE_CARRIED";

    /// <summary>A whole flame, and what a step at a walk, a step at a run and a breath take of it.</summary>
    public const int Full = 60, Walked = 1, Ran = 4, Breath = 20;

    /// <summary>How many steps the halls stay empty after a breath.</summary>
    public const int EmptySteps = 8;

    /// <summary>How far round the player the halls are seen, in tiles to where nothing is: by a whole flame, by the last of one.</summary>
    public const float BrightReach = 4.4f, DimReach = 1.6f;

    /// <summary>The map's tiles with an iron candle-tree on them.</summary>
    public static readonly (int X, int Y)[] Trees = { (2, 15), (14, 9) };

    /// <summary>One of the dead: the person of the map they are, and the two ends of the line they float along.</summary>
    public sealed record Dead(string Id, int FromX, int FromY, int ToX, int ToY)
    {
        /// <summary>Where they are once the player has taken some steps: to the far end and back, a tile a step.</summary>
        public (int X, int Y) At(int steps)
        {
            int length = Math.Abs(ToX - FromX) + Math.Abs(ToY - FromY);
            int along = steps % (2 * length);
            if (along > length) along = 2 * length - along;
            return (FromX + Math.Sign(ToX - FromX) * along, FromY + Math.Sign(ToY - FromY) * along);
        }
    }

    /// <summary>The dead of the three halls, from the door to the altar.</summary>
    public static readonly IReadOnlyList<Dead> TheDead = new Dead[]
    {
        new("dead_door", 13, 21, 3, 21),
        new("dead_wall", 5, 19, 5, 23),
        new("dead_hall", 3, 14, 13, 14),
        new("dead_arch", 10, 12, 10, 16),
        new("dead_chapel", 13, 7, 3, 7),
        new("dead_altar", 6, 4, 6, 9)
    };

    /// <summary>What a step came to.</summary>
    public enum Outcome { Burns, Relit, Breathed, Out }

    /// <summary>Whether the halls are empty for now, their dead gone from sight.</summary>
    public static bool IsEmpty(StoryState story) => story.Var(StepsVar) < story.Var(EmptyVar);

    /// <summary>Whether a tile is beside a candle-tree.</summary>
    public static bool ByATree(int x, int y) => Trees.Any(t => Math.Max(Math.Abs(t.X - x), Math.Abs(t.Y - y)) <= 1);

    /// <summary>The candle is taken up at the halls' door, whole.</summary>
    public static void Light(StoryState story)
    {
        story.SetVar(FlameVar, Full);
        story.SetVar(StepsVar, 0);
        story.SetVar(EmptyVar, 0);
    }

    /// <summary>The player has stepped onto a tile of the halls with the candle in hand.</summary>
    public static Outcome Step(StoryState story, int x, int y, bool ran)
    {
        bool wereEmpty = IsEmpty(story);
        int steps = story.Var(StepsVar) + 1, flame = story.Var(FlameVar);
        story.SetVar(StepsVar, steps);
        if (ByATree(x, y))
        {
            story.SetVar(FlameVar, Full);
            return flame < Full ? Outcome.Relit : Outcome.Burns;
        }
        flame -= ran ? Ran : Walked;
        // (on the step they come back by, the dead only show themselves)
        bool breath = !wereEmpty && TheDead.Any(d => Beside(d.At(steps), x, y));
        if (breath)
        {
            flame -= Breath;
            story.SetVar(EmptyVar, steps + EmptySteps);
        }
        story.SetVar(FlameVar, Math.Max(0, flame));
        return flame <= 0 ? Outcome.Out : breath ? Outcome.Breathed : Outcome.Burns;
    }

    private static bool Beside((int X, int Y) dead, int x, int y) => Math.Max(Math.Abs(dead.X - x), Math.Abs(dead.Y - y)) <= 1;

    /// <summary>How far the halls are seen by what is left of the flame.</summary>
    public static float ReachOf(int flame) => DimReach + (BrightReach - DimReach) * Math.Clamp(flame, 0, Full) / Full;
}
