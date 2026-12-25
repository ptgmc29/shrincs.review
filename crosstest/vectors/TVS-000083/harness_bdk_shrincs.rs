//! TASK-045388 wallet driver (MIT): bdk_shrincs at PIN-R4-net-wallet (shrincsnet/bdk-dev 88a2202a).
//!
//! Reads vectors.tsv on stdin (id op seed sf_structure msg ctx pubkey sig, hex, '-' = empty) and prints per row:
//!   id <TAB> valid <TAB> sig_match <TAB> pk_match
//! valid: 1/0 from bdk_shrincs::verify on the row's signature; K = PublicKey::from_slice refused the key;
//! P = panic; E = bad input. For op shrincs_sign_verify it also runs keygen(seed, structure) and
//! sign(msg, ctx, sk, None, None) (stateless, deterministic) and reports whether the public key and the
//! signature bytes equal the row's (1/0; '-' for verify-only rows; G = keygen error, S = sign error).
use std::collections::HashMap;
use std::io::{self, BufRead, Write};
use std::panic::{self, AssertUnwindSafe};

use bdk_shrincs::{keygen, sign, verify, PublicKey, SecretKey, Structure};

fn unhex(s: &str) -> Option<Vec<u8>> {
    if s == "-" {
        return Some(Vec::new());
    }
    if s.len() % 2 != 0 {
        return None;
    }
    (0..s.len())
        .step_by(2)
        .map(|i| u8::from_str_radix(s.get(i..i + 2)?, 16).ok())
        .collect()
}

fn b(x: bool) -> &'static str {
    if x {
        "1"
    } else {
        "0"
    }
}

fn run_row(f: &[&str], keys: &mut HashMap<(Vec<u8>, Vec<u8>), Result<(SecretKey, PublicKey), String>>) -> String {
    let (Some(seed), Some(sf), Some(msg), Some(ctx), Some(pk), Some(sig)) =
        (unhex(f[2]), unhex(f[3]), unhex(f[4]), unhex(f[5]), unhex(f[6]), unhex(f[7]))
    else {
        return "E\t-\t-".into();
    };
    let valid = match PublicKey::from_slice(&pk) {
        Ok(p) => b(verify(&msg, &sig, &ctx, &p)).to_string(),
        Err(_) => "K".to_string(),
    };
    if f[1] != "shrincs_sign_verify" {
        return format!("{valid}\t-\t-");
    }
    let entry = keys.entry((seed.clone(), sf.clone())).or_insert_with(|| {
        let seed: [u8; 48] = seed.as_slice().try_into().map_err(|_| "seed length".to_string())?;
        let sf: [u8; 2] = sf.as_slice().try_into().map_err(|_| "sf_structure length".to_string())?;
        let structure = Structure::from_bytes(sf).map_err(|e| format!("{e:?}"))?;
        keygen(&seed, structure).map_err(|e| format!("{e:?}"))
    });
    let (sk, own_pk) = match entry {
        Ok((sk, own_pk)) => (sk, own_pk),
        Err(_) => return format!("{valid}\tG\tG"),
    };
    let pk_match = b(own_pk.as_bytes().as_slice() == pk.as_slice());
    let sig_match = match sign(&msg, &ctx, sk, None, None) {
        Ok(own) => b(own == sig),
        Err(_) => "S",
    };
    format!("{valid}\t{sig_match}\t{pk_match}")
}

fn main() {
    panic::set_hook(Box::new(|_| {})); // a panic is reported as P on its row
    let mut keys = HashMap::new();
    let stdin = io::stdin();
    let mut out = io::stdout().lock();
    for line in stdin.lock().lines() {
        let line = line.expect("stdin");
        let line = line.trim_end_matches('\r');
        if line.is_empty() {
            continue;
        }
        let f: Vec<&str> = line.split('\t').collect();
        let id = f.first().copied().unwrap_or("?");
        let res = if f.len() != 8 {
            "E\t-\t-".to_string()
        } else {
            panic::catch_unwind(AssertUnwindSafe(|| run_row(&f, &mut keys))).unwrap_or_else(|_| "P\tP\tP".into())
        };
        writeln!(out, "{id}\t{res}").expect("stdout");
        out.flush().expect("stdout");
    }
}
