import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import test from 'node:test';
import {fileURLToPath} from 'node:url';
const root=path.dirname(fileURLToPath(import.meta.url));
const html=fs.readFileSync(path.join(root,'public/index.html'),'utf8');
const js=fs.readFileSync(path.join(root,'public/command.js'),'utf8');
const h=html.slice(html.indexOf('function matchEvent(g,r)'),html.indexOf('function gameKey(g)'));
const c=js.slice(js.indexOf('function compare(label'),js.indexOf('function openGame(r)'));
// Minimal DOM-shaped harness: executes actual functions; not browser layout proof.
const node=(tag,text='',cls='')=>({tag,text,cls,children:[],style:{},append(...children){this.children.push(...children)}});
const textOf=n=>n==null?'':typeof n==='string'?n:[n.text,...n.children.flatMap(x=>textOf(x))].join(' ');
const ctx=vm.createContext({node,window:{},expanded:[],historical:[],predictions:[],
  supportsProps:g=>['NBA','NFL','NHL'].includes(g.sport),marketLabel:m=>m,
  totalFields:r=>r,totalQuotes:g=>g?.total_markets??[],isTotal:r=>r.market?.startsWith('totals'),
  fields:data=>node('p',JSON.stringify(data)),panel:(label,key,fn)=>{const n=node('details',label);n.append(fn());return n},
  propAvailability:s=>s??'Awaiting provider check',pct:n=>(n*100).toFixed(1)+'%',
  legPrice:()=>null,signed:n=>String(n)});
vm.runInContext(h+'\n'+c,ctx);
const now=Date.now(),start=new Date(now+3600000).toISOString();
const g={sport:'NBA',id:'1',home:'H',away:'A',home_id:'10',away_id:'20',start_utc:start,state:'pre'};
const r={...g,event_id:'1',raw_home_probability:.6,raw_away_probability:.4,predicted_winner:'H',home_sample:20,away_sample:18,home_win_pct:.6,away_win_pct:.4,home_avg_margin:4,away_avg_margin:-2};
const hist={sport:'NBA',event_id:'1',home:'H',away:'A',home_id:'10',away_id:'20',date:start,
  scoreboard_context:{venue:'Correct Arena'},total_markets:[{market:'totals',line:222.5}],
  home_stats:{avg_scored:115,avg_allowed:111,last_5_win_pct:.8,last_10_win_pct:.6,home_win_pct:.7,hours_since_last_start:48},
  away_stats:{avg_scored:109,avg_allowed:113,last_5_win_pct:.4,last_10_win_pct:.5,away_win_pct:.3,hours_since_last_start:24}};
const stale={...g,start_utc:new Date(now+7200000).toISOString(),venue:'STALE',teams:{home:{name:'H',id:'10',statistics:{status:'CONNECTED',points_for:999}},away:{name:'A',id:'20',statistics:{status:'CONNECTED',points_for:999}}}};
test('exact stable identity only; reschedule / team conflict rejected',()=>{
 assert.equal(ctx.matchPregameRecord(g,hist),true);
 assert.equal(ctx.matchPregameRecord(g,stale),false);
 assert.equal(ctx.matchPregameRecord(g,{...hist,home_id:'99'}),false);
 assert.equal(ctx.matchPregameRecord(g,{...hist,home:'another'}),false);
});
test('optional compaction preserves valid zero/false',()=>{
 assert.deepEqual(JSON.parse(JSON.stringify(ctx.compactPregameData({x:null,y:'N/A',z:0,b:false,empty:[]}))),{z:0,b:false});
});
test('prediction view uses fallback form, rest and market and never stale data',()=>{
 ctx.expanded=[stale];ctx.historical=[hist];
 const out=textOf(ctx.window.gameView(g,r,true));
 for(const expected of ['Last 5 win rate','Last 10 win rate','Venue win rate','Hours since last recorded start','Recorded game total: 222.5','Injury report not yet verified.','80%','115.0'])assert.ok(out.includes(expected),expected);
 assert.ok(!out.includes('999'));assert.ok(!out.includes('STALE'));
});
test('pregame detailed sections retain meaningful stats, hide empty boxscores and props',()=>{
 ctx.expanded=[stale];ctx.historical=[hist];ctx.predictions=[];
 const body=node('div');ctx.sections(body,g,'test');
 const titles=body.children.map(x=>x.text);
 assert.ok(titles.includes('Sportsbook totals'));
 assert.ok(titles.includes('Game overview — A @ H'));
 assert.ok(!titles.some(x=>x.startsWith('Live team box score')||x.startsWith('Player statistics')||x.startsWith('Game leaders')||x==='Recorded pregame player props'));
 assert.ok(textOf(body).includes('Correct Arena'));assert.ok(!textOf(body).includes('STALE'));
});
test('absent essential market displayed explicitly, no invented line',()=>{
 ctx.expanded=[];ctx.historical=[{...hist,total_markets:[]}];
 const out=textOf(ctx.window.gameView(g,r,true));assert.ok(out.includes('Market prices not yet collected.'));assert.ok(!out.includes('Recorded game total:'));
});
if(process.env.OMNIQUANT_PARITY_FIXTURE){
 test('all actual NBA forecast cards retain recent form and exact contextual join',()=>{
  const data=process.env.OMNIQUANT_PARITY_FIXTURE;
  const read=f=>JSON.parse(fs.readFileSync(path.join(data,f),'utf8'));
  ctx.expanded=read('sports.json').games;ctx.historical=read('expanded_stats.json').games;ctx.predictions=read('model_predictions.json').predictions;
  const rows=read('outcome_predictions.json').predictions.filter(x=>x.sport==='NBA');
  assert.equal(rows.length,21);
  for(const row of rows){
   assert.ok(ctx.historical.some(x=>ctx.matchPregameRecord(row,x)),row.event_id);
   const view=textOf(ctx.window.gameView(row,row,true));
   for(const label of ['Last 5 win rate','Last 10 win rate','Venue win rate','Hours since last recorded start'])assert.ok(view.includes(label),row.event_id+' '+label);
   assert.ok(view.includes('Win probability'));
  }
 });
}
