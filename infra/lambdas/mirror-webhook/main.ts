// Lambda entrypoint for `mirror-webhook` (Function URL for `shrincs-mirror-bot` on `shrincsnet/review-*` mirrors).
import { DynamoTable } from "../lib/aws/dynamodb.ts";
import { CachedSecretStore } from "../lib/aws/secrets.ts";
import { SqsQueue } from "../lib/aws/sqs.ts";
import { makeLogger, readEnv, type Logger } from "../lib/env.ts";
import type { Condition, Item, Queue, SecretStore } from "../lib/ports.ts";
import type { FunctionUrlEvent } from "../webhook-ingest/handler.ts";
import { handleMirrorWebhook, MAX_MIRROR_WEBHOOK_BYTES } from "./core.ts";

export const REQUIRED_ENV = [
  "WEBHOOK_SECRET_ARN",
  "FEEDBACK_QUEUE_URL",
  "ALLOWED_REPOS",
  "AWS_REGION",
] as const;

export const OPTIONAL_ENV = ["BOT_LOGINS", "DEDUP_TABLE_NAME"] as const;

export type MirrorWebhookEnv = Record<(typeof REQUIRED_ENV)[number], string> &
  Partial<Record<(typeof OPTIONAL_ENV)[number], string>>;

const DEDUP_TTL_SECONDS = 7 * 24 * 60 * 60;

export interface MirrorWebhookPorts {
  secrets: SecretStore;
  queue: Queue;
  table?: { put(table: string, item: Item, cond?: Condition): Promise<boolean> };
  now?: () => Date;
  logger?: Logger;
}

export function makeMirrorWebhookHandler(cfg: MirrorWebhookEnv, ports: MirrorWebhookPorts) {
  const log = ports.logger ?? makeLogger({ fn: "mirror-webhook" });
  const allowedRepos = cfg.ALLOWED_REPOS.split(",").map((s) => s.trim()).filter(Boolean);
  const botLogins = cfg.BOT_LOGINS ? cfg.BOT_LOGINS.split(",").map((s) => s.trim()).filter(Boolean) : undefined;
  const dedupTable = cfg.DEDUP_TABLE_NAME?.trim() || undefined;
  const now = ports.now ?? (() => new Date());

  return async (event: FunctionUrlEvent) => {
    const raw = event.body ?? "";
    // Cheap size check before base64 decoding, reading secrets, or touching DynamoDB.
    if (
      (event.isBase64Encoded ? Math.floor((raw.length * 3) / 4) - 2 : Buffer.byteLength(raw, "utf8")) >
      MAX_MIRROR_WEBHOOK_BYTES
    ) {
      log.info("mirror-webhook.handled", { statusCode: 413, outcome: "payload-too-large" });
      return {
        statusCode: 413,
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ error: "payload-too-large" }),
      };
    }

    const webhookSecret = await ports.secrets.getString(cfg.WEBHOOK_SECRET_ARN);
    const rawBody = event.isBase64Encoded ? Buffer.from(raw, "base64").toString("utf8") : raw;

    const res = await handleMirrorWebhook(
      { headers: event.headers ?? {}, rawBody },
      { webhookSecret, allowedRepos, botLogins },
      {
        enqueue: async (msg) => {
          await ports.queue.send(cfg.FEEDBACK_QUEUE_URL, JSON.stringify(msg));
        },
        ...(dedupTable && ports.table
          ? {
              seenDelivery: async (hash: string) => {
                const inserted = await ports.table!.put(
                  dedupTable,
                  {
                    pk: `dedup#${hash}`,
                    sk: "v1",
                    expires_at: Math.floor(now().getTime() / 1000) + DEDUP_TTL_SECONDS,
                  },
                  { notExists: ["pk"] },
                );
                return !inserted;
              },
            }
          : {}),
        now,
      },
    );
    log.info("mirror-webhook.handled", {
      statusCode: res.statusCode,
      ...(res.statusCode === 401 ? { outcome: "bad-signature" } : {}),
    });
    return {
      statusCode: res.statusCode,
      headers: { "content-type": "application/json" },
      body: res.body,
    };
  };
}

const secrets = new CachedSecretStore();
const queue = new SqsQueue();
const table = new DynamoTable();

export async function handler(event: FunctionUrlEvent) {
  const cfg = readEnv(REQUIRED_ENV, OPTIONAL_ENV);
  return makeMirrorWebhookHandler(cfg, { secrets, queue, table })(event);
}
