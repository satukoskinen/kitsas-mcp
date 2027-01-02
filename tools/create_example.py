"""Generate a synthetic Kitsas ledger in a fresh directory, without opening any existing bookkeeping."""
import argparse
import json
from pathlib import Path
import shutil
import sqlite3


ROOT = Path(__file__).resolve().parents[1] / "kitsas"


def single_page_pdf(stream):
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
        b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream",
    ]
    result = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for index, obj in enumerate(objects, 1):
        offsets.append(len(result))
        result.extend(f"{index} 0 obj\n".encode() + obj + b"\nendobj\n")
    start = len(result)
    result.extend(b"xref\n0 6\n0000000000 65535 f \n")
    for offset in offsets[1:]:
        result.extend(f"{offset:010d} 00000 n \n".encode())
    result.extend(f"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n".encode())
    return bytes(result)


def populate(db):
    chart = json.loads((ROOT / "tilikartat/yritys.kitsaskartta").read_text(encoding="utf-8"))
    db.execute("PRAGMA foreign_keys=ON")
    db.executescript((ROOT / "sqlite/luo.sql").read_text(encoding="utf-8"))
    settings = chart["asetukset"]
    settings.update(Nimi="Esimerkki Osuuskunta", muoto="osk", KpVersio=24,
                    UID="{00000000-0000-4000-8000-000000000001}",
                    Avattu="2026-01-01 00:00:00", TilinavausPvm="2026-12-31",
                    Tilinavaus=2, TilitPaatetty="2026-12-31", AlvAlkaa="2027-01-01",
                    LaskuSeuraavaId=100)
    for key, value in settings.items():
        db.execute("INSERT INTO Asetus(avain,arvo) VALUES (?,?)",
                   (key, value if isinstance(value, str) else json.dumps(value)))
    headings = set()
    for row in chart["tilit"]:
        number, kind = row.pop("numero"), row.pop("tyyppi")
        if kind.startswith("H"):
            # Yritys 2025-09-02 repeats H4/262. Kitsas keeps the first insert.
            if (number, kind) == (262, "H4") and (number, kind) in headings:
                continue
            headings.add((number, kind))
            db.execute("INSERT INTO Otsikko(numero,taso,json) VALUES (?,?,?)",
                       (number, int(kind[1:]), json.dumps(row)))
        else:
            db.execute("INSERT INTO Tili(numero,tyyppi,iban,json) VALUES (?,?,?,?)",
                       (number, kind, row.pop("iban", None), json.dumps(row)))
    for year in (2026, 2027):
        db.execute("INSERT INTO Tilikausi VALUES (?,?,'{}')",
                   (f"{year}-01-01", f"{year}-12-31"))
    db.execute("""INSERT INTO Tosite(pvm,tyyppi,tila,tunniste,otsikko)
                  VALUES ('2026-12-31',9010,100,1,'Tilinavaus')""")
    db.executemany("""INSERT INTO Vienti(rivi,tosite,pvm,tili,debetsnt,kreditsnt,selite)
                      VALUES (?,1,'2026-12-31',?,?,?,'Tilinavaus')""",
                   [(1, 1910, 100000, 0), (2, 2101, 0, 100000)])
    if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
        raise ValueError("Database integrity check failed")
    if db.execute("PRAGMA foreign_key_check").fetchone():
        raise ValueError("Foreign key violation")


def create(directory):
    directory.mkdir(mode=0o700)
    original = directory / "esimerkki.kitsas"
    db = sqlite3.connect(original)
    try:
        with db:
            populate(db)
    finally:
        db.close()
    shutil.copyfile(original, directory / "testikopio.kitsas")
    statement = single_page_pdf(
        b"BT /F1 18 Tf 50 780 Td (Esimerkki Osuuskunta) Tj "
        b"/F1 12 Tf 0 -30 Td (TILIOTE 01/2027 - SYNTEETTINEN TESTIAINEISTO) Tj "
        b"0 -45 Td (01.01.2027    Alkusaldo                              1 000,00 EUR) Tj "
        b"0 -25 Td (04.01.2027    Pankin palvelumaksu               -12,60 EUR) Tj "
        b"0 -25 Td (31.01.2027    Loppusaldo                             987,40 EUR) Tj ET"
    )
    (directory / "tiliote-2027-01.pdf").write_bytes(statement)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    create(parser.parse_args().directory)
