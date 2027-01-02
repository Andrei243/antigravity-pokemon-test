using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// Whoever draws beside the open map's own people in the open renderer's passes (plan 50: a battle on the land,
/// <see cref="BattleRenderer"/>'s; and IP0's prototype in the harness): bodies that throw the land's shadows, are mirrored in its water and stand in its light, and effects
/// over the scene. Null in every game: only a tool's switch puts one on <see cref="OpenRenderer.Guest"/>, and without
/// one the renderer draws as it always did.
/// </summary>
internal interface IOpenGuest
{
    /// <summary>The light the land and the sky are drawn in, from the hour's own (a move that darkens the field); people and bodies keep the hour's.</summary>
    LightRig Light(LightRig rig);

    /// <summary>The bodies in a pass: the first two shadow maps' depth, the mirror's colour, the scene's colour and outline.</summary>
    void Draw(RenderContext context, CharacterPass pass);

    /// <summary>The light people and bodies are drawn in: the hour's own unless the guest's light is a weather, which falls on everybody (plan 50 · IP2).</summary>
    LightRig BodyLight(LightRig rig) => rig;

    /// <summary>
    /// What a move washes the land and the sky toward, by the stage's own numbers (plan 25 · Y16): laid over everything drawn
    /// before the people and the bodies, which keep their own colours.
    /// </summary>
    StageLight Wash => StageLight.None;

    /// <summary>How much of the land's own weather falls and is in its light, 0 to 1: a battle's move puts it away over a second (plan 50 · IP11).</summary>
    float OwnWeather => 1f;

    /// <summary>The weathers a battle's moves have called, and how much of each there is: they fall out of the whole sky beside the land's own or in its place.</summary>
    void Called(System.Collections.Generic.List<(Overworld.FieldWeather Weather, float Share)> into) { }

    /// <summary>Whether no undergrowth is drawn at a place (it is the picture's alone, and a bush hides whoever fights behind it).</summary>
    bool Clears(Vector3 at) => false;

    /// <summary>What is drawn over the scene inside its 3D pass, before the weather: marks on the ground and a move's effects.</summary>
    void Effects(RenderContext context, Camera3D camera);
}
