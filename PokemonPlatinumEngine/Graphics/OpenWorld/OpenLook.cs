using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// The open world's light (plan 32 · OW8; style guide, "Open world", "The light" and "Under rock"): the battle's rig of
/// the hour with its fog drawn out to the horizon and no tilt-shift, the field's weather over it with the sky drawn
/// toward the weather's grey as a battle's is, and the cave's air eased in under rock. GPU-free.
/// </summary>
internal static class OpenLook
{
    /// <summary>The fog of the open air: from 110 m to 760 m, 78 % at the far edge (the gate's).</summary>
    public const float FogNear = 110f, FogFar = 760f, FogAmount = 0.78f;

    /// <summary>How far the land's light is the battle scenery's two-tone band (its 0.85): a little, so a slope turns from the sun gradually as real ground does.</summary>
    public const float Ramp = 0.2f;

    /// <summary>The light about the player under rock: its colour and strength, how far over the head it hangs and how far it reaches.</summary>
    public static readonly Vector3 LampColour = new Vector3(1.0f, 0.78f, 0.50f) * 1.1f;
    public const float LampAbove = 0.5f, LampReach = 18f;

    /// <summary>The light from the rock all round under it: the cave's own, warmed and lifted, since an open world's caverns are larger than a battle's stage.</summary>
    public static readonly Vector3 CaveSky = new(0.34f, 0.35f, 0.42f), CaveGround = new(0.32f, 0.28f, 0.25f);

    /// <summary>The rig of the hour in the open air.</summary>
    public static LightRig Open(float hour)
    {
        var rig = ArtLook.BattleRig(hour);
        // Lit glass glows after dark as the field's does (plan 32 · OW9's buildings): a battle's rig lights none
        var field = ArtLook.FieldRig(hour, indoors: false);
        rig = rig with
        {
            FogNear = FogNear, FogFar = FogFar, FogAmount = FogAmount,
            // A camera low behind the player is no diorama: no tilt-shift, no wide blur
            // and the land is no drawing: its ink lines are a quarter of a battle's (people and Pokémon keep their own
            // shells), the corners and creases are shaded deeper, and the colours sit a little quieter
            Post = rig.Post with
            {
                TiltShift = 0f, Dof = 0f, OutlineStrength = rig.Post.OutlineStrength * 0.25f,
                AoStrength = MathF.Max(rig.Post.AoStrength, 0.6f), Saturation = rig.Post.Saturation * 0.94f
            },
            LampGlow = field.LampGlow, HomeGlow = field.HomeGlow
        };
        return Calmed(rig, EveningShare(hour));
    }

    /// <summary>How much of the hour is the evening's (style guide, "Open world", "The light"): 1 from 17:30 to 19:30, eased over the hour round each end.</summary>
    public static float EveningShare(float hour)
    {
        hour = ((hour % 24f) + 24f) % 24f;
        float rise = Math.Clamp(hour - 16.5f, 0f, 1f), fall = Math.Clamp(20.5f - hour, 0f, 1f);
        float t = MathF.Min(rise, fall);
        return t * t * (3f - 2f * t);
    }

    /// <summary>The evening's rig held back over a whole land by <paramref name="share"/>: its sun, sky light and haze toward neutrals of their own brightness, its colour quieter. Nought hands the rig back to the bit.</summary>
    static LightRig Calmed(LightRig rig, float share)
    {
        if (share <= 0f) return rig;
        static Vector3 Toward(Vector3 c, Vector3 tint, float t)
        {
            float lum = 0.299f * c.X + 0.587f * c.Y + 0.114f * c.Z;
            float tl = 0.299f * tint.X + 0.587f * tint.Y + 0.114f * tint.Z;
            return Vector3.Lerp(c, tint * (lum / tl), t);
        }
        return rig with
        {
            Light = rig.Light with
            {
                SunColor = Toward(rig.Light.SunColor, new Vector3(1.0f, 0.88f, 0.72f), 0.5f * share),
                SkyAmbient = Toward(rig.Light.SkyAmbient, new Vector3(0.9f, 0.92f, 1.0f), 0.6f * share),
                GroundAmbient = Toward(rig.Light.GroundAmbient, new Vector3(0.96f, 0.94f, 0.9f), 0.5f * share)
            },
            FogColor = Toward(rig.FogColor, new Vector3(0.64f, 0.62f, 0.66f), 0.55f * share),
            Post = rig.Post with
            {
                Saturation = rig.Post.Saturation * (1f - 0.08f * share),
                ShadowTint = Vector3.Lerp(rig.Post.ShadowTint, Vector3.One, 0.5f * share),
                HighlightTint = Vector3.Lerp(rig.Post.HighlightTint, Vector3.One, 0.5f * share)
            }
        };
    }

