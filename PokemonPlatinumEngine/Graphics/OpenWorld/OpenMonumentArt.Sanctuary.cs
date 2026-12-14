using System;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// The Dacian sanctuary's stones (plan 46 · CP27, Piatra Steagului; style guide, "Open world", "Monuments", "The Dacian
/// sanctuary"): an old sanctuary of the mountains, our own (the spirit of the old sanctuaries, no real site copied), in
/// andesite of one grey: a ring of short posts, the sun laid flat as a disc of rays, and the block the draco banner's
/// tale is carved on. Every stone goes down a little into the ground under its foot, so uneven ground never shows
/// daylight under one.
/// </summary>
internal static partial class OpenMonumentArt
{
    // The sanctuary's andesite (style guide, "The Dacian sanctuary")
    private static readonly Color Andesite = new(118, 116, 112, 255);
    private static readonly Color AndesiteLight = new(156, 152, 146, 255);
    private static readonly Color AndesiteShade = new(84, 82, 80, 255);
    private static readonly Color Lichen = new(138, 150, 104, 255);

    /// <summary>How far a sanctuary stone goes down under its foot.</summary>
    private const float SinkDepth = 0.6f;

    private sealed partial class Mason
    {
        /// <summary>A face of tooled andesite: the stone with a darker rim a texel wide and a few tooling marks, sized to it.</summary>
        private Art AndesiteFace(float wM, float hM) => kit.Face($"mon.s.face.{Tx(wM)}.{Tx(hM)}", Tx(wM), Tx(hM), c =>
        {
            int tw = Tx(wM), th = Tx(hM);
            c.Rect(0, 0, tw, th, Andesite);
            c.HLine(0, 0, tw, AndesiteLight);
            c.HLine(0, th - 1, tw, AndesiteShade);
            c.VLine(0, 0, th, AndesiteShade);
            c.VLine(tw - 1, 0, th, AndesiteShade);
            uint s = (uint)(tw * 131 + th * 7 + 17);
            uint Next() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s; }
            for (int i = 0; i < tw * th / 18; i++)
            {
                int x = 1 + (int)(Next() % (uint)Math.Max(1, tw - 2)), y = 1 + (int)(Next() % (uint)Math.Max(1, th - 2));
                c.SetRaw(x, y, i % 3 == 0 ? AndesiteLight : PixelCanvas.Mix(Andesite, AndesiteShade, 0.5f));
            }
        });

        /// <summary>A stone's top: the andesite a shade lighter, a patch of lichen on it.</summary>
        private Art AndesiteTop() => kit.Face("mon.s.top", 16, 16, c =>
        {
            c.Rect(0, 0, 16, 16, PixelCanvas.Mix(Andesite, AndesiteLight, 0.35f));
            c.HLine(0, 15, 16, AndesiteShade);
            c.VLine(15, 0, 16, AndesiteShade);
            c.Disc(5, 6, 2.2f, Lichen);
            c.SetRaw(9, 4, Lichen);
            c.SetRaw(11, 11, PixelCanvas.Mix(Lichen, Andesite, 0.5f));
        });

        /// <summary>A block of andesite from y0 to y1, sunk into the ground under its foot.</summary>
        private void AndesiteBlock(float x0, float x1, float y0, float y1, float z0, float z1)
        {
            float bottom = y0 > 0.01f ? y0 : -SinkDepth;
            Box(x0, x1, bottom, y1, z0, z1, AndesiteFace(x1 - x0, y1 - bottom), AndesiteFace(z1 - z0, y1 - bottom), AndesiteTop(), White);
        }

