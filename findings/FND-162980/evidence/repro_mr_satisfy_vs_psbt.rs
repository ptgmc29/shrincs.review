// Clean-room integration test reproducing witness divergence between
// Descriptor::satisfy and PsbtExt::finalize_mut on mr() descriptors in
// shrincsnet/rust-miniscript-dev at commit 5365f5e14b8cd98ed564e226441faf93ed03565c.
//
// Run by placing in `tests/` of a clean checkout of rust-miniscript-dev@5365f5e1
// and executing:
//   cargo test --test repro_mr_satisfy_vs_psbt -- --nocapture

use std::str::FromStr;

use bitcoin::absolute::LockTime;
use bitcoin::hashes::Hash;
use bitcoin::psbt::Psbt;
use bitcoin::secp256k1::Secp256k1;
use bitcoin::transaction::Version;
use bitcoin::{Amount, OutPoint, ScriptBuf, Sequence, Transaction, TxIn, TxOut, Witness};
use miniscript::psbt::{PsbtExt, PsbtInputSatisfier};
use miniscript::{Descriptor, DescriptorPublicKey};

fn to_hex(bytes: &[u8]) -> String {
    bytes.iter().map(|b| format!("{:02x}", b)).collect()
}

fn hex_repeat(byte: u8, len: usize) -> String {
    format!("{:02x}", byte).repeat(len)
}

fn shrincs_key(tag: u8) -> String {
    format!("shrincs({})", hex_repeat(tag, 48))
}

fn p521_key(tag: u8) -> String {
    format!("p521(00{})", hex_repeat(tag, 65))
}

fn build_psbt_and_compare(
    desc_str: &str,
    leaf_sigs: &[(usize, Vec<(usize, Vec<u8>)>)],
) -> (Witness, Witness, Vec<([u8; 32], Vec<u8>)>) {
    let desc: Descriptor<DescriptorPublicKey> = Descriptor::from_str(desc_str).unwrap();
    let mr = match &desc {
        Descriptor::Mr(mr) => mr,
        _ => panic!("expected mr"),
    };
    let definite = desc.at_derivation_index(0).unwrap();
    let spk = definite.script_pubkey();

    let unsigned_tx = Transaction {
        version: Version::TWO,
        lock_time: LockTime::ZERO,
        input: vec![TxIn {
            previous_output: OutPoint::null(),
            script_sig: ScriptBuf::new(),
            sequence: Sequence::ENABLE_RBF_NO_LOCKTIME,
            witness: Witness::default(),
        }],
        output: vec![TxOut {
            value: Amount::from_sat(10_000),
            script_pubkey: ScriptBuf::new(),
        }],
    };
    let mut psbt = Psbt::from_unsigned_tx(unsigned_tx.clone()).unwrap();
    psbt.inputs[0].witness_utxo = Some(TxOut {
        value: Amount::from_sat(20_000),
        script_pubkey: spk,
    });
    let secp = Secp256k1::new();
    psbt.update_input_with_descriptor(0, &definite).unwrap();

    let leaves = mr.leaves();
    let meta = leaves
        .iter()
        .map(|info| (info.leaf_hash.to_byte_array(), info.control_block.clone()))
        .collect();

    for (leaf_idx, sigs) in leaf_sigs {
        let info = &leaves[*leaf_idx];
        for (key_idx, sig) in sigs {
            let key = &info.leaf.keys()[*key_idx];
            psbt.inputs[0]
                .proprietary
                .insert(key.psbt_sig_key(&info.leaf_hash), sig.clone());
        }
    }

    // Path 1: Descriptor::satisfy using PsbtInputSatisfier
    let mut txin = unsigned_tx.input[0].clone();
    {
        let sat = PsbtInputSatisfier::new(&psbt, 0);
        definite.satisfy(&mut txin, sat).unwrap();
    }
    let desc_wit = txin.witness;

    // Path 2: PsbtExt::finalize_mut on the exact same PSBT
    let mut psbt_final = psbt.clone();
    psbt_final.finalize_mut(&secp).unwrap();
    let psbt_wit = psbt_final.inputs[0].final_script_witness.clone().unwrap();

    (desc_wit, psbt_wit, meta)
}

