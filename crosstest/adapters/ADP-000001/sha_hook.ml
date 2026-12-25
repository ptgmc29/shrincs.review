(* Pure-OCaml Int32 FIPS 180-4 SHA-256 accelerator hook for ShrincsExt.spec_ext.
 *
 * Original implementation written for ADP-000001 (MIT License).
 * Default backend is native Int32 FIPS 180-4; --self-test cross-checks 7
 * boundary inputs (0, 3, 55, 56, 64, 119, 200 bytes) against
 * Shrincs_spec.ext_sha256_rocq (extracted from ShrincsExt.sha256_ext.sha256_bytes,
 * whose wadd32/wnot32 rewrites are proved equal to mathcomp ops in equiv_check.v).
 * Passing --sha256-backend=extracted executes ext_sha256_rocq directly. *)

let k = [|
  0x428a2f98l; 0x71374491l; 0xb5c0fbcfl; 0xe9b5dba5l;
  0x3956c25bl; 0x59f111f1l; 0x923f82a4l; 0xab1c5ed5l;
  0xd807aa98l; 0x12835b01l; 0x243185bel; 0x550c7dc3l;
  0x72be5d74l; 0x80deb1fel; 0x9bdc06a7l; 0xc19bf174l;
  0xe49b69c1l; 0xefbe4786l; 0x0fc19dc6l; 0x240ca1ccl;
  0x2de92c6fl; 0x4a7484aal; 0x5cb0a9dcl; 0x76f988dal;
  0x983e5152l; 0xa831c66dl; 0xb00327c8l; 0xbf597fc7l;
  0xc6e00bf3l; 0xd5a79147l; 0x06ca6351l; 0x14292967l;
  0x27b70a85l; 0x2e1b2138l; 0x4d2c6dfcl; 0x53380d13l;
  0x650a7354l; 0x766a0abbl; 0x81c2c92el; 0x92722c85l;
  0xa2bfe8a1l; 0xa81a664bl; 0xc24b8b70l; 0xc76c51a3l;
  0xd192e819l; 0xd6990624l; 0xf40e3585l; 0x106aa070l;
  0x19a4c116l; 0x1e376c08l; 0x2748774cl; 0x34b0bcb5l;
  0x391c0cb3l; 0x4ed8aa4al; 0x5b9cca4fl; 0x682e6ff3l;
  0x748f82eel; 0x78a5636fl; 0x84c87814l; 0x8cc70208l;
  0x90befffal; 0xa4506cebl; 0xbef9a3f7l; 0xc67178f2l;
|]

let z_byte_table : Big_int_Z.big_int array =
  Array.init 256 (fun i -> Big_int_Z.big_int_of_int i)

let w_scratch = Array.make 64 0l
let buf_scratch = ref (Bytes.create 1024)

let ensure_buf n =
  if Bytes.length !buf_scratch < n then
    buf_scratch := Bytes.create (max n (Bytes.length !buf_scratch * 2));
  !buf_scratch

let rotr x n =
  Int32.logor (Int32.shift_right_logical x n) (Int32.shift_left x (32 - n))

