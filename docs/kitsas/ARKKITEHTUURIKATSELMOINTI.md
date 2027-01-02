# Kitsas 5.12 – alkuperäisen sovelluksen arkkitehtuurikatselmointi

Katselmointi kuvaa alkuperäistä Kitsasta ennen forkin muutoksia. Uuden ratkaisun vastuut kuvataan [Kitsas-MCP:n tavoitearkkitehtuurissa](../mcp/TAVOITEARKKITEHTUURI.md).

Tutkittu 12.12.2026 paikallisesta Kitsas-reposta. Ohjelmaversio on 5.12 ja tutkittu commit `7ac5560d3f177d3a9b243b96c31520b955c6beb9`. Paikallisen kirjanpitotiedoston tietokantaversio on 24.

## Keskeinen havainto

Kitsas tarjoaa jo yhteisen sisäisen kyselykerroksen paikalliselle kirjanpidolle ja pilvelle. Se ei kuitenkaan ole paikallisten ulkoisten ohjelmien käytettävissä oleva palvelin tai komentorivirajapinta.

## Kokonaisrakenne

```mermaid
flowchart TD
    UI["Qt-työpöytäkäyttöliittymä"]
    MODEL["Sovelluslogiikka ja mallit<br/>tositteet, ALV, laskutus, tarkistukset"]
    QUERY["Yhteinen kyselykerros<br/>YhteysModel / KpKysely"]
    LOCAL["SQLiteModel<br/>ohjelman sisäiset reitit"]
    CLOUD["PilviModel / PilviKysely<br/>HTTP ja JSON"]
    DB[("Paikallinen .kitsas-tietokanta")]
    API["Kitsaan pilvipalvelu"]

    UI --> MODEL --> QUERY
    QUERY --> LOCAL --> DB
    QUERY --> CLOUD --> API
```

Kaavio kuvaa pääasiallisen tiedonkulun. Kerrokset eivät ole täysin toisistaan riippumattomia: esimerkiksi sovelluslogiikka voi avata käyttöliittymän varoitusikkunoita.

### 1. Käyttöliittymä ja sovelluslogiikka

Kitsas on C++/Qt-työpöytäsovellus. Hakemistot `kirjaus`, `selaus` ja `maaritys` sisältävät käyttöliittymää. Hakemistot `model`, `apuri`, `alv` ja `laskutus` sisältävät tapahtumien käsittelyä ja siihen liittyviä malleja sekä toimintoja.

Tosite kokoaa otsikkotiedot, kirjausrivit ja liitteet. Ennen tallennusta käsitellään esimerkiksi oletusselitteitä ja tarkistetaan debetin ja kreditin täsmääminen. Mukana on myös ALV:tä ja tase-eriä koskevia tarkistuksia. Osa tarkistuksista käyttää dialogeja.

Ohjelmassa ei siten ole valmiiksi täysin erillistä, ilman käyttöliittymää toimivaa kirjanpitomoottoria.

Keskeiset lähteet:

- [Tositteen tallennus ja tarkistus](../../kitsas/model/tosite.cpp): `Tosite::tallenna` ja `Tosite::tarkasta`.
- [Kirjanpito](../../kitsas/db/kirjanpito.h): sovelluksen keskeinen yhteinen olio, johon viitataan myös `kp()`-funktiolla.
- [KitsasInterface](../../kitsas/db/kitsasinterface.h): keskeisten mallien sisäinen C++-rajapinta. Kommentin mukaan se helpottaa riippuvuuksien rajaamista testeissä. Se ei ole ulkoinen integraatiorajapinta.

### 2. Yhteinen kyselykerros

Sovelluskoodi muodostaa esimerkiksi kutsun `kpk("/tositteet", KpKysely::POST)`. Aktiivinen yhteys ratkaisee, käsitelläänkö kutsu paikallisesti vai pilvessä.

`KpKysely` tuntee operaatiot GET, POST, PUT, PATCH ja DELETE. Tiedot kulkevat Qt:n rakenteina, jotka voidaan esittää JSONina. Tulokset ja virheet välitetään Qt:n signaaleilla.

Tämä kerros tarjoaa luontevan lähtökohdan tuetulle CLI:lle. Pelkkä sen avaaminen ulospäin ei silti automaattisesti sisällytä kaikkia ylemmissä kerroksissa tehtäviä tarkistuksia.

