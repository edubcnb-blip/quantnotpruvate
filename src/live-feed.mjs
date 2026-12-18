// Free scoreboard adapter; no paid odds calls or client-supplied provider URLs.
const BASE = "https://site.api.espn.com/apis/site/v2/sports";
const SPORTS = {NBA:"basketball/nba",NFL:"football/nfl",NHL:"hockey/nhl",NCAAB:"basketball/mens-college-basketball",NCAAF:"football/college-football"};
export const LIVE_PATH = "/api/live-feed";
export const LIVE_TTL = 15;
let inFlight;
function number(v){if(v==null||v===""||typeof v==="boolean")return null;const n=Number(v);return Number.isFinite(n)?n:null;}
function price(v){const n=number(v);return n!==null&&Math.abs(n)>=100&&Number.isInteger(n)?n:null;}
function positive(v){const n=number(v);return n!==null&&n>0?n:null;}
function easternDay(date){
 return new Intl.DateTimeFormat("en-US",{timeZone:"America/New_York",year:"numeric",month:"2-digit",day:"2-digit"}).formatToParts(date).filter(x=>x.type!=="literal").reduce((a,x)=>(a[x.type]=x.value,a),{});
}
function dateKey(date){const d=easternDay(date);return d.year+d.month+d.day;}
export function liveQuote(odds,observed){
 // ESPN scoreboard also includes pregame odds on in-progress events.
 // Only consume explicitly tagged in-play data, never generic overUnder.
 for(const offer of odds??[]){
  const live=offer.live&&typeof offer.live==="object"?offer.live:
   offer.live===true||offer.inPlay===true||offer.isLive===true?offer:null;
  if(!live)continue;
  const line=positive(live.overUnder??live.total?.line);
  const q={line,over:price(live.overOdds??live.total?.overOdds),under:price(live.underOdds??live.total?.underOdds),
   home_ml:price(live.homeTeamOdds?.moneyLine??live.homeMoneyLine),away_ml:price(live.awayTeamOdds?.moneyLine??live.awayMoneyLine),
   home_spread:number(live.homeTeamOdds?.spread??live.homeSpread),away_spread:number(live.awayTeamOdds?.spread??live.awaySpread),
   home_spread_price:price(live.homeTeamOdds?.spreadOdds),away_spread_price:price(live.awayTeamOdds?.spreadOdds),
   source:offer.provider?.name??"ESPN live-tagged odds",observed_utc:observed};
  const updated=live.lastUpdated??live.lastUpdate??offer.lastUpdated;
  if(updated!=null){
   const time=Date.parse(updated),now=Date.parse(observed);
   if(!Number.isFinite(time)||now-time>120000||time-now>30000)continue;
   q.provider_updated_utc=new Date(time).toISOString();
  }
  if([q.line,q.home_ml,q.away_ml,q.home_spread,q.away_spread].some(v=>v!=null))return q;
 }
 return null;
}
export function normalizeEvent(sport,event,observed){
 const c=event.competitions?.[0],s=event.status??c?.status,home=c?.competitors?.find(x=>x.homeAway==="home"),away=c?.competitors?.find(x=>x.homeAway==="away");
 if(!event.id||!home?.team?.displayName||!away?.team?.displayName||!Number.isFinite(Date.parse(event.date))||!["pre","in","post"].includes(s?.type?.state))return null;
 const row={sport,id:String(event.id),start_utc:event.date,home:home.team.displayName,away:away.team.displayName,state:s.type.state,
  home_score:number(home.score),away_score:number(away.score),period:number(s.period),clock:s.displayClock??null,observed_utc:observed};
 if(row.state==="in")row.live_market=liveQuote(c.odds,observed);
 return row;
}
export async function collectLive(fetcher=fetch,now=new Date()){
 const today=dateKey(now),yesterday=dateKey(new Date(now.getTime()-86400000));
 const collected=now.toISOString();
 const results=await Promise.all(Object.entries(SPORTS).map(async ([sport,path])=>{
  try{
   const query=new URLSearchParams({dates:yesterday+"-"+today,limit:"1000"});
   if(sport==="NCAAB")query.set("groups","50");
   if(sport==="NCAAF")query.set("groups","80");
   const response=await fetcher(BASE+"/"+path+"/scoreboard?"+query,{headers:{Accept:"application/json"},signal:AbortSignal.timeout(6500)});
   if(!response.ok)throw Error("HTTP");
   const data=await response.json();
   if(!Array.isArray(data.events))throw Error("schema");
   const observed=new Date().toISOString();
   const games=data.events.map(e=>normalizeEvent(sport,e,observed)).filter(g=>g&&(g.state==="in"||dateKey(new Date(g.start_utc))===today));
   return {sport,status:"CONNECTED",games};
  }catch{return {sport,status:"UNAVAILABLE",games:[]};}
 }));
 const games=results.flatMap(r=>r.games);
 const connected=results.filter(r=>r.status==="CONNECTED").length;
 return {health:{connected,total_feeds:results.length,updated_utc:collected,source:"ESPN free scoreboard",feeds:Object.fromEntries(results.map(r=>[r.sport,r.status]))},
 total_games:games.length,live_games:games.filter(g=>g.state==="in"),upcoming_games:games.filter(g=>g.state==="pre"),completed_games:games.filter(g=>g.state==="post")};
}
export async function serveLive(url,ctx,cache=caches.default){
 const key=new Request(url.origin+LIVE_PATH+"?schema=1");
 const cached=await cache.match(key);
 if(cached)return cached;
 // Coalesce concurrent requests within the same Worker isolate. Cache per edge.
 if(!inFlight)inFlight=collectLive().finally(()=>{inFlight=null;});
 const data=await inFlight;
 const response=new Response(JSON.stringify(data),{status:200,headers:{"Content-Type":"application/json","Cache-Control":"public, max-age="+LIVE_TTL,"X-OmniQuant-Source":"espn-free"}});
 // Cache partial/failure responses too, preventing retry storms.
 ctx.waitUntil(cache.put(key,response.clone()).catch(()=>{}));
 return response;
}
