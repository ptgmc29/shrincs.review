import assert from "node:assert/strict";

import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

export const REQS = [
  'decaf448_scalar_validate', 'decaf448_scalar_reduce_wide', 'decaf448_scalar_add',
  'decaf448_scalar_sub', 'decaf448_scalar_mul', 'decaf448_scalar_neg',
  'decaf448_element_identity', 'decaf448_element_generator', 'decaf448_element_validate',
  'decaf448_element_equal', 'decaf448_element_add', 'decaf448_element_sub',
  'decaf448_element_neg', 'decaf448_element_scalarmul', 'decaf448_element_scalarmul_base',
  'decaf448_seckey_validate', 'decaf448_pubkey_validate', 'decaf448_pubkey_from_seckey',
  'decaf448_seckey_tweak_add', 'decaf448_pubkey_tweak_add', 'decaf448_zeroize',
  'schnorr448_sign', 'schnorr448_verify', 'schnorr448_bip32_master_from_seed',
  'schnorr448_bip32_xpub_from_xprv', 'schnorr448_bip32_derive_xprv', 'schnorr448_bip32_derive_xpub',
  'schnorr448_bip32_derive_xpub_tweak', 'schnorr448_musig2_key_sort', 'schnorr448_musig2_key_agg',
  'schnorr448_musig2_apply_tweak', 'schnorr448_musig2_nonce_gen', 'schnorr448_musig2_counter_nonce_gen',
  'schnorr448_musig2_nonce_agg', 'schnorr448_musig2_session_init', 'schnorr448_musig2_partial_sign',
  'schnorr448_musig2_partial_verify', 'schnorr448_musig2_partial_sig_agg', 'schnorr448_musig2_deterministic_sign',
];

function lebU32(n) {
  const out = [];
  do { let b = n & 0x7f; n >>>= 7; if (n !== 0) b |= 0x80; out.push(b); } while (n !== 0);
  return out;
}
function encStr(s) { const b = Buffer.from(s, 'utf8'); return [...lebU32(b.length), ...b]; }
function section(id, bytes) { return [id, ...lebU32(bytes.length), ...bytes]; }
function funcBody(locals, code) {
  const locBytes = locals.flatMap(([cnt, ty]) => [...lebU32(cnt), ty]);
  const body = [...lebU32(locals.length), ...locBytes, ...code, 0x0b];
  return [...lebU32(body.length), ...body];
}
const I32 = 0x7f, I64 = 0x7e;
const i32Const = (v) => [0x41, ...lebU32(v)];
const localGet = (i) => [0x20, ...lebU32(i)];
const i32Store = (off) => [0x36, 0x02, ...lebU32(off)];
const i64Store = (off) => [0x37, 0x03, ...lebU32(off)];
const i32Load = (off) => [0x28, 0x02, ...lebU32(off)];

