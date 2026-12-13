// GhostCrawlClient — the official C# client for the GhostCrawl API.
//
// Collect web data at scale — scrape, crawl, search, and extract structured data.
//
// Architecture:
//   _generated/ Kiota core  — spec-faithful 98-op request-builder (models, transport, auth)
//   This facade              — thin idiomatic layer delegating to the generated builders
//
// All HTTP transport, URL routing, serialization, and auth come from the generated core.
// The facade maps idiomatic calls (client.ScrapeAsync) to generated builders via
// BaseBearerTokenAuthenticationProvider + HttpClientRequestAdapter, and returns
// Dictionary<string, object?> for JSON-serializable responses.
//
// Usage:
//   var client = new GhostCrawlClient("gck_live_YOUR_KEY");
//   var result = await client.ScrapeAsync("https://example.com");
//   Console.WriteLine(result["content"]);

using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Net.Http;
using System.Reflection;
using System.Text.Json;
using System.Threading;
using System.Threading.Tasks;

using Microsoft.Kiota.Abstractions;
using Microsoft.Kiota.Abstractions.Authentication;
using Microsoft.Kiota.Abstractions.Serialization;
using Microsoft.Kiota.Http.HttpClientLibrary;
using Microsoft.Kiota.Http.HttpClientLibrary.Middleware.Options;
// Explicit alias to distinguish Kiota's IParsable from System.IParsable<TSelf>
using KiotaParsable = Microsoft.Kiota.Abstractions.Serialization.IParsable;

// Kiota-generated core — canonical transport/model layer.
// Namespace: GhostCrawl (from _generated/GhostCrawl/)
using GeneratedClient = GhostCrawl.GhostCrawlClient;
using GeneratedModels = GhostCrawl.Models;
using GeneratedV1 = GhostCrawl.V1;

namespace GhostCrawlSdk;

// ─────────────────────────────────────────────────────────────────────────────
// Error types
// ─────────────────────────────────────────────────────────────────────────────

/// <summary>
/// Base error for all GhostCrawl API errors. Raised for <c>problem</c>-channel failures
/// (our failure — a non-2xx <c>application/problem+json</c> response).
/// </summary>
public class GhostCrawlException : Exception
{
    public int StatusCode { get; }
    public string Body { get; }

    /// <summary>The canonical error code (e.g. <c>rate_limited</c>), or null if none was supplied.</summary>
    public string? Code { get; }

    /// <summary>Whether retrying the request may succeed.</summary>
    public bool Retryable { get; }

    /// <summary>The originating request id (the problem document's <c>instance</c>), if any.</summary>
    public string? RequestId { get; }

    public GhostCrawlException(string message, int statusCode, string body)
        : this(message, statusCode, body, null, false, null) { }

    public GhostCrawlException(
        string message, int statusCode, string body,
        string? code, bool retryable, string? requestId)
        : base(message)
    {
        StatusCode = statusCode;
        Body = body;
        Code = code;
        Retryable = retryable;
        RequestId = requestId;
    }
}

/// <summary>Returned on 401 — missing or invalid API key.</summary>
public class AuthenticationException : GhostCrawlException
{
    public AuthenticationException(string body)
        : base("Authentication failed — check your API key.", 401, body) { }

    public AuthenticationException(string body, string? code, bool retryable, string? requestId)
        : base("Authentication failed — check your API key.", 401, body, code, retryable, requestId) { }
}

/// <summary>Returned on 402 — usage or spend limit reached.</summary>
public class PaymentRequiredException : GhostCrawlException
{
    public PaymentRequiredException(string body)
        : base("Usage or spend limit reached.", 402, body) { }

    public PaymentRequiredException(string body, string? code, bool retryable, string? requestId)
        : base("Usage or spend limit reached.", 402, body, code, retryable, requestId) { }
}

/// <summary>Returned on 422 — bad request parameters.</summary>
public class InvalidRequestException : GhostCrawlException
{
    public InvalidRequestException(string body)
        : base($"Invalid request: {body}", 422, body) { }

    public InvalidRequestException(string body, string? code, bool retryable, string? requestId)
        : base($"Invalid request: {body}", 422, body, code, retryable, requestId) { }
}

/// <summary>Returned on 429 — rate limit reached.</summary>
public class RateLimitException : GhostCrawlException
{
    public RateLimitException(string body)
        : base("Rate limit reached — retry after a short delay.", 429, body) { }

    public RateLimitException(string body, string? code, bool retryable, string? requestId)
        : base("Rate limit reached — retry after a short delay.", 429, body, code, retryable, requestId) { }
}

/// <summary>Returned on 5xx server errors.</summary>
public class ApiException : GhostCrawlException
{
    public ApiException(int statusCode, string body)
        : base($"Server error: {statusCode}", statusCode, body) { }

    public ApiException(int statusCode, string body, string? code, bool retryable, string? requestId)
        : base($"Server error: {statusCode}", statusCode, body, code, retryable, requestId) { }
}

/// <summary>
/// Raised for <c>result</c>-channel failures — the request itself succeeded (HTTP 200), but the
/// <i>target</i> could not be scraped (it was blocked, presented a CAPTCHA, returned an HTTP error,
/// could not be reached, or yielded no extractable content). Distinct from
/// <see cref="GhostCrawlException"/>, which signals a failure on our side.
/// </summary>
public class ScrapeException : GhostCrawlException
{
    /// <summary>The HTTP status the target returned, when the failure was a target HTTP error.</summary>
    public int? TargetStatus { get; }

    public ScrapeException(
        string message, string? code, bool retryable, string? requestId, int? targetStatus)
        : base(message, 200, string.Empty, code, retryable, requestId)
    {
        TargetStatus = targetStatus;
    }
}

// ─────────────────────────────────────────────────────────────────────────────
// Typed-but-dict-accessible result models
// ─────────────────────────────────────────────────────────────────────────────
//
// These mirror the result models in the other GhostCrawl SDKs. Field names
// are shared across the SDKs so results read uniformly.
//
// Every result is BOTH typed (result.Content / result.StatusCode / …) AND
// dictionary-accessible: it implements IReadOnlyDictionary<string, object?> so
// result["content"] keeps working (back-compat), and AsMap() returns the complete
// decoded response as an IDictionary<string, object?> view. The raw kiota
// _generated/ models are NEVER returned to the user; the facade wraps every
// response into one of these owned types.

/// <summary>
/// Base for the typed-but-dict-accessible result models. Wraps the complete decoded
/// response map, exposes it as an <see cref="IDictionary{TKey,TValue}"/> view via
/// <see cref="AsMap"/>, and implements <see cref="IReadOnlyDictionary{TKey,TValue}"/>
/// so existing callers that treated a result as a plain dictionary keep working.
/// </summary>
public abstract class MapResult : IReadOnlyDictionary<string, object?>
{
    /// <summary>The complete decoded response — the back-compat / undeclared-field door.</summary>
    protected readonly Dictionary<string, object?> Data;

    protected MapResult(IDictionary<string, object?>? data)
        => Data = data is null ? new() : new Dictionary<string, object?>(data);

    /// <summary>The complete decoded response as an <see cref="IDictionary{TKey,TValue}"/> view.</summary>
    public IDictionary<string, object?> AsMap() => Data;

    /// <summary>The category this result belongs to.</summary>
    public abstract string Lane { get; }

    // -- typed field readers (null when absent / wrong type) --------------------
    protected string? Str(string k) => Data.TryGetValue(k, out var v) && v is string s ? s : null;

    protected int? IntVal(string k) => Data.TryGetValue(k, out var v) ? ToInt(v) : null;

    protected IReadOnlyList<object?>? ListVal(string k) =>
        Data.TryGetValue(k, out var v) && v is List<object?> l ? l : null;

    private static int? ToInt(object? v) => v switch
    {
        int i => i,
        long l => (int)l,
        double d => (int)d,
        string s => int.TryParse(s, out var p) ? p : null,
        _ => null,
    };

    // -- IReadOnlyDictionary<string, object?> ----------------------------------
    public object? this[string key] => Data[key];
    public IEnumerable<string> Keys => Data.Keys;
    public IEnumerable<object?> Values => Data.Values;
    public int Count => Data.Count;
    public bool ContainsKey(string key) => Data.ContainsKey(key);
    public bool TryGetValue(string key, out object? value) => Data.TryGetValue(key, out value);
    public IEnumerator<KeyValuePair<string, object?>> GetEnumerator() => Data.GetEnumerator();
    IEnumerator IEnumerable.GetEnumerator() => Data.GetEnumerator();
}

/// <summary>
/// Result of <c>Scrape</c> / <c>Content</c> — category <c>scrape</c>.
/// Canonical fields: status, content, markdown, html, status_code, bytes, url,
/// format, warnings. <c>content</c> is the cross-format alias for the rendered output.
/// </summary>
public sealed class ScrapeResult : MapResult
{
    public ScrapeResult(IDictionary<string, object?>? data) : base(data) { }
    public string? Status => Str("status");
    public string? Content => Str("content");
    public string? Markdown => Str("markdown");
    public string? Html => Str("html");
    public int? StatusCode => IntVal("status_code");
    public int? Bytes => IntVal("bytes");
    public string? Url => Str("url");
    public string? Format => Str("format");
    public IReadOnlyList<object?>? Warnings => ListVal("warnings");
    public override string Lane => "scrape";
}

/// <summary>Result of <c>Search</c> / <c>Map</c> — category <c>search</c> (status, results, query).</summary>
public sealed class SearchResult : MapResult
{
    public SearchResult(IDictionary<string, object?>? data) : base(data)
    {
        // The /v1/search payload carries hits under "items"; alias to "results"
        // so .Results is populated (mirrors the Python client alias).
        if (!Data.ContainsKey("results") && Data.TryGetValue("items", out var it))
            Data["results"] = it;
        // Stable shape: a cold-rotation running handle ({status:"running", job_id,
        // poll_url,...}) carries no "items"/"results". Guarantee a non-null (empty)
        // list so .Results never returns null. Last-line safety for ANY construction
        // path (mirrors the Python model fix).
        if (!(Data.TryGetValue("results", out var r) && r is List<object?>))
            Data["results"] = new List<object?>();
    }
    public string? Status => Str("status");
    /// <summary>Never null — an empty list when the job produced no hits (stable shape).</summary>
    public IReadOnlyList<object?>? Results => ListVal("results");
    public string? Query => Str("query");
    public override string Lane => "search";
}

/// <summary>A crawl run — category <c>crawl</c> (run_id, status, results).</summary>
public sealed class CrawlRun : MapResult
{
    public CrawlRun(IDictionary<string, object?>? data) : base(data) { }
    public string? RunId => Str("run_id");
    public string? Status => Str("status");
    public IReadOnlyList<object?>? Results => ListVal("results");
    public override string Lane => "crawl";
}

/// <summary>A single crawled/searched document — category <c>document</c> (title, url, content).</summary>
public sealed class Document : MapResult
{
    public Document(IDictionary<string, object?>? data) : base(data) { }
    public string? Title => Str("title");
    public string? Url => Str("url");
    public string? Content => Str("content");
    public override string Lane => "document";
}

/// <summary>
/// Binary lane result (<c>pdf</c> / <c>screenshot</c>) — parity fields <c>bytes</c> and
/// <c>content_type</c>. The binary methods return raw <see cref="T:System.Byte[]"/> for
/// back-compat; this type documents the shared parity field names and offers an
/// <see cref="AsMap"/> view uniform with the other typed results.
/// </summary>
public sealed class BinaryResult
{
    public byte[] Bytes { get; }
    public string? ContentType { get; }

    public BinaryResult(byte[]? bytes, string? contentType)
    {
        Bytes = bytes ?? Array.Empty<byte>();
        ContentType = contentType;
    }

    /// <summary>The binary result as an <see cref="IDictionary{TKey,TValue}"/> view (bytes + content_type).</summary>
    public IDictionary<string, object?> AsMap() =>
        new Dictionary<string, object?> { ["bytes"] = Bytes, ["content_type"] = ContentType };
}

/// <summary>
/// Options for <see cref="GhostCrawlClient.SearchAsync(string, SearchOptions, CancellationToken)"/> —
/// notably <see cref="Wait"/>: block until the search job is terminal via an SDK-owned
/// bounded client poll.
/// </summary>
public sealed class SearchOptions
{
    /// <summary>When <c>true</c>, block until the search job is terminal (bounded poll).</summary>
    public bool Wait { get; set; }
    /// <summary>Optional extra request parameters (engine, limit, country, …).</summary>
    public Dictionary<string, object?>? Extra { get; set; }
    /// <summary>Optional BYO search-backend key (sent as <c>X-Provider-Authorization</c>).</summary>
    public string? ProviderKey { get; set; }
    /// <summary>Overall wall-clock budget for the wait poll; null uses the SDK default (300s).</summary>
    public TimeSpan? Timeout { get; set; }
}

// ─────────────────────────────────────────────────────────────────────────────
// GhostCrawlClient — main facade
// ─────────────────────────────────────────────────────────────────────────────

/// <summary>
/// GhostCrawlClient — the official C# client for the GhostCrawl API.
/// Delegates all HTTP transport, URL routing, and auth to the Kiota-generated core (_generated/).
/// </summary>
public sealed class GhostCrawlClient : IDisposable
{
    private const string DefaultBaseUrl = "https://api.ghostcrawl.io";

    /// <summary>
    /// Default per-request timeout. Scrape/crawl jobs render real pages server-side and
    /// routinely take longer than the framework default of 100s, so the client uses a more
    /// generous default that callers can override.
    /// </summary>
    public static readonly TimeSpan DefaultTimeout = TimeSpan.FromSeconds(180);

