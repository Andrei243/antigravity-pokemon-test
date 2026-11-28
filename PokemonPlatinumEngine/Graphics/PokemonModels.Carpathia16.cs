using System;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

// Carpathia, batch 16 (plan 46 · CP12b): the second half of the Tale Forms, "<Species>-Tale" (Data/tales.json's "forms";
// docs/plans/decisions/CP-story-chapters.md, section 5, from tale 7's third to tale 12, and decision 21's Nazdravan's and
// Maiastra's). Built as batch 15's are (PokemonModels.Carpathia15.cs, whose helpers this half shares: the species' own
// sculpt taken whole, what is added set on its own surface and given the bone of its nearest shape), but each is given a
// mass of its own that changes its outline from the board's camera, not only its colours: Mumapadura's crown of boughs,
// the eclipse's dark sun behind Lunacolac's head and Liliacon's wings, Strigoion's cape spread like a bat's wings, the
// Zmeu's sun grown huge behind Solzmeu and a ring of sun fire round Zburator, the Miorița's arch of star candles over
// Mioritar, the bridal crown of sun and moon over Turcanica's horns and pipes rising from Nailar's wings, the storm cloud
// and its lightning on Furtunaur's back and over Stimalaur's crown, the Draco's crest of spear points and flags on
// Stindrac, the war banner on Lupodac's back and the war plume on Acviltor's helm, Nazdravan's wings raised in white fire
// and Maiastra's train of midsummer gold fanned behind her. The designs are ours and the user's to approve.
internal static partial class PokemonModels
{
    private static string[] CarpathiaNames16() => TaleForms.Names16;

    private static PokeBuilder? CreateCarpathia16(string species) => TaleForms.Make16(species);

    private static partial class TaleForms
    {
        public static readonly string[] Names16 =
        {
            "Mumapadura-Tale", "Lunacolac-Tale", "Strigoion-Tale", "Liliacon-Tale", "Solzmeu-Tale", "Zburator-Tale",
            "Mioritar-Tale", "Turcanica-Tale", "Nailar-Tale", "Furtunaur-Tale", "Stimalaur-Tale", "Stindrac-Tale",
            "Lupodac-Tale", "Acviltor-Tale", "Nazdravan-Tale", "Maiastra-Tale"
        };

        /// <summary>The sculpt of one of the second half's Tale Forms by its name in capitals, null for any other.</summary>
        public static PokeBuilder? Make16(string form)
        {
            var b = form switch
            {
                "MUMAPADURA-TALE" => MumapaduraTale(),
                "LUNACOLAC-TALE" => LunacolacTale(),
                "STRIGOION-TALE" => StrigoionTale(),
                "LILIACON-TALE" => LiliaconTale(),
                "SOLZMEU-TALE" => SolzmeuTale(),
                "ZBURATOR-TALE" => ZburatorTale(),
                "MIORITAR-TALE" => MioritarTale(),
                "TURCANICA-TALE" => TurcanicaTale(),
                "NAILAR-TALE" => NailarTale(),
                "FURTUNAUR-TALE" => FurtunaurTale(),
                "STIMALAUR-TALE" => StimalaurTale(),
                "STINDRAC-TALE" => StindracTale(),
                "LUPODAC-TALE" => LupodacTale(),
                "ACVILTOR-TALE" => AcviltorTale(),
                "NAZDRAVAN-TALE" => NazdravanTale(),
                "MAIASTRA-TALE" => MaiastraTale(),
                _ => null
            };
            return b == null ? null : Done(b);
        }

        // ------------------------------------------------------------------ the second half's colours

        private static readonly Color OldBark = Rgb(70, 54, 40);
        private static readonly Color EclipseDark = Rgb(16, 12, 26);
        private static readonly Color Corona = Rgb(255, 230, 170);
        private static readonly Color CoronaPale = Rgb(250, 246, 230);
        private static readonly Color BloodMoon = Rgb(214, 64, 56);
        private static readonly Color SunFire = Rgb(255, 168, 52);
        private static readonly Color Fir = Rgb(52, 92, 60);
        private static readonly Color Candle = Rgb(255, 214, 110);
        private static readonly Color Silver = Rgb(222, 228, 244);
        private static readonly Color StormDark = Rgb(72, 76, 96);
        private static readonly Color StormPale = Rgb(112, 118, 138);
        private static readonly Color Lightning = Rgb(196, 236, 255);
        private static readonly Color WarRed = Rgb(196, 36, 42);
        private static readonly Color WarGold = Rgb(234, 186, 66);
        private static readonly Color WarBronze = Rgb(196, 134, 64);

