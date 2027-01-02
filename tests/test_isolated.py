"""Verify disposable ledger copies against fixed, public synthetic expectations."""
from contextlib import closing
import hashlib
from pathlib import Path
import shutil
import sqlite3
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from create_example import create


STATEMENT_SHA256 = "151cda8b57511cc81b97fc2974fe516b465790be7b62165261a1e54c7c4da9ed"
EXPECTED_ENTRIES = [
    (1, 1, "2026-12-31", 1910, 100000, 0, "Tilinavaus"),
    (2, 1, "2026-12-31", 2101, 0, 100000, "Tilinavaus"),
]


def fingerprint(directory):
    return {path.relative_to(directory).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in directory.rglob("*") if path.is_file()}


def verify_copy(path):
    """Raise on changed balances, entries, attachment metadata or attachment bytes."""
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
            raise AssertionError("Database integrity differs")
        if db.execute("PRAGMA foreign_key_check").fetchall():
            raise AssertionError("Foreign keys differ")
        balances = db.execute("SELECT tili,sum(debetsnt-kreditsnt) FROM Vienti "
                              "GROUP BY tili ORDER BY tili").fetchall()
        if balances != [(1910, 100000), (2101, -100000)]:
            raise AssertionError("Balances differ")
        entries = db.execute("SELECT rivi,tosite,pvm,tili,debetsnt,kreditsnt,selite "
                             "FROM Vienti ORDER BY rivi").fetchall()
        if entries != EXPECTED_ENTRIES:
            raise AssertionError("Entries differ")
        attachments = [(name, voucher, kind, hashlib.sha256(data).hexdigest())
                       for name, voucher, kind, data in db.execute(
                           "SELECT nimi,tosite,tyyppi,data FROM Liite ORDER BY id")]
        if attachments != [("statement.pdf", 1, "application/pdf", STATEMENT_SHA256)]:
            raise AssertionError("Attachments differ")


class IsolatedLedgerTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.source = self.root / "synthetic source ää"
        create(self.source)
        self.reference = self.source / "esimerkki.kitsas"
        pdf = (self.source / "tiliote-2027-01.pdf").read_bytes()
        self.assertEqual(hashlib.sha256(pdf).hexdigest(), STATEMENT_SHA256)
        # Prepare a nonempty attachment expectation before freezing the source.
        with closing(sqlite3.connect(self.reference)) as db, db:
            db.execute("INSERT INTO Liite(nimi,tosite,tyyppi,data) VALUES (?,1,?,?)",
                       ("statement.pdf", "application/pdf", pdf))
        self.before = fingerprint(self.source)

    def copy_and_verify(self, name):
        path = self.root / name
        shutil.copyfile(self.reference, path)
        self.assertFalse(path.samefile(self.reference))
        verify_copy(path)
        return path

    def test_two_runs_leave_source_unchanged(self):
        results = []
        for index in range(2):
            path = self.copy_and_verify(f"run-{index}.kitsas")
            results.append(path.read_bytes())
            # A write to the disposable copy must never reach the source.
            with closing(sqlite3.connect(path)) as db, db:
                db.execute("UPDATE Asetus SET arvo='Disposable copy' WHERE avain='Nimi'")
            self.assertEqual(fingerprint(self.source), self.before)
        self.assertEqual(results[0], results[1])

    def test_deliberate_deviations_fail(self):
        changes = [
            ("balance", "UPDATE Vienti SET debetsnt=99999 WHERE rivi=1"),
            ("entry", "UPDATE Vienti SET selite='Changed' WHERE rivi=1"),
            ("extra entry", "INSERT INTO Vienti(rivi,tosite,pvm,tili,debetsnt,kreditsnt) "
             "VALUES (3,1,'2026-12-31',1910,0,0)"),
            ("attachment bytes", "UPDATE Liite SET data=X'00'"),
            ("attachment name", "UPDATE Liite SET nimi='changed.pdf'"),
            ("attachment link", "UPDATE Liite SET tosite=NULL"),
            ("missing attachment", "DELETE FROM Liite"),
        ]
        for index, (name, sql) in enumerate(changes):
            with self.subTest(change=name):
                path = self.copy_and_verify(f"changed-{index}.kitsas")
                with closing(sqlite3.connect(path)) as db, db:
                    db.execute(sql)
                with self.assertRaises(AssertionError):
                    verify_copy(path)
                self.assertEqual(fingerprint(self.source), self.before)


if __name__ == "__main__":
    unittest.main()