    private readonly GeneratedClient _core;
    private readonly GeneratedV1.V1RequestBuilder _v1;
    private readonly HttpClient _http;
    /// <summary>Shared Kiota adapter + resolved base URL, retained for the raw binary PdfAsync path.</summary>
    private readonly IRequestAdapter _adapter;
    private readonly string _baseUrl;
    /// <summary>Resolved bearer token — retained for the raw search-job poll (which needs the raw status + Retry-After the Kiota core hides).</summary>
    private readonly string _token;

    /// <summary>
    /// Canonical method → REST path map for the top-level methods (discoverability helper).
    /// Mirrors the surface contract (the SDK surface contract); the actual transport is
    /// still routed through the generated core.
    /// </summary>
    public static readonly IReadOnlyDictionary<string, string> Endpoints = new Dictionary<string, string>
    {
        ["scrape"] = "/v1/scrape",
        ["search"] = "/v1/search",
        ["crawl"] = "/v1/crawl/deep",
        ["map"] = "/v1/map",
        ["content"] = "/v1/content",
        ["screenshot"] = "/v1/screenshot",
        ["pdf"] = "/v1/pdf",
        // Full-surface top-level routes.
        ["me"] = "/v1/me",
        ["usage"] = "/v1/me/usage",
        ["session_persona"] = "/v1/me/identities",
        ["scrape_batch"] = "/v1/scrape/batch",
        ["search_job"] = "/v1/search/jobs",
        ["crawl_status"] = "/v1/crawl/deep",
    };

    /// <summary>Branded SDK product name for the User-Agent.</summary>
    private const string UserAgentProduct = "ghostcrawl-csharp";

    /// <summary>Dev/source-checkout fallback when the assembly carries no informational version.</summary>
    private const string VersionFallback = "2.4.1";

    /// <summary>
    /// The package version stamped into the branded User-Agent — resolved from the assembly's
    /// <see cref="AssemblyInformationalVersionAttribute"/> (the csproj <c>Version</c>, e.g. 2.4.1),
    /// falling back to <see cref="VersionFallback"/> in a raw source checkout.
    /// </summary>
    internal static readonly string SdkVersion = ResolveSdkVersion();

    private static string ResolveSdkVersion()
    {
        try
        {
            var info = typeof(GhostCrawlClient).Assembly
                .GetCustomAttribute<AssemblyInformationalVersionAttribute>()?.InformationalVersion;
            if (!string.IsNullOrWhiteSpace(info))
            {
                var plus = info!.IndexOf('+');   // strip any +build metadata (SourceLink)
                return plus >= 0 ? info.Substring(0, plus) : info;
            }
        }
        catch { /* fall through to the literal */ }
        return VersionFallback;
    }

    /// <summary>REST path of the search-job poll endpoint (bounded client poll).</summary>
    private const string SearchJobsPath = "/v1/search/jobs";

    // Sub-clients
    public CrawlRunsClient CrawlRuns { get; }
    public SessionsClient Sessions { get; }
    public ProfilesClient Profiles { get; }
    public WebhooksClient Webhooks { get; }
    public SchedulesClient Schedules { get; }
    public DatasetsClient Datasets { get; }
    public RecordingsClient Recordings { get; }
    public KVClient Kv { get; }
    // Full-surface low-level primitives (cdp/* and page/* are first-class customer surface).
    public CdpClient Cdp { get; }
    public PageClient Page { get; }
    public DownloadsClient Downloads { get; }
    public StorageStatesClient StorageStates { get; }

    // ── Constructors ──────────────────────────────────────────────────────────

    /// <summary>
    /// Creates a GhostCrawlClient with the given API token and optional base URL.
    /// </summary>
    /// <param name="token">
    ///   Bearer token (starts with <c>gck_live_</c>). If null or empty,
    ///   reads <c>GHOSTCRAWL_API_KEY</c> from the environment.
    /// </param>
    /// <param name="baseUrl">
    ///   Optional base URL override. If null, reads <c>GHOSTCRAWL_BASE_URL</c>,
    ///   falling back to <c>https://api.ghostcrawl.io</c>.
    /// </param>
    /// <param name="timeout">
    ///   Optional per-request timeout. If null, uses <see cref="DefaultTimeout"/> (180s),
    ///   which is generous enough for scrape/crawl jobs that exceed the framework
    ///   default of 100s. Pass <see cref="Timeout.InfiniteTimeSpan"/> to disable.
    /// </param>
    /// <param name="handler">
    ///   Optional <see cref="HttpMessageHandler"/> for the underlying <see cref="HttpClient"/>.
    ///   Primarily a testability seam (inject a stub handler in unit tests); production callers
    ///   leave it null and get the default transport.
    /// </param>
    /// <exception cref="ArgumentException">Thrown when no token is available.</exception>
    public GhostCrawlClient(string? token = null, string? baseUrl = null, TimeSpan? timeout = null,
        HttpMessageHandler? handler = null)
    {
        var resolvedToken = !string.IsNullOrWhiteSpace(token)
            ? token
            : Environment.GetEnvironmentVariable("GHOSTCRAWL_API_KEY");

        if (string.IsNullOrWhiteSpace(resolvedToken))
            throw new ArgumentException(
                "ghostcrawl: token is required — pass it to GhostCrawlClient or set "
                + "GHOSTCRAWL_API_KEY. Get your key at https://ghostcrawl.io");

        var resolvedBase = !string.IsNullOrWhiteSpace(baseUrl)
            ? baseUrl
            : (Environment.GetEnvironmentVariable("GHOSTCRAWL_BASE_URL") ?? DefaultBaseUrl);
        resolvedBase = resolvedBase!.TrimEnd('/');

        // Wire Kiota: static Bearer token → HttpClientRequestAdapter over an HttpClient built by the
        // Kiota client factory so the DEFAULT middleware chain (incl. the UserAgentHandler) is active.
        // A branded UserAgentHandlerOption (product ghostcrawl-csharp / <version>) is passed to the
        // factory so every request carries `User-Agent: ghostcrawl-csharp/<version>` —
        // stamped by Kiota middleware, NOT a hand-rolled per-request header. We still own the HttpClient
        // (so we set our own generous Timeout — the framework default of 100s is too short for
        // scrape/crawl jobs) and keep the optional handler as the innermost transport (a testability seam).
        var authProvider = new BaseBearerTokenAuthenticationProvider(
            new StaticTokenProvider(resolvedToken!));
        var uaOption = new UserAgentHandlerOption
        {
            Enabled = true,
            ProductName = UserAgentProduct,   // ghostcrawl-csharp
            ProductVersion = SdkVersion,
        };
        var handlers = KiotaClientFactory.CreateDefaultHandlers(new IRequestOption[] { uaOption });
        // Error-capturing handler (190-08 fix). The pinned kiota .NET adapter drops
        // BOTH the HTTP status AND the body for a non-2xx WITH a registered error
        // model (e.g. a 429 on scrape): the ApiException surfaces with
        // ResponseStatusCode == 0 and an empty message, so WrapApiError's status
        // switch fell through to the base GhostCrawlException instead of the typed
        // RateLimitException. This innermost handler inspects the RAW response and,
        // on a >= 400, throws the correct typed exception (via ErrorForStatus) with
        // status + body — a single request, no double-execute. Appended
        // last so it is closest to the transport (sees the unmodified response).
        handlers.Add(new ErrorCapturingHandler());
        _http = KiotaClientFactory.Create(handlers, handler);
        _http.Timeout = timeout ?? DefaultTimeout;
        var adapter = new HttpClientRequestAdapter(authProvider, httpClient: _http);
        adapter.BaseUrl = resolvedBase;

        _core = new GeneratedClient(adapter);
        _v1 = _core.V1;
        _adapter = adapter;
        _baseUrl = resolvedBase;
        _token = resolvedToken!;

        CrawlRuns = new CrawlRunsClient(_v1, resolvedBase, this);
        Sessions = new SessionsClient(_v1, this);
        Profiles = new ProfilesClient(_v1);
        Webhooks = new WebhooksClient(_v1, this);
        Schedules = new SchedulesClient(_v1);
        Datasets = new DatasetsClient(_v1);
        Recordings = new RecordingsClient(_v1, this);
        Kv = new KVClient(_v1);
        Cdp = new CdpClient(this);
        Page = new PageClient(this);
        Downloads = new DownloadsClient(this);
        StorageStates = new StorageStatesClient(this);
    }

    // ── Static bearer-token provider ──────────────────────────────────────────

    private sealed class StaticTokenProvider : IAccessTokenProvider
    {
        private readonly string _token;
        public AllowedHostsValidator AllowedHostsValidator { get; } = new AllowedHostsValidator();

        public StaticTokenProvider(string token) => _token = token;

        public Task<string> GetAuthorizationTokenAsync(
            Uri uri,
            Dictionary<string, object>? additionalAuthenticationContext = null,
            CancellationToken cancellationToken = default)
            => Task.FromResult(_token);
    }

    // ── Error wrapping ────────────────────────────────────────────────────────

    internal static GhostCrawlException WrapApiError(Exception ex)
    {
        if (ex is GhostCrawlException ge) return ge;
        if (ex is Microsoft.Kiota.Abstractions.ApiException kae)
        {
            var status = kae.ResponseStatusCode;
            // Kiota preserves the body of a non-2xx only when the spec maps an error model for that
            // status — the common case leaves only the message. Read whatever IS available: try the
            // message as an application/problem+json document and lift `code` + `instance`; otherwise
            // fall back to the canonical status→code map.
            var body = ex.Message ?? string.Empty;
            var (code, requestId) = TryReadProblem(body);
            code ??= ErrorCodes.CodeForStatus(status);
            var retryable = ErrorCodes.Retryable(code);

            return status switch
            {
                401 => new AuthenticationException(body, code, retryable, requestId),
                402 => new PaymentRequiredException(body, code, retryable, requestId),
                422 => new InvalidRequestException(body, code, retryable, requestId),
                429 => new RateLimitException(body, code, retryable, requestId),
                >= 500 => new ApiException(status, body, code, retryable, requestId),
                _ => new GhostCrawlException(body, status, body, code, retryable, requestId),
            };
        }
        // Transport / non-API exceptions: status 0, treated as retryable (e.g. timeouts, connectivity).
        return new GhostCrawlException(
            ex.Message ?? "unknown error", 0, string.Empty, null, false, null);
    }

    /// <summary>
    /// Best-effort parse of an <c>application/problem+json</c> body string. Returns the canonical
    /// <c>code</c> and the <c>instance</c> (request id) when the body is a JSON object that carries
    /// them; otherwise <c>(null, null)</c>. Never throws.
    /// </summary>
    private static (string? Code, string? RequestId) TryReadProblem(string body)
    {
        if (string.IsNullOrWhiteSpace(body)) return (null, null);
        try
        {
            using var doc = JsonDocument.Parse(body);
            if (doc.RootElement.ValueKind != JsonValueKind.Object) return (null, null);

            string? code = null;
            if (doc.RootElement.TryGetProperty("code", out var codeEl)
                && codeEl.ValueKind == JsonValueKind.String)
                code = codeEl.GetString();

            string? requestId = null;
            if (doc.RootElement.TryGetProperty("instance", out var instEl)
                && instEl.ValueKind == JsonValueKind.String)
                requestId = instEl.GetString();

            return (code, requestId);
        }
        catch (JsonException) { return (null, null); }
    }

    /// <summary>
    /// Builds the canonical typed exception for a raw HTTP status + body (used by the search-job
    /// poll path, which reads the raw response the Kiota core hides). Mirrors <see cref="WrapApiError"/>'s
    /// status → subclass mapping.
    /// </summary>
    internal static GhostCrawlException ErrorForStatus(int status, string body)
    {
        var (code, requestId) = TryReadProblem(body);
        code ??= ErrorCodes.CodeForStatus(status);
        var retryable = ErrorCodes.Retryable(code);
        return status switch
        {
            401 => new AuthenticationException(body, code, retryable, requestId),
            402 => new PaymentRequiredException(body, code, retryable, requestId),
            422 => new InvalidRequestException(body, code, retryable, requestId),
            429 => new RateLimitException(body, code, retryable, requestId),
            >= 500 => new ApiException(status, body, code, retryable, requestId),
            _ => new GhostCrawlException(body, status, body, code, retryable, requestId),
        };
    }

    /// <summary>
    /// Innermost pipeline handler that surfaces the correct typed exception with
    /// status + body for EVERY non-2xx (190-08 fix). The pinned kiota .NET adapter
    /// otherwise drops the status/body of a non-2xx WITH a registered error model
    /// (e.g. a 429), collapsing it to a base <see cref="GhostCrawlException"/>. This
    /// reads the raw response once and throws <see cref="ErrorForStatus"/> — no
    /// re-issue, so a billable POST is never double-executed.
    /// </summary>
    private sealed class ErrorCapturingHandler : DelegatingHandler
    {
        protected override async Task<HttpResponseMessage> SendAsync(
            HttpRequestMessage request, CancellationToken cancellationToken)
        {
            var response = await base.SendAsync(request, cancellationToken).ConfigureAwait(false);
            var status = (int)response.StatusCode;
            if (status < 400)
            {
                return response;
            }
            var body = string.Empty;
            if (response.Content != null)
            {
                try
                {
                    body = await response.Content.ReadAsStringAsync().ConfigureAwait(false);
                }
                catch
                {
                    body = string.Empty;
                }
            }
            throw ErrorForStatus(status, body);
        }
    }

    /// <summary>Parses a JSON object body into a flat map; an empty/blank/non-object body yields an empty map. Never throws.</summary>
    internal static Dictionary<string, object?> ParseJsonMap(string? body)
    {
        if (string.IsNullOrWhiteSpace(body)) return new();
        try
        {
            using var doc = JsonDocument.Parse(body);
            return doc.RootElement.ValueKind == JsonValueKind.Object ? ParseElement(doc.RootElement) : new();
        }
        catch (JsonException) { return new(); }
    }

