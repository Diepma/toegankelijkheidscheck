import { useEffect, useState } from "react";
import { useI18n } from "../i18n";

type Health = { state: "checking" } | { state: "ok"; version: string } | { state: "down" };

export function BackendStatus() {
  const { t } = useI18n();
  const [health, setHealth] = useState<Health>({ state: "checking" });

  useEffect(() => {
    let live = true;
    fetch("/api/health")
      .then(async (response) => {
        if (!response.ok) throw new Error(String(response.status));
        const body = (await response.json()) as { status?: string; version?: string };
        if (body.status !== "ok") throw new Error("not ok");
        if (live) setHealth({ state: "ok", version: body.version ?? "?" });
      })
      .catch(() => {
        if (live) setHealth({ state: "down" });
      });
    return () => {
      live = false;
    };
  }, []);

  const text =
    health.state === "ok"
      ? t("backend.ok", { version: health.version })
      : health.state === "down"
        ? t("backend.down")
        : t("backend.checking");
  return (
    <p role="status" className={`backend backend-${health.state}`}>
      {text}
    </p>
  );
}
