using GhostCrawlSdk;

// Quickstart: Start a crawl run and wait for it to finish — event-driven.
//
// The wait is server-blocking (the API long-polls on the run's completion
// event, not a client sleep loop). For fire-and-forget crawls, register a
// webhook instead and skip the wait entirely.
//
// Run with:
//   export GHOSTCRAWL_API_KEY=gck_live_YOUR_KEY
//   dotnet run

var token = Environment.GetEnvironmentVariable("GHOSTCRAWL_API_KEY");
if (string.IsNullOrWhiteSpace(token))
{
    Console.Error.WriteLine("Set GHOSTCRAWL_API_KEY before running this example.");
    Environment.Exit(1);
}

var client = new GhostCrawlClient(token);

// Cancel the wait cleanly on Ctrl-C.
using var cts = new CancellationTokenSource();
Console.CancelKeyPress += (_, e) => { e.Cancel = true; cts.Cancel(); };

try
{
    // Start the crawl and BLOCK until it finishes — no hand-written poll loop.
    // Retry only genuine transient failures (the SDK marks them Retryable).
    Dictionary<string, object?> run;
    for (var attempt = 1; ; attempt++)
    {
        try
        {
            run = await client.CrawlRuns.StartAsync(
                "https://example.com",
                new Dictionary<string, object?> { ["max_depth"] = 2, ["max_pages"] = 20 },
                wait: true,
                waitTimeout: TimeSpan.FromMinutes(5),
                ct: cts.Token
            );
            break;
        }
        catch (GhostCrawlException e) when (e.Retryable && attempt < 3)
        {
            Console.Error.WriteLine($"Transient error ({e.StatusCode}), retrying… {e.Message}");
            await Task.Delay(TimeSpan.FromSeconds(2 * attempt), cts.Token);
        }
    }

    Console.WriteLine("=== Crawl run finished ===");
    Console.WriteLine($"Run ID     : {run.GetValueOrDefault("run_id")}");
    Console.WriteLine($"Status     : {run.GetValueOrDefault("status")}");
    Console.WriteLine($"Pages done : {run.GetValueOrDefault("pages_crawled")}");
    Console.WriteLine($"Errors     : {run.GetValueOrDefault("errors")}");

    // Already have a run_id (e.g. from a prior call)? Wait on it directly:
    //   var final = await client.CrawlRuns.WaitForCompletionAsync(runId, ct: cts.Token);
}
catch (OperationCanceledException)
{
    Console.Error.WriteLine("Cancelled.");
    Environment.Exit(130);
}
catch (AuthenticationException e)
{
    Console.Error.WriteLine($"Authentication failed — check your API key: {e.Message}");
    Environment.Exit(1);
}
catch (GhostCrawlException e)
{
    Console.Error.WriteLine($"API error ({e.StatusCode}): {e.Message}");
    Environment.Exit(1);
}
