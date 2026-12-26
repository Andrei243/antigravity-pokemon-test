using System.Numerics;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumTests;

/// <summary>
/// People don't tremble (2026-12-26, the user: "as if they had Parkinson's"): the open field moves everyone by whole
/// ticks of a 120th of a second, a real display's frames are never quite even, and a walker drawn at the last tick's
/// place, whose body follows the velocity between two frames, shook at every frame. The harness's frames are even, so no
/// shot showed it: these frames are a display's.
/// </summary>
public class SteadyWalkTests
{
    private readonly ITestOutputHelper output;
    public SteadyWalkTests(ITestOutputHelper output) => this.output = output;

    [Theory]
    [InlineData(60, 1.2f)]
    [InlineData(60, 4.5f)]
    [InlineData(75, 1.2f)]
    [InlineData(144, 1.2f)]
    public void AWalkerInTheOpenGoesSteadilyOnUnevenFrames(int rate, float speed)
    {
        var chance = new Random(7);
        var motion = new GrownMotion(0.8f);
        var clock = new OpenClock();
        double x = 0, t = 0;
        Vector3 shown = Vector3.Zero;
        var paces = new List<float>();
        float leanMost = 0f, blendStep = 0f, runLast = 0f, raw = 0f;
        for (int frame = 0; frame < rate * 5; frame++)
        {
            float dt = (1f + 0.25f * (float)(chance.NextDouble() * 2 - 1)) / rate;
            t += dt;
            int ticks = (int)(t * OpenClock.TicksPerSecond) - (int)((t - dt) * OpenClock.TicksPerSecond);
            x += ticks * speed / OpenClock.TicksPerSecond;
            var drawn = OpenFigures.Eased(shown, new Vector3((float)x, 0f, 0f), dt);
            motion.Step(dt, FieldRigChoice.VelocityOf(shown, drawn, dt, 1f), 0f);
            if (frame > rate)
            {
                paces.Add((drawn.X - shown.X) / dt);
                raw = Math.Max(raw, Math.Abs(ticks / (float)OpenClock.TicksPerSecond / dt - 1f));
                leanMost = Math.Max(leanMost, Math.Abs(motion.Lean));
                blendStep = Math.Max(blendStep, Math.Abs(motion.RunBlend - runLast));
            }
            runLast = motion.RunBlend;
            shown = drawn;
        }
        float off = paces.Max(p => Math.Abs(p / speed - 1f));
        output.WriteLine($"{rate} frames a second at {speed} m/s: the drawn pace is off by {off:P0} at most (the ticks' own {raw:P0}), the lean {leanMost * 57.3f:0.00} degrees, the run's blend moves {blendStep:0.000} a frame");
        Assert.True(off < 0.3f, $"the drawn pace jumps by {off:P0}");
        Assert.True(leanMost < 0.35f / 57.3f, $"a walker going straight leans {leanMost * 57.3f:0.00} degrees");
        Assert.True(blendStep < 0.02f, $"the run's blend jumps by {blendStep:0.000}");
    }

    [Fact]
    public void SomeonePutDownElsewhereIsThereAtOnce()
    {
        var far = new Vector3(10f, 1f, 3f);
        Assert.Equal(far, OpenFigures.Eased(Vector3.Zero, far, 1f / 60f));
        Assert.Equal(new Vector3(0.1f, 0f, 0f), OpenFigures.Eased(Vector3.Zero, new Vector3(0.1f, 0f, 0f), 0f));
    }
}
