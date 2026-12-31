# Vicus Bellum — realistická izometrie

## Směr
Detailní historická izometrie inspirovaná klasickými RTS s předrenderovanou
grafikou. Vlastní římské a barbarské objekty, žádné převzaté herní sprity.
Přírodní zemitá paleta, čitelné červené a modré znaky frakcí, měkké stíny,
střídmá patina a objem. Zachovat Canvas 2D, půdorysy, kotvy, osm směrů
a dostupnost hry na mobilu.

## První vizuální sada
- Společný materiálový a světelný základ pro procedurální Blender modely.
- Římská radnice, domy a kasárna: členité konstrukce, tašková střecha,
  kamenné sokly, čitelné dveře/okna, realistické sloupy a povrchy.
- Legionář a vesničan: přirozenější proporce, tvarované končetiny, oděv,
  zbroj, oválná tvář, detailnější výzbroj; zachované stávající pózy.
- Dub a další vegetace v pilotní sadě, jelen/ovce s přirozenějšími tvary.
- Terén: organická textura a zemitější odstíny; změna je čistě vizuální.

První sada slouží k posouzení kvality před překreslením všech typů.
Zbytek katalogu přegenerovat konzistentně až po schválení vizuálu.

## Ověření
Prohlédnout render izolovaných objektů i skutečné hry, zkontrolovat alfa
kanál, okraje obrázků, půdorysy a kotvy, spustit stávající testy i Chromium
na PC a mobilu. Změny izolovat v samostatné větvi.

## Pilotní sada (stav)
V této větvi jsou přepracovány tři budovy (radnice, dům, kasárna),
kompletní původní sady póz legionáře a vesničana, jeleni a ovce (včetně
stávajících póz), dub a podzimní dub. Vykreslování terénu má cache
textur: trávu, zem a zimní povrch; řeka a brody mají upravenou paletu.
Ostatní modely zůstávají záměrně v původní podobě do schválení směru.

Výstupní PNG jsou vlastní předrenderované Blender modely. Kontrola
alfa masky potvrzuje, že všech 19 změněných souborů má neprázdný obsah
a žádný snímek není oříznut na okraji. Půdorysy a kotvy budov zůstaly
shodné. Jelen má větší snímek v herním vykreslení kvůli bezpečnějšímu
výřezu kamery; poměr velikosti modelu vůči mapě je zachován.

### Přegenerování

```bash
blender -b --python tools/blender_buildings.py -- --only=tc,house,barracks --samples=48 --threads=4
blender -b --python tools/blender_sprites.py -- --only=tree_oak,tree_autumn,legionary,villager,deer_idle,deer_graze --samples=40 --threads=4 --colors=0
blender -b --python tools/blender_sprites.py -- --only=sheep_idle,sheep_graze,sheep_walk --samples=32 --threads=4 --colors=0
```

`--colors=0` zachová plnobarevný RGBA pruh místo omezení na 96 barev.
Materiály a osvětlení jsou společné v `tools/realistic_art.py`.
Denoising je vypnutý kvůli kompatibilitě CPU sestavení Blenderu.
