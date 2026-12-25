#!/usr/bin/env python3
"""Two wallet checks on shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a (regtest).

  L  lockunspent: a temporary lock that is made persistent, then unlocked, then the wallet is reloaded
  E  exportwatchonlywallet: what the exported wallet holds for an unused(KEY) descriptor and for a
     non-ranged internal descriptor

Run: python3 wallet_checks.py --configfile=<build>/test/config.ini   (with <source>/test/functional on PYTHONPATH)
"""
import os

from test_framework.authproxy import JSONRPCException
from test_framework.descriptors import descsum_create
from test_framework.test_framework import BitcoinTestFramework
from test_framework.util import assert_equal


class WalletChecks(BitcoinTestFramework):
    def set_test_params(self):
        self.num_nodes = 1
        self.setup_clean_chain = True
        self.fails = 0

    def skip_test_if_missing_module(self):
        self.skip_if_no_wallet()

    def out(self, ok, text):
        self.log.info(("ok   " if ok else "FAIL ") + text)
        if not ok:
            self.fails += 1

    def rpc_err(self, fn, *args, **kw):
        try:
            return True, fn(*args, **kw)
        except JSONRPCException as e:
            return False, e.error["message"]

    # ------------------------------------------------------------------ L
    def part_l(self):
        node = self.nodes[0]
        self.log.info("== L. lockunspent: temporary lock, made persistent, unlocked, wallet reloaded")
        node.createwallet("locks")
        w = node.get_wallet_rpc("locks")
        addr = w.getnewaddress()
        self.generatetoaddress(node, 4, addr)
        self.generate(node, 100)
        utxos = sorted(w.listunspent(), key=lambda u: (u["txid"], u["vout"]))[:4]
        op = [{"txid": u["txid"], "vout": u["vout"]} for u in utxos]

        def locked():
            return sorted((x["txid"], x["vout"]) for x in w.listlockunspent())

        def reload():
            node.unloadwallet("locks")
            node.loadwallet("locks")

        key = lambda o: (o["txid"], o["vout"])
        # control 1: persistent lock, unlocked, reloaded
        w.lockunspent(False, [op[0]], True)
        w.lockunspent(True, [op[0]])
        # control 2: temporary lock, reloaded while locked
        w.lockunspent(False, [op[1]])
        # the path of the question: temporary, then persistent, then unlocked
        w.lockunspent(False, [op[2]])
        r_up = w.lockunspent(False, [op[2]], True)
        mid = locked()
        w.lockunspent(True, [op[2]])
        # the same, unlocked with the unlock-all form later
        w.lockunspent(False, [op[3]])
        w.lockunspent(False, [op[3]], True)
        before = locked()
        self.log.info(f"   upgrade call returned {r_up}; locked after the upgrade includes the coin: {key(op[2]) in mid}")
        self.log.info(f"   before reload, locked coins: {len(before)} (the temporary one and the one still locked)")
        self.out(key(op[2]) not in before and key(op[0]) not in before, "after the explicit unlock the coin is not listed as locked")
        w.lockunspent(True)                               # unlock all: coin 3 and coin 1
        self.out(locked() == [], "after unlock-all nothing is listed as locked")
        bal_before = w.getbalances()["mine"]["trusted"]
        reload()
        w = node.get_wallet_rpc("locks")
        after = locked()
        self.log.info(f"   after unloadwallet and loadwallet, locked coins: {len(after)}")
        self.out(key(op[0]) not in after, "control: a coin locked persistently from the start and then unlocked stays unlocked")
        self.out(key(op[1]) not in after, "control: a temporary lock does not survive the reload")
        z2, z3 = key(op[2]) in after, key(op[3]) in after
        self.log.info(f"   temporary, made persistent, unlocked by outpoint: locked again after reload: {z2}")
        self.log.info(f"   temporary, made persistent, unlocked by unlock-all: locked again after reload: {z3}")
        # effect on spending
        if z2 or z3:
            n_avail = len(w.listunspent())
            ok_send, res = self.rpc_err(w.sendall, recipients=[w.getnewaddress()], inputs=[op[2]])
            self.log.info(f"   sendall naming the coin as input: {'ok' if ok_send else res}")
            fund_ok, fres = self.rpc_err(w.walletcreatefundedpsbt, [], [{w.getnewaddress(): float(sum(u['amount'] for u in utxos)) - 0.001}])
            self.log.info(f"   funding a payment that needs all four coins: {'ok' if fund_ok else fres}")
            # restart the node as well
            self.restart_node(0)
            node.loadwallet("locks") if "locks" not in node.listwallets() else None
            w = node.get_wallet_rpc("locks")
            again = locked()
            self.log.info(f"   after a node restart, locked coins: {len(again)}")
            # the way out: unlock again after the reload
            w.lockunspent(True, [o for o in (op[2], op[3]) if key(o) in again])
            reload()
            w = node.get_wallet_rpc("locks")
            self.log.info(f"   after unlocking once more and reloading, locked coins: {len(locked())}")
            self.out(locked() == [], "a second unlock after the reload clears the stored lock")
        self.log.info(f"   RESULT L: zombie lock by outpoint {z2}, by unlock-all {z3}")
        return z2, z3

    # ------------------------------------------------------------------ E
    def part_e(self):
        node = self.nodes[0]
        self.log.info("== E. exportwatchonlywallet")
        node.createwallet("src")
        w = node.get_wallet_rpc("src")
        ok, r = self.rpc_err(w.addhdkey)
        self.log.info(f"   addhdkey: {'ok ' + str(r) if ok else r}")
        descs = w.listdescriptors()["descriptors"]
        unused = [d["desc"] for d in descs if d["desc"].startswith("unused(")]
        self.log.info(f"   source wallet descriptors: {len(descs)}, of which unused(): {len(unused)}")
        # a non-ranged internal descriptor with its private key
        priv = "cVpF924EspNh8KjYsfhgY96mmxvT6DgdWiTYMtMjuM74hJaU5psW"
        d_int = descsum_create(f"wpkh({priv})")
        res = w.importdescriptors([{"desc": d_int, "timestamp": "now", "internal": True}])
        self.log.info(f"   importdescriptors non-ranged internal: {res}")
        d_ext_priv = "cTdGmKFWpbvpKQ7ejrdzqYT2hhjyb3GPHnLAK7wdi5Em67YLwSm9"
        res2 = w.importdescriptors([{"desc": descsum_create(f"wpkh({d_ext_priv})"), "timestamp": "now", "label": "ext"}])
        int_addr = node.deriveaddresses(node.getdescriptorinfo(d_int)["descriptor"])[0]
        ext_addr = node.deriveaddresses(node.getdescriptorinfo(descsum_create(f"wpkh({d_ext_priv})"))["descriptor"])[0]
        for name, a_ in (("internal", int_addr), ("external (control)", ext_addr)):
            ai = w.getaddressinfo(a_)
            self.log.info(f"   source wallet, {name} non-ranged descriptor's address: ismine {ai.get('ismine')}, ischange {ai.get('ischange')}, labels {ai.get('labels')}")
        src_change = w.getaddressinfo(int_addr).get("ischange")
        dest = os.path.join(node.datadir_path, "exported_watchonly")
        ok, r = self.rpc_err(w.exportwatchonlywallet, dest)
        self.log.info(f"   exportwatchonlywallet: {'ok ' + str(r) if ok else r}")
        if not ok:
            return None
        ok, r = self.rpc_err(node.restorewallet, "wo", r.get("exported_file", dest) if isinstance(r, dict) else dest)
        self.log.info(f"   restorewallet of the exported file: {'ok' if ok else r}")
        if not ok:
            return None
        wo = node.get_wallet_rpc("wo")
        info = wo.getwalletinfo()
        wd = wo.listdescriptors()["descriptors"]
        wo_unused = [d["desc"] for d in wd if d["desc"].startswith("unused(")]
        self.log.info(f"   exported wallet: private_keys_enabled {info['private_keys_enabled']}; descriptors {len(wd)}, of which unused(): {len(wo_unused)}")
        for d in wo_unused:
            self.log.info(f"     {d[:60]}...")
        # control: importing an unused() descriptor into a wallet without private keys is refused
        if unused or wo_unused:
            sample = (wo_unused or unused)[0]
            node.createwallet("wo2", disable_private_keys=True)
            ok2, r2 = self.rpc_err(node.get_wallet_rpc("wo2").importdescriptors, [{"desc": sample, "timestamp": "now"}])
            self.log.info(f"   control, importdescriptors of that unused() descriptor into another wallet without private keys: {r2}")
        res = {"unused_in_export": len(wo_unused)}
        by_label = wo.getaddressesbylabel("") if "" in wo.listlabels() else {}
        for name, a_ in (("internal", int_addr), ("external (control)", ext_addr)):
            ai = wo.getaddressinfo(a_)
            self.log.info(f"   exported wallet, {name} non-ranged descriptor's address: ismine {ai.get('ismine')}, ischange {ai.get('ischange')}, labels {ai.get('labels')}; "
                          f"under the empty label: {a_ in by_label} {by_label.get(a_, '')}")
        res["source_ischange"] = src_change
        res["export_ischange"] = wo.getaddressinfo(int_addr).get("ischange")
        res["internal_addr_in_receive_book"] = int_addr in by_label
        res["ext_label_kept"] = wo.getaddressinfo(ext_addr).get("labels")
        # does it matter: an incoming payment to that address, seen by both wallets
        txid = self.nodes[0].get_wallet_rpc("locks").sendtoaddress(int_addr, 0.5)
        self.generate(node, 1)
        for name, ww in (("source", w), ("exported", wo)):
            lst = [t for t in ww.listtransactions("*", 50) if t["txid"] == txid]
            rec = ww.listreceivedbyaddress(0, True)
            self.log.info(f"   {name} wallet: listtransactions entries for a payment to that address: {[(t['category'], t.get('label')) for t in lst]}; "
                          f"address in listreceivedbyaddress: {any(r['address'] == int_addr for r in rec)}")
        self.log.info(f"   RESULT E: {res}")
        return res

    def run_test(self):
        z = self.part_l()
        e = self.part_e()
        self.log.info(f"SUMMARY: L zombie locks {z}; E {e}; failed control checks {self.fails}")
        assert_equal(self.fails, 0)


if __name__ == "__main__":
    WalletChecks(__file__).main()