Lähteet: [YhteysModel](../../kitsas/db/yhteysmodel.h), [KpKysely](../../kitsas/db/kpkysely.h) ja [kpk-funktio](../../kitsas/db/kirjanpito.cpp).

### 3. Paikallinen SQLite-tallennus

Paikallinen `.kitsas`-tiedosto on SQLite-tietokanta. `SQLiteModel` ohjaa kyselyt reittiluokille.

| Sisäinen reitti | Tarkoitus |
|---|---|
| `/init`, `/asetukset`, `/tilikaudet` | Kirjanpidon perustiedot |
| `/tilit`, `/kohdennukset` | Tilikartta, kustannuspaikat ja projektit |
| `/tositteet`, `/viennit` | Tositteet ja kirjausrivit |
| `/liitteet` | Liitteiden sisältö ja metatiedot |
| `/saldot`, `/erat` | Saldot ja tase-erät |
| `/kumppanit` | Asiakkaat ja toimittajat |
| `/myyntilaskut`, `/ostolaskut` | Laskujen tiedot |
| `/tuontitulkki` | Tuontitietojen käsittelyä, esimerkiksi tiliotetapahtumien kohdistamista |

Nimet muistuttavat verkkorajapintaa, mutta paikallisessa käytössä kyse on prosessin sisäisistä C++-kutsuista. Tutkitusta koodista ei löytynyt niitä ulospäin tarjoavaa HTTP- tai MCP-palvelinta.

Tositteen tallennus käsittelee muun muassa:

- tositteen perustiedot ja tilan;
- tositenumeron ja numerointisarjan;
- kirjausrivit, kohdennukset ja tase-eräviittaukset;
- liitteiden yhdistämisen tositteeseen;
- laskujen tuoterivit;
- muutosmerkinnän `Tositeloki`-tauluun.

Rahakirjaukset tallennetaan `Vienti`-tauluun kokonaisina sentteinä. Liitteet tallennetaan `Liite`-tauluun sisältöineen ja SHA-256-tarkistussummineen. Useissa tauluissa on lisäksi JSON-kenttä täydentäville tiedoille.

Kitsas avaa paikallisen tietokannan WAL-tilassa ja normaalissa ohjelmaversiossa käyttää myös `EXCLUSIVE`-lukitustilaa. Tämä on huomioitava rinnakkaisessa käytössä ja aktiivisen kannan varmistuksessa.

Lähteet: [SQLiteModel](../../kitsas/sqlite/sqlitemodel.cpp), [TositeRoute](../../kitsas/sqlite/routes/tositeroute.cpp), [LiitteetRoute](../../kitsas/sqlite/routes/liitteetroute.cpp) ja [tietokantaskeema](../../kitsas/sqlite/luo.sql).

### 4. Pilvirajapinta

Pilvikäytössä sama kyselykerros muodostaa HTTP-pyyntöjä. `PilviKysely` lähettää JSONia ja käyttää Bearer-tunnistetta. Liitteet voidaan lähettää tiedostosisältönä.

Repo sisältää pilven asiakastoteutuksen. Se osoittaa, miten työpöytäohjelma kutsuu palvelua, mutta lähdekoodin kirjoituspyynnöt eivät yksin muodosta dokumentoitua, ulkopuolisille luvattua integraatiosopimusta.

Kitsaan julkinen API-kuvaus käsittelee tietojen lukemista. Kitsaan sivujen mukaan kirjautumisen ja uudemman rajapinnan dokumentaatio on saatavilla pyynnöstä.

