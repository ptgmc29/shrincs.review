(* Ephemeral Rocq extraction driver for ShrincsExt.{sha256_ext,spec_ext},
 * generated from PIN-R4-libshrincs-full (8d3798fe60f03e12ad71669e55e1e993d7737029).
 *
 * NOTE (Extraction & trust boundary):
 *   1. Direct OCaml extraction of unmodified Shrincs.{sha256,spec} fails in
 *      Rocq 9.2.1 with "The informative inductive type prod has a Prop instance"
 *      on three mathcomp HB/ComNzRing constants (eq_op, GRing.add on u32, wnot
 *      on u32). prepare_extract.py builds ephemeral ShrincsExt copies replacing
 *      only those constants (plus exposing locked sha256 via sha256_hook_bytes).
 *   2. equiv_check.v proves every helper replacement identical to its mathcomp
 *      counterpart (word_eqb_eq, seq_word_eqb_eq, bytes_eqb_eq, nat_eqb_eq,
 *      wadd32_eq, wnot32_eq).
 *   3. ExtrOcamlNatInt maps Rocq nat to bounded OCaml machine int (63-bit on
 *      amd64). All machine words (U8/U16/U32/U64) remain arbitrary-precision
 *      Big_int_Z (zarith). In Shrincs.spec, nat carries loop counters, byte
 *      lengths, FXMSS height (<=255), WOTS-TW checksum (<=480), grinding range
 *      (<=2^16), and FORS indices (<=10*2^13), all strictly < 2^17 << 2^62.
 *      adapter.ml enforces byte-length caps <= 4096 on variable-length ops
 *      where appropriate and refuses balanced depth > 64 in fast mode.
 *   4. fixed_of_Z truncates/zero-pads via slice, so adapter.ml MUST validate
 *      exact byte widths before invoking any fixed-width extracted wrapper.
 *   5. shrincs_sf_consume is defined in proof/schemes.v:303-315 (blob
 *      aace82b5f5212531a8e1a7fa1ea01a98eb7cc055), not proof/spec.v; it is
 *      implemented directly over spec_ext.shrincs_sf_leaf_select below and
 *      cross-checked against unmodified proof/schemes.v logic in vm_spotcheck.py.
 *)
From Stdlib Require Import Extraction ExtrOcamlBasic ExtrOcamlNatInt ExtrOcamlZBigInt.
From Stdlib Require Import BinInt.
From mathcomp Require Import boot order algebra word_ssrZ word.
From SSProve.Crypt Require Import jasmin_word jasmin_wsize.
From ShrincsExt Require Import sha256_ext spec_ext consume_ext.

(* Plain-type wrappers so adapter.ml passes/receives Z, list Z, bool, option. *)
Definition bytes_of_Z (xs : seq Z) : seq UInt8 := [seq wrepr U8 x | x <- xs].
Definition Z_of_bytes (xs : seq UInt8) : seq Z := [seq wunsigned b | b <- xs].
Definition Z_of_tuple {n : nat} (t : Bytes n) : seq Z := Z_of_bytes (tval t).
Definition fixed_of_Z (n : nat) (xs : seq Z) : Bytes n := slice (bytes_of_Z xs) 0 n.
Definition u8_of_Z (x : Z) : UInt8 := wrepr U8 x.
Definition u16_of_Z (x : Z) : UInt16 := wrepr U16 x.
Definition u32_of_Z (x : Z) : UInt32 := wrepr U32 x.
Definition u64_of_Z (x : Z) : UInt64 := wrepr U64 x.

(* Plain-Z constructors for all 12 Address constructors (proof/spec.v:201-214). *)
Definition mk_WotsTwHash (h idx kp ci hi : Z) : Address :=
  WotsTwHash (u8_of_Z h) (u64_of_Z idx) (u32_of_Z kp) (u32_of_Z ci) (u32_of_Z hi).
Definition mk_WotsTwPrf (h idx kp ci : Z) : Address :=
  WotsTwPrf (u8_of_Z h) (u64_of_Z idx) (u32_of_Z kp) (u32_of_Z ci).
Definition mk_WotsTwPk (h idx kp : Z) : Address :=
  WotsTwPk (u8_of_Z h) (u64_of_Z idx) (u32_of_Z kp).
