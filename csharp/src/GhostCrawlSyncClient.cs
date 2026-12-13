// GhostCrawlSyncClient — the synchronous twin of GhostCrawlClient.
//
// C# is a "both shapes" language in the parity contract
// (parity/sdk_surface_contract.json): the async-default GhostCrawlClient (Task idiom,
// native to .NET) is what a user reaches for, and this client is the first-class
// synchronous opt-in exposing the SAME method set but BLOCKING — for callers that are
// not in an async context (scripts, console tools, LINQPad, legacy code) and just want
// a straight-line result.
//
// Every method returns the SAME typed results as the async client
// (ScrapeResult / SearchResult / CrawlRun) — never a raw generated builder.
//
// Deadlock safety: sync-over-async is implemented via
//   Task.Run(() => asyncCall()).GetAwaiter().GetResult()
// which dispatches the async work onto a ThreadPool thread that carries NO captured
// SynchronizationContext. The awaited continuations therefore never try to post back
// to a blocked caller thread — so this does NOT deadlock even when invoked from an
// ASP.NET request thread or a UI/message-loop thread that has a single-threaded
// SynchronizationContext installed. (Naively blocking on `.Result` / `.Wait()` on the
// caller's context is the classic deadlock; this client deliberately avoids it — the
// sync-over-async bridge, the .NET way to avoid a deadlock on a captured context.)
//
// Usage:
//   using var client = new GhostCrawlSyncClient("gck_live_YOUR_KEY");
//   var result = client.Scrape("https://example.com");
//   Console.WriteLine(result.Content);

using System;
using System.Collections.Generic;
using System.Net.Http;
using System.Threading;
using System.Threading.Tasks;

namespace GhostCrawlSdk;

/// <summary>
/// GhostCrawlSyncClient — the synchronous twin of <see cref="GhostCrawlClient"/>.
/// Same method set, blocking, returning the same typed results. Deadlock-safe under a captured
/// <see cref="SynchronizationContext"/> (dispatches async work off-context via <see cref="Task.Run{TResult}(Func{Task{TResult}})"/>).
/// </summary>
public sealed class GhostCrawlSyncClient : IDisposable
{
    private readonly GhostCrawlClient _async;

    // Sub-clients (synchronous wrappers)
    public CrawlRunsSync CrawlRuns { get; }
    public SessionsSync Sessions { get; }
    public ProfilesSync Profiles { get; }
    public WebhooksSync Webhooks { get; }
    public SchedulesSync Schedules { get; }
    public DatasetsSync Datasets { get; }
    public RecordingsSync Recordings { get; }
    public KVSync Kv { get; }
    // Full-surface low-level primitives — blocking twins.
    public CdpSync Cdp { get; }
    public PageSync Page { get; }
    public DownloadsSync Downloads { get; }

    // ── Constructors ──────────────────────────────────────────────────────────

    /// <summary>
    /// Creates a synchronous client with the given API token and optional base URL / timeout.
    /// Mirrors <see cref="GhostCrawlClient(string, string, TimeSpan?, HttpMessageHandler)"/>.
    /// </summary>
    /// <param name="token">Bearer token; if null/empty, reads <c>GHOSTCRAWL_API_KEY</c>.</param>
    /// <param name="baseUrl">Optional base-URL override; if null, reads <c>GHOSTCRAWL_BASE_URL</c> or the default.</param>
    /// <param name="timeout">Optional per-request timeout (defaults to 180s).</param>
    /// <param name="handler">Optional <see cref="HttpMessageHandler"/> (testability seam).</param>
    public GhostCrawlSyncClient(string? token = null, string? baseUrl = null, TimeSpan? timeout = null,
        HttpMessageHandler? handler = null)
    {
        _async = new GhostCrawlClient(token, baseUrl, timeout, handler);
        CrawlRuns = new CrawlRunsSync(_async.CrawlRuns);
        Sessions = new SessionsSync(_async.Sessions);
        Profiles = new ProfilesSync(_async.Profiles);
        Webhooks = new WebhooksSync(_async.Webhooks);
        Schedules = new SchedulesSync(_async.Schedules);
        Datasets = new DatasetsSync(_async.Datasets);
        Recordings = new RecordingsSync(_async.Recordings);
        Kv = new KVSync(_async.Kv);
        Cdp = new CdpSync(_async.Cdp);
        Page = new PageSync(_async.Page);
        Downloads = new DownloadsSync(_async.Downloads);
    }

