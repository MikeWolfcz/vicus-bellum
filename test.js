// Headless testy herní logiky: node test.js
const fs=require('fs');
const html=fs.readFileSync(__dirname+'/index.html','utf8');
const script=html.match(/<script>([\s\S]*)<\/script>/)[1];
new Function(script); // syntaxe
eval(script);
const VB=globalThis.VB;
let fails=0;
const ok=(name,cond)=>{console.log((cond?'PASS ':'FAIL ')+name);if(!cond)fails++};
const sim=sec=>{for(let t=0;t<sec;t+=0.1)VB.step(0.1)};

let G=VB.newGame();
ok('start: 6 vesničanů, radnice, síň náčelníka',
  G.units.filter(u=>u.type==='villager').length===6 &&
  G.buildings.some(b=>b.type==='tc') && G.buildings.some(b=>b.type==='chiefHall'));
ok('nepřítel má Galy i Germány',
  G.units.some(u=>u.type==='gaul') && G.units.some(u=>u.type==='germanSpear') &&
  G.units.some(u=>u.type==='chief'));
ok('roster jednotek >= 18 typů',Object.keys(VB.UNITS).length>=18);

/* auto těžba bez rozkazů */
const woodA=G.res.wood,foodA=G.res.food;
sim(90);
ok('auto těžba: dřevo přibývá samo (+'+Math.round(G.res.wood-woodA)+')',G.res.wood>woodA+30);
ok('auto těžba: jídlo přibývá samo (+'+Math.round(G.res.food-foodA)+')',G.res.food>foodA+20);
/* postavení vedle suroviny = těžba */
const vNear=G.units.find(u=>u.type==='villager');
const stoneNode=G.nodes.find(n=>n.kind==='stone');
VB.orderMove(vNear,stoneNode.x+1,stoneNode.y,false);
ok('vesničan poslaný vedle kamene začne těžit',vNear.order==='gather');
G=VB.newGame();

/* těžba */
const villagers=G.units.filter(u=>u.type==='villager');
const trees=G.nodes.filter(n=>n.kind==='tree').sort((a,b)=>Math.hypot(a.x-10,a.y-41)-Math.hypot(b.x-10,b.y-41));
const berries=G.nodes.filter(n=>n.kind==='berry');
villagers.slice(0,3).forEach((v,i)=>VB.orderGather(v,trees[i]));
villagers.slice(3).forEach((v,i)=>VB.orderGather(v,berries[i%berries.length]));
const wood0=G.res.wood,food0=G.res.food;
sim(90);
ok('těžba dřeva funguje (+'+Math.round(G.res.wood-wood0)+')',G.res.wood>wood0+20);
ok('těžba jídla funguje (+'+Math.round(G.res.food-food0)+')',G.res.food>food0+20);

/* stavba a výroba */
G.res.wood+=500;G.res.food+=500;G.res.gold+=200;
const barracks=VB.placeBuilding('barracks',13,36);
ok('kasárna založena',!!barracks);
sim(40);
ok('kasárna dostavěna',barracks.built>=1);
const leg0=G.units.filter(u=>u.type==='legionary').length;
ok('výroba legionáře zařazena',VB.trainUnit(barracks,'legionary'));
sim(20);
ok('legionář vyroben',G.units.filter(u=>u.type==='legionary').length===leg0+1);

/* pohyb přes mapu */
const scout=G.units.find(u=>u.type==='cavalry');
VB.orderMove(scout,26,26,false);
sim(25);
ok('jezdec dojel přes mapu',Math.hypot(scout.x-26,scout.y-26)<2.5);

/* boj */
const leg=G.units.find(u=>u.type==='legionary');
const gaul=G.units.find(u=>u.type==='gaul');
leg.x=24;leg.y=26;gaul.x=27;gaul.y=26;gaul.guard=null;leg.hp=leg.maxHp;gaul.hp=gaul.maxHp;
VB.orderAttack(leg,gaul);
sim(30);
ok('legionář porazil galského válečníka',gaul.dead||gaul.hp<=0||!G.units.includes(gaul));

/* postup doby a zásilka */
G.res.food+=2000;G.res.gold+=1000;
ok('postup doby spuštěn',VB.advanceAge());
sim(35);
ok('doba OPPIDVM dosažena',G.age===1);
G.xp=120;
const units0=G.units.length;
ok('zásilka z Říma přijata',VB.takeShipment('legion')&&G.units.length===units0+4);

/* attack-move pokračuje po boji */
const am=G.units.find(u=>u.type==='legionary'&&!u.dead);
const prey=G.units.find(u=>u.type==='barbSlinger'&&!u.dead)||G.units.find(u=>u.side==='enemy'&&!u.dead);
am.x=24;am.y=24;am.hp=am.maxHp;prey.x=26;prey.y=24;prey.hp=5;prey.guard=null;
VB.orderMove(am,32,24,true);
sim(40);
ok('attack-move po boji pokračuje k cíli',am.x>29);

/* palisáda nedává XP (žádná nekonečná smyčka zásilek) */
G.res.wood+=500;const xp0=G.xp;
VB.placeBuilding('wall',20,44);
ok('palisáda bez XP',G.xp===xp0);

/* kolize: ovce ani lidé neprocházejí budovami */
const tcB=G.buildings.find(b=>b.type==='tc');
const sheepN=G.nodes.find(n=>n.kind==='sheep');
sheepN.x=tcB.x+1.5;sheepN.y=tcB.y+1.5;sheepN.homeX=sheepN.x;sheepN.homeY=sheepN.y;
const stuck=G.units.find(u=>u.side==='player'&&!u.dead);
stuck.x=tcB.x+1.5;stuck.y=tcB.y+1.5;stuck.order='idle';stuck.path=null;
sim(2);
const insideTC=e=>e.x>tcB.x&&e.x<tcB.x+tcB.w&&e.y>tcB.y&&e.y<tcB.y+tcB.h;
ok('ovce vytlačena z budovy',!insideTC(sheepN));
ok('jednotka vytlačena z budovy',!insideTC(stuck));

