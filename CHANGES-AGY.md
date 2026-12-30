# CHANGES-AGY.md — Vicus Bellum

Souhrn provedených změn podle zadání `AGY_BRIEF.md`. Architektura zůstala zachována (jeden `index.html` + `assets/`, žádný build krok, žádné externí knihovny, české texty a historický ráz bez rohatých přileb). Nic nebylo commitováno ani pushováno.

---

## 1. Co se změnilo a proč

- **Terén: řeka s římským kamenným mostem a dvěma brody** — mapa má nyní jasné taktické hrdlo. Řeka teče napříč mapou a překonat ji lze po hlavním římském kamenném mostě uprostřed (`x=24..28, y=22..28`) nebo po severním (`x=11..13, y=10..16`) a jižním (`x=37..39, y=35..41`) brodu. Voda blokuje pohyb i stavbu, mosty a brody blokují stavbu, ale jsou průchozí. Silnice nyní vede od římské radnice přes hlavní most až k barbarské bráně.
- **Spolehlivý pathfinding a kolize** — původní A* s lineárním hledáním v otevřeném seznamu byl nahrazen binární haldou s oktilovou heuristikou a korektní relaxací `gScore`. Cesta k budovám nyní cílí na **celý obvod půdorysu** (`w × h`), ne jen na sousedství středu. Přibyla detekce zaseknutí, periodický repath pro pohybující se cíle a `breach AI`, která při útoku na opevněný tábor/základnu prorazí hradbu místo zaseknutí v `idle`.
- **Opevnění v pozdní době** — od doby `MVNICIPIVM` lze stavět **kamennou hradbu** (`stoneWall`) a **kamennou bránu** (`stoneGate`). Brány propouštějí vlastní jednotky a blokují nepřítele; obě hradby těží z technologie Kamenné zdivo (+40 % HP).
- **Ekonomika, opravy a fronta výroby** — vesničané opravují poškozené budovy, po dostavění pole začnou automaticky farmařit, pole je průchozí pro jednotky a z fronty výroby lze zrušit poslední jednotku s 100% vrácením surovin i populace.
- **Vylepšená AI a tempo vln** — cílení zohledňuje bonusy proti třídám a beranidla prioritně ničí budovy. Augur léčí i během `attack-move` a reaguje na přímý rozkaz léčení. Poškození jednotky/budovy spouští odvetu, útěk zraněných vesničanů a upozornění hráči (toast + blikající ping na minimapě). Barbarské stany pomalu doplňují stráže tábora a jejich zničení oslabuje budoucí vlny.
- **Ovládání, QoL a zpětná vazba** — `refreshPanel()` nepřestavuje DOM tlačítek, pokud se nezměnila signatura stavu (konec „sežraných“ kliknutí a ztráty scrollu). Přibyly důvody zamčení/neaktivity tlačítek, ukazatel postupu výroby/postupu doby, tlačítko zrušení výroby, skupiny `1–4` (`Ctrl+1–4`), `V`/`.` (volní vesničané), `S` (stop), `M` (zvuk), `+`/`-` (rychlost), plynulý posun šipkami, `Shift+klik`, dvojklik pro výběr stejného typu, chytrý box select (při smíšeném výběru upřednostní vojáky) a vylepšená minimapa (přepínatelná na mobilu, s přesným 4úhelníkem výřezu kamery, tažením i pravým kliknutím).
- **Vizuál a zvuk** — animovaná hladina řeky a zimní led, kamenný most s parapety, brody, pole v podkladové vrstvě (nekrájí farmáře), procedurální kamenné hradby a brány, týmové kruhy, aury hrdinů, čárkovaný dosah věží a čára ke shromaždišti, značky rozkazů a zásahů balisty, oheň na poškozených budovách, parabolické projektily (šíp / kámen / šipka balisty), křížky léčení, zimní sněžení a přepracované Web Audio zvuky s přepínačem ztlumení (`🔊/🔇`).

---

## 2. Seznam opravených bugů