    /// <summary>Convenience factory mirroring <c>new GhostCrawlSyncClient(token)</c>.</summary>
    public static GhostCrawlSyncClient Create(string token) => new GhostCrawlSyncClient(token);

    /// <summary>The underlying async client, if a caller wants to drop into the Task-based API.</summary>
    public GhostCrawlClient Async => _async;

    // ── Deadlock-safe sync-over-async bridge ───────────────────────────────────

    /// <summary>
    /// Runs an async call to completion synchronously WITHOUT deadlocking on a captured
    /// <see cref="SynchronizationContext"/>. Dispatches onto a ThreadPool thread (no captured
    /// context) so awaited continuations never post back to a blocked caller thread.
    /// </summary>
    internal static T RunSync<T>(Func<Task<T>> asyncCall) =>
        Task.Run(asyncCall).GetAwaiter().GetResult();

    /// <summary>Void overload of <see cref="RunSync{T}"/>.</summary>
    internal static void RunSync(Func<Task> asyncCall) =>
        Task.Run(asyncCall).GetAwaiter().GetResult();

    // ── Top-level facade methods (blocking twins) ──────────────────────────────

    /// <summary>Scrapes a URL and returns rendered content (blocking).</summary>
    public ScrapeResult Scrape(
        string url, Dictionary<string, object?>? extra = null, bool raiseOnResultError = true,
        CancellationToken cancellationToken = default) =>
        RunSync(() => _async.ScrapeAsync(url, extra, raiseOnResultError, cancellationToken));

    /// <summary>Searches the web and returns results (blocking).</summary>
    public SearchResult Search(
        string query, Dictionary<string, object?>? extra = null, string? providerKey = null,
        CancellationToken cancellationToken = default) =>
        RunSync(() => _async.SearchAsync(query, extra, providerKey, cancellationToken));

    /// <summary>Searches the web with <see cref="SearchOptions"/> (blocking) — incl. <c>Wait</c>.</summary>
    public SearchResult Search(
        string query, SearchOptions options, CancellationToken cancellationToken = default) =>
        RunSync(() => _async.SearchAsync(query, options, cancellationToken));

    /// <summary>Searches and blocks until the search job is terminal via the SDK-owned bounded poll.</summary>
    public SearchResult SearchAndWait(
        string query, Dictionary<string, object?>? extra = null, string? providerKey = null,
        TimeSpan? timeout = null, CancellationToken cancellationToken = default) =>
        RunSync(() => _async.SearchAndWaitAsync(query, extra, providerKey, timeout, cancellationToken));

    /// <summary>Extracts structured data from a URL using a JSON Schema (blocking).</summary>
    public Dictionary<string, object?> Extract(
        string url, Dictionary<string, object?> schema, Dictionary<string, object?>? extra = null,
        bool raiseOnResultError = true, CancellationToken cancellationToken = default) =>
        RunSync(() => _async.ExtractAsync(url, schema, extra, raiseOnResultError, cancellationToken));

    /// <summary>Starts a deep crawl from a seed URL (blocking).</summary>
    public CrawlRun Crawl(
        string url, Dictionary<string, object?>? extra = null, bool raiseOnResultError = true,
        CancellationToken cancellationToken = default) =>
        RunSync(() => _async.CrawlAsync(url, extra, raiseOnResultError, cancellationToken));

    /// <summary>Maps all URLs reachable from a seed URL (blocking) — the "links" lane.</summary>
    public SearchResult Map(
        string url, Dictionary<string, object?>? extra = null, CancellationToken cancellationToken = default) =>
        RunSync(() => _async.MapAsync(url, extra, cancellationToken));

