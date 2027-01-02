"""Integration test for the disposable Linux container started by run.sh."""
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import shutil
import sys
import time
from contextlib import closing

HERE = Path(__file__).resolve().parent
HOME = Path("/tmp/user")
DATA = Path("/tmp/example")


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def output(*args):
    return subprocess.check_output(args, text=True).strip()


def prepare():
    require(Path("/.dockerenv").exists() and Path.cwd() == Path("/tmp"),
            "Run via bash tests/desktop/run.sh inside the test container")
    require(os.getuid() == 10001 and Path.home() == HOME and not HOME.exists(),
            "Expected a new unprivileged test profile")
    require(not os.getenv("DISPLAY") and not Path("/var/run/docker.sock").exists(),
            "Unexpected host display or Docker socket")
    for interface in Path("/sys/class/net").iterdir():
        require(interface.name == "lo" or (interface / "operstate").read_text().strip() == "down",
                f"Unexpected network interface: {interface.name}")

    config = HOME / ".config"
    runtime = HOME / "runtime"
    HOME.mkdir(mode=0o700)
    runtime.mkdir(mode=0o700)
    os.environ.update(XDG_CONFIG_HOME=str(config), XDG_RUNTIME_DIR=str(runtime))
    settings = config / "Kitsas oy" / "Kitsas.conf"
    settings.parent.mkdir(parents=True)
    # Skip only the first-run welcome dialog in this fresh profile.
    settings.write_text("[General]\nViimeksiVersiolla=5.12\n")
    headers = output("qmake6", "-query", "QT_INSTALL_HEADERS")
    subprocess.run(["g++", "-std=c++17", "-fPIC", str(HERE / "settings.cpp"),
                    "-o", "settings", "-I" + headers, "-I" + headers + "/QtCore",
                    "-lQt6Core"], check=True)
    require(recent_paths() == [], "Recent files were not empty at startup")
    print("Qt", output("qmake6", "-query", "QT_VERSION"), flush=True)


def recent_paths():
    return sorted(json.loads(output("/tmp/settings")))


def xdotool(*args):
    # A window can disappear between search and inspection.
    result = subprocess.run(["xdotool", *args], capture_output=True, text=True, timeout=3)
    return result.stdout.strip() if result.returncode == 0 else ""


def wait_for_manager(manager):
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        require(manager.poll() is None, f"Openbox exited with {manager.returncode}")
        if xdotool("get_desktop") == "0":
            return
        time.sleep(0.1)
    raise RuntimeError("Openbox did not publish the current desktop within 10 seconds")


def wait_for_window(app):
    deadline = time.monotonic() + 20
    previous = None
    while time.monotonic() < deadline:
        require(app.poll() is None, "Desktop exited before its window was ready")
        matches = xdotool("search", "--all", "--onlyvisible", "--pid", str(app.pid),
                          "--name", "Esimerkki Osuuskunta.*Kitsas").splitlines()
        current = None
        if len(matches) == 1:
            title = xdotool("getwindowname", matches[0])
            if "Esimerkki Osuuskunta" in title and "Kitsas" in title:
                current = (matches[0], title)
        if current != previous:
            previous = current
            since = time.monotonic()
        elif current and time.monotonic() - since >= 0.5:
            return current
        time.sleep(0.1)
    raise RuntimeError("No unique stable ledger window within 20 seconds")


