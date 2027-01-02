using System.Runtime.InteropServices;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The few OpenGL calls the game needs that raylib has no way to make: waiting for the graphics card (the frame
/// profiler), and making a depth texture answer comparisons (the shadow map). They are looked up in the system's
/// own OpenGL library; where that can't be found, <see cref="Available"/> is false and the callers do without.
/// </summary>
internal static unsafe class Gl
{
    private const uint Texture2D = 0x0DE1;
    private const uint TextureMagFilter = 0x2800, TextureMinFilter = 0x2801;
    private const uint TextureCompareMode = 0x884C, TextureCompareFunc = 0x884D;
    private const int CompareRefToTexture = 0x884E, Lequal = 0x0203, Linear = 0x2601;

    private const uint RendererName = 0x1F01;

    private const uint TimeElapsed = 0x88BF, QueryResult = 0x8866, QueryResultAvailable = 0x8867;

    private static delegate* unmanaged<void> finish;
    private static delegate* unmanaged<int, uint*, void> genQueries;
    private static delegate* unmanaged<uint, uint, void> beginQuery;
    private static delegate* unmanaged<uint, void> endQuery;
    private static delegate* unmanaged<uint, uint, int*, void> queryInt;
    private static delegate* unmanaged<uint, uint, ulong*, void> queryLong;
    private static delegate* unmanaged<uint, byte*> getString;
    private static delegate* unmanaged<uint, uint, void> bindTexture;
    private static delegate* unmanaged<uint, uint, int, void> texParameteri;
    private static delegate* unmanaged<uint, void> depthFunc;
    private static bool looked;

    private static void Look()
    {
        if (looked) return;
        looked = true;
        foreach (string name in new[] { "opengl32.dll", "libGL.so.1", "/System/Library/Frameworks/OpenGL.framework/OpenGL" })
        {
            if (!NativeLibrary.TryLoad(name, out var library)) continue;
            if (NativeLibrary.TryGetExport(library, "glFinish", out var f)) finish = (delegate* unmanaged<void>)f;
            if (NativeLibrary.TryGetExport(library, "glBindTexture", out var b)) bindTexture = (delegate* unmanaged<uint, uint, void>)b;
            if (NativeLibrary.TryGetExport(library, "glTexParameteri", out var t)) texParameteri = (delegate* unmanaged<uint, uint, int, void>)t;
            if (NativeLibrary.TryGetExport(library, "glDepthFunc", out var d)) depthFunc = (delegate* unmanaged<uint, void>)d;
            if (NativeLibrary.TryGetExport(library, "glGetString", out var g)) getString = (delegate* unmanaged<uint, byte*>)g;
            // What came after OpenGL 1.1 the system's library gives out only by name, and only while a window is open
            delegate* unmanaged<byte*, nint> ask = null;
            foreach (string asker in new[] { "wglGetProcAddress", "glXGetProcAddressARB" })
                if (ask == null && NativeLibrary.TryGetExport(library, asker, out var a)) ask = (delegate* unmanaged<byte*, nint>)a;
            nint Find(string call)
            {
                if (NativeLibrary.TryGetExport(library, call, out var direct)) return direct;
                if (ask == null) return 0;
                nint text = Marshal.StringToCoTaskMemUTF8(call);
                nint found = ask((byte*)text);
                Marshal.FreeCoTaskMem(text);
                return found is >= -1 and <= 3 ? 0 : found; // (the numbers Windows gives for "no such call")
            }
            genQueries = (delegate* unmanaged<int, uint*, void>)Find("glGenQueries");
            beginQuery = (delegate* unmanaged<uint, uint, void>)Find("glBeginQuery");
            endQuery = (delegate* unmanaged<uint, void>)Find("glEndQuery");
            queryInt = (delegate* unmanaged<uint, uint, int*, void>)Find("glGetQueryObjectiv");
            queryLong = (delegate* unmanaged<uint, uint, ulong*, void>)Find("glGetQueryObjectui64v");
            break;
        }
    }

    /// <summary>Whether the graphics card can say how long it worked on something (<see cref="BeginTimer"/>).</summary>
    public static bool CanTime
    {
        get
        {
            Look();
            return genQueries != null && beginQuery != null && endQuery != null && queryInt != null && queryLong != null;
        }
    }

    private static uint timer;
    private static bool timing, timed;

    /// <summary>
    /// The card's own clock is started on what it is given from here to <see cref="EndTimer"/>. One timer runs at a
    /// time: nothing is begun, and false returned, while the last one's answer hasn't been read.
    /// </summary>
    public static bool BeginTimer()
    {
        if (!CanTime || timing || timed) return false;
        if (timer == 0) { uint id; genQueries(1, &id); timer = id; }
        beginQuery(TimeElapsed, timer);
        return timing = true;
    }

    /// <summary>Stops the clock <see cref="BeginTimer"/> started (nothing if none runs).</summary>
    public static void EndTimer()
    {
        if (!timing) return;
        endQuery(TimeElapsed);
        timing = false;
        timed = true;
    }

    /// <summary>
    /// The milliseconds the card worked between the two, once it has got that far: null until then. Never waits,
    /// so neither the display's refresh nor whatever else is on the screen is in it.
    /// </summary>
    public static double? ReadTimer()
    {
        if (!timed) return null;
        int ready = 0;
        queryInt(timer, QueryResultAvailable, &ready);
        if (ready == 0) return null;
        ulong nanoseconds = 0;
        queryLong(timer, QueryResult, &nanoseconds);
        timed = false;
        return nanoseconds / 1e6;
    }

    /// <summary>Whether the calls were found on this machine.</summary>
    public static bool Available
    {
        get
        {
            Look();
            return finish != null && bindTexture != null && texParameteri != null;
        }
    }

    /// <summary>Waits until the graphics card has done everything it has been given.</summary>
    public static void Finish()
    {
        Look();
        if (finish != null) finish();
    }

    /// <summary>
    /// The name the driver gives the renderer (a graphics card's, or "llvmpipe" for Mesa's software one), or null
    /// where it can't be asked. Only asked while a window is open.
    /// </summary>
    public static string? Renderer()
    {
        Look();
        if (getString == null) return null;
        byte* name = getString(RendererName);
        return name == null ? null : Marshal.PtrToStringUTF8((nint)name);
    }

    /// <summary>Whether what is drawn next covers whatever lies nearer, its own depth written over it (a hole let into a floor), until it is put back. False where it can't be done.</summary>
    public static bool DrawOverDepth(bool on)
    {
        Look();
        if (depthFunc == null) return false;
        depthFunc(on ? 0x0207u : (uint)Lequal);
        return true;
    }

    /// <summary>Whether only what something nearer hides is drawn next (someone seen through the stone before them), until it is put back. False where it can't be done.</summary>
    public static bool DrawOnlyHidden(bool on)
    {
        Look();
        if (depthFunc == null) return false;
        depthFunc(on ? 0x0204u : (uint)Lequal);
        return true;
    }

    /// <summary>
    /// Makes a depth texture compare instead of return its depth: a shader that samples it as a
    /// <c>sampler2DShadow</c> gets back how much of the four texels round the point lies beyond a depth, filtered
    /// by the card. Returns false where it can't be done.
    /// </summary>
    public static bool CompareDepth(uint textureId)
    {
        if (!Available) return false;
        bindTexture(Texture2D, textureId);
        texParameteri(Texture2D, TextureCompareMode, CompareRefToTexture);
        texParameteri(Texture2D, TextureCompareFunc, Lequal);
        texParameteri(Texture2D, TextureMinFilter, Linear);
        texParameteri(Texture2D, TextureMagFilter, Linear);
        bindTexture(Texture2D, 0);
        return true;
    }
}