    /// <summary>Renders a URL and returns the rendered-content envelope (blocking).</summary>
    public ScrapeResult Content(
        string url, string engine = "auto", Dictionary<string, object?>? extra = null,
        CancellationToken cancellationToken = default) =>
        RunSync(() => _async.ContentAsync(url, engine, extra, cancellationToken));

    /// <summary>Renders a URL to a PDF and returns the raw <c>application/pdf</c> bytes (blocking).</summary>
    public byte[] Pdf(
        string url, string paperFormat = "a4", bool landscape = false, string engine = "auto",
        Dictionary<string, object?>? extra = null, CancellationToken cancellationToken = default) =>
        RunSync(() => _async.PdfAsync(url, paperFormat, landscape, engine, extra, cancellationToken));

    /// <summary>Captures a URL as an image and returns the raw <c>image/png</c> bytes (blocking).</summary>
    public byte[] Screenshot(
        string url, string format = "png", bool fullPage = false, string? screenshotSelector = null,
        Dictionary<string, object?>? extra = null, CancellationToken cancellationToken = default) =>
        RunSync(() => _async.ScreenshotAsync(url, format, fullPage, screenshotSelector, extra, cancellationToken));

    /// <summary>Runs an autonomous agent task from a natural-language instruction (blocking, BYO/gated).</summary>
    public Dictionary<string, object?> Agent(
        string url, string instruction, Dictionary<string, object?>? providerConfig = null,
        CancellationToken cancellationToken = default) =>
        RunSync(() => _async.AgentAsync(url, instruction, providerConfig, cancellationToken));

    /// <summary>Runs an autonomous agent task with a fully-specified request body (blocking).</summary>
    public Dictionary<string, object?> Agent(
        Dictionary<string, object?> task, CancellationToken cancellationToken = default) =>
        RunSync(() => _async.AgentAsync(task, cancellationToken));

    /// <summary>Lists the persisted session storage-states (blocking).</summary>
    public Dictionary<string, object?> StorageStates(CancellationToken cancellationToken = default) =>
        RunSync(() => _async.StorageStatesAsync(cancellationToken));

    // ── Full-surface top-level methods (blocking twins; / ) ───────

    /// <summary>Returns the authenticated account/identity summary (blocking). GET /v1/me.</summary>
    public Dictionary<string, object?> Me(CancellationToken cancellationToken = default) =>
        RunSync(() => _async.MeAsync(cancellationToken));

    /// <summary>Returns the account usage / quota summary (blocking). GET /v1/me/usage.</summary>
    public Dictionary<string, object?> Usage(string? period = null, CancellationToken cancellationToken = default) =>
        RunSync(() => _async.UsageAsync(period, cancellationToken));

    /// <summary>Returns the customer-safe persona for a running session (blocking).
    /// GET /v1/me/identities/{session_id}/persona (device_class/os_class/browser_class/locale).</summary>
    public Dictionary<string, object?> SessionPersona(string sessionId, CancellationToken cancellationToken = default) =>
        RunSync(() => _async.SessionPersonaAsync(sessionId, cancellationToken));

    /// <summary>Submits a batch of URLs to scrape (blocking). POST /v1/scrape/batch.</summary>
    public Dictionary<string, object?> ScrapeBatch(
        IEnumerable<string> urls, Dictionary<string, object?>? extra = null,
        CancellationToken cancellationToken = default) =>
        RunSync(() => _async.ScrapeBatchAsync(urls, extra, cancellationToken));

    /// <summary>Fetches a search job's state by id (blocking). GET /v1/search/jobs/{job_id}.</summary>
    public Dictionary<string, object?> SearchJob(string jobId, CancellationToken cancellationToken = default) =>
        RunSync(() => _async.SearchJobAsync(jobId, cancellationToken));

    /// <summary>Fetches a deep-crawl run's status by id (blocking). GET /v1/crawl/deep/{run_id}.</summary>
    public Dictionary<string, object?> CrawlStatus(string runId, CancellationToken cancellationToken = default) =>
        RunSync(() => _async.CrawlStatusAsync(runId, cancellationToken));

