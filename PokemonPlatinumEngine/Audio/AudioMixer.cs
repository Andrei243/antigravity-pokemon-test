using System;
using System.Collections.Generic;

namespace PokemonPlatinumEngine.Audio;

/// <summary>The buses everything the game hears goes through, each with its own volume.</summary>
public enum AudioBus { Music, Fanfare, Sound, Cry, Ambience, Voice }

/// <summary>
/// Mixes everything the game hears, the way the DS games do: a new area's theme fades the old one out first, a
/// fanfare (healing, an item, a level-up) silences the music, plays, and lets the music come back where it left
/// off, sound effects play over the music, and the music dips under a cry. Rendering runs on the audio thread,
/// commands on the game thread, so both take the lock.
/// <para>
/// Plan 31 · MU1: the mix runs at <see cref="Rate"/>, the device's own 48 kHz. Everything in the DS sound (its songs,
/// fanfares, sound effects, cries and ambience beds, whose numbers are all at <see cref="Synthesizer.DsRate"/>) is
/// mixed as it always was, bus by bus at the DS's rate, and that one stream is taken into the mix's rate by a
/// <see cref="Resampler"/>; the last stage (the high-pass, the handheld's speakers, mono, the volume, the glide behind
/// another window, the limiter) runs at the mix's rate. A mixer made at the DS's rate
/// (<c>new AudioMixer(Synthesizer.DsRate)</c>) resamples nothing and renders the very samples the mixer rendered
/// before MU1, which <c>MixRateTests</c> hold.
/// </para>
/// <para>
/// Plan 31 · MU2: a song in the modern sound (<see cref="Song.PlaysIn"/>) plays on a player of its own at the mix's
/// rate and joins the mix after the resampler, rendered a DS chunk's 375 frames at a time with that chunk's fade, duck
/// and bus level, so the two sounds keep step and hand over to one another as two songs of one sound do. A mixer at the
/// DS's rate has no modern player and plays every song in the DS sound.
/// </para>
/// </summary>
public sealed class AudioMixer
{
    /// <summary>The rate of the mix and of the audio stream raylib's device pulls from: the device's 48 kHz.</summary>
    public const int Rate = 48000;

    /// <summary>The rate this mixer renders at: <see cref="Rate"/>, or the DS's for the old path.</summary>
    public int OutputRate { get; }

    private readonly Resampler? resampler;
    private float[] dsBuffer = new float[4096];
    private int dsQueued;

    /// <summary>The DS stage's chunk: what it mixes at once, with one step of its fades and ducks.</summary>
    private const int DsChunk = 256;
    private readonly float highPassCoef;

    /// <summary>A mixer at the mix's rate, as the game has.</summary>
    public AudioMixer() : this(Rate) { }

    /// <summary>A mixer at <paramref name="rate"/>: <see cref="Rate"/>, or <see cref="Synthesizer.DsRate"/> for the path before MU1, which resamples nothing.</summary>
    public AudioMixer(int rate)
    {
        if (rate != Rate && rate != Synthesizer.DsRate) throw new ArgumentOutOfRangeException(nameof(rate), rate, "the mix runs at 48 kHz or, unresampled, at the DS's rate");
        OutputRate = rate;
        if (rate != Synthesizer.DsRate)
        {
            resampler = Resampler.ForMix();
            modernMusic = new SongPlayer(SynthSound.Modern);
            modernFanfare = new SongPlayer(SynthSound.Modern);
        }
        highPassCoef = 1f / (1f + MathF.Tau * 30f / rate);
    }

    internal const float FadeOutTime = 0.45f;
    private const float FanfareDuckTime = 0.12f;
    private const float ResumeTime = 0.6f;
    private const float FanfareTail = 0.35f;

    /// <summary>How far the music dips under a cry, and how quickly it dips and comes back.</summary>
    public const float CryDuckLevel = 0.45f;
    private const float DuckTime = 0.08f;
    private const float UnduckTime = 0.4f;

    /// <summary>Sound effects that can play at once; a further one takes the place of the one nearest its end.</summary>
    public const int MaxSounds = 8;

    /// <summary>Ambience beds that can sound at once, and how long one takes to come in, go out or move across.</summary>
    public const int MaxBeds = 6;
    public const float AmbienceFade = 1.2f;

    /// <summary>
    /// The handheld speakers (an option): nothing under about 350 Hz or over about 6.5 kHz, the two sides drawn
    /// close together, and the output rounded to the DS's ten bits with a little dither.
    /// </summary>
    public const float HandheldLow = 350f, HandheldHigh = 6500f, HandheldWidth = 0.3f;
    public const int HandheldBits = 10;

