// edge-not-found (ADR 5072): S3 403/404 on the site's default behaviour becomes the site's 404 page with status 404.
import { describe, expect, it } from "vitest";
import { FALLBACK_HTML, handleOriginResponse, isMissingObject, pageLocation, type OriginResponseEvent } from "../edge-not-found/handler.ts";
import { makePageReader, MAX_S3_CLIENTS, REQUIRED_ENV } from "../edge-not-found/main.ts";

const S3_XML = '<?xml version="1.0" encoding="UTF-8"?>\n<Error><Code>AccessDenied</Code><Message>Access Denied</Message></Error>';
const PAGE = '<!doctype html><meta name="robots" content="noindex"><h1>Page not found</h1>';

function ev(status: string, method = "GET", domainName = "shrincs-review-site-staging.s3.us-east-1.amazonaws.com"): OriginResponseEvent {
  return {
    Records: [{
      cf: {
        request: { method, uri: "/nope-404/index.html", headers: { host: [{ key: "Host", value: domainName }] }, origin: { s3: { domainName, path: "/site" } } },
        response: {
          status,
          statusDescription: status === "200" ? "OK" : "Forbidden",
          headers: {
            "content-type": [{ key: "Content-Type", value: "application/xml" }],
            "x-amz-request-id": [{ key: "x-amz-request-id", value: "ABC" }],
            via: [{ key: "Via", value: "1.1 xyz.cloudfront.net (CloudFront)" }],
          },
        },
      },
    }],
  };
}

describe("edge-not-found", () => {
  it("has no environment (Lambda@Edge)", () => {
    expect(REQUIRED_ENV).toEqual([]);
  });

  it("only rewrites GET/HEAD 403/404", () => {
    expect(isMissingObject("GET", "403")).toBe(true);
    expect(isMissingObject("HEAD", "404")).toBe(true);
    expect(isMissingObject("GET", "200")).toBe(false);
    expect(isMissingObject("GET", "500")).toBe(false);
    expect(isMissingObject("POST", "403")).toBe(false);
  });

  it("locates the page from the S3 origin", () => {
    expect(pageLocation("shrincs-review-site-staging.s3.us-east-1.amazonaws.com", "/site")).toEqual({ bucket: "shrincs-review-site-staging", key: "site/404.html", region: "us-east-1" });
    expect(pageLocation("b-1.s3.amazonaws.com", "")).toEqual({ bucket: "b-1", key: "404.html", region: "us-east-1" });
    expect(pageLocation("b-1.s3-eu-west-1.amazonaws.com", "/a/b/")).toEqual({ bucket: "b-1", key: "a/b/404.html", region: "eu-west-1" });
    expect(pageLocation("example.com", "/site")).toBeNull();
    expect(pageLocation(undefined, "/site")).toBeNull();
  });

  it("replaces S3's AccessDenied XML with the site's 404 page and status 404, keeping read-only headers", async () => {
    const reads: unknown[] = [];
    const e = ev("403");
    e.Records[0]!.cf.response.body = S3_XML;
    const r = await handleOriginResponse(e, async (loc) => {
      reads.push(loc);
      return PAGE;
    });
    expect(reads).toEqual([{ bucket: "shrincs-review-site-staging", key: "site/404.html", region: "us-east-1" }]);
    expect(r.status).toBe("404");
    expect(r.body).toBe(PAGE);
    expect(r.bodyEncoding).toBe("text");
    expect(r.headers["content-type"]?.[0]?.value).toBe("text/html; charset=utf-8");
    expect(r.headers["x-robots-tag"]?.[0]?.value).toBe("noindex");
    expect(r.headers["cache-control"]?.[0]?.value).toMatch(/max-age=60/);
    expect(r.headers.via?.[0]?.value).toContain("CloudFront");
    expect(r.headers["x-amz-request-id"]).toBeUndefined();
    expect(r.body).not.toContain("AccessDenied");
  });

  it("HEAD gets 404 without a body; 200 and 5xx pass through unchanged", async () => {
    const head = await handleOriginResponse(ev("404", "HEAD"), async () => PAGE);
    expect(head.status).toBe("404");
    expect(head.body).toBeUndefined();
    for (const s of ["200", "503"]) {
      const e = ev(s);
      const r = await handleOriginResponse(e, async () => {
        throw new Error("must not read");
      });
      expect(r).toBe(e.Records[0]!.cf.response);
    }
  });

  it("falls back to a built-in noindex page (still 404) when the 404 page cannot be read", async () => {
    const logs: string[] = [];
    const r = await handleOriginResponse(ev("403"), async () => {
      throw Object.assign(new Error("denied"), { name: "AccessDenied" });
    }, (m) => logs.push(m));
    expect(r.status).toBe("404");
    expect(r.body).toBe(FALLBACK_HTML);
    expect(logs[0]).toMatch(/fallback/);
  });

  it("never falls back to request Host header, validates S3 region strictly, and bounds the S3Client map", async () => {
    // Missing origin.s3.domainName must NOT fall back to Host header (prevents viewer-controlled bucket/region).
    const e = ev("403");
    delete e.Records[0]!.cf.request.origin;
    let called = false;
    const r = await handleOriginResponse(e, async () => {
      called = true;
      return PAGE;
    });
    expect(called).toBe(false);
    expect(r.status).toBe("404");
    expect(r.body).toBe(FALLBACK_HTML);

    // Non-AWS region strings in S3 domainName are rejected by pageLocation.
    expect(pageLocation("b-1.s3.not-a-region.amazonaws.com", "/site")).toBeNull();
    expect(pageLocation("b-1.s3.us-east-99.amazonaws.com", "/site")).toBeNull();
    expect(pageLocation("b-1.s3.ap-southeast-2.amazonaws.com", "/site")).toEqual({
      bucket: "b-1",
      key: "site/404.html",
      region: "ap-southeast-2",
    });

    // makePageReader rejects invalid regions and bounds the S3Client map at MAX_S3_CLIENTS.
    const clients = new Map<string, { send: () => Promise<never> }>();
    const cache = new Map<string, { at: number; body: string }>();
    const reader = makePageReader(
      () => ({
        send: async () => ({ Body: { transformToString: async () => PAGE } }) as never,
      }),
      { clients: clients as never, cache },
    );
    await expect(reader({ bucket: "b-1", key: "site/404.html", region: "evil-region-99" })).rejects.toThrow(/invalid S3 region/);
    const regions = [
      "us-east-1", "us-east-2", "us-west-1", "us-west-2",
      "eu-west-1", "eu-west-2", "eu-central-1", "ap-south-1",
      "ap-northeast-1", "ca-central-1",
    ];
    for (const region of regions) {
      expect(await reader({ bucket: `b-${region}`, key: "site/404.html", region })).toBe(PAGE);
    }
    expect(clients.size).toBe(MAX_S3_CLIENTS);
  });
});