    /// <summary>Attaches a storage-state to a profile (blocking). POST /v1/storage-states/{id_or_name}/attach.</summary>
    public Dictionary<string, object?> StorageStateAttach(
        string idOrName, string? profileId = null, CancellationToken cancellationToken = default) =>
        RunSync(() => _async.StorageStates.AttachAsync(idOrName, profileId, cancellationToken));

    /// <summary>Detaches a storage-state from a profile (blocking). POST /v1/storage-states/detach.</summary>
    public Dictionary<string, object?> StorageStateDetach(
        string? profileId = null, CancellationToken cancellationToken = default) =>
        RunSync(() => _async.StorageStates.DetachAsync(profileId, cancellationToken));

    public void Dispose() => _async.Dispose();

    // ─────────────────────────────────────────────────────────────────────────
    // Sub-client synchronous wrappers
    // ─────────────────────────────────────────────────────────────────────────

    public sealed class CrawlRunsSync
    {
        private readonly GhostCrawlClient.CrawlRunsClient _c;
        internal CrawlRunsSync(GhostCrawlClient.CrawlRunsClient c) => _c = c;

        /// <summary>Starts a crawl run (optionally blocking until terminal when <paramref name="wait"/> is true).</summary>
        public Dictionary<string, object?> Start(
            string url, Dictionary<string, object?>? extra = null, bool raiseOnResultError = true,
            bool wait = false, TimeSpan? waitTimeout = null, CancellationToken ct = default) =>
            RunSync(() => _c.StartAsync(url, extra, raiseOnResultError, wait, waitTimeout, ct));

        /// <summary>Blocks until a crawl run reaches a terminal state (event-driven server long-poll).</summary>
        public Dictionary<string, object?> WaitForCompletion(
            string runId, TimeSpan? timeout = null, CancellationToken ct = default) =>
            RunSync(() => _c.WaitForCompletionAsync(runId, timeout, ct));

        public Dictionary<string, object?> List(CancellationToken ct = default) =>
            RunSync(() => _c.ListAsync(ct));

        public Dictionary<string, object?> Get(string runId, CancellationToken ct = default) =>
            RunSync(() => _c.GetAsync(runId, ct));

        public Dictionary<string, object?> Cancel(string runId, CancellationToken ct = default) =>
            RunSync(() => _c.CancelAsync(runId, ct));

        public Dictionary<string, object?> Resume(string runId, CancellationToken ct = default) =>
            RunSync(() => _c.ResumeAsync(runId, ct));
    }

    public sealed class SessionsSync
    {
        private readonly GhostCrawlClient.SessionsClient _c;
        internal SessionsSync(GhostCrawlClient.SessionsClient c) => _c = c;

        /// <summary>
        /// Creates a browser session (blocking). Profile-based when <paramref name="profileName"/>
        /// is set; otherwise an engine-based ad-hoc session on <paramref name="engine"/>
        /// ("chrome"/"firefox"/"webkit"/"auto"; default "auto"). Pass exactly one.
        /// </summary>
        public Dictionary<string, object?> Create(
            string? profileName = null, string? engine = null,
            Dictionary<string, object?>? extra = null, CancellationToken ct = default) =>
            RunSync(() => _c.CreateAsync(profileName, engine, extra, ct));

        public Dictionary<string, object?> List(CancellationToken ct = default) =>
            RunSync(() => _c.ListAsync(ct));

        public Dictionary<string, object?> Extend(string sessionId, int durationSeconds, CancellationToken ct = default) =>
            RunSync(() => _c.ExtendAsync(sessionId, durationSeconds, ct));

        public Dictionary<string, object?> Release(string sessionId, CancellationToken ct = default) =>
            RunSync(() => _c.ReleaseAsync(sessionId, ct));

        public Dictionary<string, object?> Pin(
            string sessionId, Dictionary<string, object?>? extra = null, CancellationToken ct = default) =>
            RunSync(() => _c.PinAsync(sessionId, extra, ct));

