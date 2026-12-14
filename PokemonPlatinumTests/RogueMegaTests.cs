using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Story;
using Xunit;
using static PokemonPlatinumTests.CoreScenario;
using static PokemonPlatinumTests.Scenario;

namespace PokemonPlatinumTests;

/// <summary>
/// Plan 23 · Z22: a Rogue Mega Evolution of the Lumiose era (<c>docs/mechanics/rulings.md</c>, "Rogue Mega
/// Evolutions"). The wild Pokémon, holding its own stone, Mega Evolves as the battle opens with no Key Stone asked,
/// takes a Titan's aura, is fought alone, and can be neither caught nor run from; the battle replays from its record
/// and its file; under Platinum's rules nothing of it happens; the script's word gives the stone; and the stone is the
/// script's to give, once.
/// </summary>
public class RogueMegaTests
{
    private static Pokemon RogueAbsol(int level = 30)
    {
        var absol = Mon("Absol", level, "Bite");
        absol.HeldItem = ItemDatabase.Get("Absolite");
        return absol;
    }

    private static BattleCore Rogue(Pokemon mine, Pokemon rogue, Ruleset? rules = null, BattleRandom? rolls = null)
    {
        var party = new Party();
        party.Add(mine);
        var core = new BattleCore(new CoreSetup
        {
            PlayerParty = party, WildPokemon = new List<Pokemon> { rogue }, Format = BattleFormat.Single, Random = rolls ?? Calm(),
            Rules = rules ?? Ruleset.Modern, PlayerController = null, EnemyController = null, PlayerName = "Lucas", Kind = BattleKind.Rogue,
            Conditions = new BattleConditions { TotemAura = new TotemAura(TotemAura.StatsOf("all").ToList(), 1, Titan: true) }
        });
        core.Start();
        return core;
    }

    [Fact]
    public void ARogueEntersMegaEvolvedUnderItsAura()
    {
        var core = Rogue(Mon("Lucario", 50, "Aura Sphere"), RogueAbsol());
        var rogue = core.EnemySlots[0];
        Assert.Equal("Absol-Mega", rogue.Pokemon!.Form);
        // Its Mega Evolution is told before its aura, which raises the stats as a Titan's does
        var log = core.Log.ToList();
        var mega = log.OfType<Said>().Single(s => s.Shows.OfType<MegaEvolved>().Any());
        var aura = log.OfType<Said>().Single(s => s.Shows.OfType<TotemAuraRaised>().Any());
        Assert.True(log.IndexOf(mega) < log.IndexOf(aura));
        Assert.Equal(Text.Of("battle.rogueAura", ("pokemon", rogue.Name)), aura.Text);
        Assert.Equal(1, rogue.Pokemon.StatStages.GetValueOrDefault(StatType.Attack));
        Assert.Equal(1, rogue.Pokemon.StatStages.GetValueOrDefault(StatType.Speed));
        // Fought alone: nobody is ever called
        Assert.Equal(BattleFormat.Single, core.Format);
    }

    [Fact]
    public void ARogueCanBeNeitherCaughtNorRunFrom()
    {
        var core = Rogue(Mon("Lucario", 50, "Aura Sphere"), RogueAbsol());
        Assert.Equal(BattleCore.RogueRefusal, core.WhyNot(BattleChoice.UseItem(Mine, "Poké Ball")));
        Assert.Equal(BattleCore.RogueRefusal, core.WhyNot(BattleChoice.UseItem(Mine, "Master Ball")));
        Assert.True(core.CannotFlee);
        Assert.Equal(Text.Of("battle.rogueNoRunning"), core.WhyNot(BattleChoice.Run(Mine)));

        // Beaten, it is the player's win, told as a rogue's, and its stone goes back with its form
        core.EnemySlots[0].Pokemon!.CurrentHP = 1;
        var asked = Assert.IsType<ActionRequest>(core.Request).Places;
        core.Submit(asked.Select(p => BattleChoice.Fight(p, 0)).ToList());
        Assert.Equal(BattleResult.PlayerVictory, core.Result);
        Assert.Contains(Lines(core.Log), s => s == Text.Of("battle.defeatedTheRogue", ("player", "Lucas"), ("pokemon", core.WildPokemon[0].DisplayName)));
        Assert.DoesNotContain(core.Log, e => e is AllyJoined);
    }

