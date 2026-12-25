use std::str::FromStr;
use miniscript::bitcoin::PublicKey;
use miniscript::bitcoin::secp256k1::{Secp256k1, SecretKey};
use miniscript::bitcoin::hashes::{sha256, Hash};
use miniscript::bitcoin::ecdsa;
use miniscript::bitcoin::sighash::EcdsaSighashType;
use miniscript::{Descriptor, plan::Assets};
use miniscript::Satisfier;
use std::collections::HashMap;

struct Sat { sigs: HashMap<PublicKey, ecdsa::Signature>, pre: HashMap<sha256::Hash, [u8;32]> }
impl Satisfier<PublicKey> for Sat {
    fn lookup_ecdsa_sig(&self, pk: &PublicKey) -> Option<ecdsa::Signature> { self.sigs.get(pk).copied() }
    fn lookup_sha256(&self, h: &sha256::Hash) -> Option<[u8;32]> { self.pre.get(h).copied() }
}
impl Satisfier<miniscript::DefiniteDescriptorKey> for Sat {
    fn lookup_ecdsa_sig(&self, pk: &miniscript::DefiniteDescriptorKey) -> Option<ecdsa::Signature> { let s = pk.to_string(); self.sigs.iter().find(|(k,_)| k.to_string()==s).map(|(_,v)| *v) }
    fn lookup_sha256(&self, h: &sha256::Hash) -> Option<[u8;32]> { self.pre.get(h).copied() }
}

fn run(label: &str, desc_str: &str, nkeys: usize) {
    let secp = Secp256k1::new();
    let mut pks = vec![]; let mut sigs = HashMap::new();
    let sig = ecdsa::Signature { signature: secp256k1_dummy(&secp), sighash_type: EcdsaSighashType::All };
    for i in 0..nkeys { let sk = SecretKey::from_slice(&[ (i%250+1) as u8;32]).unwrap(); let pk = PublicKey::new(miniscript::bitcoin::secp256k1::PublicKey::from_secret_key(&secp,&sk)); pks.push(pk); sigs.insert(pk, sig); }
    let mut pre = HashMap::new(); let mut s = desc_str.to_string();
    for i in 0..200 { let p = [(i+1) as u8;32]; let h = sha256::Hash::hash(&p); pre.insert(h, p); s = s.replace(&format!("{{H{}}}", i), &h.to_string()); }
    for (i,pk) in pks.iter().enumerate() { s = s.replace(&format!("{{K{}}}", i), &pk.to_string()); }
    println!("== {} : {}", label, &s[..s.len().min(120)]);
    let desc = match Descriptor::<miniscript::DescriptorPublicKey>::from_str(&s).and_then(|d| d.at_derivation_index(0).map_err(|e| miniscript::Error::BadDescriptor(e.to_string()))) { Ok(d)=>d, Err(e)=>{println!("parse err {:?}", e); return;} };
    println!("sanity_check: {:?}", desc.sanity_check().map_err(|e| e.to_string()));
    let sat = Sat{sigs: sigs.clone(), pre};
    println!("get_satisfaction: {:?}", desc.get_satisfaction(&sat).map(|(w,ss)| (w.len(), ss.len())).map_err(|e| e.to_string()));
    println!("get_satisfaction_mall: {:?}", desc.get_satisfaction_mall(&sat).map(|(w,ss)| (w.len(), ss.len())).map_err(|e| e.to_string()));
    let mut assets = Assets::new();
    for pk in &pks { assets = assets.add(miniscript::DescriptorPublicKey::from(*pk)); }
    for h in sat.pre.keys() { assets = assets.add(*h); }
    match desc.clone().plan(&assets) {
        Ok(p) => { println!("plan: Ok, plan witness_size {}", p.witness_size());
            println!("Plan::satisfy: {:?}", p.satisfy(&sat).map(|(w,ss)| (w.len(), ss.len(), ss.to_bytes().len())).map_err(|e| e.to_string())); }
        Err(_) => println!("plan: Err"),
    }
    match desc.clone().plan_mall(&assets) {
        Ok(p) => { println!("plan_mall: Ok, plan witness_size {}", p.witness_size());
            println!("Plan::satisfy(mall): {:?}", p.satisfy(&sat).map(|(w,ss)| (w.len(), ss.len(), ss.to_bytes().len())).map_err(|e| e.to_string())); }
        Err(_) => println!("plan_mall: Err"),
    }
}
fn secp256k1_dummy(secp: &Secp256k1<miniscript::bitcoin::secp256k1::All>) -> miniscript::bitcoin::secp256k1::ecdsa::Signature {
    let sk = SecretKey::from_slice(&[7u8;32]).unwrap();
    let msg = miniscript::bitcoin::secp256k1::Message::from_digest([3u8;32]);
    secp.sign_ecdsa(&msg, &sk)
}
fn main() {
    let args: Vec<String> = std::env::args().collect();
    run(&args[1], &args[2], args[3].parse().unwrap());
}
