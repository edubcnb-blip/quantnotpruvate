#!/usr/bin/env node
// Offline regression test: extracts and executes the actual production function.
// Mock DOM supplies no network or paid API access. Run: node test_segment_leans.mjs [path/to/index.html]
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {fileURLToPath} from "node:url";
import vm from "node:vm";

const html=readFileSync(process.argv[2]??fileURLToPath(new URL("./index.html",import.meta.url)),"utf8");
const script=html.match(/<script>([\s\S]*?)<\/script>/)?.[1];
assert.ok(script,"Inline dashboard JavaScript missing");
new vm.Script(script); // Syntax-check full dashboard JS without side effects.
const settings=script.match(/^const TOTAL_MARKETS=.*\nconst isTotal=.*\nconst marketLabel=.*$/m)?.[0];
const helpers=script.match(/^function totalFields\(r\).*\nfunction totalLabel\(r\).*$/m)?.[0];
const selection=script.match(/^function selected\(row\)\{[\s\S]*?^\}/m)?.[0];
const renderer=script.match(/^function renderBestPicks\(\)\{[\s\S]*?^\}/m)?.[0];
assert.ok(settings&&helpers&&selection&&renderer,"Dashboard source contract changed; update focused test");
const snapshotDate="2026-12-24T07:45:00Z", future="2026-12-25T17:00:00Z", past="2026-12-23T17:00:00Z";
const row=(event_id,sport,market,line=10,projected_total=12,selection="OVER",book_start=future)=>({event_id,sport,market,line,projected_total,selection,book_start,away:"Away",home:"Home"});
const rows=[
 row("full","NBA","totals",217,220),
 row("h1","NBA","totals_h1",103,105),
 row("h2","NBA","totals_h2",104,106),
 row("ncaafh1","NCAAF","totals_h1",21,22),
 row("nhlp1","NHL","totals_p1",1.5,2),
 row("nhlp2","NHL","totals_p2",1.5,2),
 row("nhlp3","NHL","totals_p3",1.5,2),
 row("nolines","NBA","totals_h1",null,10),
 row("noproj","NBA","totals_h1",12,null),
 row("pass","NBA","totals_h1",12,12,"PASS"),
 row("expired","NBA","totals_h1",12,14,"OVER",past),
 row("invalidNHLhalf","NHL","totals_h1",12,14),
 row("invalidPlayer","NBA","player_points",12,14),
];
const output=[];
const box={replaceChildren(){output.length=0;},append(value){output.push(value);}};
class FixedDate extends Date{static now(){return Date.parse(snapshotDate);}}
const ctx=vm.createContext({
  predictions:rows,active:"ALL",activeView:"Markets",segmentMarket:"totals",
  el:id=>{assert.equal(id,"bestPicks");return box;},
  panel:(label,key,render)=>({label,key,details:render()}),
  node:(tag,text)=>({tag,text}),fields:data=>data,Date:FixedDate
});
vm.runInContext([settings,helpers,selection,renderer].join("\n"),ctx);
function check(label,view,segment,sport,expected,expectedEmpty){
  ctx.activeView=view;ctx.segmentMarket=segment;ctx.active=sport;
  vm.runInContext("renderBestPicks()",ctx);
  if(expected.length){
    const ids=output.map(item=>item.key?.split("|")[1]);
    assert.deepEqual(ids,expected,label);
    assert.ok(output.every(item=>item.key.endsWith("|"+(view==="Markets"?segment:"totals"))),label+": wrong segment key");
  } else {
    assert.equal(output.length,1,label+": empty state must show once");
    assert.ok(output[0].text?.includes(expectedEmpty),label+": missing scope-specific empty state");
  }
  console.log("PASS",label);
}
check("full game excludes halves and periods","Markets","totals","ALL",["full"]);
check("first-half excludes full game, second half, missing lines/projections, past games, pass, unsupported markets","Markets","totals_h1","ALL",["h1","ncaafh1"]);
check("second-half excludes full game and first half","Markets","totals_h2","ALL",["h2"]);
check("first period excludes all others","Markets","totals_p1","ALL",["nhlp1"]);
check("second period excludes all others","Markets","totals_p2","ALL",["nhlp2"]);
check("third period excludes all others","Markets","totals_p3","ALL",["nhlp3"]);
check("sport and segment filter compose","Markets","totals_h1","NCAAF",["ncaafh1"]);
check("no line cannot fall back to a full-game recommendation","Markets","totals_h2","NCAAF",[],"Second half (regulation)");
check("Trending uses explicit full-game scope, ignores hidden market selector","Trending","totals_h1","ALL",["full"]);
console.log("9 focused cases passed; dashboard JS syntax valid.");

