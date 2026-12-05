using System;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Graphics;
using Raylib_cs;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// The mesh cache in a folder of its own, as a player's game has it (found 2026-12-05; nothing of it shows where
/// POKEMON_CACHE is set, since nothing is deleted there). A write lets go of the older files of its model's name, but
/// two files of one name can both be in use: a female look is sculpted under her species' name, with other shapes and
/// so another key, and a model of more than 60,000 vertices is meshed at two cell sizes. Each write used to delete
/// the other's file, so every build of either meshed again. And a key must be the same whatever the computer's
/// regional format, or the meshes a release ships are never found where the decimal mark is a comma.
/// </summary>
[Collection("Model files")]
public class MeshCacheTests
{
    private static SdfModel Look(float size)
    {
        var model = new SdfModel("pokemon Meshcachetest") { WeightBlend = 0.03f, ColorSharpness = 0.88f };
        model.Sphere(new Vector3(0.25f, 0.5f, -0.125f), size, new Color(176, 122, 68, 255), 0);
        return model;
    }

    [Fact]
    public void TwoFilesOfOneNameInUseBothStayAndAnOlderVersionGoes()
    {
        string folder = Path.Combine(Path.GetTempPath(), "mesh-cache-test-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(folder);
        string was = SdfCache.Folder;
        bool pruned = SdfCache.Prunes;
        SdfCache.Folder = folder;
        SdfCache.Prunes = true;
        try
        {
            // What an earlier version of the model left: no build of this run asks for it
            string older = Path.Combine(folder, "pokemon_meshcachetest-0123456789abcdef.mesh");
            File.WriteAllBytes(older, new byte[] { 1 });

            int before = SdfCache.MeshedCount;
            SdfCache.Get(Look(0.4f), 0.05f);     // the male
            SdfCache.Get(Look(0.38f), 0.05f);    // the female, under his name
            SdfCache.Get(Look(0.4f), 0.0575f);   // the male again a little coarser, as a model of too many vertices is
            Assert.Equal(3, SdfCache.MeshedCount - before);
            Assert.False(File.Exists(older));
            Assert.Equal(3, Directory.GetFiles(folder, "*.mesh").Length);

            // Asked for again in any order, every one is found: nothing is meshed
            SdfCache.Get(Look(0.38f), 0.05f);
            SdfCache.Get(Look(0.4f), 0.0575f);
            SdfCache.Get(Look(0.4f), 0.05f);
            Assert.Equal(3, SdfCache.MeshedCount - before);
            Assert.Equal(3, Directory.GetFiles(folder, "*.mesh").Length);
        }
        finally
        {
            SdfCache.Folder = was;
            SdfCache.Prunes = pruned;
            Directory.Delete(folder, recursive: true);
        }
    }

    [Theory]
    [InlineData("de-DE")] // a comma for the decimal mark
    [InlineData("fr-FR")]
    [InlineData("sv-SE")] // a minus sign of its own
    [InlineData("ar-SA")]
    public void AKeyAndASignatureAreTheSameUnderEveryRegionalFormat(string culture)
    {
        var model = Look(0.4f);
        model.Sphere(new Vector3(-0.5f, 0.125f, 0.0625f), 0.2f, new Color(20, 30, 40, 255), 0);
        var was = CultureInfo.CurrentCulture;
        try
        {
            CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
            string key = SdfCache.Key(model, 0.0234375f, 0.0078125f), text = model.Describe();
            CultureInfo.CurrentCulture = new CultureInfo(culture);
            Assert.Equal(text, model.Describe());
            Assert.Equal(key, SdfCache.Key(model, 0.0234375f, 0.0078125f));
        }
        finally { CultureInfo.CurrentCulture = was; }
    }

    [Fact]
    public void ASpeciesSignatureIsTheSameUnderEveryRegionalFormat()
    {
        // A sculpt's signature (what its sprites are kept by) is made of the same numbers and its decals'
        var was = CultureInfo.CurrentCulture;
        try
        {
            CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
            PokemonModels.ForgetSignatures();
            string plain = PokemonModels.Signature("Bidoof"), female = PokemonModels.Signature("Bidoof+f");
            CultureInfo.CurrentCulture = new CultureInfo("de-DE");
            PokemonModels.ForgetSignatures();
            Assert.Equal(plain, PokemonModels.Signature("Bidoof"));
            Assert.Equal(female, PokemonModels.Signature("Bidoof+f"));
            Assert.NotEqual(plain, female);
        }
        finally
        {
            CultureInfo.CurrentCulture = was;
            PokemonModels.ForgetSignatures();
        }
    }
}
