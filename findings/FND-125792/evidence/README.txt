recover_cost.py           Python 3, uses bip-XXXX/impl/shrincs.py of SHRINCS/bips at 7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de
                          (blob 414ed01cf03ab909cc4c3e1e248b890a33d9b04b). Run: python3 -I recover_cost.py <dir with shrincs.py>
recover_cost_log.txt      its output; wall times vary between runs, compression counts do not
yuvadm_deep_key.rs        Rust, main.rs of a crate with one dependency: shrincs = { path = <yuvadm/shrincs at fa5eb85a664562efc74a50a99b69e4cdf71819ca> }
yuvadm_deep_key_log.txt   its output (rustc 1.100.1, sha2 0.10.9 from the repository's Cargo.lock); times vary between runs
Compressions are counted per hash input as floor((len + 8) / 64) + 1, with no reuse of the state after a shared first block.
