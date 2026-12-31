#!/usr/bin/env bash
set -euo pipefail
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$build"
qmake_bin=
for candidate in qmake qmake6; do
    if version=$("$candidate" -query QT_VERSION 2>/dev/null) && [[ $version == 6.* ]]; then
        qmake_bin=$candidate
        break
    fi
done
if [[ -z $qmake_bin ]]; then
    echo "Qt 6 required: neither qmake nor qmake6 reports Qt 6." >&2
    exit 1
fi
echo "$qmake_bin: Qt $version"
"$qmake_bin" "$root/cli/kitsas-cli.pro"
make -s

python3 "$root/tests/cli/test_cli.py" ./kitsas-cli -v
