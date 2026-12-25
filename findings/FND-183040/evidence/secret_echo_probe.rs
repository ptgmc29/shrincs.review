// Probe for TASK-947055: does parse_descriptor put secret key text from an mr() key slot into
// anything a caller could print (an intermediate Descriptor<String>, or the returned Error)?
use miniscript::bitcoin::bip32::Xpriv;
use miniscript::bitcoin::secp256k1::{Secp256k1, SecretKey};
use miniscript::bitcoin::{Network, PrivateKey};
use miniscript::descriptor::{Descriptor, DescriptorPublicKey};
use std::str::FromStr;

fn shrincs(tag: u8) -> String { format!("{:02x}", tag).repeat(48) }
fn p521(tag: u8) -> String { format!("00{}", format!("{:02x}", tag).repeat(65)) }
const SECP_1: &str = "79be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798";

fn with_checksum(s: &str) -> String {
    // Descriptor::from_str accepts a string without checksum; keep it plain.
    s.to_string()
}

fn main() {
    let secp = Secp256k1::new();
    let sk = SecretKey::from_slice(&[0x11u8; 32]).unwrap();
    let wif = PrivateKey::new(sk, Network::Testnet).to_wif();
    let xprv = Xpriv::new_master(Network::Testnet, &[0x22u8; 32]).unwrap().to_string();
    let secret_hex = "1111111111111111111111111111111111111111111111111111111111111111"; // raw scalar, 64 hex
    // The secrets are test values from fixed seeds; they are never printed (output is redacted).
    let redact = |t: &str| t.replace(&wif, "<WIF>").replace(&xprv, "<TPRV>").replace(secret_hex, "<SECRET_HEX>");
    let mut fails = 0;
    let mut check = |name: &str, ok: bool| {
        println!("[{}] {}", if ok { "PASS" } else { "FAIL" }, name);
        if !ok { fails += 1; }
    };

    // A. Secret forms in the secp256k1 slot of hybrid(S,P,X) and p521(P,X), and in the
    //    SHRINCS and P-521 slots.
    let cases: Vec<(String, String)> = vec![
        ("hybrid X=WIF".into(), format!("mr({{pk_mr(shrincs({})),pk_mr(hybrid({},{},{}))}})", shrincs(1), shrincs(2), p521(3), wif)),
        ("hybrid X=xprv".into(), format!("mr({{pk_mr(shrincs({})),pk_mr(hybrid({},{},{}))}})", shrincs(1), shrincs(2), p521(3), xprv)),
        ("p521 X=WIF".into(), format!("mr({{pk_mr(shrincs({})),pk_mr(p521({},{}))}})", shrincs(1), p521(3), wif)),
        ("shrincs slot=WIF".into(), format!("mr({{pk_mr(shrincs({})),pk_mr(shrincs({}))}})", shrincs(1), wif)),
        ("p521 slot=xprv".into(), format!("mr({{pk_mr(shrincs({})),pk_mr(p521({}))}})", shrincs(1), xprv)),
    ];
    for (name, d) in &cases {
        let secret = if name.contains("xprv") { &xprv } else { &wif };
        let inter = Descriptor::<String>::from_str(&with_checksum(d));
        check(&format!("{}: Descriptor::<String>::from_str fails (no intermediate descriptor exists)", name), inter.is_err());
        let r = Descriptor::<DescriptorPublicKey>::parse_descriptor(&secp, d);
        match r {
            Ok(_) => check(&format!("{}: parse_descriptor rejects", name), false),
            Err(e) => {
                let disp = e.to_string();
                let dbg = format!("{:?}", e);
                println!("    Display (redacted): {}", redact(&disp));
                check(&format!("{}: error Display contains the secret text verbatim", name), disp.contains(secret.as_str()));
                check(&format!("{}: error Debug contains the secret text verbatim", name), dbg.contains(secret.as_str()));
            }
        }
    }

    // B. A raw 32-byte secret scalar in hex in the secp slot: it parses as an x-only point when
    //    the scalar happens to be a valid x coordinate, so it is silently taken as a PUBLIC key.
    let d = format!("mr({{pk_mr(shrincs({})),pk_mr(p521({},{}))}})", shrincs(1), p521(3), secret_hex);
    match Descriptor::<DescriptorPublicKey>::parse_descriptor(&secp, &d) {
        Ok((desc, km)) => {
            println!("    raw-hex scalar accepted as x-only key; keymap len {}", km.len());
            check("raw hex scalar: Debug of parsed Descriptor prints it (it is taken as public)", format!("{:?}", desc).contains(secret_hex));
        }
        Err(e) => {
            println!("    raw-hex scalar rejected: {}", redact(&e.to_string()));
            check("raw hex scalar: error Display contains the scalar verbatim", e.to_string().contains(secret_hex));
        }
    }

    // C. Control: a valid mr() descriptor: Debug == Display without checksum; empty KeyMap.
    let good = format!("mr({{pk_mr(shrincs({})),pk_mr(hybrid({},{},{}))}})", shrincs(1), shrincs(2), p521(3), SECP_1);
    let (desc, km) = Descriptor::<DescriptorPublicKey>::parse_descriptor(&secp, &good).unwrap();
    check("valid mr(): parse ok, KeyMap empty", km.is_empty());
    check("valid mr(): Debug equals input text", format!("{:?}", desc) == good);
    let sdesc = Descriptor::<String>::from_str(&good).unwrap();
    check("valid mr(): Debug of Descriptor<String> equals input text", format!("{:?}", sdesc) == good);

    // D. Controls on non-mr descriptors: secret keys are accepted and moved into the KeyMap.
    for (name, d, secret) in [
        ("wsh(pk(WIF))", format!("wsh(pk({}))", wif), wif.clone()),
        ("tr(WIF)", format!("tr({})", wif), wif.clone()),
        ("wpkh(xprv/0/*)", format!("wpkh({}/0/*)", xprv), xprv.clone()),
    ] {
        match Descriptor::<DescriptorPublicKey>::parse_descriptor(&secp, &d) {
            Ok((desc, km)) => {
                check(&format!("control {}: parse ok, KeyMap has 1 entry", name), km.len() == 1);
                check(&format!("control {}: Display/Debug of result omit the secret", name),
                      !desc.to_string().contains(&secret) && !format!("{:?}", desc).contains(&secret));
            }
            Err(e) => check(&format!("control {}: parse ok ({})", name, e), false),
        }
    }
    // E. Control: a malformed secret (WIF with its last character changed) in wsh(pk()).
    let mut bad = wif.clone();
    let last = bad.pop().unwrap();
    bad.push(if last == 'a' { 'b' } else { 'a' });
    match Descriptor::<DescriptorPublicKey>::parse_descriptor(&secp, &format!("wsh(pk({}))", bad)) {
        Ok(_) => println!("    control malformed WIF in wsh(): accepted?!"),
        Err(e) => {
            println!("    control malformed WIF in wsh() error: {}", redact(&e.to_string()).replace(&bad, "<BAD_WIF>"));
            println!("    control malformed WIF echoed in wsh() error: {}", e.to_string().contains(&bad));
        }
    }
    println!("FAILS={}", fails);
    std::process::exit(if fails == 0 { 0 } else { 1 });
}
