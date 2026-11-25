import { checkUrl } from "./url";

describe("checkUrl", () => {
  it.each([
    ["https://www.voorbeeld.nl/contact", "https://www.voorbeeld.nl/contact"],
    ["http://voorbeeld.nl", "http://voorbeeld.nl/"],
    ["  www.voorbeeld.nl  ", "https://www.voorbeeld.nl/"],
  ])("accepts %j", (input, url) => {
    expect(checkUrl(input)).toEqual({ ok: true, url });
  });

  it.each([
    ["", "empty"],
    ["   ", "empty"],
    ["ftp://voorbeeld.nl", "scheme"],
    ["javascript:alert(1)", "scheme"],
    ["file:///etc/passwd", "scheme"],
    ["geen adres", "invalid"],
    ["https://", "invalid"],
    ["intranet", "invalid"],
  ])("refuses %j as %s", (input, problem) => {
    expect(checkUrl(input)).toEqual({ ok: false, problem });
  });
});