1. **Rozbité klikání a inspektor surovin (`hit.kind === 'node'`)** — uzly surovin nemají `kind === 'node'`, nýbrž `'tree' | 'stone' | 'gold' | 'berry' | 'sheep'`. Zaveden helper `isNode(e)` a opraveny `commandSelected()` i `refreshPanel()`.
2. **A* k 3×3 budovám (`tc`, `workshop`, `chiefHall`)** — režim `adjacent` bral jen 8 sousedů buňky středu, což u 3×3 budov leželo uvnitř samotné budovy a selhávalo. Opraveno předáním objektu budovy a generováním cílů kolem celého obvodu `w × h`.
3. **Neshoda náhledu stavby (ghost) a `placeBuilding()`** — preview počítalo pozici jinak než skutečné položení. Sjednoceno přes `placementOrigin()` a `canPlaceAt()`.
4. **„Praní“ surovin v batohu** — přepnutí vesničana s např. 8 dřeva na zlato umožnilo odevzdat vše jako zlato. Nyní změna typu suroviny v `orderGather()` / `orderFarm()` vynuluje neodevzdáný náklad jiné suroviny.
5. **Vyčerpaný uzel surovin** — po vytěžení uzlu (`node.amt <= 0`) byl uzel odstraněn z pole dřív, než `byId()` dokázalo zjistit jeho typ, takže vesničan nedokázal přejít na sousední strom/kámen. Ukládá se `u.gatherKind` a `u.gatherPos` a vyhledává se nejbližší uzel stejné suroviny v okruhu 12 polí.
6. **Chybějící ovce v `autoGather()`** — `Object.keys(NODE_RES).find(...)` vracel pouze první druh jídla (`berry`), takže ovce nebyly automaticky těženy. Nyní filtruje všechny uzly splňující `NODE_RES[n.kind] === res`.
7. **Nedostavěné pole při pravém kliku** — větev pro `farm` běžela dřív než kontrola `hit.built < 1`, takže vesničan místo stavby poslal farmu ignorovat nebo stát. Pořadí opraveno a po dostavění pole vesničan rovnou začne farmařit.
8. **Blokovaná pole** — pole bránilo jednotkám v průchodu i spawnu. V pathfindingu i kolizi jsou pole nyní průchozí (blokují jen umísťování dalších staveb).
9. **Zaseknutí útočníků před hradbami** — `attackMove` neměl `breach` větev a bez volné cesty spadal do `idle`. Nyní se počítá alternativní cesta přes nepřátelské hradby s vysokou cenou a jednotka na hradbu před sebou skutečně útočí (prioritně před pronásledováním vzdálenějších cílů uvnitř).
10. **Zaseknuté jednotky / neexistující voda v kolizi** — přidáno `resolveWaterAndBounds()`, kontrola zaseknutí s repathem a bezpečný `findSpawnPos()` kolem budov (místo pevného offsetu `tc.y + 4`, který mohl spadnout do zdi nebo vody).
11. **404 požadavky na neexistující sprity jednotek** — preload načítal `_gather.png` pro všechny jednotky a `_walk1`/`_walk2` i pro obléhací stroje. Opraveno podle skutečné sady souborů v `assets/units/` (ověřeno: 0 chybějících assetů).
12. **Útočná animace se spouštěla jen u přímého `attack`** — zavedeno `u.attackAnimT = 0.38` nastavované ve `fightTarget()` pro všechny režimy boje.
13. **Historická nepřesnost (rohaté přilby)** — v procedurálním fallbacku odstraněny rohy u `berserk` a `chief`; nahrazeny vlčí kápí a bronzovou keltskou přilbou s kožešinovým pláštěm.
14. **Přepisování DOM tlačítek v `refreshPanel()`** — periodické překreslení každých 1,2 s ničilo kliknutí na tlačítka a resetovalo scroll. Opraveno signaturou stavu tlačítek (`lastActionSig`) a zachováním `scrollTop`.
15. **Nevyčištěný stav při restartu / opakování hry** — `newGame()` nyní resetuje `lastActionSig`, `idleCycleIdx`, `dragBox` a čistí skupiny `controlGroups[1..4]`.
16. **O(N) vyhledávání `byId()`** — nahrazeno `G.byIdMap` (`Map`) udržovanou při vytváření a úklidu entit.
17. **Dotykový stav po `pointercancel` a `dragBox` při stavbě** — `wasPinch`/`gestureMoved` se nyní korektně resetují i při zrušení dotyku; během režimu stavby se nespouští box select a pravé tlačítko stavbu zruší.
18. **Zásilka `cavalry` / kontrola populace v `takeShipment()`** — původní kód vždy kontroloval pevnou hodnotu `+4` místo skutečné populace zásilky. Opraveno přes vlastnost `pop` a `age` u každé zásilky.
19. **Attack-move u blízké nepřátelské budovy** — při dosažení cíle se jednotka občas zbytečně vracela k budově 7 polí daleko. Přidána podmínka `dist(u, u.attackMove) > 1.5`.

---

## 3. Balance změny (před → po)

### Jednotky
| Jednotka | Změna |
|---|---|
| `legionary` (Legionář) | Přidán `bonus: {spear: 1.4}` (odpovídá popisu „silný proti kopiníkům“) |
| `gaul` (Galský válečník) | Přidán `bonus: {spear: 1.3}` |
| `archer` (Římský lučištník) | `dmg: 8 → 10`, `rate: 1.5 → 1.4`, `range: 5.2 → 5.5` (jasný posun oproti prakovníkovi) |
| `barbArcher` (Barbarský lučištník) | `dmg: 7 → 8`, `rate: 1.5 → 1.45`, `range: 5.0 → 5.2` |
| `cavalry` & `barbCavalry` | K bonusům přidán `siege: 1.5` (efektivní proti obléhacím strojům) |
| `axeman` (Sekerník) | K bonusům přidán `infantry: 1.2` |
| `ram` & `barbRam` (Beranidlo) | `armor: 4 → 5` |
| `ballista` (Balista) | `dmg: 20 → 24`, `splash: 1.3 → 1.5` |

