using System;
using System.Numerics;

namespace PokemonPlatinumEngine.Graphics;

internal sealed partial class LandTouch
{
    /// <summary>Somebody else of several is struck by what came over them all (plan 50 · IP12): the ground gives under them too.</summary>
    public void StruckToo(Vector3 local, ActorSize who, float at, int seed) => Thud(local, at, 0.45f * MathF.Sqrt(who.Tall) + 0.1f, seed, 9);
}