    private readonly object gate = new();
    private readonly SongPlayer music = new();
    private readonly SongPlayer fanfare = new();

    // Plan 31 · MU2: the modern sound's players, at the mix's rate, joining it after the resampler (none at the DS's rate)
    private readonly SongPlayer? modernMusic, modernFanfare;

    /// <summary>The modern players' output, queued a DS chunk (<see cref="ModernChunk"/> frames) at a time and taken out frame for frame with the resampled DS stage.</summary>
    private float[] modernQueue = Array.Empty<float>();
    private int modernQueued;
    private float modernMusicGain, modernFanfareGain;

    /// <summary>A DS chunk's length at the mix's rate: 256 frames at 32,768 Hz are 375 at 48,000, exactly.</summary>
    private const int ModernChunk = DsChunk * Rate / Synthesizer.DsRate;

    /// <summary>The player that has the music now: the modern one while it holds a song, the DS one otherwise.</summary>
    private SongPlayer musicNow => modernMusic?.Song != null ? modernMusic : music;

    /// <summary>The player that has the fanfare now.</summary>
    private SongPlayer fanfareNow => modernFanfare?.Song != null ? modernFanfare : fanfare;

    /// <summary>The music player a song plays on: the modern one for a song in the modern sound (where this mixer has one).</summary>
    private SongPlayer MusicFor(Song song) => modernMusic != null && song.PlaysIn == SynthSound.Modern ? modernMusic : music;

    private SongPlayer FanfareFor(Song song) => modernFanfare != null && song.PlaysIn == SynthSound.Modern ? modernFanfare : fanfare;

    /// <summary>The sound the music plays in now (plan 31 · MU2): the modern one while a modern song plays.</summary>
    public SynthSound MusicSound
    {
        get { lock (gate) return musicNow.Sound; }
    }
    private readonly float[] busVolume = { 1f, 1f, 1f, 1f, 1f, 1f };

    // Plan 26 · V2: the one voice speaking now, and the one being cut (a new line cuts the one before it with a fade)
    private SoundSample? voice;
    private int voicePosition;
    // The voices cut and still fading: a line cut while the one before it is still fading fades beside it (one slot
    // dropped the older fade at once, a click, docs/bug-hunt-2026-12-05.md, 4.6)
    private readonly List<VoiceFade> voiceFades = new();
    private sealed class VoiceFade
    {
        public required SoundSample Sample;
        public int Position, Left;
    }

    /// <summary>The most voices fading at once; a cut past it lets the oldest go, by then nearly silent.</summary>
    private const int MostVoiceFades = 4;
    private float voiceDuck = 1f, voiceEnvelope;

    /// <summary>How far the music and the ambience dip under a voice (plan 26 · V2): gentler than a cry's dip.</summary>
    public const float VoiceDuckLevel = 0.5f;

    /// <summary>The voice bus alone may be turned up past 1, to 2 (the options' VOICE VOLUME runs 0 to 200).</summary>
    public const float VoiceMaxVolume = 2f;

    /// <summary>
    /// The voice bus's make-up gain. A take is levelled to the voice window (mono, -24 to -18 dBFS) and was played
    /// centred at -3 dB, so it sat under the song; this lifts it to read over the song and over its own dip. What
    /// would pass 0.7 of full scale is soft-limited by <see cref="VoiceLimit"/>, so the lift never clips.
    /// </summary>
    public const float VoiceMakeUp = 1.4f;

    /// <summary>Unchanged below 0.7, then bent smoothly toward 1 (a soft knee): a loud take at a high VOICE VOLUME never clips.</summary>
    public static float VoiceLimit(float x)
    {
        float a = MathF.Abs(x);
        if (a <= 0.7f) return x;
        float y = 0.7f + 0.3f * MathF.Tanh((a - 0.7f) / 0.3f);
        return x < 0 ? -y : y;
    }

    /// <summary>How long a voice that is cut takes to fade out (plan 26: 30 ms), so a cut never clicks.</summary>
    public const float VoiceCutTime = 0.03f;
    private readonly SoundVoice[] sounds = new SoundVoice[MaxSounds];
    private readonly BedVoice[] beds = new BedVoice[MaxBeds];
    private readonly float[] handheldHigh = new float[2], handheldLastIn = new float[2], handheldLow1 = new float[2], handheldLow2 = new float[2];
    private uint dither = 0x2545F491u;
    private Song? pending;
    private bool pendingNight;
    // Stop was asked and nothing has been asked to play since: the song still sounding is on its way out for good
    private bool stopping;
    private float musicGain = 1f;
    private float fadeTarget = 1f;
    private float fadeRate;
    private float duck = 1f;
    private bool fanfareActive;
    private float fanfareTail;
    private readonly float[] highPass = new float[2];
    private readonly float[] lastInput = new float[2];

