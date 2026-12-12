using System;
using System.Diagnostics;
using System.Linq;
using System.Net.WebSockets;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Http;
using PokemonPlatinum.Server;
using PokemonPlatinumEngine.Online;

namespace PokemonPlatinumTests.Online;

/// <summary>
/// The game's client against a server of the test's own that sends what the real one never would (docs/bug-hunt-
/// 2026-12-05.md, 2.11): a message past the largest the game takes from it. It starts a server, so it is in the
/// collection that runs alone.
/// </summary>
[Collection("Online server")]
public class OnlineClientLimitTests
{
    [Fact]
    public async Task AMessagePastTheGamesLimitEndsTheConnectionAndOneLargerThanTheServerTakesGoesThrough()
    {
        var builder = WebApplication.CreateSlimBuilder();
        builder.WebHost.UseUrls("http://127.0.0.1:0");
        await using var app = builder.Build();
        app.UseWebSockets();
        app.Map(OnlineRules.Path, async (HttpContext context) =>
        {
            if (!context.WebSockets.IsWebSocketRequest)
            {
                context.Response.StatusCode = 400;
                return;
            }
            using var socket = await context.WebSockets.AcceptWebSocketAsync();
            var buffer = new byte[16 * 1024];
            try
            {
                // The hello, then a welcome, a battle's message longer than the server takes (a welcome with many trades
                // waiting is), one longer than the game takes and one small message after it
                await socket.ReceiveAsync(buffer, context.RequestAborted);
                async Task Send(OnlineMessage message)
                {
                    var bytes = Encoding.UTF8.GetBytes(OnlineProtocol.Write(message));
                    for (int at = 0; at < bytes.Length; at += 4096)
                    {
                        int count = Math.Min(4096, bytes.Length - at);
                        await socket.SendAsync(bytes.AsMemory(at, count), WebSocketMessageType.Text, at + count >= bytes.Length, context.RequestAborted);
                    }
                }
                await Send(new Welcome("1234-5678-9012", OnlineProtocol.Version, "abcd", Array.Empty<TradeReceipt>(), null));
                await Send(new BattleMessage(new string('y', OnlineRules.MostBytes + 1024)));
                await Send(new BattleMessage(new string('x', OnlineRules.MostBytesFromServer + 1024)));
                await Send(new OtherBack());
                // Kept open for as long as the game keeps it open
                while (socket.State == WebSocketState.Open)
                {
                    var read = await socket.ReceiveAsync(buffer, context.RequestAborted);
                    if (read.MessageType == WebSocketMessageType.Close) break;
                }
            }
            catch (Exception e) when (e is WebSocketException or OperationCanceledException) { }
        });
        await app.StartAsync();

        await using var client = new OnlineClient(LinkHost.Address(app), OnlineClient.NewToken(), "Lucas", "abcd");
        await client.ConnectAsync(OnlineTestServer.Wait);
        var clock = Stopwatch.StartNew();
        while (client.Connected && clock.Elapsed < OnlineTestServer.Wait) await Task.Delay(20);

        Assert.False(client.Connected, "a message past the limit ends the connection");
        Assert.True(client.BattleChannel.TryReceive(out var under), "a message larger than the server takes still reaches the game");
        Assert.Equal(OnlineRules.MostBytes + 1024, under!.Length);
        Assert.False(client.BattleChannel.TryReceive(out _), "the message past the limit reaches no battle");
        Assert.DoesNotContain(client.Waiting(), m => m is OtherBack);
        await app.StopAsync();
    }
}
