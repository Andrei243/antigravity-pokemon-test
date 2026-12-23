using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumTests;

/// <summary>What a test class keeps for its tests is let go when it is done (<see cref="Held{T}"/>), and nothing big is kept any other way.</summary>
public class HeldTests
{
    private const string One = "a class", Another = "another class";

    [Fact]
    public void WhatIsHeldIsMadeOnceAndLetGoWhenItsClassIsDone()
    {
        int made = 0;
        var held = new Held<object>(() => { made++; return new object(); });
        var first = held.ValueFor(One);
        Assert.Same(first, held.ValueFor(One));
        HeldValues.Finished(One);
        Assert.False(held.IsHeld);
        Assert.NotSame(first, held.ValueFor(One));
        Assert.Equal(2, made);
        HeldValues.Finished(One);
    }

    [Fact]
    public void WhatTwoClassesUseStaysUntilBothAreDone()
    {
        const string one = One + " of two", other = Another + " of two";
        var held = new Held<object>(() => new object());
        var first = held.ValueFor(one);
        Assert.Same(first, held.ValueFor(other));
        HeldValues.Finished(one);
        Assert.Same(first, held.ValueFor(other));
        HeldValues.Finished(other);
        Assert.False(held.IsHeld);
    }

    [Fact]
    public void TheSuiteRunsInTheFrameworkThatLetsGo() =>
        Assert.True(ReleasingTestFramework.IsRunning, "the test framework of this assembly isn't ReleasingTestFramework: nothing held is ever let go");

    // ------------------------------------------------------------------ the statics of every test class

    // What is big: a map, a region's world, an open map with its land, a whole game
    private static readonly Type[] Big = { typeof(Map), typeof(World), typeof(OpenMap), typeof(OpenGround), typeof(BakedChunk), typeof(GameEngine) };

    private static bool Holds(Type type) =>
        Big.Contains(type) || type.HasElementType && Holds(type.GetElementType()!) || type.IsGenericType && type.GetGenericArguments().Any(Holds);

    [Fact]
    public void NoTestClassKeepsAMapOrAWorldInAStaticOfItsOwn()
    {
        var kept = new List<string>();
        foreach (var type in typeof(HeldTests).Assembly.GetTypes())
            foreach (var field in type.GetFields(BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly))
            {
                // The compiler's own fields keep a lambda, which holds nothing until it is called
                if (field.FieldType.IsSubclassOf(typeof(Delegate)) || HoldsThroughHeld(field.FieldType) || !Holds(field.FieldType)) continue;
                kept.Add($"{type.Name}.{field.Name}");
            }
        Assert.True(kept.Count == 0, "these statics keep a map or a world until the whole suite ends (make each a Held): " + string.Join(", ", kept));
    }

    private static bool HoldsThroughHeld(Type type) =>
        type.IsGenericType && (type.GetGenericTypeDefinition() == typeof(Held<>) || type.GetGenericArguments().Any(HoldsThroughHeld));
}
