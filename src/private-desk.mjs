// Private only. Never returned by public snapshots/caches.
const SPORTS={NBA:"basketball_nba",NFL:"americanfootball_nfl",NHL:"icehockey_nhl",NCAAB:"basketball_ncaab",NCAAF:"americanfootball_ncaaf"};
const PROP=new Set(["NBA","NFL","NHL"]);
const RAW="https://raw.githubusercontent.com/edubcnb-blip/quantnotpruvate/main/public/";
const LIMIT=30, RESERVE=70, HOUR=3600000, MIN=60000;
const finite=x=>typeof x==="number"&&Number.isFinite(x);
const norm=x=>String(x??"").toLowerCase().replace(/[^a-z0-9]/g,"");
const dt=x=>Date.parse(x);
const fresh=(x,now)=>Number.isFinite(dt(x))&&dt(x)<=now&&now-dt(x)<=15*MIN;
const json=(v,status=200)=>new Response(JSON.stringify(v),{status,headers:{"Content-Type":"application/json","Cache-Control":"private, no-store","X-Content-Type-Options":"nosniff","Vary":"Authorization"}});
const id=g=>g.sport+"/"+g.id+"/"+new Date(dt(g.start)).toISOString();
const eligible=(g,now)=>Number.isFinite(dt(g.start))&&dt(g.start)>now&&dt(g.start)<=now+4*HOUR&&!!SPORTS[g.sport]&&g.status==="Scheduled";
const quoteMissing=g=>!(g.total_markets||[]).some(x=>x.market==="totals"&&finite(x.line)&&finite(x.decimal_odds_over)&&finite(x.decimal_odds_under));
const propMissing=g=>PROP.has(g.sport)&&!(g.player_props||[]).length;
export function match(g,e,now){
 return !!e&&e.sport_key===SPORTS[g.sport]&&dt(e.commence_time)>now&&Math.abs(dt(e.commence_time)-dt(g.start))<=15*MIN&&
 ["home","away"].every(s=>norm(g.teams?.[s]?.name)&&norm(g.teams[s].name)===norm(e[s+"_team"]));
}
export function extract(g,board,props,now,wantWinner){
 const found=board.filter(e=>match(g,e,now));
 if(found.length!==1)return null;
 const e=found[0], lines=[], probs=[], seen=new Set();
 for(const b of e.bookmakers||[]){
  if(!b.key)continue;
  for(const m of b.markets||[]){
   const stamp=m.last_update||b.last_update;
   if(!fresh(stamp,now))continue;
   const outcomes=m.outcomes||[];
   if(m.key==="h2h"&&wantWinner&&outcomes.length===2&&!seen.has(b.key)){
    const h=outcomes.find(o=>norm(o.name)===norm(g.teams.home.name)),a=outcomes.find(o=>norm(o.name)===norm(g.teams.away.name));
    if(finite(h?.price)&&finite(a?.price)&&h.price>1&&a.price>1){
      probs.push((1/h.price)/(1/h.price+1/a.price));seen.add(b.key);
    }
   }
   if(m.key==="totals"&&quoteMissing(g)){
    const o=outcomes.find(x=>x.name==="Over"),u=outcomes.find(x=>x.name==="Under");
    if(finite(o?.point)&&o.point===u?.point&&finite(o.price)&&finite(u.price)&&o.price>1&&u.price>1)
     lines.push({line:o.point,over:o.price,under:u.price,book:b.key,observed:stamp});
   }
  }
 }
 probs.sort((a,b)=>a-b);
 const n=probs.length,p=n?(probs[Math.floor((n-1)/2)]+probs[Math.ceil((n-1)/2)])/2:null;
 // A market consensus baseline is not a trained-model estimate.
 const candidate=wantWinner&&now<=dt(g.start)-HOUR&&n>=2&&Math.abs(p-.5)>1e-8?{
   winner:p>.5?g.teams.home.name:g.teams.away.name,homeProbability:p,books:n,
   observed:new Date(now).toISOString(),cutoff:new Date(dt(g.start)-HOUR).toISOString(),method:"Private no-vig market consensus",locked:false
 }:null;
 const playerProps=propMissing(g)?props.filter(x=>e.id&&x.event_id===e.id&&x.period==="FULL"&&fresh(x.last_update,now)&&x.player&&x.market_key&&finite(x.line)&&finite(x.over_price)&&finite(x.under_price)&&Math.abs(x.over_price)>=100&&Math.abs(x.under_price)>=100).map(x=>({player:x.player,market:x.market_key,line:x.line,over:x.over_price,under:x.under_price,book:x.bookmaker,observed:x.last_update})).slice(0,200):[];
 return {candidate,lines,playerProps};
}
async function readPublic(name){
 const r=await fetch(RAW+name+"?private="+Math.floor(Date.now()/MIN),{redirect:"error",signal:AbortSignal.timeout(12000)});
 if(!r.ok)throw Error("snapshot unavailable");
 return r.json();
}
export class ParlayDesk {
 constructor(state,env){this.state=state;this.env=env;this.running=null;}
 async fetch(request){
  if(request.method==="POST"){
   if(!this.running)this.running=this.refresh().catch(()=>{}).finally(()=>this.running=null);
   await this.running;
  }
  const s=await this.state.storage.get("desk")||{};
  const now=Date.now();
  const rows=Object.values(s.rows||{}).filter(x=>dt(x.start)>now-48*HOUR).map(x=>({
    ...x, lines:(x.lines||[]).filter(q=>fresh(q.observed,now)), playerProps:(x.playerProps||[]).filter(q=>fresh(q.observed,now)),
    staleQuoteCount:(x.lines||[]).filter(q=>!fresh(q.observed,now)).length+(x.playerProps||[]).filter(q=>!fresh(q.observed,now)).length, candidate:x.candidate?{...x.candidate,locked:now>=dt(x.candidate.cutoff)}:null
  }));
  return json({status:s.status||"WAITING_FOR_FIRST_REFRESH",generated:s.generated||null,used:s.day===new Date(now).toISOString().slice(0,10)?s.used||0:0,limit:LIMIT,rows});
 }
 async refresh(){
  if(!this.env.PARLAY_API_KEY||!this.env.PRIVATE_DASHBOARD_KEY)return;
  const now=Date.now(), day=new Date(now).toISOString().slice(0,10);
  let s=await this.state.storage.get("desk")||{rows:{},last:{},used:0};
  s.rows??={};s.last??={};
  if(s.day!==day){s.day=day;s.used=0;s.last={};}
  for(const [k,v] of Object.entries(s.rows))if(dt(v.start)<now-48*HOUR)delete s.rows[k];
  let sports,outcomes;
  try{[sports,outcomes]=await Promise.all([readPublic("sports.json"),readPublic("outcome_predictions.json")]);}
  catch{s.status="PUBLIC_SNAPSHOT_UNAVAILABLE";await this.state.storage.put("desk",s);return;}
  if(!Array.isArray(sports.games)||!Array.isArray(outcomes.predictions)){s.status="SNAPSHOT_INVALID";await this.state.storage.put("desk",s);return;}
  const forecast=new Map(outcomes.predictions.map(r=>[r.sport+"/"+r.event_id,r]));
  const needsWinner=g=>{const r=forecast.get(g.sport+"/"+g.id);return now<=dt(g.start)-HOUR&&(!r||(!r.locked&&(!r.predicted_winner||r.status!=="RESEARCH_FORECAST")));};
  const games=sports.games.filter(g=>eligible(g,now)&&(needsWinner(g)||quoteMissing(g)||propMissing(g))).sort((a,b)=>dt(a.start)-dt(b.start));
  const sportsOrder=[...new Set(games.map(g=>g.sport))];
  let halted=false;
  const get=async(sport,kind,cost,params)=>{
   const k=sport+"/"+kind;
   if(halted||s.used+cost>LIMIT||(s.remaining!=null&&s.remaining<cost+RESERVE)||now-(s.last[k]||0)<60*MIN)return [];
   s.used+=cost;s.last[k]=now;
   await this.state.storage.put("desk",s); // reserve budget before fetching, including timeouts
   try{
    const r=await fetch("https://parlay-api.com/v1/sports/"+SPORTS[sport]+"/"+kind+"?"+params,{headers:{"X-API-Key":this.env.PARLAY_API_KEY},redirect:"error",signal:AbortSignal.timeout(15000)});
    const rem=r.headers.get("x-requests-remaining");if(rem!==null&&/^\d+$/.test(rem))s.remaining=Number(rem);
    if(r.status===401||r.status===429||r.status===403){s.status="PROVIDER_HTTP_"+r.status;halted=true;return [];}
    if(!r.ok)return [];
    const body=await r.json();return Array.isArray(body)?body:[];
   }catch{return [];}
  };
  s.status="CHECKED";
  for(const sport of sportsOrder){
   const group=games.filter(g=>g.sport===sport);
   const winner=group.some(needsWinner);
   const board=await get(sport,"odds",2,"regions=us&markets=h2h,totals&oddsFormat=decimal");
   if(!board.length)continue;
   const props=group.some(propMissing)?await get(sport,"props",3,"maxAgeSec=900&limit=1000"):[];
   for(const g of group){
    const k=id(g), r=extract(g,board,props,Date.now(),needsWinner(g));
    if(!r)continue;
    const old=s.rows[k]||{sport,matchup:g.matchup,start:g.start};
    const candidate=old.candidate&&Date.now()>=dt(old.candidate.cutoff)?old.candidate:r.candidate||old.candidate||null;
    // Never promote a late market price into a pre-cutoff selection. Existing model locks are independent.
    s.rows[k]={...old,candidate,lines:r.lines.length?r.lines:old.lines||[],playerProps:r.playerProps.length?r.playerProps:old.playerProps||[]};
   }
  }
  s.generated=new Date().toISOString();
  await this.state.storage.put("desk",s);
 }
}
function authenticated(request,env){
 if(!env.PRIVATE_DASHBOARD_KEY||!env.PARLAY_API_KEY)return false;
 const a=request.headers.get("Authorization")||"";
 if(!a.startsWith("Basic "))return false;
 let supplied;try{supplied=atob(a.slice(6));}catch{return false;}
 const expected="owner:"+env.PRIVATE_DASHBOARD_KEY;
 if(supplied.length!==expected.length)return false;
 let diff=0;for(let i=0;i<expected.length;i++)diff|=supplied.charCodeAt(i)^expected.charCodeAt(i);
 return diff===0;
}
const html=`<!doctype html><html><meta name="viewport" content="width=device-width,initial-scale=1"><title>OmniQuant Private Markets</title><style>body{font:16px system-ui;background:#121c17;color:#f2f7e9;margin:0;padding:20px;max-width:900px;margin:auto}a{color:#d3ec95}h1{font-size:28px}article{border:1px solid #43604b;border-radius:12px;padding:14px;margin:12px 0;background:#1c2e22}summary{cursor:pointer;font-weight:650}small{color:#b4c4b4}button{font:inherit;background:#d3ec95;border:0;border-radius:8px;padding:10px;color:#172318}p{line-height:1.5}</style><a href="/">← OmniQuant</a><h1>Private markets</h1><p id="status">Loading…</p><button id="refresh">Refresh saved data</button><section id="rows"></section><script>
const root=document.querySelector('#rows'),status=document.querySelector('#status');
function el(tag,text,parent){const e=document.createElement(tag);e.textContent=text;parent.append(e);return e}
async function render(){try{const r=await fetch('/api/private-markets',{cache:'no-store'});if(!r.ok)throw Error();const d=await r.json();status.textContent=d.status+' · '+d.used+'/'+d.limit+' reserved credits today · '+(d.generated||'Pending');root.replaceChildren();for(const row of d.rows){const a=el('article','',root);el('strong',row.sport+' · '+row.matchup,a);el('p',new Date(row.start).toLocaleString(),a);if(row.candidate)el('p',(row.candidate.locked?'Locked private fallback: ':'Provisional private fallback: ')+row.candidate.winner+' · home probability '+(row.candidate.homeProbability*100).toFixed(1)+'% · '+row.candidate.books+' books',a);const det=el('details','',a);el('summary','Totals ('+row.lines.length+') · props ('+row.playerProps.length+')',det);if(row.staleQuoteCount)el('p',row.staleQuoteCount+' stale quotes withheld',det);for(const l of row.lines)el('p','Total '+l.line+' · O '+l.over+' / U '+l.under+' · '+l.book+' · '+new Date(l.observed).toLocaleTimeString(),det);for(const p of row.playerProps)el('p',p.player+' · '+p.market+' '+p.line+' · '+p.over+' / '+p.under+' · '+p.book+' · '+new Date(p.observed).toLocaleTimeString(),det)}if(!d.rows.length)el('p','No matching fallback quotes collected yet.',root)}catch{status.textContent='Private feed unavailable';}}
document.querySelector('#refresh').onclick=render;render();
</script></html>`;
export async function privateRoute(request,env){
 if(!env.PRIVATE_DASHBOARD_KEY||!env.PARLAY_API_KEY||!env.PRIVATE_DESK)return json({status:"PRIVATE_NOT_CONFIGURED"},503);
 if(!authenticated(request,env))return new Response("Private dashboard login",{status:401,headers:{"WWW-Authenticate":'Basic realm="OmniQuant Private", charset="UTF-8"',"Cache-Control":"no-store","Vary":"Authorization"}});
 if(request.method!=="GET")return json({status:"METHOD_NOT_ALLOWED"},405);
 if(new URL(request.url).pathname==="/private")return new Response(html,{headers:{"Content-Type":"text/html; charset=utf-8","Cache-Control":"private, no-store","Vary":"Authorization","X-Content-Type-Options":"nosniff","Referrer-Policy":"no-referrer","Content-Security-Policy":"default-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; frame-ancestors 'none'"}});
 return env.PRIVATE_DESK.get(env.PRIVATE_DESK.idFromName("owner")).fetch("https://internal/desk");
}
export async function privateRefresh(env){
 if(env.PRIVATE_DESK&&env.PRIVATE_DASHBOARD_KEY&&env.PARLAY_API_KEY)await env.PRIVATE_DESK.get(env.PRIVATE_DESK.idFromName("owner")).fetch("https://internal/desk",{method:"POST"});
}
