'use strict';

const { test, before, after } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const http = require('node:http');
const path = require('node:path');
const { chromium, devices } = require('playwright');

const root = path.resolve(__dirname, '..');
const results = path.join(root, 'test-results');
let server, browser, baseURL;

before(async () => {
  await fs.mkdir(results, { recursive: true });
  server = http.createServer(async (req, res) => {
    try {
      const url = new URL(req.url, 'http://localhost');
      const pathname = decodeURIComponent(url.pathname);
      if (pathname === '/favicon.ico') { res.writeHead(204).end(); return; }
      const file = path.resolve(root, pathname === '/' ? 'index.html' : '.' + pathname);
      const ext = path.extname(file);
      if (file !== path.join(root, 'index.html') &&
          !(file.startsWith(path.join(root, 'assets') + path.sep) && ext === '.png')) {
        res.writeHead(404).end();
        return;
      }
      const bytes = await fs.readFile(file);
      res.writeHead(200, {
        'Content-Type': ext === '.png' ? 'image/png' : 'text/html; charset=utf-8',
        'Cache-Control': 'no-store'
      }).end(bytes);
    } catch {
      res.writeHead(404).end();
    }
  });
  await new Promise((resolve, reject) => {
    server.once('error', reject);
    server.listen(0, '127.0.0.1', resolve);
  });
  baseURL = 'http://127.0.0.1:' + server.address().port;
  browser = await chromium.launch({ headless: true });
});

after(async () => {
  try {
    if (browser) await browser.close();
  } finally {
    if (server) await new Promise(resolve => server.close(resolve));
  }
});

async function withPage(name, options, run) {
  const context = await browser.newContext(options);
  const page = await context.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('console', m => {
    if (m.type() === 'error') errors.push(m.text());
  });
  page.on('response', r => {
    if (r.status() >= 400 && new URL(r.url()).origin === baseURL) {
      // Prohlížeč může sám hledat favicon, který hra nemá.
      if (new URL(r.url()).pathname !== '/favicon.ico') errors.push(r.status() + ' ' + r.url());
    }
  });
  try {
    await page.goto(baseURL);
    await page.waitForFunction(() =>
      window.VB?.G &&
      Object.keys(SPRITES).length === Object.keys(VB.SPRITE_MANIFEST).length &&
      Object.keys(NATURE_SPRITES).length === 12 &&
      Object.keys(UNIT_SPRITES).length === 71
    );
    await run(page);
    assert.deepEqual(errors.filter(e => !e.includes('favicon.ico')), [], 'chyby prohlížeče');
    await page.screenshot({path: path.join(results, name + '.png')});
  } catch (e) {
    await page.screenshot({path: path.join(results, name + '-failed.png')}).catch(() => {});
    if (errors.length) console.error('Browser errors:', errors);
    throw e;
  } finally {
    await context.close();
  }
}

async function start(page, touch = false) {
  const button = page.locator('#startBtn');
  // Skutečný klik/klepnutí, ne programové skrytí dialogu.
  if (touch) await button.tap(); else await button.click();
  await page.waitForFunction(() => VB.G.started && VB.G.t > 0);
  assert.equal(await page.locator('#overlay').isVisible(), false);
  assert.ok(Number((await page.locator('#rFood').textContent()).replace(/\s/g,'')) > 0);
  // Canvas obsahuje neprůhledné vykreslené pixely, nikoli jen existující element.
  assert.ok(await page.evaluate(() => {
    const c = document.querySelector('#game');
    const data = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
    const colors = new Set();
    for (let i = 0; i < data.length; i += 4 * 103) {
      if (data[i+3] !== 0) colors.add((data[i]<<16)|(data[i+1]<<8)|data[i+2]);
      if (colors.size >= 15) return true;
    }
    return false;
  }), 'Canvas 2D musí být skutečně vykreslený');
}

test('PC: načtení spritů, start, klávesnice, pauza a pravý klik na most', async () => {
  await withPage('desktop', {viewport:{width:1366,height:768}}, async page => {
    await start(page);
    // The textured terrain has actually been rendered; it is cached by kind/variant.
    assert.ok(await page.evaluate(() => TERRAIN_DETAIL_CACHE.size > 0 &&
      [...TERRAIN_DETAIL_CACHE.values()].every(c=>c.width===128&&c.height===64)));
    await page.screenshot({path:path.join(results,'desktop-start.png')});
    await page.keyboard.press('h');
    assert.match(await page.locator('#selInfo').textContent(), /Radnice/);
    await page.keyboard.press('Space');
    assert.equal(await page.evaluate(() => VB.G.paused), true);
    const pausedAt = await page.evaluate(() => VB.G.t);
    await page.waitForTimeout(150);
    assert.equal(await page.evaluate(() => VB.G.t), pausedAt);
    // Nastavíme kontrolovanou scénu, samotný rozkaz provede myš.
    const dest = await page.evaluate(() => {
      const soldier = VB.G.units.find(u => u.type === 'legionary');
      VB.G.selected = new Set([soldier.id]);
      centerOn(25.5,25.5);
      return worldToScreen(25.5,25.5);
    });
    await page.mouse.click(dest[0], dest[1], {button:'right'});
    const move = await page.evaluate(() => {
      const u = VB.G.units.find(u => VB.G.selected.has(u.id));
      return u.moveDest;
    });
    assert.deepEqual(move, {x:25.5,y:25.5});
    await page.keyboard.press('s');
    assert.equal(await page.evaluate(() => VB.G.units.find(u => VB.G.selected.has(u.id)).order), 'idle');
    await page.keyboard.press('Space');
    await page.waitForFunction(t => VB.G.t > t, pausedAt);
  });
});

test('Mobil: start, minimapa a kontextové klepnutí na opravu', async () => {
  await withPage('mobile-portrait', devices['Pixel 7'], async page => {
    await start(page, true);
    const minimap = page.locator('#minimap');
    assert.equal(await minimap.isVisible(), false);
    await page.locator('#mapToggle').tap();
    assert.equal(await minimap.isVisible(), true);
    await page.locator('#mapToggle').tap();
    assert.equal(await minimap.isVisible(), false);
    const coords = await page.evaluate(() => {
      VB.G.paused = true;
      const worker = VB.G.units.find(u => u.type === 'villager');
      const tc = VB.G.buildings.find(b => b.type === 'tc');
      tc.hp -= 300;
      VB.G.selected = new Set([worker.id]);
      centerOn(tc.x+1.5,tc.y+1.5);
      return worldToScreen(tc.x+1.5,tc.y+1.5);
    });
    await page.touchscreen.tap(coords[0],coords[1]);
    const task = await page.evaluate(() => {
      const worker = VB.G.units.find(u => u.type === 'villager');
      return {order:worker.order, target:VB.G.buildings.find(b=>b.id===worker.buildId)?.type};
    });
    assert.deepEqual(task, {order:'repair',target:'tc'});
    await page.touchscreen.tap(coords[0],coords[1]);
    assert.match(await page.locator('#selInfo').textContent(), /Radnice/);
  });
});

test('Mobil na šířku: startovací tlačítko je dosažitelné a hra se vykreslí', async () => {
  await withPage('mobile-landscape', {
    ...devices['Pixel 7'],
    viewport:{width:915,height:412},
    screen:{width:915,height:412}
  }, async page => {
    // tap() provádí skutečnou kontrolu viditelnosti a dosažitelnosti.
    await start(page,true);
    assert.equal(await page.locator('#minimap').isVisible(), true);
  });
});
