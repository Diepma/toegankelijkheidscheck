/**
 * How the screen talks to the scan: the scan API (E2-F2-01). POST /api/scans starts a scan, GET /api/scans/{id}
 * follows it until it is done or has failed. The simulated client of D-11 is gone now the real scan exists.
 */
export type ScanStep = "queued" | "running";

/** A text from the server, in both languages (D-07). */
export type Localized = { nl: string; en: string };

/** What the screen shows when a scan is done, until the report screen (E2-F3-02) exists. needsReview counts the
 * success criteria a person still has to check (the result's to_check, E2-F2-03). */
export type ScanSummary = { issues: number; criteria: string[]; needsReview: number };

/** A scan that did not go: refused (the address, shown by the field) or failed, with the server's explanation. */
export class ScanFailed extends Error {
  constructor(
    readonly reason: string,
    readonly explanation: Localized,
    readonly refused: boolean,
  ) {
    super(reason);
    this.name = "ScanFailed";
  }
}

export type ScanClient = {
  scan(url: string, onStep: (step: ScanStep) => void): Promise<ScanSummary>;
};

type Finding = { criteria?: string[] };
type ScanView = {
  status?: string;
  reason?: string;
  message?: Localized;
  result?: { violations?: Finding[]; to_check?: { number: string }[] };
};

function failure(body: ScanView, refused: boolean): Error {
  if (body && typeof body.reason === "string" && body.message?.nl && body.message?.en) {
    return new ScanFailed(body.reason, body.message, refused);
  }
  return new Error("unexpected answer from the scan API");
}

export function summarize(result: ScanView["result"]): ScanSummary {
  const violations = result?.violations ?? [];
  const criteria = [...new Set(violations.flatMap((finding) => finding.criteria ?? []))].sort((a, b) =>
    a.localeCompare(b, "en", { numeric: true }),
  );
  return { issues: violations.length, criteria, needsReview: (result?.to_check ?? []).length };
}

const wait = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

export function apiScanClient({
  fetch = (...args: Parameters<typeof globalThis.fetch>) => globalThis.fetch(...args),
  pollMs = 1000,
}: { fetch?: typeof globalThis.fetch; pollMs?: number } = {}): ScanClient {
  return {
    async scan(url, onStep) {
      const started = await fetch("/api/scans", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url }),
      });
      const start = await started.json().catch(() => ({}));
      if (started.status === 422) throw failure(start, true);
      if (started.status === 429) throw failure(start, false);
      if (started.status !== 202 || typeof start.id !== "number") throw new Error(`scan not started: ${started.status}`);

      let last: string | undefined;
      for (;;) {
        const answer = await fetch(`/api/scans/${start.id}`);
        if (!answer.ok) throw new Error(`scan not found: ${answer.status}`);
        const body: ScanView = await answer.json();
        if (body.status === "done") return summarize(body.result);
        if (body.status === "failed") throw failure(body, false);
        if ((body.status === "queued" || body.status === "running") && body.status !== last) {
          last = body.status;
          onStep(body.status);
        }
        await wait(pollMs);
      }
    },
  };
}
