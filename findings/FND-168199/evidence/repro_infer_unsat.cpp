#include <addresstype.h>
#include <chainparams.h>
#include <core_io.h>
#include <crypto/sha256.h>
#include <hash.h>
#include <key.h>
#include <pubkey.h>
#include <script/descriptor.h>
#include <script/miniscript.h>
#include <script/script.h>
#include <script/signingprovider.h>
#include <univalue.h>
#include <util/chaintype.h>
#include <util/strencodings.h>

#include <cassert>
#include <iostream>
#include <string>
#include <vector>

static void CheckCase(const std::string& label, const CScript& spk, const FlatSigningProvider& prov,
                      const std::string& expected_desc_prefix, const std::string& expected_err_substr,
                      bool expect_null_weight)
{
    auto desc = InferDescriptor(spk, prov);
    assert(desc != nullptr);
    const std::string s = desc->ToString();
    const bool solvable = desc->IsSolvable();
    const auto max_wt = desc->MaxSatisfactionWeight(/*use_max_sig=*/true);
    const auto max_elems = desc->MaxSatisfactionElems();

    UniValue univ(UniValue::VOBJ);
    ScriptToUniv(spk, univ, /*include_hex=*/true, /*include_address=*/true, /*provider=*/&prov);
    const std::string rpc_desc = univ["desc"].get_str();
    assert(rpc_desc == s);

    FlatSigningProvider out;
    std::string err;
    auto parsed = Parse(s, out, err, /*require_checksum=*/true);

    std::cout << "[" << label << "]\n"
              << "  ScriptToUniv[\"desc\"]:  " << rpc_desc << "\n"
              << "  IsSolvable():          " << (solvable ? "true" : "false") << "\n"
              << "  MaxSatisfactionWeight: " << (max_wt ? std::to_string(*max_wt) : "nullopt") << "\n"
              << "  MaxSatisfactionElems:  " << (max_elems ? std::to_string(*max_elems) : "nullopt") << "\n"
              << "  Parse() count:         " << parsed.size() << "\n"
              << "  Parse() error:         " << (err.empty() ? "<none>" : err) << "\n";

    assert(s.rfind(expected_desc_prefix, 0) == 0);
    assert(solvable);
    if (expect_null_weight) {
        assert(!max_wt.has_value());
        assert(!max_elems.has_value());
    }
    if (!expected_err_substr.empty()) {
        assert(parsed.empty());
        assert(err.find(expected_err_substr) != std::string::npos);
    } else {
        assert(parsed.size() == 1);
        assert(err.empty());
        assert(max_wt.has_value());
    }
}

int main()
{
    ECC_Context ecc_ctx;
    SelectParams(ChainType::MAIN);

    // Deterministic valid compressed key (privkey = 1 -> generator G).
    CKey key;
    std::vector<unsigned char> seckey(32, 0);
    seckey[31] = 1;
    key.Set(seckey.begin(), seckey.end(), /*fCompressedIn=*/true);
    assert(key.IsValid());
    const CPubKey pub = key.GetPubKey();
    const XOnlyPubKey xpub{pub};
    assert(pub.IsFullyValid());
    assert(xpub.IsFullyValid());

    // 1. P2WSH(OP_0) — exact decodescript("00") segwit wrapping path (rawtransaction.cpp L599-602)
    const CScript script_zero = CScript() << OP_0;
    const CScript p2wsh_zero = GetScriptForDestination(WitnessV0ScriptHash(script_zero));
    FlatSigningProvider prov_zero;
    prov_zero.scripts.emplace(CScriptID(script_zero), script_zero);
    CheckCase("P2WSH(0) / decodescript(\"00\")", p2wsh_zero, prov_zero, "wsh(0)#", "0 is not satisfiable", true);

    // 2. P2SH-P2WSH(OP_0)
    const CScript p2sh_p2wsh_zero = GetScriptForDestination(ScriptHash(p2wsh_zero));
    FlatSigningProvider prov_sh_zero = prov_zero;
    prov_sh_zero.scripts.emplace(CScriptID(p2wsh_zero), p2wsh_zero);
    CheckCase("P2SH-P2WSH(0)", p2sh_p2wsh_zero, prov_sh_zero, "sh(wsh(0))#", "0 is not satisfiable", true);

    // 3. P2TR(G, OP_0)
    TaprootBuilder tr_builder;
    tr_builder.Add(0, script_zero, TAPROOT_LEAF_TAPSCRIPT);
    tr_builder.Finalize(xpub);
    const WitnessV1Taproot tr_out = tr_builder.GetOutput();
    const CScript p2tr_zero = GetScriptForDestination(tr_out);
    FlatSigningProvider prov_tr;
    prov_tr.tr_trees.emplace(tr_out, tr_builder);
    CheckCase("P2TR(G, 0)", p2tr_zero, prov_tr, "tr(" + HexStr(xpub) + ",0)#", "0 is not satisfiable", false);

    // 4. P2WSH(and_v(v:pk(G),0)) = <G> OP_CHECKSIGVERIFY OP_0
    const CScript script_andv = CScript() << ToByteVector(pub) << OP_CHECKSIGVERIFY << OP_0;
    const CScript p2wsh_andv = GetScriptForDestination(WitnessV0ScriptHash(script_andv));
    FlatSigningProvider prov_andv;
    prov_andv.scripts.emplace(CScriptID(script_andv), script_andv);
    CheckCase("P2WSH(and_v(v:pk(G),0))", p2wsh_andv, prov_andv,
              "wsh(and_v(v:pk(" + HexStr(pub) + "),0))#", "is not satisfiable", true);

    // 5. P2TR(G, and_v(v:pk(xG),0)) = <xG> OP_CHECKSIGVERIFY OP_0
    const CScript script_tr_andv = CScript() << ToByteVector(xpub) << OP_CHECKSIGVERIFY << OP_0;
    TaprootBuilder tr_builder2;
    tr_builder2.Add(0, script_tr_andv, TAPROOT_LEAF_TAPSCRIPT);
    tr_builder2.Finalize(xpub);
    const WitnessV1Taproot tr_out2 = tr_builder2.GetOutput();
    FlatSigningProvider prov_tr2;
    prov_tr2.tr_trees.emplace(tr_out2, tr_builder2);
    CheckCase("P2TR(G, and_v(v:pk(G),0))", GetScriptForDestination(tr_out2), prov_tr2,
              "tr(" + HexStr(xpub) + ",and_v(v:pk(" + HexStr(xpub) + "),0))#", "is not satisfiable", false);

    // 6. Control: P2WSH(pk(G)) round-trips cleanly
    const CScript script_pk = CScript() << ToByteVector(pub) << OP_CHECKSIG;
    const CScript p2wsh_pk = GetScriptForDestination(WitnessV0ScriptHash(script_pk));
    FlatSigningProvider prov_pk;
    prov_pk.scripts.emplace(CScriptID(script_pk), script_pk);
    CheckCase("Control P2WSH(pk(G))", p2wsh_pk, prov_pk, "wsh(pk(" + HexStr(pub) + "))#", "", false);

    std::cout << "ALL_ASSERTIONS_PASSED\n";
    return 0;
}