        /// <summary>A ring of short posts on the ellipse inside the box, a post every 2.2 m or so, and a low kerb of flat blocks round their foot (0.16 m: stepped over), open on the north where the path comes in.</summary>
        public void StoneCircle()
        {
            float rx = w / 2f - 0.4f, rz = d / 2f - 0.4f;
            // The ellipse's length (Ramanujan's), so the posts stand evenly whatever its shape
            float perimeter = MathF.PI * (3 * (rx + rz) - MathF.Sqrt((3 * rx + rz) * (rx + 3 * rz)));
            int posts = Math.Max(6, (int)MathF.Round(perimeter / 2.2f));
            float post = 0.3f, tall = MathF.Min(1.1f, MathF.Max(0.6f, h));
            for (int i = 0; i < posts; i++)
            {
                float a = MathF.Tau * i / posts;
                float x = MathF.Sin(a) * rx, z = MathF.Cos(a) * rz;
                // Each post a touch taller or shorter than its neighbours, as stones worn by their years
                float lean = ((i * 37) % 5 - 2) * 0.04f;
                AndesiteBlock(x - post, x + post, 0, tall + lean, z - post, z + post);
            }
            // The kerb: flat blocks laid round the posts' foot, a little outside them
            int kerbs = posts * 2;
            for (int i = 0; i < kerbs; i++)
            {
                float a = MathF.Tau * (i + 0.5f) / kerbs;
                // none across the way in on the north (-z), where the forest path arrives
                if (MathF.Abs(a - MathF.PI) < 0.32f) continue;
                float x = MathF.Sin(a) * (rx + 0.45f), z = MathF.Cos(a) * (rz + 0.45f);
                float half = MathF.Min(0.42f, perimeter / kerbs * 0.42f);
                // laid along the ring: its long side along the way round
                var along = Vector2.Normalize(new Vector2(MathF.Cos(a) * rx, -MathF.Sin(a) * rz));
                bool alongX = MathF.Abs(along.X) >= MathF.Abs(along.Y);
                float hx = alongX ? half : 0.22f, hz = alongX ? 0.22f : half;
                AndesiteBlock(x - hx, x + hx, 0, 0.16f, z - hz, z + hz);
            }
        }

        /// <summary>
        /// The sun laid flat: a low round slab over the whole box, a ring of wedge blocks on it pointing out from a round
        /// middle stone (the rays, dark joints between them), the middle stone a little higher.
        /// </summary>
        public void SunDisc()
        {
            float r = MathF.Min(w, d) / 2f - 0.05f;
            const int sides = 20;
            // The slab, sunk into the ground under it
            Drum(0, 0, r, -SinkDepth, 0.16f, sides, _ => AndesiteFace(MathF.Tau * r / sides, 0.16f + SinkDepth));
            Disc(0, 0, r, 0.16f, sides, kit.Face("mon.s.slab", 32, 32, c =>
            {
                c.Rect(0, 0, 32, 32, AndesiteShade);
                c.Disc(15.5f, 15.5f, 15.5f, PixelCanvas.Mix(Andesite, AndesiteShade, 0.4f));
            }), White);
            // The rays: wedges from a ring round the middle out to the rim, a sliver of the slab's dark between each
            const int rays = 12;
            float inner = r * 0.3f, outer = r * 0.96f, low = 0.16f, high = 0.32f;
            float gap = 0.06f;
            var top = AndesiteTop();
            for (int i = 0; i < rays; i++)
            {
                float a0 = MathF.Tau * i / rays + gap / 2f, a1 = MathF.Tau * (i + 1) / rays - gap / 2f;
                Vector3 P(float a, float rr, float y) => new(MathF.Sin(a) * rr, y, MathF.Cos(a) * rr);
                // The top, tilted a hair down to the rim so each wedge catches the light its own way
                var t0 = P(a0, inner, high); var t1 = P(a1, inner, high);
                var t2 = P(a1, outer, high - 0.04f); var t3 = P(a0, outer, high - 0.04f);
                Q(t1, t0, t3, t2, top, White, Vector3.UnitY);
                // The outer face, the two sides and the inner face
                var outerFace = AndesiteFace(outer * (a1 - a0), high - low);
                float am = (a0 + a1) / 2f;
                Q(P(a0, outer, low), P(a1, outer, low), t2, t3, outerFace, White, Vector3.Normalize(new Vector3(MathF.Sin(am), 0, MathF.Cos(am))));
                var sideFace = AndesiteFace(outer - inner, high - low);
                Q(P(a0, inner, low), P(a0, outer, low), t3, t0, sideFace, PixelCanvas.Shadow(White, 0.15f), Vector3.Normalize(new Vector3(-MathF.Cos(a0), 0, MathF.Sin(a0))));
                Q(P(a1, outer, low), P(a1, inner, low), t1, t2, sideFace, PixelCanvas.Shadow(White, 0.15f), Vector3.Normalize(new Vector3(MathF.Cos(a1), 0, -MathF.Sin(a1))));
            }
            // The middle stone, a round boss standing over the rays
            float mid = r * 0.24f;
            Drum(0, 0, mid, 0.16f, 0.38f, 12, _ => AndesiteFace(MathF.Tau * mid / 12, 0.22f));
            Disc(0, 0, mid, 0.38f, 12, kit.Face("mon.s.boss", 16, 16, c =>
            {
                c.Rect(0, 0, 16, 16, PixelCanvas.Mix(Andesite, AndesiteLight, 0.4f));
                c.Disc(7.5f, 7.5f, 4.5f, Andesite);
                c.Disc(7.5f, 7.5f, 2f, AndesiteShade);
            }), White);
        }