Definition mk_XmssTree (h idx th ti : Z) : Address :=
  XmssTree (u8_of_Z h) (u64_of_Z idx) (u32_of_Z th) (u32_of_Z ti).
Definition mk_ForsTree (h idx kp th ti : Z) : Address :=
  ForsTree (u8_of_Z h) (u64_of_Z idx) (u32_of_Z kp) (u32_of_Z th) (u32_of_Z ti).
Definition mk_ForsRoots (h idx kp : Z) : Address :=
  ForsRoots (u8_of_Z h) (u64_of_Z idx) (u32_of_Z kp).
Definition mk_ForsPrf (h idx kp ti : Z) : Address :=
  ForsPrf (u8_of_Z h) (u64_of_Z idx) (u32_of_Z kp) (u32_of_Z ti).
Definition mk_WotsCHash (h idx ci hi : Z) : Address :=
  WotsCHash (u8_of_Z h) (u64_of_Z idx) (u32_of_Z ci) (u32_of_Z hi).
Definition mk_WotsCPrf (h idx : Z) (bal : bool) (td ci : Z) : Address :=
  WotsCPrf (u8_of_Z h) (u64_of_Z idx) bal (u8_of_Z td) (u32_of_Z ci).
Definition mk_WotsCPk (h idx : Z) : Address :=
  WotsCPk (u8_of_Z h) (u64_of_Z idx).
Definition mk_WotsCGrind (h idx : Z) : Address :=
  WotsCGrind (u8_of_Z h) (u64_of_Z idx).
Definition mk_FxmssTree (h idx : Z) : Address :=
  FxmssTree (u8_of_Z h) (u64_of_Z idx).

(* Pure Rocq-extracted SHA-256 from ShrincsExt.sha256_ext.sha256_bytes. *)
Definition ext_sha256_rocq (m : seq Z) : seq Z := sha256_ext.sha256_bytes m.

(* WOTS+C and primitives *)
Definition ext_base_2b (x : seq Z) (b outlen : nat) : seq nat :=
  base_2b (bytes_of_Z x) b outlen.
Definition ext_adrs_to_bytes (a : Address) : seq Z :=
  Z_of_tuple (to_bytes a).
Definition ext_sha256 (m : seq Z) : seq Z :=
  Z_of_tuple (sha256 (bytes_of_Z m)).
Definition ext_hmac_sha256 (k m : seq Z) : option (seq Z) :=
  omap Z_of_tuple (hmac_sha256 (bytes_of_Z k) (bytes_of_Z m)).
Definition ext_F (pk : seq Z) (a : Address) (m : seq Z) : seq Z :=
  Z_of_tuple (F (fixed_of_Z 16 pk) a (fixed_of_Z 16 m)).
Definition ext_H (pk : seq Z) (a : Address) (m : seq Z) : seq Z :=
  Z_of_tuple (H (fixed_of_Z 16 pk) a (fixed_of_Z 32 m)).
Definition ext_T_sf (pk : seq Z) (a : Address) (m : seq Z) : seq Z :=
  Z_of_tuple (T_sf (fixed_of_Z 16 pk) a (fixed_of_Z WOTS_C_CHAINS_SIZE m)).
Definition ext_T_sl (pk : seq Z) (a : Address) (m : seq Z) : seq Z :=
  Z_of_tuple (T_sl (fixed_of_Z 16 pk) a (fixed_of_Z WOTS_TW_CHAINS_SIZE m)).
Definition ext_T_k (pk : seq Z) (a : Address) (m : seq Z) : seq Z :=
  Z_of_tuple (T_k (fixed_of_Z 16 pk) a (fixed_of_Z (SPHX_FORS_COUNT * 16) m)).
Definition ext_PRF (pk sk : seq Z) (a : Address) : seq Z :=
  Z_of_tuple (PRF (fixed_of_Z 16 pk) (fixed_of_Z 16 sk) a).
Definition ext_H_grind (pk : seq Z) (a : Address) (d : seq Z) (c : Z) : seq Z :=
  Z_of_tuple (H_grind (fixed_of_Z 16 pk) a (fixed_of_Z 32 d) (u16_of_Z c)).
Definition ext_H_msg_sl (r pk sl m : seq Z) : seq Z :=
  Z_of_tuple (H_msg_sl (fixed_of_Z 16 r) (fixed_of_Z 16 pk) (fixed_of_Z 16 sl) (bytes_of_Z m)).
