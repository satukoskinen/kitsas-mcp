# CLI:n pyyntö- ja vastaussopimus, versio 1

Tämä dokumentti määrittelee [tiketin #7](https://github.com/satukoskinen/kitsas-mcp/issues/7) suunnitellun automaatiosopimuksen. Nykyinen CLI toteuttaa vain `--help`- ja `--version`-valitsimet. Tämän dokumentin JSON-komennot eivät vielä toimi. Sopimus noudattaa #53:n luonnosmallia ja täydentää [rajapintoja](RAJAPINNAT.md) sekä [tavoitearkkitehtuuria](TAVOITEARKKITEHTUURI.md). Ohjelma ja JSON-sopimus versioidaan erikseen.

Ensimmäinen toteutus sallitaan vain eristetyssä profiilissa Desktopin valvomalle kertakäyttöiselle synteettiselle testikopiolle. Desktop todentaa kopion ja muuttumattoman lähtöaineiston vastaavuuden ennen kirjoitusta. Tiedostonimi, asiakkaan ilmoittama testitila tai pelkkä kirjanpidon UID ei riitä. Käyttäjän omiin kirjanpitoihin ei saa päästä. Yksi luontiyritys kuluttaa testikopion kirjoitusmahdollisuuden. Epäselvän tuloksen jälkeen keskeytetään ja aloitetaan uudella kopiolla ilman automaattista uusintaa.

## Kutsuminen ja tietovirrat

| Kohde | Sopimus |
|---|---|
| Komentorivi | Kiinteä komento, ensin `kitsas-cli status` ja myöhemmin `kitsas-cli drafts create`. Ei tunnuksia, valtuuksia, tositetietoja tai kirjanpidon polkuja argumentteina. |
| stdin | Ilman liitteitä täsmälleen yksi UTF-8-koodattu JSON-objekti ilman BOM-merkkiä ja lopuksi EOF. Loppuun sallitaan tyhjä tila. Tyhjä syöte, useampi objekti, virheellinen JSON, samannimiset kentät ja väärät kenttätyypit hylätään. Ei vuorovaikutteisia kysymyksiä. |
| stdout | Täsmälleen yksi UTF-8-koodattu JSON-vastaus ja rivinvaihto, myös käsitellyssä virheessä. Ei lokia, edistymistä, värejä eikä liitteiden tavuja. |
| stderr | Valinnainen lyhyt diagnostiikka. Sisältö ei ole koneellinen sopimus eikä stdout-vastauksen korvike. Ei syötteen kaikua, valtuuksia, kirjanpidon polkuja, liitteiden sisältöä tai tositetietoja. |
| Prosessin paluukoodi | `0` vain, kun vastauksen `ok` on `true`. Muut koodit alla. Kutsuja lukee JSONin myös nollasta poikkeavalla koodilla. |

Sovitin käynnistää CLI:n argumenttitaulukolla ilman komentotulkkia ja välittää pyynnön putkeen. Sama sopimus koskee suoraa CLI-käyttöä. Yksi prosessi käsittelee yhden kutsun. Myöhempi komentoprosessi tarvitsee oman kutsutunnisteen ja voimassa olevan valtuuden.

JSON-osion enimmäiskoko on 1 MiB. Ylitys tuottaa `LIMIT_EXCEEDED` ennen IPC-lähetystä. `requestId`, `sessionId` ja `operationKey` ovat läpinäkymättömiä, enintään 128 ASCII-merkin tunnisteita merkeillä `A-Z`, `a-z`, `0-9`, `_` ja `-`. Tunniste ei ole salaisuus eikä todista käyttöoikeutta.

Liitteellinen `kitsas-cli drafts create --framed` lukee yhden binäärisen stdin-virran. Ensin tulee JSON-osion tavumäärä (4 tavua, etumerkitön, eniten merkitsevä tavu ensin), sitten kyseinen UTF-8-objekti ja lopuksi liitteiden raakatavut taulukon järjestyksessä, kullekin täsmälleen `sizeBytes` tavua. Vaadi EOF viimeisen tavun jälkeen. Hylkää vajaa tai ylimääräinen sisältö, tyhjät liitteet ja toistuvat tunnisteet ennen IPC:tä. Rajaa lukuaika ja liitteiden yhteiskoko (25 MiB). Testaa #49:ssä myös Windowsin binääritila sekä macOS ja Linux. Kehystys on suunnitelma.

Desktop valitaan ja asiakas todennetaan käyttöjärjestelmän suojaaman paikallisen kanavan kautta. Valtuuden turvallinen säilytys ja välitys osoitetaan #46:n yhteyskokeessa ja #27:n istuntototeutuksessa. Valtuutta ei sijoiteta argumentteihin, esimerkkitiedostoihin tai lokiin. Jos todennettua yhteyttä ei ole, kutsu pysähtyy. CLI ei avaa kirjanpitotiedostoa, vaihda kohdetta, käynnistä Desktopia tai ota yhteyttä pilveen.

## Yhteiset pyyntökentät

| Kenttä | Tyyppi ja merkitys |
|---|---|
| `apiVersion` | Pakollinen kokonaisluku. Tässä `1`. Tarkistetaan ennen istuntoa ja liiketoimintakäsittelyä. |
| `requestId` | Pakollinen tunniste. Jokaiselle kutsuyritykselle uusi, myös tilakyselylle ja uusinnalle. |
| `sessionId` | Istuntotunniste tai `null`. Ensimmäinen `status` voi käyttää arvoa `null`. Muut operaatiot edellyttävät Desktopin vahvistamaa istuntoa. |
| `operationKey` | Pakollinen tunniste kirjoituksissa. Yksilöi yhden loogisen muutoksen myös prosessin ja istunnon vaihtuessa. Puuttuu tavallisesta `status`-pyynnöstä. |
| `params` | Pakollinen objekti. Komentokohtaiset parametrit. `status` käyttää tyhjää objektia. |

Operaatio määräytyy komentoriviltä. JSONilla ei voi korvata komentoa tai pyytää vapaata sisäistä reittiä. Tuntemattomat pyyntökentät hylätään koodilla `INVALID_REQUEST`. Erityisesti asiakkaan asettamaa tositteen tilaa tai numeroa ei sivuuteta hiljaa. Virheeseen liitetään tarvittaessa kentän nimi, ei sen arvoa.

## Yhteiset vastauskentät

| Kenttä | Tyyppi ja merkitys |
|---|---|
| `apiVersion` | Vastauksen sopimusversio, tässä aina `1`. |
| `requestId` | Pyynnön tunniste. `null`, jos sitä ei voitu jäsentää ja validoida luotettavasti. |
| `sessionId` | Desktopin vahvistaman istunnon tunniste tai `null`. Vaihtuneen tai luvattoman istunnon virhe ei palauta vanhan kohteen tietoja. |
| `ok` | Totuusarvo kertoo, onnistuiko kutsu. Ei osoita tositteen kirjaamista. |
| `operationKey` | Kirjoituksessa alkuperäinen avain, jos se voitiin validoida. Muuten kenttä puuttuu. |
| `result` | Onnistumisen tiedot, vain kun `ok` on `true`. |
| `error` | Kun `ok` on `false`, virheobjektissa on vakaa `code`, käyttäjälle tarkoitettu `message` ja totuusarvo `retryable`. Valinnainen `field` on tunnetun syötekentän nimi ilman arvoa. |

`retryable: true` sallii vain kyseisen lukukutsun uusinnan tai varmasti tekemättä jääneen kirjoituksen uusinnan samoilla tiedoilla, kun kaikki ehdot tarkistetaan uudelleen. Se ei myönnä oikeuksia. Tuntematon virhe estää automaattisen uusinnan. Kutsuja ei päättele toimintaa `message`-tekstistä, joka voidaan lokalisoida.

Kutsuja varmistaa vastauksen version, rakenteen, `requestId`-vastaavuuden ja voimassa olevan istunnon. Myöhäinen vastaus vanhasta istunnosta hylätään. Puuttuva, katkennut tai virheellinen vastaus ei osoita onnistumista eikä muutoksen perumista. MCP välittää saman tuloksen `structuredContent`-kentässä ja JSON-tekstinä, kuvaa sen `outputSchema`-skeemalla ja asettaa `isError`-kentän `ok`-kentän vastakohdaksi. Skeeman juurityyppi on objekti. Sen `oneOf` kattaa sekä onnistumisen (`ok: true`, vain `result`) että virheen (`ok: false`, vain `error`) yhteisten kenttien lisäksi. MCP ei ohita CLI:tä.

## Status-pyyntö ja onnistuminen

Komento `kitsas-cli status` tarkistaa yhteyden ja palauttaa vain luvan mukaiset tiedot. Ensimmäinen kutsu ei myönnä lupaa. Desktopin pitää tunnistaa asiakas ja käyttäjän hyväksymä kohde erikseen. Tavallinen `status` ei avaa kirjanpitoa eikä kirjoita siihen.

```json
{
  "apiVersion": 1,
  "requestId": "r-status-1",
  "sessionId": null,
  "params": {}
}
```

Onnistunut vastaus, paluukoodi `0`. Yritys ja tunnisteet ovat synteettisiä. `targetId` yksilöi Desktopin valitseman kohteen, ei polkua, yritystunnusta tai kopioitua UID:tä. Esimerkin `capabilities` kuvaa ensimmäistä kertakäyttöistä koetta, ei kaikkia tulevia komentoja.

```json
{
  "apiVersion": 1,
  "requestId": "r-status-1",
  "sessionId": "s-test-1",
  "ok": true,
  "result": {
    "targetId": "target-test-copy-1",
    "company": {"name": "Synteettinen Esimerkki Oy"},
    "storage": "sqlite",
    "databaseSchemaVersion": 24,
    "permissions": ["status", "drafts.create"],
    "capabilities": ["status", "drafts.create"],
    "supportedApiVersions": [1],
    "mode": "syntheticTest"
  }
}
```

`permissions` kuvaa nykyistä lupaa, `capabilities` toteutettuja toimintoja. Puuttuva toiminto hylätään, vaikka pyyntö olisi muuten kelvollinen. Lupa ja testieristys tarkistetaan uudelleen jokaisella kutsulla. `status`-onnistuminen ei takaa myöhemmän kirjoituksen oikeutta.

## Yhden luonnoksen luonti

`kitsas-cli drafts create` luo yhden tavallisen euromääräisen luonnoksen. Rahat ovat kokonaisia senttejä. Debet ja kredit ovat epänegatiivisia, viennillä vain toinen on positiivinen ja yhteissummien pitää täsmätä. Päivä on kelvollinen `YYYY-MM-DD` ja tili viittaa olemassa olevaan sallittuun tiliin. Desktop validoi kauden ja tukemattomat ALV-, reskontra- ja muut toiminnot sekä määrää tilaksi LUONNOS (50). Hyväksyntä, poisto, Valmis ja kirjaaminen eivät ole CLI-komentoja.

Anna `account` tilikartasta löytyvänä merkkijonona, jonka koko sisältö vastaa lauseketta `[1-9][0-9]*`. Jos viennin `description` puuttuu, käytä tositteen selitettä. `source` vaaditaan tilioteriville ja on muuten valinnainen.

Sovitin avaa aineistokansion `relativePath`-viitteen ja tuottaa yksilöllisen `streamId`-tunnisteen. Liitteen kaikki viisi JSON-kenttää ovat pakollisia. Hyväksy vain pelkkä tiedostonimi ilman polkuosia ja varmista sisältötyyppi tavuista.

Seuraava pyyntö kuvaa tositetiedot. `attachments`-alkio kuvaa #49:ssä viimeisteltävän liitevirran sisältösidoksen. `streamId` ei ole tiedostopolku, `sizeBytes` on alkuperäisten tavujen koko ja `sha256` niiden tiiviste. `source` sitoo tilioterivin alkuperäisen tiliotteen tiivisteeseen ja pysyvään riviviitteeseen. Lähdeviite ei itsessään liitä tiliotetta. Arvot ovat havainnollistavia. Esimerkki ei sisällä liitevirtaa eikä ole sellaisenaan ajettava luontipyyntö. Liitteiden puuttuminen tai virhe estää koko liitteellisen luonnoksen tallennuksen.

```json
{
  "apiVersion": 1,
  "requestId": "r-create-1",
  "sessionId": "s-test-1",
  "operationKey": "op-create-1",
  "params": {
    "source": {
      "sha256": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
      "rowId": "row-1"
    },
    "voucher": {
      "date": "2027-01-04",
      "description": "Synteettinen palvelumaksu",
      "currency": "EUR",
      "entries": [
        {"account": "8560", "debitCents": 1260, "creditCents": 0},
        {"account": "1910", "debitCents": 0, "creditCents": 1260}
      ],
      "attachments": [{
        "filename": "receipt.pdf",
        "mediaType": "application/pdf",
        "streamId": "attachment-1",
        "sizeBytes": 1234,
        "sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
      }]
    }
  }
}
```

Onnistunut vastaus, paluukoodi `0`. Desktop palauttaa tuloksen vasta tallennuksen ja uudelleenluvun jälkeen. `workId` on pysyvän työn tunniste, `voucherId` kohteen sisäinen tositetunniste ja `version` läpinäkymätön muutosversio. Näiden pysyvyys ja omistajuus osoitetaan #14:ssä ennen yleistä kirjoituspolkua. Kokeen tunnisteista ei saa päätellä jatkamisoikeutta.

```json
{
  "apiVersion": 1,
  "requestId": "r-create-1",
  "sessionId": "s-test-1",
  "operationKey": "op-create-1",
  "ok": true,
  "result": {
    "workId": "w-test-1",
    "voucherId": 12,
    "state": "draft",
    "version": "v1",
    "editable": true
  }
}
```

Tallennus muuttaa testikirjanpitoa heti. `draft` ei osoita kirjausta, eikä se lisää kirjattua saldoa. Käyttäjä tarkistaa ja viimeistelee tositteen Kitsaassa. Vasta myöhemmin erikseen todennettu `posted` eli KIRJANPIDOSSA (100) osoittaa kirjauksen. Luonnoslistalta katoaminen ei riitä. Käyttäjän muutosta ei saa ylikirjoittaa, vaikka aiempi vastaus sisälsi `editable: true`.

## Virheet ja paluukoodit

| Koodi | Merkitys | Esimerkkivirheet |
|---|---|---|
| `0` | Kelvollinen onnistuminen (`ok: true`). | Myös tilakysely epäonnistuneesta operaatiosta voi onnistua. |
| `2` | Argumentti, syöte tai sopimus ei kelpaa. Ei muutosta. | `INVALID_REQUEST`, `UNSUPPORTED_API_VERSION`, `UNSUPPORTED_OPERATION`, `LIMIT_EXCEEDED` |
| `3` | Yhteyttä tai yksiselitteistä kohdetta ei ole tai lukukutsu katkesi. Kirjoituspyynnön ensimmäistäkään tavua ei varmasti lähetetty. | `DESKTOP_NOT_RUNNING`, `NO_BOOK_OPEN`, `DESKTOP_AMBIGUOUS`, `CONNECTION_LOST`, `TIMEOUT` |
| `4` | Lupa, istunto tai testieristys ei kelpaa. | `ACCESS_DENIED`, `SESSION_CHANGED`, `TEST_ISOLATION_REQUIRED` |
| `5` | Desktop hylkäsi operaation ja vahvisti, ettei sitä sovellettu. | `VALIDATION_FAILED`, `BACKUP_REQUIRED`, `SOURCE_CHANGED`, `ATTACHMENT_UNAVAILABLE`, `DRAFT_IN_USE`, `CONFLICT`, `NOT_DRAFT`, `KEY_CONFLICT` |
| `6` | Kirjoitus on voinut tallentua, mutta tulosta ei saatu vahvistettua. | `RESULT_UNKNOWN` |
| `7` | Muu paikallinen virhe varmasti ennen kirjoituksen lähettämistä. | `INTERNAL_ERROR` |

Myös Desktopin vahvistama kokorajan ylitys ilman muutosta palauttaa koodin `2`. Jo kesken kirjoituspyynnön lähetyksen epäselvä kuljetus- tai sisäinen virhe saa koodin `6`, ei varmaa epäonnistumista ilmaisevaa koodia. Jos prosessi tapetaan tai stdoutiin ei voi kirjoittaa, kelvollista JSONia tai yllä olevaa paluukoodia ei välttämättä synny. Kutsuja käsittelee tämän kirjoituksessa tuntemattomana tuloksena. stderrin tyhjyys ei osoita onnistumista.

### Katkos tallennuksen ja vastauksen välissä

CLI pystyy tässä tapauksessa vielä kirjoittamaan virhevastauksen, paluukoodi `6`. Toiminnon alkuperäinen avain säilyy, mutta `result` ja oletettu `state` puuttuvat.

```json
{
  "apiVersion": 1,
  "requestId": "r-create-1",
  "sessionId": "s-test-1",
  "operationKey": "op-create-1",
  "ok": false,
  "error": {
    "code": "RESULT_UNKNOWN",
    "retryable": false,
    "message": "Luonnoksen tallennustulosta ei voitu vahvistaa. Älä lähetä kirjoitusta uudelleen."
  }
}
```

Keskeytä ensimmäinen koe. Tarkista testikopio käyttäjän kanssa ja käytä seuraavaan kokeeseen uutta kopiota. Alkuperäinen synteettinen lähtöaineisto säilyy muuttumattomana. Yleinen turvallinen uusinta edellyttää myöhempää `operations get` -komentoa ja #50:n pysyvää operaatiotilaa. Puuttuva historia ei anna uusintalupaa.

### Tuntematon pääversio

`kitsas-cli status` saa seuraavan pyynnön. Se hylätään ennen IPC-lähetystä. Istuntoja, lupia ja aineistoa ei muuteta.

```json
{"apiVersion": 99, "requestId": "r-version-1", "sessionId": null, "params": {}}
```

Vastaus käyttää CLI:n tuntemaa versiota `1`, paluukoodi `2`. Kutsuja ei muunna pyyntöä automaattisesti toiselle pääversiolle.

```json
{
  "apiVersion": 1,
  "requestId": "r-version-1",
  "sessionId": null,
  "ok": false,
  "error": {
    "code": "UNSUPPORTED_API_VERSION",
    "retryable": false,
    "message": "Pyynnön pääversiota ei tueta. Tuettu pääversio on 1."
  }
}
```

Puuttuva lupa antaa `ACCESS_DENIED`, koodin `4`, `sessionId: null` ja vain yleisen virheviestin. Kirjanpidon nimi, polku, sisältö tai aiemman istunnon tiedot eivät kuulu vastaukseen. Kirjanpidon vaihtuminen tai luvan peruminen estää myös jonossa olevan pyynnön ja myöhäisen vastauksen käytön.

## Myöhempien komentojen versiointi

`apiVersion` on JSON-sopimuksen pääversio ja koskee pyyntöä sekä vastausta. Komentojen nimet ja kentät ovat englanniksi. Desktopin tietokantaskeemaversio, CLI:n ohjelmaversio ja tositteen `version` ovat erillisiä käsitteitä.

Samaan pääversioon voi lisätä uuden komennon, valinnaisen vastauskentän tai uuden vakaan virhekoodin. Kutsuja sivuuttaa tuntemattoman vastauskentän, mutta pysähtyy tuntemattomaan tilaan tai virheeseen. Pakollisen pyyntökentän lisäys, kentän tyypin tai merkityksen muutos, komennon poisto ja tilan muuttaminen kirjoitettavaksi vaativat uuden pääversion. Myös uusi valinnainen pyyntökenttä edellyttää tuen selvittämistä ennen käyttöä, sillä vanha vastaanottaja hylkää sen.

CLI ja Desktop sopivat yhteensopivasta versiosta ennen liiketoimintapyyntöä. Jos yhteistä pääversiota ei ole, palauta `UNSUPPORTED_API_VERSION` ilman aineiston muutosta. MCP ei päättele tukea ohjelmaversion perusteella, vaan käyttää vain `capabilities`-listan toimintoja ja sopimusversiota.

Myöhemmät `accounts list`, `balances get`, `vouchers search`, `drafts list`, `drafts get`, `drafts update` ja `operations get` käyttävät samoja yhteisiä kenttiä ja virhekäytäntöjä. Niiden parametrit määritellään omien toteutustikettiensä yhteydessä. Korjaus vaatii `expectedVersion`-kentän. Operaation tilakysely käyttää alkuperäistä `operationKey`-avainta, mutta uutta `requestId`-tunnistetta ja voimassa olevaa istuntoa.

Yleisessä kirjoituspolussa avain tallennetaan suojatusti ennen lähetystä ja Desktop sitoo sen atomisesti kohteeseen, asiakkaaseen ja sisältöön. Sama sisältö samalla avaimella ei synnytä uutta tositetta. Muuttunut sisältö antaa `KEY_CONFLICT`. Tilat `pending`, `succeeded`, `notApplied` ja `unknown` sekä niiden uusintaehdot määritellään [turvallisessa uusinnassa](RAJAPINNAT.md#turvallinen-uusinta). Uusi avain ei kierrä epäselvää tulosta.

## Tarkistus ja toteutuksen hyväksymiskokeet

Tämän dokumentointimuutoksen tarkistus ei käynnistä Desktopia, avaa kirjanpitoa tai muuta käyttöoikeuksia. JSON-esimerkit voi tarkistaa Pythonin vakiokirjastolla repon juuresta.

```sh
python3 - <<'PY'
import json
import pathlib
import re
text = pathlib.Path("docs/mcp/CLI_SOPIMUS.md").read_text(encoding="utf-8")
examples = re.findall(r"```json\n(.*?)\n```", text, re.S)
assert len(examples) == 7
for example in examples:
    value = json.loads(example)
    assert isinstance(value, dict)
    assert isinstance(value["apiVersion"], int)
    assert "requestId" in value and "sessionId" in value
    if "ok" in value:
        assert isinstance(value["ok"], bool)
        assert ("result" in value) == value["ok"]
        assert ("error" in value) != value["ok"]
print("7 JSON-esimerkkiä tarkistettu")
PY
git diff --check
```

Tarkista myös dokumentin ja CLI:n README:n paikalliset linkit. Kirjaa tarkistusalusta ja tulos työn loppuraporttiin. JSONin jäsentäminen todentaa vain esimerkkien rakenteen, ei CLI:n toimintaa.

#46:n, #49:n ja #17:n toteutuksissa automatisoidaan alla olevat kokeet eristetyllä käyttäjäprofiililla ja kertakäyttöisellä synteettisellä aineistolla. Windowsin putket, Unix-socketit, EOF sekä stdoutin ja stderrin erottelu testataan erikseen Linuxissa, macOS:ssä ja Windowsissa (#9). Kirjanpitoa tai käyttöoikeuksia ei luoda pelkällä JSON-pyynnöllä.

| Koe | Odotus ja vaikutus aineistoon sekä oikeuksiin |
|---|---|
| `status` onnistuu | Yksi JSON stdoutissa, koodi `0`, oikea kohde ja tuetut toiminnot. Ei kirjanpidon muutosta tai uusia lupia. |
| Luonnos onnistuu | Yksi 12,60 euron luonnos ja alkuperäinen liite testikopiossa. Ei kirjattua tositetta, lähtöaineisto ja luvat ennallaan. |
| Tyhjä/viallinen stdin, useampi JSON tai väärä kenttätyyppi | Koodi `2`, yksi virhe-JSON, ei IPC-kirjoitusta tai lupamuutosta. Testaa myös 1 MiB raja ja ylitys. |
| Tuntematon pääversio tai komento | Koodi `2`, ei IPC-kirjoitusta, aineisto ja luvat ennallaan. |
| Desktop puuttuu tai kohdetta ei ole auki | Koodi `3`, ei tietokannan avausta tai uutta lupaa. |
| Lupa puuttuu, testieristys puuttuu tai kohde vaihtuu | Koodi `4`, ei kirjoitusta tai kirjanpidon tietojen vuotoa. Myöhäinen vastaus hylätään. |
| Viennit eivät täsmää, liite vaihtuu tai siirto jää vajaaksi | Vahvistettu hylkäys, ei osittaista tositetta tai irrallista liitettä eikä oikeuksien laajenemista. |
| Katko ennen lähettämistä | Varmasti lähettämätön kirjoitus ei muuta aineistoa. Testi todentaa lähettämättömyyden. |
| Katko tallennuksen jälkeen ennen vastausta | `RESULT_UNKNOWN` ja koodi `6` tai puuttuva JSON. Ei automaattista uusintaa. Kopiossa voi jo olla yksi luonnos. Lähtöaineisto ja luvat ennallaan. |
| Prosessi tapetaan tai stdout suljetaan | Kutsuja ei tulkitse paluukoodia tai puuttuvaa JSONia tallennuksen tulokseksi. |

Näitä toiminnallisia kokeita ei ole ajettu dokumentointitiketissä. Liitevirran lopullinen muoto, todennettu yhteys, pysyvät tunnisteet ja turvallinen uusinta jäävät nimetyille toteutustiketeille. Tämä sopimus ei avaa tuotantokäyttöä.
