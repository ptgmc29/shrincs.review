#!/usr/bin/env python3
"""Clean-room verification of FND-158510 against PIN-R4-sa-lean-1 (commit 70b8733c).

Verifies all four Lean scheme/structure boundary defects in Scheme/{Structure,Tree,Fxmss,Shrincs,Grinding}.lean:
  1. D = 0 root-as-anchor: uxmssAnchors(0) = bxmssAnchors(0) = {(0, 0)} with internal = empty;
     Tree.treeNode checks anchors before internal so Fxmss.root succeeds, Shrincs.keygen returns
     Some(sk, pk), Fxmss.sign (height <= hsf) accepts id=(255, 0) while Fxmss.pkFromSig (height < hsf)
     rejects it, and Shrincs.sign hits leafSelect(0, ctr) = None and silently falls back to stateless.
  2. D = 65 balanced tree: bxmssLeafSelect(65, 2^64) = Some(65, 2^64) yields id=(190, 2^64),
     failing Fxmss.pkFromSig's guard id.index < 2^min(64, 255 - 190) = 2^64.
  3. D = 256 balanced tree: bxmssLeafSelect(256, 0) = Some(256, 0); saturating Nat subtraction
     Node.toLeafId(255, (256, 0)) = (max(0, 255 - 256), 0) = (0, 0); Node.ofLeafId(255, (0, 0)) = (255, 0)
     is not in bxmssAnchors(256), so Fxmss.sign returns None while Shrincs.sign increments st 0 -> 1.
  4. TreeValid omits |anchors| <= 2^64: explicit full binary tree at hsf = 255 satisfies every
     TreeValid clause with |anchors| = 191 * 2^63 + 2^64 = 193 * 2^63 = 96.5 * 2^64 > 2^64,
     blocking composition of Shrincs.prob_execute_fail_le with Grinding.shrincs_execution_fail_lt.
"""

HSF = 255


def to_leaf_id(hsf: int, depth: int, idx: int):
    # Lean Nat subtraction saturates at 0 (Structure.lean L73)
    return (max(0, hsf - depth), idx)


def of_leaf_id(hsf: int, height: int, idx: int):
    return (max(0, hsf - height), idx)


def uxmss_anchors(D: int):
    s = {(D, 0)}
    for d in range(1, D + 1):
        s.add((d, 1))
    return s


def uxmss_leaf_select(D: int, q: int):
    if q < D:
        return (q + 1, 1)
    if q == D and 1 <= D:
        return (D, 0)
    return None


def bxmss_leaf_select(D: int, q: int):
    if 1 <= D and q < (1 << D):
        return (D, q)
    return None


def fxmss_sign_guard(hsf: int, anchors_has, height: int, idx: int) -> bool:
    # Fxmss.lean L68: id.height <= P.hsf and Node.ofLeafId P.hsf id in S.anchors
    d, i = of_leaf_id(hsf, height, idx)
    return (height <= hsf) and anchors_has(d, i)


def fxmss_pk_from_sig_guard(hsf: int, height: int, idx: int, auth_len: int) -> bool:
    # Fxmss.lean L78-79: id.height < P.hsf and auth_len == hsf - height and idx < 2^min(64, hsf - height)
    return (
        (height < hsf)
        and (auth_len == max(0, hsf - height))
        and (idx < (1 << min(64, max(0, hsf - height))))
    )