    private struct SoundVoice
    {
        public SoundSample? Sample;
        public int Position;
        public float Left, Right;
        public AudioBus Bus;
    }

    private struct BedVoice
    {
        public SoundSample? Sample;
        public AmbienceBed Bed;
        public int Position;
        public float Gain, Target, Pan, PanTarget;
    }

    /// <summary>Overall volume (0 to 1) before the limiter: the trim that keeps the mix out of it.</summary>
    public float Volume { get; set; } = 0.8f;

    public bool Muted { get; set; }

    /// <summary>
    /// How loud everything plays while the game waits behind another window (plan 16 · T3, the options' "Pause in the
    /// background"), and how long it takes to drop there and to come back.
    /// </summary>
    public const float AwayLevel = 0.25f;
    private const float AwayTime = 0.25f;

    /// <summary>Whether the game is waiting behind another window: everything glides down to <see cref="AwayLevel"/>, and back when it is over.</summary>
    public bool Away
    {
        get { lock (gate) return away; }
        set { lock (gate) away = value; }
    }
    private bool away;
    private float awayGain = 1f;

    /// <summary>How loud everything plays for <see cref="Away"/> at this moment: 1 when the game has the player's ear.</summary>
    public float AwayGain
    {
        get { lock (gate) return awayGain; }
    }

    /// <summary>Whether the output sounds as the handheld's own speakers would (<see cref="HandheldLow"/>).</summary>
    public bool Handheld
    {
        get { lock (gate) return handheld; }
        set { lock (gate) handheld = value; }
    }
    private bool handheld;

    /// <summary>
    /// Whether the output is one channel (plan 08 · P1, the options' Mono): each sample of the two sides becomes their
    /// middle, so nothing panned is lost to an ear that hears one side. The handheld's speakers, if also on, come first.
    /// </summary>
    public bool Mono
    {
        get { lock (gate) return mono; }
        set { lock (gate) mono = value; }
    }
    private bool mono;

    /// <summary>
    /// The music's low-HP arrangement (a battle theme turning agitated while the player's Pokémon is in the red).
    /// It holds across songs: the game sets it every frame of a battle and clears it when the battle ends.
    /// </summary>
    public bool LowHp
    {
        get { lock (gate) return music.Agitated; }
        set
        {
            lock (gate)
            {
                music.Agitated = value;
                if (modernMusic != null) modernMusic.Agitated = value;
            }
        }
    }

    /// <summary>
    /// The music's giant arrangement (plan Y · YD5: a battle theme's layer of choir, brass and timpani while a Dynamaxed
    /// Pokémon stands on the field). Like <see cref="LowHp"/> it holds across songs and the game sets it every frame of
    /// a battle; the two are independent, so a giant in the red takes both.
    /// </summary>
    public bool Giant
    {
        get { lock (gate) return music.Giant; }
        set
        {
            lock (gate)
            {
                music.Giant = value;
                if (modernMusic != null) modernMusic.Giant = value;
            }
        }
    }

    /// <summary>
    /// The music's tale layer (plan 46 · CP12): the song layer of the tale told over a battle, or null. Like
    /// <see cref="Giant"/> it holds across songs and the game sets it every frame of a battle.
    /// </summary>
    public string? Tale
    {
        get { lock (gate) return music.Tale; }
        set
        {
            lock (gate)
            {
                music.Tale = value;
                if (modernMusic != null) modernMusic.Tale = value;
            }
        }
    }

    /// <summary>A bus's volume, 0 to 1: what the options set.</summary>
    public float VolumeOf(AudioBus bus)
    {
        lock (gate) return busVolume[(int)bus];
    }

    public void SetVolume(AudioBus bus, float volume)
    {
        lock (gate) busVolume[(int)bus] = Math.Clamp(volume, 0f, bus == AudioBus.Voice ? VoiceMaxVolume : 1f);
    }

    /// <summary>The song that is playing or about to, or null.</summary>
    public string? CurrentId
    {
        get { lock (gate) return (pending ?? musicNow.Song)?.Id; }
    }

    public bool FanfarePlaying
    {
        get { lock (gate) return fanfareActive; }
    }

