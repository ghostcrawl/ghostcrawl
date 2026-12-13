// ErrorCodes — the canonical GhostCrawl error code set.
//
// Mirrors ghostcrawl/errors/codes.json (the single source of truth). Do not hand-diverge the set.

using System.Collections.Generic;

namespace GhostCrawlSdk;

/// <summary>
/// Mirrors ghostcrawl/errors/codes.json (the single source of truth). Do not hand-diverge the set.
/// </summary>
/// <remarks>
/// The GhostCrawl API surfaces errors over two channels:
/// <list type="bullet">
///   <item>
///     <description>
///       <b>problem</b> — <i>our</i> failure. A non-2xx <c>application/problem+json</c> response.
///       These are wrapped into <see cref="GhostCrawlException"/> (and subclasses).
///     </description>
///   </item>
///   <item>
///     <description>
///       <b>result</b> — a <i>target</i> failure. An HTTP 200 response whose body carries
///       <c>ok:false</c> with a <c>result_error</c>. These surface as <see cref="ScrapeException"/>.
///     </description>
///   </item>
/// </list>
/// </remarks>
public static class ErrorCodes
{
    // ── problem channel (our failure → non-2xx) ────────────────────────────────
    public const string BadRequest = "bad_request";
    public const string Unauthorized = "unauthorized";
    public const string Forbidden = "forbidden";
    public const string PaymentRequired = "payment_required";
    public const string NotFound = "not_found";
    public const string Conflict = "conflict";
    public const string ByoProxyInvalid = "byo_proxy_invalid";
    public const string TierUnavailable = "tier_unavailable";
    public const string RoutingModeIncoherentClaimOs = "routing_mode_incoherent_claim_os";
    public const string RateLimited = "rate_limited";
    public const string QuotaBackendUnavailable = "quota_backend_unavailable";
    public const string PoolExhausted = "pool_exhausted";
    public const string EgressIntegrityFailed = "egress_integrity_failed";
    public const string RenderHung = "render_hung";
    public const string EngineCrashed = "engine_crashed";
    public const string RenderTimeout = "render_timeout";
    public const string EngineTimeout = "engine_timeout";
    public const string ServiceUnavailable = "service_unavailable";
    public const string InternalError = "internal_error";

    // ── result channel (target failure → HTTP 200 + result_error) ──────────────
    public const string TargetHttpError = "target_http_error";
    public const string NavigationFailed = "navigation_failed";
    public const string Blocked = "blocked";
    public const string CaptchaRequired = "captcha_required";
    public const string EmptyContent = "empty_content";

    /// <summary>
    /// Catalog of every canonical code, mirroring ghostcrawl/errors/codes.json:
    /// the nominal HTTP status, whether the error is retryable, and which channel it travels on
    /// (<c>"problem"</c> or <c>"result"</c>).
    /// </summary>
    internal static readonly Dictionary<string, (int Http, bool Retryable, string Channel)> Catalog =
        new()
        {
            // problem channel
            [BadRequest] = (400, false, "problem"),
            [Unauthorized] = (401, false, "problem"),
            [Forbidden] = (403, false, "problem"),
            [PaymentRequired] = (402, false, "problem"),
            [NotFound] = (404, false, "problem"),
            [Conflict] = (409, false, "problem"),
            [ByoProxyInvalid] = (422, false, "problem"),
            [TierUnavailable] = (400, false, "problem"),
            [RoutingModeIncoherentClaimOs] = (400, false, "problem"),
            [RateLimited] = (429, true, "problem"),
            [QuotaBackendUnavailable] = (503, true, "problem"),
            [PoolExhausted] = (503, true, "problem"),
            [EgressIntegrityFailed] = (503, true, "problem"),
            [RenderHung] = (503, true, "problem"),
            [EngineCrashed] = (503, true, "problem"),
            [RenderTimeout] = (504, true, "problem"),
            [EngineTimeout] = (504, true, "problem"),
            [ServiceUnavailable] = (503, true, "problem"),
            [InternalError] = (500, true, "problem"),

            // result channel
            [TargetHttpError] = (200, false, "result"),
            [NavigationFailed] = (200, false, "result"),
            [Blocked] = (200, true, "result"),
            [CaptchaRequired] = (200, true, "result"),
            [EmptyContent] = (200, false, "result"),
        };

    /// <summary>
    /// Returns whether the given canonical code is retryable. Unknown codes are treated as
    /// non-retryable.
    /// </summary>
    public static bool Retryable(string? code)
        => code is not null && Catalog.TryGetValue(code, out var meta) && meta.Retryable;

    /// <summary>
    /// Maps an HTTP status to its canonical problem-channel code. Used as a fallback when the
    /// response body did not carry an explicit <c>code</c>.
    /// </summary>
    public static string CodeForStatus(int status) => status switch
    {
        400 => BadRequest,
        401 => Unauthorized,
        402 => PaymentRequired,
        403 => Forbidden,
        404 => NotFound,
        409 => Conflict,
        422 => ByoProxyInvalid,
        429 => RateLimited,
        503 => ServiceUnavailable,
        504 => EngineTimeout,
        >= 500 => InternalError,
        _ => BadRequest,
    };

    /// <summary>
    /// Returns whether the given code belongs to the <c>result</c> channel (a target failure
    /// reported on an HTTP 200 response), as opposed to the <c>problem</c> channel (our failure).
    /// </summary>
    public static bool IsResultCode(string? code)
        => code is not null && Catalog.TryGetValue(code, out var meta) && meta.Channel == "result";
}
