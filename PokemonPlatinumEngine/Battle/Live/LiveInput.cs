using System.Collections.Generic;

namespace PokemonPlatinumEngine.Battle.Live;

/// <summary>
/// What the player does in one tick of a battle on the clock, as plain data: a seed and these are the whole battle. The
/// stick is by the arena's own ways, in hundredths of its tilt; whoever turns it by a camera has done so before it comes
/// here (plan 32's decision 17). While the bag is open there are no ticks, which is all its stopping the clock is.
/// </summary>
public readonly record struct LiveInput
{
    public sbyte StickX { get; init; }
    public sbyte StickZ { get; init; }

    /// <summary>Lets go of the foe, or takes hold of it again: held, a move told is brought to it; let go, it is used where the Pokémon stands and the way it looks.</summary>
    public bool Target { get; init; }

    /// <summary>A move told, 1 to 4 by its slot; 0 for none.</summary>
    public int Move { get; init; }

    /// <summary>A side-step, the way of the stick or else out of what is coming.</summary>
    public bool Dodge { get; init; }

    /// <summary>The team's member to send in, from 1 by its place; 0 for none.</summary>
    public int Switch { get; init; }

    /// <summary>A thing used from the bag, by its name, on the Pokémon out or on the member <see cref="ItemOn"/> (from 1).</summary>
    public string? Item { get; init; }
    public int ItemOn { get; init; }

    public bool Run { get; init; }

    /// <summary>A loose Pokémon is calmed (plan 44's locked hearts), which takes the trainer's hands.</summary>
    public bool Calm { get; init; }

    /// <summary>The gauge's button: on to the next thing the gauge could do with the next move told, or to nothing (<see cref="LiveBattle.Armed"/>).</summary>
    public bool Gauge { get; init; }
}

/// <summary>What a mind has a Pokémon of the other side do in a tick: a way to walk (a thousand long, or none), a move told, a side-step, a switch, for a wild one to be gone, which it is once it stands at the arena's edge, and what the move takes from its trainer's gauge.</summary>
public readonly record struct LiveOrder(LivePoint Walk = default, int Move = 0, LivePoint? Dodge = null, int Switch = 0, bool Flee = false, LivePower Power = LivePower.None);

/// <summary>
/// Who thinks for the other side of a battle on the clock. It is asked once a tick, reads the battle and draws on its
/// generator alone (<see cref="Sim.BattleCore.Random"/>, <see cref="Sim.RollKind.AiChoice"/>), so a battle's record needs nothing of it. The game's is <see cref="LiveMind"/>.
/// </summary>
public interface ILiveMind
{
    LiveOrder Think(LiveBattle battle);
}

/// <summary>
/// A battle on the clock, whole: the seed its generator began from and what the player did in each tick. Played by a new
/// battle between the same teams under the same mind it is the same battle to the log. Its file is <see cref="Sim.RecordedLive"/>.
/// </summary>
public sealed record LiveRecord(uint Seed, IReadOnlyList<LiveInput> Ticks);
