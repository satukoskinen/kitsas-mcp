# Kitsas-MCP:n tavoitearkkitehtuuri

**Avustaja valmistelee, käyttäjä hyväksyy ja Kitsas kirjaa.**

Kirjausehdotukset säilyvät erillisessä SQLite-tietokannassa. Käyttäjä katselmoi ne tämän forkin Kitsas-työpöytäsovelluksessa. Koko kirjanpitoa ei kopioida valmistelua tai korjauskierroksia varten.

Tämä dokumentti kuvaa forkkiin suunnitellun ratkaisun. [Kitsaan arkkitehtuurikatselmointi](../kitsas/ARKKITEHTUURIKATSELMOINTI.md) kuvaa alkuperäisen sovelluksen. Katso myös [rajapintasopimukset](RAJAPINNAT.md), [käyttäjän työnkulku](KAYTTOONOTTO.md) ja [kehitysvaiheet](ROADMAP.md).

## Keskeiset käsitteet ja vastuut

**Kitsas Core** on käyttöliittymästä ja kirjanpidon tallennustavasta riippumaton C++-kirjasto. **Kirjauspalvelu on yksi sen osista.** Ydin voi käyttää Qt Corea ja Qt SQL:ää ilman ikkunoita. Se palauttaa tarkistustulokset rakenteisina. Työpöytäsovellus näyttää tulokset ja pyytää käyttäjän hyväksynnän.

| Kitsas Coren osa | Vastuu |
|---|---|
| Kirjanpidon lukupalvelu | Tunnistaa kirjanpidon ja hakee tilikaudet, tilit, saldot ja tositteet muuttamatta kirjanpitoa. |
| Ehdotusten hallinta | Säilyttää ehdotukset, niiden versiot ja korjauspyynnöt erillisessä tietokannassa. Pyytää kirjauspalvelulta tarkistukset tallentamatta tositteita kirjanpitoon. |
| Kirjauspalvelu | Tarkistaa yhden tositteen ja tallennettaessa numeroi sen sekä tallentaa sen viennit, liitteet ja lokimerkinnät kutsujan transaktiossa. |
| Kirjauserien hallinta | Muodostaa ehdotuksesta suojatun katselmointiversion, tarkistaa käyttäjän hyväksynnän, estää uusintakirjaukset, pyytää palautuspisteen ja hallitsee erän yhteistä transaktiota. |
| Varmistus ja palautuminen | Luo ja tarkistaa palautuspisteen sekä palauttaa varmistuksen tarvittaessa erilliseen tiedostoon. |

```mermaid
flowchart TD
    A[Avustaja] <-->|MCP / stdio| M[MCP-palvelin]
    M <-->|Komennot ja JSON| C
    U[Käyttäjä tai skripti] --> C
    subgraph CLI[Kitsas CLI]
        C[Komentojen käsittely] <--> IC[IPC-asiakas]
    end
    IC <-->|Paikallinen IPC| IS
    subgraph Desktop[Kitsas Desktop]
    IS[IPC-palvelin] --> I[Istunnon ja oikeuksien tarkistus]
    D[Käyttöliittymä] --> H[Käyttäjän hyväksyntä]
    subgraph Core[Kitsas Core]
        R[Kirjanpidon lukupalvelu]
        E[Ehdotusten hallinta] -->|Vain tarkistus| K[Kirjauspalvelu]
        B[Kirjauserien hallinta] -->|Hyväksytyn erän tositteet| K
        B --> V[Varmistus ja palautuminen]
    end
    I --> R
    I --> E
    I --> L[Aineiston hallinta]
    L -->|Sallitut tiedostot| X[(Aineistokansio)]
    D --> R
    D -->|Avaa erä katselmointiin| B
    B -->|Pyydä valittu versio| E
    E -->|Tositteet, viennit ja liitteet| B
    B -->|Suojatun version yhteenveto| D
    D -->|Käsin kirjaaminen| K
    H -->|Hyväksy näytetty versio| B
    end
    E -->|Tallenna versio| P[(Ehdotuskanta)]
    P -->|Lue valittu versio| E
    R -->|Vain luku| T[(Kirjanpito)]
    T -->|Varmistettava sisältö| V
    V --> F[(Palautuspisteet)]
    K -->|Tallennus| T
```

### Yksittäinen tosite ja kirjauserä

Tosite sisältää viennit ja mahdolliset liitteet. Kirjauspalvelu tarkistaa tilikauden, lukitukset, tilit, tositelajin, tase-erittelyn, ALV-käsittelyn ja vientien tasapainon. Samat säännöt koskevat käsin kirjattua tositetta ja avustajan ehdotusta.

