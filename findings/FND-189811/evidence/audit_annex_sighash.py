"""Read-only census of leaf-0xc2 annex and SIGHASH type coverage across pinned Hashstone vectors.

Run with: python3 audit_annex_sighash.py /path/to/fetched_pinned_sources
Expects subdirectories bips/, rest/, interop/ populated from the pinned commits in
PIN-EXT-ext-hashstone-{bips,crypto,rest,interop}.
"""
import json
import sys
from pathlib import Path

DEFINED_NON_DEFAULT_HT = {0x01, 0x02, 0x03, 0x81, 0x82, 0x83}


def decode_spk_witver(prevout_hex: str):
    raw = bytes.fromhex(prevout_hex)
    if len(raw) < 10:
        return None
    slen = raw[8]
    spk = raw[9:9 + slen]
    if len(spk) == 34 and spk[1] == 0x20:
        if spk[0] == 0x51:
            return 1
        if spk[0] == 0x52:
            return 2
    return None


def shrincs_sig_size(indicator: int) -> int:
    if indicator == 255:
        return 5777
    depth = 255 - indicator
    idx_width = (min(depth, 32) + 7) // 8
    return 1 + 16 + idx_width + 2 + 512 + 16 * depth


def classify_vector_file(path: Path):
    rows = json.loads(path.read_text())
    stats = {
        "total": len(rows),
        "leaf_c2_total": 0,
        "annex_total": 0,
        "annex_c2_total": 0,
        "annex_non_default_sighash": 0,
        "c2_defined_non_default_no_annex": 0,
        "c2_other_explicit_ht_no_annex": 0,
        "annex_rows": [],
    }
    for idx, r in enumerate(rows):
        branch = "success" if "success" in r else "failure"
        wit = [bytes.fromhex(x) for x in r[branch]["witness"]]
        wit_ver = decode_spk_witver(r["prevouts"][r["index"]])
        w = list(wit)
        has_annex = False
        annex_len = 0
        if wit_ver == 1 and len(w) >= 2 and w[-1] and w[-1][0] == 0x50:
            has_annex = True
            annex_len = len(w.pop())
        elif wit_ver == 2 and len(w) >= 3 and w[-1] and w[-1][0] == 0x50:
            has_annex = True
            annex_len = len(w.pop())

        leaf_ver = None
        stack = w
        if wit_ver in (1, 2) and len(w) >= 2 and w[-1]:
            ctrl = w[-1]
            stack = w[:-2]
            if (wit_ver == 1 and len(ctrl) >= 33) or (wit_ver == 2 and len(ctrl) >= 1):
                leaf_ver = ctrl[0] & 0xfe

        if leaf_ver == 0xc2:
            stats["leaf_c2_total"] += 1

        if has_annex:
            stats["annex_total"] += 1
            if leaf_ver == 0xc2:
                stats["annex_c2_total"] += 1
            sig_info = []
            non_default = False
            for item in stack:
                if len(item) == 132:
                    sig_info.append(("p521", 132, "SIGHASH_DEFAULT(0x00)"))
                elif len(item) == 133:
                    sig_info.append(("p521", 133, f"explicit({item[-1]:#04x})"))
                    non_default = True
                elif len(item) == 64:
                    sig_info.append(("secp", 64, "SIGHASH_DEFAULT(0x00)"))
                elif len(item) == 65:
                    sig_info.append(("secp", 65, f"explicit({item[-1]:#04x})"))
                    non_default = True
                else:
                    sig_info.append(("other", len(item), None))
            if non_default:
                stats["annex_non_default_sighash"] += 1
            stats["annex_rows"].append({
                "index": idx,
                "branch": branch,
                "wit_ver": wit_ver,
                "leaf_ver": hex(leaf_ver) if leaf_ver is not None else None,
                "annex_len": annex_len,
                "sigs": sig_info,
                "comment": r["comment"],
            })
        elif leaf_ver == 0xc2:
            found_defined = False
            found_other_ht = False
            for item in stack:
                if len(item) == 133:
                    if item[-1] in DEFINED_NON_DEFAULT_HT:
                        found_defined = True
                    else:
                        found_other_ht = True
                elif len(item) >= 549:
                    s_len = shrincs_sig_size(item[0])
                    if len(item) == s_len + 1:
                        if item[-1] in DEFINED_NON_DEFAULT_HT:
                            found_defined = True
                        else:
                            found_other_ht = True
            if found_defined:
                stats["c2_defined_non_default_no_annex"] += 1
            elif found_other_ht:
                stats["c2_other_explicit_ht_no_annex"] += 1
    return stats


def main():
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/scratch/tmp/src")
    for label, rel in [
        ("pq_script_assets.json", "rest/src/test/data/pq_script_assets.json"),
        ("bip-tapscript-c2/test-vectors.json", "bips/bip-tapscript-c2/test-vectors.json"),
    ]:
        st = classify_vector_file(src / rel)
        print(f"=== {label} ===")
        print(
            f"  total={st['total']} leaf_c2={st['leaf_c2_total']} annex_total={st['annex_total']} "
            f"annex_c2={st['annex_c2_total']} annex_non_default_sighash={st['annex_non_default_sighash']} "
            f"c2_defined_non_default_no_annex={st['c2_defined_non_default_no_annex']} "
            f"c2_other_explicit_ht_no_annex={st['c2_other_explicit_ht_no_annex']}"
        )
        for row in st["annex_rows"]:
            print(
                f"    [{row['index']:3d}] {row['branch']:7s} v{row['wit_ver']} leaf={row['leaf_ver']} "
                f"annex={row['annex_len']:2d}B sigs={row['sigs']} | {row['comment']}"
            )
        assert st["annex_non_default_sighash"] == 0

    p2mr = json.loads((src / "bips/bip-0360/ref-impl/common/tests/data/p2mr_spending.json").read_text())
    lvs = set()

    def collect_lv(obj):
        if isinstance(obj, dict):
            if "leafVersion" in obj:
                lvs.add(obj["leafVersion"])
            for v in obj.values():
                collect_lv(v)
        elif isinstance(obj, list):
            for v in obj:
                collect_lv(v)

    collect_lv(p2mr)
    valid_inputs = []
    valid_annex_inputs = []
    for gi, grp in enumerate(p2mr["scriptPathSpending"]):
        for ii, inp in enumerate(grp.get("inputSpending", [])):
            valid_inputs.append((gi, ii))
            if inp.get("given", {}).get("annex") is not None:
                valid_annex_inputs.append((gi, ii, inp["given"].get("hashType")))
    invalid_annex = [x["id"] for x in p2mr["invalidSpending"] if "annex" in x.get("id", "").lower()]
    print("\n=== p2mr_spending.json ===")
    print(
        f"  groups={len(p2mr['scriptPathSpending'])} valid_inputs={len(valid_inputs)} "
        f"invalid={len(p2mr['invalidSpending'])} leafVersions={sorted(hex(x) for x in lvs)} "
        f"valid_annex_inputs={valid_annex_inputs} invalid_annex={invalid_annex}"
    )
    assert 0xc2 not in lvs

    for fn in ("2026-12-21.json", "p521-2026-12-21.json"):
        d = json.loads((src / "interop/contrib/hashstone-vectors/results" / fn).read_text())
        cases = d["results"]
        annex_cases = [c["case"] for c in cases if "annex" in c["case"].lower()]
        print(f"\n=== interop/{fn}: {len(cases)} cases, {len(annex_cases)} annex-named ===")
        for c in annex_cases:
            print(f"    {c}")


if __name__ == "__main__":
    main()