Definition ext_H_msg_sf (r pk sf : seq Z) (lh li : Z) (m : seq Z) : seq Z :=
  Z_of_tuple (H_msg_sf (fixed_of_Z 16 r) (fixed_of_Z 16 pk) (fixed_of_Z 16 sf) (u8_of_Z lh) (u64_of_Z li) (bytes_of_Z m)).
Definition ext_PRF_msg_sl (sk opt m : seq Z) : option (seq Z) :=
  omap Z_of_tuple (PRF_msg_sl (fixed_of_Z 16 sk) (fixed_of_Z 16 opt) (bytes_of_Z m)).
Definition ext_PRF_msg_sf (sk pk : seq Z) (lh li : Z) (m : seq Z) : option (seq Z) :=
  omap Z_of_tuple (PRF_msg_sf (fixed_of_Z 16 sk) (fixed_of_Z 16 pk) (u8_of_Z lh) (u64_of_Z li) (bytes_of_Z m)).
Definition ext_wots_c_grind (pk d : seq Z) (nh ni : Z) : option (Z * seq nat) :=
  omap (fun p => (wunsigned p.1, p.2))
    (wots_c_grind_to_constant_sum (fixed_of_Z 16 pk) (fixed_of_Z 32 d) (u8_of_Z nh) (u64_of_Z ni)).
Definition ext_wots_c_map_digest (pk d : seq Z) (nh ni c : Z) : option (seq nat) :=
  wots_c_map_digest (fixed_of_Z 16 pk) (fixed_of_Z 32 d) (u8_of_Z nh) (u64_of_Z ni) (u16_of_Z c).
Definition ext_wots_c_pubkey_gen (sk pk : seq Z) (nh ni : Z) (bal : bool) (d : Z) : seq Z :=
  Z_of_tuple (wots_c_pubkey_gen (fixed_of_Z 16 sk) (fixed_of_Z 16 pk) (u8_of_Z nh) (u64_of_Z ni) bal (u8_of_Z d)).
Definition ext_wots_c_sign (d sk pk : seq Z) (nh ni : Z) (bal : bool) (td : Z) : option (seq Z) :=
  omap Z_of_tuple (wots_c_sign (fixed_of_Z 32 d) (fixed_of_Z 16 sk) (fixed_of_Z 16 pk) (u8_of_Z nh) (u64_of_Z ni) bal (u8_of_Z td)).
Definition ext_wots_c_pubkey_from_sig (sig d pk : seq Z) (nh ni : Z) : option (seq Z) :=
  omap Z_of_tuple (wots_c_pubkey_from_sig (fixed_of_Z (2 + WOTS_C_CHAINS_SIZE) sig) (fixed_of_Z 32 d) (fixed_of_Z 16 pk) (u8_of_Z nh) (u64_of_Z ni)).

(* Stateful FXMSS *)
Definition ext_fxmss_node (sk : seq Z) (ni nh : Z) (pk : seq Z) (bal : bool) (td : Z) : option (seq Z) :=
  omap Z_of_tuple (fxmss_node (fixed_of_Z 16 sk) (u64_of_Z ni) (u8_of_Z nh) (fixed_of_Z 16 pk) bal (u8_of_Z td)).
Definition ext_fxmss_sign (d sk : seq Z) (li lh : Z) (pk : seq Z) (bal : bool) (td : Z) : option (seq Z) :=
  omap Z_of_bytes (fxmss_sign (fixed_of_Z 32 d) (fixed_of_Z 16 sk) (u64_of_Z li) (u8_of_Z lh) (fixed_of_Z 16 pk) bal (u8_of_Z td)).
Definition ext_fxmss_pubkey_from_sig (li lh : Z) (sig d pk : seq Z) : option (seq Z) :=
  omap Z_of_tuple (fxmss_pubkey_from_sig (u64_of_Z li) (u8_of_Z lh) (bytes_of_Z sig) (fixed_of_Z 32 d) (fixed_of_Z 16 pk)).

(* Stateless SLH-DSA *)
Definition ext_fors_sk_gen (sk pk : seq Z) (l ta ki ni : Z) : seq Z :=
  Z_of_tuple (fors_sk_gen (fixed_of_Z 16 sk) (fixed_of_Z 16 pk) (u8_of_Z l) (u64_of_Z ta) (u32_of_Z ki) (u32_of_Z ni)).