/* vlna a dlouhá simulace bez pádu */
VB.spawnWave();
ok('vlna barbarů vyrazila',G.wave>=1&&G.units.some(u=>u.side==='enemy'&&u.order==='attackMove'));
sim(420);
const finite=[G.res.food,G.res.wood,G.res.stone,G.res.gold].every(Number.isFinite)&&
  G.units.every(u=>Number.isFinite(u.x)&&Number.isFinite(u.y)&&Number.isFinite(u.hp));
ok('dlouhá simulace: žádné NaN, hra běží (t='+Math.round(G.t)+'s, jednotek '+G.units.length+')',finite);
console.log('STAV po simulaci: doba',VB.AGES[G.age].name,'vlna',G.wave,'zabito',G.kills,
  'ztráty',G.losses,'suroviny',JSON.stringify(Object.fromEntries(
  Object.entries(G.res).map(([k,v])=>[k,Math.round(v)]))));

/* ================= NOVÉ TESTY ================= */

/* 1. Řeka, kamenný most a brody */
G=VB.newGame();
let waterTile=null,bridgeTile=null,fordTiles=[];
for(let y=0;y<52;y++)for(let x=0;x<52;x++){
  const tv=G.terrain[y*52+x];
  if(tv===1&&!waterTile)waterTile={x,y};
  if(tv===3&&!bridgeTile)bridgeTile={x,y};
  if(tv===2)fordTiles.push({x,y});
}
ok('řeka obsahuje vodu, kamenný most i brody',!!waterTile && !!bridgeTile && fordTiles.length>=2);
G.explored.fill(1);
ok('na vodě nelze stavět',!VB.canPlaceAt('house',waterTile.x,waterTile.y).ok);
ok('na mostě nelze stavět',!VB.canPlaceAt('house',bridgeTile.x,bridgeTile.y).ok);
const pBridge=VB.findPath(20,25,31,25,false,'player');
ok('cesta přes hlavní kamenný most existuje',!!pBridge&&pBridge.length>0);
const pNorthFord=VB.findPath(8,14,16,12,false,'player');
ok('cesta přes severní brod existuje',!!pNorthFord&&pNorthFord.length>0);
const pSouthFord=VB.findPath(34,39,42,37,false,'player');
ok('cesta přes jižní brod existuje',!!pSouthFord&&pSouthFord.length>0);
ok('cesta přes řeku nevede vodou',pBridge.every(p=>!VB.isWater(p.x,p.y)));

/* 2. A* k 3x3 budově */
const tc3=G.buildings.find(b=>b.type==='tc');
const pTC=VB.findPath(tc3.x-2,tc3.y+1,tc3.x+1.5,tc3.y+1.5,tc3,'player');
ok('A* najde cestu ke kraji 3x3 radnice',!!pTC&&pTC.length>0);
const hall3=G.buildings.find(b=>b.type==='chiefHall');
const siegeLeg=G.units.find(u=>u.type==='legionary');
siegeLeg.x=hall3.x-1.5;siegeLeg.y=hall3.y+1.5;siegeLeg.hp=siegeLeg.maxHp;
G.units.filter(u=>u.side==='enemy').forEach(u=>{u.dead=true;G.byIdMap.delete(u.id)});
G.units=G.units.filter(u=>!u.dead);
G.buildings.filter(b=>b.side==='enemy'&&b.type!=='chiefHall').forEach(b=>{b.dead=true;G.byIdMap.delete(b.id)});
G.buildings=G.buildings.filter(b=>!b.dead);
const hallHp0=hall3.hp;
VB.orderAttack(siegeLeg,hall3);
sim(10);
ok('legionář dojde a poškodí 3x3 náčelníkovu síň',hall3.hp<hallHp0);

/* 3. Suroviny: commandSelected, vyčerpaný uzel, ovce, ochrana před praním surovin */
G=VB.newGame();
const w0=G.units.find(u=>u.type==='villager');
const tree0=G.nodes.find(n=>n.kind==='tree');
const gold0=G.nodes.find(n=>n.kind==='gold');
ok('isNode správně pozná surovinu',VB.isNode(tree0)&&!VB.isNode(w0));
G.selected=new Set([w0.id]);
VB.commandSelected(tree0.x,tree0.y,tree0);
ok('commandSelected pošle vesničana těžit strom',w0.order==='gather'&&w0.nodeId===tree0.id);
w0.carry='wood';w0.carryAmt=8;
VB.orderGather(w0,gold0);
ok('přepnutí na zlato vynuluje nesené dřevo',w0.carryAmt===0&&w0.carry===null);
/* vyčerpaný uzel -> přepnutí na jiný stejné suroviny */
const treeA=G.nodes.filter(n=>n.kind==='tree')[0];
const treeB=G.nodes.filter(n=>n.kind==='tree'&&n.id!==treeA.id).sort((a,b)=>Math.hypot(a.x-treeA.x,a.y-treeA.y)-Math.hypot(b.x-treeA.x,b.y-treeA.y))[0];
w0.x=treeA.x-1;w0.y=treeA.y;
VB.orderGather(w0,treeA);
treeA.amt=0;
sim(1);
ok('po vyčerpání stromu vesničan přejde na další strom',w0.order==='gather'&&w0.nodeId!==treeA.id&&!!treeB);
/* autoGather umí ovce jako zdroj jídla */
G=VB.newGame();
G.nodes=G.nodes.filter(n=>n.kind!=='berry');
const wFood=G.units.find(u=>u.type==='villager');
G.res.food=0;G.res.wood=500;G.res.stone=500;G.res.gold=500;
ok('autoGather zvolí ovci jako zdroj jídla',VB.autoGather(wFood)&&wFood.gatherKind==='sheep');

