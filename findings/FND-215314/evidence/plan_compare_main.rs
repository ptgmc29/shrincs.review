// Runs the same planning cases through Descriptor::plan and plan_mall and
// prints everything observable. Built twice: miniscript with feature std, and
// with --no-default-features --features no-std. The outputs are diffed.
use std::collections::BTreeMap;
use std::str::FromStr;

use miniscript::bitcoin::{absolute, hashes::hash160, psbt, relative, taproot, ecdsa, secp256k1};
use miniscript::descriptor::{DefiniteDescriptorKey, Descriptor, DescriptorPublicKey};
use miniscript::plan::Assets;
use miniscript::ForEachKey;

const K: [&str; 5] = [
    "02c2fd50ceae468857bb7eb32ae9cd4083e6c7e42fbbec179d81134b3e3830586c",
    "0257f4a2816338436cccabc43aa724cf6e69e43e84c3c8a305212761389dd73a8a",
    "03500a2b48b0f66c8183cc0d6645ab21cc19c7fad8a33ff04d41c3ece54b0bc1c5",
    "033ad2d191da4f39512adbaac320cae1f12f298386a4e9d43fd98dec7cf5db2ac9",
    "023fc33527afab09fa97135f2180bcd22ce637b1d2fbcb2db748b1f2c33f45b2b4",
];
const XPUB: &str = "[73c5da0a/86'/0'/0']xpub6BgBgsespWvERF3LHQu6CnqdvfEvtMcQjYrcRzx53QJjSxarj2afYWcLteoGVky7D3UKDP9QyrLprQ3VCECoY49yfdDEHGCtMMj92pReUsQ";

fn shrincs(t: u8) -> String { format!("{:02x}", t).repeat(48) }
fn p521(t: u8) -> String { format!("00{}", format!("{:02x}", t).repeat(65)) }

fn key(s: &str) -> DescriptorPublicKey { DescriptorPublicKey::from_str(s).unwrap() }

fn run(label: &str, desc: &str, keys: &[DescriptorPublicKey], hashes: &[hash160::Hash],
       older: Option<u32>, after: Option<u32>) {
    let d = Descriptor::<DefiniteDescriptorKey>::from_str(desc).unwrap();
    let mut a = Assets::new();
    if let Some(o) = older { a = a.older(relative::LockTime::from_height(o as u16)); }
    if let Some(x) = after { a = a.after(absolute::LockTime::from_consensus(x)); }
    for k in keys { a = a.add(k.clone()); }
    for h in hashes { a = a.add(*h); }
    for (mode, res) in [("plan", d.clone().plan(&a)), ("plan_mall", d.clone().plan_mall(&a))] {
        match res {
            Ok(p) => {
                println!("{} {}: Ok weight={} wit={} ss={} ver={:?} abs={:?} rel={:?}",
                    label, mode, p.satisfaction_weight(), p.witness_size(), p.scriptsig_size(),
                    p.witness_version(), p.absolute_timelock, p.relative_timelock);
                println!("{} {}: template={:?}", label, mode, p.witness_template());
                let mut inp = psbt::Input::default();
                if !matches!(d, Descriptor::Mr(_)) {
                    p.update_psbt_input(&mut inp);
                    println!("{} {}: psbt={:?}", label, mode, inp);
                }
                // Plan::satisfy with dummy signatures for every key, ECDSA and Schnorr.
                let secp = secp256k1::Secp256k1::new();
                let sk = secp256k1::SecretKey::from_slice(&[7u8; 32]).unwrap();
                let msg = secp256k1::Message::from_digest([1u8; 32]);
                let esig = ecdsa::Signature::sighash_all(secp.sign_ecdsa(&msg, &sk));
                let ssig = taproot::Signature { signature: secp.sign_schnorr_no_aux_rand(&msg, &secp256k1::Keypair::from_secret_key(&secp, &sk)), sighash_type: miniscript::bitcoin::TapSighashType::Default };
                let mut em: BTreeMap<DefiniteDescriptorKey, ecdsa::Signature> = BTreeMap::new();
                let _ = ssig;
                d.for_each_key(|k| { em.insert(k.clone(), esig); true });
                let r1 = p.satisfy(&em).map(|(w, s)| (w.len(), s.len()));
                println!("{} {}: satisfy(ecdsa map)={:?}", label, mode, r1);
            }
            Err(e) => println!("{} {}: Err({})", label, mode, e),
        }
    }
}

