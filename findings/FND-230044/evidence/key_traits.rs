//! TASK-964955: do `P521Pk` and `ShrincsPk` offer the same traits, and do both work as map keys?
//!
//! An integration test of my own for the pinned rust-miniscript-dev crate (copy to tests/).
//! `probe!` answers "does this type implement this bound?" at compile time: the inherent
//! constant on a local `Probe<T>` exists only when the bound holds and then shadows the trait default.

use core::fmt::{Debug, Display, LowerHex};
use core::hash::Hash;
use core::marker::PhantomData;
use core::str::FromStr;
use std::collections::{BTreeMap, BTreeSet, HashMap, HashSet};

use miniscript::descriptor::{MrLeafInfo, P521Pk, ShrincsPk};

trait Absent { const HAS: bool = false; }
impl<T: ?Sized> Absent for T {}
macro_rules! probe {
    ($ty:ty: $($bound:tt)+) => {{
        // a probe type of its own for each question, so the inherent constants do not collide
        struct Probe<T: ?Sized>(PhantomData<T>);
        #[allow(dead_code)]
        impl<T: ?Sized + $($bound)+> Probe<T> { const HAS: bool = true; }
        <Probe<$ty>>::HAS
    }};
}

/// One row per trait: (name, P521Pk, ShrincsPk, MrLeafInfo as the control).
fn table() -> Vec<(&'static str, bool, bool, bool)> {
    macro_rules! row {
        ($name:expr, $($bound:tt)+) => {
            ($name, { probe!(P521Pk: $($bound)+) }, { probe!(ShrincsPk: $($bound)+) }, { probe!(MrLeafInfo<'static>: $($bound)+) })
        };
    }
    vec![
        row!("Clone", Clone), row!("Copy", Copy), row!("PartialEq", PartialEq), row!("Eq", Eq),
        row!("PartialOrd", PartialOrd), row!("Ord", Ord), row!("Hash", Hash),
        row!("Display", Display), row!("Debug", Debug), row!("FromStr", FromStr),
        row!("LowerHex", LowerHex), row!("Default", Default),
        row!("AsRef<[u8]>", AsRef<[u8]>), row!("Send", Send), row!("Sync", Sync),
    ]
}

#[test]
fn trait_sets_are_equal() {
    let mut differing = vec![];
    println!("{:<14} {:<8} {:<10} {}", "trait", "P521Pk", "ShrincsPk", "MrLeafInfo (control)");
    for (name, p, s, c) in table() {
        println!("{:<14} {:<8} {:<10} {}", name, p, s, c);
        if p != s { differing.push(name); }
    }
    assert!(differing.is_empty(), "traits that only one key type has: {:?}", differing);
    let has = |n: &str| table().into_iter().find(|r| r.0 == n).unwrap();
    for n in ["Clone", "Copy", "PartialEq", "Eq", "PartialOrd", "Ord", "Hash", "Display", "Debug", "FromStr"] {
        assert!(has(n).1 && has(n).2, "{} missing", n);
    }
    // neither offers these
    for n in ["LowerHex", "Default", "AsRef<[u8]>"] { assert!(!has(n).1 && !has(n).2, "{}", n); }
    // the control shows the probe can answer "no": MrLeafInfo has Eq but neither Ord nor Hash
    assert!(has("Eq").3 && !has("Ord").3 && !has("Hash").3 && !has("Display").3);
}

fn as_map_key<K: Copy + Ord + Hash + Display + Debug + FromStr>(keys: [K; 3]) -> (usize, usize, Vec<String>)
where <K as FromStr>::Err: Debug {
    let mut tree = BTreeMap::new();
    let mut hashed = HashMap::new();
    for (i, k) in keys.iter().enumerate() {
        tree.insert(*k, i);
        hashed.insert(*k, i);
        // a second insert of an equal key, rebuilt from its text, must replace and not add
        let again: K = k.to_string().parse().unwrap();
        assert_eq!(tree.insert(again, i), Some(i));
        assert_eq!(hashed.insert(again, i), Some(i));
        assert_eq!(format!("{}", k), format!("{:?}", k));
    }
    let set: BTreeSet<K> = keys.iter().copied().collect();
    let hset: HashSet<K> = keys.iter().copied().collect();
    assert_eq!((set.len(), hset.len()), (tree.len(), hashed.len()));
    (tree.len(), hashed.len(), tree.keys().map(|k| k.to_string()).collect())
}

#[test]
fn both_work_as_map_keys() {
    let mut a = [0u8; 66]; a[65] = 1;
    let mut b = [0u8; 66]; b[0] = 1;
    let p = as_map_key([P521Pk::from_bytes(b), P521Pk::from_bytes(a), P521Pk::from_bytes(b)]);
    let mut c = [0u8; 48]; c[47] = 1;
    let mut d = [0u8; 48]; d[0] = 1;
    let s = as_map_key([ShrincsPk::from_bytes(d), ShrincsPk::from_bytes(c), ShrincsPk::from_bytes(d)]);
    // two distinct keys each; iteration order is byte order, which is also the order of the hex text
    assert_eq!((p.0, p.1, s.0, s.1), (2, 2, 2, 2));
    assert!(p.2[0] < p.2[1] && s.2[0] < s.2[1]);
    assert!(p.2[0].ends_with("01") && s.2[0].ends_with("01"));
    println!("P521Pk keys in BTreeMap order: {}.. {}..", &p.2[0][..6], &p.2[1][..6]);
    println!("ShrincsPk keys in BTreeMap order: {}.. {}..", &s.2[0][..6], &s.2[1][..6]);
}

fn hex_rules<K: Display + FromStr + PartialEq + Debug>(bytes: usize, name: &str) {
    let lower: String = (0..bytes).map(|i| format!("{:02x}", (i * 7 + 0xab) as u8)).collect();
    let k: K = lower.parse().ok().unwrap();
    assert_eq!(k.to_string(), lower, "{}: Display is the lowercase hex it parsed", name);
    assert_eq!(k.to_string().len(), bytes * 2);
    let upper = lower.to_uppercase();
    let ku: K = upper.parse().ok().expect("uppercase hex parses");
    assert_eq!(ku, k);
    assert_eq!(ku.to_string(), lower, "{}: uppercase input prints lowercase", name);
    let mut rejected = 0;
    for bad in [
        lower[..lower.len() - 2].to_string(),      // one byte short
        lower[..lower.len() - 1].to_string(),      // odd length
        format!("{}00", lower),                    // one byte long
        format!("0x{}", &lower[2..]),              // prefix, same length
        format!(" {}", &lower[1..]),               // leading space, same length
        format!("{}g", &lower[1..]),               // non-hex digit, same length
        String::new(),
    ] {
        assert!(bad.parse::<K>().is_err(), "{}: `{}` must not parse", name, bad);
        rejected += 1;
    }
    println!("{}: {} hex digits, lowercase out, uppercase in accepted, {} malformed strings rejected", name, bytes * 2, rejected);
}

#[test]
fn both_use_fixed_length_hex() {
    hex_rules::<P521Pk>(66, "P521Pk");
    hex_rules::<ShrincsPk>(48, "ShrincsPk");
    // the two lengths do not cross
    let p: String = "ab".repeat(66);
    let s: String = "ab".repeat(48);
    assert!(p.parse::<ShrincsPk>().is_err() && s.parse::<P521Pk>().is_err());
    // the error texts name the scheme
    assert!(format!("{}", s.parse::<P521Pk>().unwrap_err()).contains("invalid P-521 public key"));
    assert!(format!("{}", p.parse::<ShrincsPk>().unwrap_err()).contains("invalid SHRINCS public key"));
}
