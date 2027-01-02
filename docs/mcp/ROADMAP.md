# Kitsas-MCP:n kehityspolku

## Ensimmäinen versio

Yksi käyttäjä, paikallinen kirjanpito, olemassa olevat tilit ja tavalliset uudet euromääräiset tositteet liitteineen. Aloita arvonlisäverottomasta tapahtumasta. Estä tukemattomat tilanteet. Käyttäjä viimeistelee tositteet yksitellen Kitsaassa. Maksaminen, reskontran hoito ja kirjattujen tositteiden muuttaminen eivät kuulu avustajan oikeuksiin.

## Työjono ja ensimmäinen MCP-kokeilu

[GitHubin työjono](https://github.com/satukoskinen/kitsas-mcp/issues) sisältää 36 paikallisen julkaisun tehtävää, mukaan lukien valmis #3. Lähtökohtina ovat valmis esimerkkiaineisto #1 ja CLI #2. Taulukon riippuvuudet sallivat myös myöhempien töiden aloittamisen rinnalla.

**Ensimmäinen MCP-luku vaatii neljä tehtävää.** Kun #7 ja #3 ovat valmiit, toteuta IPC-yhteys #46 ja kutsu #47:n `get_status`-työkalua itse hostatun mallin asiakasohjelmasta.

**Kahdeksalla tehtävällä päästään yhteen luonnokseen.** Tee #4:n työpöytäkoe, siirrä alkuperäinen kuitti #49:ssä ja luo luonnos #17:ssä. Yhdistä #26:ssa `drafts_create` sovittimeen. Käyttäjä antaa avustajalle tiliotteen ja erillisen synteettisen kuitin. Tarkista Kitsaassa yksi 12,60 euron luonnos, sen viennit ja alkuperäinen liite.

Anna #26:n kokeessa mallille tilit 8560 ja 1910 ohjeessa ennen tilihakua (#13). Kokeile jo #46:ssa erillistä testikopioon sidottua valtuutta ja hylkää saman käyttäjän valtuudeton asiakas. Varsinainen istunto- ja uhkamalli kuuluu tehtävään #27. Testaa #49:n kehystetty stdin Linuxissa, macOS:ssä ja Windowsissa.

MVP toimii vain eristetyssä testiprofiilissa. Desktop sallii yhden luontiyrityksen itse valvomaansa uuteen testikopioon. Pelkkä tiedostonimi, UID tai asiakkaan väite ei osoita eristystä. Jos eristys puuttuu, estä kirjoitus. Jos tulos on epäselvä, keskeytä ja aloita uudella kopiolla. Älä uusi kirjoitusta automaattisesti. Alkuperäinen synteettinen aineisto säilyy muuttumattomana.

MVP:n jälkeen toteutetaan pysyvät tunnisteet, varmistukset, turvallinen uusinta ja korjauskierros. Yleinen kirjoituspolku edellyttää [tavoitearkkitehtuurin](TAVOITEARKKITEHTUURI.md) suojauksia. Pilotti käyttää edelleen vain synteettistä aineistoa. Tuotantokäyttö avautuu vasta hyväksymiskokeiden jälkeen.

| Vaihe | Tiketti | Tehtävä | Suorat edellytykset |
|---|---|---|---|
| [M0](https://github.com/satukoskinen/kitsas-mcp/milestone/1) | [#7](https://github.com/satukoskinen/kitsas-mcp/issues/7) | Määritä CLI:n pyyntö- ja vastaussopimus | #2 |
| [M0](https://github.com/satukoskinen/kitsas-mcp/milestone/1) | [#3](https://github.com/satukoskinen/kitsas-mcp/issues/3) | Automatisoi eristetyt testit | #1, #2 |
| [M0](https://github.com/satukoskinen/kitsas-mcp/milestone/1) | [#46](https://github.com/satukoskinen/kitsas-mcp/issues/46) | Kokeile ja toteuta CLI:n paikallinen IPC-yhteys Desktopiin | #3, #7 |
| [M0](https://github.com/satukoskinen/kitsas-mcp/milestone/1) | [#47](https://github.com/satukoskinen/kitsas-mcp/issues/47) | Yhdistä ensimmäinen MCP-työkalu get_status CLI:hin | #46 |
| [M0](https://github.com/satukoskinen/kitsas-mcp/milestone/1) | [#4](https://github.com/satukoskinen/kitsas-mcp/issues/4) | Kokeile Kitsaan omaa tositeluonnosta eristetyssä Desktopissa | #1 |
| [M1](https://github.com/satukoskinen/kitsas-mcp/milestone/2) | [#49](https://github.com/satukoskinen/kitsas-mcp/issues/49) | Siirrä avustajan alkuperäinen kuitti turvallisesti Desktopiin | #46 |
| [M1](https://github.com/satukoskinen/kitsas-mcp/milestone/2) | [#17](https://github.com/satukoskinen/kitsas-mcp/issues/17) | Luo ja näytä yksi tositeluonnos liitteineen CLI:stä testikopioon | #4, #49 |
| [M1](https://github.com/satukoskinen/kitsas-mcp/milestone/2) | [#26](https://github.com/satukoskinen/kitsas-mcp/issues/26) | Toteuta MCP-kokeilu yhdellä luonnoksella ja kuitilla | #47, #17 |
| [M2](https://github.com/satukoskinen/kitsas-mcp/milestone/3) | [#9](https://github.com/satukoskinen/kitsas-mcp/issues/9) | Aja CLI-testit kolmella alustalla ja Docker-työpöytäkoe Linuxissa | #3 |
| [M2](https://github.com/satukoskinen/kitsas-mcp/milestone/3) | [#10](https://github.com/satukoskinen/kitsas-mcp/issues/10) | Tunnista aktiivinen kirjanpito ja kohteen vaihtuminen | #46 |
| [M2](https://github.com/satukoskinen/kitsas-mcp/milestone/3) | [#27](https://github.com/satukoskinen/kitsas-mcp/issues/27) | Selvitä ja toteuta asiakkaan tunnistus, istunnot ja oikeudet | #10 |
| [M2](https://github.com/satukoskinen/kitsas-mcp/milestone/3) | [#14](https://github.com/satukoskinen/kitsas-mcp/issues/14) | Määritä ja todenna luonnosten omistajuus ja pysyvät tunnisteet | #4, #7 |
| [M2](https://github.com/satukoskinen/kitsas-mcp/milestone/3) | [#8](https://github.com/satukoskinen/kitsas-mcp/issues/8) | Määritä yhteensopivuus Kitsaan päivityksissä | #14 |
| [M2](https://github.com/satukoskinen/kitsas-mcp/milestone/3) | [#11](https://github.com/satukoskinen/kitsas-mcp/issues/11) | Kokeile SQLite-lukitus ja toteuta tarkistettu varmistus | #10, #4 |
| [M2](https://github.com/satukoskinen/kitsas-mcp/milestone/3) | [#15](https://github.com/satukoskinen/kitsas-mcp/issues/15) | Jaa tarvittavat tositetarkistukset Desktopin ja automaation kesken | #4, #3 |
| [M2](https://github.com/satukoskinen/kitsas-mcp/milestone/3) | [#60](https://github.com/satukoskinen/kitsas-mcp/issues/60) | Selvitä liitteen välimuistin omistajuus ja korjaa virhe | #4 |
| [M2](https://github.com/satukoskinen/kitsas-mcp/milestone/3) | [#16](https://github.com/satukoskinen/kitsas-mcp/issues/16) | Tallenna yksi luonnos liitteineen atomisesti | #15, #14, #17, #11, #8, #60 |
| [M2](https://github.com/satukoskinen/kitsas-mcp/milestone/3) | [#48](https://github.com/satukoskinen/kitsas-mcp/issues/48) | Hallitse työjakson elinkaarta ja varmistuksia | #14, #11, #27 |
| [M2](https://github.com/satukoskinen/kitsas-mcp/milestone/3) | [#50](https://github.com/satukoskinen/kitsas-mcp/issues/50) | Toteuta kirjoitusoperaation tilakysely ja turvallinen uusinta | #16, #27, #48, #26 |
| [M3](https://github.com/satukoskinen/kitsas-mcp/milestone/4) | [#18](https://github.com/satukoskinen/kitsas-mcp/issues/18) | Tunnista muuttuneet lähtötiedot ja suojaa avoin luonnos | #50, #10 |
| [M3](https://github.com/satukoskinen/kitsas-mcp/milestone/4) | [#22](https://github.com/satukoskinen/kitsas-mcp/issues/22) | Korjaa avustajan omaa luonnosta keskustelupalautteella | #18 |
| [M3](https://github.com/satukoskinen/kitsas-mcp/milestone/4) | [#34](https://github.com/satukoskinen/kitsas-mcp/issues/34) | Todenna käyttäjän muokkaus, poisto ja Valmis | #22 |
| [M3](https://github.com/satukoskinen/kitsas-mcp/milestone/4) | [#21](https://github.com/satukoskinen/kitsas-mcp/issues/21) | Testaa osittainen onnistuminen, katkot ja tuplien esto | #34, #50 |
| [M4](https://github.com/satukoskinen/kitsas-mcp/milestone/5) | [#61](https://github.com/satukoskinen/kitsas-mcp/issues/61) | Korjaa tulostilien saldokysely | #1 |
| [M4](https://github.com/satukoskinen/kitsas-mcp/milestone/5) | [#13](https://github.com/satukoskinen/kitsas-mcp/issues/13) | Hae tilit, kirjatut saldot ja aiemmat tositteet | #27, #61 |
| [M4](https://github.com/satukoskinen/kitsas-mcp/milestone/5) | [#51](https://github.com/satukoskinen/kitsas-mcp/issues/51) | Listaa avustajan työt ja jatka uudessa keskustelussa | #34, #27 |
| [M4](https://github.com/satukoskinen/kitsas-mcp/milestone/5) | [#24](https://github.com/satukoskinen/kitsas-mcp/issues/24) | Kohdista tilioterivit luonnoksiin ja kirjauksiin | #13, #51, #21 |
| [M4](https://github.com/satukoskinen/kitsas-mcp/milestone/5) | [#25](https://github.com/satukoskinen/kitsas-mcp/issues/25) | Täsmäytä tiliote ja kirjattu pankkisaldo sentteinä | #24 |
| [M4](https://github.com/satukoskinen/kitsas-mcp/milestone/5) | [#29](https://github.com/satukoskinen/kitsas-mcp/issues/29) | Käsittele kokonainen synteettinen kuukausi itse hostatulla mallilla | #25, #26 |
| [M5](https://github.com/satukoskinen/kitsas-mcp/milestone/6) | [#30](https://github.com/satukoskinen/kitsas-mcp/issues/30) | Paketoi ja testaa pilotti Linuxissa, macOS:ssä ja Windowsissa | #29, #9 |
| [M5](https://github.com/satukoskinen/kitsas-mcp/milestone/6) | [#33](https://github.com/satukoskinen/kitsas-mcp/issues/33) | Julkaise synteettinen MCP-pilotti | #30 |
| [M6](https://github.com/satukoskinen/kitsas-mcp/milestone/7) | [#35](https://github.com/satukoskinen/kitsas-mcp/issues/35) | Rajaa tuotantoversion luonnosten kirjoitus tuettuihin paikallisiin kohteisiin | #33, #8 |
| [M6](https://github.com/satukoskinen/kitsas-mcp/milestone/7) | [#36](https://github.com/satukoskinen/kitsas-mcp/issues/36) | Näytä työjakson historia ja palauta erilliseen tiedostoon | #35, #11 |
| [M6](https://github.com/satukoskinen/kitsas-mcp/milestone/7) | [#52](https://github.com/satukoskinen/kitsas-mcp/issues/52) | Mittaa suuren kirjanpidon suorituskyky | #35 |
| [M6](https://github.com/satukoskinen/kitsas-mcp/milestone/7) | [#37](https://github.com/satukoskinen/kitsas-mcp/issues/37) | Todenna luonnosten tuotantopolku kolmella alustalla | #36, #52 |
| [M6](https://github.com/satukoskinen/kitsas-mcp/milestone/7) | [#38](https://github.com/satukoskinen/kitsas-mcp/issues/38) | Julkaise paikallisia tositeluonnoksia tukeva versio | #37 |

### Yhdistetyt tehtävät

- #5 → #27. Tunnistaminen ja oikeuksien eristys.
- #6 → #14. Pysyvät tunnisteet ja omistajuus.
- #42 → #46. IPC-koe ja toteutus.
- #43 → #11. Lukituskoe ja varmistus.
- #12 → #18. Lähtötietojen ja avoimen näkymän suojaus.
- #23 → #17. Luonnoksen luonti ja avaaminen.
- #20 → #21. Osittainen onnistuminen ja virhekokeet.
- #31 → #30. macOS-paketointi.
- #32 → #30. Windows-paketointi.
- #45 → #4, #15. Selvitä muutostarve ennen yhteisen logiikan irrottamista.
- #28 → #14, #48. Säilytä tunnisteet ja työjakso ilman erillistä ehdotuskantaa.
- #19 → #16, #21. Rajaa atomisuus yhteen tositteeseen ja testaa keskeytykset.

Pilviselvitys #44 jää paikallisen julkaisun ulkopuolelle.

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
