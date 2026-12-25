use std::str::FromStr;

use bitcoin::absolute::LockTime;
use bitcoin::secp256k1::{self, Message, Secp256k1, SecretKey};
use bitcoin::sighash::{Prevouts, SighashCache};
use bitcoin::taproot::{ControlBlock, LeafVersion, Signature as TaprootSignature};
use bitcoin::transaction::Version;
use bitcoin::{
    Amount, OutPoint, Psbt, ScriptBuf, Sequence, TapLeafHash, TapSighashType, Transaction, TxIn,
    TxOut, Witness, XOnlyPublicKey,
};
use miniscript::descriptor::{DefiniteDescriptorKey, Descriptor, ShrincsPk};
use miniscript::psbt::{PsbtExt, PsbtInputSatisfier};

fn keypair_from_byte(b: u8) -> (secp256k1::Keypair, XOnlyPublicKey) {
    let secp = Secp256k1::new();
    let sk = SecretKey::from_slice(&[b; 32]).unwrap();
    let kp = sk.keypair(&secp);
    let (xonly, _) = XOnlyPublicKey::from_keypair(&kp);
    (kp, xonly)
}

fn sign_tapscript(
    psbt: &Psbt,
    kp: &secp256k1::Keypair,
    leaf_hash: TapLeafHash,
    sighash_type: TapSighashType,
) -> TaprootSignature {
    let secp = Secp256k1::new();
    let prevout = psbt.inputs[0].witness_utxo.as_ref().unwrap().clone();
    let prevouts = [prevout];
    let mut cache = SighashCache::new(&psbt.unsigned_tx);
    let sighash = cache
        .taproot_script_spend_signature_hash(0, &Prevouts::All(&prevouts), leaf_hash, sighash_type)
        .unwrap();
    let msg = Message::from_digest_slice(sighash.as_ref()).unwrap();
    let sig = secp.sign_schnorr_no_aux_rand(&msg, kp);
    TaprootSignature { signature: sig, sighash_type }
}

fn dummy_schnorr_sig(tag: u8, sighash: TapSighashType) -> TaprootSignature {
    let sig = secp256k1::schnorr::Signature::from_slice(&[tag; 64]).unwrap();
    TaprootSignature { signature: sig, sighash_type: sighash }
}

fn make_psbt(desc: &Descriptor<DefiniteDescriptorKey>) -> Psbt {
    let spk = desc.script_pubkey();
    let unsigned_tx = Transaction {
        version: Version::TWO,
        lock_time: LockTime::ZERO,
        input: vec![TxIn {
            previous_output: OutPoint::null(),
            script_sig: ScriptBuf::new(),
            sequence: Sequence::MAX,
            witness: Witness::new(),
        }],
        output: vec![TxOut {
            value: Amount::from_sat(10_000),
            script_pubkey: spk.clone(),
        }],
    };
    let mut psbt = Psbt::from_unsigned_tx(unsigned_tx).unwrap();
    psbt.inputs[0].witness_utxo = Some(TxOut {
        value: Amount::from_sat(20_000),
        script_pubkey: spk,
    });
    psbt.update_input_with_descriptor(0, desc).unwrap();
    psbt
}

fn eval_both(
    concrete: &Descriptor<bitcoin::PublicKey>,
    psbt: &Psbt,
) -> (Vec<Vec<u8>>, usize, Vec<Vec<u8>>, usize) {
    let sat = PsbtInputSatisfier::new(psbt, 0);
    let mut txin = psbt.unsigned_tx.input[0].clone();
    concrete.satisfy(&mut txin, &sat).unwrap();
    let sat_wit: Vec<Vec<u8>> = txin.witness.iter().map(|s| s.to_vec()).collect();
    let sat_bytes = txin.witness.size();

    let secp = Secp256k1::verification_only();
    let mut finalized = psbt.clone();
    finalized.finalize_mut(&secp).unwrap();
    let fin_w = finalized.inputs[0].final_script_witness.as_ref().unwrap();
    let fin_wit: Vec<Vec<u8>> = fin_w.iter().map(|s| s.to_vec()).collect();
    let fin_bytes = fin_w.size();
    (sat_wit, sat_bytes, fin_wit, fin_bytes)
}

