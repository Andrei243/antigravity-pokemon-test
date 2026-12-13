using System.Linq;
using PokemonPlatinumEngine.Graphics;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// The models built from the Blender sculpts (plan 48 · BL1): where they are looked for and by whom, and what the
/// reader of model files takes from a file's names (its eyes in the game's five states, its surfaces).
/// </summary>
[Collection("Model files")]
public class BuiltModelTests
{
    [Fact]
    public void NothingLooksForBuiltModelsUnlessItAsks()
    {
        // Only the game's own entry point calls LookForBuiltModels: a test's or a tool's models are the sculpts,
        // whatever the machine has built
        foreach (string folder in ModelOverrides.BuiltFolders)
            Assert.DoesNotContain(folder, ModelOverrides.Folders);
    }

    [Fact]
    public void OnlyTheGamesEntryPointAsksForBuiltModels()
    {
        string engine = System.IO.Path.Combine(Repository.Root, "PokemonPlatinumEngine");
        var callers = System.IO.Directory.EnumerateFiles(engine, "*.cs", System.IO.SearchOption.AllDirectories)
            .Where(f => !f.Contains(System.IO.Path.DirectorySeparatorChar + "obj" + System.IO.Path.DirectorySeparatorChar)
                        && !f.Contains(System.IO.Path.DirectorySeparatorChar + "bin" + System.IO.Path.DirectorySeparatorChar))
            .Where(f => System.IO.File.ReadAllText(f).Contains("LookForBuiltModels()"))
            .Select(System.IO.Path.GetFileName).OrderBy(n => n).ToArray();
        Assert.Equal(new[] { "ImportedModels.cs", "Program.cs" }, callers);
    }

    [Fact]
    public void AFormShownAsAnotherIsWhatItsSculptorBuilds()
    {
        // ShownAs says whose file a form with no sculpt of its own is read from: it must be exactly whose sculpt the
        // game would build for it without a file (the last two arms of PokemonModels.Create), for every form of the data
        int shown = 0;
        foreach (var species in PokemonPlatinumEngine.Data.PokemonDatabase.Everyone())
            foreach (var form in species.Forms ?? new())
            {
                if (PokemonModels.ShownAs(form.Name) is not { } other) continue;
                shown++;
                Assert.False(PokemonModels.HasModel(form.Name), $"{form.Name} has a sculpt of its own");
                Assert.Equal(PokemonModels.SculptedAs(other), PokemonModels.SculptedAs(form.Name));
            }
        // The patterns of Scatterbug and Spewpa alone are thirty-eight
        Assert.True(shown >= 40, $"only {shown} forms are shown as another");
        // What has a sculpt of its own, and what is generated from its data, is shown as itself
        Assert.Null(PokemonModels.ShownAs("Giratina-Origin"));
        Assert.Null(PokemonModels.ShownAs("Turtwig"));
        Assert.Equal("Scatterbug", PokemonModels.ShownAs("Scatterbug-Polar"));
        Assert.Equal("Flapple-Gmax", PokemonModels.ShownAs("Appletun-Gmax"));
    }

    [Fact]
    public void AFormWithNoSculptOfItsOwnIsReadFromTheFileOfWhatItIsShownAs()
    {
        // A Scatterbug of any pattern is drawn from Scatterbug's file, and a file of its own comes first
        string folder = System.IO.Directory.CreateTempSubdirectory("pokemon-built-").FullName;
        var saved = ModelOverrides.Folders.ToList();
        try
        {
            string scatterbug = System.IO.Path.Combine(folder, "Scatterbug.glb"), apple = System.IO.Path.Combine(folder, "Flapple-Gmax.glb");
            System.IO.File.WriteAllBytes(scatterbug, new byte[] { 1 });
            System.IO.File.WriteAllBytes(apple, new byte[] { 1 });
            ModelOverrides.Folders.Clear();
            ModelOverrides.Folders.Add(folder);
            ModelOverrides.Refresh();
            Assert.Equal("Scatterbug.glb", System.IO.Path.GetFileName(PokemonModels.FileFor("Scatterbug-Polar")));
            Assert.Equal("Flapple-Gmax.glb", System.IO.Path.GetFileName(PokemonModels.FileFor("Appletun-Gmax")));
            // A form with a sculpt of its own is never read from its species' file
            Assert.Null(PokemonModels.FileFor("Giratina-Origin"));
            Assert.Null(PokemonModels.FileFor("Vivillon-Polar"));

            string own = System.IO.Path.Combine(folder, "Scatterbug-Polar.glb");
            System.IO.File.WriteAllBytes(own, new byte[] { 1 });
            ModelOverrides.Refresh();
            Assert.Equal("Scatterbug-Polar.glb", System.IO.Path.GetFileName(PokemonModels.FileFor("Scatterbug-Polar")));
        }
        finally
        {
            ModelOverrides.Folders.Clear();
            ModelOverrides.Folders.AddRange(saved);
            ModelOverrides.Refresh();
            System.IO.Directory.Delete(folder, recursive: true);
        }
    }

