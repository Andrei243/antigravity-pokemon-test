using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// Whoever draws beside the open map's own people in the open renderer's passes (plan 50 · IP0's prototype; IP2 makes
/// it a battle's): bodies that throw the land's shadows, are mirrored in its water and stand in its light, and effects
/// over the scene. Null in every game: only a tool's harness puts one on <see cref="OpenRenderer.Guest"/>, and without
/// one the renderer draws as it always did.
/// </summary>
internal interface IOpenGuest
{
    /// <summary>The light the land and the sky are drawn in, from the hour's own (a move that darkens the field); people and bodies keep the hour's.</summary>
    LightRig Light(LightRig rig);

    /// <summary>The bodies in a pass: the first two shadow maps' depth, the mirror's colour, the scene's colour and outline.</summary>
    void Draw(RenderContext context, CharacterPass pass);

    /// <summary>What is drawn over the scene inside its 3D pass, before the weather: marks on the ground and a move's effects.</summary>
    void Effects(RenderContext context, Camera3D camera);
}