fn main() {
    let secp = Secp256k1::verification_only();
    let (_, ik) = keypair_from_byte(1);

    // -------------------------------------------------------------------------
    // CASE 1: Two 0xc2 SHRINCS pk_mux leaves at depth 1, h0 < h1 -> DIVERGES
    // -------------------------------------------------------------------------
    let pk_a = ShrincsPk::from_bytes([0x11; 48]);
    let (pk_b, desc1, conc1, h0_1, h1_1) = (0x12u8..=0x40)
        .find_map(|b| {
            let pk_b = ShrincsPk::from_bytes([b; 48]);
            let s = format!("tr({},{{pk_mux(shrincs({})),pk_mux(shrincs({}))}})", ik, pk_a, pk_b);
            let desc = Descriptor::<DefiniteDescriptorKey>::from_str(&s).unwrap();
            let conc = desc.derived_descriptor(&secp).unwrap();
            let tr = match &conc { Descriptor::Tr(tr) => tr, _ => unreachable!() };
            let leaves: Vec<_> = tr.iter_leaves().map(|(_, l)| (l.encode(), l.leaf_version())).collect();
            let h0 = TapLeafHash::from_script(&leaves[0].0, leaves[0].1);
            let h1 = TapLeafHash::from_script(&leaves[1].0, leaves[1].1);
            (h0 < h1).then_some((pk_b, desc, conc, h0, h1))
        })
        .unwrap();
    let mut psbt1 = make_psbt(&desc1);
    let mut sig_a = vec![0xAAu8; 549];
    sig_a[548] = 0x01;
    let mut sig_b = vec![0xBBu8; 549];
    sig_b[548] = 0x01;
    psbt1.inputs[0].proprietary.insert(pk_a.psbt_sig_key(&h0_1), sig_a.clone());
    psbt1.inputs[0].proprietary.insert(pk_b.psbt_sig_key(&h1_1), sig_b.clone());
    let (sat1, sat1_b, fin1, fin1_b) = eval_both(&conc1, &psbt1);
    let sat1_cb = ControlBlock::decode(&sat1[2]).unwrap();
    let fin1_cb = ControlBlock::decode(&fin1[2]).unwrap();
    println!("CASE 1 (two 0xc2 SHRINCS pk_mux leaves, depth 1, h0 < h1 -> DIVERGES):");
    println!("  h0 (left)  = {}", h0_1);
    println!("  h1 (right) = {}", h1_1);
    println!("  Descriptor::satisfy   sig[0]=0x{:02x} len={} cb_sibling={} serialized={}", sat1[0][0], sat1[0].len(), sat1_cb.merkle_branch[0], sat1_b);
    println!("  PsbtExt::finalize_mut sig[0]=0x{:02x} len={} cb_sibling={} serialized={}", fin1[0][0], fin1[0].len(), fin1_cb.merkle_branch[0], fin1_b);
    assert_eq!(sat1[0], sig_a);
    assert_eq!(fin1[0], sig_b);
    assert_ne!(sat1, fin1);

    // CONTROL 1: Same pair swapped so h_left > h_right -> AGREES
    let desc_ctrl = Descriptor::<DefiniteDescriptorKey>::from_str(
        &format!("tr({},{{pk_mux(shrincs({})),pk_mux(shrincs({}))}})", ik, pk_b, pk_a)
    ).unwrap();
    let conc_ctrl = desc_ctrl.derived_descriptor(&secp).unwrap();
    let mut psbt_ctrl = make_psbt(&desc_ctrl);
    psbt_ctrl.inputs[0].proprietary.insert(pk_b.psbt_sig_key(&h1_1), sig_b.clone());
    psbt_ctrl.inputs[0].proprietary.insert(pk_a.psbt_sig_key(&h0_1), sig_a.clone());
    let (c_sat, _, c_fin, _) = eval_both(&conc_ctrl, &psbt_ctrl);
    println!("CONTROL 1 (swapped pair h_left > h_right -> AGREES): both sig[0]=0x{:02x}", c_sat[0][0]);
    assert_eq!(c_sat, c_fin);
    assert_eq!(c_sat[0], sig_b);

    // -------------------------------------------------------------------------
    // CASE 2: Two 0xc2 BIP 340 pk_mux leaves at depth 1, h0 < h1 -> DIVERGES
    // -------------------------------------------------------------------------
    let (_, k_a) = keypair_from_byte(2);
    let (k_b, desc2, conc2, h0_2, h1_2) = (3u8..=40)
        .find_map(|b| {
            let (_, k_b) = keypair_from_byte(b);
            let s = format!("tr({},{{pk_mux({}),pk_mux({})}})", ik, k_a, k_b);
            let desc = Descriptor::<DefiniteDescriptorKey>::from_str(&s).unwrap();
            let conc = desc.derived_descriptor(&secp).unwrap();
            let tr = match &conc { Descriptor::Tr(tr) => tr, _ => unreachable!() };
            let leaves: Vec<_> = tr.iter_leaves().map(|(_, l)| (l.encode(), l.leaf_version())).collect();
            let h0 = TapLeafHash::from_script(&leaves[0].0, leaves[0].1);
            let h1 = TapLeafHash::from_script(&leaves[1].0, leaves[1].1);
            (h0 < h1).then_some((k_b, desc, conc, h0, h1))
        })
        .unwrap();
    let mut psbt2 = make_psbt(&desc2);
    let s2a = dummy_schnorr_sig(0x22, TapSighashType::All);
    let s2b = dummy_schnorr_sig(0x33, TapSighashType::All);
    psbt2.inputs[0].tap_script_sigs.insert((k_a, h0_2), s2a);
    psbt2.inputs[0].tap_script_sigs.insert((k_b, h1_2), s2b);
    let (sat2, sat2_b, fin2, fin2_b) = eval_both(&conc2, &psbt2);
    println!("CASE 2 (two 0xc2 BIP 340 pk_mux leaves, depth 1, h0 < h1 -> DIVERGES):");
    println!("  h0 (left)  = {}", h0_2);
    println!("  h1 (right) = {}", h1_2);
    println!("  Descriptor::satisfy   sig[0]=0x{:02x} serialized={}", sat2[0][0], sat2_b);
    println!("  PsbtExt::finalize_mut sig[0]=0x{:02x} serialized={}", fin2[0][0], fin2_b);
    assert_eq!(sat2[0], s2a.to_vec());
    assert_eq!(fin2[0], s2b.to_vec());

    // -------------------------------------------------------------------------
    // CASE 3: Cross-scheme 0xc2 tie (left 5-of-11 BIP 340 multi_mux vs right
    //         1-of-1 SHRINCS pk_mux with 661 B depth-7 stateful sig) -> DIVERGES
    // -------------------------------------------------------------------------
    let keys: Vec<XOnlyPublicKey> = (10u8..21u8).map(|b| keypair_from_byte(b).1).collect();
    let keys_csv = keys.iter().map(|k| k.to_string()).collect::<Vec<_>>().join(",");
    let (pq3, desc3, conc3, s0_len, s1_len, h0_3, h1_3) = (0x50u8..=0x90)
        .find_map(|b| {
            let pq = ShrincsPk::from_bytes([b; 48]);
            let s = format!("tr({},{{multi_mux(5,{}),pk_mux(shrincs({}))}})", ik, keys_csv, pq);
            let desc = Descriptor::<DefiniteDescriptorKey>::from_str(&s).unwrap();
            let conc = desc.derived_descriptor(&secp).unwrap();
            let tr = match &conc { Descriptor::Tr(tr) => tr, _ => unreachable!() };
            let leaves: Vec<_> = tr.iter_leaves().map(|(_, l)| (l.encode(), l.leaf_version())).collect();
            let h0 = TapLeafHash::from_script(&leaves[0].0, leaves[0].1);
            let h1 = TapLeafHash::from_script(&leaves[1].0, leaves[1].1);
            (h0 < h1).then_some((pq, desc, conc, leaves[0].0.len(), leaves[1].0.len(), h0, h1))
        })
        .unwrap();
    assert_eq!(s0_len, 387);
    assert_eq!(s1_len, 51);
    let mut psbt3 = make_psbt(&desc3);
    for (i, k) in keys.iter().take(5).enumerate() {
        psbt3.inputs[0].tap_script_sigs.insert((*k, h0_3), dummy_schnorr_sig(0x40 + i as u8, TapSighashType::All));
    }
    let mut pq3_sig = vec![0xEEu8; 661];
    pq3_sig[660] = 0x01;
    psbt3.inputs[0].proprietary.insert(pq3.psbt_sig_key(&h1_3), pq3_sig.clone());
    let (sat3, sat3_b, fin3, fin3_b) = eval_both(&conc3, &psbt3);
    println!("CASE 3 (cross-scheme 0xc2 tie: 5-of-11 BIP 340 multi_mux vs 661 B SHRINCS pk_mux, h0 < h1 -> DIVERGES):");
    println!("  witness_size tie = 778; script0={} script1={} pq_sig={}", s0_len, s1_len, pq3_sig.len());
    println!("  h0 (left  5-of-11 BIP 340) = {}", h0_3);
    println!("  h1 (right 1-of-1 SHRINCS)  = {}", h1_3);
    println!("  Descriptor::satisfy   items={} (classical BIP 340 multi_mux), serialized={}", sat3.len(), sat3_b);
    println!("  PsbtExt::finalize_mut items={} (post-quantum SHRINCS pk_mux), serialized={}", fin3.len(), fin3_b);
    assert_eq!(sat3.len(), 13);
    assert_eq!(fin3.len(), 3);
    assert_eq!(fin3[0], pq3_sig);

    // -------------------------------------------------------------------------
    // CASE 4: Mixed 0xc0 Miniscript pk() vs 0xc2 pk_mux() tie (witness_size=165)
    // Both tree orders agree on 0xc0 (verifying control for cross-version ties).
    // -------------------------------------------------------------------------
    let (kp_c0, kc0) = keypair_from_byte(30);
    let (_, kc2) = keypair_from_byte(31);
    for (label, expr) in [
        ("{0xc0, 0xc2}", format!("tr({},{{pk({}),pk_mux({})}})", ik, kc0, kc2)),
        ("{0xc2, 0xc0}", format!("tr({},{{pk_mux({}),pk({})}})", ik, kc2, kc0)),
    ] {
        let d4 = Descriptor::<DefiniteDescriptorKey>::from_str(&expr).unwrap();
        let c4 = d4.derived_descriptor(&secp).unwrap();
        let tr = match &c4 { Descriptor::Tr(tr) => tr, _ => unreachable!() };
        let mut h_c0 = None;
        let mut h_c2 = None;
        for (_, l) in tr.iter_leaves() {
            let h = TapLeafHash::from_script(&l.encode(), l.leaf_version());
            if l.leaf_version() == LeafVersion::TapScript { h_c0 = Some(h); } else { h_c2 = Some(h); }
        }
        let mut p4 = make_psbt(&d4);
        let sig_c0 = sign_tapscript(&p4, &kp_c0, h_c0.unwrap(), TapSighashType::All);
        p4.inputs[0].tap_script_sigs.insert((kc0, h_c0.unwrap()), sig_c0);
        p4.inputs[0].tap_script_sigs.insert((kc2, h_c2.unwrap()), dummy_schnorr_sig(0x62, TapSighashType::Default));
        let (s4, _, f4, _) = eval_both(&c4, &p4);
        let sv = ControlBlock::decode(s4.last().unwrap()).unwrap().leaf_version;
        let fv = ControlBlock::decode(f4.last().unwrap()).unwrap().leaf_version;
        println!("CASE 4 (CONTROL: {} 0xc0 vs 0xc2 tie, witness_size=165 -> AGREES): satisfy={:?} finalize_mut={:?}", label, sv, fv);
        assert_eq!(sv, LeafVersion::TapScript);
        assert_eq!(fv, LeafVersion::TapScript);
    }

    // -------------------------------------------------------------------------
    // CASE 5: Two 0xc0 TapScript pk() leaves at depth 1, h0 < h1 -> DIVERGES too
    // -------------------------------------------------------------------------
    let (kp5a, k5a) = keypair_from_byte(41);
    let (kp5b, k5b, d5, c5, h5a, h5b) = (42u8..=80)
        .find_map(|b| {
            let (kp5b, k5b) = keypair_from_byte(b);
            let s = format!("tr({},{{pk({}),pk({})}})", ik, k5a, k5b);
            let desc = Descriptor::<DefiniteDescriptorKey>::from_str(&s).unwrap();
            let conc = desc.derived_descriptor(&secp).unwrap();
            let tr = match &conc { Descriptor::Tr(tr) => tr, _ => unreachable!() };
            let leaves: Vec<_> = tr.iter_leaves().map(|(_, l)| (l.encode(), l.leaf_version())).collect();
            let h0 = TapLeafHash::from_script(&leaves[0].0, leaves[0].1);
            let h1 = TapLeafHash::from_script(&leaves[1].0, leaves[1].1);
            (h0 < h1).then_some((kp5b, k5b, desc, conc, h0, h1))
        })
        .unwrap();
    let mut p5 = make_psbt(&d5);
    let sig5a = sign_tapscript(&p5, &kp5a, h5a, TapSighashType::Default);
    let sig5b = sign_tapscript(&p5, &kp5b, h5b, TapSighashType::Default);
    p5.inputs[0].tap_script_sigs.insert((k5a, h5a), sig5a);
    p5.inputs[0].tap_script_sigs.insert((k5b, h5b), sig5b);
    let (sat5, _, fin5, _) = eval_both(&c5, &p5);
    println!("CASE 5 (two 0xc0 pk() leaves, depth 1, h0 < h1 -> DIVERGES too):");
    println!("  h0 (left)  = {}", h5a);
    println!("  h1 (right) = {}", h5b);
    println!("  Descriptor::satisfy   picks right leaf (last in iter_scripts):  matches_sig5b={}", sat5[0] == sig5b.to_vec());
    println!("  PsbtExt::finalize_mut picks left  leaf (last in ControlBlock):  matches_sig5a={}", fin5[0] == sig5a.to_vec());
    assert_eq!(sat5[0], sig5b.to_vec());
    assert_eq!(fin5[0], sig5a.to_vec());

    println!("ALL 5 CASES + CONTROLS PASSED.");
}
