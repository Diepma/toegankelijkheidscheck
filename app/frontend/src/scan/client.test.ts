import { apiScanClient, ScanFailed, type ScanStep } from "./client";

type Answer = { status: number; body: unknown };

/** A fetch that answers from a script: the POST once, then each GET in turn. */
function scripted(post: Answer, polls: Answer[] = []) {
  const calls: { url: string; method: string; body?: string }[] = [];
  const fetch = vi.fn(async (url: string, init?: RequestInit) => {
    calls.push({ url, method: init?.method ?? "GET", body: init?.body as string | undefined });
    const answer = (init?.method ?? "GET") === "POST" ? post : polls.shift();
    if (!answer) throw new Error("no more answers");
    return new Response(JSON.stringify(answer.body), { status: answer.status });
  });
  return { fetch: fetch as unknown as typeof globalThis.fetch, calls };
}

const message = { nl: "Uitleg", en: "Explanation" };
const client = (fetch: typeof globalThis.fetch) => apiScanClient({ fetch, pollMs: 0 });

describe("the scan client against the API", () => {
  it("starts the scan, follows it and gives the summary of the result", async () => {
    const api = scripted({ status: 202, body: { id: 7, status: "queued" } }, [
      { status: 200, body: { status: "queued" } },
      { status: 200, body: { status: "running" } },
      { status: 200, body: { status: "running" } },
      {
        status: 200,
        body: {
          status: "done",
          result: {
            violations: [
              { rule: "image-alt", criteria: ["1.1.1"] },
              { rule: "color-contrast", criteria: ["1.4.3"] },
              { rule: "role-img-alt", criteria: ["1.1.1"] },
            ],
            needs_review: [{ rule: "x", criteria: [] }],
            to_check: [{ number: "1.2.1" }, { number: "2.4.7" }, { number: "4.1.3" }],
            blocked: [],
          },
        },
      },
    ]);
    const steps: ScanStep[] = [];
    const summary = await client(api.fetch).scan("https://voorbeeld.nl/", (step) => steps.push(step));
    expect(api.calls[0]).toEqual({
      url: "/api/scans",
      method: "POST",
      body: JSON.stringify({ url: "https://voorbeeld.nl/" }),
    });
    expect(api.calls.slice(1).map((call) => call.url)).toEqual(Array(4).fill("/api/scans/7"));
    // Every step is announced once, not at every poll.
    expect(steps).toEqual(["queued", "running"]);
    expect(summary).toEqual({ issues: 3, criteria: ["1.1.1", "1.4.3"], needsReview: 3 });
  });

  it("passes on a refused address as a refusal of the field, with the server's reason", async () => {
    const api = scripted({ status: 422, body: { reason: "not_public", message } });
    const error = await client(api.fetch).scan("http://intern/", () => {}).catch((e) => e);
    expect(error).toBeInstanceOf(ScanFailed);
    expect(error).toMatchObject({ reason: "not_public", explanation: message, refused: true });
  });

  it("passes on too many scans, not as a fault of the field", async () => {
    const api = scripted({ status: 429, body: { reason: "too_many", message } });
    const error = await client(api.fetch).scan("https://voorbeeld.nl/", () => {}).catch((e) => e);
    expect(error).toMatchObject({ reason: "too_many", explanation: message, refused: false });
  });

  it("passes on why a scan failed", async () => {
    const api = scripted({ status: 202, body: { id: 3 } }, [
      { status: 200, body: { status: "failed", reason: "timeout", message } },
    ]);
    const error = await client(api.fetch).scan("https://voorbeeld.nl/", () => {}).catch((e) => e);
    expect(error).toMatchObject({ reason: "timeout", explanation: message, refused: false });
  });

  it("fails plainly on an answer it does not understand", async () => {
    const odd = scripted({ status: 500, body: "nope" });
    await expect(client(odd.fetch).scan("https://voorbeeld.nl/", () => {})).rejects.toThrow();
    const lost = scripted({ status: 202, body: { id: 3 } }, [{ status: 404, body: {} }]);
    await expect(client(lost.fetch).scan("https://voorbeeld.nl/", () => {})).rejects.toThrow();
    const unreadable = scripted({ status: 422, body: { detail: [] } });
    const error = await client(unreadable.fetch).scan("https://voorbeeld.nl/", () => {}).catch((e) => e);
    expect(error).not.toBeInstanceOf(ScanFailed);
  });
});