    /// <summary>How many sound effects (and cries) are sounding now.</summary>
    public int SoundsPlaying
    {
        get
        {
            lock (gate)
            {
                int n = 0;
                foreach (var v in sounds) if (v.Sample != null) n++;
                return n;
            }
        }
    }

    /// <summary>
    /// Switches to <paramref name="song"/>. The same song keeps playing without a restart (unless the time of day
    /// changes its arrangement); a different one starts once the current one has faded out, or at once when
    /// <paramref name="immediate"/> (a battle starting), which also restarts the same song.
    /// </summary>
    public void Play(Song song, bool night, bool immediate = false)
    {
        // A song with one arrangement is the same song at dusk: it carries on
        night &= song.HasNight;
        lock (gate)
        {
            var current = pending ?? musicNow.Song;
            bool samePending = pending != null && pending.Id == song.Id && pendingNight == night;
            // (a song that is fading out after Stop is no longer "the song playing": asked for again, it is to play,
            // so it waits for the fade's end and starts afresh, as it would have had the stop been let finish. Taken
            // for playing, it was left to fade out and nothing brought it back: a scene skipped runs its
            // `music stop` and `music area` in one frame)
            if (!immediate && (samePending || (pending == null && !stopping && current?.Id == song.Id && musicNow.Night == night && musicNow.Playing)))
                return;

            pending = song;
            pendingNight = night;
            stopping = false;
            if (immediate || musicNow.Song == null || musicGain <= 0.001f)
            {
                StartPending();
            }
            else
            {
                fadeTarget = 0f;
                fadeRate = 1f / FadeOutTime;
            }
        }
    }

    /// <summary>Fades the music out and leaves silence.</summary>
    public void Stop()
    {
        lock (gate)
        {
            pending = null;
            stopping = true;
            fadeTarget = 0f;
            fadeRate = 1f / FadeOutTime;
        }
    }

    /// <summary>Pauses the music, plays <paramref name="jingle"/> once, then brings the music back.</summary>
    public void PlayFanfare(Song jingle)
    {
        lock (gate)
        {
            // A fanfare of the other sound cuts the one still ringing, as a new fanfare of the same sound does
            var player = FanfareFor(jingle);
            var other = ReferenceEquals(player, fanfare) ? modernFanfare : fanfare;
            if (other?.Song != null) other.Stop();
            player.Start(jingle, atNight: false);
            fanfareActive = true;
            fanfareTail = 0f;
            fadeTarget = 0f;
            fadeRate = 1f / FanfareDuckTime;
        }
    }

    /// <summary>
    /// Plays a sound effect over whatever else is sounding, on its bus (a cry on <see cref="AudioBus.Cry"/> dips
    /// the music while it lasts). <paramref name="pan"/> is -1 for the left, 1 for the right.
    /// </summary>
    public void PlaySound(SoundSample sample, AudioBus bus = AudioBus.Sound, float volume = 1f, float pan = 0f)
    {
        lock (gate)
        {
            int slot = -1, nearestEnd = int.MaxValue;
            for (int i = 0; i < sounds.Length; i++)
            {
                if (sounds[i].Sample == null) { slot = i; break; }
                int left = sounds[i].Sample!.Samples.Length - sounds[i].Position;
                if (left < nearestEnd) { nearestEnd = left; slot = i; }
            }
            float angle = (Math.Clamp(pan, -1f, 1f) + 1f) * MathF.PI / 4f;
            sounds[slot] = new SoundVoice
            {
                Sample = sample, Position = 0, Bus = bus,
                Left = MathF.Cos(angle) * volume, Right = MathF.Sin(angle) * volume
            };
        }
    }

    /// <summary>
    /// What the field sounds like now: each bed of <paramref name="layers"/> glides to its gain and pan over
    /// <see cref="AmbienceFade"/>, starting from silence if it wasn't sounding, and every bed left out fades away.
    /// A bed is looped for as long as it is wanted.
    /// </summary>
    public void SetAmbience(IReadOnlyList<AmbienceLayer> layers)
    {
        // Made outside the lock: the audio thread mustn't wait for a bed to be synthesised
        var samples = new SoundSample[layers.Count];
        for (int i = 0; i < layers.Count; i++) samples[i] = Ambience.Get(layers[i].Bed);
        lock (gate)
        {
            for (int b = 0; b < beds.Length; b++) beds[b].Target = 0f;
            for (int i = 0; i < layers.Count; i++)
            {
                var layer = layers[i];
                int slot = Array.FindIndex(beds, v => v.Sample != null && v.Bed == layer.Bed);
                if (slot < 0)
                {
                    slot = Array.FindIndex(beds, v => v.Sample == null);
                    if (slot < 0) continue;
                    beds[slot] = new BedVoice { Sample = samples[i], Bed = layer.Bed, Pan = layer.Pan };
                }
                beds[slot].Target = Math.Clamp(layer.Gain, 0f, 1f);
                beds[slot].PanTarget = Math.Clamp(layer.Pan, -1f, 1f);
            }
        }
    }

