import { useEffect, useId, useRef, useState, type FormEvent } from "react";
import { useI18n } from "../i18n";
import type { MessageKey } from "../i18n/nl";
import { ScanFailed, type Localized, type ScanClient, type ScanStep, type ScanSummary } from "../scan/client";
import { checkUrl, type UrlProblem } from "../scan/url";

type State =
  | { kind: "idle" }
  | { kind: "error"; problem: UrlProblem | "failed" }
  | { kind: "refused"; explanation: Localized; field: boolean }
  | { kind: "busy"; url: string; step: ScanStep | null }
  | { kind: "done"; url: string; summary: ScanSummary };

const problemKey: Record<UrlProblem | "failed", MessageKey> = {
  empty: "scan.error.empty",
  invalid: "scan.error.invalid",
  scheme: "scan.error.scheme",
  failed: "scan.error.failed",
};

/** One field, one button. Start, progress, end and errors are announced in one live region that is always there. */
export function ScanForm({ client }: { client: ScanClient }) {
  const { t, lang } = useI18n();
  const [input, setInput] = useState("");
  const [state, setState] = useState<State>({ kind: "idle" });
  const fieldRef = useRef<HTMLInputElement>(null);
  const doneRef = useRef<HTMLHeadingElement>(null);
  const hintId = useId();
  const errorId = useId();

  useEffect(() => {
    if (state.kind === "done") doneRef.current?.focus();
  }, [state.kind]);

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (state.kind === "busy") return;
    const checked = checkUrl(input);
    if (!checked.ok) {
      setState({ kind: "error", problem: checked.problem });
      fieldRef.current?.focus();
      return;
    }
    const url = checked.url;
    setState({ kind: "busy", url, step: null });
    try {
      const summary = await client.scan(url, (step) => setState({ kind: "busy", url, step }));
      setState({ kind: "done", url, summary });
    } catch (error) {
      setState(
        error instanceof ScanFailed
          ? { kind: "refused", explanation: error.explanation, field: error.refused }
          : { kind: "error", problem: "failed" },
      );
      fieldRef.current?.focus();
    }
  }

  function again() {
    setInput("");
    setState({ kind: "idle" });
    setTimeout(() => fieldRef.current?.focus(), 0);
  }

  const fieldError = (state.kind === "error" && state.problem !== "failed") || (state.kind === "refused" && state.field);
  const errorText =
    state.kind === "error" ? t(problemKey[state.problem]) : state.kind === "refused" ? state.explanation[lang] : null;
  const announcement =
    state.kind === "busy"
      ? state.step
        ? t(`scan.progress.${state.step}`)
        : t("scan.progress.started", { url: state.url })
      : state.kind === "done"
        ? t("scan.done.announce", { url: state.url, issues: String(state.summary.issues) })
        : "";

  return (
    <section aria-labelledby="scan-heading" className="scan">
      <h2 id="scan-heading">{t("scan.heading")}</h2>

      {state.kind === "done" ? (
        <div className="done">
          <h3 tabIndex={-1} ref={doneRef}>
            {t("scan.done.heading")}
          </h3>
          <p>{t("scan.done.body", { url: state.url })}</p>
          {state.summary.issues === 0 ? (
            <p>{t("scan.done.none")}</p>
          ) : (
            <ul>
              <li>{t("scan.done.issues", { issues: String(state.summary.issues) })}</li>
              <li>{t("scan.done.criteria", { criteria: state.summary.criteria.join(", ") })}</li>
            </ul>
          )}
          <p>{t("scan.done.review", { review: String(state.summary.needsReview) })}</p>
          <p>{t("scan.done.report")}</p>
          <button type="button" onClick={again}>
            {t("scan.done.again")}
          </button>
        </div>
      ) : (
        <form onSubmit={submit} noValidate>
          <label htmlFor="scan-url">{t("scan.url.label")}</label>
          <p id={hintId} className="hint">
            {t("scan.url.hint")}
          </p>
          <div className="row">
            <input
              id="scan-url"
              ref={fieldRef}
              type="url"
              inputMode="url"
              autoComplete="url"
              spellCheck={false}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              aria-invalid={fieldError || undefined}
              aria-describedby={errorText ? `${errorId} ${hintId}` : hintId}
              readOnly={state.kind === "busy"}
            />
            <button type="submit" aria-disabled={state.kind === "busy" || undefined}>
              {t("scan.submit")}
            </button>
          </div>
          {errorText && (
            <p id={errorId} className="error" role="alert">
              {errorText}
            </p>
          )}
        </form>
      )}

      <p role="status" className="progress">
        {announcement}
      </p>
      <p className="limit">{t("scan.limit")}</p>
    </section>
  );
}
