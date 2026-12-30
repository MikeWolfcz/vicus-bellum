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
console.log(fails?('RESULT: '+fails+' FAILURES'):'RESULT: ALL PASS');
process.exit(fails?1:0);
