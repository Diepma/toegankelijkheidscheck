import { BackendStatus } from "./components/BackendStatus";
import { LanguageSwitch } from "./components/LanguageSwitch";
import { ScanForm } from "./components/ScanForm";
import { useI18n } from "./i18n";
import { simulatedScanClient, type ScanClient } from "./scan/client";

const defaultClient = simulatedScanClient();

export function App({ scanClient = defaultClient }: { scanClient?: ScanClient }) {
  const { t } = useI18n();
  return (
    <>
      <a className="skip" href="#main">
        {t("app.skip")}
      </a>
      <header className="top">
        <p className="brand">{t("app.name")}</p>
        <LanguageSwitch />
      </header>
      <main id="main" tabIndex={-1}>
        <h1>{t("app.name")}</h1>
        <p className="tagline">{t("app.tagline")}</p>
        <ScanForm client={scanClient} />
      </main>
      <footer>
        <BackendStatus />
      </footer>
    </>
  );
}