    [Fact]
    public void AFemaleIsReadFromAFileOfHerOwnAndFromHerSpeciesUntilThereIsOne()
    {
        string folder = System.IO.Directory.CreateTempSubdirectory("pokemon-built-").FullName;
        var saved = ModelOverrides.Folders.ToList();
        try
        {
            System.IO.File.WriteAllBytes(System.IO.Path.Combine(folder, "Rhyhorn.glb"), new byte[] { 1 });
            ModelOverrides.Folders.Clear();
            ModelOverrides.Folders.Add(folder);
            ModelOverrides.Refresh();
            // With no file of her own a female shows her species' file, shiny or not
            Assert.Equal("Rhyhorn.glb", System.IO.Path.GetFileName(PokemonModels.FileFor("Rhyhorn+f")));
            string maleBefore = PokemonModels.Signature("Rhyhorn");

            System.IO.File.WriteAllBytes(System.IO.Path.Combine(folder, "Rhyhorn+f.glb"), new byte[] { 1, 2 });
            ModelOverrides.Refresh();
            Assert.Equal("Rhyhorn+f.glb", System.IO.Path.GetFileName(PokemonModels.FileFor("Rhyhorn+f")));
            // The male's file is never hers, and a shiny female is built from her own (Build asks for the look unshined)
            Assert.Equal("Rhyhorn.glb", System.IO.Path.GetFileName(PokemonModels.FileFor("Rhyhorn")));
            Assert.Equal("Rhyhorn+f.glb", System.IO.Path.GetFileName(PokemonModels.FileFor(PokemonPlatinumEngine.Models.PokemonLook.Unshined("Rhyhorn+f+s"))));
            // No other species' name comes to her file's key, nor hers to another's
            Assert.Null(ModelOverrides.Find("Rhydon+f"));
        }
        finally
        {
            ModelOverrides.Folders.Clear();
            ModelOverrides.Folders.AddRange(saved);
            ModelOverrides.Refresh();
            System.IO.Directory.Delete(folder, recursive: true);
        }
    }

    [Fact]
    public void EveryFemaleTheGameSculptsMayHaveASculptOfHerOwn()
    {
        var names = BlenderAnim.Sculpt.Names().ToList();
        var females = BlenderAnim.Sculpt.Females().ToList();
        Assert.Equal(PokemonModels.Females.Count, females.Count);
        foreach (string female in females)
        {
            Assert.Contains(female, names);
            Assert.True(PokemonPlatinumEngine.Models.PokemonLook.IsFemale(female));
            Assert.EndsWith("+f.glb", BlenderAnim.Sculpt.FileOf(female) + ".glb");
            // Her built file answers to her look and to nothing else's
            Assert.Equal(ModelOverrides.Key(female), ModelOverrides.Key(BlenderAnim.Sculpt.FileOf(female)));
        }
        // A file is found by its name's letters and digits: no female's file may answer to another name of the tool's
        var byFileKey = names.GroupBy(n => ModelOverrides.Key(BlenderAnim.Sculpt.FileOf(n))).Where(g => g.Count() > 1 && g.Any(females.Contains))
            .Select(g => string.Join(" = ", g)).ToList();
        Assert.True(byFileKey.Count == 0, "names that share a built file: " + string.Join("; ", byFileKey));
    }

    [Theory]
    [InlineData("eyes.Open", "Open")]
    [InlineData("eyes.Shut", "Shut")]
    [InlineData("eyes.Squeeze", "Squeeze")]
    [InlineData("eyes.Fierce", "Fierce")]
    [InlineData("eyes.Smile", "Smile")]
    [InlineData("EYES.shut", "Shut")]
    [InlineData("eyes.Shut.001", "Shut")]
    public void AnEyePieceIsToldByItsNodesName(string node, string state) => Assert.Equal(System.Enum.Parse<EyeState>(state), ImportedModels.EyesOf(node));

    [Theory]
    [InlineData("Turtwig")]
    [InlineData("eyes")]
    [InlineData("eyes.Wink")]
    [InlineData("eyeshadow.Open")]
    public void AnyOtherNodeIsAlwaysDrawn(string node) => Assert.Null(ImportedModels.EyesOf(node));

    [Fact]
    public void EveryEyeStateOfTheGameHasItsName()
    {
        foreach (var state in System.Enum.GetValues<EyeState>())
            Assert.Equal(state, ImportedModels.EyesOf("eyes." + state));
    }

    [Theory]
    [InlineData("fur", "Fur")]
    [InlineData("Scales", "Scales")]
    [InlineData("shell.002", "Shell")]
    [InlineData("leaf", "Leaf")]
    [InlineData("glow", "Glow")]
    public void AMaterialsNameGivesItsSurface(string material, string surface) => Assert.Equal(System.Enum.Parse<SurfaceMaterial>(surface), ImportedModels.SurfaceNamed(material));

