//! Standalone integration test for shrincsnet/bdk-dev @ 88a2202a87c4cce92db474c5c0c4997ada2d4cab.
//! Place at tests/repro_foreign_legacy_only_witness_utxo.rs and run:
//!   cargo test --test repro_foreign_legacy_only_witness_utxo -- --nocapture

use bdk_wallet::bitcoin::hashes::Hash as _;
use bdk_wallet::bitcoin::{
    Amount, FeeRate, OutPoint, Psbt, ScriptBuf, ScriptHash, TxOut, Txid, Weight, psbt,
};
use bdk_wallet::p2mr::{self, p521};
use bdk_wallet::shrincs::{KeyState, MemoryStateStore, ShrincsSigner, StateStore, Structure};
use bdk_wallet::test_utils::*;
use miniscript::descriptor::KeyMapWrapper;

mod common;
use common::keymap_from_descriptor;

#[test]
fn repro_only_witness_utxo_bypasses_non_witness_utxo_for_foreign_legacy() {
    // 1. Funded P2MR wallet (Alice, stateful SHRINCS) and funded legacy P2PKH wallet (Bob).
    let seed = [0x11u8; 48];
    let mut alice_signer =
        ShrincsSigner::generate(&seed, Structure::unbalanced(8), MemoryStateStore::new()).unwrap();
    let alice_pk = alice_signer.public_key();
    let p521_pk = p521::SecretKey::from_seed(b"repro-f1").public_key();
    let desc = p2mr::pqc_and_ecc_descriptor(&alice_pk, &p521_pk);
    let (mut alice_p2mr, _) = get_funded_wallet_single(&desc);

    let (mut bob_pkh, bob_txid) = get_funded_wallet_single(get_test_pkh());
    let bob_utxo = bob_pkh.list_unspent().next().expect("bob has UTXO");
    assert_eq!(bob_utxo.outpoint.txid, bob_txid);
    assert!(bob_utxo.txout.script_pubkey.is_p2pkh());
    assert!(!bob_utxo.txout.script_pubkey.is_witness_program());

    let dest = ScriptBuf::from_hex("0014c692ecf13534982a9a2834565cbd37add8027140").unwrap();

    // 2. Contrast: local legacy P2PKH wallet with only_witness_utxo() STILL populates
    //    non_witness_utxo (Wallet::get_psbt_input L2068: !desc.is_witness() || !only_witness_utxo).
    let bob_local_psbt = {
        let mut b = bob_pkh.build_tx();
        b.only_witness_utxo()
            .add_recipient(dest.clone(), Amount::from_sat(10_000))
            .fee_rate(FeeRate::from_sat_per_vb_u32(2));
        b.finish().expect("local legacy build succeeds")
    };
    assert!(bob_local_psbt.inputs[0].non_witness_utxo.is_some());
    assert!(bob_local_psbt.inputs[0].witness_utxo.is_none());
    println!(
        "[CONTRAST local P2PKH + only_witness_utxo()] non_witness_utxo={} witness_utxo={}",
        bob_local_psbt.inputs[0].non_witness_utxo.is_some(),
        bob_local_psbt.inputs[0].witness_utxo.is_some(),
    );

    // 3. Foreign legacy P2PKH psbt::Input carrying ONLY witness_utxo (non_witness_utxo = None).
    let mut bob_foreign_input = bob_pkh
        .get_psbt_input(bob_utxo.clone(), None, false)
        .unwrap();
    bob_foreign_input.non_witness_utxo = None;
    bob_foreign_input.witness_utxo = Some(bob_utxo.txout.clone());

    // 4. Without only_witness_utxo(): complete_transaction rejects with MissingNonWitnessUtxo.
    let err = {
        let mut b = alice_p2mr.build_tx();
        b.add_foreign_utxo(bob_utxo.outpoint, bob_foreign_input.clone(), Weight::from_wu(592))
            .unwrap();
        b.add_recipient(dest.clone(), Amount::from_sat(60_000))
            .fee_rate(FeeRate::from_sat_per_vb_u32(2));
        b.finish().unwrap_err()
    };
    assert!(matches!(
        err,
        bdk_wallet::error::CreateTxError::MissingNonWitnessUtxo(op) if op == bob_utxo.outpoint
    ));
    println!("[WITHOUT only_witness_utxo()] rejected cleanly: {err:?}");

    // 5. With only_witness_utxo(): BUG -- complete_transaction (src/wallet/mod.rs:2013-2019)
    //    waives MissingNonWitnessUtxo without checking if the foreign script_pubkey is SegWit,
    //    emitting a BIP 174-invalid PSBT carrying only witness_utxo on a legacy P2PKH input.
    let mut psbt = {
        let mut b = alice_p2mr.build_tx();
        b.add_foreign_utxo(bob_utxo.outpoint, bob_foreign_input, Weight::from_wu(592))
            .unwrap();
        b.only_witness_utxo()
            .add_recipient(dest.clone(), Amount::from_sat(60_000))
            .fee_rate(FeeRate::from_sat_per_vb_u32(2));
        b.finish()
            .expect("BUG: succeeds for foreign legacy P2PKH with non_witness_utxo=None")
    };

    let foreign_idx = psbt
        .unsigned_tx
        .input
        .iter()
        .position(|txin| txin.previous_output == bob_utxo.outpoint)
        .expect("foreign input present");
    let emitted = &psbt.inputs[foreign_idx];
    assert!(emitted.non_witness_utxo.is_none());
    assert!(emitted.witness_utxo.as_ref().unwrap().script_pubkey.is_p2pkh());
    let _roundtrip = Psbt::deserialize(&psbt.serialize()).unwrap();
    println!(
        "[WITH only_witness_utxo()] emitted foreign input[{foreign_idx}]: is_p2pkh=true non_witness_utxo={} witness_utxo={:?}",
        emitted.non_witness_utxo.is_some(),
        emitted.witness_utxo.as_ref().map(|t| t.value),
    );

    // 6. Alice signs her P2MR input -> irreversibly consumes stateful SHRINCS counter 0 -> 1.
    assert_eq!(
        alice_signer.store().unwrap().state(&alice_pk).unwrap(),
        Some(KeyState::Next(0))
    );
    let signed_pqc = p2mr::sign_pqc(&mut psbt, &mut alice_signer, None, None).unwrap();
    assert_eq!(signed_pqc.len(), 1);
    assert_eq!(
        alice_signer.store().unwrap().state(&alice_pk).unwrap(),
        Some(KeyState::Next(1))
    );
    println!(
        "[ALICE P2MR SIGN] consumed stateful SHRINCS counter 0 -> 1 (signed={:?})",
        signed_pqc[0].shrincs
    );

    // 7. BIP 174 / CVE-2020-14199 fee-inflation hazard: rust-bitcoin Psbt::sign signs Bob's
    //    legacy input despite non_witness_utxo=None and produces an IDENTICAL ECDSA signature
    //    even when witness_utxo.value is falsified (10_000 sat vs real 50_000 sat).
    let bob_signer = KeyMapWrapper::from(keymap_from_descriptor(&bob_pkh, get_test_pkh()));
    let _ = psbt.sign(&bob_signer, bob_pkh.secp_ctx());
    assert_eq!(psbt.inputs[foreign_idx].partial_sigs.len(), 1);
    let sig_real = psbt.inputs[foreign_idx]
        .partial_sigs
        .values()
        .next()
        .unwrap()
        .clone();

    let mut lied_psbt = psbt.clone();
    lied_psbt.inputs[foreign_idx].partial_sigs.clear();
    lied_psbt.inputs[foreign_idx]
        .witness_utxo
        .as_mut()
        .unwrap()
        .value = Amount::from_sat(10_000);
    let _ = lied_psbt.sign(&bob_signer, bob_pkh.secp_ctx());
    let sig_lied = lied_psbt.inputs[foreign_idx]
        .partial_sigs
        .values()
        .next()
        .unwrap()
        .clone();
    assert_eq!(sig_real, sig_lied);
    println!(
        "[CVE-2020-14199 HAZARD] Bob signed legacy input[{foreign_idx}] without non_witness_utxo; identical ECDSA sig on falsified witness_utxo.value (10_000 vs 50_000 SAT): equal={}",
        sig_real == sig_lied
    );

    let _ = bob_pkh.finalize_psbt(&mut psbt);
    assert!(psbt.inputs[foreign_idx].final_script_sig.is_some());
    println!(
        "[FINALIZE] bob_pkh.finalize_psbt set input[{foreign_idx}].final_script_sig=true"
    );

    // 8. Non-SegWit foreign P2SH input is also silently accepted without non_witness_utxo.
    let p2sh_spk = ScriptBuf::new_p2sh(&ScriptHash::hash(b"non-segwit-p2sh-redeem"));
    let p2sh_op = OutPoint::new(Txid::hash(b"foreign-p2sh-tx"), 0);
    let p2sh_in = psbt::Input {
        witness_utxo: Some(TxOut {
            value: Amount::from_sat(100_000),
            script_pubkey: p2sh_spk,
        }),
        non_witness_utxo: None,
        ..Default::default()
    };
    let psbt_p2sh = {
        let mut b = alice_p2mr.build_tx();
        b.add_foreign_utxo(p2sh_op, p2sh_in, Weight::from_wu(800))
            .unwrap();
        b.only_witness_utxo()
            .add_recipient(dest, Amount::from_sat(60_000))
            .fee_rate(FeeRate::from_sat_per_vb_u32(2));
        b.finish()
            .expect("BUG: also succeeds for foreign non-SegWit P2SH")
    };
    let p2sh_idx = psbt_p2sh
        .unsigned_tx
        .input
        .iter()
        .position(|txin| txin.previous_output == p2sh_op)
        .unwrap();
    assert!(psbt_p2sh.inputs[p2sh_idx].non_witness_utxo.is_none());
    assert!(
        psbt_p2sh.inputs[p2sh_idx]
            .witness_utxo
            .as_ref()
            .unwrap()
            .script_pubkey
            .is_p2sh()
    );
    println!(
        "[WITH only_witness_utxo()] foreign non-SegWit P2SH input[{p2sh_idx}] also emitted with non_witness_utxo=false"
    );
}
