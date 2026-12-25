import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds
import Mathlib.Analysis.Real.Pi.Bounds
import Mathlib.Analysis.SpecialFunctions.Sqrt
import Mathlib.Analysis.Calculus.Monotone
import Mathlib.Analysis.Calculus.LocalExtr.Basic
import Mathlib.Topology.Order.MonotoneConvergence
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Algebra.BigOperators.Field
import Mathlib.Data.Fin.VecNotation

set_option autoImplicit false

namespace QueryAllocation

open scoped BigOperators
open Filter Topology Set

/-! ### Section 1: Elementary scalar inequalities -/

lemma abs_sin_le_abs' (x : ℝ) : |Real.sin x| ≤ |x| := by
  have hlip := Real.lipschitzWith_sin.dist_le_mul x 0
  simpa [Real.sin_zero, Real.dist_eq, sub_zero] using hlip

lemma one_sub_cos_le_half_sq (x : ℝ) : 1 - Real.cos x ≤ x ^ 2 / 2 := by
  have h1 : 1 - Real.cos x = 2 * Real.sin (x / 2) ^ 2 := by
    have := Real.cos_two_mul' (x / 2)
    have hsq := Real.sin_sq_add_cos_sq (x / 2)
    have h2 : 2 * (x / 2) = x := by ring
    rw [h2] at this
    nlinarith
  rw [h1]
  have habs : |Real.sin (x / 2)| ≤ |x / 2| := abs_sin_le_abs' (x / 2)
  have hsq : Real.sin (x / 2) ^ 2 ≤ (x / 2) ^ 2 := by
    nlinarith [sq_abs (Real.sin (x / 2)), sq_abs (x / 2), abs_nonneg (Real.sin (x / 2)),
      abs_nonneg (x / 2)]
  nlinarith

lemma sin_ge_sub_cube_div_six {x : ℝ} (hx : 0 ≤ x) : x - x ^ 3 / 6 ≤ Real.sin x := by
  let g : ℝ → ℝ := fun t => Real.sin t - t + t ^ 3 / 6
  have hg_deriv : ∀ t, HasDerivAt g (Real.cos t - 1 + t ^ 2 / 2) t := by
    intro t
    have h1 : HasDerivAt (fun s => Real.sin s - s) (Real.cos t - 1) t :=
      (Real.hasDerivAt_sin t).fun_sub (hasDerivAt_id t)
    have h2 : HasDerivAt (fun s : ℝ => s ^ 3 / 6) (t ^ 2 / 2) t := by
      have hp : HasDerivAt (fun s : ℝ => s ^ 3 / 6) ((3 : ℕ) * t ^ (3 - 1) / 6) t :=
        (hasDerivAt_pow 3 t).div_const 6
      convert hp using 1
      norm_num
      ring
    exact h1.fun_add h2
  have hg_mono : MonotoneOn g (Ici 0) := by
    apply monotoneOn_of_deriv_nonneg (convex_Ici 0)
    · exact fun t _ => (hg_deriv t).continuousAt.continuousWithinAt
    · exact fun t _ => (hg_deriv t).differentiableAt.differentiableWithinAt
    · intro t _
      rw [(hg_deriv t).deriv]
      linarith [one_sub_cos_le_half_sq t]
  have h0 : g 0 ≤ g x := hg_mono (le_refl (0 : ℝ)) hx hx
  simp only [g, Real.sin_zero, zero_pow (by norm_num : 3 ≠ 0), zero_div, sub_self, add_zero] at h0
  linarith

lemma one_sub_cos_ge_quad_sub_quartic (x : ℝ) : x ^ 2 / 2 - x ^ 4 / 24 ≤ 1 - Real.cos x := by
  suffices hnonneg : ∀ y : ℝ, 0 ≤ y → y ^ 2 / 2 - y ^ 4 / 24 ≤ 1 - Real.cos y by
    rcases le_total 0 x with hx | hx
    · exact hnonneg x hx
    · have h := hnonneg (-x) (neg_nonneg.mpr hx)
      have h2 : (-x) ^ 2 = x ^ 2 := by ring
      have h4 : (-x) ^ 4 = x ^ 4 := by ring
      rw [h2, h4, Real.cos_neg] at h
      exact h
  intro y hy
  let f : ℝ → ℝ := fun t => 1 - Real.cos t - t ^ 2 / 2 + t ^ 4 / 24
  have hf_deriv : ∀ t, HasDerivAt f (Real.sin t - t + t ^ 3 / 6) t := by
    intro t
    have h1 : HasDerivAt (fun s => 1 - Real.cos s) (Real.sin t) t :=
      ((hasDerivAt_const t (1 : ℝ)).fun_sub (Real.hasDerivAt_cos t)).congr_deriv (by ring)
    have h2 : HasDerivAt (fun s : ℝ => s ^ 2 / 2) t t :=
      ((hasDerivAt_pow 2 t).div_const 2).congr_deriv (by norm_num)
    have h3 : HasDerivAt (fun s : ℝ => s ^ 4 / 24) (t ^ 3 / 6) t :=
      ((hasDerivAt_pow 4 t).div_const 24).congr_deriv (by norm_num; ring)
    exact (h1.fun_sub h2).fun_add h3
  have hf_mono : MonotoneOn f (Ici 0) := by
    apply monotoneOn_of_deriv_nonneg (convex_Ici 0)
    · exact fun t _ => (hf_deriv t).continuousAt.continuousWithinAt
    · exact fun t _ => (hf_deriv t).differentiableAt.differentiableWithinAt
    · intro t ht
      rw [(hf_deriv t).deriv]
      have ht0 : 0 ≤ t := le_of_lt (by simpa [interior_Ici] using ht)
      linarith [sin_ge_sub_cube_div_six ht0]
  have h0 : f 0 ≤ f y := hf_mono (le_refl (0 : ℝ)) hy hy
  simp only [f, Real.cos_zero, sub_self, zero_pow (by norm_num : 2 ≠ 0),
    zero_pow (by norm_num : 4 ≠ 0), zero_div, add_zero] at h0
  linarith

lemma mul_cos_le_sin {a z : ℝ} (ha : 0 ≤ a) (hz : 0 ≤ z) (haz : a + z ≤ Real.pi / 2) :
    z * Real.cos (a + z) ≤ Real.sin (a + z) := by
  let ψ : ℝ → ℝ := fun t => Real.sin (a + t) - t * Real.cos (a + t)
  have hψ_deriv : ∀ t, HasDerivAt ψ (t * Real.sin (a + t)) t := by
    intro t
    have ha_add : HasDerivAt (fun s => a + s) 1 t := by
      simpa using (hasDerivAt_const t a).fun_add (hasDerivAt_id t)
    have hsin : HasDerivAt (fun s => Real.sin (a + s)) (Real.cos (a + t) * 1) t :=
      (Real.hasDerivAt_sin (a + t)).comp t ha_add
    have hcos : HasDerivAt (fun s => Real.cos (a + s)) (-Real.sin (a + t) * 1) t :=
      (Real.hasDerivAt_cos (a + t)).comp t ha_add
    have hmul : HasDerivAt (fun s => s * Real.cos (a + s))
        (1 * Real.cos (a + t) + t * (-Real.sin (a + t) * 1)) t :=
      (hasDerivAt_id t).fun_mul hcos
    exact (hsin.fun_sub hmul).congr_deriv (by ring)
  have hψ_mono : MonotoneOn ψ (Icc 0 (Real.pi / 2 - a)) := by
    apply monotoneOn_of_deriv_nonneg (convex_Icc _ _)
    · exact fun t _ => (hψ_deriv t).continuousAt.continuousWithinAt
    · exact fun t _ => (hψ_deriv t).differentiableAt.differentiableWithinAt
    · intro t ht
      rw [(hψ_deriv t).deriv]
      rw [interior_Icc] at ht
      have hsin_nn : 0 ≤ Real.sin (a + t) :=
        Real.sin_nonneg_of_nonneg_of_le_pi (by linarith [ht.1]) (by linarith [ht.2, Real.pi_pos])
      exact mul_nonneg (le_of_lt ht.1) hsin_nn
  have h0 : ψ 0 ≤ ψ z :=
    hψ_mono ⟨le_refl 0, by linarith⟩ ⟨hz, by linarith⟩ hz
  have hsin_a : 0 ≤ Real.sin a :=
    Real.sin_nonneg_of_nonneg_of_le_pi ha (by linarith [Real.pi_pos])
  simp only [ψ, add_zero, zero_mul, sub_zero] at h0
  linarith

lemma sin_div_antitone {a : ℝ} (ha : 0 ≤ a) :
    AntitoneOn (fun z => Real.sin (a + z) / z) (Ioc 0 (Real.pi / 2 - a)) := by
  let g : ℝ → ℝ := fun z => Real.sin (a + z) / z
  have hg_deriv : ∀ z, z ≠ 0 →
      HasDerivAt g ((z * Real.cos (a + z) - Real.sin (a + z)) / z ^ 2) z := by
    intro z hz
    have ha_add : HasDerivAt (fun s => a + s) 1 z := by
      simpa using (hasDerivAt_const z a).fun_add (hasDerivAt_id z)
    have hsin : HasDerivAt (fun s => Real.sin (a + s)) (Real.cos (a + z) * 1) z :=
      (Real.hasDerivAt_sin (a + z)).comp z ha_add
    exact (hsin.fun_div (hasDerivAt_id z) hz).congr_deriv (by simp only [id_eq]; ring)
  apply antitoneOn_of_deriv_nonpos (convex_Ioc _ _)
  · intro z hz
    exact (hg_deriv z (ne_of_gt hz.1)).continuousAt.continuousWithinAt
  · intro z hz
    rw [interior_Ioc] at hz
    exact (hg_deriv z (ne_of_gt hz.1)).differentiableAt.differentiableWithinAt
  · intro z hz
    rw [interior_Ioc] at hz
    rw [(hg_deriv z (ne_of_gt hz.1)).deriv]
    apply div_nonpos_of_nonpos_of_nonneg
    · linarith [mul_cos_le_sin ha (le_of_lt hz.1) (by linarith [hz.2])]
    · positivity

lemma one_sub_cos_le_tangent {a r s : ℝ} (ha : 0 ≤ a) (hr : 0 < r) (hs : 0 ≤ s)
    (har : a + r ≤ Real.pi / 2) (has : a + s ≤ Real.pi / 2) :
    1 - Real.cos (a + s) ≤
      1 - Real.cos (a + r) + Real.sin (a + r) / (2 * r) * (s ^ 2 - r ^ 2) := by
  let c := Real.sin (a + r) / (2 * r)
  let φ : ℝ → ℝ := fun t => (1 - Real.cos (a + t)) - c * t ^ 2
  have hφ_deriv : ∀ t, HasDerivAt φ (Real.sin (a + t) - 2 * c * t) t := by
    intro t
    have ha_add : HasDerivAt (fun u => a + u) 1 t := by
      simpa using (hasDerivAt_const t a).fun_add (hasDerivAt_id t)
    have hcos : HasDerivAt (fun u => Real.cos (a + u)) (-Real.sin (a + t) * 1) t :=
      (Real.hasDerivAt_cos (a + t)).comp t ha_add
    have h1 := (hasDerivAt_const t (1 : ℝ)).fun_sub hcos
    have h2 : HasDerivAt (fun u => c * u ^ 2) (c * ((2 : ℕ) * t ^ (2 - 1))) t :=
      (hasDerivAt_pow 2 t).const_mul c
    exact (h1.fun_sub h2).congr_deriv (by norm_num; ring)
  have h2c : 2 * c = Real.sin (a + r) / r := by
    dsimp [c]; field_simp [ne_of_gt hr]
  suffices hφ_le : φ s ≤ φ r by
    dsimp [φ] at hφ_le
    linarith
  rcases le_total s r with hsr | hrs
  · have hmono : MonotoneOn φ (Icc 0 r) := by
      apply monotoneOn_of_deriv_nonneg (convex_Icc _ _)
      · exact fun t _ => (hφ_deriv t).continuousAt.continuousWithinAt
      · exact fun t _ => (hφ_deriv t).differentiableAt.differentiableWithinAt
      · intro t ht
        rw [interior_Icc] at ht
        rw [(hφ_deriv t).deriv, h2c]
        have hanti := sin_div_antitone ha
          ⟨ht.1, by linarith [ht.2]⟩ ⟨hr, by linarith⟩ (le_of_lt ht.2)
        have hmul := mul_le_mul_of_nonneg_right hanti (le_of_lt ht.1)
        have htne : t ≠ 0 := ne_of_gt ht.1
        rw [div_mul_cancel₀ _ htne] at hmul
        linarith
    exact hmono ⟨hs, hsr⟩ ⟨le_of_lt hr, le_refl r⟩ hsr
  · have hanti_φ : AntitoneOn φ (Icc r (Real.pi / 2 - a)) := by
      apply antitoneOn_of_deriv_nonpos (convex_Icc _ _)
      · exact fun t _ => (hφ_deriv t).continuousAt.continuousWithinAt
      · exact fun t _ => (hφ_deriv t).differentiableAt.differentiableWithinAt
      · intro t ht
        rw [interior_Icc] at ht
        rw [(hφ_deriv t).deriv, h2c]
        have hanti := sin_div_antitone ha
          ⟨hr, by linarith⟩ ⟨lt_trans hr ht.1, by linarith [ht.2]⟩ (le_of_lt ht.1)
        have hmul := mul_le_mul_of_nonneg_right hanti (le_of_lt (lt_trans hr ht.1))
        have htne : t ≠ 0 := ne_of_gt (lt_trans hr ht.1)
        rw [div_mul_cancel₀ _ htne] at hmul
        linarith
    exact hanti_φ ⟨le_refl r, by linarith⟩ ⟨hrs, by linarith⟩ hrs

lemma sin_sub_le_cos_mul_sub {α β : ℝ} (hα : 0 ≤ α) (hαβ : α ≤ β) (hβ : β ≤ Real.pi / 2) :
    0 ≤ Real.sin β - Real.sin α ∧ Real.sin β - Real.sin α ≤ Real.cos α * (β - α) := by
  constructor
  · have hmono : Real.sin α ≤ Real.sin β :=
      Real.sin_le_sin_of_le_of_le_pi_div_two (by linarith [Real.pi_pos]) hβ hαβ
    linarith
  · let ψ : ℝ → ℝ := fun t => Real.sin t - Real.sin α - Real.cos α * (t - α)
    have hψ_deriv : ∀ t, HasDerivAt ψ (Real.cos t - Real.cos α) t := by
      intro t
      have h1 : HasDerivAt (fun u => Real.sin u - Real.sin α) (Real.cos t - 0) t :=
        (Real.hasDerivAt_sin t).fun_sub (hasDerivAt_const t (Real.sin α))
      have h2 : HasDerivAt (fun u => Real.cos α * (u - α)) (Real.cos α * (1 - 0)) t :=
        ((hasDerivAt_id t).fun_sub (hasDerivAt_const t α)).const_mul (Real.cos α)
      exact (h1.fun_sub h2).congr_deriv (by ring)
    have hψ_anti : AntitoneOn ψ (Icc α (Real.pi / 2)) := by
      apply antitoneOn_of_deriv_nonpos (convex_Icc _ _)
      · exact fun t _ => (hψ_deriv t).continuousAt.continuousWithinAt
      · exact fun t _ => (hψ_deriv t).differentiableAt.differentiableWithinAt
      · intro t ht
        rw [interior_Icc] at ht
        rw [(hψ_deriv t).deriv]
        have hcos := Real.cos_le_cos_of_nonneg_of_le_pi hα (by linarith [ht.2, Real.pi_pos])
          (le_of_lt ht.1)
        linarith
    have hle := hψ_anti ⟨le_refl α, by linarith⟩ ⟨hαβ, hβ⟩ hαβ
    simp only [ψ, sub_self, mul_zero] at hle
    linarith

lemma sqrt_one_sub_sq_le {b : ℝ} (hb0 : 0 ≤ b) (hb1 : b ≤ 1) :
    Real.sqrt (1 - b ^ 2) ≤ 1 - b ^ 2 / 2 := by
  have h1 : 0 ≤ 1 - b ^ 2 / 2 := by nlinarith
  rw [← Real.sqrt_sq h1]
  apply Real.sqrt_le_sqrt
  nlinarith [sq_nonneg (b ^ 2)]

lemma sqrt_one_sub_sq_ge {b : ℝ} (hb0 : 0 ≤ b) (hb1 : b ≤ 1 / 2) :
    1 - b ^ 2 / 2 - b ^ 4 ≤ Real.sqrt (1 - b ^ 2) := by
  have hb2 : b ^ 2 ≤ 1 / 4 := by nlinarith
  have h1 : 0 ≤ 1 - b ^ 2 / 2 - b ^ 4 := by nlinarith [sq_nonneg b]
  rw [← Real.sqrt_sq h1]
  apply Real.sqrt_le_sqrt
  nlinarith [sq_nonneg b, sq_nonneg (b ^ 2)]

lemma sqrt_one_sub_strictConcave {x y lam : ℝ} (hx1 : x ≤ 1) (hy1 : y ≤ 1)
    (hxy : x ≠ y) (hl0 : 0 < lam) (hl1 : lam < 1) :
    lam * Real.sqrt (1 - x) + (1 - lam) * Real.sqrt (1 - y) <
      Real.sqrt (1 - (lam * x + (1 - lam) * y)) := by
  have h_lhs_nn : 0 ≤ lam * Real.sqrt (1 - x) + (1 - lam) * Real.sqrt (1 - y) := by
    have : 0 ≤ 1 - lam := by linarith
    positivity
  have hsq_ne : Real.sqrt (1 - x) ≠ Real.sqrt (1 - y) := by
    intro heq
    have := congrArg (fun z => z ^ 2) heq
    rw [Real.sq_sqrt (by linarith), Real.sq_sqrt (by linarith)] at this
    exact hxy (by linarith)
  have hdiff_pos : 0 < (Real.sqrt (1 - x) - Real.sqrt (1 - y)) ^ 2 :=
    sq_pos_of_ne_zero (sub_ne_zero.mpr hsq_ne)
  have hsq_lt : (lam * Real.sqrt (1 - x) + (1 - lam) * Real.sqrt (1 - y)) ^ 2 <
      1 - (lam * x + (1 - lam) * y) := by
    have hexp : (1 - (lam * x + (1 - lam) * y)) -
        (lam * Real.sqrt (1 - x) + (1 - lam) * Real.sqrt (1 - y)) ^ 2 =
        lam * (1 - lam) * (Real.sqrt (1 - x) - Real.sqrt (1 - y)) ^ 2 := by
      have hxsq := Real.sq_sqrt (show 0 ≤ 1 - x by linarith)
      have hysq := Real.sq_sqrt (show 0 ≤ 1 - y by linarith)
      nlinarith
    have hprod : 0 < lam * (1 - lam) * (Real.sqrt (1 - x) - Real.sqrt (1 - y)) ^ 2 := by
      have : 0 < 1 - lam := by linarith
      positivity
    linarith
  rw [← Real.sqrt_sq h_lhs_nn]
  exact Real.sqrt_lt_sqrt (sq_nonneg _) hsq_lt

/-- The coordinatewise certificate envelope `H(c, w)`. -/
noncomputable def H (c w : ℝ) : ℝ :=
  if 2 * c ≤ w then w else c + w ^ 2 / (4 * c)

lemma quad_add_sqrt_le_H {c w b : ℝ} (hc : 0 ≤ c) (hw : 0 < w) (hb0 : 0 ≤ b) (hb1 : b ≤ 1) :
    c * b ^ 2 + w * Real.sqrt (1 - b ^ 2) ≤ H c w := by
  set y := Real.sqrt (1 - b ^ 2)
  have hy0 : 0 ≤ y := Real.sqrt_nonneg _
  have hy1 : y ≤ 1 := by
    rw [← Real.sqrt_one]
    exact Real.sqrt_le_sqrt (by nlinarith)
  have hb2 : b ^ 2 = 1 - y ^ 2 := by
    have h := Real.sq_sqrt (show 0 ≤ 1 - b ^ 2 by nlinarith)
    dsimp [y]
    linarith
  rw [hb2]
  unfold H
  split_ifs with hcw
  · nlinarith [mul_nonneg (show 0 ≤ 1 - y by linarith)
      (show 0 ≤ (w - 2 * c) + c * (1 - y) by nlinarith)]
  · have hc_pos : 0 < c := by linarith
    have hsq : 0 ≤ c * (y - w / (2 * c)) ^ 2 := by positivity
    have hid : c + w ^ 2 / (4 * c) - (c * (1 - y ^ 2) + w * y) =
        c * (y - w / (2 * c)) ^ 2 := by
      field_simp [ne_of_gt hc_pos]
      ring
    linarith

