//! Paired-control stack-residue reproducer for bdk_shrincs WOTS-TW and WOTS+C
//! chain-start secrets (`crates/shrincs/src/wots.rs` & `crates/shrincs/src/hash.rs`)
//! at shrincsnet/bdk-dev commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab.

use std::hint::black_box;
use std::mem::MaybeUninit;

use bdk_shrincs::internals::{
    wots_c_pubkey_gen, wots_c_sign, wots_tw_message_to_indexes, wots_tw_pubkey_gen, wots_tw_sign,
    Adrs, Hasher, Node, WOTS_C_CHAIN_COUNT, WOTS_TW_CHAIN_COUNT,
};

const STACK_WINDOW: usize = 8192;

#[inline(never)]
fn poison_stack() {
    let mut buf = [0xAAu8; STACK_WINDOW];
    black_box(&mut buf);
}

#[inline(never)]
fn noop_control(h: &Hasher, sk_seed: &Node, msg: &Node) -> Node {
    let _ = black_box((h.pk_seed(), sk_seed, msg));
    [0u8; 16]
}

#[inline(never)]
fn call_wots_tw_pubkey_gen(h: &Hasher, sk_seed: &Node, layer: u8, tree: u64, keypair: u32) -> Node {
    black_box(wots_tw_pubkey_gen(
        black_box(h),
        black_box(sk_seed),
        black_box(layer),
        black_box(tree),
        black_box(keypair),
    ))
}

#[inline(never)]
fn call_wots_tw_sign(
    h: &Hasher,
    msg: &Node,
    sk_seed: &Node,
    layer: u8,
    tree: u64,
    keypair: u32,
    out: &mut Vec<u8>,
) {
    wots_tw_sign(
        black_box(h),
        black_box(msg),
        black_box(sk_seed),
        black_box(layer),
        black_box(tree),
        black_box(keypair),
        black_box(out),
    );
}

#[inline(never)]
fn call_wots_c_pubkey_gen(h: &Hasher, sk_seed: &Node) -> Node {
    black_box(wots_c_pubkey_gen(
        black_box(h),
        black_box(sk_seed),
        black_box(254),
        black_box(1),
        black_box(false),
        black_box(1),
    ))
}

#[inline(never)]
fn call_wots_c_sign(h: &Hasher, digest: &[u8; 32], sk_seed: &Node, out: &mut Vec<u8>) {
    let res = wots_c_sign(
        black_box(h),
        black_box(digest),
        black_box(sk_seed),
        black_box(254),
        black_box(1),
        black_box(false),
        black_box(1),
        black_box(out),
    );
    assert!(res.is_some());
}

#[inline(never)]
fn capture_stack_into(dst: &mut [u8]) {
    let buf = MaybeUninit::<[u8; STACK_WINDOW]>::uninit();
    let base = buf.as_ptr() as *const u8;
    for (i, slot) in dst.iter_mut().take(STACK_WINDOW).enumerate() {
        // SAFETY: Test-only volatile read of our own thread's vacated stack frame bytes.
        *slot = unsafe { core::ptr::read_volatile(base.add(i)) };
    }
}

fn find_hits(snapshot: &[u8], targets: &[(usize, Node)]) -> Vec<(usize, usize)> {
    let mut hits = Vec::new();
    for &(idx, secret) in targets {
        let count = snapshot.windows(16).filter(|w| *w == secret).count();
        if count > 0 {
            hits.push((idx, count));
        }
    }
    hits
}

fn precompute_wots_tw_secrets(
    h: &Hasher,
    sk_seed: &Node,
    layer: u8,
    tree: u64,
    keypair: u32,
) -> Vec<(usize, Node)> {
    (0..WOTS_TW_CHAIN_COUNT)
        .map(|i| (i, h.prf(sk_seed, &Adrs::wots_tw_prf(layer, tree, keypair, i as u32))))
        .collect()
}

