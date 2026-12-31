# Vicus Bellum – předrenderovaná izometrie

## Architektura

Hra používá Canvas 2D s pevnou projekcí 2∶1, kamerou s posunem a zoomem,
řazením podle hloubky a vodorovným zrcadlením tří směrů. Modely vznikají
procedurálně v Blenderu. Three.js ani další závislost za běhu nejsou potřeba.
Přínos prostorového rendereru by bylo vhodné měřit až při požadavku na volnou
kameru nebo dynamické prostorové světlo. Playwright je vývojová závislost.

## Obsah

Proti pilotu a2cc844 se změnilo 88 PNG. Zůstávají všechny původní cesty,
rozměry, kotvy a půdorysy. Katalog má 15 budov, 12 položek přírody a 71
pruhů jednotek. Statické obrázky jsou čtvercové, směrový pruh obsahuje
pět čtverců v pořadí jih, jihovýchod, východ, severovýchod, sever.

- Borovice má větvené výhony, keře lístky a shluky bobulí. Žíly zlata
  sledují lomové plochy. Kanec má modelované plece, štětiny, kly a běhy.
- Jezdci obou frakcí mají rozdílné koně, výstroj a štíty. V klusu se střídají
  diagonální páry nohou. Pěchota drží výzbroj podle jejího typu. Balista
  při výstřelu mění polohu ramen a tětivy, beranidlo vysunuje kládu.
- U dvanácti budov přibyly podle typu došky, obilí, členění zdiva, trámy,
  sudy, vývěsky, terče, kola či prapory. Propojené hradby a otevírání bran
  hra stále kreslí procedurálně, aby navazovaly na sousedy.
- Materiály, obloha, AgX a směrové světlo se sdílejí přes realistic_art.py.
  Jehličí a slámu spojuje generátor do společných sítí. Hra opakovaně
  používá stejnou sadu obrázků pro všechny jednotky daného typu.
- Plátno terénu platí do změny kamery, velikosti okna, mapy, zimního
  povrchu či viditelnosti. Vlnky, pohyb, značky a stíny zůstávají živé.
  Prolínání břehů a cest respektuje viditelnost. Krok využívá mezilehlou
  klidovou pózu a práce vesničana střídá nápřah a záběr.
  Délky útoků, pravidla pohybu, populace a těžby zůstaly beze změny.

## Reprodukce

Blender 4.3.2, Cycles CPU, Pillow v Pythonu Blenderu. Denoising je vypnutý.
Pro zachování původní projekce použije generátor uložený manifest budov.
Příkazy spouštějte z kořene projektu. Dočasné PNG během renderu necommitujte.

```bash
blender -b --python-exit-code 1 --python tools/blender_sprites.py -- --only=tree_pine,berries,stone,gold,boar --samples=40 --threads=7 --colors=0
blender -b --python-exit-code 1 --python tools/blender_sprites.py -- --only=units --samples=36 --threads=7 --colors=0
blender -b --python-exit-code 1 --python tools/blender_buildings.py -- --only=storehouse,farm,range,stable,workshop,temple,tower,wall,gate,chiefHall,tent,barbTower --samples=48 --threads=7
python3 tools/check_art.py
node test.js
npm run test:browser
VB_ART=1 npm run test:browser
```

Hodnota colors=0 zachová plnobarevné RGBA. Kontrola přes Pillow ověřuje
manifest, počty, velikosti, neprázdnou alfu a minimálně dva průhledné pixely
na každé straně všech 406 snímků. Volitelné scénáře VB_ART ukládají do
test-results také most, tábor, přehled osmi směrů a boj. CHROMIUM_PATH
může ukazovat na vlastní Chromium, standardně se používá Playwright.

## Další práce

Pro plynulejší pohyb by prospěly samostatné mezifáze chůze a klusu a cyklus
pro jelena a kance. Dnes mají poslední dvě zvířata při pohybu pouze lehký
zdvih. Zrcadlení obrací také osvětlení a ruku se štítem. Před případným
rozšířením na osm unikátních pohledů změřit náklady stahování a dekódování
na telefonu. Větší bitvy potřebují další kontrolu překryvů ukazatelů zdraví.
