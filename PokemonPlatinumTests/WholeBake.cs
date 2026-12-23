using System.IO;
using OpenWorldBake;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// <c>tools/OpenWorldBake</c>'s <c>--check</c> of a whole region, held by a test of each: a description changed without
/// baking it again fails. One region at a time, whichever classes ask side by side: a bake uses every core by itself and
/// gigabytes of memory, so two at once are no sooner done and twice the size.
/// </summary>
internal static class WholeBake
{
    private static readonly object OneAtATime = new();

    /// <summary>The baked files of <c>Data/world3d/&lt;region&gt;</c> are, to the byte, what its descriptions bake.</summary>
    public static void IsWhatTheDescriptionsGive(string region)
    {
        string folder = Path.Combine(Repository.Root, "PokemonPlatinumEngine", "Data", "world3d", region);
        lock (OneAtATime)
        {
            var differences = RegionBake.Differences(Path.Combine(folder, "baked"), RegionBake.Files(RegionDescription.Read(folder)));
            Assert.True(differences.Count == 0, $"run `dotnet run --project tools/OpenWorldBake -- {region}`:\n" + string.Join("\n", differences.Take(10)));
        }
    }
}
