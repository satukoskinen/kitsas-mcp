"""Check the synthetic fixture without starting Desktop or reading user settings."""
from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest

from create_example import create


class ExampleTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name) / "Esimerkki ää"
        create(self.directory)
        self.original = self.directory / "esimerkki.kitsas"
        self.copy = self.directory / "testikopio.kitsas"

    def test_opening_balance(self):
        with closing(sqlite3.connect(self.original.as_uri() + "?mode=ro", uri=True)) as db:
            settings = dict(db.execute("SELECT avain,arvo FROM Asetus"))
            self.assertEqual(settings["Nimi"], "Esimerkki Osuuskunta")
            self.assertEqual(int(settings["KpVersio"]), 24)
            self.assertEqual(settings["TilitPaatetty"], "2026-12-31")
            self.assertEqual(db.execute("SELECT alkaa,loppuu FROM Tilikausi ORDER BY alkaa DESC LIMIT 1").fetchone(),
                             ("2027-01-01", "2027-12-31"))
            self.assertEqual(db.execute("SELECT count(*) FROM Tosite").fetchone(), (1,))
            self.assertEqual(db.execute("SELECT tili,debetsnt,kreditsnt FROM Vienti ORDER BY rivi").fetchall(),
                             [(1910, 100000, 0), (2101, 0, 100000)])
            self.assertEqual(db.execute("SELECT count(*) FROM Tili WHERE numero=8560").fetchone(), (1,))
        pdf = (self.directory / "tiliote-2027-01.pdf").read_bytes()
        for value in (b"1 000,00 EUR", b"04.01.2027", b"-12,60 EUR", b"987,40 EUR"):
            self.assertIn(value, pdf)

    def test_copy_is_independent(self):
        before = self.original.read_bytes()
        self.assertFalse(self.original.samefile(self.copy))
        self.assertEqual(before, self.copy.read_bytes())
        with closing(sqlite3.connect(self.copy)) as db, db:
            db.execute("UPDATE Asetus SET arvo='Copy' WHERE avain='Nimi'")
        self.assertNotEqual(before, self.copy.read_bytes())
        self.assertEqual(before, self.original.read_bytes())

    def test_existing_directory_is_untouched(self):
        before = self.original.read_bytes()
        with self.assertRaises(FileExistsError):
            create(self.directory)
        self.assertEqual(before, self.original.read_bytes())


if __name__ == "__main__":
    unittest.main()