        // ------------------------------------------------------------------ what the second half's tales lay on a body

        /// <summary>A dark sun of the eclipse: a black disc facing the front, a ring of light round it and rays of the corona.</summary>
        private static void Eclipse(PokeBuilder b, Vector3 c, float r, int rays, float longRay, float shortRay)
        {
            b.Ell(Body, c, V(r, r, 0.024f), EclipseDark, mat: Shell, blend: 0.01f);
            b.Torus(Body, c, r, r * 0.12f, Corona, V(90f, 0, 0), mat: Glow, blend: 0.006f);
            for (int i = 0; i < rays; i++)
            {
                float a = (i + 0.5f) * MathF.Tau / rays;
                var dir = V(MathF.Cos(a), MathF.Sin(a), 0);
                float len = i % 2 == 0 ? longRay : shortRay;
                Blade(b, Body, c + dir * (r * 0.92f), c + dir * (r + len), r * 0.28f, i % 2 == 0 ? Corona : CoronaPale, V(0, 0, 1f), 0.3f, Glow);
            }
        }

        /// <summary>A bolt of lightning from <paramref name="from"/>, zigzagging through the given steps, thinning as it goes.</summary>
        private static void Bolt(PokeBuilder b, int bone, Vector3 from, float r, params Vector3[] steps)
        {
            var at = from;
            for (int i = 0; i < steps.Length; i++)
            {
                var next = at + steps[i];
                float ra = r * (1f - 0.22f * i), rb = r * (1f - 0.22f * (i + 1));
                b.Limb(bone, at, next, ra, MathF.Max(rb, r * 0.3f), Lightning, Glow, 0.004f);
                at = next;
            }
        }

        // ------------------------------------------------------------------ 7 · Muma Pădurii's forest closing

        /// <summary>Mumapadura as the forest closes round her: bare boughs grown up out of her hump into a crown of branches, moss hanging from them, foxfire at their ends.</summary>
        private static PokeBuilder MumapaduraTale()
        {
            var b = Take(C13Mumapadura(), "Mumapadura-Tale");
            Swap(b, (Rgb(104, 138, 66), DeepMoss), (Rgb(136, 162, 86), Rgb(92, 128, 58)), (Rgb(112, 86, 62), Rgb(88, 68, 50)), (Rgb(80, 60, 44), Rgb(58, 44, 34)));
            foreach (var (x, z, mid, tip) in new[]
                     {
                         (-0.08f, -0.08f, V(-0.08f, 0.13f, -0.02f), V(-0.2f, 0.26f, -0.08f)),
                         (0.08f, -0.08f, V(0.08f, 0.13f, -0.02f), V(0.2f, 0.26f, -0.08f)),
                         (0f, -0.15f, V(0f, 0.15f, -0.06f), V(0.02f, 0.3f, -0.14f)),
                         (-0.12f, 0.0f, V(-0.12f, 0.07f, 0.03f), V(-0.27f, 0.14f, 0.04f)),
                         (0.12f, 0.0f, V(0.12f, 0.07f, 0.03f), V(0.27f, 0.14f, 0.04f)),
                     })
            {
                var root = Snap(b, V(0, 0.92f, -0.04f) + V(x, 0, z), 0.035f);
                var bough = Smooth(3, root, root + mid, root + tip);
                b.Tube(Body, bough, 0.034f, 0.012f, OldBark, Leaf, 0.012f);
                // Twigs off the bough, moss hanging from it, foxfire at its end
                var fork = bough[bough.Length * 2 / 3];
                var side = Vector3.Normalize(V(tip.X == 0 ? 1f : MathF.Sign(tip.X), 0.4f, -0.3f));
                b.Spike(Body, fork, fork + side * 0.09f + V(0, 0.06f, 0), 0.012f, OldBark, mat: Leaf, blend: 0.006f);
                b.Spike(Body, bough[bough.Length / 3], bough[bough.Length / 3] - V(0, 0.09f, 0), 0.02f, DeepMoss, 0.6f, Leaf, 0.008f);
                b.Ell(Body, root + tip, V(0.028f, 0.02f, 0.028f), Foxfire, mat: Glow, blend: 0.008f);
            }
            return b;
        }