const compact=script.match(/^function compactGameData\(value\)\{[\s\S]*?^\}/m)?.[0];
const section=script.match(/^function sections\(body,g,key\)\{[\s\S]*?^\}/m)?.[0];
const match=script.match(/^function matchEvent\(g,r\).*$/m)?.[0];
const quote=script.match(/^function totalQuotes\(g\)\{[\s\S]*?^\}/m)?.[0];
assert.ok(compact&&section&&match&&quote);
const cards=[];
const fixture={sport:"NBA",id:"a",state:"in",away:"Away",home:"Home"};
const detail={...fixture,live_player_props_status:"API_KEY_REQUIRED",player_props:[],event_details:{player_statistics:[]}};
const scoped=vm.createContext({expanded:[detail],historical:[],predictions:[],supportsProps:g=>["NBA","NHL","NFL"].includes(g.sport),panel:(label,key,f)=>({label,data:f()}),fields:x=>x,body:{append:x=>cards.push(x)},fixture});
vm.runInContext([settings,helpers,compact,section,match,quote].join("\n"),scoped);
const render=()=>{cards.length=0;vm.runInContext("sections(body,fixture,'fixture')",scoped);};
render();
assert.ok(!cards.some(c=>["Game and segment totals","Player props status","Recorded pregame player props","Sportsbook totals"].includes(c.label)));
detail.player_props=[{player:"Example",market:"player_points",line:0.5,decimal_odds:1.9}];
detail.event_details.player_statistics=[{name:"Example",points:0,injured:false,missing:"N/A"}];
scoped.predictions.push({...fixture,market:"totals",projected_total:200,line:199});
render();
assert.ok(cards.some(c=>c.label==="Game and segment totals"));
assert.ok(cards.some(c=>c.label==="Recorded pregame player props"));
const stat=cards.find(c=>c.label.startsWith("Player statistics")).data[0];
assert.equal(stat.points,0);assert.equal(stat.injured,false);assert.equal(stat.missing,undefined);
assert.equal(detail.event_details.player_statistics[0].missing,"N/A");
assert.ok(!cards.some(c=>c.label==="Player props status"));
console.log("PASS empty sections hidden, valid data and zero/false retained, source unchanged");

const refresh=script.match(/^let publishedRevision=0,[\s\S]*?(?=^function refreshAll\()/m)?.[0];
assert.ok(refresh,"Published refresh functions missing");
let calls=[];
const refreshCtx=vm.createContext({activeView:"Live",renderAll(){},...Object.fromEntries(["loadPredictions","loadExpanded","loadOutcomes","loadTorch","loadDailyReports","loadHistory"].map(n=>[n,async()=>{calls.push(n);}]))});
vm.runInContext(refresh,refreshCtx);
await Promise.all([vm.runInContext("refreshPublished()",refreshCtx),vm.runInContext("refreshPublished()",refreshCtx)]);
assert.deepEqual(calls.sort(),["loadExpanded","loadPredictions"]);
calls=[];refreshCtx.activeView="Predictions";
await vm.runInContext("refreshPublished()",refreshCtx);
assert.deepEqual(calls.sort(),["loadOutcomes","loadTorch"]);
calls=[];await vm.runInContext("refreshPublished()",refreshCtx);
assert.equal(calls.length,0);
await vm.runInContext("refreshPublished(true)",refreshCtx);
assert.equal(calls.length,6);
console.log("PASS view-specific feeds, in-flight deduplication, freshness cache and manual refresh");
