# Vicus Bellum

RTS prototyp ve stylu Age of Empires II / III postavený na kostře hry **Vicus Romanus**:
izometrická mapa, suroviny a roční období z Vicusu, k tomu jednotky, budovy, doby,
technologie a zásilky z Říma.

**Hraj online:** https://mikewolfcz.github.io/vicus-bellum/

## Cíl

Římané proti spojeným **Galům a Germánům**. Postav kolonii, postupuj dobami
**Vicus → Oppidum → Municipium → Colonia** a znič náčelníkovu síň v barbarském
táboře na severovýchodě mapy. Když padne tvoje radnice, prohráváš. Barbaři útočí
ve vlnách, které sílí a mění složení.

## Jednotky

**Římané:** vesničan, legionář, auxilia kopiník (proti jezdcům), prakovník,
lučištník, jezdec, beranidlo, balista (plošná škoda), augur (léčitel),
centurion (hrdina s aurou).

**Galové + Germáni:** galský válečník, germánský kopiník, sekerník, prakovník,
lučištník, jezdec, berserk, beranidlo a náčelník.

Populace hráče má maximální kapacitu **100 bodů** včetně front výroby.
Domy zvyšují dostupnou kapacitu do tohoto limitu; jízda a obléhací
stroje spotřebují více než jeden bod. Barbaři se nepočítají.

## Budovy a systémy

Radnice, dům, sklad, pole, kasárna, střelnice, stáje, dílna, chrám, věž, palisáda.
Technologie (zbraně, brnění, nářadí, zdivo, požehnání), fog of war, minimapa,
roční období (v zimě pole rodí polovinu) a **zásilky z Říma** ve stylu AoE III —
za přízeň Říma (získáváš ji bojem a stavěním) si vyžádáš posily nebo suroviny.

## Ovládání

- **Mobil:** klepni na jednotku/budovu, pak klepni na cíl (těžba, pohyb, útok).
  Klepnutím na vhodný vlastní cíl zadáš také stavbu, opravu, práci na poli
  nebo léčení; opakovaným klepnutím na již obsluhovaný cíl ho vybereš.
  Tažením posouváš mapu, dvěma prsty zoomuješ.
- **Počítač:** levé tlačítko výběr a rámeček, pravé tlačítko rozkaz,
  kolečko zoom, šipky posun mapy.
- **Klávesy:** `A` vybrat armádu, `H` radnice, mezerník pauza, `Esc` zrušit.
- Tlačítka **Armáda / Útok / Obrana** dávají hromadné rozkazy bez mikroovládání.
- **Auto těžba** (zapnutá od startu, jde vypnout): volní vesničané si sami najdou surovinu. Vesničan poslaný vedle stromu/kamene/zlata/bobulí začne těžit; nad hlavou vidíš ikonu a kolik nese.

## Technicky

Hra je v `index.html` (canvas 2D, A* pathfinding, procedurální zvuk).
Budovy jsou 3D modely z **Blenderu** předrenderované jako izometrické sprity
v `assets/buildings/`; když se sprit nenačte, hra budovu nakreslí procedurálně.
Modely jde přegenerovat:

```bash
blender -b --python tools/blender_buildings.py
blender -b --python tools/blender_sprites.py  # příroda, zvířata, jednotky
```

Herní logika jde testovat headless:

```bash
node test.js
```

## Stav

Prototyp na ověření hratelnosti. Známá omezení: jedna mapa, nepřítel bez vlastní
ekonomiky (tábor + vlny), žádný multiplayer ani ukládání rozehrané bitvy.

## Automatické testy

Herní logiku lze stále spustit přímo: `node test.js`.
Prohlížečové testy používají Chromium a Playwright; není nutné měnit
herní engine ani přidávat produkční závislosti:

```bash
npm ci
npx playwright install --with-deps chromium
npm run test:browser
```

GitHub Actions spouští obě sady na větvích `main` a `sroubek/**`
a při pull requestu do `main`. Snímek každého browser testu je artefakt
běhu (7 dní). Mobilní test používá emulaci dotyku a velikosti telefonu,
nikoli fyzické zařízení ani Safari.