        // ------------------------------------------------------------------ 8 · the Vârcolac's eclipse

        /// <summary>Lunacolac swallowing the moon: the sun gone dark behind its head in a ring of corona, the crescent in its jaws a blood moon, its coat and mane night-black.</summary>
        private static PokeBuilder LunacolacTale()
        {
            var b = Take(Carpathia12Sculpts.Lunacolac(), "Lunacolac-Tale");
            var d = Moved(b, V(0, 0.95f, 0.4f));
            Swap(b, (Rgb(48, 56, 100), Rgb(34, 36, 70)), (Rgb(30, 34, 70), Rgb(16, 16, 34)), (Rgb(226, 232, 248), BloodMoon));
            // The eclipse behind its head, held up out of its mane
            var ec = V(0, 1.32f, 0.3f) + d;
            b.Limb(Body, V(0, 0.98f, 0.36f) + d, ec, 0.07f, 0.05f, Rgb(16, 16, 34), blend: 0.02f);
            Eclipse(b, ec, 0.21f, 16, 0.1f, 0.05f);
            return b;
        }

        /// <summary>Strigoion in the eclipse: its homespun cloak spread wide from its shoulders like a bat's wings, a high collar behind its head, its mist gone violet.</summary>
        private static PokeBuilder StrigoionTale()
        {
            var b = Take(Strigoion(), "Strigoion-Tale");
            var d = Moved(b, V(0, 0.86f, 0));
            var cape = Rgb(34, 26, 40);
            var lining = Rgb(128, 30, 64);
            Swap(b, (Rgb(60, 58, 64), cape), (Rgb(92, 84, 78), Rgb(110, 40, 70)), (Rgb(140, 142, 152), Rgb(104, 76, 130)));
            PokeBuilder.Both(s =>
            {
                var shoulder = V(0.09f * s, 0.8f, -0.05f) + d;
                foreach (var (x, y, w) in new[] { (0.44f, 1.02f, 0.1f), (0.5f, 0.8f, 0.12f), (0.45f, 0.58f, 0.11f), (0.34f, 0.42f, 0.09f) })
                {
                    var tip = V(x * s, y, -0.12f) + d;
                    Frond(b, Body, shoulder, tip, w, cape, V(0, 0, 1f), 0.16f);
                    Frond(b, Body, shoulder + V(0, 0, 0.012f), Vector3.Lerp(shoulder, tip, 0.8f) + V(0, 0, 0.012f), w * 0.6f, lining, V(0, 0, 1f), 0.14f);
                }
                // The high collar behind its head
                b.Spike(Body, V(0.08f * s, 0.82f, -0.05f) + d, V(0.17f * s, 1.1f, -0.1f) + d, 0.045f, cape, 0.35f, blend: 0.015f);
            });
            return Lift(b);
        }

        /// <summary>Liliacon in the eclipse: a dark sun behind it between its wings, its wings gone blood-black and the insides of its ears red.</summary>
        private static PokeBuilder LiliaconTale()
        {
            var b = Take(Liliacon(), "Liliacon-Tale");
            var d = Moved(b, V(0, 0.56f, 0.02f));
            Swap(b, (Rgb(116, 72, 150), Rgb(72, 22, 42)), (Rgb(186, 150, 236), Rgb(236, 96, 84)), (Rgb(150, 110, 210), Rgb(200, 60, 60)));
            Eclipse(b, V(0, 0.6f, -0.085f) + d, 0.25f, 14, 0.07f, 0.04f);
            return Lift(b);
        }

        // ------------------------------------------------------------------ 9 · the Zmeu's sun that cannot set

