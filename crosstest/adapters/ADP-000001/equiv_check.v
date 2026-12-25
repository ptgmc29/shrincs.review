From Stdlib Require Import BinInt.
From mathcomp Require Import boot order algebra word_ssrZ word.
From SSProve.Crypt Require Import jasmin_word jasmin_wsize.
From Shrincs Require Import sha256 spec.
From ShrincsExt Require Import sha256_ext spec_ext.

(* Kernel-checked equivalence lemmas establishing that every helper introduced by
 * prepare_extract.py matches its exact mathcomp/SSProve counterpart. *)

Lemma eq_word_eqb (ws : wsize) (a b : word ws) : (a == b) = spec_ext.word_eqb a b.
Proof.
  rewrite /spec_ext.word_eqb.
  case: (a =P b) => [->|Hne]; symmetry.
  - by apply/Z.eqb_eq.
  - apply/Z.eqb_neq => Heq; apply: Hne; exact: (wunsigned_inj Heq).
Qed.

Lemma eq_seq_word_eqb (ws : wsize) (a b : seq (word ws)) :
  (a == b) = spec_ext.seq_word_eqb a b.
Proof.
  elim: a b => [|x xs IH] [|y ys] //=.
  by rewrite eqseq_cons eq_word_eqb IH.
Qed.

Lemma eq_bytes_eqb (n : nat) (a b : spec.Bytes n) : (a == b) = spec_ext.bytes_eqb a b.
Proof. by rewrite /spec_ext.bytes_eqb -val_eqE eq_seq_word_eqb. Qed.

Lemma eq_nat_eqb (a b : nat) : (a == b) = spec_ext.nat_eqb a b.
Proof. by elim: a b => [|a IH] [|b] //=. Qed.

Lemma eq_wadd32 (a b : u32) : (a + b)%R = sha256_ext.wadd32 a b.
Proof. by rewrite /sha256_ext.wadd32 wrepr_add !wrepr_unsigned. Qed.

Lemma eq_wnot32 (x : u32) : wnot x = sha256_ext.wnot32 x.
Proof. rewrite /wnot /sha256_ext.wnot32; f_equal; apply: wunsigned_inj; by vm_compute. Qed.

(* Verify sha256_ext agrees with unmodified Shrincs.sha256 on FIPS 180-4 boundaries. *)
Lemma sha256_ext_kat_empty :
  sha256_ext.sha256_bytes [::] == Shrincs.sha256.sha256_bytes [::].
Proof. by vm_cast_no_check (erefl true). Qed.

Lemma sha256_ext_kat_abc :
  sha256_ext.sha256_bytes [:: Z.of_nat 97; Z.of_nat 98; Z.of_nat 99] == Shrincs.sha256.sha256_bytes [:: Z.of_nat 97; Z.of_nat 98; Z.of_nat 99].
Proof. by vm_cast_no_check (erefl true). Qed.

Lemma sha256_ext_kat_55 :
  sha256_ext.sha256_bytes (Shrincs.sha256.ramp 55) == Shrincs.sha256.sha256_bytes (Shrincs.sha256.ramp 55).
Proof. by vm_cast_no_check (erefl true). Qed.

Lemma sha256_ext_kat_56 :
  sha256_ext.sha256_bytes (Shrincs.sha256.ramp 56) == Shrincs.sha256.sha256_bytes (Shrincs.sha256.ramp 56).
Proof. by vm_cast_no_check (erefl true). Qed.

Lemma sha256_ext_kat_64 :
  sha256_ext.sha256_bytes (Shrincs.sha256.ramp 64) == Shrincs.sha256.sha256_bytes (Shrincs.sha256.ramp 64).
Proof. by vm_cast_no_check (erefl true). Qed.

Lemma sha256_ext_kat_119 :
  sha256_ext.sha256_bytes (Shrincs.sha256.ramp 119) == Shrincs.sha256.sha256_bytes (Shrincs.sha256.ramp 119).
Proof. by vm_cast_no_check (erefl true). Qed.

Print Assumptions eq_word_eqb.
Print Assumptions eq_seq_word_eqb.
Print Assumptions eq_bytes_eqb.
Print Assumptions eq_nat_eqb.
Print Assumptions eq_wadd32.
Print Assumptions eq_wnot32.
Print Assumptions sha256_ext_kat_empty.
Print Assumptions sha256_ext_kat_abc.
Print Assumptions sha256_ext_kat_55.
Print Assumptions sha256_ext_kat_56.
Print Assumptions sha256_ext_kat_64.
Print Assumptions sha256_ext_kat_119.