Definition ext_fors_node (sk : seq Z) (ni nh : Z) (pk : seq Z) (l ta ki : Z) : option (seq Z) :=
  omap Z_of_tuple (fors_node (fixed_of_Z 16 sk) (u32_of_Z ni) (u32_of_Z nh) (fixed_of_Z 16 pk) (u8_of_Z l) (u64_of_Z ta) (u32_of_Z ki)).
Definition ext_fors_sign (d sk pk : seq Z) (l ta ki : Z) : option (seq Z) :=
  omap Z_of_tuple (fors_sign (fixed_of_Z FORS_DIGEST_SIZE d) (fixed_of_Z 16 sk) (fixed_of_Z 16 pk) (u8_of_Z l) (u64_of_Z ta) (u32_of_Z ki)).
Definition ext_fors_pubkey_from_sig (sig d pk : seq Z) (l ta ki : Z) : seq Z :=
  Z_of_tuple (fors_pubkey_from_sig (fixed_of_Z FORS_SIGNATURE_SIZE sig) (fixed_of_Z FORS_DIGEST_SIZE d) (fixed_of_Z 16 pk) (u8_of_Z l) (u64_of_Z ta) (u32_of_Z ki)).
Definition ext_xmss_node (sk : seq Z) (ni nh : Z) (pk : seq Z) (l ta : Z) : option (seq Z) :=
  omap Z_of_tuple (xmss_node (fixed_of_Z 16 sk) (u32_of_Z ni) (u32_of_Z nh) (fixed_of_Z 16 pk) (u8_of_Z l) (u64_of_Z ta)).
Definition ext_xmss_sign (m sk : seq Z) (ki : Z) (pk : seq Z) (l ta : Z) : option (seq Z) :=
  omap Z_of_tuple (xmss_sign (fixed_of_Z 16 m) (fixed_of_Z 16 sk) (u32_of_Z ki) (fixed_of_Z 16 pk) (u8_of_Z l) (u64_of_Z ta)).
Definition ext_xmss_pubkey_from_sig (ki : Z) (sig m pk : seq Z) (l ta : Z) : seq Z :=
  Z_of_tuple (xmss_pubkey_from_sig (u32_of_Z ki) (fixed_of_Z SPHX_XMSS_SIGNATURE_SIZE sig) (fixed_of_Z 16 m) (fixed_of_Z 16 pk) (u8_of_Z l) (u64_of_Z ta)).
Definition ext_hypertree_sign (m sk pk : seq Z) (ti li : Z) : option (seq Z) :=
  omap Z_of_tuple (hypertree_sign (fixed_of_Z 16 m) (fixed_of_Z 16 sk) (fixed_of_Z 16 pk) (u64_of_Z ti) (u32_of_Z li)).
Definition ext_hypertree_verify (m sig pk : seq Z) (ti li : Z) (root : seq Z) : bool :=
  hypertree_verify (fixed_of_Z 16 m) (fixed_of_Z HYPERTREE_SIGNATURE_SIZE sig) (fixed_of_Z 16 pk) (u64_of_Z ti) (u32_of_Z li) (fixed_of_Z 16 root).
Definition ext_slh_dsa_sign (m ctx sk prf pk root : seq Z) (opt : option (seq Z)) : option (seq Z) :=
  omap Z_of_tuple (slh_dsa_sign (bytes_of_Z m) (bytes_of_Z ctx) (fixed_of_Z 16 sk) (fixed_of_Z 16 prf) (fixed_of_Z 16 pk) (fixed_of_Z 16 root) (omap (fixed_of_Z 16) opt)).
Definition ext_slh_dsa_verify (m sig ctx pk root : seq Z) : bool :=
  slh_dsa_verify (bytes_of_Z m) (bytes_of_Z sig) (bytes_of_Z ctx) (fixed_of_Z 16 pk) (fixed_of_Z 16 root).

(* Composite SHRINCS + mechanically sliced proof/schemes.v:303-315 shrincs_sf_consume (H05) *)
Definition ext_shrincs_keygen (seed sf : seq Z) : option (seq Z * seq Z) :=
  omap (fun p => (Z_of_tuple p.1, Z_of_tuple p.2)) (shrincs_keygen (fixed_of_Z 48 seed) (fixed_of_Z 2 sf)).
