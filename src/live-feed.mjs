// Free scoreboard adapter; no paid odds calls or client-supplied provider URLs.
const BASE = "https://site.api.espn.com/apis/site/v2/sports";
const SPORTS = {NBA:"basketball/nba",NFL:"football/nfl",NHL:"hockey/nhl",NCAAB:"basketball/mens-college-basketball",NCAAF:"football/college-football"};
export const LIVE_PATH = "/api/live-feed";
export const LIVE_TTL = 15;
let inFlight;
const startChecks = new Map();
const PROP_SPORTS=new Set(["NBA","NFL","NHL"]);
const PLAYER_TTL=90000;
const RECHECK_AFTER = 120000, RECHECK_WINDOW = 30*60000, DELAY_WINDOW = 3*60*60000, RETRY_AFTER = 120000, MAX_CHECKS = 4;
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
// Pregame moneyline from the same free scoreboard. Missing prices stay missing.
export function pregameMoneyline(odds,observed){
 const american=v=>String(v).toUpperCase()==="EVEN"?100:price(v);
 for(const offer of odds??[]){
  if(!offer||offer.live===true||offer.inPlay===true||offer.isLive===true)continue;
  const side=k=>american(offer.moneyline?.[k]?.close?.odds??offer.moneyline?.[k]?.open?.odds??offer[k+"TeamOdds"]?.moneyLine);
  const home=side("home"),away=side("away");
  if(home!==null&&away!==null)return {home,away,source:offer.provider?.name??"ESPN scoreboard",observed_utc:observed};
 }
 return null;
}
// Only retain real period scores which reconcile with the current scoreboard.
function periodScores(team,period){
 const lines=team?.linescores;
 if(!Array.isArray(lines)||!Number.isInteger(period)||period<1||lines.length!==period)return null;
 const scores=lines.map((x,i)=>x?.period!=null&&Number(x.period)!==i+1?null:number(x?.value??x?.displayValue));
 return scores.every(n=>Number.isInteger(n)&&n>=0)&&scores.reduce((a,b)=>a+b,0)===number(team.score)?scores:null;
}
export function normalizeEvent(sport,event,observed){
 const c=event.competitions?.[0],s=event.status??c?.status,home=c?.competitors?.find(x=>x.homeAway==="home"),away=c?.competitors?.find(x=>x.homeAway==="away");
 if(!event.id||!home?.team?.displayName||!away?.team?.displayName||!Number.isFinite(Date.parse(event.date))||!["pre","in","post"].includes(s?.type?.state))return null;
 const row={sport,id:String(event.id),start_utc:event.date,home:home.team.displayName,away:away.team.displayName,state:s.type.state,
  home_id:home.team.id==null?null:String(home.team.id),away_id:away.team.id==null?null:String(away.team.id),
  home_score:number(home.score),away_score:number(away.score),period:number(s.period),clock:s.displayClock??null,observed_utc:observed};
 if(row.state==="pre"){const ml=pregameMoneyline(c.odds,observed);if(ml)row.pregame_moneyline=ml;}
 if(row.state==="in"){
  row.live_market=liveQuote(c.odds,observed);
  const homePeriods=periodScores(home,row.period),awayPeriods=periodScores(away,row.period);
  if(homePeriods&&awayPeriods)row.period_scores={home:homePeriods,away:awayPeriods};
 }
 return row;
}
// Compact, source-confirmed box scores. Do not synthesize missing values.
export function playerBox(sport,teams,game){
 const found=new Map(), allowed=new Set([game.home_id,game.away_id]);
 for(const team of Array.isArray(teams)?teams:[]){
  const tid=String(team?.team?.id??"");
  if(!allowed.has(tid))continue;
  for(const table of team.statistics??[]){
   const group=String(table.name??table.type??"").toLowerCase();
   for(const row of table.athletes??[]){
    const a=row.athlete,name=a?.displayName??a?.fullName,id=a?.id;
    if(!name||id==null||row.didNotPlay||row.inactive||!Array.isArray(row.stats))continue;
    const v={};for(const keys of [table.labels,table.names])if(Array.isArray(keys))keys.forEach((k,i)=>{v[String(k).toUpperCase()]=row.stats[i];});
    const n=(...keys)=>{for(const k of keys){const x=number(v[k]);if(x!=null)return x;}return null;};
    const split=(key,pattern,sep)=>pattern.test(String(v[key]??""))?Number(String(v[key]).split(sep)[0]):null;
    let m={};
    if(sport==="NBA"){
     m={player_points:n("PTS","POINTS"),player_rebounds:n("REB","REBOUNDS"),player_assists:n("AST","ASSISTS"),player_steals:n("STL","STEALS"),player_blocks:n("BLK","BLOCKS"),player_threes:n("3PM","THREEPOINTFIELDGOALSMADE")??split("3PT",/^\d+-\d+$/,"-")};
     const a=[m.player_points,m.player_rebounds,m.player_assists];if(a.every(x=>x!=null))m.player_points_rebounds_assists=a.reduce((x,y)=>x+y,0);
    }else if(sport==="NFL"){
     if(group==="passing")m={player_pass_yds:n("YDS","YARDS"),player_pass_completions:n("CMP","COMPLETIONS")??split("C/ATT",/^\d+\/\d+$/,"/"),player_pass_tds:n("TD","TOUCHDOWNS"),player_pass_interceptions:n("INT","INTERCEPTIONS")};
     if(group==="rushing")m={player_rush_yds:n("YDS","YARDS"),player_rush_tds:n("TD","TOUCHDOWNS")};
     if(group==="receiving")m={player_reception_yds:n("YDS","YARDS"),player_receptions:n("REC","RECEPTIONS"),player_reception_tds:n("TD","TOUCHDOWNS")};
    }else if(sport==="NHL"){
     if(["goalies","goaltenders"].includes(group))m={player_total_saves:n("SV","SAVES")};
     if(["forwards","defensemen","defense","skaters"].includes(group)){const g=n("G","GOALS"),a=n("A","ASSISTS");m={player_goals:g,player_assists:a,player_points:n("PTS","POINTS")??(g!=null&&a!=null?g+a:null),player_shots_on_goal:n("S","SOG","SHOTS","SHOTSONGOAL")};}
    }
    const stats=Object.fromEntries(Object.entries(m).filter(([k,x])=>x!=null&&(x>=0||k.endsWith("_yds"))));
    if(!Object.keys(stats).length)continue;
    const k=tid+"|"+id;const prior=found.get(k);
    found.set(k,{id:String(id),player:name,team:tid===game.home_id?game.home:game.away,stats:{...prior?.stats,...stats}});
   }
  }
 }
 return [...found.values()];
}
// A scheduled start is not proof of play. Recheck the exact event independently.
function checkKey(g){return [g.sport,g.id,g.start_utc,g.home_id,g.away_id].join("|");}
async function checkStart(g,fetcher,now){
 const checked_utc=now.toISOString();
 try{
  const query=new URLSearchParams({event:g.id});
  const response=await fetcher(BASE+"/"+SPORTS[g.sport]+"/summary?"+query,{headers:{Accept:"application/json"},signal:AbortSignal.timeout(2500)});
  if(!response.ok)throw Error("summary unavailable");
  const data=await response.json(), h=data.header,c=h?.competitions?.[0];
  if(!c||String(h.id??c.id)!==g.id||String(c.id??h.id)!==g.id||Date.parse(c.date)!==Date.parse(g.start_utc))throw Error("event mismatch");
  const row=normalizeEvent(g.sport,{id:g.id,date:c.date,status:c.status??h.status,competitions:[c]},checked_utc);
  if(!row||row.home_id!==g.home_id||row.away_id!==g.away_id)throw Error("team mismatch");
  if(row.state==="in"&&PROP_SPORTS.has(g.sport)){
   const rows=playerBox(g.sport,data.boxscore?.players,g);
   row.live_players={observed_utc:checked_utc,period:row.period,clock:row.clock,status:rows.length?"CONNECTED":"BOX_SCORE_NOT_PUBLISHED",rows};
  }
  return {checked_utc,status:row.state==="pre"?"AWAITING_START_CONFIRMATION":"START_CONFIRMED",row};
 }catch{return {checked_utc,status:"START_RECHECK_UNAVAILABLE"};}
}
async function recheckStarts(games,fetcher,now,cache){
 const t=now.getTime();
 for(const [key,value] of cache)if(t-Date.parse(value.checked_utc)>RECHECK_WINDOW)cache.delete(key);
 const eligible=games.filter(g=>g.state!=="post"&&t-Date.parse(g.start_utc)>=RECHECK_AFTER&&(g.state==="in"||t-Date.parse(g.start_utc)<=DELAY_WINDOW));
 const due=eligible.filter(g=>g.home_id&&g.away_id).filter(g=>{
  const c=cache.get(checkKey(g));
  const inPlay=g.state==="in"||c?.row?.state==="in";
  const interval=inPlay&&PROP_SPORTS.has(g.sport)?60000:g.state==="pre"&&!inPlay&&t-Date.parse(g.start_utc)>RECHECK_WINDOW?300000:RETRY_AFTER;
  return !c||t-Date.parse(c.checked_utc)>=interval&&(g.state==="pre"||!g.live_market||PROP_SPORTS.has(g.sport));
 }).sort((a,b)=>(Date.parse(cache.get(checkKey(a))?.checked_utc)||0)-(Date.parse(cache.get(checkKey(b))?.checked_utc)||0)).slice(0,MAX_CHECKS);
 await Promise.all(due.map(async g=>{
  const key=checkKey(g),prior=cache.get(key),result=await checkStart(g,fetcher,now);
  // A transient summary failure does not erase a still-fresh observation.
  if(result.status==="START_RECHECK_UNAVAILABLE"&&prior?.row)result.row=prior.row;
  cache.set(key,result);
 }));
 const eligibleKeys=new Set(eligible.map(checkKey));
 return games.map(g=>{
  if(!eligibleKeys.has(checkKey(g)))return g;
  const c=cache.get(checkKey(g));
  const recent=c?.row&&t-Date.parse(c.row.observed_utc)<RETRY_AFTER;
  let row=g;
  if(recent&&c.row&&g.state==="pre"&&c.row.state!=="pre")row={...g,...c.row,home:g.home,away:g.away};
  // Never replace a confirmed scoreboard score with older summary scores.
  if(recent&&row.state==="in"&&!row.live_market&&c.row?.state==="in"&&c.row.live_market)row={...row,live_market:c.row.live_market};
  if(row.state==="in"&&PROP_SPORTS.has(g.sport)){
   const p=c?.row?.live_players;
   row={...row,live_players:p&&t-Date.parse(p.observed_utc)<=PLAYER_TTL?p:{status:c?.status==="START_RECHECK_UNAVAILABLE"?"BOX_SCORE_REFRESH_UNAVAILABLE":"AWAITING_BOX_SCORE",rows:[]}};
  }
  return {...row,start_check:{status:row.state!=="pre"?"START_CONFIRMED":c?.status==="START_RECHECK_UNAVAILABLE"?"START_RECHECK_UNAVAILABLE":"AWAITING_START_CONFIRMATION",checked_utc:c?.checked_utc??null}};
 });
}
export async function collectLive(fetcher=fetch,now=new Date(),checkCache=new Map()){
 const today=dateKey(now),yesterday=dateKey(new Date(now.getTime()-86400000));
 const overnight=Number(new Intl.DateTimeFormat("en-US",{timeZone:"America/New_York",hour:"2-digit",hourCycle:"h23"}).format(now))<5;
 const collected=now.toISOString();
 const results=await Promise.all(Object.entries(SPORTS).map(async ([sport,path])=>{
  async function getDay(day){
   // A live single-date request is supported; date ranges can return HTTP 400.
   const query=new URLSearchParams({dates:day});
   if(sport==="NCAAB"){query.set("groups","50");query.set("limit","500");}
   if(sport==="NCAAF"){query.set("groups","80");query.set("limit","500");}
   const response=await fetcher(BASE+"/"+path+"/scoreboard?"+query,{headers:{Accept:"application/json"},signal:AbortSignal.timeout(6500)});
   if(!response.ok)throw Error("HTTP_"+response.status);
   const data=await response.json();
   if(!Array.isArray(data.events))throw Error("INVALID_SCHEMA");
   const observed=new Date().toISOString();
   return data.events.map(e=>normalizeEvent(sport,e,observed)).filter(Boolean);
  }
  try{
   const days=await Promise.allSettled([getDay(today),...(overnight&&yesterday!==today?[getDay(yesterday)]:[])]);
   if(days[0].status==="rejected")throw days[0].reason;
   const current=days[0].value.filter(g=>g.state==="in"||dateKey(new Date(g.start_utc))===today);
   const previous=days[1]?.status==="fulfilled"?days[1].value.filter(g=>g.state==="in"):[];
   const games=[...new Map([...previous,...current].map(g=>[g.id,g])).values()];
   return {sport,status:"CONNECTED",games,overnight:days[1]?.status??"NOT_DUE"};
  }catch(err){return {sport,status:"UNAVAILABLE",games:[],reason:/^(HTTP_\d{3}|INVALID_SCHEMA)$/.test(err.message)?err.message:"FETCH_FAILED"};}
 }));
 const games=await recheckStarts(results.flatMap(r=>r.games),fetcher,now,checkCache);
 const connected=results.filter(r=>r.status==="CONNECTED").length;
 return {health:{connected,total_feeds:results.length,updated_utc:collected,source:"ESPN free scoreboard",feeds:Object.fromEntries(results.map(r=>[r.sport,r.status])),
 feed_errors:Object.fromEntries(results.filter(r=>r.reason).map(r=>[r.sport,r.reason]))},
 total_games:games.length,live_games:games.filter(g=>g.state==="in"),upcoming_games:games.filter(g=>g.state==="pre"),completed_games:games.filter(g=>g.state==="post")};
}
export async function serveLive(url,ctx,cache=caches.default){
 const key=new Request(url.origin+LIVE_PATH+"?schema=7");
 const cached=await cache.match(key);
 if(cached)return cached;
 // Coalesce concurrent requests within the same Worker isolate. Cache per edge.
 if(!inFlight)inFlight=collectLive(fetch,new Date(),startChecks).finally(()=>{inFlight=null;});
 const data=await inFlight;
 const response=new Response(JSON.stringify(data),{status:200,headers:{"Content-Type":"application/json","Cache-Control":"public, max-age="+LIVE_TTL,"X-OmniQuant-Source":"espn-free"}});
 // Cache partial/failure responses too, preventing retry storms.
 ctx.waitUntil(cache.put(key,response.clone()).catch(()=>{}));
 return response;
}