    /// <summary>How loud a bed sounds now (0 when it isn't), as it glides towards what it was set to.</summary>
    public float AmbienceGain(AmbienceBed bed)
    {
        lock (gate)
        {
            foreach (var v in beds) if (v.Sample != null && v.Bed == bed) return v.Gain;
            return 0f;
        }
    }

    /// <summary>Stops every sound effect and cry at once (a scene change).</summary>
    public void StopSounds()
    {
        lock (gate) Array.Clear(sounds);
    }

    /// <summary>
    /// Speaks a line (plan 26 · V2): mono samples at the DS's rate on <see cref="AudioBus.Voice"/>, centred. One voice
    /// speaks at a time: whatever was speaking is cut with a fade of <see cref="VoiceCutTime"/>. While a voice speaks the
    /// music and the ambience dip to <see cref="VoiceDuckLevel"/>; a cry still dips the music and never the voice.
    /// </summary>
    public void PlayVoice(SoundSample line)
    {
        lock (gate)
        {
            CutVoice();
            voice = line;
            voicePosition = 0;
        }
    }

    /// <summary>Cuts the voice speaking now with a short fade (the A button on a finished line, a scene skipped). Nothing when none speaks.</summary>
    public void StopVoice()
    {
        lock (gate) CutVoice();
    }

    private void CutVoice()
    {
        if (voice == null) return;
        if (voiceFades.Count >= MostVoiceFades) voiceFades.RemoveAt(0);
        voiceFades.Add(new VoiceFade { Sample = voice, Position = voicePosition, Left = (int)(VoiceCutTime * Synthesizer.DsRate) });
        voice = null;
    }

    /// <summary>Whether a voice is speaking now (the fade of one cut counts for nothing).</summary>
    public bool VoicePlaying
    {
        get { lock (gate) return voice != null; }
    }

    /// <summary>The envelope of the voice speaking now, 0 to about 1: what moves a speaker's mouth (plan 26 · V6).</summary>
    public float VoiceLevel
    {
        get { lock (gate) return voice == null ? 0f : voiceEnvelope; }
    }

    /// <summary>How far the music and the ambience are dipped for a voice now: 1 with none.</summary>
    public float VoiceDuck
    {
        get { lock (gate) return voiceDuck; }
    }

    /// <summary>Adds the voice (and the fade of one cut) into <paramref name="o"/>, centred, and moves the voice's dip along.</summary>
    private void RenderVoice(Span<float> o, float dt)
    {
        int n = o.Length / 2;
        float bus = busVolume[(int)AudioBus.Voice];
        float centre = VoiceMakeUp * bus;
        if (voiceFades.Count > 0)
        {
            int total = (int)(VoiceCutTime * Synthesizer.DsRate);
            foreach (var fade in voiceFades)
            {
                var data = fade.Sample.Samples;
                for (int i = 0; i < n && fade.Left > 0 && fade.Position < data.Length; i++, fade.Left--)
                {
                    float x = VoiceLimit(data[fade.Position++] * centre) * fade.Left / total;
                    o[i * 2] += x;
                    o[i * 2 + 1] += x;
                }
            }
            voiceFades.RemoveAll(f => f.Left <= 0 || f.Position >= f.Sample.Samples.Length);
        }
        if (voice != null)
        {
            var data = voice.Samples;
            int count = Math.Min(n, data.Length - voicePosition);
            float peak = 0f;
            for (int i = 0; i < count; i++)
            {
                float s = data[voicePosition + i];
                peak = MathF.Max(peak, MathF.Abs(s));
                float x = VoiceLimit(s * centre);
                o[i * 2] += x;
                o[i * 2 + 1] += x;
            }
            voicePosition += count;
            // A quick rise and a slower fall: an envelope a mouth can follow
            voiceEnvelope = peak > voiceEnvelope ? peak : voiceEnvelope + (peak - voiceEnvelope) * MathF.Min(1f, dt / 0.08f);
            if (voicePosition >= data.Length) { voice = null; voiceEnvelope = 0f; }
        }
        float target = voice != null ? VoiceDuckLevel : 1f;
        if (voiceDuck > target) voiceDuck = MathF.Max(target, voiceDuck - dt / DuckTime);
        else if (voiceDuck < target) voiceDuck = MathF.Min(target, voiceDuck + dt / UnduckTime);
    }