fn main() {
    let k: Vec<DescriptorPublicKey> = K.iter().map(|s| key(s)).collect();
    let h = vec![hash160::Hash::from_str("1111111111111111111111111111111111111111").unwrap()];
    run("wpkh", &format!("wpkh({})", K[0]), &k[..1], &[], None, None);
    run("pkh", &format!("pkh({})", K[0]), &k[..1], &[], None, None);
    run("sh-wpkh", &format!("sh(wpkh({}))", K[0]), &k[..1], &[], None, None);
    run("wsh-or", &format!("wsh(t:or_c(pk({}),v:pkh({})))", K[0], K[1]), &k[1..2], &[], None, None);
    run("wsh-or-both", &format!("wsh(t:or_c(pk({}),v:pkh({})))", K[0], K[1]), &k[..2], &[], None, None);
    run("wsh-multi", &format!("wsh(multi(3,{},{},{},{}))", K[0], K[1], K[2], K[3]), &k[..4], &[], None, None);
    run("wsh-multi-3of4", &format!("wsh(multi(3,{},{},{},{}))", K[0], K[1], K[2], K[3]), &k[1..4], &[], None, None);
    run("sortedmulti", &format!("wsh(sortedmulti(2,{},{},{}))", K[0], K[1], K[2]), &k[..3], &[], None, None);
    run("thresh-older", &format!("wsh(thresh(2,pk({}),s:pk({}),snl:older(144)))", K[0], K[1]), &k[..1], &[], Some(144), None);
    run("thresh-after", &format!("wsh(thresh(2,pk({}),s:pk({}),snl:after(144)))", K[0], K[1]), &k[1..2], &[], None, Some(144));
    run("hash", &format!("wsh(and_v(v:pk({}),hash160({})))", K[0], h[0]), &k[..1], &h, None, None);
    run("hash-missing", &format!("wsh(and_v(v:pk({}),hash160({})))", K[0], h[0]), &k[..1], &[], None, None);
    run("sh-wsh", &format!("sh(wsh(pk({})))", K[0]), &k[..1], &[], None, None);
    run("bare", &format!("pk({})", K[0]), &k[..1], &[], None, None);
    let tr = format!("tr({},{{pk({}),{{multi_a(1,{},{}),and_v(v:pk({}),after(10))}}}})", K[0], K[1], K[2], K[3], K[4]);
    run("tr-internal", &tr, &k[..1], &[], None, None);
    run("tr-leaf-a", &tr, &k[1..2], &[], None, None);
    run("tr-leaf-b", &tr, &k[2..3], &[], None, None);
    run("tr-leaf-c", &tr, &k[4..5], &[], None, Some(10));
    run("tr-leaf-c-noafter", &tr, &k[4..5], &[], None, None);
    run("tr-all-leaves", &tr, &k[1..], &[], None, Some(10));
    run("tr-nothing", &tr, &[], &[], None, None);
    let x = |p: &str| key(&format!("{}/{}", XPUB, p));
    let trx = format!("tr({}/0/0,{{pkh({}/0/1),multi_a(2,{}/1/0,{}/1/1)}})", XPUB, XPUB, XPUB, XPUB);
    run("trx-internal", &trx, &[x("0/0")], &[], None, None);
    run("trx-branch1", &trx, &[x("0/1")], &[], None, None);
    run("trx-branch2", &trx, &[x("1/*")], &[], None, None);
    run("wshx", &format!("wsh(multi(2,{}/1/0,{}/1/1))", XPUB, XPUB), &[x("1/0"), x("1/1")], &[], None, None);
    let mr = format!("mr({{pk_mr(shrincs({})),{{pk_mr(hybrid({},{})),pk_mr(p521({}))}}}})", shrincs(1), shrincs(2), p521(3), p521(4));
    run("mr", &mr, &[], &[], None, None);
    // Tr spend-info cache: plan the same descriptor after its cache is filled,
    // and a clone made after it is filled.
    let d = Descriptor::<DefiniteDescriptorKey>::from_str(&tr).unwrap();
    let _ = d.script_pubkey();
    let d2 = d.clone();
    let a = Assets::new().add(k[1].clone());
    println!("cache filled: {:?}", d.plan(&a).map(|p| p.satisfaction_weight()).map_err(|e| e.to_string()));
    println!("clone after fill: {:?}", d2.plan(&a).map(|p| p.satisfaction_weight()).map_err(|e| e.to_string()));
}
