using System;
using System.Collections.Generic;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>A rectangle of painted art inside an <see cref="ArtSheet"/>, in texels.</summary>
internal readonly record struct Art(int X, int Y, int Width, int Height);

/// <summary>
/// One texture holding every painted face of a map's buildings and props, so they all draw in one batch. Each
/// face is painted at its exact size (32 texels per tile) into its own canvas and packed on shelves, with a
/// one-texel border repeated around it so neighbouring faces never bleed in. No GPU calls: the map scene uploads
/// <see cref="ToCanvas"/> once everything is painted, and tests can read it.
/// </summary>
internal sealed class ArtSheet
{
    public const int Width = 2048;

    /// <summary>Alpha of a texel that is lit from inside after dark and stays lit all night (lamps, shops, signs).</summary>
    public const byte PublicLight = 204;

    /// <summary>Alpha of a texel that is smooth and catches the light (enamel, steel, a glazed roof) where the open world draws it: opaque everywhere else.</summary>
    public const byte Sheen = 246;

    /// <summary>What gives a light of its own colour at every hour (a charged stone's crystal, a salt lamp), in the open world alone.</summary>
    public const byte OwnLight = 229;

    /// <summary>Alpha of a texel lit in the evening but dark late at night (the windows of homes).</summary>
    public const byte HomeLight = 153;

    private readonly List<(string Key, Art Region, PixelCanvas Canvas)> faces = new();
    private readonly List<(string Key, Art Region, PixelCanvas[] Frames, float Rate)> moving = new();
    private readonly Dictionary<string, Art> byKey = new();
    private int shelfY, shelfHeight, cursorX;

    public int Height => Math.Max(4, shelfY + shelfHeight);

    /// <summary>How many of its own texels the sheet lays down for one it is asked for: 1, or 4 in a room that is stood in, where whatever was painted at the field's size is drawn again with rounded outlines (<see cref="FineArt"/>).</summary>
    public int FineBy { get; init; } = 1;

    /// <summary>The sheet's width in the texels it is asked for.</summary>
    public int Span { get; init; } = Width;

    /// <summary>Every painted face with its key, in the order they were painted.</summary>
    public IEnumerable<(string Key, PixelCanvas Canvas)> Faces
    {
        get { foreach (var (key, _, canvas) in faces) yield return (key, canvas); }
    }

    /// <summary>
    /// The face called <paramref name="key"/>, painted on first use into a transparent canvas of the given size.
    /// Asking again for the same key returns the same art without painting.
    /// </summary>
    public Art Paint(string key, int width, int height, Action<PixelCanvas> paint)
    {
        if (byKey.TryGetValue(key, out var found)) return found;
        if (width < 1 || height < 1 || width + 2 > Span)
            throw new ArgumentException($"Art '{key}' is {width}x{height}; a face must be 1 to {Span - 2} texels wide.");

        var canvas = new PixelCanvas(width, height);
        paint(canvas);
        return Place(key, width, height, canvas);
    }

    /// <summary>
    /// A face painted at the sheet's own fineness: <paramref name="width"/> and <paramref name="height"/> are what the sheet
    /// lays down (both a multiple of four), a quarter of it what it is known by. On a plain sheet it is a face like any other.
    /// </summary>
    public Art PaintAt(string key, int width, int height, Action<PixelCanvas> paint)
    {
        if (byKey.TryGetValue(key, out var found)) return found;
        if (width % 4 != 0 || height % 4 != 0) throw new ArgumentException($"Art '{key}' is {width}x{height}; a fine face's sides are multiples of four.");
        var canvas = new PixelCanvas(width, height);
        paint(canvas);
        return LayFine(key, canvas);
    }

    /// <summary>A fine face painted already, by whoever keeps it for more than one sheet: it is read from here on, never written.</summary>
    public Art LayFine(string key, PixelCanvas canvas)
    {
        if (byKey.TryGetValue(key, out var found)) return found;
        int width = canvas.Width, height = canvas.Height;
        if (width % 4 != 0 || height % 4 != 0) throw new ArgumentException($"Art '{key}' is {width}x{height}; a fine face's sides are multiples of four.");
        if (FineBy == 4) return Place(key, width / 4, height / 4, canvas);
        return Place(key, width, height, canvas);
    }

    private Art Place(string key, int width, int height, PixelCanvas canvas)
    {
        if (cursorX + width + 2 > Span)
        {
            shelfY += shelfHeight;
            shelfHeight = 0;
            cursorX = 0;
        }
        var art = new Art(cursorX + 1, shelfY + 1, width, height);
        cursorX += width + 2;
        shelfHeight = Math.Max(shelfHeight, height + 2);
        faces.Add((key, art, canvas));
        byKey[key] = art;
        return art;
    }

    private readonly Dictionary<string, int> fineByKey = new();
    private readonly List<FineFace> fine = new();

