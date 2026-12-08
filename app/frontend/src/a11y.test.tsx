import { render, screen } from "@testing-library/react";
import { App } from "./App";
import { I18nProvider } from "./i18n";
import css from "./styles.css?raw";
import type { ScanClient } from "./scan/client";
import { axeViolations } from "./test/axe";

/** WCAG relative luminance and contrast ratio of two #rrggbb colours. */
function luminance(hex: string): number {
  const [r, g, b] = [1, 3, 5].map((i) => {
    const c = parseInt(hex.slice(i, i + 2), 16) / 255;
    return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}
function contrast(a: string, b: string): number {
  const [hi, lo] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return (hi + 0.05) / (lo + 0.05);
}

/** The colour tokens of one theme: the first :root block is light, the one inside prefers-color-scheme: dark is dark. */
function tokens(theme: "light" | "dark"): Record<string, string> {
  const dark = css.indexOf("prefers-color-scheme: dark");
  const from = theme === "light" ? css.indexOf(":root") : css.indexOf(":root", dark);
  const block = css.slice(from, css.indexOf("}", from));
  return Object.fromEntries([...block.matchAll(/--([\w-]+):\s*(#[0-9a-fA-F]{6})/g)].map((m) => [m[1], m[2]]));
}

// Text needs 4.5:1 (1.4.3); focus rings, field borders and button edges 3:1 (1.4.11).
const TEXT: [string, string][] = [
  ["fg", "bg"], ["muted", "bg"], ["error", "bg"], ["ok", "bg"], ["accent-fg", "accent"],
  ["fg", "panel"], ["muted", "panel"], ["error", "panel"]
];
const NON_TEXT: [string, string][] = [["focus", "bg"], ["focus", "panel"], ["border", "bg"], ["border", "panel"], ["accent", "panel"]];

describe("the colour tokens reach WCAG AA contrast", () => {
  for (const theme of ["light", "dark"] as const) {
    const t = tokens(theme);
    it(`has every token, in the ${theme} theme`, () => {
      for (const name of ["bg", "fg", "muted", "accent", "accent-fg", "border", "error", "ok", "panel", "focus"]) {
        expect(t[name], name).toMatch(/^#[0-9a-fA-F]{6}$/);
      }
    });
    for (const [fg, bg] of TEXT) {
      it(`${fg} on ${bg} is at least 4.5:1, in the ${theme} theme`, () => {
        expect(contrast(t[fg], t[bg])).toBeGreaterThanOrEqual(4.5);
      });
    }
    for (const [fg, bg] of NON_TEXT) {
      it(`${fg} against ${bg} is at least 3:1, in the ${theme} theme`, () => {
        expect(contrast(t[fg], t[bg])).toBeGreaterThanOrEqual(3);
      });
    }
  }

  it("would catch a colour pair that is too faint", () => {
    expect(contrast("#777777", "#ffffff")).toBeLessThan(4.5);
    expect(contrast("#000000", "#ffffff")).toBeCloseTo(21, 5);
  });
});

const idle: ScanClient = { scan: () => new Promise(() => {}) };

describe("the page structure", () => {
  beforeEach(() => vi.stubGlobal("fetch", vi.fn(() => Promise.reject(new TypeError("offline")))));
  afterEach(() => vi.unstubAllGlobals());

  for (const lang of ["nl", "en"] as const) {
    it(`has a skip link first, one h1 and the landmarks, in ${lang}`, async () => {
      localStorage.setItem("lang", lang);
      const { container } = render(
        <I18nProvider>
          <App scanClient={idle} />
        </I18nProvider>,
      );
      const first = container.querySelector("a, button, input, [tabindex]");
      expect(first).toHaveClass("skip");
      expect(first).toHaveAttribute("href", "#main");
      expect(first).toHaveTextContent(lang === "nl" ? "Naar de inhoud" : "Skip to content");
      expect(screen.getAllByRole("heading", { level: 1 })).toHaveLength(1);
      expect(screen.getByRole("banner")).toBeInTheDocument();
      expect(screen.getByRole("main")).toHaveAttribute("id", "main");
      expect(screen.getByRole("contentinfo")).toBeInTheDocument();
    });
  }

  it("lets the long one-word title break, so a 320 px screen does not scroll sideways (1.4.10, F-19)", () => {
    expect(css).toMatch(/h1\s*\{[^}]*overflow-wrap:\s*anywhere/);
  });

  // A scanned URL, a rule id or a selector is one long word: without this it pushes the page sideways (E3-F1-01).
  for (const selector of [".done p", ".progress", "button.disclosure", "code", "pre"]) {
    it(`lets a long URL, rule or selector break in ${selector} at 320 px (1.4.10, E3-F1-01)`, () => {
      const rules = [...css.replace(/\/\*[\s\S]*?\*\//g, "").matchAll(/([^{}]+)\{([^}]*)\}/g)].filter(([, sel]) =>
        sel.split(",").some((s) => s.trim() === selector),
      );
      expect(rules.some(([, , body]) => /overflow-wrap:\s*anywhere/.test(body))).toBe(true);
    });
  }

  it("draws a visible focus ring on everything that takes focus", () => {
    expect(css).toMatch(/:focus-visible\s*\{\s*outline:\s*3px solid var\(--focus\)/);
  });
});

describe("the axe check itself", () => {
  it("fails on a deliberately broken button without a name", async () => {
    const { container } = render(
      <main>
        <button type="button" />
      </main>,
    );
    expect((await axeViolations(container)).some((v) => v.startsWith("button-name"))).toBe(true);
  });
});
