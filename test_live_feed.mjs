import test from "node:test";
import assert from "node:assert/strict";
import { liveQuote, normalizeEvent, collectLive } from "./src/live-feed.mjs";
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
