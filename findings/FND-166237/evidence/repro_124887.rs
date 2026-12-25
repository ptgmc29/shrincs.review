use std::fmt::{self, Write as _};
use std::str::FromStr;
use miniscript::descriptor::checksum::{desc_checksum, Engine, Formatter};
use miniscript::{Descriptor, DescriptorPublicKey};

struct DoubleChecksum<'a>(&'a str);
impl<'a> fmt::Display for DoubleChecksum<'a> {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        let mut cf = Formatter::new(f);
        cf.write_str(self.0)?;
        cf.write_checksum()?;
        cf.write_checksum()
    }
}

fn main() {
    // Valid P2MR descriptor string (two pk_mr(shrincs(...)) leaves, 48-byte keys)
    let k1 = "01".repeat(48);
    let k2 = "02".repeat(48);
    let mr_desc = format!("mr({{pk_mr(shrincs({k1})),pk_mr(shrincs({k2}))}})");
    let expected = desc_checksum(&mr_desc).expect("valid mr descriptor checksum");
    println!("mr_desc length: {}", mr_desc.len());
    println!("desc_checksum(mr_desc): {expected}");

    // 1. Verify verify_checksum is stateless across repeated Mr::from_str parses
    let full = format!("{mr_desc}#{expected}");
    let d1 = Descriptor::<DescriptorPublicKey>::from_str(&full).expect("first parse");
    let d2 = Descriptor::<DescriptorPublicKey>::from_str(&full).expect("second parse");
    assert_eq!(d1, d2);
    assert_eq!(d1.to_string(), full);
    println!("1. verify_checksum across repeated Mr::from_str parses: DETERMINISTIC (both parsed identically)");

    // 2. Repeated Engine::checksum() with no intervening input
    let mut eng_a = Engine::new();
    eng_a.input(&mr_desc).unwrap();
    let c1 = eng_a.checksum();
    let c2 = eng_a.checksum();
    let c3 = eng_a.checksum();
    println!("2. Repeated Engine::checksum() with no new input:");
    println!("   1st call: {c1} (matches desc_checksum: {})", c1 == expected);
    println!("   2nd call: {c2} (matches desc_checksum: {})", c2 == expected);
    println!("   3rd call: {c3} (matches desc_checksum: {})", c3 == expected);
    assert_eq!(c1, expected);
    assert_ne!(c2, expected);

    // 3. Incremental streaming ("all the data thus-far fed to the engine"), split at 7 bytes (clscount=1)
    let (prefix, suffix) = mr_desc.split_at(7);
    let mut eng_b = Engine::new();
    eng_b.input(prefix).unwrap();
    let mid = eng_b.checksum();
    let expected_prefix = desc_checksum(prefix).unwrap();
    eng_b.input(suffix).unwrap();
    let after = eng_b.checksum();
    println!("3. Incremental streaming (split at 7 bytes, clscount=1 at mid-stream read):");
    println!("   prefix checksum: {mid} (matches desc_checksum(prefix)={expected_prefix}: {})", mid == expected_prefix);
    println!("   full checksum after suffix: {after} (expected {expected}, matches: {})", after == expected);
    assert_eq!(mid, expected_prefix);
    assert_ne!(after, expected);

    // 4. Incremental streaming on a 3-char boundary (split at 6 bytes, clscount=0)
    let (prefix3, suffix3) = mr_desc.split_at(6);
    let mut eng_c = Engine::new();
    eng_c.input(prefix3).unwrap();
    let mid3 = eng_c.checksum();
    let expected_prefix3 = desc_checksum(prefix3).unwrap();
    eng_c.input(suffix3).unwrap();
    let after3 = eng_c.checksum();
    println!("4. Incremental streaming (split at 6 bytes, clscount=0 at mid-stream read):");
    println!("   prefix checksum: {mid3} (matches desc_checksum(prefix3)={expected_prefix3}: {})", mid3 == expected_prefix3);
    println!("   full checksum after suffix: {after3} (expected {expected}, matches: {})", after3 == expected);
    assert_eq!(mid3, expected_prefix3);
    assert_ne!(after3, expected);

    // 5. Parsing mr_desc with Engine's post-read checksum fails verify_checksum
    let bad_full = format!("{mr_desc}#{after}");
    let err = Descriptor::<DescriptorPublicKey>::from_str(&bad_full).unwrap_err();
    println!("5. Parsing mr_desc with Engine's post-read checksum fails: {err}");

    // 6. Standard BIP-380 wpkh test vector
    let wpkh = "wpkh(tprv8ZgxMBicQKsPdpkqS7Eair4YxjcuuvDPNYmKX3sCniCf16tHEVrjjiSXEkFRnUH77yXc6ZcwHHcLNfjdi5qUvw3VDfgYiH5mNsj5izuiu2N/1/2/*)";
    let mut eng_w = Engine::new();
    eng_w.input(wpkh).unwrap();
    let w1 = eng_w.checksum();
    let w2 = eng_w.checksum();
    println!("6. Standard BIP-380 wpkh vector: 1st={w1} (expected tqz0nc62), 2nd={w2}");
    assert_eq!(w1, "tqz0nc62");
    assert_ne!(w2, "tqz0nc62");

    // 7. checksum::Formatter::write_checksum called twice emits two different checksums
    let formatted = format!("{}", DoubleChecksum(&mr_desc));
    let tail = &formatted[mr_desc.len()..];
    println!("7. checksum::Formatter::write_checksum called twice emits suffix: {tail}");
    assert_eq!(tail, format!("#{c1}#{c2}"));
}
