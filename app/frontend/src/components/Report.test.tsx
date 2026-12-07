import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { I18nProvider } from "../i18n";
import type { Finding, ScanReport } from "../scan/client";
import broken from "../test/broken-report.json";
import { axeViolations } from "../test/axe";
import { Report } from "./Report";

const found = broken as ScanReport;

function show(report: ScanReport = found, lang: "nl" | "en" = "nl") {
  localStorage.setItem("lang", lang);
  return render(
    <I18nProvider>
      <main>
        <h2>Scan</h2>
        <Report report={report} />
      </main>
    </I18nProvider>,
  );
}

const criterionHeadings = () => screen.getAllByRole("heading", { level: 4 }).map((h) => h.textContent);

afterEach(() => localStorage.clear());

describe("the report (E2-F3-02)", () => {
  it("shows the criteria of the broken test page, most severe first, in Dutch", () => {
    show();
    expect(criterionHeadings()).toEqual([
      "1.1.1 Niet-tekstuele content",
      "4.1.2 Naam, rol, waarde",
      "1.4.3 Contrast (minimum)",
      "2.4.4 Linkdoel (in context)",
      "3.1.1 Taal van de pagina",
    ]);
  });

  it("shows the same in English", () => {
    show(found, "en");
    expect(criterionHeadings()).toEqual([
      "1.1.1 Non-text Content",
      "4.1.2 Name, Role, Value",
      "1.4.3 Contrast (Minimum)",
      "2.4.4 Link Purpose (In Context)",
      "3.1.1 Language of Page",
    ]);
  });

  it("starts with what counts, and says a scan proves nothing about compliance", () => {
    show();
    expect(screen.getByText("Problemen gevonden: 6")).toBeInTheDocument();
    expect(screen.getByText("Succescriteria met een probleem: 5")).toBeInTheDocument();
    expect(screen.getByText("Succescriteria die een persoon nog moet checken: 50")).toBeInTheDocument();
    expect(screen.getByText(/Een automatische scan bewijst nooit dat een pagina toegankelijk is/)).toBeInTheDocument();
    expect(document.body.textContent).not.toMatch(/voldoet|compliant|100\s*%|score/i);
  });

  it("gives each criterion its severity in a word, its help, whose work it is, its EN 301 549 clause and its WCAG mark", () => {
    show();
    const item = screen.getByRole("heading", { name: "4.1.2 Naam, rol, waarde" }).closest("li")!;
    const inside = within(item as HTMLElement);
    expect(inside.getAllByText("Ernst: kritiek")[0]).toBeInTheDocument();
    expect(inside.getByText("Voor de ontwikkelaar")).toBeInTheDocument();
    expect(inside.getByText("EN 301 549: artikel 9.4.1.2")).toBeInTheDocument();
    expect(inside.getByText("WCAG 2.1 en 2.2")).toBeInTheDocument();
    expect(inside.getByText("Hoe je het oplost").nextElementSibling).toHaveTextContent(/aria-label/);
    const severity = item.querySelector(".severity")!;
    // The icon is decoration for the eye; the word carries the meaning.
    expect(severity.querySelector("[aria-hidden='true']")).toHaveTextContent("●●●●");
  });

  it("marks a criterion new in 2.2, without an EN 301 549 clause", () => {
    const report: ScanReport = {
      result: {
        ...found.result,
        violations: [{ rule: "target-size", criteria: ["2.5.8"], impact: "serious", help: "", elements: [] }],
        criteria: [
          { number: "2.5.8", level: "AA", name: { nl: "Grootte van het aanwijsgebied (minimum)", en: "Target Size (Minimum)" }, en301549: null, wcag: "2.2" },
        ],
      },
      norm: [],
    };
    show(report);
    expect(screen.getByText("Nieuw in WCAG 2.2")).toBeInTheDocument();
    expect(screen.getByText("EN 301 549: nog geen artikel (nieuw in WCAG 2.2)")).toBeInTheDocument();
    expect(screen.getByText("De uitleg bij dit succescriterium kon niet worden opgehaald.")).toBeInTheDocument();
  });

  it("keeps the technical detail one fold away, behind a button with aria-expanded", async () => {
    const user = userEvent.setup();
    show();
    const button = screen.getAllByRole("button", { name: "Technische details: link-name" })[0];
    expect(button).toHaveAttribute("aria-expanded", "false");
    expect(screen.queryByText('<a href="/good.html"></a>')).toBeNull();
    await user.click(button);
    expect(button).toHaveAttribute("aria-expanded", "true");
    const region = document.getElementById(button.getAttribute("aria-controls")!)!;
    expect(region).toBeVisible();
    expect(within(region).getByText("link-name")).toBeInTheDocument();
    expect(within(region).getByText("Links must have discernible text")).toHaveAttribute("lang", "en");
    expect(within(region).getByText("a")).toBeInTheDocument();
    expect(within(region).getByText('<a href="/good.html"></a>')).toBeInTheDocument();
    await user.click(button);
    expect(button).toHaveAttribute("aria-expanded", "false");
    expect(region).not.toBeVisible();
  });

  it("says how many times a problem was found", () => {
    const many: Finding = {
      rule: "image-alt",
      criteria: ["1.1.1"],
      impact: "critical",
      help: "",
      elements: [{ target: "img", html: "<img>" }, { target: "img:nth-child(2)", html: "<img>" }],
    };
    show({ ...found, result: { ...found.result, violations: [many] } });
    expect(screen.getByText("Gevonden: 2 keer")).toBeInTheDocument();
  });

  it("says 'once' in English, never '1 times'", () => {
    show(found, "en");
    expect(screen.getAllByText("Found: once").length).toBeGreaterThan(0);
    expect(screen.queryByText(/1 times/)).toBeNull();
  });

  it("names the severity once for a criterion with one problem, and per problem when there are more", () => {
    show();
    const item = (name: string) => screen.getByRole("heading", { name }).closest("li") as HTMLElement;
    expect(within(item("1.1.1 Niet-tekstuele content")).getAllByText("Ernst: kritiek")).toHaveLength(1);
    // 4.1.2: the criterion's own severity, then each of its three problems (button-name, label, link-name).
    const severities = within(item("4.1.2 Naam, rol, waarde")).getAllByText(/Ernst: /).map((el) => el.textContent!.replace(/^[●○ ]+/, ""));
    expect(severities).toEqual(["Ernst: kritiek", "Ernst: kritiek", "Ernst: kritiek", "Ernst: ernstig"]);
  });

  it("always has the block 'still to be checked by a person', also when the scan found nothing", async () => {
    const user = userEvent.setup();
    show({ result: { ...found.result, violations: [], criteria: [] }, norm: [] });
    expect(screen.getByText(/De automatische scan vond geen problemen/)).toBeInTheDocument();
    expect(screen.queryByRole("heading", { name: "Problemen per succescriterium" })).toBeNull();
    expect(screen.getByRole("heading", { level: 3, name: "Nog door een persoon te checken" })).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Toon de 50 succescriteria" }));
    expect(screen.getByRole("heading", { name: "De scan test hier maar een deel van" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "Een machine kan dit niet testen" })).toBeInTheDocument();
    expect(screen.queryByRole("heading", { name: "De scan twijfelde" })).toBeNull();
    expect(screen.getByText("1.2.1 Louter-geluid en louter-videobeeld (vooraf opgenomen) (niveau A)")).toBeInTheDocument();
  });

  it("lists what the scan was unsure of under its own heading", async () => {
    const user = userEvent.setup();
    const unsure = found.result.to_check.map((item) => (item.number === "1.3.1" ? { ...item, why: "axe_unsure" as const } : item));
    show({ ...found, result: { ...found.result, to_check: unsure } });
    await user.click(screen.getByRole("button", { name: "Toon de 50 succescriteria" }));
    const heading = screen.getByRole("heading", { name: "De scan twijfelde" });
    expect(heading.nextElementSibling).toHaveTextContent("1.3.1 Info en relaties (niveau A)");
  });

  it("keeps a problem outside WCAG A and AA under 'other issues'", async () => {
    const odd: Finding = { rule: "future-rule", criteria: [], impact: null, help: "Something new", elements: [] };
    show({ ...found, result: { ...found.result, violations: [odd] } });
    expect(screen.getByRole("heading", { name: "Overige problemen" })).toBeInTheDocument();
    expect(screen.getByText("Ernst: onbekend")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Technische details: future-rule" })).toBeInTheDocument();
  });
});

describe("the report shows the scanned page's HTML as text, never as HTML (security)", () => {
  it("prints a fragment with a script and an event handler as text", async () => {
    const user = userEvent.setup();
    const evil = '<img src=x onerror="window.__pwned=1"><script>window.__pwned=2</script>';
    const hostile: Finding = {
      rule: "image-alt",
      criteria: ["1.1.1"],
      impact: "critical",
      help: '<b onmouseover="window.__pwned=3">help</b>',
      elements: [{ target: '<svg onload="window.__pwned=4">', html: evil }],
    };
    const { container } = show({ ...found, result: { ...found.result, violations: [hostile] } });
    await user.click(screen.getByRole("button", { name: "Technische details: image-alt" }));
    expect(screen.getByText(evil)).toBeInTheDocument();
    expect(screen.getByText('<svg onload="window.__pwned=4">')).toBeInTheDocument();
    expect(screen.getByText('<b onmouseover="window.__pwned=3">help</b>')).toBeInTheDocument();
    for (const tag of ["script", "img", "svg", "b"]) expect(container.querySelector(tag), tag).toBeNull();
    expect(container.querySelector("[onerror], [onload], [onmouseover]")).toBeNull();
    expect((window as unknown as { __pwned?: number }).__pwned).toBeUndefined();
  });
});

describe("the report checks itself against WCAG 2.2 A and AA (axe)", () => {
  for (const lang of ["nl", "en"] as const) {
    it(`has no violations, folded and unfolded, in ${lang}`, async () => {
      const user = userEvent.setup();
      const { container } = show(found, lang);
      expect(await axeViolations(container), "folded").toEqual([]);
      for (const button of screen.getAllByRole("button")) await user.click(button);
      expect(await axeViolations(container), "unfolded").toEqual([]);
    });
  }
});
