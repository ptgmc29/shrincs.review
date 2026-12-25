// SPDX-License-Identifier: MIT
// Reproducible Rust constant probe for PIN-R4-net-wallet (shrincsnet/bdk-dev @ 88a2202a).
// Run against crates/shrincs (bdk_shrincs 0.1.0, rustc 1.85+) to print all public exports.
use bdk_shrincs::*;

fn main() {
    println!("{{");
    println!("  \"PUBLIC_KEY_SIZE\": {},", PUBLIC_KEY_SIZE);
    println!("  \"SECRET_KEY_SIZE\": {},", SECRET_KEY_SIZE);
    println!("  \"SEED_SIZE\": {},", SEED_SIZE);
    println!("  \"STATELESS_SIGNATURE_SIZE\": {},", STATELESS_SIGNATURE_SIZE);
    println!("  \"STATEFUL_SIGNATURE_SIZE_MIN\": {},", STATEFUL_SIGNATURE_SIZE_MIN);
    println!("  \"STATEFUL_SIGNATURE_SIZE_MAX\": {},", STATEFUL_SIGNATURE_SIZE_MAX);
    println!("  \"MAX_SIGNATURE_SIZE\": {},", MAX_SIGNATURE_SIZE);
    println!("  \"FXMSS_HEIGHT\": {},", FXMSS_HEIGHT);
    println!("  \"BXMSS_MAX_DEPTH\": {},", BXMSS_MAX_DEPTH);
    println!("  \"MAX_CONTEXT_SIZE\": {}", MAX_CONTEXT_SIZE);
    println!("}}");
}