/* 4. Nedostavěné pole: stavba -> automatické farmaření; pole je průchozí */
G=VB.newGame();
G.res.wood+=500;
const farm=VB.placeBuilding('farm',13,38);
const wf=G.units.find(u=>u.type==='villager');
wf.x=farm.x-1;wf.y=farm.y+1;
G.selected=new Set([wf.id]);
VB.commandSelected(farm.x+1,farm.y+1,farm);
ok('pravý klik na nedostavěné pole dá rozkaz stavět',wf.order==='build'&&wf.buildId===farm.id);
sim(14);
ok('po dostavění pole začne vesničan farmařit',farm.built>=1&&G.units.some(u=>u.order==='farm'&&u.buildId===farm.id));
sim(11);
ok('farmář odevzdává nebo dál sklízí obilí z pole',G.units.some(u=>(u.order==='farm'||u.order==='return')&&u.buildId===farm.id));
const pFarm=VB.findPath(farm.x-1,farm.y+1,farm.x+3,farm.y+1,false,'player');
ok('pole je průchozí pro jednotky',!!pFarm&&pFarm.some(p=>p.x>=farm.x&&p.x<farm.x+farm.w&&p.y>=farm.y&&p.y<farm.y+farm.h));

/* 5. Oprava budovy */
const tcRep=G.buildings.find(b=>b.type==='tc');
tcRep.hp=tcRep.maxHp-300;
const hpBeforeRep=tcRep.hp;
const wr=G.units.find(u=>u.type==='villager'&&u.id!==wf.id);
wr.x=tcRep.x-1;wr.y=tcRep.y+1;
VB.orderRepair(wr,tcRep);
sim(12);
ok('oprava zvýší HP poškozené budovy',tcRep.hp>hpBeforeRep+100);

/* 6. Zrušení fronty výroby vrátí suroviny a populaci */
G=VB.newGame();
G.res.food=300;G.res.wood=300;
const tcQ=G.buildings.find(b=>b.type==='tc');
const foodQ0=G.res.food,popQ0=VB.popUsed();
VB.trainUnit(tcQ,'villager');
ok('výroba odečte jídlo a zabere pop',G.res.food===foodQ0-50&&VB.popUsed()===popQ0+1);
ok('cancelQueue vrátí jídlo i pop',VB.cancelQueue(tcQ)&&G.res.food===foodQ0&&VB.popUsed()===popQ0);

/* Pevný limit populace hráče. */
{
  G=VB.newGame();
  ok('startovní kapacita zůstává 22; nepřítel se nepočítá',VB.popCap()===22&&VB.popUsed()===10);
  const tc=G.buildings.find(b=>b.type==='tc');
  const house=G.buildings.find(b=>b.type==='house');
  const worker=G.units.find(u=>u.type==='villager');
  for(let i=0;i<20;i++)G.buildings.push({...house,id:90000+i});
  ok('ani nadbytek postavených domů nezvýší strop přes 100',VB.popCap()===100);
  for(let i=0;i<89;i++)G.units.push({...worker,id:91000+i});
  // Zásilka se čtyřmi legionáři nesmí limit překročit.
  G.xp=200;
  ok('zásilka vojsk je zablokována při 99/100 bez ztráty přízně Říma',
    !VB.takeShipment('legion')&&G.xp===200&&VB.popUsed()===99);
  G.res.food=500;
  ok('poslední volný bod lze přidělit do fronty výroby',VB.trainUnit(tc,'villager')&&VB.popUsed()===100);
  const food=G.res.food;
  ok('výroba nad 100 je zablokována a nebere suroviny',
    !VB.trainUnit(tc,'villager')&&G.res.food===food&&VB.popUsed()===100);
  ok('zásilka bez populační ceny je povolena i na stropu',VB.takeShipment('supplies')&&VB.popUsed()===100);
  G.buildings.filter(b=>b.id>=90000).forEach(b=>b.dead=true);
  ok('po zničení domů se kapacita vrátí na původní hodnotu',VB.popCap()===22);
}

/* 7. Kamenné hradby a brány v době MVNICIPIVM */
G=VB.newGame();
G.age=2;G.res.stone=500;G.res.gold=300;
const sGate=VB.placeBuilding('stoneGate',13,38);
const sWall=VB.placeBuilding('stoneWall',14,38);
ok('kamenná hradba a brána založeny v době MVNICIPIVM',!!sGate&&!!sWall);
sGate.built=1;sGate.hp=sGate.maxHp;sWall.built=1;sWall.hp=sWall.maxHp;
const pPlayerGate=VB.findPath(13.5,36.5,13.5,40.5,false,'player');
const pEnemyGate=VB.findPath(13.5,36.5,13.5,40.5,false,'enemy');
ok('hráč projde kamennou bránou přímo',!!pPlayerGate&&pPlayerGate.some(p=>Math.floor(p.x)===13&&Math.floor(p.y)===38));
ok('nepřítel je kamennou bránou blokován',!pEnemyGate||!pEnemyGate.some(p=>Math.floor(p.x)===13&&Math.floor(p.y)===38));
const swHp0=sWall.maxHp;
VB.researchTech('masonry');
ok('kamenné zdivo navýší HP kamenné hradby o 40 %',Math.abs(sWall.maxHp-swHp0*1.4)<1);

/* 8. Breach AI: vlna probourá uzavřenou hradbu */
G=VB.newGame();
const tcW=G.buildings.find(b=>b.type==='tc');
for(let x=tcW.x-2;x<=tcW.x+tcW.w+1;x++){
  for(let y=tcW.y-2;y<=tcW.y+tcW.h+1;y++){
    if(x===tcW.x-2||x===tcW.x+tcW.w+1||y===tcW.y-2||y===tcW.y+tcW.h+1){
      const wb={id:9000+x*100+y,kind:'building',type:'wall',side:'player',x,y,w:1,h:1,hp:120,maxHp:480,built:1,queue:[],cool:0,rally:null,dead:false,ageUp:0};
      G.buildings.push(wb);G.byIdMap.set(wb.id,wb);
    }
  }
}
const wallCount0=G.buildings.filter(b=>b.side==='player'&&b.type==='wall').length;
const breacher={id:88881,kind:'unit',type:'axeman',side:'enemy',x:tcW.x-4,y:tcW.y+1.5,hp:95,maxHp:95,
  path:null,order:'idle',target:null,nodeId:null,gatherKind:null,gatherPos:null,carry:null,carryAmt:0,cool:0,attackAnimT:0,fleeCool:0,repathT:0,stuckT:0,lastX:0,lastY:0,harvestT:0,buildId:null,guard:null,face:1,anim:0,dead:false,attackMove:null,breaching:false,home:null,idleT:0};
