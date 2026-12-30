# CHANGES-AGY.md — Vicus Bellum (kolo 3)

Souhrn oprav podle zadání [AGY_BRIEF.md](file:///home/hatch/workspace/vicus-bellum-agy/AGY_BRIEF.md). Architektura zůstala zachována (jeden [index.html](file:///home/hatch/workspace/vicus-bellum-agy/index.html) + `assets/`, žádný build krok, české texty). **Nic nebylo commitováno ani pushováno.**

---

## 1. Co se změnilo a proč

### 1.1 Souvislé hradby podle sousedů a uzavřený nepřátelský tábor
- **Příčina:** Hradby (`wall`, `gate`, `stoneWall`, `stoneGate`) používaly jeden diagonálně orientovaný sprite bez ohledu na sousední dlaždice, takže řada podél jedné osy vypadala jako rozházené kusy „do boku“. Barbarský tábor měl palisádu jen na jižní straně (`y=15, x=36..47`) s otevřenou mezerou bez brány.
- **Řešení v [index.html](file:///home/hatch/workspace/vicus-bellum-agy/index.html):**
  - Přidány funkce `wallNeighbors(b)`, `isoPrism(...)` a `drawWallOrGate(b, vis)`, které se v `drawBuilding()` volají **před** vykreslením statických spritů pro všechny typy z `WALL_TYPES` (`wall`, `gate`, `stoneWall`, `stoneGate`). Položky v `SPRITE_MANIFEST` zůstaly beze změny kvůli kompatibilitě.
  - **`wall` (palisáda):** hustě skládané zašpičatělé kůly podél všech napojených směrů (`N/E/S/W`) včetně hranic dlaždice pro plynulé napojení, zadní i přední vodorovná břevna, provazové úvazy a mohutnější kotevní sloupy na rozích, koncích, T-křižovatkách a kříženích. Barevně rozlišuje římské dubové dřevo (`player`) a tmavší barbarskou palisádu (`enemy`).
  - **`gate` (dřevěná brána):** automaticky se orientuje podle sousedů (`X` vs `Y`), sousední brány se spojují do **dvojité široké brány** (bez vnitřního sloupku mezi nimi), má překlad s hroty, štít, železem pobitá vrata a při přiblížení spojenecké jednotky (`< 1,8` dlaždice) se otevírá.
  - **`stoneWall` a `stoneGate` (kamenné hradby a brány):** souvislé izometrické kvádry se spárami a cimbuřím, rohové/koncové/T/křížové bastiony, opraveny souřadnice vrhaného stínu rovných úseků (`b.x+`, `b.y+`), dvojité kamenné brány s železnou mříží a římským znakem.
  - **Neprůhledné vykreslení v mlze:** místo poloprůhlednosti používají hradby v prozkoumané mlze tmavší plnou paletu (poloprůhlednost `0.55` zůstala pouze u rozestavěných budov).
  - **Uzavřený barbarský tábor:** v `newGame()` obklopen souvislou palisádou po celém obvodu **`x = 35..48, y = 2..15`** s **dvoudlaždicovou nepřátelskou bránou** na `(41, 15)` a `(42, 15)`, na kterou přímo navazuje cesta. Všechny stávající budovy i stráže leží uvnitř.
  - **Vylepšené breach AI:**
    - V `fightTarget()` jednotka po přepnutí na cestu přes hradby (`allowWalls`) hned zaútočí na blokující hradbu/bránu (pokud už střelec nemá cíl v dostřelu).
    - V `kill()` se při zničení hradby/brány všem nepřátelským `breaching` jednotkám vymaže `breaching`/`path`/`repathT`.
    - V `unitStep()` se při `attackMove` jednotka s `breaching` nejdříve pokusí najít nově otevřenou cestu skrz průlom a při volbě budovy přeskočí sousední přežívající díly hradby, takže místo okusování celého plotu projde přímo do tábora (tím se zrychlila i vítězná simulace armády `MVNICIPIVM` z `122 s` na **`58 s`**).
    - V `followPath()` se při zaseknutí testuje `breaching` i pro přímý rozkaz `attack`.

### 1.2 Suroviny mimo cestu, most a brody (`isPath` / `nearPath`)
- **Příčina:** `isPath` existovala jen jako lokální funkce uvnitř `draw()`, takže `genMap()` umisťovala stromy a uzly surovin přímo na silnici nebo těsně vedle ní.
- **Řešení v [index.html](file:///home/hatch/workspace/vicus-bellum-agy/index.html):**
  - `isPath(x, y)` a `nearPath(x, y)` vytaženy na globální úroveň (a exportovány na `globalThis.VB`) a odstraněna lokální kopie v `draw()`.
  - V `genMap()` funkce `node()` nově nepokládá žádné uzly surovin na cestu (`isPath`), most, brody ani vodu (`terrain !== 0 || nearBridge`); u stromů navíc vyžaduje odstup alespoň 1 dlaždici (`!nearPath(x, y)`), aby koruny nezasahovaly do vozovky.
  - Ovce i lesní zvěř se na cestě dál volně pásť mohou.
  - U startu hráče zůstalo **`21` stromů** do vzdálenosti 12 dlaždic od radnice.

### 1.3 Izometrický římský kamenný most a návaznost na cestu
- **Příčina:** Most ležel diagonálně k mřížce (`x-y`), působil jako svislá poloprůhledná fasáda (`globalAlpha = 0.55` v mlze), konce se míjely se šikmou cestou a jednotky mohly být částečně překryté průhlednou plochou.
- **Řešení v [index.html](file:///home/hatch/workspace/vicus-bellum-agy/index.html):**
  - Most zarovnán přesně na izometrickou osu mapy: půdorys **`2×5`** (`BRIDGE = { x0: 25, x1: 27, yRampN: 23, yWaterN: 24, yWaterS: 27, yRampS: 28, liftMax: 16, archExtra: 4 }`), `bridgeDeckUp(y)` a `bridgeLift(x, y)` aktualizovány.
  - V `genRiver()` koryto uprostřed mapy plynule srovnáno na čistý 3dlaždicový kanál pod mostem (`x = 23..28, y = 24..26`), nájezdy `(25..26, 22)` a `(25..26, 28)` zajištěny jako souš a celý most `2×5` označen `terrain = 3`. V `draw()` je pod `y = 24..26` voda a pod nájezdy (`y = 23, 27`) souš. Oba brody zůstaly zachované.
  - Cesta `isPath` vede přímo do obou nájezdů (`(25..26, 28)` na JZ břehu a `(25..26, 22)` na SV břehu).
  - `drawRomanBridgeDeck(vis)` přepsána čistě v izometrické projekci `(x, y, up)` se **100% neprůhledným** vykreslováním (v mlze tmavší plná kamenná paleta, v zimě zasněžený nádech): stín na hladině, **dva půlkruhové oblouky** s 3D klenbou a tekoucí vodou uvnitř, vodorovné kvádrové spáry, radiální klenáky s vrcholovým klenákem, **středový pilíř s vlnolamem (cutwater)** s plochou hlavicí a bílou pěnou, pobřežní opěry, nájezdové prahy v úrovni země a **vodorovná dlážděná mostovka** z 20 kosočtvercových pásů s obrubníky a kolejemi.
  - Parapety přepsány na **10 hloubkově řazených 3D segmentů na každé straně** (`[25.00, 25.18]` a `[26.82, 27.00]`, lícují s okrajem mostovky) včetně koncových čel na obou nájezdech a **5 sloupků na každé straně** s římskou plaketou uprostřed. Jednotky na mostě se tak spolehlivě řadí přesně mezi zadní a přední parapet a stojí přímo na mostovce (`bridgeLift` až `20 px`).

---

## 2. Testy a ověření

### 2.1 [test.js](file:///home/hatch/workspace/vicus-bellum-agy/test.js)
Aktualizovány testy mostu pro novou izometrickou geometrii a přidány nové testy pro kolo 3:
- `bridgeLift je 0 mimo most`
- `bridgeLift roste na obou nájezdech a vrcholí nad oblouky (20 px)`
- `jednotka na mostě se hloubkově řadí mezi oba parapety`
- `cesta plynule navazuje na oba nájezdy mostu`
- `nepřátelský tábor má palisádu kolem dokola a bránu`
- `hráč nemá volnou cestu do tábora bez boje s hradbou/bránou`
- `barbaři projdou vlastní bránou z tábora ven`
- `hráčova jednotka při attack-move musí bojovat s hradbou/bránou tábora`
- `hráčova jednotka po proražení hradby/brány projde do tábora`
- `barbarská vlna se z uzavřeného tábora dostane ven`
- `wallNeighbors rozpozná křížení, roh, rovné úseky, konec i T`
- `žádný uzel suroviny neleží na cestě, mostě, brodu ani vodě`
- `žádný strom nestojí těsně vedle cesty a u startu je dost dřeva (21)`

Výsledek: **`node test.js` → `RESULT: ALL PASS`** (`85 PASS / 0 FAILURES`, včetně balance testů, protisměrného přechodu mostu, dlouhé simulace a DOM smoke testu).

### 2.2 Vizuální kontrola
- Přímé spuštění `/opt/meta-chromium/chrome` v tomto prostředí vrací `RC=13` (`Hatch WebGL domain policy is required for browser startup`). Omezení jsme neobcházeli.
- Místo toho byly scény vykresleny **přímo skutečnou funkcí `draw()`** z `index.html` (s kompletními reálnými PNG sprity z `assets/`) záznamem všech Canvas2D příkazů a jejich přehráním v Python Pillow (`1280×800`) do dočasného adresáře `scratch/` mimo repozitář.
- Vizuálně zkontrolováno 5 pohledů:
  - **most za světla** (`bridge_visible.png`): vodorovná dlážděná mostovka, oba oblouky s klenáky a vodou pod nimi, vlnolam s pěnou, plynulé napojení na cestu, jednotky stojící přímo na mostovce mezi parapety bez průhledného překryvu;
  - **most v mlze** (`bridge_fog.png`): 100% neprůhledná ztmavená kamenná konstrukce;
  - **nepřátelský tábor** (`enemy_camp.png`): souvislá palisáda ze všech 4 stran s kotevními sloupy v rozích, dvojitá barbarská brána u cesty;
  - **hráčovy hradby** (`player_walls.png`): dřevěné i kamenné hradby a brány v obou osách, rohy, T, křížení, konce i dvojité brány;
  - **start a cesta** (`road_start.png`): čistá silnice z radnice k mostu bez jediného stromu či suroviny v cestě.
- Na základě vizuální kontroly byly ještě dotaženy: oprava souřadnic stínu rovných kamenných hradeb, zarovnání parapetů přesně na okraj mostovky (`[25.00, 25.18]` a `[26.82, 27.00]`), koncová čela parapetů na SV nájezdu a nižší plochá hlavice středového vlnolamu.

---

## 3. Čísla

| Metrika | Hodnota |
|---|---|
| Testy `node test.js` | **85 PASS / 0 FAILURES** (exit code `0`) |
| Suroviny na cestě / mostě / brodu / vodě | **0** |
| Stromy bezprostředně vedle cesty | **0** (u startu **21** stromů) |
| Výška mostovky (`bridgeLift`) | `0 px` mimo most → **`20 px`** nad vrcholem oblouků |
| Obvod barbarského tábora | `x=35..48, y=2..15` (`50` palisád + `2` brány) |
| Balance: nebráněná kolonie | prohra v čase `t=478s` (vlna 2) |
| Balance: armáda `MVNICIPIVM` | výhra v čase `t=58s` |
| Dlouhá simulace | `t=385s`, bez `NaN`, `doba OPPIDVM, vlna 2, zabito 7, ztráty 14` |
| Git stav | **nic necommitováno ani nepushováno** |
