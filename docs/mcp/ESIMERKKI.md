# Esimerkki Osuuskunta

Luo aineisto repon juuresta Python 3:lla. Generaattori luo uuden hakemiston ja kieltäytyy kirjoittamasta olemassa olevaan hakemistoon.

```sh
python3 tools/create_example.py ../esimerkki-data
python3 -B tools/test_example.py
```

Älä lisää syntyvää hakemistoa versionhallintaan. Testit luovat oman tilapäisen aineistonsa. Ne tarkistavat tilinavauksen, tiliotteen, kopion riippumattomuuden ja olemassa olevan hakemiston suojauksen käynnistämättä käyttöliittymää.

`esimerkki.kitsas` on vertailuaineisto. `testikopio.kitsas` on vain tiedoston tunnistamisen ja avausvaikutusten koetta varten. Avaa se vain eristetyssä testikontissa, erillisellä testikäyttäjällä tai virtuaalikoneessa, jonka asetuksissa ei ole oikeita kirjanpitoja. Varmista ennen käynnistystä, että myös viimeksi avattujen tiedostojen luettelo on eristetty. Molemmissa tiedostoissa on
sama kiinteä testitunniste. Tiliote `tiliote-2027-01.pdf` on erillinen
lähdetiedosto. Tilin 1910 alkusaldo on 1 000,00 €. Palvelumaksua 12,60 €
(4.1.2027, kulutili 8560) ei ole kirjattu. Tiliotteen loppusaldo on 987,40 €.

## Vertailuaineiston luonti tavallisella Kitsaalla

Käytä tässäkin kokeessa erillistä testikäyttäjää tai virtuaalikonetta.

1. Luo paikallinen kirjanpito nimellä Esimerkki Osuuskunta. Valitse Yritys-tilikartta
   ja yritysmuodoksi osuuskunta. Älä käytä oikean yrityksen tietoja.
2. Valitse jatkava yritys, edelliseksi tilikaudeksi 1.1.–31.12.2026 ja
   avoimeksi tilikaudeksi 1.1.–31.12.2027.
3. Syötä tilinavaukseen 31.12.2026 pankkitilille 1910 debetiin 1 000,00 €
   ja osuuspääomaan 2101 kreditiin 1 000,00 €. Jätä tammikuun tapahtuma kirjaamatta.
4. Sulje kirjanpito ja kopioi tiedosto uuteen hakemistoon eri nimellä.
   Tarkista kopion avaamisen jälkeen tilinavaus ja tammikuun alkusaldo.

Generaattori käyttää [skeemaa 24](../../kitsas/sqlite/luo.sql) ja
[Yritys-karttaa](../../kitsas/tilikartat/yritys.kitsaskartta) 2.9.2025.
Se jäljittelee [alustajaa](../../kitsas/sqlite/sqlitealustaja.cpp) ja säilyttää
kahdesta H4/262-otsikosta ensimmäisen. Generaattori asettaa Avattu-kentälle
tunnetun lähtöarvon. Käyttöliittymän ohjatun luonnin vastaavuutta ei ole
vielä testattu. Tiedostot ovat vain synteettisiä kokeita varten.

## Automaattikokeen tulokset

macOS 15.3.2, arm64, Python 3.9.6. Kaikki kolme testiä onnistuivat. Kopion yritysnimen muuttaminen jätti vertailutiedoston tavulleen ennalleen. PDFKit luki yksisivuisen tiliotteen ja kaikki kolme summaa.

## Eristetty työpöytäkoe Linuxissa

Kitsas 5.12, lähdekoodi commitista `c6b73b31`, Debian 13 arm64, Qt 6.8.2 ja SQLite-ajuri QSQLITE. Kaksi ajoa uusissa konteissa tuotti samat tulokset. Kummassakin avattiin kaksi eri tiedostoa peräkkäin. Avaus ja sulkeminen testattiin muuttamattomalla työpöytäsovelluksella.

| Tarkistus | Havainto |
|---|---|
| Avaus | Molempien kopioiden `Avattu` päivittyi. Vertailutiedoston SHA-256 pysyi samana. |
| Saldo ja eheys | Kaikissa kolmessa tiedostossa tilin 1910 saldo oli 100 000 senttiä. SQLite ei havainnut eheys- tai viitevirheitä. |
| Normaali sulkeminen | Ikkunan sulkeminen Alt+F4:llä poisti irrallisen PDF:n. Tositteeseen 1 sidottu PDF säilyi. |
| Viimeksi avatut | Tyhjästä alkanut `ViimeTiedostot` sisälsi ensin yhden ja lopuksi kaksi eri polkua. Molempien ikkunoiden otsikko oli `Esimerkki Osuuskunta - Kitsas 5.12`. |
| Arkistopolku | Erillinen koesovellus palautti molemmille kopioille polun `/tmp/synthetic-archive/2027`. Arkistoa ei luotu. |

### Kokeen toistaminen

Aja repon juuresta `bash tests/desktop/run.sh`. [Työpöytätestin ohje](../../tests/desktop/README.md) kuvaa riippuvuudet ja tarkistukset. Seuraavat vaiheet kuvaavat myös kokeen käsin toistamista.

