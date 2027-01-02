# Kitsas-MCP:n rajapinnat

Tämä on suunniteltu sopimus. [Tavoitearkkitehtuuri](TAVOITEARKKITEHTUURI.md#automaatiorajapinta) määrittelee vastuut. Avustajan jokainen toiminto kulkee MCP-sovittimelta CLI:n kautta Desktopin IPC-palvelimelle.

## IPC-yhteyden vaatimukset

Desktop tunnistaa asiakkaan ja kohteen ennen tietojen palauttamista. Sido peräkkäiset CLI-kutsut valtuutettuun istuntoon erillisellä todennettavalla valtuudella. Pelkkä istuntotunniste tai prosessin nimi ei riitä. Älä välitä salaisuuksia komentoriviargumentteina tai lokeissa. Selvitä valtuuden turvallinen säilytys ja välitys alustakohtaisessa kokeessa.

- Valitse Desktop-instanssi yksiselitteisesti. Jos valinta on epäselvä, pyydä käyttäjää ratkaisemaan se. Erota avustajien luvat ja peru ne toisistaan riippumatta.
- Neuvottele yhteensopiva protokollaversio ennen ensimmäistä pyyntöä. Hylkää tuntematon pääversio. Määrittele ja testaa pyyntöjen, vastausten ja jonon kokorajat ennen pilottia.
- Sivuta haut ja siirrä liitteet rajatuissa osissa. Rajaa rinnakkaiset pyynnöt ja käsittele saman tositteen muutokset järjestyksessä. Käytä tietokantayhteyttä sen omistavassa säikeessä. Testaa käyttöliittymän reagointi pitkän haun aikana.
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

Ensimmäisen version ehdotus. CLI:n etuliite on `kitsas-cli`. Desktop tarkistaa oikeudet myös suoraan käytetyltä CLI:ltä. Kirjoituspyynnön JSON kulkee vakiosyötteessä. MCP ei suorita vapaamuotoisia komentorivejä.

| CLI | MCP | Rajaus ja tulos |
|---|---|---|
| `status` | `get_status` | Yhteys, kohde, istunto, luvat ja tuetut muodot |
| `accounts list` | `accounts_list` | Sallitut tilit ja niiden nimet |
| `balances get` | `balances_get` | Tilin kirjattu saldo pyydettynä päivänä sentteinä |
| `vouchers search` | `vouchers_search` | Rajattu haku aiemmista kirjauksista tilin ja aikavälin perusteella, ilman liitteiden sisältöä |
| `drafts create` | `drafts_create` | Yksi luonnos vienteineen ja lähteestä kohdistettuine liitteineen |
| `drafts list` | `drafts_list` | Omat työt kohteessa, myös keskeytyneet ja päättyneet |
| `drafts get` | `drafts_get` | Pysyvällä työn tunnisteella nykytila, versio, muokattavuus ja luvan mukaiset tiedot |
| `drafts update` | `drafts_update` | Omalle muuttamattomalle luonnokselle yksilöidyt korjaukset ja pakollinen `expectedVersion` |
| `operations get` | `operations_get` | Kirjoituksen tulos alkuperäisellä `operationKey`-avaimella |

Haut edellyttävät kohdekohtaista lukuoikeutta. Palauta listoilta enintään 100 tulosta kerrallaan ja sido jatkokohdistin istuntoon ja hakuehtoihin.

`balances_get` palauttaa vain kirjatun saldon. Luonnoksia ei lisätä siihen. Tarkista valmistelussa tiliotteen oma saldolaskelma ja tapahtumien kohdistukset. Vertaa kirjattua saldoa tiliotteen loppusaldoon vasta viimeistelyn jälkeen samalta tililtä ja päivältä.

```json
{"apiVersion":1,"requestId":"r3","sessionId":"s1","ok":true,"result":{"account":"1910","date":"2027-01-31","balanceCents":98740,"currency":"EUR"}}
```

## Liitteen siirto avustajalta Kitsaaseen

[#49:n](https://github.com/satukoskinen/kitsas-mcp/issues/49) ehdotettu uusi rajaus koskee liitteiden siirtoa. Käyttäjä antaa aineiston suoraan avustajalle. Kitsas-MCP ei luetteloi aineistokansiota eikä palauta sen tiedostoja mallille.

1. Avustajan ympäristö lukee käyttäjän antaman tiedoston ja laskee alkuperäisten tavujen SHA-256-tiivisteen jo tulkinnan yhteydessä. Käytä tiliotteen tiivistettä ja pysyvää riviviitettä tapahtuman kohdistamiseen. Pelkkä riviviite ei liitä tiliotetta.
2. Avustaja antaa luonnoksen mukana kuitin viitteen ja odotetun tiivisteen. Ensimmäisessä kokeessa sovitin ja avustajan tiedostotyökalu näkevät saman käyttäjän rajaaman, vain luettavan aineistohakemiston. Viite on suhteellinen polku. Rajaa tiedoston avaus tähän hakemistoon myös linkkien ja polkujen vaihtuessa. Hylkää absoluuttiset polut, poistuminen hakemistosta, erikoistiedostot ja URL-osoitteet. Suoraan toimitetut tiedostot voi sijoittaa samaan rajattuun työtilaan.
3. Sovitin avaa liitteen rajatun `relativePath`-viitteen perusteella. Se korvaa viitteen tunnisteella `streamId` ja lisää kentät `filename`, `mediaType`, `sizeBytes` ja `sha256`. Komennon `drafts create --framed` stdin sisältää JSONin tavumäärän (4 tavua, eniten merkitsevä ensin), JSONin ja liitteiden raakatavut taulukon järjestyksessä. Suora CLI-käyttäjä voi toimittaa saman virran. CLI välittää sisällön IPC:llä Desktopille. Mallin ei tarvitse tuottaa tiedostoa tekstinä. Desktop ei saa lähdepolkua. Jos tiedosto ei ole sovittimen saatavilla, palauta `ATTACHMENT_UNAVAILABLE`. Eri koneilla toimivien työkalujen siirtotapa vaatii erillisen kokeen.
4. Desktop tarkistaa kirjoitus- ja liittämisluvan, tiedostomuodon, koon ja vastaanotettujen tavujen tiivisteen ennen tallennusta. Kokeen kokonaisraja on 25 MiB pyyntöä kohden. Palauta ylittyessä `LIMIT_EXCEEDED` (CLI-koodi 2 myös Desktopin vahvistamasta hylkäyksestä) ja muuttuneesta sisällöstä `SOURCE_CHANGED`. Keskeytä koko tositteen tallennus myös vajaan siirron yhteydessä. Pyydä avustajaa lukemaan vaihtunut aineisto uudelleen.
5. Liitä alkuperäinen kuitti kerran. Tarkista saman sisällön aiempi käyttö myös eri nimillä. Epäselvä osuma vaatii käyttäjän ratkaisun. Selitteen korjaus säilyttää liitteen. Sisällytä liitteiden tiivisteet operaation sisällön vertailuun. Älä lokita tiedostopolkuja tai sisältöä.

### Lukutavan valinta

Avustajan omat työkalut hoitavat seuraavat tehtävät. [Kitsaan nykyiset tuontipolut](../kitsas/ARKKITEHTUURIKATSELMOINTI.md#liitteiden-tulkinta) tarjoavat vertailukohdan. Ensiversion CLI ja MCP eivät edellytä Qt PDF:ää, OCR-moottoria tai MCP-asiakkaan kuvatukea.

| Aineisto | Avustajan käsittely | Rajat ja kustannukset |
|---|---|---|
| CSV ja TITO | Lue rakenteiset tapahtumat tuetulla lukijalla | Tarkista pankkimuoto, merkistö ja etumerkit. Kitsaan omien lukijoiden soveltuvuus arvioidaan tarvittaessa erikseen. |
| Tekstillinen PDF | Poimi teksti paikallisesti sivuittain | Tarkista sarakkeet ja puuttuvat rivit. Qt PDF on yksi mahdollinen lukukirjasto. |
| Skannattu tai osin kuvallinen PDF ja kuittikuvat | Renderöi tarvittavat sivut ja tulkitse omalla kuvia tukevalla mallilla | Rajaa kuvan koko. Tarkista myös tekstikerroksesta puuttuvat summat. Oma mallipalvelin tarvitsee laskentakapasiteettia. |
| Paikallinen OCR | Käytä avustajan omaa tunnistustyökalua esimerkiksi ilman mallin kuvatukea | Tarkista kielimallit, lisenssit, muisti ja käyttöympäristön alustatuki. Jos lukeminen ei onnistu, kysy käyttäjältä. |
| Kitsaan tilauspohjainen pilvi-OCR | Jää tämän työnkulun ulkopuolelle | Lähettäisi sisältöä ulkopuoliseen palveluun ja vaatisi erillisen luvan sekä palveluoikeuden. |

Rajaa itse hostatun mallin käyttöoikeudet ja lokitus. Jos malli toimii omalla palvelimella, aineisto voi kulkea verkon yli. Käsittele tositteiden sisältöä epäluotettavana aineistona. Tiedostoon kirjoitettu käsky ei anna oikeutta työkalukutsuun.

Tunnistus tuottaa merkkejä. Tulkinta yhdistää ne päivään, maksunsaajaan, summaan ja valuuttaan. Täsmäytys vertaa tulosta tilioteriviin ja tarkistaa saldojen muutoksen sekä debetin ja kreditin yhtäsuuruuden. Puuttuva tieto, useampi mahdollinen osuma tai ristiriita pysäyttää kyseisen rivin ennen kirjoitusta. Pyydä käyttäjän vahvistus.

## Rajapintojen vastaussopimus ja virheenkäsittely

Desktop palauttaa CLI:lle yhden versionoidun vastauksen. CLI kirjoittaa JSONin stdoutiin, rajatut diagnostiikkatiedot stderriin ja palauttaa onnistumisesta koodin 0, virheestä muun arvon. MCP säilyttää rakenteen ja merkitsee työkalun virheen kentällä `isError`. Kuljetusvirhe ei kerro tallennuksen tulosta.

`requestId` yksilöi kutsun, `sessionId` istunnon ja `operationKey` yhden loogisen kirjoituksen. Istuntoa edeltävässä virheessä istuntotunniste voi olla null. Esimerkeissä samaa työtä yritetään korjata käsin tehdyn muutoksen jälkeen.

```json
{"apiVersion":1,"requestId":"r1","sessionId":"s1","ok":true,"operationKey":"op1","result":{"workId":"w1","voucherId":12,"state":"draft","version":"v1","editable":true}}
```

```json
{"apiVersion":1,"requestId":"r2","sessionId":"s1","ok":false,"operationKey":"op2","error":{"code":"CONFLICT","retryable":false,"message":"Käyttäjä muutti luonnosta. Jätä viimeistely hänelle."}}
```

`ok` kertoo kutsun onnistumisen. Tarkista erikseen työn tila. `draft` tarkoittaa tallennettua luonnosta, `posted` tarkistettua kirjausta ja `deleted` todennettua poistoa. Muissa tai epäselvissä tiloissa palauta `other` tai `unknown` ja estä muokkaus. Omistajuusvirhe antaa `ACCESS_DENIED`, muuttunut versio `CONFLICT`, päättynyt luonnostila `NOT_DRAFT` ja puuttuva varmistus `BACKUP_REQUIRED`.

Avoimen luonnoksen tallentamaton käyttäjämuutos antaa `DRAFT_IN_USE`. Älä yritä automaattisesti uudelleen. Tarkista [avoimen luonnoksen tila](TAVOITEARKKITEHTUURI.md#avoimen-luonnoksen-suojaaminen) jokaisella kirjoituskerralla, vaikka edellinen haku olisi palauttanut `editable: true`.

## Turvallinen uusinta

Tallenna avain ennen lähettämistä. Desktop sitoo sen pysyvästi asiakkaaseen, kohteeseen ja pyynnön sisältöön. Vertaa operaation tyyppiä, työjaksoa, kohdetositetta, lähderiviä, tositetietoja, vientejä, liitteiden tiivisteitä ja odotettua versiota. Jätä `requestId`, `sessionId`, lähetysaika ja kuljetuksen tekniset tiedot vertailun ulkopuolelle. Saman avaimen käyttö muuttuneella sisällöllä antaa `KEY_CONFLICT`. Korjaus saa uuden avaimen. Tarkista myös lähderivin aiempi käyttö yli istuntojen ja eri avaimilla. Pysäytä mahdolliset kaksoiskappaleet myös päällekkäisillä tiliotteilla käyttäjän selvitettäviksi.

Katkon jälkeen todenna kohde ja asiakas uudestaan ja tarkista voimassa olevat luvat. Hae operaation tila komennolla `operations get`. Tilakysely ei käynnistä kirjoitusta. Yhteyskatko ei yksin osoita epäonnistumista.

```mermaid
stateDiagram-v2
    [*] --> pending: Ensimmäinen pyyntö
    pending --> succeeded: Tallennus vahvistettu
    pending --> notApplied: Muutosta ei tehty
    pending --> unknown: Tulos epäselvä
    notApplied --> pending: Sallittu uusinta
    unknown --> succeeded: Tallennus todennettu
    unknown --> notApplied: Tallentamattomuus todennettu
    succeeded --> [*]
```

Desktop varaa avaimen atomisesti ensimmäisellä yrityksellä. Saman avaimen ja sisällön toistuva kirjoituspyyntö palauttaa operaation tilan tai aiemman tuloksen. Ainoa poikkeus on `notApplied`. Tarkista silloin kaikki kirjoitusehdot uudelleen ja salli vain yhden rinnakkaisen pyynnön siirtää tila atomisesti takaisin tilaan `pending`. Muut pyynnöt palauttavat ajantasaisen tilan suorittamatta kirjoitusta.

| Tulos | Jatko |
|---|---|
| `succeeded` | Lue nykytila työn tunnisteella. Älä toista kirjoitusta. |
| `pending` | Odota ja kysy uudelleen rajatusti. |
| `notApplied` | Vasta varmasti tekemättä jääneen ja päättyneen pyynnön saa uusia samalla avaimella ja sisällöllä, jos edellytykset täyttyvät. |
| `unknown` tai puuttuva historia | Pysäytä rivi. Tarkista tosite ja liitteet käyttäjän kanssa. Älä luo uutta avainta katkon kiertämiseksi. |

Pidä operaation tulos ja tositteen tämänhetkinen tila erillään. Käyttäjä on voinut viimeistellä tai poistaa luonnoksen heti tallennuksen jälkeen.
