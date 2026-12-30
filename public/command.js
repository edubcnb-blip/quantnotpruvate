// Command Center and Model Lab. Every number is derived from the loaded feeds.
(()=>{
const center=node("div","");center.id="commandCenter";el("deskHero").after(center);
const lab=node("div","","cc-grid");lab.id="modelLab";
const labPanel=document.querySelector('main > details[data-panel-key="diagnostics"]');
const wrap=node("details","","panel");wrap.dataset.panelKey="section/Model Lab";wrap.append(node("summary","Champion and challengers"),lab);labPanel.before(wrap);
wrap.hidden=activeView!=="Model Lab";

const toggle=node("button","Collapse menu","sidebar-toggle");toggle.type="button";
const setCollapsed=v=>{document.body.classList.toggle("nav-collapsed",v);toggle.textContent=v?"»":"Collapse menu";toggle.setAttribute("aria-label",v?"Expand menu":"Collapse menu");try{localStorage.setItem("oq-nav",v?"1":"");}catch{}};
toggle.onclick=()=>setCollapsed(!document.body.classList.contains("nav-collapsed"));
el("viewShelf").prepend(toggle);try{setCollapsed(localStorage.getItem("oq-nav")==="1");}catch{}
const link=node("a","");link.href="/private";const g=node("span","⚿","nav-glyph");g.setAttribute("aria-hidden","true");link.append(g,node("span","Private Dashboard"));el("viewShelf").querySelector("#viewNav").append(link);

// Mini selection bar: one-tap view switching that stays at the top of the screen.
const quick=node("div","");quick.id="quickBar";quick.setAttribute("role","group");quick.setAttribute("aria-label","Quick views");
for(const [view,label] of [["All","Command Center"],["Live","Live"],["Predictions","Predictions"],["Players","Props"],["Parlays","Parlays"],["Results","Results"],["Markets","Markets"],["Model Lab","Model Lab"],["System Health","Health"]]){
 const b=node("button",label);b.type="button";b.dataset.view=view;b.onclick=()=>{selectView(view);window.scrollTo(0,0);mark();};quick.append(b);
}
const mark=()=>{for(const b of quick.children)b.setAttribute("aria-pressed",String(b.dataset.view===activeView));};
const filters=document.querySelector(".filters");filters.prepend(quick);document.querySelector("main > header").after(filters);filters.after(filters.querySelector(".oq-controls"));mark();

const graded=r=>r.result==="CORRECT"||r.result==="INCORRECT";
const tally=rows=>{const f=rows.filter(graded);return {n:f.length,c:f.filter(r=>r.result==="CORRECT").length};};
const share=(c,n)=>n?(100*c/n).toFixed(1)+"%":"N/A";
const unique=rows=>[...new Map(rows.map(r=>[outcomeKey(r),r])).values()];
const age=stamp=>{const m=Math.round((Date.now()-Date.parse(stamp))/60000);return !Number.isFinite(m)?"N/A":m<1?"Just now":m<60?m+" min ago":Math.round(m/60)+" hr ago";};
const tile=(label,value,cls="")=>{const t=node("div","","cc-tile");t.append(node("span",label),node("strong",String(value),cls));return t;};
const card=(title,note)=>{const c=node("div","","cc-card");c.append(node("h3",title));if(note)c.append(node("small",note));return c;};
function bar(label,c,n){
 const row=node("div","","cc-row"),track=node("div","","cc-track"),fill=node("span","","cc-bar");
 fill.style.width=(n?100*c/n:0)+"%";track.append(fill);row.title=label+": "+c+" of "+n+" correct";
 row.append(node("span",label),track,node("span",n?share(c,n)+" ("+n+")":"No finals","cc-value"));return row;
}
const locks=()=>(outcomeSnapshot?.locked_results??[]).filter(r=>r.locked&&selected(r));
function dailyCard(days){
 const c=card(days+"-day locked accuracy","Line marks 50%. Number of games in brackets.");
 const today=Date.parse(resultDate(Date.now())+"T12:00:00Z"),rows=locks();
 let shown=0;
 for(let i=days-1;i>=0;i--){
  const day=new Date(today-i*86400000).toISOString().slice(0,10),t=tally(rows.filter(r=>resultDate(r.start_utc)===day));
  if(t.n){c.append(bar(day.slice(5),t.c,t.n));shown++;}
 }
 const all=tally(rows.filter(r=>Date.parse(resultDate(r.start_utc)+"T12:00:00Z")>today-days*86400000));
 c.append(node("small",shown?"Total: "+share(all.c,all.n)+" ("+all.c+"/"+all.n+"). Days with no finals are left out.":"No graded locked picks in this window."));
 return c;
}
function modelCard(){
 const c=card("Model comparison","All recorded dates. Each model has its own game count, so compare with care.");
 const t=tally((outcomeSnapshot?.results??[]).filter(selected));
 c.append(bar("Published",t.c,t.n));
 const models=new Map();
 for(const [name,m] of Object.entries(outcomeSnapshot?.intelligence?.performance??{})){
  const [sport,model]=name.split("/");if(active!=="ALL"&&sport!==active)continue;
  const s=models.get(model)??{c:0,n:0};s.c+=m.correct;s.n+=m.graded;models.set(model,s);
 }
 for(const [model,s] of [...models].sort((a,b)=>b[1].c/(b[1].n||1)-a[1].c/(a[1].n||1)))c.append(bar(model.replaceAll("_"," "),s.c,s.n));
 return c;
}
function sportCard(){
 const c=card("Locked accuracy by sport","All recorded dates.");
 for(const sport of SPORTS.filter(s=>s!=="ALL"&&(active==="ALL"||active===s))){const t=tally(locks().filter(r=>r.sport===sport));c.append(bar(sport,t.c,t.n));}
 return c;
}
function topCard(){
 const c=card("Highest win probability, upcoming","Model output, not calibrated confidence.");
 const rows=(outcomeSnapshot?.predictions??[]).filter(r=>selected(r)&&usableOutcome(r)&&Date.parse(r.start_utc)>Date.now())
  .map(r=>({r,p:Math.max(r.raw_home_probability,r.raw_away_probability)})).sort((a,b)=>b.p-a.p).slice(0,5);
 for(const {r,p} of rows){const d=node("p","");d.append(node("strong",r.predicted_winner+" "+pct(p)),node("small",r.sport+" · "+r.away+" @ "+r.home+" · "+formatDate(r.start_utc)));const b=node("button","See the matchup");b.type="button";b.onclick=()=>openGame(r);d.append(b);c.append(d);}
 if(!rows.length)c.append(node("p","No upcoming forecasts."));
 return c;
}
// Three-leg win-only combinations. One leg per game; no leg is reused.
const chance=r=>Math.max(r.raw_home_probability,r.raw_away_probability);
function threeLegs(rows){
 const top=[...rows].sort((a,b)=>chance(b)-chance(a)),out=[];
 for(let i=0;i<3&&top.length>=i*3+3;i++){const legs=top.slice(i*3,i*3+3);out.push({legs,p:legs.reduce((v,r)=>v*chance(r),1)});}
 return out;
}
const american=p=>{const d=1/p;return d>=2?"+"+Math.round((d-1)*100):String(-Math.round(100/(d-1)));};
// The scoreboard price for the picked side, only for the same event and teams.
function legPrice(r){
 const g=(snapshot?.upcoming_games??[]).find(x=>matchPregameRecord(r,x));
 const q=g?.pregame_moneyline;
 const seen=Date.parse(q?.observed_utc),now=Date.now();
 if(!q||engineRefreshFailed||!Number.isFinite(seen)||seen>now||seen>=Date.parse(r.start_utc)||now-seen>600000)return null;
 const v=r.predicted_winner===r.home?q.home:q.away,dec=decimalPrice(v);
 return dec?{v,dec,source:q.source}:null;
}
function parlayRecord(){
 const days=new Map();
 for(const r of locks().filter(graded)){const d=resultDate(r.start_utc);if(!days.has(d))days.set(d,[]);days.get(d).push(r);}
 let n=0,won=0,expected=0;
 for(const rows of days.values())for(const c of threeLegs(rows)){n++;expected+=c.p;if(c.legs.every(r=>r.result==="CORRECT"))won++;}
 return {n,won,expected};
}
function renderParlays(){
 const box=el("parlayBoard");if(!box)return;
 const open=(outcomeSnapshot?.predictions??[]).filter(r=>selected(r)&&usableOutcome(r)&&Date.parse(r.start_utc)>Date.now());
 const byDay=new Map();
 for(const r of unique(open)){const d=resultDate(r.start_utc);if(!byDay.has(d))byDay.set(d,[]);byDay.get(d).push(r);}
 const day=[...byDay.keys()].sort().find(d=>byDay.get(d).length>=3);
 const grid=node("div","","cc-grid");
 for(const [i,c] of (day?threeLegs(byDay.get(day)):[]).entries()){
  const k=card("Three-leg pick "+(i+1),"Games on "+day+" · moneyline winners");
  for(const r of c.legs){const q=legPrice(r),p=node("p","");p.append(node("strong",r.predicted_winner+" "+pct(chance(r))),node("small",q?"Line "+signed(q.v)+" · "+q.source:"Line not available"),node("small",r.sport+" · "+r.away+" @ "+r.home+" · "+formatDate(r.start_utc)));k.append(p);}
  k.append(node("p","All three win: "+pct(c.p)),node("p","Break-even odds: "+american(c.p)));
  const prices=c.legs.map(legPrice);
  if(prices.every(Boolean)){const dec=prices.reduce((v,q)=>v*q.dec,1),ev=c.p*dec-1;k.append(node("p","Line payout: "+american(1/dec)),node("p","Estimated value: "+(ev>=0?"+":"")+(100*ev).toFixed(1)+"% of stake",ev>=0?"online":"warning"));}
  grid.append(k);
 }
 const h=parlayRecord();
 box.replaceChildren(node("p","Built from the highest model win probabilities. A sportsbook price has to pay more than the break-even odds to be worth it, and only if the estimate is right. Lines come from the free ESPN scoreboard and can differ from your sportsbook. Value appears when all three legs have a line. Picks can change until each game locks."),
  node("p",h.n?"Past test on locked picks, same rule: "+h.won+" of "+h.n+" hit ("+h.expected.toFixed(1)+" expected). Small sample; legs are treated as independent.":"No graded history for this sport yet."),
  day?grid:node("p","Not enough upcoming games for a three-leg pick."));
}
// One picture per game: the pick, what the model used, and what it did not.
function compare(label,away,home,show=v=>String(v)){
 if(!Number.isFinite(away)||!Number.isFinite(home))return null;
 const max=Math.max(Math.abs(away),Math.abs(home))||1,row=node("div","","gv-row");
 const side=(v,cls)=>{const c=node("div","","gv-side "+cls),bar=node("span","","gv-bar");bar.style.width=(100*Math.abs(v)/max)+"%";c.append(bar);return c;};
 row.append(node("span",show(away),"gv-num"),side(away,"away"),node("span",label,"gv-label"),side(home,"home"),node("span",show(home),"gv-num"));
 row.title=label+": "+show(away)+" away, "+show(home)+" home";return row;
}
window.gameView=(g,r,valid)=>{
 const e=expanded.find(x=>matchPregameRecord(g,x));
 const hStats=historical.find(x=>matchPregameRecord(g,x));
 const view=node("div","","gv");
 const head=(title,note)=>{view.append(node("h3",title));if(note)view.append(node("small",note));};
 const rows=list=>{const shown=list.filter(Boolean);if(shown.length)view.append(...shown);else view.append(node("p","Not available for this game."));};
 const key=node("div","","gv-key");key.append(node("span",r.away,"away"),node("span",r.home,"home"));view.append(key);
 if(valid){
  head("Win probability","Model estimate");
  const split=node("div","","gv-split");
  for(const [cls,p] of [["away",r.raw_away_probability],["home",r.raw_home_probability]]){const s=node("span",pct(p),cls);s.style.flexBasis=(100*p)+"%";split.append(s);}
  view.append(split);
 }
 const percent=v=>(100*v).toFixed(0)+"%",signedOne=v=>(v>0?"+":"")+v.toFixed(1),one=v=>v.toFixed(1);
 head("Used in the pick","Team history the model reads");
 rows([compare("Win rate",r.away_win_pct,r.home_win_pct,percent),compare("Avg margin",r.away_avg_margin,r.home_avg_margin,signedOne),compare("Games",r.away_sample,r.home_sample)]);
 const stats=s=>{const rich=e?.teams?.[s]?.statistics??{},fallback=hStats?.[s+"_stats"]??{};return {
  rest_days:rich.rest_days,hours_since_last_start:fallback.hours_since_last_start,
  points_for:rich.points_for??fallback.avg_scored,points_against:rich.points_against??fallback.avg_allowed,
  last5:rich.form?.last_5?.wins,last10:rich.form?.last_10?.wins,
  last5_pct:fallback.last_5_win_pct,last10_pct:fallback.last_10_win_pct,
  home_pct:fallback.home_win_pct,away_pct:fallback.away_win_pct
 };},a=stats("away"),h=stats("home");
 const secondary=[
  compare("Rest days",a.rest_days,h.rest_days)??compare("Hours since last recorded start",a.hours_since_last_start,h.hours_since_last_start,one),
  compare("Scored",a.points_for,h.points_for,one),compare("Allowed",a.points_against,h.points_against,one),
  compare("Last 5 wins",a.last5,h.last5)??compare("Last 5 win rate",a.last5_pct,h.last5_pct,percent),
  compare("Last 10 wins",a.last10,h.last10)??compare("Last 10 win rate",a.last10_pct,h.last10_pct,percent),
  compare("Venue win rate",a.away_pct,h.home_pct,percent)
 ].filter(Boolean);
 if(secondary.length){head("Not used in the pick","Separate team context from the latest available snapshot");view.append(...secondary);}
 const context=e?.event_details?.pregame_context;
 view.append(node("h4","Reported injuries"));
 if(!context||!Number.isInteger(context.injury_report_groups)||context.injury_report_groups<=0)view.append(node("p","Injury report not yet verified."));
 else for(const [s,name] of [["away",r.away],["home",r.home]]){
  const id=String(e.teams?.[s]?.id),list=(context.reported_injuries??[]).filter(x=>String(x.team_id)===id);
  view.append(node("p",name+": "+(list.length?list.map(x=>x.player+" ("+x.reported_status+")").join(", "):"No affected player listed; availability not confirmed")));
 }
 const total=(totalQuotes(e).find(q=>q.market==="totals")??totalQuotes(hStats).find(q=>q.market==="totals")),price=valid?legPrice(r):null;
 view.append(node("h4","Market"));
 if(total?.line!=null)view.append(node("p","Recorded game total: "+total.line));
 if(price)view.append(node("p","Moneyline on the pick: "+signed(price.v)));
 if(total?.line==null&&!price)view.append(node("p","Market prices not yet collected."));
 return view;
};
function openGame(r){openPanels.set("outcome/"+outcomeKey(r),true);selectView("Predictions");
 setTimeout(()=>document.querySelector('[data-panel-key="outcome/'+outcomeKey(r)+'"]')?.scrollIntoView(),1400);}
function render(){
 renderParlays();
 const today=resultDate(Date.now()),isToday=r=>selected(r)&&resultDate(r.start_utc)===today;
 const live=unique((snapshot?.live_games??[]).filter(isToday)),done=unique((snapshot?.completed_games??[]).filter(isToday));
 const games=unique([...(snapshot?.upcoming_games??[]),...(snapshot?.live_games??[]),...(snapshot?.completed_games??[])].filter(isToday));
 const made=unique([...(outcomeSnapshot?.predictions??[]),...(outcomeSnapshot?.results??[])].filter(r=>isToday(r)&&usableOutcome(r)));
 const locked=unique(locks().filter(isToday)),lockedKeys=new Set(locked.map(outcomeKey));
 const missed=unique([...made,...(outcomeSnapshot?.predictions??[]).filter(r=>isToday(r)&&r.status==="NO_LOCK")]).filter(r=>Date.parse(r.start_utc)<=Date.now()&&!lockedKeys.has(outcomeKey(r)));
 const t=tally(locked),ok=snapshot&&!engineRefreshFailed&&!outcomeError&&Date.now()-Date.parse(snapshot.health?.updated_utc)<=180000;
 const tiles=node("div","","cc-tiles"),has=v=>snapshot?v:"—",saved=v=>outcomeSnapshot?v:"—";
 tiles.append(tile("System",engineRefreshFailed?"Feed down":!snapshot?"Connecting":ok?"Operational":"Check feeds",ok?"online":"warning"),
  tile("Games today",has(games.length)),tile("Live now",has(live.length)),tile("Completed today",has(done.length)),
  tile("Predictions today",saved(made.length)),tile("Locked today",saved(locked.length)),tile("Started without lock",saved(missed.length)),
  tile("Today's locked accuracy",t.n?share(t.c,t.n):"No finals"),
  tile("Scores updated",age(snapshot?.health?.updated_utc)),tile("Predictions updated",age(outcomeSnapshot?.generated_utc)));
 const grid=node("div","","cc-grid");grid.append(topCard(),dailyCard(7),dailyCard(30),modelCard(),sportCard());
 center.replaceChildren(tiles,grid);lab.replaceChildren(modelCard(),sportCard());
}
let last="";
function update(){
 center.hidden=activeView!=="All";mark();
 const sig=JSON.stringify([snapshot?.upcoming_games?.map(g=>g.pregame_moneyline&&[g.id,g.pregame_moneyline.home,g.pregame_moneyline.away]),active,activeView,outcomeSnapshot?.generated_utc,snapshot?.health?.updated_utc,engineRefreshFailed,outcomeError,Math.floor(Date.now()/60000)]);
 if(sig!==last){last=sig;render();}
}
const base=renderAll;renderAll=function(){base();update();};
update();
})();
