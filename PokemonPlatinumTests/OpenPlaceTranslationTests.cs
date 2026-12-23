using System;
using System.IO;
using System.Linq;
using Xunit;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumTests;

/// <summary>
/// The people of an open region's places in another language (plan 46 · CP24's follow-up): their names and lines are
/// found as an overlay's people's are, by their place's key and their name in it (<c>text/&lt;tag&gt;/world/&lt;key&gt;.json</c>),
/// and what the translation files list of them is exactly what the game makes of them. The language is the whole
/// process's, so the class runs with the others that change it and puts English back.
/// </summary>
[Collection("Shared clocks and dice")]
public sealed class OpenPlaceTranslationTests : IDisposable
{
    public void Dispose()
    {
        TranslationFiles.Forget();
        Text.Use(Text.English);
    }

    private static string RegionFolder(string region) => GameDataFiles.PathOf(Path.Combine("world3d", region));

    [Fact]
    public void AnOpenPlacesKeyIsNoOverlaysAndNoMapsSoTheirTranslationsNeverShareAFile()
    {
        // Overlays() throws on a clash with an overlay's key, so reading it is half the test
        var overlays = TextSources.Overlays();
        var maps = TextSources.Maps();
        foreach (string key in TextSources.OpenPlaces().Keys)
        {
            Assert.True(overlays.ContainsKey(key), $"{key} is not in the overlays' list of places");
            Assert.False(maps.ContainsKey(key), $"{key} is also a hand-made map's name");
        }
    }

    [Theory]
    [InlineData("carpathia")]
    [InlineData("crown_tundra")]
    [InlineData("galar")]
    [InlineData("isle_of_armor")]
    [InlineData("kitakami")]
    [InlineData("terarium")]
    [InlineData("paldea")]
    public void WhatTheTranslationFilesListOfAnOpenPlacesPeopleIsWhatTheGameMakesOfThem(string region)
    {
        var engine = new GameEngine(new GameSettings());
        var listed = TextSources.OpenPlaces();
        foreach (var map in OpenPlaceFiles.LoadRegion(RegionFolder(region), withLand: false))
            foreach (var person in map.People)
            {
                var npc = engine.NpcOf(map, person);
                Assert.Equal(person.Place, npc.LinesPlace);
                Assert.Equal(person.Key, npc.LinesKey);
                var texts = listed.TryGetValue(person.Place, out var place) ? place.People.GetValueOrDefault(person.Key) : null;
                string at = $"{person.Place}.{person.Key}";
                if (person.ShownName != null) Assert.Equal(person.ShownName, texts?.Name?.En.Single());
                if (npc.DialogLines.Count > 0) Assert.Equal(npc.DialogLines, texts?.Dialog?.En);
                else Assert.True(texts?.Dialog == null, at);
                if (npc.IsTrainer && npc.TrainerData != null)
                {
                    if (!string.IsNullOrEmpty(npc.TrainerData.DialogueBefore)) Assert.Equal(npc.TrainerData.DialogueBefore, texts?.Before?.En.Single());
                    if (!string.IsNullOrEmpty(npc.TrainerData.DialogueAfter)) Assert.Equal(npc.TrainerData.DialogueAfter, texts?.After?.En.Single());
                }
            }
    }

    [Fact]
    public void EveryCarpathianPlacesPeopleSpeakRomanian()
    {
        TranslationFiles.Forget();
        Text.Use("ro");
        var engine = new GameEngine(new GameSettings());
        int said = 0;
        foreach (var map in OpenPlaceFiles.LoadRegion(RegionFolder("carpathia"), withLand: false))
            foreach (var person in map.People)
            {
                var npc = engine.NpcOf(map, person);
                string at = $"{person.Place}.{person.Key}";
                if (person.ShownName != null && person.ShownName != "???" && !person.ShownName.Contains('{'))
                    Assert.True(Text.PersonName(npc.LinesPlace, npc.LinesKey, npc.Name) is { } name && (name != npc.Name || IsAName(name)), $"{at}: {npc.Name} is not translated");
                for (int k = 0; k < npc.DialogLines.Count; k++)
                {
                    string line = Text.PersonLine(npc.LinesPlace, npc.LinesKey, PersonField.Dialog, k, npc.DialogLines);
                    Assert.True(line != npc.DialogLines[k] || line == "...", $"{at}: \"{npc.DialogLines[k]}\" is not translated");
                    said++;
                }
                if (npc.IsTrainer && npc.TrainerData is { } trainer && !string.IsNullOrEmpty(trainer.DialogueBefore))
                    Assert.True(trainer.DialogueBefore != Text.PersonLine(npc.LinesPlace, npc.LinesKey, PersonField.Before, 0, new[] { trainer.DialogueBefore }), $"{at}: \"{trainer.DialogueBefore}\" before the battle is not translated");
            }
        Assert.True(said > 100, $"only {said} lines were looked at");
    }

    /// <summary>A person's own name is the same in Romanian (Bunica Veta, Teodor): every word of it a capital's.</summary>
    private static bool IsAName(string name) => name.Split(' ').All(w => w.Length > 0 && char.IsUpper(w[0]));
}
