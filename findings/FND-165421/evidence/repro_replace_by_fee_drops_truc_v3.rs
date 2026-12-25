#![cfg(all(bdk_wallet_unstable, feature = "bdk-tx"))]

use std::sync::Arc;

use bdk_chain::{BlockId, ConfirmationBlockTime};
use bdk_wallet::bitcoin::hashes::Hash;
use bdk_wallet::bitcoin::{
    Amount, FeeRate, Network, OutPoint, ScriptBuf, Sequence, Transaction, TxIn, TxOut, absolute,
    transaction,
};
use bdk_wallet::test_utils::*;
use bdk_wallet::{KeychainKind, PsbtParams, Wallet};

#[test]
fn repro_finding2_replace_by_fee_drops_truc_v3_version() {
    let (desc, change_desc) = get_test_tr_single_sig_xprv_and_change_desc();
    let mut wallet = Wallet::create(desc, change_desc)
        .network(Network::Regtest)
        .create_wallet_no_persist()
        .unwrap();

    let anchor = ConfirmationBlockTime {
        block_id: BlockId {
            height: 100,
            hash: Hash::hash(b"100"),
        },
        confirmation_time: 1234567000,
    };
    insert_checkpoint(&mut wallet, anchor.block_id);
    // 1. Confirmed funding UTXO
    let funding_op = receive_output(&mut wallet, Amount::ONE_BTC, ReceiveTo::Block(anchor));

    // 2. Unconfirmed TRUC v3 parent tx P spending funding_op -> wallet address
    let p_addr = wallet.reveal_next_address(KeychainKind::External);
    let parent_v3 = Transaction {
        version: transaction::Version(3),
        lock_time: absolute::LockTime::ZERO,
        input: vec![TxIn {
            previous_output: funding_op,
            sequence: Sequence::ENABLE_RBF_NO_LOCKTIME,
            ..Default::default()
        }],
        output: vec![TxOut {
            value: Amount::from_sat(99_990_000),
            script_pubkey: p_addr.script_pubkey(),
        }],
    };
    let parent_txid = parent_v3.compute_txid();
    insert_tx(&mut wallet, parent_v3.clone());
    insert_seen_at(&mut wallet, parent_txid, 1234567010);

    // 3. Unconfirmed TRUC v3 child tx C spending P:0 -> external recipient + change
    let recipient = ScriptBuf::from_hex("0014c692ecf13534982a9a2834565cbd37add8027140").unwrap();
    let child_v3 = Transaction {
        version: transaction::Version(3),
        lock_time: absolute::LockTime::ZERO,
        input: vec![TxIn {
            previous_output: OutPoint::new(parent_txid, 0),
            sequence: Sequence::ENABLE_RBF_NO_LOCKTIME,
            ..Default::default()
        }],
        output: vec![TxOut {
            value: Amount::from_sat(99_989_000),
            script_pubkey: recipient.clone(),
        }],
    };
    let child_txid = child_v3.compute_txid();
    insert_tx(&mut wallet, child_v3.clone());
    insert_seen_at(&mut wallet, child_txid, 1234567020);
    assert_eq!(child_v3.version, transaction::Version(3));

    // 4. Contrast: legacy Wallet::build_fee_bump preserves Version(3)!
    let fee_bump_psbt = {
        receive_output(&mut wallet, Amount::from_sat(100_000), ReceiveTo::Block(anchor));
        let mut b = wallet.build_fee_bump(child_txid).unwrap();
        b.fee_rate(FeeRate::from_sat_per_vb_u32(20));
        b.finish().unwrap()
    };
    assert_eq!(fee_bump_psbt.unsigned_tx.version, transaction::Version(3));
    println!(
        "[CONTRAST Wallet::build_fee_bump] preserved version={:?}",
        fee_bump_psbt.unsigned_tx.version
    );

    // 5. BUG: Wallet::replace_by_fee(PsbtParams::default()...replace_txs([Arc::new(child_v3)]))
    //    silently drops Version(3) -> Version::TWO while spending unconfirmed v3 parent P:0!
    let mut base = PsbtParams::default();
    base.add_recipients([(recipient, Amount::from_sat(50_000_000))])
        .fee_rate(FeeRate::from_sat_per_vb_u32(20));
    let rbf_params = base.replace_txs([Arc::new(child_v3)]);
    let (rbf_psbt, _) = wallet.replace_by_fee(rbf_params).unwrap();
    println!(
        "[BUG Wallet::replace_by_fee] replaced v3 child -> emitted version={:?}, spending unconfirmed v3 parent={}",
        rbf_psbt.unsigned_tx.version,
        rbf_psbt.unsigned_tx.input.iter().any(|i| i.previous_output == OutPoint::new(parent_txid, 0)),
    );
    assert_eq!(rbf_psbt.unsigned_tx.version, transaction::Version::TWO);
    assert!(rbf_psbt
        .unsigned_tx
        .input
        .iter()
        .any(|i| i.previous_output == OutPoint::new(parent_txid, 0)));
}
