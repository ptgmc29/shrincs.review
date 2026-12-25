#!/usr/bin/env python3
"""Regtest check: sendall send_max when the unconfirmed parent is a SHRINCS-signed P2MR spend.

A watch-only wallet tracks one P2MR address (descriptor addr(...)) and a wpkh key chain. The P2MR
coins are signed outside the node with the test-only SHRINCS signer of the functional test
framework. Each parent spends one P2MR coin at 1 sat/vB and returns 2,000 sat to the wallet.

The lines that build and sign the P2MR spend follow contrib/p2mr/demo.py of shrincsnet/bitcoin-dev
(MIT licence, Copyright (c) 2026-present The Bitcoin Core developers).

Run from a build of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a:
  python3 sendmax_shrincs_parent_check.py --configfile=<build>/test/config.ini
(with <source>/test/functional on PYTHONPATH).
"""
from decimal import Decimal

from test_framework.messages import COutPoint, CTransaction, CTxIn, CTxInWitness, CTxOut
from test_framework.p2mr import (
    KEY_TYPE_SHRINCS,
    LEAF_VERSION_PQC,
    ShrincsKey,
    p2mr_construct,
    p2mr_control_block,
    p2mr_sighash,
    pqc_shrincs_pubkey,
    sign_pqc_shrincs,
)
from test_framework.script import CScript, OP_CHECKSIG, SIGHASH_ALL
from test_framework.test_framework import BitcoinTestFramework
from test_framework.util import assert_equal

SAT = Decimal("0.00000001")
SWEEP_RATE = 20
P2MR_COIN = 100_000
KEPT = 2_000


def sats(x):
    return int(Decimal(str(x)) / SAT)


