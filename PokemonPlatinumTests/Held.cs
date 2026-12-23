using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Threading;
using System.Threading.Tasks;
using PokemonPlatinumEngine.Graphics;
using Xunit;
using Xunit.Sdk;
using Xunit.v3;

[assembly: TestFramework(typeof(PokemonPlatinumTests.ReleasingTestFramework))]

namespace PokemonPlatinumTests;

/// <summary>
/// Something big a test class makes once and keeps for its tests (a region's world, the maps built from it, a walk of
/// the whole game): a <see cref="Lazy{T}"/> that is let go when the last test class using it has finished.
/// <para>
/// A <c>static Lazy</c> keeps what it made until the process ends, and the suite is one process: some two hundred of
/// them, each a region or the whole game, came to over 40 GB. So <b>a test class's static that holds maps, worlds,
/// baked land or a walk over them is a <c>Held</c>, never a <c>Lazy</c></b> (<see cref="HeldTests"/> looks for them).
/// </para>
/// Who uses it is found by itself: whichever class's test is running as <see cref="Value"/> is asked. A class that asks
/// after everyone was done has it made afresh.
/// </summary>
internal sealed class Held<T>(Func<T> make) : IHeld
{
    private readonly HashSet<string> users = new(StringComparer.Ordinal);
    private Lazy<T>? made;

    public T Value => ValueFor(TestContext.Current.TestClass?.UniqueID);

    /// <summary>The value, noted as used by a test class (null outside any test).</summary>
    internal T ValueFor(string? testClass)
    {
        Lazy<T> now;
        lock (users)
        {
            if (testClass != null && users.Add(testClass)) HeldValues.Use(testClass, this);
            now = made ??= new Lazy<T>(make);
        }
        return now.Value;
    }

    /// <summary>Whether it is made (or being made) and not let go of.</summary>
    internal bool IsHeld
    {
        get { lock (users) return made != null; }
    }

    void IHeld.DoneWith(string testClass)
    {
        lock (users)
            if (users.Remove(testClass) && users.Count == 0) made = null;
    }
}

/// <summary>What <see cref="HeldValues"/> knows of a <see cref="Held{T}"/>.</summary>
internal interface IHeld
{
    void DoneWith(string testClass);
}

/// <summary>Which test class uses which <see cref="Held{T}"/>, until it finishes.</summary>
internal static class HeldValues
{
    private static readonly ConcurrentDictionary<string, ConcurrentQueue<IHeld>> ByClass = new(StringComparer.Ordinal);

    public static void Use(string testClass, IHeld held) => ByClass.GetOrAdd(testClass, _ => new()).Enqueue(held);

    /// <summary>A test class has run its last test: what nobody else uses goes.</summary>
    public static void Finished(string testClass)
    {
        if (ByClass.TryRemove(testClass, out var used))
            foreach (var held in used) held.DoneWith(testClass);
    }
}

/// <summary>
/// xUnit's own framework, which also tells <see cref="HeldValues"/> of every test class that has finished, and lets go of
/// the Pokémon's models once many are built.
/// </summary>
public sealed class ReleasingTestFramework : XunitTestFramework
{
    /// <summary>Whether the tests running now were started by it.</summary>
    public static bool IsRunning { get; private set; }

    protected override ITestFrameworkExecutor CreateExecutor(Assembly assembly) => new Executor(new XunitTestAssembly(assembly));

    private sealed class Executor(IXunitTestAssembly assembly) : XunitTestFrameworkExecutor(assembly)
    {
        public override ValueTask RunTestCases(IReadOnlyCollection<IXunitTestCase> testCases, IMessageSink executionMessageSink,
            ITestFrameworkExecutionOptions executionOptions, CancellationToken cancellationToken)
        {
            IsRunning = true;
            return base.RunTestCases(testCases, new Sink(executionMessageSink), executionOptions, cancellationToken);
        }
    }

    private sealed class Sink(IMessageSink inner) : IMessageSink
    {
        public bool OnMessage(IMessageSinkMessage message)
        {
            if (message is ITestClassFinished { TestClassUniqueID: { } finished }) HeldValues.Finished(finished);
            if (message is ITestFinished) LetModelsGo();
            return inner.OnMessage(message);
        }

        // The game lets go of the models it has done with between scenes (PokemonModels.Trim); the suite has no scenes, and
        // the tests that go through every species kept some two and a half thousand of them, about seven gigabytes. A
        // model asked for again is built again, from the mesh cache
        private const int MostModels = 200;
        private readonly object letting = new();

        private void LetModelsGo()
        {
            lock (letting)
                if (PokemonModels.BuiltCount > MostModels) PokemonModels.Trim(Array.Empty<string>());
        }
    }
}
