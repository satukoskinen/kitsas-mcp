# Kitsas-MCP:n työskentelyohjeet

Kitsas-MCP on Kitsaan fork. Avustaja valmistelee Kitsaan omia tositeluonnoksia. Käyttäjä antaa palautteen keskustelussa ja viimeistelee tositteet Kitsaassa.

**Kehitysagentti** on tätä repoa muokkaava työkalu. **Avustaja** valmistelee kirjauksia Kitsas-MCP:n kautta. **Käyttäjä** on kirjauksista päättävä ihminen.

## Kehitysagentin toimivaltuudet

Kehitysagentti saa lukea tikettejä, tutkia lähdekoodia ja hyväksytyn toteutuksen yhteydessä luoda haaran ja worktreen, muokata tiedostoja, kääntää ja testata. Tee commit, push, PR:n julkaisu, merge, uuden tiketin julkaisu, GitHub-asetusten muutos tai historian uudelleenkirjoitus vain käyttäjän nimenomaisesta pyynnöstä. Sama pyyntö voi kattaa useita toimia.

## Yleiset kehitysperiaatteet

- Refaktoroi koodia vain siltä osin kuin tiketin toteutus sitä edellyttää. Tämä koskee myös alkuperäistä Kitsas-koodia.
- Perustele tarve PR:ssä ja suojaa nykyinen toiminta regressiotesteillä. Älä tee sivusiivouksia tai asiaan liittymättömiä muutoksia. Ehdota muille parannuksille erillistä tikettiä.
- Huomioi Linux, macOS ja Windows. Käytä projektin Nix-flakea sen ollessa saatavilla ja pidä kehitysohjeet ajan tasalla.
- Perustele uudet riippuvuudet tiketissä. Tarkista lisenssin, kohdealustojen ja Nix-ympäristön yhteensopivuus.

### Testaus ja tietosuoja

- Lisää uudelle toiminnallisuudelle tarkoituksenmukaiset automaattiset testit. Kokeile onnistumis- ja virhetilanteet. Lisää virheenkorjaukseen mahdollisuuksien mukaan virheen toistava regressiotesti.
- Eristä käyttöliittymätestit käyttäjän oikeista asetuksista, myös viimeksi avattujen tiedostojen luettelosta. Varmista eristys ennen käynnistystä. Älä edellytä henkilökohtaisia tunnuksia tai kirjanpitoa.
- Käytä testeissä vain julkista synteettistä aineistoa. Pidä oikeat kirjanpidot, tositteet, työtilat, varmistukset ja salaisuudet poissa reposta, lokeista ja tiketeistä.

### Työkieli

- Kirjoita keskustelu, dokumentaatio, tiketit, commit-viestit ja PR:t suomeksi.
- Käytä englantia uudessa itsenäisessä koodissa, CLI-komennoissa, MCP-työkaluissa ja JSON-kentissä.
- Seuraa Kitsaan lähdekoodissa ympäröivän koodin käytäntöjä.

### Alkuperäisen Kitsaan virheet

Jos havaitset alkuperäisessä Kitsaassa mahdollisen virheen, ilmoita siitä kehittäjälle keskustelussa. Kerro, millä versiolla tai commitilla teit havainnon, miten virheen voi toistaa, mitä odotit ja mitä tapahtui. Mainitse, jos et ole vielä varmistanut virhettä alkuperäisessä versiossa.

