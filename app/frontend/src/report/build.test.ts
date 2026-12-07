import broken from "../test/broken-report.json";
import type { NormCriterion, ScanResult } from "../scan/client";
import { buildReport } from "./build";

const result = broken.result as ScanResult;
const norm = broken.norm as NormCriterion[];

describe("the report of a scan (E2-F3-02)", () => {
  it("groups the problems of the broken test page per success criterion, most severe first", () => {
    const report = buildReport(result, norm);
    // The real result of tests/pages/broken.html: critical 1.1.1 and 4.1.2, then serious 1.4.3, 2.4.4, 3.1.1.
    expect(report.groups.map((group) => [group.number, group.severity])).toEqual([
      ["1.1.1", "critical"],
      ["4.1.2", "critical"],
      ["1.4.3", "serious"],
      ["2.4.4", "serious"],
      ["3.1.1", "serious"],
    ]);
    expect(report.issues).toBe(6);
    expect(report.other).toEqual([]);
  });

  it("puts every finding under each criterion it breaks, the most severe finding first", () => {
    const group = buildReport(result, norm).groups.find((g) => g.number === "4.1.2")!;
    expect(group.findings.map((finding) => finding.rule)).toEqual(["button-name", "label", "link-name"]);
    expect(group.role).toBe("developer");
    expect(group.en301549).toBe("9.4.1.2");
    expect(group.help?.nl.fix).toMatch(/aria-label/);
  });

  it("always carries the criteria a person still has to check", () => {
    expect(buildReport(result, norm).toCheck).toHaveLength(50);
    const clean = buildReport({ violations: [], needs_review: [], criteria: [], to_check: result.to_check }, []);
    expect(clean.groups).toEqual([]);
    expect(clean.toCheck).toHaveLength(50);
  });

  it("shows a criterion without help when the help did not arrive, by the scan's own view of it", () => {
    const group = buildReport(result, []).groups[0];
    expect(group).toMatchObject({ number: "1.1.1", level: "A", wcag: "2.1", help: undefined });
    expect(group.name.nl).toBe("Niet-tekstuele content");
  });

  it("keeps a finding without a known criterion under 'other', never loses it", () => {
    const odd = { rule: "future-rule", criteria: [], impact: null, help: "x", elements: [] };
    const report = buildReport({ ...result, violations: [...result.violations, odd] }, norm);
    expect(report.other).toEqual([odd]);
    expect(report.issues).toBe(7);
  });

  it("orders a finding without a severity last", () => {
    const one = (rule: string, impact: string | null) => ({ rule, criteria: ["1.1.1"], impact, help: "", elements: [] });
    const report = buildReport(
      { ...result, violations: [one("a", null), one("b", "minor"), one("c", "moderate")] },
      norm,
    );
    expect(report.groups[0].findings.map((f) => f.rule)).toEqual(["c", "b", "a"]);
    expect(report.groups[0].severity).toBe("moderate");
  });
});