G.units.push(breacher);G.byIdMap.set(breacher.id,breacher);
VB.orderMove(breacher,tcW.x+1.5,tcW.y+1.5,true);
sim(20);
const wallCount1=G.buildings.filter(b=>b.side==='player'&&b.type==='wall').length;
ok('breach AI probourá nepřátelskou hradbu',wallCount1<wallCount0);

/* 9. Augur léčí v idle i během attack-move */
G=VB.newGame();
const hurtAlly=G.units.find(u=>u.type==='legionary');
hurtAlly.x=25;hurtAlly.y=25;hurtAlly.hp=30;
const aug={id:88882,kind:'unit',type:'augur',side:'player',x:23,y:25,hp:60,maxHp:60,
  path:null,order:'idle',target:null,nodeId:null,gatherKind:null,gatherPos:null,carry:null,carryAmt:0,cool:0,attackAnimT:0,fleeCool:0,repathT:0,stuckT:0,lastX:23,lastY:25,harvestT:0,buildId:null,guard:null,face:1,anim:0,dead:false,attackMove:null,breaching:false,home:null,idleT:0};
G.units.push(aug);G.byIdMap.set(aug.id,aug);
sim(4);
ok('augur léčí zraněného spojence v idle',hurtAlly.hp>45);
hurtAlly.hp=30;
VB.orderMove(aug,28,25,true);
sim(4);
ok('augur léčí zraněného spojence při attack-move',hurtAlly.hp>45);

/* 10. Protisystém a priorita beranidla na budovy */
G=VB.newGame();
const makeTmp=(t,s,x,y)=>({id:70000+Math.floor(Math.random()*9999),kind:'unit',type:t,side:s,x,y,hp:VB.UNITS[t].hp,maxHp:VB.UNITS[t].hp,
  path:null,order:'idle',target:null,nodeId:null,gatherKind:null,gatherPos:null,carry:null,carryAmt:0,cool:0,attackAnimT:0,fleeCool:0,repathT:0,stuckT:0,lastX:x,lastY:y,harvestT:0,buildId:null,guard:null,face:1,anim:0,dead:false,attackMove:null,breaching:false,home:null,idleT:0});
const tLeg=makeTmp('legionary','player',20,20),tSpear=makeTmp('germanSpear','enemy',21,20),tCav=makeTmp('barbCavalry','enemy',21,20),tPSpear=makeTmp('spearman','player',20,20),tSling=makeTmp('slinger','player',20,20),tArch=makeTmp('barbArcher','enemy',21,20);
ok('legionář má bonus proti kopiníkovi',VB.damageOf(tLeg,tSpear)>VB.UNITS.legionary.dmg);
ok('kopiník má výrazný bonus proti jízdě',VB.damageOf(tPSpear,tCav)>=VB.UNITS.spearman.dmg*2.5);
ok('prakovník má bonus proti lučištníkovi',VB.damageOf(tSling,tArch)>VB.UNITS.slinger.dmg*1.5);
const tRam=makeTmp('ram','player',39,14);
G.units.push(tRam);G.byIdMap.set(tRam.id,tRam);
const eTower=G.buildings.find(b=>b.type==='barbTower');
const eTowerHp0=eTower.hp;
VB.orderMove(tRam,45,14,true);
sim(8);
ok('beranidlo při attack-move útočí na budovu',eTower.hp<eTowerHp0);

/* 11. Balance: pasivní kolonie prohraje, připravená římská armáda vyhraje */
G=VB.newGame();
for(let t=0;t<1080&&!G.over;t+=0.1)VB.step(0.1);
ok('balance: nebráněná kolonie může prohrát (t='+Math.round(G.t)+'s, vlna '+G.wave+')',G.over==='lose');

G=VB.newGame();
G.age=2;G.techs={weapons:true,armor:true,masonry:true};
for(const[type,cnt]of[['legionary',10],['archer',6],['ram',2],['augur',2]]){
  for(let i=0;i<cnt;i++){
    const u=makeTmp(type,'player',24+(i%5)*.7,24+Math.floor(i/5)*.7);
    G.units.push(u);G.byIdMap.set(u.id,u);
  }
}
VB.armyAttack();
for(let t=0;t<240&&!G.over;t+=0.1)VB.step(0.1);
ok('balance: římská armáda doby MVNICIPIVM dokáže vyhrát (t='+Math.round(G.t)+'s)',G.over==='win');

/* 12. Kolo 2: orientace budov w×h a hitTest včetně střechy */
G=VB.newGame();
G.explored.fill(1);G.res.wood+=1000;
G.units=[];G.byIdMap.clear();G.buildings.forEach(b=>G.byIdMap.set(b.id,b));
const manifestOk=Object.entries(VB.SPRITE_MANIFEST).every(([k,v])=>VB.BUILDINGS[k]&&VB.BUILDINGS[k].w===v.w&&VB.BUILDINGS[k].h===v.h);
ok('SPRITE_MANIFEST rozměry w×h odpovídají BUILDINGS',manifestOk);
const bar2=VB.placeBuilding('barracks',20,30);
const rng2=VB.placeBuilding('range',25,30);
ok('kasárna a střelnice mají půdorys 2×3',!!bar2&&bar2.w===2&&bar2.h===3&&!!rng2&&rng2.w===2&&rng2.h===3&&VB.BUILDINGS.stable.w===2&&VB.BUILDINGS.stable.h===3);
const cornerHits=(b)=>{
  const pts=[[b.x+.1,b.y+.1],[b.x+b.w-.1,b.y+.1],[b.x+b.w-.1,b.y+b.h-.1],[b.x+.1,b.y+b.h-.1],[b.x+b.w/2,b.y+b.h/2]];
  return pts.every(([px,py])=>VB.hitTest(px,py)===b);
};
ok('hitTest zasáhne všechny 4 rohy i střed kasáren',cornerHits(bar2));
ok('hitTest zasáhne všechny 4 rohy i střed střelnice',cornerHits(rng2));
ok('hitTest zasáhne střechu nad půdorysem kasáren',VB.hitTest(bar2.x+bar2.w/2-1.1,bar2.y+bar2.h/2-1.1)===bar2);
ok('hitTest zasáhne střechu nad půdorysem střelnice',VB.hitTest(rng2.x+rng2.w/2-1.1,rng2.y+rng2.h/2-1.1)===rng2);
ok('hitTest nezasáhne místo mimo budovu',VB.hitTest(bar2.x-2.5,bar2.y+bar2.h+1.5)===null);
/* přední budova má přednost před zadní při překryvu střechy */
G.age=1;G.res.stone+=200;
const backB=VB.placeBuilding('house',18,32);
const frontB=VB.placeBuilding('tower',20,34);
ok('při překryvu střechy vyhrává přední budova',!!backB&&!!frontB&&VB.hitTest(backB.x+1.2,backB.y+1.2)===frontB);

