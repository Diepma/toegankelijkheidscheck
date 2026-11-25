/**
 * How the screen talks to the scan. Today only the simulated client exists (D-11); once E2-F2 delivers the scan API,
 * an API client with the same shape takes its place and the pilot notice goes.
 */
export type ScanStep = "fetching" | "checking";

export type ScanClient = {
  simulated: boolean;
  scan(url: string, onStep: (step: ScanStep) => void): Promise<void>;
};

const wait = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

export function simulatedScanClient(stepMs = 1200): ScanClient {
  return {
    simulated: true,
    async scan(_url, onStep) {
      onStep("fetching");
      await wait(stepMs);
      onStep("checking");
      await wait(stepMs);
    },
  };
}
