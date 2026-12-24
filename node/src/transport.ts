/**
 * Transport middleware for the Kiota core path (Wave2 H3).
 *
 * Sits FIRST in the Kiota middleware chain, ahead of RetryHandler, so:
 *  - Idempotency-Key: one UUID per logical POST, set once on the shared
 *    RequestInit; Kiota retries re-execute downstream middleware with the
 *    same init, so every retry carries the SAME key and the backend
 *    IdempotencyMiddleware replays instead of double-charging. A
 *    caller-supplied key always wins; non-POSTs are untouched.
 *  - timeoutMs: an AbortController deadline wraps the whole downstream
 *    chain (including retries), so `timeoutMs` bounds Kiota-modeled calls
 *    too, not only the raw-fetch escape hatches.
 */
import type { Middleware } from "@microsoft/kiota-http-fetchlibrary";
import type { RequestOption } from "@microsoft/kiota-abstractions";

export function newIdempotencyKey(): string {
    const c = (globalThis as { crypto?: { randomUUID?: () => string } }).crypto;
    if (c?.randomUUID) return c.randomUUID();
    // Fallback for runtimes without WebCrypto randomUUID.
    return "xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx".replace(/[xy]/g, (ch) => {
        const r = Math.floor(Math.random() * 16);
        const v = ch === "x" ? r : (r & 0x3) | 0x8;
        return v.toString(16);
    });
}

function headerGet(headers: HeadersInit | undefined, name: string): string | null {
    if (!headers) return null;
    if (headers instanceof Headers) return headers.get(name);
    if (Array.isArray(headers)) {
        for (const [k, v] of headers) if (k.toLowerCase() === name.toLowerCase()) return v;
        return null;
    }
    for (const [k, v] of Object.entries(headers)) {
        if (k.toLowerCase() === name.toLowerCase()) return v;
    }
    return null;
}

function headerSet(init: RequestInit, name: string, value: string): void {
    if (init.headers instanceof Headers) {
        init.headers.set(name, value);
    } else if (Array.isArray(init.headers)) {
        init.headers.push([name, value]);
    } else {
        init.headers = { ...(init.headers ?? {}), [name]: value };
    }
}

/** Stamp Idempotency-Key on a POST init if absent. Returns the key used. */
export function stampIdempotencyKey(init: RequestInit): string | undefined {
    if ((init.method ?? "GET").toUpperCase() !== "POST") return undefined;
    const existing = headerGet(init.headers, "Idempotency-Key");
    if (existing) return existing;
    const key = newIdempotencyKey();
    headerSet(init, "Idempotency-Key", key);
    return key;
}

export class IdempotencyTimeoutMiddleware implements Middleware {
    next: Middleware | undefined;

    constructor(private readonly timeoutMs: number) {}

    async execute(
        url: string,
        requestInit: RequestInit,
        requestOptions?: Record<string, RequestOption>,
    ): Promise<Response> {
        stampIdempotencyKey(requestInit);
        if (!this.next) throw new Error("IdempotencyTimeoutMiddleware: no next middleware");
        if (!(this.timeoutMs > 0)) return this.next.execute(url, requestInit, requestOptions);

        const controller = new AbortController();
        const callerSignal = requestInit.signal ?? undefined;
        const onAbort = (): void => controller.abort(callerSignal?.reason);
        if (callerSignal) {
            if (callerSignal.aborted) controller.abort(callerSignal.reason);
            else callerSignal.addEventListener("abort", onAbort, { once: true });
        }
        const timer = setTimeout(() => {
            controller.abort(
                new Error(`Request to ${url} timed out after ${this.timeoutMs.toString()}ms`),
            );
        }, this.timeoutMs);
        try {
            return await this.next.execute(
                url,
                { ...requestInit, signal: controller.signal },
                requestOptions,
            );
        } finally {
            clearTimeout(timer);
            if (callerSignal) callerSignal.removeEventListener("abort", onAbort);
        }
    }
}
