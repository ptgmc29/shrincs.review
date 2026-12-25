import Mathlib.Analysis.Matrix.Order
import Mathlib.Analysis.Matrix.Spectrum
import Mathlib.Analysis.Matrix.PosDef
import Mathlib.Analysis.InnerProductSpace.Basic
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.LinearAlgebra.Matrix.Rank
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic

/-!
# Finite Mixed-State Root Fidelity Bounds for O2H Averaging

This module formalizes the finite-dimensional matrix root fidelity bounds for ensembles of unit
vectors with common probability weights and a common orthogonal projection, under the unsquared
root fidelity convention `F(ρ, σ) = Re(Tr(√(√ρ · σ · √ρ)))`.

## Main results

1. **Density-matrix mixtures**: For finite ensemble weights `w : ι → ℝ` (`0 ≤ w i`, `∑ i, w i = 1`)
   and unit vectors `u : ι → (α → ℂ)`, `densityMix w u = ∑ i, w i • |u i⟩⟨u i|` is positive
   semidefinite (`densityMix_posSemidef`), has trace `1` (`densityMix_trace`), is nonzero
   (`densityMix_ne_zero`), and has positive rank (`densityMix_rank_pos`), allowing zero weights,
   repeated vectors, and singular nonzero-rank mixtures while ruling out rank-zero trace-1 states.

2. **Paired-overlap lower bound (mixed-ensemble averaging step)**:
   `paired_overlap_le_rootFidelity` proves
   `∑ i, w i * ‖innerVec (u i) (v i)‖ ≤ rootFidelity (densityMix w u) (densityMix w v)`.
   This discharges the pure-ensemble case of joint concavity of root fidelity directly via the
   trace-norm identity `rootFidelity (X * Xᴴ) (Y * Yᴴ) = traceNorm (Xᴴ * Y)`.

3. **Common-projection upper bound (final measurement comparison)**:
   `rootFidelity_le_proj` proves, for any two positive semidefinite trace-1 matrices `ρ, σ` and
   any orthogonal projection `P` (`P.IsHermitian`, `P * P = P`, including `P = 0` and `P = 1`),
   `rootFidelity ρ σ ≤ Real.sqrt (p * q) + Real.sqrt ((1 - p) * (1 - q))`
   where `p = projProb P ρ` and `q = projProb P σ` lie in `[0, 1]`.
   `rootFidelity_densityMix_le_proj` specializes this to `densityMix w u`, `densityMix w v`.

4. **Combined sandwich and O2H ensemble adapter**:
   `rootFidelity_sandwich` bundles both bounds; `o2h_ensemble_adapter` proves unit-norm
   preservation, Born-probability averaging `projProb M (densityMix μ Ψ) = ∑ t, μ t * ‖M Ψ_t‖²`,
   and both root fidelity inequalities for a finite-register `q`-query permutation-oracle ensemble.

5. **Checked edge-case witnesses**:
   Explicit verified examples covering zero weights, repeated vectors, singular nonzero-rank
   mixtures, strict paired-overlap inequality, rank-zero projection (`P = 0`, `p = q = 0`),
   full-rank projection (`P = 1`, `p = q = 1`), and orthogonal singular states (`p = 1, q = 0`).

All code in this file is original MIT-licensed Lean 4.
-/

namespace RootFidelityO2H

open scoped Matrix ComplexOrder MatrixOrder
open Matrix Finset

/-! ## Section 1: Finite-dimensional complex vectors and inner products -/

section VectorHelpers

variable {α : Type*} [Fintype α]

/-- Standard Hermitian inner product `⟨u, v⟩ = ∑ a, conj(u a) * v a` on `α → ℂ`. -/
def innerVec (u v : α → ℂ) : ℂ :=
  star u ⬝ᵥ v

/-- Squared Euclidean norm `‖u‖² = ∑ a, ‖u a‖²` on `α → ℂ`. -/
noncomputable def normSq (u : α → ℂ) : ℝ :=
  ∑ a : α, ‖u a‖ ^ 2

lemma normSq_nonneg (u : α → ℂ) : 0 ≤ normSq u :=
  Finset.sum_nonneg fun _ _ => sq_nonneg _

