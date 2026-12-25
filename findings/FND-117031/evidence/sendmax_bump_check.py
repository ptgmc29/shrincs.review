#!/usr/bin/env python3
"""Regtest check: sendall send_max and an unconfirmed output whose ancestor bump fee exceeds its value.

Run from a build of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a:
  python3 sendmax_bump_check.py --configfile=<build>/test/config.ini
(with <source>/test/functional on PYTHONPATH).
"""
from decimal import Decimal

from test_framework.test_framework import BitcoinTestFramework
from test_framework.util import assert_equal, assert_raises_rpc_error

SAT = Decimal("0.00000001")
SWEEP_RATE = 20       # sat/vB used for the sweep
PARENT_RATE = 1       # sat/vB paid by the large unconfirmed parent
N_FILLER = 620        # payment outputs that make the parent about 20 kvB


def sats(x):
    return int(Decimal(str(x)) / SAT)


class SendMaxBumpCheck(BitcoinTestFramework):
    def set_test_params(self):
        self.num_nodes = 1
        self.setup_clean_chain = True

    def skip_test_if_missing_module(self):
        self.skip_if_no_wallet()

    def sweep(self, w, dest, **opts):
        """Build (not broadcast) a sweep and return (n_inputs, recipient_sat, fee_sat, input outpoints)."""
        r = w.sendall(recipients=[dest], fee_rate=SWEEP_RATE, add_to_wallet=False, **opts)
        assert r["complete"]
        d = self.nodes[0].decoderawtransaction(r["hex"])
        ins = sorted((i["txid"], i["vout"]) for i in d["vin"])
        in_sat = 0
        for txid, n in ins:
            in_sat += sats(w.gettransaction(txid, verbose=True)["decoded"]["vout"][n]["value"])
        out_sat = sats(d["vout"][0]["value"])
        assert_equal(len(d["vout"]), 1)
        return len(ins), out_sat, in_sat - out_sat, ins, d["vsize"]

    def run_test(self):
        node = self.nodes[0]
        node.createwallet("sweep")
        w = node.get_wallet_rpc("sweep")
        d = node.get_wallet_rpc(self.default_wallet_name)
        self.generate(node, 110)

        # Two confirmed outputs in the sweep wallet: A stays, B funds the large parent.
        txa = d.sendtoaddress(w.getnewaddress(), Decimal("0.01"))
        txb = d.sendtoaddress(w.getnewaddress(), Decimal("0.07"))
        txc = d.sendtoaddress(w.getnewaddress(), Decimal("0.001"))
        self.generate(node, 1)
        utxos = {u["txid"]: u for u in w.listunspent()}
        a, b, c = utxos[txa], utxos[txb], utxos[txc]
        # C (100,000 sat) is kept locked except in step 3.
        w.lockunspent(False, [{"txid": c["txid"], "vout": c["vout"]}])

        # Large parent: spends B only, pays N_FILLER outputs to the other wallet, 2,000 sat and
        # 1,000 sat back to the sweep wallet, remainder to the other wallet. No change output.
        own_2000 = w.getnewaddress()
        own_1000 = w.getnewaddress()
        recipients = [{own_2000: Decimal("0.00002000")}, {own_1000: Decimal("0.00001000")}]
        recipients += [{d.getnewaddress(): Decimal("0.00010000")} for _ in range(N_FILLER)]
        recipients.append(d.getnewaddress())
        parent = w.sendall(recipients=recipients, fee_rate=PARENT_RATE,
                           inputs=[{"txid": b["txid"], "vout": b["vout"]}])
        assert parent["complete"]
        ptxid = parent["txid"]
        pentry = node.getmempoolentry(ptxid)
        p_vsize, p_fee = pentry["vsize"], sats(pentry["fees"]["base"])
        bump = SWEEP_RATE * p_vsize - p_fee
        self.log.info(f"parent {ptxid[:16]}: vsize {p_vsize} vB, fee {p_fee} sat ({p_fee / p_vsize:.3f} sat/vB)")
        self.log.info(f"fee needed to lift the parent to {SWEEP_RATE} sat/vB: {bump} sat")

        unspent = sorted((sats(u["amount"]), u["confirmations"], u["safe"], u["txid"], u["vout"]) for u in w.listunspent(0))
        for amt, conf, safe, txid, n in unspent:
            self.log.info(f"wallet output {txid[:16]}:{n} value {amt} sat confirmations {conf} safe {safe}")
        assert_equal([(u[0], u[1]) for u in unspent], [(1000, 0), (2000, 0), (1000000, 1)])
        out2000 = next((u[3], u[4]) for u in unspent if u[0] == 2000)
        out1000 = next((u[3], u[4]) for u in unspent if u[0] == 1000)
        dest = d.getnewaddress()

        # 1. send_max sweep with the unconfirmed outputs present.
        n1, rcv1, fee1, ins1, vs1 = self.sweep(w, dest, send_max=True)
        self.log.info(f"[1] send_max, unconfirmed present : inputs {n1}, vsize {vs1}, recipient {rcv1} sat, fee {fee1} sat")
        assert out2000 in ins1, "2,000 sat unconfirmed output is selected"
        assert out1000 not in ins1, "1,000 sat output is dropped by the input-fee comparison"

        # 2. Control: send_max sweep restricted to confirmed outputs (minconf=1).
        n2, rcv2, fee2, ins2, vs2 = self.sweep(w, dest, send_max=True, minconf=1)
        self.log.info(f"[2] send_max, minconf=1 (control) : inputs {n2}, vsize {vs2}, recipient {rcv2} sat, fee {fee2} sat")
        assert_equal(ins2, [(a["txid"], a["vout"])])

        self.log.info(f"    recipient difference [2]-[1] : {rcv2 - rcv1} sat (the unconfirmed output is worth 2000 sat)")
        self.log.info(f"    fee difference [1]-[2]       : {fee1 - fee2} sat = bump {bump} + added input {(vs1 - vs2) * SWEEP_RATE}")
        assert rcv1 < rcv2
        assert_equal(fee1 - fee2, bump + (vs1 - vs2) * SWEEP_RATE)

        # 3. Confirmed funds smaller than the bump fee: lock A, unlock C (100,000 sat).
        #    send_max fails as a whole, while the same sweep limited to confirmed outputs succeeds.
        w.lockunspent(False, [{"txid": a["txid"], "vout": a["vout"]}])
        w.lockunspent(True, [{"txid": c["txid"], "vout": c["vout"]}])
        assert_raises_rpc_error(-6, "Total value of UTXO pool too low to pay for transaction, try using lower feerate.",
                                w.sendall, recipients=[dest], fee_rate=SWEEP_RATE, send_max=True, add_to_wallet=False)
        self.log.info("[3] send_max with a 100000 sat confirmed output instead of the 1000000 sat one: "
                      "error -6 'Total value of UTXO pool too low to pay for transaction, try using lower feerate.'")
        n3, rcv3, fee3, ins3, vs3 = self.sweep(w, dest, send_max=True, minconf=1)
        self.log.info(f"    control, same wallet with minconf=1: inputs {n3}, recipient {rcv3} sat, fee {fee3} sat")
        assert_equal(ins3, [(c["txid"], c["vout"])])
        w.lockunspent(True, [{"txid": a["txid"], "vout": a["vout"]}])
        w.lockunspent(False, [{"txid": c["txid"], "vout": c["vout"]}])

        # 4. Broadcast the send_max sweep and read the mempool view of it.
        r = w.sendall(recipients=[dest], fee_rate=SWEEP_RATE, send_max=True)
        assert r["complete"]
        centry = node.getmempoolentry(r["txid"])
        c_vsize, c_fee = centry["vsize"], sats(centry["fees"]["base"])
        self.log.info(f"[4] broadcast sweep {r['txid'][:16]}: vsize {c_vsize} vB, fee {c_fee} sat = {c_fee / c_vsize:.1f} sat/vB on its own, "
                      f"ancestor count {centry['ancestorcount']}, package rate {(c_fee + p_fee) / (c_vsize + p_vsize):.2f} sat/vB")
        assert_equal(c_fee, fee1)
        left = sorted(sats(u["amount"]) for u in w.listunspent(0))
        self.log.info(f"    unlocked outputs left in the wallet after the sweep: {left} sat")
        assert_equal(left, [1000])

        # 5. Control: once the parent is confirmed the same kind of output costs only its own input fee.
        self.generate(node, 1)
        self.log.info(f"[5] after one block the parent has {w.gettransaction(ptxid)['confirmations']} confirmation(s)")
        self.log.info(f"RESULT: with send_max the recipient received {rcv1} sat; sweeping the confirmed output alone gives {rcv2} sat; "
                      f"keeping the 2000 sat unconfirmed output cost {rcv2 - rcv1} sat")


if __name__ == "__main__":
    SendMaxBumpCheck(__file__).main()
