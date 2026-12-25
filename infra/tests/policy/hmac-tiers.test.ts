// Wave 5A policy checks: tiered internal-hmac secret containers & zero-downtime wiring, api-host read permissions,
// site-deployer 4096 MiB ephemeral_storage, CloudTrail S3 backups tampering EventBridge rule, and host envfile support.
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { OPTIONAL_SECRETS, REQUIRED_SECRETS, parseSecretArns } from "../../host/src/envfile.ts";
import { INFRA, jsonencodeLiteral, read, resources, stripComments } from "./hcl.ts";

const code = (p: string): string => stripComments(read(join(INFRA, p)));
const block = (path: string, type: string, name: string): string => {
  const b = resources(code(path), type).find((r) => r.name === name);
  if (!b) throw new Error(`missing ${type}.${name} in ${path}`);
  return b.body;
};

describe("Wave 5A: tiered internal-hmac secret containers and zero-downtime cutover wiring", () => {
  it("declares three empty Secrets Manager containers in github-app-broker and exports all three ARNs", () => {
    const gab = code("modules/github-app-broker/main.tf");
    const gabOut = code("modules/github-app-broker/outputs.tf");

    const core = block("modules/github-app-broker/main.tf", "aws_secretsmanager_secret", "internal_hmac");
    const llm = block("modules/github-app-broker/main.tf", "aws_secretsmanager_secret", "internal_hmac_llm");
    const mirror = block("modules/github-app-broker/main.tf", "aws_secretsmanager_secret", "internal_hmac_mirror");

    expect(core).toMatch(/name\s*=\s*"\$\{var\.name_prefix\}\/internal-hmac"/);
    expect(llm).toMatch(/name\s*=\s*"\$\{var\.name_prefix\}\/internal-hmac-llm"/);
    expect(llm).toMatch(/description\s*=\s*"LLM-tier internal HMAC key for auto-reviewer and orchestrator\."/);
    expect(mirror).toMatch(/name\s*=\s*"\$\{var\.name_prefix\}\/internal-hmac-mirror"/);
    expect(mirror).toMatch(/description\s*=\s*"Mirror-tier internal HMAC key for mirror-feedback-translator and mirror-sync\."/);

    // Never set secret values in IaC.
    expect(gab).not.toMatch(/secret_string|secret_binary|aws_secretsmanager_secret_version/);

    expect(gabOut).toMatch(/output "internal_hmac_secret_arn"[\s\S]*?aws_secretsmanager_secret\.internal_hmac\.arn/);
    expect(gabOut).toMatch(/output "internal_hmac_llm_secret_arn"[\s\S]*?aws_secretsmanager_secret\.internal_hmac_llm\.arn/);
    expect(gabOut).toMatch(/output "internal_hmac_mirror_secret_arn"[\s\S]*?aws_secretsmanager_secret\.internal_hmac_mirror\.arn/);
  });

  it("gates tiered caller cutover behind enable_tiered_internal_hmac (default false) while granting api-host immediate read access", () => {
    const prodVars = code("envs/prod/variables.tf");
    const prodMain = code("envs/prod/main.tf");
    const prodOut = code("envs/prod/outputs.tf");

    expect(prodVars).toMatch(/variable "enable_tiered_internal_hmac"[\s\S]*?type\s*=\s*bool[\s\S]*?default\s*=\s*false\b/);

    const webHostCall = /module "web_host" \{([\s\S]*?)\n\}/.exec(prodMain)?.[1] ?? "";
    expect(webHostCall).toMatch(/internal_hmac_secret_arn\s*=\s*module\.github_app_broker\.internal_hmac_secret_arn/);
    expect(webHostCall).toMatch(/internal_hmac_llm_secret_arn\s*=\s*module\.github_app_broker\.internal_hmac_llm_secret_arn/);
    expect(webHostCall).toMatch(/internal_hmac_mirror_secret_arn\s*=\s*module\.github_app_broker\.internal_hmac_mirror_secret_arn/);
    expect(webHostCall).toMatch(/enable_tiered_internal_hmac\s*=\s*var\.enable_tiered_internal_hmac/);

    for (const modName of ["orchestrator", "auto_reviewer"]) {
      const m = new RegExp(`module "${modName}" \\{([\\s\\S]*?)\\n\\}`).exec(prodMain)?.[1] ?? "";
      expect(m, modName).toMatch(
        /internal_hmac_secret_arn\s*=\s*var\.enable_tiered_internal_hmac \? module\.github_app_broker\.internal_hmac_llm_secret_arn : module\.github_app_broker\.internal_hmac_secret_arn/,
      );
    }

    const mirrorCall = /module "mirror_bridge" \{([\s\S]*?)\n\}/.exec(prodMain)?.[1] ?? "";
    expect(mirrorCall).toMatch(
      /internal_hmac_secret_arn\s*=\s*var\.enable_tiered_internal_hmac \? module\.github_app_broker\.internal_hmac_mirror_secret_arn : module\.github_app_broker\.internal_hmac_secret_arn/,
    );

    // Runner fleet stays on the core tier key.
    const runnerCall = /module "runner_fleet" \{([\s\S]*?)\n\}/.exec(prodMain)?.[1] ?? "";
    expect(runnerCall).toMatch(/internal_hmac_secret_arn\s*=\s*module\.github_app_broker\.internal_hmac_secret_arn\b/);

    expect(prodOut).toContain("internal-hmac-llm");
    expect(prodOut).toContain("internal-hmac-mirror");
  });

  it("grants api-host IAM GetSecretValue on all 3 HMAC secrets and includes tiered keys in rendered SECRET_ARNS when enabled", () => {
    const web = code("modules/web-host/main.tf");
    const webVars = code("modules/web-host/variables.tf");

    expect(webVars).toMatch(/variable "internal_hmac_llm_secret_arn"/);
    expect(webVars).toMatch(/variable "internal_hmac_mirror_secret_arn"/);
    expect(webVars).toMatch(/variable "enable_tiered_internal_hmac"[\s\S]*?default\s*=\s*false/);

    expect(web).toMatch(/extra_hmac_secret_arns\s*=\s*\[[\s\S]*?var\.internal_hmac_llm_secret_arn,\s*var\.internal_hmac_mirror_secret_arn/);
    expect(web).toMatch(/sid\s*=\s*"OwnSecrets"[\s\S]*?resources\s*=\s*concat\(\[for s in aws_secretsmanager_secret\.host : s\.arn\],\s*\[var\.internal_hmac_secret_arn\],\s*local\.extra_hmac_secret_arns\)/);
    expect(web).toMatch(/INTERNAL_HMAC_KEY_LLM\s*=\s*var\.internal_hmac_llm_secret_arn/);
    expect(web).toMatch(/INTERNAL_HMAC_KEY_MIRROR\s*=\s*var\.internal_hmac_mirror_secret_arn/);
  });

  it("allows optional INTERNAL_HMAC_KEY_LLM and INTERNAL_HMAC_KEY_MIRROR in host envfile SECRET_ARNS and refuses plaintext values in install.sh", () => {
    expect(OPTIONAL_SECRETS).toContain("INTERNAL_HMAC_KEY_LLM");
    expect(OPTIONAL_SECRETS).toContain("INTERNAL_HMAC_KEY_MIRROR");

    const arn = (s: string) => `arn:aws:secretsmanager:us-east-1:123456789012:secret:shrincs-review/${s}-AbCdEf`;
    const entries = [
      ...REQUIRED_SECRETS.map((k) => `${k}=${arn(k.toLowerCase())}`),
      `INTERNAL_HMAC_KEY_LLM=${arn("internal-hmac-llm")}`,
      `INTERNAL_HMAC_KEY_MIRROR=${arn("internal-hmac-mirror")}`,
    ].join(",");
    const parsed = parseSecretArns(entries);
    expect(parsed.map(([k]) => k)).toEqual([
      ...REQUIRED_SECRETS,
      "INTERNAL_HMAC_KEY_LLM",
      "INTERNAL_HMAC_KEY_MIRROR",
    ]);

    const install = read(join(INFRA, "host/install.sh"));
    expect(install).toContain("INTERNAL_HMAC_KEY_LLM");
    expect(install).toContain("INTERNAL_HMAC_KEY_MIRROR");
  });
});

describe("Wave 5A: site-deployer ephemeral storage and CloudTrail backups data-event alert", () => {
  it("gives site-deployer 4096 MiB ephemeral_storage for /tmp tarball spill", () => {
    const deployer = block("modules/web-host/main.tf", "aws_lambda_function", "deployer");
    expect(deployer).toMatch(/ephemeral_storage\s*\{\s*size\s*=\s*4096\s*\}/);
  });

  it("wires CloudTrail S3 backups_object_tampering EventBridge rule to alerts SNS under 2048 bytes", () => {
    const obsVars = code("modules/observability/variables.tf");
    expect(obsVars).toMatch(/variable "backups_bucket_name"[\s\S]*?default\s*=\s*null/);

    const rule = block("modules/observability/main.tf", "aws_cloudwatch_event_rule", "backups_object_tampering");
    const target = block("modules/observability/main.tf", "aws_cloudwatch_event_target", "backups_object_tampering");

    expect(target).toMatch(/rule\s*=\s*aws_cloudwatch_event_rule\.backups_object_tampering\[0\]\.name/);
    expect(target).toMatch(/arn\s*=\s*aws_sns_topic\.alerts\.arn/);

    const normalized = rule.replace(/\bvar\.backups_bucket_name\b/g, '"shrincs-review-backups-123456789012"');
    const pattern = jsonencodeLiteral(normalized) as {
      source: string[];
      "detail-type": string[];
      detail: {
        eventSource: string[];
        eventName: string[];
        requestParameters: { bucketName: string[] };
      };
    };

    expect(pattern).toEqual({
      source: ["aws.s3"],
      "detail-type": ["AWS API Call via CloudTrail"],
      detail: {
        eventSource: ["s3.amazonaws.com"],
        eventName: ["DeleteObject", "DeleteObjects", "PutObjectRetention", "PutObjectLegalHold"],
        requestParameters: { bucketName: ["shrincs-review-backups-123456789012"] },
      },
    });
    expect(JSON.stringify(pattern).length).toBeLessThan(1024);

    const prodMain = code("envs/prod/main.tf");
    const obsCall = /module "observability" \{([\s\S]*?)\n\}/.exec(prodMain)?.[1] ?? "";
    expect(obsCall).toMatch(/backups_bucket_name\s*=\s*local\.buckets\.backups/);
  });
});
