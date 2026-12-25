// What the yuvadm implementation does with an 82-byte secret key that names a balanced tree
// of depth 40: stateless signing, stateful signing and key generation. Deterministic.
use shrincs::{keygen, keygen_with_max_balanced_depth, pubkey_from_seckey, sign, verify, TreeStructure, DEFAULT_MAX_BALANCED_DEPTH};
use std::time::Instant;

fn main() {
    let mut seed = [0u8; 48];
    for (i, b) in seed.iter_mut().enumerate() { *b = (i as u8).wrapping_mul(7).wrapping_add(3); }
    let mut fail = 0;
    let mut chk = |ok: bool, what: &str| { println!("  {} {}", if ok { "ok  " } else { "FAIL" }, what); if !ok { fail += 1; } };
    println!("DEFAULT_MAX_BALANCED_DEPTH = {}", DEFAULT_MAX_BALANCED_DEPTH);

    // an honest key of balanced depth 3
    let kp = keygen(&seed, TreeStructure::Balanced { depth: 3 }).expect("keygen depth 3");
    let msg = b"recover";
    let t = Instant::now();
    let sig = sign(msg, b"", &kp.secret, None, None).expect("stateless sign");
    println!("depth 3, stateless: {} bytes in {:?}", sig.len(), t.elapsed());
    chk(sig.is_stateless() && verify(msg, sig.as_bytes(), b"", &kp.public), "honest stateless signature verifies");

    // the same seed material and sl_root, but the structure bytes say balanced depth 40 and the
    // sf_root field holds 16 arbitrary bytes (the true root would take 2^40 leaf generations)
    for depth in [40u8, 64] {
        let mut sk = kp.secret;
        sk[64] = 1; sk[65] = depth;
        for (i, b) in sk[66..82].iter_mut().enumerate() { *b = 0xa0 + i as u8; }
        let pk = pubkey_from_seckey(&sk);
        let t = Instant::now();
        let r = sign(msg, b"", &sk, None, None);
        let el = t.elapsed();
        let ok = match &r { Ok(s) => s.is_stateless() && verify(msg, s.as_bytes(), b"", &pk), Err(_) => false };
        println!("depth {}, stateless sign from the 82 bytes: ok {} in {:?}", depth, r.is_ok(), el);
        chk(ok, "stateless signature from the stored roots verifies under the stored public fields");
        let r2 = sign(msg, b"", &sk, Some(0), None);
        println!("depth {}, stateful sign with counter 0: {:?}", depth, r2.as_ref().map(|s| s.len()).map_err(|e| format!("{}", e)));
        chk(r2.is_err(), "stateful signing is refused by the work limit");
        let r3 = keygen(&seed, TreeStructure::Balanced { depth });
        println!("depth {}, keygen with the default limit: {:?}", depth, r3.as_ref().map(|_| "keypair").map_err(|e| format!("{}", e)));
        chk(r3.is_err(), "key generation, the only way to recompute sf_root, is refused by the default limit");
    }
    let r4 = keygen_with_max_balanced_depth(&seed, TreeStructure::Balanced { depth: 12 }, 12);
    chk(r4.is_ok(), "key generation above the default limit runs when the caller raises the limit (depth 12)");
    println!("FAILED CHECKS: {}", fail);
    std::process::exit(if fail == 0 { 0 } else { 1 });
}