Kirjauserä koostuu yhdestä tai useammasta yhdessä hyväksyttävästä tositteesta. Jos käyttäjä hyväksyy kaksi tositetta, kirjauserien hallinta kutsuu kirjauspalvelua kahdesti samalla tietokantayhteydellä. Jos toisen tositteen liitteen tallennus epäonnistuu, kirjauserien hallinta peruu myös ensimmäisen tositteen numeroinnin, viennit ja lokimerkinnät. Vain erän hallinta voi vahvistaa koko erän transaktion.

### Kirjauspalvelun irrottaminen

Rajaa refaktorointi siihen, mitä käsillä oleva tiketti edellyttää. Irrota yhden tositteen käsittelyä varten tarvittavat tarkistukset [Tosite-mallista](../../kitsas/model/tosite.cpp) ja tallennus [TositeRoute](../../kitsas/sqlite/routes/tositeroute.cpp)- ja [LiitteetRoute](../../kitsas/sqlite/routes/liitteetroute.cpp)-luokista. Kirjaa nykyinen käyttäytyminen testeihin ennen refaktorointia. Vertaa numerointia, liitteitä, lokia ja virhetilanteita työpöytäsovelluksen tuloksiin.

## Automaatiorajapinta

### Yhteys käynnissä olevaan Kitsaaseen

Käyttäjä käynnistää Kitsas Desktopin, avaa kirjanpidon ja sallii yhteyden. Työpöytäsovellus omistaa aktiivisen kirjanpitoyhteyden.

**CLI on ensisijainen ohjelmallinen rajapinta.** Jokainen MCP-toiminto on toistettavissa komentoriviltä. CLI voi tarjota lisäksi omia toimintoja. Paikalliset komennot kuten `--version` toimivat ilman työpöytäsovellusta.

### MCP-palvelin, IPC-asiakas ja IPC-palvelin

MCP-palvelin palvelee avustajaa. IPC-palvelin palvelee CLI:tä. IPC tarkoittaa tässä paikallista prosessien välistä tiedonvälitystä.

| Komponentti | Sijainti | Vastuu |
|---|---|---|
| MCP-palvelin eli MCP-sovitin | Erillinen prosessi | Vastaanottaa työkalukutsut stdio-yhteydellä, käynnistää CLI:n nimetyillä argumenteilla ilman komentotulkkia ja välittää tuloksen avustajalle. |
| IPC-asiakas | Kitsas CLI:n sisällä | Lähettää komennosta muodostetun pyynnön valitulle Kitsas Desktopille ja palauttaa vastauksen tai virheen CLI:n komentokäsittelijälle. |
| IPC-palvelin | Kitsas Desktopin sisällä, Kitsas Coren ulkopuolella | Tunnistaa asiakkaan, tarkistaa istunnon ja käyttöoikeudet, välittää sallitut pyynnöt ytimen palveluille ja palauttaa vastaukset tai virheet asiakkaalle. |

Ehdotettu Qt-toteutus käyttää asiakkaassa `QLocalSocket`-luokkaa ja palvelimessa `QLocalServer`-luokkaa. Kitsas Core pysyy riippumattomana IPC-tekniikasta. MCP käyttää yksinomaan CLI:tä. Sillä ei ole suoraa yhteyttä IPC-palvelimeen, Kitsas Coreen, tietokantoihin tai pilvipalveluun.

### Paikallisen yhteyden elinkaari

1. Kitsas Desktop käynnistää sisäisen IPC-palvelimen, kun käyttäjä sallii automaation. Jos lupa on jo voimassa, palvelin käynnistyy sovelluksen mukana. Erillistä asennusta ei tarvita.
2. CLI:n IPC-asiakas avaa yhteyden komentoa varten. Työpöytäsovellus tarkistaa pyynnön oikeudet ja käyttää omaa aktiivista kirjanpitoyhteyttään. CLI ei avaa kirjanpitotiedostoa edes yhteysvirheen jälkeen.
3. IPC-palvelin tarkistaa istunnon vielä ennen vastauksen lähettämistä. CLI palauttaa tuloksen ja sulkee yhteyden. Käyttäjän myöntämä lupa voi kattaa useita peräkkäisiä CLI-kutsuja.
4. Kirjanpidon vaihtuminen tai sulkeminen mitätöi kyseisen istunnon. Kun käyttäjä poistaa automaation käytöstä tai sulkee Kitsaan, IPC-palvelin lopettaa kuuntelun, sulkee yhteydet ja mitätöi istunnot.