Kehittäjä päättää raportoinnista [alkuperäisen Kitsaan työjonoon](https://github.com/artoh/kitupiikki/issues). Julkaise raportti vain kehittäjän nimenomaisesta pyynnöstä. Älä korjaa tiketin ulkopuolista virhettä muun työn yhteydessä.

## Arkkitehtuurin periaatteet

Säilytä yhteensopivuus Kitsaan kanssa. Lue tehtävän kannalta olennaiset osat [Kitsaan lähtöversion katselmoinnista](docs/kitsas/ARKKITEHTUURIKATSELMOINTI.md), [Kitsas-MCP:n tavoitearkkitehtuurista](docs/mcp/TAVOITEARKKITEHTUURI.md) ja [rajapintasopimuksista](docs/mcp/RAJAPINNAT.md). Jos tiketti edellyttää arkkitehtuurimuutosta, kuvaa tarve ja vaikutukset ennen toteutusta. Päivitä dokumentit hyväksytyn muutoksen yhteydessä.

- Pidä CLI ensisijaisena automaatiorajapintana. Toteuta jokainen MCP-toiminto CLI-komentona. MCP ei saa kutsua suoraan IPC-palvelinta, Kitsas Corea, tietokantoja tai pilvipalvelua.
- CLI käyttää [paikallista IPC-yhteyttä käynnissä olevaan Kitsaaseen](docs/mcp/TAVOITEARKKITEHTUURI.md#yhteys-käynnissä-olevaan-kitsaaseen). Työpöytäsovellus omistaa kirjanpitoyhteyden. Älä avaa kantaa suoraan yhteyden puuttuessa.
- Rajaa avustajan oikeudet käyttäjän nykyisten oikeuksien ja erikseen myönnettyjen lupien leikkaukseen. Mitätöi istunto kohteen vaihtuessa ja hylkää vanhan istunnon vastaukset.
- Pidä Kitsas Core riippumattomana kirjanpidon tallennustavasta. Käsittele SQLite- ja pilvikohtaiset rajat yhteyskerroksessa.
- Käytä Kitsaan nykyisiä tarkistuksia ja tallennusta. Irrota yhteistä logiikkaa vain osoitetun tarpeen mukaan.
- Käsittele rahamäärät kokonaisina sentteinä.

### Luonnosten turvallinen tallennus

- Luonnos muuttaa aktiivista paikallista kirjanpitoa. Varmista palautuspiste ennen ensimmäistä muutosta. Suojaa myöhemmät kirjaukset palautumisessa.
- Desktop pakottaa luonnostilan. Salli avustajalle vain sen omien, käyttäjän muuttamattomien luonnosten luonti ja korjaus. Tarkista omistajuus, nykytila, liitteiden sisältötiivisteet ja versio tallennuksen yhteydessä.
- Suojaa avoimen luonnoksen tallentamattomat muutokset. Tarkista ladattu versio atomisesti myös käyttäjän tallentaessa tai valitessa Valmis.
- Varaa muokkaus käsin, poisto ja Valmis käyttäjälle Kitsaassa. Älä tarjoa avustajalle hyväksyntää, kirjaamista tai kirjatun tositteen muuttamista.
- Selvitä epäselvä tulos ennen uusintaa. Testaa katkot, osittainen onnistuminen, ristiriidat ja tuplien esto.
- Avustaja lukee ja tulkitsee käyttäjän sille antaman aineiston omassa ympäristössään. Pidä PDF-luku ja OCR poissa ensiversion MCP- ja CLI-rajapinnoista. Välitä alkuperäiset liitteet tavuina. Desktop ei avaa asiakkaan tiedostopolkuja eikä käynnistä pilvituontia.

## GitHub- ja Git-työnkulku

### Uuden tiketin valmistelu

Valitse [toteutuspohja](.github/ISSUE_TEMPLATE/toteutus.yml), kun tavoiteltu muutos tunnetaan, tai [selvityspohja](.github/ISSUE_TEMPLATE/tutkimus.yml), kun ensin tarvitaan tietoa päätöstä varten. Käytä samoja otsikoita myös luodessasi tiketin `gh`:lla. Kuvaa riippuvuudet GitHub-numeroilla ja valitse sopiva milestone. Älä lisää otsikkoon rinnakkaista K-tunnistetta.

### Työn aloitus ja worktree

Jokaisella tiketillä on oma haara, oma Git-worktree ja yksi pull request. Pidä ensisijainen työhakemisto `master`-haaralla. Älä tee siihen suoria committeja tai pushaa masteriin.

1. Lue [GitHub-tiketti](https://github.com/satukoskinen/kitsas-mcp/issues), sen riippuvuudet ja hyväksymiskriteerit. Käytä vain GitHubin antamaa tikettinumeroa.
2. Tarkista `git status -sb`, `git remote -v` ja `git worktree list`. Varmista, että origin osoittaa forkiin. Jatka olemassa olevaa työtä sen omassa worktreessä. Älä siirrä, siivoa tai piilota käyttäjän keskeneräisiä muutoksia omin päin.
3. Esitä rajaus, toteutustapa ja testit ennen toteutusta. Jos käyttäjä on jo hyväksynyt ehdotuksen, jatka sovitun rajauksen mukaan.
4. Luo uuden tehtävän worktree päivitetystä origin/masterista. Aja seuraavan esimerkin komennot päätyöhakemistossa vain uutta tehtävää aloittaessasi. Vaihda numero ja nimi tehtävää vastaaviksi.

```sh
gh issue view 39 --repo satukoskinen/kitsas-mcp
git fetch origin master
git worktree add --no-track -b docs/39-project-foundation ../worktrees/39-project-foundation origin/master
cd ../worktrees/39-project-foundation
git status -sb
```

Haaran muoto on `tyyppi/numero-english-description`. Valitse tyypiksi `feature`, `fix`, `research`, `docs`, `test`, `ci` tai `refactor`. Tee kaikki tehtävän muutokset ja testit sen omassa worktreessä. Älä poista worktreetä, jossa on säilytettävää työtä.

### Tarkistus ja julkaisu

1. Tarkista `git status -uall` ja `git diff --check`. Huomioi myös uudet tiedostot. Lisää vain tiketin tiedostot nimeltä. Tarkista ennen committia `git diff --cached --stat` ja `git diff --cached --check`.
2. Tee yksi looginen muutos kerrallaan. Viittaa jokaisen commitin otsikossa GitHub-tikettiin, esimerkiksi `Lisää projektin työskentelyohjeet (#39)`.
3. Tarkista ennen PR:ää `git diff --name-status origin/master...HEAD`, `git diff --check origin/master...HEAD` ja `git log --oneline origin/master..HEAD`. Varmista, että dokumentaation linkit toimivat haaran omilla tiedostoilla.
4. Kohdista PR nimenomaan repoon `satukoskinen/kitsas-mcp` ja haaraan `master`. Käytä otsikkoa kuten `Määritä projektin työtavat (issue #39)`. Täytä [PR-pohja](.github/pull_request_template.md) ja lisää kuvaukseen `Closes #39` oikealla numerolla.
5. Yhdistä katselmoitu PR aina squashilla. Säilytä lopullisessa otsikossa tiketin numero myös silloin, kun GitHub lisää siihen PR:n numeron. Tarkista yhdistämisen jälkeen tiketin tila.

### Haaran ja worktreen käsittely

Pidä muiden tikettien keskeneräiset muutokset erillään. Älä tee rebasea tai force pushia oma-aloitteisesti. Säilytä worktree, kunnes PR on yhdistetty ja tarkistettu. Tarkista myös seuraamattomat tiedostot ennen poistamista. Poista worktree vain käyttäjän luvalla.

### Loppuraportti

Raportoi tehdyt muutokset ja tiedostot, hyväksymiskriteerien toteutuminen, testit ja alustat sekä testaamatta jääneet kohdat, riskit ja jatkotoimet.