        public Dictionary<string, object?> Takeover(
            string sessionId, Dictionary<string, object?>? extra = null, CancellationToken ct = default) =>
            RunSync(() => _c.TakeoverAsync(sessionId, extra, ct));

        public Dictionary<string, object?> TakeoverToken(string sessionId, CancellationToken ct = default) =>
            RunSync(() => _c.TakeoverTokenAsync(sessionId, ct));

        public Dictionary<string, object?> TakeoverRelease(string sessionId, CancellationToken ct = default) =>
            RunSync(() => _c.TakeoverReleaseAsync(sessionId, ct));

        public Dictionary<string, object?> Terminate(string sessionId, CancellationToken ct = default) =>
            RunSync(() => _c.TerminateAsync(sessionId, ct));

        public Dictionary<string, object?> RecordingStart(
            string profileId, Dictionary<string, object?>? extra = null, CancellationToken ct = default) =>
            RunSync(() => _c.RecordingStartAsync(profileId, extra, ct));

        public Dictionary<string, object?> RecordingStop(string profileId, CancellationToken ct = default) =>
            RunSync(() => _c.RecordingStopAsync(profileId, ct));

        public Dictionary<string, object?> Step(
            string sessionId, Dictionary<string, object?>? body = null, CancellationToken ct = default) =>
            RunSync(() => _c.StepAsync(sessionId, body, ct));
    }

    public sealed class ProfilesSync
    {
        private readonly GhostCrawlClient.ProfilesClient _c;
        internal ProfilesSync(GhostCrawlClient.ProfilesClient c) => _c = c;

        public Dictionary<string, object?> List(CancellationToken ct = default) =>
            RunSync(() => _c.ListAsync(ct));

        public Dictionary<string, object?> Get(string name, CancellationToken ct = default) =>
            RunSync(() => _c.GetAsync(name, ct));

        public Dictionary<string, object?> Create(
            string name, Dictionary<string, object?>? config = null, CancellationToken ct = default) =>
            RunSync(() => _c.CreateAsync(name, config, ct));

        public Dictionary<string, object?> Update(
            string name, Dictionary<string, object?> config, CancellationToken ct = default) =>
            RunSync(() => _c.UpdateAsync(name, config, ct));

        public Dictionary<string, object?> Delete(string name, CancellationToken ct = default) =>
            RunSync(() => _c.DeleteAsync(name, ct));
    }

    public sealed class WebhooksSync
    {
        private readonly GhostCrawlClient.WebhooksClient _c;
        internal WebhooksSync(GhostCrawlClient.WebhooksClient c) => _c = c;

        public Dictionary<string, object?> List(CancellationToken ct = default) =>
            RunSync(() => _c.ListAsync(ct));

        public Dictionary<string, object?> Get(string webhookId, CancellationToken ct = default) =>
            RunSync(() => _c.GetAsync(webhookId, ct));

        public Dictionary<string, object?> Create(
            string url, IList<string>? events = null, Dictionary<string, object?>? extra = null,
            CancellationToken ct = default) =>
            RunSync(() => _c.CreateAsync(url, events, extra, ct));

        public void Delete(string webhookId, CancellationToken ct = default) =>
            RunSync(() => _c.DeleteAsync(webhookId, ct));

        public Dictionary<string, object?> RotateSecret(string webhookId, CancellationToken ct = default) =>
            RunSync(() => _c.RotateSecretAsync(webhookId, ct));

        public Dictionary<string, object?> ListDeliveries(string webhookId, CancellationToken ct = default) =>
            RunSync(() => _c.ListDeliveriesAsync(webhookId, ct));

        public Dictionary<string, object?> Deliveries(string webhookId, CancellationToken ct = default) =>
            RunSync(() => _c.DeliveriesAsync(webhookId, ct));

        public Dictionary<string, object?> RetryDelivery(
            string webhookId, string deliveryId, CancellationToken ct = default) =>
            RunSync(() => _c.RetryDeliveryAsync(webhookId, deliveryId, ct));
    }

