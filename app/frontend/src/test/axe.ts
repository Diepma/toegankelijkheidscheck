import axe from "axe-core";

/** The WCAG 2.2 A and AA rules axe knows; the product checks itself against the norm it checks others against (D-04). */
export async function axeViolations(container: Element): Promise<string[]> {
  const result = await axe.run(container, {
    runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"] },
    // jsdom does not lay out or paint: colour contrast is checked on the colour tokens instead (a11y.test.tsx).
    rules: { "color-contrast": { enabled: false } },
  });
  return result.violations.map((v) => `${v.id}: ${v.nodes.map((n) => n.target.join(" ")).join(", ")}`);
}