def open_and_close(path):
    with subprocess.Popen(["/build/kitsas", "--noweb", str(path)]) as app:
        try:
            window, title = wait_for_window(app)
            print(title, flush=True)
            deadline = time.monotonic() + 15
            while app.poll() is None:
                # The title can settle before the window accepts its first key.
                # Retry only this known main window, within the original deadline.
                if xdotool("getwindowname", window) == title:
                    subprocess.run(["xdotool", "windowactivate", "--sync", window,
                                    "key", "--clearmodifiers", "alt+F4"], timeout=3)
                remaining = deadline - time.monotonic()
                require(remaining > 0, "Desktop did not close within 15 seconds")
                try:
                    app.wait(timeout=min(1, remaining))
                except subprocess.TimeoutExpired:
                    pass
            require(app.returncode == 0, "Desktop did not exit normally")
        except (RuntimeError, subprocess.SubprocessError):
            print(f"Kitsas pid={app.pid}, exit={app.poll()}", file=sys.stderr)
            titles = xdotool("search", "--onlyvisible", "--name", ".*", "getwindowname", "%@")
            print(f"Visible windows: {titles or '(none)'}", file=sys.stderr)
            raise
        finally:
            if app.poll() is None:
                app.kill()


def check_copy(path, original_settings, expected_files):
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        settings = dict(db.execute("SELECT avain,arvo FROM Asetus"))
        require(settings["UID"] == original_settings["UID"], "UID changed")
        require(settings["Avattu"] != original_settings["Avattu"], "File not opened")
        require(db.execute("PRAGMA integrity_check").fetchall() == [("ok",)], "Integrity error")
        require(not db.execute("PRAGMA foreign_key_check").fetchall(), "Foreign key violation")
        balance = db.execute("SELECT sum(debetsnt-kreditsnt) FROM Vienti WHERE tili=1910")
        require(balance.fetchone() == (100000,), "Unexpected opening balance")
        entries = db.execute("SELECT rivi,tosite,pvm,tili,debetsnt,kreditsnt,selite "
                             "FROM Vienti ORDER BY rivi").fetchall()
        require(entries == [(1, 1, "2026-12-31", 1910, 100000, 0, "Tilinavaus"),
                            (2, 1, "2026-12-31", 2101, 0, 100000, "Tilinavaus")],
                "Unexpected entries after normal close")
        files = db.execute("SELECT nimi,tosite,data FROM Liite").fetchall()
        require(files == expected_files, "Unexpected attachments after normal close")


def exercise():
    original = DATA / "esimerkki.kitsas"
    before = original.read_bytes()
    with closing(sqlite3.connect(original.as_uri() + "?mode=ro", uri=True)) as db:
        settings = dict(db.execute("SELECT avain,arvo FROM Asetus"))
    pdf = (DATA / "tiliote-2027-01.pdf").read_bytes()
    first = DATA / "testikopio.kitsas"
    second = DATA / "toinen.kitsas"
    shutil.copyfile(original, second)
    linked = ("linked.pdf", 1, pdf)
    with closing(sqlite3.connect(first)) as db, db:
        db.executemany("INSERT INTO Liite(nimi,tosite,data,tyyppi) VALUES (?,?,?,'application/pdf')",
                       [("loose.pdf", None, pdf), linked])
    paths = []
    for path, files in [(first, [linked]), (second, [])]:
        open_and_close(path)
        check_copy(path, settings, files)
        paths.append(str(path))
        require(recent_paths() == sorted(paths), "Unexpected recent files")
        require(original.read_bytes() == before, "Reference ledger changed")
        print(path.name, "OK", flush=True)


def main():
    if sys.argv[1:] == ["--virtual-display"]:
        require(Path("/.dockerenv").exists() and Path.cwd() == Path("/tmp")
                and os.getuid() == 10001 and Path.home() == HOME
                and os.environ.get("XDG_CONFIG_HOME") == str(HOME / ".config")
                and os.environ["DISPLAY"].startswith(":"), "Expected isolated display")
        with subprocess.Popen(["openbox"], stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL) as manager:
            try:
                wait_for_manager(manager)
                exercise()
            finally:
                manager.terminate()
        return

    prepare()
    sys.path.insert(0, "/tmp/tools")
    import create_example
    create_example.ROOT = Path("/src/kitsas")
    create_example.create(DATA)
    subprocess.run(["xvfb-run", "-a", "-s", "-screen 0 1600x1000x24 -nolisten tcp",
                    sys.executable, "-B", __file__, "--virtual-display"], check=True)


if __name__ == "__main__":
    main()
