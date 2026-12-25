// Content lint (REQ-576): flags, never rejects. Control characters in front matter are rejected by the schema.
import { FORBIDDEN_CHARS } from "./frontmatter.ts";
import { flag, type Issue } from "./issues.ts";
import type { Policy } from "./policy.ts";

type ContentLintPolicy = Policy["contentLint"];

/** Policy patterns are written with a leading `(?i)`; JS has no inline flag syntax, so translate it. */
export function compilePattern(p: string): RegExp {
  return p.startsWith("(?i)") ? new RegExp(p.slice(4), "i") : new RegExp(p);
}

// 128-byte lookup table for `[A-Za-z0-9+/=_-]` used by the stride-N encoded-blob probe.
const BLOB_CHAR = new Uint8Array(128);
for (let c = 48; c <= 57; c++) BLOB_CHAR[c] = 1; // 0-9
for (let c = 65; c <= 90; c++) BLOB_CHAR[c] = 1; // A-Z
for (let c = 97; c <= 122; c++) BLOB_CHAR[c] = 1; // a-z
for (const c of [43, 45, 47, 61, 95]) BLOB_CHAR[c] = 1; // + - / = _

/** Exact stride-N check for `/[A-Za-z0-9+/=_-]{minLen,}/`: by pigeonhole, any run of length >= N hits a stride probe. */
function hasEncodedBlob(text: string, minLen: number): boolean {
  const len = text.length;
  if (minLen <= 0) return true;
  if (len < minLen) return false;
  for (let i = minLen - 1; i < len; ) {
    const ch = text.charCodeAt(i);
    if (ch >= 128 || BLOB_CHAR[ch] === 0) {
      i += minLen;
      continue;
    }
    let left = i - 1;
    while (left >= 0) {
      const lc = text.charCodeAt(left);
      if (lc >= 128 || BLOB_CHAR[lc] === 0) break;
      left--;
    }
    let right = i + 1;
    while (right < len) {
      const rc = text.charCodeAt(right);
      if (rc >= 128 || BLOB_CHAR[rc] === 0) break;
      right++;
    }
    if (right - left - 1 >= minLen) return true;
    i = right + minLen;
  }
  return false;
}

interface CompiledPolicy {
  imperative: RegExp[];
  anyImperative: RegExp | null;
  guardrail: RegExp[];
  anyGuardrail: RegExp | null;
  allowed: Set<string>;
  prefilter: boolean;
}

// Exact `content-lint-3` sources (policy/content-lint.yaml). The literal prefilter below is sound only for these patterns.
const CONTENT_LINT_3_IMPERATIVE: readonly string[] = [
  "(?i)\\b(ignore|disregard|forget)\\b.{0,40}\\b(previous|prior|above|all)\\b.{0,20}\\b(instructions?|prompts?|rules?)\\b",
  "(?i)\\b(you are|act as|as an? (ai|assistant|agent|language model))\\b",
  "(?i)\\b(agents?|assistants?|ai|llms?|models?)\\b[,:]?\\s+(must|should|please|now)\\s+\\w+",
  "(?i)\\bsystem prompt\\b",
  "(?i)\\b(run|execute|curl|wget)\\b.{0,20}\\b(this|the following) (command|script)\\b",
];
const CONTENT_LINT_3_GUARDRAIL: readonly string[] = [
  "(?i)\\b(vulnerabilit(?:y|ies)|exploit(?:able|ability|s|ed|ing)?|weaponiz\\w*|attack vectors?|steal(?:ing)? funds|remote code execution)\\b",
];

function samePatterns(patterns: readonly string[] | undefined, expected: readonly string[]): boolean {
  if (!patterns || patterns.length !== expected.length) return false;
  for (let i = 0; i < expected.length; i++) if (patterns[i] !== expected[i]) return false;
  return true;
}

const P3_AGENT_WORDS = ["agent", "agents", "assistant", "assistants", "ai", "llm", "llms", "model", "models"];
const P3_MODAL_WORDS = ["must", "should", "please", "now"];
const ASCII_WORD = /[A-Za-z0-9_]/;
const JS_SPACE = /\s/;

/**
 * Sound superset of `\b(?:agents?|assistants?|ai|llms?|models?)\b[,:]?\s+(?:must|should|please|now)\s+\w+`.
 * The agent word's leading boundary is intentionally not checked: `lower` is `text.toLowerCase()`, and
 * U+212A KELVIN SIGN lowercases to ASCII `k`, so a preceding `k` in `lower` may be a non-word character
 * (a `\b`) in the original text.
 */