/* 13. Kolo 2/3: římský kamenný most — výška, hloubkové řazení a návaznost cesty */
G=VB.newGame();
ok('bridgeLift je 0 mimo most',VB.bridgeLift(10,41)===0&&VB.bridgeLift(40,10)===0);
const midLift=VB.bridgeLift(26.0,25.5);
const rampLiftS=VB.bridgeLift(26.0,27.5);
const rampLiftN=VB.bridgeLift(26.0,23.5);
ok('bridgeLift roste na obou nájezdech a vrcholí nad oblouky ('+Math.round(midLift)+' px)',
  rampLiftS>0&&rampLiftN>0&&rampLiftS<midLift&&rampLiftN<midLift&&midLift>16);
const unitDepth=26.0+25.5;
ok('jednotka na mostě se hloubkově řadí mezi oba parapety',
  (VB.BRIDGE.x0-0.05+25.5)<unitDepth&&unitDepth<(VB.BRIDGE.x1+0.05+25.5));
ok('cesta plynule navazuje na oba nájezdy mostu',
  VB.isPath(25,28)&&VB.isPath(26,28)&&VB.isPath(25,22)&&VB.isPath(26,22));

/* 13b. Kolo 3: uzavřený barbarský tábor, brána, breach AI, sousedství hradeb */
G=VB.newGame();
const campGates=G.buildings.filter(b=>b.side==='enemy'&&b.type==='gate');
ok('nepřátelský tábor má palisádu kolem dokola a bránu',
  campGates.length===2&&G.buildings.filter(b=>b.side==='enemy'&&b.type==='wall').length>=48);
const pPlayerIntoCamp=VB.findPath(41.5,19.5,42.5,8.5,false,'player',false);
const pEnemyOutCamp=VB.findPath(42.5,10.5,41.5,19.5,false,'enemy',false);
ok('hráč nemá volnou cestu do tábora bez boje s hradbou/bránou',pPlayerIntoCamp===null);
ok('barbaři projdou vlastní bránou z tábora ven',!!pEnemyOutCamp&&pEnemyOutCamp.length>0);
/* attack-move hráče do tábora narazí na hradbu/bránu a musí ji prorazit */
const wallHpSum=()=>G.buildings.filter(b=>b.side==='enemy'&&(b.type==='wall'||b.type==='gate')&&!b.dead).reduce((s,b)=>s+b.hp,0);
const campWalls0=wallHpSum();
const campCount0=G.buildings.filter(b=>b.side==='enemy'&&(b.type==='wall'||b.type==='gate')&&!b.dead).length;
G.units.filter(u=>u.side==='enemy').forEach(u=>{u.dead=true;G.byIdMap.delete(u.id)});
G.units=G.units.filter(u=>!u.dead);
G.buildings.filter(b=>b.side==='enemy'&&b.type==='barbTower').forEach(b=>{b.dead=true;G.byIdMap.delete(b.id)});
const breachLeg=makeTmp('legionary','player',41.5,18.5);
breachLeg.hp=400;breachLeg.maxHp=400;
G.units.push(breachLeg);G.byIdMap.set(breachLeg.id,breachLeg);
VB.orderMove(breachLeg,42.5,10.5,true);
sim(8);
ok('hráčova jednotka při attack-move musí bojovat s hradbou/bránou tábora',wallHpSum()<campWalls0&&breachLeg.y>15);
sim(60);
ok('hráčova jednotka po proražení hradby/brány projde do tábora',
  G.buildings.filter(b=>b.side==='enemy'&&(b.type==='wall'||b.type==='gate')&&!b.dead).length<campCount0&&breachLeg.y<15);
/* barbarská vlna se z tábora dostane ven */
G=VB.newGame();
VB.spawnWave();
sim(18);
const exitedWave=G.units.filter(u=>u.side==='enemy'&&u.order==='attackMove'&&u.y>16);
ok('barbarská vlna se z uzavřeného tábora dostane ven ('+exitedWave.length+')',exitedWave.length>=3);
/* wallNeighbors správně pozná rovný úsek X/Y, roh, konec, T i křížení */
G=VB.newGame();
G.buildings=[];G.byIdMap.clear();
const mkW=(x,y)=>{const b={id:9500+x*100+y,kind:'building',type:'wall',side:'player',x,y,w:1,h:1,hp:480,maxHp:480,built:1,queue:[],cool:0,rally:null,dead:false,ageUp:0};G.buildings.push(b);G.byIdMap.set(b.id,b);return b};
const wCross=mkW(10,10);mkW(10,9);mkW(11,10);mkW(10,11);mkW(9,10);
const wCorner=mkW(20,20);mkW(21,20);mkW(20,21);
const wLineX=mkW(22,20);
const wEnd=mkW(20,22);
const wLineY=mkW(20,21);
const wT=mkW(30,30);mkW(29,30);mkW(31,30);mkW(30,31);
ok('wallNeighbors rozpozná křížení, roh, rovné úseky, konec i T',
  VB.wallNeighbors(wCross).mask===15&&
  VB.wallNeighbors(wCorner).mask===6&&
  VB.wallNeighbors(wLineX).W&&!VB.wallNeighbors(wLineX).N&&!VB.wallNeighbors(wLineX).S&&
  VB.wallNeighbors(wEnd).N&&!VB.wallNeighbors(wEnd).S&&!VB.wallNeighbors(wEnd).E&&!VB.wallNeighbors(wEnd).W&&
  VB.wallNeighbors(wLineY).N&&VB.wallNeighbors(wLineY).S&&
  VB.wallNeighbors(wT).mask===14);

