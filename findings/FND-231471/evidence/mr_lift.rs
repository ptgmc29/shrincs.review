// Does Descriptor::lift collapse every mr() descriptor to Semantic::Trivial, whatever k and the
// number of leaves? Control: wsh() and tr() descriptors with real keys lift to Key atoms.
use std::str::FromStr;
use miniscript::descriptor::DescriptorPublicKey;
use miniscript::policy::{Liftable, Semantic};
use miniscript::Descriptor;

fn shrincs(tag: u8) -> String { format!("{:02x}", tag).repeat(48) }
fn p521(tag: u8) -> String { format!("00{}", format!("{:02x}", tag).repeat(65)) }
const SECP_1: &str = "79be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798";
const SECP_2: &str = "c6047f9441ed7d6d3045406e95c07cd85c778e4b8cef3ca7abac09b95c709ee5";

#[test]
fn mr_lift_is_trivial_for_every_shape() {
    // Single-leaf trees are refused at parse ("spendable by anyone"), so each leaf shape is paired.
    let other = format!("pk_mr(p521({}))", p521(9));
    let leaves = vec![
        format!("pk_mr(shrincs({}))", shrincs(1)),
        format!("multi_mr(1,shrincs({}),shrincs({}))", shrincs(1), shrincs(2)),
        format!("multi_mr(2,shrincs({}),shrincs({}),shrincs({}))", shrincs(1), shrincs(2), shrincs(3)),
        format!("multi_mr(3,shrincs({}),shrincs({}),shrincs({}))", shrincs(1), shrincs(2), shrincs(3)),
    ];
    let mut cases: Vec<String> = leaves.iter().map(|l| format!("mr({{{},{}}})", l, other)).collect();
    cases.push(format!("mr({{pk_mr(shrincs({})),{{multi_mr(2,shrincs({}),shrincs({})),pk_mr(p521({}))}}}})", shrincs(1), shrincs(2), shrincs(3), p521(4)));
    cases.push(format!("mr({{{{multi_mr(3,shrincs({}),shrincs({}),shrincs({})),multi_mr(2,shrincs({}),shrincs({}))}},{{pk_mr(p521({})),multi_mr(3,shrincs({}),shrincs({}),shrincs({}))}}}})", shrincs(1), shrincs(2), shrincs(3), shrincs(4), shrincs(5), p521(6), shrincs(7), shrincs(8), shrincs(9)));
    for s in &cases {
        let d = Descriptor::<DescriptorPublicKey>::from_str(s).expect(s);
        let lifted = d.lift().expect("lift");
        println!("{:>3} chars, leaves {:?}: lift = {:?}; n_keys {}; minimum_n_keys {:?}; relative timelocks {:?}",
            s.len(), s.matches("_mr(").count(), lifted, lifted.n_keys(), lifted.minimum_n_keys(), lifted.relative_timelocks());
        assert_eq!(lifted, Semantic::Trivial, "{}", s);
    }
}

#[test]
fn control_wsh_and_tr_keep_keys() {
    for s in [
        format!("wsh(multi(2,02{},02{}))", SECP_1, SECP_2),
        format!("tr({},pk({}))", SECP_1, SECP_2),
    ] {
        let d = Descriptor::<DescriptorPublicKey>::from_str(&s).expect(&s);
        let lifted = d.lift().expect("lift");
        println!("control {}: lift = {:?}; n_keys {}", &s[..3], lifted, lifted.n_keys());
        assert_ne!(lifted, Semantic::Trivial);
        assert!(lifted.n_keys() >= 1);
    }
}
