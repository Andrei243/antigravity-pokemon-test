using PokemonPlatinumEngine.Battle;

namespace PokemonPlatinumEngine.Graphics;

internal sealed partial class BattleActor
{
    /// <summary>
    /// How much further than a body of its own size a side's giant is run to, metres (plan 50 · IP11): it stands back from its
    /// place, and whoever strikes it goes on to its feet. Told by the picture, and no part of how long a line waits.
    /// </summary>
    public float[] Beyond { get; } = new float[2];
}