    private void StartPending()
    {
        // A song of the other sound takes over from the one before, which has faded out (or is cut, for a battle)
        var player = MusicFor(pending!);
        var other = ReferenceEquals(player, music) ? modernMusic : music;
        if (other?.Song != null) other.Stop();
        player.Start(pending!, pendingNight);
        pending = null;
        stopping = false;
        musicGain = fanfareActive ? 0f : 1f;
        fadeTarget = musicGain;
    }

    /// <summary>Fills <paramref name="output"/> (interleaved stereo, at <see cref="OutputRate"/>) with the next stretch of sound.</summary>
    public void Render(Span<float> output)
    {
        lock (gate)
        {
            int frames = output.Length / 2;
            if (resampler == null)
            {
                RenderDs(output);
            }
            else
            {
                // The DS's buses are mixed at their own rate, as far ahead as the resampler's taps reach, and taken into
                // the mix's. They are always mixed a whole chunk at a time, however many frames the device asks for, so
                // the DS stage keeps the grid it always had: a song's notes start on the same samples as before MU1
                int needed = resampler.InputFor(frames);
                while (dsQueued < needed)
                {
                    if (dsBuffer.Length < (dsQueued + DsChunk) * 2) Array.Resize(ref dsBuffer, (dsQueued + DsChunk) * 4);
                    RenderDs(dsBuffer.AsSpan(dsQueued * 2, DsChunk * 2));
                    dsQueued += DsChunk;
                }
                resampler.Push(dsBuffer.AsSpan(0, needed * 2));
                dsQueued -= needed;
                Array.Copy(dsBuffer, needed * 2, dsBuffer, 0, dsQueued * 2);
                resampler.Pull(output);

                // The modern sound joins here, never through the resampler: its queue was filled chunk for chunk with
                // the DS stage, so its first frame is the time of the output's first (plan 31 · MU2)
                int take = Math.Min(frames, modernQueued);
                for (int i = 0; i < take * 2; i++) output[i] += modernQueue[i];
                modernQueued -= take;
                Array.Copy(modernQueue, take * 2, modernQueue, 0, modernQueued * 2);
            }
            Finish(output, frames);
        }
    }

    private float[] modernScratch = new float[ModernChunk * 2];

    /// <summary>
    /// The modern players' share of one DS chunk of <paramref name="dsFrames"/> frames: as many frames at the mix's rate,
    /// each player rendered at the chunk's level, eased from the level of the chunk before (a level under nought: the
    /// player holds its place and sounds nothing, as the DS music does under a fanfare).
    /// </summary>
    private void QueueModern(int dsFrames, float musicLevel, float fanfareLevel)
    {
        int frames = dsFrames * Rate / Synthesizer.DsRate;
        if (modernQueue.Length < (modernQueued + frames) * 2) Array.Resize(ref modernQueue, (modernQueued + frames) * 4);
        var q = modernQueue.AsSpan(modernQueued * 2, frames * 2);
        q.Clear();
        modernMusicGain = AddModern(modernMusic!, q, frames, modernMusicGain, musicLevel);
        modernFanfareGain = AddModern(modernFanfare!, q, frames, modernFanfareGain, fanfareLevel);
        modernQueued += frames;
    }

    private float AddModern(SongPlayer player, Span<float> q, int frames, float from, float level)
    {
        if (level < 0f || player.Song == null) return 0f;
        if (modernScratch.Length < frames * 2) modernScratch = new float[frames * 2];
        var s = modernScratch.AsSpan(0, frames * 2);
        s.Clear();
        player.Render(s, 1f);
        for (int i = 0; i < frames; i++)
        {
            float g = from + (level - from) * (i + 1) / frames;
            q[i * 2] += s[i * 2] * g;
            q[i * 2 + 1] += s[i * 2 + 1] * g;
        }
        return level;
    }