Definition ext_shrincs_sf_keygen (seed sf partner : seq Z) : option (seq Z * seq Z) :=
  omap (fun p => (Z_of_tuple p.1, Z_of_tuple p.2)) (shrincs_sf_keygen (fixed_of_Z 48 seed) (fixed_of_Z 2 sf) (fixed_of_Z 16 partner)).
Definition ext_shrincs_extract_pubkey (sk : seq Z) : seq Z :=
  Z_of_tuple (shrincs_extract_pubkey (fixed_of_Z 82 sk)).
Definition ext_shrincs_sf_leaf_select (sf : seq Z) (ctr : option Z) : option (Z * Z) :=
  omap (fun p => (wunsigned p.1, wunsigned p.2)) (shrincs_sf_leaf_select (fixed_of_Z 2 sf) (omap u64_of_Z ctr)).
Definition ext_shrincs_sf_consume (sf : seq Z) (ctr : option Z) : option Z * option (Z * Z) :=
  let: (next, leaf) := consume_ext.shrincs_sf_consume (fixed_of_Z 2 sf) (omap u64_of_Z ctr) in
  (omap wunsigned next, omap (fun p => (wunsigned p.1, wunsigned p.2)) leaf).
Definition ext_shrincs_sf_sign (m ctx sk : seq Z) (ctr : option Z) : option (seq Z) :=
  omap Z_of_bytes (shrincs_sf_sign (bytes_of_Z m) (bytes_of_Z ctx) (fixed_of_Z 82 sk) (omap u64_of_Z ctr)).
Definition ext_shrincs_sf_verify (m sig ctx pk : seq Z) : bool :=
  shrincs_sf_verify (bytes_of_Z m) (bytes_of_Z sig) (bytes_of_Z ctx) (fixed_of_Z 48 pk).
Definition ext_shrincs_sign (m ctx sk : seq Z) (ctr : option Z) (opt : option (seq Z)) : option (seq Z) :=
  omap Z_of_bytes (shrincs_sign (bytes_of_Z m) (bytes_of_Z ctx) (fixed_of_Z 82 sk) (omap u64_of_Z ctr) (omap (fixed_of_Z 16) opt)).
Definition ext_shrincs_verify (m sig ctx pk : seq Z) : bool :=
  shrincs_verify (bytes_of_Z m) (bytes_of_Z sig) (bytes_of_Z ctx) (fixed_of_Z 48 pk).

Extraction Language OCaml.
Extract Inlined Constant Nat.eqb => "(=)".
Extract Inlined Constant sha256_hook_bytes => "Sha_hook.sha256_bytes".

Extraction "shrincs_spec.ml"
  mk_WotsTwHash mk_WotsTwPrf mk_WotsTwPk mk_XmssTree
  mk_ForsTree mk_ForsRoots mk_ForsPrf
  mk_WotsCHash mk_WotsCPrf mk_WotsCPk mk_WotsCGrind mk_FxmssTree
  ext_sha256_rocq
  ext_base_2b ext_adrs_to_bytes ext_sha256 ext_hmac_sha256
  ext_F ext_H ext_T_sf ext_T_sl ext_T_k ext_PRF ext_H_grind
  ext_H_msg_sl ext_H_msg_sf ext_PRF_msg_sl ext_PRF_msg_sf
  ext_wots_c_grind ext_wots_c_map_digest
  ext_wots_c_pubkey_gen ext_wots_c_sign ext_wots_c_pubkey_from_sig
  ext_fxmss_node ext_fxmss_sign ext_fxmss_pubkey_from_sig
  ext_fors_sk_gen ext_fors_node ext_fors_sign ext_fors_pubkey_from_sig
  ext_xmss_node ext_xmss_sign ext_xmss_pubkey_from_sig
  ext_hypertree_sign ext_hypertree_verify
  ext_slh_dsa_sign ext_slh_dsa_verify
  ext_shrincs_keygen ext_shrincs_sf_keygen ext_shrincs_extract_pubkey
  ext_shrincs_sf_leaf_select ext_shrincs_sf_consume ext_shrincs_sf_sign ext_shrincs_sf_verify
  ext_shrincs_sign ext_shrincs_verify.