#[test]
fn repro_same_version_and_cross_version_divergence() {
    // Case 1: Symmetric 2-leaf 0xc2 SHRINCS where leaf_hash(0) < leaf_hash(1) -> cb(1) < cb(0)
    let desc_shrincs = format!("mr({{pk_mr({}),pk_mr({})}})", shrincs_key(1), shrincs_key(6));
    let (w_desc, w_psbt, meta) = build_psbt_and_compare(
        &desc_shrincs,
        &[(0, vec![(0, vec![0xAAu8; 541])]), (1, vec![(0, vec![0xBBu8; 541])])],
    );
    assert!(meta[1].1 < meta[0].1);
    assert_ne!(w_desc, w_psbt);
    assert_eq!(w_desc[0][0], 0xAA);
    assert_eq!(w_psbt[0][0], 0xBB);
    assert_eq!(&w_desc[2], meta[0].1.as_slice());
    assert_eq!(&w_psbt[2], meta[1].1.as_slice());
    assert_eq!(w_desc.size(), 631);
    assert_eq!(w_psbt.size(), 631);
    println!("Case 1 PASS: leaf0={} leaf1={}", to_hex(&meta[0].0), to_hex(&meta[1].0));

    // Case 2: Symmetric 2-leaf 0xc4 P-521 where leaf_hash(0) < leaf_hash(1) -> cb(1) < cb(0)
    let desc_p521 = format!("mr({{pk_mr({}),pk_mr({})}})", p521_key(1), p521_key(2));
    let (pw_desc, pw_psbt, pmeta) = build_psbt_and_compare(
        &desc_p521,
        &[(0, vec![(0, vec![0x11u8; 132])]), (1, vec![(0, vec![0x22u8; 132])])],
    );
    assert!(pmeta[1].1 < pmeta[0].1);
    assert_ne!(pw_desc, pw_psbt);
    assert_eq!(pw_desc[0][0], 0x11);
    assert_eq!(pw_psbt[0][0], 0x22);
    assert_eq!(pw_desc.size(), 237);
    assert_eq!(pw_psbt.size(), 237);
    println!("Case 2 PASS: leaf0={} leaf1={}", to_hex(&pmeta[0].0), to_hex(&pmeta[1].0));

    // Case 3: Cross-version tie (left=0xc4 3-of-3 P-521, right=0xc2 SHRINCS 551 B)
    // Both have witness_size = 636 and serialized Witness::size() = 641 bytes.
    let desc_cross = format!(
        "mr({{multi_mr(3,{},{},{}),pk_mr({})}})",
        p521_key(1),
        p521_key(2),
        p521_key(3),
        shrincs_key(1)
    );
    let ecc_sig = vec![0xE4u8; 132];
    let (cw_desc, cw_psbt, cmeta) = build_psbt_and_compare(
        &desc_cross,
        &[
            (0, vec![(0, ecc_sig.clone()), (1, ecc_sig.clone()), (2, ecc_sig)]),
            (1, vec![(0, vec![0xC2u8; 551])]),
        ],
    );
    assert_eq!(cmeta[0].1[0], 0xc5);
    assert_eq!(cmeta[1].1[0], 0xc3);
    assert_eq!(cw_desc.last().unwrap()[0] & 0xfe, 0xc4);
    assert_eq!(cw_psbt.last().unwrap()[0] & 0xfe, 0xc2);
    assert_eq!(cw_desc.size(), 641);
    assert_eq!(cw_psbt.size(), 641);
    assert_ne!(cw_desc, cw_psbt);
    println!("Case 3 PASS: Descriptor::satisfy=0xc4, PSBT finalize_mut=0xc2 (both 641 B)");
}