    /// <summary>The DS sound's buses mixed at <see cref="Synthesizer.DsRate"/> into <paramref name="output"/>, overwriting it: the music, the fanfare, the sounds and the beds, with their fades and ducks.</summary>
    private void RenderDs(Span<float> output)
    {
        output.Clear();
        {
            int frames = output.Length / 2;
            const int chunk = 256;
            for (int done = 0; done < frames; done += chunk)
            {
                int n = Math.Min(chunk, frames - done);
                var o = output.Slice(done * 2, n * 2);
                float dt = n / (float)Synthesizer.DsRate;

                // Fade towards the target; a finished fade-out hands over to the next song
                if (musicGain < fadeTarget) musicGain = MathF.Min(fadeTarget, musicGain + fadeRate * dt);
                else if (musicGain > fadeTarget) musicGain = MathF.Max(fadeTarget, musicGain - fadeRate * dt);
                if (musicGain <= 0f && !fanfareActive && fadeTarget <= 0f)
                {
                    if (pending != null) StartPending();
                    else if (musicNow.Song != null) musicNow.Stop();
                }

                // The music dips while a cry sounds and comes back once it is over
                bool crying = false;
                foreach (var v in sounds) if (v.Sample != null && v.Bus == AudioBus.Cry) crying = true;
                float duckTarget = crying ? CryDuckLevel : 1f;
                if (duck > duckTarget) duck = MathF.Max(duckTarget, duck - dt / DuckTime);
                else if (duck < duckTarget) duck = MathF.Min(duckTarget, duck + dt / UnduckTime);

                // A voice speaks (plan 26 · V2) and the music and the ambience dip under it; with none, nothing here changes a sample
                RenderVoice(o, dt);

                // The music holds its place while a fanfare plays. A song in the modern sound is rendered at the mix's
                // rate below, with this chunk's gain, never here
                var song = musicNow;
                bool modernSong = ReferenceEquals(song, modernMusic);
                bool musicSounds = song.Song != null && musicGain > 0f;
                float musicLevel = musicGain * duck * busVolume[(int)AudioBus.Music];
                if (voiceDuck != 1f) musicLevel *= voiceDuck;
                if (musicSounds && !modernSong) song.Render(o, musicLevel);
                var jingle = fanfareNow;
                bool modernJingle = ReferenceEquals(jingle, modernFanfare) && jingle.Song != null;
                float fanfareLevel = duck * busVolume[(int)AudioBus.Fanfare];
                if (jingle.Song != null)
                {
                    if (!modernJingle) jingle.Render(o, fanfareLevel);
                    if (fanfareActive && !jingle.Playing)
                    {
                        // The last note rings on for a moment before the music comes back under it
                        fanfareTail += dt;
                        if (fanfareTail >= FanfareTail || jingle.Silent)
                        {
                            fanfareActive = false;
                            if (pending != null) StartPending();
                            musicGain = 0f;
                            // The music comes back under the fanfare's tail, unless it was stopped meanwhile: a
                            // stop asked while the fanfare played holds, and the song it held back is ended by the
                            // fade's own check on the next stretch
                            fadeTarget = stopping ? 0f : 1f;
                            fadeRate = 1f / ResumeTime;
                        }
                    }
                    if (!fanfareActive && jingle.Silent) jingle.Stop();
                }

                RenderSounds(o);
                RenderBeds(o, dt);
                if (resampler != null)
                    QueueModern(n, musicSounds && modernSong ? musicLevel : -1f, modernJingle ? fanfareLevel : -1f);
            }
        }
    }

    /// <summary>The mix's last stage, at <see cref="OutputRate"/>: the handheld's speakers, mono, the volume, the glide behind another window, the high-pass and the limiter.</summary>
    private void Finish(Span<float> output, int frames)
    {
        {
            if (handheld) Speakers(output);
            if (mono) Fold(output);
            float gain = Muted ? 0f : Volume;
            // Behind another window everything drops to a quarter, gliding there and back sample by sample so nothing
            // clicks; with the player's ear (the gain at 1 and staying there) the samples are what they always were
            float awayFrom = awayGain, awayTarget = away ? AwayLevel : 1f;
            if (awayGain != awayTarget)
            {
                float step = frames / (float)OutputRate / AwayTime * (1f - AwayLevel);
                awayGain = awayGain < awayTarget ? MathF.Min(awayTarget, awayGain + step) : MathF.Max(awayTarget, awayGain - step);
            }
            bool gliding = awayFrom != 1f || awayGain != 1f;
            for (int i = 0; i < output.Length; i++)
            {
                // A high-pass at ~30 Hz keeps rumble the speakers can't play out of the mix
                int ch = i & 1;
                float input = output[i];
                highPass[ch] = highPassCoef * (highPass[ch] + input - lastInput[ch]);
                lastInput[ch] = input;

                // Gentle limiter: transparent below ±0.8, rounding off peaks above it
                float x = highPass[ch] * gain;
                if (gliding) x *= awayFrom + (awayGain - awayFrom) * (i >> 1) / frames;
                float ax = MathF.Abs(x);
                if (ax > 0.8f) x = MathF.Sign(x) * (0.8f + 0.2f * MathF.Tanh((ax - 0.8f) / 0.2f));
                // The handheld's ten bits, with a step of triangular dither
                if (handheld && gain > 0f) x = MathF.Round(x * Levels + NextDither() + NextDither() - 1f) / Levels;
                output[i] = x;
            }
        }
    }