    /// <summary>
    /// Parses a <c>Retry-After</c> delta-seconds header value to a <see cref="TimeSpan"/> (≥ 0),
    /// or <c>null</c> when absent/unparseable. Only the numeric delta-seconds form is honored
    /// (the search-job poll always emits delta-seconds).
    /// </summary>
    internal static TimeSpan? ParseRetryAfter(string? raw)
    {
        if (string.IsNullOrWhiteSpace(raw)) return null;
        if (double.TryParse(raw.Trim(), System.Globalization.NumberStyles.Any,
                System.Globalization.CultureInfo.InvariantCulture, out var secs))
            return TimeSpan.FromMilliseconds(Math.Max(0, secs * 1000));
        return null;
    }

    // ── Result-channel scan ─────────────────────────────────────────────────────

    /// <summary>
    /// Scans a successful (HTTP 200) result for a <c>result</c>-channel failure — the request
    /// reached us fine but the <i>target</i> could not be scraped. Returns a
    /// <see cref="ScrapeException"/> describing the failure, or <c>null</c> when the result
    /// represents success (the common case).
    /// </summary>
    /// <remarks>
    /// This is the fully reliable, highest-value path: the body is an in-hand HTTP-200 dictionary.
    /// A failure is recognised when a <c>code</c> is present (in <c>result_error</c> or at the top
    /// level) or when <c>ok</c> is explicitly <c>false</c>.
    /// </remarks>
    internal static ScrapeException? ScanResultError(Dictionary<string, object?> result)
    {
        if (result is null || result.Count == 0) return null;

        // Descend into a `results` envelope (scrape/extract wrap per-URL results) —
        // the target failure lives on the INNER result, not the envelope top level.
        if (result.TryGetValue("results", out var innerObj) && innerObj is List<object?> rows)
        {
            foreach (var row in rows)
            {
                if (row is Dictionary<string, object?> rowMap)
                {
                    var se = ScanResultError(rowMap);
                    if (se is not null) return se;
                }
            }
            return null;
        }

        string? code = null;
        bool? errRetryable = null;   // retryable as reported inside result_error, if present
        int? targetStatus = null;

        // Preferred shape: a nested result_error object.
        if (result.TryGetValue("result_error", out var reObj)
            && reObj is Dictionary<string, object?> re)
        {
            if (re.TryGetValue("code", out var cv) && cv is string cs) code = cs;
            if (re.TryGetValue("retryable", out var rv) && rv is bool rb) errRetryable = rb;
            if (re.TryGetValue("target_status", out var tsv)) targetStatus = ToNullableInt(tsv);
        }

        // Fallback: a top-level code, but only if it names a result-channel code.
        if (code is null
            && result.TryGetValue("code", out var topCode)
            && topCode is string tcs
            && ErrorCodes.IsResultCode(tcs))
        {
            code = tcs;
        }

        var okFalse = result.TryGetValue("ok", out var okv) && okv is bool okb && !okb;
        // The flat markdown-build envelope reports a target failure ONLY via
        // status="failed" (no ok/result_error) — don't count it as a success.
        var statusFailed = result.TryGetValue("status", out var sv) && sv is string ss && ss == "failed";
        var failed = code is not null || okFalse || statusFailed;
        if (!failed) return null;

        // ok:false with no explicit code → nothing came back.
        code ??= ErrorCodes.EmptyContent;

        var retryable = errRetryable ?? ErrorCodes.Retryable(code);

        var requestId = result.GetValueOrDefault("request_id") as string;

        // Fall back to a top-level target_status if the nested one was absent.
        targetStatus ??= ToNullableInt(result.GetValueOrDefault("target_status"));

        return new ScrapeException(ResultMessageFor(code), code, retryable, requestId, targetStatus);
    }

    /// <summary>
    /// Ensures the scrape result exposes a stable <c>content</c> key holding the rendered page,
    /// regardless of which format-specific key (<c>markdown</c>/<c>html</c>/<c>text</c>) the API used.
    /// The original format-specific key is preserved, so this is fully backward compatible.
    /// No-op when the result already carries <c>content</c> or when no string body is present.
    /// </summary>
    private static void NormalizeScrapeContent(Dictionary<string, object?> result)
    {
        if (result is null || result.ContainsKey("content")) return;

        // Prefer the key named by the response's own `format` field, if it points at a string.
        if (result.TryGetValue("format", out var fmtObj) && fmtObj is string fmt
            && result.TryGetValue(fmt, out var v) && v is string s)
        {
            result["content"] = s;
            return;
        }

        // Otherwise fall back to the first known format-specific key that holds a string.
        foreach (var key in new[] { "markdown", "html", "text" })
        {
            if (result.TryGetValue(key, out var val) && val is string vs)
            {
                result["content"] = vs;
                return;
            }
        }
    }

    /// <summary>Short, customer-facing message for a result-channel code.</summary>
    private static string ResultMessageFor(string code) => code switch
    {
        ErrorCodes.Blocked => "The target site blocked the request — retry with a different identity or proxy.",
        ErrorCodes.CaptchaRequired => "The target presented a CAPTCHA.",
        ErrorCodes.TargetHttpError => "The target returned an HTTP error.",
        ErrorCodes.NavigationFailed => "Could not reach the target.",
        ErrorCodes.EmptyContent => "No extractable content was returned.",
        _ => $"Scrape failed: {code}",
    };

    /// <summary>
    /// Coerces a JSON-decoded numeric value (which may arrive as <see cref="long"/>,
    /// <see cref="int"/>, <see cref="double"/>, or a numeric string) into an int, or <c>null</c>.
    /// </summary>
    private static int? ToNullableInt(object? value) => value switch
    {
        null => null,
        int i => i,
        long l => (int)l,
        double d => (int)d,
        string s => int.TryParse(s, out var p) ? p : null,
        _ => null,
    };

    // ── Response helpers ──────────────────────────────────────────────────────

    internal static Dictionary<string, object?> UntypedNodeToDict(UntypedNode? node)
    {
        if (node is null) return new();
        var val = UntypedToAny(node);
        return val is Dictionary<string, object?> d ? d : new();
    }

    internal static object? UntypedToAny(UntypedNode? node)
    {
        return node switch
        {
            null => null,
            UntypedObject obj => BuildDict(obj),
            UntypedArray arr => BuildList(arr),
            UntypedString s => s.GetValue(),
            UntypedInteger i => i.GetValue(),
            UntypedDouble d => d.GetValue(),
            UntypedBoolean b => b.GetValue(),
            _ => null,
        };
    }

    private static Dictionary<string, object?> BuildDict(UntypedObject obj)
    {
        var props = obj.GetValue();
        if (props is null) return new();
        var result = new Dictionary<string, object?>(props.Count);
        foreach (var (k, v) in props) result[k] = UntypedToAny(v);
        return result;
    }

    private static List<object?> BuildList(UntypedArray arr)
    {
        var items = arr.GetValue();
        if (items is null) return new();
        var result = new List<object?>();
        foreach (var item in items) result.Add(UntypedToAny(item));
        return result;
    }

    internal static Dictionary<string, object?> ParsableToDict(KiotaParsable? p)
    {
        if (p is null) return new();
        try
        {
            using var ms = new MemoryStream();
            var writer = new Microsoft.Kiota.Serialization.Json.JsonSerializationWriter();
            writer.WriteObjectValue(null, p);
            using var stream = writer.GetSerializedContent();
            using var doc = JsonDocument.Parse(stream);
            return ParseElement(doc.RootElement);
        }
        catch { return new(); }
    }

    private static Dictionary<string, object?> ParseElement(JsonElement elem)
    {
        var result = new Dictionary<string, object?>();
        if (elem.ValueKind != JsonValueKind.Object) return result;
        foreach (var prop in elem.EnumerateObject())
            result[prop.Name] = ParseValue(prop.Value);
        return result;
    }

    private static object? ParseValue(JsonElement v) => v.ValueKind switch
    {
        JsonValueKind.String => v.GetString(),
        JsonValueKind.Number => v.TryGetInt64(out var i) ? (object?)i : v.GetDouble(),
        JsonValueKind.True => true,
        JsonValueKind.False => false,
        JsonValueKind.Null => null,
        JsonValueKind.Object => ParseElement(v),
        JsonValueKind.Array => ParseArray(v),
        _ => null,
    };

    private static List<object?> ParseArray(JsonElement arr)
    {
        var result = new List<object?>();
        foreach (var item in arr.EnumerateArray()) result.Add(ParseValue(item));
        return result;
    }

    // ── Top-level facade methods ──────────────────────────────────────────────

    /// <summary>
    /// Scrapes a URL and returns rendered content.
    /// Delegates to POST /v1/scrape via the generated ScrapeRequestBuilder.
    /// </summary>
    /// <param name="raiseOnResultError">
    ///   When <c>true</c> (the default), a <c>result</c>-channel failure (the target was blocked,
    ///   presented a CAPTCHA, etc.) is raised as a <see cref="ScrapeException"/>. Set <c>false</c>
    ///   to receive the raw result dictionary and inspect <c>ok</c>/<c>result_error</c> yourself.
    /// </param>
    public async Task<ScrapeResult> ScrapeAsync(
        string url,
        Dictionary<string, object?>? extra = null,
        bool raiseOnResultError = true,
        CancellationToken cancellationToken = default)
    {
        ArgumentNullException.ThrowIfNullOrEmpty(url);
        var body = new GeneratedModels.ScrapeRequest();
        body.AdditionalData = new Dictionary<string, object?>
        {
            ["url"] = url,
            ["format"] = "markdown",
            ["engine"] = "auto",
            ["javascript_enabled"] = true,
        };
        if (extra is not null) foreach (var (k, v) in extra) body.AdditionalData[k] = v;
        try
        {
            // 2.2.3: the corrected spec types POST /v1/scrape as ScrapeResult (a Parsable),
            // so PostAsync now returns a typed model rather than an UntypedNode. Serialize it
            // through the Parsable→dict converter (the untyped path no longer type-checks).
            var result = await _v1.Scrape.PostAsync(body, cancellationToken: cancellationToken);
            var dict = ParsableToDict(result);
            if (raiseOnResultError)
            {
                var se = ScanResultError(dict);
                if (se != null) throw se;
            }
            NormalizeScrapeContent(dict);
            return new ScrapeResult(dict);   // typed record + IDictionary view; never the raw builder
        }
        catch (Exception ex) { throw WrapApiError(ex); }
    }

    /// <summary>
    /// Searches the web and returns results.
    /// Delegates to POST /v1/search via the generated SearchRequestBuilder.
    /// </summary>
    /// <param name="providerKey">
    ///   Your own search-backend API key (BYO; GhostCrawl charges no markup). When
    ///   non-null it is sent as the <c>X-Provider-Authorization: Bearer &lt;providerKey&gt;</c>
    ///   header the backend requires. Without it the API replies
    ///   <c>401 search_backend_key_missing</c>.
    /// </param>
    public async Task<SearchResult> SearchAsync(
        string query,
        Dictionary<string, object?>? extra = null,
        string? providerKey = null,
        CancellationToken cancellationToken = default)
    {
        ArgumentNullException.ThrowIfNullOrEmpty(query);
        var body = new GeneratedModels.SearchRequest();
        body.AdditionalData = new Dictionary<string, object?>
        {
            ["query"] = query,
            ["engine"] = "google",
            ["limit"] = 10,
        };
        if (extra is not null) foreach (var (k, v) in extra) body.AdditionalData[k] = v;
        // The effective engine (a caller override in extra wins over the default).
        var engine = body.AdditionalData.TryGetValue("engine", out var ev) && ev is string es ? es : "google";
        try
        {
            var result = providerKey is null
                ? await _v1.Search.PostAsync(body, cancellationToken: cancellationToken)
                : await _v1.Search.PostAsync(
                    body,
                    cfg => cfg.Headers.Add("X-Provider-Authorization", $"Bearer {providerKey}"),
                    cancellationToken);
            return FinalizeSearch(UntypedNodeToDict(result), query, engine);
        }
        catch (Exception ex) { throw WrapApiError(ex); }
    }

    // ── search(wait=) — SDK-owned bounded client poll ────────────────────

    /// <summary>Terminal search-job states (mirrors the python/java/php <c>_search_poll</c> contract).</summary>
    private static readonly HashSet<string> SearchTerminalStates =
        new(StringComparer.Ordinal) { "completed", "done", "failed", "cancelled", "error" };

    /// <summary>Overall client-side wait budget when the server supplies no bound.</summary>
    public static readonly TimeSpan SearchDefaultWaitTimeout = TimeSpan.FromSeconds(300);

    /// <summary>Fallback inter-poll interval when the server sends no <c>Retry-After</c>.</summary>
    private static readonly TimeSpan SearchDefaultPollInterval = TimeSpan.FromSeconds(3);

    private static bool SearchIsTerminal(Dictionary<string, object?> job) =>
        job.TryGetValue("status", out var s) && s is string ss && SearchTerminalStates.Contains(ss);

    /// <summary>
    /// Guarantees a stable <c>search</c> result shape: injects the caller's
    /// <c>query</c>/<c>engine</c> when the payload omits them (a cold-rotation running
    /// handle has none — only the SDK knows them), so every search return (warm
    /// <c>200</c>, <c>wait=false</c> handle, timed-out poll) carries <c>query</c>/<c>engine</c>.
    /// The model constructor adds the non-null <c>Results</c> guarantee. Mirrors the
    /// Python <c>_finalize_search</c> helper.
    /// </summary>
    private static SearchResult FinalizeSearch(Dictionary<string, object?>? data, string query, string engine)
    {
        var d = data is not null ? new Dictionary<string, object?>(data) : new Dictionary<string, object?>();
        if (!(d.TryGetValue("query", out var q) && q is string qs && qs.Length > 0))
            d["query"] = query;
        if (!d.ContainsKey("engine")) d["engine"] = engine;
        return new SearchResult(d);
    }

