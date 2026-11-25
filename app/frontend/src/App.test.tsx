import { act, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { App } from "./App";
import { I18nProvider } from "./i18n";
import type { ScanClient, ScanStep } from "./scan/client";
import { axeViolations } from "./test/axe";

/** A scan the test finishes by hand, so every state can be looked at. */
function manualClient() {
  let finish!: () => void;
  let fail!: () => void;
  let step!: (s: ScanStep) => void;
  const client: ScanClient = {
    simulated: true,
    scan: (_url, onStep) =>
      new Promise<void>((resolve, reject) => {
        step = onStep;
        finish = resolve;
        fail = () => reject(new Error("boom"));
      }),
  };
  return { client, finish: () => act(() => finish()), fail: () => act(() => fail()), step: (s: ScanStep) => act(() => step(s)) };
}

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

  it("says it is a preview: nothing is really scanned (D-11)", () => {
    health(ok());
    renderApp();
    expect(screen.getByText(/Proefversie: er wordt nog niet echt gescand/)).toBeInTheDocument();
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

    await scan.step("fetching");
    expect(status()).toHaveTextContent("De pagina wordt opgehaald…");
    await scan.step("checking");
    expect(status()).toHaveTextContent("De pagina wordt getoetst aan WCAG 2.2…");

    await scan.finish();
    expect(status()).toHaveTextContent("Proefscan klaar voor https://www.voorbeeld.nl/.");
    expect(screen.getByRole("heading", { name: "Proefscan klaar" })).toHaveFocus();

    await user.keyboard("{Tab}{Enter}");
    expect(screen.getByRole("textbox")).toHaveValue("");
    await vi.waitFor(() => expect(screen.getByRole("textbox")).toHaveFocus());
  });

  it("does not start a second scan while one runs", async () => {
    const user = userEvent.setup();
    const spy = vi.fn(() => new Promise<void>(() => {}));
    renderApp({ simulated: true, scan: spy });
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

  it("shows the URL as text, never as HTML", async () => {
    const user = userEvent.setup();
    const scan = manualClient();
    const { container } = renderApp(scan.client);
    await user.type(screen.getByRole("textbox"), "https://voorbeeld.nl/<b>vet</b>{Enter}");
    await scan.finish();
    expect(screen.getByRole("heading", { name: "Proefscan klaar" })).toBeInTheDocument();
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
      await scan.step("checking");
      expect(await axeViolations(container), "busy").toEqual([]);

      await scan.finish();
      expect(await axeViolations(container), "done").toEqual([]);
    });
  }
});