lemma innerVec_self (u : α → ℂ) : innerVec u u = (normSq u : ℂ) := by
  unfold innerVec normSq
  rw [dotProduct, Complex.ofReal_sum]
  refine Finset.sum_congr rfl fun a _ => ?_
  simp only [Pi.star_apply, RCLike.star_def, Complex.conj_mul', Complex.ofReal_pow]

lemma innerVec_self_re (u : α → ℂ) : (innerVec u u).re = normSq u := by
  rw [innerVec_self, Complex.ofReal_re]

lemma normSq_eq_zero_iff (u : α → ℂ) : normSq u = 0 ↔ u = 0 := by
  unfold normSq
  rw [Finset.sum_eq_zero_iff_of_nonneg (fun a _ => sq_nonneg (‖u a‖))]
  constructor
  · intro h
    funext a
    have ha := h a (Finset.mem_univ a)
    exact norm_eq_zero.mp (sq_eq_zero_iff.mp ha)
  · intro h a _
    simp [h]

lemma innerVec_conj_symm (u v : α → ℂ) : star (innerVec u v) = innerVec v u := by
  unfold innerVec
  rw [star_dotProduct, star_star, dotProduct_comm]

lemma innerVec_smul_right (c : ℂ) (u v : α → ℂ) :
    innerVec u (c • v) = c * innerVec u v := by
  unfold innerVec
  rw [dotProduct_smul, smul_eq_mul]

lemma innerVec_smul_left (c : ℂ) (u v : α → ℂ) :
    innerVec (c • u) v = star c * innerVec u v := by
  unfold innerVec
  rw [star_smul, smul_dotProduct, smul_eq_mul]

lemma norm_innerVec_le_sqrt_mul_sqrt (u v : α → ℂ) :
    ‖innerVec u v‖ ≤ Real.sqrt (normSq u) * Real.sqrt (normSq v) := by
  have h1 : ‖innerVec u v‖ ≤ ∑ a : α, ‖u a‖ * ‖v a‖ := by
    unfold innerVec
    rw [dotProduct]
    refine (norm_sum_le _ _).trans ?_
    refine Finset.sum_le_sum fun a _ => ?_
    simp only [Pi.star_apply, norm_mul, norm_star, le_refl]
  have h2 : ∑ a : α, ‖u a‖ * ‖v a‖ ≤
      Real.sqrt (∑ a : α, ‖u a‖ ^ 2) * Real.sqrt (∑ a : α, ‖v a‖ ^ 2) :=
    Real.sum_mul_le_sqrt_mul_sqrt Finset.univ (fun a => ‖u a‖) (fun a => ‖v a‖)
  exact h1.trans h2

lemma normSq_mulVec_unitary [DecidableEq α] (U : Matrix.unitaryGroup α ℂ) (u : α → ℂ) :
    normSq ((U : Matrix α α ℂ) *ᵥ u) = normSq u := by
  have h : innerVec ((U : Matrix α α ℂ) *ᵥ u) ((U : Matrix α α ℂ) *ᵥ u) = innerVec u u := by
    unfold innerVec
    rw [Matrix.star_mulVec, Matrix.dotProduct_mulVec, Matrix.vecMul_vecMul]
    have hU : (U : Matrix α α ℂ)ᴴ * (U : Matrix α α ℂ) = 1 :=
      Unitary.coe_star_mul_self U
    rw [hU, Matrix.vecMul_one]
  exact_mod_cast (by rw [← innerVec_self, ← innerVec_self, h] :
    (normSq ((U : Matrix α α ℂ) *ᵥ u) : ℂ) = (normSq u : ℂ))

lemma normSq_comp_equiv {β : Type*} [Fintype β] (e : α ≃ β) (u : β → ℂ) :
    normSq (fun a => u (e a)) = normSq u := by
  unfold normSq
  exact Fintype.sum_equiv e (fun a => ‖u (e a)‖ ^ 2) (fun b => ‖u b‖ ^ 2) (fun _ => rfl)

/-- Bessel's inequality for a finite orthonormal family `f : S → (α → ℂ)`. -/
lemma bessel_inequality {ι : Type*} [DecidableEq ι] (S : Finset ι) (f : ι → α → ℂ)
    (horth : ∀ i ∈ S, ∀ j ∈ S, innerVec (f i) (f j) = if i = j then 1 else 0)
    (x : α → ℂ) :
    ∑ i ∈ S, ‖innerVec (f i) x‖ ^ 2 ≤ normSq x := by
  let y : α → ℂ := ∑ i ∈ S, innerVec (f i) x • f i
  let r : α → ℂ := x - y
  have hy_x : innerVec y x = ∑ i ∈ S, ((‖innerVec (f i) x‖ ^ 2 : ℝ) : ℂ) := by
    change star (∑ i ∈ S, innerVec (f i) x • f i) ⬝ᵥ x = _
    rw [star_sum, sum_dotProduct]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [star_smul, smul_dotProduct, smul_eq_mul]
    change star (innerVec (f i) x) * innerVec (f i) x = _
    rw [RCLike.star_def, Complex.conj_mul', Complex.ofReal_pow]
  have hx_y : innerVec x y = ∑ i ∈ S, ((‖innerVec (f i) x‖ ^ 2 : ℝ) : ℂ) := by
    rw [← innerVec_conj_symm, hy_x, star_sum]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [RCLike.star_def, Complex.conj_ofReal]
  have hy_y : innerVec y y = ∑ i ∈ S, ((‖innerVec (f i) x‖ ^ 2 : ℝ) : ℂ) := by
    change star (∑ i ∈ S, innerVec (f i) x • f i) ⬝ᵥ (∑ j ∈ S, innerVec (f j) x • f j) = _
    rw [star_sum, sum_dotProduct]
    refine Finset.sum_congr rfl fun i hi => ?_
    rw [dotProduct_sum]
    have hterm : ∀ j ∈ S,
        star (innerVec (f i) x • f i) ⬝ᵥ (innerVec (f j) x • f j) =
          if i = j then ((‖innerVec (f i) x‖ ^ 2 : ℝ) : ℂ) else 0 := by
      intro j hj
      rw [star_smul, smul_dotProduct, dotProduct_smul, smul_eq_mul, smul_eq_mul]
      change star (innerVec (f i) x) * (innerVec (f j) x * innerVec (f i) (f j)) = _
      rw [horth i hi j hj]
      by_cases hij : i = j
      · subst hij
        simp only [ite_true, mul_one, RCLike.star_def, Complex.conj_mul', Complex.ofReal_pow]
      · simp [hij]
    rw [Finset.sum_congr rfl hterm, Finset.sum_ite_eq S i, if_pos hi]
  have hr : innerVec r r = innerVec x x - ∑ i ∈ S, ((‖innerVec (f i) x‖ ^ 2 : ℝ) : ℂ) := by
    have hexp : innerVec r r = innerVec x x - innerVec x y - (innerVec y x - innerVec y y) := by
      unfold innerVec r
      rw [star_sub, sub_dotProduct, dotProduct_sub, dotProduct_sub]
    rw [hexp, hx_y, hy_x, hy_y]
    ring
  have hre := congrArg Complex.re hr
  rw [innerVec_self_re, Complex.sub_re, innerVec_self_re, Complex.re_sum] at hre
  have hsum : (∑ i ∈ S, (((‖innerVec (f i) x‖ ^ 2 : ℝ) : ℂ)).re) =
      ∑ i ∈ S, ‖innerVec (f i) x‖ ^ 2 := by
    refine Finset.sum_congr rfl fun i _ => Complex.ofReal_re _
  rw [hsum] at hre
  have hnn : 0 ≤ normSq r := normSq_nonneg r
  linarith

end VectorHelpers

/-! ## Section 2: Positive semidefinite matrices, matrix square root, and trace inequalities -/

section PosSemidefHelpers

variable {α β : Type*} [Fintype α] [DecidableEq α] [Fintype β] [DecidableEq β]

lemma sqrt_posSemidef (A : Matrix α α ℂ) : (CFC.sqrt A).PosSemidef :=
  (CFC.sqrt_nonneg A).posSemidef

lemma sqrt_isHermitian (A : Matrix α α ℂ) : (CFC.sqrt A).IsHermitian :=
  (sqrt_posSemidef A).isHermitian

lemma sqrt_conjTranspose (A : Matrix α α ℂ) : (CFC.sqrt A)ᴴ = CFC.sqrt A :=
  (sqrt_isHermitian A).eq

lemma sqrt_mul_self {A : Matrix α α ℂ} (hA : A.PosSemidef) :
    CFC.sqrt A * CFC.sqrt A = A :=
  CFC.sqrt_mul_sqrt_self A hA.nonneg

/-- Explicit spectral formula for `CFC.sqrt A` when `A` is positive semidefinite. -/
lemma sqrt_eq_spectral {A : Matrix α α ℂ} (hA : A.PosSemidef) :
    CFC.sqrt A =
      Unitary.conjStarAlgAut ℂ (Matrix α α ℂ) hA.isHermitian.eigenvectorUnitary
        (Matrix.diagonal (fun i => (Real.sqrt (hA.isHermitian.eigenvalues i) : ℂ))) := by
  rw [CFC.sqrt_eq_cfc, cfc_nnreal_eq_real _ A, hA.isHermitian.cfc_eq]
  unfold Matrix.IsHermitian.cfc
  congr 1
  ext i j
  by_cases hij : i = j
  · subst hij
    simp only [Matrix.diagonal_apply_eq, Function.comp_apply, Real.coe_sqrt, Real.coe_toNNReal']
    rw [max_eq_left (hA.eigenvalues_nonneg i)]
    rfl
  · simp [Matrix.diagonal_apply_ne _ hij]

/-- The trace of `CFC.sqrt A` is the sum of square roots of eigenvalues of `A`. -/
lemma trace_sqrt_eq_sum_sqrt_eigenvalues {A : Matrix α α ℂ} (hA : A.PosSemidef) :
    (CFC.sqrt A).trace = ∑ i : α, (Real.sqrt (hA.isHermitian.eigenvalues i) : ℂ) := by
  rw [sqrt_eq_spectral hA, Unitary.conjStarAlgAut_apply, Matrix.trace_mul_cycle,
    Unitary.coe_star_mul_self, one_mul, Matrix.trace_diagonal]

lemma trace_sqrt_re_eq_sum_sqrt_eigenvalues {A : Matrix α α ℂ} (hA : A.PosSemidef) :
    (CFC.sqrt A).trace.re = ∑ i : α, Real.sqrt (hA.isHermitian.eigenvalues i) := by
  rw [trace_sqrt_eq_sum_sqrt_eigenvalues hA, Complex.re_sum]
  refine Finset.sum_congr rfl fun i _ => Complex.ofReal_re _

lemma trace_sqrt_eq_ofReal_re {A : Matrix α α ℂ} (hA : A.PosSemidef) :
    (CFC.sqrt A).trace = ((CFC.sqrt A).trace.re : ℂ) := by
  rw [trace_sqrt_re_eq_sum_sqrt_eigenvalues hA, trace_sqrt_eq_sum_sqrt_eigenvalues hA,
    Complex.ofReal_sum]

lemma trace_sqrt_re_nonneg {A : Matrix α α ℂ} (hA : A.PosSemidef) :
    0 ≤ (CFC.sqrt A).trace.re := by
  rw [trace_sqrt_re_eq_sum_sqrt_eigenvalues hA]
  exact Finset.sum_nonneg fun _ _ => Real.sqrt_nonneg _

/-- For positive semidefinite matrices `A, B`, `Tr(A * B)` is real and nonnegative. -/
lemma trace_mul_posSemidef_eq_re {A B : Matrix α α ℂ}
    (hA : A.PosSemidef) (hB : B.PosSemidef) :
    0 ≤ (A * B).trace.re ∧ (A * B).trace.im = 0 := by
  have hEq : (A * B).trace = (CFC.sqrt A * B * (CFC.sqrt A)ᴴ).trace := by
    rw [sqrt_conjTranspose, Matrix.trace_mul_cycle, sqrt_mul_self hA]
  have hPSD : (CFC.sqrt A * B * (CFC.sqrt A)ᴴ).PosSemidef :=
    hB.mul_mul_conjTranspose_same (CFC.sqrt A)
  have hTr : 0 ≤ (CFC.sqrt A * B * (CFC.sqrt A)ᴴ).trace := hPSD.trace_nonneg
  rw [hEq]
  have hpair := Complex.nonneg_iff.mp hTr
  exact ⟨hpair.1, hpair.2.symm⟩

lemma trace_mul_posSemidef_re_nonneg {A B : Matrix α α ℂ}
    (hA : A.PosSemidef) (hB : B.PosSemidef) :
    0 ≤ (A * B).trace.re :=
  (trace_mul_posSemidef_eq_re hA hB).1

lemma trace_mul_le_of_posSemidef {A B C : Matrix α α ℂ}
    (hAB : (B - A).PosSemidef) (hC : C.PosSemidef) :
    (A * C).trace.re ≤ (B * C).trace.re := by
  have h := trace_mul_posSemidef_re_nonneg hAB hC
  rw [sub_mul, Matrix.trace_sub, Complex.sub_re] at h
  linarith

omit [DecidableEq α] [DecidableEq β] in
lemma trace_conjTranspose_mul_self_re (A : Matrix α β ℂ) :
    (Aᴴ * A).trace.re = ∑ j : β, ∑ i : α, ‖A i j‖ ^ 2 := by
  change (∑ j : β, (Aᴴ * A) j j).re = _
  rw [Complex.re_sum]
  refine Finset.sum_congr rfl fun j _ => ?_
  rw [Matrix.mul_apply, Complex.re_sum]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [Matrix.conjTranspose_apply, RCLike.star_def, Complex.conj_mul', ← Complex.ofReal_pow,
    Complex.ofReal_re]

omit [DecidableEq α] [DecidableEq β] in
lemma trace_conjTranspose_mul_self_re_nonneg (A : Matrix α β ℂ) :
    0 ≤ (Aᴴ * A).trace.re := by
  rw [trace_conjTranspose_mul_self_re]
  exact Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => sq_nonneg _

omit [DecidableEq α] [DecidableEq β] in
/-- Hilbert-Schmidt inner product inequality:
`Re(Tr(Aᴴ * B)) ≤ √(Re(Tr(Aᴴ * A))) * √(Re(Tr(Bᴴ * B)))`. -/
lemma re_trace_conjTranspose_mul_le (A B : Matrix α β ℂ) :
    (Aᴴ * B).trace.re ≤
      Real.sqrt ((Aᴴ * A).trace.re) * Real.sqrt ((Bᴴ * B).trace.re) := by
  have hLHS : (Aᴴ * B).trace.re ≤ ∑ p : β × α, ‖A p.2 p.1‖ * ‖B p.2 p.1‖ := by
    change (∑ j : β, (Aᴴ * B) j j).re ≤ _
    rw [Complex.re_sum]
    calc
      ∑ j : β, ((Aᴴ * B) j j).re
          = ∑ j : β, ∑ i : α, (star (A i j) * B i j).re := by
            refine Finset.sum_congr rfl fun j _ => ?_
            rw [Matrix.mul_apply, Complex.re_sum]
            rfl
      _ ≤ ∑ j : β, ∑ i : α, ‖star (A i j) * B i j‖ :=
            Finset.sum_le_sum fun j _ => Finset.sum_le_sum fun i _ => Complex.re_le_norm _
      _ = ∑ j : β, ∑ i : α, ‖A i j‖ * ‖B i j‖ := by
            refine Finset.sum_congr rfl fun j _ => Finset.sum_congr rfl fun i _ => ?_
            rw [norm_mul, norm_star]
      _ = ∑ p : β × α, ‖A p.2 p.1‖ * ‖B p.2 p.1‖ :=
            (Fintype.sum_prod_type (fun p : β × α => ‖A p.2 p.1‖ * ‖B p.2 p.1‖)).symm
  have hCS := Real.sum_mul_le_sqrt_mul_sqrt (Finset.univ : Finset (β × α))
    (fun p => ‖A p.2 p.1‖) (fun p => ‖B p.2 p.1‖)
  have hA : ∑ p : β × α, ‖A p.2 p.1‖ ^ 2 = (Aᴴ * A).trace.re := by
    rw [trace_conjTranspose_mul_self_re A, Fintype.sum_prod_type]
  have hB : ∑ p : β × α, ‖B p.2 p.1‖ ^ 2 = (Bᴴ * B).trace.re := by
    rw [trace_conjTranspose_mul_self_re B, Fintype.sum_prod_type]
  rw [hA, hB] at hCS
  exact hLHS.trans hCS

omit [DecidableEq α] in
/-- Rank-1 outer product `|u⟩⟨u|` is positive semidefinite. -/
lemma vecMulVec_star_posSemidef (u : α → ℂ) :
    (Matrix.vecMulVec u (star u)).PosSemidef := by
  refine Matrix.posSemidef_iff_dotProduct_mulVec.mpr ⟨?_, ?_⟩
  · rw [Matrix.IsHermitian, Matrix.conjTranspose_vecMulVec, star_star]
  · intro x
    have hmul : Matrix.vecMulVec u (star u) *ᵥ x = (star u ⬝ᵥ x) • u := by
      funext i
      simp only [Matrix.mulVec, dotProduct, Matrix.vecMulVec_apply, Pi.smul_apply, smul_eq_mul,
        Finset.sum_mul]
      refine Finset.sum_congr rfl fun j _ => by ring
    have hEq : star x ⬝ᵥ (Matrix.vecMulVec u (star u) *ᵥ x) =
        star (star u ⬝ᵥ x) * (star u ⬝ᵥ x) := by
      rw [hmul, dotProduct_smul, smul_eq_mul, mul_comm, star_dotProduct, dotProduct_comm]
    rw [hEq, RCLike.star_def, Complex.conj_mul']
    exact_mod_cast sq_nonneg ‖star u ⬝ᵥ x‖

omit [DecidableEq α] in
lemma trace_vecMulVec_star (u : α → ℂ) :
    (Matrix.vecMulVec u (star u)).trace = (normSq u : ℂ) := by
  rw [Matrix.trace_vecMulVec, dotProduct_comm]
  exact innerVec_self u

omit [DecidableEq α] in
lemma posSemidef_trace_one_ne_zero {ρ : Matrix α α ℂ} (hTr : ρ.trace = 1) : ρ ≠ 0 := by
  intro h
  rw [h, Matrix.trace_zero] at hTr
  exact zero_ne_one hTr

/-- Any trace-1 matrix has strictly positive rank (ruling out rank-zero mixtures). -/
lemma posSemidef_trace_one_rank_pos {ρ : Matrix α α ℂ} (hTr : ρ.trace = 1) : 0 < ρ.rank := by
  by_contra h
  have h0 : ρ.rank = 0 := Nat.eq_zero_of_not_pos h
  have hρ0 : ρ = 0 := by
    have hker : LinearMap.range ρ.mulVecLin = ⊥ :=
      Submodule.finrank_eq_zero.mp h0
    ext i j
    have hcol : ρ.mulVecLin (Pi.single j 1) ∈ LinearMap.range ρ.mulVecLin :=
      LinearMap.mem_range_self _ _
    rw [hker, Submodule.mem_bot] at hcol
    have hij := congrArg (fun f => f i) hcol
    simpa [Matrix.mulVecLin_apply, Matrix.mulVec_single_one] using hij
  exact posSemidef_trace_one_ne_zero hTr hρ0

end PosSemidefHelpers

/-! ## Section 3: Polar partial isometry and trace-norm duality -/

section TraceNorm

variable {α β : Type*} [Fintype α] [DecidableEq α] [Fintype β] [DecidableEq β]

/-- Matrix trace norm (Schatten 1-norm) `‖M‖₁ = Re(Tr(√(Mᴴ M)))`. -/
noncomputable def traceNorm (M : Matrix α β ℂ) : ℝ :=
  (CFC.sqrt (Mᴴ * M)).trace.re

omit [DecidableEq α] in
lemma traceNorm_nonneg (M : Matrix α β ℂ) : 0 ≤ traceNorm M :=
  trace_sqrt_re_nonneg (Matrix.posSemidef_conjTranspose_mul_self M)

omit [DecidableEq α] in
lemma trace_sqrt_conjTranspose_mul_self (M : Matrix α β ℂ) :
    (CFC.sqrt (Mᴴ * M)).trace = (traceNorm M : ℂ) :=
  trace_sqrt_eq_ofReal_re (Matrix.posSemidef_conjTranspose_mul_self M)

/-- Existence of a polar partial isometry `V : Matrix α β ℂ` for `M` such that
`V * √(Mᴴ M) = M`, `Vᴴ * M = √(Mᴴ M)`, `Vᴴ V ≤ 1`, and `V Vᴴ ≤ 1`. -/
lemma exists_polar_contraction (M : Matrix α β ℂ) :
    ∃ V : Matrix α β ℂ,
      V * CFC.sqrt (Mᴴ * M) = M ∧
      Vᴴ * M = CFC.sqrt (Mᴴ * M) ∧
      (1 - Vᴴ * V).PosSemidef ∧
      (1 - V * Vᴴ).PosSemidef ∧
      (∀ y : β → ℂ, normSq (V *ᵥ y) ≤ normSq y) ∧
      (∀ x : α → ℂ, normSq (Vᴴ *ᵥ x) ≤ normSq x) := by
  let hA : (Mᴴ * M).PosSemidef := Matrix.posSemidef_conjTranspose_mul_self M
  let hH : (Mᴴ * M).IsHermitian := hA.isHermitian
  let U : Matrix.unitaryGroup β ℂ := hH.eigenvectorUnitary
  let Um : Matrix β β ℂ := (U : Matrix β β ℂ)
  have hUtU : Umᴴ * Um = 1 := Unitary.coe_star_mul_self U
  have hUUt : Um * Umᴴ = 1 := Unitary.coe_mul_star_self U
  let ev : β → ℝ := hH.eigenvalues
  let e : β → (β → ℂ) := fun j => ⇑(hH.eigenvectorBasis j)
  let f : β → (α → ℂ) := fun j =>
    if ev j = 0 then 0 else ((Real.sqrt (ev j) : ℂ)⁻¹) • (M *ᵥ e j)
  let F : Matrix α β ℂ := Matrix.of fun a j => f j a
  let V : Matrix α β ℂ := F * Umᴴ
  have hPspec : CFC.sqrt (Mᴴ * M) =
      Um * Matrix.diagonal (fun i => (Real.sqrt (ev i) : ℂ)) * Umᴴ := by
    have h0 := sqrt_eq_spectral hA
    rw [Unitary.conjStarAlgAut_apply] at h0
    exact h0
  have he_orth : ∀ j k : β, innerVec (e j) (e k) = if j = k then 1 else 0 := by
    intro j k
    have hinner := orthonormal_iff_ite.mp hH.eigenvectorBasis.orthonormal j k
    have hEq : innerVec (e j) (e k) =
        @inner ℂ _ _ (hH.eigenvectorBasis j) (hH.eigenvectorBasis k) := by
      rw [EuclideanSpace.inner_eq_star_dotProduct, dotProduct_comm]
      rfl
    rw [hEq, hinner]
  have hMe_inner : ∀ j k : β, innerVec (M *ᵥ e j) (M *ᵥ e k) =
      if j = k then (ev j : ℂ) else 0 := by
    intro j k
    have h1 : innerVec (M *ᵥ e j) (M *ᵥ e k) = innerVec (e j) ((Mᴴ * M) *ᵥ e k) := by
      unfold innerVec
      rw [Matrix.star_mulVec, Matrix.dotProduct_mulVec, Matrix.vecMul_vecMul,
        ← Matrix.dotProduct_mulVec]
    rw [h1, hH.mulVec_eigenvectorBasis k]
    have hsmul : (ev k) • e k = ((ev k : ℂ)) • e k := by
      funext b
      simp [Complex.real_smul]
    rw [hsmul, innerVec_smul_right, he_orth j k]
    by_cases hjk : j = k
    · subst hjk; simp
    · simp [hjk]
  have hMe_zero : ∀ j : β, ev j = 0 → M *ᵥ e j = 0 := by
    intro j hj
    have hns : (normSq (M *ᵥ e j) : ℂ) = 0 := by
      rw [← innerVec_self, hMe_inner j j, if_pos rfl, hj, Complex.ofReal_zero]
    have hns0 : normSq (M *ᵥ e j) = 0 := by exact_mod_cast hns
    exact (normSq_eq_zero_iff _).mp hns0
  have hf_inner : ∀ j k : β, innerVec (f j) (f k) =
      if ev j ≠ 0 ∧ j = k then 1 else 0 := by
    intro j k
    by_cases hj : ev j = 0
    · simp [f, hj, innerVec]
    · by_cases hk : ev k = 0
      · have hne : j ≠ k := fun h => hj (h ▸ hk)
        simp [f, hj, hk, hne, innerVec]
      · simp only [f, if_neg hj, if_neg hk]
        rw [innerVec_smul_left, innerVec_smul_right, hMe_inner j k]
        by_cases hjk : j = k
        · subst hjk
          simp only [ite_true, ne_eq, hj, not_false_eq_true, and_self]
          have hconj : star ((Real.sqrt (ev j) : ℂ)⁻¹) = (Real.sqrt (ev j) : ℂ)⁻¹ := by
            rw [star_inv₀, RCLike.star_def, Complex.conj_ofReal]
          rw [hconj, ← mul_assoc, ← mul_inv]
          have hmul : (Real.sqrt (ev j) : ℂ) * (Real.sqrt (ev j) : ℂ) = (ev j : ℂ) := by
            exact_mod_cast Real.mul_self_sqrt (hA.eigenvalues_nonneg j)
          rw [hmul, inv_mul_cancel₀ (Complex.ofReal_ne_zero.mpr hj)]
        · simp [hjk]
  have hFtF : Fᴴ * F = Matrix.diagonal (fun j => if ev j = 0 then (0 : ℂ) else 1) := by
    ext j k
    have hjk : (Fᴴ * F) j k = innerVec (f j) (f k) := by
      rw [Matrix.mul_apply, innerVec, dotProduct]
      refine Finset.sum_congr rfl fun a _ => rfl
    rw [hjk, hf_inner j k]
    by_cases h : j = k
    · subst h
      by_cases hj : ev j = 0 <;> simp [hj]
    · simp [h]
  have hVP : V * CFC.sqrt (Mᴴ * M) = M := by
    have hEqU : (V * CFC.sqrt (Mᴴ * M)) * Um = M * Um := by
      rw [hPspec]
      have h1 : V * (Um * Matrix.diagonal (fun i => (Real.sqrt (ev i) : ℂ)) * Umᴴ) * Um =
          F * Matrix.diagonal (fun i => (Real.sqrt (ev i) : ℂ)) := by
        dsimp only [V]
        calc
          F * Umᴴ * (Um * Matrix.diagonal (fun i => (Real.sqrt (ev i) : ℂ)) * Umᴴ) * Um
              = F * (Umᴴ * Um) * Matrix.diagonal (fun i => (Real.sqrt (ev i) : ℂ)) * (Umᴴ * Um) := by
                simp only [Matrix.mul_assoc]
          _ = F * Matrix.diagonal (fun i => (Real.sqrt (ev i) : ℂ)) := by
                rw [hUtU, Matrix.mul_one, Matrix.mul_one]
      rw [h1]
      ext a j
      rw [Matrix.mul_diagonal]
      have hMU : (M * Um) a j = (M *ᵥ e j) a := by
        rw [Matrix.mul_apply, Matrix.mulVec, dotProduct]
        refine Finset.sum_congr rfl fun b _ => rfl
      rw [hMU]
      dsimp only [F, Matrix.of_apply, f]
      by_cases hj : ev j = 0
      · simp only [if_pos hj, Pi.zero_apply, zero_mul]
        rw [hMe_zero j hj, Pi.zero_apply]
      · simp only [if_neg hj, Pi.smul_apply, smul_eq_mul]
        have hpos : 0 < ev j := lt_of_le_of_ne (hA.eigenvalues_nonneg j) (Ne.symm hj)
        have hsqne : (Real.sqrt (ev j) : ℂ) ≠ 0 :=
          Complex.ofReal_ne_zero.mpr (Real.sqrt_ne_zero'.mpr hpos)
        rw [mul_comm ((Real.sqrt (ev j) : ℂ)⁻¹), mul_assoc, inv_mul_cancel₀ hsqne, mul_one]
    calc
      V * CFC.sqrt (Mᴴ * M)
          = (V * CFC.sqrt (Mᴴ * M)) * (Um * Umᴴ) := by rw [hUUt, Matrix.mul_one]
      _ = ((V * CFC.sqrt (Mᴴ * M)) * Um) * Umᴴ := by simp only [Matrix.mul_assoc]
      _ = (M * Um) * Umᴴ := by rw [hEqU]
      _ = M := by rw [Matrix.mul_assoc, hUUt, Matrix.mul_one]
  have hVtV : Vᴴ * V =
      Um * Matrix.diagonal (fun j => if ev j = 0 then (0 : ℂ) else 1) * Umᴴ := by
    dsimp only [V]
    rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose, Matrix.mul_assoc,
      ← Matrix.mul_assoc Fᴴ F, hFtF, Matrix.mul_assoc]
  have hVtM : Vᴴ * M = CFC.sqrt (Mᴴ * M) := by
    calc
      Vᴴ * M = Vᴴ * (V * CFC.sqrt (Mᴴ * M)) := by rw [hVP]
      _ = (Vᴴ * V) * CFC.sqrt (Mᴴ * M) := (Matrix.mul_assoc Vᴴ V (CFC.sqrt (Mᴴ * M))).symm
      _ = Um * Matrix.diagonal (fun j => if ev j = 0 then (0 : ℂ) else 1) * Umᴴ *
          (Um * Matrix.diagonal (fun i => (Real.sqrt (ev i) : ℂ)) * Umᴴ) := by
            rw [hVtV, hPspec]
      _ = Um *
            (Matrix.diagonal (fun j => if ev j = 0 then (0 : ℂ) else 1) *
              (Umᴴ * Um) *
              Matrix.diagonal (fun i => (Real.sqrt (ev i) : ℂ))) * Umᴴ := by
            simp only [Matrix.mul_assoc]
      _ = Um *
            (Matrix.diagonal (fun j => if ev j = 0 then (0 : ℂ) else 1) *
              Matrix.diagonal (fun i => (Real.sqrt (ev i) : ℂ))) * Umᴴ := by
            rw [hUtU, Matrix.mul_one]
      _ = Um * Matrix.diagonal (fun i => (Real.sqrt (ev i) : ℂ)) * Umᴴ := by
            rw [Matrix.diagonal_mul_diagonal]
            have hfun : (fun j : β =>
                (if ev j = 0 then (0 : ℂ) else 1) * (Real.sqrt (ev j) : ℂ)) =
                fun j : β => (Real.sqrt (ev j) : ℂ) := by
              funext j
              by_cases hj : ev j = 0
              · simp [hj]
              · simp [hj]
            rw [hfun]
      _ = CFC.sqrt (Mᴴ * M) := hPspec.symm
  have h1VtV : (1 - Vᴴ * V).PosSemidef := by
    have hdiag : 1 - Vᴴ * V =
        Um * Matrix.diagonal (fun j => if ev j = 0 then (1 : ℂ) else 0) * Umᴴ := by
      rw [hVtV]
      have h1U : (1 : Matrix β β ℂ) = Um * (1 : Matrix β β ℂ) * Umᴴ := by
        rw [Matrix.mul_one, hUUt]
      have hsub1 : (1 : Matrix β β ℂ) -
          Matrix.diagonal (fun j => if ev j = 0 then (0 : ℂ) else 1) =
          Matrix.diagonal (fun j => if ev j = 0 then (1 : ℂ) else 0) := by
        ext j k
        by_cases hjk : j = k
        · subst hjk
          by_cases hj : ev j = 0 <;> simp [hj]
        · simp [hjk]
      calc
        1 - Um * Matrix.diagonal (fun j => if ev j = 0 then (0 : ℂ) else 1) * Umᴴ
            = Um * (1 : Matrix β β ℂ) * Umᴴ -
              Um * Matrix.diagonal (fun j => if ev j = 0 then (0 : ℂ) else 1) * Umᴴ := by
              conv_lhs => rw [h1U]
        _ = Um * ((1 : Matrix β β ℂ) -
              Matrix.diagonal (fun j => if ev j = 0 then (0 : ℂ) else 1)) * Umᴴ := by
              rw [Matrix.mul_sub, Matrix.sub_mul]
        _ = Um * Matrix.diagonal (fun j => if ev j = 0 then (1 : ℂ) else 0) * Umᴴ := by
              rw [hsub1]
    rw [hdiag]
    have hD : (Matrix.diagonal (fun j => if ev j = 0 then (1 : ℂ) else 0)).PosSemidef := by
      rw [Matrix.posSemidef_diagonal_iff]
      intro j
      by_cases hj : ev j = 0 <;> simp [hj]
    exact hD.mul_mul_conjTranspose_same Um
  have h1VVt : (1 - V * Vᴴ).PosSemidef := by
    refine Matrix.posSemidef_iff_dotProduct_mulVec.mpr ⟨?_, ?_⟩
    · exact Matrix.isHermitian_one.sub (Matrix.isHermitian_mul_conjTranspose_self V)
    · intro x
      have hsub : star x ⬝ᵥ ((1 - V * Vᴴ) *ᵥ x) =
          (normSq x : ℂ) - (normSq (Vᴴ *ᵥ x) : ℂ) := by
        rw [Matrix.sub_mulVec, dotProduct_sub, Matrix.one_mulVec, ← innerVec_self]
        congr 1
        rw [← Matrix.mulVec_mulVec, Matrix.dotProduct_mulVec]
        have hst : star x ᵥ* V = star (Vᴴ *ᵥ x) := by
          rw [Matrix.star_mulVec, Matrix.conjTranspose_conjTranspose]
        rw [hst]
        exact innerVec_self (Vᴴ *ᵥ x)
      have hnorm : normSq (Vᴴ *ᵥ x) ≤ normSq x := by
        have hF : normSq (Vᴴ *ᵥ x) = normSq (Fᴴ *ᵥ x) := by
          dsimp only [V]
          rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose, ← Matrix.mulVec_mulVec]
          exact normSq_mulVec_unitary U (Fᴴ *ᵥ x)
        rw [hF]
        let S : Finset β := Finset.univ.filter (fun j => ev j ≠ 0)
        have hsumF : normSq (Fᴴ *ᵥ x) = ∑ j ∈ S, ‖innerVec (f j) x‖ ^ 2 := by
          unfold normSq
          have hpt : ∀ j : β, ‖(Fᴴ *ᵥ x) j‖ ^ 2 = ‖innerVec (f j) x‖ ^ 2 := by
            intro j
            congr 1
          simp_rw [hpt]
          rw [← Finset.sum_filter_add_sum_filter_not Finset.univ (fun j => ev j ≠ 0)]
          have hzero : ∑ j ∈ Finset.univ.filter (fun j => ¬ ev j ≠ 0), ‖innerVec (f j) x‖ ^ 2 = 0 := by
            refine Finset.sum_eq_zero fun j hj => ?_
            simp only [Finset.mem_filter, Finset.mem_univ, true_and, not_not] at hj
            simp [f, hj, innerVec]
          rw [hzero, add_zero]
        rw [hsumF]
        refine bessel_inequality S f (fun j hj k hk => ?_) x
        simp only [S, Finset.mem_filter, Finset.mem_univ, true_and] at hj hk
        rw [hf_inner j k]
        by_cases hjk : j = k
        · subst hjk; simp [hj]
        · simp [hjk]
      rw [hsub, ← Complex.ofReal_sub]
      exact_mod_cast sub_nonneg.mpr hnorm
  have hV_contr : ∀ y : β → ℂ, normSq (V *ᵥ y) ≤ normSq y := by
    intro y
    have hnn := h1VtV.re_dotProduct_nonneg y
    have hsub : star y ⬝ᵥ ((1 - Vᴴ * V) *ᵥ y) =
        (normSq y : ℂ) - (normSq (V *ᵥ y) : ℂ) := by
      rw [Matrix.sub_mulVec, dotProduct_sub, Matrix.one_mulVec, ← innerVec_self]
      congr 1
      rw [← Matrix.mulVec_mulVec, Matrix.dotProduct_mulVec, ← Matrix.star_mulVec]
      exact innerVec_self (V *ᵥ y)
    rw [hsub, ← Complex.ofReal_sub, RCLike.re_to_complex, Complex.ofReal_re] at hnn
    linarith
  have hVt_contr : ∀ x : α → ℂ, normSq (Vᴴ *ᵥ x) ≤ normSq x := by
    intro x
    have hnn := h1VVt.re_dotProduct_nonneg x
    have hsub : star x ⬝ᵥ ((1 - V * Vᴴ) *ᵥ x) =
        (normSq x : ℂ) - (normSq (Vᴴ *ᵥ x) : ℂ) := by
      rw [Matrix.sub_mulVec, dotProduct_sub, Matrix.one_mulVec, ← innerVec_self]
      congr 1
      rw [← Matrix.mulVec_mulVec, Matrix.dotProduct_mulVec]
      have hst : star x ᵥ* V = star (Vᴴ *ᵥ x) := by
        rw [Matrix.star_mulVec, Matrix.conjTranspose_conjTranspose]
      rw [hst]
      exact innerVec_self (Vᴴ *ᵥ x)
    rw [hsub, ← Complex.ofReal_sub, RCLike.re_to_complex, Complex.ofReal_re] at hnn
    linarith
  exact ⟨V, hVP, hVtM, h1VtV, h1VVt, hV_contr, hVt_contr⟩

/-- **Trace-norm duality (contraction bound)**:
For any `M : Matrix α β ℂ` and any contraction `W : Matrix β α ℂ`
(`∀ x, normSq (W *ᵥ x) ≤ normSq x`), `‖(W * M).trace‖ ≤ traceNorm M`. -/
theorem norm_trace_mul_le_traceNorm (M : Matrix α β ℂ) (W : Matrix β α ℂ)
    (hW : ∀ x : α → ℂ, normSq (W *ᵥ x) ≤ normSq x) :
    ‖(W * M).trace‖ ≤ traceNorm M := by
  obtain ⟨V, hVP, _, _, _, hV_contr, _⟩ := exists_polar_contraction M
  let hA : (Mᴴ * M).PosSemidef := Matrix.posSemidef_conjTranspose_mul_self M
  let hH : (Mᴴ * M).IsHermitian := hA.isHermitian
  let U : Matrix.unitaryGroup β ℂ := hH.eigenvectorUnitary
  let Um : Matrix β β ℂ := (U : Matrix β β ℂ)
  let ev : β → ℝ := hH.eigenvalues
  let e : β → (β → ℂ) := fun j => ⇑(hH.eigenvectorBasis j)
  have hPspec : CFC.sqrt (Mᴴ * M) =
      Um * Matrix.diagonal (fun i => (Real.sqrt (ev i) : ℂ)) * Umᴴ := by
    have h0 := sqrt_eq_spectral hA
    rw [Unitary.conjStarAlgAut_apply] at h0
    exact h0
  have hTr : (W * M).trace =
      ∑ j : β, (Real.sqrt (ev j) : ℂ) * innerVec (e j) (W *ᵥ (V *ᵥ e j)) := by
    rw [← hVP, hPspec]
    have hcyc : (W * (V * (Um * Matrix.diagonal (fun i => (Real.sqrt (ev i) : ℂ)) * Umᴴ))).trace =
        (Umᴴ * (W * V * Um) * Matrix.diagonal (fun i => (Real.sqrt (ev i) : ℂ))).trace := by
      have h1 : W * (V * (Um * Matrix.diagonal (fun i => (Real.sqrt (ev i) : ℂ)) * Umᴴ)) =
          ((W * V * Um) * Matrix.diagonal (fun i => (Real.sqrt (ev i) : ℂ))) * Umᴴ := by
        simp only [Matrix.mul_assoc]
      rw [h1, Matrix.trace_mul_comm]
      simp only [Matrix.mul_assoc]
    rw [hcyc]
    change ∑ j : β, (Umᴴ * (W * V * Um) * Matrix.diagonal (fun i => (Real.sqrt (ev i) : ℂ))) j j = _
    refine Finset.sum_congr rfl fun j _ => ?_
    rw [Matrix.mul_diagonal, mul_comm]
    congr 1
    have hcol : (W * V * Um) *ᵥ Pi.single j 1 = W *ᵥ (V *ᵥ e j) := by
      rw [Matrix.mul_assoc, ← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec,
        hH.eigenvectorUnitary_mulVec j]
    have hrow : (Umᴴ * (W * V * Um)) j j =
        star (e j) ⬝ᵥ ((W * V * Um) *ᵥ Pi.single j 1) := by
      rw [Matrix.mul_apply, Matrix.mulVec_single_one, dotProduct]
      refine Finset.sum_congr rfl fun b _ => ?_
      simp only [Matrix.conjTranspose_apply, Pi.star_apply, Um, U,
        Matrix.IsHermitian.eigenvectorUnitary_apply, e]
      rfl
    rw [hrow, hcol]
    rfl
  rw [hTr, traceNorm, trace_sqrt_re_eq_sum_sqrt_eigenvalues hA]
  refine (norm_sum_le _ _).trans ?_
  refine Finset.sum_le_sum fun j _ => ?_
  rw [norm_mul, Complex.norm_real, Real.norm_of_nonneg (Real.sqrt_nonneg _)]
  have he1 : normSq (e j) = 1 := by
    have h1 := (orthonormal_iff_ite.mp hH.eigenvectorBasis.orthonormal j j)
    rw [if_pos rfl] at h1
    have hEq : (normSq (e j) : ℂ) =
        @inner ℂ _ _ (hH.eigenvectorBasis j) (hH.eigenvectorBasis j) := by
      rw [← innerVec_self, EuclideanSpace.inner_eq_star_dotProduct, dotProduct_comm]
      rfl
    rw [h1] at hEq
    exact_mod_cast hEq
  have hinner : ‖innerVec (e j) (W *ᵥ (V *ᵥ e j))‖ ≤ 1 := by
    have hcs := norm_innerVec_le_sqrt_mul_sqrt (e j) (W *ᵥ (V *ᵥ e j))
    have hnorm : normSq (W *ᵥ (V *ᵥ e j)) ≤ 1 :=
      (hW (V *ᵥ e j)).trans ((hV_contr (e j)).trans he1.le)
    have hsq : Real.sqrt (normSq (W *ᵥ (V *ᵥ e j))) ≤ 1 :=
      (Real.sqrt_le_sqrt hnorm).trans (by rw [Real.sqrt_one])
    rw [he1, Real.sqrt_one, one_mul] at hcs
    exact hcs.trans hsq
  calc
    Real.sqrt (ev j) * ‖innerVec (e j) (W *ᵥ (V *ᵥ e j))‖
        ≤ Real.sqrt (ev j) * 1 :=
          mul_le_mul_of_nonneg_left hinner (Real.sqrt_nonneg _)
    _ = Real.sqrt (ev j) := mul_one _

private lemma traceNorm_le_conjTranspose (M : Matrix α β ℂ) :
    traceNorm M ≤ traceNorm Mᴴ := by
  obtain ⟨V, _, hVtM, _, _, hV_contr, _⟩ := exists_polar_contraction M
  have htr : (V * Mᴴ).trace = (traceNorm M : ℂ) := by
    have h1 : (V * Mᴴ).trace = star ((M * Vᴴ).trace) := by
      rw [← Matrix.trace_conjTranspose, Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose]
    have h2 : (M * Vᴴ).trace = (Vᴴ * M).trace := Matrix.trace_mul_comm M Vᴴ
    rw [h1, h2, hVtM, trace_sqrt_conjTranspose_mul_self M, RCLike.star_def, Complex.conj_ofReal]
  have hbound := norm_trace_mul_le_traceNorm Mᴴ V hV_contr
  rw [htr, Complex.norm_real, Real.norm_of_nonneg (traceNorm_nonneg M)] at hbound
  exact hbound

/-- **Trace-norm adjoint symmetry**: `‖Mᴴ‖₁ = ‖M‖₁` (equal sum of singular values for `Mᴴ M`
and `M Mᴴ`, proved without rectangular SVD or eigenvalue multiplicity matching). -/
theorem traceNorm_conjTranspose (M : Matrix α β ℂ) : traceNorm Mᴴ = traceNorm M :=
  le_antisymm (by simpa using traceNorm_le_conjTranspose Mᴴ) (traceNorm_le_conjTranspose M)

end TraceNorm

/-! ## Section 4: Unsquared root fidelity and density-matrix mixtures -/

section RootFidelity

variable {α ι : Type*} [Fintype α] [DecidableEq α] [Fintype ι] [DecidableEq ι]

/-- **Unsquared matrix root fidelity**: `F(ρ, σ) = Re(Tr(√(√ρ · σ · √ρ)))`. -/
noncomputable def rootFidelity (ρ σ : Matrix α α ℂ) : ℝ :=
  (CFC.sqrt (CFC.sqrt ρ * σ * CFC.sqrt ρ)).trace.re

lemma sqrt_mul_mul_sqrt_posSemidef {ρ σ : Matrix α α ℂ} (hσ : σ.PosSemidef) :
    (CFC.sqrt ρ * σ * CFC.sqrt ρ).PosSemidef := by
  simpa [sqrt_conjTranspose] using hσ.mul_mul_conjTranspose_same (CFC.sqrt ρ)

lemma rootFidelity_nonneg {ρ σ : Matrix α α ℂ} (hσ : σ.PosSemidef) :
    0 ≤ rootFidelity ρ σ :=
  trace_sqrt_re_nonneg (sqrt_mul_mul_sqrt_posSemidef hσ)

lemma trace_sqrt_rootFidelity_eq {ρ σ : Matrix α α ℂ} (hσ : σ.PosSemidef) :
    (CFC.sqrt (CFC.sqrt ρ * σ * CFC.sqrt ρ)).trace = (rootFidelity ρ σ : ℂ) :=
  trace_sqrt_eq_ofReal_re (sqrt_mul_mul_sqrt_posSemidef hσ)

/-- **Factorization identity** (matching `GRV-005428`):
For any matrices `X, Y : Matrix α ι ℂ`, `F(X Xᴴ, Y Yᴴ) = ‖Xᴴ Y‖₁`. -/
theorem rootFidelity_eq_traceNorm_factor (X Y : Matrix α ι ℂ) :
    rootFidelity (X * Xᴴ) (Y * Yᴴ) = traceNorm (Xᴴ * Y) := by
  let ρ : Matrix α α ℂ := X * Xᴴ
  let hρ : ρ.PosSemidef := Matrix.posSemidef_self_mul_conjTranspose X
  let Z : Matrix α ι ℂ := CFC.sqrt ρ * Y
  have hZZt : Z * Zᴴ = CFC.sqrt ρ * (Y * Yᴴ) * CFC.sqrt ρ := by
    dsimp only [Z]
    rw [Matrix.conjTranspose_mul, sqrt_conjTranspose]
    simp only [Matrix.mul_assoc]
  have hZtZ : Zᴴ * Z = (Xᴴ * Y)ᴴ * (Xᴴ * Y) := by
    dsimp only [Z]
    rw [Matrix.conjTranspose_mul, sqrt_conjTranspose, Matrix.mul_assoc,
      ← Matrix.mul_assoc (CFC.sqrt ρ) (CFC.sqrt ρ), sqrt_mul_self hρ]
    dsimp only [ρ]
    rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose]
    simp only [Matrix.mul_assoc]
  calc
    rootFidelity (X * Xᴴ) (Y * Yᴴ)
        = (CFC.sqrt (Z * Zᴴ)).trace.re := by rw [rootFidelity, hZZt]
    _ = traceNorm Zᴴ := by rw [traceNorm, Matrix.conjTranspose_conjTranspose]
    _ = traceNorm Z := traceNorm_conjTranspose Z
    _ = (CFC.sqrt (Zᴴ * Z)).trace.re := rfl
    _ = (CFC.sqrt ((Xᴴ * Y)ᴴ * (Xᴴ * Y))).trace.re := by rw [hZtZ]
    _ = traceNorm (Xᴴ * Y) := rfl

/-- `F(ρ, σ) = ‖√ρ · √σ‖₁` for any positive semidefinite `ρ, σ`. -/
theorem rootFidelity_eq_traceNorm {ρ σ : Matrix α α ℂ}
    (hρ : ρ.PosSemidef) (hσ : σ.PosSemidef) :
    rootFidelity ρ σ = traceNorm (CFC.sqrt ρ * CFC.sqrt σ) := by
  have h1 : CFC.sqrt ρ * (CFC.sqrt ρ)ᴴ = ρ := by
    rw [sqrt_conjTranspose, sqrt_mul_self hρ]
  have h2 : CFC.sqrt σ * (CFC.sqrt σ)ᴴ = σ := by
    rw [sqrt_conjTranspose, sqrt_mul_self hσ]
  have h := rootFidelity_eq_traceNorm_factor (CFC.sqrt ρ) (CFC.sqrt σ)
  rw [h1, h2, sqrt_conjTranspose] at h
  exact h

/-- Root fidelity is symmetric: `F(ρ, σ) = F(σ, ρ)` for positive semidefinite `ρ, σ`. -/
theorem rootFidelity_comm {ρ σ : Matrix α α ℂ}
    (hρ : ρ.PosSemidef) (hσ : σ.PosSemidef) :
    rootFidelity ρ σ = rootFidelity σ ρ := by
  rw [rootFidelity_eq_traceNorm hρ hσ, rootFidelity_eq_traceNorm hσ hρ,
    ← traceNorm_conjTranspose (CFC.sqrt ρ * CFC.sqrt σ),
    Matrix.conjTranspose_mul, sqrt_conjTranspose, sqrt_conjTranspose]

/-- Root fidelity of a trace-1 positive semidefinite state with itself equals `1`. -/
theorem rootFidelity_self {ρ : Matrix α α ℂ} (hρ : ρ.PosSemidef) (hTr : ρ.trace = 1) :
    rootFidelity ρ ρ = 1 := by
  have hsq : CFC.sqrt ρ * ρ * CFC.sqrt ρ = ρ * ρ := by
    calc
      CFC.sqrt ρ * ρ * CFC.sqrt ρ
          = CFC.sqrt ρ * (CFC.sqrt ρ * CFC.sqrt ρ) * CFC.sqrt ρ := by rw [sqrt_mul_self hρ]
      _ = (CFC.sqrt ρ * CFC.sqrt ρ) * (CFC.sqrt ρ * CFC.sqrt ρ) := by simp only [Matrix.mul_assoc]
      _ = ρ * ρ := by rw [sqrt_mul_self hρ]
  have hρρ : (ρ * ρ).PosSemidef := by
    simpa [hρ.isHermitian.eq] using Matrix.posSemidef_conjTranspose_mul_self ρ
  have hsqrt : CFC.sqrt (ρ * ρ) = ρ :=
    (CFC.sqrt_eq_iff (ρ * ρ) ρ hρρ.nonneg hρ.nonneg).mpr rfl
  rw [rootFidelity, hsq, hsqrt, hTr, Complex.one_re]

/-- Density matrix of a finite ensemble of vectors `u : ι → (α → ℂ)` with weights `w : ι → ℝ`:
`ρ = ∑ i, w i • |u i⟩⟨u i|`. -/
noncomputable def densityMix (w : ι → ℝ) (u : ι → α → ℂ) : Matrix α α ℂ :=
  ∑ i : ι, (w i : ℂ) • Matrix.vecMulVec (u i) (star (u i))

/-- Column-weighted factor matrix `X` with `X a i = √(w i) * u i a`, satisfying `X * Xᴴ = ρ`. -/
noncomputable def ensembleFactor (w : ι → ℝ) (u : ι → α → ℂ) : Matrix α ι ℂ :=
  Matrix.of fun a i => (Real.sqrt (w i) : ℂ) * u i a

omit [Fintype α] [DecidableEq α] [DecidableEq ι] in
lemma ensembleFactor_mul_conjTranspose {w : ι → ℝ} (hw : ∀ i, 0 ≤ w i) (u : ι → α → ℂ) :
    ensembleFactor w u * (ensembleFactor w u)ᴴ = densityMix w u := by
  ext a b
  rw [Matrix.mul_apply, densityMix, Matrix.sum_apply]
  refine Finset.sum_congr rfl fun i _ => ?_
  simp only [ensembleFactor, Matrix.conjTranspose_apply, Matrix.of_apply, Matrix.smul_apply,
    Matrix.vecMulVec_apply, Pi.star_apply, smul_eq_mul, star_mul']
  have hconj : star (Real.sqrt (w i) : ℂ) = (Real.sqrt (w i) : ℂ) := by
    rw [RCLike.star_def, Complex.conj_ofReal]
  have hsq : (Real.sqrt (w i) : ℂ) * (Real.sqrt (w i) : ℂ) = (w i : ℂ) := by
    exact_mod_cast Real.mul_self_sqrt (hw i)
  calc
    (Real.sqrt (w i) : ℂ) * u i a * (star (Real.sqrt (w i) : ℂ) * star (u i b))
        = ((Real.sqrt (w i) : ℂ) * (Real.sqrt (w i) : ℂ)) * (u i a * star (u i b)) := by
          rw [hconj]; ring
    _ = (w i : ℂ) * (u i a * star (u i b)) := by rw [hsq]

omit [DecidableEq α] [DecidableEq ι] in
lemma densityMix_posSemidef {w : ι → ℝ} (hw : ∀ i, 0 ≤ w i) (u : ι → α → ℂ) :
    (densityMix w u).PosSemidef := by
  rw [← ensembleFactor_mul_conjTranspose hw u]
  exact Matrix.posSemidef_self_mul_conjTranspose (ensembleFactor w u)

omit [DecidableEq α] [DecidableEq ι] in
lemma densityMix_isHermitian {w : ι → ℝ} (hw : ∀ i, 0 ≤ w i) (u : ι → α → ℂ) :
    (densityMix w u).IsHermitian :=
  (densityMix_posSemidef hw u).isHermitian

omit [DecidableEq α] [DecidableEq ι] in
lemma densityMix_trace {w : ι → ℝ} (hsum : ∑ i : ι, w i = 1)
    {u : ι → α → ℂ} (hu : ∀ i, normSq (u i) = 1) :
    (densityMix w u).trace = 1 := by
  unfold densityMix
  rw [Matrix.trace_sum]
  calc
    ∑ i : ι, ((w i : ℂ) • Matrix.vecMulVec (u i) (star (u i))).trace
        = ∑ i : ι, (w i : ℂ) * (Matrix.vecMulVec (u i) (star (u i))).trace := by
          refine Finset.sum_congr rfl fun i _ => ?_
          rw [Matrix.trace_smul, smul_eq_mul]
    _ = ∑ i : ι, (w i : ℂ) := by
          refine Finset.sum_congr rfl fun i _ => ?_
          rw [trace_vecMulVec_star, hu i, Complex.ofReal_one, mul_one]
    _ = ((∑ i : ι, w i : ℝ) : ℂ) := (Complex.ofReal_sum _ _).symm
    _ = 1 := by rw [hsum, Complex.ofReal_one]

omit [DecidableEq α] [DecidableEq ι] in
lemma densityMix_ne_zero {w : ι → ℝ} (hsum : ∑ i : ι, w i = 1)
    {u : ι → α → ℂ} (hu : ∀ i, normSq (u i) = 1) :
    densityMix w u ≠ 0 :=
  posSemidef_trace_one_ne_zero (densityMix_trace hsum hu)

omit [DecidableEq ι] in
/-- A trace-1 density mixture always has strictly positive rank (singular nonzero-rank mixtures
are allowed, while rank-zero mixtures are impossible). -/
lemma densityMix_rank_pos {w : ι → ℝ} (hsum : ∑ i : ι, w i = 1)
    {u : ι → α → ℂ} (hu : ∀ i, normSq (u i) = 1) :
    0 < (densityMix w u).rank :=
  posSemidef_trace_one_rank_pos (densityMix_trace hsum hu)

omit [DecidableEq α] [Fintype ι] [DecidableEq ι] in
lemma ensembleFactor_conjTranspose_mul_diag {w : ι → ℝ} (hw : ∀ i, 0 ≤ w i)
    (u v : ι → α → ℂ) (i : ι) :
    ((ensembleFactor w u)ᴴ * ensembleFactor w v) i i = (w i : ℂ) * innerVec (u i) (v i) := by
  rw [Matrix.mul_apply, innerVec, dotProduct, Finset.mul_sum]
  refine Finset.sum_congr rfl fun a _ => ?_
  simp only [ensembleFactor, Matrix.conjTranspose_apply, Matrix.of_apply, Pi.star_apply, star_mul']
  have hconj : star (Real.sqrt (w i) : ℂ) = (Real.sqrt (w i) : ℂ) := by
    rw [RCLike.star_def, Complex.conj_ofReal]
  have hsq : (Real.sqrt (w i) : ℂ) * (Real.sqrt (w i) : ℂ) = (w i : ℂ) := by
    exact_mod_cast Real.mul_self_sqrt (hw i)
  calc
    star (Real.sqrt (w i) : ℂ) * star (u i a) * ((Real.sqrt (w i) : ℂ) * v i a)
        = ((Real.sqrt (w i) : ℂ) * (Real.sqrt (w i) : ℂ)) * (star (u i a) * v i a) := by
          rw [hconj]; ring
    _ = (w i : ℂ) * (star (u i a) * v i a) := by rw [hsq]

/-! ## Section 5: Inequality 1 — Paired-overlap lower bound (mixed-ensemble averaging step) -/

/-- **Inequality 1 (Paired-overlap lower bound)**:
For nonnegative weights `w : ι → ℝ` (explicitly allowing `w i = 0`, repeated vectors, and
singular mixtures) and arbitrary finite-dimensional vectors `u, v : ι → (α → ℂ)`,
`∑ i, w i * |⟨u i, v i⟩| ≤ F(ρ, σ)`.
This inequality discharges the mixed-ensemble averaging step (pure-ensemble joint concavity of
root fidelity). -/
theorem paired_overlap_le_rootFidelity_general
    {w : ι → ℝ} (hw : ∀ i, 0 ≤ w i) (u v : ι → α → ℂ) :
    ∑ i : ι, w i * ‖innerVec (u i) (v i)‖ ≤
      rootFidelity (densityMix w u) (densityMix w v) := by
  let X : Matrix α ι ℂ := ensembleFactor w u
  let Y : Matrix α ι ℂ := ensembleFactor w v
  let K : Matrix ι ι ℂ := Xᴴ * Y
  let d : ι → ℂ := fun i =>
    if K i i = 0 then 1 else star (K i i) / (‖K i i‖ : ℂ)
  let D : Matrix ι ι ℂ := Matrix.diagonal d
  have hd_norm : ∀ i : ι, ‖d i‖ = 1 := by
    intro i
    dsimp only [d]
    by_cases h0 : K i i = 0
    · simp [h0]
    · simp only [if_neg h0, norm_div, norm_star, Complex.norm_real,
        Real.norm_of_nonneg (norm_nonneg _)]
      exact div_self (norm_ne_zero_iff.mpr h0)
  have hD_contr : ∀ x : ι → ℂ, normSq (D *ᵥ x) ≤ normSq x := by
    intro x
    have hEq : normSq (D *ᵥ x) = normSq x := by
      unfold normSq
      refine Finset.sum_congr rfl fun i _ => ?_
      simp [D, Matrix.mulVec_diagonal, hd_norm i]
    exact hEq.le
  have hDK_trace : (D * K).trace = ((∑ i : ι, w i * ‖innerVec (u i) (v i)‖ : ℝ) : ℂ) := by
    rw [Complex.ofReal_sum]
    change ∑ i : ι, (D * K) i i = ∑ i : ι, ((w i * ‖innerVec (u i) (v i)‖ : ℝ) : ℂ)
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [Matrix.diagonal_mul]
    have hdiag : d i * K i i = (‖K i i‖ : ℂ) := by
      dsimp only [d]
      by_cases h0 : K i i = 0
      · simp [h0]
      · simp only [if_neg h0]
        have hne : (‖K i i‖ : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (norm_ne_zero_iff.mpr h0)
        rw [div_mul_eq_mul_div, RCLike.star_def, Complex.conj_mul', sq, mul_div_cancel_right₀ _ hne]
    rw [hdiag]
    have hKii : K i i = (w i : ℂ) * innerVec (u i) (v i) :=
      ensembleFactor_conjTranspose_mul_diag hw u v i
    rw [hKii, norm_mul, Complex.norm_real, Real.norm_of_nonneg (hw i), Complex.ofReal_mul]
  have hbound := norm_trace_mul_le_traceNorm K D hD_contr
  have hsum_nn : 0 ≤ ∑ i : ι, w i * ‖innerVec (u i) (v i)‖ :=
    Finset.sum_nonneg fun i _ => mul_nonneg (hw i) (norm_nonneg _)
  rw [hDK_trace, Complex.norm_real, Real.norm_of_nonneg hsum_nn] at hbound
  have hfid : rootFidelity (densityMix w u) (densityMix w v) = traceNorm K := by
    rw [← ensembleFactor_mul_conjTranspose hw u, ← ensembleFactor_mul_conjTranspose hw v]
    exact rootFidelity_eq_traceNorm_factor X Y
  rwa [hfid]

/-- **Inequality 1 (Normalized finite-ensemble form)**:
For probability weights `w : ι → ℝ` (`0 ≤ w i`, `∑ i, w i = 1`) and unit vectors
`u, v : ι → (α → ℂ)`, `∑ i, w i * |⟨u i, v i⟩| ≤ F(densityMix w u, densityMix w v)`. -/
theorem paired_overlap_le_rootFidelity
    {w : ι → ℝ} (hw : ∀ i, 0 ≤ w i) (_hsum : ∑ i : ι, w i = 1)
    {u v : ι → α → ℂ} (_hu : ∀ i, normSq (u i) = 1) (_hv : ∀ i, normSq (v i) = 1) :
    ∑ i : ι, w i * ‖innerVec (u i) (v i)‖ ≤
      rootFidelity (densityMix w u) (densityMix w v) :=
  paired_overlap_le_rootFidelity_general hw u v

/-! ## Section 6: Inequality 2 — Common-projection upper bound (final measurement comparison) -/

/-- Outcome probability `p = Re(Tr(P * ρ))` of an orthogonal projection `P` on state `ρ`. -/
noncomputable def projProb (P ρ : Matrix α α ℂ) : ℝ :=
  (P * ρ).trace.re

omit [DecidableEq α] in
lemma isOrthogonalProj_posSemidef {P : Matrix α α ℂ}
    (hH : P.IsHermitian) (hI : P * P = P) : P.PosSemidef := by
  have hEq : P = Pᴴ * P := by rw [hH.eq, hI]
  rw [hEq]
  exact Matrix.posSemidef_conjTranspose_mul_self P

lemma isOrthogonalProj_compl {P : Matrix α α ℂ}
    (hH : P.IsHermitian) (hI : P * P = P) :
    (1 - P).IsHermitian ∧ (1 - P) * (1 - P) = 1 - P := by
  refine ⟨Matrix.isHermitian_one.sub hH, ?_⟩
  rw [sub_mul, mul_sub, mul_sub, Matrix.one_mul, Matrix.mul_one, Matrix.one_mul, hI]
  abel

lemma projProb_trace_eq {P ρ : Matrix α α ℂ}
    (hH : P.IsHermitian) (hI : P * P = P) (hρ : ρ.PosSemidef) :
    (P * ρ).trace = (projProb P ρ : ℂ) := by
  have hPair := trace_mul_posSemidef_eq_re (isOrthogonalProj_posSemidef hH hI) hρ
  apply Complex.ext
  · simp [projProb]
  · simp [hPair.2]

lemma projProb_nonneg {P ρ : Matrix α α ℂ}
    (hH : P.IsHermitian) (hI : P * P = P) (hρ : ρ.PosSemidef) :
    0 ≤ projProb P ρ :=
  trace_mul_posSemidef_re_nonneg (isOrthogonalProj_posSemidef hH hI) hρ

lemma projProb_compl {P ρ : Matrix α α ℂ} (hTr : ρ.trace = 1) :
    projProb (1 - P) ρ = 1 - projProb P ρ := by
  unfold projProb
  rw [sub_mul, Matrix.one_mul, Matrix.trace_sub, hTr, Complex.sub_re, Complex.one_re]

lemma projProb_le_one {P ρ : Matrix α α ℂ}
    (hH : P.IsHermitian) (hI : P * P = P) (hρ : ρ.PosSemidef) (hTr : ρ.trace = 1) :
    projProb P ρ ≤ 1 := by
  obtain ⟨hQH, hQI⟩ := isOrthogonalProj_compl hH hI
  have hQnn : 0 ≤ projProb (1 - P) ρ := projProb_nonneg hQH hQI hρ
  rw [projProb_compl hTr] at hQnn
  linarith

lemma projProb_mem_Icc {P ρ : Matrix α α ℂ}
    (hH : P.IsHermitian) (hI : P * P = P) (hρ : ρ.PosSemidef) (hTr : ρ.trace = 1) :
    projProb P ρ ∈ Set.Icc (0 : ℝ) 1 :=
  ⟨projProb_nonneg hH hI hρ, projProb_le_one hH hI hρ hTr⟩

omit [DecidableEq α] [DecidableEq ι] in
/-- For a density mixture `ρ = ∑ i, w i • |u i⟩⟨u i|` and an orthogonal projection `P`,
`Re(Tr(P * ρ)) = ∑ i, w i * ‖P u_i‖²`. -/
lemma projProb_densityMix {P : Matrix α α ℂ} (hH : P.IsHermitian) (hI : P * P = P)
    (w : ι → ℝ) (u : ι → α → ℂ) :
    projProb P (densityMix w u) = ∑ i : ι, w i * normSq (P *ᵥ u i) := by
  unfold projProb densityMix
  rw [Matrix.mul_sum, Matrix.trace_sum, Complex.re_sum]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [Matrix.mul_smul, Matrix.trace_smul, smul_eq_mul]
  have hterm : (P * Matrix.vecMulVec (u i) (star (u i))).trace = (normSq (P *ᵥ u i) : ℂ) := by
    have h1 : P * Matrix.vecMulVec (u i) (star (u i)) =
        Matrix.vecMulVec (P *ᵥ u i) (star (u i)) := by
      ext a b
      simp only [Matrix.mul_apply, Matrix.mulVec, dotProduct, Matrix.vecMulVec_apply, Finset.sum_mul]
      refine Finset.sum_congr rfl fun j _ => by ring
    rw [h1, Matrix.trace_vecMulVec, dotProduct_comm]
    have h2 : star (u i) ⬝ᵥ (P *ᵥ u i) = innerVec (P *ᵥ u i) (P *ᵥ u i) := by
      unfold innerVec
      rw [Matrix.star_mulVec, hH.eq, ← Matrix.dotProduct_mulVec, Matrix.mulVec_mulVec, hI]
    rw [h2, innerVec_self]
  rw [hterm, ← Complex.ofReal_mul, Complex.ofReal_re]

/-- **Inequality 2 (Common-projection upper bound, general density-matrix form)**:
For any positive semidefinite trace-1 matrices `ρ, σ : Matrix α α ℂ` (explicitly allowing
singular nonzero-rank states) and any orthogonal projection `P : Matrix α α ℂ` (`P.IsHermitian`,
`P * P = P`, explicitly allowing rank-zero `P = 0`, full-rank `P = 1`, and endpoint
probabilities `p, q ∈ {0, 1}`),
`F(ρ, σ) ≤ √(p * q) + √((1 - p) * (1 - q))`.
This inequality compares the outcome distributions of one common binary projective measurement. -/
theorem rootFidelity_le_proj {ρ σ P : Matrix α α ℂ}
    (hρ : ρ.PosSemidef) (hρTr : ρ.trace = 1)
    (hσ : σ.PosSemidef) (hσTr : σ.trace = 1)
    (hPH : P.IsHermitian) (hPI : P * P = P) :
    rootFidelity ρ σ ≤
      Real.sqrt (projProb P ρ * projProb P σ) +
        Real.sqrt ((1 - projProb P ρ) * (1 - projProb P σ)) := by
  let Q : Matrix α α ℂ := 1 - P
  obtain ⟨hQH, hQI⟩ := isOrthogonalProj_compl hPH hPI
  let sρ : Matrix α α ℂ := CFC.sqrt ρ
  let sσ : Matrix α α ℂ := CFC.sqrt σ
  let M : Matrix α α ℂ := sρ * sσ
  have hsρH : sρᴴ = sρ := sqrt_conjTranspose ρ
  have hsσH : sσᴴ = sσ := sqrt_conjTranspose σ
  have hsρ2 : sρ * sρ = ρ := sqrt_mul_self hρ
  have hsσ2 : sσ * sσ = σ := sqrt_mul_self hσ
  obtain ⟨V, _, hVtM, _, h1VVt, _, _⟩ := exists_polar_contraction M
  have hF_eq : rootFidelity ρ σ = (Vᴴ * M).trace.re := by
    rw [rootFidelity_eq_traceNorm hρ hσ, traceNorm, ← hVtM]
  have hSplit : Vᴴ * M = Vᴴ * sρ * P * sσ + Vᴴ * sρ * Q * sσ := by
    dsimp only [M, Q]
    calc
      Vᴴ * (sρ * sσ) = Vᴴ * (sρ * (P + (1 - P)) * sσ) := by rw [add_sub_cancel, Matrix.mul_one]
      _ = Vᴴ * sρ * P * sσ + Vᴴ * sρ * (1 - P) * sσ := by
          simp only [Matrix.mul_add, Matrix.add_mul, Matrix.mul_assoc]
  have hBranch : ∀ (R : Matrix α α ℂ), R.IsHermitian → R * R = R →
      (Vᴴ * sρ * R * sσ).trace.re ≤
        Real.sqrt (projProb R ρ * projProb R σ) := by
    intro R hRH hRI
    let A : Matrix α α ℂ := R * sρ * V
    let B : Matrix α α ℂ := R * sσ
    have hAtB : Aᴴ * B = Vᴴ * sρ * R * sσ := by
      dsimp only [A, B]
      rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_mul, hRH.eq, hsρH]
      calc
        Vᴴ * (sρ * R) * (R * sσ) = Vᴴ * sρ * (R * R) * sσ := by simp only [Matrix.mul_assoc]
        _ = Vᴴ * sρ * R * sσ := by rw [hRI]
    have hBtB : (Bᴴ * B).trace.re = projProb R σ := by
      dsimp only [B, projProb]
      rw [Matrix.conjTranspose_mul, hRH.eq, hsσH]
      have h1 : (sσ * R * (R * sσ)).trace = (R * σ).trace := by
        calc
          (sσ * R * (R * sσ)).trace = (sσ * (R * R) * sσ).trace := by simp only [Matrix.mul_assoc]
          _ = (sσ * R * sσ).trace := by rw [hRI]
          _ = (sσ * (sσ * R)).trace := by rw [Matrix.trace_mul_comm]
          _ = ((sσ * sσ) * R).trace := by rw [Matrix.mul_assoc]
          _ = (σ * R).trace := by rw [hsσ2]
          _ = (R * σ).trace := Matrix.trace_mul_comm σ R
      rw [h1]
    have hAtA_le : (Aᴴ * A).trace.re ≤ projProb R ρ := by
      let C : Matrix α α ℂ := sρ * R * sρ
      have hC_psd : C.PosSemidef := by
        have h := (isOrthogonalProj_posSemidef hRH hRI).mul_mul_conjTranspose_same sρ
        rwa [hsρH] at h
      have h1 : (Aᴴ * A).trace = (V * Vᴴ * C).trace := by
        dsimp only [A, C]
        rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_mul, hRH.eq, hsρH]
        calc
          (Vᴴ * (sρ * R) * (R * sρ * V)).trace
              = (V * (Vᴴ * (sρ * R) * (R * sρ))).trace := by
                rw [← Matrix.mul_assoc (Vᴴ * (sρ * R)) (R * sρ) V, Matrix.trace_mul_comm]
          _ = (V * Vᴴ * (sρ * (R * R) * sρ)).trace := by simp only [Matrix.mul_assoc]
          _ = (V * Vᴴ * (sρ * R * sρ)).trace := by rw [hRI]
      have h2 : (1 * C).trace = (R * ρ).trace := by
        dsimp only [C]
        calc
          (1 * (sρ * R * sρ)).trace = (sρ * R * sρ).trace := by rw [Matrix.one_mul]
          _ = (sρ * (sρ * R)).trace := by rw [Matrix.trace_mul_comm]
          _ = ((sρ * sρ) * R).trace := by rw [Matrix.mul_assoc]
          _ = (ρ * R).trace := by rw [hsρ2]
          _ = (R * ρ).trace := Matrix.trace_mul_comm ρ R
      rw [h1]
      have hle := trace_mul_le_of_posSemidef h1VVt hC_psd
      rwa [h2] at hle
    have hCS := re_trace_conjTranspose_mul_le A B
    rw [hAtB, hBtB] at hCS
    have hsqA : Real.sqrt ((Aᴴ * A).trace.re) ≤ Real.sqrt (projProb R ρ) :=
      Real.sqrt_le_sqrt hAtA_le
    have hmul : Real.sqrt ((Aᴴ * A).trace.re) * Real.sqrt (projProb R σ) ≤
        Real.sqrt (projProb R ρ) * Real.sqrt (projProb R σ) :=
      mul_le_mul_of_nonneg_right hsqA (Real.sqrt_nonneg _)
    have hprod : Real.sqrt (projProb R ρ) * Real.sqrt (projProb R σ) =
        Real.sqrt (projProb R ρ * projProb R σ) :=
      (Real.sqrt_mul (projProb_nonneg hRH hRI hρ) (projProb R σ)).symm
    exact hCS.trans (hmul.trans hprod.le)
  rw [hF_eq, hSplit, Matrix.trace_add, Complex.add_re]
  have hP_bound := hBranch P hPH hPI
  have hQ_bound := hBranch Q hQH hQI
  rw [projProb_compl hρTr, projProb_compl hσTr] at hQ_bound
  exact add_le_add hP_bound hQ_bound

omit [DecidableEq ι] in
/-- **Inequality 2 (Finite-ensemble specialization)**:
For common probability weights `w : ι → ℝ`, unit vectors `u, v : ι → (α → ℂ)`, and an
orthogonal projection `P : Matrix α α ℂ`,
`F(densityMix w u, densityMix w v) ≤ √(p * q) + √((1 - p) * (1 - q))`. -/
theorem rootFidelity_densityMix_le_proj
    {w : ι → ℝ} (hw : ∀ i, 0 ≤ w i) (hsum : ∑ i : ι, w i = 1)
    {u v : ι → α → ℂ} (hu : ∀ i, normSq (u i) = 1) (hv : ∀ i, normSq (v i) = 1)
    {P : Matrix α α ℂ} (hPH : P.IsHermitian) (hPI : P * P = P) :
    rootFidelity (densityMix w u) (densityMix w v) ≤
      Real.sqrt (projProb P (densityMix w u) * projProb P (densityMix w v)) +
        Real.sqrt ((1 - projProb P (densityMix w u)) * (1 - projProb P (densityMix w v))) :=
  rootFidelity_le_proj
    (densityMix_posSemidef hw u) (densityMix_trace hsum hu)
    (densityMix_posSemidef hw v) (densityMix_trace hsum hv)
    hPH hPI

/-- **Combined sandwich theorem**:
Bundles trace-1 / PSD / positive-rank properties of both mixtures, probability bounds `p, q ∈ [0, 1]`,
the paired-overlap lower bound (averaging step), and the common-projection upper bound
(measurement comparison). -/
theorem rootFidelity_sandwich
    {w : ι → ℝ} (hw : ∀ i, 0 ≤ w i) (hsum : ∑ i : ι, w i = 1)
    {u v : ι → α → ℂ} (hu : ∀ i, normSq (u i) = 1) (hv : ∀ i, normSq (v i) = 1)
    {P : Matrix α α ℂ} (hPH : P.IsHermitian) (hPI : P * P = P) :
    let ρ := densityMix w u
    let σ := densityMix w v
    let p := projProb P ρ
    let q := projProb P σ
    ρ.PosSemidef ∧ ρ.trace = 1 ∧ 0 < ρ.rank ∧
    σ.PosSemidef ∧ σ.trace = 1 ∧ 0 < σ.rank ∧
    p ∈ Set.Icc (0 : ℝ) 1 ∧ q ∈ Set.Icc (0 : ℝ) 1 ∧
    ∑ i : ι, w i * ‖innerVec (u i) (v i)‖ ≤ rootFidelity ρ σ ∧
    rootFidelity ρ σ ≤ Real.sqrt (p * q) + Real.sqrt ((1 - p) * (1 - q)) := by
  dsimp only
  have hρ := densityMix_posSemidef hw u
  have hσ := densityMix_posSemidef hw v
  have hρTr := densityMix_trace hsum hu
  have hσTr := densityMix_trace hsum hv
  exact ⟨hρ, hρTr, densityMix_rank_pos hsum hu,
    hσ, hσTr, densityMix_rank_pos hsum hv,
    projProb_mem_Icc hPH hPI hρ hρTr,
    projProb_mem_Icc hPH hPI hσ hσTr,
    paired_overlap_le_rootFidelity hw hsum hu hv,
    rootFidelity_densityMix_le_proj hw hsum hu hv hPH hPI⟩

end RootFidelity

/-! ## Section 7: Finite-register O2H ensemble adapter -/

section O2HAdapter

variable {W E Z T : Type*}
variable [Fintype W] [DecidableEq W] [Fintype E] [DecidableEq E]
variable [Fintype T] [DecidableEq T]

/-- In-place permutation oracle action on the finite register `W × E`: `|w, e⟩ ↦ |P w, e⟩`. -/
def permOracleStep (P : Equiv.Perm W) (ψ : W × E → ℂ) : W × E → ℂ :=
  fun x => ψ (P.symm x.1, x.2)

omit [DecidableEq W] [DecidableEq E] in
lemma normSq_permOracleStep (P : Equiv.Perm W) (ψ : W × E → ℂ) :
    normSq (permOracleStep P ψ) = normSq ψ :=
  normSq_comp_equiv (P.symm.prodCongr (Equiv.refl E)) ψ

/-- Abstract finite-register `q`-query unitary oracle algorithm specification (original MIT
interface matching the public fields of `PIN-R4-sa-lean-2` without importing CC-BY-4.0 code). -/
structure O2HAlgoSpec (W E Z : Type*) [Fintype W] [DecidableEq W] [Fintype E] [DecidableEq E]
    (q : ℕ) where
  init : Z → W × E → ℂ
  init_unit : ∀ z, normSq (init z) = 1
  stepUnitary : Fin q → Matrix.unitaryGroup (W × E) ℂ
  measProj : Matrix (W × E) (W × E) ℂ
  measProj_herm : measProj.IsHermitian
  measProj_idem : measProj * measProj = measProj

/-- Abstract finite-support distribution on oracle-permutation pairs and inputs. -/
structure O2HDistSpec (W Z T : Type*) [Fintype T] where
  weight : T → ℝ
  weight_nonneg : ∀ t, 0 ≤ weight t
  weight_sum : ∑ t : T, weight t = 1
  perm₀ : T → Equiv.Perm W
  perm₁ : T → Equiv.Perm W
  input : T → Z

/-- State after `j` oracle-and-unitary queries. -/
noncomputable def O2HAlgoSpec.stateAfter {q : ℕ} (A : O2HAlgoSpec W E Z q)
    (P : Equiv.Perm W) (z : Z) : ℕ → W × E → ℂ
  | 0 => A.init z
  | j + 1 =>
      if h : j < q then
        ((A.stepUnitary ⟨j, h⟩ : Matrix (W × E) (W × E) ℂ)) *ᵥ
          permOracleStep P (A.stateAfter P z j)
      else
        A.stateAfter P z j

/-- Discharges the unit-norm preservation obligation for every query step `j` (corresponding to
the private norm-preservation lemma in `O2H.lean`). -/
theorem O2HAlgoSpec.normSq_stateAfter {q : ℕ} (A : O2HAlgoSpec W E Z q)
    (P : Equiv.Perm W) (z : Z) : ∀ j : ℕ, normSq (A.stateAfter P z j) = 1
  | 0 => A.init_unit z
  | j + 1 => by
      dsimp only [O2HAlgoSpec.stateAfter]
      split_ifs with h
      · rw [normSq_mulVec_unitary, normSq_permOracleStep]
        exact A.normSq_stateAfter P z j
      · exact A.normSq_stateAfter P z j

/-- Averaged hiding probability `∑ t, μ t * ‖M Ψ_b^t‖²` for branch `b`. -/
noncomputable def o2hAcceptAvg {q : ℕ} (A : O2HAlgoSpec W E Z q) (D : O2HDistSpec W Z T)
    (b : Bool) : ℝ :=
  ∑ t : T, D.weight t *
    normSq (A.measProj *ᵥ A.stateAfter (if b then D.perm₁ t else D.perm₀ t) (D.input t) q)

/-- **O2H ensemble adapter theorem**:
Instantiates both root fidelity bounds on the final pre-measurement states `Ψ₀^t, Ψ₁^t`,
their trace-1 mixtures `ρ₀, ρ₁`, and the common measurement projector `M`.
Shows explicitly that:
- `projProb M ρ₀ = o2hAcceptAvg A D false` and `projProb M ρ₁ = o2hAcceptAvg A D true`,
- Inequality 1 (`∑ t, μ t * |⟨Ψ₀^t, Ψ₁^t⟩| ≤ F(ρ₀, ρ₁)`) discharges the mixed-ensemble averaging step,
- Inequality 2 (`F(ρ₀, ρ₁) ≤ √(p₀ p₁) + √((1 - p₀)(1 - p₁))`) compares the averaged measurement outcomes.
Does not assert the query estimate or any SHRINCS security theorem. -/
theorem o2h_ensemble_adapter {q : ℕ} (A : O2HAlgoSpec W E Z q) (D : O2HDistSpec W Z T) :
    let Ψ₀ : T → W × E → ℂ := fun t => A.stateAfter (D.perm₀ t) (D.input t) q
    let Ψ₁ : T → W × E → ℂ := fun t => A.stateAfter (D.perm₁ t) (D.input t) q
    let ρ₀ := densityMix D.weight Ψ₀
    let ρ₁ := densityMix D.weight Ψ₁
    let p₀ := o2hAcceptAvg A D false
    let p₁ := o2hAcceptAvg A D true
    (∀ t, normSq (Ψ₀ t) = 1) ∧
    (∀ t, normSq (Ψ₁ t) = 1) ∧
    ρ₀.PosSemidef ∧ ρ₀.trace = 1 ∧ 0 < ρ₀.rank ∧
    ρ₁.PosSemidef ∧ ρ₁.trace = 1 ∧ 0 < ρ₁.rank ∧
    projProb A.measProj ρ₀ = p₀ ∧
    projProb A.measProj ρ₁ = p₁ ∧
    p₀ ∈ Set.Icc (0 : ℝ) 1 ∧ p₁ ∈ Set.Icc (0 : ℝ) 1 ∧
    ∑ t : T, D.weight t * ‖innerVec (Ψ₀ t) (Ψ₁ t)‖ ≤ rootFidelity ρ₀ ρ₁ ∧
    rootFidelity ρ₀ ρ₁ ≤ Real.sqrt (p₀ * p₁) + Real.sqrt ((1 - p₀) * (1 - p₁)) := by
  dsimp only
  have hu : ∀ t : T, normSq (A.stateAfter (D.perm₀ t) (D.input t) q) = 1 :=
    fun t => A.normSq_stateAfter (D.perm₀ t) (D.input t) q
  have hv : ∀ t : T, normSq (A.stateAfter (D.perm₁ t) (D.input t) q) = 1 :=
    fun t => A.normSq_stateAfter (D.perm₁ t) (D.input t) q
  have hp₀ : projProb A.measProj
      (densityMix D.weight (fun t => A.stateAfter (D.perm₀ t) (D.input t) q)) =
      o2hAcceptAvg A D false := by
    rw [projProb_densityMix A.measProj_herm A.measProj_idem]
    rfl
  have hp₁ : projProb A.measProj
      (densityMix D.weight (fun t => A.stateAfter (D.perm₁ t) (D.input t) q)) =
      o2hAcceptAvg A D true := by
    rw [projProb_densityMix A.measProj_herm A.measProj_idem]
    rfl
  have hS := rootFidelity_sandwich D.weight_nonneg D.weight_sum hu hv A.measProj_herm A.measProj_idem
  rcases hS with ⟨hρ₀, hTr₀, hRk₀, hρ₁, hTr₁, hRk₁, hm₀, hm₁, hlo, hhi⟩
  rw [hp₀] at hm₀ hhi
  rw [hp₁] at hm₁ hhi
  exact ⟨hu, hv, hρ₀, hTr₀, hRk₀, hρ₁, hTr₁, hRk₁, hp₀, hp₁, hm₀, hm₁, hlo, hhi⟩

end O2HAdapter

/-! ## Section 8: Checked edge-case witnesses -/

section Witnesses

/-- Standard basis vector `|0⟩ = (1, 0)` in `ℂ²`. -/
def basis0 : Fin 2 → ℂ := ![1, 0]

/-- Standard basis vector `|1⟩ = (0, 1)` in `ℂ²`. -/
def basis1 : Fin 2 → ℂ := ![0, 1]

lemma normSq_basis0 : normSq basis0 = 1 := by
  simp [normSq, basis0, Fin.sum_univ_two]

lemma normSq_basis1 : normSq basis1 = 1 := by
  simp [normSq, basis1, Fin.sum_univ_two]

lemma innerVec_basis0_basis0 : innerVec basis0 basis0 = 1 := by
  simp [innerVec, dotProduct, basis0, Fin.sum_univ_two]

lemma innerVec_basis0_basis1 : innerVec basis0 basis1 = 0 := by
  simp [innerVec, dotProduct, basis0, basis1, Fin.sum_univ_two]

lemma innerVec_basis1_basis0 : innerVec basis1 basis0 = 0 := by
  simp [innerVec, dotProduct, basis0, basis1, Fin.sum_univ_two]

lemma innerVec_basis1_basis1 : innerVec basis1 basis1 = 1 := by
  simp [innerVec, dotProduct, basis1, Fin.sum_univ_two]

/-- Rank-1 orthogonal projector `|0⟩⟨0|` on `ℂ²`. -/
def proj0 : Matrix (Fin 2) (Fin 2) ℂ :=
  Matrix.vecMulVec basis0 (star basis0)

/-- Rank-1 orthogonal projector `|1⟩⟨1|` on `ℂ²`. -/
def proj1 : Matrix (Fin 2) (Fin 2) ℂ :=
  Matrix.vecMulVec basis1 (star basis1)

lemma proj0_herm : proj0.IsHermitian := by
  rw [proj0, Matrix.IsHermitian, Matrix.conjTranspose_vecMulVec, star_star]

lemma proj0_idem : proj0 * proj0 = proj0 := by
  rw [proj0, Matrix.vecMulVec_mul_vecMulVec]
  have h : star basis0 ⬝ᵥ basis0 = 1 := innerVec_basis0_basis0
  rw [h, one_smul]

lemma proj0_det : proj0.det = 0 := by
  rw [Matrix.det_fin_two]
  simp [proj0, basis0, Matrix.vecMulVec_apply]

lemma proj1_herm : proj1.IsHermitian := by
  rw [proj1, Matrix.IsHermitian, Matrix.conjTranspose_vecMulVec, star_star]

lemma proj1_idem : proj1 * proj1 = proj1 := by
  rw [proj1, Matrix.vecMulVec_mul_vecMulVec]
  have h : star basis1 ⬝ᵥ basis1 = 1 := innerVec_basis1_basis1
  rw [h, one_smul]

lemma proj1_det : proj1.det = 0 := by
  rw [Matrix.det_fin_two]
  simp [proj1, basis1, Matrix.vecMulVec_apply]

lemma proj0_trace : proj0.trace = 1 := by
  rw [proj0, trace_vecMulVec_star, normSq_basis0, Complex.ofReal_one]

lemma proj1_trace : proj1.trace = 1 := by
  rw [proj1, trace_vecMulVec_star, normSq_basis1, Complex.ofReal_one]

lemma proj0_mul_proj1 : proj0 * proj1 = 0 := by
  rw [proj0, proj1, Matrix.vecMulVec_mul_vecMulVec]
  have h : star basis0 ⬝ᵥ basis1 = 0 := innerVec_basis0_basis1
  simp [h]

/-- **Witness 1 (Zero weights + singular nonzero-rank mixture)**:
With weights `w = (1, 0)` and orthogonal unit vectors `(|0⟩, |1⟩)`, the second weight is zero,
the resulting mixture `ρ = |0⟩⟨0|` is singular (`det = 0`, `0 < rank < 2`, `trace = 1`), and
both bounds hold. -/
theorem witness_zero_weight_singular :
    let w : Fin 2 → ℝ := ![1, 0]
    let u : Fin 2 → Fin 2 → ℂ := ![basis0, basis1]
    let ρ := densityMix w u
    w 1 = 0 ∧
    (∀ i, 0 ≤ w i) ∧ (∑ i, w i = 1) ∧
    (∀ i, normSq (u i) = 1) ∧
    ρ = proj0 ∧
    ρ.det = 0 ∧
    ρ.trace = 1 ∧
    0 < ρ.rank ∧
    rootFidelity ρ ρ = 1 := by
  dsimp only
  have hw : ∀ i : Fin 2, 0 ≤ (![(1 : ℝ), 0]) i := by
    intro i; fin_cases i <;> norm_num
  have hsum : ∑ i : Fin 2, (![(1 : ℝ), 0]) i = 1 := by
    simp [Fin.sum_univ_two]
  have hu : ∀ i : Fin 2, normSq ((![basis0, basis1]) i) = 1 := by
    intro i; fin_cases i
    · exact normSq_basis0
    · exact normSq_basis1
  have hρ : densityMix (![(1 : ℝ), 0]) (![basis0, basis1]) = proj0 := by
    simp [densityMix, proj0, Fin.sum_univ_two]
  refine ⟨rfl, hw, hsum, hu, hρ, ?_, ?_, ?_, ?_⟩
  · rw [hρ]; exact proj0_det
  · exact densityMix_trace hsum hu
  · exact densityMix_rank_pos hsum hu
  · exact rootFidelity_self (densityMix_posSemidef hw _) (densityMix_trace hsum hu)

/-- **Witness 2 (Repeated vectors)**:
With weights `w = (1/2, 1/2)` and repeated unit vectors `u = (|0⟩, |0⟩)`, `u 0 = u 1`,
`densityMix w u = |0⟩⟨0|` is singular of trace 1, and both inequalities are tight at `1`. -/
theorem witness_repeated_vectors :
    let w : Fin 2 → ℝ := ![1 / 2, 1 / 2]
    let u : Fin 2 → Fin 2 → ℂ := ![basis0, basis0]
    let ρ := densityMix w u
    u 0 = u 1 ∧
    ρ = proj0 ∧
    ρ.det = 0 ∧
    ∑ i : Fin 2, w i * ‖innerVec (u i) (u i)‖ = 1 ∧
    rootFidelity ρ ρ = 1 := by
  dsimp only
  have hw : ∀ i : Fin 2, 0 ≤ (![(1 / 2 : ℝ), 1 / 2]) i := by
    intro i; fin_cases i <;> norm_num
  have hsum : ∑ i : Fin 2, (![(1 / 2 : ℝ), 1 / 2]) i = 1 := by
    simp [Fin.sum_univ_two]
    norm_num
  have hu : ∀ i : Fin 2, normSq ((![basis0, basis0]) i) = 1 := by
    intro i; fin_cases i <;> exact normSq_basis0
  have hρ : densityMix (![(1 / 2 : ℝ), 1 / 2]) (![basis0, basis0]) = proj0 := by
    simp only [densityMix, Fin.sum_univ_two, Matrix.cons_val_zero, Matrix.cons_val_one,
      proj0]
    ext a b
    simp only [Matrix.add_apply, Matrix.smul_apply, smul_eq_mul]
    push_cast
    ring
  have hov : ∑ i : Fin 2, (![(1 / 2 : ℝ), 1 / 2]) i *
      ‖innerVec ((![basis0, basis0]) i) ((![basis0, basis0]) i)‖ = 1 := by
    simp [Fin.sum_univ_two, innerVec_basis0_basis0]
    norm_num
  refine ⟨rfl, hρ, ?_, hov, ?_⟩
  · rw [hρ]; exact proj0_det
  · exact rootFidelity_self (densityMix_posSemidef hw _) (densityMix_trace hsum hu)

/-- **Witness 3 (Strict paired-overlap inequality, matching `GRV-005428`)**:
With `w = (1/2, 1/2)`, `u = (|0⟩, |1⟩)`, `v = (|1⟩, |0⟩)`, every paired overlap is `0`,
yet both mixtures equal `(1/2) I₂`, so `0 = ∑ w_i |⟨u_i, v_i⟩| < 1 = F(ρ, σ)`. -/
theorem witness_strict_paired_overlap :
    let w : Fin 2 → ℝ := ![1 / 2, 1 / 2]
    let u : Fin 2 → Fin 2 → ℂ := ![basis0, basis1]
    let v : Fin 2 → Fin 2 → ℂ := ![basis1, basis0]
    let ρ := densityMix w u
    let σ := densityMix w v
    ρ = σ ∧
    ∑ i : Fin 2, w i * ‖innerVec (u i) (v i)‖ = 0 ∧
    rootFidelity ρ σ = 1 ∧
    ∑ i : Fin 2, w i * ‖innerVec (u i) (v i)‖ < rootFidelity ρ σ := by
  dsimp only
  have hw : ∀ i : Fin 2, 0 ≤ (![(1 / 2 : ℝ), 1 / 2]) i := by
    intro i; fin_cases i <;> norm_num
  have hsum : ∑ i : Fin 2, (![(1 / 2 : ℝ), 1 / 2]) i = 1 := by
    simp [Fin.sum_univ_two]
    norm_num
  have hu : ∀ i : Fin 2, normSq ((![basis0, basis1]) i) = 1 := by
    intro i; fin_cases i
    · exact normSq_basis0
    · exact normSq_basis1
  have hEq : densityMix (![(1 / 2 : ℝ), 1 / 2]) (![basis0, basis1]) =
      densityMix (![(1 / 2 : ℝ), 1 / 2]) (![basis1, basis0]) := by
    simp only [densityMix, Fin.sum_univ_two, Matrix.cons_val_zero, Matrix.cons_val_one]
    rw [add_comm]
  have hov : ∑ i : Fin 2, (![(1 / 2 : ℝ), 1 / 2]) i *
      ‖innerVec ((![basis0, basis1]) i) ((![basis1, basis0]) i)‖ = 0 := by
    simp [Fin.sum_univ_two, innerVec_basis0_basis1, innerVec_basis1_basis0]
  have hF : rootFidelity (densityMix (![(1 / 2 : ℝ), 1 / 2]) (![basis0, basis1]))
      (densityMix (![(1 / 2 : ℝ), 1 / 2]) (![basis1, basis0])) = 1 := by
    rw [← hEq]
    exact rootFidelity_self (densityMix_posSemidef hw _) (densityMix_trace hsum hu)
  refine ⟨hEq, hov, hF, ?_⟩
  rw [hov, hF]
  norm_num

/-- **Witness 4 (Rank-zero projection `P = 0` and endpoint probabilities `p = q = 0`)**:
For `P = 0` on any trace-1 PSD states `ρ, σ`, `P` is Hermitian idempotent of rank `0`,
`p = q = 0`, and Inequality 2 gives `F(ρ, σ) ≤ 1`. -/
theorem witness_rank_zero_projection {α : Type*} [Fintype α] [DecidableEq α]
    {ρ σ : Matrix α α ℂ} (hρ : ρ.PosSemidef) (hρTr : ρ.trace = 1)
    (hσ : σ.PosSemidef) (hσTr : σ.trace = 1) :
    let P : Matrix α α ℂ := 0
    P.IsHermitian ∧ P * P = P ∧ P.rank = 0 ∧
    projProb P ρ = 0 ∧ projProb P σ = 0 ∧
    rootFidelity ρ σ ≤
      Real.sqrt (projProb P ρ * projProb P σ) +
        Real.sqrt ((1 - projProb P ρ) * (1 - projProb P σ)) ∧
    rootFidelity ρ σ ≤ 1 := by
  dsimp only
  have hPH : (0 : Matrix α α ℂ).IsHermitian := Matrix.isHermitian_zero
  have hPI : (0 : Matrix α α ℂ) * 0 = 0 := zero_mul 0
  have hRk : (0 : Matrix α α ℂ).rank = 0 := Matrix.rank_zero
  have hp : projProb (0 : Matrix α α ℂ) ρ = 0 := by simp [projProb]
  have hq : projProb (0 : Matrix α α ℂ) σ = 0 := by simp [projProb]
  have hle := rootFidelity_le_proj hρ hρTr hσ hσTr hPH hPI
  have hle1 : rootFidelity ρ σ ≤ 1 := by
    simpa [hp, hq] using hle
  exact ⟨hPH, hPI, hRk, hp, hq, hle, hle1⟩

/-- **Witness 5 (Full-rank projection `P = 1` and endpoint probabilities `p = q = 1`)**:
For `P = 1` on any trace-1 PSD states `ρ, σ`, `p = q = 1`, and Inequality 2 gives `F(ρ, σ) ≤ 1`. -/
theorem witness_full_rank_projection {α : Type*} [Fintype α] [DecidableEq α]
    {ρ σ : Matrix α α ℂ} (hρ : ρ.PosSemidef) (hρTr : ρ.trace = 1)
    (hσ : σ.PosSemidef) (hσTr : σ.trace = 1) :
    let P : Matrix α α ℂ := 1
    P.IsHermitian ∧ P * P = P ∧
    projProb P ρ = 1 ∧ projProb P σ = 1 ∧
    rootFidelity ρ σ ≤
      Real.sqrt (projProb P ρ * projProb P σ) +
        Real.sqrt ((1 - projProb P ρ) * (1 - projProb P σ)) ∧
    rootFidelity ρ σ ≤ 1 := by
  dsimp only
  have hPH : (1 : Matrix α α ℂ).IsHermitian := Matrix.isHermitian_one
  have hPI : (1 : Matrix α α ℂ) * 1 = 1 := one_mul 1
  have hp : projProb (1 : Matrix α α ℂ) ρ = 1 := by simp [projProb, hρTr]
  have hq : projProb (1 : Matrix α α ℂ) σ = 1 := by simp [projProb, hσTr]
  have hle := rootFidelity_le_proj hρ hρTr hσ hσTr hPH hPI
  have hle1 : rootFidelity ρ σ ≤ 1 := by
    simpa [hp, hq] using hle
  exact ⟨hPH, hPI, hp, hq, hle, hle1⟩

/-- **Witness 6 (Opposite endpoint probabilities `p = 1, q = 0` on orthogonal singular mixtures)**:
For singular states `ρ = |0⟩⟨0|`, `σ = |1⟩⟨1|` and `P = |0⟩⟨0|`, `det ρ = det σ = 0`,
`p = 1`, `q = 0`, and both inequalities are tight: `0 = ∑ w_i |⟨u_i, v_i⟩| = F(ρ, σ) = 0`. -/
theorem witness_orthogonal_endpoints :
    proj0.det = 0 ∧ proj1.det = 0 ∧
    projProb proj0 proj0 = 1 ∧ projProb proj0 proj1 = 0 ∧
    rootFidelity proj0 proj1 = 0 := by
  have hρ : proj0.PosSemidef := vecMulVec_star_posSemidef basis0
  have hσ : proj1.PosSemidef := vecMulVec_star_posSemidef basis1
  have hp : projProb proj0 proj0 = 1 := by
    rw [projProb, proj0_idem, proj0_trace, Complex.one_re]
  have hq : projProb proj0 proj1 = 0 := by
    rw [projProb, proj0_mul_proj1, Matrix.trace_zero, Complex.zero_re]
  have hle := rootFidelity_le_proj hρ proj0_trace hσ proj1_trace proj0_herm proj0_idem
  rw [hp, hq] at hle
  have hle0 : rootFidelity proj0 proj1 ≤ 0 := by
    simpa using hle
  have hge0 : 0 ≤ rootFidelity proj0 proj1 := rootFidelity_nonneg hσ
  exact ⟨proj0_det, proj1_det, hp, hq, le_antisymm hle0 hge0⟩

/-- **Witness 7 (Non-vacuous O2H adapter instance with zero weight, repeated states, and rank-0
projector)**: Concrete `q = 1` algorithm on `W = Fin 2`, `E = Unit`, `T = Fin 3` with weights
`(1/2, 1/2, 0)` and rank-zero measurement `M = 0`. -/
theorem witness_o2h_adapter_edge_cases :
    let A : O2HAlgoSpec (Fin 2) Unit Unit 1 :=
      { init := fun _ x => basis0 x.1
        init_unit := fun _ => by
          simpa [normSq, Fintype.sum_prod_type] using normSq_basis0
        stepUnitary := fun _ => 1
        measProj := 0
        measProj_herm := Matrix.isHermitian_zero
        measProj_idem := zero_mul 0 }
    let D : O2HDistSpec (Fin 2) Unit (Fin 3) :=
      { weight := ![1 / 2, 1 / 2, 0]
        weight_nonneg := fun t => by fin_cases t <;> norm_num
        weight_sum := by simp [Fin.sum_univ_three]; norm_num
        perm₀ := fun _ => 1
        perm₁ := ![Equiv.swap 0 1, Equiv.swap 0 1, 1]
        input := fun _ => () }
    D.weight 2 = 0 ∧
    A.measProj.rank = 0 ∧
    o2hAcceptAvg A D false = 0 ∧
    o2hAcceptAvg A D true = 0 ∧
    ∑ t : Fin 3, D.weight t *
      ‖innerVec (A.stateAfter (D.perm₀ t) (D.input t) 1)
                (A.stateAfter (D.perm₁ t) (D.input t) 1)‖ ≤
      rootFidelity
        (densityMix D.weight (fun t => A.stateAfter (D.perm₀ t) (D.input t) 1))
        (densityMix D.weight (fun t => A.stateAfter (D.perm₁ t) (D.input t) 1)) := by
  dsimp only
  let A : O2HAlgoSpec (Fin 2) Unit Unit 1 :=
    { init := fun _ x => basis0 x.1
      init_unit := fun _ => by
        simpa [normSq, Fintype.sum_prod_type] using normSq_basis0
      stepUnitary := fun _ => 1
      measProj := 0
      measProj_herm := Matrix.isHermitian_zero
      measProj_idem := zero_mul 0 }
  let D : O2HDistSpec (Fin 2) Unit (Fin 3) :=
    { weight := ![1 / 2, 1 / 2, 0]
      weight_nonneg := fun t => by fin_cases t <;> norm_num
      weight_sum := by simp [Fin.sum_univ_three]; norm_num
      perm₀ := fun _ => 1
      perm₁ := ![Equiv.swap 0 1, Equiv.swap 0 1, 1]
      input := fun _ => () }
  have hAd := o2h_ensemble_adapter A D
  have hp0 : o2hAcceptAvg A D false = 0 := by
    simp [o2hAcceptAvg, A, normSq]
  have hp1 : o2hAcceptAvg A D true = 0 := by
    simp [o2hAcceptAvg, A, normSq]
  exact ⟨rfl, Matrix.rank_zero, hp0, hp1, hAd.2.2.2.2.2.2.2.2.2.2.2.2.1⟩

end Witnesses

/-! ## Section 9: Top-level bundled statement -/

/-- **Main bundled theorem** for `TASK-116142`:
Combines:
1. Density-matrix trace-1, PSD, and strictly positive rank (ruling out rank-zero mixtures);
2. Inequality 1 (paired-overlap lower bound discharging the mixed-ensemble averaging step);
3. Inequality 2 (common-projection upper bound comparing one binary projective measurement,
   including rank-zero `P = 0`, full-rank `P = 1`, and singular nonzero-rank mixtures);
4. The finite-register O2H ensemble adapter theorem;
5. Checked edge-case witnesses (zero weights, repeated vectors, singular mixtures, strict
   inequality, rank-zero projection, opposite endpoint probabilities). -/
theorem main :
    (∀ {α ι : Type} [Fintype α] [DecidableEq α] [Fintype ι] [DecidableEq ι]
      {w : ι → ℝ}, (∀ i, 0 ≤ w i) → (∑ i : ι, w i = 1) →
      ∀ {u v : ι → α → ℂ}, (∀ i, normSq (u i) = 1) → (∀ i, normSq (v i) = 1) →
      ∀ {P : Matrix α α ℂ}, P.IsHermitian → P * P = P →
      let ρ := densityMix w u
      let σ := densityMix w v
      let p := projProb P ρ
      let q := projProb P σ
      ρ.PosSemidef ∧ ρ.trace = 1 ∧ 0 < ρ.rank ∧
      σ.PosSemidef ∧ σ.trace = 1 ∧ 0 < σ.rank ∧
      p ∈ Set.Icc (0 : ℝ) 1 ∧ q ∈ Set.Icc (0 : ℝ) 1 ∧
      ∑ i : ι, w i * ‖innerVec (u i) (v i)‖ ≤ rootFidelity ρ σ ∧
      rootFidelity ρ σ ≤ Real.sqrt (p * q) + Real.sqrt ((1 - p) * (1 - q))) ∧
    (∀ {W E Z T : Type} [Fintype W] [DecidableEq W] [Fintype E] [DecidableEq E]
      [Fintype T] [DecidableEq T] {q : ℕ} (A : O2HAlgoSpec W E Z q) (D : O2HDistSpec W Z T),
      let Ψ₀ : T → W × E → ℂ := fun t => A.stateAfter (D.perm₀ t) (D.input t) q
      let Ψ₁ : T → W × E → ℂ := fun t => A.stateAfter (D.perm₁ t) (D.input t) q
      let ρ₀ := densityMix D.weight Ψ₀
      let ρ₁ := densityMix D.weight Ψ₁
      let p₀ := o2hAcceptAvg A D false
      let p₁ := o2hAcceptAvg A D true
      (∀ t, normSq (Ψ₀ t) = 1) ∧
      (∀ t, normSq (Ψ₁ t) = 1) ∧
      projProb A.measProj ρ₀ = p₀ ∧
      projProb A.measProj ρ₁ = p₁ ∧
      ∑ t : T, D.weight t * ‖innerVec (Ψ₀ t) (Ψ₁ t)‖ ≤ rootFidelity ρ₀ ρ₁ ∧
      rootFidelity ρ₀ ρ₁ ≤ Real.sqrt (p₀ * p₁) + Real.sqrt ((1 - p₀) * (1 - p₁))) := by
  refine ⟨fun {α ι} _ _ _ _ {w} hw hsum {u v} hu hv {P} hPH hPI =>
    rootFidelity_sandwich hw hsum hu hv hPH hPI, ?_⟩
  intro W E Z T _ _ _ _ _ _ q A D
  have h := o2h_ensemble_adapter A D
  exact ⟨h.1, h.2.1, h.2.2.2.2.2.2.2.2.1, h.2.2.2.2.2.2.2.2.2.1,
    h.2.2.2.2.2.2.2.2.2.2.2.2.1, h.2.2.2.2.2.2.2.2.2.2.2.2.2⟩

end RootFidelityO2H
