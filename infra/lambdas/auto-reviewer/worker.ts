// Worker-thread entry for PDF extraction (extractPdfTextAsync in pdf.ts). Packaged as worker.mjs next to
// index.mjs so each extraction boots only this small bundle instead of the whole Lambda.
import { isMainThread, parentPort, workerData } from "node:worker_threads";
import { extractPdfText, WORKER_FLAG } from "./pdf.ts";

if (!isMainThread && (workerData as { [WORKER_FLAG]?: boolean } | null)?.[WORKER_FLAG]) {
  try {
    const bytes = new Uint8Array((workerData as { input: Uint8Array }).input);
    const extraction = extractPdfText(bytes);
    parentPort?.postMessage({ ok: true, extraction });
  } catch {
    parentPort?.postMessage({ ok: false });
  }
  parentPort?.close();
}
