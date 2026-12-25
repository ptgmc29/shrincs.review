// Content-addressed export file framing, kept free of data.ts so tests can import it without loading the repo.
import { createHash } from "node:crypto";

export interface ExportFile {
  name: string;
  description: string;
  sha256: string;
  path: string;
  bytes: number;
  records: number;
  body: string;
}

export const EXPORT_SHARD_MAX_RECORDS = 10_000;
export const EXPORT_SHARD_MAX_BYTES = 48 * 1024 * 1024;

export function file(name: string, description: string, data: unknown[]): ExportFile {
  // Keep volatile snapshot metadata in content-manifest.json only so unchanged shards retain stable SHA-256 filenames.
  const payload = {
    name,
    records: data,
  };
  const body = `${JSON.stringify(payload)}\n`;
  const h = createHash("sha256").update(body).digest("hex");
  return { name, description, sha256: h, path: `/data/content/${h}.json`, bytes: Buffer.byteLength(body), records: data.length, body };
}

export function shardedFiles(
  name: string,
  description: string,
  data: unknown[],
  maxRecords = EXPORT_SHARD_MAX_RECORDS,
  maxBytes = EXPORT_SHARD_MAX_BYTES,
): ExportFile[] {
  const chunks: unknown[][] = [];
  const envelopeBytes = Buffer.byteLength(JSON.stringify({ name: `${name}-part-999`, records: [] })) + 1;
  let current: unknown[] = [];
  let currentBytes = envelopeBytes;

  for (const row of data) {
    const rowBytes = Buffer.byteLength(JSON.stringify(row));
    const added = rowBytes + (current.length > 0 ? 1 : 0);
    if (current.length > 0 && (current.length >= maxRecords || currentBytes + added > maxBytes)) {
      chunks.push(current);
      current = [row];
      currentBytes = envelopeBytes + rowBytes;
    } else {
      current.push(row);
      currentBytes += added;
    }
  }
  if (current.length > 0 || chunks.length === 0) chunks.push(current);

  if (chunks.length === 1) return [file(name, description, chunks[0]!)];
  const total = chunks.length;
  return chunks.map((slice, i) => {
    const partName = i === 0 ? name : `${name}-part-${i + 1}`;
    return file(partName, `${description} (part ${i + 1} of ${total}).`, slice);
  });
}