        /// <summary>A low block, its front carved with the draco banner (a wolf's head on a serpent's coils) and a spiral beside it.</summary>
        public void CarvedBlock()
        {
            float hw = w / 2f - 0.05f, hd = d / 2f - 0.05f, tall = MathF.Min(0.9f, MathF.Max(0.5f, h));
            var side = AndesiteFace(hd * 2, tall + SinkDepth);
            Box(-hw, hw, -SinkDepth, tall, -hd, hd, CarvedArt(hw * 2, tall + SinkDepth), side, AndesiteTop(), White, back: AndesiteFace(hw * 2, tall + SinkDepth));
        }

        /// <summary>The carved front: the stone's own face with the banner and a spiral cut a texel deep in its shade, above the ground's line.</summary>
        private Art CarvedArt(float wM, float hM) => kit.Face($"mon.s.carved.{Tx(wM)}.{Tx(hM)}", Tx(wM), Tx(hM), c =>
        {
            int tw = Tx(wM), th = Tx(hM);
            c.Rect(0, 0, tw, th, Andesite);
            c.HLine(0, 0, tw, AndesiteLight);
            c.VLine(0, 0, th, AndesiteShade);
            c.VLine(tw - 1, 0, th, AndesiteShade);
            // The carving stands in the part above ground: the top (tall / (tall + sink)) of the face
            int above = (int)(th * (1f - SinkDepth / hM));
            int cy = above / 2 + 1;
            // The wolf's head, open-mouthed, at the left
            int hx = Math.Max(6, tw / 5);
            c.FlatEllipse(hx, cy, 3.5f, 3f, AndesiteShade);
            c.FlatTri(hx - 2, cy - 2, hx - 1, cy - 6, hx + 1, cy - 2, AndesiteShade);
            c.FlatTri(hx + 1, cy - 2, hx + 3, cy - 6, hx + 3, cy - 1, AndesiteShade);
            c.FlatTri(hx - 3, cy, hx - 7, cy - 1, hx - 3, cy + 2, AndesiteShade);
            c.SetRaw(hx, cy - 1, AndesiteLight);
            // The serpent's cloth body trailing from it in two coils
            for (int x = hx + 3; x < tw * 3 / 5; x++)
            {
                int y = cy + (int)MathF.Round(MathF.Sin((x - hx) * 0.45f) * 2.5f);
                c.SetRaw(x, y, AndesiteShade);
                c.SetRaw(x, y + 1, AndesiteShade);
            }
            // The spiral, at the right
            float sx = tw * 0.8f, sy = cy;
            for (float t = 0; t < 14f; t += 0.08f)
            {
                float rr = 0.35f * t;
                c.SetRaw((int)MathF.Round(sx + MathF.Cos(t) * rr), (int)MathF.Round(sy + MathF.Sin(t) * rr), AndesiteShade);
            }
            c.HLine(0, th - 1, tw, AndesiteShade);
        });
    }
}