        /// <summary>Solzmeu holding the sun up: the stolen sun gone white-hot and grown into a great wheel of long rays, its wings and the flames of its mane blazing.</summary>
        private static PokeBuilder SolzmeuTale()
        {
            var b = Take(Carpathia12Sculpts.Solzmeu(), "Solzmeu-Tale");
            var d = Moved(b, V(0, 1.27f, 0.04f));
            Swap(b, (Rgb(255, 222, 112), WhiteHot), (Rgb(146, 88, 42), Rgb(214, 96, 36)), (Rgb(176, 120, 56), Rgb(198, 138, 58)));
            C14Material(b, Rgb(214, 96, 36), Glow);
            var sc = V(0, 1.36f, -0.13f) + d;
            for (int i = 0; i < 14; i++)
            {
                float a = (i + 0.5f) / 14f * MathF.Tau;
                var dir = V(MathF.Cos(a), MathF.Sin(a), 0);
                Blade(b, Body, sc + dir * 0.29f, sc + dir * (i % 2 == 0 ? 0.6f : 0.52f), 0.075f, i % 2 == 0 ? SunFire : Rgb(255, 214, 96), V(0, 0, 1f), 0.3f, Glow);
            }
            b.Torus(Body, sc, 0.44f, 0.018f, Rgb(255, 214, 96), V(90f, 0, 0), mat: Glow, blend: 0.006f);
            return b;
        }

        /// <summary>Zburator as the sun that cannot set: a ring of sun fire round it, flames running round the ring, its coal gone to glowing embers.</summary>
        private static PokeBuilder ZburatorTale()
        {
            var b = Take(Zburator(), "Zburator-Tale");
            var d = Moved(b, V(0, 0.62f, 0.1f));
            Swap(b, (Rgb(56, 42, 40), Rgb(118, 42, 30)), (Rgb(252, 200, 70), Rgb(255, 236, 170)));
            var c = V(0, 0.6f, -0.05f) + d;
            const float R = 0.42f;
            b.Torus(Body, c, R, 0.03f, SunFire, V(90f, 0, 0), mat: Glow, blend: 0.006f);
            for (int i = 0; i < 12; i++)
            {
                float a = (i + 0.25f) * MathF.Tau / 12f;
                var dir = V(MathF.Cos(a), MathF.Sin(a), 0);
                FlameTongue(b, Body, c + dir * R, c + dir * (R + 0.09f) + V(0, 0.03f, -0.02f), 0.032f, SunFire, Rgb(255, 236, 170));
            }
            return Lift(b);
        }

        // ------------------------------------------------------------------ 10 · the Miorița's lament

        /// <summary>Mioritar at the shepherd's wedding with death: an arch of fir over its back with the stars for candles, its grey cords gone to a mourner's black.</summary>
        private static PokeBuilder MioritarTale()
        {
            var b = Take(Mioritar(), "Mioritar-Tale");
            Swap(b, (Rgb(168, 164, 160), Rgb(62, 54, 70)), (Rgb(232, 226, 212), Rgb(222, 216, 226)));
            // The arch stands across its back from flank to flank, so it is seen whole from before it
            var spine = Top(b, 0, -0.06f, 0.03f);
            var left = Snap(b, spine + V(-0.19f, -0.1f, 0), 0.02f);
            var right = Snap(b, spine + V(0.19f, -0.1f, 0), 0.02f);
            var arch = Smooth(3, left, left + V(-0.03f, 0.14f, 0), spine + V(0, 0.22f, 0), right + V(0.03f, 0.14f, 0), right);
            b.Tube(Body, arch, 0.03f, 0.03f, Fir, Leaf, 0.012f);
            for (int i = 2; i < arch.Length - 2; i += 2)
            {
                var p = arch[i];
                // Fir needles out to both sides, and a star of a candle standing on the arch
                PokeBuilder.Both(s => b.Spike(Body, p, p + V(0, -0.02f, 0.05f * s), 0.014f, Fir, 0.5f, Leaf, 0.006f));
                b.Limb(Body, p, p + V(0, 0.06f, 0), 0.012f, 0.011f, Rgb(240, 232, 208), blend: 0.006f);
                b.Ell(Body, p + V(0, 0.085f, 0), V(0.026f, 0.034f, 0.026f), Candle, mat: Glow, blend: 0.006f);
            }
            return b;
        }

