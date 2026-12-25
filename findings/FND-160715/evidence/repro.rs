use std::str::FromStr;
use miniscript::bitcoin::{
    self, absolute, hashes::Hash, psbt::{Input, Psbt},
    secp256k1::{Keypair, Message, Secp256k1, SecretKey},
    sighash::{Prevouts, SighashCache, TapSighashType},
    taproot::LeafVersion, transaction, Amount, OutPoint, ScriptBuf, Sequence, Transaction, TxIn, TxOut, Txid, Witness,
};
use miniscript::{Descriptor, DescriptorPublicKey, Miniscript, Tap, ExtParams};
use miniscript::psbt::PsbtExt;


fn main() {
    let secp = Secp256k1::new();
    let sk1 = SecretKey::from_slice(&[0x11; 32]).unwrap();
    let kp1 = Keypair::from_secret_key(&secp, &sk1);
    let (xonly, _) = kp1.x_only_public_key();
    let pk_even = format!("02{}", xonly);
    let pk_odd = format!("03{}", xonly);

    let int_sk = SecretKey::from_slice(&[0x22; 32]).unwrap();
    let int_kp = Keypair::from_secret_key(&secp, &int_sk);
    let (int_x, _) = int_kp.x_only_public_key();

    // 1. tr(X_int, multi_a(2, 02||X, 03||X))
    let desc_str = format!("tr({},multi_a(2,{},{}))", int_x, pk_even, pk_odd);
    let desc = Descriptor::<DescriptorPublicKey>::from_str(&desc_str).unwrap();
    desc.sanity_check().unwrap();
    let derived = desc.at_derivation_index(0).unwrap().derived_descriptor(&secp).unwrap();
    derived.sanity_check().unwrap();
    println!("CASE1 multi_a(2,02||X,03||X): from_str + sanity_check + derived.sanity_check = OK");

    let spk = derived.script_pubkey();
    let spend_info = match &derived {
        Descriptor::Tr(tr) => tr.spend_info(),
        _ => unreachable!(),
    };
    let (leaf_script, leaf_ver) = spend_info.script_map().keys().next().unwrap().clone();
    assert_eq!(leaf_ver, LeafVersion::TapScript);
    let ctrl = spend_info.control_block(&(leaf_script.clone(), leaf_ver)).unwrap();
    let leaf_hash = miniscript::bitcoin::taproot::TapLeafHash::from_script(&leaf_script, leaf_ver);

    let prev_txout = TxOut { value: Amount::from_sat(100_000), script_pubkey: spk.clone() };
    let unsigned_tx = Transaction {
        version: transaction::Version::TWO,
        lock_time: absolute::LockTime::ZERO,
        input: vec![TxIn {
            previous_output: OutPoint { txid: Txid::from_slice(&[0x01; 32]).unwrap(), vout: 0 },
            script_sig: ScriptBuf::new(),
            sequence: Sequence::ENABLE_RBF_NO_LOCKTIME,
            witness: Witness::new(),
        }],
        output: vec![TxOut { value: Amount::from_sat(90_000), script_pubkey: spk }],
    };

    let mut sh = SighashCache::new(&unsigned_tx);
    let sighash = sh.taproot_script_spend_signature_hash(
        0, &Prevouts::All(&[prev_txout.clone()]), leaf_hash, TapSighashType::Default
    ).unwrap();
    let msg = Message::from_digest_slice(sighash.as_ref()).unwrap();
    let sig = secp.sign_schnorr_no_aux_rand(&msg, &kp1);
    let tap_sig = bitcoin::taproot::Signature { signature: sig, sighash_type: TapSighashType::Default };

    let mut psbt = Psbt::from_unsigned_tx(unsigned_tx).unwrap();
    let mut input = Input::default();
    input.witness_utxo = Some(prev_txout);
    input.tap_scripts.insert(ctrl, (leaf_script, leaf_ver));
    input.tap_script_sigs.insert((xonly, leaf_hash), tap_sig);
    psbt.inputs[0] = input;

    psbt.finalize_mut(&secp).expect("finalize_mut succeeded");
    let tx = psbt.extract(&secp).expect("extract succeeded");
    let wit: Vec<Vec<u8>> = tx.input[0].witness.iter().map(|w| w.to_vec()).collect();
    let lens: Vec<usize> = wit.iter().map(|w| w.len()).collect();
    println!("CASE1 extract OK: witness lens={:?}, wit[0]==wit[1]: {}", lens, wit[0] == wit[1]);

    // 1b. tr(X_int, or_b(pk(02||X), s:pk(03||X)))
    let orb_str = format!("tr({},or_b(pk({}),s:pk({})))", int_x, pk_even, pk_odd);
    let orb = Descriptor::<DescriptorPublicKey>::from_str(&orb_str).unwrap();
    orb.sanity_check().unwrap();
    println!("CASE1B or_b(pk(02||X),s:pk(03||X)): from_str + sanity_check = OK");

    // 2. wsh(multi(2, [deadbeef/0']K, K))
    let wsh_str = format!("wsh(multi(2,[deadbeef/0']{},{}))", pk_even, pk_even);
    let wsh = Descriptor::<DescriptorPublicKey>::from_str(&wsh_str).unwrap();
    wsh.sanity_check().unwrap();
    println!("CASE2 wsh(multi(2,[deadbeef/0']K,K)): from_str + sanity_check = OK");

    // 3. multipath tr(X_int, multi_a(2, XPUB/<0;0>/*, XPUB/<0;1>/*))
    let xpub = "xpub661MyMwAqRbcFtXgS5sYJABqqG9YLmC4Q1Rdap9gSE8NqtwybGhePY2gZ29ESFjqJoCu1Rupje8YtGqsefD265TMg7usUDFdp6W1EGMcet8";
    let mp_str = format!("tr({},multi_a(2,{}/<0;0>/*,{}/<0;1>/*))", int_x, xpub, xpub);
    let mp = Descriptor::<DescriptorPublicKey>::from_str(&mp_str).unwrap();
    mp.sanity_check().unwrap();
    let singles = mp.into_single_descriptors().unwrap();
    let b0 = singles[0].sanity_check();
    let b1 = singles[1].sanity_check();
    println!("CASE3 multipath: from_str + sanity_check + into_single_descriptors = OK; b0={:?}, b1={:?}", b0, b1);

    // 4. RawPkH omission
    let pkh_hex = "0000000000000000000000000000000000000001";
    let ms_str = format!("or_i(c:expr_raw_pkh({}),c:expr_raw_pkh({}))", pkh_hex, pkh_hex);
    let ms = Miniscript::<DescriptorPublicKey, Tap>::from_str_ext(&ms_str, &ExtParams::sane().raw_pkh()).unwrap();
    println!("CASE4 RawPkH: from_str_ext(sane().raw_pkh()) = OK, has_repeated_keys={}", ms.has_repeated_keys());
}
