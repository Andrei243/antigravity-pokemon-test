using System;
using System.Collections.Generic;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;
using PokemonPlatinumEngine.Audio;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// The voices (plan 26 · V2): the options' three rows given to the text box's <see cref="VoiceTalk"/>, and the pack of the
/// language chosen found once. With VOICES off nothing is looked for, read or played; with no pack the text shows as it
/// always did.
/// </summary>
public partial class GameEngine
{
    private string? voicePackLanguage;
    private VoiceLibrary? voicePack;

    /// <summary>
    /// A pack a tool hands the game in place of the one beside it (a test's pack of synthesised vowels, the harness's):
    /// used whatever the language while set.
    /// </summary>
    public VoiceLibrary? VoicePackOverride { get; set; }

    /// <summary>
    /// Whether the engine looks for a voice pack where the game keeps one (beside it, at the repository's root, or where
    /// <c>--voices</c> says). Only <c>Program.Main</c> sets it: VOICES is ALL unless chosen, and a tool's or a test's engine
    /// would otherwise find the developer's pack and speak in every harness shot. A tool hands its own with
    /// <see cref="VoicePackOverride"/>.
    /// </summary>
    public static bool LooksForVoicePacks { get; set; }

    /// <summary>The pack the game's voices come from now, or null.</summary>
    public VoiceLibrary? VoicePack => flow.Dialogue.Voice.Library;

    /// <summary>How far from the player a speaker whose mouth moves may stand, in tiles.</summary>
    public const int SpeakerReach = 12;

    private readonly List<NPC> nearSpeaker = new();

    /// <summary>
    /// Whose mouth moves with the text box's voice now (plan 26 · V6): nobody while no voice speaks or between syllables;
    /// otherwise the person spoken to, where the line is in their voice, else the nearest person on the map within
    /// <see cref="SpeakerReach"/> tiles whose voice the line is (the rival walking up in a scene). A line in the voice of
    /// nobody on the map (a call over the Pokégear) moves no mouth.
    /// </summary>
    public NPC? SpeakerNow()
    {
        var talk = flow.Dialogue.Voice;
        if (!talk.MouthOpen || talk.Speaking?.Voice is not { Length: > 0 } voice) return null;
        var cast = VoiceCast.Default;
        string place = flow.Map.Name;
        if (flow.Runner is { Subject: { } subject } runner && ScriptRunner.VoiceOf(subject, runner.Place, cast) == voice) return subject;
        NPC? best = null;
        int bestDistance = int.MaxValue;
        foreach (var npc in flow.Map.NPCs.Near(flow.Player.GridX, flow.Player.GridY, SpeakerReach, nearSpeaker))
        {
            int d = Math.Abs(npc.GridX - flow.Player.GridX) + Math.Abs(npc.GridY - flow.Player.GridY);
            if (d < bestDistance && ScriptRunner.VoiceOf(npc, place, cast) == voice)
            {
                best = npc;
                bestDistance = d;
            }
        }
        nearSpeaker.Clear();
        return best;
    }

    /// <summary>Whoever the text box's line is being written for (a script's own person), while it is being written or spoken: a grown one speaks with a hand.</summary>
    public NPC? SayingNow() =>
        flow.State == GameState.Dialogue && flow.Dialogue.IsActive && (!flow.Dialogue.IsCurrentLineComplete || flow.Dialogue.Voice.IsSpeaking)
            ? flow.Runner.Subject : null;

    private void UseVoices()
    {
        UseVoices(flow.Dialogue.Voice);
        // The introduction's box and a battle's speak by the same rows (plan 26 · V6)
        UseVoices(flow.IntroScreen.Voice);
        if (flow.Battle != null) UseVoices(flow.Battle.Voice);
    }

    /// <summary>A box's voices set from the options: their mode, whether they are let finish, and the pack.</summary>
    internal void UseVoices(VoiceTalk talk)
    {
        talk.Mode = Settings.Voices;
        talk.LetFinish = Settings.LetVoicesFinish;
        if (Settings.Voices == VoiceMode.Off)
        {
            talk.Cut();
            talk.Library = null;
            return;
        }
        if (VoicePackOverride != null || !LooksForVoicePacks)
        {
            talk.Library = VoicePackOverride;
            return;
        }
        // The pack is looked for once a language (headless and tool runs look in the same places and find none)
        string language = Text.Language.Tag;
        string wanted = language + (Settings.EnglishVoices ? "+" + VoiceLibrary.English : "");
        if (voicePackLanguage != wanted)
        {
            voicePackLanguage = wanted;
            voicePack = VoiceLibrary.Choose(language, Settings.EnglishVoices, VoiceLibrary.Find);
            // Said once a language in log.txt: VOICES is on unless chosen, so a game with no pack is the usual case and
            // is no warning on the console
            if (voicePack == null)
                PokemonPlatinumEngine.Core.Diagnostics.Log.Info($"Voices are on but no '{language}' pack was found. Looked in: {string.Join("; ", VoiceLibrary.FoldersFor(language))}");
            else PokemonPlatinumEngine.Core.Diagnostics.Log.Info($"Voices: the '{language}' pack is in use.");
        }
        talk.Library = voicePack;
    }
}
