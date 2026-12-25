// Lambda entrypoint for `edge-not-found` (Lambda@Edge, origin-response, Node 22, x86_64; ADR 5072).
// Lambda@Edge has no environment variables: the bucket, key prefix and region come from the request's S3 origin.
// The 404 page is read with the function's role (s3:GetObject on <site bucket>/site/404.html only) and cached
// per execution environment for five minutes.
import { GetObjectCommand, S3Client } from "@aws-sdk/client-s3";
import { AWS_REGION_RE, handleOriginResponse, type CfResponse, type OriginResponseEvent, type PageLocation } from "./handler.ts";

/** Lambda@Edge cannot have environment variables. */
export const REQUIRED_ENV = [] as const;

const TTL_MS = 5 * 60 * 1000;
export const MAX_S3_CLIENTS = 8;
const MAX_CACHE_ENTRIES = 16;
const cache = new Map<string, { at: number; body: string }>();
const clients = new Map<string, S3Client>();

export function makePageReader(
  createClient: (region: string) => Pick<S3Client, "send"> = (region) => new S3Client({ region }),
  opts: {
    cache?: Map<string, { at: number; body: string }>;
    clients?: Map<string, Pick<S3Client, "send">>;
    now?: () => number;
  } = {},
) {
  const pageCache = opts.cache ?? cache;
  const clientMap = opts.clients ?? clients;
  const now = opts.now ?? Date.now;
  return async (loc: PageLocation): Promise<string> => {
    if (!AWS_REGION_RE.test(loc.region)) {
      throw new Error(`invalid S3 region: ${loc.region}`);
    }
    const id = `${loc.bucket}/${loc.key}`;
    const hit = pageCache.get(id);
    if (hit && now() - hit.at < TTL_MS) return hit.body;
    let client = clientMap.get(loc.region);
    if (!client) {
      if (clientMap.size >= MAX_S3_CLIENTS) {
        const oldest = clientMap.keys().next().value;
        if (oldest !== undefined) clientMap.delete(oldest);
      }
      client = createClient(loc.region);
      clientMap.set(loc.region, client);
    }
    const r = await client.send(new GetObjectCommand({ Bucket: loc.bucket, Key: loc.key }));
    const body = (await r.Body?.transformToString("utf-8")) ?? "";
    if (!body) throw new Error("empty 404 page");
    if (pageCache.size >= MAX_CACHE_ENTRIES && !pageCache.has(id)) {
      const oldest = pageCache.keys().next().value;
      if (oldest !== undefined) pageCache.delete(oldest);
    }
    pageCache.set(id, { at: now(), body });
    return body;
  };
}

const readPage = makePageReader();

export async function handler(event: OriginResponseEvent): Promise<CfResponse> {
  return handleOriginResponse(event, readPage, (msg, f) => console.log(JSON.stringify({ level: "warn", msg, ...f })));
}
