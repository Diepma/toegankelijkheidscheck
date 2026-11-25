import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { en } from "./en";
import { nl } from "./nl";
import { format, I18nProvider } from ".";
import { LanguageSwitch } from "../components/LanguageSwitch";

describe("the message files", () => {
  it("have exactly the same keys in Dutch and English", () => {
    expect(Object.keys(en).sort()).toEqual(Object.keys(nl).sort());
  });

  it("have no empty text and the same {placeholders} in both languages", () => {
    for (const key of Object.keys(nl) as (keyof typeof nl)[]) {
      expect(nl[key].trim(), key).not.toBe("");
      expect(en[key].trim(), key).not.toBe("");
      const vars = (s: string) => (s.match(/\{\w+\}/g) ?? []).sort();
      expect(vars(en[key]), key).toEqual(vars(nl[key]));
    }
  });

  it("never claim a page complies (CLAUDE.md, Words)", () => {
    const all = [...Object.values(nl), ...Object.values(en)].join(" ").toLowerCase();
    for (const word of ["voldoet", "compliant", "100% toegankelijk", "100% accessible"]) expect(all).not.toContain(word);
  });
});

describe("format", () => {
  it("fills placeholders and leaves unknown ones", () => {
    expect(format("a {x} {y}", { x: "1" })).toBe("a 1 {y}");
  });
});

describe("the language switch", () => {
  const renderSwitch = () =>
    render(
      <I18nProvider>
        <LanguageSwitch />
      </I18nProvider>,
    );

  it("starts in Dutch and sets html lang", () => {
    renderSwitch();
    expect(document.documentElement.lang).toBe("nl");
    expect(screen.getByRole("group", { name: "Taal" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Nederlands" })).toHaveAttribute("aria-pressed", "true");
  });

  it("switches to English with the keyboard, sets html lang and remembers it", async () => {
    const user = userEvent.setup();
    renderSwitch();
    await user.tab();
    await user.tab();
    expect(screen.getByRole("button", { name: "English" })).toHaveFocus();
    await user.keyboard("{Enter}");
    expect(document.documentElement.lang).toBe("en");
    expect(screen.getByRole("group", { name: "Language" })).toBeInTheDocument();
    expect(localStorage.getItem("lang")).toBe("en");
  });

  it("comes back in the remembered language", () => {
    localStorage.setItem("lang", "en");
    renderSwitch();
    expect(document.documentElement.lang).toBe("en");
  });
});
