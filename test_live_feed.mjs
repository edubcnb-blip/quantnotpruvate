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
