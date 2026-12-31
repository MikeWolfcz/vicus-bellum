# Vicus Bellum – audit Šroubek (31. 12. 2026)

Výchozí stav: commit `a1f5146` na `main` (Antigravity Neon, kolo 3).
Cíl je oprava konkrétních reprodukovatelných chyb, ne přepis herního
enginu, změna balancu ani přidávání funkcí bez promyšlení.

## Opravy v této větvi

| Problém | Příčina | Oprava |
| --- | --- | --- |
| Rozkaz na most nebo brod končil na suché zemi | Nudge pro cíl rozkazu ignoroval průchozí terén 2 a 3 | Příkaz zachovává průchozí cíl; zvířata nadále preferují souš |
| Voják se po novém rozkazu vracel ke starému obrannému stanovišti | Rozkaz k pohybu/útoku (i Stop) ponechával `guard` | Nový rozkaz či Stop zruší předchozí hráčovu obranu; AI stráže si ji zachovají |
| Nová hradba po výzkumu zdiva měla po dokončení méně než plné HP | Základ rozestavěné budovy nezohledňoval násobitel 1,4 | Počáteční HP vychází ze stejného maxima jako postup stavby |
| Více vesničanů obsadilo stejné pole | Kontrola sledovala jen fázi farmaření, ne cestu do skladu | Rezervace platí i při odevzdávání; jednotná kontrola v ručním i automatickém přidělování a při dostavění |
| Tlačítka se neodemkla přesně při dosažení ceny (např. 25 zlata); počet volných vesničanů se neaktualizoval nad nulou | Cache panelu seskupovala zdroje po desítkách a počet volných pouze na ano/ne | Signatura obsahuje dosažení všech cen a skutečný počet volných |
| Na mobilu se místo opravy, stavby nebo léčení vybrala cílová budova/jednotka | Dotykové ovládání nemělo kontextový rozkaz na vlastní cíl | První klepnutí zadá kontextový rozkaz; další umožní výběr cíle, myš se nemění |
| Augur nemohl spolehlivě vybrat raněného vojáka stojícího u suroviny | Při výběru cíle měla surovina přednost i bez vesničana | Přednost zdrojů jen při výběru vesničana |

## Ověření

- Výchozí testy: `node test.js`, 85 PASS.
- Rozšířená sada: 102 PASS / 0 FAIL (17 nových kontrol). Reprodukce chyb nejprve selhaly, po opravě prošly; přidány i kontroly zachování původního ovládání.
- DOM test používá reálné handlery klávesnice/dotyku a skutečnou logiku
  panelu v prostředí Node.js s náhradou DOM a Canvas. Nejde o reálný
  prohlížeč ani emulaci skutečného mobilního zařízení.
- Test v Chromium nebyl dostupný: lokální binárka chyběla, instalace
  headless shellu byla odmítnuta (HTTP 403) a cloudový prohlížeč
  nedosáhl na lokální server (ERR_CONNECTION_REFUSED).

## Další vývoj – doporučené pořadí

1. **P0: Prohlížečové testy a CI.** Automaticky spouštět stávající Node
   testy při každém push/PR a přidat Playwright smoke test v reálném
   Chromium: načtení spritů, start, klávesnice, dotyk, minimapa, přechod
   mostu a konec hry. Na malých mobilech ověřit, že úvodní dialog a
   tlačítko Do boje jsou přístupné i v landscape.
2. **P1: Výkon.** Změřit snímkovou frekvenci a čas simulace při
   50/100/200 jednotkách. Separace jednotek a steering procházejí
   dvojice jednotek, což roste kvadraticky. A* opakovaně vytváří mřížku,
   pole a haldu; optimalizovat až podle profilu, například prostorovým
   indexem a cachováním statických překážek. Změnu provést odděleně,
   s testy průchodnosti a obléhání.
3. **P1: Čas simulace.** Prohlížeč používá proměnlivý krok maximálně
   0,05 s, headless testy 0,1 s. Rozdílné FPS mohou měnit průběh bitev
   i spotřebu CPU. Zvážit jednotný pevný simulační krok a oddělení RNG
   pro simulaci od kosmetických efektů. Nejdřív změřit a zachovat
   herní tempo i existující balance testy.
4. **P1: UX a obsah.** Testovat mobilní ovládání na skutečném zařízení,
   přidat ukládání/obnovení partie, více map a obtížnosti. Rozšiřovat AI
   postupně; vlastní barbarská ekonomika je větší funkce, ne oprava.
5. **P2: Udržovatelnost.** `index.html` obsahuje data, simulaci, render,
   vstup i HTML/CSS. Rozdělit až s funkčními browser testy, například
   data → engine → render → UI, zachovat statické GitHub Pages bez
   povinného build kroku. Přidat `.gitignore` pro `__pycache__/` a
   odstranit z verzí generovaný Python bytecode.

Výše uvedené návrhy nejsou prokázané chyby ani hotové funkce. Balance
a vizuální styl se v tomto auditu vědomě nepřepracovávají.