/* 13c. Kolo 3: suroviny mimo cestu, most, brody a vodu */
G=VB.newGame();
const nodesOnPath=G.nodes.filter(n=>n.kind!=='sheep'&&(VB.isPath(n.tx,n.ty)||VB.isBridge(n.tx,n.ty)||VB.isWater(n.tx,n.ty)));
const treesAdjPath=G.nodes.filter(n=>n.kind==='tree'&&VB.nearPath(n.tx,n.ty));
const startTrees=G.nodes.filter(n=>n.kind==='tree'&&Math.hypot(n.x-10,n.y-41)<12);
ok('žádný uzel suroviny neleží na cestě, mostě, brodu ani vodě',nodesOnPath.length===0);
ok('žádný strom nestojí těsně vedle cesty a u startu je dost dřeva ('+startTrees.length+')',
  treesAdjPath.length===0&&startTrees.length>=15);

/* 14. Kolo 2: boj víc jednotek proti jednomu cíli (obklíčení + střelci) */
const runCombatTest=(nLeg,nArch)=>{
  G=VB.newGame();
  G.units=[];G.nodes=[];G.projectiles=[];G.byIdMap.clear();
  G.buildings.forEach(b=>G.byIdMap.set(b.id,b));
  const target=makeTmp('chief','enemy',20.5,33.5);
  target.hp=2000;target.maxHp=2000;target.cool=999;target.guard=null;
  G.units.push(target);G.byIdMap.set(target.id,target);
  const melee=[];
  for(let i=0;i<nLeg;i++){
    const u=makeTmp('legionary','player',16.5,32.5+i*.7);
    u.hp=500;u.maxHp=500;u.cool=0;
    G.units.push(u);G.byIdMap.set(u.id,u);
    VB.orderAttack(u,target);melee.push(u);
  }
  const ranged=[];
  for(let i=0;i<nArch;i++){
    const u=makeTmp('archer','player',15.0,32.8+i*.9);
    u.hp=500;u.maxHp=500;u.cool=0;
    G.units.push(u);G.byIdMap.set(u.id,u);
    VB.orderAttack(u,target);ranged.push(u);
  }
  let sawProj=false;
  for(let t=0;t<9;t+=0.1){VB.step(0.1);if(G.projectiles.length)sawProj=true}
  const inMelee=melee.filter(u=>Math.hypot(u.x-target.x,u.y-target.y)<1.35).length;
  return{dmg:2000-target.hp,inMelee,sawProj};
};
const c1=runCombatTest(1,0);
const c5=runCombatTest(3,2);
ok('3 legionáři + 2 lučištníci obklíčí cíl a působí >2,5× více škody ('+Math.round(c5.dmg)+' vs '+Math.round(c1.dmg)+')',
  c5.inMelee===3&&c5.sawProj&&c5.dmg>c1.dmg*2.5);

/* 15. Kolo 2: lokální vyhýbání (protisměrné skupiny přes most) a shluk 10 jednotek */
G=VB.newGame();
G.units=[];G.nodes=[];G.byIdMap.clear();
G.buildings.forEach(b=>G.byIdMap.set(b.id,b));
const grpA=[],grpB=[];
for(let i=0;i<4;i++){
  const a=makeTmp('legionary','player',22.2+(i%2)*.7,27.0+Math.floor(i/2)*.7);
  G.units.push(a);G.byIdMap.set(a.id,a);VB.orderMove(a,29.0,22.0,false);grpA.push(a);
  const b=makeTmp('spearman','player',28.6+(i%2)*.7,22.0+Math.floor(i/2)*.7);
  G.units.push(b);G.byIdMap.set(b.id,b);VB.orderMove(b,22.2,27.2,false);grpB.push(b);
}
let fellInWater=false;
for(let t=0;t<35;t+=0.1){
  VB.step(0.1);
  if([...grpA,...grpB].some(u=>VB.isWater(u.x,u.y)))fellInWater=true;
}
const arrivedA=grpA.every(u=>Math.hypot(u.x-29.0,u.y-22.0)<4.0);
const arrivedB=grpB.every(u=>Math.hypot(u.x-22.2,u.y-27.2)<4.0);
ok('dvě protisměrné skupiny přes most se minou a dorazí',!fellInWater&&arrivedA&&arrivedB);

G=VB.newGame();
G.units=[];G.nodes=[];G.byIdMap.clear();
G.buildings.forEach(b=>G.byIdMap.set(b.id,b));
const crowd=[];
for(let i=0;i<10;i++){
  const u=makeTmp('legionary','player',16+(i%5)*.8,30+Math.floor(i/5)*.8);
  G.units.push(u);G.byIdMap.set(u.id,u);VB.orderMove(u,20.5,35.5,false);crowd.push(u);
}
sim(22);
const crowdOk=crowd.every(u=>u.order==='idle'&&Math.hypot(u.x-20.5,u.y-35.5)<3.8&&!VB.isWater(u.x,u.y));
ok('10 jednotek na jeden bod se rozprostře a nezasekne',crowdOk);

/* 16. Kolo 2: 8 směrů postav a zvířat + 5snímkové pruhy PNG */
ok('vecToDir8 mapuje všech 8 směrů světa',
  VB.vecToDir8(1,1)===0&&VB.vecToDir8(1,0)===1&&VB.vecToDir8(1,-1)===2&&VB.vecToDir8(0,-1)===3&&
  VB.vecToDir8(-1,-1)===4&&VB.vecToDir8(-1,0)===5&&VB.vecToDir8(-1,1)===6&&VB.vecToDir8(0,1)===7);
