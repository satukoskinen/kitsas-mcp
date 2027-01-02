# Eristetty yhteinen testiajo

Aja repon juuresta. Ilman Dockeria ajettava kokonaisuus luo julkisen synteettisen
aineiston tilapäishakemistoon, testaa itsenäiset kopiot ja kääntää CLI:n omaan
tilapäishakemistoonsa. Pythonin vakiokirjaston lisäksi tarvitset Bashin ja
[CLI:n Qt 6 -käännösriippuvuudet](../cli/README.md). Nix on valinnainen.

```sh
nix develop -c python3 -B tests/run.py
```

Kun riippuvuudet ovat jo käytössä, sama komento on `python3 -B tests/run.py`.
Yhteinen ajo sisältää generaattorin kolme testiä, kahdeksan aineiston ja ajurin
testiä sekä CLI:n kolme testiä. Käännökset ja testiaineistot poistuvat lopuksi.
Ajo ei käynnistä isäntäkoneen Kitsasta eikä lue käyttäjän Kitsas-asetuksia.

## GitHub Actions

[CI-työnkulku](../.github/workflows/ci.yml) ajaa komennon `python3 -B tests/run.py`
Ubuntu 24.04:ssä masteriin kohdistuvissa pull requesteissa ja masterin päivittyessä.
Työn nimi on `Linux / aineisto ja CLI`. Se käyttää Ubuntun Qt 6 -paketteja,
tarvitsee vain repon lukuoikeuden ja epäonnistuu, jos yksikin testiosuus epäonnistuu.
Tässä työssä `desktop: SKIPPED` on odotettu tulos. Erillinen Docker-ajo
sekä macOS- ja Windows-testit kuuluvat [tikettiin #9](https://github.com/satukoskinen/kitsas-mcp/issues/9).

## Docker-työpöytäkoe mukaan

Tarkista ensin Dockerin konteksti ja yhteys luotettuun paikalliseen,
Linux-kontteja ajavaan palveluun. `desktop-tests` lisää tarvittavat asiakasohjelmat
mutta ei käynnistä Docker-palvelua.

```sh
nix develop .#desktop-tests -c python3 -B tests/run.py --desktop
```

Ilman Nixiä vastaava komento on `python3 -B tests/run.py --desktop`.
Työpöytäosuus kutsuu sellaisenaan [alkuperäistä Docker-koetta](desktop/README.md).
Sovellus käännetään Linux-kontissa. Koe tarkistaa eristyksen ja tyhjän viimeksi
avattujen listan ennen käynnistystä sekä avaa ja sulkee kaksi kopiota. Tarkistukset
kattavat saldon, viennit, liitteet, avausajan, viimeksi avatut polut ja lähdekannan
säilymisen. Koti, asetukset, näyttö ja aineisto ovat kertakäyttöisessä kontissa.

Jokainen osuus tulostaa `RUNNING` ja sitten `PASSED` tai `FAILED`. Pois jätetty
työpöytäkoe tulostaa `desktop: SKIPPED (enable with --desktop)`. Koko ajon lopputulos
on `suite: PASSED` tai `suite: FAILED`, ja epäonnistumisesta palautetaan arvo 1.
Pyydetyn työpöytäkokeen puuttuva Docker CLI tai palvelu tuottaa selkeän virheen ja
epäonnistuneen kokonaistuloksen. Muut osuudet suoritetaan myös yhden osuuden
epäonnistuessa. Poisjättöä ei tulkita työpöytäkokeen onnistumiseksi.

## Tunnettu tulos ja toistettavuus

Testit luovat vertailukannan vain synteettisistä lähteistä ja lisäävät siihen yhden
tositteeseen sidotun synteettisen PDF-liitteen ennen vertailuaineiston lukitsemista.
Molempien peräkkäisten kopioiden odotettu tulos on sama:

- Tilin 1910 saldo on 100 000 senttiä ja tilin 2101 saldo −100 000 senttiä.
- Viennit ovat 31.12.2026 avaustositteen kaksi riviä kokonaisina sentteinä.
- PDF-liitteen nimi, tyyppi, tositetunniste ja SHA-256 vastaavat kiinteää odotusta.
- Lähdehakemiston kaikkien tiedostojen nimet ja SHA-256 säilyvät myös kopion
  muokkaamisen jälkeen. Kopiot ovat eri tiedostoja, eivät linkkejä lähteeseen.

Odotukset ovat testissä vakioita. Seitsemän tahallista poikkeamaa (saldo, selite,
ylimääräinen nollavienti, liitteen tavut, nimi, linkitys ja puuttuminen) testataan
erikseen. Jokaisen on aiheutettava tarkistusvirhe myös silloin, kun saldo pysyy
ennallaan. Ajurin testit varmistavat lisäksi, ettei muun osuuden virhe peity
työpöytäosuuden onnistumiseen.

Toista yllä oleva yhteinen komento kahdesti. Jokainen komento luo uuden aineiston
ja testaa myös sisäisesti kaksi peräkkäistä kopiota. Käyttäjän omaa kirjanpitoa tai
asetuksia ei tarvita. Puuttuvan palvelun virhepolkua voi kokeilla tilapäisellä
`DOCKER_HOST`-arvolla muuttamatta pysyvää Docker-kontekstia.

```sh
DOCKER_HOST=unix:///tmp/kitsas-mcp-no-docker.sock nix develop .#desktop-tests -c python3 -B tests/run.py --desktop
```

## Valmis CLI ja Windows

Valitsimella `--cli` voi ohittaa käännöksen ja testata valmiin CLI-ohjelman.

```sh
python3 -B tests/run.py --cli /absolute/path/to/kitsas-cli
```

Windowsissa käytä esimerkiksi `py -3 -B tests/run.py --cli build-cli/release/kitsas-cli.exe`.
Tämä rajattu ajo käyttää Pythonia ilman Bashia. Docker-työpöytäosuuden skripti vaatii
Bashin sekä Gitin ja tarin. Natiivia Windows-ajoa ei ole varmennettu.

## Varmennetut ajot

Ajot tehtiin 31.12.2026–1.1.2027 macOS 15.3.2 arm64 -ympäristössä. Projektin lukitussa Nix-ympäristössä oli
Python 3.14.11, SQLite 3.54.1 ja Qt 6.12.1. Rajattu ajo onnistui. Docker-koe käytti
Debian 13 arm64:n Qt 6.8.2:ta ja Kitsas 5.12:ta. Kaksi peräkkäistä koko ajoa
onnistui. Molemmilla kerroilla kummatkin kopiot avautuivat ja sulkeutuivat normaalisti.
Puuttuvalla Docker-palvelulla sama koko komento raportoi `desktop: FAILED`,
`suite: FAILED` ja palautti arvon 1. Muut osuudet onnistuivat.
Ajurin alussa tulostuvat käytössä olevat Python- ja SQLite-versiot.
Yhdessä kokeessa ikkuna ei sulkeutunut ensimmäisellä yrityksellä. Kohdistettu Alt+F4 toistetaan nyt saman 15 sekunnin aikarajan sisällä.
Linuxin ja Windowsin natiivia yhteisajoa ei ole tässä testattu.