    /// <summary>The lights a place may have of its own (plan 33 · GL6; style guide, "Open world", "A place's own light").</summary>
    public const string Night = "night", DarkestDay = "darkestDay";

    /// <summary>The hour a place held in the night is drawn at, whatever the clock says (Spikemuth's).</summary>
    public const float NightHour = 23f;

    /// <summary>The hour the Darkest Day's light is drawn from before its colour is laid over it.</summary>
    public const float DarkestDayHour = 19.5f;

    /// <summary>The lights of a cave of its own rock (plan 46 · CP22; style guide, "Open world", "A cave's own air"): seen only under it.</summary>
    public const string Salt = "salt", Ice = "ice";

    /// <summary>Whether a light's name is one the open world draws.</summary>
    public static bool IsMood(string? mood) => mood is Night or DarkestDay or Salt or Ice;

    /// <summary>A cave's own air: the light from its walls, its haze and how far one sees through it, and the light about the player.</summary>
    public readonly record struct CaveAir(Vector3 Sky, Vector3 Ground, Vector3 Haze, float Near, float Far, Vector3 Lamp);

    /// <summary>The air of a salt mine or an ice cave; null for every other light, whose caves are the cave rig's.</summary>
    public static CaveAir? CaveAirOf(string? mood) => mood switch
    {
        Salt => new(new(0.60f, 0.58f, 0.62f), new(0.52f, 0.48f, 0.46f), new(0.30f, 0.28f, 0.31f), 24f, 120f, new(0.44f, 0.38f, 0.29f)),
        Ice => new(new(0.60f, 0.68f, 0.78f), new(0.50f, 0.58f, 0.67f), new(0.18f, 0.25f, 0.35f), 22f, 100f, new(0.42f, 0.41f, 0.38f)),
        _ => null
    };

    /// <summary>The light about the player where a cave has an air of its own, eased in with it.</summary>
    public static Vector3 LampOf(string? mood, float share, Vector3? plain = null) =>
        CaveAirOf(mood) is { } air ? Vector3.Lerp(plain ?? LampColour, air.Lamp, LampStrength(share)) : plain ?? LampColour;

    /// <summary>
    /// A place's own light eased over the rig of the hour by <paramref name="share"/> (smoothed): <see cref="Night"/> is
    /// the rig of <see cref="NightHour"/>, <see cref="DarkestDay"/> the evening's under a red, low sky with the Dynamax
    /// energy's colour in its fog. With no light or no share the rig is handed back as it was, to the bit.
    /// </summary>
    public static LightRig InMood(LightRig open, string? mood, float share)
    {
        share = Math.Clamp(share, 0f, 1f);
        if (share <= 0f || mood is not (Night or DarkestDay)) return open;
        float s = share * share * (3f - 2f * share);
        var target = mood == Night ? Open(NightHour) : DarkestDayRig();
        return LightRig.Lerp(open, target, s);
    }

    /// <summary>The Darkest Day's light: the evening's, its sun a dull red, its sky the colour of the energy over Galar.</summary>
    public static LightRig DarkestDayRig()
    {
        var rig = Open(DarkestDayHour);
        var sky = new SkyColors(new Color(58, 14, 30, 255), new Color(132, 34, 52, 255), new Color(196, 74, 66, 255), new Color(120, 40, 60, 255), 0f);
        return rig with
        {
            Light = rig.Light with
            {
                SunColor = rig.Light.SunColor * new Vector3(1.05f, 0.55f, 0.55f),
                SkyAmbient = rig.Light.SkyAmbient * new Vector3(1.0f, 0.62f, 0.7f),
                GroundAmbient = rig.Light.GroundAmbient * new Vector3(1.0f, 0.7f, 0.72f)
            },
            FogColor = new Vector3(0.52f, 0.16f, 0.2f),
            FogAmount = MathF.Max(rig.FogAmount, 0.85f),
            Sky = sky, Background = sky.Horizon, CloudShade = 0f
        };
    }

