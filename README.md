# Kitsas-MCP

Kitsas-MCP on [Kitsaasta](https://github.com/artoh/kitupiikki) muokattu, itsenäinen kehitysversio. Tavoitteena on valmistella paikallisen kirjanpidon tositteet tekoälyavustajan kanssa ja tarkistaa ne tämän forkin Kitsas-työpöytäsovelluksessa.

**Projektin tila** · Tässä vaiheessa fork sisältää Kitsaan 5.12 lähdekoodin ja MCP:n suunnitelmat. Asennettavaa MCP-sovellusta ei vielä ole. Ensimmäiset kehitystehtävät ovat [esimerkkikirjanpito](https://github.com/satukoskinen/kitsas-mcp/issues/1) ja [CLI:n käännösympäristö](https://github.com/satukoskinen/kitsas-mcp/issues/2).

## Suunniteltu työnkulku

**Avustaja valmistelee, käyttäjä hyväksyy ja Kitsas kirjaa.**

Ensimmäisessä versiossa käyttäjä käynnistää Kitsaan ja avaa kirjanpidon. MCP käyttää ainoastaan CLI:tä, joka välittää pyynnöt paikallisesti käynnissä olevalle Kitsaalle. CLI:tä voi käyttää myös ilman avustajaa.

1. Avustaja lukee tarvittavat kirjanpidon tiedot ja tallentaa ehdotukset erilliseen tietokantaan. Valmistelu ei vaadi kopiota koko kirjanpidosta.
2. Käyttäjä näkee Kitsaan Kirjausehdotukset-näkymässä lähdeaineiston, viennit ja perustelut rinnakkain. Hän voi pyytää korjauksia ja verrata versioita ennen hyväksymistä.
3. Kitsas varmistaa palautuspisteen ja tallentaa hyväksytyn erän yhdessä transaktiossa. Käsin tehdyt ja ehdotuksista syntyvät kirjaukset käyttävät samaa Kitsas Coren kirjauspalvelua.

## Dokumentaatio

[Esimerkki Osuuskunta](docs/mcp/ESIMERKKI.md) sisältää ohjeet synteettisen kirjanpidon ja PDF-tiliotteen luontiin sekä eristettyihin testeihin.

### Alkuperäinen Kitsas

[Kitsas 5.12:n arkkitehtuurikatselmointi](docs/kitsas/ARKKITEHTUURIKATSELMOINTI.md) kuvaa lähtöversion lähdekoodin, nykyiset rajapinnat ja tallennuksen rajoitukset.

### Kitsas-MCP:n suunnitelmat

- [Tavoitearkkitehtuuri](docs/mcp/TAVOITEARKKITEHTUURI.md) kuvaa komponentit, kirjauserän elinkaaren ja palautumisen.
- [Rajapinnat](docs/mcp/RAJAPINNAT.md) määrittelee CLI:n, MCP:n ja IPC:n sopimukset, virheet ja turvalliset uusinnat.
- [Kehityspolku](docs/mcp/ROADMAP.md) kokoaa välitavoitteet, ensijulkaisun rajat ja myöhemmät vaihtoehdot.
- [Käyttöönottosuunnitelma](docs/mcp/KAYTTOONOTTO.md) kuvaa tavoitellun asennuksen ja kuukausittaisen työnkulun Linuxissa, macOS:ssä ja Windowsissa.

## Kehittäminen

Valitse tehtävä [GitHubin työjonosta](https://github.com/satukoskinen/kitsas-mcp/issues) ja tarkista sen [milestone](https://github.com/satukoskinen/kitsas-mcp/milestones). Noudata [työskentelyohjeita](AGENTS.md). Jokaisella tiketillä on oma worktree, haara ja PR. Yhdistä PR squashilla.

Käytä kehityksessä vain synteettistä aineistoa. Pidä oikeat kirjanpidot, tositteet, työtilat ja varmistukset repon ulkopuolella.

### Kitsaan työpöytäsovelluksen kääntäminen

1. Asenna Qt 6.4 tai uudempi (kaikki ominaisuudet Qt 6.8:sta alkaen) ja [projektin käyttämät Qt-moduulit](kitsas/kitsas.pri), kuten Qt PDF, Qt WebEngine ja Qt 5 Core Compatibility.
2. Tarkista [alustakohtaiset riippuvuudet](kitsas/kitsas.pro). Linuxissa tarvitset libzipin kehitystiedostot. Windowsissa tarkista OpenJPEG-kirjaston polut.
3. Avaa [kitsasproject.pro](kitsasproject.pro) Qt Creatorissa, valitse työpöytäympäristön Qt 6 -käännöskokoonpano ja erillinen käännöshakemisto. Käännä `kitsas`-aliprojekti. Pelkän sovelluksen voi avata myös suoraan tiedostosta [kitsas/kitsas.pro](kitsas/kitsas.pro).

[CLI:n käännösohje](cli/README.md) kuvaa erillisen komentorivityökalun ja lukitun Nix-ympäristön. Aja repon juuresta `nix develop -c bash tools/check-qt.sh`.

[Yhteinen eristetty testiajo](tests/README.md) luo synteettiset kopiot, vertaa saldot,
viennit ja liitteet sekä kääntää ja testaa CLI:n yhdellä komennolla:
`nix develop -c python3 -B tests/run.py`. Valitse Docker-työpöytäkoe mukaan komennolla
`nix develop .#desktop-tests -c python3 -B tests/run.py --desktop`.

## Alkuperäinen ohjelmisto ja lisenssi

Alkuperäisen Kitsaan ylläpitäjä on Arto Hyvättinen. Kitsas Oy ei tarjoa tukea tälle muokatulle ohjelmistolle. Forkia koskevat kysymykset ja virheraportit kuuluvat tämän repon työjonoon.

Kitsas © Arto Hyvättinen ja Kitsas Oy. Katso [GNU GPL -lisenssi](LICENSE) ja [alkuperäisen version jakelua koskevat lisäehdot](https://github.com/artoh/kitupiikki/blob/7ac5560d3f177d3a9b243b96c31520b955c6beb9/README.md#lisenssi).

Muokattu ohjelmisto on merkittävä selkeästi muutetuksi. Jakelussa on kerrottava, ettei Kitsas Oy tarjoa sille tukea, ja vältettävä yhtiön nimen käyttöä muokatun ohjelmiston yhteydessä.
