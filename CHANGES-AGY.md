# CHANGES-AGY.md — Vicus Bellum (kolo 2)

Souhrn všech změn provedených podle zadání [AGY_BRIEF.md](file:///home/hatch/workspace/vicus-bellum-agy/AGY_BRIEF.md). Architektura zůstala zachována (jeden `index.html` + `assets/`, žádný build krok, české texty). **Nic nebylo commitováno ani pushováno.**

---

## 1. Co se změnilo a proč

### 1.1 Výběr budov a sjednocení půdorysu (`w × h`) + `hitTest` střechy
- **Příčina:** v `tools/blender_buildings.py` stojí orto kamera na `(+0.612, +0.612, +0.5)`, takže osa Blender `+X` se promítá doleva-dolů (herní `+Y`, tedy `h`) a `+Y` doprava-dolů (herní `+X`, tedy `w`). Budovy `barracks`, `range` a `stable` byly vymodelované jako `2.7` podél Blender `X` a `1.8` podél Blender `Y` (`anchorX = 217.9` z `footW = 381.1`, tj. přesně `40 % = 2/(2+3)`), ale v `index.html`, `manifest.json` i `BUILDERS` měly prohozené `w: 3, h: 2`. Proto výběrový kosočtverec, kolize i klikání pokrývaly jen část budovy.
- **Řešení:**
  - `BUILDINGS`, `SPRITE_MANIFEST` ([index.html](file:///home/hatch/workspace/vicus-bellum-agy/index.html)), [manifest.json](file:///home/hatch/workspace/vicus-bellum-agy/assets/buildings/manifest.json) i `BUILDERS` v [blender_buildings.py](file:///home/hatch/workspace/vicus-bellum-agy/tools/blender_buildings.py) sjednoceny pro `barracks`, `range` a `stable` na **`w: 2, h: 3`** (zbylých 12 budov je čtvercových `1×1`, `2×2`, `3×3` a sedělo už předtím).
  - V `tools/blender_buildings.py` opraven výpočet rohů projekce na `Vector((sx * h/2, sy * w/2, 0))` a `south = Vector((h/2, w/2, 0))`, aby případné budoucí přerenderování orientaci zachovalo.
  - Přidána tabulka vizuálních výšek `BUILDING_HIT_H` a funkce `pointInBuilding(wx, wy, b)` (izometrický paprsek vzhůru přes `t ∈ [0, hh]`, posun `(-t, -t)`), takže kliknutí funguje na **celý půdorys, stěny i střechu nad půdorysem**.
  - `pickBuildingAt()` řadí překrývající se ne-polní budovy sestupně podle hloubky `x + w/2 + y + h/2` (střecha přední budovy má přednost před zadní budovou); pole (`farm`) se kontrolují jako poslední.

### 1.2 Skutečný římský kamenný obloukový most
- **Příčina:** řeka v místě mostu byla jen dlážděný pás dlaždic bez konstrukce, výšky nebo zábradlí.
- **Řešení:**
  - V `genRiver()` je řeka uprostřed mapy plynule svedena do rovného 3dlaždicového koryta (`46 <= x+y <= 56, 0 <= x-y <= 2`), přes které vede kamenný most (`49 <= x+y <= 52, -1 <= x-y <= 3`, `terrain === 3`). Cesta (`isPath`) plynule navazuje na oba nájezdy. Oba brody zůstaly zachované.
  - Přidán geometrický objekt `BRIDGE` a funkce `bridgeDeckUp(u)` / `bridgeLift(x, y)`: most má nájezdy na obou březích (`uRampL = -2.1`, `uRampR = 4.1`), základní výšku vozovky **`16 px`** a mírné vyklenutí nad řekou až na vrchol **`20 px`**.
  - Pod mostem se dál kreslí animovaná tekoucí řeka (v zimě ledový nádech).
  - `drawRomanBridgeDeck()` procedurálně kreslí stíny na hladině, **dva půlkruhové římské oblouky** s tmavou klenbou, radiální klenáky (voussoirs) s výrazným vrcholovým klenákem (keystone), kvádrové spáry, **středový pilíř s vlnolamem (cutwater)** a bílou pěnou u hladiny, pobřežní opěry, nájezdy i dlážděnou vozovku s obrubníky.
  - `drawRomanBridgeParapet()` kreslí **dva hloubkově řazené parapety** (`BRIDGE.deckS0 = 49.3` a `BRIDGE.deckS1 = 53.3`) včetně 5 kamenných sloupků a římské plakety uprostřed. Jednotky na mostě se tak přirozeně řadí **před zadním parapetem a za předním parapetem**.
  - `bridgeLift()` je aplikován v `drawUnit()`, `drawAnimal()`, `drawNode()` (ovce), `orderMarkers` i v `hitTest()` jednotek stojících na mostě.

### 1.3 Boj více jednotek na jeden cíl (obklíčení + střelci)
- **Příčina:**
  1. `fightTarget()` volal `findPath(..., adjacent=true)` i na jednotky; jakmile útočník vstoupil na sousední dlaždici (`dist = 1.0..1.414 > melee range 0.85`), A* vrátil `[]` a jednotka zamrzla mimo dosah.
  2. Všichni útočníci mířili na stejný střed cíle a separace je navzájem vytlačovala.
  3. Idle `aggro` bylo pevně `5`, tedy kratší než dostřel lučištníka (`5.5`) a balisty (`7.0`).
- **Řešení:**
  - Přidán stav `u.combatTarget` a funkce `getMeleeSlot(u, t)` rozmisťující útočníky na blízko kolem cíle do slotů (pro jednotky nejprve **vnitřní prstenec `r = 0.76`** po 8 směrech; vnější prstenec `r = 1.28` až pokud je víc útočníků než volných vnitřních slotů; pro budovy sloty po celém obvodu s odstupem `0.45`). Sloty filtrují vodu i neprůchozí budovy a deterministicky se přiřazují nejbližším útočníkům.
  - `fightTarget()` odděluje střelce (`d.range > 1.6`, útočí nezávisle ze svého dostřelu bez souboje o melee sloty) a bojovníky na blízko (`effRange = d.range + (jednotka ? 0.22 : 0.15)`), kteří pro závěrečné přiblížení (`<= 2.2`) používají přímé `steerMove()` místo `adjacent=true` A*.
  - Opraveno `aggro = Math.max(d.range + 1.0, ...)`.
  - Související oprava nalezená testy: v `followPath()` po `moveTo()` vracejícím prázdnou cestu (už sousední dlaždice) se pro ne-pohybové rozkazy (`gather`, `farm`, `return`, `build`, `repair`, `heal`) nově zavolá `steerMove()`, takže vesničané už nikdy nezamrznou těsně mimo dosah těžby.

### 1.4 Lokální vyhýbání, průchod úzkými místy a detekce zaseknutí
- Přidán steering `steerMove(u, gx, gy, dt)` s:
  - radiální separací od blízkých jednotek (`r < 0.72`),
  - **směrovým pravostranným obcházením** vpředu (`r < 1.35`, `ahead > 0.1`): protijedoucí jednotky uhýbají po své pravé ruce a na mostě/v bráně se hladce míjejí; stojící překážku jednotka obchází po volnější straně mimo vodu; nečinný spojenec mírně uhne ze cesty,
  - klouzáním podél překážek a zkoušením otočených úhlů (`0°, ±45°, ±90°`) i osových složek.
- V `followPath()` přidán **lookahead** pro plynulé projíždění zatáček a mostu, **usazení skupiny u obsazeného cíle** (`arriveR` podle počtu spojenců u cíle, takže se 10 jednotek rozprostře a nezasekne navždy) a **detekce zaseknutí podle čistého posunu** za `0,6 s`: po `1,2 s` bez postupu jednotka provede úkrok stranou (`sidestepT = 0.6`) a repath s měkkou penalizací obsazených dlaždic (`avoidUnits: true`, cena `+4` v `findPath()`).
- V párové separaci v `step()` deterministické roztržení přesného překryvu a kontrola `!isWater()` před posunem. V `commandSelected()` čistší formace s rozestupem `0.85` a `nudgeToLand()`.

### 1.5 Směrové sprity (8 směrů přes 5snímkové Blender pruhy) + fallback
- Upraven [tools/blender_sprites.py](file:///home/hatch/workspace/vicus-bellum-agy/tools/blender_sprites.py):
  - Renderuje **5 unikátních izometrických směrů** (`45°, 90°, 135°, 180°, 225°` = **S, SE, E, NE, N**) do jednoho horizontálního PNG pruhu `5:1` (`NW, W, SW` se zrcadlí v `canvasu` z `NE, E, SE` — stejné názvy souborů, nula HTTP requestů navíc).
  - Opraveny dva drobné modely: helma nyní sleduje náklon hlavy `hx` v útočné póze; střecha beranidla (`ram`, `barbRam`) má správný tvar áčka (`-sgn * 38°`); kamera míří přesně na `(0, 0, target_z)` u všech entit včetně jízdy.
  - Kvantizace přes PIL (`FASTOCTREE`, `96` barev, bez ditheringu, `optimize=True`, zachovaná alfa průhlednost).
  - Přerenderovány všechny **19 jednotky + 3 zvířata** (`77` PNG pruhů = `385` snímků; Cycles CPU, `24` samples, denoising vypnutý, 4 paralelní shardy; statická příroda ponechána beze změny).
- V `index.html`:
  - Přidány funkce `vecToDir8(dx, dy)`, `DIR_MAP` a `faceToward(e, dx, dy)` — jednotky i zvířata aktualizují směr při pohybu, těžbě, stavbě, opravě, léčení i boji a **při stání drží poslední směr**.
  - `drawSpriteDir()` pozná 5snímkový pruh a vykreslí správný sloupec se zrcadlením a přesnými Blender kotvami `(0, 0, 0)`.
  - Procedurální fallback v `drawUnit()` a `drawNode()` (ovce) rozlišuje čelní, boční a zadní pohled (záda/plášť/hlava, orientace štítu, zbraně, koně, beranidla a balisty).

---

## 2. Čísla

| Metrika | Hodnota |
|---|---|
| Celková velikost `assets/` | **1,5 MB** (před: `952 KB`, strop: `~3 MB`) |
| 77 směrových PNG pruhů (385 framů) | **1,02 MB** (`1 069 553` B) |
| Počet PNG souborů v `assets/` | **98** (71 jednotkových pruhů + 6 zvířecích pruhů + 15 budov + 6 statické přírody) |
| Rozlišení směrových pruhů | pěšáci a zvířata `960×192` (`192×192`/směr), jízda a obléhací stroje `1280×256` (`256×256`/směr) |
| Přesné kotvy `anchorY` (Blender `(0,0,0)`) | pěšáci `0.7938` (`0.794`), jízda `0.7457` (`0.746`), obléhací stroje `0.7008` (`0.701`), ovce `0.7434` (`0.743`), jelen `0.7649` (`0.765`), kanec `0.6998` (`0.700`) |
| Výška římského mostu (`bridgeLift`) | `0 px` mimo most → **`20 px`** nad vrcholem oblouků |
| Test více útočníků (9 s vs. cíl 2000 HP) | 3 legionáři + 2 lučištníci: **`283` HP škody** vs. 1 legionář: **`63` HP** (**4,5×**, všichni 3 melee v kontaktu, projektily létají) |
| Audit PNG (77 pruhů) | `0` špatných rozměrů, `0` rozbité průhlednosti v rohu, `0` dočasných `.tmp*` souborů |
| Balance: nebráněná kolonie | prohra v čase `t=438s` (vlna 2) |
| Balance: armáda `MVNICIPIVM` | výhra v čase `t=59s` |
| Dlouhá simulace | `t=391s`, žádná `NaN`, `doba OPPIDVM, vlna 2, zabito 8, ztráty 14` |
| Testy `node test.js` | **75 PASS / 0 FAILURES** (`RESULT: ALL PASS`, exit code `0`, včetně DOM smoke testu) |

---

## 3. Nové testy v `test.js`

- `SPRITE_MANIFEST rozměry w×h odpovídají BUILDINGS`
- `kasárna a střelnice mají půdorys 2×3` (+ kontrola `stable`)
- `hitTest` pro všechny 4 rohy i střed kasáren a střelnice
- `hitTest` pro střechu nad půdorysem kasáren a střelnice
- `hitTest` mimo budovu vrací `null`
- `při překryvu střechy vyhrává přední budova`
- `bridgeLift` je `0` mimo most, roste na nájezdu a vrcholí nad oblouky (`20 px`)
- `jednotka na mostě se hloubkově řadí mezi oba parapety`
- `3 legionáři + 2 lučištníci obklíčí cíl a působí >2,5× více škody (283 vs 63)`
- `dvě protisměrné skupiny přes most se minou a dorazí` (žádná nevstoupí do vody)
- `10 jednotek na jeden bod se rozprostře a nezasekne`
- `vecToDir8` mapuje všech 8 směrů světa (`0..7`)
- `jednotka mění směr při pohybu, drží ho při stání a otáčí se k cíli útoku`
- `všech 77 směrových PNG má formát 5:1 pruhu`

Navíc ověřeno mock `canvas` testem v Node, že `draw()` (včetně mostu, parapetů a všech 8 směrů procedurálního fallbacku v různých ročních obdobích) běží bez jediné chyby (`153 874` canvas volání).

---

## 4. Co vědomě ne / drobná známá omezení

- **9 pruhů s dotykem špičky na horním okraji (`y = 0`):** audit našel, že v extrémní poloze nápřahu nad hlavou (`attack`) se u 8 jednotek (`archer_attack`, `augur_attack`, `barbArcher_attack`, `barbCavalry_attack`, `cavalry_attack`, `chief_attack`, `germanSpear_attack`, `spearman_attack`) a u `deer_idle` (směr 4, špička parohu `alpha=89`) dotýká špička zbraně/parohu horního okraje framu (`y=0`; na všech ostatních stranách i u všech `walk1`/`walk2`/`gather`/zbylých `idle` je nula dotyků). Nechávám bez dalšího 6minutového přerenderu celého setu, aby zůstaly stejné kotvy `anchorY` a velikosti.
- **Statická příroda a budovy** (`tree_*`, `berries`, `stone`, `gold`, 15 budov) nebyly přerenderovány, protože nebyly potřeba (u budov stačilo opravit orientaci půdorysu `w×h` a `hitTest`).
- **Žádný build krok, žádné externí knihovny, nic necommitováno ani nepushováno.**
