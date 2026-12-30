# Kitsas-MCP:n kehityspolku

Ensimmäinen tavoite on osoittaa rajattu yhteys käynnissä olevaan Kitsaaseen. Seuraavaksi näytetään yhden tositteen valmistelu ja korjaaminen ilman kirjanpidon muutoksia. Kirjaaminen oikeaan aineistoon otetaan käyttöön vasta, kun turvallinen tallennus ja palautuminen on osoitettu. Katso [tavoitearkkitehtuuri](TAVOITEARKKITEHTUURI.md) ja [ensimmäinen yhteyskoe](RAJAPINNAT.md#ensimmäinen-yhteyskoe).

## Toteutusvaiheet

[GitHub Issues](https://github.com/satukoskinen/kitsas-mcp/issues) on työjono. Alla ovat ehdotetut tavoitteet. Linkit vievät nykyisiin milestoneihin, joiden nimet ja tiketit päivitetään työjonon katselmoinnissa.

| Vaihe | Toteutettava kokonaisuus | Hyväksymiskoe |
|---|---|---|
| [M0 – Projektin perusta](https://github.com/satukoskinen/kitsas-mcp/milestone/1) | Kokeile komentoa `kitsas-cli status` käynnissä olevan Kitsaan kautta. Selvitä oikeudet, tuontitunnisteet ja yhteisen ytimen rajat. | Osoita asiakkaiden erottelu peräkkäisissä CLI-prosesseissa. Testaa lukitus, eristys ja tunnisteiden säilyminen synteettisellä aineistolla. |
| [M1 – Kitsas Core](https://github.com/satukoskinen/kitsas-mcp/milestone/2) | Irrota yhteinen ydin ja toteuta rajatut haut, lähtötietojen seuranta ja palautettava varmistus. | Väärä kohde ja vanhentunut tieto havaitaan. Varmistus palautuu liitteineen ja vastaa kirjauksen lähtötilaa. |
| [M2 – Kirjausehdotukset](https://github.com/satukoskinen/kitsas-mcp/milestone/3) | Tallenna ehdotus erilliseen kantaan ja näytä se Kitsaassa. | Käyttäjä näkee PDF:n, kaksi vientiä ja saldovaikutuksen. Kirjanpito säilyy ennallaan. |
| [M3 – Katselmointi ja turvallinen kirjaaminen](https://github.com/satukoskinen/kitsas-mcp/milestone/4) | Testaa korjaukset, hyväksyntä ja erän tallennus synteettisessä kannassa. | Toisen tositteen liitevirhe peruu koko erän. Uusinta katkoksen jälkeen ei lisää tuplia. |
| [M4 – MCP ja kuukauden kirjanpito](https://github.com/satukoskinen/kitsas-mcp/milestone/5) | Yhdistä MCP, versiohistoria, korjauspyynnöt, rajattu odotus ja kuukausitäsmäytys. | Testaa luonnosten yksityisyys, jatkaminen katkoksen jälkeen, odotuksen aikakatkaisu, versioerot ja rivien kohdistukset. |
| [M5 – Pilottijulkaisu](https://github.com/satukoskinen/kitsas-mcp/milestone/6) | Paketoi muokattu Kitsas, CLI ja MCP kolmelle alustalle. | Synteettinen katselmointi toimii. Ehdotuksia ei voi kirjata pilotissa. |
| [M6 – Ensimmäinen tuotantojulkaisu](https://github.com/satukoskinen/kitsas-mcp/milestone/7) | Ota hyväksytty kirjaaminen käyttöön tuetuissa paikallisissa kirjanpidoissa. | Oikeuksien erottelu, kuitti ja palautus on testattu kaikilla tuetuilla alustoilla. Suuri synteettinen kirjanpito läpäisee suorituskykytestin. |

### Palautuspisteen vastaavuus (M1)

Selvitä, miten Kitsas tunnistaa palautuspisteen luonnin jälkeen tehdyt muutokset kirjoitustransaktion alussa. Tee kokeessa käsin kirjaus varmistuksen ja transaktion välissä. Varmista, että Kitsas keskeyttää erän ennen ensimmäistä vientiä ja säilyttää käsin tehdyn kirjauksen. Vaadi uusi palautuspiste ja tarkista hyväksynnän voimassaolo uudelleen. Testaa myös muuttumaton lähtötila. Osoita vastaavuus ennen kirjaamisen käyttöönottoa.

### Suuren kirjanpidon suorituskyky (M6)

Mittaa [suurten kirjanpitojen](TAVOITEARKKITEHTUURI.md#suuret-kirjanpidot) käsittelyä kasvattamalla synteettistä kirjanpitoa ja pitämällä ehdotuserä samana. Määritä lähtömittausten perusteella hyväksymisrajat muistihuipulle, valmistelu- ja varmistusajalle, kirjoituslukituksen kestolle ja levytilalle ennen hyväksymiskoetta. Kirjaa aineistokoot, testiympäristö ja tulokset. Edellytä rajojen alittamista ennen tuotantojulkaisua.

## Ensimmäisen julkaisun rajat

Yksi käyttäjä, paikallinen kirjanpito, olemassa olevat tilit ja uudet tavalliset euromääräiset tositteet liitteineen. Ensimmäinen koe on arvonlisäveroton. Estä tukemattomat tilanteet. Vanhojen tositteiden muokkaus, maksaminen, reskontra, pilvikirjanpito, automaattiset korjauskirjaukset ja ristiriitojen automaattinen yhdistäminen jäävät myöhemmäksi.

## Jatkokehitys

Seuraaville kehitysehdotuksille ei ole sovittu aikataulua tai toteutusjärjestystä. MCP käyttäisi jatkossakin vain CLI:tä.

### Kitsaan automaattinen käynnistys

CLI voisi käyttäjän luvalla käynnistää työpöytäsovelluksen ja odottaa yhteyden valmistumista. Käyttäjä valitsisi edelleen kirjanpidon ja hyväksyisi yhteyden.

### Erillinen taustapalvelu

Palvelu voisi mahdollistaa rajatut haut ja ehdotusten valmistelun työpöytäsovelluksen ollessa suljettuna. Ensin on ratkaistava yhteyden omistus, lukitukset, tunnistautuminen ja käyttöoikeuksien peruminen. Kirjauserän hyväksyntä säilyisi käyttäjällä Kitsaassa.

### Tapahtumailmoitukset

CLI voisi tarjota komennon `events subscribe`, jonka kautta MCP välittäisi tilamuutoksia ilmoituksia tukeville asiakasohjelmille. Ilmoitus ei takaa uuden avustajavuoron käynnistymistä. Tallennettu tila säilyy ensisijaisena tietolähteenä.