    /// <summary>Adds the ambience beds into <paramref name="o"/>, moving each towards its gain and pan, and lets go of the ones faded out.</summary>
    private void RenderBeds(Span<float> o, float dt)
    {
        int n = o.Length / 2;
        float step = dt / AmbienceFade;
        float bus = busVolume[(int)AudioBus.Ambience];
        if (voiceDuck != 1f) bus *= voiceDuck;
        for (int b = 0; b < beds.Length; b++)
        {
            ref var v = ref beds[b];
            if (v.Sample == null) continue;
            float g0 = v.Gain, p0 = v.Pan;
            v.Gain = v.Gain < v.Target ? MathF.Min(v.Target, v.Gain + step) : MathF.Max(v.Target, v.Gain - step);
            v.Pan = v.Pan < v.PanTarget ? MathF.Min(v.PanTarget, v.Pan + step * 2f) : MathF.Max(v.PanTarget, v.Pan - step * 2f);
            var data = v.Sample.Samples;
            for (int i = 0; i < n; i++)
            {
                // Gain and pan glide across the chunk, so a bed never steps
                float u = (i + 1) / (float)n;
                float g = (g0 + (v.Gain - g0) * u) * bus;
                float angle = (p0 + (v.Pan - p0) * u + 1f) * MathF.PI / 4f;
                float x = data[v.Position] * g;
                o[i * 2] += x * MathF.Cos(angle);
                o[i * 2 + 1] += x * MathF.Sin(angle);
                if (++v.Position >= data.Length) v.Position = 0;
            }
            if (v.Gain <= 0f && v.Target <= 0f) v.Sample = null;
        }
    }

    /// <summary>The handheld's speakers: the sides drawn together and the band narrowed (the ten bits come after the limiter).</summary>
    private void Speakers(Span<float> output)
    {
        float hp = 1f / (1f + MathF.Tau * HandheldLow / OutputRate);
        float lp = 1f - MathF.Exp(-MathF.Tau * HandheldHigh / OutputRate);
        for (int i = 0; i + 1 < output.Length; i += 2)
        {
            float mid = (output[i] + output[i + 1]) * 0.5f;
            for (int ch = 0; ch < 2; ch++)
            {
                float x = mid + (output[i + ch] - mid) * HandheldWidth;
                handheldHigh[ch] = hp * (handheldHigh[ch] + x - handheldLastIn[ch]);
                handheldLastIn[ch] = x;
                handheldLow1[ch] += lp * (handheldHigh[ch] - handheldLow1[ch]);
                handheldLow2[ch] += lp * (handheldLow1[ch] - handheldLow2[ch]);
                output[i + ch] = handheldLow2[ch] * 1.2f;
            }
        }
    }

    /// <summary>One channel: both sides take their middle.</summary>
    private static void Fold(Span<float> output)
    {
        for (int i = 0; i + 1 < output.Length; i += 2)
        {
            float mid = (output[i] + output[i + 1]) * 0.5f;
            output[i] = mid;
            output[i + 1] = mid;
        }
    }

    private const float Levels = 1 << (HandheldBits - 1);

    private float NextDither()
    {
        dither ^= dither << 13;
        dither ^= dither >> 17;
        dither ^= dither << 5;
        return (dither & 0xFFFFFF) / 16777216f;
    }

    /// <summary>Adds the sound effects that are playing into <paramref name="o"/> and drops the ones that have ended.</summary>
    private void RenderSounds(Span<float> o)
    {
        int n = o.Length / 2;
        for (int s = 0; s < sounds.Length; s++)
        {
            ref var v = ref sounds[s];
            if (v.Sample == null) continue;
            var data = v.Sample.Samples;
            float bus = busVolume[(int)v.Bus];
            float l = v.Left * bus, r = v.Right * bus;
            int count = Math.Min(n, data.Length - v.Position);
            for (int i = 0; i < count; i++)
            {
                float x = data[v.Position + i];
                o[i * 2] += x * l;
                o[i * 2 + 1] += x * r;
            }
            v.Position += count;
            if (v.Position >= data.Length) v.Sample = null;
        }
    }
}