    /// <summary>
    /// Searches the web, optionally blocking until the search job is terminal.
    /// </summary>
    /// <remarks>
    /// When <see cref="SearchOptions.Wait"/> is <c>true</c> this is the one-call replacement for a
    /// hand-written poll loop: <c>/v1/search</c> on a <i>warm</i> rotation returns results
    /// immediately (returned as-is); on a <i>cold</i> rotation it returns a running job carrying a
    /// <c>poll_url</c> and the SDK then owns a bounded client-side poll of that URL honoring
    /// <c>Retry-After</c> and a deadline (terminal on a <c>200</c> result or a <c>404</c>),
    /// respecting <paramref name="cancellationToken"/>. Same <c>wait</c> DX as crawl, different
    /// mechanism (crawl blocks server-side; search polls client-side).
    /// </remarks>
    public Task<SearchResult> SearchAsync(
        string query, SearchOptions options, CancellationToken cancellationToken = default)
    {
        ArgumentNullException.ThrowIfNull(options);
        return options.Wait
            ? SearchAndWaitAsync(query, options.Extra, options.ProviderKey, options.Timeout, cancellationToken)
            : SearchAsync(query, options.Extra, options.ProviderKey, cancellationToken);
    }

    /// <summary>
    /// Searches and blocks until the search job is terminal via an SDK-owned bounded poll.
    /// </summary>
    public async Task<SearchResult> SearchAndWaitAsync(
        string query,
        Dictionary<string, object?>? extra = null,
        string? providerKey = null,
        TimeSpan? timeout = null,
        CancellationToken cancellationToken = default)
    {
        var initial = await SearchAsync(query, extra, providerKey, cancellationToken);
        var job = new Dictionary<string, object?>(initial.AsMap());
        // Warm path — the backend already returned results (no poll handle), or the job is already
        // terminal: nothing to poll.
        var pollUrl = job.GetValueOrDefault("poll_url") as string;
        if (string.IsNullOrEmpty(pollUrl) || SearchIsTerminal(job))
            return initial;
        // A timed-out poll returns the raw running handle (no "query"); finalize
        // re-injects the caller's query + effective engine for a stable shape.
        var engine = extra is not null && extra.TryGetValue("engine", out var ev) && ev is string es ? es : "google";
        return FinalizeSearch(await PollSearchJobAsync(job, providerKey, timeout, cancellationToken), query, engine);
    }

    /// <summary>
    /// Bounded client-side poll of a cold search job to a terminal result.
    /// Follows the job's <c>poll_url</c> (falling back to <c>/v1/search/jobs/{job_id}</c>), honoring
    /// <c>Retry-After</c> between polls, bounded by an explicit <paramref name="timeout"/> /
    /// <c>poll_max_seconds</c> / <see cref="SearchDefaultWaitTimeout"/>. A terminal <c>200</c> (or a
    /// terminal <c>status</c>) is done; a <c>404</c> is terminal when <c>poll_terminal_on_404</c>
    /// (default true), surfaced as a typed error; the latest non-terminal record is returned if the
    /// deadline elapses first. Uses the client's <see cref="HttpClient"/> directly so it sees the raw
    /// status + headers the Kiota core hides, adding the same Bearer auth.
    /// </summary>
    private async Task<Dictionary<string, object?>> PollSearchJobAsync(
        Dictionary<string, object?> job, string? providerKey, TimeSpan? timeout, CancellationToken ct)
    {
        var pollUrl = job.GetValueOrDefault("poll_url") as string;
        if (string.IsNullOrEmpty(pollUrl))
        {
            var jobId = (job.GetValueOrDefault("job_id") ?? job.GetValueOrDefault("id")) as string;
            if (string.IsNullOrEmpty(jobId)) return job;
            pollUrl = $"{_baseUrl}{SearchJobsPath}/{Uri.EscapeDataString(jobId)}";
        }
        var url = pollUrl!.StartsWith("http://") || pollUrl.StartsWith("https://")
            ? pollUrl
            : $"{_baseUrl}/{pollUrl.TrimStart('/')}";

        var terminalOn404 = !(job.TryGetValue("poll_terminal_on_404", out var t404) && t404 is bool tb && !tb);
        TimeSpan budget = timeout
            ?? (ToNullableInt(job.GetValueOrDefault("poll_max_seconds")) is int pmi
                ? TimeSpan.FromSeconds(pmi)
                : SearchDefaultWaitTimeout);

        var deadline = DateTime.UtcNow + budget;
        var latest = job;
        TimeSpan? retryAfter = null;

        while (true)
        {
            ct.ThrowIfCancellationRequested();
            var remaining = deadline - DateTime.UtcNow;
            if (remaining <= TimeSpan.Zero) return latest;

            var waitFor = retryAfter ?? SearchDefaultPollInterval;
            if (waitFor > remaining) waitFor = remaining;
            if (waitFor > TimeSpan.Zero) await Task.Delay(waitFor, ct);

            using var req = new HttpRequestMessage(HttpMethod.Get, url);
            req.Headers.TryAddWithoutValidation("Authorization", $"Bearer {_token}");
            req.Headers.TryAddWithoutValidation("Accept", "application/json");
            if (providerKey is not null)
                req.Headers.TryAddWithoutValidation("X-Provider-Authorization", $"Bearer {providerKey}");

            HttpResponseMessage resp;
            try { resp = await _http.SendAsync(req, ct); }
            catch (OperationCanceledException) { throw; }
            catch (Exception ex) { throw WrapApiError(ex); }

            using (resp)
            {
                var status = (int)resp.StatusCode;
                var text = await resp.Content.ReadAsStringAsync(ct);
                if (status == 404)
                {
                    if (terminalOn404) throw ErrorForStatus(404, text);
                    return latest;
                }
                if (status >= 400) throw ErrorForStatus(status, text);

                var data = ParseJsonMap(text);
                if (status == 200 || SearchIsTerminal(data))
                    return data.Count == 0 ? latest : data;
                if (data.Count > 0) latest = data;
                retryAfter = ParseRetryAfter(
                    resp.Headers.TryGetValues("Retry-After", out var vals)
                        ? System.Linq.Enumerable.FirstOrDefault(vals)
                        : null);
            }
        }
    }

    /// <summary>
    /// Extracts structured data from a URL using a JSON Schema.
    /// Delegates to POST /v1/extract via the generated ExtractRequestBuilder.
    /// </summary>
    /// <param name="raiseOnResultError">
    ///   When <c>true</c> (the default), a <c>result</c>-channel failure is raised as a
    ///   <see cref="ScrapeException"/>. Set <c>false</c> to receive the raw result dictionary.
    /// </param>
    public async Task<Dictionary<string, object?>> ExtractAsync(
        string url,
        Dictionary<string, object?> schema,
        Dictionary<string, object?>? extra = null,
        bool raiseOnResultError = true,
        CancellationToken cancellationToken = default)
    {
        ArgumentNullException.ThrowIfNullOrEmpty(url);
        ArgumentNullException.ThrowIfNull(schema);
        var body = new GeneratedModels.ExtractRequest();
        body.AdditionalData = new Dictionary<string, object?>
        {
            ["url"] = url,
            ["schema"] = schema,
        };
        if (extra is not null) foreach (var (k, v) in extra) body.AdditionalData[k] = v;
        try
        {
            var result = await _v1.Extract.PostAsExtractPostResponseAsync(body, cancellationToken: cancellationToken);
            var dict = ParsableToDict(result);
            if (raiseOnResultError)
            {
                var se = ScanResultError(dict);
                if (se != null) throw se;
            }
            return dict;
        }
        catch (Exception ex) { throw WrapApiError(ex); }
    }

    /// <summary>
    /// Starts a deep crawl from a seed URL.
    /// Delegates to POST /v1/crawl/deep via the generated DeepRequestBuilder.
    /// </summary>
    /// <param name="raiseOnResultError">
    ///   When <c>true</c> (the default), a <c>result</c>-channel failure is raised as a
    ///   <see cref="ScrapeException"/>. Set <c>false</c> to receive the raw result dictionary.
    /// </param>
    public async Task<CrawlRun> CrawlAsync(
        string url,
        Dictionary<string, object?>? extra = null,
        bool raiseOnResultError = true,
        CancellationToken cancellationToken = default)
    {
        ArgumentNullException.ThrowIfNullOrEmpty(url);
        var body = new GeneratedModels.DeepCrawlBody();
        body.AdditionalData = new Dictionary<string, object?>
        {
            ["seed_urls"] = new[] { url },
            ["max_depth"] = 2,
            ["max_urls"] = 100,
        };
        if (extra is not null) foreach (var (k, v) in extra) body.AdditionalData[k] = v;
        try
        {
            var result = await _v1.Crawl.Deep.PostAsync(body, cancellationToken: cancellationToken);
            var dict = UntypedNodeToDict(result);
            if (raiseOnResultError)
            {
                var se = ScanResultError(dict);
                if (se != null) throw se;
            }
            return new CrawlRun(dict);
        }
        catch (Exception ex) { throw WrapApiError(ex); }
    }

    /// <summary>
    /// Maps all URLs reachable from a seed URL.
    /// Delegates to POST /v1/map via the generated MapRequestBuilder.
    /// </summary>
    public async Task<SearchResult> MapAsync(
        string url,
        Dictionary<string, object?>? extra = null,
        CancellationToken cancellationToken = default)
    {
        ArgumentNullException.ThrowIfNullOrEmpty(url);
        var body = new GeneratedModels.MapBody();
        body.AdditionalData = new Dictionary<string, object?> { ["url"] = url };
        if (extra is not null) foreach (var (k, v) in extra) body.AdditionalData[k] = v;
        try
        {
            var result = await _v1.Map.PostAsync(body, cancellationToken: cancellationToken);
            // map lane returns a "search"-shaped collection of the site's links (surface contract).
            // The /v1/map payload carries the URL list under "links"; alias to "results".
            var dict = ParsableToDict(result);
            if (!dict.ContainsKey("results") && dict.ContainsKey("links")) dict["results"] = dict["links"];
            return new SearchResult(dict);
        }
        catch (Exception ex) { throw WrapApiError(ex); }
    }

    /// <summary>
    /// Renders a URL to a PDF document and returns the raw <c>application/pdf</c> bytes.
    /// Delegates to POST /v1/pdf.
    /// </summary>
    /// <remarks>
    /// Unlike the JSON endpoints, <c>/v1/pdf</c> responds with binary, so this returns
    /// the bytes verbatim (ready to write to disk) rather than a decoded dictionary:
    /// <code>
    /// var pdf = await client.PdfAsync("https://example.com");
    /// await File.WriteAllBytesAsync("page.pdf", pdf);
    /// </code>
    /// PDF output is produced by the PDF-capable engine for any requested engine; a Firefox or WebKit identity
    /// is served real PDF bytes (capability-pinned) The route has no generated
    /// typed builder (it serves binary, not a modeled JSON envelope), so this hand-builds
    /// a <see cref="RequestInformation"/> and routes it through the SAME adapter
    /// (Bearer token + base URL + transport) as the modeled calls.
    /// </remarks>
    public async Task<byte[]> PdfAsync(
        string url,
        string paperFormat = "a4",
        bool landscape = false,
        string engine = "auto",
        Dictionary<string, object?>? extra = null,
        CancellationToken cancellationToken = default)
    {
        ArgumentNullException.ThrowIfNullOrEmpty(url);
        var body = new Dictionary<string, object?>
        {
            ["url"] = url,
            ["paper_format"] = paperFormat,
            ["landscape"] = landscape,
            ["engine"] = engine,
        };
        if (extra is not null) foreach (var (k, v) in extra) body[k] = v;

        var requestInfo = new RequestInformation(Method.POST, "{+baseurl}/v1/pdf",
            new Dictionary<string, object> { ["baseurl"] = _baseUrl });
        requestInfo.Headers.TryAdd("Accept", "application/pdf");
        requestInfo.SetStreamContent(
            new MemoryStream(JsonSerializer.SerializeToUtf8Bytes(body)), "application/json");
        try
        {
            var stream = await _adapter.SendPrimitiveAsync<Stream>(
                requestInfo, cancellationToken: cancellationToken);
            if (stream is null) return Array.Empty<byte>();
            await using (stream)
            {
                using var ms = new MemoryStream();
                await stream.CopyToAsync(ms, cancellationToken);
                return ms.ToArray();
            }
        }
        catch (Exception ex) { throw WrapApiError(ex); }
    }

    /// <summary>
    /// Raw authenticated JSON dispatch for routes without a generated typed builder
    /// (<c>/v1/content</c>, <c>/v1/storage-states</c>).
    /// Routes through the SAME Kiota adapter (Bearer token + base URL + transport) as the
    /// modeled calls — mirrors <see cref="PdfAsync"/>, but with a JSON <c>Accept</c> + decode.
    /// Non-2xx responses surface through the adapter as a Kiota <c>ApiException</c>, mapped by
    /// <see cref="WrapApiError"/> at the call site. Never throws on its own.
    /// </summary>
    private async Task<Dictionary<string, object?>> SendJsonAsync(
        Method method, string path, Dictionary<string, object?>? body,
        CancellationToken cancellationToken)
    {
        var requestInfo = new RequestInformation(method, "{+baseurl}" + path,
            new Dictionary<string, object> { ["baseurl"] = _baseUrl });
        requestInfo.Headers.TryAdd("Accept", "application/json");
        if (body is not null)
            requestInfo.SetStreamContent(
                new MemoryStream(JsonSerializer.SerializeToUtf8Bytes(body)), "application/json");

        var stream = await _adapter.SendPrimitiveAsync<Stream>(
            requestInfo, cancellationToken: cancellationToken);
        if (stream is null) return new();
        await using (stream)
        {
            using var ms = new MemoryStream();
            await stream.CopyToAsync(ms, cancellationToken);
            var bytes = ms.ToArray();
            if (bytes.Length == 0) return new();
            using var doc = JsonDocument.Parse(bytes);
            return doc.RootElement.ValueKind == JsonValueKind.Object
                ? ParseElement(doc.RootElement)
                : new() { ["data"] = ParseValue(doc.RootElement) };
        }
    }

