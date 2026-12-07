import { useId, useState, type ReactNode } from "react";
import { useI18n } from "../i18n";
import type { MessageKey } from "../i18n/nl";
import { buildReport, severity, type Group, type Severity } from "../report/build";
import type { Finding, ScanReport, ToCheck } from "../scan/client";

/** Severity is said in a word and drawn as dots: never by colour alone (1.4.1). */
const DOTS: Record<Severity, string> = { critical: "●●●●", serious: "●●●○", moderate: "●●○○", minor: "●○○○", unknown: "○○○○" };
const WHY: ToCheck["why"][] = ["axe_unsure", "partly_tested", "not_tested"];

function SeverityTag({ level }: { level: Severity }) {
  const { t } = useI18n();
  return (
    <span className={`severity severity-${level}`}>
      <span aria-hidden="true">{DOTS[level]} </span>
      {t("report.severity", { severity: t(`report.severity.${level}` as MessageKey) })}
    </span>
  );
}

/** A button with aria-expanded that shows or hides what it controls (the details one fold away, D-03). */
function Disclosure({ label, children }: { label: string; children: ReactNode }) {
  const [open, setOpen] = useState(false);
  const id = useId();
  return (
    <>
      <button type="button" className="disclosure" aria-expanded={open} aria-controls={id} onClick={() => setOpen(!open)}>
        {label}
      </button>
      <div id={id} hidden={!open}>
        {open && children}
      </div>
    </>
  );
}

/** One problem axe found. Selector and HTML come from the scanned page: React prints them as text, never as HTML. */
function FindingItem({ finding, withSeverity = true }: { finding: Finding; withSeverity?: boolean }) {
  const { t } = useI18n();
  const count = finding.elements.length;
  return (
    <li className="finding">
      {withSeverity && <SeverityTag level={severity(finding.impact)} />}
      <p>{count === 1 ? t("report.finding.once") : t("report.finding.count", { count: String(count) })}</p>
      <Disclosure label={t("report.details.show", { rule: finding.rule })}>
        <dl className="details">
          <dt>{t("report.details.rule")}</dt>
          <dd>
            <code>{finding.rule}</code>
          </dd>
          <dt>{t("report.details.axe")}</dt>
          <dd lang="en">{finding.help}</dd>
        </dl>
        <ol className="elements">
          {finding.elements.map((element, index) => (
            <li key={index}>
              <dl className="details">
                <dt>{t("report.details.selector")}</dt>
                <dd>
                  <code>{element.target}</code>
                </dd>
                <dt>{t("report.details.html")}</dt>
                <dd>
                  <pre>
                    <code>{element.html}</code>
                  </pre>
                </dd>
              </dl>
            </li>
          ))}
        </ol>
      </Disclosure>
    </li>
  );
}

function CriterionGroup({ group }: { group: Group }) {
  const { t, lang } = useI18n();
  const help = group.help?.[lang];
  return (
    <li className="criterion">
      <h4>
        {group.number} {group.name[lang]}
      </h4>
      <p className="meta">
        <SeverityTag level={group.severity} />
        <span>{t("report.criterion.level", { level: group.level })}</span>
        <span>{t(group.wcag === "2.2" ? "report.criterion.wcag22" : "report.criterion.wcag21")}</span>
        <span>
          {group.en301549
            ? t("report.criterion.clause", { clause: group.en301549 })
            : t("report.criterion.noClause")}
        </span>
      </p>
      {group.role && <p className="role">{t(`report.role.${group.role}`)}</p>}
      {help ? (
        <dl className="help">
          <dt>{t("report.help.means")}</dt>
          <dd>{help.means}</dd>
          <dt>{t("report.help.who")}</dt>
          <dd>{help.who}</dd>
          <dt>{t("report.help.fix")}</dt>
          <dd>{help.fix}</dd>
        </dl>
      ) : (
        <p>{t("report.help.missing")}</p>
      )}
      <ul className="findings">
        {group.findings.map((finding) => (
          // With one problem the criterion's severity is that problem's: said once.
          <FindingItem key={finding.rule} finding={finding} withSeverity={group.findings.length > 1} />
        ))}
      </ul>
    </li>
  );
}

/** The report of one scan: first what counts, the details one fold further (E2-F3-02, D-03). */
export function Report({ report }: { report: ScanReport }) {
  const { t, lang } = useI18n();
  const { issues, groups, other, toCheck } = buildReport(report.result, report.norm);

  return (
    <div className="report">
      {issues === 0 ? (
        <p>{t("scan.done.none")}</p>
      ) : (
        <ul className="summary">
          <li>{t("scan.done.issues", { issues: String(issues) })}</li>
          <li>{t("scan.done.criteria", { criteria: String(groups.length) })}</li>
        </ul>
      )}
      <p>{t("scan.done.review", { review: String(toCheck.length) })}</p>
      <p className="proof">{t("scan.done.proof")}</p>

      {groups.length > 0 && (
        <section aria-labelledby="report-problems">
          <h3 id="report-problems">{t("report.problems.heading")}</h3>
          <p>{t("report.problems.order")}</p>
          <ol className="criteria">
            {groups.map((group) => (
              <CriterionGroup key={group.number} group={group} />
            ))}
          </ol>
        </section>
      )}

      {other.length > 0 && (
        <section aria-labelledby="report-other">
          <h3 id="report-other">{t("report.other.heading")}</h3>
          <p>{t("report.other.body")}</p>
          <ul className="findings">
            {other.map((finding) => (
              <FindingItem key={finding.rule} finding={finding} />
            ))}
          </ul>
        </section>
      )}

      <section aria-labelledby="report-check">
        <h3 id="report-check">{t("report.check.heading")}</h3>
        <p>{t("report.check.body")}</p>
        <Disclosure label={t("report.check.show", { count: String(toCheck.length) })}>
          {WHY.map((why) => {
            const items = toCheck.filter((item) => item.why === why);
            return (
              items.length > 0 && (
                <div key={why}>
                  <h4>{t(`report.check.${why}`)}</h4>
                  <ul className="to-check">
                    {items.map((item) => (
                      <li key={item.number}>
                        {t("report.check.item", { number: item.number, name: item.name[lang], level: item.level })}
                      </li>
                    ))}
                  </ul>
                </div>
              )
            );
          })}
        </Disclosure>
      </section>
    </div>
  );
}
