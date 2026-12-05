using System;

namespace PokemonPlatinumEngine.Models;

/// <summary>
/// The player's money has a top, the original's <c>MAX_MONEY</c>: 999,999, past which a prize, Pay Day's coins, a
/// script's gift, a tip or a sale add nothing (<c>TrainerInfo_GiveMoney</c>), and never less than nothing. Whatever
/// adds to the money asks here; the save tool and the playthrough bot call a sum past it out of range. No drawing
/// and no input.
/// </summary>
public static class Wallet
{
    /// <summary>The most the player carries.</summary>
    public const int Most = 999_999;

    /// <summary>A sum as the wallet holds it: within nought and <see cref="Most"/>.</summary>
    public static int Held(int money) => Math.Clamp(money, 0, Most);

    /// <summary>The wallet after an amount is added (or, below nought, taken): held as <see cref="Held"/> holds it, whatever the two come to.</summary>
    public static int Add(int money, int amount) => (int)Math.Clamp((long)money + amount, 0, Most);
}