    public sealed class SchedulesSync
    {
        private readonly GhostCrawlClient.SchedulesClient _c;
        internal SchedulesSync(GhostCrawlClient.SchedulesClient c) => _c = c;

        public Dictionary<string, object?> List(CancellationToken ct = default) =>
            RunSync(() => _c.ListAsync(ct));

        public Dictionary<string, object?> Get(string scheduleId, CancellationToken ct = default) =>
            RunSync(() => _c.GetAsync(scheduleId, ct));

        public Dictionary<string, object?> Create(
            string cron, Dictionary<string, object?>? task = null, Dictionary<string, object?>? extra = null,
            CancellationToken ct = default) =>
            RunSync(() => _c.CreateAsync(cron, task, extra, ct));

        public Dictionary<string, object?> Delete(string scheduleId, CancellationToken ct = default) =>
            RunSync(() => _c.DeleteAsync(scheduleId, ct));
    }

    public sealed class DatasetsSync
    {
        private readonly GhostCrawlClient.DatasetsClient _c;
        internal DatasetsSync(GhostCrawlClient.DatasetsClient c) => _c = c;

        public Dictionary<string, object?> List(CancellationToken ct = default) =>
            RunSync(() => _c.ListAsync(ct));

        public Dictionary<string, object?> Get(string name, CancellationToken ct = default) =>
            RunSync(() => _c.GetAsync(name, ct));

        public Dictionary<string, object?> Create(string name, CancellationToken ct = default) =>
            RunSync(() => _c.CreateAsync(name, ct));

        public Dictionary<string, object?> Delete(string name, CancellationToken ct = default) =>
            RunSync(() => _c.DeleteAsync(name, ct));

        public Dictionary<string, object?> Rows(string name, CancellationToken ct = default) =>
            RunSync(() => _c.RowsAsync(name, ct));

        public Dictionary<string, object?> Append(string name, IList<object?> rows, CancellationToken ct = default) =>
            RunSync(() => _c.AppendAsync(name, rows, ct));
    }

    public sealed class RecordingsSync
    {
        private readonly GhostCrawlClient.RecordingsClient _c;
        internal RecordingsSync(GhostCrawlClient.RecordingsClient c) => _c = c;

        public Dictionary<string, object?> List(CancellationToken ct = default) =>
            RunSync(() => _c.ListAsync(ct));

        public Dictionary<string, object?> Get(string recordingId, CancellationToken ct = default) =>
            RunSync(() => _c.GetAsync(recordingId, ct));

        public void Delete(string recordingId, CancellationToken ct = default) =>
            RunSync(() => _c.DeleteAsync(recordingId, ct));

        /// <summary>The visual live-view sub-client for a session (blocking twin).</summary>
        public VisualSync Visual(string sessionId) => new VisualSync(_c.Visual(sessionId));

        /// <summary>Convenience: begin watching a session's visual live-view (blocking).</summary>
        public Dictionary<string, object?> Watch(string sessionId, CancellationToken ct = default) =>
            RunSync(() => _c.WatchAsync(sessionId, ct));

        public sealed class VisualSync
        {
            private readonly GhostCrawlClient.RecordingsClient.VisualClient _v;
            internal VisualSync(GhostCrawlClient.RecordingsClient.VisualClient v) => _v = v;

            public Dictionary<string, object?> Start(
                Dictionary<string, object?>? extra = null, CancellationToken ct = default) =>
                RunSync(() => _v.StartAsync(extra, ct));

            public Dictionary<string, object?> Stop(CancellationToken ct = default) =>
                RunSync(() => _v.StopAsync(ct));

            public Dictionary<string, object?> Frames(
                string? cursor = null, int? limit = null, CancellationToken ct = default) =>
                RunSync(() => _v.FramesAsync(cursor, limit, ct));

            public Dictionary<string, object?> Get(CancellationToken ct = default) =>
                RunSync(() => _v.GetAsync(ct));

            public Dictionary<string, object?> Watch(CancellationToken ct = default) =>
                RunSync(() => _v.WatchAsync(ct));
        }
    }

