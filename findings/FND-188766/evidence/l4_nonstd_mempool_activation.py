#!/usr/bin/env python3
"""L4 evidence: with -acceptnonstdtxn, PolicyScriptChecks masks SCRIPT_VERIFY_P2MR and
SCRIPT_VERIFY_TAPSCRIPT_C2 off m_all_consensus_script_flags before DEPLOYMENT_HASHSTONE is
active for the next block. A witness v2 spend that breaks BIP 360 enters the mempool before
activation, stays there when the next block becomes an activation block, and block template
creation then fails."""

import os

from test_framework.messages import COutPoint, CTransaction, CTxIn, CTxInWitness, CTxOut
from test_framework.script import CScript, OP_2, OP_TRUE
from test_framework.test_framework import BitcoinTestFramework
from test_framework.util import assert_equal, assert_raises_rpc_error
from test_framework.wallet import MiniWallet

H = 300  # hashstone activation height


class L4NonstdMempoolActivation(BitcoinTestFramework):
    def set_test_params(self):
        self.num_nodes = 1
        nonstd = os.environ.get("L4_STD") != "1"
        self.extra_args = [[f"-acceptnonstdtxn={int(nonstd)}", f"-testactivationheight=hashstone@{H}"]]

    def bad_p2mr_spend(self, outpoint, value):
        tx = CTransaction()
        tx.vin = [CTxIn(outpoint)]
        tx.vout = [CTxOut(value - 10_000, CScript([OP_2, bytes(32)]))]
        tx.wit.vtxinwit = [CTxInWitness()]
        # script OP_TRUE, control block 0xc1 (leaf 0xc0, depth 0): its leaf hash is not the program
        tx.wit.vtxinwit[0].scriptWitness.stack = [bytes([OP_TRUE]), bytes([0xc1])]
        return tx

    def run_test(self):
        node = self.nodes[0]
        wallet = MiniWallet(node)
        info = node.getdeploymentinfo()["deployments"]["hashstone"]
        self.log.info(f"hashstone deployment: {info}")
        assert_equal(info["height"], H)

        outs = []
        for _ in range(2):
            spk = CScript([OP_2, os.urandom(32)])
            r = wallet.send_to(from_node=node, scriptPubKey=spk, amount=100_000)
            outs.append(COutPoint(int(r["txid"], 16), r["sent_vout"]))
        self.generate(node, 1)
        self.log.info(f"tip {node.getblockcount()}: two OP_2 <32 bytes> outputs funded")

        bad1 = self.bad_p2mr_spend(outs[0], 100_000)
        res = node.testmempoolaccept([bad1.serialize().hex()])[0]
        self.log.info(f"tip {node.getblockcount()} (next block pre-activation) testmempoolaccept bad P2MR spend: {res}")
        if not res["allowed"]:
            self.log.info("pre-activation bad spend refused: mempool enforces the pending rules here")
            return
        txid1 = node.sendrawtransaction(bad1.serialize().hex())

        while node.getblockcount() < H - 1:
            self.generateblock(node, output=wallet.get_address(), transactions=[], sync_fun=self.no_op)
        assert_equal(node.getblockcount(), H - 1)
        self.log.info(f"tip {node.getblockcount()}: next block {H} enforces P2MR; bad spend still in mempool: {txid1 in node.getrawmempool()}")
        assert txid1 in node.getrawmempool()

        bad2 = self.bad_p2mr_spend(outs[1], 100_000)
        res2 = node.testmempoolaccept([bad2.serialize().hex()])[0]
        self.log.info(f"same kind of spend submitted now: {res2}")
        assert not res2["allowed"]

        try:
            node.getblocktemplate({"rules": ["segwit"]})
            self.log.info("getblocktemplate: OK")
        except Exception as e:
            self.log.info(f"getblocktemplate error: {e}")
        try:
            self.generate(node, 1, sync_fun=self.no_op)
            self.log.info(f"generate: OK, tip {node.getblockcount()}")
        except Exception as e:
            self.log.info(f"generate error: {e}")
        self.log.info(f"final tip {node.getblockcount()}, bad spend in mempool: {txid1 in node.getrawmempool()}")


if __name__ == '__main__':
    L4NonstdMempoolActivation(__file__).main()