    /// <summary>
    /// The façade called <paramref name="key"/> as its pieces (<see cref="BuildingArt.InRelief"/>), or its picture where
    /// it has none. A façade's art is no place in the sheet: its x is under nought and says which it is
    /// (<see cref="FineOf"/>), so a part of it is asked for as of any art.
    /// </summary>
    public Art PaintFine(string key, int width, int height, Action<PixelCanvas> paint)
    {
        if (fineByKey.TryGetValue(key, out int found)) return new Art(-1 - found, 0, width, height);
        if (byKey.TryGetValue(key, out var plain)) return plain;
        var (painted, pieces) = BuildingArt.InRelief(width, height, paint);
        if (pieces.Count == 0)
            return Paint(key, width, height, c => { for (int y = 0; y < height; y++) for (int x = 0; x < width; x++) c.SetRaw(x, y, painted.Get(x, y)); });
        Art? art = null;
        var finer = FineFacade.Finer(painted);
        if (finer is { } f)
            art = Paint(key + ".painted", f.Canvas.Width, f.Canvas.Height, c => { for (int y = 0; y < c.Height; y++) for (int x = 0; x < c.Width; x++) c.SetRaw(x, y, f.Canvas.Get(x, y)); });
        fine.Add(new FineFace(width, height, pieces, art, finer?.X ?? 0, finer?.Y ?? 0, finer?.W ?? 0, finer?.H ?? 0));
        fineByKey[key] = fine.Count - 1;
        return new Art(-fine.Count, 0, width, height);
    }

    /// <summary>The façade an art stands for, or null for a picture of the sheet.</summary>
    public FineFace? FineOf(Art art) => art.X < 0 ? fine[-1 - art.X] : null;

    /// <summary>The faces that move: each with all its frames (the first is what the sheet holds) and how many it shows a second.</summary>
    public IReadOnlyList<(string Key, Art Region, PixelCanvas[] Frames, float Rate)> Moving => moving;

    /// <summary>
    /// A face that moves (a fountain's water, a turbine's blades): painted on first use in
    /// <paramref name="frames"/> frames of the same size, <paramref name="rate"/> of them shown a second. The
    /// sheet holds the first; whoever uploads the sheet redraws the face's rectangle with the others in turn.
    /// </summary>
    public Art PaintFrames(string key, int width, int height, int frames, float rate, Action<PixelCanvas, int> paint)
    {
        if (byKey.TryGetValue(key, out var found)) return found;
        var canvases = new PixelCanvas[frames];
        for (int f = 0; f < frames; f++)
        {
            canvases[f] = new PixelCanvas(width, height);
            paint(canvases[f], f);
        }
        var art = Paint(key, width, height, c =>
        {
            for (int y = 0; y < height; y++)
                for (int x = 0; x < width; x++)
                    c.SetRaw(x, y, canvases[0].Get(x, y));
        });
        moving.Add((key, art, canvases, rate));
        return art;
    }

    /// <summary>
    /// A face that is held (plan 09 · L12: a machine's tray, a PC's screen): painted on first use in
    /// <paramref name="frames"/> frames of the same size, of which none follows another by the clock. The sheet holds
    /// the first; whoever uploads the sheet redraws the face's rectangle with the frame it is told to hold
    /// (<see cref="MapScene.Hold"/>). It is a moving face of no rate.
    /// </summary>
    public Art PaintFrames(string key, int width, int height, int frames, Action<PixelCanvas, int> paint) =>
        PaintFrames(key, width, height, frames, 0f, paint);

    /// <summary>The whole sheet: every face in its place, its edge texels repeated once all round.</summary>
    public PixelCanvas ToCanvas()
    {
        if (FineBy > 1)
        {
            var big = new PixelCanvas(Span * FineBy, Height * FineBy);
            System.Threading.Tasks.Parallel.ForEach(faces, face =>
            {
                var (_, r, c) = face;
                if (c.Width == r.Width) c = FineArt.Upscale(c, FineBy);
                for (int y = -FineBy; y < c.Height + FineBy; y++)
                    for (int x = -FineBy; x < c.Width + FineBy; x++)
                        big.SetRaw(r.X * FineBy + x, r.Y * FineBy + y, c.Get(Math.Clamp(x, 0, c.Width - 1), Math.Clamp(y, 0, c.Height - 1)));
            });
            return big;
        }
        var sheet = new PixelCanvas(Width, Height);
        foreach (var (_, r, c) in faces)
            for (int y = -1; y <= r.Height; y++)
                for (int x = -1; x <= r.Width; x++)
                    sheet.SetRaw(r.X + x, r.Y + y, c.Get(Math.Clamp(x, 0, r.Width - 1), Math.Clamp(y, 0, r.Height - 1)));
        return sheet;
    }
}
