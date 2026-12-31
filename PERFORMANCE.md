# Vicus Bellum – měření výkonu 31. 12. 2026

Výchozí commit `6f05115`, Node.js 24 na cloudovém Linuxu.
`tools/benchmark.cjs` připraví 50, 100 a 200 vlastních legionářů
na skutečné mapě a změří 140 simulačních kroků po 0,05 s, s prvními
20 kroky jako zahřátím. U každé konfigurace běží tři opakování,
z nichž se bere medián. Bez vykreslování, bez nepřátelských vln,
se stejným deterministickým startem a cíli pro obě verze.
Měření s CPU profilerem; jde o srovnání simulace, nikoliv záruku FPS.

## Naměřený 95. percentil délky kroku (ms)

| Počet jednotek | Nehybné před | Nehybné po | V pohybu před | V pohybu po |
|---:|---:|---:|---:|---:|
| 50 | 2,471 | 0,898 | 2,839 | 0,800 |
| 100 | 4,580 | 1,157 | 6,406 | 1,567 |
| 200 | 9,321 | 2,550 | 17,730 | 3,365 |

Při 200 pohybujících se jednotkách klesl 95. percentil z 17,73 na
3,37 ms (asi o 81 %); medián z 8,98 na 2,39 ms. Jde o výsledek
tohoto konkrétního scénáře, skutečný výkon závisí na zařízení,
počtu cílů, boji a vykreslování.

## Dvě změny, které nemění pravidla

1. **followPath:** Obsazenost cíle se zjišťuje jen tehdy, může-li
   jednotka podle původních pravidel skutečně dorazit. Pokud je dál
   než maximální poloměr usazení 2,85 nebo má dlouhou zbývající
   trasu, výsledek by stejně byl záporný.
2. **updateFog:** Kruh viditelnosti se omezí na hranice mapy a
   dlaždici již odhalenou jinou vlastní jednotkou ve stejném průchodu
   již není třeba znovu vyhodnocovat.

Před změnou i po ní byla ve čtyřech scénářích (standardní hra,
50/200 pohybujících se jednotek, 10 jednotek na společný cíl)
po každém desátém kroku porovnána celá herní data: pozice, rozkazy,
budovy, suroviny, čas, mlha a statistiky. Všechny snapshoty byly
identické. Přidaná regrese mlhy počítá viditelnost nezávisle.

## Další úzké místo

Počet požadavků na A* je stále významný: zadání všech 200 rozkazů
v jednom kroku trvalo řádově 200–250 ms. Další krok je měřit
a optimalizovat vytváření cest a výběr sousedních jednotek, ne měnit
hromadně algoritmus bez regresních scénářů. Dále je třeba změřit
vykreslování v reálném Chromium, na PC a mobilním zařízení.

## Reprodukce

```bash
node tools/benchmark.cjs
# Srovnání s uloženou předchozí verzí, pokud je dostupná:
node tools/benchmark.cjs /cesta/ke/staremu/index.html
```

## Realistická grafika – ověření proti pilotu a2cc844

Cloudový Linux, Node 24.24.0, headless Chromium 158.0.8127.0. Test načte
index.html přes HTTP, spustí hru skutečným kliknutím nebo dotykem a nastaví
kontrolovaný boj. Do hry vstupuje 100 legionářů a lučištníků dohromady
(100/100 bodů) a 20 nepřátel. V obou pohledech se jednotky pohybují proti
sobě a bojují. Na konci měření zbývalo 115 živých jednotek. Kamera je pevná.

Po 20 zahřívacích snímcích měříme 120 intervalů requestAnimationFrame
za běhu simulace a vykreslování. Tabulka uvádí tři opakování, medián
jejich frekvencí a medián 95. percentilů délky intervalu.

| Pohled | FPS po bězích | Medián FPS | p95 intervalu |
|---|---|---:|---:|
| Desktop 1366 × 768 | 56,7 / 56,7 / 54,5 | 56,7 | 33,3 ms |
| Pixel 7 na výšku, emulace | 57,6 / 55,8 / 57,6 | 57,6 | 16,8 ms |

Nejde o měření fyzického displeje ani mobilního čipu. Rozptyl ukazuje
občasné vynechání snímku. Dlouhé partie, rychlé posouvání kamery a slabší
telefony vyžadují samostatné měření. Po změně pohledu či mlhy se přepočítá
podklad, jinak hra používá jednu uloženou vrstvu o rozměrech canvasu.
Objem souborů assets vzrostl přibližně z 3,36 na 12,17 MB kvůli plnobarevným
renderům. Vyplatí se porovnat bezztrátové komprese a dobu prvního načtení.

Samostatný běh node tools/benchmark.cjs ve stejném prostředí měřil pouze
simulaci bez nepřátel. Pro 100 legionářů byl p95 kroku 1,144 ms v klidu
a 1,450 ms při pohybu. Hromadné zadání 100 cest trvalo 154,53 ms.
Tato jednorázová prodleva se do výsledku FPS po zahřátí nezapočítává.

Reprodukce používá VB_ART=1 npm run test:browser. Při externím prohlížeči
nastavte navíc CHROMIUM_PATH na cestu k jeho spustitelnému souboru.
