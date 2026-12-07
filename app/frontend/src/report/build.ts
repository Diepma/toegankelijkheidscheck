/**
 * The report of a scan (E2-F3-02), as data: the problems grouped per success criterion, the most severe first, with
 * the help for each; the criteria a person still has to check; and whatever axe found outside the table, never lost.
 */
import type { CriterionView, Finding, HelpText, Localized, NormCriterion, Role, ScanResult, ToCheck } from "../scan/client";

export type Severity = "critical" | "serious" | "moderate" | "minor" | "unknown";
const RANK: Record<Severity, number> = { critical: 4, serious: 3, moderate: 2, minor: 1, unknown: 0 };

export function severity(impact: string | null): Severity {
  return impact && impact in RANK ? (impact as Severity) : "unknown";
}

export type Group = {
  number: string;
  level: string;
  name: Localized;
  wcag: string;
  en301549: string | null;
  role?: Role;
  help?: { nl: HelpText; en: HelpText };
  severity: Severity;
  findings: Finding[];
};

export type Report = { issues: number; groups: Group[]; other: Finding[]; toCheck: ToCheck[] };

/** WCAG order: 1.4.10 after 1.4.9. */
export const byNumber = (a: string, b: string) => a.localeCompare(b, "en", { numeric: true });

export function buildReport(result: ScanResult, norm: NormCriterion[]): Report {
  const views = new Map<string, CriterionView>(result.criteria.map((view) => [view.number, view]));
  for (const criterion of norm) views.set(criterion.number, criterion);
  const help = new Map(norm.map((criterion) => [criterion.number, criterion]));

  const findings = [...result.violations].sort(
    (a, b) => RANK[severity(b.impact)] - RANK[severity(a.impact)] || a.rule.localeCompare(b.rule),
  );
  const grouped = new Map<string, Finding[]>();
  const other: Finding[] = [];
  for (const finding of findings) {
    const known = finding.criteria.filter((number) => views.has(number));
    if (known.length === 0) other.push(finding);
    for (const number of known) grouped.set(number, [...(grouped.get(number) ?? []), finding]);
  }

  const groups = [...grouped].map(([number, list]): Group => {
    const view = views.get(number)!;
    const norm = help.get(number);
    return {
      number,
      level: view.level,
      name: view.name,
      wcag: view.wcag,
      en301549: view.en301549,
      role: norm?.role,
      help: norm?.help,
      severity: severity(list[0].impact),
      findings: list,
    };
  });
  groups.sort((a, b) => RANK[b.severity] - RANK[a.severity] || byNumber(a.number, b.number));
  return { issues: result.violations.length, groups, other, toCheck: result.to_check };
}
