// Probe written for TASK-945782 (not part of the pinned tree): compares one fixed mr()
// descriptor with constants computed outside the crate by the node's test framework.
use std::str::FromStr;

use bitcoin::Network;
use miniscript::{Descriptor, DescriptorPublicKey};

fn shrincs(tag: u8) -> String { format!("{:02x}", tag).repeat(48) }
fn p521(tag: u8) -> String { format!("00{}", format!("{:02x}", tag).repeat(65)) }

#[test]
fn mr_fixed_vector() {
    let s = format!(
        "mr({{pk_mr(shrincs({})),{{pk_mr(hybrid({},{})),pk_mr(p521({}))}}}})",
        shrincs(1), shrincs(2), p521(3), p521(4)
    );
    let desc = Descriptor::<DescriptorPublicKey>::from_str(&s).unwrap();
    let d = desc.at_derivation_index(0).unwrap();
    let spk = d.script_pubkey();
    let a = |n| d.address(n).unwrap().to_string();
    println!("RUST SPK {}", spk.to_hex_string());
    println!("RUST ADDR signet {}", a(Network::Signet));
    println!("RUST ADDR regtest {}", a(Network::Regtest));
    assert_eq!(spk.to_hex_string(), "5220618dd9b917109505e2421f0670448a002840bfe8f092ddad1054a741cdcbd198");
    assert_eq!(a(Network::Signet), "tb1zvxxanwghzz2stcjzrur8q3y2qq5yp0lg7zfdmtgs2jn5rnwt6xvq8m5l5h");
    assert_eq!(a(Network::Regtest), "bcrt1zvxxanwghzz2stcjzrur8q3y2qq5yp0lg7zfdmtgs2jn5rnwt6xvq2z7epd");
}