1. Käännä `kitsas/kitsas.pro` erillisessä Debian 13 -rakennusympäristössä komennoilla `qmake6 /src/kitsas/kitsas.pro` ja `make`. Asenna Qt 6:n Base-, SVG-, PDF-, WebEngine- ja Core5Compat-kehityspaketit, SQLite-ajuri, libzipin kehitystiedostot sekä Python 3, Xvfb, xauth, Openbox ja xdotool.
2. Käynnistä testiajo uudessa kertakäyttöisessä kontissa tavallisena käyttäjänä. Käytä asetuksia `--network none --read-only --tmpfs /tmp:rw,exec,nosuid,nodev,size=512m,mode=1777 --cap-drop ALL --security-opt no-new-privileges`. Älä jaa kotihakemistoa, näyttöä, Docker-socketia tai muita isäntäkoneen polkuja. Siirrä generaattori ja julkiset lähdetiedostot rakennusvaiheessa tai vakiosyötteestä.
3. Luo tyhjä koti `/tmp/user` ja aseta `HOME` siihen sekä `XDG_CONFIG_HOME` sen alle. Tarkista ennen avaamista, ettei muita verkkoliitäntöjä kuin silmukkaliitäntä ole käytössä, että näyttöä ei ole peritty ja että Qt:n `QSettings("Kitsas oy", "Kitsas")` palauttaa tyhjän viimeksi avattujen listan. Ohita tervetulodialogi asettamalla `ViimeksiVersiolla=5.12` vain testiprofiilissa.
4. Luo esimerkkiaineisto kontissa. Laske vertailutiedoston tarkistussumma. Lisää suljetun testikopion Liite-tauluun tiliote kahdesti, kerran ilman tositetta ja kerran tositteelle 1. Käytä eri nimiä ja pidä alkuperäinen PDF tallessa.
5. Käynnistä Openbox Xvfb:n virtuaalinäytöllä. Avaa `kitsas --noweb /tmp/example/testikopio.kitsas`. Odota yrityksen nimeä ikkunan otsikossa, kohdista Alt+F4 pääikkunaan ja odota prosessin onnistunutta päättymistä. Lue viimeksi avatut polut testiprofiilista. Tee vertailutiedostosta toinen kopio eri nimellä ja toista avaus ja sulkeminen samassa profiilissa.
6. Tarkista taulukon tulokset suljetuista tiedostoista. [Pääikkunan sulkeminen](../../kitsas/kitupiikkiikkuna.cpp#L461) lopettaa tapahtumasilmukan. [Kirjanpito-olion purkaja](../../kitsas/db/kirjanpito.cpp#L133) kutsuu [SQLite-yhteyden sulkemista](../../kitsas/sqlite/sqlitemodel.cpp#L344), joka poistaa irralliset liitteet.

### Arkistopolun erillinen tarkistus

Kokeessa linkitettiin työpöytäsovelluksen käännetyt objektit erilliseen testiohjelmaan, jossa oma pääohjelma teki tavallisen alustuksen ja avauksen. Ensimmäisen kopion avauduttua ohjelma asetti testiprofiilin avaimen `arkistopolku/<UID>` arvoksi `/tmp/synthetic-archive`. Toinen prosessi avasi toisen kopion samassa profiilissa asettamatta arvoa uudelleen. Molemmissa luettiin päivän 4.1.2027 tilikausi ja kutsuttiin [Tilikausi::uusiArkistopolku](../../kitsas/db/tilikausi.cpp#L56). Kokeessa tarkistettiin polun muodostuminen, eikä arkistointia tai tiedostojen korvautumista kokeiltu.

Sama UID ja tilikausi voivat ohjata eri kirjanpitotiedostot samaan arkistoon. Tarkista kohde ennen arkistointia. Säilytä alkuperäinen lähdeaineisto erillään kirjanpidon irrallisista liitteistä.

## Aiempi työpöytäkoe 30.12.2026

Asennettu Kitsas 5.12 (60), macOS arm64. Generoitu kanta sisälsi 871 tiliä,
yhden avaustositteen ja kaksi vientiä. Eheys- ja viite-eheystarkistukset
onnistuivat. macOS:n PDFKit luki tiliotteen kaikki kolme summaa.

- **Avaus.** Testikopion Avattu päivittyi. Alkuperäisen arvo pysyi ennallaan.
  Kopion pankkisaldo oli avauksen jälkeen 100 000 senttiä. Tietokannan
  UPDATE ei luo puuttuvaa Avattu-riviä.
- **Liitteet.** Lisäsin vain kopioon irrallisen koeliitteen. Se oli edelleen
  kannassa prosessin päätyttyä ohjelmallisen lopetuspyynnön jälkeen.
  [SQLiteModel::sulje](../../kitsas/sqlite/sqlitemodel.cpp#L344) poistaa
  ilman tositetta olevat liitteet. Tässä macOS-kokeessa ikkunaa ei suljettu normaalisti. Älä käytä irrallisia liitteitä aineiston säilytykseen.
- **Viimeksi avatut.** Testipolku löytyi käyttäjän Kitsas-asetuksista,
  vaikka prosessi sai erillisen kotihakemiston. [Lista](../../kitsas/sqlite/sqlitemodel.cpp#L401)
  erottaa tiedostot polulla. Pelkkä HOME-ympäristömuuttujan vaihtaminen ei takaa eristystä.
- **Arkisto.** [Tilikauden lähdekoodin](../../kitsas/db/tilikausi.cpp#L48)
  mukaan arkiston peruspolun avain sisältää UID:n. Kopio voi siten käyttää
  samaa hakemistoa. Arkistointia ei ajettu. Älä arkistoi testikopiosta.

## Tiedostojen erottaminen

Tarkista käyttäjän valitsema koko polku ja tiedoston identiteetti. Kopiolla on sama UID, yritysnimi ja aluksi sama sisältö, mutta oma tiedostoidentiteetti. Samaan tiedostoon johtava linkki ei ole itsenäinen kopio. Pyydä käyttäjää vahvistamaan muuttunut polku. Älä peri alkuperäisen työtilaa, hyväksyntöjä tai arkistokansiota pelkän UID:n perusteella.
