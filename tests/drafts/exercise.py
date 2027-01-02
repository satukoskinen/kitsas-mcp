"""Measure Kitsas Desktop on fresh, synthetic ledgers inside run.sh's container."""
from contextlib import closing
import hashlib
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys

sys.path.insert(0, '/tmp/tests/desktop')
import test_desktop as desktop
from test_desktop import DATA, require


RECEIPT = Path('/tmp/receipt.pdf')
# Bank cents, journal entries, open items, receivable cents, VAT cents.
POSTED = {
    'fee': (98740, 2, 0, 0, 0),
    'vat': (112550, 3, 0, 0, 2550),
    'open': (100000, 2, 1, 10000, 0),
}


# Ordered by account. The receivable opens its own item (eraid == id).
ENTRIES = {
    'fee': [(1910, None, 1260, 0, None, None), (8560, 1260, None, 0, None, None)],
    'vat': [(1910, 12550, None, 0, None, None), (2939, None, 2550, 111, 25.5, None),
            (3000, None, 10000, 11, 25.5, None)],
    'open': [(1701, 10000, None, 0, None, 1), (3000, None, 10000, 0, None, None)],
}


def run(path, sample, action):
    process = subprocess.run(
        ['xvfb-run', '-a', '-s', '-screen 0 1600x1000x24 -nolisten tcp',
         '/tmp/kitsas', '--noweb', str(path)],
        env=dict(os.environ, ACTION=action, SAMPLE=sample),
        stderr=subprocess.PIPE, text=True, timeout=15)
    if process.returncode:
        print(process.stderr[-1500:], file=sys.stderr)
        process.check_returncode()
    return process.stderr.splitlines()


def measure(source, sample, step):
    # Closing the period is destructive. Always measure on another unopened copy.
    path = DATA / 'measurement.kitsas'
    shutil.copyfile(source, path)
    lines = run(path, sample, 'measure')
    expected = POSTED[sample] if step == 'post' else (100000, 0, 0, 0, 0)
    require('RESULT ' + ' '.join(map(str, expected)) in lines, 'Unexpected ledger results')
    for report in ['paivakirja', 'paakirja']:
        require(f'REPORT "{report}" {expected[1]}' in lines, f'Unexpected {report} count')
    require('LOCK true' in lines, 'Closing disabled')
    with closing(sqlite3.connect(path.as_uri() + '?mode=ro', uri=True)) as db:
        require(db.execute('PRAGMA integrity_check').fetchall() == [('ok',)], 'Integrity error')
        require(not db.execute('PRAGMA foreign_key_check').fetchall(), 'Foreign key error')
        locked = db.execute("SELECT arvo FROM Asetus WHERE avain='TilitPaatetty'").fetchone()
        require(locked == ('2027-12-31',), 'Closing failed')
        rows = db.execute('SELECT id,tila,tunniste,otsikko FROM Tosite WHERE id<>1').fetchall()
        attachments = db.execute('SELECT nimi,tosite,data,CAST(sha AS TEXT) FROM Liite').fetchall()
        entries = db.execute("SELECT tili,debetsnt,kreditsnt,alvkoodi,alvprosentti,eraid=id "
                             "FROM Vienti WHERE tosite=2 ORDER BY tili").fetchall()
        if step == 'before':
            require(not rows and not attachments and not entries, 'Unexpected fixture content')
        else:
            state = {'delete': 0, 'post': 100}.get(step, 50)
            title = 'Probe' if step == 'create' else 'Edited'
            require(rows == [(2, state, int(state == 100), title)], 'Unexpected voucher')
            require(entries == ENTRIES[sample], f'{sample} {step}: unexpected entries {entries}')
            receipt = RECEIPT.read_bytes()
            require(attachments == [('receipt.pdf', 2, receipt, hashlib.sha256(receipt).hexdigest())],
                    'Attachment or SHA-256 changed')
    print(sample, step, expected, 'lock OK', flush=True)


def main():
    desktop.prepare()
    sys.path.insert(0, '/tmp/tools')
    import create_example
    create_example.ROOT = Path('/src/kitsas')
    create_example.create(DATA)
    RECEIPT.write_bytes(create_example.single_page_pdf(b'BT /F1 14 Tf 50 700 Td (Test) Tj ET'))
    original = DATA / 'esimerkki.kitsas'
    before = original.read_bytes()
    for sample in POSTED:
        path = DATA / (sample + '.kitsas')
        shutil.copyfile(original, path)
        if sample == 'vat':
            with closing(sqlite3.connect(path)) as db, db:
                db.execute("INSERT OR REPLACE INTO Asetus(avain,arvo) VALUES ('AlvVelvollinen','ON')")
        measure(path, sample, 'before')
        for action in ['create', 'edit']:
            run(path, sample, action)
            measure(path, sample, action)
        for action in ['delete', 'post']:
            branch = DATA / (sample + action + '.kitsas')
            shutil.copyfile(path, branch)
            run(branch, sample, action)
            measure(branch, sample, action)
        require(original.read_bytes() == before, 'Original changed')


if __name__ == '__main__':
    main()
