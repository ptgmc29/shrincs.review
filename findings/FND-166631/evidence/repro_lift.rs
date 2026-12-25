use core::str::FromStr;
use miniscript::policy::{semantic, Liftable};
use miniscript::{Descriptor, DescriptorPublicKey, Threshold};
use std::sync::Arc;

fn main() {
    let k1 = "02c6047f9441ed7d6d3045406e95c07cd85c778e4b8cef3ca7abac09b95c709ee5";
    let x1 = "50929b74c1a04954b78b4b6035e97a5e078a5a0f28ec96d547bfee9ace803ac0";
    let x2 = "c6047f9441ed7d6d3045406e95c07cd85c778e4b8cef3ca7abac09b95c709ee5";
    let x3 = "f9308a019258c31049344f85f89d5229b531c845836f99b08601f113bce036f9";
    let pq = "ab".repeat(48);

    // 1. Valid 1-of-1 sortedmulti descriptors across wsh, sh, and sh(wsh(...))
    for desc_str in [
        format!("wsh(sortedmulti(1,{k1}))"),
        format!("sh(sortedmulti(1,{k1}))"),
        format!("sh(wsh(sortedmulti(1,{k1})))"),
    ] {
        let desc = Descriptor::<DescriptorPublicKey>::from_str(&desc_str).unwrap();
        desc.sanity_check().unwrap();
        let lifted = desc.lift().unwrap();
        let formatted = lifted.to_string();
        let reparsed = semantic::Policy::<DescriptorPublicKey>::from_str(&formatted);
        println!("CASE {desc_str}:");
        println!("  lifted == normalized? {}", lifted == lifted.clone().normalized());
        println!("  Display:   {formatted}");
        println!("  FromStr:   {reparsed:?}");
        assert!(reparsed.is_err(), "expected FromStr to reject 1-arg and(...)");
    }

    // 2. Compare identical witness scripts: wsh(multi(1, K)) vs wsh(sortedmulti(1, K))
    let d_multi = Descriptor::<DescriptorPublicKey>::from_str(&format!("wsh(multi(1,{k1}))")).unwrap();
    let d_sm = Descriptor::<DescriptorPublicKey>::from_str(&format!("wsh(sortedmulti(1,{k1}))")).unwrap();
    let spk_multi = d_multi.at_derivation_index(0).unwrap().script_pubkey();
    let spk_sm = d_sm.at_derivation_index(0).unwrap().script_pubkey();
    let lift_multi = d_multi.lift().unwrap();
    let lift_sm = d_sm.lift().unwrap();
    println!("COMPARE wsh(multi(1,K)) vs wsh(sortedmulti(1,K)):");
    println!("  identical script_pubkey: {}", spk_multi == spk_sm);
    println!("  multi lift Display:      {}", lift_multi);
    println!("  sortedmulti lift Display:{}", lift_sm);
    println!("  lifted equal?            {}", lift_multi == lift_sm);
    println!("  normalized equal?        {}", lift_multi == lift_sm.clone().normalized());
    assert_eq!(spk_multi, spk_sm);
    assert_ne!(lift_multi, lift_sm);
    assert_eq!(lift_multi, lift_sm.normalized());

    // 3. Tr::lift omits .normalized() (nested or, uncollapsed TRIVIAL on 0xc2 mux, uncollapsed UNSATISFIABLE)
    let tr_mux = Descriptor::<DescriptorPublicKey>::from_str(&format!(
        "tr({x1},{{pk({x2}),pk_mux(shrincs({pq}))}})"
    )).unwrap();
    let tr_mux_lift = tr_mux.lift().unwrap();
    println!("TR MUX tr(NUMS,{{pk(X2),pk_mux(shrincs)}}):");
    println!("  TapTree::lift via Tr::lift Display: {}", tr_mux_lift);
    println!("  is_trivial():                       {}", tr_mux_lift.is_trivial());
    println!("  normalized Display:                 {}", tr_mux_lift.clone().normalized());
    println!("  normalized.is_trivial():            {}", tr_mux_lift.clone().normalized().is_trivial());
    assert!(!tr_mux_lift.is_trivial());
    assert!(tr_mux_lift.clone().normalized().is_trivial());

    let tr_two = Descriptor::<DescriptorPublicKey>::from_str(&format!(
        "tr({x1},{{pk({x2}),pk({x3})}})"
    )).unwrap();
    let tr_two_lift = tr_two.lift().unwrap();
    println!("TR 2-LEAF tr(X1,{{pk(X2),pk(X3)}}):");
    println!("  Tr::lift Display:   {}", tr_two_lift);
    println!("  normalized Display: {}", tr_two_lift.clone().normalized());
    assert_ne!(tr_two_lift, tr_two_lift.clone().normalized());

    // 4. Direct semantic::Policy::Thresh(1, [X]) Display -> FromStr failure
    let single = semantic::Policy::Thresh(
        Threshold::new(1, vec![Arc::new(semantic::Policy::Key("A".to_string()))]).unwrap()
    );
    let s = single.to_string();
    let r = semantic::Policy::<String>::from_str(&s);
    println!("DIRECT Thresh(1, [Key(A)]): Display={s:?}, FromStr={r:?}");
    assert_eq!(s, "and(pk(A))");
    assert!(r.is_err());

    println!("ALL ASSERTIONS PASSED");
}
