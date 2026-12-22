using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI;
using PokemonPlatinumEngine.UI.Kit;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// Plan 46 · CP2b, the user's answer of 2026-12-14 (B4): the ten sound moves made Sound-type are shown so, a mark on a
/// retyped move's type and a note on the help's NOTES page that names them and says what the retyping takes away.
/// </summary>
[Collection("Shared clocks and dice")]
public class SoundRetypingShownTests
{
    [Fact]
    public void AMoveOfTheGamesMadeSoundIsRetypedUnderTheModernRulesAloneAndNoOtherIs()
    {
        Assert.All(SoundTypeTests.Retyped, n =>
        {
            Assert.True(MoveDatabase.Get(n).Under(Ruleset.Modern).Retyped, n);
            Assert.False(MoveDatabase.Get(n).Under(Ruleset.Platinum).Retyped, n);
        });
        // The games' own retyping to Fairy is no retyping of ours, and a move of our own was always Sound
        Assert.False(MoveDatabase.Get("Charm").Under(Ruleset.Modern).Retyped);
        Assert.False(MoveDatabase.Get("Resounding Finale").Under(Ruleset.Modern).Retyped);
        Assert.False(MoveDatabase.Get("Moon Howl").Under(Ruleset.Modern).Retyped);
        Assert.Equal(SoundTypeTests.Retyped.OrderBy(n => n), MoveDatabase.SoundRetyped.Select(m => m.Name).OrderBy(n => n));
    }

    [Fact]
    public void TheNotesSayWhatTheRetypingTakesAwayAndNameEachMoveInBothLanguages()
    {
        var own = Text.Current;
        try
        {
            foreach (string language in new[] { "en", "ro" })
            {
                Text.Use(language);
                var notes = HelpScreen.Notes;
                Assert.Equal(5, notes.Length);
                var (title, text) = notes[^1];
                Assert.NotEqual("help.note.sound.title", title);
                Assert.All(MoveDatabase.SoundRetyped, m => Assert.Contains(m.DisplayName, text));
                Assert.Contains(LocalNames.Ability("Pixilate"), text);
                Assert.Empty(TextMetrics.Undrawable(title + text, UiWeight.Bold));
            }
        }
        finally { Text.Use(own); }
    }

    // The interface lays out in a safe area 1920 wide on every shape of screen (rulings, "Other shapes of screen"): a
    // wider canvas only widens the panel, so 1920 is the narrowest the notes are laid in
    [Fact]
    public void EveryNoteFitsTheNotesPanelInBothLanguagesAndTheOneAloneTakesTheWholeRow()
    {
        var own = Text.Current;
        try
        {
            foreach (string language in new[] { "en", "ro" })
            {
                Text.Use(language);
                var places = HelpScreen.NotePlaces(HelpScreen.Notes, (s, w) => TextMetrics.Wrap(s, w, 30, UiWeight.Bold).Count, out bool fits);
                Assert.True(fits, language);
                Assert.Equal(5, places.Length);
                // Two to a row, the fifth alone and as wide as the two and the gutter between
                Assert.Equal(places[0].Y, places[1].Y);
                Assert.True(places[2].Y > places[0].Y && places[4].Y > places[2].Y);
                Assert.Equal(places[0].Width * 2 + HelpScreen.NoteGutter, places[4].Width, 3);
                Assert.True(places.Last().Y + places.Last().Height <= HelpScreen.NotesPanelOf(1920).Y + HelpScreen.NotesPanelOf(1920).Height - HelpScreen.NoteInsetY, language);
            }
        }
        finally { Text.Use(own); }
    }
}
