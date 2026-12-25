// Real-tool check: does the pinned FileStateStore hand out an already-used SHRINCS counter after its
// state directory is restored from an older copy? Synthetic keys only.
//
// Every line prints the counters issued before the snapshot, issued after the snapshot but before the
// restore, and the counter returned after the restore, so each case can be read without guessing.
//
// Control A (normal use): counters 0, 1, 2 come out in order.
// Control B (newest copy, no rollback): snapshot at next=2, nothing issued after it, restore: next is 2.
// Claim 1 (rollback): snapshot at next=1, counter 1 issued, restore: counter 1 is issued again.
// Claim 2 (second rollback): snapshot at next=2, counter 2 issued, restore: counter 2 is issued again.
// Control C (tampered counter, checksum kept): the store reports the file as corrupt.
// Control D (file moved to another key's name): the store reports the file as corrupt.
// Control E (exhausted key): before the restore, reserve returns no counter; after a restore of a copy
//           taken before the exhaustion, reserve issues counter 1 again.
use bdk_wallet::shrincs::{FileStateStore, PublicKey, StateStore, Structure};
use std::fmt::Debug;
use std::fs;
use std::path::{Path, PathBuf};

fn copy_dir(from: &Path, to: &Path) {
    let _ = fs::remove_dir_all(to);
    fs::create_dir_all(to).unwrap();
    for entry in fs::read_dir(from).unwrap() {
        let entry = entry.unwrap();
        if entry.file_type().unwrap().is_file() {
            fs::copy(entry.path(), to.join(entry.file_name())).unwrap();
        }
    }
}

fn state_file(dir: &Path) -> PathBuf {
    fs::read_dir(dir)
        .unwrap()
        .map(|e| e.unwrap().path())
        .find(|p| p.extension().is_some_and(|x| x == "state"))
        .expect("a .state file")
}

// Shows a result without the scratch directory in it.
fn show<T: Debug, E: std::fmt::Display>(r: &Result<T, E>, scratch: &Path) -> String {
    match r {
        Ok(v) => format!("Ok({v:?})"),
        Err(e) => format!(
            "Err({})",
            e.to_string()
                .replace(scratch.to_string_lossy().as_ref(), "<scratch>")
        ),
    }
}

