#!/usr/bin/env python3
# Written for shrincs.review TASK-147821 (MIT). Not part of the pinned tree.
"""Relay boundary of witness items in a leaf of version 0xc2 under a P2MR output.

policy.h sets MAX_STANDARD_TAPSCRIPT_C2_STACK_ITEM_SIZE to 5778 and policy.cpp
applies it to Taproot and P2MR spends alike. feature_tapscript_c2.py checks
5778 (relayed) and 5779 (not relayed) on a Taproot output only. This test makes
the same checks on a P2MR output, and also 6000 bytes at relay, plus 5779 and
6000 bytes in a block (consensus takes up to 6000).
"""

from feature_p2mr import Tree, AMOUNT, FEE
from test_framework.blocktools import add_witness_commitment, create_block, create_coinbase
from test_framework.messages import COutPoint, CTransaction, CTxIn, CTxInWitness, CTxOut
from test_framework.script import CScript, LEAF_VERSION_TAPSCRIPT_C2, OP_1, OP_DROP
from test_framework.test_framework import BitcoinTestFramework
from test_framework.util import assert_equal
from test_framework.wallet import MiniWallet


class P2MRRelayBoundaryTest(BitcoinTestFramework):
    def set_test_params(self):
        self.num_nodes = 1
        self.setup_clean_chain = True

    def run_test(self):
        node = self.nodes[0]
        self.wallet = MiniWallet(node)
        self.generate(self.wallet, 101)
        tree = Tree([("c2_drop", CScript([OP_DROP, OP_1]), LEAF_VERSION_TAPSCRIPT_C2)])
        utxos = []
        for _ in range(6):
            res = self.wallet.send_to(from_node=node, scriptPubKey=tree.spk, amount=AMOUNT)
            utxos.append((COutPoint(int(res["txid"], 16), res["sent_vout"]), CTxOut(AMOUNT, tree.spk)))
        self.generate(node, 1)
        utxos = iter(utxos)

        def spend(size):
            utxo = next(utxos)
            tx = CTransaction()
            tx.vin = [CTxIn(utxo[0])]
            tx.vout = [CTxOut(utxo[1].nValue - FEE, self.wallet.get_output_script())]
            tx.wit.vtxinwit = [CTxInWitness()]
            tx.wit.vtxinwit[0].scriptWitness.stack = [b"\x07" * size, bytes(tree.leaves["c2_drop"][1]),
                                                      tree.control("c2_drop")]
            return tx

        results = {}
        for size in (5778, 5779, 6000):
            res = node.testmempoolaccept([spend(size).serialize().hex()])[0]
            results[size] = (res["allowed"], res.get("reject-reason"))
            self.log.info(f"RELAY P2MR 0xc2 item of {size} bytes: allowed={res['allowed']} reason={res.get('reject-reason')}")
        for size in (5779, 6000):
            tip = node.getbestblockhash()
            height = node.getblockcount() + 1
            block = create_block(int(tip, 16), create_coinbase(height), ntime=node.getblock(tip)["time"] + 1,
                                 txlist=[spend(size)])
            add_witness_commitment(block)
            block.solve()
            res = node.submitblock(block.serialize().hex())
            self.log.info(f"BLOCK P2MR 0xc2 item of {size} bytes: submitblock={res}")
            assert_equal(res, None)
            assert_equal(node.getbestblockhash(), block.hash_hex)

        assert results[5778][0], results
        assert not results[5779][0] and results[5779][1] == "bad-witness-nonstandard", results
        assert not results[6000][0] and results[6000][1] == "bad-witness-nonstandard", results


if __name__ == "__main__":
    P2MRRelayBoundaryTest(__file__).main()