    /// <summary>
    /// Shared authenticated JSON dispatch for the full-surface facade methods and sub-clients
    /// (cdp/*, page/*, downloads/*, storage-states/*, sessions lifecycle, recordings.visual.*,
    /// webhooks deliveries/retry, me/usage, scrape/batch, search/jobs, crawl/deep status).
    /// Routes through the SAME Kiota adapter (Bearer + base URL + branded UA + transport) as the
    /// modeled calls — the C# analog of java's <c>rawJsonRequest</c> — and maps any non-2xx through
    /// <see cref="WrapApiError"/>. MANDATORY DELEGATION: never a hand-rolled HTTP client.
    /// </summary>
    internal async Task<Dictionary<string, object?>> RawJsonAsync(
        Method method, string path, Dictionary<string, object?>? body = null,
        CancellationToken cancellationToken = default)
    {
        try { return await SendJsonAsync(method, path, body, cancellationToken); }
        catch (Exception ex) { throw WrapApiError(ex); }
    }

    // ── Full-surface top-level methods ───────────────────────

    /// <summary>
    /// Returns the authenticated account/identity summary. Delegates to GET /v1/me.
    /// </summary>
    public Task<Dictionary<string, object?>> MeAsync(CancellationToken cancellationToken = default)
        => RawJsonAsync(Method.GET, "/v1/me", null, cancellationToken);

    /// <summary>
    /// Returns the account's usage / quota-visibility summary. Delegates to GET /v1/me/usage.
    /// An optional <paramref name="period"/> (e.g.
    /// <c>month</c>/<c>day</c>) is passed as a query parameter.
    /// </summary>
    public Task<Dictionary<string, object?>> UsageAsync(
        string? period = null, CancellationToken cancellationToken = default)
    {
        var path = string.IsNullOrEmpty(period)
            ? "/v1/me/usage"
            : $"/v1/me/usage?period={Uri.EscapeDataString(period!)}";
        return RawJsonAsync(Method.GET, path, null, cancellationToken);
    }

    /// <summary>
    /// Returns the customer-safe persona for a running session. Delegates to
    /// GET /v1/me/identities/{session_id}/persona. Whitelist display shape only
    /// (device_class / os_class / browser_class / locale) — never a raw
    /// user-agent or any internal detail. Session-scoped, distinct from the
    /// account-level <see cref="MeAsync"/>. An unknown session yields a not-found error.
    /// </summary>
    public Task<Dictionary<string, object?>> SessionPersonaAsync(
        string sessionId, CancellationToken cancellationToken = default)
    {
        ArgumentNullException.ThrowIfNullOrEmpty(sessionId);
        return RawJsonAsync(
            Method.GET,
            $"/v1/me/identities/{Uri.EscapeDataString(sessionId)}/persona",
            null, cancellationToken);
    }

    /// <summary>
    /// Submits a batch of URLs to scrape in one request. Delegates to POST /v1/scrape/batch.
    /// </summary>
    public Task<Dictionary<string, object?>> ScrapeBatchAsync(
        IEnumerable<string> urls, Dictionary<string, object?>? extra = null,
        CancellationToken cancellationToken = default)
    {
        ArgumentNullException.ThrowIfNull(urls);
        var body = new Dictionary<string, object?> { ["urls"] = new List<object?>(urls) };
        if (extra is not null) foreach (var (k, v) in extra) body[k] = v;
        return RawJsonAsync(Method.POST, "/v1/scrape/batch", body, cancellationToken);
    }

    /// <summary>
    /// Fetches a search job's current state by id. Delegates to GET /v1/search/jobs/{job_id}.
    /// </summary>
    public Task<Dictionary<string, object?>> SearchJobAsync(
        string jobId, CancellationToken cancellationToken = default)
    {
        ArgumentNullException.ThrowIfNullOrEmpty(jobId);
        return RawJsonAsync(Method.GET, $"/v1/search/jobs/{Uri.EscapeDataString(jobId)}", null, cancellationToken);
    }

    /// <summary>
    /// Fetches a deep-crawl run's status by id. Delegates to GET /v1/crawl/deep/{run_id}.
    /// </summary>
    public Task<Dictionary<string, object?>> CrawlStatusAsync(
        string runId, CancellationToken cancellationToken = default)
    {
        ArgumentNullException.ThrowIfNullOrEmpty(runId);
        return RawJsonAsync(Method.GET, $"/v1/crawl/deep/{Uri.EscapeDataString(runId)}", null, cancellationToken);
    }

    /// <summary>
    /// Renders a URL and returns the rendered-content envelope as a dictionary.
    /// Delegates to POST /v1/content (<c>Accept: application/json</c>), returning the decoded
    /// JSON body (<c>{url, status, format, status_code, content, bytes, …}</c>).
    /// </summary>
    /// <remarks>
    /// <c>/v1/content</c> is a real dedicated route (a thin wrapper over the scrape dispatcher,
    /// gated identically to <c>/v1/scrape</c>). It has no generated typed builder, so this
    /// hand-builds a <see cref="RequestInformation"/> and routes it through the SAME adapter as
    /// the modeled calls (mirrors <see cref="PdfAsync"/>, JSON at the end).
    /// </remarks>
    public async Task<ScrapeResult> ContentAsync(
        string url,
        string engine = "auto",
        Dictionary<string, object?>? extra = null,
        CancellationToken cancellationToken = default)
    {
        ArgumentNullException.ThrowIfNullOrEmpty(url);
        var body = new Dictionary<string, object?> { ["url"] = url, ["engine"] = engine };
        if (extra is not null) foreach (var (k, v) in extra) body[k] = v;
        try
        {
            var dict = await SendJsonAsync(Method.POST, "/v1/content", body, cancellationToken);
            NormalizeScrapeContent(dict);
            return new ScrapeResult(dict);   // content lane == scrape lane (surface contract)
        }
        catch (Exception ex) { throw WrapApiError(ex); }
    }

    /// <summary>
    /// Captures a URL as an image and returns the raw <c>image/png</c> bytes.
    /// Delegates to POST /v1/screenshot.
    /// </summary>
    /// <remarks>
    /// Like <c>/v1/pdf</c>, <c>/v1/screenshot</c> responds with binary (PNG by default), so this
    /// returns the bytes verbatim (ready to write to disk) rather than a decoded dictionary:
    /// <code>
    /// var png = await client.ScreenshotAsync("https://example.com");
    /// await File.WriteAllBytesAsync("page.png", png);
    /// </code>
    /// The route has no generated typed builder (it serves binary), so this hand-builds a
    /// <see cref="RequestInformation"/> and routes it through the SAME adapter as the modeled
    /// calls — mirrors <see cref="PdfAsync"/> exactly, swapping the <c>Accept</c> for <c>image/png</c>.
    /// </remarks>
    public async Task<byte[]> ScreenshotAsync(
        string url,
        string format = "png",
        bool fullPage = false,
        string? screenshotSelector = null,
        Dictionary<string, object?>? extra = null,
        CancellationToken cancellationToken = default)
    {
        ArgumentNullException.ThrowIfNullOrEmpty(url);
        var body = new Dictionary<string, object?>
        {
            ["url"] = url,
            ["format"] = format,
            ["full_page"] = fullPage,
        };
        if (!string.IsNullOrEmpty(screenshotSelector)) body["screenshot_selector"] = screenshotSelector;
        if (extra is not null) foreach (var (k, v) in extra) body[k] = v;

        var requestInfo = new RequestInformation(Method.POST, "{+baseurl}/v1/screenshot",
            new Dictionary<string, object> { ["baseurl"] = _baseUrl });
        requestInfo.Headers.TryAdd("Accept", "image/png");
        requestInfo.SetStreamContent(
            new MemoryStream(JsonSerializer.SerializeToUtf8Bytes(body)), "application/json");
        try
        {
            var stream = await _adapter.SendPrimitiveAsync<Stream>(
                requestInfo, cancellationToken: cancellationToken);
            if (stream is null) return Array.Empty<byte>();
            await using (stream)
            {
                using var ms = new MemoryStream();
                await stream.CopyToAsync(ms, cancellationToken);
                return ms.ToArray();
            }
        }
        catch (Exception ex) { throw WrapApiError(ex); }
    }

    /// <summary>
    /// Runs an autonomous agent task from a natural-language instruction.
    /// Delegates to POST /v1/agent. Bearer-authed. Builds
    /// <c>{"task": {"instruction": …, "start_url": …}}</c>, merging <paramref name="providerConfig"/>
    /// (a BYO agent-LLM provider config) when supplied.
    /// </summary>
    /// <remarks>
    /// The agent endpoint is account-gated (<c>require_agent_enabled()</c>, default off): user
    /// keys receive an honest <c>404 application/problem+json</c>. This is the documented expected
    /// contract, so this method does <b>NOT</b> throw on that 404 — it returns the problem+json body
    /// as a dictionary (carrying <c>detail</c>), letting the caller branch on it. The agent LLM loop
    /// itself is BYO / not-hosted. Any non-404 error surfaces via <see cref="WrapApiError"/>.
    /// </remarks>
    public Task<Dictionary<string, object?>> AgentAsync(
        string url,
        string instruction,
        Dictionary<string, object?>? providerConfig = null,
        CancellationToken cancellationToken = default)
    {
        ArgumentNullException.ThrowIfNullOrEmpty(url);
        ArgumentNullException.ThrowIfNullOrEmpty(instruction);
        var task = new Dictionary<string, object?>
        {
            ["task"] = new Dictionary<string, object?>
            {
                ["instruction"] = instruction,
                ["start_url"] = url,
            },
        };
        if (providerConfig is not null) task["provider_config"] = providerConfig;
        return AgentAsync(task, cancellationToken);
    }

    /// <summary>
    /// Runs an autonomous agent task with a fully-specified request body.
    /// Delegates to POST /v1/agent. See <see cref="AgentAsync(string, string, Dictionary{string, object}, CancellationToken)"/>
    /// for the capability-gated 404 → return-dict (do-not-throw) contract.
    /// </summary>
    public async Task<Dictionary<string, object?>> AgentAsync(
        Dictionary<string, object?> task,
        CancellationToken cancellationToken = default)
    {
        ArgumentNullException.ThrowIfNull(task);
        var requestInfo = new RequestInformation(Method.POST, "{+baseurl}/v1/agent",
            new Dictionary<string, object> { ["baseurl"] = _baseUrl });
        requestInfo.Headers.TryAdd("Accept", "application/json");
        requestInfo.SetStreamContent(
            new MemoryStream(JsonSerializer.SerializeToUtf8Bytes(task)), "application/json");
        try
        {
            var stream = await _adapter.SendPrimitiveAsync<Stream>(
                requestInfo, cancellationToken: cancellationToken);
            if (stream is null) return new();
            await using (stream)
            {
                using var ms = new MemoryStream();
                await stream.CopyToAsync(ms, cancellationToken);
                var bytes = ms.ToArray();
                if (bytes.Length == 0) return new();
                using var doc = JsonDocument.Parse(bytes);
                return doc.RootElement.ValueKind == JsonValueKind.Object
                    ? ParseElement(doc.RootElement)
                    : new();
            }
        }
        catch (Microsoft.Kiota.Abstractions.ApiException ae) when (ae.ResponseStatusCode == 404)
        {
            // Account-gated: a 404 is the documented expected contract (require_agent_enabled
            // default off). Return the problem+json body as a dict (carrying "detail") — do NOT
            // throw — so the caller branches on it. Kiota often drops the body for an unmapped
            // status, so parse the message when it is JSON, else synthesize the honest gated
            // marker. The runner records the TRUE status (404), never laundered as a 2xx.
            var result = new Dictionary<string, object?>();
            var msg = ae.Message;
            if (!string.IsNullOrEmpty(msg))
            {
                try
                {
                    using var doc = JsonDocument.Parse(msg);
                    if (doc.RootElement.ValueKind == JsonValueKind.Object)
                        foreach (var kv in ParseElement(doc.RootElement)) result[kv.Key] = kv.Value;
                }
                catch (JsonException) { /* body was not JSON — fall through to the marker */ }
            }
            if (!result.ContainsKey("detail"))
                result["detail"] = "agent endpoint not available (account-gated: require_agent_enabled)";
            if (!result.ContainsKey("status")) result["status"] = 404;
            return result;
        }
        catch (Exception ex) { throw WrapApiError(ex); }
    }

    /// <summary>
    /// Lists the persisted session storage-states (attach/detach state persistence).
    /// Delegates to GET /v1/storage-states. Parity with the go/java/python/node SDKs' storageStates().
    /// </summary>
    public async Task<Dictionary<string, object?>> StorageStatesAsync(
        CancellationToken cancellationToken = default)
    {
        try { return await SendJsonAsync(Method.GET, "/v1/storage-states", null, cancellationToken); }
        catch (Exception ex) { throw WrapApiError(ex); }
    }

    public void Dispose()
    {
        // We own the HttpClient we handed to the Kiota adapter, so we dispose it here.
        _http.Dispose();
    }

    // ─────────────────────────────────────────────────────────────────────────
    // CrawlRunsClient — /v1/crawl-runs
    // ─────────────────────────────────────────────────────────────────────────

    public sealed class CrawlRunsClient
    {
        private readonly GeneratedV1.V1RequestBuilder _v1;
        private readonly string _baseUrl;
        private readonly GhostCrawlClient _owner;
        internal CrawlRunsClient(GeneratedV1.V1RequestBuilder v1, string baseUrl, GhostCrawlClient owner)
        {
            _v1 = v1;
            _baseUrl = baseUrl;
            _owner = owner;
        }

        /// <summary>Default overall completion budget for the event-driven wait APIs.</summary>
        public static readonly TimeSpan DefaultWaitTimeout = TimeSpan.FromSeconds(300);