### Budovy a zásilky z Říma
| Položka | Změna |
|---|---|
| `stoneWall` (nová, doba `MVNICIPIVM`) | `hp: 1100`, cena `16` kamene |
| `stoneGate` (nová, doba `MVNICIPIVM`) | `hp: 1200`, cena `40` kamene, průchozí pro hráče |
| Zásilka `supplies` | `+350/+250/+150 → +300/+220/+120` (obilí/dřevo/zlato) |
| Zásilka `cavalry` (nová, doba `MVNICIPIVM`) | 3 jezdci (`pop: 6`) |
| XP za zničení barbarského stanu | `25 → 30` (motivace k nájezdům na stany) |

### Vlny, tábor a auto těžba
| Parametr | Před | Po |
|---|---|---|
| První vlna (`nextWave`) | `270 s` (4:30) | `245 s` (4:05) |
| Interval dalších vln | `max(120, 195 - w*8)` | `max(95, 165 - w*10)` |
| Složení vlny 1 | 2× gaul (2) | 3× gaul, 1× barbSlinger (4) |
| Složení vlny 2 | 3× gaul, 1× spear, 1× archer (5) | 3× gaul, 2× spear, 2× archer (7) |
| Složení vlny 3 | 4× gaul, 1× spear, 2× archer, 1× axeman, 2× slinger (10) | 3× gaul, 2× spear, 2× axeman, 2× archer, 1× cavalry (10) |
| Složení vlny 4 | +1 cavalry, bez ram | 4× gaul, 2× spear, 2× axeman, 3× archer, 2× cavalry, 1× ram (14) |
| Složení vlny 5+ | lineární škálování | škálování s `berserk` a `barbRam`, limit 26 bojovníků |
| Vliv zničených stanů na vlny | žádný | každý zničený stan sníží sílu dalších vln o 8 % (min. 55 %, min. 4 jednotky) |
| Doplňování stráží tábora | žádné | ze stanů každých `70 s`, max. 9 stráží (pokud stan není v obležení) |
| Váhy `autoGather` (věk 0) | `{food:1, wood:1.15, stone:0.55, gold:0.7}`, faktor `220` | `{food:1.6, wood:1.2, gold:0.4, stone:0.35}`, faktor `160` (věk 1+: `{food:1.25, wood:1.15, gold:0.85, stone:0.55}`) |

---

## 4. Co jsem vědomě neudělal a proč

- **Nové 3D Blender sprity** — Blender v prostředí není, jak uvádí `AGY_BRIEF.md`. Kamenné hradby a brány i řeka/mosty jsou řešeny čistě procedurálním dokreslením v canvasu 2D.
- **Vlastní ekonomika nepřítele** — příliš velký zásah do architektury a riziko regresí oproti stávajícímu modelu (tábor + doplňování stráží + vlny).
- **Multiplayer a ukládání rozehrané bitvy** — mimo bezpečný rozsah jedno-souborového prototypu a zadání.
- **Přepis celého UI do frameworku / build kroku** — porušilo by pravidlo zachovat jeden `index.html` bez externích knihoven.

---

## 5. Výsledky testů

Spuštěno `node test.js` (obsahuje všech 23 původních testů + 33 nových kontrol = **56 testů celkem**):

- **Výsledek:** `RESULT: ALL PASS` (exit code `0`, 0 selhání)
- **Kontrola assetů:** `Missing assets: 0 []`
- **Dlouhá simulace:** žádné `NaN`, hra běží hladce (`t=415s, jednotek 19, doba OPPIDVM, vlna 2`)
- **Ověření balance:**
  - Nebráněná/pasivní kolonie prohraje v čase `t=455s` (vlna 2) — prohra je reálná.
  - Připravená římská armáda doby `MVNICIPIVM` (10 legionářů, 6 lučištníků, 2 beranidla, 2 augurové + technologie) prorazí tábor a zničí náčelníkovu síň v čase `t=81s` — vítězství je dosažitelné.
- **Nově pokryté scénáře v `test.js`:**
  - řeka, kamenný most a oba brody (zákaz stavby na vodě/mostě, průchodnost bez vstupu do vody),
  - A* k 3×3 radnici a útok legionáře na 3×3 náčelníkovu síň,
  - `isNode`, `commandSelected` na strom, zákaz praní surovin, přechod z vyčerpaného stromu, ovce v `autoGather`,
  - stavba nedostavěného pole → automatické farmaření → odevzdávání úrody, průchoznost pole,
  - oprava poškozené budovy,
  - zrušení fronty výroby (`cancelQueue`) s vrácením surovin i populace,
  - kamenné hradby a brány v době `MVNICIPIVM` + bonus z kamenného zdiva,
  - `breach AI` prorážející kompletně uzavřenou hradbu,
  - augur léčící v `idle` i při `attack-move`,
  - protisystém (legionář > kopiník, kopiník > jízda, prakovník > lučištník) a priorita beranidla na budovy.