    [Theory]
    [InlineData("body")]
    [InlineData("glow0")]
    [InlineData("default")]
    [InlineData("")]
    [InlineData(null)]
    public void AnyOtherMaterialIsJudgedByItsValues(string? material) => Assert.Null(ImportedModels.SurfaceNamed(material));
}

/// <summary>The sculpt command's export (tools/BlenderAnim, plan 48 · BL1).</summary>
[Collection("Model files")]
public class SculptExportTests
{
    [Fact]
    public void ASpeciesAlreadyBuiltIsStillExportedAsItsSculpt()
    {
        // A built Turtwig stands in for the sculpt everywhere a model is asked for; the export a new build stands on
        // must be the sculpt all the same, with its nine bones and eleven clips, never the file read back
        string folder = System.IO.Directory.CreateTempSubdirectory("pokemon-built-").FullName;
        var saved = ModelOverrides.Folders.ToList();
        try
        {
            GltfWriter.Save(PokemonModels.Build("Piplup"), System.IO.Path.Combine(folder, "Turtwig.glb"));
            ModelOverrides.Folders.Clear();
            ModelOverrides.Folders.Add(folder);
            ModelOverrides.Refresh();
            Assert.NotNull(ModelOverrides.Find("Turtwig"));

            string export = System.IO.Path.Combine(folder, "export.glb");
            BlenderAnim.Sculpt.Export("Turtwig", export);
            var asset = GltfReader.Read(export);
            Assert.Contains(asset.Nodes, n => n.Name == "leaves");
            Assert.DoesNotContain(asset.Nodes, n => n.Name == "wingL");
            Assert.Equal(11, asset.Animations.Count);
            Assert.True(Overrides.Enabled);
        }
        finally
        {
            ModelOverrides.Folders.Clear();
            ModelOverrides.Folders.AddRange(saved);
            ModelOverrides.Refresh();
            System.IO.Directory.Delete(folder, recursive: true);
        }
    }

    [Fact]
    public void ASculptsScriptIsNamedAfterItsSpecies()
    {
        Assert.EndsWith("turtwig.py", BlenderAnim.Sculpt.ScriptOf("Turtwig"));
        Assert.EndsWith("mrmime.py", BlenderAnim.Sculpt.ScriptOf("Mr. Mime"));
        Assert.EndsWith("charizardmegax.py", BlenderAnim.Sculpt.ScriptOf("Charizard-Mega-X"));
        // The two Nidoran differ only by a sign, which is no letter: each has a script of its own
        Assert.EndsWith("nidoranf.py", BlenderAnim.Sculpt.ScriptOf("Nidoran♀"));
        Assert.EndsWith("nidoranm.py", BlenderAnim.Sculpt.ScriptOf("Nidoran♂"));
    }

    [Fact]
    public void ABuiltFilesNameHoldsNothingAFilesNameMayNot()
    {
        // Type: Null's colon would make a file called "Type" on Windows, the model hidden in a stream of it
        Assert.Equal("Type Null", BlenderAnim.Sculpt.FileOf("Type: Null"));
        Assert.Equal("Mr. Mime", BlenderAnim.Sculpt.FileOf("Mr. Mime"));
        Assert.Equal("Flabébé", BlenderAnim.Sculpt.FileOf("Flabébé"));
        // The game finds a model file by the letters and digits of its name, so the file still answers to its species
        Assert.Equal(ModelOverrides.Key("Type: Null"), ModelOverrides.Key(BlenderAnim.Sculpt.FileOf("Type: Null")));
        // No species or form is spelt with anything else a file's name may not hold but that colon
        foreach (string species in BlenderAnim.Sculpt.Names())
            Assert.DoesNotContain(BlenderAnim.Sculpt.FileOf(species), c => "<>:\"/\\|?*".Contains(c));
    }

    [Fact]
    public void ASpeciesTheGameDrawsByRuleMayBeSculptedToo()
    {
        // The tool once took only the names the game sculpts by hand, and refused Carpathia's species with no sculptor
        var names = BlenderAnim.Sculpt.Names().ToList();
        Assert.Equal(names.Count, names.Distinct().Count());
        foreach (string handBuilt in PokemonModels.Species.Concat(PokemonModels.Forms)) Assert.Contains(handBuilt, names);
        foreach (var species in PokemonPlatinumEngine.Data.PokemonDatabase.Everyone())
        {
            Assert.Contains(species.Name, names);
            foreach (var form in species.Forms ?? new()) Assert.Contains(form.Name, names);
        }
        // The hand-built come first and in their own order, so `sculpt all` builds what it always built first
        Assert.Equal(PokemonModels.Species.Concat(PokemonModels.Forms).Distinct(), names.Take(PokemonModels.Species.Concat(PokemonModels.Forms).Distinct().Count()));
        // A script is found by its name's letters and digits: no two names may come to one script
        var byKey = names.GroupBy(BlenderAnim.Sculpt.KeyOf).Where(g => g.Count() > 1).Select(g => string.Join(" = ", g)).ToList();
        Assert.True(byKey.Count == 0, "names that share a script: " + string.Join("; ", byKey));
    }
}
