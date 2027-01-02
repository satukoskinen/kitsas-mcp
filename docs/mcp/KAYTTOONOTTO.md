# Kitsas-MCP:n käyttöönotto

Tämä on suunniteltu käyttäjäpolku. Asennuspaketteja ei ole vielä julkaistu. Pilotissa käytetään vain synteettistä aineistoa eristetyssä ympäristössä.

## Ensimmäinen yhteys

1. Asenna tämän forkin Desktop, CLI, paikallinen MCP-sovitin ja Qt-kirjastot samasta julkaisusta. Suunnitellut jakelutavat ovat Linuxin AppImage, macOS:n DMG ja Windowsin asennusohjelma. Tarkista julkaisun tuetut versiot, allekirjoitus ja rinnakkaisasennus.
2. Käynnistä Kitsas itse. Avaa paikallinen kirjanpito ja tarkista tiedostopolku, yritys, tilikausi ja varmistuskohde. Pilvikirjanpito jää ensiversion ulkopuolelle.
3. Tarkista yhteys komennolla `kitsas-cli status`. Määritä avustaja käynnistämään paikallinen MCP-sovitin sen asennuspolusta vakiovirtojen kautta. Vahvista asiakas ja kohde Kitsaassa. Älä tallenna avaimia komentoriville.
4. Anna avustajalle tiliote ja kuitit suoraan tai rajaa sen lukuoikeus esimerkiksi kansioon `2027/01`. Ensimmäisessä kokeessa myös paikallinen sovitin tarvitsee lukuoikeuden samaan aineistoon [liitteiden siirtämistä varten](RAJAPINNAT.md#liitteen-siirto-avustajalta-kitsaaseen). Tarkista oman mallipalvelimen käyttöoikeudet ja lokitus. Kuitteja ei tarvitse valita yksitellen Kitsaassa.
5. Salli liittäminen ja luonnosten kirjoittaminen vasta kun olet valmis muuttamaan kirjanpitoa. Tarkista varmistuksen onnistuminen ennen ensimmäistä muutosta.

## Esimerkki palvelumaksusta

Kaavio kuvaa tilihakua tukevaa vaihetta (#13, M4). Ensimmäisessä kokeessa (#26) anna mallille synteettisen aineiston tilit 8560 ja 1910 ohjeessa. Käytössä ovat vain `get_status` ja `drafts_create`.

[#1:n esimerkissä](https://github.com/satukoskinen/kitsas-mcp/issues/1) Esimerkki Osuuskunnan tililtä veloitetaan 4.1.2027 palvelumaksu 12,60 €. Tässä harjoituksessa lisätään erillinen kuvitteellinen pankin maksukuitti samasta veloituksesta. Kuitti ei kuulu generaattorin aineistoon. Käytä harjoitukseen uutta eristettyä kopiota.

```mermaid
sequenceDiagram
    actor U as Käyttäjä
    participant A as Avustaja
    participant M as MCP
    participant C as CLI
    participant D as Kitsas Desktop
    U->>D: Avaa kirjanpito ja salli valmistelu
    U->>A: Anna tammikuun aineisto ja pyydä luonnosta
    A->>A: Lue tiliote ja kuitti omilla työkaluilla
    A->>M: Hae tilikartta
    M->>C: accounts list
    C->>D: Tarkista lupa ja hae tilit
    D-->>C: Tilit
    C-->>M: Sallitut tilit
    M-->>A: Tilit 1910 ja 8560
    A->>M: Luo luonnos, mukana kuittiviite ja tiiviste
    M->>C: drafts create ja alkuperäisen kuitin tavut
    C->>D: Välitä luonnos ja kuitti
    Note over D: Tarkista varmistus ja liite, tallenna luonnos
    D-->>C: Tallennettu työ w1, versio v1
    C-->>M: draft v1
    M-->>A: draft v1
    A-->>U: Tarkista luonnos Kitsaassa
    U->>D: Avaa luonnos ja kuitti
    D-->>U: Näytä viennit ja liite
    U->>A: Tarkenna selitteeksi tammikuun pankkipalvelumaksu
    A->>M: Tarkista nykytila
    M->>C: drafts get
    C->>D: Hae w1
    D-->>C: Muokattava luonnos v1
    C-->>M: draft v1
    M-->>A: draft v1
    A->>M: Korjaa selite versioon v1
    M->>C: drafts update
    C->>D: Korjaa vain versio v1
    break Käyttäjällä on tallentamattomia muutoksia
        D-->>C: DRAFT_IN_USE
        C-->>M: DRAFT_IN_USE
        M-->>A: DRAFT_IN_USE
        A-->>U: Korjaus keskeytyi, tarkista oma muokkauksesi
    end
    Note over D: Tarkista v1 ja tallenna korjaus atomisesti
    D-->>U: Avustaja päivitti luonnosta, näytä v2
    D-->>C: Tallennettu v2
    C-->>M: draft v2
    M-->>A: draft v2
    A-->>U: Korjaus tallennettu
    U->>D: Tarkista v2 ja valitse Valmis
    Note over D: Kirjaa vain jos v2 on edelleen nykyinen versio
    D-->>U: Kirjauksen tulos
    U->>A: Tarkista lopputulos
    A->>M: Hae työn nykytila
    M->>C: drafts get
    C->>D: Hae w1
    D-->>C: Kirjanpidossa, tosite 12
    C-->>M: posted, voucherId 12
    M-->>A: posted, voucherId 12
    A->>M: Tarkista tilin 1910 kirjattu saldo
    M->>C: balances get
    C->>D: Hae tammikuun loppusaldo
    D-->>C: 98740 senttiä
    C-->>M: 98740 senttiä
    M-->>A: 98740 senttiä
    A-->>U: Tosite 12 on kirjanpidossa ja saldo täsmää
```

### Täsmäytys kahdessa vaiheessa

**Valmistelussa** avustaja tarkistaa, että tiliotteen alkusaldo ja tapahtumien summa tuottavat tiliotteen loppusaldon. Se vertaa jokaista riviä luonnoksiin ja kirjauksiin ja ilmoittaa puuttuvista tai mahdollisesti kahteen kertaan käsitellyistä tapahtumista.

**Viimeistelyn jälkeen** avustaja hakee tilin 1910 kirjatun saldon päivältä 31.1.2027 ja vertaa sitä tiliotteeseen. Jos tapahtumia on yhä luonnoksina, täsmäytys on kesken.

Tarkista Kitsaassa, että kuitti liittyy samaan tapahtumaan vain kerran. Viennit ovat debet 8560 ja kredit 1910, kumpikin 12,60 €. Kun muita tapahtumia ei ole, vertaa kirjauksen jälkeen pankkitilin saldoa tiliotteeseen. Odotettu tulos on 1 000,00 € − 12,60 € = 987,40 €. Esimerkin tunnisteet ovat havainnollistavia.

## Jos työ keskeytyy

| Tilanne | Turvallinen jatko |
|---|---|
| Kuitista ei saa tekstiä eikä avustaja pysty tulkitsemaan kuvaa | Anna tiedot keskustelussa tai toimita tekstillinen kuitti. Vahvista täsmäytys ennen tallennusta. |
| Kuitti on vaihtunut | Pyydä avustajaa lukemaan uusi kuitti ja tarkistamaan kohdistus. |
| Luonnos on auki ja muokkauksesi on kesken | Avustajan korjaus keskeytyy. Säilytä oma työsi ja viimeistele itse tai hylkää omat muutoksesi ennen uutta korjauspyyntöä. |
| Näkymä vanhentui ennen Valmis-toimintoa | Kirjaus estetään. Vertaa keskeneräistä työtäsi uusimpaan versioon ennen jatkamista. |
| Muokkasit itse tai poistit luonnoksen | Viimeistele itse tai jätä poistettu tosite pois. Avustaja ei korvaa muutostasi eikä luo poistettua uudelleen. |
| Valitsit jo Valmis | Avustaja tarkistaa tilan. Mahdollinen korjaus tehdään Kitsaassa. |
| Yhteys katkesi tallennuksessa | Avaa sama kohde ja selvitä [operaation tulos](RAJAPINNAT.md#turvallinen-uusinta). Jatka vain selvitettyjä rivejä. |
| Keskustelu vaihtui | Tarkista luvat ja hae omat työt sekä ajantasaiset tilat. Kerro korjaustoive uudelleen tarvittaessa. |

Tarkista kuukauden lopuksi myös puuttuvat ja mahdollisesti kahteen kertaan käsitellyt rivit. Jos työ pitää perua, katso [palautumisohje](TAVOITEARKKITEHTUURI.md#keskeytys-ja-palautuminen).

Ennen päivitystä selvitä keskeneräiset kirjoitukset ja tarkista varmistus. Yhteyden poistamiseksi peru aineiston lukuoikeus avustajalta ja sovittimelta, peru lupa Desktopissa ja poista sovitin avustajan asetuksista. Kirjanpitoon tallennetut tositteet, varmistukset ja avustajapalvelun keskusteluhistoria säilyvät erillisten käytäntöjensä mukaan.
