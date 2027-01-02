# Kitsas-MCP:n tavoitearkkitehtuuri

Tämä on suunnitelma. [Kitsas 5.12:n katselmointi](../kitsas/ARKKITEHTUURIKATSELMOINTI.md) kuvaa nykyisen toiminnan. Ensimmäinen versio tukee tavallisia paikallisia tositteita. Käyttäjä näkee avustajan työn Kitsaan omissa luonnoksissa ja antaa palautetta keskustelussa.

**Luonnoksen tallentaminen muuttaa avointa kirjanpitoa heti.** Käyttäjä päättää erikseen, saako avustaja valmistella luonnoksia ja milloin kukin tosite on valmis. Kuukauden käsittely voi jäädä kesken minkä tahansa tositteen jälkeen.

### Ensimmäisen kokeen rajaus

[Ensimmäinen MCP-kokeilu](ROADMAP.md#työjono-ja-ensimmäinen-mcp-kokeilu) osoittaa yhteyden ja yhden luonnoksen luomisen kertakäyttöisessä testikopiossa. Desktop tarkistaa kopion vastaavuuden muuttumattomaan synteettiseen lähtöaineistoon ennen kirjoitusta. Tämä lähtöaineisto toimii kokeen palautuspisteenä. Keskeneräinen toteutus ei saa käsitellä käyttäjän omia kirjanpitoja. Alla kuvattu kokonainen työnkulku ja sen turvallisuusehdot koskevat uudelleen käytettävää kirjanpitoa.

## Automaatiorajapinta

```mermaid
flowchart LR
    U[Käyttäjä] -->|Antaa aineiston tai lukuoikeuden| A[Avustaja]
    A <--> L[Omat lukutyökalut ja itse hostattu malli]
    A <--> M[Paikallinen MCP-sovitin]
    M <--> C[CLI]
    C <-->|Paikallinen IPC| D[Desktopin IPC-palvelin]
    D <--> K[Kitsaan tarkistukset ja tallennus]
    K <--> B[(Avoin paikallinen kirjanpito)]
    U <--> G[Kitsaan käyttöliittymä]
    G <--> K
```

### Yhteys käynnissä olevaan Kitsaaseen

Käyttäjä käynnistää Desktopin ja avaa kohteen. CLI toimii myös itsenäisesti. MCP muuntaa työkalukutsut CLI-pyynnöiksi ja välittää vastaukset. Vain Desktop omistaa kirjanpitoyhteyden. Yhteysvirhe pysäyttää työn. CLI ei avaa SQLitea eikä ota yhteyttä pilveen.

Desktopin paikallinen palvelin käyttää käyttöjärjestelmän suojaamaa kanavaa (Unix-socket tai Windowsin nimetty putki). Desktop todentaa asiakkaan, sitoo istunnon avattuun tiedostoon ja tarkistaa joka kutsulla käyttäjän oikeuksien ja annettujen lupien leikkauksen. Kohteen sulkeminen, vaihto tai luvan peruminen katkaisee istunnon. Hylkää myöhäiset vastaukset. Sama yritystunnus tai tiedostosta kopioitu UID ei yksilöi kohdetta.

Kitsas Core tarkoittaa yhteistä sovelluslogiikkaa. Hyödynnä nykyistä tositemallia, tarkistuksia ja yhteyskerrosta. Jos dialogi estää yhteisen tarkistuksen käytön, erota kyseinen tarkistus ja testaa myös käsin kirjaaminen. Pidä tallennustavan erityispiirteet yhteyskerroksessa.

## Aineisto ja työjakso

Käyttäjä antaa avustajalle tiedostot tai rajaa sen lukuoikeuden esimerkiksi tammikuun kansioon. Avustaja vastaa lukemisesta, tunnistuksesta, tulkinnasta ja täsmäytyksestä. Käyttäjä voi toimittaa uusia kuitteja samaan työhön. Desktopissa ei valita yksittäisiä kuvia. Kirjanpidon luku- ja kirjoitusluvat myönnetään erikseen.

Työjakso tarkoittaa yhtä käyttäjän aloittamaa valmistelutehtävää samassa kirjanpidossa, esimerkiksi tammikuun käsittelyä. Desktop antaa sille pysyvän tunnisteen kirjoitusluvan yhteydessä. Keskustelun tai istunnon vaihto ei aloita uutta työjaksoa. Tarkista jatkettaessa kohde, lupa, varmistus ja keskeneräiset työt. Käyttäjä päättää työjakson valmistuttuaan tai keskeyttäessään työn pysyvästi.

## Yhden luonnoksen elinkaari

1. Avustaja lukee aineiston ja sallitut kirjanpitotiedot, täsmäyttää rivit ja pyytää epävarmoista kohdista lisätiedot. [Rajapinnat](RAJAPINNAT.md) kuvaavat alkuperäisen liitteen siirron.
2. Ennen työjakson ensimmäistä kirjoitusta Desktop luo ja tarkistaa palautuspisteen. Uusi työjakso tai vaihtunut kohde vaatii uuden varmistuksen. Jos kanta muuttuu varmistuksen ja ensimmäisen kirjoituksen välissä, keskeytä ja uusi varmistus. Varaa tila myös liitteille.
3. Desktop validoi sallitut kentät, tilit, kauden, summat sentteinä ja liitteiden todellisen sisällön. Se määrää itse tilaksi täsmälleen LUONNOS (50). Hylkää asiakkaan tila, numerointi, vieraat vienti- ja liitetunnisteet sekä sivuvaikutuksia käynnistävät toiminnot. Estä automaattinen ulkoinen tuonti myös liitettä lisättäessä.
4. Tallenna yksi tosite vienteineen, liitteineen ja operaation tunnistetietoineen yhtenä kestävänä muutoksena. Tarkista tulos lukemalla se uudelleen. Tämä on toteutusehto, jonka toteutuminen pitää osoittaa katkotesteillä ennen kirjoitusten sallimista.
5. Käyttäjä avaa luonnoksen Kitsaassa. Chat-palaute käynnistää uuden haun ja tarvittaessa rajatun korjauksen. Käyttäjä voi myös korjata itse, poistaa luonnoksen tai valita **Valmis**. Kierron Hyväksytty-tila ei osoita kirjausta.
6. Avustaja hakee tilan käyttäjän pyynnöstä ja aina keskustelua jatkettaessa. Vasta tunnistetun tositteen tarkistettu KIRJANPIDOSSA-tila (100) osoittaa tässä työnkulussa kirjauksen. Poissaolo luonnoslistalta ei riitä.

## Muutosten suoja

Skeemassa 24 ei ole tositteen versiosaraketta eikä yleistä muutoslaskuria. Ratkaise #14:ssä, säilyvätkö omistaja, työjakso, versio ja operaation avain tuloksineen tositteen JSONissa ja lokissa vai tarvitaanko oma taulu samassa kannassa. Vaadi yhteinen transaktio tositteen kanssa. Testaa ennen #16:ta myös alkuperäisen Kitsaan tallennus ja varmistuksesta palautus (#8).

Varmistuksen jälkeen tarkista lähtötila kirjoituslukon alla (#11). SQLite-yhteyden `PRAGMA data_version` ei yksin tunnista saman yhteyden kirjoituksia. Kokeile kaikkien Desktopin kirjoitusten sarjallistamista ja niiden mukana päivittyvää muutoslaskuria. Uusi varmistus myös uudelleenavauksen jälkeen. Mittaa jo tässä vaiheessa suuren synteettisen aineiston varmistusaika ja muistihuippu ennen laajempaa koetta (#52).

Desktop säilyttää pysyvän sidoksen kohteen, valtuutetun asiakkaan, työjakson, lähderivin ja syntyneen tositteen välillä. Selvitä ensin, riittävätkö Kitsaan metatiedot ja tositeloki sidoksen säilyttämiseen myös poistossa ja uudelleenavauksessa. Istunto on tilapäinen. Uusi istunto vaatii saman asiakkaan tunnistuksen ja käyttäjän luvan. Chat-historia, selite tai tositenumero ei osoita omistajuutta.

Sarjallista tarkistus ja tallennus muiden kirjoitusten kanssa. Vertaa pyynnön versiota sekä viimeksi avustajan tallentamaa versiota nykyiseen tositteeseen vienteineen ja liitteineen. Myös käyttäjän muokkaus ja poisto on havaittava. Uudelleenluku ei anna avustajalle oikeutta ylikirjoittaa käsin muutettua luonnosta. Jos jatkuvuutta ei voi osoittaa esimerkiksi palautuksen jälkeen, estä muutos. Avustajalla ei ole poisto- tai viimeistelytoimintoa.

### Avoimen luonnoksen suojaaminen

Desktop tarkistaa saman tositteen kaikki avoimet näkymät juuri ennen avustajan korjausta. Huomioi myös aktiiviseen kenttään kirjoitettu teksti ja keskeneräinen liitteen tallennus. Jos käyttäjällä on tallentamattomia muutoksia, palauta `DRAFT_IN_USE` ja säilytä syöte. Jo tallennettu käyttäjän muutos antaa `CONFLICT` myös uuden haun jälkeen.

Jos näkymä on muuttamaton, sovita tallennus ja näkymän päivitys yhteen niin, ettei väliin tuleva syöte katoa. Päivitä näkymä vasta vahvistetun tallennuksen jälkeen ja näytä ilmoitus ”Avustaja päivitti luonnosta”. Jos turvallinen päivitys ei onnistu, säilytä käyttäjän syöte ja merkitse näkymä vanhentuneeksi.

Vertaa ladattua versiota tallennettuun versioon samassa transaktiossa muutoksen kanssa myös käyttäjän tallentaessa, poistaessa tai valitessa Valmis. Vanhentuneesta näkymästä ei saa kirjoittaa. Säilytä keskeneräinen työ ja pyydä käyttäjää tarkistamaan uusin versio ennen jatkamista.

## Keskeytys ja palautuminen

Avustaja vertaa aineistoaan Desktopin palauttamiin töihin ja erottaa valmistuneet, epäselvät ja aloittamattomat rivit. Selvitä epäselvä tulos [operaatioavaimella](RAJAPINNAT.md#turvallinen-uusinta). Säilytä lähteet erillään irrallisista liitteistä, jotka Kitsas voi poistaa suljettaessa.

Tavallinen peruminen tapahtuu tarkistamalla ja poistamalla halutut luonnokset yksitellen Kitsaassa. Säilytä käyttäjän muutokset ja myöhemmät tositteet. Jo kirjattu virhe käsitellään Kitsaan korjausmenettelyllä. Avustaja ei palauta varmistusta.

Varmista avoin kanta johdonmukaisena tilannekuvana Desktopin yhteyden kautta. Tarkista eheys, kohde ja vastaavuus ennen kirjoitusta. Jos tarkistus epäonnistuu, keskeytä. Palauta tarvittaessa erilliseen tiedostoon, säilytä nykyinen kanta, vertaa myöhempiä tapahtumia ja sovita erot käyttäjän kanssa ennen käyttöönottoa. Tarkista myös arkistopolku. Mitätöi vanhat istunnot ja selvitä avoimet operaatiot uudelleen.

Näytä varmistusten sijainti, koko ja tarkistusajankohta. Käyttäjä hallitsee säilytystä. Suojaa viimeinen toimiva kopio. Sivuta haut ja käsittele liitteet osissa. Täysvarmistus vaatii aikaa ja levytilaa myös silloin, kun muistissa käsitellään vain yhtä tositetta.
