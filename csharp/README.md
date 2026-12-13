# ghostcrawl — C# SDK

The official C# client for the GhostCrawl API.
Collect web data at scale — scrape, crawl, search, and extract structured data.

## Install

Minimum runtime: **.NET 10 (`net10.0`)** — this matches the `net10.0` target in `GhostCrawlSdk.csproj` and the NuGet 2.4.1 package.

```
dotnet add package GhostCrawlApi --version 2.4.1
```

Or add to your `.csproj`:

```xml
<PackageReference Include="GhostCrawlApi" Version="2.4.1" />
```

Product version **2.4.1**; published NuGet package latest **2.3.91** (a 2.3.9-band patch identifier from the prior release — registry artifacts are immutable; product is now 2.4.1). Source version files remain at 2.4.1.

### First step: runtime setup

The client talks to the GhostCrawl API (hosted cloud or your own machine). To run
it locally, use the single unified terminal-install path — Docker, the three
browser engines and your API key — documented at
**https://docs.ghostcrawl.io/self-host**. One launcher covers Linux, macOS and
Windows; no per-SDK installer is needed.

## Quickstart

C# ships **both** an async-default client (`GhostCrawlClient`, the .NET-idiomatic `Task`
API) and a genuine synchronous twin (`GhostCrawlSyncClient`) for blocking callers.

### Async (default)

```csharp
using System;
using GhostCrawlSdk;

// Token from constructor or GHOSTCRAWL_API_KEY environment variable
using var client = new GhostCrawlClient("gck_live_YOUR_KEY");

// Scrape a URL — results are typed AND dictionary-accessible
var result = await client.ScrapeAsync("https://example.com");
Console.WriteLine(result.Content);        // typed property
Console.WriteLine(result.StatusCode);     // 200
Console.WriteLine(result["content"]);     // same value via the dictionary view

// Search, then WAIT for the results to settle in one call (no hand-written poll loop).
// A warm rotation returns immediately; a cold one is polled to completion, honoring
// Retry-After and the timeout, and respecting a CancellationToken.
var search = await client.SearchAsync(
    "latest C# releases",
    new SearchOptions { Wait = true, Timeout = TimeSpan.FromSeconds(60) });
Console.WriteLine(search.Query);
Console.WriteLine(search.Results);

// Start a crawl run and WAIT for it to finish — event-driven, server long-poll.
var run = await client.CrawlRuns.StartAsync(
    "https://example.com",
    wait: true,
    waitTimeout: TimeSpan.FromMinutes(5));
Console.WriteLine($"Status: {run["status"]}");  // completed | failed | cancelled
```

### Sync (blocking twin)

```csharp
using System;
using GhostCrawlSdk;

// Same options, same typed results — just blocking (no async context required).
using var client = new GhostCrawlSyncClient("gck_live_YOUR_KEY");

var result = client.Scrape("https://example.com");
Console.WriteLine(result.Content);

var search = client.Search("latest C# releases", new SearchOptions { Wait = true });
Console.WriteLine(search.Results);
```

## Authentication

Pass your API key directly to the constructor:

```csharp
var client = new GhostCrawlClient("gck_live_YOUR_KEY");
```

Or set the `GHOSTCRAWL_API_KEY` environment variable and use the no-arg constructor:

```csharp
var client = new GhostCrawlClient();
```

