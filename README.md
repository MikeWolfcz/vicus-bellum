# Vicus Bellum

**Vicus Bellum** je prohlížečová real-time strategie (RTS) zasazená do římského
světa. Vedeš římskou kolonii proti Galům a Germánům, buduješ hospodářství,
velíš armádě, rozvíjíš technologie a bráníš se sílícím nepřátelským vlnám.
Hra navazuje na **Vicus Romanus** a čerpá inspiraci z Age of Empires II a III.
Používá vlastní předrenderovanou izometrickou grafiku z Blenderu.

**[▶ Hrát Vicus Bellum online](https://mikewolfcz.github.io/vicus-bellum/)**

Hra funguje v prohlížeči na počítači i mobilu bez instalace.

## Cíl hry

Postav římskou kolonii, postupuj dobami **Vicus → Oppidum → Municipium → Colonia**
a znič náčelníkovu síň v barbarském táboře na severovýchodě mapy.
Pokud padne tvoje radnice, prohráváš. Spojené galské a germánské jednotky
útočí ve vlnách, jejichž síla a složení se postupně mění.

## Herní mechaniky

- Těžba dřeva, kamene, zlata a potravin, stavba a opravy budov, zemědělství.
- Čtyři vývojové doby, výroba jednotek a výzkum technologií.
- Fog of war (válečná mlha), minimapa a roční období; v zimě pole rodí polovinu.
- **Zásilky z Říma:** bojem a stavěním získáváš přízeň Říma a můžeš si
  vyžádat posily či suroviny.
- **Populace hráče:** maximálně 100 populačních bodů, včetně rezervací
  ve výrobních frontách a zásilkách. Domy zvyšují dostupnou kapacitu,
  jízda a obléhací stroje stojí více než jeden bod. Nepřátelé se do limitu
  hráče nezapočítávají.

## Jednotky a budovy

**Římané:** vesničan, legionář, auxilia kopiník, prakovník, lučištník, jezdec,
beranidlo, balista, augur (léčitel) a centurion (hrdina s aurou).

**Galové a Germáni:** galský válečník, germánský kopiník, sekerník, prakovník,
lučištník, jezdec, berserk, beranidlo a náčelník.

**Římské stavby:** radnice, dům, sklad, pole, kasárna, střelnice, stáje,
dílna, chrám, věž a palisády. Technologie zahrnují zbraně, brnění, nářadí,
zdivo a požehnání.

## Grafika a výkon

Aktuální verze přechází k realističtější izometrii inspirované
Age of Empires II: Definitive Edition, s vlastními herními modely a prvky:

- Detailnější římské i barbarské budovy, postavy, jezdectvo a zvířata.
- Vegetace, ložiska surovin, texturovaný terén, cesty, břehy a mosty.
- Směrové pózy jednotek, vylepšené animační fáze, materiály a měkké stíny.
- Zpřesněné ukotvení objektů, pohybu postav a značek na mostech.
- Ukládání neměnného terénu do mezivrstvy a opakované využití grafických
  podkladů; optimalizace hledání cílů pohybu a odhalování mapy.

Hra používá **Canvas 2D** s pevnou izometrickou projekcí, nikoli Three.js.
3D modely se vytvářejí v Blenderu a ukládají do PNG spritů; při hraní se
nevykresluje plná 3D scéna. Zůstává zachována herní logika a ovládání.

Při zátěžovém scénáři se 100 vlastními jednotkami a 20 nepřáteli bylo
testované vydání plynulé v cloudovém Chromiu na desktopovém i emulovaném
mobilním pohledu. Výkon na fyzických telefonech se může lišit.

Podrobněji: [Grafická architektura a tvorba modelů](docs/REALISTIC-ART.md)
· [Měření výkonu](PERFORMANCE.md).

## Ovládání

- **Mobil:** klepni na jednotku nebo budovu a poté na cíl (těžba, pohyb,
  útok). Klepnutím na vhodný vlastní cíl zadáš také stavbu, opravu, práci
  na poli nebo léčení. Opakovaným klepnutím na již obsluhovaný cíl ho
  vybereš. Tažením posouváš mapu, dvěma prsty zoomuješ.
- **Počítač:** levé tlačítko a rámeček slouží k výběru, pravé tlačítko
  k rozkazům, kolečko k přiblížení a šipky k posunu mapy.
- **Klávesnice:** `A` armáda, `H` radnice, mezerník pauza, `Esc` zrušení.
- Tlačítka **Armáda / Útok / Obrana** umožňují hromadné rozkazy.
- **Auto těžba** (zapnutá při startu, lze vypnout): volní vesničané si sami
  najdou surovinu. Vesničan poslaný ke stromu, kameni, zlatu nebo bobulím
  začne těžit; nad hlavou se zobrazuje druh a množství nesené suroviny.

## Technicky

Jádro hry je v `index.html`: Canvas 2D, A* hledání cest a procedurální
zvuk. Grafické sprity jsou v `assets/buildings/`, `assets/nature/`
a `assets/units/`. Při nedostupnosti grafiky se používají procedurálně
vykreslované náhradní prvky.

Modely je možné přegenerovat nástroji:

```bash
blender -b --python tools/blender_buildings.py
blender -b --python tools/blender_sprites.py
```

Detailní parametry renderu a kontrolu grafických souborů popisuje
[dokumentace grafiky](docs/REALISTIC-ART.md).

## Automatické testy

```bash
npm ci
npm test
npx playwright install --with-deps chromium
npm run test:browser
# Rozšířené grafické a zátěžové testy:
VB_ART=1 npm run test:browser
```

Poslední grafické vydání prošlo 110 herními a 8 prohlížečovými testy
(včetně rozšířených scénářů), dále kontrolou 406 grafických snímků
a 616 kombinací směrů a póz. GitHub Actions spouští standardní testovací
sady při změnách na `main`, `sroubek/**` a při pull requestu do `main`.
Mobilní testy emulují dotyk a velikost displeje; nejsou náhradou za fyzická
zařízení nebo Safari.

## Stav vývoje

Hratelný, průběžně rozvíjený prototyp. Aktuálně obsahuje jednu mapu,
nepřítele řízeného táborem a vlnami, bez samostatné nepřátelské ekonomiky.
Multiplayer ani ukládání rozehrané bitvy zatím nejsou implementovány.

Další prostor ke zlepšení: plynulejší animace jednotek a zvířat,
optimalizace velikosti grafických podkladů a ověření výkonu na různých
fyzických zařízeních.