fn main() {
    let scratch = std::env::temp_dir().join(format!("fss-restore-{}", std::process::id()));
    let structure = Structure::unbalanced(2);
    let key = PublicKey::from_bytes([7u8; 48]);
    let other = PublicKey::from_bytes([9u8; 48]);
    let mut ok = true;

    // Control A: normal use.
    {
        let dir = scratch.join("a");
        let mut s = FileStateStore::open(&dir).unwrap();
        s.register(&key).unwrap();
        let got: Vec<_> = (0..3)
            .map(|_| s.reserve(&key, structure).unwrap())
            .collect();
        println!("control A normal use: reserve x3 = {:?}", got);
        ok &= got == vec![Some(0), Some(1), Some(2)];
    }

    // Control B: newest copy, no rollback. Snapshot at next=2, nothing issued after it.
    {
        let live = scratch.join("b-live");
        let snap = scratch.join("b-snap");
        let mut s = FileStateStore::open(&live).unwrap();
        s.register(&key).unwrap();
        let before_snap = vec![
            s.reserve(&key, structure).unwrap(),
            s.reserve(&key, structure).unwrap(),
        ];
        copy_dir(&live, &snap);
        let after_snap_before_restore: Vec<Option<u64>> = vec![];
        copy_dir(&snap, &live);
        let mut reopened = FileStateStore::open(&live).unwrap();
        let after_restore = reopened.reserve(&key, structure);
        let reused = matches!(&after_restore, Ok(Some(m)) if before_snap.contains(&Some(*m)));
        ok &= matches!(after_restore, Ok(Some(2)));
        println!(
            "control B (newest copy, no rollback): before_snap={:?}, after_snap_before_restore={:?}, after_restore={}, reused={}",
            before_snap,
            after_snap_before_restore,
            show(&after_restore, &scratch),
            reused
        );
    }

    // Claim 1: a restored older copy (snapshot at next=1).
    {
        let live = scratch.join("c-live");
        let snap = scratch.join("c-snap");
        let mut s = FileStateStore::open(&live).unwrap();
        s.register(&key).unwrap();
        let before_snap = vec![s.reserve(&key, structure).unwrap()];
        copy_dir(&live, &snap);
        let after_snap_before_restore = vec![s.reserve(&key, structure).unwrap()];
        let state_before_restore = s.state(&key);
        copy_dir(&snap, &live);
        let mut reopened = FileStateStore::open(&live).unwrap();
        let state_after_restore = reopened.state(&key);
        let after_restore = reopened.reserve(&key, structure);
        let reused =
            matches!(&after_restore, Ok(Some(m)) if after_snap_before_restore.contains(&Some(*m)));
        println!(
            "claim 1 (rollback): before_snap={:?}, after_snap_before_restore={:?}, state_before_restore={}, state_after_restore={}, after_restore={}, reused={}",
            before_snap,
            after_snap_before_restore,
            show(&state_before_restore, &scratch),
            show(&state_after_restore, &scratch),
            show(&after_restore, &scratch),
            reused
        );
    }

    // Claim 2: a second rollback (snapshot at next=2, counter 2 issued, then restored).
    {
        let live = scratch.join("d-live");
        let snap = scratch.join("d-snap");
        let mut s = FileStateStore::open(&live).unwrap();
        s.register(&key).unwrap();
        let before_snap = vec![
            s.reserve(&key, structure).unwrap(),
            s.reserve(&key, structure).unwrap(),
        ];
        copy_dir(&live, &snap);
        let after_snap_before_restore = vec![s.reserve(&key, structure).unwrap()];
        copy_dir(&snap, &live);
        let mut reopened = FileStateStore::open(&live).unwrap();
        let after_restore = reopened.reserve(&key, structure);
        let reused =
            matches!(&after_restore, Ok(Some(m)) if after_snap_before_restore.contains(&Some(*m)));
        println!(
            "claim 2 (second rollback): before_snap={:?}, after_snap_before_restore={:?}, after_restore={}, reused={}",
            before_snap,
            after_snap_before_restore,
            show(&after_restore, &scratch),
            reused
        );
    }

    // Control C: tampered counter with the checksum kept.
    {
        let dir = scratch.join("e");
        let mut s = FileStateStore::open(&dir).unwrap();
        s.register(&key).unwrap();
        let _ = s.reserve(&key, structure).unwrap();
        let file = state_file(&dir);
        let text = fs::read_to_string(&file).unwrap();
        let tampered = text.replace("state next 1", "state next 0");
        assert_ne!(text, tampered, "record format changed");
        fs::write(&file, tampered).unwrap();
        let r = FileStateStore::open(&dir).unwrap().state(&key);
        println!("control C tampered counter: state = {}", show(&r, &scratch));
        ok &= r.is_err();
    }

    // Control D: file moved to another key's name.
    {
        let dir = scratch.join("f");
        let mut s = FileStateStore::open(&dir).unwrap();
        s.register(&key).unwrap();
        let file = state_file(&dir);
        fs::copy(&file, dir.join(format!("{other}.state"))).unwrap();
        let r = FileStateStore::open(&dir).unwrap().state(&other);
        println!("control D other key's name: state = {}", show(&r, &scratch));
        ok &= r.is_err();
    }

    // Control E: an exhausted key stays exhausted, and a restored copy from before the exhaustion does not undo it.
    {
        let live = scratch.join("g-live");
        let snap = scratch.join("g-snap");
        let mut s = FileStateStore::open(&live).unwrap();
        s.register(&key).unwrap();
        let before_snap = vec![s.reserve(&key, structure).unwrap()];
        copy_dir(&live, &snap); // copy taken at next = 1, no exhaustion marker yet
        let issued_after_snap = vec![s.reserve(&key, structure).unwrap()];
        s.mark_exhausted(&key).unwrap();
        let reserve_after_exhaust = s.reserve(&key, structure);
        ok &= matches!(reserve_after_exhaust, Ok(None));
        copy_dir(&snap, &live); // restore the pre-exhaustion copy: the marker file is gone
        let mut reopened = FileStateStore::open(&live).unwrap();
        let state_after_restore = reopened.state(&key);
        let reserve_after_restore = reopened.reserve(&key, structure);
        let reused =
            matches!(&reserve_after_restore, Ok(Some(m)) if issued_after_snap.contains(&Some(*m)));
        println!(
            "control E (exhausted key, pre-exhaustion copy restored): before_snap={:?}, issued_after_snap={:?}, reserve_after_exhaust={}, state_after_restore={}, reserve_after_restore={}, reused={}",
            before_snap,
            issued_after_snap,
            show(&reserve_after_exhaust, &scratch),
            show(&state_after_restore, &scratch),
            show(&reserve_after_restore, &scratch),
            reused
        );
    }

    println!("controls: {}", if ok { "PASS" } else { "FAIL" });
    let _ = fs::remove_dir_all(&scratch);
    if !ok {
        std::process::exit(1);
    }
}