lemma weighted_cauchy_schwarz {ι : Type*} (S : Finset ι) (v b t : ι → ℝ)
    (hv : ∀ i ∈ S, 0 ≤ v i) (ht : ∀ i ∈ S, 0 < t i) :
    (∑ i ∈ S, v i * b i) ^ 2 ≤ (∑ i ∈ S, v i * t i) * (∑ i ∈ S, v i * (b i ^ 2 / t i)) := by
  have hsum : 0 ≤ ∑ i ∈ S, ∑ k ∈ S, v i * v k * t i * t k * (b i / t i - b k / t k) ^ 2 := by
    refine Finset.sum_nonneg fun i hi => Finset.sum_nonneg fun k hk => ?_
    have := hv i hi; have := hv k hk; have := ht i hi; have := ht k hk
    positivity
  have hexp : ∑ i ∈ S, ∑ k ∈ S, v i * v k * t i * t k * (b i / t i - b k / t k) ^ 2 =
      2 * ((∑ i ∈ S, v i * t i) * (∑ i ∈ S, v i * (b i ^ 2 / t i)) - (∑ i ∈ S, v i * b i) ^ 2) := by
    have hterm : ∀ i ∈ S, ∀ k ∈ S,
        v i * v k * t i * t k * (b i / t i - b k / t k) ^ 2 =
          (v i * (b i ^ 2 / t i)) * (v k * t k) + (v i * t i) * (v k * (b k ^ 2 / t k)) -
            2 * ((v i * b i) * (v k * b k)) := by
      intro i hi k hk
      have hti : t i ≠ 0 := ne_of_gt (ht i hi)
      have htk : t k ≠ 0 := ne_of_gt (ht k hk)
      field_simp [hti, htk]
      ring
    calc ∑ i ∈ S, ∑ k ∈ S, v i * v k * t i * t k * (b i / t i - b k / t k) ^ 2
        = ∑ i ∈ S, ∑ k ∈ S, ((v i * (b i ^ 2 / t i)) * (v k * t k) +
            (v i * t i) * (v k * (b k ^ 2 / t k)) - 2 * ((v i * b i) * (v k * b k))) := by
          refine Finset.sum_congr rfl fun i hi => Finset.sum_congr rfl fun k hk => hterm i hi k hk
      _ = (∑ i ∈ S, ∑ k ∈ S, (v i * (b i ^ 2 / t i)) * (v k * t k)) +
          (∑ i ∈ S, ∑ k ∈ S, (v i * t i) * (v k * (b k ^ 2 / t k))) -
          2 * (∑ i ∈ S, ∑ k ∈ S, (v i * b i) * (v k * b k)) := by
          simp only [Finset.sum_sub_distrib, Finset.sum_add_distrib, Finset.mul_sum]
      _ = 2 * ((∑ i ∈ S, v i * t i) * (∑ i ∈ S, v i * (b i ^ 2 / t i)) - (∑ i ∈ S, v i * b i) ^ 2) := by
          simp only [← Finset.mul_sum, ← Finset.sum_mul]
          ring
  linarith

lemma div_one_add_mono {x y : ℝ} (hx : 0 ≤ x) (hxy : x ≤ y) :
    x / (1 + x) ≤ y / (1 + y) := by
  have hx1 : 0 < 1 + x := by linarith
  have hy1 : 0 < 1 + y := by linarith
  rw [div_le_div_iff₀ hx1 hy1]
  nlinarith

lemma div_one_add_jensen {ι : Type*} [Fintype ι] (D z : ι → ℝ)
    (hD : ∀ i, 0 ≤ D i) (hz : ∀ i, 0 ≤ z i) (hW : 0 < ∑ i, D i) :
    (∑ i, D i * (z i / (1 + z i))) / (∑ i, D i) ≤
      ((∑ i, D i * z i) / (∑ i, D i)) / (1 + (∑ i, D i * z i) / (∑ i, D i)) := by
  set W := ∑ i, D i
  set zb := (∑ i, D i * z i) / W
  have hzb : 0 ≤ zb := div_nonneg (Finset.sum_nonneg fun i _ => mul_nonneg (hD i) (hz i)) (le_of_lt hW)
  have hzb1 : 0 < 1 + zb := by linarith
  have htan : ∀ i, z i / (1 + z i) ≤ zb / (1 + zb) + (z i - zb) / (1 + zb) ^ 2 := by
    intro i
    have hzi1 : 0 < 1 + z i := by linarith [hz i]
    have hdiff : zb / (1 + zb) + (z i - zb) / (1 + zb) ^ 2 - z i / (1 + z i) =
        (z i - zb) ^ 2 / ((1 + z i) * (1 + zb) ^ 2) := by
      field_simp [ne_of_gt hzi1, ne_of_gt hzb1]
      ring
    have hnn : 0 ≤ (z i - zb) ^ 2 / ((1 + z i) * (1 + zb) ^ 2) := by positivity
    linarith
  have hsum : ∑ i, D i * (z i / (1 + z i)) ≤
      ∑ i, D i * (zb / (1 + zb) + (z i - zb) / (1 + zb) ^ 2) :=
    Finset.sum_le_sum fun i _ => mul_le_mul_of_nonneg_left (htan i) (hD i)
  have hrhs : ∑ i, D i * (zb / (1 + zb) + (z i - zb) / (1 + zb) ^ 2) = W * (zb / (1 + zb)) := by
    have hzero : ∑ i, D i * (z i - zb) = 0 := by
      simp only [mul_sub, Finset.sum_sub_distrib, ← Finset.sum_mul]
      have hmul : W * zb = ∑ i, D i * z i := mul_div_cancel₀ _ (ne_of_gt hW)
      linarith
    calc ∑ i, D i * (zb / (1 + zb) + (z i - zb) / (1 + zb) ^ 2)
        = (∑ i, D i * (zb / (1 + zb))) + ∑ i, D i * ((z i - zb) / (1 + zb) ^ 2) := by
          simp only [mul_add, Finset.sum_add_distrib]
      _ = W * (zb / (1 + zb)) + (∑ i, D i * (z i - zb)) / (1 + zb) ^ 2 := by
          rw [← Finset.sum_mul, Finset.sum_div]
          congr 1
          refine Finset.sum_congr rfl fun i _ => by ring
      _ = W * (zb / (1 + zb)) := by rw [hzero, zero_div, add_zero]
  rw [div_le_iff₀ hW]
  linarith