        /// <summary>Turcanica as the bride of the lament: a bridal crown over her horns, the sun at one end and the moon at the other with a garland of flowers between, her fleece gone dusk-rose.</summary>
        private static PokeBuilder TurcanicaTale()
        {
            var b = Take(Turcanica(), "Turcanica-Tale");
            var d = Moved(b, V(0, 0.6f, 0.27f));
            Swap(b, (Carp2Wool, Rgb(236, 212, 222)), (Carp2WoolShade, Rgb(214, 186, 202)));
            var c = V(0, 0.8f, 0.3f) + d;
            const float R = 0.17f;
            var arc = new Vector3[11];
            for (int i = 0; i < arc.Length; i++)
            {
                float a = MathF.PI * i / (arc.Length - 1);
                arc[i] = c + V(MathF.Cos(a) * R, MathF.Sin(a) * R, 0);
            }
            b.Tube(Body, arc, 0.022f, 0.022f, Fir, Leaf, 0.008f);
            for (int i = 1; i < arc.Length - 1; i++)
                b.Ell(Body, arc[i] + V(0, 0, 0.018f), V(0.024f, 0.024f, 0.02f), i % 2 == 0 ? Rgb(250, 246, 236) : WarRed, mat: Glow, blend: 0.006f);
            // Each end of the crown on the head
            foreach (float s in new[] { -1f, 1f })
                b.Limb(Body, c + V(R * s, 0, 0), V(0.05f * s, 0.8f, 0.33f) + d, 0.02f, 0.02f, Fir, Leaf, 0.01f);
            // The sun at one end, the moon at the other
            var sun = c + V(-R, 0.02f, 0.01f);
            b.Ell(Body, sun, V(0.05f, 0.05f, 0.022f), Coin, mat: Glow, blend: 0.006f);
            for (int i = 0; i < 8; i++)
            {
                float a = i * MathF.Tau / 8f;
                Blade(b, Body, sun + V(MathF.Cos(a), MathF.Sin(a), 0) * 0.045f, sun + V(MathF.Cos(a), MathF.Sin(a), 0) * 0.085f, 0.02f, Coin, V(0, 0, 1f), 0.3f, Glow);
            }
            var moon = c + V(R, 0.02f, 0.01f);
            b.Ell(Body, moon, V(0.055f, 0.055f, 0.022f), Silver, mat: Glow, blend: 0.006f);
            b.Ell(Body, moon + V(0.022f, 0.012f, 0.012f), V(0.04f, 0.04f, 0.016f), Rgb(150, 156, 184), blend: 0.004f);
            return b;
        }

        /// <summary>Nailar playing the lament: a second row of pipes risen above each wing like an organ's, notes of light on their tops, its leaves gone the grey-green of mourning.</summary>
        private static PokeBuilder NailarTale()
        {
            var b = Take(C10Nailar(), "Nailar-Tale");
            Swap(b, (Rgb(84, 150, 66), Rgb(80, 104, 90)));
            var gold = Rgb(204, 150, 74);
            var note = Rgb(206, 176, 240);
            PokeBuilder.Both(s =>
            {
                int wing = BoneOf(b, s < 0 ? "wingL" : "wingR");
                var shoulder = V(0.08f * s, 0.68f, -0.02f);
                var end = V(0.52f * s, 0.8f, -0.06f);
                for (int i = 0; i < 7; i++)
                {
                    float t = 0.14f + i * 0.13f;
                    var at = Vector3.Lerp(shoulder, end, t);
                    float len = 0.12f + 0.22f * t;
                    b.Limb(wing, at, at + V(0, len, -0.01f), 0.022f, 0.02f, i % 2 == 0 ? gold : PixelCanvas.Light1(gold, 0.12f), Leaf, 0.004f);
                    b.Ell(wing, at + V(0, len + 0.02f, -0.01f), V(0.026f, 0.026f, 0.026f), note, mat: Glow, blend: 0.004f);
                }
            });
            return b;
        }

        // ------------------------------------------------------------------ 11 · the Solomonar's storm