    [Fact]
    public void UnderPlatinumsRulesARogueStaysAsItIs()
    {
        // The baseline has no Mega Evolution: the stone is only held, as a Primal Reversion's orb would be
        var core = Rogue(Mon("Lucario", 50, "Aura Sphere"), RogueAbsol(), Ruleset.Platinum);
        Assert.True(string.IsNullOrEmpty(core.EnemySlots[0].Pokemon!.Form));
        Assert.DoesNotContain(core.Log.OfType<Said>(), s => s.Shows.OfType<MegaEvolved>().Any());
        Assert.DoesNotContain(core.Log, e => e is MegaEvolved);
    }

    [Fact]
    public void ARogueBattleReplaysFromItsRecordAndItsFile()
    {
        var mine = new Party();
        mine.Add(Mon("Lucario", 40, "Aura Sphere", "Quick Attack"));
        var battle = new BattleEngine(new BattleSetup
        {
            PlayerParty = mine, Inventory = new Inventory(), Pokedex = new Pokedex(), WildPokemon = { RogueAbsol(38) },
            Random = new BattleRandom(20261206), Rules = Ruleset.Modern, PlayerName = "Lucas", Kind = BattleKind.Rogue, CannotFlee = true,
            Conditions = new BattleConditions { TotemAura = new TotemAura(TotemAura.StatsOf("all").ToList(), 1, Titan: true) }
        });
        Settle(battle);
        for (int turn = 0; turn < 60 && !battle.IsBattleOver; turn++)
        {
            battle.SelectMove(turn % 2);
            Settle(battle);
        }
        Assert.True(battle.IsBattleOver);
        Assert.True(battle.Core.IsRogue);

        var file = battle.RecordFile(new DateTime(2026, 12, 6))!;
        Assert.NotNull(file);
        Assert.Equal(BattleKind.Rogue, file.Kind);
        var reading = BattleRecordFile.Read(file.Serialize());
        Assert.Equal(ReplayRefusal.None, reading.Refused);
        var again = reading.File!.Replay();
        Assert.Equal(battle.Result, again.Result);
        Assert.Equal(Golden.BattleText.Written(battle.Core), Golden.BattleText.Written(again));
        Assert.True(again.IsRogue);
        Assert.Contains(again.Log.OfType<Said>(), s => s.Shows.OfType<MegaEvolved>().Any());
    }

    [Fact]
    public void TheScriptsWordMakesARogueWithItsOwnStone()
    {
        var parsed = ScriptParser.Parse("test", "script T\n  wildbattle \"Absol\" 30 rogue\n  end\n").Single().Code.Single(x => x.Op == Op.WildBattle);
        Assert.True(parsed.Rogue);
        Assert.True(parsed.Option);
        Assert.True(parsed.Totem!.Titan);
        Assert.Equal(TotemAura.StatsOf("all").Count(), parsed.Totem.Stats.Count);
        var named = ScriptParser.Parse("test", "script T\n  wildbattle \"Absol\" 30 rogue attack 2\n  end\n").Single().Code.Single(x => x.Op == Op.WildBattle);
        Assert.Equal(new[] { StatType.Attack }, named.Totem!.Stats.ToArray());
        Assert.Equal(2, named.Totem.Stages);
        Assert.ThrowsAny<Exception>(() => ScriptParser.Parse("test", "script T\n  wildbattle \"Absol\" 30 rogue totem defense\n  end\n"));
        Assert.ThrowsAny<Exception>(() => ScriptParser.Parse("test", "script T\n  wildbattle \"Absol\" 30 rogue canlose\n  end\n"));

        Assert.Equal("Absolite", BattleCore.RogueStoneOf(PokemonDatabase.Get("Absol")!)!.Name);
        Assert.Null(BattleCore.RogueStoneOf(PokemonDatabase.Get("Bidoof")!));

        // Played headless: fought as a rogue with its stone in hand
        var host = new HeadlessScriptHost();
        host.Party.Add(Mon("Lucario", 50, "Aura Sphere"));
        var library = ScriptLibrary.FromSources(("test", "script T\n  wildbattle \"Absol\" 30 rogue\n  end\n"));
        var runner = new ScriptRunner(library, host);
        runner.Start(library.Find("T", "test")!, null);
        runner.RunToEnd();
        Assert.Contains(host.Log, l => l.StartsWith("roguebattle Absol 30 holding Absolite"));
    }