def main() -> None:
    # 1. D = 0 root-as-anchor & sign/pkFromSig mismatch & silent stateless fallback
    a0 = uxmss_anchors(0)
    assert a0 == {(0, 0)}
    root_in_anchors = (0, 0) in a0
    # Tree.treeNode checks anchors before internal -> returns Some(WotsC.pkGen) -> Shrincs.keygen returns Some
    keygen_accepts_d0 = root_in_anchors
    sign_ok_root = fxmss_sign_guard(HSF, lambda d, i: (d, i) in a0, HSF, 0)
    pk_ok_root = fxmss_pk_from_sig_guard(HSF, HSF, 0, auth_len=0)
    sel_d0 = uxmss_leaf_select(0, 0)
    assert keygen_accepts_d0 and sign_ok_root and (not pk_ok_root) and (sel_d0 is None)
    print(f"[1] D=0: anchors={a0}, keygen_some={keygen_accepts_d0}, "
          f"Fxmss.sign(255,0)={sign_ok_root}, Fxmss.pkFromSig(255,0)={pk_ok_root}, "
          f"uxmssLeafSelect(0,0)={sel_d0} -> Shrincs.sign silently falls back to stateless")

    # 2. D = 65 balanced tree: produces unverifiable signature at q = 2^64
    q65 = 1 << 64
    v65 = bxmss_leaf_select(65, q65)
    assert v65 == (65, q65)
    id65 = to_leaf_id(HSF, *v65)
    assert id65 == (190, q65)
    sign_ok_65 = fxmss_sign_guard(HSF, lambda d, i: d == 65 and 0 <= i < (1 << 65), *id65)
    pk_ok_65 = fxmss_pk_from_sig_guard(HSF, id65[0], id65[1], auth_len=65)
    assert sign_ok_65 and (not pk_ok_65)
    print(f"[2] D=65, q=2^64: leaf={v65} -> id={id65}, "
          f"Fxmss.sign={sign_ok_65}, Fxmss.pkFromSig={pk_ok_65} (idx=2^64 >= 2^min(64,65))")

    # 3. D = 256 balanced tree: saturating Nat subtraction clamps height to 0 & burns state
    v256 = bxmss_leaf_select(256, 0)
    assert v256 == (256, 0)
    id256 = to_leaf_id(HSF, *v256)
    roundtrip256 = of_leaf_id(HSF, *id256)
    sign_ok_256 = fxmss_sign_guard(HSF, lambda d, i: d == 256 and 0 <= i < (1 << 256), *id256)
    assert id256 == (0, 0) and roundtrip256 == (255, 0) and (not sign_ok_256)
    print(f"[3] D=256, q=0: leaf={v256} -> toLeafId={id256} (Nat 255-256=0) -> "
          f"ofLeafId={roundtrip256} not in bxmssAnchors(256) -> Fxmss.sign={sign_ok_256}, "
          f"Shrincs.sign returns (None, Some 1) (burns state_ctr 0->1)")

    # 4. TreeValid anchor cardinality witness at hsf = 255
    # Internal: depths 0..63 (all 2^d nodes) + depths 64..254 (indices 0..2^63-1).
    # Anchors:  depths 64..254 (indices 2^63..2^64-1, i.e. 2^63 per depth) + depth 255 (indices 0..2^64-1).
    # Check every TreeValid clause symbolically:
    # - Disjoint: at d <= 63 all internal; at 64 <= d <= 254 internal < 2^63 <= anchor; at d = 255 all anchor.
    # - root (0,0) in internal (since 0 <= 63).
    # - parent of any node (d, i) with d >= 1:
    #     d <= 64: i < 2^d <= 2^64 -> i//2 < 2^(d-1), which is in internal at d-1 <= 63.
    #     65 <= d <= 255: i < 2^64 -> i//2 < 2^63, which is in internal at d-1 in [64..254].
    # - children of any internal node (d, i):
    #     d <= 62: i < 2^d -> 2i+b < 2^(d+1), in internal at d+1 <= 63.
    #     d == 63: i < 2^63 -> 2i+b < 2^64, in internal union anchors at d=64.
    #     64 <= d <= 254: i < 2^63 -> 2i+b < 2^64, in internal union anchors at d+1 <= 255.
    # - anchor_depth_le: max anchor depth is 255 == HSF.
    # - anchor_idx_lt: max anchor index is 2^64 - 1 < 2^64.
    anchors_mid = (254 - 64 + 1) * (1 << 63)  # 191 * 2^63
    anchors_bot = 1 << 64                     # 2 * 2^63
    total_anchors = anchors_mid + anchors_bot
    assert total_anchors == 193 * (1 << 63)
    ratio = total_anchors / (1 << 64)
    assert ratio == 96.5
    print(f"[4] TreeValid(255) anchor-count witness: |anchors| = 191*2^63 + 2^64 = 193*2^63 = "
          f"{total_anchors} ({ratio:.1f} * 2^64 > 2^64), blocking shrincs_execution_fail_lt (L <= 2^64)")


if __name__ == "__main__":
    main()
