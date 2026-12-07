import { act, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { App } from "./App";
import { I18nProvider } from "./i18n";
import { ScanFailed, type ScanClient, type ScanReport, type ScanStep } from "./scan/client";
import broken from "./test/broken-report.json";
import { axeViolations } from "./test/axe";

/** A scan the test finishes by hand, so every state can be looked at. Its result is the real one of broken.html. */
const found = broken as ScanReport;

function manualClient() {
  let finish!: (report: ScanReport) => void;
  let fail!: (error: Error) => void;
  let step!: (s: ScanStep) => void;
  const client: ScanClient = {
    scan: (_url, onStep) =>
      new Promise<ScanReport>((resolve, reject) => {
        step = onStep;
        finish = resolve;
        fail = reject;
      }),
  };
  return {
    client,
    finish: (report: ScanReport = found) => act(() => finish(report)),
    fail: (error: Error = new Error("boom")) => act(() => fail(error)),
    step: (s: ScanStep) => act(() => step(s)),
  };
}

const explanation = { nl: "Dit adres hoort bij een intern netwerk.", en: "This address belongs to an internal network." };

function health(response: Promise<Response> | "down") {
  vi.stubGlobal(
    "fetch",
    vi.fn(() => (response === "down" ? Promise.reject(new TypeError("Failed to fetch")) : response)),
  );
}
const ok = () => Promise.resolve(new Response(JSON.stringify({ status: "ok", version: "0.1.0" })));

function renderApp(client: ScanClient = manualClient().client) {
  return render(
    <I18nProvider>
      <App scanClient={client} />
    </I18nProvider>,
  );
}

afterEach(() => vi.unstubAllGlobals());

describe("the start page", () => {
  it("shows the product, what it does and that the backend runs", async () => {
    health(ok());
    renderApp();
    expect(screen.getByRole("heading", { level: 1, name: "Toegankelijkheidscheck" })).toBeInTheDocument();
    expect(screen.getByText(/WCAG 2.2 niveau A en AA/)).toBeInTheDocument();
    expect(await screen.findByText("De server draait (versie 0.1.0).")).toHaveAttribute("role", "status");
  });

  it("says plainly when the backend cannot be reached", async () => {
    health("down");
    renderApp();
    expect(await screen.findByText(/De server is niet bereikbaar/)).toHaveAttribute("role", "status");
  });

  it("treats an error answer from the backend as down", async () => {
    health(Promise.resolve(new Response("", { status: 502 })));
    renderApp();
    expect(await screen.findByText(/De server is niet bereikbaar/)).toBeInTheDocument();
  });

  it("scans for real: the preview notice of D-11 is gone", () => {
    health(ok());
    renderApp();
    expect(screen.queryByText(/Proefversie/)).toBeNull();
  });
});

describe("the URL form", () => {
  beforeEach(() => health(ok()));

  it("has a labelled field with an example", () => {
    renderApp();
    const field = screen.getByRole("textbox", { name: "Adres van de pagina (URL)" });
    expect(field).toHaveAccessibleDescription("Bijvoorbeeld https://www.voorbeeld.nl/contact");
  });

  it("puts an error by the field, announced, and focuses the field", async () => {
    const user = userEvent.setup();
    renderApp();
    await user.click(screen.getByRole("button", { name: "Scan starten" }));
    const field = screen.getByRole("textbox", { name: "Adres van de pagina (URL)" });
    expect(screen.getByRole("alert")).toHaveTextContent("Vul het adres van een pagina in.");
    expect(field).toHaveAttribute("aria-invalid", "true");
    expect(field).toHaveAccessibleDescription(/Vul het adres van een pagina in\./);
    expect(field).toHaveFocus();
  });

  it("refuses other schemes than http(s)", async () => {
    const user = userEvent.setup();
    renderApp();
    await user.type(screen.getByRole("textbox"), "ftp://voorbeeld.nl{Enter}");
    expect(screen.getByRole("alert")).toHaveTextContent(/Alleen adressen die beginnen met http/);
  });

  it("runs a scan with the keyboard only and announces start, progress and end", async () => {
    const user = userEvent.setup();
    const scan = manualClient();
    renderApp(scan.client);

    await user.tab(); // skip link
    await user.tab(); // Nederlands
    await user.tab(); // English
    await user.tab(); // the field
    expect(screen.getByRole("textbox")).toHaveFocus();
    await user.keyboard("www.voorbeeld.nl{Enter}");

    const status = () => screen.getAllByRole("status").find((el) => el.classList.contains("progress"))!;
    expect(status()).toHaveTextContent("Scan gestart voor https://www.voorbeeld.nl/.");
    expect(screen.getByRole("button", { name: "Scan starten" })).toHaveAttribute("aria-disabled", "true");

    await scan.step("queued");
    expect(status()).toHaveTextContent("De scan staat in de wachtrij…");
    await scan.step("running");
    expect(status()).toHaveTextContent("De pagina wordt opgehaald en getoetst aan WCAG 2.2…");

    await scan.finish();
    expect(status()).toHaveTextContent("Scan klaar voor https://www.voorbeeld.nl/. Problemen gevonden: 6.");
    expect(screen.getByRole("heading", { name: "Scan klaar" })).toHaveFocus();
    expect(screen.getByText("Problemen gevonden: 6")).toBeInTheDocument();
    expect(screen.getByText("Succescriteria met een probleem: 5")).toBeInTheDocument();
    expect(screen.getByText("Succescriteria die een persoon nog moet checken: 50")).toBeInTheDocument();

    // The report is read with the keyboard: the first fold is the first thing after the heading.
    await user.tab();
    expect(screen.getByRole("button", { name: "Technische details: image-alt" })).toHaveFocus();
    await user.keyboard("{Enter}");
    expect(screen.getByRole("button", { name: "Technische details: image-alt" })).toHaveAttribute("aria-expanded", "true");

    screen.getByRole("button", { name: "Nog een pagina controleren" }).focus();
    await user.keyboard("{Enter}");
    expect(screen.getByRole("textbox")).toHaveValue("");
    await vi.waitFor(() => expect(screen.getByRole("textbox")).toHaveFocus());
  });

  it("does not start a second scan while one runs", async () => {
    const user = userEvent.setup();
    const spy = vi.fn(() => new Promise<ScanReport>(() => {}));
    renderApp({ scan: spy });
    await user.type(screen.getByRole("textbox"), "https://voorbeeld.nl{Enter}");
    await user.click(screen.getByRole("button", { name: "Scan starten" }));
    expect(spy).toHaveBeenCalledTimes(1);
  });

  it("announces a failed scan and gives the field back", async () => {
    const user = userEvent.setup();
    const scan = manualClient();
    renderApp(scan.client);
    await user.type(screen.getByRole("textbox"), "https://voorbeeld.nl{Enter}");
    await scan.fail();
    expect(screen.getByRole("alert")).toHaveTextContent("De scan is mislukt. Probeer het opnieuw.");
    expect(screen.getByRole("textbox")).toHaveFocus();
  });

  it("puts a refused address by the field, in the server's words, in the chosen language", async () => {
    const user = userEvent.setup();
    const scan = manualClient();
    renderApp(scan.client);
    await user.type(screen.getByRole("textbox"), "http://intern.voorbeeld.nl{Enter}");
    await scan.fail(new ScanFailed("not_public", explanation, true));
    const field = screen.getByRole("textbox");
    expect(screen.getByRole("alert")).toHaveTextContent(explanation.nl);
    expect(field).toHaveAttribute("aria-invalid", "true");
    expect(field).toHaveAccessibleDescription(new RegExp(explanation.nl));
    expect(field).toHaveFocus();
    await user.click(screen.getByRole("button", { name: "English" }));
    expect(screen.getByRole("alert")).toHaveTextContent(explanation.en);
  });

  it("explains a scan that failed or was too many, without blaming the field", async () => {
    const user = userEvent.setup();
    const scan = manualClient();
    renderApp(scan.client);
    await user.type(screen.getByRole("textbox"), "https://voorbeeld.nl{Enter}");
    await scan.fail(new ScanFailed("too_many", { nl: "Wacht even.", en: "Wait a moment." }, false));
    expect(screen.getByRole("alert")).toHaveTextContent("Wacht even.");
    expect(screen.getByRole("textbox")).not.toHaveAttribute("aria-invalid");
  });

  it("does not call a page without automatic findings accessible", async () => {
    const user = userEvent.setup();
    const scan = manualClient();
    renderApp(scan.client);
    await user.type(screen.getByRole("textbox"), "https://voorbeeld.nl{Enter}");
    await scan.finish({ result: { ...found.result, violations: [], criteria: [] }, norm: [] });
    expect(screen.getByText(/De automatische scan vond geen problemen\. Dat zegt niet dat de pagina toegankelijk is/)).toBeInTheDocument();
    expect(document.body.textContent).not.toMatch(/voldoet|compliant|100%/i);
  });

  it("shows the URL as text, never as HTML", async () => {
    const user = userEvent.setup();
    const scan = manualClient();
    const { container } = renderApp(scan.client);
    await user.type(screen.getByRole("textbox"), "https://voorbeeld.nl/<b>vet</b>{Enter}");
    await scan.finish();
    expect(screen.getByRole("heading", { name: "Scan klaar" })).toBeInTheDocument();
    expect(container.querySelector("b")).toBeNull();
  });
});

describe("the page checks itself against WCAG 2.2 A and AA (axe)", () => {
  beforeEach(() => health(ok()));

  for (const lang of ["nl", "en"] as const) {
    it(`has no violations in every state, in ${lang}`, async () => {
      localStorage.setItem("lang", lang);
      const user = userEvent.setup();
      const scan = manualClient();
      const { container } = renderApp(scan.client);
      await screen.findByText(lang === "nl" ? /De server draait/ : /The server is running/);
      expect(await axeViolations(container), "empty").toEqual([]);

      await user.click(screen.getByRole("button", { name: lang === "nl" ? "Scan starten" : "Start scan" }));
      expect(await axeViolations(container), "error").toEqual([]);

      await user.type(screen.getByRole("textbox"), "https://voorbeeld.nl{Enter}");
      await scan.step("running");
      expect(await axeViolations(container), "busy").toEqual([]);

      await scan.fail(new ScanFailed("not_public", explanation, true));
      expect(await axeViolations(container), "refused").toEqual([]);

      await user.type(screen.getByRole("textbox"), "{Enter}");
      await scan.finish();
      expect(await axeViolations(container), "done").toEqual([]);
    });
  }
});
