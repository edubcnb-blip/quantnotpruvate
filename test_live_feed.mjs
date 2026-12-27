import test from "node:test";
import assert from "node:assert/strict";
import { liveQuote, normalizeEvent, collectLive, playerBox } from "./src/live-feed.mjs";
const now=new Date().toISOString();
test("untagged scoreboard odds remain unavailable even during play",()=>{
 assert.equal(liveQuote([{overUnder:227.5,overOdds:-110}],now),null);
});
test("explicit in-play quote retains source and valid American prices",()=>{
 const q=liveQuote([{provider:{name:"Fixture"},live:{overUnder:215.5,overOdds:-110,underOdds:-120,homeTeamOdds:{moneyLine:425},awayTeamOdds:{moneyLine:-700}}}],now);
 assert.equal(q.line,215.5);assert.equal(q.away_ml,-700);assert.equal(q.under,-120);
 assert.equal(q.observed_utc,now);assert.equal(q.source,"Fixture");
 assert.equal(liveQuote([{live:true,overUnder:215.5,lastUpdated:new Date(Date.now()-300000).toISOString()}],now),null);
});
test("normalizes game state with explicit market only for live games",()=>{
 const event={id:"1",date:now,status:{type:{state:"in"},period:3,displayClock:"1:34"},competitions:[{competitors:[{homeAway:"home",team:{displayName:"Indiana Pacers"},score:"72"},{homeAway:"away",team:{displayName:"Portland Trail Blazers"},score:"80"}],odds:[{overUnder:227.5},{live:true,overUnder:215.5}]}]};
 const row=normalizeEvent("NBA",event,now);assert.equal(row.live_market.line,215.5);assert.equal(row.home_score,72);
 event.status.type.state="pre";assert.equal(normalizeEvent("NBA",event,now).live_market,undefined);
});
test("collection exposes partial feed status rather than inventing games",async()=>{
 const data=await collectLive(async url=>url.includes("basketball/nba")?new Response(JSON.stringify({events:[]})):new Response("",{status:503}));
 assert.equal(data.health.connected,1);assert.equal(data.health.total_feeds,5);assert.equal(data.health.feeds.NBA,"CONNECTED");assert.equal(data.total_games,0);
});

test("scoreboard requests use supported single-date parameters",async()=>{
 const urls=[];await collectLive(async url=>{urls.push(new URL(url));return new Response(JSON.stringify({events:[]}));},new Date("2026-12-18T02:00:00Z"));
 assert.equal(urls.length,5);assert.ok(urls.every(u=>u.searchParams.get("dates")==="20261217"));
 assert.equal(urls.find(u=>u.pathname.includes("mens-college")).searchParams.get("limit"),"500");
});


test("period scores retain only reconciled line scores",()=>{
 const event={id:"1",date:now,status:{type:{state:"in"},period:3,displayClock:"6:00"},competitions:[{competitors:[
 {homeAway:"home",team:{displayName:"H"},score:"85",linescores:[{value:30},{value:28},{value:27}]},
 {homeAway:"away",team:{displayName:"A"},score:"75",linescores:[{value:26},{value:24},{value:25}]}]}]};
 assert.deepEqual(normalizeEvent("NBA",event,now).period_scores,{home:[30,28,27],away:[26,24,25]});
 event.competitions[0].competitors[0].linescores[2].value=99;
 assert.equal(normalizeEvent("NBA",event,now).period_scores,undefined);
});

