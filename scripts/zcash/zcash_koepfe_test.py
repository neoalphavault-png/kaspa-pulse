#!/usr/bin/env python3
"""zcash_koepfe_test.py - Testfaelle fuer zcash_koepfe.py ohne Netz.

Ein nachgebautes P2P-Netz liefert eine gueltige Kette. Gepruefte Faelle:

1. Der Fehler der roten Tageslaeufe im Dezember 2026: Von vielen Adressen
   nehmen nur drei Peers eine Verbindung an, und jeder lehnt einen zweiten
   Handschlag ab. Bis 22.12.2026 wurden die Verbindungen aus der Runde fuer
   die Zielhoehe geschlossen und neu geoeffnet, der Lauf endete mit "kein
   peer mehr erreichbar". Jetzt muss der Abruf gelingen.
2. Keine Peers: Exit 75 (wiederholen erlaubt).
3. Kette bricht, Arbeitsnachweis fehlt, Checkpoint passt nicht: Exit 65.
4. Ein offener Peer, der in der Zwischenzeit getrennt hat, wird uebersprungen.

    python3 scripts/zcash/zcash_koepfe_test.py
"""
import gzip
import hashlib
import json
import os
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zcash_koepfe as Z  # noqa: E402

LEICHT = 0x2100FFFF   # Ziel ueber jedem Hash: jeder Kopf hat genug Arbeit
SCHWER = 0x03000001   # Ziel 1: kein Hash erreicht es
START = 100


def sha256d(b):
    return hashlib.sha256(hashlib.sha256(b).digest()).digest()


def kopf(prev, zeit, bits=LEICHT, nonce=0):
    return (struct.pack("<i", 4) + prev + b"\0" * 64 + struct.pack("<II", zeit, bits)
            + nonce.to_bytes(32, "little") + b"\0")


def kette(n, bruch_bei=None, schwer_bei=None):
    """Kopf START (Checkpoint) und n Koepfe darueber. Liefert (koepfe, hash je hoehe)."""
    k0 = kopf(b"\0" * 32, 1_000_000)
    roh, hashes = {START: k0}, {START: sha256d(k0)}
    for h in range(START + 1, START + n + 1):
        prev = hashes[h - 1] if h != bruch_bei else b"\x11" * 32
        r = kopf(prev, 1_000_000 + 25 * (h - START), SCHWER if h == schwer_bei else LEICHT)
        roh[h], hashes[h] = r, sha256d(r)
    return roh, hashes


class Netz:
    """Nachgebautes Netz. gut: Adressen, die einen Handschlag annehmen.
    einmal: Adressen, die einen zweiten Handschlag ablehnen (wie im Dezember)."""

    def __init__(self, roh, hashes, gut, einmal=True, getrennt=()):
        self.roh, self.hashes = roh, hashes
        self.spitze = max(roh)
        self.gut, self.einmal, self.getrennt = set(gut), einmal, set(getrennt)
        self.handschlaege = {}
        self.index = {x: h for h, x in hashes.items()}

    def peer_klasse(self):
        netz = self

        class FakePeer:
            def __init__(self, addr, timeout=12):
                self.addr, self.agent, self.version, self.hoehe = addr, "?", 0, 0
                self.gesehen, self.zu_ist = [], False

            def handschlag(self):
                n = netz.handschlaege.get(self.addr, 0)
                if self.addr not in netz.gut or (netz.einmal and n >= 1):
                    raise ConnectionError("peer hat getrennt")
                netz.handschlaege[self.addr] = n + 1
                self.agent, self.version, self.hoehe = "/Zebra:8.0.1/", Z.PROTOKOLL, netz.spitze

            def koepfe(self, locator, warten=60):
                if isinstance(locator, bytes):
                    locator = [locator]
                for x in locator:
                    if x in netz.index:
                        h = netz.index[x]
                        return [netz.roh[i] for i in range(h + 1, min(h + 161, netz.spitze + 1))]
                return []

            def pflegen(self):
                return not self.zu_ist and self.addr not in netz.getrennt

            def zu(self):
                self.zu_ist = True

        return FakePeer