    public sealed class CdpSync
    {
        private readonly GhostCrawlClient.CdpClient _c;
        internal CdpSync(GhostCrawlClient.CdpClient c) => _c = c;

        public Dictionary<string, object?> Frame(
            Dictionary<string, object?>? body = null, CancellationToken ct = default) =>
            RunSync(() => _c.FrameAsync(body, ct));

        public Dictionary<string, object?> Input(
            Dictionary<string, object?>? body = null, CancellationToken ct = default) =>
            RunSync(() => _c.InputAsync(body, ct));

        public Dictionary<string, object?> Url(
            Dictionary<string, object?>? body = null, CancellationToken ct = default) =>
            RunSync(() => _c.UrlAsync(body, ct));
    }

    public sealed class PageSync
    {
        private readonly GhostCrawlClient.PageClient _c;
        internal PageSync(GhostCrawlClient.PageClient c) => _c = c;

        public Dictionary<string, object?> GetCookies(CancellationToken ct = default) =>
            RunSync(() => _c.GetCookiesAsync(ct));

        public Dictionary<string, object?> SetCookies(
            Dictionary<string, object?> body, CancellationToken ct = default) =>
            RunSync(() => _c.SetCookiesAsync(body, ct));

        public Dictionary<string, object?> DeleteCookies(CancellationToken ct = default) =>
            RunSync(() => _c.DeleteCookiesAsync(ct));

        public Dictionary<string, object?> DomSnapshot(
            Dictionary<string, object?>? body = null, CancellationToken ct = default) =>
            RunSync(() => _c.DomSnapshotAsync(body, ct));

        public Dictionary<string, object?> Download(
            Dictionary<string, object?>? body = null, CancellationToken ct = default) =>
            RunSync(() => _c.DownloadAsync(body, ct));

        public Dictionary<string, object?> Eval(
            Dictionary<string, object?> body, CancellationToken ct = default) =>
            RunSync(() => _c.EvalAsync(body, ct));

        public Dictionary<string, object?> Har(
            Dictionary<string, object?>? body = null, CancellationToken ct = default) =>
            RunSync(() => _c.HarAsync(body, ct));

        public Dictionary<string, object?> Scroll(
            Dictionary<string, object?>? body = null, CancellationToken ct = default) =>
            RunSync(() => _c.ScrollAsync(body, ct));

        public Dictionary<string, object?> Upload(
            Dictionary<string, object?> body, CancellationToken ct = default) =>
            RunSync(() => _c.UploadAsync(body, ct));

        public Dictionary<string, object?> Wait(
            Dictionary<string, object?>? body = null, CancellationToken ct = default) =>
            RunSync(() => _c.WaitAsync(body, ct));
    }

    public sealed class DownloadsSync
    {
        private readonly GhostCrawlClient.DownloadsClient _c;
        internal DownloadsSync(GhostCrawlClient.DownloadsClient c) => _c = c;

        public Dictionary<string, object?> List(CancellationToken ct = default) =>
            RunSync(() => _c.ListAsync(ct));

        public Dictionary<string, object?> Get(string downloadId, CancellationToken ct = default) =>
            RunSync(() => _c.GetAsync(downloadId, ct));

        public Dictionary<string, object?> Delete(string downloadId, CancellationToken ct = default) =>
            RunSync(() => _c.DeleteAsync(downloadId, ct));
    }

    public sealed class KVSync
    {
        private readonly GhostCrawlClient.KVClient _c;
        internal KVSync(GhostCrawlClient.KVClient c) => _c = c;

        public Dictionary<string, object?> Get(string key, CancellationToken ct = default) =>
            RunSync(() => _c.GetAsync(key, ct));

        public Dictionary<string, object?> Set(string key, object? value, CancellationToken ct = default) =>
            RunSync(() => _c.SetAsync(key, value, ct));

        public Dictionary<string, object?> Delete(string key, CancellationToken ct = default) =>
            RunSync(() => _c.DeleteAsync(key, ct));
    }
}
