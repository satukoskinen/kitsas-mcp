#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
if ! command -v docker >/dev/null; then
    echo "Docker CLI puuttuu. Asenna se tai käytä desktop-tests-ympäristöä." >&2
    exit 1
fi
if ! docker info >/dev/null; then
    echo "Docker-palveluun ei saada yhteyttä. Tarkista palvelu, konteksti ja käyttöoikeudet." >&2
    exit 1
fi

# Send only tracked application sources and the test recipe to the builder.
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
git ls-files -z -- kitsas | COPYFILE_DISABLE=1 tar -cf - --null -T - | tar -xf - -C "$build"
cp tests/desktop/Dockerfile "$build/"
docker build --iidfile "$build/image-id" "$build"
image=$(cat "$build/image-id")
COPYFILE_DISABLE=1 tar --format=ustar -cf - tools/create_example.py tests/desktop/{test_desktop.py,settings.cpp} tests/drafts/{probe.cpp,probe.mk,exercise.py} |
    docker run --rm -i --network none --read-only --cap-drop ALL \
        --security-opt no-new-privileges \
        --tmpfs /tmp:rw,exec,nosuid,nodev,size=512m,mode=1777 \
        "$image" bash -ec 'tar -xf -; make -s -C /build -f Makefile -f /tmp/tests/drafts/probe.mk probe; timeout 180 python3 -B tests/drafts/exercise.py'
