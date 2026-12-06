using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumEngine.OpenWorld;

/// <summary>
/// What the player on foot may do in an open map because the story has granted it (plan 33 · GL5, its second session;
/// rulings, "Circhester, Route 9, Spikemuth and Hammerlocke's stadium"): the mount's powers are <see cref="MountRules"/>'
/// and only while mounted, these are the walker's own, handed to <see cref="OpenField.Grants"/> every frame by the engine.
/// Three so far, each a region's own and given only in its region: Galar's bike fitted for the water on Route 9 lets the
/// player onto deep water, and (plan 46 · CP19) Carpathia's boat lent at Plaureni's landing does the same in Carpathia,
/// the delta's channels and the coast being the only deep water its baked land holds; and (CP20) Carpathia's glide on
/// foot, the zburător's way Ruxandra shows at the stone faces, the walker's only grant of the mount's kind. Since the Rotom Bike has an engine
/// (plan 30's <c>RotomBike</c> mode; rulings, "The Rotom Bike") Galar's swim reaches the body only on the bike where the
/// mode is listed (<see cref="OpenPlayer.SwimOnTheBikeOnly"/>); the field keeps it, and a way is found by it. Worked out
/// from the story whenever asked, so nothing is saved. GPU-free.
/// </summary>
public static class OpenGrants
{
    /// <summary>The flag Route 9's mechanic sets as he fits the bike for the water.</summary>
    public const string BikeWaterFlag = "FLAG_GALAR_BIKE_WATER";

    /// <summary>The flag Plaureni's boatman sets as he lends the boat (plan 46 · CP19).</summary>
    public const string CarpathiaBoatFlag = "FLAG_CARPATHIA_BOAT";

    /// <summary>
    /// The flag Ruxandra sets as she shows the zburător's way off the heights at Platoul Chipurilor (plan 46 · CP20, the
    /// chapters' I-3): the walker glides in Carpathia, the button in the air opening the glide and letting it go.
    /// </summary>
    public const string CarpathiaGlideFlag = "FLAG_CARPATHIA_GLIDE";

    /// <summary>The walker's grants the story has given, in the region whose open map the player is in (null: any).</summary>
    public static MovementGrants Of(StoryState story, string? region = null)
    {
        bool galar = region == null || region == "Galar";
        bool carpathia = region == null || region == "Carpathia";
        var grants = (galar && story.Has(BikeWaterFlag)) || (carpathia && story.Has(CarpathiaBoatFlag)) ? MovementGrants.Swim : MovementGrants.None;
        if (carpathia && story.Has(CarpathiaGlideFlag)) grants |= MovementGrants.Glide;
        return grants;
    }
}
