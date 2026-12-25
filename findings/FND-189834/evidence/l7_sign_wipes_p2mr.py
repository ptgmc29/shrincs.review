#!/usr/bin/env python3
"""L7: signrawtransactionwithkey / combinerawtransaction on a transaction whose P2MR input already carries a
complete, valid witness. Controls: a Taproot script-path input signed the same way, and a P2MR leaf with no signature."""
from test_framework.test_framework import BitcoinTestFramework
from test_framework.address import key_to_p2wpkh
from test_framework.key import ECKey, compute_xonly_pubkey, generate_privkey, sign_schnorr
from test_framework.messages import COutPoint, CTransaction, CTxIn, CTxInWitness, CTxOut, tx_from_hex
from test_framework.script import (CScript, OP_CHECKSIG, OP_TRUE, LEAF_VERSION_TAPSCRIPT, TaprootSignatureHash,
                                   taproot_construct, taproot_tree_helper, OP_2)
from test_framework.script_util import key_to_p2wpkh_script
from test_framework.util import assert_equal
from test_framework.wallet import MiniWallet
from test_framework.wallet_util import bytes_to_wif

AMOUNT = 100_000


class SignWipe(BitcoinTestFramework):
    def set_test_params(self):
        self.num_nodes = 1
        self.setup_clean_chain = True

    def fund(self, spk):
        res = self.wallet.send_to(from_node=self.nodes[0], scriptPubKey=spk, amount=AMOUNT)
        return COutPoint(int(res["txid"], 16), res["sent_vout"]), CTxOut(AMOUNT, spk), res["txid"], res["sent_vout"]

    def case(self, kind):
        node = self.nodes[0]
        sk = generate_privkey()
        pk = compute_xonly_pubkey(sk)[0]
        if kind == "p2mr-sig":
            script, ver = CScript([pk, OP_CHECKSIG]), LEAF_VERSION_TAPSCRIPT
        elif kind == "p2mr-nosig":
            script, ver = CScript([OP_TRUE]), LEAF_VERSION_TAPSCRIPT
        if kind.startswith("p2mr"):
            leaves, root = taproot_tree_helper([("l", script, ver)])
            spk = CScript([OP_2, root])
            control = bytes([ver | 1])
        else:  # taproot script path
            script, ver = CScript([pk, OP_CHECKSIG]), LEAF_VERSION_TAPSCRIPT
            tap = taproot_construct(compute_xonly_pubkey(generate_privkey())[0], [("l", script)])
            spk = tap.scriptPubKey
            control = bytes([ver + tap.negflag]) + tap.internal_pubkey + tap.leaves["l"].merklebranch
        # second input: P2WPKH whose key we give to signrawtransactionwithkey
        k = ECKey(); k.generate()
        wpkh = key_to_p2wpkh_script(k.get_pubkey().get_bytes())
        u0 = self.fund(spk)
        u1 = self.fund(wpkh)
        self.generate(node, 1)
        tx = CTransaction()
        tx.vin = [CTxIn(u0[0]), CTxIn(u1[0])]
        tx.vout = [CTxOut(2 * AMOUNT - 20_000, self.wallet.get_output_script())]
        spent = [u0[1], u1[1]]
        if kind == "p2mr-nosig":
            stack0 = [bytes(script), control]
        else:
            msg = TaprootSignatureHash(tx, spent, 0, 0, scriptpath=True, leaf_script=script, leaf_ver=ver, codeseparator_pos=0xffffffff)
            stack0 = [sign_schnorr(sk, msg), bytes(script), control]
        tx.wit.vtxinwit = [CTxInWitness(), CTxInWitness()]
        tx.wit.vtxinwit[0].scriptWitness.stack = stack0
        before = tx.serialize().hex()
        prevtxs = [{"txid": u0[2], "vout": u0[3], "scriptPubKey": spk.hex(), "amount": AMOUNT / 1e8},
                   {"txid": u1[2], "vout": u1[3], "scriptPubKey": wpkh.hex(), "amount": AMOUNT / 1e8}]
        r = node.signrawtransactionwithkey(before, [bytes_to_wif(k.get_bytes())], prevtxs)
        after = tx_from_hex(r["hex"])
        w0 = after.wit.vtxinwit[0].scriptWitness.stack if after.wit.vtxinwit else []
        self.log.info(f"[{kind}] input 0 witness items before={len(stack0)} after signrawtransactionwithkey={len(w0)}; complete={r['complete']}; errors={[e['error'] for e in r.get('errors', [])]}")
        tma = node.testmempoolaccept([r["hex"]])[0]
        self.log.info(f"[{kind}]   testmempoolaccept of the signed result: allowed={tma['allowed']} reason={tma.get('reject-reason')}")
        # the same tx with only input 1 signed by hand-merging, to show input 0's witness was valid
        fixed = tx_from_hex(r["hex"])
        fixed.wit.vtxinwit[0].scriptWitness.stack = stack0
        tma2 = node.testmempoolaccept([fixed.serialize().hex()])[0]
        self.log.info(f"[{kind}]   same tx with input 0's original witness restored: allowed={tma2['allowed']} reason={tma2.get('reject-reason')}")
        c = node.combinerawtransaction([before, before])
        cw = tx_from_hex(c).wit.vtxinwit
        self.log.info(f"[{kind}]   combinerawtransaction([tx, tx]) input 0 witness items={len(cw[0].scriptWitness.stack) if cw else 0}")

    def run_test(self):
        self.wallet = MiniWallet(self.nodes[0])
        self.generate(self.wallet, 110)
        for kind in ("p2mr-sig", "taproot-sig", "p2mr-nosig"):
            self.case(kind)


if __name__ == '__main__':
    SignWipe(__file__).main()
