use core::str::FromStr;
use miniscript::bitcoin::{self, Network, PublicKey};
use miniscript::plan::Assets;
use miniscript::{DefiniteDescriptorKey, Descriptor, DescriptorPublicKey};

fn show_case(label: &str, k1_hex: &str, k2_hex: &str) {
    let pk1 = PublicKey::from_str(k1_hex).unwrap();
    let pk2 = PublicKey::from_str(k2_hex).unwrap();

    let d_ab_str = format!("sh(sortedmulti(1,{},{}))", k1_hex, k2_hex);
    let d_ba_str = format!("sh(sortedmulti(1,{},{}))", k2_hex, k1_hex);

    let d_ab = Descriptor::<PublicKey>::from_str(&d_ab_str).unwrap();
    let d_ba = Descriptor::<PublicKey>::from_str(&d_ba_str).unwrap();

    let secp = bitcoin::secp256k1::Secp256k1::verification_only();
    let dpk_ab = Descriptor::<DescriptorPublicKey>::from_str(&d_ab_str)
        .unwrap()
        .at_derivation_index(0)
        .unwrap()
        .derived_descriptor(&secp)
        .unwrap();

    // Also test Descriptor::plan on a 2-of-2 sh(sortedmulti(...)) to confirm witness template order.
    let d2_str = format!("sh(sortedmulti(2,{},{}))", k1_hex, k2_hex);
    let def2 = Descriptor::<DefiniteDescriptorKey>::from_str(&d2_str).unwrap();
    let assets = Assets::new()
        .add(DescriptorPublicKey::from_str(k1_hex).unwrap())
        .add(DescriptorPublicKey::from_str(k2_hex).unwrap());
    let plan = def2.plan(&assets).expect("plan succeeds for 2-of-2 sh(sortedmulti)");

    let redeem_ab = d_ab.explicit_script().unwrap();
    let redeem_ba = d_ba.explicit_script().unwrap();
    let spk_ab = d_ab.script_pubkey();
    let spk_ba = d_ba.script_pubkey();
    let addr_ab = d_ab.address(Network::Signet).unwrap();
    let addr_ba = d_ba.address(Network::Signet).unwrap();

    // BIP 383 / shrincsnet/bitcoin-dev CPubKey::operator< order: lexicographic on full serialized bytes.
    let mut core_keys = vec![pk1, pk2];
    core_keys.sort_by(|a, b| a.to_bytes().cmp(&b.to_bytes()));
    let expected_redeem = bitcoin::script::Builder::new()
        .push_int(1)
        .push_key(&core_keys[0])
        .push_key(&core_keys[1])
        .push_int(2)
        .push_opcode(bitcoin::opcodes::all::OP_CHECKMULTISIG)
        .into_script();
    let expected_spk = expected_redeem.to_p2sh();
    let expected_addr = bitcoin::Address::p2sh(&expected_redeem, Network::Signet).unwrap();

    println!("=== {} ===", label);
    println!("  pk1.to_bytes()[0..4]        = {:02x?} (len={}, compressed={})", &pk1.to_bytes()[..4], pk1.to_bytes().len(), pk1.compressed);
    println!("  pk1.inner.serialize()[0..4] = {:02x?}", &pk1.inner.serialize()[..4]);
    println!("  pk2.to_bytes()[0..4]        = {:02x?} (len={}, compressed={})", &pk2.to_bytes()[..4], pk2.to_bytes().len(), pk2.compressed);
    println!("  pk2.inner.serialize()[0..4] = {:02x?}", &pk2.inner.serialize()[..4]);
    println!("  rust-miniscript (A,B) redeem = {}", redeem_ab.to_hex_string());
    println!("  rust-miniscript (B,A) redeem = {}", redeem_ba.to_hex_string());
    println!("  rust-miniscript (A,B) signet = {}", addr_ab);
    println!("  rust-miniscript (B,A) signet = {}", addr_ba);
    println!("  rust-miniscript (A,B) spk    = {}", spk_ab.to_hex_string());
    println!("  DescriptorPublicKey spk eq?  = {}", dpk_ab.script_pubkey() == spk_ab);
    println!("  BIP383/bitcoin-dev redeem    = {}", expected_redeem.to_hex_string());
    println!("  BIP383/bitcoin-dev spk       = {}", expected_spk.to_hex_string());
    println!("  BIP383/bitcoin-dev signet    = {}", expected_addr);
    println!("  2-of-2 Plan template         = {:?}", plan.witness_template());
    println!("  DIVERGES FROM BIP383/CORE?   = {}", spk_ab != expected_spk);
    println!("  ORDER-DEPENDENT IN CRATE?    = {}", spk_ab != spk_ba);
    println!("  sanity_check(A,B) / (B,A)    = {:?} / {:?}", d_ab.sanity_check(), d_ba.sanity_check());
}

fn main() {
    // 1*G (even Y -> compressed 0279be66..., uncompressed 0479be66...)
    let g_uncomp = "0479be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798483ada7726a3c4655da4fbfc0e1108a8fd17b448a68554199c47d08ffb10d4b8";
    let g_comp   = "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798";
    // 3*G (odd Y -> compressed 03f9308a...)
    let g3_comp  = "03f9308a019258c31049344f85f89d5229b531c845836f99b08601f113bce036f9";

    let secp = bitcoin::secp256k1::Secp256k1::new();
    let mut even_large = None;
    let mut odd_small = None;
    for i in 1u8..=50 {
        let mut s = [0u8; 32];
        s[31] = i;
        let sk = bitcoin::secp256k1::SecretKey::from_slice(&s).unwrap();
        let pk = bitcoin::secp256k1::PublicKey::from_secret_key(&secp, &sk);
        let c = pk.serialize();
        if c[0] == 0x02 && c[1] >= 0xc0 && even_large.is_none() {
            even_large = Some(PublicKey::new_uncompressed(pk));
        }
        if c[0] == 0x03 && c[1] <= 0x40 && odd_small.is_none() {
            odd_small = Some(PublicKey::new_uncompressed(pk));
        }
    }

    show_case("Case 1: Mixed uncompressed (04.., even Y) + compressed (03..)", g_uncomp, g3_comp);
    show_case(
        "Case 2: Two uncompressed keys (smaller X odd Y vs larger X even Y)",
        &odd_small.unwrap().to_string(),
        &even_large.unwrap().to_string(),
    );
    show_case("Case 3: Same EC point compressed (02..) + uncompressed (04..)", g_comp, g_uncomp);
}
