using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI;
using Xunit;
using static PokemonPlatinumTests.Scenario;

namespace PokemonPlatinumTests;

// The Tales' looks, the waking and the songs' layers (plan 46 · CP12; style guide, "A tale told on the field, and a Tale
// Form waking"; docs/music-format.md, the tale layers).
public partial class TaleTests
{
    private static FxPlaces Places()
    {
        var places = new FxPlaces();
        places.Set(BattleSide.Player, 0, new Vector3(-6f, 0f, 9f), 1.4f);
        places.Set(BattleSide.Enemy, 0, new Vector3(2f, 0f, -1f), 1.1f);
        return places;
    }

    [Fact]
    public void EachTalesLookStaysUnderItsCapInTheBoxAndIsNothingWithNoTale()
    {
        var places = Places();
        var fx = new FxList();
        TaleFx.Emit(null, 1f, 3f, places, outdoors: true, fx);
        Assert.Equal(0, fx.Count);
        foreach (var tale in All)
        {
            int most = 0;
            for (float t = 0f; t < 40f; t += 0.37f)
            {
                fx.Clear();
                TaleFx.Emit(tale, 1f, t, places, outdoors: true, fx);
                most = Math.Max(most, fx.Count);
                // Every mote over the field stays in the box the overview takes in (the sky's pieces stand far north)
                foreach (var q in fx.Quads.Where(q => q.Center.Z > -20f))
                {
                    Assert.InRange(q.Center.X, TaleFx.BoxMin.X - 1f, TaleFx.BoxMax.X + 1f);
                    Assert.InRange(q.Center.Y, 0f, 6f);
                }
            }
            Assert.True(most > 0, $"{tale} draws nothing");
            Assert.True(most <= TaleFx.Cap, $"{tale} draws {most}, over {TaleFx.Cap}");
            // Indoors the sky's pieces are gone and nothing more is drawn
            fx.Clear();
            TaleFx.Emit(tale, 1f, 5f, places, outdoors: false, fx);
            Assert.DoesNotContain(fx.Quads, q => q.Center.Z < -20f);
            // At no strength, nothing
            fx.Clear();
            TaleFx.Emit(tale, 0f, 5f, places, outdoors: true, fx);
            Assert.Equal(0, fx.Count);
        }
    }

    [Fact]
    public void ATalesLookIsTheSameEveryTimeAtTheSameMoment()
    {
        var places = Places();
        foreach (var tale in All)
        {
            var a = new FxList();
            var b = new FxList();
            TaleFx.Emit(tale, 0.7f, 12.5f, places, true, a);
            TaleFx.Emit(tale, 0.7f, 12.5f, places, true, b);
            Assert.Equal(a.Quads.Select(q => (q.Center, q.Color.A)), b.Quads.Select(q => (q.Center, q.Color.A)));
        }
    }

    [Fact]
    public void AWakingStaysUnderTheMovesCapAndCastsTheBodyInTheTalesLight()
    {
        var places = Places();
        foreach (var tale in All)
        {
            var cue = new EffectCue { Kind = CueKind.Tale, Tale = tale, FromSide = BattleSide.Enemy, ToSide = BattleSide.Enemy, Seed = 77 };
            Assert.Equal(BattleAnimator.TaleWakeTime, cue.Length);
            for (float t = 0f; t < cue.Length; t += 0.05f)
            {
                cue.Age = t;
                var fx = new FxList();
                MoveFx.Play(cue, places, fx);
                Assert.True(fx.Count <= MoveFx.MaxQuads, $"{tale} at {t}: {fx.Count}");
            }
            cue.Age = 0.75f;
            Assert.True(MoveFx.BodyCast(cue).Amount > 0.8f);
            cue.Age = 1.4f;
            Assert.Equal(0f, MoveFx.BodyCast(cue).Amount);
        }
    }

    [Fact]
    public void ABoundPokemonWakesInsideItsTalesLightAndTakesItsShapeOnlyThen()
    {
        var mine = new Party();
        var solzmeu = Mon("Solzmeu", 60, "Ember");
        mine.Add(solzmeu);
        var bag = new Inventory();
        bag.AddItem(ItemDatabase.Get(TaleTable.BookItem)!, 1);
        var battle = new BattleEngine(new BattleSetup
        {
            PlayerParty = mine, Inventory = bag, Pokedex = new Pokedex(), WildPokemon = new List<Pokemon> { Mon("Snorlax", 70, "Splash") },
            Random = Steady(), Rules = Modern, PlayerName = "Lucas", Tales = new[] { "zmeu" }
        });
        Settle(battle);
        battle.SelectMainMenuOption(0);
        Assert.True(battle.ToggleTale());
        Assert.Equal("zmeu", battle.TaleArmed);
        battle.SelectMove(0);
        for (int i = 0; i < 400 && !battle.CurrentMessage.Contains("woke to the tale"); i++)
        {
            battle.ConfirmMessage();
            battle.Update(1f / 60f);
        }
        Assert.Contains("woke to the tale", battle.CurrentMessage);
        var cue = Assert.Single(battle.Anim.Cues, c => c.Kind == CueKind.Tale);
        Assert.Equal("zmeu", cue.Tale);
        // The shape is the old one until the light has whitened it, the new one afterwards
        Assert.NotEqual("Solzmeu-Tale", battle.PlayerPokemon!.Form);
        for (int i = 0; i < 60; i++) battle.Update(1f / 60f);
        Assert.Equal("Solzmeu-Tale", battle.PlayerPokemon!.Form);
    }