G=VB.newGame();
G.units=[];G.nodes=[];G.byIdMap.clear();
G.buildings.forEach(b=>G.byIdMap.set(b.id,b));
const du=makeTmp('legionary','player',20,33);du.dir=0;
G.units.push(du);G.byIdMap.set(du.id,du);
VB.orderMove(du,24,29,false); /* východ (dx=+4,dy=-4 -> dir=2) */
sim(4);
const dirEast=du.dir;
sim(3);
const dirKept=du.dir;
const en=makeTmp('gaul','enemy',du.x-2,du.y-2);en.cool=999;en.hp=500;en.maxHp=500;
G.units.push(en);G.byIdMap.set(en.id,en);
VB.orderAttack(du,en);sim(0.3);
ok('jednotka mění směr při pohybu, drží ho při stání a otáčí se k cíli útoku',dirEast===2&&dirKept===2&&du.dir===4);
const pngSize=p=>{const b=fs.readFileSync(p);return[b.readUInt32BE(16),b.readUInt32BE(20)]};
const dirFiles=[];
for(const t of Object.keys(VB.UNITS)){
  const frames=['idle','attack'];
  if(VB.UNITS[t].cls!=='siege')frames.push('walk1','walk2');
  if(t==='villager')frames.push('gather');
  for(const f of frames)dirFiles.push('assets/units/'+t+'_'+f+'.png');
}
for(const a of['sheep_idle','sheep_graze','sheep_walk','deer_idle','deer_graze','boar'])
  dirFiles.push('assets/nature/'+a+'.png');
const badStrips=dirFiles.filter(f=>{
  const fp=__dirname+'/'+f;
  if(!fs.existsSync(fp))return true;
  const[w,h]=pngSize(fp);
  return w!==h*5;
});
ok('všech '+dirFiles.length+' směrových PNG má formát 5:1 pruhu',badStrips.length===0);


/* Regrese: příkazy, zdivo a obsazená pole */
{
  G=VB.newGame();G.autoGather=false;
  const soldier=G.units.find(u=>u.type==='legionary');
  G.selected=new Set([soldier.id]);
  VB.commandSelected(25.5,25.5,null);
  ok('příkaz na most zachová přesný průchozí cíl',soldier.moveDest.x===25.5&&soldier.moveDest.y===25.5);
  const fordIndex=G.terrain.findIndex(t=>t===2);
  const fx=fordIndex%52+.5,fy=Math.floor(fordIndex/52)+.5;
  VB.commandSelected(fx,fy,null);
  ok('příkaz na brod zachová průchozí cíl',soldier.moveDest.x===fx&&soldier.moveDest.y===fy);
  VB.armyDefend();
  ok('obrana přiřadí vojákovi stanoviště',!!soldier.guard);
  VB.orderMove(soldier,16,34,false);
  ok('nový rozkaz ruší dřívější obranné stanoviště',soldier.guard===null);
  VB.armyDefend();
  const foe=G.units.find(u=>u.side==='enemy');
  VB.orderAttack(soldier,foe);
  ok('přímý útok ruší dřívější obranné stanoviště',soldier.guard===null);
}
{
  G=VB.newGame();G.autoGather=false;G.age=2;G.res.stone=500;G.res.gold=300;
  VB.researchTech('masonry');
  const wall=VB.placeBuilding('stoneWall',14,38);
  const builder=G.units.find(u=>u.buildId===wall.id);
  builder.x=wall.x-.8;builder.y=wall.y+.5;
  sim(15);
  ok('nová hradba po výzkumu zdiva má po dokončení plné HP',wall.built===1&&Math.abs(wall.hp-1540)<.01);
}
{
  G=VB.newGame();G.autoGather=false;G.res.wood=500;
  const field=VB.placeBuilding('farm',13,38);field.built=1;field.hp=field.maxHp;
  const farmer=G.units.find(u=>u.buildId===field.id);
  farmer.order='return';farmer.carry='food';farmer.carryAmt=10;
  const second=G.units.find(u=>u.type==='villager'&&u!==farmer);
  G.selected=new Set([second.id]);
  VB.commandSelected(field.x+1,field.y+1,field);
  ok('pole zůstává obsazené i při odevzdávání obilí',second.buildId!==field.id);
  // Automatická těžba nesmí přidělit stejné pole dalšímu vesničanovi.
  second.order='idle';second.buildId=null;
  G.res={food:0,wood:1000,stone:1000,gold:1000};
  VB.autoGather(second);
  ok('auto těžba respektuje vracejícího se farmáře',second.buildId!==field.id);
  farmer.order='idle';farmer.buildId=null;
  G.selected=new Set([second.id]);
  VB.commandSelected(field.x+1,field.y+1,field);
  ok('po opuštění pole jej lze přidělit dalšímu vesničanovi',second.order==='farm'&&second.buildId===field.id);
}

/* Mlha: nezávislý referenční výpočet včetně překryvu a krajů mapy. */
{
  G=VB.newGame();G.autoGather=false;G.visible.fill(0);G.explored.fill(0);
  const own=G.units.filter(u=>u.side==='player');
  own[0].x=.6;own[0].y=.6;own[1].x=.7;own[1].y=1.5;
  own[2].x=50.9;own[2].y=50.9;
  G.fogTimer=0;VB.step(.01);
  const sources=[
    ...G.units.filter(u=>u.side==='player'&&!u.dead).map(u=>[u.x,u.y,VB.UNITS[u.type].cls==='cavalry'?8:6.5]),
    ...G.buildings.filter(b=>b.side==='player'&&!b.dead).map(b=>[b.x+b.w/2,b.y+b.h/2,b.type==='tower'?9:7])
  ];
  const expected=Array.from({length:52*52},(_,i)=>sources.some(([x,y,r])=>
    Math.hypot(i%52+.5-x,Math.floor(i/52)+.5-y)<=r)?1:0);
  ok('viditelnost v překryvu kruhů a na hranách mapy odpovídá referenci',
    expected.every((v,i)=>G.visible[i]===v&&G.explored[i]===v));
}