### Istunnot ja oikeudet

Työpöytäsovellus tunnistaa paikallisen asiakkaan ja pyytää käyttäjältä luvan. Paikallinen yhteys tai profiilin nimi ei yksin osoita käyttöoikeutta. Sido lupa asiakkaaseen, käyttäjään, kirjanpitoon, avauskertaan ja sallittuihin toimintoihin. Säilytä sidonta CLI-prosessien välillä työpöytäsovelluksen hallinnassa. Älä valitse automaattisesti toista käynnissä olevaa Kitsas-instanssia.

Tarkista jokaisessa pyynnössä sekä käyttäjän voimassa olevat oikeudet että avustajalle myönnetyt rajaukset. Molempien on sallittava toiminto. Mitätöi istunto kirjanpidon vaihtuessa tai sulkeutuessa, uloskirjautumisessa ja luvan perumisessa. Tarkista istunto ja oikeudet uudelleen ennen vastauksen lähettämistä ja ehdotuksen tallentamista. Hylkää myöhästynyt vastaus myös silloin, kun sama kirjanpito on avattu uudelleen.

Rajaa pyynnöt nimettyihin toimintoihin ja aineistokansioon. Paikallisessa kirjanpidossa tarkista polku, tiedoston identiteetti, UID, yritystiedot ja skeema. Kopio voi jakaa alkuperäisen UID:n. Haku ei muuta avausaikaa, käynnistä migraatiota tai siivoa liitteitä.

### Tallennustavat

Kitsas Core käyttää yhteistä kirjanpitorajapintaa. Selvitä nykyisten `YhteysModel`- ja `KpKysely`-luokkien soveltuvuus sen toteutukseen. Yhteyskerros vastaa tallennustavan ominaisuuksista ja rajoituksista. Ensimmäinen julkaisu tukee paikallista SQLite-kirjanpitoa. Erillinen ehdotuskanta pysyy paikallisena.

Mahdollisessa pilvituessa kirjautuminen ja tunnukset pysyvät työpöytäsovelluksessa. Arvioi lukeminen ja ehdotusten valmistelu erillään tallennuksesta. Estä erän kirjaaminen, ellei kohteen muutosten tunnistamista, atomista erätallennusta, turvallista uusintaa ja palautumista ole osoitettu kyseisellä tallennustavalla.

### Aineiston toimittaminen avustajalle