lemma coord_contraction {w h d : ℝ} (hw : 0 < w) (hh : 0 ≤ h) (hd : 0 ≤ d) :
    let D := Real.sqrt (w ^ 2 + h ^ 2)
    0 ≤ (h + d) / Real.sqrt (w ^ 2 + (h + d) ^ 2) - h / D ∧
    (h + d) / Real.sqrt (w ^ 2 + (h + d) ^ 2) - h / D ≤ d / Real.sqrt (D ^ 2 + d ^ 2) := by
  intro D
  set D' := Real.sqrt (w ^ 2 + (h + d) ^ 2)
  have hD_pos : 0 < D := Real.sqrt_pos.mpr (by positivity)
  have hD'_pos : 0 < D' := Real.sqrt_pos.mpr (by positivity)
  have hDD' : D ≤ D' := Real.sqrt_le_sqrt (by nlinarith)
  constructor
  · rw [sub_nonneg, div_le_div_iff₀ hD_pos hD'_pos]
    have h1 : 0 ≤ h * D' := by positivity
    have h2 : 0 ≤ (h + d) * D := by positivity
    rw [← Real.sqrt_sq h1, ← Real.sqrt_sq h2]
    apply Real.sqrt_le_sqrt
    have hDsq : D ^ 2 = w ^ 2 + h ^ 2 := Real.sq_sqrt (by positivity)
    have hD'sq : D' ^ 2 = w ^ 2 + (h + d) ^ 2 := Real.sq_sqrt (by positivity)
    rw [mul_pow, mul_pow, hDsq, hD'sq]
    have hdiff : (h + d) ^ 2 * (w ^ 2 + h ^ 2) - h ^ 2 * (w ^ 2 + (h + d) ^ 2) =
        w ^ 2 * d * (2 * h + d) := by ring
    have hnn : 0 ≤ w ^ 2 * d * (2 * h + d) := by positivity
    linarith
  · have hstep1 : (h + d) / D' - h / D ≤ d / D' := by
      have hsub : (h + d) / D' - h / D - d / D' = h * (1 / D' - 1 / D) := by ring
      have hinv : 1 / D' ≤ 1 / D := one_div_le_one_div_of_le hD_pos hDD'
      nlinarith
    have hD'_ge : Real.sqrt (D ^ 2 + d ^ 2) ≤ D' := by
      apply Real.sqrt_le_sqrt
      have hDsq : D ^ 2 = w ^ 2 + h ^ 2 := Real.sq_sqrt (by positivity)
      nlinarith
    have hden_pos : 0 < Real.sqrt (D ^ 2 + d ^ 2) := Real.sqrt_pos.mpr (by positivity)
    have hstep2 : d / D' ≤ d / Real.sqrt (D ^ 2 + d ^ 2) :=
      div_le_div_of_nonneg_left hd hden_pos hD'_ge
    linarith

/-! ### Section 2: Finite scalar query-allocation model -/

/-- Finite scalar optimization model for overlapping angular and mean-error charges. -/
structure Model (ι κ : Type*) [Fintype ι] [Fintype κ] where
  nonempty_ι : Nonempty ι
  w : ι → ℝ
  V : κ → ι → ℝ
  a : κ → ℝ
  w_pos : ∀ i, 0 < w i
  V_nonneg : ∀ j i, 0 ≤ V j i
  a_nonneg : ∀ j, 0 ≤ a j
  angle_le : ∀ j, a j + ∑ i, V j i ≤ Real.pi / 2

/-- The unit cube `[0, 1]^ι`. -/
def InCube {ι : Type*} (b : ι → ℝ) : Prop := ∀ i, 0 ≤ b i ∧ b i ≤ 1

/-- The strictly positive part `(0, 1]^ι` of the unit cube. -/
def InPosCube {ι : Type*} (t : ι → ℝ) : Prop := ∀ i, 0 < t i ∧ t i ≤ 1

lemma InPosCube.inCube {ι : Type*} {t : ι → ℝ} (ht : InPosCube t) : InCube t :=
  fun i => ⟨le_of_lt (ht i).1, (ht i).2⟩

section ModelDefs

variable {ι κ : Type*} [Fintype ι] [Fintype κ] (M : Model ι κ)

/-- Linear charge vector `s = V b`. -/
def Model.applyV (b : ι → ℝ) (j : κ) : ℝ := ∑ i, M.V j i * b i

/-- Objective `F(b) = ∑ j, (1 - cos(a_j + (Vb)_j)) + ∑ i, w_i √(1 - b_i^2)`. -/
noncomputable def Model.F (b : ι → ℝ) : ℝ :=
  ∑ j, (1 - Real.cos (M.a j + M.applyV b j)) + ∑ i, M.w i * Real.sqrt (1 - b i ^ 2)

/-- Gradient vector `h(t) = Vᵀ sin(a + V t)`. -/
noncomputable def Model.h (t : ι → ℝ) (i : ι) : ℝ :=
  ∑ j, M.V j i * Real.sin (M.a j + M.applyV t j)

/-- Tangent quadratic coefficients `c_i(t) = h_i(t) / (2 t_i)`. -/
noncomputable def Model.c (t : ι → ℝ) (i : ι) : ℝ :=
  M.h t i / (2 * t i)

/-- Dual upper-bound certificate evaluated at a trial vector `t`. -/
noncomputable def Model.cert (t : ι → ℝ) : ℝ :=
  ∑ j, (1 - Real.cos (M.a j + M.applyV t j) -
    M.applyV t j * Real.sin (M.a j + M.applyV t j) / 2) +
  ∑ i, H (M.c t i) (M.w i)

/-- Fixed-point update map `T_i(t) = h_i(t) / √(w_i^2 + h_i(t)^2)`. -/
noncomputable def Model.T (t : ι → ℝ) (i : ι) : ℝ :=
  M.h t i / Real.sqrt (M.w i ^ 2 + M.h t i ^ 2)

/-- `n`-th iterate of `T` starting from the all-ones vector. -/
noncomputable def Model.iter (n : ℕ) : ι → ℝ :=
  M.T^[n] (fun _ => 1)

/-- `u` maximizes `F` over the unit cube `[0, 1]^ι`. -/
def Model.IsMaximizer (u : ι → ℝ) : Prop :=
  InCube u ∧ ∀ b, InCube b → M.F b ≤ M.F u

lemma Model.applyV_nonneg {b : ι → ℝ} (hb : ∀ i, 0 ≤ b i) (j : κ) :
    0 ≤ M.applyV b j :=
  Finset.sum_nonneg fun i _ => mul_nonneg (M.V_nonneg j i) (hb i)

lemma Model.applyV_le_rowSum {b : ι → ℝ} (hb : ∀ i, b i ≤ 1) (j : κ) :
    M.applyV b j ≤ ∑ i, M.V j i := by
  refine Finset.sum_le_sum fun i _ => ?_
  calc M.V j i * b i ≤ M.V j i * 1 := mul_le_mul_of_nonneg_left (hb i) (M.V_nonneg j i)
    _ = M.V j i := mul_one _

lemma Model.angle_in_range {b : ι → ℝ} (hb : InCube b) (j : κ) :
    0 ≤ M.a j + M.applyV b j ∧ M.a j + M.applyV b j ≤ Real.pi / 2 := by
  constructor
  · exact add_nonneg (M.a_nonneg j) (M.applyV_nonneg (fun i => (hb i).1) j)
  · linarith [M.applyV_le_rowSum (fun i => (hb i).2) j, M.angle_le j]

lemma Model.sin_nonneg {b : ι → ℝ} (hb : InCube b) (j : κ) :
    0 ≤ Real.sin (M.a j + M.applyV b j) := by
  have hr := M.angle_in_range hb j
  exact Real.sin_nonneg_of_nonneg_of_le_pi hr.1 (by linarith [hr.2, Real.pi_pos])

lemma Model.cos_nonneg {b : ι → ℝ} (hb : InCube b) (j : κ) :
    0 ≤ Real.cos (M.a j + M.applyV b j) := by
  have hr := M.angle_in_range hb j
  exact Real.cos_nonneg_of_mem_Icc ⟨by linarith [hr.1, Real.pi_pos], hr.2⟩

lemma Model.h_nonneg {t : ι → ℝ} (ht : InCube t) (i : ι) : 0 ≤ M.h t i :=
  Finset.sum_nonneg fun j _ => mul_nonneg (M.V_nonneg j i) (M.sin_nonneg ht j)

lemma Model.T_lt_one {t : ι → ℝ} (ht : InCube t) (i : ι) : M.T t i < 1 := by
  unfold Model.T
  have hh := M.h_nonneg ht i
  have hw := M.w_pos i
  have hden : 0 < Real.sqrt (M.w i ^ 2 + M.h t i ^ 2) := Real.sqrt_pos.mpr (by positivity)
  rw [div_lt_one hden]
  calc M.h t i = Real.sqrt (M.h t i ^ 2) := (Real.sqrt_sq hh).symm
    _ < Real.sqrt (M.w i ^ 2 + M.h t i ^ 2) := Real.sqrt_lt_sqrt (sq_nonneg _) (by nlinarith)

lemma Model.T_inCube {t : ι → ℝ} (ht : InCube t) : InCube (M.T t) := by
  intro i
  constructor
  · unfold Model.T
    exact div_nonneg (M.h_nonneg ht i) (Real.sqrt_nonneg _)
  · exact le_of_lt (M.T_lt_one ht i)

lemma Model.T_mono {b t : ι → ℝ} (hb : InCube b) (ht : InCube t) (hbt : ∀ i, b i ≤ t i) :
    ∀ i, M.T b i ≤ M.T t i := by
  intro i
  have hVb : ∀ j, M.applyV b j ≤ M.applyV t j := fun j =>
    Finset.sum_le_sum fun k _ => mul_le_mul_of_nonneg_left (hbt k) (M.V_nonneg j k)
  have hh : M.h b i ≤ M.h t i := by
    refine Finset.sum_le_sum fun j _ => ?_
    apply mul_le_mul_of_nonneg_left _ (M.V_nonneg j i)
    have hrb := M.angle_in_range hb j
    have hrt := M.angle_in_range ht j
    exact Real.sin_le_sin_of_le_of_le_pi_div_two
      (by linarith [hrb.1, Real.pi_pos]) hrt.2 (by linarith [hVb j])
  have hcc := coord_contraction (M.w_pos i) (M.h_nonneg hb i) (sub_nonneg.mpr hh)
  have hsum : M.h b i + (M.h t i - M.h b i) = M.h t i := by ring
  simpa [Model.T, hsum, sub_nonneg] using hcc.1

/-- Dropping rows of zeros shifts `F` by a constant and leaves `h` and `T` unchanged. -/
noncomputable def Model.dropZeroRows [DecidablePred (fun j : κ => ∃ i, M.V j i ≠ 0)] :
    Model ι {j : κ // ∃ i, M.V j i ≠ 0} where
  nonempty_ι := M.nonempty_ι
  w := M.w
  V := fun j i => M.V j.1 i
  a := fun j => M.a j.1
  w_pos := M.w_pos
  V_nonneg := fun j i => M.V_nonneg j.1 i
  a_nonneg := fun j => M.a_nonneg j.1
  angle_le := fun j => M.angle_le j.1

lemma Model.dropZeroRows_F [DecidablePred (fun j : κ => ∃ i, M.V j i ≠ 0)] (b : ι → ℝ) :
    M.F b = M.dropZeroRows.F b +
      ∑ j ∈ Finset.univ.filter (fun j : κ => ¬ ∃ i, M.V j i ≠ 0), (1 - Real.cos (M.a j)) := by
  unfold Model.F Model.dropZeroRows Model.applyV
  dsimp only
  have hsplit := (Finset.sum_filter_add_sum_filter_not Finset.univ
    (fun j : κ => ∃ i, M.V j i ≠ 0)
    (fun j => 1 - Real.cos (M.a j + ∑ i, M.V j i * b i))).symm
  rw [hsplit]
  have hnz : ∑ j ∈ Finset.univ.filter (fun j : κ => ∃ i, M.V j i ≠ 0),
      (1 - Real.cos (M.a j + ∑ i, M.V j i * b i)) =
      ∑ j : {j : κ // ∃ i, M.V j i ≠ 0},
        (1 - Real.cos (M.a j.1 + ∑ i, M.V j.1 i * b i)) :=
    Finset.sum_subtype (p := fun j : κ => ∃ i, M.V j i ≠ 0)
      (Finset.univ.filter (fun j : κ => ∃ i, M.V j i ≠ 0))
      (fun j => by simp)
      (fun j => 1 - Real.cos (M.a j + ∑ i, M.V j i * b i))
  have hz : ∑ j ∈ Finset.univ.filter (fun j : κ => ¬ ∃ i, M.V j i ≠ 0),
      (1 - Real.cos (M.a j + ∑ i, M.V j i * b i)) =
      ∑ j ∈ Finset.univ.filter (fun j : κ => ¬ ∃ i, M.V j i ≠ 0),
        (1 - Real.cos (M.a j)) := by
    refine Finset.sum_congr rfl fun j hj => ?_
    simp only [Finset.mem_filter, Finset.mem_univ, true_and, not_exists, not_not] at hj
    have hsum : ∑ i, M.V j i * b i = 0 := Finset.sum_eq_zero fun i _ => by rw [hj i, zero_mul]
    rw [hsum, add_zero]
  rw [hnz, hz]
  ring

/-! ### Section 3: Certificate from any strictly positive trial & equality at positive fixed points -/

/-- Support-restricted per-row tangent bound. -/
lemma Model.row_tangent_on_support {S : Finset ι} {t b : ι → ℝ}
    (ht : InCube t) (hb : InCube b)
    (htS : ∀ i ∈ S, 0 < t i)
    (ht0 : ∀ i, i ∉ S → t i = 0)
    (hb0 : ∀ i, i ∉ S → b i = 0) (j : κ) :
    1 - Real.cos (M.a j + M.applyV b j) ≤
      1 - Real.cos (M.a j + M.applyV t j) -
        M.applyV t j * Real.sin (M.a j + M.applyV t j) / 2 +
      (Real.sin (M.a j + M.applyV t j) / 2) * ∑ i ∈ S, M.V j i * (b i ^ 2 / t i) := by
  have hr_eq : M.applyV t j = ∑ i ∈ S, M.V j i * t i := by
    unfold Model.applyV
    symm
    refine Finset.sum_subset (Finset.subset_univ S) fun i _ hi => ?_
    rw [ht0 i hi, mul_zero]
  have hs_eq : M.applyV b j = ∑ i ∈ S, M.V j i * b i := by
    unfold Model.applyV
    symm
    refine Finset.sum_subset (Finset.subset_univ S) fun i _ hi => ?_
    rw [hb0 i hi, mul_zero]
  have hr_nn : 0 ≤ M.applyV t j := M.applyV_nonneg (fun i => (ht i).1) j
  rcases eq_or_lt_of_le hr_nn with hr0 | hr_pos
  · have hV0 : ∀ i ∈ S, M.V j i = 0 := by
      intro i hi
      have hsum0 : ∑ k ∈ S, M.V j k * t k = 0 := hr_eq.symm.trans hr0.symm
      have hterm0 := (Finset.sum_eq_zero_iff_of_nonneg
        (fun k hk => mul_nonneg (M.V_nonneg j k) (le_of_lt (htS k hk)))).mp hsum0 i hi
      exact (mul_eq_zero.mp hterm0).resolve_right (ne_of_gt (htS i hi))
    have hs0 : M.applyV b j = 0 := by
      rw [hs_eq]
      exact Finset.sum_eq_zero fun i hi => by rw [hV0 i hi, zero_mul]
    have hq0 : ∑ i ∈ S, M.V j i * (b i ^ 2 / t i) = 0 :=
      Finset.sum_eq_zero fun i hi => by rw [hV0 i hi, zero_mul]
    rw [← hr0, hs0, hq0]
    ring_nf
    exact le_refl _
  · have htan := one_sub_cos_le_tangent (M.a_nonneg j) hr_pos
      (M.applyV_nonneg (fun i => (hb i).1) j)
      (M.angle_in_range ht j).2 (M.angle_in_range hb j).2
    have hcs := weighted_cauchy_schwarz S (M.V j) b t (fun i _ => M.V_nonneg j i) htS
    rw [← hs_eq, ← hr_eq] at hcs
    have hsin_nn : 0 ≤ Real.sin (M.a j + M.applyV t j) := M.sin_nonneg ht j
    have hdiv : M.applyV b j ^ 2 / M.applyV t j ≤ ∑ i ∈ S, M.V j i * (b i ^ 2 / t i) := by
      rw [div_le_iff₀ hr_pos]
      linarith
    have hmul : Real.sin (M.a j + M.applyV t j) / 2 * (M.applyV b j ^ 2 / M.applyV t j) ≤
        Real.sin (M.a j + M.applyV t j) / 2 * ∑ i ∈ S, M.V j i * (b i ^ 2 / t i) :=
      mul_le_mul_of_nonneg_left hdiv (by positivity)
    have hrne : M.applyV t j ≠ 0 := ne_of_gt hr_pos
    have halg : Real.sin (M.a j + M.applyV t j) / (2 * M.applyV t j) *
        (M.applyV b j ^ 2 - M.applyV t j ^ 2) =
        Real.sin (M.a j + M.applyV t j) / 2 * (M.applyV b j ^ 2 / M.applyV t j) -
        M.applyV t j * Real.sin (M.a j + M.applyV t j) / 2 := by
      field_simp [hrne]
    linarith

/-- Certificate upper bound: for any strictly positive trial `t ∈ (0, 1]^ι` and any `b ∈ [0, 1]^ι`,
`F(b) ≤ cert(t)`. -/
theorem Model.F_le_cert {t b : ι → ℝ} (ht : InPosCube t) (hb : InCube b) :
    M.F b ≤ M.cert t := by
  have hrow := fun j => M.row_tangent_on_support (S := Finset.univ) ht.inCube hb
    (fun i _ => (ht i).1) (fun i hi => absurd (Finset.mem_univ i) hi)
    (fun i hi => absurd (Finset.mem_univ i) hi) j
  have hsum_j := Finset.sum_le_sum (s := Finset.univ) fun j _ => hrow j
  have hswap : ∑ j : κ, (Real.sin (M.a j + M.applyV t j) / 2) *
      ∑ i : ι, M.V j i * (b i ^ 2 / t i) = ∑ i : ι, M.c t i * b i ^ 2 := by
    calc ∑ j : κ, (Real.sin (M.a j + M.applyV t j) / 2) * ∑ i : ι, M.V j i * (b i ^ 2 / t i)
        = ∑ j : κ, ∑ i : ι, (M.V j i * Real.sin (M.a j + M.applyV t j)) * (b i ^ 2 / (2 * t i)) := by
          refine Finset.sum_congr rfl fun j _ => ?_
          rw [Finset.mul_sum]
          refine Finset.sum_congr rfl fun i _ => by ring
      _ = ∑ i : ι, ∑ j : κ, (M.V j i * Real.sin (M.a j + M.applyV t j)) * (b i ^ 2 / (2 * t i)) :=
          Finset.sum_comm
      _ = ∑ i : ι, M.c t i * b i ^ 2 := by
          refine Finset.sum_congr rfl fun i _ => ?_
          rw [← Finset.sum_mul]
          unfold Model.c Model.h
          ring
  have hsum_i : ∑ i : ι, (M.c t i * b i ^ 2 + M.w i * Real.sqrt (1 - b i ^ 2)) ≤
      ∑ i : ι, H (M.c t i) (M.w i) := by
    refine Finset.sum_le_sum fun i _ => ?_
    have hc_nn : 0 ≤ M.c t i := div_nonneg (M.h_nonneg ht.inCube i) (by linarith [(ht i).1])
    exact quad_add_sqrt_le_H hc_nn (M.w_pos i) (hb i).1 (hb i).2
  unfold Model.F Model.cert
  rw [Finset.sum_add_distrib] at hsum_j hsum_i
  rw [hswap] at hsum_j
  linarith

/-- Equality holds in the certificate at every strictly positive fixed point of `T`. -/
theorem Model.cert_eq_F_of_pos_fixed {t : ι → ℝ} (ht : InPosCube t) (hfix : M.T t = t) :
    M.cert t = M.F t := by
  have hsum_r : ∑ j : κ, M.applyV t j * Real.sin (M.a j + M.applyV t j) / 2 =
      ∑ i : ι, t i * M.h t i / 2 := by
    calc ∑ j : κ, M.applyV t j * Real.sin (M.a j + M.applyV t j) / 2
        = ∑ j : κ, ∑ i : ι, M.V j i * Real.sin (M.a j + M.applyV t j) * t i / 2 := by
          refine Finset.sum_congr rfl fun j _ => ?_
          unfold Model.applyV
          rw [Finset.sum_mul, Finset.sum_div]
          refine Finset.sum_congr rfl fun i _ => by ring
      _ = ∑ i : ι, ∑ j : κ, M.V j i * Real.sin (M.a j + M.applyV t j) * t i / 2 :=
          Finset.sum_comm
      _ = ∑ i : ι, t i * M.h t i / 2 := by
          refine Finset.sum_congr rfl fun i _ => ?_
          unfold Model.h
          rw [Finset.mul_sum, Finset.sum_div]
          refine Finset.sum_congr rfl fun j _ => by ring
  have hcoord : ∀ i : ι, H (M.c t i) (M.w i) - t i * M.h t i / 2 =
      M.w i * Real.sqrt (1 - t i ^ 2) := by
    intro i
    have hti : t i = M.h t i / Real.sqrt (M.w i ^ 2 + M.h t i ^ 2) :=
      (congrFun hfix i).symm
    set D := Real.sqrt (M.w i ^ 2 + M.h t i ^ 2)
    have hw := M.w_pos i
    have hD_pos : 0 < D := Real.sqrt_pos.mpr (by positivity)
    have hD_sq : D ^ 2 = M.w i ^ 2 + M.h t i ^ 2 := Real.sq_sqrt (by positivity)
    have hh_pos : 0 < M.h t i := by
      have htp := (ht i).1
      rw [hti] at htp
      exact (div_pos_iff_of_pos_right hD_pos).mp htp
    have hc_eq : M.c t i = D / 2 := by
      unfold Model.c
      rw [hti]
      field_simp [ne_of_gt hh_pos, ne_of_gt hD_pos]
    have hD_gt_w : M.w i < D := by
      rw [← Real.sqrt_sq (le_of_lt hw)]
      exact Real.sqrt_lt_sqrt (sq_nonneg _) (by nlinarith)
    have hH_eq : H (M.c t i) (M.w i) = D / 2 + M.w i ^ 2 / (2 * D) := by
      unfold H
      rw [hc_eq]
      have hnot : ¬ (2 * (D / 2) ≤ M.w i) := by linarith
      rw [if_neg hnot]
      field_simp [ne_of_gt hD_pos]
      ring
    have hsqrt_eq : Real.sqrt (1 - t i ^ 2) = M.w i / D := by
      rw [hti]
      have h1 : 1 - (M.h t i / D) ^ 2 = (M.w i / D) ^ 2 := by
        field_simp [ne_of_gt hD_pos]
        linarith
      rw [h1, Real.sqrt_sq (div_nonneg (le_of_lt hw) (le_of_lt hD_pos))]
    rw [hH_eq, hsqrt_eq, hti]
    field_simp [ne_of_gt hD_pos]
    nlinarith
  unfold Model.cert Model.F
  have hsub : ∑ j : κ, (1 - Real.cos (M.a j + M.applyV t j) -
        M.applyV t j * Real.sin (M.a j + M.applyV t j) / 2) =
      (∑ j : κ, (1 - Real.cos (M.a j + M.applyV t j))) -
        ∑ j : κ, M.applyV t j * Real.sin (M.a j + M.applyV t j) / 2 :=
    Finset.sum_sub_distrib _ _
  rw [hsub, hsum_r]
  have hsum_c : ∑ i : ι, (H (M.c t i) (M.w i) - t i * M.h t i / 2) =
      ∑ i : ι, M.w i * Real.sqrt (1 - t i ^ 2) :=
    Finset.sum_congr rfl fun i _ => hcoord i
  rw [Finset.sum_sub_distrib] at hsum_c
  linarith

theorem Model.pos_fixed_isMaximizer {t : ι → ℝ} (ht : InPosCube t) (hfix : M.T t = t) :
    M.IsMaximizer t :=
  ⟨ht.inCube, fun b hb => by rw [← M.cert_eq_F_of_pos_fixed ht hfix]; exact M.F_le_cert ht hb⟩

/-- Support-restricted certificate for any fixed point `t ∈ [0, 1]^ι` of `T`:
moving down to any vector `b` supported within `supp(t)` cannot improve `F`. -/
lemma Model.F_le_of_support_fixed {t b : ι → ℝ} (ht : InCube t) (hb : InCube b)
    (hfix : M.T t = t) (hsupp : ∀ i, t i = 0 → b i = 0) :
    M.F b ≤ M.F t := by
  classical
  let S : Finset ι := Finset.univ.filter (fun i => 0 < t i)
  have htS : ∀ i ∈ S, 0 < t i := fun i hi => (Finset.mem_filter.mp hi).2
  have ht0 : ∀ i, i ∉ S → t i = 0 := by
    intro i hi
    simp only [S, Finset.mem_filter, Finset.mem_univ, true_and, not_lt] at hi
    exact le_antisymm hi (ht i).1
  have hb0 : ∀ i, i ∉ S → b i = 0 := fun i hi => hsupp i (ht0 i hi)
  have hrow := fun j => M.row_tangent_on_support ht hb htS ht0 hb0 j
  have hsum_j := Finset.sum_le_sum (s := Finset.univ) fun j _ => hrow j
  have hswap : ∑ j : κ, (Real.sin (M.a j + M.applyV t j) / 2) *
      ∑ i ∈ S, M.V j i * (b i ^ 2 / t i) = ∑ i ∈ S, M.c t i * b i ^ 2 := by
    calc ∑ j : κ, (Real.sin (M.a j + M.applyV t j) / 2) * ∑ i ∈ S, M.V j i * (b i ^ 2 / t i)
        = ∑ j : κ, ∑ i ∈ S, (M.V j i * Real.sin (M.a j + M.applyV t j)) * (b i ^ 2 / (2 * t i)) := by
          refine Finset.sum_congr rfl fun j _ => ?_
          rw [Finset.mul_sum]
          refine Finset.sum_congr rfl fun i _ => by ring
      _ = ∑ i ∈ S, ∑ j : κ, (M.V j i * Real.sin (M.a j + M.applyV t j)) * (b i ^ 2 / (2 * t i)) :=
          Finset.sum_comm
      _ = ∑ i ∈ S, M.c t i * b i ^ 2 := by
          refine Finset.sum_congr rfl fun i _ => ?_
          rw [← Finset.sum_mul]
          unfold Model.c Model.h
          ring
  have hsum_r : ∑ j : κ, M.applyV t j * Real.sin (M.a j + M.applyV t j) / 2 =
      ∑ i ∈ S, t i * M.h t i / 2 := by
    have hV_S : ∀ j, M.applyV t j = ∑ i ∈ S, M.V j i * t i := fun j => by
      unfold Model.applyV
      symm
      exact Finset.sum_subset (Finset.subset_univ S) fun i _ hi => by rw [ht0 i hi, mul_zero]
    calc ∑ j : κ, M.applyV t j * Real.sin (M.a j + M.applyV t j) / 2
        = ∑ j : κ, ∑ i ∈ S, M.V j i * Real.sin (M.a j + M.applyV t j) * t i / 2 := by
          refine Finset.sum_congr rfl fun j _ => ?_
          rw [hV_S j, Finset.sum_mul, Finset.sum_div]
          refine Finset.sum_congr rfl fun i _ => by ring
      _ = ∑ i ∈ S, ∑ j : κ, M.V j i * Real.sin (M.a j + M.applyV t j) * t i / 2 :=
          Finset.sum_comm
      _ = ∑ i ∈ S, t i * M.h t i / 2 := by
          refine Finset.sum_congr rfl fun i _ => ?_
          unfold Model.h
          rw [Finset.mul_sum, Finset.sum_div]
          refine Finset.sum_congr rfl fun j _ => by ring
  have hcoord : ∀ i ∈ S,
      M.c t i * b i ^ 2 + M.w i * Real.sqrt (1 - b i ^ 2) - t i * M.h t i / 2 ≤
      M.w i * Real.sqrt (1 - t i ^ 2) := by
    intro i hi
    have htp : 0 < t i := htS i hi
    have hti : t i = M.h t i / Real.sqrt (M.w i ^ 2 + M.h t i ^ 2) := (congrFun hfix i).symm
    set D := Real.sqrt (M.w i ^ 2 + M.h t i ^ 2)
    have hw := M.w_pos i
    have hD_pos : 0 < D := Real.sqrt_pos.mpr (by positivity)
    have hD_sq : D ^ 2 = M.w i ^ 2 + M.h t i ^ 2 := Real.sq_sqrt (by positivity)
    have hh_pos : 0 < M.h t i := by
      rw [hti] at htp
      exact (div_pos_iff_of_pos_right hD_pos).mp htp
    have hc_eq : M.c t i = D / 2 := by
      unfold Model.c; rw [hti]; field_simp [ne_of_gt hh_pos, ne_of_gt hD_pos]
    have hc_nn : 0 ≤ M.c t i := by rw [hc_eq]; positivity
    have hD_gt_w : M.w i < D := by
      rw [← Real.sqrt_sq (le_of_lt hw)]
      exact Real.sqrt_lt_sqrt (sq_nonneg _) (by nlinarith)
    have hH_eq : H (M.c t i) (M.w i) = D / 2 + M.w i ^ 2 / (2 * D) := by
      unfold H; rw [hc_eq, if_neg (by linarith)]; field_simp [ne_of_gt hD_pos]; ring
    have hsqrt_eq : Real.sqrt (1 - t i ^ 2) = M.w i / D := by
      rw [hti]
      have h1 : 1 - (M.h t i / D) ^ 2 = (M.w i / D) ^ 2 := by
        field_simp [ne_of_gt hD_pos]; linarith
      rw [h1, Real.sqrt_sq (div_nonneg (le_of_lt hw) (le_of_lt hD_pos))]
    have hle := quad_add_sqrt_le_H hc_nn hw (hb i).1 (hb i).2
    have heq : H (M.c t i) (M.w i) - t i * M.h t i / 2 = M.w i * Real.sqrt (1 - t i ^ 2) := by
      rw [hH_eq, hsqrt_eq, hti]
      field_simp [ne_of_gt hD_pos]
      nlinarith
    linarith
  have hsqrt_split : ∀ (x : ι → ℝ),
      ∑ i : ι, M.w i * Real.sqrt (1 - x i ^ 2) =
      (∑ i ∈ S, M.w i * Real.sqrt (1 - x i ^ 2)) +
      ∑ i ∈ Sᶜ, M.w i * Real.sqrt (1 - x i ^ 2) := fun x => by
    rw [← Finset.sum_union disjoint_compl_right, Finset.union_compl]
  have hcompl_eq : ∑ i ∈ Sᶜ, M.w i * Real.sqrt (1 - b i ^ 2) =
      ∑ i ∈ Sᶜ, M.w i * Real.sqrt (1 - t i ^ 2) := by
    refine Finset.sum_congr rfl fun i hi => ?_
    have hni : i ∉ S := Finset.mem_compl.mp hi
    rw [hb0 i hni, ht0 i hni]
  unfold Model.F
  rw [hsqrt_split b, hsqrt_split t, hcompl_eq]
  conv_rhs at hsum_j => rw [Finset.sum_add_distrib, Finset.sum_sub_distrib, hswap, hsum_r]
  have hS := Finset.sum_le_sum hcoord
  rw [Finset.sum_sub_distrib, Finset.sum_add_distrib] at hS
  linarith

/-! ### Section 4: Strict concavity in squared coordinates, unique maximizer, and convergence -/

/-- Strict concavity of `F` in squared coordinates `x_i = b_i^2`. -/
lemma Model.F_strictConcave_sq {u v : ι → ℝ} {lam : ℝ}
    (hu : InCube u) (hv : InCube v) (huv : u ≠ v) (hl0 : 0 < lam) (hl1 : lam < 1) :
    let b := fun i => Real.sqrt (lam * u i ^ 2 + (1 - lam) * v i ^ 2)
    InCube b ∧ lam * M.F u + (1 - lam) * M.F v < M.F b := by
  intro b
  have hb_in : InCube b := by
    intro i
    have hu2 : u i ^ 2 ≤ 1 := by nlinarith [(hu i).1, (hu i).2]
    have hv2 : v i ^ 2 ≤ 1 := by nlinarith [(hv i).1, (hv i).2]
    constructor
    · exact Real.sqrt_nonneg _
    · rw [← Real.sqrt_one]
      exact Real.sqrt_le_sqrt (by nlinarith)
  refine ⟨hb_in, ?_⟩
  have hrow : ∀ j : κ,
      lam * (1 - Real.cos (M.a j + M.applyV u j)) +
        (1 - lam) * (1 - Real.cos (M.a j + M.applyV v j)) ≤
      1 - Real.cos (M.a j + M.applyV b j) := by
    intro j
    set su := M.applyV u j
    set sv := M.applyV v j
    set sb := M.applyV b j
    have hsu_nn : 0 ≤ su := M.applyV_nonneg (fun i => (hu i).1) j
    have hsv_nn : 0 ≤ sv := M.applyV_nonneg (fun i => (hv i).1) j
    have hsb_nn : 0 ≤ sb := M.applyV_nonneg (fun i => (hb_in i).1) j
    have hsb_sq : lam * su ^ 2 + (1 - lam) * sv ^ 2 ≤ sb ^ 2 := by
      have hpair : ∀ i k : ι,
          lam * (u i * u k) + (1 - lam) * (v i * v k) ≤ b i * b k := by
        intro i k
        have huik : 0 ≤ u i * u k := mul_nonneg (hu i).1 (hu k).1
        have hvik : 0 ≤ v i * v k := mul_nonneg (hv i).1 (hv k).1
        have hnn : 0 ≤ lam * (u i * u k) + (1 - lam) * (v i * v k) := by nlinarith
        have hbi_nn : 0 ≤ b i := Real.sqrt_nonneg _
        have hbk_nn : 0 ≤ b k := Real.sqrt_nonneg _
        rw [← Real.sqrt_sq hnn, ← Real.sqrt_sq (mul_nonneg hbi_nn hbk_nn)]
        apply Real.sqrt_le_sqrt
        have hbi_sq : b i ^ 2 = lam * u i ^ 2 + (1 - lam) * v i ^ 2 :=
          Real.sq_sqrt (by nlinarith [sq_nonneg (u i), sq_nonneg (v i)])
        have hbk_sq : b k ^ 2 = lam * u k ^ 2 + (1 - lam) * v k ^ 2 :=
          Real.sq_sqrt (by nlinarith [sq_nonneg (u k), sq_nonneg (v k)])
        have hcs : (b i * b k) ^ 2 - (lam * (u i * u k) + (1 - lam) * (v i * v k)) ^ 2 =
            lam * (1 - lam) * (u i * v k - v i * u k) ^ 2 := by
          have : (b i * b k) ^ 2 = b i ^ 2 * b k ^ 2 := by ring
          rw [this, hbi_sq, hbk_sq]
          ring
        have hge : 0 ≤ lam * (1 - lam) * (u i * v k - v i * u k) ^ 2 := by
          have : 0 ≤ 1 - lam := by linarith
          positivity
        linarith
      have hsu2 : su ^ 2 = ∑ i, ∑ k, M.V j i * M.V j k * (u i * u k) := by
        dsimp [su, Model.applyV]
        rw [sq, Finset.sum_mul]
        refine Finset.sum_congr rfl fun i _ => ?_
        rw [Finset.mul_sum]
        refine Finset.sum_congr rfl fun k _ => by ring
      have hsv2 : sv ^ 2 = ∑ i, ∑ k, M.V j i * M.V j k * (v i * v k) := by
        dsimp [sv, Model.applyV]
        rw [sq, Finset.sum_mul]
        refine Finset.sum_congr rfl fun i _ => ?_
        rw [Finset.mul_sum]
        refine Finset.sum_congr rfl fun k _ => by ring
      have hsb2 : sb ^ 2 = ∑ i, ∑ k, M.V j i * M.V j k * (b i * b k) := by
        dsimp [sb, Model.applyV]
        rw [sq, Finset.sum_mul]
        refine Finset.sum_congr rfl fun i _ => ?_
        rw [Finset.mul_sum]
        refine Finset.sum_congr rfl fun k _ => by ring
      rw [hsu2, hsv2, hsb2, Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib]
      refine Finset.sum_le_sum fun i _ => ?_
      rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib]
      refine Finset.sum_le_sum fun k _ => ?_
      have hVnn : 0 ≤ M.V j i * M.V j k := mul_nonneg (M.V_nonneg j i) (M.V_nonneg j k)
      have := mul_le_mul_of_nonneg_left (hpair i k) hVnn
      linarith
    set r := Real.sqrt (lam * su ^ 2 + (1 - lam) * sv ^ 2)
    have hr_nn : 0 ≤ r := Real.sqrt_nonneg _
    have hr_le_sb : r ≤ sb := by
      rw [← Real.sqrt_sq hsb_nn]
      exact Real.sqrt_le_sqrt hsb_sq
    have har : M.a j + r ≤ Real.pi / 2 := by
      linarith [(M.angle_in_range hb_in j).2]
    rcases eq_or_lt_of_le hr_nn with hr0 | hr_pos
    · have hsum0 : lam * su ^ 2 + (1 - lam) * sv ^ 2 = 0 := by
        have := Real.sq_sqrt (show 0 ≤ lam * su ^ 2 + (1 - lam) * sv ^ 2 by nlinarith [sq_nonneg su, sq_nonneg sv])
        dsimp [r] at hr0
        nlinarith
      have hsu20 : su ^ 2 = 0 := by nlinarith [sq_nonneg su, sq_nonneg sv]
      have hsv20 : sv ^ 2 = 0 := by nlinarith [sq_nonneg su, sq_nonneg sv]
      have hsu0 : su = 0 := sq_eq_zero_iff.mp hsu20
      have hsv0 : sv = 0 := sq_eq_zero_iff.mp hsv20
      have hcos_mono : Real.cos (M.a j + sb) ≤ Real.cos (M.a j) :=
        Real.cos_le_cos_of_nonneg_of_le_pi (M.a_nonneg j)
          (by linarith [(M.angle_in_range hb_in j).2, Real.pi_pos]) (by linarith)
      rw [hsu0, hsv0, add_zero]
      linarith
    · have hr2 : r ^ 2 = lam * su ^ 2 + (1 - lam) * sv ^ 2 :=
        Real.sq_sqrt (by nlinarith [sq_nonneg su, sq_nonneg sv])
      have htu := one_sub_cos_le_tangent (M.a_nonneg j) hr_pos hsu_nn har
        (M.angle_in_range hu j).2
      have htv := one_sub_cos_le_tangent (M.a_nonneg j) hr_pos hsv_nn har
        (M.angle_in_range hv j).2
      have hcomb : lam * (1 - Real.cos (M.a j + su)) + (1 - lam) * (1 - Real.cos (M.a j + sv)) ≤
          1 - Real.cos (M.a j + r) := by
        have h1 := mul_le_mul_of_nonneg_left htu (le_of_lt hl0)
        have h2 := mul_le_mul_of_nonneg_left htv (show 0 ≤ 1 - lam by linarith)
        have hcancel : lam * (Real.sin (M.a j + r) / (2 * r) * (su ^ 2 - r ^ 2)) +
            (1 - lam) * (Real.sin (M.a j + r) / (2 * r) * (sv ^ 2 - r ^ 2)) = 0 := by
          have : lam * (su ^ 2 - r ^ 2) + (1 - lam) * (sv ^ 2 - r ^ 2) = 0 := by linarith
          calc lam * (Real.sin (M.a j + r) / (2 * r) * (su ^ 2 - r ^ 2)) +
                (1 - lam) * (Real.sin (M.a j + r) / (2 * r) * (sv ^ 2 - r ^ 2))
              = Real.sin (M.a j + r) / (2 * r) *
                (lam * (su ^ 2 - r ^ 2) + (1 - lam) * (sv ^ 2 - r ^ 2)) := by ring
            _ = 0 := by rw [this, mul_zero]
        linarith
      have hcos_mono : Real.cos (M.a j + sb) ≤ Real.cos (M.a j + r) :=
        Real.cos_le_cos_of_nonneg_of_le_pi (add_nonneg (M.a_nonneg j) hr_nn)
          (by linarith [(M.angle_in_range hb_in j).2, Real.pi_pos]) (by linarith)
      linarith
  have hex : ∃ i : ι, u i ≠ v i := by
    by_contra h
    push Not at h
    exact huv (funext h)
  have hsqrt_le : ∀ i : ι,
      lam * (M.w i * Real.sqrt (1 - u i ^ 2)) + (1 - lam) * (M.w i * Real.sqrt (1 - v i ^ 2)) ≤
      M.w i * Real.sqrt (1 - b i ^ 2) := by
    intro i
    have hb2 : b i ^ 2 = lam * u i ^ 2 + (1 - lam) * v i ^ 2 :=
      Real.sq_sqrt (by nlinarith [sq_nonneg (u i), sq_nonneg (v i)])
    rw [hb2]
    by_cases hEq : u i ^ 2 = v i ^ 2
    · have : lam * u i ^ 2 + (1 - lam) * v i ^ 2 = u i ^ 2 := by rw [← hEq]; ring
      rw [this, ← hEq]
      linarith
    · have hlt := sqrt_one_sub_strictConcave (by nlinarith [(hu i).1, (hu i).2])
        (by nlinarith [(hv i).1, (hv i).2]) hEq hl0 hl1
      have := mul_lt_mul_of_pos_left hlt (M.w_pos i)
      linarith
  have hsqrt_lt : ∑ i : ι, (lam * (M.w i * Real.sqrt (1 - u i ^ 2)) +
        (1 - lam) * (M.w i * Real.sqrt (1 - v i ^ 2))) <
      ∑ i : ι, M.w i * Real.sqrt (1 - b i ^ 2) := by
    rcases hex with ⟨i0, hi0⟩
    refine Finset.sum_lt_sum (fun i _ => hsqrt_le i) ⟨i0, Finset.mem_univ i0, ?_⟩
    have hb2 : b i0 ^ 2 = lam * u i0 ^ 2 + (1 - lam) * v i0 ^ 2 :=
      Real.sq_sqrt (by nlinarith [sq_nonneg (u i0), sq_nonneg (v i0)])
    rw [hb2]
    have hsq_ne : u i0 ^ 2 ≠ v i0 ^ 2 := by
      intro heq
      have : (u i0 - v i0) * (u i0 + v i0) = 0 := by linarith
      rcases mul_eq_zero.mp this with h1 | h2
      · exact hi0 (by linarith)
      · exact hi0 (by linarith [(hu i0).1, (hv i0).1])
    have hlt := sqrt_one_sub_strictConcave (by nlinarith [(hu i0).1, (hu i0).2])
      (by nlinarith [(hv i0).1, (hv i0).2]) hsq_ne hl0 hl1
    have := mul_lt_mul_of_pos_left hlt (M.w_pos i0)
    linarith
  have hsum_j := Finset.sum_le_sum (s := Finset.univ) fun j _ => hrow j
  rw [Finset.sum_add_distrib] at hsum_j hsqrt_lt
  simp only [← Finset.mul_sum] at hsum_j hsqrt_lt
  unfold Model.F
  linarith

lemma Model.continuous_applyV (j : κ) : Continuous (fun b : ι → ℝ => M.applyV b j) := by
  unfold Model.applyV
  exact continuous_finsetSum _ fun i _ => continuous_const.mul (continuous_apply i)

lemma Model.continuous_F : Continuous M.F := by
  unfold Model.F
  refine Continuous.add ?_ ?_
  · exact continuous_finsetSum _ fun j _ =>
      continuous_const.sub (Real.continuous_cos.comp (continuous_const.add (M.continuous_applyV j)))
  · exact continuous_finsetSum _ fun i _ =>
      continuous_const.mul (Real.continuous_sqrt.comp (continuous_const.sub ((continuous_apply i).pow 2)))

lemma Model.continuous_h (i : ι) : Continuous (fun t : ι → ℝ => M.h t i) := by
  unfold Model.h
  exact continuous_finsetSum _ fun j _ =>
    continuous_const.mul (Real.continuous_sin.comp (continuous_const.add (M.continuous_applyV j)))

lemma Model.continuous_T : Continuous M.T := by
  refine continuous_pi fun i => ?_
  unfold Model.T
  refine (M.continuous_h i).div ?_ fun t => ?_
  · exact Real.continuous_sqrt.comp (continuous_const.add ((M.continuous_h i).pow 2))
  · exact ne_of_gt (Real.sqrt_pos.mpr (by positivity [M.w_pos i]))

/-- Existence and uniqueness of the maximizer of `F` on the unit cube `[0, 1]^ι`. -/
theorem Model.exists_unique_maximizer : ∃! u : ι → ℝ, M.IsMaximizer u := by
  let C : Set (ι → ℝ) := Set.pi Set.univ (fun _ => Icc (0 : ℝ) 1)
  have hC_compact : IsCompact C := isCompact_univ_pi fun _ => isCompact_Icc
  have hC_nonempty : C.Nonempty := ⟨fun _ => 0, fun _ _ => ⟨le_refl 0, zero_le_one⟩⟩
  obtain ⟨u, huC, huMax⟩ := hC_compact.exists_isMaxOn hC_nonempty M.continuous_F.continuousOn
  have hu_max : M.IsMaximizer u := by
    refine ⟨fun i => huC i (Set.mem_univ i), fun b hb => ?_⟩
    exact huMax (fun i _ => hb i)
  refine ⟨u, hu_max, fun v hv => ?_⟩
  by_contra hne
  have hsc := M.F_strictConcave_sq hv.1 hu_max.1 hne (by norm_num : (0 : ℝ) < 1 / 2)
    (by norm_num : (1 / 2 : ℝ) < 1)
  have hle := hu_max.2 _ hsc.1
  have hle2 := hv.2 u hu_max.1
  have hle3 := hu_max.2 v hv.1
  linarith [hsc.2]

/-- The unique maximizer `u` of `F` on `[0, 1]^ι`. -/
noncomputable def Model.opt : ι → ℝ :=
  M.exists_unique_maximizer.choose

lemma Model.opt_isMaximizer : M.IsMaximizer M.opt :=
  M.exists_unique_maximizer.choose_spec.1

lemma Model.eq_opt_of_isMaximizer {u : ι → ℝ} (hu : M.IsMaximizer u) : u = M.opt :=
  M.exists_unique_maximizer.choose_spec.2 u hu

/-- Boundary exclusion: no coordinate of a maximizer equals `1`. -/
lemma Model.maximizer_lt_one {u : ι → ℝ} (hu : M.IsMaximizer u) (i : ι) : u i < 1 := by
  by_contra hge
  push Not at hge
  have hui : u i = 1 := le_antisymm (hu.1 i).2 hge
  let L : ℝ := ∑ j : κ, M.V j i
  have hL_nn : 0 ≤ L := Finset.sum_nonneg fun j _ => M.V_nonneg j i
  have hw := M.w_pos i
  let eps : ℝ := min (1 / 2) ((M.w i / (2 * (L + 1))) ^ 2)
  have heps_pos : 0 < eps := lt_min (by norm_num) (by positivity)
  have heps_le : eps ≤ 1 / 2 := min_le_left _ _
  have heps_sq : eps ≤ (M.w i / (2 * (L + 1))) ^ 2 := min_le_right _ _
  have hsqrt_eps : Real.sqrt eps ≤ M.w i / (2 * (L + 1)) := by
    rw [← Real.sqrt_sq (show 0 ≤ M.w i / (2 * (L + 1)) by positivity)]
    exact Real.sqrt_le_sqrt heps_sq
  classical
  let b : ι → ℝ := Function.update u i (1 - eps)
  have hb_in : InCube b := by
    intro k
    by_cases hk : k = i
    · subst hk; simp only [b, Function.update_self]; constructor <;> linarith
    · simp only [b, Function.update_of_ne hk]; exact hu.1 k
  have hcos_drop : ∑ j : κ, ((1 - Real.cos (M.a j + M.applyV u j)) -
      (1 - Real.cos (M.a j + M.applyV b j))) ≤ L * eps := by
    calc ∑ j : κ, ((1 - Real.cos (M.a j + M.applyV u j)) -
            (1 - Real.cos (M.a j + M.applyV b j)))
        ≤ ∑ j : κ, M.V j i * eps := by
          refine Finset.sum_le_sum fun j _ => ?_
          have hdiff_V : M.applyV u j - M.applyV b j = M.V j i * eps := by
            unfold Model.applyV
            rw [← Finset.sum_sub_distrib]
            have hsingle : ∀ k ∈ (Finset.univ : Finset ι), k ≠ i →
                M.V j k * u k - M.V j k * b k = 0 := fun k _ hk => by
              simp [b, Function.update_of_ne hk]
            rw [Finset.sum_eq_single i hsingle (fun h => absurd (Finset.mem_univ i) h)]
            simp only [b, Function.update_self, hui]
            ring
          have hlip : |Real.cos (M.a j + M.applyV b j) - Real.cos (M.a j + M.applyV u j)| ≤
              |(M.a j + M.applyV b j) - (M.a j + M.applyV u j)| :=
            Real.abs_cos_sub_cos_le _ _
          have habs : |(M.a j + M.applyV b j) - (M.a j + M.applyV u j)| = M.V j i * eps := by
            have : (M.a j + M.applyV b j) - (M.a j + M.applyV u j) = -(M.V j i * eps) := by
              linarith
            rw [this, abs_neg, abs_of_nonneg (mul_nonneg (M.V_nonneg j i) (le_of_lt heps_pos))]
          have hle := le_trans (le_abs_self _) (hlip.trans_eq habs)
          linarith
      _ = L * eps := by rw [← Finset.sum_mul]
  have hsqrt_gain : M.w i * Real.sqrt eps ≤
      ∑ k : ι, M.w k * Real.sqrt (1 - b k ^ 2) - ∑ k : ι, M.w k * Real.sqrt (1 - u k ^ 2) := by
    rw [← Finset.sum_sub_distrib]
    have hsingle : ∀ k ∈ (Finset.univ : Finset ι), k ≠ i →
        M.w k * Real.sqrt (1 - b k ^ 2) - M.w k * Real.sqrt (1 - u k ^ 2) = 0 := fun k _ hk => by
      simp [b, Function.update_of_ne hk]
    rw [Finset.sum_eq_single i hsingle (fun h => absurd (Finset.mem_univ i) h)]
    simp only [b, Function.update_self, hui, one_pow, sub_self, Real.sqrt_zero, mul_zero, sub_zero]
    apply mul_le_mul_of_nonneg_left _ (le_of_lt hw)
    apply Real.sqrt_le_sqrt
    nlinarith
  have hstrict : L * eps < M.w i * Real.sqrt eps := by
    have hrt_pos : 0 < Real.sqrt eps := Real.sqrt_pos.mpr heps_pos
    have h1 : L * eps = L * Real.sqrt eps * Real.sqrt eps := by
      rw [mul_assoc, Real.mul_self_sqrt (le_of_lt heps_pos)]
    have h2 : L * Real.sqrt eps < M.w i := by
      have : L * (M.w i / (2 * (L + 1))) < M.w i := by
        have hLp : 0 < 2 * (L + 1) := by linarith
        rw [mul_div_assoc', div_lt_iff₀ hLp]
        nlinarith
      nlinarith
    nlinarith
  have hFb_gt : M.F u < M.F b := by
    unfold Model.F
    rw [Finset.sum_sub_distrib] at hcos_drop
    linarith
  linarith [hu.2 b hb_in]

/-- One-variable slice `x ↦ F (update u i x)` derivative on `(-1, 1)`. -/
lemma Model.hasDerivAt_F_update [DecidableEq ι] {u : ι → ℝ} {i : ι} {x : ℝ}
    (hx1 : x < 1) (hx0 : -1 < x) :
    HasDerivAt (fun y => M.F (Function.update u i y))
      (M.h (Function.update u i x) i - M.w i * x / Real.sqrt (1 - x ^ 2)) x := by
  unfold Model.F
  have h1 : HasDerivAt
      (fun y => ∑ j : κ, (1 - Real.cos (M.a j + M.applyV (Function.update u i y) j)))
      (M.h (Function.update u i x) i) x := by
    unfold Model.h
    apply HasDerivAt.fun_sum
    intro j _
    have hV : HasDerivAt (fun y => M.applyV (Function.update u i y) j) (M.V j i) x := by
      unfold Model.applyV
      have hterm : ∀ k ∈ (Finset.univ : Finset ι),
          HasDerivAt (fun y => M.V j k * Function.update u i y k)
            (if k = i then M.V j i else 0) x := by
        intro k _
        by_cases hk : k = i
        · subst hk
          simp only [Function.update_self, ↓reduceIte]
          simpa using (hasDerivAt_id x).const_mul (M.V j k)
        · simp only [Function.update_of_ne hk, if_neg hk]
          exact hasDerivAt_const x _
      have hsum := HasDerivAt.fun_sum hterm
      simpa using hsum
    have haV : HasDerivAt (fun y => M.a j + M.applyV (Function.update u i y) j) (0 + M.V j i) x :=
      (hasDerivAt_const x (M.a j)).fun_add hV
    have hcos : HasDerivAt (fun y => Real.cos (M.a j + M.applyV (Function.update u i y) j))
        (-Real.sin (M.a j + M.applyV (Function.update u i x) j) * (0 + M.V j i)) x :=
      haV.cos
    exact ((hasDerivAt_const x (1 : ℝ)).fun_sub hcos).congr_deriv (by ring)
  have h2 : HasDerivAt
      (fun y => ∑ k : ι, M.w k * Real.sqrt (1 - (Function.update u i y k) ^ 2))
      (-(M.w i * x / Real.sqrt (1 - x ^ 2))) x := by
    have hterm : ∀ k ∈ (Finset.univ : Finset ι),
        HasDerivAt (fun y => M.w k * Real.sqrt (1 - (Function.update u i y k) ^ 2))
          (if k = i then -(M.w i * x / Real.sqrt (1 - x ^ 2)) else 0) x := by
      intro k _
      by_cases hk : k = i
      · subst hk
        simp only [Function.update_self, ↓reduceIte]
        have hpos : 0 < 1 - x ^ 2 := by nlinarith
        have hinner : HasDerivAt (fun y : ℝ => 1 - y ^ 2) (-2 * x) x :=
          ((hasDerivAt_const x (1 : ℝ)).fun_sub (hasDerivAt_pow 2 x)).congr_deriv (by norm_num)
        have hsqrt : HasDerivAt (fun y : ℝ => Real.sqrt (1 - y ^ 2))
            ((-2 * x) / (2 * Real.sqrt (1 - x ^ 2))) x :=
          hinner.sqrt (ne_of_gt hpos)
        have hmul := hsqrt.const_mul (M.w k)
        refine hmul.congr_deriv ?_
        have hne : Real.sqrt (1 - x ^ 2) ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr hpos)
        field_simp [hne]
      · simp only [Function.update_of_ne hk, if_neg hk]
        exact hasDerivAt_const x _
    have hsum := HasDerivAt.fun_sum hterm
    simpa using hsum
  exact (h1.fun_add h2).congr_deriv (by ring)

/-- Every maximizer of `F` on `[0, 1]^ι` is a fixed point of `T`. -/
theorem Model.maximizer_fixed {u : ι → ℝ} (hu : M.IsMaximizer u) : M.T u = u := by
  classical
  ext i
  have hui_lt : u i < 1 := M.maximizer_lt_one hu i
  have hui_nn : 0 ≤ u i := (hu.1 i).1
  have hderiv := M.hasDerivAt_F_update (u := u) (i := i) hui_lt (by linarith)
  rw [Function.update_eq_self] at hderiv
  rcases eq_or_lt_of_le hui_nn with hui0 | hui_pos
  · have hd_le : M.h u i - M.w i * u i / Real.sqrt (1 - u i ^ 2) ≤ 0 := by
      by_contra hpos
      push Not at hpos
      have hdt := hderiv.tendsto_slope_zero_right
      have hgt : ∀ᶠ t in nhdsWithin (0 : ℝ) (Ioi 0),
          0 < t⁻¹ * (M.F (Function.update u i (u i + t)) - M.F u) := by
        have hmem := hdt (Ioi_mem_nhds hpos)
        filter_upwards [hmem] with t ht
        simpa [smul_eq_mul, Function.update_eq_self] using ht
      have hle_ev : ∀ᶠ t in nhdsWithin (0 : ℝ) (Ioi 0),
          M.F (Function.update u i (u i + t)) ≤ M.F u := by
        have hIoo : Ioo (0 : ℝ) (1 - u i) ∈ nhdsWithin (0 : ℝ) (Ioi 0) :=
          Ioo_mem_nhdsGT (by linarith)
        filter_upwards [hIoo] with t ht
        have hcube : InCube (Function.update u i (u i + t)) := by
          intro k
          by_cases hk : k = i
          · subst hk; simp only [Function.update_self]; constructor <;> linarith [ht.1, ht.2]
          · simp only [Function.update_of_ne hk]; exact hu.1 k
        exact hu.2 _ hcube
      have hbot := (hgt.and (hle_ev.and self_mem_nhdsWithin)).exists
      rcases hbot with ⟨t, h1, h2, ht0⟩
      have h3 : t⁻¹ * (M.F (Function.update u i (u i + t)) - M.F u) ≤ 0 :=
        mul_nonpos_of_nonneg_of_nonpos (inv_nonneg.mpr (le_of_lt ht0)) (by linarith)
      linarith
    rw [← hui0, mul_zero, zero_div, sub_zero] at hd_le
    have hh0 : M.h u i = 0 := le_antisymm hd_le (M.h_nonneg hu.1 i)
    unfold Model.T
    rw [hh0, zero_div, ← hui0]
  · have hloc : IsLocalMax (fun y => M.F (Function.update u i y)) (u i) := by
      have hIoo : Ioo (0 : ℝ) 1 ∈ nhds (u i) := Ioo_mem_nhds hui_pos hui_lt
      filter_upwards [hIoo] with y hy
      have hcube : InCube (Function.update u i y) := by
        intro k
        by_cases hk : k = i
        · subst hk; simp only [Function.update_self]; exact ⟨le_of_lt hy.1, le_of_lt hy.2⟩
        · simp only [Function.update_of_ne hk]; exact hu.1 k
      simpa using hu.2 _ hcube
    have hd0 := hloc.hasDerivAt_eq_zero hderiv
    have h1u : 0 < 1 - u i ^ 2 := by nlinarith
    have hsqrt_pos : 0 < Real.sqrt (1 - u i ^ 2) := Real.sqrt_pos.mpr h1u
    have heq : M.h u i * Real.sqrt (1 - u i ^ 2) = M.w i * u i := by
      have : M.h u i = M.w i * u i / Real.sqrt (1 - u i ^ 2) := by linarith
      rw [this, div_mul_cancel₀ _ (ne_of_gt hsqrt_pos)]
    have hsq : M.h u i ^ 2 * (1 - u i ^ 2) = M.w i ^ 2 * u i ^ 2 := by
      have h := congrArg (fun z => z ^ 2) heq
      rw [mul_pow, mul_pow, Real.sq_sqrt (le_of_lt h1u)] at h
      exact h
    have hu_sq : u i ^ 2 = M.h u i ^ 2 / (M.w i ^ 2 + M.h u i ^ 2) := by
      have hden : 0 < M.w i ^ 2 + M.h u i ^ 2 := by positivity [M.w_pos i]
      rw [eq_div_iff (ne_of_gt hden)]
      linarith
    unfold Model.T
    have hden_pos : 0 < Real.sqrt (M.w i ^ 2 + M.h u i ^ 2) :=
      Real.sqrt_pos.mpr (by positivity [M.w_pos i])
    have hh_nn := M.h_nonneg hu.1 i
    rw [← Real.sqrt_sq (div_nonneg hh_nn (le_of_lt hden_pos)),
        ← Real.sqrt_sq (le_of_lt hui_pos)]
    congr 1
    rw [div_pow, Real.sq_sqrt (by positivity [M.w_pos i]), hu_sq]

lemma Model.iter_inCube (n : ℕ) : InCube (M.iter n) := by
  induction n with
  | zero =>
    intro i; simp [Model.iter]
  | succ n ih =>
    simpa [Model.iter, Function.iterate_succ_apply'] using M.T_inCube ih

lemma Model.iter_succ (n : ℕ) : M.iter (n + 1) = M.T (M.iter n) := by
  simp [Model.iter, Function.iterate_succ_apply']

lemma Model.iter_antitone : ∀ m n : ℕ, m ≤ n → ∀ i : ι, M.iter n i ≤ M.iter m i := by
  have hstep : ∀ k : ℕ, ∀ i : ι, M.iter (k + 1) i ≤ M.iter k i := by
    intro k
    induction k with
    | zero =>
      intro i
      simpa [Model.iter] using (M.iter_inCube 1 i).2
    | succ k ih =>
      intro i
      rw [M.iter_succ (k + 1)]
      conv_rhs => rw [M.iter_succ k]
      exact M.T_mono (M.iter_inCube (k + 1)) (M.iter_inCube k) ih i
  intro m n hmn
  induction hmn with
  | refl => intro i; exact le_refl _
  | @step k _ ih => intro i; exact le_trans (hstep k i) (ih i)

lemma Model.fixed_le_iter {v : ι → ℝ} (hv : InCube v) (hfix : M.T v = v) (n : ℕ) :
    ∀ i : ι, v i ≤ M.iter n i := by
  induction n with
  | zero => intro i; simpa [Model.iter] using (hv i).2
  | succ n ih =>
    intro i
    rw [M.iter_succ n, ← congrFun hfix i]
    exact M.T_mono hv (M.iter_inCube n) ih i

lemma Model.opt_le_iter (n : ℕ) (i : ι) : M.opt i ≤ M.iter n i :=
  M.fixed_le_iter M.opt_isMaximizer.1 (M.maximizer_fixed M.opt_isMaximizer) n i

/-- Iterating `T` from the all-ones vector decreases monotonically to the unique maximizer `u`. -/
theorem Model.tendsto_iter_opt : Tendsto M.iter atTop (nhds M.opt) := by
  let ustar : ι → ℝ := fun i => ⨅ n : ℕ, M.iter n i
  have htend_coord : ∀ i : ι, Tendsto (fun n => M.iter n i) atTop (nhds (ustar i)) := by
    intro i
    have hanti : Antitone (fun n => M.iter n i) := fun m n hmn => M.iter_antitone m n hmn i
    have hbdd : BddBelow (Set.range (fun n => M.iter n i)) :=
      ⟨0, by rintro _ ⟨n, rfl⟩; exact (M.iter_inCube n i).1⟩
    exact tendsto_atTop_ciInf hanti hbdd
  have htend : Tendsto M.iter atTop (nhds ustar) := tendsto_pi_nhds.mpr htend_coord
  have hustar_in : InCube ustar := by
    intro i
    constructor
    · exact ge_of_tendsto (htend_coord i) (Eventually.of_forall fun n => (M.iter_inCube n i).1)
    · exact le_of_tendsto (htend_coord i) (Eventually.of_forall fun n => (M.iter_inCube n i).2)
  have hustar_fix : M.T ustar = ustar := by
    have h1 : Tendsto (fun n => M.T (M.iter n)) atTop (nhds (M.T ustar)) :=
      (M.continuous_T.tendsto ustar).comp htend
    have h2 : Tendsto (fun n => M.T (M.iter n)) atTop (nhds ustar) := by
      have heq : (fun n => M.T (M.iter n)) = (fun n => M.iter (n + 1)) :=
        funext fun n => (M.iter_succ n).symm
      rw [heq]
      exact htend.comp (tendsto_add_atTop_nat 1)
    exact tendsto_nhds_unique h1 h2
  have hopt_le : ∀ i : ι, M.opt i ≤ ustar i := fun i =>
    ge_of_tendsto (htend_coord i) (Eventually.of_forall fun n => M.opt_le_iter n i)
  have hsupp : ∀ i : ι, ustar i = 0 → M.opt i = 0 := fun i hi =>
    le_antisymm (by linarith [hopt_le i]) (M.opt_isMaximizer.1 i).1
  have hFle : M.F M.opt ≤ M.F ustar :=
    M.F_le_of_support_fixed hustar_in M.opt_isMaximizer.1 hustar_fix hsupp
  have hustar_max : M.IsMaximizer ustar :=
    ⟨hustar_in, fun b hb => le_trans (M.opt_isMaximizer.2 b hb) hFle⟩
  have heq : ustar = M.opt := M.eq_opt_of_isMaximizer hustar_max
  rwa [heq] at htend

/-! ### Section 5: Sharp threshold with all offsets zero -/

/-- When all offsets vanish (`a = 0`), `0` maximizes `F` on `[0, 1]^ι` iff
`∑ j, (V z)_j^2 ≤ ∑ i, w_i z_i^2` for every real vector `z`. -/
theorem Model.zero_isMaximizer_iff (ha0 : ∀ j : κ, M.a j = 0) :
    M.IsMaximizer (fun _ => 0) ↔
      ∀ z : ι → ℝ, ∑ j : κ, (M.applyV z j) ^ 2 ≤ ∑ i : ι, M.w i * z i ^ 2 := by
  have hF0 : M.F (fun _ => 0) = ∑ i : ι, M.w i := by
    unfold Model.F Model.applyV
    simp [ha0]
  constructor
  · intro hmax z
    let y : ι → ℝ := fun i => |z i|
    have hy_nn : ∀ i, 0 ≤ y i := fun i => abs_nonneg (z i)
    have hVy_ge : ∀ j, (M.applyV z j) ^ 2 ≤ (M.applyV y j) ^ 2 := by
      intro j
      have habs : |M.applyV z j| ≤ M.applyV y j := by
        unfold Model.applyV
        calc |∑ i, M.V j i * z i| ≤ ∑ i, |M.V j i * z i| := Finset.abs_sum_le_sum_abs _ _
          _ = ∑ i, M.V j i * |z i| := by
            refine Finset.sum_congr rfl fun i _ => ?_
            rw [abs_mul, abs_of_nonneg (M.V_nonneg j i)]
      have hyj : 0 ≤ M.applyV y j := M.applyV_nonneg hy_nn j
      nlinarith [sq_abs (M.applyV z j), abs_nonneg (M.applyV z j)]
    have hy_sq : ∀ i, y i ^ 2 = z i ^ 2 := fun i => sq_abs (z i)
    suffices hquad : ∑ j : κ, (M.applyV y j) ^ 2 ≤ ∑ i : ι, M.w i * y i ^ 2 by
      calc ∑ j : κ, (M.applyV z j) ^ 2 ≤ ∑ j : κ, (M.applyV y j) ^ 2 :=
            Finset.sum_le_sum fun j _ => hVy_ge j
        _ ≤ ∑ i : ι, M.w i * y i ^ 2 := hquad
        _ = ∑ i : ι, M.w i * z i ^ 2 := Finset.sum_congr rfl fun i _ => by rw [hy_sq i]
    by_contra hgt
    push Not at hgt
    set Δ := ∑ j : κ, (M.applyV y j) ^ 2 - ∑ i : ι, M.w i * y i ^ 2
    have hΔ_pos : 0 < Δ := sub_pos.mpr hgt
    set K : ℝ := 1 + ∑ i : ι, y i
    have hK_pos : 0 < K := by
      have : 0 ≤ ∑ i : ι, y i := Finset.sum_nonneg fun i _ => hy_nn i
      linarith
    have hy_le_K : ∀ i, y i ≤ K := fun i => by
      have hle : y i ≤ ∑ k : ι, y k :=
        Finset.single_le_sum (fun k _ => hy_nn k) (Finset.mem_univ i)
      linarith
    set C : ℝ := (∑ j : κ, (M.applyV y j) ^ 4) / 24 + ∑ i : ι, M.w i * y i ^ 4
    have hC_nn : 0 ≤ C := by
      have h1 : 0 ≤ ∑ j : κ, (M.applyV y j) ^ 4 := Finset.sum_nonneg fun j _ => by positivity
      have h2 : 0 ≤ ∑ i : ι, M.w i * y i ^ 4 :=
        Finset.sum_nonneg fun i _ => mul_nonneg (le_of_lt (M.w_pos i)) (by positivity)
      dsimp [C]
      linarith
    let eps : ℝ := min (1 / (2 * K)) (Real.sqrt (Δ / (4 * (C + 1))))
    have heps_pos : 0 < eps := lt_min (by positivity) (Real.sqrt_pos.mpr (by positivity))
    have heps_leK : eps ≤ 1 / (2 * K) := min_le_left _ _
    have heps_sq : eps ^ 2 ≤ Δ / (4 * (C + 1)) := by
      calc eps ^ 2 ≤ (Real.sqrt (Δ / (4 * (C + 1)))) ^ 2 :=
            pow_le_pow_left₀ (le_of_lt heps_pos) (min_le_right _ _) 2
        _ = Δ / (4 * (C + 1)) := Real.sq_sqrt (by positivity)
    let b : ι → ℝ := fun i => eps * y i
    have hb_half : ∀ i, b i ≤ 1 / 2 := fun i => by
      calc eps * y i ≤ (1 / (2 * K)) * K :=
            mul_le_mul heps_leK (hy_le_K i) (hy_nn i) (by positivity)
        _ = 1 / 2 := by field_simp [ne_of_gt hK_pos]
    have hb_in : InCube b := fun i => ⟨mul_nonneg (le_of_lt heps_pos) (hy_nn i), by linarith [hb_half i]⟩
    have hVb : ∀ j, M.applyV b j = eps * M.applyV y j := fun j => by
      unfold Model.applyV
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun i _ => by ring
    have hcos_lb : ∑ j : κ, (eps ^ 2 * (M.applyV y j) ^ 2 / 2 - eps ^ 4 * (M.applyV y j) ^ 4 / 24) ≤
        ∑ j : κ, (1 - Real.cos (M.a j + M.applyV b j)) := by
      refine Finset.sum_le_sum fun j _ => ?_
      rw [ha0 j, zero_add, hVb j]
      have hq := one_sub_cos_ge_quad_sub_quartic (eps * M.applyV y j)
      have h2 : (eps * M.applyV y j) ^ 2 = eps ^ 2 * (M.applyV y j) ^ 2 := by ring
      have h4 : (eps * M.applyV y j) ^ 4 = eps ^ 4 * (M.applyV y j) ^ 4 := by ring
      linarith
    have hsqrt_lb : ∑ i : ι, M.w i * (1 - eps ^ 2 * y i ^ 2 / 2 - eps ^ 4 * y i ^ 4) ≤
        ∑ i : ι, M.w i * Real.sqrt (1 - b i ^ 2) := by
      refine Finset.sum_le_sum fun i _ => ?_
      apply mul_le_mul_of_nonneg_left _ (le_of_lt (M.w_pos i))
      have hsq := sqrt_one_sub_sq_ge (hb_in i).1 (hb_half i)
      have h2 : b i ^ 2 = eps ^ 2 * y i ^ 2 := by dsimp [b]; ring
      have h4 : b i ^ 4 = eps ^ 4 * y i ^ 4 := by dsimp [b]; ring
      linarith
    have hF_diff : eps ^ 2 * (Δ / 2 - eps ^ 2 * C) ≤ M.F b - M.F (fun _ => 0) := by
      rw [hF0]
      unfold Model.F
      have h1 : ∑ j : κ, (eps ^ 2 * (M.applyV y j) ^ 2 / 2 - eps ^ 4 * (M.applyV y j) ^ 4 / 24) =
          eps ^ 2 / 2 * (∑ j : κ, (M.applyV y j) ^ 2) -
          eps ^ 4 * ((∑ j : κ, (M.applyV y j) ^ 4) / 24) := by
        rw [Finset.sum_sub_distrib]
        congr 1
        · rw [Finset.mul_sum]
          refine Finset.sum_congr rfl fun j _ => by ring
        · rw [Finset.sum_div, Finset.mul_sum]
          refine Finset.sum_congr rfl fun j _ => by ring
      have h2 : ∑ i : ι, M.w i * (1 - eps ^ 2 * y i ^ 2 / 2 - eps ^ 4 * y i ^ 4) =
          (∑ i : ι, M.w i) - eps ^ 2 / 2 * (∑ i : ι, M.w i * y i ^ 2) -
          eps ^ 4 * (∑ i : ι, M.w i * y i ^ 4) := by
        have : ∀ i : ι, M.w i * (1 - eps ^ 2 * y i ^ 2 / 2 - eps ^ 4 * y i ^ 4) =
            M.w i - (eps ^ 2 / 2) * (M.w i * y i ^ 2) - eps ^ 4 * (M.w i * y i ^ 4) := fun i => by ring
        simp_rw [this, Finset.sum_sub_distrib, ← Finset.mul_sum]
      have hΔC : eps ^ 2 * (Δ / 2 - eps ^ 2 * C) =
          (eps ^ 2 / 2 * (∑ j : κ, (M.applyV y j) ^ 2) -
            eps ^ 4 * ((∑ j : κ, (M.applyV y j) ^ 4) / 24)) +
          (- eps ^ 2 / 2 * (∑ i : ι, M.w i * y i ^ 2) -
            eps ^ 4 * (∑ i : ι, M.w i * y i ^ 4)) := by
        dsimp [Δ, C]; ring
      linarith
    have hpos_inner : 0 < Δ / 2 - eps ^ 2 * C := by
      have h1 : eps ^ 2 * C ≤ Δ / (4 * (C + 1)) * C :=
        mul_le_mul_of_nonneg_right heps_sq hC_nn
      have h2 : Δ / (4 * (C + 1)) * C < Δ / 2 := by
        have hden : 0 < 4 * (C + 1) := by linarith
        rw [div_mul_eq_mul_div, div_lt_div_iff₀ hden (by norm_num : (0 : ℝ) < 2)]
        nlinarith
      linarith
    have hFb_gt : M.F (fun _ => 0) < M.F b := by
      have : 0 < eps ^ 2 * (Δ / 2 - eps ^ 2 * C) := mul_pos (sq_pos_of_pos heps_pos) hpos_inner
      linarith
    linarith [hmax.2 b hb_in]
  · intro hquad
    refine ⟨fun _ => ⟨le_refl 0, zero_le_one⟩, fun b hb => ?_⟩
    rw [hF0]
    unfold Model.F
    have hcos_ub : ∑ j : κ, (1 - Real.cos (M.a j + M.applyV b j)) ≤
        (∑ j : κ, (M.applyV b j) ^ 2) / 2 := by
      rw [Finset.sum_div]
      refine Finset.sum_le_sum fun j _ => ?_
      rw [ha0 j, zero_add]
      exact one_sub_cos_le_half_sq (M.applyV b j)
    have hsqrt_ub : ∑ i : ι, M.w i * Real.sqrt (1 - b i ^ 2) ≤
        (∑ i : ι, M.w i) - (∑ i : ι, M.w i * b i ^ 2) / 2 := by
      calc ∑ i : ι, M.w i * Real.sqrt (1 - b i ^ 2)
          ≤ ∑ i : ι, M.w i * (1 - b i ^ 2 / 2) :=
            Finset.sum_le_sum fun i _ =>
              mul_le_mul_of_nonneg_left (sqrt_one_sub_sq_le (hb i).1 (hb i).2) (le_of_lt (M.w_pos i))
        _ = (∑ i : ι, M.w i) - (∑ i : ι, M.w i * b i ^ 2) / 2 := by
            have : ∀ i : ι, M.w i * (1 - b i ^ 2 / 2) = M.w i - (M.w i * b i ^ 2) / 2 := fun i => by ring
            simp_rw [this, Finset.sum_sub_distrib, Finset.sum_div]
    linarith [hquad b]

/-! ### Section 6: Sharp convergence rate even with mixed support -/

/-- Optimal scaling weights `D_i = √(w_i^2 + h_i(u)^2)`. -/
noncomputable def Model.D (i : ι) : ℝ :=
  Real.sqrt (M.w i ^ 2 + M.h M.opt i ^ 2)

/-- Weighted normalized squared error relative to `D`. -/
noncomputable def Model.E_of (t : ι → ℝ) : ℝ :=
  (∑ i, M.D i * (t i - M.opt i) ^ 2) / (∑ i, M.D i)

/-- Error `E_n` after `n` updates from all ones. -/
noncomputable def Model.E (n : ℕ) : ℝ :=
  M.E_of (M.iter n)

/-- Quadratic form `⟨z, B z⟩ = ∑ j, cos(a_j + (Vu)_j) (Vz)_j^2`. -/
noncomputable def Model.B_quad (z : ι → ℝ) : ℝ :=
  ∑ j, Real.cos (M.a j + M.applyV M.opt j) * (M.applyV z j) ^ 2

/-- Action `(B x)_i = ∑ j, V_{ji} cos(a_j + (Vu)_j) (Vx)_j`. -/
noncomputable def Model.B_mul (x : ι → ℝ) (i : ι) : ℝ :=
  ∑ j, M.V j i * Real.cos (M.a j + M.applyV M.opt j) * M.applyV x j

lemma Model.D_pos (i : ι) : 0 < M.D i :=
  Real.sqrt_pos.mpr (by positivity [M.w_pos i])

lemma Model.w_le_D (i : ι) : M.w i ≤ M.D i := by
  unfold Model.D
  calc M.w i = Real.sqrt (M.w i ^ 2) := (Real.sqrt_sq (le_of_lt (M.w_pos i))).symm
    _ ≤ Real.sqrt (M.w i ^ 2 + M.h M.opt i ^ 2) :=
        Real.sqrt_le_sqrt (by nlinarith [sq_nonneg (M.h M.opt i)])

lemma Model.sum_D_pos : 0 < ∑ i : ι, M.D i := by
  obtain ⟨i0⟩ := M.nonempty_ι
  exact Finset.sum_pos (fun i _ => M.D_pos i) ⟨i0, Finset.mem_univ i0⟩

lemma Model.sum_w_pos : 0 < ∑ i : ι, M.w i := by
  obtain ⟨i0⟩ := M.nonempty_ι
  exact Finset.sum_pos (fun i _ => M.w_pos i) ⟨i0, Finset.mem_univ i0⟩

lemma Model.D_mul_opt_eq_h (i : ι) : M.D i * M.opt i = M.h M.opt i := by
  have hfix := congrFun (M.maximizer_fixed M.opt_isMaximizer) i
  unfold Model.T at hfix
  rw [← hfix]
  exact mul_div_cancel₀ _ (ne_of_gt (M.D_pos i))

lemma Model.h_opt_eq_zero_of_opt_eq_zero {i : ι} (hi : M.opt i = 0) : M.h M.opt i = 0 := by
  rw [← M.D_mul_opt_eq_h i, hi, mul_zero]

/-- Any row touching a zero coordinate of `u` has zero offset and cannot couple to any positive coordinate. -/
lemma Model.zero_row_decouples {i : ι} {j : κ} (hi : M.opt i = 0) (hV : 0 < M.V j i) :
    M.a j = 0 ∧ M.applyV M.opt j = 0 ∧ ∀ k : ι, 0 < M.opt k → M.V j k = 0 := by
  have hh0 : M.h M.opt i = 0 := M.h_opt_eq_zero_of_opt_eq_zero hi
  have hterm0 : M.V j i * Real.sin (M.a j + M.applyV M.opt j) = 0 :=
    (Finset.sum_eq_zero_iff_of_nonneg fun j' _ =>
      mul_nonneg (M.V_nonneg j' i) (M.sin_nonneg M.opt_isMaximizer.1 j')).mp hh0 j (Finset.mem_univ j)
  have hsin0 : Real.sin (M.a j + M.applyV M.opt j) = 0 :=
    (mul_eq_zero.mp hterm0).resolve_left (ne_of_gt hV)
  have hr := M.angle_in_range M.opt_isMaximizer.1 j
  have hang0 : M.a j + M.applyV M.opt j = 0 := by
    by_contra hne
    have hpos : 0 < M.a j + M.applyV M.opt j := lt_of_le_of_ne hr.1 (Ne.symm hne)
    have hlt : M.a j + M.applyV M.opt j < Real.pi := by linarith [hr.2, Real.pi_pos]
    exact ne_of_gt (Real.sin_pos_of_pos_of_lt_pi hpos hlt) hsin0
  have ha0 : M.a j = 0 := by
    have := M.applyV_nonneg (fun k => (M.opt_isMaximizer.1 k).1) j
    linarith [M.a_nonneg j]
  have hVopt0 : M.applyV M.opt j = 0 := by linarith
  refine ⟨ha0, hVopt0, fun k hk => ?_⟩
  have htermk : M.V j k * M.opt k = 0 :=
    (Finset.sum_eq_zero_iff_of_nonneg fun k' _ =>
      mul_nonneg (M.V_nonneg j k') (M.opt_isMaximizer.1 k').1).mp hVopt0 k (Finset.mem_univ k)
  exact (mul_eq_zero.mp htermk).resolve_right (ne_of_gt hk)

/-- Quadratic-form operator bound `B ≤ diag(D)` even with mixed support. -/
theorem Model.B_quad_le_D (z : ι → ℝ) : M.B_quad z ≤ ∑ i : ι, M.D i * z i ^ 2 := by
  classical
  let S : Finset ι := Finset.univ.filter (fun i => 0 < M.opt i)
  let Z : Finset ι := Sᶜ
  let J0 : Finset κ := Finset.univ.filter (fun j => ∃ i ∈ Z, 0 < M.V j i)
  let Jpos : Finset κ := J0ᶜ
  have hZ_opt : ∀ i ∈ Z, M.opt i = 0 := by
    intro i hi
    have hni : i ∉ S := Finset.mem_compl.mp hi
    simp only [S, Finset.mem_filter, Finset.mem_univ, true_and, not_lt] at hni
    exact le_antisymm hni (M.opt_isMaximizer.1 i).1
  have hS_pos : ∀ i ∈ S, 0 < M.opt i := fun i hi => (Finset.mem_filter.mp hi).2
  have hJpos_V : ∀ j ∈ Jpos, ∀ i ∈ Z, M.V j i = 0 := by
    intro j hj i hi
    have hnj : j ∉ J0 := Finset.mem_compl.mp hj
    simp only [J0, Finset.mem_filter, Finset.mem_univ, true_and, not_exists] at hnj
    have := hnj i
    push Not at this
    exact le_antisymm (this hi) (M.V_nonneg j i)
  have hJ0_dec : ∀ j ∈ J0, M.a j = 0 ∧ M.applyV M.opt j = 0 ∧ ∀ k ∈ S, M.V j k = 0 := by
    intro j hj
    rcases (Finset.mem_filter.mp hj).2 with ⟨i, hiZ, hVpos⟩
    have hdec := M.zero_row_decouples (hZ_opt i hiZ) hVpos
    exact ⟨hdec.1, hdec.2.1, fun k hk => hdec.2.2 k (hS_pos k hk)⟩
  -- Block 1: positive support rows `Jpos` and coordinates `S`
  have hblock_pos : ∑ j ∈ Jpos, Real.cos (M.a j + M.applyV M.opt j) * (M.applyV z j) ^ 2 ≤
      ∑ i ∈ S, M.D i * z i ^ 2 := by
    have hrow : ∀ j ∈ Jpos,
        Real.cos (M.a j + M.applyV M.opt j) * (M.applyV z j) ^ 2 ≤
          Real.sin (M.a j + M.applyV M.opt j) * ∑ i ∈ S, M.V j i * (z i ^ 2 / M.opt i) := by
      intro j hj
      have hVz_S : M.applyV z j = ∑ i ∈ S, M.V j i * z i := by
        unfold Model.applyV
        symm
        refine Finset.sum_subset (Finset.subset_univ S) fun i _ hi => ?_
        rw [hJpos_V j hj i (Finset.mem_compl.mpr hi), zero_mul]
      have hVu_S : M.applyV M.opt j = ∑ i ∈ S, M.V j i * M.opt i := by
        unfold Model.applyV
        symm
        refine Finset.sum_subset (Finset.subset_univ S) fun i _ hi => ?_
        rw [hJpos_V j hj i (Finset.mem_compl.mpr hi), zero_mul]
      have hcs := weighted_cauchy_schwarz S (M.V j) z M.opt (fun i _ => M.V_nonneg j i) hS_pos
      rw [← hVz_S, ← hVu_S] at hcs
      have hcos_nn : 0 ≤ Real.cos (M.a j + M.applyV M.opt j) := M.cos_nonneg M.opt_isMaximizer.1 j
      have hmul := mul_le_mul_of_nonneg_left hcs hcos_nn
      have hmcs : M.applyV M.opt j * Real.cos (M.a j + M.applyV M.opt j) ≤
          Real.sin (M.a j + M.applyV M.opt j) :=
        mul_cos_le_sin (M.a_nonneg j) (M.applyV_nonneg (fun i => (M.opt_isMaximizer.1 i).1) j)
          (M.angle_in_range M.opt_isMaximizer.1 j).2
      have hq_nn : 0 ≤ ∑ i ∈ S, M.V j i * (z i ^ 2 / M.opt i) :=
        Finset.sum_nonneg fun i hi => by
          have := M.V_nonneg j i; have := hS_pos i hi; positivity
      have h2 := mul_le_mul_of_nonneg_right hmcs hq_nn
      linarith
    calc ∑ j ∈ Jpos, Real.cos (M.a j + M.applyV M.opt j) * (M.applyV z j) ^ 2
        ≤ ∑ j ∈ Jpos, Real.sin (M.a j + M.applyV M.opt j) *
            ∑ i ∈ S, M.V j i * (z i ^ 2 / M.opt i) := Finset.sum_le_sum hrow
      _ = ∑ i ∈ S, (∑ j ∈ Jpos, M.V j i * Real.sin (M.a j + M.applyV M.opt j)) *
            (z i ^ 2 / M.opt i) := by
          calc ∑ j ∈ Jpos, Real.sin (M.a j + M.applyV M.opt j) *
                  ∑ i ∈ S, M.V j i * (z i ^ 2 / M.opt i)
              = ∑ j ∈ Jpos, ∑ i ∈ S,
                  (M.V j i * Real.sin (M.a j + M.applyV M.opt j)) * (z i ^ 2 / M.opt i) := by
                refine Finset.sum_congr rfl fun j _ => ?_
                rw [Finset.mul_sum]
                refine Finset.sum_congr rfl fun i _ => by ring
            _ = ∑ i ∈ S, ∑ j ∈ Jpos,
                  (M.V j i * Real.sin (M.a j + M.applyV M.opt j)) * (z i ^ 2 / M.opt i) :=
                Finset.sum_comm
            _ = ∑ i ∈ S, (∑ j ∈ Jpos, M.V j i * Real.sin (M.a j + M.applyV M.opt j)) *
                  (z i ^ 2 / M.opt i) := by
                refine Finset.sum_congr rfl fun i _ => (Finset.sum_mul _ _ _).symm
      _ ≤ ∑ i ∈ S, M.h M.opt i * (z i ^ 2 / M.opt i) := by
          refine Finset.sum_le_sum fun i hi => ?_
          apply mul_le_mul_of_nonneg_right _ (by have := hS_pos i hi; positivity)
          unfold Model.h
          exact Finset.sum_le_univ_sum_of_nonneg fun j =>
            mul_nonneg (M.V_nonneg j i) (M.sin_nonneg M.opt_isMaximizer.1 j)
      _ = ∑ i ∈ S, M.D i * z i ^ 2 := by
          refine Finset.sum_congr rfl fun i hi => ?_
          rw [← M.D_mul_opt_eq_h i]
          have hne : M.opt i ≠ 0 := ne_of_gt (hS_pos i hi)
          field_simp [hne]
  -- Block 2: zero-support rows `J0` and coordinates `Z`
  have hblock_zero : ∑ j ∈ J0, Real.cos (M.a j + M.applyV M.opt j) * (M.applyV z j) ^ 2 ≤
      ∑ i ∈ Z, M.D i * z i ^ 2 := by
    by_cases hZ_emp : Z = ∅
    · have hJ0_emp : J0 = ∅ := by
        rw [Finset.eq_empty_iff_forall_notMem]
        intro j hj
        rcases (Finset.mem_filter.mp hj).2 with ⟨i, hiZ, _⟩
        rw [hZ_emp] at hiZ
        exact Finset.notMem_empty i hiZ
      rw [hJ0_emp, hZ_emp]
      simp
    · have hZ_ne : Z.Nonempty := Finset.nonempty_iff_ne_empty.mpr hZ_emp
      let MZ : Model {i : ι // i ∈ Z} {j : κ // j ∈ J0} := {
        nonempty_ι := ⟨⟨hZ_ne.choose, hZ_ne.choose_spec⟩⟩
        w := fun i => M.w i.1
        V := fun j i => M.V j.1 i.1
        a := fun _ => 0
        w_pos := fun i => M.w_pos i.1
        V_nonneg := fun j i => M.V_nonneg j.1 i.1
        a_nonneg := fun _ => le_refl 0
        angle_le := fun j => by
          rw [zero_add]
          have hsub : ∑ i : {i : ι // i ∈ Z}, M.V j.1 i.1 ≤ ∑ i : ι, M.V j.1 i := by
            rw [← Finset.sum_subtype Z (fun _ => Iff.rfl) (fun i => M.V j.1 i)]
            exact Finset.sum_le_univ_sum_of_nonneg (fun i => M.V_nonneg j.1 i)
          linarith [M.angle_le j.1, M.a_nonneg j.1]
      }
      have hMZ_zero_max : MZ.IsMaximizer (fun _ => 0) := by
        refine ⟨fun _ => ⟨le_refl 0, zero_le_one⟩, fun bZ hbZ => ?_⟩
        let b : ι → ℝ := fun i => if hi : i ∈ Z then bZ ⟨i, hi⟩ else M.opt i
        have hb_in : InCube b := by
          intro i
          by_cases hi : i ∈ Z
          · simp only [b, dif_pos hi]; exact hbZ ⟨i, hi⟩
          · simp only [b, dif_neg hi]; exact M.opt_isMaximizer.1 i
        have hF_le : M.F b ≤ M.F M.opt := M.opt_isMaximizer.2 b hb_in
        have hV_Jpos : ∀ j ∈ Jpos, M.applyV b j = M.applyV M.opt j := by
          intro j hj
          unfold Model.applyV
          refine Finset.sum_congr rfl fun i _ => ?_
          by_cases hi : i ∈ Z
          · rw [hJpos_V j hj i hi, zero_mul, zero_mul]
          · simp only [b, dif_neg hi]
        have hV_J0 : ∀ j : {j : κ // j ∈ J0}, M.applyV b j.1 = MZ.applyV bZ j := by
          intro j
          unfold Model.applyV
          have hsub : ∑ i : ι, M.V j.1 i * b i = ∑ i ∈ Z, M.V j.1 i * b i := by
            symm
            refine Finset.sum_subset (Finset.subset_univ Z) fun i _ hi => ?_
            have hiS : i ∈ S := by
              rw [show Z = Sᶜ from rfl, Finset.mem_compl] at hi
              exact not_not.mp hi
            rw [(hJ0_dec j.1 j.2).2.2 i hiS, zero_mul]
          rw [hsub]
          rw [Finset.sum_subtype (p := fun i => i ∈ Z) Z (fun _ => Iff.rfl)
            (fun i => M.V j.1 i * b i)]
          refine Finset.sum_congr rfl fun i _ => ?_
          simp only [MZ, b, dif_pos i.2]
        have hcos_split : ∀ (x : ι → ℝ),
            ∑ j : κ, (1 - Real.cos (M.a j + M.applyV x j)) =
            (∑ j ∈ J0, (1 - Real.cos (M.a j + M.applyV x j))) +
            ∑ j ∈ Jpos, (1 - Real.cos (M.a j + M.applyV x j)) := fun x => by
          have hU : J0 ∪ Jpos = Finset.univ := Finset.union_compl J0
          rw [← hU, Finset.sum_union disjoint_compl_right]
        have hsqrt_split : ∀ (x : ι → ℝ),
            ∑ i : ι, M.w i * Real.sqrt (1 - x i ^ 2) =
            (∑ i ∈ S, M.w i * Real.sqrt (1 - x i ^ 2)) +
            ∑ i ∈ Z, M.w i * Real.sqrt (1 - x i ^ 2) := fun x => by
          have hU : S ∪ Z = Finset.univ := Finset.union_compl S
          rw [← hU, Finset.sum_union disjoint_compl_right]
        have hJpos_eq : ∑ j ∈ Jpos, (1 - Real.cos (M.a j + M.applyV b j)) =
            ∑ j ∈ Jpos, (1 - Real.cos (M.a j + M.applyV M.opt j)) :=
          Finset.sum_congr rfl fun j hj => by rw [hV_Jpos j hj]
        have hS_eq : ∑ i ∈ S, M.w i * Real.sqrt (1 - b i ^ 2) =
            ∑ i ∈ S, M.w i * Real.sqrt (1 - M.opt i ^ 2) :=
          Finset.sum_congr rfl fun i hi => by
            have hni : i ∉ Z := fun h => (Finset.mem_compl.mp h) hi
            simp only [b, dif_neg hni]
        have hJ0_opt : ∑ j ∈ J0, (1 - Real.cos (M.a j + M.applyV M.opt j)) = 0 :=
          Finset.sum_eq_zero fun j hj => by
            rw [(hJ0_dec j hj).1, (hJ0_dec j hj).2.1, add_zero, Real.cos_zero, sub_self]
        have hJ0_b : ∑ j ∈ J0, (1 - Real.cos (M.a j + M.applyV b j)) =
            ∑ j : {j : κ // j ∈ J0}, (1 - Real.cos (MZ.a j + MZ.applyV bZ j)) := by
          rw [Finset.sum_subtype (p := fun j => j ∈ J0) J0 (fun _ => Iff.rfl)
            (fun j => 1 - Real.cos (M.a j + M.applyV b j))]
          refine Finset.sum_congr rfl fun j _ => ?_
          rw [(hJ0_dec j.1 j.2).1, hV_J0 j]
        have hZ_opt_sqrt : ∑ i ∈ Z, M.w i * Real.sqrt (1 - M.opt i ^ 2) =
            ∑ i : {i : ι // i ∈ Z}, MZ.w i * Real.sqrt (1 - (0 : ℝ) ^ 2) := by
          rw [Finset.sum_subtype (p := fun i => i ∈ Z) Z (fun _ => Iff.rfl)
            (fun i => M.w i * Real.sqrt (1 - M.opt i ^ 2))]
          refine Finset.sum_congr rfl fun i _ => by rw [hZ_opt i.1 i.2]
        have hZ_b_sqrt : ∑ i ∈ Z, M.w i * Real.sqrt (1 - b i ^ 2) =
            ∑ i : {i : ι // i ∈ Z}, MZ.w i * Real.sqrt (1 - bZ i ^ 2) := by
          rw [Finset.sum_subtype (p := fun i => i ∈ Z) Z (fun _ => Iff.rfl)
            (fun i => M.w i * Real.sqrt (1 - b i ^ 2))]
          refine Finset.sum_congr rfl fun i _ => by simp only [b, dif_pos i.2]; rfl
        have hMZ0 : MZ.F (fun _ => 0) = ∑ i : {i : ι // i ∈ Z}, MZ.w i * Real.sqrt (1 - (0 : ℝ) ^ 2) := by
          unfold Model.F Model.applyV
          simp [MZ]
        rw [hMZ0]
        unfold Model.F at hF_le ⊢
        rw [hcos_split b, hcos_split M.opt, hsqrt_split b, hsqrt_split M.opt,
            hJpos_eq, hS_eq, hJ0_opt, hJ0_b, hZ_opt_sqrt, hZ_b_sqrt] at hF_le
        linarith
      have hquad := (MZ.zero_isMaximizer_iff (fun _ => rfl)).mp hMZ_zero_max (fun i => z i.1)
      have hlhs : ∑ j ∈ J0, Real.cos (M.a j + M.applyV M.opt j) * (M.applyV z j) ^ 2 =
          ∑ j : {j : κ // j ∈ J0}, (MZ.applyV (fun i => z i.1) j) ^ 2 := by
        rw [Finset.sum_subtype (p := fun j => j ∈ J0) J0 (fun _ => Iff.rfl)
          (fun j => Real.cos (M.a j + M.applyV M.opt j) * (M.applyV z j) ^ 2)]
        refine Finset.sum_congr rfl fun j _ => ?_
        rw [(hJ0_dec j.1 j.2).1, (hJ0_dec j.1 j.2).2.1, add_zero, Real.cos_zero, one_mul]
        congr 1
        unfold Model.applyV
        have hsub : ∑ i : ι, M.V j.1 i * z i = ∑ i ∈ Z, M.V j.1 i * z i := by
          symm
          refine Finset.sum_subset (Finset.subset_univ Z) fun i _ hi => ?_
          have hiS : i ∈ S := by
            rw [show Z = Sᶜ from rfl, Finset.mem_compl] at hi
            exact not_not.mp hi
          rw [(hJ0_dec j.1 j.2).2.2 i hiS, zero_mul]
        rw [hsub]
        exact Finset.sum_subtype (p := fun i => i ∈ Z) Z (fun _ => Iff.rfl)
          (fun i => M.V j.1 i * z i)
      have hrhs : ∑ i : {i : ι // i ∈ Z}, MZ.w i * z i.1 ^ 2 =
          ∑ i ∈ Z, M.D i * z i ^ 2 := by
        rw [Finset.sum_subtype (p := fun i => i ∈ Z) Z (fun _ => Iff.rfl)
          (fun i => M.D i * z i ^ 2)]
        refine Finset.sum_congr rfl fun i _ => ?_
        have hDi : M.D i.1 = M.w i.1 := by
          unfold Model.D
          rw [M.h_opt_eq_zero_of_opt_eq_zero (hZ_opt i.1 i.2), zero_pow (by norm_num),
            add_zero, Real.sqrt_sq (le_of_lt (M.w_pos i.1))]
        rw [hDi]
      linarith
  -- Combine both blocks
  unfold Model.B_quad
  have hJU : J0 ∪ Jpos = Finset.univ := Finset.union_compl J0
  have hSU : S ∪ Z = Finset.univ := Finset.union_compl S
  rw [← hJU, Finset.sum_union disjoint_compl_right, ← hSU, Finset.sum_union disjoint_compl_right]
  linarith

/-- Conjugated matrix bound: `∑ i, (B x)_i^2 / D_i ≤ ∑ i, D_i x_i^2`. -/
theorem Model.B_mul_sq_div_D_le (x : ι → ℝ) :
    ∑ i : ι, (M.B_mul x i) ^ 2 / M.D i ≤ ∑ i : ι, M.D i * x i ^ 2 := by
  let y : ι → ℝ := fun i => M.B_mul x i / M.D i
  set L := ∑ i : ι, (M.B_mul x i) ^ 2 / M.D i
  set R := ∑ i : ι, M.D i * x i ^ 2
  have hL_nn : 0 ≤ L := Finset.sum_nonneg fun i _ => div_nonneg (sq_nonneg _) (le_of_lt (M.D_pos i))
  have hR_nn : 0 ≤ R := Finset.sum_nonneg fun i _ => mul_nonneg (le_of_lt (M.D_pos i)) (sq_nonneg _)
  have hL_eq : L = ∑ j : κ, Real.cos (M.a j + M.applyV M.opt j) * M.applyV y j * M.applyV x j := by
    calc L = ∑ i : ι, y i * M.B_mul x i := by
          refine Finset.sum_congr rfl fun i _ => by dsimp [y]; ring
      _ = ∑ i : ι, ∑ j : κ, M.V j i * Real.cos (M.a j + M.applyV M.opt j) * M.applyV x j * y i := by
          refine Finset.sum_congr rfl fun i _ => ?_
          unfold Model.B_mul
          rw [Finset.mul_sum]
          refine Finset.sum_congr rfl fun j _ => by ring
      _ = ∑ j : κ, ∑ i : ι, M.V j i * Real.cos (M.a j + M.applyV M.opt j) * M.applyV x j * y i :=
          Finset.sum_comm
      _ = ∑ j : κ, Real.cos (M.a j + M.applyV M.opt j) * M.applyV y j * M.applyV x j := by
          refine Finset.sum_congr rfl fun j _ => ?_
          calc ∑ i : ι, M.V j i * Real.cos (M.a j + M.applyV M.opt j) * M.applyV x j * y i
              = Real.cos (M.a j + M.applyV M.opt j) * M.applyV x j * (∑ i : ι, M.V j i * y i) := by
                rw [Finset.mul_sum]
                refine Finset.sum_congr rfl fun i _ => by ring
            _ = Real.cos (M.a j + M.applyV M.opt j) * M.applyV y j * M.applyV x j := by
                unfold Model.applyV; ring
  have hCS : L ^ 2 ≤ M.B_quad y * M.B_quad x := by
    let f : κ → ℝ := fun j => Real.sqrt (Real.cos (M.a j + M.applyV M.opt j)) * M.applyV y j
    let g : κ → ℝ := fun j => Real.sqrt (Real.cos (M.a j + M.applyV M.opt j)) * M.applyV x j
    have hfg := Finset.sum_mul_sq_le_sq_mul_sq Finset.univ f g
    have hsum_fg : ∑ j : κ, f j * g j = L := by
      rw [hL_eq]
      refine Finset.sum_congr rfl fun j _ => ?_
      dsimp [f, g]
      have hsq := Real.mul_self_sqrt (M.cos_nonneg M.opt_isMaximizer.1 j)
      calc (Real.sqrt (Real.cos (M.a j + M.applyV M.opt j)) * M.applyV y j) *
            (Real.sqrt (Real.cos (M.a j + M.applyV M.opt j)) * M.applyV x j)
          = (Real.sqrt (Real.cos (M.a j + M.applyV M.opt j)) *
              Real.sqrt (Real.cos (M.a j + M.applyV M.opt j))) *
            M.applyV y j * M.applyV x j := by ring
        _ = Real.cos (M.a j + M.applyV M.opt j) * M.applyV y j * M.applyV x j := by rw [hsq]
    have hsum_f2 : ∑ j : κ, f j ^ 2 = M.B_quad y := by
      unfold Model.B_quad
      refine Finset.sum_congr rfl fun j _ => ?_
      dsimp [f]
      rw [mul_pow, Real.sq_sqrt (M.cos_nonneg M.opt_isMaximizer.1 j)]
    have hsum_g2 : ∑ j : κ, g j ^ 2 = M.B_quad x := by
      unfold Model.B_quad
      refine Finset.sum_congr rfl fun j _ => ?_
      dsimp [g]
      rw [mul_pow, Real.sq_sqrt (M.cos_nonneg M.opt_isMaximizer.1 j)]
    rw [hsum_fg, hsum_f2, hsum_g2] at hfg
    exact hfg
  have hBy : M.B_quad y ≤ L := by
    calc M.B_quad y ≤ ∑ i : ι, M.D i * y i ^ 2 := M.B_quad_le_D y
      _ = L := by
        refine Finset.sum_congr rfl fun i _ => ?_
        dsimp [y]
        have hne : M.D i ≠ 0 := ne_of_gt (M.D_pos i)
        field_simp [hne]
  have hBx : M.B_quad x ≤ R := M.B_quad_le_D x
  have hBq_nn : 0 ≤ M.B_quad x :=
    Finset.sum_nonneg fun j _ => mul_nonneg (M.cos_nonneg M.opt_isMaximizer.1 j) (sq_nonneg _)
  have hL2 : L ^ 2 ≤ L * R := by
    calc L ^ 2 ≤ M.B_quad y * M.B_quad x := hCS
      _ ≤ L * M.B_quad x := mul_le_mul_of_nonneg_right hBy hBq_nn
      _ ≤ L * R := mul_le_mul_of_nonneg_left hBx hL_nn
  rcases eq_or_lt_of_le hL_nn with hL0 | hLpos
  · rw [← hL0]; exact hR_nn
  · nlinarith

/-- Concavity of sine gives `0 ≤ h(t) - h(u) ≤ B (t - u)` coordinatewise for `t ≥ u`. -/
lemma Model.h_sub_le_B_mul {t : ι → ℝ} (ht : InCube t) (hge : ∀ i, M.opt i ≤ t i) (i : ι) :
    0 ≤ M.h t i - M.h M.opt i ∧ M.h t i - M.h M.opt i ≤ M.B_mul (fun k => t k - M.opt k) i := by
  have hdiff : M.h t i - M.h M.opt i =
      ∑ j : κ, M.V j i * (Real.sin (M.a j + M.applyV t j) - Real.sin (M.a j + M.applyV M.opt j)) := by
    unfold Model.h
    rw [← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun j _ => by ring
  rw [hdiff]
  have hVdiff : ∀ j, M.applyV t j - M.applyV M.opt j = M.applyV (fun k => t k - M.opt k) j := fun j => by
    unfold Model.applyV
    rw [← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun k _ => by ring
  constructor
  · refine Finset.sum_nonneg fun j _ => mul_nonneg (M.V_nonneg j i) ?_
    have hVle : M.applyV M.opt j ≤ M.applyV t j :=
      Finset.sum_le_sum fun k _ => mul_le_mul_of_nonneg_left (hge k) (M.V_nonneg j k)
    exact (sin_sub_le_cos_mul_sub (M.angle_in_range M.opt_isMaximizer.1 j).1
      (by linarith) (M.angle_in_range ht j).2).1
  · unfold Model.B_mul
    refine Finset.sum_le_sum fun j _ => ?_
    have hVle : M.applyV M.opt j ≤ M.applyV t j :=
      Finset.sum_le_sum fun k _ => mul_le_mul_of_nonneg_left (hge k) (M.V_nonneg j k)
    have hsin := (sin_sub_le_cos_mul_sub (M.angle_in_range M.opt_isMaximizer.1 j).1
      (by linarith) (M.angle_in_range ht j).2).2
    have hsub : (M.a j + M.applyV t j) - (M.a j + M.applyV M.opt j) =
        M.applyV (fun k => t k - M.opt k) j := by linarith [hVdiff j]
    rw [hsub] at hsin
    have := mul_le_mul_of_nonneg_left hsin (M.V_nonneg j i)
    linarith

/-- Coordinatewise contraction: `0 ≤ T_i(t) - u_i ≤ d_i / √(D_i^2 + d_i^2)`. -/
lemma Model.T_sub_opt_le {t : ι → ℝ} (ht : InCube t) (hge : ∀ i, M.opt i ≤ t i) (i : ι) :
    0 ≤ M.T t i - M.opt i ∧
    M.T t i - M.opt i ≤
      (M.h t i - M.h M.opt i) / Real.sqrt (M.D i ^ 2 + (M.h t i - M.h M.opt i) ^ 2) := by
  have hd_nn := (M.h_sub_le_B_mul ht hge i).1
  have hcc := coord_contraction (M.w_pos i) (M.h_nonneg M.opt_isMaximizer.1 i) hd_nn
  have hfix : M.opt i = M.h M.opt i / M.D i := by
    have := congrFun (M.maximizer_fixed M.opt_isMaximizer) i
    simpa [Model.T, Model.D] using this.symm
  have hsum : M.h M.opt i + (M.h t i - M.h M.opt i) = M.h t i := by ring
  simpa [Model.T, Model.D, hfix, hsum] using hcc

/-- One-step nonlinear error contraction `E_{n+1} ≤ E_n / (1 + E_n)`. -/
theorem Model.E_succ_le (n : ℕ) : M.E (n + 1) ≤ M.E n / (1 + M.E n) := by
  set t := M.iter n
  have ht : InCube t := M.iter_inCube n
  have hge : ∀ i, M.opt i ≤ t i := M.opt_le_iter n
  let d : ι → ℝ := fun i => M.h t i - M.h M.opt i
  let z : ι → ℝ := fun i => (d i / M.D i) ^ 2
  have hz_nn : ∀ i, 0 ≤ z i := fun i => sq_nonneg _
  have hD_nn : ∀ i, 0 ≤ M.D i := fun i => le_of_lt (M.D_pos i)
  have hcoord : ∀ i : ι, (M.T t i - M.opt i) ^ 2 ≤ z i / (1 + z i) := by
    intro i
    have hT := M.T_sub_opt_le ht hge i
    have hsq : (M.T t i - M.opt i) ^ 2 ≤
        (d i / Real.sqrt (M.D i ^ 2 + d i ^ 2)) ^ 2 :=
      pow_le_pow_left₀ hT.1 hT.2 2
    have hden_pos : 0 < M.D i ^ 2 + d i ^ 2 := by positivity [M.D_pos i]
    have hD_ne : M.D i ≠ 0 := ne_of_gt (M.D_pos i)
    have heq : (d i / Real.sqrt (M.D i ^ 2 + d i ^ 2)) ^ 2 = z i / (1 + z i) := by
      dsimp [z]
      rw [div_pow, Real.sq_sqrt (le_of_lt hden_pos)]
      field_simp [hD_ne]
    linarith
  have hE_step : M.E (n + 1) ≤ (∑ i, M.D i * (z i / (1 + z i))) / (∑ i, M.D i) := by
    unfold Model.E Model.E_of
    rw [M.iter_succ n]
    refine div_le_div_of_nonneg_right ?_ (le_of_lt M.sum_D_pos)
    exact Finset.sum_le_sum fun i _ => mul_le_mul_of_nonneg_left (hcoord i) (hD_nn i)
  have hjensen := div_one_add_jensen M.D z hD_nn hz_nn M.sum_D_pos
  have hzb_le : (∑ i, M.D i * z i) / (∑ i, M.D i) ≤ M.E n := by
    unfold Model.E Model.E_of
    refine div_le_div_of_nonneg_right ?_ (le_of_lt M.sum_D_pos)
    calc ∑ i, M.D i * z i = ∑ i, d i ^ 2 / M.D i := by
          refine Finset.sum_congr rfl fun i _ => ?_
          dsimp [z]
          have hne : M.D i ≠ 0 := ne_of_gt (M.D_pos i)
          field_simp [hne]
      _ ≤ ∑ i, (M.B_mul (fun k => t k - M.opt k) i) ^ 2 / M.D i := by
          refine Finset.sum_le_sum fun i _ => div_le_div_of_nonneg_right ?_ (hD_nn i)
          have hb := M.h_sub_le_B_mul ht hge i
          exact pow_le_pow_left₀ hb.1 hb.2 2
      _ ≤ ∑ i, M.D i * (t i - M.opt i) ^ 2 := M.B_mul_sq_div_D_le (fun k => t k - M.opt k)
  have hzb_nn : 0 ≤ (∑ i, M.D i * z i) / (∑ i, M.D i) :=
    div_nonneg (Finset.sum_nonneg fun i _ => mul_nonneg (hD_nn i) (hz_nn i)) (le_of_lt M.sum_D_pos)
  exact le_trans hE_step (le_trans hjensen (div_one_add_mono hzb_nn hzb_le))

/-- Nonnegativity of `E_n`. -/
lemma Model.E_nonneg (n : ℕ) : 0 ≤ M.E n := by
  unfold Model.E Model.E_of
  exact div_nonneg (Finset.sum_nonneg fun i _ => mul_nonneg (le_of_lt (M.D_pos i)) (sq_nonneg _))
    (le_of_lt M.sum_D_pos)

/-- Sharp universal convergence rate `E_n ≤ 1 / (n + 1)` for all `n`. -/
theorem Model.E_le_inv (n : ℕ) : M.E n ≤ 1 / ((n : ℝ) + 1) := by
  induction n with
  | zero =>
    unfold Model.E Model.E_of Model.iter
    simp only [Function.iterate_zero, id_eq, Nat.cast_zero, zero_add, div_one]
    rw [div_le_one M.sum_D_pos]
    refine Finset.sum_le_sum fun i _ => ?_
    have hu := M.opt_isMaximizer.1 i
    have hsq : (1 - M.opt i) ^ 2 ≤ 1 := by nlinarith
    nlinarith [M.D_pos i]
  | succ n ih =>
    have h1 := M.E_succ_le n
    have h2 := div_one_add_mono (M.E_nonneg n) ih
    have h3 : (1 / ((n : ℝ) + 1)) / (1 + 1 / ((n : ℝ) + 1)) = 1 / (((n + 1 : ℕ) : ℝ) + 1) := by
      push_cast
      have hpos : (n : ℝ) + 1 ≠ 0 := by positivity
      have hpos2 : (n : ℝ) + 1 + 1 ≠ 0 := by positivity
      field_simp [hpos, hpos2]
    linarith

/-- Computable `w_i`-weighted mean squared error bound independent of the unknown optimum `u`. -/
theorem Model.weighted_mse_le (n : ℕ) :
    (∑ i : ι, M.w i * (M.iter n i - M.opt i) ^ 2) / (∑ i : ι, M.w i) ≤
      (1 / ((n : ℝ) + 1)) * (∑ i : ι, Real.sqrt (M.w i ^ 2 + (∑ j : κ, M.V j i) ^ 2)) /
        (∑ i : ι, M.w i) := by
  have hnum : ∑ i : ι, M.w i * (M.iter n i - M.opt i) ^ 2 ≤
      M.E n * ∑ i : ι, M.D i := by
    have hE_mul : M.E n * ∑ i : ι, M.D i = ∑ i : ι, M.D i * (M.iter n i - M.opt i) ^ 2 :=
      div_mul_cancel₀ _ (ne_of_gt M.sum_D_pos)
    rw [hE_mul]
    exact Finset.sum_le_sum fun i _ => mul_le_mul_of_nonneg_right (M.w_le_D i) (sq_nonneg _)
  have hD_ub : ∑ i : ι, M.D i ≤ ∑ i : ι, Real.sqrt (M.w i ^ 2 + (∑ j : κ, M.V j i) ^ 2) := by
    refine Finset.sum_le_sum fun i _ => ?_
    unfold Model.D
    apply Real.sqrt_le_sqrt
    have hh_le : M.h M.opt i ≤ ∑ j : κ, M.V j i := by
      unfold Model.h
      refine Finset.sum_le_sum fun j _ => ?_
      calc M.V j i * Real.sin (M.a j + M.applyV M.opt j)
          ≤ M.V j i * 1 := mul_le_mul_of_nonneg_left (Real.sin_le_one _) (M.V_nonneg j i)
        _ = M.V j i := mul_one _
    have hh_nn := M.h_nonneg M.opt_isMaximizer.1 i
    nlinarith
  have hprod : M.E n * ∑ i : ι, M.D i ≤
      (1 / ((n : ℝ) + 1)) * ∑ i : ι, Real.sqrt (M.w i ^ 2 + (∑ j : κ, M.V j i) ^ 2) :=
    mul_le_mul (M.E_le_inv n) hD_ub (le_of_lt M.sum_D_pos) (by positivity)
  exact div_le_div_of_nonneg_right (le_trans hnum hprod) (le_of_lt M.sum_w_pos)

end ModelDefs

/-! ### Section 7: Sharpness of `1 / (n + 1)` for every fixed `n` -/

/-- The 1D sharpness family `V = e`, `w = e^2`, `a = 0` for `e ∈ (0, π / 2]`. -/
noncomputable def oneDimModel (e : ℝ) (he_pos : 0 < e) (he_le : e ≤ Real.pi / 2) :
    Model (Fin 1) (Fin 1) where
  nonempty_ι := ⟨0⟩
  w := fun _ => e ^ 2
  V := fun _ _ => e
  a := fun _ => 0
  w_pos := fun _ => sq_pos_of_pos he_pos
  V_nonneg := fun _ _ => le_of_lt he_pos
  a_nonneg := fun _ => le_refl 0
  angle_le := fun _ => by simpa using he_le

lemma oneDimModel_opt_zero {e : ℝ} (he_pos : 0 < e) (he_le : e ≤ Real.pi / 2) :
    (oneDimModel e he_pos he_le).opt = fun _ => 0 := by
  symm
  apply (oneDimModel e he_pos he_le).eq_opt_of_isMaximizer
  rw [(oneDimModel e he_pos he_le).zero_isMaximizer_iff (fun _ => rfl)]
  intro z
  simp [Model.applyV, oneDimModel, mul_pow]

lemma oneDimModel_E_eq_sq {e : ℝ} (he_pos : 0 < e) (he_le : e ≤ Real.pi / 2) (n : ℕ) :
    (oneDimModel e he_pos he_le).E n = ((oneDimModel e he_pos he_le).iter n 0) ^ 2 := by
  unfold Model.E Model.E_of
  rw [oneDimModel_opt_zero he_pos he_le]
  simp only [Finset.univ_unique, Fin.default_eq_zero, Finset.sum_singleton, sub_zero]
  have hDne : (oneDimModel e he_pos he_le).D 0 ≠ 0 :=
    ne_of_gt ((oneDimModel e he_pos he_le).D_pos 0)
  field_simp [hDne]

/-- Scalar recursion matching the 1D family `T_e(t)` for `e > 0`. -/
noncomputable def oneDimIter (e : ℝ) : ℕ → ℝ
  | 0 => 1
  | n + 1 =>
    let t := oneDimIter e n
    (Real.sin (e * t) / e) / Real.sqrt (1 + (Real.sin (e * t) / e) ^ 2)

lemma oneDimModel_iter_eq {e : ℝ} (he_pos : 0 < e) (he_le : e ≤ Real.pi / 2) (n : ℕ) :
    (oneDimModel e he_pos he_le).iter n 0 = oneDimIter e n := by
  induction n with
  | zero => simp [Model.iter, oneDimIter]
  | succ n ih =>
    let M1 := oneDimModel e he_pos he_le
    change M1.iter (n + 1) 0 = oneDimIter e (n + 1)
    rw [M1.iter_succ n]
    have hstep : M1.T (M1.iter n) 0 =
        (e * Real.sin (e * M1.iter n 0)) /
          Real.sqrt ((e ^ 2) ^ 2 + (e * Real.sin (e * M1.iter n 0)) ^ 2) := by
      simp [M1, oneDimModel, Model.T, Model.h, Model.applyV]
    rw [hstep]
    have hih : M1.iter n 0 = oneDimIter e n := ih
    rw [hih]
    dsimp only [oneDimIter]
    have hne : e ≠ 0 := ne_of_gt he_pos
    have hfactor : (e ^ 2) ^ 2 + (e * Real.sin (e * oneDimIter e n)) ^ 2 =
        (e ^ 2) ^ 2 * (1 + (Real.sin (e * oneDimIter e n) / e) ^ 2) := by
      field_simp [hne]
    rw [hfactor, Real.sqrt_mul (by positivity), Real.sqrt_sq (by positivity)]
    have h1 : 0 < Real.sqrt (1 + (Real.sin (e * oneDimIter e n) / e) ^ 2) :=
      Real.sqrt_pos.mpr (by positivity)
    field_simp [hne, ne_of_gt h1]

lemma oneDimIter_mem_Icc {e : ℝ} (he_pos : 0 < e) (he_le : e ≤ Real.pi / 2) (n : ℕ) :
    0 ≤ oneDimIter e n ∧ oneDimIter e n ≤ 1 := by
  rw [← oneDimModel_iter_eq he_pos he_le n]
  exact (oneDimModel e he_pos he_le).iter_inCube n 0

lemma oneDimIter_tendsto (n : ℕ) :
    Tendsto (fun e => oneDimIter e n) (nhdsWithin 0 (Ioi 0))
      (nhds (1 / Real.sqrt ((n : ℝ) + 1))) := by
  induction n with
  | zero =>
    simp only [oneDimIter, Nat.cast_zero, zero_add, Real.sqrt_one, div_one]
    exact tendsto_const_nhds
  | succ n ih =>
    set L := 1 / Real.sqrt ((n : ℝ) + 1)
    have hsin_div : Tendsto (fun e => Real.sin (e * oneDimIter e n) / e)
        (nhdsWithin 0 (Ioi 0)) (nhds L) := by
      have hlo : Tendsto (fun e => oneDimIter e n - e ^ 2 / 6)
          (nhdsWithin 0 (Ioi 0)) (nhds L) := by
        have h0 : Tendsto (fun e : ℝ => e ^ 2 / 6) (nhdsWithin 0 (Ioi 0)) (nhds 0) := by
          have hc : Continuous (fun e : ℝ => e ^ 2 / 6) := (continuous_id.pow 2).div_const 6
          simpa using (hc.tendsto 0).mono_left nhdsWithin_le_nhds
        simpa using ih.sub h0
      refine tendsto_of_tendsto_of_tendsto_of_le_of_le' hlo ih ?_ ?_
      · have hIoo : Ioo (0 : ℝ) (Real.pi / 2) ∈ nhdsWithin (0 : ℝ) (Ioi 0) :=
          Ioo_mem_nhdsGT (by positivity [Real.pi_pos])
        filter_upwards [hIoo] with e he
        have ht := oneDimIter_mem_Icc he.1 (le_of_lt he.2) n
        have hsin := sin_ge_sub_cube_div_six (mul_nonneg (le_of_lt he.1) ht.1)
        have hdiv : (e * oneDimIter e n - (e * oneDimIter e n) ^ 3 / 6) / e ≤
            Real.sin (e * oneDimIter e n) / e :=
          div_le_div_of_nonneg_right hsin (le_of_lt he.1)
        have ht3 : oneDimIter e n ^ 3 ≤ 1 := by nlinarith [sq_nonneg (oneDimIter e n)]
        have hne : e ≠ 0 := ne_of_gt he.1
        have halg : (e * oneDimIter e n - (e * oneDimIter e n) ^ 3 / 6) / e =
            oneDimIter e n - e ^ 2 * oneDimIter e n ^ 3 / 6 := by
          field_simp [hne]
        have hcmp : e ^ 2 * oneDimIter e n ^ 3 / 6 ≤ e ^ 2 / 6 := by
          nlinarith [sq_nonneg e]
        linarith
      · have hIoo : Ioo (0 : ℝ) (Real.pi / 2) ∈ nhdsWithin (0 : ℝ) (Ioi 0) :=
          Ioo_mem_nhdsGT (by positivity [Real.pi_pos])
        filter_upwards [hIoo] with e he
        have ht := oneDimIter_mem_Icc he.1 (le_of_lt he.2) n
        have hsin := Real.sin_le (mul_nonneg (le_of_lt he.1) ht.1)
        rw [div_le_iff₀ he.1]
        linarith
    have hcont : Continuous (fun x : ℝ => x / Real.sqrt (1 + x ^ 2)) :=
      continuous_id.div (Real.continuous_sqrt.comp (continuous_const.add (continuous_id.pow 2)))
        fun x => ne_of_gt (Real.sqrt_pos.mpr (by positivity))
    have hlim_eq : L / Real.sqrt (1 + L ^ 2) = 1 / Real.sqrt (((n + 1 : ℕ) : ℝ) + 1) := by
      dsimp [L]
      have hn1 : 0 < (n : ℝ) + 1 := by positivity
      have hn2 : 0 < (n : ℝ) + 1 + 1 := by positivity
      have hsq : (1 / Real.sqrt ((n : ℝ) + 1)) ^ 2 = 1 / ((n : ℝ) + 1) := by
        rw [div_pow, one_pow, Real.sq_sqrt (le_of_lt hn1)]
      rw [hsq]
      have hadd : 1 + 1 / ((n : ℝ) + 1) = ((n : ℝ) + 2) / ((n : ℝ) + 1) := by
        field_simp [ne_of_gt hn1]; ring
      rw [hadd, Real.sqrt_div (by positivity)]
      have hne1 : Real.sqrt ((n : ℝ) + 1) ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr hn1)
      have hne2 : Real.sqrt ((n : ℝ) + 2) ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr (by positivity))
      push_cast
      have h2 : (n : ℝ) + 1 + 1 = (n : ℝ) + 2 := by ring
      rw [h2]
      field_simp [hne1, hne2]
    have hcomp := (hcont.tendsto L).comp hsin_div
    rw [hlim_eq] at hcomp
    exact hcomp

/-- For every fixed `n` and every `ε > 0`, some 1D model `V = e, w = e^2, a = 0` achieves
`E_n > 1 / (n + 1) - ε`. -/
theorem rate_sharp_exists (n : ℕ) {ε : ℝ} (hε : 0 < ε) :
    ∃ (e : ℝ) (he_pos : 0 < e) (he_le : e ≤ Real.pi / 2),
      1 / ((n : ℝ) + 1) - ε < (oneDimModel e he_pos he_le).E n := by
  have hsq : Tendsto (fun e => (oneDimIter e n) ^ 2) (nhdsWithin 0 (Ioi 0))
      (nhds (1 / ((n : ℝ) + 1))) := by
    have h := (oneDimIter_tendsto n).pow 2
    have heq : (1 / Real.sqrt ((n : ℝ) + 1)) ^ 2 = 1 / ((n : ℝ) + 1) := by
      rw [div_pow, one_pow, Real.sq_sqrt (by positivity)]
    rwa [heq] at h
  have hev1 : ∀ᶠ e in nhdsWithin (0 : ℝ) (Ioi 0),
      1 / ((n : ℝ) + 1) - ε < (oneDimIter e n) ^ 2 :=
    hsq (Ioi_mem_nhds (by linarith))
  have hev2 : Ioo (0 : ℝ) (Real.pi / 2) ∈ nhdsWithin (0 : ℝ) (Ioi 0) :=
    Ioo_mem_nhdsGT (by positivity [Real.pi_pos])
  obtain ⟨e, h1, h2⟩ := (hev1.and hev2).exists
  refine ⟨e, h2.1, le_of_lt h2.2, ?_⟩
  rw [oneDimModel_E_eq_sq h2.1 (le_of_lt h2.2) n, oneDimModel_iter_eq h2.1 (le_of_lt h2.2) n]
  exact h1

/-- Set of all values of `E_n` attained across all finite nonempty models `Model (Fin m) (Fin k)`. -/
def attainableE (n : ℕ) : Set ℝ :=
  {x : ℝ | ∃ (m k : ℕ) (_ : NeZero m) (M : Model (Fin m) (Fin k)), x = M.E n}

/-- Exact supremum sharpness: for every fixed `n`, `1 / (n + 1)` is the least upper bound of
`E_n` over all finite models. -/
theorem rate_sharp_isLUB (n : ℕ) : IsLUB (attainableE n) (1 / ((n : ℝ) + 1)) := by
  constructor
  · rintro x ⟨m, k, _, M, rfl⟩
    exact M.E_le_inv n
  · intro b hb
    by_contra hlt
    push Not at hlt
    have hε : 0 < 1 / ((n : ℝ) + 1) - b := sub_pos.mpr hlt
    obtain ⟨e, he_pos, he_le, hgt⟩ := rate_sharp_exists n hε
    have hmem : (oneDimModel e he_pos he_le).E n ∈ attainableE n :=
      ⟨1, 1, inferInstance, oneDimModel e he_pos he_le, rfl⟩
    have hle := hb hmem
    linarith

theorem rate_sharp_sSup (n : ℕ) : sSup (attainableE n) = 1 / ((n : ℝ) + 1) :=
  (rate_sharp_isLUB n).csSup_eq (by
    obtain ⟨e, he_pos, he_le, _⟩ := rate_sharp_exists n zero_lt_one
    exact ⟨_, 1, 1, inferInstance, oneDimModel e he_pos he_le, rfl⟩)

/-! ### Section 8: Checked numeric examples and bundled main theorem -/

/-- Checked example 1: zero-offset 2-position model certified to have unique maximizer `0`. -/
noncomputable def exampleZeroOpt : Model (Fin 2) (Fin 1) where
  nonempty_ι := ⟨0⟩
  w := ![1, 1]
  V := fun _ => ![1 / 2, 1 / 2]
  a := fun _ => 0
  w_pos := fun i => by fin_cases i <;> norm_num
  V_nonneg := fun j i => by fin_cases j; fin_cases i <;> norm_num
  a_nonneg := fun j => by fin_cases j; norm_num
  angle_le := fun j => by
    fin_cases j
    simp only [Fin.sum_univ_two, Matrix.cons_val_zero, Matrix.cons_val_one]
    linarith [Real.pi_gt_three]

theorem exampleZeroOpt_opt_eq_zero : exampleZeroOpt.opt = fun _ => 0 := by
  symm
  apply exampleZeroOpt.eq_opt_of_isMaximizer
  rw [exampleZeroOpt.zero_isMaximizer_iff (fun j => by fin_cases j; rfl)]
  intro z
  simp only [Model.applyV, exampleZeroOpt, Fin.sum_univ_one, Fin.sum_univ_two,
    Matrix.cons_val_zero, Matrix.cons_val_one]
  nlinarith [sq_nonneg (z 0 - z 1)]

/-- Checked example 2: 2-position model with explicit mixed support (`opt 0 > 0`, `opt 1 = 0`). -/
noncomputable def exampleMixedSupport : Model (Fin 2) (Fin 2) where
  nonempty_ι := ⟨0⟩
  w := ![1 / 4, 1]
  V := ![![1 / 2, 0], ![0, 1 / 2]]
  a := ![1 / 4, 0]
  w_pos := fun i => by fin_cases i <;> norm_num
  V_nonneg := fun j i => by fin_cases j <;> fin_cases i <;> norm_num
  a_nonneg := fun j => by fin_cases j <;> norm_num
  angle_le := fun j => by
    fin_cases j <;>
    · simp only [Fin.sum_univ_two]
      norm_num
      linarith [Real.pi_gt_three]

theorem exampleMixedSupport_witness :
    0 < exampleMixedSupport.opt 0 ∧ exampleMixedSupport.opt 1 = 0 := by
  constructor
  · by_contra hle
    push Not at hle
    have h0 : exampleMixedSupport.opt 0 = 0 :=
      le_antisymm hle (exampleMixedSupport.opt_isMaximizer.1 0).1
    have hdec := exampleMixedSupport.zero_row_decouples (i := 0) (j := 0) h0
      (by simp [exampleMixedSupport])
    have ha : exampleMixedSupport.a 0 = 1 / 4 := by simp [exampleMixedSupport]
    linarith [hdec.1]
  · let u := exampleMixedSupport.opt
    let b : Fin 2 → ℝ := ![u 0, 0]
    have hb_in : InCube b := by
      intro i
      fin_cases i
      · simpa [b] using exampleMixedSupport.opt_isMaximizer.1 0
      · simp [b]
    have hdiff : exampleMixedSupport.F u ≤ exampleMixedSupport.F b := by
      unfold Model.F Model.applyV
      simp only [exampleMixedSupport, b, Fin.sum_univ_two, Matrix.cons_val_zero,
        Matrix.cons_val_one, zero_mul, add_zero, zero_add, mul_zero,
        zero_pow (by norm_num : 2 ≠ 0), sub_zero, Real.sqrt_one, mul_one, Real.cos_zero, sub_self]
      have hcos := one_sub_cos_le_half_sq (1 / 2 * u 1)
      have hsqrt := sqrt_one_sub_sq_le (exampleMixedSupport.opt_isMaximizer.1 1).1
        (exampleMixedSupport.opt_isMaximizer.1 1).2
      nlinarith [sq_nonneg (u 1)]
    have hb_max : exampleMixedSupport.IsMaximizer b :=
      ⟨hb_in, fun x hx => le_trans (exampleMixedSupport.opt_isMaximizer.2 x hx) hdiff⟩
    have heq := exampleMixedSupport.eq_opt_of_isMaximizer hb_max
    simpa [b] using (congrFun heq 1).symm

/-- Checked example 3: overlapping-row 2-position model with explicit computable MSE check at `n = 9`. -/
noncomputable def exampleOverlap : Model (Fin 2) (Fin 2) where
  nonempty_ι := ⟨0⟩
  w := ![1 / 2, 1 / 4]
  V := ![![1 / 2, 1 / 4], ![0, 1 / 2]]
  a := ![0, 1 / 4]
  w_pos := fun i => by fin_cases i <;> norm_num
  V_nonneg := fun j i => by fin_cases j <;> fin_cases i <;> norm_num
  a_nonneg := fun j => by fin_cases j <;> norm_num
  angle_le := fun j => by
    fin_cases j <;>
    · simp only [Fin.sum_univ_two]
      norm_num
      linarith [Real.pi_gt_three]

theorem exampleOverlap_mse_nine :
    (∑ i : Fin 2, exampleOverlap.w i * (exampleOverlap.iter 9 i - exampleOverlap.opt i) ^ 2) /
        (∑ i : Fin 2, exampleOverlap.w i) < 1 / 4 := by
  have hbound := exampleOverlap.weighted_mse_le 9
  have hsum_w : (∑ i : Fin 2, exampleOverlap.w i) = 3 / 4 := by
    simp [exampleOverlap, Fin.sum_univ_two]
    norm_num
  have hnum_ub : (∑ i : Fin 2, Real.sqrt (exampleOverlap.w i ^ 2 + (∑ j : Fin 2, exampleOverlap.V j i) ^ 2)) <
      15 / 8 := by
    simp only [exampleOverlap, Fin.sum_univ_two, Matrix.cons_val_zero, Matrix.cons_val_one]
    have h0 : Real.sqrt ((1 / 2 : ℝ) ^ 2 + (1 / 2 + 0) ^ 2) < 4 / 5 := by
      rw [Real.sqrt_lt' (by norm_num)]
      norm_num
    have h1 : Real.sqrt ((1 / 4 : ℝ) ^ 2 + (1 / 4 + 1 / 2) ^ 2) < 4 / 5 := by
      rw [Real.sqrt_lt' (by norm_num)]
      norm_num
    linarith
  have h10 : ((9 : ℕ) : ℝ) + 1 = 10 := by norm_num
  rw [hsum_w, h10] at hbound
  rw [hsum_w]
  linarith

/-- Bundled main theorem covering all five deliverables of TASK-045393:
1. Certificate upper bound for every strictly positive trial and equality at every strictly positive fixed point.
2. Existence and uniqueness of the maximizer `u` and monotone convergence of `T^[n] 1` to `u`.
3. Sharp zero-offset threshold characterizing optimality of `0`.
4. Mixed-support contraction `E_{n+1} ≤ E_n / (1 + E_n)`, universal rate `E_n ≤ 1 / (n + 1)`, and computable `w`-weighted MSE bound.
5. Exact supremum sharpness `sSup (attainableE n) = 1 / (n + 1)` for every fixed `n`. -/
theorem main :
    (∀ {ι κ : Type*} [Fintype ι] [Fintype κ] (M : Model ι κ),
      (∀ t b, InPosCube t → InCube b → M.F b ≤ M.cert t) ∧
      (∀ t, InPosCube t → M.T t = t → M.cert t = M.F t) ∧
      (∃! u, M.IsMaximizer u) ∧
      (∀ m n, m ≤ n → ∀ i, M.iter n i ≤ M.iter m i) ∧
      Tendsto M.iter atTop (nhds M.opt) ∧
      ((∀ j, M.a j = 0) →
        (M.IsMaximizer (fun _ => 0) ↔
          ∀ z : ι → ℝ, ∑ j, (M.applyV z j) ^ 2 ≤ ∑ i, M.w i * z i ^ 2)) ∧
      (∀ n, M.E (n + 1) ≤ M.E n / (1 + M.E n)) ∧
      (∀ n, M.E n ≤ 1 / ((n : ℝ) + 1)) ∧
      (∀ n, (∑ i, M.w i * (M.iter n i - M.opt i) ^ 2) / (∑ i, M.w i) ≤
        (1 / ((n : ℝ) + 1)) * (∑ i, Real.sqrt (M.w i ^ 2 + (∑ j, M.V j i) ^ 2)) /
          (∑ i, M.w i))) ∧
    (∀ n : ℕ, IsLUB (attainableE n) (1 / ((n : ℝ) + 1)) ∧
      sSup (attainableE n) = 1 / ((n : ℝ) + 1)) := by
  refine ⟨fun M => ⟨fun _ _ ht hb => M.F_le_cert ht hb,
    fun _ ht hfix => M.cert_eq_F_of_pos_fixed ht hfix,
    M.exists_unique_maximizer,
    M.iter_antitone,
    M.tendsto_iter_opt,
    M.zero_isMaximizer_iff,
    M.E_succ_le,
    M.E_le_inv,
    M.weighted_mse_le⟩,
    fun n => ⟨rate_sharp_isLUB n, rate_sharp_sSup n⟩⟩

end QueryAllocation
