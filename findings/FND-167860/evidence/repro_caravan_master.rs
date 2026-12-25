use bdk_wallet::bitcoin::Network;
use bdk_wallet::export::CaravanExport;
use bdk_wallet::Wallet;
use std::str::FromStr;

fn main() {
    // Valid BIP-380 P2WSH 2-of-2 sortedmulti with root-origin xpubs ([xfp]xpub.../0/*, empty origin path)
    let ext = "wsh(sortedmulti(2,[119dbcab]xpub6ERApfZwUNrhLCkDtcHTcxd75RbzS1ed54G1LkBUHQVHQKqhMkhgbmJbZRkrgZw4koxb5JaHWkY4ALHY2grBGRjaDMzQLcgJvLJuZZvRcEL/0/*,[e650dc93]xpub6ERApfZwUNrhLCkDtcHTcxd75RbzS1ed54G1LkBUHQVHQKqhMkhgbmJbZRkrgZw4koxb5JaHWkY4ALHY2grBGRjaDMzQLcgJvLJuZZvRcEL/0/*))";
    let int = "wsh(sortedmulti(2,[119dbcab]xpub6ERApfZwUNrhLCkDtcHTcxd75RbzS1ed54G1LkBUHQVHQKqhMkhgbmJbZRkrgZw4koxb5JaHWkY4ALHY2grBGRjaDMzQLcgJvLJuZZvRcEL/1/*,[e650dc93]xpub6ERApfZwUNrhLCkDtcHTcxd75RbzS1ed54G1LkBUHQVHQKqhMkhgbmJbZRkrgZw4koxb5JaHWkY4ALHY2grBGRjaDMzQLcgJvLJuZZvRcEL/1/*))";

    let wallet = Wallet::create(ext, int)
        .network(Network::Bitcoin)
        .create_wallet_no_persist()
        .expect("valid root-origin sortedmulti wallet");

    let export = CaravanExport::export_wallet(&wallet, "Root Multisig")
        .expect("export_wallet succeeds on root-origin sortedmulti");
    let json = export.to_string();
    println!("Exported JSON:\n{json}");
    println!("key0 bip32_path Display: {:?}", export.extended_public_keys[0].bip32_path.to_string());

    // 1. Direct to_descriptors() fails on the freshly exported CaravanExport
    let direct_res = export.to_descriptors();
    println!("export.to_descriptors(): {:?}", direct_res);
    assert_eq!(direct_res, Err("Failed to create DescriptorPublicKey"));

    // 2. JSON round-trip CaravanExport::from_str(&json) — check if JSON itself is malformed ("m/")!
    let json_res = CaravanExport::from_str(&json);
    println!("CaravanExport::from_str(&export.to_string()): {:?}", json_res.as_ref().err());

    // 3. Importing valid Caravan JSON with "bip32Path": "m" parses, then to_descriptors() fails!
    let valid_m_json = json.replace("\"m/\"", "\"m\"");
    let parsed_m = CaravanExport::from_str(&valid_m_json).expect("Caravan JSON with bip32Path='m' parses");
    assert!(parsed_m.extended_public_keys[0].bip32_path.is_empty());
    let m_res = parsed_m.to_descriptors();
    println!("parsed_m.to_descriptors(): {:?}", m_res);
    assert_eq!(m_res, Err("Failed to create DescriptorPublicKey"));

    // 4. Control: non-empty bip32_path round-trips cleanly
    let ext_ok = "wsh(sortedmulti(2,[119dbcab/48h/0h/0h/2h]xpub6ERApfZwUNrhLCkDtcHTcxd75RbzS1ed54G1LkBUHQVHQKqhMkhgbmJbZRkrgZw4koxb5JaHWkY4ALHY2grBGRjaDMzQLcgJvLJuZZvRcEL/0/*,[e650dc93/48h/0h/0h/2h]xpub6ERApfZwUNrhLCkDtcHTcxd75RbzS1ed54G1LkBUHQVHQKqhMkhgbmJbZRkrgZw4koxb5JaHWkY4ALHY2grBGRjaDMzQLcgJvLJuZZvRcEL/0/*))";
    let int_ok = "wsh(sortedmulti(2,[119dbcab/48h/0h/0h/2h]xpub6ERApfZwUNrhLCkDtcHTcxd75RbzS1ed54G1LkBUHQVHQKqhMkhgbmJbZRkrgZw4koxb5JaHWkY4ALHY2grBGRjaDMzQLcgJvLJuZZvRcEL/1/*,[e650dc93/48h/0h/0h/2h]xpub6ERApfZwUNrhLCkDtcHTcxd75RbzS1ed54G1LkBUHQVHQKqhMkhgbmJbZRkrgZw4koxb5JaHWkY4ALHY2grBGRjaDMzQLcgJvLJuZZvRcEL/1/*))";
    let w_ok = Wallet::create(ext_ok, int_ok).network(Network::Bitcoin).create_wallet_no_persist().unwrap();
    let e_ok = CaravanExport::export_wallet(&w_ok, "OK").unwrap();
    let e_ok2 = CaravanExport::from_str(&e_ok.to_string()).unwrap();
    assert!(e_ok2.to_descriptors().is_ok());
    println!("Control non-empty bip32Path: export -> JSON -> from_str -> to_descriptors SUCCEEDS");

    println!("ALL_ASSERTIONS_PASSED");
}
