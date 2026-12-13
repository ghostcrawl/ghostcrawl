using GhostCrawlSdk;

// Quickstart: Scrape a URL and print the rendered page.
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

try
{
    // Canonical LLM-ready markdown scrape. The markdown envelope now carries the
    // per-scrape identity_id so this drive maps to its egress-exit assignment.
    var result = await client.ScrapeAsync(
        "https://example.com",
        extra: new Dictionary<string, object?> { ["format"] = "markdown" });

    Console.WriteLine("=== Scrape result ===");
    Console.WriteLine($"Status : {result.GetValueOrDefault("status")}");
    Console.WriteLine($"identity_id : {result.GetValueOrDefault("identity_id")}");

    var content = (result.GetValueOrDefault("markdown")
                   ?? result.GetValueOrDefault("content"))?.ToString() ?? string.Empty;
    Console.WriteLine($"Content length : {content.Length} chars");
    Console.WriteLine();
    Console.WriteLine("--- Content preview ---");
    Console.WriteLine(content.Length > 500 ? content[..500] : content);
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
