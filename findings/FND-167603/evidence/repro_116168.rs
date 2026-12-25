use std::str::FromStr;
use miniscript::{
    bitcoin::{PublicKey, XOnlyPublicKey},
    descriptor::mr::{Mr, MrLeaf, MrTree, MR_MAX_DEPTH},
    miniscript::analyzable::{AnalysisError, ExtParams},
    Descriptor, DescriptorPublicKey, Miniscript, Segwitv0, Tap,
};

fn build_mr_chain(leaf: &MrLeaf, depth: usize) -> MrTree {
    let mut tree = MrTree::leaf(leaf.clone());
    for _ in 0..depth {
        tree = MrTree::combine(tree, MrTree::leaf(leaf.clone()));
    }
    tree
}

fn main() {
    // Part A: Verify TASK-116168 boundary — Mr::new accepts height 128 and rejects height 129
    let p521_hex = format!("00{}", "11".repeat(65));
    let mr_leaf = MrLeaf::from_str(&format!("pk_mr(p521({p521_hex}))")).unwrap();
    let t128 = build_mr_chain(&mr_leaf, MR_MAX_DEPTH);
    assert_eq!(t128.height(), 128);
    let mr128 = Mr::<DescriptorPublicKey>::new(t128).expect("height 128 must succeed");
    assert_eq!(mr128.tree().height(), 128);
    let t129 = build_mr_chain(&mr_leaf, MR_MAX_DEPTH + 1);
    assert_eq!(t129.height(), 129);
    let err129 = Mr::<DescriptorPublicKey>::new(t129).unwrap_err();
    assert!(matches!(err129, miniscript::Error::MaxRecursiveDepthExceeded));
    println!("0. Mr::new boundary: height 128 => Ok, height 129 => Err({err129:?})");

    // Part B: Miniscript::from_str rejects RawPkH via ExtParams::sane()
    let raw_hash = "0000000000000000000000000000000000000000";
    let expr = format!("c:expr_raw_pkh({raw_hash})");
    let err_from_str = Miniscript::<PublicKey, Segwitv0>::from_str(&expr).unwrap_err();
    println!("1. Miniscript::from_str(\"{expr}\") => Err({err_from_str})");
    assert!(matches!(
        err_from_str,
        miniscript::Error::AnalysisError(AnalysisError::ContainsRawPkh)
    ));

    // Part C: Miniscript::sanity_check() omits contains_raw_pkh() enforced by ExtParams::sane()
    let ms = Miniscript::<PublicKey, Segwitv0>::from_str_ext(&expr, &ExtParams::allow_all())
        .expect("allow_all parses RawPkH");
    assert!(ms.contains_raw_pkh());
    assert_eq!(ms.ext_check(&ExtParams::sane()), Err(AnalysisError::ContainsRawPkh));
    assert_eq!(ms.sanity_check(), Ok(()));
    println!("2. Segwitv0 ms: ext_check(&ExtParams::sane()) => Err(ContainsRawPkh), sanity_check() => Ok(())");

    let ms_tap = Miniscript::<XOnlyPublicKey, Tap>::from_str_ext(&expr, &ExtParams::allow_all())
        .expect("allow_all parses Tap RawPkH");
    assert!(ms_tap.contains_raw_pkh());
    assert_eq!(ms_tap.ext_check(&ExtParams::sane()), Err(AnalysisError::ContainsRawPkh));
    assert_eq!(ms_tap.sanity_check(), Ok(()));
    println!("3. Tap ms:      ext_check(&ExtParams::sane()) => Err(ContainsRawPkh), sanity_check() => Ok(())");

    // Part D: Descriptor::from_str + sanity_check() accept wsh/sh/sh(wsh)/bare RawPkH,
    //         while tr() rejects the exact same fragment via Miniscript::from_str
    let xonly = "79be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798";
    let tr_err = Descriptor::<DescriptorPublicKey>::from_str(&format!("tr({xonly},{expr})"))
        .unwrap_err();
    println!("4. Descriptor::from_str(\"tr({xonly},{expr})\") => Err({tr_err})");
    assert!(matches!(
        tr_err,
        miniscript::Error::AnalysisError(AnalysisError::ContainsRawPkh)
    ));

    for d_str in [
        format!("wsh({expr})"),
        format!("sh({expr})"),
        format!("sh(wsh({expr}))"),
        format!("{expr}"),
    ] {
        let desc = Descriptor::<DescriptorPublicKey>::from_str(&d_str)
            .expect("Descriptor::from_str unexpectedly succeeds with RawPkH");
        assert!(desc.sanity_check().is_ok());
        println!("5. Descriptor::from_str(\"{d_str}\") => Ok; sanity_check() => Ok(())");
    }

    // Part E: Encoding the "sane" wsh(c:expr_raw_pkh(...)) and parsing back via Miniscript::parse fails
    let wsh = Descriptor::<PublicKey>::from_str(&format!("wsh({expr})")).unwrap();
    assert!(wsh.sanity_check().is_ok());
    let script = wsh.explicit_script().unwrap();
    let parse_res = Miniscript::<PublicKey, Segwitv0>::parse(&script);
    println!("6. Miniscript::parse(&wsh.explicit_script()) => {parse_res:?}");
    assert!(matches!(
        parse_res,
        Err(miniscript::Error::AnalysisError(AnalysisError::ContainsRawPkh))
    ));

    println!("ALL_ASSERTIONS_PASSED");
}
