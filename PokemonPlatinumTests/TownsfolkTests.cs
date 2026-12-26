using System;
using System.Linq;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>Faces of their own and the passers-by of the open world's towns (style guide, "Faces of their own", "Townsfolk").</summary>
public class TownsfolkTests
{
    [Fact]
    public void APasserbyIsTheSameEveryTimeAndNoTwoInARowAreAlike()
    {
        static object Look(int i)
        {
            var s = CharacterStyle.For(CharacterStyle.InKit(Passersby.Name(i), CharacterKit.Grown));
            return (s.Build, s.Hair, s.HairColor, s.Skin, s.Top, s.Bottom, s.Height, s.Shape);
        }
        var looks = Enumerable.Range(1, 60).Select(Look).ToList();
        for (int i = 0; i < looks.Count; i++) Assert.Equal(looks[i], Look(i + 1));
        for (int i = 1; i < looks.Count; i++) Assert.NotEqual(looks[i - 1], looks[i]);
        Assert.Null(Passersby.Of("HIKER"));
    }
}
