use std::str::FromStr;
use miniscript::bitcoin::PublicKey;
use miniscript::bitcoin::secp256k1::{Secp256k1, SecretKey};
use miniscript::bitcoin::ecdsa;
use miniscript::bitcoin::sighash::EcdsaSighashType;
use miniscript::{Descriptor, Satisfier};
fn main() {
    let secp = Secp256k1::new();
    let sig = ecdsa::Signature { signature: secp.sign_ecdsa(&miniscript::bitcoin::secp256k1::Message::from_digest([3u8;32]), &SecretKey::from_slice(&[7u8;32]).unwrap()), sighash_type: EcdsaSighashType::All };
    let mut pks = vec![];
    let mut s = std::fs::read_to_string(std::env::args().nth(1).unwrap()).unwrap();
    for i in 0..60 { let sk = SecretKey::from_slice(&[(i%250+1) as u8;32]).unwrap(); let pk = PublicKey::new(miniscript::bitcoin::secp256k1::PublicKey::from_secret_key(&secp,&sk)); s = s.replace(&format!("{{K{}}}", i), &pk.to_string()); pks.push(pk); }
    let d: Descriptor<PublicKey> = Descriptor::from_str(s.trim()).unwrap();
    let ms = match &d { Descriptor::Wsh(w) => format!("{}", w), _ => String::new() };
    println!("descriptor parsed; sanity: {:?}", d.sanity_check().map_err(|e| e.to_string()));
    println!("descriptor: {}", s.trim());
    let sat = pks.clone();
    struct S(ecdsa::Signature);
    impl Satisfier<PublicKey> for S { fn lookup_ecdsa_sig(&self, _pk: &PublicKey) -> Option<ecdsa::Signature> { Some(self.0) } }
    let st = S(sig);
    if let Descriptor::Wsh(w) = &d {
        if let Ok(script) = std::panic::catch_unwind(|| w.inner_script()) { println!("witness script len {}", script.len()); }
    }
    let _ = ms;
    match d.get_satisfaction(&st) { Ok((w, _)) => { let stack = w.len()-1; let elems: usize = w[..stack].iter().map(|x| x.len()).sum(); println!("get_satisfaction Ok: witness items {} (stack {} + script), stack bytes {}", w.len(), stack, elems); } Err(e) => println!("get_satisfaction Err: {}", e) }
}