    /// <summary>
    /// The rig under a weather (style guide, "Open world", "Weather"): the field's light (<see cref="ArtLook.Weathered"/>)
    /// and the sky toward the weather's grey as a battle's (<see cref="ArtLook.InBattleWeather"/>); a cloudy sky is drawn
    /// half of the way a fog's is.
    /// </summary>
    public static LightRig Weathered(LightRig rig, FieldWeather weather)
    {
        if (weather == FieldWeather.Clear) return rig;
        var lit = ArtLook.Weathered(rig, weather);
        var battle = Weathers.InBattle(weather);
        var sky = battle != Battle.Sim.BattleWeather.None ? ArtLook.InBattleWeather(rig, battle).Sky
            : weather == FieldWeather.Cloudy ? ArtLook.InBattleWeather(rig, Battle.Sim.BattleWeather.Fog, 0.5f).Sky
            : rig.Sky;
        // What closes the view in (fog, a sandstorm, heavy snow, a blizzard) hides the sky in its own colour too, and
        // the outlines of what it hides
        var post = lit.Post with { TiltShift = 0f, Dof = 0f };
        if (weather is FieldWeather.Fog or FieldWeather.Sandstorm or FieldWeather.HeavySnow or FieldWeather.Blizzard)
        {
            var fog = new Color((int)(lit.FogColor.X * 255f), (int)(lit.FogColor.Y * 255f), (int)(lit.FogColor.Z * 255f), 255);
            sky = SkyColors.Lerp(sky, new SkyColors(fog, fog, fog, fog, 0f), 0.75f);
            post = post with { OutlineStrength = post.OutlineStrength * 0.3f };
        }
        return lit with { Sky = sky, Background = sky.Horizon, Post = post };
    }

    /// <summary>
    /// The cave's air (<see cref="ArtLook.CaveRig"/>) eased over the open rig by <paramref name="share"/> (smoothed):
    /// its light from the rock all round, its haze, its grade and vignette; the sun stays the sky's, so what the sun
    /// reaches through a mouth stays lit, and the rock under it is lit by the light about the player
    /// (<see cref="LampColour"/>) instead.
    /// </summary>
    public static LightRig UnderRock(LightRig open, float share, CaveLook? look = null, string? mood = null, float moodShare = 0f)
    {
        share = Math.Clamp(share, 0f, 1f);
        if (share <= 0f) return open;
        float s = share * share * (3f - 2f * share);
        var cave = ArtLook.CaveRig;
        var under = open with
        {
            Light = open.Light with { SkyAmbient = look?.Sky ?? CaveSky, GroundAmbient = look?.Ground ?? CaveGround },
            FogColor = look?.Fog ?? cave.FogColor, FogAmount = cave.FogAmount, FogNear = cave.FogNear, FogFar = cave.FogFar,
            Post = cave.Post with { TiltShift = 0f, Dof = 0f },
            CloudShade = 0f, Rim = cave.Rim
        };
        if (CaveAirOf(mood) is { } air)
        {
            // Its own walls' light and haze, and the lamps that stand in it lit whatever the hour outside
            float m = LampStrength(moodShare);
            under = under with
            {
                Light = under.Light with { SkyAmbient = Vector3.Lerp(under.Light.SkyAmbient, air.Sky, m), GroundAmbient = Vector3.Lerp(under.Light.GroundAmbient, air.Ground, m) },
                FogColor = Vector3.Lerp(under.FogColor, air.Haze, m),
                FogNear = under.FogNear + (air.Near - under.FogNear) * m, FogFar = under.FogFar + (air.Far - under.FogFar) * m,
                LampGlow = open.LampGlow + (1f - open.LampGlow) * m
            };
        }
        return LightRig.Lerp(open, under, s);
    }

    /// <summary>The light about the player's strength under a share of rock (nothing in the open).</summary>
    public static float LampStrength(float share)
    {
        share = Math.Clamp(share, 0f, 1f);
        return share * share * (3f - 2f * share);
    }
}