        /// <summary>The terminal states a crawl run can settle into.</summary>
        private static readonly HashSet<string> TerminalStates =
            new(StringComparer.Ordinal) { "completed", "failed", "cancelled" };

        /// <summary>
        /// Whether a run record has reached a terminal state — <c>completed</c>, <c>failed</c>,
        /// or <c>cancelled</c>. A run without a recognised <c>status</c> is treated as still running.
        /// </summary>
        internal static bool IsTerminal(Dictionary<string, object?> run) =>
            run.TryGetValue("status", out var s) && s is string status && TerminalStates.Contains(status);

        /// <summary>Starts a new crawl run. Delegates to POST /v1/crawl-runs.</summary>
        /// <param name="raiseOnResultError">
        ///   When <c>true</c> (the default), a <c>result</c>-channel failure is raised as a
        ///   <see cref="ScrapeException"/>. Set <c>false</c> to receive the raw result dictionary.
        ///   Ignored when <paramref name="wait"/> is <c>true</c>: a terminal run — including one
        ///   that finished <c>failed</c> — is a legitimate crawl outcome and is returned as-is.
        /// </param>
        /// <param name="wait">
        ///   When <c>true</c>, start <b>and wait</b>: the request carries
        ///   <c>wait_until: "completed"</c> so the server blocks event-driven (on the run's
        ///   completion event, not a poll loop) until the run is terminal —
        ///   <c>completed</c>/<c>failed</c>/<c>cancelled</c> — or <paramref name="waitTimeout"/>
        ///   elapses, then returns the run (results present when <c>completed</c>). If the server's
        ///   long-poll window closes before the run is terminal, the call re-arms via
        ///   <see cref="WaitForCompletionAsync"/> until terminal or the budget is spent. No
        ///   client-side sleep loop.
        /// </param>
        /// <param name="waitTimeout">
        ///   Overall completion budget when <paramref name="wait"/> is <c>true</c>. Sent to the
        ///   server as <c>timeout_s</c> and used as the client's re-arm deadline. Defaults to
        ///   <see cref="DefaultWaitTimeout"/> (300s).
        /// </param>
        /// <returns>
        ///   The crawl-run record. With <paramref name="wait"/> it is the terminal run when it
        ///   finished within the budget; otherwise the latest non-terminal run, which the caller
        ///   may hand to <see cref="WaitForCompletionAsync"/> again.
        /// </returns>
        public async Task<Dictionary<string, object?>> StartAsync(
            string url, Dictionary<string, object?>? extra = null,
            bool raiseOnResultError = true,
            bool wait = false,
            TimeSpan? waitTimeout = null,
            CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(url);
            var budget = waitTimeout ?? DefaultWaitTimeout;
            // POST /v1/crawl-runs is the canonical StartAction contract (extra="forbid"):
            // it requires `seed_urls` (a list) — NOT a singular `url` — and the `action`
            // discriminator. The single ergonomic URL maps to a one-element seed_urls list.
            var body = new GeneratedV1.CrawlRuns.CrawlRunsPostRequestBody();
            body.AdditionalData = new Dictionary<string, object?>
            {
                ["action"] = "start",
                ["seed_urls"] = new[] { url },
            };
            if (extra is not null) foreach (var (k, v) in extra) body.AdditionalData[k] = v;
            if (wait)
            {
                // Event-driven start-and-wait: the server blocks until terminal or timeout_s,
                // then returns the run.
                body.AdditionalData["wait_until"] = "completed";
                body.AdditionalData["timeout_s"] = (int)Math.Max(1, Math.Ceiling(budget.TotalSeconds));
            }
            try
            {
                var deadline = DateTime.UtcNow + budget;
                var result = await _v1.CrawlRuns.PostAsync(body, cancellationToken: ct);
                var dict = UntypedNodeToDict(result);
                if (wait)
                {
                    // If the server's long-poll window elapsed before the run went terminal,
                    // re-arm across windows until terminal or the caller's budget is spent.
                    if (!IsTerminal(dict)
                        && dict.GetValueOrDefault("run_id") is string runId
                        && !string.IsNullOrEmpty(runId))
                    {
                        var remaining = deadline - DateTime.UtcNow;
                        if (remaining > TimeSpan.Zero)
                            dict = await WaitForCompletionAsync(runId, remaining, ct);
                    }
                    return dict;
                }
                if (raiseOnResultError)
                {
                    var se = ScanResultError(dict);
                    if (se != null) throw se;
                }
                return dict;
            }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        /// <summary>
        /// Blocks until a crawl run reaches a terminal state, <b>event-driven</b>.
        /// </summary>
        /// <remarks>
        /// Issues <c>GET /v1/crawl-runs/{run_id}?wait=true&amp;timeout_s=…</c>. Each call blocks
        /// <b>server-side</b> on the run's completion event until the run is terminal or the
        /// server's long-poll window elapses; the loop only re-arms across windows until the run is
        /// terminal or the overall <paramref name="timeout"/> budget is spent. There is <b>no fixed
        /// client-side sleep</b> — this replaces a hand-written poll-with-<c>sleep</c> loop with
        /// server-blocking long-poll, and honours <paramref name="ct"/> between and during windows.
        /// </remarks>
        /// <param name="runId">The run to wait on.</param>
        /// <param name="timeout">
        ///   Overall wall-clock budget. Defaults to <see cref="DefaultWaitTimeout"/> (300s).
        /// </param>
        /// <param name="ct">Cancellation token — throws <see cref="OperationCanceledException"/> when tripped.</param>
        /// <returns>
        ///   The terminal run record, or — if <paramref name="timeout"/> elapses first — the latest
        ///   non-terminal run (HTTP 200), which the caller may wait on again.
        /// </returns>
        public async Task<Dictionary<string, object?>> WaitForCompletionAsync(
            string runId, TimeSpan? timeout = null, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(runId);
            var deadline = DateTime.UtcNow + (timeout ?? DefaultWaitTimeout);
            var run = new Dictionary<string, object?>();
            try
            {
                while (true)
                {
                    ct.ThrowIfCancellationRequested();
                    var remaining = deadline - DateTime.UtcNow;
                    if (remaining <= TimeSpan.Zero) return run;

                    // Ask the server to block for (at most) the remaining budget; it may return
                    // sooner when its own long-poll window is shorter. The url template for the item
                    // builder carries no query placeholders, so attach wait/timeout_s via WithUrl —
                    // transport, auth, and error-mapping still come from the generated builder.
                    var timeoutS = (int)Math.Max(1, Math.Ceiling(remaining.TotalSeconds));
                    var rawUrl = $"{_baseUrl}/v1/crawl-runs/{Uri.EscapeDataString(runId)}?wait=true&timeout_s={timeoutS}";
                    var node = await _v1.CrawlRuns[runId].WithUrl(rawUrl).GetAsync(cancellationToken: ct);
                    run = UntypedNodeToDict(node);
                    if (IsTerminal(run)) return run;
                }
            }
            catch (OperationCanceledException) { throw; }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        /// <summary>Lists crawl runs. Delegates to GET /v1/crawl-runs.</summary>
        public async Task<Dictionary<string, object?>> ListAsync(CancellationToken ct = default)
        {
            try { return UntypedNodeToDict(await _v1.CrawlRuns.GetAsync(cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        /// <summary>Gets a crawl run by ID. Delegates to GET /v1/crawl-runs/{run_id}.</summary>
        public async Task<Dictionary<string, object?>> GetAsync(
            string runId, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(runId);
            try { return UntypedNodeToDict(await _v1.CrawlRuns[runId].GetAsync(cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        /// <summary>Cancels a crawl run. Delegates to POST /v1/crawl-runs/{run_id}/cancel.</summary>
        public async Task<Dictionary<string, object?>> CancelAsync(
            string runId, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(runId);
            try { return UntypedNodeToDict(await _v1.CrawlRuns[runId].Cancel.PostAsync(cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        /// <summary>Resumes a paused/failed crawl run. Delegates to POST /v1/crawl-runs/{run_id}/resume.</summary>
        public Task<Dictionary<string, object?>> ResumeAsync(
            string runId, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(runId);
            return _owner.RawJsonAsync(
                Method.POST, $"/v1/crawl-runs/{Uri.EscapeDataString(runId)}/resume", new(), ct);
        }
    }

    // ─────────────────────────────────────────────────────────────────────────
    // SessionsClient — /v1/sessions
    // ─────────────────────────────────────────────────────────────────────────

    public sealed class SessionsClient
    {
        private readonly GeneratedV1.V1RequestBuilder _v1;
        private readonly GhostCrawlClient _owner;
        internal SessionsClient(GeneratedV1.V1RequestBuilder v1, GhostCrawlClient owner)
        {
            _v1 = v1;
            _owner = owner;
        }

        /// <summary>Canonical route map for the session lifecycle surface (discoverability).</summary>
        public static readonly IReadOnlyDictionary<string, string> Routes = new Dictionary<string, string>
        {
            ["pin"] = "/v1/sessions/{session_id}/pin",
            ["takeover"] = "/v1/sessions/{session_id}/takeover",
            ["takeover_token"] = "/v1/sessions/{session_id}/takeover_token",
            ["takeover_release"] = "/v1/sessions/{session_id}/takeover_release",
            ["terminate"] = "/v1/sessions/{session_id}/terminate",
            ["recording_start"] = "/v1/sessions/{profile_id}/recording/start",
            ["recording_stop"] = "/v1/sessions/{profile_id}/recording/stop",
            ["step"] = "/v1/sessions/{session_id}/step",
        };

        /// <summary>
        /// Creates a browser session. Delegates to POST /v1/sessions/create.
        /// <para>Two creation modes (pass exactly one — passing both is a server-side
        /// validation error):</para>
        /// <list type="bullet">
        ///   <item>profile-based: pass <paramref name="profileName"/> to rehydrate a saved
        ///     identity profile (the org must already own a profile of that name, else the API 404s);</item>
        ///   <item>engine-based (ad-hoc): omit <paramref name="profileName"/> and the API opens a
        ///     fresh session on <paramref name="engine"/> ("chrome"/"firefox"/"webkit"/"auto";
        ///     default "auto") with no saved profile required — the zero-setup path that works on
        ///     a brand-new key with no profiles.</item>
        /// </list>
        /// </summary>
        public async Task<Dictionary<string, object?>> CreateAsync(
            string? profileName = null, string? engine = null, Dictionary<string, object?>? extra = null,
            CancellationToken ct = default)
        {
            var body = new GeneratedModels.SessionCreateRequest();
            body.AdditionalData = new Dictionary<string, object?>();
            if (!string.IsNullOrEmpty(profileName))
                body.AdditionalData["profile"] = profileName;
            else
                body.AdditionalData["engine"] = string.IsNullOrEmpty(engine) ? "auto" : engine;
            if (extra is not null) foreach (var (k, v) in extra) body.AdditionalData[k] = v;
            try { return UntypedNodeToDict(await _v1.Sessions.Create.PostAsync(body, cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        /// <summary>Lists active sessions. Delegates to GET /v1/sessions.</summary>
        public async Task<Dictionary<string, object?>> ListAsync(CancellationToken ct = default)
        {
            try { return UntypedNodeToDict(await _v1.Sessions.GetAsync(cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        /// <summary>Extends a session's TTL. Delegates to POST /v1/sessions/{id}/extend.</summary>
        public async Task<Dictionary<string, object?>> ExtendAsync(
            string sessionId, int durationSeconds, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(sessionId);
            var body = new GeneratedModels.ExtendBody();
            body.AdditionalData = new Dictionary<string, object?> { ["ttl_seconds"] = durationSeconds };
            try { return UntypedNodeToDict(await _v1.Sessions[sessionId].Extend.PostAsync(body, cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        /// <summary>Releases a session. Delegates to POST /v1/sessions/{id}/release.</summary>
        public async Task<Dictionary<string, object?>> ReleaseAsync(
            string sessionId, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(sessionId);
            try { return UntypedNodeToDict(await _v1.Sessions[sessionId].Release.PostAsync(cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        // ── Full session lifecycle — shared-adapter delegated ──────

        /// <summary>Pins a session so it is not reaped. POST /v1/sessions/{session_id}/pin.</summary>
        public Task<Dictionary<string, object?>> PinAsync(
            string sessionId, Dictionary<string, object?>? extra = null, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(sessionId);
            return _owner.RawJsonAsync(
                Method.POST, $"/v1/sessions/{Uri.EscapeDataString(sessionId)}/pin", extra ?? new(), ct);
        }

        /// <summary>Takes over an interactive session. POST /v1/sessions/{session_id}/takeover.</summary>
        public Task<Dictionary<string, object?>> TakeoverAsync(
            string sessionId, Dictionary<string, object?>? extra = null, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(sessionId);
            return _owner.RawJsonAsync(
                Method.POST, $"/v1/sessions/{Uri.EscapeDataString(sessionId)}/takeover", extra ?? new(), ct);
        }

        /// <summary>Mints a takeover token for a session. POST /v1/sessions/{session_id}/takeover_token.</summary>
        public Task<Dictionary<string, object?>> TakeoverTokenAsync(
            string sessionId, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(sessionId);
            return _owner.RawJsonAsync(
                Method.POST, $"/v1/sessions/{Uri.EscapeDataString(sessionId)}/takeover_token", new(), ct);
        }

        /// <summary>Releases a takeover on a session. POST /v1/sessions/{session_id}/takeover_release.</summary>
        public Task<Dictionary<string, object?>> TakeoverReleaseAsync(
            string sessionId, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(sessionId);
            return _owner.RawJsonAsync(
                Method.POST, $"/v1/sessions/{Uri.EscapeDataString(sessionId)}/takeover_release", new(), ct);
        }

        /// <summary>Terminates a session immediately. POST /v1/sessions/{session_id}/terminate.</summary>
        public Task<Dictionary<string, object?>> TerminateAsync(
            string sessionId, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(sessionId);
            return _owner.RawJsonAsync(
                Method.POST, $"/v1/sessions/{Uri.EscapeDataString(sessionId)}/terminate", new(), ct);
        }

        /// <summary>Starts session recording for a profile. POST /v1/sessions/{profile_id}/recording/start.</summary>
        public Task<Dictionary<string, object?>> RecordingStartAsync(
            string profileId, Dictionary<string, object?>? extra = null, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(profileId);
            return _owner.RawJsonAsync(
                Method.POST, $"/v1/sessions/{Uri.EscapeDataString(profileId)}/recording/start", extra ?? new(), ct);
        }

        /// <summary>Stops session recording for a profile. POST /v1/sessions/{profile_id}/recording/stop.</summary>
        public Task<Dictionary<string, object?>> RecordingStopAsync(
            string profileId, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(profileId);
            return _owner.RawJsonAsync(
                Method.POST, $"/v1/sessions/{Uri.EscapeDataString(profileId)}/recording/stop", new(), ct);
        }

        /// <summary>Drive one navigate/act step on a live session. POST /v1/sessions/{session_id}/step.</summary>
        public Task<Dictionary<string, object?>> StepAsync(
            string sessionId, Dictionary<string, object?>? body = null, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(sessionId);
            return _owner.RawJsonAsync(
                Method.POST, $"/v1/sessions/{Uri.EscapeDataString(sessionId)}/step", body ?? new(), ct);
        }
    }

    // ─────────────────────────────────────────────────────────────────────────
    // ProfilesClient — /v1/profiles
    // ─────────────────────────────────────────────────────────────────────────

    public sealed class ProfilesClient
    {
        private readonly GeneratedV1.V1RequestBuilder _v1;
        internal ProfilesClient(GeneratedV1.V1RequestBuilder v1) => _v1 = v1;

        public async Task<Dictionary<string, object?>> ListAsync(CancellationToken ct = default)
        {
            try { return UntypedNodeToDict(await _v1.Profiles.GetAsync(cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        public async Task<Dictionary<string, object?>> GetAsync(
            string name, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(name);
            try { return UntypedNodeToDict(await _v1.Profiles[name].GetAsync(cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        public async Task<Dictionary<string, object?>> CreateAsync(
            string name, Dictionary<string, object?>? config = null, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(name);
            var body = new GeneratedModels.ProfileCreateRequest();
            body.AdditionalData = new Dictionary<string, object?> { ["name"] = name };
            if (config is not null) foreach (var (k, v) in config) body.AdditionalData[k] = v;
            try { return UntypedNodeToDict(await _v1.Profiles.PostAsync(body, cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        public async Task<Dictionary<string, object?>> UpdateAsync(
            string name, Dictionary<string, object?> config, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(name);
            var body = new GeneratedModels.Ghostcrawl__api__routes__profiles__ProfileUpdateRequest();
            body.AdditionalData = new Dictionary<string, object?>(config);
            try { return UntypedNodeToDict(await _v1.Profiles[name].PutAsync(body, cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        public async Task<Dictionary<string, object?>> DeleteAsync(
            string name, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(name);
            try { return UntypedNodeToDict(await _v1.Profiles[name].DeleteAsync(cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }
    }

    // ─────────────────────────────────────────────────────────────────────────
    // WebhooksClient — /v1/webhooks
    // ─────────────────────────────────────────────────────────────────────────

    public sealed class WebhooksClient
    {
        private readonly GeneratedV1.V1RequestBuilder _v1;
        private readonly GhostCrawlClient _owner;
        internal WebhooksClient(GeneratedV1.V1RequestBuilder v1, GhostCrawlClient owner)
        {
            _v1 = v1;
            _owner = owner;
        }

        /// <summary>Canonical route map for the webhook delivery surface (discoverability).</summary>
        public static readonly IReadOnlyDictionary<string, string> Routes = new Dictionary<string, string>
        {
            ["deliveries"] = "/v1/webhooks/{webhook_id}/deliveries",
            ["retry_delivery"] = "/v1/webhooks/{webhook_id}/deliveries/{delivery_id}/retry",
        };

        public async Task<Dictionary<string, object?>> ListAsync(CancellationToken ct = default)
        {
            try { return ParsableToDict(await _v1.Webhooks.GetAsync(cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        public async Task<Dictionary<string, object?>> GetAsync(
            string webhookId, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(webhookId);
            try { return ParsableToDict(await _v1.Webhooks[webhookId].GetAsync(cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        public async Task<Dictionary<string, object?>> CreateAsync(
            string url, IList<string>? events = null,
            Dictionary<string, object?>? extra = null, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(url);
            var body = new GeneratedModels.WebhookCreateRequest();
            body.AdditionalData = new Dictionary<string, object?> { ["url"] = url };
            if (events is { Count: > 0 }) body.AdditionalData["event_types"] = events;  // API field is "event_types"
            if (extra is not null) foreach (var (k, v) in extra) body.AdditionalData[k] = v;
            try { return ParsableToDict(await _v1.Webhooks.PostAsync(body, cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        public async Task DeleteAsync(string webhookId, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(webhookId);
            try { await _v1.Webhooks[webhookId].DeleteAsync(cancellationToken: ct); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        public async Task<Dictionary<string, object?>> RotateSecretAsync(
            string webhookId, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(webhookId);
            try { return ParsableToDict(await _v1.Webhooks[webhookId].RotateSecret.PostAsync(cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        // ── Delivery inspection / retry — shared-adapter delegated ──

        /// <summary>
        /// Lists a webhook's recent delivery attempts. GET /v1/webhooks/{webhook_id}/deliveries.
        /// </summary>
        public Task<Dictionary<string, object?>> ListDeliveriesAsync(
            string webhookId, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(webhookId);
            return _owner.RawJsonAsync(
                Method.GET, $"/v1/webhooks/{Uri.EscapeDataString(webhookId)}/deliveries", null, ct);
        }

        /// <summary>Alias for <see cref="ListDeliveriesAsync"/> (contract name <c>deliveries</c>).</summary>
        public Task<Dictionary<string, object?>> DeliveriesAsync(
            string webhookId, CancellationToken ct = default)
            => ListDeliveriesAsync(webhookId, ct);

        /// <summary>
        /// Re-attempts a failed webhook delivery.
        /// POST /v1/webhooks/{webhook_id}/deliveries/{delivery_id}/retry.
        /// </summary>
        public Task<Dictionary<string, object?>> RetryDeliveryAsync(
            string webhookId, string deliveryId, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(webhookId);
            ArgumentNullException.ThrowIfNullOrEmpty(deliveryId);
            return _owner.RawJsonAsync(
                Method.POST,
                $"/v1/webhooks/{Uri.EscapeDataString(webhookId)}/deliveries/{Uri.EscapeDataString(deliveryId)}/retry",
                new(), ct);
        }
    }

    // ─────────────────────────────────────────────────────────────────────────
    // SchedulesClient — /v1/schedules
    // ─────────────────────────────────────────────────────────────────────────

    public sealed class SchedulesClient
    {
        private readonly GeneratedV1.V1RequestBuilder _v1;
        internal SchedulesClient(GeneratedV1.V1RequestBuilder v1) => _v1 = v1;

        public async Task<Dictionary<string, object?>> ListAsync(CancellationToken ct = default)
        {
            try { return UntypedNodeToDict(await _v1.Schedules.GetAsync(cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        public async Task<Dictionary<string, object?>> GetAsync(
            string scheduleId, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(scheduleId);
            try { return UntypedNodeToDict(await _v1.Schedules[scheduleId].GetAsync(cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        public async Task<Dictionary<string, object?>> CreateAsync(
            string cron, Dictionary<string, object?>? task = null,
            Dictionary<string, object?>? extra = null, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(cron);
            // The /v1/schedules contract requires FLAT cron_expr + job_type + name + job_params —
            // NOT a nested `task` envelope (which the server rejects with 422). Decompose the
            // ergonomic task map into those fields, mirroring the go/java SDKs: an explicit
            // job_params wins, otherwise the remaining task keys (e.g. a flat url/max_pages)
            // form job_params.
            var spec = task is not null
                ? new Dictionary<string, object?>(task)
                : new Dictionary<string, object?>();
            var data = new Dictionary<string, object?> { ["cron_expr"] = cron };

            data["job_type"] = spec.Remove("job_type", out var jt) && jt is string js && js.Length > 0
                ? js : "scrape";
            data["name"] = spec.Remove("name", out var nm) && nm is string ns && ns.Length > 0
                ? ns : "schedule";

            Dictionary<string, object?> jobParams =
                spec.Remove("job_params", out var jp) && jp is Dictionary<string, object?> jpm
                    ? jpm
                    : spec;   // remaining flat keys (url, max_pages, …) become job_params
            if (jobParams.Count == 0) jobParams["url"] = "https://example.com";
            data["job_params"] = jobParams;

            if (extra is not null) foreach (var (k, v) in extra) data[k] = v;
            var body = new GeneratedModels.ScheduleCreateRequest { AdditionalData = data };
            try { return UntypedNodeToDict(await _v1.Schedules.PostAsync(body, cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        public async Task<Dictionary<string, object?>> DeleteAsync(
            string scheduleId, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(scheduleId);
            try { return UntypedNodeToDict(await _v1.Schedules[scheduleId].DeleteAsync(cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }
    }

    // ─────────────────────────────────────────────────────────────────────────
    // DatasetsClient — /v1/datasets
    // ─────────────────────────────────────────────────────────────────────────

    public sealed class DatasetsClient
    {
        private readonly GeneratedV1.V1RequestBuilder _v1;
        internal DatasetsClient(GeneratedV1.V1RequestBuilder v1) => _v1 = v1;

        public async Task<Dictionary<string, object?>> ListAsync(CancellationToken ct = default)
        {
            try { return UntypedNodeToDict(await _v1.Datasets.GetAsync(cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        public async Task<Dictionary<string, object?>> GetAsync(
            string name, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(name);
            try { return UntypedNodeToDict(await _v1.Datasets[name].GetAsync(cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        public async Task<Dictionary<string, object?>> CreateAsync(
            string name, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(name);
            var body = new GeneratedV1.Datasets.DatasetsPostRequestBody();
            body.AdditionalData = new Dictionary<string, object?> { ["name"] = name };
            try { return UntypedNodeToDict(await _v1.Datasets.PostAsync(body, cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        public async Task<Dictionary<string, object?>> DeleteAsync(
            string name, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(name);
            try { return UntypedNodeToDict(await _v1.Datasets[name].DeleteAsync(cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        public async Task<Dictionary<string, object?>> RowsAsync(
            string name, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(name);
            try { return UntypedNodeToDict(await _v1.Datasets[name].Rows.GetAsync(cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        public async Task<Dictionary<string, object?>> AppendAsync(
            string name, IList<object?> rows, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(name);
            ArgumentNullException.ThrowIfNull(rows);
            var body = new GeneratedV1.Datasets.Item.Rows.Append.AppendPostRequestBody();
            body.AdditionalData = new Dictionary<string, object?> { ["rows"] = rows };
            try { return UntypedNodeToDict(await _v1.Datasets[name].Rows.Append.PostAsync(body, cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }
    }

    // ─────────────────────────────────────────────────────────────────────────
    // RecordingsClient — /v1/recordings
    // ─────────────────────────────────────────────────────────────────────────

    public sealed class RecordingsClient
    {
        private readonly GeneratedV1.V1RequestBuilder _v1;
        private readonly GhostCrawlClient _owner;
        internal RecordingsClient(GeneratedV1.V1RequestBuilder v1, GhostCrawlClient owner)
        {
            _v1 = v1;
            _owner = owner;
        }

        public async Task<Dictionary<string, object?>> ListAsync(CancellationToken ct = default)
        {
            try { return UntypedNodeToDict(await _v1.Recordings.GetAsync(cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        public async Task<Dictionary<string, object?>> GetAsync(
            string recordingId, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(recordingId);
            try { return UntypedNodeToDict(await _v1.Recordings[recordingId].GetAsync(cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        public async Task DeleteAsync(string recordingId, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(recordingId);
            try { await _v1.Recordings[recordingId].DeleteAsync(cancellationToken: ct); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        /// <summary>
        /// The visual (frame-by-frame) live-view sub-client for a session — start / stop / frames /
        /// get / watch over the <c>/v1/recordings/{session_id}/visual</c> surface.
        /// </summary>
        public VisualClient Visual(string sessionId)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(sessionId);
            return new VisualClient(_owner, sessionId);
        }

        /// <summary>
        /// Convenience: begin watching a session's visual live-view (alias for
        /// <c>Recordings.Visual(sessionId).WatchAsync()</c>).
        /// </summary>
        public Task<Dictionary<string, object?>> WatchAsync(string sessionId, CancellationToken ct = default)
            => Visual(sessionId).WatchAsync(ct);

        /// <summary>
        /// recordings.visual.* — the visual live-view surface for one session, delegating through
        /// the shared authenticated Kiota adapter.
        /// </summary>
        public sealed class VisualClient
        {
            private readonly GhostCrawlClient _owner;
            private readonly string _sessionId;

            /// <summary>Canonical route map for the visual live-view surface (discoverability).</summary>
            public static readonly IReadOnlyDictionary<string, string> Routes = new Dictionary<string, string>
            {
                ["visual"] = "/v1/recordings/{session_id}/visual",
                ["frames"] = "/v1/recordings/{session_id}/visual/frames",
                ["start"] = "/v1/recordings/{session_id}/visual/start",
                ["stop"] = "/v1/recordings/{session_id}/visual/stop",
            };

            internal VisualClient(GhostCrawlClient owner, string sessionId)
            {
                _owner = owner;
                _sessionId = sessionId;
            }

            private string Base => $"/v1/recordings/{Uri.EscapeDataString(_sessionId)}/visual";

            /// <summary>Starts visual recording for the session. POST /v1/recordings/{session_id}/visual/start.</summary>
            public Task<Dictionary<string, object?>> StartAsync(
                Dictionary<string, object?>? extra = null, CancellationToken ct = default)
                => _owner.RawJsonAsync(Method.POST, $"{Base}/start", extra ?? new(), ct);

            /// <summary>Stops visual recording for the session. POST /v1/recordings/{session_id}/visual/stop.</summary>
            public Task<Dictionary<string, object?>> StopAsync(CancellationToken ct = default)
                => _owner.RawJsonAsync(Method.POST, $"{Base}/stop", new(), ct);

            /// <summary>Lists captured visual frames. GET /v1/recordings/{session_id}/visual/frames.</summary>
            public Task<Dictionary<string, object?>> FramesAsync(
                string? cursor = null, int? limit = null, CancellationToken ct = default)
            {
                var q = new List<string>();
                if (!string.IsNullOrEmpty(cursor)) q.Add($"cursor={Uri.EscapeDataString(cursor!)}");
                if (limit is int l) q.Add($"limit={l}");
                var path = q.Count > 0 ? $"{Base}/frames?{string.Join("&", q)}" : $"{Base}/frames";
                return _owner.RawJsonAsync(Method.GET, path, null, ct);
            }

            /// <summary>Gets the visual recording state. GET /v1/recordings/{session_id}/visual.</summary>
            public Task<Dictionary<string, object?>> GetAsync(CancellationToken ct = default)
                => _owner.RawJsonAsync(Method.GET, Base, null, ct);

            /// <summary>Convenience live-view entrypoint (alias for <see cref="GetAsync"/>).</summary>
            public Task<Dictionary<string, object?>> WatchAsync(CancellationToken ct = default)
                => GetAsync(ct);
        }
    }

    // ─────────────────────────────────────────────────────────────────────────
    // KVClient — /v1/kv
    // ─────────────────────────────────────────────────────────────────────────

    public sealed class KVClient
    {
        private readonly GeneratedV1.V1RequestBuilder _v1;
        internal KVClient(GeneratedV1.V1RequestBuilder v1) => _v1 = v1;

        public async Task<Dictionary<string, object?>> GetAsync(
            string key, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(key);
            try { return UntypedNodeToDict(await _v1.Kv[key].GetAsync(cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        public async Task<Dictionary<string, object?>> SetAsync(
            string key, object? value, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(key);
            var body = new GeneratedV1.Kv.Item.WithKeyPutRequestBody();
            body.AdditionalData = new Dictionary<string, object?> { ["value"] = value };
            try { return UntypedNodeToDict(await _v1.Kv[key].PutAsync(body, cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }

        public async Task<Dictionary<string, object?>> DeleteAsync(
            string key, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(key);
            try { return UntypedNodeToDict(await _v1.Kv[key].DeleteAsync(cancellationToken: ct)); }
            catch (Exception ex) { throw WrapApiError(ex); }
        }
    }

    // ─────────────────────────────────────────────────────────────────────────
    // CdpClient — /v1/cdp/* (low-level Chrome DevTools Protocol primitives; first-class)
    // ─────────────────────────────────────────────────────────────────────────

    public sealed class CdpClient
    {
        private readonly GhostCrawlClient _owner;
        internal CdpClient(GhostCrawlClient owner) => _owner = owner;

        /// <summary>Canonical route map for the cdp primitive surface (discoverability).</summary>
        public static readonly IReadOnlyDictionary<string, string> Routes = new Dictionary<string, string>
        {
            ["frame"] = "/v1/cdp/frame",
            ["input"] = "/v1/cdp/input",
            ["url"] = "/v1/cdp/url",
        };

        /// <summary>Returns the target frame tree. POST /v1/cdp/frame.</summary>
        public Task<Dictionary<string, object?>> FrameAsync(
            Dictionary<string, object?>? body = null, CancellationToken ct = default)
            => _owner.RawJsonAsync(Method.POST, "/v1/cdp/frame", body ?? new(), ct);

        /// <summary>Dispatches a low-level input event. POST /v1/cdp/input.</summary>
        public Task<Dictionary<string, object?>> InputAsync(
            Dictionary<string, object?>? body = null, CancellationToken ct = default)
            => _owner.RawJsonAsync(Method.POST, "/v1/cdp/input", body ?? new(), ct);

        /// <summary>Returns the current page URL. POST /v1/cdp/url.</summary>
        public Task<Dictionary<string, object?>> UrlAsync(
            Dictionary<string, object?>? body = null, CancellationToken ct = default)
            => _owner.RawJsonAsync(Method.POST, "/v1/cdp/url", body ?? new(), ct);
    }

    // ─────────────────────────────────────────────────────────────────────────
    // PageClient — /v1/page/* (low-level page primitives; first-class)
    // ─────────────────────────────────────────────────────────────────────────

    public sealed class PageClient
    {
        private readonly GhostCrawlClient _owner;
        internal PageClient(GhostCrawlClient owner) => _owner = owner;

        /// <summary>Canonical route map for the page primitive surface (discoverability).</summary>
        public static readonly IReadOnlyDictionary<string, string> Routes = new Dictionary<string, string>
        {
            ["get_cookies"] = "/v1/page/cookies",
            ["set_cookies"] = "/v1/page/cookies",
            ["delete_cookies"] = "/v1/page/cookies",
            ["dom_snapshot"] = "/v1/page/dom_snapshot",
            ["download"] = "/v1/page/download",
            ["eval"] = "/v1/page/eval",
            ["har"] = "/v1/page/har",
            ["scroll"] = "/v1/page/scroll",
            ["upload"] = "/v1/page/upload",
            ["wait"] = "/v1/page/wait",
        };

        /// <summary>Reads the page cookies. GET /v1/page/cookies.</summary>
        public Task<Dictionary<string, object?>> GetCookiesAsync(CancellationToken ct = default)
            => _owner.RawJsonAsync(Method.GET, "/v1/page/cookies", null, ct);

        /// <summary>Sets page cookies. POST /v1/page/cookies.</summary>
        public Task<Dictionary<string, object?>> SetCookiesAsync(
            Dictionary<string, object?> body, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNull(body);
            return _owner.RawJsonAsync(Method.POST, "/v1/page/cookies", body, ct);
        }

        /// <summary>Clears page cookies. DELETE /v1/page/cookies.</summary>
        public Task<Dictionary<string, object?>> DeleteCookiesAsync(CancellationToken ct = default)
            => _owner.RawJsonAsync(Method.DELETE, "/v1/page/cookies", null, ct);

        /// <summary>Captures a DOM snapshot. POST /v1/page/dom_snapshot.</summary>
        public Task<Dictionary<string, object?>> DomSnapshotAsync(
            Dictionary<string, object?>? body = null, CancellationToken ct = default)
            => _owner.RawJsonAsync(Method.POST, "/v1/page/dom_snapshot", body ?? new(), ct);

        /// <summary>Triggers a page download. POST /v1/page/download.</summary>
        public Task<Dictionary<string, object?>> DownloadAsync(
            Dictionary<string, object?>? body = null, CancellationToken ct = default)
            => _owner.RawJsonAsync(Method.POST, "/v1/page/download", body ?? new(), ct);

        /// <summary>Evaluates JavaScript in the page. POST /v1/page/eval.</summary>
        public Task<Dictionary<string, object?>> EvalAsync(
            Dictionary<string, object?> body, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNull(body);
            return _owner.RawJsonAsync(Method.POST, "/v1/page/eval", body, ct);
        }

        /// <summary>Returns the page's HAR. POST /v1/page/har.</summary>
        public Task<Dictionary<string, object?>> HarAsync(
            Dictionary<string, object?>? body = null, CancellationToken ct = default)
            => _owner.RawJsonAsync(Method.POST, "/v1/page/har", body ?? new(), ct);

        /// <summary>Scrolls the page. POST /v1/page/scroll.</summary>
        public Task<Dictionary<string, object?>> ScrollAsync(
            Dictionary<string, object?>? body = null, CancellationToken ct = default)
            => _owner.RawJsonAsync(Method.POST, "/v1/page/scroll", body ?? new(), ct);

        /// <summary>Uploads a file to a page input. POST /v1/page/upload.</summary>
        public Task<Dictionary<string, object?>> UploadAsync(
            Dictionary<string, object?> body, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNull(body);
            return _owner.RawJsonAsync(Method.POST, "/v1/page/upload", body, ct);
        }

        /// <summary>Waits for a page condition. POST /v1/page/wait.</summary>
        public Task<Dictionary<string, object?>> WaitAsync(
            Dictionary<string, object?>? body = null, CancellationToken ct = default)
            => _owner.RawJsonAsync(Method.POST, "/v1/page/wait", body ?? new(), ct);

        /// <summary>Replays a mouse op-stream on the live page — POST /v1/page/mouse.
        /// ops is an ordered list of {"kind":"move|down|up|wheel|dwell", ...} driven natively
        /// on the live page — engine-agnostic.</summary>
        public Task<Dictionary<string, object?>> MouseAsync(
            Dictionary<string, object?> body, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNull(body);
            return _owner.RawJsonAsync(Method.POST, "/v1/page/mouse", body, ct);
        }

        /// <summary>Arrives at dest_url through a native link click from source_url, so the
        /// page's referrer and Sec-Fetch-* headers are produced natively — POST /v1/page/arrival.</summary>
        public Task<Dictionary<string, object?>> ArrivalAsync(
            Dictionary<string, object?> body, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNull(body);
            return _owner.RawJsonAsync(Method.POST, "/v1/page/arrival", body, ct);
        }

        /// <summary>Opens a background tab, reads it, and closes it (Chrome engine only) —
        /// POST /v1/page/tab-visit.</summary>
        public Task<Dictionary<string, object?>> TabVisitAsync(
            Dictionary<string, object?> body, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNull(body);
            return _owner.RawJsonAsync(Method.POST, "/v1/page/tab-visit", body, ct);
        }

        /// <summary>Dismisses overlay popups on the live page — POST /v1/page/close-popups.</summary>
        public Task<Dictionary<string, object?>> ClosePopupsAsync(
            Dictionary<string, object?> body, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNull(body);
            return _owner.RawJsonAsync(Method.POST, "/v1/page/close-popups", body, ct);
        }

        /// <summary>Replays a touch op-stream on the live page — POST /v1/page/touch.
        /// body must include ops (ordered native tap/gesture ops; engine-agnostic).</summary>
        public Task<Dictionary<string, object?>> TouchAsync(
            Dictionary<string, object?> body, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNull(body);
            return _owner.RawJsonAsync(Method.POST, "/v1/page/touch", body, ct);
        }
    }

    // ─────────────────────────────────────────────────────────────────────────
    // DownloadsClient — /v1/downloads (artifact retrieval; first-class)
    // ─────────────────────────────────────────────────────────────────────────

    public sealed class DownloadsClient
    {
        private readonly GhostCrawlClient _owner;
        internal DownloadsClient(GhostCrawlClient owner) => _owner = owner;

        /// <summary>Lists available downloads. GET /v1/downloads.</summary>
        public Task<Dictionary<string, object?>> ListAsync(CancellationToken ct = default)
            => _owner.RawJsonAsync(Method.GET, "/v1/downloads", null, ct);

        /// <summary>Gets a download's metadata by id. GET /v1/downloads/{download_id}.</summary>
        public Task<Dictionary<string, object?>> GetAsync(string downloadId, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(downloadId);
            return _owner.RawJsonAsync(
                Method.GET, $"/v1/downloads/{Uri.EscapeDataString(downloadId)}", null, ct);
        }

        /// <summary>Deletes a download by id. DELETE /v1/downloads/{download_id}.</summary>
        public Task<Dictionary<string, object?>> DeleteAsync(string downloadId, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(downloadId);
            return _owner.RawJsonAsync(
                Method.DELETE, $"/v1/downloads/{Uri.EscapeDataString(downloadId)}", null, ct);
        }
    }

    // ─────────────────────────────────────────────────────────────────────────
    // StorageStatesClient — /v1/storage-states (attach/detach; first-class)
    // ─────────────────────────────────────────────────────────────────────────

    public sealed class StorageStatesClient
    {
        private readonly GhostCrawlClient _owner;
        internal StorageStatesClient(GhostCrawlClient owner) => _owner = owner;

        /// <summary>Canonical route map for the storage-state surface (discoverability).</summary>
        public static readonly IReadOnlyDictionary<string, string> Routes = new Dictionary<string, string>
        {
            ["list"] = "/v1/storage-states",
            ["attach"] = "/v1/storage-states/{id_or_name}/attach",
            ["detach"] = "/v1/storage-states/detach",
        };

        /// <summary>Lists persisted storage-states. GET /v1/storage-states.</summary>
        public Task<Dictionary<string, object?>> ListAsync(CancellationToken ct = default)
            => _owner.RawJsonAsync(Method.GET, "/v1/storage-states", null, ct);

        /// <summary>Attaches a storage-state to a profile. POST /v1/storage-states/{id_or_name}/attach.</summary>
        public Task<Dictionary<string, object?>> AttachAsync(
            string idOrName, string? profileId = null, CancellationToken ct = default)
        {
            ArgumentNullException.ThrowIfNullOrEmpty(idOrName);
            var body = new Dictionary<string, object?>();
            if (!string.IsNullOrEmpty(profileId)) body["profile_id"] = profileId;
            return _owner.RawJsonAsync(
                Method.POST, $"/v1/storage-states/{Uri.EscapeDataString(idOrName)}/attach", body, ct);
        }

        /// <summary>Detaches a storage-state from a profile. POST /v1/storage-states/detach.</summary>
        public Task<Dictionary<string, object?>> DetachAsync(
            string? profileId = null, CancellationToken ct = default)
        {
            var body = new Dictionary<string, object?>();
            if (!string.IsNullOrEmpty(profileId)) body["profile_id"] = profileId;
            return _owner.RawJsonAsync(Method.POST, "/v1/storage-states/detach", body, ct);
        }
    }
}