        /// <summary>Furtunaur bearing the storm: a thundercloud riding on its back between its wings, lightning standing up out of it, its scales gone storm-dark.</summary>
        private static PokeBuilder FurtunaurTale()
        {
            var b = Take(C13Furtunaur(), "Furtunaur-Tale");
            var d = Moved(b, V(0, 0.6f, 0.16f));
            Swap(b, (Rgb(84, 92, 110), Rgb(58, 64, 84)), (Rgb(128, 138, 160), Rgb(196, 200, 214)));
            var cloud = new[] { V(-0.12f, 0.7f, -0.08f), V(0f, 0.76f, -0.03f), V(0.12f, 0.7f, -0.08f), V(0.05f, 0.74f, -0.18f), V(-0.07f, 0.74f, -0.2f) };
            for (int i = 0; i < cloud.Length; i++) cloud[i] += d;
            C13Cloud(b, Body, cloud, 0.11f, 0.13f, Rgb(168, 174, 194), Rgb(208, 212, 226));
            Bolt(b, Body, cloud[1] + V(0, 0.04f, 0), 0.034f, V(0.05f, 0.1f, 0), V(-0.06f, 0.08f, 0.01f), V(0.04f, 0.1f, 0));
            Bolt(b, Body, cloud[3] + V(0, 0.05f, 0), 0.03f, V(-0.04f, 0.08f, 0), V(0.05f, 0.07f, 0), V(-0.03f, 0.08f, 0));
            Bolt(b, Body, cloud[0] + V(0, 0.04f, 0), 0.028f, V(-0.05f, 0.07f, 0), V(0.03f, 0.07f, 0));
            return Lift(b);
        }

        /// <summary>Stimalaur raising the storm over the lake: a thundercloud over its crown of horns, lightning falling from it, a cloud at its tail's fin, its blue gone storm-slate and its fins crackling.</summary>
        private static PokeBuilder StimalaurTale()
        {
            var b = Take(C10LakeDragon(true), "Stimalaur-Tale");
            var blue = Rgb(40, 104, 120);
            var slate = Rgb(52, 66, 96);
            Swap(b, (blue, slate), (PixelCanvas.Shadow(blue, 0.12f), PixelCanvas.Shadow(slate, 0.12f)), (Rgb(128, 214, 212), Rgb(170, 226, 255)));
            C14Material(b, Rgb(170, 226, 255), Glow);
            int head = BoneOf(b, "head");
            var crown = new[] { V(-0.13f, 1.12f, 0.2f), V(-0.05f, 1.18f, 0.17f), V(0.05f, 1.18f, 0.17f), V(0.13f, 1.12f, 0.2f) };
            C13Cloud(b, head, crown, 0.065f, 0.065f, StormDark, StormPale);
            Bolt(b, head, crown[3] + V(0.02f, -0.03f, 0), 0.02f, V(0.06f, -0.08f, 0.01f), V(-0.04f, -0.07f, 0.01f), V(0.05f, -0.07f, 0));
            Bolt(b, head, crown[0] + V(-0.02f, -0.03f, 0), 0.02f, V(-0.06f, -0.08f, 0.01f), V(0.04f, -0.07f, 0.01f), V(-0.05f, -0.07f, 0));
            int tail = BoneOf(b, "tail");
            var tip = V(0.03f, 0.78f, -0.84f);
            C13Cloud(b, tail, new[] { tip + V(-0.04f, 0.0f, 0.02f), tip + V(0.03f, 0.06f, -0.02f), tip + V(0.0f, 0.02f, -0.08f) }, 0.065f, 0.07f, StormDark, StormPale);
            return b;
        }

        // ------------------------------------------------------------------ 12 · the Draco's war banner