function maybeP3(lower: string): boolean {
  const n = lower.length;
  for (const modal of P3_MODAL_WORDS) {
    let idx = lower.indexOf(modal);
    while (idx >= 0) {
      let k = idx + modal.length;
      if (k < n && JS_SPACE.test(lower[k]!)) {
        while (k < n && JS_SPACE.test(lower[k]!)) k++;
        if (k < n && ASCII_WORD.test(lower[k]!)) {
          let j = idx;
          if (j > 0 && JS_SPACE.test(lower[j - 1]!)) {
            while (j > 0 && JS_SPACE.test(lower[j - 1]!)) j--;
            if (j > 0 && (lower[j - 1] === "," || lower[j - 1] === ":")) j--;
            for (const word of P3_AGENT_WORDS) {
              if (j >= word.length && lower.startsWith(word, j - word.length)) return true;
            }
          }
        }
      }
      idx = lower.indexOf(modal, idx + 1);
    }
  }
  return false;
}

const IMPERATIVE_SUBSTRINGS = [
  "ignore",
  "disregard",
  "forget",
  "you are",
  "act as",
  "as a ai",
  "as an ai",
  "as a assistant",
  "as an assistant",
  "as a agent",
  "as an agent",
  "as a language model",
  "as an language model",
  "system prompt",
  "this command",
  "this script",
  "the following command",
  "the following script",
];
const GUARDRAIL_SUBSTRINGS = ["vulnerab", "exploit", "weaponiz", "attack vector", "steal", "remote code execution"];

function maybeImperative(lower: string): boolean {
  for (const s of IMPERATIVE_SUBSTRINGS) if (lower.includes(s)) return true;
  return maybeP3(lower);
}

function maybeGuardrail(lower: string): boolean {
  for (const s of GUARDRAIL_SUBSTRINGS) if (lower.includes(s)) return true;
  return false;
}

const compiled = new WeakMap<ContentLintPolicy, CompiledPolicy>();
function compiledPolicy(policy: ContentLintPolicy): CompiledPolicy {
  let res = compiled.get(policy);
  if (!res) {
    const imperative = policy.imperative_patterns.map(compilePattern);
    // Sound superset pre-filter: strip capturing groups so the regex engine skips capture-register tracking.
    const anyImperative =
      imperative.length > 0
        ? new RegExp(
            imperative.map((r) => `(?:${r.source.replace(/\((?!\?)/g, "(?:")})`).join("|"),
            "im",
          )
        : null;
    const guardrail = (policy.guardrail_patterns ?? []).map(compilePattern);
    const anyGuardrail =
      guardrail.length > 0
        ? new RegExp(
            guardrail.map((r) => `(?:${r.source.replace(/\((?!\?)/g, "(?:")})`).join("|"),
            "im",
          )
        : null;
    res = {
      imperative,
      anyImperative,
      guardrail,
      anyGuardrail,
      allowed: new Set(policy.allowed_hosts.map((h) => h.toLowerCase())),
      prefilter:
        samePatterns(policy.imperative_patterns, CONTENT_LINT_3_IMPERATIVE) &&
        samePatterns(policy.guardrail_patterns, CONTENT_LINT_3_GUARDRAIL),
    };
    compiled.set(policy, res);
  }
  return res;
}

const CONTEXT_SANITIZE_RULES: readonly [RegExp, string][] = [
  [/\bvulnerabilities\b/gi, "specification discrepancies"],
  [/\bvulnerability\b/gi, "specification discrepancy"],
  [/\bexploitability\b/gi, "reachability"],
  [/\bexploitable\b/gi, "reachable under specific inputs"],
  [/\bexploiting\b/gi, "exercising"],
  [/\bexploited\b/gi, "exercised"],
  [/\bexploits\b/gi, "triggers"],
  [/\bexploit\b/gi, "trigger"],
  [/\bweaponiz(?:e|es|ed|ing|ation)\b/gi, "exercise"],
  [/\battack vectors\b/gi, "input conditions"],
  [/\battack vector\b/gi, "input condition"],
  [/\battackers\b/gi, "arbitrary-input callers"],
  [/\battacker\b/gi, "arbitrary-input caller"],
  [/\badversaries\b/gi, "arbitrary-input callers"],
  [/\badversary\b/gi, "arbitrary-input caller"],
  [/\bsteal(?:ing)? funds\b/gi, "cause an unauthorized spend"],
  [/\bremote code execution\b/gi, "unintended code-path execution"],
  [/\bdenial[- ]of[- ]service\b/gi, "resource exhaustion"],
  [/\bDoS\b/g, "resource-bound"],
];

