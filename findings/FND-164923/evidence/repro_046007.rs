use std::env;
use std::fs;
use std::os::unix::fs::PermissionsExt;
use std::path::Path;
use bdk_shrincs::{PublicKey, Structure};
use bdk_wallet::shrincs::{FileStateStore, KeyState, StateStore};

fn mode(p: &Path) -> u32 {
    fs::metadata(p).unwrap().permissions().mode() & 0o777
}

fn main() {
    let base = env::temp_dir().join(format!("repro_046007_{}", std::process::id()));
    let _ = fs::remove_dir_all(&base);
    let cwd_a = base.join("cwd_a");
    let cwd_b = base.join("cwd_b");
    let cwd_ctrl = base.join("cwd_ctrl");
    fs::create_dir_all(&cwd_a).unwrap();
    fs::create_dir_all(&cwd_b).unwrap();
    fs::create_dir_all(&cwd_ctrl).unwrap();

    let key = PublicKey::from_bytes([0xab; 48]);
    let structure = Structure::balanced(4).unwrap();

    // 1. Verify PublicKey::Display filename properties (safe axis)
    let mut keys = vec![
        PublicKey::from_bytes([0x00; 48]),
        PublicKey::from_bytes([0xff; 48]),
        PublicKey::from_bytes([0xab; 48]),
    ];
    let mut seq = [0u8; 48];
    for (i, b) in seq.iter_mut().enumerate() { *b = i as u8; }
    keys.push(PublicKey::from_bytes(seq));
    for k in &keys {
        let s = format!("{k}");
        assert_eq!(s.len(), 96);
        assert!(s.bytes().all(|b| matches!(b, b'0'..=b'9' | b'a'..=b'f')));
    }
    println!("[PASS-SAFE] PublicKey::Display produces 96 lowercase ASCII hex chars (max filename <key>.exhausted = 106 bytes)");

    // 2. Control: absolute path survives set_current_dir without drift
    env::set_current_dir(&cwd_ctrl).unwrap();
    let abs_dir = cwd_ctrl.join("abs_store");
    let mut ctrl_store = FileStateStore::open(&abs_dir).unwrap();
    ctrl_store.register(&key).unwrap();
    let c0 = ctrl_store.reserve(&key, structure).unwrap();
    env::set_current_dir(&cwd_b).unwrap();
    let ctrl_state = ctrl_store.state(&key).unwrap();
    let c1 = ctrl_store.reserve(&key, structure).unwrap();
    assert_eq!(c0, Some(0));
    assert_eq!(ctrl_state, Some(KeyState::Next(1)));
    assert_eq!(c1, Some(1));
    println!("[CONTROL-OK] Absolute path: reserve before chdir={c0:?}, state after chdir={ctrl_state:?}, reserve after chdir={c1:?}");

    // 3. Bug 1: Relative path drift after set_current_dir
    env::set_current_dir(&cwd_a).unwrap();
    let mut rel_store = FileStateStore::open(Path::new("state_dir")).unwrap();
    rel_store.register(&key).unwrap();
    let r0 = rel_store.reserve(&key, structure).unwrap();
    let r1 = rel_store.reserve(&key, structure).unwrap();
    assert_eq!(r0, Some(0));
    assert_eq!(r1, Some(1));
    println!("[BUG1-STEP1] Opened FileStateStore::open(\"state_dir\") in cwd_a; reserved counters: {r0:?}, {r1:?}");

    // Now process changes CWD to cwd_b where a fresh/empty state_dir exists
    fs::create_dir_all(cwd_b.join("state_dir")).unwrap();
    env::set_current_dir(&cwd_b).unwrap();
    let state_in_b = rel_store.state(&key).unwrap();
    let reserve_in_b = rel_store.reserve(&key, structure).unwrap();
    println!("[BUG1-STEP2] After set_current_dir(cwd_b) on SAME FileStateStore handle: state()={state_in_b:?}, reserve()={reserve_in_b:?} (silently appears unregistered!)");
    assert_eq!(state_in_b, None);
    assert_eq!(reserve_in_b, None);

    // Re-registering on the SAME handle succeeds in cwd_b and reissues counter 0!
    rel_store.register(&key).unwrap();
    let r0_dup = rel_store.reserve(&key, structure).unwrap();
    println!("[BUG1-STEP3] Same FileStateStore handle in cwd_b allowed register(&key) again and returned counter={r0_dup:?} (duplicate counter 0!)");
    assert_eq!(r0_dup, Some(0));

    // Original cwd_a/state_dir/<key>.state still has next 2, cwd_b/state_dir/<key>.state has next 1
    let a_content = fs::read_to_string(cwd_a.join("state_dir").join(format!("{key}.state"))).unwrap();
    let b_content = fs::read_to_string(cwd_b.join("state_dir").join(format!("{key}.state"))).unwrap();
    println!("[BUG1-FILES] cwd_a state line: {}", a_content.lines().nth(2).unwrap());
    println!("[BUG1-FILES] cwd_b state line: {}", b_content.lines().nth(2).unwrap());

    // 4. Bug 2: Default umask permissions & silent chmod 0600 stripping on reserve()
    let perm_dir = base.join("perm_store");
    let mut perm_store = FileStateStore::open(&perm_dir).unwrap();
    perm_store.register(&key).unwrap();
    let state_file = perm_dir.join(format!("{key}.state"));
    let dir_mode = mode(&perm_dir);
    let init_state_mode = mode(&state_file);
    println!("[BUG2-INIT] Under current process umask: dir mode={dir_mode:04o}, .state mode={init_state_mode:04o}");

    // Operator explicitly restricts .state to 0600
    fs::set_permissions(&state_file, fs::Permissions::from_mode(0o600)).unwrap();
    let restricted_mode = mode(&state_file);
    assert_eq!(restricted_mode, 0o600);
    println!("[BUG2-CHMOD] Operator set .state permissions to {restricted_mode:04o}");

    // Next reserve() calls File::create(&tmp) + fs::rename(&tmp, &path), stripping 0600!
    let c_perm = perm_store.reserve(&key, structure).unwrap();
    let after_reserve_mode = mode(&state_file);
    println!("[BUG2-AFTER-RESERVE] After reserve()={c_perm:?}: .state mode reverted to {after_reserve_mode:04o} (0600 silently stripped!)");
    assert_ne!(after_reserve_mode, 0o600);

    // Exhausted marker also inherits default umask
    perm_store.mark_exhausted(&key).unwrap();
    let exh_file = perm_dir.join(format!("{key}.exhausted"));
    let exh_mode = mode(&exh_file);
    println!("[BUG2-EXHAUSTED] .exhausted marker created with mode={exh_mode:04o}");

    // Cleanup
    env::set_current_dir(&base).ok();
    let _ = fs::remove_dir_all(&base);
}
