# Kitsas-MCP:n käyttöönotto

Tämä on suunniteltu käyttäjäpolku. Asennuspaketteja ei ole vielä julkaistu.

| Toiminto | Pilottijulkaisu | Ensimmäinen tuotantojulkaisu |
|---|---|---|
| Ehdotusten valmistelu, katselmointi ja korjaaminen | Vain esimerkkiaineistolla | Myös tuetussa paikallisessa kirjanpidossa |
| Hyväksy ja kirjaa | Ei käytössä | Kitsas tarkistaa varmistuksen ennen tallennusta |
| Pilvikirjanpito avustajan kanssa | Ei tuettu | Ei tuettu |

Pilotissa käytä kaikissa seuraavissa vaiheissa esimerkkikirjanpitoa ja synteettisiä tositteita.

## Asennus ja ensimmäinen kokeilu

Käyttäjä asentaa tämän forkin Kitsas-version. Pakettiin kuuluvat työpöytäsovellus, CLI, paikallinen MCP-sovitin ja tarvittavat Qt-kirjastot. Kirjausehdotukset-näkymä kuuluu tähän versioon. Käsin kirjaamista voi jatkaa ilman avustajaa.

Jakelutavoiksi suunnitellaan Linuxille AppImagea, macOS:lle DMG-pakettia ja Windowsille asennusohjelmaa. Julkaisussa kerrotaan testatut Kitsas-, tietokanta- ja käyttöjärjestelmäversiot, allekirjoitusten tila sekä rinnakkaisasennuksen ohjeet. Asennus ei vaihda tiedostojen oletusavaajaa käyttäjän tietämättä.

1. Käynnistä Kitsas. Avaa mukana tuleva Esimerkki Osuuskunta ja tutustu Kirjausehdotukset-näkymään. Kokeile ehdotuksen korjaamista ja hylkäämistä.
2. Valitse paikallinen kirjanpito, aineistokansio ja palautuspisteiden sijainti. Tarkista tiedostopolku, yritys, Y-tunnus, tilikaudet ja yhteensopivuus. Tuntematon skeema keskeyttää käyttöönoton.
3. Tarkista, mitä tietoja avustaja saa lukea. Paikallinen MCP-yhteys ei yksin takaa, että avustajan käsittelemät tiedot pysyvät koneella. Jos avustajan pääsyä kirjanpitoon, hyväksyntöihin ja varmistuksiin ei saada rajattua, käytä vain esimerkkiä.
4. Salli paikallinen automaatio Kitsaassa ja valitse tuettu avustaja. Kopioi Kitsaan muodostama stdio-asetus avustajan MCP-asetuksiin. Sovellus muodostaa asennuspolun ja argumentit erikseen ja tarjoaa uuden asetuksen, jos ohjelma siirtyy.
5. Hyväksy avustajan yhteys ja valitse sille sallitut toiminnot Kitsaassa. Pyydä avustajaa näyttämään valittu yritys ja tilikausi. Varmista aktiivinen profiili Kitsaassa. Avustaja ei voi vaihtaa kirjanpitoa.

## Mitä avustaja saa nähdä?

Valitse aineisto Kitsaassa. Avustaja pyytää tiedostot Kitsaalta tunnisteilla. Älä anna avustajalle yleistä pääsyä kirjanpitokansioon. Tarkista myös käyttämäsi avustajapalvelun tietojenkäsittelyehdot.

| Tiedot | Suunniteltu rajaus |
|---|---|
| Yritys, tilikaudet ja tilikartta | Valitun kirjanpidon tiedot yhteysluvan rajoissa |
| Aiemmat tositteet, saldot ja pankkitapahtumat | Vain myönnetyillä lukuoikeuksilla |
| Valitut tiliotteet ja kuitit | Vain erikseen sallittu aineisto, myös siitä poimittu teksti |
| Aiemmat liitteet | Erillinen lupa |
| Keskeneräiset kommentit, kirjautumistunnukset ja varmistusten sisältö | Ei välitetä avustajalle |

## Yhteys avustajaan

Pidä Kitsas käynnissä ja käsiteltävä kirjanpito auki avustajan työskentelyn ajan. Jos Kitsas ei ole käynnissä, avaa se itse ja valitse kirjanpito. Avustaja käyttää komentorivityökalua automaattisesti.

Kirjanpidon vaihtaminen, sulkeminen tai uloskirjautuminen katkaisee istunnon. Valitse haluamasi kirjanpito ja vahvista yhteys uudelleen. Avustaja ei siirry automaattisesti käsittelemään toisen yrityksen tietoja. Voit perua yhteysluvan Kitsaassa milloin tahansa.

## Kuukauden katselmointi

Pyydä avustajaa valmistelemaan tammikuun kirjaukset tiliotteesta ja kuiteista. Avaa Kitsaassa **Kirjausehdotukset** ja valitse erä. Ehdotukset tallentuvat erikseen, joten ne eivät muuta kirjanpidon saldoja tai raportteja.

| Tarkista | Esimerkki |
|---|---|
| Lähde | Tammikuun tiliote, pankin palvelumaksu 4.1. |
| Ehdotetut viennit | Debet 8560 ja kredit 1910, kumpikin 12,60 € |
| Vaikutus | Pankkisaldo 1 000,00 € → 987,40 €. Erotus tiliotteeseen 0,00 €. |
| Perustelu | Avustaja ehdottaa palvelumaksulle rahaliikenteen kulutiliä. |

Avaa lähde tositteen viereen. Tarkista päivämäärä, tilit, summat ja ALV-käsittely. Käy läpi myös puuttuvat liitteet, mahdolliset kaksoiskirjaukset ja kohdistamattomat rivit.

