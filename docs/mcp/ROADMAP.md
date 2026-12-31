# Kitsas-MCP:n kehityspolku

## Ensimmäinen versio

Yksi käyttäjä, paikallinen kirjanpito, olemassa olevat tilit ja tavalliset uudet euromääräiset tositteet liitteineen. Aloita arvonlisäverottomasta tapahtumasta. Estä tukemattomat tilanteet. Käyttäjä viimeistelee tositteet yksitellen Kitsaassa. Maksaminen, reskontran hoito ja kirjattujen tositteiden muuttaminen eivät kuulu avustajan oikeuksiin.

[Työjonon](https://github.com/satukoskinen/kitsas-mcp/issues) nykyiset kuvaukset vaativat katselmoinnin. Taulukko ehdottaa rajauksia nykyisiin välitavoitteisiin. GitHubin tikettejä ei ole tällä suunnitelmalla muutettu.

| Vaihe | Tavoite ja tarkistettavat tiketit |
|---|---|
| [M0](https://github.com/satukoskinen/kitsas-mcp/milestone/1) | Käytä #1:n aineistoa ja #2:n CLI:tä. Kokeile luonnoksen elinkaari Desktopissa ja [ensimmäinen yhteys](RAJAPINNAT.md#ensimmäinen-yhteyskoe). Tarkista #4–#7, #42 ja #43 kokeiden perusteella. |
| [M1](https://github.com/satukoskinen/kitsas-mcp/milestone/2) | Rajaa #45, #15 ja #16 välttämättömiin tarkistuksiin ja yhden tositteen tallennukseen. Sovi #46:n IPC, #27:n luvat ja #49:n rajaus alkuperäisten liitteiden siirtoon ennen kirjoituspolkua. Varmista kohde, varmistus ja lähtötiedot (#10–#13). |
| [M2](https://github.com/satukoskinen/kitsas-mcp/milestone/3) | Suuntaa #14, #17, #23, #28 ja #48 luonnoksen tunnistukseen, tallennukseen, avaamiseen ja työjakson hallintaan. Käytä Kitsaan nykyistä näkymää. |
| [M3](https://github.com/satukoskinen/kitsas-mcp/milestone/4) | Arvioi #18–#22 ja #50 uudelleen. Testaa käsin muuttaminen, Valmis, poisto, liitevirhe, katko ja turvallinen uusinta yksi tosite kerrallaan. |
| [M4](https://github.com/satukoskinen/kitsas-mcp/milestone/5) | Yhdistä #26 ja #47 CLI:hin. Kohdista #24:n rivit luonnoksiin ja tarkista #25:n täsmäytys. Rajaa #51 nykytilan hakuun. Palaute annetaan keskustelussa. |
| [M5](https://github.com/satukoskinen/kitsas-mcp/milestone/6) | Testaa #29–#34 synteettisellä aineistolla Linuxissa, macOS:ssä ja Windowsissa. Käy läpi [käyttäjän työnkulku](KAYTTOONOTTO.md) asennuksesta loppusaldoon. |
| [M6](https://github.com/satukoskinen/kitsas-mcp/milestone/7) | Sovita #35–#38 ja #52 paikallisten luonnosten tuotantokäyttöön. Osoita palautuminen, käyttäjän muutosten säilyminen ja suorituskyky ennen julkaisua. |

## Avoimet kokeet

1. **Luonnoksen vaikutukset.** Eristä käyttäjäprofiili ja viimeksi avattujen tiedostojen lista ennen käynnistystä. Käytä #1:n testimenetelmää ja erillisiä synteettisiä kopioita. Vertaa lähtötilaa, tallennusta, uudelleenavausta, käsin korjausta ja eri kopioissa poistoa sekä Valmis-toimintoa. Kirjaa jokaisessa vaiheessa saldot, päivä- ja pääkirja, ALV-raportti, reskontra, numerointi, liitteet ja kauden sulkemisen onnistuminen. Lisää erilliset ALV- ja reskontratapaukset. Pelkkä avauskoe ei osoita näitä vaikutuksia.
2. **Katkot ja varmistus.** Muuta kohdetta varmistuksen jälkeen ennen ensimmäistä kirjoitusta. Odota keskeytystä ja uutta varmistusta. Tarkista [liitteiden kohdistamisen](../../kitsas/sqlite/routes/tositeroute.cpp#L397) ja [transaktion vahvistamisen](../../kitsas/sqlite/routes/tositeroute.cpp#L432) virheet. Nykyinen toteutus ei tarkista kummankaan kutsun paluuarvoa. Osoita virhetilanteet testeillä ja muuta tallennusta vain tarvittavilta osin. Katkaise tallennus ennen liitettä ja vahvistuksen jälkeen ennen vastausta. Tarkista myös seuraavan rivin epäonnistuminen, tunnisteiden säilyminen, käsin tehty myöhempi kirjaus ja palautus erilliseen tiedostoon.
3. **Aineiston luku.** Vertaa [lukutapoja](RAJAPINNAT.md#lukutavan-valinta) tunnetuilla synteettisillä riveillä, tekstillisillä, skannatuilla ja sekasisältöisillä PDF-sivuilla sekä kuittikuvilla. Mittaa oikein tunnistetut kentät, väärät kohdistukset ja epävarmoiksi jääneet rivit erikseen. Testaa avustajan ympäristössä mallit kuvatuella ja ilman. Kokeile liitteen vaihtumista, kansion ulkopuolelle osoittavaa linkkiä, kokorajoja ja sitä, ettei aineistoa lähetetä ulkopuolisille palveluille.
4. **Suuri kirjanpito.** Kasvata kantaa samalla työmäärällä. Mittaa muistihuippu, varmistusaika, levytila, lukituksen kesto ja käyttöliittymän reagointi. Päätä hyväksymisrajat lähtömittausten perusteella ennen tuotantokoetta.

### Hyväksymiskokeet

Toteuta kokeet synteettisellä aineistolla eristetyssä ympäristössä. Keskeytä suoritus kilpailevien toimintojen välissä hallitusti, jotta tapahtumajärjestys voidaan toistaa.

- [ ] Avustajan korjaus päivittää muuttamattoman avoimen näkymän versiosta v1 versioon v2 ja näyttää ilmoituksen.
- [ ] Käyttäjän keskeneräinen syöte säilyy myös aktiivisessa kentässä. Avustaja saa vastauksen `DRAFT_IN_USE`, eikä kanta muutu.
- [ ] Kun v2 on tallennettu, vanhasta v1-näkymästä tehty tallennus tai Valmis ei korvaa sitä eikä kadota käyttäjän syötettä.
- [ ] Katkaise yhteys vahvistetun tallennuksen jälkeen ennen vastausta. Sama pyyntö palauttaa alkuperäisen tuloksen ilman toista tositetta tai liitettä.
- [ ] Lähetä tilasta `notApplied` kaksi samanlaista uusintaa yhtä aikaa. Vain yksi kirjoitus toteutuu. Muuttunut sisältö samalla avaimella antaa `KEY_CONFLICT`.
- [ ] Hae tulos saman asiakkaan uudessa valtuutetussa istunnossa uusilla kutsu- ja istuntotunnisteilla. Epäselvä tulos estää uusinnan.
- [ ] Esimerkin tilin 1910 kirjattu saldo on 100 000 senttiä myös palvelumaksun ollessa luonnos.
- [ ] Valmis-toiminnon jälkeen kirjattu saldo on 98 740 senttiä ja vastaa tiliotetta, kun muita tapahtumia ei ole.

## Myöhempi kehitys

Mahdollinen saldoennuste edellyttää, että Desktop laskee kirjatun saldon ja luonnosten vaikutuksen samasta tietokannan tilannekuvasta. Näin kesken laskennan viimeistelty tosite huomioidaan kerran.

Selvitä tarvittaessa pilvikirjanpidon oikeudet, tallennuksen takuut ja palautuminen (#44). Muita mahdollisuuksia ovat Desktopin käynnistäminen käyttäjän luvalla, erillinen taustapalvelu, tapahtumailmoitukset ja aineiston tarjoaminen Kitsaasta avustajalle. Arvioi vasta silloin lähteiden selaus, sivukohtaiset luvat ja kuvien palauttaminen MCP:n kautta.

### Vaihtoehto erilliselle katselmoinnille

Jos valmistelu ei saa muuttaa kirjanpitoa lainkaan tai usean tarkastajan pitää kommentoida samoja versioita, voidaan palata [aiempaan arkkitehtuuriin](https://github.com/satukoskinen/kitsas-mcp/blob/c6b73b31/docs/mcp/TAVOITEARKKITEHTUURI.md). Erillinen ehdotuskanta säilyttäisi versiohistorian ja sisäiset kommentit. Kirjausehdotukset-näkymässä käyttäjä hyväksyisi tarkistetun version. Jos koko erä täytyy hyväksyä ja kirjata atomisesti, Desktopin tulisi tarkistaa lähtötila uudelleen ja tallentaa kaikki tositteet liitteineen yhdessä transaktiossa. Tämä vaatisi oman tallennuksen, käyttöliittymän ja palautumiskokeet.
