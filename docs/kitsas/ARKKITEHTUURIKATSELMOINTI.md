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