/* DOM smoke test: initUI + klik na Do boje (chytá chyby jen v prohlížeči) */
{
  const vm=require('vm');
  const ctxP=new Proxy({canvas:{width:800,height:600}},{get(t,p){
    if(p in t)return t[p];
    if(p==='measureText')return()=>({width:10});
    if(p==='createLinearGradient'||p==='createRadialGradient')return()=>({addColorStop(){}});
    return ()=>{};},set(t,p,v){t[p]=v;return true}});
  const mkEl=id=>({id,children:[],style:{},dataset:{},textContent:'',handlers:{},
    get innerHTML(){return this._html||''},set innerHTML(value){this._html=value;this.children=[]},
    classList:{add(){},remove(){},toggle(){},contains:()=>false},
    addEventListener(type,fn){this.handlers[type]=fn},setPointerCapture(){},appendChild(c){this.children.push(c);return c},
    querySelector:()=>mkEl('q'),querySelectorAll:()=>[],
    getBoundingClientRect:()=>({left:0,top:0,width:800,height:600}),
    getContext:()=>ctxP,scrollTop:0,scrollHeight:100});
  const els={};
  const sandbox={console,setTimeout,clearTimeout,
    document:{getElementById:id=>els[id]||(els[id]=mkEl(id)),createElement:mkEl,
      querySelector:()=>mkEl('q'),querySelectorAll:()=>[],addEventListener(){},body:mkEl('body')},
    window:{innerWidth:1280,innerHeight:800,devicePixelRatio:1,handlers:{},addEventListener(type,fn){this.handlers[type]=fn},
      matchMedia:()=>({matches:false,addEventListener(){}})},
    navigator:{userAgent:'node',maxTouchPoints:0},
    Image:class{set src(v){}},requestAnimationFrame:()=>{},
    performance:{now:()=>Date.now()},
    localStorage:{getItem:()=>null,setItem(){},removeItem(){}}};
  sandbox.globalThis=sandbox;
  let domOk=true,domErr='';
  try{
    vm.runInNewContext(script,sandbox);
    if(typeof els['startBtn'].onclick!=='function')throw new Error('startBtn bez handleru');
    els['startBtn'].onclick();
    if(!sandbox.VB.G.started)throw new Error('hra se nespustila');
    if(!els['rFood'].textContent||els['rFood'].textContent==='0')throw new Error('HUD nenaplněný');
  }catch(e){domOk=false;domErr=e.message}
  ok('DOM smoke: initUI, HUD a tlačítko Do boje'+(domErr?' ('+domErr+')':''),domOk);
  if(domOk){
    const game=sandbox.VB.G;
    game.autoGather=false;
    game.res.wood=500;
    const barr=sandbox.VB.placeBuilding('barracks',13,36);barr.built=1;
    game.selected=new Set([barr.id]);
    game.res.food=200;game.res.gold=24;
    vm.runInContext('refreshPanel(true)',sandbox);
    const legionButton=()=>els.actions.children.find(b=>b.innerHTML.includes('Legionář'));
    const before=legionButton()?.disabled===true;
    game.res.gold=25;
    vm.runInContext('refreshPanel()',sandbox);
    ok('výroba se zpřístupní přesně při dosažení ceny 25 zlata',before&&legionButton()?.disabled===false);
    game.selected.clear();
    vm.runInContext('refreshPanel(true)',sandbox);
    const idleButton=()=>els.actions.children.find(b=>b.innerHTML.includes('Volní:'));
    const idle=game.units.filter(u=>u.type==='villager'&&u.order==='idle');
    const beforeCount=idle.length;
    const initial=idleButton()?.innerHTML.includes('Volní: '+beforeCount);
    idle[0].order='move';
    vm.runInContext('refreshPanel()',sandbox);
    ok('počet volných vesničanů v tlačítku klesne i nad nulou',initial&&idleButton()?.innerHTML.includes('Volní: '+(beforeCount-1)));
    // Události prstu procházejí stejným handlerem jako v prohlížeči.
    const tap=(x,y,pointerType='touch')=>{
      const [clientX,clientY]=vm.runInContext('worldToScreen('+x+','+y+')',sandbox);
      const event={pointerId:1,pointerType,button:0,clientX,clientY};
      els.game.handlers.pointerdown(event);
      els.game.handlers.pointerup(event);
    };
    const worker=game.units.find(u=>u.type==='villager');
    const tc=game.buildings.find(b=>b.type==='tc');
    tc.hp-=300;
    game.selected=new Set([worker.id]);
    tap(tc.x+1.5,tc.y+1.5);
    ok('mobil: klepnutí vesničanem na poškozenou radnici zadá opravu',worker.order==='repair'&&worker.buildId===tc.id);
    tap(tc.x+1.5,tc.y+1.5);
    ok('mobil: opakované klepnutí na opravovanou budovu umožní její výběr',game.selected.has(tc.id));
    game.selected=new Set([worker.id]);worker.order='idle';worker.buildId=null;
    tap(tc.x+1.5,tc.y+1.5,'mouse');
    ok('PC: levé kliknutí na poškozenou radnici pouze vybírá budovu',game.selected.has(tc.id)&&worker.order==='idle');
    barr.built=.5;
    game.selected=new Set([worker.id]);
    tap(barr.x+1,barr.y+1.5);
    ok('mobil: klepnutí na rozestavěnou budovu přiřadí stavitele',worker.order==='build'&&worker.buildId===barr.id);
    const augur=vm.runInContext("addUnit('augur','player',17.5,36.5)",sandbox);
    const wounded=game.units.find(u=>u.type==='legionary');
    wounded.x=19.5;wounded.y=36.5;wounded.hp=50;
    game.selected=new Set([augur.id]);
    tap(wounded.x,wounded.y);
    ok('mobil: klepnutí augurem na zraněného spojence zadá léčení',augur.order==='heal'&&augur.target===wounded.id);
    sandbox.VB.armyDefend();
    const soldier=game.units.find(u=>u.type==='legionary');
    game.selected=new Set([soldier.id]);
    sandbox.window.handlers.keydown({key:'s',preventDefault(){}});
    ok('Stop zruší i obranné stanoviště, nejen trasu',soldier.guard===null&&soldier.path===null&&soldier.order==='idle');

  }

}

console.log(fails?('RESULT: '+fails+' FAILURES'):'RESULT: ALL PASS');
process.exit(fails?1:0);