export function writeStubWasm() {
  const sigs = {
    decaf448_zeroize: [[I32, I32], []],
    schnorr448_musig2_counter_nonce_gen: [[I32, I32, I64, I32, I32, I32, I32, I32, I32], [I32]],
    schnorr448_musig2_nonce_gen: [[I32, I32, I32, I32, I32, I32, I32, I32, I32], [I32]],
    schnorr448_musig2_key_sort: [[I32, I32], [I32]],
    schnorr448_musig2_key_agg: [[I32, I32, I32], [I32]],
    schnorr448_musig2_nonce_agg: [[I32, I32, I32], [I32]],
    schnorr448_musig2_partial_sig_agg: [[I32, I32, I32, I32], [I32]],
    schnorr448_musig2_deterministic_sign: [[I32, I32, I32, I32, I32, I32, I32, I32, I32, I32], [I32]],
  };
  const types = [];
  const funcTypeIdx = [];
  const bodies = [];
  for (const name of REQS) {
    const [params, results] = sigs[name] ?? [[], [I32]];
    funcTypeIdx.push(types.length);
    types.push([0x60, ...lebU32(params.length), ...params, ...lebU32(results.length), ...results]);
    if (name === 'schnorr448_musig2_counter_nonce_gen') {
      bodies.push(funcBody([], [
        ...i32Const(0), ...localGet(0), ...i32Store(0),
        ...i32Const(0), ...localGet(1), ...i32Store(4),
        ...i32Const(0), ...localGet(2), ...i64Store(8),
        ...i32Const(0), ...localGet(3), ...i32Store(16),
        ...i32Const(0), ...localGet(4), ...i32Store(20),
        ...i32Const(0), ...localGet(5), ...i32Store(24),
        ...i32Const(0), ...localGet(6), ...i32Store(28),
        ...i32Const(0), ...localGet(7), ...i32Store(32),
        ...i32Const(0), ...localGet(8), ...i32Store(36),
        ...i32Const(0),
      ]));
    } else if (name === 'schnorr448_musig2_nonce_gen') {
      bodies.push(funcBody([], [...i32Const(0x100), ...i32Const(1), ...i32Store(0), ...i32Const(0x100), ...localGet(8), ...i32Store(4), ...i32Const(0)]));
    } else if (name === 'schnorr448_musig2_key_sort') {
      bodies.push(funcBody([], [...i32Const(0x100), ...i32Const(2), ...i32Store(0), ...i32Const(0x100), ...localGet(1), ...i32Store(4), ...i32Const(0)]));
    } else if (name === 'schnorr448_musig2_key_agg') {
      bodies.push(funcBody([], [...i32Const(0x100), ...i32Const(3), ...i32Store(0), ...i32Const(0x100), ...localGet(2), ...i32Store(4), ...i32Const(0)]));
    } else if (name === 'schnorr448_musig2_nonce_agg') {
      bodies.push(funcBody([], [...i32Const(0x100), ...i32Const(4), ...i32Store(0), ...i32Const(0x100), ...localGet(2), ...i32Store(4), ...i32Const(0)]));
    } else if (name === 'schnorr448_musig2_partial_sig_agg') {
      bodies.push(funcBody([], [...i32Const(0x100), ...i32Const(5), ...i32Store(0), ...i32Const(0x100), ...localGet(2), ...i32Store(4), ...i32Const(0)]));
    } else if (name === 'schnorr448_musig2_deterministic_sign') {
      bodies.push(funcBody([], [...i32Const(0x100), ...i32Const(6), ...i32Store(0), ...i32Const(0x100), ...localGet(5), ...i32Store(4), ...i32Const(0x100), ...localGet(7), ...i32Store(8), ...i32Const(0)]));
    } else if (name === 'decaf448_zeroize') {
      bodies.push(funcBody([], [
        // Record first-call snapshot ONLY when calls == 0
        ...i32Const(0x200), ...i32Load(16), 0x45,
        0x04, 0x40,
          ...i32Const(0x200), ...localGet(0), ...i32Store(0),
          ...i32Const(0x200), ...localGet(1), ...i32Store(4),
          ...localGet(1), ...i32Const(8), 0x4e,
          0x04, 0x40,
            ...i32Const(0x200), ...localGet(0), 0x29, 0x03, 0x00, ...i64Store(8),
          0x0b,
        0x0b,
        ...i32Const(0x200), ...i32Const(0x200), ...i32Load(16), ...i32Const(1), 0x6a, ...i32Store(16),
        ...localGet(0), ...i32Const(0), ...localGet(1), 0xfc, 0x0b, 0x00,
      ]));
    } else {
      bodies.push(funcBody([], [...i32Const(0)]));
    }
  }
  const typeSec = section(1, [...lebU32(types.length), ...types.flat()]);
  const funcSec = section(3, [...lebU32(funcTypeIdx.length), ...funcTypeIdx.flatMap(lebU32)]);
  const memSec = section(5, [1, 0x00, 1]);
  const globalSec = section(6, [1, I32, 0x01, ...i32Const(0), 0x0b]);
  const exports = [
    [...encStr('memory'), 0x02, 0],
    [...encStr('__stack_pointer'), 0x03, 0],
    ...REQS.map((name, idx) => [...encStr(name), 0x00, ...lebU32(idx)]),
  ];
  const exportSec = section(7, [...lebU32(exports.length), ...exports.flat()]);
  const codeSec = section(10, [...lebU32(bodies.length), ...bodies.flat()]);
  const wasmBuf = Buffer.from([0x00, 0x61, 0x73, 0x6d, 0x01, 0x00, 0x00, 0x00, ...typeSec, ...funcSec, ...memSec, ...globalSec, ...exportSec, ...codeSec]);
  const tmpWasm = path.join(os.tmpdir(), `schnorr448-stub-${process.pid}-${Date.now()}.wasm`);
  fs.writeFileSync(tmpWasm, wasmBuf);
  return tmpWasm;
}

const repoJs = process.argv[2] ?? './ext-schnorr448/js/src';
const tmpWasm = writeStubWasm();
process.env.SCHNORR448_WASM_PATH = tmpWasm;
try {
  const ffi = await import(`${repoJs}/_wasm.js`);
  const { zeroize } = await import(`${repoJs}/util.js`);

  new Uint8Array(ffi.raw.memory.buffer, 0x200, 20).fill(0);
  const secret56 = new Uint8Array(56);
  for (let i = 0; i < 56; i++) secret56[i] = 0xa0 + i;
  const beforeHex = Buffer.from(secret56.subarray(0, 8)).toString('hex');

  zeroize(secret56);
  const dv = new DataView(ffi.raw.memory.buffer, 0x200, 20);
  const info = {
    scratchBase: ffi.raw.scratchBase,
    firstZeroizePtr: dv.getInt32(0, true),
    firstZeroizeLen: dv.getInt32(4, true),
    copiedSecretFirst8: Buffer.from(ffi.raw.memory.buffer, 0x208, 8).toString('hex'),
    totalZeroizeCalls: dv.getInt32(16, true),
    callerBufAfterFirst8: Buffer.from(secret56.subarray(0, 8)).toString('hex'),
  };
  assert.equal(info.firstZeroizePtr, info.scratchBase);
  assert.equal(info.firstZeroizeLen, 56);
  assert.equal(info.copiedSecretFirst8, beforeHex);
  assert.equal(info.totalZeroizeCalls, 2);
  console.log('56B_ZEROIZE:', info);

  const pagesBefore = ffi.raw.memory.buffer.byteLength / 65536;
  const bigSecret = new Uint8Array(256 * 1024).fill(0x55);
  zeroize(bigSecret);
  const pagesAfter = ffi.raw.memory.buffer.byteLength / 65536;
  assert.ok(pagesAfter > pagesBefore);
  console.log('256K_GROWTH:', { pagesBefore, pagesAfter, grewBytes: (pagesAfter - pagesBefore) * 65536 });
  console.log('OK: util.js zeroize duplication and linear-memory growth reproduced.');
} finally {
  fs.unlinkSync(tmpWasm);
}