        /// <summary>Stindrac rising to war: a crest of bronze spear points behind its howling head, flags streaming from its loops, a tongue of flame out of its jaws.</summary>
        private static PokeBuilder StindracTale()
        {
            var b = Take(C13Stindrac(), "Stindrac-Tale");
            var d = Moved(b, V(0, 0.76f, 0.16f));
            Swap(b, (Rgb(186, 42, 48), Rgb(214, 36, 42)), (Rgb(170, 120, 62), Rgb(206, 150, 72)));
            var c = V(0, 0.85f, 0.2f) + d;
            for (int i = 0; i < 5; i++)
                Blade(b, Body, c + V(0, 0.05f, -0.02f - 0.03f * i), c + V(0, 0.17f - 0.02f * i, -0.13f - 0.045f * i), 0.04f, i % 2 == 0 ? WarBronze : WarGold, V(1f, 0, 0), 0.28f, Metal);
            FlameTongue(b, Body, c + V(0, -0.01f, 0.1f), c + V(0, 0.05f, 0.26f), 0.035f, SunFire, Rgb(255, 236, 170));
            foreach (var (from, dir, col) in new[]
                     {
                         (V(0.08f, 0.66f, -0.28f), V(1f, 0.1f, -0.4f), WarRed),
                         (V(0.1f, 0.6f, -0.14f), V(1f, -0.1f, -0.2f), WarGold),
                         (V(-0.02f, 0.42f, -0.42f), V(-1f, 0.05f, -0.5f), Rgb(64, 130, 76)),
                     })
            {
                var p = from + d;
                var n = Vector3.Normalize(dir);
                Ribbon(b, Body, Smooth(2, p, p + n * 0.12f + V(0, 0.03f, 0), p + n * 0.24f - V(0, 0.02f, 0), p + n * 0.34f + V(0, 0.03f, 0)), 0.07f, col, V(0, 0, 1f), 0.014f);
            }
            return Lift(b);
        }

        /// <summary>Lupodac carrying the war banner: a pole on its back with a bronze wolf's head on top and a crimson windsock streaming behind, its mane gone a war cloak's crimson.</summary>
        private static PokeBuilder LupodacTale()
        {
            var b = Take(C3Lupodac(), "Lupodac-Tale");
            Swap(b, (Rgb(60, 60, 70), Rgb(118, 34, 40)), (Rgb(186, 120, 66), WarGold));
            var foot = Top(b, 0, -0.02f, 0.04f);
            var top = V(0, 0.9f, -0.16f);
            b.Limb(Body, foot, top, 0.016f, 0.013f, Rgb(120, 84, 52), blend: 0.008f);
            // The draco on the pole: a bronze wolf's head and its cloth body streaming behind
            var head = top + V(0, 0.02f, 0.04f);
            b.Ell(Body, head, V(0.04f, 0.036f, 0.05f), WarBronze, mat: Metal, blend: 0.01f);
            b.Ell(Body, head + V(0, -0.006f, 0.045f), V(0.022f, 0.018f, 0.035f), WarBronze, mat: Metal, blend: 0.01f);
            PokeBuilder.Both(s => b.Spike(Body, head + V(0.02f * s, 0.02f, -0.01f), head + V(0.03f * s, 0.06f, -0.03f), 0.012f, WarBronze, mat: Metal, blend: 0.004f));
            var sock = Smooth(3, top + V(0, 0, -0.02f), top + V(0.02f, -0.02f, -0.12f), top + V(0.0f, -0.07f, -0.2f), top + V(-0.03f, -0.13f, -0.25f));
            b.Tube(Body, sock, 0.042f, 0.018f, WarRed, SurfaceMaterial.Cloth, 0.008f);
            b.Torus(Body, sock[1], 0.04f, 0.008f, WarGold, Euler(sock[2] - sock[0]), mat: Metal, blend: 0.004f);
            return b;
        }

