// Whole-program wrapper: exports the secret-handling and public entry points of the
// pinned fastp crate on both curves, so that the linked wasm32 module contains every
// function they reach (fastp, core, alloc, std), inlined as in a real browser build.
use fastp::*;

fn run<const L: usize>(d: &[u8; L], k: &[u8; L], peer: &Point<L>, digest: &[u8], out: &mut [u8]) -> u32 {
    let mut storage = vec![0u64; CURVE_WORDS];
    let work = &mut Work::new();
    let Ok(c) = Curve::<L>::new(&mut storage, work, Cpu::detect()) else { return 1 };
    let d = Secret(*d);
    let mut r = 0;
    if let Ok(p) = c.public_key(work, &d) { r |= 2; let _ = core::hint::black_box(p); }
    if let Ok(s) = c.sign(work, &d, &Secret(*k), digest) {
        r |= 4;
        let _ = core::hint::black_box(&s);
        if let Ok(p) = c.public_key(work, &d) { if c.verify(work, &p, digest, &s).is_ok() { r |= 8; } }
    }
    let mut shared = Secret([0u8; L]);
    if c.ecdh(work, &mut shared, &d, peer, &Secret([7u8; 32])).is_ok() { r |= 16; }
    let n = out.len().min(L);
    out[..n].copy_from_slice(&shared.0[..n]);
    r
}

#[no_mangle]
pub extern "C" fn p521_all(d: *const u8, k: *const u8, peer: *const u8, digest: *const u8, dl: usize, out: *mut u8) -> u32 {
    unsafe {
        run::<66>(&*(d as *const [u8; 66]), &*(k as *const [u8; 66]), &*(peer as *const Point<66>),
                  core::slice::from_raw_parts(digest, dl), core::slice::from_raw_parts_mut(out, 66))
    }
}

#[no_mangle]
pub extern "C" fn p384_all(d: *const u8, k: *const u8, peer: *const u8, digest: *const u8, dl: usize, out: *mut u8) -> u32 {
    unsafe {
        run::<48>(&*(d as *const [u8; 48]), &*(k as *const [u8; 48]), &*(peer as *const Point<48>),
                  core::slice::from_raw_parts(digest, dl), core::slice::from_raw_parts_mut(out, 48))
    }
}