    [Fact]
    public void ATaleFormIsAskedForAheadWhereTheRulesHaveTheTales()
    {
        var solzmeu = Mon("Solzmeu", 60, "Ember");
        Assert.Contains("Solzmeu-Tale", GameEngine.TaleFormsOf(solzmeu, Modern));
        Assert.Empty(GameEngine.TaleFormsOf(solzmeu, Ruleset.Platinum));
        Assert.Empty(GameEngine.TaleFormsOf(Mon("Bidoof", 10, "Tackle"), Modern));
        // Every bound species has its form asked for
        foreach (var tale in TaleTable.Default.All)
            foreach (var bound in tale.Forms)
                Assert.Contains(bound.Form, GameEngine.TaleFormsOf(new Pokemon(PokemonDatabase.Get(bound.Species)!, 50), Modern));
    }

    [Fact]
    public void TheBookSaysWhoWakesToEachTaleAndItsArrowsTurnThePages()
    {
        var screen = new BookOfTalesScreen();
        var wakers = new Dictionary<string, IReadOnlyList<string?>> { ["zmeu"] = new string?[] { "Solzmeu", null } };
        screen.Open(new[] { "zmeu", "varcolac" }, wakers);
        Assert.Equal(new string?[] { "Solzmeu", null }, screen.WakersNow);
        var (before, next) = ModernUi.BookArrows(GameEngine.VirtualWidth, GameEngine.VirtualHeight);
        var centre = (Raylib_cs.Rectangle r) => new Vector2(r.X + r.Width / 2f, r.Y + r.Height / 2f);
        // On the first page only the arrow to the next is there
        Assert.Null(screen.HitTest(centre(before)));
        Assert.Equal(1, screen.HitTest(centre(next)));
        Assert.True(screen.Press(1));
        Assert.Equal(1, screen.Page);
        Assert.Empty(screen.WakersNow);
        Assert.Equal(0, screen.HitTest(centre(before)));
        Assert.Null(screen.HitTest(centre(next)));
    }

    [Fact]
    public void EveryBattleThemeHasEachTalesLayerAndPlaysAsItDidWithNoTale()
    {
        int themes = 0;
        foreach (var id in MusicLibrary.Ids.Where(i => MusicLibrary.Get(i) is { } s && s.Tracks.Exists(t => t.When == TrackWhen.Giant)))
        {
            var song = MusicLibrary.Get(id)!;
            themes++;
            foreach (var tale in TaleTable.Default.All)
                Assert.True(song.Tracks.Exists(t => t.When == TrackWhen.Tale && t.TaleLayer == tale.SongLayer), $"{id} has no layer {tale.SongLayer}");
        }
        Assert.True(themes >= 149, $"{themes} battle themes");

        // Out of a tale a theme plays exactly as it did before its layer was written, sample for sample
        foreach (var id in new[] { "common/battle_wild", "common/battle_champion", "kalos/battle_trainer" })
        {
            string text = System.IO.File.ReadAllText(System.IO.Path.Combine(GameDataFiles.Directory, "music", id + ".mml"));
            int at = text.IndexOf("# The tales' layer (plan 46", StringComparison.Ordinal);
            Assert.True(at > 0, id);
            var before = Mml.Parse(id, text[..at]);
            var now = MusicLibrary.Get(id)!;
            float[] Render(Song s, string? tale)
            {
                var player = new SongPlayer { Tale = tale };
                player.Start(s, atNight: false);
                var buffer = new float[Synthesizer.DsRate * 2 * 4];
                for (int done = 0; done < buffer.Length; done += 2048) player.Render(buffer.AsSpan(done, Math.Min(2048, buffer.Length - done)), 1f);
                return buffer;
            }
            Assert.Equal(Render(before, null), Render(now, null));
            // and under a tale its layer is heard
            Assert.NotEqual(Render(now, null), Render(now, "tale_zmeu"));
        }
    }
}
