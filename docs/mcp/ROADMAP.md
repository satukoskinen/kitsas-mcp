# Kitsas-MCP:n kehityspolku

## Ensimmäinen versio

Yksi käyttäjä, paikallinen kirjanpito, olemassa olevat tilit ja tavalliset uudet euromääräiset tositteet liitteineen. Aloita arvonlisäverottomasta tapahtumasta. Estä tukemattomat tilanteet. Käyttäjä viimeistelee tositteet yksitellen Kitsaassa. Maksaminen, reskontran hoito ja kirjattujen tositteiden muuttaminen eivät kuulu avustajan oikeuksiin.

## Työjonon uudelleenjärjestely

[#53](https://github.com/satukoskinen/kitsas-mcp/issues/53) kokoaa ehdotuksen [GitHubin työjonon](https://github.com/satukoskinen/kitsas-mcp/issues) päivittämiseksi. Säilytä vaiheiden tunnisteet ja tikettien numerot. Taulukossa ovat ehdotetut tehtävät ja suorat edellytykset. Yhteiset lähtökohdat #1 ja #2 on jo toteutettu. #39 ja #41 kuvaavat aiempia päätöksiä.

**Aloita #4:stä.** Selvitä Kitsaan nykyinen toiminta ennen yhteisen koodin irrottamista. Rinnalla voi tehdä #3:n, #5:n ja #7:n. Ensimmäinen yhteyskoe on [#42](RAJAPINNAT.md#ensimmäinen-yhteyskoe), ensimmäinen MCP-luku #47 ja ensimmäinen luonnos CLI:stä #17.

| Vaihe | Tiketti | Tavoite ja todennettava tulos | Edellytykset |
|---|---|---|---|
| M0 | #4 | Kokeile luonnoksen elinkaari eristetyssä Desktopissa. Kirjaa vaikutukset alla olevan koesuunnitelman mukaan ja yksilöi välttämättömät muutokset. | #1 |
| M0 | #3 | Automatisoi eristettyjen testien käynnistys ja asetusten tarkistus. | #1, #2 |
| M0 | #5 | Selvitä asiakkaan tunnistaminen peräkkäisissä CLI-prosesseissa ja lupien eristys. | #2 |
| M0 | #7 | Määritä CLI:n pyyntö-, vastaus- ja virhesopimus sekä versiointi. | #2 |
| M0 | #6 | Kokeile omistajuuden ja operaatiotunnisteen säilymistä muutoksessa, poistossa ja palautuksessa. | #4 |
| M0 | #8 | Tarkista yhteensopivuus Kitsaan päivitysten ja vanhojen tiedostojen kanssa. | #4, #6 |
| M0 | #9 | Aja CLI-testit kolmella alustalla ja Docker-koe Linuxissa. | #3 |
| M0 | #42 | Kokeile paikallinen status-kutsu ja väärän asiakkaan torjunta. | #3, #5, #7 |
| M0 | #43 | Osoita avoimen SQLite-kannan varmistuksen vastaavuus ja lukituksen toiminta. | #4 |
| M1 | #46 | Toteuta Desktopin IPC-palvelin ja CLI-asiakas. Katko ei avaa suoraa kantayhteyttä. | #42 |
| M1 | #10 | Tunnista aktiivinen kohde ja hylkää vanhat vastaukset kohteen vaihtuessa. | #46, #9 |
| M1 | #27 | Rajaa istunnot sekä kirjanpidon luku-, liittämis- ja kirjoitusluvat. | #5, #10 |
| M1 | #47 | Toteuta vain lukeva MCP-toiminto `get_status` CLI:n kautta. | #27, #7 |
| M1 | #13 | Hae tilit, kirjatut saldot ja aiemmat tositteet rajatusti. | #27 |
| M1 | #11 | Luo ja tarkista palautettava varmistus ennen ensimmäistä kirjoitusta. | #10, #43 |
| M1 | #12 | Havaitse muuttunut kohde, kausi ja vanhentunut tositeversio ennen tallennusta. | #10, #6 |
| M1 | #15 | Testaa yhteiset tositetarkistukset. Irrota vain #4:ssä välttämättömäksi todettu logiikka. | #4, #3 |
| M1 | #16 | Varmista yhden luonnoksen, vientien, liitteiden ja operaatiotietojen atominen tallennus virhetilanteissa. | #15, #6 |
| M2 | #14 | Määritä työn, luonnoksen, omistajan ja lähderivin pysyvät sidokset. Testaa uudelleenavaus. | #6, #7 |
| M2 | #48 | Hallitse työjakson aloitus, jatkaminen ja päättäminen sekä varmistusten säilytys. | #14, #11, #27 |
| M2 | #49 | Siirrä avustajan alkuperäinen liite tavuina. Estä vaihtunut sisältö ja pääsy aineistokansion ulkopuolelle. | #14, #27 |
| M2 | #50 | Toteuta operaation tilakone, tilakysely ja turvallinen uusinta myös rinnakkaisille pyynnöille. | #14, #16, #27 |
| M2 | #17 | Luo yksi luonnos liitteineen CLI:stä synteettiseen kirjanpitoon ja varmista tulos uudelleenluvulla. | #12, #48, #49, #50 |
| M2 | #23 | Avaa luonnos ja liite Kitsaan nykyisessä näkymässä ja tunnista avustajan työ. | #17, #13 |
| M3 | #18 | Suojaa avoimen näkymän syöte ja tarkista versio myös käyttäjän tallennuksessa. | #23 |
| M3 | #22 | Korjaa luonnos keskustelupalautteen perusteella ja päivitä muuttamaton näkymä. | #18 |
| M3 | #34 | Testaa käyttäjän oma muokkaus, poisto ja Valmis. Estä avustajan jatkomuutokset. | #22 |
| M3 | #20 | Testaa yhden tositteen peruminen ja seuraavan rivin epäonnistuminen. Säilytä aiemmat työt. | #17 |
| M3 | #21 | Todista katkoista palautuminen ja tuplien esto myös eri avaimilla ja päällekkäisillä tiliotteilla. | #20, #34 |
| M4 | #51 | Hae omat työt ja ajantasainen tila uudessa keskustelussa. | #34, #27 |
| M4 | #24 | Kohdista avustajan lukemat rivit luonnoksiin ja kirjauksiin. Erottele puuttuvat ja epävarmat osumat. | #13, #51, #21 |
| M4 | #25 | Täsmäytä ensin tiliote ja viimeistelyn jälkeen kirjattu saldo sentteinä. | #24 |
| M4 | #26 | Laajenna MCP-sovitin CLI-toimintoihin ja testaa myös liitevirheet. | #47, #51, #21, #49 |
| M4 | #29 | Kokeile koko kuukausi itse hostatun mallin kanssa ilman käyttäjän komentorivityötä. | #26, #25 |
| M5 | #30 | Paketoi ja kokeile Linux-pilotti. | #29 |
| M5 | #31 | Paketoi ja kokeile macOS-pilotti. | #29 |
| M5 | #32 | Paketoi ja kokeile Windows-pilotti. | #29 |
| M5 | #33 | Julkaise pilotti. Rajaa avustajan kirjoitukset synteettiseen aineistoon. | #30, #31, #32 |
| M6 | #35 | Salli tuotantotestissä paikalliset luonnokset vain tarkistetulla varmistuksella ja käyttäjän luvalla. | #33, #8 |
| M6 | #36 | Näytä työjakson tulokset ja palauta erilliseen tiedostoon myöhemmät kirjaukset suojaten. | #35, #11 |
| M6 | #52 | Mittaa suuren kirjanpidon suorituskyky ja varmistuksen kustannukset. | #35 |
| M6 | #37 | Todenna koko työnkulku ja palautuminen kolmella alustalla sovituissa suorituskykyrajoissa. | #36, #52 |
| M6 | #38 | Julkaise paikallisia luonnoksia tukeva versio hyväksyttyjen kokeiden jälkeen. | #37 |

### Yhdistettävät ja myöhemmät tehtävät

- **#45 → #4 ja #15.** Kartoita tarvittavat muutokset ennen refaktorointia. Erillistä Core-hanketta ei tarvita ensiversion edellytykseksi.
- **#28 → #14 ja #48.** Säilytä omistajuus ja työjakson hallinta. Erillinen ehdotuskanta jää myöhemmäksi.
- **#19 → #16 ja #20.** Kohdista atomisuus ja virhekokeet yhteen tositteeseen. Koko erän yhteinen kirjaus jää myöhemmäksi.
- **#44** säilyy erillisenä pilviselvityksenä paikallisen julkaisun ulkopuolella.

Siirrä yhdistettävien tehtävien hyödylliset hyväksymiskriteerit kohdetiketteihin ennen sulkemista. Ehdotetut uudet nimet ovat [M1 – Yhteys ja turvallinen tallennus](https://github.com/satukoskinen/kitsas-mcp/milestone/2), [M2 – Tositeluonnokset](https://github.com/satukoskinen/kitsas-mcp/milestone/3) ja [M3 – Luonnosten tarkistus ja palautuminen](https://github.com/satukoskinen/kitsas-mcp/milestone/4). Muiden vaiheiden nimet säilyvät.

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
