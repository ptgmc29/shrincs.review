// Copyright (c) 2026 Contributors to shrincs.review
// Distributed under the MIT software license.
//
// Minimal JSONL stdin/stdout driver for `bdk_wallet::p2mr::verify_p2mr_input`
// against PIN-R4-net-wallet (88a2202a87c4cce92db474c5c0c4997ada2d4cab).
//
// Build with a Cargo.toml pointing `bdk_wallet` at the pinned `bdk-dev` checkout
// and patching `miniscript` to `shrincsnet/rust-miniscript-dev` rev
// `5365f5e14b8cd98ed564e226441faf93ed03565c`.

use std::io::{self, BufRead};
use bdk_wallet::bitcoin::consensus::encode::deserialize_hex;
use bdk_wallet::bitcoin::{Amount, ScriptBuf, Transaction, TxOut};
use bdk_wallet::p2mr::{verify_p2mr_input, VerifyError};
use serde::Deserialize;
use serde_json::json;

#[derive(Deserialize)]
struct PrevoutIn {
    value_sat: u64,
    script_pubkey_hex: String,
}

#[derive(Deserialize)]
struct Req {
    tx_hex: String,
    input_index: usize,
    prevouts: Vec<PrevoutIn>,
}

fn err_name(e: &VerifyError) -> String {
    match e {
        VerifyError::Sighash(s) => format!("Sighash({s:?})"),
        VerifyError::NotFinalized => "NotFinalized".to_string(),
        VerifyError::NotP2mr => "NotP2mr".to_string(),
        VerifyError::WitnessTooShort => "WitnessTooShort".to_string(),
        VerifyError::AnnexUnsupported => "AnnexUnsupported".to_string(),
        VerifyError::InvalidCommitment => "InvalidCommitment".to_string(),
        VerifyError::UnsupportedScript => "UnsupportedScript".to_string(),
        VerifyError::WrongStackSize { expected, found } => {
            format!("WrongStackSize {{ expected: {expected}, found: {found} }}")
        }
        VerifyError::StackElementTooLarge(n) => format!("StackElementTooLarge({n})"),
        VerifyError::InvalidSignature(i) => format!("InvalidSignature({i})"),
        VerifyError::InvalidSecp256k1Signature(i) => format!("InvalidSecp256k1Signature({i})"),
        VerifyError::InvalidP521Signature(i) => format!("InvalidP521Signature({i})"),
        VerifyError::InvalidShrincsSignature(i) => format!("InvalidShrincsSignature({i})"),
        VerifyError::WrongSignatureCount { expected, found } => {
            format!("WrongSignatureCount {{ expected: {expected}, found: {found} }}")
        }
        VerifyError::SigopsBudgetExceeded => "SigopsBudgetExceeded".to_string(),
    }
}

fn main() {
    let stdin = io::stdin();
    for line in stdin.lock().lines() {
        let line = line.expect("read line");
        if line.trim().is_empty() {
            continue;
        }
        let req: Req = serde_json::from_str(&line).expect("parse req");
        let tx: Transaction = deserialize_hex(&req.tx_hex).expect("decode tx");
        let prevouts: Vec<TxOut> = req
            .prevouts
            .iter()
            .map(|p| {
                let spk = ScriptBuf::from_hex(&p.script_pubkey_hex).expect("decode spk");
                TxOut {
                    value: Amount::from_sat(p.value_sat),
                    script_pubkey: spk,
                }
            })
            .collect();
        match verify_p2mr_input(&tx, req.input_index, &prevouts) {
            Ok(spend) => {
                println!(
                    "{}",
                    json!({
                        "accepted": true,
                        "error": null,
                        "leaf_version": format!("{:?}", spend.leaf.leaf_version()),
                        "signed_count": spend.signed.iter().filter(|s| **s).count(),
                        "shrincs_sigs": spend.shrincs_signatures.len(),
                    })
                );
            }
            Err(e) => {
                println!(
                    "{}",
                    json!({
                        "accepted": false,
                        "error": err_name(&e),
                        "display": format!("{e}"),
                    })
                );
            }
        }
    }
}