test("dashboard segment clocks, totals and quote isolation",async()=>{
 const {readFileSync}=await import("node:fs"),{runInNewContext}=await import("node:vm");
 const html=readFileSync(new URL("./public/index.html",import.meta.url),"utf8");
 const definitions=html.slice(html.indexOf("function scoreNumber("),html.indexOf("function americanPrice("));
 const ctx={TOTAL_MARKETS:{NBA:["totals","totals_h1","totals_h2"],NCAAB:["totals","totals_h1","totals_h2"],NFL:["totals","totals_h1","totals_h2"],NHL:["totals","totals_p1","totals_p2","totals_p3"]},segmentMarket:"totals",manualMarkets:new Map(),gameKey:g=>g.id,LIVE_QUOTE_TTL:120000};
 runInNewContext(definitions,ctx);
 const g={id:"nba",sport:"NBA",period:3,clock:"6:00",home_score:85,away_score:75,period_scores:{home:[30,28,27],away:[26,24,25]},live_market:{line:230,observed_utc:now}};
 assert.equal(ctx.pace(g,"totals").total,160);
 assert.equal(ctx.pace(g,"totals_h1").total,108);
 assert.equal(ctx.pace(g,"totals_h1").completed,true);
 const h2=ctx.pace(g,"totals_h2");
 assert.equal(h2.total,52);assert.equal(h2.remaining_minutes,18);assert.equal(h2.regulation_pace_total,208);
 assert.equal(ctx.freshLiveQuote(g,"totals_h2"),null);
 ctx.manualMarkets.set(ctx.manualKey(g,"totals_h2"),{line:120,observed_utc:now});
 assert.equal(ctx.freshLiveQuote(g,"totals_h2").line,120);assert.equal(ctx.freshLiveQuote(g,"totals").line,230);
 assert.equal(ctx.pace({...g,period_scores:undefined},"totals_h2").missing_segment,true);
 assert.equal(ctx.pace({...g,period:1},"totals_h2").not_started,true);
 const college={sport:"NCAAB",period:2,clock:"16:00",home_score:45,away_score:41,period_scores:{home:[37,8],away:[34,7]}};
 assert.equal(ctx.pace(college,"totals_h1").total,71);
 assert.equal(ctx.pace(college,"totals_h2").total,15);
 assert.equal(ctx.pace(college,"totals_h2").regulation_pace_total,75);
 const hockey={sport:"NHL",period:2,clock:"10:00",home_score:2,away_score:1,period_scores:{home:[1,1],away:[0,1]}};
 assert.equal(ctx.pace(hockey,"totals_p2").total,2);
 assert.equal(ctx.pace(hockey,"totals_p2").regulation_pace_total,4);
});

const start="2026-12-22T18:00:00Z";
function eventAt(state="pre",id="42",odds=[]){
 const c={id,date:start,status:{type:{state},period:state==="pre"?0:1,displayClock:"18:00"},competitors:[
 {homeAway:"home",team:{id:"10",displayName:"Home"},score:state==="pre"?"0":"5"},
 {homeAway:"away",team:{id:"20",displayName:"Away"},score:state==="pre"?"0":"2"}],odds};
 return {id,date:start,status:c.status,competitions:[c]};
}
function startFixture(summary,scoreboard=eventAt()){
 const calls=[];
 const fetcher=async url=>{
  if(url.includes("/summary?")){calls.push(url);return new Response(JSON.stringify(summary));}
  return new Response(JSON.stringify({events:url.includes("basketball/nba")?[scoreboard]:[]}));
 };
 return {fetcher,calls};
}
test("rechecks exact event at T+2, not before; retains only real live market",async()=>{
 const e=eventAt("in","42",[{overUnder:200},{live:true,overUnder:207.5}]);
 const {fetcher,calls}=startFixture({header:{id:"42",competitions:e.competitions}});
 const cache=new Map();
 const before=await collectLive(fetcher,new Date("2026-12-22T18:01:59Z"),cache);
 assert.equal(calls.length,0);assert.equal(before.upcoming_games.length,1);
 const after=await collectLive(fetcher,new Date("2026-12-22T18:02:00Z"),cache);
 assert.equal(calls.length,1);assert.equal(after.upcoming_games.length,0);
 assert.equal(after.live_games[0].home_score,5);assert.equal(after.live_games[0].live_market.line,207.5);
 assert.equal(after.live_games[0].start_check.status,"START_CONFIRMED");
 const next=await collectLive(fetcher,new Date("2026-12-22T18:02:15Z"),cache);
 assert.equal(calls.length,1);assert.equal(next.live_games.length,1);
});
test("delayed starts stay scheduled and retry after two minutes",async()=>{
 const e=eventAt();
 const {fetcher,calls}=startFixture({header:{id:"42",competitions:e.competitions}});
 const cache=new Map();
 const first=await collectLive(fetcher,new Date("2026-12-22T18:02:00Z"),cache);
 assert.equal(first.upcoming_games[0].start_check.status,"AWAITING_START_CONFIRMATION");
 await collectLive(fetcher,new Date("2026-12-22T18:03:59Z"),cache);
 assert.equal(calls.length,1);
 await collectLive(fetcher,new Date("2026-12-22T18:04:00Z"),cache);
 assert.equal(calls.length,2);
});
test("wrong event or teams cannot change scheduled status",async()=>{
 for(const e of [eventAt("in","43"),eventAt("in")]){
  if(e.id==="42")e.competitions[0].competitors[0].team.id="99";
  const {fetcher}=startFixture({header:{id:e.id,competitions:e.competitions}});
  const d=await collectLive(fetcher,new Date("2026-12-22T18:02:00Z"));
  assert.equal(d.live_games.length,0);assert.equal(d.upcoming_games[0].start_check.status,"START_RECHECK_UNAVAILABLE");
 }
});
test("confirmed live summary with untagged odds does not invent an in-play line",async()=>{
 const e=eventAt("in","42",[{overUnder:200}]);
 const {fetcher}=startFixture({header:{id:e.id,competitions:e.competitions}},eventAt("in"));
 const d=await collectLive(fetcher,new Date("2026-12-22T18:02:00Z"));
 assert.equal(d.live_games[0].live_market,null);assert.equal(d.live_games[0].start_check.status,"START_CONFIRMED");
});

