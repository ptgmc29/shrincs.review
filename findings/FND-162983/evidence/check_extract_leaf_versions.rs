// Q-S0027-05 real-tool check (in a copy of the pin): PsbtExt::extract on a finalized P2MR input.
// Controls: a depth-0 0xc0 leaf (control byte 0xc1) extracts. Claim: a depth-0 0xc2 leaf (0xc3)
// and a depth-0 0xc4 leaf (0xc5), each a consensus-valid script-path spend, are refused with
// ControlBlockVerificationError.
use miniscript::bitcoin::hashes::Hash;
use miniscript::bitcoin::secp256k1::Secp256k1;
use miniscript::bitcoin::taproot::{LeafVersion, TapLeafHash};
use miniscript::bitcoin::{absolute, transaction, Amount, OutPoint, ScriptBuf, Sequence, Transaction, TxIn, TxOut, Txid, Witness};
use miniscript::bitcoin::psbt::Psbt;
use miniscript::psbt::PsbtExt;

// Builds a one-input PSBT whose prevout is a P2MR output committing to `script` as the only
// leaf of version `leaf_version`, and whose final witness is [script, control_block].
fn psbt_with_leaf(leaf_version: u8, control_byte: u8) -> Psbt {
    let script = ScriptBuf::from_bytes(vec![0x51]); // OP_TRUE
    let leaf = TapLeafHash::from_script(&script, LeafVersion::from_consensus(leaf_version).unwrap());
    let mut spk_bytes = vec![0x52, 0x20]; // OP_2 <32-byte root>
    spk_bytes.extend_from_slice(leaf.as_byte_array());
    let spk = ScriptBuf::from_bytes(spk_bytes);
    let tx = Transaction {
        version: transaction::Version::TWO,
        lock_time: absolute::LockTime::ZERO,
        input: vec![TxIn {
            previous_output: OutPoint { txid: Txid::from_byte_array([7u8; 32]), vout: 0 },
            script_sig: ScriptBuf::new(),
            sequence: Sequence::MAX,
            witness: Witness::default(),
        }],
        output: vec![TxOut { value: Amount::from_sat(9_000), script_pubkey: ScriptBuf::new() }],
    };
    let mut psbt = Psbt::from_unsigned_tx(tx).unwrap();
    psbt.inputs[0].witness_utxo = Some(TxOut { value: Amount::from_sat(10_000), script_pubkey: spk });
    psbt.inputs[0].final_script_witness = Some(Witness::from_slice(&[script.to_bytes(), vec![control_byte]]));
    psbt
}

#[test]
fn control_leaf_0xc0_extracts() {
    let psbt = psbt_with_leaf(0xc0, 0xc1);
    let r = psbt.extract(&Secp256k1::verification_only());
    println!("control 0xc0 (control byte 0xc1): {:?}", r.as_ref().map(|_| "extracted").map_err(|e| e.to_string()));
    assert!(r.is_ok());
}

#[test]
fn claim_leaf_0xc2_refused() {
    let psbt = psbt_with_leaf(0xc2, 0xc3);
    let r = psbt.extract(&Secp256k1::verification_only());
    println!("claim 0xc2 (control byte 0xc3): {:?}", r.as_ref().map(|_| "extracted").map_err(|e| e.to_string()));
    assert!(format!("{:?}", r.err()).contains("ControlBlockVerificationError"));
}

#[test]
fn claim_leaf_0xc4_refused() {
    let psbt = psbt_with_leaf(0xc4, 0xc5);
    let r = psbt.extract(&Secp256k1::verification_only());
    println!("claim 0xc4 (control byte 0xc5): {:?}", r.as_ref().map(|_| "extracted").map_err(|e| e.to_string()));
    assert!(format!("{:?}", r.err()).contains("ControlBlockVerificationError"));
}
