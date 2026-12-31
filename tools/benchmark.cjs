const fs=require('node:fs'),{performance}=require('node:perf_hooks'),vm=require('node:vm');
// Použití: node tools/benchmark.cjs [cesta/k/index.html]
// Syntetický benchmark pouze simulace, nikoliv snímkové frekvence.
const path=require('node:path');
const source=fs.readFileSync(process.argv[2]||path.join(__dirname,'..','index.html'),'utf8').match(/<script>([\s\S]*)<\/script>/)[1];
const context=vm.createContext({console,performance});
vm.runInContext(source+'\nglobalThis.bench={addUnit,pointBlocked,blockedGrid};',context);
const {VB,bench}=context;
const quantile=(a,p)=>{const s=[...a].sort((a,b)=>a-b);return s[Math.floor((s.length-1)*p)]};
function scenario(n,moving){
 const G=VB.newGame();
 for(const u of G.units)G.byIdMap.delete(u.id);
 G.units=[];G.autoGather=false;G.nextWave=1e9;G.campTimer=1e9;
 const grid=bench.blockedGrid(null,'player',{});
 const loc=(x0,x1,y0,y1)=>{let a=[];for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){if(grid[y*52+x]===0&&!bench.pointBlocked(x+.5,y+.5,'player',.44))a.push([x+.5,y+.5])}; return a};
 const starts=loc(6,23,29,47),ends=loc(28,43,6,23);
 if(starts.length<n||ends.length<n)throw Error('not enough tiles '+starts.length+' '+ends.length);
 // Dense but non-overlapping start, varied destination through river crossing.
 for(let i=0;i<n;i++)bench.addUnit('legionary','player',...starts[i]);
 const t0=performance.now();
 if(moving)G.units.forEach((u,i)=>VB.orderMove(u,...ends[i],false));
 const issue=performance.now()-t0;
 let samples=[];
 for(let i=0;i<140;i++){const t=performance.now();VB.step(.05);if(i>=20)samples.push(performance.now()-t)}
 return{n,moving,issue,p50:quantile(samples,.5),p95:quantile(samples,.95),mean:samples.reduce((a,b)=>a+b)/samples.length,alive:G.units.length};
}
scenario(25,true);
for(const n of [50,100,200])for(const mode of [false,true]){
 const trials=[scenario(n,mode),scenario(n,mode),scenario(n,mode)];
 console.log(JSON.stringify({n,mode:mode?'moving':'idle',issue_ms:quantile(trials.map(t=>t.issue),.5).toFixed(2),step_p50_ms:quantile(trials.map(t=>t.p50),.5).toFixed(3),step_p95_ms:quantile(trials.map(t=>t.p95),.5).toFixed(3),step_mean_ms:quantile(trials.map(t=>t.mean),.5).toFixed(3),alive:trials[0].alive}));
}