test("live NBA box score retains real zeroes, excludes inactive and mismatched team",()=>{
 const row=(id,name,stats,extra={})=>({athlete:{id,displayName:name},stats,...extra});
 const table={labels:["PTS","REB","AST","3PT"],athletes:[row("1","Player One",["5","0","2","1-3"]),row("2","Inactive",["0","0","0","0-0"],{didNotPlay:true}),row("3","Missing",["--","--","--","--"])]};
 const g={home_id:"10",away_id:"20",home:"Home",away:"Away"};
 const actual=playerBox("NBA",[{team:{id:"10"},statistics:[table]},{team:{id:"99"},statistics:[table]}],g);
 assert.equal(actual.length,1);assert.equal(actual[0].stats.player_rebounds,0);assert.equal(actual[0].stats.player_threes,1);assert.equal(actual[0].stats.player_points_rebounds_assists,7);
});
test("live NFL and NHL stats normalize distinct categories",()=>{
 const g={home_id:"10",away_id:"20",home:"Home",away:"Away"};
 const roster=(name,labels,stats)=>[{team:{id:"10"},statistics:[{name,labels,athletes:[{athlete:{id:"1",displayName:"Fixture"},stats}]}]}];
 assert.equal(playerBox("NFL",roster("passing",["C/ATT","YDS"],["2/3","-5"]),g)[0].stats.player_pass_yds,-5);
 assert.equal(playerBox("NHL",roster("goalies",["SV"],["8"]),g)[0].stats.player_total_saves,8);
});
test("live pro games recheck player box scores beyond 30 minutes; cache for one minute",async()=>{
 const e=eventAt("in");
 const summary={header:{id:"42",competitions:e.competitions},boxscore:{players:[{team:{id:"10"},statistics:[{labels:["PTS","REB"],athletes:[{athlete:{id:"1",displayName:"Fixture"},stats:["13","2"]}]}]}]}};
 const {fetcher,calls}=startFixture(summary,e);const cache=new Map();
 const d=await collectLive(fetcher,new Date("2026-12-22T19:00:00Z"),cache);
 assert.equal(d.live_games[0].live_players.rows[0].stats.player_points,13);
 await collectLive(fetcher,new Date("2026-12-22T19:00:30Z"),cache);assert.equal(calls.length,1);
 await collectLive(fetcher,new Date("2026-12-22T19:01:00Z"),cache);assert.equal(calls.length,2);
});