fn precompute_wots_tw_chain_steps(
    h: &Hasher,
    sk_seed: &Node,
    layer: u8,
    tree: u64,
    keypair: u32,
    chain_idx: usize,
) -> Vec<(usize, Node)> {
    let mut node = h.prf(sk_seed, &Adrs::wots_tw_prf(layer, tree, keypair, chain_idx as u32));
    let mut adrs = Adrs::wots_tw_hash(layer, tree, keypair, chain_idx as u32, 0);
    let mut out = vec![(0, node)];
    for step in 0..15u32 {
        adrs.set_word3(step);
        node = h.th(&adrs, &node);
        out.push(((step + 1) as usize, node));
    }
    out
}

fn precompute_wots_c_secrets(h: &Hasher, sk_seed: &Node) -> Vec<(usize, Node)> {
    (0..WOTS_C_CHAIN_COUNT)
        .map(|i| (i, h.prf(sk_seed, &Adrs::wots_c_prf(254, 1, false, 1, i as u32))))
        .collect()
}

#[test]
fn repro_wots_chain_start_secret_stack_residue() {
    let sk_seed: Node = [
        0x11, 0x22, 0x33, 0x44, 0x55, 0x66, 0x77, 0x88,
        0x99, 0xAA, 0xBB, 0xCC, 0xDD, 0xEE, 0xFF, 0x01,
    ];
    let pk_seed: Node = [
        0x21, 0x22, 0x23, 0x24, 0x25, 0x26, 0x27, 0x28,
        0x29, 0x2A, 0x2B, 0x2C, 0x2D, 0x2E, 0x2F, 0x30,
    ];
    let h = Hasher::new(&pk_seed);
    let layer = 0u8;
    let tree = 42u64;
    let keypair = 7u32;

    // Message A: checksum = 321 (0x141), index[34] = 1 (all 35 indexes >= 1).
    let mut msg_idx1: Node = [0x55u8; 16];
    msg_idx1[15] = 0x54;
    let idx_a = wots_tw_message_to_indexes(&msg_idx1);
    assert_eq!(idx_a[34], 1);
    assert!(idx_a.iter().all(|&d| d >= 1));

    // Message B: checksum = 320 (0x140), index[34] = 0 (chain_iter runs 0 iterations on chain 34).
    let msg_idx0: Node = [0x55u8; 16];
    let idx_b = wots_tw_message_to_indexes(&msg_idx0);
    assert_eq!(idx_b[34], 0);

    // Message C: checksum = 325 (0x145), index[34] = 5.
    let mut msg_idx5: Node = [0x55u8; 16];
    msg_idx5[15] = 0x50;
    let idx_c = wots_tw_message_to_indexes(&msg_idx5);
    assert_eq!(idx_c[34], 5);

    let tw_secrets = precompute_wots_tw_secrets(&h, &sk_seed, layer, tree, keypair);
    let tw_chain34_steps = precompute_wots_tw_chain_steps(&h, &sk_seed, layer, tree, keypair, 34);
    let c_secrets = precompute_wots_c_secrets(&h, &sk_seed);
    let seed_only = vec![(0usize, sk_seed)];
    let mut snapshot = vec![0u8; STACK_WINDOW];

    // 1. Paired control (target call omitted)
    poison_stack();
    let _ = noop_control(&h, &sk_seed, &msg_idx1);
    capture_stack_into(&mut snapshot);
    assert!(find_hits(&snapshot, &tw_secrets).is_empty());
    assert!(find_hits(&snapshot, &tw_chain34_steps).is_empty());
    assert!(find_hits(&snapshot, &c_secrets).is_empty());
    assert!(find_hits(&snapshot, &seed_only).is_empty());
    println!("[PASS] Paired control: 0 hits across all secret targets");

    // 2. wots_tw_pubkey_gen
    poison_stack();
    let pk = call_wots_tw_pubkey_gen(&h, &sk_seed, layer, tree, keypair);
    capture_stack_into(&mut snapshot);
    let tw_pk_sk = find_hits(&snapshot, &tw_secrets);
    let tw_pk_steps = find_hits(&snapshot, &tw_chain34_steps);
    println!("[wots_tw_pubkey_gen] pk={:02x?} sk_hits={tw_pk_sk:?} chain34_step_hits={tw_pk_steps:?}", &pk[..4]);

    // 3. wots_tw_sign (index[34] == 1): sk_34 is NOT in signature output, yet persists on stack in BOTH Debug and Release.
    let mut sig_a = Vec::with_capacity(560);
    poison_stack();
    call_wots_tw_sign(&h, &msg_idx1, &sk_seed, layer, tree, keypair, &mut sig_a);
    capture_stack_into(&mut snapshot);
    let tw_sign1_sk = find_hits(&snapshot, &tw_secrets);
    let tw_sign1_steps = find_hits(&snapshot, &tw_chain34_steps);
    println!("[wots_tw_sign idx34=1] sk_hits={tw_sign1_sk:?} chain34_step_hits={tw_sign1_steps:?}");
    assert!(!sig_a.windows(16).any(|w| w == tw_secrets[34].1));
    assert!(tw_sign1_sk.iter().any(|&(idx, _)| idx == 34));

    // 4. wots_tw_sign (index[34] == 5): strict pre-signature chain state (< step 5) persists on stack in BOTH Debug and Release.
    let mut sig_c = Vec::with_capacity(560);
    poison_stack();
    call_wots_tw_sign(&h, &msg_idx5, &sk_seed, layer, tree, keypair, &mut sig_c);
    capture_stack_into(&mut snapshot);
    let tw_sign5_sk = find_hits(&snapshot, &tw_secrets);
    let tw_sign5_steps = find_hits(&snapshot, &tw_chain34_steps);
    println!("[wots_tw_sign idx34=5] sk_hits={tw_sign5_sk:?} chain34_step_hits={tw_sign5_steps:?}");
    assert!(!sig_c.windows(16).any(|w| w == tw_chain34_steps[4].1));
    assert!(tw_sign5_steps.iter().any(|&(step, _)| step < 5));

    // 5. wots_tw_sign (index[34] == 0): in Release, Hasher::prf leaves sk_seed verbatim in HashEngine stack buffer.
    let mut sig_b = Vec::with_capacity(560);
    poison_stack();
    call_wots_tw_sign(&h, &msg_idx0, &sk_seed, layer, tree, keypair, &mut sig_b);
    capture_stack_into(&mut snapshot);
    let tw_sign0_seed = find_hits(&snapshot, &seed_only);
    println!("[wots_tw_sign idx34=0] sk_seed_hits={tw_sign0_seed:?}");

    // 6. wots_c_pubkey_gen & wots_c_sign
    poison_stack();
    let cpk = call_wots_c_pubkey_gen(&h, &sk_seed);
    capture_stack_into(&mut snapshot);
    let c_pk_sk = find_hits(&snapshot, &c_secrets);
    println!("[wots_c_pubkey_gen] pk={:02x?} sk_hits={c_pk_sk:?}", &cpk[..4]);

    let digest = [0x42u8; 32];
    let mut c_sig = Vec::with_capacity(514);
    poison_stack();
    call_wots_c_sign(&h, &digest, &sk_seed, &mut c_sig);
    capture_stack_into(&mut snapshot);
    let c_sign_sk = find_hits(&snapshot, &c_secrets);
    println!("[wots_c_sign] sk_hits={c_sign_sk:?}");

    #[cfg(debug_assertions)]
    {
        assert!(tw_pk_sk.iter().any(|&(idx, _)| idx == 34));
        assert!(c_pk_sk.iter().any(|&(idx, _)| idx == 31));
        assert!(c_sign_sk.iter().any(|&(idx, _)| idx == 31));
    }
    #[cfg(not(debug_assertions))]
    {
        assert!(tw_sign0_seed.iter().any(|&(_, count)| count >= 1));
    }
}