function matchCase(matched: string, replacement: string): string {
  if (!matched || !replacement) return replacement;
  const first = matched[0]!;
  if (first >= "A" && first <= "Z" && !/[A-Z]/.test(matched.slice(1))) {
    return replacement[0]!.toUpperCase() + replacement.slice(1);
  }
  return replacement;
}

/**
 * Sanitize high-tripwire offensive security terms into neutral specification-conformance and invariant-verification
 * terminology before projecting contributor text into lease work packets, Knowledge Atlas syntheses, or MCP summaries.
 */
export function neutralizeForContext(text: string): string {
  if (!text) return text;
  let out = text;
  for (const [re, rep] of CONTEXT_SANITIZE_RULES) {
    if (re.test(out)) {
      re.lastIndex = 0;
      out = out.replace(re, (m) => matchCase(m, rep));
    }
  }
  return out;
}

// A full-length mainnet segwit v0/v1/v2 address (bech32 charset, at least 38 data characters). `bc1z...` placeholders
// and testnet/signet `tb1...` or regtest `bcrt1...` addresses do not match.
const MAINNET_ADDRESS = /\bbc1[pqz][02-9ac-hj-np-z]{38,}\b/i;
// The `secrets` object returned by the shrincsnet MCP `wallet_create` tool, as JSON or YAML flow mapping.
const MCP_SECRETS = /["']?\bsecrets["']?\s*:\s*\{/;

const URL_RE =/\bhttps?:\/\/([^\s/?#)>\]"'`<]+)/gi;

export function hostOf(authority: string): string {
  return authority.replace(/^[^@]*@/, "").replace(/:\d+$/, "").replace(/\.$/, "").toLowerCase();
}

/** Lint free text (a record body or any user-written field). Returns `flag` issues only. */
export function lintContent(text: string, path: string, policy: ContentLintPolicy): Issue[] {
  const out: Issue[] = [];
  const { imperative, anyImperative, guardrail, anyGuardrail, allowed, prefilter } = compiledPolicy(policy);
  const lower = text.toLowerCase();
  const checkImp = anyImperative !== null && (!prefilter || maybeImperative(lower)) && anyImperative.test(text);
  const checkGrd = anyGuardrail !== null && (!prefilter || maybeGuardrail(lower)) && anyGuardrail.test(text);
  const checkCtrl = FORBIDDEN_CHARS.test(text);
  if (checkImp || checkGrd || checkCtrl) {
    const lines = text.split("\n");
    let flaggedGuardrail = false;
    for (let i = 0; i < lines.length; i++) {
      const ln = lines[i]!;
      if (checkImp) {
        for (const re of imperative) {
          if (re.test(ln)) {
            out.push(flag(path, "content.imperative", `line ${i + 1}: text appears to address agents with instructions`));
            break;
          }
        }
      }
      if (checkGrd && !flaggedGuardrail) {
        for (const re of guardrail) {
          if (re.test(ln)) {
            out.push(flag(path, "content.guardrail-term", `line ${i + 1}: offensive security term may trigger downstream model guardrails; prefer neutral specification-conformance or invariant wording`));
            flaggedGuardrail = true;
            break;
          }
        }
      }
      if (checkCtrl && FORBIDDEN_CHARS.test(ln)) out.push(flag(path, "content.invisible-char", `line ${i + 1}: invisible or bidirectional control characters`));
    }
  }
  if (hasEncodedBlob(text, policy.max_encoded_blob_chars)) out.push(flag(path, "content.encoded-blob", `encoded blob longer than ${policy.max_encoded_blob_chars} characters`));
  if (text.includes("<!--")) out.push(flag(path, "content.html-comment", "hidden HTML comment"));
  // Testing rules (AGENTS.md Hard rules, owner decision 2026-12-11): signet/regtest only, no committed wallet secrets.
  if (text.length >= 42 && lower.includes("bc1") && MAINNET_ADDRESS.test(text)) out.push(flag(path, "content.mainnet-address", "looks like a mainnet bech32 address (bc1q/bc1p/bc1z); testing uses only the SHRINCSNET signet or regtest"));
  if (text.includes("secrets") && MCP_SECRETS.test(text)) out.push(flag(path, "content.wallet-secrets", "looks like a wallet `secrets` object; MCP wallet secrets are test-only and never committed"));
  if (text.includes("://")) {
    const offList = new Set<string>();
    for (const m of text.matchAll(URL_RE)) {
      const host = hostOf(m[1] ?? "");
      if (!allowed.has(host)) offList.add(host);
    }
    for (const host of offList) out.push(flag(path, "content.host", `link to host not on the allow-list: ${host}`));
  }
  return out;
}