        /// <summary>Acviltor armed for war: a crimson plume of horsehair over a bronze helm, its golden cape gone to bronze armour, crimson and gold streamers from its wings.</summary>
        private static PokeBuilder AcviltorTale()
        {
            var b = Take(C4Acviltor(), "Acviltor-Tale");
            Swap(b, (Rgb(222, 172, 70), WarBronze));
            C14Material(b, WarBronze, Metal);
            int head = BoneOf(b, "head");
            var crest = Smooth(3, V(0, 1.12f, 0.18f), V(0, 1.2f, 0.08f), V(0, 1.2f, -0.04f), V(0, 1.11f, -0.16f));
            b.Tube(head, crest, 0.03f, 0.026f, WarBronze, Metal, 0.01f);
            for (int i = 0; i < crest.Length; i++)
            {
                var p = crest[i];
                var up = Vector3.Normalize(p - V(0, 1.0f, 0.02f));
                b.Spike(head, p, p + up * 0.11f + V(0, 0, -0.04f), 0.03f, WarRed, 0.45f, SurfaceMaterial.Fur, 0.01f);
            }
            PokeBuilder.Both(s =>
            {
                int wing = BoneOf(b, s < 0 ? "wingL" : "wingR");
                var root = V(0.56f * s, 0.62f, -0.05f);
                Ribbon(b, wing, Smooth(2, root, root + V(0.04f * s, -0.12f, -0.02f), root + V(0.0f, -0.24f, -0.04f), root + V(0.05f * s, -0.34f, -0.05f)), 0.04f, WarRed, V(0, 0, 1f), 0.012f);
                var root2 = V(0.48f * s, 0.66f, -0.05f);
                Ribbon(b, wing, Smooth(2, root2, root2 + V(0.03f * s, -0.1f, -0.02f), root2 + V(-0.01f * s, -0.2f, -0.03f), root2 + V(0.03f * s, -0.28f, -0.04f)), 0.035f, WarGold, V(0, 0, 1f), 0.012f);
            });
            return b;
        }

        // ------------------------------------------------------------------ 2 and 1 · the mythicals' tales

        /// <summary>Nazdravan as the hero's magic horse: its great wings unfurled and raised in white-gold fire, its mane and tail burning white, its hooves golden.</summary>
        private static PokeBuilder NazdravanTale()
        {
            var b = Take(C13Nazdravan(), "Nazdravan-Tale");
            Swap(b, (Rgb(128, 90, 52), Rgb(236, 196, 110)), (Rgb(246, 124, 44), Rgb(255, 196, 92)), (Rgb(255, 214, 96), WhiteHot), (Rgb(60, 36, 30), Coin));
            C14Material(b, Coin, Metal);
            var plume = Rgb(255, 232, 168);
            PokeBuilder.Both(s =>
            {
                int wing = BoneOf(b, s < 0 ? "wingL" : "wingR");
                var wrist = V(0.17f * s, 0.82f, -0.02f);
                for (int i = 0; i < 5; i++)
                {
                    float a = (35f + 15f * i) * Degree, len = 0.34f - 0.02f * i;
                    var root = wrist + V(-0.02f * s * i, -0.01f * i, -0.02f * i);
                    var tip = root + V(MathF.Cos(a) * len * s, MathF.Sin(a) * len, -0.06f - 0.03f * i);
                    Frond(b, wing, root, tip, 0.07f, plume, V(0, 0.2f, 1f), 0.2f, Glow);
                    b.PaintEll(wing, Vector3.Lerp(root, tip, 0.88f), V(0.05f, 0.06f, 0.05f), Rgb(255, 196, 92), Euler(tip - root));
                }
            });
            return b;
        }

        /// <summary>Maiastra at midsummer: her train of plumes raised and fanned behind her like a wheel of gold, a lit bloom at each plume's end.</summary>
        private static PokeBuilder MaiastraTale()
        {
            var b = Take(C13Maiastra(), "Maiastra-Tale");
            Swap(b, (Rgb(214, 166, 82), Rgb(232, 186, 84)), (Rgb(242, 128, 44), MidsummerGold));
            int tail = BoneOf(b, "tail");
            var root = V(0, 0.52f, -0.1f);
            for (int i = 0; i < 9; i++)
            {
                float a = (-72f + 18f * i) * Degree;
                var dir = Vector3.Normalize(V(MathF.Sin(a), MathF.Cos(a) * 0.9f, -0.3f));
                var tip = root + dir * 0.42f;
                Frond(b, tail, root + dir * 0.04f, tip, 0.06f, i % 2 == 0 ? Bedstraw : HeroGold, V(0, 0.2f, 1f), 0.2f, Glow);
                b.Ell(tail, tip - dir * 0.05f + V(0, 0, 0.012f), V(0.03f, 0.03f, 0.014f), WhiteHot, mat: Glow, blend: 0.006f);
            }
            return b;
        }
    }
}
