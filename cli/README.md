# kitsas-cli

CLI tukee tässä vaiheessa valitsimia `--version` ja `--help`. Se ei avaa kirjanpitotiedostoja eikä tarvitse käynnissä olevaa Kitsasta.

[Tuleva pyyntö- ja vastaussopimus](../docs/mcp/CLI_SOPIMUS.md) määrittelee versionoidun JSONin, `status`- ja `drafts create` -komennot, virheet ja paluukoodit. Se on suunnitelma eristettyä synteettistä kokeilua varten. Nykyinen CLI ei vielä toteuta näitä komentoja.

Käynnistä repon juuresta Nixillä, jossa flakes ja nix-command ovat käytössä.
Flake lukitsee riippuvuudet tiedostoon `flake.lock`. Ympäristö on määritelty
Linuxille ja macOS:lle (x86_64 ja aarch64). Windowsin käännös käsitellään tiketissä #9.

```sh
nix develop -c bash tools/check-qt.sh
```

Skripti kokeilee järjestyksessä komentoja `qmake` ja `qmake6` ja hyväksyy vain Qt 6:n. Testi kääntää CLI:n väliaikaishakemistossa, tarkistaa version ja ohjeen sekä varmistaa, että CLI torjuu tuntemattomat valitsimet ja tiedostopolut. Käännös poistetaan lopuksi.
[Toimintatestit](../tests/cli/test_cli.py) käyttävät Pythonin unittest-kirjastoa. Testit ajavat valmiin ohjelman erillisessä tilapäishakemistossa ja tarkistavat paluuarvon, tulosteet sekä hakemiston sisällön ja esimerkkitiedoston tavut.

Anna yksi valitsin kerrallaan. Onnistunut kutsu kirjoittaa vastauksen vakiotulosteeseen ja palauttaa arvon 0. Puuttuva toiminto, ylimääräinen argumentti tai tuntematon valitsin tuottaa virhetulosteen ja paluuarvon 2.

Jos haluat säilyttää ohjelman, aja repon juuresta seuraavat komennot.

```sh
nix develop
mkdir -p build-cli
cd build-cli
qmake ../cli/kitsas-cli.pro
make
./kitsas-cli --version
./kitsas-cli --help
python3 ../tests/cli/test_cli.py ./kitsas-cli -v
```

Käännös tarvitsee C++17-kääntäjän, qmaken, maken sekä Qt 6:n Core-moduulin. Testattu macOS:llä
(arm64, SDK 15.5, Qt 6.12.1). Linuxin arm64-käännös ja toimintatestit on tarkistettu Debian 13 -kontissa Qt-versiolla 6.8.2.
Kitsaan työpöytäkohde säilyy erillisenä ja tarvitsee lisää Qt-moduuleja.

## Valinnainen työpöytätestien ympäristö

Oletusympäristö sisältää myös Python 3:n. CLI:n kehittäminen ei edellytä Dockeria. Erillinen `desktop-tests` lisää Docker CLI:n, Gitin ja GNU tarin. Flake ei käynnistä Docker-palvelua. Tarkista asiakas ja yhteys paikalliseen Linux-kontteja ajavaan palveluun erikseen.

```sh
nix develop .#desktop-tests -c docker --version
nix develop .#desktop-tests -c docker info
```

Kun [tiketin #1](https://github.com/satukoskinen/kitsas-mcp/issues/1) työpöytätesti on mukana samassa työpuussa, aja se repon juuresta.

```sh
nix develop .#desktop-tests -c bash tests/desktop/run.sh
```

## Alustojen tarkistus

Intel-Macin (`x86_64-darwin`) paketit tulevat erikseen lukitusta `nixpkgs-26.05-darwin`-haarasta, koska muiden alustojen lukitus ei enää tue sitä. Tarkista molempien ympäristöjen määritykset kaikille neljälle järjestelmälle komennolla `nix flake check --all-systems --no-build`. Käännös ja ohjelman toiminta pitää vielä testata kullakin alustalla erikseen.

Windowsissa anna testille käännetyn ohjelman polku, esimerkiksi `py -3 tests/cli/test_cli.py build-cli/release/kitsas-cli.exe -v` repon juuresta.