test("delayed game still checks after thirty minutes and backs off until actual start",async()=>{
 const e=eventAt();
 const {fetcher,calls}=startFixture({header:{id:"42",competitions:e.competitions}});
 const cache=new Map();
 const first=await collectLive(fetcher,new Date("2026-12-22T18:40:00Z"),cache);
 assert.equal(first.upcoming_games[0].start_check.status,"AWAITING_START_CONFIRMATION");
 await collectLive(fetcher,new Date("2026-12-22T18:44:59Z"),cache);
 assert.equal(calls.length,1);
 await collectLive(fetcher,new Date("2026-12-22T18:45:00Z"),cache);
 assert.equal(calls.length,2);
});
test("college games recheck missing in-play market after thirty minutes",async()=>{
 const e=eventAt("in","42",[{live:true,overUnder:150.5}]);
 const calls=[];
 const fetcher=async url=>{
  if(url.includes("/summary?")){calls.push(url);return new Response(JSON.stringify({header:{id:"42",competitions:e.competitions}}));}
  return new Response(JSON.stringify({events:url.includes("mens-college")?[eventAt("in")]:[]}));
 };
 const data=await collectLive(fetcher,new Date("2026-12-22T19:00:00Z"));
 assert.equal(calls.length,1);assert.equal(data.live_games[0].live_market.line,150.5);
});
test("transient summary failure retains still-fresh player stats, then expires",async()=>{
 const e=eventAt("in");
 const summary={header:{id:"42",competitions:e.competitions},boxscore:{players:[{team:{id:"10"},statistics:[{labels:["PTS"],athletes:[{athlete:{id:"1",displayName:"Fixture"},stats:["13"]}]}]}]}};
 const {fetcher}=startFixture(summary,e);const cache=new Map();
 let fail=false;
 const fetcher2=async url=>fail&&url.includes("/summary?")?new Response("",{status:503}):fetcher(url);
 await collectLive(fetcher2,new Date("2026-12-22T19:00:00Z"),cache);
 fail=true;
 const brief=await collectLive(fetcher2,new Date("2026-12-22T19:01:00Z"),cache);
 assert.equal(brief.live_games[0].live_players.rows[0].stats.player_points,13);
 const expired=await collectLive(fetcher2,new Date("2026-12-22T19:01:31Z"),cache);
 assert.equal(expired.live_games[0].live_players.rows.length,0);
});
test("partial outage keeps primary live game and only uses recent fallback for disconnected league",async()=>{
 const {readFileSync}=await import("node:fs"),{runInNewContext}=await import("node:vm");
 const html=readFileSync(new URL("./public/index.html",import.meta.url),"utf8");
 const ctx={SPORTS:["ALL","NBA","NFL","NHL","NCAAB","NCAAF"]};
 runInNewContext(html.slice(html.indexOf("function mergeScoreFeeds("),html.indexOf("async function refreshEngine()")),ctx);
 const stamp="2026-12-22T18:02:00Z",now=Date.parse(stamp);
 const primary={health:{connected:1,feeds:{NBA:"CONNECTED",NHL:"UNAVAILABLE"},source:"ESPN"},live_games:[{sport:"NBA",id:"live",live_players:{status:"CONNECTED"}}],upcoming_games:[]};
 const legacy={health:{updated_utc:stamp},live_games:[{sport:"NHL",id:"hockey",live_market:{line:5.5}}],upcoming_games:[{sport:"NBA",id:"live"},{sport:"NBA",id:"old"}]};
 const result=ctx.mergeScoreFeeds(primary,legacy,now);
 assert.equal(result.live_games.length,2);assert.equal(result.live_games[0].live_players.status,"CONNECTED");
 assert.equal(result.live_games[1].live_market,undefined);assert.equal(result.upcoming_games.length,0);assert.equal(result.total_games,2);
 assert.equal(ctx.mergeScoreFeeds(primary,legacy,now+181000).live_games.length,1);
});

test("pregame moneyline is read only when both sides are priced",async()=>{
 const {pregameMoneyline}=await import("./src/live-feed.mjs");
 const now=new Date().toISOString();
 assert.equal(pregameMoneyline([{overUnder:220}],now),null);
 assert.equal(pregameMoneyline([{homeTeamOdds:{moneyLine:-150}}],now),null);
 assert.deepEqual(pregameMoneyline([{provider:{name:"Book"},homeTeamOdds:{moneyLine:-150},awayTeamOdds:{moneyLine:130}}],now),{home:-150,away:130,source:"Book",observed_utc:now});
 assert.equal(pregameMoneyline([{moneyline:{home:{close:{odds:"-110"}},away:{close:{odds:"EVEN"}}}}],now).away,100);
});