let sha256_native_big_int (xs : Big_int_Z.big_int list) : Big_int_Z.big_int list =
  let len = List.length xs in
  let pad_zeros = (55 - (len mod 64) + 64) mod 64 in
  let total = len + 1 + pad_zeros + 8 in
  let buf = ensure_buf total in
  let rec fill i = function
    | [] -> ()
    | z :: rest ->
        Bytes.unsafe_set buf i (Char.unsafe_chr (Big_int_Z.int_of_big_int z land 0xff));
        fill (i + 1) rest
  in
  fill 0 xs;
  Bytes.unsafe_set buf len '\x80';
  if pad_zeros > 0 then Bytes.fill buf (len + 1) pad_zeros '\000';
  let bit_len = Int64.mul (Int64.of_int len) 8L in
  let lp = total - 8 in
  for i = 0 to 7 do
    let shift = 56 - i * 8 in
    let b = Int64.to_int (Int64.logand (Int64.shift_right_logical bit_len shift) 0xffL) in
    Bytes.unsafe_set buf (lp + i) (Char.unsafe_chr b)
  done;
  let h0 = ref 0x6a09e667l and h1 = ref 0xbb67ae85l in
  let h2 = ref 0x3c6ef372l and h3 = ref 0xa54ff53al in
  let h4 = ref 0x510e527fl and h5 = ref 0x9b05688cl in
  let h6 = ref 0x1f83d9abl and h7 = ref 0x5be0cd19l in
  let w = w_scratch in
  let nblocks = total lsr 6 in
  for blk = 0 to nblocks - 1 do
    let base = blk lsl 6 in
    for i = 0 to 15 do
      let p = base + (i lsl 2) in
      let b0 = Int32.of_int (Char.code (Bytes.unsafe_get buf p)) in
      let b1 = Int32.of_int (Char.code (Bytes.unsafe_get buf (p + 1))) in
      let b2 = Int32.of_int (Char.code (Bytes.unsafe_get buf (p + 2))) in
      let b3 = Int32.of_int (Char.code (Bytes.unsafe_get buf (p + 3))) in
      Array.unsafe_set w i
        (Int32.logor (Int32.shift_left b0 24)
           (Int32.logor (Int32.shift_left b1 16)
              (Int32.logor (Int32.shift_left b2 8) b3)))
    done;
    for i = 16 to 63 do
      let w15 = Array.unsafe_get w (i - 15) and w2 = Array.unsafe_get w (i - 2) in
      let s0 = Int32.logxor (rotr w15 7)
                 (Int32.logxor (rotr w15 18) (Int32.shift_right_logical w15 3)) in
      let s1 = Int32.logxor (rotr w2 17)
                 (Int32.logxor (rotr w2 19) (Int32.shift_right_logical w2 10)) in
      Array.unsafe_set w i
        (Int32.add (Int32.add (Array.unsafe_get w (i - 16)) s0)
           (Int32.add (Array.unsafe_get w (i - 7)) s1))
    done;
    let a = ref !h0 and b = ref !h1 and c = ref !h2 and d = ref !h3 in
    let e = ref !h4 and f = ref !h5 and g = ref !h6 and h = ref !h7 in
    for i = 0 to 63 do
      let s1 = Int32.logxor (rotr !e 6) (Int32.logxor (rotr !e 11) (rotr !e 25)) in
      let ch = Int32.logxor (Int32.logand !e !f) (Int32.logand (Int32.lognot !e) !g) in
      let t1 = Int32.add (Int32.add (Int32.add !h s1) (Int32.add ch (Array.unsafe_get k i)))
                 (Array.unsafe_get w i) in
      let s0 = Int32.logxor (rotr !a 2) (Int32.logxor (rotr !a 13) (rotr !a 22)) in
      let maj = Int32.logxor (Int32.logand !a !b)
                  (Int32.logxor (Int32.logand !a !c) (Int32.logand !b !c)) in
      let t2 = Int32.add s0 maj in
      h := !g; g := !f; f := !e; e := Int32.add !d t1;
      d := !c; c := !b; b := !a; a := Int32.add t1 t2
    done;
    h0 := Int32.add !h0 !a; h1 := Int32.add !h1 !b;
    h2 := Int32.add !h2 !c; h3 := Int32.add !h3 !d;
    h4 := Int32.add !h4 !e; h5 := Int32.add !h5 !f;
    h6 := Int32.add !h6 !g; h7 := Int32.add !h7 !h
  done;
  let put_acc v acc =
    let b3 = Array.unsafe_get z_byte_table (Int32.to_int (Int32.logand v 0xffl)) in
    let b2 = Array.unsafe_get z_byte_table (Int32.to_int (Int32.logand (Int32.shift_right_logical v 8) 0xffl)) in
    let b1 = Array.unsafe_get z_byte_table (Int32.to_int (Int32.logand (Int32.shift_right_logical v 16) 0xffl)) in
    let b0 = Array.unsafe_get z_byte_table (Int32.to_int (Int32.logand (Int32.shift_right_logical v 24) 0xffl)) in
    b0 :: b1 :: b2 :: b3 :: acc
  in
  put_acc !h0 (put_acc !h1 (put_acc !h2 (put_acc !h3
    (put_acc !h4 (put_acc !h5 (put_acc !h6 (put_acc !h7 [])))))))

(* Selectable SHA-256 backend. Default is "native" (pure-OCaml Int32 FIPS 180-4,
 * cross-checked in --self-test on 7 boundary inputs against
 * Shrincs_spec.ext_sha256_rocq from ShrincsExt.sha256_ext); passing
 * --sha256-backend=extracted installs ext_sha256_rocq directly. *)
let backend : (Big_int_Z.big_int list -> Big_int_Z.big_int list) ref =
  ref sha256_native_big_int

let sha256_bytes (xs : Big_int_Z.big_int list) : Big_int_Z.big_int list =
  !backend xs