- **Tallenna ja jatka myöhemmin** säilyttää kommenttisi luonnoksina. Voit kommentoida yksittäistä tositetta tai koko erää. Avustaja ei näe keskeneräisiä kommentteja.
- **Lähetä korjauspyynnöt** antaa avustajan luettavaksi kaikki kyseiselle versiolle lähettämäsi kommentit.
- **Hylkää** sulkee erän ja säilyttää lähdeaineiston. Voit hylätä tallennetun erän myös korjauspyynnön lähettämisen jälkeen tai kesken valmistelun. Myöhemmin saapuva korjaus ei avaa hylättyä erää uudelleen.
- **Hyväksy ja kirjaa** koskee koko näytettyä versiota. Toiminto on käytössä vasta kirjaavassa julkaisussa. Tarkista kohde ja täsmäytys vielä ennen hyväksyntää.

## Korjausten jatkaminen

Jos avustaja odottaa vastaustasi, se voi jatkaa heti lähetettyäsi korjauspyynnöt. Jos odotus on päättynyt tai palaat asiaan myöhemmin, avaa sama kirjanpito, varmista yhteys ja pyydä avustajaa esimerkiksi näin:

> Tarkista tammikuun erän tila ja käsittele lähettämäni korjauspyynnöt.

Voit jatkaa myös uudessa keskustelussa. Kitsas säilyttää palautteen ja versiohistorian. Kun korjattu ehdotus on valmis, avaa se Kitsaassa ja vertaa muutoksia edelliseen versioon. Voit myös palauttaa aiemman ehdotuksen uudeksi versioksi.

Hyväksynnän jälkeen Kitsas huolehtii kirjaamisesta, vaikka avustaja ei olisi käynnissä. Tarkista onnistuminen kuitista. Pelkkä **Hyväksytty**-tila ei vielä osoita, että erä on kirjattu.

## Jos jokin muuttuu tai keskeytyy

Jos lähtötiedot vanhenevat tai ehdotus vaihtuu, tarkista muutokset ja hyväksy uusi versio. Jos varmistus epäonnistuu, korjaa ilmoitettu ongelma ennen uutta yritystä. Varmistuksen jälkeen Kitsas kirjaa koko erän kerralla.

Avaa katkoksen jälkeen sama erä. Kitsas selvittää, onnistuiko tallennus. Odota tulosta ennen uutta yritystä. Kuitista näet tositenumerot ja palautuspisteen. Jos tulos on epäselvä, automaattinen uusinta estetään.

Jos huomaat virheen myöhemmin, avaa tuontihistoria. Voit palauttaa varmistuksen erilliseen tiedostoon ja verrata sitä nykytilaan. Tarkista myöhemmät kirjaukset ennen korjaamista. Ehdotuksen aiempaan versioon palaaminen ei peru jo tehtyä kirjausta.

## Ongelmatilanteet

| Tilanne | Toimi näin |
|---|---|
| Kitsas ei vastaa | Avaa Kitsas ja oikea kirjanpito. Tarkista automaation asetus, yhteyslupa ja avustajan käyttämä ohjelmapolku. |
| Kirjanpito vaihtui tai lupa vanheni | Keskeytä työ, tarkista yritys ja vahvista yhteys uudelleen. |
| Ehdotus on vanhentunut tai liite puuttuu | Lisää puuttuva aineisto, pyydä lähtötietojen tarkistusta ja katselmoi uusi versio. |
| Uusi versio ehti katselmointiin | Tarkista erot ennen hyväksymistä. Aiemman version hyväksyntä ei siirry. |
| Varmistuslevy puuttuu tai on täynnä | Liitä levy, vapauta tilaa tai valitse uusi varmistuskansio. Tarkista erän tila ennen jatkamista. |
| Tuonnin tulos jäi epäselväksi | Tarkista tuontihistoria. Älä lähetä samaa erää uudelleen. Jos ristiriita säilyy, pyydä apua ennen jatkamista. |

## Tietojen säilytys

Kitsas tallentaa ehdotukset ja kommentit kirjanpitokohtaiseen työtilaan sovelluksen omassa tietohakemistossa. Voit sulkea ohjelman ja sammuttaa koneen tallennettuasi katselmoinnin. Hylätty erä jää historiaan. Alkuperäiset kuitit säilyvät käyttäjän kansiossa. Työtilan siirtämistä toiselle koneelle ei tueta ensimmäisessä versiossa.

Kirjanpidon varmistus ja työtilan varmistus ovat erillisiä. Tarkista palautuspisteiden sijainti ja levytilan käyttö varmistusten hallinnasta. Automaattinen poisto on oletuksena pois käytöstä. Viimeinen tarkistettu palautuspiste suojataan poistamiselta.

## Päivitys ja yhteyden poistaminen

Tarkista keskeneräinen erä uudelleen, jos kirjauslogiikka vaihtui päivityksessä. Poista yhteys poistamalla avustajan MCP-asetus ja irrottamalla paikallinen profiili Kitsaassa. Ehdotusten siivous säilyttää alkuperäisen kirjanpidon, lähteet ja varmistukset.

Sovelluksen poistossa on tarkoitus säilyttää käyttäjän kirjanpito, aineistot, työtilat ja varmistukset. Työtilan poistaminen on erillinen valinta. Tarkista ennen poistoa, tarvitsetko keskeneräisiä ehdotuksia tai kommentteja.

Katso myös [toteutusvaiheet](ROADMAP.md#toteutusvaiheet) ja [tallennus ja palautuminen](TAVOITEARKKITEHTUURI.md#tallennus-ja-palautuminen).