Lähteet: [PilviKysely](../../kitsas/pilvi/pilvikysely.cpp), [julkinen API-kuvaus](https://kitsas.fi/api-docs.html) ja [Kitsaan kuvaus tietojen siirtämisestä](https://kitsas.fi/ehdot/datakuvaus/).

### 5. Raportit ja arkistointi

Työpöytäsovellus muodostaa raportit ja kirjanpitoarkiston omalla koodillaan käyttäen kirjanpidon tietoja. Esimerkiksi pääkirjan laatija hakee saldoja ja vientejä yhteisen kyselykerroksen kautta.

Tietokantayhteys mahdollistaa omat laskelmat, mutta se ei yksin tarjoa valmista toimintoa Kitsaan tilinpäätös-PDF:n tai arkiston muodostamiseen.

Lähteet: [raportin laatijan valinta](../../kitsas/raportti/raportinlaatija.cpp), [pääkirjan laatija](../../kitsas/raportti/laatijat/laatijanpaakirja.cpp) ja [arkistoija](../../kitsas/arkistoija/arkistoija.cpp).

## Luonnoksen työpöytäkoe

[Tiketin #4](https://github.com/satukoskinen/kitsas-mcp/issues/4) koe käyttää Kitsasta 5.12 (forkin lähtökohta `fa34d151`, skeema 24), Debian 13 arm64:ää ja Qt 6.8.2:ta. **Luonnos, sen viennit ja alkuperäinen liite tallentuivat kantaan heti.** Tammikuun kirjattu saldo, päiväkirja, pääkirja, ALV-laskelma ja avoimet erät muuttuivat vasta Valmis-toiminnolla.

### Toistaminen

Aja repon juuresta paikallisella Linux-kontteja ajavalla Docker-palvelulla. Nix-ympäristö tarjoaa Docker-asiakkaan. Jos se on jo asennettu, komento on `bash tests/drafts/run.sh`.

```sh
nix develop .#desktop-tests -c bash tests/drafts/run.sh
```

[Ajuri](../../tests/drafts/run.sh) käyttää [työpöytäkokeen kuvaa](../../tests/desktop/Dockerfile). Se linkittää [testiohjaimen](../../tests/drafts/probe.cpp) Desktopin käännettyihin objekteihin [erillisellä koontiohjeella](../../tests/drafts/probe.mk). Koe ajetaan ilman verkkoa ja isäntäkoneen hakemistojakoja. [Testi](../../tests/drafts/exercise.py) tarkistaa eristyksen ja tyhjän viimeksi avattujen listan ennen käynnistystä. Se luo [synteettisestä esimerkistä](../mcp/ESIMERKKI.md) jokaiselle tapaukselle oman kopion ja tarkistaa lopuksi lähtötiedoston tavut.

Ohjain syöttää viennit kirjausnäkymän tositemalliin ja käyttää näkymän liitetoimintoa, tallennuspainikkeita ja poistokomentoa. Tallennusten välillä Desktop suljetaan ja kopio avataan uudessa prosessissa. Avattu luonnos muokataan vaihtamalla sen otsikko. Muokatusta luonnoksesta tehdään erilliset kopiot poistoon ja viimeistelyyn. Jokaisen viiden vaiheen mittaus ja tilikauden lukitseminen tehdään vielä omassa kopiossaan.

### Tulokset

Tapahtumapäivä on 4.1.2027, pankkitilin 1910 alkusaldo 1 000,00 € ja mittausjakso tammikuu 2027. Kaikissa kolmessa tapauksessa käytetään muistiotositetta ja yhtä synteettistä PDF-liitettä. ALV-tapauksessa otetaan lisäksi käyttöön asetus `AlvVelvollinen=ON`.

| Tapaus ja viennit | Pankkisaldo, kun tosite on valmis | Päiväkirjan ja pääkirjan tapahtumarivejä kummassakin | Maksettava ALV | Avoin saaminen |
|---|---:|---:|---:|---:|
| Palvelumaksu, debet 8560 ja kredit 1910, 12,60 € | 987,40 € | 2 | 0 € | 0 € |
| Verollinen myynti, debet 1910 125,50 €, kredit 3000 100 € ja 2939 25,50 € | 1 125,50 € | 3 | 25,50 € | 0 € |
| Avoin erä, debet 1701 ja kredit 3000, 100 € | 1 000,00 € | 2 | 0 € | 100 € |

Ennen luontia, luonnoksen uudelleenavauksessa, otsikon muutoksen jälkeen ja poistetussa haarassa pankkisaldo oli 1 000,00 €. Kummassakaan raportissa ei näkynyt testivientejä. Maksettava ALV oli 0 € ja avoimia eriä oli nolla. Raporteista laskettiin testiselitteen esiintymät CSV-tulosteissa. ALV mitattiin [AlvLaskelmasta](../../kitsas/alv/alvlaskelma.cpp#L684) ja myyntisaaminen [avoimien erien kyselystä](../../kitsas/sqlite/routes/eraroute.cpp#L35). Koe ei kata laskun lähettämistä, suorituksen kohdistamista tai veroilmoituksen antamista.

| Toiminto | Tositerivin tila | Tunniste | Tietokannan sisältö |
|---|---|---|---|
| Luonti ja uudelleenavaus | 50 | 0 | Sisäinen id 2, viennit ja yksi PDF |
| Otsikon muutos | 50 | 0 | Sama id, uusi otsikko ja samat liitetavut |
| Poisto | 0 | 0 | Tositerivi, viennit ja liite säilyivät |
| Valmis | 100 | 1 | Sama id, numeroitu tosite ja yksi liite |

[Poisto](../../kitsas/sqlite/routes/tositeroute.cpp#L169) muuttaa tilaa. Pelkkä rivin tai liitteen löytyminen ei osoita aktiivista luonnosta. [Numerointi](../../kitsas/sqlite/routes/tositeroute.cpp#L221) on erotettava pysyvästä tunnistamisesta.

**Tilikauden sai lukittua myös luonnoksen ollessa kesken.** [Tilinpäätösdialogin](../../kitsas/arkisto/tilinpaattaja.cpp#L126) lukituspainike oli käytössä jokaisessa 15 mittauksessa. Ohjain hyväksyi varoitukset, vahvisti lukituksen ja kieltäytyi arkiston muodostamisesta. Asetus `TilitPaatetty` muuttui arvoon `2027-12-31`. Koe koskee paikallista tilikauden lukitusta. Keskeneräisten luonnosten käsittely lukituksen jälkeen ja muut kausilukot vaativat erillisen kokeen.

### Kokeen rajoitukset

Testiohjaimen varhaisessa versiossa liite lisättiin suoraan `LiitteetModel::lisaa`-kutsulla ja kirjausnäkymää käytettiin ilman sen normaalia alustusta. Palvelumaksun luonnoksen tallennuksen jälkeen prosessin odotettiin sulkeutuvan normaalisti, mutta kahdessa ajossa havaittiin muistinhallintavirhe (`corrupted double-linked list` tai `double free or corruption`). Voit tutkia havaintoa eristetyssä koontiversiossa jättämällä ohjaimen `form->tyhjenna()`-kutsun pois ja korvaamalla `form->lisaaLiiteDatasta`-kutsun mallin `lisaa`-kutsulla samoilla PDF-tavuilla ja nimellä. Lisää tätä varten otsaketiedosto `liite/liitteetmodel.h`.

Lopullinen koe alustaa näkymän ja käyttää sen omaa liitepolkua. Kaksi kokonaista ajoa valmistui ilman kyseistä virhettä. Uusinta-ajossa kaikki 15 vaihetta läpäisivät myös vientien sisältö- ja liitetiivistetarkistukset. Koe odottaa valmistumista sovelluksen tilan ja signaalien perusteella.

Kitsaan 5.12 paikallinen `LiitteetRoute::byteArray()` palauttaa avaimen `liite`, mutta `Liite::tallennettu()` lukee avaimen `liiteId`. Tunnisteeksi jää 0. Tällöin `Liite::~Liite()` voi vapauttaa saman osoittimen, jonka `LiiteCache::lisaaTallennettu()` tallensi välimuistiin. Välimuistin tyhjennys voi käsitellä jo vapautettua muistia. Avainristiriita näkyy lähdekoodissa. Kaatumisen syy on vielä vahvistettava muistijäljityksellä (#60). Vältä automaatiossa viivästettyä `lisaa()`-polkua siihen asti.

Koe tarkisti tasetilin 1910. Tulostilin, esimerkiksi 8560:n, saldohaku alku- ja loppupäivällä käyttää eri haaraa. Siinä `SaldotRoute::get()` kohdistaa jälkimmäisen `arg()`-kutsun päivämäärään ja jättää SQL-lauseen loppuheittomerkin pois (#61). Varmista erikseen, että haku palauttaa kauden summan. Kumpaakaan poikkeamaa ei ole toistettu alkuperäisellä julkaisubinäärillä.

### Johtopäätökset automaatiolle

- Käytä nykyistä tositemallia ja tarkistuksia. [Valmis](../../kitsas/kirjaus/kirjauswg.cpp#L279) sisältää käyttäjän vahvistuksia. Erota vain automaation tarvitsema tarkistus käyttöliittymästä ja palauta epäselvyys virheenä. Pakota luonnostila Desktopissa.
- Tarkista avoin kausi uudelleen tallennettaessa ja näytä käyttäjälle keskeneräiset työt ennen lukitusta. Kokeen perusteella ei voi luottaa siihen, että luonnos itsessään estäisi lukituksen.
- Tarkista omistajuus, tila ja versio ennen korjausta. Säilytä tieto käyttäjän poistosta, jotta samaa työtä ei luoda vahingossa uudelleen.
- Todenna erikseen liitteen ja tositteen yhteinen peruminen sekä SQL-virheet. [Liitteen kohdistus](../../kitsas/sqlite/routes/tositeroute.cpp#L397) ja [vahvistus](../../kitsas/sqlite/routes/tositeroute.cpp#L432) eivät tarkista kaikkia paluuarvoja. Onnistunut normaalitapaus ei osoita katkoturvallisuutta.

## Havainnot jatkokehitystä varten

Paikallinen [SQLiteModel](../../kitsas/sqlite/sqlitemodel.cpp#L174) pyytää yksinomaista lukitusta normaalissa julkaisuversiossa. Synteettisessä SQLite 3.43.2 -kokeessa WAL-tilassa toinen yhteys samassa prosessissa sai virheen `database is locked` myös vahvistuksen jälkeen. Aktiivinen yhteys sai tiedot luettua. Koe koski SQLitea, ei valmista IPC-integraatiota.

Pelkkä `TositeRoute`-kutsu ohittaisi osan `Tosite`-mallin ja muiden kerrosten tarkistuksista. Mallin käyttöliittymädialogit vaikeuttavat sääntöjen testaamista erillään käyttöliittymästä.

## Tositeluonnokset ja Valmis

Kitsaan [tiloissa](../../kitsas/model/tosite.h#L85) kierron HYVAKSYTTY (40), LUONNOS (50) ja KIRJANPIDOSSA (100) ovat eri asioita. [Kirjausnäkymä](../../kitsas/kirjaus/kirjauswg.cpp#L102) tarjoaa tavallisen tositteen viimeistelyyn [Valmis-toiminnon](../../kitsas/kirjaus/kirjauswg.cpp#L279). Toiminnot riippuvat myös [oikeuksista](../../kitsas/kirjaus/kirjauswg.cpp#L515).

[Paikallinen tallennus](../../kitsas/sqlite/routes/tositeroute.cpp#L200) kirjoittaa luonnoksen samaan kantaan. Puuttuvan tilan oletus on KIRJANPIDOSSA. [Saldokyselyssä](../../kitsas/sqlite/routes/saldotroute.cpp#L54) on tilarajaus. Yhdestä kyselystä ei voi päätellä kaikkien raporttien tai kauden sulkemisen käyttäytymistä.

## Liitteiden tulkinta

[Ensimmäisen liitteen automaattinen tuonti](../../kitsas/liite/liitteetmodel.cpp#L199) riippuu muun muassa siitä, onko kyse tilioterivistä. Pilvikirjanpidossa PDF ja OCR-asetuksen ollessa käytössä JPEG voivat mennä palvelimen käsittelyyn tallennettaessa.

- [CSV ja TITO](../../kitsas/liite/liitteetmodel.cpp#L455) ohjataan muodon mukaiselle lukijalle ja tiliotetiedot tuontitulkille. Kaikki CSV-tiedostot eivät ole tiliotteita.
- [PDF-tuonti](../../kitsas/liite/liitteetmodel.cpp#L433) hyödyntää [Qt:n sivulta lukemaa tekstiä](../../kitsas/tuonti/pdf/pdftiedosto.cpp#L34). Kuvana tallennetut merkit eivät muutu tekstiksi tällä kutsulla.
- Myös **paikallisessa kirjanpidossa** [JPEG-haara](../../kitsas/liite/liitteetmodel.cpp#L465) voi käyttää OCR-asetuksen ja voimassa olevan tilauksen perusteella [etäpalvelua](../../kitsas/tuonti/tesseracttuonti.cpp#L45). TesserActTuonti-nimi ei tarkoita paikallista tunnistusta. Palautetusta tekstistä [etsitään kenttiä](../../kitsas/tuonti/tesseracttuonti.cpp#L65). Tämä ei osoita tunnistuksen tarkkuutta eikä skannattujen PDF-tiedostojen yleistä tukea.
- [Finvoice-tuonti](../../kitsas/liite/liitteetmodel.cpp#L477) voi lähettää tunnistetun XML-aineiston voimassa olevalla tilauksella palvelun `/tojson`-osoitteeseen myös paikallisessa kirjanpidossa. Estä automaatiossa ulkoiset tuontikutsut myös välittömän liittämisen yhteydessä. Havainto perustuu lähdekoodiin.