    /// <summary>
    /// The user's answer B19 of 2026-12-14 (style guide, "A rogue's aura"): a rogue's aura is more than its wisps. Two
    /// crimson flames burn behind it, alpha-blended and depth-tested, set back from its middle so its own body hides
    /// theirs, their tips past its head and reaching wider than it; the pool under its feet is matter; it stays under the
    /// totem's cap; and a totem's aura has no flames and is drawn as it was.
    /// </summary>
    [Theory]
    [InlineData(1.2f, 0.35f)]
    [InlineData(0.9f, 0.7f)]
    public void ARoguesAuraBurnsRoundItsOutlineUnderTheTotemsCap(float h, float w)
    {
        var feet = new System.Numerics.Vector3(2f, 0.4f, -6f);
        for (float time = 0f; time < 4.4f; time += 0.07f)
        {
            var fx = new PokemonPlatinumEngine.Graphics.FxList();
            PokemonPlatinumEngine.Graphics.MoveFx.TotemAura(feet, h, w, time, 5, 1f, fx, rogue: true);
            Assert.InRange(fx.Quads.Count, 4, PokemonPlatinumEngine.Graphics.MoveFx.TotemCap);
            var flames = fx.Quads.Where(q => q.Shape == PokemonPlatinumEngine.Graphics.FxShape.Flame).ToList();
            Assert.Equal(2, flames.Count);
            foreach (var f in flames)
            {
                Assert.True(f.Depth);
                Assert.Equal(PokemonPlatinumEngine.Graphics.FxBlend.Alpha, f.Blend);
                // Behind the body's middle, its tip past the head, its side past the body's flank
                Assert.True(f.Center.Z < feet.Z - w * 0.9f);
                Assert.True(f.Center.Y + f.Size * 0.85f > feet.Y + h);
                Assert.True(MathF.Abs(f.Center.X - feet.X) + f.Size * 0.5f > w);
                Assert.True(f.Color.A > 200);
            }
            Assert.Contains(flames, f => f.Center.X < feet.X);
            Assert.Contains(flames, f => f.Center.X > feet.X);
            var pool = fx.Quads.Single(q => q.Normal != System.Numerics.Vector3.Zero);
            Assert.Equal(PokemonPlatinumEngine.Graphics.FxBlend.Alpha, pool.Blend);

            var totem = new PokemonPlatinumEngine.Graphics.FxList();
            PokemonPlatinumEngine.Graphics.MoveFx.TotemAura(feet, h, w, time, 5, 1f, totem);
            Assert.InRange(totem.Quads.Count, 1, PokemonPlatinumEngine.Graphics.MoveFx.TotemCap);
            Assert.DoesNotContain(totem.Quads, q => q.Shape == PokemonPlatinumEngine.Graphics.FxShape.Flame);
            Assert.Equal(PokemonPlatinumEngine.Graphics.FxBlend.Add, totem.Quads.Single(q => q.Normal != System.Numerics.Vector3.Zero).Blend);
        }
    }
}
