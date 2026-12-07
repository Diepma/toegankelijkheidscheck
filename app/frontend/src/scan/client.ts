/**
 * How the screen talks to the scan: the scan API (E2-F2-01). POST /api/scans starts a scan, GET /api/scans/{id}
 * follows it until it is done or has failed; GET /api/criteria gives the help per success criterion (E2-F2-03), once.
 */
export type ScanStep = "queued" | "running";

/** A text from the server, in both languages (D-07). */
export type Localized = { nl: string; en: string };

/** One element axe pointed at: its selector and its HTML, as the scanned page had it. Untrusted: shown as text only. */
export type Element = { target: string; html: string };
export type Finding = { rule: string; criteria: string[]; impact: string | null; help: string; elements: Element[] };
export type CriterionView = { number: string; level: string; name: Localized; en301549: string | null; wcag: string };
export type ToCheck = { number: string; level: string; name: Localized; why: "axe_unsure" | "partly_tested" | "not_tested" };
export type ScanResult = {
  violations: Finding[];
  needs_review: Finding[];
  criteria: CriterionView[];
  to_check: ToCheck[];
};

/** What a criterion means, who is hindered and how to fix it, in both languages; whose work it usually is. */
export type HelpText = { means: string; who: string; fix: string };
export type Role = "editor" | "developer" | "both";
export type NormCriterion = CriterionView & { role: Role; help: { nl: HelpText; en: HelpText } };

/** A finished scan with the help to read it by. norm is empty when the help could not be fetched. */
export type ScanReport = { result: ScanResult; norm: NormCriterion[] };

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
  scan(url: string, onStep: (step: ScanStep) => void): Promise<ScanReport>;
};

type ScanView = {
  status?: string;
  reason?: string;
  message?: Localized;
  result?: Partial<ScanResult>;
};

function failure(body: ScanView, refused: boolean): Error {
  if (body && typeof body.reason === "string" && body.message?.nl && body.message?.en) {
    return new ScanFailed(body.reason, body.message, refused);
  }
  return new Error("unexpected answer from the scan API");
}

function complete(result: Partial<ScanResult> | undefined): ScanResult {
  return {
    violations: result?.violations ?? [],
    needs_review: result?.needs_review ?? [],
    criteria: result?.criteria ?? [],
    to_check: result?.to_check ?? [],
  };
}

const wait = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

export function apiScanClient({
  fetch = (...args: Parameters<typeof globalThis.fetch>) => globalThis.fetch(...args),
  pollMs = 1000,
}: { fetch?: typeof globalThis.fetch; pollMs?: number } = {}): ScanClient {
  let norm: NormCriterion[] | undefined;

  /** The help is the same for every scan: fetched once, and a report without it is still a report. */
  async function help(): Promise<NormCriterion[]> {
    if (norm) return norm;
    try {
      const answer = await fetch("/api/criteria");
      const body = answer.ok ? await answer.json() : undefined;
      if (!Array.isArray(body?.criteria)) return [];
      norm = body.criteria as NormCriterion[];
      return norm;
    } catch {
      return [];
    }
  }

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
        if (body.status === "done") return { result: complete(body.result), norm: await help() };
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
