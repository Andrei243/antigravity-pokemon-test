using PokemonPlatinumEngine.Core;

namespace PokemonPlatinumTests;

/// <summary>
/// The options' file (found 2026-12-05): written as a save is, through a temporary file moved over it, so that a
/// crash in the middle of a write can't leave half a file (which reads as no options at all, and the next write made
/// that loss of every choice, binding and scene seen permanent); and a list a hand-edited file leaves as
/// <c>null</c> is read as an empty one.
/// </summary>
public class OptionsFileTests
{
    private static void InAFolder(Action<string> test)
    {
        string folder = Path.Combine(Path.GetTempPath(), "options-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(folder);
        try { test(Path.Combine(folder, GameSettings.FileName)); }
        finally
        {
            try { Directory.Delete(folder, recursive: true); } catch (IOException) { }
        }
    }

    [Fact]
    public void TheOptionsAreWrittenThroughATemporaryFileAndReadBackAsTheyWere()
    {
        InAFolder(path =>
        {
            var options = new GameSettings { TextSpeed = TextSpeed.Fast, MusicVolume = 40 };
            Assert.True(options.SeeScene("RowanLab.Pokedex"));
            options.Save(path);

            Assert.False(File.Exists(GameSettings.TempOf(path)), "the temporary file was left behind");
            // (no byte-order mark: the file is what File.WriteAllText always wrote)
            Assert.Equal((byte)'{', File.ReadAllBytes(path)[0]);
            var read = GameSettings.Load(path);
            Assert.Equal(TextSpeed.Fast, read.TextSpeed);
            Assert.Equal(40, read.MusicVolume);
            Assert.Equal(new[] { "RowanLab.Pokedex" }, read.ScenesSeen);
            Assert.False(read.FirstRun);

            // Written again over itself, and again with something left over from a write that was cut short
            read.MusicVolume = 70;
            File.WriteAllText(GameSettings.TempOf(path), "{ \"MusicVol");
            read.Save();
            Assert.False(File.Exists(GameSettings.TempOf(path)));
            Assert.Equal(70, GameSettings.Load(path).MusicVolume);
        });
    }

    [Fact]
    public void AHalfWrittenTemporaryFileIsNeverTakenForTheOptions()
    {
        InAFolder(path =>
        {
            new GameSettings { MusicVolume = 30 }.Save(path);
            // What a crash in the middle of the next write leaves: the options as they were, and half a file beside them
            File.WriteAllText(GameSettings.TempOf(path), "{ \"MusicVolume\": 9");
            Assert.Equal(30, GameSettings.Load(path).MusicVolume);
        });
    }

    [Fact]
    public void AListLeftAsNullInTheFileIsReadAsAnEmptyOne()
    {
        InAFolder(path =>
        {
            File.WriteAllText(path, "{ \"MusicVolume\": 55, \"ScenesSeen\": null, \"Bindings\": null, \"Packs\": null }");
            var read = GameSettings.Load(path);
            Assert.Equal(55, read.MusicVolume);
            Assert.Empty(read.ScenesSeen);
            Assert.Empty(read.Bindings);
            Assert.Empty(read.Packs);
            // What used to throw: a scene seen, the bindings laid over the preset, the options written again
            Assert.True(read.SeeScene("PlayerHouse2F.Rival"));
            Assert.NotNull(InputBindings.From(read));
            read.Save();
            Assert.Equal(new[] { "PlayerHouse2F.Rival" }, GameSettings.Load(path).ScenesSeen);

            // A recording keeps the options as text, read the same way
            Assert.Empty(GameSettings.FromJson("{ \"ScenesSeen\": null, \"Packs\": [null] }").Packs);
            File.WriteAllText(path, "{ \"ScenesSeen\": [\"b\", null, \"a\"] }");
            Assert.Equal(new[] { "b", "a" }, GameSettings.Load(path).ScenesSeen);
        });
    }
}
