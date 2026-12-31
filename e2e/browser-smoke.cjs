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
  browser = await chromium.launch({ headless: true, executablePath: process.env.CHROMIUM_PATH });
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

// Optional visual review and live game frame cadence, independent of CI timing.
if (process.env.VB_ART) {
  test('Grafika obou frakcí, most a směry jednotek', async () => {
    await withPage('camp',{viewport:{width:1366,height:768}},async page=>{
      await start(page);
      await page.waitForFunction(()=>document.getElementById('toast').style.opacity==='0'&&getComputedStyle(document.getElementById('toast')).opacity==='0');
      await page.evaluate(()=>{
        G.paused = true;
        G.visible.fill(1);
        G.explored.fill(1);
        centerOn(25.5,26.5);
        G.cam.zoom = 1.65;
        draw();
      });
      await page.screenshot({path:path.join(results,'bridge.png')});
      const gallery=await page.evaluate(()=>{
        // Capture the same production draw code, including the three mirrored columns.
        ctx.fillStyle='#41492e';ctx.fillRect(0,0,W,H);
        const names=['cavalry_walk1','barbCavalry_attack','archer_attack','chief_idle','ram_attack','ballista_idle'];
        for(const [row,key] of names.entries()){
          for(let dir=0;dir<8;dir++){
            const size=row===2||row===3?134:143;
            const x=88+dir*170,y=108+row*126;
            groundShadow(x+4,y,35,12);
            drawSpriteDir(UNIT_SPRITES[key],{dir},x,y,size,row<2?.746:row<4?.794:.701);
          }
        }
        return canvas.toDataURL().split(',')[1];
      });
      await fs.writeFile(path.join(results,'directions.png'),Buffer.from(gallery,'base64'));
      await page.evaluate(()=>{
        const oldTime=G.t;
        G.t=185;
        draw();
        if(!TERRAIN_DETAIL_CACHE.has('winter:0'))throw Error('Chybí zimní terén');
        G.t=oldTime;
        centerOn(42,10);
        G.cam.zoom = 1;
        draw();
      });
    });
  });
  for (const [label,options] of [['desktop',{viewport:{width:1366,height:768}}],['pixel',devices['Pixel 7']]]) {
    test('Živá hra při 100 bodech populace – '+label,async()=>{
      await withPage('battle-'+label,options,async page=>{
        await start(page,label==='pixel');
        const counts = await page.evaluate(()=>{
          G.paused=true;
          for (const u of G.units) G.byIdMap.delete(u.id);
          G.units=[];
          G.autoGather=false;
          for(let i=0;i<13;i++) addBuilding('house','player',2+3*(i%7),46+3*Math.floor(i/7),true);
          const starts=[];
          for (let y=30;y<=40;y++) for (let x=10;x<25;x++) {
            if (!pointBlocked(x+.5,y+.5,'player',.44)) starts.push([x+.5,y+.5]);
          }
          if (starts.length<120) throw Error('Nedostatek volných polí');
          for (let i=0;i<120;i++) {
            const type = i<100 ? (i%3===0?'archer':'legionary') : (i%2?'gaul':'axeman');
            const unit = addUnit(type,i<100?'player':'enemy',...starts[i]);
            orderMove(unit,...starts[119-i],true);
          }
          centerOn(17,35);
          updateFog();
          G.paused=false;
          return [popUsed(),popCap(),G.units.length];
        });
        assert.deepEqual(counts,[100,100,120]);
        const metrics=await page.evaluate(async()=>{
          const times=[];
          for (let i=0;i<141;i++) {
            const now=await new Promise(requestAnimationFrame);
            if(i>=20) times.push(now);
          }
          const intervals=times.slice(1).map((t,i)=>t-times[i]).sort((a,b)=>a-b);
          return {fps:120000/(times[120]-times[0]),p95:intervals[113],alive:G.units.length};
        });
        console.log(label,metrics);
      });
    });
  }
}

test('Stromy a suroviny drží kotvu při změně měřítka i těžbě', async () => {
  await withPage('pine',{viewport:{width:1366,height:768},deviceScaleFactor:2},async page=>{
    await start(page);
    await page.keyboard.press('Space');
    const samples=await page.evaluate(()=>{
      const pine=G.nodes.find(n=>n.kind==='tree'&&n.tx===5&&n.ty===35);
      const nodes=[pine,...G.nodes.filter(n=>n!==pine&&['tree','berry','stone','gold'].includes(n.kind))];
      const seen=new Set(),result=[];
      const original=ctx.drawImage;
      let sprite;
      ctx.drawImage=function(image,x,y,w,h){
        if(image instanceof HTMLImageElement)sprite={name:image.src.split('/').pop(),y,h};
        original.apply(this,arguments);
      };
      for(const node of nodes){
        if(seen.size===6)break;
        centerOn(node.x,node.y);
        drawNode(node);
        if(seen.has(sprite.name))continue;
        seen.add(sprite.name);
        for(const zoom of [.72,1,1.9])for(const amt of node.kind==='tree'?[160,20]:[160]){
          G.cam.zoom=zoom;
          ctx.clearRect(0,0,W,H);
          drawNode({...node,amt});
          const [x,y]=worldToScreen(node.x,node.y);
          // Počátek modelu je na 79,44 % výšky. U smrku musí zem zakrýt kmen, ne jen stín.
          const dy=sprite.y+.7944*sprite.h-y;
          const alpha=ctx.getImageData(Math.floor(x*2),Math.floor(y*2),1,1).data[3];
          result.push({name:sprite.name,zoom,amt,dy,alpha});
        }
      }
      ctx.drawImage=original;
      centerOn(pine.x-.75,pine.y-.75);
      draw();
      return result;
    });
    assert.deepEqual([...new Set(samples.map(s=>s.name))].sort(),
      ['berries.png','gold.png','stone.png','tree_autumn.png','tree_oak.png','tree_pine.png']);
    for(const s of samples){
      assert.ok(Math.abs(s.dy)<.05,JSON.stringify(s));
      if(s.name==='tree_pine.png')assert.ok(s.alpha>=245,JSON.stringify(s));
    }
    await page.screenshot({path:path.join(results,'pine-detail.png'),clip:{x:548,y:211,width:488,height:284}});
  });
});

test('Výběrový rámeček na mostě odpovídá poloze nohou na vozovce', async () => {
  await withPage('bridge-selection',{viewport:{width:1366,height:768}},async page=>{
    await start(page);
    await page.keyboard.press('Space');
    const {x,y,id}=await page.evaluate(()=>{
      const u=G.units.find(u=>u.type==='legionary'&&u.side==='player');
      u.x=26;u.y=25.5;
      G.selected.clear();
      G.cam.zoom=1.5;
      centerOn(u.x,u.y);
      draw();
      const [x,y]=worldToScreen(u.x,u.y);
      return {x,y:y-bridgeDeckUp(u.y)*G.cam.zoom,id:u.id};
    });
    await page.mouse.move(x-10,y-9);
    await page.mouse.down();
    await page.mouse.move(x+10,y+9,{steps:4});
    await page.mouse.up();
    assert.ok(await page.evaluate(id=>G.selected.has(id),id));
  });
});