class SendMaxShrincsParentCheck(BitcoinTestFramework):
    def set_test_params(self):
        self.num_nodes = 1
        self.setup_clean_chain = True
        self.extra_args = [["-testactivationheight=p2mr@120", "-acceptnonstdtxn=0"]]
        self.rpc_timeout = 600

    def skip_test_if_missing_module(self):
        self.skip_if_no_wallet()

    def sweep(self, w, dest, **opts):
        r = w.sendall(recipients=[dest], fee_rate=SWEEP_RATE, psbt=True, **opts)
        d = self.nodes[0].decodepsbt(r["psbt"])
        assert not r["complete"]  # watch-only wallet: the PSBT goes to the outside signers
        ins = sorted((i["previous_txid"], i["previous_vout"]) for i in d["inputs"])
        assert_equal(len(d["outputs"]), 1)
        return ins, sats(d["outputs"][0]["amount"]), sats(d["fee"])

    def run_test(self):
        node = self.nodes[0]
        d = node.get_wallet_rpc(self.default_wallet_name)
        self.generate(node, 130)
        assert node.getp2mrtripwireinfo()["active"]

        # Outside signer: one P2MR tree with two SHRINCS leaves.
        key_a = ShrincsKey(b"sendmax check a", depth=16)
        key_b = ShrincsKey(b"sendmax check b", depth=16)
        tree = p2mr_construct([
            ("a", CScript([pqc_shrincs_pubkey(key_a), OP_CHECKSIG]), LEAF_VERSION_PQC),
            ("b", CScript([pqc_shrincs_pubkey(key_b), OP_CHECKSIG]), LEAF_VERSION_PQC),
        ])
        p2mr_addr = node.decodescript(tree.scriptPubKey.hex())["address"]

        # Watch-only wallet: a wpkh chain (keys held in another wallet) and the P2MR address.
        node.createwallet("keys")
        keys = node.get_wallet_rpc("keys")
        wpkh = next(x["desc"] for x in keys.listdescriptors()["descriptors"] if x["desc"].startswith("wpkh(") and not x["internal"])
        node.createwallet(wallet_name="watch", disable_private_keys=True, blank=True)
        w = node.get_wallet_rpc("watch")
        res = w.importdescriptors([
            {"desc": wpkh, "active": True, "internal": False, "range": [0, 20], "timestamp": "now"},
            {"desc": node.getdescriptorinfo(f"addr({p2mr_addr})")["descriptor"], "timestamp": "now"},
        ])
        assert all(x["success"] for x in res), res

        txa = d.sendtoaddress(w.getnewaddress(), Decimal("0.01"))
        fund = [d.sendtoaddress(p2mr_addr, P2MR_COIN * SAT) for _ in range(2)]
        self.generate(node, 1)
        conf = {(u["txid"], u["vout"]): u for u in w.listunspent()}
        a = next(k for k, u in conf.items() if u["txid"] == txa)
        p2mr_coins = sorted(k for k, u in conf.items() if u["txid"] in fund)
        assert_equal(len(p2mr_coins), 2)
        self.log.info(f"watch-only wallet lists {len(conf)} confirmed outputs: one wpkh output of 1000000 sat and two P2MR outputs of {P2MR_COIN} sat")

        outside = bytes.fromhex(d.getaddressinfo(d.getnewaddress())["scriptPubKey"])
        dest = d.getnewaddress()
        spent = CTxOut(P2MR_COIN, tree.scriptPubKey)

        def shrincs_parent(coin, leaf_name, key, stateless):
            """Spend one P2MR coin: KEPT sat to the wallet, the rest outside, fee 1 sat/vB."""
            own = bytes.fromhex(w.getaddressinfo(w.getnewaddress())["scriptPubKey"])
            leaf = tree.leaves[leaf_name]

            def build(fee):
                tx = CTransaction()
                tx.version = 2
                tx.vin = [CTxIn(COutPoint(int(coin[0], 16), coin[1]), nSequence=0xfffffffd)]
                tx.vout = [CTxOut(KEPT, own), CTxOut(P2MR_COIN - KEPT - fee, outside)]
                sig = sign_pqc_shrincs(key, p2mr_sighash(tx, [spent], SIGHASH_ALL, 0, leaf, key_version=KEY_TYPE_SHRINCS), SIGHASH_ALL, stateless=stateless)
                tx.wit.vtxinwit = [CTxInWitness()]
                tx.wit.vtxinwit[0].scriptWitness.stack = [sig, bytes(leaf.script), p2mr_control_block(leaf)]
                return tx, len(sig)

            state = key.counter
            tx, _ = build(0)       # trial signature, only to learn the size
            key.counter = state    # the trial is discarded, so the signer state is put back
            tx, siglen = build(tx.get_vsize())
            txid = node.sendrawtransaction(tx.serialize().hex())
            e = node.getmempoolentry(txid)
            return txid, siglen, e["vsize"], sats(e["fees"]["base"])

        for label, coin, leaf_name, key, stateless in (("stateful", p2mr_coins[0], "a", key_a, False),
                                                       ("stateless", p2mr_coins[1], "b", key_b, True)):
            ptxid, siglen, p_vsize, p_fee = shrincs_parent(coin, leaf_name, key, stateless)
            bump = SWEEP_RATE * p_vsize - p_fee
            u = next(x for x in w.listunspent(0) if x["txid"] == ptxid)
            self.log.info(f"[{label}] SHRINCS parent {ptxid[:16]}: signature {siglen} bytes, vsize {p_vsize} vB, fee {p_fee} sat; "
                          f"wallet output {sats(u['amount'])} sat, confirmations {u['confirmations']}, safe {u['safe']}")
            self.log.info(f"[{label}] fee needed to lift the parent to {SWEEP_RATE} sat/vB: {bump} sat")
            ins1, rcv1, fee1 = self.sweep(w, dest, send_max=True)
            ins2, rcv2, fee2 = self.sweep(w, dest, send_max=True, minconf=1)
            self.log.info(f"[{label}] send_max                    : inputs {len(ins1)}, recipient {rcv1} sat, fee {fee1} sat")
            self.log.info(f"[{label}] send_max, minconf=1 (control): inputs {len(ins2)}, recipient {rcv2} sat, fee {fee2} sat")
            self.log.info(f"[{label}] recipient difference {rcv2 - rcv1} sat for a {KEPT} sat output; fee difference {fee1 - fee2} sat")
            assert (ptxid, u["vout"]) in ins1
            assert (ptxid, u["vout"]) not in ins2
            assert a in ins1 and a in ins2
            assert rcv1 < rcv2
            self.generate(node, 1)
            assert_equal(w.gettransaction(ptxid)["confirmations"], 1)
            ins3, rcv3, fee3 = self.sweep(w, dest, send_max=True)
            self.log.info(f"[{label}] after the parent confirms   : inputs {len(ins3)}, recipient {rcv3} sat, fee {fee3} sat")
            assert rcv3 > rcv2


if __name__ == "__main__":
    SendMaxShrincsParentCheck(__file__).main()
