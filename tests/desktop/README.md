# Kitsaan työpöytäkoe

Aja komento repon juuresta Bashilla. Tarvitset Gitin, tarin, Docker CLI:n ja käynnissä olevan Docker-palvelun, joka ajaa Linux-kontteja. Tarkista ennen ajoa, että Dockerin aktiivinen konteksti osoittaa luotettuun paikalliseen palveluun.

```sh
bash tests/desktop/run.sh
```

Työpöytäkokeen voi valita myös [yhteiseen testiajoon](../README.md):
`nix develop .#desktop-tests -c python3 -B tests/run.py --desktop`.

Ensimmäinen ajo hakee Debianin ja käännösriippuvuudet verkosta ja kääntää Kitsaan neljällä rinnakkaisella työllä. Varaa useita minuutteja. Docker voi käyttää käännöstä uudelleen, kun sovelluksen lähteet ja rakennusohje eivät muutu. Tuloskuva jää paikalliseen välimuistiin.

Rakennukseen kopioidaan Gitin seuraamat tiedostot hakemistosta `kitsas/` työpuun nykyisessä muodossa. Myös paikalliset muutokset tulevat mukaan. Lisää uudet lähdetiedostot Gitin seurantaan ennen niiden testaamista. Generaattori ja testin omat tiedostot siirretään erikseen vakiosyötteestä.

## Mitä testi tarkistaa?

- Kontti käyttää kirjoitussuojattua juuritiedostojärjestelmää, tilapäistä kotihakemistoa ja omaa Xvfb-näyttöä. Se toimii tavallisena käyttäjänä ilman verkkoa ja isäntäkoneen hakemistojakoja.
- Ennen Kitsaan käynnistystä Qt:n asetuksista luettu viimeksi avattujen tiedostojen lista on tyhjä.
- [Esimerkki Osuuskunnan](../../docs/mcp/ESIMERKKI.md) kaksi kopiota avataan peräkkäin samassa testiprofiilissa. Kumpikin ikkuna suljetaan Alt+F4:llä. Molempien polkujen pitää säilyä listalla samasta UID:stä huolimatta.
- Avausaika muuttuu, saldo pysyy 100 000 sentissä ja eheystarkistukset onnistuvat. Irrallinen PDF poistuu ja tositteeseen sidottu PDF säilyy tavulleen ennallaan. Vertailutiedosto ei muutu.

Onnistunut ajo tulostaa molemmille kopioille `OK`. Puuttuva palvelu, aikakatkaisu tai epäonnistunut tarkistus palauttaa virhekoodin. Testikontti poistuu ajon jälkeen. Esimerkin erillinen arkistopolkukoe ei kuulu tähän automaattiajoon. Testi ei käynnistä isäntäkoneen Kitsasta.