class Test(unittest.TestCase):
    def lauf(self, netz, adressen, cps=None):
        alt = (Z.Peer, Z.peers_finden, Z.checkpoints_laden)
        Z.Peer = netz.peer_klasse()
        Z.peers_finden = lambda: list(adressen)
        Z.checkpoints_laden = lambda: cps or {START: netz.hashes[START][::-1].hex()}
        try:
            with tempfile.TemporaryDirectory() as d:
                aus, meta = os.path.join(d, "k.csv.gz"), os.path.join(d, "m.json")
                try:
                    Z.main(["--netz", "testnet", "--ab", str(START + 1), "--vorlauf", "0", "--gegenproben", "1",
                            "--aus", aus, "--meta", meta])
                except SystemExit as e:
                    return e.code, None, None
                with gzip.open(aus, "rt") as f:
                    zeilen = f.read().splitlines()
                with open(meta) as f:
                    m = json.load(f)
                return 0, zeilen, m
        finally:
            Z.Peer, Z.peers_finden, Z.checkpoints_laden = alt

    def test_dezember_zweiter_handschlag_abgelehnt(self):
        roh, hashes = kette(1000)
        adressen = [(f"10.0.0.{i}", 8233) for i in range(45)]
        netz = Netz(roh, hashes, gut=adressen[5:8], einmal=True)
        code, zeilen, meta = self.lauf(netz, adressen)
        self.assertEqual(code, 0)
        self.assertEqual(meta["spitze_hoehe"], START + 1000)
        self.assertEqual(len(zeilen), 1 + 1000)  # kopfzeile + koepfe ab START+1
        self.assertTrue(all(n == 1 for n in netz.handschlaege.values()), "kein zweiter handschlag")
        self.assertEqual(len(meta["gegenproben"]), 1)
        self.assertEqual(meta["gegenproben"][0]["gleich"], meta["gegenproben"][0]["verglichen"])

    def test_offener_peer_getrennt_wird_uebersprungen(self):
        roh, hashes = kette(500)
        adressen = [(f"10.0.1.{i}", 8233) for i in range(10)]
        netz = Netz(roh, hashes, gut=adressen[:3], einmal=True, getrennt=[adressen[0]])
        code, _, meta = self.lauf(netz, adressen)
        self.assertEqual(code, 0)
        self.assertEqual(meta["spitze_hoehe"], START + 500)

    def test_keine_peers_exit_75(self):
        roh, hashes = kette(100)
        adressen = [(f"10.0.2.{i}", 8233) for i in range(10)]
        code, _, _ = self.lauf(Netz(roh, hashes, gut=[]), adressen)
        self.assertEqual(code, Z.EXIT_PEERS)
        code, _, _ = self.lauf(Netz(roh, hashes, gut=[]), [])
        self.assertEqual(code, Z.EXIT_PEERS)

    def test_kette_bricht_exit_65(self):
        roh, hashes = kette(300, bruch_bei=START + 200)
        adressen = [(f"10.0.3.{i}", 8233) for i in range(5)]
        code, _, _ = self.lauf(Netz(roh, hashes, gut=adressen, einmal=False), adressen)
        self.assertEqual(code, Z.EXIT_KETTE)

    def test_arbeitsnachweis_fehlt_exit_65(self):
        roh, hashes = kette(300, schwer_bei=START + 150)
        adressen = [(f"10.0.4.{i}", 8233) for i in range(5)]
        code, _, _ = self.lauf(Netz(roh, hashes, gut=adressen, einmal=False), adressen)
        self.assertEqual(code, Z.EXIT_KETTE)

    def test_checkpoint_passt_nicht_exit_65(self):
        roh, hashes = kette(300)
        adressen = [(f"10.0.5.{i}", 8233) for i in range(5)]
        cps = {START: hashes[START][::-1].hex(), START + 250: "00" * 32}
        code, _, _ = self.lauf(Netz(roh, hashes, gut=adressen, einmal=False), adressen, cps=cps)
        self.assertEqual(code, Z.EXIT_KETTE)


if __name__ == "__main__":
    unittest.main(verbosity=1)