All requests are authenticated with `Authorization: Bearer <token>` by default. The API also accepts the same account key in an `X-Api-Key` header (set it as a custom header); if both are present, `Authorization` wins. See the [authentication guide](https://docs.ghostcrawl.io/authentication) for details.

For self-hosted deployments, override the base URL:

```csharp
var client = new GhostCrawlClient("gck_live_YOUR_KEY", "https://your-instance.example.com");
```

Or set `GHOSTCRAWL_BASE_URL`.

## Timeouts

Scrape and crawl jobs render real pages server-side and can take longer than the framework's
default 100s. The client defaults to a 180s per-request timeout; override it (or disable it) via
the constructor:

```csharp
using System;

// Custom 5-minute timeout for heavy crawls
var client = new GhostCrawlClient("gck_live_YOUR_KEY", timeout: TimeSpan.FromMinutes(5));

// Disable the timeout entirely
var noTimeout = new GhostCrawlClient("gck_live_YOUR_KEY", timeout: System.Threading.Timeout.InfiniteTimeSpan);
```

## Extract structured data

```csharp
var schema = new Dictionary<string, object?>
{
    ["type"] = "object",
    ["properties"] = new Dictionary<string, object?>
    {
        ["title"]       = new Dictionary<string, object?> { ["type"] = "string" },
        ["price"]       = new Dictionary<string, object?> { ["type"] = "number" },
        ["description"] = new Dictionary<string, object?> { ["type"] = "string" },
    }
};

var result = await client.ExtractAsync("https://example.com/product/123", schema);
Console.WriteLine(result["data"]);
```

## Browser utilities — content, screenshot, PDF

```csharp
// Rendered content as a JSON envelope: {url, status, format, status_code, content, bytes}
var page = await client.ContentAsync("https://example.com");
Console.WriteLine($"{page["status_code"]} — {page["bytes"]} bytes");

// Screenshot — returns raw PNG bytes
byte[] png = await client.ScreenshotAsync("https://example.com", fullPage: true);
await File.WriteAllBytesAsync("page.png", png);

// PDF — returns raw application/pdf bytes (any engine; the PDF-capable engine is selected automatically, so a Firefox/WebKit identity
// still receives real PDF bytes (capability pin)
byte[] pdf = await client.PdfAsync("https://example.com", paperFormat: "a4");
await File.WriteAllBytesAsync("page.pdf", pdf);
```

## Agent (BYO model, account-gated)

The agent lane runs a natural-language browser task. It is **bring-your-own-model** — supply your
own `providerConfig` — and **account-gated**: the API returns `404 not_found` unless the
capability is enabled for your account. `AgentAsync` does **not** throw on that 404 — it returns
the `problem+json` body as a dictionary, so branch on `result.ContainsKey("detail")`.

```csharp
// provider_config is BYO — reference your provider key by env-var name, never a literal.
var providerConfig = new Dictionary<string, object?>
{
    ["provider"] = "openai",
    ["api_key"]  = "OPENAI_API_KEY",
    ["model"]    = "gpt-4o",
};

var result = await client.AgentAsync(
    "https://books.toscrape.com",
    "click the 'Books to Scrape' link",
    providerConfig);

if (result.ContainsKey("detail"))
    Console.WriteLine("agent lane not enabled for this account (BYO/gated)");
else
    Console.WriteLine(result);
```

## Error handling

```csharp
using GhostCrawlSdk;

try
{
    var result = await client.ScrapeAsync("https://example.com");
}
catch (AuthenticationException e)
{
    Console.Error.WriteLine($"Check your API key: {e.Message}");
}
catch (RateLimitException e)
{
    Console.Error.WriteLine($"Rate limit — back off and retry: {e.Message}");
}
catch (PaymentRequiredException e)
{
    Console.Error.WriteLine($"Spend limit reached: {e.Message}");
}
catch (InvalidRequestException e)
{
    Console.Error.WriteLine($"Bad request: {e.Message}");
}
catch (ApiException e)
{
    Console.Error.WriteLine($"Server error {e.StatusCode}: {e.Message}");
}
catch (GhostCrawlException e)
{
    Console.Error.WriteLine($"API error: {e.Message}");
}
```

## All resources

| Method / property | Endpoint | Key methods |
|-------------------|----------|-------------|
| `client.ScrapeAsync(url)` | POST /v1/scrape | Scrape a URL |
| `client.SearchAsync(query)` | POST /v1/search | Web search (pass `SearchOptions { Wait = true }` to block until results settle) |
| `client.ExtractAsync(url, schema)` | POST /v1/extract | Extract structured data |
| `client.CrawlAsync(url)` | POST /v1/crawl/deep | Deep crawl |
| `client.MapAsync(url)` | POST /v1/map | Map reachable URLs |
| `client.ContentAsync(url)` | POST /v1/content | Rendered content JSON envelope |
| `client.ScreenshotAsync(url)` | POST /v1/screenshot | Capture a URL to PNG bytes |
| `client.PdfAsync(url)` | POST /v1/pdf | Render a URL to PDF bytes (any engine) |
| `client.AgentAsync(url, instruction)` | POST /v1/agent | NL browser task — account-gated, BYO model |
| `client.CrawlRuns` | /v1/crawl-runs | `StartAsync`, `ListAsync`, `GetAsync`, `CancelAsync` |
| `client.Sessions` | /v1/sessions | `CreateAsync`, `ListAsync`, `ExtendAsync`, `ReleaseAsync` |
| `client.Profiles` | /v1/profiles | `ListAsync`, `GetAsync`, `CreateAsync`, `UpdateAsync`, `DeleteAsync` |
| `client.Webhooks` | /v1/webhooks | `ListAsync`, `GetAsync`, `CreateAsync`, `DeleteAsync`, `RotateSecretAsync` |
| `client.Schedules` | /v1/schedules | `ListAsync`, `GetAsync`, `CreateAsync`, `DeleteAsync` |
| `client.Datasets` | /v1/datasets | `ListAsync`, `GetAsync`, `CreateAsync`, `DeleteAsync`, `RowsAsync`, `AppendAsync` |
| `client.Recordings` | /v1/recordings | `ListAsync`, `GetAsync`, `DeleteAsync` |
| `client.Kv` | /v1/kv | `GetAsync`, `SetAsync`, `DeleteAsync` |

## Sync and async

C# is a both-shapes SDK: `GhostCrawlClient` is the async default (`Task`-returning), and
`GhostCrawlSyncClient` is a genuine blocking twin with the same method set and the same typed
results. The sync twin is deadlock-safe — it dispatches its async work off any captured
`SynchronizationContext`, so it will not deadlock when called from an ASP.NET request thread or
a UI message loop.

## Architecture

The facade delegates all HTTP transport, URL routing, serialization, and authentication to
the generated canonical core (`_generated/`). The facade is the shipped API surface;
the core regenerates automatically when the spec changes.

## Account & session persona

`MeAsync()` returns your account profile — including `max_concurrency`, the number of
sessions your plan may run at once. `UsageAsync()` reports the current billing window.
`SessionPersonaAsync(sessionId)` returns a running session's customer-safe persona: a
display-only whitelist of `device_class`, `os_class`, `browser_class`, and `locale`
(never any raw or internal detail). The blocking twin is `SessionPersona`.

```csharp
var me = await client.MeAsync();
Console.WriteLine(me["max_concurrency"]);         // concurrent-session ceiling for your plan

var persona = await client.SessionPersonaAsync(sessionId);
Console.WriteLine($"{persona["device_class"]} {persona["os_class"]} " +
                  $"{persona["browser_class"]} {persona["locale"]}");
```

## License

MIT — see [LICENSE](LICENSE).
