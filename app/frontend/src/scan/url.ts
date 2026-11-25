export type UrlProblem = "empty" | "invalid" | "scheme";

/** What a person typed, as an absolute http(s) URL, or why it is not one. A missing scheme means https. */
export function checkUrl(input: string): { ok: true; url: string } | { ok: false; problem: UrlProblem } {
  const text = input.trim();
  if (!text) return { ok: false, problem: "empty" };
  const hasScheme = /^[a-z][a-z0-9+.-]*:/i.test(text);
  const withScheme = hasScheme ? text : `https://${text}`;
  let parsed: URL;
  try {
    parsed = new URL(withScheme);
  } catch {
    return { ok: false, problem: "invalid" };
  }
  if (parsed.protocol !== "http:" && parsed.protocol !== "https:") return { ok: false, problem: "scheme" };
  if (!parsed.hostname || /\s/.test(text) || (!parsed.hostname.includes(".")))
    return { ok: false, problem: "invalid" };
  return { ok: true, url: parsed.href };
}