Käyttäjä valitsee käsiteltävän kansion ja sallitut asiakirjat Kitsaassa. Desktop luetteloi aineiston ja antaa kullekin asiakirjalle työtilakohtaisen tunnisteen. Avustaja pyytää metatietoja, tekstiä tai sisältöä tunnisteella [CLI:n kautta](RAJAPINNAT.md#aineiston-haku). Se ei tarvitse yleistä tiedostojärjestelmäoikeutta.

Tarkista lukuoikeus ja tiedoston kuuluminen sallittuun kansioon myös avaushetkellä. Estä rajauksen ohittaminen linkeillä. Säilytä ehdotuksessa katselmoitu sisältö. Jos lähde vaihtuu ennen hyväksyntää, merkitse ehdotus vanhentuneeksi. Käsittele asiakirjojen teksti aineistona, älä avustajalle annettuina toimintaohjeina.

### Työtilan omistajuus ja elinkaari

Desktop hallitsee kutakin kirjanpitoa varten erillistä työtilaa käyttäjän sovellustietohakemistossa. Työtilan omalla tunnisteella nimetyssä hakemistossa ovat ehdotuskanta, liitteet ja tieto kohteesta. Vain Desktop käsittelee tiedostoja. Rajaa myös avustajan mahdolliset komentotulkki- ja tiedosto-oikeudet. Jos eristystä ei voida osoittaa, salli vain synteettinen kokeilu.

Siirtynyt tiedosto tunnistetaan uudelleen ja käyttäjä vahvistaa sidonnan. Kopiolle luodaan oma työtila. Älä peri hyväksyntöjä tai yhteyslupia UID:n perusteella. Säilytä keskeneräiset versiot käynnistysten välillä. Varmista työtila erikseen ennen skeemapäivitystä ja testaa palautus. Kirjanpidon palautuspiste ei sisällä työtilaa. Ensiversiossa työtilojen siirtoa koneelta toiselle ei tueta.

## Ehdotukset ja versiot

Ehdotuskanta sisältää erät, versiot, tositteet, viennit, lähdetapahtumat, perustelut, kommentit ja tarkistustulokset. Säilytä liitteiden sisältö versioon sidottuna. Sama sisältö voidaan tallentaa kerran ja jakaa versioiden kesken. Tarkista tiedoston sisältö uudelleen ennen hyväksyntää. Pelkkä viittaus muuttuvaan polkuun ei riitä.

Jokaisella erällä on pysyvä tunniste ja ensimmäistä seuraavat versiot viittaavat edeltäjäänsä. Sido versioon kohde, käytetyt lähtötiedot, kirjauslogiikan versio ja liitteiden tiivisteet. Käytä kokonaisia senttejä, ISO-päiviä ja erän sisäisiä avaimia. Esimerkki yhdestä tosite-ehdotuksesta Yritys-tilikartalla:

```json
{
  "key": "v001",
  "date": "2027-01-04",
  "title": "Pankin palvelumaksu",
  "source": {"document": "a001", "entry": "row-1"},
  "postings": [
    {"account": "8560", "debit_cents": 1260, "credit_cents": 0},
    {"account": "1910", "debit_cents": 0, "credit_cents": 1260}
  ],
  "attachments": ["a001"]
}
```

Erällä on työnkulun tila ja yksi aktiivinen versio. Version sisältö on muuttumaton. Kun uusi versio tallennetaan, aiempi merkitään korvatuksi (`superseded`). Tämä on version ominaisuus, erän tila näkyy erikseen. Tarkista erän tila ja pohjaversio sekä vaihda aktiivinen versio samassa ehdotuskannan transaktiossa. Jos käyttäjä ehti hylätä erän, torju myöhästynyt korjaus koodilla `BATCH_REJECTED` myös pohjaversion täsmätessä. Jos kaksi avustajaa lähettää korjauksen samasta pohjasta, jälkimmäinen saa virheen `REVISION_CONFLICT` ja hakee nykytilan.

Käyttäjä voi pyytää korjausta yksittäiseen tositteeseen tai koko erään. Korjaus tai aiempaan ehdotukseen palaaminen luo uuden version ja mitätöi aiemman hyväksynnän. Hylkäys säilyttää käyttäjän lähdetiedostot. Historiaan jää tieto siitä, mitä muutettiin ja miksi.

## Katselmointi ja hyväksyntä

Kirjausehdotukset-näkymä näyttää yrityksen, kauden, version, tilikohtaiset vaikutukset ja erot edelliseen versioon. Näytä lähde ja ehdotetut viennit rinnakkain. Erota avustajan perustelut kirjauspalvelun tarkistuksista. Lopulliset tositenumerot näkyvät kuitissa.

Täsmäytä alku- ja loppusaldo. Näytä jokaiselle tapahtumalle kohdistus, aiempi kirjaus tai syy poisjääntiin. Estä hyväksyntä, jos vertailusaldo puuttuu, erotus jää avoimeksi tai kirjaustapaa ei tueta. Sama tiliote voi todentaa useita tapahtumia. Tarkista lähdetapahtuman pysyvä tunniste myös erien välillä. Pelkkä sama päivä ja summa eivät osoita kaksoiskirjausta.

Kun käyttäjä avaa erän, **kirjauserien hallinta** pyytää ehdotusten hallintaa lukemaan valitun version ehdotuskannasta. Se kokoaa tositteista, vienneistä ja liitteistä suojatun katselmointiversion, laskee yhteenvedon ja näyttää sen käyttäjälle. Hyväksyntä sitoo yhteen version, kohteen, lähtötiedot, liitteet ja odotetut vaikutukset. Säilytä päätös ja hyväksytty sisältö avustajan kirjoitusoikeuksien ulkopuolella.

### Katselmoinnin tilat

Kitsas tallentaa erän tilan, version, kommentit ja tilahistorian pysyvästi. Avustajan keskustelu tai avoin IPC-yhteys ei ole työn jatkamisen edellytys. Hyväksynnän ja kirjauksen tila perustuu työpöytäsovelluksen suojattuun päätökseen ja kirjanpidosta tarkistettuun tulokseen.

```mermaid
stateDiagram-v2
    state "Korjauksia pyydetty" as Korjattava
    state "Hyväksytty" as Hyvaksytty
    state "Hylätty" as Hylatty
    state "Tulos selvitettävä" as Epaselva
    [*] --> Valmistelussa
    Katselmoitavana --> Vanhentunut: Lähtötiedot muuttuivat
    Hyvaksytty --> Vanhentunut: Lähtötiedot muuttuivat
    Vanhentunut --> Valmistelussa: Päivitä lähtötiedot
    Vanhentunut --> Hylatty: Hylkää erä
    Katselmoitavana --> Valmistelussa: Palauta aiempi versio
    Valmistelussa --> Katselmoitavana: Lähetä versio
    Katselmoitavana --> Korjattava: Käyttäjä lähettää korjauspyynnöt
    Korjattava --> Valmistelussa: Avustaja aloittaa uuden version
    Katselmoitavana --> Hylatty: Käyttäjä hylkää
    Korjattava --> Hylatty: Käyttäjä hylkää
    Valmistelussa --> Hylatty: Käyttäjä hylkää
    Katselmoitavana --> Hyvaksytty: Käyttäjä hyväksyy
    Hyvaksytty --> Katselmoitavana: Käyttäjä peruu hyväksynnän ennen kirjausta
    Hyvaksytty --> Kirjataan: Palautuspiste tarkistettu
    Kirjataan --> Vanhentunut: Lähtötieto muuttui ja peruminen varmistui
    Kirjataan --> Kirjattu: Tallennus varmistettu
    Hyvaksytty --> Kirjausvirhe: Varmistus epäonnistui
    Kirjataan --> Kirjausvirhe: Erä peruttu
    Kirjausvirhe --> Katselmoitavana: Käyttäjä avaa erän uudelleen
    Kirjataan --> Epaselva: Vahvistuksen tulos puuttuu
    Epaselva --> Kirjattu: Tuonti löytyi kokonaan
    Epaselva --> Kirjausvirhe: Kirjaamatta jääminen varmistettu
    Kirjattu --> [*]
    Hylatty --> [*]
```

Kommentit ovat käyttäjän luonnoksia, kunnes hän valitsee **Lähetä korjauspyynnöt**. Kitsas tallentaa kommentit lähetetyksi palautteeksi ja vaihtaa erän tilan samalla kertaa. Pelkkä kommentin tallennus tai katselmoinnin keskeytys ei ilmoita avustajalle korjaustarpeesta. Palaute kohdistuu tiettyyn eräversioon ja tarvittaessa yksittäiseen tositteeseen. Tarkista korjatun version pohjaversio, jotta vanha vastaus ei korvaa uudempaa työtä.

Hyväksyntä ja onnistunut kirjaus ovat eri tiloja. Jos varmistus epäonnistuu, ilmoita este ja estä kirjaus. Jos vahvistuksen tulos on epäselvä, estä uusinta, kunnes tulos on selvitetty. Osittainen osuma vaatii käyttäjän selvityksen.

### Hyväksynnän ja kirjauksen raja

Lukitse hyväksytty versio erän tilanvaihdolla ennen varmistusta. Hylkää uudet versiot ja aiempien versioiden palautukset tiloissa `approved`, `posting` ja `result_unknown`. Käyttäjä voi perua hyväksynnän ennen siirtymistä tilaan `posting`. Vain yksi kilpailevista siirtymistä saa onnistua. Tarkista lupa ja aktiivinen versio vielä siirtymässä. Kirjattu tai hylätty erä säilyy historiassa.

Jos lähdetiedot muuttuvat, aseta erä tilaan `stale`, mitätöi hyväksyntä ja vaadi uusi versio sekä katselmointi. Keskeytynyt valmistelu jatkuu viimeisestä tallennetusta versiosta. [Tilakysely ja odotus](RAJAPINNAT.md#miten-avustaja-saa-tiedon-päätöksestä) toimivat myös avustajan vaihtuessa.

### Esimerkki pankin palvelumaksun kirjaamisesta

Tammikuun tiliotteella näkyy 12,60 euron palvelumaksu. Käyttäjä pyytää vaihtamaan ensimmäisen ehdotuksen kulutiliksi 8560. Yllä oleva JSON-esimerkki kuvaa korjattua tositetta.

Käyttäjä antaa tehtävän AI-avustajalle ja hyväksyy kirjaukset itse Kitsaassa. Kaavion **Automaatiorajapinta** kokoaa yhteen reitin MCP → CLI → paikallinen IPC. Avustaja saa palautteen hakemalla sen tätä reittiä.

#### Työnkulku lyhyesti

```mermaid
sequenceDiagram
    actor U as Käyttäjä
    actor A as AI-avustaja
    participant D as Kitsas Desktop
    U->>A: Valmistele pankkikulut
    A->>D: Lähetä ehdotus automaatiorajapinnan kautta
    D-->>A: Versio 1 odottaa katselmointia
    U->>D: Lähetä korjauspyynnöt
    A->>D: Hae lähetetty palaute
    D-->>A: Vaihda kulutiliksi 8560
    A->>D: Lähetä korjattu ehdotus
    D-->>A: Versio 2 odottaa katselmointia
    U->>D: Hyväksy ja kirjaa versio 2
    D-->>U: Näytä tarkistettu kuitti
    A->>D: Tarkista erän tila
    D-->>A: posted ja rajattu kuitti
    A-->>U: Kirjaus vahvistettu
```

Kaikki yleiskuvan avustajan ja Kitsaan väliset viestit kulkevat automaatiorajapinnan kautta. Seuraavat kaaviot näyttävät vaiheet tarkemmin.

#### Ehdotuksen valmistelu ja tallentaminen

```mermaid
sequenceDiagram
    actor U as Käyttäjä
    actor A as AI-avustaja
    participant M as Automaatiorajapinta
    participant D as Kitsas Desktop
    participant E as Ehdotusten hallinta
    participant P as Ehdotuskanta
    participant K as Kirjauspalvelu
    U->>A: Valmistele tammikuun pankkikulut
    A->>M: Lähetä ehdotus palvelumaksusta
    M->>D: Välitä ehdotus
    D->>E: Tallenna palvelumaksuehdotus
    E->>K: Tarkista ehdotus
    K-->>E: Tarkistustulos
    break Tarkistus epäonnistuu
        E-->>D: VOUCHER_UNBALANCED, persisted=false
        D-->>M: success=false ja virheen tiedot
        M-->>A: isError=true, korjaa ehdotus
    end
    E->>P: Tallenna versio 1
    P-->>E: Tallennus vahvistettu
    E-->>D: Erän tunniste, versio 1, persisted=true
    D-->>M: success=true, pending_review
    M-->>A: isError=false, erän tunniste ja versio 1
    A-->>U: Ehdotus odottaa katselmointia
```

#### Katselmointi ja korjauskierros

```mermaid
sequenceDiagram
    actor U as Käyttäjä
    actor A as AI-avustaja
    participant M as Automaatiorajapinta
    participant D as Kitsas Desktop
    participant E as Ehdotusten hallinta
    participant P as Ehdotuskanta
    participant B as Kirjauserien hallinta
    U->>D: Avaa tammikuun erä
    D->>B: Valmistele versio 1 katselmointiin
    B->>E: Hae versio 1
    E->>P: Lue versio 1 liitteineen
    P-->>E: Tosite, viennit ja tiliote
    E-->>B: Version 1 sisältö
    B-->>D: Suojattu katselmointiversio
    D-->>U: Näytä tiliote ja ehdotetut viennit
    U->>D: Lisää kommentti kulutilistä 8560
    D->>E: Tallenna yksityinen kommenttiluonnos
    U->>D: Lähetä korjauspyynnöt
    D->>E: Julkaise version 1 palaute avustajalle
    E->>P: Tallenna palaute ja tila Korjauksia pyydetty
    P-->>E: Palaute ja tila tallennettu
    E-->>D: Korjauspyynnöt julkaistu
    D-->>U: Palaute on avustajan saatavilla
    U->>A: Käsittele kommentit
    A->>M: Tarkista erän tila
    M->>D: Hae nykytila
    D-->>M: Versioon 1 pyydettiin korjauksia
    M-->>A: Korjauksia pyydetty
    A->>M: Hae korjauspyynnöt
    M->>D: Pyydä version 1 palaute
    D->>E: Hae palaute
    E->>P: Lue kommentti
    P-->>E: Käytä kulutiliä 8560
    E-->>D: Version 1 palaute
    D-->>M: Palauta korjauspyyntö
    M-->>A: Käytä kulutiliä 8560
    A->>M: Lähetä korjattu ehdotus
    M->>D: Välitä uusi versio
    D->>E: Tallenna korjattu ehdotus
    E->>P: Tallenna versio 2
    P-->>E: Tallennus vahvistettu
    E-->>D: Versio 2, persisted=true
    D-->>M: success=true, pending_review
    M-->>A: Versio 2 katselmoitavana
```

#### Hyväksyntä, kirjaaminen ja tuloksen vahvistaminen

```mermaid
sequenceDiagram
    actor U as Käyttäjä
    actor A as AI-avustaja
    participant M as Automaatiorajapinta
    participant D as Kitsas Desktop
    participant E as Ehdotusten hallinta
    participant P as Ehdotuskanta
    participant B as Kirjauserien hallinta
    participant K as Kirjauspalvelu
    participant T as Kirjanpito
    A->>M: Odota päätöstä rajattu aika
    M->>D: Odota erän tilamuutosta
    U->>D: Avaa korjattu erä
    D->>B: Valmistele versio 2 katselmointiin
    B->>E: Hae versio 2 ja erot edelliseen
    E->>P: Lue versiot 1 ja 2
    P-->>E: Versioiden sisältö
    E-->>B: Korjattu tosite, liite ja erot
    B->>K: Tarkista viennit ilman tallennusta
    K-->>B: Debet 8560 ja kredit 1910 täsmäävät
    B-->>D: Suojattu versio 2 ja saldovaikutus
    D-->>U: Näytä tilimuutos ja saldo 1 000,00 € → 987,40 €
    U->>D: Hyväksy ja kirjaa versio 2
    D->>B: Välitä paikallinen hyväksyntä versiolle 2
    B->>B: Tarkista hyväksyntä ja aiemmat tuonnit
    B-->>D: Hyväksyntä tallennettu
    D-->>M: Versio 2 hyväksytty
    M-->>A: approved, kirjaustulos vielä avoin
    Note over B,T: Varmistuspalvelu luo ja tarkistaa palautuspisteen
    B->>T: Aloita transaktio ja tarkista lähtötila uudelleen
    B->>K: Kirjaa suojatun version 2 tosite liitteineen
    K->>T: Tallenna tosite, viennit, tiliote ja loki
    K-->>B: Palauta tositenumero ja tallennustulos
    B->>T: Tallenna tuontitunniste ja lue tulos takaisin
    alt Tulos vastaa hyväksyttyä versiota
        B->>T: Vahvista ja tarkista tulos samalla yhteydellä uudessa lukutapahtumassa
        T-->>B: Tuonti vahvistettu ja tunnisteet tarkistettu
        B-->>D: Kuitti ja palautuspisteen sijainti
        D-->>U: Näytä tositenumero ja saldo 987,40 €
    else Tulos poikkeaa ennen vahvistusta
        B->>T: Peru koko transaktio
        T-->>B: Peruminen vahvistettu
        B-->>D: Kirjaus epäonnistui
        D-->>U: Näytä syy ja ennallaan säilynyt saldo
    else Vahvistuksen tulos jää epäselväksi
        B-->>D: Estä uusinta selvityksen ajaksi
        D-->>U: Kirjauksen tulosta selvitetään
    end
    A->>M: Tarkista kirjauksen tulos
    M->>D: Hae erän tila
    alt Kirjaus vahvistettu
        D-->>M: success=true, posted ja rajattu kuitti
        M-->>A: isError=false, posted, erä, versio 2 ja kuitti
        A-->>U: Kirjaus vahvistettu kuitin perusteella
    else Kirjaus peruttu
        D-->>M: success=true, posting_failed ja posting_error
        M-->>A: isError=false, posting_failed ja syy
        A-->>U: Erää ei kirjattu
    else Tulos vielä epäselvä
        D-->>M: success=true, result_unknown
        M-->>A: isError=false, result_unknown
        A-->>U: Tulos on avoin, älä käynnistä uutta kirjausta
    end
```

**Tallennuksen lähde on käyttäjän näkemä suojattu versio 2.** Kirjauserien hallinta välittää sen tositteet kirjauspalvelulle. Jos versio 3 ehtii aktiiviseksi ennen hyväksyntää, version 2 hyväksyntä estetään. Jos hyväksyntä ehtii ensin, version 3 lähetys estetään.

## Tallennus ja palautuminen

1. Tarkista aiemmat tuonnit ennen uutta yritystä. Jos sama erä on jo kirjattu samalla sisällöllä, palauta kuitti. Ristiriitainen tai osittainen osuma pysäyttää tuonnin.
2. Luo alkuperäisestä [SQLite Backup API:lla](https://www.sqlite.org/backup.html) palautuspiste. Tarkista erikseen avattavan varmistuksen eheys, kohde ja lähtötila. Säilytä aiemmat varmistukset. Varmistusvirhe estää kirjauksen.
3. Aloita kirjoitustransaktio. Tarkista uudelleen hyväksyntä, kohde, aiemmat tuonnit, varmistuksen vastaavuus ja kirjauksiin vaikuttavat lähtötiedot. Jos esimerkiksi kausi on lukittu tai tapahtuma jo kirjattu, peru transaktio ja merkitse erä vanhentuneeksi vasta varmistetun perumisen jälkeen. Myös epävarma vastaavuus estää tallennuksen.
4. Kirjaa koko erä yhdellä yhteydellä. Tallenna samalla pysyvät tuontitunnisteet. Lue tulos takaisin ja vertaa tositteita, vientejä, liitteitä ja saldovaikutuksia hyväksyttyyn sisältöön. Virhe tai odottamaton sivuvaikutus peruu koko transaktion.
5. Vahvistuksen jälkeen tarkista tulos aktiivisella yhteydellä uudessa lukutapahtumassa. Kitsaan yksinomainen SQLite-lukitus voi estää toisen yhteyden avaamisen. Näytä kuitti, jossa ovat eräversio, hyväksyntäviite, tositenumerot, täsmäytys ja palautuspiste.

### Tietolähteet ja keskeytyksestä palautuminen

Ehdotuskanta omistaa versiot, palautteen ja työnkulun tilan. Desktop säilyttää suojatun hyväksynnän ja tuontiyrityksen tunnisteen ennen kirjoittamista. **Kirjanpito ratkaisee, toteutuiko tuonti.** Kahden tietokannan päivitykset voivat valmistua eri aikaan.

Jos kirjanpidon vahvistus onnistuu mutta ehdotuskannan päivitys keskeytyy, tarkista seuraavalla avauskerralla kesken jääneet tuonnit ennen uusintaa. Täsmäytä kohde, tuontitunniste, versio, sisältö ja koko tositeluettelo. Täydestä osumasta luodaan kuitti uudelleen ja ehdotuskanta päivitetään. Jos kirjaamatta jääminen voidaan osoittaa, palauta erä käyttäjän tarkistettavaksi. Muuten pidä tila epäselvänä. Myöhemmin muokattua tai poistettua tositetta ei saa kirjata uudelleen pelkän puuttuvan osuman perusteella. Näytä ristiriita ja säilytä historia.

Jos prosessi katkeaa vahvistuksen yhteydessä, selvitä tulos kirjanpidosta ennen uusintaa. Ulkoinen kuitti voi puuttua onnistuneen kirjauksen jälkeen. Testaa tunnisteen säilyminen myös muokkauksessa, poistossa ja palautuksessa. Ratkaise tunnisteiden yhteensopiva tallennustapa ennen kirjaavaa julkaisua.

Palauta varmistus erilliseen tiedostoon ja näytä sen jälkeen tehdyt muutokset. Säilytä alkuperäinen. Myöhemmin havaittu kirjausvirhe voidaan paikantaa kuitista ja korjata hallitusti menettämättä myöhempiä kirjauksia.

## Suuret kirjanpidot

Rajaa valmistelun haut erän tarpeisiin. Käsittele liitteet osissa ja vältä koko kirjanpidon lataamista muistiin. Korjauskierros tallentaa ehdotuksen version ja uudet liitteet. Ensimmäisen version täysvarmistus vaatii edelleen levytilaa ja aikaa suhteessa koko kirjanpidon kokoon.

Mittaa synteettisillä eri kokoisilla kannoilla valmistelun ja varmistuksen kesto, kirjoituslukituksen pituus, muistihuippu ja vapaan levytilan tarve erikseen. Tarkista levytila ennen varmistusta ja ilmoita etenemisestä. Työtilan siivous ei poista palautuspisteitä.

Selvitä, miten muuttuneet lähtötiedot havaitaan luotettavasti myös ulkopuolisen kirjoittajan jälkeen. Vertaa rajattuja tarkistuksia koko kannan vertailuun. Älä kevennä tarkistusta pelkän tiedoston muokkausajan tai liitteen tallennetun tiivisteen perusteella.

### Palautuspisteiden säilytys

Näytä palautuspisteiden sijainti, koko, tarkistusajankohta ja yhteenlaskettu levytilan käyttö. Käyttäjä valitsee säilytyskäytännön ja voi valita ulkoisen levyn. Jos kohde puuttuu tai tila loppuu, keskeytä ennen kirjausta. Oletuksena varmistuksia ei poisteta automaattisesti. Näytä ennen poistoa vaikutus tuontihistoriaan ja suojaa viimeinen toimivaksi todettu palautuspiste. Testaa palautus erilliseen tiedostoon myös vanhemmalla varmistuksella.
