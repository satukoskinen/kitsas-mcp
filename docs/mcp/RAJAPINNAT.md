# Kitsas-MCP:n rajapinnat

Tämä on suunniteltu sopimus. [Tavoitearkkitehtuuri](TAVOITEARKKITEHTUURI.md#automaatiorajapinta) määrittelee vastuut. Avustajan jokainen toiminto kulkee MCP-sovittimelta CLI:n kautta Desktopin IPC-palvelimelle.

## IPC-yhteyden vaatimukset

Desktop tunnistaa asiakkaan ja kohteen ennen tietojen palauttamista. Sido peräkkäiset CLI-kutsut valtuutettuun istuntoon erillisellä todennettavalla valtuudella. Pelkkä istuntotunniste tai prosessin nimi ei riitä. Älä välitä salaisuuksia komentoriviargumentteina tai lokeissa. Selvitä valtuuden turvallinen säilytys ja välitys alustakohtaisessa kokeessa.

- Valitse Desktop-instanssi yksiselitteisesti. Jos valinta on epäselvä, pyydä käyttäjää ratkaisemaan se. Erota avustajien luvat ja peru ne toisistaan riippumatta.
- Neuvottele yhteensopiva protokollaversio ennen ensimmäistä pyyntöä. Hylkää tuntematon pääversio. Määrittele ja testaa pyyntöjen, vastausten ja jonon kokorajat ennen pilottia.
- Sivuta haut ja siirrä suuret liitteet osissa. Rajaa rinnakkaiset pyynnöt ja käsittele saman erän muutokset järjestyksessä. Käytä tietokantayhteyttä sen omistavassa säikeessä. Testaa käyttöliittymän reagointi pitkän haun aikana.
- Keskeytä odotus tai jonossa oleva työ asiakkaan irrotessa. Yhteyden katkeaminen ei todista kirjoituksen perumista. Selvitä keskeneräisen muutoksen tulos ennen uusintaa.

### Ensimmäinen yhteyskoe

Määritä ensin [vastaussopimus](#rajapintojen-vastaussopimus-ja-virheenkäsittely) ja toteuta sen avulla `kitsas-cli status` synteettisellä kirjanpidolla. Testaa seuraavat tilanteet myös peräkkäisillä CLI-prosesseilla. Virhekoodit ovat ehdotuksia.

| Tilanne | Odotettu tulos |
|---|---|
| Yhteys sallittu ja oikea kirjanpito auki | CLI palauttaa versionoidussa JSON-vastauksessa yrityksen, tallennustavan ja paikallisen skeemaversion. |
| Sama avustaja käynnistää uuden CLI-prosessin | Desktop tunnistaa valtuutetun asiakkaan ja tarkistaa luvan uudelleen. |
| Toinen avustaja käyttää samaa käyttäjätiliä ja profiilin nimeä | Toisen asiakkaan lupa ei kelpaa. Palauta `ACCESS_DENIED` ilman kirjanpidon tietoja. |
| Lupa perutaan kutsujen välillä | Myös aiemmin valtuutetun asiakkaan seuraava kutsu saa vastauksen `ACCESS_DENIED`. |
| Kitsas ei ole käynnissä | `DESKTOP_NOT_RUNNING` ja ohje käynnistää Kitsas. |
| Kirjanpitoa ei ole valittu | `NO_BOOK_OPEN` ja ohje avata kirjanpito. |
| Yhteys on estetty tai oikeus puuttuu | `ACCESS_DENIED` ilman kirjanpidon tietoja. |
| Kirjanpito vaihtuu kesken pyynnön tai kutsujen välillä | `SESSION_CHANGED`. Hylkää vanha vastaus ja vaadi käyttäjän uusi valinta. |

Selvitä yhteyskokeessa, miten Desktop todentaa CLI-prosessin taustalla olevan asiakkaan kullakin tuetulla alustalla. Dokumentoi menetelmä ja kokeiden tulokset. Pidä käyttö synteettisessä aineistossa, kunnes asiakkaiden erottelu on osoitettu.

## MCP:n kautta tarjottavat CLI-toiminnot

| Toiminto | Avustajalle sallittu sisältö |
|---|---|
| Kirjanpidon tunnistus | Valitun yrityksen tiedot, skeema ja tilikaudet |
| Rajatut haut | Tilit, kohdennukset, saldot, tositteet, viennit ja liitteiden metatiedot |
| Valmistelu | Uusi erä, uusi versio, lähdeaineiston kohdistus ja tarkistukset |
| Katselmointi | Erojen haku, katselmointipyyntö, käyttäjän korjauspyynnöt ja rajattu tilatieto |

Palauta versioitu JSON ja vakaa virhekoodi sekä CLI:ssä virheelle nollasta poikkeava paluuarvo. Järjestä tositteet päivämäärän ja tunnisteen mukaan, sivuta kyselyssä ja erottele luonnokset kirjatuista tositteista. Testaa saman päivän tositteiden sivutus ja CLI:n ja MCP:n tulosten vastaavuus.

Avustaja ei voi vaihtaa kohdetta, suorittaa mielivaltaista SQL:ää, hyväksyä, kirjata tai palauttaa erää. Rajaa myös avustajan muut tiedosto- ja komentotulkkioikeudet. Pelkkä työkalulistan rajaaminen ei riitä, jos avustaja pääsee muokkaamaan kirjanpitoa suoraan. Salli vain synteettinen kokeilu, kunnes eristys on osoitettu.

## Aineiston haku

| CLI | MCP | Sallittu toiminto |
|---|---|---|
| `documents list` | `list_documents` | Sivuta käyttäjän valitsemat asiakirjat. |
| `documents info` | `get_document_info` | Hae asiakirjan tyyppi, koko ja sisältötunniste. |
| `documents read` | `read_document` | Lue sallittu osa sisällöstä tunnisteella. |
| `documents text` | `get_document_text` | Palauta saatavilla oleva teksti tai ilmoita, ettei tekstiä ole. |

Tarkista asiakirjan oikeudet jokaisella pyynnöllä. Metatietojen luku ei myönnä oikeutta sisältöön. Tekstille vaaditaan samat oikeudet kuin tiedostolle. Vanhojen tositteiden liitteet edellyttävät erillistä lupaa. Älä hyväksy asiakkaalta vapaata tiedostopolkua.

## Rajapintojen vastaussopimus ja virheenkäsittely

**Kutsun onnistuminen ja kirjauserän tila ovat eri asioita.** Avustaja saa ilmoittaa kirjauksen onnistuneeksi vasta, kun Kitsas on vahvistanut juuri kyseisen erän ja version tilaksi `posted` ja palauttanut tarkistetun kuitin. Hyväksyntä, onnistunut ehdotuksen tallennus tai virheetön CLI:n paluuarvo eivät yksin riitä.

### Vastauksen kulku

- Kitsas Desktop palauttaa IPC:n kautta operaation tuloksen. CLI kirjoittaa yhden JSON-vastauksen vakiotulosteeseen ja diagnostiikan virhevirtaan. Paluuarvo on nolla, kun `success` on tosi, ja muulloin nollasta poikkeava. Myös virhevastauksen JSON luetaan.
- MCP-sovitin palauttaa saman tuloksen kentässä `structuredContent`, määrittelee työkalulle `outputSchema`-skeeman ja antaa yhteensopivuutta varten vastaavan JSONin tekstinä. Työkalun suoritustuloksessa `isError` on `success`-kentän vastakohta. MCP-protokollan omat virheet käsitellään erikseen.
- Jos kelvollinen vastaus puuttuu, älä päättele onnistumista tai perumista prosessin paluuarvosta. Jos muutos on voinut tallentua, ilmoita `RESULT_UNKNOWN` ja selvitä lopputulos ennen jatkamista.

### Yhteiset kentät

| Kenttä | Merkitys |
|---|---|
| `schema_version`, `request_id`, `operation` | Sopimuksen versio, yksittäisen kutsun tunniste ja CLI-operaation nimi. Jokainen yritys saa oman kutsutunnisteen. |
| `success` | Onnistuiko pyydetty operaatio? Tilakysely voi onnistua, vaikka kirjaaminen epäonnistui. |
| `status` | Erän viimeisin vahvistettu tila. Käytä arvoa `null`, jos erää ei ole tai sen tilaa ei tiedetä. |
| `data` | Operaation tiedot. Erävastauksessa ilmoita erän tunniste, versio ja tilamuutoksen tunniste, kun ne tunnetaan. `persisted` koskee ehdotuksen tallennusta, `receipt` lopullista kirjausta. |
| `errors`, `warnings` | Listat kutsun virheistä ja huomautuksista. Anna vakaa `code`, ymmärrettävä `message` ja tarvittaessa tositteen tai viennin avain. |
| `next_action`, `retry_policy` | Suositeltu jatkotoimi ja uusinnan edellytykset. Kumpikaan ei anna lisäoikeuksia. |

### Esimerkkivastaukset

**Ehdotus tallentui.** Erä odottaa käyttäjän katselmointia. Varoitus on näytettävä käyttäjälle ennen hyväksyntää.

```json
{
  "schema_version": 1, "request_id": "r1", "operation": "proposals.submit",
  "success": true, "status": "pending_review",
  "data": {"batch_id": "b123", "revision": 1, "change_id": 42, "persisted": true},
  "errors": [],
  "warnings": [{"code": "POSSIBLE_DUPLICATE", "voucher_key": "v001", "message": "Tarkista samansuuruinen aiempi maksu."}],
  "next_action": "wait_for_review", "retry_policy": "do_not_retry"
}
```

**Uusi ehdotus hylättiin tarkistuksessa.** Erää ei syntynyt. Avustaja tarkistaa lähdeaineiston ennen korjatun ehdotuksen lähettämistä.

```json
{
  "schema_version": 1, "request_id": "r2", "operation": "proposals.submit",
  "success": false, "status": null,
  "data": {"persisted": false},
  "errors": [{"code": "VOUCHER_UNBALANCED", "voucher_key": "v017", "difference_cents": 100, "message": "Debet ja kredit eroavat eurolla."}],
  "warnings": [], "next_action": "correct_proposal", "retry_policy": "correct_input"
}
```

**Kirjaus vahvistettiin.** Käyttäjä tarkisti mahdollisen kaksoiskirjauksen ja hyväksyi erän Kitsaassa. Työpöytäsovellus tarkisti tuloksen aktiivisella yhteydellä uudessa lukutapahtumassa. Avustaja sai rajatun kuitin tilakyselyllä.

```json
{
  "schema_version": 1, "request_id": "r3", "operation": "proposals.status",
  "success": true, "status": "posted",
  "data": {
    "batch_id": "b123", "revision": 1, "change_id": 45,
    "receipt": {
      "import_id": "i456", "voucher_numbers": [101], "posting_count": 2,
      "backup_verified": true, "balance_verified": true, "committed": true
    }
  },
  "errors": [], "warnings": [], "next_action": "none", "retry_policy": "do_not_retry"
}
```

### Tilakysely ja virheestä jatkaminen

`status` kuvaa [erän työnkulkua](TAVOITEARKKITEHTUURI.md#katselmoinnin-tilat). `superseded` kuuluu aiemman version tietoihin. Hylkää vanhaan pohjaversioon perustuva muutos koodilla `REVISION_CONFLICT` ja pyydä hakemaan nykytila.

| Erän tila | Avustajan toiminta |
|---|---|
| `preparing`, `pending_review` | Jatka sovittua valmistelua tai odota katselmointia. |
| `stale` | Päivitä lähtötiedot ja valmistele uusi versio katselmointiin. |
| `changes_requested` | Hae kyseisen version lähetetyt kommentit. |
| `approved`, `posting` | Kerro, että lopullinen tulos on vielä avoin. |
| `posted` | Tarkista erätunniste, versio ja kuitti ennen onnistumisilmoitusta. |
| `rejected` | Lopeta erän käsittely. |
| `posting_failed` | Kirjaus jäi varmasti tekemättä tai transaktio peruttiin. Näytä syy ja ohjaa käyttäjä takaisin Kitsaan katselmointiin. |
| `result_unknown` | Älä yritä kirjausta uudelleen. Odota Kitsaan selvitystä. |

Jos käyttäjä on hylännyt erän, torju uusi versio myös pohjaversion täsmätessä. Palauta `success=false`, `status=rejected`, virhekoodi `BATCH_REJECTED` ja `retry_policy=do_not_retry`. Testaa hylkäys sekä ennen korjauksen aloittamista että kesken valmistelun. Varmista, ettei myöhästynyt korjaus lisää versiota tai avaa erää uudelleen.

Kun tilakysely onnistuu, mahdollinen aiemman kirjauksen virhe palautuu kentässä `data.posting_error`. Kyselyn omat `errors` pysyvät tyhjinä ja MCP:n `isError` on epätosi. Odotuksen normaali aikakatkaisu palauttaa viimeisimmän tilan ja `data.timed_out: true`. Se ei muuta erän tilaa.

### Turvallinen uusinta

| `retry_policy` | Toiminta |
|---|---|
| `safe_retry` | Toista turvalliseksi todettu kutsu samalla operaation avaimella. |
| `check_status_first` | Tarkista aiemman yrityksen tulos ennen jatkamista. Käytä tätä myös, jos vastaus katosi. |
| `correct_input` | Korjaa sisältö ja anna uudelle operaatiolle uusi avain. |
| `reauthorize` | Pyydä käyttäjää vahvistamaan kohde ja yhteys uudelleen. |
| `do_not_retry` | Älä toista operaatiota. |

MCP-sovitin luo jokaiselle muutospyynnölle yksilöllisen `idempotency_key`-avaimen ja välittää sen CLI:lle. Suorassa CLI-käytössä avaimen luo CLI, ellei kutsuja anna sitä. Ennen lähetystä avaimen antava komponentti tallentaa sen, kohteen, työtilan tunnisteen, asiakasprofiilin, operaation ja pyynnön sisältötiivisteen pysyvästi suojattuun paikalliseen lokiin. Älä tallenna lokiin tositteita tai tunnuksia kirjautumista varten. Jos tallennus epäonnistuu, älä lähetä pyyntöä.

Uuden keskustelun tai prosessin alussa tarkista saman asiakkaan ja kohteen avoimet operaatiot voimassa olevalla luvalla. Hae tulos avaimella ennen uutta lähetystä. Merkitse operaatio selvitetyksi vasta, kun tulos on varmistunut. Älä poista avoimia merkintöjä aikarajan perusteella. Säilytä Kitsaan puolella avain ja tulos koko työtilan elinkaaren ajan. Työtilan poistamisen jälkeen vanhoja pyyntöjä ei saa uusia automaattisesti.

Kitsas tarkistaa oikeudet ja kohteen jokaisella kutsulla. Se tallentaa avaimen, kohteen, operaation, sisältötiivisteen ja tuloksen pysyvästi samassa transaktiossa muutoksen kanssa.

Jos vastaus katoaa, selvitä tulos avaimella myös silloin, kun erätunnistetta ei vielä saatu. Käytä tähän `proposals status --idempotency-key` -hakua tai vastaavaa MCP-tilakyselyä. Kun sama pyyntö saapuu samalla avaimella, palauta aiemman operaation tulos ilman uutta muutosta. Hae erän nykytila erikseen. Hylkää samalla avaimella lähetetty eri sisältö koodilla `IDEMPOTENCY_CONFLICT`. Korjattu ehdotus on uusi pyyntö omalla avaimellaan.

### Avaimella tehdyn tilakyselyn tulos

Palauta operaation tila kentässä `data.operation_status`. Kenttä `status` kuvaa edelleen erää ja on `null`, jos erää ei tunneta.

| Operaation tila | Toiminta |
|---|---|
| `completed` | Palauta tallennettu tulos. Älä lähetä pyyntöä uudelleen. |
| `in_progress` | Desktop käsittelee avainta jo. Palauta `check_status_first` ja tarkista tila myöhemmin. |
| `not_found` | Desktop vahvisti samasta työtilasta, ettei avaimella ole keskeneräistä käsittelyä eikä tallennettua tulosta. Palauta `safe_retry` vain alla kuvatuin ehdoin. |
| `unknown` | Käsittelyä tai historiaa ei voitu tarkistaa luotettavasti. Estä uusinta ja selvitä tila. |

Desktop käsittelee saman avaimen varaukset, tilakyselyt ja tuloksen tarkistukset järjestyksessä. Varaa avain ennen käsittelyä ja vapauta se vasta, kun tallennus tai peruminen on varmistunut. Selvitä kesken jääneet transaktiot käynnistyksen jälkeen ennen kuin palautat `not_found`. Yhteysvirhe, puuttuva lupa tai vaihtunut työtila ei ole näyttö avaimen puuttumisesta.

Jos prosessi katkesi ennen lähetystä, `not_found` sallii uusinnan samalla avaimella vain alkuperäisessä työtilassa voimassa olevilla oikeuksilla. Tarkista, että kohde, operaatio ja sisältötiiviste vastaavat paikallista merkintää. Jos alkuperäistä pyyntöä ei voi muodostaa täsmälleen uudelleen, keskeytä ja pyydä käyttäjää selvittämään tilanne. Myös viiveellä saapuva alkuperäinen pyyntö käy läpi saman avaintarkistuksen.

Tuntematon tulos ei tarkoita, että mitään ei tallennettu. Älä aloita uutta yritystä uudella avaimella epäselvän tuloksen kiertämiseksi. Lopullisen kirjauksen toistuminen estetään lisäksi kirjanpidon pysyvällä tuontitunnisteella. Avustaja ei voi käynnistää kirjaamista.

Testaa CLI:n ja MCP:n vastaavuus onnistumisessa, varoituksessa ja virheessä. Keskeytä prosessi heti avaimen paikallisen tallennuksen jälkeen ennen lähetystä. Tarkista, että uusi prosessi saa vastauksen `not_found` ja voi lähettää saman pyynnön samalla avaimella. Kokeile myös tilakyselyä käsittelyn aikana, viivästynyttä alkuperäistä pyyntöä sekä katkosta tallennuksen ja vastauksen välissä. Varmista, että sama avain ei tuota toista erää, muuttunut sisältö hylätään ja onnistunut tilakysely erottaa epäonnistuneen kirjauksen vahvistetusta.

## Miten avustaja saa tiedon päätöksestä?

| CLI-komento | MCP-työkalu | Toiminta |
|---|---|---|
| `proposals list` | `list_proposals` | Listaa valitun kirjanpidon sallitut erät ja suodata ne tilan mukaan. |
| `proposals status` | `get_proposal_status` | Palauta erän tunniste, versio, tila ja viimeisimmän tilamuutoksen tunniste. |
| `proposals feedback` | `get_proposal_feedback` | Hae valitun version lähetetyt kommentit ja niiden kohteet. |
| `proposals submit` | `submit_proposal` | Lähetä uusi tai korjattu versio katselmointiin. Korjaus sisältää pohjaversion. |
| `proposals wait` | `wait_for_review` | Odota erän seuraavaa tilamuutosta rajatun ajan. |

**Jatkaminen käyttäjän pyynnöstä** toimii myös uudessa keskustelussa. Kun käyttäjä pyytää jatkamaan, avustaja tarkistaa erän nykytilan ja hakee lähetetyn palautteen vain korjauksia odottavalle versiolle. Myös toinen valtuutettu avustaja voi jatkaa työtä oman istuntonsa kautta.

**Rajattu odotus** on valinnainen. Esimerkiksi `kitsas-cli proposals wait --batch b123 --after 42 --timeout 120` odottaa enintään 120 sekuntia muutosta tunnisteen 42 jälkeen. Desktop tarkistaa tallennetun tilan ja rekisteröi odotuksen siten, ettei välissä tapahtuva päätös jää huomaamatta. Jo tapahtunut muutos palautuu heti. Muuten IPC-palvelin vastaa tilan vaihtuessa ilman jatkuvaa kyselyä.

Aikakatkaisu päättää vain odotuksen. Se ei muuta erän tilaa eikä tarkoita hyväksyntää. Istunnon päättyessä katkaise odotus palauttamatta kirjanpidon tietoja. Yhteyden palauduttua tarkista tila uudelleen voimassa olevilla oikeuksilla. Avustaja voi jatkaa automaattisesti vain, jos asiakasohjelma pitää työkalukutsun ja työskentelyvuoron käynnissä.
